# Automatický test Receptáře ve skutečném Android emulátoru (WebView přes CDP)
import json, time, base64, os, sys, subprocess, urllib.request
import websocket

OUT = "shots"; os.makedirs(OUT, exist_ok=True)
def adb(*a): return subprocess.run(["adb", *a], capture_output=True, text=True, errors="replace").stdout

def connect():
    for n in range(60):
        if n and n % 8 == 0: print("spouštím appku znovu"); adb("shell", "am", "start", "-n", "cz.darkwest.receptar/.MainActivity"); time.sleep(6)
        socks = [l.split()[-1].lstrip("@") for l in adb("shell", "cat", "/proc/net/unix").splitlines() if "webview_devtools_remote" in l]
        if socks:
            adb("forward", "tcp:9222", "localabstract:" + socks[0])
            try:
                pages = json.load(urllib.request.urlopen("http://localhost:9222/json", timeout=5))
                pg = [p for p in pages if p.get("type") == "page"]
                if pg: return websocket.create_connection(pg[0]["webSocketDebuggerUrl"], timeout=240, suppress_origin=True)
            except Exception as e: print("čekám na WebView", e)
        else: print("žádný webview socket, pid:", adb("shell", "pidof", "cz.darkwest.receptar").strip())
        time.sleep(2)
    sys.exit("WebView nenalezen")

WS = [connect()]; MID = [0]
def cdp(method, _retry=1, **params):
    MID[0] += 1; i = MID[0]
    try:
        WS[0].send(json.dumps({"id": i, "method": method, "params": params}))
        while True:
            m = json.loads(WS[0].recv())
            if m.get("id") == i: return m.get("result", {})
    except Exception as e:
        print("spojení spadlo, znovu:", e); time.sleep(3); WS[0] = connect()
        cdp("Runtime.enable", _retry=0); cdp("Page.enable", _retry=0)
        if _retry: return cdp(method, _retry=0, **params)
        return {}
def reload():
    try: cdp("Page.reload", _retry=0)
    except Exception: pass
    time.sleep(5)
    try: WS[0].close()
    except Exception: pass
    WS[0] = connect(); cdp("Runtime.enable"); cdp("Page.enable")
def js(expr):
    r = cdp("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
    if r.get("exceptionDetails"): print("JS výjimka:", json.dumps(r["exceptionDetails"], ensure_ascii=False)[:600])
    if not r: print("prázdná odpověď CDP")
    return r.get("result", {}).get("value")
def shot(name):
    d = cdp("Page.captureScreenshot", format="png")
    open(f"{OUT}/{name}.png", "wb").write(base64.b64decode(d["data"]))

HOOK = """(()=>{if(window.__T)return;window.__T=1;window.__errs=[];addEventListener('error',e=>__errs.push('ERR '+e.message+' @'+(e.lineno||'')));addEventListener('unhandledrejection',e=>__errs.push('REJ '+(e.reason&&e.reason.message||e.reason)));const ce=console.error;console.error=(...a)=>{__errs.push('CON '+a.join(' '));ce(...a)}})()"""
print("připojeno"); cdp("Runtime.enable"); print("runtime ok"); cdp("Page.enable"); print("page ok")
report = {"steps": [], "problems": []}
def ui_tap(rx, tries=40):
    import re as _re
    for _ in range(tries):
        x = adb("exec-out", "uiautomator", "dump", "/dev/tty")
        for m in _re.finditer(r'<node[^>]*?text="([^"]*)"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', x):
            if _re.search(rx, m.group(1), _re.I):
                cx=(int(m.group(2))+int(m.group(4)))//2; cy=(int(m.group(3))+int(m.group(5)))//2
                adb("shell","input","tap",str(cx),str(cy)); return m.group(1)
        time.sleep(1.5)
    return None
def ashot(name): open(f"{OUT}/{name}.png","wb").write(subprocess.run(["adb","exec-out","screencap","-p"],capture_output=True).stdout)
def vcode():
    import re as _re
    m=_re.search(r"versionCode=(\d+)", adb("shell","dumpsys","package","cz.darkwest.receptar")); return int(m.group(1)) if m else None
if os.environ.get("MODE")=="upd":
    R={}; P=report["problems"]
    URL="https://github.com/Darkwest21/receptar/releases/download/e2e/receptar-e2e.apk"
    R["vc_before"]=vcode(); R["ver_before"]=js("VER")
    js("""(()=>{S.cart=[{k:'mleko',n:'Mléko',q:2,u:'l',d:0,g:'food',nt:'E2E'}];S.mine=(S.mine||[]);if(!S.mine.some(r=>r.id==='e2e'))S.mine.push({id:'e2e',n:'E2E test recept',k:['ostatni'],t:[],por:2,hue:10,ing:[['Suroviny',[[1,'ks','test']]]],st:[['Postup',['krok']]]});save();R.push&&0})()""")
    reload(); js(HOOK)
    R["seed"]=js("JSON.stringify({cart:S.cart.length,mine:S.mine.length})")
    # 1) bez povolení -> appka má poslat do nastavení
    adb("shell","appops","set","cz.darkwest.receptar","REQUEST_INSTALL_PACKAGES","deny"); time.sleep(1)
    js("location.hash='set'"); time.sleep(1.5)
    js(f"""S.upd={{t:Date.now(),n:999999,tag:'e2e',ver:'E2E',sz:35000000,url:{json.dumps(URL)}}};save();updSheet()"""); time.sleep(1); shot("upd_1_sheet")
    js("setTimeout(()=>document.querySelector('#upgo').click(),50)"); time.sleep(5); ashot("upd_2_settings")
    R["perm_msg"]=adb("shell","dumpsys","activity","activities").count("MANAGE_UNKNOWN_APP_SOURCES")>0 or "Install unknown" in adb("exec-out","uiautomator","dump","/dev/tty")
    adb("shell","input","keyevent","4"); time.sleep(3)
    # 2) s povolením -> stáhnout a nainstalovat
    adb("shell","appops","set","cz.darkwest.receptar","REQUEST_INSTALL_PACKAGES","allow"); time.sleep(1)
    adb("shell","am","start","-n","cz.darkwest.receptar/.MainActivity"); time.sleep(3)
    try: WS[0].close()
    except Exception: pass
    WS[0]=connect(); cdp("Runtime.enable"); js(HOOK)
    js(f"""S.upd={{t:Date.now(),n:999999,tag:'e2e',ver:'E2E',sz:35000000,url:{json.dumps(URL)}}};save();location.hash='set';setTimeout(()=>{{updSheet();setTimeout(()=>document.querySelector('#upgo').click(),500)}},800)""")
    prog=[]
    for i in range(40):
        time.sleep(2)
        try: m=js("(document.querySelector('#upmsg')||{}).textContent||''")
        except Exception: m="?"
        prog.append(m)
        if i==3: ashot("upd_3_download")
        if "Potvrď" in str(m) or "nepovedlo" in str(m): break
        if "packageinstaller" in adb("shell","dumpsys","window","displays").lower(): break
    R["progress"]=list(dict.fromkeys(prog))[:12]
    time.sleep(3)
    open(f"{OUT}/upd_4_confirm.png","wb").write(subprocess.run(["adb","exec-out","screencap","-p"],capture_output=True).stdout)
    R["tapped"]=ui_tap(r"^(update|install|aktualizovat|instalovat|nainstalovat)$")
    for i in range(40):
        time.sleep(2)
        v=vcode()
        if v and R["vc_before"] and v>R["vc_before"]: break
    R["vc_after"]=vcode()
    time.sleep(3)
    open(f"{OUT}/upd_5_after.png","wb").write(subprocess.run(["adb","exec-out","screencap","-p"],capture_output=True).stdout)
    nt=adb("shell","dumpsys","notification","--noredact")
    R["notif"]=("7707" in nt) or ("aktualiz" in nt.lower()) or ("updated" in nt.lower())
    adb("shell","cmd","statusbar","expand-notifications"); time.sleep(2)
    open(f"{OUT}/upd_6_notif.png","wb").write(subprocess.run(["adb","exec-out","screencap","-p"],capture_output=True).stdout)
    adb("shell","cmd","statusbar","collapse")
    R["notif_open"]=ui_tap(r"aktualiz|updated|обновл",3)
    time.sleep(2)
    adb("shell","am","start","-n","cz.darkwest.receptar/.MainActivity"); time.sleep(6)
    try: WS[0].close()
    except Exception: pass
    WS[0]=connect(); cdp("Runtime.enable"); js(HOOK)
    R["after"]=js("JSON.stringify({ver:VER,cart:(S.cart||[]).map(x=>x.n+'|'+(x.nt||'')),mine:(S.mine||[]).some(r=>r.id==='e2e'),hash:location.hash})")
    R["files_cache"]=adb("shell","run-as","cz.darkwest.receptar","ls","cache")
    R["downloads"]=adb("shell","ls","/sdcard/Download")
    ashot("upd_7_app")
    if not (R["vc_after"] and R["vc_before"] and R["vc_after"]>R["vc_before"]): P.append("aktualizace se nenainstalovala")
    if "E2E" not in str(R.get("after")): P.append("data po aktualizaci chybí")
    if not R["notif"]: P.append("oznámení po aktualizaci nepřišlo")
    report["upd"]=R
    json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1)
    print("UPD", json.dumps(R, ensure_ascii=False)); sys.exit(0)
