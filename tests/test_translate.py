"""Translation with the converted NLLB model. Run with: uv run pytest -m integration"""

import re

import pytest

from mp4_subtitle_embedder.translate import DEFAULT_MODEL_DIR, SENTENCEPIECE_FILE, Translator

JAPANESE = re.compile(r"[぀-ヿ一-鿿]")

model_present = (DEFAULT_MODEL_DIR / "model.bin").is_file() and (
    DEFAULT_MODEL_DIR / SENTENCEPIECE_FILE
).is_file()


@pytest.mark.integration
@pytest.mark.skipif(
    not model_present,
    reason="converted NLLB model not found; run scripts/convert_nllb.py first",
)
def test_english_lines_become_japanese_lines():
    source = [
        "Hello, how are you?",
        "Throughout this hands-on course, we'll design a portfolio website from scratch.",
    ]

    result = Translator(DEFAULT_MODEL_DIR).translate(source)

    assert len(result) == len(source)
    for english, japanese in zip(source, result):
        assert japanese
        assert JAPANESE.search(japanese)
        assert japanese != english


def test_empty_input_returns_empty_without_loading_the_model():
    translator = Translator.__new__(Translator)
    translator._model = None
    translator._sp = None

    assert translator.translate([]) == []


def test_long_input_is_translated_in_bounded_chunks_in_order():
    from mp4_subtitle_embedder.translate import TRANSLATE_BATCH_SIZE

    translator = Translator.__new__(Translator)
    seen_sizes: list[int] = []

    def fake_chunk(chunk: list[str]) -> list[str]:
        seen_sizes.append(len(chunk))
        return [text.upper() for text in chunk]

    translator._translate_chunk = fake_chunk  # type: ignore[method-assign]
    source = [f"line {i}" for i in range(TRANSLATE_BATCH_SIZE * 3 + 5)]

    result = translator.translate(source)

    assert result == [text.upper() for text in source]
    assert max(seen_sizes) <= TRANSLATE_BATCH_SIZE
    assert sum(seen_sizes) == len(source)
