// V137 · Detalle visual: texturas procedurales triplanares (sin imagenes externas), color y vestido del hall de entrada.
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
function mancha(g, n, x, y, r, v, a) { // circulo suave que se repite en los bordes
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
    for (let i = 0; i < 90; i++) mancha(g, n, R() * n, R() * n, 20 + R() * 70, R() > 0.5 ? 200 : 60, 0.05 + R() * 0.05);
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 9);
  }),
  hormigon: (n) => lienzo(n, 128, (g) => {
    const R = semilla(23);
    for (let i = 0; i < 220; i++) mancha(g, n, R() * n, R() * n, 10 + R() * 60, R() > 0.5 ? 215 : 55, 0.06 + R() * 0.08);
    for (let i = 0; i < 700; i++) { g.fillStyle = gris(40, 0.45 + R() * 0.3); g.beginPath(); g.arc(R() * n, R() * n, 0.6 + R() * 1.8, 0, 7); g.fill(); }
    for (let k = 0; k < 4; k++) { g.fillStyle = gris(35, 0.55); g.fillRect(0, (k * n) / 4, n, 3); g.fillStyle = gris(190, 0.25); g.fillRect(0, (k * n) / 4 + 3, n, 2); }
    for (let k = 0; k < 4; k++) for (const fx of [0.125, 0.625]) { g.fillStyle = gris(30, 0.7); g.beginPath(); g.arc(n * fx, (k * n) / 4 + n / 8, 5, 0, 7); g.fill(); }
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 7);
  }),
  madera: (n, tabla = 6, juntas = true) => lienzo(n, 128, (g) => {
    const R = semilla(31 + tabla), tono = [], junta = [];
    for (let i = 0; i < tabla; i++) { tono.push(112 + R() * 44); junta.push(Math.floor(R() * n)); }
    const alto = n / tabla; const fase = tono.map(() => R() * 6.28);
    pixeles(g, n, (x, y) => {
      const p = Math.min(tabla - 1, Math.floor(y / alto)), py = y - p * alto;
      let v = tono[p] + 15 * Math.sin((2 * Math.PI * (y * 9)) / n + 2.6 * Math.sin((2 * Math.PI * x * 2) / n + fase[p]))
        + 7 * Math.sin((2 * Math.PI * (y * 41)) / n + fase[p] * 2) + (R() - 0.5) * 10;
      if (py < 2.5) v -= 70; else if (py < 4) v += 16;
      if (juntas && (x === junta[p] || x === junta[p] + 1)) v -= 60;
      return v;
    });
  }),
  baldosa: (n) => lienzo(n, 128, (g) => {
    const R = semilla(47), m = n / 2;
    for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
      const t = 120 + R() * 22; g.fillStyle = gris(t); g.fillRect(i * m, j * m, m, m);
      for (let k = 0; k < 6; k++) { g.strokeStyle = gris(t + (R() > 0.5 ? 34 : -34), 0.22); g.lineWidth = 1 + R() * 3; g.beginPath(); const x0 = i * m + R() * m, y0 = j * m + R() * m; g.moveTo(x0, y0); g.bezierCurveTo(x0 + R() * 120 - 60, y0 + R() * 120, x0 + R() * 200 - 100, y0 + R() * 160, x0 + R() * 220 - 110, y0 + R() * 220); g.stroke(); }
      g.save(); g.beginPath(); g.rect(i * m, j * m, m, m); g.restore();
    }
    g.fillStyle = gris(28); for (let k = 0; k < 2; k++) { g.fillRect(k * m - 2, 0, 4, n); g.fillRect(0, k * m - 2, n, 4); }
    g.fillRect(n - 2, 0, 2, n); g.fillRect(0, n - 2, n, 2);
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 9);
  }),
  piedra: (n) => lienzo(n, 128, (g) => {
    const R = semilla(59), filas = 4, ah = n / filas;
    for (let f = 0; f < filas; f++) { const ncol = 2; const aw = n / ncol; const off = (f % 2) * (aw / 2);
      for (let c = -1; c <= ncol; c++) { const t = 112 + R() * 34; g.fillStyle = gris(t); g.fillRect(c * aw + off, f * ah, aw, ah);
        mancha(g, n, c * aw + off + R() * aw, f * ah + R() * ah, 30 + R() * 30, R() > 0.5 ? 190 : 70, 0.18); } }
    g.fillStyle = gris(32); for (let f = 0; f < filas; f++) { g.fillRect(0, f * ah - 2, n, 4); const aw = n / 2, off = (f % 2) * (aw / 2); for (let c = -1; c <= 2; c++) g.fillRect(c * aw + off - 2, f * ah, 4, ah); }
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 8);
  }),
  granito: (n) => lienzo(n, 128, (g) => {
    const R = semilla(71);
    for (let i = 0; i < 40; i++) mancha(g, n, R() * n, R() * n, 30 + R() * 80, R() > 0.5 ? 190 : 70, 0.09);
    pixeles(g, n, (x, y, v) => v + (R() > 0.93 ? (R() - 0.5) * 120 : (R() - 0.5) * 22));
  }),
  cepillado: (n) => lienzo(n, 128, (g) => {
    const R = semilla(83), fila = new Float32Array(n); let a = 0;
    for (let y = 0; y < n; y++) { a = a * 0.55 + (R() - 0.5) * 55; fila[y] = a; }
    pixeles(g, n, (x, y) => 128 + fila[y] + (R() - 0.5) * 12 + 10 * Math.sin((2 * Math.PI * x * 3) / n));
  }),
  cesped: (n) => lienzo(n, 128, (g) => {
    const R = semilla(97);
    for (let i = 0; i < 260; i++) mancha(g, n, R() * n, R() * n, 8 + R() * 50, R() > 0.5 ? 205 : 55, 0.09 + R() * 0.07);
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 22);
  }),
};

