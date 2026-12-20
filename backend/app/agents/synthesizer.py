from app.agents.base import run_agent


def synthesize(question, research, evidence, criticism, verification):
    instructions = """
Create a clear, detailed final answer that directly answers the user's question.

Adapt the structure and level of detail to the user's question and the supplied research findings.

## Short Answer
Answer directly in 2-3 sentences.

## Detailed Findings
- When analysing an uploaded document, cover all relevant sections of the document.
- Preserve important names, dates, figures, technical skills, project titles, tools, methods, results and descriptions.
- Include every relevant project or experience when the question asks for a complete analysis.
- Do not force detailed document analysis into only 4-6 bullet points.
- Use descriptive subheadings and organised bullet points when useful.
- Avoid repeating information.

## Risks or Limitations
- Include relevant missing information, evidence gaps and uncertainty.
- Do not present assumptions as document facts.

## Critical Perspective
- Include the most relevant challenges raised by the Skeptic agent.

## Conclusion
End with a clear conclusion that answers the original question.

DOCUMENT-GROUNDED ANSWERING RULES:
- When uploaded documents are included in the research findings, treat them as the primary source for answering the user's question.
- Answer specifically from the actual document content, not from general knowledge.
- Preserve important names, figures, technologies, project details and terminology stated in the document.
- Do not replace document-specific findings with generic explanations.
- Do not invent details that are absent from the document.
- If the document does not contain enough information, clearly state what is missing.
- If web information is also present, distinguish it from information taken from the uploaded document.

Rules:
- Use simple English.
- Avoid huge paragraphs and unnecessary introductions.
- Do not repeat the same point in multiple sections.
- Never invent statistics, sources or citations.
- Do not label a claim verified unless the verification evidence supports that label.
- If information is unavailable, say so clearly.
- Keep the complete answer concise and easy to scan.
"""

    context = (
        f"Question: {question}\n"
        f"Research findings:\n{research}\n"
        f"Evidence analysis:\n{evidence}\n"
        f"Skeptic review:\n{criticism}\n"
        f"Verification review:\n{verification}"
    )

    return run_agent("Synthesizer", instructions, context)
