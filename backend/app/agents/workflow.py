from time import perf_counter
from app.services.usage_monitor import reset_usage, get_usage
from app.services.web_search import search_web
from app.services.evaluation import evaluate_research
from app.services.faithfulness import evaluate_faithfulness
from app.services.citation_accuracy import evaluate_citation_accuracy
from app.services.unsupported_claims import evaluate_unsupported_claims
from app.agents.researcher import investigate
from app.agents.evidence_analyst import analyze
from app.agents.skeptic import challenge
from app.agents.verifier import verify
from app.agents.synthesizer import synthesize
from app.agents.base import run_agent



DEEP_RESEARCH_MARKERS = (
    "latest", "current", "today", "recent", "research", "evidence",
    "citation", "sources", "studies", "statistics", "compare",
    "comparison", "analyse", "analyze", "evaluate", "investigate",
    "detailed", "in depth", "pros and cons", "clinical",
    "treatment", "dosage", "dose", "diagnosis", "side effect",
    "prescription", "prescribe", "interaction", "is it safe",
    "safety", "symptoms", "therapy", "recommendation",
    "legal", "financial", "policy", "risk assessment",
)


def is_simple_query(question, source_mode, uploaded_sources):
    if source_mode != "combined" or uploaded_sources:
        return False

    normalized = question.strip().lower()

    if len(normalized) > 120:
        return False

    if any(marker in normalized for marker in DEEP_RESEARCH_MARKERS):
        return False

    return normalized.startswith((
        "what is ", "what are ", "define ", "explain ",
        "who is ", "who are ", "why is ", "why are ",
    ))


def run_quick_answer(question):
    reset_usage()
    started_at = perf_counter()

    answer = run_agent(
        "Quick Answer",
        """
        Answer the user's straightforward general-knowledge question directly.
        Use simple everyday English and keep the answer concise.
        Explain the key idea clearly, using a short example when useful.
        Do not invent sources, citations, statistics or verification.
        Do not claim that web research or the five-agent workflow was performed.
        If the question asks for medical diagnosis, treatment, dosage or
        a personal health decision, explain that this needs a proper
        evidence-based assessment rather than giving personal medical advice.
        """,
        question,
    )

    latency_ms = round((perf_counter() - started_at) * 1000, 2)

    return {
        "status": "success",
        "question": question,
        "answer": answer,
        "sources": [],
        "processing_mode": "quick",
        "evaluation": {
            "mode": "quick_answer",
            "workflow": {
                "completed_agents": 0,
                "latency_ms": latency_ms,
            },
            "benchmarks": {},
            "monitoring": {
                "latency_ms": latency_ms,
                "token_usage": get_usage(),
            },
        },
        "agents": {},
        "message": (
            "Quick answer generated using one Gemini call. "
            "The five-agent evidence research workflow was not run."
        ),
    }


def run_research_workflow(question, source_mode="combined", uploaded_sources=None):
    uploaded_sources = uploaded_sources or []

    # All investigations use the full evidence-based five-agent workflow.
    # Simple questions must also receive sources, evaluation and counterpoints.

    reset_usage()
    started_at = perf_counter()
    sources = []

    if source_mode in ("web", "combined"):
        sources.extend(search_web(question, max_results=6) or [])

    if source_mode in ("documents", "combined"):
        sources.extend(uploaded_sources or [])

    if not sources:
        raise RuntimeError(
            "No research sources available. Select web search or upload readable documents."
        )

    research = investigate(question, sources)
    evidence = analyze(question, research)
    criticism = challenge(question, research, evidence)
    verification = verify(question, research, evidence, criticism)
    answer = synthesize(
        question,
        research,
        evidence,
        criticism,
        verification,
    )

    latency_ms = (perf_counter() - started_at) * 1000
    evaluation = evaluate_research(sources, {
        "researcher": research,
        "evidence_analyst": evidence,
        "skeptic": criticism,
        "verifier": verification,
        "synthesizer": answer,
    }, latency_ms, question=question)

    faithfulness = evaluate_faithfulness(answer, sources, question=question)
    evaluation["benchmarks"]["faithfulness"] = faithfulness
    unsupported_claims = evaluate_unsupported_claims(faithfulness)
    evaluation["benchmarks"]["unsupported_claim_rate"] = unsupported_claims

    citation_accuracy = evaluate_citation_accuracy(faithfulness, sources)
    evaluation["benchmarks"]["citation_accuracy"] = citation_accuracy

    total_latency_ms = round((perf_counter() - started_at) * 1000, 2)
    evaluation["monitoring"] = {
        "latency_ms": total_latency_ms,
        "token_usage": get_usage(),
    }

    return {
        "status": "success",
        "question": question,
        "answer": answer,
        "sources": sources,
        "evaluation": evaluation,
        "agents": {
            "researcher": research,
            "evidence_analyst": evidence,
            "skeptic": criticism,
            "verifier": verification,
            "synthesizer": answer,
        },
        "message": (
            "Five-agent workflow completed using the selected research sources. "
            "Web and uploaded document sources are provided separately for inspection."
        ),
    }
