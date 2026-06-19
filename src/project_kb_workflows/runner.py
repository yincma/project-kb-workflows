"""Workflow dry-run, task packet generation, and deterministic mock-run."""

from __future__ import annotations

import hashlib
import re
import shutil
from pathlib import Path
from typing import Any, Literal

from .io import dump_yaml, load_prompt_file, load_yaml_file, repo_relative
from .models import (
    AgentDefinition,
    Artifact,
    ArtifactCreator,
    ArtifactReview,
    TaskPacket,
    WorkflowDefinition,
    WorkflowRun,
)
from .renderers import render_artifact_csv, render_artifact_markdown
from .validation import (
    ValidationFailure,
    load_agent,
    load_workflow,
    topological_steps,
    validate_workflow,
)


def make_run_id(workflow: WorkflowDefinition, opportunity_path: Path) -> str:
    opportunity_id = opportunity_path.stem
    if opportunity_path.exists():
        try:
            opportunity = load_yaml_file(opportunity_path)
            opportunity_id = str(opportunity.get("opportunity_id") or opportunity_id)
        except Exception:
            opportunity_id = opportunity_path.stem
    base = f"{opportunity_id}__{workflow.id}"
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", base).strip("_").lower()
    digest = hashlib.sha1(base.encode("utf-8"), usedforsecurity=False).hexdigest()[:8]
    return f"run_{slug}_{digest}"


def dry_run(
    workflow_path: Path,
    *,
    root: Path,
    project_kb_root: Path,
    opportunity_path: Path,
) -> dict[str, Any]:
    workflow = _validated_workflow(workflow_path, root)
    ordered = topological_steps(workflow)
    steps_by_id = {step.id: step for step in workflow.steps}
    return {
        "workflow_id": workflow.id,
        "workflow_path": repo_relative(workflow_path, root),
        "project_kb_root": project_kb_root.as_posix(),
        "opportunity_path": repo_relative(opportunity_path, root),
        "run_id": make_run_id(workflow, opportunity_path),
        "steps": [
            {
                "id": step_id,
                "agent": steps_by_id[step_id].agent,
                "kb_layer": steps_by_id[step_id].kb_policy.effective_layer,
                "allow_raw": steps_by_id[step_id].kb_policy.allow_raw,
                "outputs": [
                    output.artifact_type for output in steps_by_id[step_id].outputs
                ],
            }
            for step_id in ordered
        ],
    }


def prepare_run(
    workflow_path: Path,
    *,
    root: Path,
    project_kb_root: Path,
    opportunity_path: Path,
    mode: Literal["prepare", "mock-run"] = "prepare",
) -> WorkflowRun:
    if mode not in {"prepare", "mock-run"}:
        raise ValueError(f"unsupported run mode: {mode}")
    workflow = _validated_workflow(workflow_path, root)
    run_id = make_run_id(workflow, opportunity_path)
    run_dir = root / workflow.runtime.artifact_store.path / run_id
    if run_dir.exists():
        shutil.rmtree(run_dir)
    tasks_dir = run_dir / "tasks"
    artifacts_dir = run_dir / "artifacts"
    renders_markdown_dir = run_dir / "renders" / "markdown"
    renders_csv_dir = run_dir / "renders" / "csv"
    reviews_dir = run_dir / "reviews"
    for directory in (
        tasks_dir,
        artifacts_dir,
        renders_markdown_dir,
        renders_csv_dir,
        reviews_dir,
    ):
        directory.mkdir(parents=True, exist_ok=True)

    ordered = topological_steps(workflow)
    steps_by_id = {step.id: step for step in workflow.steps}
    task_paths: list[str] = []
    artifact_paths: list[str] = []

    for step_id in ordered:
        step = steps_by_id[step_id]
        agent_path = root / step.agent
        agent = load_agent(agent_path)
        packet = _build_task_packet(
            workflow=workflow,
            step_id=step_id,
            agent=agent,
            agent_path=agent_path,
            root=root,
            run_id=run_id,
            task_markdown_path=tasks_dir / f"{step_id}.md",
        )
        task_yaml_path = tasks_dir / f"{step_id}.task.yaml"
        task_md_path = tasks_dir / f"{step_id}.md"
        task_yaml_path.write_text(dump_yaml(packet.model_dump()), encoding="utf-8")
        task_md_path.write_text(
            _render_task_markdown(packet, agent, root),
            encoding="utf-8",
        )
        task_paths.extend(
            [
                repo_relative(task_yaml_path, root),
                repo_relative(task_md_path, root),
            ]
        )

        if mode == "mock-run":
            for output in step.outputs:
                artifact = _mock_artifact(
                    run_id=run_id,
                    step_id=step_id,
                    agent=agent,
                    artifact_type=output.artifact_type,
                    review_gate_id=step.review_gate.id if step.review_gate else None,
                )
                artifact_path = (
                    artifacts_dir / f"{step_id}.{output.artifact_type}.yaml"
                )
                artifact_path.write_text(
                    dump_yaml(artifact.model_dump()),
                    encoding="utf-8",
                )
                artifact_paths.append(repo_relative(artifact_path, root))
                markdown_path = (
                    renders_markdown_dir / f"{step_id}.{output.artifact_type}.md"
                )
                markdown_path.write_text(
                    render_artifact_markdown(artifact),
                    encoding="utf-8",
                )
                csv_text = render_artifact_csv(artifact)
                if csv_text is not None:
                    csv_path = renders_csv_dir / f"{step_id}.{output.artifact_type}.csv"
                    csv_path.write_text(csv_text, encoding="utf-8")

    run = WorkflowRun(
        run_id=run_id,
        workflow_id=workflow.id,
        workflow_path=repo_relative(workflow_path, root),
        opportunity_path=repo_relative(opportunity_path, root),
        project_kb_root=project_kb_root.as_posix(),
        mode="mock-run" if mode == "mock-run" else "prepare",
        steps=ordered,
        task_packets=task_paths,
        artifacts=artifact_paths,
    )
    (run_dir / "run.yaml").write_text(dump_yaml(run.model_dump()), encoding="utf-8")
    return run


