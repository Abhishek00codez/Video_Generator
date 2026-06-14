from __future__ import annotations

import asyncio
import logging
import subprocess
from pathlib import Path


VOICE_BY_LANGUAGE = {
    "en": "en-US-AriaNeural",
    "hi": "hi-IN-SwaraNeural",
    "es": "es-ES-ElviraNeural",
    "fr": "fr-FR-DeniseNeural",
    "de": "de-DE-KatjaNeural",
    "ja": "ja-JP-NanamiNeural",
}

GTTS_LANGUAGE = {
    "en": "en",
    "hi": "hi",
    "es": "es",
    "fr": "fr",
    "de": "de",
    "ja": "ja",
}


async def _edge_tts(text: str, output_path: Path, language: str) -> None:
    import edge_tts

    voice = VOICE_BY_LANGUAGE.get(language, VOICE_BY_LANGUAGE["en"])
    communicate = edge_tts.Communicate(text=text, voice=voice, rate="+12%")
    await communicate.save(str(output_path))


def _gtts(text: str, output_path: Path, language: str) -> None:
    from gtts import gTTS

    tts = gTTS(text=text, lang=GTTS_LANGUAGE.get(language, "en"), tld="com")
    tts.save(str(output_path))


def _windows_sapi(text: str, output_path: Path) -> Path:
    wav_path = output_path.with_suffix(".wav")
    escaped_text = text.replace("'", "''")
    escaped_path = str(wav_path).replace("'", "''")
    command = (
        "Add-Type -AssemblyName System.Speech; "
        "$speak = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$speak.Rate = 2; "
        f"$speak.SetOutputToWaveFile('{escaped_path}'); "
        f"$speak.Speak('{escaped_text}'); "
        "$speak.Dispose();"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", command], check=True, capture_output=True, text=True)
    return wav_path


def synthesize_voiceover(text: str, output_path: Path, language: str = "en") -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    for name, renderer, expected_path in (
        ("edge-tts", lambda: asyncio.run(_edge_tts(text, output_path, language)), output_path),
        ("gTTS", lambda: _gtts(text, output_path, language), output_path),
        ("Windows SAPI", lambda: _windows_sapi(text, output_path), output_path.with_suffix(".wav")),
    ):
        try:
            result = renderer()
            candidate = result if isinstance(result, Path) else expected_path
            if candidate.exists() and candidate.stat().st_size > 1000:
                logging.info("Voiceover generated with %s.", name)
                return candidate
            raise RuntimeError("TTS output was empty")
        except Exception as exc:
            logging.warning("%s failed: %s", name, exc)
            for path in (output_path, output_path.with_suffix(".wav")):
                if path.exists():
                    path.unlink()
    raise RuntimeError("All TTS engines failed")
