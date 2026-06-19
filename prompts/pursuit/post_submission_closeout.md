---
schema_version: pkbw.prompt/v1
id: pursuit.post_submission_closeout
output_artifact_type: post_submission_closeout_packet
---

# Task

Create a post-submission closeout packet after a human or Codex/Kiro operator selects the actual pursuit outcome.

# Execution Contract

- Use reviewed curated Project KB knowledge by default.
- Do not query raw evidence unless a future workflow explicitly allows it.
- Do not infer the outcome. The operator must identify whether the closeout is won, lost, or no-decision.
- Do not invent client decisions, dates, commitments, or outcomes.
- Every factual claim must include `source_refs`.
- Unsupported content must be placed under `assumptions` or `evidence_gaps`.
- The artifact status must be `needs_review`.

# Required Output

- selected outcome
- closeout summary
- delivery handoff notes, when won
- loss debrief notes, when lost
- archive notes, when no-decision
- reusable lessons
- follow-up triggers
- source_refs
- assumptions
- evidence_gaps
