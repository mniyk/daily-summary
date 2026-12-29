import asyncio
import logging

import typer

from daily_summary import crawl as crawler
from daily_summary import summarize as summarizer

app = typer.Typer()


@app.callback()
def main() -> None:
    """Collect articles and send a daily summary to Discord."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


@app.command()
def crawl() -> None:
    """Fetch yesterday's top stories and their content."""
    asyncio.run(crawler.crawl())


@app.command()
def summarize() -> None:
    """Summarize the stored articles."""
    summarizer.summarize()


if __name__ == "__main__":
    app()
