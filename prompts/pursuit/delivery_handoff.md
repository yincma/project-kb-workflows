---
schema_version: pkbw.prompt/v1
id: pursuit.delivery_handoff
output_artifact_type: delivery_handoff_packet
---

# Task

Convert proposal commitments and assumptions into a delivery handoff packet.

# Output Sections

- committed scope
- proposed approach
- assumptions
- risks
- dependencies
- owners
- evidence refs
- delivery kickoff questions

## Output Contract

- Use `status: needs_review`.
- Use `source_refs` for proposal commitments, scope, dates, and dependencies.
- Put inferred delivery expectations under `assumptions`.
- Put missing delivery evidence under `evidence_gaps`.
