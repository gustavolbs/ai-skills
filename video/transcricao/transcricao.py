"""Hear audio and align it with a script. Whisper (faster-whisper) gives the text and the start of each word."""
import difflib, os, re, unicodedata
import numpy as np

NUM = {'dez': '10', 'cinquenta': '50', 'quatro': '4', 'tres': '3', 'mil': '000', 'pra': 'para', 'pro': 'para', 'ta': 'esta', 'to': 'estou'}
_modelo = None


def normaliza(s):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())


def _mono16k(a, sr):
    """Any layout/dtype/sr -> 1-D float32 in [-1, 1] at 16 kHz."""
    from scipy.signal import resample_poly
    from math import gcd
    a = np.asarray(a)
    if a.dtype.kind in 'iu':
        a = a.astype(np.float32) / np.iinfo(a.dtype).max
    a = a.astype(np.float32)
    if a.ndim > 1:
        a = a.mean(axis=int(np.argmin(a.shape)))
    sr = int(sr)
    if sr != 16000:
        g = gcd(16000, sr)
        a = resample_poly(a, 16000 // g, sr // g).astype(np.float32)
    return a


def ouve(a, sr):
    """Return (text, [(word, start_seconds), ...])."""
    global _modelo
    from faster_whisper import WhisperModel
    if _modelo is None:
        _modelo = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', cpu_threads=max(1, (os.cpu_count() or 2) // 2))
    a = _mono16k(a, sr)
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


_U = 'zero um dois tres quatro cinco seis sete oito nove dez onze doze treze catorze quinze dezesseis dezessete dezoito dezenove'.split()
_D = 'x x vinte trinta quarenta cinquenta sessenta setenta oitenta noventa'.split()
_C = 'x cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos'.split()


def _extenso(n):
    """Integer 0-999999 in Portuguese words (pt-BR)."""
    if n < 20:
        return _U[n]
    if n < 100:
        return _D[n // 10] + (' e ' + _U[n % 10] if n % 10 else '')
    if n == 100:
        return 'cem'
    if n < 1000:
        return _C[n // 100] + (' e ' + _extenso(n % 100) if n % 100 else '')
    m, r = divmod(n, 1000)
    return ('mil' if m == 1 else _extenso(m) + ' mil') + ((' e ' if r < 100 or r % 100 == 0 else ' ') + _extenso(r) if r else '')


def confere(alvo, ouvidas, pronuncia):
    """Script words (3+ letters) that were not heard. A word passes if it, its respelling,
    or (for numbers) its digits or spoken form was heard."""
    z = {normaliza(w[0]) for w in ouvidas}
    junto = ''.join(normaliza(w[0]) for w in ouvidas)
    erros = []
    for w in alvo:
        cand = [normaliza(w)]
        r = pronuncia.get(w.strip(' ,.;:!?"()'))
        if r:
            cand.append(normaliza(r))
        d = re.sub(r'\D', '', w)
        if d and d == re.sub(r'[.,\s]', '', w).strip('R$') and int(d) < 1000000:
            cand.append(normaliza(_extenso(int(d))))
        m = re.fullmatch(r"(\d{1,6})[,.](\d{2})", w.strip(" ,.;:!?\"()"))
        if m:  # 97,00 -> "noventa e sete" (reais); centavos are not required
            cand.append(normaliza(_extenso(int(m.group(1)))))
        if not any(len(x) > 2 and (x in z or NUM.get(x, x) in z or x in junto) for x in cand) and len(cand[0]) > 2:
            erros.append(w)
    return erros
