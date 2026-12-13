"""End-to-end check on data/sample.mp4 with the real Whisper model.

Run with: uv run pytest -m integration
"""

import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from mp4_subtitle_embedder.cli import main

SAMPLE = Path(__file__).resolve().parents[1] / "data" / "sample.mp4"


def _count_streams(path: Path, kind: str) -> int:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            kind,
            "-show_entries",
            "stream=index",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return len(json.loads(result.stdout)["streams"])


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.mark.integration
@pytest.mark.skipif(
    not SAMPLE.exists(),
    reason=f"{SAMPLE} is missing. Place a sample mp4 there to run this test.",
)
def test_sample_gets_one_more_subtitle_track_and_keeps_the_rest(tmp_path):
    before_hash = _sha256(SAMPLE)
    out = tmp_path / "sample.subtitled.mp4"

    code = main([str(SAMPLE), "-o", str(out)])

    assert code == 0
    assert _count_streams(out, "s") == _count_streams(SAMPLE, "s") + 1
    assert _count_streams(out, "v") == _count_streams(SAMPLE, "v")
    assert _count_streams(out, "a") == _count_streams(SAMPLE, "a")
    assert _sha256(SAMPLE) == before_hash
