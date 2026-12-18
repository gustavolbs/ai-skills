#!/usr/bin/env bash
# Uso: scripts/quadros.sh <pasta-do-exemplo> [indices...]   gera <pasta>/quadros/k<N>.png e <pasta>/quadros/folha.png
# Usa o Chromium headless que ja esta em ~/.cache/ms-playwright (nada a instalar). Um quadro por vez.
set -euo pipefail
cd "$(dirname "$0")/.."; RAIZ=$PWD; P=$(cd "$1" && pwd); shift
CH=$(ls -d ~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell | tail -1)
LP=$RAIZ/../low-poly/motor; mkdir -p "$P/quadros"
cat > "$P/_pagina.html" <<H
<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#000}canvas{display:none}img{display:block;width:1080px;height:1920px}</style><body>
<script>window.FONTE="file://$LP/fonte.ttf";window.monta=()=>[];window.DURVOZ=0</script>
<script src="file://$LP/three.min.js"></script><script src="file://$LP/mundo.js"></script>
<script src="file://$RAIZ/motor/maquete.js"></script><script src="cenas.js"></script>
<script>pronto.then(()=>{const k=+new URLSearchParams(location.search).get('k'),K=cenas(MQ),c=MQ.quadro(K[k-1]),i=new Image();i.src=c.toDataURL('image/png');document.body.appendChild(i)}).catch(e=>document.body.innerText='ERRO '+e)</script></body>
H
N=$(grep -c '^{const s=' "$P/cenas.js"); IDX=${*:-$(seq 1 $N)}
for k in $IDX; do
  timeout 300 "$CH" --headless --no-sandbox --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --allow-file-access-from-files \
    --hide-scrollbars --window-size=1080,1920 --virtual-time-budget=60000 --screenshot="$P/quadros/k$k.png" "file://$P/_pagina.html?k=$k&ss=.1" 2>/dev/null
  echo "k$k ok"
done
[ $(ls "$P"/quadros/k*.png | wc -l) -gt 1 ] && ffmpeg -v error -y $(for f in "$P"/quadros/k*.png; do echo -i "$f"; done) -filter_complex "$(n=0; for f in "$P"/quadros/k*.png; do printf '[%d]scale=360:640[v%d];' $n $n; n=$((n+1)); done; for i in $(seq 0 $((n-1))); do printf '[v%d]' $i; done; echo "hstack=inputs=$n")" "$P/quadros/folha.png"
rm -f "$P/_pagina.html"; echo "$P/quadros/folha.png"
