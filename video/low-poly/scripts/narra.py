"""roteiro.json -> narra.wav + fala.json + fala.js (tempo de cada palavra).
Uso: python3 narra.py <pasta> [--audio gravacao.wav]
Sem --audio gera a voz gratuita. Com --audio usa uma narracao pronta (ElevenLabs, voz humana) e so descobre os tempos.
roteiro.json: {"voz":6,"vel":1.1,"pronuncia":{"Pix":"Pícs"},"blocos":[{"fala":"...","pausa":0.2}]}"""
import sys,json,re,unicodedata,difflib,pathlib,numpy as np,soundfile as sf
sys.path.insert(0,str(pathlib.Path(__file__).parent));from voz import fala,ouve
pasta=pathlib.Path(sys.argv[1]);C=json.load(open(pasta/'roteiro.json'));R=C['blocos'];PR=C.get('pronuncia',{});SR=44100
n=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
NUM={'dez':'10','cinquenta':'50','quatro':'4','tres':'3','mil':'000','pra':'para','pro':'para','ta':'esta','to':'estou'}
def dita(s):
    for k,v in PR.items():s=re.sub(r'\b'+re.escape(k)+r'\b',v,s)
    return s
def tempos(alvo,W,fim):
    """encaixa as palavras do roteiro nas palavras ouvidas"""
    x=[n(w) for w in alvo];y=[n(w[0]) for w in W];T=[None]*len(x)
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,x,y,False).get_opcodes():
        if tag=='equal':
            for d in range(i2-i1):T[i1+d]=W[j1+d][1]
        elif tag=='replace':
            a0=W[j1][1];a1=W[j2][1] if j2<len(W) else fim;L=[len(q)+1 for q in x[i1:i2]];c=0
            for d in range(i2-i1):T[i1+d]=a0+(a1-a0)*c/sum(L);c+=L[d]
    for d in range(len(T)):
        if T[d] is None:T[d]=T[d-1]+.12 if d else 0
    return T
def salva(a,out):
    sf.write(pasta/'narra.wav',a,SR);json.dump(out,open(pasta/'fala.json','w'),ensure_ascii=False)
    open(pasta/'fala.js','w').write('window.FALA='+json.dumps(out,ensure_ascii=False)+';window.DURVOZ='+str(round(len(a)/SR,3)));print('duracao',round(len(a)/SR,2),'s')
if '--audio' in sys.argv:
    a,sr=sf.read(sys.argv[sys.argv.index('--audio')+1]);a=a.mean(1) if a.ndim>1 else a
    if sr!=SR:
        from scipy.signal import resample_poly;from math import gcd;g=gcd(SR,sr);a=resample_poly(a,SR//g,sr//g)
    W=[];i=0;J=25*SR
    while i<len(a):
        j=min(len(a),i+J)
        if j<len(a):q=a[j-4*SR:j];e=np.convolve(np.abs(q),np.ones(4410)/4410,'same');j=j-4*SR+int(np.argmin(e))   # corta no silencio
        W+=[[w,t+i/SR] for w,t in ouve(a[i:j],SR)[1]];i=j
    P=[(b,w) for b,r in enumerate(R) for w in r['fala'].split()];T=tempos([w for _,w in P],W,len(a)/SR);out=[dict(pal=[]) for _ in R]
    for (b,w),t in zip(P,T):out[b]['pal'].append([w,round(t,3)])
    for b,o in enumerate(out):o['ini']=o['pal'][0][1];o['fim']=out[b+1]['pal'][0][1]-.05 if b+1<len(out) else len(a)/SR
    salva(a,out);sys.exit()
out=[];A=[np.zeros(int(.15*SR))];t=.15
for i,b in enumerate(R):
    alvo=b['fala'].split();x=[n(w) for w in alvo];melhor=None
    for tent in range(6):   # gera ate a transcricao bater com o texto
        a,sr=fala(dita(b['fala']),C.get('voz',6),C.get('vel',1.1)+.01*(tent%3));k=np.nonzero(np.abs(a)>.01)[0];a=a[max(k[0]-300,0):k[-1]+1500];txt,W=ouve(a,sr);z={n(w[0]) for w in W};junto=''.join(n(w[0]) for w in W)
        erros=[w for w in x if len(w)>2 and w not in z and NUM.get(w,w) not in z and w not in junto]
        if melhor is None or len(erros)<len(melhor[0]):melhor=(erros,a,txt,W)
        if not erros:break
    erros,a,txt,W=melhor;T=tempos(alvo,W,len(a)/SR);out.append(dict(ini=round(t,3),fim=round(t+len(a)/SR,3),pal=[[w,round(t+q,3)] for w,q in zip(alvo,T)]))
    print(i,round(t,2),txt,('  << CONFERIR: '+', '.join(erros)) if erros else '');A+=[a,np.zeros(int(b.get('pausa',.16)*SR))];t=sum(map(len,A))/SR
salva(np.concatenate(A),out)
