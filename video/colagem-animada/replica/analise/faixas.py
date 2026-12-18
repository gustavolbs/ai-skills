import sys;sys.path.insert(0,'.')
from px import *
from ink import L
def perfil(f,x0,x1):
  r=load('../refq2/%03d.png'%f); out=[]
  for y in range(512):
    s=[px(r,x,y) for x in range(x0,x1)]
    out.append(tuple(round(sum(c[i] for c in s)/len(s),1) for i in range(3)))
  return out
a=perfil(60,270,286); b=perfil(65,270,286); c=perfil(55,160,175)
for y in range(0,512,4): print(y,a[y],b[y],c[y])
