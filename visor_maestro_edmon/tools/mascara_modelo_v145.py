"""Mascara de paredes del MODELO a z=1.3 m (rasterizada) para comparar contra el croquis PB."""
import json, time, base64, sys
from playwright.sync_api import sync_playwright
SC = 40  # px/m
X0, X1, Y0, Y1 = 4.0, 42.0, 0.0, 22.0
Z = float(sys.argv[1]) if len(sys.argv) > 1 else 1.3
OUT = sys.argv[2] if len(sys.argv) > 2 else r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\capturas_qa\modelo_mask_pb.png"
JS = """([SC,X0,X1,Y0,Y1,Z])=>{ const T=window.__edmon.THREE, sc=window.__edmon.scene;
 const cv=document.createElement('canvas'); cv.width=Math.round((X1-X0)*SC); cv.height=Math.round((Y1-Y0)*SC); const g=cv.getContext('2d');
 g.fillStyle='#fff'; g.fillRect(0,0,cv.width,cv.height); g.fillStyle='#000';
 const SKIP=/Glass|Rail|Steel|Aluar|Display|Lamp|Sign|Fire|Exit|Parking|Soil|Leaf|Tree|Foliage|Grass|Water|Mirror|Led|Gold|Wood/i;
 const v=[new T.Vector3(),new T.Vector3(),new T.Vector3()], e1=new T.Vector3(), e2=new T.Vector3(), n=new T.Vector3();
 const P=(x,y)=>[(x-X0)*SC,(Y1-y)*SC];
 sc.traverse(m=>{ if(!m.isMesh||!m.visible) return; if(!/Torre|Parches|Rell|SM_Torre/i.test((m.parent&&m.parent.name||'')+m.name)&&!(m.parent&&/Parches|Rell|Torre/.test(m.parent.name))) { let p=m.parent, ok=false; while(p){ if(/Torre|Parches|Rell/i.test(p.name)){ok=true;break;} p=p.parent;} if(!ok) return; }
  const mat=(m.material&&m.material.name)||''; if(SKIP.test(mat)) return;
  m.updateWorldMatrix(true,false); const ge=m.geometry,p=ge.attributes.position,ix=ge.index; const cnt=ix?ix.count:p.count;
  for(let t=0;t<cnt;t+=3){ for(let j=0;j<3;j++) v[j].fromBufferAttribute(p, ix?ix.getX(t+j):t+j).applyMatrix4(m.matrixWorld);
   const zmin=Math.min(v[0].y,v[1].y,v[2].y), zmax=Math.max(v[0].y,v[1].y,v[2].y); if(zmin>Z||zmax<Z) continue;
   e1.subVectors(v[1],v[0]); e2.subVectors(v[2],v[0]); n.crossVectors(e1,e2).normalize(); if(Math.abs(n.y)>0.35) continue;
   // proyeccion XY canon (x, -z)
   g.beginPath(); for(let j=0;j<3;j++){ const [px,py]=P(v[j].x,-v[j].z); if(j==0) g.moveTo(px,py); else g.lineTo(px,py);} g.closePath(); g.fill(); g.lineWidth=1.2; g.strokeStyle='#000'; g.stroke(); } });
 return cv.toDataURL('image/png'); }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    d=pg.evaluate(JS,[SC,X0,X1,Y0,Y1,Z])
    open(OUT,"wb").write(base64.b64decode(d.split(",",1)[1])); print("OK",OUT)
    b.close()
