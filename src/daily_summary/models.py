from dataclasses import dataclass, field
from typing import Any


@dataclass(kw_only=True)
class Article:
    source: str
    topic: str
    title: str
    url: str
    created_at: str
    content: str | None = None
    summary: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)
