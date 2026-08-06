#!/usr/bin/env python3
# Paper figure: Research VM Controller — architecture (English, plain-language, matches whitepaper.md §4)
# writes architecture-paper.excalidraw  ·  push live with:  python3 cdp_push.py architecture-paper.excalidraw architecture-paper.png
import json
elements=[]; _id=[0]; RECT={}
def nid(): _id[0]+=1; return f"el{_id[0]}"
PAL={"core":("#e7f5ff","#1971c2"),"ai":("#f3f0ff","#7048e8"),
     "managed":("#ebfbee","#2f9e44"),"client":("#fff0f6","#c2255c"),
     "hero":("#ffec99","#e8590c"),"zone1":("#f1f3f5","#868e96"),"zone2":("#fff9db","#f08c00")}
def box(x,y,w,h,label,kind="core",fs=14,dashed=False,bold=False,fill=True):
    bg,st=PAL[kind]; rid,tid=nid(),nid()
    rect={"type":"rectangle","id":rid,"x":x,"y":y,"width":w,"height":h,"angle":0,
        "strokeColor":st,"backgroundColor":bg if fill else "transparent","fillStyle":"solid",
        "strokeWidth":3 if bold else 2,"strokeStyle":"dashed" if dashed else "solid",
        "roughness":1,"opacity":100,"groupIds":[],"frameId":None,"roundness":{"type":3},
        "seed":_id[0]*7919,"version":1,"versionNonce":_id[0]*1049,"isDeleted":False,
        "boundElements":[{"type":"text","id":tid}],"updated":1,"link":None,"locked":False}
    elements.append(rect); RECT[rid]=rect
    if label:
        nlines=label.count("\n")+1; th=nlines*fs*1.25; ty=y+(h-th)/2
        elements.append({"type":"text","id":tid,"x":x+6,"y":ty,"width":w-12,"height":th,"angle":0,
            "strokeColor":st,"backgroundColor":"transparent","fillStyle":"solid","strokeWidth":2,
            "strokeStyle":"solid","roughness":1,"opacity":100,"groupIds":[],"frameId":None,
            "roundness":None,"seed":_id[0]*5003,"version":1,"versionNonce":_id[0]*9991,"isDeleted":False,
            "boundElements":[],"updated":1,"link":None,"locked":False,"text":label,"fontSize":fs,
            "fontFamily":1,"textAlign":"center","verticalAlign":"middle","containerId":rid,
            "originalText":label,"lineHeight":1.25,"baseline":18})
    return rid
def label(x,y,t,fs=15,color="#1e1e1e"):
    elements.append({"type":"text","id":nid(),"x":x,"y":y,"width":len(t)*fs*0.6,"height":fs*1.3,
        "angle":0,"strokeColor":color,"backgroundColor":"transparent","fillStyle":"solid",
        "strokeWidth":2,"strokeStyle":"solid","roughness":1,"opacity":100,"groupIds":[],
        "frameId":None,"roundness":None,"seed":_id[0]*61,"version":1,"versionNonce":_id[0]*131,
        "isDeleted":False,"boundElements":[],"updated":1,"link":None,"locked":False,"text":t,
        "fontSize":fs,"fontFamily":1,"textAlign":"left","verticalAlign":"top","containerId":None,
        "originalText":t,"lineHeight":1.25,"baseline":fs})
def _edge(rid,side,off=0.0):
    """A point on box `rid`'s named side; off in [-.4,.4] shifts along that side."""
    r=RECT[rid]; x,y,w,h=r["x"],r["y"],r["width"],r["height"]
    if side=="top":    return (x+w*(0.5+off), y)
    if side=="bottom": return (x+w*(0.5+off), y+h)
    if side=="left":   return (x, y+h*(0.5+off))
    if side=="right":  return (x+w, y+h*(0.5+off))
