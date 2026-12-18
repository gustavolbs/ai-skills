#!/usr/bin/env python3
"""Uso: replica/ajusta.py <cena.js> <referencia.png> [iteracoes] [--cam az,el,d,ax,ay,az0,f]
Ajusta a camera da replica pelo contorno: maximiza a sobreposicao (IoU) entre o que nao e fundo
na referencia e na nossa versao. Busca por coordenadas, tudo dentro de uma abertura do Chromium.
Fundo = R<100, G>170, B>160 nas duas imagens. Imprime a melhor camera em JSON."""
import sys, glob, pathlib, subprocess, tempfile, re, json
a = [k for k in sys.argv[1:] if k != '--cor']; ini = None
if '--cam' in a: i = a.index('--cam'); ini = a[i+1]; del a[i:i+2]
cena, ref = pathlib.Path(a[0]).resolve(), pathlib.Path(a[1]).resolve(); it = int(a[2]) if len(a) > 2 else 60
RAIZ = pathlib.Path(__file__).resolve().parent.parent; LP = (RAIZ/'../low-poly/motor').resolve()
CH = sorted(glob.glob(str(pathlib.Path.home()/'.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell')))[-1]
c0 = json.loads(ini) if ini else {'az':22,'el':38,'d':44,'a':[.4,-1.6,0],'f':22}
pag = f'''<!doctype html><meta charset="utf-8"><body><pre id=o></pre>
<script>window.FONTE="file://{LP}/fonte.ttf";window.monta=()=>[];window.DURVOZ=0</script>
<script src="file://{LP}/three.min.js"></script><script src="file://{LP}/mundo.js"></script>
<script src="file://{RAIZ}/motor/maquete.js"></script><script src="file://{cena}"></script>
<script>const COR={1 if '--cor' in sys.argv else 0};const o=document.getElementById('o'),L=s=>o.textContent+=s+'\\n',w=135,h=240,pc=document.createElement('canvas');pc.width=w;pc.height=h;const px=pc.getContext('2d',{{willReadFrequently:true}});
const cor=img=>{{px.clearRect(0,0,w,h);px.drawImage(img,0,0,w,h);return px.getImageData(0,0,w,h).data}};
const masc=img=>{{px.clearRect(0,0,w,h);px.drawImage(img,0,0,w,h);const d=px.getImageData(0,0,w,h).data,m=new Uint8Array(w*h);for(let i=0;i<w*h;i++)m[i]=!(d[i*4]<100&&d[i*4+1]>170&&d[i*4+2]>160);return m}};
const im=new Image();im.onload=()=>pronto.then(()=>{{try{{const R=COR?cor(im):masc(im);let C={json.dumps(c0)};
const iou=c=>{{window.PARAM={{...(window.PARAM||{{}}),cam:c}};const q=MQ.quadro(filme(MQ)(0));if(COR){{const m=cor(q);let e=0;for(let i=0;i<m.length;i++)if(i%4<3)e+=Math.abs(m[i]-R[i]);return 1-e/(w*h*3*255)}}const m=masc(q);let a=0,b=0;for(let i=0;i<w*h;i++){{a+=m[i]&R[i];b+=m[i]|R[i]}}return a/b}};
let best=iou(C);L('inicio '+best.toFixed(4));const K=[['az',4],['el',3],['d',4],['f',2],['a0',.5],['a1',.5],['a2',.5]];
for(let k=0;k<{it};k++){{let mel=0;for(const[p,st0] of K){{const st=st0*Math.pow(.7,Math.floor(k/3));for(const sg of[1,-1]){{const c=JSON.parse(JSON.stringify(C));if(p[0]=='a'&&p.length==2)c.a[+p[1]]+=sg*st;else c[p]+=sg*st;const v=iou(c);if(v>best){{best=v;C=c;mel=1}}}}}}L('it '+k+' '+best.toFixed(4))}}
L('MELHOR '+JSON.stringify(C)+' iou '+best.toFixed(4))}}catch(e){{L('FA'+'LHOU '+e.stack)}}}});im.src="file://{ref}"</script></body>'''
with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False) as f: f.write(pag); hp = f.name
r = subprocess.run([CH, '--headless', '--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
    '--allow-file-access-from-files', '--virtual-time-budget=3600000', '--dump-dom', 'file://'+hp], capture_output=True, text=True, timeout=3600)
pathlib.Path(hp).unlink(); t = re.search(r'<pre id="o">(.*?)</pre>', r.stdout, re.S); print(t[1] if t else r.stdout[-2000:])
