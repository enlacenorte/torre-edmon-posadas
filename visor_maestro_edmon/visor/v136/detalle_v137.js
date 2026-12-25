// V150 · Detalle visual: texturas procedurales triplanares (sin imagenes externas), color y vestido del hall de entrada.
// Todo en coordenadas glTF salvo las funciones de "canon" (X, Y, Z = NPT). Sin Blender: se trabaja sobre la malla horneada.
import * as THREE from 'three';
import { cajaCanon } from './puertas.js';
import { mergeGeometries } from '../vendor/BufferGeometryUtils.js';

// ---------------------------------------------------------------------------------------------------------------------
// Generadores de textura (escala de grises ~128 = neutro; se re-escalan en el shader). Todos son periodicos (sin costuras).
// ---------------------------------------------------------------------------------------------------------------------
function semilla(s) { let a = s >>> 0; return () => ((a = (Math.imul(a, 1664525) + 1013904223) >>> 0) / 4294967296); }
function lienzo(n, relleno, pintar, srgb = false) {
  const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d');
  g.fillStyle = `rgb(${relleno},${relleno},${relleno})`; g.fillRect(0, 0, n, n); pintar(g, n);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; return t;
}
const gris = (v, a = 1) => `rgba(${v | 0},${v | 0},${v | 0},${a})`;
function mancha(g, n, x, y, r, v, a) {
  for (const ox of [-n, 0, n]) for (const oy of [-n, 0, n]) {
    const gr = g.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, r); gr.addColorStop(0, gris(v, a)); gr.addColorStop(1, gris(v, 0));
    g.fillStyle = gr; g.fillRect(x + ox - r, y + oy - r, r * 2, r * 2);
  }
}
function pixeles(g, n, fn) {
  const im = g.getImageData(0, 0, n, n), d = im.data;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const o = (y * n + x) * 4; const v = Math.max(0, Math.min(255, fn(x, y, d[o]))); d[o] = d[o + 1] = d[o + 2] = v; }
  g.putImageData(im, 0, 0);
}
const GEN = {
  yeso: (n) => lienzo(n, 128, (g) => {
    const R = semilla(11);
    for (let i = 0; i < 65; i++) mancha(g, n, R() * n, R() * n, 14 + R() * 44, R() > 0.5 ? 185 : 75, 0.045 + R() * 0.04);
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 8);
  }),
  hormigon: (n) => lienzo(n, 128, (g) => {
    // V150: hormigón arquitectónico visto limpio (sin puntos oscuros exagerados ni manchas artificiales)
    const R = semilla(23);
    for (let i = 0; i < 110; i++) mancha(g, n, R() * n, R() * n, 8 + R() * 34, R() > 0.5 ? 175 : 85, 0.04 + R() * 0.05);
    for (let i = 0; i < 180; i++) { g.fillStyle = gris(88, 0.18 + R() * 0.14); g.beginPath(); g.arc(R() * n, R() * n, 0.45 + R() * 0.9, 0, 7); g.fill(); }
    for (let k = 0; k < 4; k++) {
      g.fillStyle = gris(78, 0.32); g.fillRect(0, (k * n) / 4, n, 1.5);
      g.fillStyle = gris(165, 0.16); g.fillRect(0, (k * n) / 4 + 1.5, n, 1.2);
    }
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 6);
  }),
  madera: (n, tabla = 6, juntas = true) => lienzo(n, 128, (g) => {
    const R = semilla(31 + tabla), tono = [], junta = [];
    for (let i = 0; i < tabla; i++) { tono.push(114 + R() * 36); junta.push(Math.floor(R() * n)); }
    const alto = n / tabla; const fase = tono.map(() => R() * 6.28);
    pixeles(g, n, (x, y) => {
      const p = Math.min(tabla - 1, Math.floor(y / alto)), py = y - p * alto;
      let v = tono[p] + 14 * Math.sin((2 * Math.PI * (y * 9)) / n + 2.4 * Math.sin((2 * Math.PI * x * 2) / n + fase[p]))
        + 6 * Math.sin((2 * Math.PI * (y * 37)) / n + fase[p] * 2) + (R() - 0.5) * 9;
      if (py < 1.8) v -= 60; else if (py < 3) v += 14;
      if (juntas && (x === junta[p] || x === junta[p] + 1)) v -= 52;
      return v;
    });
  }),
  baldosa: (n) => lienzo(n, 128, (g) => {
    const R = semilla(47), m = n / 2;
    for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
      const t = 122 + R() * 18; g.fillStyle = gris(t); g.fillRect(i * m, j * m, m, m);
      for (let k = 0; k < 5; k++) {
        g.strokeStyle = gris(t + (R() > 0.5 ? 28 : -28), 0.2); g.lineWidth = 0.8 + R() * 2;
        g.beginPath(); const x0 = i * m + R() * m, y0 = j * m + R() * m;
        g.moveTo(x0, y0); g.bezierCurveTo(x0 + R() * 60 - 30, y0 + R() * 60, x0 + R() * 100 - 50, y0 + R() * 80, x0 + R() * 110 - 55, y0 + R() * 110); g.stroke();
      }
    }
    g.fillStyle = gris(42); for (let k = 0; k < 2; k++) { g.fillRect(k * m - 1.5, 0, 3, n); g.fillRect(0, k * m - 1.5, n, 3); }
    g.fillRect(n - 1.5, 0, 1.5, n); g.fillRect(0, n - 1.5, n, 1.5);
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 8);
  }),
  piedra: (n) => lienzo(n, 128, (g) => {
    const R = semilla(59), filas = 4, ah = n / filas;
    for (let f = 0; f < filas; f++) {
      const ncol = 2; const aw = n / ncol; const off = (f % 2) * (aw / 2);
      for (let c = -1; c <= ncol; c++) {
        const t = 114 + R() * 30; g.fillStyle = gris(t); g.fillRect(c * aw + off, f * ah, aw, ah);
        mancha(g, n, c * aw + off + R() * aw, f * ah + R() * ah, 18 + R() * 18, R() > 0.5 ? 182 : 76, 0.16);
      }
    }
    g.fillStyle = gris(40);
    for (let f = 0; f < filas; f++) {
      g.fillRect(0, f * ah - 1.5, n, 3);
      const aw = n / 2, off = (f % 2) * (aw / 2);
      for (let c = -1; c <= 2; c++) g.fillRect(c * aw + off - 1.5, f * ah, 3, ah);
    }
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 7);
  }),
  granito: (n) => lienzo(n, 128, (g) => {
    const R = semilla(71);
    for (let i = 0; i < 32; i++) mancha(g, n, R() * n, R() * n, 16 + R() * 44, R() > 0.5 ? 185 : 75, 0.08);
    pixeles(g, n, (x, y, v) => v + (R() > 0.93 ? (R() - 0.5) * 105 : (R() - 0.5) * 20));
  }),
  cepillado: (n) => lienzo(n, 128, (g) => {
    const R = semilla(83), fila = new Float32Array(n); let a = 0;
    for (let y = 0; y < n; y++) { a = a * 0.55 + (R() - 0.5) * 48; fila[y] = a; }
    pixeles(g, n, (x, y) => 128 + fila[y] + (R() - 0.5) * 10 + 8 * Math.sin((2 * Math.PI * x * 3) / n));
  }),
  cesped: (n) => lienzo(n, 128, (g) => {
    const R = semilla(97);
    for (let i = 0; i < 190; i++) mancha(g, n, R() * n, R() * n, 6 + R() * 28, R() > 0.5 ? 195 : 62, 0.08 + R() * 0.06);
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 20);
  }),
};

