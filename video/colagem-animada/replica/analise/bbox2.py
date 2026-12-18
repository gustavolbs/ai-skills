# bbox (w>0.5) ref vs rep per element, same list as cent2
import sys;sys.path.insert(0,'.')
from px import *
from cent2 import R,dist
RQ=sys.argv[1] if len(sys.argv)>1 else 'rq2'
for n,f,x0,x1,y0,y1,ink in R:
    o=[]
    for d in ['refq2',RQ]:
        r=load('../%s/%s.png'%(d,f)); bg=px(r,5,450); D=dist(ink,bg); xs=[];ys=[]
        for y in range(y0,y1):
            if 230<=y<=237: continue
            for x in range(x0,x1):
                if 141<=x<=147: continue
                if dist(px(r,x,y),bg)/D>0.5: xs.append(x); ys.append(y)
        o.append((min(xs),max(xs),min(ys),max(ys)) if xs else None)
    print('%-9s ref %s rep %s'%(n,o[0],o[1]))
