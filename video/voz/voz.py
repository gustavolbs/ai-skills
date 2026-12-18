"""Roteiro -> voz.mp3 (-16 LUFS), palavras.json, relatorio.json. Ate 3 versoes; para na primeira que passa nos portoes."""
import argparse, json, subprocess, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from gera import le_fala, le_perfil, gera
from portoes import avalia

VERSOES = 3


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("roteiro"); a.add_argument("saida"); a.add_argument("--perfil", required=True)
    a = a.parse_args(argv)
    texto, perfil = le_fala(a.roteiro), le_perfil(a.perfil)
    limites = json.loads((AQUI / "limites.json").read_text())
    saida = Path(a.saida); saida.mkdir(parents=True, exist_ok=True)
    cache = AQUI / "cache"
    versoes, escolhida = [], None
    for n in range(1, VERSOES + 1):
        v = gera(texto, perfil, n, cache)
        r = avalia(v, texto, perfil, limites)
        versoes.append({"versao": n, "semente": v["semente"], "de_cache": v["de_cache"],
                        "caracteres": v["caracteres"], **r})
        if r["passou"]:
            escolhida = n
            break
    if escolhida:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(v["mp3"]), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                        "-ar", "44100", "-b:a", "128k", str(saida / "voz.mp3")], check=True)
        (saida / "palavras.json").write_text(json.dumps(v["palavras"], ensure_ascii=False))
    gasto = sum(x["caracteres"] for x in versoes if not x["de_cache"])
    (saida / "relatorio.json").write_text(json.dumps(
        {"versoes": versoes, "escolhida": escolhida, "caracteres_gastos": gasto}, ensure_ascii=False, indent=2, default=str))
    estado = f"versao {escolhida} passou" if escolhida else "nenhuma versao passou"
    print(f"{estado}; {len(versoes)} tentada(s), {gasto} caracteres gastos; saida em {saida}")
    return 0 if escolhida else 2


if __name__ == "__main__":
    sys.exit(main())
