"""Make second-round specimen sheets from the release TTF.
Usage: python tools/render_round2.py /path/to/WenJinMinchoP0-Regular.ttf [/path/to/NotoSansCJK-Regular.ttc]
Pillow is needed only for making the PNGs.
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
root=Path(__file__).resolve().parents[1]
src=root/'fonts/QianHeQueFang-Regular.ttf';reference=Path(sys.argv[1])
ui=Path(sys.argv[2]) if len(sys.argv)>2 else Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
def f(path,n):return ImageFont.truetype(str(path),n,index=2 if path==ui and path.suffix.lower()=='.ttc' else 0,layout_engine=ImageFont.Layout.BASIC)
def write(x,y,s,path,n,color):draw.text((x,y),s,font=f(path,n),fill=color,anchor='ls')
ink='#242a26'; green='#456453';muted='#58665d';paper='#fcfaf5';rule='#d2d8cc'
def page(w,h):
 global img,draw
 img=Image.new('RGB',(w,h),paper);draw=ImageDraw.Draw(img);draw.rectangle((0,0,12,h),fill=green)
page(1200,920)
write(52,62,'钱荷雀仿    /    阅读器字体校样    /    v0.102',ui,22,green)
write(48,153,'这一轮补进的字',src,68,ink)
write(53,205,'从 1,474 个候选中收录 180 个，现覆盖 24,097 个统一汉字。',ui,25,muted)
draw.line((52,244,1145,244),fill=rule,width=2)
write(51,306,'01   六字对照',ui,24,green)
samples='贔螙黫峚喣嵆'
for i,c in enumerate(samples):
 x=220+i*151
 write(x,389,c,src,75,ink)
 write(x,480,c,reference,68,green)
 write(x+2,526,f'U+{ord(c):04X}',ui,17,muted)
write(52,370,'钱荷雀仿',ui,20,ink);write(52,465,'文津参考',ui,20,green)
draw.line((52,569,1145,569),fill=rule,width=2)
write(51,625,'02   正文字号',ui,24,green)
s='翻开旧书，读到「贔」「螙」「黫」几个字，停下来多看了一眼。'
for y,n in [(694,18),(757,22),(829,26)]:
 write(55,y,f'{n} px',ui,18,muted);write(190,y,s,src,n,ink)
write(52,889,'下方三行均使用发布的 TTF 原尺寸渲染。图片缩放会影响屏幕上的实际大小。',ui,17,muted)
img.save(root/'校样/第二轮正文与对照.png',optimize=True)
ids=sorted(map(int,json.loads((root/'制作记录/round2.json').read_text())))
cols=12;h=188+((len(ids)+cols-1)//cols)*104+35;page(1294,h)
write(48,70,'v0.102    /    第二轮收录字表',ui,32,green)
write(49,126,'每个字均在 v0.101 的 23,917 个汉字之外。按 Unicode 码位排列。',ui,22,muted)
for i,u in enumerate(ids):
 col=i%cols;row=i//cols;x=48+col*102;y=165+row*104
 write(x,y+55,chr(u),src,54,ink);write(x+1,y+81,f'U+{u:04X}',ui,14,muted)
img.save(root/'校样/第二轮全部收录字.png',optimize=True)
