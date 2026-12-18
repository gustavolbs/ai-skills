// "A pizzaria que pagou o conserto da rua" (Urbanify), falas 5, 6 e 8, montado pela logica de ../../TEMPLATE.md.
// Roteiro: conteudo/gestao-de-conteudo/exemplos/urbanify-pizzaria.md.
// Variaveis desta peca: o que cresce = casas e predios; ponto focal = buraco na rua com pino;
// familia neutra = cinza-azulado; destaque = laranja; 2 cartoes (um conta, outro aparece pronto).
// Tempos da fala estimados (sem voz ainda): trocar pelos tempos de video/transcricao quando houver audio.
function filme(MQ){const{T,M,mat,bloco,cil,bola,pino,palco,geoR}=MQ;
const N=15,F=[2,0],AC='#ff5a1f',TXT='#15181e';
const s=palco({area:13,amb:.8,sol:1.65});
// tabuleiro: casas da grade soltas sobre a base (o vao entre elas desenha a grade)
s.add(bloco(N+.3,1.06,N+.3,'#7d8796',{y:-1.1,r:.12}));
const gT=geoR(.94,.12,.94,.04,3),mT=mat('#c9d0da'),mR=mat('#9ea9b8');
for(let i=0;i<N;i++)for(let j=0;j<N;j++){const x=i-7,z=j-7;if(x==F[0]&&z==F[1])continue;const m=new T.Mesh(gT,x==0||z==0?mR:mT);m.position.set(x,-.05,z);m.receiveShadow=true;s.add(m)}
// ponto focal: buraco na rua e pino de destaque
s.add(bloco(.94,.04,.94,'#1a1e26',{x:F[0],y:-.05,z:F[1],r:.02}));
const PI=pino(AC,{x:F[0],z:F[1],s:.75});s.add(PI);
// sombra do tabuleiro no fundo
const chao=new T.Mesh(new T.PlaneGeometry(90,90),new T.ShadowMaterial({opacity:.1}));chao.rotation.x=-Math.PI/2;chao.position.y=-5;chao.receiveShadow=true;s.add(chao);
// o que cresce: casas (nascem com a contagem) e predios (sobem depois, devagar)
M.semente(11);const R=M.R,gC=geoR(1,1,1,.08,5),gTe=new T.CylinderGeometry(.5,.5,1,3,1,false,Math.PI/2);
const mP=mat('#f5f7fa'),mTe=mat('#a9b3c1'),mPr=mat('#eef1f5'),PEC=[];
const cresce=(o,tb,dur)=>{PEC.push({o,tb,dur});o.scale.y=0;o.visible=false;s.add(o)};
const casa=(x,z)=>{const g=new T.Group(),w=.55+R()*.25,d=.5+R()*.2,h=.4+R()*.25,p=new T.Mesh(gC,mP),t=new T.Mesh(gTe,mTe);
 p.scale.set(w,h,d);p.position.y=h/2;t.scale.set(d*1.15,w*1.08,d*1.15);t.rotation.z=Math.PI/2;t.position.y=h+d*.29;[p,t].forEach(m=>{m.castShadow=m.receiveShadow=true;g.add(m)});
 g.position.set(x+(R()-.5)*.12,0,z+(R()-.5)*.12);g.rotation.y=R()<.5?0:Math.PI/2;return g};
const predio=(x,z)=>{const g=new T.Group(),w=.7+R()*.15,h=1.6+R()*1.9,p=new T.Mesh(gC,mPr),c=new T.Mesh(gC,mTe);p.scale.set(w,h,w);p.position.y=h/2;c.scale.set(w*.4,.22,w*.4);c.position.y=h+.11;
 [p,c].forEach(m=>{m.castShadow=m.receiveShadow=true;g.add(m)});g.position.set(x,0,z);return g};
const CART=[[-6,-3],[5.5,-5.5]];// lugares dos cartoes: sem casa embaixo
const vaga=(x,z)=>x!=0&&z!=0&&Math.hypot(x-F[0],z-F[1])>2.3&&!CART.some(([a,b])=>Math.abs(a-x)<1&&Math.abs(b-z)<1);
const conta=u=>1-Math.pow(1-u,3.3);// 90% do valor na metade do tempo
const C0=1.0,C1=1.75;// contagem do cartao 1 (chega ao valor na fala "137")
for(let i=0;i<N;i++)for(let j=0;j<N;j++){const x=i-7,z=j-7;if(!vaga(x,z)||R()>.8)continue;
 if((x<0||z<-2)&&R()<.22)cresce(predio(x,z),2.4+R()*7.6,1.3);
 else if(z<=-6&&R()<.5)cresce(casa(x,z),-1,.35);
 else cresce(casa(x,z),C0+(C1-C0)*(1-Math.pow(1-R(),1/3.3)),.35)}
// vida: nuvens pequenas nas bordas
const NUV=[[-9,4.5,1],[8.5,5.5,-7],[-3,6,-10]].map(([x,y,z])=>{const g=new T.Group();[[0,0,.55],[.5,.1,.42],[-.45,-.05,.38]].forEach(([a,b,r])=>g.add(bola(r,'#ffffff',{x:a,y:b,s:[1,.7,1]})));g.position.set(x,y,z);s.add(g);return g});
// cartoes de dado plantados numa haste; texto desenhado a cada quadro
const cartao=(x,z,h,rot,sub,un)=>{const c=document.createElement('canvas');c.width=640;c.height=470;const tx=new T.CanvasTexture(c);tx.encoding=T.sRGBEncoding;tx.anisotropy=8;
 const g=new T.Group();g.add(cil(.035,.035,h,AC));const pl=new T.Mesh(new T.PlaneGeometry(3.6,2.64),new T.MeshBasicMaterial({map:tx}));pl.position.y=h+1.32;g.add(pl);
 g.add(bloco(3.66,2.7,.06,'#e3e7ed',{y:h+1.32,z:-.1,base:false,r:.02}));g.position.set(x,0,z);g.rotation.y=.72;g.visible=false;s.add(g);return{g,c,tx,rot,sub,un}};
const desenha=(k,val,fr)=>{const x=k.c.getContext('2d');x.fillStyle='#ffffff';x.fillRect(0,0,640,470);x.fillStyle=AC;x.fillRect(0,0,22,470);
 x.textBaseline='top';x.fillStyle=TXT;x.font='700 46px Lg';x.fillText(k.rot,58,42);x.fillStyle='#8b929d';x.font='700 26px Lg';x.fillText(k.sub,58,100);
 for(let i=0;i<9;i++){const h=(16+i*11)*Math.max(0,Math.min(1,fr*9-i));x.fillStyle=AC;x.fillRect(440+i*19,150-h,12,h)}
 x.textBaseline='alphabetic';x.font='700 190px Lg';x.fillStyle=TXT;x.fillText(val,50,420);const w=x.measureText(val).width;x.font='700 50px Lg';x.fillStyle=AC;x.fillText(k.un,50+w+18,412);k.tx.needsUpdate=true};
const K1=cartao(...CART[0],3.2,'INDICAÇÕES','CAMPANHA DE 2018','MIL'),K2=cartao(...CART[1],3.6,'CIDADES','ESCOLHIDAS','POR ESTADO');
// ---- tempo (segundos) ----
const ss=x=>x<=0?0:x>=1?1:x*x*(3-2*x),back=u=>u<=0?0:u>=1?1:1+2.4*Math.pow(u-1,3)+1.4*Math.pow(u-1,2);
const MOLA=[[0,.45],[1,.72],[2,.9],[3,1],[4,1.08],[6,1.05],[9,1]];
const mola=x=>{if(x<=0)return 0;for(let i=1;i<MOLA.length;i++)if(x<=MOLA[i][0]){const[a,b]=[MOLA[i-1],MOLA[i]];return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])}return 1};
// camera: giro e aproximacao continuos; um avanco rapido (0,28 s) a cada cartao novo e no fim
const AV=[[5.2,.72,[3.2,0,-3.2]],[7.2,.85,[F[0],0,F[1]]]];
const camera=t=>{let d=200*Math.exp(-.03*t),a=[0,0,0];for(const[tp,k,al]of AV){const u=ss((t-tp)/.28);d*=1+(k-1)*u;a=a.map((v,i)=>v+(al[i]-v)*u)}
 const az=(32+1.7*t)*Math.PI/180,el=34*Math.PI/180,A=[a[0],a[1]-.018*d,a[2]];// alvo abaixo do tabuleiro: ele sobe para a faixa de cima
 return{p:[A[0]+d*Math.sin(az)*Math.cos(el),A[1]+d*Math.sin(el),A[2]+d*Math.cos(az)*Math.cos(el)],a:A,f:9}};
