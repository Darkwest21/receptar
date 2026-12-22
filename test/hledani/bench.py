#!/usr/bin/env python3
"""Živé porovnání vyhledávače: stará verze (44.62) vs. nová, skutečné dotazy na skutečném internetu. Spouští se ručně (workflow „Laboratoř vyhledávače“)."""
import json, math, os, re, subprocess, sys, time, unicodedata
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
nz = lambda t: "".join(c for c in unicodedata.normalize("NFD", str(t)) if not unicodedata.combining(c)).lower()
# (co uživatel napíše, co musí být v názvu, co musí být v surovinách)
Q = [("svíčková", r"svickov", ""), ("guláš", r"gulas|goulash", ""), ("trhané maso přes noc naložené, pomalu pečené", r"trhan|pulled", ""), ("banánový chlebíček", r"banan.*chleb|banana bread|chleb.*banan", ""),
     ("kuřecí, smetana, žampiony", "", "kure|kurac|chicken;smetan|slehack|cream;zampion|hub|mushroom"), ("cuketa, feta", "", "cuket|zucchini|courgette;fet|balkan"), ("bramborové knedlíky", r"knedl.*bramb|bramb.*knedl|potato dumpl", ""),
     ("panettone", r"panettone", ""), ("borščč", r"bors|борщ|borscht", ""), ("krémová dýňová polévka", r"dyn.*(pol|krem)|(pol|krem).*dyn|pumpkin.*soup|squash.*soup", ""), ("losos v troubě", r"losos|salmon", ""),
     ("vanilkové rohlíčky", r"vanilkov.*rohl|rohl.*vanilk|vanilla.*(cresc|kipfer)", ""), ("tvarohové knedlíky s jahodami", r"tvaroh.*knedl|knedl.*(tvaroh|jahod)|(ovocn|jahod).*knedl", ""), ("сырники", r"сырник|syrnik|сирник", "")]
# stejné v ruském a anglickém rozhraní (dotaz, název, suroviny, jazyk appky)
QL = [("борщ", r"борщ", "", "ru"), ("куриные котлеты", r"котлет", "", "ru"), ("вареники з картоплею", r"вареник", "", "ru"), ("курица, грибы, сливки", "", "кур|chicken;гриб|шампин|mushroom;слив|вершк|cream", "ru"), ("pulled pork", r"pulled pork", "", "en"), ("apple pie", r"apple pie", "", "en"), ("chicken, cream, mushrooms", "", "chicken;cream;mushroom", "en")]
ONLY = os.environ.get("DOTAZY", "").startswith("!"); os.environ["DOTAZY"] = os.environ.get("DOTAZY", "").lstrip("!")
if os.environ.get("DOTAZY") == "jazyky": Q = QL; os.environ["DOTAZY"] = ""
if os.environ.get("DOTAZY"): sel = [nz(x.strip()) for x in os.environ["DOTAZY"].split("|")]; Q = [q for q in Q if any(s in nz(q[0]) for s in sel)] or [(x, "", "") for x in os.environ["DOTAZY"].split("|")]
UA = "Mozilla/5.0 (Linux; Android 14; moto g87) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36"
RUN = """async q=>{IV=null;S.idepth=1;S.fo=1;location.hash='';await new Promise(r=>setTimeout(r,200));location.hash='insp';for(let i=0;i<50&&!document.querySelector('#ii');i++)await new Promise(r=>setTimeout(r,100));
 const t0=Date.now();document.querySelector('#ii').value=q;document.querySelector('#ig').click();await new Promise(r=>setTimeout(r,1500));
 while(Date.now()-t0<150000){await new Promise(r=>setTimeout(r,400));const m=document.querySelector('#im');if(m&&!m.classList.contains('busy')&&!document.querySelector('#in').disabled&&(m.textContent||(document.querySelector('#ir').pick||[]).length))break}
 const P=(document.querySelector('#ir').pick||[]).map(x=>({n:x.d.n,h:hostOf(x.d.src||x.it.id),u:x.it.id,rt:x.d.rt||null,ni:x.d.ing.flatMap(g=>g[1]).length,nq:x.d.ing.flatMap(g=>g[1]).filter(y=>y[0]!=null).length,ns:x.d.st.flatMap(g=>g[1]).length,sl:x.d.st.flatMap(g=>g[1]).join(' ').length,th:!!x.d.thumb,cas:x.d.cas,lg:x.d.lg||'cs',miss:x.miss,ing:x.d.ing.flatMap(g=>g[1].map(y=>y[2])).join(' ; ')}));
 return{ms:Date.now()-t0,mb:+(((typeof IV!=='undefined'&&IV?NETB-IV.b0:0)/1048576).toFixed(1)),chk:IV&&IV.checked,st:IV&&IV.st,m:(document.querySelector('#im')||{}).textContent,P,log:IV?IV.log.slice(0,60):[],eng:SDBG.slice(-6).map(x=>x.engine+' '+x.nalezeno+(x.chyba?' '+x.chyba:'')+(x.preskoceno?' přeskočeno':''))}}"""
