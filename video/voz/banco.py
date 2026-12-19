"""Banco SQLite do banco de voz: indexa takes em unidades, busca por texto e CLI."""
import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from corte import entonacao, normaliza, pausas, rotulo, unidades, vence  # noqa: E402

CARGA = Path(__file__).resolve().parent / "banco-carga.json"


def cache_padrao():
    return Path(os.environ.get("VOZ_CACHE_DIR") or Path.home() / "WORK" / "_ferramentas" / "voz-cache")

ESQUEMA = """
create table if not exists take(id integer primary key, hash text unique, mp3 text, projeto text, marca text,
  modelo text, voz text, passou integer, aprovado integer default 0, criado text default current_timestamp);
create table if not exists unidade(id integer primary key, take_id integer references take(id), ordem integer,
  texto text, norm text, palavras_json text, ini real, fim real, pausa_antes real, pausa_depois real,
  pontuacao text, posicao text, frase_id integer, contorno text, wps real, energia_db real, f0_ini real,
  f0_fim real, rotulo text, vence integer default 0, embedding blob);
create table if not exists frase(id integer primary key, take_id integer references take(id), texto text,
  norm text, unidade_ini integer, unidade_fim integer, embedding blob);
create table if not exists emenda(id integer primary key, narracao text, tempo_s real, unidade_a integer,
  unidade_b integer, salto_db real, salto_st real, pausa_s real, modelo_a text, modelo_b text, ruim integer default 0);
create index if not exists unidade_take on unidade(take_id);
create virtual table if not exists unidade_fts using fts5(norm, content='unidade', content_rowid='id');
create virtual table if not exists frase_fts using fts5(norm, content='frase', content_rowid='id');
"""


def banco_padrao():
    return Path(os.environ.get("VOZ_BANCO") or Path.home() / "WORK" / "_ferramentas" / "voz-banco.sqlite")


def abre(caminho=None):
    p = Path(caminho or banco_padrao())
    p.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(p, timeout=30)
    con.executescript(ESQUEMA)
    return con


def _hash(mp3):
    return hashlib.sha256(Path(mp3).read_bytes()).hexdigest()[:16]


def indexa(con, mp3, palavras, *, projeto, marca, modelo, voz, passou, alias=None):
    import librosa
    mp3 = Path(mp3)
    h = _hash(mp3)
    achou = con.execute("select id from take where hash=?", (h,)).fetchone()
    if achou:
        with con:  # passou só sobe: take reprovado que depois passa vira elegível
            con.execute("update take set passou=max(passou, ?) where id=?", (int(passou), achou[0]))
        return achou[0]
    a, sr = librosa.load(str(mp3), sr=None, mono=True)
    us = unidades(palavras, pausas(a, sr), len(a) / sr)
    # pyin é lento: roda antes da transação de escrita para não segurar o lock do banco
    ents = [entonacao(a, sr, u["ini"], u["fim"], len(u["palavras"])) for u in us]
    with con:
        tid = con.execute("insert into take(hash, mp3, projeto, marca, modelo, voz, passou) values(?,?,?,?,?,?,?)",
                          (h, str(mp3), projeto, marca, modelo, voz, int(passou))).lastrowid
        # frases: da unidade que abre até a que termina em . ? ! (ou a última do take)
        grupos, atual = [], []
        for i, u in enumerate(us):
            atual.append(i)
            if u["pontuacao"] in (".", "?", "!") or i == len(us) - 1:
                grupos.append(atual)
                atual = []
        ids = {}
        for ordem, u in enumerate(us):
            ent = ents[ordem]
            norm = " ".join(normaliza(u["texto"], alias))
            cur = con.execute(
                "insert into unidade(take_id, ordem, texto, norm, palavras_json, ini, fim, pausa_antes, pausa_depois,"
                " pontuacao, contorno, wps, energia_db, f0_ini, f0_fim, rotulo, vence) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (tid, ordem, u["texto"], norm, json.dumps(u["palavras"], ensure_ascii=False), u["ini"], u["fim"],
                 u["pausa_antes"], u["pausa_depois"], u["pontuacao"], ent["contorno"], ent["wps"], ent["energia_db"],
                 ent["f0_ini"], ent["f0_fim"],
                 rotulo(u["pontuacao"], ent["contorno"], ordem == len(us) - 1, u["texto"]), int(vence(u["texto"]))))
            ids[ordem] = cur.lastrowid
            con.execute("insert into unidade_fts(rowid, norm) values(?,?)", (cur.lastrowid, norm))
        for g in grupos:
            texto = " ".join(us[i]["texto"] for i in g)
            norm = " ".join(normaliza(texto, alias))
            fid = con.execute("insert into frase(take_id, texto, norm, unidade_ini, unidade_fim) values(?,?,?,?,?)",
                              (tid, texto, norm, ids[g[0]], ids[g[-1]])).lastrowid
            con.execute("insert into frase_fts(rowid, norm) values(?,?)", (fid, norm))
            for k, i in enumerate(g):
                pos = "fecha" if k == len(g) - 1 else "abre" if k == 0 else "meio"
                con.execute("update unidade set posicao=?, frase_id=? where id=?", (pos, fid, ids[i]))
    return tid


