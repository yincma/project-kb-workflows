"""MCP adapter placeholder.

The MVP does not expose or call MCP directly. Codex/Kiro may use Project KB MCP
outside this package while executing generated task packets.
"""

from __future__ import annotations

from pathlib import Path

from project_kb_workflows.models import AdapterStatus, EvidenceRef


class MCPProjectKBAdapter:
    def __init__(self, project_kb_root: Path):
        self.project_kb_root = project_kb_root

    def status(self) -> AdapterStatus:
        return AdapterStatus(
            available=False,
            adapter="mcp",
            project_kb_root=self.project_kb_root.as_posix(),
            errors=["MCP adapter is a placeholder in the MVP"],
        )

    def search(self, query: str, *, layer: str = "curated", top_k: int = 5) -> list[dict]:
        raise NotImplementedError("MCP adapter is a placeholder in the MVP")

    def read(self, ref: EvidenceRef, *, max_chars: int = 4000) -> str:
        raise NotImplementedError("MCP adapter is a placeholder in the MVP")

    def list_sources(self, *, layer: str = "curated") -> list[str]:
        raise NotImplementedError("MCP adapter is a placeholder in the MVP")

    def validate_refs(self, refs: list[EvidenceRef]) -> list[str]:
        raise NotImplementedError("MCP adapter is a placeholder in the MVP")

