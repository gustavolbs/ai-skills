import base64, json, subprocess
import pytest
import gera, voz

TEXTO = "Oi mundo bom dia"


@pytest.fixture
def roteiro(tmp_path):
    p = tmp_path / "r.md"
    p.write_text(f"> {TEXTO}\n")
    return p


@pytest.fixture
def api(monkeypatch, tmp_path):
    """Fake da camada HTTP (gera._chama); cache isolado. Devolve a lista de chamadas."""
    tom = tmp_path / "tom.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=300:d=1", str(tom)], check=True)
    b64 = base64.b64encode(tom.read_bytes()).decode()
    class Chamadas(list):
        pass
    chamadas = Chamadas()

    def chama(voz_id, corpo):
        chamadas.append(corpo["seed"])
        if chama.falha_em == len(chamadas):
            raise RuntimeError("HTTP 429")
        t = corpo["text"]
        n = len(t)
        return {"audio_base64": b64, "alignment": {"characters": list(t),
                "character_start_times_seconds": [i / n for i in range(n)],
                "character_end_times_seconds": [(i + 1) / n for i in range(n)]}}

    chama.falha_em = None
    monkeypatch.setattr(gera, "_chama", chama)
    monkeypatch.setenv("VOZ_CACHE_DIR", str(tmp_path / "cache"))
    chamadas.fn = chama
    return chamadas


def portoes(monkeypatch, resultados):
    avals = iter(resultados)
    monkeypatch.setattr(voz, "avalia", lambda *a: {"passou": next(avals), "motivo": "texto", "erros_texto": []})


def roda(roteiro, out):
    return voz.main([str(roteiro), str(out), "--perfil", "civitasly"])


def test_para_na_primeira(monkeypatch, api, roteiro, tmp_path):
    portoes(monkeypatch, [True])
    assert roda(roteiro, tmp_path / "o") == 0
    assert len(api) == 1
    pals = json.loads((tmp_path / "o/palavras.json").read_text())
    assert len(pals) == len(TEXTO.split())


def test_reroda_apos_passar_custa_zero(monkeypatch, api, roteiro, tmp_path):
    portoes(monkeypatch, [True, True])
    roda(roteiro, tmp_path / "o")
    roda(roteiro, tmp_path / "o")
    assert len(api) == 1


def test_teto_e_caminhos_dos_takes(monkeypatch, api, roteiro, tmp_path):
    portoes(monkeypatch, [False] * 3)
    assert roda(roteiro, tmp_path / "o") == 2
    assert len(api) == 3 and len(set(api)) == 3
    rel = json.loads((tmp_path / "o/relatorio.json").read_text())
    assert rel["escolhida"] is None and not (tmp_path / "o/voz.mp3").exists()
    for i, ver in enumerate(rel["versoes"], 1):
        assert ver["mp3"] == str(tmp_path / "o/versoes" / f"v{i}.mp3")
        assert (tmp_path / "o/versoes" / f"v{i}.mp3").stat().st_size > 0


def test_saida_velha_some_apos_falha(monkeypatch, api, roteiro, tmp_path):
    out = tmp_path / "o"
    portoes(monkeypatch, [True])
    roda(roteiro, out)
    assert (out / "voz.mp3").exists()
    portoes(monkeypatch, [False] * 3)
    assert roda(roteiro, out) == 2
    assert not (out / "voz.mp3").exists() and not (out / "palavras.json").exists()
    assert json.loads((out / "relatorio.json").read_text())["escolhida"] is None


def test_erro_na_versao_2_deixa_relatorio(monkeypatch, api, roteiro, tmp_path):
    out = tmp_path / "o"
    portoes(monkeypatch, [True])
    roda(roteiro, out)  # deixa saida velha
    monkeypatch.setenv("VOZ_CACHE_DIR", str(tmp_path / "cache3"))
    api.clear(); api.fn.falha_em = 2
    portoes(monkeypatch, [False])
    assert roda(roteiro, out) == 1
    rel = json.loads((out / "relatorio.json").read_text())
    assert rel["escolhida"] is None and "429" in rel["erro"] and len(rel["versoes"]) == 2
    assert not (out / "voz.mp3").exists()
