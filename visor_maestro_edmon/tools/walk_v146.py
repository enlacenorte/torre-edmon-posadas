import sys, time, json
from playwright.sync_api import sync_playwright
# uso: python walk_v146.py '[{"n":"cocina_p10","ini":[17.05,12.8,33.26],"wps":[[17.05,15.8]]}, ...]'
tests = json.load(open(sys.argv[1], encoding="utf-8-sig"))
JS = """([ini, wps, vel])=>{ const V=window.__edmon.V, D=V._debug, W=D.W; const dt=0.05;
  V.colocarCamina(ini[0], -ini[1], ini[2], 0); W.X=W.x; W.Y=-W.z;
  for(let i=0;i<10;i++){ D.parches.tick(dt,W); }
  let stuck=0,last=[W.x,W.z],log=[];
  for(const [tx,ty] of wps){ for(let k=0;k<500;k++){
    const dx=tx-W.x, dz=-ty-W.z, d=Math.hypot(dx,dz); if(d<0.15) break;
    D.mover(dx/d*vel*dt, dz/d*vel*dt, dt); W.X=W.x; W.Y=-W.z; D.parches.tick(dt,W); if(D.asc) D.asc.tick(dt,W);
    if(Math.hypot(W.x-last[0],W.z-last[1])<0.004) stuck++; else {stuck=0; last=[W.x,W.z];}
    if(stuck>25) return {ok:false, en:[+W.x.toFixed(2), +(-W.z).toFixed(2), +W.feet.toFixed(2)], objetivo:[tx,ty]}; } }
  return {ok:true, en:[+W.x.toFixed(2), +(-W.z).toFixed(2), +W.feet.toFixed(2)]}; }"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": 480, "height": 270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=240000)
    time.sleep(1)
    for t in tests:
        print(t["n"], json.dumps(pg.evaluate(JS, [t["ini"], t["wps"], t.get("vel", 1.6)])))
    b.close()

