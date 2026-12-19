import json
import os
import subprocess
import sys
import types
from datetime import date, datetime
from pathlib import Path

import pytest

import pauta
import registro
import rotina
import whats

CONFIG = rotina.config()
SEG = date(2026, 12, 21)


@pytest.fixture
def ctx(tmp_path, monkeypatch):
    monkeypatch.setattr(rotina, "ARQ", tmp_path / "registro.jsonl")
    monkeypatch.setattr(rotina, "SEMANAS", tmp_path / "semanas")
    enviados, chamadas, msgs = [], [], []
    monkeypatch.setattr(whats, "envia", lambda texto, arquivo=None: enviados.append(texto))
    monkeypatch.setattr(whats, "respostas", lambda eventos: [m for m in msgs if not registro.ja_lida(eventos, m["msg"])])
    monkeypatch.setattr(rotina, "continuar", lambda c: chamadas.append(("continuar", c)))
    monkeypatch.setattr(rotina, "agenda", lambda c: chamadas.append(("agenda", c)))
    monkeypatch.setattr(rotina, "refaz", lambda c, a: chamadas.append(("refaz", c, a)))

    class C:
        pass

    c = C()
    c.enviados, c.chamadas, c.msgs, c.tmp = enviados, chamadas, msgs, tmp_path
    c.eventos = lambda: registro.le(rotina.ARQ)
    return c


def item(codigo, etapa_evento):
    """Eventos que levam o item ate a etapa pedida."""
    ev = [{"tipo": "horario", "codigo": codigo, "marca": "civitasly", "peca": "reel", "data": "2026-12-21", "hora": "12:00",
           "modelo": "Viagem", "objetivo": "Engajamento", "tema": "t"}]
    ev += etapa_evento
    for e in ev:
        registro.anota(e, rotina.ARQ)


ENV_ROT = {"tipo": "enviado", "codigo": "C1", "etapa": "roteiro"}
ENV_VID = {"tipo": "enviado", "codigo": "C1", "etapa": "video"}


def msg(i, codigo, texto):
    return {"msg": str(i), "ts": "2999-01-01 00:00:00-03:00", "codigo": codigo, "texto": texto}


def test_ouvir_codigo_inexistente_avisa_sem_mudar(ctx):
    ctx.msgs.append(msg(1, "C99", "ok"))
    rotina.cmd_ouvir()
    ev = ctx.eventos()
    assert [e["tipo"] for e in ev] == ["aviso"] and ev[0]["msg"] == "1" and ev[0]["codigo"] == "C99"
    assert ctx.enviados == ["C99 não existe"] and ctx.chamadas == []


def test_ouvir_ja_agendado_e_etapa_errada(ctx):
    item("C1", [{"tipo": "agendado", "codigo": "C1"}])
    item("C2", [])
    ctx.msgs += [msg(1, "C1", "ok"), msg(2, "C2", "ok")]
    rotina.cmd_ouvir()
    assert ctx.enviados == ["C1 já agendado", "C2 ainda não está esperando resposta"]
    assert ctx.chamadas == []
    assert [e["tipo"] for e in ctx.eventos()].count("aviso") == 2


def test_ouvir_mesma_msg_uma_vez(ctx):
    item("C1", [{"tipo": "roteiro_pronto", "codigo": "C1", "precisa_ok": True}, ENV_ROT])
    ctx.msgs.append(msg(1, "C1", "OK"))
    rotina.cmd_ouvir()
    rotina.cmd_ouvir()
    oks = [e for e in ctx.eventos() if e["tipo"] == "ok"]
    assert len(oks) == 1 and oks[0]["etapa"] == "roteiro" and oks[0]["msg"] == "1"
    assert ctx.chamadas == [("continuar", "C1")]


def test_ouvir_ok_do_video_agenda(ctx):
    item("C1", [{"tipo": "video_pronto", "codigo": "C1"}, ENV_VID])
    ctx.msgs.append(msg(1, "C1", "ok"))
    rotina.cmd_ouvir()
    assert ctx.chamadas == [("agenda", "C1")]
    assert ctx.enviados == ["C1 ok recebido"]
    assert [e for e in ctx.eventos() if e["tipo"] == "ok"][0]["etapa"] == "video"


def test_ouvir_ajuste_chama_refaz(ctx):
    item("C1", [{"tipo": "video_pronto", "codigo": "C1"}, ENV_VID])
    ctx.msgs.append(msg(1, "C1", "troca o gancho"))
    rotina.cmd_ouvir()
    assert ctx.enviados == ["C1 ajuste recebido: troca o gancho"]
    aj = [e for e in ctx.eventos() if e["tipo"] == "ajuste"]
    assert len(aj) == 1 and aj[0]["texto"] == "troca o gancho" and aj[0]["etapa"] == "video" and aj[0]["msg"] == "1"
    assert ctx.chamadas == [("refaz", "C1", "troca o gancho")]


def test_ouvir_segundo_ok_nao_vira_ok_do_video(ctx):
    item("C1", [{"tipo": "roteiro_pronto", "codigo": "C1", "precisa_ok": True}, ENV_ROT])
    ctx.msgs += [msg(1, "C1", "ok")]
    rotina.cmd_ouvir()
    registro.anota({"tipo": "video_pronto", "codigo": "C1"}, rotina.ARQ)  # vídeo pronto, ainda não enviado
    ctx.msgs.append(msg(2, "C1", "ok"))
    rotina.cmd_ouvir()
    assert ctx.chamadas == [("continuar", "C1")]
    assert ctx.enviados[-1] == "C1 ainda não foi enviado"
    assert [e["etapa"] for e in ctx.eventos() if e["tipo"] == "ok"] == ["roteiro"]
    rotina.cmd_ouvir()
    assert ctx.enviados.count("C1 ainda não foi enviado") == 1  # msg 2 ficou lida


def test_ouvir_resposta_ao_resumo_nao_vale(ctx):
    item("C1", [{"tipo": "roteiro_pronto", "codigo": "C1", "precisa_ok": True}])
    ctx.msgs.append(msg(1, "C1", "ok"))
    rotina.cmd_ouvir()
    assert ctx.chamadas == [] and ctx.enviados == ["C1 ainda não foi enviado"]


def test_ouvir_resposta_anterior_ao_envio_nao_vale(ctx):
    item("C1", [{"tipo": "roteiro_pronto", "codigo": "C1", "precisa_ok": True}, ENV_ROT])
    ctx.msgs.append({**msg(1, "C1", "ok"), "ts": "2000-01-01 00:00:00-03:00"})
    rotina.cmd_ouvir()
    assert ctx.chamadas == [] and ctx.enviados == ["C1 ainda não foi enviado"]


def preenchida(path, **extra):
    itens = json.loads(path.read_text())
    out = [{**i, "peca": "reel" if i["peca"] == "post" else i["peca"], "modelo": "Viagem", "objetivo": "Engajamento", "tema": f"tema {n}", **extra} for n, i in enumerate(itens)]
    path.write_text(json.dumps(out))


def test_pauta_grava_horarios_e_resume(ctx, monkeypatch):
    vistos = {}

    def fake(prompt, vars, timeout):
        vistos.update(prompt=prompt, vars=vars)
        preenchida(rotina.SEMANAS / "2026-12-21.json")

    monkeypatch.setattr(rotina, "claude", fake)
    rotina.cmd_pauta(SEG)
    hs = [e for e in ctx.eventos() if e["tipo"] == "horario"]
    assert len(hs) == 18 and hs[0]["codigo"] == "C1" and {e["codigo"] for e in hs} >= {"C15", "U1", "U3"}
    assert hs[0]["publico"] is False and hs[0]["tema"] == "tema 0" and hs[0]["data"] == "2026-12-21"
    assert vistos["prompt"] == "pauta" and vistos["vars"]["segunda"] == "2026-12-21"
    assert len(ctx.enviados) == 1 and "C1 · civitasly · reel · seg 12:00 · Viagem/Engajamento" in ctx.enviados[0]
    assert len(ctx.enviados[0].splitlines()) == 19


@pytest.mark.parametrize("valor", [True, "false"])
def test_pauta_nunca_publica(ctx, monkeypatch, valor):
    monkeypatch.setattr(rotina, "claude", lambda p, v, t: preenchida(rotina.SEMANAS / "2026-12-21.json", publico=valor))
    rotina.cmd_pauta(SEG)
    hs = [e for e in ctx.eventos() if e["tipo"] == "horario"]
    assert len(hs) == 18 and all(e["publico"] is False for e in hs)


def test_pauta_datas_fora_da_semana(ctx, monkeypatch):
    def fake(p, v, t):
        arq = rotina.SEMANAS / "2026-12-21.json"
        preenchida(arq)
        itens = json.loads(arq.read_text())
        for i in itens:  # semana seguinte inteira: valida passa, datas fora de 21-27/12
            i["data"] = (date.fromisoformat(i["data"]) + __import__("datetime").timedelta(days=7)).isoformat()
        arq.write_text(json.dumps(itens))

    monkeypatch.setattr(rotina, "claude", fake)
    rotina.cmd_pauta(SEG)
    assert [e["tipo"] for e in ctx.eventos()] == ["aviso"]


