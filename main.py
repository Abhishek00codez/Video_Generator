from __future__ import annotations

import json
import logging
import argparse

from pipeline import run_pipeline


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%H:%M:%S",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create an autonomous short-form video.")
    parser.add_argument("--topic", help="Manual topic to build the video around.")
    parser.add_argument(
        "--mode",
        choices=["trend", "story"],
        default="trend",
        help="Use trend explainer mode or cinematic storytelling mode.",
    )
    parser.add_argument(
        "--story",
        help="Extra story details, plot, character, tone, or background instruction.",
    )
    parser.add_argument(
        "--language",
        choices=["en", "hi", "es", "fr", "de", "ja"],
        default="en",
        help="Language for the script and voiceover.",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=45,
        help="Target video duration in seconds, between 15 and 90.",
    )
    return parser.parse_args()


def main() -> None:
    configure_logging()
    args = parse_args()
    result = run_pipeline(
        topic=args.topic,
        mode=args.mode,
        story_prompt=args.story,
        language=args.language,
        target_duration_seconds=args.duration,
    )

    logging.info("Done.")
    logging.info("Video: %s", result.video_path)
    logging.info("Metadata: %s", result.metadata_path)


if __name__ == "__main__":
    main()
