"""Pauta da semana: horarios vazios, validacao da pauta e proximo horario livre."""
from datetime import date, datetime, timedelta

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


def proximo_livre(config: dict, eventos: list[dict], marca: str, peca: str, agora: datetime) -> tuple[str, str]:
    slots = {e["codigo"]: (e.get("data"), e.get("hora")) for e in eventos if e.get("tipo") == "horario"}
    marcas = {e["codigo"]: (e.get("marca"), e.get("peca")) for e in eventos if e.get("tipo") == "horario"}
    ocupados = set()
    for e in eventos:
        if e.get("tipo") == "agendado" and e.get("codigo") in slots and marcas[e["codigo"]][0] == marca and _mesma_peca(marca, marcas[e["codigo"]][1], peca):
            ocupados.add((e.get("data"), e.get("hora")) if e.get("data") else slots[e["codigo"]])
    for d in range(60):
        dia = agora.date() + timedelta(days=d)
        for s in _slots_do_dia(config, dia):
            if s["marca"] != marca or not _mesma_peca(marca, s["peca"], peca) or (s["data"], s["hora"]) in ocupados:
                continue
            h, m = map(int, s["hora"].split(":"))
            if datetime(dia.year, dia.month, dia.day, h, m, tzinfo=agora.tzinfo) > agora:
                return s["data"], s["hora"]
    raise RuntimeError("sem horario livre nos proximos 60 dias")
