"""Free Text-to-Speech generator using edge-tts (neural voices for 12+ languages) + gTTS fallback + offline tone."""
import asyncio
import math
import struct
import subprocess
import wave
from pathlib import Path
from typing import Tuple

from ..config import LANGUAGES, TTS_PROVIDER


def _get_audio_duration(audio_path: Path, fallback: float = 5.0) -> float:
    try:
        res = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(audio_path),
            ],
            capture_output=True,
            text=True,
            timeout=10,
        )
        val = float(res.stdout.strip())
        if val > 0.2:
            return val
    except Exception:
        pass
    return fallback


def _try_edge_tts(text: str, voice: str, output_mp3: Path) -> bool:
    try:
        import edge_tts  # type: ignore

        async def _run():
            communicate = edge_tts.Communicate(text=text, voice=voice, rate="-4%")
            await communicate.save(str(output_mp3))

        asyncio.run(_run())
        return output_mp3.exists() and output_mp3.stat().st_size > 800
    except Exception:
        return False


def _try_gtts(text: str, lang_code: str, output_mp3: Path) -> bool:
    try:
        from gtts import gTTS  # type: ignore

        tts = gTTS(text=text, lang=lang_code, slow=False)
        tts.save(str(output_mp3))
        return output_mp3.exists() and output_mp3.stat().st_size > 800
    except Exception:
        return False


def _generate_offline_chime_wav(duration: float, output_wav: Path) -> None:
    """Create a gentle soft silence track with a tiny storybook chime at scene start."""
    sample_rate = 24000
    n_samples = max(sample_rate, int(sample_rate * duration))
    with wave.open(str(output_wav), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        chime_len = int(sample_rate * 0.45)
        for i in range(n_samples):
            if i < chime_len:
                t = i / sample_rate
                env = math.exp(-t * 7.5)
                val = 0.08 * env * (math.sin(2 * math.pi * 523.25 * t) + 0.5 * math.sin(2 * math.pi * 659.25 * t))
            else:
                val = 0.0
            sample = max(-32767, min(32767, int(val * 32767)))
            frames.extend(struct.pack("<h", sample))
        wf.writeframes(bytes(frames))


def generate_narration_audio(
    text: str,
    language: str,
    target_duration: float,
    output_base: Path,
) -> Tuple[Path, float, str]:
    """Generate narration audio file. Returns (audio_path, actual_duration_sec, provider_name)."""
    lang_meta = LANGUAGES.get(language, LANGUAGES["en"])
    clean_text = (text or "").strip() or "Once upon a time."
    provider = TTS_PROVIDER
    mp3_path = output_base.with_suffix(".mp3")
    wav_path = output_base.with_suffix(".wav")

    if provider in ("auto", "edge"):
        if _try_edge_tts(clean_text, lang_meta["edge_voice"], mp3_path):
            dur = max(target_duration * 0.75, _get_audio_duration(mp3_path, target_duration))
            return mp3_path, dur, f"edge-tts ({lang_meta['edge_voice']})"

    if provider in ("auto", "gtts"):
        if _try_gtts(clean_text, lang_meta["gtts_code"], mp3_path):
            dur = max(target_duration * 0.75, _get_audio_duration(mp3_path, target_duration))
            return mp3_path, dur, f"gTTS ({lang_meta['gtts_code']})"

    _generate_offline_chime_wav(target_duration, wav_path)
    return wav_path, target_duration, "offline-chime"
