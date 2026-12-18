// maquete.js: acabamento "brinquedo" (liso, quinas redondas, fundo chapado) sobre o motor low-poly.
// Usa window.M de video/low-poly/motor/mundo.js (boneco, curvas) sem alterar aquele arquivo.
(()=>{const M=window.M,T=M.T,W=1080,H=1920;
const rd=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});rd.setSize(W,H,false);rd.outputEncoding=T.sRGBEncoding;rd.shadowMap.enabled=true;rd.shadowMap.type=T.PCFSoftShadowMap;rd.setClearColor(0,0);
const mat=(cor,o={})=>new T.MeshStandardMaterial({color:new T.Color(cor).convertSRGBToLinear(),roughness:o.r??.62,metalness:0,emissive:o.em?new T.Color(o.em).convertSRGBToLinear():0,transparent:!!o.op,opacity:o.op??1,side:o.lados?T.DoubleSide:T.FrontSide});
const sombra=m=>{m.traverse(x=>{if(x.isMesh){x.castShadow=true;x.receiveShadow=true}});return m};
// caixa de quinas redondas: cubo de grade fina projetado numa esfera e empurrado para as quinas
const geoR=(w,h,d,r,n=9)=>{const g=new T.BoxGeometry(1,1,1,n,n,n),p=g.attributes.position,nm=g.attributes.normal,v=new T.Vector3(),hw=[w/2,h/2,d/2];r=Math.min(r,w/2,h/2,d/2);
 for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const u=v.clone().normalize();nm.setXYZ(i,u.x,u.y,u.z);p.setXYZ(i,u.x*r+Math.sign(v.x)*(hw[0]-r),u.y*r+Math.sign(v.y)*(hw[1]-r),u.z*r+Math.sign(v.z)*(hw[2]-r))}return g};
const bloco=(w,h,d,cor,o={})=>{const m=new T.Mesh(geoR(w,h,d,o.r??Math.min(w,h,d)*.18),o.mat||mat(cor,o));m.position.set(o.x||0,(o.y||0)+(o.base===false?0:h/2),o.z||0);m.rotation.y=o.ry||0;return sombra(m)};
const cil=(rt,rb,h,cor,o={})=>{const m=new T.Mesh(new T.CylinderGeometry(rt,rb,h,o.n||28),mat(cor,o));m.position.set(o.x||0,(o.y||0)+h/2,o.z||0);if(o.rx)m.rotation.x=o.rx;if(o.rz)m.rotation.z=o.rz;return sombra(m)};
const bola=(r,cor,o={})=>{const m=new T.Mesh(new T.SphereGeometry(r,32,20),mat(cor,o));m.position.set(o.x||0,o.y||0,o.z||0);if(o.s)m.scale.set(...o.s);return sombra(m)};
// boneco do low-poly com normais suaves e cara de brinquedo (cabeca maior)
const suaviza=g=>{const p=g.attributes.position,N=new Map(),k=i=>[p.getX(i),p.getY(i),p.getZ(i)].map(x=>Math.round(x*400)).join();g.computeVertexNormals();const n=g.attributes.normal;
 for(let i=0;i<p.count;i++){const q=k(i),a=N.get(q)||[0,0,0];a[0]+=n.getX(i);a[1]+=n.getY(i);a[2]+=n.getZ(i);N.set(q,a)}for(let i=0;i<p.count;i++){const a=N.get(k(i)),l=Math.hypot(...a)||1;n.setXYZ(i,a[0]/l,a[1]/l,a[2]/l)}n.needsUpdate=true};
const boneco=o=>{const p=M.pessoa({cab:1.45,...o});p.traverse(x=>{if(x.isMesh&&x.material.vertexColors&&!x.material.isMeshBasicMaterial){suaviza(x.geometry);x.material=new T.MeshStandardMaterial({vertexColors:true,roughness:.6})}});return sombra(p)};
// textura de janelas para fachada
const janelas=(w,h,cor,jan='#24305a',col=3,lin=4)=>{const c=document.createElement('canvas');c.width=256;c.height=Math.round(256*h/w);const x=c.getContext('2d');x.fillStyle=cor;x.fillRect(0,0,c.width,c.height);x.fillStyle=jan;const mw=c.width/col,mh=c.height/lin;for(let i=0;i<col;i++)for(let j=0;j<lin;j++)x.fillRect(i*mw+mw*.22,j*mh+mh*.24,mw*.56,mh*.5);const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;return t};
const predio=(w,h,d,cor,o={})=>{const g=new T.Group(),ce=o.cel||[.6,.75],c=o.col||Math.max(2,Math.round(w/ce[0])),l=o.lin||Math.max(2,Math.round(h/ce[1]));g.add(bloco(w,h,d,cor,{r:.12}));g.add(bloco(w*1.04,.16,d*1.04,o.teto||'#f4f1ea',{y:h-.02,r:.06}));
 for(const[ry,ww]of[[0,w],[Math.PI/2,d],[-Math.PI/2,d],[Math.PI,w]]){const f=new T.Mesh(new T.PlaneGeometry(ww*.84,h*.78),new T.MeshStandardMaterial({map:janelas(ww,h,cor,o.jan,Math.max(2,Math.round(ww/ce[0])),l),roughness:.7}));const r=(ry==0||ry==Math.PI?d:w)/2+.004;f.position.set(Math.sin(ry)*r,h*.5,Math.cos(ry)*r);f.rotation.y=ry;f.receiveShadow=true;g.add(f)}
 g.position.set(o.x||0,o.y||0,o.z||0);return g};