def test_pauta_nao_duplica_semana(ctx, monkeypatch):
    item("C1", [])  # horario em 21/12
    monkeypatch.setattr(rotina, "claude", lambda *a: pytest.fail("nao deve chamar claude"))
    rotina.cmd_pauta(SEG)
    assert ctx.enviados == [] and len(ctx.eventos()) == 1


def test_pauta_invalida_avisa_sem_horarios(ctx, monkeypatch):
    def fake(p, v, t):
        arq = rotina.SEMANAS / "2026-12-21.json"
        preenchida(arq)
        itens = json.loads(arq.read_text())
        itens[0]["modelo"] = "civitasly-reels"
        arq.write_text(json.dumps(itens))

    monkeypatch.setattr(rotina, "claude", fake)
    rotina.cmd_pauta(SEG)
    ev = ctx.eventos()
    assert [e["tipo"] for e in ev] == ["aviso"]
    assert len(ctx.enviados) == 1 and "pauta" in ctx.enviados[0]


def test_pauta_claude_falha_avisa(ctx, monkeypatch):
    def fake(p, v, t):
        raise RuntimeError("claude -p saiu com 1")

    monkeypatch.setattr(rotina, "claude", fake)
    rotina.cmd_pauta(SEG)
    assert [e["tipo"] for e in ctx.eventos()] == ["aviso"] and len(ctx.enviados) == 1


def test_pauta_json_invalido_avisa(ctx, monkeypatch):
    monkeypatch.setattr(rotina, "claude", lambda p, v, t: (rotina.SEMANAS / "2026-12-21.json").write_text("{nao json"))
    rotina.cmd_pauta(SEG)
    assert [e["tipo"] for e in ctx.eventos()] == ["aviso"]


class Proc:
    def __init__(self, rc=0, err=""):
        self.returncode, self.stderr = rc, err


@pytest.fixture
def claude_env(tmp_path, monkeypatch):
    p = tmp_path / "prompts"
    p.mkdir()
    (p / "x.md").write_text('Tema {tema} em {pasta}. JSON: {"a": 1}. {nao_troca}')
    monkeypatch.setattr(rotina, "PROMPTS", p)
    env = tmp_path / "claude.env"
    env.write_text("# c\nCLAUDE_CODE_OAUTH_TOKEN=segredo-123\n")
    monkeypatch.setattr(rotina, "CLAUDE_ENV", env)
    return tmp_path


def test_claude_monta_comando_e_ambiente(claude_env, monkeypatch):
    visto = {}

    def fake(cmd, **kw):
        visto.update(cmd=cmd, **kw)
        return Proc()

    monkeypatch.setattr(rotina.subprocess, "run", fake)
    rotina.claude("x", {"tema": "A", "pasta": 7}, 99)
    assert visto["cmd"][0].endswith("/.local/bin/claude") and visto["cmd"][1] == "-p"
    assert visto["cmd"][2] == 'Tema A em 7. JSON: {"a": 1}. {nao_troca}'
    assert visto["cmd"][3:] == ["--allowedTools", "Bash Read Write Edit Glob Grep Skill"]
    assert visto["cwd"] == rotina.REPO and (visto["cwd"] / "publicacao" / "fila").is_dir()
    assert visto["timeout"] == 99
    assert visto["env"]["CLAUDE_CODE_OAUTH_TOKEN"] == "segredo-123"
    assert visto["env"]["CLAUDE_CONFIG_DIR"].endswith(".claude_personal_home")


def test_claude_erro_sem_segredo(claude_env, monkeypatch):
    monkeypatch.setattr(rotina.subprocess, "run", lambda cmd, **kw: Proc(3, "ruim segredo-123 " + "x" * 500))
    with pytest.raises(RuntimeError) as e:
        rotina.claude("x", {}, 5)
    msg = str(e.value)
    assert "3" in msg and "segredo-123" not in msg and len(msg) < 400


def test_claude_timeout(claude_env, monkeypatch):
    def fake(cmd, **kw):
        raise subprocess.TimeoutExpired(cmd, 5)

    monkeypatch.setattr(rotina.subprocess, "run", fake)
    with pytest.raises(RuntimeError, match="5"):
        rotina.claude("x", {}, 5)


# ---- Task 4: produzir, continuar, refaz, enviar, agenda ----

AGORA = datetime(2026, 12, 20, 10, 0, tzinfo=registro.FUSO)


@pytest.fixture
def fab(tmp_path, monkeypatch):
    monkeypatch.setattr(rotina, "ARQ", tmp_path / "registro.jsonl")
    monkeypatch.setattr(rotina, "PACOTES", tmp_path / "pacotes")
    monkeypatch.setattr(rotina, "agora", lambda: AGORA)
    monkeypatch.setattr(rotina, "hoje", lambda: AGORA.date())
    monkeypatch.setattr(rotina, "creditos_usados", lambda: 100)
    monkeypatch.setattr(rotina.os, "getloadavg", lambda: (1.0, 1.0, 1.0))
    c = type("C", (), {})()
    c.enviados, c.claudes, c.rascunhos, c.tmp = [], [], [], tmp_path
    c.escreve = {"etapa": "aguarda_video", "gasto": "0", "resumo": "ok", "erro": None}
    c.midia = True
    c.rascunho_erro = None
    c.eventos = lambda: registro.le(rotina.ARQ)
    c.pacote = lambda cod: rotina.PACOTES / f"fila-{cod.lower()}"

    def envia(texto, arquivo=None):
        c.enviados.append((texto, arquivo))

    def fake_claude(prompt, vars, timeout):
        c.claudes.append((prompt, vars))
        pac = Path(vars["pacote"])
        assert not (pac / "fila.json").exists()  # fila.json velho nunca vale
        if c.escreve is not None:
            (pac / "fila.json").write_text(c.escreve if isinstance(c.escreve, str) else json.dumps(c.escreve))
        if c.midia:
            (pac / "reel").mkdir(exist_ok=True)
            (pac / "reel" / "v.mp4").write_bytes(b"v")
            (pac / "legenda-reel.txt").write_text("legenda do reel")
            (pac / "roteiro.md").write_text("roteiro do reel")

    def fake_rascunho(argv):
        c.rascunhos.append(argv)
        if c.rascunho_erro:
            raise SystemExit(c.rascunho_erro)
        (Path(argv[0]) / "postiz.json").write_text(json.dumps({"rascunhos": {"instagram": "p1", "tiktok": "p2"}}))

    monkeypatch.setattr(whats, "envia", envia)
    monkeypatch.setattr(rotina, "claude", fake_claude)
    monkeypatch.setattr(rotina.rascunho, "main", fake_rascunho)
    return c


def dia(d="2026-12-21"):
    return date.fromisoformat(d)


def tipos(c):
    return [e["tipo"] for e in c.eventos()]


def etapa(c, cod):
    return registro.situacao(c.eventos())[cod]["etapa"]


def agendados_do_par(n):
    ev = []
    for k in range(n):
        ev += [{"tipo": "horario", "codigo": f"C{100 + k}", "marca": "civitasly", "peca": "reel", "data": "2026-12-1%d" % k,
                "hora": "12:00", "modelo": "Viagem", "objetivo": "Engajamento", "tema": "t"},
               {"tipo": "agendado", "codigo": f"C{100 + k}"}]
    for e in ev:
        registro.anota(e, rotina.ARQ)


def test_produzir_roteiro_pede_ok(fab):
    item("C1", [])
    fab.escreve = {"etapa": "aguarda_roteiro", "gasto": "300 créditos", "resumo": "r", "erro": None}
    rotina.cmd_produzir(dia())
    assert fab.claudes[0][0] == "produzir"
    v = fab.claudes[0][1]
    assert v["codigo"] == "C1" and v["etapa"] == "roteiro" and v["solto"] is False and v["teto_ok"] is True
    assert Path(v["pacote"]) == fab.pacote("C1")
    assert tipos(fab) == ["horario", "produzindo", "roteiro_pronto"]
    assert fab.eventos()[-1]["precisa_ok"] is True and etapa(fab, "C1") == "aguarda_roteiro"


def test_produzir_so_o_dia_e_so_planejado(fab):
    item("C1", [])
    item("C2", [{"tipo": "produzindo", "codigo": "C2"}])
    registro.anota({"tipo": "horario", "codigo": "C3", "marca": "civitasly", "peca": "reel", "data": "2026-12-22", "hora": "12:00",
                    "modelo": "Viagem", "objetivo": "Engajamento", "tema": "t"}, rotina.ARQ)
    rotina.cmd_produzir(dia())
    assert [v["codigo"] for _, v in fab.claudes] == ["C1"]


