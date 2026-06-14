from __future__ import annotations

import logging

import feedparser

from scrapers.models import Trend


FEEDS = (
    "https://feeds.bbci.co.uk/news/rss.xml",
    "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml",
    "https://www.theverge.com/rss/index.xml",
    "https://feeds.npr.org/1001/rss.xml",
)


def fetch_rss_trends(limit_per_feed: int = 8) -> list[Trend]:
    trends: list[Trend] = []
    for feed_url in FEEDS:
        try:
            parsed = feedparser.parse(feed_url)
            feed_name = parsed.feed.get("title", feed_url)
            for index, entry in enumerate(parsed.entries[:limit_per_feed]):
                title = " ".join(entry.get("title", "").split())
                if not title:
                    continue
                summary = " ".join(entry.get("summary", "").split())[:500] or None
                trends.append(
                    Trend(
                        topic=title,
                        source=f"rss:{feed_name}",
                        score=float((limit_per_feed - index) * 100),
                        url=entry.get("link"),
                        summary=summary,
                    )
                )
        except Exception as exc:
            logging.warning("RSS scrape failed for %s: %s", feed_url, exc)
    return trends
