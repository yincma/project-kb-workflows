"""Generate JSON Schema files from Pydantic models."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Type

from pydantic import BaseModel

from .models import (
    AgentDefinition,
    Artifact,
    PromptDefinition,
    ReviewGate,
    TaskPacket,
    WorkflowDefinition,
    WorkflowRun,
)


SCHEMA_MODELS: dict[str, Type[BaseModel]] = {
    "workflow.schema.json": WorkflowDefinition,
    "agent.schema.json": AgentDefinition,
    "prompt.schema.json": PromptDefinition,
    "artifact.schema.json": Artifact,
    "review_gate.schema.json": ReviewGate,
    "task_packet.schema.json": TaskPacket,
    "run.schema.json": WorkflowRun,
}


def generate_json_schemas(output_dir: Path) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for filename, model in SCHEMA_MODELS.items():
        path = output_dir / filename
        path.write_text(
            json.dumps(model.model_json_schema(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        written.append(path)
    return written

