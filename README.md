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
        participant CrewAI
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
    Main ->> CrewAI: Text
    CrewAI ->> Ollama: Text (Write)
    Ollama ->> CrewAI: Draft
    CrewAI ->> Ollama: Text + Draft (Review)
    Ollama ->> CrewAI: Summary
    CrewAI ->> Main: Summary
    Main ->> Discord: Summary
```

## Sources

- Hacker News
    - AI : https://hn.algolia.com/api/v1/search_by_date?query=AI&tags=story
    - Python : https://hn.algolia.com/api/v1/search_by_date?query=Python&tags=story
    - Rust : https://hn.algolia.com/api/v1/search_by_date?query=Rust&tags=story
- GitHub
    - Python : https://api.github.com/search/repositories?q=language:Python
    - Rust : https://api.github.com/search/repositories?q=language:Rust
    - Go : https://api.github.com/search/repositories?q=language:Go

## Setup

1. Install the dependencies and the browser for Crawl4AI.

    ```bash
    uv sync
    uv run crawl4ai-setup
    ```

2. Pull the model, and set the context length of the Ollama server to 16384 or more (`OLLAMA_CONTEXT_LENGTH=16384`).

    ```bash
    ollama pull gemma4:26b
    ```

3. Create `.env`.

    ```
    OLLAMA_MODEL=gemma4:26b
    DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
    CREWAI_DISABLE_TELEMETRY=true
    CREWAI_TRACING_ENABLED=false
    ```

## Usage

```bash
uv run python -m daily_summary.cli crawl
uv run python -m daily_summary.cli summarize
```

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
- comments: https://news.ycombinator.com/item?id=...
- points: 215

Summary in 3-5 sentences
```

## Tech Stack

- Python 3.13
    - uv
    - Typer
    - HTTPX
    - Crawl4AI
    - CrewAI
- Ollama
    - gemma4:26b
- SQLite

## Project Structure

```
daily-summary/
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
├── .env
├── data/
│   └── daily_summary.db
└── src/
    └── daily_summary/
        ├── __init__.py
        ├── cli.py
        ├── config.py
        ├── models.py
        ├── sources/
        │   ├── __init__.py
        │   ├── github.py
        │   └── hacker_news.py
        ├── crawl.py
        ├── store.py
        ├── summarize.py
        └── notify.py
```
