from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

try:
    from moviepy.editor import AudioFileClip
except ImportError:
    try:
        from moviepy import AudioFileClip
    except ImportError:
        AudioFileClip = None

from media_composer.composer import compose_video
from scrapers.models import Trend
from scrapers.trend_selector import select_top_trend
from scripting.llm_client import generate_video_package
from scripting.tts import synthesize_voiceover


ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "output"


@dataclass
class PipelineResult:
    run_dir: Path
    video_path: Path
    metadata_path: Path
    script_path: Path
    trend_path: Path
    topic: str
    title: str
    mode: str


def safe_slug(value: str, max_len: int = 58) -> str:
    cleaned = "".join(ch.lower() if ch.isalnum() else "-" for ch in value)
    cleaned = "-".join(part for part in cleaned.split("-") if part)
    return (cleaned or "trend-video")[:max_len].strip("-")


def run_pipeline(
    topic: str | None = None,
    mode: str = "trend",
    story_prompt: str | None = None,
    language: str = "en",
    target_duration_seconds: int = 45,
    output_dir: Path = OUTPUT_DIR,
) -> PipelineResult:
    output_dir.mkdir(parents=True, exist_ok=True)
    normalized_mode = "story" if mode == "story" else "trend"

    if topic and topic.strip():
        selected = Trend(
            topic=topic.strip(),
            source="manual-input",
            score=10000.0,
            summary=story_prompt.strip() if story_prompt else None,
        )
        logging.info("Using manual topic: %s", selected.topic)
    else:
        logging.info("Discovering current trends...")
        selected = select_top_trend()
        logging.info("Selected topic: %s", selected.topic)

    logging.info("Writing %s script and social metadata...", normalized_mode)
    package = generate_video_package(
        selected,
        content_mode=normalized_mode,
        story_prompt=story_prompt,
        language=language,
        target_duration_seconds=target_duration_seconds,
    )

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    run_dir = output_dir / f"{timestamp}-{safe_slug(selected.topic)}"
    run_dir.mkdir(parents=True, exist_ok=True)

    script_path = run_dir / "script.txt"
    script_path.write_text(package.script, encoding="utf-8")

    trend_path = run_dir / "trend.json"
    trend_path.write_text(
        json.dumps(selected.to_dict(), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    logging.info("Generating voiceover...")
    audio_path = synthesize_voiceover(package.script, run_dir / "voiceover.mp3", language=language)

    logging.info("Rendering video...")
    video_path = run_dir / "final.mp4"
    compose_video(
        topic=selected.topic,
        script=package.script,
        audio_path=audio_path,
        output_path=video_path,
        visual_prompts=package.visual_prompts,
        content_mode=normalized_mode,
        target_duration_seconds=target_duration_seconds,
    )

    # Calculate actual video duration
    if AudioFileClip:
        audio_clip = AudioFileClip(str(audio_path))
        video_duration = min(audio_clip.duration, target_duration_seconds if target_duration_seconds else 120)
        audio_clip.close()
    else:
        video_duration = target_duration_seconds or 45

    metadata_path = run_dir / "metadata.json"
    metadata = {
        "topic": selected.topic,
        "mode": normalized_mode,
        "source": selected.source,
        "score": selected.score,
        "title": package.title,
        "description": package.description,
        "hashtags": package.hashtags,
        "visual_prompts": package.visual_prompts,
        "story_prompt": story_prompt,
        "language": language,
        "target_duration_seconds": target_duration_seconds,
        "duration_seconds": round(video_duration, 1),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "video_file": video_path.name,
        "audio_file": audio_path.name,
        "script_file": script_path.name,
    }
    metadata_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")

    return PipelineResult(
        run_dir=run_dir,
        video_path=video_path,
        metadata_path=metadata_path,
        script_path=script_path,
        trend_path=trend_path,
        topic=selected.topic,
        title=package.title,
        mode=normalized_mode,
    )
