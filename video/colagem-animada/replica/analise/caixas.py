# usage: caixas.py FILE [thr] -> row groups of pixels differing from bg (sampled at 5,450), with x extents and mean color
import sys;sys.path.insert(0,'.')
from px import *
f=sys.argv[1]; thr=int(sys.argv[2]) if len(sys.argv)>2 else 40
r=load('../refq2/%s.png'%f); bg=px(r,5,450)
def d(p): return max(abs(p[i]-bg[i]) for i in range(3))
rows=[]
for y in range(512):
  xs=[x for x in range(288) if not 141<=x<=147 and d(px(r,x,y))>thr] if not 230<=y<=237 else []
  rows.append(xs)
y=0
while y<512:
  if len(rows[y])>0:
    y0=y; xs=[]
    while y<512 and len(rows[y])>0: xs+=rows[y]; y+=1
    cs=[px(r,x,yy) for yy in range(y0,y) for x in rows[yy]]
    m=tuple(round(sum(c[i] for c in cs)/len(cs)) for i in range(3))
    print('y %3d-%3d x %3d-%3d n %5d cor %s'%(y0,y-1,min(xs),max(xs),len(xs),m))
  y+=1
