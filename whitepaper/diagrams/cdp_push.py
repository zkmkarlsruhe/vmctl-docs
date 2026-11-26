#!/usr/bin/env python3
# Push a topology .excalidraw scene LIVE into a running chromium (remote-debug port 9222)
# and capture a screenshot. Beats Excalidraw's unload-save race via on-new-document inject.
#
# Usage:
#   1) launch chromium with a debug port (outside any restricted sandbox):
#        setsid /usr/lib/chromium/chromium --remote-debugging-port=9222 \
#          --user-data-dir=$HOME/.cache/chrome-cdp --no-first-run \
#          "$EXCALIDRAW_URL" &
#   2) python3 cdp_push.py topology-tech.excalidraw tech-shot.png
import json, os, urllib.request, time, base64, websocket, sys

DBG="http://localhost:9222"; URL=os.environ.get("EXCALIDRAW_URL", "https://excalidraw.com/")
SCENE=sys.argv[1] if len(sys.argv)>1 else "topology-tech.excalidraw"
SHOT=sys.argv[2] if len(sys.argv)>2 else "shot.png"

ps=[t for t in json.load(urllib.request.urlopen(DBG+"/json")) if t.get("type")=="page" and t.get("webSocketDebuggerUrl")]
if not ps: sys.exit("no page target on 9222 — is chromium running with --remote-debugging-port=9222?")
page=next((t for t in ps if "sketch" in t.get("url","")), ps[0])
ws=websocket.create_connection(page["webSocketDebuggerUrl"], max_size=None)
i=[0]
def cmd(m,p=None):
    i[0]+=1; ws.send(json.dumps({"id":i[0],"method":m,"params":p or {}}))
    while True:
        r=json.loads(ws.recv())
        if r.get("id")==i[0]: return r
def ev(e):
    return cmd("Runtime.evaluate",{"expression":e,"returnByValue":True}).get("result",{}).get("result",{}).get("value")

cmd("Page.enable"); cmd("Runtime.enable")
elements=json.load(open(SCENE))["elements"]
payload=json.dumps(elements)
state=json.dumps({"viewBackgroundColor":"#ffffff","zoom":{"value":0.7},"scrollX":40,"scrollY":10})
src=("try{localStorage.setItem('excalidraw', %s);"
     "localStorage.setItem('excalidraw-state', %s);"
     "localStorage.setItem('version-dataState', String(Date.now()));}catch(e){}"
     ) % (json.dumps(payload), json.dumps(state))
cmd("Page.addScriptToEvaluateOnNewDocument",{"source":src})
cmd("Page.navigate",{"url":URL})
for _ in range(40):
    time.sleep(0.5)
    if ev("document.readyState")=="complete" and "sketch" in (ev("location.host") or ""): break
time.sleep(1.5)
print("elements live:", ev("(JSON.parse(localStorage.getItem('excalidraw')||'[]')).length"))
r=cmd("Page.captureScreenshot",{"format":"png"})
open(SHOT,"wb").write(base64.b64decode(r["result"]["data"]))
print("screenshot:", SHOT)
ws.close()
