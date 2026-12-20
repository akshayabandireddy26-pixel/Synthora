import os
import re
from pathlib import Path
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv(Path(__file__).resolve().parents[2] / '.env')
from urllib.parse import urlparse


STOP_WORDS = {
    "what", "when", "where", "which", "who", "whom", "whose",
    "why", "how", "the", "and", "for", "with", "from", "into",
    "about", "that", "this", "are", "was", "were", "has", "have",
    "had", "does", "did", "can", "could", "would", "should",
    "latest", "recent", "developments", "development", "main",
    "their", "them", "they", "its", "there", "between"
}


def extract_keywords(text: str):
    words = re.findall(r"[a-zA-Z0-9]+", text.lower())
    return {
        word for word in words
        if len(word) > 2 and word not in STOP_WORDS
    }


def calculate_relevance(query: str, title: str, content: str):
    query_words = extract_keywords(query)

    if not query_words:
        return 1.0

    title_words = extract_keywords(title)
    content_words = extract_keywords(content)

    title_matches = query_words & title_words
    content_matches = query_words & content_words

    title_score = len(title_matches) / len(query_words)
    content_score = len(content_matches) / len(query_words)

    return (title_score * 0.7) + (content_score * 0.3)


def search_web(query: str, max_results: int = 6):
    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise RuntimeError("TAVILY_API_KEY is missing from backend/.env")

    client = TavilyClient(api_key=api_key)

    response = client.search(
        query=query,
        search_depth="advanced",
        max_results=max(max_results * 2, 12),
        include_answer=False,
        include_raw_content=False,
    )

    sources = []

    for item in response.get("results", []):
        title = item.get("title") or "Untitled source"
        content = item.get("content") or ""
        url = item.get("url")

        if not url:
            continue

        try:
            domain = urlparse(url).netloc.lower()
        except Exception:
            domain = ""

        keyword_score = calculate_relevance(query, title, content)
        provider_score = item.get("score") or 0

        combined_score = (
            keyword_score * 0.6
            + provider_score * 0.4
        )

        # Keep provider results and rank them by topical relevance.
        # Do not discard every result merely because a keyword threshold
        # is not met; the search provider has already returned these results.

        sources.append({
            "title": title,
            "url": url,
            "domain": domain,
            "content": content,
            "score": round(combined_score, 4),
            "provider_score": provider_score,
            "keyword_score": round(keyword_score, 4),
            "published_date": item.get("published_date"),
        })

    # Rank sources before removing duplicates.
    sources.sort(
        key=lambda source: source["score"],
        reverse=True
    )

    unique_sources = []
    seen_titles = set()
    seen_urls = set()

    for source in sources:
        # Normalize titles to catch duplicate articles across URL variants.
        normalized_title = re.sub(
            r"[^a-z0-9]+", " ",
            source["title"].lower()
        ).strip()

        # Normalize URLs to ignore www, scheme and trailing slash differences.
        parsed = urlparse(source["url"])
        normalized_url = (
            parsed.netloc.lower().removeprefix("www."),
            parsed.path.rstrip("/").lower()
        )

        if normalized_title in seen_titles or normalized_url in seen_urls:
            continue

        seen_titles.add(normalized_title)
        seen_urls.add(normalized_url)
        unique_sources.append(source)

    return unique_sources[:max_results]
