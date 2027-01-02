// node score.js ARENA/docs [other ids]: runs the arena's visor.js over docs/*.js with a DOM that swallows everything, and prints datosPortada()
const fs=require('fs'),vm=require('vm'),d=process.argv[2]+'/';
const f=()=>{};const any=new Proxy(f,{get:(t,k)=>k===Symbol.toPrimitive?()=>'':k===Symbol.iterator?function*(){}:k==='length'?0:k==='then'?undefined:any,set:()=>true,apply:()=>any,construct:()=>any,has:()=>true});
const g={document:new Proxy({documentElement:{dataset:{base:'',idioma:'es'},style:any,classList:any,setAttribute:f},title:'',body:any},{get:(t,k)=>k in t?t[k]:any}),
 location:{search:'',hash:'',pathname:'/',href:'http://x/'},localStorage:any,sessionStorage:any,navigator:{language:'es',languages:['es']},history:any,matchMedia:()=>any,
 addEventListener:f,requestAnimationFrame:f,setTimeout:f,IntersectionObserver:any,ResizeObserver:any,URLSearchParams,URL,Intl,console,getComputedStyle:()=>any,innerWidth:1200,innerHeight:800,scrollTo:f};
g.window=g;vm.createContext(g);
const src=['datos.js','estabilidad.js','conformidad.js','interactividad.js','reales.js','corrientes.js','texto.js','tokens.js','historial.js','parientes.js','i18n/es.js','i18n/idiomas.js'];
for(const s of src) try{vm.runInContext(fs.readFileSync(d+s,'utf8'),g,{filename:s})}catch(e){console.error(s,e.message)}
try{vm.runInContext(fs.readFileSync(d+'visor.js','utf8'),g,{filename:'visor.js'})}catch(e){/* the page itself wants two readers to compare */}
vm.runInContext(`globalThis.OUT=JSON.stringify(datosPortada().lectores.filter(l=>l.id==='sanguina'||ALSO.includes(l.id)).map(l=>({id:l.id,m:l.m,luce:l.luce,bas:l.bas,ax:l.ax,cu:l.cu})),null,1)`,Object.assign(g,{ALSO:(process.argv[3]||'').split(',')}),{filename:'visor.js'});
console.log(g.OUT);
