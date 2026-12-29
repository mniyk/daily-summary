import logging
from datetime import UTC, datetime, timedelta
from typing import Any

import httpx

from daily_summary.models import Article

logger = logging.getLogger(__name__)


class GitHub:
    def __init__(self, language: str) -> None:
        self.language = language

    def run(self) -> list[Article]:
        created = (datetime.now(tz=UTC) - timedelta(days=14)).date()

        parameters = {
            "q": f"language:{self.language} created:{created} stars:>=500 forks:>=10",
            "sort": "stars",
            "order": "desc",
            "per_page": 100,
        }

        repositories = self.fetch(parameters)
        repositories = self.select(repositories)
        articles = self.parse(repositories)

        return articles

    def fetch(self, parameters: dict[str, Any]) -> list[dict[str, Any]]:
        try:
            response = httpx.get(
                "https://api.github.com/search/repositories",
                params=parameters,
                timeout=30,
            )
            response.raise_for_status()
        except httpx.HTTPError:
            logger.exception("Failed to fetch from GitHub: language=%s", self.language)
            return []

        return response.json()["items"]

    def parse(self, repositories: list[dict[str, Any]]) -> list[Article]:
        return [
            Article(
                source="GitHub",
                topic=self.language,
                title=repository["full_name"],
                url=repository["html_url"],
                created_at=repository["created_at"],
                extra={"stars": repository["stargazers_count"]},
            )
            for repository in repositories
        ]

    def select(self, repositories: list[dict[str, Any]]) -> list[dict[str, Any]]:
        licensed = [r for r in repositories if r["license"]]

        return licensed[:5]
