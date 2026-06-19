# Artifact Catalog

## Base Artifact Fields

- `schema_version`
- `artifact_id`
- `artifact_type`
- `run_id`
- `status`
- `created_by`
- `source_refs`
- `assumptions`
- `evidence_gaps`
- `content`
- `review`

## MVP Artifacts

| Artifact Type | Purpose | Review Default |
| --- | --- | --- |
| `opportunity_brief` | Summarize opportunity context and pursuit metadata. | `needs_review` |
| `evidence_inventory` | List available evidence and gaps. | `needs_review` |
| `rfp_analysis` | Extract scope, dates, evaluation criteria, risks, and questions. | `needs_review` |
| `requirement_matrix` | Convert RFP requirements into trackable rows. | `needs_review` |
| `compliance_matrix` | Map requirements to response status and evidence. | `needs_review` |
| `bid_no_bid_memo` | Recommend bid/no-bid with rationale and risks. | `needs_review` |
| `win_strategy` | Define win themes, differentiators, and risk responses. | `needs_review` |
| `solution_mapping` | Map requirements to solution components and reusable evidence. | `needs_review` |
| `proposal_outline` | Produce proposal structure and section ownership. | `needs_review` |
| `proposal_section_draft` | Draft one or more source-grounded sections. | `needs_review` |
| `review_packet` | Package artifacts for reviewer action. | `needs_review` |
| `submission_readiness_checklist` | Confirm final deliverables and blockers. | `needs_review` |
| `delivery_handoff_packet` | Convert proposal commitments into delivery handoff notes. | `needs_review` |
| `post_proposal_debrief` | Capture lessons learned after submission or award/loss. | `needs_review` |
| `kb_curation_candidates` | Propose reusable reviewed knowledge candidates. | `needs_review` |