def test_produzir_heygen_nunca_solto(fab):
    agendados_do_par(5)  # par liberado
    registro.anota({"tipo": "horario", "codigo": "C1", "marca": "civitasly", "peca": "reel", "data": "2026-12-21", "hora": "12:00",
                    "modelo": "Tela dividida", "objetivo": "Engajamento", "tema": "t"}, rotina.ARQ)
    for k in range(5):
        registro.anota({"tipo": "horario", "codigo": f"C{200 + k}", "marca": "civitasly", "peca": "reel", "data": "2026-12-10", "hora": "12:00",
                        "modelo": "Tela dividida", "objetivo": "Engajamento", "tema": "t"}, rotina.ARQ)
        registro.anota({"tipo": "agendado", "codigo": f"C{200 + k}"}, rotina.ARQ)
    rotina.cmd_produzir(dia())
    assert fab.claudes[0][1]["solto"] is False


def test_produzir_cobre_item_de_ontem(fab):
    registro.anota({"tipo": "horario", "codigo": "C1", "marca": "civitasly", "peca": "reel", "data": "2026-12-20", "hora": "19:00",
                    "modelo": "Viagem", "objetivo": "Engajamento", "tema": "t"}, rotina.ARQ)
    registro.anota({"tipo": "horario", "codigo": "C0", "marca": "civitasly", "peca": "reel", "data": "2026-12-19", "hora": "19:00",
                    "modelo": "Viagem", "objetivo": "Engajamento", "tema": "t"}, rotina.ARQ)
    rotina.cmd_produzir(dia())  # hoje (fixture) é 20/12: 19/12 já passou
    assert [v["codigo"] for _, v in fab.claudes] == ["C1"]


def test_produzir_carga_alta_espera_uma_vez_e_ouvir_retoma(fab, monkeypatch):
    item("C1", [])
    monkeypatch.setattr(whats, "respostas", lambda eventos: [])
    carga = {"v": 13.0}
    monkeypatch.setattr(rotina.os, "getloadavg", lambda: (carga["v"], 1.0, 1.0))
    rotina.cmd_produzir(dia())
    rotina.cmd_produzir(dia())
    esp = [e for e in fab.eventos() if e["tipo"] == "espera"]
    assert len(esp) == 1 and esp[0]["acao"] == "produzir" and fab.claudes == []
    rotina.cmd_ouvir()
    assert fab.claudes == []
    carga["v"] = 2.0
    rotina.cmd_ouvir()
    rotina.cmd_ouvir()
    assert len(fab.claudes) == 1 and fab.claudes[0][1]["etapa"] == "roteiro" and etapa(fab, "C1") == "aguarda_video"


def test_ouvir_retoma_espera_apos_aviso(fab, monkeypatch):
    item("C1", [{"tipo": "ok", "codigo": "C1", "etapa": "roteiro", "msg": "1"},
                {"tipo": "espera", "codigo": "C1", "acao": "continuar"},
                {"tipo": "aviso", "codigo": "C1", "texto": "ainda não está esperando resposta", "msg": "2"}])
    monkeypatch.setattr(whats, "respostas", lambda eventos: [])
    rotina.cmd_ouvir()
    assert len(fab.claudes) == 1 and fab.claudes[0][1]["etapa"] == "render"


def test_produzir_sem_fila_json_vira_falha(fab):
    item("C1", [])
    fab.escreve = None
    rotina.cmd_produzir(dia())
    assert etapa(fab, "C1") == "falhou" and "fila.json" in fab.eventos()[-1]["erro"]
    assert len(fab.enviados) == 1 and fab.enviados[0][0].startswith("C1 ")


def test_produzir_json_invalido_vira_falha(fab):
    item("C1", [])
    fab.escreve = "{nao json"
    rotina.cmd_produzir(dia())
    assert etapa(fab, "C1") == "falhou" and len(fab.enviados) == 1
    assert len(fab.claudes) == 1  # sem nova tentativa


def test_produzir_etapa_desconhecida_vira_falha(fab):
    item("C1", [])
    fab.escreve = {"etapa": "talvez"}
    rotina.cmd_produzir(dia())
    assert etapa(fab, "C1") == "falhou"


def test_produzir_falha_do_claude_com_erro(fab):
    item("C1", [])
    fab.escreve = {"etapa": "falha", "erro": "teto"}
    rotina.cmd_produzir(dia())
    assert etapa(fab, "C1") == "falhou" and fab.eventos()[-1]["erro"] == "teto"
    assert "teto" in fab.enviados[0][0]


def test_produzir_claude_levanta_vira_falha(fab, monkeypatch):
    item("C1", [])
    monkeypatch.setattr(rotina, "claude", lambda p, v, t: (_ for _ in ()).throw(RuntimeError("claude -p saiu com código 1")))
    rotina.cmd_produzir(dia())
    assert etapa(fab, "C1") == "falhou" and len(fab.enviados) == 1


def test_produzir_carga_alta_nao_roda(fab, monkeypatch):
    item("C1", [])
    monkeypatch.setattr(rotina.os, "getloadavg", lambda: (13.0, 1.0, 1.0))
    rotina.cmd_produzir(dia())
    assert fab.claudes == [] and tipos(fab) == ["horario", "espera"]


def test_teto_estourado_vai_para_o_claude(fab, monkeypatch):
    item("C1", [])
    monkeypatch.setattr(rotina, "creditos_usados", lambda: 30000)
    rotina.cmd_produzir(dia())
    assert fab.claudes[0][1]["teto_ok"] is False


def test_produzir_video_nao_solto_espera_ok(fab):
    item("C1", [])
    rotina.cmd_produzir(dia())
    assert fab.rascunhos == [] and etapa(fab, "C1") == "aguarda_video"


def test_solto_agenda_sem_pedir(fab):
    agendados_do_par(5)
    item("C1", [])
    rotina.cmd_produzir(dia())
    assert fab.claudes[0][1]["solto"] is True
    assert etapa(fab, "C1") == "agendado" and len(fab.rascunhos) == 1
    assert "--agendar" in fab.rascunhos[0] and "--publico" not in fab.rascunhos[0]


def test_item_ajustado_nunca_solto(fab):
    agendados_do_par(5)
    item("C1", [{"tipo": "ajuste", "codigo": "C1", "etapa": "video", "texto": "x", "msg": "9"},
                {"tipo": "produzindo", "codigo": "C1"}])
    rotina.continuar("C1")
    assert fab.claudes[0][1]["solto"] is False
    assert fab.rascunhos == [] and etapa(fab, "C1") == "aguarda_video"


def test_continuar_roda_render(fab):
    item("C1", [{"tipo": "roteiro_pronto", "codigo": "C1", "precisa_ok": True}, {"tipo": "ok", "codigo": "C1", "etapa": "roteiro", "msg": "1"}])
    rotina.continuar("C1")
    assert fab.claudes[0][1]["etapa"] == "render" and etapa(fab, "C1") == "aguarda_video"


def test_continuar_nunca_levanta(fab, monkeypatch):
    item("C1", [])
    monkeypatch.setattr(rotina, "claude", lambda p, v, t: (_ for _ in ()).throw(KeyError("x")))
    rotina.continuar("C1")
    assert etapa(fab, "C1") == "falhou" and len(fab.enviados) == 1


def test_falha_sobrevive_a_bridge_fora(fab, monkeypatch):
    item("C1", [])
    fab.escreve = None
    monkeypatch.setattr(whats, "envia", lambda t, a=None: (_ for _ in ()).throw(RuntimeError("WhatsApp bridge inacessível")))
    rotina.continuar("C1")
    assert etapa(fab, "C1") == "falhou"


def test_refaz_chama_ajustar_com_etapa_do_ajuste(fab):
    item("C1", [{"tipo": "video_pronto", "codigo": "C1"},
                {"tipo": "ajuste", "codigo": "C1", "etapa": "video", "texto": "troca o gancho", "msg": "1"}])
    rotina.refaz("C1", "troca o gancho")
    p, v = fab.claudes[0]
    assert p == "ajustar" and v["etapa"] == "video" and v["ajuste"] == "troca o gancho" and v["codigo"] == "C1"
    assert Path(v["pacote"]) == fab.pacote("C1") and etapa(fab, "C1") == "aguarda_video"


def test_refaz_roteiro_passa_etapa_e_prompt_trava_a_render(fab):
    item("C1", [{"tipo": "roteiro_pronto", "codigo": "C1", "precisa_ok": True},
                {"tipo": "ajuste", "codigo": "C1", "etapa": "roteiro", "texto": "mais curto", "msg": "1"}])
    fab.escreve = {"etapa": "aguarda_roteiro", "gasto": "g", "resumo": "r", "erro": None}
    rotina.refaz("C1", "mais curto")
    assert fab.claudes[0][1]["etapa"] == "roteiro" and etapa(fab, "C1") == "aguarda_roteiro"
    texto = (rotina.PROMPTS / "ajustar.md").read_text()
    assert "Etapa `roteiro`" in texto and '"aguarda_roteiro"' in texto and "Nunca gere voz" in texto