// fala: [palavra, inicio, destaque]; frases de 1 a 3 palavras; o numero entra com o valor final
const FRASES=[[['CHEGARAM',.2],['137',1.75,1],['MIL',1.95,1]],[['INDICAÇÕES',2.2,1]],[['FOI',3.1],['TANTA',3.3],['GENTE',3.55]],[['MUDARAM',4.1],['O',4.45],['PLANO',4.55]],
 [['UMA',5.3,1],['CIDADE',5.5]],[['EM',5.95],['CADA',6.1],['ESTADO',6.35]],[['SE',7.3],['FOSSEM',7.45],['CONSERTAR',7.8]],[['UMA',8.3],['RUA',8.45,1],['SÓ',8.7]],
 [['NA',9.0],['SUA',9.1],['CIDADE,',9.3]],[['QUAL',9.9],['SERIA?',10.15]]];
const legenda=(o,t)=>{const fr=FRASES.filter(f=>f[0][1]<=t).pop();if(!fr)return;o.save();o.font='700 66px Lg';o.textBaseline='middle';
 const esp=24,ws=fr.map(([w])=>o.measureText(w).width),tot=ws.reduce((a,b)=>a+b,0)+esp*(fr.length-1);let x=540-tot/2;
 fr.forEach(([w,q,d],i)=>{if(q<=t){const k=t-q<1/30?1.1:1;o.save();o.translate(x+ws[i]/2,1400);o.scale(k,k);o.textAlign='center';o.fillStyle=d?AC:TXT;o.fillText(w,0,0);o.restore()}x+=ws[i]+esp});o.restore()};
