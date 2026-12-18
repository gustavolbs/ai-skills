import sys, pathlib
import numpy as np
import pytest
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from transcricao import _mono16k, alinha, confere, normaliza, ouve


def test_alinha_igual():
    assert alinha(["tem", "um"], [("tem", 0.1), ("um", 0.4)], 1.0) == [0.1, 0.4]


def test_alinha_troca():
    t = alinha(["a", "b", "c"], [("a", 0.1), ("x", 0.5), ("c", 1.0)], 2.0)
    assert t[0] == 0.1 and t[2] == 1.0
    assert 0.1 < t[1] < 1.0


def test_normaliza():
    assert normaliza("Ação!") == "acao"


def test_confere_pulada():
    ouvidas = [("tem", 0.0), ("cliente", 0.3)]
    assert confere(["tem", "algum", "cliente"], ouvidas, {}) == ["algum"]


def test_ouve_real():
    from huggingface_hub import try_to_load_from_cache
    if not isinstance(try_to_load_from_cache("mobiuslabsgmbh/faster-whisper-large-v3-turbo", "model.bin"), str):
        pytest.skip("whisper model not in cache")
    import librosa
    mp3 = pathlib.Path(__file__).parents[1] / "tipografico/buraco-na-frase/will/vozes/site-real-v4.mp3"
    a, sr = librosa.load(mp3, sr=None, mono=True)
    texto, palavras = ouve(a, sr)
    assert "buraco" in normaliza(texto)
    assert all(isinstance(t, float) for _, t in palavras)


def _w(s):
    return [(p, i * 0.3) for i, p in enumerate(s.split())]


def test_confere_pronuncia_ouvida_como_escrita_ou_respelling():
    assert confere(["Pix"], [("Pix", 0.0)], {"Pix": "Pícs"}) == []
    assert confere(["Pix"], [("Pícs", 0.0)], {"Pix": "Pícs"}) == []
    assert confere(["Pix,"], [("Pix", 0.0)], {"Pix": "Pícs"}) == []
    assert confere(["Pix"], [("outra", 0.0)], {"Pix": "Pícs"}) == ["Pix"]


def test_confere_numero_real():
    p = {"R$": "reais"}
    assert confere(["R$", "197"], _w("cento e noventa e sete reais"), p) == []
    assert confere(["R$", "197"], _w("R$ 197"), p) == []
    assert confere(["R$", "197"], _w("197 reais"), p) == []
    assert confere(["R$", "197"], _w("reais"), p) == ["197"]
    assert confere(["100"], _w("cem"), {}) == []
    assert confere(["1.500"], _w("mil e quinhentos"), {}) == []


def test_mono16k():
    a = np.ones((44100, 2), dtype=np.int16) * 16384
    for x in (a, a.T):
        m = _mono16k(x, 44100.0)
        assert m.ndim == 1 and m.dtype == np.float32
        assert abs(len(m) - 16000) <= 2
        assert abs(float(m[len(m) // 2]) - 0.5) < 0.01
def test_confere_decimal_reais():
    ouvidas = [("noventa", 0.0), ("e", 0.2), ("sete", 0.4), ("reais", 0.6)]
    assert confere(["R$", "97,00."], ouvidas, {}) == []
    assert confere(["R$", "97,00."], [("noventa", 0.0), ("reais", 0.6)], {}) == ["97,00."]

def test_extenso_mil_sem_e():
    from transcricao import _extenso
    assert _extenso(1250) == "mil duzentos e cinquenta"
    assert _extenso(1020) == "mil e vinte"
    assert _extenso(1100) == "mil e cem"
