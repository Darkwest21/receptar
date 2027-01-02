import random
#!/usr/bin/env python3
"""Rychlé testy celé appky v prohlížeči (bez telefonu, bez internetu). Spouští se před každým sestavením.
   python3 test/app_test.py            potřebuje: pip install playwright + Chrome (na GitHubu už je)"""
import json, os, re, sys, urllib.parse
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = 0; tot = 0
def ok(c, what, *info):
    global bad, tot
    tot += 1
    if not c:
        bad += 1
        if bad < 40: print("✗", what, *[str(x)[:600] for x in info])
def cases():
    out = []
    for f in sorted(os.listdir(f"{ROOT}/test/det/cases")):
        t = open(f"{ROOT}/test/det/cases/{f}", encoding="utf-8").read()
        for b in re.split(r"^@@ ", t, flags=re.M):
            if b.strip():
                i, _, x = b.partition("\n"); out.append((i.strip(), x.strip("\n")))
    return out

# ---------- názvy surovin bez internetu ----------
NAMES = json.load(open(f"{ROOT}/test/names.json", encoding="utf-8"))
# ---------- množství v postupu ----------
FILL = [
 ("máslo ve dvou skupinách", [["Na těsto", [[250,"g","Máslo"],[500,"g","Mouka"]]],["Na krém",[[200,"g","Máslo"],[150,"g","Cukr"]]]], ["Máslo zpracuj s moukou v těsto.","Na krém vyšlehej máslo s cukrem."], ["Máslo (250 g) zpracuj s moukou (500 g) v těsto.","Na krém vyšlehej máslo (200 g) s cukrem (150 g)."]),
 ("krém dřív než těsto", [["Na těsto",[[250,"g","Máslo"]]],["Na krém",[[200,"g","Máslo"]]]], ["Na krém vyšlehej máslo do pěny.","Z másla a mouky vypracuj těsto."], ["Na krém vyšlehej máslo (200 g) do pěny.","Z másla (250 g) a mouky vypracuj těsto."]),
 ("jen jedna zmínka", [["Na těsto",[[250,"g","Máslo"]]],["Na krém",[[200,"g","Máslo"]]]], ["Rozpusť máslo."], ["Rozpusť máslo (250 g + 200 g)."]),
 ("dva cukry", [["Suroviny",[[100,"g","Cukr krupice"],[50,"g","Moučkový cukr"]]]], ["Vyšlehej cukr s vejci.","Posyp moučkovým cukrem."], ["Vyšlehej cukr (100 g) s vejci.","Posyp moučkovým cukrem (50 g)."]),
 ("moučkovým a vanilkovým cukrem", [["Suroviny",[[250,"g","Moučkový cukr"],[1,"balíček","Vanilkový cukr"]]]], ["Sýr prošlehej s moučkovým a vanilkovým cukrem."], ["Sýr prošlehej s moučkovým (250 g) a vanilkovým cukrem (1 balíček)."]),
 ("čtyři brambory", [["Suroviny",[[4,"ks","Brambory"],[1,"ks","Cibule"]]]], ["Oloupej brambory a cibuli.","Brambory uvař."], ["Oloupej brambory (4 ks) a cibuli (1 ks).","Brambory uvař."]),
 ("už napsané množství", [["Suroviny",[[200,"g","Mouka"]]]], ["Přidej 200 g mouky."], ["Přidej 200 g mouky."]),
 ("množství slovem", [["Suroviny",[[1,"lžíce","Olej"]]]], ["Na lžíci rozpáleného oleje osmaž cibuli."], ["Na lžíci rozpáleného oleje osmaž cibuli."]),
 ("jen část", [["Suroviny",[[500,"g","Mouka"]]]], ["Polovinu mouky prosej."], ["Polovinu mouky (z 500 g) prosej."]),
 ("všechno na marinádu", [["Na marinádu",[[1,"lžíce","Zázvor"]]],["Na omáčku",[[2,"lžíce","Zázvor"]]]], ["Smíchej všechny ingredience na marinádu.","Osmaž zázvor."], ["Smíchej všechny ingredience na marinádu.","Osmaž zázvor (2 lžíce)."]),
 ("čas v závorce", [["Suroviny",[[1,"ks","Cibule"]]]], ["Osmaž cibuli (asi 5 minut)."], ["Osmaž cibuli (1 ks) (asi 5 minut)."]),
 ("ukrajinsky", [["Suroviny",[[2,"ks","Яйця"],[200,"g","Цукор"]]]], ["Збийте яйця, додайте цукор."], ["Збийте яйця (2 шт.), додайте цукор (200 г)."]),
 ("rusky", [["Suroviny",[[3,"ks","Огурцы"],[200,"g","Сливки"]]]], ["Нарежьте огурец, влейте сливки."], ["Нарежьте огурец (3 шт.), влейте сливки (200 г)."]),
 ("rusky slova", [["Suroviny",[[0.5,"plechovka","Сгущенка"],[5,"stroužek","Чеснок"],[2,"lžíce","Масло"]]]], ["Смажьте сгущенкой, добавьте чеснок и масло."], ["Смажьте сгущенкой (½ банки), добавьте чеснок (5 зубчиков) и масло (2 ст. л.)."]),
 ("rusky už napsané", [["Suroviny",[[200,"g","Мука"]]]], ["Добавьте 200 г муки."], ["Добавьте 200 г муки."]),
 ("jedlá soda", [["Suroviny",[[1,"lžička","Prášek do pečiva"],[0.5,"lžička","Jedlá soda"]]]], ["Přidej prášek do pečiva a jedlou sodu."], ["Přidej prášek do pečiva (1 lžička) a jedlou sodu (½ lžičky)."]),
]
SCALE = """()=>{const U=["g","kg","ml","l","dl","ks",...Object.keys(UINF)],N=[.25,1/3,.5,2/3,.75,1,1.25,1.5,2,2.5,3,4,5,8,10,12,250,500,[2,3],[.5,1],[4,6]],F=[1,.5,2,1.5,3,.25,1/3,.75,5];let n=0;const bad=[];
 for(const u of U)for(const q of N){const w={ing:[["Suroviny",[[q,u,"Mrkev"],[300,"g","Hovězí maso"]]]],st:[["Postup",["Maso opeč, přidej mrkev a dus do měkka."]]]};fillAmts(w);
  for(const f of F){if(/^(g|kg|ml|l|dl)$/.test(u)&&(q===1/3||q===2/3||f===1/3||f===.75||q===1.25))continue;n++;const d=document.createElement("div");d.innerHTML=stp(w.st[0][1][0],f);const exp="Maso ("+qty(300,"g",f).trim()+") opeč, přidej mrkev ("+qty(q,u,f).trim()+") a dus do měkka.";if(d.textContent!==exp||stpT(w.st[0][1][0],f)!==exp)bad.push([u,q,f,d.textContent,exp])}}
 return{n,bad:bad.slice(0,10),nb:bad.length}}"""
