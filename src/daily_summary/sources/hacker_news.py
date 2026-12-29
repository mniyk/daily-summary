import logging
from datetime import datetime, timedelta, timezone
from typing import Any

import httpx

from daily_summary.models import Article

logger = logging.getLogger(__name__)

JST = timezone(timedelta(hours=9))


class HackerNews:
    def __init__(self, query: str) -> None:
        self.query = query

    def run(self) -> list[Article]:
        start_ts, end_ts = self.create_date_range()

        parameters = {
            "query": self.query,
            "tags": "story",
            "numericFilters": f"created_at_i>={start_ts},created_at_i<={end_ts},points>=10",
            "hitsPerPage": 1000,
            "queryType": "prefixNone",
            "typoTolerance": "false",
            "restrictSearchableAttributes": "title",
        }

        hits = self.fetch(parameters)
        articles = self.parse(hits)
        articles = self.select(articles)

        return articles

    def create_date_range(self) -> tuple[int, int]:
        today = datetime.now(tz=JST)
        yesterday = today - timedelta(days=1)

        start = datetime(yesterday.year, yesterday.month, yesterday.day, tzinfo=JST)
        end = start + timedelta(days=1) - timedelta(seconds=1)

        start_ts = int(start.timestamp())
        end_ts = int(end.timestamp())

        return start_ts, end_ts

    def fetch(self, parameters: dict[str, Any]) -> list[dict[str, Any]]:
        try:
            response = httpx.get(
                "https://hn.algolia.com/api/v1/search_by_date",
                params=parameters,
                timeout=30,
            )
            response.raise_for_status()
        except httpx.HTTPError:
            logger.exception(
                "Failed to fetch from Hacker News: parameters=%s", parameters
            )
            return []

        return response.json()["hits"]

    def parse(self, hits: list[dict[str, Any]]) -> list[Article]:
        articles: list[Article] = []

        for hit in hits:
            if not hit.get("url"):
                continue

            articles.append(
                Article(
                    source="HackerNews",
                    topic=self.query,
                    title=hit["title"],
                    url=hit["url"],
                    created_at=hit["created_at"],
                    extra={
                        "comments": f"https://news.ycombinator.com/item?id={hit.get('story_id')}",
                        "points": hit.get("points") or 0,
                    },
                )
            )

        return articles

    def select(self, articles: list[Article]) -> list[Article]:
        ranked = sorted(articles, key=lambda a: a.extra["points"], reverse=True)

        return ranked[:5]
