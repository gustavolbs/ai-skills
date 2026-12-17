import cv2,numpy as np,heapq
from traco import arcos,junta
def funde(L,lab,tE,mn,var=0):  # funde vizinhos parecidos (distancia de cor media) e restos pequenos
    L=np.unique(L,return_inverse=True)[1].reshape(L.shape);n=L.max()+1;ct=np.bincount(L.ravel()).astype(float);me=np.stack([np.bincount(L.ravel(),lab[...,k].ravel()) for k in range(3)],1)/ct[:,None]
    from collections import defaultdict
    nb=[defaultdict(int) for _ in range(n)]
    for a,b in((L[:,:-1],L[:,1:]),(L[:-1],L[1:])):
        k=a!=b;p=np.sort(np.stack([a[k],b[k]],1),1);u,c=np.unique(p,axis=0,return_counts=True)
        for (x,y),q in zip(u,c):nb[x][y]+=int(q);nb[y][x]+=int(q)
    par=np.arange(n);ver=np.zeros(n,int);h=[]
    def cost(a,b):
        d=np.linalg.norm(me[a]-me[b]);m=min(ct[a],ct[b]);return d*(1 if m>mn else .12*(m/mn)+.02)
    for a in range(n):
        for b in nb[a]:
            if a<b:heapq.heappush(h,(cost(a,b),a,b,0,0))
    while h:
        c,a,b,va,vb=heapq.heappop(h)
        if c>tE:break
        if par[a]!=a or par[b]!=b or ver[a]!=va or ver[b]!=vb:continue
        if ct[a]<ct[b]:a,b=b,a
        me[a]=(me[a]*ct[a]+me[b]*ct[b])/(ct[a]+ct[b]);ct[a]+=ct[b];par[b]=a;ver[a]+=1;nb[a].pop(b,None)
        for k,v in nb[b].items():
            if k!=a:nb[a][k]+=v;nb[k].pop(b,None);nb[k][a]=nb[a][k]
        for k in nb[a]:heapq.heappush(h,(cost(a,k),*((a,k,ver[a],ver[k]) if a<k else (k,a,ver[k],ver[a]))))
    def r(x):
        while par[x]!=x:x=par[x]
        return x
    R=np.array([r(i) for i in range(n)]);return np.unique(R[L],return_inverse=True)[1].reshape(L.shape)
def regioes2(im,up=2,lam=.004,tE=3.2,mn=45,mask=None):
    a=cv2.resize(im,None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC);a=cv2.fastNlMeansDenoisingColored(a,None,4,6,5,15);a=cv2.ximgproc.l0Smooth(a,None,lam,1.6)
    lab=cv2.cvtColor(a.astype(np.float32)/255,cv2.COLOR_BGR2LAB).astype(float)
    if mask is not None:lab=lab+np.where(mask[...,None]>0,0,0)
    q=np.round(lab/1.2).astype(int);key=q[...,0]*1000003+q[...,1]*1009+q[...,2]
    if mask is not None:key=key*2+(mask>0)
    # componentes conexos de mesma chave
    _,inv=np.unique(key,return_inverse=True);from skimage.measure import label
    L=label(inv.reshape(key.shape)+1,connectivity=1)-1
    if mask is not None:
        lab2=lab.copy();lab2[mask==0]=(200,200,200);return funde(L,lab2,tE,mn*up*up),a
    return funde(L,lab,tE,mn*up*up),a
def desenha(L,a,eps=3.0,r=6):
    A=arcos(L,eps);Q,S=junta(A,r);w=np.full(L.shape+(3,),16,np.uint8)
    for x,y in S:cv2.line(w,tuple(int(v) for v in Q[x]),tuple(int(v) for v in Q[y]),(235,235,235),2,cv2.LINE_AA)
    for p in Q:cv2.circle(w,tuple(int(v) for v in p),4,(60,160,255),-1,cv2.LINE_AA)
    return w,Q,S
if __name__=='__main__':
    o=cv2.resize(cv2.imread('full.png')[0:1010],(1080,1065),interpolation=cv2.INTER_CUBIC);m=cv2.imread('fr/0100.jpg')[170:1235];res=[]
    for n,i in(('orig',o),('meu',m)):
        c=i[190:770,160:840];L,a=regioes2(c);w,Q,S=desenha(L,a);ar=np.bincount(L.ravel())/4.
        print(n,len(ar),np.median(ar),np.percentile(ar,90),len(Q),len(S))
        me=np.stack([np.bincount(L.ravel(),a[...,k].ravel())/np.bincount(L.ravel()) for k in range(3)],1)[L].astype(np.uint8)
        res.append(np.vstack([me,w]))
    cv2.imwrite('arestas.jpg',cv2.resize(np.hstack(res),None,fx=.68,fy=.68,interpolation=cv2.INTER_AREA))
