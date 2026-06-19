from __future__ import annotations

from typer.testing import CliRunner

from project_kb_workflows.cli import app


runner = CliRunner()


def test_cli_workflows_list(repo_root, monkeypatch):
    monkeypatch.chdir(repo_root)
    result = runner.invoke(app, ["workflows", "list"])

    assert result.exit_code == 0
    assert "pursuit.rfp.mvp" in result.output


def test_cli_agents_list(repo_root, monkeypatch):
    monkeypatch.chdir(repo_root)
    result = runner.invoke(app, ["agents", "list"])

    assert result.exit_code == 0
    assert "rfp_analyst" in result.output


def test_cli_validate_workflow(repo_root, monkeypatch):
    monkeypatch.chdir(repo_root)
    result = runner.invoke(
        app,
        ["validate", "workflow", "workflows/pursuit/rfp_pursuit_mvp.yaml"],
    )

    assert result.exit_code == 0
    assert "OK" in result.output


def test_cli_dry_run(repo_root, project_kb_fixture, monkeypatch):
    monkeypatch.chdir(repo_root)
    result = runner.invoke(
        app,
        [
            "run",
            "workflows/pursuit/rfp_pursuit_mvp.yaml",
            "--project-kb-root",
            project_kb_fixture.as_posix(),
            "--opportunity",
            "examples/synthetic_rfp_pursuit/opportunity.yaml",
            "--dry-run",
        ],
    )

    assert result.exit_code == 0
    assert "workflow_id: pursuit.rfp.mvp" in result.output


def test_cli_validate_package_supports_root_from_other_directory(
    tmp_path,
    repo_root,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(
        app,
        [
            "validate",
            "package",
            "--root",
            repo_root.as_posix(),
        ],
    )

    assert result.exit_code == 0
    assert "OK" in result.output
