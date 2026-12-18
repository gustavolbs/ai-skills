"""Quadros-chave do Viagem: "A boa notícia da Patrícia" (Civitasly).
Uso: python3 quadros.py  (dentro de video/viagem). Saída: quadros/V1..V6.png e quadros/folha.png.
Precisa de google-chrome e ffmpeg."""
import base64, os, subprocess, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, '..', 'low-poly', 'exemplos', 'civitasly-marcos')
b64 = lambda f: base64.b64encode(open(os.path.join(FONTES, f), 'rb').read()).decode()
SERIF, SANS = b64('serif.woff2'), b64('sans600.woff2')

# Brand v2 do Civitasly (deedscope/packages/design-tokens): sem vermelho, rosa ou terracota.
FLO, ARD, SAL, PAP, CRE, OUR, TIN, NOI = '#1F3A2E', '#425D54', '#DDEAE2', '#F7F4ED', '#F3F1EA', '#C6A77B', '#1D2623', '#101312'
PELE, CAB = '#C98E68', '#2E211A'
W, H = 1080, 1920
PARADAS = ['PROPRIETÁRIO', 'SÓCIA', 'MARIDO', 'COMPUTADOR']


def tx(x, y, s, t, cor, fam='serif', an='start', ex=''):
    f = "'S'" if fam == 'serif' else "'D'"
    return f'<text x="{x}" y="{y}" font-family="{f}" font-size="{s}" fill="{cor}" text-anchor="{an}" {ex}>{t}</text>'


def barra(p, cor, fundo, final='COMPUTADOR', feito=None):
    """Barra de progresso do topo. p de 0 a 1; o carrinho marca o ponto."""
    x0, x1, y = 90, 990, 350
    xp = x0 + (x1 - x0) * p
    n = sum(1 for k in range(1, 5) if p >= k / 4 - 1e-6)
    s = tx(x0, 300, 24, 'A NOTÍCIA', cor, 'sans', ex='letter-spacing="4"')
    s += tx(x1, 300, 24, feito or f'{n} DE 4', cor, 'sans', 'end', 'letter-spacing="4"')
    s += f'<line x1="{x0}" y1="{y}" x2="{xp}" y2="{y}" stroke="{cor}" stroke-width="5"/>'
    s += f'<line x1="{xp}" y1="{y}" x2="{x1}" y2="{y}" stroke="{cor}" stroke-width="3" stroke-dasharray="10 12" opacity=".55"/>'
    for k, nome in enumerate(PARADAS[:3] + [final], 1):
        xs = x0 + (x1 - x0) * k / 4
        ok = p >= k / 4 - 1e-6
        s += f'<circle cx="{xs}" cy="{y}" r="11" fill="{cor if ok else fundo}" stroke="{cor}" stroke-width="4"/>'
        s += tx(xs, y + 52, 19, nome, cor, 'sans', 'end' if k == 4 else 'middle', f'letter-spacing="2" opacity="{1 if ok else .55}"')
    # carrinho na barra
    s += f'<g transform="translate({xp - 26} {y - 30})"><rect x="0" y="12" width="52" height="22" rx="8" fill="{OUR}"/><path d="M8 13 L16 0 H36 L44 13Z" fill="{OUR}"/><circle cx="13" cy="35" r="6" fill="{cor}"/><circle cx="40" cy="35" r="6" fill="{cor}"/></g>'
    return s


def titulo(l1, l2, cor=TIN, cor2=FLO, marca=OUR):
    """Duas linhas: a 1ª chapada, a 2ª sobre uma faixa de marca-texto."""
    s = tx(90, 560, 104, l1, cor)
    s += f'<rect class="mk" x="78" y="602" width="0" height="78" fill="{marca}"/>'
    s += tx(90, 668, 104, l2, cor2)
    return s


