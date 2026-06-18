"""
SearXNG provider — self-hosted search engine (completely free, open source).
https://docs.searxng.org/

Set SEARXNG_URL to your instance, e.g.:
  export SEARXNG_URL=http://localhost:8080
  export SEARXNG_URL=https://search.yourserver.com
"""

import os
import httpx
from typing import List
from ..models import SearchResult

DEFAULT_PUBLIC = "https://searx.be"  # public fallback (may rate-limit)


def search(query: str, max_results: int = 10, region: str = "en-US") -> List[SearchResult]:
    """
    Search via SearXNG JSON API.

    Env vars:
        SEARXNG_URL   Your SearXNG instance URL (default: public https://searx.be)
    """
    base_url = os.environ.get("SEARXNG_URL", DEFAULT_PUBLIC).rstrip("/")

    params = {
        "q": query,
        "format": "json",
        "language": region,
        "safesearch": "0",
        "categories": "general",
    }
    headers = {
        "User-Agent": "websearch/0.1 (opensource; https://github.com/alphia-ventures/websearch)",
    }

    with httpx.Client(timeout=15, follow_redirects=True) as client:
        resp = client.get(f"{base_url}/search", params=params, headers=headers)
        resp.raise_for_status()

    data = resp.json()
    results: List[SearchResult] = []

    for i, item in enumerate(data.get("results", [])[:max_results], start=1):
        results.append(
            SearchResult(
                title=item.get("title", ""),
                url=item.get("url", ""),
                snippet=item.get("content", ""),
                position=i,
                source=f"searxng({item.get('engine', 'unknown')})",
            )
        )

    return results
