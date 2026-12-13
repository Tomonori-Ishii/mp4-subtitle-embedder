from mp4_subtitle_embedder.sentence_groups import group_segments, split_by_weights
from mp4_subtitle_embedder.srt import Segment


def _seg(start, end, text):
    return Segment(start=start, end=end, text=text)


def test_segments_are_grouped_until_a_sentence_ends():
    segments = [
        _seg(0, 1, "Hello there."),
        _seg(1, 2, "How are"),
        _seg(2, 3, "you?"),
    ]

    groups = group_segments(segments, max_segments=3)

    assert [[s.text for s in g] for g in groups] == [["Hello there."], ["How are", "you?"]]


def test_a_group_is_capped_at_max_segments_without_punctuation():
    segments = [_seg(i, i + 1, f"part{i}") for i in range(4)]

    groups = group_segments(segments, max_segments=3)

    assert [len(g) for g in groups] == [3, 1]


def test_split_snaps_to_japanese_comma_near_the_middle():
    parts = split_by_weights("あいうえお、かきくけこ", [1.0, 1.0])

    assert parts == ["あいうえお、", "かきくけこ"]


def test_split_without_punctuation_cuts_at_the_weighted_position():
    parts = split_by_weights("あいうえおかきくけこ", [1.0, 1.0])

    assert parts == ["あいうえお", "かきくけこ"]


def test_split_follows_the_weights():
    parts = split_by_weights("あいうえおかきく", [1.0, 3.0])

    assert [len(p) for p in parts] == [2, 6]


def test_split_returns_one_part_per_weight():
    assert len(split_by_weights("あい", [1.0, 1.0, 1.0])) == 3


def test_japanese_cues_keep_the_original_times_and_all_text():
    from mp4_subtitle_embedder.sentence_groups import to_japanese_segments

    segments = [
        _seg(0.0, 1.0, "Hello there."),
        _seg(1.0, 3.0, "How are"),
        _seg(3.0, 4.0, "you?"),
    ]

    cues = to_japanese_segments(segments, lambda lines: [f"「{line}」" for line in lines])

    assert [(c.start, c.end) for c in cues] == [(0.0, 1.0), (1.0, 3.0), (3.0, 4.0)]
    assert cues[0].text == "「Hello there.」"
    assert "".join(c.text for c in cues[1:]) == "「How are you?」"
