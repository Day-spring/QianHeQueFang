"""Build the approved v0.104 subset from v0.103 plus packed TrueType outlines."""
import argparse, base64, gzip, hashlib, json, sys, tempfile
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.cmap4_compact import install_compact_bmp

BASE_SHA = "f258152161bfa7885c3b23eba1d8cb17e6a8c1ec053f629e69d91dd6fc65c951"
PAYLOAD = ROOT / "制作记录/v0.104-glyphs.json.gz"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def build(base, output):
    assert sha(base) == BASE_SHA, "Expected exact v0.103 font"
    data = json.loads(gzip.decompress(PAYLOAD.read_bytes()))
    assert data["version"] == "0.104"
    with TTFont(base, recalcTimestamp=False) as f:
        g, order, orig = f["glyf"], list(f.getGlyphOrder()), f.getBestCmap()
        new = {}
        for c, n, blob, width, lsb in data["add"]:
            assert c not in orig and c not in new and n not in g
            g[n] = Glyph(base64.b64decode(blob, validate=True))
            f["hmtx"][n] = (width, lsb)
            order.append(n)
            new[c] = n
        assert len(new) == 341
        adjusted = set()
        for c, n, blob, width, lsb in data["adjust"]:
            assert orig[c] == n and c not in adjusted and f["hmtx"][n][0] == width
            g[n] = Glyph(base64.b64decode(blob, validate=True))
            f["hmtx"][n] = (width, lsb)
            adjusted.add(c)
        assert adjusted == set(map(ord, "殹臸䩭䬕駦䧘"))
        f.setGlyphOrder(order)
        for t in f["cmap"].tables:
            if t.isUnicode() and t.format == 12:
                t.cmap.update(new)
        install_compact_bmp(f)
        n = f["name"]
        for lang in (0x409, 0x804):
            n.setName("0.104;QHQF;QianHeQueFang-Regular", 3, 3, 1, lang)
            n.setName("Version 0.104", 5, 3, 1, lang)
        f["head"].fontRevision = 0.104
        f.save(output)
    verify(base, output, new, adjusted, data)

def verify(base, out, new, adjusted, data):
    with TTFont(base) as a, TTFont(out) as b:
        ac, bc = a.getBestCmap(), b.getBestCmap()
        assert a.getGlyphOrder() == b.getGlyphOrder()[:33521]
        assert len(b.getGlyphOrder()) == 33862
        assert bc == ac | new
        target = {c for c in range(0x3400, 0x4DB6)} | {c for c in range(0x4E00, 0x9FF0)}
        assert len(target) == 27558 and new.keys() <= target and len(target - bc.keys()) == 5074
        for t in b["cmap"].tables:
            if t.isUnicode() and t.format in {4, 12}:
                assert all(t.cmap[c] == name for c, name in new.items())
        ag, bg = a.reader["glyf"], b.reader["glyf"]
        al, bl = a["loca"].locations, b["loca"].locations
        bglyph = b["glyf"]
        edited = {ac[c] for c in adjusted}
        for i,n in enumerate(a.getGlyphOrder()):
            if n not in edited:
                assert ag[al[i]:al[i+1]].rstrip(b"\0") == bg[bl[i]:bl[i+1]].rstrip(b"\0"), n
                assert a["hmtx"][n] == b["hmtx"][n], n
        for c,n,blob,width,lsb in data["add"] + data["adjust"]:
            i=b.getGlyphID(n)
            assert bg[bl[i]:bl[i+1]].rstrip(b"\0") == base64.b64decode(blob), n
            assert b["hmtx"][n] == (width,lsb), n
            assert bglyph[n].numberOfContours > 0, n
        assert b["name"].getDebugName(5) == "Version 0.104"
        assert b["name"].getDebugName(6) == "QianHeQueFang-Regular"
        assert b["OS/2"].fsType == 0
        print("Verified: 341 additions, 6 adjusted glyphs, 5,074 aligned Han missing.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, help="Use an existing verified v0.103 font instead of rebuilding it.")
    parser.add_argument("--output", type=Path, default=ROOT / "fonts/QianHeQueFang-Regular.ttf")
    args = parser.parse_args()
    if args.base:
        build(args.base, args.output)
    else:
        from build import build_v103
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "v0.103.ttf"
            build_v103(base)
            build(base, args.output)
    print(sha(args.output), args.output)
