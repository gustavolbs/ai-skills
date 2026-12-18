"""Cenas paradas da Colagem simples para "A boa notícia da Patrícia" (Civitasly).

Rodar dentro desta pasta: python3 cenas.py [n ...]. Saída: cenas/N.png e cenas/folha.png.
Precisa do Google Chrome (CHROME=caminho para trocar) e do ffmpeg (só para a folha).
Cada tela é o quadro já montado, no meio do "segurar", antes da saída.
"""
import os, subprocess, sys
from colagem import *

CENAS = {
    # 1. Ela alugou o apartamento vazio havia três meses.
    1: lambda: tela(TERRA, moldura(VERDE)
        + liga('a Patrícia finalmente', 330, 92, VERDE)
        + grande('alugou', 430, 300, VERDE)
        + liga('o apartamento vazio havia', 735, 72, CREME)
        + grande('3 meses.', 820, 250, CREME)
        + carimbo('alugado', 560, 1110, VERDE, giro=-5, tam=40)
        + recorte('chave.jpg', 740, 1060, 210, giro=24)),
    # 2. E contou para todo mundo.
    2: lambda: tela(CREME, moldura(VERDE)
        + liga('e contou para', 330, 92, TERRA)
        + grande('o proprietário,', 430, 190, VERDE)
        + grande('a sócia', 600, 190, VERDE)
        + grande('e o marido.', 770, 190, TERRA)
        + recorte('busto-barba.jpg', 110, 1100, 260)
        + recorte('busto-mulher.jpg', 410, 1060, 230, loc=2)
        + recorte('busto-bronze.jpg', 700, 1100, 240)),
    # 3. Só faltava contar para o computador.
    3: lambda: tela(VERDE, moldura(CREME)
        + liga('só faltava contar para o', 330, 92, CREME)
        + grande('computador.', 430, 270, TERRA)
        + recorte('computador.png', 560, 1000, 400, giro=-3)),
    # 4. E digitar, campo por campo, o que tinha dito em voz alta.
    4: lambda: tela(CREME, moldura(VERDE)
        + liga('e digitou,', 330, 92, VERDE)
        + grande('campo', 430, 260, VERDE)
        + grande('por campo.', 660, 260, TERRA)
        + campo('inquilino', 1010, 0.62) + campo('valor', 1150, 0.38) + campo('vencimento', 1290, 0.0)),
    # 5. Foi pensando nisso que o Civitasly aprendeu a ouvir.
    5: lambda: tela(TERRA, moldura(VERDE)
        + liga('foi aí que o Civitasly', 330, 92, VERDE)
        + grande('aprendeu', 430, 250, VERDE)
        + grande('a ouvir.', 660, 250, CREME)
        + carimbo('áudio &rarr; rascunho', 400, 990, CREME, giro=-4, tam=36)),
    # 6. Conte também para o Civitasly. De preferência, antes do jantar.
    6: lambda: tela(CREME, moldura(VERDE)
        + liga('conte também. de preferência,', 330, 80, VERDE)
        + grande('antes do', 430, 250, VERDE)
        + bloco(96, 680, 760, 250, TERRA)
        + grande('jantar.', 690, 250, CREME, x=120)
        + recorte('prato.jpg', 620, 1080, 330)
        + carimbo('@civitasly', 120, 1180, VERDE, giro=-4, tam=40)),
}


def campo(rotulo, y, cheio):
    """Rótulo mono e a tarja do campo: cheio = quanto da tarja já cresceu (0 = só a linha fina)."""
    larg = max(6, int(880 * cheio))
    return (f'<div class="h" style="left:100px;top:{y}px;color:{VERDE};font-size:30px">{rotulo}</div>'
            + bloco(100, y + 46, larg, 70, TERRA)
            + f'<svg class="b" style="left:100px;top:{y + 115}px" width="880" height="3"><line x1="0" y1="1" x2="880" y2="1" stroke="{VERDE}" stroke-width="2"/></svg>')


if __name__ == '__main__':
    os.makedirs('cenas', exist_ok=True)
    quais = [int(a) for a in sys.argv[1:]] or list(CENAS)
    for n in quais:
        png(f'cenas/{n}.png', CENAS[n]())
        print('ok', n)
    todos = sorted(CENAS)
    if all(os.path.exists(f'cenas/{n}.png') for n in todos):
        ent = sum([['-i', f'cenas/{n}.png'] for n in todos], [])
        f = ''.join(f'[{i}]scale=360:640[v{i}];' for i in range(len(todos)))
        f += ''.join(f'[v{i}]' for i in range(len(todos))) + f'hstack={len(todos)}'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-filter_complex', f, 'cenas/folha.png'], check=True)
        print('folha: cenas/folha.png')
