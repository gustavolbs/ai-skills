"""Fit per-letter entry curves (dy, vertical blur, opacity) against the template frames.

Usage: python3 -I mede_letras.py ref.npy > letras.json
Model per frame: plate + opacity * vblur(shift(alpha, dy), b) * (ink - plate).
Sprite alpha comes from the settled frame (94), so this is measurement only.
"""
import json, sys
import numpy as np

v = np.load(sys.argv[1]).astype(np.float32)
PLATE = np.median(v[8:13], 0)          # empty orange plate
FINAL = v[94]                          # every B letter settled
INK = {'k': np.array([11, 9, 5], np.float32), 'c': np.array([235, 226, 210], np.float32)}
# name, ink, rows of settled glyph, letter columns, frames to search
LINES = [
    ('SUA', 'k', (88, 152), [(18, 45), (49, 76), (80, 109)], range(12, 30)),
    ('IMAGEM', 'k', (151, 215), [(18, 28), (34, 78), (82, 111), (115, 143), (148, 171), (176, 220)], range(18, 34)),
    ('e', 'k', (224, 262), [(17, 40)], range(40, 50)),
    ('INEGOCIAVEL', 'c', (258, 318), [(18, 25), (30, 51), (57, 74), (78, 99), (104, 125), (130, 151),
                                     (154, 162), (166, 188), (192, 213), (218, 234), (239, 256)], range(46, 70)),
]
DYS = np.arange(-4, 46)
BLURS = [1, 3, 5, 9, 13, 17, 23]


def vblur(a, b):
    if b <= 1:
        return a
    k = np.ones(b, np.float32) / b
    return np.apply_along_axis(lambda c: np.convolve(c, k, mode='same'), 0, a)


out = {}
for name, ink, (y0, y1), cols, frames in LINES:
    inkc = INK[ink]
    for i, (x0, x1) in enumerate(cols):
        x0, x1 = x0 - 1, x1 + 2
        W0, W1 = y0 - 6, min(y1 + 50, 511)            # window: glyph rows plus room below
        P = PLATE[W0:W1, x0:x1]
        d = inkc - P
        den = (d * d).sum(2) + 1e-3
        A = np.clip(((FINAL[W0:W1, x0:x1] - P) * d).sum(2) / den, 0, 1)
        A[y1 - W0 + 1:] = 0                             # only the settled glyph
        curve = []
        for f in frames:
            T = v[f][W0:W1, x0:x1] - P
            best = None
            for b in BLURS:
                for dy in DYS:
                    S = np.roll(A, dy, 0)
                    if dy > 0: S[:dy] = 0
                    if dy < 0: S[dy:] = 0
                    S = vblur(S, b)
                    M = S[..., None] * d
                    mm = (M * M).sum()
                    a = float(np.clip((T * M).sum() / mm, 0, 1.2)) if mm > 0 else 0.0
                    e = float(((T - a * M) ** 2).mean())
                    if best is None or e < best[0]:
                        best = (e, int(dy), b, round(a, 2))
            curve.append([f, best[1], best[2], best[3], round(best[0], 1)])
        out[f'{name}{i}'] = curve
json.dump(out, sys.stdout, indent=0)
