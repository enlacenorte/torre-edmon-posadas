// V151 — Correcciones de Torre Edmón y Rampas de Cocheras pedidas por el usuario (Pines #1, #2, #3, #4, #5, #13, #14, #15, #16).
// Todo se ejecuta sobre la malla GLB en tiempo real (sin Blender). Coordenadas canon (X, Y, Z=NPT) -> glTF (x=X, y=Z, z=-Y).
import * as THREE from 'three';
import { cajaCanon, retirarTriangulos } from './puertas.js';

const c2g = (X, Y, Z) => new THREE.Vector3(X, Z, -Y);

// ---------------------------------------------------------------------------------------------------------------------
// Recorte exacto Sutherland-Hodgman en planta XZ para limpiar césped o veredas superpuestas a las rampas de cochera
// ---------------------------------------------------------------------------------------------------------------------
const lerpV = (a, b, t) => a.map((q, i) => q + (b[i] - q) * t);
function mitad(poly, eje, val, menor) {
  const out = [], n = poly.length;
  for (let i = 0; i < n; i++) {
    const a = poly[i], b = poly[(i + 1) % n];
    const da = menor ? val - a[eje] : a[eje] - val;
    const db = menor ? val - b[eje] : b[eje] - val;
    if (da >= 0) out.push(a);
    if ((da >= 0) !== (db >= 0)) out.push(lerpV(a, b, da / (da - db)));
  }
  return out;
}
function fueraRect(poly, r) {
  const piezas = []; let resto = poly;
  for (const [e, val, menor] of [[0, r.xa, true], [0, r.xb, false], [2, r.za, true], [2, r.zb, false]]) {
    const p1 = mitad(resto, e, val, menor);
    if (p1.length >= 3) piezas.push(p1);
    resto = mitad(resto, e, val, !menor);
    if (resto.length < 3) break;
  }
  return piezas;
}
function recortarPorRects(raices, nombresMat, rectsCanon, zMin, zMax, salida) {
  const rg = rectsCanon.map(([x0, x1, y0, y1]) => ({ xa: x0, xb: x1, za: -y1, zb: -y0 }));
  const setM = new Set(nombresMat);
  const meshes = [];
  for (const r of raices) r && r.traverse((m) => { if (m.isMesh && m.geometry && m.material && setM.has(m.material.name)) meshes.push(m); });
  let quitados = 0, nuevos = 0;
  const P = new THREE.Vector3(), N = new THREE.Vector3();
  for (const m of meshes) {
    m.updateWorldMatrix(true, false);
    const g = m.geometry, p = g.attributes.position, nr = g.attributes.normal, uvA = g.attributes.uv;
    const ix = g.index ? g.index.array : null;
    const cnt = ix ? ix.length : p.count;
    const keepIdx = [], keepRaw = { pos: [], nor: [], uv: [] }, out = { pos: [], nor: [], uv: [] };
    const vert = (i) => {
      P.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld);
      if (nr) N.fromBufferAttribute(nr, i).transformDirection(m.matrixWorld); else N.set(0, 1, 0);
      return [P.x, P.y, P.z, N.x, N.y, N.z, uvA ? uvA.getX(i) : 0, uvA ? uvA.getY(i) : 0];
    };
    let tocado = false;
    for (let t = 0; t < cnt; t += 3) {
      const ids = ix ? [ix[t], ix[t + 1], ix[t + 2]] : [t, t + 1, t + 2];
      const V = ids.map(vert);
      const x0 = Math.min(V[0][0], V[1][0], V[2][0]), x1 = Math.max(V[0][0], V[1][0], V[2][0]);
      const z0 = Math.min(V[0][2], V[1][2], V[2][2]), z1 = Math.max(V[0][2], V[1][2], V[2][2]);
      const yMin = Math.min(V[0][1], V[1][1], V[2][1]), yMax = Math.max(V[0][1], V[1][1], V[2][1]);
      const toca = yMax >= zMin && yMin <= zMax && rg.some((r) => x1 > r.xa && x0 < r.xb && z1 > r.za && z0 < r.zb);
      if (!toca) {
        if (ix) keepIdx.push(...ids);
        else for (const w of V) { keepRaw.pos.push(w[0], w[1], w[2]); keepRaw.nor.push(w[3], w[4], w[5]); keepRaw.uv.push(w[6], w[7]); }
        continue;
      }
      tocado = true; quitados++;
      let polys = [V];
      for (const r of rg) {
        const sig = [];
        for (const q of polys) {
          const qx0 = Math.min(...q.map((a) => a[0])), qx1 = Math.max(...q.map((a) => a[0]));
          const qz0 = Math.min(...q.map((a) => a[2])), qz1 = Math.max(...q.map((a) => a[2]));
          if (qx1 > r.xa && qx0 < r.xb && qz1 > r.za && qz0 < r.zb) sig.push(...fueraRect(q, r));
          else sig.push(q);
        }
        polys = sig;
      }
      for (const q of polys) for (let k = 1; k < q.length - 1; k++) for (const w of [q[0], q[k], q[k + 1]]) {
        out.pos.push(w[0], w[1], w[2]); out.nor.push(w[3], w[4], w[5]); out.uv.push(w[6], w[7]); nuevos++;
      }
    }
    if (!tocado) continue;
    if (ix) {
      g.setIndex(new THREE.BufferAttribute(new ix.constructor(keepIdx), 1));
    } else {
      const invW = new THREE.Matrix4().copy(m.matrixWorld).invert();
      const invN = new THREE.Matrix3().getNormalMatrix(invW);
      const localPos = [], localNor = [];
      for (let i = 0; i < keepRaw.pos.length; i += 3) {
        P.set(keepRaw.pos[i], keepRaw.pos[i + 1], keepRaw.pos[i + 2]).applyMatrix4(invW);
        N.set(keepRaw.nor[i], keepRaw.nor[i + 1], keepRaw.nor[i + 2]).applyMatrix3(invN).normalize();
        localPos.push(P.x, P.y, P.z); localNor.push(N.x, N.y, N.z);
      }
      g.setAttribute('position', new THREE.Float32BufferAttribute(localPos, 3));
      g.setAttribute('normal', new THREE.Float32BufferAttribute(localNor, 3));
      g.setAttribute('uv', new THREE.Float32BufferAttribute(keepRaw.uv, 2));
    }
    g.computeBoundingSphere();
    if (out.pos.length) {
      const ng = new THREE.BufferGeometry();
      ng.setAttribute('position', new THREE.Float32BufferAttribute(out.pos, 3));
      ng.setAttribute('normal', new THREE.Float32BufferAttribute(out.nor, 3));
      ng.setAttribute('uv', new THREE.Float32BufferAttribute(out.uv, 2));
      const nm = new THREE.Mesh(ng, m.material);
      nm.receiveShadow = true; nm.castShadow = m.castShadow;
      salida.add(nm);
    }
  }
  return { quitados, nuevos: Math.round(nuevos / 3) };
}

