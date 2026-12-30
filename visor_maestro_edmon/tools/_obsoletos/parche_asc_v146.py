import re
p = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\visor\v136\ascensores.js"
s = open(p, encoding="utf-8", errors="surrogateescape", newline="").read()
NL = "\r\n" if "\r\n" in s else "\n"

# 1) bloque de cabina lateral -> multi-lado
a = s.index("      const lado = extrasE.find((q) => lateral(q.cara));")
b = s.index("      if (E.stopByKey.PBN) {")
nuevo = NL.join([
"      // V146: la cabina puede tener puerta lateral en los dos lados (A: Oeste en SS, Este en PB y pisos tipo)",
"      const carasLat = [...new Set(extrasE.filter((q) => lateral(q.cara)).map((q) => q.cara))];",
"      E.lados = {}; E.ladoCaras = carasLat; E.ladoCara = carasLat[0] || null;",
"      for (const cara of carasLat) {",
"        const c = M.cabCenterGltf, sx = cara === 'W' ? -1 : 1;",
"        cabinaLateral(cab, mats, sx, sx > 0);",
"        const steel = mats.M_SteelAppliance;",
"        const mk = (n, sz) => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.05, 2.12, 0.48), steel); m.position.set(c[0] + sx * 0.685, 1.06, c[2] + sz * M.dw * 0.245); m.name = n; m.castShadow = true; decor.add(m); return m; };",
"        const hojas = [mk(`CD_${eid}3${cara}_L`, 1), mk(`CD_${eid}3${cara}_R`, -1)];",
"        E.lados[cara] = { hojas, base: hojas.map((m) => m.position.clone()), sL: new THREE.Vector3(0, 0, 1), sR: new THREE.Vector3(0, 0, -1) };",
"      }",
""])
s = s[:a] + nuevo + s[b:]

# 2) aplicarPuertas
old = re.search(r"    if \(E\.cabLeaves3\) \{ E\.cabLeaves3\[0\][^\n]*\n", s)
assert old, "aplicarPuertas"
rep = NL.join([
"    if (E.lados) for (const [cara, Ld] of Object.entries(E.lados)) {",
"      const dd = cf === cara ? d : 0;",
"      Ld.hojas[0].position.copy(Ld.base[0]).addScaledVector(Ld.sL, D * dd); Ld.hojas[1].position.copy(Ld.base[1]).addScaledVector(Ld.sR, D * dd);",
"      Ld.hojas.forEach((m, i) => { m.position.y = Ld.base[i].y + s.z; });",
"    }", ""])
s = s[:old.start()] + rep + s[old.end():]

# 3) plataforma
old = re.search(r"      if \(!ok && E\.ladoCara[^\n]*\n", s)
assert old, "plataforma"
rep = "      if (!ok && E.ladoCaras) for (const lc of E.ladoCaras) if (Math.abs(dz) < 0.60 && (lc === 'W' ? (dx > -1.10 && dx < 0) : (dx < 1.10 && dx > 0))) ok = true;" + NL
s = s[:old.start()] + rep + s[old.end():]

# 4) ocultar hojas Sur horneadas de los niveles que pasan a puerta lateral
anchor = "      const cab = byName[M.cab]; E.cab = cab; E.cabBaseY = cab.position.y;"
assert anchor in s
ins = NL.join([
"      // V146: en los niveles cuya puerta pasa a otra cara se retira la hoja Sur horneada (queda una sola puerta por nivel)",
"      for (const q of extrasE) { for (const sfx of ['L', 'R']) { const h = byName[`LD_${eid}_${q.key}_${sfx}`]; if (h) h.visible = false; } }",
""])
s = s.replace(anchor, ins + anchor, 1)
open(p, "w", encoding="utf-8", errors="surrogateescape", newline="").write(s)
print("ok", s.count("E.lados"), s.count("cabLeaves3"))
