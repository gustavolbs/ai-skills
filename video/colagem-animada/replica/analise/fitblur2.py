# usage: fitblur.py BLURRED SHARP y0 y1 -> best gaussian sigma (x,y) and shift dx, comparing luminance in rows y0..y1
import sys,math;sys.path.insert(0,'.')
from px import *
from ink import L
F,S,y0,y1=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
def lum(f):
    r=load('../refq2/%s.png'%f); return [[L(px(r,x,y)) for x in range(W)] for y in range(H)]
b=lum(F); s=lum(S)
def kern(sg):
    if sg<=0: return [(0,1.0)]
    R=int(3*sg)+1; w=[(i,math.exp(-i*i/(2*sg*sg))) for i in range(-R,R+1)]; t=sum(v for _,v in w); return [(i,v/t) for i,v in w]
def blur(img,sx,sy,dx):
    kx,ky=kern(sx),kern(sy); t=[[sum(v*img[y][min(W-1,max(0,x-dx+i))] for i,v in kx) for x in range(W)] for y in range(H)]
    return [[sum(v*t[min(H-1,max(0,y+i))][x] for i,v in ky) for x in range(W)] for y in range(y0,y1)]
best=[]
sh=blur(s,0,0,0)
for sx in [3,4,6,8,12]:
  for sy in [0,2]:
    o=blur(s,sx,sy,0)
    for a in [0,.25,.5]:
      for dx in [-3,0,3]:
        e=0;n=0
        for yy,y in enumerate(range(y0,y1)):
          for x in range(W):
            if 141<=x<=147 or 230<=y<=237: continue
            xs=min(W-1,max(0,x-dx)); v=a*sh[yy][xs]+(1-a)*o[yy][xs]
            e+=(v-b[y][x])**2; n+=1
        best.append((e/n,sx,sy,a,dx))
best.sort(); print(F,'vs',S,' | '.join('mse %.1f sx %d sy %d a %.2f dx %d'%t for t in best[:4]))
