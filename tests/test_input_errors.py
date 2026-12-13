import shutil
import subprocess

import pytest

from mp4_subtitle_embedder.cli import main


def test_missing_input_returns_one_and_writes_nothing(tmp_path, capsys):
    src = tmp_path / "missing.mp4"
    out = tmp_path / "out.mp4"

    code = main([str(src), "-o", str(out)])

    assert code == 1
    assert "入力ファイルが見つかりません" in capsys.readouterr().err
    assert not out.exists()


def test_missing_ffmpeg_returns_one_and_writes_nothing(tmp_path, monkeypatch, capsys):
    src = tmp_path / "a.mp4"
    src.write_bytes(b"not really a video")
    out = tmp_path / "out.mp4"
    empty_path = tmp_path / "empty-bin"
    empty_path.mkdir()
    monkeypatch.setenv("PATH", str(empty_path))

    code = main([str(src), "-o", str(out)])

    assert code == 1
    assert "ffmpeg" in capsys.readouterr().err
    assert not out.exists()


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg is required")
def test_input_without_audio_returns_one_and_writes_nothing(tmp_path, capsys):
    src = tmp_path / "silent.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=c=black:s=64x64:d=1",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(src),
        ],
        check=True,
    )
    out = tmp_path / "out.mp4"

    code = main([str(src), "-o", str(out)])

    assert code == 1
    assert "音声" in capsys.readouterr().err
    assert not out.exists()


def test_unparseable_input_returns_one_with_message_and_writes_nothing(tmp_path, capsys):
    src = tmp_path / "garbage.mp4"
    src.write_text("this is not a video\n", encoding="utf-8")
    out = tmp_path / "out.mp4"

    code = main([str(src), "-o", str(out)])

    assert code == 1
    assert "解析できません" in capsys.readouterr().err
    assert not out.exists()
