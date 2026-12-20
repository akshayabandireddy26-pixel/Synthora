import re
from statistics import mean
from urllib.parse import urlsplit
from app.services.benchmark_dataset import get_evaluable_cases


AGENT_NAMES = [
    "researcher",
    "evidence_analyst",
    "skeptic",
    "verifier",
    "synthesizer",
]

DEFAULT_K = 5


def normalize_question(question):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", "", question.lower())).strip()


def normalize_url(url):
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


def calculate_retrieval_metrics(question, sources, k=DEFAULT_K):
    if not question:
        return {
            "status": "not_measured",
            "reason": "A research question is required to match a benchmark case.",
        }

    try:
        cases = get_evaluable_cases()
    except (FileNotFoundError, ValueError):
        cases = []

    normalized_question = normalize_question(question)
    matching_cases = [
        case for case in cases
        if normalize_question(case["question"]) == normalized_question
    ]

    if not matching_cases:
        return {
            "status": "not_measured",
            "reason": "No completed benchmark case matches this exact research question.",
        }

    case = matching_cases[0]
    relevant_urls = {
        normalize_url(url)
        for url in case.get("relevant_source_urls", [])
        if normalize_url(url)
    }

    if not relevant_urls:
        return {
            "status": "not_measured",
            "case_id": case["case_id"],
            "reason": "The matched benchmark case has no valid labelled source URLs.",
        }

    retrieved = sources[:k]
    retrieved_urls = [
        normalize_url(source.get("url"))
        if isinstance(source, dict) else None
        for source in retrieved
    ]

    relevant_at_ranks = [
        1 if url in relevant_urls else 0
        for url in retrieved_urls
    ]

    found_urls = {
        url for url in retrieved_urls
        if url and url in relevant_urls
    }

    recall = len(found_urls) / len(relevant_urls)

    relevant_seen = 0
    precision_sum = 0.0

    for rank, is_relevant in enumerate(relevant_at_ranks, start=1):
        if is_relevant:
            relevant_seen += 1
            precision_sum += relevant_seen / rank

    context_precision = precision_sum / len(relevant_urls)

    return {
        "status": "measured",
        "case_id": case["case_id"],
        "k": k,
        "relevant_source_count": len(relevant_urls),
        "retrieved_source_count": len(retrieved),
        "relevant_sources_retrieved": len(found_urls),
        "recall_at_k": round(recall * 100, 2),
        "context_precision": round(context_precision * 100, 2),
        "matched_source_urls": sorted(found_urls),
        "missing_source_urls": sorted(relevant_urls - found_urls),
    }



def evaluate_claim_evidence(question, sources):
    if not question:
        return {
            "status": "not_measured",
            "reason": "A research question is required to match a benchmark case.",
        }

    try:
        cases = get_evaluable_cases()
    except (FileNotFoundError, ValueError):
        cases = []

    normalized_question = normalize_question(question)
    matching_cases = [
        case for case in cases
        if normalize_question(case["question"]) == normalized_question
    ]

    if not matching_cases:
        return {
            "status": "not_measured",
            "reason": "No completed benchmark case matches this exact research question.",
        }

    case = matching_cases[0]
    pairs = case.get("claim_evidence_pairs", [])

    if not pairs:
        return {
            "status": "not_measured",
            "case_id": case["case_id"],
            "reason": "The benchmark case has no claim-evidence annotations.",
        }

    retrieved_urls = {
        normalize_url(source.get("url"))
        for source in sources
        if isinstance(source, dict) and normalize_url(source.get("url"))
    }

    claim_results = []

    for pair in pairs:
        expected_urls = {
            normalize_url(url)
            for url in pair.get("supporting_source_urls", [])
            if normalize_url(url)
        }

        matched_urls = expected_urls & retrieved_urls
        evidence_available = bool(matched_urls)

        claim_results.append({
            "claim_id": pair.get("claim_id"),
            "claim": pair.get("claim"),
            "status": (
                "evidence_available"
                if evidence_available else "evidence_missing"
            ),
            "expected_supporting_source_count": len(expected_urls),
            "retrieved_supporting_source_count": len(matched_urls),
            "matched_source_urls": sorted(matched_urls),
            "missing_source_urls": sorted(expected_urls - retrieved_urls),
        })

    claims_with_evidence = sum(
        item["status"] == "evidence_available"
        for item in claim_results
    )

    return {
        "status": "measured",
        "case_id": case["case_id"],
        "total_claims": len(claim_results),
        "claims_with_evidence": claims_with_evidence,
        "claims_without_evidence": len(claim_results) - claims_with_evidence,
        "claim_evidence_coverage_percent": round(
            claims_with_evidence / len(claim_results) * 100, 2
        ),
        "claims": claim_results,
        "interpretation": (
            "Evidence availability is based on human-labelled source URLs. "
            "It does not establish that a claim is factually verified."
        ),
    }