def test_refaz_nunca_levanta(fab, monkeypatch):
    item("C1", [])
    monkeypatch.setattr(rotina, "claude", lambda p, v, t: (_ for _ in ()).throw(RuntimeError("x")))
    rotina.refaz("C1", "a")
    assert etapa(fab, "C1") == "falhou"


def pronto_para_agendar(fab, cod="C1", extra=()):
    item(cod, [{"tipo": "video_pronto", "codigo": cod}, *extra])
    pac = fab.pacote(cod)
    (pac / "reel").mkdir(parents=True)
    (pac / "reel" / "v.mp4").write_bytes(b"v")
    return pac


def test_agenda_usa_horario_do_item_e_pacote(fab):
    pac = pronto_para_agendar(fab)
    fab_agora = AGORA  # 20/12 10:00, item em 21/12 12:00
    rotina.agenda("C1")
    assert fab.rascunhos == [[str(pac), "--marca", "civitasly", "--peca", "reel", "--agendar", "--quando", "2026-12-21T12:00:00-03:00"]]
    ev = fab.eventos()[-1]
    assert ev["tipo"] == "agendado" and ev["ids"] == {"instagram": "p1", "tiktok": "p2"} and fab_agora


def test_agenda_horario_passado_vai_para_proximo_livre(fab, monkeypatch):
    pronto_para_agendar(fab)
    monkeypatch.setattr(rotina, "agora", lambda: datetime(2026, 12, 21, 13, 0, tzinfo=registro.FUSO))
    rotina.agenda("C1")
    assert fab.rascunhos[0][-1] == "2026-12-21T19:00:00-03:00"
    ev = fab.eventos()[-1]
    assert (ev["data"], ev["hora"]) == ("2026-12-21", "19:00")


def test_agenda_publico_so_vem_do_horario(fab):
    pac = pronto_para_agendar(fab)
    rotina.agenda("C1")
    assert "--publico" not in fab.rascunhos[0]
    registro.anota({"tipo": "horario", "codigo": "C2", "marca": "civitasly", "peca": "reel", "data": "2026-12-21", "hora": "19:00",
                    "modelo": "Viagem", "objetivo": "Engajamento", "tema": "t", "publico": True}, rotina.ARQ)
    registro.anota({"tipo": "video_pronto", "codigo": "C2"}, rotina.ARQ)
    (fab.pacote("C2") / "reel").mkdir(parents=True)
    (fab.pacote("C2") / "reel" / "v.mp4").write_bytes(b"v")
    rotina.agenda("C2")
    assert "--publico" in fab.rascunhos[1] and pac


def test_agenda_urbanify_passa_peca_escolhida(fab):
    registro.anota({"tipo": "horario", "codigo": "U1", "marca": "urbanify", "peca": "carrossel", "data": "2026-12-21", "hora": "18:00",
                    "modelo": "Tipográfico", "objetivo": "Informativo", "tema": "t", "publico": False}, rotina.ARQ)
    registro.anota({"tipo": "video_pronto", "codigo": "U1"}, rotina.ARQ)
    (fab.pacote("U1") / "carrossel").mkdir(parents=True)
    (fab.pacote("U1") / "carrossel" / "s1.png").write_bytes(b"p")
    rotina.agenda("U1")
    a = fab.rascunhos[0]
    assert a[a.index("--marca") + 1] == "urbanify" and a[a.index("--peca") + 1] == "carrossel"


def test_agenda_erro_do_rascunho_vira_falha(fab):
    pronto_para_agendar(fab)
    fab.rascunho_erro = "Postiz /posts: HTTP 500"
    rotina.agenda("C1")
    assert etapa(fab, "C1") == "falhou" and "HTTP 500" in fab.eventos()[-1]["erro"] and len(fab.enviados) == 1


def test_agenda_falha_do_rascunho_manda_conferir_postiz(fab):
    pronto_para_agendar(fab)
    fab.rascunho_erro = "Postiz /posts: HTTP 500"
    rotina.agenda("C1")
    assert "confira o Postiz" in fab.eventos()[-1]["erro"]


def test_agenda_sem_arquivo_nao_manda_conferir_postiz(fab):
    item("C1", [{"tipo": "video_pronto", "codigo": "C1"}])
    rotina.agenda("C1")
    assert "Postiz" not in fab.eventos()[-1]["erro"]


def test_agenda_sem_arquivo_vira_falha(fab):
    item("C1", [{"tipo": "video_pronto", "codigo": "C1"}])
    rotina.agenda("C1")
    assert fab.rascunhos == [] and etapa(fab, "C1") == "falhou" and len(fab.enviados) == 1


def test_enviar_roteiro_nao_reenvia(fab):
    item("C1", [{"tipo": "roteiro_pronto", "codigo": "C1", "precisa_ok": True, "gasto": "300 créditos"}])
    pac = fab.pacote("C1")
    pac.mkdir(parents=True)
    (pac / "roteiro.md").write_text("fala do reel")
    rotina.cmd_enviar("09:00")
    rotina.cmd_enviar("09:00")
    assert len(fab.enviados) == 1
    txt = fab.enviados[0][0]
    assert txt.startswith("C1 · Civitasly · Reel teste · seg 21/12 12:00 · Viagem/Engajamento")
    assert "fala do reel" in txt and "300 créditos" in txt and "Responda: C1 ok | C1 <ajuste>. Qualquer resposta diferente de ok conta como ajuste." in txt
    assert tipos(fab).count("enviado") == 1


def test_enviar_video_com_arquivo_e_legenda(fab):
    item("C1", [{"tipo": "video_pronto", "codigo": "C1"}])
    pac = fab.pacote("C1")
    (pac / "reel").mkdir(parents=True)
    (pac / "reel" / "v.mp4").write_bytes(b"v")
    (pac / "legenda-reel.txt").write_text("minha legenda")
    rotina.cmd_enviar("14:00")
    rotina.cmd_enviar("14:00")
    assert len(fab.enviados) == 1
    txt, arq = fab.enviados[0]
    assert arq == pac / "reel" / "v.mp4" and "minha legenda" in txt and "Responda: C1 ok | C1 <ajuste>" in txt


def test_enviar_carrossel_manda_todos_os_slides_em_ordem(fab):
    registro.anota({"tipo": "horario", "codigo": "U1", "marca": "urbanify", "peca": "carrossel", "data": "2026-12-21", "hora": "18:00",
                    "modelo": "Tipográfico", "objetivo": "Informativo", "tema": "t"}, rotina.ARQ)
    registro.anota({"tipo": "video_pronto", "codigo": "U1"}, rotina.ARQ)
    pac = fab.pacote("U1")
    (pac / "carrossel").mkdir(parents=True)
    for n in (1, 10, 2):
        (pac / "carrossel" / f"s{n}.png").write_bytes(b"p")
    (pac / "legenda-carrossel.txt").write_text("legenda do carrossel")
    rotina.cmd_enviar("14:00")
    rotina.cmd_enviar("14:00")
    assert [a.name for _, a in fab.enviados] == ["s1.png", "s2.png", "s10.png"]
    assert "legenda do carrossel" in fab.enviados[0][0] and all("legenda" not in t for t, _ in fab.enviados[1:])
    assert tipos(fab).count("enviado") == 1


def test_enviar_carrossel_slide_faltando_falha(fab):
    registro.anota({"tipo": "horario", "codigo": "U1", "marca": "urbanify", "peca": "carrossel", "data": "2026-12-21", "hora": "18:00",
                    "modelo": "Tipográfico", "objetivo": "Informativo", "tema": "t"}, rotina.ARQ)
    registro.anota({"tipo": "video_pronto", "codigo": "U1"}, rotina.ARQ)
    pac = fab.pacote("U1")
    (pac / "carrossel").mkdir(parents=True)  # sem nenhum slide
    rotina.cmd_enviar("14:00")
    assert etapa(fab, "U1") == "falhou" and all(a is None for _, a in fab.enviados)


def test_enviar_video_sem_arquivo_falha(fab):
    item("C1", [{"tipo": "video_pronto", "codigo": "C1"}])
    rotina.cmd_enviar("14:00")
    assert etapa(fab, "C1") == "falhou" and len(fab.enviados) == 1 and fab.enviados[0][1] is None


def test_enviar_horario_nao_manda_o_outro(fab):
    item("C1", [{"tipo": "roteiro_pronto", "codigo": "C1", "precisa_ok": True}])
    rotina.cmd_enviar("14:00")
    assert fab.enviados == []


def test_enviar_resumo_dos_agendados_uma_vez_por_dia(fab):
    item("C1", [{"tipo": "agendado", "codigo": "C1"}])
    rotina.cmd_enviar("09:00")
    rotina.cmd_enviar("09:00")
    assert len(fab.enviados) == 1 and "C1 · Civitasly · Reel teste · seg 21/12 12:00" in fab.enviados[0][0]


