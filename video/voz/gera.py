"""Roteiro -> narracao ElevenLabs com cache. A chave vem de voz_elevenlabs.chave() (nunca impressa)."""
import base64, hashlib, json, re, sys, urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "som"))
import voz_elevenlabs as el


def le_fala(roteiro):
    """Junta as linhas ">" do roteiro; paragrafos separados por linha em branco."""
    pars, atual = [], []
    for l in Path(roteiro).read_text(encoding="utf-8").splitlines():
        if not l.startswith(">"):
            continue
        l = l[1:].strip()
        if l:
            atual.append(l)
        elif atual:
            pars.append(" ".join(atual)); atual = []
    if atual:
        pars.append(" ".join(atual))
    if not pars:
        raise ValueError(f"{roteiro}: nenhuma linha de fala (>)")
    return "\n\n".join(pars)


def le_perfil(nome):
    return json.loads((AQUI / "perfis" / f"{nome}.json").read_text(encoding="utf-8"))


def _chama(voz, corpo):
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(corpo).encode(),
        headers={"xi-api-key": el.chave(), "Content-Type": "application/json", "User-Agent": "ai-skills/1.0"})
    return json.load(urllib.request.urlopen(req, timeout=120))


def gera(texto, perfil, semente, cache):
    enviado = texto
    for de, para in perfil["pronuncia"].items():
        enviado = re.sub(rf"\b{re.escape(de)}\b", para, enviado)
    corpo = {"text": enviado, "model_id": perfil["modelo"], "voice_settings": perfil["ajustes"],
             "language_code": perfil["idioma"], "seed": semente}
    h = hashlib.sha256(json.dumps([corpo, perfil["voz"]], sort_keys=True).encode()).hexdigest()[:16]
    cache = Path(cache)
    mp3, pj = cache / f"{h}.mp3", cache / f"{h}.palavras.json"
    de_cache = mp3.exists() and pj.exists()
    if not de_cache:
        r = _chama(perfil["voz"], corpo)  # erro da API sobe aqui, antes de gravar
        cache.mkdir(parents=True, exist_ok=True)
        pj.write_text(json.dumps(el.palavras(r["alignment"]), ensure_ascii=False))
        mp3.write_bytes(base64.b64decode(r["audio_base64"]))
    return {"mp3": mp3, "palavras": [tuple(p) for p in json.loads(pj.read_text())], "semente": semente,
            "de_cache": de_cache, "caracteres": len(enviado)}
