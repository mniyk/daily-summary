import logging
import sqlite3
import time

import httpx

from daily_summary import config

logger = logging.getLogger(__name__)

# httpx logs request URLs at INFO, which would expose the webhook token.
logging.getLogger("httpx").setLevel(logging.WARNING)

MAX_LENGTH = 2000
MAX_ATTEMPTS = 3
SUPPRESS_EMBEDS = 1 << 2
NO_SUMMARY = "(本文を取得できなかったため、要約はありません)"


def build_message(article: sqlite3.Row, summary: str | None) -> str:
    message = (
        f"**[{article['topic']}] {article['title']}**\n"
        f"- {article['url']}\n"
        f"- https://news.ycombinator.com/item?id={article['story_id']}\n"
        f"- {article['points']} points\n"
        "\n"
        f"{summary or NO_SUMMARY}"
    )

    return message[:MAX_LENGTH]


def send(article: sqlite3.Row, summary: str | None) -> bool:
    payload = {
        "content": build_message(article, summary),
        "flags": SUPPRESS_EMBEDS,
        "allowed_mentions": {"parse": []},
    }

    for _ in range(MAX_ATTEMPTS):
        try:
            response = httpx.post(config.DISCORD_WEBHOOK_URL, json=payload, timeout=30)
        except httpx.HTTPError as error:
            logger.error("Failed to send to Discord: %s", type(error).__name__)
            return False

        if response.status_code == httpx.codes.TOO_MANY_REQUESTS:
            time.sleep(float(response.headers.get("Retry-After", 1)))
            continue

        if response.is_success:
            return True

        logger.error("Failed to send to Discord: status=%s", response.status_code)
        return False

    logger.error("Failed to send to Discord: rate limited")
    return False