def test_enviar_bridge_fora_nao_marca_enviado(fab, monkeypatch):
    item("C1", [{"tipo": "roteiro_pronto", "codigo": "C1", "precisa_ok": True}])
    monkeypatch.setattr(whats, "envia", lambda t, a=None: (_ for _ in ()).throw(RuntimeError("WhatsApp bridge inacessível")))
    rotina.cmd_enviar("09:00")
    assert "enviado" not in tipos(fab)


def test_creditos_usados_le_character_count(monkeypatch):
    visto = {}

    class R:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            pass

        def read(self):
            return b'{"character_count": 1234}'

    def urlopen(req, timeout=0):
        visto["url"], visto["chave"] = req.full_url, req.get_header("Xi-api-key")
        return R()

    monkeypatch.setitem(sys.modules, "voz_elevenlabs", types.SimpleNamespace(chave=lambda: "k"))
    monkeypatch.setattr(rotina.urllib.request, "urlopen", urlopen)
    assert rotina.creditos_usados() == 1234
    assert visto == {"url": "https://api.elevenlabs.io/v1/user/subscription", "chave": "k"}


def test_main_pauta_segunda_padrao(monkeypatch):
    vistos = []
    monkeypatch.setattr(rotina, "cmd_pauta", lambda s: vistos.append(s))
    monkeypatch.setattr(rotina, "hoje", lambda: date(2026, 12, 19))  # sabado
    rotina.main(["pauta"])
    rotina.main(["pauta", "--segunda", "2027-01-04"])
    assert vistos == [date(2026, 12, 21), date(2027, 1, 4)]


def test_pauta_segunda_boot_de_segunda_planeja_a_semana_corrente(monkeypatch):
    vistos = []
    monkeypatch.setattr(rotina, "cmd_pauta", lambda s: vistos.append(s))
    for dia_ in (date(2026, 12, 20), date(2026, 12, 21), date(2026, 12, 22)):  # dom (timer), seg e ter (catch-up)
        monkeypatch.setattr(rotina, "hoje", lambda d=dia_: d)
        rotina.main(["pauta"])
    assert vistos == [date(2026, 12, 21), date(2026, 12, 21), date(2026, 12, 21)]


def test_pauta_nao_grava_slot_que_ja_passou(ctx, monkeypatch):
    monkeypatch.setattr(rotina, "agora", lambda: datetime(2026, 12, 22, 13, 0, tzinfo=registro.FUSO))  # terça 13h
    monkeypatch.setattr(rotina, "claude", lambda p, v, t: preenchida(Path(v["arquivo"])))
    rotina.cmd_pauta(SEG)
    h = [e for e in ctx.eventos() if e["tipo"] == "horario"]
    assert h and all((e["data"], e["hora"]) > ("2026-12-22", "13:00") for e in h)
    assert len(h) < len(pauta.horarios(CONFIG, SEG))


def test_main_produzir_e_enviar(monkeypatch):
    vistos = []
    monkeypatch.setattr(rotina, "cmd_produzir", lambda d: vistos.append(("p", d)))
    monkeypatch.setattr(rotina, "cmd_enviar", lambda h: vistos.append(("e", h)))
    monkeypatch.setattr(rotina, "hoje", lambda: date(2026, 12, 19))
    rotina.main(["produzir"])
    rotina.main(["produzir", "--dia", "2026-12-21"])
    rotina.main(["enviar", "--hora", "14:00"])
    assert vistos == [("p", date(2026, 12, 20)), ("p", date(2026, 12, 21)), ("e", "14:00")]


def test_envio_falho_nao_imprime_corpo(fab, monkeypatch, capsys):
    item("C1", [{"tipo": "roteiro_pronto", "codigo": "C1", "precisa_ok": True, "gasto": "g"}])
    fab.pacote("C1").mkdir(parents=True)
    (fab.pacote("C1") / "roteiro.md").write_text("r")
    item("C2", [{"tipo": "agendado", "codigo": "C2"}])
    monkeypatch.setattr(whats, "envia", lambda t, a=None: (_ for _ in ()).throw(RuntimeError("falhou MARCADOR-CORPO")))
    rotina.cmd_enviar("09:00")
    assert "MARCADOR-CORPO" not in capsys.readouterr().err


def test_continuar_com_carga_alta_espera(fab, monkeypatch):
    item("C1", [{"tipo": "ok", "codigo": "C1", "etapa": "roteiro", "msg": "1"}])
    monkeypatch.setattr(rotina.os, "getloadavg", lambda: (13.0, 1.0, 1.0))
    rotina.continuar("C1")
    assert fab.claudes == [] and fab.eventos()[-1]["tipo"] == "espera" and fab.eventos()[-1]["acao"] == "continuar"


def test_refaz_com_carga_alta_guarda_o_ajuste(fab, monkeypatch):
    item("C1", [{"tipo": "ajuste", "codigo": "C1", "etapa": "video", "texto": "x", "msg": "1"}])
    monkeypatch.setattr(rotina.os, "getloadavg", lambda: (13.0, 1.0, 1.0))
    rotina.refaz("C1", "troca o gancho")
    ev = fab.eventos()[-1]
    assert fab.claudes == [] and ev["tipo"] == "espera" and ev["acao"] == "refaz" and ev["ajuste"] == "troca o gancho"


def test_ouvir_retoma_espera_uma_vez(fab, monkeypatch):
    item("C1", [{"tipo": "ok", "codigo": "C1", "etapa": "roteiro", "msg": "1"}])
    monkeypatch.setattr(whats, "respostas", lambda eventos: [])
    carga = {"v": 13.0}
    monkeypatch.setattr(rotina.os, "getloadavg", lambda: (carga["v"], 1.0, 1.0))
    rotina.continuar("C1")
    rotina.cmd_ouvir()
    assert fab.claudes == []  # ainda carregado
    carga["v"] = 2.0
    rotina.cmd_ouvir()
    rotina.cmd_ouvir()
    assert len(fab.claudes) == 1 and fab.claudes[0][1]["etapa"] == "render"
    assert etapa(fab, "C1") == "aguarda_video"


def test_ouvir_retoma_refaz_com_o_ajuste(fab, monkeypatch):
    item("C1", [{"tipo": "ajuste", "codigo": "C1", "etapa": "video", "texto": "troca", "msg": "1"}])
    monkeypatch.setattr(whats, "respostas", lambda eventos: [])
    registro.anota({"tipo": "espera", "codigo": "C1", "acao": "refaz", "ajuste": "troca"}, rotina.ARQ)
    rotina.cmd_ouvir()
    assert fab.claudes[0][0] == "ajustar" and fab.claudes[0][1]["ajuste"] == "troca"


def test_agenda_atrasado_nao_pega_slot_de_item_planejado(fab, monkeypatch):
    pronto_para_agendar(fab)
    registro.anota({"tipo": "horario", "codigo": "C2", "marca": "civitasly", "peca": "reel", "data": "2026-12-21", "hora": "19:00",
                    "modelo": "Viagem", "objetivo": "Engajamento", "tema": "t"}, rotina.ARQ)
    monkeypatch.setattr(rotina, "agora", lambda: datetime(2026, 12, 21, 13, 0, tzinfo=registro.FUSO))
    rotina.agenda("C1")
    assert fab.rascunhos[0][-1] == "2026-12-22T12:00:00-03:00"


def test_agenda_slot_proprio_ocupado_por_outro_move(fab):
    pronto_para_agendar(fab, "C2")
    registro.anota({"tipo": "horario", "codigo": "C1", "marca": "civitasly", "peca": "reel", "data": "2026-12-20", "hora": "12:00",
                    "modelo": "Viagem", "objetivo": "Engajamento", "tema": "t"}, rotina.ARQ)
    registro.anota({"tipo": "agendado", "codigo": "C1", "data": "2026-12-21", "hora": "12:00"}, rotina.ARQ)
    rotina.agenda("C2")  # C2 esta em 21/12 12:00, ocupado pelo agendado de C1
    assert fab.rascunhos[0][-1] != "2026-12-21T12:00:00-03:00"


# ---- Task 2 (notícias): comando noticias ----

import noticias  # noqa: E402

CAND = [
    {"titulo": "Selic sobe para 15% - G1", "fonte": "G1", "link": "https://n/1", "data": "2026-12-21T05:00:00-03:00"},
    {"titulo": "Aluguel dispara - Folha", "fonte": "Folha", "link": "https://n/2", "data": "2026-12-21T04:00:00-03:00"},
]
HOJE_N = date(2026, 12, 21)
AGORA_N = datetime(2026, 12, 21, 7, 0, tzinfo=registro.FUSO)


