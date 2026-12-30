// V155 · Detalle visual superior: texturas PBR procedurales 512px triplanares (maderas refinadas, lino, bouclé,
// algodón, travertino, aluminio cepillado fino #C3C7CA, mármol Calacatta) y vestido arquitectónico del Hall PB.
// Mantiene <= 5 luces en toda la escena (solo 1 PointLight cálida en el atrio doble altura; el resto LEDs emisivos).
import * as THREE from 'three';
import { cajaCanon } from './puertas.js';
import { mergeGeometries } from '../vendor/BufferGeometryUtils.js';

function semilla(s) { let a = s >>> 0; return () => ((a = (Math.imul(a, 1664525) + 1013904223) >>> 0) / 4294967296); }
function lienzo(n, relleno, pintar, srgb = false) {
  const c = document.createElement('canvas'); c.width = c.height = n;
  const g = c.getContext('2d', { willReadFrequently: true });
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
    for (let i = 0; i < 85; i++) mancha(g, n, R() * n, R() * n, 18 + R() * 58, R() > 0.5 ? 168 : 92, 0.035 + R() * 0.03);
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 5.5);
  }),
  hormigon: (n) => lienzo(n, 128, (g) => {
    const R = semilla(23);
    for (let i = 0; i < 120; i++) mancha(g, n, R() * n, R() * n, 12 + R() * 44, R() > 0.5 ? 165 : 94, 0.035 + R() * 0.04);
    for (let i = 0; i < 160; i++) { g.fillStyle = gris(92, 0.14 + R() * 0.12); g.beginPath(); g.arc(R() * n, R() * n, 0.5 + R() * 1.1, 0, 7); g.fill(); }
    for (let k = 0; k < 4; k++) {
      const yy = (k * n) / 4;
      g.fillStyle = gris(84, 0.26); g.fillRect(0, yy, n, 1.5);
      g.fillStyle = gris(162, 0.14); g.fillRect(0, yy + 1.5, n, 1.2);
    }
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 5);
  }),
  // V155: madera arquitectónica fina 512px (LUT 1D -> 6x más rápida, vetas longitudinales naturales suaves)
  madera: (n, tabla = 6, juntas = true) => lienzo(n, 128, (g) => {
    const R = semilla(31 + tabla), tono = [], junta = [], fase = [];
    for (let i = 0; i < tabla; i++) { tono.push(118 + R() * 24); junta.push(Math.floor(R() * n)); fase.push(R() * 6.28); }
    const alto = n / tabla, invN = (2 * Math.PI) / n;
    const sinX = new Float32Array(n), cosX2 = new Float32Array(n);
    for (let x = 0; x < n; x++) { sinX[x] = Math.sin(x * invN); cosX2[x] = Math.cos(x * 2 * invN); }
    const im = g.createImageData(n, n), d = im.data;
    for (let y = 0; y < n; y++) {
      const p = Math.min(tabla - 1, (y / alto) | 0), py = y - p * alto, ph = fase[p], tn = tono[p], jx = junta[p];
      const base1 = y * 5.5 * invN, base2 = y * 19 * invN, fib = Math.sin(y * 48 * invN + ph) * 2.2;
      const cph = Math.cos(ph), sph = Math.sin(ph), jOff = juntas ? (py < 1.6 ? -46 : (py < 2.8 ? 10 : 0)) : 0;
      const row = y * n * 4;
      for (let x = 0; x < n; x++) {
        const w1 = Math.sin(base1 + 0.55 * (sinX[x] * cph + cosX2[x] * 0.25 * sph));
        const w2 = Math.sin(base2 + 0.35 * cosX2[x]);
        let v = tn + 7.5 * w1 + 3.2 * w2 + fib + jOff + (R() - 0.5) * 4.2;
        if (juntas && (x === jx || x === jx + 1)) v -= 34;
        const iv = v < 0 ? 0 : (v > 255 ? 255 : v | 0);
        const o = row + x * 4; d[o] = d[o + 1] = d[o + 2] = iv; d[o + 3] = 255;
      }
    }
    g.putImageData(im, 0, 0);
  }),
  // V155: lino tejido para tapizados de sofás, sillas y banquetas (LUT 1D rápida)
  lino: (n) => lienzo(n, 128, (g) => {
    const R = semilla(101);
    const wx = new Float32Array(n), wy = new Float32Array(n);
    for (let i = 0; i < n; i++) { wx[i] = Math.sin((i * Math.PI) / 2.5) * 7.5; wy[i] = Math.sin((i * Math.PI) / 2.5) * 7.5; }
    const im = g.createImageData(n, n), d = im.data;
    for (let y = 0; y < n; y++) {
      const wfy = wy[y], row = y * n * 4;
      for (let x = 0; x < n; x++) {
        const weave = ((x + y) & 2) ? wx[x] * 0.85 + wfy * 0.35 : wfy * 0.85 + wx[x] * 0.35;
        const v = 128 + weave + (R() - 0.5) * 6;
        const iv = v < 0 ? 0 : (v > 255 ? 255 : v | 0);
        const o = row + x * 4; d[o] = d[o + 1] = d[o + 2] = iv; d[o + 3] = 255;
      }
    }
    g.putImageData(im, 0, 0);
  }),
  // V155: algodón/sarga suave para ropa de cama y pie de cama (LUT 1D rápida)
  algodon: (n) => lienzo(n, 128, (g) => {
    const R = semilla(113);
    const fx = new Float32Array(n), fy = new Float32Array(n), tw = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) { fx[i] = Math.cos((i * 4 * Math.PI) / n) * 2.5; fy[i] = Math.sin((i * 6 * Math.PI) / n) * 4.0; }
    for (let i = 0; i < n * 2; i++) tw[i] = Math.sin((i * Math.PI) / 3.0) * 5.5;
    const im = g.createImageData(n, n), d = im.data;
    for (let y = 0; y < n; y++) {
      const fyy = fy[y], row = y * n * 4;
      for (let x = 0; x < n; x++) {
        const v = 128 + tw[x + y] + fyy + fx[x] + (R() - 0.5) * 4.5;
        const iv = v < 0 ? 0 : (v > 255 ? 255 : v | 0);
        const o = row + x * 4; d[o] = d[o + 1] = d[o + 2] = iv; d[o + 3] = 255;
      }
    }
    g.putImageData(im, 0, 0);
  }),
  // V155: alfombra bouclé tejida en relieve (LUT 1D rápida)
  alfombra: (n) => lienzo(n, 128, (g) => {
    const R = semilla(127);
    const sx = new Float32Array(n), cy = new Float32Array(n), ry = new Float32Array(n);
    for (let i = 0; i < n; i++) { sx[i] = Math.sin(i * 0.9); cy[i] = Math.cos(i * 0.9) * 11; ry[i] = Math.sin((i * 2 * Math.PI) / 10) * 6.5; }
    const im = g.createImageData(n, n), d = im.data;
    for (let y = 0; y < n; y++) {
      const cyy = cy[y], ryy = ry[y], row = y * n * 4;
      for (let x = 0; x < n; x++) {
        const v = 128 + sx[x] * cyy + ryy + (R() - 0.5) * 10;
        const iv = v < 0 ? 0 : (v > 255 ? 255 : v | 0);
        const o = row + x * 4; d[o] = d[o + 1] = d[o + 2] = iv; d[o + 3] = 255;
      }
    }
    g.putImageData(im, 0, 0);
  }),
  baldosa: (n) => lienzo(n, 128, (g) => {
    const R = semilla(47), m = n / 2;
    for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
      const t = 123 + R() * 14; g.fillStyle = gris(t); g.fillRect(i * m, j * m, m, m);
      for (let k = 0; k < 6; k++) {
        g.strokeStyle = gris(t + (R() > 0.5 ? 24 : -24), 0.16); g.lineWidth = 0.9 + R() * 2.2;
        g.beginPath(); const x0 = i * m + R() * m, y0 = j * m + R() * m;
        g.moveTo(x0, y0); g.bezierCurveTo(x0 + R() * 90 - 45, y0 + R() * 90, x0 + R() * 140 - 70, y0 + R() * 110, x0 + R() * 160 - 80, y0 + R() * 160); g.stroke();
      }
    }
    g.fillStyle = gris(68, 0.72); for (let k = 0; k < 2; k++) { g.fillRect(k * m - 1.2, 0, 2.4, n); g.fillRect(0, k * m - 1.2, n, 2.4); }
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 5.5);
  }),
  piedra: (n) => lienzo(n, 128, (g) => {
    const R = semilla(59), filas = 4, ah = n / filas;
    for (let f = 0; f < filas; f++) {
      const ncol = 2, aw = n / ncol, off = (f % 2) * (aw / 2);
      for (let c = -1; c <= ncol; c++) {
        const t = 118 + R() * 22; g.fillStyle = gris(t); g.fillRect(c * aw + off, f * ah, aw, ah);
        mancha(g, n, c * aw + off + R() * aw, f * ah + R() * ah, 26 + R() * 28, R() > 0.5 ? 172 : 84, 0.12);
      }
    }
    g.fillStyle = gris(66, 0.72);
    for (let f = 0; f < filas; f++) {
      g.fillRect(0, f * ah - 1.2, n, 2.4);
      const aw = n / 2, off = (f % 2) * (aw / 2);
      for (let c = -1; c <= 2; c++) g.fillRect(c * aw + off - 1.2, f * ah, 2.4, ah);
    }
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 5.5);
  }),
  granito: (n) => lienzo(n, 128, (g) => {
    const R = semilla(71);
    for (let i = 0; i < 42; i++) mancha(g, n, R() * n, R() * n, 22 + R() * 54, R() > 0.5 ? 172 : 84, 0.065);
    pixeles(g, n, (x, y, v) => v + (R() > 0.94 ? (R() - 0.5) * 76 : (R() - 0.5) * 14));
  }),
  // V155: aluminio anodizado cepillado fino (sin patrón ajedrezado)
  cepillado: (n) => lienzo(n, 128, (g) => {
    const R = semilla(83), fila = new Float32Array(n); let a = 0;
    for (let y = 0; y < n; y++) { a = a * 0.72 + (R() - 0.5) * 18; fila[y] = a; }
    pixeles(g, n, (x, y) => 128 + fila[y] + (R() - 0.5) * 4 + 3 * Math.sin((2 * Math.PI * x * 2) / n));
  }),
  cesped: (n) => lienzo(n, 128, (g) => {
    const R = semilla(97);
    for (let i = 0; i < 240; i++) mancha(g, n, R() * n, R() * n, 10 + R() * 38, R() > 0.5 ? 190 : 68, 0.075 + R() * 0.055);
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 16);
  }),
  ladrillo: (n) => lienzo(n, 128, (g) => {
    const R = semilla(139), filas = 8, ah = n / filas, aw = n / 4;
    for (let f = 0; f < filas; f++) {
      const off = (f % 2) * (aw / 2);
      for (let c = -1; c <= 4; c++) {
        g.fillStyle = gris(110 + R() * 36);
        g.fillRect(c * aw + off + 1.5, f * ah + 1.5, aw - 3, ah - 3);
      }
    }
    pixeles(g, n, (x, y, v) => v + (R() - 0.5) * 8);
  }),
};