TEXTS = [("Nakrájej na 2 cm kostky.",2,"Nakrájej na 2 cm kostky."),("Zázvor (2 cm) nastrouhej.",2,"Zázvor (4 cm) nastrouhej."),("Přidej ½ lžičky soli.",2,"Přidej 1 lžičku soli."),("Přidej ⅓ hrnku mléka.",2,"Přidej ⅔ hrnku mléka."),("Vmíchej 5 lžic mouky.",2,"Vmíchej 10 lžic mouky."),("Přidej 1 stroužek česneku.",3,"Přidej 3 stroužky česneku."),("Přilij 1 litr vývaru.",2,"Přilij 2 litry vývaru."),("S 1 lžičkou medu promíchej.",2,"S 2 lžičkami medu promíchej."),("Peč 20 minut při 180 °C.",2,"Peč 20 minut při 180 °C."),("Rozděl na 4 porce.",2,"Rozděl na 4 porce."),("Bake at 350°F for 20 minutes.",1,"Bake at 180 °C for 20 minutes.")]
RAND = """()=>{const F=[["Máslo","máslo","máslem"],["Cukr","cukr","cukrem"],["Mouka hladká","mouku","moukou"],["Mléko","mléko","mlékem"],["Vejce","vejce","vejci"],["Česnek","česnek","česnekem"],["Cibule","cibuli","cibulí"],["Mrkev","mrkev","mrkví"],["Smetana ke šlehání","smetanu","smetanou"],["Olivový olej","olej","olejem"],["Rajčatový protlak","protlak","protlakem"],["Skořice","skořici","skořicí"],["Hovězí maso","maso","masem"],["Brambory","brambory","bramborami"],["Tvaroh","tvaroh","tvarohem"]],U=["g","ml","ks","lžíce","lžička","stroužek","hrnek","plechovka","svazek","kostka"];
 let s=7;const rnd=n=>{s=(s*16807)%2147483647;return s%n};const bad=[];let n=0,J=JSON.stringify,cp=x=>JSON.parse(J(x));
 for(let t=0;t<1500;t++){const k=2+rnd(5),A=F.slice(),P=[];for(let i=0;i<k;i++)P.push(A.splice(rnd(A.length),1)[0]);const ing=[["Suroviny",P.map(p=>[[1,2,3,.5,1/4,250,5][rnd(7)],U[rnd(U.length)],p[0]])]],st=[["Postup",[]]];let i=0;while(i<k){const a=P[i++],b=P[i++];st[0][1].push(b?`Smíchej ${a[1]} s ${b[2]} a nech stát.`:`Vmíchej ${a[1]} a promíchej.`)}st[0][1].push("Podávej teplé.");
  const w={ing,st:cp(st)},c=fillAmts(w),T=w.st[0][1].join("|");n++;if(c!==k)bad.push(["počet",c,k,T]);ing[0][1].forEach(x=>{if(!T.includes("("+qty(x[0],x[1],1).trim()+")"))bad.push(["chybí",x,T])});
  const w2=cp(w);fillAmts(w2);if(J(w2.st)!==J(w.st))bad.push(["dvakrát po sobě",w.st,w2.st]);if(J(st[0][1])!==J(w.st[0][1].map(annStrip)))bad.push(["odstranění",st,w.st]);
  const w3=cp(w);w3.ing[0][1].forEach(x=>{x[0]=[7,1.5,2,40][rnd(4)]});fillAmts(w3,true);const w4={ing:w3.ing,st:cp(st)};fillAmts(w4);if(J(w3.st)!==J(w4.st))bad.push(["změna v editoru",w3.st,w4.st])}
 return{n,nb:bad.length,bad:bad.slice(0,8)}}"""
LD = lambda d: '<html><head><title>X</title><script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script></head><body>…</body></html>"
PAGES = {
 "https://web.cz/svickova": (LD({"@context":"https://schema.org","@type":"Recipe","name":"Svíčková na smetaně","recipeYield":"6 porcí","totalTime":"PT2H30M","recipeIngredient":["1 kg hovězí zadní","4 kuličky nového koření","500 ml smetany ke šlehání (31%)","sůl","3 PL cukru krupice"],"recipeInstructions":[{"@type":"HowToStep","text":"Maso osol a opeč."},{"@type":"HowToStep","text":"Zjemni smetanou."}]}), "cs", 6, [[1,"kg","Hovězí zadní"],[4,"ks","Nové koření (kuličky)"],[500,"ml","Smetana ke šlehání (31%)"],[None,"","Sůl"],[3,"lžíce","Cukr krupice"]], 2),
 "https://web.com/bread": (LD({"@context":"https://schema.org","@graph":[{"@type":"WebPage"},{"@type":"Recipe","name":"Banana Bread","recipeYield":["8","8 slices"],"recipeIngredient":["1 3/4 cups (260g) plain flour","1/2 cup / 115g unsalted butter , melted","1 tsp baking soda (bi-carb)","2 large eggs (55g/2oz each)"],"recipeInstructions":[{"@type":"HowToSection","name":"Batter","itemListElement":[{"@type":"HowToStep","text":"Preheat oven to 180°C/350°F."},{"@type":"HowToStep","text":"Mash bananas and bake 50 minutes."}]}]}]}), "en", 8, [[260,"g","Plain flour"],[115,"g","Unsalted butter (melted)"],[1,"lžička","Baking soda (bi-carb)"],[2,"ks","Eggs (55g each, large)"]], 2),
 "https://web.ru/borsch": (LD({"@context":"http://schema.org","@type":"Recipe","name":"Борщ","recipeYield":"5","recipeIngredient":["Говядина — 500 Грамм","Картофель — 3-4 Штуки","Томатная паста — 2 Ст. ложки","Соль — По вкусу","Чеснок — 2 Зубчика"],"recipeInstructions":"Сварите бульон из говядины. Нарежьте овощи. Обжарьте свеклу. Добавьте картофель, варите 20 минут."}), "ru", 5, [[500,"g","Говядина"],[[3,4],"ks","Картофель"],[2,"lžíce","Томатная паста"],[None,"podle chuti","Соль"],[2,"stroužek","Чеснок"]], 1),
 "https://web.ua/syrnyky": ("""<html><head><title>Сирники | Блог</title></head><body><nav>Головна Рецепти</nav><article><h1>Сирники</h1><h2>Інгредієнти</h2><ul><li>500 г кисломолочного сиру</li><li>2 яйця</li><li>3 ст. л. борошна</li><li>щіпка солі</li></ul><h2>Приготування</h2><ol><li>Сир розітріть з яйцями і сіллю.</li><li>Додайте борошно та замісіть тісто.</li><li>Обсмажте на олії до золотистої скоринки.</li></ol><div class="comments"><p>Дуже смачно! Додала 200 г родзинок.</p></div></article></body></html>""", "uk", 4, [[500,"g","Кисломолочний сир"],[2,"ks","Яйця"],[3,"lžíce","Борошно"],[None,"špetka","Сіль"]], 3),
 "https://web.cz/pernik": ("""<html><head><title>Perník</title></head><body><div class="menu">Domů | Recepty</div><main><h1>Babiččin perník</h1><p>Pekla ho každou neděli.</p><p><b>Budeme potřebovat:</b><br>2 hrnky polohrubé mouky<br>1 hrnek cukru<br>1/2 hrnku oleje<br>2 vejce<br>1 prášek do pečiva</p><p><b>Postup:</b></p><p>Všechny suché suroviny smícháme v míse. Přidáme vejce a olej.</p><p>Pečeme při 180 °C asi 30 minut.</p></main></body></html>""", "cs", 4, [[2,"hrnek","Polohrubá mouka"],[1,"hrnek","Cukr"],[0.5,"hrnek","Olej"],[2,"ks","Vejce"],[1,"balíček","Prášek do pečiva"]], 2),
 "https://web.cz/kontakt": ("<html><head><title>Kontakt</title></head><body><h1>Kontakty</h1><p>Zavolejte nám na 123 456 789. Otevřeno 8–16 h.</p></body></html>", None, 0, None, 0)}
# ---------- vyhledávač: falešné výsledky vyhledávačů, v pořadí od nejhoršího ----------
def RC(n, rt=None, ni=6, ns=4, img=1, extra="", cas="PT45M", ing0=()):
    ing = ["1 kg vepřové plece", "2 lžíce třtinového cukru", "1 lžíce soli", "1 lžička uzené papriky", "3 stroužky česneku", "200 ml BBQ omáčky", "1 cibule", "2 lžíce octa"][:ni]; ing[:len(ing0)] = ing0
    d = {"@context": "https://schema.org", "@type": "Recipe", "name": n, "recipeIngredient": ing, "totalTime": cas, "recipeInstructions": [{"@type": "HowToStep", "text": f"Krok {i}: maso potři kořením, nech odležet a pomalu peč. {extra}"} for i in range(ns)]}
    if img: d["image"] = "https://x.cz/f.jpg"
    if rt: d["aggregateRating"] = {"@type": "AggregateRating", "ratingValue": rt[0], "ratingCount": rt[1]}
    return LD(d)
