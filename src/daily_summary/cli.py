import asyncio
import logging

import typer

from daily_summary.crawl import Crawler
from daily_summary.summarize import Summarizer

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
    asyncio.run(Crawler().run())


@app.command()
def summarize() -> None:
    """Summarize the stored articles and send them to Discord."""
    Summarizer().run()


if __name__ == "__main__":
    app()
