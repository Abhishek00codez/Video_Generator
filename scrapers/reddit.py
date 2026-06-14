from __future__ import annotations

import logging
import os
from collections import Counter

import requests
import feedparser

from scrapers.models import Trend


SUBREDDITS = ("technology", "worldnews", "news", "Futurology", "YouTubeHaiku")


def _clean_title(title: str) -> str:
    return " ".join(title.replace("|", " ").replace(":", " ").split())


def fetch_reddit_trends(limit: int = 10) -> list[Trend]:
    trends: list[Trend] = []

    try:
        import praw

        client_id = os.getenv("REDDIT_CLIENT_ID")
        client_secret = os.getenv("REDDIT_CLIENT_SECRET")
        user_agent = os.getenv("REDDIT_USER_AGENT", "trend-video-agent/0.1")

        if client_id and client_secret:
            reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                user_agent=user_agent,
            )
            for subreddit_name in SUBREDDITS:
                for post in reddit.subreddit(subreddit_name).hot(limit=limit):
                    if getattr(post, "stickied", False):
                        continue
                    title = _clean_title(post.title)
                    score = float(getattr(post, "score", 0)) + float(getattr(post, "num_comments", 0)) * 2
                    trends.append(
                        Trend(
                            topic=title,
                            source=f"reddit:r/{subreddit_name}",
                            score=score,
                            url=f"https://reddit.com{post.permalink}",
                            summary=getattr(post, "selftext", "")[:500] or None,
                        )
                    )
            return trends
    except Exception as exc:
        logging.warning("PRAW Reddit scrape failed, trying public JSON: %s", exc)

    headers = {"User-Agent": os.getenv("REDDIT_USER_AGENT", "trend-video-agent/0.1")}
    for subreddit_name in SUBREDDITS:
        url = f"https://www.reddit.com/r/{subreddit_name}/hot.json?limit={limit}"
        try:
            response = requests.get(url, headers=headers, timeout=12)
            response.raise_for_status()
            for child in response.json().get("data", {}).get("children", []):
                data = child.get("data", {})
                if data.get("stickied"):
                    continue
                title = _clean_title(data.get("title", ""))
                if not title:
                    continue
                score = float(data.get("score", 0)) + float(data.get("num_comments", 0)) * 2
                trends.append(
                    Trend(
                        topic=title,
                        source=f"reddit-json:r/{subreddit_name}",
                        score=score,
                        url=f"https://reddit.com{data.get('permalink', '')}",
                        summary=(data.get("selftext") or "")[:500] or None,
                    )
                )
        except Exception as exc:
            logging.warning("Reddit JSON scrape failed for r/%s: %s", subreddit_name, exc)

    if not trends:
        for subreddit_name in SUBREDDITS:
            url = f"https://www.reddit.com/r/{subreddit_name}/hot/.rss"
            try:
                parsed = feedparser.parse(url, request_headers=headers)
                for index, entry in enumerate(parsed.entries[:limit]):
                    title = _clean_title(entry.get("title", ""))
                    if not title:
                        continue
                    trends.append(
                        Trend(
                            topic=title,
                            source=f"reddit-rss:r/{subreddit_name}",
                            score=float((limit - index) * 75),
                            url=entry.get("link"),
                            summary=(entry.get("summary") or "")[:500] or None,
                        )
                    )
            except Exception as exc:
                logging.warning("Reddit RSS scrape failed for r/%s: %s", subreddit_name, exc)

    if trends:
        word_counts = Counter(
            word.lower().strip(".,!?()[]{}")
            for trend in trends
            for word in trend.topic.split()
            if len(word) > 4
        )
        for trend in trends:
            trend.score += sum(word_counts[word.lower().strip(".,!?()[]{}")] for word in trend.topic.split())

    return trends
