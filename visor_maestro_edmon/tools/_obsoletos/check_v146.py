import sys, time, json
from playwright.sync_api import sync_playwright
logs = []
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": 480, "height": 270})
    pg.on("console", lambda m: logs.append(m.type + ": " + m.text[:600]) if (m.type in ("error", "warning") or "V14" in m.text or "V136" in m.text) else None)
    pg.on("pageerror", lambda e: logs.append("PAGEERROR " + str(e)[:600]))
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=240000)
    time.sleep(1.5)
    r = pg.evaluate("""()=>{ const D=window.__edmon.V._debug, P=D.parches; const ret=P.informe.retirados||{};
      const claves=Object.keys(ret).filter(k=>/^(aS_|aE_|corte_A_P|liv_|hall_montante|ped_montante|pb_)/.test(k));
      const res={}; for(const k of claves){ const base=k.replace(/_\\d+$/,'').replace(/_P\\d+$/,'').replace(/_[AB]_P\\d+$/,''); res[base]=(res[base]||0)+ret[k]; }
      const sin=(P.informe.sinCoincidencia||[]).filter(k=>/^(aS_|aE_|corte|liv_|hall_|ped_|pb_)/.test(k));
      const asc=D.asc&&D.asc.ASC.el.A; 
      return {v146:window.__v146, res, sin, nPuertas:P.puertas.length, nEstar:P.puertas.filter(q=>q.estar).length, ascA: asc&&{stops:asc.stops.map(s=>s.key+':'+s.face).join(' '), lados:Object.keys(asc.lados||{})}, corteSin:Object.keys(P.informe).filter(k=>k.startsWith('corteSin'))}; }""")
    print(json.dumps(r, indent=1, ensure_ascii=False)[:5000])
    b.close()
print("\n".join(logs[:40]))