@pytest.fixture
def nt(fab, monkeypatch):
    monkeypatch.setattr(rotina, "agora", lambda: AGORA_N)
    monkeypatch.setattr(rotina, "hoje", lambda: AGORA_N.date())
    fab.avisos = fab.enviados
    fab.cand = list(CAND)
    fab.buscas = []

    def busca(termos, agora_):
        fab.buscas.append(termos)
        if fab.cand is None:
            raise RuntimeError("busca de notícias falhou")
        return fab.cand

    monkeypatch.setattr(rotina.noticias, "busca", busca)
    fab.resposta = lambda marca: {"etapa": "aguarda_roteiro", "modelo": "Colagem, narrada", "gasto": "~900 caracteres",
                                  "resumo": "r", "noticia": {"link": "https://n/1", "titulo": "Selic sobe para 15% - G1", "fonte": "G1"}}
    fab.escreve = None
    fab.kw = []

    def fake_claude(prompt, vars, timeout, ferramentas=rotina.FERRAMENTAS):
        fab.claudes.append((prompt, vars))
        fab.kw.append(ferramentas)
        pac = Path(vars["pacote"])
        r = fab.resposta(vars["marca"])
        if r is not None:
            (pac / "fila.json").write_text(json.dumps(r))
            (pac / "roteiro.md").write_text("roteiro")

    monkeypatch.setattr(rotina, "claude", fake_claude)
    return fab


def busca_ev(c, marca=None):
    return [e for e in c.eventos() if e["tipo"] == "busca_noticias" and (marca is None or e["marca"] == marca)]


def test_noticias_depois_do_corte_nao_roda(nt, monkeypatch):
    monkeypatch.setattr(rotina, "agora", lambda: datetime(2026, 12, 21, 8, 31, tzinfo=registro.FUSO))
    rotina.cmd_noticias(HOJE_N)
    assert nt.eventos() == [] and nt.claudes == [] and nt.buscas == []


def test_noticias_segunda_rodada_nao_chama_claude(nt):
    rotina.cmd_noticias(HOJE_N)
    n = len(nt.claudes)
    assert n == 2
    rotina.cmd_noticias(HOJE_N)
    assert len(nt.claudes) == n and len(busca_ev(nt)) == 2


def test_noticias_sem_candidatas_nao_chama_claude_nem_avisa(nt):
    nt.cand = []
    rotina.cmd_noticias(HOJE_N)
    assert nt.claudes == [] and nt.enviados == []
    assert [e["resultado"] for e in busca_ev(nt)] == ["nenhuma", "nenhuma"]


def test_noticias_cria_item_extra(nt):
    rotina.cmd_noticias(HOJE_N)
    ev = nt.eventos()
    h = [e for e in ev if e["tipo"] == "horario"]
    assert [e["codigo"] for e in h] == ["C1", "U1"]
    c1 = h[0]
    assert c1["noticia"] is True and c1["hora"] == "21:00" and c1["data"] == "2026-12-21" and c1["publico"] is False
    assert c1["peca"] == "reel" and c1["objetivo"] == "Notícia" and c1["link"] == "https://n/1" and c1["fonte"] == "G1"
    assert c1["modelo"] == "Colagem, narrada" and c1["titulo"] == "Selic sobe para 15% - G1"
    n = [e for e in ev if e["tipo"] == "noticia"][0]
    assert n["link"] == "https://n/1" and n["chave"] == noticias.chave("Selic sobe para 15% - G1") and n["marca"] == "civitasly"
    rp = [e for e in ev if e["tipo"] == "roteiro_pronto"][0]
    assert rp["precisa_ok"] is True and rp["gasto"] == "~900 caracteres" and rp["codigo"] == "C1"
    assert busca_ev(nt, "civitasly")[0]["resultado"] == "noticia"
    assert etapa(nt, "C1") == "aguarda_roteiro" and nt.enviados == []
    v = nt.claudes[0][1]
    assert nt.claudes[0][0] == "noticias" and v["codigo"] == "C1" and v["teto_ok"] is True and v["marca"] == "civitasly"
    assert json.loads((Path(v["pacote"]) / "candidatas.json").read_text()) == CAND
    assert "Tela dividida" in v["modelos"]


def test_noticias_sem_noticia_so_registra_busca(nt):
    nt.resposta = lambda marca: {"etapa": "sem_noticia"}
    rotina.cmd_noticias(HOJE_N)
    assert [t for t in tipos(nt) if t != "reserva"] == ["busca_noticias", "busca_noticias"] and nt.enviados == []
    assert {e["resultado"] for e in busca_ev(nt)} == {"nenhuma"}


def test_noticias_link_fora_da_lista_falha(nt):
    nt.resposta = lambda marca: {"etapa": "aguarda_roteiro", "modelo": "Colagem, narrada", "gasto": "g",
                                 "noticia": {"link": "https://fora/da/lista", "titulo": "x", "fonte": "y"}}
    rotina.cmd_noticias(HOJE_N)
    assert [e["resultado"] for e in busca_ev(nt)] == ["falha", "falha"]
    assert "horario" not in tipos(nt) and "noticia" not in tipos(nt) and len(nt.enviados) == 2


def test_noticias_modelo_proibido_falha(nt):
    nt.resposta = lambda marca: {"etapa": "aguarda_roteiro", "modelo": "Tela dividida", "gasto": "g",
                                 "noticia": {"link": "https://n/1", "titulo": "x", "fonte": "y"}} if marca == "urbanify" else {"etapa": "sem_noticia"}
    rotina.cmd_noticias(HOJE_N)
    assert busca_ev(nt, "urbanify")[0]["resultado"] == "falha"
    assert "horario" not in tipos(nt) and len(nt.enviados) == 1


def test_noticias_busca_falhou_avisa(nt):
    nt.cand = None
    rotina.cmd_noticias(HOJE_N)
    assert [e["resultado"] for e in busca_ev(nt)] == ["falha", "falha"]
    assert nt.claudes == [] and len(nt.enviados) == 2


def test_noticias_falha_de_uma_marca_nao_para_a_outra(nt):
    def r(marca):
        if marca == "civitasly":
            raise RuntimeError("claude -p saiu com código 1")
        return {"etapa": "aguarda_roteiro", "modelo": "Colagem, narrada", "gasto": "g",
                "noticia": {"link": "https://n/2", "titulo": "Aluguel dispara - Folha", "fonte": "Folha"}}

    nt.resposta = r
    rotina.cmd_noticias(HOJE_N)
    assert busca_ev(nt, "civitasly")[0]["resultado"] == "falha"
    assert busca_ev(nt, "urbanify")[0]["resultado"] == "noticia"


def test_noticias_passa_webfetch(nt):
    rotina.cmd_noticias(HOJE_N)
    assert nt.kw and all(k == rotina.FERRAMENTAS + " WebFetch WebSearch" for k in nt.kw)


def test_noticias_teto_estourado(nt, monkeypatch):
    monkeypatch.setattr(rotina, "creditos_usados", lambda: 30000)
    rotina.cmd_noticias(HOJE_N)
    assert nt.claudes[0][1]["teto_ok"] is False


def test_executa_noticia_nunca_solta(fab):
    agendados_do_par(5)  # par Viagem/Engajamento liberado por 5 planejados limpos
    item("C1", [])
    registro.anota({"tipo": "horario", "codigo": "C2", "marca": "civitasly", "peca": "reel", "data": "2026-12-21", "hora": "21:00",
                    "modelo": "Viagem", "objetivo": "Engajamento", "tema": "t", "noticia": True}, rotina.ARQ)
    rotina.continuar("C1")
    assert fab.claudes[-1][1]["solto"] is True  # controle: planejado limpo é solto
    fab.claudes.clear()
    fab.rascunhos.clear()
    rotina.continuar("C2")
    assert fab.claudes[0][1]["solto"] is False
    assert fab.rascunhos == [] and etapa(fab, "C2") == "aguarda_video"


def test_pauta_ignora_horario_de_noticia(ctx, monkeypatch):
    registro.anota({"tipo": "horario", "codigo": "C1", "marca": "civitasly", "peca": "reel", "data": "2026-12-21",
                    "hora": "21:00", "modelo": "Colagem, narrada", "objetivo": "Notícia", "tema": "t", "noticia": True}, rotina.ARQ)
    monkeypatch.setattr(rotina, "claude", lambda p, v, t: preenchida(rotina.SEMANAS / "2026-12-21.json"))
    rotina.cmd_pauta(SEG)
    assert len([e for e in ctx.eventos() if e["tipo"] == "horario" and not e.get("noticia")]) == 18


# ---- Task 3 (notícias): envio na hora, prazos e descarte ----


@pytest.fixture
def nd(fab, monkeypatch):
    fab.msgs = []
    monkeypatch.setattr(whats, "respostas", lambda eventos: [m for m in fab.msgs if not registro.ja_lida(eventos, m["msg"])])

    def quando(h, m=0, d=21):
        t = datetime(2026, 12, d, h, m, tzinfo=registro.FUSO)
        monkeypatch.setattr(rotina, "agora", lambda: t)
        monkeypatch.setattr(rotina, "hoje", lambda: t.date())

    fab.quando = quando
    fab.pronto = lambda cod="C1": _midia(fab, cod)
    return fab


def _midia(fab, cod):
    pac = fab.pacote(cod)
    (pac / "reel").mkdir(parents=True, exist_ok=True)
    (pac / "reel" / "v.mp4").write_bytes(b"v")
    (pac / "legenda-reel.txt").write_text("legenda")
    (pac / "roteiro.md").write_text("roteiro novo")


