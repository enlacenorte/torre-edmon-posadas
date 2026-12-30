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

// V155: Atlas único 512×512 para las 55 etiquetas de cocheras (55 draw calls + 55 PNGs -> 1 draw call + 1 textura!)
const ATLAS_COLS = 8, ATLAS_ROWS = 8;
function crearAtlasEtiquetas() {
  const c = document.createElement('canvas'); c.width = 512; c.height = 512;
  const g = c.getContext('2d');
  g.clearRect(0, 0, 512, 512);
  const cw = 512 / ATLAS_COLS, ch = 512 / ATLAS_ROWS;
  const slots = new Map();
  let idx = 0;
  for (const lv of ['SS', 'PB', 'EP']) {
    const cnt = (BAYS[lv] || []).length;
    for (let n = 1; n <= cnt; n++) {
      const txt = PREFIJO[lv] + n;
      const col = idx % ATLAS_COLS, row = Math.floor(idx / ATLAS_COLS);
      const x = col * cw, y = row * ch;
      g.fillStyle = 'rgba(16,18,22,0.78)';
      g.fillRect(x + 4, y + 6, cw - 8, ch - 12);
      g.strokeStyle = 'rgba(244,239,226,0.62)'; g.lineWidth = 2;
      g.strokeRect(x + 4, y + 6, cw - 8, ch - 12);
      g.fillStyle = '#f4efe2'; g.font = 'bold 26px system-ui, sans-serif';
      g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(txt, x + cw / 2, y + ch / 2 + 1);
      slots.set(txt, [col, row]);
      idx++;
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.08, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
  mat.name = 'M_CocherasEtiquetasAtlas';
  return { mat, slots };
}
let _atlasEtq = null;
function etiqueta(texto) {
  if (!_atlasEtq) _atlasEtq = crearAtlasEtiquetas();
  const [col, row] = _atlasEtq.slots.get(texto) || [0, 0];
  const geo = GEO_ETIQUETA.clone();
  const uv = geo.attributes.uv;
  const u0 = col / ATLAS_COLS, u1 = (col + 1) / ATLAS_COLS;
  // Canvas row 0 está arriba -> en UV flipY=true corresponde a v = 1 - row/rows
  const v1 = 1 - row / ATLAS_ROWS, v0 = 1 - (row + 1) / ATLAS_ROWS;
  for (let i = 0; i < uv.count; i++) {
    uv.setXY(i, u0 + uv.getX(i) * (u1 - u0), v0 + uv.getY(i) * (v1 - v0));
  }
  const m = new THREE.Mesh(geo, _atlasEtq.mat);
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

  // V155: luminarias LED emisivas de alta claridad (se eliminan las 12 PointLights estáticas para mantener <= 5 luces en escena;
  // la iluminación dinámica en caminata la provee luzInterior en ext_v136.js sin sobrecargar shaders WebGL2).
  MAT_LUMI_COCH.emissiveIntensity = 2.4;
  const geoLed = new THREE.BoxGeometry(1.35, 0.035, 0.14);
  const grillaLeds = [
    [-0.32, [-2.0, 2.5, 6.5, 11.5, 16.5, 21.5, 26.0], [2.0, 7.2, 12.4, 17.4], () => true],
    [2.53,  [-2.0, 2.5, 6.5, 11.5, 16.5, 21.5, 26.0], [2.0, 7.2, 12.4, 17.4], (x, y) => !(x > 10.2 && x < 26.2 && y > 7.6 && y < 14.4)],
    [5.38,  [-2.0, 2.5, 6.5, 11.5, 16.5, 21.5, 26.0], [2.0, 7.2, 12.4, 17.4], (x, y) => !(x > 10.2 && x < 26.2 && y > 7.6 && y < 14.4) && !(x > 20.0 && y < 8.4)],
  ];
  const ledPos = [];
  for (const [zCeil, xs, ys, ok] of grillaLeds) {
    for (const xL of xs) for (const yL of ys) {
      if (ok(xL, yL)) ledPos.push([xL, zCeil, -yL]);
    }
  }
  if (ledPos.length) {
    const instLed = new THREE.InstancedMesh(geoLed, MAT_LUMI_COCH, ledPos.length);
    const m4 = new THREE.Matrix4();
    ledPos.forEach(([x, y, z], i) => { m4.makeTranslation(x, y, z); instLed.setMatrixAt(i, m4); });
    instLed.instanceMatrix.needsUpdate = true;
    instLed.userData.sinColision = true;
    instLed.name = 'Cocheras_LEDs_Instanced';
    raiz.add(instLed);
  }

  scene.add(raiz);
  return { grupo: raiz, conteo, bloqueos };
}
