# traca facetas: regioes de cor -> arcos entre juncoes -> retas -> malha
import cv2,numpy as np,triangle
from skimage.segmentation import felzenszwalb
def regioes(im,scale=40,mn=70,up=2,sig=.6):
    a=cv2.resize(im,None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC)
    for _ in range(3):a=cv2.bilateralFilter(a,9,14,5)
    lab=cv2.cvtColor(a,cv2.COLOR_BGR2LAB).astype(np.float64);lab[...,0]*=1.3
    return felzenszwalb(lab/255,scale=scale,sigma=sig,min_size=mn*up*up,channel_axis=2),a
def arcos(L,eps):
    # malha de cantos de pixel: aresta entre pixels de rotulos diferentes
    H,W=L.shape;P=np.pad(L,1,constant_values=-1)
    h=P[:-1,1:-1]!=P[1:,1:-1]  # aresta horizontal em y, de x a x+1   (H+1,W)
    v=P[1:-1,:-1]!=P[1:-1,1:]  # vertical (H,W+1)
    from collections import defaultdict
    N=defaultdict(list)
    for y,x in zip(*np.nonzero(h)):N[(x,y)].append((x+1,y));N[(x+1,y)].append((x,y))
    for y,x in zip(*np.nonzero(v)):N[(x,y)].append((x,y+1));N[(x,y+1)].append((x,y))
    J={p for p,n in N.items() if len(n)!=2}|{p for p in((0,0),(W,0),(0,H),(W,H)) if p in N};vis=set();A=[]
    def anda(p,q):
        l=[p,q];vis.add((p,q));vis.add((q,p))
        while l[-1] not in J and l[-1]!=p:
            n=[k for k in N[l[-1]] if k!=l[-2]][0];vis.add((l[-1],n));vis.add((n,l[-1]));l.append(n)
        return l
    for p in J:
        for q in N[p]:
            if (p,q) not in vis:A.append(anda(p,q))
    for p in list(N):
        for q in N[p]:
            if (p,q) not in vis:A.append(anda(p,q))
    out=[]
    for l in A:
        c=np.array(l,np.float32).reshape(-1,1,2)
        if l[0]==l[-1]:
            k=max(range(len(l)),key=lambda i:(l[i][0]-l[0][0])**2+(l[i][1]-l[0][1])**2)
            s=np.vstack([cv2.approxPolyDP(c[:k+1],eps,False)[:,0],cv2.approxPolyDP(c[k:],eps,False)[1:,0]])
        else:s=cv2.approxPolyDP(c,eps,False)[:,0]
        out.append(s)
    return out
def junta(A,r):  # funde vertices muito proximos (juncoes quebradas)
    P=np.unique(np.vstack(A).round(2),axis=0);from scipy.spatial import cKDTree
    import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
    g=cKDTree(P).query_pairs(r,output_type='ndarray');M=sp.coo_matrix((np.ones(len(g)),(g[:,0],g[:,1])),(len(P),)*2);_,l=cc(M,False);Q=np.stack([np.bincount(l,P[:,k])/np.bincount(l) for k in(0,1)],1);D={tuple(p):int(i) for p,i in zip(P,l)}
    S=set()
    for s in A:
        q=[D[tuple(p)] for p in s.round(2)]
        for a,b in zip(q,q[1:]):
            if a!=b:S.add((min(a,b),max(a,b)))
    return Q,np.array(sorted(S))
if __name__=='__main__':
    o=cv2.resize(cv2.imread('full.png')[0:1010],(1080,1065),interpolation=cv2.INTER_CUBIC);m=cv2.imread('fr/0100.jpg')[170:1235]
    res=[]
    for n,i in(('orig',o),('meu',m)):
        c=i[160:800,130:870] ;L,a=regioes(c);A=arcos(L,3.2);Q,S=junta(A,7);ar=np.bincount(L.ravel())/4.;g=ar[ar>60];lap=cv2.cvtColor(c,cv2.COLOR_BGR2LAB)[...,0]
        print(n,'facetas',len(g),'area mediana',np.median(g).round(),'p90',np.percentile(g,90).round(),'vertices',len(Q),'arestas',len(S),'contraste L',lap.std().round(1))
        w=np.full((1280,1480,3),16,np.uint8)
        for x,y in S:cv2.line(w,tuple(int(v) for v in Q[x]),tuple(int(v) for v in Q[y]),(235,235,235),2,cv2.LINE_AA)
        for p in Q:cv2.circle(w,tuple(int(v) for v in p),4,(60,160,255),-1,cv2.LINE_AA)
        res.append(np.vstack([cv2.resize(c,(1480,1280),interpolation=cv2.INTER_CUBIC),w]))
    cv2.imwrite('arestas.jpg',cv2.resize(np.hstack(res),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
