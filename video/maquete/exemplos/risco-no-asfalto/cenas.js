// "O risco no asfalto" (Urbanify): quadros-chave parados da Maquete. Roteiro: conteudo/gestao-de-conteudo/exemplos/urbanify-risco-no-asfalto.md
function cenas(MQ){const{T,M,mat,bloco,cil,bola,boneco,predio,arvore,carro,caminhao,pino,palco}=MQ;
const ASF='#3b4157',CAL='#e3e7f1',GRAMA='#6cc96b',TERRA='#e58a4e',CREME='#f6e7c8',RISCO=[1.6,.5];
// face do corte: camadas da rua desenhadas numa placa (asfalto, base de brita, terra)
const corteFace=(agua,vazio)=>{const w=12,h=1.47,k=200,c=document.createElement('canvas');c.width=w*k;c.height=h*k;const x=c.getContext('2d'),Y=y=>(.02-y)*k,X=v=>(v+6)*k;
 const faixa=(a,b,cor)=>{x.fillStyle=cor;x.fillRect(0,Y(a),c.width,Y(b)-Y(a))};faixa(.02,-.25,ASF);faixa(-.25,-.8,'#c9b48f');faixa(-.8,-1.15,TERRA);faixa(-1.15,-1.45,CREME);
 M.semente(4);for(let i=0;i<1400;i++){const px=M.R()*c.width,py=Y(-.27)+M.R()*(Y(-.78)-Y(-.27));x.fillStyle=['#a8916c','#b9a37f','#8f7a58'][i%3];x.beginPath();x.ellipse(px,py,4+M.R()*9,3+M.R()*6,M.R()*3,0,7);x.fill()}
 x.fillStyle='rgba(0,0,0,.18)';x.fillRect(0,Y(-.25)-3,c.width,6);
 const cx=X(RISCO[0]);if(vazio){x.fillStyle='#10131f';x.beginPath();x.ellipse(cx,Y(-.43),k*.7,k*.17,0,0,7);x.fill()}
 if(agua){x.strokeStyle='#4fb6ff';x.lineCap='round';x.lineWidth=k*.05;x.beginPath();x.moveTo(cx,Y(.02));x.lineTo(cx+k*.03,Y(-.12));x.lineTo(cx-k*.02,Y(-.27));x.stroke();
  x.fillStyle='rgba(79,182,255,.85)';x.beginPath();x.ellipse(cx,Y(-.36),k*.55,k*.1,0,0,7);x.fill();for(const[dx,dy]of[[-.35,-.5],[.2,-.58],[.45,-.46],[-.1,-.66]]){x.beginPath();x.ellipse(cx+dx*k,Y(dy),k*.06,k*.09,0,0,7);x.fill()}}
 const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;t.anisotropy=8;const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshStandardMaterial({map:t,roughness:.8}));m.position.set(0,.02-h/2,.501);m.receiveShadow=true;return m};