if os.environ.get("MODE")=="det":
    # detektor na skutečném Androidu: čtení fotek (ML Kit + přibalený Tesseract) a vložený text, všechno BEZ internetu
    P=report["problems"]; out={}
    js(HOOK); adb("shell","svc","wifi","disable"); adb("shell","svc","data","disable"); time.sleep(4)
    print("offline:", js("navigator.onLine"), adb("shell","ping","-c","1","-W","2","8.8.8.8").strip().splitlines()[-1:])
    D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"foto")
    FOTO_JS="""window.__foto=async(names)=>{location.hash='';await new Promise(r=>setTimeout(r,400));draft=null;ADDSHOW=0;location.hash='add';for(let i=0;i<40&&!document.querySelector('#pof');i++)await new Promise(r=>setTimeout(r,100));
 const dt=new DataTransfer();names.forEach((n,i)=>{const b=atob(window.__IMG[n]),u=new Uint8Array(b.length);for(let k=0;k<b.length;k++)u[k]=b.charCodeAt(k);dt.items.add(new File([u],n+'.jpg',{type:'image/jpeg',lastModified:1000+i}))});
 const el=document.querySelector('#pof'),t0=Date.now();el.files=dt.files;el.dispatchEvent(new Event('change'));
 while(Date.now()-t0<200000){await new Promise(r=>setTimeout(r,250));if(location.hash==='#e-new'&&document.querySelector('#detb'))break;const pe=document.querySelector('#pe');if(pe&&/Zkontroluj text|nenašel|nepovedlo|Telefon si/i.test(pe.textContent))break}
 await new Promise(r=>setTimeout(r,400));const pe=document.querySelector('#pe'),d=location.hash==='#e-new';
 return JSON.stringify({ms:Date.now()-t0,h:location.hash,pe:pe?pe.textContent:'',info:(document.querySelector('#detb p')||{}).textContent||'',txt:d?ADDTX:(document.querySelector('#pt')||{}).value,log:(typeof LOG!=='undefined'?LOG:[]).slice(-6)})};window.__IMG={};1"""
    js(FOTO_JS)
    EXP={"kniha-2-sloupce":("cs",8,4),"tabulka-kniha":("cs",6,3),"cislovane-kroky-3-sloupce":("",5,3),"anglicka-kniha":("en",5,3),"screenshot-ig":("",4,2),"azbuka-ru_snimek":("ru",4,2),"azbuka-uk_dark":("uk",5,1),"azbuka-ru_light":("ru",5,1),"azbuka-uk_light":("uk",5,1)}
    for n,(lg,ni,ns) in EXP.items():
        b64=base64.b64encode(open(os.path.join(D,n+".jpg"),"rb").read()).decode()
        js("window.__IMG["+json.dumps(n)+"]='"+b64+"';1")
        r=json.loads(js("__foto(["+json.dumps(n)+"])") or "{}"); 
        ed=json.loads(js("""JSON.stringify((()=>{const q=s=>[...document.querySelectorAll(s)];return{n:(document.querySelector('#app input')||{}).value||'',v:q('#app input').map(x=>x.value).filter(Boolean).slice(0,70),t:q('#app textarea').map(x=>x.value).slice(0,20)}})())""") or "{}")
        d=json.loads(js("JSON.stringify((()=>{const d=detD().text(ADDTX||'');return{n:d.n,lg:d.lg,conf:d.conf,ing:d.ing,st:d.st,por:d.por,cas:d.cas}})())") or "{}")
        r["editor"]=ed; r["znovu"]=d; out[n]=r; ashot("det-"+n)
        gi=sum(len(g[1]) for g in d.get("ing",[])); gs=sum(len(g[1]) for g in d.get("st",[]))
        print("FOTO",n,r.get("ms"),"ms",r.get("h"),"|",r.get("info") or r.get("pe"),"|",d.get("lg"),gi,gs)
        print(json.dumps(r,ensure_ascii=False)[:3500])
        if r.get("h")!="#e-new": P.append("fotka se neotevřela v editoru: "+n)
        elif lg and d.get("lg")!=lg or gi<ni or gs<ns: P.append(f"fotka přečtena špatně: {n} {d.get('lg')} {gi}/{gs}")
    # dvě fotky najednou
    r=json.loads(js("__foto(['azbuka-ru_light','azbuka-uk_light'])") or "{}"); print("DVĚ FOTKY",json.dumps(r,ensure_ascii=False)[:600])
    # recept poslaný přes Sdílet
    adb("shell","am start -a android.intent.action.SEND -t text/plain --es android.intent.extra.TEXT 'Palačinky od babičky. Suroviny: 2 vejce, 250 ml mléka, 150 g hladké mouky, špetka soli. Postup: Vejce rozšlehej s mlékem a solí. Přidej mouku a vymíchej hladké těsto. Smaž na pánvi z obou stran.' -n cz.darkwest.receptar/.MainActivity")
    time.sleep(6); h=js("location.hash+' | '+((document.querySelector('#detb p')||{}).textContent||'')"); print("SDÍLENÝ TEXT",h); ashot("det-sdileny")
    if "#e-new" not in str(h): P.append("sdílený recept se neotevřel v editoru: "+str(h))
    # nákupní seznam poslaný přes Sdílet (rusky)
    js("S.cart=[];save();1")
    adb("shell","am start -a android.intent.action.SEND -t text/plain --es android.intent.extra.TEXT 'Список покупок: • Фарш говяжий 1 кг • Яйца 10 шт • Масло сливочное • Сметана 20%' -n cz.darkwest.receptar/.MainActivity")
    time.sleep(8); c=js("location.hash+' | '+JSON.stringify((S.cart||[]).map(x=>[x.n,x.q,x.u]))"); print("SDÍLENÝ SEZNAM",c); ashot("det-kosik")
    if "#cart" not in str(c) or "Máslo" not in str(c): P.append("sdílený nákupní seznam nešel do košíku: "+str(c))
    e=js("JSON.stringify(window.__errs||[])"); print("chyby JS:",e)
    if e and e!="[]": P.append("chyby JS: "+str(e)[:300])
    # ruština v appce po tom, co se dřív uložil špatně (latinkou) přečtený recept: tak to měla žena na Samsungu
    n="azbuka-ru_snimek"; IMG="window.__IMG["+json.dumps(n)+"]='"+base64.b64encode(open(os.path.join(D,n+".jpg"),"rb").read()).decode()+"';1"
    js(IMG)
    bad=json.loads(js("(async()=>JSON.stringify(ocrL(await LAI().ocr({image:'data:image/jpeg;base64,'+__IMG['"+n+"']})).map(l=>l.t)))()") or "[]")
    print("LATINKOU:",json.dumps(bad,ensure_ascii=False)[:900])
    js("S.lang='ru';S.mine=[{id:'spatny',n:'Hrpefimehtbl',k:[],t:[],por:4,cas:'',sub:'',hue:0,ing:[['Suroviny',"+json.dumps([[None,"",x] for x in bad],ensure_ascii=False)+"]],st:[['Postup',["+json.dumps(" ".join(bad),ensure_ascii=False)+"]]]}];save();setTimeout(()=>location.reload(),100);1")
    time.sleep(8); js(HOOK); js(FOTO_JS)
    for n,lg,ni,ns in (("azbuka-ru_snimek","ru",4,2),("kniha-2-sloupce","cs",8,4)):
        js("window.__IMG["+json.dumps(n)+"]='"+base64.b64encode(open(os.path.join(D,n+".jpg"),"rb").read()).decode()+"';1")
        r=json.loads(js("__foto(["+json.dumps(n)+"])") or "{}"); ashot("det-po-spatnem-"+n)
        d=json.loads(js("JSON.stringify((()=>{const d=detD().text(ADDTX||'');return{lg:d.lg,ing:d.ing,st:d.st}})())") or "{}")
        ed=json.loads(js("JSON.stringify([...document.querySelectorAll('#app textarea')].map(x=>x.value))") or "[]")
        gi=sum(len(g[1]) for g in d.get("ing",[])); gs=sum(len(g[1]) for g in d.get("st",[]))
        print("PO ŠPATNÉM",n,r.get("h"),d.get("lg"),gi,gs,json.dumps(ed,ensure_ascii=False)[:900],json.dumps(r.get("log"),ensure_ascii=False)[:900])
        out["po-spatnem-"+n]={"r":r,"d":d,"ed":ed}
        if r.get("h")!="#e-new" or d.get("lg")!=lg or gi<ni or gs<ns: P.append(f"po špatném receptu přečteno špatně: {n} {d.get('lg')} {gi}/{gs}")
        t=" ".join(ed)
        if "ru" in lg and ("Добавьте" in t or "500 г" not in t or "plechovka" in t): P.append("ruský postup: cizí text nebo české jednotky: "+t[:300])
    # po fotce musí být v hlášení oboje čtení
    js("window.__IMG['azbuka-ru_snimek']='"+base64.b64encode(open(os.path.join(D,"azbuka-ru_snimek.jpg"),"rb").read()).decode()+"';1"); js("__foto(['azbuka-ru_snimek'])")
    rep=str(js("reportText('')")); print("HLÁŠENÍ",len(rep.encode()),"bajtů\n"+rep)
    if not ("latinkou" in rep and "azbukou (použito)" in rep and "Тесто" in rep and len(rep.encode())<=4096): P.append("v hlášení chybí text z fotky nebo je moc dlouhé")
    e=js("JSON.stringify(window.__errs||[])")
    if e and e!="[]": P.append("chyby JS po obnovení: "+str(e)[:300])
    adb("shell","svc","wifi","enable"); adb("shell","svc","data","enable")
    report["det"]=out; json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1)
    print("PROBLÉMY:",json.dumps(P,ensure_ascii=False)); sys.exit(1 if P else 0)
