import io
import json
import urllib.error
from pathlib import Path

import pytest

import rascunho

CHAVE = "chave-secreta-123"
INTEGRACOES = [
    {"id": "ig1", "name": "Civitasly | App", "identifier": "instagram-standalone", "profile": "civitasly", "disabled": False},
    {"id": "tt1", "name": "Civitasly | App", "identifier": "tiktok", "profile": "civitasly", "disabled": False},
]


def pacote_reel(tmp_path, tiktok="legenda curta"):
    (tmp_path / "reel").mkdir()
    (tmp_path / "reel" / "x.mp4").write_bytes(b"video")
    (tmp_path / "legenda-reel.txt").write_text("legenda do reel\n")
    if tiktok is not None:
        (tmp_path / "legenda-tiktok.txt").write_text(tiktok)
    return tmp_path


def pacote_carrossel(tmp_path):
    (tmp_path / "carrossel").mkdir()
    for n in (1, 2, 10):
        (tmp_path / "carrossel" / f"s{n}.png").write_bytes(b"png")
    (tmp_path / "legenda-carrossel.txt").write_text("legenda do carrossel")
    (tmp_path / "alt-carrossel.txt").write_text("um\ndois\ndez\n")
    return tmp_path


class Resp:
    def __init__(self, dados):
        self.dados = dados

    def read(self):
        return json.dumps(self.dados).encode()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass


@pytest.fixture
def http(monkeypatch, tmp_path):
    """HTTP falso: registra chamadas; `erro_upload` troca o upload por um erro."""
    chamadas = []
    estado = {"posts": None, "erro_upload": None, "integracoes": INTEGRACOES}

    def urlopen(req, *a, **k):
        chamadas.append((req.get_method(), req.full_url.split("/v1")[-1], req.data))
        assert req.get_header("Authorization") == CHAVE
        if req.full_url.endswith("/integrations"):
            return Resp(estado["integracoes"])
        if req.full_url.endswith("/upload"):
            if estado["erro_upload"]:
                raise urllib.error.HTTPError(req.full_url, estado["erro_upload"], "x", {}, io.BytesIO(b"corpo do erro"))
            return Resp({"id": "m1", "path": "https://u/x.mp4"})
        return Resp(estado["posts"] or [{"postId": "p1", "integration": "ig1"}, {"postId": "p2", "integration": "tt1"}])

    monkeypatch.setattr(rascunho.urllib.request, "urlopen", urlopen)
    env = tmp_path.parent / f"{tmp_path.name}-api.env"
    env.write_text(f"POSTIZ_API_KEY={CHAVE}\n")
    monkeypatch.setattr(rascunho, "ENV", env)
    http.chamadas, http.estado = chamadas, estado
    return chamadas, estado


def test_le_pacote_reel(tmp_path):
    p = rascunho.le_pacote(pacote_reel(tmp_path))
    assert p["tipo"] == "reel"
    assert p["legenda"] == "legenda do reel"
    assert p["tiktok"] == "legenda curta"


def test_le_pacote_carrossel_ordem_numerica_e_alt(tmp_path):
    p = rascunho.le_pacote(pacote_carrossel(tmp_path))
    assert p["tipo"] == "carrossel"
    assert [m.name for m in p["midia"]] == ["s1.png", "s2.png", "s10.png"]
    assert p["alt"] == ["um", "dois", "dez"]


def test_tiktok_legenda_longa_para(tmp_path, http):
    pasta = pacote_reel(tmp_path, tiktok="x" * 151)
    with pytest.raises(SystemExit):
        rascunho.main([str(pasta), "--marca", "civitasly"])
    assert http[0] == []


def test_monta_post_draft(tmp_path):
    p = rascunho.le_pacote(pacote_reel(tmp_path))
    corpo = rascunho.monta_post(p, {"instagram": "ig1", "tiktok": "tt1"}, [{"id": "m1", "path": "u"}], False, "2026-12-19T18:00:00-03:00")
    assert corpo["type"] == "draft"
    ig, tt = corpo["posts"]
    assert ig["settings"] == {"__type": "instagram-standalone", "post_type": "post", "is_trial_reel": False, "made_with_ai": True}
    assert tt["settings"]["video_made_with_ai"] is True
    assert tt["settings"]["__type"] == "tiktok" and tt["settings"]["privacy_level"] == "SELF_ONLY"
    assert tt["value"][0]["content"] == "legenda curta"


def test_teste_liga_trial(tmp_path):
    p = rascunho.le_pacote(pacote_reel(tmp_path))
    corpo = rascunho.monta_post(p, {"instagram": "ig1", "tiktok": None}, [{"id": "m1", "path": "u"}], True, "d")
    assert corpo["posts"][0]["settings"]["is_trial_reel"] is True
    assert len(corpo["posts"]) == 1


