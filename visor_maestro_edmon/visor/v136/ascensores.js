// Ascensores V150: paradas reales en todos los niveles, B llega directo al Hall de Entrada PB (cara Este) + Cochera (cara Norte),
// A llega al Hall PB (cara Este), SS (Este), EP/P1 (Sur) y P2..P13 (Este frente Depto A).
// Clima Open-Meteo no bloqueante, teclado sin secuestro de WASD/Flechas y umbrales amplios sin caídas.
import * as THREE from 'three';
import { cajaCanon, materialesPorNombre, retirarTriangulos } from './puertas.js';
import { consolidarGrupo } from './lote.js';

const ascLabel = (lv) => (lv === 'P14' ? 'T' : (lv[0] === 'P' && lv !== 'PB' ? lv.slice(1) : lv));
const wmoText = (c) => {
  if (c === 0) return 'Despejado'; if (c <= 2) return 'Poco nublado'; if (c === 3) return 'Nublado';
  if (c === 45 || c === 48) return 'Niebla'; if (c >= 51 && c <= 57) return 'Llovizna';
  if (c >= 61 && c <= 67) return 'Lluvia'; if (c >= 80 && c <= 82) return 'Chubascos'; if (c >= 95) return 'Tormenta';
  return 'Variable';
};
const etiqueta = (eid, s) => {
  if (s.key === 'PBN') return eid === 'B' ? 'PB · Cochera' : 'PB · Hall de entrada';
  if (s.level === 'PB') return 'PB · Hall de entrada';
  if (s.level === 'SS') return 'SS · Subsuelo'; if (s.level === 'EP') return 'EP · Entrepiso';
  if (s.level === 'P1') return 'P1 · 2° Piso'; if (s.level === 'P14') return 'T · Terraza';
  return s.level;
};
function canvasTex(w, h) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false;
  return { c, g: c.getContext('2d'), t };
}
function flecha(g, cx, cy, s, up, lit) {
  g.fillStyle = lit ? '#ffb02e' : '#3a2a10'; g.beginPath();
  if (up) { g.moveTo(cx, cy - s); g.lineTo(cx + s, cy + s); g.lineTo(cx - s, cy + s); } else { g.moveTo(cx, cy + s); g.lineTo(cx + s, cy - s); g.lineTo(cx - s, cy - s); }
  g.closePath(); g.fill();
}

