import os
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from app.services.usage_monitor import record_usage

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

MODEL_NAME = "gemini-3.5-flash-lite"
MAX_RETRIES = 3


def run_agent(role, instructions, context, use_search=False):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("Gemini API key is missing.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are the {role} agent in SYNTHORA,
an autonomous evidence intelligence system.

RESPONSIBILITY:
{instructions}

WORKFLOW CONTEXT:
{context}

WRITING STYLE — MANDATORY:
- Use simple, everyday English that any student can understand.
- Keep sentences short and paragraphs to 2 sentences maximum.
- Prefer bullet points and numbered lists over long paragraphs.
- Use clear, meaningful headings.
- Explain technical terms in simple words.
- Give the most important answer first.
- Avoid academic jargon, complicated vocabulary and repetition.
- Be concise. Include only information relevant to the question.
- Clearly distinguish supported facts, assumptions and uncertainty.
- Never invent facts, sources, statistics or citations.
- Do not claim independent verification unless it was performed.
- Do not claim to have performed live web searches unless applicable.

"""

    for attempt in range(MAX_RETRIES):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )

            record_usage(response)

            if not response.text:
                raise RuntimeError(f"{role} returned an empty response.")

            return response.text

        except Exception as error:
            message = str(error)
            temporary = "503" in message or "UNAVAILABLE" in message

            if temporary and attempt < MAX_RETRIES - 1:
                delay = 2 ** (attempt + 1)
                print(
                    f"{role}: Gemini temporarily unavailable. "
                    f"Retrying in {delay} seconds..."
                )
                time.sleep(delay)
                continue

            raise RuntimeError(f"{role} agent failed: {message}") from error
