#!/usr/bin/env python3
"""
hornear_v155.py — Horneado headless sin Blender (Three.js + Playwright + gltfpack meshopt).
1. Carga el visor en modo ?hornear=1 (aplica parches, mobiliario V155 y batching estatico).
2. Exporta torre estatica, entorno estatico, colision binaria COL1 y metadata de puertas/bloqueos.
3. Comprime con gltfpack (meshoptimizer: -cc -kn -km -vp 16 para torre, -vpf para entorno 14 km).
4. Genera nombres con hash de contenido y actualiza assets/manifest.json.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
VISOR_ROOT = ROOT / "visor_maestro_edmon"
ASSETS = VISOR_ROOT / "assets"
ASSETS_SRC = VISOR_ROOT / "assets_src"
GLTFPACK = VISOR_ROOT / "tools" / "asset_pipeline" / "node_modules" / ".bin" / "gltfpack.cmd"
PORT = 4193


def sha8(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:8]


def run_gltfpack(src: Path, dst: Path, extra_args: list[str]) -> None:
    cmd = [str(GLTFPACK), "-i", str(src), "-o", str(dst), "-cc", "-kn", "-km", *extra_args]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"gltfpack fallo ({res.returncode}): {res.stderr}\n{res.stdout}")
    print(f"[gltfpack] {src.name} ({src.stat().st_size/1e6:.2f} MB) -> {dst.name} ({dst.stat().st_size/1e6:.2f} MB)")


def main() -> None:
    ASSETS_SRC.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)

    # Limpiar versiones v155 previas con hash antiguo
    for old in ASSETS.glob("v155_*"):
        old.unlink()

    srv = subprocess.Popen(
        ["node", str(VISOR_ROOT / "tools" / "servir_visor.mjs"), str(PORT)],
        cwd=str(VISOR_ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(1.0)
    captured: dict[str, bytes] = {}
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(
                args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
            )
            pg = b.new_page(viewport={"width": 800, "height": 450})
            pg.on("console", lambda m: print(f"[browser:{m.type}] {m.text[:180]}") if m.type in ("error", "warning") or "[V155]" in m.text else None)
            pg.on("pageerror", lambda e: print(f"[pageerror] {e}"))

            def handle_upload(route):
                name = route.request.url.rsplit("/", 1)[-1]
                captured[name] = route.request.post_data_buffer or b""
                route.fulfill(status=200, content_type="application/json", body='{"ok":true}')

            pg.route(f"http://127.0.0.1:{PORT}/_bake_upload/*", handle_upload)
            t0 = time.time()
            pg.goto(f"http://127.0.0.1:{PORT}/visor/?hornear=1", wait_until="domcontentloaded")
            pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=240000)
            print(f"[hornear] Escena live cargada y consolidada en {time.time() - t0:.1f} s")

            stats = pg.evaluate("""async () => {
              const res = await window.__edmon.V.exportarHorneado();
              await fetch('/_bake_upload/torre_raw.glb', { method: 'POST', body: res.torreBytes });
              await fetch('/_bake_upload/entorno_raw.glb', { method: 'POST', body: res.entornoBytes });
              await fetch('/_bake_upload/colision.bin', { method: 'POST', body: res.colisionBytes });
              await fetch('/_bake_upload/meta.json', { method: 'POST', body: JSON.stringify(res.meta, null, 2) });
              return res.meta.stats;
            }""")
            print("[hornear] Export raw:", json.dumps(stats, indent=2))
            b.close()
    finally:
        srv.terminate()
        try:
            srv.wait(timeout=5)
        except Exception:
            srv.kill()

    torre_raw = ASSETS_SRC / "v155_torre_raw.glb"
    entorno_raw = ASSETS_SRC / "v155_entorno_raw.glb"
    torre_raw.write_bytes(captured["torre_raw.glb"])
    entorno_raw.write_bytes(captured["entorno_raw.glb"])

    # Comprimir con gltfpack (meshopt):
    # - Torre (~60m): -vp 16 (< 1 mm precision), sin fusionar materiales con nombre distinto (-km)
    # - Entorno (~14km): -vpf (float32 exacto sin cuantizacion escalonada), meshopt -cc
    torre_tmp = ASSETS_SRC / "v155_torre_opt.glb"
    entorno_tmp = ASSETS_SRC / "v155_entorno_opt.glb"
    asc_tmp = ASSETS_SRC / "v155_asc_opt.glb"
    run_gltfpack(torre_raw, torre_tmp, ["-vp", "16"])
    run_gltfpack(entorno_raw, entorno_tmp, ["-vpf"])
    run_gltfpack(ASSETS / "ascensores.glb", asc_tmp, ["-vp", "16"])

    # Escribir con hash de contenido en assets/ (seguro para Cache-Control: immutable en Vercel)
    t_bytes = torre_tmp.read_bytes()
    e_bytes = entorno_tmp.read_bytes()
    a_bytes = asc_tmp.read_bytes()
    c_bytes = gzip.compress(captured["colision.bin"], compresslevel=6)
    m_bytes = captured["meta.json"]

    t_name = f"v155_torre.{sha8(t_bytes)}.glb"
    e_name = f"v155_entorno.{sha8(e_bytes)}.glb"
    a_name = f"v155_ascensores.{sha8(a_bytes)}.glb"
    c_name = f"v155_colision.{sha8(c_bytes)}.bin.gz"
    m_name = f"v155_meta.{sha8(m_bytes)}.json"

    (ASSETS / t_name).write_bytes(t_bytes)
    (ASSETS / e_name).write_bytes(e_bytes)
    (ASSETS / a_name).write_bytes(a_bytes)
    (ASSETS / c_name).write_bytes(c_bytes)
    (ASSETS / m_name).write_bytes(m_bytes)

    total_glb_mb = round((len(t_bytes) + len(e_bytes) + len(a_bytes)) / 1e6, 2)
    manifest = {
        "version": "V155",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "torre": t_name,
        "entorno": e_name,
        "ascensores": a_name,
        "colision": c_name,
        "meta": m_name,
        "sizes_mb": {
            "torre": round(len(t_bytes) / 1e6, 2),
            "entorno": round(len(e_bytes) / 1e6, 2),
            "ascensores": round(len(a_bytes) / 1e6, 2),
            "total_glb": total_glb_mb,
            "colision": round(len(c_bytes) / 1e6, 2),
        },
    }
    (ASSETS / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("[hornear] Manifest final:", json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
