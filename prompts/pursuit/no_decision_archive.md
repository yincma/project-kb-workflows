---
schema_version: pkbw.prompt/v1
id: pursuit.no_decision_archive
output_artifact_type: pursuit_archive_note
---

# Task

Create a no-decision archive note for a pursuit that is paused, abandoned, or waiting for an external decision.

# Execution Contract

- Use reviewed curated Project KB knowledge by default.
- Do not query raw evidence unless a future workflow explicitly allows it.
- Do not invent client decisions, dates, commitments, or outcomes.
- Every factual claim must include `source_refs`.
- Unsupported content must be placed under `assumptions` or `evidence_gaps`.
- The artifact status must be `needs_review`.

# Required Output

- archive summary
- last known pursuit state
- unresolved decisions
- reusable lessons
- follow-up triggers
- source_refs
- assumptions
- evidence_gaps
