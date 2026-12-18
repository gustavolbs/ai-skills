"""Legenda queimada no video, 1 a 4 palavras por vez, palavra falada em destaque. Serve para qualquer formato.
Uso: python3 legenda.py entrada.mp4 saida.mp4 [--texto fala.txt] [--y 0.73] [--cor ffce4f] [--so-texto]
--texto: a fala escrita; a legenda sai com essa grafia (nomes, numeros, acentos) e a transcricao so da o tempo.
--so-texto: so imprime o que foi ouvido, para conferir antes.  --y: altura da legenda (0 topo, 1 base).
--estilo: simples (MAIUSCULA, palavra falada em destaque) ou pilula (caixa arredondada que cresce a cada palavra;
  *palavra* no --texto sai na cor --cor; a pilula fica escura sobre fundo claro e clara sobre fundo escuro)."""
import argparse,difflib,json,pathlib,re,subprocess,sys,tempfile,unicodedata
import numpy as np
A=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(A.parent.parent/'low-poly/scripts'))
from voz import ouve
p=argparse.ArgumentParser();p.add_argument('entrada');p.add_argument('saida',nargs='?');p.add_argument('--texto');p.add_argument('--y',type=float,default=.73);p.add_argument('--cor',default='ffce4f');p.add_argument('--so-texto',action='store_true');p.add_argument('--estilo',default='simples',choices=['simples','pilula']);a=p.parse_args()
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
    G=[];g=[];c=0;dentro=False
    for i,(w,t) in enumerate(P):
        g.append([w,t]);c+=len(w)+1;nx=P[i+1][1] if i+1<len(P) else fim;dentro^=w.count('*')%2==1
        fecha=len(g)>=4 or c>=16 or c+len(P[i+1][0])>18 or nx-t>.9 if i+1<len(P) else True
        if i==len(P)-1 or re.search(r'[.,:;?!…]["”]?$',w) or (len(n(w))>2 and not dentro and fecha):G.append(g);g=[];c=0   # palavra curta (de, a, R$) nao fecha grupo
    R=[]
    for k,g in enumerate(G):
        nx=G[k+1][0][1] if k+1<len(G) else fim;R.append((g,min(nx,g[-1][1]+1.2)))   # some em pausa longa
    return R
bgr=lambda h:f'&H{h[4:6]}{h[2:4]}{h[0:2]}&'.upper();hm=lambda t:f'{int(t//3600)}:{int(t%3600//60):02}:{t%60:05.2f}'
CAB="[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: L,Poppins,{F},&H00FFFFFF,&H0,&H0,&H0,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
def medir(T,F,d):
    # largura de cada texto medida no proprio libass: um quadro por texto, branco no preto
    W,H=F*30,F*3;o=CAB.format(W=W,H=H,F=F)+''.join(f"Dialogue: 0,{hm(i)},{hm(i+1)},L,,0,0,0,,{{\\pos({W//2},{H//2})}}{t}\n" for i,t in enumerate(T))
    open(d+'/m.ass','w').write(o)
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i',f'color=black:s={W}x{H}:r=1:d={len(T)}','-vf','ass=m.ass:fontsdir=.','-f','rawvideo','-pix_fmt','gray','-'],check=True,capture_output=True,cwd=d).stdout,np.uint8).reshape(-1,H,W)
    return [(lambda c:c[-1]-c[0]+1 if len(c) else 0)(np.flatnonzero(q.max(0)>100)) for q in x[:len(T)]]
def claro(f,W,H):
    # luminancia do fundo na faixa da legenda, 10 quadros por segundo
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','fps=10,scale=36:64','-f','rawvideo','-pix_fmt','gray','-'],check=True,capture_output=True).stdout,np.uint8).reshape(-1,64,36)
    y=round(64*a.y);return lambda t:x[min(len(x)-1,int(t*10)),max(0,y-3):y+3,9:27].mean()>140
def lum(h):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)];c=[q/12.92 if q<=.04 else ((q+.055)/1.055)**2.4 for q in c];return .2126*c[0]+.7152*c[1]+.0722*c[2]
ESC='1b1512'
def destaque(h,fundo):
    # escurece a cor de destaque ate ter contraste 3:1 com a pilula
    for k in range(11):
        q=''.join(f'{round(int(h[i:i+2],16)*(1-k/10)+int(ESC[i:i+2],16)*k/10):02x}' for i in (0,2,4));a_,b_=sorted([lum(q),lum(fundo)])
        if (b_+.05)/(a_+.05)>=3:return q
    return '1b1512'
def rr(w,h,r):
    # retangulo arredondado em desenho ASS (\p1), cantos em bezier
    k=.5523*r;return f'm {r:.0f} 0 l {w-r:.0f} 0 b {w-r+k:.0f} 0 {w:.0f} {r-k:.0f} {w:.0f} {r:.0f} l {w:.0f} {h-r:.0f} b {w:.0f} {h-r+k:.0f} {w-r+k:.0f} {h} {w-r:.0f} {h} l {r:.0f} {h} b {r-k:.0f} {h} 0 {h-r+k:.0f} 0 {h-r:.0f} l 0 {r:.0f} b 0 {r-k:.0f} {r-k:.0f} 0 {r:.0f} 0'
def pilula(G,W,H,d,cl):
    F=round(W*.072);h=round(F*1.45);px=round(F*.55);r=h/2;limpa=lambda w:re.sub(r'["“”{}*]','',w)
    S=[];[S.append((g,b,i)) for g,b in G for i in range(len(g))]
    txt=lambda g,i,cd,ct:' '.join((f'{{\\c{bgr(cd)}}}{limpa(q)}{{\\c{ct}}}' if '*' in q else limpa(q)) for q,_ in g[:i+1])
    L=medir([txt(g,i,'ffffff','') for g,b,i in S],F,d);o=CAB.format(W=W,H=H,F=F);x,y=W//2,round(H*a.y)
    for (g,b,i),lw in zip(S,L):
        t=g[i][1];e=g[i+1][1] if i+1<len(g) else b
        if e-t<.02:continue
        fd,ct,cd=('&H12151B&','&HFFFFFF&',a.cor) if cl(t) else ('&HDBEAF2&','&H12151B&',destaque(a.cor,'f2eadb'))
        w=lw+2*px;pop='\\fscx80\\fscy80\\t(0,140,\\fscx100\\fscy100)' if i==0 else ''
        pa=rr(w,h,r)
        o+=f"Dialogue: 0,{hm(t)},{hm(e)},L,,0,0,0,,{{\\an5\\pos({x},{y})\\p1\\c{fd}{pop}}}{pa}\n"
        o+=f"Dialogue: 1,{hm(t)},{hm(e)},L,,0,0,0,,{{\\an5\\pos({x},{y})\\c{ct}{pop}}}{txt(g,i,cd,ct)}\n"
    return o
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
    (pathlib.Path(d)/'f.ttf').write_bytes((A.parent/'fonte.ttf').read_bytes())
    open(d+'/l.ass','w').write(pilula(grupos(P,dur),w,h,d,claro(a.entrada,w,h)) if a.estilo=='pilula' else ass(grupos(P,dur),w,h))
    ent,sai=pathlib.Path(a.entrada).resolve(),pathlib.Path(a.saida).resolve()
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(ent),'-vf','ass=l.ass:fontsdir=.','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(sai)],check=True,cwd=d)
print('ok',a.saida,len(P),'palavras')