const risco=()=>{const g=new T.Group(),P=[[-.45,.05],[-.3,-.04],[-.12,.06],[.05,-.05],[.2,.04],[.34,-.06],[.48,.02]];for(let i=0;i<P.length-1;i++){const[a,b]=[P[i],P[i+1]],L=Math.hypot(b[0]-a[0],b[1]-a[1]),m=new T.Mesh(new T.BoxGeometry(L+.015,.003,.022),mat('#0d0f19'));m.position.set(RISCO[0]+(a[0]+b[0])/2,.021,RISCO[1]+(a[1]+b[1])/2);m.rotation.y=-Math.atan2(b[1]-a[1],b[0]-a[0]);g.add(m)}return g};
const buraco=()=>{const g=new T.Group(),f=new T.Mesh(new T.CylinderGeometry(.62,.5,.04,40),mat('#0c0f1c'));f.scale.z=.8;f.position.set(RISCO[0],.012,RISCO[1]);g.add(f);M.semente(9);for(let i=0;i<9;i++){const a=i/9*6.28,b=bloco(.16,.06,.12,'#4a5068',{x:RISCO[0]+Math.cos(a)*.66,z:RISCO[1]+Math.sin(a)*.53,ry:a,r:.02});b.rotation.z=(M.R()-.5)*.5;g.add(b)}return g};
// a maquete inteira; corte=true tira tudo que fica na frente do risco
function maquete(o={}){const s=palco({area:9}),C=o.corte,zf=C?.5:6;
 const base=(w,y0,y1,cor,r)=>{const d=C?6+.5:12,zc=C?(-6+.5)/2:0;s.add(bloco(w,y1-y0,d,cor,{y:y0,z:zc,r}))};
 base(12.4,-1.45,-1.12,CREME,.14);base(12,-1.15,-.22,TERRA,.12);base(12,-.25,0,GRAMA,.1);
 if(C)s.add(corteFace(o.agua,o.vazio));
 const z0=-1.3,z1=C?.5:1.3;s.add(bloco(12,.04,z1-z0,ASF,{y:-.02,z:(z0+z1)/2,r:.01}));
 s.add(bloco(12,.1,.6,CAL,{y:0,z:-1.6,r:.04}));if(!C)s.add(bloco(12,.1,.6,CAL,{y:0,z:1.6,r:.04}));
 for(let x=-5.5;x<6;x+=1.1)s.add(bloco(.55,.012,.09,'#ffffff',{x,y:.02,z:C?-.02:0,r:.004}));
 // rua transversal
 const zz0=-6,zz1=C?-1.3:6;s.add(bloco(2.2,.04,zz1-zz0,ASF,{x:-3.2,y:-.02,z:(zz0+zz1)/2,r:.01}));for(let z=-5.5;z<zz1;z+=1.1)if(Math.abs(z)>1.4)s.add(bloco(.09,.012,.55,'#ffffff',{x:-3.2,y:.02,z,r:.004}));
 // fundo da quadra
 s.add(predio(1.5,3.4,1.6,'#ff7a8a',{x:-5.2,z:-4.6}));s.add(predio(1.8,2.2,1.6,'#ffb347',{x:-1.2,z:-3.2}));s.add(predio(1.4,4.2,1.4,'#8a7cf0',{x:1.4,z:-4.4}));
 s.add(predio(1.9,2.6,1.6,'#f4f1ea',{x:4.3,z:-3.3,jan:'#4a6fd8'}));s.add(predio(1.3,1.6,1.2,'#5cc8e0',{x:-1.6,z:-5.3}));
 [[-.1,-2.4],[3,-2.4],[-5.6,-2.5],[2.8,-5.4],[5.4,-5.2]].forEach(([x,z],i)=>s.add(arvore({x,z,s:i%2?.9:1.05,cor:i%3?'#4fbf5a':'#3fae55'})));
 if(!C){s.add(predio(1.6,1.7,1.5,'#ffd23f',{x:-5.1,z:3.6}));s.add(predio(2,2.4,1.6,'#5cc8e0',{x:-1.0,z:3.7}));s.add(predio(1.4,1.5,1.4,'#ff7a8a',{x:4.6,z:4.4}));
  [[-2.6,2.7],[3.2,2.6],[1.1,4.8],[4.7,2.5],[-5.4,5.3]].forEach(([x,z],i)=>s.add(arvore({x,z,s:i%2?.85:1,cor:i%2?'#4fbf5a':'#3fae55'})))}
 if(o.risco!==false&&!o.buraco&&!o.remendo)s.add(risco());if(o.buraco)s.add(buraco());
 if(o.remendo)s.add(bloco(1.5,.045,1.15,'#4b5270',{x:RISCO[0],y:-.019,z:RISCO[1],r:.015}));
 return s}