def carrega(con, cache_dir=None, mapa=None):
    cache_dir = Path(cache_dir) if cache_dir else cache_padrao()
    mapa = mapa if mapa is not None else json.loads(CARGA.read_text())
    r = {"indexados": 0, "pulados": 0}
    for mp3 in sorted(cache_dir.glob("*.mp3")):
        meta = mapa["takes"].get(mp3.stem)
        pj = mp3.with_suffix(".palavras.json")
        if not meta or not pj.exists():
            r["pulados"] += 1
            continue
        indexa(con, mp3, json.loads(pj.read_text()), alias=mapa.get("alias"), **meta)
        r["indexados"] += 1
    return r


def busca(con, texto, marca=None, limite=10):
    toks = normaliza(texto)
    if not toks:
        return []
    q = " ".join(f'"{t}"' for t in toks)
    filtro = " and t.marca=?" if marca else ""
    extra = [marca] if marca else []
    cols = ("id", "take", "texto", "ini", "fim", "posicao", "rotulo", "vence", "contorno", "marca", "passou", "aprovado", "score")
    un = ("select u.id, t.mp3, u.texto, u.ini, u.fim, u.posicao, u.rotulo, u.vence, u.contorno, t.marca, t.passou, t.aprovado, "
          "bm25(unidade_fts) from unidade_fts f join unidade u on u.id=f.rowid join take t on t.id=u.take_id "
          "where unidade_fts match ?" + filtro + " order by 13, u.id limit ?")
    fr = ("select f.id, t.mp3, f.texto, a.ini, b.fim, null, b.rotulo, "
          "(select max(vence) from unidade where id between f.unidade_ini and f.unidade_fim and take_id=f.take_id), "
          "b.contorno, t.marca, t.passou, t.aprovado, bm25(frase_fts) "
          "from frase_fts x join frase f on f.id=x.rowid join take t on t.id=f.take_id "
          "join unidade a on a.id=f.unidade_ini join unidade b on b.id=f.unidade_fim "
          "where frase_fts match ?" + filtro + " order by 13, f.id limit ?")
    out = []
    for tipo, sql in (("unidade", un), ("frase", fr)):
        for row in con.execute(sql, [q, *extra, limite]):
            d = dict(zip(cols, row))
            d["tipo"] = tipo
            d["take"] = Path(d["take"]).stem
            d["vence"] = int(d["vence"] or 0)
            out.append(d)
    for d in out:
        d.pop("score")
    return out[:limite]


def aprova(con, hashes):
    quer = set(hashes)
    with con:
        for tid, h, mp3 in con.execute("select id, hash, mp3 from take").fetchall():
            if h in quer or Path(mp3).stem in quer:
                con.execute("update take set aprovado=1 where id=?", (tid,))


def marca_vence(con, unidade_id):
    with con:
        con.execute("update unidade set vence=1 where id=?", (unidade_id,))


def emenda_ruim(con, emenda_id):
    with con:
        con.execute("update emenda set ruim=1 where id=?", (emenda_id,))


