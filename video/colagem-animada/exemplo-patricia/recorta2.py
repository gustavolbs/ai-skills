"""Two simple cutouts when the flood fill fails (gradient floor, shadow).
usage: recorta2.py escuro IN OUT.png LIMIAR      keep what is darker than LIMIAR, holes filled (0-255)
       recorta2.py caixa  IN OUT.png x0,y0,x1,y1  crop a rectangle (object that is a box)"""
import sys, subprocess, json
import numpy as np
from collections import deque
modo, src, dst, arg = sys.argv[1:5]
info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", src]))["streams"][0]
w, h = info["width"], info["height"]
a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]), np.uint8).reshape(h, w, 3).astype(float)
g = a @ np.array([0.299, 0.587, 0.114])
if modo == "escuro":
    claro = g >= float(arg); fora = np.zeros((h, w), bool)
    q = deque((y, x) for y in range(h) for x in (0, w - 1) if claro[y, x])
    q.extend((y, x) for x in range(w) for y in (0, h - 1) if claro[y, x])
    for y, x in q: fora[y, x] = True
    while q:
        y, x = q.popleft()
        for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= yy < h and 0 <= xx < w and claro[yy, xx] and not fora[yy, xx]:
                fora[yy, xx] = True; q.append((yy, xx))
    m = ~fora; assert m.any(), "nothing darker than threshold"
else:
    x0, y0, x1, y1 = map(int, arg.split(",")); m = np.zeros((h, w), bool); m[y0:y1, x0:x1] = True
ys, xs = np.where(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
res = np.dstack([g, g, g, m * 255.0])[y0:y1, x0:x1].clip(0, 255).astype(np.uint8)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{x1-x0}x{y1-y0}", "-i", "-", dst], input=res.tobytes(), check=True)
print(dst, x1 - x0, y1 - y0)
