import numpy as np
from corte import entonacao, normaliza, pausas, rotulo, unidades, vence

SR = 16000


def tom(dur, amp=0.5, f=200):
    t = np.arange(int(SR * dur)) / SR
    return (amp * np.sin(2 * np.pi * f * t)).astype(np.float32)


def zeros(dur):
    return np.zeros(int(SR * dur), dtype=np.float32)


def chirp(f0, f1, dur, amp=0.5):
    t = np.arange(int(SR * dur)) / SR
    fase = 2 * np.pi * (f0 * t + (f1 - f0) * t ** 2 / (2 * dur))
    return (amp * np.sin(fase)).astype(np.float32)


def test_pausas_acha_silencio_de_100ms():
    a = np.concatenate([tom(0.5), zeros(0.10), tom(0.5)])
    (ini, fim), = pausas(a, 16000)
    assert abs(ini - 0.5) < 0.015 and abs(fim - 0.6) < 0.015


def test_pausa_curta_nao_conta():
    a = np.concatenate([tom(0.5), zeros(0.05), tom(0.5)])
    assert pausas(a, 16000) == []


def test_pausas_reamostra_quando_sr_difere():
    a = np.repeat(np.concatenate([tom(0.5), zeros(0.10), tom(0.5)]), 2)  # 32 kHz
    (ini, fim), = pausas(a, 32000)
    assert abs(ini - 0.5) < 0.02 and abs(fim - 0.6) < 0.02


def test_unidades_cortam_no_meio_da_pausa():
    pal = [("Agora,", 0.0, 0.45), ("no", 0.62, 0.7), ("app.", 0.72, 1.1)]
    us = unidades(pal, [(0.5, 0.6)], 1.1)
    assert [u["texto"] for u in us] == ["Agora,", "no app."]
    assert abs(us[0]["fim"] - 0.55) < 1e-6 and us[1]["ini"] == us[0]["fim"]
    assert us[0]["pontuacao"] == "," and us[1]["pontuacao"] == "."
    assert abs(us[0]["pausa_depois"] - 0.1) < 1e-6 and us[1]["pausa_antes"] == us[0]["pausa_depois"]
    assert us[1]["palavras"] == pal[1:]


def test_unidades_bordas_no_meio_do_silencio_inicial_e_final():
    pal = [("Oi.", 0.2, 0.5)]
    us = unidades(pal, [(0.0, 0.2), (0.5, 0.9)], 0.9)
    assert abs(us[0]["ini"] - 0.1) < 1e-6 and abs(us[0]["fim"] - 0.7) < 1e-6


def test_take_sem_pausa_vira_uma_unidade():
    us = unidades([("Baixe", 0.0, 0.3), ("já.", 0.35, 0.7)], [], 0.7)
    assert len(us) == 1 and us[0]["ini"] == 0.0 and us[0]["fim"] == 0.7


def test_silencio_dentro_de_palavra_nao_corta():
    # pausa que cai no meio de uma palavra (oclusiva) não separa unidade
    us = unidades([("conferir", 0.0, 0.8)], [(0.3, 0.4)], 0.8)
    assert len(us) == 1


def test_entonacao_tom_que_sobe_e_que_desce():
    assert entonacao(chirp(150, 250, 1.0), 16000, 0, 1.0, 3)["contorno"] == "sobe"
    assert entonacao(chirp(250, 150, 1.0), 16000, 0, 1.0, 3)["contorno"] == "desce"
    assert entonacao(zeros(1.0), 16000, 0, 1.0, 3)["contorno"] == "sem medida"


def test_entonacao_ignora_silencio_no_fim_da_unidade():
    for f0, f1, esperado in ((250, 150, "desce"), (150, 250, "sobe")):
        a = np.concatenate([chirp(f0, f1, 1.0), zeros(0.2)])
        assert entonacao(a, 16000, 0, 1.2, 3)["contorno"] == esperado
    r = entonacao(np.concatenate([zeros(0.2), tom(1.0), zeros(0.2)]), 16000, 0, 1.4, 3)
    assert abs(r["wps"] - 3.0) < 0.1 and -12 < r["energia_db"] < -8


def test_entonacao_mesmo_resultado_a_44k():
    t = np.arange(44100) / 44100
    a = (0.5 * np.sin(2 * np.pi * (250 * t - 50 * t ** 2))).astype(np.float32)
    assert entonacao(np.concatenate([a, np.zeros(8820, np.float32)]), 44100, 0, 1.2, 3)["contorno"] == "desce"


def test_corte_no_meio_da_pausa_mesmo_com_palavra_estourando():
    # a palavra termina em 3.76 mas o silêncio real vai de 3.59 a 4.09: corte em 3.84
    pal = [("pronto.", 3.0, 3.76), ("Baixe", 4.0, 4.5)]
    us = unidades(pal, [(3.59, 4.09)], 4.5)
    assert abs(us[0]["fim"] - 3.84) < 1e-6
    # meio fora do vão: preso à borda do vão
    us = unidades([("a", 0.0, 0.5), ("b", 0.52, 1.0)], [(0.1, 0.6)], 1.0)
    assert abs(us[0]["fim"] - 0.5) < 1e-6


def test_entonacao_mede_velocidade_e_energia():
    r = entonacao(tom(1.0), 16000, 0, 1.0, 3)
    assert r["wps"] == 3.0 and -12 < r["energia_db"] < -8
    assert entonacao(zeros(1.0), 16000, 0, 1.0, 3)["f0_fim"] is None


def test_rotulos():
    assert rotulo(".", "desce", False, "é só conferir.") == "fecha-afirmação"
    assert rotulo("?", "sobe", False, "há quanto tempo?") == "pergunta"
    assert rotulo(",", "fica", False, "agora,") == "suspensão"
    assert rotulo(".", "desce", True, "baixe o civitasly.") == "chamada"
    assert rotulo("", "desce", False, "e o assistente prepara") == "suspensão"
    assert rotulo(".", "sobe", True, "baixe.") == "suspensão"
    assert rotulo("!", "desce", False, "vamos!") == "fecha-afirmação"


def test_normaliza_e_alias():
    assert normaliza("Baixe o Ciivitas-lí.", {"ciivitasli": "civitasly"}) == ["baixe", "o", "civitasly"]


def test_vence():
    assert vence("noventa e sete reais até trinta e um de dezembro")
    assert vence("dez por cento") and vence("cinquenta por mês")
    assert vence("a partir de março")
    assert not vence("é só conferir e confirmar")
