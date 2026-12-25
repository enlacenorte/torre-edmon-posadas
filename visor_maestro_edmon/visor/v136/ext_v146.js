// V146 — correcciones pedidas por el usuario el 22/12/2026 (pines georreferenciados de Entorno, PB, P6/P7 y SS).
// Todo se aplica en tiempo de ejecución sobre el GLB (Blender desinstalado). Coordenadas canon (X, Y, Z) -> glTF (x=X, y=Z, z=-Y).
// La colisión se construyó ANTES de este módulo (ext_v136.js): reasignar triángulos a otro material no la altera; lo nuevo que deba
// bloquear devuelve `bloqueos` (cajas AABB) para sumarlas a bloqueosFijos.
import * as THREE from 'three';

const c2g = (X, Y, Z) => new THREE.Vector3(X, Z, -Y);
const mat = (hex, r = 0.85, m = 0.0, extra = {}) => new THREE.MeshStandardMaterial({ color: hex, roughness: r, metalness: m, ...extra });

/** Reasigna a `material` los triángulos (de los materiales dados) que cumplan pred(cx,cy,cz,nx,ny,nz,bb) en coordenadas canon; bb=[x0,y0,z0,x1,y1,z1]. */
function reasignar(raices, nombresMat, pred, material, salida) {
  const v = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()], e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), n = new THREE.Vector3();
  let total = 0; const meshes = [];
  for (const r of raices) r && r.traverse((m) => { if (m.isMesh && m.geometry && m.geometry.index && m.material && nombresMat.has(m.material.name)) meshes.push(m); });
  for (const m of meshes) {
    m.updateWorldMatrix(true, false);
    const g = m.geometry, p = g.attributes.position, ix = g.index.array, keep = [], mover = [];
    for (let t = 0; t < ix.length; t += 3) {
      const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
      for (let j = 0; j < 3; j++) {
        v[j].fromBufferAttribute(p, ix[t + j]).applyMatrix4(m.matrixWorld);
        const c = [v[j].x, -v[j].z, v[j].y];
        for (let k = 0; k < 3; k++) { if (c[k] < mn[k]) mn[k] = c[k]; if (c[k] > mx[k]) mx[k] = c[k]; }
      }
      e1.subVectors(v[1], v[0]); e2.subVectors(v[2], v[0]); n.crossVectors(e1, e2).normalize();
      const cx = (mn[0] + mx[0]) / 2, cy = (mn[1] + mx[1]) / 2, cz = (mn[2] + mx[2]) / 2;
      (pred(cx, cy, cz, n.x, -n.z, n.y, [mn[0], mn[1], mn[2], mx[0], mx[1], mx[2]]) ? mover : keep).push(ix[t], ix[t + 1], ix[t + 2]);
    }
    if (!mover.length) continue;
    const pos = [], uv = [], nor = [];
    for (let t = 0; t < mover.length; t += 3) {
      for (let j = 0; j < 3; j++) v[j].fromBufferAttribute(p, mover[t + j]).applyMatrix4(m.matrixWorld);
      e1.subVectors(v[1], v[0]); e2.subVectors(v[2], v[0]); n.crossVectors(e1, e2).normalize();
      for (let j = 0; j < 3; j++) {
        pos.push(v[j].x, v[j].y, v[j].z); nor.push(n.x, n.y, n.z);
        const horiz = Math.abs(n.y) > 0.6; uv.push(horiz ? v[j].x * 0.7 : (Math.abs(n.x) > Math.abs(n.z) ? -v[j].z : v[j].x) * 0.7, horiz ? -v[j].z * 0.7 : v[j].y * 0.7);
      }
    }
    const ng = new THREE.BufferGeometry();
    ng.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); ng.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); ng.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    const nm = new THREE.Mesh(ng, material); nm.receiveShadow = true; nm.castShadow = true;
    g.setIndex(new THREE.BufferAttribute(new (ix.constructor)(keep), 1)); g.computeBoundingSphere();
    total += mover.length / 3; salida.add(nm);
  }
  return total;
}

