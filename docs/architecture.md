# Architecture Plan

`project-kb-workflows` is a local-first workflow layer for proposal and consulting pursuit work. It coordinates agents, review gates, typed artifacts, and Project KB access policies without owning the knowledge base itself.

Pydantic domain models are the only machine-contract source of truth. JSON
Schema files under `schemas/generated/` are generated from those models.

## System Context

```text
User
  |
  v
project-kb-workflows
  |-- workflow engine
  |-- agent definitions
  |-- artifact store
  |-- review gates
  |-- KB adapter interface
        |-- MCP adapter, preferred for curated docs
        |-- CLI adapter, fallback and raw intake
        |-- filesystem adapter, path validation and staged exports
  |
  v
Existing Project KB
  |-- sources/, raw evidence
  |-- docs/, reviewed curated Markdown
  |-- kb/config.yaml, curated index
  |-- kb/config.raw.yaml, raw index
  |-- read-only MCP tools
```

## Core Objects

- `WorkflowDefinition`: declarative graph of steps, dependencies, outputs, and gates.
- `WorkflowRun`: one execution instance for one pursuit.
- `StepDefinition`: a node in a workflow graph.
- `StepRun`: runtime state for a step.
- `AgentDefinition`: role, instructions, tools, prompt references, and output contract.
- `Artifact`: typed output with status, content, source refs, assumptions, and review metadata.
- `EvidenceRef`: Project KB-compatible source reference.
- `ReviewGate`: approval object that can block workflow progression.
- `KBAdapter`: interface over MCP, CLI, and filesystem access.
- `CurationCandidate`: proposed reusable knowledge for Project KB docs.

## Data Flow

```text
Opportunity input
  -> Workflow run
  -> Evidence inventory
  -> Analysis artifacts
  -> Review gates
  -> Proposal artifacts
  -> Submission readiness
  -> Delivery handoff
  -> Debrief
  -> Curation candidates
  -> Human approval
  -> Project KB docs, staged only by explicit export
```

## Condition Support

The MVP does not implement conditional branch evaluation. Workflow definitions
must not declare runtime `condition` expressions. Outcome-specific pursuit
closeout is represented by a single closeout step whose artifact records the
human-selected outcome.

## Knowledge Access Policy

Curated Project KB docs are the default source for proposal and consulting agents. Raw evidence is available only to steps that declare `allow_raw: true`, normally intake and curation. The workflow layer must preserve source references and must not treat retrieval ranking as factual proof.

## Artifact Status Lifecycle

```text
draft -> needs_review -> in_review -> reviewed -> approved
                         |            |
                         v            v
                      rejected     superseded
```

AI-generated artifacts default to `needs_review`. Review gates record explicit decisions and reviewer identity.
