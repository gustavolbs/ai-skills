import hashlib
import re

import numpy as np
import pytest

from banco import abre, indexa, main
from sentido import embute, embutidor, parecido
from test_banco import KW, faz_mp3, tom, zeros


def falso(textos, d=64):
    out = np.zeros((len(textos), d), np.float32)
    for i, t in enumerate(textos):
        for w in re.findall(r"\w+", t.lower()):
            out[i, int(hashlib.md5(w.encode()).hexdigest(), 16) % d] += 1
    return out


@pytest.fixture
def banco_com_takes(tmp_path):
    con = abre(tmp_path / "banco.sqlite")
    a = faz_mp3(tmp_path / "a.mp3", np.concatenate([tom(0.5), zeros(0.12), tom(0.7)]))
    indexa(con, a, [["Agora,", 0.0, 0.45], ["é", 0.65, 0.8], ["só", 0.8, 1.0], ["confirmar.", 1.0, 1.25]], **KW)
    b = faz_mp3(tmp_path / "b.mp3", tom(1.0))
    indexa(con, b, [["Baixe", 0.0, 0.3], ["o", 0.3, 0.4], ["aplicativo.", 0.4, 0.95]], **{**KW, "marca": "outra"})
    return con


def test_embute_preenche_so_o_que_falta(banco_com_takes):
    n = embute(banco_com_takes, fn=falso)
    assert n > 0 and embute(banco_com_takes, fn=falso) == 0
    blob = banco_com_takes.execute("select embedding from unidade limit 1").fetchone()[0]
    v = np.frombuffer(blob, np.float32)
    assert v.shape == (64,) and abs(np.linalg.norm(v) - 1) < 1e-5


def test_parecido_ordena_por_cosseno(banco_com_takes):
    embute(banco_com_takes, fn=falso)
    r = parecido(banco_com_takes, "conferir e confirmar", fn=falso)
    assert "confirmar" in r[0]["texto"].lower() and r[0]["score"] >= r[-1]["score"]
    assert {"tipo", "id", "texto", "take", "ini", "fim", "rotulo", "vence", "aprovado"} <= r[0].keys()


def test_parecido_filtra_marca_e_k(banco_com_takes):
    embute(banco_com_takes, fn=falso)
    r = parecido(banco_com_takes, "baixe o aplicativo", marca="outra", k=1, fn=falso)
    assert len(r) == 1 and "aplicativo" in r[0]["texto"]


def test_sem_modelo_erro_claro(monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(tmp_path))
    with pytest.raises(RuntimeError, match="não baixado"):
        embutidor()


def test_cli_parecido_sem_modelo_erro_claro(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("VOZ_BANCO", str(tmp_path / "b.sqlite"))
    monkeypatch.setenv("HOME", str(tmp_path))
    assert main(["parecido", "oi"]) == 1
    assert "não baixado" in capsys.readouterr().err
