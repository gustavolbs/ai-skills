"""Scene layer slide (entry from the right, exit to the left), measured on the corner marks.

Usage: python3 -I mede_cena.py ref.npy assets/   -> prints offsets, writes assets/marcas.png (study only)
"""
import subprocess, sys
import numpy as np

v = np.load(sys.argv[1]).astype(np.float32)
PL, PC = np.median(v[8:13], 0), np.median(v[102:105], 0)
INK = np.array([11, 9, 5], np.float32)
d = INK - PL
A = np.clip(((v[60] - PL) * d).sum(2) / (d * d).sum(2), 0, 1)
keep = np.zeros_like(A, bool)
for r0, r1 in ((64, 92), (370, 398)):
    for c0, c1 in ((8, 40), (248, 280)):
        keep[r0:r1, c0:c1] = True
A = A * keep
A[A < 0.08] = 0
rgba = np.dstack([np.broadcast_to(INK, A.shape + (3,)), A * 255])
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '288x512', '-i', '-',
                f'{sys.argv[2].rstrip("/")}/marcas.png'], input=np.rint(rgba).astype(np.uint8).tobytes(), check=True)


def offset(f, P, rows=(64, 92), cols=(0, 120)):
    """dx such that marks drawn at x+dx match frame f (left marks only, so the bust never interferes)."""
    T = v[f] - P
    best = None
    for dx in range(-160, 288):
        S = np.zeros_like(A)
        if dx > 0: S[:, dx:] = A[:, :288 - dx]
        elif dx == 0: S = A.copy()
        else: S[:, :dx] = A[:, -dx:]
        S[:, cols[1]:] = 0
        M = S[..., None] * (INK - P)
        m = M[rows[0]:rows[1]]; t = T[rows[0]:rows[1]]
        mm = (m * m).sum()
        a = float(np.clip((t * m).sum() / mm, 0, 1.2)) if mm > 0 else 0
        e = float(((t - a * m) ** 2).mean())
        if best is None or e < best[0]: best = (e, dx, round(a, 2))
    return best[1:]


print('B entry', [(f,) + offset(f, PL, cols=(0, 288)) for f in range(8, 20)])
print('C entry', [(f,) + offset(f, PC) for f in range(102, 112)])
print('A exit', [(f,) + offset(f, PC, cols=(0, 288)) for f in range(0, 8)])
print('B exit', [(f,) + offset(f, PL, cols=(0, 288)) for f in range(94, 102)])
