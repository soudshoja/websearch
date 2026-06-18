"""Basic tests for websearch."""

import pytest
from unittest.mock import patch, MagicMock
from websearch.models import SearchResult
from websearch.providers.duckduckgo import _extract_url


# ── Model tests ────────────────────────────────────────────────────────────────

def test_search_result_to_dict():
    r = SearchResult(title="Test", url="https://example.com", snippet="A snippet", position=1, source="duckduckgo")
    d = r.to_dict()
    assert d["title"] == "Test"
    assert d["url"] == "https://example.com"
    assert d["position"] == 1
    assert d["source"] == "duckduckgo"


# ── URL extraction ─────────────────────────────────────────────────────────────

def test_extract_url_plain():
    assert _extract_url("https://example.com") == "https://example.com"


def test_extract_url_ddg_redirect():
    raw = "//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com&rut=abc"
    result = _extract_url(raw)
    assert result == "https://example.com"


# ── Provider selection ─────────────────────────────────────────────────────────

def test_provider_defaults_to_duckduckgo(monkeypatch):
    monkeypatch.delenv("WEB_SEARCH_PROVIDER", raising=False)
    monkeypatch.delenv("BRAVE_API_KEY", raising=False)
    from websearch.search import _resolve_provider
    assert _resolve_provider() == "duckduckgo"


def test_provider_brave_when_key_set(monkeypatch):
    monkeypatch.delenv("WEB_SEARCH_PROVIDER", raising=False)
    monkeypatch.setenv("BRAVE_API_KEY", "test-key-123")
    from websearch.search import _resolve_provider
    assert _resolve_provider() == "brave"


def test_provider_explicit_override(monkeypatch):
    monkeypatch.setenv("WEB_SEARCH_PROVIDER", "duckduckgo")
    monkeypatch.setenv("BRAVE_API_KEY", "test-key-123")
    from websearch.search import _resolve_provider
    assert _resolve_provider() == "duckduckgo"


# ── CLI smoke test ─────────────────────────────────────────────────────────────

def test_cli_json_output(monkeypatch, capsys):
    """CLI --json should produce parseable JSON."""
    import json
    from websearch.cli import main

    mock_results = [
        SearchResult(title="Example", url="https://example.com", snippet="A site", position=1, source="duckduckgo")
    ]

    monkeypatch.setattr("sys.argv", ["websearch", "test query", "--json"])
    with patch("websearch.cli.search", return_value=mock_results):
        main()  # exits cleanly (no SystemExit on success)

    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert data[0]["title"] == "Example"
    assert data[0]["url"] == "https://example.com"
