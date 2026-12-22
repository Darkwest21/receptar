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
            for name, f in (("stará", old), ("nová ", ROOT + "/index.html")):
                ctx = b.new_context(user_agent=UA, viewport={"width": 412, "height": 915}, locale="cs-CZ"); pg = ctx.new_page(); pg.on("pageerror", lambda e: print("   JS chyba:", str(e)[:200]))
                ctx.route(re.compile(r"\.(png|jpe?g|webp|gif|svg|woff2?)(\?|$)"), lambda r: r.abort())
                pg.goto("file://" + f); pg.wait_for_timeout(900)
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
main()
