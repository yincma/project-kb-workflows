from __future__ import annotations

from pathlib import Path

from project_kb_workflows.runner import dry_run, prepare_run


def test_dry_run_does_not_write_run_directory(repo_root, project_kb_fixture, tmp_path):
    workflow = repo_root / "workflows" / "pursuit" / "rfp_pursuit_mvp.yaml"
    opportunity = repo_root / "examples" / "synthetic_rfp_pursuit" / "opportunity.yaml"

    result = dry_run(
        workflow,
        root=repo_root,
        project_kb_root=project_kb_fixture,
        opportunity_path=opportunity,
    )

    assert result["workflow_id"] == "pursuit.rfp.mvp"
    assert result["steps"][0]["id"] == "opportunity_intake"


def test_prepare_generates_task_packets(repo_root, project_kb_fixture):
    workflow = repo_root / "workflows" / "pursuit" / "rfp_pursuit_mvp.yaml"
    opportunity = repo_root / "examples" / "synthetic_rfp_pursuit" / "opportunity.yaml"

    run = prepare_run(
        workflow,
        root=repo_root,
        project_kb_root=project_kb_fixture,
        opportunity_path=opportunity,
        mode="prepare",
    )

    run_dir = repo_root / ".pkbw" / "runs" / run.run_id
    assert (run_dir / "run.yaml").exists()
    assert (run_dir / "tasks" / "rfp_analysis.task.yaml").exists()
    assert (run_dir / "tasks" / "rfp_analysis.md").exists()
    assert not list((run_dir / "artifacts").glob("*.yaml"))


def test_mock_run_writes_artifacts_and_renders(repo_root, project_kb_fixture):
    workflow = repo_root / "workflows" / "pursuit" / "rfp_pursuit_mvp.yaml"
    opportunity = repo_root / "examples" / "synthetic_rfp_pursuit" / "opportunity.yaml"

    run = prepare_run(
        workflow,
        root=repo_root,
        project_kb_root=project_kb_fixture,
        opportunity_path=opportunity,
        mode="mock-run",
    )

    run_dir = repo_root / ".pkbw" / "runs" / run.run_id
    assert (run_dir / "artifacts" / "requirement_matrix.requirement_matrix.yaml").exists()
    assert (run_dir / "renders" / "csv" / "requirement_matrix.requirement_matrix.csv").exists()
    assert not (repo_root / "tests" / "fixtures" / "project_kb" / ".pkbw").exists()

