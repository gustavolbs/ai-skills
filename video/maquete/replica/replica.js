// Replica do template da Maquete (estudo interno, nunca publicar). filme(MQ) devolve t=>S.
// Medidas em "casas": a base tem 10 x 10. x para a direita, z para a camera, y para cima.
function filme(MQ){const{T,M,mat,bloco,cil,bola,predio,arvore,carro,sombra}=MQ;
const P=window.PARAM||{};if(window._S&&window._S.k==JSON.stringify({...P,cam:0}))return window._S.f(P);const s=MQ.palco({area:8,amb:P.amb??1.15,sol:P.sol??1.2});
const S=10,ASF='#4a4f63',VERDE='#5ccf3c';
// sol: vem de tras, pela direita (sombras caem para a frente e para a esquerda)
s.children.filter(x=>x.isDirectionalLight).forEach(l=>l.position.set(...(P.sol_dir||[9,16,-6])));
// base em camadas: grama, laranja, creme; e uma chapa azul por baixo, como a sombra da referencia
s.add(bloco(S,.42,S,VERDE,{y:-.42,r:.16}));
s.add(bloco(S*1.01,.2,S*1.01,'#e8862e',{y:-.62,r:.12}));
s.add(bloco(S*1.06,.38,S*1.06,'#fff2d8',{y:-1.0,r:.2}));
s.add(bloco(S*1.06,.08,S*1.06,'#2b8fd0',{y:-1.12,r:.04}));
// anel viario: quatro trechos de asfalto, faixa central branca
const b0=.45,lw=.95,R=S/2-b0-lw/2;
for(const[x,z,w,d]of[[0,-R,S-2*b0,lw],[0,R,S-2*b0,lw],[-R,0,lw,S-2*b0],[R,0,lw,S-2*b0]])s.add(bloco(w,.04,d,ASF,{x,z,y:0,r:.01}));
for(let u=-3.9;u<=3.9;u+=.65)for(const[x,z,rx]of[[u,-R,0],[u,R,0],[-R,u,1],[R,u,1]])if(Math.abs(u)<3.95)s.add(bloco(rx?.05:.26,.01,rx?.26:.05,'#ffffff',{x,z,y:.04,r:.003}));
// praca: disco com xadrez azul claro e branco
const xc=document.createElement('canvas');xc.width=xc.height=512;const g=xc.getContext('2d');const nx=P.xadrez??9;g.fillStyle='#eaf7ff';g.fillRect(0,0,512,512);g.fillStyle='#86c8f0';for(let i=0;i<nx;i++)for(let j=0;j<nx;j++)if((i+j)%2)g.fillRect(i*512/nx,j*512/nx,512/nx,512/nx);
const tx=new T.CanvasTexture(xc);tx.encoding=T.sRGBEncoding;const pr=new T.Mesh(new T.CircleGeometry(P.praca??3.4,64),new T.MeshStandardMaterial({map:tx,roughness:.5}));pr.rotation.x=-Math.PI/2;pr.position.set(.15,.02,.05);pr.receiveShadow=true;s.add(pr);
// tubo rosa em anel aberto, com aneis amarelos e brancos
const rt=P.rtubo??2.45,ab=P.abertura??.75,ini=Math.PI/2+ab/2,arc=Math.PI*2-ab,tb=new T.Group();tb.position.set(.15,P.tubo_y??1.0,-.05);
const tor=sombra(new T.Mesh(new T.TorusGeometry(rt,.17,24,160,arc),mat('#ff2f8f',{r:.45})));tor.rotation.x=-Math.PI/2;tor.rotation.z=ini;tb.add(tor);
for(let i=0;i<=13;i++){const a=ini+arc*i/13,an=sombra(new T.Mesh(new T.TorusGeometry(.34,.03,12,40),mat(i==0||i==13||i%4==0?'#ffd21f':'#ffffff',{r:.4})));an.position.set(Math.cos(a)*rt,0,-Math.sin(a)*rt);an.rotation.y=a;tb.add(an)}
for(let i=0;i<4;i++){const a=ini+arc*(i+.5)/4;tb.add(cil(.11,.11,P.tubo_y??1.0,'#fff3e6',{x:Math.cos(a)*rt*.93,z:-Math.sin(a)*rt*.93,y:-(P.tubo_y??1.0)}))}
s.add(tb);
// boneco de brinquedo parado na abertura do tubo, mirando a ponta esquerda com uma arma de brinquedo (frente = +z local)
const PELE='#f2b48c',bo=new T.Group(),cx=(w,h,d,cor,o)=>bo.add(bloco(w,h,d,cor,{r:Math.min(w,h,d)*.35,...o}));
for(const sx of[-1,1]){cx(.11,.06,.14,'#ffffff',{x:sx*.07,z:.02,y:0});cx(.1,.22,.1,'#2b3f7a',{x:sx*.07,y:.05})}
cx(.3,.3,.22,'#2f63d8',{y:.26});for(const sx of[-1,1])cx(.09,.1,.12,'#f4f1ea',{x:sx*.18,y:.44});
for(const sx of[-1,1])cx(.07,.07,.26,PELE,{x:sx*.1,y:.42,z:.15});
bo.add(bola(.2,PELE,{y:.76}));bo.add(bola(.215,'#e8231f',{y:.83,s:[1,.72,1]}));cx(.2,.03,.2,'#e8231f',{y:.8,z:.2});
cx(.08,.12,.22,'#ffc61a',{y:.38,z:.32});cx(.06,.12,.06,'#ffc61a',{y:.28,z:.26});
const cano=sombra(new T.Mesh(new T.CylinderGeometry(.045,.045,.22,20),mat('#3fd6e6',{r:.35})));cano.rotation.x=Math.PI/2;cano.position.set(0,.44,.52);bo.add(cano);
const bx=P.boneco||[.3,.02,2.8];bo.position.set(...bx);bo.scale.setScalar(P.boneco_s??1.6);s.add(bo);
// mira: a ponta do tubo com menor x (a da esquerda na tela)
s.updateMatrixWorld(true);const pontas=[0,13].map(i=>{const a=ini+arc*i/13;return new T.Vector3(Math.cos(a)*rt,0,-Math.sin(a)*rt).add(tb.position)});const alvo=pontas[0].x<pontas[1].x?pontas[0]:pontas[1];
bo.lookAt(alvo.x,bo.position.y,alvo.z);bo.rotation.y+=P.boneco_dry??0;
// predios: cor, tamanho, telhado
const telhado=(w,d,cor,x,y,z)=>{const m=sombra(new T.Mesh(new T.ConeGeometry(Math.hypot(w,d)/2*1.02,.55,4),mat(cor,{r:.5})));m.position.set(x,y+.27,z);m.rotation.y=Math.PI/4;m.scale.set(w/Math.hypot(w,d)*1.414,1,d/Math.hypot(w,d)*1.414);return m};
const ant=(x,y,z)=>{const g=new T.Group();g.add(cil(.025,.025,.28,'#f4f1ea',{x,y,z}));g.add(bola(.07,'#e8231f',{x,y:y+.3,z}));return g};
for(const[cor,w,h,d,x,z,tipo]of P.predios||[['#ff9f1c',1.25,1.55,1.25,-3.1,-3.3,'t'],['#ff2f8f',1.3,2.1,1.3,3.3,-2.9,'a'],['#19b9c8',1.55,.8,1.2,-2.9,3.35,'a'],['#f07f1a',1.2,1.0,1.2,3.1,.1,'a'],['#7a2ff0',1.3,1.05,1.3,3.0,3.3,'y']]){
 s.add(predio(w,h,d,cor,{x,z,cel:[.32,.4],jan:'#3a1f5c',teto:tipo=='y'?'#ffe61f':'#fff6ee'}));if(tipo=='t')s.add(telhado(w*1.05,d*1.05,'#ff3b3b',x,h+.12,z));if(tipo=='a')s.add(ant(x,h+.14,z))}
for(const[x,z,k]of P.arvores||[[-1.23,-3.43,1],[1.42,-3.08,.9],[-3.25,-1.19,.9],[3.6,-1.38,.9],[-3.0,1.93,.9],[-1.1,3.5,.9],[1.5,3.5,.9]])s.add(arvore({x,z,s:k,cor:'#2fc84a'}));
for(const[cor,x,z,ry]of P.carros||[['#2f6bff',-4.07,-2.3,Math.PI/2],['#ff2f2f',4.07,-4.2,-Math.PI/2],['#ffd21f',.63,4.07,0]])s.add(carro(cor,{x,z,ry,c:.7}));
// fundo: elipse alta, centro claro, cantos escurecem (medido nos pixels da referencia)
const fundoRef=(o,W,H)=>{o.save();o.translate(520,760);o.scale(1,2.2);const g=o.createRadialGradient(0,0,0,0,0,728);[[0,'#2afbfd'],[.43,'#2afbfd'],[.72,'#2fe8e7'],[.8,'#37d9d4'],[1,'#3bc9c0']].forEach(([k,c])=>g.addColorStop(k,c));o.fillStyle=g;o.fillRect(-1e4,-1e4,2e4,2e4);o.restore()};
// legendas e selos, medidos quadro a quadro na referencia (quadro = n, 30 fps, 1 = primeiro)
const FRASES=[[['Se',3],['você',8],['disparar',16]],[['uma',32],['bala',37],['dentro',48]],[['de',60],['um',63],['cano',66]],[['curvado',75],['apontado',92],['de',110]],[['volta',114],['pra',127],['você',133]],[['quase',153],['todo',164],['mundo',174]],[['acha',185],['que',195],['ela',199]],[['te',206]]];
const L=P.leg||{tam:62,y:1236,cx:543,traco:10,pop:1.13};
const legendaRef=(o,n)=>{const fr=FRASES.filter(f=>f[0][1]<=n).pop();if(!fr)return;o.save();o.font=`700 ${L.tam}px Lg`;o.textBaseline='middle';o.lineJoin='round';
 const esp=o.measureText(' ').width*.55,ws=fr.map(([w])=>o.measureText(w).width),tot=ws.reduce((a,b)=>a+b,0)+esp*(fr.length-1);let x=L.cx-tot/2;
 fr.forEach(([w,q],i)=>{if(q<=n){const k=n==q?L.pop:1;o.save();o.translate(x+ws[i]/2,L.y);o.scale(k,k);o.textAlign='center';o.strokeStyle='#0d0d14';o.lineWidth=L.traco;o.strokeText(w,0,0);o.fillStyle='#ffffff';o.fillText(w,0,0);o.restore()}x+=ws[i]+esp});o.restore()};
// selos: texto, de, ate, cor, centro x, centro y (funcao do quadro), largura, curva de escala [quadros desde o inicio, escala]
const SELOS=P.selos||[['CANO CURVO',66,100,'#ffd60a',664,n=>458,720,[[0,.45],[1,.72],[2,.9],[3,1],[4,1.08],[6,1.05],[9,1]]],
 ['180°',111,138,'#ff3fa0',880,n=>368,260,[[0,.54],[1,.77],[3,.98],[6,1]]],
 ['ACERTA?',156,210,'#ffffff',780,n=>2*(264-(n-162)*1.08),508,[[0,.5],[1,.75],[2,.95],[3,1.02],[5,1.06],[6,1.02],[12,1]]]];
const curva=(c,x)=>{if(x<=c[0][0])return c[0][1];for(let i=1;i<c.length;i++)if(x<=c[i][0]){const[a,b]=[c[i-1],c[i]];return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])}return c[c.length-1][1]};
const seloRef=(o,n)=>SELOS.forEach(([tx,de,ate,cor,cx,cy,lg,cv])=>{if(n<de||n>ate)return;o.save();o.font='800 100px Lg';const k=lg/o.measureText(tx).width*curva(cv,n-de);
 o.translate(cx,cy(n));o.rotate(-.07);o.scale(k,k);o.transform(1,0,-.2,1,0,0);o.textAlign='center';o.textBaseline='middle';o.lineJoin='round';
 o.fillStyle='#1b1030';o.fillText(tx,3,7);o.strokeStyle='#1b1030';o.lineWidth=14;o.strokeText(tx,0,0);o.fillStyle=cor;o.fillText(tx,0,0);o.restore()});
// a cena fica em cache: so a camera muda entre chamadas (ajusta.py)
const mk=P=>{const C=P.cam||{az:22,el:37,d:52.1,a:[.08,-2.27,0],f:22};
return t=>({extra:(o)=>{const n=Math.round(t*30)+1;seloRef(o,n);legendaRef(o,n)},cena:s,fundo:P.fundo||fundoRef,cam:{...(()=>{const A=C.az*Math.PI/180,E=C.el*Math.PI/180;return{p:[C.a[0]+C.d*Math.sin(A)*Math.cos(E),C.a[1]+C.d*Math.sin(E),C.a[2]+C.d*Math.cos(A)*Math.cos(E)],a:C.a}})(),f:C.f}})};window._S={k:JSON.stringify({...P,cam:0}),f:mk};return mk(P)}
