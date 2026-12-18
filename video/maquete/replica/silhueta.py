#!/usr/bin/env python3
"""Uso: replica/silhueta.py <quadro.png>  imprime o contorno da maquete (o que nao e fundo ciano) linha a linha.
Fundo = R<100, G>170, B>160. Saida: y xmin xmax (de 10 em 10 linhas) e os extremos."""
import sys, subprocess
W, H = 540, 960
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vf', f'scale={W}:{H},format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
fundo = lambda i: raw[i] < 100 and raw[i+1] > 170 and raw[i+2] > 160
L = {}
for y in range(H):
    xs = [x for x in range(W) if not fundo((y*W+x)*3)]
    if len(xs) > 3: L[y] = (xs[0], xs[-1], len(xs))
ys = sorted(L); print('topo', ys[0], 'base', ys[-1])
print('esq', min((v[0], y) for y, v in L.items()), 'dir', max((v[1], y) for y, v in L.items()))
for y in ys[::10]: print(y, *L[y])
