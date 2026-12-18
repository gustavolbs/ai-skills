import json, subprocess
import pytest
import voz

TEXTO = "Oi mundo bom dia"


@pytest.fixture
def roteiro(tmp_path):
    p = tmp_path / "r.md"
    p.write_text(f"> {TEXTO}\n")
    return p


@pytest.fixture
def mp3(tmp_path):
    p = tmp_path / "tom.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=300:d=1", str(p)], check=True)
    return p


def falsos(monkeypatch, mp3, resultados):
    chamadas = []

    def gera(texto, perfil, semente, cache):
        chamadas.append(semente)
        pals = [(w, i * .2, i * .2 + .1) for i, w in enumerate(texto.split())]
        return {"mp3": mp3, "palavras": pals, "semente": semente, "de_cache": False, "caracteres": len(texto)}

    avals = iter(resultados)
    monkeypatch.setattr(voz, "gera", gera)
    monkeypatch.setattr(voz, "avalia", lambda *a: {"passou": next(avals), "motivo": "texto", "erros_texto": []})
    return chamadas


def test_para_na_primeira(monkeypatch, mp3, roteiro, tmp_path):
    chamadas = falsos(monkeypatch, mp3, [True])
    assert voz.main([str(roteiro), str(tmp_path / "o"), "--perfil", "civitasly"]) == 0
    assert len(chamadas) == 1
    assert (tmp_path / "o/voz.mp3").stat().st_size > 0


def test_teto(monkeypatch, mp3, roteiro, tmp_path):
    chamadas = falsos(monkeypatch, mp3, [False] * 3)
    assert voz.main([str(roteiro), str(tmp_path / "o"), "--perfil", "civitasly"]) == 2
    assert len(chamadas) == 3 and len(set(chamadas)) == 3
    rel = json.loads((tmp_path / "o/relatorio.json").read_text())
    assert len(rel["versoes"]) == 3 and rel["escolhida"] is None
    assert not (tmp_path / "o/voz.mp3").exists()


def test_saida(monkeypatch, mp3, roteiro, tmp_path):
    falsos(monkeypatch, mp3, [False, True])
    voz.main([str(roteiro), str(tmp_path / "o"), "--perfil", "civitasly"])
    pals = json.loads((tmp_path / "o/palavras.json").read_text())
    assert len(pals) == len(TEXTO.split())
    rel = json.loads((tmp_path / "o/relatorio.json").read_text())
    assert rel["escolhida"] == 2 and rel["versoes"][0]["passou"] is False
