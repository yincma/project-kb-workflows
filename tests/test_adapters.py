from __future__ import annotations

from pathlib import Path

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
