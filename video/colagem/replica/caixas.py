"""Ink boxes of each text line, template vs replica, on settled frames (calibration step of the loop).

Usage: python3 -I caixas.py ref.npy quadros/
Prints per line: template box, replica box, and the left/top/size correction it implies.
"""
import subprocess, sys
import numpy as np

ref = np.load(sys.argv[1]).astype(np.float32)
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{sys.argv[2]}/frame-%05d.png', '-f', 'rawvideo',
                      '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
rep = np.frombuffer(raw, np.uint8).reshape(-1, 512, 288, 3).astype(np.float32)
CREAM, ORANGE = np.median(ref[102:105], 0), np.median(ref[8:13], 0)
# name, frame, plate, color test, row window, col window
LINES = [
    ('parece', 0, CREAM, 'dark', (240, 283), (0, 288)),
    ('FALTA', 0, CREAM, 'dark', (283, 333), (0, 288)),
    ('IDENT', 0, CREAM, 'orange', (333, 386), (0, 288)),
    ('SUA', 94, ORANGE, 'dark', (85, 153), (0, 288)),
    ('IMAGEM', 94, ORANGE, 'dark', (153, 216), (0, 288)),
    ('e', 94, ORANGE, 'dark', (218, 264), (0, 50)),
    ('INEG', 94, ORANGE, 'cream', (256, 322), (0, 288)),
    ('stamp', 94, ORANGE, 'dark', (216, 262), (60, 288)),
    ('conheca', 112, CREAM, 'dark', (120, 208), (0, 175)),
    ('NORTE', 117, None, 'dark', (236, 345), (25, 240)),
]


def mask(img, test):
    if test == 'dark': return img.mean(2) < 90
    if test == 'orange': return (img[..., 0] > 200) & (img[..., 1] < 140) & (img[..., 2] < 90)
    return (img[..., 0] > 200) & (img[..., 1] > 190) & (img[..., 2] > 170)


def box(m):
    r, c = np.where(m)
    return (r.min(), r.max(), c.min(), c.max()) if len(r) else None


for name, f, P, test, (y0, y1), (x0, x1) in LINES:
    a = box(mask(ref[f][y0:y1, x0:x1], test)); b = box(mask(rep[f][y0:y1, x0:x1], test))
    if not a or not b:
        print(name, 'missing', a, b); continue
    a = (a[0] + y0, a[1] + y0, a[2] + x0, a[3] + x0); b = (b[0] + y0, b[1] + y0, b[2] + x0, b[3] + x0)
    k = (a[3] - a[2] + 1) / (b[3] - b[2] + 1)
    print(f'{name:8s} tpl rows {a[0]}-{a[1]} cols {a[2]}-{a[3]} | rep rows {b[0]}-{b[1]} cols {b[2]}-{b[3]} '
          f'| dx {a[2] - b[2]:+d} dy {a[0] - b[0]:+d} width ratio {k:.3f} height ratio {(a[1] - a[0] + 1) / (b[1] - b[0] + 1):.3f}')
