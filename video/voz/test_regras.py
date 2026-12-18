import json
import regras


def f(t, p=None):
    return regras.fala(t, p or {})


def test_dinheiro():
    assert f("R$ 97,00") == "noventa e sete reais"
    assert f("R$ 1.250,50") == "mil duzentos e cinquenta reais e cinquenta centavos"


def test_porcentagem():
    assert f("30%") == "trinta por cento"


def test_horas_e_datas():
    assert f("14h") == "catorze horas"
    assert f("14h30") == "catorze e trinta"
    assert f("18/12") == "dezoito de dezembro"


def test_abreviaturas():
    assert f("Dr. Silva, Dra. Ana, Sr. Lima, Sra. Lima, nº 5") == \
        "doutor Silva, doutora Ana, senhor Lima, senhora Lima, número 5"


def test_simbolos_e_emoji():
    assert f("⬤ Pronto ✅ → ok & fim") == "Pronto ok e fim"


def test_dominios():
    assert f("Acesse civitasly.com.") == "Acesse civitasly ponto com."
    assert f("site.com.br") == "site ponto com ponto br"


def test_perfil_vence_o_padrao():
    assert f("Dr. Silva", {"Dr.": "dóctor"}) == "dóctor Silva"
    assert f("custa R$ 97", {"R$": "reais"}) == "custa reais 97"


def test_paragrafos_preservados():
    assert f("Oi.\n\nTchau ✅.") == "Oi.\n\nTchau."


def test_padrao_json_existe():
    d = json.loads((regras.AQUI / "perfis" / "padrao.json").read_text())
    assert "mapa" in d and "remover" in d
