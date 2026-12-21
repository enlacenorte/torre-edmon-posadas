from pathlib import Path
R = Path(r"C:\Proyecto Antigravity Edmon")
js = (R / r"_ground\V135_croquis_preview\blocks\asc_js.txt").read_text(encoding="utf-8")
# binding diferido de materiales (los GLB cargan en orden indeterminado)
a = js.index("        const mL = mats[M.dispMat];")
b = js.index("        E.slideL = new THREE.Vector3")
js = js[:a] + "        if (M.hasCabDisplay) E.tC = ascCanvas(448, 400);\n" + js[b:]
js = js.replace("      const mats = {}; root.traverse((n) => { if (n.isMesh && n.material && n.material.name) mats[n.material.name] = n.material; });\n      scene.traverse((n) => { if (n.isMesh && n.material && /^M_(Cab)?Display/.test(n.material.name || '')) mats[n.material.name] = n.material; });\n", "")
js = js.replace("    function ascGo(eid, level) {", """    function ascBindPending() {
      const need = [];
      for (const E of Object.values(ASC.el)) { if (!E.boundL) need.push([E, 'L']); if (E.tC && !E.boundC) need.push([E, 'C']); }
      if (!need.length) { ASC.allBound = true; return; }
      const found = {};
      scene.traverse((n) => { if (n.isMesh && n.material && /^M_(Cab)?Display/.test(n.material.name || '')) found[n.material.name] = n.material; });
      for (const [E, k] of need) {
        const m = found[k === 'L' ? E.man.dispMat : E.man.cabDispMat]; if (!m) continue;
        const tex = k === 'L' ? E.tL.t : E.tC.t;
        m.map = tex; m.emissiveMap = tex; m.emissive = new THREE.Color(1, 1, 1); m.emissiveIntensity = (k === 'L') ? 1.4 : 1.3; m.color.set(0x000000); m.needsUpdate = true;
        if (k === 'L') E.boundL = true; else E.boundC = true;
      }
    }
    function ascGo(eid, level) {""", 1)
js = js.replace("      if (!ASC.ready) return;\n", "      if (!ASC.ready) return;\n      if (!ASC.allBound && ((ASC._f = (ASC._f || 0) + 1) % 45) === 1) ascBindPending();\n", 1)
p = R / r"visor_maestro_edmon\visor\index.html"
h = p.read_text(encoding="utf-8")
assert "ASCENSORES FUNCIONALES" not in h
old_files = "      { url: `../assets/v112_entorno_superior.glb?rev=${BUILD_REV}`, key: 'entorno' },\n"
assert old_files in h
h = h.replace(old_files, old_files + "      { url: `../assets/ascensores.glb?rev=${BUILD_REV}`, key: 'asc' },\n", 1)
old_cb = "        if (item.key === 'torre') torreRoot = gltf.scene;\n        else entornoRoot = gltf.scene;\n        scene.add(gltf.scene);\n"
assert old_cb in h
h = h.replace(old_cb, "        if (item.key === 'torre') torreRoot = gltf.scene;\n        else if (item.key === 'entorno') entornoRoot = gltf.scene;\n        scene.add(gltf.scene);\n        if (item.key === 'asc') { try { initAscensores(gltf.scene); } catch (e) { console.warn('ascensores', e); } }\n", 1)
anchor = "    loadSavedPins();\n    loadSavedTags();\n"
assert anchor in h
h = h.replace(anchor, js + "\n" + anchor, 1)
old_loop = "      // Keep numbered pin badges legible regardless of camera zoom/distance\n"
assert old_loop in h
h = h.replace(old_loop, "      try { ascTick(dt); } catch (e) { /* ascensores no deben romper el visor */ }\n" + old_loop, 1)
h = h.replace("v135_20261221", "v135_20261221b")
p.write_text(h, encoding="utf-8")
print("index.html parcheado", len(h))
