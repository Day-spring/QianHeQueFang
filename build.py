"""Build Qian He Que Fang from the upstream Zhuque TTF and recorded curves."""
from pathlib import Path
from array import array
from functools import lru_cache
import hashlib, json, shutil, subprocess, sys, tempfile
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program

ROOT = Path(__file__).resolve().parent
RECORDS = ROOT / "制作记录"
UPSTREAM = ROOT / "upstream" / "ZhuqueFangsong-Regular.ttf"
TARGET = ROOT / "fonts" / "QianHeQueFang-Regular.ttf"
SOURCE_SHA256 = "558c62730844fe54ba220146ed62f859d4e2880188d92d985f8921c6e3743bc4"
LEVEL1_PATH = RECORDS / "level1-v0.103.json"
LEVEL1_SHA256 = "6aac483d03822e1c337bd5c2558717f936781d1942640b887d13e2f907cb7962"
ADJUSTMENTS_PATH = RECORDS / "level1-v0.103-adjustments.json"
ADJUSTMENTS_SHA256 = "2b91c4e4fa3194639f88d5daa664a447ca2a88f73a37ed6e31d4e92af6616911"

def build_v101(target):
    if hashlib.sha256(UPSTREAM.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Expected unmodified Zhuque Fangsong v0.212")
    recipes = json.loads((RECORDS / "recipes.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        shutil.copyfile(UPSTREAM, tmp / "base.ttf")
        for name in ("make.py", "outlines.py"):
            shutil.copyfile(RECORDS / name, tmp / name)
        subprocess.run([sys.executable, "make.py"], cwd=tmp, check=True)
        with TTFont(tmp / "ReaderFangPilot-Regular.ttf", recalcTimestamp=False) as font, TTFont(UPSTREAM) as base:
            cmap = base.getBestCmap()
            glyf = font["glyf"]
            original = base["glyf"]
            order = list(font.getGlyphOrder())

            @lru_cache(maxsize=4096)
            def rings(u):
                p, ends, flags = original[cmap[u]].getCoordinates(original)
                starts = [0] + [x + 1 for x in ends[:-1]]
                return [(np.asarray(p[i:j+1], dtype=int), flags[i:j+1]) for i, j in zip(starts, ends)]

            for cp in sorted(map(int, recipes)):
                name, record, _ = recipes[str(cp)]
                glyph = Glyph()
                glyph.coordinates, glyph.endPtsOfContours, glyph.flags = GlyphCoordinates(), [], array("B")
                for src, ids, sx, sy, dx, dy, *_ in record[3]:
                    for i in ids:
                        pts, flags = rings(src)[i]
                        transformed = np.rint(pts * (sx, sy) + (dx, dy)).astype(int)
                        glyph.coordinates.extend(map(tuple, transformed.tolist()))
                        glyph.endPtsOfContours.append(len(glyph.coordinates) - 1)
                        glyph.flags.extend(flags)
                glyph.numberOfContours = len(glyph.endPtsOfContours)
                glyph.program = Program()
                glyph.program.fromBytecode([])
                glyph.recalcBounds(glyf)
                glyf[name] = glyph
                font["hmtx"][name] = (1000, glyph.xMin)
                for table in font["cmap"].tables:
                    if table.isUnicode() and (table.format == 12 or (table.format == 4 and cp <= 65535)):
                        table.cmap[cp] = name
                order.append(name)
            font.setGlyphOrder(order)
            nt = font["name"]
            for lang, family, desc in [
                (0x804, "钱荷雀仿", "基于朱雀仿宋 v0.212 的非官方开源仿宋。新增汉字采用朱雀原字的矢量轮廓。"),
                (0x409, "Qian He Que Fang", "An independent extension of Zhuque Fangsong v0.212. New glyphs use original Zhuque outlines.")
            ]:
                for nid in (1, 4, 16):
                    nt.setName(family, nid, 3, 1, lang)
                nt.setName(desc, 10, 3, 1, lang)
            nt.setName("0.101;QHQF;QianHeQueFang-Regular", 3, 3, 1, 0x409)
            nt.setName("Version 0.101", 5, 3, 1, 0x409)
            nt.setName("QianHeQueFang-Regular", 6, 3, 1, 0x409)
            font["head"].fontRevision = .101
            font["head"].modified = base["head"].modified
            font["OS/2"].fsType = 0
            target.parent.mkdir(exist_ok=True)
            font.save(target)


def build_v102(target):
    from tools.round2 import V102_SHA256, extend

    with tempfile.TemporaryDirectory() as temp:
        old = Path(temp) / "v0.101.ttf"
        build_v101(old)
        extend(old, target, json.loads((RECORDS / "round2.json").read_text(encoding="utf-8")))
    if hashlib.sha256(Path(target).read_bytes()).hexdigest() != V102_SHA256:
        raise ValueError("Rebuilt v0.102 differs from the verified release font")


def load_level1_recipes():
    data = LEVEL1_PATH.read_bytes()
    if hashlib.sha256(data).hexdigest() != LEVEL1_SHA256:
        raise ValueError("Unexpected v0.103 level 1 recipe file")
    recipes = json.loads(data)
    if len(recipes) != 6910:
        raise ValueError("Expected 6,910 v0.103 level 1 recipes")
    return recipes


def load_level1_adjustments(recipes):
    data = ADJUSTMENTS_PATH.read_bytes()
    if hashlib.sha256(data).hexdigest() != ADJUSTMENTS_SHA256:
        raise ValueError("Unexpected v0.103 point adjustment file")
    adjustments = json.loads(data)
    if not adjustments.keys() <= recipes.keys():
        raise ValueError("Point adjustments must target newly added characters")
    return adjustments


def build_v103(target):
    from tools.round2 import extend_level1

    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    recipes = load_level1_recipes()
    adjustments = load_level1_adjustments(recipes)
    with tempfile.TemporaryDirectory() as temp:
        base = Path(temp) / "v0.102.ttf"
        build_v102(base)
        with tempfile.NamedTemporaryFile(dir=target.parent, suffix=".ttf", delete=False) as file:
            output = Path(file.name)
        try:
            size = extend_level1(base, output, recipes, adjustments)
            output.replace(target)
        finally:
            output.unlink(missing_ok=True)
    return size


if __name__ == "__main__":
    from tools.build_v104 import build
    with tempfile.TemporaryDirectory() as temp:
        base = Path(temp) / "v0.103.ttf"
        build_v103(base)
        build(base, TARGET)
    print(TARGET, hashlib.sha256(TARGET.read_bytes()).hexdigest(), sep="\n")
