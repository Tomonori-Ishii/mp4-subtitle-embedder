"""English-to-Japanese translation with the converted NLLB-200 model."""

from __future__ import annotations

from pathlib import Path

from mp4_subtitle_embedder.media import MediaError

# Must match the output folder of scripts/convert_nllb.py.
DEFAULT_MODEL_DIR = Path.home() / ".cache" / "mp4-subtitle-embedder" / "nllb-200-distilled-600m-ct2"
SENTENCEPIECE_FILE = "sentencepiece.bpe.model"


def require_translation_model(model_dir: Path) -> None:
    """Raise MediaError if the converted model is not there yet."""
    if not (model_dir / "model.bin").is_file() or not (model_dir / SENTENCEPIECE_FILE).is_file():
        raise MediaError(
            "翻訳モデルが見つかりません。先に次を実行してください: "
            "uv run --group convert python scripts/convert_nllb.py"
        )
