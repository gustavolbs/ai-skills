import json
import subprocess

import numpy as np
import pytest
import soundfile as sf

from banco import abre, aprova, busca, carrega, emenda_ruim, indexa, main, marca_vence

SR = 16000
KW = dict(projeto="t", marca="civitasly", modelo="m", voz="v", passou=True)


def tom(dur, amp=0.5, f=200):
    t = np.arange(int(SR * dur)) / SR
    return (amp * np.sin(2 * np.pi * f * t)).astype(np.float32)


def zeros(dur):
    return np.zeros(int(SR * dur), dtype=np.float32)


def faz_mp3(caminho, audio):
    wav = caminho.with_suffix(".wav")
    sf.write(str(wav), audio, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), str(caminho)], check=True)
    wav.unlink()
    return caminho


@pytest.fixture
def banco(tmp_path):
    return abre(tmp_path / "banco.sqlite")


@pytest.fixture
def take_sintetico(tmp_path):
    mp3 = faz_mp3(tmp_path / "a.mp3", np.concatenate([tom(0.5), zeros(0.12), tom(0.7)]))
    pal = [["Agora,", 0.0, 0.45], ["é", 0.65, 0.8], ["só", 0.8, 1.0], ["conferir.", 1.0, 1.25]]
    return mp3, pal


@pytest.fixture
def take_ciivitasli(tmp_path):
    mp3 = faz_mp3(tmp_path / "b.mp3", tom(1.0))
    return mp3, [["Baixe", 0.0, 0.3], ["o", 0.3, 0.4], ["Ciivitas-lí.", 0.4, 0.95]]


@pytest.fixture
def take_preco(tmp_path):
    mp3 = faz_mp3(tmp_path / "c.mp3", tom(1.0))
    return mp3, [["Custa", 0.0, 0.2], ["noventa", 0.2, 0.5], ["e", 0.5, 0.6], ["sete", 0.6, 0.8], ["reais.", 0.8, 0.95]]


def test_indexa_cria_unidades_e_frases(banco, take_sintetico):
    tid = indexa(banco, *take_sintetico, **KW)
    us = banco.execute("select texto, posicao, rotulo from unidade where take_id=? order by ordem", (tid,)).fetchall()
    assert [u[0] for u in us] == ["Agora,", "é só conferir."]
    assert us[-1][1] == "fecha"
    assert us[0][1] == "abre"
    assert banco.execute("select count(*) from frase").fetchone()[0] == 1


def test_indexa_e_idempotente(banco, take_sintetico):
    a = indexa(banco, *take_sintetico, **KW)
    assert indexa(banco, *take_sintetico, **KW) == a
    assert banco.execute("select count(*) from take").fetchone()[0] == 1
    assert banco.execute("select count(*) from unidade").fetchone()[0] == 2


def test_busca_por_texto_ignora_acento(banco, take_sintetico):
    indexa(banco, *take_sintetico, **KW)
    r = busca(banco, "e so conferir")[0]
    assert r["texto"] == "é só conferir."
    assert r["take"] == "a"


def test_busca_acha_frase_com_varias_unidades(banco, take_sintetico):
    indexa(banco, *take_sintetico, **KW)
    r = busca(banco, "agora e so conferir")
    assert r[0]["tipo"] == "frase" and r[0]["texto"] == "Agora, é só conferir."
    assert abs(r[0]["ini"] - 0.0) < 0.05 and r[0]["fim"] > 1.2
    assert {x["tipo"] for x in busca(banco, "e so conferir")} == {"unidade", "frase"}


def test_carrega_usa_voz_cache_dir(banco, tmp_path, monkeypatch, take_sintetico):
    cache = tmp_path / "c2"
    cache.mkdir()
    (cache / "aaaa.mp3").write_bytes(take_sintetico[0].read_bytes())
    (cache / "aaaa.palavras.json").write_text(json.dumps(take_sintetico[1]))
    monkeypatch.setenv("VOZ_CACHE_DIR", str(cache))
    mapa = {"alias": {}, "takes": {"aaaa": {"projeto": "t", "marca": "civitasly", "modelo": "m", "voz": "v", "passou": True}}}
    assert carrega(banco, mapa=mapa) == {"indexados": 1, "pulados": 0}


