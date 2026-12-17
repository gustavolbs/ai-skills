"""Metodo generico: arte low-poly -> poligonos tracados -> pecas 3D presas a ossos. Coordenadas sempre em px da arte."""
import json,numpy as np,cv2,triangle
from traco import arcos,junta
from traco2 import funde
from skimage.measure import label
S=2
def poly(p,h,w):
    m=np.zeros((h*S,w*S),np.uint8);cv2.fillPoly(m,[np.round(np.array(p,float)*S).astype(np.int32)],1);return m
def recorta(img,p,fora=(),faixa=9,it=3,sobe=True):
    """mascara exata da peca: contorno aproximado p + GrabCut numa faixa em volta"""
    h,w=img.shape[:2];m=poly(p,h,w)
    for f in fora:m[poly(f,h,w)>0]=0
    if not faixa:return m.astype(np.float32)
    a=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA);k=np.ones((faixa*2+1,)*2,np.uint8);g=np.where(a>0,cv2.GC_PR_FGD,cv2.GC_PR_BGD).astype(np.uint8);g[cv2.erode(a,k)>0]=cv2.GC_FGD;g[cv2.dilate(a,k)==0]=cv2.GC_BGD
    cv2.grabCut(img,g,None,np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_MASK);r=((g==1)|(g==3)).astype(np.uint8);r=cv2.morphologyEx(cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((3,3))),cv2.MORPH_CLOSE,np.ones((5,5)));n,l,st,_=cv2.connectedComponentsWithStats(r);r=(l==1+np.argmax(st[1:,4])).astype(np.float32)
    r=cv2.GaussianBlur(cv2.resize(r,(w*S,h*S),interpolation=cv2.INTER_CUBIC),(0,0),1.6)
    for f in fora:r[poly(f,h,w)>0]=0
    return (r>.5).astype(np.float32)
def estica(C,A,borda=5):
    """leva a cor da borda da peca para fora dela"""
    k=cv2.erode((A>.5).astype(np.uint8),np.ones((borda,borda)));_,l=cv2.distanceTransformWithLabels(1-k,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);y,x=np.nonzero(k);t=np.zeros((l.max()+1,2),np.int32);t[l[y,x]]=np.stack([y,x],1);q=t[l];return np.where((k>0)[...,None],C,C[q[...,0],q[...,1]])
def malha(C,A,tE=2.4,mn=26,lam=.0022,eps=1.9):
    k=A>.5;y,x=np.nonzero(k);y0,y1,x0,x1=max(y.min()-6,0),y.max()+7,max(x.min()-6,0),x.max()+7;c=C[y0:y1,x0:x1].copy();m=k[y0:y1,x0:x1]
    a=cv2.fastNlMeansDenoisingColored(c,None,3,5,5,13);a=cv2.ximgproc.l0Smooth(a,None,lam,1.6);lab=cv2.cvtColor(a.astype(np.float32)/255,cv2.COLOR_BGR2LAB).astype(float);qz=np.round(lab).astype(int);key=((qz[...,0]*1000003+qz[...,1]*1009+qz[...,2])*2+1)*m
    L=label(np.unique(key,return_inverse=True)[1].reshape(key.shape)+1,connectivity=1);lab[~m]=(400,400,400);L=funde(L,lab,tE,mn*4)
    Q,Sg=junta(arcos(L,eps),3.2);T=triangle.triangulate(dict(vertices=Q,segments=Sg),'p');V,F=T['vertices'],T['triangles'];hh,ww=m.shape;U=np.array([[1,1,1],[4,1,1],[1,4,1],[1,1,4]])/np.array([[3],[6],[6],[6]]);P=np.einsum('uk,tkd->tud',U,V[F]).astype(int);ix,iy=np.clip(P[...,0],0,ww-1),np.clip(P[...,1],0,hh-1);v=m[iy,ix].sum(1)>=2;F,sa=F[v],L[iy,ix][v]
    vot=(sa[:,:,None]==sa[:,None]).sum(2);lb=sa[np.arange(len(sa)),vot.argmax(1)];n=L.max()+1;me=cv2.erode(m.astype(np.uint8),np.ones((3,3)))>0;yy,xx=np.nonzero(me);i_=L[yy,xx];bc=lambda w:np.bincount(i_,w,n);ct=np.maximum(np.bincount(i_,minlength=n),1);gx,gy=bc(xx)/ct,bc(yy)/ct;X=[np.ones(len(xx)),(xx-gx[i_])/40,(yy-gy[i_])/40];pc=c[yy,xx].astype(float);N=np.zeros((n,3,3));R=np.zeros((n,3,3))
    for i in range(3):
        for j in range(3):N[:,i,j]=bc(X[i]*X[j]);R[:,i,j]=bc(X[i]*pc[:,j])
    N[:,1,1]+=20;N[:,2,2]+=20;N[:,0,0]+=1e-6;co=np.linalg.solve(N,R);P3=V[F];col=co[lb][:,None,0]+((P3[...,0]-gx[lb][:,None])/40)[...,None]*co[lb][:,None,1]+((P3[...,1]-gy[lb][:,None])/40)[...,None]*co[lb][:,None,2];u,inv=np.unique(F,return_inverse=True)
    return (V[u]+[x0,y0])/S,inv.reshape(F.shape),np.clip(col,0,255)[...,::-1],len(np.unique(L[m]))
def volume(A,R,T):
    """profundidade em px: peca arredondada (R = raio do arredondado, T = espessura)"""
    d=cv2.distanceTransform((A>.5).astype(np.uint8),cv2.DIST_L2,5)/S;t=np.clip(d/R,0,1);return cv2.GaussianBlur((T*np.sqrt(np.clip(1-(1-t)**2,0,1))).astype(np.float32),(0,0),8)
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
eixo=lambda P,a,b:(P-np.array(a,float))@(np.array(b,float)-np.array(a,float))/np.sum((np.array(b,float)-np.array(a,float))**2)
def exporta(saida,pecas,ossos,tam,extra):
    """pecas: (nome, cor, alfa, z0, (R,T), relevo(P)->dz, pesos(P)->{osso:w}, opcoes de malha)"""
    nb=list(ossos);out=[]
    for n,C,A,z0,(R,T),rel,pes,op in pecas:
        V,F,c,q=malha(C,A,**op);Z=volume(A,R,T) if T else None;z=np.full(len(V),float(z0)) if not callable(z0) else z0(V).astype(float)
        if T:z+=Z[np.clip(V[:,1]*S,0,A.shape[0]-1).astype(int),np.clip(V[:,0]*S,0,A.shape[1]-1).astype(int)]
        if rel:z+=rel(V)
        W=None
        if pes:
            w=pes(V);t=sum(np.broadcast_to(x,len(V)) for x in w.values());W=[[[nb.index(b),round(float(np.broadcast_to(x,len(V))[i]/t[i]),3)] for b,x in w.items() if np.broadcast_to(x,len(V))[i]/t[i]>.01] for i in range(len(V))]
        print(n,'poligonos',q,'triangulos',len(F));out.append(dict(n=n,p=np.column_stack([V,z]).round(2).ravel().tolist(),f=F.ravel().tolist(),c=c.round(1).ravel().tolist(),w=W))
    json.dump(dict(tam=tam,ossos=ossos,pecas=out,**extra),open(saida+'.json','w'),separators=(',',':'));open(saida+'.js','w').write('window.CENA='+open(saida+'.json').read())