HITS = [("https://zpravy.cz/clanky/kde-koupit-maso-levne", "Kde koupit maso levně", "<html><body><h1>Kde koupit maso levně</h1><p>Článek bez receptu.</p></body></html>"),
 ("https://web1.cz/recept/salat-s-okurkou-a-koprem", "Recept: salát s okurkou", RC("Okurkový salát s koprem", (5, 900))),
 ("https://web2.cz/recept/trhane-maso-bez-postupu", "Trhané maso rychle", RC("Trhané maso rychle", None, 3, 0, 0)),
 ("https://web3.cz/recept/trhane-veprove-maso-obycejne", "Trhané vepřové maso", RC("Trhané vepřové maso obyčejné", (3.1, 40), ing0=("800 g krkovice", "1 lžička kmínu", "500 ml piva"))),
 ("https://web4.cz/recept/trhane-maso-jeden-hlas", "Trhané maso recept", RC("Trhané maso z trouby", (5, 1))),
 ("https://web5.cz/recept/nejlepsi-trhane-veprove-maso", "Trhané vepřové – recept", RC("Trhané vepřové maso pečené přes noc", (4.8, 640), 8, 5, 1, "Naložené nech přes noc v lednici."))]
SHARE = [
 ("odkaz", "https://web.cz/svickova", "#e-new", None),
 ("recept s odkazem", "Bramboráky\n\n1 kg brambor\n2 vejce\n4 stroužky česneku\n100 g hladké mouky\nsůl, majoránka\n\nBrambory nastrouhej, přidej vejce, česnek, mouku a koření. Smaž dozlatova.\n\nhttps://www.facebook.com/x/123", "#e-new", "Bramboráky"),
 ("zpráva bez receptu", "Ahoj, dneska přijdu až v sedm. Děkuju moc!", "#add", None),
 ("ruský nákupní seznam", "Список покупок: • Фарш говяжий 1 кг • Яйца 10 шт • Масло сливочное • Памперсы", "#cart", ["Vejce", "Máslo", "Pleny"]),
 ("český nákupní seznam", "Nákupní seznam:\n- mléko 2 l\n- chleba", "#cart", ["Mléko", "Chleba"])]

