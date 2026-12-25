// Vehículos estacionados, numeración de 55 módulos (22 SS + 17 PB + 16 EP) e iluminación de cocheras. V151.
// Incluye guarda geométrica automática contra todas las columnas estructurales (PIN #6: cero superposición auto-columna).
import * as THREE from 'three';
import { BAYS } from './bays_v145.js';

const NIVEL_Z = { SS: -2.8, PB: 0.0, EP: 2.8 };
const PREFIJO = { SS: 'a', PB: 'b', EP: 'c' };
const COLORES = [0xf2f2f0, 0x1e2228, 0x9da3a8, 0xa8241c, 0x1d3f6e, 0x58606a, 0xe8e2d2, 0x2c4a3a, 0x6b4a32, 0xcfd3d6, 0x14171c, 0x7a1f27];
const rnd = (() => { let s = 20261222; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); })();

// 21 columnas estructurales continuas (-2.80..+45.50) relevadas de v112_torre_integral.glb ([x0, x1, y0, y1] canon)
const COLS_TORRE = [
  [27.984, 28.333, 13.957, 14.681], [22.815, 23.145, 13.957, 14.681], [17.716, 17.951, 13.957, 14.681],
  [10.953, 11.188, 13.957, 14.681], [5.682, 5.968, 13.957, 14.681], [0.596, 0.945, 13.849, 14.548],
  [14.344, 14.547, 13.595, 14.338], [0.564, 0.914, 9.474, 10.077], [27.946, 28.333, 9.436, 10.065],
  [14.274, 14.553, 9.385, 10.065], [5.575, 5.816, 9.328, 10.077], [5.619, 5.860, 5.239, 5.829],
  [27.946, 28.333, 5.086, 5.575], [0.571, 0.914, 5.080, 5.575], [23.081, 23.659, 5.131, 5.372],
  [0.406, 0.749, 0.019, 0.305], [28.168, 28.752, 0.013, 0.292], [22.561, 23.145, 0.025, 0.248],
  [5.721, 6.222, 0.019, 0.254], [16.846, 17.424, 0.013, 0.248], [10.528, 11.061, 0.013, 0.248],
  // Núcleo ascensor de servicio (X=10.65..12.94, Y=4.21..6.74)
  [10.655, 12.941, 4.210, 6.744],
];

function despejarDeColumnas(cx, cy, hx, hy) {
  let x = cx, y = cy;
  const pad = 0.09;
  for (let it = 0; it < 4; it++) {
    let mov = false;
    for (const [c0, c1, d0, d1] of COLS_TORRE) {
      const ox = Math.min(x + hx, c1 + pad) - Math.max(x - hx, c0 - pad);
      const oy = Math.min(y + hy, d1 + pad) - Math.max(y - hy, d0 - pad);
      if (ox > 0 && oy > 0) {
        if (ox <= oy) x += (x < (c0 + c1) / 2 ? -ox : ox);
        else y += (y < (d0 + d1) / 2 ? -oy : oy);
        mov = true;
      }
    }
    if (!mov) break;
  }
  return [x, y];
}

// Materiales compartidos globalmente
const PINTURAS = COLORES.map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.28, metalness: 0.65 }));
const MAT_VIDRIO = new THREE.MeshStandardMaterial({ color: 0x0b1219, roughness: 0.08, metalness: 0.45 });
const MAT_GOMA = new THREE.MeshStandardMaterial({ color: 0x0f1012, roughness: 0.92, metalness: 0.0 });
const MAT_LLANTA = new THREE.MeshStandardMaterial({ color: 0xc2c7cc, roughness: 0.26, metalness: 0.82 });
const MAT_FARO = new THREE.MeshStandardMaterial({ color: 0xfff3d4, emissive: 0xffe4a6, emissiveIntensity: 0.55, roughness: 0.2 });
const MAT_PILOTO = new THREE.MeshStandardMaterial({ color: 0x941115, emissive: 0x74080a, emissiveIntensity: 0.55, roughness: 0.25 });
const MAT_PARAGOLPE = new THREE.MeshStandardMaterial({ color: 0x202328, roughness: 0.72, metalness: 0.15 });
const MAT_LUMI_COCH = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xfff8e8, emissiveIntensity: 1.5, roughness: 0.35 });

// Geometrías compartidas
const GEO_GOMA = new THREE.CylinderGeometry(0.32, 0.32, 0.23, 14);
GEO_GOMA.rotateX(Math.PI / 2);
const GEO_LLANTA = new THREE.CylinderGeometry(0.19, 0.19, 0.245, 10);
GEO_LLANTA.rotateX(Math.PI / 2);
const GEO_ETIQUETA = new THREE.PlaneGeometry(0.84, 0.42);
GEO_ETIQUETA.rotateX(-Math.PI / 2);

