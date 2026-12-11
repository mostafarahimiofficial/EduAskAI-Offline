"""Web search using DDGS' multi-provider text search."""

import re

from ddgs import DDGS


def _clean_query(query):
    """Remove common instructions so search engines receive the topic."""
    query = query.strip()
    query = re.sub(r"\byes_think\b", "", query, flags=re.IGNORECASE)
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
    errors = []
    # An exception from DDGS' automatic provider selection must not prevent
    # trying the independent providers. Some providers are blocked or flaky
    # on particular networks while others remain available.
    for backend in ("auto", "bing", "brave", "duckduckgo", "google"):
        try:
            with DDGS(timeout=8) as search:
                results = search.text(query, max_results=max_results, backend=backend)
        except Exception as error:
            errors.append(f"{backend}: {error}")
            continue

        usable_results = [
            item for item in results or []
            if item.get("href") and (item.get("title") or item.get("body"))
        ]
        if usable_results:
            return "\n\n".join(
                f"Source: {item.get('title', 'Untitled')}\n{item.get('body', '')}\n{item['href']}"
                for item in usable_results
            )

    if errors and len(errors) == 5:
        raise RuntimeError(
            "Every web search provider failed. Check the internet connection, "
            f"proxy, or firewall. Details: {'; '.join(errors)}"
        )
    return ""
