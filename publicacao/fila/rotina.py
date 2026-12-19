"""Rotina da fila diaria: comandos pauta, produzir, enviar e ouvir; agenda no Postiz."""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import date, datetime, time, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[1]
sys.path.insert(0, str(REPO / "publicacao"))

import noticias  # noqa: E402
import pauta  # noqa: E402
import rascunho  # noqa: E402
import registro  # noqa: E402
import whats  # noqa: E402

PACOTES = REPO / "publicacao" / "pacotes"
PROMPTS = AQUI / "prompts"
SEMANAS = AQUI / "semanas"
ARQ = registro.REGISTRO
CLAUDE_BIN = Path.home() / ".local" / "bin" / "claude"
CLAUDE_ENV = Path.home() / ".config" / "fila" / "claude.env"
FERRAMENTAS = "Bash Read Write Edit Glob Grep Skill"
MUDA_ESTADO = {"produzindo", "roteiro_pronto", "video_pronto", "ok", "ajuste", "agendado", "falha", "descartado"}


def config() -> dict:
    return json.loads((AQUI / "config.json").read_text(encoding="utf-8"))


def agora() -> datetime:
    return datetime.now(registro.FUSO)


def hoje() -> date:
    return agora().date()


def _env_arquivo() -> dict:
    env = {}
    if Path(CLAUDE_ENV).exists():
        for linha in Path(CLAUDE_ENV).read_text().splitlines():
            if "=" in linha and not linha.lstrip().startswith("#"):
                k, v = linha.split("=", 1)
                env[k.strip()] = os.path.expanduser(os.path.expandvars(v.strip()))  # systemd não expande $HOME
    return env


