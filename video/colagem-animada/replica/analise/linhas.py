# usage: linhas.py FILE y0 y1 [thr] -> per-row x-extent (guides excluded)
import sys;sys.path.insert(0,'.')
from px import *
f,y0,y1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); thr=int(sys.argv[4]) if len(sys.argv)>4 else 40
r=load('../refq2/%s.png'%f); bg=px(r,5,450)
for y in range(y0,y1):
  xs=[x for x in range(288) if not 141<=x<=147 and max(abs(a-b) for a,b in zip(px(r,x,y),bg))>thr]
  if xs: print(y,min(xs),max(xs),len(xs))
