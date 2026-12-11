"""Verify the shipped TTF against original TTF curves, integer transforms and names.
Run from any directory with Python 3, numpy and fontTools installed.
Use --font to check a different v0.102 or v0.103 file.
"""
import argparse
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph,GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program
from array import array
from functools import lru_cache
import tempfile,shutil,subprocess,sys,json
import numpy as np
here=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--font',type=Path,default=here.parent/'fonts'/'QianHeQueFang-Regular.ttf')
out=parser.parse_args().font.resolve()
with TTFont(out,lazy=True) as selected:
 version=selected['name'].getDebugName(5)
if version=='Version 0.104':
 sys.path.insert(0,str(here.parent))
 from build import build_v103
 from tools.build_v104 import build, sha
 with tempfile.TemporaryDirectory() as t:
  t=Path(t);base=t/'v0.103.ttf';result=t/'v0.104.ttf'
  build_v103(base)
  build(base,result)
  assert sha(result)==sha(out), 'Font differs from the verified v0.104 reconstruction'
 print('OK: exact reconstructed v0.104 matches the checked font.')
 raise SystemExit(0)
if version=='Version 0.103':
 sys.path.insert(0,str(here.parent))
 from tools.verify_level1 import verify_level1
 verify_level1(out,Path(__file__).resolve())
 raise SystemExit(0)
if version!='Version 0.102':
 parser.error(f'Unsupported font version: {version!r}')
base=here.parent/'upstream'/'ZhuqueFangsong-Regular.ttf';A=TTFont(base);B=TTFont(out);a=A['glyf'];b=B['glyf'];ac=A.getBestCmap();bc=B.getBestCmap()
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
rr=json.loads((here/'recipes.json').read_text(encoding='utf-8'));st2=json.loads((here/'round2.json').read_text());assert set(bc)-set(pc)==set(map(int,rr)) | set(map(int,st2));assert not (set(rr) & set(st2))
for key,(name,spec,pas) in rr.items():
 g=Glyph();g.coordinates=GlyphCoordinates();g.flags=array('B');g.endPtsOfContours=[]
 for src,idx,sx,sy,dx,dy,*tail in spec[3]:
  for i in idx:
   pts,fl=rings(src)[i];q=np.rint(pts*np.array([sx,sy])+np.array([dx,dy])).astype(int)
   g.coordinates.extend(map(tuple,q.tolist()));g.flags.extend(fl);g.endPtsOfContours.append(len(g.coordinates)-1)
 g.numberOfContours=len(g.endPtsOfContours);g.program=Program();g.program.fromBytecode([]);g.recalcBounds(b)
 assert bc[int(key)]==name and g.compile(b)==b[name].compile(b) and B['hmtx'][name]==(1000,g.xMin),(key,name)
# Each second-round donor was already checked against original outlines above.
known=set(ac)|set(pc)|set(map(int,rr))
for key,spec in st2.items():
 name=bc[int(key)]; g=Glyph();g.coordinates=GlyphCoordinates();g.flags=array('B');g.endPtsOfContours=[]
 for donor,indices,sx,sy,dx,dy in spec:
  assert donor in known
  old=b[bc[donor]]
  pts,ends,flags=old.getCoordinates(b)
  for idx in indices:
   i=ends[idx-1]+1 if idx else 0;j=ends[idx]+1
   q=np.rint(np.asarray(pts[i:j])*[sx,sy]+[dx,dy]).astype(int)
   g.coordinates.extend(map(tuple,q.tolist()));g.flags.extend(flags[i:j]);g.endPtsOfContours.append(len(g.coordinates)-1)
 g.numberOfContours=len(g.endPtsOfContours);g.program=Program();g.program.fromBytecode([]);g.recalcBounds(b)
 assert g.compile(b)==b[name].compile(b) and B['hmtx'][name]==(1000,g.xMin), key
assert B.getGlyphOrder()[-len(st2):]==[bc[u] for u in sorted(map(int,st2))]
assert B['name'].getDebugName(5)=='Version 0.102'
print(f'OK: original outlines verified; {len(rr)+len(set(pc)-set(ac))} first-round additions and {len(st2)} second-round additions reconstructed.')
