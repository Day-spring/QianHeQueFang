"""Encode a lossless, size-minimal non-overlapping OpenType cmap format 4."""

import struct

from fontTools.ttLib import getSearchRange
from fontTools.ttLib.tables._c_m_a_p import cmap_format_4


def _segments(codes, gids):
    # Prefix cost excludes the fixed header and the mandatory U+FFFF segment.
    costs = [0]
    starts = []
    is_delta = []
    array_cost = float("inf")
    delta_cost = float("inf")
    array_start = delta_start = 0
    last_code = last_delta = None
    for i, (code, gid) in enumerate(zip(codes, gids, strict=True)):
        delta = (gid - code) & 0xFFFF
        gap = code - last_code if last_code is not None else 0
        # A delta range can cross a single hole precisely when its implied GID is zero.
        joins_delta = delta == last_delta and (gap == 1 or (gap == 2 and (code - 1 + delta) & 0xFFFF == 0))
        if not joins_delta or costs[i] < delta_cost:
            delta_start, delta_cost = i, costs[i]

        # An explicit range costs 8 + 2*(end - start + 1), including zero-filled holes.
        prefix_cost = costs[i] - 2*code
        if prefix_cost < array_cost:
            array_start, array_cost = i, prefix_cost
        with_delta = 8 + delta_cost
        with_array = 10 + 2*code + array_cost
        use_delta = with_delta <= with_array
        starts.append(delta_start if use_delta else array_start)
        is_delta.append(use_delta)
        costs.append(min(with_delta, with_array))
        last_code, last_delta = code, delta

    segments = []
    stop = len(codes)
    while stop:
        start = starts[stop-1]
        segments.append((start, stop, is_delta[stop-1]))
        stop = start
    return list(reversed(segments)), costs[-1] + 24


def encode_format4(mapping, language=0):
    """Return the format 4 payload for a mapping of BMP code points to nonzero GIDs."""
    if any(not (0 <= cp < 0xFFFF and 0 < gid <= 0xFFFF) for cp, gid in mapping.items()):
        raise ValueError("format 4 requires 16-bit nonzero glyph IDs and code points below U+FFFF")
    codes = sorted(mapping)
    gids = [mapping[cp] for cp in codes]
    segments, length = _segments(codes, gids)
    if length > 0xFFFF:
        raise ValueError(f"minimum cmap format 4 size {length} exceeds the 65535-byte limit")

    count = len(segments) + 1
    start_codes, end_codes, deltas, offsets, glyphs = [], [], [], [], []
    for index, (first, stop, use_delta) in enumerate(segments):
        start, end = codes[first], codes[stop-1]
        start_codes.append(start)
        end_codes.append(end)
        if use_delta:
            deltas.append((gids[first] - start) & 0xFFFF)
            offsets.append(0)
        else:
            deltas.append(0)
            offsets.append(2*(count - index + len(glyphs)))
            glyphs.extend(mapping.get(cp, 0) for cp in range(start, end+1))
    start_codes.append(0xFFFF)
    end_codes.append(0xFFFF)
    deltas.append(1)
    offsets.append(0)
    search_range, selector, range_shift = getSearchRange(count, 2)
    header = struct.pack(">7H", 4, length, language, 2*count, search_range, selector, range_shift)
    words = end_codes + [0] + start_codes + deltas + offsets + glyphs
    payload = header + struct.pack(f">{len(words)}H", *words)
    if len(payload) != length:
        raise ValueError("serialized format 4 length disagrees with the segment plan")
    return payload


class _CompactCmapFormat4(cmap_format_4):
    def compile(self, font):
        gids = font.getReverseGlyphMap()
        return encode_format4({cp: gids[glyph] for cp, glyph in self.cmap.items()}, self.language)


def install_compact_bmp(font, expected=None):
    """Replace existing Unicode format 4 subtables without changing other mappings or GIDs.

    If supplied, expected maps Unicode code points to glyph names. Non-BMP entries
    are ignored here because format 12 owns them. Returns the encoded subtable size.
    """
    chosen = font.getBestCmap() if expected is None else expected
    bmp = {cp: glyph for cp, glyph in chosen.items() if 0 <= cp < 0xFFFF and glyph != ".notdef"}
    tables = font["cmap"].tables
    replacements = []
    for i, previous in enumerate(tables):
        if previous.format != 4 or not previous.isUnicode():
            continue
        if any(bmp.get(cp) != glyph for cp, glyph in previous.cmap.items()):
            raise ValueError("the requested BMP map changes an existing Unicode format 4 mapping")
        compact = _CompactCmapFormat4(4)
        compact.platformID, compact.platEncID, compact.language = previous.platformID, previous.platEncID, previous.language
        compact.cmap = dict(bmp)
        replacements.append((i, compact))
    if not replacements:
        raise ValueError("font has no Unicode format 4 subtable to replace")

    encoded = replacements[0][1].compile(font)
    check = cmap_format_4(4)
    check.decompile(encoded, font)
    if check.cmap != bmp:
        raise ValueError("the compact BMP encoding failed an independent FontTools decode")
    for index, compact in replacements:
        tables[index] = compact
    return len(encoded)
