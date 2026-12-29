import sqlite3
from pathlib import Path

from daily_summary.sources.hacker_news import Article

DB_PATH = Path("data/daily_summary.db")

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS articles (
    story_id    INTEGER PRIMARY KEY,
    topic       TEXT NOT NULL,
    title       TEXT NOT NULL,
    url         TEXT NOT NULL,
    points      INTEGER NOT NULL,
    created_at  TEXT NOT NULL,
    content     TEXT,
    notified_at TEXT
)
"""

INSERT = """
INSERT INTO articles (story_id, topic, title, url, points, created_at, content)
VALUES (:story_id, :topic, :title, :url, :points, :created_at, :content)
ON CONFLICT (story_id) DO NOTHING
"""

SELECT_UNNOTIFIED = """
SELECT * FROM articles
WHERE notified_at IS NULL
ORDER BY topic, points DESC
"""

MARK_NOTIFIED = """
UPDATE articles
SET notified_at = CURRENT_TIMESTAMP
WHERE story_id = ?
"""


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(CREATE_TABLE)
    return conn


def save(
    conn: sqlite3.Connection, topic: str, article: Article, content: str | None
) -> None:
    with conn:
        conn.execute(INSERT, {**article, "topic": topic, "content": content})


def load_unnotified(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return conn.execute(SELECT_UNNOTIFIED).fetchall()


def mark_notified(conn: sqlite3.Connection, story_id: int) -> None:
    with conn:
        conn.execute(MARK_NOTIFIED, (story_id,))
