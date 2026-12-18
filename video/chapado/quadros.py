"""Quadros-chave do Chapado: "O cliente que sumiu" (Civitasly).
Uso: python3 quadros.py  (dentro de video/chapado). Saída: quadros/C1..C6.png e quadros/folha.png.
Precisa de google-chrome e ffmpeg."""
import base64, math, os, subprocess, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, '..', 'low-poly', 'exemplos', 'civitasly-marcos')
b64 = lambda f: base64.b64encode(open(os.path.join(FONTES, f), 'rb').read()).decode()
SERIF, SANS = b64('serif.woff2'), b64('sans600.woff2')

# Brand v2 do Civitasly (deedscope/packages/design-tokens): sem vermelho, rosa ou terracota.
FLO, ARD, SAL, PAP, CRE, OUR, TIN, NOI, PED = '#1F3A2E', '#425D54', '#DDEAE2', '#F7F4ED', '#F3F1EA', '#C6A77B', '#1D2623', '#101312', '#6B7A74'
PELE, CAB, PELE2 = '#B9805C', '#241A14', '#E2B48E'
W, H = 1080, 1920
JAN = (480, 900, 120, 213)  # a janela acesa: o alvo do mergulho (x, y, w, h), na proporção da tela


def tx(x, y, s, t, cor, fam='sans', an='start', ex=''):
    f = "'S'" if fam == 'serif' else "'D'"
    return f'<text x="{x}" y="{y}" font-family="{f}" font-size="{s}" fill="{cor}" text-anchor="{an}" {ex}>{t}</text>'


def legenda(partes):
    """Pílula escura com a frase inteira; a palavra em destaque vai em dourado. partes: [(texto, destaque)]."""
    spans = ''.join(f'<tspan fill="{OUR if d else PAP}">{t}</tspan>' for t, d in partes)
    return (f'<g class="pil"><rect x="0" y="1446" width="0" height="92" rx="46" fill="{TIN}"/>'
            f'<text x="540" y="1507" font-family="\'D\'" font-size="44" text-anchor="middle">{spans}</text></g>')


def pessoa(cx, cy, s=1, pele=PELE, cabelo=CAB, roupa=SAL, barba=True, humor='neutro'):
    """Busto de frente, redondo e simples. humor: neutro, preocupado, sorriso."""
    g = f'<g transform="translate({cx} {cy}) scale({s})">'
    g += f'<path d="M-110 190 Q-110 70 0 70 Q110 70 110 190Z" fill="{roupa}"/>'
    g += f'<rect x="-22" y="40" width="44" height="40" fill="{pele}"/>'
    g += f'<circle cx="0" cy="0" r="72" fill="{pele}"/>'
    g += f'<path d="M-74 -6 Q-78 -84 0 -84 Q78 -84 74 -6 Q60 -46 0 -50 Q-50 -48 -74 -6Z" fill="{cabelo}"/>'
    if barba:
        g += f'<path d="M-66 14 Q-60 76 0 78 Q60 76 66 14 Q40 40 0 40 Q-40 40 -66 14Z" fill="{cabelo}"/>'
    g += f'<circle cx="-26" cy="-4" r="7" fill="{TIN}"/><circle cx="26" cy="-4" r="7" fill="{TIN}"/>'
    if humor == 'preocupado':
        g += f'<path d="M-40 -30 L-14 -24 M40 -30 L14 -24" stroke="{cabelo}" stroke-width="7" stroke-linecap="round"/>'
        g += f'<path d="M-14 34 Q0 28 14 34" stroke="{PAP if barba else TIN}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    elif humor == 'sorriso':
        g += f'<path d="M-22 26 Q0 46 22 26" stroke="{PAP if barba else TIN}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    else:
        g += f'<path d="M-14 30 H14" stroke="{PAP if barba else TIN}" stroke-width="6" stroke-linecap="round"/>'
    return g + '</g>'