if os.environ.get("MODE")=="hled":
    # vyhledávače přes nativní síť telefonu + skutečné hledání v appce
    js(HOOK); out={}
    r=js("""(async()=>{const o=[];for(const e of ENG){SDBG=[];const t0=Date.now();const L=await engine(e,'recept svíčková na smetaně').catch(x=>[]);const d=SDBG[0]||{};o.push({e:e[0],n:L.length,ms:Date.now()-t0,status:d.status,len:d.len,title:d.title,chyba:d.chyba,text:L.length?'':(d.text||'').slice(0,160),metoda:d.metoda,ex:L.slice(0,3).map(x=>x.name.slice(0,50)+' · '+x.sub)})}return JSON.stringify(o)})()""")
    for x in json.loads(r or "[]"): print("VYHLEDÁVAČ",json.dumps(x,ensure_ascii=False))
    out["eng"]=r
    js("""(()=>{const C=window.Capacitor,o=C.nativePromise.bind(C);window.__net=[];C.nativePromise=(p,m,a)=>{const t0=performance.now(),r=o(p,m,a);if(p==='CapacitorHttp'){const e={u:a.url,t0:Math.round(t0)};__net.push(e);r.then(x=>{e.t1=Math.round(performance.now());e.n=(x&&x.data||'').length;e.s=x.status},x=>{e.t1=Math.round(performance.now());e.err=String(x&&x.message||x).slice(0,60)})}return r};
 window.__lt=[];try{new PerformanceObserver(l=>l.getEntries().forEach(x=>__lt.push([Math.round(x.startTime),Math.round(x.duration)]))).observe({entryTypes:['longtask']})}catch(e){}
 const _e=window.engine;window.__eng=[];window.engine=async(e,q)=>{const t0=performance.now(),r=await _e(e,q),i=SDBG.slice().reverse().find(x=>x.q===q&&x.engine===e[0])||{};__eng.push({e:e[0],q:q.slice(0,160),t:Math.round(t0),ms:Math.round(performance.now()-t0),n:r.length,st:i.status,len:i.len,ti:i.title,ch:i.chyba,tx:i.text,pr:i.preskoceno});return r};return 1})()""")
    def profil(pr):
        N={n["id"]:n for n in pr["nodes"]}; par={c:n["id"] for n in pr["nodes"] for c in n.get("children",[])}; v={}
        for i,d in zip(pr["samples"],pr["timeDeltas"]): v[i]=v.get(i,0)+d
        nm=lambda n:(n["callFrame"]["functionName"] or "(anon)")+":"+str(n["callFrame"]["lineNumber"]+1)+(" "+n["callFrame"]["url"][-24:] if "index" not in n["callFrame"]["url"] and n["callFrame"]["url"] not in("","https://localhost/") else "")
        S={};T={}
        for i,x in v.items():
            S[nm(N[i])]=S.get(nm(N[i]),0)+x; seen=set(); j=i
            while j is not None:
                k=nm(N[j])
                if k not in seen: seen.add(k); T[k]=T.get(k,0)+x
                j=par.get(j)
        P={}
        for n in pr["nodes"]:
            for t in n.get("positionTicks",[]): k=nm(n)+" ř."+str(t["line"]); P[k]=P.get(k,0)+t["ticks"]
        print("PROFIL řádky"," | ".join(f"{x} {k}" for k,x in sorted(P.items(),key=lambda z:-z[1])[:30]))
        for t,D in (("vlastní",S),("včetně volaných",T)): print("PROFIL",t," | ".join(f"{x/1000:.0f} ms {k}" for k,x in sorted(D.items(),key=lambda z:-z[1])[:26]))
    print("JÁDRO",js("""(()=>{const t=f=>{const a=performance.now();f();return Math.round((performance.now()-a)*10)/10},S='2 lžíce hladké mouky – мука 200 г';let x=0;return JSON.stringify({ua:(navigator.userAgent.match(/Chrome\\/[\\d.]+/)||[])[0],smycka:t(()=>{for(let i=0;i<3e7;i++)x=(x+i)%1000}),pL_iu:t(()=>{for(let i=0;i<5;i++)new RegExp('^\\\\p{L}+x'+i,'iu').exec(S)}),vycet_iu:t(()=>{for(let i=0;i<5;i++)new RegExp('^[a-zß-öø-ɏа-ԯ]+x'+i,'iu').exec(S)}),fromBase64:!!Uint8Array.fromBase64})})()"""))
    first=1; cdp("Profiler.enable"); cdp("Profiler.setSamplingInterval",interval=1000)
    for q in ["svíčková","сырники","trhané maso přes noc naložené, pomalu pečené","losos v troubě"]:
        if first: cdp("Profiler.start")
        r=js("""(async q=>{IV=null;S.idepth=1;S.fo=1;location.hash='';await new Promise(r=>setTimeout(r,300));location.hash='insp';for(let i=0;i<50&&!document.querySelector('#ii');i++)await new Promise(r=>setTimeout(r,100));
 const t0=Date.now();document.querySelector('#ii').value=q;document.querySelector('#ig').click();await new Promise(r=>setTimeout(r,1500));
 let first=null;while(Date.now()-t0<150000){await new Promise(r=>setTimeout(r,200));if(first==null&&document.querySelector('#ir .rcw'))first=Date.now()-t0;const m=document.querySelector('#im');if(m&&!m.classList.contains('busy')&&!document.querySelector('#in').disabled)break}
 return JSON.stringify({ms:Date.now()-t0,first:first,mb:netMB(IV.b0),chk:IV.checked,m:document.querySelector('#im').textContent,eng:SDBG.map(x=>x.engine+' '+x.nalezeno+(x.chyba?' '+x.chyba:'')+(x.preskoceno?' přeskočeno':'')),P:(document.querySelector('#ir').pick||[]).map(x=>x.d.n+' · '+hostOf(x.d.src||'')+' · '+(x.d.rt?'★'+x.d.rt.v+'/'+x.d.rt.c:'-')+' · '+(x.d.lg||'cs')+(x.miss.length?' POZOR '+x.miss.join(', '):''))})})("""+json.dumps(q)+")")
        if first: first=0; profil(cdp("Profiler.stop").get("profile",{"nodes":[],"samples":[],"timeDeltas":[]}))
        tl=json.loads(js("""(()=>{const t0=window.__t0||0;const o={eng:__eng.splice(0),net:__net.splice(0),lt:__lt.splice(0)};return JSON.stringify(o)})()""") or "{}")
        d=json.loads(r or "{}"); print("ZÁTĚŽ",q,"dlouhé úlohy",sum(x[1] for x in tl.get("lt",[])),"ms, nejdelší",sorted([x[1] for x in tl.get("lt",[])])[-6:],"požadavků",len(tl.get("net",[])))
        z=min([x["t0"] for x in tl.get("net",[])] or [0])
        for x in tl.get("eng",[]): print("   VYHL",x["t"]-z,"+",x["ms"],json.dumps({k:v for k,v in x.items() if k not in("t","ms") and v not in(None,"")},ensure_ascii=False))
        for x in tl.get("net",[]): print("   SÍŤ",x["t0"]-z,"→",(x["t1"]-z) if x.get("t1") else "?",x.get("s") or x.get("err"),round((x.get("n") or 0)/1370),"kB",x["u"][:110])
        print("HLEDÁM",q,d.get("ms"),"ms",d.get("mb"),"první karta",d.get("first"),"ms","stránek",d.get("chk"),d.get("eng"),d.get("m")); [print("   ",x) for x in d.get("P",[])]
        ashot("hled-"+str(len(out))); out[q]=d
    e=js("JSON.stringify(window.__errs||[])"); print("chyby JS:",e)
    report["hled"]=out; json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1)
    ok=len(json.loads(r or "{}").get("P",[]))>2; print("HLED HOTOVO"); sys.exit(0 if ok else 1)
