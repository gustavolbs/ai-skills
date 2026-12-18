"""Quadros parados da Tela dividida (roteiro: O cliente que sumiu).

Uso: python3 gera.py <pasta com m4.jpg m9.jpg m14.jpg m22.jpg m33.jpg>
As fotos são quadros 1080x1920 da Marina (cena bruta HeyGen marina-cliente-parado, bucket civitasly-media).
Saída: q1.png ... q7.png e folha.png nesta pasta. Precisa de google-chrome e ffmpeg.
"""
import os, subprocess, sys, tempfile, html

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.abspath(os.path.join(AQUI, '../../../low-poly/exemplos/civitasly-marcos'))
MARINA = os.path.abspath(sys.argv[1])

FUNDO, CREME, OURO, CARD, BORDA = '#101312', '#F3F1EA', '#C6A77B', '#222624', '#39403C'
TITULO = 'O cliente<br>que sumiu'

CSS = f"""
@font-face{{font-family:S;src:url(file://{FONTES}/sans600.woff2)}}
@font-face{{font-family:Se;src:url(file://{FONTES}/serif.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;background:{FUNDO};font-family:S;color:{CREME};position:relative}}
.cima{{position:absolute;left:0;top:0;width:1080px;height:960px;overflow:hidden;
  background:radial-gradient(ellipse 70% 55% at 50% 60%,#1d2a22 0%,{FUNDO} 70%)}}
.baixo{{position:absolute;left:0;top:960px;width:1080px;height:960px;overflow:hidden}}
.baixo img{{position:absolute;width:1200px;left:-90px;top:-735px}}
.cheio img{{position:absolute;width:1300px;left:-150px;top:-390px}}
.titulo{{position:absolute;left:50%;transform:translateX(-50%);top:840px;background:{CREME};color:{FUNDO};
  font-size:40px;line-height:46px;text-align:center;padding:12px 30px;border-radius:16px;letter-spacing:-.01em;white-space:nowrap}}
.frase{{position:absolute;left:60px;width:900px;top:1430px;text-align:center}}
.frase span.b{{display:inline;background:rgba(16,19,18,.88);box-decoration-break:clone;-webkit-box-decoration-break:clone;
  padding:6px 18px;border-radius:14px;font-size:58px;line-height:84px;letter-spacing:-.02em}}
.o{{color:{OURO}}}
.chat{{position:absolute;left:150px;top:250px;width:780px;background:#F4F2EC;border-radius:40px;padding:28px 34px 34px;color:#1b1f1d}}
.topo{{display:flex;align-items:center;gap:18px;padding-bottom:20px;border-bottom:2px solid #e1ddd3;margin-bottom:22px}}
.av{{width:64px;height:64px;border-radius:50%;background:#c9b48f;color:#fff;font-size:30px;display:flex;align-items:center;justify-content:center}}
.nome{{font-size:34px}} .sub{{font-size:24px;color:#7b7f7c}}
.m{{max-width:560px;font-size:32px;line-height:42px;padding:16px 22px;border-radius:26px;margin:10px 0}}
.ele{{background:#fff}} .eu{{background:#dfe6dd;margin-left:auto}}
.h{{font-size:22px;color:#8a8e8b;margin-top:6px;text-align:right}} .ele .h{{text-align:left}}
.dia{{text-align:center;font-size:22px;color:#8a8e8b;margin:16px 0 4px}}
.app{{position:absolute;left:130px;top:250px;width:820px;background:#F2F2F0;border-radius:44px;padding:40px 40px 30px;color:#1b1f1d}}
.app h1{{font-family:Se;font-weight:400;font-size:84px;line-height:90px}}
.app .note{{font-size:26px;color:#b5402f}}
.lin{{display:flex;gap:22px;align-items:center;padding:24px 0;border-bottom:2px solid #e2e2de}}
.ic{{width:78px;height:78px;border-radius:50%;background:#e6efe9;display:flex;align-items:center;justify-content:center;font-size:34px;color:#0b7a55}}
.lt{{font-size:36px}} .ld{{font-size:26px;color:#6f7370}} .lv{{margin-left:auto;font-size:30px}}
.aviso{{position:absolute;right:20px;top:20px;font-size:20px;color:#8a8e8b;font-family:monospace}}
"""

def foto(n, cheio=False):
    return f'<div class="baixo{" cheio" if cheio else ""}"><img src="file://{MARINA}/m{n}.jpg"></div>'

def frase(t):
    return f'<div class="frase"><span class="b">{t}</span></div>'

def chat(msgs):
    corpo = ''
    for quem, txt, hora in msgs:
        if quem == 'dia':
            corpo += f'<div class="dia">{txt}</div>'
        else:
            corpo += f'<div class="m {quem}">{txt}<div class="h">{hora}</div></div>'
    return f'''<div class="chat"><div class="topo"><div class="av">R</div><div><div class="nome">Rodrigo</div>
    <div class="sub">visitou o apto 82</div></div></div>{corpo}</div>'''

