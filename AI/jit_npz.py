"""Build small inference batches for kaonashi-tyc/zi2zi-JiT generate_chars.py.
pip install pillow numpy fonttools. Does not run a model or modify a font.
"""
from pathlib import Path
import argparse,random
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
SAMPLE='中国人大小一二三四五日月水火木口田目耳手上下左右前東西南北道的是不了在有和这为我龍龜鬱靈響永風雲雨雪'
STYLE='清泉流經松林朗月照窗雲霧漸散舊卷書聲山川湖海明朗安寧幽香竹影長風高臺夜雨寒江素衣淡墨新茶秋水涵星'
def renderer(path):
 tf=TTFont(path);cm=tf.getBestCmap(); font=ImageFont.truetype(str(path),204,layout_engine=ImageFont.Layout.BASIC);tf.close()
 draw=ImageDraw.Draw(Image.new('L',(256,256)));offsets=[]
 cps=[ord(c) for c in SAMPLE if ord(c) in cm]
 if not cps:cps=sorted(n for n in cm if 0x3400<=n<=0x9fff or 0x20000<=n<=0x323af)[:45]
 for u in cps:
  x,y,x1,y1=draw.textbbox((0,0),chr(u),font=font)
  offsets.append(((256-x1+x)//2-x,(256-y1+y)//2-y))
 offset=tuple(np.asarray(offsets).mean(0).astype(int)) if offsets else (0,0)
 def drawcp(u):
  im=Image.new('L',(256,256),255);ImageDraw.Draw(im).text(offset,chr(u),font=font,fill=0)
  a=np.asarray(im)
  if a.min()>=230:raise ValueError(f'empty U+{u:04X} in {path}')
  return im
 return cm,drawcp
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--chars',required=True,type=Path);p.add_argument('--style',required=True,type=Path);p.add_argument('--content',required=True,nargs='+',type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--batch',type=int,default=128);p.add_argument('--limit',type=int,default=0);p.add_argument('--font-id',type=int,default=0);arg=p.parse_args()
 if arg.batch<=0 or arg.limit<0 or arg.font_id<0:p.error('batch must be positive, limit and font-id nonnegative')
 arg.out.mkdir(parents=True,exist_ok=True)
 if any(arg.out.glob('batch-*.npz')):p.error('output directory already contains batches; use an empty output directory')
 chars=list(dict.fromkeys(ord(c) for c in arg.chars.read_text(encoding='utf-8-sig') if not c.isspace()))
 if arg.limit:chars=chars[:arg.limit]
 sc,sr=renderer(arg.style);srpool=[sr(ord(c)).resize((128,128),Image.Resampling.LANCZOS) for c in dict.fromkeys(STYLE) if ord(c) in sc];assert srpool,'no original style reference glyphs'
 fonts=[renderer(z) for z in arg.content];batch=[];miss=[]; total=0;batchid=0
 def pack():
  nonlocal batchid,total
  if not batch:return
  batchid+=1;us=[x[0] for x in batch]
  def rgb(ls):return np.repeat(np.stack([np.asarray(im) for im in ls])[:,None,:,:],3,axis=1)
  np.savez_compressed(arg.out/f'batch-{batchid:04d}.npz',font_labels=np.full(len(us),arg.font_id,np.int64),char_labels=np.arange(len(us),dtype=np.int64),unicode_labels=np.array(us,np.int64),content_images=rgb([s[1] for s in batch]),style_images=rgb([srpool[random.Random(u+2022).randrange(len(srpool))] for u in us]),num_original_samples=np.int64(len(us)))
  total+=len(us);batch.clear()
 for u in chars:
  for cm,render in fonts:
   if cm.get(u) in (None,'.notdef'):continue
   try:im=render(u)
   except ValueError:continue
   batch.append((u,im));break
  else:miss.append(u)
  if len(batch)==arg.batch:pack()
 pack();(arg.out/'content-font-missing.txt').write_text(''.join(chr(u)+'\n' for u in miss),encoding='utf-8')
 print(f'{total} characters / {batchid} batches / {len(miss)} missing in content fonts')
if __name__=='__main__':main()
