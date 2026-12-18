"""Portoes de qualidade da voz: texto, entonacao, ritmo e audio. Tempos das palavras vem do ElevenLabs."""
import re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "transcricao"))
from transcricao import ouve, confere, normaliza

ABERTA = {"quanto", "quando", "como", "onde", "qual", "quem", "quais", "quantos", "quantas"}


def frases(texto):
    return [f for f in re.split(r"(?<=[.?!])\s+", texto.strip()) if f]


def tipo_frase(frase):
    if not frase.rstrip().endswith("?"):
        return "afirma"
    p = [normaliza(w) for w in frase.split()[:4]]
    if ABERTA & set(p) or "porque" in p[:1] or p[:2] in (["por", "que"], ["o", "que"]):
        return "aberta"
    return "sim_nao"


def tom_fim(a, sr, ini, fim):
    """Inclinacao do F0 (semitons/s) no trecho [ini, fim]; None com menos de 5 quadros com voz."""
    import librosa
    seg = np.asarray(a[int(ini * sr):int(fim * sr)], dtype=np.float32)
    if len(seg) < 2048:
        return None
    f0, ok, _ = librosa.pyin(seg, fmin=60, fmax=400, sr=sr, frame_length=2048)
    t = librosa.times_like(f0, sr=sr)[ok & ~np.isnan(f0)]
    f = f0[ok & ~np.isnan(f0)]
    if len(f) < 5:
        return None
    return float(np.polyfit(t, 12 * np.log2(f / f[0]), 1)[0])


def _tom_ok(tipo, tom, lim):
    if tom is None:
        return True
    return tom > lim["sim_nao_min"] if tipo == "sim_nao" else tom <= lim[f"{tipo}_max"]


def avalia(versao, texto, perfil, limites):
    import librosa
    a, sr = librosa.load(str(versao["mp3"]), sr=None, mono=True)
    pico = float(20 * np.log10(max(np.abs(a).max(), 1e-9)))
    _, ouvidas = ouve(a, sr)
    erros = confere(texto.split(), ouvidas, perfil["pronuncia"])
    pal, i, saida = versao["palavras"], 0, []
    for fr in frases(texto):
        env = fr
        for de, para in perfil["pronuncia"].items():
            env = re.sub(rf"(?<!\w){re.escape(de)}(?!\w)", para, env, flags=re.I)
        w = pal[i:i + len(env.split())]
        i += len(w)
        tipo, motivo = tipo_frase(fr), []
        tom = tom_fim(a, sr, w[-1][1], w[-1][2]) if w else None
        if not _tom_ok(tipo, tom, limites):
            motivo.append("tom")
        ritmo = None
        if len(w) >= 3:  # frase curta demais para medir ritmo
            ritmo = len(w) / (w[-1][2] - w[0][1])
            if not limites["ritmo_min"] <= ritmo <= limites["ritmo_max"]:
                motivo.append("ritmo")
        if any(b[1] - x[2] > limites["pausa_max"] for x, b in zip(w, w[1:])):
            motivo.append("pausa")
        saida.append({"frase": fr, "tipo": tipo, "tom": tom, "ritmo": ritmo, "ok": not motivo, "motivo": ",".join(motivo)})
    return {"passou": not erros and pico <= limites["pico_db_max"] and all(f["ok"] for f in saida),
            "frases": saida, "erros_texto": erros, "pico_db": pico}
