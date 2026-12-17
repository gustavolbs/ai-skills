// roteiro filmado: so este arquivo (e as artes) muda de um video para outro
function monta(){const{T,Cena,casa,moeda,cartao,balao,trilho,suave,pop,onda,toque}=LP,M=Cena(CENAS.marcos),H=Cena(CENAS.helena);
const tx=(x,s,px,y,f,c,al='left')=>{x.font=f+' Lg';x.fillStyle=c;x.textAlign=al;x.fillText(s,px,y)};
// ---- Marcos
const n10=M.poe((()=>{const g=new T.Group(),t=LP.tela(330,300);g.tela=t;g.add(new T.Mesh(new T.PlaneGeometry(165,150),new T.MeshBasicMaterial({map:t.t,transparent:true})));return g})());
let ult;const numero=(n,s=1)=>{if(n!==ult){const x=n10.tela.x;x.clearRect(0,0,330,300);tx(x,String(n),165,205,'700 170px','#17402c','center');n10.tela.t.needsUpdate=true;ult=n}M.em(n10,864,259,-250,s,0,0,.025)};
const LIN=[['Ana P. Souza','1.850,00'],['R. Oliveira','1.200,00'],['J. C. Lima','2.100,00'],['T. Ramos','1.200,00'],['M. Duarte','980,00'],['C. Teles','1.640,00'],['F. Rocha','1.320,00']];
const extrato=(op,dots=0)=>{const t=M.TL[0],x=t.x;x.fillStyle='#1f4c39';x.fillRect(0,0,640,440);if(op<1){x.fillStyle='#efe9d9';x.fillRect(190,170,260,46);x.fillStyle='#2f6b50';for(let i=0;i<dots;i++){x.beginPath();x.arc(216+i*28,193,8,0,7);x.fill()}x.fillStyle='#d9a94f';x.fillRect(190,236,260,42)}if(op>0){const y=440*(1-op);x.fillStyle='#e9e1cd';x.fillRect(0,y,640,440);x.fillStyle='#1f4c39';x.fillRect(0,y,640,62);tx(x,'Extrato',30,y+43,'700 34px','#f3ead6');LIN.forEach((l,i)=>{const yy=y+108+i*54;x.fillStyle='#2f6b50';x.beginPath();x.arc(44,yy-9,12,0,7);x.fill();tx(x,'Pix  '+l[0],72,yy,'700 25px','#4a4a42');tx(x,l[1],612,yy,'700 25px','#1f5a41','right');x.fillStyle='rgba(0,0,0,.08)';x.fillRect(30,yy+16,580,2)})}t.t.needsUpdate=true};
const CS=[...Array(18)].map((_,i)=>M.poe(casa(i)));
const pix=(nome,val,extra)=>cartao(150,58,(x,w)=>{x.fillStyle='#1f5a41';x.beginPath();x.moveTo(24,15);x.lineTo(36,27);x.lineTo(24,39);x.lineTo(12,27);x.fill();x.fillStyle='#efe3cb';x.beginPath();x.moveTo(24,21);x.lineTo(30,27);x.lineTo(24,33);x.lineTo(18,27);x.fill();tx(x,'Pix recebido',44,18,'700 9px','#7d7560');tx(x,nome,44,33,'700 13px','#2c2f28');tx(x,'R$ '+val,44,49,'700 13px','#1f5a41')});
const PX=LIN.map(l=>M.poe(pix(...l)));
const selo=(s,cor='#d9962f',l=34)=>cartao(l,l,(x,w,h)=>tx(x,s,w/2,h*.74,'700 25px','#fffaf0','center'),cor);
const Q=[0,1,2].map(()=>M.poe(selo('?','#b4472a'))),IG=M.poe(selo('=')),MO=[...Array(6)].map(()=>M.poe(moeda()));
const ESP=M.poe(cartao(128,34,(x,w)=>tx(x,'de quem é?',w/2,23,'700 16px','#fffaf0','center'),'#b4472a'));
const RES=M.poe(balao(178,66,(x,w)=>{tx(x,'Vou verificar e',w/2,28,'700 17px','#2c2f28','center');tx(x,'já te retorno.',w/2,49,'700 17px','#2c2f28','center')},1));
// atuacao do Marcos
const g=Math.PI/180,resp=t=>onda(t,.27,-.6);
const corpoM=o=>(t,d)=>{const r=resp(t),f=k=>typeof o[k]=='function'?o[k](t):(o[k]||0),ac=f('ac')+.006*onda(t,.41),vi=f('vi')+.008*onda(t,.29),to=f('to');return{tronco:{z:f('incl')+r*.002,x:f('peso')},peito:{dy:r*1.6+f('susp')*4},pescoco:{z:-ac*.25+to*.3,x:ac*.3,y:vi*.3},cabeca:{x:ac*.5,z:-ac*.5+to*.7,y:vi*.7},apoioD:{dx:f('dx')},antebracoD:{z:(f('a')+.3*onda(t,.5))*g},maoD:{z:f('h')*g},antebracoE:{z:(f('b')+.5*onda(t,.22))*g},maoE:{z:f('hb')*g}}};
// ---- Helena
const corpoH=o=>t=>{const r=onda(t,.26,-.5),f=k=>typeof o[k]=='function'?o[k](t):(o[k]||0),ac=f('ac')+.005*onda(t,.41),vi=f('vi')+.008*onda(t,.29),to=f('to'),s=f('susp'),dd=f('dedo');return{tronco:{z:f('incl')+r*.0015},peito:{dy:r*1.6+s*4.5,x:-s*.012},pescoco:{z:-ac*.25+to*.3,y:vi*.3,x:ac*.3},cabeca:{x:ac*.55,z:-ac*.45+to*.7,y:vi*.7},cabelo:{z:-f('atr')*.8},antebracoD:{z:f('a')+.005*onda(t,.33,.8),x:f('ax')},maoD:{z:f('h')+.006*onda(t,.52),y:f('hy')},dedosE:{z:dd*.055+.008*onda(t,.3)}}};
const BH=H.poe(balao(176,78,(x,w)=>{tx(x,'Meu aluguel',w/2,34,'700 22px','#2c2f28','center');tx(x,'caiu?',w/2,60,'700 22px','#b4472a','center')},1)),CH=H.poe(casa(1)),MH=[...Array(5)].map(()=>H.poe(moeda())),QH=H.poe(selo('?','#b4472a',40));
const K=(...k)=>t=>trilho(t,k);
// posicoes das 18 casas em volta dele
const PC=[];for(let i=0;i<18;i++){const l=i<6?0:i<12?1:2,c=i%6;PC.push([296+c*76+(l%2)*-14,[52,122,192][l]+(l==2?0:Math.abs(c-2.5)*5)])}[[262,232],[254,300],[300,262],[742,62],[738,138],[722,214]].forEach((p,i)=>PC[12+i]=p);
const casas=(t,ini,passo,s=1,tr=()=>[0,0])=>CS.forEach((o,i)=>{const u=(t-ini-i*passo)/.42,[dx,dy]=tr(i);M.em(o,PC[i][0]+dx,PC[i][1]+dy+3*onda(t,.28,i*1.3),40+(i%3)*25,s*1.02*pop(u),.12,.35+.22*onda(t,.17,i)+(1-suave(u))*2.4,0)});
/*NOVO*/const TOMADAS=[
{cena:M,dur:5.0,pisca:[.5,2.4,4.0],cam:(t,d)=>[trilho(t,[[0,560],[2.2,545],[5,500]]),trilho(t,[[0,420],[2,440],[4.4,500]]),trilho(t,[[0,640],[1.9,700],[3.6,1000]])],
 corpo:corpoM({ac:K([0,.03],[.9,-.06],[2.0,-.04],[2.9,-.11],[4.2,-.08],[5,.0]),vi:K([0,.02],[1,-.06],[2.4,-.05],[3.2,.04],[4.4,-.03]),incl:K([0,.0],[1.2,.022],[4,.026]),dx:K([0,-10],[1.2,-26]),a:K([0,-4],[1.2,-8]),b:K([0,0],[1.1,-3.5],[4,-4]),hb:K([0,0],[1.2,-8])}),
 anima(t){extrato(0);numero(1);casas(t,2.5,.09)},legendas:[[.1,1.55,[[['Esse',0],['é',0],['o',0],['Marcos.',1]]]],[1.6,5,[[['Ele',0],['cuida',0],['de',0]],[['18',1],['aluguéis.',1]]]]]},
{cena:M,dur:2.6,cam:t=>[862,trilho(t,[[0,255],[2.6,300]]),trilho(t,[[0,470],[2.6,560]])],corpo:corpoM({ac:-.06,vi:.08,incl:.022,dx:-26,a:-8,b:-4,hb:-8}),
 anima(t){extrato(0);const n=Math.min(10,1+Math.floor(suave(t/1.35)*9.001)),ul=t>1.3?pop((t-1.3)/.35):1;numero(n,t>1.3?.8+.3*ul-.1*suave((t-1.65)/.3):.97);MO.forEach((o,i)=>{const u=(t-1.45-i*.12)/.75,x=[722,772,826,900,950,990][i];M.em(o,x,-30+suave(Math.min(1,u))*[430,452,440,448,436,446][i],60,u>0?.95:0,.3,t*2.2+i,0)})},
 legendas:[[.1,2.6,[[['Todo',0],['dia',0],['10,',1]]]]]},
{cena:M,dur:3.4,cam:t=>[trilho(t,[[0,800],[1.7,815],[2.2,805],[3.4,740]]),trilho(t,[[0,590],[3.4,540]]),trilho(t,[[0,700],[1.7,600],[3.4,760]])],
 corpo:corpoM({ac:K([0,.03],[3.4,.05]),incl:.008,dx:K([0,-22],[1.7,-22],[2.5,-12]),a:t=>trilho(t,[[0,-7],[1.6,-6.5],[2.4,-1]])-1.1*toque(t,[.35,.68,1.0,1.42]),h:t=>-1.5-3.4*toque(t,[.35,.68,1.0,1.42]),b:-3}),
 anima(t){extrato(suave((t-1.5)/.45),[.35,.68,1.0].filter(b=>t>b).length*2+(t>1?2:0));numero(10);PX.slice(0,4).forEach((o,i)=>{const u=suave((t-2.1-i*.24)/.9);M.em(o,880+([650,820,690,835][i]-880)*u,540+([300,360,420,480][i]-540)*u,20+230*u,u>0?.2+.72*u:0,0,(1-u)*.9,(i%2?-.05:.05)*u)})},
 legendas:[[.1,3.4,[[['ele',0],['abre',0],['o',0],['extrato',1]]]]]},
{cena:M,dur:6.6,pisca:[1.2,3.9,5.6],cam:t=>[trilho(t,[[0,560],[3.0,548],[6.6,565]]),trilho(t,[[0,400],[3.1,430],[6.6,400]]),trilho(t,[[0,800],[3.0,740],[3.8,740],[6.6,800]])],
 corpo:corpoM({ac:K([0,.02],[.8,-.08],[2.6,-.04],[3.4,-.10],[5,-.02],[6.4,.04]),vi:K([0,0],[.8,-.08],[2.2,.05],[3.3,.06],[3.9,-.06],[4.6,.06],[5.4,0]),to:K([0,0],[3.4,.03],[6,.0]),incl:K([0,.012],[6,.0]),dx:-12,a:K([0,-2],[3,-4],[6,0]),b:K([0,-3],[4.6,-3],[5.6,0]),hb:K([0,-6],[5.5,0])}),
 anima(t){extrato(1);numero(10);const A=suave((t-3.0)/.6),sai=i=>suave((t-2.9-i*.05)/.5);
  PX.forEach((o,i)=>{const g2=i==1||i==3,u=pop((t-.15-i*.2)/.5);let x=i%2?672:438,y=70+i*36,s=.92*u,z=180+i*14,r=(i%2?-.05:.05);if(i==0){x=438+(555-438)*suave((t-1.5)/.5)*(1-A);y=y+(128-y)*suave((t-1.5)/.5)*(1-A);s*=1+.35*suave((t-1.5)/.5)*(1-A);z=330;r*=1-suave((t-1.5)/.5)}if(g2){const m=i==1?-1:1;x+=(555+m*92-x)*A;y+=(150-y)*A;s*=1+.12*A+.05*A*onda(t,1.1);r*=1-A;z=330}else s*=1-sai(i);M.em(o,x+2*onda(t,.3,i),y+3*onda(t,.26,i*1.7),z,s,0,0,r)});
  M.em(ESP,555,186,360,pop((t-1.95)/.4)*1.25*(1-suave((t-2.85)/.3)),0,0,-.04);M.em(IG,555,150,380,pop((t-3.7)/.4)*.95,0,0,.06*onda(t,.8));
  Q.forEach((o,i)=>M.em(o,[430,690,560][i],[245,235,70][i]+4*onda(t,.4,i),300,pop((t-4.7-i*.28)/.45)*.95,0,.3*onda(t,.3,i),.12*(i-1)))},
 legendas:[[.1,2.85,[[['Tem',0],['Pix',1],['no',0],['nome',0],['da',0]],[['esposa',1],['do',0],['inquilino.',0]]]],[2.95,6.6,[[['Tem',0],['dois',1],['de',0],['R$ 1.200',1]],[['no',0],['mesmo',0],['dia.',0]]]]]},
{cena:H,dur:3.2,pisca:[.6,2.2],cam:t=>[trilho(t,[[0,575],[3.2,610]]),500,trilho(t,[[0,1010],[3.2,900]])],corpo:corpoH({ac:K([0,.03],[1.2,.04],[2.4,-.05],[3.2,-.06]),vi:K([0,.02],[2.4,-.05]),a:K([0,-.02],[1.2,.03],[3,.0]),h:K([0,-.03],[1.2,.03],[3,0]),dedo:t=>toque(t,[.5,.8,1.1]),atr:K([0,0],[1.2,.03],[2.4,-.02])}),
 anima(t){H.em(CH,430,86+4*onda(t,.3),60,pop((t-.5)/.5)*1.5,.12,.5+.25*onda(t,.2),0);MH.forEach((o,i)=>{const u=pop((t-1.0-i*.16)/.45);H.em(o,[395,420,446,470,434][i],[168,172,168,172,150][i],90+i*8,u*(t>2.1?1-suave((t-2.1-i*.1)/.35):1)*.8,.4,t*1.4+i,0)});H.em(QH,430,166,120,pop((t-2.55)/.4),0,.25*onda(t,.4),0)},
 legendas:[[.1,3.2,[[['Aí',0],['a',0],['proprietária',1]],[['pergunta:',0]]]]]},
{cena:H,dur:2.8,pisca:[1.5],cam:t=>[trilho(t,[[0,600],[2.8,590]]),trilho(t,[[0,290],[2.8,300]]),trilho(t,[[0,600],[2.8,540]])],corpo:corpoH({ac:K([0,-.05],[.8,.03],[2.8,.05]),vi:K([0,-.05],[.7,.0],[1.3,-.045],[1.7,.045],[2.1,-.02],[2.6,0]),to:K([0,0],[2.4,.03]),a:K([0,0],[.9,.04],[2.8,.02]),h:K([0,0],[.9,.04],[2.8,.01]),atr:K([0,0],[1.0,.03],[1.5,-.03],[2,.02],[2.6,0])}),
 anima(t){H.em(BH,566,80+3*onda(t,.3),300,pop((t-.25)/.45)*1.18,0,0,-.02+.012*onda(t,.35))},legendas:[[.3,2.8,[[['“Meu',0],['aluguel',1]],[['caiu?”',1]]]]]},
{cena:M,dur:4.4,pisca:[.4,2.1,3.6],cam:t=>[trilho(t,[[0,575],[1.8,560],[4.4,505]]),trilho(t,[[0,340],[1.8,360],[4.2,500]]),trilho(t,[[0,560],[1.7,600],[4.2,1004]])],
 corpo:corpoM({ac:K([0,.05],[.7,-.07],[2.2,-.05],[3.4,.06],[4.4,.07]),vi:K([0,0],[.7,-.07],[2,-.04],[2.9,.05],[3.4,0]),susp:K([0,0],[2.2,0],[2.8,1],[3.6,-.4]),incl:K([0,.005],[.9,.016],[3.6,-.006]),dx:-10,a:K([0,0],[4,-3]),b:K([0,-3],[2.6,-3],[3.5,0]),hb:K([0,-6],[3.4,0])}),
 anima(t){extrato(1);numero(10);M.em(RES,560+trilho(t,[[1.8,0],[4,-10]]),150+trilho(t,[[1.8,0],[4,-30]])+3*onda(t,.3),330,pop((t-.35)/.45)*(1.05+.35*suave((t-1.8)/2)),0,0,.015*onda(t,.35));
  CS.forEach((o,i)=>{const u=pop((t-2.3-i*.05)/.4);M.em(o,PC[i][0]+(i<12?0:0),PC[i][1]+(i<12?26:40)+3*onda(t,.28,i),30+(i%3)*20,(i%6==2||i%6==3)&&i<12?0:u*.9,.12,.35+.2*onda(t,.17,i),0)});Q.forEach((o,i)=>M.em(o,[300,708,676][i],[120,150,62][i],220,pop((t-3.0-i*.2)/.4)*.95,0,.3*onda(t,.3,i),.1))},
 legendas:[[.1,1.75,[[['E',0],['ele',0],['responde:',0]]]],[1.85,4.4,[[['“Vou',0],['verificar',1]],[['e',0],['já',0],['te',0],['retorno.”',0]]]]]}];
// ================= segunda metade: palco low-poly + celular com a tela REAL do app
const {palco,celular,recorte,letreiro,arred}=LP,vazio=(v='25,52,37')=>({tam:[1024,1820],verde:v,ossos:{},pecas:[]}),P=Cena(vazio());palco(P,512,700);
const F=P.poe(celular()),CP=[...Array(18)].map((_,i)=>P.poe(casa(i))),MP=[...Array(18)].map(()=>P.poe(moeda())),IQ=[0,1,2,3].map(()=>P.poe(selo('?','#b4472a',44)));
const casaH=P.poe(casa(1));
// calendario que folheia
const CAL=P.poe(cartao(240,262,()=>{},'#f4ead6',2)),CAL2=H.poe(cartao(120,104,()=>{},'#f4ead6',3));const ultC=new Map();
const cal=(o,topo,num,w,h,f)=>{const k=topo+num;if(ultC.get(o)===k)return;ultC.set(o,k);const x=o.tela.x;x.clearRect(0,0,w,h);x.fillStyle='#a8452a';x.fillRect(4,4,w-8,h*.24);tx(x,topo,w/2,h*.185,'700 '+h*.115+'px','#f4ead6','center');tx(x,num,w/2,h*(.24+.56),'700 '+f+'px','#1f4c39','center');o.tela.t.needsUpdate=true};
// extrato de papel
const EX=P.poe(cartao(600,430,(x,w)=>{x.fillStyle='#1f4c39';x.fillRect(4,4,w-8,64);tx(x,'Extrato · dia 10',28,48,'700 30px','#f3ead6');LIN.slice(0,6).forEach((l,i)=>{const y=116+i*54;x.fillStyle='#2f6b50';x.beginPath();x.arc(42,y-9,11,0,7);x.fill();tx(x,'Pix  '+l[0],68,y,'700 25px','#4a4a42');tx(x,l[1],w-30,y,'700 25px','#1f5a41','right');x.fillStyle='rgba(0,0,0,.09)';x.fillRect(28,y+16,w-56,2)})},'#ece3ce',2));
// 18 casas em 3 fileiras, cada uma com a cobranca dela
const GX=i=>512+((i%6)-2.5)*126,GY=(i,y0,dy)=>y0+(i/6|0)*dy,NM=['Apto 82','Casa 14','Apto 301','Sobrado','Apto 12','Casa 7','Apto 44','Loja 2','Apto 105','Casa 31','Apto 9','Kitnet 3','Apto 67','Casa 22','Apto 210','Sala 5','Apto 18','Casa 40'];
const cob=(n,pago)=>cartao(128,50,(x,w,h)=>{x.fillStyle=pago?'#007a52':'#c9962f';x.fillRect(3,3,7,h-6);tx(x,n,18,21,'700 16px','#2c2f28');tx(x,pago?'Pago':'Cobrança',18,40,'700 13px',pago?'#007a52':'#8a7023');if(pago){x.strokeStyle='#007a52';x.lineWidth=4;x.lineCap='round';x.beginPath();x.moveTo(w-33,26);x.lineTo(w-25,34);x.lineTo(w-12,17);x.stroke()}},pago?'#e3f2ea':'#f7efdc',2.4);
const CB=NM.map(n=>P.poe(cob(n,0))),CG=NM.map(n=>P.poe(cob(n,1)));
const QUEM=['Rosa (esposa)','RL Serviços','Seu Antônio','M. Duarte'].map(n=>P.poe(cartao(168,40,(x,w)=>tx(x,'Pix · '+n,w/2,26,'700 15px','#1f4c39','center'),'#f4ead6',2.4)));
// recortes da tela real
const VERDE=P.poe(recorte('C',36,735,1134,205,640,'#007a52')),TOT=P.poe(recorte('C',60,378,1086,196,600)),VERM=P.poe(recorte('B',36,735,1134,205,640,'#a63a2b'));
const ZAP=P.poe(balao(400,120,(x,w)=>{tx(x,'Link para pagar o aluguel',24,42,'700 25px','#2c2f28');tx(x,'de dezembro de 2026',24,74,'700 25px','#2c2f28');tx(x,'ver boleto e Pix',24,104,'700 20px','#007a52')},1,'#dff0d4'));
const NA=P.poe(selo('!','#a63a2b',44)),OK=P.poe(letreiro(60,60,x=>{x.fillStyle='#007a52';x.beginPath();x.arc(30,30,28,0,7);x.fill();x.strokeStyle='#fff';x.lineWidth=7;x.lineCap='round';x.lineJoin='round';x.beginPath();x.moveTo(17,31);x.lineTo(27,41);x.lineTo(44,21);x.stroke()}));
const LOGO=P.poe(letreiro(760,300,(x,w)=>{x.textAlign='center';x.fillStyle='#f4ead6';x.font='150px Sf';x.fillText('Civitasly',w/2,150);x.fillStyle='#e3b650';x.font='700 40px Lg';x.fillText('Imóveis em movimento.',w/2,232)},2)),CONTA=P.poe(letreiro(420,300,()=>{},2));
// Marcos em pe e Helena aliviada
const M2=Cena(CENAS.marcos2);palco(M2,430,1330,[74,124,92],[22,48,35]);const R2=M2.poe(recorte('C',36,735,1134,205,330,'#007a52')),C2=M2.poe(casa(0)),MM=[0,1,2].map(()=>M2.poe(moeda()));
const H2=Cena(CENAS.helena2),OK2=H2.poe(letreiro(60,60,x=>{x.fillStyle='#007a52';x.beginPath();x.arc(30,30,28,0,7);x.fill();x.strokeStyle='#fff';x.lineWidth=7;x.lineCap='round';x.lineJoin='round';x.beginPath();x.moveTo(17,31);x.lineTo(27,41);x.lineTo(44,21);x.stroke()})),CA2=H2.poe(casa(1)),MH2=[...Array(5)].map(()=>H2.poe(moeda()));
const nada=()=>({}),ent=(t,a,d=.45)=>pop((t-a)/d),sai=(t,a,d=.3)=>1-suave((t-a)/d),lin2=(a,b,u)=>a+(b-a)*u;
const corpoM2=t=>{const r=onda(t,.26,-.6);return{tronco:{z:.004*onda(t,.13)},peito:{dy:r*1.2},pescoco:{y:.02*onda(t,.2)},cabeca:{z:trilho(t,[[0,.03],[.7,-.035],[1.8,-.02],[3.2,.01]])+.006*onda(t,.4),x:.5*trilho(t,[[0,0],[.5,.05],[.9,-.02],[1.4,.04],[2,0]])},cotoD:{z:trilho(t,[[0,-.05],[.9,.02],[3,.0]])},antebracoD:{z:trilho(t,[[0,-.10],[.9,.03],[3,.0]])+.006*onda(t,.35)},maoD:{z:trilho(t,[[0,.04],[1,-.03],[3,0]])},dedosD:{z:.02*onda(t,.45)}}};
const corpoH2=t=>{const r=onda(t,.24,-.5);return{tronco:{z:.003*onda(t,.14)},peito:{dy:r*1.8+3*trilho(t,[[0,0],[.5,1],[1.5,-.8],[2.6,0]])},cabeca:{z:trilho(t,[[0,.03],[1.1,-.03],[2.6,-.02]]),x:trilho(t,[[0,-.02],[.9,.03],[2.6,.01]])+.005*onda(t,.4)},cabelo:{z:trilho(t,[[0,0],[.8,.02],[1.5,-.02],[2.2,0]])},antebracoD:{z:trilho(t,[[0,0],[1.2,.03],[2.6,.02]])}}};
TOMADAS.push(
{cena:P,cam:t=>[512,trilho(t,[[0,700],[4.2,720]]),trilho(t,[[0,1500],[2.0,1380],[4.2,1180]])],corpo:nada,anima(t){
  P.em(casaH,400,800+4*onda(t,.25),-60,5.2*ent(t,-.15,.5),.14,.55+.12*onda(t,.14),0);
  const d=t<.7?10:t<1.25?Math.max(7,10-Math.floor((t-.7)/.16)):t<2.2?7:t<2.55?8:t<2.9?9:10,fl=[.7,.86,1.02,2.2,2.55,2.9].reduce((m,b)=>Math.max(m,t>b?1-suave((t-b)/.2):0),0);cal(CAL,'DIA',String(d),240,262,150);P.em(CAL,690,480+4*onda(t,.3,1),60,1.15*ent(t,.1),-.9*fl,-.16,.02);
  const u=(t-1.35)/.55;P.em(MP[0],640,u<1?lin2(180,905,Math.pow(Math.max(0,Math.min(1,u)),2)):905-60*Math.max(0,Math.sin((t-1.9)*7.5))*Math.exp(-(t-1.9)*3.2),120,t>1.35?3.1:0,.15,t*1.5,0);
  P.em(IQ[0],742,800+5*onda(t,.5),160,2.0*ent(t,3.0),0,.3*onda(t,.4),.08)}},
{cena:P,cam:t=>[512,trilho(t,[[0,480],[2.0,640],[4.8,700]]),trilho(t,[[0,1130],[2.2,1380],[4.8,1340]])],corpo:nada,anima(t,E,d){
  P.em(EX,512,318+3*onda(t,.25),-20,1.04*ent(t,-.1,.4),-.10,.05*onda(t,.12),-.012);
  CP.forEach((o,i)=>P.em(o,GX(i),GY(i,745,118)+3*onda(t,.28,i),20,1.55*ent(t,1.5+i*.035),.14,.4+.2*onda(t,.17,i),0));
  MP.slice(0,6).forEach((o,i)=>{const u=suave((t-.55-i*.16)/1.2),a=suave((t-2.3)/.6);P.em(o,lin2(270,232+i*112,u)+a*60*onda(t-2.3,.42,i*1.9),lin2(205+i*56,615,u)+a*16*onda(t,.7,i),90,(t>.55+i*.16?1:0)*lin2(.5,1.75,u),.2,t*1.6+i,0)});
  IQ.forEach((o,i)=>P.em(o,[225,450,700,820][i],[690,800,690,915][i]+4*onda(t,.45,i),170,1.35*ent(t,2.75+i*.28),0,.3*onda(t,.35,i),.1*(i%2?1:-1)))}},
{cena:P,cam:t=>[trilho(t,[[0,512],[7.2,512]]),trilho(t,[[0,700],[3.2,640],[7.2,660]]),trilho(t,[[0,1440],[3.2,1300],[4.0,1300],[7.2,1360]])],corpo:nada,anima(t){
  CP.forEach((o,i)=>{const v=t-3.75-i*.13,b=v>0&&v<.5?.16*Math.sin(v/.5*Math.PI):0;P.em(o,GX(i),GY(i,360,190)+3*onda(t,.28,i),20,1.7*(1+b),.14,.4+.2*onda(t,.17,i),0);
   const pg=v>.12,ex=ent(t,.75+i*.085,.4),y=GY(i,450,190)+(1-Math.min(1,ex))*-60;P.em(CB[i],GX(i),y,70,pg?0:.9*ex,0,0,0);P.em(CG[i],GX(i),y,70,pg?.9*(.8+.2*ent(v,.12,.35)):0,0,0,0);
   const u=Math.min(1,(v+.62)/.62);P.em(MP[i],GX(i)+(1-u)*60,lin2(GY(i,360,190)-330,GY(i,360,190)-20,u*u),120,v>-.62&&v<.06?1.3:0,.2,t*4+i,0)});
  QUEM.forEach((o,i)=>{const a=3.25+i*.42,u=(t-a)/1.0;P.em(o,[330,670,400,690][i],lin2(200,262,suave(u)),200,1.3*Math.min(1.04,ent(t,a,.35))*sai(t,a+.95,.3),0,0,[-.04,.03,.02,-.03][i])})}},
{cena:P,cam:t=>[512,trilho(t,[[0,800],[1.4,700],[5,640]]),trilho(t,[[0,1560],[1.6,1300],[5,1230]])],corpo:nada,anima(t){
  const u=suave((t-.95)/.45);F.ui('A','C',u,[330,90,toque(t,[.85],.3)]);P.em(F,512,800+4*onda(t,.22),-40,1.22*lin2(.9,1,suave(t/.6)),-.06*(1-suave((t-1)/.9)),trilho(t,[[0,-.42],[1.3,-.10],[5,.06]]),0);
  const c=suave((t-.1)/.75);P.em(MP[0],lin2(130,512,c),lin2(520,690,c)-150*Math.sin(c*Math.PI),lin2(260,60,c),t<.9?2.6*sai(t,.7,.2):0,.2,t*3,0);
  const r=ent(t,1.35,.5);P.em(VERDE,512,lin2(610,665,Math.min(1,r))+4*onda(t,.3),210,.97*r,0,.06*onda(t,.18),-.012);P.em(OK,790,585,260,1.15*ent(t,1.85,.4),0,0,0);
  P.em(TOT,512,455+4*onda(t,.28,1),190,.98*ent(t,2.75,.5),0,.05*onda(t,.16,1),.01);
  MP.slice(1,6).forEach((o,i)=>{const a=3.0+i*.14,v=(t-a)/.9;P.em(o,700+i*42,lin2(120,400,suave(v)),240,v>0?1.1*sai(t,a+.75,.25):0,.2,t*3+i,0)})}},
{cena:P,cam:t=>t<2.15?[512,trilho(t,[[0,690],[2.2,660]]),trilho(t,[[0,1360],[2.2,1230]])]:[trilho(t,[[2.15,512],[4.2,540],[5.4,512]]),trilho(t,[[2.15,800],[3.6,930],[4.5,780],[7.8,760]]),trilho(t,[[2.15,1520],[3.6,1060],[4.6,1500],[7.8,1440]])],corpo:nada,anima(t){
  const u=suave((t-2.5)/.45);F.ui('B','E',u,t<3?[200,280,toque(t,[2.4],.25)]:[88,614,toque(t,[3.75],.35)]);const A=suave((t-4.1)/1.0);P.em(F,lin2(512,400,A),lin2(800,850,A)+4*onda(t,.22),-40,lin2(1.22,1.06,A),0,trilho(t,[[0,.12],[2.2,-.04],[4,-.02],[5.2,.22],[7.8,.12]]),0);
  const r=ent(t,.45,.5)*sai(t,2.0,.3);P.em(VERM,512,665+4*onda(t,.3),210,.97*r,0,.06*onda(t,.18),.012);P.em(NA,786,585,260,1.5*ent(t,.95,.4)*sai(t,2.0,.25),0,0,.1*onda(t,.8));
  const w=suave((t-4.0)/1.15);P.em(casaH,770,470+4*onda(t,.25),-30,3.4*ent(t,3.95,.5),.14,-.45+.1*onda(t,.15),0);P.em(ZAP,lin2(300,610,w),lin2(930,250,w)+3*onda(t,.3),lin2(80,230,w),t>3.95?lin2(.25,1.05,w):0,0,(1-w)*.5,.02);
  P.em(NA,868,390,200,t>2.5?1.5*ent(t,4.5,.35)*sai(t,6.0,.25):(t<2.3?1.5*ent(t,.95,.4)*sai(t,2.0,.25):0),0,0,.1*onda(t,.8));if(t<2.3)P.em(NA,786,585,260,1.5*ent(t,.95,.4)*sai(t,2.0,.25),0,0,.1*onda(t,.8));
  P.em(OK,868,390,200,1.2*ent(t,6.15,.4),0,0,0);const m=suave((t-6.2)/1.0);P.em(MP[2],lin2(800,470,m),lin2(470,640,m)-130*Math.sin(m*Math.PI),240,t>6.2?2.0*sai(t,7.15,.2):0,.2,t*3,0)}},
{cena:H,pisca:[1.6,3.4],cam:t=>t<2.72?[trilho(t,[[0,575],[2.7,600]]),500,trilho(t,[[0,1010],[2.7,930]])]:[590,trilho(t,[[2.7,290],[4.8,305]]),trilho(t,[[2.7,600],[4.8,540]])],corpo:corpoH({ac:K([0,.02],[1,-.04],[2.7,-.04],[3.4,.03],[4.8,.05]),vi:K([0,-.03],[1.4,.03],[2.7,-.04],[4,.02]),a:K([0,0],[1.4,.03],[3.3,.04]),h:K([0,-.02],[1.4,.03],[3.3,.03]),dedo:t=>toque(t,[.6,.9]),atr:K([0,0],[1.2,.03],[2.4,-.02],[3.5,.02])}),anima(t){
  const f=t>.95?1-suave((t-.95)/.25):suave((t-.7)/.25);cal(CAL2,t<.95?'NOVEMBRO':'DEZEMBRO',t<.95?'10':'10',120,104,58);H.em(CAL2,430,110+3*onda(t,.3),120,t<2.72?1.35*ent(t,.1):0,-1.2*f,.08,-.02);H.em(CH,566,100+3*onda(t,.28,2),60,t<2.72?1.2*ent(t,1.3):0,.12,.5+.2*onda(t,.2),0);
  H.em(BH,566,80+3*onda(t,.3),300,t>2.72?pop((t-2.8)/.4)*1.18:0,0,0,-.02+.012*onda(t,.35))}},
{cena:M2,ly:330,pisca:[.25,2.3],cam:t=>[trilho(t,[[0,400],[3.4,425]]),trilho(t,[[0,1400],[3.4,1385]]),trilho(t,[[0,830],[3.4,900]])],corpo:corpoM2,anima(t){
  M2.em(R2,494,1600+3*onda(t,.3),190,.9*ent(t,.85,.5),0,-.08+.04*onda(t,.2),-.015);M2.em(C2,560,1440+4*onda(t,.26),120,1.7*ent(t,1.25,.5),.14,.5+.5*onda(t,.12),0);MM.forEach((o,i)=>{const a=1.6+i*.2,v=(t-a)/.7;M2.em(o,520+i*42,lin2(1180,1400,suave(v)),160,v>0?.85*sai(t,a+.62,.25):0,.2,t*3+i,0)})}},
{cena:H2,pisca:[1.5],cam:t=>[trilho(t,[[0,575],[2.6,560]]),trilho(t,[[0,520],[2.6,440]]),trilho(t,[[0,960],[2.6,800]])],corpo:corpoH2,anima(t){
  H2.em(CA2,420,120+4*onda(t,.28),80,1.5*ent(t,.3,.5),.12,.5+.2*onda(t,.2),0);H2.em(OK2,470,92,200,.8*ent(t,.75,.4),0,0,0);MH2.forEach((o,i)=>{const u=pop((t-.9-i*.1)/.4);H2.em(o,[372,398,424,450,411][i],[196,200,198,196,178][i],110+i*6,.75*u,.4,t*1.2+i,0)})}},
{cena:P,cam:t=>[512,trilho(t,[[0,700],[3.6,690]]),trilho(t,[[0,1240],[3.6,1440]])],corpo:nada,anima(t){
  const n=Math.min(18,Math.max(0,Math.floor((t-.15)/.12)+1)),k='n'+n;if(ultC.get(CONTA)!==k){ultC.set(CONTA,k);const x=CONTA.tela.x;x.clearRect(0,0,420,300);tx(x,n>=18?'18?':String(n),210,235,'700 230px','#ffce6b','center');CONTA.tela.t.needsUpdate=true}
  P.em(CONTA,512,330,60,n>=18?1.0+.16*(1-suave((t-2.2)/.4)):1,0,0,0);CP.forEach((o,i)=>{const u=ent(t,.15+i*.12,.4);P.em(o,GX(i),GY(i,600,170)-(1-Math.min(1,u))*120+3*onda(t,.28,i),30,1.9*u,.14,.4+.25*onda(t,.17,i),0)})}},
{cena:P,cam:t=>[512,760,trilho(t,[[0,1500],[4.4,1380]])],corpo:nada,anima(t){
  P.em(LOGO,512,800,180,.84*(.88+.12*suave(t/.7))*(t>=0?1:0),0,0,0);CP.forEach((o,i)=>{const a=i/18*6.2832+t*.10-1.57,u=ent(t,.05+i*.035,.5);P.em(o,512+Math.cos(a)*322,790+Math.sin(a)*470,-20,1.7*u,.14,.4+.2*onda(t,.17,i),0)})}});
[8,9,15].forEach(i=>TOMADAS[i].ly=i==15?1650:1570);TOMADAS.forEach((T_,i)=>{T_.dur=VOZ[i].dur;T_.legendas=LEG[i]});return TOMADAS}