def good(r, q):  # objektivní známka receptu 0–10, stejná pro obě verze
    t, i = nz(r["n"]), nz(r["ing"]); rel = (not q[1] or re.search(q[1], t)) and all(re.search(x, i + " " + t) for x in q[2].split(";") if x)
    if not rel: return 0
    s = 3 + (1.5 if r["ni"] >= 4 and r["nq"] >= r["ni"] * .5 else 0) + (1.5 if r["ns"] >= 3 or r["sl"] > 250 else 0) + (1 if r["th"] else 0)
    if r["rt"]: c = r["rt"]["c"] or 1; s += max(0, min(2, ((r["rt"]["v"] * c + 4.0 * 5) / (c + 5) - 3.8) * 2.5)) + min(1, math.log10(1 + c) / 2.5)
    return s
def main():
    old = "/tmp/stara.html"; open(old, "w", encoding="utf-8").write(subprocess.run(["git", "-C", ROOT, "show", "20e43aa:index.html"], capture_output=True, text=True).stdout)
    tot = {}
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", args=["--disable-web-security", "--disable-site-isolation-trials", "--allow-running-insecure-content"])
        for q in Q:
            for name, f in (("stará", old), ("nová ", ROOT + "/index.html"))[1 if ONLY else 0:]:
                ctx = b.new_context(user_agent=UA, viewport={"width": 412, "height": 915}, locale="cs-CZ"); pg = ctx.new_page(); pg.on("pageerror", lambda e: print("   JS chyba:", str(e)[:200]))
                ctx.route(re.compile(r"\.(png|jpe?g|webp|gif|svg|woff2?)(\?|$)"), lambda r: r.abort())
                pg.goto("file://" + f); pg.wait_for_timeout(900)
                if len(q) > 3: pg.evaluate("l=>{S.lang=l;save()}", q[3]); pg.reload(); pg.wait_for_timeout(700)
                try: r = pg.evaluate(RUN, q[0])
                except Exception as e: print("   selhalo", str(e)[:200]); ctx.close(); continue
                g = [good(x, q) for x in r["P"][:10]]; g5 = sum(g[:5]) / 5; g10 = sum(g) / 10
                T = tot.setdefault(name, []); T.append((g5, g10, sum(1 for x in g[:5] if x > 0), r["ms"] / 1000, r["mb"]))
                print(f"== {name} | {q[0]} | známka 5: {g5:.1f}  10: {g10:.1f} | sedí {sum(1 for x in g if x > 0)}/{len(r['P'])} | {r['ms'] / 1000:.0f} s, {r['mb']} MB, stránek {r['chk']} | {r['eng']}")
                for x, y in zip(r["P"][:10], g): print(f"   {y:4.1f} {x['n'][:60]} · {x['h']} · {'★' + str(x['rt']['v']) + '/' + str(x['rt']['c']) if x['rt'] else '-'} · {x['ni']} sur. {x['ns']} kr. {'foto' if x['th'] else ''} {x['cas']} {x['lg']} {'POZOR ' + ', '.join(x['miss']) if x['miss'] else ''}")
                if len(r["P"]) < 5 or os.environ.get("LOG"): print("   hláška:", r["m"][:200]); [print("     ", l[1][:80], "·", l[0][:110]) for l in r["log"][:30]]
                ctx.close(); time.sleep(4)
    print("\n===== SOUHRN"); 
    for k, T in tot.items(): n = len(T); print(f"{k}: známka prvních 5: {sum(t[0] for t in T) / n:.2f} | prvních 10: {sum(t[1] for t in T) / n:.2f} | správné jídlo v prvních 5: {sum(t[2] for t in T)}/{n * 5} | čas {sum(t[3] for t in T) / n:.0f} s | data {sum(t[4] for t in T) / n:.1f} MB")