// material -> {tipo, tile (m por repeticion), fuerza, bump, rug, color/metal/rough/polyOff opcionales}
const ESPEC = {
  M_IvoryPlaster: { t: 'yeso', tile: 1.8, f: 0.45, b: 0.0022, r: 0.18, color: '#e9dfcd' },
  M_InteriorWall: { t: 'yeso', tile: 1.8, f: 0.38, b: 0.0016, r: 0.18, color: '#e7dccb' },
  M_ConcreteHA: { t: 'hormigon', tile: 2.2, f: 0.65, b: 0.0018, r: 0.30, color: '#aca69c' },
  M_AnfiStageFloor: { t: 'hormigon', tile: 2.8, f: 0.32, b: 0.0010, r: 0.22, color: '#bcb6aa', polyOff: true },
  M_OakCeiling: { t: 'madera', tile: 1.2, f: 0.85, b: 0.0028, r: 0.32, tabla: 6, polyOff: true },
  M_PlacardWood: { t: 'madera', tile: 1.2, f: 0.90, b: 0.0026, r: 0.32, tabla: 4 },
  M_WoodDoor: { t: 'madera', tile: 1.2, f: 0.90, b: 0.0026, r: 0.32, tabla: 4 },
  M_WalnutWood: { t: 'madera', tile: 1.2, f: 0.95, b: 0.0026, r: 0.32, tabla: 6 },
  M_GymAccent: { t: 'madera', tile: 1.2, f: 0.85, b: 0.0026, r: 0.32, tabla: 6 },
  M_InteriorFloor: { t: 'madera', tile: 1.2, f: 0.92, b: 0.0022, r: 0.40, tabla: 8, color: '#b4906a' },
  M_PoolDeck: { t: 'piedra', tile: 1.2, f: 0.80, b: 0.0018, r: 0.36 },
  M_PromenadeStone: { t: 'piedra', tile: 1.3, f: 0.78, b: 0.0018, r: 0.36 },
  M_PorticoSand: { t: 'piedra', tile: 1.2, f: 0.75, b: 0.0032, r: 0.35 },
  M_TerracottaTile: { t: 'baldosa', tile: 1.2, f: 0.75, b: 0.0032, r: 0.36 },
  M_PoolTile: { t: 'baldosa', tile: 0.9, f: 0.65, b: 0.0024, r: 0.24 },
  M_CounterStone: { t: 'granito', tile: 1.0, f: 0.70, b: 0.0008, r: 0.25 },
  // Candado #2 V135: carpinteria de aluminio anodizado natural (#C3C7CA)
  M_AluarA40Black: { t: 'cepillado', tile: 0.5, f: 0.42, b: 0.0005, r: 0.32, color: '#c3c7ca', metal: 0.62, rough: 0.32 },
  M_ChampagneAlum: { t: 'cepillado', tile: 0.5, f: 0.45, b: 0.0005, r: 0.35, metal: 0.60 },
  M_GymFrame: { t: 'cepillado', tile: 0.5, f: 0.45, b: 0.0005, r: 0.35, metal: 0.60 },
  M_SteelAppliance: { t: 'cepillado', tile: 0.5, f: 0.55, b: 0.0005, r: 0.42, metal: 0.80 },
  M_BrushedSteel: { t: 'cepillado', tile: 0.5, f: 0.55, b: 0.0005, r: 0.42, metal: 0.85 },
  M_SteelRail: { t: 'cepillado', tile: 0.5, f: 0.45, b: 0.0004, r: 0.36, metal: 0.70 },
  M_BarrancaGrass: { t: 'cesped', tile: 2.6, f: 0.65, b: 0.0045, r: 0.20, color: '#4d7339' },
  M_Soil: { t: 'cesped', tile: 1.2, f: 0.78, b: 0.0075, r: 0.22, color: '#7d4732' },
  M_RoadAsphalt: { t: 'granito', tile: 1.8, f: 0.42, b: 0.0014, r: 0.28, color: '#3a3f47' },
  M_BikePathRed: { t: 'granito', tile: 1.5, f: 0.36, b: 0.0010, r: 0.22, color: '#3b6e4c' },
};

