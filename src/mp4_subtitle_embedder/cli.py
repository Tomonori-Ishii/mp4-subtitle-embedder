"""Command-line entry point: ``mp4-sub``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from mp4_subtitle_embedder.media import (
    MediaError,
    require_audio,
    require_input_file,
    require_tools,
)
from mp4_subtitle_embedder.output_path import (
    OutputPathError,
    check_output_path,
    default_output_path,
)
from mp4_subtitle_embedder.pipeline import embed_subtitles
from mp4_subtitle_embedder.translate import DEFAULT_MODEL_DIR, require_translation_model

NLLB_MODEL_DIR = DEFAULT_MODEL_DIR


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mp4-sub",
        description="mp4 の音声をローカルで文字起こしし、字幕トラックを追加した新しい mp4 を作ります。",
    )
    parser.add_argument("input", type=Path, help="入力の mp4 ファイル")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="出力先。省略時は入力と同じフォルダに <元の名前>.subtitled.mp4 を作ります",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="既存の出力ファイルを上書きします",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="文字起こしの言語コード（例: ja, en）。省略時は自動判定します",
    )
    parser.add_argument(
        "--translate-ja",
        action="store_true",
        help="英語の字幕を日本語に翻訳し、日本語の字幕トラックも追加します（翻訳モデルの変換が必要）",
    )
    return parser


LICENCE_NOTICE = (
    "注意: 本ツールは、CC-BY-NC 4.0（表示・非営利）ライセンスの OSS"
    "（翻訳モデル NLLB-200）を利用します。非商用での利用に限ります。"
)


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return the process exit code."""
    print(LICENCE_NOTICE, file=sys.stderr)
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 1

    output_path: Path = args.output or default_output_path(args.input)
    try:
        require_input_file(args.input)
        check_output_path(args.input, output_path, force=args.force)
        require_tools()
        streams = require_audio(args.input)
        if args.translate_ja:
            require_translation_model(NLLB_MODEL_DIR)
    except (OutputPathError, MediaError) as exc:
        print(f"エラー: {exc}", file=sys.stderr)
        return 1

    try:
        embed_subtitles(
            args.input,
            output_path,
            streams=streams,
            language=args.language,
            translate_ja=args.translate_ja,
            model_dir=NLLB_MODEL_DIR,
        )
    except MediaError as exc:
        print(f"エラー: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("中断しました。出力は作られていません。", file=sys.stderr)
        return 1
    return 0
