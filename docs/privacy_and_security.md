# Privacy And Security

## Defaults

- Local-first operation.
- No cloud upload by default.
- No raw Project KB evidence copied into this repository.
- No generated client-sensitive artifacts committed by default.
- External LLM use must be explicit and policy-controlled.

## Sensitive Data Handling

Workflow runs should live under a local ignored run directory such as `.pkbw/runs/`. Synthetic examples may be committed, but real RFPs, client files, and generated proposal drafts should not be committed unless the user explicitly decides to publish them.

## Project KB Protection

The workflow layer should treat Project KB as a governed knowledge system. It may stage curation candidates, but reviewed knowledge should only change after explicit human confirmation.

