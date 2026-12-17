from liso import *
um=lambda b:(lambda P:{b:np.ones(len(P))})
# ---------------- Marcos em pe, ao telefone, palma livre
im=cv2.imread('marcos2.png')
part=dict(cabeca=([(278,60),(380,28),(480,28),(572,70),(568,140),(548,200),(546,262),(524,268),(512,310),(508,352),(470,360),(400,326),(374,290),(345,252),(314,276),(282,180)],5),
 maoE=([(500,352),(514,318),(522,262),(535,228),(570,232),(625,290),(648,372),(688,380),(690,420),(765,556),(758,608),(700,612),(648,600),(606,452),(590,420),(530,378)],6),
 maoD=([(362,945),(372,860),(402,800),(560,794),(690,768),(740,728),(830,702),(842,735),(806,762),(850,765),(890,718),(945,708),(978,735),(930,778),(830,838),(720,848),(560,892),(400,946)],6),
 mangaD=([(68,580),(108,485),(180,440),(262,470),(304,560),(312,640),(356,740),(432,790),(398,832),(366,930),(372,968),(260,948),(190,830),(95,660)],0))
def tr(P):
    y=P[:,1];a=ss(1010,820,y);b=ss(820,600,y);n=ss(440,360,y)*(P[:,0]>295)*(P[:,0]<470);e=ss(.2,1.,eixo(P,(560,470),(720,640)))*(P[:,0]>555);f=1-e;return {'base':(1-a)*f,'tronco':a*(1-b)*f,'peito':a*b*(1-n)*f,'pescoco':a*b*n*f,'cotoE':e}
def mg(P):t=eixo(P,(190,520),(320,860));a=ss(0,.9,t);e=ss(.80,1.12,t)*.7;return {'peito':1-a,'cotoD':a*(1-e),'antebracoD':a*e}
def md(P):t=ss(640,720,P[:,0]);d=ss(800,860,P[:,0]);return {'antebracoD':1-t,'maoD':t*(1-d),'dedosD':t*d}
def me(P):t=ss(480,410,P[:,1]);return {'antebracoE':1-t,'maoE':t}
O=dict(base=dict(pai=None,p=[390,1010,0]),tronco=dict(pai='base',p=[390,1000,30]),peito=dict(pai='tronco',p=[390,740,30]),pescoco=dict(pai='peito',p=[365,390,40]),cabeca=dict(pai='pescoco',p=[400,310,70]),cotoD=dict(pai='tronco',p=[320,870,120]),antebracoD=dict(pai='cotoD',p=[330,875,120]),maoD=dict(pai='antebracoD',p=[690,812,140]),dedosD=dict(pai='maoD',p=[825,785,145]),cotoE=dict(pai='tronco',p=[720,640,60]),antebracoE=dict(pai='cotoE',p=[712,600,90]),maoE=dict(pai='antebracoE',p=[622,412,110]))
E1=.66
F,M=monta('marcos2',im,part,dict(tronco=[(290,250),(470,250),(600,420),(760,560),(700,640),(590,700),(600,1024),(200,1024),(180,600),(260,440)],maoD=[(330,800),(560,794),(560,892),(340,960)]),dict(cabeca=um('cabeca'),maoE=me,maoD=md,mangaD=mg,tronco=tr),
 dict(ordem=['tronco','cabeca','maoE','maoD','mangaD'],tronco=(0,(110,60)),cabeca=(40,(115,90)),maoE=(105,(26,18)),maoD=(110,(34,22)),mangaD=(112,(80,44))),O,
 [dict(p=[[458,198],[470,190],[486,189],[498,197],[490,206],[472,206]],pele=(478,214),cil=[[462,200],[478,207],[497,200]])],E1,(22,1200),(1024,1820),[25,52,37])
painel(F,M,'pm.jpg')
# ---------------- Helena aliviada, na mesma sala (reaproveita o cenario ja tracado)
im=cv2.imread('helena2.png');sala=[p for p in json.load(open('helena.json'))['pecas'] if p['n']=='fundo']
part=dict(cabeca=([(280,300),(340,150),(420,28),(520,4),(640,48),(702,180),(676,300),(642,398),(590,392),(572,360),(545,366),(510,356),(478,338),(456,326),(452,370),(410,396),(340,388),(288,330)],5),
 fone=([(694,548),(696,502),(730,400),(764,350),(862,360),(856,420),(836,450),(854,510),(836,590),(852,670),(846,700),(815,740),(780,735),(764,700),(770,640),(754,590)],6),
 maoD=([(300,955),(310,892),(350,860),(430,873),(560,893),(640,1000),(622,1020),(540,1012),(420,952)],6),
 punho=([(738,720),(766,686),(796,742),(842,712),(856,664),(892,740),(888,860),(800,912),(716,850)],0))
def tr2(P):
    x,y=P.T;a=ss(1010,840,y);b=ss(840,600,y);n=ss(440,380,y)*(x>440)*(x<585);e=ss(.35,1.,eixo(P,(260,480),(220,860)))*(x<330);d=ss(.3,1.,eixo(P,(660,470),(800,830)))*(x>650);f=1-np.maximum(e,d);return {'base':1-a*f,'tronco':a*(1-b)*f,'peito':a*b*(1-n)*f,'pescoco':a*b*n*f}
def pu(P):t=ss(850,700,P[:,1]);return {'base':1-.8*t,'antebracoD':.8*t}
def fo(P):t=ss(640,580,P[:,1]);return {'antebracoD':1-t,'maoD':t}
def cb(P):x,y=P.T;t=.7*ss(260,370,y)*np.maximum(x<440,x>620);return {'cabeca':1-t,'cabelo':t}
O=dict(base=dict(pai=None,p=[520,1010,0]),tronco=dict(pai='base',p=[520,1000,20]),peito=dict(pai='tronco',p=[520,720,20]),pescoco=dict(pai='peito',p=[510,440,25]),cabeca=dict(pai='pescoco',p=[510,360,45]),cabelo=dict(pai='cabeca',p=[490,260,45]),antebracoD=dict(pai='base',p=[810,820,110]),maoD=dict(pai='antebracoD',p=[800,610,125]),maoE=dict(pai='base',p=[430,910,70]))
F,M=monta('helena2',im,part,dict(tronco=[(330,380),(440,300),(600,300),(650,380),(760,600),(860,740),(800,900),(640,1024),(160,1024),(120,800)],fone=[(770,690),(850,690),(840,800),(775,800)]),dict(cabeca=cb,fone=fo,maoD=um('maoE'),punho=pu,tronco=tr2),
 dict(ordem=['tronco','cabeca','maoD','fone','punho'],tronco=(0,(110,60)),cabeca=(35,(115,95)),maoD=(70,(22,14)),fone=(118,(24,16)),punho=(138,(34,22))),O,
 [dict(p=[[528,222],[538,212],[556,210],[572,218],[564,229],[544,231]],pele=(548,205),cil=[[531,224],[550,231],[570,221]]),dict(p=[[610,222],[622,213],[636,215],[644,224],[632,231],[618,230]],pele=(628,207),cil=[[612,225],[628,232],[642,226]])],.90,(70,110),(1024,1024),[18,50,28],dict(balanco=[dict(x=[805,1022],y=[262,385],amp=2.2)]),sala)
painel(F,M,'ph.jpg')
