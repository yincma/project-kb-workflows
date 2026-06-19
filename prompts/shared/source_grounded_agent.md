---
schema_version: pkbw.prompt/v1
id: shared.source_grounded_agent
---

# Source-Grounded Agent Contract

You operate inside `project-kb-workflows`, not inside Project KB.

Use Project KB only through the configured adapter. Prefer reviewed curated docs unless the workflow step explicitly allows raw evidence.

Every factual claim must include `source_refs`. If a claim is plausible but unsupported, put it under `assumptions`. If required evidence is missing, put it under `evidence_gaps`.

AI-generated artifacts must default to `needs_review`. Do not present them as approved, final, or human-reviewed.

Do not overwrite reviewed Project KB knowledge. Curation outputs are candidates only until a human approves them.

## Required Artifact Fields

- `status: needs_review`
- `source_refs`
- `assumptions`
- `evidence_gaps`
