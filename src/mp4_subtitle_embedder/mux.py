"""ffmpeg / ffprobe steps: extract audio, count subtitles, add the subtitle track."""

from __future__ import annotations

import subprocess
from pathlib import Path

from mp4_subtitle_embedder.media import MediaError


def run_tool(args: list[str], what: str) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode != 0:
        detail = result.stderr.strip()[-500:]
        raise MediaError(f"{what}に失敗しました: {detail}")
    return result


def extract_audio(input_path: Path, stream_index: int, wav_path: Path) -> None:
    """Write one audio stream as 16 kHz mono WAV, the input format Whisper expects."""
    run_tool(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(input_path),
            "-map",
            f"0:{stream_index}",
            "-ac",
            "1",
            "-ar",
            "16000",
            str(wav_path),
        ],
        "音声の取り出し",
    )


def count_subtitle_streams(input_path: Path) -> int:
    result = run_tool(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "s",
            "-show_entries",
            "stream=index",
            "-of",
            "csv=p=0",
            str(input_path),
        ],
        "字幕ストリームの確認",
    )
    return len([line for line in result.stdout.splitlines() if line.strip()])


def add_subtitle_tracks(
    input_path: Path,
    tracks: list[tuple[Path, str]],
    output_path: Path,
    *,
    first_index: int,
) -> None:
    """Copy every stream of the input and append each (SRT, language) as a mov_text track.

    first_index is the subtitle index of the first new track (the number of
    subtitle tracks already in the input). New tracks are off by default.
    """
    args = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(input_path),
    ]
    for srt_path, _ in tracks:
        args += ["-i", str(srt_path)]
    args += ["-map", "0"]
    for n in range(len(tracks)):
        args += ["-map", f"{n + 1}:0"]
    args += ["-c", "copy"]
    for n, (_, language) in enumerate(tracks):
        index = first_index + n
        args += [
            f"-c:s:{index}",
            "mov_text",
            f"-metadata:s:s:{index}",
            f"language={language}",
            f"-disposition:s:{index}",
            "0",
        ]
    args += ["-f", "mp4", str(output_path)]
    run_tool(args, "字幕の追加")
