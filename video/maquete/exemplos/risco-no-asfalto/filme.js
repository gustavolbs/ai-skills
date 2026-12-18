// "O risco no asfalto" (Urbanify), primeiros 10 s, montado pela logica de ../../TEMPLATE.md.
// Roteiro: conteudo/gestao-de-conteudo/exemplos/urbanify-risco-no-asfalto.md (falas 1, 2 e o comeco da 3).
// Variaveis desta peca: rua de bairro, dia que vira chuva, carros, peca-heroi = o risco, protagonista = morador com celular.
// Tempos da fala estimados (sem voz ainda): trocar pelos tempos de video/transcricao quando houver audio.
function filme(MQ){const{T,M,mat,bloco,boneco,predio,arvore,carro,palco}=MQ;
const ASF='#3b4157',CAL='#e3e7f1',GRAMA='#6cc96b',TERRA='#e58a4e',CREME='#f6e7c8',RISCO=[1.6,-.45];
const s=palco({area:9});
// base em camadas e quadra (mesma montagem das cenas paradas aprovadas)
const base=(w,y0,y1,cor,r)=>s.add(bloco(w,y1-y0,12,cor,{y:y0,r}));
base(12.4,-1.45,-1.12,CREME,.14);base(12,-1.15,-.22,TERRA,.12);base(12,-.25,0,GRAMA,.1);
s.add(bloco(12,.04,2.6,ASF,{y:-.02,r:.01}));s.add(bloco(12,.1,.6,CAL,{y:0,z:-1.6,r:.04}));s.add(bloco(12,.1,.6,CAL,{y:0,z:1.6,r:.04}));
for(let x=-5.5;x<6;x+=1.1)s.add(bloco(.55,.012,.09,'#ffffff',{x,y:.02,r:.004}));
s.add(bloco(2.2,.04,12,ASF,{x:-3.2,y:-.02,r:.01}));for(let z=-5.5;z<6;z+=1.1)if(Math.abs(z)>1.4)s.add(bloco(.09,.012,.55,'#ffffff',{x:-3.2,y:.02,z,r:.004}));
s.add(predio(1.5,3.4,1.6,'#ff7a8a',{x:-5.2,z:-4.6}));s.add(predio(1.8,2.2,1.6,'#ffb347',{x:-1.2,z:-3.2}));s.add(predio(1.4,4.2,1.4,'#8a7cf0',{x:1.4,z:-4.4}));
s.add(predio(1.9,2.6,1.6,'#f4f1ea',{x:4.3,z:-3.3,jan:'#4a6fd8'}));s.add(predio(1.3,1.6,1.2,'#5cc8e0',{x:-1.6,z:-5.3}));
s.add(predio(1.6,1.7,1.5,'#ffd23f',{x:-5.1,z:3.6}));s.add(predio(2,2.4,1.6,'#5cc8e0',{x:-1.0,z:3.7}));// sem predio na quina da frente: a camera passa por ali (regra 7)

[[-.1,-2.4],[3,-2.4],[-5.6,-2.5],[2.8,-5.4],[5.4,-5.2],[-2.6,2.7],[1.1,4.8],[-5.4,5.3]].forEach(([x,z],i)=>s.add(arvore({x,z,s:i%2?.9:1.05,cor:i%3?'#4fbf5a':'#3fae55'})));
// peca-heroi: o risco, exagerado na escala de brinquedo (atravessa a faixa) e a unica coisa preta da rua
const risco=new T.Group(),RP=[[-.75,.06],[-.5,-.06],[-.25,.08],[0,-.07],[.22,.05],[.45,-.08],[.7,.03]];
for(let i=0;i<RP.length-1;i++){const[a,b]=[RP[i],RP[i+1]],L=Math.hypot(b[0]-a[0],b[1]-a[1]),m=new T.Mesh(new T.BoxGeometry(L+.02,.004,.045),mat('#0d0f19'));m.position.set(RISCO[0]+(a[0]+b[0])/2,.021,RISCO[1]+(a[1]+b[1])/2);m.rotation.y=-Math.atan2(b[1]-a[1],b[0]-a[0]);risco.add(m)}
s.add(risco);
// agua entrando no risco: faixa azul que cresce ao longo dele
const agua=new T.Group();risco.children.forEach(m=>{const w=m.clone();w.material=mat('#4fb6ff',{r:.2});w.position.y=.024;w.scale.set(1,1,.7);agua.add(w)});agua.visible=false;s.add(agua);
// protagonista: morador na calcada, olhando o celular (ninguem nota)
const p=boneco({camisa:'#2bb3a3',calca:'#2f3a66',pele:M.PELE.media,cabelo:'#2c1b13',barba:1});p.scale.setScalar(.62);p.position.set(RISCO[0]+.9,.1,-1.6);p.rotation.y=-.4;
const cel=bloco(.085,.17,.02,'#151a2e',{base:false,r:.012});cel.rotation.set(.12,0,Math.PI);cel.position.y=-.1;p.J.maD.add(cel);p.pose({brD:1.25,coD:1.35,abD:.1,cy:.25,cx:.35});s.add(p);
// carros: o da fala 1 passa a roda no risco; na fala 2 o transito vira um fluxo acelerado
const C1=carro('#ff5a5f',{z:-.85,c:1.3,ry:Math.PI});s.add(C1);
const FLUXO=[['#ffd23f',.8,1,0],['#5cc8e0',-.6,-1,.3],['#8a7cf0',.8,1,.55],['#ff9f1c',-.6,-1,.75],['#2fbf71',.8,1,.15],['#f4f1ea',-.6,-1,.9]].map(([cor,z,dir,fase])=>{const c=carro(cor,{z,ry:dir>0?0:Math.PI});c.visible=false;s.add(c);return{c,dir,fase}});
// chuva: gotas finas sobre o tabuleiro
M.semente(7);const gotas=[];for(let i=0;i<420;i++){const g=new T.Mesh(new T.BoxGeometry(.018,.34,.018),new T.MeshBasicMaterial({color:new T.Color('#dff1ff'),transparent:true,opacity:.75}));g.userData={x:(M.R()-.5)*12,z:(M.R()-.5)*12,f:M.R()*6};g.visible=false;gotas.push(g);s.add(g)}
const luzes=s.children.filter(l=>l.isLight).map(l=>[l,l.intensity]);
// ---- tempo (segundos) ----
const ease=x=>x<=0?0:x>=1?1:x*x*(3-2*x),faixa=(t,a,b)=>ease((t-a)/(b-a));
// camera: chaves por Catmull-Rom (nunca para); distancia em log
const CAM=[[0,20,40,46,[0,-2.6,0]],[1.5,38,30,9,[1.7,0,-.45]],[4.2,58,26,7,[1.6,0,-.45]],[7.4,88,46,40,[.4,-2.4,0]],[10,70,32,13,[1.6,-.3,-.5]]];
const cr=(p0,p1,p2,p3,u)=>.5*(2*p1+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u*u*u);
const vet=k=>[k[1],k[2],Math.log(k[3]),...k[4]];
const camera=t=>{let i=0;while(i<CAM.length-2&&t>CAM[i+1][0])i++;const u=Math.min(1,Math.max(0,(t-CAM[i][0])/(CAM[i+1][0]-CAM[i][0])));
 const q=[CAM[Math.max(0,i-1)],CAM[i],CAM[i+1],CAM[Math.min(CAM.length-1,i+2)]].map(vet),v=q[1].map((_,j)=>cr(q[0][j],q[1][j],q[2][j],q[3][j],u));
 const A=v[0]*Math.PI/180,E=v[1]*Math.PI/180,d=Math.exp(v[2]),a=v.slice(3);return{p:[a[0]+d*Math.sin(A)*Math.cos(E),a[1]+d*Math.sin(E),a[2]+d*Math.cos(A)*Math.cos(E)],a,f:22}};
// fala: [palavra, inicio em s]; frases de 1 a 3 palavras
const FRASES=[[['Esse',.3],['risco',.55]],[['no',.95],['asfalto',1.1]],[['já',1.65],['é',1.85]],[['um',1.95],['buraco.',2.1]],[['Só',3],['não',3.2]],[['parece',3.45],['ainda.',3.85]],
 [['Passa',4.7],['carro',5]],[['aqui',5.4],['o',5.65],['dia',5.75]],[['inteiro',5.95]],[['e',6.55],['ninguém',6.7],['nota.',7.1]],[['Aí',8.1],['chove.',8.3]]];
const legenda=(o,t)=>{const fr=FRASES.filter(f=>f[0][1]<=t).pop();if(!fr)return;o.save();o.font='700 62px Lg';o.textBaseline='middle';o.lineJoin='round';
 const esp=o.measureText(' ').width*.55,ws=fr.map(([w])=>o.measureText(w).width),tot=ws.reduce((a,b)=>a+b,0)+esp*(fr.length-1);let x=540-tot/2;
 fr.forEach(([w,q],i)=>{if(q<=t){const k=t-q<1/30?1.13:1;o.save();o.translate(x+ws[i]/2,1236);o.scale(k,k);o.textAlign='center';o.strokeStyle='#0d0d14';o.lineWidth=10;o.strokeText(w,0,0);o.fillStyle='#ffffff';o.fillText(w,0,0);o.restore()}x+=ws[i]+esp});o.restore()};
// selos: cor por funcao (amarelo = nome da coisa, branco = constatacao); entram com mola, saem seco
const SELOS=[['RISCO',.55,2.3,'#ffd60a',540,640,420],['NINGUÉM NOTA',6.7,8,'#ffffff',540,420,640],['ÁGUA',8.8,10,'#7fd0ff',540,640,380]];
const MOLA=[[0,.45],[1,.72],[2,.9],[3,1],[4,1.08],[6,1.05],[9,1]];
const mola=x=>{if(x<=0)return MOLA[0][1];for(let i=1;i<MOLA.length;i++)if(x<=MOLA[i][0]){const[a,b]=[MOLA[i-1],MOLA[i]];return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])}return 1};
const selos=(o,t)=>SELOS.forEach(([tx,de,ate,cor,cx,cy,lg])=>{if(t<de||t>ate)return;o.save();o.font='800 100px Lg';const k=lg/o.measureText(tx).width*mola((t-de)*30);
 o.translate(cx,cy);o.rotate(-.07);o.scale(k,k);o.transform(1,0,-.2,1,0,0);o.textAlign='center';o.textBaseline='middle';o.lineJoin='round';
 o.fillStyle='#1b1030';o.fillText(tx,3,7);o.strokeStyle='#1b1030';o.lineWidth=14;o.strokeText(tx,0,0);o.fillStyle=cor;o.fillText(tx,0,0);o.restore()});
