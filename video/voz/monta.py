"""Monta narração com pedaços do banco de voz: planeja a cobertura, junta em pausas e mede cada emenda."""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regras  # noqa: E402
from banco import CARGA, _hash  # noqa: E402
from corte import LIMIAR_DB, entonacao, normaliza, pausas  # noqa: E402

CREDITO_POR_CHAR = {"eleven_flash_v2_5": 0.5, "eleven_turbo_v2_5": 0.5, "eleven_v3": 1, "eleven_v4": 1}
SR = 44100
FADE_S = 0.012
LOUDNORM = "loudnorm=I=-16:TP=-1.5:LRA=11"
_ACEITA_NO_FIM = {".": ("fecha-afirmação", "chamada"), "!": ("fecha-afirmação", "chamada"), "?": ("pergunta",)}
_FECHA = re.compile(r"[.?!][\"')»”]*$")


def _frases(texto):
    """Frases do roteiro: corta depois de . ? ! seguido de espaço, e em quebra de linha."""
    partes = re.split(r"(?<=[.?!])\s+|(?<=[.?!][\"')»”])\s+|\n+", texto)
    return [p.strip() for p in partes if p.strip()]


def _final(frase):
    m = _FECHA.search(frase)
    return m.group(0)[0] if m and m.group(0)[0] in "?!" else "."


def _elegiveis(con, marca):
    """Unidades que a montagem pode usar, indexadas pelo norm."""
    sql = ("select u.id, u.take_id, u.ordem, u.norm, u.rotulo, u.texto, t.aprovado,"
           " exists(select 1 from frase f where f.unidade_ini=u.id) from unidade u join take t on t.id=u.take_id"
           " where t.marca=? and t.passou=1 and not coalesce(u.vence, 0)")
    por_norm = {}
    for uid, tid, ordem, norm, rot, texto, aprov, abre in con.execute(sql, (marca,)):
        # unidade que atravessa duas frases ("confirmar. Baixe o ...") não serve em lugar nenhum
        if any(_FECHA.search(w) for w in texto.split()[:-1]):
            continue
        por_norm.setdefault(norm, []).append(
            {"id": uid, "take": tid, "ordem": ordem, "rotulo": rot, "aprovado": aprov or 0, "abre": bool(abre),
             "fecha": bool(_FECHA.search(texto))})
    return por_norm


def _caminho(toks, final, por_norm, ruins, prev=None):
    """Menor custo para cobrir toks inteira com unidades; None se não houver caminho."""
    n, melhor = len(toks), {}  # (fim, id da última unidade) -> (custo, n unidades, ids, última)
    for i in range(n):
        estados = [(None, (0.0, 0, []))] if i == 0 else [
            (v[3], v[:3]) for (j, _), v in melhor.items() if j == i]
        for j in range(i + 1, n + 1):
            for u in por_norm.get(" ".join(toks[i:j]), ()):
                if j == n and u["rotulo"] not in _ACEITA_NO_FIM[final]:
                    continue
                if j < n and (u["rotulo"] != "suspensão" or u["fecha"]):  # tom que sobe não apaga o ponto
                    continue
                if i == 0 and not u["abre"]:
                    continue
                for ant, (custo, k, ids) in estados:
                    if ant is None:
                        if prev is not None and (prev, u["id"]) in ruins:  # emenda com a frase anterior
                            continue
                    else:
                        if (ant["id"], u["id"]) in ruins:
                            continue
                        custo += 0 if ant["take"] == u["take"] and ant["ordem"] + 1 == u["ordem"] else 1
                    c = (custo - 0.05 * u["aprovado"], k + 1, ids + [u["id"]], u)
                    if (j, u["id"]) not in melhor or c[:3] < melhor[(j, u["id"])][:3]:
                        melhor[(j, u["id"])] = c
    fins = [v[:3] for (j, _), v in melhor.items() if j == n]
    return min(fins)[2] if fins else None


