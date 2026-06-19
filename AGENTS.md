# Agent Instructions

This repository defines workflow behavior around an external Project KB. Do not reimplement the knowledge base.

## Project KB Boundary

- Treat Project KB as an external system.
- Use adapter contracts rather than hardcoded Project KB internals.
- Prefer MCP for reviewed curated knowledge when available.
- Use CLI fallback when MCP is unavailable.
- Use raw KB only for intake and curation steps that explicitly allow it.
- Do not modify Project KB `sources/`.
- Do not overwrite Project KB `docs/` notes with `status: reviewed` unless explicitly requested by the user.

## Artifact Rules

- Every workflow step must produce a typed artifact.
- AI-generated artifacts default to `needs_review`.
- Factual claims require structured `source_refs`.
- Unsupported statements must be placed under `assumptions` or `evidence_gaps`.
- Human review gates must be represented as explicit workflow objects.

## Repository Scope

Allowed here:

- schemas
- workflow definitions
- agent definitions
- prompt templates
- architecture docs
- adapter contracts
- export templates

Not allowed here:

- Project KB indexing code
- Project KB MCP server code
- Project KB source parsing code
- copied Project KB data
- generated client-sensitive proposal content

