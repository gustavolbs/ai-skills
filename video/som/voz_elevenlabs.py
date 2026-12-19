"""Narração com a voz Will (ElevenLabs) e o tempo de cada palavra.
Uso: python3 voz_elevenlabs.py roteiro.txt saida [--model eleven_flash_v2_5] [--stability 0.5] [--lang pt] [--voice ID]
Grava saida.mp3 e saida.palavras.json ([[palavra, inicio_s, fim_s], ...]).
A chave nunca fica no repositório: vem de $ELEVENLABS_API_KEY ou da linha ELEVENLABS_API_KEY= do arquivo em $ELEVENLABS_ENV_FILE.
No roteiro, [tags entre colchetes] dirigem a entonação (só eleven_v3/v4) e não entram nos tempos das palavras."""
import argparse, base64, json, os, re, sys, urllib.error, urllib.request

WILL = "bIHbv24MWmeRgasZH58o"


def chave():
    k = os.environ.get("ELEVENLABS_API_KEY")
    f = os.environ.get("ELEVENLABS_ENV_FILE")
    if not k and f:
        for l in open(os.path.expanduser(f)):
            if l.startswith(("ELEVENLABS_API_KEY=", "export ELEVENLABS_API_KEY=")):
                k = l.split("=", 1)[1].strip().strip("\"'")
                break
    if not k:
        sys.exit("sem chave: defina ELEVENLABS_API_KEY ou ELEVENLABS_ENV_FILE")
    return k


def palavras(al):
    """Junta os caracteres em palavras e ignora o que está entre colchetes."""
    ch, ini, fim = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    out, cur, dentro = [], None, False
    for c, a, b in zip(ch, ini, fim):
        if c == "[":
            dentro = True
        if not dentro and not c.isspace():
            if cur is None:
                cur = [c, a, b]
            else:
                cur[0] += c
                cur[2] = b
        elif not dentro and cur is not None:
            out.append(cur)
            cur = None
        if c == "]":
            dentro = False
    if cur:
        out.append(cur)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("roteiro")
    p.add_argument("saida")
    p.add_argument("--model", default="eleven_flash_v2_5")
    p.add_argument("--stability", type=float, default=None)  # sem valor: usa o que esta salvo na voz
    p.add_argument("--lang", default=None)
    p.add_argument("--voice", default=WILL)
    p.add_argument("--site", action="store_true")  # mesmos ajustes do site no v4 (estab 0.5, simil 0.75, estilo 0, boost); use com --lang pt
    a = p.parse_args()
    texto = open(a.roteiro, encoding="utf-8").read().strip()
    corpo = {"text": texto, "model_id": a.model}
    if a.lang: corpo["language_code"] = a.lang
    if a.stability is not None: corpo["voice_settings"] = {"stability": a.stability}
    if a.site: corpo["voice_settings"] = {"stability": a.stability if a.stability is not None else 0.5, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True}
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{a.voice}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(corpo).encode(),
        headers={"xi-api-key": chave(), "Content-Type": "application/json", "User-Agent": "ai-skills/1.0"},
    )
    try:
        r = json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode()[:300]}")
    open(a.saida + ".mp3", "wb").write(base64.b64decode(r["audio_base64"]))
    w = palavras(r["alignment"])
    json.dump(w, open(a.saida + ".palavras.json", "w"), ensure_ascii=False)
    print(len(texto), "caracteres;", len(w), "palavras;", round(w[-1][2], 2), "s")


if __name__ == "__main__":
    main()