const cacheTex = {};
function textura(tipo, tabla) {
  const k = tipo + (tabla || '');
  if (!cacheTex[k]) cacheTex[k] = tipo === 'madera' ? GEN.madera(256, tabla || 6) : GEN[tipo](256);
  return cacheTex[k];
}

export function mejorarMateriales(raices, renderer) {
  const aniso = renderer.capabilities.getMaxAnisotropy(); const hechos = new Set(); let n = 0;
  for (const raiz of raices) raiz && raiz.traverse((o) => {
    if (!o.isMesh || !o.material) return;
    for (const m of (Array.isArray(o.material) ? o.material : [o.material])) {
      const e = ESPEC[m.name]; if (!e || hechos.has(m)) continue; hechos.add(m);
      const tex = textura(e.t, e.tabla); tex.anisotropy = aniso;
      if (e.color) m.color.set(e.color);
      if (e.metal !== undefined) { m.metalness = e.metal; m.envMapIntensity = 1.1; }
      if (e.rough !== undefined) m.roughness = e.rough;
      if (e.polyOff) { m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -2; }
      m.onBeforeCompile = (sh) => {
        sh.uniforms.uDetTex = { value: tex }; sh.uniforms.uDetInv = { value: 1 / e.tile }; sh.uniforms.uDetF = { value: e.f };
        sh.uniforms.uDetB = { value: e.b }; sh.uniforms.uDetR = { value: e.r };
        sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vDetP; varying vec3 vDetN;')
          .replace('#include <begin_vertex>', '#include <begin_vertex>\nvDetP = (modelMatrix * vec4(transformed, 1.0)).xyz; vDetN = normalize(mat3(modelMatrix) * objectNormal);');
        sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vDetP; varying vec3 vDetN; uniform sampler2D uDetTex; uniform float uDetInv, uDetF, uDetB, uDetR;')
          .replace('#include <map_fragment>', `#include <map_fragment>
          vec3 detW = pow(abs(normalize(vDetN)), vec3(6.0)); detW /= (detW.x + detW.y + detW.z + 1e-5);
          vec3 detT = texture2D(uDetTex, vDetP.zy * uDetInv).rgb * detW.x + texture2D(uDetTex, vDetP.xz * uDetInv).rgb * detW.y + texture2D(uDetTex, vDetP.xy * uDetInv).rgb * detW.z;
          diffuseColor.rgb *= mix(vec3(1.0), detT * 2.0, uDetF);`)
          .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
          roughnessFactor = clamp(roughnessFactor * mix(1.0, 0.55 + 1.1 * detT.g, uDetR), 0.04, 1.0);`)
          .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
          {
            float detH = dot(detT, vec3(0.3333));
            vec3 dq0 = dFdx(-vViewPosition), dq1 = dFdy(-vViewPosition);
            vec3 dR1 = cross(dq1, normal), dR2 = cross(normal, dq0);
            float dDet = dot(dq0, dR1) * faceDirection;
            vec3 dG = sign(dDet) * (dFdx(detH) * dR1 + dFdy(detH) * dR2) * uDetB * 55.0;
            normal = normalize(max(abs(dDet), 1e-5) * normal - dG);
          }`);
      };
      m.customProgramCacheKey = () => 'v150_' + m.name;
      m.needsUpdate = true; n++;
    }
  });
  return n;
}

