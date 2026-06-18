"""
DuckDuckGo provider — scrapes the HTML interface.
No API key required. MIT-compatible usage.
"""

import httpx
from bs4 import BeautifulSoup
from typing import List
from ..models import SearchResult

DDG_URL = "https://html.duckduckgo.com/html/"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def search(query: str, max_results: int = 10, region: str = "wt-wt") -> List[SearchResult]:
    """
    Scrape DuckDuckGo HTML results.

    Args:
        query:       Search query string.
        max_results: Max number of results to return (default 10).
        region:      DDG region code, e.g. "us-en", "kw-ar", "my-en" (default wt-wt = worldwide).

    Returns:
        List of SearchResult objects.
    """
    payload = {
        "q": query,
        "kl": region,
        "kp": "-2",   # safe search off
        "kaf": "1",   # no ads
    }

    with httpx.Client(follow_redirects=True, timeout=15) as client:
        resp = client.post(DDG_URL, data=payload, headers=HEADERS)
        resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    results: List[SearchResult] = []

    for i, block in enumerate(soup.select(".result__body"), start=1):
        if i > max_results:
            break

        title_tag = block.select_one(".result__title a")
        snippet_tag = block.select_one(".result__snippet")

        if not title_tag:
            continue

        title = title_tag.get_text(strip=True)
        raw_url = title_tag.get("href", "")
        snippet = snippet_tag.get_text(strip=True) if snippet_tag else ""

        # DDG sometimes wraps URLs — extract the real one
        url = _extract_url(raw_url)

        results.append(
            SearchResult(
                title=title,
                url=url,
                snippet=snippet,
                position=i,
                source="duckduckgo",
            )
        )

    return results


def _extract_url(raw: str) -> str:
    """Unwrap DDG redirect URLs to the actual destination."""
    if raw.startswith("//duckduckgo.com/l/?"):
        from urllib.parse import urlparse, parse_qs
        qs = parse_qs(urlparse("https:" + raw).query)
        return qs.get("uddg", [raw])[0]
    return raw
