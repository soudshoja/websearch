"""
Brave Search provider — requires BRAVE_API_KEY env var.
Free tier: 2,000 queries/month.
https://brave.com/search/api/
"""

import os
import httpx
from typing import List
from ..models import SearchResult

BRAVE_URL = "https://api.search.brave.com/res/v1/web/search"


def search(query: str, max_results: int = 10, region: str = "ALL") -> List[SearchResult]:
    """
    Search via Brave Search API.

    Requires env var: BRAVE_API_KEY
    """
    api_key = os.environ.get("BRAVE_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "BRAVE_API_KEY environment variable not set. "
            "Get a free key at https://brave.com/search/api/"
        )

    headers = {
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "X-Subscription-Token": api_key,
    }
    params = {
        "q": query,
        "count": min(max_results, 20),
        "country": region,
        "search_lang": "en",
    }

    with httpx.Client(timeout=15) as client:
        resp = client.get(BRAVE_URL, headers=headers, params=params)
        resp.raise_for_status()

    data = resp.json()
    results: List[SearchResult] = []

    for i, item in enumerate(data.get("web", {}).get("results", []), start=1):
        results.append(
            SearchResult(
                title=item.get("title", ""),
                url=item.get("url", ""),
                snippet=item.get("description", ""),
                position=i,
                source="brave",
            )
        )

    return results
