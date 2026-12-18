#!/usr/bin/env python3
"""Compare the replica render with the reference, frame by frame.

usage: python3 -I compara.py <reference.mp4> <replica.mp4> <out_dir> [tag]

Both videos are decoded at the reference size (288x512) and fps (24).
Writes <out_dir>/metricas-<tag>.csv (frame, PSNR, SSIM, mean abs diff per pixel)
and prints the summary plus the worst 10 frames by SSIM.
"""
import csv, subprocess, sys
import numpy as np

W, H = 288, 512


def load(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps=24,scale={W}:{H}:flags=area",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float64)


def ssim(a, b):
    # luma SSIM with an 8x8 box window (fast, enough to rank frames)
    ya = a @ [0.299, 0.587, 0.114]
    yb = b @ [0.299, 0.587, 0.114]
    k = 8
    def box(x):
        h, w = x.shape[0] // k * k, x.shape[1] // k * k
        return x[:h, :w].reshape(h // k, k, w // k, k).mean((1, 3))
    mu_a, mu_b = box(ya), box(yb)
    va = box(ya * ya) - mu_a ** 2
    vb = box(yb * yb) - mu_b ** 2
    cov = box(ya * yb) - mu_a * mu_b
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    m = ((2 * mu_a * mu_b + c1) * (2 * cov + c2)) / ((mu_a ** 2 + mu_b ** 2 + c1) * (va + vb + c2))
    return float(m.mean())


def main():
    ref, rep, out = sys.argv[1], sys.argv[2], sys.argv[3]
    tag = sys.argv[4] if len(sys.argv) > 4 else "v1"
    A, B = load(ref), load(rep)
    n = min(len(A), len(B))
    rows = []
    for i in range(n):
        d = A[i] - B[i]
        mse = float((d ** 2).mean())
        psnr = 99.0 if mse == 0 else 10 * np.log10(255 ** 2 / mse)
        rows.append((i, round(psnr, 2), round(ssim(A[i], B[i]), 4), round(float(np.abs(d).mean()), 2)))
    with open(f"{out}/metricas-{tag}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["quadro", "psnr_db", "ssim", "dif_media"])
        w.writerows(rows)
    arr = np.array([r[1:] for r in rows])
    print(f"{tag}: quadros={n} (ref {len(A)}, replica {len(B)})")
    print(f"PSNR media {arr[:,0].mean():.2f} dB  min {arr[:,0].min():.2f}")
    print(f"SSIM media {arr[:,1].mean():.4f}  min {arr[:,1].min():.4f}")
    print(f"dif media {arr[:,2].mean():.2f}")
    worst = sorted(rows, key=lambda r: r[2])[:10]
    print("piores (SSIM):", " ".join(f"{r[0]}:{r[2]}" for r in worst))
    # per 10-frame stretch
    print("por trecho:", " ".join(f"{k}-{k+9}:{arr[k:k+10,1].mean():.3f}" for k in range(0, n, 10)))


if __name__ == "__main__":
    main()