def mundo(ceu=PAP, sol=OUR, sol_y=930, arvores=True, estrelas=False):
    s = f'<rect width="{W}" height="{H}" fill="{ceu}"/>'
    if estrelas:
        for x, y in [(140, 820), (300, 760), (470, 880), (650, 790), (820, 860), (960, 770), (230, 960), (900, 980)]:
            s += f'<circle cx="{x}" cy="{y}" r="5" fill="{PAP}" opacity=".8"/>'
    if sol:
        s += f'<circle cx="790" cy="{sol_y}" r="190" fill="{sol}"/>'
    for i, x in enumerate(range(-20, 1120, 92)):  # moitas no horizonte
        s += f'<circle cx="{x}" cy="{1112 - (i % 2) * 14}" r="{58 + (i % 3) * 10}" fill="{SAL}"/>'
    s += f'<rect y="1110" width="{W}" height="185" fill="{FLO}"/>'
    if arvores:
        for i, x in enumerate([60, 330, 610, 900]):
            c = OUR if i % 2 else TIN
            s += f'<rect x="{x - 5}" y="1150" width="10" height="110" fill="{TIN}"/><circle cx="{x}" cy="1150" r="44" fill="{c}"/>'
    s += f'<rect y="1290" width="{W}" height="300" fill="{TIN}"/>'
    for x in range(-40, 1100, 190):  # faixa da estrada
        s += f'<rect x="{x}" y="1436" width="96" height="12" rx="3" fill="{PAP}"/>'
    s += f'<rect y="1590" width="{W}" height="330" fill="{FLO}"/>'
    s += f'<rect y="1650" width="{W}" height="8" fill="{ARD}"/>'
    for x in range(30, 1100, 140):
        s += f'<rect x="{x}" y="1620" width="12" height="150" fill="{ARD}"/>'
    return s


def patricia(cx, cy, r=46):
    """Cabeça de perfil, cabelo cacheado curto."""
    s = ''
    for dx, dy, rr in [(-30, -26, 26), (-6, -40, 26), (20, -34, 24), (-38, 2, 22), (-26, 22, 18)]:
        s += f'<circle cx="{cx + dx}" cy="{cy + dy}" r="{rr}" fill="{CAB}"/>'
    s += f'<circle cx="{cx + 4}" cy="{cy}" r="{r * .72}" fill="{PELE}"/>'
    s += f'<rect x="{cx - 20}" y="{cy + 26}" width="44" height="40" fill="{FLO}"/>'
    s += f'<circle cx="{cx + 20}" cy="{cy - 6}" r="4" fill="{TIN}"/>'
    return s


def carro(fumaca=True, placa='ALUGADO'):
    s = ''
    if fumaca:
        for x, y, r in [(120, 1430, 22), (82, 1416, 16), (52, 1428, 11)]:
            s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{SAL}" opacity=".85"/>'
    if placa:  # a notícia viaja amarrada no teto
        s += f'<line x1="330" y1="1150" x2="300" y2="1200" stroke="{TIN}" stroke-width="5"/><line x1="560" y1="1150" x2="590" y2="1200" stroke="{TIN}" stroke-width="5"/>'
        s += f'<rect x="300" y="1050" width="290" height="104" rx="10" fill="{FLO}"/>'
        s += tx(445, 1122, 52, placa, PAP, 'sans', 'middle', 'letter-spacing="4"')
    s += f'<path d="M210 1310 L290 1200 Q300 1190 320 1190 H600 Q622 1190 636 1206 L718 1310Z" fill="{PAP}"/>'
    s += f'<path d="M262 1300 L318 1222 H440 V1300Z" fill="{SAL}"/><path d="M462 1222 H596 L656 1300 H462Z" fill="{SAL}"/>'
    s += f'<clipPath id="jan"><path d="M462 1222 H596 L656 1300 H462Z"/></clipPath><g clip-path="url(#jan)">{patricia(560, 1262, 40)}</g>'
    s += f'<rect x="160" y="1296" width="620" height="170" rx="44" fill="{PAP}"/>'
    s += f'<rect x="160" y="1360" width="620" height="26" fill="{OUR}"/>'
    s += f'<rect x="748" y="1316" width="32" height="30" rx="8" fill="{OUR}"/><rect x="160" y="1316" width="24" height="30" rx="6" fill="{ARD}"/>'
    for x in (290, 640):
        s += f'<circle cx="{x}" cy="1470" r="64" fill="{NOI}"/><circle cx="{x}" cy="1470" r="24" fill="{PAP}"/>'
    return s