if os.environ.get("MODE")=="widget":
    R={}; P=report["problems"]
    js(HOOK); js("S.cart=[{n:'Mléko'},{n:'Chléb'},{n:'Vejce'}];save()"); time.sleep(2)
    R["pin"]=js("Capacitor.Plugins.CartWidget.pin().then(r=>r.ok)"); time.sleep(3); ashot("widget_1_dialog")
    R["tap_add"]=ui_tap(r"^(add automatically|add to home screen|add)$",10); time.sleep(3)
    R["count"]=js("Capacitor.Plugins.CartWidget.info().then(r=>r.count)")
    adb("shell","input","keyevent","3"); time.sleep(3); ashot("widget_2_home_3")
    adb("shell","am","start","-n","cz.darkwest.receptar/.MainActivity"); time.sleep(3)
    js("location.hash='';for(let i=0;i<14;i++)S.cart.push({n:'Věc '+i});save()"); time.sleep(3)
    adb("shell","input","keyevent","3"); time.sleep(3); ashot("widget_3_home_17")
    R["tap_widget"]=ui_tap("^Košík$",10); time.sleep(5); ashot("widget_4_open")
    try: WS[0].close()
    except Exception: pass
    WS[0]=connect(); cdp("Runtime.enable")
    R["hash"]=js("location.hash")
    adb("shell","input","keyevent","4"); time.sleep(3); ashot("widget_5_back")
    R["back_home"]="cz.darkwest.receptar" not in "".join(l for l in adb("shell","dumpsys","activity","activities").splitlines() if "ResumedActivity" in l)
    if not R["back_home"]: P.append("Zpět po otevření z widgetu nevrátilo na plochu")
    adb("shell","am","start","-n","cz.darkwest.receptar/.MainActivity"); time.sleep(3)
    js("location.hash='wid'"); time.sleep(1.5); ashot("widget_6_settings")
    js("S.cart=[{n:'Mléko'},{n:'Chléb'},{n:'Vejce',q:10,u:'ks'},{n:'Máslo'}];delete S.wl;location.hash='';save()"); time.sleep(2)
    R["pin_list"]=js("Capacitor.Plugins.CartWidget.pin({list:true}).then(r=>r.ok)"); time.sleep(3)
    R["tap_add2"]=ui_tap(r"^(add automatically|add to home screen|add)$",10); time.sleep(3)
    R["lists"]=js("Capacitor.Plugins.CartWidget.info().then(r=>r.lists)")
    adb("shell","input","keyevent","3"); time.sleep(3)
    for p in range(3):
        if ui_tap("^Chléb$",4): R["tick"]=p; break
        adb("shell","input","swipe","900","1000","100","1000","300"); time.sleep(2)
    time.sleep(2); ashot("widget_7_list_ticked")
    adb("shell","am","start","-n","cz.darkwest.receptar/.MainActivity"); time.sleep(4)
    R["ticked_in_app"]=js("S.cart.filter(x=>x.d).map(x=>x.n).join()")
    js("S.cart.find(x=>x.n==='Chléb').d=0;S.cart.push({n:'Banány'});save()"); time.sleep(2)
    adb("shell","input","keyevent","3"); time.sleep(3); ashot("widget_8_list_synced")
    if R["ticked_in_app"]!="Chléb": P.append("odškrtnutí z plochy se nepropsalo: "+str(R["ticked_in_app"]))
    R["log"]=js("LOG.filter(x=>/widget/.test(x)).join(' | ')")
    if not R["count"]: P.append("widget se nepřidal")
    if R["hash"]!="#cart": P.append("ťuknutí neotevřelo Košík: "+str(R["hash"]))
    if R["log"]: P.append(R["log"])
    print(json.dumps({"R":R,"P":P},ensure_ascii=False,indent=1)); sys.exit(1 if P else 0)