def connect(src,ssd,dst,dsd,lbl=None,color="#495057",dashed=False,double=False,
            soff=0.0,doff=0.0,route="auto",lblpos=None):
    """Orthogonal, edge-anchored, BOUND arrow from src.<ssd> to dst.<dsd>."""
    rs,rd=RECT[src],RECT[dst]
    if route in ("v","down","up"):           # straight vertical through the x-overlap of both boxes
        lo=max(rs["x"],rd["x"]); hi=min(rs["x"]+rs["width"],rd["x"]+rd["width"])
        x=((lo+hi)/2 if lo<hi else rs["x"]+rs["width"]/2)+soff*min(rs["width"],rd["width"])
        y0=rs["y"]+rs["height"] if ssd=="bottom" else rs["y"]
        y1=rd["y"] if dsd=="top" else rd["y"]+rd["height"]
        pts=[(x,y0),(x,y1)]
    elif route in ("h","across"):            # straight horizontal through the y-overlap of both boxes
        lo=max(rs["y"],rd["y"]); hi=min(rs["y"]+rs["height"],rd["y"]+rd["height"])
        y=((lo+hi)/2 if lo<hi else rs["y"]+rs["height"]/2)+soff*min(rs["height"],rd["height"])
        x0=rs["x"]+rs["width"] if ssd=="right" else rs["x"]
        x1=rd["x"] if dsd=="left" else rd["x"]+rd["width"]
        pts=[(x0,y),(x1,y)]
    else:                                    # right-angle elbow (down, across the gap, down)
        p0=_edge(src,ssd,soff); p1=_edge(dst,dsd,doff)
        my=(p0[1]+p1[1])/2; pts=[p0,(p0[0],my),(p1[0],my),p1]
    aid=nid(); x0,y0=pts[0]; rel=[[p[0]-x0,p[1]-y0] for p in pts]
    xs=[p[0] for p in rel]; ys=[p[1] for p in rel]
    elements.append({"type":"arrow","id":aid,"x":x0,"y":y0,"width":max(xs)-min(xs) or 1,
        "height":max(ys)-min(ys) or 1,"angle":0,"strokeColor":color,"backgroundColor":"transparent",
        "fillStyle":"solid","strokeWidth":2,"strokeStyle":"dashed" if dashed else "solid",
        "roughness":0,"opacity":100,"groupIds":[],"frameId":None,"roundness":{"type":2},"seed":_id[0]*3,
        "version":1,"versionNonce":_id[0]*7,"isDeleted":False,"boundElements":[],"updated":1,
        "link":None,"locked":False,"points":rel,"lastCommittedPoint":None,
        "startBinding":{"elementId":src,"focus":0,"gap":4},
        "endBinding":{"elementId":dst,"focus":0,"gap":4},
        "startArrowhead":"arrow" if double else None,"endArrowhead":"arrow"})
    RECT[src]["boundElements"].append({"type":"arrow","id":aid})
    RECT[dst]["boundElements"].append({"type":"arrow","id":aid})
    if lbl:
        lx,ly=lblpos or ((pts[0][0]+pts[-1][0])/2,(pts[0][1]+pts[-1][1])/2)
        label(lx-len(lbl)*3.2,ly-16,lbl,fs=12,color=color)

label(60,20,"Research VM Controller — architecture",fs=24)

# Researcher (top, above the gateway spine)
researcher=box(70,80,260,54,"Researcher\n(web browser)","client",13)

# ===== CONTROL PLANE =====
box(40,170,950,210,"","zone1",dashed=True,fill=False)
label(56,178,"CONTROL PLANE  ·  one per installation",fs=15,color="#495057")
gateway=box(70,218,260,84,"Web gateway + single sign-on\nroutes requests · checks identity","core",13)
catalog=box(360,218,250,84,"Master-image catalog\nread-only period-OS images","core",13)
spawner=box(660,218,250,84,"Spawner\nbuilds a work area per project","core",13)

# AI lane (right) — shared chat, model gateway, the model itself
chat   =box(1040,218,250,84,"Shared AI chat\nuses the project tools (MCP)","ai",12)
modelgw=box(1040,470,250,84,"Model gateway\nany AI model via a stable alias","ai",13)
model  =box(1040,650,250,70,"AI language model\nmanaged service or self-hosted","managed",13,dashed=True)

# ===== PROJECT WORK AREA =====
workarea=box(40,430,950,340,"","zone2",dashed=True,fill=False)
label(56,438,"PROJECT WORK AREA  ·  one per project / student group",fs=15,color="#e8590c")
controller=box(70,484,300,90,"Project controller\nowns the VMs · holds the tool library","core",13)
editor    =box(410,484,250,90,"Web code editor\n+ AI assistant","ai",13)
facilities=box(700,484,270,90,"Per-VM facilities\nlive browser screen · network monitor\nsnapshots · web-archive cache","core",12)

# VMs sub-zone
box(70,600,900,150,"","zone1",dashed=True,fill=False)
label(86,608,"Virtual machines  ×N  —  each on its own isolated network",fs=13,color="#495057")
xp =box(110,648,200,68,"Windows XP","hero",13,bold=True)
w98=box(370,648,200,68,"Windows 98","hero",13,bold=True)
mac=box(630,648,200,68,"Mac OS 9","hero",13,bold=True)

# ===== flows (all bound; straight verticals/horizontals only) =====
connect(researcher,"bottom",gateway,"top",route="v",lbl="HTTPS",color="#c2255c")
connect(gateway,"bottom",controller,"top",route="v",lbl="routes by path",color="#1971c2")
connect(spawner,"bottom",workarea,"top",route="v",lbl="creates")
connect(catalog,"bottom",controller,"top",route="elbow",doff=0.0,
        lbl="clone base",color="#1971c2",lblpos=(360,378))
connect(editor,"left",controller,"right",route="h",double=True,
        lbl="tools (MCP)",color="#7048e8",lblpos=(390,512))
connect(chat,"bottom",modelgw,"top",route="v",lbl="inference",color="#7048e8")
connect(modelgw,"bottom",model,"top",route="v",color="#7048e8")
connect(controller,"bottom",xp,"top",route="v",
        lbl="run · screenshot · snapshot",color="#e8590c",lblpos=(258,614))
connect(facilities,"bottom",mac,"top",route="v",
        lbl="observe · display",color="#e8590c",lblpos=(800,614))

scene={"type":"excalidraw","version":2,"source":"https://sketch.tools.zkm.de",
       "elements":elements,"appState":{"gridSize":None,"viewBackgroundColor":"#ffffff"},"files":{}}
out="architecture-paper.excalidraw"
json.dump(scene,open(out,"w"),indent=2); json.load(open(out))
print("wrote",out,"·",len(elements),"elements")
