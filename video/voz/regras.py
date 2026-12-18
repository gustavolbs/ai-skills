"""Regras padrao do texto enviado ao ElevenLabs. O perfil (`pronuncia`) vence em conflito. Dados em perfis/padrao.json."""
import json, re, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "transcricao"))
from transcricao import _extenso

PADRAO = json.loads((AQUI / "perfis" / "padrao.json").read_text(encoding="utf-8"))


def _fem(n):
    return re.sub(r"\bdois$", "duas", re.sub(r"\bum$", "uma", _extenso(n)))


def _dinheiro(m):
    reais, cent = int(m.group(1).replace(".", "")), int(m.group(2) or 0)
    p = [] if reais == 0 and cent else ["um real" if reais == 1 else f"{_extenso(reais)} reais"]
    if cent:
        p.append("um centavo" if cent == 1 else f"{_extenso(cent)} centavos")
    return " e ".join(p)


def _data(m):
    d, mes = int(m.group(1)), int(m.group(2))
    if not 1 <= d <= 31 or not 1 <= mes <= 12:
        return m.group(0)
    return f"{'primeiro' if d == 1 else _extenso(d)} de {PADRAO['meses'][mes - 1]}"


def _numericas():
    tld = "|".join(re.escape(t) for t in sorted(PADRAO["dominios"], key=len, reverse=True))
    return [
        (re.compile(r"(?<=\w)((?:\.(?:%s))+)(?!\w)" % tld),
         lambda m: "".join(" ponto " + t for t in m.group(1).split(".")[1:])),
        (re.compile(r"R\$\s*(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{2}))?"), _dinheiro),
        (re.compile(r"(\d+)%"), lambda m: f"{_extenso(int(m.group(1)))} por cento"),
        (re.compile(r"\b(\d{1,2})h(\d{2})\b"), lambda m: f"{_extenso(int(m.group(1)))} e {_extenso(int(m.group(2)))}"),
        (re.compile(r"\b(\d{1,2})h\b"),
         lambda m: f"{_fem(int(m.group(1)))} hora{'' if int(m.group(1)) == 1 else 's'}"),
        (re.compile(r"\b(\d{1,2})/(\d{1,2})\b"), _data),
    ]


def fala(texto, pronuncia, perfil=True):
    """Texto como sera falado. perfil=False aplica so o padrao (o perfil continua vencendo: suas chaves ficam intactas)."""
    chaves = [k.lower() for k in pronuncia]
    def sem_conflito(fn):
        return lambda m: m.group(0) if any(k in m.group(0).lower() for k in chaves) else fn(m)
    t = re.sub(PADRAO["remover"], "", texto)
    for rx, fn in _numericas():
        t = rx.sub(sem_conflito(fn), t)
    mapa = {k.lower(): v for k, v in PADRAO["mapa"].items()}
    mapa.update({k.lower(): (v if perfil else k) for k, v in pronuncia.items()})
    rx = re.compile("|".join(rf"(?<!\w){re.escape(k)}(?!\w)" for k in sorted(mapa, key=len, reverse=True)), re.I)
    t = rx.sub(lambda m: mapa[m.group(0).lower()], t)
    return re.sub(r"[ \t]{2,}", " ", re.sub(r"[ \t]+(?=\n|[.,;:!?]|$)", "", t)).strip()
