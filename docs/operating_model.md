# Operating Model

## Intended Usage

1. Initialize a workflow run for a pursuit.
2. Connect to an existing Project KB root.
3. Run intake and evidence inventory.
4. Generate source-grounded analysis artifacts.
5. Pause at human review gates.
6. Generate proposal artifacts only after required inputs are reviewed or explicitly accepted as draft.
7. Prepare curation candidates after the pursuit.
8. Export curation candidates only after human approval.

## Human Review Gates

Review gates are explicit workflow objects. They should be used for:

- RFP analysis confirmation
- requirement matrix confirmation
- bid / no-bid decision
- win strategy alignment
- proposal outline approval
- final submission readiness
- reusable knowledge extraction approval

## Conditional Branches

The MVP does not evaluate workflow conditions. Full pursuit closeout uses a
single `post_submission_closeout` step. A human or Codex/Kiro operator must
select the actual outcome before writing the closeout artifact.

## Source Discipline

Every factual claim needs structured source references. If the evidence is missing, weak, contradictory, or inferred, the statement belongs under `assumptions` or `evidence_gaps`.

## Project KB Write Safety

The workflow layer may produce curation candidates, but it does not silently publish them into Project KB. Export should default to dry run, show target paths, and refuse to overwrite reviewed notes unless the user explicitly approves a specific overwrite.
