"""SRT subtitle formatting (pure functions)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Segment:
    start: float
    end: float
    text: str


def format_timestamp(seconds: float) -> str:
    """Format seconds as ``HH:MM:SS,mmm``."""
    total_ms = round(seconds * 1000)
    hours, rest = divmod(total_ms, 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    secs, millis = divmod(rest, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def format_srt(segments: Sequence[Segment]) -> str:
    """Render segments as SRT text. Segments with blank text are skipped."""
    cues: list[str] = []
    for segment in segments:
        text = segment.text.strip()
        if not text:
            continue
        number = len(cues) + 1
        cues.append(
            f"{number}\n"
            f"{format_timestamp(segment.start)} --> {format_timestamp(segment.end)}\n"
            f"{text}\n"
        )
    return "\n".join(cues) + ("\n" if cues else "")