def noticia(cod="C1", data="2026-12-21", extra=()):
    registro.anota({"tipo": "horario", "codigo": cod, "marca": "civitasly", "peca": "reel", "data": data, "hora": "21:00",
                    "modelo": "Colagem, narrada", "objetivo": "Notícia", "tema": "t", "publico": False, "noticia": True,
                    "link": "https://n/1", "fonte": "G1", "titulo": "t"}, rotina.ARQ)
    for e in extra:
        registro.anota({"codigo": cod, **e}, rotina.ARQ)


ROT_PRONTO = {"tipo": "roteiro_pronto", "precisa_ok": True}
ENV_R, ENV_V = {"tipo": "enviado", "etapa": "roteiro"}, {"tipo": "enviado", "etapa": "video"}
OK_R = {"tipo": "ok", "etapa": "roteiro", "msg": "m1"}


def descartados(c):
    return [e for e in c.eventos() if e["tipo"] == "descartado"]


def test_noticia_ajuste_reenvia_na_hora(nd):
    noticia(extra=[ROT_PRONTO, ENV_R, {"tipo": "ajuste", "etapa": "roteiro", "texto": "a", "msg": "m2"}, ROT_PRONTO])
    nd.pronto()
    nd.quando(10, 30)
    rotina.cmd_ouvir()
    assert len(nd.enviados) == 1 and "roteiro novo" in nd.enviados[0][0]
    assert tipos(nd).count("enviado") == 2
    rotina.cmd_ouvir()
    assert len(nd.enviados) == 1


def test_noticia_video_atrasado_vai_na_hora(nd):
    noticia(extra=[ROT_PRONTO, ENV_R, OK_R, {"tipo": "video_pronto"}])
    nd.pronto()
    nd.quando(15, 10)
    rotina.cmd_ouvir()
    assert len(nd.enviados) == 1 and nd.enviados[0][1].name == "v.mp4" and "legenda" in nd.enviados[0][0]


def test_noticia_nao_envia_antes_da_janela(nd):
    noticia(extra=[ROT_PRONTO, ENV_R, OK_R, {"tipo": "video_pronto"}])
    nd.pronto()
    nd.quando(11, 0)
    rotina.cmd_ouvir()
    assert nd.enviados == []
    nd.quando(8, 0)
    item("C2", [{"tipo": "roteiro_pronto", "precisa_ok": True, "codigo": "C2"}])  # outro código, planejado: ignorado
    rotina.cmd_ouvir()
    assert nd.enviados == []
    nd.quando(14, 0)
    rotina.cmd_enviar("14:00")
    assert len(nd.enviados) == 1


def test_noticia_sem_ok_roteiro_ate_12_descarta(nd):
    noticia(extra=[ROT_PRONTO, ENV_R])
    nd.quando(12, 0)
    rotina.cmd_ouvir()
    assert descartados(nd) == [] and etapa(nd, "C1") == "aguarda_roteiro"
    nd.quando(12, 1)
    rotina.cmd_ouvir()
    rotina.cmd_ouvir()
    assert len(descartados(nd)) == 1 and etapa(nd, "C1") == "descartado"
    assert len(nd.enviados) == 1 and nd.enviados[0][0].startswith("C1 notícia descartada: ")


def test_noticia_sem_agendar_ate_20_descarta(nd):
    noticia(extra=[ROT_PRONTO, ENV_R, OK_R, {"tipo": "video_pronto"}, ENV_V])
    nd.quando(20, 0)
    rotina.cmd_ouvir()
    assert descartados(nd) == []
    nd.quando(20, 1)
    rotina.cmd_ouvir()
    assert etapa(nd, "C1") == "descartado" and len(nd.enviados) == 1


def test_render_depois_do_prazo_fica_descartado(nd, monkeypatch):
    noticia(extra=[ROT_PRONTO, ENV_R, OK_R])
    nd.quando(19, 50)
    nd.escreve = {"etapa": "aguarda_video", "gasto": "0", "resumo": "r", "erro": None}
    antes = rotina.claude

    def lento(prompt, vars, timeout):
        antes(prompt, vars, timeout)
        nd.quando(20, 30)

    monkeypatch.setattr(rotina, "claude", lento)
    rotina.continuar("C1")
    assert etapa(nd, "C1") == "descartado" and "video_pronto" not in tipos(nd) and nd.rascunhos == []
    assert len(nd.enviados) == 1 and "descartada" in nd.enviados[0][0]


def test_executa_nao_anota_se_outro_processo_descartou(nd, monkeypatch):
    noticia(extra=[ROT_PRONTO, ENV_R, OK_R])
    nd.quando(19, 50)
    nd.escreve = {"etapa": "aguarda_video", "gasto": "0", "resumo": "r", "erro": None}
    antes = rotina.claude

    def outro(prompt, vars, timeout):
        antes(prompt, vars, timeout)
        registro.anota({"tipo": "descartado", "codigo": "C1", "motivo": "x"}, rotina.ARQ)

    monkeypatch.setattr(rotina, "claude", outro)
    rotina.continuar("C1")
    assert tipos(nd)[-1] == "descartado" and "video_pronto" not in tipos(nd)


def test_agenda_noticia_depois_das_21_descarta(nd, monkeypatch):
    noticia(extra=[ROT_PRONTO, ENV_R, OK_R, {"tipo": "video_pronto"}, ENV_V])
    nd.pronto()
    nd.quando(21, 5)
    monkeypatch.setattr(rotina.pauta, "proximo_livre", lambda *a, **k: pytest.fail("proximo_livre"))
    rotina.agenda("C1")
    assert nd.rascunhos == [] and etapa(nd, "C1") == "descartado" and len(nd.enviados) == 1


def test_agenda_noticia_antes_das_21_agenda_no_proprio_horario(nd):
    noticia(extra=[ROT_PRONTO, ENV_R, OK_R, {"tipo": "video_pronto"}, ENV_V])
    nd.pronto()
    nd.quando(20, 30)
    rotina.agenda("C1")
    assert nd.rascunhos[0][-1] == "2026-12-21T21:00:00-03:00" and etapa(nd, "C1") == "agendado"


def test_resposta_a_descartada(nd):
    noticia(extra=[ROT_PRONTO, ENV_R, {"tipo": "descartado", "motivo": "m"}])
    nd.msgs.append(msg(1, "C1", "ok"))
    nd.quando(12, 5)
    rotina.cmd_ouvir()
    assert nd.enviados == [("C1 descartada", None)]


def test_planejado_continua_igual(nd):
    item("C1", [ROT_PRONTO | {"codigo": "C1"}])
    nd.pronto()
    nd.quando(10, 30)
    rotina.cmd_ouvir()
    assert nd.enviados == []
    nd.quando(9, 0, d=22)
    rotina.cmd_enviar("09:00")
    assert len(nd.enviados) == 1 and etapa(nd, "C1") == "aguarda_roteiro"


def test_enviar_nao_manda_noticia_vencida(nd):
    noticia(data="2026-12-20", extra=[ROT_PRONTO])
    nd.pronto()
    nd.quando(9, 0)
    rotina.cmd_enviar("09:00")
    assert etapa(nd, "C1") == "descartado" and "enviado" not in tipos(nd)
    assert len(nd.enviados) == 1 and nd.enviados[0][0].startswith("C1 notícia descartada")


def test_ok_em_tempo_nao_e_descartado_pelo_ouvir_atrasado(nd):
    noticia(extra=[ROT_PRONTO, ENV_R])
    nd.msgs.append({"msg": "9", "ts": "2026-12-21 11:58:00-03:00", "codigo": "C1", "texto": "ok"})
    nd.quando(12, 0, d=21)
    t = datetime(2026, 12, 21, 12, 0, 30, tzinfo=registro.FUSO)
    rotina.agora = lambda: t
    rotina.cmd_ouvir()
    assert descartados(nd) == [] and [e for e in nd.eventos() if e["tipo"] == "ok"][0]["etapa"] == "roteiro"


def test_ok_do_video_em_tempo_nao_e_descartado(nd):
    noticia(extra=[ROT_PRONTO, ENV_R, OK_R, {"tipo": "video_pronto"}, ENV_V])
    nd.pronto()
    nd.msgs.append({"msg": "9", "ts": "2026-12-21 19:59:00-03:00", "codigo": "C1", "texto": "ok"})
    t = datetime(2026, 12, 21, 20, 0, 30, tzinfo=registro.FUSO)
    rotina.agora = lambda: t
    rotina.cmd_ouvir()
    assert descartados(nd) == [] and etapa(nd, "C1") == "agendado"
    assert [e for e in nd.eventos() if e["tipo"] == "ok"][-1]["etapa"] == "video"


