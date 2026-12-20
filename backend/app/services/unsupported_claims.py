def evaluate_unsupported_claims(faithfulness):
    if not isinstance(faithfulness, dict) or faithfulness.get("status") != "measured":
        return {
            "status": "not_measured",
            "reason": "A successful faithfulness evaluation is required.",
        }

    claims = faithfulness.get("claims", [])

    if not isinstance(claims, list) or not claims:
        return {
            "status": "not_measured",
            "reason": "No evaluated claims are available.",
        }

    unsupported = [
        claim for claim in claims
        if isinstance(claim, dict)
        and claim.get("status") in {
            "contradicted",
            "insufficient_evidence",
        }
    ]

    contradicted = [
        claim for claim in unsupported
        if claim.get("status") == "contradicted"
    ]

    insufficient = [
        claim for claim in unsupported
        if claim.get("status") == "insufficient_evidence"
    ]

    total = len([
        claim for claim in claims if isinstance(claim, dict)
    ])

    return {
        "status": "measured",
        "total_claims": total,
        "unsupported_claims": len(unsupported),
        "contradicted_claims": len(contradicted),
        "insufficient_evidence_claims": len(insufficient),
        "unsupported_claim_rate_percent": round(
            len(unsupported) / total * 100, 2
        ),
        "unsupported_claim_details": [
            {
                "claim": claim.get("claim", ""),
                "status": claim.get("status"),
                "explanation": claim.get("explanation", ""),
            }
            for claim in unsupported
        ],
        "method": (
            "Unsupported claims include contradicted claims and claims "
            "classified as insufficient evidence by the faithfulness evaluator."
        ),
    }