// ---------------------------------------------------------------------------------------------------------------------
// Vestido del hall de entrada (PB) — V150:
// - Piso de marmol extendido en L hasta X=9.94 (puerta Este del Ascensor B en PB)
// - Muro Norte libre de listones para lucir marmol negro veteado (Candado 3b)
// - Luminarias LED a la altura real del cielorraso doble altura (Z=5.36..5.39 m) + vestibulo Ascensor B (Z=2.51..2.54 m)
// - Eliminada maceta central (12.3, 11.0) que obstaculizaba el paso hacia el Ascensor B
// ---------------------------------------------------------------------------------------------------------------------
function cuadroPaisaje(w, h, semillaN, paleta) {
  const c = document.createElement('canvas'); c.width = 512; c.height = Math.round(512 * h / w); const g = c.getContext('2d');
  const R = semilla(semillaN); const H = c.height;
  const cielo = g.createLinearGradient(0, 0, 0, H * 0.62); cielo.addColorStop(0, paleta[0]); cielo.addColorStop(1, paleta[1]); g.fillStyle = cielo; g.fillRect(0, 0, 512, H);
  g.fillStyle = paleta[2]; g.beginPath(); g.arc(300 + R() * 80, H * 0.45, 38, 0, 7); g.fill();
  const rio = g.createLinearGradient(0, H * 0.58, 0, H); rio.addColorStop(0, paleta[3]); rio.addColorStop(1, paleta[4]); g.fillStyle = rio; g.fillRect(0, H * 0.58, 512, H);
  g.fillStyle = paleta[5]; g.beginPath(); g.moveTo(0, H * 0.6); for (let x = 0; x <= 512; x += 16) g.lineTo(x, H * (0.5 + 0.06 * Math.sin(x / 55 + semillaN) + R() * 0.02)); g.lineTo(512, H * 0.6); g.fill();
  g.fillStyle = 'rgba(255,255,255,0.18)'; for (let i = 0; i < 26; i++) g.fillRect(R() * 512, H * 0.62 + R() * H * 0.36, 30 + R() * 90, 1.6);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

export function vestirHall({ scene, mats, nucleoA }) {
  const G = new THREE.Group(); G.name = 'Hall_V137';
  const bloqueos = [];
  const bx = (x0, x1, y0, y1, z0, z1, mt, sombra = true) => {
    const m = cajaCanon(x0, x1, y0, y1, z0, z1, mt);
    m.castShadow = sombra; m.receiveShadow = true; m.userData.sinColision = true;
    G.add(m); return m;
  };
  const FX0 = 11.45, FX1 = 25.30, FY0 = 8.02, FY1 = 14.00, ZP = 0.04;
  // ---- piso de marmol pulido con junta en L (llega directo hasta el umbral Este del Ascensor B en X=9.94)
  const marmol = lienzo(512, 128, (g, n) => {
    const R = semilla(5), m = n / 4;
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
      const claro = (i + j) % 2 === 0, t = claro ? 218 : 186 + R() * 8;
      g.fillStyle = `rgb(${t},${t - 5},${t - 14})`; g.fillRect(i * m, j * m, m, m);
      g.strokeStyle = 'rgba(90,80,70,0.20)';
      for (let k = 0; k < 7; k++) {
        g.lineWidth = 0.7 + R() * 1.8; g.beginPath();
        const x0 = i * m + R() * m, y0 = j * m + R() * m;
        g.moveTo(x0, y0); g.bezierCurveTo(x0 + R() * 90 - 45, y0 + R() * 90 - 10, x0 + R() * 130 - 65, y0 + R() * 110, x0 + R() * 150 - 75, y0 + R() * 150); g.stroke();
      }
    }
    g.fillStyle = 'rgba(60,54,48,0.82)'; for (let k = 0; k <= 4; k++) { g.fillRect(k * m - 1.5, 0, 3, n); g.fillRect(0, k * m - 1.5, n, 3); }
  }, true);
  marmol.repeat.set(1 / 4.8, 1 / 4.8);
  const shape = new THREE.Shape();
  shape.moveTo(9.94, FY0);
  shape.lineTo(FX1, FY0);
  shape.lineTo(FX1, FY1);
  shape.lineTo(FX0, FY1);
  shape.lineTo(FX0, 10.06);
  shape.lineTo(9.94, 10.06);
  shape.closePath();
  const a = nucleoA;
  const hole = new THREE.Path();
  hole.moveTo(a.x[0] - 0.05, a.y[0] - 0.2); hole.lineTo(a.x[1] + 0.05, a.y[0] - 0.2);
  hole.lineTo(a.x[1] + 0.05, a.y[1] + 0.05); hole.lineTo(a.x[0] - 0.05, a.y[1] + 0.05); hole.closePath();
  shape.holes.push(hole);
  const mgeo = new THREE.ShapeGeometry(shape);
  mgeo.rotateX(-Math.PI / 2);
  const matMarmol = new THREE.MeshStandardMaterial({ map: marmol, color: 0xffffff, roughness: 0.16, metalness: 0.0, envMapIntensity: 0.65, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  matMarmol.name = 'M_HallMarmol';
  const piso = new THREE.Mesh(mgeo, matMarmol); piso.position.y = ZP + 0.004; piso.receiveShadow = true; piso.userData.sinColision = true; G.add(piso);

  const laton = mats.M_GoldBrass || mats.M_SteelAppliance;
  bx(10.10, FX1, FY0 + 0.30, FY0 + 0.33, ZP, ZP + 0.012, laton, false);
  bx(FX0, FX1, FY1 - 0.33, FY1 - 0.30, ZP, ZP + 0.012, laton, false);
  bx(FX1 - 0.33, FX1 - 0.30, FY0 + 0.3, FY1 - 0.3, ZP, ZP + 0.012, laton, false);
  bx(FX0 + 0.30, FX0 + 0.33, 10.15, FY1 - 0.3, ZP, ZP + 0.012, laton, false);

  // zocalo perimetral discreto sobre muro Norte
  const zoc = mats.M_ConcreteHA || mats.M_SteelAppliance;
  bx(FX0, FX1, FY1 - 0.035, FY1, ZP, ZP + 0.12, zoc, false);

  // ---- cuadros montados directamente sobre el marmol negro veteado (Candado 3b)
  const bastidor = mats.M_SteelAppliance;
  const cuadros = [
    [12.6, 2.2, 1.45, 0.95, 3, ['#27415f', '#e9b27b', '#ffd9a0', '#2d6f86', '#173a52', '#2e4a3a']],
    [14.6, 2.2, 1.05, 0.95, 8, ['#35506b', '#f2c58c', '#fff0c8', '#397f93', '#1a4258', '#3b5a45']],
    [16.6, 2.2, 1.20, 0.95, 14, ['#5b3d5c', '#f0a36b', '#ffe3a8', '#2a6a88', '#143247', '#34503d']],
  ];
  for (const [cx, cz, w, h, s, pal] of cuadros) {
    bx(cx - w / 2 - 0.035, cx + w / 2 + 0.035, FY1 - 0.045, FY1 - 0.012, cz - h / 2 - 0.035, cz + h / 2 + 0.035, bastidor);
    const mt = new THREE.MeshStandardMaterial({ map: cuadroPaisaje(w, h, s, pal), roughness: 0.38 });
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mt);
    p.position.set(cx, cz, -(FY1 - 0.052)); p.rotation.y = Math.PI; p.userData.sinColision = true; G.add(p);
  }

  const acero = mats.M_BrushedSteel || mats.M_SteelAppliance;
  // ---- banco tapizado Norte y dos macetones de esquina (el tercero en 12.3,11.0 fue retirado para despejar el paso al Ascensor B)
  const tela = mats.M_FabricSofa || mats.M_FurnitureCream;
  bx(13.0, 15.9, 13.15, 13.75, 0.04, 0.46, tela);
  bx(13.0, 15.9, 13.62, 13.80, 0.46, 0.84, tela);
  bx(13.0, 13.12, 13.15, 13.75, 0.04, 0.40, acero);
  bx(15.78, 15.90, 13.15, 13.75, 0.04, 0.40, acero);
  bloqueos.push({ x0: 13.0, x1: 15.9, z0: -13.80, z1: -13.15, yMin: -0.6, yMax: 1.2, activo: () => true });

  const maceta = new THREE.MeshStandardMaterial({ color: 0x2b2f33, roughness: 0.48, metalness: 0.22 });
  const hoja = mats.M_LeafBig || mats.M_TreeFoliage, hoja2 = mats.M_LeafBig2 || hoja, tierra = mats.M_Soil || maceta;
  const gH1 = [], gH2 = [];
  const baseLeafGeo = new THREE.SphereGeometry(1, 7, 5);
  for (const [px, py] of [[24.55, 8.75], [24.55, 13.25]]) {
    const cil = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.27, 0.62, 18), maceta); cil.position.set(px, ZP + 0.31, -py); cil.castShadow = true; cil.userData.sinColision = true; G.add(cil);
    const tie = new THREE.Mesh(new THREE.CylinderGeometry(0.31, 0.31, 0.03, 14), tierra); tie.position.set(px, ZP + 0.60, -py); tie.userData.sinColision = true; G.add(tie);
    const R = semilla(Math.floor(px * 100 + py * 10));
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), eu = new THREE.Euler(), sc = new THREE.Vector3(), pos = new THREE.Vector3();
    for (let i = 0; i < 36; i++) {
      const ang = R() * 6.28, rr = R() * 0.24, h = 0.35 + R() * 0.98, rad = 0.05 + R() * 0.035;
      eu.set(R() - 0.5, ang, (R() - 0.5) * 1.2); q.setFromEuler(eu);
      sc.set(rad * 1.5, rad * 0.55, rad * 0.9);
      pos.set(px + Math.cos(ang) * rr, ZP + 0.62 + h, -(py + Math.sin(ang) * rr));
      m4.compose(pos, q, sc);
      const gg = baseLeafGeo.clone(); gg.applyMatrix4(m4);
      (i % 2 ? gH1 : gH2).push(gg);
    }
    bloqueos.push({ x0: px - 0.36, x1: px + 0.36, z0: -(py + 0.36), z1: -(py - 0.36), yMin: -0.6, yMax: 1.2, activo: () => true });
  }
  baseLeafGeo.dispose();
  if (gH1.length) { const m1 = new THREE.Mesh(mergeGeometries(gH1, false), hoja); m1.castShadow = true; m1.userData.sinColision = true; G.add(m1); gH1.forEach((g) => g.dispose()); }
  if (gH2.length) { const m2 = new THREE.Mesh(mergeGeometries(gH2, false), hoja2); m2.castShadow = true; m2.userData.sinColision = true; G.add(m2); gH2.forEach((g) => g.dispose()); }

  const alf = lienzo(256, 70, (g, n) => {
    g.fillStyle = 'rgb(48,52,58)'; g.fillRect(0, 0, n, n);
    for (let i = 0; i < 256; i += 4) { g.fillStyle = `rgba(255,255,255,${0.03 + ((i * 7919) % 13) / 260})`; g.fillRect(i, 0, 2, n); }
    g.strokeStyle = 'rgb(200,168,93)'; g.lineWidth = 6; g.strokeRect(10, 10, n - 20, n - 20);
  }, true);
  alf.repeat.set(1, 1);
  const matAlf = new THREE.MeshStandardMaterial({ map: alf, roughness: 0.95, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
  const al = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.7), matAlf);
  al.rotation.x = -Math.PI / 2; al.position.set(23.3, ZP + 0.008, -11.5); al.receiveShadow = true; al.userData.sinColision = true; G.add(al);

  // ---- V150: luminarias lineales empotradas en la ALTURA REAL del cielorraso (doble altura Hall Z=5.36..5.39 m y vestibulo Ascensor B Z=2.51..2.54 m)
  const led = new THREE.MeshStandardMaterial({ color: 0xfff1d6, emissive: 0xffe2b0, emissiveIntensity: 2.2, roughness: 0.4 });
  for (const y of [9.0, 11.0, 13.0]) bx(12.0, 24.8, y - 0.035, y + 0.035, 5.36, 5.39, led, false);
  bx(10.12, 11.38, 8.94, 9.02, 2.51, 2.54, led, false);
  const luces = [];
  for (const [x, y, z, k, dist] of [
    [15.8, 11.4, 4.85, 8.5, 13.5],
    [22.4, 11.2, 4.85, 8.5, 13.5],
    [10.75, 9.0, 2.32, 3.8, 6.5],
  ]) {
    const L = new THREE.PointLight(0xffe4bc, k, dist, 2);
    L.position.set(x, z, -y); L.castShadow = false; G.add(L); luces.push(L);
  }
  if (mats.M_GoldBrass) { mats.M_GoldBrass.emissive = new THREE.Color(0.55, 0.38, 0.14); mats.M_GoldBrass.emissiveIntensity = 0.45; mats.M_GoldBrass.needsUpdate = true; }
  scene.add(G);
  return { grupo: G, bloqueos, luces };
}