// V155: Especificaciones PBR calibradas (todos los materiales arquitectónicos + mobiliario + pisos + cielorraso luminoso)
const ESPEC = {
  M_IvoryPlaster: { t: 'yeso', tile: 2.2, f: 0.34, b: 0.0014, r: 0.16, color: '#eee5d5' },
  M_InteriorWall: { t: 'yeso', tile: 2.2, f: 0.24, b: 0.0009, r: 0.14, color: '#f3ede3', rough: 0.84, emissive: '#171512', emissiveIntensity: 0.22 },
  M_ConcreteHA: { t: 'hormigon', tile: 2.4, f: 0.52, b: 0.0014, r: 0.26, color: '#b4aea4' },
  M_AnfiStageFloor: { t: 'hormigon', tile: 2.8, f: 0.30, b: 0.0009, r: 0.20, color: '#bfb9ad', polyOff: true },
  // Cielorraso roble natural cálido con rebote luminoso interior (espacio lineal AgX calibrado -> evita techo oscuro!)
  M_OakCeiling: { t: 'madera', tile: 1.8, f: 0.40, b: 0.0008, r: 0.22, tabla: 8, color: '#dec3a0', rough: 0.56, emissive: '#947a5e', emissiveIntensity: 0.36, polyOff: true },
  M_PlacardWood: { t: 'madera', tile: 1.8, f: 0.42, b: 0.0006, r: 0.20, tabla: 4, color: '#b8946e', rough: 0.48 },
  M_WoodDoor: { t: 'madera', tile: 1.6, f: 0.44, b: 0.0007, r: 0.22, tabla: 4, color: '#9c734d', rough: 0.46 },
  M_WalnutWood: { t: 'madera', tile: 1.6, f: 0.48, b: 0.0007, r: 0.22, tabla: 6, color: '#6e4c32', rough: 0.38 },
  M_GymAccent: { t: 'madera', tile: 1.6, f: 0.45, b: 0.0008, r: 0.22, tabla: 6 },
  M_InteriorFloor: { t: 'madera', tile: 1.8, f: 0.52, b: 0.0008, r: 0.28, tabla: 8, color: '#c4a27c', rough: 0.40 },
  // Mobiliario y textiles de departamentos (antes eran bloques planos sin textura!)
  M_FabricSofa: { t: 'lino', tile: 0.42, f: 0.52, b: 0.0016, r: 0.16, color: '#dbd3c7', rough: 0.86 },
  M_FurnitureCream: { t: 'lino', tile: 0.48, f: 0.38, b: 0.0010, r: 0.14, color: '#e6dfd3', rough: 0.72 },
  M_BedLinen: { t: 'algodon', tile: 0.55, f: 0.34, b: 0.0012, r: 0.14, color: '#f3f0ea', rough: 0.84 },
  M_BedThrow: { t: 'algodon', tile: 0.45, f: 0.50, b: 0.0018, r: 0.18, color: '#9f8772', rough: 0.88 },
  M_RugWarm: { t: 'alfombra', tile: 0.55, f: 0.65, b: 0.0024, r: 0.18, color: '#bfb5a6', rough: 0.94 },
  M_GrillHearth: { t: 'ladrillo', tile: 0.85, f: 0.55, b: 0.0022, r: 0.24, color: '#584439', rough: 0.88 },
  M_CeramicWhite: { t: 'yeso', tile: 1.5, f: 0.12, b: 0.0003, r: 0.10, color: '#f5f4f0', rough: 0.16, metal: 0.04 },
  M_OvenGlass: { t: 'cepillado', tile: 0.6, f: 0.08, b: 0.0001, r: 0.08, color: '#14171c', rough: 0.08, metal: 0.55 },
  M_PoolDeck: { t: 'piedra', tile: 1.6, f: 0.54, b: 0.0012, r: 0.26, color: '#d7cfc1', rough: 0.68 },
  M_PromenadeStone: { t: 'piedra', tile: 1.5, f: 0.60, b: 0.0014, r: 0.28, color: '#cec7ba' },
  M_PorticoSand: { t: 'piedra', tile: 1.4, f: 0.58, b: 0.0018, r: 0.26, color: '#d5c6ad' },
  M_TerracottaTile: { t: 'baldosa', tile: 1.2, f: 0.62, b: 0.0022, r: 0.30 },
  M_PoolTile: { t: 'baldosa', tile: 0.75, f: 0.48, b: 0.0012, r: 0.18, color: '#78bfcd', rough: 0.22 },
  M_CounterStone: { t: 'granito', tile: 1.2, f: 0.44, b: 0.0005, r: 0.20, color: '#e3ddd3', rough: 0.22, metal: 0.04 },
  // Candado #2 V135: carpintería de aluminio anodizado natural (#C3C7CA) cepillado fino de alta definición
  M_AluarA40Black: { t: 'cepillado', tile: 0.65, f: 0.18, b: 0.0002, r: 0.18, color: '#c3c7ca', metal: 0.72, rough: 0.26 },
  M_ChampagneAlum: { t: 'cepillado', tile: 0.65, f: 0.20, b: 0.0002, r: 0.20, metal: 0.68, rough: 0.28 },
  M_GymFrame: { t: 'cepillado', tile: 0.65, f: 0.20, b: 0.0002, r: 0.20, metal: 0.68, rough: 0.28 },
  M_SteelAppliance: { t: 'cepillado', tile: 0.55, f: 0.26, b: 0.00025, r: 0.24, metal: 0.84, rough: 0.24 },
  M_BrushedSteel: { t: 'cepillado', tile: 0.55, f: 0.26, b: 0.00025, r: 0.24, metal: 0.86, rough: 0.22 },
  M_LogoRelieveMetal: { t: 'cepillado', tile: 0.45, f: 0.24, b: 0.0003, r: 0.22, color: '#e6b87a', metal: 0.82, rough: 0.22 },
  M_SteelRail: { t: 'cepillado', tile: 0.55, f: 0.20, b: 0.0002, r: 0.20, metal: 0.74, rough: 0.26 },
  M_BarrancaGrass: { t: 'cesped', tile: 3.0, f: 0.58, b: 0.0032, r: 0.20, color: '#537b3d' },
  M_Soil: { t: 'cesped', tile: 1.4, f: 0.70, b: 0.0055, r: 0.22, color: '#844d36' },
  M_RoadAsphalt: { t: 'granito', tile: 2.0, f: 0.36, b: 0.0012, r: 0.26, color: '#393e46' },
  M_BikePathRed: { t: 'granito', tile: 1.6, f: 0.30, b: 0.0009, r: 0.20, color: '#3b6e4c' },
};

