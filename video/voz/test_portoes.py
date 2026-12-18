import json
from pathlib import Path
import numpy as np
import pytest
import soundfile as sf
import portoes
AQUI = Path(__file__).resolve().parent
LIM = json.loads((AQUI / "limites.json").read_text())
SR = 22050
WILL = AQUI.parent / "tipografico/buraco-na-frase/will"


def chirp(f0, f1, dur):
    import librosa
    return (0.3 * librosa.chirp(fmin=f0, fmax=f1, sr=SR, duration=dur)).astype(np.float32)


def test_tipo_frase():
    assert portoes.tipo_frase("Há quanto tempo você desvia do mesmo buraco?") == "aberta"
    assert portoes.tipo_frase("Por que você parou?") == "aberta"
    assert portoes.tipo_frase("Você já usou?") == "sim_nao"
    assert portoes.tipo_frase("Na sua rua foi igual.") == "afirma"


def test_frases():
    assert portoes.frases("Oi. Tudo bem?\n\nSim! Claro") == ["Oi.", "Tudo bem?", "Sim!", "Claro"]


def test_tom_sobe():
    assert portoes.tom_fim(chirp(150, 220, .5), SR, 0, .5) > 0


def test_tom_desce():
    assert portoes.tom_fim(chirp(220, 150, .5), SR, 0, .5) < 0


def test_tom_curto():
    assert portoes.tom_fim(chirp(150, 220, .05), SR, 0, .05) is None


def versao(tmp_path, audio, palavras):
    p = tmp_path / "v.wav"
    sf.write(p, audio, SR)
    return {"mp3": p, "palavras": palavras, "semente": 1, "de_cache": False, "caracteres": 0}


def palavras_a(n, wps, t0=0.0):
    passo = 1 / wps
    return [(f"p{i}", t0 + i * passo, t0 + i * passo + passo * .7) for i in range(n)]


@pytest.fixture
def ouve_ok(monkeypatch):
    # o texto sempre confere; so os outros portoes sao testados
    monkeypatch.setattr(portoes, "ouve", lambda a, sr: ("", [(f"p{i}", 0, 0) for i in range(99)]))
    monkeypatch.setattr(portoes, "confere", lambda alvo, ouvidas, pron: [])


PERFIL = {"pronuncia": {}}
TEXTO = "p0 p1 p2 p3 p4 p5 p6 p7 p8 p9."


def test_ritmo_ok(tmp_path, ouve_ok):
    v = versao(tmp_path, chirp(220, 150, 4.0), palavras_a(10, 2.5))
    r = portoes.avalia(v, TEXTO, PERFIL, LIM)
    assert r["passou"], r
    assert r["frases"][0]["ritmo"] == pytest.approx(2.5 * 10 / (9 + .7), rel=.05)


def test_ritmo_pausa(tmp_path, ouve_ok):
    pal = palavras_a(5, 2.5) + palavras_a(5, 2.5, t0=2.0 + 1.2)
    v = versao(tmp_path, chirp(220, 150, 6.0), pal)
    r = portoes.avalia(v, TEXTO, PERFIL, LIM)
    assert not r["passou"] and "pausa" in r["frases"][0]["motivo"]


def test_clipping(tmp_path, ouve_ok):
    a = chirp(220, 150, 4.0)
    a = a / np.abs(a).max()  # pico em 0 dBFS
    r = portoes.avalia(versao(tmp_path, a, palavras_a(10, 2.5)), TEXTO, PERFIL, LIM)
    assert not r["passou"] and r["pico_db"] > -1


def test_tom_curto_nao_reprova(tmp_path, ouve_ok):
    pal = [("sim", 0.0, 0.05)]
    r = portoes.avalia(versao(tmp_path, chirp(220, 150, .05), pal), "sim.", PERFIL, LIM)
    assert r["frases"][0]["tom"] is None and r["frases"][0]["ok"]


def test_pergunta_sim_nao_exige_subida(tmp_path, ouve_ok):
    pal = palavras_a(5, 2.5)
    desce = portoes.avalia(versao(tmp_path, chirp(220, 150, 2.0), pal), "p0 p1 p2 p3 p4?", PERFIL, LIM)
    sobe = portoes.avalia(versao(tmp_path, chirp(150, 220, 2.0), pal), "p0 p1 p2 p3 p4?", PERFIL, LIM)
    assert not desce["passou"] and "tom" in desce["frases"][0]["motivo"]
    assert sobe["passou"]


def test_texto_errado_reprova(tmp_path, monkeypatch):
    monkeypatch.setattr(portoes, "ouve", lambda a, sr: ("", []))
    texto = "buraco casa janela porta mesa cadeira chao parede teto muro."
    r = portoes.avalia(versao(tmp_path, chirp(220, 150, 4.0), palavras_a(10, 2.5)), texto, PERFIL, LIM)
    assert not r["passou"] and r["erros_texto"]


def test_audio_real_pergunta(tmp_path):
    """puro-v2: pergunta final errada (sobe/desce errado); so mede, nao afirma o veredito."""
    mp3 = WILL / "vozes/puro-v2.mp3"
    if not mp3.exists():
        pytest.skip("take real ausente")
    pal = json.loads(mp3.with_suffix(".palavras.json").read_text())
    v = {"mp3": mp3, "palavras": [tuple(p) for p in pal], "semente": 0, "de_cache": True, "caracteres": 0}
    r = portoes.avalia(v, (WILL / "P.txt").read_text(), PERFIL, LIM)
    assert len(r["frases"]) == 6
    assert r["frases"][-1]["tipo"] == "aberta"
