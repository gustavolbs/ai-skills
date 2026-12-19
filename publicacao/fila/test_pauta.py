import json
from datetime import date, datetime

import pauta
import registro

CONFIG = json.loads((__import__("pathlib").Path(__file__).with_name("config.json")).read_text())
SEG = date(2026, 12, 21)  # segunda
FUSO = registro.FUSO


def completa(itens):
    return [{**i, "peca": "reel" if i["peca"] == "post" else i["peca"],
             "modelo": "Viagem", "objetivo": "Engajamento", "tema": "tema"} for i in itens]


def test_horarios_semana():
    hs = pauta.horarios(CONFIG, SEG)
    assert len(hs) == 18
    civ = [h for h in hs if h["marca"] == "civitasly"]
    assert len([h for h in civ if h["peca"] == "reel"]) == 14
    assert [(h["data"], h["hora"]) for h in civ if h["peca"] == "carrossel"] == [("2026-12-23", "18:00")]
    urb = [(h["data"], h["hora"]) for h in hs if h["marca"] == "urbanify"]
    assert urb == [("2026-12-21", "18:00"), ("2026-12-23", "18:00"), ("2026-12-25", "18:00")]
    assert hs[0] == {"marca": "civitasly", "peca": "reel", "data": "2026-12-21", "hora": "12:00"}


def test_valida_ok():
    assert pauta.valida(completa(pauta.horarios(CONFIG, SEG)), CONFIG) == []


def test_valida_modelo_fora_do_menu():
    itens = completa(pauta.horarios(CONFIG, SEG))
    itens[0]["modelo"] = "civitasly-reels"
    erros = pauta.valida(itens, CONFIG)
    assert any("modelo" in e for e in erros)


def test_valida_objetivo_e_tema():
    itens = completa(pauta.horarios(CONFIG, SEG))
    itens[1]["objetivo"] = "xyz"
    itens[2]["tema"] = "  "
    erros = pauta.valida(itens, CONFIG)
    assert any("objetivo" in e for e in erros) and any("tema" in e for e in erros)


def test_valida_horario_faltando():
    itens = completa(pauta.horarios(CONFIG, SEG))[:-1]
    assert any("faltando" in e for e in pauta.valida(itens, CONFIG))


def test_valida_horario_sobrando():
    itens = completa(pauta.horarios(CONFIG, SEG))
    itens.append({**itens[0]})
    assert any("sobrando" in e for e in pauta.valida(itens, CONFIG))


def test_proximo_livre_pula_ocupado_e_passado():
    eventos = [
        {"tipo": "horario", "codigo": "C1", "marca": "civitasly", "peca": "reel", "data": "2026-12-21", "hora": "19:00"},
        {"tipo": "agendado", "codigo": "C1"},
        {"tipo": "horario", "codigo": "C2", "marca": "civitasly", "peca": "reel", "data": "2026-12-22", "hora": "12:00"},
    ]  # C2 planejado segura o proprio horario: o proximo livre e o seguinte
    agora = datetime(2026, 12, 21, 12, 30, tzinfo=FUSO)
    assert pauta.proximo_livre(CONFIG, eventos, "civitasly", "reel", agora) == ("2026-12-22", "19:00")
    # 12:00 de hoje ja passou, 19:00 esta ocupado
    assert pauta.proximo_livre(CONFIG, [], "civitasly", "reel", agora) == ("2026-12-21", "19:00")


def test_proximo_livre_usa_data_do_agendado():
    eventos = [
        {"tipo": "horario", "codigo": "C1", "marca": "urbanify", "peca": "post", "data": "2026-12-21", "hora": "18:00"},
        {"tipo": "agendado", "codigo": "C1", "data": "2026-12-23", "hora": "18:00"},
    ]
    agora = datetime(2026, 12, 21, 9, 0, tzinfo=FUSO)
    assert pauta.proximo_livre(CONFIG, eventos, "urbanify", "post", agora) == ("2026-12-21", "18:00")
    agora = datetime(2026, 12, 21, 19, 0, tzinfo=FUSO)
    assert pauta.proximo_livre(CONFIG, eventos, "urbanify", "post", agora) == ("2026-12-25", "18:00")


def _urb(itens):
    return next(i for i in itens if i["marca"] == "urbanify")


def test_valida_urbanify_post_nao_trocado():
    itens = completa(pauta.horarios(CONFIG, SEG))
    _urb(itens)["peca"] = "post"
    assert any("peca" in e for e in pauta.valida(itens, CONFIG))


def test_valida_urbanify_carrossel_ok():
    itens = completa(pauta.horarios(CONFIG, SEG))
    _urb(itens)["peca"] = "carrossel"
    assert pauta.valida(itens, CONFIG) == []


def test_valida_civitasly_reel_vira_carrossel_erra():
    itens = completa(pauta.horarios(CONFIG, SEG))
    itens[0]["peca"] = "carrossel"
    assert pauta.valida(itens, CONFIG)


def test_proximo_livre_urbanify_ignora_peca():
    eventos = [
        {"tipo": "horario", "codigo": "U1", "marca": "urbanify", "peca": "post", "data": "2026-12-21", "hora": "18:00"},
        {"tipo": "agendado", "codigo": "U1"},
    ]
    agora = datetime(2026, 12, 21, 9, 0, tzinfo=FUSO)
    assert pauta.proximo_livre(CONFIG, eventos, "urbanify", "carrossel", agora) == ("2026-12-23", "18:00")
    assert pauta.proximo_livre(CONFIG, eventos, "urbanify", "reel", agora) == ("2026-12-23", "18:00")


def test_valida_formato_invalido():
    assert pauta.valida({"a": 1}, CONFIG)
    assert pauta.valida(["x", 3], CONFIG)


def test_proximo_livre_respeita_item_planejado_e_ignora_falhou_e_o_proprio():
    h = lambda c, hora: {"tipo": "horario", "codigo": c, "marca": "civitasly", "peca": "reel", "data": "2026-12-21", "hora": hora}
    eventos = [h("C1", "12:00"), h("C2", "19:00")]
    agora = datetime(2026, 12, 21, 13, 0, tzinfo=FUSO)
    assert pauta.proximo_livre(CONFIG, eventos, "civitasly", "reel", agora, "C1") == ("2026-12-22", "12:00")
    assert pauta.proximo_livre(CONFIG, eventos + [{"tipo": "falha", "codigo": "C2"}], "civitasly", "reel", agora, "C1") == ("2026-12-21", "19:00")
    assert pauta.proximo_livre(CONFIG, eventos, "civitasly", "reel", agora, "C2") == ("2026-12-21", "19:00")


def test_ocupados_conta_agendado_de_outro():
    eventos = [{"tipo": "horario", "codigo": "C1", "marca": "civitasly", "peca": "reel", "data": "2026-12-21", "hora": "12:00"},
               {"tipo": "agendado", "codigo": "C1", "data": "2026-12-21", "hora": "19:00"}]
    assert ("2026-12-21", "19:00") in pauta.ocupados(eventos, "civitasly", "reel", "C2")
    assert ("2026-12-21", "12:00") not in pauta.ocupados(eventos, "civitasly", "reel", "C2")
