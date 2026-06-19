# Proposed CLI Commands

These commands describe the intended future CLI surface. They are not implemented in this architecture-only scaffold.

## Setup And Diagnostics

```bash
pkbw init --project-kb-root ../project-kb-template
pkbw doctor --project-kb-root ../project-kb-template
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
  --kb-mode auto

pkbw resume --run-id run_2026_06_19_client_a
pkbw step run --run-id run_2026_06_19_client_a --step rfp_analysis
```

## Artifacts And Reviews

```bash
pkbw artifacts list --run-id run_2026_06_19_client_a
pkbw artifacts show --run-id run_2026_06_19_client_a --artifact requirement_matrix

pkbw review list --run-id run_2026_06_19_client_a
pkbw review approve --run-id run_2026_06_19_client_a --gate bid_no_bid_review
pkbw review reject --run-id run_2026_06_19_client_a --gate proposal_outline_review
```

## Export And Curation

```bash
pkbw export markdown --run-id run_2026_06_19_client_a --artifact proposal_outline
pkbw curation propose --run-id run_2026_06_19_client_a
pkbw curation export --run-id run_2026_06_19_client_a --dry-run
```

