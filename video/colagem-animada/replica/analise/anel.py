# ring centroid/bbox per frame: bright pixels (L>90) in x 70..240, y 225..328 (above ANTES), guides excluded
import sys;sys.path.insert(0,'.')
from px import *
from ink import L
for f in range(5,51):
  r=load('../refq2/%03d.png'%f); sw=sx=sy=0; xs=[];ys=[]
  for y in range(225,329):
    if 230<=y<=237: continue
    for x in range(70,240):
      if 141<=x<=147: continue
      l=L(px(r,x,y))
      if l>60: w=(l-33)/200; sw+=w;sx+=w*x;sy+=w*y; xs.append(x); ys.append(y)
  if sw: print(f,'cx %.2f cy %.2f mass %.0f x %d-%d y %d-%d'%(sx/sw,sy/sw,sw,min(xs),max(xs),min(ys),max(ys)))
