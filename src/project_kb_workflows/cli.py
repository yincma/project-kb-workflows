"""Typer CLI for validating and preparing Project KB workflows."""

from __future__ import annotations

from pathlib import Path

import typer

from .adapters.filesystem import FilesystemProjectKBAdapter
from .evals import run_mock_evals
from .io import dump_yaml
from .runner import dry_run, prepare_run
from .schema_generation import generate_json_schemas
from .validation import (
    ValidationFailure,
    load_agent,
    load_workflow,
    summarize_agent,
    summarize_workflow,
    validate_agent,
    validate_artifact,
    validate_package,
    validate_workflow,
)

app = typer.Typer(help="Project KB workflow validator and task packager.")
workflows_app = typer.Typer(help="List and inspect workflow definitions.")
agents_app = typer.Typer(help="List and inspect agent definitions.")
validate_app = typer.Typer(help="Validate workflow package files.")
schemas_app = typer.Typer(help="Generate machine JSON schemas.")
eval_app = typer.Typer(help="Run deterministic mock evals.")

app.add_typer(workflows_app, name="workflows")
app.add_typer(agents_app, name="agents")
app.add_typer(validate_app, name="validate")
app.add_typer(schemas_app, name="schemas")
app.add_typer(eval_app, name="eval")


def _root(root: Path | None = None) -> Path:
    return (root or Path.cwd()).resolve()


def _resolve_path(path: Path, root: Path) -> Path:
    return path if path.is_absolute() else root / path


def _print_report(report) -> None:
    if report.ok:
        typer.echo("OK")
        for warning in report.warnings:
            typer.echo(f"warning: {warning}")
        return
    for error in report.errors:
        typer.echo(f"error: {error}", err=True)
    raise typer.Exit(1)


@workflows_app.command("list")
def workflows_list(root: Path = typer.Option(None, "--root")) -> None:
    root = _root(root)
    for path in sorted((root / "workflows").rglob("*.yaml")):
        item = summarize_workflow(path, root)
        typer.echo(f"{item['id']}\t{item['path']}\t{item['steps']} steps")


@workflows_app.command("show")
def workflows_show(path: Path, root: Path = typer.Option(None, "--root")) -> None:
    root = _root(root)
    workflow = load_workflow(_resolve_path(path, root))
    typer.echo(dump_yaml(workflow.model_dump()))


@agents_app.command("list")
def agents_list(root: Path = typer.Option(None, "--root")) -> None:
    root = _root(root)
    for path in sorted((root / "agents").glob("*.agent.yaml")):
        item = summarize_agent(path, root)
        typer.echo(f"{item['id']}\t{item['path']}\t{item['artifact']}")


@agents_app.command("show")
def agents_show(path: Path, root: Path = typer.Option(None, "--root")) -> None:
    root = _root(root)
    agent = load_agent(_resolve_path(path, root))
    typer.echo(dump_yaml(agent.model_dump()))


@validate_app.command("workflow")
def validate_workflow_command(
    path: Path,
    root: Path = typer.Option(None, "--root"),
) -> None:
    root = _root(root)
    _print_report(validate_workflow(_resolve_path(path, root), root))


@validate_app.command("agent")
def validate_agent_command(
    path: Path,
    root: Path = typer.Option(None, "--root"),
) -> None:
    root = _root(root)
    _print_report(validate_agent(_resolve_path(path, root), root))


@validate_app.command("artifact")
def validate_artifact_command(
    path: Path,
    root: Path = typer.Option(None, "--root"),
) -> None:
    root = _root(root)
    _print_report(validate_artifact(_resolve_path(path, root)))


@validate_app.command("package")
def validate_package_command(root: Path = typer.Option(None, "--root")) -> None:
    _print_report(validate_package(_root(root)))


@schemas_app.command("generate")
def schemas_generate(
    output_dir: Path = Path("schemas/generated"),
    root: Path = typer.Option(None, "--root"),
) -> None:
    root = _root(root)
    written = generate_json_schemas(_resolve_path(output_dir, root))
    for path in written:
        typer.echo(path.as_posix())


@eval_app.command("mock")
def eval_mock(root: Path = typer.Option(None, "--root")) -> None:
    _print_report(run_mock_evals(_root(root)))


@app.command("run")
def run_command(
    workflow: Path,
    project_kb_root: Path = typer.Option(..., "--project-kb-root"),
    opportunity: Path = typer.Option(..., "--opportunity"),
    dry_run_flag: bool = typer.Option(False, "--dry-run"),
    mock_run: bool = typer.Option(False, "--mock-run"),
    prepare: bool = typer.Option(False, "--prepare"),
    root: Path = typer.Option(None, "--root"),
) -> None:
    selected = [dry_run_flag, mock_run, prepare]
    if sum(1 for item in selected if item) != 1:
        typer.echo("Choose exactly one of --dry-run, --mock-run, or --prepare", err=True)
        raise typer.Exit(2)

    root = _root(root)
    workflow = _resolve_path(workflow, root)
    project_kb_root = _resolve_path(project_kb_root, root)
    opportunity = _resolve_path(opportunity, root)
    kb_status = FilesystemProjectKBAdapter(project_kb_root).status()
    if not kb_status.available:
        for error in kb_status.errors:
            typer.echo(f"error: Project KB {error}", err=True)
        raise typer.Exit(1)

    try:
        if dry_run_flag:
            typer.echo(
                dump_yaml(
                    dry_run(
                        workflow,
                        root=root,
                        project_kb_root=project_kb_root,
                        opportunity_path=opportunity,
                    )
                )
            )
            return
        run = prepare_run(
            workflow,
            root=root,
            project_kb_root=project_kb_root,
            opportunity_path=opportunity,
            mode="mock-run" if mock_run else "prepare",
        )
    except ValidationFailure as exc:
        for error in exc.errors:
            typer.echo(f"error: {error}", err=True)
        raise typer.Exit(1) from exc

    typer.echo(dump_yaml(run.model_dump()))


if __name__ == "__main__":
    app()
