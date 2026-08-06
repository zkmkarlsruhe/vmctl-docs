#!/usr/bin/env python3
import json
elements=[]; _id=[0]
def nid(): _id[0]+=1; return f"el{_id[0]}"
PAL={"core":("#e7f5ff","#1971c2"),"ai":("#f3f0ff","#7048e8"),
     "managed":("#ebfbee","#2f9e44"),"client":("#fff0f6","#c2255c"),
     "hero":("#ffec99","#e8590c"),"plain":("#f8f9fa","#868e96")}
def box(x,y,w,h,label,kind="core",fs=14,dashed=False,bold=False):
    bg,st=PAL[kind]; rid,tid=nid(),nid()
    nlines=label.count("\n")+1; th=nlines*fs*1.25; ty=y+(h-th)/2
    elements.append({"type":"rectangle","id":rid,"x":x,"y":y,"width":w,"height":h,"angle":0,
        "strokeColor":st,"backgroundColor":bg,"fillStyle":"solid",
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
def arrow(x1,y1,x2,y2,color="#adb5bd"):
    elements.append({"type":"arrow","id":nid(),"x":x1,"y":y1,"width":abs(x2-x1) or 1,
        "height":abs(y2-y1) or 1,"angle":0,"strokeColor":color,"backgroundColor":"transparent",
        "fillStyle":"solid","strokeWidth":2,"strokeStyle":"solid","roughness":1,"opacity":100,
        "groupIds":[],"frameId":None,"roundness":{"type":2},"seed":_id[0]*3,"version":1,
        "versionNonce":_id[0]*7,"isDeleted":False,"boundElements":[],"updated":1,"link":None,
        "locked":False,"points":[[0,0],[x2-x1,y2-y1]],"lastCommittedPoint":None,
        "startBinding":None,"endBinding":None,"startArrowhead":None,"endArrowhead":"arrow"})

label(60,28,"Forschungsplattform für born-digital-Kunst — was sie ermöglicht",fs=24)

# WER (top)
box(330,92,560,58,"👥  Studierende in Bozen & Leiden — Anmeldung mit dem eigenen Uni-Account","client",15)
arrow(610,150,610,324,color="#c2255c")

# HERO (center)
box(420,324,380,134,"🖥️  Das Werk läuft im Browser —\nwie auf seinem Original-Computer,\nsicher abgekapselt","hero",16,bold=True)

# capability cards around hero
box(70,200,320,120,"🤖  Eine KI liest den alten,\nundokumentierten Programm-\ncode des Werks und erklärt ihn","ai",14)
box(840,200,320,120,"🔧  Eigene Analyse-Werkzeuge\nschreiben — ohne den\nBrowser zu verlassen","ai",14)
box(50,352,300,120,"🌐  Sehen, was das Werk im\nNetz tut — in sicherer,\nabgeschotteter Umgebung","core",14)
box(860,352,300,120,"🕓  Jeder Schritt festgehalten —\njederzeit zurück zu\neinem früheren Stand","core",14)
box(70,508,330,120,"🧩  Jede Forschungsgruppe\nbekommt ihren eigenen\nArbeitsplatz — auf Knopfdruck","client",14)
box(440,520,340,108,"📂  Material & Ergebnisse\ngemeinsam ablegen und teilen","managed",14)

# hero -> cards
arrow(450,345,310,300); arrow(770,345,900,300)
arrow(420,400,350,408); arrow(800,400,860,408)
arrow(470,450,345,508); arrow(610,458,620,520)

# WO (foundation)
label(205,648,"Wo das alles läuft:",fs=15,color="#2f9e44")
box(200,672,820,66,"🇪🇺  Europäische Forschungs-Infrastruktur (GARR · IT4LIA, Italien/EU)\nKI-Rechenzeit gratis für Hochschulen · kein eigener Serverbetrieb","managed",14,dashed=True)

scene={"type":"excalidraw","version":2,"source":"https://sketch.tools.zkm.de",
       "elements":elements,"appState":{"gridSize":None,"viewBackgroundColor":"#ffffff"},"files":{}}
out="topology-inge.excalidraw"
json.dump(scene,open(out,"w"),indent=2); json.load(open(out))
print("wrote",out,"·",len(elements),"elements")
