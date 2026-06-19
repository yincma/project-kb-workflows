---
schema_version: pkbw.prompt/v1
id: pursuit.compliance_matrix
output_artifact_type: compliance_matrix
---

# Task

Map each requirement to compliance status and response evidence.

# Output Columns

- requirement id
- compliance status
- response approach
- supporting evidence
- owner
- risk
- follow-up action
- source refs

## Output Contract

- Use `status: needs_review`.
- Every compliance claim must include `source_refs`.
- Put tentative compliance interpretation under `assumptions`.
- Put unproven or missing compliance evidence under `evidence_gaps`.
