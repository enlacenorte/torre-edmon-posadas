// Parches de geometría y puertas animadas (V150). Todo en coordenadas glTF salvo donde se indica "canon" (X, Y, Z = NPT).
// Se trabaja SOBRE la malla horneada del GLB (sin Blender): se retiran las hojas/montantes/picaportes fijos y se reemplazan por hojas móviles completas.
import * as THREE from 'three';
import { mergeGeometries } from '../vendor/BufferGeometryUtils.js';

const c2g = (X, Y, Z) => new THREE.Vector3(X, Z, -Y);
const smooth = (t) => t * t * (3 - 2 * t);
const UNIT_BOX = new THREE.BoxGeometry(1, 1, 1);
const _instM = new THREE.Matrix4();
const _instQ = new THREE.Quaternion();

/** Pool de cajas instanciadas para puertas animadas (~1.500 mallas -> 4 InstancedMesh con animación idéntica). */
export class InstancedDoorPool {
  constructor() { this.buckets = new Map(); this.owners = new Set(); }
  addBox(owner, lx, ly, lz, sx, sy, sz, mat) {
    if (!mat) return;
    const localMat = new THREE.Matrix4().compose(new THREE.Vector3(lx, ly, lz), _instQ, new THREE.Vector3(sx, sy, sz));
    let arr = this.buckets.get(mat);
    if (!arr) { arr = []; this.buckets.set(mat, arr); }
    arr.push({ owner, localMat });
    this.owners.add(owner);
  }
  addBoxCanonRel(owner, x0, x1, y0, y1, z0, z1, mat) {
    const cx = (x0 + x1) / 2 - owner.position.x;
    const cy = (z0 + z1) / 2 - owner.position.y;
    const cz = -(y0 + y1) / 2 - owner.position.z;
    this.addBox(owner, cx, cy, cz, x1 - x0, z1 - z0, y1 - y0, mat);
  }
  finalize(grupo, namePrefix = 'PuertasInst') {
    for (const o of this.owners) { o.updateMatrixWorld(true); o.userData._insts = []; }
    const meshes = [];
    for (const [mat, items] of this.buckets.entries()) {
      const im = new THREE.InstancedMesh(UNIT_BOX, mat, items.length);
      im.name = `${namePrefix}_${mat.name || 'mat'}`;
      im.castShadow = !/Glass/i.test(mat.name || '') && !mat.transparent;
      im.receiveShadow = true;
      im.frustumCulled = false;
      im.userData.dinamico = true;
      im.userData.sinColision = true;
      for (let i = 0; i < items.length; i++) {
        const it = items[i];
        _instM.multiplyMatrices(it.owner.matrixWorld, it.localMat);
        im.setMatrixAt(i, _instM);
        it.owner.userData._insts.push({ mesh: im, idx: i, localMat: it.localMat });
      }
      im.instanceMatrix.needsUpdate = true;
      grupo.add(im);
      meshes.push(im);
    }
    return meshes;
  }
}

export function syncInstancedOwner(obj) {
  const list = obj && obj.userData && obj.userData._insts;
  if (!list || !list.length) return;
  obj.updateMatrixWorld(true);
  for (let i = 0; i < list.length; i++) {
    const b = list[i];
    _instM.multiplyMatrices(obj.matrixWorld, b.localMat);
    b.mesh.setMatrixAt(b.idx, _instM);
    b.mesh.instanceMatrix.needsUpdate = true;
  }
}

export function cajaCanon(x0, x1, y0, y1, z0, z1, mat) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, z1 - z0, y1 - y0), mat);
  m.position.set((x0 + x1) / 2, (z0 + z1) / 2, -(y0 + y1) / 2);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}

