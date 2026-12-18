import sys;sys.path.insert(0,'.')
from ink import *
# region: name, frame, x0,x1,y0,y1, ink rgb
R=[('SUA','095',15,120,88,154,(15,15,15)),('IMAGEM','095',15,230,152,216,(15,15,15)),('e','095',18,40,222,262,(15,15,15)),
   ('carimbo','095',85,248,214,262,(15,15,15)),('INEGOC','095',14,264,258,320,(236,227,218)),
   ('parece','002',15,235,250,281,(15,15,15)),('FALTA','002',15,240,282,333,(15,15,15)),('IDENT','002',15,240,334,383,(251,88,28)),
   ('conheca','120',15,200,148,210,(15,15,15)),('NORTE','120',25,262,236,340,(15,15,15)),('busto','120',200,275,70,150,(150,150,150))]
for n,f,x0,x1,y0,y1,ink in R:
    o=[]
    for d in ['refq','rq']:
        r=load('../%s/%s.png'%(d,f)); bg=px(r,x1-1 if n!='busto' else 5,y0+1) if False else None
        # background: mode-ish sample at left margin of frame
        bg=px(r,5,450) if n not in('NORTE',) else (250,87,27)
        bL,iL=L(bg),L(ink)
        sw=sx=sy=0
        for y in range(y0,y1):
            for x in range(x0,x1):
                w=max(0,min(1,(L(px(r,x,y))-bL)/(iL-bL))); sw+=w;sx+=w*x;sy+=w*y
        o.append((sx/sw,sy/sw,sw))
    print('%-8s dx %+.2f dy %+.2f ink %.3f'%(n,o[0][0]-o[1][0],o[0][1]-o[1][1],o[0][2]/o[1][2]))
