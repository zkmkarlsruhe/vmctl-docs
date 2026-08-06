#!/usr/bin/env python3
import json
elements=[]; _id=[0]
def nid(): _id[0]+=1; return f"el{_id[0]}"
PAL={"core":("#e7f5ff","#1971c2"),"ai":("#f3f0ff","#7048e8"),
     "managed":("#ebfbee","#2f9e44"),"client":("#fff0f6","#c2255c"),
     "hero":("#ffec99","#e8590c"),"zone1":("#f1f3f5","#868e96"),"zone2":("#fff9db","#f08c00")}
def box(x,y,w,h,label,kind="core",fs=13,dashed=False,bold=False,fill=True):
    bg,st=PAL[kind]; rid,tid=nid(),nid()
    nlines=label.count("\n")+1; th=nlines*fs*1.25; ty=y+(h-th)/2
    elements.append({"type":"rectangle","id":rid,"x":x,"y":y,"width":w,"height":h,"angle":0,
        "strokeColor":st,"backgroundColor":bg if fill else "transparent","fillStyle":"solid",
        "strokeWidth":3 if bold else 2,"strokeStyle":"dashed" if dashed else "solid",
        "roughness":1,"opacity":100,"groupIds":[],"frameId":None,"roundness":{"type":3},
        "seed":_id[0]*7919,"version":1,"versionNonce":_id[0]*1049,"isDeleted":False,
        "boundElements":[{"type":"text","id":tid}],"updated":1,"link":None,"locked":False})
    elements.append({"type":"text","id":tid,"x":x+6,"y":ty,"width":w-12,"height":th,"angle":0,
        "strokeColor":st,"backgroundColor":"transparent","fillStyle":"solid","strokeWidth":2,
        "strokeStyle":"solid","roughness":1,"opacity":100,"groupIds":[],"frameId":None,
        "roundness":None,"seed":_id[0]*5003,"version":1,"versionNonce":_id[0]*9991,"isDeleted":False,
        "boundElements":[],"updated":1,"link":None,"locked":False,"text":label,"fontSize":fs,
        "fontFamily":1,"textAlign":"center","verticalAlign":"middle","containerId":rid,
        "originalText":label,"lineHeight":1.25,"baseline":18})
def label(x,y,t,fs=15,color="#1e1e1e"):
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
        label(lx-len(lbl)*3.0,ly-16,lbl,fs=11,color=color)

label(40,18,"Forschungsplattform born-digital-Kunst — technische Architektur",fs=22)

# ===== Band A: clients =====
box(40,76,230,56,"Browser-Clients\nBozen + Leiden","client",13)
box(290,76,180,56,"Desktop-Client\n(direkt)","client",13)

# ===== Band B: edge + identity =====
box(40,158,430,58,"Traefik — Reverse-Proxy + TLS\nper-Projekt-Subdomains · ACME","core",13)
box(720,158,235,58,"Authentik\nOIDC / SAML IdP","core",13)
box(980,158,305,58,"eduGAIN · IDEM-GARR · SURFconext\n(SAML-Föderation)","managed",13,dashed=True)
arrow([(155,132),(155,158)],lbl="HTTPS",lblpos=(155,148),color="#c2255c")
arrow([(380,132),(320,158)],color="#c2255c")
arrow([(470,187),(720,187)],lbl="forward-auth · OIDC",lblpos=(595,187),color="#1971c2")
arrow([(955,187),(980,187)],lbl="SAML",lblpos=(967,187),color="#2f9e44")

# ===== Band C: control plane =====
box(40,240,915,200,"","zone1")
label(54,248,"CONTROL PLANE  ·  Docker + Portainer",fs=15,color="#495057")
box(56,284,212,80,"Forgejo\nGit · CI (Actions) · Registry","core",13)
box(284,284,150,80,"Vaultwarden\nSecrets / Team-PW","core",13)
box(450,284,250,80,"Monitoring\nGatus · Uptime-Kuma · Beszel","core",13)
box(715,284,225,80,"LiteLLM — AI-Gateway\nOpenAI-kompatibel\nAliases · Routing · Rate-Limit","ai",12)
box(56,374,884,52,"Python-Spawner → Docker/Portainer-API:  Compose-Stack · OIDC-Client (Authentik) · Traefik-Route · S3-Bucket","core",12)

# external AI compute
box(980,272,305,80,"IT4LIA AI Factory (EuroHPC @ CINECA)\nLeonardo-GPUs · OpenAI-kompat. API\nno-cost academic","managed",12,dashed=True)
arrow([(940,312),(980,312)],lbl="OpenAI API / HTTPS",lblpos=(960,300),color="#7048e8")

# ===== Band D: project stack =====
box(40,460,915,216,"","zone2")
label(54,468,"PROJEKT-STACK  ·  Docker Compose  ·  1 pro Gruppe  (×N)",fs=15,color="#e8590c")
box(56,504,272,88,"Research Controller (FastAPI)\nlibvirt/QEMU · Snapshots · Upload\nMCP-Server · Git-Loop","core",12)
box(344,504,275,88,"Werk-VM — QEMU/KVM (Win XP)\nnoVNC (Websocket) im Browser\nabgeschottetes Netz","hero",12,bold=True)
box(635,504,305,88,"Netz-Analyse\nFakeNet-NG · INetSim · PCAP-Capture\n(simuliertes Internet)","core",12)
box(56,602,292,64,"Code-Server (VS Code)\nPlugin-Dir · Continue (AI) · git auto-wired","ai",12)
box(364,602,272,64,"Open WebUI\nMCP → Controller · Chat über Codebasis","ai",12)
box(652,602,288,64,"Projekt-Bucket (S3 · GARR-Cubbit)","managed",12,dashed=True)

# ===== cross-band flows =====
arrow([(250,216),(250,240)],lbl="routes /projekt/*",lblpos=(250,230),color="#1971c2")
arrow([(360,426),(360,460)],lbl="provisioniert (Compose)",lblpos=(360,446))
arrow([(328,548),(344,548)],double=True,lbl="libvirt / KVM",lblpos=(336,536),color="#e8590c")
arrow([(392,602),(300,592)],lbl="MCP",lblpos=(360,592),color="#7048e8")
arrow([(190,602),(190,592)])
arrow([(560,602),(560,448),(827,448),(827,364)],lbl="OpenAI API",dashed=True,color="#7048e8",lblpos=(690,440))
arrow([(56,510),(30,510),(30,330),(56,330)],lbl="git push (commits/reverts)",color="#e8590c",lblpos=(120,322))

# ===== Band F: infra foundation =====
label(40,690,"Fundament:",fs=14,color="#2f9e44")
box(40,712,1245,60,"GARR Cloud (OpenStack IaaS, IT/EU) — VMs · GARR-Cubbit S3 · IDEM-Föderation    |    Werk-VMs: nested-virt ODER dedizierte Bare-Metal-Node    |    Archiv: Zenodo-DOIs (später)","managed",13,dashed=True)

scene={"type":"excalidraw","version":2,"source":"https://sketch.tools.zkm.de",
       "elements":elements,"appState":{"gridSize":None,"viewBackgroundColor":"#ffffff"},"files":{}}
out="topology-tech.excalidraw"
json.dump(scene,open(out,"w"),indent=2); json.load(open(out))
print("wrote",out,"·",len(elements),"elements")
