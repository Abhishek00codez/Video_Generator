from __future__ import annotations

import logging

import feedparser

from scrapers.models import Trend


def _fetch_google_trends_rss(limit: int) -> list[Trend]:
    parsed = feedparser.parse("https://trends.google.com/trending/rss?geo=US")
    trends: list[Trend] = []
    for index, entry in enumerate(parsed.entries[:limit]):
        title = str(entry.get("title", "")).strip()
        if not title:
            continue
        trends.append(
            Trend(
                topic=title,
                source="google-trends-rss:united_states",
                score=float((limit - index) * 240),
                url=entry.get("link"),
                summary=" ".join(str(entry.get("summary", "")).split())[:500] or None,
            )
        )
    return trends


def fetch_google_trends(limit: int = 10) -> list[Trend]:
    try:
        from pytrends.request import TrendReq

        pytrends = TrendReq(hl="en-US", tz=330, timeout=(10, 20), retries=1, backoff_factor=0.2)
        searches_df = pytrends.trending_searches(pn="united_states")
        topics = [str(item).strip() for item in searches_df[0].head(limit).tolist() if str(item).strip()]
        return [
            Trend(
                topic=topic,
                source="google-trends:united_states",
                score=float((limit - index) * 250),
            )
            for index, topic in enumerate(topics)
        ]
    except Exception as exc:
        logging.warning("Google Trends pytrends scrape failed, trying RSS fallback: %s", exc)
        try:
            return _fetch_google_trends_rss(limit)
        except Exception as rss_exc:
            logging.warning("Google Trends RSS scrape failed: %s", rss_exc)
            return []