// material -> {tipo, tile (m por repeticion), fuerza (modula el albedo), bump (m de relieve), rug (modula la rugosidad), tinte opcional}
const ESPEC = {
  M_IvoryPlaster: { t: 'yeso', tile: 1.6, f: 0.55, b: 0.0025, r: 0.2, color: '#e9dfcd' },
  M_InteriorWall: { t: 'yeso', tile: 1.6, f: 0.45, b: 0.0018, r: 0.2, color: '#e7dccb' },
  M_ConcreteHA: { t: 'hormigon', tile: 2.0, f: 0.9, b: 0.0022, r: 0.35, color: '#a8a196' },
  M_OakCeiling: { t: 'madera', tile: 1.2, f: 0.95, b: 0.0035, r: 0.35, tabla: 6 },
  M_PlacardWood: { t: 'madera', tile: 1.2, f: 0.95, b: 0.003, r: 0.35, tabla: 4 },
  M_WoodDoor: { t: 'madera', tile: 1.2, f: 0.95, b: 0.003, r: 0.35, tabla: 4 },
  M_WalnutWood: { t: 'madera', tile: 1.2, f: 1.0, b: 0.003, r: 0.35, tabla: 6 },
  M_GymAccent: { t: 'madera', tile: 1.2, f: 0.9, b: 0.003, r: 0.35, tabla: 6 },
  M_InteriorFloor: { t: 'madera', tile: 1.2, f: 1.0, b: 0.0025, r: 0.45, tabla: 8, color: '#b4906a' },
  M_PoolDeck: { t: 'piedra', tile: 1.2, f: 0.85, b: 0.002, r: 0.4 },
  M_PromenadeStone: { t: 'piedra', tile: 1.2, f: 0.85, b: 0.002, r: 0.4 },
  M_PorticoSand: { t: 'piedra', tile: 1.2, f: 0.8, b: 0.004, r: 0.4 },
  M_TerracottaTile: { t: 'baldosa', tile: 1.2, f: 0.8, b: 0.004, r: 0.4 },
  M_PoolTile: { t: 'baldosa', tile: 0.9, f: 0.7, b: 0.003, r: 0.25 },
  M_CounterStone: { t: 'granito', tile: 1.0, f: 0.75, b: 0.0008, r: 0.25 },
  M_AluarA40Black: { t: 'cepillado', tile: 0.5, f: 0.5, b: 0.0006, r: 0.4, metal: 0.6 },
  M_ChampagneAlum: { t: 'cepillado', tile: 0.5, f: 0.5, b: 0.0006, r: 0.4, metal: 0.6 },
  M_GymFrame: { t: 'cepillado', tile: 0.5, f: 0.5, b: 0.0006, r: 0.4, metal: 0.6 },
  M_SteelAppliance: { t: 'cepillado', tile: 0.5, f: 0.6, b: 0.0005, r: 0.45, metal: 0.8 },
  M_BrushedSteel: { t: 'cepillado', tile: 0.5, f: 0.6, b: 0.0005, r: 0.45, metal: 0.85 },
  M_SteelRail: { t: 'cepillado', tile: 0.5, f: 0.5, b: 0.0004, r: 0.4, metal: 0.7 },
  M_BarrancaGrass: { t: 'cesped', tile: 2.5, f: 0.7, b: 0.006, r: 0.2 },
  M_Soil: { t: 'cesped', tile: 1.0, f: 0.9, b: 0.01, r: 0.2 },
};

