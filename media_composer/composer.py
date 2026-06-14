from __future__ import annotations

import math
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


WIDTH = 720
HEIGHT = 1280
FPS = 24


def _moviepy_imports():
    try:
        from moviepy import AudioFileClip, CompositeVideoClip, ImageClip, concatenate_videoclips
    except ImportError:
        from moviepy.editor import AudioFileClip, CompositeVideoClip, ImageClip, concatenate_videoclips
    return AudioFileClip, CompositeVideoClip, ImageClip, concatenate_videoclips


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def _chunks(script: str, count: int) -> list[str]:
    sentences = [part.strip() for part in script.replace("?", ".").replace("!", ".").split(".") if part.strip()]
    if not sentences:
        sentences = [script]

    chunks: list[str] = []
    current = ""
    target_chars = max(70, math.ceil(len(script) / max(count, 1)))
    for sentence in sentences:
        candidate = f"{current} {sentence}".strip()
        if current and len(candidate) > target_chars:
            chunks.append(current)
            current = sentence
        else:
            current = candidate
    if current:
        chunks.append(current)

    while len(chunks) < count:
        chunks.append(chunks[-1])
    return chunks[:count]


def _gradient_background() -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), "#101820")
    pixels = image.load()
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(16 + 14 * ratio)
        g = int(24 + 44 * ratio)
        b = int(32 + 88 * ratio)
        for x in range(WIDTH):
            glow = int(34 * (1 - abs((x / WIDTH) - 0.5) * 2) * (1 - ratio * 0.5))
            pixels[x, y] = (min(255, r + glow), min(255, g + glow), min(255, b + glow))
    return image


def _make_character(path: Path) -> None:
    image = Image.new("RGBA", (210, 310), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    draw.ellipse((64, 18, 146, 100), fill="#ffd7a8", outline="#162033", width=4)
    draw.arc((72, 54, 138, 94), 10, 170, fill="#162033", width=4)
    draw.ellipse((86, 52, 98, 64), fill="#162033")
    draw.ellipse((112, 52, 124, 64), fill="#162033")
    draw.rounded_rectangle((52, 104, 158, 220), radius=34, fill="#f9d84a", outline="#162033", width=5)
    draw.line((58, 132, 20, 184), fill="#ffd7a8", width=16)
    draw.line((152, 132, 190, 178), fill="#ffd7a8", width=16)
    draw.line((82, 218, 58, 292), fill="#425f80", width=18)
    draw.line((128, 218, 152, 292), fill="#425f80", width=18)
    draw.ellipse((40, 282, 82, 304), fill="#162033")
    draw.ellipse((134, 282, 176, 304), fill="#162033")
    image.save(path)


def _draw_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    y: int,
    font,
    fill: str,
    spacing: int = 14,
    width: int = 22,
) -> None:
    lines = textwrap.wrap(text, width=width)
    line_heights = []
    for line in lines:
        box = draw.textbbox((0, 0), line, font=font)
        line_heights.append(box[3] - box[1])
    total_height = sum(line_heights) + spacing * max(0, len(lines) - 1)
    cursor_y = y - total_height // 2
    for line, line_height in zip(lines, line_heights):
        box = draw.textbbox((0, 0), line, font=font)
        line_width = box[2] - box[0]
        x = (WIDTH - line_width) // 2
        draw.text((x + 4, cursor_y + 4), line, font=font, fill="#000000")
        draw.text((x, cursor_y), line, font=font, fill=fill)
        cursor_y += line_height + spacing


def _make_caption_frame(
    topic: str,
    caption: str,
    visual_prompt: str,
    index: int,
    total: int,
    path: Path,
    content_mode: str,
) -> None:
    image = _gradient_background()
    draw = ImageDraw.Draw(image)
    title_font = _font(40)
    caption_font = _font(56)
    label_font = _font(28)
    scene_font = _font(32)

    label = "STORY MODE" if content_mode == "story" else "TRENDING NOW"
    draw.rounded_rectangle((46, 58, 674, 128), radius=20, fill="#f9d84a")
    _draw_centered_text(draw, label, 94, label_font, "#111111", spacing=8, width=28)

    if content_mode == "story":
        draw.rounded_rectangle((60, 168, 660, 430), radius=30, fill="#18324a", outline="#f9d84a", width=3)
        _draw_centered_text(draw, f"Scene {index + 1}", 208, label_font, "#f9d84a", spacing=8, width=24)
        _draw_centered_text(draw, visual_prompt or topic, 315, scene_font, "#f7fbff", spacing=10, width=29)
    else:
        _draw_centered_text(draw, topic[:95], 255, title_font, "#f7fbff", spacing=8, width=24)

    _draw_centered_text(draw, caption, 674, caption_font, "#ffffff", spacing=14)

    progress_width = int(574 * ((index + 1) / total))
    draw.rounded_rectangle((74, 1174, 648, 1196), radius=12, fill="#2e4359")
    draw.rounded_rectangle((74, 1174, 74 + progress_width, 1196), radius=12, fill="#f9d84a")

    image.save(path)


def compose_video(
    topic: str,
    script: str,
    audio_path: Path,
    output_path: Path,
    visual_prompts: list[str] | None = None,
    content_mode: str = "trend",
    target_duration_seconds: int | None = None,
) -> Path:
    AudioFileClip, CompositeVideoClip, ImageClip, concatenate_videoclips = _moviepy_imports()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    frames_dir = output_path.parent / "frames"
    frames_dir.mkdir(exist_ok=True)

    audio = AudioFileClip(str(audio_path))
    if target_duration_seconds:
        target_duration_seconds = max(8, min(120, int(target_duration_seconds)))
        if audio.duration and audio.duration > target_duration_seconds:
            audio = audio.subclipped(0, target_duration_seconds)
    duration = max(float(audio.duration or 0), 8.0)
    clip_count = max(4, min(10, math.ceil(duration / 4)))
    captions = _chunks(script, clip_count)
    visual_prompts = visual_prompts or []
    clip_duration = duration / clip_count
    character_path = frames_dir / "character.png"
    _make_character(character_path)

    clips = []
    for index, caption in enumerate(captions):
        frame_path = frames_dir / f"frame_{index:02d}.png"
        visual_prompt = visual_prompts[index % len(visual_prompts)] if visual_prompts else topic
        _make_caption_frame(topic, caption, visual_prompt, index, clip_count, frame_path, content_mode)
        background = ImageClip(str(frame_path)).with_duration(clip_duration)
        character = ImageClip(str(character_path)).with_duration(clip_duration)

        start_x = -80 if index % 2 == 0 else WIDTH - 130
        end_x = WIDTH - 130 if index % 2 == 0 else -80
        base_y = 865 if content_mode == "story" else 830

        def position(t, sx=start_x, ex=end_x, y=base_y, scene_duration=clip_duration):
            progress = min(1.0, max(0.0, t / max(scene_duration, 0.1)))
            wave = math.sin(progress * math.pi * 4) * 18
            return (sx + (ex - sx) * progress, y + wave)

        animated_scene = CompositeVideoClip(
            [background, character.with_position(position)],
            size=(WIDTH, HEIGHT),
        ).with_duration(clip_duration)
        clips.append(animated_scene)

    video = concatenate_videoclips(clips, method="compose").with_audio(audio)
    video.write_videofile(
        str(output_path),
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        preset="ultrafast",
        threads=4,
        ffmpeg_params=["-pix_fmt", "yuv420p", "-movflags", "+faststart"],
        logger=None,
    )
    video.close()
    audio.close()
    for clip in clips:
        clip.close()
    return output_path
