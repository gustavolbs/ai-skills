# usage: heat.py REPDIR OUT.pgm -> mean squared error per pixel over 120 frames (gray), plus row/col bands
import sys,subprocess
sys.path.insert(0,'.'); from px import *
acc=[0.0]*(W*H)
for f in range(1,121):
    r=load('../refq/%03d.png'%f); q=load('../%s/%03d.png'%(sys.argv[1],f))
    for i in range(W*H):
        j=3*i; acc[i]+=((r[j]-q[j])**2+(r[j+1]-q[j+1])**2+(r[j+2]-q[j+2])**2)/3
m=max(acc); open(sys.argv[2],'wb').write(b'P5 %d %d 255\n'%(W,H)+bytes(min(255,int(255*(v/m)**0.5)) for v in acc))
tot=sum(acc); rows=[sum(acc[y*W:(y+1)*W]) for y in range(H)]
bands=sorted(((sum(rows[y:y+16]),y) for y in range(0,H,16)),reverse=True)[:8]
print('row bands (y, %):',' '.join('%d:%.0f'%(y,100*v/tot) for v,y in bands))
