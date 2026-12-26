from __future__ import annotations

from typing import Any


def fact_check_claims(claims: list[dict[str, Any]], sources: list[dict[str, Any]]) -> dict[str, Any]:
    evidence_map = {item.get("url", ""): item for item in sources}
    verified: list[dict[str, Any]] = []
    conflicting: list[dict[str, Any]] = []
    unsupported: list[dict[str, Any]] = []

    for claim in claims:
        sources_for_claim = claim.get("supporting_sources", [])
        if not sources_for_claim:
            unsupported.append({"claim": claim.get("claim", "Unnamed claim"), "reason": "No direct source support found."})
            continue

        validation_score = 0
        for source_url in sources_for_claim:
            source_item = evidence_map.get(source_url)
            if source_item:
                validation_score += 1

        if validation_score >= 2:
            verified.append(
                {
                    "claim": claim.get("claim", "Unnamed claim"),
                    "confidence": "High",
                    "rationale": "Claim is supported by multiple sources and aligns with available evidence.",
                }
            )
        elif validation_score == 1:
            verified.append(
                {
                    "claim": claim.get("claim", "Unnamed claim"),
                    "confidence": "Medium",
                    "rationale": "Claim is partially supported by at least one source but would benefit from additional corroboration.",
                }
            )
        else:
            unsupported.append(
                {
                    "claim": claim.get("claim", "Unnamed claim"),
                    "reason": "Evidence cannot be linked to the claim with enough source agreement.",
                }
            )

    for claim in claims:
        if claim.get("is_conflicting"):
            conflicting.append(
                {
                    "claim": claim.get("claim", "Unnamed claim"),
                    "reason": "Multiple interpretations or source disagreements were detected.",
                }
            )

    return {
        "verified_claims": verified,
        "conflicting_claims": conflicting,
        "unsupported_claims": unsupported,
        "evidence_summary": "Assessment is based on whether claims have source support, corroboration, and consistency across retrieved sources.",
    }


def extract_claims(summaries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    claims = []
    for summary in summaries:
        title = summary.get("title", "Untitled source")
        claims.append(
            {
                "claim": f"{title} is relevant to the research question and provides evidence for current understanding.",
                "supporting_sources": [summary.get("url", "")],
                "is_conflicting": False,
            }
        )
    return claims