def balao(x, y, w, h, dentro, cor=PAP, ponta=(600, 1210)):
    px, py = ponta
    return (f'<path d="M{x + 60} {y + h} L{px} {py} L{x + 130} {y + h}Z" fill="{cor}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="34" fill="{cor}"/>' + dentro)


def fone(x, y, cor):  # ícone de telefone
    return f'<path transform="translate({x} {y}) rotate(-30)" d="M0 0 h30 v18 h-10 v34 h10 v18 h-30 q-14 0 -14 -14 v-42 q0 -14 14 -14Z" fill="{cor}"/>'


def onda(x, y, cor):  # áudio: barras de forma de onda
    s = f'<circle cx="{x + 24}" cy="{y}" r="24" fill="{FLO}"/><path d="M{x + 16} {y - 12} L{x + 36} {y} L{x + 16} {y + 12}Z" fill="{PAP}"/>'
    for i, h in enumerate([18, 40, 62, 34, 52, 24, 44, 66, 30, 48, 20, 36, 14]):
        s += f'<rect x="{x + 70 + i * 18}" y="{y - h / 2}" width="9" height="{h}" rx="4" fill="{cor}"/>'
    return s


def casa():
    s = f'<rect x="590" y="830" width="420" height="290" fill="{PAP}"/><path d="M560 840 L800 680 L1040 840Z" fill="{ARD}"/>'
    s += f'<rect x="640" y="900" width="210" height="150" fill="{OUR}"/>'
    s += f'<rect x="700" y="1000" width="90" height="12" fill="{TIN}"/>'  # mesa
    s += f'<circle cx="690" cy="968" r="22" fill="{TIN}"/><rect x="670" y="988" width="40" height="30" fill="{TIN}"/>'
    s += f'<circle cx="800" cy="968" r="22" fill="{TIN}"/><rect x="780" y="988" width="40" height="30" fill="{TIN}"/>'
    s += f'<rect x="900" y="960" width="70" height="160" fill="{FLO}"/>'
    return s


def monitor():
    s = f'<rect x="770" y="1080" width="24" height="40" fill="{TIN}"/><rect x="560" y="720" width="460" height="370" rx="22" fill="{TIN}"/>'
    s += f'<rect x="582" y="742" width="416" height="326" rx="8" fill="{PAP}"/>'
    for i, nome in enumerate(['Inquilino', 'Endereço', 'Valor', 'Vencimento']):
        y = 790 + i * 72
        s += tx(604, y, 22, nome, ARD, 'sans')
        s += f'<rect x="604" y="{y + 10}" width="372" height="36" rx="6" fill="none" stroke="{ARD}" stroke-width="3"/>'
    s += f'<rect x="616" y="808" width="4" height="28" fill="{TIN}"/>'  # cursor parado no 1º campo
    return s


