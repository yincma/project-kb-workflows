from __future__ import annotations

from pathlib import Path
import subprocess

import pytest

from project_kb_workflows.adapters.cli import CLIProjectKBAdapter
from project_kb_workflows.adapters.filesystem import FilesystemProjectKBAdapter
from project_kb_workflows.models import EvidenceRef


def test_filesystem_adapter_status_available(project_kb_fixture):
    status = FilesystemProjectKBAdapter(project_kb_fixture).status()

    assert status.available
    assert status.errors == []


def test_filesystem_adapter_status_reports_missing_root(tmp_path: Path):
    status = FilesystemProjectKBAdapter(tmp_path / "missing").status()

    assert not status.available
    assert status.errors


@pytest.mark.parametrize(
    "adapter_factory",
    [
        FilesystemProjectKBAdapter,
        CLIProjectKBAdapter,
    ],
)
def test_adapters_reject_path_traversal_on_read(adapter_factory, project_kb_fixture):
    adapter = adapter_factory(project_kb_fixture)
    ref = EvidenceRef(source_path="../../etc/passwd")

    with pytest.raises(ValueError, match="escapes Project KB root"):
        adapter.read(ref)


@pytest.mark.parametrize(
    "adapter_factory",
    [
        FilesystemProjectKBAdapter,
        CLIProjectKBAdapter,
    ],
)
def test_adapters_reject_path_traversal_on_validate_refs(
    adapter_factory,
    project_kb_fixture,
):
    adapter = adapter_factory(project_kb_fixture)
    ref = EvidenceRef(source_path="../../etc/passwd")

    with pytest.raises(ValueError, match="escapes Project KB root"):
        adapter.validate_refs([ref])


@pytest.mark.parametrize(
    "adapter_factory",
    [
        FilesystemProjectKBAdapter,
        CLIProjectKBAdapter,
    ],
)
def test_adapters_raise_file_not_found_on_read(adapter_factory, project_kb_fixture):
    adapter = adapter_factory(project_kb_fixture)
    ref = EvidenceRef(source_path="docs/missing.md")

    with pytest.raises(FileNotFoundError):
        adapter.read(ref)


def test_cli_adapter_search_parses_json(project_kb_fixture, monkeypatch):
    adapter = CLIProjectKBAdapter(project_kb_fixture)

    def fake_run(args):
        return subprocess.CompletedProcess(
            args=args,
            returncode=0,
            stdout='[{"title": "Result"}]',
            stderr="",
        )

    monkeypatch.setattr(adapter, "_run", fake_run)

    assert adapter.search("query") == [{"title": "Result"}]


def test_cli_adapter_search_rejects_invalid_json(project_kb_fixture, monkeypatch):
    adapter = CLIProjectKBAdapter(project_kb_fixture)

    def fake_run(args):
        return subprocess.CompletedProcess(
            args=args,
            returncode=0,
            stdout="not json",
            stderr="",
        )

    monkeypatch.setattr(adapter, "_run", fake_run)

    with pytest.raises(RuntimeError, match="valid JSON"):
        adapter.search("query")
