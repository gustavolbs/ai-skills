"""Pauta da semana: horarios vazios, validacao da pauta e proximo horario livre."""
from datetime import date, datetime, timedelta

import registro

DIAS = ["seg", "ter", "qua", "qui", "sex", "sab", "dom"]
PECA_URBANIFY = "post"


def _slots_do_dia(config: dict, dia: date) -> list[dict]:
    posts, nome = config["posts"], DIAS[dia.weekday()]
    iso, out = dia.isoformat(), []
    civ = posts["civitasly"]
    out += [{"marca": "civitasly", "peca": "reel", "data": iso, "hora": h} for h in civ["reel"]]
    if civ["carrossel"]["dia"] == nome:
        out.append({"marca": "civitasly", "peca": "carrossel", "data": iso, "hora": civ["carrossel"]["hora"]})
    urb = posts["urbanify"]
    if nome in urb["dias"]:
        out.append({"marca": "urbanify", "peca": PECA_URBANIFY, "data": iso, "hora": urb["hora"]})
    return out


def horarios(config: dict, segunda: date) -> list[dict]:
    return [s for d in range(7) for s in _slots_do_dia(config, segunda + timedelta(days=d))]


PECAS = ("reel", "carrossel")


def _chave(i: dict) -> tuple:
    peca = i.get("peca")
    if i.get("marca") == "urbanify" and peca in PECAS:
        peca = PECA_URBANIFY  # o slot da Urbanify guarda o placeholder; a pauta escolhe reel ou carrossel
    return (i.get("marca"), peca, i.get("data"), i.get("hora"))


def _mesma_peca(marca: str, a: str, b: str) -> bool:
    return marca == "urbanify" or a == b


def valida(itens: list[dict], config: dict) -> list[str]:
    if not isinstance(itens, list) or not itens:
        return ["pauta deve ser uma lista nao vazia"]
    if not all(isinstance(i, dict) for i in itens):
        return ["pauta deve conter so objetos"]
    try:
        primeiro = date.fromisoformat(itens[0]["data"])
    except (KeyError, ValueError, TypeError):
        return ["item sem data valida"]
    esperados = horarios(config, primeiro - timedelta(days=primeiro.weekday()))
    erros = []
    resta = [_chave(h) for h in esperados]
    for n, i in enumerate(itens, 1):
        c = _chave(i)
        if c in resta:
            resta.remove(c)
        else:
            erros.append(f"item {n} sobrando ou repetido: {c}")
        if i.get("peca") not in PECAS:
            erros.append(f"item {n}: peca deve ser reel ou carrossel: {i.get('peca')!r}")
        if i.get("modelo") not in config["modelos"]:
            erros.append(f"item {n}: modelo fora do menu: {i.get('modelo')!r}")
        if i.get("objetivo") not in config["objetivos"]:
            erros.append(f"item {n}: objetivo fora da lista: {i.get('objetivo')!r}")
        if not str(i.get("tema") or "").strip():
            erros.append(f"item {n}: tema vazio")
    erros += [f"horario faltando: {c}" for c in resta]
    return erros


def ocupados(eventos: list[dict], marca: str, peca: str, codigo: str | None = None) -> set:
    """Horarios seguros por outros itens vivos: o horario dos nao agendados e o de cada agendado."""
    itens = registro.situacao(eventos)
    mesmo = lambda it: it.get("marca") == marca and _mesma_peca(marca, it.get("peca"), peca)
    out = {(it["data"], it["hora"]) for c, it in itens.items()
           if c != codigo and it["etapa"] not in ("falhou", "agendado") and mesmo(it)}
    for e in eventos:
        it = itens.get(e.get("codigo"))
        if e.get("tipo") == "agendado" and it and e["codigo"] != codigo and mesmo(it):
            out.add((e.get("data"), e.get("hora")) if e.get("data") else (it["data"], it["hora"]))
    return out


def proximo_livre(config: dict, eventos: list[dict], marca: str, peca: str, agora: datetime, codigo: str | None = None) -> tuple[str, str]:
    ocup = ocupados(eventos, marca, peca, codigo)
    for d in range(60):
        dia = agora.date() + timedelta(days=d)
        for s in _slots_do_dia(config, dia):
            if s["marca"] != marca or not _mesma_peca(marca, s["peca"], peca) or (s["data"], s["hora"]) in ocup:
                continue
            h, m = map(int, s["hora"].split(":"))
            if datetime(dia.year, dia.month, dia.day, h, m, tzinfo=agora.tzinfo) > agora:
                return s["data"], s["hora"]
    raise RuntimeError("sem horario livre nos proximos 60 dias")