/** Retira de la malla los triángulos que cumplen alguna regla (V155: acelerado por envolvente + cubetas Z). */
export function retirarTriangulos(raiz, reglas) {
  const res = {};
  const porMat = new Map();
  for (const r of reglas) { const k = r.mat || '*'; if (!porMat.has(k)) porMat.set(k, []); porMat.get(k).push(r); res[r.tag] = { n: 0, material: null }; }
  const BUCKET = 3.0;
  raiz.traverse((mesh) => {
    if (!mesh.isMesh || !mesh.geometry.index) return;
    const nm = mesh.material && mesh.material.name;
    const rs = [...(porMat.get(nm) || []), ...(porMat.get('*') || [])];
    if (!rs.length) return;
    // Precalcular AABB global + cubetas por Z para evitar O(tris * reglas)
    let gx0 = 1e9, gx1 = -1e9, gy0 = 1e9, gy1 = -1e9, gz0 = 1e9, gz1 = -1e9;
    const zBuckets = new Map();
    const wideZ = [];
    for (let i = 0; i < rs.length; i++) {
      const c = rs[i].caja;
      if (c[0] < gx0) gx0 = c[0]; if (c[1] > gx1) gx1 = c[1];
      if (c[2] < gy0) gy0 = c[2]; if (c[3] > gy1) gy1 = c[3];
      if (c[4] < gz0) gz0 = c[4]; if (c[5] > gz1) gz1 = c[5];
      const b0 = Math.floor(c[4] / BUCKET), b1 = Math.floor(c[5] / BUCKET);
      if (b1 - b0 > 6) { wideZ.push(rs[i]); }
      else {
        for (let b = b0; b <= b1; b++) {
          let arr = zBuckets.get(b); if (!arr) zBuckets.set(b, arr = []); arr.push(rs[i]);
        }
      }
    }
    const g = mesh.geometry, pos = g.attributes.position, idx = g.index.array;
    const keep = new idx.constructor(idx.length); let k = 0, removed = 0;
    const v = new Float64Array(9);
    for (let t = 0; t < idx.length; t += 3) {
      const i0 = idx[t], i1 = idx[t + 1], i2 = idx[t + 2];
      const X0 = pos.getX(i0), Y0 = -pos.getZ(i0), Z0 = pos.getY(i0);
      const X1 = pos.getX(i1), Y1 = -pos.getZ(i1), Z1 = pos.getY(i1);
      const X2 = pos.getX(i2), Y2 = -pos.getZ(i2), Z2 = pos.getY(i2);
      const x0 = X0 < X1 ? (X0 < X2 ? X0 : X2) : (X1 < X2 ? X1 : X2);
      const x1 = X0 > X1 ? (X0 > X2 ? X0 : X2) : (X1 > X2 ? X1 : X2);
      const y0 = Y0 < Y1 ? (Y0 < Y2 ? Y0 : Y2) : (Y1 < Y2 ? Y1 : Y2);
      const y1 = Y0 > Y1 ? (Y0 > Y2 ? Y0 : Y2) : (Y1 > Y2 ? Y1 : Y2);
      const z0 = Z0 < Z1 ? (Z0 < Z2 ? Z0 : Z2) : (Z1 < Z2 ? Z1 : Z2);
      const z1 = Z0 > Z1 ? (Z0 > Z2 ? Z0 : Z2) : (Z1 > Z2 ? Z1 : Z2);
      let kill = null;
      if (x0 >= gx0 && x1 <= gx1 && y0 >= gy0 && y1 <= gy1 && z0 >= gz0 && z1 <= gz1) {
        let vReady = false;
        const fillV = () => { if (!vReady) { v[0]=X0;v[1]=Y0;v[2]=Z0;v[3]=X1;v[4]=Y1;v[5]=Z1;v[6]=X2;v[7]=Y2;v[8]=Z2; vReady = true; } };
        const cand = zBuckets.get(Math.floor(z0 / BUCKET));
        if (cand) {
          for (let j = 0; j < cand.length; j++) {
            const r = cand[j], c = r.caja;
            if (x0 >= c[0] && x1 <= c[1] && y0 >= c[2] && y1 <= c[3] && z0 >= c[4] && z1 <= c[5]) {
              if (!r.pred) { kill = r; break; }
              fillV(); if (r.pred(v)) { kill = r; break; }
            }
          }
        }
        if (!kill && wideZ.length) {
          for (let j = 0; j < wideZ.length; j++) {
            const r = wideZ[j], c = r.caja;
            if (x0 >= c[0] && x1 <= c[1] && y0 >= c[2] && y1 <= c[3] && z0 >= c[4] && z1 <= c[5]) {
              if (!r.pred) { kill = r; break; }
              fillV(); if (r.pred(v)) { kill = r; break; }
            }
          }
        }
      }
      if (kill) { removed++; res[kill.tag].n++; res[kill.tag].material = mesh.material; res[kill.tag].mesh = mesh; }
      else { keep[k++] = i0; keep[k++] = i1; keep[k++] = i2; }
    }
    if (removed) { g.setIndex(new THREE.BufferAttribute(keep.slice(0, k), 1)); g.computeBoundingSphere(); }
  });
  return res;
}

export function materialesPorNombre(...raices) {
  const m = {};
  for (const r of raices) r && r.traverse((n) => { if (n.isMesh && n.material && n.material.name && !m[n.material.name]) m[n.material.name] = n.material; });
  return m;
}

// ---------------------------------------------------------------------------------------------------------------------
// Puertas animadas (apertura suave y anticipada para caminatas sin golpes)
// ---------------------------------------------------------------------------------------------------------------------
class PuertaBase {
  constructor(cx, cy, z, radio, alto = 1.6) { this.cx = cx; this.cy = cy; this.z = z; this.radio = radio; this.alto = alto; this.amt = 0; this.tgt = 0; this.vel = 2.2; }
  cerca(W, histeresis) {
    if (!W || !W.activo) return false;
    const d = Math.hypot(W.X - this.cx, W.Y - this.cy);
    return d < this.radio * (histeresis ? 1.32 : 1) && W.feet > this.z - this.alto && W.feet < this.z + this.alto;
  }
  set(a) {
    this.amt = Math.max(0, Math.min(1, a));
    this.tgt = this.amt;
    this.aplicar(smooth(this.amt));
  }
  tick(dt, W) {
    const quiere = this.cerca(W, this.amt > 0.02);
    if (quiere && this.amt <= 0.001) this.alAbrir && this.alAbrir(W);
    this.tgt = quiere ? 1 : 0;
    const d = this.tgt - this.amt;
    if (Math.abs(d) > 1e-4) { this.amt += Math.sign(d) * Math.min(Math.abs(d), dt * this.vel); this.aplicar(smooth(this.amt)); this.movida = true; } else this.movida = false;
  }
}

class PuertaBatiente extends PuertaBase {
  constructor(pivote, theta, cx, cy, z) { super(cx, cy, z, 2.25, 1.5); this.p = pivote; this.theta = theta; this.signo = 1; this.vel = 2.4; this.p.rotation.y = theta; }
  alAbrir(W) {
    const ux = Math.cos(this.theta), uy = Math.sin(this.theta);
    const s = ux * (W.Y - this.py) - uy * (W.X - this.px);
    this.signo = s >= 0 ? -1 : 1; // abre alejándose de quien llega
  }
  aplicar(a) { this.p.rotation.y = this.theta + this.signo * a * 1.72; syncInstancedOwner(this.p); }
}

class PuertaCorrediza extends PuertaBase {
  constructor(hojas, cx, cy, z, radio, alto) { super(cx, cy, z, radio, alto); this.hojas = hojas; this.vel = 1.9; }
  aplicar(a) { for (const h of this.hojas) { h.obj.position.copy(h.base).addScaledVector(h.dir, h.dist * a); if (h.sacar) h.obj.position.x = h.base.x + h.sacar * Math.min(1, a * 8); if (h.sacarZ) h.obj.position.z = h.base.z + h.sacarZ * Math.min(1, a * 8); syncInstancedOwner(h.obj); } }
}

class Porton extends PuertaBase {
  constructor(grupo, cx, cy, z, radio, alto) { super(cx, cy, z, radio, alto); this.g = grupo; this.vel = 0.85; }
  aplicar(a) { this.g.scale.y = Math.max(0.04, 1 - a * 0.96); }
}

/**
 * Aplica todos los parches y crea las puertas animadas.
 * Devuelve {grupo, puertas, items, tick(dt,W), nuevasAperturas, mats, bloqueos, informe}
 */
