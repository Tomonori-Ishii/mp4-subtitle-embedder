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


SOURCE_LANG = "eng_Latn"
TARGET_LANG = "jpn_Jpan"
EOS = "</s>"
# Lines per translate_batch call. Translating a whole 70-minute video in one call
# used about 11 GB of memory and got the process killed by the OOM killer.
TRANSLATE_BATCH_SIZE = 32


class Translator:
    """English → Japanese with the converted NLLB-200 model, on the CPU."""

    def __init__(self, model_dir: Path) -> None:
        import ctranslate2
        import sentencepiece

        require_translation_model(model_dir)
        self._model = ctranslate2.Translator(str(model_dir), device="cpu", compute_type="int8")
        self._sp = sentencepiece.SentencePieceProcessor(
            model_file=str(model_dir / SENTENCEPIECE_FILE)
        )

    def translate(self, texts: list[str]) -> list[str]:
        """Translate in chunks, so memory stays bounded for long videos."""
        translated: list[str] = []
        for start in range(0, len(texts), TRANSLATE_BATCH_SIZE):
            translated.extend(self._translate_chunk(texts[start : start + TRANSLATE_BATCH_SIZE]))
        return translated

    def _translate_chunk(self, texts: list[str]) -> list[str]:
        if not texts:
            return []
        sources = [[SOURCE_LANG, *self._sp.encode(t, out_type=str), EOS] for t in texts]
        results = self._model.translate_batch(
            sources,
            target_prefix=[[TARGET_LANG]] * len(texts),
            beam_size=4,
            max_decoding_length=256,
        )
        translated: list[str] = []
        for result in results:
            pieces = list(result.hypotheses[0])
            if pieces and pieces[0] == TARGET_LANG:
                pieces = pieces[1:]
            pieces = [p for p in pieces if p != EOS]
            translated.append(self._sp.decode(pieces).strip())
        return translated
