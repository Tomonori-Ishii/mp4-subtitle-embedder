"""Command-line entry point: ``mp4-sub``."""

from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    return argparse.ArgumentParser(
        prog="mp4-sub",
        description="mp4 の音声をローカルで文字起こしし、字幕トラックを追加した新しい mp4 を作ります。",
    )


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return the process exit code."""
    parser = build_parser()
    try:
        parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 1
    return 0
