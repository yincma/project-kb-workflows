"""Mock eval runner for prompt and task-packet contracts."""

from __future__ import annotations

from pathlib import Path

from .io import load_prompt_file, load_yaml_file
from .validation import ValidationReport, validate_workflow


REQUIRED_PROMPT_TERMS = [
    "source_refs",
    "assumptions",
    "evidence_gaps",
]


def run_mock_evals(root: Path) -> ValidationReport:
    report = ValidationReport()
    _validate_mock_cases(root, report)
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


def _validate_mock_cases(root: Path, report: ValidationReport) -> None:
    path = root / "evals" / "mock_cases.yaml"
    try:
        cases_file = load_yaml_file(path)
    except Exception as exc:
        report.add_error(f"{path}: {exc}")
        return
    cases = cases_file.get("cases")
    if not isinstance(cases, list) or not cases:
        report.add_error(f"{path}: cases must be a non-empty list")
        return
    seen: set[str] = set()
    for item in cases:
        if not isinstance(item, dict):
            report.add_error(f"{path}: each case must be a mapping")
            continue
        case_id = item.get("id")
        if not case_id:
            report.add_error(f"{path}: each case requires id")
        elif case_id in seen:
            report.add_error(f"{path}: duplicate case id {case_id}")
        else:
            seen.add(case_id)
        if not item.get("description"):
            report.add_error(f"{path}: case {case_id} requires description")
