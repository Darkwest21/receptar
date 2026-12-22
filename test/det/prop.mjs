// vlastnosti, které musí platit vždy (hledá protipříklady)
import {D,load} from "./load.mjs";
const {DETECT,ings,fold}=D;let bad=0,tot=0;const fail=(n,a,b,x)=>{bad++;if(bad<=+(process.argv[2]||12))console.log("✗ "+n+"\n   "+x+"\n   čekáno "+a+"\n   vyšlo  "+b)};
const J=JSON.stringify,ing=r=>r.ing.flatMap(g=>g[1]),K=l=>J(l.map(x=>[x[0],x[1],fold(x[2])]));
// 1) jedna surovina: množství × jednotka × potravina × pořadí × oddělovač
const NQ=[["1",1],["2",2],["½",.5],["1/2",.5],["1,5",1.5],["1.5",1.5],["1 1/2",1.5],["2½",2.5],["200",200],["2-3",[2,3]],["2–3",[2,3]],["10",10],["1 000",1000]];
const L={cs:{u:[["g","g"],["ml","ml"],["lžíce","lžíce"],["lžičky","lžička"],["PL","lžíce"],["ČL","lžička"],["ks","ks"],["dkg","g",10],["hrnku","hrnek"],["p.l.","lžíce"]],f:["mouka","cukr","máslo","olej"],to:" až "},
 en:{u:[["g","g"],["ml","ml"],["tbsp","lžíce"],["tsp","lžička"],["tablespoons","lžíce"],["teaspoons","lžička"]],f:["flour","sugar","butter","olive oil"],to:" to "},
 ru:{u:[["г","g"],["мл","ml"],["ст. л.","lžíce"],["ст.л.","lžíce"],["ч. л.","lžička"],["ч.л","lžička"],["шт.","ks"],["стол. ложки","lžíce"],["гр","g"]],f:["мука","сахар","масло","молоко"],to:" до "},
 uk:{u:[["г","g"],["мл","ml"],["ст. л.","lžíce"],["ч. л.","lžička"],["шт","ks"],["ст.ложки","lžíce"]],f:["борошно","цукор","масло","молоко"],to:" до "}};
for(const lg in L)for(const[q,n]of NQ)for(const[u,cu,f]of L[lg].u)for(const fd of L[lg].f)for(const mk of [(q,u,f)=>`${q} ${u} ${f}`,(q,u,f)=>`${q}${u} ${f}`,(q,u,f)=>`${f} ${q} ${u}`,(q,u,f)=>`${f} - ${q} ${u}`,(q,u,f)=>`${f} – ${q} ${u}`,(q,u,f)=>`${f}: ${q} ${u}`,(q,u,f)=>`${f}, ${q} ${u}`,(q,u,f)=>`• ${q} ${u} ${f}`,(q,u,f)=>`${f} (${q} ${u})`]){
 if(/^[a-zčžř]/i.test(u)&&/[½]$/.test(q)===false&&0)continue;const s=mk(q,u,fd);tot++;let r;try{r=ings(s,lg).items}catch(e){fail("pád",e.message,"",s);continue}
 const ex=Array.isArray(n)?n.map(x=>x*(f||1)):n*(f||1),g=r[0];if(r.length!==1||!g||J(g.n)!==J(ex)||g.u!==cu||!fold(g.nm).startsWith(fold(fd).slice(0,3)))fail("surovina "+lg,J([ex,cu,fd]),J(r.map(x=>[x.n,x.u,x.nm])),s)}
// 2) celé recepty: úprava zápisu nesmí změnit suroviny ani počet kroků
const C=load();const DEC={"CRLF":t=>t.replace(/\n/g,"\r\n"),"pevná mezera":t=>t.replace(/(\d) (?=\p{L})/gu,"$1\u00a0"),"mezery na konci":t=>t.replace(/\n/g,"  \n"),"nulová šířka":t=>t.replace(/ /g," \u200b"),"dvojité řádky":t=>t.replace(/\n/g,"\n\n"),"NFD":t=>t.normalize("NFD"),
 "text před":t=>"Ahoj, posílám recept\n\n"+t,"odkaz za":t=>t+"\nhttps://example.com/recept/123\n","podpis":t=>t+"\n@nejaka_kucharka\n#recept #jidlo"};
for(const c of C){const r0=DETECT(c.t),k0=K(ing(r0));for(const n in DEC){tot++;const r=DETECT(DEC[n](c.t));const k=K(ing(r));if(k!==k0)fail(n+" · suroviny",k0.slice(0,500),k.slice(0,500),c.id);else if(n!=="dvojité řádky"&&r.st.flatMap(g=>g[1]).length!==r0.st.flatMap(g=>g[1]).length)fail(n+" · kroky",r0.st.flatMap(g=>g[1]).length,r.st.flatMap(g=>g[1]).length,c.id)}}
// 3) zalomení na pevnou šířku (kniha, e-mail)
const wrap=(t,w)=>t.split("\n").map(l=>{if(l.length<=w)return l;const o=[];let c="";l.split(" ").forEach(x=>{if(c&&(c+" "+x).length>w){o.push(c);c=x}else c=c?c+" "+x:x});o.push(c);return o.join("\n")}).join("\n");
for(const c of C)for(const w of [48,60,72]){if(/chatgpt|tabulka/.test(c.id))continue;const mx=Math.max(...c.t.split("\n").map(x=>x.length));if(mx<w*1.6)continue;tot++;const r0=DETECT(c.t),r=DETECT(wrap(c.t,w));const a=K(ing(r0)),b=K(ing(r));if(a!==b)fail("zalomeno na "+w+" · suroviny",a.slice(0,500),b.slice(0,500),c.id)}
// 4) nesmysly: nespadne, čísla konečná, názvy neprázdné
let s=7;const rnd=n=>{s=(s*48271)%2147483647;return s%n};const ab="0123456789½/.,-–:()•*# \n\tabcčdeěhijklmnoprřsštuvyzžабвгдежзиіїклмнопрстуфхцчшщьюя🍝🥕ſﬁ\u0301\u200d%°&<>\"'";
for(let i=0;i<1500;i++){tot++;let t="";const A=[...ab];const n=rnd(300);for(let k=0;k<n;k++)t+=A[rnd(A.length)];if(i%3===0){const c=C[rnd(C.length)].t;const a=rnd(c.length);t=c.slice(a,a+rnd(400))+t.slice(0,60)+c.slice(rnd(c.length))}let r;try{r=DETECT(t)}catch(e){fail("pád",e.stack.split("\n")[1],e.message,J(t).slice(0,300));continue}
 ing(r).forEach(x=>{const N=Array.isArray(x[0])?x[0]:[x[0]];if(N.some(v=>v!==null&&(!isFinite(v)||v<0))||!x[2]||typeof x[1]!=="string")fail("neplatná surovina","",J(x),J(t).slice(0,200))});if(r.st.some(g=>g[1].some(y=>!y||!y.trim())))fail("prázdný krok","","",J(t).slice(0,200))}
console.log("ověřeno",tot,"případů, chyb",bad);
process.exit(bad?1:0);
