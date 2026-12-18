"""Roteiro -> voz.mp3 (-16 LUFS), palavras.json, relatorio.json. Ate 3 versoes; para na primeira que passa nos portoes."""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from gera import le_fala, le_perfil, gera
from portoes import avalia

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
    for n in range(1, VERSOES + 1):
        try:
            v = gera(texto, perfil, n, cache)
            take = saida / "versoes" / f"v{n}.mp3"
            take.parent.mkdir(exist_ok=True)
            shutil.copyfile(v["mp3"], take)
            r = avalia(v, texto, perfil, limites)
        except Exception as e:  # relatorio sempre sai; chave nunca aparece na mensagem
            erro = f"versao {n}: {type(e).__name__}: {e}"
            versoes.append({"versao": n, "erro": erro})
            break
        versoes.append({"versao": n, "semente": v["semente"], "de_cache": v["de_cache"],
                        "caracteres": v["caracteres"], "mp3": str(take), **r})
        if r["passou"]:
            escolhida = n
            break
    if escolhida:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(v["mp3"]), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                        "-ar", "44100", "-b:a", "128k", str(saida / "voz.mp3")], check=True)
        (saida / "palavras.json").write_text(json.dumps(v["palavras"], ensure_ascii=False))
    gasto = sum(x.get("caracteres", 0) for x in versoes if not x.get("de_cache", True))
    (saida / "relatorio.json").write_text(json.dumps(
        {"versoes": versoes, "escolhida": escolhida, "erro": erro, "caracteres_gastos": gasto},
        ensure_ascii=False, indent=2, default=str))
    estado = f"versao {escolhida} passou" if escolhida else (erro or "nenhuma versao passou")
    print(f"{estado}; {len(versoes)} tentada(s), {gasto} caracteres gastos; saida em {saida}")
    return 0 if escolhida else (1 if erro else 2)


if __name__ == "__main__":
    sys.exit(main())