def planeja(con, texto, perfil, marca, alias=None):
    if alias is None:  # o norm do banco foi gravado com o alias da carga
        alias = json.loads(CARGA.read_text()).get("alias")
    taxa = CREDITO_POR_CHAR[perfil["modelo"]]
    por_norm = _elegiveis(con, marca)
    ruins = set(con.execute("select unidade_a, unidade_b from emenda where ruim=1").fetchall())
    # emenda ruim com um lado gerado (NULL): a unidade do banco sai, e a frase é gerada inteira
    sai = {u for a, b in ruins if a is None or b is None for u in (a, b) if u is not None}
    por_norm = {k: [u for u in us if u["id"] not in sai] for k, us in por_norm.items()}
    frases, total, gerar, prev = [], 0, 0, None
    for f in _frases(texto):
        falado = regras.fala(f, perfil["pronuncia"])
        toks = normaliza(falado, alias)
        ids = _caminho(toks, _final(f), por_norm, ruins, prev) if toks else None
        total += len(falado)
        prev = ids[-1] if ids else None  # frase gerada quebra a cadeia: emenda com lado nulo nunca casa
        if ids:
            pedacos = [{"tipo": "banco", "unidades": ids}]
        else:
            pedacos = [{"tipo": "gerar", "texto": f}]
            gerar += len(falado)
        frases.append({"texto": f, "falado": falado, "pedacos": pedacos})
    return {"frases": frases, "modelo": perfil["modelo"], "caracteres_total": total, "caracteres_gerar": gerar,
            "creditos_gerar": gerar * taxa, "creditos_economizados": (total - gerar) * taxa,
            "cobertura": (total - gerar) / total if total else 0.0}


def relatorio_texto(plano):
    fs = plano["frases"]
    n_banco = sum(f["pedacos"][0]["tipo"] == "banco" for f in fs)
    return (f"{n_banco} de {len(fs)} frases do banco ({plano['cobertura']:.0%} do texto); "
            f"gerar {len(fs) - n_banco} frases, {plano['caracteres_gerar']} caracteres = "
            f"{plano['creditos_gerar']:g} créditos; economia {plano['creditos_economizados']:g} créditos")


def _fala_lim(a):
    """(início, fim) da fala em amostras e energia média da fala em dB (quadros de 10 ms acima de -40 dB)."""
    h = SR // 100
    n = len(a) // h
    rms = np.sqrt(np.mean(a[:n * h].reshape(n, h) ** 2, axis=1)) if n else np.zeros(0)
    forte = np.nonzero(20 * np.log10(rms + 1e-10) >= LIMIAR_DB)[0]
    if not len(forte):
        return 0, len(a), -100.0
    return forte[0] * h, (forte[-1] + 1) * h, float(20 * np.log10(np.sqrt(np.mean(rms[forte] ** 2)) + 1e-10))


def _db(a):
    return float(20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-10)) if len(a) else -100.0


def _apara(a, palavras):
    """Corta no meio do silêncio das pontas do take gerado (como corte.unidades faz)."""
    dur = len(a) / SR
    ps = pausas(a, SR)
    ini, fim = 0.0, dur
    if ps and ps[0][0] <= 0.01:
        ini = sum(ps[0]) / 2 if not palavras else min(sum(ps[0]) / 2, palavras[0][1])
    if ps and ps[-1][1] >= dur - 0.02:
        fim = sum(ps[-1]) / 2 if not palavras else max(sum(ps[-1]) / 2, palavras[-1][2])
    return ini, fim


def _alinha(tokens, palavras):
    """Tokens falados do roteiro com o tempo das palavras dos pedaços, casados pela contagem normalizada."""
    donos = [i for i, p in enumerate(palavras) for _ in normaliza(p[0])]
    alvo = [k for k, t in enumerate(tokens) for _ in normaliza(t)]
    if len(donos) != len(alvo) or not palavras:
        return [list(p) for p in palavras]
    faixa = {}
    for k, i in zip(alvo, donos):
        faixa.setdefault(k, [i, i])[1] = i
    out, ultimo = [], palavras[0][1]
    for k, t in enumerate(tokens):
        ini, fim = (palavras[faixa[k][0]][1], palavras[faixa[k][1]][2]) if k in faixa else (ultimo, ultimo)
        ini = max(ini, ultimo)
        out.append([t, ini, max(fim, ini)])
        ultimo = ini
    return out


