from lp3d import *
A0=cv2.imread('arte.png');H,W=1024,1024;A0=A0[:H];F2=cv2.resize(A0,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
CAB=[(398,350),(425,290),(440,245),(455,180),(490,145),(540,112),(595,100),(650,108),(690,150),(725,180),(733,245),(700,310),(716,350),(706,395),(680,404),(652,398),(640,394),(610,396),(590,392),(560,372),(538,366),(532,405),(495,413),(440,388),(410,370)]
FONE=[(766,346),(780,342),(848,350),(846,375),(834,425),(846,470),(838,500),(836,545),(850,585),(852,625),(835,648),(805,652),(788,620),(782,575),(776,545),(772,525),(752,515),(720,505),(718,490),(728,484),(720,470),(732,452),(742,420)]
MAOE=[(302,688),(310,665),(345,650),(385,654),(436,668),(478,708),(508,745),(520,795),(518,850),(498,860),(478,868),(460,858),(440,838),(430,770),(405,725),(398,718),(310,722)]
CORPO=[(183,655),(200,600),(215,580),(255,550),(290,490),(320,440),(360,405),(400,392),(440,388),(500,405),(590,380),(660,398),(700,408),(740,440),(740,520),(790,560),(848,592),(870,610),(892,670),(880,720),(850,735),(790,745),(750,768),(720,748),(690,748),(650,742),(560,765),(524,775),(520,850),(505,900),(488,952),(462,945),(458,860),(440,830),(400,725),(205,722),(190,700)]
PUNHO=[(770,650),(778,625),(790,618),(800,640),(812,652),(835,650),(850,630),(856,600),(868,608),(892,668),(882,722),(850,738),(800,745),(775,735),(762,690)]
cab=recorta(A0,CAB);fone=recorta(A0,FONE);mE=recorta(A0,MAOE);corpo=recorta(A0,CORPO);corpo=np.maximum(corpo,0)
pu=recorta(A0,PUNHO,faixa=5)*(1-fone)
corpo=((corpo>0)|(pu>0)).astype(np.float32)*(1-cab)*(1-fone)*(1-mE)
todos=np.clip(cab+fone+mE+corpo,0,1)
def dentro(P,p,marg=0):return np.array([cv2.pointPolygonTest(np.array(p,np.float32).reshape(-1,1,2),(float(x),float(y)),True)>marg for x,y in P])
# ---- o que fica escondido atras de cada peca
sob=((poly([(440,360),(520,310),(660,310),(700,380),(705,425),(440,425)],H,W)*(cab>0))|(poly([(690,400),(742,432),(772,500),(800,575),(856,640),(850,735),(690,735)],H,W)*(fone>0))|(poly([(296,636),(530,636),(530,880),(470,880),(436,800),(404,724),(296,724)],H,W)*(mE>0)))>0
_lim=corpo*(1-cv2.dilate(fone,np.ones((19,19))))*(1-cv2.dilate(cab,np.ones((9,9))))*(1-cv2.dilate(mE,np.ones((9,9))));corpoC=estica(F2,_lim)
corpoA=np.maximum(np.maximum(corpo,sob),poly([(505,372),(540,325),(650,325),(690,398),(600,430),(540,420)],H,W))
foneA=np.maximum(fone,poly([(792,600),(848,600),(846,690),(800,690)],H,W)*(pu>0));foneC=estica(F2,fone)
_dl=cv2.dilate(todos,np.ones((29,29)))>0
fundo=estica(F2,1-_dl.astype(np.float32),3)
_c=lambda x,y,r=4:np.median(F2[(y-r)*S:(y+r)*S,(x-r)*S:(x+r)*S].reshape(-1,3),0)
def pinta(p,cor,zona):
    k=(poly(p,H,W)>0)&_dl&zona;fundo[k]=cor
_cab=cv2.dilate(cab,np.ones((31,31)))>0;_fon=cv2.dilate(fone,np.ones((31,31)))>0;_lv=np.linspace(0,1,fundo.shape[0])[:,None]
# cenario que a arte nao mostra: parede, abajur, quadro, lambri
pinta([(380,60),(1024,60),(1024,420),(380,420)],_c(500,95),_cab);pinta([(430,70),(448,70),(476,238),(430,250)],_c(440,150),_cab)
pinta([(348,380),(386,380),(386,420),(348,420)],_c(420,262,3),_cab|(cv2.dilate(corpo,np.ones((31,31)))>0))
pinta([(700,60),(717,60),(717,262),(700,266)],_c(706,110,2),_cab);pinta([(717,60),(740,60),(740,248),(717,248)],_c(728,110,3),_cab);pinta([(717,246),(760,242),(760,258),(717,262)],_c(770,250,2),_cab)
pinta([(690,262),(900,262),(900,462),(690,462)],_c(745,330),_fon)
pinta([(690,460),(900,460),(900,484),(690,484)],_c(880,470,3),_fon);pinta([(690,484),(900,484),(900,690),(690,690)],_c(872,540,3),_fon)
for _x in range(700,900,14):pinta([(_x,484),(_x+4,484),(_x+4,690),(_x,690)],_c(872,540,3)*.62,_fon)
# ---- pesos
def pCorpo(P):
    x,y=P.T;a=ss(0,1,(755-y)/200);b=ss(0,1,(600-y)/170);n=ss(0,1,(440-y)/50)*((x>530)&(x<665));e=ss(.30,.95,eixo(P,(400,430),(215,650)))*(x<430);d=ss(.25,.95,eixo(P,(715,440),(830,690)))*(x>700);f=1-np.maximum(e,d);g=ss(690,610,y)*0
    return {'base':1-a*f,'tronco':a*(1-b)*f,'peito':a*b*(1-n)*f,'pescoco':a*b*n*f}
def pPunho(P):t=ss(735,610,P[:,1]);return {'base':1-.8*t,'antebracoD':.8*t}
def pFone(P):t=ss(575,515,P[:,1]);return {'antebracoD':1-t,'maoD':t}
def pCab(P):
    x,y=P.T;t=.75*ss(300,400,y)*np.maximum(x<540,x>700);return {'cabeca':1-t,'cabelo':t}
def pMao(P):t=ss(735,800,P[:,1]);return {'maoE':1-t,'dedosE':t}
def zFundo(P):
    z=np.full(len(P),-260.);z[dentro(P,[(250,60),(470,60),(470,260),(400,400),(300,430),(250,250)])]=-190
    z[dentro(P,[(110,430),(330,425),(400,500),(530,760),(1024,670),(1024,1024),(120,1024)])]=-40;z[dentro(P,[(520,770),(760,740),(880,725),(930,735),(1024,900),(1024,1024),(760,1024),(500,950)])]=30;z[dentro(P,[(0,725),(175,725),(385,850),(385,920),(300,1024),(0,1024)],-3)]=90;return z
nariz=lambda P:20*np.exp(-((P[:,0]-652)**2+(P[:,1]-303)**2)/(2*15**2))+5*dentro(P,[(560,255),(720,262),(720,312),(600,312)])
ossos=dict(base=dict(pai=None,p=[610,760,0]),tronco=dict(pai='base',p=[610,760,20]),peito=dict(pai='tronco',p=[600,580,20]),pescoco=dict(pai='peito',p=[590,450,25]),cabeca=dict(pai='pescoco',p=[585,385,45]),cabelo=dict(pai='cabeca',p=[570,290,45]),antebracoD=dict(pai='base',p=[828,712,110]),maoD=dict(pai='antebracoD',p=[818,545,125]),maoE=dict(pai='base',p=[410,690,70]),dedosE=dict(pai='maoE',p=[478,760,75]))
if __name__=='__main__':
    fino=dict(tE=2.0,mn=16)
    P=[('fundo',fundo,np.ones(F2.shape[:2],np.float32),zFundo,(1,0),None,None,dict(tE=2.4,mn=30)),
     ('corpo',corpoC,corpoA,0,(90,55),None,pCorpo,{}),
     ('cabeca',F2,cab,30,(115,95),nariz,pCab,fino),
     ('maoE',F2,mE,62,(22,14),None,pMao,fino),
     ('fone',foneC,foneA,118,(24,16),None,pFone,fino),
     ('punho',F2,pu,138,(30,20),None,pPunho,{})]
    pele=lambda x,y:[int(v) for v in np.median(F2[(y-2)*S:(y+3)*S,(x-3)*S:(x+4)*S].reshape(-1,3),0)[::-1]]
    ol=[dict(p=[[604,275],[610,266],[622,263],[634,266],[641,275],[634,281],[620,283],[609,281]],cor=pele(622,259),cil=[[606,279],[620,283],[638,279]]),dict(p=[[666,279],[673,269],[684,267],[694,271],[700,278],[692,285],[678,286]],cor=pele(660,262),cil=[[668,282],[682,286],[698,281]])]
    print(ol[0]['cor'],ol[1]['cor']);exporta('helena',P,ossos,[W,H],dict(olhos=ol,balanco=[dict(x=[805,1022],y=[262,385],amp=2.2)],vapor=[70,722,100],verde=[int(v) for v in cv2.imread('arte.png')[1300,500][::-1]]))
