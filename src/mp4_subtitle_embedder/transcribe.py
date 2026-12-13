"""Local speech-to-text with faster-whisper."""

from __future__ import annotations

import wave
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

import numpy as np
from faster_whisper import WhisperModel

from mp4_subtitle_embedder.srt import Segment

MODEL_SIZE = "small"


class Transcription(NamedTuple):
    segments: list[Segment]
    language: str


def read_wav_as_float32(wav_path: Path) -> np.ndarray:
    """Read a 16-bit mono WAV into the float32 samples faster-whisper accepts."""
    with wave.open(str(wav_path), "rb") as wav:
        frames = wav.readframes(wav.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


def transcribe(
    audio_path: Path,
    *,
    language: str | None = None,
    on_segment: Callable[[Segment], None] | None = None,
) -> Transcription:
    """Transcribe a local audio file on the CPU. The audio never leaves this machine.

    language=None detects the language automatically. on_segment is called as
    each segment is produced.
    """
    model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
    raw_segments, info = model.transcribe(read_wav_as_float32(audio_path), language=language)
    segments: list[Segment] = []
    for raw in raw_segments:
        segment = Segment(start=raw.start, end=raw.end, text=raw.text)
        segments.append(segment)
        if on_segment is not None:
            on_segment(segment)
    return Transcription(segments=segments, language=info.language)
