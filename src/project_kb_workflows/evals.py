"""Mock eval runner for prompt and task-packet contracts."""

from __future__ import annotations

from pathlib import Path

from .io import load_prompt_file
from .validation import ValidationReport, validate_workflow


REQUIRED_PROMPT_TERMS = [
    "source_refs",
    "assumptions",
    "evidence_gaps",
]


def run_mock_evals(root: Path) -> ValidationReport:
    report = ValidationReport()
    for path in sorted((root / "prompts").rglob("*.md")):
        try:
            _, body = load_prompt_file(path)
        except Exception as exc:
            report.add_error(f"{path}: {exc}")
            continue
        lower = body.lower()
        for term in REQUIRED_PROMPT_TERMS:
            if term not in lower:
                report.add_error(f"{path}: missing required prompt term {term!r}")
    mvp = root / "workflows" / "pursuit" / "rfp_pursuit_mvp.yaml"
    report.extend(validate_workflow(mvp, root))
    return report

