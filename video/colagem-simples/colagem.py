"""Sistema visual das colagens (modelos 31 e 32): monta uma tela 1080 x 1920 em HTML e tira o PNG com o Chrome.

Só biblioteca padrão. Fontes e recortes entram como data URL; o fundo das fotos sai no próprio Chrome (canvas).
Uso: from colagem import *; png('saida.png', tela(fundo, corpo)).
"""
import base64, os, subprocess, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
CHROME = os.environ.get('CHROME', 'google-chrome')

# Paleta do Civitasly (a mesma do vídeo low-poly aprovado): destaque, papel, escuro.
TERRA, CREME, VERDE = '#b4472a', '#f4ead6', '#1f4c39'
W, H = 1080, 1920


def _b64(caminho):
    return base64.b64encode(open(os.path.join(AQUI, caminho), 'rb').read()).decode()


def _mime(caminho):
    return {'.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf'}[os.path.splitext(caminho)[1]]


def _url(caminho):
    return f'data:{_mime(caminho)};base64,{_b64(caminho)}'


CSS = f"""
@font-face{{font-family:Grande;src:url({_url('fontes/Anton-Regular.ttf')})}}
@font-face{{font-family:Liga;font-style:italic;src:url({_url('fontes/InstrumentSerif-Italic.ttf')})}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;position:relative}}
.g{{position:absolute;left:96px;font-family:Grande;text-transform:uppercase;line-height:.9;white-space:nowrap}}
.l{{position:absolute;left:100px;font-family:Liga;font-style:italic;line-height:1;white-space:nowrap}}
.c{{position:absolute;font:700 30px 'DejaVu Sans Mono',monospace;letter-spacing:.12em;text-transform:uppercase;
   border:4px solid currentColor;padding:10px 22px 8px;white-space:nowrap}}
.b{{position:absolute}}
.r{{position:absolute}}
.h{{position:absolute;top:196px;font:600 24px 'DejaVu Sans Mono',monospace;letter-spacing:.14em;text-transform:uppercase}}
"""

# Tira o fundo da foto: estima a cor do fundo em cada linha pelas bordas e inunda a partir delas.
JS = r"""
function recorta(img, tol, cinza){
  const w=img.naturalWidth,h=img.naturalHeight,c=document.createElement('canvas');c.width=w;c.height=h;
  const x=c.getContext('2d');x.drawImage(img,0,0);const d=x.getImageData(0,0,w,h),p=d.data;
  const jaTemAlfa=p[3]<250;
  if(!jaTemAlfa){
    const k=Math.max(4,w*.02|0),L=[],R=[];
    for(let y=0;y<h;y++){let a=[0,0,0],b=[0,0,0];for(let i=0;i<k;i++){for(let j=0;j<3;j++){a[j]+=p[(y*w+i)*4+j];b[j]+=p[(y*w+w-1-i)*4+j]}}L.push(a.map(v=>v/k));R.push(b.map(v=>v/k))}
    const fundo=new Uint8Array(w*h),pilha=[],loc=+img.dataset.loc||0;
    const dist=(i,j)=>{let s=0;for(let c=0;c<3;c++){const v=p[i*4+c]-p[j*4+c];s+=v*v}return s};
    // Entra no fundo se parece com a cor da borda daquela linha, ou se muda pouco em relação ao vizinho de fundo (sombra e vinheta suaves).
    const parece=(i,de)=>{const y=i/w|0,t=(i%w)/(w-1);let s=0;for(let j=0;j<3;j++){const e=L[y][j]*(1-t)+R[y][j]*t,v=p[i*4+j]-e;s+=v*v}return s<tol*tol||(de>=0&&dist(i,de)<loc*loc)};
    for(let i=0;i<w;i++){pilha.push(i,-1,(h-1)*w+i,-1)}for(let y=0;y<h;y++){pilha.push(y*w,-1,y*w+w-1,-1)}
    while(pilha.length){const de=pilha.pop(),i=pilha.pop();if(fundo[i]||!parece(i,de))continue;fundo[i]=1;const y=i/w|0,q=i%w;
      if(q>0)pilha.push(i-1,i);if(q<w-1)pilha.push(i+1,i);if(y>0)pilha.push(i-w,i);if(y<h-1)pilha.push(i+w,i)}
    for(let i=0;i<w*h;i++){if(fundo[i]){p[i*4+3]=0;continue}const y=i/w|0,q=i%w;
      if((q>0&&fundo[i-1])||(q<w-1&&fundo[i+1])||(y>0&&fundo[i-w])||(y<h-1&&fundo[i+w]))p[i*4+3]=110}
  }
  if(cinza){for(let i=0;i<w*h;i++){const g=.3*p[i*4]+.59*p[i*4+1]+.11*p[i*4+2],v=Math.max(0,Math.min(255,(g-128)*1.15+128));p[i*4]=p[i*4+1]=p[i*4+2]=v}}
  let x0=w,y0=h,x1=0,y1=0;for(let y=0;y<h;y++)for(let q=0;q<w;q++)if(p[(y*w+q)*4+3]>20){if(q<x0)x0=q;if(q>x1)x1=q;if(y<y0)y0=y;if(y>y1)y1=y}
  x.putImageData(d,0,0);const o=document.createElement('canvas');o.width=x1-x0+1;o.height=y1-y0+1;
  o.getContext('2d').drawImage(c,x0,y0,o.width,o.height,0,0,o.width,o.height);return o;
}
// Texto grande nunca passa da margem direita (x = 984).
document.fonts.ready.then(()=>document.querySelectorAll('.g').forEach(e=>{const m=984-e.offsetLeft;let t=parseFloat(e.style.fontSize);while(e.scrollWidth>m&&t>40){t-=4;e.style.fontSize=t+'px'}}));
document.querySelectorAll('img.r').forEach(img=>{const f=()=>{const o=recorta(img,+img.dataset.tol||22,img.dataset.cinza!=='0');
  o.className='r';o.style.cssText=img.style.cssText;o.style.height='auto';img.replaceWith(o)};img.complete?f():img.onload=f});
"""


