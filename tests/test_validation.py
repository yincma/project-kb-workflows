from __future__ import annotations

from pathlib import Path

from project_kb_workflows.io import dump_yaml, load_yaml_file
from project_kb_workflows.validation import (
    validate_agent,
    validate_artifact,
    validate_workflow,
)


def test_mvp_workflow_validates(repo_root):
    report = validate_workflow(
        repo_root / "workflows" / "pursuit" / "rfp_pursuit_mvp.yaml",
        repo_root,
    )

    assert report.ok, report.errors


def test_raw_policy_rejects_unapproved_raw_step(tmp_path: Path, repo_root):
    source = load_yaml_file(repo_root / "workflows" / "pursuit" / "rfp_pursuit_mvp.yaml")
    source["steps"][5]["kb_policy"]["layer"] = "raw"
    source["steps"][5]["kb_policy"]["allow_raw"] = True
    target = tmp_path / "bad_workflow.yaml"
    target.write_text(dump_yaml(source), encoding="utf-8")

    report = validate_workflow(target, repo_root)

    assert not report.ok
    assert "not in the approved raw step allowlist" in "\n".join(report.errors)


def test_missing_prompt_path_fails(tmp_path: Path, repo_root):
    source = load_yaml_file(repo_root / "agents" / "rfp_analyst.agent.yaml")
    source["prompt"]["task"] = "prompts/pursuit/missing.md"
    target = tmp_path / "bad.agent.yaml"
    target.write_text(dump_yaml(source), encoding="utf-8")

    report = validate_agent(target, repo_root)

    assert not report.ok
    assert "prompt path does not exist" in "\n".join(report.errors)


def test_ai_approved_artifact_fails(tmp_path: Path, repo_root):
    source = load_yaml_file(repo_root / "templates" / "artifacts" / "base_artifact.yaml")
    source["status"] = "approved"
    source["created_by"]["type"] = "ai_agent"
    target = tmp_path / "approved.yaml"
    target.write_text(dump_yaml(source), encoding="utf-8")

    report = validate_artifact(target)

    assert not report.ok
    assert "AI-generated artifacts cannot be approved" in "\n".join(report.errors)