def test_carrossel_alt_por_slide_sem_tiktok(tmp_path):
    p = rascunho.le_pacote(pacote_carrossel(tmp_path))
    media = [{"id": f"m{i}", "path": f"u{i}"} for i in range(3)]
    corpo = rascunho.monta_post(p, {"instagram": "ig1", "tiktok": "tt1"}, media, False, "d")
    assert [i["alt"] for i in corpo["posts"][0]["value"][0]["image"]] == ["um", "dois", "dez"]
    assert len(corpo["posts"]) == 1


def test_chave_ausente(tmp_path):
    env = tmp_path / "api.env"
    env.write_text("OUTRA=1\n")
    with pytest.raises(SystemExit) as e:
        rascunho.le_chave(env)
    assert str(env) in str(e.value)


def test_upload_401_nao_cria_post(tmp_path, http, capsys):
    http[1]["erro_upload"] = 401
    with pytest.raises(SystemExit) as e:
        rascunho.main([str(pacote_reel(tmp_path)), "--marca", "civitasly"])
    assert "401" in str(e.value) and "corpo do erro" in str(e.value)
    assert not any(c[0] == "POST" and c[1] == "/posts" for c in http[0])
    assert CHAVE not in capsys.readouterr().out + str(e.value)


def test_sem_tiktok(tmp_path, http, capsys):
    http[1]["integracoes"] = INTEGRACOES[:1]
    rascunho.main([str(pacote_reel(tmp_path)), "--marca", "civitasly"])
    out = capsys.readouterr().out
    assert "instagram: rascunho p1" in out
    assert "tiktok: sem conta" in out
    posts = [c for c in http[0] if c[1] == "/posts"]
    assert len(json.loads(posts[0][2])["posts"]) == 1


def test_tiktok_sem_title_e_legenda_longa(tmp_path):
    longa = ("palavra " * 15).strip()[:120]
    p = rascunho.le_pacote(pacote_reel(tmp_path, tiktok=longa))
    corpo = rascunho.monta_post(p, {"instagram": "ig1", "tiktok": "tt1"}, [{"id": "m1", "path": "u"}], False, "d")
    tt = corpo["posts"][1]
    assert "title" not in tt["settings"]
    assert tt["value"][0]["content"] == longa


def test_sem_ia_desliga_rotulos(tmp_path):
    p = rascunho.le_pacote(pacote_reel(tmp_path))
    corpo = rascunho.monta_post(p, {"instagram": "ig1", "tiktok": "tt1"}, [{"id": "m1", "path": "u"}], False, "d", ia=False)
    assert corpo["posts"][0]["settings"]["made_with_ai"] is False
    assert corpo["posts"][1]["settings"]["video_made_with_ai"] is False


def test_sem_ia_na_cli(tmp_path, http):
    rascunho.main([str(pacote_reel(tmp_path)), "--marca", "civitasly", "--sem-ia"])
    corpo = json.loads([c for c in http[0] if c[1] == "/posts"][0][2])
    assert corpo["posts"][0]["settings"]["made_with_ai"] is False


def test_resposta_sem_post_id_sai_com_erro(tmp_path, http, capsys):
    http[1]["posts"] = {"errors": "invalido"}
    with pytest.raises(SystemExit) as e:
        rascunho.main([str(pacote_reel(tmp_path)), "--marca", "civitasly"])
    assert e.value.code not in (0, None)
    assert "invalido" in capsys.readouterr().out + str(e.value)


def test_resposta_integration_como_objeto(tmp_path, http, capsys):
    http[1]["posts"] = [{"postId": "p1", "integration": {"id": "ig1"}}, {"postId": "p2", "integration": {"id": "tt1"}}]
    rascunho.main([str(pacote_reel(tmp_path)), "--marca", "civitasly"])
    out = capsys.readouterr().out
    assert "instagram: rascunho p1" in out and "tiktok: rascunho p2" in out


def test_tiktok_legenda_ausente_para(tmp_path, http):
    with pytest.raises(SystemExit):
        rascunho.main([str(pacote_reel(tmp_path, tiktok=None)), "--marca", "civitasly"])
    assert http[0] == []


def corpo_posts(http):
    return json.loads([c for c in http[0] if c[1] == "/posts"][0][2])


def test_reel_teste_por_padrao(tmp_path, http):
    rascunho.main([str(pacote_reel(tmp_path)), "--marca", "civitasly"])
    assert corpo_posts(http)["posts"][0]["settings"]["is_trial_reel"] is True
    assert json.loads((tmp_path / "postiz.json").read_text())["teste"] is True


