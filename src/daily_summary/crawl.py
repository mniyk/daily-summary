from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.content_filter_strategy import PruningContentFilterLXML
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator

from daily_summary.sources.hacker_news import HackerNews
from daily_summary.store import Store


class Crawler:
    def __init__(self) -> None:
        self.config = CrawlerRunConfig(
            excluded_tags=["nav", "header", "footer", "aside", "form"],
            markdown_generator=DefaultMarkdownGenerator(
                content_filter=PruningContentFilterLXML(),
                options={"ignore_links": True, "ignore_images": True},
            ),
        )

    async def run(self) -> None:
        with Store() as store:
            async with AsyncWebCrawler() as crawler:
                for query in ["AI", "Python", "Rust"]:
                    hn = HackerNews(query=query)
                    articles = hn.run()

                    for article in articles:
                        article.content = await self.fetch(crawler, article.url)
                        store.save(article)

    async def fetch(self, crawler: AsyncWebCrawler, url: str) -> str | None:
        result = await crawler.arun(url, config=self.config)

        if not result.success:
            return None

        return result.markdown.fit_markdown
