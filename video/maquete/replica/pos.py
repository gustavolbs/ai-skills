#!/usr/bin/env python3
"""Uso: replica/pos.py '<cam json>' x,y[,h] ...  (pixels da referencia 540x960)
Projeta cada ponto da tela no plano y=h (padrao 0) e imprime (x,z) do mundo.
Mesma camera do motor: PerspectiveCamera fov vertical f, aspecto 9:16, lookAt a."""
import sys, json, math
C = json.loads(sys.argv[1]); A, E = math.radians(C['az']), math.radians(C['el']); a = C['a']
p = [a[0]+C['d']*math.sin(A)*math.cos(E), a[1]+C['d']*math.sin(E), a[2]+C['d']*math.cos(A)*math.cos(E)]
sub = lambda u, v: [u[i]-v[i] for i in range(3)]
cr = lambda u, v: [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
nm = lambda u: [c/math.sqrt(sum(k*k for k in u)) for c in u]
f = nm(sub(a, p)); r = nm(cr(f, [0, 1, 0])); u = cr(r, f); th = math.tan(math.radians(C.get('f', 22))/2)
def chao(px, py, h=0.0):
    nx, ny = px/540*2-1, 1-py/960*2
    d = [f[i]+r[i]*nx*th*9/16+u[i]*ny*th for i in range(3)]; t = (h-p[1])/d[1]
    return p[0]+t*d[0], p[2]+t*d[2]
if __name__ == '__main__':
    for s in sys.argv[2:]:
        v = [float(k) for k in s.split(',')]; x, z = chao(*v); print(f'{s:>14} -> x {x:6.2f}  z {z:6.2f}')