function auto(pintura, tipo) {
  const g = new THREE.Group();
  const lar = tipo === 'pickup' ? 4.85 : tipo === 'suv' ? 4.45 : 4.25;
  const anc = tipo === 'pickup' ? 1.82 : 1.72;
  const cuerpoH = tipo === 'suv' ? 0.72 : tipo === 'pickup' ? 0.70 : 0.58;
  const baseY = 0.27;

  const cuerpo = new THREE.Mesh(new THREE.BoxGeometry(lar, cuerpoH, anc), pintura);
  cuerpo.position.y = baseY + cuerpoH / 2; cuerpo.castShadow = true; cuerpo.receiveShadow = true; g.add(cuerpo);

  const parF = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.22, anc * 0.98), MAT_PARAGOLPE);
  parF.position.set(lar / 2 + 0.02, baseY + 0.12, 0); g.add(parF);
  const parR = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.22, anc * 0.98), MAT_PARAGOLPE);
  parR.position.set(-lar / 2 - 0.02, baseY + 0.12, 0); g.add(parR);

  const cabL = tipo === 'pickup' ? lar * 0.36 : tipo === 'suv' ? lar * 0.62 : lar * 0.52;
  const cabH = tipo === 'suv' ? 0.60 : 0.48;
  const cabX = tipo === 'pickup' ? 0.08 : tipo === 'suv' ? -lar * 0.08 : -lar * 0.04;
  const cab = new THREE.Mesh(new THREE.BoxGeometry(cabL, cabH, anc * 0.86), MAT_VIDRIO);
  cab.position.set(cabX, baseY + cuerpoH + cabH / 2 - 0.02, 0); cab.castShadow = true; g.add(cab);
  const techo = new THREE.Mesh(new THREE.BoxGeometry(cabL * 0.84, 0.055, anc * 0.84), pintura);
  techo.position.set(cabX, cab.position.y + cabH / 2 + 0.015, 0); g.add(techo);

  if (tipo === 'pickup') {
    const caja = new THREE.Mesh(new THREE.BoxGeometry(lar * 0.36, 0.22, anc * 0.94), pintura);
    caja.position.set(-lar * 0.31, baseY + cuerpoH + 0.02, 0); g.add(caja);
  }

  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    const r = new THREE.Mesh(GEO_GOMA, MAT_GOMA);
    r.position.set(sx * lar * 0.31, 0.32, sz * (anc / 2 - 0.06)); r.castShadow = false; g.add(r);
    const l = new THREE.Mesh(GEO_LLANTA, MAT_LLANTA);
    l.position.copy(r.position); g.add(l);
  }
  for (const sz of [-1, 1]) {
    const f = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.13, 0.34), MAT_FARO);
    f.position.set(lar / 2 + 0.01, baseY + cuerpoH * 0.64, sz * anc * 0.32); g.add(f);
    const p = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.12, 0.30), MAT_PILOTO);
    p.position.set(-lar / 2 - 0.01, baseY + cuerpoH * 0.64, sz * anc * 0.32); g.add(p);
  }
  g.traverse((o) => { if (o.isMesh) o.userData.sinColision = true; });
  g.userData.largo = lar + 0.14; g.userData.ancho = anc;
  return g;
}

function etiqueta(texto) {
  const c = document.createElement('canvas'); c.width = 128; c.height = 64; const g = c.getContext('2d');
  g.clearRect(0, 0, 128, 64);
  g.fillStyle = 'rgba(16,18,22,0.72)';
  g.fillRect(10, 8, 108, 48);
  g.strokeStyle = 'rgba(244,239,226,0.55)'; g.lineWidth = 3; g.strokeRect(10, 8, 108, 48);
  g.fillStyle = '#f4efe2'; g.font = 'bold 38px system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(texto, 64, 33);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(GEO_ETIQUETA, new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }));
  m.userData.sinColision = true;
  return m;
}

