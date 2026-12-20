from app.agents.base import run_agent


def investigate(question, sources):
    source_context = "\n\n".join(
        f"""
SOURCE {index}:
Type: {source.get('source_type', 'web')}
Title: {source.get('title')}
URL: {source.get('url', 'Not applicable — uploaded document')}
Content: {source.get('content')}
Published date: {source.get('published_date')}
"""
        for index, source in enumerate(sources, start=1)
    )

    context = f"""
RESEARCH QUESTION:
{question}

RESEARCH SOURCES:
{source_context}

Use the supplied sources as the primary research material.
Identify which claims each source supports.
For uploaded documents, cite the exact document title.
For web sources, cite their exact supplied URLs.
Do not invent sources or claim that a source proves
something its supplied content does not establish.
Clearly distinguish evidence from inference.
"""

    return run_agent(
        "Researcher",
        """
        Analyse the supplied web search results and uploaded documents.

        DOCUMENT-FIRST RESEARCH RULES:
        - If uploaded_document sources are present, treat their contents as the
          primary material for answering the user's question.
        - Read and analyse the actual document content, not just its title.
        - Extract relevant facts, details, figures, skills, findings and claims
          from the uploaded documents.
        - Answer specifically about what the uploaded document says.
        - Do not replace document analysis with a generic explanation of the
          user's question.
        - Do not invent details that are absent from the document.
        - Clearly state when the document does not contain enough information.
        - In combined mode, use web sources only as supplementary context and
          distinguish them from document-derived findings.
        - Extract relevant findings and connect them to the research question.
        Identify source limitations, missing information and disagreements.
        Cite web sources using their exact supplied URLs.
        Cite uploaded documents using their exact document titles.
        Never invent citations or additional sources.
        """,
        context,
    )
