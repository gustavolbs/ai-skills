"""WhatsApp pelo bridge local: envia texto/arquivo e le respostas do Gustavo.

Destino e token ficam fora do repo; nunca vao para log nem excecao.
"""
import json
import os
import re
import shutil
import sqlite3
import urllib.error
import urllib.request
from pathlib import Path

import registro

CONFIG = Path.home() / ".config" / "fila" / "whatsapp.json"
TOKEN_ARQ = Path.home() / "assistente" / "whatsapp-mcp" / "whatsapp-bridge" / "store" / ".bridge-token"
DB_PADRAO = Path.home() / "assistente" / "whatsapp-mcp" / "whatsapp-bridge" / "store" / "messages.db"
# o bridge só aceita media_path dentro do outbox (WHATSAPP_MEDIA_ROOTS não está definido)
OUTBOX = Path.home() / ".local" / "share" / "whatsapp-mcp" / "outbox"
PREFIXO = "[fila] "
CODIGO = re.compile(r"^\s*([CU]\d+)\s+(.+)$", re.I | re.S)
OKS = {"ok", "aprovo", "aprovado", "pode", "sim", "👍"}


def _destino() -> str:
    return json.loads(Path(CONFIG).read_text())["destino"]


def _token() -> str:
    return (os.environ.get("WHATSAPP_BRIDGE_TOKEN") or Path(TOKEN_ARQ).read_text()).strip()


def envia(texto: str, arquivo: Path | None = None) -> None:
    destino, token = _destino(), _token()
    dados = {"recipient": destino}
    if arquivo is not None:
        OUTBOX.mkdir(parents=True, exist_ok=True)
        copia = Path(shutil.copy2(arquivo, OUTBOX / Path(arquivo).name))
        dados["media_path"] = str(copia.resolve())
    dados["message"] = PREFIXO + texto
    base = os.environ.get("WHATSAPP_API_URL", "http://localhost:8080/api")
    req = urllib.request.Request(
        f"{base}/send", data=json.dumps(dados).encode(), method="POST",
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            status, corpo = r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        status, corpo = e.code, e.read().decode("utf-8", "replace")
    except (urllib.error.URLError, TimeoutError) as e:
        raise RuntimeError(f"WhatsApp bridge inacessível: {type(e).__name__}") from None
    ok = False
    if status == 200:
        try:
            ok = bool(json.loads(corpo).get("success"))
        except ValueError:
            pass
    if not ok:
        raise RuntimeError(f"WhatsApp bridge falhou (HTTP {status})")  # sem corpo: tem o número do destino


def respostas(eventos: list[dict]) -> list[dict]:
    db = os.environ.get("WHATSAPP_DB_PATH", str(DB_PADRAO))
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        linhas = con.execute(
            "select id, timestamp, content from messages where chat_jid = ? and is_from_me = 1 order by timestamp",
            (_destino(),)).fetchall()
    finally:
        con.close()
    out = []
    for msg_id, ts, conteudo in linhas:
        conteudo = conteudo or ""
        if conteudo.startswith(PREFIXO.strip()) or registro.ja_lida(eventos, msg_id):
            continue
        m = CODIGO.match(conteudo)
        if m:
            out.append({"msg": msg_id, "ts": ts, "codigo": m.group(1).upper(), "texto": m.group(2).strip()})
    return out


_SEM_EFEITO = re.compile("[\U0001F3FB-\U0001F3FF\uFE0F]")


def eh_ok(texto: str) -> bool:
    return _SEM_EFEITO.sub("", texto).strip().rstrip(".!?,; ").lower() in OKS
