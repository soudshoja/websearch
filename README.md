# websearch

> Zero-config web search CLI and Python library. No API key required. MIT Licensed.

```
websearch "your query here"
```

---

## Install

```bash
pip install websearch
# or from source:
git clone https://github.com/alphia-ventures/websearch
cd websearch && pip install -e .
```

## CLI Usage

```bash
# Basic search
websearch "python asyncio tutorial"

# Limit results
websearch "latest AI news" --max 5

# Region-specific (Kuwait Arabic, Malaysia English, etc.)
websearch "أفضل مطاعم الكويت" --region kw-ar
websearch "restaurants near KLCC" --region my-en

# Output as JSON (pipe-friendly)
websearch "openai" --json
websearch "openai" --json | jq '.[].url'

# Titles + URLs only (no snippets)
websearch "github laravel" --no-snippet

# Force a specific provider
websearch "test" --provider brave
```

## Python Library

```python
from websearch import search

results = search("python web scraping", max_results=5)

for r in results:
    print(r.position, r.title)
    print(r.url)
    print(r.snippet)
    print()
```

`SearchResult` fields: `title`, `url`, `snippet`, `position`, `source`

## Providers

| Provider    | Key Required | Notes                          |
|-------------|-------------|--------------------------------|
| DuckDuckGo  | No          | Default. Scrapes HTML.        |
| Brave       | Yes (free)  | 2,000 queries/month free tier |

**Auto-selection order:**
1. `WEB_SEARCH_PROVIDER` env var (explicit override)
2. `BRAVE_API_KEY` present → Brave
3. Fallback → DuckDuckGo

```bash
# Use Brave
export BRAVE_API_KEY=your-key-here
websearch "test"

# Or force DuckDuckGo even if Brave key is set
WEB_SEARCH_PROVIDER=duckduckgo websearch "test"
```

## Use as a Tool in AI Agents (LLM Integration)

```python
from websearch import search
import json

def web_search_tool(query: str, max_results: int = 5) -> str:
    """Tool wrapper for LLM function calling."""
    results = search(query, max_results=max_results)
    return json.dumps([r.to_dict() for r in results], ensure_ascii=False)
```

Works with any agent framework (LangChain, LlamaIndex, n8n Code node, custom).

## Region Codes

| Region     | Code   |
|------------|--------|
| Worldwide  | wt-wt  |
| Kuwait     | kw-ar  |
| Malaysia   | my-en  |
| Saudi      | xa-ar  |
| UAE        | xa-en  |
| US English | us-en  |

## License

MIT — free for commercial use, open source, no attribution required.
