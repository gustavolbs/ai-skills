"""Voz gratuita local (Supertonic 3, pt-BR) e conferencia por transcricao (Parakeet v3), com o tempo de cada palavra.
Uso:  python3 voz.py instalar          baixa os dois modelos (~620 MB) para ~/.cache/low-poly (ou $LOWPOLY_MODELOS)
      python3 voz.py teste "frase"     gera e transcreve, para achar a grafia que soa certo"""
import os,sys,subprocess,pathlib
D=pathlib.Path(os.environ.get('LOWPOLY_MODELOS',pathlib.Path.home()/'.cache/low-poly'));R='https://github.com/k2-fsa/sherpa-onnx/releases/download/'
S=D/'sherpa-onnx-supertonic-3-tts-int8-2026-05-11';P=D/'sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8';_t=_a=None
def instalar():
    D.mkdir(parents=True,exist_ok=True)
    for tag,p in(('tts-models',S),('asr-models',P)):
        if p.exists():continue
        f=D/(p.name+'.tar.bz2');subprocess.run(['curl','-fsSL','-o',str(f),R+tag+'/'+f.name],check=True);subprocess.run(['tar','xf',str(f),'-C',str(D)],check=True);f.unlink()
def fala(txt,sid=6,speed=1.1,passos=20,sil=.12):
    """sid 0-4 vozes agudas, 5-9 graves. 6 = grave e expressiva (padrao), 5 = media."""
    global _t
    import sherpa_onnx as so,numpy as np
    if not _t:
        a=lambda n:str(S/n);_t=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(duration_predictor=a('duration_predictor.int8.onnx'),text_encoder=a('text_encoder.int8.onnx'),vector_estimator=a('vector_estimator.int8.onnx'),vocoder=a('vocoder.int8.onnx'),tts_json=a('tts.json'),unicode_indexer=a('unicode_indexer.bin'),voice_style=a('voice.bin')),num_threads=2),max_num_sentences=1))
    g=so.GenerationConfig();g.sid=sid;g.num_steps=passos;g.speed=speed;g.silence_scale=sil;g.extra={'lang':'pt'};x=_t.generate(txt,g);return np.array(x.samples),x.sample_rate
def ouve(a,sr):
    """devolve (texto, [[palavra, inicio], ...]). Audio de ate ~30 s por vez."""
    global _a
    import sherpa_onnx as so,numpy as np
    if not _a:_a=so.OfflineRecognizer.from_transducer(encoder=str(P/'encoder.int8.onnx'),decoder=str(P/'decoder.int8.onnx'),joiner=str(P/'joiner.int8.onnx'),tokens=str(P/'tokens.txt'),model_type='nemo_transducer',num_threads=2)
    s=_a.create_stream();s.accept_waveform(sr,a.astype(np.float32));_a.decode_stream(s);W=[]
    for k,t in zip(s.result.tokens,s.result.timestamps):
        if k.startswith((' ','▁')) or not W:W.append([k.strip(' ▁'),t])
        else:W[-1][0]+=k
    return s.result.text,W
if __name__=='__main__':
    if sys.argv[1]=='instalar':instalar();print('modelos em',D)
    else:
        import soundfile as sf
        a,sr=fala(sys.argv[2]);sf.write('teste.wav',a,sr);print(ouve(a,sr)[0])
