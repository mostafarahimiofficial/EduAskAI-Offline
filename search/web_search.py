"""Web search using DDGS' multi-provider text search."""

import re

from ddgs import DDGS


def _clean_query(query):
    """Remove common instructions so search engines receive the topic."""
    query = query.strip()
    query = re.sub(
        r"^(?:please\s+)?(?:can you\s+)?(?:search|look up|find)\s+"
        r"(?:the\s+)?(?:internet|web|online)\s*(?:(?:for|about|to)\s+)?",
        "",
        query,
        flags=re.IGNORECASE,
    )
    query = re.sub(r"^(?:please\s+)?(?:search|look up)\s+(?:for|about)\s+", "", query, flags=re.IGNORECASE)
    return query.strip(" \t\n:,-") or query


def search_web(query, max_results=4):
    """Search the web and return concise source snippets.

    Args:
        query: Search phrase.
        max_results: Maximum results to include.

    Returns:
        Formatted search results, or an empty string when none are found.
    """
    query = _clean_query(query)
    try:
        with DDGS(timeout=12) as search:
            results = search.text(query, max_results=max_results, backend="auto")
            if not results:
                # Some providers return no matches for a request-like query;
                # try several independent providers before giving up.
                results = search.text(
                    query,
                    max_results=max_results,
                    backend="bing,brave,duckduckgo,google",
                )
        usable_results = [
            item for item in results
            if item.get("href") and (item.get("title") or item.get("body"))
        ]
        return "\n\n".join(
            f"Source: {item.get('title', 'Untitled')}\n{item.get('body', '')}\n{item['href']}"
            for item in usable_results
        )
    except Exception as error:
        raise RuntimeError("Web search failed. Check your Internet connection and try again.") from error
