from contextlib import closing

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.content_filter_strategy import PruningContentFilterLXML
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator

from daily_summary import store
from daily_summary.sources import hacker_news

CONFIG = CrawlerRunConfig(
    excluded_tags=["nav", "header", "footer", "aside", "form"],
    markdown_generator=DefaultMarkdownGenerator(
        content_filter=PruningContentFilterLXML(),
        options={"ignore_links": True, "ignore_images": True},
    ),
)


async def fetch(crawler: AsyncWebCrawler, url: str) -> str | None:
    result = await crawler.arun(url, config=CONFIG)

    if not result.success:
        return None

    return result.markdown.fit_markdown


async def crawl() -> None:
    with closing(store.connect()) as conn:
        async with AsyncWebCrawler() as crawler:
            for query in ["AI", "Python", "Rust"]:
                articles = hacker_news.filter_articles(hacker_news.fetch(query))

                for article in articles:
                    content = await fetch(crawler, article["url"])
                    store.save(conn, query, article, content)
