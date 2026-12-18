"""Fit scene C (conheca rise behind a clip line, NORTE letters, bust) and the stamp slam.

Usage: python3 -I mede_c.py ref.npy > cena_c.json   (measurement only)
"""
import json, sys
import numpy as np

v = np.load(sys.argv[1]).astype(np.float32)
CREAM = np.median(v[102:105], 0)
ORANGE_PLATE = np.median(v[8:13], 0)
TARJA_C = np.array([250, 87, 30], np.float32)
INK = np.array([11, 9, 5], np.float32)
TARJA_R = {108: 17, 109: 19, 110: 35, 111: 51, 112: 81, 113: 137, 114: 231, 115: 249, 116: 260, 117: 267}


def runs(b, o=0):
    r, s = [], None
    for i, x in enumerate(list(b) + [False]):
        if x and s is None: s = i
        if not x and s is not None: r.append((s + o, i - 1 + o)); s = None
    return r


def plate_c(f):
    P = CREAM.copy()
    r = TARJA_R.get(f, 272 if f > 117 else 0)
    if r: P[228:342, 15:r + 1] = TARJA_C
    return P


bust_mask = np.abs(v[119] - CREAM).sum(2) > 10
bust_mask[:, :176] = False; bust_mask[190:] = False; bust_mask[:66] = False


def alpha(final, P, ink):
    d = ink - P
    return np.clip(((final - P) * d).sum(2) / ((d * d).sum(2) + 1e-3), 0, 1)


def shift(A, dy):
    S = np.roll(A, dy, 0)
    if dy > 0: S[:dy] = 0
    if dy < 0: S[dy:] = 0
    return S


def vblur(a, b):
    if b <= 1: return a
    k = np.ones(b, np.float32) / b
    return np.apply_along_axis(lambda c: np.convolve(c, k, mode='same'), 0, a)


out = {}
# conheca: letters rise from below a fixed clip line, opacity 1
A0 = alpha(v[119], CREAM, INK); A0[bust_mask] = 0; A0[:130] = 0; A0[215:] = 0
cols = [c for c in runs(A0[130:215, 10:200].max(0) > 0.15, 10) if c[1] - c[0] >= 3]
out['conheca_cols'] = cols
W = ~bust_mask
best_clip = None
for clip in range(196, 216, 2):
    tot, curves = 0, {}
    for i, (x0, x1) in enumerate(cols):
        x0, x1 = x0 - 1, x1 + 2
        cur = []
        for f in range(104, 116):
            P = CREAM[120:230, x0:x1]; T = v[f][120:230, x0:x1]; w = W[120:230, x0:x1, None]
            best = None
            for dy in range(0, 80, 2):
                S = shift(A0[120:230, x0:x1], dy); S[clip - 120 + 1:] = 0
                M = P + S[..., None] * (INK - P)
                e = float((((T - M) ** 2) * w).mean())
                if best is None or e < best[0]: best = (e, dy)
            cur.append([f, best[1]]); tot += best[0]
        curves[f'conheca{i}'] = cur
    if best_clip is None or tot < best_clip[0]: best_clip = (tot, clip, curves)
out['conheca_clip'] = best_clip[1]; out.update(best_clip[2])

# NORTE letters on the growing tarja, same model as scene B letters
A1 = alpha(v[119], plate_c(119), INK); A1[:236] = 0; A1[342:] = 0
ncols = [c for c in runs(A1[236:342, 20:270].max(0) > 0.3, 20) if c[1] - c[0] >= 5]
out['NORTE_cols'] = ncols
for i, (x0, x1) in enumerate(ncols):
    x0, x1 = x0 - 1, x1 + 2
    cur = []
    for f in range(112, 120):
        P = plate_c(f)[230:420, x0:x1]; T = v[f][230:420, x0:x1] - P; d = INK - P
        A = A1[230:420, x0:x1]
        best = None
        for b in [1, 3, 5, 9, 13, 17, 23]:
            for dy in range(-4, 70, 2):
                M = vblur(shift(A, dy), b)[..., None] * d
                mm = (M * M).sum()
                a = float(np.clip((T * M).sum() / mm, 0, 1.2)) if mm > 0 else 0.0
                e = float(((T - a * M) ** 2).mean())
                if best is None or e < best[0]: best = (e, dy, b, round(a, 2))
        cur.append([f, best[1], best[2], best[3]])
    out[f'NORTE{i}'] = cur

# bust: opacity + scale about its center + dy
B = v[119][66:190, 176:276]; BA = bust_mask[66:190, 176:276].astype(np.float32)
cy, cx = 62, 50
yy, xx = np.mgrid[0:124, 0:100]
cur = []
for f in range(110, 119):
    T = v[f][66:190, 176:276]; P = CREAM[66:190, 176:276]
    best = None
    for s in np.arange(0.6, 1.41, 0.05):
        for dy in range(-12, 13, 3):
            sy = np.clip(np.rint((yy - cy - dy) / s + cy).astype(int), 0, 123)
            sx = np.clip(np.rint((xx - cx) / s + cx).astype(int), 0, 99)
            inside = (np.abs((yy - cy - dy) / s) <= cy) & (np.abs((xx - cx) / s) <= cx)
            Al = BA[sy, sx] * inside; C = B[sy, sx]
            M = Al[..., None] * (C - P); mm = (M * M).sum()
            a = float(np.clip(((T - P) * M).sum() / mm, 0, 1)) if mm > 0 else 0
            e = float(((T - P - a * M) ** 2).mean())
            if best is None or e < best[0]: best = (e, round(float(s), 2), dy, round(a, 2))
    cur.append([f, best[1], best[2], best[3]])
out['busto'] = cur

# stamp: scale + rotation about center + opacity, sprite from frame 80 against the orange plate
R0, R1, C0, C1 = 196, 286, 60, 270
Sp = v[80][R0:R1, C0:C1]; Pp = ORANGE_PLATE[R0:R1, C0:C1]
SA = (np.abs(Sp - Pp).sum(2) > 40).astype(np.float32); SA[:24] = 0; SA[64:] = 0   # stamp only: rows 220-259
cyy, cxx = 44, 101
yy, xx = np.mgrid[0:R1 - R0, 0:C1 - C0]
cur = []
for f in range(69, 81):
    T = v[f][R0:R1, C0:C1] - Pp
    best = None
    for s in np.arange(0.9, 1.81, 0.05):
        for th in np.radians(np.arange(-4, 4.1, 1)):
            for dx in (-4, 0, 4):
                Y, X = yy - cyy, xx - cxx - dx
                u = (np.cos(th) * X + np.sin(th) * Y) / s + cxx
                w_ = (-np.sin(th) * X + np.cos(th) * Y) / s + cyy
                ui = np.clip(np.rint(u).astype(int), 0, C1 - C0 - 1); wi = np.clip(np.rint(w_).astype(int), 0, R1 - R0 - 1)
                ok = (u >= 0) & (u < C1 - C0) & (w_ >= 0) & (w_ < R1 - R0)
                M = (SA[wi, ui] * ok)[..., None] * (Sp[wi, ui] - Pp)
                mm = (M * M).sum()
                a = float(np.clip((T * M).sum() / mm, 0, 1)) if mm > 0 else 0
                e = float(((T - a * M) ** 2).mean())
                if best is None or e < best[0]: best = (e, round(float(s), 2), round(float(np.degrees(th)), 1), dx, round(a, 2))
    cur.append([f] + list(best[1:]))
out['carimbo'] = cur
json.dump(out, sys.stdout)