def celular():
    """Tela provisória do assistente, desenhada. No vídeo entra o print real do app."""
    x, y, w, h = 690, 730, 300, 620
    s = f'<rect x="{x + 150}" y="{y + h - 10}" width="30" height="{1120 - y - h + 20}" fill="{TIN}"/>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="46" fill="{TIN}"/><rect x="{x + 14}" y="{y + 14}" width="{w - 28}" height="{h - 28}" rx="34" fill="{CRE}"/>'
    s += tx(x + 34, y + 84, 34, 'Assistente', TIN)
    s += f'<rect x="{x + 110}" y="{y + 116}" width="196" height="64" rx="22" fill="{FLO}"/>'
    for i, hh in enumerate([14, 30, 44, 24, 38, 18, 32, 12]):
        s += f'<rect x="{x + 172 + i * 15}" y="{y + 148 - hh / 2}" width="7" height="{hh}" rx="3" fill="{PAP}"/>'
    s += f'<circle cx="{x + 140}" cy="{y + 148}" r="14" fill="{PAP}"/>'
    s += f'<rect x="{x + 30}" y="{y + 206}" width="270" height="400" rx="20" fill="{PAP}" stroke="{SAL}" stroke-width="3"/>'
    s += tx(x + 50, y + 252, 26, 'Rascunho do aluguel', TIN)
    for i, (k, v) in enumerate([('Inquilino', 'Bruno Alves'), ('Imóvel', 'Apto 204 · Centro'), ('Valor', 'R$ 1.900,00'), ('Vence', 'todo dia 5')]):
        yy = y + 300 + i * 62
        s += tx(x + 50, yy, 17, k, ARD, 'sans') + tx(x + 50, yy + 26, 21, v, TIN, 'sans')
    s += f'<rect x="{x + 50}" y="{y + 540}" width="230" height="48" rx="24" fill="{FLO}"/>' + tx(x + 165, y + 572, 21, 'Confirmar', PAP, 'sans', 'middle')
    return s


def svg(corpo):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{corpo}</svg>'


Q = {}
Q['V1'] = svg(mundo() + carro() + titulo('A Patrícia alugou', 'o apartamento.') + barra(0, TIN, PAP))
Q['V2'] = svg(mundo() + carro() + balao(640, 880, 300, 150, fone(700, 950, FLO) + tx(800, 975, 34, '…', FLO, 'sans')) + titulo('Ligou para', 'o proprietário.') + barra(.25, TIN, PAP))
Q['V3'] = svg(mundo(ceu=SAL, sol_y=1010) + carro() + balao(600, 880, 400, 150, onda(630, 955, FLO), CRE) + titulo('Mandou um áudio', 'para a sócia.', marca=PAP) + barra(.5, TIN, SAL))
Q['V4'] = svg(mundo(ceu=NOI, sol=None, arvores=False, estrelas=True) + casa() + carro(fumaca=False) + titulo('No jantar,', 'contou ao marido.', cor=PAP) + barra(.75, PAP, NOI))
Q['V5'] = svg(mundo(sol=None, arvores=False) + monitor() + carro(fumaca=False) + titulo('Só faltava', 'o computador.') + barra(.93, TIN, PAP))
Q['V6'] = svg(mundo(sol=None, arvores=False) + celular() + carro() + titulo('Conte também', 'ao Civitasly.') + barra(1, TIN, PAP, final='CIVITASLY', feito='PRONTO'))

CSS = (f"@font-face{{font-family:S;src:url(data:font/woff2;base64,{SERIF})}}"
       f"@font-face{{font-family:D;src:url(data:font/woff2;base64,{SANS})}}html,body{{margin:0}}")
# a faixa de marca-texto mede o texto da 2ª linha depois que a fonte carrega
JS = "<script>document.fonts.ready.then(()=>{for(const r of document.querySelectorAll('.mk')){r.setAttribute('width',r.nextElementSibling.getBBox().width+24)}})</script>"

if __name__ == '__main__':
    out = os.path.join(AQUI, 'quadros')
    os.makedirs(out, exist_ok=True)
    for nome, s in Q.items():
        with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False) as f:
            f.write(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>{s}{JS}')
        subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                        f'--window-size={W},{H}', '--virtual-time-budget=1500', f'--screenshot={out}/{nome}.png', 'file://' + f.name],
                       check=True, capture_output=True)
        os.unlink(f.name)
    ins = sum([['-i', f'{out}/{n}.png'] for n in Q], [])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', f'hstack={len(Q)},scale=2160:-1', f'{out}/folha.png'], check=True)
    print('ok', out)
