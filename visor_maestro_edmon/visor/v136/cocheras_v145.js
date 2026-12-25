// Vehículos estacionados, numeración de 55 módulos (22 SS + 17 PB + 16 EP) e iluminación de cocheras. V150.
// Materiales y geometrías compartidos (bajo impacto GPU), silueta automotriz estilizada y colisionadores suaves sin trabar pasillos.
import * as THREE from 'three';
import { BAYS } from './bays_v145.js';

const NIVEL_Z = { SS: -2.8, PB: 0.0, EP: 2.8 };
const PREFIJO = { SS: 'a', PB: 'b', EP: 'c' };
const COLORES = [0xf2f2f0, 0x1e2228, 0x9da3a8, 0xa8241c, 0x1d3f6e, 0x58606a, 0xe8e2d2, 0x2c4a3a, 0x6b4a32, 0xcfd3d6, 0x14171c, 0x7a1f27];
const rnd = (() => { let s = 20261222; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); })();

// Materiales compartidos globalmente (17 en lugar de ~198 duplicados)
const PINTURAS = COLORES.map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.28, metalness: 0.65 }));
const MAT_VIDRIO = new THREE.MeshStandardMaterial({ color: 0x0b1219, roughness: 0.08, metalness: 0.45 });
const MAT_GOMA = new THREE.MeshStandardMaterial({ color: 0x0f1012, roughness: 0.92, metalness: 0.0 });
const MAT_LLANTA = new THREE.MeshStandardMaterial({ color: 0xc2c7cc, roughness: 0.26, metalness: 0.82 });
const MAT_FARO = new THREE.MeshStandardMaterial({ color: 0xfff3d4, emissive: 0xffe4a6, emissiveIntensity: 0.55, roughness: 0.2 });
const MAT_PILOTO = new THREE.MeshStandardMaterial({ color: 0x941115, emissive: 0x74080a, emissiveIntensity: 0.55, roughness: 0.25 });
const MAT_PARAGOLPE = new THREE.MeshStandardMaterial({ color: 0x202328, roughness: 0.72, metalness: 0.15 });
const MAT_LUMI_COCH = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xfff8e8, emissiveIntensity: 1.5, roughness: 0.35 });

// Geometrías de ruedas compartidas
const GEO_GOMA = new THREE.CylinderGeometry(0.32, 0.32, 0.23, 14);
GEO_GOMA.rotateX(Math.PI / 2);
const GEO_LLANTA = new THREE.CylinderGeometry(0.19, 0.19, 0.245, 10);
GEO_LLANTA.rotateX(Math.PI / 2);
const GEO_ETIQUETA = new THREE.PlaneGeometry(0.84, 0.42);
GEO_ETIQUETA.rotateX(-Math.PI / 2);

function auto(pintura, tipo) {
  const g = new THREE.Group();
  const lar = tipo === 'pickup' ? 5.05 : tipo === 'suv' ? 4.55 : 4.35;
  const anc = tipo === 'pickup' ? 1.88 : 1.76;
  const cuerpoH = tipo === 'suv' ? 0.72 : tipo === 'pickup' ? 0.70 : 0.58;
  const baseY = 0.27;

  // Carrocería principal
  const cuerpo = new THREE.Mesh(new THREE.BoxGeometry(lar, cuerpoH, anc), pintura);
  cuerpo.position.y = baseY + cuerpoH / 2; cuerpo.castShadow = true; cuerpo.receiveShadow = true; g.add(cuerpo);

  // Paragolpes delantero y trasero (escala automotriz real)
  const parF = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.22, anc * 0.98), MAT_PARAGOLPE);
  parF.position.set(lar / 2 + 0.02, baseY + 0.12, 0); g.add(parF);
  const parR = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.22, anc * 0.98), MAT_PARAGOLPE);
  parR.position.set(-lar / 2 - 0.02, baseY + 0.12, 0); g.add(parR);

  // Cabina acristalada + techo metálico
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

  // 4 ruedas compartidas
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    const r = new THREE.Mesh(GEO_GOMA, MAT_GOMA);
    r.position.set(sx * lar * 0.31, 0.32, sz * (anc / 2 - 0.06)); r.castShadow = false; g.add(r);
    const l = new THREE.Mesh(GEO_LLANTA, MAT_LLANTA);
    l.position.copy(r.position); g.add(l);
  }
  // Ópticas delanteras y traseras
  for (const sz of [-1, 1]) {
    const f = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.13, 0.34), MAT_FARO);
    f.position.set(lar / 2 + 0.01, baseY + cuerpoH * 0.64, sz * anc * 0.32); g.add(f);
    const p = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.12, 0.30), MAT_PILOTO);
    p.position.set(-lar / 2 - 0.01, baseY + cuerpoH * 0.64, sz * anc * 0.32); g.add(p);
  }
  g.traverse((o) => { if (o.isMesh) o.userData.sinColision = true; });
  g.userData.largo = lar; g.userData.ancho = anc;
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

