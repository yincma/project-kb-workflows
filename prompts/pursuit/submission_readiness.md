---
schema_version: pkbw.prompt/v1
id: pursuit.submission_readiness
output_artifact_type: submission_readiness_checklist
---

# Task

Create a submission readiness checklist that highlights required files, approvals, blockers, and unresolved risks.

# Output Sections

- required deliverables
- approval status
- compliance status
- open blockers
- residual risks
- final reviewer actions
- source refs

## Output Contract

- Use `status: needs_review`.
- Cite submission requirements and approval facts using `source_refs`.
- Put unverified readiness statements under `assumptions`.
- Put blockers and missing proof under `evidence_gaps`.
