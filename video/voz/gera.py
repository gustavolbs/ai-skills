"""Roteiro -> narracao ElevenLabs com cache. A chave vem de voz_elevenlabs.chave() (nunca impressa)."""
import base64, hashlib, json, os, re, sys, urllib.error, urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "som"))
import voz_elevenlabs as el


def _celulas(l):
    return [c.strip() for c in l.strip().strip("|").split("|")]


def _tabela(linhas):
    """Celulas da coluna Fala (ou Texto na tela), na ordem das linhas, sem as vazias."""
    col, falas = None, []
    for l in linhas:
        if not l.lstrip().startswith("|"):
            col = None
            continue
        c = _celulas(l)
        if col is None:
            alvo = [i for i, x in enumerate(c) if x.lower() in ("fala", "texto na tela")]
            col = alvo[0] if alvo else -1
        elif col >= 0 and col < len(c) and c[col] and not set(c[col]) <= set("-: "):
            falas.append(c[col])
    return falas


def le_fala(roteiro):
    """Fala do roteiro: linhas ">" (paragrafos por linha em branco) ou coluna Fala de tabela."""
    linhas = Path(roteiro).read_text(encoding="utf-8").splitlines()
    pars, atual = [], []
    for l in linhas:
        if not l.startswith(">"):
            continue
        l = l[1:].strip()
        if l:
            atual.append(l)
        elif atual:
            pars.append(" ".join(atual)); atual = []
    if atual:
        pars.append(" ".join(atual))
    pars = pars or _tabela(linhas)
    if not pars:
        raise ValueError(f"{roteiro}: nenhuma fala (linhas > ou coluna Fala)")
    texto = "\n\n".join(pars)
    if re.search(r"\[[^\]]*\]|<break", texto):
        raise ValueError(f"{roteiro}: fala com tag [..] ou <break>; o texto vai puro")
    return texto


def le_perfil(nome):
    return json.loads((AQUI / "perfis" / f"{nome}.json").read_text(encoding="utf-8"))


def _chama(voz, corpo):
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(corpo).encode(),
        headers={"xi-api-key": el.chave(), "Content-Type": "application/json", "User-Agent": "ai-skills/1.0"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as e:
        erro = urllib.error.HTTPError(e.url, e.code, f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}", e.headers, None)
        raise erro from None


def _grava(caminho, dados):
    tmp = caminho.with_name(caminho.name + ".tmp")
    tmp.write_bytes(dados)
    os.replace(tmp, caminho)


def gera(texto, perfil, semente, cache):
    enviado = texto
    for de, para in perfil["pronuncia"].items():
        enviado = re.sub(rf"(?<!\w){re.escape(de)}(?!\w)", lambda m: para, enviado, flags=re.I)
    corpo = {"text": enviado, "model_id": perfil["modelo"], "voice_settings": perfil["ajustes"],
             "language_code": perfil["idioma"], "seed": semente}
    h = hashlib.sha256(json.dumps([corpo, perfil["voz"]], sort_keys=True).encode()).hexdigest()[:16]
    cache = Path(cache)
    mp3, pj = cache / f"{h}.mp3", cache / f"{h}.palavras.json"
    de_cache = pj.exists() and mp3.exists() and mp3.stat().st_size > 0
    if not de_cache:
        r = _chama(perfil["voz"], corpo)  # erro da API sobe aqui, antes de gravar
        audio = base64.b64decode(r.get("audio_base64") or "")
        if not audio:
            raise RuntimeError("API devolveu audio vazio")
        cache.mkdir(parents=True, exist_ok=True)
        _grava(pj, json.dumps(el.palavras(r["alignment"]), ensure_ascii=False).encode())
        _grava(mp3, audio)  # mp3 por ultimo: so conta como hit com os dois inteiros
    return {"mp3": mp3, "palavras": [tuple(p) for p in json.loads(pj.read_text())], "semente": semente,
            "de_cache": de_cache, "caracteres": len(enviado)}
