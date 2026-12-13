"""Turn the subtitle track we add off by default.

ffmpeg's mp4 muxer marks the first track of each kind as default even when the
disposition is cleared. A player decides whether a track plays from the
"enabled" bit of its tkhd box, so this clears that bit on the last subtitle
track of the file. The rest of the file is not touched.
"""

from __future__ import annotations

import struct
from collections.abc import Iterator
from pathlib import Path

from mp4_subtitle_embedder.media import MediaError

CONTAINER_BOXES = {b"moov", b"trak", b"mdia"}
SUBTITLE_HANDLER = b"sbtl"
TKHD_ENABLED_BIT = 0x01


def _iter_boxes(buf: bytes | memoryview, start: int, end: int) -> Iterator[tuple[bytes, int, int, int]]:
    """Yield (type, box_start, body_start, box_end) for the boxes in buf[start:end]."""
    pos = start
    while pos + 8 <= end:
        size, kind = struct.unpack_from(">I4s", buf, pos)
        header = 8
        if size == 1:
            (size,) = struct.unpack_from(">Q", buf, pos + 8)
            header = 16
        elif size == 0:
            size = end - pos
        if size < header:
            return
        yield kind, pos, pos + header, pos + size
        pos += size


def _handler_type(buf: bytes, start: int, end: int) -> bytes | None:
    for kind, box_start, body, box_end in _iter_boxes(buf, start, end):
        if kind == b"mdia":
            for k2, _, body2, end2 in _iter_boxes(buf, body, box_end):
                if k2 == b"hdlr":
                    # full box: version/flags (4) + pre_defined (4) + handler_type (4)
                    return bytes(buf[body2 + 8 : body2 + 12])
    return None


def set_subtitle_track_disabled(path: Path, count: int = 1) -> None:
    """Clear the enabled bit of the last `count` subtitle tracks in an mp4, in place."""
    with path.open("rb") as f:
        offsets = _find_subtitle_tkhd_flags_offsets(f, count)
        if not offsets:
            raise MediaError("字幕トラックが見つからず、既定オフに設定できませんでした。")
        flag_bytes = []
        for offset in offsets:
            f.seek(offset)
            flag_bytes.append(f.read(1)[0])

    with path.open("r+b") as f:
        for offset, flags_byte in zip(offsets, flag_bytes):
            f.seek(offset)
            f.write(bytes([flags_byte & ~TKHD_ENABLED_BIT]))


def _find_subtitle_tkhd_flags_offsets(f, count: int) -> list[int]:
    file_size = f.seek(0, 2)
    f.seek(0)
    pos = 0
    while pos + 8 <= file_size:
        f.seek(pos)
        head = f.read(8)
        size, kind = struct.unpack(">I4s", head)
        header = 8
        if size == 1:
            (size,) = struct.unpack(">Q", f.read(8))
            header = 16
        elif size == 0:
            size = file_size - pos
        if size < header:
            return []
        if kind == b"moov":
            f.seek(pos)
            moov = f.read(size)
            return _offsets_in_moov(moov, pos, count)
        pos += size
    return []


def _offsets_in_moov(moov: bytes, moov_file_pos: int, count: int) -> list[int]:
    """Return the file offsets of the tkhd flags bytes of the last `count` subtitle tracks."""
    header = 16 if struct.unpack_from(">I", moov, 0)[0] == 1 else 8
    found: list[int] = []
    for kind, trak_start, trak_body, trak_end in _iter_boxes(moov, header, len(moov)):
        if kind != b"trak":
            continue
        if _handler_type(moov, trak_body, trak_end) != SUBTITLE_HANDLER:
            continue
        for kind2, _, tkhd_body, _ in _iter_boxes(moov, trak_body, trak_end):
            if kind2 == b"tkhd":
                # full box: version (1 byte), then 3 flag bytes; enabled is in the last one.
                found.append(moov_file_pos + tkhd_body + 3)
    return found[-count:]