// ---------------------------------------------------------------------------------------------------------------------
// Texturas procedurales (metal desplegado, cemento antideslizante ranurado para rampas, césped P1)
// ---------------------------------------------------------------------------------------------------------------------
function texMetalDesplegado() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  g.clearRect(0, 0, 128, 128);
  g.strokeStyle = '#6d757d'; g.lineWidth = 5;
  const stepX = 32, stepY = 16;
  for (let y = -stepY; y <= 128 + stepY; y += stepY) {
    for (let x = -stepX; x <= 128 + stepX; x += stepX) {
      const ox = (Math.round(y / stepY) % 2) * (stepX / 2);
      g.beginPath();
      g.moveTo(x + ox, y);
      g.lineTo(x + ox + stepX / 2, y + stepY / 2);
      g.lineTo(x + ox, y + stepY);
      g.lineTo(x + ox - stepX / 2, y + stepY / 2);
      g.closePath();
      g.stroke();
    }
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  t.repeat.set(9, 3);
  return t;
}

function texCementoRampa() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#9a968e'; g.fillRect(0, 0, 256, 256);
  let s = 15101;
  const rnd = () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296);
  for (let i = 0; i < 2400; i++) {
    const v = 132 + Math.floor(rnd() * 34);
    g.fillStyle = `rgba(${v},${v - 2},${v - 6},0.35)`;
    g.fillRect(rnd() * 256, rnd() * 256, 2, 2);
  }
  // Ranurado antideslizante transversal de rampa vehicular
  for (let x = 0; x < 256; x += 16) {
    g.fillStyle = 'rgba(55,53,50,0.34)'; g.fillRect(x, 0, 2, 256);
    g.fillStyle = 'rgba(220,216,208,0.18)'; g.fillRect(x + 2, 0, 1.5, 256);
  }
  // Juntas de dilatación longitudinales
  g.fillStyle = 'rgba(42,40,38,0.45)'; g.fillRect(0, 126, 256, 3);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function texCespedP1() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#3f6b2f'; g.fillRect(0, 0, 256, 256);
  let s = 15105;
  const rnd = () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296);
  for (let i = 0; i < 4800; i++) {
    const v = 72 + Math.floor(rnd() * 58);
    g.fillStyle = `rgb(${Math.floor(v * 0.52)},${v},${Math.floor(v * 0.36)})`;
    g.fillRect(rnd() * 256, rnd() * 256, 2, 4);
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** Construye una losa/rampa inclinada sólida de 4 esquinas canon (x0,x1,y0,y1) con alturas zX0 (en x0) y zX1 (en x1), espesor thick. */
function losaRampa(x0, x1, y0, y1, zX0_y0, zX0_y1, zX1_y0, zX1_y1, thick, mat, name) {
  const p = [
    c2g(x0, y0, zX0_y0), c2g(x1, y0, zX1_y0), c2g(x1, y1, zX1_y1), c2g(x0, y1, zX0_y1),
    c2g(x0, y0, zX0_y0 - thick), c2g(x1, y0, zX1_y0 - thick), c2g(x1, y1, zX1_y1 - thick), c2g(x0, y1, zX0_y1 - thick),
  ];
  const pos = [], uv = [];
  const pushQ = (a, b, c, d, top = false) => {
    const add = (v) => {
      pos.push(v.x, v.y, v.z);
      uv.push(top ? v.x * 0.55 : (v.x - v.z) * 0.5, top ? -v.z * 0.55 : v.y * 0.5);
    };
    add(a); add(b); add(c); add(a); add(c); add(d);
  };
  // Top face (+Y normal in glTF: counter-clockwise viewed from above -> 0,1,2,3 has z0=-y0 > z3=-y1 so 0->1->2->3 is CCW!)
  pushQ(p[0], p[1], p[2], p[3], true);
  // Bottom
  pushQ(p[7], p[6], p[5], p[4], false);
  // Sides
  pushQ(p[0], p[4], p[5], p[1], false);
  pushQ(p[1], p[5], p[6], p[2], false);
  pushQ(p[2], p[6], p[7], p[3], false);
  pushQ(p[3], p[7], p[4], p[0], false);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat);
  m.name = name;
  m.receiveShadow = true;
  m.castShadow = true;
  return m;
}

