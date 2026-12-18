import json, urllib.error
from pathlib import Path
import pytest
import gera

RAIZ = Path(__file__).resolve().parents[2]
EX = RAIZ / "conteudo/gestao-de-conteudo/exemplos"


def falso_ok(chamadas):
    def f(voz, corpo):
        chamadas.append(corpo)
        return {"audio_base64": "AAAA", "alignment": {"characters": list("oi a"),
                "character_start_times_seconds": [0, .1, .2, .3], "character_end_times_seconds": [.1, .2, .3, .4]}}
    return f


def test_le_fala_civitasly():
    t = gera.le_fala(EX / "civitasly-cliente-sumiu.md")
    assert t.startswith("O cliente adorou o apartamento")
    assert ">" not in t and "\n\n" in t


def test_le_fala_sem_citacao(tmp_path):
    p = tmp_path / "r.md"
    p.write_text("# Titulo\nsem fala\n")
    with pytest.raises(ValueError):
        gera.le_fala(p)


def test_perfil_aprovado():
    p = gera.le_perfil("civitasly")
    assert (p["voz"], p["modelo"], p["idioma"]) == ("CstacWqMhJQlnfLPxRG4", "eleven_v4", "pt")
    assert p["ajustes"] == {"stability": 0.5, "similarity_boost": 0.75, "style": 0, "use_speaker_boost": True}
    assert "speed" not in p["ajustes"]


def test_cache(tmp_path, monkeypatch):
    ch = []
    monkeypatch.setattr(gera, "_chama", falso_ok(ch))
    perfil = gera.le_perfil("civitasly")
    a = gera.gera("O Civitasly ajuda.", perfil, 1, tmp_path)
    b = gera.gera("O Civitasly ajuda.", perfil, 1, tmp_path)
    assert len(ch) == 1 and not a["de_cache"] and b["de_cache"]
    assert b["mp3"].exists() and b["palavras"][0][0] == "oi"
    assert ch[0]["text"] == "O Ciivitas-lí ajuda." and ch[0]["seed"] == 1 and ch[0]["language_code"] == "pt"
    gera.gera("O Civitasly ajuda.", perfil, 2, tmp_path)
    assert len(ch) == 2


def test_erro_api_nao_grava(tmp_path, monkeypatch):
    def f429(voz, corpo):
        raise urllib.error.HTTPError("u", 429, "Too Many", {}, None)
    monkeypatch.setattr(gera, "_chama", f429)
    with pytest.raises(urllib.error.HTTPError):
        gera.gera("texto", gera.le_perfil("civitasly"), 1, tmp_path)
    assert list(tmp_path.iterdir()) == []
