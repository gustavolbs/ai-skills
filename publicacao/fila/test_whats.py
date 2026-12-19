import io
import json
import sqlite3
import urllib.error

import pytest

import registro
import whats

DESTINO = "5500000000000@s.whatsapp.net"
TOKEN = "tok-secreto-xyz"


@pytest.fixture
def cfg(tmp_path, monkeypatch):
    c = tmp_path / "w.json"
    c.write_text(json.dumps({"destino": DESTINO}))
    t = tmp_path / "token"
    t.write_text(TOKEN + "\n")
    monkeypatch.setattr(whats, "CONFIG", c)
    monkeypatch.setattr(whats, "TOKEN_ARQ", t)
    monkeypatch.delenv("WHATSAPP_BRIDGE_TOKEN", raising=False)
    monkeypatch.setattr(whats, "OUTBOX", tmp_path / "outbox")
    return tmp_path


def banco(tmp_path, monkeypatch, linhas):
    db = tmp_path / "m.db"
    con = sqlite3.connect(db)
    con.execute("create table messages(id text, chat_jid text, sender text, content text, timestamp text, is_from_me integer)")
    con.executemany("insert into messages values(?,?,?,?,?,?)", linhas)
    con.commit()
    con.close()
    monkeypatch.setenv("WHATSAPP_DB_PATH", str(db))


def test_respostas_ignora_prefixo_fila(cfg, monkeypatch):
    banco(cfg, monkeypatch, [
        ("1", DESTINO, "x", "[fila] C1 ok", "2026-12-19 11:00:00-03:00", 1),
        ("2", DESTINO, "x", "c1 ok", "2026-12-19 11:01:00-03:00", 1),
        ("3", "outro@s.whatsapp.net", "x", "C2 ok", "2026-12-19 11:02:00-03:00", 1),
        ("4", DESTINO, "x", "C3 ok", "2026-12-19 11:03:00-03:00", 0),
        ("5", DESTINO, "x", "oi tudo bem", "2026-12-19 11:04:00-03:00", 1),
    ])
    assert whats.respostas([]) == [{"msg": "2", "ts": "2026-12-19 11:01:00-03:00", "codigo": "C1", "texto": "ok"}]


def test_respostas_ignora_lida(cfg, monkeypatch):
    banco(cfg, monkeypatch, [
        ("1", DESTINO, "x", "C1 ok", "2026-12-19 11:00:00-03:00", 1),
        ("2", DESTINO, "x", "U2 troca o gancho", "2026-12-19 11:01:00-03:00", 1),
    ])
    out = whats.respostas([{"tipo": "ok", "msg": "1"}])
    assert [m["msg"] for m in out] == ["2"] and out[0]["texto"] == "troca o gancho"


def test_eh_ok():
    assert whats.eh_ok("OK!") and whats.eh_ok("👍") and whats.eh_ok(" Pode. ")
    assert not whats.eh_ok("ok mas troca o gancho")


class Resp:
    def __init__(self, status=200, corpo=b'{"success": true}'):
        self.status, self.corpo = status, corpo

    def read(self):
        return self.corpo

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_envia_texto_e_arquivo(cfg, monkeypatch, tmp_path):
    vistos = []

    def fake(req, timeout=None):
        vistos.append((req, timeout))
        return Resp()

    monkeypatch.setattr(whats.urllib.request, "urlopen", fake)
    whats.envia("oi")
    arq = tmp_path / "pacote" / "v.mp4"
    arq.parent.mkdir()
    arq.write_bytes(b"x")
    whats.envia("video", arq)
    copia = tmp_path / "outbox" / "v.mp4"  # o bridge so le arquivos do outbox
    assert copia.read_bytes() == b"x"
    r1, t = vistos[0]
    assert t == 30 and r1.full_url.endswith("/send")
    assert json.loads(r1.data) == {"recipient": DESTINO, "message": "[fila] oi"}
    assert r1.get_header("Authorization") == f"Bearer {TOKEN}"
    assert json.loads(vistos[1][0].data) == {"recipient": DESTINO, "media_path": str(copia.resolve()), "message": "[fila] video"}


def test_envia_sem_token_na_excecao(cfg, monkeypatch):
    def fake(req, timeout=None):
        raise urllib.error.HTTPError(req.full_url, 500, "err", {}, io.BytesIO(f"falhou {TOKEN} {DESTINO}".encode()))

    monkeypatch.setattr(whats.urllib.request, "urlopen", fake)
    with pytest.raises(RuntimeError) as e:
        whats.envia("oi")
    msg = str(e.value)
    assert "500" in msg and TOKEN not in msg and DESTINO not in msg and "5500000000000" not in msg


def test_envia_success_false(cfg, monkeypatch):
    monkeypatch.setattr(whats.urllib.request, "urlopen", lambda req, timeout=None: Resp(200, b'{"success": false, "message": "x"}'))
    with pytest.raises(RuntimeError):
        whats.envia("oi")


def test_envia_bridge_fora_do_ar(cfg, monkeypatch):
    def fake(req, timeout=None):
        raise urllib.error.URLError("Connection refused")

    monkeypatch.setattr(whats.urllib.request, "urlopen", fake)
    with pytest.raises(RuntimeError, match="inacessível") as e:
        whats.envia("oi")
    assert TOKEN not in str(e.value)
    monkeypatch.setattr(whats.urllib.request, "urlopen", lambda req, timeout=None: (_ for _ in ()).throw(TimeoutError("t")))
    with pytest.raises(RuntimeError, match="inacessível"):
        whats.envia("oi")


def test_eh_ok_ignora_tom_de_pele_e_seletor():
    assert whats.eh_ok("👍🏽") and whats.eh_ok("👍️") and whats.eh_ok("👍🏻")


def test_token_do_ambiente_sem_espaco(cfg, monkeypatch):
    monkeypatch.setenv("WHATSAPP_BRIDGE_TOKEN", " abc\n")
    assert whats._token() == "abc"


def test_envia_erro_http_sem_corpo(cfg, monkeypatch):
    def fake(req, timeout=None):
        raise urllib.error.HTTPError(req.full_url, 500, "err", {}, io.BytesIO(b"MARCADOR-CORPO"))

    monkeypatch.setattr(whats.urllib.request, "urlopen", fake)
    with pytest.raises(RuntimeError) as e:
        whats.envia("oi")
    assert "500" in str(e.value) and "MARCADOR-CORPO" not in str(e.value)