const fundo=o=>{const g=o.createRadialGradient(540,700,100,540,800,1300);g.addColorStop(0,'#eceff3');g.addColorStop(1,'#cfd6df');o.fillStyle=g;o.fillRect(0,0,1080,1920)};// fundo da mesma familia neutra
return t=>{
 PEC.forEach(({o,tb,dur})=>{const g=back((t-tb)/dur);o.visible=g>.001;o.scale.y=Math.max(g,.001)});
 NUV.forEach((g,i)=>g.position.x=[-9,8.5,-3][i]+.18*t*(i%2?-1:1));
 PI.position.y=.06*Math.sin(t*3.2);
 // cartao 1: entra em 0,6 s, conta de 1,0 a 1,75 s; sai pela borda no avanco de 5,2 s
 K1.g.visible=t>=.6&&t<5.6;K1.g.scale.setScalar(Math.max(mola((t-.6)*30),.001));const u=Math.max(0,Math.min(1,(t-C0)/(C1-C0)));desenha(K1,String(Math.round(137*conta(u))),conta(u));
 // cartao 2: numero pequeno, aparece pronto na palavra "uma"; sai pela borda no avanco de 7,2 s
 K2.g.visible=t>=5.3&&t<7.6;K2.g.scale.setScalar(Math.max(mola((t-5.3)*30),.001));desenha(K2,'1',1);
 return{cena:s,cam:camera(t),fundo,extra:o=>legenda(o,t)}}}
