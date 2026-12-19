import librosa
import numpy as np
import pytest

from banco import _hash, abre, aprova, indexa
from monta import CREDITO_POR_CHAR, junta, planeja, relatorio_texto
from test_banco import KW, faz_mp3, tom, zeros

PERFIL = {"modelo": "eleven_flash_v2_5", "pronuncia": {"Civitasly": "Ciivitas-lí"}}
ALIAS = {"ciivitasli": "civitasly"}
TAKE1 = [["Agora,", 0.0, 0.45], ["no", 0.65, 0.8], ["Ciivitas-lí,", 0.8, 1.2], ["você", 1.2, 1.5],
         ["manda", 1.5, 1.8], ["um", 1.8, 1.95], ["áudio.", 1.95, 2.55]]
TAKE2 = [["É", 0.0, 0.2], ["só", 0.2, 0.4], ["conferir", 0.4, 0.9], ["e", 0.9, 1.0], ["confirmar.", 1.0, 1.45],
         ["Baixe", 1.65, 1.95], ["o", 1.95, 2.05], ["Ciivitas-lí.", 2.05, 2.6]]


def _take(con, caminho, palavras, pausa_em, amp=0.5, **kw):
    """Take sintético de 2,62 s com uma pausa de 120 ms em pausa_em; amp muda os bytes (e o hash)."""
    audio = np.concatenate([tom(pausa_em, amp), zeros(0.12), tom(2.5 - pausa_em, amp)])
    return indexa(con, faz_mp3(caminho, audio), palavras, alias=ALIAS, **{**KW, **kw})


@pytest.fixture
def banco2(tmp_path):
    con = abre(tmp_path / "banco.sqlite")
    _take(con, tmp_path / "t1.mp3", TAKE1, 0.5)
    _take(con, tmp_path / "t2.mp3", TAKE2, 1.5)
    _take(con, tmp_path / "urb.mp3", TAKE1, 0.5, amp=0.45, marca="urbanify")
    return con


@pytest.fixture
def banco2_com_copia_aprovada(banco2, tmp_path):
    tid = _take(banco2, tmp_path / "t2-copia.mp3", TAKE2, 1.5, amp=0.48)
    aprova(banco2, [banco2.execute("select hash from take where id=?", (tid,)).fetchone()[0]])
    return banco2


def take_de(con, p):
    uid = p["frases"][0]["pedacos"][0]["unidades"][0]
    return con.execute("select t.hash from unidade u join take t on t.id=u.take_id where u.id=?", (uid,)).fetchone()[0]


def unidade(con, texto, marca="civitasly"):
    return con.execute("select u.id from unidade u join take t on t.id=u.take_id where u.texto=? and t.marca=?",
                       (texto, marca)).fetchone()[0]


def tipo(p, i=0):
    return p["frases"][i]["pedacos"][0]["tipo"]


def test_frase_inteira_vem_do_banco(banco2):
    p = planeja(banco2, "É só conferir e confirmar.", PERFIL, "civitasly")
    assert p["frases"][0]["pedacos"][0]["tipo"] == "banco" and p["creditos_gerar"] == 0


def test_alias_casa_marca_escrita_com_take_falado(banco2):
    p = planeja(banco2, "Agora, no Civitasly, você manda um áudio.", PERFIL, "civitasly")
    assert tipo(p) == "banco" and len(p["frases"][0]["pedacos"][0]["unidades"]) == 2
    assert p["frases"][0]["falado"] == "Agora, no Ciivitas-lí, você manda um áudio."


def test_cobertura_parcial_gera_frase_inteira(banco2):
    p = planeja(banco2, "Agora, no Civitasly, você fecha o aluguel.", PERFIL, "civitasly")
    assert p["frases"][0]["pedacos"] == [{"tipo": "gerar", "texto": "Agora, no Civitasly, você fecha o aluguel."}]


def test_junta_unidades_de_takes_diferentes_so_em_pausa(banco2):
    p = planeja(banco2, "Agora, é só conferir e confirmar.", PERFIL, "civitasly")
    ids = p["frases"][0]["pedacos"][0]["unidades"]
    assert len(ids) == 2  # "Agora," do take 1 + "é só conferir e confirmar." do take 2


def test_unidade_que_fecha_nao_vai_no_meio(banco2):
    # "Baixe o Civitasly." fecha frase; não pode cobrir o começo de "Baixe o Civitasly hoje."
    p = planeja(banco2, "Baixe o Civitasly hoje.", PERFIL, "civitasly")
    assert p["frases"][0]["pedacos"][0]["tipo"] == "gerar"


