#!/usr/bin/env python3
"""Write fontes.gen.ts: the fonts in media/fontes as data URLs (Raea on a WSL UNC path mangles file URLs)."""
import base64, pathlib
d = pathlib.Path(__file__).parent
out = []
for name, f in [("INTER", "InterVariable.woff2"), ("JBM", "jetbrains-mono-400-normal.woff2")]:
    b = base64.b64encode((d / "media/fontes" / f).read_bytes()).decode()
    out.append(f'export const {name} = "data:font/woff2;base64,{b}";')
(d / "fontes.gen.ts").write_text("\n".join(out) + "\n")
