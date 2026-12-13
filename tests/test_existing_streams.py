"""Existing streams are kept; unsupported subtitles stop the run. Uses the real Whisper model."""

import json
import shutil
import subprocess

import pytest

from mp4_subtitle_embedder.cli import main

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
        reason="ffmpeg and ffprobe are required",
    ),
]

SRT_TEXT = "1\n00:00:00,000 --> 00:00:01,000\nhello\n\n"


def _ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def _streams(path, kind):
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            kind,
            "-show_entries",
            "stream=codec_name:stream_disposition=default",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(result.stdout)["streams"]


def test_existing_subtitle_track_is_kept_and_new_one_is_added_off(tmp_path, capsys):
    srt = tmp_path / "in.srt"
    srt.write_text(SRT_TEXT, encoding="utf-8")
    src = tmp_path / "with-sub.mp4"
    _ffmpeg(
        "-f", "lavfi", "-i", "sine=d=2",
        "-i", str(srt),
        "-f", "lavfi", "-i", "testsrc=d=2:s=64x64",
        "-map", "2", "-map", "0", "-map", "1:0",
        "-c:v", "libx264", "-c:a", "aac", "-c:s", "mov_text",
        str(src),
    )
    out = tmp_path / "out.mp4"

    code = main([str(src), "-o", str(out), "--language", "en"])

    assert code == 0, capsys.readouterr().err
    subtitles = _streams(out, "s")
    assert len(subtitles) == 2
    assert subtitles[0]["disposition"]["default"] == 1
    assert subtitles[1]["disposition"]["default"] == 0
    assert len(_streams(out, "v")) == 1
    assert len(_streams(out, "a")) == 1


def test_subtitle_mp4_cannot_hold_stops_with_error_and_no_output(tmp_path, capsys):
    srt = tmp_path / "in.srt"
    srt.write_text(SRT_TEXT, encoding="utf-8")
    src = tmp_path / "bad.mkv"
    _ffmpeg(
        "-f", "lavfi", "-i", "sine=d=2",
        "-i", str(srt),
        "-f", "lavfi", "-i", "testsrc=d=2:s=64x64",
        "-map", "2", "-map", "0", "-map", "1:0",
        "-c:v", "libx264", "-c:a", "aac", "-c:s", "subrip",
        str(src),
    )
    out = tmp_path / "out.mp4"

    code = main([str(src), "-o", str(out), "--language", "en"])

    assert code == 1
    assert "字幕の追加に失敗" in capsys.readouterr().err
    assert not out.exists()
    assert list(tmp_path.glob(".*.tmp.*")) == []
