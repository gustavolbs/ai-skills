#!/usr/bin/env python3
"""Uso: scripts/render.py <cena.js> <saida/> <quadros: 1 30 60 | 1-210> [--fps 30] [--escala 540x960]
Renderiza quadros numa so abertura do Chromium headless (o de ~/.cache/ms-playwright).
<cena.js> define function filme(MQ) que devolve t=>S (S: cena, cam, legenda, etiquetas, fundo). Saida: <saida>/NNNN.png."""
import sys, glob, base64, pathlib, subprocess, re, tempfile
a = sys.argv[1:]; fps = 30; esc = '540x960'
if '--fps' in a: i = a.index('--fps'); fps = float(a[i+1]); del a[i:i+2]
if '--escala' in a: i = a.index('--escala'); esc = a[i+1]; del a[i:i+2]
cena, saida, Q = pathlib.Path(a[0]).resolve(), pathlib.Path(a[1]).resolve(), []
for x in a[2:]:
    if '-' in x: p, q = map(int, x.split('-')); Q += range(p, q+1)
    else: Q.append(int(x))
RAIZ = pathlib.Path(__file__).resolve().parent.parent; LP = (RAIZ/'../low-poly/motor').resolve()
CH = sorted(glob.glob(str(pathlib.Path.home()/'.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell')))[-1]
saida.mkdir(parents=True, exist_ok=True)
pag = f'''<!doctype html><meta charset="utf-8"><body><pre id=o></pre>
<script>window.FONTE="file://{LP}/fonte.ttf";window.monta=()=>[];window.DURVOZ=0</script>
<script src="file://{LP}/three.min.js"></script><script src="file://{LP}/mundo.js"></script>
<script src="file://{RAIZ}/motor/maquete.js"></script><script src="file://{cena}"></script>
<script>const o=document.getElementById('o');pronto.then(()=>{{try{{const f=filme(MQ);for(const n of {Q}){{const c=MQ.quadro(f((n-1)/{fps}));o.textContent+='Q'+n+' '+c.toDataURL('image/png')+'\\n'}}}}catch(e){{o.textContent+='FA'+'LHOU '+e.stack}}}})</script></body>'''
with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False) as f: f.write(pag); h = f.name
r = subprocess.run([CH, '--headless', '--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
    '--allow-file-access-from-files', '--virtual-time-budget=600000', '--dump-dom', 'file://'+h], capture_output=True, text=True, timeout=1800)
pathlib.Path(h).unlink()
if 'FALHOU' in r.stdout: sys.exit(r.stdout[r.stdout.index('FALHOU'):][:1500])
n = 0
for k, d in re.findall(r'Q(\d+) data:image/png;base64,([A-Za-z0-9+/=]+)', r.stdout):
    t = saida/f'_{k}.png'; t.write_bytes(base64.b64decode(d))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(t), '-vf', f'scale={esc}:flags=area', str(saida/f'{int(k):04d}.png')], check=True); t.unlink(); n += 1
print(n, 'quadros em', saida)
