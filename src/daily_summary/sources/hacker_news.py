import logging
from datetime import datetime, timedelta, timezone
from typing import TypedDict

import httpx

logger = logging.getLogger(__name__)

JST = timezone(timedelta(hours=9))


class Article(TypedDict):
    title: str
    url: str | None
    story_id: int
    created_at: str
    points: int


def create_date_range() -> tuple[int, int]:
    today = datetime.now(tz=JST)
    yesterday = today - timedelta(days=1)

    start = datetime(yesterday.year, yesterday.month, yesterday.day, tzinfo=JST)
    end = start + timedelta(days=1) - timedelta(seconds=1)

    start_ts = int(start.timestamp())
    end_ts = int(end.timestamp())

    return start_ts, end_ts


def fetch(query: str) -> list[Article]:
    start_ts, end_ts = create_date_range()

    parameters = {
        "query": query,
        "tags": "story",
        "numericFilters": f"created_at_i>={start_ts},created_at_i<={end_ts}",
        "hitsPerPage": 1000,
        "queryType": "prefixNone",
        "typoTolerance": "false",
        "restrictSearchableAttributes": "title",
    }

    results: list[Article] = []

    try:
        response = httpx.get(
            "https://hn.algolia.com/api/v1/search_by_date",
            params=parameters,
            timeout=30,
        )
        response.raise_for_status()
    except httpx.HTTPError:
        logger.exception("Failed to fetch from Hacker News: query=%s", query)
    else:
        data = response.json()

        for hit in data["hits"]:
            results.append(
                {
                    "title": hit.get("title"),
                    "url": hit.get("url"),
                    "story_id": hit.get("story_id"),
                    "created_at": hit.get("created_at"),
                    "points": hit.get("points") or 0,
                }
            )

    return results


def filter_articles(articles: list[Article]) -> list[Article]:
    data = [article for article in articles if article["url"] is not None]
    ranked = sorted(data, key=lambda a: a["points"], reverse=True)
    return ranked[:5]
