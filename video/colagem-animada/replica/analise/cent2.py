# usage: cent2.py [RQDIR] -> ink centroid offset ref-rep per element (288 px), ink ratio ref/rep. color-distance weights, guides excluded
import sys;sys.path.insert(0,'.')
from px import *
RQ=sys.argv[1] if len(sys.argv)>1 else 'rq2'
R=[('NUNCA','040',15,185,92,160,(237,232,227)),('VISTO','040',15,135,160,222,(255,88,33)),('ANTES','040',15,100,326,382,(235,229,219)),
   ('anel','040',150,236,240,330,(230,230,230)),('legenda','040',15,100,70,81,(237,232,227)),('contador','040',235,272,70,81,(237,232,227)),
   ('Em','070',15,195,146,186,(24,15,6)),('1ANO','070',15,192,186,258,(255,88,33)),('sublin','070',14,274,262,276,(255,86,16)),('aLumen','070',15,140,281,307,(24,15,6)),
   ('+120','110',15,258,106,182,(6,6,6)),('usuarios','110',15,130,205,233,(24,15,6)),('moedas','110',124,264,262,334,(110,110,110)),('NUMERO','117',15,112,254,265,(24,15,6)),
   ('busto','001',160,275,200,360,(200,200,200))]
def dist(a,b): return sum(abs(x-y) for x,y in zip(a,b))
def main():
  for n,f,x0,x1,y0,y1,ink in R:
      o=[]
      for d in ['refq2',RQ]:
          r=load('../%s/%s.png'%(d,f)); bg=px(r,5,450); D=dist(ink,bg)
          sw=sx=sy=0
          for y in range(y0,y1):
              if 230<=y<=237: continue
              for x in range(x0,x1):
                  if 141<=x<=147: continue
                  w=max(0,min(1,dist(px(r,x,y),bg)/D)); sw+=w;sx+=w*x;sy+=w*y
          o.append((sx/sw,sy/sw,sw) if sw else (0,0,1e-9))
      print('%-9s dx %+.2f dy %+.2f ink %.3f'%(n,o[0][0]-o[1][0],o[0][1]-o[1][1],o[0][2]/o[1][2]))

if __name__=='__main__': main()
