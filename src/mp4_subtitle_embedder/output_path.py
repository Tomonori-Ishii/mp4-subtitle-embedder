"""Rules for where the output mp4 is written."""

from __future__ import annotations

from pathlib import Path

OUTPUT_SUFFIX = ".subtitled.mp4"


class OutputPathError(Exception):
    """The output path cannot be used. The message is shown to the user as-is."""


def default_output_path(input_path: Path) -> Path:
    """Return ``<stem>.subtitled.mp4`` in the same folder as the input."""
    return input_path.with_name(input_path.stem + OUTPUT_SUFFIX)


def check_output_path(input_path: Path, output_path: Path, *, force: bool) -> None:
    """Raise OutputPathError if the output must not be written."""
    if output_path.resolve() == input_path.resolve():
        raise OutputPathError(
            "出力先が入力ファイルと同じです。元の mp4 は変更できません。"
        )
    if output_path.exists() and not force:
        raise OutputPathError(
            f"出力先に同名のファイルがあります: {output_path}"
            "（上書きするには --force を指定してください）"
        )
