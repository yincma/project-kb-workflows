---
schema_version: pkbw.prompt/v1
id: review.review_packet
output_artifact_type: review_packet
---

# Task

Prepare a review packet for human reviewers.

# Output Sections

- artifacts requiring review
- decisions required
- unresolved evidence gaps
- unsupported assumptions
- source ref validation status
- recommended reviewer sequence

## Output Contract

- Use `status: needs_review`.
- Use `source_refs` when summarizing factual artifact issues.
- Preserve unresolved `assumptions`.
- Preserve unresolved `evidence_gaps`.
