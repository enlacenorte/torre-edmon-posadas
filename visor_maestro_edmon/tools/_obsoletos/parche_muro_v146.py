p = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\visor\v136\ext_v146.js"
s = open(p, encoding="utf-8-sig").read()
a = s.index("    let gmax = -99;")
b = s.index("  // ===== PIN #8/#9 [PB]")
nuevo = """    const pts = [];
    for (let y = YA; y <= YB + 1e-6; y += 1.0) { raycaster.set(new THREE.Vector3((X0 + X1) / 2, 40, -y), new THREE.Vector3(0, -1, 0)); const h = raycaster.intersectObjects(objs, false); pts.push([y, h.length ? h[0].point.y : -1.35]); }
    const alto = pts.map(([y, g], i) => { let m = g; for (let k = Math.max(0, i - 2); k <= Math.min(pts.length - 1, i + 2); k++) m = Math.max(m, pts[k][1]); return Math.max(ZTOP, m + 0.9); });
    informe.muroBajo = { sueloMax: +Math.max(...pts.map((q) => q[1])).toFixed(2), topeMax: +Math.max(...alto).toFixed(2), tramos: pts.length - 1 };
    // muro de perfil variable: base enterrada y coronación a 0,9 m sobre el terreno (mismo tope 0,30 que el tramo existente al inicio)
    const pos = []; const V = (i, lado, nivel) => [lado ? X1 : X0, nivel ? alto[i] : ZBASE, -pts[i][0]];
    const tri = (a, b2, c) => pos.push(...a, ...b2, ...c); const quad = (a, b2, c, d) => { tri(a, b2, c); tri(a, c, d); };
    for (let i = 0; i < pts.length - 1; i++) {
      quad(V(i, 0, 0), V(i + 1, 0, 0), V(i + 1, 0, 1), V(i, 0, 1));
      quad(V(i, 1, 0), V(i, 1, 1), V(i + 1, 1, 1), V(i + 1, 1, 0));
      quad(V(i, 0, 1), V(i + 1, 0, 1), V(i + 1, 1, 1), V(i, 1, 1));
      bloqueos.push({ x0: X0, x1: X1, z0: -pts[i + 1][0], z1: -pts[i][0], yMin: ZBASE, yMax: Math.max(alto[i], alto[i + 1]), activo: () => true });
    }
    const last = pts.length - 1; quad(V(last, 0, 0), V(last, 0, 1), V(last, 1, 1), V(last, 1, 0));
    const gm = new THREE.BufferGeometry(); gm.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); gm.computeVertexNormals();
    const matMuro = matLad.clone(); matMuro.side = THREE.DoubleSide;
    const muro = new THREE.Mesh(gm, matMuro); muro.castShadow = true; muro.receiveShadow = true; muro.userData.sinColision = true; G.add(muro);
  }

"""
s = s[:a] + nuevo + s[b:]
# mat: el material LinderoBrick tiene textura en uv; se usa color plano si no hay uv
open(p, "w", encoding="utf-8").write(s)
print("ok")
