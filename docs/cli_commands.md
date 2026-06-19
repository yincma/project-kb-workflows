# CLI Commands

These commands describe the implemented thin CLI surface. `pkbw` validates and packages workflow tasks for Codex/Kiro; it does not call an LLM provider.

## Setup

Install the package in the local project environment:

```bash
uv sync --dev
```

## Discovery And Validation

```bash
pkbw workflows list
pkbw agents list
pkbw validate workflow workflows/pursuit/rfp_pursuit_mvp.yaml
pkbw validate agent agents/rfp_analyst.agent.yaml
pkbw validate artifact path/to/artifact.yaml
```

## Workflow Runs

```bash
pkbw run workflows/pursuit/rfp_pursuit_mvp.yaml \
  --opportunity examples/synthetic_rfp_pursuit/opportunity.yaml \
  --project-kb-root ../project-kb-template \
  --dry-run

pkbw run workflows/pursuit/rfp_pursuit_mvp.yaml \
  --opportunity examples/synthetic_rfp_pursuit/opportunity.yaml \
  --project-kb-root ../project-kb-template \
  --prepare

pkbw run workflows/pursuit/rfp_pursuit_mvp.yaml \
  --opportunity examples/synthetic_rfp_pursuit/opportunity.yaml \
  --project-kb-root ../project-kb-template \
  --mock-run
```

## Artifacts And Reviews

Artifact and review commands are intentionally not implemented in the MVP. Codex/Kiro reads and writes the generated files directly.

## Export And Curation

Markdown/CSV renders are written during `--mock-run`. Curation export is not implemented in this MVP because Project KB writes must remain explicit and human-gated.
