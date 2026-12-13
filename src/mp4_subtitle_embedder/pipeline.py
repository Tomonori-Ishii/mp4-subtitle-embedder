"""End-to-end: transcribe the input's audio and write the mp4 with subtitle tracks."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

from mp4_subtitle_embedder.language import to_iso639_2
from mp4_subtitle_embedder.media import AudioStream, select_audio_stream
from mp4_subtitle_embedder.mux import add_subtitle_tracks, count_subtitle_streams, extract_audio
from mp4_subtitle_embedder.progress import format_progress
from mp4_subtitle_embedder.sentence_groups import to_japanese_segments
from mp4_subtitle_embedder.srt import format_srt
from mp4_subtitle_embedder.track_flags import set_subtitle_track_disabled
from mp4_subtitle_embedder.transcribe import transcribe
from mp4_subtitle_embedder.translate import DEFAULT_MODEL_DIR, Translator

JAPANESE_LANGUAGE = "jpn"


def embed_subtitles(
    input_path: Path,
    output_path: Path,
    *,
    streams: list[AudioStream],
    language: str | None = None,
    translate_ja: bool = False,
    model_dir: Path = DEFAULT_MODEL_DIR,
) -> None:
    """Write output_path with the subtitle tracks. On failure no output is left behind.

    streams is the input's audio stream list, already probed by the caller.
    The English track is always added. With translate_ja, a Japanese track is
    added after it. All new tracks are off by default.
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

    english_srt = output_path.with_name(f".{output_path.name}.tmp.srt")
    japanese_srt = output_path.with_name(f".{output_path.name}.ja.tmp.srt")
    tmp_output = output_path.with_name(f".{output_path.name}.tmp.mp4")
    try:
        english_srt.write_text(format_srt(transcription.segments), encoding="utf-8")
        tracks = [(english_srt, to_iso639_2(transcription.language))]

        if translate_ja:
            translator = Translator(model_dir)
            japanese_cues = to_japanese_segments(transcription.segments, translator.translate)
            japanese_srt.write_text(format_srt(japanese_cues), encoding="utf-8")
            tracks.append((japanese_srt, JAPANESE_LANGUAGE))

        add_subtitle_tracks(
            input_path,
            tracks,
            tmp_output,
            first_index=count_subtitle_streams(input_path),
        )
        set_subtitle_track_disabled(tmp_output, count=len(tracks))
        os.replace(tmp_output, output_path)
    finally:
        english_srt.unlink(missing_ok=True)
        japanese_srt.unlink(missing_ok=True)
        tmp_output.unlink(missing_ok=True)