// ---------------------------------------------------------------------------------------------------------------------
// Recorte de terreno: quita del césped de la barranca lo que atraviesa los subsuelos (celdas planas a z=-1,35 dentro del edificio).
// ---------------------------------------------------------------------------------------------------------------------
const lerpV = (a, b, t) => a.map((q, i) => q + (b[i] - q) * t);
function mitad(poly, eje, val, menor) {
  const out = [], n = poly.length;
  for (let i = 0; i < n; i++) {
    const a = poly[i], b = poly[(i + 1) % n], da = menor ? val - a[eje] : a[eje] - val, db = menor ? val - b[eje] : b[eje] - val;
    if (da >= 0) out.push(a);
    if ((da >= 0) !== (db >= 0)) out.push(lerpV(a, b, da / (da - db)));
  }
  return out;
}
function fuera(poly, r) {
  const piezas = []; let resto = poly;
  for (const [e, val, menor] of [[0, r.xa, true], [0, r.xb, false], [2, r.za, true], [2, r.zb, false]]) {
    const p1 = mitad(resto, e, val, menor); if (p1.length >= 3) piezas.push(p1);
    resto = mitad(resto, e, val, !menor); if (resto.length < 3) break;
  }
  return piezas;
}
/** rects canon [[X0,X1,Y0,Y1]]. Solo triángulos con y_glTF máximo < zMax. Los fragmentos restantes pasan a un mesh nuevo con el mismo material. */
function recortarTerreno(raices, nombreMat, rects, zMax, salida) {
  const rg = rects.map(([x0, x1, y0, y1]) => ({ xa: x0, xb: x1, za: -y1, zb: -y0 }));
  const meshes = []; for (const r of raices) r && r.traverse((m) => { if (m.isMesh && m.geometry && m.material && m.material.name === nombreMat) meshes.push(m); });
  let quitados = 0, nuevos = 0;
  const P = new THREE.Vector3(), N = new THREE.Vector3();
  for (const m of meshes) {
    m.updateWorldMatrix(true, false);
    const g = m.geometry, p = g.attributes.position, nr = g.attributes.normal, uvA = g.attributes.uv, ix = g.index ? g.index.array : null, cnt = ix ? ix.length : p.count;
    const keep = [], out = { pos: [], nor: [], uv: [] };
    const vert = (i) => { P.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld); if (nr) N.fromBufferAttribute(nr, i).transformDirection(m.matrixWorld); else N.set(0, 1, 0); return [P.x, P.y, P.z, N.x, N.y, N.z, uvA ? uvA.getX(i) : 0, uvA ? uvA.getY(i) : 0]; };
    let tocado = false;
    for (let t = 0; t < cnt; t += 3) {
      const ids = ix ? [ix[t], ix[t + 1], ix[t + 2]] : [t, t + 1, t + 2];
      const V = ids.map(vert);
      const x0 = Math.min(V[0][0], V[1][0], V[2][0]), x1 = Math.max(V[0][0], V[1][0], V[2][0]), z0 = Math.min(V[0][2], V[1][2], V[2][2]), z1 = Math.max(V[0][2], V[1][2], V[2][2]), yM = Math.max(V[0][1], V[1][1], V[2][1]);
      const toca = yM < zMax && rg.some((r) => x1 > r.xa && x0 < r.xb && z1 > r.za && z0 < r.zb);
      if (!toca) { keep.push(...ids); continue; }
      tocado = true; quitados++;
      let polys = [V];
      for (const r of rg) { const sig = []; for (const q of polys) { const qx0 = Math.min(...q.map((a) => a[0])), qx1 = Math.max(...q.map((a) => a[0])), qz0 = Math.min(...q.map((a) => a[2])), qz1 = Math.max(...q.map((a) => a[2])); if (qx1 > r.xa && qx0 < r.xb && qz1 > r.za && qz0 < r.zb) sig.push(...fuera(q, r)); else sig.push(q); } polys = sig; }
      for (const q of polys) for (let k = 1; k < q.length - 1; k++) for (const w of [q[0], q[k], q[k + 1]]) { out.pos.push(w[0], w[1], w[2]); out.nor.push(w[3], w[4], w[5]); out.uv.push(w[6], w[7]); nuevos++; }
    }
    if (!tocado) continue;
    if (ix) g.setIndex(new THREE.BufferAttribute(new ix.constructor(keep), 1)); else { /* sin índice: se omite */ }
    g.computeBoundingSphere();
    if (out.pos.length) {
      const ng = new THREE.BufferGeometry();
      ng.setAttribute('position', new THREE.Float32BufferAttribute(out.pos, 3)); ng.setAttribute('normal', new THREE.Float32BufferAttribute(out.nor, 3)); ng.setAttribute('uv', new THREE.Float32BufferAttribute(out.uv, 2));
      const nm = new THREE.Mesh(ng, m.material); nm.receiveShadow = true; salida.add(nm);
    }
  }
  return { quitados, trianguloNuevos: nuevos / 3 };
}

