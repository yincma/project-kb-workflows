"""Read-only Project KB adapter protocol."""

from __future__ import annotations

from typing import Protocol

from project_kb_workflows.models import AdapterStatus, EvidenceRef


class ProjectKBAdapter(Protocol):
    def status(self) -> AdapterStatus:
        ...

    def search(self, query: str, *, layer: str = "curated", top_k: int = 5) -> list[dict]:
        ...

    def read(self, ref: EvidenceRef, *, max_chars: int = 4000) -> str:
        ...

    def list_sources(self, *, layer: str = "curated") -> list[str]:
        ...

    def validate_refs(self, refs: list[EvidenceRef]) -> list[str]:
        ...

