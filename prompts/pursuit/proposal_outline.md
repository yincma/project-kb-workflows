---
schema_version: pkbw.prompt/v1
id: pursuit.proposal_outline
output_artifact_type: proposal_outline
---

# Task

Create a proposal outline aligned to RFP instructions, evaluation criteria, compliance needs, and win strategy.

# Output Sections

- proposed table of contents
- section purpose
- mapped requirements
- win theme coverage
- required evidence
- owner suggestions
- review checkpoints

## Output Contract

- Use `status: needs_review`.
- Map sections to requirements and evidence using `source_refs`.
- Put inferred reviewer priorities under `assumptions`.
- Put missing sections, proof points, or owners under `evidence_gaps`.
