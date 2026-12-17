import sys,os,numpy as np,cv2
os.chdir('/home/claude/marcos3d');sys.path.insert(0,'/home/claude/marcos3d')
src=open('casca.py').read();ns={'__name__':'x'};exec(src,ns)
m=src[src.index("if __name__=='__main__':")+24:src.index("    out=[];Zac=")];import textwrap;exec(textwrap.dedent(m),ns)
peca={p[0]:(p[1],p[2]) for p in ns['peca']};F2,B2=ns['F2'],ns['B2'].copy()
os.chdir('/home/claude/helena');sys.path.remove('/home/claude/marcos3d')
for k in('lp3d',):sys.modules.pop(k,None)
from lp3d import *
H,W=1008,1024;c=lambda a:a[:H*S]
def dentro(P,p,marg=0):return np.array([cv2.pointPolygonTest(np.array(p,np.float32).reshape(-1,1,2),(float(x),float(y)),True)>marg for x,y in P])
def pT(P):
    u=eixo(P,(275,712),(455,440));a,b=ss(.0,.35,u),ss(.35,.75,u);n=ss(.93,1.12,u)*(P[:,0]>395);return {'base':1-a,'tronco':a*(1-b),'peito':a*b*(1-n),'pescoco':a*b*n}
def pMR(P):t=eixo(P,(290,470),(400,670));a=ss(-.05,.85,t);e=ss(.74,1.04,t)*.8;return {'peito':1-a,'apoioD':a*(1-e),'antebracoD':a*e}
def pML(P):t=eixo(P,(575,500),(705,590));a=ss(.0,.95,t);return {'peito':1-a,'base':a}
def pFR(P):t=ss(.86,1.04,eixo(P,(405,662),(682,602)));return {'antebracoD':1-t,'maoD':t}
def pFL(P):t=ss(.90,1.03,eixo(P,(712,612),(690,432)));return {'antebracoE':1-t,'maoE':t}
def zF(P):
    z=np.full(len(P),-260.);z[dentro(P,[(45,480),(260,480),(260,760),(85,830)])]=-60;z[P[:,1]>625]=np.maximum(z[P[:,1]>625],-60)
    z[dentro(P,[(826,436),(833,424),(978,420),(990,428),(890,716),(868,720),(760,652)],-2)]=-30;z[dentro(P,[(376,700),(410,690),(412,682),(518,680),(521,690),(512,806),(415,806),(376,770)],-2)]=215;return z
nariz=lambda P:16*np.exp(-((P[:,0]-612)**2+(P[:,1]-398)**2)/(2*15**2))
ossos=dict(base=dict(pai=None,p=[275,712,0]),tronco=dict(pai='base',p=[275,712,25]),peito=dict(pai='tronco',p=[355,585,30]),pescoco=dict(pai='peito',p=[455,445,45]),cabeca=dict(pai='pescoco',p=[485,405,70]),apoioD=dict(pai='base',p=[405,662,150]),antebracoD=dict(pai='apoioD',p=[405,662,150]),maoD=dict(pai='antebracoD',p=[682,602,160]),antebracoE=dict(pai='base',p=[712,612,20]),maoE=dict(pai='antebracoE',p=[690,432,90]))
nm=poly([(805,200),(925,200),(925,312),(805,312)],H,W)>0;fb=c(B2).copy();nn=cv2.dilate((nm&(fb.max(2)<150)).astype(np.uint8),np.ones((9,9)));fb=cv2.inpaint(fb,nn,9,cv2.INPAINT_TELEA)
fino=dict(tE=2.0,mn=16);G=lambda n:(c(peca[n][0]),c(peca[n][1]).astype(np.float32))
P=[('fundo',fb,np.ones(fb.shape[:2],np.float32),zF,(1,0),None,None,{}),('foreL',*G('foreL'),95,(24,16),None,pFL,fino),('mangaL',*G('mangaL'),8,(40,24),None,pML,{}),('tronco',*G('tronco'),22,(90,50),None,pT,{}),
 ('cabeca',*G('cabeca'),50,(105,85),nariz,ns and (lambda P:{'cabeca':np.ones(len(P))}),fino),('foreR',*G('foreR'),160,(26,18),None,pFR,fino),('mangaR',*G('mangaR'),150,(60,34),None,pMR,{})]
pele=lambda x,y:[int(v) for v in np.median(F2[(y-2)*S:(y+3)*S,(x-2)*S:(x+3)*S].reshape(-1,3),0)[::-1]]
ol=[dict(p=[[569,358],[583,359],[599,363],[603,368],[592,373],[578,371]],cor=pele(577,355),cil=[[573,367],[585,372],[600,369]])]
exporta('marcos',P,ossos,[W,H],dict(olhos=ol,balanco=[dict(x=[200,318],y=[95,400],amp=2.6,desce=1)],vapor=[465,680,212],verde=[25,52,37],telas=[dict(quad=[[838.7,447.7],[963.3,447],[882.7,681.3],[769.3,638.7]],z=-26,w=640,h=440)],numero=[864,259,-255]))