const mix=(a,b,k)=>{const h=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)),A=h(a),B=h(b);return'rgb('+A.map((v,i)=>Math.round(v+(B[i]-v)*k)).join(',')+')'};
return t=>{
 // carro 1, na mao de tras: a roda cruza o risco em ~1,9 s sem esconder o risco ("ja e um buraco")
 C1.position.x=4-(t-1.2)*3.4;C1.visible=t<4.4&&Math.abs(C1.position.x)<5.6;
 // fluxo da fala 2: carros rapidos nas duas maos, so dentro do tabuleiro
 // cada carro entra pela borda (nada surge no meio do quadro)
 FLUXO.forEach(({c,dir,fase})=>{const u=(t-4.3)*7-fase*12,x=(u%12)-6;c.position.x=dir*x;c.visible=u>=0&&t<8.6&&Math.abs(x)<5.5});
 // chuva a partir de "Ai chove"
 const ch=faixa(t,8.1,8.7);gotas.forEach((g,i)=>{const u=g.userData;g.visible=i<ch*gotas.length;g.position.set(u.x,6-((t*9+u.f)%6.2),u.z)});
 luzes.forEach(([l,i0])=>l.intensity=i0*(1-.35*ch));
 agua.visible=t>8.6;const ag=faixa(t,8.6,9.8);agua.children.forEach((m,i)=>m.visible=i<ag*agua.children.length);
 return{cena:s,cam:camera(t),fundo:[mix('#c9d6f7','#9aa5c2',ch),mix('#8fa6e8','#5f6c8f',ch)],extra:o=>{selos(o,t);legenda(o,t)}}}}
