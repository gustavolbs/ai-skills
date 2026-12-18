"""Condensado: gera os slides 1080x1350 de um projeto. Uso: python3 render.py <pasta-do-projeto>
A pasta tem conteudo.json, marca.css, fontes/ e as imagens. Saida: <pasta>/out/sN.png e folha.png."""
import html, json, os, re, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
P = os.path.abspath(sys.argv[1])
C = json.load(open(os.path.join(P, 'conteudo.json')))
e = html.escape
em = lambda t: re.sub(r'\*(.+?)\*', r'<em>\1</em>', e(t))  # *trecho* = acento
img = lambda s: f'<img class="img" src="{e(s["imagem"])}" style="object-position:{s.get("foco","50% 0")}">' if s.get('imagem') else ''
claro = {'erro', 'cta'}

def corpo(s):
    t = s['tipo']
    if t == 'capa':
        return f'{img(s)}<div class="bloco"><div class="pilula"><i></i>{e(C["handle"])}</div><h1 class="pesado">{e(s["titulo"])}</h1><p class="sub">{e(s["sub"])}</p></div>'
    if t == 'ponto':
        return f'<div class="bloco"><h2>{e(s["titulo"])}</h2><p>{e(s["texto"])}</p></div>{img(s)}'
    if t == 'erro':
        return '<div class="bloco"><h2 class="pesado">' + e(s['titulo']) + '</h2>' + ''.join(f'<p>{e(x)}</p>' for x in s['texto']) + '</div>'
    if t == 'tese':
        return f'<div class="bloco"><h2>{em(s["titulo"])}</h2><p>{e(s["texto"])}</p></div>'
    if t == 'cta':
        return f'<div class="bloco"><h2 class="pesado">{e(s["titulo"])}</h2></div>' + '<ul>' + ''.join(f'<li>{e(x)}</li>' for x in s['itens']) + f'</ul>{img(s)}'
    raise SystemExit(f'tipo desconhecido: {t}')

os.makedirs(os.path.join(P, 'out'), exist_ok=True)
base = open(os.path.join(AQUI, 'base.css')).read()
pngs = []
seta = '<i class="seta">\u2192</i>'  # a marca decide se aparece (base esconde)
for i, s in enumerate(C['slides'], 1):
    topo = f'<div class="topo"><span>{e(C["handle"])}</span><span>{e(C["marca"])}</span><span>{e(C["direito"])}</span></div>'
    doc = f'<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="marca.css"><style>{base}</style><div class="s {s["tipo"]}{" claro" if s["tipo"] in claro else ""}">{topo}{corpo(s)}{seta if i < len(C["slides"]) else ""}</div>'
    h = os.path.join(P, f'.s{i}.html'); open(h, 'w').write(doc)
    png = os.path.join(P, 'out', f's{i}.png'); pngs.append(png)
    subprocess.run([os.environ.get('CHROME','google-chrome'), '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                    '--window-size=1080,1350', '--virtual-time-budget=3000', f'--screenshot={png}', 'file://' + h],
                   check=True, capture_output=True)
    os.remove(h)
ins = sum([['-i', p] for p in pngs], [])
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', f'hstack=inputs={len(pngs)},scale=-1:540', os.path.join(P, 'out', 'folha.png')], check=True)
print('\n'.join(pngs))