PLANTA = f'''<svg style="position:absolute;left:140px;top:250px" width="800" height="520" viewBox="0 0 800 520">
 <g fill="none" stroke="{CREME}" stroke-width="6" stroke-linejoin="round">
  <path d="M470 470 H760 V40 H40 V470 H340"/>
  <path d="M340 470 A130 130 0 0 1 470 340" stroke-width="3" opacity=".6"/>
  <line x1="300" y1="40" x2="500" y2="40" stroke="#7fa7a0" stroke-width="10"/>
  <rect x="250" y="170" width="300" height="140" rx="10"/>
  <g stroke-width="4" opacity=".75"><rect x="280" y="130" width="60" height="30" rx="6"/><rect x="460" y="130" width="60" height="30" rx="6"/>
  <rect x="280" y="320" width="60" height="30" rx="6"/><rect x="460" y="320" width="60" height="30" rx="6"/></g>
 </g>
 <g stroke="{OURO}" stroke-width="4" fill="{OURO}">
  <line x1="40" y1="505" x2="340" y2="505"/><line x1="40" y1="492" x2="40" y2="518"/><line x1="340" y1="492" x2="340" y2="518"/>
  <line x1="250" y1="235" x2="550" y2="235"/><line x1="250" y1="222" x2="250" y2="248"/><line x1="550" y1="222" x2="550" y2="248"/>
 </g>
 <text x="400" y="110" text-anchor="middle" font-family="S" font-size="40" fill="{OURO}">1,60 m</text>
 <text x="190" y="494" text-anchor="middle" font-family="S" font-size="30" fill="{OURO}">3,20 m</text>
</svg>'''

AGENDA = f'''<div class="app"><div style="display:flex;align-items:baseline;gap:18px"><h1>Agenda</h1>
 <span class="note">1 atrasado</span></div>
 <div class="lin"><div class="ic">↻</div><div><div class="lt">Rodrigo</div><div class="ld">Follow-up · Lead · Visitou</div>
 <div class="note">Atrasado há 2 dias</div></div><div class="lv">09:00</div></div>
 <div class="lin"><div class="ic">⌂</div><div><div class="lt">Apto 301 · Centro</div><div class="ld">Visita</div></div><div class="lv">14:30</div></div>
 <div class="lin" style="border:0"><div class="ic">↻</div><div><div class="lt">Carla</div><div class="ld">Follow-up · Lead · Proposta</div></div><div class="lv">17:00</div></div>
</div><div class="aviso">tela desenhada: trocar pela captura real</div>'''

M1 = [('eu', 'Gostou do apartamento?', 'sex 18:40'), ('ele', 'Adorei! Te dou uma resposta na segunda.', 'sex 18:42')]
M2 = M1[1:] + [('dia', 'quarta', ''), ('eu', 'E aí, conseguiu pensar?', 'Visto 10:12')]
M4 = [('ele', 'Adorei! Te dou uma resposta na segunda.', 'sex 18:42'),
      ('eu', 'Medi a sala, e a sua mesa cabe. Quer que eu envie uma foto com as medidas?', '10:05')]

CENAS = [
    # (topo, foto, frase, cheio)
    (chat(M1), 4, 'O cliente adorou o apartamento e <span class="o">sumiu</span>.', False),
    (chat(M2), 9, 'Quase todo mundo envia a <span class="o">mesma</span> mensagem.', False),
    (PLANTA, 14, 'Volte a um <span class="o">detalhe</span> da visita.', False),
    (chat(M4), 22, 'Resolva uma dúvida <span class="o">real</span>.', False),
    (f'<div style="position:absolute;top:230px;width:1080px;text-align:center"><div style="font-size:340px;line-height:360px;color:{OURO};letter-spacing:-.04em">20</div>'
     f'<div style="font-size:54px">clientes ao mesmo tempo</div></div>', 9, 'Difícil lembrar o dia de <span class="o">cada um</span>.', False),
    (AGENDA, 14, 'O atrasado aparece em <span class="o">primeiro</span>.', False),
    ('', 33, 'Qual foi a última <span class="o">dúvida</span> dele?', True),
]

def pagina(topo, n, txt, cheio):
    if cheio:
        corpo = f'<div class="baixo cheio" style="top:0;height:1920px"><img src="file://{MARINA}/m{n}.jpg"></div>' + frase(txt)
    else:
        corpo = f'<div class="cima">{topo}<div class="titulo">{TITULO}</div></div>{foto(n)}{frase(txt)}'
    return f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><body>{corpo}</body>'

tmp = tempfile.mkdtemp()
saidas = []
for i, c in enumerate(CENAS, 1):
    h = os.path.join(tmp, f'q{i}.html'); open(h, 'w').write(pagina(*c))
    out = os.path.join(AQUI, f'q{i}.png'); saidas.append(out)
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                    '--force-device-scale-factor=1', '--window-size=1080,1920', f'--screenshot={out}', 'file://' + h],
                   check=True, capture_output=True)
ins = sum([['-i', s] for s in saidas], [])
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex',
                ''.join(f'[{i}]scale=360:640[s{i}];' for i in range(len(saidas))) +
                ''.join(f'[s{i}]' for i in range(len(saidas))) + f'hstack={len(saidas)}', os.path.join(AQUI, 'folha.png')], check=True)
print('ok', len(saidas))