// ---------------------------------------------------------------------------------------------------------------------
// Cierre de ranuras (tabiques que no se tocan, cuñas sin cerrar): altura tope por nivel para no perforar losas
// ---------------------------------------------------------------------------------------------------------------------
const ALTO_MAX_NIVEL = { SS: 2.44, PB: 2.48, EP: 2.54, P1: 2.68, P5: 2.68, P14: 2.38 };

export function crearRellenos({ datos, rellenos, mats }) {
  const G = new THREE.Group(); G.name = 'Rellenos_V137';
  const mt = mats.M_InteriorWall || mats.M_IvoryPlaster;
  const segs = (datos.interiores || []).map((d) => [d.p0[0], d.p0[1], d.p1[0], d.p1[1]]);
  const cercaDePuerta = (b) => segs.some(([ax, ay, bx, by]) => {
    const x0 = Math.min(ax, bx) - 0.15, x1 = Math.max(ax, bx) + 0.15, y0 = Math.min(ay, by) - 0.15, y1 = Math.max(ay, by) + 0.15;
    return b[1] > x0 && b[0] < x1 && b[3] > y0 && b[2] < y1;
  });
  const geos = []; let n = 0, omitidas = 0;
  // zonas con hojas de puerta animadas o jardin vertical/cornisa frontal: nunca se rellenan
  const libres = [[14.5, 15.4, 4.4, 6.35], [12.5, 13.05, 4.5, 6.45], [13.05, 14.65, 6.5, 6.9]];
  const enZonaLibre = (b) => (b[0] >= 28.0 && b[2] <= 0.85) || libres.some((z) => b[1] > z[0] && b[0] < z[1] && b[3] > z[2] && b[2] < z[3]);
  const dentroNucleo = (b) => Object.values(datos.nucleos || {}).some((c) => {
    const mx = (b[0] + b[1]) / 2, my = (b[2] + b[3]) / 2;
    return mx > c.x[0] - 0.02 && mx < c.x[1] + 0.02 && my > c.y[0] - 0.02 && my < c.y[1] + 0.02;
  });
  const poner = (b, z0, alto) => {
    const w = b[1] - b[0], d = b[3] - b[2]; if (w < 0.02 || d < 0.02) return;
    const g = new THREE.BoxGeometry(w, alto, d);
    g.translate((b[0] + b[1]) / 2, z0 + 0.04 + alto / 2, -(b[2] + b[3]) / 2);
    geos.push(g); n++;
  };
  for (const [nombre, N] of Object.entries(rellenos.niveles)) {
    const alto = Math.min(N.alto, ALTO_MAX_NIVEL[nombre] || 2.68);
    const niveles = nombre === 'P5' ? Array.from({ length: 12 }, (_, i) => datos.niveles['P' + (i + 2)]) : [N.z0];
    for (const b of N.cajas) {
      if (dentroNucleo(b) || enZonaLibre(b)) { omitidas++; continue; }
      if (nombre === 'P5' || nombre === 'P1') { if (cercaDePuerta(b)) { omitidas++; continue; } }
      for (const z0 of niveles) poner(b, z0, alto);
    }
  }
  if (geos.length) {
    const merged = mergeGeometries(geos, false); geos.forEach((g) => g.dispose());
    const mesh = new THREE.Mesh(merged, mt); mesh.castShadow = true; mesh.receiveShadow = true; mesh.name = 'Rellenos_ranuras'; G.add(mesh);
  }
  G.userData.informe = { cajas: n, omitidasPorPuerta: omitidas };
  return G;
}
