"""Pausas, unidades e entonação de um take de voz (base do banco de voz)."""
import re
import unicodedata

import numpy as np

SR = 16000
_MESES = "janeiro|fevereiro|marco|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro"
_VENCE = re.compile(rf"\b(reais|por cento|ate|por mes|{_MESES})\b")


def normaliza(texto, alias=None):
    t = unicodedata.normalize("NFD", texto.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"[^\w\s]|_", "", t)
    alias = alias or {}
    return [alias.get(p, p) for p in t.split()]


def vence(texto_falado):
    return bool(_VENCE.search(" ".join(normaliza(texto_falado))))


def _mono16k(audio, sr):
    import librosa
    a = np.asarray(audio, dtype=np.float32)
    if a.ndim > 1:
        a = a.mean(axis=1 if a.shape[1] <= 8 else 0)
    return a if sr == SR else librosa.resample(a, orig_sr=sr, target_sr=SR)


def pausas(audio, sr, limiar_db=-40, min_ms=70):
    import librosa
    a = _mono16k(audio, sr)
    rms = librosa.feature.rms(y=a, frame_length=160, hop_length=160, center=False)[0]
    mudo = 20 * np.log10(rms + 1e-10) < limiar_db
    minimo = round(min_ms / 10)
    saida, i = [], 0
    while i < len(mudo):
        if not mudo[i]:
            i += 1
            continue
        j = i
        while j < len(mudo) and mudo[j]:
            j += 1
        if j - i >= minimo:
            saida.append((i * 0.01, j * 0.01))
        i = j
    return saida


def _melhor(silencios, ini, fim):
    """Silêncio com maior sobreposição com [ini, fim], cortado ao intervalo; None se não houver."""
    melhor = None
    for s0, s1 in silencios:
        a, b = max(s0, ini), min(s1, fim)
        if b > a and (melhor is None or b - a > melhor[1] - melhor[0]):
            melhor = (a, b, s1 - s0)
    return melhor


def unidades(palavras, silencios, duracao):
    if not palavras:
        return []
    cortes = [(0, None)]  # (índice da primeira palavra, silêncio escolhido)
    for i in range(len(palavras) - 1):
        m = _melhor(silencios, palavras[i][2], palavras[i + 1][1])
        if m:
            cortes.append((i + 1, m))
    ini0 = _melhor(silencios, 0.0, palavras[0][1])
    fimN = _melhor(silencios, palavras[-1][2], duracao)
    pontos = [(ini0, (ini0[0] + ini0[1]) / 2 if ini0 and ini0[0] <= 0.01 else 0.0)]
    pontos += [(m, (m[0] + m[1]) / 2) for _, m in cortes[1:]]
    pontos.append((fimN, (fimN[0] + fimN[1]) / 2 if fimN and fimN[1] >= duracao - 0.02 else duracao))
    saida = []
    for k, (c, _) in enumerate(cortes):
        fim_i = cortes[k + 1][0] if k + 1 < len(cortes) else len(palavras)
        ps = palavras[c:fim_i]
        texto = " ".join(p[0] for p in ps)
        fim_txt = texto.rstrip("\"')»”")
        antes, depois = pontos[k][0], pontos[k + 1][0]
        saida.append({
            "texto": texto,
            "palavras": ps,
            "ini": pontos[k][1],
            "fim": pontos[k + 1][1],
            "pausa_antes": antes[2] if antes and (k > 0 or pontos[0][1] > 0) else 0.0,
            "pausa_depois": depois[2] if depois and (k + 1 < len(cortes) or pontos[-1][1] < duracao) else 0.0,
            "pontuacao": fim_txt[-1] if fim_txt[-1:] in (".", "?", "!", ",") else "",
        })
    return saida


def entonacao(audio, sr, ini, fim, n_palavras):
    a = np.asarray(audio, dtype=np.float32)
    seg = a[int(ini * sr):int(fim * sr)]
    dur = max(fim - ini, 1e-6)
    rms = float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0
    r = {"contorno": "sem medida", "wps": n_palavras / dur,
         "energia_db": float(20 * np.log10(rms + 1e-10)), "f0_ini": None, "f0_fim": None}
    cauda = seg[-int(0.3 * sr):]
    if len(cauda) < 2048:
        return r
    import librosa
    f0, _, _ = librosa.pyin(cauda, fmin=65, fmax=400, sr=sr)
    voz = f0[~np.isnan(f0)]
    if len(voz) < 5:
        return r
    terco = len(f0) // 3
    p, u = f0[:terco], f0[-terco:]
    if np.isnan(p).all() or np.isnan(u).all():
        return r
    r["f0_ini"], r["f0_fim"] = float(np.nanmedian(p)), float(np.nanmedian(u))
    st = 12 * np.log2(r["f0_fim"] / r["f0_ini"])
    r["contorno"] = "sobe" if st > 1 else "desce" if st < -1 else "fica"
    return r


def rotulo(pontuacao, contorno, ultima_do_take, texto):
    if pontuacao == "?":
        return "pergunta"
    if pontuacao in ("", ","):
        return "suspensão"
    if contorno == "sobe":
        return "suspensão"
    return "chamada" if ultima_do_take else "fecha-afirmação"
