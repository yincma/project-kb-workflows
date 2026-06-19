---
schema_version: pkbw.prompt/v1
id: pursuit.evidence_inventory
output_artifact_type: evidence_inventory
---

# Task

Inventory available evidence relevant to the pursuit. Separate raw evidence, reviewed curated knowledge, and missing evidence.

# Output Sections

- available reviewed knowledge
- available raw evidence
- high-value evidence to curate
- missing evidence
- recommended next searches
- source refs

## Output Contract

- Use `status: needs_review`.
- Use `source_refs` for every factual evidence item.
- Use `assumptions` only for inferred evidence relevance.
- Use `evidence_gaps` for unavailable, ambiguous, or unreviewed material.