FORMS = """async([site,q,re])=>{const R=new RegExp(re,'i'),out=[];const get=async u=>{try{const r=await fetch(u,{signal:AbortSignal.timeout(15000)});return{s:r.status,u:r.url,t:await r.text()}}catch(e){return{s:0,u,t:''}}};
 let h=await get('https://www.'+site+'/');if(!h.t)h=await get('https://'+site+'/');const o=new URL(h.u).origin,T=[];const d=new DOMParser().parseFromString(h.t,'text/html');const F=[];
 d.querySelectorAll('form').forEach(f=>{const i=[...f.querySelectorAll('input')].find(x=>/^(q|s|search|query|text|hledat|hledej|term|keyword|k|key|w|what|find|str|sq|name|recipe|ricerca|suche|rechercher|buscar|st|tx_[a-z_]+)$/i.test(x.name)||x.type==='search');if(!i||!i.name)return;const m=(f.getAttribute('method')||'get').toLowerCase(),a=new URL(f.getAttribute('action')||h.u,h.u).href;F.push(m+' '+a+' '+i.name);if(m==='get'){const hid=[...f.querySelectorAll('input[type=hidden]')].filter(x=>x.name&&x.value&&x.value.length<40).map(x=>'&'+x.name+'='+encodeURIComponent(x.value)).join('');T.push(a.split('?')[0]+'?'+i.name+'='+encodeURIComponent(q)+hid)}});
 for(const g of ['/?s=','/search?q=','/search/?q=','/hledat?q=','/hledani/?q=','/vyhledavani?q=','/vyhledavani/?q=','/recepty?q=','/recepty?search=','/hledej?q=','/vyhladavanie?q=','/recipes/search?q=','/ricerca/?q=','/recherche?q=','/suche?q=','/buscar?q='])T.push(o+g+encodeURIComponent(q));
 const seen=new Set();for(const u of T){if(seen.has(u)||out.length>=2||seen.size>14)continue;seen.add(u);const r=await get(u);if(r.s<200||r.s>=300)continue;const D=new DOMParser().parseFromString(r.t,'text/html'),L=new Map();D.querySelectorAll('a[href]').forEach(a=>{let x;try{x=new URL(a.getAttribute('href'),r.u).href.split('#')[0]}catch(e){return}if(/[?&](q|s|query|search|term|str)=/.test(x)||!x.startsWith('http'))return;const n=(a.textContent.trim()||a.title||(a.querySelector('img')||{}).alt||'').replace(/\\s+/g,' ');if(R.test(n+' '+decodeURIComponent(x))&&isRecUrl(x))L.set(x,n)});
  if(L.size>=3)out.push([decodeURIComponent(u),L.size,Math.round(r.t.length/1024),[...L].slice(0,2).map(x=>x.join(' ').slice(0,140)),/ratingValue|aggregateRating/.test(r.t)]);await new Promise(z=>setTimeout(z,300))}
 return{home:h.s,F,out}}"""
def weby():
    D = {"cs": ("guláš", "gul[aá]"), "sk": ("guláš", "gul[aá]"), "ru": ("борщ", "борщ|borsch|borsh"), "uk": ("борщ", "борщ|borsch|borsh"), "en": ("chicken curry", "curry"), "it": ("lasagne", "lasagn"), "fr": ("quiche", "quiche"), "de": ("gulasch", "gulasch"), "es": ("tacos", "taco"), "tr": ("köfte", "k[oö]fte")}
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", args=["--disable-web-security", "--disable-site-isolation-trials"]); ctx = b.new_context(user_agent=UA, locale="cs-CZ"); pg = ctx.new_page(); pg.goto("file://" + ROOT + "/index.html"); pg.wait_for_timeout(700)
        G = pg.evaluate("()=>Object.entries(GRP).flatMap(([k,g])=>g.s.map(s=>[k,g.l,s]))")
        for k, l, site in G:
            try: r = pg.evaluate(FORMS, [site, *D[l]])
            except Exception as e: print("✗", k, site, "chyba", str(e)[:120]); continue
            print("✓" if r["out"] else "✗", k, site, r["home"], json.dumps(r["out"], ensure_ascii=False)[:700] if r["out"] else " ; ".join(r["F"])[:200], flush=True)
weby() if os.environ.get("CO") == "weby" else main()
