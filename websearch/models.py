from dataclasses import dataclass
from typing import Optional


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    position: int
    source: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "position": self.position,
            "title": self.title,
            "url": self.url,
            "snippet": self.snippet,
            "source": self.source,
        }
