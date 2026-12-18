"""Cenas paradas da Colagem animada: o mesmo sistema da Colagem simples, mais cabeçalho, contador e recorte vivo.

Rodar dentro desta pasta: python3 cenas.py. Saída: cenas/N.png e cenas/folha.png.
Cada cena mostra um quadro do movimento; o nome diz qual.
"""
import os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'colagem-simples'))

from colagem import *

TOPO = 'civitasly &middot; aluguel por áudio'


def contar(n, borrao=0):
    """Tela do contador: 'a mesma notícia, contada N vezes'. Os bustos boiam; o computador entra no 4."""
    # Um ouvinte por vez: o proprietário, a sócia, o marido e, por último, o computador.
    ouvintes = [recorte('busto-barba.jpg', 100, 1130, 200, extra='margin-top:-14px'),
                recorte('busto-mulher.jpg', 330, 1090, 180, loc=2, extra='margin-top:10px'),
                recorte('busto-bronze.jpg', 540, 1130, 190, extra='margin-top:-6px'),
                recorte('computador.png', 760, 1160, 210, giro=-3)]
    rec = ''.join(ouvintes[:n])
    corpo = (moldura(CREME) + cabecalho(TOPO, '02 / 06', CREME)
             + liga('a mesma notícia, contada', 330, 92, CREME)
             + grande(f'{n} vez{"es" if n > 1 else ""}.', 430, 330, TERRA)
             + bloco(96, 760, int(888 * min(1, n / 4)), 14, TERRA)
             + liga('e o marido nem conhecia ninguém.', 810, 58, CREME) + rec)
    return tela(VERDE, corpo, filtro=f'filter:url(#b)' if borrao else '') + (
        f'<svg width="0" height="0"><filter id="b"><feGaussianBlur stdDeviation="{borrao} 0"/></filter></svg>' if borrao else '')


CENAS = {
    # 1. Abertura: cabeçalho e moldura fixos; texto e chave entram. Quadro com tudo montado.
    1: lambda: tela(TERRA, moldura(VERDE) + cabecalho(TOPO, '01 / 06', VERDE)
        + liga('a Patrícia finalmente', 330, 92, VERDE)
        + grande('alugou', 430, 300, VERDE)
        + liga('o apartamento vazio havia', 735, 72, CREME)
        + grande('3 meses.', 820, 250, CREME)
        + bloco(96, 1080, 560, 14, CREME)
        + recorte('chave.jpg', 740, 1060, 210, giro=24)),
    # 2. Contador no meio: "2 vezes", só dois bustos já firmaram.
    2: lambda: contar(2),
    # 3. Contador no fim: "4 vezes", o computador entrou por último.
    3: lambda: contar(4),
    # 4. Saída por desfoque de movimento (3 quadros), antes do corte para a próxima cor.
    4: lambda: contar(4, borrao=40),
}

if __name__ == '__main__':
    os.makedirs('cenas', exist_ok=True)
    for n in [int(a) for a in sys.argv[1:]] or list(CENAS):
        png(f'cenas/{n}.png', CENAS[n]())
        print('ok', n)
    todos = sorted(CENAS)
    ent = sum([['-i', f'cenas/{n}.png'] for n in todos], [])
    f = ''.join(f'[{i}]scale=360:640[v{i}];' for i in range(len(todos))) + ''.join(f'[v{i}]' for i in range(len(todos))) + f'hstack={len(todos)}'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-filter_complex', f, 'cenas/folha.png'], check=True)
    print('folha: cenas/folha.png')
