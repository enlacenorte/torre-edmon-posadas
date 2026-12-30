"""QA V137 del hall: capturas + prueba de caminata (salir del edificio) + ascensor. Uso: python qa_hall_v137.py [tag]"""
import json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parents[1] / "capturas_qa/v137"; OUT.mkdir(parents=True, exist_ok=True)
TAG = sys.argv[1] if len(sys.argv) > 1 else "a"
URL = "http://127.0.0.1:4177/visor/"

def main():
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = b.new_page(viewport={"width": 1280, "height": 720})
        logs = []
        pg.on("console", lambda m: logs.append(m.text) if m.type in ("error", "warning") or "V136" in m.text or "V137" in m.text else None)
        pg.on("pageerror", lambda e: logs.append("PAGEERROR " + str(e)))
        pg.goto(URL)
        pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=240000)
        time.sleep(2)
        def shot(n): pg.screenshot(path=str(OUT / f"{TAG}_{n}.png"))
        def look(x, y, z, yaw):
            pg.evaluate(f"(()=>{{const V=window.__edmon.V; V.colocarCamina({x},{-y},{z},{yaw});}})()")
            time.sleep(1.2)
        # vistas del hall: mirando al norte, sur, este, oeste
        for yaw, nm in ((0, "N"), (3.14159, "S"), (1.5708, "O"), (-1.5708, "E")):
            look(24.2, 10.2, 0.0, yaw); shot(f"hall_{nm}")
        look(13.9, 7.4, 0.0, 3.14159); shot("palier_S")
        # prueba de caminata: avanza con W desde el hall hacia la salida, midiendo desplazamiento
        res = {}
        for nombre, (x, y, yaw) in {"hall": (24.2, 10.2, 1.5708)}.items():
            look(x, y, 0.0, yaw)
            pg.keyboard.down("KeyW"); time.sleep(6); pg.keyboard.up("KeyW")
            res[nombre] = pg.evaluate("(()=>{const W=window.__edmon.V._debug.W;return [W.x,-W.z,W.feet]})()")
        print("caminata", res)
        dbg = pg.evaluate("(()=>{const a=window.__edmon.V._debug.asc; return a? Object.keys(a.ASC.el): null})()")
        print("ascensores", dbg)
        (OUT / f"{TAG}_log.txt").write_text("\n".join(logs), encoding="utf-8")
        print("\n".join(logs[:30]))
        b.close()

main()
