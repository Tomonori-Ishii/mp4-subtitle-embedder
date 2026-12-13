from mp4_subtitle_embedder.media import AudioStream, select_audio_stream


def test_prefers_the_default_flagged_stream():
    streams = [
        AudioStream(index=1, language="eng", is_default=False),
        AudioStream(index=2, language="jpn", is_default=True),
    ]

    assert select_audio_stream(streams).index == 2


def test_falls_back_to_the_first_stream_without_default_flag():
    streams = [
        AudioStream(index=1, language="eng", is_default=False),
        AudioStream(index=2, language="jpn", is_default=False),
    ]

    assert select_audio_stream(streams).index == 1


def test_single_stream_is_selected():
    streams = [AudioStream(index=3, language=None, is_default=False)]

    assert select_audio_stream(streams).index == 3
