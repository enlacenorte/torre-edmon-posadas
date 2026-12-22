// Vehículos estacionados y numeración de módulos para las tres plantas de cocheras (SS −2,80 · PB ±0,00 · EP +2,80). V145.
import * as THREE from 'three';
import { BAYS } from './bays_v145.js';

const NIVEL_Z = { SS: -2.8, PB: 0.0, EP: 2.8 };
const PREFIJO = { SS: 'a', PB: 'b', EP: 'c' };
const COLORES = [0xf2f2f0, 0x1b1d20, 0x9da3a8, 0xb3261e, 0x1d3f6e, 0x58606a, 0xe8e2d2, 0x2c4a3a, 0x6b4a32, 0xcfd3d6, 0x101216, 0x7a1f27];
const rnd = (() => { let s = 20261222; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); })();

function auto(color, tipo) {
  const g = new THREE.Group();
  const lar = tipo === 'pickup' ? 5.2 : tipo === 'suv' ? 4.6 : 4.4, anc = tipo === 'pickup' ? 1.9 : 1.78;
  const pintura = new THREE.MeshStandardMaterial({ color, roughness: 0.35, metalness: 0.65 });
  const vidrio = new THREE.MeshStandardMaterial({ color: 0x0c1218, roughness: 0.08, metalness: 0.4 });
  const goma = new THREE.MeshStandardMaterial({ color: 0x0a0a0a, roughness: 0.9 });
  const llanta = new THREE.MeshStandardMaterial({ color: 0xb8bdc2, roughness: 0.3, metalness: 0.8 });
  const faro = new THREE.MeshStandardMaterial({ color: 0xfff1cf, emissive: 0xffe2a0, emissiveIntensity: 0.4 });
  const piloto = new THREE.MeshStandardMaterial({ color: 0x8a0f12, emissive: 0x6a0608, emissiveIntensity: 0.5 });
  const cuerpoH = tipo === 'suv' ? 0.75 : tipo === 'pickup' ? 0.72 : 0.62;
  const cuerpo = new THREE.Mesh(new THREE.BoxGeometry(lar, cuerpoH, anc), pintura); cuerpo.position.y = 0.28 + cuerpoH / 2; cuerpo.castShadow = true; g.add(cuerpo);
  const cabL = tipo === 'pickup' ? lar * 0.38 : lar * 0.55, cabH = tipo === 'suv' ? 0.62 : 0.5;
  const cab = new THREE.Mesh(new THREE.BoxGeometry(cabL, cabH, anc * 0.88), vidrio); cab.position.set(tipo === 'pickup' ? -lar * 0.16 : -lar * 0.02, 0.28 + cuerpoH + cabH / 2, 0); cab.castShadow = true; g.add(cab);
  const techo = new THREE.Mesh(new THREE.BoxGeometry(cabL * 0.82, 0.05, anc * 0.84), pintura); techo.position.set(cab.position.x, cab.position.y + cabH / 2 + 0.02, 0); g.add(techo);
  if (tipo === 'pickup') { const caja = new THREE.Mesh(new THREE.BoxGeometry(lar * 0.34, 0.22, anc * 0.94), pintura); caja.position.set(lar * 0.32, 0.28 + cuerpoH + 0.0, 0); g.add(caja); }
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    const r = new THREE.Mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.24, 14), goma); r.rotation.x = Math.PI / 2; r.position.set(sx * lar * 0.31, 0.33, sz * (anc / 2 - 0.08)); r.castShadow = true; g.add(r);
    const l = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.26, 10), llanta); l.rotation.x = Math.PI / 2; l.position.copy(r.position); g.add(l);
  }
  for (const sz of [-1, 1]) {
    const f = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.12, 0.34), faro); f.position.set(lar / 2 + 0.01, 0.28 + cuerpoH * 0.62, sz * anc * 0.33); g.add(f);
    const p = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.12, 0.3), piloto); p.position.set(-lar / 2 - 0.01, 0.28 + cuerpoH * 0.62, sz * anc * 0.33); g.add(p);
  }
  g.userData.largo = lar; g.userData.ancho = anc;
  return g;
}

function etiqueta(texto) {
  const c = document.createElement('canvas'); c.width = 128; c.height = 64; const g = c.getContext('2d');
  g.fillStyle = 'rgba(0,0,0,0)'; g.clearRect(0, 0, 128, 64);
  g.fillStyle = '#f4efe2'; g.font = 'bold 44px system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(texto, 64, 34);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.4), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; return m;
}

/** Coloca autos (~70% de los módulos, deterministas) y numera los módulos de SS/PB/EP. Grupo 'Cocheras_V145' con un subgrupo por nivel. */
export function poblarCocheras({ scene }) {
  const raiz = new THREE.Group(); raiz.name = 'Cocheras_V145';
  const conteo = {};
  for (const lv of ['SS', 'PB', 'EP']) {
    const G = new THREE.Group(); G.name = 'Cocheras_' + lv; raiz.add(G); let n = 0, autos = 0;
    for (const [cx, cy, w, l, eje] of BAYS[lv]) {
      n++;
      const z = NIVEL_Z[lv] + 0.035;
      const lab = etiqueta(PREFIJO[lv] + n); lab.position.set(cx, z + 0.01, -cy); if (eje === 'X') lab.rotation.z = Math.PI / 2; G.add(lab);
      if (rnd() > 0.72) continue; // algunos módulos quedan libres
      const tipo = rnd() < 0.18 ? 'pickup' : rnd() < 0.4 ? 'suv' : 'sedan';
      const a = auto(COLORES[Math.floor(rnd() * COLORES.length)], tipo);
      const largoMax = Math.max(3.8, l - 0.35), esc = Math.min(1, largoMax / a.userData.largo, (w - 0.35) / a.userData.ancho);
      a.scale.setScalar(Math.max(0.8, esc));
      a.position.set(cx + (rnd() - 0.5) * 0.12, z, -cy);
      // eje largo del auto = eje largo del módulo; frente hacia donde indica el signo aleatorio
      const adelante = rnd() > 0.5 ? 1 : -1;
      a.rotation.y = (eje === 'Y' ? (adelante > 0 ? Math.PI / 2 : -Math.PI / 2) : (adelante > 0 ? 0 : Math.PI));
      G.add(a); autos++;
    }
    conteo[lv] = { modulos: n, autos };
  }
  scene.add(raiz);
  return { grupo: raiz, conteo };
}
