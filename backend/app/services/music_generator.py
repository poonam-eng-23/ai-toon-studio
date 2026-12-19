"""Procedural royalty-free background music generator (pure Python, zero downloads or copyright issues)."""
import math
import struct
import wave
from pathlib import Path

# Note frequencies (Hz) for warm major / pentatonic kids-story scales
MOOD_SCALES = {
    "playful": [261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 587.33, 659.25],
    "fairytale": [293.66, 329.63, 369.99, 440.00, 493.88, 587.33, 659.25, 739.99],
    "village_flute": [261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 440.00, 392.00],
    "calm_lullaby": [220.00, 261.63, 329.63, 392.00, 440.00, 329.63, 261.63, 196.00],
    "adventure": [293.66, 349.23, 392.00, 440.00, 523.25, 587.33, 523.25, 440.00],
}

MOOD_TEMPO = {
    "playful": 0.42,
    "fairytale": 0.55,
    "village_flute": 0.60,
    "calm_lullaby": 0.78,
    "adventure": 0.36,
}


def generate_background_music(mood: str, duration_seconds: float, output_wav: Path) -> Path:
    """Synthesize a gentle, looping, royalty-free cartoon background music WAV."""
    sample_rate = 24000
    scale = MOOD_SCALES.get(mood, MOOD_SCALES["playful"])
    beat_sec = MOOD_TEMPO.get(mood, 0.45)
    total_samples = max(sample_rate, int((duration_seconds + 1.0) * sample_rate))

    pattern = [0, 2, 4, 3, 5, 4, 2, 1, 0, 3, 4, 6, 5, 3, 2, 0]

    frames = bytearray()
    for i in range(total_samples):
        t = i / sample_rate
        step_idx = int(t / beat_sec)
        local_t = t - step_idx * beat_sec
        note_freq = scale[pattern[step_idx % len(pattern)] % len(scale)]
        bass_freq = scale[(pattern[(step_idx // 4) % len(pattern)] % 4)] * 0.5

        # Soft plucked marimba / music-box envelope
        mel_env = math.exp(-local_t * (5.2 if mood != "calm_lullaby" else 3.2)) * min(1.0, local_t / 0.015)
        pad_env = 0.35 + 0.15 * math.sin(2 * math.pi * 0.25 * t)

        melody = mel_env * (
            0.70 * math.sin(2 * math.pi * note_freq * t)
            + 0.22 * math.sin(2 * math.pi * note_freq * 2.0 * t)
            + 0.08 * math.sin(2 * math.pi * note_freq * 3.0 * t)
        )
        pad = pad_env * 0.35 * math.sin(2 * math.pi * bass_freq * t)

        # Gentle fade-in and fade-out
        fade = 1.0
        if t < 0.8:
            fade = t / 0.8
        elif t > duration_seconds - 1.2:
            fade = max(0.0, (duration_seconds - t) / 1.2)

        val = fade * 0.16 * (melody + pad)
        sample = max(-32767, min(32767, int(val * 32767)))
        frames.extend(struct.pack("<h", sample))

    with wave.open(str(output_wav), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(frames))

    return output_wav
