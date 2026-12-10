"""Verify v0.103 source contours and all v0.102 glyphs and character mappings."""

from functools import lru_cache
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

import numpy as np
from fontTools.ttLib import TTFont

from build import build_v102, load_level1_adjustments, load_level1_recipes
from tools.round2 import adjust_points


def _cmap_key(table):
    return table.platformID, table.platEncID, table.format, table.language


def _verify_cmaps(base, font, additions):
    old_tables = {_cmap_key(table): table for table in base["cmap"].tables}
    new_tables = {_cmap_key(table): table for table in font["cmap"].tables}
    assert old_tables.keys() == new_tables.keys(), "cmap subtable identities changed"
    for key, old in old_tables.items():
        new = new_tables[key]
        if old.format == 14:
            assert new.uvsDict == old.uvsDict, key
            continue
        expected = dict(old.cmap)
        if old.isUnicode() and old.format == 12:
            expected.update(additions)
        elif old.isUnicode() and old.format == 4:
            expected.update((cp, name) for cp, name in additions.items() if cp <= 0xFFFF)
        assert new.cmap == expected, key

    assert font.getBestCmap() == {**base.getBestCmap(), **additions}
    raw_cmap = font.reader["cmap"]
    _, count = struct.unpack_from(">HH", raw_cmap)
    bmp_sizes = []
    for index in range(count):
        platform, encoding, offset = struct.unpack_from(">HHI", raw_cmap, 4 + 8 * index)
        format_id, length = struct.unpack_from(">HH", raw_cmap, offset)
        if format_id == 4 and (platform, encoding) in {(0, 3), (3, 1)}:
            assert 24 <= length <= 0xFFFF and offset + length <= len(raw_cmap)
            bmp_sizes.append(length)
    assert len(bmp_sizes) == 2, "Expected two Unicode BMP subtables"
    return bmp_sizes


def _verify_glyphs(base, font, recipes, additions, adjustments):
    old_order = base.getGlyphOrder()
    new_order = font.getGlyphOrder()
    assert len(old_order) == 26611 and len(additions) == 6910
    assert new_order == old_order + list(additions.values()), "Old glyph order or new append order changed"
    assert font["maxp"].numGlyphs == len(new_order)
    source_glyf, result_glyf = base["glyf"], font["glyf"]
    old_widths, new_widths = base["hmtx"], font["hmtx"]
    for name in old_order:
        assert source_glyf[name].compile(source_glyf) == result_glyf[name].compile(result_glyf), name
        assert old_widths[name] == new_widths[name], name

    source_cmap = base.getBestCmap()

    @lru_cache(maxsize=4096)
    def rings(cp):
        points, ends, flags = source_glyf[source_cmap[cp]].getCoordinates(source_glyf)
        starts = [0] + [end + 1 for end in ends]
        return [(np.asarray(points[a:b + 1]), flags[a:b + 1]) for a, b in zip(starts, ends)]

    for cp, name in additions.items():
        assert cp not in source_cmap
        glyph = result_glyf[name]
        assert not glyph.isComposite() and not glyph.program.getBytecode(), name
        actual_points, actual_ends, actual_flags = glyph.getCoordinates(result_glyf)
        expected_points = []
        expected_ends = []
        expected_flags = bytearray()
        for donor, selected, sx, sy, dx, dy in recipes[str(cp)]:
            source_rings = rings(donor)
            for index in selected:
                assert 0 <= index < len(source_rings), name
                points, flags = source_rings[index]
                expected = np.rint(points * [sx, sy] + [dx, dy]).astype(int)
                expected_points.extend(map(tuple, expected.tolist()))
                expected_ends.append(len(expected_points) - 1)
                expected_flags.extend(flags)
        adjust_points(expected_points, adjustments.get(str(cp), ()))
        assert actual_ends == expected_ends and bytes(actual_flags) == expected_flags, name
        assert list(actual_points) == expected_points, name
        assert new_widths[name] == (base["head"].unitsPerEm, glyph.xMin), name


def _unchanged_names(font):
    return {(r.nameID, r.platformID, r.platEncID, r.langID): r.toUnicode()
            for r in font["name"].names if r.nameID not in (3, 5)}


def verify_level1(target, baseline_verifier):
    recipes = load_level1_recipes()
    adjustments = load_level1_adjustments(recipes)
    additions = {cp: f"uni{cp:04X}" if cp <= 0xFFFF else f"u{cp:X}" for cp in sorted(map(int, recipes))}
    with tempfile.TemporaryDirectory() as temp:
        baseline = Path(temp) / "v0.102.ttf"
        build_v102(baseline)
        subprocess.run([sys.executable, str(baseline_verifier), "--font", str(baseline)], check=True)
        with TTFont(baseline) as base, TTFont(target) as font:
            assert font["name"].getDebugName(3) == "0.103;QHQF;QianHeQueFang-Regular"
            assert font["name"].getDebugName(5) == "Version 0.103"
            assert abs(font["head"].fontRevision - 0.103) < 1 / 65536
            assert _unchanged_names(font) == _unchanged_names(base), "Family or other inherited names changed"
            _verify_glyphs(base, font, recipes, additions, adjustments)
            bmp_sizes = _verify_cmaps(base, font, additions)
    print(f"OK: preserved 26,611 v0.102 glyphs; verified 6,910 recipes, "
          f"{len(adjustments)} point adjustments, all cmap subtables, and names.")
    print(f"Unicode format 4 sizes: {', '.join(f'{size:,}' for size in bmp_sizes)} bytes.")
