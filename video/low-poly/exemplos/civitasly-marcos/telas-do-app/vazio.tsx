const C:any=({children}:any)=>children??null;
const p:any=new Proxy(function(){},{get:(_t,k)=>k==='__esModule'?true:k==='default'?p:k==='then'?undefined:p,apply:()=>undefined});
module.exports=p;