/** Coloca autos (~70% de los 55 módulos, deterministas), numera los 55 módulos y agrega tiras LED de techo en PB y EP. */
export function poblarCocheras({ scene }) {
  const raiz = new THREE.Group(); raiz.name = 'Cocheras_V145';
  const conteo = {}, bloqueos = [];

  for (const lv of ['SS', 'PB', 'EP']) {
    const G = new THREE.Group(); G.name = 'Cocheras_' + lv; raiz.add(G); let n = 0, autos = 0;
    for (const [cx, cy, w, l, eje] of BAYS[lv]) {
      n++;
      const z = NIVEL_Z[lv] + 0.032;
      // Numeración desplazada ligeramente hacia el acceso del módulo para quedar legible incluso con auto estacionado
      const lab = etiqueta(PREFIJO[lv] + n);
      lab.position.set(cx, z + 0.012, -cy);
      if (eje === 'X') lab.rotation.y = Math.PI / 2;
      G.add(lab);

      if (rnd() > 0.72) continue; // ~28% módulos libres para apreciar las marcas y numeración
      const tipo = rnd() < 0.18 ? 'pickup' : rnd() < 0.42 ? 'suv' : 'sedan';
      const a = auto(PINTURAS[Math.floor(rnd() * PINTURAS.length)], tipo);
      const largoMax = Math.max(3.6, l - 0.42);
      const anchoMax = Math.max(1.55, w - 0.38);
      const esc = Math.min(1, largoMax / a.userData.largo, anchoMax / a.userData.ancho);
      a.scale.setScalar(Math.max(0.78, esc));
      a.position.set(cx, z, -cy);
      const adelante = rnd() > 0.5 ? 1 : -1;
      a.rotation.y = (eje === 'Y' ? (adelante > 0 ? Math.PI / 2 : -Math.PI / 2) : (adelante > 0 ? 0 : Math.PI));
      G.add(a); autos++;

      // Colisionador AABB suave ligeramente reducido (0.18 m de margen) para no trabar pasillos de circulación
      const effL = a.userData.largo * a.scale.x * 0.5 - 0.18;
      const effW = a.userData.ancho * a.scale.x * 0.5 - 0.14;
      const hx = eje === 'X' ? Math.max(0.4, effL) : Math.max(0.4, effW);
      const hy = eje === 'X' ? Math.max(0.4, effW) : Math.max(0.4, effL);
      bloqueos.push({ x0: cx - hx, x1: cx + hx, z0: -(cy + hy), z1: -(cy - hy), yMin: NIVEL_Z[lv] - 0.3, yMax: NIVEL_Z[lv] + 1.8, activo: () => true });
    }
    conteo[lv] = { modulos: n, autos };
  }

  // Iluminación LED de techo en sectores de cocheras PB (techo Z=2.55) y EP (techo Z=5.40)
  const geoLed = new THREE.BoxGeometry(1.2, 0.035, 0.12);
  for (const [zCeil, xs, ys] of [
    [2.53, [-2.0, 2.5, 6.5], [1.5, 7.0, 12.5, 17.5]],
    [5.38, [-2.0, 2.5, 6.5, 15.0], [1.5, 7.0, 12.5, 17.5]],
  ]) {
    for (const xL of xs) for (const yL of ys) {
      const l = new THREE.Mesh(geoLed, MAT_LUMI_COCH);
      l.position.set(xL, zCeil, -yL); l.userData.sinColision = true;
      raiz.add(l);
    }
  }

  scene.add(raiz);
  return { grupo: raiz, conteo, bloqueos };
}
