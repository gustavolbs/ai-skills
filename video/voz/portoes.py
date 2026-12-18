"""Portoes da voz: texto, alinhamento e pico de audio. Entonacao e ritmo nao tem portao (decisao de 18/12)."""
import re, subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "transcricao"))
from transcricao import ouve, confere


def _pico_normalizado(caminho, sr):
    """Pico (dBFS) apos ffmpeg loudnorm -16 LUFS, como a etapa de saida grava."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(caminho), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                        "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(p.stdout, np.float32)
    return float(20 * np.log10(max(np.abs(x).max(), 1e-9))) if len(x) else -120.0


def _n_palavras(texto, pronuncia):
    for de, para in pronuncia.items():
        texto = re.sub(rf"(?<!\w){re.escape(de)}(?!\w)", lambda m: para, texto, flags=re.I)
    return len(texto.split())


def avalia(versao, texto, perfil, limites):
    """{passou, erros_texto, pico_db (apos loudnorm), pico_bruto_db, motivo}. Clipping = pico bruto acima do limite."""
    import librosa
    a, sr = librosa.load(str(versao["mp3"]), sr=None, mono=True)
    rel = {"passou": False, "erros_texto": [], "pico_db": None,
           "pico_bruto_db": float(20 * np.log10(max(np.abs(a).max(), 1e-9))), "motivo": ""}
    esperado = _n_palavras(texto, perfil["pronuncia"])
    if len(versao["palavras"]) != esperado:
        rel["motivo"] = f"alinhamento: esperado {esperado} palavras, veio {len(versao['palavras'])}"
        return rel
    rel["pico_db"] = _pico_normalizado(versao["mp3"], sr)
    _, ouvidas = ouve(a, sr)
    rel["erros_texto"] = confere(texto.split(), ouvidas, perfil["pronuncia"])
    lim = limites["pico_db_max"]
    motivos = (["texto"] if rel["erros_texto"] else []) + (["pico"] if max(rel["pico_bruto_db"], rel["pico_db"]) > lim else [])
    rel["motivo"] = ",".join(motivos)
    rel["passou"] = not motivos
    return rel
