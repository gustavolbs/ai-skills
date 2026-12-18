# Gera a fala do trecho com a Kokoro (local, grátis) e o tempo estimado de cada palavra.
# Uso: <venv-kokoro>/bin/python voz.py <pasta-do-modelo> <saida.wav> <saida-tempos.json>
# Modelo: kokoro-v1.0.int8.onnx + voices-v1.0.bin (github.com/thewh1teagle/kokoro-onnx, release model-files-v1.0).
# shortcut: a Kokoro não dá o tempo de cada palavra; ele é repartido pelo número de letras dentro da frase.
import json, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

FRASES = [
    "O cliente adorou o apartamento,",
    "prometeu dar uma resposta na segunda-feira e desapareceu.",
    "Se você é corretor,",
    "provavelmente já pensou em um nome.",
]
PAUSA = {",": 0.18, ".": 0.35}  # silêncio depois da frase, em segundos

modelo, wav, tempos = sys.argv[1:4]
k = Kokoro(f"{modelo}/kokoro-v1.0.int8.onnx", f"{modelo}/voices-v1.0.bin")
partes, palavras, t = [], [], 0.25  # 0,25 s de respiro no começo
sr = 24000
partes.append(np.zeros(int(sr * t), dtype=np.float32))
for fr in FRASES:
    a, sr = k.create(fr, voice="pf_dora", speed=1.0, lang="pt-br")
    # corta o silêncio da ponta para medir só a fala
    on = np.where(np.abs(a) > 0.01)[0]
    a = a[on[0]:on[-1] + 1]
    dur = len(a) / sr
    ps = fr.split()
    letras = [len(p.strip(",.")) + 1 for p in ps]
    acc = 0
    for p, n in zip(ps, letras):
        palavras.append({"palavra": p.strip(",."), "ini": round(t + dur * acc / sum(letras), 3)})
        acc += n
    pausa = PAUSA.get(fr[-1], 0.1)
    partes += [a, np.zeros(int(sr * pausa), dtype=np.float32)]
    t += dur + pausa
sf.write(wav, np.concatenate(partes), sr)
json.dump({"duracao": round(t, 3), "palavras": palavras}, open(tempos, "w"), ensure_ascii=False, indent=1)
print(f"{t:.2f} s")
for p in palavras: print(f"{p['ini']:6.2f} {round(p['ini']*30):4d} {p['palavra']}")
