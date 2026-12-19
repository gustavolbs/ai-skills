"""Busca de noticias no Google News (RSS): filtro de 24h, repetidas e ja usadas."""
import re
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
from urllib.parse import quote


def url(termo: str) -> str:
    return (f"https://news.google.com/rss/search?q={quote(termo)}+when:1d"
            "&hl=pt-BR&gl=BR&ceid=BR:pt-419")


def chave(titulo: str) -> str:
    titulo = titulo.rsplit(" - ", 1)[0]  # o Google poe " - <fonte>" no fim
    sem_acento = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode()
    return " ".join(re.findall(r"[a-z0-9]+", sem_acento.lower()))


def le_rss(xml: str, termo: str) -> list[dict]:
    itens = []
    for it in ET.fromstring(xml).iter("item"):
        try:
            data = parsedate_to_datetime(it.findtext("pubDate", ""))
        except (TypeError, ValueError):
            continue
        if data.tzinfo is None:
            continue
        src = it.find("source")
        itens.append({"titulo": (it.findtext("title") or "").strip(),
                      "fonte": (it.findtext("source") or "").strip(),
                      "site": ((src.get("url") if src is not None else "") or "").strip(),
                      "link": (it.findtext("link") or "").strip(),
                      "data": data.isoformat()})
    return itens


def _baixa(u: str) -> str:
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8")


def busca(termos: list[str], agora: datetime, baixa=None) -> list[dict]:
    baixa = baixa or _baixa
    itens, falhas = [], 0
    for termo in termos:
        try:
            itens += le_rss(baixa(url(termo)), termo)
        except Exception:  # um termo ruim (decode, leitura parcial) não custa o dia da marca
            falhas += 1
    if termos and falhas == len(termos):
        raise RuntimeError("busca de notícias falhou")
    janela = [i for i in itens if agora - timedelta(hours=24) <= datetime.fromisoformat(i["data"]) <= agora]
    janela.sort(key=lambda i: datetime.fromisoformat(i["data"]), reverse=True)
    links, chaves, out = set(), set(), []
    for i in janela:
        k = chave(i["titulo"])
        if i["link"] in links or k in chaves:
            continue
        links.add(i["link"])
        chaves.add(k)
        out.append(i)
    return out


def _da_marca(eventos: list[dict], marca: str) -> list[dict]:
    return [e for e in eventos if e.get("tipo") == "noticia" and e.get("marca") == marca]


def novas(itens: list[dict], eventos: list[dict], marca: str, prioridade: list[str], limite: int) -> list[dict]:
    usadas_ = _da_marca(eventos, marca)
    links = {e["link"] for e in usadas_}
    chaves = {e["chave"] for e in usadas_}
    livres = [i for i in itens if i["link"] not in links and chave(i["titulo"]) not in chaves]
    palavras = [p.lower() for p in prioridade]
    livres.sort(key=lambda i: not any(p in i["titulo"].lower() for p in palavras))  # estavel
    return livres[:limite]


def usadas(eventos: list[dict], marca: str, n: int = 20) -> list[dict]:
    return [{k: e.get(k, "") for k in ("titulo", "fonte", "link", "data")}
            for e in _da_marca(eventos, marca)[-n:]]
