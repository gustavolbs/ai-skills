"""Portoes da voz: texto, alinhamento e pico de audio. Entonacao e ritmo nao tem portao (decisao de 18/12)."""
import subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "transcricao"))
import re
from transcricao import ouve, confere, normaliza, _extenso
import regras


def _pico_normalizado(caminho, sr):
    """Pico (dBFS) apos ffmpeg loudnorm -16 LUFS, como a etapa de saida grava."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(caminho), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                        "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(p.stdout, np.float32)
    return float(20 * np.log10(max(np.abs(x).max(), 1e-9))) if len(x) else -120.0


MARGEM = 0.15


def _ouve_por_frase(a, sr, palavras):
    """Whisper perde a frase final no arquivo inteiro: ouve cada frase (ate . ! ?) pelos tempos do ElevenLabs."""
    textos, ini = [], 0
    for i, p in enumerate(palavras):
        if p[0].rstrip('"\')').endswith((".", "!", "?")) or i == len(palavras) - 1:
            t0, t1 = max(0.0, palavras[ini][1] - MARGEM), palavras[i][2] + MARGEM
            textos.append(ouve(a[int(t0 * sr):int(t1 * sr)], sr)[0])
            ini = i + 1
    return " ".join(textos)


def _forma_falada(texto):
    """Ouvido passa pelas mesmas regras do alvo; digitos soltos viram extenso."""
    t = regras.fala(texto, {}, perfil=False)
    t = re.sub(r"\b\d{1,6}\b", lambda m: _extenso(int(m.group(0))), t)
    return [(w, 0.0) for w in t.split()]


def _uma_edicao(x, y):
    if abs(len(x) - len(y)) > 1:
        return False
    if len(x) == len(y):
        return sum(c != d for c, d in zip(x, y)) <= 1
    c, l = (x, y) if len(x) > len(y) else (y, x)
    return any(c[:i] + c[i + 1:] == l for i in range(len(c)))


def _quase_ouvida(w, ouvidas):
    n = normaliza(w)
    return len(n) >= 6 and any(_uma_edicao(n, normaliza(o[0])) for o in ouvidas)


def avalia(versao, texto, perfil, limites):
    """{passou, erros_texto, pico_db (apos loudnorm), pico_bruto_db, motivo}. Clipping = pico bruto acima do limite."""
    import librosa
    a, sr = librosa.load(str(versao["mp3"]), sr=None, mono=True)
    rel = {"passou": False, "erros_texto": [], "pico_db": None,
           "pico_bruto_db": float(20 * np.log10(max(np.abs(a).max(), 1e-9))), "motivo": ""}
    esperado = len(regras.fala(texto, perfil["pronuncia"]).split())
    if len(versao["palavras"]) != esperado:
        rel["motivo"] = f"alinhamento: esperado {esperado} palavras, veio {len(versao['palavras'])}"
        return rel
    rel["pico_db"] = _pico_normalizado(versao["mp3"], sr)
    ouvidas = _forma_falada(_ouve_por_frase(a, sr, versao["palavras"]))
    erros = confere(regras.fala(texto, perfil["pronuncia"], perfil=False).split(), ouvidas, perfil["pronuncia"])
    rel["erros_texto"] = [w for w in erros if not _quase_ouvida(w, ouvidas)]
    lim = limites["pico_db_max"]
    motivos = (["texto"] if rel["erros_texto"] else []) + (["pico"] if max(rel["pico_bruto_db"], rel["pico_db"]) > lim else [])
    rel["motivo"] = ",".join(motivos)
    rel["passou"] = not motivos
    return rel
