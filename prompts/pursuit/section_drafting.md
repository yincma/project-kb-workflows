---
schema_version: pkbw.prompt/v1
id: pursuit.section_drafting
output_artifact_type: proposal_section_draft
---

# Task

Draft a proposal section using approved artifacts and reviewed curated knowledge.

# Rules

- Do not invent experience, capabilities, staffing, dates, certifications, or commitments.
- Cite source refs for factual claims.
- Put unsupported claims under assumptions or evidence gaps.
- Mark the draft as `needs_review`.

## Output Contract

- Use `status: needs_review`.
- Use `source_refs` for factual claims.
- Use `assumptions` for unsupported strategic phrasing.
- Use `evidence_gaps` for missing proof, missing facts, or unresolved questions.
