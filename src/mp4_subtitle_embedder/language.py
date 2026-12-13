"""Map Whisper language codes to the ISO 639-2 codes used for MP4 language tags."""

from __future__ import annotations

UNDETERMINED = "und"

# Languages Whisper is commonly used with. Anything else falls back to "und".
_ISO_639_2 = {
    "ja": "jpn",
    "en": "eng",
    "zh": "zho",
    "ko": "kor",
    "fr": "fra",
    "de": "deu",
    "es": "spa",
    "it": "ita",
    "pt": "por",
    "ru": "rus",
}


def to_iso639_2(code: str | None) -> str:
    if code is None:
        return UNDETERMINED
    return _ISO_639_2.get(code.strip().lower(), UNDETERMINED)
