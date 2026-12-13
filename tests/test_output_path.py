from pathlib import Path

import pytest

from mp4_subtitle_embedder.output_path import (
    OutputPathError,
    check_output_path,
    default_output_path,
)


def test_default_output_sits_next_to_input_with_subtitled_suffix():
    assert default_output_path(Path("/videos/clip.mp4")) == Path(
        "/videos/clip.subtitled.mp4"
    )


def test_default_output_keeps_dots_in_stem():
    assert default_output_path(Path("/videos/part.1.mp4")) == Path(
        "/videos/part.1.subtitled.mp4"
    )


def test_new_output_path_is_allowed(tmp_path):
    src = tmp_path / "a.mp4"
    src.touch()

    check_output_path(src, tmp_path / "b.mp4", force=False)


def test_refuses_output_same_as_input_even_with_force(tmp_path):
    src = tmp_path / "a.mp4"
    src.touch()

    with pytest.raises(OutputPathError, match="入力"):
        check_output_path(src, src, force=True)


def test_refuses_existing_output_without_force(tmp_path):
    src = tmp_path / "a.mp4"
    src.touch()
    out = tmp_path / "out.mp4"
    out.touch()

    with pytest.raises(OutputPathError, match="--force"):
        check_output_path(src, out, force=False)


def test_allows_existing_output_with_force(tmp_path):
    src = tmp_path / "a.mp4"
    src.touch()
    out = tmp_path / "out.mp4"
    out.touch()

    check_output_path(src, out, force=True)