if os.environ.get("MODE")=="tk":
    res=js("""(async()=>{const T=ms=>new Promise((_,k)=>setTimeout(()=>k(new Error('timeout')),ms));const o={};
 for(const [q,site] of [['těhotnej kuchař guláš',''],['těhotnej kuchař','denik.cz'],['těhotnej kuchař recept','']]){const k=q+'@'+site;o[k]={};try{const r=await Promise.race([webSearch(q,site),T(60000)]);o[k].links=(r||[]).slice(0,6).map(x=>x.id);
  for(const u of o[k].links.slice(0,3)){try{const d=await Promise.race([urlImport(u),T(40000)]);o[k].imp=(o[k].imp||[]).concat([d.n+' | ing '+d.ing.flatMap(g=>g[1]).length+' | st '+d.st.flatMap(g=>g[1]).length])}catch(e){o[k].imp=(o[k].imp||[]).concat(['ERR '+u+' '+JSON.stringify(e).slice(0,80)])}}}catch(e){o[k].e=JSON.stringify(e).slice(0,200)}}
 return JSON.stringify(o)})()""")
    print("TK",res); report["tk"]=res
    json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1)
    print("TK DONE"); sys.exit(0)
if os.environ.get("MODE")=="share":
    out={}
    res=js("""(async()=>{const o={};for(const eu of ['https://www.instagram.com/p/C/embed/captioned/','https://www.instagram.com/p/C/']){try{const h=await hget(eu);const doc=new DOMParser().parseFromString(h,'text/html');o['raw '+eu]={len:h.length,title:doc.title,cap:!!doc.querySelector('.Caption'),ogd:((doc.querySelector('meta[property="og:description"]')||{}).content||'').slice(0,150),img:!!doc.querySelector('.EmbeddedMediaImage'),login:/login/i.test(h.slice(0,5000))}}catch(e){o['raw '+eu]={err:String(e&&(e.message||e.d)||JSON.stringify(e)).slice(0,200)}}}
 for(const u of ['https://www.instagram.com/p/C/']){try{const d=await igImport(u);o[u]={n:d.n,ing:JSON.stringify(d.ing).slice(0,300),st:JSON.stringify(d.st).slice(0,200),img:!!d.thumb}}catch(e){o[u]={err:JSON.stringify(e).slice(0,300)}}}
 const cap=`Nejlepší banánový chlebíček 🍌\n\n🛒 Ingredience:\n▪️ 3 zralé banány\n▪️ 2 vejce\n▪️ 200 g hladké mouky\n\n👩‍🍳 Postup:\n1. Banány rozmačkejte.\n2. Přidejte vejce a mouku a pečte 50 minut.\n\n#recept`;const p=detD().text(cap);o.parse=JSON.stringify([p.n,p.ing,p.st]).slice(0,500);return JSON.stringify(o)})()""")
    print("SHARE ig",res); out["ig"]=res
    print(adb("shell","am start -a android.intent.action.SEND -t text/plain --es android.intent.extra.TEXT 'https://www.instagram.com/p/C/?igsh=abc' -n cz.darkwest.receptar/.MainActivity"))
    time.sleep(12)
    try:
        connect(); h=js("location.hash+' | '+document.body.innerText.slice(0,300)")
    except Exception as e: h="err "+str(e)
    out["intent_url"]=h; print("SHARE intent",h)
    open(f"{OUT}/share1.png","wb").write(subprocess.run(["adb","exec-out","screencap","-p"],capture_output=True).stdout)
    adb("shell","am","start","-a","android.intent.action.SEND","-t","text/plain","--es","android.intent.extra.TEXT","Palačinky\nSuroviny\n2 vejce\n250 ml mléka\nPostup\n1. Vše smíchej.","-n","cz.darkwest.receptar/.MainActivity")
    time.sleep(6)
    try:
        h2=js("location.hash+' | '+(document.querySelector('#pt')||{}).value")
    except Exception as e: h2="err "+str(e)
    out["intent_text"]=h2; print("SHARE text",h2)
    out["logcat"]=[l for l in adb("logcat","-d").splitlines() if "ShareIn" in l][-10:]
    try: out["applog"]=js("JSON.stringify((typeof LOG!=='undefined'?LOG:[]).slice(-15))")
    except Exception as e: out["applog"]=str(e)
    print("DENÍK",out["applog"]); print("LOGCAT","\n".join(out["logcat"]))
    report["share"]=out
    json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1)
    print("SHARE DONE"); sys.exit(0)
if os.environ.get("MODE")=="soubor":
    # soubor s receptem poslaný přes Sdílet → Receptář, a tlačítko na Novém receptu
    P=report["problems"]; js("(()=>{S.lang='cs';save();location.hash='add'})()"); time.sleep(1.5)
    if not js("!!document.querySelector('#pfb')&&!!document.querySelector('#pff')"): P.append("chybí tlačítko Recept ze souboru")
    shot("soubor-tlacitko"); js("location.hash=''"); time.sleep(.8)
    for mime in ("application/json","application/octet-stream"):
        o=adb("shell","cmd","package","query-activities","--brief","-a","android.intent.action.SEND","-t",mime)
        if "cz.darkwest.receptar" not in o: P.append("appka se nenabízí pro "+mime)
    # skutečné sdílení přes Android: soubor pošle sama appka a v nabídce se vybere Receptář
    txt=open("test/recept_soubor.json",encoding="utf-8").read()
    js("shareFile("+json.dumps(txt)+",'recept-zkouska.json','Recept').catch(e=>logEv('test sdílení: '+e)),1"); time.sleep(5); ashot("soubor-nabidka")
    tap=ui_tap(r"^Receptář$",12); print("NABÍDKA",tap)
    if not tap: P.append("v nabídce Sdílet není Receptář")
    else:
        time.sleep(6)
        try: WS[0].close()
        except Exception: pass
        WS[0]=connect(); cdp("Runtime.enable")
        h=js("location.hash+' | '+((document.querySelector('#bkr')||{}).innerText||'')"); print("SOUBOR",h); shot("soubor-sdileny")
        if "Zkušební koláč ze souboru" not in str(h): P.append("sdílený soubor se nenačetl: "+str(h))
        else:
            js("document.querySelector('#bkr2').click()"); time.sleep(8)
            try: WS[0].close()
            except Exception: pass
            WS[0]=connect(); cdp("Runtime.enable")
            n=js("R.filter(r=>r.n==='Zkušební koláč ze souboru').length+' '+location.hash"); print("PO PŘIDÁNÍ",n); shot("soubor-pridany")
            if not str(n).startswith("1 #r-"): P.append("recept se nepřidal: "+str(n))
    print("DENÍK",js("JSON.stringify(LOG.slice(-10))")); json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1); print("SOUBOR HOTOVO",P); sys.exit(1 if P else 0)
