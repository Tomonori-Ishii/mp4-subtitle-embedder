"""Checks on the external tools and the input file, using ffmpeg / ffprobe."""

from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

REQUIRED_TOOLS = ("ffmpeg", "ffprobe")


class MediaError(Exception):
    """The input cannot be processed. The message is shown to the user as-is."""


@dataclass(frozen=True)
class AudioStream:
    index: int
    language: str | None
    is_default: bool


def require_input_file(path: Path) -> None:
    if not path.is_file():
        raise MediaError(f"入力ファイルが見つかりません: {path}")


def require_tools() -> None:
    missing = [name for name in REQUIRED_TOOLS if shutil.which(name) is None]
    if missing:
        raise MediaError(
            f"{' と '.join(missing)} が見つかりません。"
            "ffmpeg をインストールし、PATH に追加してください。"
        )


def probe_audio_streams(path: Path) -> list[AudioStream]:
    """Return the audio streams of the file, in file order."""
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=index:stream_tags=language:stream_disposition=default",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise MediaError(f"入力ファイルを解析できません: {path}")
    streams = json.loads(result.stdout).get("streams", [])
    return [
        AudioStream(
            index=int(stream["index"]),
            language=stream.get("tags", {}).get("language"),
            is_default=bool(stream.get("disposition", {}).get("default", 0)),
        )
        for stream in streams
    ]


def require_audio(path: Path) -> list[AudioStream]:
    streams = probe_audio_streams(path)
    if not streams:
        raise MediaError(f"入力に音声ストリームがありません: {path}")
    return streams


def select_audio_stream(streams: list[AudioStream]) -> AudioStream:
    """The stream flagged as default, otherwise the first one. Streams must not be empty."""
    for stream in streams:
        if stream.is_default:
            return stream
    return streams[0]
