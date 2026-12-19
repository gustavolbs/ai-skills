#!/usr/bin/env python3
"""Cria um RASCUNHO no Postiz (Instagram + TikTok) a partir de um pacote da fabrica.

Uso: python publicacao/rascunho.py <pasta-do-pacote> --marca civitasly|urbanify
         [--peca reel|carrossel] [--publico] [--agendar] [--de-novo] [--quando AAAA-MM-DDTHH:MM-03:00]
Por padrao cria RASCUNHO (type "draft"). Reel sai como teste (is_trial_reel); --publico desliga.
--agendar troca para type "schedule": agendar e publicar no horario de --quando.
"""
import argparse
import json
import mimetypes
import os
import re
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

ENV = Path.home() / "postiz" / "api.env"
CONTAS = Path(__file__).with_name("contas.json")
BASE = "http://127.0.0.1:4007/api/public/v1"  # local: o Cloudflare do túnel bloqueia o User-Agent Python-urllib (erro 1010)
MAX_INSTAGRAM, MAX_TIKTOK = 2200, 150


def le_chave(env: Path) -> str:
    texto = env.read_text() if env.exists() else ""
    m = re.search(r"^(?:export\s+)?POSTIZ_API_KEY=(.+)$", texto, re.M)
    if not m or not m.group(1).strip().strip("'\""):
        raise SystemExit(f"POSTIZ_API_KEY nao encontrada em {env}")
    return m.group(1).strip().strip("'\"")


def _le(pasta: Path, nome: str, obrigatorio=True):
    arq = pasta / nome
    if not arq.exists():
        if obrigatorio:
            raise SystemExit(f"Falta {arq}")
        return None
    return arq.read_text().strip()


def le_pacote(pasta: Path, peca: str | None = None) -> dict:
    pasta = Path(pasta)
    reels = sorted((pasta / "reel").glob("*.mp4"))
    # sort numerico: s10 depois de s2
    slides = sorted((pasta / "carrossel").glob("s*.png"), key=lambda p: int(re.sub(r"\D", "", p.stem) or 0))
    # um pacote pode ter as duas pecas (ex.: urbanify-buraco); Reel e o padrao
    tipo = peca or ("reel" if reels else "carrossel")
    if tipo == "reel" and len(reels) > 1:
        raise SystemExit("Mais de um mp4 em reel/: deixe so o aprovado. Achei: " + ", ".join(p.name for p in reels))
    midia = reels if tipo == "reel" else slides
    if not midia:
        raise SystemExit(f"Nenhuma midia de {tipo} em {pasta}")
    legenda = _le(pasta, f"legenda-{tipo}.txt")
    if len(legenda) > MAX_INSTAGRAM:
        raise SystemExit(f"Legenda do Instagram tem {len(legenda)} caracteres (maximo {MAX_INSTAGRAM})")
    tiktok = _le(pasta, "legenda-tiktok.txt", obrigatorio=tipo == "reel")
    if tiktok is not None and len(tiktok) > MAX_TIKTOK:
        raise SystemExit(f"legenda-tiktok.txt tem {len(tiktok)} caracteres (maximo {MAX_TIKTOK})")
    alt = (_le(pasta, "alt-carrossel.txt", obrigatorio=False) or "").splitlines() if tipo == "carrossel" else []
    return {"tipo": tipo, "midia": midia, "legenda": legenda, "tiktok": tiktok, "alt": alt}


def monta_post(pacote: dict, contas: dict, media: list[dict], teste: bool, quando: str, ia: bool = True, tipo: str = "draft") -> dict:
    """contas: {"instagram": id, "tiktok": id ou None}; media: [{"id","path"}] ja enviados."""
    posts = []
    if contas.get("instagram"):
        imagens = [dict(m, alt=a) if a else dict(m) for m, a in zip(media, pacote["alt"] + [""] * len(media))] \
            if pacote["tipo"] == "carrossel" else media
        posts.append({
            "integration": {"id": contas["instagram"]},
            "value": [{"content": pacote["legenda"], "image": imagens}],
            "settings": {"__type": "instagram-standalone", "post_type": "post", "is_trial_reel": teste and pacote["tipo"] == "reel",
                         "made_with_ai": ia},
        })
    if contas.get("tiktok") and pacote["tipo"] == "reel":
        posts.append({
            "integration": {"id": contas["tiktok"]},
            "value": [{"content": pacote["tiktok"], "image": media}],
            "settings": {
                "__type": "tiktok", "privacy_level": "SELF_ONLY",
                "duet": False, "stitch": False, "comment": True, "autoAddMusic": "no",
                "brand_content_toggle": False, "brand_organic_toggle": False,
                "video_made_with_ai": ia, "content_posting_method": "DIRECT_POST",
            },
        })
    return {"type": tipo, "date": quando, "shortLink": False, "tags": [], "posts": posts}


