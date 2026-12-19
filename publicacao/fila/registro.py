"""Registro append-only da fila diaria: uma linha JSON por evento."""
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

REGISTRO = Path(__file__).with_name("registro.jsonl")
FUSO = timezone(timedelta(hours=-3))


def anota(evento: dict, arq: Path = REGISTRO) -> dict:
    ev = {**evento, "ts": datetime.now(FUSO).isoformat(timespec="seconds")}
    with Path(arq).open("a", encoding="utf-8") as f:
        f.write(json.dumps(ev, ensure_ascii=False) + "\n")
    return ev


def le(arq: Path = REGISTRO) -> list[dict]:
    arq = Path(arq)
    if not arq.exists():
        return []
    return [json.loads(l) for l in arq.read_text(encoding="utf-8").splitlines() if l.strip()]


def situacao(eventos: list[dict]) -> dict[str, dict]:
    itens: dict[str, dict] = {}
    for e in eventos:
        cod, tipo = e.get("codigo"), e.get("tipo")
        if tipo == "horario":
            itens[cod] = {**e, "etapa": "planejado", "ajustes": 0, "enviado": set(), "pacote": e.get("pacote")}
            continue
        it = itens.get(cod)
        if it is None:
            continue
        if tipo == "descartado":
            it["etapa"] = "descartado"
        if it["etapa"] == "descartado":
            continue  # descartado é final
        if e.get("pacote"):
            it["pacote"] = e["pacote"]
        if tipo == "produzindo":
            it["etapa"] = "produzindo"
        elif tipo == "roteiro_pronto":
            it["etapa"] = "aguarda_roteiro" if e.get("precisa_ok") else "produzindo"
            it["enviado"] = set()
        elif tipo == "ok" and e.get("etapa") == "roteiro":
            it["etapa"] = "produzindo"
        elif tipo == "video_pronto":
            it["etapa"] = "aguarda_video"
            it["enviado"] = set()
        elif tipo == "ajuste":
            it["etapa"] = "produzindo"
            it["ajustes"] += 1
        elif tipo == "agendado":
            it["etapa"] = "agendado"
        elif tipo == "falha":
            it["etapa"] = "falhou"
        elif tipo == "enviado":
            it["enviado"].add(e.get("etapa"))
    return itens


def novo_codigo(eventos: list[dict], marca: str) -> str:
    marca = marca.lower()
    if marca not in ("civitasly", "urbanify"):
        raise ValueError(f"marca desconhecida: {marca!r}")
    letra = "C" if marca == "civitasly" else "U"
    nums = [int(m.group(1)) for e in eventos if e.get("tipo") in ("horario", "reserva") and (m := re.fullmatch(letra + r"(\d+)", str(e.get("codigo", ""))))]
    return f"{letra}{max(nums, default=0) + 1}"


def par_solto(eventos: list[dict], modelo: str, objetivo: str, n: int = 5) -> bool:
    pares = {e["codigo"] for e in eventos
             if e.get("tipo") == "horario" and e.get("modelo") == modelo and e.get("objetivo") == objetivo
             and not e.get("noticia")}  # notícia fica fora da autonomia
    ajustes = [(k, e["codigo"]) for k, e in enumerate(eventos) if e.get("tipo") == "ajuste" and e.get("codigo") in pares]
    corte = ajustes[-1][0] if ajustes else -1  # qualquer ajuste do par zera o contador
    com_ajuste = {c for _, c in ajustes}
    limpos = {e["codigo"] for e in eventos[corte + 1:]
              if e.get("tipo") == "agendado" and e.get("codigo") in pares and e["codigo"] not in com_ajuste}
    return len(limpos) >= n


def ja_lida(eventos: list[dict], msg_id: str) -> bool:
    return any(e.get("msg") == msg_id for e in eventos)