const cacheTex = {};
function textura(tipo, tabla) {
  const k = tipo + (tabla || '');
  if (!cacheTex[k]) cacheTex[k] = tipo === 'madera' ? GEN.madera(512, tabla || 6) : GEN[tipo](512);
  return cacheTex[k];
}

export function mejorarMateriales(raices, renderer) {
  const aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const hechos = new Set(); let n = 0;
  for (const raiz of raices) raiz && raiz.traverse((o) => {
    if (!o.isMesh || !o.material) return;
    for (const m of (Array.isArray(o.material) ? o.material : [o.material])) {
      const e = ESPEC[m.name]; if (!e || hechos.has(m)) continue; hechos.add(m);
      const tex = textura(e.t, e.tabla); tex.anisotropy = aniso;
      if (e.color) m.color.set(e.color);
      if (e.metal !== undefined) { m.metalness = e.metal; m.envMapIntensity = Math.max(m.envMapIntensity || 1, 1.3); }
      if (e.rough !== undefined) m.roughness = e.rough;
      if (e.emissive) { m.emissive = new THREE.Color(e.emissive); m.emissiveIntensity = e.emissiveIntensity ?? 0.2; }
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
          roughnessFactor = clamp(roughnessFactor * mix(1.0, 0.65 + 0.75 * detT.g, uDetR), 0.05, 1.0);`)
          .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
          {
            float detH = dot(detT, vec3(0.3333));
            vec3 dq0 = dFdx(-vViewPosition), dq1 = dFdy(-vViewPosition);
            vec3 dR1 = cross(dq1, normal), dR2 = cross(normal, dq0);
            float dDet = dot(dq0, dR1) * faceDirection;
            vec3 dG = sign(dDet) * (dFdx(detH) * dR1 + dFdy(detH) * dR2) * uDetB * 42.0;
            normal = normalize(max(abs(dDet), 1e-5) * normal - dG);
          }`);
      };
      m.customProgramCacheKey = () => 'v155_' + m.name;
      m.needsUpdate = true; n++;
    }
  });
  return n;
}

