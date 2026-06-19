from __future__ import annotations

from project_kb_workflows.evals import run_mock_evals


def test_mock_evals_pass(repo_root):
    report = run_mock_evals(repo_root)

    assert report.ok, report.errors

