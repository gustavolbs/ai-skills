"""Extract study-only assets from the template frames (gitignored, never published).

Usage: python3 -I extrai.py ref.npy assets/
Writes: placa-creme.png, placa-laranja.png (temporal medians of empty frames),
disco.png (scene A disc + bust), busto.png (scene C bust), as RGBA cut against the plate.
"""
import subprocess, sys
import numpy as np

v = np.load(sys.argv[1]).astype(np.float32)
out = sys.argv[2].rstrip('/')


def png(name, a):
    a = np.clip(np.rint(a), 0, 255).astype(np.uint8)
    h, w, c = a.shape
    fmt = 'rgba' if c == 4 else 'rgb24'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', fmt, '-s', f'{w}x{h}',
                    '-i', '-', f'{out}/{name}'], input=a.tobytes(), check=True)


cream = np.median(v[102:105], 0)
orange = np.median(v[8:13], 0)
png('placa-creme.png', cream)
png('placa-laranja.png', orange)


def cut(f, y0, y1, x0, x1, plate, thr=10):
    crop = v[f][y0:y1, x0:x1]
    a = (np.abs(crop - plate[y0:y1, x0:x1]).sum(2) > thr) * 255.0
    return np.dstack([crop, a])


png('disco.png', cut(0, 86, 236, 18, 180, cream))      # placed at left 18, top 86
b = cut(119, 66, 190, 176, 276, cream); b[:92 - 66, 248 - 176:, 3] = 0   # drop the corner mark beside the head
png('busto.png', b)   # placed at left 176, top 66
print('ok')
