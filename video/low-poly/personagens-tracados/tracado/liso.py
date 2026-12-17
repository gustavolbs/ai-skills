"""personagem em fundo liso -> pecas. Recorte automatico pela cor do fundo; so os contornos aproximados das partes sao informados."""
from lp3d import *
def alfa(img):
    lab=cv2.cvtColor(img.astype(np.float32)/255,cv2.COLOR_BGR2LAB);bg=np.median(np.concatenate([lab[:12].reshape(-1,3),lab[:200,-12:].reshape(-1,3)]),0);d=np.linalg.norm((lab-bg)*[.6,1,1],axis=2);m=(d>13).astype(np.uint8);m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3))),cv2.MORPH_CLOSE,np.ones((7,7)));n,l,st,_=cv2.connectedComponentsWithStats(m);m=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
    inv=1-m;n,l,st,_=cv2.connectedComponentsWithStats(inv)
    for i in range(1,n):
        if st[i,4]<60:m[l==i]=1
    h,w=m.shape;r=cv2.GaussianBlur(cv2.resize(cv2.erode(m,np.ones((3,3))).astype(np.float32),(w*S,h*S),interpolation=cv2.INTER_CUBIC),(0,0),1.6);return (r>.5).astype(np.float32)
def monta(nome,img,partes,sob,pesos,prof,ossos,olhos,esc,off,tam,verde,extra={},antes=[]):
    """partes: ordem da frente p/ tras no recorte {nome:(contorno,faixa)}; o que sobra e' 'tronco'"""
    h,w=img.shape[:2];F=cv2.resize(img,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC);A=alfa(img);livre=A.copy();M={}
    for n,(p,fx) in partes.items():
        m=(recorta(img,p,faixa=fx) if fx else poly(p,h,w).astype(np.float32))*livre;M[n]=m;livre=livre*(1-m)
    M['tronco']=livre;P=[]
    mov=lambda V:V
    for n in prof['ordem']:
        m=M[n];z0,vol=prof[n];lim=cv2.erode(m,np.ones((9,9)));C=estica(F,lim) if n in sob else F;a=m
        if n in sob:a=np.maximum(m,((poly(sob[n],h,w)*A)>0).astype(np.float32))
        P.append((n,np.where((m>0)[...,None]&(cv2.erode(m,np.ones((5,5)))>0)[...,None],F,C) if n in sob else F,a,z0,vol,None,pesos[n],dict(tE=2.0,mn=16) if n!='tronco' else {}))
    pele=lambda x,y:[int(v) for v in np.median(F[(y-2)*S:(y+3)*S,(x-2)*S:(x+3)*S].reshape(-1,3),0)[::-1]]
    ol=[dict(p=o['p'],cor=pele(*o['pele']),cil=o['cil']) for o in olhos];exporta(nome,P,ossos,list(tam),dict(olhos=ol,verde=verde,**extra))
    # escala e posicao do personagem no quadro
    d=json.load(open(nome+'.json'));T=lambda x,y,z:[round(x*esc+off[0],2),round(y*esc+off[1],2),round(z*esc,2)]
    for q in d['pecas']:p=q['p'];q['p']=[v for i in range(0,len(p),3) for v in T(*p[i:i+3])]
    for o in d['ossos'].values():o['p']=T(*o['p'])
    for o in d['olhos']:o['p']=[T(*q,0)[:2] for q in o['p']];o['cil']=[T(*q,0)[:2] for q in o['cil']]
    d['pecas']=antes+d['pecas'];json.dump(d,open(nome+'.json','w'),separators=(',',':'));open(nome+'.js','w').write('window.CENA='+open(nome+'.json').read());return F,M
def painel(F,M,arq):
    v=[cv2.resize((F*(.2+.8*m[...,None])).clip(0,255).astype(np.uint8),(420,420)) for m in M.values()];cv2.imwrite(arq,np.hstack(v))
