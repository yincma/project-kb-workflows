---
schema_version: pkbw.prompt/v1
id: pursuit.bid_no_bid
output_artifact_type: bid_no_bid_memo
---

# Task

Prepare a bid / no-bid memo using the reviewed pursuit artifacts.

# Output Sections

- recommendation
- decision rationale
- strategic fit
- delivery fit
- compliance fit
- commercial considerations
- key risks
- assumptions
- evidence gaps
- source refs

## Output Contract

- Use `status: needs_review`.
- Cite all factual rationale using `source_refs`.
- Put unsupported win probability, competitor, or capacity claims under `assumptions`.
- Put missing decision evidence under `evidence_gaps`.
