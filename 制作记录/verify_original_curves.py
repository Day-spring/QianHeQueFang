"""Verify the shipped TTF against original TTF curves, integer transforms and names.
Run from any directory with Python 3, numpy and fontTools installed.
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph,GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program
from array import array
from functools import lru_cache
import tempfile,shutil,subprocess,sys,json
import numpy as np
here=Path(__file__).resolve().parent
base=here.parent/'upstream'/'ZhuqueFangsong-Regular.ttf';out=here.parent/'fonts'/'QianHeQueFang-Regular.ttf';A=TTFont(base);B=TTFont(out);a=A['glyf'];b=B['glyf'];ac=A.getBestCmap();bc=B.getBestCmap()
assert B.getGlyphOrder()[:len(A.getGlyphOrder())]==A.getGlyphOrder()
for n in A.getGlyphOrder():assert a[n].compile(a)==b[n].compile(b) and A['hmtx'][n]==B['hmtx'][n]
assert all(ac[k]==bc[k] for k in ac)
with tempfile.TemporaryDirectory() as t:
 t=Path(t);shutil.copyfile(base,t/'base.ttf')
 for n in ('make.py','outlines.py'):shutil.copyfile(here/n,t/n)
 subprocess.run([sys.executable,'make.py'],cwd=t,check=True)
 P=TTFont(t/'ReaderFangPilot-Regular.ttf');pc=P.getBestCmap();pg=P['glyf']
 for u in set(pc)-set(ac):
  n=pc[u];assert n==bc[u] and pg[n].compile(pg)==b[n].compile(b)
 P.close()
@lru_cache(maxsize=4096)
def rings(u):
 pts,ends,flags=a[ac[u]].getCoordinates(a);starts=[0]+[i+1 for i in ends[:-1]]
 return [(np.asarray(pts[i:j+1],dtype=int),flags[i:j+1]) for i,j in zip(starts,ends)]
rr=json.loads((here/'recipes.json').read_text(encoding='utf-8'));assert set(bc)-set(pc)==set(map(int,rr))
for key,(name,spec,pas) in rr.items():
 g=Glyph();g.coordinates=GlyphCoordinates();g.flags=array('B');g.endPtsOfContours=[]
 for src,idx,sx,sy,dx,dy,*tail in spec[3]:
  for i in idx:
   pts,fl=rings(src)[i];q=np.rint(pts*np.array([sx,sy])+np.array([dx,dy])).astype(int)
   g.coordinates.extend(map(tuple,q.tolist()));g.flags.extend(fl);g.endPtsOfContours.append(len(g.coordinates)-1)
 g.numberOfContours=len(g.endPtsOfContours);g.program=Program();g.program.fromBytecode([]);g.recalcBounds(b)
 assert bc[int(key)]==name and g.compile(b)==b[name].compile(b) and B['hmtx'][name]==(1000,g.xMin),(key,name)
print(f'OK: original glyph order, metrics and outlines preserved; all {len(set(bc)-set(ac))} new glyph outlines reconstructed from original font.')
