# project-kb-workflows

Workflow, agent, schema, and orchestration layer for Project KB proposal and consulting pursuits.

This repository is intentionally not a knowledge base. It does not duplicate, index, mutate, or reimplement `project-kb-template`. It defines proposal and consulting workflows that can work with an existing Project KB through explicit adapters.

## Product Goal

`project-kb-workflows` helps users run RFP and project pursuit work end to end:

1. Opportunity intake
2. Evidence inventory
3. RFP analysis
4. Requirement matrix
5. Compliance matrix
6. Bid / no-bid memo
7. Win strategy
8. Solution mapping
9. Proposal outline
10. Section drafting
11. Review orchestration
12. Submission readiness
13. Delivery handoff
14. Post-proposal debrief
15. Reusable knowledge extraction back into Project KB docs

## Boundary

This repository owns:

- workflow definitions
- agent definitions
- prompt templates
- artifact schemas
- review gate schemas
- adapter contracts
- orchestration design
- export templates

It does not own:

- raw evidence under `sources/`
- curated Project KB Markdown under `docs/`
- Project KB indexes
- Project KB MCP server implementation
- Project KB CLI implementation
- Obsidian curation behavior inside `project-kb-template`

## Design Principles

- Every workflow step produces a typed artifact.
- Every factual claim must carry source references.
- AI-generated artifacts default to `needs_review`.
- Human review gates are first-class workflow objects.
- The workflow layer must not silently overwrite reviewed knowledge.
- Raw evidence is queried only during intake and curation workflows.
- Reviewed curated docs are the default knowledge source for proposal and consulting agents.
- Unsupported claims belong under `assumptions` or `evidence_gaps`.
- Local-first and privacy-conscious behavior is the default.

## Repository Map

```text
workflows/   Declarative workflow graphs.
agents/      Role definitions for workflow agents.
prompts/     Prompt templates referenced by agents.
schemas/     Generated JSON Schemas from Pydantic domain models.
docs/        Architecture and operating documentation for this repo.
templates/   Human-facing artifact and export templates.
examples/    Synthetic examples only.
tests/       Current pytest coverage and synthetic Project KB fixtures.
```

## Executable MVP

This repository now includes a minimal executable MVP for Codex/Kiro-driven workflows.
The `pkbw` CLI is intentionally thin: it validates contracts, prepares task packets, and writes deterministic mock artifacts for tests. It does not call LLM providers or generate production proposal content.

Implemented capabilities:

- Pydantic domain models as the machine contract source.
- Generated JSON Schema under `schemas/generated/`.
- YAML, prompt, workflow, agent, artifact, and policy validation.
- Codex/Kiro task packet generation under `.pkbw/runs/<run_id>/tasks/`.
- Deterministic `--mock-run` artifacts under `.pkbw/runs/<run_id>/artifacts/`.
- Markdown and CSV renderers for key artifacts.
- Read-only Project KB adapter interfaces and filesystem/CLI implementations.

Current MVP limitation:

- Workflow-level conditional branches are not evaluated by `pkbw`. Outcome-specific
  closeout work should be selected manually by Codex/Kiro or the operator before
  writing the `post_submission_closeout_packet`.

Common commands:

```bash
uv sync --dev
uv run pkbw workflows list
uv run pkbw agents list
uv run pkbw validate workflow workflows/pursuit/rfp_pursuit_mvp.yaml
uv run pkbw run workflows/pursuit/rfp_pursuit_mvp.yaml \
  --project-kb-root tests/fixtures/project_kb \
  --opportunity examples/synthetic_rfp_pursuit/opportunity.yaml \
  --dry-run
```
