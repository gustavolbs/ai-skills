import io, json, urllib.error, urllib.request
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
    assert (p["voz"], p["modelo"], p["idioma"]) == ("CstacWqMhJQlnfLPxRG4", "eleven_flash_v2_5", "pt")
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


def test_le_fala_tabela_fala():
    t = gera.le_fala(EX / "urbanify-uma-lampada.md")
    assert t.startswith("Esta é a mesma rua, no mesmo horário. De um lado para o outro, trocaram uma lâmpada.\n\n")
    assert t.endswith("Qual é o poste apagado do seu caminho?") and "|" not in t


def test_le_fala_tabela_rosto_conta():
    t = gera.le_fala(EX / "urbanify-pizzaria.md")
    assert t.startswith("Essa pizzaria pagou para tapar os buracos da rua.\n\n") and "|" not in t


def test_le_fala_sem_narracao_levanta():
    with pytest.raises(ValueError):
        gera.le_fala(EX / "urbanify-buraco-na-frase.md")


@pytest.mark.parametrize("linha", ["Oi [risos] tudo bem", 'Oi <break time="1s"/> tudo'])
def test_le_fala_recusa_tags(tmp_path, linha):
    p = tmp_path / "r.md"
    p.write_text(f"> {linha}\n")
    with pytest.raises(ValueError):
        gera.le_fala(p)
    p.write_text(f"| Fala | Cena |\n|---|---|\n| {linha} | x |\n")
    with pytest.raises(ValueError):
        gera.le_fala(p)


def test_cache_mp3_truncado_nao_e_hit(tmp_path, monkeypatch):
    ch = []
    monkeypatch.setattr(gera, "_chama", falso_ok(ch))
    perfil = gera.le_perfil("urbanify")
    a = gera.gera("oi", perfil, 1, tmp_path)
    a["mp3"].write_bytes(b"")
    b = gera.gera("oi", perfil, 1, tmp_path)
    assert len(ch) == 2 and not b["de_cache"] and b["mp3"].stat().st_size > 0


def test_audio_vazio_nao_grava(tmp_path, monkeypatch):
    def vazio(voz, corpo):
        return {"audio_base64": "", "alignment": {"characters": [], "character_start_times_seconds": [],
                "character_end_times_seconds": []}}
    monkeypatch.setattr(gera, "_chama", vazio)
    with pytest.raises(RuntimeError):
        gera.gera("oi", gera.le_perfil("urbanify"), 1, tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_http_erro_mostra_corpo_sem_chave(tmp_path, monkeypatch):
    envf = tmp_path / "env"
    envf.write_text("ELEVENLABS_API_KEY=sk-chave-falsa-123\n")
    monkeypatch.setenv("ELEVENLABS_ENV_FILE", str(envf))
    monkeypatch.delenv("ELEVENLABS_API_KEY", raising=False)
    corpo = '{"detail":{"status":"quota_exceeded"}}' + "x" * 400

    def urlopen(req, timeout=0):
        raise urllib.error.HTTPError(req.full_url, 401, "Unauthorized", {}, io.BytesIO(corpo.encode()))
    monkeypatch.setattr(gera.urllib.request, "urlopen", urlopen)
    with pytest.raises(Exception) as e:
        gera.gera("oi", gera.le_perfil("urbanify"), 1, tmp_path / "c")
    m = str(e.value)
    assert "401" in m and "quota_exceeded" in m and "sk-chave-falsa" not in m
    assert len(m) < 400 and getattr(e.value, "code", None) == 401
    assert not (tmp_path / "c").exists()


def test_pronuncia_sem_caixa_e_pontuacao(tmp_path, monkeypatch):
    ch = []
    monkeypatch.setattr(gera, "_chama", falso_ok(ch))
    perfil = dict(gera.le_perfil("civitasly"), pronuncia={"Civitasly": "Ciivitas-lí", "R$": "reais"})
    gera.gera("Civitasly, civitasly. CIVITASLY custa R$ 97", perfil, 1, tmp_path)
    assert ch[0]["text"] == "Ciivitas-lí, Ciivitas-lí. Ciivitas-lí custa reais 97"
