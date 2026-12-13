"""One-time setup: convert the NLLB-200 translation model for mp4-sub.

Run once after cloning:

    uv run --group convert python scripts/convert_nllb.py

The converted model is written to the cache folder that mp4-sub reads from.
Licence: NLLB-200 is released under CC-BY-NC 4.0 (non-commercial use only).
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

HF_MODEL = "facebook/nllb-200-distilled-600M"
SENTENCEPIECE_FILE = "sentencepiece.bpe.model"
DEFAULT_OUTPUT = Path.home() / ".cache" / "mp4-subtitle-embedder" / "nllb-200-distilled-600m-ct2"


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert NLLB-200 to CTranslate2 int8 format.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="output folder")
    parser.add_argument("--force", action="store_true", help="overwrite an existing folder")
    args = parser.parse_args()

    output: Path = args.output
    if output.exists() and not args.force:
        print(f"既に存在します: {output}（上書きするには --force を指定）", file=sys.stderr)
        return 1

    # Imported here so that `mp4-sub` itself does not need these packages.
    import ctranslate2
    from huggingface_hub import hf_hub_download

    print(f"変換中: {HF_MODEL} -> {output}（数分かかります）", file=sys.stderr)
    converter = ctranslate2.converters.TransformersConverter(HF_MODEL)
    converter.convert(str(output), quantization="int8", force=args.force)

    tokenizer_file = hf_hub_download(HF_MODEL, SENTENCEPIECE_FILE)
    shutil.copy(tokenizer_file, output / SENTENCEPIECE_FILE)

    print(f"完了: {output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
