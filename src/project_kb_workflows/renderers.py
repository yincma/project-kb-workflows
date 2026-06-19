"""Render artifacts for humans."""

from __future__ import annotations

import csv
import io
from typing import Any

from .constants import MATRIX_ARTIFACT_TYPES
from .models import Artifact


def render_artifact_markdown(artifact: Artifact) -> str:
    lines = [
        f"# {artifact.artifact_type}",
        "",
        f"- Artifact ID: `{artifact.artifact_id}`",
        f"- Run ID: `{artifact.run_id}`",
        f"- Status: `{artifact.status}`",
        "",
        "## Content",
        "",
    ]
    for key, value in artifact.content.items():
        lines.append(f"### {key}")
        lines.append("")
        lines.extend(_render_value(value))
        lines.append("")
    lines.extend(
        [
            "## Source References",
            "",
            *_render_list([ref.model_dump(exclude_none=True) for ref in artifact.source_refs]),
            "",
            "## Assumptions",
            "",
            *_render_list(artifact.assumptions),
            "",
            "## Evidence Gaps",
            "",
            *_render_list(artifact.evidence_gaps),
            "",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def render_artifact_csv(artifact: Artifact) -> str | None:
    if artifact.artifact_type not in MATRIX_ARTIFACT_TYPES:
        return None
    rows = artifact.content.get("rows", [])
    if not isinstance(rows, list) or not rows:
        return None
    fieldnames: list[str] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        for key in row:
            if key not in fieldnames:
                fieldnames.append(key)
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        if isinstance(row, dict):
            writer.writerow(row)
    return buffer.getvalue()


def _render_value(value: Any) -> list[str]:
    if isinstance(value, list):
        return _render_list(value)
    if isinstance(value, dict):
        return [f"- {key}: {item}" for key, item in value.items()]
    return [str(value)]


def _render_list(values: list[Any]) -> list[str]:
    if not values:
        return ["- None"]
    rendered: list[str] = []
    for value in values:
        if isinstance(value, dict):
            rendered.append(
                "- "
                + ", ".join(f"{key}={item!r}" for key, item in value.items())
            )
        else:
            rendered.append(f"- {value}")
    return rendered

