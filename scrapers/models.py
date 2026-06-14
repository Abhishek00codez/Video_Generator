from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(order=True)
class Trend:
    sort_index: float = field(init=False, repr=False)
    topic: str
    source: str
    score: float
    url: str | None = None
    summary: str | None = None

    def __post_init__(self) -> None:
        self.sort_index = self.score

    def to_dict(self) -> dict[str, object]:
        return {
            "topic": self.topic,
            "source": self.source,
            "score": self.score,
            "url": self.url,
            "summary": self.summary,
        }
