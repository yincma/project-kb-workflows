"""Validation rules for workflow packages."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

from pydantic import ValidationError

from .constants import CURATED_DEFAULT_STEPS, RAW_ALLOWED_STEPS
from .io import FileFormatError, load_prompt_file, load_yaml_file, repo_relative
from .models import AgentDefinition, Artifact, PromptDefinition, WorkflowDefinition


@dataclass
class ValidationReport:
    ok: bool = True
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def add_error(self, message: str) -> None:
        if message in self.errors:
            return
        self.ok = False
        self.errors.append(message)

    def extend(self, other: ValidationReport) -> None:
        if not other.ok:
            self.ok = False
        for error in other.errors:
            self.add_error(error)
        for warning in other.warnings:
            if warning not in self.warnings:
                self.warnings.append(warning)

    def raise_if_failed(self) -> None:
        if not self.ok:
            raise ValidationFailure(self.errors)


class ValidationFailure(ValueError):
    def __init__(self, errors: Iterable[str]):
        self.errors = list(errors)
        super().__init__("\n".join(self.errors))


def load_workflow(path: Path) -> WorkflowDefinition:
    return WorkflowDefinition.model_validate(load_yaml_file(path))


def load_agent(path: Path) -> AgentDefinition:
    return AgentDefinition.model_validate(load_yaml_file(path))


def load_prompt(path: Path) -> PromptDefinition:
    metadata, body = load_prompt_file(path)
    metadata["body"] = body
    return PromptDefinition.model_validate(metadata)


def load_artifact(path: Path) -> Artifact:
    return Artifact.model_validate(load_yaml_file(path))


def validate_parseability(root: Path) -> ValidationReport:
    report = ValidationReport()
    for path in sorted(root.rglob("*.yaml")):
        if _skip_parse_path(path):
            continue
        try:
            load_yaml_file(path)
        except FileFormatError as exc:
            report.add_error(str(exc))
    for path in sorted(root.rglob("*.md")):
        if _skip_parse_path(path) or "prompts" not in path.parts:
            continue
        try:
            load_prompt_file(path)
        except FileFormatError as exc:
            report.add_error(str(exc))
    return report


def _skip_parse_path(path: Path) -> bool:
    ignored = {".git", ".venv", ".pkbw", "__pycache__"}
    return any(part in ignored for part in path.parts)


def validate_agent(path: Path, root: Path) -> ValidationReport:
    report = ValidationReport()
    try:
        agent = load_agent(path)
    except (FileFormatError, ValidationError) as exc:
        report.add_error(f"{path}: {exc}")
        return report

    for prompt_path in (agent.prompt.system, agent.prompt.task):
        full_prompt_path = root / prompt_path
        if not full_prompt_path.exists():
            report.add_error(
                f"{path}: prompt path does not exist: {prompt_path}"
            )
            continue
        try:
            prompt = load_prompt(full_prompt_path)
        except (FileFormatError, ValidationError) as exc:
            report.add_error(f"{full_prompt_path}: {exc}")
            continue
        if (
            prompt.output_artifact_type
            and prompt.output_artifact_type != agent.output_artifact.type
            and prompt_path == agent.prompt.task
        ):
            report.add_error(
                f"{path}: task prompt output_artifact_type "
                f"{prompt.output_artifact_type!r} does not match agent output "
                f"{agent.output_artifact.type!r}"
            )
    return report


def validate_artifact(path: Path) -> ValidationReport:
    report = ValidationReport()
    try:
        load_artifact(path)
    except (FileFormatError, ValidationError) as exc:
        report.add_error(f"{path}: {exc}")
    return report


def validate_workflow(path: Path, root: Path) -> ValidationReport:
    report = ValidationReport()
    try:
        workflow = load_workflow(path)
    except (FileFormatError, ValidationError) as exc:
        report.add_error(f"{path}: {exc}")
        return report

    configured_raw_steps = set(workflow.runtime.kb.raw_allowed_steps)
    invalid_configured = configured_raw_steps - RAW_ALLOWED_STEPS
    if invalid_configured:
        report.add_error(
            f"{path}: runtime raw_allowed_steps contains unsupported steps: "
            f"{sorted(invalid_configured)}"
        )

    for step in workflow.steps:
        agent_path = root / step.agent
        if not agent_path.exists():
            report.add_error(f"{path}: step {step.id} agent missing: {step.agent}")
            continue
        report.extend(validate_agent(agent_path, root))

        layer = step.kb_policy.effective_layer
        uses_raw = layer == "raw" or step.kb_policy.allow_raw
        if uses_raw and step.id not in RAW_ALLOWED_STEPS:
            report.add_error(
                f"{path}: step {step.id} uses raw KB but is not in the "
                "approved raw step allowlist"
            )
        if step.id in RAW_ALLOWED_STEPS and uses_raw and step.id not in configured_raw_steps:
            report.add_error(
                f"{path}: step {step.id} uses raw KB but is missing from "
                "runtime.kb.raw_allowed_steps"
            )
        if step.id in CURATED_DEFAULT_STEPS and uses_raw:
            report.add_error(
                f"{path}: curated-default step {step.id} must not use raw KB"
            )
        if not step.kb_policy.require_source_refs:
            report.add_error(f"{path}: step {step.id} must require source_refs")

    return report


def validate_package(root: Path) -> ValidationReport:
    report = validate_parseability(root)
    for path in sorted((root / "workflows").rglob("*.yaml")):
        report.extend(validate_workflow(path, root))
    for path in sorted((root / "agents").glob("*.agent.yaml")):
        report.extend(validate_agent(path, root))
    return report


def topological_steps(workflow: WorkflowDefinition) -> list[str]:
    remaining = {step.id: set(step.depends_on) for step in workflow.steps}
    ordered: list[str] = []
    while remaining:
        ready = sorted(step_id for step_id, deps in remaining.items() if not deps)
        if not ready:
            raise ValidationFailure(["workflow graph contains a cycle"])
        for step_id in ready:
            ordered.append(step_id)
            remaining.pop(step_id)
            for deps in remaining.values():
                deps.discard(step_id)
    return ordered


def summarize_workflow(path: Path, root: Path) -> dict[str, str]:
    workflow = load_workflow(path)
    return {
        "path": repo_relative(path, root),
        "id": workflow.id,
        "name": workflow.name,
        "steps": str(len(workflow.steps)),
    }


def summarize_agent(path: Path, root: Path) -> dict[str, str]:
    agent = load_agent(path)
    return {
        "path": repo_relative(path, root),
        "id": agent.id,
        "name": agent.name,
        "artifact": agent.output_artifact.type,
    }