def test_publico_desliga_trial(tmp_path, http):
    rascunho.main([str(pacote_reel(tmp_path)), "--marca", "civitasly", "--publico"])
    assert corpo_posts(http)["posts"][0]["settings"]["is_trial_reel"] is False
    assert json.loads((tmp_path / "postiz.json").read_text())["teste"] is False


def test_carrossel_nunca_trial(tmp_path, http):
    rascunho.main([str(pacote_carrossel(tmp_path)), "--marca", "civitasly"])
    assert corpo_posts(http)["posts"][0]["settings"]["is_trial_reel"] is False


def test_agendar_usa_schedule(tmp_path, http):
    rascunho.main([str(pacote_reel(tmp_path)), "--marca", "civitasly", "--agendar", "--quando", "2026-12-21T12:00:00-03:00"])
    corpo = corpo_posts(http)
    assert corpo["type"] == "schedule" and corpo["date"] == "2026-12-21T12:00:00-03:00"


def test_sem_agendar_continua_draft(tmp_path, http):
    rascunho.main([str(pacote_reel(tmp_path)), "--marca", "civitasly"])
    assert corpo_posts(http)["type"] == "draft"


def test_teste_flag_removida(tmp_path, http):
    with pytest.raises(SystemExit):
        rascunho.main([str(pacote_reel(tmp_path)), "--marca", "civitasly", "--teste"])
    assert http[0] == []


def test_dois_mp4_param(tmp_path, http):
    pasta = pacote_reel(tmp_path)
    (pasta / "reel" / "y.mp4").write_bytes(b"v2")
    with pytest.raises(SystemExit) as e:
        rascunho.main([str(pasta), "--marca", "civitasly"])
    assert "x.mp4" in str(e.value) and "y.mp4" in str(e.value)
    assert http[0] == []


def test_postiz_json_existe_recusa_sem_http(tmp_path, http):
    pasta = pacote_reel(tmp_path)
    (pasta / "postiz.json").write_text("{}")
    with pytest.raises(SystemExit) as e:
        rascunho.main([str(pasta), "--marca", "civitasly"])
    assert "postiz.json" in str(e.value) and "--de-novo" in str(e.value)
    assert http[0] == []


def test_de_novo_roda_com_postiz_json(tmp_path, http):
    pasta = pacote_reel(tmp_path)
    (pasta / "postiz.json").write_text("{}")
    rascunho.main([str(pasta), "--marca", "civitasly", "--de-novo"])
    assert any(c[1] == "/posts" for c in http[0])
    assert json.loads((pasta / "postiz.json").read_text())["rascunhos"]["instagram"] == "p1"


def test_sucesso_grava_postiz_json_sem_chave(tmp_path, http):
    pasta = pacote_reel(tmp_path)
    rascunho.main([str(pasta), "--marca", "civitasly", "--quando", "2026-12-20T18:00:00-03:00"])
    texto = (pasta / "postiz.json").read_text()
    dados = json.loads(texto)
    assert dados["rascunhos"] == {"instagram": "p1", "tiktok": "p2"}
    assert dados["data"] and dados["teste"] is True and dados["sem_ia"] is False
    assert dados["quando"] == "2026-12-20T18:00:00-03:00"
    assert CHAVE not in texto


def test_falha_nao_grava_postiz_json(tmp_path, http):
    http[1]["erro_upload"] = 401
    pasta = pacote_reel(tmp_path)
    with pytest.raises(SystemExit):
        rascunho.main([str(pasta), "--marca", "civitasly"])
    assert not (pasta / "postiz.json").exists()


def test_urlopen_tem_timeout(tmp_path, monkeypatch):
    vistos = []

    def urlopen(req, timeout=None):
        vistos.append((req.full_url.rsplit("/", 1)[-1], timeout))
        return Resp({"id": "m", "path": "p"})

    monkeypatch.setattr(rascunho.urllib.request, "urlopen", urlopen)
    f = tmp_path / "a.mp4"
    f.write_bytes(b"v")
    rascunho.sobe(f, CHAVE)
    rascunho.chama("/integrations", CHAVE)
    assert vistos == [("upload", 60), ("integrations", 30)]


def test_agendar_sem_quando_sai_com_erro(tmp_path, http):
    with pytest.raises(SystemExit) as e:
        rascunho.main([str(pacote_reel(tmp_path)), "--marca", "civitasly", "--agendar"])
    assert e.value.code == 2
    assert not [c for c in http[0] if c[1] == "/posts"]
