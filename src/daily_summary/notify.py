import logging

import httpx

from daily_summary import config
from daily_summary.models import Article

logger = logging.getLogger(__name__)

# httpx logs request URLs at INFO, which would expose the webhook token.
logging.getLogger("httpx").setLevel(logging.WARNING)

MAX_LENGTH = 2000
SUPPRESS_EMBEDS = 1 << 2
NO_SUMMARY = "(本文を取得できなかったため、要約はありません)"


class Notifier:
    def __init__(self) -> None:
        if not config.DISCORD_WEBHOOK_URL:
            raise RuntimeError("DISCORD_WEBHOOK_URL is not set")

        self.url = config.DISCORD_WEBHOOK_URL

    def send(self, article: Article) -> bool:
        payload = {
            "content": self.build(article),
            "flags": SUPPRESS_EMBEDS,
            "allowed_mentions": {"parse": []},
        }

        try:
            response = httpx.post(self.url, json=payload, timeout=30)
        except httpx.HTTPError as error:
            logger.error("Failed to send to Discord: %s", type(error).__name__)
            return False

        if not response.is_success:
            logger.error("Failed to send to Discord: status=%s", response.status_code)

        return response.is_success

    def build(self, article: Article) -> str:
        lines = [
            f"**[{article.topic}] {article.title}**",
            f"- {article.url}",
            *[f"- {key}: {value}" for key, value in article.extra.items()],
            "",
            article.summary or NO_SUMMARY,
        ]

        return "\n".join(lines)[:MAX_LENGTH]
