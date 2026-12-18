import json
from pathlib import Path
import numpy as np
import pytest
import soundfile as sf
import portoes
AQUI = Path(__file__).resolve().parent
LIM = json.loads((AQUI / "limites.json").read_text())
SR = 22050
PERFIL = {"pronuncia": {}}
TEXTO = "buraco casa janela porta mesa cadeira chao parede teto muro."


def tom(dur, amp=0.3):
    t = np.arange(int(SR * dur)) / SR
    return (amp * np.sin(2 * np.pi * 180 * t)).astype(np.float32)


def versao(tmp_path, audio, palavras):
    p = tmp_path / "v.wav"
    sf.write(p, audio, SR)
    return {"mp3": p, "palavras": palavras, "semente": 1, "de_cache": False, "caracteres": 0}


def palavras(n, passo=0.4):
    return [(f"p{i}", i * passo, i * passo + passo * .7) for i in range(n)]


@pytest.fixture
def ouve_ok(monkeypatch):
    monkeypatch.setattr(portoes, "ouve", lambda a, sr: ("", []))
    monkeypatch.setattr(portoes, "confere", lambda alvo, ouvidas, pron: [])


def test_passa_sem_regra_de_entonacao_nem_ritmo(tmp_path, ouve_ok):
    # pausa de 1,2 s no meio e ritmo lento: sem portao para isso
    pal = palavras(5) + [(f"q{i}", 3.2 + i * 1.5, 3.4 + i * 1.5) for i in range(5)]
    r = portoes.avalia(versao(tmp_path, tom(11.0), pal), TEXTO, PERFIL, LIM)
    assert r["passou"], r
    assert set(r) == {"passou", "erros_texto", "pico_db", "pico_bruto_db", "motivo"}


def test_clipping(tmp_path, ouve_ok):
    a = tom(4.0)
    a = a / np.abs(a).max()
    r = portoes.avalia(versao(tmp_path, a, palavras(10)), TEXTO, PERFIL, LIM)
    assert not r["passou"] and r["pico_bruto_db"] > -1 and "pico" in r["motivo"]


def test_pico_normalizado_reportado(tmp_path, ouve_ok):
    r = portoes.avalia(versao(tmp_path, tom(4.0), palavras(10)), TEXTO, PERFIL, LIM)
    assert r["pico_db"] <= -1 and r["passou"]


def test_alinhamento_errado(tmp_path, ouve_ok):
    r = portoes.avalia(versao(tmp_path, tom(4.0), palavras(8)), TEXTO, PERFIL, LIM)
    assert not r["passou"] and r["motivo"].startswith("alinhamento")


def test_alinhamento_conta_pronuncia(tmp_path, ouve_ok):
    perfil = {"pronuncia": {"Pix": "pícs ai"}}
    r = portoes.avalia(versao(tmp_path, tom(2.0), palavras(3)), "Use Pix hoje.", perfil, LIM)
    assert not r["passou"] and r["motivo"].startswith("alinhamento")
    assert portoes.avalia(versao(tmp_path, tom(2.0), palavras(4)), "Use Pix hoje.", perfil, LIM)["passou"]


def test_texto_errado_reprova(tmp_path, monkeypatch):
    monkeypatch.setattr(portoes, "ouve", lambda a, sr: ("", []))
    r = portoes.avalia(versao(tmp_path, tom(4.0), palavras(10)), TEXTO, PERFIL, LIM)
    assert not r["passou"] and r["erros_texto"]


def test_texto_usa_forma_falada(tmp_path, monkeypatch):
    monkeypatch.setattr(portoes, "ouve", lambda a, sr: ("custa noventa e sete reais", []))
    v = versao(tmp_path, tom(2.0), palavras(5))
    r = portoes.avalia(v, "Custa R$ 97,00", PERFIL, LIM)
    assert r["passou"], r

def test_frase_final_nao_se_perde(tmp_path, monkeypatch):
    """Whisper some com a ultima frase no arquivo inteiro; por frase ela aparece."""
    falas = iter(["um dois.", "tres quatro."])
    def ouve(a, sr):
        return ("" if len(a) / sr > 3 else next(falas), [])
    monkeypatch.setattr(portoes, "ouve", ouve)
    pal = [("um", 0.0, 0.3), ("dois.", 0.4, 0.8), ("tres", 2.4, 2.7), ("quatro.", 2.8, 3.2)]
    r = portoes.avalia(versao(tmp_path, tom(3.5), pal), "um dois. tres quatro.", PERFIL, LIM)
    assert r["passou"], r
def test_ouvido_em_digitos_e_sufixo_parecido(tmp_path, monkeypatch):
    monkeypatch.setattr(portoes, "ouve", lambda a, sr: ("custa R$ 97,00 30% civitasli.com", []))
    texto = "custa R$ 97,00 30% civitasly.com"
    r = portoes.avalia(versao(tmp_path, tom(3.0), palavras(11)), texto, PERFIL, LIM)
    assert r["passou"], r
