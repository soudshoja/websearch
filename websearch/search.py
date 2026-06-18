"""
Provider registry — auto-selects based on available env vars.
Override with WEB_SEARCH_PROVIDER=duckduckgo|brave|searxng
"""

import os
from typing import List
from .models import SearchResult

VALID_PROVIDERS = ("duckduckgo", "brave", "searxng")


def search(query: str, max_results: int = 10, region: str = "wt-wt") -> List[SearchResult]:
    """
    Run a web search using the best available provider.

    Provider selection order:
    1. WEB_SEARCH_PROVIDER env var (explicit override)
    2. SEARXNG_URL present → SearXNG (self-hosted, recommended)
    3. BRAVE_API_KEY present → Brave
    4. Fallback → DuckDuckGo (no key needed)
    """
    provider_name = _resolve_provider()

    if provider_name == "brave":
        from .providers.brave import search as _search
        return _search(query, max_results=max_results, region=region)

    if provider_name == "searxng":
        from .providers.searxng import search as _search
        return _search(query, max_results=max_results, region=region)

    # default
    from .providers.duckduckgo import search as _search
    return _search(query, max_results=max_results, region=region)


def _resolve_provider() -> str:
    explicit = os.environ.get("WEB_SEARCH_PROVIDER", "").lower()
    if explicit in VALID_PROVIDERS:
        return explicit
    if os.environ.get("SEARXNG_URL"):
        return "searxng"
    if os.environ.get("BRAVE_API_KEY"):
        return "brave"
    return "duckduckgo"
