import registro as r


def horario(codigo, modelo="Viagem", objetivo="venda"):
    return {"tipo": "horario", "codigo": codigo, "modelo": modelo, "objetivo": objetivo}


def agendado(codigo):
    return [{"tipo": "agendado", "codigo": codigo}]


def ajuste(codigo):
    return [{"tipo": "ajuste", "codigo": codigo, "msg": "m"}]


def limpos(ini, n, **kw):
    ev = []
    for i in range(ini, ini + n):
        ev += [horario(f"C{i}", **kw)] + agendado(f"C{i}")
    return ev


def test_par_solto_cinco_limpos():
    assert r.par_solto(limpos(1, 5), "Viagem", "venda")


def test_par_solto_quatro():
    assert not r.par_solto(limpos(1, 4), "Viagem", "venda")


def test_ajuste_prende_de_novo():
    ev = limpos(1, 5) + [horario("C6")] + ajuste("C6") + agendado("C6")
    assert not r.par_solto(ev, "Viagem", "venda")


def test_ajuste_antigo_nao_conta():
    ev = [horario("C1")] + ajuste("C1") + agendado("C1") + limpos(2, 5)
    assert r.par_solto(ev, "Viagem", "venda")


def test_outro_par_nao_conta():
    assert not r.par_solto(limpos(1, 5), "Chapado", "venda")


def test_situacao_segue_eventos():
    ev = [horario("C1"), {"tipo": "roteiro_pronto", "codigo": "C1", "precisa_ok": True, "pacote": "p/x"}]
    assert r.situacao(ev)["C1"]["etapa"] == "aguarda_roteiro"
    ev.append({"tipo": "ok", "codigo": "C1", "etapa": "roteiro", "msg": "a"})
    assert r.situacao(ev)["C1"]["etapa"] == "produzindo"
    ev.append({"tipo": "video_pronto", "codigo": "C1"})
    s = r.situacao(ev)["C1"]
    assert s["etapa"] == "aguarda_video" and s["pacote"] == "p/x"
    ev.append({"tipo": "enviado", "codigo": "C1", "etapa": "video"})
    assert r.situacao(ev)["C1"]["enviado"] == {"video"}
    ev += ajuste("C1")
    s = r.situacao(ev)["C1"]
    assert s["etapa"] == "produzindo" and s["ajustes"] == 1
    ev.append({"tipo": "video_pronto", "codigo": "C1"})
    assert r.situacao(ev)["C1"]["enviado"] == set()
    ev += agendado("C1")
    assert r.situacao(ev)["C1"]["etapa"] == "agendado"


def test_roteiro_sem_ok_vai_produzir_e_falha():
    ev = [horario("C1"), {"tipo": "roteiro_pronto", "codigo": "C1", "precisa_ok": False}]
    assert r.situacao(ev)["C1"]["etapa"] == "produzindo"
    ev.append({"tipo": "falha", "codigo": "C1"})
    assert r.situacao(ev)["C1"]["etapa"] == "falhou"


def test_evento_sem_horario_ignorado():
    assert r.situacao([{"tipo": "ok", "codigo": "C9", "msg": "x"}]) == {}


def test_novo_codigo_por_marca():
    ev = [horario("C1"), horario("C2"), horario("U1")]
    assert r.novo_codigo(ev, "civitasly") == "C3"
    assert r.novo_codigo(ev, "urbanify") == "U2"


def test_anota_le(tmp_path):
    arq = tmp_path / "r.jsonl"
    e = r.anota({"tipo": "aviso", "texto": "ação"}, arq)
    assert e["ts"].endswith("-03:00")
    assert r.le(arq) == [e]
    assert r.le(tmp_path / "nada") == []


def test_ja_lida():
    assert r.ja_lida([{"msg": "a"}], "a") and not r.ja_lida([{"msg": "a"}], "b")


def test_novo_codigo_minuscula_e_marca_invalida():
    import pytest
    assert r.novo_codigo([], "Civitasly") == "C1"
    assert r.novo_codigo([{"tipo": "horario", "codigo": "U3"}], "URBANIFY") == "U4"
    with pytest.raises(ValueError):
        r.novo_codigo([], "outra")


def test_novo_codigo_ignora_aviso():
    ev = [{"tipo": "horario", "codigo": "C1"}, {"tipo": "aviso", "codigo": "C99"}]
    assert r.novo_codigo(ev, "civitasly") == "C2"


def test_ajuste_em_voo_zera_o_contador():
    ev = limpos(1, 4) + [horario("C5"), horario("C6")] + ajuste("C5") + [{"tipo": "falha", "codigo": "C5"}] + agendado("C6")
    assert not r.par_solto(ev, "Viagem", "venda")


def test_cinco_depois_do_ajuste_soltam():
    ev = [horario("C1")] + ajuste("C1") + limpos(2, 6)
    assert r.par_solto(ev, "Viagem", "venda")


def test_par_solto_ignora_noticia():
    ev = []
    for i in range(1, 6):
        ev += [{**horario(f"C{i}"), "noticia": True}] + agendado(f"C{i}")
    assert not r.par_solto(ev, "Viagem", "venda")
    # ajuste em notícia não zera o contador de 5 planejados
    ev = limpos(1, 5) + [{**horario("C9"), "noticia": True}] + ajuste("C9")
    assert r.par_solto(ev, "Viagem", "venda")


def test_situacao_descartado_e_final():
    ev = [{"tipo": "horario", "codigo": "C1"}, {"tipo": "roteiro_pronto", "codigo": "C1", "precisa_ok": True},
          {"tipo": "descartado", "codigo": "C1", "motivo": "m"}, {"tipo": "video_pronto", "codigo": "C1"},
          {"tipo": "agendado", "codigo": "C1"}, {"tipo": "falha", "codigo": "C1"}]
    assert r.situacao(ev)["C1"]["etapa"] == "descartado"


def test_novo_codigo_pula_reservado(tmp_path):
    arq = tmp_path / "r.jsonl"
    r.anota({"tipo": "horario", "codigo": "C1", "marca": "civitasly"}, arq)
    r.anota({"tipo": "reserva", "codigo": "C2", "marca": "civitasly"}, arq)
    ev = r.le(arq)
    assert r.novo_codigo(ev, "civitasly") == "C3" and r.novo_codigo(ev, "urbanify") == "U1"
    assert "C2" not in r.situacao(ev)
