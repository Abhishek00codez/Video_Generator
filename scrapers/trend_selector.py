from __future__ import annotations

import logging
import re
from collections import Counter

from scrapers.google_trends import fetch_google_trends
from scrapers.models import Trend
from scrapers.reddit import fetch_reddit_trends
from scrapers.rss import fetch_rss_trends


FALLBACK_TRENDS = [
    Trend(
        topic="AI agents are transforming how creators produce short videos",
        source="fallback:local",
        score=1.0,
        summary="A resilient fallback topic used only if live trend providers are unavailable.",
    )
]


def _tokens(value: str) -> set[str]:
    return {
        token.lower()
        for token in re.findall(r"[A-Za-z][A-Za-z0-9]+", value)
        if len(token) > 4
    }


def select_top_trend() -> Trend:
    trends = []
    trends.extend(fetch_google_trends())
    trends.extend(fetch_reddit_trends())
    trends.extend(fetch_rss_trends())

    if not trends:
        logging.warning("All live trend sources failed; using fallback topic.")
        return FALLBACK_TRENDS[0]

    token_frequency = Counter(token for trend in trends for token in _tokens(trend.topic))
    for trend in trends:
        overlap_bonus = sum(token_frequency[token] for token in _tokens(trend.topic)) * 25
        source_bonus = 150 if trend.source.startswith("google-trends") else 0
        trend.score += overlap_bonus + source_bonus

    return max(trends, key=lambda trend: trend.score)
