"""Group English segments into sentences, and split a translation back by time weights."""

from __future__ import annotations

from collections.abc import Sequence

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
