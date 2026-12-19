"""Rotina da fila diaria: comandos pauta e ouvir (produzir e enviar chegam na Task 4)."""
import argparse
import json
import os
import subprocess
from datetime import date, datetime, timedelta
from pathlib import Path

import pauta
import registro
import whats

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[1]
PROMPTS = AQUI / "prompts"
SEMANAS = AQUI / "semanas"
ARQ = registro.REGISTRO
CLAUDE_BIN = Path.home() / ".local" / "bin" / "claude"
CLAUDE_ENV = Path.home() / ".config" / "fila" / "claude.env"
FERRAMENTAS = "Bash Read Write Edit Glob Grep Skill"


def config() -> dict:
    return json.loads((AQUI / "config.json").read_text(encoding="utf-8"))


def hoje() -> date:
    return datetime.now(registro.FUSO).date()


def _env_arquivo() -> dict:
    env = {}
    if Path(CLAUDE_ENV).exists():
        for linha in Path(CLAUDE_ENV).read_text().splitlines():
            if "=" in linha and not linha.lstrip().startswith("#"):
                k, v = linha.split("=", 1)
                env[k.strip()] = v.strip()
    return env


def claude(prompt: str, vars: dict, timeout: int) -> None:
    texto = (PROMPTS / f"{prompt}.md").read_text(encoding="utf-8")
    for k, v in vars.items():
        texto = texto.replace("{" + k + "}", str(v))
    extra = _env_arquivo()
    env = {**os.environ, "CLAUDE_CONFIG_DIR": str(Path.home() / ".claude_personal_home"), **extra}
    try:
        r = subprocess.run([str(CLAUDE_BIN), "-p", texto, "--allowedTools", FERRAMENTAS],
                           cwd=REPO, env=env, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"claude -p passou de {timeout}s") from None
    if r.returncode != 0:
        err = r.stderr or ""
        for v in extra.values():
            if v:
                err = err.replace(v, "***")
        raise RuntimeError(f"claude -p saiu com código {r.returncode}: {err[:300]}")


def _aviso_geral(texto: str) -> None:
    registro.anota({"tipo": "aviso", "texto": texto}, ARQ)
    whats.envia(texto)


def _resumo(segunda: date, itens: list[dict], codigos: list[str]) -> str:
    linhas = [f"Pauta da semana de {segunda.strftime('%d/%m')}:"]
    for cod, i in zip(codigos, itens):
        dia = pauta.DIAS[date.fromisoformat(i["data"]).weekday()]
        linhas.append(f"{cod} · {i['marca']} · {i['peca']} · {dia} {i['hora']} · {i['modelo']}/{i['objetivo']}")
    return "\n".join(linhas)


def cmd_pauta(segunda: date) -> None:
    cfg, eventos = config(), registro.le(ARQ)
    fim = segunda + timedelta(days=6)
    for e in eventos:
        if e.get("tipo") == "horario" and segunda <= date.fromisoformat(e["data"]) <= fim:
            return
    arq = SEMANAS / f"{segunda.isoformat()}.json"
    try:
        SEMANAS.mkdir(parents=True, exist_ok=True)
        arq.write_text(json.dumps(pauta.horarios(cfg, segunda), ensure_ascii=False, indent=2), encoding="utf-8")
        claude("pauta", {"arquivo": arq, "segunda": segunda.isoformat()}, 1800)
        itens = json.loads(arq.read_text(encoding="utf-8"))
        erros = pauta.valida(itens, cfg)
        if not erros and any(not segunda <= date.fromisoformat(i["data"]) <= fim for i in itens):
            erros = ["datas fora da semana"]
        if erros:
            raise ValueError("; ".join(erros[:3]))
    except (RuntimeError, ValueError, OSError) as e:
        _aviso_geral(f"pauta de {segunda.isoformat()} falhou: {str(e)[:300]}")
        return
    codigos = []
    for i in itens:
        cod = registro.novo_codigo(registro.le(ARQ), i["marca"])
        codigos.append(cod)
        registro.anota({"tipo": "horario", "codigo": cod, **{k: i[k] for k in (
            "marca", "peca", "data", "hora", "modelo", "objetivo", "tema")}, "publico": False}, ARQ)
    whats.envia(_resumo(segunda, itens, codigos))


def continuar(codigo: str) -> None:
    raise NotImplementedError("Task 4")


def agenda(codigo: str) -> None:
    raise NotImplementedError("Task 4")


def refaz(codigo: str, ajuste: str) -> None:
    raise NotImplementedError("Task 4")


def _avisa(codigo: str, msg: str, texto: str) -> None:
    registro.anota({"tipo": "aviso", "codigo": codigo, "texto": texto, "msg": msg}, ARQ)
    whats.envia(f"{codigo} {texto}")


def cmd_ouvir() -> None:
    for r in whats.respostas(registro.le(ARQ)):
        cod, msg, texto = r["codigo"], r["msg"], r["texto"]
        it = registro.situacao(registro.le(ARQ)).get(cod)
        if it is None:
            _avisa(cod, msg, "não existe")
        elif it["etapa"] == "agendado":
            _avisa(cod, msg, "já agendado")
        elif it["etapa"] not in ("aguarda_roteiro", "aguarda_video"):
            _avisa(cod, msg, "ainda não está esperando resposta")
        else:
            etapa = "roteiro" if it["etapa"] == "aguarda_roteiro" else "video"
            if whats.eh_ok(texto):
                registro.anota({"tipo": "ok", "codigo": cod, "etapa": etapa, "msg": msg}, ARQ)
                (continuar if etapa == "roteiro" else agenda)(cod)
            else:
                registro.anota({"tipo": "ajuste", "codigo": cod, "etapa": etapa, "texto": texto, "msg": msg}, ARQ)
                refaz(cod, texto)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="rotina")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pauta")
    p.add_argument("--segunda", type=date.fromisoformat)
    sub.add_parser("ouvir")
    a = ap.parse_args(argv)
    if a.cmd == "pauta":
        h = hoje()
        cmd_pauta(a.segunda or h + timedelta(days=7 - h.weekday()))
    else:
        cmd_ouvir()


if __name__ == "__main__":
    main()