def test_busca_filtra_marca(banco, take_sintetico):
    indexa(banco, *take_sintetico, **KW)
    assert busca(banco, "e so conferir", marca="urbanify") == []


def test_alias_casa_grafia_antiga(banco, take_ciivitasli):
    indexa(banco, *take_ciivitasli, **KW, alias={"ciivitasli": "civitasly"})
    assert busca(banco, "Baixe o Civitasly")[0]["texto"] == "Baixe o Ciivitas-lí."


def test_preco_marcado_como_vence(banco, take_preco):
    indexa(banco, *take_preco, **KW)
    r = busca(banco, "noventa e sete reais")
    assert r and all(x["vence"] for x in r)


def test_aprova_vence_e_emenda_ruim(banco, take_sintetico):
    tid = indexa(banco, *take_sintetico, **KW)
    h = banco.execute("select hash from take where id=?", (tid,)).fetchone()[0]
    aprova(banco, [h])
    assert banco.execute("select aprovado from take where id=?", (tid,)).fetchone()[0] == 1
    uid = banco.execute("select id from unidade where take_id=? limit 1", (tid,)).fetchone()[0]
    marca_vence(banco, uid)
    assert banco.execute("select vence from unidade where id=?", (uid,)).fetchone()[0] == 1
    banco.execute("insert into emenda(narracao, unidade_a, unidade_b) values('n', ?, ?)", (uid, uid))
    eid = banco.execute("select id from emenda").fetchone()[0]
    emenda_ruim(banco, eid)
    assert banco.execute("select ruim from emenda where id=?", (eid,)).fetchone()[0] == 1


def test_carga_pula_hash_fora_do_mapa(banco, tmp_path, take_sintetico):
    cache = tmp_path / "cache"
    cache.mkdir()
    for nome in ("aaaa", "bbbb"):
        (cache / f"{nome}.mp3").write_bytes(take_sintetico[0].read_bytes() + nome.encode())
        (cache / f"{nome}.palavras.json").write_text(json.dumps(take_sintetico[1]))
    mapa = {"alias": {}, "takes": {"aaaa": {"projeto": "t", "marca": "civitasly", "modelo": "m", "voz": "v", "passou": True}}}
    assert carrega(banco, cache, mapa) == {"indexados": 1, "pulados": 1}


def test_cli_busca(tmp_path, monkeypatch, capsys, take_sintetico):
    monkeypatch.setenv("VOZ_BANCO", str(tmp_path / "cli.sqlite"))
    indexa(abre(), *take_sintetico, **KW)
    assert main(["busca", "e so conferir"]) == 0
    out = capsys.readouterr().out
    assert "unidade 2 [chamada] é só conferir. (a " in out
    assert "frase 1 [" in out


