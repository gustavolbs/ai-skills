import sys, pathlib
import pytest
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from transcricao import alinha, confere, normaliza, ouve


def test_alinha_igual():
    assert alinha(["tem", "um"], [("tem", 0.1), ("um", 0.4)], 1.0) == [0.1, 0.4]


def test_alinha_troca():
    t = alinha(["a", "b", "c"], [("a", 0.1), ("x", 0.5), ("c", 1.0)], 2.0)
    assert t[0] == 0.1 and t[2] == 1.0
    assert 0.1 < t[1] < 1.0


def test_normaliza():
    assert normaliza("Ação!") == "acao"


def test_confere_numero():
    ouvidas = [("noventa", 0.0), ("e", 0.3), ("sete", 0.5), ("reais", 0.8)]
    assert confere(["R$", "97"], ouvidas, {"R$": "reais"}) == []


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
