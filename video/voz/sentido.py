"""Busca por sentido no banco de voz: embeddings locais (fastembed), cosseno em força bruta."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

MODELO = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
FALTA = "modelo de sentido não baixado: rode voz-banco embute --baixar"


def _cache():
    return str(Path.home() / "WORK" / "_ferramentas" / "fastembed")


def _normaliza(m):
    m = np.asarray(m, np.float32)
    n = np.linalg.norm(m, axis=1, keepdims=True)
    return m / np.where(n == 0, 1, n)


def embutidor(baixar=False):
    """Devolve fn(list[str]) -> array (n, d) normalizado. Só `baixar=True` acessa a rede."""
    try:
        from fastembed import TextEmbedding
    except ImportError as e:
        raise RuntimeError(FALTA + " (falta o pacote: pip install fastembed)") from e
    try:
        modelo = TextEmbedding(MODELO, cache_dir=_cache(), local_files_only=not baixar)
    except Exception as e:
        if baixar:
            raise
        raise RuntimeError(FALTA) from e
    return lambda textos: _normaliza(list(modelo.embed(list(textos))))


def _fn(fn):
    return fn or embutidor()


def embute(con, fn=None):
    """Preenche embedding de frases e unidades que ainda não têm. Devolve quantas preencheu."""
    pend = [(t, i, tx) for t in ("frase", "unidade")
            for i, tx in con.execute(f"select id, texto from {t} where embedding is null")]
    if not pend:
        return 0
    vs = _normaliza(_fn(fn)([p[2] for p in pend]))
    for (t, i, _), v in zip(pend, vs):
        con.execute(f"update {t} set embedding=? where id=?", (v.tobytes(), i))
    con.commit()
    return len(pend)


_COLS = ("id", "take", "texto", "ini", "fim", "posicao", "rotulo", "vence", "contorno", "marca", "passou", "aprovado")
_UN = ("select u.id, t.mp3, u.texto, u.ini, u.fim, u.posicao, u.rotulo, u.vence, u.contorno, t.marca, t.passou, "
       "t.aprovado, u.embedding from unidade u join take t on t.id=u.take_id where u.embedding is not null")
_FR = ("select f.id, t.mp3, f.texto, a.ini, b.fim, null, b.rotulo, "
       "(select max(vence) from unidade where id between f.unidade_ini and f.unidade_fim and take_id=f.take_id), "
       "b.contorno, t.marca, t.passou, t.aprovado, f.embedding from frase f join take t on t.id=f.take_id "
       "join unidade a on a.id=f.unidade_ini join unidade b on b.id=f.unidade_fim where f.embedding is not null")


def parecido(con, ideia, marca=None, k=5, fn=None):
    """Unidades e frases mais próximas da ideia, mesmo formato de `busca`, mais `score` (cosseno)."""
    q = _normaliza(_fn(fn)([ideia]))[0]
    filtro = " and t.marca=?" if marca else ""
    args = [marca] if marca else []
    out = []
    for tipo, sql in (("unidade", _UN), ("frase", _FR)):
        for row in con.execute(sql + filtro, args):
            d = dict(zip(_COLS, row[:-1]))
            d.update(tipo=tipo, take=Path(d["take"]).stem, vence=int(d["vence"] or 0),
                     score=float(np.frombuffer(row[-1], np.float32) @ q))
            out.append(d)
    out.sort(key=lambda d: -d["score"])
    return out[:k]
