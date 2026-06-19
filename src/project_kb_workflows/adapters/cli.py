"""Safe read-only CLI fallback adapter for Project KB."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from ..models import AdapterStatus, EvidenceRef
from ._safety import ensure_within_root


class CLIProjectKBAdapter:
    def __init__(self, project_kb_root: Path, timeout_seconds: int = 60):
        self.project_kb_root = project_kb_root
        self.timeout_seconds = timeout_seconds

    def status(self) -> AdapterStatus:
        if not self.project_kb_root.exists():
            return AdapterStatus(
                available=False,
                adapter="cli",
                project_kb_root=self.project_kb_root.as_posix(),
                errors=["Project KB root does not exist"],
            )
        result = self._run(["uv", "run", "project-kb-doctor", "--config", "kb/config.yaml"])
        return AdapterStatus(
            available=result.returncode == 0,
            adapter="cli",
            project_kb_root=self.project_kb_root.as_posix(),
            details={
                "returncode": result.returncode,
                "stdout": result.stdout[-2000:],
                "stderr": result.stderr[-2000:],
            },
            errors=[] if result.returncode == 0 else ["project-kb-doctor failed"],
        )

    def search(self, query: str, *, layer: str = "curated", top_k: int = 5) -> list[dict]:
        config = "kb/config.raw.yaml" if layer == "raw" else "kb/config.yaml"
        result = self._run(
            [
                "uv",
                "run",
                "project-kb-query",
                query,
                "--config",
                config,
                "--json",
                "--top-k",
                str(top_k),
            ]
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or "project-kb-query failed")
        try:
            parsed = json.loads(result.stdout)
        except json.JSONDecodeError as exc:
            raise RuntimeError("project-kb-query did not return valid JSON") from exc
        if isinstance(parsed, list):
            return parsed
        if isinstance(parsed, dict):
            return [parsed]
        raise RuntimeError("project-kb-query JSON must be an object or list")

    def read(self, ref: EvidenceRef, *, max_chars: int = 4000) -> str:
        path = ensure_within_root(
            self.project_kb_root,
            ref.source_path,
            must_exist=True,
        )
        if not path.is_file():
            raise FileNotFoundError(f"source_ref path not found: {ref.source_path}")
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
            path = ensure_within_root(self.project_kb_root, ref.source_path)
            if not path.exists():
                errors.append(f"missing source_ref path: {ref.source_path}")
        return errors

    def _run(self, args: list[str]) -> subprocess.CompletedProcess[str]:
        if any(not isinstance(arg, str) or not arg for arg in args):
            raise ValueError("CLI adapter args must be non-empty strings")
        return subprocess.run(
            args,
            cwd=self.project_kb_root,
            shell=False,
            text=True,
            capture_output=True,
            timeout=self.timeout_seconds,
            check=False,
        )
