"""
websearch — MIT Licensed
A zero-dependency* web search CLI tool that scrapes DuckDuckGo by default.
Supports pluggable providers via environment variables.

* Requires: httpx, beautifulsoup4, rich
"""

from .search import search
from .models import SearchResult

__all__ = ["search", "SearchResult"]
__version__ = "0.1.0"
