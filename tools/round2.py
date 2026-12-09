"""Reuse selected v0.101 contours; all fonts in the chain derive from the Zhuque original."""
from pathlib import Path
from array import array
import hashlib, json
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program
import numpy as np

BASE_SHA256 = "ce0f127c1ed5353b37618c3eee2302cfecb18930812736a3da91822ebf9d5466"

def extend(base, dest, recipes):
    if hashlib.sha256(Path(base).read_bytes()).hexdigest() != BASE_SHA256:
        raise ValueError("Round 2 needs the exact v0.101 font")
    font = TTFont(base, recalcTimestamp=False)
    order = font.getGlyphOrder().copy()
    cmap = dict(font.getBestCmap())
    glyf = font['glyf']

    @lru_cache(maxsize=1024)
    def contours(cp):
        points, ends, flags = glyf[cmap[cp]].getCoordinates(glyf)
        return [(np.asarray(points[a:b+1]), flags[a:b+1]) for a,b in zip([0]+[e+1 for e in ends[:-1]],ends)]

    for cp in sorted(map(int, recipes)):
        assert cp not in cmap
        gn = f'uni{cp:04X}' if cp <= 0xffff else f'u{cp:X}'
        assert gn not in order
        g = Glyph()
        g.coordinates, g.endPtsOfContours, g.flags = GlyphCoordinates(), [], array('B')
        for donor, indices, sx, sy, dx, dy in recipes[str(cp)]:
            for idx in indices:
                pts, flags = contours(donor)[idx]
                g.coordinates.extend(map(tuple,np.rint(pts * (sx,sy) + (dx,dy)).astype(int).tolist()))
                g.endPtsOfContours.append(len(g.coordinates)-1)
                g.flags.extend(flags)
        g.numberOfContours = len(g.endPtsOfContours)
        g.program = Program()
        g.program.fromBytecode([])
        g.recalcBounds(glyf)
        glyf[gn] = g
        font['hmtx'][gn] = (1000,g.xMin)
        for table in font['cmap'].tables:
            if table.isUnicode() and (table.format == 12 or (table.format == 4 and cp <= 0xffff)):
                table.cmap[cp] = gn
        order.append(gn)
    font.setGlyphOrder(order)
    font['name'].setName("0.102;QHQF;QianHeQueFang-Regular",3,3,1,0x409)
    font['name'].setName("Version 0.102",5,3,1,0x409)
    font['head'].fontRevision = .102
    font.save(dest)
    font.close()