def chama(caminho: str, chave: str, corpo=None, headers=None, timeout=30):
    req = urllib.request.Request(
        os.environ.get("POSTIZ_URL", BASE) + caminho, data=corpo,
        headers={"Authorization": chave, **(headers or {})}, method="POST" if corpo is not None else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        # so status e corpo: a chave nunca entra na mensagem
        raise SystemExit(f"Postiz {caminho}: HTTP {e.code} {e.read().decode(errors='replace')[:500]}")
    except urllib.error.URLError as e:
        raise SystemExit(f"Postiz {caminho}: sem rede ({e.reason})")


def sobe(arquivo: Path, chave: str) -> dict:
    lim = uuid.uuid4().hex
    tipo = mimetypes.guess_type(arquivo.name)[0] or "application/octet-stream"
    corpo = (f'--{lim}\r\nContent-Disposition: form-data; name="file"; filename="{arquivo.name}"\r\n'
             f"Content-Type: {tipo}\r\n\r\n").encode() + arquivo.read_bytes() + f"\r\n--{lim}--\r\n".encode()
    r = chama("/upload", chave, corpo, {"Content-Type": f"multipart/form-data; boundary={lim}"}, timeout=60)
    return {"id": r["id"], "path": r["path"]}


def acha_conta(integracoes: list, nome: str, provedor: str):
    for i in integracoes:
        if i.get("identifier") == provedor and not i.get("disabled") and nome in (i.get("profile"), i.get("name")):
            return i["id"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pasta", type=Path)
    ap.add_argument("--marca", required=True, choices=sorted(json.loads(CONTAS.read_text())))
    ap.add_argument("--peca", choices=["reel", "carrossel"])
    ap.add_argument("--publico", action="store_true", help="Reel publico (padrao: Reel de teste, is_trial_reel)")
    ap.add_argument("--agendar", action="store_true", help='agenda de verdade (type "schedule") em vez de rascunho')
    ap.add_argument("--sem-ia", action="store_true", help="desliga o rotulo de conteudo feito com IA")
    ap.add_argument("--de-novo", action="store_true", help="roda de novo mesmo com postiz.json na pasta (cria outro rascunho)")
    ap.add_argument("--quando", help="data sugerida AAAA-MM-DDTHH:MM-03:00; padrao: amanha 18:00")
    a = ap.parse_args(argv)
    if a.agendar and not a.quando:
        ap.error("--agendar exige --quando (sem ele, o horario seria amanha 18:00 por acaso)")

    registro = a.pasta / "postiz.json"
    if registro.exists() and not a.de_novo:
        raise SystemExit(f"{registro} ja existe: este pacote ja gerou rascunho. Use --de-novo para criar outro de proposito.")
    pacote = le_pacote(a.pasta, a.peca)  # valida tudo antes de qualquer chamada
    teste = not a.publico
    chave = le_chave(ENV)
    nomes = json.loads(CONTAS.read_text())[a.marca]
    quando = a.quando or (datetime.now(timezone(timedelta(hours=-3))) + timedelta(days=1)).replace(
        hour=18, minute=0, second=0, microsecond=0).isoformat()

    integracoes = chama("/integrations", chave)
    contas = {rede: acha_conta(integracoes, nomes[rede], prov) for rede, prov in
              (("instagram", "instagram-standalone"), ("tiktok", "tiktok"))}
    if not contas["instagram"]:
        raise SystemExit(f"Sem conta Instagram '{nomes['instagram']}' no Postiz")

    media = [sobe(m, chave) for m in pacote["midia"]]  # falhou: nenhum post criado
    resp = chama("/posts", chave, json.dumps(monta_post(pacote, contas, media, teste, quando, not a.sem_ia, "schedule" if a.agendar else "draft")).encode(),
                 {"Content-Type": "application/json"})
    ids = {}
    for p in resp if isinstance(resp, list) else [resp]:
        i = p.get("integration") if isinstance(p, dict) else None
        if isinstance(p, dict) and p.get("postId"):
            ids[i["id"] if isinstance(i, dict) else i] = p["postId"]
    if not any(ids.get(c) for c in contas.values() if c):
        raise SystemExit(f"Postiz /posts sem postId na resposta: {json.dumps(resp)[:500]}")
    registro.write_text(json.dumps({
        "data": datetime.now(timezone(timedelta(hours=-3))).isoformat(timespec="seconds"),
        "marca": a.marca, "peca": pacote["tipo"], "quando": quando, "teste": teste, "agendar": a.agendar, "sem_ia": a.sem_ia,
        "rascunhos": {rede: ids[c] for rede, c in contas.items() if c and ids.get(c)},
    }, indent=2, ensure_ascii=False) + "\n")
    for rede in ("instagram", "tiktok"):
        if not contas[rede]:
            print(f"{rede}: sem conta")
        elif rede == "tiktok" and pacote["tipo"] == "carrossel":
            print("tiktok: carrossel não suportado")
        else:
            print(f"{rede}: {'agendado' if a.agendar else 'rascunho'} {ids.get(contas[rede], '?')}")


if __name__ == "__main__":
    main()