export function crearAscensores(api) {
  const { scene, statusEl } = api;
  const ASC = { el: {}, demo: false, wx: null, ready: false, allBound: false, bloqueos: [], movida: false, popupEid: null };

  // Clima en segundo plano con timeout de 4 s (JAMAS bloquea el arranque del visor)
  function cargarClimaBackground() {
    const ctrl = typeof AbortController !== 'undefined' ? new AbortController() : null;
    const tid = ctrl ? setTimeout(() => ctrl.abort(), 4000) : null;
    fetch(
      'https://api.open-meteo.com/v1/forecast?latitude=-27.3535&longitude=-55.894&current=temperature_2m,weather_code&daily=weather_code,temperature_2m_max,temperature_2m_min&timezone=America%2FArgentina%2FBuenos_Aires&forecast_days=3',
      ctrl ? { signal: ctrl.signal } : undefined,
    )
      .then((r) => (r.ok ? r.json() : null))
      .then((j) => {
        if (!j || !j.current) return;
        ASC.wx = {
          t: Math.round(j.current.temperature_2m),
          txt: wmoText(j.current.weather_code),
          tmax: Math.round(j.daily.temperature_2m_max[1]),
          tmin: Math.round(j.daily.temperature_2m_min[1]),
          ftxt: wmoText(j.daily.weather_code[1]),
        };
        for (const E of Object.values(ASC.el)) dibujarCabina(E);
      })
      .catch(() => { ASC.wx = null; })
      .finally(() => { if (tid) clearTimeout(tid); });
  }

  function dibujarPiso(E) {
    const { g, c, t } = E.tL; const s = E.state;
    g.fillStyle = '#04070b'; g.fillRect(0, 0, c.width, c.height);
    g.fillStyle = '#ffb02e'; g.font = 'bold 96px Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(ascLabel(E.curLevel), c.width * 0.40, c.height * 0.54);
    flecha(g, c.width * 0.78, c.height * 0.28, 22, true, s.dir > 0); flecha(g, c.width * 0.78, c.height * 0.74, 22, false, s.dir < 0);
    t.needsUpdate = true;
  }
  function dibujarCabina(E) {
    if (!E.tC) return;
    const { g, c, t } = E.tC; const s = E.state, wx = ASC.wx;
    g.fillStyle = '#04070b'; g.fillRect(0, 0, c.width, c.height);
    g.textAlign = 'left'; g.textBaseline = 'middle';
    g.fillStyle = '#ffb02e'; g.font = 'bold 150px Arial, sans-serif'; g.fillText(ascLabel(E.curLevel), 24, 110);
    flecha(g, 300, 62, 26, true, s.dir > 0); flecha(g, 300, 158, 26, false, s.dir < 0);
    const hh = new Intl.DateTimeFormat('es-AR', { hour: '2-digit', minute: '2-digit', timeZone: 'America/Argentina/Buenos_Aires', hour12: false }).format(new Date());
    g.fillStyle = '#9fe8ff'; g.font = 'bold 76px Arial, sans-serif'; g.textAlign = 'right'; g.fillText(hh, c.width - 22, 62);
    g.textAlign = 'left'; g.fillStyle = '#ffffff'; g.font = 'bold 44px Arial, sans-serif';
    g.fillText(wx ? `${wx.t}°C · ${wx.txt}` : 'Posadas · 24°C', 24, 232);
    g.fillStyle = '#9fe8ff'; g.font = '34px Arial, sans-serif';
    g.fillText(wx ? `Mañana ${wx.tmin}°/${wx.tmax}° · ${wx.ftxt}` : 'Costanera · Río Paraná', 24, 292);
    g.fillStyle = '#6b7885'; g.font = '28px Arial, sans-serif'; g.fillText('Torre Edmón · Posadas', 24, 352);
    t.needsUpdate = true;
  }

  // ------------------------------------------------------------------ construcción de elementos nuevos
  const lateral = (c) => c === 'W' || c === 'E';
  function hojaPiso(nombre, a, z0, planeCanon, mat, cara) {
    const lat = lateral(cara);
    const m = new THREE.Mesh(new THREE.BoxGeometry(lat ? 0.06 : 0.48, 2.14, lat ? 0.48 : 0.06), mat);
    if (lat) m.position.set(planeCanon, z0 + 1.07, -a); else m.position.set(a, z0 + 1.07, -planeCanon);
    m.name = nombre; m.castShadow = true; return m;
  }
  function pantallaPared(px, py, zc, w, h, cara, mat) {
    const g = new THREE.PlaneGeometry(w, h), uv = g.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i));
    const m = new THREE.Mesh(g, mat);
    m.position.set(px, zc, -py); m.rotation.y = cara === 'N' ? Math.PI : cara === 'W' ? -Math.PI / 2 : cara === 'E' ? Math.PI / 2 : 0; return m;
  }
  function decorarPuertaPiso(grupo, d, mats, dispMat) {
    const { am, plane, outer, cara, zLo, dw } = d, sg = (cara === 'N' || cara === 'E') ? 1 : -1, A = mats.M_AluarA40Black, lat = lateral(cara);
    const P = (a0, a1, p0, p1, za, zb, mt) => grupo.add(lat ? cajaCanon(Math.min(p0, p1), Math.max(p0, p1), a0, a1, za, zb, mt) : cajaCanon(a0, a1, Math.min(p0, p1), Math.max(p0, p1), za, zb, mt));
    P(am - dw * 0.53, am - dw * 0.48, plane - 0.06, plane + 0.06, zLo + 0.02, zLo + 2.22, A);
    P(am + dw * 0.48, am + dw * 0.53, plane - 0.06, plane + 0.06, zLo + 0.02, zLo + 2.22, A);
    P(am - dw * 0.53, am + dw * 0.53, plane - 0.06, plane + 0.06, zLo + 2.16, zLo + 2.22, A);
    P(am - dw * 0.53, am + dw * 0.53, plane - 0.06, plane + 0.06, zLo, zLo + 0.03, A);
    P(am - 0.36, am + 0.36, outer, outer + 0.05 * sg, zLo + 2.30, zLo + 2.58, A);
    if (dispMat) grupo.add(lat ? pantallaPared(outer + 0.052 * sg, am, zLo + 2.44, 0.64, 0.22, cara, dispMat) : pantallaPared(am, outer + 0.052 * sg, zLo + 2.44, 0.64, 0.22, cara, dispMat));
    P(am + dw * 0.62, am + dw * 0.80, outer, outer + 0.03 * sg, zLo + 0.95, zLo + 1.38, mats.M_SteelAppliance);
    P(am + dw * 0.67, am + dw * 0.75, outer + 0.03 * sg, outer + 0.045 * sg, zLo + 1.20, zLo + 1.28, mats.M_ParkLampWarm || A);
    P(am + dw * 0.67, am + dw * 0.75, outer + 0.03 * sg, outer + 0.045 * sg, zLo + 1.04, zLo + 1.12, mats.M_ParkLampWarm || A);
  }

  /** Cabina B con segunda puerta (cara Norte): quita pared Norte, agrega marco y mueve pantalla arriba en pared Oeste sólida (sin solapar botonera). */
  function cabinaDoble(cab, mats, centro, dispName) {
    const reglas = [];
    const L = (tag, mat, caja, pred) => reglas.push({ tag, mat, caja, pred });
    L('fondo', 'M_WalnutWood', [-0.8, 0.8, 0.70, 0.76, -0.01, 2.3], (v) => v[1] >= 0.715 && v[4] >= 0.715 && v[7] >= 0.715 && (Math.abs(v[0] - v[3]) + Math.abs(v[0] - v[6])) > 0.5);
    L('espejo', 'M_GymMirror', [-0.8, 0.8, 0.5, 0.8, 0, 2.3]);
    L('marcoLed', 'M_LedPanel', [-0.8, 0.8, 0.5, 0.8, 0, 2.3]);
    L('pantalla', dispName || 'M_CabDisplayB', [-0.8, 0.8, 0.5, 0.8, 0, 2.3]);
    L('pasamanos', 'M_SteelAppliance', [-0.8, 0.8, 0.6, 0.8, 0.7, 1.5], (v) => v[1] >= 0.66 && v[4] >= 0.66 && v[7] >= 0.66);
    const r = retirarTriangulos(cab, reglas);
    const mw = r.fondo.material || mats.M_WalnutWood;
    const W = new THREE.Group(); W.name = 'CAB_B_trasera'; cab.add(W);
    const bx = (x0, x1, y0, y1, z0, z1, mt) => { const m = cajaCanon(x0, x1, y0, y1, z0, z1, mt); W.add(m); return m; };
    bx(-0.70, -0.50, 0.72, 0.75, 0, 2.2, mw); bx(0.50, 0.70, 0.72, 0.75, 0, 2.2, mw); bx(-0.70, 0.70, 0.72, 0.75, 2.05, 2.2, mw);
    bx(-0.53, -0.50, 0.69, 0.75, 0, 2.05, mats.M_AluarA40Black); bx(0.50, 0.53, 0.69, 0.75, 0, 2.05, mats.M_AluarA40Black);
    // Pantalla LED montada en zona superior de pared Oeste sólida (y = 1.44..2.02, cero colisión con botonera 0.78..1.30)
    const g = new THREE.PlaneGeometry(0.68, 0.56), uv = g.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i));
    const disp = new THREE.Mesh(g, r.pantalla.material || mats[dispName || 'M_CabDisplayB']); disp.rotation.y = Math.PI / 2; disp.position.set(-0.658, 1.74, 0.0); W.add(disp);
    const mf = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.62, 0.74), mats.M_LedPanel || mats.M_SteelAppliance); mf.position.set(-0.665, 1.74, 0.0); W.add(mf);
    return r;
  }

  /** Cabina con puerta lateral (Este): retira pared Este, rehace jambas y dintel, y mueve botonera limpia a la pared Oeste sólida (y = 0.78..1.30). */
  function cabinaLateral(cab, mats, sx, mover) {
    const reglas = [], L = (tag, mat, caja, pred) => reglas.push({ tag, mat, caja, pred });
    const lim = 0.665;
    L('lat', 'M_WalnutWood', sx < 0 ? [-0.72, -0.60, -0.76, 0.76, -0.01, 2.3] : [0.60, 0.72, -0.76, 0.76, -0.01, 2.3], (v) => {
      const xs = [v[0], v[3], v[6]], ys = [v[1], v[4], v[7]];
      if (!xs.every((x) => (sx < 0 ? x <= -lim : x >= lim))) return false;
      const xsp = Math.max(...xs) - Math.min(...xs), ysp = Math.max(...ys) - Math.min(...ys);
      return ysp > 1.0 || xsp > 0.02;
    });
    if (mover) {
      // V150: retirar caja COP completa (CAB_B_e0cece Z=0.80..1.456), botón rojo y luces en cara Este + cualquier pasamanos que cruce la nueva puerta Este
      L('panel', 'M_SteelAppliance', [0.60, 0.72, -0.70, 0.70, 0.75, 1.52]);
      L('rojo', 'M_FireRed', [0.60, 0.72, -0.68, -0.18, 0.76, 1.52]);
      L('lamp', 'M_ParkLampWarm', [0.60, 0.72, -0.70, 0.70, 0.76, 1.52]);
    }
    const r = retirarTriangulos(cab, reglas);
    const mw = r.lat.material || mats.M_WalnutWood, al = mats.M_AluarA40Black;
    const G = new THREE.Group(); G.name = 'CAB_lateral'; cab.add(G);
    const x0 = sx < 0 ? -0.70 : 0.67, x1 = x0 + 0.03;
    const bx = (xa, xb, ya, yb, za, zb, mt) => { const m = cajaCanon(xa, xb, ya, yb, za, zb, mt); G.add(m); return m; };
    bx(x0, x1, -0.75, -0.50, 0, 2.2, mw); bx(x0, x1, 0.50, 0.75, 0, 2.2, mw); bx(x0, x1, -0.75, 0.75, 2.05, 2.2, mw);
    const fx0 = sx < 0 ? -0.70 : 0.64, fx1 = fx0 + 0.06;
    bx(fx0, fx1, -0.53, -0.50, 0, 2.05, al); bx(fx0, fx1, 0.50, 0.53, 0, 2.05, al); bx(fx0, fx1, -0.53, 0.53, 2.02, 2.05, al);
    if (mover) {
      // Botonera en pared Oeste sólida, por debajo de la pantalla LED (y = 0.78..1.30)
      bx(-0.668, -0.654, -0.58, -0.24, 0.78, 1.30, mats.M_SteelAppliance);
      for (let i = 0; i < 3; i++) bx(-0.654, -0.648, -0.52 + i * 0.11, -0.46 + i * 0.11, 0.88 + (i % 2) * 0.18, 0.94 + (i % 2) * 0.18, mats.M_ParkLampWarm || al);
    }
    return r;
  }

  // ------------------------------------------------------------------ inicialización (síncrona, sin esperar API externa)
  async function iniciar(man, ascRoot, parches, torreMats) {
    const byName = {}; ascRoot.traverse((n) => { if (n.name) byName[n.name] = n; });
    const mats = { ...materialesPorNombre(ascRoot), ...torreMats };
    const decor = new THREE.Group(); decor.name = 'Ascensores_extras_V136'; scene.add(decor);
    const decorEstatico = new THREE.Group(); decorEstatico.name = 'Ascensores_decor_estatico'; decor.add(decorEstatico);
    cargarClimaBackground();
    const nucleoDe = { A: 'ascensor_a', B: 'ascensor_b', S: 'ascensor_servicio' };
    const nuevas = (parches && parches.nuevasAperturas) || [];
    for (const [eid, M] of Object.entries(man.elevators)) {
      const extrasE = nuevas.filter((q) => q.eid === eid), claves = new Set(extrasE.map((q) => q.key));
      const stops = M.stops.map((s) => ({ key: s.level, level: s.level, z: s.z, face: M.face })).filter((s) => !claves.has(s.key));
      const E = { eid, man: M, stops, stopByKey: {}, state: { z: 0, target: null, targetKey: null, phase: 'idle', door: 0, dir: 0, dwell: 3 + Math.random() * 4, queue: [], openKey: null }, landing: {}, curKey: 'PB', curLevel: 'PB', key: '', occupied: false };
      for (const n of extrasE) {
        const lv = n.key === 'PBN' ? 'PB' : n.key;
        stops.push({ key: n.key, level: lv, z: n.zLo, face: n.cara, extra: n });
      }
      stops.sort((a, b) => a.z - b.z || (a.key === 'PBN') - (b.key === 'PBN'));
      for (const s of stops) E.stopByKey[s.key] = s;
      E.curKey = stops.find((s) => s.key === 'PB') ? 'PB' : stops[0].key; E.curLevel = E.stopByKey[E.curKey].level;
      E.state.z = E.stopByKey[E.curKey].z;
      // Retirar hojas Sur horneadas en niveles donde la puerta pasó a cara Este
      for (const q of extrasE) { for (const sfx of ['L', 'R']) { const h = byName[`LD_${eid}_${q.key}_${sfx}`]; if (h) h.visible = false; } }
      const cab = byName[M.cab]; E.cab = cab; E.cabBaseY = cab.position.y;
      E.cabLeaves = M.cabLeaves.map((n) => byName[n]); E.cabLeavesBase = E.cabLeaves.map((n) => n.position.clone());
      E.slideL = new THREE.Vector3(...M.slide.L); E.slideR = new THREE.Vector3(...M.slide.R);
      const dispMat = mats[M.dispMat];
      for (const s of stops) {
        if (!s.extra) {
          const L = byName[`LD_${eid}_${s.level}_L`], R = byName[`LD_${eid}_${s.level}_R`];
          if (L && R) E.landing[s.key] = { L, R, bL: L.position.clone(), bR: R.position.clone(), sL: E.slideL, sR: E.slideR, face: M.face };
        } else {
          const n = s.extra, steel = mats.M_SteelAppliance;
          const L = hojaPiso(`LD_${eid}_${s.key}_L`, n.am - n.dw * 0.245, n.zLo, n.plane, steel, n.cara), R = hojaPiso(`LD_${eid}_${s.key}_R`, n.am + n.dw * 0.245, n.zLo, n.plane, steel, n.cara);
          decor.add(L, R); decorarPuertaPiso(decorEstatico, n, mats, dispMat);
          const lat = lateral(n.cara);
          E.landing[s.key] = { L, R, bL: L.position.clone(), bR: R.position.clone(), sL: lat ? new THREE.Vector3(0, 0, 1) : new THREE.Vector3(-1, 0, 0), sR: lat ? new THREE.Vector3(0, 0, -1) : new THREE.Vector3(1, 0, 0), face: n.cara };
        }
      }
      // Puertas laterales de cabina (A y B solo abren lado Este 'E' además de Sur/Norte -> pared Oeste siempre sólida!)
      const carasLat = [...new Set(extrasE.filter((q) => lateral(q.cara)).map((q) => q.cara))];
      E.lados = {}; E.ladoCaras = carasLat; E.ladoCara = carasLat[0] || null;
      for (const cara of carasLat) {
        const c = M.cabCenterGltf, sx = cara === 'W' ? -1 : 1;
        cabinaLateral(cab, mats, sx, sx > 0);
        const steel = mats.M_SteelAppliance;
        const mk = (n, sz) => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.05, 2.12, 0.48), steel); m.position.set(c[0] + sx * 0.685, 1.06, c[2] + sz * M.dw * 0.245); m.name = n; m.castShadow = true; decor.add(m); return m; };
        const hojas = [mk(`CD_${eid}3${cara}_L`, 1), mk(`CD_${eid}3${cara}_R`, -1)];
        E.lados[cara] = { hojas, base: hojas.map((m) => m.position.clone()), sL: new THREE.Vector3(0, 0, 1), sR: new THREE.Vector3(0, 0, -1) };
      }
      if (E.stopByKey.PBN) {
        const c = M.cabCenterGltf; E.back = true;
        cabinaDoble(cab, mats, c, M.cabDispMat);
        const steel = mats.M_SteelAppliance;
        const mk = (n, sx) => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.48, 2.12, 0.05), steel); m.position.set(c[0] + sx * M.dw * 0.245, 1.06, c[2] - 0.70); m.name = n; m.castShadow = true; decor.add(m); return m; };
        E.cabLeaves2 = [mk(`CD_${eid}2_L`, -1), mk(`CD_${eid}2_R`, 1)]; E.cabLeaves2Base = E.cabLeaves2.map((m) => m.position.clone());
        E.cabLeaves2.forEach((m) => { m.userData.baseY = m.position.y; });
      }
      E.tL = canvasTex(384, 132); if (M.hasCabDisplay) E.tC = canvasTex(448, 400);
      // Consolidar marcos estáticos añadidos dentro de cada cabina
      const cabLat = cab.getObjectByName('CAB_lateral'); if (cabLat) consolidarGrupo(cabLat);
      const cabBack = cab.getObjectByName('CAB_B_trasera'); if (cabBack) consolidarGrupo(cabBack);
      ASC.el[eid] = E; dibujarPiso(E); dibujarCabina(E);
    }
    // Consolidar las ~144 piezas estáticas de marcos/displays/botoneras de piso en ~4 draw calls
    consolidarGrupo(decorEstatico);

    // Landings: geometría de proximidad y bloqueos de seguridad en puertas cerradas
    const nuc = api.datos.nucleos;
    for (const E of Object.values(ASC.el)) {
      const core = nuc[nucleoDe[E.eid]], c = E.man.cabCenterGltf;
      E.cx = c[0]; E.cz = c[2];
      for (const s of E.stops) {
        const ld = E.landing[s.key]; if (!ld) continue;
        const face = s.face, dw = s.extra ? s.extra.dw : E.man.dw;
        let rec;
        if (face === 'S') { const am = (core.x[0] + core.x[1]) / 2; rec = { key: s.key, z: s.z, px: am, py: core.y[0], cx: am, cy: core.y[0] - 0.9, ex: [am - dw / 2 - 0.06, am + dw / 2 + 0.06, -(core.y[0] + 0.24), -core.y[0] + 0.04] }; }
        else if (face === 'N') { const am = (core.x[0] + core.x[1]) / 2; rec = { key: s.key, z: s.z, px: am, py: core.y[1], cx: am, cy: core.y[1] + 0.9, ex: [am - dw / 2 - 0.06, am + dw / 2 + 0.06, -core.y[1] - 0.04, -(core.y[1] - 0.24)] }; }
        else if (face === 'W') { const am = (core.y[0] + core.y[1]) / 2; rec = { key: s.key, z: s.z, px: core.x[0], py: am, cx: core.x[0] - 0.9, cy: am, ex: [core.x[0] - 0.04, core.x[0] + 0.24, -(am + dw / 2 + 0.06), -(am - dw / 2 - 0.06)] }; }
        else { const am = (core.y[0] + core.y[1]) / 2; rec = { key: s.key, z: s.z, px: core.x[1], py: am, cx: core.x[1] + 0.9, cy: am, ex: [core.x[1] - 0.24, core.x[1] + 0.04, -(am + dw / 2 + 0.06), -(am - dw / 2 - 0.06)] }; }
        E.landing[s.key].rec = rec;
        ASC.bloqueos.push({ x0: rec.ex[0], x1: rec.ex[1], z0: rec.ex[2], z1: rec.ex[3], yMin: s.z - 0.6, yMax: s.z + 2.6, activo: () => !(E.state.openKey === s.key && E.state.door > 0.45) });
      }
    }
    ASC.ready = true; construirPopup();
  }

  function enlazarPantallas() {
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

  function ir(eid, key) {
    const E = ASC.el[eid]; if (!E || !E.stopByKey[key]) return;
    if (!E.state.queue.includes(key)) E.state.queue.push(key);
  }

  function aplicarPuertas(E) {
    const s = E.state, d = s.door, D = E.man.dist;
    for (const [key, ld] of Object.entries(E.landing)) {
      const open = key === s.openKey ? d : 0;
      ld.L.position.copy(ld.bL).addScaledVector(ld.sL, D * open); ld.R.position.copy(ld.bR).addScaledVector(ld.sR, D * open);
    }
    const sk = s.openKey && E.stopByKey[s.openKey], cf = sk ? sk.face : null;
    const frente = s.openKey && s.openKey !== 'PBN' && cf === 'S' ? d : 0, atras = s.openKey === 'PBN' ? d : 0;
    const f = (L, base, dd) => {
      L[0].position.copy(base[0]).addScaledVector(E.slideL, D * dd); L[1].position.copy(base[1]).addScaledVector(E.slideR, D * dd);
      L[0].position.y = base[0].y + s.z; L[1].position.y = base[1].y + s.z;
    };
    f(E.cabLeaves, E.cabLeavesBase, frente);
    if (E.cabLeaves2) f(E.cabLeaves2, E.cabLeaves2Base, atras);
    if (E.lados) for (const [cara, Ld] of Object.entries(E.lados)) {
      const dd = cf === cara ? d : 0;
      Ld.hojas[0].position.copy(Ld.base[0]).addScaledVector(Ld.sL, D * dd); Ld.hojas[1].position.copy(Ld.base[1]).addScaledVector(Ld.sR, D * dd);
      Ld.hojas.forEach((m, i) => { m.position.y = Ld.base[i].y + s.z; });
    }
  }

  function paso(E, dt) {
    const s = E.state, st = E.stopByKey;
    if (s.phase === 'idle') {
      if (!s.queue.length && ASC.demo && !api.caminando() && !E.occupied) {
        s.dwell -= dt;
        if (s.dwell <= 0) { const cand = E.stops.filter((x) => x.key !== E.curKey); ir(E.eid, cand[Math.floor(Math.random() * cand.length)].key); s.dwell = 6 + Math.random() * 6; }
      }
      if (s.queue.length) {
        const key = s.queue[0], tz = st[key].z;
        // Si ya está en la misma cota (ej. B en PB entre puerta Este Hall y Norte Cochera), abrir sin demora
        if (Math.abs(tz - s.z) < 0.03) { s.queue.shift(); E.curKey = key; E.curLevel = st[key].level; s.openKey = key; s.phase = 'opening'; }
        else { s.target = tz; s.targetKey = key; s.dir = tz > s.z ? 1 : -1; s.phase = s.door > 0 ? 'closing' : 'moving'; }
      }
    } else if (s.phase === 'closing') {
      s.door = Math.max(0, s.door - dt * 1.4); if (s.door === 0) s.phase = 'moving';
    } else if (s.phase === 'moving') {
      const d = s.target - s.z, v = Math.min(3.6, Math.max(0.6, Math.abs(d) * 1.4)) * dt;
      if (Math.abs(d) <= v) { s.z = s.target; if (s.queue[0] === s.targetKey) s.queue.shift(); E.curKey = s.targetKey; E.curLevel = st[E.curKey].level; s.openKey = E.curKey; s.dir = 0; s.phase = 'opening'; }
      else {
        s.z += Math.sign(d) * v;
        let best = E.stops[0]; for (const x of E.stops) if (Math.abs(x.z - s.z) < Math.abs(best.z - s.z)) best = x; E.curLevel = best.level;
      }
    } else if (s.phase === 'opening') {
      s.door = Math.min(1, s.door + dt * 1.5); if (s.door === 1) { s.phase = 'dwell'; s.dwell = E.occupied ? 10 : 5.0; }
    } else if (s.phase === 'dwell') {
      s.dwell -= dt; if (s.dwell <= 0) s.phase = s.queue.length ? 'idle' : 'idleClose';
    } else if (s.phase === 'idleClose') {
      s.door = Math.max(0, s.door - dt * 1.4); if (s.door === 0) { s.openKey = null; s.phase = 'idle'; }
    }
    if (s.phase === 'moving') s.openKey = null;
    E.cab.position.y = E.cabBaseY + s.z;
    aplicarPuertas(E);
    const min = Math.floor(Date.now() / 30000), key = `${E.curLevel}|${s.dir}|${min}`;
    if (key !== E.key) { E.key = key; dibujarPiso(E); dibujarCabina(E); }
  }

  const dentroCabina = (E, W, margen = 0.64) => Math.abs(W.x - E.cx) < margen && Math.abs(W.z - E.cz) < margen + 0.08 && Math.abs(W.feet - E.state.z) < 0.45;

  function proximidad(W) {
    for (const E of Object.values(ASC.el)) {
      const s = E.state;
      const dentro = W.activo && dentroCabina(E, W);
      if (dentro !== E.occupied) { E.occupied = dentro; actualizarPopup(); }
      if (!W.activo) continue;
      if (dentro) {
        // Si el pasajero está adentro y quieto sin cola, mantener abierta o reabrir si se acerca al umbral (jamás queda encerrado)
        if (!s.queue.length && s.phase !== 'moving' && s.phase !== 'closing') {
          const ldCur = E.landing[s.openKey || E.curKey];
          const r = ldCur && ldCur.rec;
          if (r && Math.hypot(W.X - r.px, W.Y - r.py) < 0.95) {
            if (s.phase === 'dwell') s.dwell = Math.max(s.dwell, 2.5);
            else if (s.phase === 'idle' || s.phase === 'idleClose') { s.openKey = r.key; s.phase = 'opening'; }
          }
        }
        continue;
      }
      for (const [key, ld] of Object.entries(E.landing)) {
        const r = ld.rec; if (!r) continue;
        if (Math.hypot(W.X - r.cx, W.Y - r.cy) > 2.4 || Math.abs(W.feet - r.z) > 0.75) continue;
        const enMismoPiso = Math.abs(s.z - r.z) < 0.03;
        if (enMismoPiso && (E.curKey === key || s.phase === 'idle' || s.phase === 'idleClose')) {
          E.curKey = key; E.curLevel = E.stopByKey[key].level;
          if (s.openKey === key && s.phase === 'dwell') s.dwell = Math.max(s.dwell, 3.0);
          else if (!s.queue.length && s.phase !== 'moving') { s.openKey = key; s.phase = 'opening'; }
        } else if (!s.queue.includes(key) && !E.occupied) { ir(E.eid, key); }
      }
    }
  }

  function tick(dt, W) {
    if (!ASC.ready) return false;
    if (!ASC.allBound && ((ASC._f = (ASC._f || 0) + 1) % 30) === 1) enlazarPantallas();
    proximidad(W);
    let mov = false;
    for (const E of Object.values(ASC.el)) { const antes = E.state.z + E.state.door; paso(E, dt); mov = mov || antes !== E.state.z + E.state.door; }
    for (const E of Object.values(ASC.el)) if (E.occupied && W.activo) {
      W.feet = E.state.z;
      if (E.state.phase === 'closing' || E.state.phase === 'moving') {
        const k = Math.min(1, dt * 6);
        const cxT = Math.max(E.cx - 0.34, Math.min(E.cx + 0.34, W.x));
        const czT = Math.max(E.cz - 0.34, Math.min(E.cz + 0.34, W.z));
        W.x += (cxT - W.x) * k; W.z += (czT - W.z) * k; W.X = W.x; W.Y = -W.z;
      }
    }
    ASC.movida = mov; return mov;
  }

  /** Piso móvil de la cabina bajo (x,z) con umbrales generosos (1.38 m) en TODAS sus caras activas (Sur, Norte y Este). */
  function plataforma(x, z, feet) {
    for (const E of Object.values(ASC.el)) {
      const dx = x - E.cx, dz = z - E.cz;
      const hw = E.eid === 'S' ? 0.88 : 0.76;
      let ok;
      if (E.eid === 'S') ok = dz > -hw && dz < hw && dx > -0.88 && dx < 1.38;
      else {
        const sn = Math.abs(dx) < hw && dz < 1.38 && dz > (E.back ? -1.38 : -0.78);
        const este = E.ladoCaras && E.ladoCaras.includes('E') && Math.abs(dz) < hw && dx > -hw && dx < 1.38;
        const oeste = E.ladoCaras && E.ladoCaras.includes('W') && Math.abs(dz) < hw && dx > -1.38 && dx < hw;
        ok = sn || este || oeste;
      }
      if (!ok && E.ladoCaras) for (const lc of E.ladoCaras) if (Math.abs(dz) < 0.68 && (lc === 'W' ? (dx > -1.38 && dx < 0) : (dx < 1.38 && dx > 0))) ok = true;
      if (ok && Math.abs(feet - E.state.z) < 0.55) return E.state.z;
    }
    return -Infinity;
  }

  // ------------------------------------------------------------------ interfaz
  function construirPanel() {
    const p = document.createElement('div'); p.id = 'asc-panel';
    p.style.cssText = 'position:fixed;right:12px;bottom:64px;z-index:30;background:rgba(14,18,24,.88);color:#e8eef5;font:12px/1.35 system-ui,sans-serif;padding:8px 10px;border-radius:10px;border:1px solid rgba(255,255,255,.12);max-width:320px;box-shadow:0 4px 18px rgba(0,0,0,.45)';
    const nombres = { A: 'Ascensor A (SS · PB Hall · EP y pisos)', B: 'Ascensor B (SS · PB Hall/Cochera · EP y pisos)', S: 'Servicio (todos + terraza)' };
    let h = '<div style="font-weight:700;margin-bottom:4px;cursor:pointer;user-select:none" id="asc-toggle">▾ Ascensores</div><div id="asc-body">';
    for (const eid of ['A', 'B', 'S']) {
      const E = ASC.el[eid]; if (!E) continue;
      h += `<div style="margin:4px 0"><b>${nombres[eid]}</b><br><select id="asc-sel-${eid}" style="max-width:150px">` + E.stops.map((s) => `<option value="${s.key}" ${s.key === 'PB' ? 'selected' : ''}>${etiqueta(eid, s)}</option>`).join('') +
        `</select> <button data-asc-go="${eid}">Llamar</button> <button data-asc-ride="${eid}">Entrar</button></div>`;
    }
    h += '<label style="display:flex;gap:6px;align-items:center;margin-top:4px"><input type="checkbox" id="asc-demo"> Demo automática (solo órbita/vuelo)</label></div>';
    p.innerHTML = h; document.body.appendChild(p);
    const body = p.querySelector('#asc-body'), tog = p.querySelector('#asc-toggle');
    // Colapsar automáticamente en pantallas chicas para no tapar la vista
    if (window.innerWidth <= 900) { body.style.display = 'none'; tog.textContent = '▸ Ascensores'; }
    tog.addEventListener('click', () => {
      const open = body.style.display === 'none';
      body.style.display = open ? 'block' : 'none';
      tog.textContent = (open ? '▾' : '▸') + ' Ascensores';
    });
    p.querySelector('#asc-demo').addEventListener('change', (e) => { ASC.demo = e.target.checked; });
    p.querySelectorAll('[data-asc-go]').forEach((b) => b.addEventListener('click', () => ir(b.dataset.ascGo, p.querySelector(`#asc-sel-${b.dataset.ascGo}`).value)));
    p.querySelectorAll('[data-asc-ride]').forEach((b) => b.addEventListener('click', () => {
      const E = ASC.el[b.dataset.ascRide]; const s = E.state;
      const curStop = E.stopByKey[E.curKey];
      const yaw = curStop && curStop.face === 'E' ? -Math.PI / 2 : curStop && curStop.face === 'W' ? Math.PI / 2 : curStop && curStop.face === 'N' ? 0 : Math.PI;
      api.colocarCamina(E.cx, E.cz, s.z, yaw);
      if (!s.openKey) { s.openKey = E.curKey; s.phase = 'opening'; }
      statusEl.textContent = `Dentro del ascensor ${E.eid}: elegí el piso en la botonera o caminá hacia afuera con WASD.`;
    }));
  }

  function etiquetaBoton(E, s) {
    if (s.key === 'PBN') return E.eid === 'B' ? 'PB-C' : 'PB-H';
    if (s.level === 'PB') return 'PB';
    if (s.level === 'SS' || s.level === 'EP') return s.level;
    return ascLabel(s.level);
  }
  function construirPopup() {
    const css = document.createElement('style');
    css.textContent = `#asc-popup{position:fixed;right:18px;top:50%;transform:translateY(-50%);z-index:40;display:none;width:236px;background:linear-gradient(180deg,#1a1f27,#10141a);color:#eef3f8;font:13px system-ui,sans-serif;padding:12px;border-radius:16px;border:1px solid #4a5666;box-shadow:0 10px 36px rgba(0,0,0,.6);max-height:92vh;overflow:auto}
#asc-popup .ap-top{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px}
#asc-popup .ap-nom{font-weight:700;font-size:14px}#asc-popup .ap-sub{font-size:11px;color:#9fb0c0}
#asc-popup .ap-led{background:#04070b;border:1px solid #2a3340;border-radius:10px;padding:4px 12px;min-width:92px;text-align:center;color:#ffb02e;font:700 34px/1.1 ui-monospace,Consolas,monospace;letter-spacing:1px;text-shadow:0 0 10px rgba(255,176,46,.6)}
#asc-popup .ap-led small{font-size:15px;margin-left:4px}
#asc-popup .ap-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;justify-items:center}
#asc-popup .ap-b{width:52px;height:52px;border-radius:50%;border:2px solid #5b6878;background:radial-gradient(circle at 35% 30%,#3a4452,#1b222c);color:#eef3f8;font:700 16px system-ui,sans-serif;cursor:pointer;transition:transform .08s,box-shadow .15s}
#asc-popup .ap-b:hover{border-color:#ffb02e;transform:scale(1.07)}#asc-popup .ap-b:active{transform:scale(.95)}
#asc-popup .ap-b.aqui{border-color:#ffb02e;color:#ffb02e;box-shadow:0 0 0 3px rgba(255,176,46,.18)}
#asc-popup .ap-b.va{border-color:#5cc8ff;background:radial-gradient(circle at 35% 30%,#2d6a8a,#173a4f);box-shadow:0 0 14px rgba(92,200,255,.7)}
#asc-popup .ap-hint{margin-top:10px;font-size:11px;color:#9fb0c0;line-height:1.35}
#asc-popup .ap-msg{margin-top:8px;font-size:12px;color:#ffd48a;min-height:16px}
@media (max-width:760px){#asc-popup{right:8px;width:200px}}`;
    document.head.appendChild(css);
    const pop = document.createElement('div'); pop.id = 'asc-popup'; document.body.appendChild(pop); ASC.popup = pop;
    // Atajos NO intrusivos: NUNCA secuestrar WASD ni Flechas (caminar libremente hacia adentro/afuera).
    // Usar dígitos 0..9, PageUp/PageDown o Alt+P/S/E/T.
    let buf = '', tbuf = 0;
    window.addEventListener('keydown', (ev) => {
      const E = ASC.popupEid && ASC.el[ASC.popupEid]; if (!E || !E.occupied) return;
      const tg = ev.target && ev.target.tagName; if (tg === 'INPUT' || tg === 'SELECT' || tg === 'TEXTAREA') return;
      const orden = E.stops.filter((s) => s.key !== 'PBN'); const iAct = Math.max(0, orden.findIndex((s) => s.key === E.curKey));
      const k = ev.key; let destino = null;
      if (k === 'PageUp') destino = orden[Math.min(orden.length - 1, iAct + 1)];
      else if (k === 'PageDown') destino = orden[Math.max(0, iAct - 1)];
      else if (ev.altKey && /^[pP]$/.test(k)) destino = orden.find((s) => s.key === 'PB');
      else if (ev.altKey && /^[sS]$/.test(k)) destino = orden.find((s) => s.key === 'SS');
      else if (ev.altKey && /^[eE]$/.test(k)) destino = orden.find((s) => s.key === 'EP');
      else if (ev.altKey && /^[tT]$/.test(k)) destino = orden.find((s) => s.level === 'P14');
      else if (/^\d$/.test(k)) { buf = (performance.now() - tbuf < 900 ? buf : '') + k; tbuf = performance.now(); const n = buf; destino = orden.find((s) => ascLabel(s.level) === n && /^P\d+$/.test(s.level)); if (!destino && n.length < 2) { ev.preventDefault(); return; } }
      if (!destino) return; ev.preventDefault(); ev.stopPropagation(); ir(E.eid, destino.key); mensaje(`Yendo a ${etiqueta(E.eid, destino)}`);
    }, true);
  }
  function mensaje(t) { const m = ASC.popup && ASC.popup.querySelector('.ap-msg'); if (m) m.textContent = t; statusEl.textContent = t; }
  function actualizarPopup() {
    const E = Object.values(ASC.el).find((e) => e.occupied); const pop = ASC.popup; if (!pop) return;
    if (!E) { pop.style.display = 'none'; ASC.popupEid = null; return; }
    ASC.popupEid = E.eid; pop.style.display = 'block';
    pop.innerHTML = `<div class="ap-top"><div><div class="ap-nom">Ascensor ${E.eid}</div><div class="ap-sub">Tocá el piso · WASD para salir</div></div><div class="ap-led" id="ap-led">--</div></div><div class="ap-grid" id="asc-pop-btns"></div><div class="ap-msg"></div><div class="ap-hint">Atajos: <b>PgUp/PgDn</b> piso · dígitos <b>1-13</b> · <b>Alt+P/S/E/T</b>. <b>WASD</b> camina libre.</div>`;
    const grid = pop.querySelector('#asc-pop-btns');
    for (const s of [...E.stops].reverse()) {
      const b = document.createElement('button'); b.className = 'ap-b'; b.textContent = etiquetaBoton(E, s);
      b.title = etiqueta(E.eid, s) + (s.level === 'P1' ? ' (2° piso)' : ''); b.dataset.key = s.key;
      b.addEventListener('click', (ev) => { ev.stopPropagation(); ir(E.eid, s.key); mensaje(`Yendo a ${etiqueta(E.eid, s)}…`); });
      b.addEventListener('pointerdown', (ev) => ev.stopPropagation());
      grid.appendChild(b);
    }
    refrescarPopup(true);
  }
  function refrescarPopup() {
    const pop = ASC.popup; if (!pop || pop.style.display === 'none' || !ASC.popupEid) return;
    const E = ASC.el[ASC.popupEid]; if (!E) return;
    const mov = E.state.phase === 'moving' || E.state.phase === 'closing';
    const led = pop.querySelector('#ap-led'); if (led) led.innerHTML = `${ascLabel(E.curLevel)}<small>${E.state.dir > 0 ? '▲' : E.state.dir < 0 ? '▼' : ''}</small>`;
    const dest = E.state.queue[0];
    pop.querySelectorAll('button[data-key]').forEach((b) => { b.classList.toggle('aqui', b.dataset.key === E.curKey && !mov); b.classList.toggle('va', E.state.queue.includes(b.dataset.key) || (mov && b.dataset.key === E.state.targetKey)); });
    const m = pop.querySelector('.ap-msg'); if (m && !mov && !dest && E.state.phase !== 'idle') m.textContent = `Piso ${ascLabel(E.curLevel)} · puertas abiertas`;
  }

  // Culling por nivel para puertas de pasillo en el núcleo cerrado (invisibles desde otros pisos / exterior)
  let _lastVisY = 1e9;
  function actualizarVisibilidad(refY, forzar = false) {
    if (!ASC.ready) return;
    if (!forzar && Math.abs(refY - _lastVisY) < 1.2) return;
    _lastVisY = refY;
    for (const E of Object.values(ASC.el)) {
      for (const s of E.stops) {
        const ld = E.landing[s.key]; if (!ld) continue;
        const vis = Math.abs(s.z - refY) <= 5.2;
        if (ld.L.visible !== vis) ld.L.visible = vis;
        if (ld.R.visible !== vis) ld.R.visible = vis;
      }
    }
  }

  return { ASC, iniciar, tick, plataforma, bloqueos: () => ASC.bloqueos, refrescarPopup, ir, actualizarVisibilidad };
}
