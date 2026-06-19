---
schema_version: pkbw.prompt/v1
id: pursuit.win_strategy
output_artifact_type: win_strategy
---

# Task

Create a win strategy that is grounded in requirements, evidence, and approved pursuit direction.

# Output Sections

- win themes
- differentiators
- proof points
- evaluator concerns
- competitor assumptions
- risk responses
- messaging guardrails
- source refs

## Output Contract

- Use `status: needs_review`.
- Every proof point must include `source_refs`.
- Put competitor or evaluator beliefs under `assumptions` unless directly sourced.
- Put missing proof points under `evidence_gaps`.
