"""Path safety helpers for Project KB adapters."""

from __future__ import annotations

from pathlib import Path


def ensure_within_root(root: Path, source_path: str, *, must_exist: bool = False) -> Path:
    """Resolve a source path and ensure it stays inside the Project KB root."""

    resolved_root = root.resolve()
    resolved_path = (resolved_root / source_path).resolve()
    try:
        resolved_path.relative_to(resolved_root)
    except ValueError as exc:
        raise ValueError(f"source_ref escapes Project KB root: {source_path}") from exc
    if must_exist and not resolved_path.exists():
        raise FileNotFoundError(f"source_ref path not found: {source_path}")
    return resolved_path
