from datetime import datetime, timedelta, timezone

import pytest

import noticias

FUSO = timezone(timedelta(hours=-3))
AGORA = datetime(2026, 12, 19, 7, 0, tzinfo=FUSO)


def _item(titulo, link, data, fonte="InfoMoney"):
    d = "" if data is None else f"<pubDate>{data}</pubDate>"
    return f"<item><title>{titulo}</title><link>{link}</link>{d}<source>{fonte}</source></item>"


def _rss(*itens):
    return f"<rss><channel>{''.join(itens)}</channel></rss>"


# 18/12/2026 08:00 -03:00 = 11:00 GMT; 06:00 -03:00 = 09:00 GMT
D_OK = "Fri, 18 Dec 2026 11:00:00 GMT"
D_VELHA = "Fri, 18 Dec 2026 09:00:00 GMT"


def test_le_rss_ignora_sem_data():
    xml = _rss(_item("A", "http://a", None), _item("B", "http://b", "xx"), _item("C - Fonte", "http://c", D_OK, "Fonte"))
    itens = noticias.le_rss(xml, "juros")
    assert [i["link"] for i in itens] == ["http://c"]
    assert itens[0]["titulo"] == "C - Fonte"
    assert itens[0]["fonte"] == "Fonte"
    assert datetime.fromisoformat(itens[0]["data"]).utcoffset() is not None


def test_busca_so_ultimas_24h():
    xml = _rss(_item("Nova", "http://n", D_OK), _item("Velha", "http://v", D_VELHA))
    itens = noticias.busca(["juros"], AGORA, baixa=lambda u: xml)
    assert [i["link"] for i in itens] == ["http://n"]


def test_busca_tira_repetidas():
    x1 = _rss(_item("Juros caem - InfoMoney", "http://a", D_OK), _item("Outra", "http://b", D_OK))
    x2 = _rss(_item("Juros caem - Valor", "http://c", D_OK, "Valor"), _item("Outra", "http://b", D_OK))
    xmls = {noticias.url("t1"): x1, noticias.url("t2"): x2}
    itens = noticias.busca(["t1", "t2"], AGORA, baixa=xmls.__getitem__)
    assert sorted(i["link"] for i in itens) == ["http://a", "http://b"]


def test_busca_ordena_mais_nova_primeiro():
    xml = _rss(_item("Velha", "http://v", D_OK), _item("Nova", "http://n", "Fri, 18 Dec 2026 20:00:00 GMT"))
    assert [i["link"] for i in noticias.busca(["t"], AGORA, baixa=lambda u: xml)] == ["http://n", "http://v"]


def test_busca_termo_falho_nao_derruba():
    xml = _rss(_item("Nova", "http://n", D_OK))

    def baixa(u):
        if u == noticias.url("ruim"):
            raise OSError("fora")
        return xml

    assert len(noticias.busca(["ruim", "bom"], AGORA, baixa=baixa)) == 1


def test_busca_todos_falham_levanta():
    def baixa(u):
        raise OSError("fora")

    with pytest.raises(RuntimeError, match="busca de notícias falhou"):
        noticias.busca(["a", "b"], AGORA, baixa=baixa)


def test_url():
    assert noticias.url("juros caem") == (
        "https://news.google.com/rss/search?q=juros%20caem+when:1d&hl=pt-BR&gl=BR&ceid=BR:pt-419")


def test_chave_tira_sufixo_e_acento():
    assert noticias.chave("Juros do financiamento caem - InfoMoney") == noticias.chave("Juros do Financiamento CAEM")
    assert noticias.chave("Ação, já!") == "acao ja"


def _ev(marca, link, titulo="T"):
    return {"tipo": "noticia", "marca": marca, "link": link, "chave": noticias.chave(titulo),
            "titulo": titulo, "fonte": "F", "data": "d"}


def test_novas_tira_usadas_e_prioriza():
    itens = [{"titulo": f"t{i}", "fonte": "f", "link": f"http://{i}", "data": "d"} for i in range(4)]
    itens[3]["titulo"] = "Aracaju cresce"
    ev = [_ev("civitasly", "http://0", "t0"), _ev("urbanify", "http://1", "t1")]
    r = noticias.novas(itens, ev, "civitasly", ["aracaju"], 2)
    assert [i["link"] for i in r] == ["http://3", "http://1"]


def test_usadas_por_marca():
    ev = [_ev("civitasly", f"http://{i}", f"t{i}") for i in range(5)] + [_ev("urbanify", "http://u")]
    r = noticias.usadas(ev, "civitasly", 3)
    assert [i["link"] for i in r] == ["http://2", "http://3", "http://4"]
    assert set(r[0]) == {"titulo", "fonte", "link", "data"}


def test_le_rss_guarda_site_ou_vazio():
    com = "<item><title>A</title><link>http://a</link><pubDate>%s</pubDate><source url=\"https://valor.globo.com\">Valor</source></item>" % D_OK
    itens = noticias.le_rss(_rss(com, _item("B", "http://b", D_OK)), "t")
    assert [i["site"] for i in itens] == ["https://valor.globo.com", ""]


def test_busca_um_termo_com_erro_qualquer_nao_derruba_os_outros():
    xml = _rss(_item("Nova", "http://n", D_OK))

    def baixa(u):
        if u == noticias.url("ruim"):
            raise ValueError("decode")
        return xml

    assert [i["link"] for i in noticias.busca(["ruim", "bom"], AGORA, baixa=baixa)] == ["http://n"]
