#!/usr/bin/env python3
# Export a UI-free PNG of an .excalidraw scene from the live ZKM Excalidraw via CDP.
# Hides Excalidraw's DOM UI layer, then screenshots a clip computed from the scene bbox.
# Usage: python3 export_clean.py architecture-paper.excalidraw architecture-paper.png
import json, os, urllib.request, time, base64, websocket, sys

DBG="http://localhost:9222"; URL=os.environ.get("EXCALIDRAW_URL", "https://excalidraw.com/")
SCENE=sys.argv[1] if len(sys.argv)>1 else "architecture-paper.excalidraw"
SHOT=sys.argv[2] if len(sys.argv)>2 else "architecture-paper.png"
PAD=28        # white margin around the diagram (CSS px)
DSF=2         # device scale factor → output resolution multiplier

els=json.load(open(SCENE))["elements"]
xs=[]; ys=[]
for e in els:
    if e.get("isDeleted"): continue
    x,y,w,h=e.get("x",0),e.get("y",0),e.get("width",0),e.get("height",0)
    if e["type"]=="arrow" and e.get("points"):
        pxs=[p[0] for p in e["points"]]; pys=[p[1] for p in e["points"]]
        xs+=[x+min(pxs),x+max(pxs)]; ys+=[y+min(pys),y+max(pys)]
    else:
        xs+=[x,x+w]; ys+=[y,y+h]
minx,maxx,miny,maxy=min(xs),max(xs),min(ys),max(ys)
cw,ch=maxx-minx,maxy-miny
scrollX,scrollY=PAD-minx,PAD-miny     # zoom=1: screen = world + scroll
print(f"bbox {cw:.0f}x{ch:.0f}  scroll=({scrollX:.0f},{scrollY:.0f})")

ps=[t for t in json.load(urllib.request.urlopen(DBG+"/json")) if t.get("type")=="page" and t.get("webSocketDebuggerUrl")]
if not ps: sys.exit("no page target on 9222")
page=next((t for t in ps if "sketch" in t.get("url","")), ps[0])
ws=websocket.create_connection(page["webSocketDebuggerUrl"], max_size=None); i=[0]
def cmd(m,p=None):
    i[0]+=1; ws.send(json.dumps({"id":i[0],"method":m,"params":p or {}}))
    while True:
        r=json.loads(ws.recv())
        if r.get("id")==i[0]: return r
def ev(e): return cmd("Runtime.evaluate",{"expression":e,"returnByValue":True}).get("result",{}).get("result",{}).get("value")

cmd("Page.enable"); cmd("Runtime.enable")
# big viewport so the whole diagram fits on-canvas at zoom 1 (Excalidraw only paints the visible region)
cmd("Emulation.setDeviceMetricsOverride",
    {"width":int(cw+2*PAD+80),"height":int(ch+2*PAD+80),"deviceScaleFactor":DSF,"mobile":False})
state=json.dumps({"viewBackgroundColor":"#ffffff","zoom":{"value":1},"scrollX":scrollX,"scrollY":scrollY})
src=("try{localStorage.setItem('excalidraw', %s);"
     "localStorage.setItem('excalidraw-state', %s);"
     "localStorage.setItem('version-dataState', String(Date.now()));}catch(e){}"
     ) % (json.dumps(json.dumps(els)), json.dumps(state))
cmd("Page.addScriptToEvaluateOnNewDocument",{"source":src})
cmd("Page.navigate",{"url":URL})
for _ in range(40):
    time.sleep(0.5)
    if ev("document.readyState")=="complete" and "sketch" in (ev("location.host") or ""): break
time.sleep(1.5)
# hide the entire Excalidraw UI overlay (toolbar, menu, hints, zoom, share) — leave only the canvas
ev("(()=>{let s=document.createElement('style');"
   "s.textContent='.layer-ui__wrapper,.App-bottom-bar,.excalidraw__canvas-buttons,.scroll-back-to-content,.welcome-screen-center,.HintViewer{display:none!important}body{background:#fff!important}';"
   "document.head.appendChild(s);return true})()")
time.sleep(0.4)
print("elements live:", ev("(JSON.parse(localStorage.getItem('excalidraw')||'[]')).length"))
clip={"x":max(0,PAD-22),"y":max(0,PAD-22),"width":cw+44,"height":ch+44,"scale":1}
r=cmd("Page.captureScreenshot",{"format":"png","clip":clip,"captureBeyondViewport":True})
open(SHOT,"wb").write(base64.b64decode(r["result"]["data"]))
print("clean export:", SHOT, f"({int((cw+44)*DSF)}x{int((ch+44)*DSF)})")
ws.close()
