"""Filesystem-only Project KB adapter."""

from __future__ import annotations

from pathlib import Path

from project_kb_workflows.models import AdapterStatus, EvidenceRef


class FilesystemProjectKBAdapter:
    def __init__(self, project_kb_root: Path):
        self.project_kb_root = project_kb_root

    def status(self) -> AdapterStatus:
        checks = {
            "root": self.project_kb_root.exists(),
            "docs": (self.project_kb_root / "docs").is_dir(),
            "sources": (self.project_kb_root / "sources").is_dir(),
            "curated_config": (self.project_kb_root / "kb" / "config.yaml").is_file(),
            "raw_config": (self.project_kb_root / "kb" / "config.raw.yaml").is_file(),
        }
        errors = [f"missing {name}" for name, ok in checks.items() if not ok]
        return AdapterStatus(
            available=not errors,
            adapter="filesystem",
            project_kb_root=self.project_kb_root.as_posix(),
            details=checks,
            errors=errors,
        )

    def search(self, query: str, *, layer: str = "curated", top_k: int = 5) -> list[dict]:
        raise NotImplementedError("filesystem adapter does not search Project KB indexes")

    def read(self, ref: EvidenceRef, *, max_chars: int = 4000) -> str:
        path = self.project_kb_root / ref.source_path
        if not path.is_file():
            raise FileNotFoundError(f"source_ref path not found: {ref.source_path}")
        if not _is_safe_read_path(path, self.project_kb_root):
            raise ValueError(f"source_ref escapes Project KB root: {ref.source_path}")
        return path.read_text(encoding="utf-8", errors="replace")[:max_chars]

    def list_sources(self, *, layer: str = "curated") -> list[str]:
        base = self.project_kb_root / ("docs" if layer == "curated" else "sources")
        if not base.is_dir():
            return []
        return sorted(
            path.relative_to(self.project_kb_root).as_posix()
            for path in base.rglob("*")
            if path.is_file()
        )

    def validate_refs(self, refs: list[EvidenceRef]) -> list[str]:
        errors: list[str] = []
        for ref in refs:
            path = self.project_kb_root / ref.source_path
            if not path.exists():
                errors.append(f"missing source_ref path: {ref.source_path}")
            elif not _is_safe_read_path(path, self.project_kb_root):
                errors.append(f"source_ref escapes Project KB root: {ref.source_path}")
        return errors


def _is_safe_read_path(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True