function rotulo(texto, w, h, fg = '#f4efe2', bg = '#101214', borde = null) {
  const c = document.createElement('canvas'); c.width = 512; c.height = Math.round(512 * h / w); const g = c.getContext('2d');
  g.fillStyle = bg; g.fillRect(0, 0, c.width, c.height);
  if (borde) { g.strokeStyle = borde; g.lineWidth = 10; g.strokeRect(5, 5, c.width - 10, c.height - 10); }
  g.fillStyle = fg; g.font = `bold ${Math.round(c.height * 0.46)}px system-ui, Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  const partes = texto.split('\n'); partes.forEach((s, i) => g.fillText(s, c.width / 2, c.height * ((i + 1) / (partes.length + 1)), c.width * 0.92));
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t }));
}

function texHormigon() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#8f9091'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2400; i++) { const v = 120 + Math.floor(Math.random() * 40); g.fillStyle = `rgba(${v},${v},${v + 2},0.35)`; g.fillRect(Math.random() * 256, Math.random() * 256, 1 + Math.random() * 3, 1 + Math.random() * 3); }
  g.strokeStyle = 'rgba(40,40,44,0.45)'; g.lineWidth = 1.5; for (let i = 0; i <= 2; i++) { g.beginPath(); g.moveTo(0, i * 128); g.lineTo(256, i * 128); g.stroke(); g.beginPath(); g.moveTo(i * 128, 0); g.lineTo(i * 128, 256); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t;
}

function texCespedVivo() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#3f6b2f'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 4800; i++) {
    const v = 72 + Math.floor(Math.random() * 58);
    g.fillStyle = `rgb(${Math.floor(v * 0.52)},${v},${Math.floor(v * 0.36)})`;
    g.fillRect(Math.random() * 256, Math.random() * 256, 2, 4);
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t;
}

export function aplicarV146({ scene, torre, entorno, mats = {} }) {
  const G = new THREE.Group(); G.name = 'Pines_V146';
  const informe = {}, bloqueos = [];
  const marron = mat(0x6b4630, 0.88), marronClaro = mat(0xb48f66, 0.88), beigeOscuro = mat(0xa8916f, 0.9);
  const negro = mat(0x16181c, 0.92), blanco = mat(0xf1f1ee, 0.8), amarillo = mat(0xe3b505, 0.6), alu = mat(0xc3c7ca, 0.3, 0.75);
  const IVORY = new Set(['M_IvoryPlaster']);

  // ===== PIN #3 [Piso P1]: toda la gran terraza oeste/suroeste de P1 con césped uniforme y textura vívida =====
  const matCespedP1 = new THREE.MeshStandardMaterial({ map: texCespedVivo(), roughness: 0.92, metalness: 0.0 });
  informe.cespedP1 = reasignar([torre], new Set(['M_BarrancaGrass']), (cx, cy, cz, nx, ny, nz, b) => nz > 0.7 && b[2] >= 5.65 && b[5] <= 5.85 && b[0] >= -4.8 && b[3] <= 10.0 && b[1] >= -8.5 && b[4] <= 21.2, matCespedP1, G);

  // ===== PIN #14/#15 [P6]: columnas (parrillas) de balcón, de la azotea al primer piso, en marrón =====
  informe.columnasMarron = reasignar([torre], IVORY, (cx, cy, cz, nx, ny, nz, b) => Math.abs(nz) < 0.35 && b[2] >= 5.6 && b[5] <= 50.6 && b[1] >= 14.35 && b[4] <= 16.30
    && ((b[0] >= 15.45 && b[3] <= 16.48) || (b[0] >= 12.43 && b[3] <= 13.45)), marron, G);
  // ===== PIN #13 [P7]: pared central de fachada (entre los balcones A y B) en marrón claro =====
  informe.paredCentral = reasignar([torre], IVORY, (cx, cy, cz, nx, ny, nz, b) => Math.abs(nz) < 0.35 && ny > -0.3 && b[0] >= 13.30 && b[3] <= 15.60 && b[1] >= 14.10 && b[4] <= 14.45 && b[2] >= 5.6 && b[5] <= 50.6, marronClaro, G);
  // ===== PIN #16 [P6]: bordes externos de los balcones (cantos de losa) en beige oscuro, todo el edificio =====
  informe.bordesBalcon = reasignar([torre], IVORY, (cx, cy, cz, nx, ny, nz, b) => Math.abs(nz) < 0.35 && (b[5] - b[2]) <= 0.46 && (b[5] - b[2]) >= 0.2 && cy > 14.45 && b[2] >= 5.0 && b[0] >= -0.2 && b[3] <= 29, beigeOscuro, G);

  // ===== PIN #16 [SS]: cochera del subsuelo — piso de hormigón, techo y paredes negros, columnas blancas, señalización =====
  const rectsSS = [[-4.62, 28.37, 0.0, 20.87], [-4.62, 9.40, -8.27, 0.0]];
  informe.terrenoSS = recortarTerreno([entorno, torre], 'M_BarrancaGrass', rectsSS, 0.1, G);
  const enSS = (b) => b[0] >= -4.75 && b[3] <= 28.5 && b[1] >= -8.4 && b[4] <= 21.0;
  informe.techoSS = reasignar([torre], new Set(['M_ConcreteHA']), (cx, cy, cz, nx, ny, nz, b) => nz < -0.9 && b[2] >= -0.33 && b[5] <= -0.27 && enSS(b), negro, G);
  informe.paredesSS = reasignar([torre], new Set(['M_IvoryPlaster', 'M_InteriorWall']), (cx, cy, cz, nx, ny, nz, b) => Math.abs(nz) < 0.5 && b[2] >= -3.0 && b[5] <= -0.2 && enSS(b), negro, G);
  // el piso del subsuelo: hormigón alisado claro con juntas (sobre la losa existente), solo dentro del subsuelo
  const matPiso = new THREE.MeshStandardMaterial({ map: texHormigon(), roughness: 0.9, metalness: 0.0 }); matPiso.map.repeat.set(1, 1);
  informe.pisoSS = reasignar([torre], new Set(['M_ConcreteHA']), (cx, cy, cz, nx, ny, nz, b) => nz > 0.9 && b[2] >= -2.83 && b[5] <= -2.77 && enSS(b), matPiso, G);
  // columnas: se detectan en el modelo (prismas de la losa -2,80 al remate) y se enfundan en blanco solo dentro del subsuelo
  const cols = [];
  {
    const v = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
    torre.traverse((m) => {
      if (!m.isMesh || !m.material || m.material.name !== 'M_ConcreteHA' || !m.geometry.index) return;
      m.updateWorldMatrix(true, false); const p = m.geometry.attributes.position, ix = m.geometry.index.array;
      for (let t = 0; t < ix.length; t += 3) {
        const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
        for (let j = 0; j < 3; j++) { v[j].fromBufferAttribute(p, ix[t + j]).applyMatrix4(m.matrixWorld); const c = [v[j].x, -v[j].z, v[j].y]; for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], c[k]); mx[k] = Math.max(mx[k], c[k]); } }
        if (mx[2] - mn[2] < 40 || mn[2] > -2.7 || mx[0] - mn[0] > 1.2 || mx[1] - mn[1] > 1.2 || !enSS([mn[0], mn[1], 0, mx[0], mx[1], 0])) continue;
        let cl = cols.find((q) => mn[0] <= q[1] + 0.03 && mx[0] >= q[0] - 0.03 && mn[1] <= q[3] + 0.03 && mx[1] >= q[2] - 0.03);
        if (cl) { cl[0] = Math.min(cl[0], mn[0]); cl[1] = Math.max(cl[1], mx[0]); cl[2] = Math.min(cl[2], mn[1]); cl[3] = Math.max(cl[3], mx[1]); } else cols.push([mn[0], mx[0], mn[1], mx[1]]);
      }
    });
  }
  const zS0 = -2.8, zS1 = -0.3;
  for (const [x0, x1, y0, y1] of cols) {
    const w = x1 - x0 + 0.04, d = y1 - y0 + 0.04, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    const fun = new THREE.Mesh(new THREE.BoxGeometry(w, zS1 - zS0, d), blanco); fun.position.copy(c2g(cx, cy, (zS0 + zS1) / 2)); fun.userData.sinColision = true; fun.receiveShadow = true; G.add(fun);
    for (const [zb, zt, mt] of [[zS0, zS0 + 0.25, negro], [zS0 + 0.25, zS0 + 0.50, amarillo]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w + 0.01, zt - zb, d + 0.01), mt); b.position.copy(c2g(cx, cy, (zb + zt) / 2)); b.userData.sinColision = true; G.add(b); }
  }
  informe.columnasSS = cols.length;
  // señalización: cartelería de nivel en columnas, salidas y ascensores, luminarias de techo
  const verde = '#0b7a3b';
  const cartel = (txt, w, h, x, y, z, ang, fg, bg, borde) => { const m = rotulo(txt, w, h, fg, bg, borde); m.position.copy(c2g(x, y, z)); m.rotation.y = ang; m.userData.sinColision = true; G.add(m); return m; };
  cartel('SALIDA\nESCALERA', 1.0, 0.42, 14.87, 5.47, -0.85, -Math.PI / 2, '#ffffff', verde, '#ffffff');
  cartel('ASCENSORES\nA · B', 1.1, 0.42, 18.95, 8.98, -0.85, -Math.PI / 2, '#ffffff', '#1d3557', '#ffffff');
  cartel('ASCENSORES\nA · B', 1.1, 0.42, 9.95, 8.98, -0.85, Math.PI / 2, '#ffffff', '#1d3557', '#ffffff');
  cols.slice(0, 40).forEach(([x0, x1, y0, y1], i) => {
    const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; if (i % 2) return;
    cartel('SS −2,80\nCOCHERAS', 0.5, 0.3, cx, cy, -1.25, 0, '#101214', '#f2c200', null).position.z = -(y0 - 0.025);
  });
  const lumi = mat(0xffffff, 0.4, 0, { emissive: 0xffffff, emissiveIntensity: 1.6 });
  for (const yL of [2.4, 7.0, 12.2, 17.0]) for (let xL = -3.0; xL <= 27.0; xL += 3.0) { const l = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.04, 0.12), lumi); l.position.copy(c2g(xL, yL, -0.33)); l.userData.sinColision = true; G.add(l); }
  // luces puntuales suaves dentro del subsuelo para distinguir las paredes/techo negros y columnas blancas
  for (const [lx, ly] of [[2.5, 4.0], [2.5, 14.0], [14.0, 13.0], [23.0, 14.0]]) {
    const pl = new THREE.PointLight(0xfff4e4, 2.2, 18, 1.5); pl.position.copy(c2g(lx, ly, -0.55)); G.add(pl);
  }
  // flechas de circulación sobre el piso del subsuelo (pasillo central y de acceso a la rampa)
  const flechaMat = new THREE.MeshBasicMaterial({ color: 0xf4efe2 });
  const flecha = (x, y, ang) => { const s = new THREE.Shape(); s.moveTo(0.7, 0); s.lineTo(0.15, 0.32); s.lineTo(0.15, 0.1); s.lineTo(-0.7, 0.1); s.lineTo(-0.7, -0.1); s.lineTo(0.15, -0.1); s.lineTo(0.15, -0.32); s.closePath(); const m = new THREE.Mesh(new THREE.ShapeGeometry(s), flechaMat); m.rotation.x = -Math.PI / 2; m.rotation.z = ang; m.position.copy(c2g(x, y, -2.77)); m.userData.sinColision = true; G.add(m); };
  for (const [x, y, a] of [[4.2, 10.2, 0], [7.8, 10.2, 0], [12.0, 12.4, 0], [16.5, 12.4, 0], [21.0, 12.4, 0], [25.0, 12.4, 0], [4.2, 14.5, Math.PI], [7.8, 14.5, Math.PI]]) flecha(x, y, a);

  // ===== PIN #7 [Entorno]: continuidad del muro bajo junto a la vereda =====
  {
    let matLad = null; entorno && entorno.traverse((m) => { if (!matLad && m.isMesh && m.material && m.material.name === 'M_LinderoBrick') matLad = m.material; });
    matLad = matLad || mat(0xb8654a, 0.85);
    const X0 = 51.93, X1 = 52.49, YA = -12.69, YB = 19.6, ZTOP_SUR = 0.30, ZBASE = -2.20;
    const raycaster = new THREE.Raycaster(); const objs = []; entorno && entorno.traverse((m) => { if (m.isMesh && m.material && /Barranca|Soil|Promenade|Road|Lindero/.test(m.material.name || '')) objs.push(m); });
    const pts = [];
    for (let y = YA; y <= YB + 1e-6; y += 1.0) {
      raycaster.set(new THREE.Vector3((X0 + X1) / 2, 40, -y), new THREE.Vector3(0, -1, 0));
      const h = raycaster.intersectObjects(objs, false);
      pts.push([y, h.length ? h[0].point.y : -1.35]);
    }
    // coronación suave: empalma exactamente en Z=0.30 al Sur (Y=-12.69) con el muro existente y mantiene ~0,85 m sobre el terreno hacia el Norte
    const rawAlto = pts.map(([y, g]) => {
      const f = (y - YA) / (YB - YA);
      const baseLin = ZTOP_SUR * (1 - f) + (-0.55) * f;
      return Math.max(baseLin, g + 0.85);
    });
    const alto = rawAlto.map((v, i) => {
      if (i === 0) return ZTOP_SUR;
      let s = 0, c = 0; for (let k = Math.max(0, i - 1); k <= Math.min(rawAlto.length - 1, i + 1); k++) { s += rawAlto[k]; c++; }
      return s / c;
    });
    informe.muroBajo = { sueloMax: +Math.max(...pts.map((q) => q[1])).toFixed(2), topeIni: +alto[0].toFixed(2), topeFin: +alto[alto.length - 1].toFixed(2), tramos: pts.length - 1 };
    const pos = [], uv = [];
    const V = (i, lado, nivel) => [lado ? X1 : X0, nivel ? alto[i] : ZBASE, -pts[i][0]];
    const pushQuad = (a, b2, c, d, top = false) => {
      const addV = (p) => { pos.push(...p); uv.push(top ? p[0] * 0.5 : -p[2] * 0.4, top ? -p[2] * 0.5 : p[1] * 0.4); };
      addV(a); addV(b2); addV(c); addV(a); addV(c); addV(d);
    };
    for (let i = 0; i < pts.length - 1; i++) {
      pushQuad(V(i, 0, 0), V(i + 1, 0, 0), V(i + 1, 0, 1), V(i, 0, 1), false);
      pushQuad(V(i, 1, 0), V(i, 1, 1), V(i + 1, 1, 1), V(i + 1, 1, 0), false);
      pushQuad(V(i, 0, 1), V(i + 1, 0, 1), V(i + 1, 1, 1), V(i, 1, 1), true);
      bloqueos.push({ x0: X0, x1: X1, z0: -pts[i + 1][0], z1: -pts[i][0], yMin: ZBASE, yMax: Math.max(alto[i], alto[i + 1]), activo: () => true });
    }
    const last = pts.length - 1;
    pushQuad(V(last, 0, 0), V(last, 0, 1), V(last, 1, 1), V(last, 1, 0), false);
    const gm = new THREE.BufferGeometry();
    gm.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    gm.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    gm.computeVertexNormals();
    const matMuro = matLad.clone(); matMuro.side = THREE.DoubleSide;
    const muro = new THREE.Mesh(gm, matMuro); muro.castShadow = true; muro.receiveShadow = true; muro.userData.sinColision = true; G.add(muro);
  }

  // ===== PIN #8/#9 [PB]: baulera de servicio (cuña cerrada bajo la rampa) y bicicletero frontal =====
  {
    const acero = mat(0x2f343a, 0.55, 0.45), hoja = mat(0x5d646c, 0.5, 0.5), asa = mat(0x0f1113, 0.4, 0.6);
    // Rampa PB->EP: en X=17.565 el intradós está en Z=0.995 m y desciende hasta Z=0 en X=21.70; ancho libre Y=0.28..3.36 (3.08 m)
    const xF = 17.565, xB = 21.65, hF = 0.98, yA = 0.28, yB = 3.36, yMid = (yA + yB) / 2, wY = yB - yA;
    const bau = new THREE.Group(); bau.name = 'Baulera_Servicio_PB';
    // cuerpo en cuña ajustado exactamente al intradós de la rampa (no traspasa la losa)
    const sh = new THREE.Shape();
    sh.moveTo(xF, 0); sh.lineTo(xB, 0); sh.lineTo(xB, 0.04); sh.lineTo(xF, hF); sh.closePath();
    const cuerpo = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: wY, bevelEnabled: false }), acero);
    cuerpo.position.set(0, 0, -yB); cuerpo.castShadow = true; cuerpo.receiveShadow = true; bau.add(cuerpo);
    // marco perimetral frontal (-X) y dos hojas de servicio abatibles con bisagras y manijas
    const doorW = (wY - 0.24) / 2;
    for (const sgn of [-1, 1]) {
      const yc = yMid + sgn * (doorW / 2 + 0.03);
      const t = new THREE.Mesh(new THREE.BoxGeometry(0.035, hF - 0.10, doorW), hoja);
      t.position.copy(c2g(xF - 0.02, yc, hF / 2)); t.castShadow = true; bau.add(t);
      const a = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.18, 0.028), asa);
      a.position.copy(c2g(xF - 0.05, yc - sgn * (doorW / 2 - 0.14), hF * 0.55)); bau.add(a);
      for (const zb of [0.22, hF - 0.22]) {
        const b = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, 0.09, 8), asa);
        b.position.copy(c2g(xF - 0.035, yc + sgn * (doorW / 2 - 0.02), zb)); bau.add(b);
      }
    }
    const rot = rotulo('BAULERA DE SERVICIO', 0.95, 0.18, '#f4efe2', '#1d3557', '#f4efe2');
    rot.position.copy(c2g(xF - 0.045, yMid, hF - 0.16)); rot.rotation.y = -Math.PI / 2; bau.add(rot);
    bau.traverse((o) => { if (o.isMesh) o.userData.sinColision = true; }); G.add(bau);
    // V150: bloquear solo la frente de la baulera en PB (Z<=0.08 m) sin obstaculizar a quien sube por encima de la rampa PB->EP
    bloqueos.push({ x0: xF - 0.05, x1: 18.6, z0: -yB, z1: -yA, yMin: -0.4, yMax: 0.08, activo: () => true });

    // bicicletero frontal (rueda delantera) delante de la puerta del mueble, centrado en el ancho real bajo la rampa (Y=0.38..3.26)
    const bici = new THREE.Group(); bici.position.copy(c2g(12.442, yMid, 0));
    const tubo = (a, b, r, mt) => { const d = new THREE.Vector3().subVectors(b, a), Lg = d.length(); const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, Lg, 8), mt); m.position.copy(a).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); m.castShadow = true; return m; };
    const base = new THREE.Mesh(new THREE.BoxGeometry(0.50, 0.05, 2.84), alu); base.position.set(0, 0.025, 0); bici.add(base);
    const colores = [0xb3261e, 0x1d3f6e, 0x2c4a3a, 0xe8c547, 0x58606a];
    for (let k = 0; k < 5; k++) {
      const zc = -1.12 + k * 0.56;
      for (const dz of [-0.11, 0.11]) bici.add(tubo(new THREE.Vector3(0.0, 0.05, zc + dz), new THREE.Vector3(0.0, 0.60, zc + dz), 0.014, alu));
      bici.add(tubo(new THREE.Vector3(0.0, 0.60, zc - 0.11), new THREE.Vector3(0.0, 0.60, zc + 0.11), 0.014, alu));
      if (k === 2) continue; // plaza central libre
      const cm = mat(colores[k], 0.4, 0.5), neg = mat(0x0a0a0a, 0.9);
      for (const sx of [-0.82, 0.18]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.024, 8, 24), neg); r.rotation.y = Math.PI / 2; r.position.set(sx, 0.35, zc); bici.add(r); }
      bici.add(tubo(new THREE.Vector3(-0.82, 0.35, zc), new THREE.Vector3(-0.38, 0.70, zc), 0.02, cm), tubo(new THREE.Vector3(-0.38, 0.70, zc), new THREE.Vector3(0.1, 0.70, zc), 0.02, cm), tubo(new THREE.Vector3(0.1, 0.70, zc), new THREE.Vector3(0.18, 0.35, zc), 0.02, cm), tubo(new THREE.Vector3(-0.38, 0.70, zc), new THREE.Vector3(-0.30, 0.92, zc), 0.015, neg), tubo(new THREE.Vector3(0.1, 0.70, zc), new THREE.Vector3(0.12, 0.96, zc), 0.015, neg));
      const man = tubo(new THREE.Vector3(0.12, 0.96, zc - 0.20), new THREE.Vector3(0.12, 0.96, zc + 0.20), 0.012, neg); bici.add(man);
    }
    bici.traverse((o) => { if (o.isMesh) o.userData.sinColision = true; }); G.add(bici);
    // cartel de bicicletero montado arriba sobre el intradós (sin tapar la baulera del fondo)
    const rb = rotulo('BICICLETERO', 0.95, 0.22, '#101214', '#f2c200', null);
    rb.position.copy(c2g(12.442, yMid, 1.92)); rb.rotation.y = -Math.PI / 2; rb.userData.sinColision = true; G.add(rb);
  }

  scene.add(G);
  return { grupo: G, informe, bloqueos };
}
