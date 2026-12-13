from mp4_subtitle_embedder.srt import Segment, format_srt, format_timestamp


def test_timestamp_uses_hours_minutes_seconds_and_milliseconds():
    assert format_timestamp(0) == "00:00:00,000"
    assert format_timestamp(3661.5) == "01:01:01,500"


def test_srt_numbers_cues_from_one_and_trims_text():
    segments = [
        Segment(start=0.0, end=1.25, text="Hello"),
        Segment(start=1.25, end=2.5, text=" world "),
    ]

    assert format_srt(segments) == (
        "1\n00:00:00,000 --> 00:00:01,250\nHello\n\n"
        "2\n00:00:01,250 --> 00:00:02,500\nworld\n\n"
    )


def test_srt_skips_segments_with_blank_text():
    segments = [
        Segment(start=0.0, end=1.0, text="  "),
        Segment(start=1.0, end=2.0, text="kept"),
    ]

    assert format_srt(segments) == "1\n00:00:01,000 --> 00:00:02,000\nkept\n\n"