def evaluate_research(sources, agents, latency_ms, question=None):
    sources = sources if isinstance(sources, list) else []
    agents = agents if isinstance(agents, dict) else {}

    scored_sources = [
        source["score"]
        for source in sources
        if isinstance(source, dict)
        and isinstance(source.get("score"), (int, float))
    ]

    linked_sources = [
        source for source in sources
        if isinstance(source, dict) and source.get("url")
    ]

    completed_agents = [
        name for name in AGENT_NAMES
        if agents.get(name)
    ]

    average_relevance = (
        round(mean(scored_sources) * 100, 2)
        if scored_sources else None
    )

    link_coverage = (
        round(len(linked_sources) / len(sources) * 100, 2)
        if sources else None
    )

    retrieval_metrics = calculate_retrieval_metrics(question, sources)
    claim_metrics = evaluate_claim_evidence(question, sources)

    return {
        "retrieval": {
            "retrieved_sources": len(sources),
            "scored_sources": len(scored_sources),
            "average_relevance_percent": average_relevance,
            "source_link_coverage_percent": link_coverage,
            "source_scores": scored_sources,
        },
        "workflow": {
            "completed_agents": len(completed_agents),
            "total_agents": len(AGENT_NAMES),
            "completion_percent": round(
                len(completed_agents) / len(AGENT_NAMES) * 100, 2
            ),
            "completed_agent_names": completed_agents,
            "latency_ms": round(latency_ms, 2),
        },
        "benchmarks": {
            "recall_at_k": {
                "status": retrieval_metrics["status"],
                "value_percent": retrieval_metrics.get("recall_at_k"),
                "k": retrieval_metrics.get("k", DEFAULT_K),
                "case_id": retrieval_metrics.get("case_id"),
                "reason": retrieval_metrics.get("reason"),
                "relevant_sources_retrieved": retrieval_metrics.get(
                    "relevant_sources_retrieved"
                ),
                "relevant_source_count": retrieval_metrics.get(
                    "relevant_source_count"
                ),
                "missing_source_urls": retrieval_metrics.get(
                    "missing_source_urls", []
                ),
            },
            "context_precision": {
                "status": retrieval_metrics["status"],
                "value_percent": retrieval_metrics.get("context_precision"),
                "k": retrieval_metrics.get("k", DEFAULT_K),
                "case_id": retrieval_metrics.get("case_id"),
                "reason": retrieval_metrics.get("reason"),
            },
            "claim_level_verification": claim_metrics,
            "faithfulness": {
                "status": "not_measured",
                "reason": "Requires claim-level comparison against evidence.",
            },
            "citation_accuracy": {
                "status": "not_measured",
                "reason": "Requires claim-to-source citation mapping.",
            },
            "unsupported_claim_rate": {
                "status": "not_measured",
                "reason": "Requires claim extraction and evidence checks.",
            },
            "token_usage": {
                "status": "not_measured",
                "reason": "Model token usage is not currently captured.",
            },
        },
        "limitations": [
            "Retrieval relevance is not the same as retrieval precision.",
            "Recall@K and Context Precision are measured only for exact benchmark-question matches.",
            "Context Precision uses human-labelled relevant source URLs and rank-based average precision.",
            "Workflow completion does not prove answer correctness.",
            "Source link coverage does not establish source credibility.",
        ],
    }
