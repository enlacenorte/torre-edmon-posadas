// Parches de geometría y puertas animadas (V136). Todo en coordenadas glTF salvo donde se indica "canon" (X, Y, Z = NPT).
// Se trabaja SOBRE la malla horneada del GLB (sin Blender): se retiran las hojas fijas y se las reemplaza por hojas móviles.
import * as THREE from 'three';

const c2g = (X, Y, Z) => new THREE.Vector3(X, Z, -Y);
const smooth = (t) => t * t * (3 - 2 * t);

export function cajaCanon(x0, x1, y0, y1, z0, z1, mat) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, z1 - z0, y1 - y0), mat);
  m.position.set((x0 + x1) / 2, (z0 + z1) / 2, -(y0 + y1) / 2);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}

/** Retira de la malla los triángulos que cumplen alguna regla. reglas: {tag, mat, caja:[x0,x1,y0,y1,z0,z1] canon, pred?(v)} */
export function retirarTriangulos(raiz, reglas) {
  const res = {};
  const porMat = new Map();
  for (const r of reglas) { const k = r.mat || '*'; if (!porMat.has(k)) porMat.set(k, []); porMat.get(k).push(r); res[r.tag] = { n: 0, material: null }; }
  raiz.traverse((mesh) => {
    if (!mesh.isMesh || !mesh.geometry.index) return;
    const nm = mesh.material && mesh.material.name;
    const rs = [...(porMat.get(nm) || []), ...(porMat.get('*') || [])];
    if (!rs.length) return;
    const g = mesh.geometry, pos = g.attributes.position, idx = g.index.array;
    const keep = new idx.constructor(idx.length); let k = 0, removed = 0;
    const v = new Float64Array(9);
    for (let t = 0; t < idx.length; t += 3) {
      let x0 = 1e9, y0 = 1e9, z0 = 1e9, x1 = -1e9, y1 = -1e9, z1 = -1e9;
      for (let j = 0; j < 3; j++) {
        const i = idx[t + j], X = pos.getX(i), Y = -pos.getZ(i), Z = pos.getY(i);
        v[j * 3] = X; v[j * 3 + 1] = Y; v[j * 3 + 2] = Z;
        if (X < x0) x0 = X; if (X > x1) x1 = X; if (Y < y0) y0 = Y; if (Y > y1) y1 = Y; if (Z < z0) z0 = Z; if (Z > z1) z1 = Z;
      }
      let kill = null;
      for (const r of rs) {
        const c = r.caja;
        if (x0 >= c[0] && x1 <= c[1] && y0 >= c[2] && y1 <= c[3] && z0 >= c[4] && z1 <= c[5] && (!r.pred || r.pred(v))) { kill = r; break; }
      }
      if (kill) { removed++; res[kill.tag].n++; res[kill.tag].material = mesh.material; res[kill.tag].mesh = mesh; }
      else { keep[k++] = idx[t]; keep[k++] = idx[t + 1]; keep[k++] = idx[t + 2]; }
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
// Puertas animadas
// ---------------------------------------------------------------------------------------------------------------------
class PuertaBase {
  constructor(cx, cy, z, radio, alto = 1.6) { this.cx = cx; this.cy = cy; this.z = z; this.radio = radio; this.alto = alto; this.amt = 0; this.tgt = 0; this.vel = 1.6; }
  cerca(W, histeresis) {
    if (!W || !W.activo) return false;
    const d = Math.hypot(W.X - this.cx, W.Y - this.cy);
    return d < this.radio * (histeresis ? 1.3 : 1) && W.feet > this.z - this.alto && W.feet < this.z + this.alto;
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
  constructor(pivote, theta, cx, cy, z) { super(cx, cy, z, 1.9, 1.5); this.p = pivote; this.theta = theta; this.signo = 1; this.vel = 1.8; this.p.rotation.y = theta; }
  alAbrir(W) {
    const ux = Math.cos(this.theta), uy = Math.sin(this.theta);
    const s = ux * (W.Y - this.py) - uy * (W.X - this.px);
    this.signo = s >= 0 ? -1 : 1; // abre alejándose de quien llega
  }
  aplicar(a) { this.p.rotation.y = this.theta + this.signo * a * 1.75; }
}

class PuertaCorrediza extends PuertaBase {
  constructor(hojas, cx, cy, z, radio, alto) { super(cx, cy, z, radio, alto); this.hojas = hojas; this.vel = 1.3; }
  aplicar(a) { for (const h of this.hojas) { h.obj.position.copy(h.base).addScaledVector(h.dir, h.dist * a); if (h.sacar) h.obj.position.x = h.base.x + h.sacar * Math.min(1, a * 8); } }
}

class Porton extends PuertaBase {
  constructor(grupo, cx, cy, z, radio, alto) { super(cx, cy, z, radio, alto); this.g = grupo; this.vel = 0.7; }
  aplicar(a) { this.g.scale.y = Math.max(0.04, 1 - a * 0.96); }
}

/**
 * Aplica todos los parches y crea las puertas animadas.
 * Devuelve {grupo, puertas, tick(dt,W), parchesAscensor:[...], informe}
 */
export function parchearPuertas({ torre, datos, scene }) {
  const grupo = new THREE.Group(); grupo.name = 'Parches_V136';
  const informe = {};
  const mats = materialesPorNombre(torre);
  const MAT_ALU = mats.M_AluarA40Black, MAT_ACERO = mats.M_SteelAppliance, MAT_VIDRIO = mats.M_WindowGlass, MAT_PUERTA = mats.M_WoodDoor, MAT_HA = mats.M_ConcreteHA;
  const reglas = []; const regs = {};
  const R = (tag, mat, caja, pred) => { const r = { tag, mat, caja, pred }; reglas.push(r); regs[tag] = r; return r; };
  const N = datos.niveles, paso = datos.paso_piso;

  // ---- 1) Puertas interiores de departamentos (P2..P13): hoja batiente cerrada por defecto -----------------------------
  const interior = [];
  for (let i = 2; i <= 13; i++) {
    const z0 = N['P' + i];
    for (const d of datos.interiores) {
      if (!d.hoja) continue;
      const [ax, ay] = d.p0, [bx, by] = d.p1, dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy);
      if (L < 0.2) continue;
      const ang = Math.atan2(dy, dx) + (18 * Math.PI) / 180, lx1 = ax + Math.cos(ang) * (L - 0.05), ly1 = ay + Math.sin(ang) * (L - 0.05);
      const tag = `pi_${d.id}_${i}`;
      const pad = 0.05;
      R(tag, 'M_WoodDoor', [Math.min(ax, lx1) - pad, Math.max(ax, lx1) + pad, Math.min(ay, ly1) - pad, Math.max(ay, ly1) + pad, z0 + 0.035, z0 + d.h - 0.035], (v) => {
        const sx = lx1 - ax, sy = ly1 - ay, l2 = sx * sx + sy * sy;
        for (let j = 0; j < 9; j += 3) {
          let t = ((v[j] - ax) * sx + (v[j + 1] - ay) * sy) / l2; t = Math.max(0, Math.min(1, t));
          if (Math.hypot(v[j] - (ax + sx * t), v[j + 1] - (ay + sy * t)) > 0.03) return false;
        }
        return true;
      });
      interior.push({ d, z0, L, tag });
    }
  }

  // ---- 1b) V137: puertas de servicio que estaban horneadas CERRADAS en la malla (escalera presurizada y vestibulo de servicio) ----
  const SERV = [
    { id: 'ESC_OESTE', p0: [14.945, 4.99], p1: [14.945, 5.95], h: 2.2, caja: [14.89, 15.00, 4.96, 5.98], mat: 'M_AluarA40Black', hoja: MAT_ACERO, niveles: ['SS', 'PB', 'EP', 'P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'P8', 'P9', 'P10', 'P11', 'P12', 'P13', 'P14'] },
    { id: 'ESC_PB_L', p0: [14.945, 4.75], p1: [14.945, 5.46], h: 2.16, caja: [14.86, 15.00, 4.74, 5.47], mat: null, hoja: MAT_ACERO, niveles: ['SS', 'PB', 'EP'] },
    { id: 'ESC_PB_R', p0: [14.945, 6.19], p1: [14.945, 5.48], h: 2.16, caja: [14.86, 15.00, 5.47, 6.20], mat: null, hoja: MAT_ACERO, niveles: ['SS', 'PB', 'EP'] },
    { id: 'VEST_SERV', p0: [13.17, 6.73], p1: [14.53, 6.73], h: 2.2, caja: [13.15, 14.55, 6.66, 6.80], mat: null, hoja: MAT_PUERTA, niveles: ['PB', 'EP'] },
  ];
  for (const lv of ['SS', 'PB', 'EP']) R(`sv_barra_${lv}`, null, [14.85, 14.94, 4.92, 6.02, N[lv] + 0.94, N[lv] + 1.06]);
  for (const sv of SERV) for (const lv of sv.niveles) {
    const z0 = lv === 'P14' ? datos.terraza.z : N[lv]; const tag = `sv_${sv.id}_${lv}`;
    R(tag, sv.mat, [sv.caja[0], sv.caja[1], sv.caja[2], sv.caja[3], z0 + 0.01, z0 + sv.h + 0.04]);
    interior.push({ d: { id: sv.id, p0: sv.p0, p1: sv.p1, h: sv.h, hoja: true }, z0, L: Math.hypot(sv.p1[0] - sv.p0[0], sv.p1[1] - sv.p0[1]), tag, mat: sv.hoja });
  }

  // ---- 2) Corredizas del balcón (P1..P13): hojas de vidrio + parante central ---------------------------------------------
  const bal = [];
  for (const lv of datos.balcon.niveles) {
    const z0 = N[lv], yg = datos.balcon.y_gl, t3 = 0.003;
    for (const [sx0, sx1] of datos.balcon.segmentos) {
      const mid = (sx0 + sx1) / 2, base = `bal_${lv}_${sx0}`;
      R(base + '_a', 'M_WindowGlass', [sx0 + 0.04 - t3, mid + 0.04 + t3, yg - 0.06 - t3, yg - 0.02 + t3, z0 + 0.05 - t3, z0 + 2.37 + t3]);
      R(base + '_b', 'M_WindowGlass', [mid - 0.04 - t3, sx1 - 0.04 + t3, yg - 0.01 - t3, yg + 0.02 + t3, z0 + 0.05 - t3, z0 + 2.37 + t3]);
      R(base + '_m', 'M_AluarA40Black', [mid - 0.035 - t3, mid + 0.035 + t3, yg - 0.09 - t3, yg + 0.03 + t3, z0 - t3, z0 + 2.42 + t3]);
      bal.push({ lv, z0, yg, sx0, sx1, mid, base });
    }
  }

  // ---- 3) Portones reja de la calle ----------------------------------------------------------------------------------------
  const porto = [];
  for (const p of datos.portones) {
    const xm = (p.x0 + p.x1) / 2;
    R('pt_' + p.id, null, [xm - 0.04, xm + 0.04, p.y0 + 0.03, p.y1 - 0.03, p.z0 + 0.04, p.z1 - 0.02]);
    porto.push({ p, xm });
  }

  // ---- 3b) PIN #1: quitar los carteles "ingreso/egreso" sobre los tres accesos (frente Este, X≈38,7) ----------------------
  R('carteles_accesos', 'M_Sign_ingreso_egreso', [37.5, 40.0, -1, 25, -4, 8]);

  // ---- 4) Vidrios de frente del hall (puerta automática corrediza) ------------------------------------------------
  const hall = datos.vidrios_hall;
  const vp = hall.find((v) => v.id === 'PB_VIDRIO_HALL_PRINCIPAL'), vs = hall.find((v) => v.id === 'PB_VIDRIO_HALL_SERVICIO');
  const yi0 = vp.y0 + 0.32, yi1 = vp.y1 - 0.32, pw = (yi1 - yi0) / 4, ydL = yi0 + pw, ydR = yi0 + 3 * pw, ydM = yi0 + 2 * pw;
  R('hall_vidrio', 'M_WindowGlass', [vp.x0 - 0.01, vp.x1 + 0.01, yi0 - 0.01, yi1 + 0.01, 0.03, 2.73]);
  R('hall_marcos', null, [vp.x0 - 0.12, vp.x1 + 0.12, ydL + 0.036, ydR - 0.036, 0.04, 2.67]);
  R('serv_vidrio', 'M_WindowGlass', [vs.x0 - 0.01, vs.x1 + 0.01, vs.y0 - 0.01, vs.y1 + 0.01, 0.03, vs.z1 + 0.01]);
  const dym = (vs.doors_y[0] + vs.doors_y[1]) / 2;
  const ymu = vs.y0 + (vs.y1 - vs.y0) * (2 / 3);
  R('serv_mull', null, [vs.x0 - 0.06, vs.x1 + 0.06, ymu - 0.04, ymu + 0.04, -0.01, vs.z1 + 0.01]);
  R('serv_mango', null, [vs.x0 - 0.06, vs.x1 + 0.06, dym - 0.045, dym + 0.045, 0.85, 1.80]);

  // ---- 5) Núcleos de ascensor: aberturas nuevas (B Norte en PB, A en SS y EP) -----------------------------------------------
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
  defCorte('B', 'ascensor_b', 'N', 'PBN', N.PB, N.EP);
  // V138 (croquis PLANTA BAJA / SS / EP): en SS, PB y EP las puertas de A y B se enfrentan sobre el hall (A cara Oeste, B cara Este).
  // V138/V139: en SS A=Oeste y B=Este; en PB A=ESTE (confirmado por usuario 21/12/2026: se ve al entrar al hall) y B=Este.
  for (const [lv, a, b] of [['SS', N.SS, N.PB], ['PB', N.PB, N.EP], ['EP', N.EP, N.P1]]) { if (lv !== 'EP') defCorte('A', 'ascensor_a', lv === 'PB' ? 'E' : 'W', lv, a, b); defCorte('B', 'ascensor_b', 'E', lv, a, b); }
  // EP: delante de A (lado Oeste) esta el vacio del lobby de doble altura (croquis EP) -> A sirve EP por la cara Sur (palier)
  defCorte('A', 'ascensor_a', 'S', 'EP', N.EP, N.P1);

  // V137: tabique huerfano dentro del hueco de A/B (Y~8,46) que tapaba la puerta Sur en todos los pisos
  // V137: puerta peatonal de vidrio del frente (calle Roque Gonzalez, X=38,5): estaba horneada cerrada y bloqueaba la salida
  R('ped_L', 'M_WindowGlass', [38.46, 38.54, 12.12, 12.86, -0.03, 2.60]);
  R('ped_R', 'M_WindowGlass', [38.46, 38.54, 12.88, 13.63, -0.03, 2.60]);
  // V145 PIN #2: se retira el muro alto junto a la escalera del frente (se reemplaza por uno bajo con baranda en entorno_v145.js)
  R('muro_escalera_frente', 'M_PorticoSand', [38.49, 40.61, 14.69, 14.93, -1.66, 0.86]);
    R('tabique_huerfano_A', 'M_InteriorWall', [19.95, 20.35, 8.40, 8.52, 5.0, 46.5]);
  R('tabique_huerfano_B', 'M_InteriorWall', [8.70, 9.20, 8.40, 8.52, 5.0, 46.5]);
  const rr = retirarTriangulos(torre, reglas);
  Object.assign(informe, { retirados: Object.fromEntries(Object.entries(rr).filter(([, v]) => v.n).map(([k, v]) => [k, v.n])) });
  informe.sinCoincidencia = Object.entries(rr).filter(([, v]) => !v.n).map(([k]) => k).filter((k) => !k.startsWith('bal_') && !k.startsWith('pi_'));
  informe.sinCoincidenciaBalcon = Object.entries(rr).filter(([k, v]) => !v.n && k.startsWith('bal_')).length;
  informe.sinCoincidenciaInterior = Object.entries(rr).filter(([k, v]) => !v.n && k.startsWith('pi_')).length;

  const puertas = [];
  const add = (o) => { grupo.add(o); return o; };
  // V137: las hojas animadas NO entran al mundo de colision (se movian en pantalla pero seguian bloqueando cerradas);
  // cada puerta aporta un bloqueo rectangular que se desactiva cuando esta abierta.
  const bloqueos = [];
  const sinCol = (o) => { o.traverse((n) => { if (n.isMesh) n.userData.sinColision = true; }); return o; };
  const bloq = (pu, x0, x1, y0, y1, z0, umbral) => { bloqueos.push({ x0, x1, z0: -y1, z1: -y0, yMin: z0 - 0.6, yMax: z0 + 1.2, activo: () => pu.amt < umbral }); };

  // --- interiores batientes
  for (const it of interior) {
    if (!rr[it.tag].n) continue;
    const { d, z0, L } = it, [ax, ay] = d.p0;
    const dx = d.p1[0] - ax, dy = d.p1[1] - ay, th = Math.atan2(dy, dx), len = L - 0.05, h = d.h - 0.08;
    const piv = new THREE.Group(); piv.position.copy(c2g(ax, ay, z0 + 0.04));
    const g = new THREE.BoxGeometry(len, h, 0.044); g.translate(len / 2, h / 2, 0);
    const m = new THREE.Mesh(g, it.mat || MAT_PUERTA); m.castShadow = true; m.receiveShadow = true; piv.add(m);
    add(piv);
    const pu = new PuertaBatiente(piv, th, (ax + d.p1[0]) / 2, (ay + d.p1[1]) / 2, z0);
    pu.px = ax; pu.py = ay; puertas.push(pu);
    sinCol(piv); bloq(pu, Math.min(ax, d.p1[0]) - 0.07, Math.max(ax, d.p1[0]) + 0.07, Math.min(ay, d.p1[1]) - 0.07, Math.max(ay, d.p1[1]) + 0.07, z0, 0.5);
  }

  // --- corredizas de balcón
  for (const b of bal) {
    const a = rr[b.base + '_a'].n, bb = rr[b.base + '_b'].n; if (!a || !bb) continue;
    const mG = rr[b.base + '_a'].material, z1 = b.z0 + 0.05, z2 = b.z0 + 2.37;
    const hojaA = cajaCanon(b.sx0 + 0.04, b.mid + 0.04, b.yg - 0.06, b.yg - 0.02, z1, z2, mG);
    const hojaB = cajaCanon(b.mid - 0.04, b.sx1 - 0.04, b.yg - 0.01, b.yg + 0.02, z1, z2, mG);
    add(hojaA); add(hojaB);
    const dist = (b.sx1 - b.sx0) / 2 - 0.01;
    const pu = new PuertaCorrediza([{ obj: hojaB, base: hojaB.position.clone(), dir: new THREE.Vector3(-1, 0, 0), dist }], b.mid, b.yg, b.z0, 1.9, 1.5);
    pu.balcon = true; puertas.push(pu);
    sinCol(hojaB); bloq(pu, b.mid - 0.04, b.sx1 - 0.04, b.yg - 0.08, b.yg + 0.08, b.z0, 0.5);
  }

  // --- portones
  for (const { p, xm } of porto) {
    const r = rr['pt_' + p.id]; if (!r.n) continue;
    const g = new THREE.Group(); g.position.copy(c2g(xm, (p.y0 + p.y1) / 2, p.z1 - 0.03));
    const dz = (p.z1 - 0.03);
    const rel = (y0, y1, z0, z1, x = 0.03, mt = r.material) => { const m = cajaCanon(xm - x, xm + x, y0, y1, z0, z1, mt); m.position.sub(g.position); g.add(m); };
    for (const zr of [p.z0 + 0.05, p.z1 - 0.10, (p.z0 + p.z1) / 2 - 0.03]) rel(p.y0 + 0.04, p.y1 - 0.04, zr, zr + 0.07);
    const nb = Math.max(6, Math.round((p.y1 - p.y0 - 0.08) / 0.13));
    for (let k = 0; k <= nb; k++) { const yb = p.y0 + 0.04 + ((p.y1 - p.y0 - 0.08) * k) / nb; rel(yb - 0.014, yb + 0.014, p.z0 + 0.05, p.z1 - 0.03, 0.018); }
    add(g);
    const pu = new Porton(g, xm, (p.y0 + p.y1) / 2, p.z0, 6.0, 3.2); pu.vel = 0.55; puertas.push(pu);
    sinCol(g); bloq(pu, xm - 0.06, xm + 0.06, p.y0, p.y1, p.z0, 0.85);
  }

  // --- hall: puerta doble corrediza + puerta de servicio
  if (rr.hall_vidrio.n) {
    const mV = rr.hall_vidrio.material, x0 = vp.x0, x1 = vp.x1, zb = 0.04, zt = 2.72;
    add(cajaCanon(x0, x1, yi0, ydL, zb, zt, mV)); add(cajaCanon(x0, x1, ydR, yi1, zb, zt, mV));
    const hoja = (y0, y1, dir) => {
      const gr = new THREE.Group(); gr.position.copy(c2g(0, (y0 + y1) / 2, 0));
      const loc = (a, b, c, d, e, f, mt) => { const m = cajaCanon(a, b, c, d, e, f, mt); m.position.sub(gr.position); gr.add(m); };
      loc(x0, x1, y0 + 0.045, y1 - 0.045, zb + 0.13, zt - 0.08, mV);
      loc(x0 - 0.04, x1 + 0.04, y0 + 0.04, y1 - 0.04, 0.05, 0.13, MAT_ALU); loc(x0 - 0.04, x1 + 0.04, y0 + 0.04, y1 - 0.04, 2.58, 2.66, MAT_ALU);
      loc(x0 - 0.04, x1 + 0.04, y0 + 0.04, y0 + 0.09, 0.05, 2.66, MAT_ALU); loc(x0 - 0.04, x1 + 0.04, y1 - 0.09, y1 - 0.04, 0.05, 2.66, MAT_ALU);
      const ym = dir > 0 ? y0 + 0.14 : y1 - 0.14; loc(x0 - 0.09, x1 + 0.09, ym - 0.02, ym + 0.02, 0.86, 1.86, MAT_ACERO);
      add(gr); sinCol(gr);
      return { obj: gr, base: gr.position.clone(), dir: new THREE.Vector3(0, 0, -dir), dist: pw - 0.04, sacar: 0.07 };
    };
    // hoja izquierda (y chica) se desliza hacia −Y; la derecha hacia +Y
    const pu = new PuertaCorrediza([hoja(ydL, ydM, -1), hoja(ydM, ydR, +1)], (x0 + x1) / 2, ydM, 0, 3.6, 1.2); pu.vel = 1.1; puertas.push(pu);
    bloq(pu, x0 - 0.12, x1 + 0.12, ydL, ydR, 0, 0.7);
  }
  if (rr.serv_vidrio.n) {
    const mV = rr.serv_vidrio.material, x0 = vs.x0, x1 = vs.x1, zb = 0.04, zt = vs.z1;
    const [d0, d1] = vs.doors_y;
    add(cajaCanon(x0, x1, vs.y0, d0, zb, zt, mV)); add(cajaCanon(x0, x1, d1, vs.y1, zb, zt, mV));
    const gr = new THREE.Group(); gr.position.copy(c2g(0, (d0 + d1) / 2, 0));
    const loc = (a, b, c, d, e, f, mt) => { const m = cajaCanon(a, b, c, d, e, f, mt); m.position.sub(gr.position); gr.add(m); };
    loc(x0, x1, d0 + 0.02, d1 - 0.02, zb + 0.08, zt - 0.06, mV);
    loc(x0 - 0.03, x1 + 0.03, d0, d1, zb, zb + 0.08, MAT_ALU); loc(x0 - 0.03, x1 + 0.03, d0, d1, zt - 0.06, zt, MAT_ALU);
    loc(x0 - 0.03, x1 + 0.03, d0, d0 + 0.05, zb, zt, MAT_ALU); loc(x0 - 0.03, x1 + 0.03, d1 - 0.05, d1, zb, zt, MAT_ALU);
    loc(x0 - 0.07, x1 + 0.07, dym - 0.02, dym + 0.02, 0.90, 1.75, MAT_ACERO);
    add(gr); sinCol(gr);
    const pu = new PuertaCorrediza([{ obj: gr, base: gr.position.clone(), dir: new THREE.Vector3(0, 0, 1), dist: (d1 - d0) - 0.02, sacar: 0.07 }], (x0 + x1) / 2, dym, 0, 2.6, 1.2);
    pu.vel = 1.1; puertas.push(pu);
    bloq(pu, x0 - 0.12, x1 + 0.12, d0, d1, 0, 0.7);
  }

  // --- V137: puerta peatonal del frente, dos hojas corredizas de vidrio
  if (rr.ped_L.n && rr.ped_R.n) {
    const mG = rr.ped_L.material, X0 = 38.47, X1 = 38.53;
    const hojaPed = (y0, y1, dir) => {
      const gr = new THREE.Group(); gr.position.copy(c2g(0, (y0 + y1) / 2, 0));
      const loc = (a0, a1, c0, c1, e0, e1, mt) => { const m = cajaCanon(a0, a1, c0, c1, e0, e1, mt); m.position.sub(gr.position); gr.add(m); };
    loc(X0, X1, y0 + 0.01, y1 - 0.01, -0.02, 2.57, mG);
      loc(X0 - 0.03, X1 + 0.03, y0, y1, -0.05, 0.0, MAT_ALU); loc(X0 - 0.03, X1 + 0.03, y0, y1, 2.57, 2.61, MAT_ALU);
      loc(X0 - 0.03, X1 + 0.03, y0, y0 + 0.04, -0.05, 2.61, MAT_ALU); loc(X0 - 0.03, X1 + 0.03, y1 - 0.04, y1, -0.05, 2.61, MAT_ALU);
      const ym = dir < 0 ? y1 - 0.12 : y0 + 0.12; loc(X0 - 0.08, X1 + 0.08, ym - 0.02, ym + 0.02, 0.85, 1.80, MAT_ACERO);
      add(gr); sinCol(gr);
      return { obj: gr, base: gr.position.clone(), dir: new THREE.Vector3(0, 0, -dir), dist: 0.72, sacar: 0.07 };
    };
    const pu = new PuertaCorrediza([hojaPed(12.12, 12.86, -1), hojaPed(12.89, 13.63, +1)], 38.5, 12.9, 0, 3.4, 1.2); pu.vel = 1.2; puertas.push(pu);
    bloq(pu, 38.38, 38.62, 12.12, 13.68, 0, 0.7);
  }

  // --- cortes de núcleos (devuelve descripciones para el módulo de ascensores)
  const nuevas = [];
  for (const c of cortes) {
    const r = rr[c.tag];
    if (!r.n) { informe['corteSinCoincidencia_' + c.tag] = true; continue; }
    const dw = 1.0, t = 0.22, mHA = r.material || MAT_HA;
    if (c.cara === 'W' || c.cara === 'E') {
      const amy = (c.cy0 + c.cy1) / 2, xa = c.cara === 'W' ? c.cx0 : c.cx1 - t, xb = c.cara === 'W' ? c.cx0 + t : c.cx1;
      add(cajaCanon(xa, xb, c.cy0, amy - dw / 2, c.zLo, c.zHi, mHA)); add(cajaCanon(xa, xb, amy + dw / 2, c.cy1, c.zLo, c.zHi, mHA));
      add(cajaCanon(xa, xb, amy - dw / 2, amy + dw / 2, c.zLo + 2.22, c.zHi, mHA));
      nuevas.push({ ...c, dw, am: amy, plane: c.cara === 'W' ? c.cx0 + 0.10 : c.cx1 - 0.10, outer: c.cara === 'W' ? c.cx0 : c.cx1 });
      continue;
    }
    const am = (c.cx0 + c.cx1) / 2;
    const y0 = c.cara === 'N' ? c.cy1 - t : c.cy0, y1 = c.cara === 'N' ? c.cy1 : c.cy0 + t;
    add(cajaCanon(c.cx0, am - dw / 2, y0, y1, c.zLo, c.zHi, mHA)); add(cajaCanon(am + dw / 2, c.cx1, y0, y1, c.zLo, c.zHi, mHA));
    add(cajaCanon(am - dw / 2, am + dw / 2, y0, y1, c.zLo + 2.22, c.zHi, mHA));
    nuevas.push({ ...c, dw, am, plane: c.cara === 'N' ? c.cy1 - 0.10 : c.cy0 + 0.10, outer: c.cara === 'N' ? c.cy1 : c.cy0 });
  }

  scene.add(grupo);
  return {
    grupo, puertas, informe, nuevasAperturas: nuevas, mats, bloqueos,
    tick(dt, W) { let mov = false; for (const p of puertas) { p.tick(dt, W); mov = mov || p.movida; } return mov; },
  };
}


