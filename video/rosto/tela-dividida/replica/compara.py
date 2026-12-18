"""Compara a réplica com o template quadro a quadro.

Uso: python3 compara.py TEMPLATE.mp4 REPLICA.mp4 SAIDA_DIR [rotulo]
Outro modelo: CORTE=380 REFEITOS=0-179 python3 compara.py ... (linha que separa cima e baixo; quadros refeitos).
Grava SAIDA_DIR/metricas-<rotulo>.csv (PSNR e SSIM por quadro, por região),
SAIDA_DIR/resumo-<rotulo>.json e SAIDA_DIR/piores-<rotulo>.png (template | réplica | diferença x4).
"""
import sys, os, json, subprocess
import numpy as np
from le import le

# Quadros refeitos no Raea; o resto da metade de cima vem do próprio template.
REFEITOS = {q for a, b in (p.split('-') for p in os.environ.get('REFEITOS', '0-57,185-191').split(','))
            for q in range(int(a), int(b) + 1)}
CORTE = int(os.environ.get('CORTE', 480))


def psnr(a, b):
    mse = np.mean((a.astype(np.float64) - b.astype(np.float64)) ** 2)
    return 99.0 if mse == 0 else 10 * np.log10(255.0 ** 2 / mse)


def caixa(x, k=7):
    # média em janela k x k por soma acumulada (SSIM com janela uniforme)
    c = np.pad(x, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def ssim(a, b):
    a = a.astype(np.float64) @ [0.299, 0.587, 0.114]
    b = b.astype(np.float64) @ [0.299, 0.587, 0.114]
    C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    ma, mb = caixa(a), caixa(b)
    va, vb, cab = caixa(a * a) - ma ** 2, caixa(b * b) - mb ** 2, caixa(a * b) - ma * mb
    return float(np.mean(((2 * ma * mb + C1) * (2 * cab + C2)) / ((ma ** 2 + mb ** 2 + C1) * (va + vb + C2))))


def main():
    tpl, rep, out = sys.argv[1:4]
    rot = sys.argv[4] if len(sys.argv) > 4 else 'v'
    os.makedirs(out, exist_ok=True)
    A = le(tpl)
    H, W = A.shape[1:3]
    B = le(rep, W, H)
    n = min(len(A), len(B))
    linhas, por = ['quadro,refeito,psnr_total,psnr_cima,psnr_baixo,ssim_cima,ssim_baixo'], []
    for i in range(n):
        a, b = A[i], B[i]
        r = dict(q=i, refeito=i in REFEITOS, pt=psnr(a, b), pc=psnr(a[:CORTE], b[:CORTE]), pb=psnr(a[CORTE:], b[CORTE:]),
                 sc=ssim(a[:CORTE], b[:CORTE]), sb=ssim(a[CORTE:], b[CORTE:]))
        por.append(r)
        linhas.append(f"{i},{int(r['refeito'])},{r['pt']:.2f},{r['pc']:.2f},{r['pb']:.2f},{r['sc']:.4f},{r['sb']:.4f}")
    open(f'{out}/metricas-{rot}.csv', 'w').write('\n'.join(linhas) + '\n')

    def media(chave, filtro=lambda r: True):
        v = [r[chave] for r in por if filtro(r)]
        return round(float(np.mean(v)), 4) if v else None

    piores = sorted(por, key=lambda r: r['pc'])[:4]
    resumo = dict(
        quadros_template=len(A), quadros_replica=len(B),
        psnr_total=media('pt'), psnr_cima=media('pc'), psnr_baixo=media('pb'),
        ssim_cima=media('sc'), ssim_baixo=media('sb'),
        refeitos_psnr_cima=media('pc', lambda r: r['refeito']), refeitos_ssim_cima=media('sc', lambda r: r['refeito']),
        copiados_psnr_cima=media('pc', lambda r: not r['refeito']), copiados_ssim_cima=media('sc', lambda r: not r['refeito']),
        piores_quadros_cima=[(r['q'], round(r['pc'], 2), round(r['sc'], 4)) for r in piores],
    )
    json.dump(resumo, open(f'{out}/resumo-{rot}.json', 'w'), indent=1)

    # folha dos piores quadros: template | réplica | diferença ampliada, só a metade de cima
    tiras = []
    for r in piores:
        a, b = A[r['q'], :CORTE], B[r['q'], :CORTE]
        d = np.clip(np.abs(a.astype(int) - b.astype(int)) * 4, 0, 255).astype(np.uint8)
        tiras.append(np.concatenate([a, b, d], 1))
    folha = np.concatenate(tiras, 0)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{folha.shape[1]}x{folha.shape[0]}',
                    '-i', '-', '-frames:v', '1', f'{out}/piores-{rot}.png'], input=folha.tobytes(), check=True)
    print(json.dumps(resumo, indent=1))


if __name__ == '__main__':
    main()
