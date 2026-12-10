"""Append transformed contour recipes from a verified Zhuque-derived base font."""
from pathlib import Path
from array import array
import hashlib
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program
import numpy as np

BASE_SHA256 = "ce0f127c1ed5353b37618c3eee2302cfecb18930812736a3da91822ebf9d5466"
V102_SHA256 = "df0885028e6b7ec5d4e56d901ae9ca6d918c644b6bf64e31d89fdd27b14130cc"


def append_outlines(font, recipes):
    """Append strictly new outlines, with every donor resolved in the base cmap."""
    order = font.getGlyphOrder().copy()
    names = set(order)
    cmap = dict(font.getBestCmap())
    glyf = font["glyf"]
    mappings = {}

    @lru_cache(maxsize=4096)
    def contours(cp):
        points, ends, flags = glyf[cmap[cp]].getCoordinates(glyf)
        starts = [0] + [end + 1 for end in ends[:-1]]
        return [(np.asarray(points[a:b + 1]), flags[a:b + 1]) for a, b in zip(starts, ends)]

    for key in sorted(recipes, key=int):
        cp = int(key)
        name = f"uni{cp:04X}" if cp <= 0xFFFF else f"u{cp:X}"
        if key != str(cp) or not 0 <= cp <= 0x10FFFF or 0xD800 <= cp <= 0xDFFF:
            raise ValueError(f"Invalid recipe code point: {key!r}")
        if cp in cmap or name in names:
            raise ValueError(f"Recipe would replace an existing glyph: U+{cp:04X} ({name})")
        if not recipes[key]:
            raise ValueError(f"No outline recipe for U+{cp:04X}")

        glyph = Glyph()
        glyph.coordinates, glyph.endPtsOfContours, glyph.flags = GlyphCoordinates(), [], array("B")
        for donor, indices, sx, sy, dx, dy in recipes[key]:
            if type(donor) is not int or donor not in cmap:
                raise ValueError(f"U+{cp:04X} references an absent base donor: {donor!r}")
            rings = contours(donor)
            if not indices or any(type(index) is not int or not 0 <= index < len(rings) for index in indices):
                raise ValueError(f"U+{cp:04X} has invalid contour indices for U+{donor:04X}: {indices!r}")
            if not np.isfinite((sx, sy, dx, dy)).all() or sx <= 0 or sy <= 0:
                raise ValueError(f"U+{cp:04X} has an invalid contour transform")
            for index in indices:
                points, flags = rings[index]
                rounded = np.rint(points * (sx, sy) + (dx, dy))
                if not np.isfinite(rounded).all() or rounded.min() < -32768 or rounded.max() > 32767:
                    raise ValueError(f"U+{cp:04X} has outline coordinates outside the TrueType range")
                glyph.coordinates.extend(map(tuple, rounded.astype(int).tolist()))
                glyph.endPtsOfContours.append(len(glyph.coordinates) - 1)
                glyph.flags.extend(flags)
        glyph.numberOfContours = len(glyph.endPtsOfContours)
        glyph.program = Program()
        glyph.program.fromBytecode([])
        glyph.recalcBounds(glyf)
        glyf[name] = glyph
        font["hmtx"][name] = (font["head"].unitsPerEm, glyph.xMin)
        order.append(name)
        names.add(name)
        mappings[cp] = name
    font.setGlyphOrder(order)
    return mappings


def _update_version(font, version):
    font["name"].setName(f"{version};QHQF;QianHeQueFang-Regular", 3, 3, 1, 0x409)
    font["name"].setName(f"Version {version}", 5, 3, 1, 0x409)
    font["head"].fontRevision = float(version)


def extend(base, dest, recipes):
    if hashlib.sha256(Path(base).read_bytes()).hexdigest() != BASE_SHA256:
        raise ValueError("Round 2 needs the exact v0.101 font")
    with TTFont(base, recalcTimestamp=False) as font:
        mappings = append_outlines(font, recipes)
        for table in font["cmap"].tables:
            if not table.isUnicode():
                continue
            if table.format == 12:
                table.cmap.update(mappings)
            elif table.format == 4:
                table.cmap.update((cp, name) for cp, name in mappings.items() if cp <= 0xFFFF)
        _update_version(font, "0.102")
        font.save(dest)


def adjust_points(coordinates, changes):
    previous = -1
    for index, dx, dy in changes:
        if not previous < index < len(coordinates) or (dx == dy == 0):
            raise ValueError(f"Invalid coordinate adjustment at point {index}")
        x, y = coordinates[index]
        x, y = x + dx, y + dy
        if not (-32768 <= x <= 32767 and -32768 <= y <= 32767):
            raise ValueError(f"Adjusted point {index} is outside the TrueType range")
        coordinates[index] = x, y
        previous = index


def extend_level1(base, dest, recipes, adjustments):
    from tools.cmap4_compact import install_compact_bmp

    if hashlib.sha256(Path(base).read_bytes()).hexdigest() != V102_SHA256:
        raise ValueError("v0.103 needs the exact v0.102 font")
    with TTFont(base, recalcTimestamp=False) as font:
        mappings = append_outlines(font, recipes)
        glyf, widths = font["glyf"], font["hmtx"]
        for key, changes in adjustments.items():
            name = mappings[int(key)]
            glyph = glyf[name]
            adjust_points(glyph.coordinates, changes)
            glyph.recalcBounds(glyf)
            widths[name] = widths[name][0], glyph.xMin
        for table in font["cmap"].tables:
            if table.isUnicode() and table.format == 12:
                table.cmap.update(mappings)
        size = install_compact_bmp(font)
        _update_version(font, "0.103")
        font.save(dest)
        return size
