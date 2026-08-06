#!/usr/bin/env python3
import json
elements=[]; _id=[0]
def nid(): _id[0]+=1; return f"el{_id[0]}"
PAL={"core":("#e7f5ff","#1971c2"),"ai":("#f3f0ff","#7048e8"),
     "managed":("#ebfbee","#2f9e44"),"client":("#fff0f6","#c2255c"),
     "hero":("#ffec99","#e8590c"),"zone1":("#f1f3f5","#868e96"),"zone2":("#fff9db","#f08c00")}
def box(x,y,w,h,label,kind="core",fs=14,dashed=False,bold=False,fill=True):
    bg,st=PAL[kind]; rid,tid=nid(),nid()
    nlines=label.count("\n")+1; th=nlines*fs*1.25; ty=y+(h-th)/2
    elements.append({"type":"rectangle","id":rid,"x":x,"y":y,"width":w,"height":h,"angle":0,
        "strokeColor":st,"backgroundColor":bg if fill else "transparent","fillStyle":"solid",
        "strokeWidth":3 if bold else 2,"strokeStyle":"dashed" if dashed else "solid",
        "roughness":1,"opacity":100,"groupIds":[],"frameId":None,"roundness":{"type":3},
        "seed":_id[0]*7919,"version":1,"versionNonce":_id[0]*1049,"isDeleted":False,
        "boundElements":[{"type":"text","id":tid}],"updated":1,"link":None,"locked":False})
    elements.append({"type":"text","id":tid,"x":x+8,"y":ty,"width":w-16,"height":th,"angle":0,
        "strokeColor":st,"backgroundColor":"transparent","fillStyle":"solid","strokeWidth":2,
        "strokeStyle":"solid","roughness":1,"opacity":100,"groupIds":[],"frameId":None,
        "roundness":None,"seed":_id[0]*5003,"version":1,"versionNonce":_id[0]*9991,"isDeleted":False,
        "boundElements":[],"updated":1,"link":None,"locked":False,"text":label,"fontSize":fs,
        "fontFamily":1,"textAlign":"center","verticalAlign":"middle","containerId":rid,
        "originalText":label,"lineHeight":1.25,"baseline":18})
def label(x,y,t,fs=16,color="#1e1e1e"):
    elements.append({"type":"text","id":nid(),"x":x,"y":y,"width":len(t)*fs*0.6,"height":fs*1.3,
        "angle":0,"strokeColor":color,"backgroundColor":"transparent","fillStyle":"solid",
        "strokeWidth":2,"strokeStyle":"solid","roughness":1,"opacity":100,"groupIds":[],
        "frameId":None,"roundness":None,"seed":_id[0]*61,"version":1,"versionNonce":_id[0]*131,
        "isDeleted":False,"boundElements":[],"updated":1,"link":None,"locked":False,"text":t,
        "fontSize":fs,"fontFamily":1,"textAlign":"left","verticalAlign":"top","containerId":None,
        "originalText":t,"lineHeight":1.25,"baseline":fs})
def arrow(pts,lbl=None,dashed=False,double=False,color="#495057",lblpos=None):
    x0,y0=pts[0]; rel=[[p[0]-x0,p[1]-y0] for p in pts]
    xs=[p[0] for p in rel]; ys=[p[1] for p in rel]
    elements.append({"type":"arrow","id":nid(),"x":x0,"y":y0,"width":max(xs)-min(xs) or 1,
        "height":max(ys)-min(ys) or 1,"angle":0,"strokeColor":color,"backgroundColor":"transparent",
        "fillStyle":"solid","strokeWidth":2,"strokeStyle":"dashed" if dashed else "solid",
        "roughness":1,"opacity":100,"groupIds":[],"frameId":None,"roundness":None,"seed":_id[0]*3,
        "version":1,"versionNonce":_id[0]*7,"isDeleted":False,"boundElements":[],"updated":1,
        "link":None,"locked":False,"points":rel,"lastCommittedPoint":None,"startBinding":None,
        "endBinding":None,"startArrowhead":"arrow" if double else None,"endArrowhead":"arrow"})
    if lbl:
        lx,ly=lblpos or ((pts[0][0]+pts[-1][0])/2,(pts[0][1]+pts[-1][1])/2)
        label(lx-len(lbl)*3.2,ly-18,lbl,fs=12,color=color)

label(50,22,"Forschungsplattform born-digital-Kunst — Aufbau im Überblick",fs=23)

# Band A: login
box(50,90,430,62,"👥  Studierende Bozen & Leiden — ein gemeinsamer Uni-Login\n(Authentik · eduGAIN / SURFconext)","client",14)
arrow([(265,152),(265,196)],lbl="Login",color="#c2255c",lblpos=(265,176))

# Band B: shared platform
box(50,196,910,150,"","zone1")
label(64,204,"GETEILTE PLATTFORM — einmal aufgesetzt, läuft für alle",fs=15,color="#495057")
box(70,242,215,86,"📝  Versionsverwaltung &\nCode-Ablage\n(Git / Forgejo)","core",13)
box(305,242,250,86,"🤖  KI-Gateway → EU-Supercomputer\n(LiteLLM → IT4LIA · EuroHPC)\nModell an einer Stelle tauschbar","ai",13)
box(575,242,175,86,"📂  Gemeinsamer\nSpeicher\n(S3 · Nextcloud)","managed",13)
box(770,242,170,86,"🧩  Richtet pro Gruppe\nautomatisch einen\nArbeitsplatz ein","core",13)

# Band C: per-project workspace
box(50,386,910,210,"","zone2")
label(64,394,"ARBEITSPLATZ — pro Forschungsgruppe (automatisch eingerichtet)",fs=15,color="#e8590c")
box(70,430,255,80,"🎛️  Forschungs-Controller — Steuerung\n(Snapshots · Datei-Upload · Version)","core",13)
box(345,430,255,80,"🖥️  Werk läuft gekapselt als\nvirtuelle Maschine — Bildschirm\nim Browser","hero",13,bold=True)
box(620,430,320,80,"🌐  Netz-Analyse / Spurensuche\n(simuliertes Internet, abgeschottet —\nsehen, was das Werk zu tun versucht)","core",13)
box(70,520,290,66,"💬  KI-Assistent liest & erklärt den Code\n(Open WebUI · via MCP am Controller)","ai",13)
box(380,520,300,66,"🔧  Werkzeug-Editor im Browser\n(Code-Server · Plugins direkt schreiben)","ai",13)

# flows
arrow([(322,470),(345,470)],double=True)
arrow([(150,430),(150,328)],lbl="Versionen",color="#e8590c",lblpos=(150,378))
arrow([(70,548),(38,548),(38,283),(305,283)],lbl="KI-Anfragen",color="#7048e8",lblpos=(110,300))
arrow([(855,328),(855,386)],lbl="richtet ein",lblpos=(855,360))

# Band D: foundation
label(50,608,"Fundament:",fs=14,color="#2f9e44")
box(50,628,910,58,"🇪🇺  Europäische Forschungs-Infrastruktur (GARR · IT4LIA, Italien/EU)\ngratis für Hochschulen · kein eigener Serverbetrieb","managed",14,dashed=True)

scene={"type":"excalidraw","version":2,"source":"https://sketch.tools.zkm.de",
       "elements":elements,"appState":{"gridSize":None,"viewBackgroundColor":"#ffffff"},"files":{}}
out="topology-mid.excalidraw"
json.dump(scene,open(out,"w"),indent=2); json.load(open(out))
print("wrote",out,"·",len(elements),"elements")