def test_suspensao_nunca_no_fim_e_pergunta_pede_pergunta(banco2):
    assert tipo(planeja(banco2, "Agora.", PERFIL, "civitasly")) == "gerar"
    assert tipo(planeja(banco2, "É só conferir e confirmar?", PERFIL, "civitasly")) == "gerar"


def test_frase_do_roteiro_comeca_so_em_unidade_que_abre_frase(banco2):
    # "no Ciivitas-lí, você manda um áudio." começa no meio da frase do take 1
    assert tipo(planeja(banco2, "No Civitasly, você manda um áudio.", PERFIL, "civitasly")) == "gerar"


def test_unidade_que_atravessa_duas_frases_nao_serve(tmp_path):
    con = abre(tmp_path / "b.sqlite")
    mp3 = faz_mp3(tmp_path / "x.mp3", tom(2.7))  # sem pausa: uma unidade só com duas frases
    indexa(con, mp3, TAKE2, alias=ALIAS, **KW)
    assert tipo(planeja(con, "É só conferir e confirmar. Baixe o Civitasly.", PERFIL, "civitasly")) == "gerar"


def test_ignora_outra_marca(banco2):
    texto = "Agora, no Civitasly, você manda um áudio."
    assert tipo(planeja(banco2, texto, PERFIL, "urbanify")) == "banco"
    banco2.execute("update take set marca='outra' where marca='civitasly'")
    assert tipo(planeja(banco2, texto, PERFIL, "civitasly")) == "gerar"


def test_ignora_vence(banco2):
    banco2.execute("update unidade set vence=1 where id=?", (unidade(banco2, "É só conferir e confirmar."),))
    assert tipo(planeja(banco2, "É só conferir e confirmar.", PERFIL, "civitasly")) == "gerar"


def test_ignora_take_reprovado(banco2):
    banco2.execute("update take set passou=0 where id=(select take_id from unidade where id=?)",
                   (unidade(banco2, "É só conferir e confirmar."),))
    assert tipo(planeja(banco2, "É só conferir e confirmar.", PERFIL, "civitasly")) == "gerar"


def test_ignora_emenda_ruim(banco2):
    a, b = unidade(banco2, "Agora,"), unidade(banco2, "É só conferir e confirmar.")
    banco2.execute("insert into emenda(narracao, unidade_a, unidade_b, ruim) values('n', ?, ?, 1)", (a, b))
    assert tipo(planeja(banco2, "Agora, é só conferir e confirmar.", PERFIL, "civitasly")) == "gerar"


def test_emenda_ruim_com_lado_gerado_tira_a_unidade_do_banco(banco2):
    u = unidade(banco2, "É só conferir e confirmar.")
    texto = "É só conferir e confirmar."
    assert tipo(planeja(banco2, texto, PERFIL, "civitasly")) == "banco"
    banco2.execute("insert into emenda(narracao, unidade_a, unidade_b, ruim) values('n', ?, NULL, 1)", (u,))
    assert tipo(planeja(banco2, texto, PERFIL, "civitasly")) == "gerar"


def test_prefere_take_aprovado(banco2_com_copia_aprovada):
    p = planeja(banco2_com_copia_aprovada, "É só conferir e confirmar.", PERFIL, "civitasly")
    aprovado = banco2_com_copia_aprovada.execute("select hash from take where aprovado=1").fetchone()[0]
    assert take_de(banco2_com_copia_aprovada, p) == aprovado


def test_conta_de_creditos_flash(tmp_path):
    # 100 caracteres a gerar em eleven_flash_v2_5 = 50 créditos
    assert CREDITO_POR_CHAR == {"eleven_flash_v2_5": 0.5, "eleven_turbo_v2_5": 0.5, "eleven_v3": 1, "eleven_v4": 1}
    p = planeja(abre(tmp_path / "vazio.sqlite"), "a" * 99 + ".", PERFIL, "civitasly")
    assert p["caracteres_gerar"] == 100 and p["creditos_gerar"] == 50 and p["cobertura"] == 0
    assert relatorio_texto(p) == ("0 de 1 frases do banco (0% do texto); gerar 1 frases, 100 caracteres = "
                                  "50 créditos; economia 0 créditos")