def cidade():
    s = f'<rect width="{W}" height="{H}" fill="{FLO}"/>'
    s += f'<circle cx="860" cy="430" r="96" fill="{OUR}"/>'
    for x, y, r in [(150, 400, 34), (196, 388, 44), (242, 404, 30), (620, 560, 28), (660, 548, 38)]:
        s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{CRE}"/>'
    s += f'<rect x="150" y="400" width="92" height="34" fill="{CRE}"/>'
    # prédios: (x, largura, topo, cor do prédio, cor das janelas)
    for x, w, top, cor, jc in [(-20, 200, 1020, SAL, FLO), (170, 170, 820, CRE, OUR), (330, 110, 1120, ARD, SAL),
                               (420, 240, 640, PAP, OUR), (650, 150, 960, SAL, FLO), (790, 160, 760, CRE, ARD), (940, 170, 1060, PAP, OUR)]:
        s += f'<rect x="{x}" y="{top}" width="{w}" height="{1520 - top}" fill="{cor}"/>'
        for j in range(int((1440 - top) // 90)):
            for i in range(int((w - 30) // 56)):
                s += f'<circle cx="{x + 38 + i * 56}" cy="{top + 60 + j * 90}" r="15" fill="{jc}"/>'
    s += f'<rect x="420" y="600" width="240" height="40" fill="{PAP}"/><rect x="520" y="560" width="8" height="40" fill="{TIN}"/>'
    x, y, w, h = JAN  # janela acesa, por cima das bolinhas
    s += f'<rect x="{x - 14}" y="{y - 14}" width="{w + 28}" height="{h + 28}" fill="{PAP}"/>'
    s += f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">{interior(tela_msg())}</svg>'
    s += f'<rect x="{x - 18}" y="{y + h + 10}" width="{w + 36}" height="14" fill="{TIN}"/>'
    s += f'<rect y="1520" width="{W}" height="400" fill="{CRE}"/><rect y="1520" width="{W}" height="16" fill="{PED}"/>'
    # porta e o aperto de mão na calçada
    s += f'<rect x="490" y="1360" width="100" height="160" fill="{TIN}"/>'
    s += pessoa(400, 1340, .55, roupa=FLO, humor='sorriso') + pessoa(690, 1340, .55, pele=PELE2, cabelo='#6B4A2E', roupa=OUR, barba=False, humor='sorriso')
    s += f'<rect x="470" y="1418" width="150" height="22" rx="11" fill="{PELE}"/>'
    return s


def interior(tela, humor='neutro', extra=''):
    s = f'<rect width="{W}" height="{H}" fill="{OUR}"/>'
    # calendário de parede: a segunda-feira passou
    s += f'<rect x="80" y="560" width="160" height="180" rx="10" fill="{PAP}"/><rect x="80" y="560" width="160" height="46" rx="10" fill="{FLO}"/>'
    s += tx(160, 690, 54, 'SEG', TIN, an='middle') + f'<path d="M104 630 L216 716 M216 630 L104 716" stroke="{FLO}" stroke-width="9" stroke-linecap="round"/>'
    s += extra
    s += tela
    s += pessoa(540, 1170, humor=humor)
    s += f'<rect y="1340" width="{W}" height="580" fill="{FLO}"/>'
    s += f'<path d="M430 1350 L460 1250 H620 L650 1350Z" fill="{TIN}"/>'
    s += f'<rect x="150" y="1270" width="56" height="70" rx="8" fill="{PAP}"/><path d="M206 1288 q26 0 26 22 q0 22 -26 22" stroke="{PAP}" stroke-width="10" fill="none"/>'
    s += f'<rect x="880" y="1270" width="80" height="70" fill="{TIN}"/>'
    for a in (-40, -10, 20, 45):
        s += f'<ellipse cx="{920 + 40 * math.sin(math.radians(a))}" cy="{1236 - 30 * math.cos(math.radians(a))}" rx="18" ry="46" transform="rotate({a} {920 + 40 * math.sin(math.radians(a))} {1236 - 30 * math.cos(math.radians(a))})" fill="{FLO}"/>'
    return s


def celular(conteudo, x=320, y=260, w=440, h=800):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="54" fill="{TIN}"/>'
            f'<rect x="{x + 16}" y="{y + 16}" width="{w - 32}" height="{h - 32}" rx="40" fill="{CRE}"/>'
            f'<rect x="{x + w / 2 - 50}" y="{y + 30}" width="100" height="22" rx="11" fill="{TIN}"/>' + conteudo)


def bolha(x, y, w, linhas, minha=True, rot=''):
    h = 30 + 40 * len(linhas) + (34 if rot else 0)
    cor, ct = (FLO, PAP) if minha else (PAP, TIN)
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="{cor}"/>'
    for i, l in enumerate(linhas):
        s += tx(x + 24, y + 52 + i * 40, 30, l, ct)
    if rot:
        s += tx(x + w - 22, y + h - 18, 22, rot, SAL if minha else ARD, an='end')
    return s


def cabeca_conversa(nome='Rafael'):
    return (f'<circle cx="400" cy="350" r="30" fill="{PELE2}"/>' + tx(446, 362, 32, nome, TIN)
            + f'<rect x="336" y="400" width="408" height="3" fill="{SAL}"/>')


def tela_msg():  # mensageiro genérico, sem resposta
    return celular(cabeca_conversa() + tx(540, 470, 22, 'SEXTA', ARD, an='middle', ex='letter-spacing="3"')
                   + bolha(360, 500, 360, ['Adorei o apê!', 'Te dou um retorno', 'na segunda.'], minha=False)
                   + tx(540, 760, 22, 'TERÇA', ARD, an='middle', ex='letter-spacing="3"')
                   + bolha(400, 790, 320, ['E aí, conseguiu', 'pensar?'], rot='lida'))


def tela_detalhe(y=260, h=800):
    return celular(cabeca_conversa() + tx(540, 470, 22, 'QUARTA', ARD, an='middle', ex='letter-spacing="3"')
                   + bolha(364, 500, 356, ['Medi a sala, e a', 'sua mesa cabe.', 'Quer que eu envie', 'uma foto com as', 'medidas?'], rot='enviada'), y=y, h=h)


def tela_agenda():
    """Tela provisória, desenhada. No vídeo entra o print real e atual do app."""
    c = tx(366, 350, 46, 'Agenda', TIN, 'serif')
    c += tx(366, 420, 22, 'ATRASADO', '#8B2A1F', ex='letter-spacing="3"')
    c += f'<rect x="352" y="440" width="376" height="190" rx="22" fill="{PAP}" stroke="{OUR}" stroke-width="4"/>'
    c += tx(376, 490, 32, 'Rafael Lima', TIN) + tx(376, 530, 24, 'Apto 301 · Centro', ARD)
    c += tx(376, 578, 22, 'Ficou em dúvida sobre', TIN) + tx(376, 608, 22, 'a mesa de jantar.', TIN)
    c += tx(366, 690, 22, 'HOJE', ARD, ex='letter-spacing="3"')
    for i, (n, q) in enumerate([('Ana Paiva', 'Casa 14 · Vila Nova'), ('Davi Rocha', 'Sobrado · Jardim Sul')]):
        y = 710 + i * 130
        c += f'<rect x="352" y="{y}" width="376" height="110" rx="22" fill="{PAP}"/>' + tx(376, y + 48, 28, n, TIN) + tx(376, y + 84, 22, q, ARD)
    return celular(c)


def tela_resposta():
    c = cabeca_conversa() + bolha(400, 470, 320, ['Medi a sala, e a', 'sua mesa cabe.'], rot='lida')
    c += bolha(360, 650, 340, ['Manda, sim!', 'Quero ver.'], minha=False)
    return c


def piso():  # a sala do apartamento: fita métrica e a mesa desenhada no chão
    s = f'<rect width="{W}" height="{H}" fill="{SAL}"/>'
    for y in range(0, H, 120):
        s += f'<rect y="{y}" width="{W}" height="4" fill="{PAP}" opacity=".7"/>'
    s += f'<rect x="230" y="1050" width="620" height="300" rx="20" fill="none" stroke="{FLO}" stroke-width="8" stroke-dasharray="30 22"/>'
    for x in (330, 540, 750):
        s += f'<rect x="{x - 45}" y="980" width="90" height="56" rx="12" fill="none" stroke="{FLO}" stroke-width="6" stroke-dasharray="16 12"/>'
        s += f'<rect x="{x - 45}" y="1364" width="90" height="56" rx="12" fill="none" stroke="{FLO}" stroke-width="6" stroke-dasharray="16 12"/>'
    s += f'<rect x="-10" y="1180" width="1100" height="56" fill="{OUR}"/>'
    for i, x in enumerate(range(10, 1080, 30)):
        s += f'<rect x="{x}" y="1180" width="4" height="{26 if i % 5 == 0 else 14}" fill="{TIN}"/>'
    s += tx(560, 1226, 26, '2,40 m', TIN, an='middle')
    s += f'<rect x="900" y="1140" width="140" height="136" rx="30" fill="{TIN}"/><circle cx="970" cy="1208" r="30" fill="{OUR}"/>'
    return s


def mergulho(esc):
    """A câmera no meio do caminho até a janela: a cidade em escala, com linhas de velocidade."""
    x, y, w, h = JAN
    cx, cy = x + w / 2, y + h / 2
    s = f'<g transform="translate(540 960) scale({esc}) translate({-cx} {-cy})">{cidade()}</g>'
    for k in range(14):
        a = 2 * math.pi * k / 14 + .2
        r0, r1 = 620, 1200
        s += f'<line x1="{540 + r0 * math.cos(a)}" y1="{960 + r0 * math.sin(a)}" x2="{540 + r1 * math.cos(a)}" y2="{960 + r1 * math.sin(a)}" stroke="{FLO}" stroke-width="7" opacity=".8"/>'
    return s


def svg(corpo):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{corpo}</svg>'


Q = {}
Q['C1'] = svg(cidade() + legenda([('O cliente ', 0), ('adorou', 1), (' o apartamento', 0)]))
Q['C2'] = svg(mergulho(4.2) + legenda([('e ', 0), ('desapareceu', 1), ('.', 0)]))
Q['C3'] = svg(interior(tela_msg(), 'preocupado') + legenda([('Ela só cobra uma ', 0), ('decisão', 1), ('.', 0)]))
Q['C4'] = svg(piso() + tela_detalhe(200, 740) + legenda([('Volte a um ', 0), ('detalhe', 1), (' da visita', 0)]))
Q['C5'] = svg(interior(tela_agenda()) + legenda([('Ele aparece em ', 0), ('primeiro lugar', 1)]))
Q['C6'] = svg(interior(celular(tela_resposta()), 'sorriso',
                       f'<circle cx="760" cy="270" r="70" fill="none" stroke="{PAP}" stroke-width="8"/><circle cx="760" cy="270" r="34" fill="{FLO}"/>'
                       f'<path d="M290 600 q-24 40 0 80 M260 580 q-36 60 0 120 M790 600 q24 40 0 80 M820 580 q36 60 0 120" stroke="{FLO}" stroke-width="7" fill="none" stroke-linecap="round"/>')
              + legenda([('Comece pela ', 0), ('dúvida', 1), ('.', 0)]))

CSS = (f"@font-face{{font-family:S;src:url(data:font/woff2;base64,{SERIF})}}"
       f"@font-face{{font-family:D;src:url(data:font/woff2;base64,{SANS})}}html,body{{margin:0}}")
# a pílula da legenda mede o texto depois que a fonte carrega
JS = ("<script>document.fonts.ready.then(()=>{for(const g of document.querySelectorAll('.pil')){"
      "const b=g.querySelector('text').getBBox(),r=g.querySelector('rect');"
      "r.setAttribute('x',b.x-40);r.setAttribute('width',b.width+80)}})</script>")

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
