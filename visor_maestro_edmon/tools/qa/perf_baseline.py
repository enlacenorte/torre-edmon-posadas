#!/usr/bin/env python3
"""
perf_baseline.py — Baseline reproducible de rendimiento y capturas de referencia para Visor Torre Edmon.
Mide: draw calls, triangulos, geometrias, texturas, programas, mallas, instanciadas, luces, heap JS,
t_ready y captura 6 vistas maestras para comparacion visual por fase.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
VISOR_ROOT = ROOT / "visor_maestro_edmon"
CAP_DIR = VISOR_ROOT / "capturas_qa"
REF_PRESETS = [
    "aerea_barranca",
    "acceso_414",
    "fachada_norte",
    "terraza_p14",
    "hall_recepcion_led",
    "p10_living_balcon",
]

METRICS_JS = """() => {
  const E = window.__edmon;
  const r = E.renderer, s = E.scene;
  let meshes = 0, inst = 0, lights = 0, tris = 0;
  s.traverse(o => {
    if (o.isMesh) {
      meshes++;
      if (o.isInstancedMesh) inst++;
      const g = o.geometry;
      if (g) {
        const n = g.index ? g.index.count : (g.attributes.position ? g.attributes.position.count : 0);
        tris += (n / 3) * (o.isInstancedMesh ? o.count : 1);
      }
    }
    if (o.isLight) lights++;
  });
  r.render(s, E.camera);
  const i = r.info;
  return {
    calls: i.render.calls,
    triangles_rendered: i.render.triangles,
    geometries: i.memory.geometries,
    textures: i.memory.textures,
    programs: (i.programs || []).length,
    meshes,
    instanced: inst,
    lights,
    scene_tris: Math.round(tris),
    pixelRatio: r.getPixelRatio(),
    heapMB: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1e6) : null,
  };
}"""

SELECT_PRESET_JS = """(presetId) => {
  const E = window.__edmon;
  if (E.applyPresetById) {
    E.applyPresetById(presetId);
    E.renderer.render(E.scene, E.camera);
    return true;
  }
  const map = {
    aerea_barranca: 'Aérea · Barranca',
    acceso_414: 'Fachada Este · Frente',
    fachada_norte: 'Fachada Norte',
    terraza_p14: 'Terraza P14',
    hall_recepcion_led: 'PB · Hall Recepción',
    p10_living_balcon: 'P10 · Living',
  };
  const needle = map[presetId] || presetId;
  const btns = [...document.querySelectorAll('.cam-btn')];
  const btn = btns.find(b => b.textContent.includes(needle));
  if (btn) { btn.click(); E.renderer.render(E.scene, E.camera); return true; }
  return false;
}"""


def run_probe(port: int, out_json: Path, shots_prefix: str | None, query: str) -> dict:
    srv = subprocess.Popen(
        ["node", str(VISOR_ROOT / "tools" / "servir_visor.mjs"), str(port)],
        cwd=str(VISOR_ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(1.0)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(
                args=[
                    "--use-gl=swiftshader",
                    "--enable-unsafe-swiftshader",
                    "--ignore-gpu-blocklist",
                    "--enable-precise-memory-info",
                ]
            )
            pg = b.new_page(viewport={"width": 1280, "height": 720})
            errors = []
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.on(
                "console",
                lambda m: errors.append(m.text[:240]) if m.type == "error" else None,
            )
            url = f"http://127.0.0.1:{port}/visor/{query}"
            t0 = time.time()
            pg.goto(url, wait_until="domcontentloaded")
            pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=300000)
            t_ready = round(time.time() - t0, 2)

            # Esconder splash instantaneamente para capturas limpias
            pg.evaluate("""() => {
              document.body.classList.remove('edmon-splashing');
              const sp = document.getElementById('edmon-splash');
              if (sp) sp.classList.add('splash-hidden');
            }""")
            time.sleep(0.35)

            stats = pg.evaluate(METRICS_JS)
            stats["t_ready_s_swiftshader"] = t_ready
            stats["console_errors"] = errors

            # Verificar render a demanda ANTES de pausar rAF para capturas
            f0 = pg.evaluate("() => window.__edmon.renderer.info.render.frame")
            time.sleep(1.5)
            f1 = pg.evaluate("() => window.__edmon.renderer.info.render.frame")
            stats["idle_frames_in_1_5s"] = f1 - f0

            # En v154 (rAF continuo con 5138 draw calls) SwiftShader satura el compositor;
            # pausar rAF solo durante las capturas para evitar timeout sin alterar el render explicito.
            pg.evaluate("() => { window.__origRAF = window.requestAnimationFrame; window.requestAnimationFrame = () => 0; }")
            time.sleep(0.3)

            # Medir draw calls en interior (p10_living_balcon) y en aerea_barranca
            per_view = {}
            shots = []
            for pid in REF_PRESETS:
                ok = pg.evaluate(SELECT_PRESET_JS, pid)
                pg.evaluate("() => { const E = window.__edmon; E.renderer.shadowMap.needsUpdate = true; E.renderer.render(E.scene, E.camera); }")
                time.sleep(0.15)
                v_info = pg.evaluate("() => ({ calls: window.__edmon.renderer.info.render.calls, tris: window.__edmon.renderer.info.render.triangles })")
                per_view[pid] = {"ok": ok, **v_info}
                if shots_prefix:
                    CAP_DIR.mkdir(parents=True, exist_ok=True)
                    shot_path = CAP_DIR / f"{shots_prefix}_{pid}.png"
                    pg.screenshot(path=str(shot_path), animations="disabled", timeout=90000)
                    shots.append(str(shot_path))

            stats["per_view"] = per_view
            stats["shots"] = shots
            b.close()
    finally:
        srv.terminate()
        try:
            srv.wait(timeout=5)
        except Exception:
            srv.kill()

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8")
    return stats


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=4191)
    ap.add_argument("--out", type=str, default=str(CAP_DIR / "perf_v154.json"))
    ap.add_argument("--shots-prefix", type=str, default="ref_v154")
    ap.add_argument("--no-shots", action="store_true")
    ap.add_argument("--query", type=str, default="")
    args = ap.parse_args()
    stats = run_probe(args.port, Path(args.out), None if args.no_shots else args.shots_prefix, args.query)
    print(json.dumps(stats, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
