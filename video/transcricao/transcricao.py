"""Hear audio and align it with a script. Whisper (faster-whisper) gives the text and the start of each word."""
import difflib, os, re, unicodedata
import numpy as np

NUM = {'dez': '10', 'cinquenta': '50', 'quatro': '4', 'tres': '3', 'mil': '000', 'pra': 'para', 'pro': 'para', 'ta': 'esta', 'to': 'estou'}
_modelo = None


def normaliza(s):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())


def ouve(a, sr):
    """Return (text, [(word, start_seconds), ...])."""
    global _modelo
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    from math import gcd
    if _modelo is None:
        _modelo = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', cpu_threads=max(1, (os.cpu_count() or 2) // 2))
    a = np.asarray(a, dtype=np.float32)
    if a.ndim > 1:
        a = a.mean(1)
    if sr != 16000:
        g = gcd(16000, sr)
        a = resample_poly(a, 16000 // g, sr // g).astype(np.float32)
    segs, _ = _modelo.transcribe(a, language='pt', word_timestamps=True, vad_filter=True)
    segs = list(segs)
    palavras = [(w.word.strip(), float(w.start)) for s in segs for w in s.words]
    return ' '.join(s.text.strip() for s in segs), palavras


def alinha(alvo, ouvidas, fim):
    """Fit the script words onto the heard words. Return the start time of each script word."""
    x = [normaliza(w) for w in alvo]
    y = [normaliza(w[0]) for w in ouvidas]
    T = [None] * len(x)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, x, y, False).get_opcodes():
        if tag == 'equal':
            for d in range(i2 - i1):
                T[i1 + d] = ouvidas[j1 + d][1]
        elif tag == 'replace':
            a0 = ouvidas[j1][1]
            a1 = ouvidas[j2][1] if j2 < len(ouvidas) else fim
            L = [len(q) + 1 for q in x[i1:i2]]
            c = 0
            for d in range(i2 - i1):
                T[i1 + d] = a0 + (a1 - a0) * c / sum(L)
                c += L[d]
    for d in range(len(T)):
        if T[d] is None:
            T[d] = T[d - 1] + .12 if d else 0
    return T


def confere(alvo, ouvidas, pronuncia):
    """Script words (3+ letters) that were not heard. Accepts spoken numbers and respelled words."""
    z = {normaliza(w[0]) for w in ouvidas}
    junto = ''.join(normaliza(w[0]) for w in ouvidas)
    erros = []
    for w in alvo:
        x = normaliza(pronuncia.get(w, w))
        if len(x) > 2 and x not in z and NUM.get(x, x) not in z and x not in junto:
            erros.append(w)
    return erros
