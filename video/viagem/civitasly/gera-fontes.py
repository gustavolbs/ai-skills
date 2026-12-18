#!/usr/bin/env python3
"""Write fontes.gen.ts: DM Sans 600 (OFL, brand font) as a data URL (Raea on a WSL UNC path mangles file URLs)."""
import base64, pathlib
d = pathlib.Path(__file__).parent
f = d / "../../low-poly/exemplos/civitasly-marcos/sans600.woff2"
b = base64.b64encode(f.read_bytes()).decode()
(d / "fontes.gen.ts").write_text(f'export const DMSANS = "data:font/woff2;base64,{b}";\n')