// ---------------------------------------------------------------------------------------------------------------------
// Vestido del Hall de Entrada PB (V155):
// - Piso porcelanato Calacatta 120x120 pulido con junta fina en L hasta X=9.94 (umbral Ascensor B)
// - Banco tapizado con almohadones en relieve y cojines + mostrador con accesorios boutique y tira LED cálida inferior
// - Solo 1 PointLight cálida en el atrio doble altura (el resto son luminarias emisivas -> <= 5 luces en toda la escena)
// ---------------------------------------------------------------------------------------------------------------------
function cuadroPaisaje(w, h, semillaN, paleta) {
  const c = document.createElement('canvas'); c.width = 512; c.height = Math.round(512 * h / w); const g = c.getContext('2d');
  const R = semilla(semillaN); const H = c.height;
  const cielo = g.createLinearGradient(0, 0, 0, H * 0.62); cielo.addColorStop(0, paleta[0]); cielo.addColorStop(1, paleta[1]); g.fillStyle = cielo; g.fillRect(0, 0, 512, H);
  g.fillStyle = paleta[2]; g.beginPath(); g.arc(300 + R() * 80, H * 0.45, 38, 0, 7); g.fill();
  const rio = g.createLinearGradient(0, H * 0.58, 0, H); rio.addColorStop(0, paleta[3]); rio.addColorStop(1, paleta[4]); g.fillStyle = rio; g.fillRect(0, H * 0.58, 512, H);
  g.fillStyle = paleta[5]; g.beginPath(); g.moveTo(0, H * 0.6); for (let x = 0; x <= 512; x += 16) g.lineTo(x, H * (0.5 + 0.06 * Math.sin(x / 55 + semillaN) + R() * 0.02)); g.lineTo(512, H * 0.6); g.fill();
  g.fillStyle = 'rgba(255,255,255,0.22)'; for (let i = 0; i < 26; i++) g.fillRect(R() * 512, H * 0.62 + R() * H * 0.36, 30 + R() * 90, 1.6);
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

  // ---- V155: piso porcelanato Calacatta pulido gran formato con vetas suaves y juntas finas
  const marmol = lienzo(512, 232, (g, n) => {
    const R = semilla(5), m = n / 2;
    for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
      const t = 228 + R() * 10;
      g.fillStyle = `rgb(${t},${t - 4},${t - 10})`; g.fillRect(i * m, j * m, m, m);
      for (let k = 0; k < 9; k++) {
        g.strokeStyle = k % 3 === 0 ? 'rgba(165,148,124,0.22)' : 'rgba(130,126,120,0.18)';
        g.lineWidth = 0.8 + R() * 2.4; g.beginPath();
        const x0 = i * m + R() * m, y0 = j * m + R() * m;
        g.moveTo(x0, y0); g.bezierCurveTo(x0 + R() * 140 - 70, y0 + R() * 140 - 20, x0 + R() * 180 - 90, y0 + R() * 160, x0 + R() * 220 - 110, y0 + R() * 200); g.stroke();
      }
    }
    g.fillStyle = 'rgba(110,104,96,0.48)';
    for (let k = 0; k <= 2; k++) { g.fillRect(k * m - 1, 0, 2, n); g.fillRect(0, k * m - 1, n, 2); }
  }, true);
  marmol.repeat.set(1 / 2.4, 1 / 2.4);
  const shape = new THREE.Shape();
  shape.moveTo(9.94, FY0); shape.lineTo(FX1, FY0); shape.lineTo(FX1, FY1);
  shape.lineTo(FX0, FY1); shape.lineTo(FX0, 10.06); shape.lineTo(9.94, 10.06); shape.closePath();
  const a = nucleoA;
  const hole = new THREE.Path();
  hole.moveTo(a.x[0] - 0.05, a.y[0] - 0.2); hole.lineTo(a.x[1] + 0.05, a.y[0] - 0.2);
  hole.lineTo(a.x[1] + 0.05, a.y[1] + 0.05); hole.lineTo(a.x[0] - 0.05, a.y[1] + 0.05); hole.closePath();
  shape.holes.push(hole);
  const mgeo = new THREE.ShapeGeometry(shape);
  mgeo.rotateX(-Math.PI / 2);
  const matMarmol = new THREE.MeshStandardMaterial({ map: marmol, color: 0xffffff, roughness: 0.14, metalness: 0.04, envMapIntensity: 1.05, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  matMarmol.name = 'M_HallMarmol';
  const piso = new THREE.Mesh(mgeo, matMarmol); piso.position.y = ZP + 0.004; piso.receiveShadow = true; piso.userData.sinColision = true; G.add(piso);

  const laton = mats.M_GoldBrass || new THREE.MeshStandardMaterial({ color: 0xd4b078, metalness: 0.86, roughness: 0.24 });
  bx(10.10, FX1, FY0 + 0.30, FY0 + 0.33, ZP, ZP + 0.012, laton, false);
  bx(FX0, FX1, FY1 - 0.33, FY1 - 0.30, ZP, ZP + 0.012, laton, false);
  bx(FX1 - 0.33, FX1 - 0.30, FY0 + 0.3, FY1 - 0.3, ZP, ZP + 0.012, laton, false);
  bx(FX0 + 0.30, FX0 + 0.33, 10.15, FY1 - 0.3, ZP, ZP + 0.012, laton, false);

  const zoc = mats.M_ConcreteHA || mats.M_SteelAppliance;
  bx(FX0, FX1, FY1 - 0.035, FY1, ZP, ZP + 0.12, zoc, false);

  // ---- Cuadros con marco biselado en bronce cepillado montados sobre mármol negro veteado (Candado 3b)
  const bastidor = laton;
  const cuadros = [
    [12.6, 2.2, 1.45, 0.95, 3, ['#27415f', '#e9b27b', '#ffd9a0', '#2d6f86', '#173a52', '#2e4a3a']],
    [14.6, 2.2, 1.05, 0.95, 8, ['#35506b', '#f2c58c', '#fff0c8', '#397f93', '#1a4258', '#3b5a45']],
    [16.6, 2.2, 1.20, 0.95, 14, ['#5b3d5c', '#f0a36b', '#ffe3a8', '#2a6a88', '#143247', '#34503d']],
  ];
  for (const [cx, cz, w, h, s, pal] of cuadros) {
    bx(cx - w / 2 - 0.035, cx + w / 2 + 0.035, FY1 - 0.045, FY1 - 0.012, cz - h / 2 - 0.035, cz + h / 2 + 0.035, bastidor);
    const mt = new THREE.MeshStandardMaterial({ map: cuadroPaisaje(w, h, s, pal), roughness: 0.36 });
    mt.name = 'M_HallCuadro_' + s;
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mt);
    // Cara +Z glTF mirando al Sur hacia el interior del Hall (sin rotation.y = Math.PI que invertía la normal hacia el muro)
    p.position.set(cx, cz, -(FY1 - 0.052)); p.userData.sinColision = true; G.add(p);
  }

  const acero = mats.M_BrushedSteel || mats.M_SteelAppliance;
  const matOscuro = new THREE.MeshStandardMaterial({ color: 0x1b1e23, roughness: 0.32, metalness: 0.45 });
  const matCojin = new THREE.MeshStandardMaterial({ color: 0x9b7f60, roughness: 0.86 });
  // ---- Banco lounge Norte con almohadones segmentados, apoyabrazos y cojines decorativos
  const tela = mats.M_FabricSofa || mats.M_FurnitureCream;
  bx(13.0, 15.9, 13.15, 13.78, 0.14, 0.24, mats.M_WalnutWood || acero); // zócalo nogal suspendido
  for (let i = 0; i < 3; i++) {
    const x0 = 13.06 + i * 0.94, x1 = x0 + 0.90;
    bx(x0, x1, 13.16, 13.76, 0.24, 0.46, tela);
    bx(x0, x1, 13.60, 13.80, 0.46, 0.86, tela);
  }
  bx(13.0, 13.12, 13.15, 13.78, 0.04, 0.62, laton);
  bx(15.78, 15.90, 13.15, 13.78, 0.04, 0.62, laton);
  for (const px of [13.38, 15.52]) {
    const pil = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.32, 0.14), matCojin);
    pil.position.set(px, 0.61, -13.52); pil.rotation.set(-0.18, px < 14.4 ? 0.22 : -0.22, 0);
    pil.castShadow = true; pil.userData.sinColision = true; G.add(pil);
  }
  bloqueos.push({ x0: 13.0, x1: 15.9, z0: -13.80, z1: -13.15, yMin: -0.6, yMax: 1.2, activo: () => true });

  // ---- Accesorios boutique sobre el mostrador de recepción (X~19.2..22.5, Y~11.8..12.6, Z~1.05) + LED perimetral inferior
  const led = new THREE.MeshStandardMaterial({ color: 0xfff3dc, emissive: 0xffe4b5, emissiveIntensity: 2.6, roughness: 0.35 });
  // Lámpara escultórica de bronce + monitor recepción + jarrón cerámico
  const lampBase = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.13, 0.03, 14), laton);
  lampBase.position.set(22.25, 1.07, -12.15); lampBase.userData.sinColision = true; G.add(lampBase);
  const lampStem = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.34, 10), laton);
  lampStem.position.set(22.25, 1.24, -12.15); lampStem.userData.sinColision = true; G.add(lampStem);
  const lampShade = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.18, 0.14, 16), led);
  lampShade.position.set(22.25, 1.42, -12.15); lampShade.userData.sinColision = true; G.add(lampShade);
  // Pantalla de conserjería orientada hacia el recepcionista
  bx(20.65, 21.18, 12.22, 12.26, 1.12, 1.44, matOscuro, false);
  bx(20.88, 20.96, 12.20, 12.28, 1.05, 1.14, acero, false);
  // Tira LED cálida empotrada bajo el voladizo del mostrador de recepción (sin sobresalir por los extremos)
  bx(19.25, 22.35, 11.88, 11.92, 0.94, 0.965, led, false);

  const maceta = new THREE.MeshStandardMaterial({ color: 0x262a2f, roughness: 0.38, metalness: 0.28 });
  const hoja = mats.M_LeafBig || mats.M_TreeFoliage, hoja2 = mats.M_LeafBig2 || hoja, tierra = mats.M_Soil || maceta;
  const gH1 = [], gH2 = [];
  const baseLeafGeo = new THREE.SphereGeometry(1, 7, 5);
  for (const [px, py] of [[24.55, 8.75], [24.55, 13.25]]) {
    const cil = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.27, 0.62, 18), maceta); cil.position.set(px, ZP + 0.31, -py); cil.castShadow = true; cil.userData.sinColision = true; G.add(cil);
    const aro = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.015, 8, 24), laton); aro.rotation.x = Math.PI / 2; aro.position.set(px, ZP + 0.61, -py); aro.userData.sinColision = true; G.add(aro);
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
    g.fillStyle = 'rgb(44,48,54)'; g.fillRect(0, 0, n, n);
    for (let i = 0; i < 256; i += 4) { g.fillStyle = `rgba(255,255,255,${0.03 + ((i * 7919) % 13) / 260})`; g.fillRect(i, 0, 2, n); }
    g.strokeStyle = 'rgb(206,174,104)'; g.lineWidth = 6; g.strokeRect(10, 10, n - 20, n - 20);
  }, true);
  alf.repeat.set(1, 1);
  const matAlf = new THREE.MeshStandardMaterial({ map: alf, roughness: 0.95, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
  const al = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.7), matAlf);
  al.rotation.x = -Math.PI / 2; al.position.set(23.3, ZP + 0.008, -11.5); al.receiveShadow = true; al.userData.sinColision = true; G.add(al);

  // ---- Luminarias lineales empotradas en la altura real del cielorraso (Z=5.36..5.39 m y vestíbulo B Z=2.51..2.54 m)
  for (const y of [9.0, 11.0, 13.0]) bx(12.0, 24.8, y - 0.04, y + 0.04, 5.36, 5.39, led, false);
  bx(10.12, 11.38, 8.94, 9.02, 2.51, 2.54, led, false);
  // V155: una única PointLight cálida en el atrio doble altura (mantiene <= 5 luces en escena!)
  const L = new THREE.PointLight(0xffe8c6, 11.0, 18.0, 1.8);
  L.position.set(19.2, 4.75, -11.2); L.castShadow = false; G.add(L);
  const luces = [L];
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
