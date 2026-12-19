import json
import subprocess
from datetime import date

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


def msg(i, codigo, texto):
    return {"msg": str(i), "ts": "x", "codigo": codigo, "texto": texto}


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
    item("C1", [{"tipo": "roteiro_pronto", "codigo": "C1", "precisa_ok": True}])
    ctx.msgs.append(msg(1, "C1", "OK"))
    rotina.cmd_ouvir()
    rotina.cmd_ouvir()
    oks = [e for e in ctx.eventos() if e["tipo"] == "ok"]
    assert len(oks) == 1 and oks[0]["etapa"] == "roteiro" and oks[0]["msg"] == "1"
    assert ctx.chamadas == [("continuar", "C1")]


def test_ouvir_ok_do_video_agenda(ctx):
    item("C1", [{"tipo": "video_pronto", "codigo": "C1"}])
    ctx.msgs.append(msg(1, "C1", "ok"))
    rotina.cmd_ouvir()
    assert ctx.chamadas == [("agenda", "C1")]
    assert [e for e in ctx.eventos() if e["tipo"] == "ok"][0]["etapa"] == "video"


def test_ouvir_ajuste_chama_refaz(ctx):
    item("C1", [{"tipo": "video_pronto", "codigo": "C1"}])
    ctx.msgs.append(msg(1, "C1", "troca o gancho"))
    rotina.cmd_ouvir()
    aj = [e for e in ctx.eventos() if e["tipo"] == "ajuste"]
    assert len(aj) == 1 and aj[0]["texto"] == "troca o gancho" and aj[0]["etapa"] == "video" and aj[0]["msg"] == "1"
    assert ctx.chamadas == [("refaz", "C1", "troca o gancho")]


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


def test_stubs_da_task_4():
    for f, a in ((rotina.continuar, ("C1",)), (rotina.agenda, ("C1",)), (rotina.refaz, ("C1", "x"))):
        with pytest.raises(NotImplementedError):
            f(*a)


def test_main_pauta_segunda_padrao(monkeypatch):
    vistos = []
    monkeypatch.setattr(rotina, "cmd_pauta", lambda s: vistos.append(s))
    monkeypatch.setattr(rotina, "hoje", lambda: date(2026, 12, 19))  # sabado
    rotina.main(["pauta"])
    rotina.main(["pauta", "--segunda", "2027-01-04"])
    assert vistos == [date(2026, 12, 21), date(2027, 1, 4)]
