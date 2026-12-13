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


def test_ctrl_c_during_processing_returns_one_with_message_and_no_output(
    tmp_path, monkeypatch, capsys
):
    from mp4_subtitle_embedder import cli

    src = tmp_path / "a.mp4"
    src.write_bytes(b"x")
    out = tmp_path / "out.mp4"

    def interrupted(*args, **kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(cli, "require_audio", lambda path: [])
    monkeypatch.setattr(cli, "embed_subtitles", interrupted)

    code = main([str(src), "-o", str(out)])

    assert code == 1
    assert "中断" in capsys.readouterr().err
    assert not out.exists()


def test_startup_prints_licence_notice_for_included_oss(capsys):
    main(["--help"])

    assert "CC-BY-NC 4.0" in capsys.readouterr().err


def test_translate_ja_without_converted_model_returns_one_and_points_to_script(
    tmp_path, monkeypatch, capsys
):
    from mp4_subtitle_embedder import cli

    src = tmp_path / "a.mp4"
    src.write_bytes(b"x")
    out = tmp_path / "out.mp4"
    monkeypatch.setattr(cli, "require_audio", lambda path: [])
    monkeypatch.setattr(cli, "NLLB_MODEL_DIR", tmp_path / "missing-model")

    code = main([str(src), "-o", str(out), "--translate-ja"])

    assert code == 1
    assert "convert_nllb.py" in capsys.readouterr().err
    assert not out.exists()
