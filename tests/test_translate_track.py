"""End-to-end check of --translate-ja on data/sample.mp4. Uses the real models.

Run with: uv run pytest -m integration
"""

import json
import subprocess
from pathlib import Path

import pytest

from mp4_subtitle_embedder.cli import main
from mp4_subtitle_embedder.translate import DEFAULT_MODEL_DIR, SENTENCEPIECE_FILE
SAMPLE = Path(__file__).resolve().parents[1] / "data" / "sample.mp4"

model_present = (DEFAULT_MODEL_DIR / "model.bin").is_file() and (
    DEFAULT_MODEL_DIR / SENTENCEPIECE_FILE
).is_file()


@pytest.mark.integration
@pytest.mark.skipif(not SAMPLE.exists(), reason=f"{SAMPLE} is missing.")
@pytest.mark.skipif(not model_present, reason="converted NLLB model not found")
def test_translate_ja_adds_english_then_japanese_tracks_both_off(tmp_path):
    out = tmp_path / "sample.subtitled.mp4"

    code = main([str(SAMPLE), "-o", str(out), "--translate-ja", "--language", "en"])

    assert code == 0
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "s",
            "-show_entries", "stream=index:stream_tags=language:stream_disposition=default",
            "-of", "json", str(out),
        ],
        capture_output=True, text=True, check=True,
    )
    subtitles = json.loads(result.stdout)["streams"]
    assert [s["tags"]["language"] for s in subtitles] == ["eng", "jpn"]
    assert [s["disposition"]["default"] for s in subtitles] == [0, 0]
