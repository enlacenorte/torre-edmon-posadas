"""Prueba dinamica de caminata (puertas con colision viva) + ascensor con botonera. Uso: python walk_test_v137.py [tag]"""
import sys, time, json
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parents[1] / "capturas_qa/v137"; OUT.mkdir(parents=True, exist_ok=True)
TAG = sys.argv[1] if len(sys.argv) > 1 else "t"

CAMINAR = """async ([wps, vel])=>{
  const V=window.__edmon.V, W=V._debug.W; const dt=0.1; let stuck=0, last=[W.x,W.z], i=0;
  for(const [tx,ty] of wps){
    for(let k=0;k<400;k++){
      const dx=tx-W.x, dz=-ty-W.z, d=Math.hypot(dx,dz); if(d<0.25) break;
      V._debug.mover(dx/d*vel*dt, dz/d*vel*dt, dt);
      await new Promise(r=>setTimeout(r,90));
      if(Math.hypot(W.x-last[0],W.z-last[1])<0.02) stuck++; else {stuck=0; last=[W.x,W.z];}
      if(stuck>30) return {ok:false, en:[+W.x.toFixed(2), +(-W.z).toFixed(2), +W.feet.toFixed(2)], objetivo:[tx,ty], paso:i};
    }
    i++;
  }
  return {ok:true, en:[+W.x.toFixed(2), +(-W.z).toFixed(2), +W.feet.toFixed(2)]};
}"""

def main():
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = b.new_page(viewport={"width": 640, "height": 360})
        logs = []
        pg.on("console", lambda m: logs.append(m.text[:240]) if (m.type in ("error", "warning") or "V13" in m.text) else None)
        pg.on("pageerror", lambda e: logs.append("PAGEERROR " + str(e)[:300]))
        pg.goto("http://127.0.0.1:4177/visor/")
        pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=240000)
        time.sleep(1.5)
        def ir(x, y, z, yaw=0):
            pg.evaluate(f"window.__edmon.V.colocarCamina({x},{-y},{z},{yaw})"); time.sleep(0.6)
        res = {}
        # 1) salir del edificio: hall -> vidrio -> jardin -> porton 1 -> calle
        ir(22.0, 11.5, 0.04, -1.57)
        res["salida"] = pg.evaluate(CAMINAR, [[[26.5, 11.5], [30.0, 7.0], [36.0, 2.2], [39.5, 1.9], [42.5, 2.0]], 2.3])
        pg.screenshot(path=str(OUT / f"{TAG}_salida.png"))
        # 2) ir al ascensor A desde el hall por su puerta norte
        ir(23.0, 11.0, 0.04, 1.57)
        res["al_ascensor"] = pg.evaluate(CAMINAR, [[[20.07, 11.2], [20.07, 10.6], [20.07, 9.2]], 1.6])
        time.sleep(1.0)
        res["en_cabina"] = pg.evaluate("(()=>{const E=window.__edmon.V._debug.asc.ASC.el.A; return {occupied:E.occupied, z:E.state.z, key:E.curKey, claves:E.stops.map(s=>s.key), popup:document.getElementById('asc-popup').style.display}})()")
        pg.screenshot(path=str(OUT / f"{TAG}_cabina.png"))
        # 3) elegir piso en la botonera
        try:
            pg.evaluate("document.querySelector(\"#asc-popup button[data-key='P5']\").click()")
        except Exception as e:
            res["click_error"] = str(e)[:200]
        t0 = time.time(); zlog = []
        while time.time() - t0 < 40:
            z = pg.evaluate("(()=>{const E=window.__edmon.V._debug.asc.ASC.el.A; const W=window.__edmon.V._debug.W; return [E.state.z, E.state.phase, W.feet]})()")
            zlog.append(z)
            if abs(z[0] - 17.96) < 0.02 and z[1] in ("opening", "dwell"): break
            time.sleep(0.7)
        res["viaje"] = {"z_final": zlog[-1], "t": round(time.time() - t0, 1)}
        pg.screenshot(path=str(OUT / f"{TAG}_piso5.png"))
        # 4) salir en P5 por la puerta sur de la cabina
        res["salir_P5"] = pg.evaluate(CAMINAR, [[[20.07, 8.4], [20.07, 7.0], [20.07, 5.5]], 1.6])
        print(json.dumps(res, indent=1))
        print("\n".join(logs[:25]))
        b.close()

main()

