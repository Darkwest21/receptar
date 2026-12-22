// zkouška vyhledávačů: co vrátí při opakovaných dotazech (hlavičky jako appka)
const UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36";
const MUA="Mozilla/5.0 (Linux; Android 16; moto g87) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Mobile Safari/537.36";
const e=encodeURIComponent,H=ua=>({"Accept":"text/html,application/xhtml+xml,*/*;q=0.8","Accept-Language":"cs,ru;q=0.9,uk;q=0.8,en;q=0.7","User-Agent":ua});
const V={
 "bing-rss":[q=>"https://www.bing.com/search?format=rss&count=30&setlang=cs&cc=CZ&q="+e(q),UA],
 "bing-rss-m":[q=>"https://www.bing.com/search?format=rss&count=30&setlang=cs&cc=CZ&q="+e(q),MUA],
 "bing":[q=>"https://www.bing.com/search?q="+e(q)+"&setlang=cs&cc=CZ&count=30",UA],
 "bing-m":[q=>"https://www.bing.com/search?q="+e(q)+"&setlang=cs&cc=CZ",MUA],
 "yahoo":[q=>"https://search.yahoo.com/search?p="+e(q)+"&vl=lang_cs",UA],
 "yahoo-n":[q=>"https://search.yahoo.com/search?p="+e(q)+"&vl=lang_cs&n=30&pz=30",UA],
 "yahoo-m":[q=>"https://search.yahoo.com/mobile/s?p="+e(q),MUA],
 "ddg":[q=>"https://html.duckduckgo.com/html/?q="+e(q)+"&kl=cz-cs",UA],
 "ddg-lite":[q=>"https://lite.duckduckgo.com/lite/?q="+e(q)+"&kl=cz-cs",UA],
 "seznam":[q=>"https://search.seznam.cz/?q="+e(q),UA],
 "seznam-m":[q=>"https://search.seznam.cz/?q="+e(q),MUA],
 "startpage":[q=>"https://www.startpage.com/do/search?q="+e(q)+"&language=cestina",UA],
 "brave":[q=>"https://search.brave.com/search?q="+e(q)+"&source=web",UA],
 "ecosia":[q=>"https://www.ecosia.org/search?q="+e(q),UA],
 "mojeek":[q=>"https://www.mojeek.com/search?q="+e(q),UA],
 "qwant-lite":[q=>"https://lite.qwant.com/?q="+e(q)+"&l=cs&t=web",UA],
 "yandex":[q=>"https://yandex.com/search/?text="+e(q),UA],
 "marginalia":[q=>"https://search.marginalia.nu/search?query="+e(q),UA]};
const Q=["svíčková recept","(site:recepty.cz OR site:vareni.cz OR site:toprecepty.cz OR site:labuznik.cz OR site:apetitonline.cz) recept svíčková","recipe svickova","kuřecí smetana žampiony recept","рецепт сырники"];
const SE=/(yahoo|yimg|duckduckgo|bing|microsoft|msn|mojeek|live|seznam|szn|startpage|brave|ecosia|qwant|yandex|marginalia|w3\.org|schema\.org|google|gstatic|apple|mozilla|facebook|twitter)\./;
const un=h=>{let m=h.match(/\/RU=([^/]+)\/RK=/);if(m)return decodeURIComponent(m[1]);m=h.match(/[?&]uddg=([^&]+)/);if(m)return decodeURIComponent(m[1]);m=h.match(/bing\.com\/ck\/a\?.*?[?&]u=a1([^&]+)/);if(m){try{return Buffer.from(m[1].replace(/-/g,"+").replace(/_/g,"/"),"base64").toString()}catch(x){}}return h};
for(const[n,[u,ua]]of Object.entries(V)){for(const q of Q){const t0=Date.now();try{const r=await fetch(u(q),{headers:H(ua),signal:AbortSignal.timeout(15000)}),b=Buffer.from(await r.arrayBuffer()),t=b.toString();
  const raw=/<rss/.test(t.slice(0,300))?[...t.matchAll(/<link>([^<]+)<\/link>/g)].map(m=>m[1]):[...t.matchAll(/href="([^"]+)"/g)].map(m=>un(m[1].replace(/&amp;/g,"&")));
  const L=[...new Set(raw.filter(h=>/^https?:/.test(h)&&!SE.test(h)&&!/^https?:\/\/[^/]+\/?$/.test(h)))];
  const tx=t.replace(/<(script|style)[\s\S]*?<\/\1>/g," ").replace(/<[^>]+>/g," ").replace(/\s+/g," ").trim();
  console.log(`${L.length>2?"✓":"✗"} ${n} | ${q.slice(0,28)} | ${r.status} | ${Math.round(b.length/1024)} kB | ${Date.now()-t0} ms | odkazů ${L.length} | ${L.slice(0,4).map(x=>x.slice(0,80)).join(" ; ")}${L.length<3?" | TEXT "+tx.slice(0,220):""}`)}
 catch(x){console.log(`✗ ${n} | ${q.slice(0,28)} | ${x.message}`)}await new Promise(r=>setTimeout(r,700))}}
