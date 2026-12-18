"""Cut a photo out of its plain background: flood fill from the border, then grayscale.
usage: recorta.py IN OUT.png [tol] [loc] [claro]  (tol: distance from border color; loc: max step between neighbors, eats soft gradients)  (needs ffmpeg and numpy)"""
import sys, subprocess, json
from collections import deque
import numpy as np
src, dst = sys.argv[1], sys.argv[2]; tol = float(sys.argv[3]) if len(sys.argv) > 3 else 30
loc = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", src]))["streams"][0]
w, h = info["width"], info["height"]
raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgba", "-"])
a = np.frombuffer(raw, np.uint8).reshape(h, w, 4).astype(np.int32)
rgb, alpha = a[..., :3], a[..., 3].copy()
border = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
bg = np.median(border, axis=0)
near = (np.abs(rgb - bg).sum(-1) < tol) | (alpha < 20)
out = np.zeros((h, w), bool); q = deque()
for x in range(w):
    for y in (0, h - 1):
        if near[y, x] and not out[y, x]: out[y, x] = True; q.append((y, x))
for y in range(h):
    for x in (0, w - 1):
        if near[y, x] and not out[y, x]: out[y, x] = True; q.append((y, x))
while q:
    y, x = q.popleft()
    for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
        if 0 <= yy < h and 0 <= xx < w and near[yy, xx] and not out[yy, xx] and np.abs(rgb[yy, xx] - rgb[y, x]).sum() < loc:
            out[yy, xx] = True; q.append((yy, xx))
g = (rgb @ np.array([0.299, 0.587, 0.114])).clip(0, 255)
claro = float(sys.argv[5]) if len(sys.argv) > 5 else 256  # optional: drop pixels lighter than this (pale floor)
res = np.dstack([g, g, g, np.where(out | (g > claro), 0, alpha)]).astype(np.uint8)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-i", "-", dst], input=res.tobytes(), check=True)
assert (res[..., 3] == 0).mean() > 0.05, "background not removed"
print(dst, w, h, "transparent %.0f%%" % (100 * (res[..., 3] == 0).mean()))
