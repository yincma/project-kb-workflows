---
schema_version: pkbw.prompt/v1
id: pursuit.rfp_analysis
output_artifact_type: rfp_analysis
---

# Task

Analyze the RFP and extract the pursuit-relevant facts and decision points.

# Output Sections

- executive summary
- submission instructions
- key dates
- scope
- evaluation criteria
- mandatory requirements
- commercial constraints
- risks
- open questions
- assumptions
- evidence gaps
- source refs

## Output Contract

- Use `status: needs_review`.
- Use `source_refs` for dates, requirements, instructions, risks, and evaluation criteria.
- Use `assumptions` for inferred pursuit implications.
- Use `evidence_gaps` for missing RFP details or contradictory evidence.