const arvore=(o={})=>{const g=new T.Group(),s=o.s||1;g.add(cil(.08*s,.1*s,.5*s,'#8a5a3c'));g.add(bola(.42*s,o.cor||'#4fbf5a',{y:.78*s,r:.75}));g.position.set(o.x||0,o.y||0,o.z||0);return g};
const carro=(cor,o={})=>{const g=new T.Group(),c=o.c||1.5,L=c,lg=c*.58;g.add(bloco(L,.34,lg,cor,{y:.12,r:.12}));g.add(bloco(L*.55,.3,lg*.88,cor,{y:.42,x:-L*.05,r:.12}));
 g.add(bloco(L*.5,.2,lg*.9,'#2b3a66',{y:.47,x:-L*.05,r:.08}));for(const sx of[-1,1])for(const sz of[-1,1])g.add(cil(.15,.15,.12,'#1d2033',{x:sx*L*.3,y:.15,z:sz*lg*.5,rx:Math.PI/2,base:0}));
 g.children.slice(-4).forEach(w=>w.position.y=.15);g.position.set(o.x||0,o.y||0,o.z||0);g.rotation.y=o.ry||0;return g};
const caminhao=(cor,o={})=>{const g=new T.Group();g.add(bloco(2.2,1.05,1.0,'#eef0f6',{y:.2,x:-.4,r:.1}));g.add(bloco(.9,.85,.95,cor,{y:.18,x:1.2,r:.14}));g.add(bloco(.25,.35,.8,'#2b3a66',{y:.55,x:1.6,r:.06}));
 for(const x of[-1.1,-.4,1.2])for(const sz of[-1,1]){const w=cil(.22,.22,.14,'#1d2033',{x,z:sz*.5,rx:Math.PI/2});w.position.y=.22;g.add(w)}g.position.set(o.x||0,o.y||0,o.z||0);g.rotation.y=o.ry||0;return g};
const pino=(cor,o={})=>{const g=new T.Group(),s=o.s||1;g.add(bola(.42*s,cor,{y:1.05*s,r:.35}));const c=new T.Mesh(new T.ConeGeometry(.3*s,.75*s,32),mat(cor,{r:.35}));c.rotation.x=Math.PI;c.position.y=.52*s;g.add(sombra(c));g.add(bola(.17*s,'#ffffff',{y:1.06*s,z:.33*s,s:[1,1,.35]}));g.position.set(o.x||0,o.y||0,o.z||0);return g};
// fundo chapado, mais claro no centro, como a referencia
const out=document.createElement('canvas');out.width=W;out.height=H;const ox=out.getContext('2d');
const fundo=(a,b)=>{const g=ox.createRadialGradient(540,820,80,540,900,1300);g.addColorStop(0,a);g.addColorStop(1,b);ox.fillStyle=g;ox.fillRect(0,0,W,H)};
// legenda: branca, contorno escuro, abaixo da maquete
const legenda=(s,y=1330,tam=74,cor='#ffffff')=>{ox.save();ox.font=`700 ${tam}px Lg`;ox.textAlign='center';ox.textBaseline='middle';ox.lineJoin='round';const L=[];let l='';for(const p of s.split(' ')){const t=l?l+' '+p:p;if(ox.measureText(t).width>880&&l){L.push(l);l=p}else l=t}L.push(l);
 L.forEach((t,i)=>{const y2=y+(i-(L.length-1)/2)*tam*1.18;ox.strokeStyle='#0B1020';ox.lineWidth=tam*.26;ox.strokeText(t,540,y2);ox.fillStyle=cor;ox.fillText(t,540,y2)});ox.restore()};
// etiqueta: termo-chave em italico grosso, amarelo, contorno escuro
const etiqueta=(s,x,y,o={})=>{const tam=o.tam||92;ox.save();ox.translate(x,y);ox.rotate(o.rot??-.05);ox.transform(1,0,-.18,1,0,0);ox.font=`800 ${tam}px Lg`;ox.textAlign='center';ox.textBaseline='middle';ox.lineJoin='round';
 ox.strokeStyle='#0B1020';ox.lineWidth=tam*.3;ox.strokeText(s,0,0);ox.fillStyle=o.cor||'#FFD23F';ox.fillText(s,0,0);ox.restore()};
const cam=new T.PerspectiveCamera(22,W/H,.1,400);
// desenha um quadro: cena 3D por cima do fundo, depois texto
const quadro=(S)=>{ox.clearRect(0,0,W,H);typeof S.fundo=='function'?S.fundo(ox,W,H):fundo(...(S.fundo||['#c9d6f7','#8FA6E8']));const c=S.cam;cam.fov=c.f||22;cam.position.set(...c.p);cam.lookAt(...c.a);cam.updateProjectionMatrix();rd.render(S.cena,cam);ox.drawImage(rd.domElement,0,0,W,H);S.legenda&&legenda(S.legenda);(S.etiquetas||[]).forEach(e=>etiqueta(...e));S.extra&&S.extra(ox,W,H);return out};
const palco=(o={})=>{const s=new T.Scene();s.add(new T.HemisphereLight(new T.Color('#ffffff'),new T.Color('#9aa6c8').convertSRGBToLinear(),o.amb??.95));const l=new T.DirectionalLight('#fff4e0',o.sol??1.55),a=o.area||9;l.position.set(-8,16,9);l.castShadow=true;l.shadow.mapSize.set(4096,4096);Object.assign(l.shadow.camera,{left:-a,right:a,top:a,bottom:-a,near:1,far:60});l.shadow.radius=6;l.shadow.bias=-.0004;l.shadow.normalBias=.02;s.add(l);return s};
window.MQ={T,M,mat,bloco,cil,bola,boneco,predio,arvore,carro,caminhao,pino,palco,quadro,legenda,etiqueta,geoR,sombra,out}})();
