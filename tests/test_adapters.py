from __future__ import annotations

from pathlib import Path

from project_kb_workflows.adapters.filesystem import FilesystemProjectKBAdapter


def test_filesystem_adapter_status_available(project_kb_fixture):
    status = FilesystemProjectKBAdapter(project_kb_fixture).status()

    assert status.available
    assert status.errors == []


def test_filesystem_adapter_status_reports_missing_root(tmp_path: Path):
    status = FilesystemProjectKBAdapter(tmp_path / "missing").status()

    assert not status.available
    assert status.errors

