# usage: fatias.py BLURRED SHARP -> per slice best horizontal gaussian sigma and shift (luminance, band gain removed)
import sys,math;sys.path.insert(0,'.')
from px import *
from ink import L
F,S=sys.argv[1],sys.argv[2]
SL=[(8,59),(60,94),(95,148),(149,184),(185,235),(236,256),(257,308),(309,350),(351,399),(400,432),(433,497)]
def lum(f):
    r=load('../refq2/%s.png'%f); return [[L(px(r,x,y)) for x in range(W)] for y in range(H)]
b=lum(F); s=lum(S)
def kern(sg):
    if sg<=0: return [(0,1.0)]
    R=int(3*sg)+1; w=[(i,math.exp(-i*i/(2*sg*sg))) for i in range(-R,R+1)]; t=sum(v for _,v in w); return [(i,v/t) for i,v in w]
for y0,y1 in SL:
    rows=range(y0,y1+1); res=[]
    # skip slices without content (low variance in sharp)
    var=sum((s[y][x]-s[y][5])**2 for y in rows for x in range(0,W,3))/(len(rows)*96)
    if var<30: continue
    for sx in [0,1.5,3,4.5,6,8,11]:
        k=kern(sx)
        bl=[[sum(v*s[y][min(W-1,max(0,x+i))] for i,v in k) for x in range(W)] for y in rows]
        for dx in range(-16,17,2):
            for gain in [1.0,1.036]:
                e=n=0
                for yy,y in enumerate(rows):
                    for x in range(20,W-20):
                        if 141<=x<=147 or 230<=y<=237: continue
                        e+=(gain*bl[yy][min(W-1,max(0,x-dx))]-b[y][x])**2; n+=1
                res.append((e/n,sx,dx,gain))
    res.sort(); print(F,(y0,y1),'mse %.0f sx %.1f dx %d g %.3f'%res[0],'| no-blur-no-shift' ,'%.0f'%min(r[0] for r in res if r[1]==0 and r[2]==0))
