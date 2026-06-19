"""Pydantic domain models for workflow contracts."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


SchemaVersion = Literal[
    "pkbw.workflow/v1",
    "pkbw.agent/v1",
    "pkbw.prompt/v1",
    "pkbw.artifact/v1",
    "pkbw.review_gate/v1",
    "pkbw.run/v1",
    "pkbw.task_packet/v1",
]

Layer = Literal["raw", "curated"]
ArtifactStatus = Literal[
    "draft",
    "needs_review",
    "in_review",
    "reviewed",
    "approved",
    "rejected",
    "superseded",
]
ReviewDecision = Literal[
    "pending",
    "approved",
    "approved_with_changes",
    "rejected",
    "waived",
]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)


class InputSpec(StrictModel):
    type: str
    required: bool = True
    default: Any | None = None


class KBPolicy(StrictModel):
    layer: Layer | None = None
    default_layer: Layer | None = None
    allow_raw: bool = False
    require_source_refs: bool = True
    unsupported_claim_policy: str = "assumptions_or_evidence_gaps"

    @property
    def effective_layer(self) -> Layer:
        return self.layer or self.default_layer or "curated"


class ArtifactOutput(StrictModel):
    artifact_type: str
    required: bool = True


class StepInputRef(StrictModel):
    artifact: str


class ReviewGateRef(StrictModel):
    id: str
    gate_type: Literal["advisory", "blocking", "final_approval"] = "advisory"
    required_roles: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def require_roles_for_blocking_gates(self) -> "ReviewGateRef":
        if self.gate_type in {"blocking", "final_approval"} and not self.required_roles:
            raise ValueError("blocking and final_approval review gates require roles")
        return self


class WorkflowStep(StrictModel):
    id: str
    agent: str
    depends_on: list[str] = Field(default_factory=list)
    inputs: list[StepInputRef] = Field(default_factory=list)
    outputs: list[ArtifactOutput]
    kb_policy: KBPolicy = Field(default_factory=KBPolicy)
    review_gate: ReviewGateRef | None = None

    @field_validator("outputs")
    @classmethod
    def outputs_required(cls, value: list[ArtifactOutput]) -> list[ArtifactOutput]:
        if not value:
            raise ValueError("workflow steps must declare at least one output")
        return value


class RuntimeKBConfig(StrictModel):
    mode: Literal["auto", "mcp", "cli", "filesystem"] = "auto"
    default_layer: Layer = "curated"
    raw_allowed_steps: list[str] = Field(default_factory=list)


class ArtifactStoreConfig(StrictModel):
    path: str = ".pkbw/runs"


class RuntimeConfig(StrictModel):
    kb: RuntimeKBConfig = Field(default_factory=RuntimeKBConfig)
    artifact_store: ArtifactStoreConfig = Field(default_factory=ArtifactStoreConfig)


class WorkflowDefinition(StrictModel):
    schema_version: Literal["pkbw.workflow/v1"]
    id: str
    name: str
    description: str | None = None
    inputs: dict[str, InputSpec] = Field(default_factory=dict)
    runtime: RuntimeConfig = Field(default_factory=RuntimeConfig)
    steps: list[WorkflowStep]

    @model_validator(mode="after")
    def validate_graph(self) -> "WorkflowDefinition":
        seen: set[str] = set()
        for step in self.steps:
            if step.id in seen:
                raise ValueError(f"duplicate step id: {step.id}")
            seen.add(step.id)
        for step in self.steps:
            for dependency in step.depends_on:
                if dependency not in seen:
                    raise ValueError(
                        f"step {step.id} depends on unknown step {dependency}"
                    )
        self._assert_acyclic()
        return self

    def _assert_acyclic(self) -> None:
        deps = {step.id: set(step.depends_on) for step in self.steps}
        temporary: set[str] = set()
        permanent: set[str] = set()

        def visit(step_id: str) -> None:
            if step_id in permanent:
                return
            if step_id in temporary:
                raise ValueError(f"workflow graph has a cycle at {step_id}")
            temporary.add(step_id)
            for dep in deps[step_id]:
                visit(dep)
            temporary.remove(step_id)
            permanent.add(step_id)

        for step_id in deps:
            visit(step_id)


class AgentOutputArtifact(StrictModel):
    type: str
    status_default: Literal["draft", "needs_review"] = "needs_review"

    @field_validator("status_default")
    @classmethod
    def ai_outputs_need_review(cls, value: str) -> str:
        if value == "approved":
            raise ValueError("agent outputs cannot default to approved")
        return value


class AgentPromptRefs(StrictModel):
    system: str
    task: str


class AgentDefinition(StrictModel):
    schema_version: Literal["pkbw.agent/v1"]
    id: str
    name: str
    role: str
    input_artifacts: list[str] = Field(default_factory=list)
    output_artifact: AgentOutputArtifact
    kb_policy: KBPolicy
    tools: list[str] = Field(default_factory=list)
    prompt: AgentPromptRefs
    quality_checks: list[str] = Field(default_factory=list)


class PromptDefinition(StrictModel):
    schema_version: Literal["pkbw.prompt/v1"]
    id: str
    output_artifact_type: str | None = None
    body: str

    @field_validator("body")
    @classmethod
    def body_has_contract(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("prompt body cannot be empty")
        return value


class EvidenceRef(StrictModel):
    source_path: str
    heading: str | None = None
    chunk_index: int | None = None
    page_number: int | None = None
    slide_number: int | None = None
    sheet_name: str | None = None
    cell_range: str | None = None


class ArtifactCreator(StrictModel):
    type: Literal["ai_agent", "human", "system"]
    id: str
    prompt_version: str | None = None


class ArtifactReview(StrictModel):
    required: bool = True
    gate_id: str | None = None
    decision: ReviewDecision = "pending"


class Artifact(StrictModel):
    schema_version: Literal["pkbw.artifact/v1"]
    artifact_id: str
    artifact_type: str
    run_id: str
    status: ArtifactStatus = "needs_review"
    created_by: ArtifactCreator
    source_refs: list[EvidenceRef] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    evidence_gaps: list[str] = Field(default_factory=list)
    content: dict[str, Any] = Field(default_factory=dict)
    review: ArtifactReview = Field(default_factory=ArtifactReview)

    @model_validator(mode="after")
    def validate_ai_status(self) -> "Artifact":
        if self.created_by.type == "ai_agent" and self.status == "approved":
            raise ValueError("AI-generated artifacts cannot be approved")
        if "source_refs" not in self.model_fields_set:
            raise ValueError("artifacts must explicitly include source_refs")
        if "assumptions" not in self.model_fields_set:
            raise ValueError("artifacts must explicitly include assumptions")
        if "evidence_gaps" not in self.model_fields_set:
            raise ValueError("artifacts must explicitly include evidence_gaps")
        return self


class ReviewGate(StrictModel):
    schema_version: Literal["pkbw.review_gate/v1"]
    id: str
    name: str
    gate_type: Literal["advisory", "blocking", "final_approval"]
    required_roles: list[str]
    artifacts: list[str]
    decision: ReviewDecision = "pending"
    reviewer_notes: list[str] = Field(default_factory=list)
    created_at: str
    decided_at: str | None = None

    @model_validator(mode="after")
    def require_roles_for_blocking_gates(self) -> "ReviewGate":
        if self.gate_type in {"blocking", "final_approval"} and not self.required_roles:
            raise ValueError("blocking and final_approval review gates require roles")
        return self


class TaskPacket(StrictModel):
    schema_version: Literal["pkbw.task_packet/v1"] = "pkbw.task_packet/v1"
    run_id: str
    workflow_id: str
    step_id: str
    output_language: str | None = None
    agent_id: str
    agent_path: str
    prompt_paths: AgentPromptRefs
    input_artifacts: list[str] = Field(default_factory=list)
    output_artifact_types: list[str]
    kb_policy: KBPolicy
    review_gate: ReviewGateRef | None = None
    required_contracts: list[str]
    task_markdown_path: str


class WorkflowRun(StrictModel):
    schema_version: Literal["pkbw.run/v1"] = "pkbw.run/v1"
    run_id: str
    workflow_id: str
    workflow_path: str
    opportunity_path: str
    project_kb_root: str
    mode: Literal["prepare", "mock-run"]
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
    )
    steps: list[str]
    task_packets: list[str] = Field(default_factory=list)
    artifacts: list[str] = Field(default_factory=list)


class AdapterStatus(StrictModel):
    available: bool
    adapter: str
    project_kb_root: str
    details: dict[str, Any] = Field(default_factory=dict)
    errors: list[str] = Field(default_factory=list)


def normalize_path(value: str | Path) -> str:
    return Path(value).as_posix()
