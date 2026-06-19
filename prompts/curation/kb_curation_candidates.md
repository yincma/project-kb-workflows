---
schema_version: pkbw.prompt/v1
id: curation.kb_curation_candidates
output_artifact_type: kb_curation_candidates
---

# Task

Propose reusable knowledge candidates for Project KB docs.

# Rules

- Candidates are staged proposals only.
- Do not overwrite reviewed Project KB notes.
- Include target path suggestions.
- Include source refs for factual content.
- Mark every candidate as `needs_review`.
- Put weak or unsupported reusable claims under assumptions or evidence gaps.

## Output Contract

- Use `status: needs_review`.
- Use `source_refs` for every proposed reusable factual claim.
- Put reusable but unproven patterns under `assumptions`.
- Put missing evidence under `evidence_gaps`.