def _validated_workflow(workflow_path: Path, root: Path) -> WorkflowDefinition:
    report = validate_workflow(workflow_path, root)
    if not report.ok:
        raise ValidationFailure(report.errors)
    return load_workflow(workflow_path)


def _build_task_packet(
    *,
    workflow: WorkflowDefinition,
    step_id: str,
    agent: AgentDefinition,
    agent_path: Path,
    root: Path,
    run_id: str,
    task_markdown_path: Path,
) -> TaskPacket:
    step = next(step for step in workflow.steps if step.id == step_id)
    return TaskPacket(
        run_id=run_id,
        workflow_id=workflow.id,
        step_id=step.id,
        output_language=_output_language(workflow),
        agent_id=agent.id,
        agent_path=repo_relative(agent_path, root),
        prompt_paths=agent.prompt,
        input_artifacts=[item.artifact for item in step.inputs],
        output_artifact_types=[output.artifact_type for output in step.outputs],
        kb_policy=step.kb_policy,
        review_gate=step.review_gate,
        required_contracts=[
            "Do not call LLM providers from project-kb-workflows.",
            "Codex/Kiro is the execution agent for this task packet.",
            "Use only the KB layer allowed by kb_policy.",
            "Every factual claim needs source_refs.",
            "Unsupported claims go to assumptions or evidence_gaps.",
            "Output artifacts must use status: needs_review.",
            "Do not write to Project KB sources or overwrite reviewed docs.",
        ],
        task_markdown_path=repo_relative(task_markdown_path, root),
    )


def _render_task_markdown(
    packet: TaskPacket,
    agent: AgentDefinition,
    root: Path,
) -> str:
    system_meta, system_body = load_prompt_file(root / agent.prompt.system)
    task_meta, task_body = load_prompt_file(root / agent.prompt.task)
    return f"""# Task Packet: {packet.step_id}

## Execution Model

This task is for Codex or Kiro CLI. `project-kb-workflows` only prepared this
packet and does not call any LLM provider.

## Agent

- Agent ID: `{agent.id}`
- Agent name: {agent.name}
- Role: {agent.role}
- Output language: {packet.output_language or "Not specified"}

## KB Policy

- Layer: `{packet.kb_policy.effective_layer}`
- Raw allowed: `{packet.kb_policy.allow_raw}`
- Source refs required: `{packet.kb_policy.require_source_refs}`
- Unsupported claim policy: `{packet.kb_policy.unsupported_claim_policy}`

## Inputs

{_markdown_list(packet.input_artifacts)}

## Outputs

{_markdown_list(packet.output_artifact_types)}

Every output artifact must include `source_refs`, `assumptions`,
`evidence_gaps`, and `status: needs_review`.

## Review Gate

{_render_review_gate(packet)}

## Required Contracts

{_markdown_list(packet.required_contracts)}

## System Prompt

```yaml
{_safe_yaml(system_meta).rstrip()}
```

{system_body}

## Task Prompt

```yaml
{_safe_yaml(task_meta).rstrip()}
```

{task_body}
"""


def _mock_artifact(
    *,
    run_id: str,
    step_id: str,
    agent: AgentDefinition,
    artifact_type: str,
    review_gate_id: str | None,
) -> Artifact:
    content: dict[str, Any]
    if artifact_type in {"requirement_matrix", "compliance_matrix"}:
        content = {
            "summary": "Deterministic mock matrix. No Project KB evidence was queried.",
            "rows": [
                {
                    "id": f"{step_id}-mock-001",
                    "description": "Mock row for validation and renderer testing.",
                    "status": "needs_review",
                    "evidence": "missing",
                }
            ],
        }
    else:
        content = {
            "summary": (
                f"Deterministic mock artifact for step {step_id}. "
                "This is not proposal content."
            )
        }
    return Artifact(
        schema_version="pkbw.artifact/v1",
        artifact_id=f"{step_id}.{artifact_type}",
        artifact_type=artifact_type,
        run_id=run_id,
        status="needs_review",
        created_by=ArtifactCreator(
            type="ai_agent",
            id=agent.id,
            prompt_version=f"{agent.prompt.task}@mock",
        ),
        source_refs=[],
        assumptions=[],
        evidence_gaps=[
            "Mock-run does not query Project KB. Codex/Kiro must supply sourced "
            "evidence during real execution."
        ],
        content=content,
        review=ArtifactReview(
            required=True,
            gate_id=review_gate_id,
            decision="pending",
        ),
    )


def _markdown_list(items: list[str]) -> str:
    if not items:
        return "- None"
    return "\n".join(f"- {item}" for item in items)


def _safe_yaml(data: dict[str, Any]) -> str:
    return dump_yaml(data)


def _output_language(workflow: WorkflowDefinition) -> str | None:
    spec = workflow.inputs.get("output_language")
    if not spec:
        return None
    return str(spec.default) if spec.default is not None else None


def _render_review_gate(packet: TaskPacket) -> str:
    if packet.review_gate is None:
        return "- None"
    gate = packet.review_gate
    roles = ", ".join(gate.required_roles) if gate.required_roles else "None"
    return "\n".join(
        [
            f"- ID: `{gate.id}`",
            f"- Type: `{gate.gate_type}`",
            f"- Required roles: {roles}",
        ]
    )
