const g:any=globalThis as any;
const q=new URLSearchParams(location.search);
export const modo=(q.get('m')||'light') as 'light'|'dark';
export const etapa=q.get('e')||'aberto';
const dia=(n:number)=>{const d=new Date(Date.now()+n*864e5);return d.toISOString().slice(0,10)};
const pg=(id:string,due:number,paid:number|null,bruto:number,com:number)=>({id,reference_month:dia(0).slice(0,7)+'-01',amount:bruto,broker_amount_cents:com*100,due_date:dia(due),paid_at:paid===null?null:dia(paid)+'T12:00:00Z',payment_status:paid===null?'pending':'received',provider:'asaas',
 currency:'BRL',provider_charge_issued:etapa!=='enviar'||paid!==null,provider_payment_id:etapa!=='enviar'||paid!==null?'pay_demo':null,provider_payment_url:etapa!=='enviar'||paid!==null?'https://example.com/pagar':null,charge_kind:'RECURRING',payment_cycle_index:3,payment_method:'pix',
 financial_snapshot:{payoutModel:'X',actualDistribution:{grossAmount:bruto*100,landlordAmount:(bruto-com)*100,brokerAmount:com*100,entitlements:[{recipientKey:'landlord',role:'landlord',netEntitlement:(bruto-com)*100},{recipientKey:'broker',role:'broker',netEntitlement:com*100}]}}});
const al=(id:string,nome:string,li:string,bruto:number,com:number,due:number,paid:number|null)=>({id,tenant_name:nome,tenant_email:'a@a',tenant_phone:'1',monthly_amount:bruto,currency:'BRL',due_day:10,start_date:'2026-01-10',end_date:null,status:'active',listing_id:li,assigned_to:null,paymentCalendar:[pg('p'+id.slice(1),due,paid,bruto,com)]});
const pagoH=etapa==='recebido'||etapa==='atraso'?-0:null;
export const alugueis=[
 al('r1','Paulo Nogueira','l1',1200,120,0,etapa==='aberto'?null:-3),
 al('r2','Carla Mendes','l2',1200,120,-3,etapa==='fim'?0:null),
 al('r3','Rafael Lima','l3',2400,240,0,etapa==='fim'?-1:null),
 al('r4','Júlia Prado','l4',1850,185,1,null),
 al('r5','André Souza','l5',1600,160,2,null)];
export const imoveis=[['l1','Apto 82 · Rua das Acácias'],['l2','Casa 14 · Vila Nova'],['l3','Apto 301 · Centro'],['l4','Sobrado · Jardim Sul'],['l5','Apto 12 · Bela Vista']].map(([id,title])=>({id,title,photo_urls:['/f/'+id+'.png']}));
export const sessao={userId:'me',accessToken:'t',user:{id:'me',name:'Marcos'}};
