import sys;sys.path.insert(0,'.')
from ink import *
def run(final,y0,y1,inkc,fr,ext=30):
    r=load('../'+__import__('os').environ.get('RQ','refq')+'/%03d.png'%final); bgc=px(r,5,450); bgL=L(bgc); inkL=L(inkc)
    cov=lambda p:max(0,min(1,(L(p)-bgL)/(inkL-bgL)))
    cols=[x for x in range(W) if sum(cov(px(r,x,y)) for y in range(y0,y1))>2]
    groups=[];
    for x in cols:
        if groups and x-groups[-1][1]<=1: groups[-1][1]=x
        else: groups.append([x,x])
    print('letters',groups)
    fin=[]
    for a,b in groups:
        ys=[y for y in range(y0,y1) if sum(cov(px(r,x,y)) for x in range(a,b+1))>(b-a+1)*.3]
        tot=sum(cov(px(r,x,y)) for x in range(a,b+1) for y in range(y0,y1+ext))
        fin.append((ys[0],tot))
    for f in fr:
        rr=load('../'+__import__('os').environ.get('RQ','refq')+'/%03d.png'%f);row=[]
        for (a,b),(top,tot) in zip(groups,fin):
            ys=[y for y in range(y0-5,y1+ext) if sum(cov(px(rr,x,y)) for x in range(a,b+1))>(b-a+1)*.3]
            t=sum(cov(px(rr,x,y)) for x in range(a,b+1) for y in range(y0-5,y1+ext))
            row.append('%3s/%.2f'%(ys[0]-top if ys else '-',t/tot))
        print(f,' '.join(row))
if __name__=='__main__':
    a=sys.argv; run(int(a[1]),int(a[2]),int(a[3]),tuple(map(int,a[4].split(','))),range(int(a[5]),int(a[6])))