def main():
    with sync_playwright() as p:
        try: b = p.chromium.launch(channel="chrome")
        except Exception: b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 412, "height": 915}); pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:400]))
        def net(r):
            u = r.request.url; base = u.split("?")[0]
            H = {h[0]: h[2] for h in HITS}
            m = re.match(r"https://([^/]+)/.*?[?&](?:q|p|str|search|s|query|param)=([^&]*)", u)
            if SR["race"]:
                x = urllib.parse.unquote_plus(u); k = re.search(r"//(gulas|svickova)(\d+)\.cz", x); body = "<html></html>"
                if "seznam.cz/" in x: w = "gulas" if "guláš" in x else "svickova" if "svíčková" in x else ""; n = 12 if "from=10" in x else 0; body = "".join(f'<a data-e-a="heading" title="Přejít na: https://{w}{i}.cz" href="https://{w}{i}.cz/recept/{1000+i}-{w}-domaci-recept">{w} {i}</a>' for i in range(n, n + 12)) if w else ""
                elif k: i = int(k[2]); body = RC(("Guláš č. " if k[1] == "gulas" else "Svíčková č. ") + str(i), (4 + i % 10 / 10, 20 + i), ing0=(f"{i+1} kg masa číslo {i}", f"{i+2} ks cibule", "1 lžíce soli"))
                return r.fulfill(status=200, content_type="text/html; charset=utf-8", headers={"access-control-allow-origin": "*"}, body=body)
            if SR["down"] and m: SR["q"].append((m[1], urllib.parse.unquote(m[2])))
            if SR.get("eng"):
                if "bing.com/search" in u and "english" in u: return r.fulfill(status=200, content_type="text/html; charset=utf-8", headers={"access-control-allow-origin": "*"}, body='<ol><li class="b_algo"><h2><a href="https://spud.test/recipes/full-english-baked-potatoes">Full English baked potatoes recipe</a></h2></li></ol>')
                if "spud.test/recipes/" in u: return r.fulfill(status=200, content_type="text/html; charset=utf-8", headers={"access-control-allow-origin": "*"}, body=RC("Full English baked potatoes", (4.6, 63), ing0=("4 baking potatoes", "8 sausages", "1 tin baked beans")))
            if SR["down"] and "labuznik.cz/hledani" in u: r.fulfill(status=200, content_type="text/html; charset=utf-8", headers={"access-control-allow-origin": "*"}, body="<html><body>" + "".join(f'<a href="/recept/trhane-maso-varianta-{i}1234/">Trhané maso varianta {i}</a>' for i in range(8)) + '<a href="/recept/okurkovy-salat-s-koprem-9999/">Okurkový salát</a></body></html>')
            elif SR["down"] and "labuznik.cz/recept/trhane" in u: i = int(re.search(r"varianta-(\d)", u)[1]); r.fulfill(status=200, content_type="text/html; charset=utf-8", headers={"access-control-allow-origin": "*"}, body=RC(f"Trhané maso varianta {i}", (4.5, 10 + i), ing0=(f"{i + 2} kg plece", f"{i + 1} lžíce medu", f"{i + 3} ks cibule")))
            elif SR["on"] and "duckduckgo.com/html" in u: r.fulfill(status=200, content_type="text/html; charset=utf-8", headers={"access-control-allow-origin": "*"}, body="<html><body>" + "".join(f'<h2><a class="result__a" href="{h[0]}">{h[1]}</a></h2>' for h in HITS) + "</body></html>")
            elif SR["on"] and "bing.com/search" in u: r.fulfill(status=200, content_type="text/html; charset=utf-8", headers={"access-control-allow-origin": "*"}, body="<html><body><ol>" + "".join(f'<li class="b_algo"><h2><a href="{h[0].replace("https://", "https://www.")}/?utm_source=x">{h[1]}</a></h2></li>' for h in HITS[1:]) + "</ol></body></html>")
            elif SR["on"] and base.replace("https://www.", "https://").rstrip("/") in H: SR["n"].append(base); r.fulfill(status=200, content_type="text/html; charset=utf-8", headers={"access-control-allow-origin": "*"}, body=H[base.replace("https://www.", "https://").rstrip("/")])
            elif base in PAGES: r.fulfill(status=200, content_type="text/html; charset=utf-8", headers={"access-control-allow-origin": "*"}, body=PAGES[base][0])
            elif "translate.googleapis.com" in u and TR["on"]:
                q = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)["q"][0]; TR["n"] += 1; TR.setdefault("sl", []).append("-".join(urllib.parse.parse_qs(urllib.parse.urlparse(u).query)[k][0] for k in ("sl", "tl")))
                r.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"}, body=json.dumps([[["«" + q + "»", q, None, None, 1]], None, "ru"], ensure_ascii=False))
            else: r.abort()
        TR = {"on": 0, "n": 0}; SR = {"on": 0, "n": [], "down": 0, "q": [], "race": 0}
        ctx.route(re.compile(r"^https?://"), net)
        pg.goto("file://" + ROOT + "/index.html"); pg.wait_for_timeout(700)
        for f, t, q, w in NAMES:
            g = pg.evaluate("([t,f,q])=>{const r=nameCsX(t,f,q);return r&&!r.rest?r.n:null}", [t, f, q]); ok(g == w, "název", f, t, q, "→", g, "má být", w)
        r = pg.evaluate(SCALE); ok(r["nb"] == 0, "přepočet množství v postupu", r["nb"], r["bad"]); print("přepočet porcí:", r["n"], "kontrol")
        for t, f, w in TEXTS: g = pg.evaluate("([t,f])=>stpT(t,f)", [t, f]); ok(g == w, "přepočet textu", t, "→", g, "má být", w)
        for d, ing, st, w in FILL:
            g = pg.evaluate("([ing,st])=>{const w={ing,st:[['Postup',st]]};fillAmts(w);return w.st[0][1]}", [ing, st]); ok(g == w, "množství do postupu:", d, g)
        r = pg.evaluate(RAND); ok(r["nb"] == 0, "náhodné recepty", r["nb"], r["bad"]); print("náhodné recepty:", r["n"])
        # vložený text → editor
        C = cases()
        for i, t in C:
            pg.evaluate("()=>{ADDSHOW=0;location.hash='add'}"); pg.wait_for_selector("#pt", state="attached", timeout=5000); pg.wait_for_timeout(40)
            pg.evaluate("t=>{document.querySelector('#pbox').style.display='block';document.querySelector('#pt').value=t;document.querySelector('#pg').click()}", t)
            try: pg.wait_for_function("()=>location.hash==='#e-new'&&document.querySelector('#detb')", timeout=6000); ok(True, "")
            except Exception: ok(False, "vložený text se neotevřel v editoru:", i, pg.evaluate("()=>(document.querySelector('#pe')||{}).textContent"))
        # weby
        for u, (h, lg, por, ing, ns) in PAGES.items():
            r = pg.evaluate("async u=>{STOP=false;try{return await urlImport(u)}catch(e){return null}}", u)
            if lg is None: ok(r is None, "stránka bez receptu se naimportovala", u, r); continue
            ok(r and r["por"] == por and r.get("lg", "cs") == lg and [x for g in r["ing"] for x in g[1]] == ing and sum(len(g[1]) for g in r["st"]) == ns, "import z webu", u, json.dumps(r, ensure_ascii=False) if r else None)
        # sdílení do appky
        for d, t, h, w in SHARE:
            pg.evaluate("()=>{S.cart=[];SHL='';location.hash='';draft=null}"); pg.wait_for_timeout(200); pg.evaluate("t=>shareIn(t)", t); pg.wait_for_timeout(1500)
            g = pg.evaluate("()=>[location.hash,(S.cart||[]).map(x=>x.n)]"); ok(g[0] == h and (h != "#cart" or all(any(x in y for y in g[1]) for x in w)), "sdílení:", d, g)
        # překlad: skupiny, množství i tipy zůstanou, suroviny česky bez internetu
        TR["on"] = 1; D = dict(C)
        for i, gi, first in (("ru-gruppy", ["Na těsto", "Na krém"], [500, "g", "Hladká mouka"]), ("en-groups", ["Na korpus", "Na krém"], [250, "g", "Hladká mouka"]), ("uk-grupy", ["Na těsto", "Na krém"], [500, "g", "Hladká mouka"])):
            TR["n"] = 0
            r = pg.evaluate("async t=>{STOP=false;const r=detDraft(await detText(t));const o=await trForeign(JSON.parse(JSON.stringify(r)),()=>{});return[r,o]}", D[i])
            a, o = r; n = sum(len(g[1]) for g in a["st"])
            ok([g[0] for g in o["ing"]] == gi and o["ing"][0][1][0] == first, "překlad skupin", i, o["ing"]); ok([x[:2] for g in o["ing"] for x in g[1]] == [x[:2] for g in a["ing"] for x in g[1]], "množství po překladu", i)
            ok([len(g[1]) for g in o["st"]] == [len(g[1]) for g in a["st"]], "kroky po překladu", i); ok(TR["n"] <= n + 2, "zbytečné překlady surovin přes internet", i, TR["n"], "kroků", n)
        TR["on"] = 0
        # druhý recept poslaný přes Sdílet, když je první ještě otevřený v editoru
        for t, n in (("Lívance\n200 g mouky\n250 ml mléka\n1 vejce\nVše smíchej a smaž na pánvi.", "Lívance"), ("Rizoto\n300 g rýže\n1 l vývaru\n50 g parmazánu\nRýži opeč, podlévej vývarem a nakonec vmíchej parmazán.", "Rizoto")):
            pg.evaluate("t=>{SHL='';shareIn(t)}", t); pg.wait_for_timeout(700); g = pg.evaluate("()=>[...document.querySelectorAll('#app input')].map(x=>x.value).join('|')"); ok(n in g, "druhý sdílený recept", n, g[:200])
        # vyhledávač: nejlepší recept nahoře, nesmysly pryč, žádné duplicity, stránky se nestahují dvakrát
        SR["on"] = 1
        for view in ("insp", "find"):
            SR["n"] = []
            r = pg.evaluate("""async v=>{IV=null;FV=null;S.fo=0;location.hash='';await new Promise(r=>setTimeout(r,200));location.hash=v;await new Promise(r=>setTimeout(r,300));const f=v==='insp';document.querySelector(f?'#ii':'#fq').value='trhané maso přes noc naložené';document.querySelector(f?'#ig':'#fg').click();
 for(let i=0;i<60;i++){await new Promise(r=>setTimeout(r,150));if(i>6&&(f?!document.querySelector('#im').classList.contains('busy')&&!document.querySelector('#in').disabled:!document.querySelector('#fr .busy')&&FV.items.length))break}return[...document.querySelectorAll('.opt.rc b')].map(x=>x.textContent)}""", view)
            ok(r and r[0].startswith("Trhané vepřové maso pečené přes noc"), "nejlepší recept nahoře", view, r); ok(len(r) == len(set(r)), "duplicity ve výsledcích", view, r); L = [x.replace("www.", "").rstrip("/") for x in SR["n"] if "web2" not in x]; ok(len(L) == len(set(L)), "stránka stažená dvakrát", view, SR["n"])
            if view == "insp": ok(not any("Okurkový" in x or "koupit" in x for x in r), "nesouvisející výsledek", r); ok(r.index("Trhané maso z trouby") < r.index("Trhané vepřové maso obyčejné") if "Trhané maso z trouby" in r and "Trhané vepřové maso obyčejné" in r else False, "špatně hodnocený recept výš", r)
        SR["on"] = 0
        # všechny vyhledávače mlčí → appka se zeptá přímo receptových webů
        GO = """async([l,q,c])=>{IV=null;Object.keys(EBLK).forEach(k=>delete EBLK[k]);S.fo=1;S.iwh='land';location.hash='';await new Promise(r=>setTimeout(r,150));location.hash='insp';for(let i=0;i<40&&!document.querySelector('#ii');i++)await new Promise(r=>setTimeout(r,50));document.querySelector('#iu').value=c;document.querySelector('#ii').value=q;document.querySelector('#ig').click();for(let i=0;i<150;i++){await new Promise(r=>setTimeout(r,100));if(i>5&&!document.querySelector('#im').classList.contains('busy'))break}return[...document.querySelectorAll('#ir .opt.rc b')].map(x=>x.textContent)}"""
        SR["down"] = 1; r = pg.evaluate(GO, ["cs", "trhané maso", ""]); ok(len(r) >= 6 and all(x.startswith("Trhané maso varianta") for x in r), "vyhledávače mlčí → přímé hledání na webech", r)
        # dotazy ve správném jazyce, nic se nepřekládá dvakrát, jméno jídla z tabulky, ne doslova
        TR["on"] = 1
        for l, q, c, must, never in (("cs", "svíčková", "", ["svíčková recept", "recipe svickova"], r"tenderloin|рецепт"), ("cs", "guláš", "it", ["ricetta gulasch"], r"ricetta.*ricetta"), ("ru", "борщ", "", ["рецепт борщ"], r"^recipe|«борщ»"), ("en", "pulled pork", "", ["recipe pulled pork"], r"рецепт"), ("cs", "сырники", "", ["syrniky recept", "рецепт сырники", "рецепт сирники"], r"cheesecake"), ("ru", "вареники з вишнями", "", ["рецепт вареники з вишнями"], r"$^"), ("cs", "british breakfest spud", "", ["recipe full english breakfast jacket potato"], r"breakfest|spud")):
            pg.evaluate("l=>{S.lang=l;save()}", l); pg.reload(); pg.wait_for_timeout(400); SR["q"] = []; pg.evaluate(GO, [l, q, c]); L = [re.sub(r"^\(site:[^)]*\) ", "", x[1]) for x in SR["q"]]
            ok(all(any(m in x for x in L) for m in must), "chybí dotaz", l, q, must, L); ok(not any(re.search(never, x) for x in L), "špatný dotaz", l, q, never, L)
        pg.evaluate("()=>{S.lang='cs';save()}"); pg.reload(); pg.wait_for_timeout(400); SR["down"] = 0
        # skutečný dotaz z hlášení: anglicky s překlepem v české appce musí najít anglický recept
        # vlastnost: věta z vaření se nikdy neztratí jako „reklama“, reklama v kroku z webu nezůstane
        KEEP = ["Add half the cheese (save the rest for topping).", "Save the rest for topping.", "Add salt and pepper, then save for later.", "Save the sauce for later.", "Don't forget to stir so it doesn't catch.", "Use the full recipe of pizza dough.", "Uložte si trochu vody z těstovin.", "Nožem si označte dílky.", "Trochu směsi si ulož na ozdobu.", "Сохраните себе немного бульона для соуса."]
        DROP = ["Save this recipe for later!", "Follow me for more recipes", "Tag a friend who loves potatoes", "Full recipe in bio", "Ulož si tento recept", "Uložte si recept na později.", "Сохраните рецепт, чтобы не потерять"]
        STEPS = "t=>detD().steps(t,'en').flatMap(g=>g[1])"
        for t in KEEP:
            for v in (t, "Mix well. " + t, t + " Then bake for 20 minutes."): ok(pg.evaluate(STEPS, [v]), "krok zmizel", v)
        for t in DROP:
            r = pg.evaluate(STEPS, ["Serve immediately. " + t]); ok(r == ["Serve immediately."], "reklama zůstala nebo zmizel krok", t, r)
        r = pg.evaluate("()=>['chopped into small batons','Lower oven: bake until bubbly'].map(t=>enClear(t,'cs','en'))"); ok(r == ["chopped into small strips", "Reduce the oven temperature: bake until bubbling"], "slovník před překladem", r)
        # překlad po dávkách: jeden dotaz na více řádků, výsledky na správných místech
        r = pg.evaluate("""async()=>{const g=gtr,o=[];let n=0;gtr=async q=>{n++;return q.split('\\n').map(x=>'cs:'+x).join('\\n')};const bad=GTRBAD;GTRBAD=0;TRNC=true;STOP=false;
          await trPool(['one','two','three','four'].map(t=>[t,v=>o.push(v)]),'cs','en');TRNC=false;gtr=g;GTRBAD=bad;return [n,o.sort()]}""")
        ok(r == [1, ["cs:four", "cs:one", "cs:three", "cs:two"]], "překlad po dávkách", r)
        # nouzový překlad se nesmí zapamatovat
        r = pg.evaluate("""async()=>{const m=mm;mm=async q=>{WEAK.add('slabý');return 'slabý'};delete (S.tc||{})['en>cs|zzz'];await mmc('zzz','cs','en');mm=m;return 'en>cs|zzz' in S.tc}""")
        ok(r is False, "offline překlad se uložil do paměti", r)
        # ovoce, zelenina a houby nahoře, zpracované věci ne
        for n, g in [(x, "zel") for x in ("Květák nebo brokolice","Jarní cibulka","Brambory","Rajčata","Paprika","Žampiony","Houby","Kopr","Koriandr","Petrželka","Bazalka","Máta","Tymián","Rozmarýn","Pažitka","Jablka","Banány","Česnek","Okurka","Pórek","Ledový salát","морковь","грибы")]+[(x, "food") for x in ("Cheddar","Zakysaná smetana","Slanina","Cukr krupice","Mouka","Barevný pepř","Rajčatový protlak","Jablečný džus","Bramborový škrob","Mletá paprika","Mletý koriandr","Koriandrová semínka","Sušený tymián","Sladká paprika","Sušené houby","Jahodový jogurt","Citronová šťáva","Olej","Sůl","Mléko","Vejce","Rýže","Máslo","Chléb","Hermelín","Losos","Pepř","Maso","Kopřivový čaj")]:
            r = pg.evaluate("n=>cartGrp(n)", n); ok(r == g, "kategorie košíku", n, r)
        # našeptávač: přidané se pamatuje, odstraněné zmizí, novým přidáním se vrátí
        r = pg.evaluate("""()=>{const k=()=>cartSug('zvlastni').includes('Zvláštní věc');const a=k();cartHist('Zvláštní věc');const b=k();cartForget('Zvláštní věc');const c=k();cartHist('zvláštní věc');const d=cartSug('zvlastni').length>0;cartForget('zvláštní věc');return [a,b,c,d]}""")
        ok(r == [False, True, False, True], "našeptávač pamatuje a maže", r)
        r = pg.evaluate("()=>{cartForget('Mléko');const a=cartSug('mleko').map(x=>x.toLowerCase());cartHist('Mléko');return [a.includes('mléko'),cartSug('mleko').map(x=>x.toLowerCase()).includes('mléko')]}")
        ok(r == [False, True], "odstranění slovníkové položky", r)
        # pořadí v košíku: náhodná přetažení, pořadí se drží i po vyprázdnění a novém přidání
        r = pg.evaluate("""()=>{const keep=[S.cart,S.cartO,S.cartG],bad=[];let seed=7;const rnd=n=>(seed=(seed*16807)%2147483647)%n;
          const N=['Čaj','Kafe','Chléb','Mléko','Vejce','Sůl','Rýže','Máslo','Mouka','Jablka','Mrkev','Cibule'];
          const mk=n=>({k:n,n,q:null,u:'',d:0,g:cartGrp(n)}),view=()=>cartOrder(S.cart).map(([g,l])=>[g,l.map(x=>x.n)]);
          S.cartO=[];S.cartG={};S.cart=[];
          for(let it=0;it<600;it++){const n=N[rnd(N.length)];if(!S.cart.some(x=>x.n===n))S.cart.unshift(mk(n));if(rnd(25)===0)S.cart=[];
            if(S.cart.length<2)continue;const [g,l]=cartOrder(S.cart)[rnd(cartOrder(S.cart).length)];const m=l[rnd(l.length)];
            const next=l.filter(x=>x!==m);next.splice(rnd(l.length),0,m);const before=(S.cartO||[]).filter(k=>k!==cartKey(m.n));
            cartMoved(m,g,next.map(x=>cartKey(x.n)));
            const got=cartOrder(S.cart).find(q=>q[0]===g)[1].map(x=>x.n).join();if(got!==next.map(x=>x.n).join())bad.push(['po přetažení',got,next.map(x=>x.n).join()]);
            const after=S.cartO.filter(k=>before.includes(k)).join();if(after!==before.join())bad.push(['změnilo se cizí pořadí',it]);
            const v=JSON.stringify(view()),ranked=S.cart.every(x=>S.cartO.includes(cartKey(x.n)));
            if(ranked){const c=S.cart.slice().sort(()=>rnd(3)-1);S.cart=[];c.forEach(x=>S.cart.unshift(mk(x.n)));if(JSON.stringify(view())!==v)bad.push(['po novém přidání',it])}}
          S.cartO=[];S.cart=['Kafe','Čaj'].map(mk);let g=cartGrp('Čaj');cartMoved(S.cart[1],g,['caj','kafe']);
          S.cart=[];['Čaj','Kafe'].forEach(n=>S.cart.unshift(mk(n)));const a=view()[0][1].join();
          S.cart.unshift(mk('Chléb'));cartMoved(S.cart[0],g,['chleb','caj','kafe']);S.cart=[];['Chléb','Kafe','Čaj'].forEach(n=>S.cart.unshift(mk(n)));const b=view()[0][1].join();
          [S.cart,S.cartO,S.cartG]=keep;return [bad.slice(0,3),a,b]}""")
        ok(r == [[], "Čaj,Kafe", "Chléb,Čaj,Kafe"], "pořadí v košíku se pamatuje", r)
        # čas: jeden zápis, stejný počet minut, druhé naformátování už nic nemění
        r = pg.evaluate("""()=>{const bad=[];for(let h=0;h<12;h++)for(let m=0;m<60;m+=5){const v=h*60+m;if(!v)continue;const want=fmtMin(v),
          a=[v+' m',v+' min',v+' minut',(h?h+' h ':'')+(m?m+' m':''),(h?h+' hod ':'')+(m?m+' min':''),'≈ '+v+' m'];if(m%15===0)a.push(String(v/60).replace('.',',')+' h');
          for(const x of a){const o=casTxt(x);if(o!==(x[0]==='≈'?'≈ ':'')+want||casTxt(o)!==o||casMin(o)!==v||mins(o)!==v)bad.push([x,o])}}
          const keep=['30–40 min','1–2 h','přes noc','1 h + přes noc',''].filter(x=>casTxt(x)!==x);return [bad.slice(0,4),keep,casTxt('1,5 h'),casTxt('1 h 30 m')]}""")
        ok(r == [[], [], "1 h 30 min", "1 h 30 min"], "zápis času", r)
        # pořadí kroků: náhodné přesuny nic neztratí, překlad i podržením přeložený text jdou s krokem
        r = pg.evaluate("""()=>{const keep=[S.tr,S.lp],bad=[];let seed=11;const rnd=n=>(seed=(seed*16807)%2147483647)%n;
          for(let it=0;it<300;it++){const src=Array.from({length:1+rnd(4)},(_,g)=>['G'+g,Array.from({length:1+rnd(4)},(_,i)=>g+':'+i)]),all=src.flatMap((g,a)=>g[1].map((x,b)=>[a,b]));
            const bag=all.slice().sort(()=>rnd(3)-1),ord=src.map(()=>[]);bag.forEach(p=>ord[rnd(ord.length)].push(p));
            const r={st:JSON.parse(JSON.stringify(src)),alt:{st:src.map(([g,l])=>[g,l.map(x=>'alt '+x)])}},lp={};lp['s'+all[0][0]+'-'+all[0][1]]='P '+src[all[0][0]][1][all[0][1]];
            S.tr={zz:{de:{st:src.map(([g,l])=>[g,l.map(x=>'de '+x)])}}};S.lp={zz:{cs:lp}};stSave('zz',r,ord);
            const flat=st=>st.flatMap(g=>g[1]),want=ord.flatMap(l=>l.map(([a,b])=>src[a][1][b]));
            if(flat(r.st).join()!==want.join()||flat(S.tr.zz.de.st).join()!==want.map(x=>'de '+x).join()||flat(r.alt.st).join()!==want.map(x=>'alt '+x).join())bad.push(['pořadí',it]);
            const k=Object.keys(S.lp.zz.cs)[0].slice(1).split('-').map(Number);if('P '+r.st[k[0]][1][k[1]]!==S.lp.zz.cs['s'+k.join('-')])bad.push(['podržený překlad',it])}
          delete S.zz;[S.tr,S.lp]=keep;save();return bad.slice(0,3)}""")
        ok(r == [], "pořadí kroků", r)
        # záložky: seznamy se nemíchají, z receptu jde vše do Košíku, smazání jde vrátit
        r = pg.evaluate("""()=>{const keep=[S.cart,S.lists,S.cartO];S.cart=[];S.cartO=[];S.lists=[{id:'t1',n:'Hornbach',a:[]}];const bad=[];let seed=5;const rnd=n=>(seed=(seed*16807)%2147483647)%n;
          const M={'':new Set(),t1:new Set()},N=['Vruty','Mléko','Silikon','Chléb','Barva','Sůl'];
          for(let i=0;i<300;i++){CLID=rnd(2)?'t1':'';const n=N[rnd(N.length)];if(rnd(5)){cartPut(n,null,'',0);M[CLID].add(n)}else{cartSet(cartGet().filter(x=>x.n!==n));M[CLID].delete(n)}
            const got=[S.cart,S.lists[0].a].map(a=>a.map(x=>x.n).sort().join()),want=[M[''],M.t1].map(m=>[...m].sort().join());if(got.join('|')!==want.join('|'))bad.push(i)}
          CLID='t1';const before=S.lists[0].a.length;cartAdd([['Suroviny',[[1,'ks','Vejce']]]],1);const main=CLID===''&&S.cart.some(x=>x.n==='Vejce')&&S.lists[0].a.length===before;
          CLID='';[S.cart,S.lists,S.cartO]=keep;save();return [bad.slice(0,3),main]}""")
        ok(r == [[], True], "záložky v košíku", r)
        SR["eng"] = 1; r = pg.evaluate(GO, ["cs", "british breakfest spud", ""]); log = pg.evaluate("()=>LOG.join('\\n')"); SR["eng"] = 0; TR["on"] = 0
        ok(any("Full English" in x or "baked potatoes" in x.lower() for x in r), "anglický dotaz nic nenašel", r, log[-600:]); ok("hledám: british breakfest spud → full english breakfast jacket potato" in log, "dotaz není v hlášení", log[-600:])
        for q, w in (("british breakfest spud", "full english breakfast jacket potato"), ("chiken curry", "chicken curry"), ("Slow cooker pulled pork", "slow cooker pulled pork"), ("kuře s rýží", ""), ("air fryer hranolky", ""), ("trhane maso", ""), ("svíčková", ""), ("tiramisu", ""), ("борщ", "")):
            g = pg.evaluate("q=>enQ(q)", q); ok(g == w, "anglický dotaz", q, "→", g, "má být", w)
        # dvě hledání rychle po sobě, odchod uprostřed a návrat, otevření receptu a zpět, nic nenalezeno
        SR["race"] = 1; pg.evaluate("()=>{IV=null;Object.keys(EBLK).forEach(k=>delete EBLK[k]);const h=hget;window.hget=async(u,o)=>{await new Promise(r=>setTimeout(r,/seznam|yahoo|bing|duck/.test(u)?250:150+Math.random()*250));return h(u,o)};location.hash=''}"); pg.wait_for_timeout(200); pg.evaluate("()=>{location.hash='insp'}"); pg.wait_for_timeout(250)
        def go(q): pg.evaluate("q=>{IV.sel=[];document.querySelector('#ic').innerHTML='';document.querySelector('#ii').value=q;document.querySelector('#ig').click()}", q)
        def hotovo(w):
            try: pg.wait_for_function("()=>{const m=document.querySelector('#im');return m&&!m.classList.contains('busy')&&!document.querySelector('#in').disabled&&document.querySelectorAll('#ir .rcw').length}", timeout=15000)
            except Exception: pass
            r = pg.evaluate("()=>[...document.querySelectorAll('#ir .opt.rc b')].map(x=>x.textContent)"); ok(len(r) == 10 and all(w in x for x in r), "souběh hledání", w, r); return r
        go("guláš"); pg.wait_for_timeout(700); go("svíčková"); a = hotovo("Svíčková"); pg.click("#in"); z = hotovo("Svíčková"); ok(not set(a) & set(z), "jiné návrhy se opakují", a, z)
        go("guláš"); pg.wait_for_function("()=>document.querySelectorAll('#ir .rcw').length>1", timeout=9000); pg.evaluate("()=>{location.hash='cart'}"); pg.wait_for_timeout(300); pg.evaluate("()=>{location.hash='insp'}"); hotovo("Guláš")
        go("svíčková"); pg.wait_for_function("()=>document.querySelectorAll('#ir .rcw').length>1", timeout=9000); pg.click("#ir .opt.rc"); pg.wait_for_timeout(400); ok(pg.evaluate("()=>location.hash") == "#e-new", "otevření receptu během hledání"); pg.evaluate("()=>{location.hash='insp'}"); hotovo("Svíčková")
        go("xyzkrakonos"); pg.wait_for_function("()=>!document.querySelector('#im').classList.contains('busy')&&document.querySelector('#im').textContent", timeout=20000); r = pg.evaluate("()=>[IV.sel,document.querySelector('#im').textContent,[...document.querySelectorAll('#ir .opt.rc b')].map(x=>x.textContent)]"); ok(not r[2], "nesmyslný dotaz něco našel", r); go("guláš"); hotovo("Guláš")
        SR["race"] = 0; pg.reload(); pg.wait_for_timeout(400)
        # názvy z webů, stránka čtená po částech = celá stránka, weby co odmítají až poslední, karty se nepřekreslují
        for t, h, w in json.load(open(f"{ROOT}/test/titles.json", encoding="utf-8")): g = pg.evaluate("([t,h])=>detD().title(t,'',h)", [t, h]); ok(g == w, "název z webu", t, "→", g, "má být", w)
        for u, x in [(k, v[0]) for k, v in PAGES.items()] + [(h[0], h[2]) for h in HITS]:
            r = pg.evaluate("""([u,h])=>{const a=liteDoc(h),b=new DOMParser().parseFromString(h,'text/html'),f=d=>{const x=extractRecipe(d,u);return JSON.stringify([x.ings,x.st,x.name,x.thumb,x.cas,x.por,rateOf(x.rc,d)])};return a?[f(a),f(b)]:null}""", [u, x]); ok(r is None or r[0] == r[1] or not json.loads(r[1])[1], "zrychlené čtení stránky", u, r)
        r = pg.evaluate("""()=>{localStorage.removeItem('receptarWeby');HBAD=null;const u='https://odmita.cz/recept/gulas-123',A=[qTok('guláš')],x={id:u,name:'Guláš',rr:0},a=candS(x,A);hostNote(u,1);const b=candS(x,A);hostNote(u,1);const c=candS(x,A);hostNote(u);const d=candS(x,A);return[a===b,c<b-2,d===a]}"""); ok(r == [True, True, True], "weby, které odmítají", r)
        r = pg.evaluate("""()=>{const b=document.createElement('div'),L=[1,2,3,4].map(i=>({id:'https://a.cz/'+i,d:{n:'R'+i,sub:'a.cz',src:'https://a.cz/'+i,ing:[['S',[[1,'g','X']]]],st:[]}})),e=()=>'';putCards(b,L,e);const o=[...b.children];putCards(b,[L[3],L[0],L[2]],e);const n=[...b.children];return[n.length===3&&n[0]===o[3]&&n[1]===o[0]&&n[2]===o[2],n.map(x=>x.querySelector('[data-i]').dataset.i).join()]}"""); ok(r == [True, "0,1,2"], "karty výsledků", r)
        for a, w in (("PT180M", "3 h"), ("PT90M", "1 h 30 min"), ("PT45M", "45 min"), ("P0DT2H30M", "2 h 30 min"), ("P0Y0M0DT0H35M0.000S", "35 min"), ("P30M", "30 min"), ("P1DT2H", "26 h"), ("", ""), ("45 minut", "")): g = pg.evaluate("x=>isoMin(x)", a); ok(g == w, "čas z webu", a, "→", g, "má být", w)
        # hlavní obrazovky ve všech jazycích
        for lang in ("cs", "en", "ru", "uk"):
            pg.evaluate("l=>{S.lang=l;save()}", lang); pg.reload(); pg.wait_for_timeout(500)
            for h in ("", "add", "find", "cart", "set", "insp", "k-all"):
                pg.evaluate("h=>{location.hash=h}", h); pg.wait_for_timeout(120)
            ok(pg.evaluate("()=>document.querySelector('#app').textContent.length>20"), "prázdná obrazovka", lang)
        # fotka v ruštině přečtená jen latinkou (skutečná chyba na Samsungu)
        g = "Hrpefimehtbl Tecto choeHoe 500r BapeHaa cryujeHka 0.5 6aHkn\nOpexn rpeukne 50r CaxapHaa nyApa ana nocbinkn\n>Kemok 1wt MpurotoBneHnue Tecto cnerka packaTaTb"
        r = pg.evaluate("t=>[latMess(t),cyrBetter({v:.62,nw:40,sl:0,st:0,mess:latMess(t),tv:.6,cw:30})]", g); ok(r[0] > .3 and r[1], "rozbitá azbuka se nepozná", r)
        ok(all(pg.evaluate("t=>latMess(t)", x) < .12 for _, x in cases()), "správný recept vypadá jako rozbitý")
        pg.evaluate("t=>{S.mine=[{id:'zzz',n:'Hrpefimehtbl',k:[],t:[],ing:[['Suroviny',t.split(/\\s+/).map(w=>[null,'',w])]],st:[['Postup',[]]]}];save()}", g); pg.reload(); pg.wait_for_timeout(500)
        v = pg.evaluate("t=>detD().vocab(t)", g); ok(v < .11, "slovník se naučil rozbitá slova z uloženého receptu", v)
        pg.evaluate("()=>{S.mine=[];save()}")
        for x in ("Добавьте ответ...", "Добавьте комментарий…", "Додати коментар", "Додайте відповідь...", "Add a comment...", "Přidat komentář…"):
            st = pg.evaluate("x=>{const d=detD().photo([[['Ингредиенты',1],['Мука 500 г',2],['Яйца 2 шт',3],['Приготовление',4],['Смешайте муку и яйца.',5],['Выпекайте 25 минут при 180 градусах.',6],[x,9]].map(([t,i])=>({t,x:40,y:i*60,w:600,h:36}))]);return JSON.stringify(d.st)}", x); ok(x.rstrip(".…") not in st and "Выпекайте" in st, "text sociální sítě v postupu", x, st)
        # hlášení: vejde se do 4096 bajtů, nejnovější kroky a text z poslední fotky v něm zůstanou
        r = pg.evaluate("""()=>{LOG=[];logEv('CHYBA stará chyba');for(let i=0;i<99;i++)logEv('→ #cart krok '+i+' '+'ž'.repeat(i%40));
          FOTO={at:Date.now(),p:[{lat:'TecTO cNoeHoe 500r '.repeat(60),cyr:'Тесто слоеное 500 г '.repeat(60),use:'cyr'}]};
          const t=reportText('Ы'.repeat(3000));return{b:u8(t),new:t.includes('krok 98 '),old:t.includes('krok 40 '),err:t.includes('stará chyba'),cyr:t.includes('azbukou (použito)')&&t.includes('Тесто слоеное'),lat:t.includes('latinkou'),n:t.split('\\n').filter(x=>/krok \\d/.test(x)).length}}""")
        ok(r["b"] <= 4096 and r["new"] and not r["old"] and r["cyr"] and r["lat"] and 10 <= r["n"] <= 30, "hlášení", r)
        r = pg.evaluate("""()=>{LOG=[];logEv('CHYBA stará chyba');for(let i=0;i<60;i++)logEv('krok '+i);FOTO=null;const t=reportText('');return[t.includes('stará chyba'),t.includes('krok 30')&&t.includes('krok 59')&&!t.includes('krok 29\\n'),!t.includes('poslední fotky')]}""")
        ok(r == [True, True, True], "hlášení: 30 kroků a starší chyby", r)
        # překlad v ruské a anglické appce: vždy z jazyka receptu; recept ve stejném jazyce se nepřekládá
        TR["on"] = 1
        RC3 = {"cs": ("Guláš", "hovězí maso", "Maso nakrájejte a opečte."), "ru": ("Борщ", "свёкла", "Нарежьте свёклу и варите."), "en": ("Stew", "beef", "Cut the beef and fry it with the oil."), "uk": ("Борщ український", "буряк", "Наріжте буряк і варіть.")}
        for ui in ("ru", "en", "cs"):
            pg.evaluate("l=>{S.lang=l;S.tc={};S.tr={};save()}", ui); pg.reload(); pg.wait_for_timeout(500)
            for lg, (n, i, st) in RC3.items():
                for znacka in (True, False):
                    if not znacka and lg == "en": continue
                    TR["sl"] = []
                    r = pg.evaluate("""async([lg,n,i,st,z])=>{const r={id:'t-'+lg+z,n:n,k:[],t:[],ing:[['Suroviny',[[3,'stroužek',i]]]],st:[['Postup',[st]]]};if(z&&lg!=='cs')r.lg=lg;S.tc={};S.tr={};S.tc={};S.tr={};const ok=trOk(r);if(LANG!=='cs'){STOP=false;try{await translateRecipe(r,()=>{})}catch(e){return[ok,"CHYBA "+JSON.stringify(e)+String(e&&e.stack||"")+" "+LOG.slice(-4).join("; ")]}}return[ok,tv(r).ing[0][1][0][1]]}""", [lg, n, i, st, znacka])
                    if ui != "cs":
                        ok(r[0] == (lg == ui) and set(TR["sl"]) == (set() if lg == ui else {lg + "-" + ui}), "zdrojový jazyk překladu", ui, lg, znacka, r, TR["sl"])
                        ok(r[1] == {"ru": "зубчик", "en": "clove"}[ui], "jednotka v jazyce appky", ui, r)
        TR["on"] = 0
        # jednotky, tvary podle počtu a čas: v ruské a anglické appce žádná čeština, čas se přečte zpátky
        UNITS = ["ks", "lžíce", "lžička", "stroužek", "palička", "špetka", "hrst", "snítka", "plechovka", "hrnek", "balíček", "plátek", "lístek", "svazek", "stonek", "sklenice", "kousek", "kelímek", "kostka", "lahev", "několik kapek", "několik lístků", "několik snítek", "g", "kg", "ml", "l"]
        for ui in ("ru", "en", "cs"):
            pg.evaluate("l=>{S.lang=l;save()}", ui); pg.reload(); pg.wait_for_timeout(500)
            got = pg.evaluate("U=>U.map(u=>[1,2,5,0.5,11,21].map(n=>qty(n,unitTr(u),1)))", UNITS)
            for u, g in zip(UNITS, got):
                if ui == "ru": ok(not any(re.search(r"[a-zěščřžýáíéůú]", x, re.I) for x in g), "čeština v ruské jednotce", u, g)
                if ui == "en": ok(not any(re.search(r"[ěščřžýáíéůúа-я]", x, re.I) for x in g), "čeština v anglické jednotce", u, g)
            r = pg.evaluate("()=>[1,45,60,95,600].map(m=>[m,casMin(fmtMin(m)),mins('≈ '+fmtMin(m)),casMin(casTxt('≈ 1 h 10 min'))])")
            ok(all(a == b == c and d == 70 for a, b, c, d in r), "čas se přečte zpátky", ui, r)
        pg.evaluate("()=>{S.lang='ru';save()}"); pg.reload(); pg.wait_for_timeout(500)
        r = pg.evaluate("()=>[2,3,5].map(n=>qty(n,unitTr('stroužek'),1)).concat([fmtMin(70)])")
        ok(r == ["2 зубчика", "3 зубчика", "5 зубчиков", "1 ч 10 мин"], "ruské tvary", r)
        r = pg.evaluate("""()=>{const w={ing:[['S',[[2,'lžíce','oil']]]],st:[['P',['Add the oil and mix it with the flour.']]]};fillAmts(w);return w.st[0][1][0]}""")
        ok("2 tbsp" in r, "množství v anglickém postupu česky", r)
        pg.evaluate("()=>{S.lang='cs';S.tc={};S.tr={};save()}")
        # názvy surovin ze slovníku: chyby nalezené čtením (ruské skloňování, „drcený“ pepř, olej bez chuti, zdvojené „nebo“)
        r = pg.evaluate("""async()=>{const o=[];for(const [lg,t] of [['en','Black pepper (crushed)'],['en','Raisins (or sultanas)'],['en','Grape tomatoes (or cherry tomatoes, halved)'],['ru','Масло растительное (без запаха и вкуса)'],['ru','Черный чай'],['en','Garlic (crushed)']]){const x=nameCsX(t,lg,null);o.push(x&&x.n)}
          return o}""")
        ok(r == ["Černý pepř (drcený)", "Rozinky", "Cherry rajčata (půlená)", "Olej (bez chuti a vůně)", "Černý čaj", "Česnek (prolisovaný)"], "názvy surovin česky", r)
        pg.evaluate("()=>{S.lang='ru';save()}"); pg.reload(); pg.wait_for_timeout(500)
        r = pg.evaluate("async()=>[await trIngName('Vejce (pokojové teploty)','ru'),unitTr('hrnek'),unitTr('vrch. lžíce')]")
        pg.evaluate("()=>{S.lang='cs';save()}"); pg.reload(); pg.wait_for_timeout(500)
        ok(r == ["Яйца (комнатной температуры)", "стакан", "ст. л. с горкой"], "názvy surovin rusky", r)
        # widget Košík: počet a popisek vždy podle hlavního Košíku, dokud není vybraný jiný seznam
        pg.evaluate("()=>{window.__W=[];window.Capacitor={Plugins:{CartWidget:{set:d=>{__W.push(d);return Promise.resolve()}}}}}")
        rnd = random.Random(7)
        for kolo in range(30):
            m, v, vyb = rnd.randint(0, 30), rnd.randint(0, 30), rnd.choice(["", "l1", "smazany"])
            r = pg.evaluate("async([m,v,w])=>{__W.length=0;WIDK='';S.cart=Array.from({length:m},(_,i)=>({n:'a'+i}));S.lists=[{id:'l1',n:'Chata',a:Array.from({length:v},(_,i)=>({n:'b'+i}))}];S.wl=w;save();await new Promise(r=>setTimeout(r,450));return[__W.length,__W[0]&&__W[0].label,__W[0]&&__W[0].png.slice(0,22),WIDK]}", [m, v, vyb])
            n, lab = (v, "Chata") if vyb == "l1" else (m, "Košík")
            ok(r == [1, lab, "data:image/png;base64,", f"{min(n, 21)}|{lab}"], "widget sleduje správný seznam", m, v, vyb, r)
        pg.evaluate("()=>{WIDN=1;CLID='l1';S.wl='';location.hash='';location.hash='cart'}"); pg.wait_for_timeout(300)
        pg.evaluate("()=>cartview()"); pg.click("#cwid")
        ok(pg.evaluate("S.wl") == "l1" and pg.query_selector("#cwon") is not None, "výběr seznamu pro widget")
        pg.evaluate("()=>{window.__MIN=0;window.Capacitor.Plugins.App={minimizeApp:()=>{__MIN++}};window.Capacitor.Plugins.CartWidget.pin=()=>Promise.resolve({ok:false});location.hash='set'}"); pg.wait_for_timeout(300)
        pg.click('[data-go="wid"]'); pg.wait_for_timeout(300); pg.click('#wsel input[value=""]')
        ok(pg.evaluate("S.wl") == "", "widget zpátky na hlavní Košík v nastavení")
        pg.click("#wadd"); pg.wait_for_timeout(200); ok("Widgety" in pg.inner_text("#wmsg"), "když telefon neumí widget přidat, poradí jak")
        for z_widgetu in (1, 0):
            pg.evaluate("()=>{location.hash=''}"); pg.wait_for_timeout(200); pg.evaluate("()=>{location.hash='cart'}"); pg.wait_for_timeout(200)
            pg.evaluate("z=>{__MIN=0;FROMW=z}", z_widgetu); pg.click("[data-back]"); pg.wait_for_timeout(300)
            ok(pg.evaluate("__MIN") == z_widgetu and pg.evaluate("location.hash") != "#cart", "Zpět po otevření z widgetu vrací na plochu", z_widgetu)
        # seznam na ploše: data odpovídají seznamu a odškrtnutí z plochy se vrátí do správné položky
        pg.evaluate("()=>{window.__L=[];window.__Q=[];Object.assign(Capacitor.Plugins.CartWidget,{setList:d=>{__L.push(JSON.parse(d.json));return Promise.resolve()},ticks:()=>Promise.resolve({json:JSON.stringify(__Q.splice(0))})})}")
        for kolo in range(40):
            r = pg.evaluate("""async([seed])=>{let s=seed;const rnd=n=>(s=(s*16807)%2147483647)%n;
              const mk=p=>Array.from({length:rnd(12)},(_,i)=>({n:p+i,d:rnd(2)}));S.cart=mk('a');S.lists=[{id:'l1',n:'Chata',a:mk('b')}];S.wl=rnd(2)?'l1':'';
              const w=widData(),src=S.wl?S.lists[0].a:S.cart;
              const same=w.id===S.wl&&w.items.length===src.length&&src.every(x=>w.items.some(y=>y.n===x.n&&y.d===(x.d?1:0)));
              const all=[...S.cart.map(x=>['',x]),...S.lists[0].a.map(x=>['l1',x])];const want=new Map(all.map(([l,x])=>[l+x.n,x.d?1:0]));
              for(let i=0;i<5&&all.length;i++){const [l,x]=all[rnd(all.length)],d=rnd(2);__Q.push({l,n:x.n,d});want.set(l+x.n,d)}
              __Q.push({l:'smazany',n:'a0',d:1});await widTicks();
              return[same,all.every(([l,x])=>(x.d?1:0)===want.get(l+x.n))]}""", [kolo * 13 + 5])
            ok(r == [True, True], "widget se seznamem: data a odškrtnutí", kolo, r)
        # vložený recept: věty postupu s výčtem surovin a množství nesmí skončit v surovinách (hlášená chyba: vývar)
        rv = pg.evaluate("async t=>{const d=await detText(t);const w={ing:d.ing,st:d.st};fillAmts(w);return[d.ing[0][1].length,w.st[0][1].join('\\n'),d.ing[0][1].map(x=>x[2]).join('|')]}", open(os.path.join(os.path.dirname(__file__), "vyvar.txt")).read())
        ok(rv[0] == 19 and rv[1].count("\n") == 5 and "700 g mrkve" in rv[1] and "250 g žampionů" in rv[1] and "Nakrájej" not in rv[2], "výčet v postupu zůstal v postupu", rv)
        ok("(4 ks)" not in rv[1] and "(8 ks)" not in rv[1] and "(500 g)" not in rv[1], "do kroků se nepřidává zbytečné množství", rv[1])
        pg.evaluate("()=>{delete window.Capacitor;WIDN=0;S.wl='';S.lists=[];S.cart=[];CLID='';save()}")
        ok(not errs, "chyby JavaScriptu", errs[:5]); b.close()
    print(f"kontrol {tot}, chyb {bad}"); return 1 if bad else 0
sys.exit(main())