const pes=o=>{const p=boneco({camisa:'#2bb3a3',calca:'#2f3a66',pele:M.PELE.media,cabelo:'#2c1b13',barba:1,...o});p.scale.setScalar(.62);return p};
const celular=()=>{const c=bloco(.085,.17,.02,'#151a2e',{base:false,r:.012});c.rotation.set(.12,0,Math.PI);c.position.y=-.1;return c};
const V=(az,el,d,a=[0,0,0])=>{const A=az*Math.PI/180,E=el*Math.PI/180;return{p:[a[0]+d*Math.sin(A)*Math.cos(E),a[1]+d*Math.sin(E),a[2]+d*Math.cos(A)*Math.cos(E)],a}};
// tira da cena o que fica colado na camera (arvore, predio) num close
const limpa=(s,p,r=1.6)=>s.children.slice().forEach(o=>{if(!o.isLight&&Math.hypot(o.position.x-p[0],o.position.z-p[2])<r)s.remove(o)});
const K=[];
// 1. bem de perto: o risco, e uma roda passa por cima
{const s=maquete();s.add(carro('#ff5a5f',{x:RISCO[0]-.55,z:RISCO[1]-.43,c:1.5}));const cm={...V(40,30,4.4,[RISCO[0]+.05,.1,RISCO[1]+.1]),f:26};limpa(s,cm.p);K.push({cena:s,cam:cm,legenda:'Esse risco no asfalto já é um buraco.',etiquetas:[['RISCO',330,1110]]})}
// 2. a camera sobe: a rua em miniatura, carros passando
{const s=maquete();s.add(carro('#ff5a5f',{x:-.4,z:.6}));s.add(carro('#ffd23f',{x:3.8,z:-.6,ry:Math.PI}));s.add(carro('#5cc8e0',{x:-3.2,z:3.8,ry:Math.PI/2}));
 K.push({cena:s,cam:{...V(32,38,74,[0,-4.4,0]),f:22},legenda:'Passa carro aqui o dia inteiro e ninguém nota.'})}
// 3. a maquete abre de lado: a agua entra pelo risco e desce para a base
{const s=maquete({corte:1,agua:1});K.push({cena:s,cam:{...V(16,14,15,[RISCO[0],-.9,.5]),f:22},legenda:'A água entra pelo risco e vai parar embaixo da rua.',etiquetas:[['ÁGUA',300,470,{cor:'#7fd0ff'}]]})}
// 4. a base amoleceu; passa um caminhao e o asfalto cede
{const s=maquete({buraco:1}),c=caminhao('#ffb347',{x:RISCO[0]+1.65,z:RISCO[1]-.05});c.rotation.z=.05;c.position.y=-.03;s.add(c);K.push({cena:s,cam:{...V(22,42,30,[RISCO[0],-.7,.3]),f:22},legenda:'Até que passa um caminhão.'})}
// 5. quem passa tira uma foto e marca o lugar: nasce o pino
{const s=maquete({buraco:1}),p=pes();p.position.set(RISCO[0]+.75,.1,-1.6);p.rotation.y=-.5;p.J.maD.add(celular());p.pose({brD:1.25,coD:1.35,abD:.1,cy:.25,cx:.35});s.add(p);s.add(pino('#FFD23F',{x:RISCO[0],z:RISCO[1],s:.8}));
 K.push({cena:s,cam:{...V(32,24,13,[RISCO[0]+.4,.25,-.5]),f:22},legenda:'Quem passa tira uma foto e marca o lugar no mapa.'})}
// 6. consertado: o pino fica verde e o carro passa reto
{const s=maquete({remendo:1});s.add(pino('#2fbf71',{x:RISCO[0],z:RISCO[1]-.75,s:1.2}));s.add(carro('#ff5a5f',{x:RISCO[0]+1.5,z:.55}));
 K.push({cena:s,cam:{...V(26,40,32,[RISCO[0]-.4,-1.2,0]),f:22},legenda:'A prefeitura conserta, e quem avisou diz se resolveu.',etiquetas:[['RESOLVIDO',720,430,{cor:'#7ff0a8'}]]})}
return K}
