from mp4_subtitle_embedder.cli import main


def test_help_returns_zero_and_prints_usage(capsys):
    code = main(["--help"])

    assert code == 0
    assert "mp4-sub" in capsys.readouterr().out


def test_same_input_and_output_returns_one_and_writes_nothing(tmp_path, capsys):
    src = tmp_path / "a.mp4"
    src.write_bytes(b"original")

    code = main([str(src), "-o", str(src)])

    assert code == 1
    assert "入力ファイルと同じ" in capsys.readouterr().err
    assert src.read_bytes() == b"original"


def test_existing_output_without_force_returns_one_and_keeps_file(tmp_path, capsys):
    src = tmp_path / "a.mp4"
    src.touch()
    out = tmp_path / "out.mp4"
    out.write_bytes(b"keep me")

    code = main([str(src), "-o", str(out)])

    assert code == 1
    assert "--force" in capsys.readouterr().err
    assert out.read_bytes() == b"keep me"