if os.environ.get("MODE")=="odznak":
    # žádný kanál upozornění nesmí dovolit odznak na ikoně
    P=report["problems"]; import re as _re
    js("(async()=>{const T=Capacitor.Plugins.TimerNotif,L=Capacitor.Plugins.LocalNotifications;await T.show({id:11,title:'t',sub:'t',body:'',end:Date.now()+60000,left:0,paused:false,channel:'Časovač'});await T.keepAlive({on:true,text:'x'});await L.schedule({notifications:[{channelId:'info',id:7701,title:'hotovo',body:'x'}]});await T.ring({id:12,at:Date.now()+8000,title:'ring',body:'',chname:'Časovač hotov'});return 1})()")
    adb("shell","input","keyevent","3"); time.sleep(14); js("Capacitor.Plugins.TimerNotif.keepAlive({on:false}).then(()=>1)")
    adb("install","-r","receptar.apk"); time.sleep(8)
    d=adb("shell","dumpsys","notification","--noredact")
    ch={}
    for l in d.splitlines():
        m=_re.search(r"NotificationChannel\{mId='([^']+)'",l); b=_re.search(r"mShowBadge=(\w+)",l); x=_re.search(r"mDeleted=(\w+)",l)
        if m and b: ch[m.group(1)]=(x.group(1) if x else "?",b.group(1))
    print("UKÁZKA",[l.strip()[:600] for l in d.splitlines() if "mId='" in l and "info" in l][:2])
    own={k:v for k,v in ch.items() if k in ("info","upd2","timer_live2","timer_ring3","work_bg2","upd","timer_ring2","timer_live","work_bg")}
    print("KANÁLY",own); report["kanaly"]=own
    for k in ("info","upd2","timer_live2","timer_ring3","work_bg2"):
        if k not in own: P.append("chybí kanál "+k)
        elif own[k][1]!="false": P.append("kanál s odznakem: "+k)
    ashot("odznak"); json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1); print("ODZNAK HOTOVO",P); sys.exit(1 if P else 0)
if os.environ.get("MODE")=="znovu":
    # Android appku opakovaně obnoví (změna velikosti písma) → Sdílet, Zpět i tlačítka časovače musí dál fungovat
    P=report["problems"]; js("(()=>{const s=JSON.parse(localStorage.getItem('receptar')||'{}');s.lang='cs';localStorage.setItem('receptar',JSON.stringify(s))})()"); R=[]
    for i,(fs,w) in enumerate([("1.1",3),("1.0",4),("1.15",5),("1.0",3),("1.1",6),("1.0",4)]):
        adb("shell","settings","put","system","font_scale",fs); time.sleep(w)
        try: WS[0].close()
        except Exception: pass
        WS[0]=connect(); cdp("Runtime.enable"); js("S.cart=[];save();location.hash='';1"); time.sleep(.5)
        adb("shell",f"am start -a android.intent.action.SEND -t text/plain --es android.intent.extra.TEXT 'Nákupní seznam: Mléko {i+2} l, Rohlíky 5 ks' -n cz.darkwest.receptar/.MainActivity"); time.sleep(4)
        a1=js("location.hash+' '+JSON.stringify((S.cart||[]).map(x=>[x.n,x.q]))"); adb("shell","input","keyevent","4"); time.sleep(1.5); a2=js("location.hash+' '+(document.hidden?'zavřená':'otevřená')")
        ok1="#cart" in str(a1) and "léko" in str(a1); ok2="#cart" not in str(a2) and "otevřená" in str(a2); R.append([fs,a1,a2]); print("ZNOVU",i+1,fs,"sdílení","OK" if ok1 else "CHYBA",a1,"| zpět","OK" if ok2 else "CHYBA",a2)
        if not ok1: P.append(f"po obnovení {i+1} nešlo sdílení: {a1}")
        if not ok2: P.append(f"po obnovení {i+1} nešlo Zpět: {a2}")
    print("DENÍK",js("JSON.stringify(LOG.slice(-12))")); report["znovu"]=R; json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1); print("ZNOVU HOTOVO",P); sys.exit(1 if P else 0)
if os.environ.get("MODE")=="ring":
    res=js("""(async()=>{const T=Capacitor.Plugins.TimerNotif;const o={};try{o.exact=await T.exactOk()}catch(e){o.ee=String(e)}tmStart(15,'E2E ring');await new Promise(r=>setTimeout(r,2500));return JSON.stringify(o)})()""")
    print("RING",res)
    al=adb("shell","dumpsys","alarm")
    adb("shell","input","keyevent","3"); time.sleep(4)
    adb("shell","input","keyevent","26"); time.sleep(16)
    n=adb("shell","dumpsys","notification","--noredact")
    shot_ok=None
    adb("shell","input","keyevent","26"); time.sleep(1); adb("shell","input","keyevent","82")
    open(f"{OUT}/ring.png","wb").write(subprocess.run(["adb","exec-out","screencap","-p"],capture_output=True).stdout)
    lines=[l.strip() for l in n.splitlines() if "timer_ring3" in l or "Časovač hotov" in l or "E2E ring" in l][:12]
    report["ring"]={"res":res,"alarm":[l.strip() for l in al.splitlines() if "receptar" in l and ("RTC" in l or "alarmClock" in l or "RING" in l)][:6],"notif":lines}
    print("RING",report["ring"])
    json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1)
    print("RING DONE"); sys.exit(0)
if os.environ.get("MODE")=="vol":
    res=js("""(async()=>{const o={};const A=CP('AlarmSound');o.plugin=!!A;try{o.v=await A.volumes()}catch(e){o.ve=String(e)}
 S.snd={p:'chime',v:60,al:1};save();try{o.play=await alPlay('gong')}catch(e){o.pe=String(e)}await new Promise(r=>setTimeout(r,600));
 try{o.prep2=await alPrep('kitchen')}catch(e){}tmStart(300,'Test');await new Promise(r=>setTimeout(r,400));o.bar=document.querySelector('#tmb [data-vol]')?document.querySelector('#tmb [data-vol]').textContent:'';
 document.querySelector('#tmb [data-vol]').click();await new Promise(r=>setTimeout(r,1800));o.warn=(document.querySelector('#vsw')||{}).textContent;o.tog=!!document.querySelector('#val');return JSON.stringify(o)})()""")
    print("VOL",res)
    a=adb("shell","dumpsys","audio") or ""
    report["vol"]={"res":res,"players":[l.strip() for l in str(a).splitlines() if "usage=USAGE_ALARM" in l or "AudioPlaybackConfiguration" in l][:8]}
    shot("vol_sheet")
    json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1)
    print("VOL DONE"); sys.exit(0)
if os.environ.get("MODE")=="cuis":
    js("(()=>{const s=JSON.parse(localStorage.getItem('receptar')||'{}');s.lang='cs';localStorage.setItem('receptar',JSON.stringify(s))})()"); reload(); js(HOOK)
    out={}
    for c,w,t in [("ua","land",0),("ua","land",1),("ua","cz",0),("ua","all",1),("it","land",1),("ru","land",0)]:
        res=js("""(async()=>{S.iwh='%s';S.itrad=%s;location.hash='x';await new Promise(r=>setTimeout(r,300));location.hash='insp';await new Promise(r=>setTimeout(r,800));
 document.querySelector('#iu').value='%s';document.querySelector('#iu').dispatchEvent(new Event('change'));document.querySelector('#ig').click();
 const t0=Date.now();while(Date.now()-t0<150000){await new Promise(r=>setTimeout(r,2000));const m=document.querySelector('#im');if(m&&!m.classList.contains('busy')&&document.querySelectorAll('#ir .rc, #ir > *').length)break;if(m&&!m.classList.contains('busy')&&Date.now()-t0>20000)break}
 return JSON.stringify({hint:(document.querySelector('#iwht')||{}).textContent,msg:document.querySelector('#im').textContent.slice(0,200),res:[...document.querySelectorAll('#ir h3, #ir .t, #ir b')].slice(0,10).map(e=>e.textContent.slice(0,70)),hosts:[...document.querySelectorAll('#ir .sub, #ir small')].slice(0,10).map(e=>e.textContent.slice(0,40))})})()""" % (w,'true' if t else 'false',c))
        print("CUIS",c,w,t,str(res)[:600]); out[f"{c}|{w}|{t}"]=res
        shot(f"cuis_{c}_{w}_{t}")
    report["cuis"]=out
    json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1)
    print("CUIS DONE"); sys.exit(0)