def test_resposta_tardia_ainda_descarta(nd):
    noticia(extra=[ROT_PRONTO, ENV_R])
    nd.msgs.append({"msg": "9", "ts": "2026-12-21 12:00:05-03:00", "codigo": "C1", "texto": "ok"})
    t = datetime(2026, 12, 21, 12, 1, tzinfo=registro.FUSO)
    rotina.agora = lambda: t
    rotina.cmd_ouvir()
    assert len(descartados(nd)) == 1


def test_ouvir_as_09_nao_duplica_o_envio_fixo(nd):
    noticia(extra=[ROT_PRONTO])
    nd.pronto()
    nd.quando(9, 0)
    rotina.cmd_ouvir()
    assert nd.enviados == []
    nd.quando(9, 5)
    rotina.cmd_ouvir()
    assert len(nd.enviados) == 1


# ---- Revisão final (notícias) ----


def test_noticias_carrega_site_ate_o_horario(nt):
    nt.cand = [{**c, "site": "https://valor.globo.com"} for c in CAND]
    rotina.cmd_noticias(HOJE_N)
    c1 = [e for e in nt.eventos() if e["tipo"] == "horario"][0]
    n = [e for e in nt.eventos() if e["tipo"] == "noticia"][0]
    assert c1["site"] == "https://valor.globo.com" and n["site"] == "https://valor.globo.com"


def test_noticias_reserva_codigo_durante_o_claude(nt, monkeypatch):
    antes = rotina.claude

    def com_pauta(prompt, vars, timeout, ferramentas=rotina.FERRAMENTAS):
        if vars["marca"] == "civitasly":  # cmd_pauta roda enquanto o claude pensa
            registro.anota({"tipo": "horario", "codigo": registro.novo_codigo(registro.le(rotina.ARQ), "civitasly"),
                            "marca": "civitasly", "peca": "reel", "data": "2026-12-22", "hora": "12:00",
                            "modelo": "Viagem", "objetivo": "Engajamento", "tema": "t"}, rotina.ARQ)
        antes(prompt, vars, timeout, ferramentas)

    monkeypatch.setattr(rotina, "claude", com_pauta)
    rotina.cmd_noticias(HOJE_N)
    h = {e["codigo"]: e for e in nt.eventos() if e["tipo"] == "horario" and e["marca"] == "civitasly"}
    assert sorted(h) == ["C1", "C2"] and h["C1"].get("noticia") is True and not h["C2"].get("noticia")


def test_ouvir_sem_messages_db_segue(nd, monkeypatch):
    boa, chamadas = whats.respostas, []

    def quebra(eventos):
        chamadas.append(1)
        if len(chamadas) == 1:
            raise OSError("unable to open database file")
        return boa(eventos)

    monkeypatch.setattr(whats, "respostas", quebra)
    noticia(extra=[ROT_PRONTO, ENV_R, {"tipo": "ajuste", "etapa": "roteiro", "texto": "a", "msg": "m2"}, ROT_PRONTO])
    nd.pronto()
    nd.quando(10, 30)
    rotina.cmd_ouvir()
    assert len(nd.enviados) == 1 and "roteiro novo" in nd.enviados[0][0]  # _noticias_prontas rodou


def test_roteiro_de_noticia_leva_fonte(nd):
    noticia(extra=[ROT_PRONTO])
    registro.anota({"tipo": "horario", "codigo": "C3", "marca": "civitasly", "peca": "reel", "data": "2026-12-21", "hora": "21:00",
                    "modelo": "Colagem, narrada", "objetivo": "Notícia", "tema": "t", "publico": False, "noticia": True,
                    "link": "https://n/9", "fonte": "Valor", "site": "https://valor.globo.com", "titulo": "t"}, rotina.ARQ)
    registro.anota({"tipo": "roteiro_pronto", "precisa_ok": True, "codigo": "C3"}, rotina.ARQ)
    nd.pronto("C1")
    nd.pronto("C3")
    nd.quando(9, 0)
    rotina.cmd_enviar("09:00")
    textos = {t for t, _ in nd.enviados}
    assert any("Fonte: G1 https://n/1" in t for t in textos)
    assert any("Fonte: Valor (https://valor.globo.com) https://n/9" in t for t in textos)


def test_envia_item_pula_se_etapa_ja_foi_enviada(nd, monkeypatch):
    noticia(extra=[ROT_PRONTO])
    nd.pronto()
    nd.quando(9, 0)
    it = registro.situacao(rotina.registro.le(rotina.ARQ))["C1"]
    eventos = registro.le(rotina.ARQ)
    antes = rotina._pacote_do

    def outro_enviou(i):  # o outro processo marca enviado enquanto este monta a mensagem
        registro.anota({"tipo": "enviado", "codigo": "C1", "etapa": "roteiro"}, rotina.ARQ)
        return antes(i)

    monkeypatch.setattr(rotina, "_pacote_do", outro_enviou)
    rotina._envia_item("C1", it, "roteiro", eventos)
    assert nd.enviados == [] and tipos(nd).count("enviado") == 1


def test_noticia_video_de_ajuste_reenvia_na_hora(nd):
    noticia(extra=[ROT_PRONTO, ENV_R, OK_R, {"tipo": "video_pronto"}, ENV_V,
                   {"tipo": "ajuste", "etapa": "video", "texto": "troca", "msg": "m3"}, {"tipo": "video_pronto"}])
    nd.pronto()
    nd.quando(16, 0)
    rotina.cmd_ouvir()
    assert len(nd.enviados) == 1 and nd.enviados[0][1].name == "v.mp4" and etapa(nd, "C1") == "aguarda_video"
    rotina.cmd_ouvir()
    assert len(nd.enviados) == 1


def test_erro_no_descarte_nao_derruba_planejado(nd, monkeypatch):
    item("C1", [ROT_PRONTO | {"codigo": "C1"}])
    nd.pronto()
    nd.quando(9, 0, d=22)
    monkeypatch.setattr(rotina, "_descarta_vencidas", lambda *a: (_ for _ in ()).throw(KeyError("noticias")))
    rotina.cmd_enviar("09:00")
    assert any(e["tipo"] == "aviso" and "descarte" in e["texto"] for e in nd.eventos())
    assert "falha" not in tipos(nd) and len(nd.enviados) >= 1


_CREDITOS_REAL = rotina.creditos_usados


def test_creditos_usados_sem_chave_vira_runtime_error(monkeypatch):
    import voz_elevenlabs

    def sem_chave():
        raise SystemExit("sem chave: defina ELEVENLABS_API_KEY")

    monkeypatch.setattr(voz_elevenlabs, "chave", sem_chave)
    with pytest.raises(RuntimeError, match="sem chave"):
        rotina.creditos_usados()


def test_noticias_sem_chave_elevenlabs_segue_com_teto_falso(nt, monkeypatch):
    import voz_elevenlabs

    def sem_chave():
        raise SystemExit("sem chave: defina ELEVENLABS_API_KEY")

    monkeypatch.setattr(voz_elevenlabs, "chave", sem_chave)
    monkeypatch.setattr(rotina, "creditos_usados", _CREDITOS_REAL)
    rotina.cmd_noticias(HOJE_N)
    assert nt.claudes[0][1]["teto_ok"] is False and busca_ev(nt, "civitasly")[0]["resultado"] == "noticia"


def test_env_arquivo_expande_home_e_creditos_le_a_chave(tmp_path, monkeypatch):
    import voz_elevenlabs  # noqa: F401  (módulo real, para chave() ler o arquivo)
    monkeypatch.setitem(sys.modules, "voz_elevenlabs", sys.modules.get("voz_elevenlabs") or __import__("voz_elevenlabs"))
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.delenv("ELEVENLABS_API_KEY", raising=False)
    (tmp_path / "chaves.env").write_text("ELEVENLABS_API_KEY=chave-falsa\n")
    env = tmp_path / "claude.env"
    env.write_text("ELEVENLABS_ENV_FILE=$HOME/chaves.env\n")
    monkeypatch.setattr(rotina, "CLAUDE_ENV", env)
    assert rotina._env_arquivo() == {"ELEVENLABS_ENV_FILE": str(tmp_path / "chaves.env")}
    monkeypatch.setattr(os, "environ", {**os.environ, **rotina._env_arquivo()})  # o que main() faz
    visto = {}

    class R:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            pass

        def read(self):
            return b'{"character_count": 7}'

    def urlopen(req, timeout=0):
        visto["chave"] = req.get_header("Xi-api-key")
        return R()

    monkeypatch.setattr(rotina.urllib.request, "urlopen", urlopen)
    assert rotina.creditos_usados() == 7 and visto["chave"] == "chave-falsa"


def test_arquivos_reel_pega_a_versao_mais_nova(tmp_path):
    import os
    reel = tmp_path / "reel"
    reel.mkdir()
    for n, nome in enumerate(["x-v1.mp4", "x-v3.mp4", "x-v2.mp4"]):
        (reel / nome).write_bytes(b"x")
        os.utime(reel / nome, (1000 + n, 1000 + n))
    assert rotina._arquivos(tmp_path, "reel") == [reel / "x-v2.mp4"]  # ajuste mais recente, não a ordem do nome
