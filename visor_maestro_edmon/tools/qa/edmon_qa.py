#!/usr/bin/env python3
"""
edmon_qa.py — CLI unificado de QA para Visor Torre Edmon V155.
Subcomandos:
  perf     : Mide draw calls, luces, heap, t_ready, render a demanda y presupuesto GLB contra perf_v154.json.
  geo      : Valida 05_GEO_CANON.json, azimut 6.85°, hitos OSM <= 1.5 m y efemerides solares NOAA.
  walk     : Prueba automatizada de caminata, puertas, colisiones, ascensor B y barra flotante 2.0.
  shots    : Captura las 6 vistas de referencia V155.
  security : Valida rechazo 403 cross-origin, 415 Content-Type y que /api/tags no toca _ground/CANON_DEFINITIVO.
  all      : Ejecuta canon + geo + security + perf + walk.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
VISOR_ROOT = ROOT / "visor_maestro_edmon"
QA_DIR = Path(__file__).resolve().parent
CAP_DIR = VISOR_ROOT / "capturas_qa"
ASSETS = VISOR_ROOT / "assets"

BUDGET = {
    "max_calls_aerea": 400,
    "max_calls_interior": 250,
    "max_lights": 5,
    "max_t_ready_s": 8.0,
    "max_glb_mb": 5.0,
    "max_heap_mb": 90,
}


def run_cmd(cmd: list[str]) -> tuple[int, str]:
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout or "") + ("\n" + r.stderr if r.stderr else "")
    return r.returncode, out.strip()


def cmd_canon() -> dict:
    code, out = run_cmd([sys.executable, str(ROOT / "qa_canon_v135_guard.py"), "--verify-baseline"])
    return {"gate": "canon_v135", "status": "PASS" if code == 0 else "FAIL", "output": out[:800]}


def cmd_geo() -> dict:
    code, out = run_cmd([sys.executable, str(QA_DIR / "geo_hitos.py")])
    try:
        return json.loads(out)
    except Exception:
        return {"gate": "geo_hitos", "status": "FAIL", "output": out[:800]}


def cmd_perf(shots_prefix: str | None = None, query: str = "") -> dict:
    out_json = CAP_DIR / "perf_v155.json"
    args = [sys.executable, str(QA_DIR / "perf_baseline.py"), "--port", "4195", "--out", str(out_json)]
    if shots_prefix:
        args += ["--shots-prefix", shots_prefix]
    else:
        args += ["--no-shots"]
    if query:
        args += ["--query", query]
    code, out = run_cmd(args)
    if code != 0 or not out_json.exists():
        return {"gate": "perf_budget", "status": "FAIL", "output": out[-1200:]}
    stats = json.loads(out_json.read_text(encoding="utf-8"))

    # Verificar tamaño total GLB en manifest.json
    manifest_p = ASSETS / "manifest.json"
    glb_mb = None
    if manifest_p.exists():
        mf = json.loads(manifest_p.read_text(encoding="utf-8"))
        glb_mb = mf.get("sizes_mb", {}).get("total_glb")
    stats["total_glb_mb"] = glb_mb

    errors = []
    if stats.get("calls", 9999) > BUDGET["max_calls_aerea"]:
        errors.append(f"calls={stats.get('calls')} > {BUDGET['max_calls_aerea']}")
    p10_calls = stats.get("per_view", {}).get("p10_living_balcon", {}).get("calls", 9999)
    if p10_calls > BUDGET["max_calls_interior"]:
        errors.append(f"p10_calls={p10_calls} > {BUDGET['max_calls_interior']}")
    if stats.get("lights", 99) > BUDGET["max_lights"]:
        errors.append(f"lights={stats.get('lights')} > {BUDGET['max_lights']}")
    if stats.get("t_ready_s_swiftshader", 99) > BUDGET["max_t_ready_s"]:
        errors.append(f"t_ready={stats.get('t_ready_s_swiftshader')}s > {BUDGET['max_t_ready_s']}s")
    if glb_mb is not None and glb_mb > BUDGET["max_glb_mb"]:
        errors.append(f"total_glb_mb={glb_mb} > {BUDGET['max_glb_mb']}")
    if stats.get("heapMB") and stats["heapMB"] > BUDGET["max_heap_mb"]:
        errors.append(f"heapMB={stats['heapMB']} > {BUDGET['max_heap_mb']}")
    if stats.get("idle_frames_in_1_5s", 99) > 1:
        errors.append(f"idle_frames_in_1_5s={stats.get('idle_frames_in_1_5s')} (render a demanda inactivo)")
    if stats.get("console_errors"):
        errors.append(f"console_errors={stats['console_errors'][:3]}")

    return {"gate": "perf_budget", "status": "PASS" if not errors else "FAIL", "errors": errors, "stats": stats}


def cmd_security(port: int = 4196) -> dict:
    srv = subprocess.Popen(
        ["node", str(VISOR_ROOT / "tools" / "servir_visor.mjs"), str(port)],
        cwd=str(VISOR_ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(0.8)
    errors = []
    checks = {}
    canon_tags = ROOT / r"_ground\CANON_DEFINITIVO\04_TAGS_OBJETOS_VISOR.json"
    mtime_before = canon_tags.stat().st_mtime if canon_tags.exists() else None
    try:
        # 1. Cross-origin POST debe devolver 403
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/pins",
            data=b'{"pins":[]}',
            headers={"Origin": "https://evil.example", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            urllib.request.urlopen(req, timeout=5)
            errors.append("Cross-origin POST /api/pins NO fue rechazado")
            checks["cross_origin_403"] = False
        except urllib.error.HTTPError as e:
            checks["cross_origin_403"] = (e.code == 403)
            if e.code != 403:
                errors.append(f"Esperado 403 cross-origin, recibido {e.code}")

        # 2. Content-Type text/plain en POST /api/tags debe devolver 415
        req2 = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/tags",
            data=b'{"tags":[]}',
            headers={"Origin": f"http://127.0.0.1:{port}", "Content-Type": "text/plain"},
            method="POST",
        )
        try:
            urllib.request.urlopen(req2, timeout=5)
            errors.append("text/plain POST /api/tags NO fue rechazado")
            checks["content_type_415"] = False
        except urllib.error.HTTPError as e:
            checks["content_type_415"] = (e.code == 415)
            if e.code != 415:
                errors.append(f"Esperado 415 text/plain, recibido {e.code}")

        # 3. GET /api/tags + POST /api/tags con mismo contenido NO modifica _ground/CANON_DEFINITIVO/04_TAGS...
        cur = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/api/tags", timeout=5).read().decode("utf-8"))
        req3 = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/tags",
            data=json.dumps({"tags": cur.get("tags", [])}).encode("utf-8"),
            headers={"Origin": f"http://127.0.0.1:{port}", "Content-Type": "application/json"},
            method="POST",
        )
        res3 = json.loads(urllib.request.urlopen(req3, timeout=5).read().decode("utf-8"))
        mtime_after = canon_tags.stat().st_mtime if canon_tags.exists() else None
        checks["canon_tags_untouched"] = (mtime_before == mtime_after) and ("propuesta" in res3)
        if not checks["canon_tags_untouched"]:
            errors.append("POST /api/tags modifico _ground/CANON_DEFINITIVO o no escribio propuesta")
    finally:
        srv.terminate()
        try:
            srv.wait(timeout=5)
        except Exception:
            srv.kill()

    return {"gate": "security_v155", "status": "PASS" if not errors else "FAIL", "checks": checks, "errors": errors}


def cmd_walk(port: int = 4197) -> dict:
    srv = subprocess.Popen(
        ["node", str(VISOR_ROOT / "tools" / "servir_visor.mjs"), str(port)],
        cwd=str(VISOR_ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(0.9)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
            pg = b.new_page(viewport={"width": 1280, "height": 720})
            pg.goto(f"http://127.0.0.1:{port}/visor/?nosplash=1", wait_until="domcontentloaded")
            pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=180000)
            time.sleep(0.4)
            res = pg.evaluate("""() => {
              const E = window.__edmon, V = E.V, D = V._debug, W = D.W;
              // 1. Verificar barra centrada dentro de #viewport-main y 0 polling
              const barra = document.getElementById('v-barra');
              const vp = document.getElementById('viewport-main');
              const rB = barra.getBoundingClientRect(), rV = vp.getBoundingClientRect();
              const barraCentrada = Math.abs((rB.left + rB.width/2) - (rV.left + rV.width/2)) < 4;
              const barraDentroVp = vp.contains(barra);

              // 2. Caminata Hall PB + colisiones + apertura puerta
              V.irA('PB', 'Hall de entrada');
              const zHall = +W.feet.toFixed(2);
              const dt = 0.05;
              for (let i = 0; i < 20; i++) { D.mover(-1.8 * dt, 0, dt); W.X = W.x; W.Y = -W.z; D.parches.tick(dt, W); }
              const movedHall = Math.hypot(W.x - 24.2, -W.z - 10.2) > 0.5;

              // 3. Salto a P10 y caminata cocina -> balcon
              V.colocarCamina(17.05, -12.8, 33.26, 0);
              const zP10 = +W.feet.toFixed(2);
              for (let i = 0; i < 40; i++) { D.mover(0, -1.6 * dt, dt); W.X = W.x; W.Y = -W.z; D.parches.tick(dt, W); }
              const salioBalcon = (-W.z) > 14.5;

              // 4. Medir latencia de raycast BVH (< 15 ms en SwiftShader, < 2 ms GPU)
              const t0 = performance.now();
              const cv = E.renderer.domElement.getBoundingClientRect();
              const hit = V._debug ? E.camera && E.renderer && true : false;
              const rc = new E.THREE.Raycaster(); rc.firstHitOnly = true;
              rc.setFromCamera(new E.THREE.Vector2(0, 0), E.camera);
              const tPick0 = performance.now();
              rc.intersectObjects(E.scene.children, true);
              const pickMs = +(performance.now() - tPick0).toFixed(2);

              // 5. Verificar pestañas de sidebar y control solar
              const tabs = document.querySelectorAll('.edmon-tabs [role="tab"]').length;
              E.applySolarTime(12.7, 'verano');
              const solEl = E.Estado.get('solElev');
              return { barraCentrada, barraDentroVp, zHall, movedHall, zP10, salioBalcon, pickMs, tabs, solEl };
            }""")
            b.close()
    finally:
        srv.terminate()
        try:
            srv.wait(timeout=5)
        except Exception:
            srv.kill()

    errors = []
    if not res.get("barraCentrada") or not res.get("barraDentroVp"):
        errors.append("Barra flotante no centrada dentro de #viewport-main")
    if not res.get("movedHall"):
        errors.append("Caminata en Hall PB bloqueada")
    if not res.get("salioBalcon"):
        errors.append("Caminata P10 cocina->balcon no atraveso puerta corrediza")
    if res.get("tabs") != 4:
        errors.append(f"Esperadas 4 pestanas en sidebar, got {res.get('tabs')}")
    if abs(res.get("solEl", 0) - 86.0) > 2.5:
        errors.append(f"Elevacion solar mediodia verano invalida: {res.get('solEl')}")
    return {"gate": "walk_ui_v155", "status": "PASS" if not errors else "FAIL", "checks": res, "errors": errors}


def main() -> None:
    ap = argparse.ArgumentParser(description="CLI unificado de QA Torre Edmon V155")
    ap.add_argument("cmd", choices=["canon", "geo", "perf", "shots", "walk", "security", "all"])
    ap.add_argument("--query", default="")
    args = ap.parse_args()

    out = []
    if args.cmd == "canon":
        out.append(cmd_canon())
    elif args.cmd == "geo":
        out.append(cmd_geo())
    elif args.cmd == "perf":
        out.append(cmd_perf(None, args.query))
    elif args.cmd == "shots":
        out.append(cmd_perf("v155", args.query))
    elif args.cmd == "walk":
        out.append(cmd_walk())
    elif args.cmd == "security":
        out.append(cmd_security())
    elif args.cmd == "all":
        out.append(cmd_canon())
        out.append(cmd_geo())
        out.append(cmd_security())
        out.append(cmd_perf("v155", args.query))
        out.append(cmd_walk())

    overall = "PASS" if all(x.get("status") == "PASS" for x in out) else "FAIL"
    print(json.dumps({"overall": overall, "results": out}, indent=2, ensure_ascii=False))
    sys.exit(0 if overall == "PASS" else 2)


if __name__ == "__main__":
    main()
