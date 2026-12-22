import json, time, sys
from playwright.sync_api import sync_playwright
# uso: python probe_pin_v144.py "x,y,z,r" ...
pts=[[float(v) for v in a.split(',')] for a in sys.argv[1:]]
JS = """(pts)=>{ const T=window.__edmon.THREE, sc=window.__edmon.scene; const out=[];
 for(const [x,y,z,r] of pts){ const rows=[]; const P=new T.Vector3(x,z,-y);
  sc.traverse(m=>{ if(!m.isMesh||!m.visible) return; m.updateWorldMatrix(true,false); const g=m.geometry; if(!g.boundingBox) g.computeBoundingBox();
    const b=g.boundingBox.clone().applyMatrix4(m.matrixWorld); const e=b.clone().expandByScalar(r);
    if(!e.containsPoint(P)) return; const sz=b.getSize(new T.Vector3());
    if(sz.x>60||sz.z>60) { rows.push(['(grande)', m.name||'?', m.material&&m.material.name, +b.min.x.toFixed(1),+b.max.x.toFixed(1),+(-b.max.z).toFixed(1),+(-b.min.z).toFixed(1),+b.min.y.toFixed(1),+b.max.y.toFixed(1)]); return; }
    rows.push([m.parent&&m.parent.name||'', m.name||'?', m.material&&m.material.name, +b.min.x.toFixed(2),+b.max.x.toFixed(2),+(-b.max.z).toFixed(2),+(-b.min.z).toFixed(2),+b.min.y.toFixed(2),+b.max.y.toFixed(2)]); });
  out.push({p:[x,y,z,r], rows}); }
 return out; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    for o in pg.evaluate(JS, pts):
        print('PIN',o['p'])
        for r in o['rows'][:40]: print('   ',r)
    b.close()
