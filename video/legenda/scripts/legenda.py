"""Legenda queimada no video, 1 a 4 palavras por vez, palavra falada em destaque. Serve para qualquer formato.
Uso: python3 legenda.py entrada.mp4 saida.mp4 [--texto fala.txt] [--y 0.73] [--cor ffce4f] [--so-texto]
--texto: a fala escrita; a legenda sai com essa grafia (nomes, numeros, acentos) e a transcricao so da o tempo.
--so-texto: so imprime o que foi ouvido, para conferir antes.  --y: altura da legenda (0 topo, 1 base)."""
import argparse,difflib,json,pathlib,re,subprocess,sys,tempfile,unicodedata
import numpy as np
A=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(A.parent.parent/'low-poly/scripts'))
from voz import ouve
p=argparse.ArgumentParser();p.add_argument('entrada');p.add_argument('saida',nargs='?');p.add_argument('--texto');p.add_argument('--y',type=float,default=.73);p.add_argument('--cor',default='ffce4f');p.add_argument('--so-texto',action='store_true');a=p.parse_args()
SR=16000
def ouvir(f):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'],check=True,capture_output=True).stdout,np.float32);W=[];i=0
    while i<len(x):
        j=min(len(x),i+25*SR)
        if j<len(x):q=x[j-4*SR:j];j=j-4*SR+int(np.argmin(np.convolve(np.abs(q),np.ones(1600)/1600,'same')))   # corta no silencio
        W+=[[w,t+i/SR] for w,t in ouve(x[i:j],SR)[1]];i=j
    return W,len(x)/SR
n=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
def encaixa(alvo,W,fim):
    x=[n(w) for w in alvo];y=[n(w[0]) for w in W];T=[None]*len(x);dif=[]
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,x,y,False).get_opcodes():
        if tag=='equal':
            for d in range(i2-i1):T[i1+d]=W[j1+d][1]
        else:dif.append((' '.join(alvo[i1:i2]),' '.join(w[0] for w in W[j1:j2])))
        if tag=='replace':
            a0=W[j1][1];a1=W[j2][1] if j2<len(W) else fim;L=[len(q)+1 for q in x[i1:i2]];c=0
            for d in range(i2-i1):T[i1+d]=a0+(a1-a0)*c/sum(L);c+=L[d]
    for d in range(len(T)):
        if T[d] is None:T[d]=T[d-1]+.12 if d else 0
    return [[w,t] for w,t in zip(alvo,T)],dif
def grupos(P,fim):
    G=[];g=[];c=0
    for i,(w,t) in enumerate(P):
        g.append([w,t]);c+=len(w)+1;nx=P[i+1][1] if i+1<len(P) else fim
        if i==len(P)-1 or re.search(r'[.,:;?!…]["”]?$',w) or len(g)==4 or c>=16 or c+len(P[i+1][0])>18 or nx-t>.9:G.append(g);g=[];c=0
    R=[]
    for k,g in enumerate(G):
        nx=G[k+1][0][1] if k+1<len(G) else fim;R.append((g,min(nx,g[-1][1]+1.2)))   # some em pausa longa
    return R
def ass(G,W,H):
    f=round(W*.102);bgr=lambda h:f'&H{h[4:6]}{h[2:4]}{h[0:2]}&'.upper();hm=lambda t:f'{int(t//3600)}:{int(t%3600//60):02}:{t%60:05.2f}'
    o=f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: L,Poppins,{round(f*1.4)},&H00F0FAFF,&H0,&H001A2114,&H78000000,-1,0,0,0,100,100,0,0,1,{W*.0085:.1f},{W*.004:.1f},5,{round(W*.08)},{round(W*.08)},0,1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    lim=lambda w:re.sub(r'[.,:;]+$','',re.sub(r'["“”{}]','',w)).upper()
    for g,b in G:
        for i,(w,t) in enumerate(g):
            e=g[i+1][1] if i+1<len(g) else b
            if e-t<.02:continue
            pop='\\fscx86\\fscy86\\t(0,150,\\fscx100\\fscy100)' if i==0 else ''
            o+=f"Dialogue: 0,{hm(t)},{hm(e)},L,,0,0,0,,{{\\pos({W//2},{round(H*a.y)}){pop}}}"+' '.join((f'{{\\c{bgr(a.cor)}}}{lim(q)}{{\\c&HF0FAFF&}}' if k==i else lim(q)) for k,(q,_) in enumerate(g))+'\n'
    return o
W,dur=ouvir(a.entrada)
if a.so_texto:print(' '.join(w for w,_ in W));sys.exit()
if not W:sys.exit('Nenhuma fala encontrada.')
P=W
if a.texto:
    P,dif=encaixa(open(a.texto).read().split(),W,dur)
    for q,o in dif:print(f'CONFERIR  escrito: {q!r}  ouvido: {o!r}')
w,h=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',a.entrada],capture_output=True,text=True,check=True).stdout.strip().strip(',').split(','))
with tempfile.TemporaryDirectory() as d:
    open(d+'/l.ass','w').write(ass(grupos(P,dur),w,h));(pathlib.Path(d)/'f.ttf').write_bytes((A.parent/'fonte.ttf').read_bytes())
    ent,sai=pathlib.Path(a.entrada).resolve(),pathlib.Path(a.saida).resolve()
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(ent),'-vf','ass=l.ass:fontsdir=.','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(sai)],check=True,cwd=d)
print('ok',a.saida,len(P),'palavras')
