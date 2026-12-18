import sys;sys.path.insert(0,'.')
from ink import *
# exit: centroid x of cream INEGOC ink and dark SUA ink, files 097..103
for f in ['097','098','099','100','101','102']:
  o=[]
  for d in ['refq','rq']:
    r=load('../%s/%s.png'%(d,f))
    for (y0,y1,ink) in [(258,320,(236,227,218)),(88,154,(15,15,15))]:
      bg=(239,93,36); bL,iL=L(bg),L(ink); sw=sx=0
      for y in range(y0,y1):
        for x in range(0,288):
          p=px(r,x,y)
          if abs(p[0]-239)>60 and abs(p[0]-223)<20 and abs(p[1]-214)<20: continue  # skip beige bg
          w=max(0,min(1,(L(p)-bL)/(iL-bL))); sw+=w;sx+=w*x
      o.append((sx/sw if sw else -1,sw))
  print(f,'INEG ref %.1f rep %.1f (ink %.0f/%.0f)  SUA ref %.1f rep %.1f'%(o[0][0],o[2][0],o[0][1],o[2][1],o[1][0],o[3][0]))
