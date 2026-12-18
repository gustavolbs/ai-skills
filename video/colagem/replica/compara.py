"""Compare replica frames with the template, frame by frame.

Usage: python3 -I compara.py ref.npy quadros/|rep.mp4 metricas.csv lado-a-lado.png
Prints a summary and writes per-frame PSNR (RGB), SSIM (luma, 11x11 gaussian), mean abs diff and worst 16 px block.
"""
import subprocess, sys
import numpy as np

ref = np.load(sys.argv[1])
N, H, W, _ = ref.shape
src = sys.argv[2] if sys.argv[2].endswith('.mp4') else f'{sys.argv[2]}/frame-%05d.png'   # frames dir or encoded mp4
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', src,
                      '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
rep = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
assert len(rep) == N, f'replica has {len(rep)} frames, template has {N}'

g = np.exp(-0.5 * (np.arange(11) - 5) ** 2 / 1.5 ** 2); g /= g.sum()


def blur(x):
    x = np.apply_along_axis(lambda r: np.convolve(r, g, 'valid'), 1, x)
    return np.apply_along_axis(lambda c: np.convolve(c, g, 'valid'), 0, x)


def ssim(a, b):
    C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    ma, mb = blur(a), blur(b)
    va, vb, cov = blur(a * a) - ma ** 2, blur(b * b) - mb ** 2, blur(a * b) - ma * mb
    return float((((2 * ma * mb + C1) * (2 * cov + C2)) / ((ma ** 2 + mb ** 2 + C1) * (va + vb + C2))).mean())


luma = lambda x: x.astype(np.float64) @ [0.299, 0.587, 0.114]
rows = []
for i in range(N):
    a, b = ref[i].astype(np.float64), rep[i].astype(np.float64)
    mse = ((a - b) ** 2).mean()
    psnr = 99.0 if mse == 0 else 10 * np.log10(255 ** 2 / mse)
    d = np.abs(a - b).mean(2)
    blocks = d[:H // 16 * 16, :W // 16 * 16].reshape(H // 16, 16, W // 16, 16).mean((1, 3))
    by, bx = np.unravel_index(blocks.argmax(), blocks.shape)
    rows.append((i, psnr, ssim(luma(ref[i]), luma(rep[i])), d.mean(), bx * 16, by * 16, blocks.max()))

with open(sys.argv[3], 'w') as f:
    f.write('quadro,psnr_db,ssim,dif_media,pior_bloco_x,pior_bloco_y,pior_bloco_dif\n')
    for r in rows:
        f.write('%d,%.2f,%.4f,%.2f,%d,%d,%.1f\n' % r)

p = np.array([r[1] for r in rows]); s = np.array([r[2] for r in rows])
print(f'PSNR media {p.mean():.2f} dB  min {p.min():.2f} (q{p.argmin()})  SSIM media {s.mean():.4f} min {s.min():.4f} (q{s.argmin()})')
for name, a, b in [('A 0-7', 0, 8), ('B vazio 8-12', 8, 13), ('B letras 13-71', 13, 72), ('carimbo 72-95', 72, 96),
                   ('saida B 96-101', 96, 102), ('C 102-119', 102, 120)]:
    print(f'  {name:16s} PSNR {p[a:b].mean():6.2f}  SSIM {s[a:b].mean():.4f}  pior q{a + p[a:b].argmin()}')

# sheet: ref | replica | diff x4, for 8 frames (4 fixed, 4 worst)
pick = sorted(set([0, 60, 97, 119] + list(np.argsort(p)[:4])))[:8]
tiles = []
for i in pick:
    d = np.clip(np.abs(ref[i].astype(int) - rep[i].astype(int)) * 4, 0, 255).astype(np.uint8)
    tiles.append(np.concatenate([ref[i], rep[i], d], 1))
sheet = np.concatenate(tiles, 0)
h, w, _ = sheet.shape
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-i', '-',
                '-vf', 'scale=iw/2:-1', sys.argv[4]], input=sheet.tobytes(), check=True)
print('quadros na folha:', pick)
