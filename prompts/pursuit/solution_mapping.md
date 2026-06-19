---
schema_version: pkbw.prompt/v1
id: pursuit.solution_mapping
output_artifact_type: solution_mapping
---

# Task

Map requirements and win themes to solution components, delivery capabilities, and reusable evidence.

# Output Columns

- requirement id
- solution component
- delivery approach
- reusable proof point
- evidence ref
- owner
- risk
- assumption or gap

## Output Contract

- Use `status: needs_review`.
- Every solution capability and delivery claim must include `source_refs`.
- Put inferred fit, staffing, or implementation approach under `assumptions`.
- Put unsupported capability claims under `evidence_gaps`.
