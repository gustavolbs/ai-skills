import base64, json, subprocess
import pytest
import banco, gera, voz
from test_monta import ALIAS, TAKE2, _take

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


@pytest.fixture(autouse=True)
def banco_tmp(monkeypatch, tmp_path):
    """Nenhum teste toca o banco real."""
    monkeypatch.setenv("VOZ_BANCO", str(tmp_path / "banco.sqlite"))
    return tmp_path / "banco.sqlite"


def banco_com_frase(banco_tmp, tmp_path):
    con = banco.abre(banco_tmp)
    _take(con, tmp_path / "t2.mp3", TAKE2, 1.5)
    return con


def espia_gera(monkeypatch):
    chamadas, real = [], gera.gera
    def f(texto, perfil, semente, cache):
        chamadas.append((texto, semente))
        return real(texto, perfil, semente, cache)
    monkeypatch.setattr(voz, "gera", f)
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


def roteiro_de(tmp_path, texto):
    p = tmp_path / "rb.md"
    p.write_text(f"> {texto}\n")
    return p


def test_perfil_com_banco_gera_so_o_que_falta(monkeypatch, api, banco_tmp, tmp_path):
    banco_com_frase(banco_tmp, tmp_path)
    chamadas = espia_gera(monkeypatch)
    portoes(monkeypatch, [True])
    out = tmp_path / "o"
    assert roda(roteiro_de(tmp_path, "É só conferir e confirmar. Frase nova."), out) == 0
    assert chamadas == [("Frase nova.", 1)]
    rel = json.loads((out / "relatorio.json").read_text())
    assert rel["trechos_do_banco"] == ["É só conferir e confirmar."] and rel["creditos_economizados"] > 0
    assert rel["banco_erro"] is None and len(rel["takes"]) == 2 and len(rel["emendas"]) == 1
    assert (out / "voz.mp3").stat().st_size > 0 and (out / "palavras.json").exists()


def test_reprovou_versao_seguinte_gera_texto_inteiro(monkeypatch, api, banco_tmp, tmp_path):
    banco_com_frase(banco_tmp, tmp_path)
    chamadas = espia_gera(monkeypatch)
    portoes(monkeypatch, [False, True])
    assert roda(roteiro_de(tmp_path, "É só conferir e confirmar. Frase nova."), tmp_path / "o") == 0
    assert chamadas == [("Frase nova.", 1), ("É só conferir e confirmar. Frase nova.", 2)]  # ruling: montagem reprovada -> geracao completa


def test_take_novo_entra_no_banco(monkeypatch, api, banco_tmp, roteiro, tmp_path):
    portoes(monkeypatch, [True])
    assert voz.main([str(roteiro), str(tmp_path / "o"), "--perfil", "urbanify"]) == 0
    con = banco.abre(banco_tmp)
    assert con.execute("select marca, passou, modelo from take").fetchall() == [
        ("urbanify", 1, gera.le_perfil("urbanify")["modelo"])]
    assert json.loads((tmp_path / "o/relatorio.json").read_text())["trechos_do_banco"] == []


def test_erro_no_banco_nao_derruba(monkeypatch, api, roteiro, tmp_path):
    def quebra(*a, **k):
        raise OSError("disco cheio")
    monkeypatch.setattr(voz, "indexa", quebra)
    portoes(monkeypatch, [True])
    assert roda(roteiro, tmp_path / "o") == 0
    assert (tmp_path / "o/voz.mp3").stat().st_size > 0
    assert "OSError" in json.loads((tmp_path / "o/relatorio.json").read_text())["banco_erro"]


