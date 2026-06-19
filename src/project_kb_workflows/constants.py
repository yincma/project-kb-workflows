"""Shared policy constants."""

RAW_ALLOWED_STEPS: frozenset[str] = frozenset(
    {
        "opportunity_intake",
        "evidence_inventory",
        "rfp_analysis",
        "requirement_matrix",
        "compliance_matrix",
    }
)

CURATED_DEFAULT_STEPS: frozenset[str] = frozenset(
    {
        "bid_no_bid",
        "win_strategy",
        "solution_mapping",
        "proposal_outline",
        "section_drafting",
        "first_section_draft",
        "review_orchestration",
        "submission_readiness",
        "delivery_handoff",
        "post_proposal_debrief",
        "won_delivery_handoff",
        "loss_debrief",
        "no_decision_archive",
        "reusable_knowledge_extraction",
    }
)

MATRIX_ARTIFACT_TYPES: frozenset[str] = frozenset(
    {
        "requirement_matrix",
        "compliance_matrix",
    }
)

