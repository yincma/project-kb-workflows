# Future Implementation Package

This directory contains the minimal executable MVP implementation.

The package is intentionally a thin local tool. It validates workflow contracts, generates Codex/Kiro task packets, and writes deterministic mock artifacts for tests. It does not call LLM providers.

Modules are organized around:

- `cli/`
- `engine/`
- `domain/`
- `adapters/`
- `policies/`
- `validation/`
- `artifact_store/`
