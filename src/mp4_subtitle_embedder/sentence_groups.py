"""Group English segments into sentences, and split a translation back by time weights."""

from __future__ import annotations

from collections.abc import Callable, Sequence

from mp4_subtitle_embedder.srt import Segment

SENTENCE_END = (".", "?", "!", "。", "？", "！")
# A cut is allowed right after one of these characters, so the split reads naturally.
CUT_AFTER = frozenset("、。，,.!?！？ ")


def group_segments(segments: Sequence[Segment], max_segments: int) -> list[list[Segment]]:
    """Join consecutive segments until one ends a sentence, or the group reaches max_segments."""
    groups: list[list[Segment]] = []
    current: list[Segment] = []
    for segment in segments:
        current.append(segment)
        if segment.text.strip().endswith(SENTENCE_END) or len(current) >= max_segments:
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    return groups


def split_by_weights(text: str, weights: Sequence[float]) -> list[str]:
    """Split text into len(weights) parts whose lengths follow the weights.

    Each cut is placed at the weighted position, moved to a nearby point after
    a punctuation mark when there is one.
    """
    if len(weights) == 1:
        return [text]
    length = len(text)
    total = sum(weights)
    window = max(1, length // 10)
    cuts: list[int] = []
    accumulated = 0.0
    previous = 0
    for weight in weights[:-1]:
        accumulated += weight
        target = min(max(round(length * accumulated / total), previous), length)
        cut = target
        for distance in range(window + 1):
            candidates = (target - distance, target + distance)
            hit = next(
                (
                    p
                    for p in candidates
                    if previous <= p <= length and p > 0 and text[p - 1] in CUT_AFTER
                ),
                None,
            )
            if hit is not None:
                cut = hit
                break
        cuts.append(cut)
        previous = cut
    bounds = [0, *cuts, length]
    return [text[bounds[i] : bounds[i + 1]] for i in range(len(weights))]


def to_japanese_segments(
    segments: Sequence[Segment],
    translate: Callable[[list[str]], list[str]],
    max_segments: int = 3,
) -> list[Segment]:
    """Translate sentence groups, then give each original segment its share of the text.

    Every output segment keeps the time range of the English segment it came from.
    """
    groups = group_segments(segments, max_segments)
    english = [" ".join(s.text.strip() for s in group) for group in groups]
    japanese = translate(english)
    cues: list[Segment] = []
    for group, text in zip(groups, japanese):
        weights = [max(s.end - s.start, 0.001) for s in group]
        parts = split_by_weights(text, weights)
        cues.extend(
            Segment(start=s.start, end=s.end, text=part) for s, part in zip(group, parts)
        )
    return cues
