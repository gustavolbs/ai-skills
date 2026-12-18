"""Recorta uma gravura de fundo claro: o papel ligado à borda vira transparente.

Uso: python3 recorta.py entrada.jpg saida.png [limiar=200] [largura=1400] [corte_embaixo=0] [so_o_maior=0] [engrosso=3]
corte_embaixo: fração da altura a descartar embaixo (legenda de prancha, "Fig. 25").
so_o_maior=1: apaga manchas soltas (assinatura do gravador), fica só a peça ligada ao centro.
O traço é engrossado 3 px antes de inundar, para o papel não vazar por fresta do contorno.
Só precisa de numpy e ffmpeg. O miolo branco do desenho (dentro do contorno) fica, como papel recortado.
"""
import subprocess, sys
import numpy as np

def le(caminho, largura, corte=0.0):
    p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                        '-of', 'csv=p=0', caminho], capture_output=True, text=True, check=True)
    w, h = map(int, p.stdout.strip().split(',')[:2])
    if w > largura:
        h, w = round(h * largura / w), largura
    # achata transparência sobre branco antes de virar cinza
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', caminho, '-f', 'lavfi', '-i', f'color=white:s={w}x{h}',
                          '-filter_complex', f'[0]scale={w}:{h},format=rgba[a];[1][a]overlay=shortest=1,format=gray',
                          '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True, check=True).stdout
    g = np.frombuffer(raw, np.uint8).reshape(h, w).copy()
    return g[:h - round(h * corte)] if corte else g

def cresce(m, k):
    for _ in range(k):
        n = m.copy()
        n[1:, :] |= m[:-1, :]; n[:-1, :] |= m[1:, :]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]
        m = n
    return m

def inunda(claro, m):
    while True:  # inundação a partir da semente, só por pixel permitido
        n = cresce(m, 1) & claro
        if (n == m).all():
            return m
        m = n

def fundo(g, limiar, k=3):
    papel = g >= limiar
    claro = papel & ~cresce(~papel, k)  # traço engrossado fecha as frestas
    m = np.zeros_like(claro)
    m[0, :], m[-1, :], m[:, 0], m[:, -1] = claro[0, :], claro[-1, :], claro[:, 0], claro[:, -1]
    return cresce(inunda(claro, m), k) & papel  # devolve ao fundo a faixa do engrosso

def main():
    ent, sai = sys.argv[1], sys.argv[2]
    limiar = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    g = le(ent, int(sys.argv[4]) if len(sys.argv) > 4 else 1400, float(sys.argv[5]) if len(sys.argv) > 5 else 0.0)
    bg = fundo(g, limiar, int(sys.argv[7]) if len(sys.argv) > 7 else 3)
    if len(sys.argv) > 6 and sys.argv[6] == '1':
        fg = ~bg
        ys, xs = np.nonzero(fg)
        i = np.argmin((ys - g.shape[0] / 2) ** 2 + (xs - g.shape[1] / 2) ** 2)
        semente = np.zeros_like(fg); semente[ys[i], xs[i]] = True
        bg = ~inunda(cresce(fg, 2), semente) | bg
    a = np.where(bg, 0, 255).astype(np.uint8)
    # borda de 1 px meio transparente, para o recorte não serrilhar
    viz = np.zeros_like(bg)
    viz[1:, :] |= bg[:-1, :]; viz[:-1, :] |= bg[1:, :]; viz[:, 1:] |= bg[:, :-1]; viz[:, :-1] |= bg[:, 1:]
    a[(a == 255) & viz] = 140
    ys, xs = np.nonzero(a)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgba = np.dstack([g, g, g, a])[y0:y1, x0:x1]
    h, w = rgba.shape[:2]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{w}x{h}', '-i', '-',
                    sai], input=np.ascontiguousarray(rgba).tobytes(), check=True)
    print(sai, f'{w}x{h}', f'fundo {bg.mean():.0%}')

if __name__ == '__main__':
    main()
