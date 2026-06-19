"""File loading helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


class FileFormatError(ValueError):
    """Raised when a workflow package file cannot be parsed."""


def load_yaml_file(path: Path) -> dict[str, Any]:
    try:
        loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise FileFormatError(f"{path}: invalid YAML: {exc}") from exc
    if not isinstance(loaded, dict):
        raise FileFormatError(f"{path}: expected a YAML mapping")
    return loaded


def dump_yaml(data: Any) -> str:
    return yaml.safe_dump(
        data,
        sort_keys=False,
        allow_unicode=True,
        default_flow_style=False,
    )


def load_prompt_file(path: Path) -> tuple[dict[str, Any], str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise FileFormatError(f"{path}: prompt must start with YAML frontmatter")
    try:
        _, frontmatter, body = text.split("---", 2)
    except ValueError as exc:
        raise FileFormatError(f"{path}: prompt frontmatter is not closed") from exc
    try:
        metadata = yaml.safe_load(frontmatter) or {}
    except yaml.YAMLError as exc:
        raise FileFormatError(f"{path}: invalid prompt frontmatter: {exc}") from exc
    if not isinstance(metadata, dict):
        raise FileFormatError(f"{path}: prompt frontmatter must be a mapping")
    return metadata, body.lstrip("\n")


def repo_relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()