const cacheTex = {};
function textura(tipo, tabla) {
  const k = tipo + (tabla || ''); if (!cacheTex[k]) cacheTex[k] = tipo === 'madera' ? GEN.madera(512, tabla || 6) : GEN[tipo](512); return cacheTex[k];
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
            normal = normalize(abs(dDet) * normal - dG);
          }`);
      };
      m.customProgramCacheKey = () => 'v137_' + m.name;
      m.needsUpdate = true; n++;
    }
  });
  return n;
}

// ---------------------------------------------------------------------------------------------------------------------
// Vestido del hall de entrada (PB). Coordenadas canon.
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
function placaTexto(txt, sub, w = 512, h = 128, fondo = '#0d1218', color = '#d9b878') {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  g.fillStyle = fondo; g.fillRect(0, 0, w, h); g.strokeStyle = color; g.lineWidth = 3; g.strokeRect(8, 8, w - 16, h - 16);
  g.fillStyle = color; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `600 ${sub ? 50 : 62}px Georgia, serif`; g.fillText(txt, w / 2, sub ? h * 0.38 : h / 2);
  if (sub) { g.font = '28px Arial, sans-serif'; g.fillStyle = '#9fb0c0'; g.fillText(sub, w / 2, h * 0.76); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

export function vestirHall({ scene, mats, nucleoA }) {
  const G = new THREE.Group(); G.name = 'Hall_V137';
  const bloqueos = [];
  const bx = (x0, x1, y0, y1, z0, z1, mt, sombra = true) => { const m = cajaCanon(x0, x1, y0, y1, z0, z1, mt); m.castShadow = sombra; m.receiveShadow = true; m.userData.sinColision = true; G.add(m); return m; };
  const FX0 = 11.45, FX1 = 25.30, FY0 = 8.02, FY1 = 14.00, ZP = 0.04;
  // ---- piso de marmol pulido con junta, dos tonos y cenefa de laton (con hueco bajo el nucleo del ascensor A)
  const marmol = lienzo(1024, 128, (g, n) => {
    const R = semilla(5), m = n / 4; // 4 x 4 losas de 1,2 m... (tile 4,8 m)
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
      const claro = (i + j) % 2 === 0, t = claro ? 218 : 186 + R() * 8; g.fillStyle = `rgb(${t},${t - 5},${t - 14})`; g.fillRect(i * m, j * m, m, m);
      g.strokeStyle = 'rgba(90,80,70,0.20)'; for (let k = 0; k < 9; k++) { g.lineWidth = 0.8 + R() * 2.6; g.beginPath(); const x0 = i * m + R() * m, y0 = j * m + R() * m; g.moveTo(x0, y0); g.bezierCurveTo(x0 + R() * 180 - 90, y0 + R() * 180 - 20, x0 + R() * 260 - 130, y0 + R() * 220, x0 + R() * 300 - 150, y0 + R() * 300); g.stroke(); }
    }
    g.fillStyle = 'rgba(60,54,48,0.85)'; for (let k = 0; k <= 4; k++) { g.fillRect(k * m - 2, 0, 4, n); g.fillRect(0, k * m - 2, n, 4); }
  }, true);
  marmol.repeat.set(1 / 4.8, 1 / 4.8);
  const shape = new THREE.Shape(); shape.moveTo(FX0, FY0); shape.lineTo(FX1, FY0); shape.lineTo(FX1, FY1); shape.lineTo(FX0, FY1); shape.closePath();
  const a = nucleoA; const hole = new THREE.Path(); hole.moveTo(a.x[0] - 0.05, a.y[0] - 0.2); hole.lineTo(a.x[1] + 0.05, a.y[0] - 0.2); hole.lineTo(a.x[1] + 0.05, a.y[1] + 0.05); hole.lineTo(a.x[0] - 0.05, a.y[1] + 0.05); hole.closePath(); shape.holes.push(hole);
  const mgeo = new THREE.ShapeGeometry(shape); // plano XY -> a glTF (x, z, -y)
  mgeo.rotateX(-Math.PI / 2); // y canon -> -z glTF
  const matMarmol = new THREE.MeshStandardMaterial({ map: marmol, color: 0xffffff, roughness: 0.16, metalness: 0.0, envMapIntensity: 0.6, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  matMarmol.name = 'M_HallMarmol';
  const piso = new THREE.Mesh(mgeo, matMarmol); piso.position.y = ZP + 0.004; piso.receiveShadow = true; piso.userData.sinColision = true; G.add(piso);
  const laton = mats.M_GoldBrass || mats.M_SteelAppliance;
  bx(FX0, FX1, FY0 + 0.30, FY0 + 0.33, ZP, ZP + 0.012, laton, false); bx(FX0, FX1, FY1 - 0.33, FY1 - 0.30, ZP, ZP + 0.012, laton, false);
  bx(FX1 - 0.33, FX1 - 0.30, FY0 + 0.3, FY1 - 0.3, ZP, ZP + 0.012, laton, false); bx(FX0 + 0.30, FX0 + 0.33, FY0 + 0.3, FY1 - 0.3, ZP, ZP + 0.012, laton, false);
  // zocalo oscuro perimetral (norte y oeste)
  const zoc = mats.M_ConcreteHA || mats.M_SteelAppliance;
  bx(FX0, FX1, FY1 - 0.035, FY1, ZP, ZP + 0.12, zoc, false);
  // ---- muro de listones de roble detras de recepcion (norte, oeste del cartel) con cuadros
  const matListon = (() => {
    const c = document.createElement('canvas'); c.width = 256; c.height = 256; const g = c.getContext('2d'); const R = semilla(13);
    for (let i = 0; i < 16; i++) { const t = 118 + R() * 30; g.fillStyle = `rgb(${t + 40},${t + 10},${t - 24})`; g.fillRect(i * 16, 0, 11, 256); g.fillStyle = 'rgb(30,20,12)'; g.fillRect(i * 16 + 11, 0, 5, 256); for (let k = 0; k < 40; k++) { g.fillStyle = `rgba(0,0,0,${0.05 + R() * 0.07})`; g.fillRect(i * 16 + R() * 10, R() * 256, 1, 18 + R() * 60); } }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.repeat.set(7, 1);
    const hb = document.createElement('canvas'); hb.width = 256; hb.height = 8; const gh = hb.getContext('2d'); gh.fillStyle = '#fff'; gh.fillRect(0, 0, 256, 8); for (let i = 0; i < 16; i++) { gh.fillStyle = '#000'; gh.fillRect(i * 16 + 11, 0, 5, 8); }
    const tb = new THREE.CanvasTexture(hb); tb.wrapS = tb.wrapT = THREE.RepeatWrapping; tb.repeat.set(7, 1);
    return new THREE.MeshStandardMaterial({ map: t, bumpMap: tb, bumpScale: 1.6, roughness: 0.55 });
  })();
  bx(FX0 + 0.05, 18.05, FY1 - 0.07, FY1 - 0.01, ZP, 3.35, matListon);
  bx(22.65, FX1 - 0.05, FY1 - 0.07, FY1 - 0.01, ZP, 3.35, matListon);
  const marco = mats.M_SteelAppliance;
  const cuadros = [[12.5, 2.2, 1.5, 0.95, 3, ['#27415f', '#e9b27b', '#ffd9a0', '#2d6f86', '#173a52', '#2e4a3a']], [14.6, 2.2, 1.0, 0.95, 8, ['#35506b', '#f2c58c', '#fff0c8', '#397f93', '#1a4258', '#3b5a45']], [16.6, 2.2, 1.2, 0.95, 14, ['#5b3d5c', '#f0a36b', '#ffe3a8', '#2a6a88', '#143247', '#34503d']]];
  for (const [cx, cz, w, h, s, pal] of cuadros) {
    bx(cx - w / 2 - 0.04, cx + w / 2 + 0.04, FY1 - 0.10, FY1 - 0.07, cz - h / 2 - 0.04, cz + h / 2 + 0.04, marco);
    const mt = new THREE.MeshStandardMaterial({ map: cuadroPaisaje(w, h, s, pal), roughness: 0.4 });
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mt); p.position.set(cx, cz, -(FY1 - 0.105)); p.rotation.y = 0; p.rotation.y = Math.PI; p.userData.sinColision = true; G.add(p);
  }
  const acero = mats.M_BrushedSteel || mats.M_SteelAppliance;
  // ---- mobiliario: banco tapizado frente a los listones, macetones con plantas junto al vidrio, alfombra de acceso
  const tela = mats.M_FabricSofa || mats.M_FurnitureCream;
  bx(13.0, 15.9, 13.15, 13.75, 0.04, 0.46, tela); bx(13.0, 15.9, 13.62, 13.80, 0.46, 0.84, tela); bx(13.0, 13.12, 13.15, 13.75, 0.04, 0.40, acero); bx(15.78, 15.90, 13.15, 13.75, 0.04, 0.40, acero);
  bloqueos.push({ x0: 13.0, x1: 15.9, z0: -13.80, z1: -13.15, yMin: -0.6, yMax: 1.2, activo: () => true });
  const maceta = new THREE.MeshStandardMaterial({ color: 0x2b2f33, roughness: 0.5, metalness: 0.2 });
  const hoja = mats.M_LeafBig || mats.M_TreeFoliage, hoja2 = mats.M_LeafBig2 || hoja, tierra = mats.M_Soil || maceta;
  for (const [px, py] of [[24.55, 8.75], [24.55, 13.25], [12.3, 11.0]]) {
    const cil = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.27, 0.62, 20), maceta); cil.position.set(px, ZP + 0.31, -py); cil.castShadow = true; cil.userData.sinColision = true; G.add(cil);
    const tie = new THREE.Mesh(new THREE.CylinderGeometry(0.31, 0.31, 0.03, 16), tierra); tie.position.set(px, ZP + 0.6, -py); tie.userData.sinColision = true; G.add(tie);
    const R = semilla(Math.floor(px * 100 + py * 10));
    for (let i = 0; i < 46; i++) { const ang = R() * 6.28, rr = R() * 0.24, h = 0.35 + R() * 1.0;
      const hj = new THREE.Mesh(new THREE.SphereGeometry(0.05 + R() * 0.035, 8, 6), i % 2 ? hoja : hoja2); hj.scale.set(1.5, 0.55, 0.9); hj.position.set(px + Math.cos(ang) * rr, ZP + 0.62 + h, -(py + Math.sin(ang) * rr)); hj.rotation.set(R() - 0.5, ang, (R() - 0.5) * 1.2); hj.castShadow = true; hj.userData.sinColision = true; G.add(hj); }
    bloqueos.push({ x0: px - 0.36, x1: px + 0.36, z0: -(py + 0.36), z1: -(py - 0.36), yMin: -0.6, yMax: 1.2, activo: () => true });
  }
  const alf = lienzo(256, 70, (g, n) => { g.fillStyle = 'rgb(48,52,58)'; g.fillRect(0, 0, n, n); for (let i = 0; i < 256; i += 4) { g.fillStyle = `rgba(255,255,255,${0.03 + ((i * 7919) % 13) / 260})`; g.fillRect(i, 0, 2, n); } g.strokeStyle = 'rgb(200,168,93)'; g.lineWidth = 6; g.strokeRect(10, 10, n - 20, n - 20); }, true);
  alf.repeat.set(1, 1);
  const matAlf = new THREE.MeshStandardMaterial({ map: alf, roughness: 0.95, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
  const al = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.7), matAlf); al.rotation.x = -Math.PI / 2; al.position.set(23.3, ZP + 0.008, -11.5); al.receiveShadow = true; al.userData.sinColision = true; G.add(al);
  // ---- luminarias lineales empotradas (emisivas) y aros dorados con brillo propio
  const led = new THREE.MeshStandardMaterial({ color: 0xfff1d6, emissive: 0xffe2b0, emissiveIntensity: 2.2, roughness: 0.4 });
  for (const y of [9.0, 11.0, 13.0]) bx(12.0, 24.8, y - 0.03, y + 0.03, 3.28, 3.31, led, false);
  const luces = [];
  for (const [x, y, z, k] of [[14.5, 11.0, 3.0, 5], [20.0, 12.0, 3.0, 6], [23.6, 9.4, 3.0, 5], [16.5, 8.7, 3.0, 4]]) { const L = new THREE.PointLight(0xffe0b4, k, 9.5, 2); L.position.set(x, z, -y); L.castShadow = false; G.add(L); luces.push(L); }
  if (mats.M_GoldBrass) { mats.M_GoldBrass.emissive = new THREE.Color(0.55, 0.38, 0.14); mats.M_GoldBrass.emissiveIntensity = 0.5; mats.M_GoldBrass.needsUpdate = true; }
  scene.add(G);
  return { grupo: G, bloqueos, luces };
}

// ---------------------------------------------------------------------------------------------------------------------
// Cierre de ranuras (tabiques que no se tocan, cuñas sin cerrar): cajas de piso a cielorraso detectadas por tools/rellenar_ranuras_v137.py
// ---------------------------------------------------------------------------------------------------------------------
export function crearRellenos({ datos, rellenos, mats }) {
  const G = new THREE.Group(); G.name = 'Rellenos_V137';
  const mt = mats.M_InteriorWall || mats.M_IvoryPlaster;
  // las aberturas reales (puertas interiores) nunca se rellenan
  const segs = (datos.interiores || []).map((d) => [d.p0[0], d.p0[1], d.p1[0], d.p1[1]]);
  const cercaDePuerta = (b) => segs.some(([ax, ay, bx, by]) => {
    const x0 = Math.min(ax, bx) - 0.15, x1 = Math.max(ax, bx) + 0.15, y0 = Math.min(ay, by) - 0.15, y1 = Math.max(ay, by) + 0.15;
    return b[1] > x0 && b[0] < x1 && b[3] > y0 && b[2] < y1;
  });
  const geos = []; let n = 0, omitidas = 0;
  // zonas con hojas de puerta horneadas que ahora se animan: nunca se rellenan
  const libres = [[14.5, 15.4, 4.4, 6.35], [12.5, 13.05, 4.5, 6.45], [13.05, 14.65, 6.5, 6.9]];
  const enZonaLibre = (b) => libres.some((z) => b[1] > z[0] && b[0] < z[1] && b[3] > z[2] && b[2] < z[3]);
  const dentroNucleo = (b) => Object.values(datos.nucleos || {}).some((c) => (b[0] + b[1]) / 2 > c.x[0] && (b[0] + b[1]) / 2 < c.x[1] && (b[2] + b[3]) / 2 > c.y[0] + 0.25 && (b[2] + b[3]) / 2 < c.y[1] - 0.25);
  const poner = (b, z0, alto) => {
    const w = b[1] - b[0], d = b[3] - b[2]; if (w < 0.02 || d < 0.02) return;
    const g = new THREE.BoxGeometry(w, alto, d); g.translate((b[0] + b[1]) / 2, z0 + 0.04 + alto / 2, -(b[2] + b[3]) / 2); geos.push(g); n++;
  };
  for (const [nombre, N] of Object.entries(rellenos.niveles)) {
    const niveles = nombre === 'P5' ? Array.from({ length: 12 }, (_, i) => datos.niveles['P' + (i + 2)]) : [N.z0];
    for (const b of N.cajas) {
      if (dentroNucleo(b) || enZonaLibre(b)) { omitidas++; continue; }
      if (nombre === 'P5' || nombre === 'P1') { if (cercaDePuerta(b)) { omitidas++; continue; } }
      for (const z0 of niveles) poner(b, z0, N.alto);
    }
  }
  if (geos.length) {
    const merged = mergeGeometries(geos, false); geos.forEach((g) => g.dispose());
    const mesh = new THREE.Mesh(merged, mt); mesh.castShadow = true; mesh.receiveShadow = true; mesh.name = 'Rellenos_ranuras'; G.add(mesh);
  }
  G.userData.informe = { cajas: n, omitidasPorPuerta: omitidas };
  return G;
}




