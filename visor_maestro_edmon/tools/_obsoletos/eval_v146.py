import sys, time, json
from playwright.sync_api import sync_playwright
# uso: python eval_v146.py "js que devuelve algo (usa E=__edmon, V=E.V, D=V._debug)"
js = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": 480, "height": 270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=240000)
    time.sleep(1)
    print(json.dumps(pg.evaluate("()=>{const E=window.__edmon,V=E.V,D=V._debug; " + js + "}"), indent=1, default=str)[:6000])
    b.close()
