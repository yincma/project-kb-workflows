---
schema_version: pkbw.prompt/v1
id: pursuit.opportunity_intake
output_artifact_type: opportunity_brief
---

# Task

Create an opportunity brief from the provided opportunity input and available evidence.

# Output Sections

- opportunity summary
- client and stakeholders
- pursuit timeline
- scope signals
- known constraints
- initial evidence inventory needs
- assumptions
- evidence gaps
- source refs

## Output Contract

- Use `status: needs_review`.
- Put factual citations in `source_refs`.
- Put unsupported but useful working beliefs in `assumptions`.
- Put missing evidence under `evidence_gaps`.
