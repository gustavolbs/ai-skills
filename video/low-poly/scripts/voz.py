"""Voz gratuita local (Supertonic 3, pt-BR) e conferencia por transcricao (faster-whisper, via video/transcricao).
Uso:  python3 voz.py instalar          baixa o modelo de voz para ~/.cache/low-poly (ou $LOWPOLY_MODELOS)
      python3 voz.py teste "frase"     gera e transcreve, para achar a grafia que soa certo"""
import os,sys,subprocess,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'transcricao'));from transcricao import ouve   # transcription lives in video/transcricao
D=pathlib.Path(os.environ.get('LOWPOLY_MODELOS',pathlib.Path.home()/'.cache/low-poly'));R='https://github.com/k2-fsa/sherpa-onnx/releases/download/'
S=D/'sherpa-onnx-supertonic-3-tts-int8-2026-05-11';_t=None
def instalar():
    D.mkdir(parents=True,exist_ok=True)
    for tag,p in(('tts-models',S),):
        if p.exists():continue
        f=D/(p.name+'.tar.bz2');subprocess.run(['curl','-fsSL','-o',str(f),R+tag+'/'+f.name],check=True);subprocess.run(['tar','xf',str(f),'-C',str(D)],check=True);f.unlink()
def fala(txt,sid=6,speed=1.1,passos=20,sil=.12):
    """sid 0-4 vozes agudas, 5-9 graves. 6 = grave e expressiva (padrao), 5 = media."""
    global _t
    import sherpa_onnx as so,numpy as np
    if not _t:
        a=lambda n:str(S/n);_t=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(duration_predictor=a('duration_predictor.int8.onnx'),text_encoder=a('text_encoder.int8.onnx'),vector_estimator=a('vector_estimator.int8.onnx'),vocoder=a('vocoder.int8.onnx'),tts_json=a('tts.json'),unicode_indexer=a('unicode_indexer.bin'),voice_style=a('voice.bin')),num_threads=2),max_num_sentences=1))
    g=so.GenerationConfig();g.sid=sid;g.num_steps=passos;g.speed=speed;g.silence_scale=sil;g.extra={'lang':'pt'};x=_t.generate(txt,g);return np.array(x.samples),x.sample_rate
if __name__=='__main__':
    if sys.argv[1]=='instalar':instalar();print('modelos em',D)
    else:
        import soundfile as sf
        a,sr=fala(sys.argv[2]);sf.write('teste.wav',a,sr);print(ouve(a,sr)[0])
