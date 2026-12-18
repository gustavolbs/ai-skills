import sys;sys.path.insert(0,'.')
from px import *
# ink per column band: (top,bottom,coverage) where luminance drops below bg
def L(p): return .299*p[0]+.587*p[1]+.114*p[2]
def band(r,x0,x1,y0,y1,bgL,inkL,thr=0.25):
    tot=0;ys=[]
    for y in range(y0,y1):
        s=0
        for x in range(x0,x1):
            c=max(0,min(1,(bgL-L(px(r,x,y)))/(bgL-inkL)));s+=c
        tot+=s
        if s/(x1-x0)>thr: ys.append(y)
    return (ys[0],ys[-1]) if ys else None, round(tot,1)