def junta(con, plano, gerados, saida_mp3, narracao):
    import librosa
    import soundfile as sf
    audios = {}

    def carrega(mp3):
        if mp3 not in audios:
            audios[mp3] = librosa.load(str(mp3), sr=SR, mono=True)[0]
        return audios[mp3]

    segs = []  # trecho contínuo de uma fonte: unidades seguidas do mesmo take, ou uma frase gerada
    for k, f in enumerate(plano["frases"]):
        p = f["pedacos"][0]
        if p["tipo"] == "gerar":
            g = gerados[f["texto"]]
            ini, fim = _apara(carrega(g["mp3"]), g["palavras"])
            segs.append({"mp3": g["mp3"], "ini": ini, "fim": fim, "take": None, "ordem": None, "modelo": plano["modelo"],
                         "ua": None, "ub": None, "palavras": [(k, *w) for w in g["palavras"]]})
            continue
        for uid in p["unidades"]:
            tid, ordem, ini, fim, pj, mp3, modelo = con.execute(
                "select u.take_id, u.ordem, u.ini, u.fim, u.palavras_json, t.mp3, t.modelo"
                " from unidade u join take t on t.id=u.take_id where u.id=?", (uid,)).fetchone()
            ws = [(k, *w) for w in json.loads(pj)]
            s = segs[-1] if segs else None
            if s and s["take"] == tid and s["ordem"] + 1 == ordem:  # continuação natural: sem emenda
                s.update(fim=fim, ordem=ordem, ub=uid)
                s["palavras"] += ws
            else:
                segs.append({"mp3": mp3, "ini": ini, "fim": fim, "take": tid, "ordem": ordem, "modelo": modelo,
                             "ua": uid, "ub": uid, "palavras": ws})
    if not segs:
        raise ValueError("plano sem frases")

    ref = None
    for s in segs:
        a = carrega(s["mp3"])[int(s["ini"] * SR):int(s["fim"] * SR)].copy()
        i0, i1, e = _fala_lim(a)
        ref = e if ref is None else ref
        if e > -100:  # iguala a energia da fala à do primeiro pedaço
            a *= 10 ** ((ref - e) / 20)
        s.update(audio=a, i0=i0, i1=i1)

    partes, palavras_abs, emendas, t = [], {}, [], 0.0
    for n, s in enumerate(segs):
        a = s["audio"]
        if n:
            A = segs[n - 1]
            w, b0 = int(0.2 * SR), s["i0"]
            fa = entonacao(A["audio"], SR, 0, len(A["audio"]) / SR, 1)["f0_fim"]
            fb = entonacao(a, SR, 0, min(len(a), b0 + int(0.3 * SR)) / SR, 1)["f0_ini"]
            emendas.append({
                "tempo_s": t, "unidade_a": A["ub"], "unidade_b": s["ua"],
                "salto_db": _db(A["audio"][max(A["i0"], A["i1"] - w):A["i1"]]) - _db(a[b0:b0 + w]),
                "salto_st": float(12 * np.log2(fb / fa)) if fa and fb else None,
                "pausa_s": float((len(A["audio"]) - A["i1"]) / SR + b0 / SR),
                "modelo_a": A["modelo"], "modelo_b": s["modelo"]})
        dur = len(a) / SR
        for k, w0, w1, w2 in s["palavras"]:
            palavras_abs.setdefault(k, []).append((w0, min(max(t + w1 - s["ini"], t), t + dur),
                                                    min(max(t + w2 - s["ini"], t), t + dur)))
        t += dur
        partes.append(a)
    for a in partes:  # fade nas duas pontas de cada pedaço
        f = min(int(FADE_S * SR), len(a) // 2)
        if f:
            rampa = np.linspace(0.0, 1.0, f, dtype=a.dtype)
            a[:f] *= rampa
            a[-f:] *= rampa[::-1]

    saida_mp3 = Path(saida_mp3)
    wav = saida_mp3.with_name(saida_mp3.name + ".junta.wav")
    sf.write(str(wav), np.concatenate(partes), SR, subtype="FLOAT")
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", LOUDNORM, "-ar", str(SR),
                        "-b:a", "128k", str(saida_mp3)], check=True)
    finally:
        wav.unlink(missing_ok=True)

    palavras = []
    for k, f in enumerate(plano["frases"]):
        palavras += _alinha(f["falado"].split(), palavras_abs.get(k, []))
    with con:
        for e in emendas:
            e["id"] = con.execute(
                "insert into emenda(narracao, tempo_s, unidade_a, unidade_b, salto_db, salto_st, pausa_s, modelo_a,"
                " modelo_b) values(?,?,?,?,?,?,?,?,?)",
                (narracao, e["tempo_s"], e.pop("unidade_a"), e.pop("unidade_b"), e["salto_db"], e["salto_st"],
                 e["pausa_s"], e["modelo_a"], e["modelo_b"])).lastrowid
    hashes = {}
    for s in segs:
        if s["take"] is None:
            h = _hash(s["mp3"])
        else:
            h = con.execute("select hash from take where id=?", (s["take"],)).fetchone()[0]
        hashes.setdefault(h, None)
    return {"mp3": saida_mp3, "palavras": palavras, "emendas": emendas, "takes": list(hashes)}
