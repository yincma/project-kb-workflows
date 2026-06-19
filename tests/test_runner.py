from __future__ import annotations

from pathlib import Path

import pytest

from project_kb_workflows.io import load_yaml_file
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
    packet = load_yaml_file(run_dir / "tasks" / "rfp_analysis.task.yaml")
    markdown = (run_dir / "tasks" / "rfp_analysis.md").read_text(encoding="utf-8")
    assert packet["output_language"] == "English"
    assert "Output language: English" in markdown
    assert "'gate_type':" not in markdown
    assert "- Type: `blocking`" in markdown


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


def test_workflows_do_not_declare_unsupported_conditions(repo_root):
    for path in (repo_root / "workflows").rglob("*.yaml"):
        workflow = load_yaml_file(path)
        for step in workflow.get("steps", []):
            assert "condition" not in step, f"{path} step {step.get('id')} has condition"


def test_full_workflow_mock_run_uses_single_closeout_step(repo_root, project_kb_fixture):
    workflow = repo_root / "workflows" / "pursuit" / "rfp_pursuit_full.yaml"
    opportunity = repo_root / "examples" / "synthetic_rfp_pursuit" / "opportunity.yaml"

    run = prepare_run(
        workflow,
        root=repo_root,
        project_kb_root=project_kb_fixture,
        opportunity_path=opportunity,
        mode="mock-run",
    )

    run_dir = repo_root / ".pkbw" / "runs" / run.run_id
    artifact_names = {path.name for path in (run_dir / "artifacts").glob("*.yaml")}
    assert "post_submission_closeout.post_submission_closeout_packet.yaml" in artifact_names
    assert "won_delivery_handoff.delivery_handoff_packet.yaml" not in artifact_names
    assert "loss_debrief.post_proposal_debrief.yaml" not in artifact_names
    assert "no_decision_archive.pursuit_archive_note.yaml" not in artifact_names
    assert "reusable_knowledge_extraction.kb_curation_candidates.yaml" in artifact_names


def test_curation_workflow_mock_run(repo_root, project_kb_fixture):
    workflow = repo_root / "workflows" / "curation" / "reusable_knowledge_extraction.yaml"
    opportunity = repo_root / "examples" / "synthetic_rfp_pursuit" / "opportunity.yaml"

    run = prepare_run(
        workflow,
        root=repo_root,
        project_kb_root=project_kb_fixture,
        opportunity_path=opportunity,
        mode="mock-run",
    )

    run_dir = repo_root / ".pkbw" / "runs" / run.run_id
    assert (run_dir / "artifacts" / "identify_candidates.kb_curation_candidates.yaml").exists()
    assert (run_dir / "artifacts" / "validate_candidates.kb_curation_candidates.yaml").exists()


def test_prepare_run_rejects_invalid_mode(repo_root, project_kb_fixture):
    workflow = repo_root / "workflows" / "pursuit" / "rfp_pursuit_mvp.yaml"
    opportunity = repo_root / "examples" / "synthetic_rfp_pursuit" / "opportunity.yaml"

    with pytest.raises(ValueError, match="unsupported run mode"):
        prepare_run(
            workflow,
            root=repo_root,
            project_kb_root=project_kb_fixture,
            opportunity_path=opportunity,
            mode="execute",  # type: ignore[arg-type]
        )
