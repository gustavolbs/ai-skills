# usage: cols.py FILE y0 y1 [dark|cream] -> letter column groups ref vs replica
import sys;sys.path.insert(0,'.')
from px import *
f,y0,y1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); mode=sys.argv[4] if len(sys.argv)>4 else 'dark'
t={'dark':lambda p:sum(p)<250,'cream':lambda p:p[1]>170 and p[2]>140}[mode]
def g(path):
    r=load(path); cols=[x for x in range(W) if sum(1 for y in range(y0,y1) if t(px(r,x,y)))>1]
    gr=[]
    for x in cols:
        if gr and x-gr[-1][1]<=1: gr[-1][1]=x
        else: gr.append([x,x])
    rows=[y for y in range(y0,y1) if any(t(px(r,x,y)) for x in range(W))]
    return gr,(rows[0],rows[-1]) if rows else None
a=g('../refq2/%s.png'%f);b=g('../rq2/%s.png'%f)
print('ref',a[1],a[0]);print('rep',b[1],b[0])
