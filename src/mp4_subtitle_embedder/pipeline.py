"""End-to-end: transcribe the input's audio and write the mp4 with a subtitle track."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

from mp4_subtitle_embedder.language import to_iso639_2
from mp4_subtitle_embedder.media import AudioStream, select_audio_stream
from mp4_subtitle_embedder.mux import (
    add_subtitle_track,
    count_subtitle_streams,
    extract_audio,
)
from mp4_subtitle_embedder.progress import format_progress
from mp4_subtitle_embedder.srt import format_srt
from mp4_subtitle_embedder.track_flags import set_subtitle_track_disabled
from mp4_subtitle_embedder.transcribe import transcribe


def embed_subtitles(
    input_path: Path,
    output_path: Path,
    *,
    streams: list[AudioStream],
    language: str | None = None,
) -> None:
    """Write output_path with a subtitle track. On failure no output is left behind.

    streams is the input's audio stream list, already probed by the caller.
    """
    with tempfile.TemporaryDirectory() as work_dir:
        wav_path = Path(work_dir) / "audio.wav"
        chosen = select_audio_stream(streams)
        if len(streams) > 1:
            print(
                f"情報: 音声ストリームが {len(streams)} 本あります。"
                f"既定の音声（ストリーム #{chosen.index}）を文字起こしします。",
                file=sys.stderr,
            )
        extract_audio(input_path, chosen.index, wav_path)
        transcription = transcribe(
            wav_path,
            language=language,
            on_segment=lambda segment: print(format_progress(segment), file=sys.stderr),
        )

    srt_path = output_path.with_name(f".{output_path.name}.tmp.srt")
    tmp_output = output_path.with_name(f".{output_path.name}.tmp.mp4")
    try:
        srt_path.write_text(format_srt(transcription.segments), encoding="utf-8")
        add_subtitle_track(
            input_path,
            srt_path,
            tmp_output,
            subtitle_index=count_subtitle_streams(input_path),
            language=to_iso639_2(transcription.language),
        )
        set_subtitle_track_disabled(tmp_output)
        os.replace(tmp_output, output_path)
    finally:
        srt_path.unlink(missing_ok=True)
        tmp_output.unlink(missing_ok=True)
