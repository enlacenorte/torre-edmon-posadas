import json, time
from playwright.sync_api import sync_playwright
JS = """()=>{ const D=window.__edmon.V._debug; const o={};
 for (const [lv,z] of [['PB',0.04],['EP',2.84],['SS',-2.76]]) { o[lv]={};
  for (const [x,y] of [[20.07,8.3],[20.07,7.95],[20.07,7.6],[20.07,7.2],[20.07,6.9],[17,7.3],[22,7.3]]) { const g=D.sueloEn(x,-y,z,z-8); o[lv][x]=(g===-Infinity||g==null)?'vacio':+g.toFixed(2); } }
 return o; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":640,"height":360})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    print(json.dumps(pg.evaluate(JS)))
    b.close()

