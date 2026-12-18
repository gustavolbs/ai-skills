# ink color: median of pixels farthest from bg in box. args: FILE x0 x1 y0 y1
import sys;sys.path.insert(0,'.')
from px import *
f=sys.argv[1]; x0,x1,y0,y1=map(int,sys.argv[2:6]); r=load('../refq2/%s.png'%f); bg=px(r,5,450)
ps=[px(r,x,y) for y in range(y0,y1) for x in range(x0,x1) if not 141<=x<=147 and not 230<=y<=237]
ps.sort(key=lambda p:-sum(abs(a-b) for a,b in zip(p,bg)))
top=ps[:max(1,len(ps)//6)]; top.sort(key=lambda p:sum(p)); m=top[len(top)//2]
print(sys.argv[1:6],'bg',bg,'ink',m,'#%02x%02x%02x'%m)
