"""Progress lines shown on stderr while transcribing."""

from __future__ import annotations

from mp4_subtitle_embedder.srt import Segment, format_timestamp


def format_progress(segment: Segment) -> str:
    """One line per transcribed segment, showing the time reached so far."""
    return f"処理済み: {format_timestamp(segment.end)}"
