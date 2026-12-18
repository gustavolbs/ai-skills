"""Error per region on chosen frames: where the replica still differs most.

Usage: python3 -I regioes.py ref.npy quadros/ FRAME [FRAME...]
"""
import subprocess, sys
import numpy as np

ref = np.load(sys.argv[1]).astype(np.float32)
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{sys.argv[2]}/frame-%05d.png', '-f', 'rawvideo',
                      '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
rep = np.frombuffer(raw, np.uint8).reshape(-1, 512, 288, 3).astype(np.float32)
for f in map(int, sys.argv[3:]):
    e = ((ref[f] - rep[f]) ** 2).mean(2)
    tot = e.sum()
    bands = [(y, y + 16) for y in range(0, 512, 16)]
    share = sorted(((e[a:b].sum() / tot, a) for a, b in bands), reverse=True)[:6]
    psnr = 10 * np.log10(255 ** 2 / e.mean())
    print(f'q{f} PSNR {psnr:.2f}; rows with most error:', ', '.join(f'{a}-{a + 15}: {s:.0%}' for s, a in share))
