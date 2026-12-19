"""Roteiro -> voz.mp3 (-16 LUFS), palavras.json, relatorio.json. Ate 3 versoes; para na primeira que passa nos portoes."""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from gera import le_fala, le_perfil, gera
from portoes import avalia
from banco import abre, indexa, _hash, CARGA
from monta import planeja, junta, relatorio_texto

VERSOES = 3
SAIDAS = ("voz.mp3", "palavras.json", "relatorio.json")


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("roteiro"); a.add_argument("saida"); a.add_argument("--perfil", required=True)
    a = a.parse_args(argv)
    texto, perfil = le_fala(a.roteiro), le_perfil(a.perfil)
    limites = json.loads((AQUI / "limites.json").read_text())
    saida = Path(a.saida).resolve(); saida.mkdir(parents=True, exist_ok=True)
    for f in SAIDAS:  # nenhuma saida de rodada anterior sobrevive
        (saida / f).unlink(missing_ok=True)
    cache = Path(os.environ.get("VOZ_CACHE_DIR") or Path.home() / "WORK/_ferramentas/voz-cache")
    versoes, escolhida, erro, v = [], None, None, None
    banco_erro, con, plano, usa_banco, v_banco, gerados, emendas, takes = None, None, None, False, False, {}, [], []
    if perfil.get("banco"):
        try:
            con = abre()
            plano = planeja(con, texto, perfil, a.perfil)
            usa_banco = any(f["pedacos"][0]["tipo"] == "banco" for f in plano["frases"])
            plano = plano if usa_banco else None  # sem cobertura: fluxo normal, sem emendas
        except Exception as e:  # banco nunca trava a narracao: gera tudo como antes
            banco_erro, plano = f"{type(e).__name__}: {e}", None
    alias = None
    try:
        alias = json.loads(CARGA.read_text()).get("alias")
    except Exception:
        pass

    def indexa_takes(takes_gerados, passou):
        nonlocal banco_erro
        if banco_erro and con is None:
            return
        try:
            c = con or abre()
            for g in takes_gerados:
                indexa(c, g["mp3"], g["palavras"], projeto="ai-skills", marca=a.perfil, modelo=perfil["modelo"],
                       voz=perfil["voz"], passou=passou, alias=alias)
        except Exception as e:
            banco_erro = banco_erro or f"{type(e).__name__}: {e}"

    for n in range(1, VERSOES + 1):
        try:
            take = saida / "versoes" / f"v{n}.mp3"
            take.parent.mkdir(exist_ok=True)
            v_banco, gerados = False, {}
            if usa_banco:
                gerados = {p["texto"]: gera(p["texto"], perfil, n, cache)
                           for f in plano["frases"] for p in f["pedacos"] if p["tipo"] == "gerar"}
                try:
                    j = junta(con, plano, gerados, take, f"{saida.name}-v{n}")
                    emendas, takes = j["emendas"], j["takes"]
                    gs = list(gerados.values())
                    v = {"mp3": take, "palavras": j["palavras"], "semente": n,
                         "de_cache": all(g["de_cache"] for g in gs),
                         "caracteres": sum(g["caracteres"] for g in gs if not g["de_cache"])}
                    v_banco = True
                except Exception as e:  # montagem falhou: cai para a geracao completa
                    banco_erro = f"{type(e).__name__}: {e}"
                    indexa_takes(list(gerados.values()), False)  # já pagos: entram no banco mesmo sem montagem
                    usa_banco, gerados, emendas, takes = False, {}, [], []
            if not v_banco:
                v = gera(texto, perfil, n, cache)
                shutil.copyfile(v["mp3"], take)
            r = avalia(v, texto, perfil, limites)
        except Exception as e:  # relatorio sempre sai; chave nunca aparece na mensagem
            erro = f"versao {n}: {type(e).__name__}: {e}"
            versoes.append({"versao": n, "erro": erro})
            break
        versoes.append({"versao": n, "semente": v["semente"], "de_cache": v["de_cache"],
                        "caracteres": v["caracteres"], "mp3": str(take), **r})
        indexa_takes(list(gerados.values()) if v_banco else [v], r["passou"])
        if perfil.get("banco") and not v_banco:  # geracao completa: o take gerado tambem entra em `takes`
            takes = [_hash(v["mp3"])]
        if r["passou"]:
            escolhida = n
            break
        if v_banco:  # montagem reprovada nos portoes: proximas versoes geram o texto inteiro
            banco_erro = banco_erro or f"versao {n}: montagem do banco reprovada nos portoes ({r.get('motivo')})"
            usa_banco, emendas, takes = False, [], []
    if not escolhida:
        takes, emendas = [], []
    if escolhida:
        if v_banco:  # junta ja aplicou loudnorm; segunda passada mudaria o volume
            shutil.copyfile(v["mp3"], saida / "voz.mp3")
        else:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(v["mp3"]), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                            "-ar", "44100", "-b:a", "128k", str(saida / "voz.mp3")], check=True)
        (saida / "palavras.json").write_text(json.dumps(v["palavras"], ensure_ascii=False))
    gasto = sum(x.get("caracteres", 0) for x in versoes if not x.get("de_cache", True))
    (saida / "relatorio.json").write_text(json.dumps(
        {"versoes": versoes, "escolhida": escolhida, "erro": erro, "caracteres_gastos": gasto,
         "trechos_do_banco": [f["texto"] for f in plano["frases"] if f["pedacos"][0]["tipo"] == "banco"]
                             if usa_banco else [],
         "creditos_economizados": plano["creditos_economizados"] if usa_banco else 0,
         "takes": takes, "emendas": emendas, "banco_erro": banco_erro,
         "banco_resumo": relatorio_texto(plano) if usa_banco else None},
        ensure_ascii=False, indent=2, default=str))
    estado = f"versao {escolhida} passou" if escolhida else (erro or "nenhuma versao passou")
    print(f"{estado}; {len(versoes)} tentada(s), {gasto} caracteres gastos; saida em {saida}"
          + (f"; banco_erro: {banco_erro}" if banco_erro else ""))
    return 0 if escolhida else (1 if erro else 2)


if __name__ == "__main__":
    sys.exit(main())