def test_falha_na_montagem_cai_para_geracao_completa(monkeypatch, api, banco_tmp, tmp_path, capsys):
    banco_com_frase(banco_tmp, tmp_path)
    def quebra(*a, **k):
        raise RuntimeError("ffmpeg caiu")
    monkeypatch.setattr(voz, "junta", quebra)
    indexados, real_indexa = [], voz.indexa

    def espia_indexa(con, mp3, palavras, **k):
        indexados.append((palavras, k["passou"]))
        return real_indexa(con, mp3, palavras, **k)
    monkeypatch.setattr(voz, "indexa", espia_indexa)
    chamadas = espia_gera(monkeypatch)
    portoes(monkeypatch, [True])
    texto = "É só conferir e confirmar. Frase nova."
    out = tmp_path / "o"
    assert roda(roteiro_de(tmp_path, texto), out) == 0
    assert chamadas[-1] == (texto, 1)
    rel = json.loads((out / "relatorio.json").read_text())
    assert "RuntimeError" in rel["banco_erro"] and rel["trechos_do_banco"] == []
    assert "banco_erro: RuntimeError: ffmpeg caiu" in capsys.readouterr().out
    # a frase gerada já foi paga: entra no banco (passou False) antes da geração completa (passou True)
    assert [(" ".join(p[0] for p in pal), ok) for pal, ok in indexados] == [
        ("Frase nova.", False), (texto, True)]


def test_montagem_reprovada_cai_para_geracao_completa(monkeypatch, api, banco_tmp, tmp_path):
    banco_com_frase(banco_tmp, tmp_path)
    chamadas = espia_gera(monkeypatch)
    portoes(monkeypatch, [False, True, True])
    out = tmp_path / "o"
    assert roda(roteiro_de(tmp_path, "É só conferir e confirmar."), out) == 0
    assert chamadas == [("É só conferir e confirmar.", 2)]
    rel = json.loads((out / "relatorio.json").read_text())
    assert rel["escolhida"] == 2 and "reprovada" in rel["banco_erro"] and rel["trechos_do_banco"] == []
    assert (out / "voz.mp3").stat().st_size > 0


def test_sem_cobertura_usa_fluxo_normal_e_cache(monkeypatch, api, banco_tmp, roteiro, tmp_path):
    portoes(monkeypatch, [True, True])
    roda(roteiro, tmp_path / "o1")  # texto inteiro entra no cache
    n = len(api)
    chamadas = espia_gera(monkeypatch)
    roda(roteiro, tmp_path / "o2")
    assert len(api) == n and chamadas == [(TEXTO, 1)]


def test_voz_nunca_aprova_e_aprova_cli_aprova(monkeypatch, api, banco_tmp, tmp_path):
    banco_com_frase(banco_tmp, tmp_path)
    espia_gera(monkeypatch)
    portoes(monkeypatch, [True])
    out = tmp_path / "o"
    assert roda(roteiro_de(tmp_path, "É só conferir e confirmar. Frase nova."), out) == 0
    rel = json.loads((out / "relatorio.json").read_text())
    con = banco.abre(banco_tmp)
    assert con.execute("select count(*) from take where aprovado=1").fetchone()[0] == 0
    assert len(rel["takes"]) == 2
    assert banco.main(["aprova", str(out)]) == 0
    aprovados = {h for h, in con.execute("select hash from take where aprovado=1")}
    assert aprovados == set(rel["takes"])


def test_geracao_completa_em_perfil_banco_lista_take_e_aprova(monkeypatch, api, banco_tmp, tmp_path):
    espia_gera(monkeypatch)
    portoes(monkeypatch, [True])
    out = tmp_path / "o"
    assert roda(roteiro_de(tmp_path, "Frase totalmente nova aqui."), out) == 0
    rel = json.loads((out / "relatorio.json").read_text())
    assert len(rel["takes"]) == 1
    con = banco.abre(banco_tmp)
    assert con.execute("select hash, aprovado from take").fetchall() == [(rel["takes"][0], 0)]
    assert banco.main(["aprova", str(out)]) == 0
    assert con.execute("select aprovado from take").fetchone()[0] == 1


def test_fallback_lista_take_gerado(monkeypatch, api, banco_tmp, tmp_path):
    banco_com_frase(banco_tmp, tmp_path)
    espia_gera(monkeypatch)
    portoes(monkeypatch, [False, True])
    out = tmp_path / "o"
    assert roda(roteiro_de(tmp_path, "É só conferir e confirmar. Frase nova."), out) == 0
    rel = json.loads((out / "relatorio.json").read_text())
    assert len(rel["takes"]) == 1 and rel["emendas"] == []
