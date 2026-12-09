"""Render the reading specimen with Pillow. Optional argument: UI label font file."""
import csv
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
font = root / "fonts/QianHeQueFang-Regular.ttf"
noto = Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
ui = Path(sys.argv[1]) if len(sys.argv) > 1 else noto if noto.exists() else font
with (root / "制作记录/新增字来源.tsv").open(encoding="utf-8-sig", newline="") as f:
    additions = {r["汉字"]: r for r in csv.DictReader(f, delimiter="\t")}
W, H = 1280, 1040
im = Image.new("RGB", (W, H), "#FCFAF4")
draw = ImageDraw.Draw(im)
ink, red, green, muted = "#282C2B", "#983B30", "#44564B", "#626D65"

def tt(n):
    return ImageFont.truetype(str(font), n, layout_engine=ImageFont.Layout.BASIC)

def sans(n):
    return ImageFont.truetype(str(ui), n, index=2 if ui == noto else 0)

def tx(x, y, s, f, color=ink):
    draw.text((x, y), s, font=f, fill=color, anchor="ls")

def sentence(x, y, s, n, expected):
    assert [c for c in s if c in additions] == [expected]
    f = tt(n)
    for c in s:
        tx(x, y, c, f, red if c in additions else ink)
        x += f.getlength(c)

draw.rectangle((0, 0, 17, H), fill="#994638")
tx(68, 70, "正文字体校样   /   朱雀原曲线增补", sans(24), muted)
tx(65, 163, "钱荷雀仿", tt(90))
tx(513, 155, "23,917 个汉字   ·   Regular   ·   v0.101", sans(27), muted)
draw.line((66, 200, W-64, 200), fill="#C6C5B5", width=2)
tx(67, 252, "01    两句对照", sans(26), green)
tx(562, 251, "红字为本次补字（樛、坵）", tt(24), red)
tx(922, 251, "黑字为朱雀原字", tt(24), ink)
sentence(68, 341, "南有樛木，葛藟纍之。", 66, "樛")
sentence(72, 409, "山間有一座小坵，林下的泉水格外清冽。", 43, "坵")
draw.line((66, 440, W-64, 440), fill="#D7D7CA", width=1)
tx(68, 481, "02    阅读器正文效果", sans(26), green)
tx(922, 480, "以下统一用黑色", sans(20), muted)
sample = "翻開舊書，讀到「樛木」「搨本」與「蝟集」。"
for y, n in [(544, 39), (589, 18), (631, 22), (680, 26)]:
    tx(72, y, f"{n} px", sans(17), muted)
    tx(164, y, sample, tt(n))
draw.line((66, 718, W-64, 718), fill="#C6C5B5", width=2)
tx(67, 769, "03    放大检查部件的衔接", sans(26), green)
for i, c in enumerate("樛泝搨蝟幨俛"):
    x = 72+i*196
    tx(x, 879, c, tt(92))
    r = additions[c]
    donors = " · ".join(r[k] for k in ("第一个朱雀原字", "第二个朱雀原字"))
    tx(x, 920, donors, tt(32), muted)
    tx(x, 952, f"U+{ord(c):04X}", sans(17), muted)
tx(70, 1006, "每个大字下方列出提供对应轮廓的两个朱雀原字。", sans(18), muted)
im.save(root / "校样/正文实排.png")
