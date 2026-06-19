---
schema_version: pkbw.prompt/v1
id: pursuit.requirement_matrix
output_artifact_type: requirement_matrix
---

# Task

Convert RFP requirements into normalized requirement rows.

# Output Columns

- requirement id
- requirement text
- category
- priority
- mandatory flag
- response owner
- evidence refs
- assumptions
- evidence gaps

## Output Contract

- Use `status: needs_review`.
- Each requirement row must include `source_refs`.
- Put inferred priority or owner guesses under `assumptions`.
- Put missing requirement evidence under `evidence_gaps`.
