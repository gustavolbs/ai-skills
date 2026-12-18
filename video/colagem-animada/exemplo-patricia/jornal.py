"""Newspaper look for a cutout: gray levels stretched, then a 45-degree halftone screen.
usage: jornal.py IN.png OUT.png WIDTH [CELL] [INK] [PAPER]
WIDTH is the size on screen times 2 (the dots must survive the downscale). CELL in px (default 7).
Keeps the cutout alpha. INK/PAPER as hex, default 1c1c1a / f4f1ea (Civitasly tokens)."""
import sys, subprocess, json
import numpy as np
src, dst, W = sys.argv[1], sys.argv[2], int(sys.argv[3])
cel = float(sys.argv[4]) if len(sys.argv) > 4 else 7
hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)
tinta, papel = hexc(sys.argv[5] if len(sys.argv) > 5 else "1c1c1a"), hexc(sys.argv[6] if len(sys.argv) > 6 else "f4f1ea")
raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={W}:-2:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgba", "-"])
h = len(raw) // (W * 4); a = np.frombuffer(raw, np.uint8).reshape(h, W, 4).astype(float)
al = a[..., 3] / 255; g = a[..., :3] @ np.array([0.299, 0.587, 0.114])
lo, hi = np.percentile(g[al > 0.5], [3, 97]); g = ((g - lo) / max(hi - lo, 1)).clip(0, 1)
escuro = 1 - g
y, x = np.mgrid[0:h, 0:W].astype(float)
u, v = (x + y) / np.sqrt(2) / cel, (x - y) / np.sqrt(2) / cel
d = np.hypot(u - np.round(u), v - np.round(v))  # distance to the nearest dot centre, in cells
r = np.sqrt(escuro / np.pi)  # dot radius whose area matches the darkness
tinta_m = ((r - d) * cel * 1.5 + 0.5).clip(0, 1)  # soft 1 px edge
rgb = papel * (1 - tinta_m[..., None]) + tinta * tinta_m[..., None]
out = np.dstack([rgb, al * 255]).clip(0, 255).astype(np.uint8)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{h}", "-i", "-", dst], input=out.tobytes(), check=True)
print(dst, W, h)