/** Coloca autos (~72% de los 55 módulos, con despeje garantizado de columnas), numera y agrega LEDs en PB y EP. */
export function poblarCocheras({ scene }) {
  const raiz = new THREE.Group(); raiz.name = 'Cocheras_V145';
  const conteo = {}, bloqueos = [];

  for (const lv of ['SS', 'PB', 'EP']) {
    const G = new THREE.Group(); G.name = 'Cocheras_' + lv; raiz.add(G); let n = 0, autos = 0;
    for (const [cx, cy, w, l, eje] of BAYS[lv]) {
      n++;
      const z = NIVEL_Z[lv] + 0.032;
      const lab = etiqueta(PREFIJO[lv] + n);
      lab.position.set(cx, z + 0.012, -cy);
      if (eje === 'X') lab.rotation.y = Math.PI / 2;
      G.add(lab);

      if (rnd() > 0.72) continue;
      const tipo = rnd() < 0.16 ? 'pickup' : rnd() < 0.42 ? 'suv' : 'sedan';
      const a = auto(PINTURAS[Math.floor(rnd() * PINTURAS.length)], tipo);
      const largoMax = Math.max(3.5, l - 0.44);
      const anchoMax = Math.max(1.50, w - 0.36);
      const esc = Math.min(1, largoMax / a.userData.largo, anchoMax / a.userData.ancho);
      const s = Math.max(0.76, esc);
      a.scale.setScalar(s);

      // Verificación y despeje automático contra todas las columnas estructurales (PIN #6)
      const halfL = (a.userData.largo * s) * 0.5;
      const halfW = (a.userData.ancho * s) * 0.5;
      const hxFull = eje === 'X' ? halfL : halfW;
      const hyFull = eje === 'X' ? halfW : halfL;
      const [fx, fy] = despejarDeColumnas(cx, cy, hxFull, hyFull);

      a.position.set(fx, z, -fy);
      const adelante = rnd() > 0.5 ? 1 : -1;
      a.rotation.y = (eje === 'Y' ? (adelante > 0 ? Math.PI / 2 : -Math.PI / 2) : (adelante > 0 ? 0 : Math.PI));
      G.add(a); autos++;

      const hx = Math.max(0.4, hxFull - 0.16);
      const hy = Math.max(0.4, hyFull - 0.14);
      bloqueos.push({ x0: fx - hx, x1: fx + hx, z0: -(fy + hy), z1: -(fy - hy), yMin: NIVEL_Z[lv] - 0.3, yMax: NIVEL_Z[lv] + 1.8, activo: () => true });
    }
    conteo[lv] = { modulos: n, autos };
  }

  // V152: iluminación LED arquitectónica armonizada e idéntica en los 3 niveles de cochera (SS, PB, EP)
  // tomando como base canónica PB (±0,00 m), sin interferir con el Hall doble altura ni con el Gym de EP.
  const geoLed = new THREE.BoxGeometry(1.2, 0.035, 0.12);
  const grillaLeds = [
    [-0.32, [-2.0, 2.5, 6.5, 11.5, 16.5, 21.5, 26.0], [2.0, 7.2, 12.4, 17.4], () => true],
    [2.53,  [-2.0, 2.5, 6.5, 11.5, 16.5, 21.5, 26.0], [2.0, 7.2, 12.4, 17.4], (x, y) => !(x > 10.2 && x < 26.2 && y > 7.6 && y < 14.4)],
    [5.38,  [-2.0, 2.5, 6.5, 11.5, 16.5, 21.5, 26.0], [2.0, 7.2, 12.4, 17.4], (x, y) => !(x > 10.2 && x < 26.2 && y > 7.6 && y < 14.4) && !(x > 20.0 && y < 8.4)],
  ];
  for (const [zCeil, xs, ys, ok] of grillaLeds) {
    for (const xL of xs) for (const yL of ys) {
      if (!ok(xL, yL)) continue;
      const l = new THREE.Mesh(geoLed, MAT_LUMI_COCH);
      l.position.set(xL, zCeil, -yL); l.userData.sinColision = true;
      raiz.add(l);
    }
  }
  // Relleno lumínico neutro y uniforme en las 3 plantas para que SS, PB y EP tengan exactamente la misma lectura arquitectónica
  for (const [zLuz, pts] of [
    [-0.55, [[2.5, 6.0], [2.5, 15.5], [14.5, 14.0], [23.5, 15.5]]],
    [2.30,  [[2.5, 6.0], [2.5, 15.5], [14.5, 16.8], [23.5, 16.8]]],
    [5.15,  [[2.5, 6.0], [2.5, 15.5], [14.5, 16.8], [23.5, 16.8]]],
  ]) {
    for (const [lx, ly] of pts) {
      const pl = new THREE.PointLight(0xfff6ea, 1.55, 19, 1.5);
      pl.position.set(lx, zLuz, -ly);
      raiz.add(pl);
    }
  }

  scene.add(raiz);
  return { grupo: raiz, conteo, bloqueos };
}
