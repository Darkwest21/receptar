# Automatický test Receptáře ve skutečném Android emulátoru (WebView přes CDP)
import json, time, base64, os, sys, subprocess, urllib.request
import websocket

OUT = "shots"; os.makedirs(OUT, exist_ok=True)
def adb(*a): return subprocess.run(["adb", *a], capture_output=True, text=True).stdout

def connect():
    for _ in range(60):
        socks = [l.split()[-1].lstrip("@") for l in adb("shell", "cat", "/proc/net/unix").splitlines() if "webview_devtools_remote" in l]
        if socks:
            adb("forward", "tcp:9222", "localabstract:" + socks[0])
            try:
                pages = json.load(urllib.request.urlopen("http://localhost:9222/json", timeout=5))
                pg = [p for p in pages if p.get("type") == "page"]
                if pg: return websocket.create_connection(pg[0]["webSocketDebuggerUrl"], timeout=60, suppress_origin=True)
            except Exception as e: print("čekám na WebView", e)
        time.sleep(2)
    sys.exit("WebView nenalezen")

ws = connect(); MID = [0]
def cdp(method, **params):
    MID[0] += 1; i = MID[0]
    ws.send(json.dumps({"id": i, "method": method, "params": params}))
    while True:
        m = json.loads(ws.recv())
        if m.get("id") == i: return m.get("result", {})
def js(expr):
    r = cdp("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
    return r.get("result", {}).get("value")
def shot(name):
    d = cdp("Page.captureScreenshot", format="png")
    open(f"{OUT}/{name}.png", "wb").write(base64.b64decode(d["data"]))

HOOK = """(()=>{if(window.__T)return;window.__T=1;window.__errs=[];addEventListener('error',e=>__errs.push('ERR '+e.message+' @'+(e.lineno||'')));addEventListener('unhandledrejection',e=>__errs.push('REJ '+(e.reason&&e.reason.message||e.reason)));const ce=console.error;console.error=(...a)=>{__errs.push('CON '+a.join(' '));ce(...a)}})()"""
cdp("Runtime.enable"); cdp("Page.enable")
report = {"steps": [], "problems": []}
for lang in ["cs", "ru", "en"]:
    js(f"(()=>{{const s=JSON.parse(localStorage.getItem('receptar')||'{{}}');s.lang='{lang}';localStorage.setItem('receptar',JSON.stringify(s))}})()")
    js("location.hash='';location.reload()"); time.sleep(4); js(HOOK)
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