export function aplicarV151Torre({ scene, torre, entorno, v146, datos, mats = {}, parches }) {
  const G = new THREE.Group();
  G.name = 'Torre_V151';
  const bloqueos = [];
  const puertasExtra = [];
  const informe = {};

  // Materiales canónicos reutilizados (Candado #2: aluminio anodizado natural #C3C7CA)
  const matAlu = mats.M_AluarA40Black || new THREE.MeshStandardMaterial({ color: 0xc3c7ca, metalness: 0.62, roughness: 0.32 });
  const matVidrio = mats.M_WindowGlass || new THREE.MeshStandardMaterial({ color: 0xcbe0ec, roughness: 0.08, metalness: 0.1, transparent: true, opacity: 0.36 });
  const matYeso = mats.M_IvoryPlaster || new THREE.MeshStandardMaterial({ color: 0xe9dfcd, roughness: 0.85 });
  const matAcero = mats.M_SteelAppliance || new THREE.MeshStandardMaterial({ color: 0x9aa2aa, metalness: 0.78, roughness: 0.32 });
  const matMetalDesp = new THREE.MeshStandardMaterial({
    map: texMetalDesplegado(),
    color: 0xc5ccd2,
    metalness: 0.72,
    roughness: 0.42,
    alphaTest: 0.18,
    side: THREE.DoubleSide,
  });
  matMetalDesp.name = 'M_BalconTecnicoDesplegado';
  const matMarcoTec = new THREE.MeshStandardMaterial({ color: 0x5f6770, metalness: 0.65, roughness: 0.42 });
  matMarcoTec.name = 'M_PerfilBalconTecnico';

  const matCementoRampa = new THREE.MeshStandardMaterial({ map: texCementoRampa(), color: 0xffffff, roughness: 0.88, metalness: 0.04 });
  matCementoRampa.name = 'M_RampaCementoV151';

  const N = datos.niveles;
  const reglasTorre = [];
  const RT = (tag, mat, caja, pred) => reglasTorre.push({ tag, mat, caja, pred });

  // ===================================================================================================================
  // PIN #1 & PIN #2: Puertas-ventanas de acceso al balcón técnico + Balcones técnicos de metal desplegado (P1..P13)
  // ===================================================================================================================
  for (let i = 1; i <= 13; i++) {
    const z0 = N['P' + i];
    // Retirar antepecho de mampostería bajo ventana (X=13.30..14.50, Y=4.12..4.32, Z=z0..z0+1.16) y vieja ventana
    RT(`pv_tec_sill_P${i}`, 'M_IvoryPlaster', [13.26, 14.54, 4.08, 4.36, z0 - 0.02, z0 + 1.18]);
    RT(`pv_tec_alu_P${i}`, 'M_AluarA40Black', [13.26, 14.54, 4.10, 4.34, z0 + 0.00, z0 + 2.26]);
    RT(`pv_tec_vid_P${i}`, 'M_WindowGlass', [13.26, 14.54, 4.10, 4.34, z0 + 0.00, z0 + 2.26]);
  }

  // ===================================================================================================================
  // PIN #13: Terraza P14 — Gran abertura vidriada en la mitad frontal del salón/quincho Oeste (X=1.61..1.81, Y=0.46..6.87)
  // ===================================================================================================================
  RT('p14_muro_oeste_quincho', 'M_IvoryPlaster', [1.56, 1.86, 0.42, 6.91, 46.98, 49.89]);

  // ===================================================================================================================
  // PIN #15 & PIN #16: Terraza P14 — Eliminar aberturas en salas ciegas de ascensores A (X~20) y B (X~8.7) en Y~10.12
  // ===================================================================================================================
  RT('p14_elim_A_alu', 'M_AluarA40Black', [19.50, 20.64, 10.00, 10.22, 46.98, 49.20]);
  RT('p14_elim_A_hoja', 'M_SteelAppliance', [19.50, 20.64, 10.00, 10.22, 46.98, 49.20]);
  RT('p14_elim_B_alu', 'M_AluarA40Black', [8.26, 9.42, 10.00, 10.22, 46.98, 49.20]);
  RT('p14_elim_B_hoja', 'M_SteelAppliance', [8.26, 9.42, 10.00, 10.22, 46.98, 49.20]);

  // ===================================================================================================================
  // PIN #3 & PIN #4 (TORRE): Retirar descanso suelto de M_PromenadeStone (X=36..38.5) y viejas losas de rampa para rehacer continuo
  // ===================================================================================================================
  RT('rampa_descanso_piedra', 'M_PromenadeStone', [35.95, 38.55, 14.78, 20.66, -1.78, -1.32]);
  RT('rampa_pb_vieja', 'M_ConcreteHA', [25.40, 36.05, 14.78, 17.72, -1.68, 0.05]);
  RT('rampa_ss_vieja', 'M_ConcreteHA', [28.30, 36.05, 17.80, 20.66, -3.08, -1.35]);

  const rr = retirarTriangulos(torre, reglasTorre);
  informe.retiradosTorre = Object.fromEntries(Object.entries(rr).filter(([, v]) => v.n).map(([k, v]) => [k, v.n]));

  // Recortar césped invasor (M_BarrancaGrass — incluye fragmentos movidos a v146.grupo) y vereda vieja en el corredor de ambas rampas
  informe.recorteCespedRampas = recortarPorRects([entorno, torre, v146 && v146.grupo], ['M_BarrancaGrass'], [[25.0, 41.8, 14.55, 21.30]], -3.5, 0.3, G);
  informe.recorteVeredaRampas = recortarPorRects([entorno], ['M_PromenadeStone'], [[38.45, 41.52, 14.78, 20.68]], -2.2, -0.8, G);

  // ===================================================================================================================
  // CONSTRUCCIÓN PIN #1 (Puertas-ventanas P1..P13) & PIN #2 (Balcones técnicos de metal desplegado P1..P13)
  // ===================================================================================================================
  const addBox = (x0, x1, y0, y1, z0, z1, mat, col = false, name = '') => {
    const m = cajaCanon(x0, x1, y0, y1, z0, z1, mat);
    if (name) m.name = name;
    m.castShadow = true; m.receiveShadow = true;
    if (!col) m.userData.sinColision = true;
    G.add(m);
    return m;
  };

  for (let i = 1; i <= 13; i++) {
    const z0 = N['P' + i];
    const zTop = z0 + 2.22;
    // Marco fijo perimetral de puerta-ventana (X=13.30..14.50, Y=4.16..4.28)
    addBox(13.30, 13.355, 4.16, 4.28, z0 + 0.02, zTop, matAlu, false);
    addBox(14.445, 14.50, 4.16, 4.28, z0 + 0.02, zTop, matAlu, false);
    addBox(13.30, 14.50, 4.16, 4.28, zTop - 0.05, zTop, matAlu, false);
    addBox(13.30, 14.50, 4.16, 4.28, z0 + 0.01, z0 + 0.045, matAlu, false);
    // Paño fijo Este (X=13.90..14.45)
    addBox(13.90, 14.445, 4.20, 4.24, z0 + 0.05, zTop - 0.05, matVidrio, false);
    addBox(13.90, 13.94, 4.18, 4.26, z0 + 0.04, zTop - 0.04, matAlu, false);
    // Hoja móvil corrediza Oeste (X=13.35..13.92) -> desliza +0.52 m hacia Este al acercarse
    const piv = new THREE.Group();
    piv.position.copy(c2g(13.635, 4.21, (z0 + 0.04 + zTop - 0.04) / 2));
    const loc = (xa, xb, ya, yb, za, zb, mt) => {
      const mm = cajaCanon(xa, xb, ya, yb, za, zb, mt);
      mm.position.sub(piv.position); mm.userData.sinColision = true; piv.add(mm);
    };
    loc(13.355, 13.92, 4.19, 4.23, z0 + 0.08, zTop - 0.08, matVidrio);
    loc(13.355, 13.395, 4.17, 4.25, z0 + 0.045, zTop - 0.045, matAlu);
    loc(13.88, 13.92, 4.17, 4.25, z0 + 0.045, zTop - 0.045, matAlu);
    loc(13.355, 13.92, 4.17, 4.25, z0 + 0.045, z0 + 0.09, matAlu);
    loc(13.355, 13.92, 4.17, 4.25, zTop - 0.09, zTop - 0.045, matAlu);
    // Manija vertical solidaria a la hoja
    loc(13.41, 13.44, 4.14, 4.28, z0 + 0.92, z0 + 1.18, matAcero);
    G.add(piv);

    const doorCtrl = {
      obj: piv,
      base: piv.position.clone(),
      cx: 13.64, cy: 4.21, z0, amt: 0,
      tick(dt, W) {
        const d = W.activo && Math.abs(W.feet - z0) < 0.9 ? Math.hypot(W.X - 13.64, W.Y - 4.21) : 99;
        const tgt = d < 2.2 ? 1 : 0;
        const next = Math.max(0, Math.min(1, this.amt + Math.sign(tgt - this.amt) * Math.min(Math.abs(tgt - this.amt), dt * 1.8)));
        if (next === this.amt) return false;
        this.amt = next;
        this.obj.position.set(this.base.x + 0.50 * next, this.base.y, this.base.z + 0.04 * (next > 0.02 ? 1 : 0));
        return true;
      },
    };
    puertasExtra.push(doorCtrl);
    bloqueos.push({ x0: 13.30, x1: 13.95, z0: -4.30, z1: -4.12, yMin: z0 - 0.5, yMax: z0 + 2.2, activo: () => doorCtrl.amt < 0.35 });

    // ---- PIN #2: Balcón técnico de metal desplegado en el piso z0 (X=11.42..17.46, Y=2.34..4.16) ----
    // Losa transitable en rejilla de metal desplegado (sinColision = false para poder caminar sobre ella!)
    const deck = cajaCanon(11.42, 17.46, 2.34, 4.16, z0 - 0.04, z0 + 0.025, matMetalDesp);
    deck.name = `BalconTecnico_P${i}`;
    deck.receiveShadow = true; deck.castShadow = false;
    G.add(deck);
    // Bastidor perimetral y viguetas transversales metálicas (visual)
    addBox(11.42, 17.46, 2.32, 2.40, z0 - 0.08, z0 + 0.03, matMarcoTec, false);
    addBox(11.42, 17.46, 4.10, 4.18, z0 - 0.08, z0 + 0.03, matMarcoTec, false);
    for (const vx of [11.44, 12.92, 14.44, 15.96, 17.44]) {
      addBox(vx - 0.03, vx + 0.03, 2.34, 4.16, z0 - 0.07, z0 + 0.01, matMarcoTec, false);
    }
    // Baranda técnica metálica de protección en el borde Sur del balcón (Y=2.35, h=1.05 m) para seguridad al caminar
    const zRail = z0 + 1.05;
    addBox(11.42, 17.46, 2.33, 2.38, zRail - 0.04, zRail, matMarcoTec, false);
    addBox(11.42, 17.46, 2.33, 2.37, z0 + 0.54, z0 + 0.57, matMarcoTec, false);
    addBox(11.42, 17.46, 2.33, 2.37, z0 + 0.04, z0 + 0.14, matMarcoTec, false); // zócalo guardapié
    for (const px of [11.46, 12.66, 13.86, 15.06, 16.26, 17.42]) {
      addBox(px - 0.025, px + 0.025, 2.33, 2.38, z0 + 0.02, zRail, matMarcoTec, false);
    }
    // Colisionador de seguridad para no caer al vacío Sur
    bloqueos.push({ x0: 11.35, x1: 17.52, z0: -2.42, z1: -2.22, yMin: z0 - 0.5, yMax: z0 + 1.8, activo: () => true });
  }
  informe.balconesTecnicos = 13;

  // ===================================================================================================================
  // CONSTRUCCIÓN PIN #3 & PIN #4: Rampas continuas de cemento empalmadas a la vereda (100% transitables con colisión)
  // ===================================================================================================================
  // Pendiente real de la vereda en X=41.45: en Y=14.82 -> Z=-1.10; en Y=16.50 -> Z=-1.24; en Y=19.50 -> Z=-1.40; en Y=20.61 -> Z=-1.46
  const zVereda = (y) => (y <= 16.5 ? -1.02 - 0.22 * ((y - 13.78) / 2.72) : y <= 19.5 ? -1.24 - 0.16 * ((y - 16.5) / 3.0) : -1.40 - 0.17 * ((y - 19.5) / 3.26));

  // ---- RAMPA PB (PIN #3, Y=14.82..17.68): acceso continuo cemento desde vereda (X=41.45) -> portón (38.50) -> descanso (36.00) -> PB (25.43, Z=0.00)
  G.add(losaRampa(38.50, 41.48, 14.82, 17.68, -1.40, -1.40, zVereda(14.82), zVereda(17.68), 0.28, matCementoRampa, 'Rampa_PB_EmpalmeVereda'));
  G.add(losaRampa(35.98, 38.52, 14.82, 17.68, -1.40, -1.40, -1.40, -1.40, 0.28, matCementoRampa, 'Rampa_PB_DescansoPorton'));
  G.add(losaRampa(25.43, 36.02, 14.82, 17.68, 0.00, 0.00, -1.40, -1.40, 0.24, matCementoRampa, 'Rampa_PB_Subida'));

  // ---- RAMPA SS (PIN #4, Y=17.85..20.61): rampa continua cemento desde vereda (X=41.45) -> portón (38.50) -> descanso (36.00) -> SS (28.15, Z=-2.80)
  G.add(losaRampa(38.50, 41.48, 17.85, 20.61, -1.40, -1.40, zVereda(17.85), zVereda(20.61), 0.28, matCementoRampa, 'Rampa_SS_EmpalmeVereda'));
  G.add(losaRampa(35.98, 38.52, 17.85, 20.61, -1.40, -1.40, -1.40, -1.40, 0.28, matCementoRampa, 'Rampa_SS_DescansoPorton'));
  G.add(losaRampa(28.15, 36.02, 17.85, 20.61, -2.80, -2.80, -1.40, -1.40, 0.24, matCementoRampa, 'Rampa_SS_Bajada'));

  // Murete divisor central entre ambas rampas (Y=17.68..17.85) y borde Norte (Y=20.61..20.82) en hormigón/cemento
  const matMurete = mats.M_ConcreteHA || matCementoRampa;
  addBox(36.00, 41.45, 17.68, 17.85, -1.68, -1.12, matMurete, true, 'Murete_Divisor_Rampas_Ext');
  addBox(28.35, 36.00, 17.68, 17.85, -2.85, -0.35, matMurete, true, 'Murete_Divisor_Rampas_Int');
  addBox(28.35, 41.45, 20.61, 20.84, -3.00, -1.10, matMurete, true, 'Murete_Norte_Rampa_SS');
  informe.rampasContinuas = ['Rampa_PB (X=41.48..25.43, Z=-1.24..0.00)', 'Rampa_SS (X=41.48..28.30, Z=-1.38..-2.80)'];

  // ===================================================================================================================
  // CONSTRUCCIÓN PIN #5: Césped completo sobre toda la superficie de terraza P1 (sin solapar con pines_v139 X=10..16.8)
  // ===================================================================================================================
  const texGrass = texCespedP1();
  const addCesped = (x0, x1, y0, y1, name) => {
    const w = x1 - x0, d = y1 - y0;
    const t = texGrass.clone(); t.needsUpdate = true; t.repeat.set(Math.max(1, w / 2.6), Math.max(1, d / 2.6));
    const mt = new THREE.MeshStandardMaterial({ map: t, roughness: 0.92, metalness: 0.0, polygonOffset: true, polygonOffsetFactor: -1 });
    mt.name = 'M_CespedP1_V151';
    const m = cajaCanon(x0, x1, y0, y1, 5.71, 5.765, mt);
    m.name = name; m.receiveShadow = true; m.castShadow = false; m.userData.sinColision = true;
    G.add(m);
  };
  // Paño Oeste-Norte (cubre PIN #5 X=5.627, Y=18.695, Z=5.72 y conecta exacto con el borde Oeste X=-4.2 y centro X=10.0)
  addCesped(0.22, 10.02, 17.28, 20.62, 'Cesped_P1_NorteOeste');
  // Paño Este-Norte (desde X=16.78 hasta X=28.18, Y=17.28..20.62)
  addCesped(16.78, 28.18, 17.28, 20.62, 'Cesped_P1_NorteEste');
  // Paño lateral Oeste del basamento (X=-4.25..0.24, Y=14.35..20.62)
  addCesped(-4.25, 0.24, 14.35, 20.62, 'Cesped_P1_EsquinaOeste');
  informe.cespedP1 = 3;

  // ===================================================================================================================
  // CONSTRUCCIÓN PIN #13: Terraza P14 — Muro Oeste del salón/quincho con GRAN ABERTURA VIDRIADA en su mitad frontal
  // ===================================================================================================================
  // Muro ciego mitad Sur (Y=0.46..3.52), dintel superior (Z=49.62..49.85) y pilastra esquina Norte (Y=6.72..6.87)
  addBox(1.61, 1.81, 0.46, 3.52, 47.01, 49.85, matYeso, true, 'P14_Quincho_MuroSur');
  addBox(1.61, 1.81, 3.52, 6.87, 49.60, 49.85, matYeso, true, 'P14_Quincho_DintelOeste');
  addBox(1.61, 1.81, 6.72, 6.87, 47.01, 49.60, matYeso, true, 'P14_Quincho_JambaNorte');
  // Gran ventanal panorámico vidriado en Y=3.52..6.72 (3,20 m x 2,59 m = mitad frontal completa del salón!)
  addBox(1.64, 1.78, 3.52, 6.72, 47.01, 47.07, matAlu, false, 'P14_VentanalOeste_GuiaInf');
  addBox(1.64, 1.78, 3.52, 6.72, 49.54, 49.60, matAlu, false, 'P14_VentanalOeste_GuiaSup');
  for (const py of [3.54, 4.60, 5.66, 6.70]) {
    addBox(1.65, 1.77, py - 0.03, py + 0.03, 47.07, 49.54, matAlu, false);
  }
  addBox(1.69, 1.73, 3.56, 6.68, 47.07, 49.54, matVidrio, false, 'P14_VentanalOeste_Vidrio');
  // Manija vertical en hoja central
  addBox(1.61, 1.81, 4.66, 4.70, 47.95, 48.45, matAcero, false);
  // Colisionador transparente del ventanal (mantiene el cerramiento físico)
  bloqueos.push({ x0: 1.60, x1: 1.82, z0: -6.72, z1: -3.52, yMin: 46.8, yMax: 49.8, activo: () => true });

  // ===================================================================================================================
  // CONSTRUCCIÓN PIN #14: Remate / Tanque (Y=6.85) — Marco arquitectónico en relieve centrado en la fachada Norte
  // ===================================================================================================================
  // Bloque tanque: X=10.66..19.83, Z=50.13..55.67, cara Norte Y=6.85 -> marco en relieve centrado X=11.35..19.15, Z=51.00..54.80
  const yF0 = 6.84, yF1 = 7.14, esp = 0.28;
  addBox(11.35, 19.15, yF0, yF1, 54.80 - esp, 54.80, matYeso, false, 'Remate_MarcoRelieve_Sup');
  addBox(11.35, 19.15, yF0, yF1, 51.00, 51.00 + esp, matYeso, false, 'Remate_MarcoRelieve_Inf');
  addBox(11.35, 11.35 + esp, yF0, yF1, 51.00 + esp, 54.80 - esp, matYeso, false, 'Remate_MarcoRelieve_Oeste');
  addBox(19.15 - esp, 19.15, yF0, yF1, 51.00 + esp, 54.80 - esp, matYeso, false, 'Remate_MarcoRelieve_Este');
  // Contramarco interior biselado (sombra arquitectónica)
  addBox(11.63, 18.87, yF0, yF0 + 0.12, 54.44, 54.52, matAlu, false);
  addBox(11.63, 18.87, yF0, yF0 + 0.12, 51.28, 51.36, matAlu, false);
  addBox(11.63, 11.71, yF0, yF0 + 0.12, 51.36, 54.44, matAlu, false);
  addBox(18.79, 18.87, yF0, yF0 + 0.12, 51.36, 54.44, matAlu, false);

  // ===================================================================================================================
  // V154 PIN #1: Letras metálicas en relieve 3D (dos líneas centradas dentro del marco: "TORRE" / "EDMON")
  // ===================================================================================================================
  const crearCartelTorreEdmon = () => {
    const grp = new THREE.Group();
    grp.name = 'Cartel_Relieve_TORRE_EDMON';
    // Ubicado en la cara Norte (Y=6.85 -> z=-6.85) y rotado Math.PI para mirar al Norte (+Y canon) leyendo izq->der sin espejo
    grp.position.copy(c2g(15.25, 6.85, 52.90));
    grp.rotation.y = Math.PI;

    const matMetal = new THREE.MeshStandardMaterial({
      color: 0x352c25,
      metalness: 0.84,
      roughness: 0.28,
      envMapIntensity: 1.45,
    });
    matMetal.name = 'M_LetrasRelieveBronce';

    const extOpts = { depth: 0.14, bevelEnabled: true, bevelThickness: 0.024, bevelSize: 0.018, bevelSegments: 2, curveSegments: 10 };
    const mkRect = (s, x, y, w, h) => {
      const r = new THREE.Shape();
      r.moveTo(x, y); r.lineTo(x + w, y); r.lineTo(x + w, y + h); r.lineTo(x, y + h); r.closePath();
      return r;
    };
    const mkBoxGeo = (x, y, w, h) => {
      const g = new THREE.ExtrudeGeometry(mkRect(null, x, y, w, h), extOpts);
      const m = new THREE.Mesh(g, matMetal);
      m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
      return m;
    };

    // Glifos arquitectónicos geométricos en caja normalizada (ancho w, alto H=1.0, trazo t=0.19)
    const H = 1.0, t = 0.195;
    const construirLetra = (ch) => {
      const lg = new THREE.Group();
      let w = 0.72;
      if (ch === 'T') {
        w = 0.78;
        lg.add(mkBoxGeo(0, H - t, w, t));
        lg.add(mkBoxGeo((w - t) / 2, 0, t, H));
      } else if (ch === 'E') {
        w = 0.68;
        lg.add(mkBoxGeo(0, 0, t, H));
        lg.add(mkBoxGeo(0, H - t, w, t));
        lg.add(mkBoxGeo(0, (H - t) / 2, w * 0.84, t * 0.92));
        lg.add(mkBoxGeo(0, 0, w, t));
      } else if (ch === 'O') {
        w = 0.84;
        const sh = new THREE.Shape();
        sh.absellipse(w / 2, H / 2, w / 2, H / 2, 0, Math.PI * 2, false, 0);
        const hole = new THREE.Path();
        hole.absellipse(w / 2, H / 2, w / 2 - t, H / 2 - t, 0, Math.PI * 2, true, 0);
        sh.holes.push(hole);
        const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, extOpts), matMetal);
        m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
        lg.add(m);
      } else if (ch === 'D') {
        w = 0.80;
        const sh = new THREE.Shape();
        sh.moveTo(0, 0); sh.lineTo(w * 0.44, 0);
        sh.absarc(w * 0.44, H / 2, H / 2, -Math.PI / 2, Math.PI / 2, false);
        sh.lineTo(0, H); sh.closePath();
        const hole = new THREE.Path();
        hole.moveTo(t, t); hole.lineTo(w * 0.44, t);
        hole.absarc(w * 0.44, H / 2, H / 2 - t, -Math.PI / 2, Math.PI / 2, false);
        hole.lineTo(t, H - t); hole.closePath();
        sh.holes.push(hole);
        const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, extOpts), matMetal);
        m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
        lg.add(m);
      } else if (ch === 'R') {
        w = 0.78;
        const sh = new THREE.Shape();
        sh.moveTo(0, 0); sh.lineTo(t, 0); sh.lineTo(t, H * 0.42); sh.lineTo(w * 0.36, H * 0.42);
        sh.lineTo(w - t * 1.15, 0); sh.lineTo(w, 0); sh.lineTo(w * 0.58, H * 0.45);
        sh.absarc(w * 0.46, H * 0.71, H * 0.29, -Math.PI * 0.35, Math.PI / 2, false);
        sh.lineTo(0, H); sh.closePath();
        const hole = new THREE.Path();
        hole.moveTo(t, H * 0.56); hole.lineTo(w * 0.46, H * 0.56);
        hole.absarc(w * 0.46, H * 0.71, H * 0.145, -Math.PI * 0.35, Math.PI / 2, false);
        hole.lineTo(t, H - t * 0.85); hole.closePath();
        sh.holes.push(hole);
        const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, extOpts), matMetal);
        m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
        lg.add(m);
      } else if (ch === 'M') {
        w = 0.96;
        const sh = new THREE.Shape();
        sh.moveTo(0, 0); sh.lineTo(t, 0); sh.lineTo(t, H * 0.66);
        sh.lineTo(w / 2 - t * 0.36, 0.16); sh.lineTo(w / 2 + t * 0.36, 0.16);
        sh.lineTo(w - t, H * 0.66); sh.lineTo(w - t, 0); sh.lineTo(w, 0);
        sh.lineTo(w, H); sh.lineTo(w - t * 1.1, H);
        sh.lineTo(w / 2, 0.40); sh.lineTo(t * 1.1, H); sh.lineTo(0, H); sh.closePath();
        const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, extOpts), matMetal);
        m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
        lg.add(m);
      } else if (ch === 'N') {
        w = 0.80;
        const sh = new THREE.Shape();
        sh.moveTo(0, 0); sh.lineTo(t, 0); sh.lineTo(t, H * 0.66);
        sh.lineTo(w - t, 0); sh.lineTo(w, 0); sh.lineTo(w, H);
        sh.lineTo(w - t, H); sh.lineTo(w - t, H * 0.34);
        sh.lineTo(t, H); sh.lineTo(0, H); sh.closePath();
        const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, extOpts), matMetal);
        m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
        lg.add(m);
      }
      return { grp: lg, w };
    };

    const crearLinea = (texto, yBase, scale, tracking) => {
      const row = new THREE.Group();
      let x = 0;
      const items = [];
      for (let i = 0; i < texto.length; i++) {
        const it = construirLetra(texto[i]);
        items.push({ ...it, x });
        x += it.w + (i < texto.length - 1 ? tracking : 0);
      }
      const totalW = x;
      for (const it of items) {
        it.grp.position.set(it.x - totalW / 2, 0, 0);
        row.add(it.grp);
      }
      row.scale.setScalar(scale);
      row.position.set(0, yBase, 0.01);
      return row;
    };

    // Dentro del contramarco interior (7.08 m ancho x 3.08 m alto -> 2 líneas holgadas y centradas!)
    grp.add(crearLinea('TORRE', 0.16, 1.00, 0.18));
    grp.add(crearLinea('EDMON', -1.14, 1.00, 0.18));
    return grp;
  };
  G.add(crearCartelTorreEdmon());
  informe.cartelRelieve = 'TORRE / EDMON (2 lineas centradas metalicas en relieve)';

  // ===================================================================================================================
  // V154 PIN #2: Convoy de barcazas surcando el río Paraná (X=461.257, Y=322.178, Z=-17.7)
  // ===================================================================================================================
  const crearConvoyBarcazas = () => {
    const cv = new THREE.Group();
    cv.name = 'Convoy_Barcazas_Parana';
    const basePos = c2g(461.257, 322.178, -17.65);
    cv.position.copy(basePos);
    // Rumbo aguas abajo alineado suavemente con el canal del río Paraná (~SO -> NE)
    const rumbo = -0.34;
    cv.rotation.y = rumbo;

    const matCasco = new THREE.MeshStandardMaterial({ color: 0x3b2620, roughness: 0.72, metalness: 0.35 });
    const matBorda = new THREE.MeshStandardMaterial({ color: 0x8a2f22, roughness: 0.62, metalness: 0.25 });
    const matTapa = new THREE.MeshStandardMaterial({ color: 0x8e959c, roughness: 0.56, metalness: 0.42 });
    const matCabina = new THREE.MeshStandardMaterial({ color: 0xf1eee8, roughness: 0.50, metalness: 0.10 });
    const matVidCab = new THREE.MeshStandardMaterial({ color: 0x162b3a, roughness: 0.14, metalness: 0.55 });
    const matOsc = new THREE.MeshStandardMaterial({ color: 0x202428, roughness: 0.65, metalness: 0.45 });
    const matEstela = new THREE.MeshStandardMaterial({ color: 0xe6f0f4, transparent: true, opacity: 0.45, roughness: 0.4 });

    const addPart = (parent, w, h, d, x, y, z, mat) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
      m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
      parent.add(m); return m;
    };

    // 12 barcazas granelera en formación clásica Hidrovía Paraná (3 de manga x 4 de eslora)
    const bW = 10.6, bL = 34.0, gapX = 0.7, gapZ = 1.0;
    for (let row = 0; row < 4; row++) {
      for (let col = -1; col <= 1; col++) {
        const bx = col * (bW + gapX);
        const bz = -row * (bL + gapZ) + 52;
        addPart(cv, bW, 2.5, bL, bx, 1.0, bz, matCasco);
        addPart(cv, bW + 0.16, 0.55, bL + 0.16, bx, 2.25, bz, matBorda);
        // Tapas corredizas de bodega cerealera
        addPart(cv, bW - 1.3, 1.35, bL - 3.6, bx, 2.95, bz, matTapa);
        for (let k = -1; k <= 1; k++) {
          addPart(cv, bW - 1.15, 0.16, 0.45, bx, 3.66, bz + k * 9.5, matOsc);
        }
      }
    }

    // Remolcador de empuje en popa (roja/blanca con timonera elevada, chimeneas y mástil radar)
    const tZ = -3 * (bL + gapZ) + 52 - 30.0;
    addPart(cv, 15.6, 3.4, 24.0, 0, 1.4, tZ, matBorda);
    addPart(cv, 15.9, 0.65, 24.3, 0, 3.2, tZ, matOsc);
    // Rodillas de empuje contra la fila trasera de barcazas
    for (const kx of [-4.8, 4.8]) addPart(cv, 1.3, 4.8, 2.6, kx, 2.6, tZ + 12.6, matOsc);
    // Superestructura de 3 niveles + puente de mando acristalado
    addPart(cv, 12.4, 3.2, 16.5, 0, 4.8, tZ - 1.5, matCabina);
    addPart(cv, 10.6, 2.8, 12.2, 0, 7.8, tZ - 1.0, matCabina);
    addPart(cv, 9.2, 2.6, 7.8, 0, 10.5, tZ + 0.6, matCabina);
    addPart(cv, 9.45, 1.0, 7.2, 0, 10.8, tZ + 0.75, matVidCab);
    addPart(cv, 9.8, 0.35, 8.6, 0, 11.95, tZ + 0.6, matCabina);
    // Chimeneas gemelas y mástil
    for (const sx of [-3.4, 3.4]) {
      addPart(cv, 1.6, 4.2, 2.6, sx, 10.6, tZ - 6.2, matBorda);
      addPart(cv, 1.68, 0.9, 2.68, sx, 12.9, tZ - 6.2, matOsc);
    }
    const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.28, 6.2, 8), matCabina);
    mast.position.set(0, 15.0, tZ + 0.8); mast.userData.sinColision = true; cv.add(mast);

    // Estela de espuma blanca en V detrás del remolcador y en la proa
    for (const sx of [-1, 1]) {
      const wake = new THREE.Mesh(new THREE.PlaneGeometry(5.5, 78), matEstela);
      wake.rotation.x = -Math.PI / 2;
      wake.rotation.z = sx * 0.20;
      wake.position.set(sx * 14.5, 0.14, tZ - 42);
      wake.userData.sinColision = true;
      cv.add(wake);
    }
    const bowFoam = new THREE.Mesh(new THREE.PlaneGeometry(36, 5.2), matEstela);
    bowFoam.rotation.x = -Math.PI / 2;
    bowFoam.position.set(0, 0.16, 70.5);
    bowFoam.userData.sinColision = true;
    cv.add(bowFoam);

    G.add(cv);
    const dirVec = new THREE.Vector3(Math.sin(rumbo), 0, Math.cos(rumbo));
    let phase = 0;
    return (dt) => {
      phase += dt;
      const offset = ((phase * 2.1) % 260) - 90; // avanza suavemente 2.1 m/s aguas arriba/abajo
      cv.position.copy(basePos).addScaledVector(dirVec, offset);
      cv.position.y = basePos.y + Math.sin(phase * 0.9) * 0.08;
      return false; // no fuerza re-hornear shadow map global en cada frame
    };
  };
  const tickConvoy = crearConvoyBarcazas();
  informe.convoyBarcazas = '12 barcazas + remolcador animado en X=461.26, Y=322.18';

  // PIN #15 & PIN #16: Las salas ciegas A y B ya tienen muro continuo sólido M_ConcreteHA en Y=10.065 tras retirar las aberturas (cero parches superpuestos).

  scene.add(G);
  return {
    grupo: G,
    bloqueos,
    tick(dt, W) {
      let mov = false;
      for (const p of puertasExtra) mov = p.tick(dt, W) || mov;
      tickConvoy(dt);
      return mov;
    },
    informe,
  };
}
