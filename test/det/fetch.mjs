// Stáhne ukázkové recepty se strukturovanými daty (ld+json) – slouží jen jako „správné odpovědi“ pro test detektoru.
import {JSDOM,VirtualConsole} from "jsdom";import fs from "fs";
const PER=+(process.env.PER||25);
const S=[
 ["cs","https://www.recepty.cz/",["https://www.recepty.cz/recepty","https://www.recepty.cz/recepty/hlavni-jidla","https://www.recepty.cz/recepty/polevky"],/\/recept\/[a-z0-9-]+-\d+/],
 ["cs","https://www.toprecepty.cz/",["https://www.toprecepty.cz/nejlepsi-recepty/","https://www.toprecepty.cz/kategorie/6-moucniky/","https://www.toprecepty.cz/kategorie/1-polevky/"],/\/recept\/\d+/],
 ["cs","https://www.apetitonline.cz/",["https://www.apetitonline.cz/recepty","https://www.apetitonline.cz/"],/\/recept\/[a-z0-9-]+/],
 ["cs","https://kuchynelidlu.cz/",["https://kuchynelidlu.cz/recepty","https://kuchynelidlu.cz/"],/\/recept\/[a-z0-9-]+/],
 ["cs","https://www.vareni.cz/",["https://www.vareni.cz/recepty/","https://www.vareni.cz/"],/\/recepty\/[a-z0-9-]+\/?$/],
 ["cs","https://fresh.iprima.cz/",["https://fresh.iprima.cz/recepty","https://fresh.iprima.cz/"],/recept|\/[a-z0-9-]{12,}-\d+/],
 ["cs","https://www.albert.cz/",["https://www.albert.cz/recepty"],/recept/],
 ["cs","https://www.kucharkaprodceru.cz/",["https://www.kucharkaprodceru.cz/","https://www.kucharkaprodceru.cz/recepty/"],/\.cz\/[a-z0-9-]{6,}\/$/],
 ["en","https://www.recipetineats.com/",["https://www.recipetineats.com/recipes/","https://www.recipetineats.com/"],/recipetineats\.com\/[a-z0-9-]{8,}\/$/],
 ["en","https://www.budgetbytes.com/",["https://www.budgetbytes.com/category/recipes/","https://www.budgetbytes.com/"],/budgetbytes\.com\/[a-z0-9-]{8,}\/$/],
 ["en","https://www.bbcgoodfood.com/",["https://www.bbcgoodfood.com/recipes/collection/easy-recipes","https://www.bbcgoodfood.com/recipes"],/\/recipes\/[a-z0-9-]+\/?$/],
 ["en","https://cafedelites.com/",["https://cafedelites.com/recipes/","https://cafedelites.com/"],/cafedelites\.com\/[a-z0-9-]{8,}\/$/],
 ["en","https://www.onceuponachef.com/",["https://www.onceuponachef.com/recipes/dinner","https://www.onceuponachef.com/"],/\/recipes\/[a-z0-9-]+\.html/],
 ["en","https://cookieandkate.com/",["https://cookieandkate.com/recipes/","https://cookieandkate.com/"],/cookieandkate\.com\/[a-z0-9-]{8,}\/$/],
 ["ru","https://1000.menu/",["https://1000.menu/","https://1000.menu/catalog/salaty","https://1000.menu/catalog/pervoe-supy"],/\/cooking\/\d+-/],
 ["ru","https://povar.ru/",["https://povar.ru/list/","https://povar.ru/","https://povar.ru/list/goryachie_bliuda/"],/\/recipes\/.+-\d+\.html/],
 ["ru","https://www.russianfood.com/",["https://www.russianfood.com/","https://www.russianfood.com/recipes/bytype/?fid=3"],/recipe\.php\?rid=\d+/],
 ["ru","https://eda.ru/",["https://eda.ru/recepty","https://eda.ru/recepty/osnovnye-blyuda"],/\/recepty\/[a-z-]+\/[a-z0-9-]+-\d+/],
 ["ru","https://www.iamcook.ru/",["https://www.iamcook.ru/","https://www.iamcook.ru/recipes"],/showrecipe\/\d+/],
 ["ru","https://food.ru/",["https://food.ru/recipes","https://food.ru/"],/\/recipes\/\d+/],
 ["ru","https://www.gastronom.ru/",["https://www.gastronom.ru/recipe","https://www.gastronom.ru/"],/\/recipe\/\d+/],
 ["uk","https://klopotenko.com/",["https://klopotenko.com/category/retsepty/","https://klopotenko.com/","https://klopotenko.com/retsepty/"],/klopotenko\.com\/[a-z0-9-]{8,}\/?$/],
 ["uk","https://cookorama.net/",["https://cookorama.net/uk/","https://cookorama.net/"],/cookorama\.net\/uk\/[a-z-]+\/[a-z0-9-]+/],
 ["uk","https://smachno.ua/",["https://smachno.ua/ua/recepty/"],/recept/],
 ["uk","https://shuba.life/",["https://shuba.life/recipes","https://shuba.life/"],/recipes?\/[a-z0-9-]+/],
 ["uk","https://jisty.com.ua/",["https://jisty.com.ua/","https://jisty.com.ua/recepty/"],/jisty\.com\.ua\/[a-z0-9-]{8,}\/?$/],
 ["uk","https://rud.ua/",["https://rud.ua/consumer/recipe/","https://rud.ua/uk/consumer/recipe/"],/recipe\/[a-z-]+\/[a-z0-9-]+/],
 ["uk","https://picantecooking.com/",["https://picantecooking.com/ua/recipes/","https://picantecooking.com/ua/"],/\/recipes?\/[a-z0-9-]+/],
 ["uk","https://novastrava.com/",["https://novastrava.com/","https://novastrava.com/recepty/"],/novastrava\.com\/[a-z0-9-]{8,}\/?/],
 ["uk","https://patelnya.com.ua/",["https://patelnya.com.ua/","https://patelnya.com.ua/recepty"],/patelnya\.com\.ua\/[a-z0-9-\/]{8,}/],
 ["sk","https://varecha.pravda.sk/",["https://varecha.pravda.sk/recepty/","https://varecha.pravda.sk/"],/\/recepty\/[a-z0-9-]+\/\d+/],
 ["de","https://www.chefkoch.de/",["https://www.chefkoch.de/rs/s0/kuchen/Rezepte.html","https://www.chefkoch.de/rezepte/"],/\/rezepte\/\d+\/[^/]+\.html/],
 ["it","https://www.giallozafferano.it/",["https://www.giallozafferano.it/ricette-cat/Primi/","https://www.giallozafferano.it/"],/ricette\.giallozafferano\.it\/[^/]+\.html/],
 ["pl","https://www.kwestiasmaku.com/",["https://www.kwestiasmaku.com/","https://www.kwestiasmaku.com/dania_dla_dwojga"],/\/przepis\/|\/[a-z_]+\/[a-z_]+\/[a-z0-9_]+\/przepis\.html/],
 ["pl","https://aniagotuje.pl/",["https://aniagotuje.pl/przepisy","https://aniagotuje.pl/"],/\/przepis\/[a-z0-9-]+/],
 ["fr","https://www.marmiton.org/",["https://www.marmiton.org/recettes","https://www.marmiton.org/"],/\/recettes\/recette_[^/]+\.aspx/],
 ["es","https://www.recetasgratis.net/",["https://www.recetasgratis.net/","https://www.recetasgratis.net/Recetas-de-Carne-listado_receta-5_1.html"],/receta-de-[a-z0-9-]+-\d+\.html/]
];
const UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36";
const vc=new VirtualConsole();
const wait=ms=>new Promise(r=>setTimeout(r,ms));
async function get(u){const c=new AbortController();const t=setTimeout(()=>c.abort(),20000);try{const r=await fetch(u,{headers:{"User-Agent":UA,"Accept-Language":"cs,en;q=0.8,ru;q=0.7,uk;q=0.7","Accept":"text/html,*/*"},signal:c.signal,redirect:"follow"});const b=Buffer.from(await r.arrayBuffer());let ct=(r.headers.get("content-type")||"").match(/charset=([\w-]+)/i);let cs=ct?ct[1].toLowerCase():"";if(!cs){const h=b.subarray(0,3000).toString("latin1").match(/charset=["']?([\w-]+)/i);cs=h?h[1].toLowerCase():"utf-8"}return{s:r.status,h:new TextDecoder(cs).decode(b),u:r.url}}finally{clearTimeout(t)}}
const BL=new Set("ADDRESS,ARTICLE,ASIDE,BLOCKQUOTE,DD,DIV,DL,DT,FIGCAPTION,FIGURE,FOOTER,FORM,H1,H2,H3,H4,H5,H6,HEADER,HR,LI,MAIN,NAV,OL,P,PRE,SECTION,TABLE,TR,UL".split(","));
const SK=new Set("SCRIPT,STYLE,NOSCRIPT,SVG,IFRAME,TEMPLATE,BUTTON,INPUT,TEXTAREA,NAV,FOOTER,HEADER".split(","));
function text(el){let o="";const w=n=>{if(n.nodeType===3){o+=n.nodeValue.replace(/\s+/g," ");return}if(n.nodeType!==1)return;const t=n.tagName.toUpperCase();if(SK.has(t))return;const st=(n.getAttribute("style")||"");if(/display:\s*none/.test(st)||n.hasAttribute("hidden"))return;if(t==="BR"){o+="\n";return}if(t==="SELECT"){const op=n.querySelector("option[selected]")||n.querySelector("option");if(op)o+=" "+op.textContent.trim()+" ";return}const b=BL.has(t);if(b)o+="\n";if(t==="LI"&&n.parentNode&&n.parentNode.tagName==="OL")o+=([...n.parentNode.children].indexOf(n)+1)+". ";for(const c of n.childNodes)w(c);if(b)o+="\n";if(t==="TD"||t==="TH")o+=" "};w(el);return o.split("\n").map(x=>x.replace(/\s+/g," ").trim()).filter(Boolean).join("\n")}
function rec(doc){const out=[];const walk=o=>{if(!o||typeof o!=="object")return;if(Array.isArray(o)){o.forEach(walk);return}const t=[].concat(o["@type"]||[]);if(t.some(x=>/^Recipe$/i.test(String(x))))out.push(o);if(o["@graph"])walk(o["@graph"]);if(o.mainEntity)walk(o.mainEntity)};doc.querySelectorAll('script[type="application/ld+json"]').forEach(s=>{try{walk(JSON.parse(s.textContent.trim().replace(/[\u0000-\u001f]+/g," ")))}catch(e){}});return out[0]}
const SEL=[[/russianfood\.com/,"table.ingr tr[class^=ingr_tr] span, table.ingr td span",".step_n p, #how p, .how p, td.padding_l > p"],[/povar\.ru/,"[itemprop=recipeIngredient], .detailed_ingredients li, li[itemprop=ingredients]",".detailed_step_description_big, .detailed_step_description, [itemprop=recipeInstructions]"],[/1000\.menu/,"#recept-list .ingredient, .ingredients-list .ingredient, [itemprop=recipeIngredient]",".instructions li, .instructions p, [itemprop=recipeInstructions]"],[/kwestiasmaku/,".group-skladniki li",".group-przepis li"],[/iamcook/,"[itemprop=recipeIngredient],.ilist p",".instructions p,.instructions li,.step"],[/picantecooking/,"[itemprop=recipeIngredient],[itemprop=ingredients],[class*=ingredient] li","[itemprop=recipeInstructions] li,[itemprop=recipeInstructions] p,[class*=step] p,[class*=instruction] li"]];
function micro(d,u){const one=e=>text(e).replace(/\n+/g," ").replace(/\s+/g," ").trim(),uq=a=>[...new Set(a.filter(Boolean))];const S0=SEL.find(x=>x[0].test(u));const a=[["[itemprop=recipeIngredient],[itemprop=ingredients]","[itemprop=recipeInstructions]"]];if(S0)a.unshift([S0[1],S0[2]]);
 for(const [i,s] of a){const ing=uq([...d.querySelectorAll(i)].filter(e=>!e.querySelector(i)).map(one));const st=uq([...d.querySelectorAll(s)].filter(e=>!e.querySelector(s)).flatMap(e=>text(e).split("\n")).map(x=>x.trim()));if(ing.length>1&&st.length&&ing.every(x=>x.length<200))return{ing,st}}return null}
async function site([lang,home,lists,rx]){const host=new URL(home).hostname;const seen=new Set(),Q=[];const out=[];const log={host,lang,list:[],tried:0,ok:0,err:[]};
 for(const l of lists){try{const r=await get(l);log.list.push(l.slice(0,60)+" "+r.s+" "+r.h.length);const d=new JSDOM(r.h,{url:r.u,virtualConsole:vc}).window.document;d.querySelectorAll("a[href]").forEach(a=>{let u;try{u=new URL(a.getAttribute("href"),r.u).href.split("#")[0]}catch(e){return}if(!rx.test(u)||seen.has(u)||u===home)return;seen.add(u);Q.push(u)})}catch(e){log.list.push(l.slice(0,60)+" ERR "+(e.cause&&e.cause.code||e.message))}await wait(400)}
 for(let i=Q.length-1;i>0;i--){const j=(i*7919)%(i+1);[Q[i],Q[j]]=[Q[j],Q[i]]}
 for(const u of Q){if(out.length>=PER||log.tried>=PER*2.5)break;log.tried++;try{const r=await get(u);if(r.s!==200){log.err.push(r.s);await wait(500);continue}const dom=new JSDOM(r.h,{url:r.u,virtualConsole:vc}),d=dom.window.document,rc=rec(d);const tx=v=>{if(v==null)return"";if(Array.isArray(v))v=v[0];if(v&&typeof v==="object")v=v.text||v.name||"";const t=d.createElement("textarea");t.innerHTML=String(v).replace(/<br\s*\/?>/gi,"\n").replace(/<[^>]+>/g," ");return t.value.replace(/[ \t]+/g," ").trim()};
   const st0=rc?[].concat(rc.recipeIngredient||rc.ingredients||[]).length:0;if(!rc||!st0){const mm=micro(d,r.u);if(!mm){log.err.push("bez ld");dom.window.close();await wait(300);continue}
    const h1=d.querySelector("h1");const t0=text(d.querySelector("article")||d.querySelector("main")||d.body);out.push({lang,host,url:u,name:h1?text(h1).split("\n")[0]:"",ing:mm.ing,st:mm.st,por:"",cas:"",md:1,text:(t0.length<300?text(d.body):t0).slice(0,24000)});log.ok++;dom.window.close();await wait(300);continue}
   const st=[];const w=(x,g)=>{if(!x)return;if(typeof x==="string"){tx(x).split(/\n+/).forEach(l=>{l=l.trim();if(l)st.push(l)});return}if(Array.isArray(x)){x.forEach(y=>w(y,g));return}if(x.itemListElement){if(x.name)st.push("## "+tx(x.name));return w(x.itemListElement)}const t=tx(x.text||x.name);if(t)st.push(t)};w(rc.recipeInstructions);
   const ing=[].concat(rc.recipeIngredient||rc.ingredients||[]).map(tx).filter(Boolean);
   if(!ing.length||!st.length){log.err.push("prázdné");dom.window.close();continue}
   const main=d.querySelector("article")||d.querySelector("main")||d.body;let t=text(main);if(t.length<300)t=text(d.body);
   out.push({lang,host,url:u,name:tx(rc.name),ing,st,por:tx(rc.recipeYield),cas:tx(rc.totalTime)||tx(rc.cookTime)||"",text:t.slice(0,24000)});log.ok++;dom.window.close()}catch(e){log.err.push(String(e.cause&&e.cause.code||e.message).slice(0,40))}await wait(350)}
 log.err=log.err.slice(0,8);console.log(JSON.stringify(log));return out}
const R=(await Promise.all(S.map(s=>site(s).catch(e=>{console.log(s[1],"FAIL",e.message);return[]})))).flat();
fs.writeFileSync("corpus.json",JSON.stringify(R));const c={};R.forEach(r=>c[r.lang]=(c[r.lang]||0)+1);console.log("CELKEM",R.length,JSON.stringify(c));
