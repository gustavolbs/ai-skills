#!/usr/bin/env python3
"""Uso: scripts/compara.py <nossos/> <referencia/> <metricas.csv> [--folha folha.png]
Compara quadro a quadro os NNNN.png que existem nas duas pastas: PSNR (dB) e SSIM (1 = igual).
Escreve o CSV, imprime media e o pior quadro, e (com --folha) monta referencia | nosso | diferenca do pior."""
import sys, pathlib, subprocess, re
a = sys.argv[1:]; folha = None
if '--folha' in a: i = a.index('--folha'); folha = a[i+1]; del a[i:i+2]
A, B, csv = pathlib.Path(a[0]), pathlib.Path(a[1]), pathlib.Path(a[2]); L = []
for f in sorted(A.glob('[0-9][0-9][0-9][0-9].png')):
    g = B/f.name
    if not g.exists(): continue
    e = subprocess.run(['ffmpeg', '-i', str(f), '-i', str(g), '-lavfi', '[0]format=rgb24,split[x][p];[1]format=rgb24,split[y][q];[x][y]psnr;[p][q]ssim', '-f', 'null', '-'], capture_output=True, text=True).stderr
    p = re.search(r'PSNR.*average:([\d.inf]+)', e)[1]; s = re.search(r'SSIM.*All:([\d.]+)', e)[1]
    L.append((int(f.stem), float(p), float(s)))
csv.parent.mkdir(parents=True, exist_ok=True)
csv.write_text('quadro,psnr_db,ssim\n' + ''.join(f'{n},{p:.2f},{s:.4f}\n' for n, p, s in L))
if not L: sys.exit('nenhum quadro em comum')
pior = min(L, key=lambda x: x[2])
print(f'{len(L)} quadros | PSNR medio {sum(x[1] for x in L)/len(L):.2f} dB | SSIM medio {sum(x[2] for x in L)/len(L):.4f} | pior: quadro {pior[0]} (SSIM {pior[2]:.4f})')
if folha:
    n = f'{pior[0]:04d}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(B/n), '-i', str(A/n), '-filter_complex', '[0]format=rgb24,split[r1][r2];[1]format=rgb24,split[o1][o2];[r1][o1]blend=all_mode=difference[d];[r2][o2]hstack[h];[h][d]hstack', folha], check=True)
