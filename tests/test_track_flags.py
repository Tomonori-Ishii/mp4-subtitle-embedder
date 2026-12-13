import json
import shutil
import subprocess

import pytest

from mp4_subtitle_embedder.media import MediaError
from mp4_subtitle_embedder.track_flags import set_subtitle_track_disabled

pytestmark = pytest.mark.skipif(
    shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
    reason="ffmpeg and ffprobe are required",
)


def _default_flags(path, kind):
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            kind,
            "-show_entries",
            "stream=codec_type:stream_disposition=default",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return [s["disposition"]["default"] for s in json.loads(result.stdout)["streams"]]


def test_subtitle_track_is_off_by_default_and_video_is_untouched(tmp_path):
    srt = tmp_path / "t.srt"
    srt.write_text("1\n00:00:00,000 --> 00:00:01,000\nhello\n\n", encoding="utf-8")
    out = tmp_path / "out.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "testsrc=d=1:s=64x64",
            "-i",
            str(srt),
            "-map",
            "0",
            "-map",
            "1:0",
            "-c:v",
            "libx264",
            "-c:s",
            "mov_text",
            str(out),
        ],
        check=True,
    )
    assert _default_flags(out, "s") == [1]

    set_subtitle_track_disabled(out)

    assert _default_flags(out, "s") == [0]
    assert _default_flags(out, "v") == [1]
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(out), "-f", "null", "-"], check=True)


def test_raises_when_there_is_no_subtitle_track(tmp_path):
    video_only = tmp_path / "video.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "testsrc=d=1:s=64x64",
            "-c:v",
            "libx264",
            str(video_only),
        ],
        check=True,
    )

    with pytest.raises(MediaError, match="字幕"):
        set_subtitle_track_disabled(video_only)


def test_last_two_subtitle_tracks_can_both_be_turned_off(tmp_path):
    srt = tmp_path / "t.srt"
    srt.write_text("1\n00:00:00,000 --> 00:00:01,000\nhello\n\n", encoding="utf-8")
    first = tmp_path / "first.mp4"
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "lavfi", "-i", "testsrc=d=1:s=64x64",
            "-i", str(srt), "-i", str(srt),
            "-map", "0", "-map", "1:0", "-map", "2:0",
            "-c:v", "libx264", "-c:s", "mov_text",
            str(first),
        ],
        check=True,
    )
    assert _default_flags(first, "s") == [1, 0]

    set_subtitle_track_disabled(first, count=2)

    assert _default_flags(first, "s") == [0, 0]
    assert _default_flags(first, "v") == [1]
