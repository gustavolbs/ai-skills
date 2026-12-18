import sys;sys.path.insert(0,'.')
from px import *
def boxes(path,test,y0=0,y1=H,x0=0,x1=W):
    r=load(path); out=[];band=None
    for y in range(y0,y1+1):
        xs=[x for x in range(x0,x1) if test(px(r,x,y))] if y<y1 else []
        if xs and band is None: band=[y,y,min(xs),max(xs)]
        elif xs: band[1]=y;band[2]=min(band[2],min(xs));band[3]=max(band[3],max(xs))
        elif band: out.append(tuple(band));band=None
    return out
T={'dark':lambda p:sum(p)<200,'cream':lambda p:p[1]>180 and p[2]>150 and p[0]>200,'orange':lambda p:p[0]>235 and p[1]<105 and p[2]<60}
f=sys.argv[1];d=sys.argv[2] if len(sys.argv)>2 else 'rq1'
for k in sys.argv[3:] if len(sys.argv)>3 else T:
    print(k,'ref',boxes('../refq/%s.png'%f,T[k]));print(k,'rep',boxes('../%s/%s.png'%(d,f),T[k]))
