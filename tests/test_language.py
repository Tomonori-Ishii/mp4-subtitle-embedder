from mp4_subtitle_embedder.cli import build_parser
from mp4_subtitle_embedder.language import to_iso639_2


def test_common_two_letter_codes_map_to_iso639_2():
    assert to_iso639_2("ja") == "jpn"
    assert to_iso639_2("en") == "eng"
    assert to_iso639_2("zh") == "zho"


def test_mapping_ignores_case_and_surrounding_space():
    assert to_iso639_2(" JA ") == "jpn"


def test_unknown_or_missing_language_becomes_und():
    assert to_iso639_2("xx") == "und"
    assert to_iso639_2(None) == "und"


def test_language_option_is_accepted_and_defaults_to_none():
    parser = build_parser()

    assert parser.parse_args(["in.mp4"]).language is None
    assert parser.parse_args(["in.mp4", "--language", "ja"]).language == "ja"
