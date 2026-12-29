import json
import sqlite3
from dataclasses import asdict
from pathlib import Path
from typing import Self

from daily_summary.models import Article

DB_PATH = Path("data/daily_summary.db")

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS articles (
    url         TEXT PRIMARY KEY,
    source      TEXT NOT NULL,
    topic       TEXT NOT NULL,
    title       TEXT NOT NULL,
    created_at  TEXT NOT NULL,
    content     TEXT,
    summary     TEXT,
    extra       TEXT NOT NULL,
    notified_at TEXT
)
"""

INSERT = """
INSERT INTO articles (url, source, topic, title, created_at, content, summary, extra)
VALUES (:url, :source, :topic, :title, :created_at, :content, :summary, :extra)
ON CONFLICT (url) DO NOTHING
"""

SELECT_UNNOTIFIED = """
SELECT url, source, topic, title, created_at, content, summary, extra
FROM articles
WHERE notified_at IS NULL
ORDER BY topic, rowid
"""

UPDATE_SUMMARY = "UPDATE articles SET summary = ? WHERE url = ?"

MARK_NOTIFIED = "UPDATE articles SET notified_at = CURRENT_TIMESTAMP WHERE url = ?"


class Store:
    def __init__(self) -> None:
        DB_PATH.parent.mkdir(exist_ok=True)
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(CREATE_TABLE)

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        self.conn.close()

    def save(self, article: Article) -> None:
        with self.conn:
            self.conn.execute(
                INSERT, {**asdict(article), "extra": json.dumps(article.extra)}
            )

    def load(self) -> list[Article]:
        rows = self.conn.execute(SELECT_UNNOTIFIED).fetchall()

        return [Article(**{**row, "extra": json.loads(row["extra"])}) for row in rows]

    def update(self, article: Article) -> None:
        with self.conn:
            self.conn.execute(UPDATE_SUMMARY, (article.summary, article.url))

    def mark(self, article: Article) -> None:
        with self.conn:
            self.conn.execute(MARK_NOTIFIED, (article.url,))
