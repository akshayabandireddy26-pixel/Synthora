from urllib.parse import urlsplit


def normalize_citation_url(url):
    if not isinstance(url, str) or not url.strip():
        return None

    try:
        parsed = urlsplit(url.strip())
        host = parsed.netloc.lower().removeprefix("www.")
        path = parsed.path.rstrip("/").lower()

        if not host:
            return None

        return host + path
    except Exception:
        return None


def evaluate_citation_accuracy(faithfulness, sources):
    if not isinstance(faithfulness, dict) or faithfulness.get("status") != "measured":
        return {
            "status": "not_measured",
            "reason": "A successful claim-level faithfulness evaluation is required.",
        }

    claims = faithfulness.get("claims", [])

    if not isinstance(claims, list) or not claims:
        return {
            "status": "not_measured",
            "reason": "No evaluated factual claims are available.",
        }

    retrieved_urls = {
        normalize_citation_url(source.get("url"))
        for source in sources
        if isinstance(source, dict)
        and normalize_citation_url(source.get("url"))
    }

    results = []

    for claim in claims:
        if not isinstance(claim, dict):
            continue

        cited_urls = claim.get("evidence_urls", [])
        cited_urls = cited_urls if isinstance(cited_urls, list) else []

        valid_urls = {
            normalize_citation_url(url)
            for url in cited_urls
            if normalize_citation_url(url)
            and normalize_citation_url(url) in retrieved_urls
        }

        is_accurate = (
            claim.get("status") == "supported"
            and bool(valid_urls)
        )

        results.append({
            "claim": claim.get("claim", ""),
            "claim_status": claim.get("status", "unknown"),
            "citation_status": (
                "accurate" if is_accurate
                else "missing" if not cited_urls
                else "invalid_or_unsupported"
            ),
            "cited_urls": cited_urls,
            "matched_retrieved_urls": sorted(valid_urls),
            "accurate": is_accurate,
        })

    total = len(results)

    if total == 0:
        return {
            "status": "not_measured",
            "reason": "No valid claim records were available.",
        }

    accurate = sum(item["accurate"] for item in results)
    missing = sum(item["citation_status"] == "missing" for item in results)
    invalid = sum(
        item["citation_status"] == "invalid_or_unsupported"
        for item in results
    )

    return {
        "status": "measured",
        "total_claims": total,
        "accurate_citations": accurate,
        "missing_citations": missing,
        "invalid_or_unsupported_citations": invalid,
        "citation_accuracy_percent": round(accurate / total * 100, 2),
        "claims": results,
        "method": (
            "A claim counts as accurately cited only when the faithfulness "
            "evaluator marks it supported and its evidence URL matches a "
            "retrieved source."
        ),
        "limitations": [
            "Citation accuracy depends on the AI faithfulness evaluator's classification.",
            "Matching a retrieved URL does not independently prove that the source supports the claim.",
        ],
    }
