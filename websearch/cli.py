"""
websearch CLI — entry point
Usage: websearch "your query" [options]
"""

import argparse
import json
import sys
from . import __version__
from .search import search, _resolve_provider


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="websearch",
        description="🔍 Zero-config web search from the terminal (MIT Licensed)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  websearch "python asyncio tutorial"
  websearch "latest AI news" --max 5
  websearch "قهوة كويتية" --region kw-ar
  websearch "site:github.com laravel" --json
  websearch "openai" --json | jq '.[].url'

Providers (auto-detected):
  duckduckgo   No API key required (default)
  searxng      Set SEARXNG_URL to your instance (self-hosted, recommended)
  brave        Set BRAVE_API_KEY env var (2,000 free/month)
        """,
    )
    parser.add_argument("query", nargs="+", help="Search query")
    parser.add_argument(
        "-n", "--max",
        type=int,
        default=10,
        metavar="N",
        help="Max results to return (default: 10)",
    )
    parser.add_argument(
        "-r", "--region",
        default="wt-wt",
        metavar="REGION",
        help='Region code, e.g. us-en, kw-ar, my-en (default: wt-wt = worldwide)',
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON",
    )
    parser.add_argument(
        "--no-snippet",
        action="store_true",
        help="Hide snippets, show only title + URL",
    )
    parser.add_argument(
        "--provider",
        choices=["duckduckgo", "brave", "searxng"],
        help="Force a specific provider (overrides WEB_SEARCH_PROVIDER env var)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"websearch {__version__}",
    )
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    # Allow --provider flag to override env
    if args.provider:
        import os
        os.environ["WEB_SEARCH_PROVIDER"] = args.provider

    query = " ".join(args.query)
    provider_used = _resolve_provider()

    try:
        results = search(query, max_results=args.max, region=args.region)
    except Exception as e:
        _print_error(str(e))
        sys.exit(1)

    if not results:
        _print_error("No results found.")
        sys.exit(0)

    if args.json:
        print(json.dumps([r.to_dict() for r in results], ensure_ascii=False, indent=2))
        return

    _print_results(results, query, provider_used, hide_snippet=args.no_snippet)


def _print_results(results, query, provider, hide_snippet=False):
    try:
        from rich.console import Console
        from rich.text import Text
        from rich.rule import Rule
        from rich import print as rprint

        console = Console()
        console.print(Rule(f"[bold cyan]Results for:[/bold cyan] [yellow]{query}[/yellow] [dim]via {provider}[/dim]"))
        console.print()

        for r in results:
            console.print(f"[bold]{r.position}.[/bold] [link={r.url}][green]{r.title}[/green][/link]")
            console.print(f"   [dim blue]{r.url}[/dim blue]")
            if not hide_snippet and r.snippet:
                console.print(f"   {r.snippet}")
            console.print()

    except ImportError:
        # Fallback: plain text if rich isn't installed
        print(f"\n=== Results for: {query} (via {provider}) ===\n")
        for r in results:
            print(f"{r.position}. {r.title}")
            print(f"   {r.url}")
            if not hide_snippet and r.snippet:
                print(f"   {r.snippet}")
            print()


def _print_error(msg: str):
    try:
        from rich.console import Console
        Console(stderr=True).print(f"[red]Error:[/red] {msg}")
    except ImportError:
        print(f"Error: {msg}", file=sys.stderr)


if __name__ == "__main__":
    main()
