# Adapter Contracts

Adapters isolate workflow logic from Project KB implementation details.

The adapter contract is represented by Python types and tests in the runtime
package. Historical handwritten schema files are intentionally not maintained.

## Adapter Selection

`auto` mode should prefer:

1. MCP adapter for curated Project KB reads.
2. CLI adapter when MCP is unavailable.
3. Filesystem adapter for path validation and staged export checks.

Raw KB access must use an explicit workflow policy. It should not be enabled globally.

## Conceptual Interface

```text
status() -> KBStatus
capabilities() -> AdapterCapabilities
search(query, layer, top_k, filters, mode) -> SearchResult[]
read(ref, max_chars) -> EvidenceSnippet
list_sources(scope, layer) -> SourceInventory
validate_refs(source_refs) -> ValidationResult
propose_curation(candidates, dry_run) -> CurationPlan
export_curation(candidates, destination, require_confirmation) -> ExportResult
```

## Adapter Rules

- Do not inspect or depend on Project KB index internals.
- Do not rebuild indexes unless an explicit future maintenance command is added.
- Do not use MCP for writes.
- Do not write raw evidence.
- Do not overwrite reviewed curated knowledge silently.
- Return structured errors when source refs cannot be validated.