if os.environ.get("MODE")=="site":
    js("(()=>{const s=JSON.parse(localStorage.getItem('receptar')||'{}');s.lang='cs';localStorage.setItem('receptar',JSON.stringify(s))})()"); reload(); js(HOOK)
    res = js("""(async()=>{const T=ms=>new Promise((_,k)=>setTimeout(()=>k(new Error('timeout')),ms));const o={};
 try{const r=await Promise.race([webSearch('хворост классический','1000.menu'),T(60000)]);o.links=(r||[]).slice(0,5).map(x=>x.id);
  for(const u of o.links.filter(x=>/1000\.menu\/cooking/.test(x)).slice(0,2)){const html=await hget(u);const doc=new DOMParser().parseFromString(html,'text/html');
   const el=doc.querySelector('#recept-list .ingredient, .ingredients-list .ingredient, [itemprop=recipeIngredient]');o.raw=(o.raw||[]).concat([el?el.outerHTML.replace(/\s+/g,' ').slice(0,1500):'nic']);
   const d=await Promise.race([urlImport(u),T(45000)]);o.ing=(o.ing||[]).concat([d.ing.flatMap(g=>g[1]).map(x=>JSON.stringify(x))]);
   STOP=false;TRST={on:0,off:0,mm:0,b:0,gf:''};TRNC=true;const t=await Promise.race([trForeign(d,()=>{}),T(240000)]);TRNC=false;o.tr=(o.tr||[]).concat([trInfo(TRST)]);o.tring=t.ing.flatMap(g=>g[1]).map(x=>JSON.stringify(x));o.tst=t.st.flatMap(g=>g[1]).slice(0,4)}}
 catch(e){o.e=String(e&&(e.message||e.d)||e).slice(0,200)}
 try{const d=await Promise.race([urlImport('https://www.recipetineats.com/twice-baked-potatoes-stuffed-jacket-potatoes/'),T(60000)]);TRNC=true;const t=await Promise.race([trForeign(d,()=>{}),T(240000)]);TRNC=false;o.en=d.st.flatMap(g=>g[1]);o.cs=t.st.flatMap(g=>g[1]);o.csing=t.ing.flatMap(g=>g[1]).map(x=>x.join(' '))}catch(e){o.e2=String(e&&(e.message||e.d)||e).slice(0,200)}
 return JSON.stringify(o)})()""")
    print("SITE",res); report["site"]=res
    json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1)
    print("SITE DONE"); sys.exit(0)
if os.environ.get("MODE")=="tr":
    js("(()=>{const s=JSON.parse(localStorage.getItem('receptar')||'{}');s.lang='cs';localStorage.setItem('receptar',JSON.stringify(s))})()"); reload(); js(HOOK)
    out={}
    for grp,qs in [("us",["recipe pulled pork","recipe chicken curry","recipe banana bread"]),("gb",["recipe shepherds pie","recipe scones"]),("ru",["рецепт борщ","рецепт сырники","рецепт плов","рецепт солянка"])]:
        for q in qs:
            res = js("""(async()=>{const T=ms=>new Promise((_,k)=>setTimeout(()=>k(new Error('timeout')),ms));const o={q:%s};
 try{const r=await Promise.race([webSearch(%s,'grp:%s'),T(60000)]);const L=(r||[]).map(x=>x.id).filter(Boolean);o.links=L.slice(0,4);
  for(const u of L.slice(0,4)){try{const d=await Promise.race([urlImport(u),T(45000)]);const ni=(d.ing||[]).reduce((a,g)=>a+g[1].length,0),ns=(d.st||[]).reduce((a,g)=>a+g[1].length,0);if(!(ni&&ns)){o.skip=(o.skip||[]).concat([u]);continue}
   STOP=false;const t=await Promise.race([trForeign(d,()=>{}),T(240000)]);o.u=u;o.n=[d.n,t.n];o.ing=d.ing.map((g,gi)=>g[1].map((x,i)=>[JSON.stringify(x),JSON.stringify(((t.ing[gi]||[])[1]||[])[i])])).flat().slice(0,30);
   o.st=d.st.map((g,gi)=>g[1].map((x,i)=>[x,((t.st[gi]||[])[1]||[])[i]])).flat().slice(0,8);break}catch(e){o.err=(o.err||[]).concat([u+' '+String(e&&(e.message||e.d)||e).slice(0,100)])}}}
 catch(e){o.e=String(e&&(e.message||e.d)||e).slice(0,160)}return JSON.stringify(o)})()""" % (json.dumps(q),json.dumps(q),grp))
            print("TR",grp,q,str(res)[:300]); out[grp+"|"+q]=res
    js("location.hash='insp'"); time.sleep(1)
    srch = js("""(async()=>{const o={};for(const [q,g] of [['pulled pork','grp:us'],['рваная свинина','grp:ru']]){try{const r=await webSearch(q,g);o[q]=(r||[]).slice(0,6).map(x=>x.id)}catch(e){o[q]='CHYBA '+e.message}}return JSON.stringify(o)})()""")
    out["search"]=srch
    report["tr"]=out
    json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1)
    print("TR DONE"); sys.exit(0)
if os.environ.get("MODE")=="theme":
    adb("shell","cmd","uimode","night","yes"); time.sleep(2)
    js("(()=>{const s=JSON.parse(localStorage.getItem('receptar')||'{}');s.theme='sesit';s.ctile=true;s.lang='cs';localStorage.setItem('receptar',JSON.stringify(s))})()")
    js("location.hash=''"); reload(); js(HOOK)
    rid = js("(R.find(r=>r.ing&&r.ing.length>1)||R[0]).id")
    js("S.cart=[{k:'a',n:'Mléko',q:2,u:'l',d:0,g:'food',nt:'plnotučné'},{k:'b',n:'Pleny',q:null,u:'',d:1,g:'mim'}];save()")
    for name, h in [("home",""),("kat","k-polevky"),("recept","r-"+rid),("vareni","c-"+rid),("kosik","cart"),("nastaveni","set"),("vzhled","set-look"),("pridat","add"),("menu","menu")]:
        js(f"location.hash='{h}'"); time.sleep(1.5); shot(f"sesit_{name}")
        if name=="recept":
            js("scrollTo(0,700)"); time.sleep(.8); shot("sesit_recept2")
        st = js("({bg:getComputedStyle(document.body).backgroundColor,ink:getComputedStyle(document.querySelector('h1')||document.body).color,errs:(window.__errs||[]).splice(0)})") or {}
        report["steps"].append({"screen":name,**st})
        for e in st.get("errs") or []: report["problems"].append(f"sesit/{name}: {e}")
    json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1)
    print("THEME DONE", json.dumps(report, ensure_ascii=False)); sys.exit(0)
for lang in ["cs", "ru", "en"]:
    js(f"(()=>{{const s=JSON.parse(localStorage.getItem('receptar')||'{{}}');s.lang='{lang}';localStorage.setItem('receptar',JSON.stringify(s))}})()")
    js("location.hash=''"); reload(); js(HOOK)
    rid = js("R[0]&&R[0].id")
    routes = [("home", ""), ("kat", "k-polevky"), ("recept", "r-" + rid), ("vareni", "c-" + rid), ("kosik", "cart"),
              ("nastaveni", "set"), ("zvuky", "snd"), ("alergeny", "alg"), ("pridat", "add"), ("menu", "menu")]
    for name, h in routes:
        js(f"location.hash='{h}'"); time.sleep(1.5)
        st = js("({w:document.documentElement.scrollWidth,iw:innerWidth,txt:(document.querySelector('h1,h2')||{}).textContent||'',errs:(window.__errs||[]).splice(0)})") or {}
        shot(f"{lang}_{name}")
        rec = {"lang": lang, "screen": name, **st}
        report["steps"].append(rec)
        if st.get("w", 0) > st.get("iw", 0) + 2: report["problems"].append(f"{lang}/{name}: stránka přetéká do strany ({st['w']} > {st['iw']})")
        for e in st.get("errs") or []: report["problems"].append(f"{lang}/{name}: {e}")