def moldura(cor, alfa=.22):
    """Linhas-guia e marcas de corte: iguais em todas as cenas."""
    s = f'<svg class="b" style="left:0;top:0" width="{W}" height="{H}"><g stroke="{cor}" fill="none" opacity="{alfa}" stroke-width="2">'
    s += f'<line x1="546" y1="0" x2="546" y2="{H}"/><line x1="0" y1="872" x2="{W}" y2="872"/></g>'
    s += f'<g stroke="{cor}" fill="none" stroke-width="3" opacity=".7">'
    for x, y, dx, dy in [(96, 290, 1, 1), (984, 290, -1, 1), (96, 1560, 1, -1), (984, 1560, -1, -1)]:
        s += f'<path d="M{x} {y + 34 * dy} L{x} {y} L{x + 34 * dx} {y}"/>'
    return s + '</g></svg>'


def grande(txt, y, tam, cor, x=96, extra=''):
    return f'<div class="g" style="top:{y}px;left:{x}px;font-size:{tam}px;color:{cor};{extra}">{txt}</div>'


def liga(txt, y, tam, cor, x=100):
    return f'<div class="l" style="top:{y}px;left:{x}px;font-size:{tam}px;color:{cor}">{txt}</div>'


def carimbo(txt, x, y, cor, giro=-4, tam=30):
    return f'<div class="c" style="left:{x}px;top:{y}px;color:{cor};font-size:{tam}px;transform:rotate({giro}deg)">{txt}</div>'


def bloco(x, y, w, h, cor):
    return f'<div class="b" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{cor}"></div>'


def recorte(arq, x, y, larg, giro=0, tol=30, loc=4, cinza=True, extra=''):
    """Foto recortada. tol: distância da cor da borda; loc: passo máximo entre vizinhos (come sombra suave)."""
    return (f'<img class="r" src="{_url("recortes/" + arq)}" data-tol="{tol}" data-loc="{loc}" data-cinza="{int(cinza)}" '
            f'style="left:{x}px;top:{y}px;width:{larg}px;transform:rotate({giro}deg);{extra}">')


def cabecalho(esq, dir, cor):
    return (f'<div class="h" style="left:96px;color:{cor}">{esq}</div>'
            f'<div class="h" style="right:96px;color:{cor}">{dir}</div>'
            f'<svg class="b" style="left:0;top:240px" width="{W}" height="4"><line x1="96" y1="2" x2="984" y2="2" stroke="{cor}" stroke-width="2" opacity=".5"/></svg>')


def tela(fundo, corpo, filtro=''):
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}body{{background:{fundo}}}</style></head>'
            f'<body><div style="position:absolute;inset:0;{filtro}">{corpo}</div><script>{JS}</script></body></html>')


def png(saida, html):
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as f:
        f.write(html)
    try:
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                        f'--window-size={W},{H}', '--virtual-time-budget=8000', f'--screenshot={os.path.abspath(saida)}',
                        'file://' + f.name], check=True, capture_output=True, timeout=120)
    finally:
        os.unlink(f.name)
    assert os.path.getsize(saida) > 10_000, f'PNG vazio: {saida}'
