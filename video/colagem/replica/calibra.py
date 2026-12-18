"""Per-letter horizontal offsets: template letter left edges minus replica ones, on settled frames.

Usage: python3 -I calibra.py ref.npy quadros/ > ajustes.json   (run after a render; offsets add to the old ones)
"""
import json, os, subprocess, sys
import numpy as np

ref = np.load(sys.argv[1]).astype(np.float32)
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{sys.argv[2]}/frame-%05d.png', '-f', 'rawvideo',
                      '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
rep = np.frombuffer(raw, np.uint8).reshape(-1, 512, 288, 3).astype(np.float32)
old = json.load(open('ajustes.json')) if os.path.exists('ajustes.json') else {}
dark = lambda a: a.mean(2) < 90
cream = lambda a: (a[..., 0] > 200) & (a[..., 1] > 190) & (a[..., 2] > 170)
orange = lambda a: (a[..., 0] > 200) & (a[..., 1] < 140) & (a[..., 2] < 90)
# key, text, frame, test, template rows, replica rows (cap band only, no accents)
LINES = [('SUA', 'SUA', 94, dark, (92, 151), 288), ('IMAGEM', 'IMAGEM', 94, dark, (155, 213), 288),
         ('INEGOCIAVEL', 'INEGOCIÁVEL', 94, cream, (271, 316), 288), ('FALTA', 'FALTA UMA', 0, dark, (285, 330), 288),
         ('IDENT', 'IDENTIDADE', 0, orange, (340, 376), 288), ('NORTE', 'NORT', 119, dark, (250, 320), 216)]


def runs(b):
    r, s = [], None
    for i, x in enumerate(list(b) + [False]):
        if x and s is None: s = i
        if not x and s is not None: r.append(s); s = None
    return r


out = dict(old)
for key, text, f, test, (y0, y1), x1 in LINES:
    A = runs(test(ref[f][y0:y1, :x1]).sum(0) > 0)
    # replica band: search the rows where the replica line actually sits (same height, any offset)
    best = max(range(-30, 31), key=lambda d: test(rep[f][max(0, y0 + d):y1 + d]).sum())
    B = runs(test(rep[f][y0 + best:y1 + best, :x1]).sum(0) > 0)
    idx = [i for i, ch in enumerate(text) if ch != ' ']
    if len(A) != len(idx) or len(B) != len(idx):
        print(f'{key}: runs {len(A)} tpl / {len(B)} rep for {len(idx)} letters, skipped', file=sys.stderr); continue
    for i, a, b in zip(idx, A, B):
        out[f'{key}{i}'] = round(old.get(f'{key}{i}', 0) + a - b, 1)
    print(f'{key}: line sits {-best:+d} px off vertically', file=sys.stderr)
json.dump(out, sys.stdout)