def test_relatorio_mistura_banco_e_gerar(banco2):
    p = planeja(banco2, "É só conferir e confirmar. Agora, no Civitasly, você fecha o aluguel.", PERFIL, "civitasly")
    assert [tipo(p, 0), tipo(p, 1)] == ["banco", "gerar"]
    falados = [len(f["falado"]) for f in p["frases"]]
    assert p["caracteres_total"] == sum(falados) and p["caracteres_gerar"] == falados[1]
    assert p["creditos_economizados"] == falados[0] * 0.5
    assert relatorio_texto(p).startswith("1 de 2 frases do banco (")


def test_junta_grava_mp3_palavras_e_emendas(banco2, tmp_path):
    p = planeja(banco2, "Agora, é só conferir e confirmar.", PERFIL, "civitasly")
    r = junta(banco2, p, {}, tmp_path / "n.mp3", "teste")
    assert (tmp_path / "n.mp3").stat().st_size > 0
    assert [w for w, *_ in r["palavras"]] == ["Agora,", "é", "só", "conferir", "e", "confirmar."]
    assert all(a <= b for (_, a, _), (_, b, _) in zip(r["palavras"], r["palavras"][1:]))
    assert len(r["emendas"]) == 1 and banco2.execute("select count(*) from emenda").fetchone()[0] == 1
    e = r["emendas"][0]
    assert set(e) == {"id", "tempo_s", "salto_db", "salto_st", "pausa_s", "modelo_a", "modelo_b"}
    assert 0.4 < e["tempo_s"] < 0.6 and abs(e["salto_db"]) < 3 and 0.03 < e["pausa_s"] < 0.2
    assert len(r["takes"]) == 2
    a, sr = librosa.load(str(tmp_path / "n.mp3"), sr=None)
    assert sr == 44100 and abs(len(a) / sr - r["palavras"][-1][2]) < 0.3


def test_junta_frase_gerada_aparada_e_emenda_sem_unidade(banco2, tmp_path):
    texto = "É só conferir e confirmar. Agora, no Civitasly, você fecha o aluguel."
    p = planeja(banco2, texto, PERFIL, "civitasly")
    gerada = p["frases"][1]
    mp3 = faz_mp3(tmp_path / "g.mp3", np.concatenate([zeros(0.3), tom(1.6), zeros(0.4)]))
    toks = gerada["falado"].split()
    pal = [(w, 0.3 + i * 0.2, 0.3 + (i + 1) * 0.2) for i, w in enumerate(toks)]
    r = junta(banco2, p, {gerada["texto"]: {"mp3": mp3, "palavras": pal}}, tmp_path / "n.mp3", "teste2")
    assert [w for w, *_ in r["palavras"]] == p["frases"][0]["falado"].split() + toks
    assert r["takes"][-1] == _hash(mp3) and len(r["takes"]) == 2
    ua, ub = banco2.execute("select unidade_a, unidade_b from emenda where narracao='teste2'").fetchone()
    assert ua == unidade(banco2, "É só conferir e confirmar.") and ub is None
    # aparou o silêncio do começo pela metade: a primeira palavra gerada começa ~0,15 s depois da emenda
    n1 = len(p["frases"][0]["falado"].split())
    assert 0.1 < r["palavras"][n1][1] - r["emendas"][0]["tempo_s"] < 0.2
    assert r["emendas"][0]["modelo_b"] == "eleven_flash_v2_5" and r["emendas"][0]["modelo_a"] == "m"


def test_unidade_com_ponto_e_tom_subindo_nao_vai_no_meio(banco2):
    # rótulo suspensão (tom sobe), mas o texto fecha frase no take: não pode ir antes de vírgula
    banco2.execute("update unidade set rotulo='suspensão' where id=?", (unidade(banco2, "É só conferir e confirmar."),))
    assert tipo(planeja(banco2, "É só conferir e confirmar, baixe o Civitasly.", PERFIL, "civitasly")) == "gerar"


def test_emenda_ruim_entre_frases_nao_e_replanejada(banco2):
    texto = "Agora, no Civitasly, você manda um áudio. É só conferir e confirmar."
    p = planeja(banco2, texto, PERFIL, "civitasly")
    assert [f["pedacos"][0]["tipo"] for f in p["frases"]] == ["banco", "banco"]
    a, b = p["frases"][0]["pedacos"][0]["unidades"][-1], p["frases"][1]["pedacos"][0]["unidades"][0]
    banco2.execute("insert into emenda(narracao, unidade_a, unidade_b, ruim) values('n', ?, ?, 1)", (a, b))
    q = planeja(banco2, texto, PERFIL, "civitasly")
    assert [f["pedacos"][0]["tipo"] for f in q["frases"]].count("banco") < 2
