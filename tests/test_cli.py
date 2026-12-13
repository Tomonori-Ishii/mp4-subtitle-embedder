from mp4_subtitle_embedder.cli import main


def test_help_returns_zero_and_prints_usage(capsys):
    code = main(["--help"])

    assert code == 0
    assert "mp4-sub" in capsys.readouterr().out
