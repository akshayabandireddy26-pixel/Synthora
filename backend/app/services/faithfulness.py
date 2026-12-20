import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from app.agents.base import MODEL_NAME
from app.services.usage_monitor import record_usage

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def evaluate_faithfulness(answer, sources, question=None):
    if not isinstance(answer, str) or not answer.strip():
        return {
            "status": "not_measured",
            "reason": "No generated answer was provided.",
        }

    usable_sources = [
        source for source in sources
        if isinstance(source, dict)
        and source.get("url")
        and source.get("content")
    ]

    if not usable_sources:
        return {
            "status": "not_measured",
            "reason": "No retrieved source content is available for comparison.",
        }

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {
            "status": "not_measured",
            "reason": "Gemini API key is missing.",
        }

    source_context = "\n\n".join(
        f"SOURCE {index + 1}\n"
        f"URL: {source['url']}\n"
        f"CONTENT: {str(source['content'])[:5000]}"
        for index, source in enumerate(usable_sources)
    )

    prompt = f"""
You are an independent evidence-grounding evaluator for SYNTHORA.

Evaluate the factual claims in the generated answer using ONLY the
retrieved source content supplied below. Do not use outside knowledge.

QUESTION:
{question or "Not supplied"}

GENERATED ANSWER:
{answer}

RETRIEVED SOURCES:
{source_context}

TASK:
1. Extract distinct factual claims from the generated answer.
2. Ignore headings, opinions, recommendations and purely stylistic text.
3. Classify each factual claim using exactly one status:
   - supported: directly supported by the supplied sources.
   - contradicted: directly contradicted by the supplied sources.
   - insufficient_evidence: the supplied sources do not establish the claim.
4. Provide the source URLs that support or contradict the claim.
5. Provide a short explanation for each classification.
6. Do not treat absence of evidence as contradiction.
7. Do not invent source URLs or evidence.

Return valid JSON only, using this structure:
{{
  "claims": [
    {{
      "claim": "Factual claim text",
      "status": "supported",
      "evidence_urls": ["https://example.com/source"],
      "explanation": "Short explanation based on the supplied content."
    }}
  ]
}}

If there are no factual claims, return {{"claims": []}}.
"""

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )

        record_usage(response)

        if not response.text:
            raise ValueError("Gemini returned an empty evaluation.")

        result = json.loads(response.text)
        claims = result.get("claims")

        if not isinstance(claims, list):
            raise ValueError("Invalid claims structure in Gemini response.")

        allowed_statuses = {
            "supported",
            "contradicted",
            "insufficient_evidence",
        }

        normalized_claims = []

        for claim in claims:
            if not isinstance(claim, dict):
                continue

            status = claim.get("status")
            if status not in allowed_statuses:
                continue

            normalized_claims.append({
                "claim": str(claim.get("claim", "")),
                "status": status,
                "evidence_urls": [
                    url for url in claim.get("evidence_urls", [])
                    if isinstance(url, str)
                ] if isinstance(claim.get("evidence_urls"), list) else [],
                "explanation": str(claim.get("explanation", "")),
            })

        total = len(normalized_claims)
        supported = sum(
            claim["status"] == "supported"
            for claim in normalized_claims
        )
        contradicted = sum(
            claim["status"] == "contradicted"
            for claim in normalized_claims
        )
        insufficient = sum(
            claim["status"] == "insufficient_evidence"
            for claim in normalized_claims
        )

        if total == 0:
            return {
                "status": "not_measured",
                "reason": "No factual claims could be evaluated.",
                "claims": [],
            }

        return {
            "status": "measured",
            "method": "Gemini evidence-grounding judge",
            "total_claims": total,
            "supported_claims": supported,
            "contradicted_claims": contradicted,
            "insufficient_evidence_claims": insufficient,
            "faithfulness_percent": round(supported / total * 100, 2),
            "unsupported_claim_rate_percent": round(
                (contradicted + insufficient) / total * 100, 2
            ),
            "claims": normalized_claims,
            "limitations": [
                "Faithfulness is estimated by an AI evaluator.",
                "The evaluator may make classification errors.",
                "Only retrieved source content supplied to the evaluator is considered.",
            ],
        }

    except Exception as error:
        return {
            "status": "error",
            "reason": f"Faithfulness evaluation failed: {error}",
        }