export function parchearPuertas({ torre, datos, scene, soloDinamicas = false, hitTags = null }) {
  const grupo = new THREE.Group(); grupo.name = 'Parches_V136';
  const informe = {};
  const mats = materialesPorNombre(torre);
  const MAT_ALU = mats.M_AluarA40Black, MAT_ACERO = mats.M_SteelAppliance, MAT_VIDRIO = mats.M_WindowGlass, MAT_PUERTA = mats.M_WoodDoor, MAT_HA = mats.M_ConcreteHA, MAT_REJA = mats.M_MetalMesh || MAT_ALU;
  const reglas = []; const regs = {};
  const R = (tag, mat, caja, pred) => { const r = { tag, mat, caja, pred }; reglas.push(r); regs[tag] = r; return r; };
  const N = datos.niveles, paso = datos.paso_piso;

  // ---- 1) Puertas interiores de departamentos (P2..P13): hoja batiente cerrada por defecto + picaporte solidario -----
  const interior = [];
  for (let i = 2; i <= 13; i++) {
    const z0 = N['P' + i];
    for (const d of datos.interiores) {
      if (!d.hoja) continue;
      const [ax, ay] = d.p0, [bx, by] = d.p1, dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy);
      if (L < 0.2) continue;
      const ang = Math.atan2(dy, dx) + (18 * Math.PI) / 180, lx1 = ax + Math.cos(ang) * (L - 0.05), ly1 = ay + Math.sin(ang) * (L - 0.05);
      const tag = `pi_${d.id}_${i}`;
      const pad = 0.06;
      R(tag, 'M_WoodDoor', [Math.min(ax, lx1) - pad, Math.max(ax, lx1) + pad, Math.min(ay, ly1) - pad, Math.max(ay, ly1) + pad, z0 + 0.032, z0 + d.h - 0.032], (v) => {
        const sx = lx1 - ax, sy = ly1 - ay, l2 = sx * sx + sy * sy;
        for (let j = 0; j < 9; j += 3) {
          let t = ((v[j] - ax) * sx + (v[j + 1] - ay) * sy) / l2; t = Math.max(0, Math.min(1, t));
          if (Math.hypot(v[j] - (ax + sx * t), v[j + 1] - (ay + sy * t)) > 0.038) return false;
        }
        return true;
      });
      interior.push({ d, z0, L, tag });
    }
  }

  // ---- 1b) Puertas de servicio (escalera presurizada y vestíbulo de servicio) -----------------------------------------
  const SERV = [
    { id: 'ESC_OESTE', p0: [14.945, 4.99], p1: [14.945, 5.95], h: 2.2, caja: [14.89, 15.00, 4.96, 5.98], mat: 'M_AluarA40Black', hoja: MAT_ACERO, niveles: ['SS', 'PB', 'EP', 'P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'P8', 'P9', 'P10', 'P11', 'P12', 'P13', 'P14'] },
    { id: 'ESC_PB_L', p0: [14.945, 4.75], p1: [14.945, 5.46], h: 2.16, caja: [14.86, 15.00, 4.74, 5.47], mat: null, hoja: MAT_ACERO, niveles: ['SS', 'PB', 'EP'] },
    { id: 'ESC_PB_R', p0: [14.945, 6.19], p1: [14.945, 5.48], h: 2.16, caja: [14.86, 15.00, 5.47, 6.20], mat: null, hoja: MAT_ACERO, niveles: ['SS', 'PB', 'EP'] },
    { id: 'VEST_SERV', p0: [13.17, 6.73], p1: [14.53, 6.73], h: 2.2, caja: [13.15, 14.55, 6.66, 6.80], mat: null, hoja: MAT_PUERTA, niveles: ['PB', 'EP'] },
  ];
  for (const lv of ['SS', 'PB', 'EP']) R(`sv_barra_${lv}`, null, [14.82, 14.98, 4.88, 6.06, N[lv] + 0.90, N[lv] + 1.12]);
  for (const sv of SERV) for (const lv of sv.niveles) {
    const z0 = lv === 'P14' ? datos.terraza.z : N[lv]; const tag = `sv_${sv.id}_${lv}`;
    R(tag, sv.mat, [sv.caja[0], sv.caja[1], sv.caja[2], sv.caja[3], z0 + 0.01, z0 + sv.h + 0.04]);
    interior.push({ d: { id: sv.id, p0: sv.p0, p1: sv.p1, h: sv.h, hoja: true }, z0, L: Math.hypot(sv.p1[0] - sv.p0[0], sv.p1[1] - sv.p0[1]), tag, mat: sv.hoja });
  }

  // ---- 2) Corredizas cocina -> balcón (P1..P13): hojas de vidrio + parante central retirado ---------------------------
  const bal = [];
  for (const lv of datos.balcon.niveles) {
    const z0 = N[lv], yg = datos.balcon.y_gl, t3 = 0.008;
    for (const [sx0, sx1] of datos.balcon.segmentos) {
      const mid = (sx0 + sx1) / 2, base = `bal_${lv}_${sx0}`;
      R(base + '_a', 'M_WindowGlass', [sx0 + 0.03 - t3, mid + 0.05 + t3, yg - 0.08 - t3, yg - 0.01 + t3, z0 + 0.04 - t3, z0 + 2.38 + t3]);
      R(base + '_b', 'M_WindowGlass', [mid - 0.05 - t3, sx1 - 0.03 + t3, yg - 0.02 - t3, yg + 0.04 + t3, z0 + 0.04 - t3, z0 + 2.38 + t3]);
      R(base + '_m', 'M_AluarA40Black', [mid - 0.055, mid + 0.055, yg - 0.12, yg + 0.06, z0 - 0.01, z0 + 2.43]);
      bal.push({ lv, z0, yg, sx0, sx1, mid, base });
    }
  }

  // ---- 2b) Puerta corrediza del estar -> balcón (P1..P13): retirar vidrio + montante central entre los 2 paños móviles!
  const LIV = [
    { id: 'A', x0: 17.89, x1: 28.20, panes: [[17.935, 19.565], [19.645, 21.275], [21.355, 22.985], [23.065, 24.695], [24.775, 26.405], [26.485, 28.105]], puertas: [1, 2], montanteMid: [21.24, 21.39] },
    { id: 'B', x0: 0.74, x1: 11.04, panes: [[0.805, 2.425], [2.505, 4.135], [4.215, 5.835], [5.915, 7.545], [7.625, 9.255], [9.335, 10.965]], puertas: [3, 4], montanteMid: [7.52, 7.67] },
  ];
  const liv = [];
  for (const lv of datos.balcon.niveles) for (const L of LIV) {
    const z0 = N[lv], tag = `liv_${L.id}_${lv}`;
    R(tag, 'M_WindowGlass', [L.x0, L.x1, 14.28, 14.43, z0 + 0.03, z0 + 2.41]);
    // V150: retirar el montante vertical central horneado entre los dos paños corredizos para que no quede en el aire al abrirse
    R(tag + '_midmull', 'M_AluarA40Black', [L.montanteMid[0], L.montanteMid[1], 14.26, 14.44, z0 - 0.01, z0 + 2.43]);
    liv.push({ lv, z0, L, tag });
  }

  // ---- 3) Portones reja de la calle -----------------------------------------------------------------------------------
  const porto = [];
  for (const p of datos.portones) {
    const xm = (p.x0 + p.x1) / 2;
    R('pt_' + p.id, null, [xm - 0.05, xm + 0.05, p.y0 + 0.02, p.y1 - 0.02, p.z0 + 0.03, p.z1 - 0.02]);
    porto.push({ p, xm });
  }
  R('carteles_accesos', 'M_Sign_ingreso_egreso', [37.5, 40.0, -1, 25, -4, 8]);

  // ---- 4) Vidrios de frente del hall (puerta automática corrediza) — limpieza TOTAL de marcos/picaportes en el vano ---
  const hall = datos.vidrios_hall;
  const vp = hall.find((v) => v.id === 'PB_VIDRIO_HALL_PRINCIPAL'), vs = hall.find((v) => v.id === 'PB_VIDRIO_HALL_SERVICIO');
  const yi0 = vp.y0 + 0.32, yi1 = vp.y1 - 0.32, pw = (yi1 - yi0) / 4, ydL = yi0 + pw, ydR = yi0 + 3 * pw, ydM = yi0 + 2 * pw;
  R('hall_vidrio', 'M_WindowGlass', [vp.x0 - 0.03, vp.x1 + 0.03, yi0 - 0.04, yi1 + 0.04, 0.02, 2.74]);
  // V150: retirar perfilería móvil, parantes centrales (Z=0.00..2.72) y manijas (X=25.30..25.56) dentro del vano abierto ydL..ydR
  R('hall_perfileria', 'M_AluarA40Black', [vp.x0 - 0.18, vp.x1 + 0.18, ydL + 0.05, ydR - 0.05, -0.02, 2.73]);
  R('hall_manijas', 'M_SteelAppliance', [vp.x0 - 0.22, vp.x1 + 0.22, ydL - 0.05, ydR + 0.05, 0.40, 2.30]);
  R('hall_montante_central', 'M_AluarA40Black', [vp.x0 - 0.18, vp.x1 + 0.18, ydM - 0.10, ydM + 0.10, -0.08, 2.80]);
  // Puerta corrediza de servicio PB (retirar vidrio, manija y montante dentro del paso [5.40, 7.20])
  R('serv_vidrio', 'M_WindowGlass', [vs.x0 - 0.03, vs.x1 + 0.03, vs.y0 - 0.02, vs.y1 + 0.02, 0.02, vs.z1 + 0.02]);
  const dym = (vs.doors_y[0] + vs.doors_y[1]) / 2;
  R('serv_mull', 'M_ChampagneAlum', [vs.x0 - 0.14, vs.x1 + 0.14, vs.doors_y[0] + 0.02, vs.doors_y[1] - 0.02, -0.02, vs.z1 + 0.02]);
  R('serv_mango', 'M_SteelAppliance', [vs.x0 - 0.18, vs.x1 + 0.18, vs.doors_y[0] - 0.05, vs.doors_y[1] + 0.05, 0.40, 2.30]);

  // ---- 4b) Puerta peatonal del frente (X=38.5): retirar TODO el vidrio, parante central (Z=-0.05..2.61) y manijas fijas en el vano ----
  R('ped_L', 'M_WindowGlass', [38.44, 38.56, 12.04, 12.88, -0.06, 2.63]);
  R('ped_R', 'M_WindowGlass', [38.44, 38.56, 12.87, 13.70, -0.06, 2.63]);
  R('ped_vano_fijos', null, [38.34, 38.66, 12.14, 13.62, -0.08, 2.66], (v) => {
    // Retirar cualquier parante vertical / hoja / manija fija en el vano; conservar solo dintel superior (mnZ>=2.55) y umbral inferior (mxZ<=0.02)
    const mnZ = Math.min(v[2], v[5], v[8]), mxZ = Math.max(v[2], v[5], v[8]);
    if (mnZ >= 2.55 || mxZ <= 0.02) return false;
    return mxZ - mnZ > 0.08 || (mnZ > 0.02 && mxZ < 2.56);
  });

  // ---- 5) Núcleos de ascensor A y B: puertas exactas por nivel + sellado de huecos viejos (CERO puertas fantasma) ---
  // Ascensor A: SS=E, PB=E (Hall), EP=S, P1=S, P2..P13=E (frente Depto A). Cabina A = 2 puertas (S + E), pared Oeste sólida!
  // Ascensor B: SS=E, PB=E (Hall de entrada) + N (Cochera), EP=E, P1..P13=S. Cabina B = S + E + N, pared Oeste sólida!
  const nuc = datos.nucleos, cortes = [];
  const defCorte = (eid, nucleo, cara, key, zLo, zHi) => {
    const c = nuc[nucleo], t = 0.22, [cx0, cx1] = c.x, [cy0, cy1] = c.y;
    const caja = cara === 'N' ? [cx0 - 0.003, cx1 + 0.003, cy1 - t - 0.003, cy1 + 0.003, zLo - 0.003, zHi + 0.003]
      : cara === 'W' ? [cx0 - 0.003, cx0 + t + 0.003, cy0 - 0.003, cy1 + 0.003, zLo - 0.003, zHi + 0.003]
      : cara === 'E' ? [cx1 - t - 0.003, cx1 + 0.003, cy0 - 0.003, cy1 + 0.003, zLo - 0.003, zHi + 0.003]
      : [cx0 - 0.003, cx1 + 0.003, cy0 - 0.003, cy0 + t + 0.003, zLo - 0.003, zHi + 0.003];
    R(`corte_${eid}_${key}`, 'M_ConcreteHA', caja);
    cortes.push({ eid, nucleo, cara, key, zLo, zHi, cx0, cx1, cy0, cy1, tag: `corte_${eid}_${key}` });
  };
  const limpiarSurViejo = (eid, prefix, x0, x1, zL) => {
    R(`${prefix}_jamba`, 'M_AluarA40Black', [x0, x1, 7.82, 8.12, zL - 0.03, zL + 2.35]);
    R(`${prefix}_botonera`, 'M_SteelAppliance', [x0 - 0.10, x1 + 0.35, 7.78, 8.12, zL + 0.75, zL + 2.38]);
    R(`${prefix}_lampara`, 'M_ParkLampWarm', [x0 - 0.10, x1 + 0.35, 7.78, 8.12, zL + 0.75, zL + 1.65]);
    R(`${prefix}_pantalla`, eid === 'A' ? 'M_DisplayA' : 'M_DisplayB', [x0 - 0.15, x1 + 0.35, 7.70, 8.12, zL + 2.10, zL + 2.80]);
  };

  // Ascensor A: SS=E, PB=E (Hall), EP=S, P1=S (horneada), P2..P13=E
  defCorte('A', 'ascensor_a', 'E', 'SS', N.SS, N.PB);
  defCorte('A', 'ascensor_a', 'E', 'PB', N.PB, N.EP);
  limpiarSurViejo('A', 'aS_PB', 19.48, 20.66, N.PB);
  defCorte('A', 'ascensor_a', 'S', 'EP', N.EP, N.P1);
  for (let i = 2; i <= 13; i++) {
    const zL = N['P' + i];
    defCorte('A', 'ascensor_a', 'E', 'P' + i, zL, zL + paso);
    limpiarSurViejo('A', `aS_${i}`, 19.48, 20.66, zL);
    R(`aE_revest_${i}`, 'M_InteriorWall', [20.90, 21.22, 8.00, 9.95, zL, zL + paso + 0.05]);
  }

  // Ascensor B: SS=E, PB=E (Hall de entrada!) + N (Cochera PB), EP=E, P1..P13=S (horneada)
  defCorte('B', 'ascensor_b', 'N', 'PBN', N.PB, N.EP);
  for (const [lv, a, b] of [['SS', N.SS, N.PB], ['PB', N.PB, N.EP], ['EP', N.EP, N.P1]]) {
    defCorte('B', 'ascensor_b', 'E', lv, a, b);
    // Retirar marco/botonera/pantalla Sur viejos de B en SS/PB/EP (el hueco Sur se sella abajo)
    limpiarSurViejo('B', `bS_${lv}`, 8.25, 9.45, a);
  }

  // ---- 5b) V150: escalera presurizada — recortar escalones que sobresalían +14..+26 cm sobre PB, EP y P1 --------------
  for (const [tag, zf] of [['esc_sobre_PB', N.PB], ['esc_sobre_EP', N.EP], ['esc_sobre_P1', N.P1]]) {
    R(tag, 'M_ConcreteHA', [15.95, 16.90, 4.38, 6.56, zf + 0.015, zf + 0.36]);
  }

  // Otros retiros de limpieza PB / P1..P13
  R('pb_bandeja_roja', 'M_FireRed', [13.10, 13.50, 5.20, 6.30, 0.28, 0.68]);
  R('pb_soporte_balde', 'M_AluarA40Black', [13.00, 13.50, 4.95, 6.25, 0.18, 0.38]);
  R('pb_cartel_balde', 'M_Sign_balde', [12.90, 13.00, 5.25, 5.95, 1.30, 1.65]);
  R('muro_escalera_frente', 'M_PorticoSand', [38.49, 40.61, 14.69, 14.93, -1.66, 0.86]);
  R('tabique_huerfano_A', 'M_InteriorWall', [19.95, 20.35, 8.40, 8.52, 5.0, 46.5]);
  R('tabique_huerfano_B', 'M_InteriorWall', [8.70, 9.20, 8.40, 8.52, 5.0, 46.5]);

  let rr;
  if (soloDinamicas && hitTags) {
    // Modo GLB horneado: los cortes y piezas estáticas ya están en el GLB; reconstruir mapa mínimo para puertas dinámicas
    rr = {};
    for (const r of reglas) {
      const n = hitTags[r.tag] || 0;
      const matFallback = r.mat === 'M_WindowGlass' ? MAT_VIDRIO : r.mat === 'M_ConcreteHA' ? MAT_HA : (r.tag.startsWith('pt_') ? MAT_REJA : MAT_PUERTA);
      rr[r.tag] = { n, material: matFallback };
    }
  } else {
    rr = retirarTriangulos(torre, reglas);
  }
  Object.assign(informe, { retirados: Object.fromEntries(Object.entries(rr).filter(([, v]) => v.n).map(([k, v]) => [k, v.n])) });
  informe.sinCoincidencia = Object.entries(rr).filter(([, v]) => !v.n).map(([k]) => k).filter((k) => !k.startsWith('bal_') && !k.startsWith('pi_') && !k.startsWith('bS_') && !k.startsWith('aS_'));
  informe.sinCoincidenciaBalcon = Object.entries(rr).filter(([k, v]) => !v.n && k.startsWith('bal_')).length;
  informe.sinCoincidenciaInterior = Object.entries(rr).filter(([k, v]) => !v.n && k.startsWith('pi_')).length;

  const puertas = [];
  const add = (o) => { grupo.add(o); return o; };
  const addDin = (o) => { o.userData.dinamico = true; grupo.add(o); return o; };
  const bloqueos = [];
  const sinCol = (o) => { o.traverse((n) => { if (n.isMesh) n.userData.sinColision = true; }); return o; };
  const bloq = (pu, x0, x1, y0, y1, z0, umbral, yMaxExtra = 1.6) => {
    bloqueos.push({ x0, x1, z0: -y1, z1: -y0, yMin: z0 - 0.6, yMax: z0 + yMaxExtra, activo: () => pu.amt < umbral });
  };

  // --- interiores batientes (instanciadas: hoja + picaporte solidario al pivote -> 2 draw calls para todas las puertas!)
  const pool = new InstancedDoorPool();
  const picMat = MAT_ACERO || MAT_ALU;
  for (const it of interior) {
    if (!rr[it.tag].n) continue;
    const { d, z0, L } = it, [ax, ay] = d.p0;
    const dx = d.p1[0] - ax, dy = d.p1[1] - ay, th = Math.atan2(dy, dx), len = L - 0.05, h = d.h - 0.08;
    const piv = new THREE.Object3D(); piv.position.copy(c2g(ax, ay, z0 + 0.04));
    pool.addBox(piv, len / 2, h / 2, 0, len, h, 0.044, it.mat || MAT_PUERTA);
    const hx = Math.max(0.15, len - 0.11);
    pool.addBox(piv, hx, 0.96, 0, 0.022, 0.022, 0.13, picMat);
    pool.addBox(piv, hx - 0.045, 0.96, -0.068, 0.11, 0.022, 0.018, picMat);
    pool.addBox(piv, hx - 0.045, 0.96, 0.068, 0.11, 0.022, 0.018, picMat);
    addDin(piv);
    const pu = new PuertaBatiente(piv, th, (ax + d.p1[0]) / 2, (ay + d.p1[1]) / 2, z0);
    pu.px = ax; pu.py = ay; puertas.push(pu);
    bloq(pu, Math.min(ax, d.p1[0]) - 0.06, Math.max(ax, d.p1[0]) + 0.06, Math.min(ay, d.p1[1]) - 0.06, Math.max(ay, d.p1[1]) + 0.06, z0, 0.35);
  }

  // --- corredizas de cocina -> balcón (hoja móvil instanciada con marco perimetral y manija solidaria)
  for (const b of bal) {
    const a = rr[b.base + '_a'].n, bb = rr[b.base + '_b'].n; if (!a || !bb) continue;
    const mG = rr[b.base + '_a'].material, z1 = b.z0 + 0.05, z2 = b.z0 + 2.37;
    if (!soloDinamicas) {
      const hojaA = cajaCanon(b.sx0 + 0.04, b.mid + 0.04, b.yg - 0.06, b.yg - 0.02, z1, z2, mG);
      add(hojaA); sinCol(hojaA);
    }
    const grB = new THREE.Object3D();
    const xB0 = b.mid - 0.04, xB1 = b.sx1 - 0.04, yB0 = b.yg - 0.01, yB1 = b.yg + 0.02;
    grB.position.copy(c2g((xB0 + xB1) / 2, (yB0 + yB1) / 2, (z1 + z2) / 2));
    pool.addBoxCanonRel(grB, xB0 + 0.03, xB1 - 0.03, yB0, yB1, z1 + 0.03, z2 - 0.03, mG);
    pool.addBoxCanonRel(grB, xB0, xB0 + 0.035, yB0 - 0.015, yB1 + 0.015, z1, z2, MAT_ALU);
    pool.addBoxCanonRel(grB, xB1 - 0.035, xB1, yB0 - 0.015, yB1 + 0.015, z1, z2, MAT_ALU);
    pool.addBoxCanonRel(grB, xB0, xB1, yB0 - 0.015, yB1 + 0.015, z1, z1 + 0.035, MAT_ALU);
    pool.addBoxCanonRel(grB, xB0, xB1, yB0 - 0.015, yB1 + 0.015, z2 - 0.035, z2, MAT_ALU);
    pool.addBoxCanonRel(grB, xB0 + 0.04, xB0 + 0.07, yB0 - 0.04, yB1 + 0.04, b.z0 + 0.95, b.z0 + 1.25, picMat);
    addDin(grB);
    const dist = (b.sx1 - b.sx0) / 2 - 0.01;
    const pu = new PuertaCorrediza([{ obj: grB, base: grB.position.clone(), dir: new THREE.Vector3(-1, 0, 0), dist }], b.mid, b.yg, b.z0, 2.3, 1.5);
    pu.balcon = true; puertas.push(pu);
    bloq(pu, xB0, xB1, b.yg - 0.08, b.yg + 0.08, b.z0, 0.35);
    bloq(pu, b.sx0 + 0.04, b.mid - 0.36, b.yg - 0.08, b.yg + 0.08, b.z0, 9);
    bloq(pu, b.mid - 0.36, b.mid + 0.04, b.yg - 0.08, b.yg + 0.08, b.z0, 0.35);
  }

  // --- paños corredizos del estar -> balcón (hojas instanciadas con marco perimetral + manija solidaria)
  for (const q of liv) {
    const r = rr[q.tag]; if (!r.n) continue;
    const mG = r.material, z1 = q.z0 + 0.05, z2 = q.z0 + 2.37;
    q.L.panes.forEach(([a, b], k) => {
      if (!q.L.puertas.includes(k)) {
        if (!soloDinamicas) { const m = cajaCanon(a, b, 14.33, 14.38, z1, z2, mG); add(m); }
        return;
      }
      const dirX = (k === q.L.puertas[0]) ? -1 : 1;
      const gr = new THREE.Object3D();
      gr.position.copy(c2g((a + b) / 2, 14.355, (z1 + z2) / 2));
      pool.addBoxCanonRel(gr, a + 0.035, b - 0.035, 14.33, 14.38, z1 + 0.04, z2 - 0.04, mG);
      pool.addBoxCanonRel(gr, a, a + 0.04, 14.31, 14.40, z1, z2, MAT_ALU);
      pool.addBoxCanonRel(gr, b - 0.04, b, 14.31, 14.40, z1, z2, MAT_ALU);
      pool.addBoxCanonRel(gr, a, b, 14.31, 14.40, z1, z1 + 0.045, MAT_ALU);
      pool.addBoxCanonRel(gr, a, b, 14.31, 14.40, z2 - 0.045, z2, MAT_ALU);
      const hx = dirX < 0 ? b - 0.08 : a + 0.08;
      pool.addBoxCanonRel(gr, hx - 0.015, hx + 0.015, 14.28, 14.43, q.z0 + 0.92, q.z0 + 1.28, picMat);
      addDin(gr);
      const pu = new PuertaCorrediza([{ obj: gr, base: gr.position.clone(), dir: new THREE.Vector3(dirX, 0, 0), dist: (b - a) - 0.06, sacarZ: -0.06 }], (a + b) / 2, 14.38, q.z0, 2.4, 1.5);
      pu.balcon = true; pu.estar = true; puertas.push(pu);
      bloq(pu, a, b, 14.30, 14.42, q.z0, 0.35);
    });
  }

  // --- portones (V155: barras fusionadas en 1 única malla por portón -> 3 draw calls en vez de 75!)
  for (const { p, xm } of porto) {
    const r = rr['pt_' + p.id]; if (!r.n) continue;
    const g = new THREE.Group(); g.position.copy(c2g(xm, (p.y0 + p.y1) / 2, p.z1 - 0.03));
    const geos = [];
    const relG = (y0, y1, z0, z1, x = 0.03) => {
      const bg = new THREE.BoxGeometry(2 * x, z1 - z0, y1 - y0);
      bg.translate(xm - g.position.x, (z0 + z1) / 2 - g.position.y, -(y0 + y1) / 2 - g.position.z);
      geos.push(bg);
    };
    for (const zr of [p.z0 + 0.05, p.z1 - 0.10, (p.z0 + p.z1) / 2 - 0.03]) relG(p.y0 + 0.04, p.y1 - 0.04, zr, zr + 0.07);
    const nb = Math.max(6, Math.round((p.y1 - p.y0 - 0.08) / 0.13));
    for (let k = 0; k <= nb; k++) { const yb = p.y0 + 0.04 + ((p.y1 - p.y0 - 0.08) * k) / nb; relG(yb - 0.014, yb + 0.014, p.z0 + 0.05, p.z1 - 0.03, 0.018); }
    const mergedP = mergeGeometries(geos, false); geos.forEach((bg) => bg.dispose());
    const pm = new THREE.Mesh(mergedP, r.material); pm.castShadow = true; pm.receiveShadow = true; g.add(pm);
    addDin(g);
    const zRef = p.z0;
    const pu = new Porton(g, xm, (p.y0 + p.y1) / 2, zRef, 6.8, 3.0); pu.vel = 1.35; puertas.push(pu);
    sinCol(g);
    bloqueos.push({ x0: xm - 0.06, x1: xm + 0.06, z0: -p.y1, z1: -p.y0, yMin: p.z0 - 0.6, yMax: Math.max(p.z1 + 0.4, 2.0), activo: () => pu.amt < 0.65 });
  }

  // --- hall: puerta doble corrediza + puerta de servicio (instanciadas)
  if (rr.hall_vidrio.n) {
    const mV = rr.hall_vidrio.material, x0 = vp.x0, x1 = vp.x1, zb = 0.04, zt = 2.72;
    if (!soloDinamicas) { add(cajaCanon(x0, x1, yi0, ydL, zb, zt, mV)); add(cajaCanon(x0, x1, ydR, yi1, zb, zt, mV)); }
    const hoja = (y0, y1, dir) => {
      const gr = new THREE.Object3D(); gr.position.copy(c2g(0, (y0 + y1) / 2, 0));
      pool.addBoxCanonRel(gr, x0, x1, y0 + 0.045, y1 - 0.045, zb + 0.11, zt - 0.08, mV);
      pool.addBoxCanonRel(gr, x0 - 0.04, x1 + 0.04, y0 + 0.04, y1 - 0.04, 0.04, 0.13, MAT_ALU);
      pool.addBoxCanonRel(gr, x0 - 0.04, x1 + 0.04, y0 + 0.04, y1 - 0.04, 2.58, 2.66, MAT_ALU);
      pool.addBoxCanonRel(gr, x0 - 0.04, x1 + 0.04, y0 + 0.04, y0 + 0.09, 0.04, 2.66, MAT_ALU);
      pool.addBoxCanonRel(gr, x0 - 0.04, x1 + 0.04, y1 - 0.09, y1 - 0.04, 0.04, 2.66, MAT_ALU);
      const ym = dir > 0 ? y0 + 0.14 : y1 - 0.14;
      pool.addBoxCanonRel(gr, x0 - 0.09, x1 + 0.09, ym - 0.02, ym + 0.02, 0.86, 1.86, MAT_ACERO);
      addDin(gr);
      return { obj: gr, base: gr.position.clone(), dir: new THREE.Vector3(0, 0, -dir), dist: pw - 0.04, sacar: 0.07 };
    };
    const pu = new PuertaCorrediza([hoja(ydL, ydM, -1), hoja(ydM, ydR, +1)], (x0 + x1) / 2, ydM, 0, 4.2, 1.4); pu.vel = 1.6; puertas.push(pu);
    bloq(pu, x0 - 0.12, x1 + 0.12, ydL, ydR, 0, 0.55);
  }
  if (rr.serv_vidrio.n) {
    const mV = rr.serv_vidrio.material, x0 = vs.x0, x1 = vs.x1, zb = 0.04, zt = vs.z1;
    const [d0, d1] = vs.doors_y;
    if (!soloDinamicas) { add(cajaCanon(x0, x1, vs.y0, d0, zb, zt, mV)); add(cajaCanon(x0, x1, d1, vs.y1, zb, zt, mV)); }
    const gr = new THREE.Object3D(); gr.position.copy(c2g(0, (d0 + d1) / 2, 0));
    pool.addBoxCanonRel(gr, x0, x1, d0 + 0.02, d1 - 0.02, zb + 0.08, zt - 0.06, mV);
    pool.addBoxCanonRel(gr, x0 - 0.03, x1 + 0.03, d0, d1, zb, zb + 0.08, MAT_ALU);
    pool.addBoxCanonRel(gr, x0 - 0.03, x1 + 0.03, d0, d1, zt - 0.06, zt, MAT_ALU);
    pool.addBoxCanonRel(gr, x0 - 0.03, x1 + 0.03, d0, d0 + 0.05, zb, zt, MAT_ALU);
    pool.addBoxCanonRel(gr, x0 - 0.03, x1 + 0.03, d1 - 0.05, d1, zb, zt, MAT_ALU);
    pool.addBoxCanonRel(gr, x0 - 0.07, x1 + 0.07, dym - 0.02, dym + 0.02, 0.90, 1.75, MAT_ACERO);
    addDin(gr);
    const pu = new PuertaCorrediza([{ obj: gr, base: gr.position.clone(), dir: new THREE.Vector3(0, 0, 1), dist: (d1 - d0) - 0.02, sacar: 0.07 }], (x0 + x1) / 2, dym, 0, 3.0, 1.4);
    pu.vel = 1.6; puertas.push(pu);
    bloq(pu, x0 - 0.12, x1 + 0.12, d0, d1, 0, 0.55);
  }

  // --- puerta peatonal del frente (dos hojas corredizas instanciadas con marcos y picaportes solidarios)
  if (rr.ped_L.n && rr.ped_R.n) {
    const mG = rr.ped_L.material, X0 = 38.47, X1 = 38.53;
    const hojaPed = (y0, y1, dir) => {
      const gr = new THREE.Object3D(); gr.position.copy(c2g(0, (y0 + y1) / 2, 0));
      pool.addBoxCanonRel(gr, X0, X1, y0 + 0.01, y1 - 0.01, -0.02, 2.57, mG);
      pool.addBoxCanonRel(gr, X0 - 0.03, X1 + 0.03, y0, y1, -0.05, 0.0, MAT_ALU);
      pool.addBoxCanonRel(gr, X0 - 0.03, X1 + 0.03, y0, y1, 2.57, 2.61, MAT_ALU);
      pool.addBoxCanonRel(gr, X0 - 0.03, X1 + 0.03, y0, y0 + 0.04, -0.05, 2.61, MAT_ALU);
      pool.addBoxCanonRel(gr, X0 - 0.03, X1 + 0.03, y1 - 0.04, y1, -0.05, 2.61, MAT_ALU);
      const ym = dir < 0 ? y1 - 0.12 : y0 + 0.12;
      pool.addBoxCanonRel(gr, X0 - 0.08, X1 + 0.08, ym - 0.02, ym + 0.02, 0.85, 1.80, MAT_ACERO);
      addDin(gr);
      return { obj: gr, base: gr.position.clone(), dir: new THREE.Vector3(0, 0, -dir), dist: 0.72, sacar: 0.07 };
    };
    const pu = new PuertaCorrediza([hojaPed(12.12, 12.86, -1), hojaPed(12.89, 13.63, +1)], 38.5, 12.9, 0, 3.8, 1.4); pu.vel = 1.6; puertas.push(pu);
    bloq(pu, 38.38, 38.62, 12.12, 13.68, 0, 0.55);
  }
  pool.finalize(grupo, 'PuertasInst');

  // --- cortes de núcleos (devuelve descripciones para el módulo de ascensores)
  const nuevas = [];
  for (const c of cortes) {
    const r = rr[c.tag];
    if (!r.n) { informe['corteSinCoincidencia_' + c.tag] = true; continue; }
    const dw = 1.0, t = 0.22, mHA = r.material || MAT_HA;
    if (c.cara === 'W' || c.cara === 'E') {
      const amy = (c.cy0 + c.cy1) / 2, xa = c.cara === 'W' ? c.cx0 : c.cx1 - t, xb = c.cara === 'W' ? c.cx0 + t : c.cx1;
      if (!soloDinamicas) {
        add(cajaCanon(xa, xb, c.cy0, amy - dw / 2, c.zLo, c.zHi, mHA)); add(cajaCanon(xa, xb, amy + dw / 2, c.cy1, c.zLo, c.zHi, mHA));
        add(cajaCanon(xa, xb, amy - dw / 2, amy + dw / 2, c.zLo + 2.22, c.zHi, mHA));
      }
      nuevas.push({ ...c, dw, am: amy, plane: c.cara === 'W' ? c.cx0 + 0.10 : c.cx1 - 0.10, outer: c.cara === 'W' ? c.cx0 : c.cx1 });
      continue;
    }
    const am = (c.cx0 + c.cx1) / 2;
    const y0 = c.cara === 'N' ? c.cy1 - t : c.cy0, y1 = c.cara === 'N' ? c.cy1 : c.cy0 + t;
    if (!soloDinamicas) {
      add(cajaCanon(c.cx0, am - dw / 2, y0, y1, c.zLo, c.zHi, mHA)); add(cajaCanon(am + dw / 2, c.cx1, y0, y1, c.zLo, c.zHi, mHA));
      add(cajaCanon(am - dw / 2, am + dw / 2, y0, y1, c.zLo + 2.22, c.zHi, mHA));
    }
    nuevas.push({ ...c, dw, am, plane: c.cara === 'N' ? c.cy1 - 0.10 : c.cy0 + 0.10, outer: c.cara === 'N' ? c.cy1 : c.cy0 });
  }

  // --- V150: sellar TODOS los huecos Sur viejos donde la puerta pasó a cara Este (sin aberturas fantasma!)
  if (!soloDinamicas) {
    add(cajaCanon(19.50, 20.62, 7.893, 8.14, N.PB, N.PB + 2.24, MAT_HA));
    for (let i = 2; i <= 13; i++) { const zL = N['P' + i]; add(cajaCanon(19.50, 20.62, 7.893, 8.14, zL, zL + 2.24, MAT_HA)); }
    for (const lv of ['SS', 'PB', 'EP']) { const zL = N[lv]; add(cajaCanon(8.28, 9.40, 7.893, 8.14, zL, zL + 2.24, MAT_HA)); }
  }

  scene.add(grupo);
  return {
    grupo, puertas, items: puertas, informe, nuevasAperturas: nuevas, mats, bloqueos,
    tick(dt, W) { let mov = false; for (const p of puertas) { p.tick(dt, W); mov = mov || p.movida; } return mov; },
  };
}