def test_monta_banco_vazio(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("VOZ_BANCO", str(tmp_path / "nao-existe.sqlite"))
    roteiro = tmp_path / "r.md"
    roteiro.write_text("> Baixe o Civitasly.\n")
    assert main(["monta", str(roteiro), "--perfil", "civitasly"]) == 0
    out = capsys.readouterr().out
    assert "0 de" in out and "créditos" in out
    assert not (tmp_path / "nao-existe.sqlite").exists()  # só leitura: não cria o banco


@pytest.fixture
def pasta_rel(tmp_path, monkeypatch, take_sintetico):
    monkeypatch.setenv("VOZ_BANCO", str(tmp_path / "cli.sqlite"))
    con = abre()
    tid = indexa(con, *take_sintetico, **KW)
    h = con.execute("select hash from take where id=?", (tid,)).fetchone()[0]
    u = con.execute("select id from unidade where take_id=?", (tid,)).fetchone()[0]
    ids = [con.execute("insert into emenda(narracao, tempo_s, unidade_a, unidade_b) values('n', ?, ?, ?)",
                       (t, u, u)).lastrowid for t in (2.9, 7.0)]
    con.commit()
    pasta = tmp_path / "saida"
    pasta.mkdir()
    (pasta / "relatorio.json").write_text(json.dumps(
        {"takes": [h], "emendas": [{"id": ids[0], "tempo_s": 2.9}, {"id": ids[1], "tempo_s": 7.0}]}))
    return pasta, con, tid, ids


def test_aprova_marca_takes_do_relatorio(pasta_rel):
    pasta, con, tid, _ = pasta_rel
    assert main(["aprova", str(pasta)]) == 0
    assert con.execute("select aprovado from take where id=?", (tid,)).fetchone()[0] == 1


def test_emenda_ruim_pega_a_mais_proxima(pasta_rel):
    pasta, con, _, ids = pasta_rel
    assert main(["emenda-ruim", str(pasta), "3.1"]) == 0
    assert [r[0] for r in con.execute("select id from emenda where ruim=1")] == [ids[0]]


def test_emenda_ruim_longe_de_tudo_erro(pasta_rel):
    pasta, con, _, _ = pasta_rel
    assert main(["emenda-ruim", str(pasta), "20"]) == 2
    assert con.execute("select count(*) from emenda where ruim=1").fetchone()[0] == 0


def test_aprova_sem_relatorio_erro(tmp_path, monkeypatch):
    monkeypatch.setenv("VOZ_BANCO", str(tmp_path / "x.sqlite"))
    assert main(["aprova", str(tmp_path)]) == 2


def test_emenda_ruim_lado_gerado_avisa_que_nao_bloqueia(pasta_rel, capsys):
    pasta, con, _, ids = pasta_rel
    con.execute("update emenda set unidade_b=NULL where id=?", (ids[0],))
    con.commit()
    assert main(["emenda-ruim", str(pasta), "2.9"]) == 0
    out = capsys.readouterr().out
    assert "marcada como ruim" in out and "gerada inteira" in out
    assert con.execute("select ruim from emenda where id=?", (ids[0],)).fetchone()[0] == 1


def test_indexa_hash_conhecido_sobe_passou_e_nunca_desce(banco, take_sintetico):
    tid = indexa(banco, *take_sintetico, **{**KW, "passou": False})
    assert banco.execute("select passou from take where id=?", (tid,)).fetchone()[0] == 0
    assert indexa(banco, *take_sintetico, **KW) == tid
    assert banco.execute("select passou from take where id=?", (tid,)).fetchone()[0] == 1
    indexa(banco, *take_sintetico, **{**KW, "passou": False})
    assert banco.execute("select passou from take where id=?", (tid,)).fetchone()[0] == 1


def test_pyin_roda_fora_da_transacao_e_banco_espera_30s(tmp_path, monkeypatch, take_sintetico):
    import banco as b
    con = abre(tmp_path / "t.sqlite")
    assert con.execute("pragma busy_timeout").fetchone()[0] == 30000
    real, vistos = b.entonacao, []

    def espia(*a, **k):
        vistos.append(con.in_transaction)
        return real(*a, **k)
    monkeypatch.setattr(b, "entonacao", espia)
    indexa(con, *take_sintetico, **KW)
    assert vistos and not any(vistos)


def test_cli_monta_mostra_nome_do_take_e_nao_o_hash(tmp_path, monkeypatch, capsys):
    from test_monta import TAKE2, _take
    monkeypatch.setenv("VOZ_BANCO", str(tmp_path / "m.sqlite"))
    con = abre()
    _take(con, tmp_path / "meutake.mp3", TAKE2, 1.5)
    h = con.execute("select hash from take").fetchone()[0]
    roteiro = tmp_path / "r.md"
    roteiro.write_text("> É só conferir e confirmar.\n")
    assert main(["monta", str(roteiro), "--perfil", "civitasly"]) == 0
    out = capsys.readouterr().out
    assert "(meutake)" in out and h not in out
