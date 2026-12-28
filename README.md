# Daily Summary

Collects articles from the sources every day, stores them in SQLite, and sends a daily summary to Discord.

## Architecture

```mermaid
sequenceDiagram
    box User
        participant Discord
    end

    box FullTower(Ubuntu)
        participant Main
        participant HTTPX
        participant Crawl4AI
        participant SQLite
        participant Ollama
    end

    box Internet
        participant Sources
        participant ArticleSite
    end

	Main ->> HTTPX: Start
	HTTPX ->> Sources: Request
	Sources ->> HTTPX: Response
	HTTPX ->> Main: Response
	Main ->> Crawl4AI: ArticleSiteURL
    Crawl4AI ->> ArticleSite: Request
    ArticleSite ->> Crawl4AI: Response
	Crawl4AI ->> Main: Response
    Main ->> SQLite: Text
    Main ->> SQLite: SQL
    SQLite ->> Main: Text
    Main ->> Ollama: Text
    Ollama ->> Main: Summary
    Main ->> Discord: Summary
```

## Sources

- Hacker News
    - AI : https://hn.algolia.com/api/v1/search_by_date?query=AI&tags=story
    - Python : https://hn.algolia.com/api/v1/search_by_date?query=Python&tags=story
    - Rust : https://hn.algolia.com/api/v1/search_by_date?query=Rust&tags=story

## Schedule

```cron
0 3 * * * /home/mniyk/.local/bin/uv run --directory /home/mniyk/Work/daily-summary python -m daily_summary.cli crawl
0 4 * * * /home/mniyk/.local/bin/uv run --directory /home/mniyk/Work/daily-summary python -m daily_summary.cli summarize
```

## Output

- Discord : One channel, one message per article

```
**[AI] Title of the article**
- https://example.com/article
- https://news.ycombinator.com/item?id=...
- 215 points

Summary in 3-5 sentences
```

## Tech Stack

- Python 3.13
    - uv
	- HTTPX
    - Crawl4AI
- Ollama
    - gemma4:26b
- SQLite

## Project Structure

```
daily-summary/
├── README.md
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
├── .env
└── src/
    └── daily_summary/
        ├── __init__.py
        ├── cli.py
        ├── config.py
        ├── sources/
        │   ├── __init__.py
        │   └── hacker_news.py
        ├── crawl.py
        ├── store.py
        ├── summarize.py
        └── notify.py
```

