from mp4_subtitle_embedder.progress import format_progress
from mp4_subtitle_embedder.srt import Segment


def test_progress_line_shows_the_time_reached_in_japanese():
    assert format_progress(Segment(start=1.0, end=3661.5, text="x")) == (
        "処理済み: 01:01:01,500"
    )