# vylepšený jazykový model + čtení z fotky
js("location.hash='set-lang'"); time.sleep(2); shot("cs_jazyk_model")
tr = js("""(async()=>{const L=Capacitor.Plugins.LocalAI;if(!L)return 'plugin chybí';const t0=Date.now();try{const r=await Promise.race([L.translate({text:'Mouka, cukr a vejce smíchejte.',from:'cs',to:'ru'}),new Promise((_,k)=>setTimeout(()=>k(new Error('timeout 200 s')),200000))]);return 'OK '+Math.round((Date.now()-t0)/1000)+' s: '+r.text}catch(e){return 'CHYBA '+e.message}})()""")
print("překlad:", tr); report["ml_translate"] = tr
js("location.hash='set-lang'"); time.sleep(2); shot("cs_jazyk_model_po")
oc = js("""(async()=>{const L=Capacitor.Plugins.LocalAI;if(!L)return 'plugin chybí';const c=document.createElement('canvas');c.width=900;c.height=420;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,900,420);g.fillStyle='#000';g.font='bold 44px sans-serif';['Bábovka','Suroviny','200 g hladké mouky','3 vejce','Postup','1. Vše smíchej a peč.'].forEach((t,i)=>g.fillText(t,30,60+i*62));
 try{const r=await Promise.race([L.ocr({image:c.toDataURL('image/jpeg',.95)}),new Promise((_,k)=>setTimeout(()=>k(new Error('timeout 150 s')),150000))]);return 'OK: '+r.text.split(String.fromCharCode(10)).filter(Boolean).join(' | ')}catch(e){return 'CHYBA '+e.message}})()""")
print("OCR:", oc); report["ocr"] = oc
if not str(tr).startswith("OK"): report["problems"].append("překlad v telefonu: " + str(tr))
if not str(oc).startswith("OK"): report["problems"].append("čtení z fotky: " + str(oc))
# hledání na pozadí
js("location.hash='insp'"); time.sleep(2)
cz = js("(()=>{const u=document.querySelector('#iu');const v=[...u.options].map(o=>o.value).find(v=>v==='ru')||u.options[1].value;u.value=v;S.idepth=1;document.querySelector('#ig').click();return v})()")
time.sleep(8); c0 = js("IV&&IV.checked")
adb("shell","input","keyevent","KEYCODE_HOME"); time.sleep(3)
adb("shell","cmd","statusbar","expand-notifications"); time.sleep(2)
open(f"{OUT}/pozadi_oznameni.png","wb").write(subprocess.run(["adb","exec-out","screencap","-p"],capture_output=True).stdout)
adb("shell","cmd","statusbar","collapse"); time.sleep(40)
c1 = js("IV&&IV.checked"); pid = adb("shell","pidof","cz.darkwest.receptar").strip()
adb("shell","am","start","-n","cz.darkwest.receptar/.MainActivity"); time.sleep(4)
c2 = js("IV&&[IV.checked,IV.good.length,IV.part.length,(document.querySelector('#im')||{}).textContent]")
shot("pozadi_vysledek")
bg = f"kuchyně {cz}: před schováním {c0} stránek, po 40 s na pozadí {c1} (pid {pid}), po návratu {c2}"
print("POZADI", bg); report["background"] = bg
# košík
js("S.cart=[{k:'mleko|l',n:'Mléko',q:2,u:'l',d:0},{k:'chleba|',n:'Chleba',q:null,u:'',d:0}];save();location.hash='cart'"); time.sleep(2); shot("cs_kosik_poslat")
# weby: najít recept a načíst ho
SITES = ["giallozafferano.it","cucchiaio.it","misya.info","fattoincasadabenedetta.it","lacucinaitaliana.it","cookist.it","ricettedellanonna.net"]
report["sites"] = {}
for site in SITES:
    res = js("""(async()=>{const T=ms=>new Promise((_,k)=>setTimeout(()=>k(new Error('timeout')),ms));const o={};
 try{const r=await Promise.race([webSearch('carbonara',%s),T(60000)]);const L=(r||[]).map(x=>x.id||x.url||x.u||x.href||x).filter(u=>typeof u==='string');o.links=L.length;o.first=L.slice(0,3);
  let ok=0;for(const u of L.slice(0,3)){try{const d=await Promise.race([urlImport(u),T(45000)]);const ni=(d.ing||[]).reduce((a,g)=>a+g[1].length,0),ns=(d.st||[]).reduce((a,g)=>a+g[1].length,0);o.rec=(o.rec||[]).concat([{u,n:d.n,ing:ni,st:ns,foto:!!d.thumb}]);if(ni&&ns){ok=1;break}}catch(e){o.rec=(o.rec||[]).concat([{u,err:String(e&&(e.message||e.d)||JSON.stringify(e)).slice(0,120)}])}}o.ok=ok}
 catch(e){o.err=String(e&&(e.message||e.d)||JSON.stringify(e)).slice(0,160)}return JSON.stringify(o)})()""" % json.dumps(site))
    print("WEB", site, res); report["sites"][site] = res
    try:
        if not json.loads(res).get("ok"): report["problems"].append("web " + site + ": nenačteno")
    except Exception: report["problems"].append("web " + site + ": " + str(res)[:80])
div = js("""(async()=>{try{const r=await webSearch('рецепт курица','grp:ru');const h={};(r||[]).forEach(x=>{const k=hostOf(x.id);h[k]=(h[k]||0)+1});return JSON.stringify(h)}catch(e){return 'CHYBA '+(e.message||JSON.stringify(e).slice(0,100))}})()""")
print("MIX ru:", div); report["mix_ru"]=div
itr = js("""(async()=>{try{const r=await webSearch('ricetta carbonara','grp:it');const u=(r||[]).map(x=>x.id)[0];const d=await urlImport(u);STOP=false;const t=await Promise.race([trForeign(d,()=>{}),new Promise((_,k)=>setTimeout(()=>k(new Error('timeout')),200000))]);
 return JSON.stringify({u,orig:d.ing[0][1].slice(0,12),cs:t.ing[0][1].slice(0,12),st:t.st[0][1].slice(0,3),stO:d.st[0][1].slice(0,3)})}catch(e){return 'CHYBA '+(e.message||JSON.stringify(e).slice(0,200))}})()""")
print("ITTR", itr); report["it_translate"]=itr
# časovač + oznámení
js("location.hash='r-'+R[0].id"); time.sleep(1.5)
js("(()=>{try{tmStart(90,'Test časovač')}catch(e){__errs.push('tmStart '+e.message)}})()"); time.sleep(2)
adb("shell", "cmd", "statusbar", "expand-notifications"); time.sleep(2)
open(f"{OUT}/oznameni.png", "wb").write(subprocess.run(["adb", "exec-out", "screencap", "-p"], capture_output=True).stdout)
adb("shell", "cmd", "statusbar", "collapse")
report["problems"] += [f"časovač: {e}" for e in (js("(window.__errs||[]).splice(0)") or [])]
json.dump(report, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1)
summ = "## Test v emulátoru\n\n" + ("✅ Bez problémů\n" if not report["problems"] else "### ⚠️ Problémy\n" + "\n".join("- " + p for p in report["problems"]) + "\n")
open(os.environ.get("GITHUB_STEP_SUMMARY", "/dev/null"), "a").write(summ); print(summ)
