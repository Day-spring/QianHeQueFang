from fontTools.ttLib import TTFont
f=TTFont('base.ttf');c=f.getBestCmap(); g=f['glyf']
def rings(x):
 a,b,flags=g[c[ord(x)]].getCoordinates(g)
 last=0;out=[]
 for end in b:
  pts=list(a[last:end+1]);out.append((pts,list(flags[last:end+1])));last=end+1
 return out
def bounds(pts):
 a,b=zip(*pts);return min(a),min(b),max(a),max(b)
if __name__=='__main__':
 for s in '村杆杉汪汾江汁玟珀珉浔捻振体搞吮倪吉':
  if ord(s) in c: print(s,[[i,*bounds(r[0])] for i,r in enumerate(rings(s))])
