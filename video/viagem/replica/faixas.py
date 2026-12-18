#!/usr/bin/env python3
"""Error per horizontal band: usage faixas.py ref.mp4 rep.mp4 -> mean abs diff per band and frame stretch."""
import sys, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__))
from compara import load
A, B = load(sys.argv[1]), load(sys.argv[2])
bands = [(0, 70, "topo"), (70, 100, "barra"), (100, 200, "titulo"), (200, 282, "ceu/sol"), (282, 306, "nuvens"),
         (306, 346, "faixa azul"), (346, 426, "estrada/van"), (426, 512, "cerca")]
n = min(len(A), len(B))
D = np.abs(A[:n] - B[:n]).mean(3)
print("faixa        " + " ".join(f"{k:>6}" for k in range(0, n, 20)) + "   total(px*dif)")
for y0, y1, nm in bands:
    vals = [D[k:k + 20, y0:y1].mean() for k in range(0, n, 20)]
    print(f"{nm:12} " + " ".join(f"{v:6.1f}" for v in vals) + f"   {D[:, y0:y1].sum() / n / 1e3:8.0f}k")
