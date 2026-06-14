from __future__ import annotations

import json
import logging
import os
import re
from dataclasses import dataclass

import requests
from dotenv import load_dotenv

from scrapers.models import Trend


load_dotenv()

LANGUAGE_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "ja": "Japanese",
}


@dataclass
class VideoPackage:
    script: str
    title: str
    description: str
    hashtags: list[str]
    visual_prompts: list[str]


def _extract_json(text: str) -> dict[str, object]:
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    raw = fenced.group(1) if fenced else text
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("No JSON object found in LLM response")
    return json.loads(raw[start : end + 1])


def _fallback_package(trend: Trend, target_duration_seconds: int = 45) -> VideoPackage:
    compact_topic = trend.topic.rstrip(".")
    script = (
        f"Stop scrolling. {compact_topic} is suddenly everywhere, and there is a reason. "
        "The trend is moving fast because it connects to something people already care about: "
        "money, attention, safety, or the future. Here is the simple version. "
        f"{compact_topic} is not just a headline. It is a signal that behavior is changing right now. "
        "If this keeps growing, expect copycats, hot takes, and a wave of new opportunities within days. "
        "Follow this story closely, because the early signals usually appear before the mainstream catches up."
    )
    if target_duration_seconds <= 25:
        script = " ".join(script.split()[:55])
    return VideoPackage(
        script=script,
        title=f"This trend is exploding: {compact_topic[:55]}",
        description=(
            f"A quick breakdown of why '{compact_topic}' is gaining attention right now, "
            "what it means, and why creators should watch it."
        ),
        hashtags=["#trending", "#shorts", "#viral", "#news", "#aitools"],
        visual_prompts=[
            "Fast moving headline montage",
            "Creator watching a trend spike on a dashboard",
            "Simple timeline showing the story spreading",
            "Final bold takeaway screen",
        ],
    )


def _fallback_story_package(
    topic: str,
    story_prompt: str | None = None,
    target_duration_seconds: int = 45,
) -> VideoPackage:
    seed = (story_prompt or topic).strip().rstrip(".")
    script = (
        f"Imagine this: {seed}. At first, it looks like an ordinary moment. "
        "But then one small decision changes everything. The pressure rises, the goal becomes clear, "
        "and the main character has to choose between staying safe or stepping into the unknown. "
        "Every great story turns on that choice. By the end, the lesson is simple: the moment you avoid "
        "is often the moment that changes your life."
    )
    if target_duration_seconds <= 25:
        script = " ".join(script.split()[:55])
    return VideoPackage(
        script=script,
        title=f"A short story about {topic[:52]}",
        description=f"A cinematic storytelling short based on: {topic}",
        hashtags=["#storytelling", "#shortstory", "#cinematic", "#shorts", "#motivation"],
        visual_prompts=[
            "Opening scene with the main character facing a quiet problem",
            "The conflict grows and the world feels bigger",
            "A turning point forces an emotional decision",
            "A cinematic ending with a clear lesson",
        ],
    )


def generate_video_package(
    trend: Trend,
    content_mode: str = "trend",
    story_prompt: str | None = None,
    language: str = "en",
    target_duration_seconds: int = 45,
) -> VideoPackage:
    is_story = content_mode == "story"
    language_name = LANGUAGE_NAMES.get(language, "English")
    target_duration_seconds = max(15, min(90, int(target_duration_seconds)))
    target_words = max(35, min(190, int(target_duration_seconds * 2.25)))
    prompt = f"""
You create high-retention vertical YouTube Shorts, TikTok, and Instagram Reels.

Topic: {trend.topic}
Source: {trend.source}
Mode: {"cinematic storytelling" if is_story else "trend explainer"}
Story idea or extra instruction: {story_prompt or "No extra instruction provided."}
Context: {trend.summary or "No extra context available."}
Language: {language_name}
Target duration: about {target_duration_seconds} seconds.

{"Write it like a narrated mini story with a beginning, conflict, turning point, and ending. Keep it cinematic and easy to visualize." if is_story else "Write it like a fast trend breakdown with a sharp hook and clear takeaway."}
Write the script in {language_name}. Aim for about {target_words} spoken words. Do not include stage directions in the script.

Return strict JSON only with these keys:
{{
  "script": "A 30-60 second fast-paced voiceover script. No stage directions.",
  "title": "A clicky but non-misleading Shorts/TikTok title under 80 characters.",
  "description": "A concise social description.",
  "hashtags": ["#tag1", "#tag2", "#tag3", "#tag4", "#tag5"],
  "visual_prompts": [
    "Scene 1 visual idea for background video/image",
    "Scene 2 visual idea for background video/image",
    "Scene 3 visual idea for background video/image",
    "Scene 4 visual idea for background video/image"
  ]
}}
"""

    api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
    try:
        if os.getenv("OPENROUTER_API_KEY"):
            model = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-haiku")
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "http://localhost",
                    "X-Title": "Autonomous Trending Video Creator",
                },
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.8,
                    "max_tokens": 900,
                },
                timeout=45,
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
        elif os.getenv("ANTHROPIC_API_KEY"):
            model = os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-latest")
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": api_key or "",
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "max_tokens": 900,
                    "temperature": 0.8,
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=45,
            )
            response.raise_for_status()
            content = response.json()["content"][0]["text"]
        else:
            logging.warning("No OPENROUTER_API_KEY or ANTHROPIC_API_KEY found; using local script fallback.")
            return (
                _fallback_story_package(trend.topic, story_prompt, target_duration_seconds)
                if is_story
                else _fallback_package(trend, target_duration_seconds)
            )

        data = _extract_json(content)
        hashtags = data.get("hashtags", [])
        if isinstance(hashtags, str):
            hashtags = [tag.strip() for tag in hashtags.split() if tag.strip()]
        visual_prompts = data.get("visual_prompts", [])
        if isinstance(visual_prompts, str):
            visual_prompts = [line.strip() for line in visual_prompts.splitlines() if line.strip()]
        return VideoPackage(
            script=str(data["script"]).strip(),
            title=str(data["title"]).strip(),
            description=str(data["description"]).strip(),
            hashtags=[str(tag if str(tag).startswith("#") else f"#{tag}").strip() for tag in hashtags][:8],
            visual_prompts=[str(item).strip() for item in visual_prompts if str(item).strip()][:8],
        )
    except Exception as exc:
        logging.warning("LLM generation failed; using local script fallback: %s", exc)
        return (
            _fallback_story_package(trend.topic, story_prompt, target_duration_seconds)
            if is_story
            else _fallback_package(trend, target_duration_seconds)
        )
