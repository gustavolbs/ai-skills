"""Merge measured curves into curvas.js for rep.html.  Usage: python3 -I gera_curvas.py > curvas.js"""
import json

L = json.load(open('letras.json'))
C = json.load(open('cena_c.json'))
# conheca: two fitted column groups (c,o | n,h,e,c,a); letters rise behind a clip line, opacity 1
groups = {0: C['conheca0'], 1: C['conheca1']}
for i, g in enumerate([0, 0, 1, 1, 1, 1, 1]):
    L[f'conheca{i}'] = [[f, dy, 1, 1.0] for f, dy in groups[g]]
for i in range(4):
    L[f'NORTE{i}'] = C[f'NORTE{i}']
# E is still settling at the last frame, so its fit is relative to frame 119; values below are absolute
L['NORTE4'] = [[f, 0, 1, 0.0] for f in range(112, 118)] + [[118, 12, 3, 0.7], [119, 4, 1, 0.93], [120, 0, 1, 1.0]]
print('window.LETRAS=' + json.dumps(L) + ';')
print('window.AJUSTE=' + open('ajustes.json').read() + ';')
print('window.CONHECA_CLIP=%d;' % C['conheca_clip'])
print('window.BUSTO=' + json.dumps({f: [dy, a] for f, s, dy, a in C['busto']}) + ';')
print('window.CARIMBO=' + json.dumps({f: [s, a] for f, s, th, dx, a in C['carimbo'] if 72 <= f <= 76}) + ';')
