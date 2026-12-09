from outlines import *
from fontTools.ttLib.tables._g_l_y_f import Glyph,GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program
from array import array
import json,pathlib,zipfile
def part(char,ids,s=1,dx=0,dy=0):
 return [([(int(round(x*s+dx)),y+dy) for x,y in pts],flags) for i,(pts,flags) in enumerate(rings(char)) if i in ids]
def wood():return part('杆',[0],.82,7)
def water():return part('汾',[1,2,3],.95,0)
def jade():return part('珉',[1],.9,-2)
js=rings('吉');pts,flags=js[0];js[0]=([(round(503+(x-503)*(.73 if 6<=i<=18 or 34<=i<=49 else 1.29 if i<=3 or 52<=i else 1)),y) for i,(x,y) in enumerate(pts)],flags)
# New outlines from same-side donors, retain the donor's Bezier flags.
new={'桪':wood()+part('浔',[0,3,5],.91,83),'棯':wood()+part('捻',[1,2,3,4,5,6,7],.93,67),'桭':wood()+part('振',[0,2,3],.90,105),'滈':water()+part('搞',[1,2,3,4,5,6],1.04,-33),'淣':water()+part('倪',[0],.99,11),'玧':jade()+part('吮',[0,3],.91,90),'𠮷':js}
missing=len(new);names=[]
for ch,rr in new.items():
 u=ord(ch);assert u not in c
 name=('uni%04X'%u if u<=65535 else 'u%X'%u)
 gl=Glyph();gl.numberOfContours=len(rr);gl.coordinates=GlyphCoordinates();gl.flags=array('B');gl.endPtsOfContours=[]
 for p,fl in rr:gl.coordinates.extend(p);gl.flags.extend(fl);gl.endPtsOfContours.append(len(gl.coordinates)-1)
 gl.program=Program();gl.program.fromBytecode([]);gl.recalcBounds(g);g[name]=gl;f['hmtx'][name]=(1000,gl.xMin)
 for tb in f['cmap'].tables:
  if tb.isUnicode() and (tb.format in [12,13] or tb.format==4 and u<=65535):tb.cmap[u]=name
 names.append(name)
old=f.getGlyphOrder();f.setGlyphOrder(old+[n for n in names if n not in old]); del f['DSIG']
nt=f['name']
for rec in nt.names:
 if rec.nameID in [1,3,4,5,6,16,18,21]:
  chinese=rec.platformID==3 and (rec.langID&0x3ff)==4
  fam='阅读仿宋补字试样' if chinese else 'Reader Fang Pilot'
  val={1:fam,3:'0.001;DEMO;ReaderFangPilot-Regular',4:fam,5:'Version 0.001 (unofficial seven-glyph pilot)',6:'ReaderFangPilot-Regular',16:fam,18:fam,21:fam}[rec.nameID];rec.string=val.encode(rec.getEncoding(),errors='replace')
nt.setName('Unofficial derivative for evaluation with seven new glyphs. Upstream font by TrionesType. Changes are licensed under the SIL Open Font License, Version 1.1.',10,3,1,0x409)
f['head'].fontRevision=.001
f.save('ReaderFangPilot-Regular.ttf')
b=TTFont('base.ttf');z=TTFont('ReaderFangPilot-Regular.ttf');oc=b.getBestCmap();nc=z.getBestCmap();assert set(nc)-set(oc)==set(map(ord,new))
assert list(z.getGlyphOrder())[:len(b.getGlyphOrder())]==b.getGlyphOrder()
assert all((oc[u]==nc[u] and b['hmtx'][oc[u]]==z['hmtx'][nc[u]]) for u in oc)
assert all(b['glyf'][n].compile(b['glyf'])==z['glyf'][n].compile(z['glyf']) for n in b.getGlyphOrder())
print('verified',len(nc),names)