def claude(prompt: str, vars: dict, timeout: int, ferramentas: str = FERRAMENTAS) -> None:
    texto = (PROMPTS / f"{prompt}.md").read_text(encoding="utf-8")
    for k, v in vars.items():
        texto = texto.replace("{" + k + "}", str(v))
    extra = _env_arquivo()
    env = {**os.environ, "CLAUDE_CONFIG_DIR": str(Path.home() / ".claude_personal_home"), **extra}
    try:
        r = subprocess.run([str(CLAUDE_BIN), "-p", texto, "--allowedTools", ferramentas],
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
        if e.get("tipo") == "horario" and not e.get("noticia") and segunda <= date.fromisoformat(e["data"]) <= fim:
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
    agora_ = agora()  # slot que já passou (rodada atrasada) não entra
    itens = [i for i in itens if datetime.fromisoformat(f"{i['data']}T{i['hora']}").replace(tzinfo=registro.FUSO) > agora_]
    if not itens:
        return
    codigos = []
    for i in itens:
        cod = registro.novo_codigo(registro.le(ARQ), i["marca"])
        codigos.append(cod)
        registro.anota({"tipo": "horario", "codigo": cod, **{k: i[k] for k in (
            "marca", "peca", "data", "hora", "modelo", "objetivo", "tema")}, "publico": False}, ARQ)
    whats.envia(_resumo(segunda, itens, codigos))


def _falha_noticia(marca: str, dia: date, erro) -> None:
    registro.anota({"tipo": "busca_noticias", "marca": marca, "data": dia.isoformat(), "resultado": "falha"}, ARQ)
    try:
        _aviso_geral(f"notícia do dia ({marca}) falhou: {(str(erro) or 'erro sem texto')[:300]}")
    except Exception:
        pass  # a falha já está no registro


def _noticia_marca(marca: str, dia: date, n: dict) -> None:
    eventos, m = registro.le(ARQ), n[marca]
    if any(e.get("tipo") == "busca_noticias" and e.get("marca") == marca and e.get("data") == dia.isoformat() for e in eventos):
        return
    try:
        itens = noticias.novas(noticias.busca(m["termos"], agora()), eventos, marca, m["prioridade"], n["limite"])
        if not itens:
            registro.anota({"tipo": "busca_noticias", "marca": marca, "data": dia.isoformat(), "resultado": "nenhuma"}, ARQ)
            return
        cod = registro.novo_codigo(eventos, marca)
        registro.anota({"tipo": "reserva", "codigo": cod, "marca": marca}, ARQ)  # cmd_pauta não pega o mesmo código durante o claude
        try:
            teto_ok = creditos_usados() < config()["teto_elevenlabs"]
        except Exception:
            teto_ok = False
        pacote = _pacote(cod)
        pacote.mkdir(parents=True, exist_ok=True)
        (pacote / "fila.json").unlink(missing_ok=True)
        (pacote / "candidatas.json").write_text(json.dumps(itens, ensure_ascii=False, indent=2), encoding="utf-8")
        claude("noticias", {"codigo": cod, "pacote": pacote, "marca": marca, "data": dia.isoformat(),
                            "candidatas": pacote / "candidatas.json",
                            "usadas": json.dumps(noticias.usadas(eventos, marca), ensure_ascii=False),
                            "modelos": ", ".join(m["modelos"]), "teto_ok": teto_ok},
               1800, ferramentas=FERRAMENTAS + " WebFetch WebSearch")
        r = _le_fila(pacote / "fila.json", ("aguarda_roteiro", "sem_noticia", "falha"))
        if r["etapa"] == "falha":
            raise RuntimeError(r.get("erro") or "falha sem erro")
        if r["etapa"] == "sem_noticia":
            registro.anota({"tipo": "busca_noticias", "marca": marca, "data": dia.isoformat(), "resultado": "nenhuma"}, ARQ)
            return
        achada = next((i for i in itens if i["link"] == (r.get("noticia") or {}).get("link")), None)
        if achada is None:
            raise ValueError("notícia fora da lista de candidatas")
        if r.get("modelo") not in m["modelos"]:
            raise ValueError(f"modelo não permitido para {marca}: {r.get('modelo')}")
        registro.anota({"tipo": "horario", "codigo": cod, "marca": marca, "peca": "reel", "data": dia.isoformat(),
                        "hora": n["hora_post"], "modelo": r["modelo"], "objetivo": "Notícia", "tema": achada["titulo"],
                        "publico": False, "noticia": True, "link": achada["link"], "fonte": achada["fonte"],
                        "site": achada.get("site", ""), "titulo": achada["titulo"]}, ARQ)
        registro.anota({"tipo": "noticia", "marca": marca, "codigo": cod, "link": achada["link"],
                        "chave": noticias.chave(achada["titulo"]), "titulo": achada["titulo"],
                        "fonte": achada["fonte"], "site": achada.get("site", ""), "data": achada["data"]}, ARQ)
        registro.anota({"tipo": "roteiro_pronto", "precisa_ok": True, "codigo": cod, "pacote": str(pacote),
                        "gasto": r.get("gasto"), "resumo": r.get("resumo")}, ARQ)
        registro.anota({"tipo": "busca_noticias", "marca": marca, "data": dia.isoformat(), "resultado": "noticia"}, ARQ)
    except (Exception, SystemExit) as e:
        _falha_noticia(marca, dia, e)


def cmd_noticias(dia: date) -> None:
    n = config()["noticias"]
    if agora() > datetime.combine(dia, time.fromisoformat(n["corte"]), registro.FUSO):
        return
    for marca in (k for k, v in n.items() if isinstance(v, dict)):
        _noticia_marca(marca, dia, n)


def creditos_usados() -> int:
    sys.path.insert(0, str(REPO / "video" / "som"))
    import voz_elevenlabs
    try:
        chave = voz_elevenlabs.chave()
    except SystemExit as e:  # chave() usa sys.exit; quem chama só captura Exception
        raise RuntimeError(str(e.code or "sem chave")) from None
    req = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": chave})
    with urllib.request.urlopen(req, timeout=30) as r:
        return int(json.loads(r.read())["character_count"])


def _pacote(codigo: str) -> Path:
    return PACOTES / f"fila-{codigo.lower()}"


def _pacote_do(it: dict) -> Path:
    return Path(it["pacote"]) if it.get("pacote") else _pacote(it["codigo"])


def _arquivos(pacote: Path, peca: str) -> list[Path]:
    if peca == "reel":
        achados = sorted((pacote / "reel").glob("*.mp4"), key=lambda p: p.stat().st_mtime)[-1:]  # cada ajuste grava uma versão nova
    else:  # ordem natural: s2 antes de s10
        achados = sorted((pacote / "carrossel").glob("s*.png"), key=lambda p: int(re.sub(r"\D", "", p.stem) or 0))
    if not achados or not all(a.exists() for a in achados):
        raise FileNotFoundError(f"arquivo do {peca} não existe em {pacote.name}")
    return achados


def _falha(codigo: str, erro) -> None:
    erro = (str(erro) or "erro sem texto")[:300]
    registro.anota({"tipo": "falha", "codigo": codigo, "erro": erro}, ARQ)
    try:
        whats.envia(f"{codigo} falhou: {erro}")
    except Exception:
        pass  # a falha já está no registro; o aviso é só cortesia


def _le_fila(arq: Path, etapas: tuple = ("aguarda_roteiro", "aguarda_video", "falha")) -> dict:
    if not arq.exists():
        raise ValueError("claude -p terminou sem gravar fila.json")
    try:
        r = json.loads(arq.read_text(encoding="utf-8"))
    except ValueError:
        raise ValueError("fila.json inválido") from None
    if not isinstance(r, dict) or r.get("etapa") not in etapas:
        raise ValueError("fila.json com etapa desconhecida")
    return r


def _executa(codigo: str, prompt: str, vars: dict) -> None:
    """Roda um passo do claude e anota o resultado. Nunca levanta: erro vira `falha`."""
    try:
        cfg, eventos = config(), registro.le(ARQ)
        it = registro.situacao(eventos)[codigo]
        # item ajustado nunca é solto: o vídeo dele precisa do próprio OK
        # HeyGen sempre pede OK do roteiro, mesmo com o par liberado; notícia sempre pede os dois OKs
        solto = (not it.get("noticia") and it["ajustes"] == 0 and it["modelo"] not in cfg.get("modelos_heygen", [])
                 and registro.par_solto(eventos, it["modelo"], it["objetivo"], cfg["autonomia"]))
        try:
            teto_ok = creditos_usados() < cfg["teto_elevenlabs"]
        except Exception:
            teto_ok = False
        pacote = _pacote(codigo)
        pacote.mkdir(parents=True, exist_ok=True)
        (pacote / "fila.json").unlink(missing_ok=True)
        claude(prompt, {"codigo": codigo, "pacote": pacote, "solto": solto, "teto_ok": teto_ok, **vars}, 3600)
        _descarta_seguro()  # render que passou do prazo descarta
        if registro.situacao(registro.le(ARQ))[codigo]["etapa"] == "descartado":
            return
        r = _le_fila(pacote / "fila.json")
        base = {"codigo": codigo, "pacote": str(pacote), "gasto": r.get("gasto"), "resumo": r.get("resumo")}
        if r["etapa"] == "falha":
            raise RuntimeError(r.get("erro") or "falha sem erro")
        if r["etapa"] == "aguarda_roteiro":
            registro.anota({"tipo": "roteiro_pronto", "precisa_ok": True, **base}, ARQ)
            return
        registro.anota({"tipo": "video_pronto", **base}, ARQ)
        if solto:
            agenda(codigo)
    except (Exception, SystemExit) as e:
        _falha(codigo, e)


def _esperas() -> dict[str, dict]:
    """Última espera de cada código que ainda não teve mudança de estado depois dela."""
    pend: dict[str, dict] = {}
    for e in registro.le(ARQ):
        cod = e.get("codigo")
        if e.get("tipo") == "espera":
            pend[cod] = e
        elif e.get("tipo") in MUDA_ESTADO:
            pend.pop(cod, None)
    return pend


def _produz(cod: str) -> None:
    registro.anota({"tipo": "produzindo", "codigo": cod, "pacote": str(_pacote(cod))}, ARQ)
    _executa(cod, "produzir", {"etapa": "roteiro"})


def cmd_produzir(dia: date) -> None:
    esperas = _esperas()
    for cod, it in registro.situacao(registro.le(ARQ)).items():
        if it["etapa"] != "planejado" or not hoje().isoformat() <= it["data"] <= dia.isoformat():
            continue
        if _carga_alta():
            if cod not in esperas:
                registro.anota({"tipo": "espera", "codigo": cod, "acao": "produzir"}, ARQ)
            continue
        _produz(cod)


def _carga_alta() -> bool:
    return os.getloadavg()[0] > 12


def continuar(codigo: str) -> None:
    if _carga_alta():
        registro.anota({"tipo": "espera", "codigo": codigo, "acao": "continuar"}, ARQ)
        return
    _executa(codigo, "produzir", {"etapa": "render"})


def refaz(codigo: str, ajuste: str) -> None:
    if _carga_alta():
        registro.anota({"tipo": "espera", "codigo": codigo, "acao": "refaz", "ajuste": ajuste}, ARQ)
        return
    etapas = [e["etapa"] for e in registro.le(ARQ) if e.get("tipo") == "ajuste" and e.get("codigo") == codigo]
    _executa(codigo, "ajustar", {"etapa": etapas[-1] if etapas else "video", "ajuste": ajuste})


def agenda(codigo: str) -> None:
    chamou = False
    try:
        eventos = registro.le(ARQ)
        it = registro.situacao(eventos)[codigo]
        pacote = _pacote_do(it)
        _arquivos(pacote, it["peca"])
        data, hora = it["data"], it["hora"]
        agora_ = agora()
        passou = datetime.fromisoformat(f"{data}T{hora}").replace(tzinfo=registro.FUSO) <= agora_
        if it.get("noticia"):  # notícia nunca vai para outro horário
            if passou:
                _descarta(codigo, f"{hora} já passou na hora de agendar")
                return
        elif passou or (data, hora) in pauta.ocupados(eventos, it["marca"], it["peca"], codigo):
            data, hora = pauta.proximo_livre(config(), eventos, it["marca"], it["peca"], agora_, codigo)
        args = [str(pacote), "--marca", it["marca"], "--peca", it["peca"], "--agendar", "--quando", f"{data}T{hora}:00-03:00"]
        if it.get("publico"):
            args.append("--publico")
        chamou = True
        rascunho.main(args)
        ids = json.loads((pacote / "postiz.json").read_text(encoding="utf-8"))["rascunhos"]
        registro.anota({"tipo": "agendado", "codigo": codigo, "data": data, "hora": hora, "ids": ids}, ARQ)
    except (Exception, SystemExit) as e:
        # depois do upload o post pode já existir no Postiz
        _falha(codigo, f"{str(e)[:240]}; confira o Postiz" if chamou else e)


def _linha(it: dict, data: str | None = None, hora: str | None = None) -> str:
    data, hora = data or it["data"], hora or it["hora"]
    d = date.fromisoformat(data)
    if it["peca"] == "reel":
        peca = "Reel" if it.get("publico") else "Reel teste"
    else:
        peca = "Carrossel"
    return f"{it['codigo']} · {it['marca'].capitalize()} · {peca} · {pauta.DIAS[d.weekday()]} {d.strftime('%d/%m')} {hora} · {it['modelo']}/{it['objetivo']}"


def _manda(codigo: str, etapa: str, texto: str, arquivos: list[Path] | None = None) -> None:
    try:
        for n, arq in enumerate(arquivos or [None]):
            whats.envia(texto if n == 0 else "", arq)
    except Exception as e:
        # só o tipo: a mensagem do bridge pode carregar dados do destino
        print(f"{codigo}: envio falhou ({type(e).__name__})", file=sys.stderr)  # não marca enviado: a próxima rodada tenta de novo
        return
    registro.anota({"tipo": "enviado", "codigo": codigo, "etapa": etapa}, ARQ)


def _resumo_agendados(eventos: list[dict], itens: dict, h: date) -> None:
    if any(e.get("tipo") == "resumo" and e.get("data") == h.isoformat() for e in eventos):
        return
    quando = {e["codigo"]: (e.get("data"), e.get("hora")) for e in eventos if e.get("tipo") == "agendado"}
    janela = {h.isoformat(), (h + timedelta(days=1)).isoformat()}
    linhas = sorted((q[0] or it["data"], q[1] or it["hora"], _linha(it, *q))
                    for c, it in itens.items() if it["etapa"] == "agendado" and (q := quando.get(c, (None, None))) and (q[0] or it["data"]) in janela)
    if not linhas:
        return
    try:
        whats.envia("Agendados hoje e amanhã:\n" + "\n".join(l[2] for l in linhas))
    except Exception as e:
        print(f"resumo: envio falhou ({type(e).__name__})", file=sys.stderr)
        return
    registro.anota({"tipo": "resumo", "data": h.isoformat()}, ARQ)


def _envia_item(cod: str, it: dict, etapa: str, eventos: list[dict]) -> None:
    try:
        pacote = _pacote_do(it)
        resp = f"Responda: {cod} ok | {cod} <ajuste>. Qualquer resposta diferente de ok conta como ajuste."
        if etapa == "roteiro":
            gasto = [e.get("gasto") for e in eventos if e.get("tipo") == "roteiro_pronto" and e.get("codigo") == cod][-1]
            corpo = (pacote / "roteiro.md").read_text(encoding="utf-8").strip()
            fonte = ""
            if it.get("noticia"):
                fonte = f"Fonte: {it.get('fonte', '')}" + (f" ({it['site']})" if it.get("site") else "") + f" {it.get('link', '')}"
            texto = "\n".join([_linha(it), corpo, fonte, f"Gasto previsto: {gasto}" if gasto else "", resp]).replace("\n\n\n", "\n\n")
            arquivos = None
        else:
            arquivos = _arquivos(pacote, it["peca"])
            leg = pacote / f"legenda-{it['peca']}.txt"
            texto = "\n".join([_linha(it), leg.read_text(encoding="utf-8").strip() if leg.exists() else "", resp])
    except (Exception, SystemExit) as e:
        _falha(cod, e)
        return
    if etapa in registro.situacao(registro.le(ARQ)).get(cod, {}).get("enviado", set()):
        return  # outro processo (enviar x ouvir) já mandou esta etapa
    _manda(cod, etapa, texto, arquivos)


def _prazo(it: dict, chave: str) -> datetime:
    return datetime.combine(date.fromisoformat(it["data"]), time.fromisoformat(config()["noticias"][chave]), registro.FUSO)


def _descarta(cod: str, motivo: str) -> None:
    registro.anota({"tipo": "descartado", "codigo": cod, "motivo": motivo}, ARQ)
    try:
        whats.envia(f"{cod} notícia descartada: {motivo}")
    except Exception as e:
        print(f"{cod}: aviso de descarte falhou ({type(e).__name__})", file=sys.stderr)


def _descarta_vencidas(respostas: list[dict] | None = None) -> None:
    """`respostas`: ainda não lidas. Resposta enviada até o prazo salva o item, mesmo que o ouvir chegue atrasado."""
    eventos = registro.le(ARQ)
    agora_ = agora()

    def a_tempo(cod: str, prazo: datetime) -> bool:
        return any(r["codigo"] == cod and _ts(r["ts"]) <= prazo for r in respostas or [])

    for cod, it in registro.situacao(eventos).items():
        if not it.get("noticia") or it["etapa"] in ("descartado", "agendado"):
            continue
        roteiro_ok = any(e.get("tipo") == "ok" and e.get("codigo") == cod and e.get("etapa") == "roteiro" for e in eventos)
        if it["data"] < agora_.date().isoformat():
            _descarta(cod, "ficou para outro dia")
        elif agora_ > _prazo(it, "prazo_video") and not a_tempo(cod, _prazo(it, "prazo_video")):
            _descarta(cod, f"sem OK do vídeo até {config()['noticias']['prazo_video']}")
        elif not roteiro_ok and agora_ > _prazo(it, "prazo_roteiro") and not a_tempo(cod, _prazo(it, "prazo_roteiro")):
            _descarta(cod, f"sem OK do roteiro até {config()['noticias']['prazo_roteiro']}")


def _descarta_seguro() -> None:
    """Erro no descarte de notícia nunca derruba o fluxo dos posts planejados."""
    try:
        _descarta_vencidas()
    except Exception as e:
        try:
            _aviso_geral(f"descarte de notícias falhou: {(str(e) or type(e).__name__)[:200]}")
        except Exception:
            pass  # o aviso já está no registro


def _noticias_prontas() -> None:
    """Notícia pronta fora dos horários fixos (ajuste ou render atrasado) vai assim que fica pronta, dentro do prazo."""
    agora_, (h_roteiro, h_video) = agora(), config()["envio"]
    for cod, it in registro.situacao(registro.le(ARQ)).items():
        if not it.get("noticia") or it["data"] != agora_.date().isoformat():
            continue
        etapa, desde, prazo = (("roteiro", h_roteiro, "prazo_roteiro") if it["etapa"] == "aguarda_roteiro"
                               else ("video", h_video, "prazo_video") if it["etapa"] == "aguarda_video" else (None, None, None))
        if etapa and etapa not in it["enviado"] and datetime.combine(agora_.date(), time.fromisoformat(desde), registro.FUSO) + timedelta(minutes=5) <= agora_ <= _prazo(it, prazo):
            _envia_item(cod, it, etapa, registro.le(ARQ))


def cmd_enviar(hora: str) -> None:
    if hora not in ("09:00", "14:00"):
        raise ValueError(f"horário de envio desconhecido: {hora}")
    _descarta_seguro()
    eventos = registro.le(ARQ)
    itens = registro.situacao(eventos)
    alvo, etapa = ("aguarda_roteiro", "roteiro") if hora == "09:00" else ("aguarda_video", "video")
    for cod, it in itens.items():
        if it["etapa"] != alvo or etapa in it["enviado"]:
            continue
        _envia_item(cod, it, etapa, eventos)
    if hora == "09:00":
        _resumo_agendados(eventos, itens, hoje())


def _avisa(codigo: str, msg: str, texto: str) -> None:
    registro.anota({"tipo": "aviso", "codigo": codigo, "texto": texto, "msg": msg}, ARQ)
    whats.envia(f"{codigo} {texto}")


def _confirma(texto: str) -> None:
    try:
        whats.envia(texto)
    except Exception as e:
        print(f"confirmação falhou ({type(e).__name__})", file=sys.stderr)


def _retoma_esperas() -> None:
    for cod, e in _esperas().items():
        if _carga_alta():
            return
        if e["acao"] == "continuar":
            continuar(cod)
        elif e["acao"] == "produzir":
            _produz(cod)
        else:
            refaz(cod, e.get("ajuste", ""))


def _ts(texto: str) -> datetime:
    """Aceita 'AAAA-MM-DD HH:MM:SS-03:00' (bridge) e 'AAAA-MM-DDTHH:MM:SS-03:00' (registro)."""
    t = datetime.fromisoformat(texto)
    return t if t.tzinfo else t.replace(tzinfo=registro.FUSO)


def _enviado_antes(eventos: list[dict], it: dict, cod: str, etapa: str, ts: str) -> bool:
    if etapa not in it["enviado"]:
        return False
    env = [e["ts"] for e in eventos if e.get("tipo") == "enviado" and e.get("codigo") == cod and e.get("etapa") == etapa]
    try:
        return _ts(ts) > _ts(env[-1])
    except (ValueError, TypeError, IndexError):
        return False


def cmd_ouvir() -> None:
    try:
        pendentes = whats.respostas(registro.le(ARQ))
    except Exception:
        pendentes = None  # messages.db ausente ou travado: o resto do ouvir segue
    _descarta_vencidas(pendentes)
    _retoma_esperas()
    _noticias_prontas()
    for r in whats.respostas(registro.le(ARQ)):
        cod, msg, texto = r["codigo"], r["msg"], r["texto"]
        eventos = registro.le(ARQ)
        it = registro.situacao(eventos).get(cod)
        if it is None:
            _avisa(cod, msg, "não existe")
        elif it["etapa"] == "descartado":
            _avisa(cod, msg, "descartada")
        elif it["etapa"] == "agendado":
            _avisa(cod, msg, "já agendado")
        elif it["etapa"] not in ("aguarda_roteiro", "aguarda_video"):
            _avisa(cod, msg, "ainda não está esperando resposta")
        else:
            etapa = "roteiro" if it["etapa"] == "aguarda_roteiro" else "video"
            if not _enviado_antes(eventos, it, cod, etapa, r["ts"]):
                _avisa(cod, msg, "ainda não foi enviado")
            elif whats.eh_ok(texto):
                registro.anota({"tipo": "ok", "codigo": cod, "etapa": etapa, "msg": msg}, ARQ)
                _confirma(f"{cod} ok recebido")
                (continuar if etapa == "roteiro" else agenda)(cod)
            else:
                registro.anota({"tipo": "ajuste", "codigo": cod, "etapa": etapa, "texto": texto, "msg": msg}, ARQ)
                _confirma(f"{cod} ajuste recebido: {texto[:200]}")
                refaz(cod, texto)


def main(argv: list[str] | None = None) -> None:
    os.environ.update(_env_arquivo())  # creditos_usados e o claude veem as chaves já expandidas
    ap = argparse.ArgumentParser(prog="rotina")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pauta")
    p.add_argument("--segunda", type=date.fromisoformat)
    sub.add_parser("ouvir")
    p = sub.add_parser("noticias")
    p.add_argument("--dia", type=date.fromisoformat)  # padrão: hoje
    p = sub.add_parser("produzir")
    p.add_argument("--dia", type=date.fromisoformat)  # padrão: amanhã
    p = sub.add_parser("enviar")
    p.add_argument("--hora", required=True, choices=config()["envio"])
    a = ap.parse_args(argv)
    if a.cmd == "pauta":
        h = hoje()
        # seg a sex: semana corrente (rodada atrasada de domingo); sáb e dom: a próxima
        cmd_pauta(a.segunda or (h - timedelta(days=h.weekday()) if h.weekday() < 5 else h + timedelta(days=7 - h.weekday())))
    elif a.cmd == "produzir":
        cmd_produzir(a.dia or hoje() + timedelta(days=1))
    elif a.cmd == "noticias":
        cmd_noticias(a.dia or hoje())
    elif a.cmd == "enviar":
        cmd_enviar(a.hora)
    else:
        cmd_ouvir()


if __name__ == "__main__":
    main()