def _monta(roteiro, nome):
    """Só leitura: diz quanto do roteiro o banco cobre e quanto custa o resto. Nunca chama a API."""
    import monta
    from gera import le_fala, le_perfil
    p = banco_padrao()
    con = sqlite3.connect(p.resolve().as_uri() + "?mode=ro", uri=True) if p.exists() else abre(":memory:")
    plano = monta.planeja(con, le_fala(roteiro), le_perfil(nome), nome)
    print(monta.relatorio_texto(plano))
    for f in plano["frases"]:
        ped = f["pedacos"][0]
        if ped["tipo"] == "banco":
            q = ",".join("?" * len(ped["unidades"]))
            takes = [Path(m).stem for m, in con.execute(f"select t.mp3 from unidade u join take t on t.id=u.take_id where u.id in ({q})"
                                             " group by t.id order by min(u.id)", ped["unidades"])]
            print(f"banco  {f['texto']}  ({' + '.join(takes)})")
        else:
            print(f"gerar  {f['texto']}  ({len(f['falado'])} caracteres)")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="voz-banco")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("carrega")
    b = sub.add_parser("busca")
    b.add_argument("texto")
    b.add_argument("--marca")
    b.add_argument("--limite", type=int, default=10)
    m = sub.add_parser("monta")
    m.add_argument("roteiro")
    m.add_argument("--perfil", required=True)
    pa = sub.add_parser("parecido")
    pa.add_argument("ideia")
    pa.add_argument("--marca")
    pa.add_argument("-k", type=int, default=5)
    sub.add_parser("embute").add_argument("--baixar", action="store_true")
    sub.add_parser("aprova").add_argument("pasta")
    sub.add_parser("vence").add_argument("unidade", type=int)
    er = sub.add_parser("emenda-ruim")
    er.add_argument("pasta")
    er.add_argument("segundo", type=float)
    a = ap.parse_args(argv)
    if a.cmd == "monta":
        return _monta(a.roteiro, a.perfil)
    con = abre()
    if a.cmd == "carrega":
        r = carrega(con)
        print(f"indexados {r['indexados']}, pulados {r['pulados']}")
    elif a.cmd == "busca":
        for r in busca(con, a.texto, a.marca, a.limite):
            print(f"{r['tipo']} {r['id']} [{r['rotulo']}] {r['texto']} ({r['take']} {r['ini']:.2f}-{r['fim']:.2f})"
                  f"{' VENCE' if r['vence'] else ''}")
    elif a.cmd in ("embute", "parecido"):
        import sentido
        try:
            if a.cmd == "embute":
                n = sentido.embute(con, sentido.embutidor(baixar=a.baixar))
                print(f"embutidos {n}")
            else:
                for r in sentido.parecido(con, a.ideia, a.marca, a.k):
                    print(f"{r['score']:.3f} {r['tipo']} {r['id']} [{r['rotulo']}] {r['texto']} "
                          f"({r['take']} {r['ini']:.2f}-{r['fim']:.2f}){' VENCE' if r['vence'] else ''}")
        except RuntimeError as e:
            print(f"voz-banco {a.cmd}: {e}", file=sys.stderr)
            return 1
    elif a.cmd in ("aprova", "emenda-ruim"):
        try:
            rel = json.loads((Path(a.pasta) / "relatorio.json").read_text())
        except (OSError, ValueError) as e:
            print(f"voz-banco {a.cmd}: relatorio.json ilegivel em {a.pasta}: {e}", file=sys.stderr)
            return 2
        if a.cmd == "aprova":
            aprova(con, rel.get("takes") or [])
            print(f"aprovados {len(rel.get('takes') or [])} take(s)")
            return 0
        em = [e for e in rel.get("emendas") or [] if e.get("id") is not None]
        perto = min(em, key=lambda e: abs(e["tempo_s"] - a.segundo), default=None)
        if perto is None or abs(perto["tempo_s"] - a.segundo) >= 1.0:  # shortcut: 1 s fixo, sem opção
            print(f"voz-banco emenda-ruim: nenhuma emenda a menos de 1 s de {a.segundo:g} s", file=sys.stderr)
            return 2
        emenda_ruim(con, perto["id"])
        lados = con.execute("select unidade_a, unidade_b from emenda where id=?", (perto["id"],)).fetchone()
        if lados is None or None in lados:
            print(f"emenda {perto['id']} ({perto['tempo_s']:.2f} s) marcada como ruim: "
                  "a unidade do banco não será mais usada, e a frase será gerada inteira")
        else:
            print(f"emenda {perto['id']} ({perto['tempo_s']:.2f} s) marcada como ruim")
    elif a.cmd == "vence":
        marca_vence(con, a.unidade)
    return 0


if __name__ == "__main__":
    sys.exit(main())
