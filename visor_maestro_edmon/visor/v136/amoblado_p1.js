// Amoblamiento esencial del 2° PISO (P1, NPT +5,72) según el croquis PLANTA 2° PISO.pdf (3 unidades: A 68,82 / B 98,90 / C 217,00 m²).
// V150: removida la maceta flotante sobre la cornisa frente a la entrada pla(60, 250) [X=28.80, Y=5.62],
// removida la maceta del palier pla(515, 232), eliminadas las 2 parrillas duplicadas que chocaban con las barras del balcón,
// y corregida la posición de respaldos de sofás y cabeceras de camas (en el borde, no al medio).
import * as THREE from 'three';

const PX = 29.8;
const mx = (px) => 20.07 - (px - 320) / PX;
const my = (py) => 8.98 + (py - 350) / PX;
const Z0 = 5.73;

const M = (hex, r = 0.7, m = 0) => new THREE.MeshStandardMaterial({ color: hex, roughness: r, metalness: m });
const mat = {
  madera: M(0x8a6a48, 0.6), tela: M(0xd7c9b2, 0.9), tela2: M(0x9aa0a6, 0.9), cama: M(0xece6da, 0.85), cabecera: M(0x6d5236, 0.6),
  piedra: M(0xb5b2ab, 0.4), blanco: M(0xf2f2f0, 0.3, 0.1), acero: M(0x9aa3aa, 0.35, 0.7), negro: M(0x22262b, 0.5, 0.4),
  alfombra: M(0xcdbfa8, 0.95), planta: M(0x4f7a3c, 0.85), maceta: M(0x6b5a49, 0.8),
};

function caja(g, cx, cy, w, h, alto, mt, z0 = Z0) {
  const X = mx(cx), Y = my(cy), dx = w / PX, dy = h / PX;
  const m = new THREE.Mesh(new THREE.BoxGeometry(dx, alto, dy), mt);
  m.position.set(X, z0 + alto / 2, -Y); m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
  g.add(m); return m;
}

export function amoblarP1({ scene }) {
  const G = new THREE.Group(); G.name = 'Amoblado_P1_V144';
  const silla = (cx, cy) => caja(G, cx, cy, 15, 15, 0.45, mat.tela2);
  const mesa = (cx, cy, w = 62, h = 36) => {
    caja(G, cx, cy, w, h, 0.76, mat.madera);
    silla(cx - 16, cy - h / 2 - 9); silla(cx + 16, cy - h / 2 - 9);
    silla(cx - 16, cy + h / 2 + 9); silla(cx + 16, cy + h / 2 + 9);
  };
  const alfombra = (cx, cy, w, h) => caja(G, cx, cy, w, h, 0.012, mat.alfombra);
  // Respaldo ubicado limpiamente en el borde posterior del sofá (no cortando el asiento por el medio)
  const sofa = (cx, cy, w, h, alto = 0.84, dir = -1) => {
    caja(G, cx, cy, w, h, 0.42, mat.tela);
    if (w >= h) {
      const bh = h * 0.28;
      caja(G, cx, cy + dir * (h - bh) / 2, w, bh, alto, mat.tela);
    } else {
      const bw = w * 0.28;
      caja(G, cx + dir * (w - bw) / 2, cy, bw, h, alto, mat.tela);
    }
  };
  // Cabecera ubicada en el extremo de la cama (no cortando el colchón por el medio)
  const cama = (cx, cy, w, h, dir = -1) => {
    caja(G, cx, cy, w, h, 0.45, mat.cama);
    if (w >= h) {
      const bw = Math.min(8, w * 0.14);
      caja(G, cx + dir * (w - bw) / 2, cy, bw, h, 0.92, mat.cabecera, Z0);
    } else {
      const bh = Math.min(8, h * 0.14);
      caja(G, cx, cy + dir * (h - bh) / 2, w, bh, 0.92, mat.cabecera, Z0);
    }
  };
  const inodoro = (cx, cy) => caja(G, cx, cy, 14, 20, 0.4, mat.blanco);
  const lavabo = (cx, cy) => caja(G, cx, cy, 18, 12, 0.85, mat.blanco);
  const mesada = (cx, cy, w, h) => { caja(G, cx, cy, w, h, 0.88, mat.piedra); };
  const pla = (cx, cy) => {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.17, 0.4, 14), mat.maceta);
    m.position.set(mx(cx), Z0 + 0.2, -my(cy)); m.userData.sinColision = true; G.add(m);
    const f = new THREE.Mesh(new THREE.SphereGeometry(0.32, 12, 10), mat.planta);
    f.position.set(mx(cx), Z0 + 0.7, -my(cy)); f.userData.sinColision = true; G.add(f);
  };

  // ---------------- UNIDAD A (68,82 m²) — arriba-izquierda del croquis (X este, Y sur)
  mesa(135, 120);
  alfombra(120, 228, 100, 72); sofa(110, 198, 62, 26, 0.84, -1); caja(G, 125, 232, 32, 30, 0.4, mat.madera); sofa(172, 236, 22, 52, 0.84, 1);
  mesada(205, 125, 20, 88); caja(G, 205, 80, 20, 14, 1.9, mat.acero);
  inodoro(232, 258); lavabo(222, 238);
  inodoro(272, 98); lavabo(292, 100);
  cama(332, 108, 34, 58, -1); cama(368, 108, 34, 58, -1);

  // ---------------- UNIDAD B (98,90 m²) — abajo-izquierda
  mesa(140, 327);
  alfombra(125, 455, 100, 76); sofa(130, 403, 62, 26, 0.84, -1); caja(G, 135, 460, 32, 30, 0.4, mat.madera); sofa(182, 467, 22, 52, 0.84, 1);
  mesada(212, 455, 18, 112); caja(G, 212, 395, 18, 14, 1.9, mat.acero);
  mesada(278, 478, 18, 58);
  cama(318, 452, 60, 28, -1); cama(318, 484, 60, 28, -1);
  cama(452, 462, 46, 54, -1);
  inodoro(382, 327); lavabo(402, 337); inodoro(452, 327); lavabo(432, 337);
  mesa(262, 552, 64, 34);

  // ---------------- UNIDAD C (217,00 m²) — derecha del croquis (oeste)
  cama(627, 95, 60, 28, -1); cama(627, 152, 60, 28, -1);
  cama(838, 172, 70, 56, 1); caja(G, 806, 172, 14, 14, 0.5, mat.madera); caja(G, 870, 172, 14, 14, 0.5, mat.madera);
  inodoro(836, 88); lavabo(858, 92); inodoro(655, 215); lavabo(640, 235);
  cama(815, 345, 34, 56, -1); cama(858, 345, 34, 56, -1);
  mesa(665, 445, 66, 38); alfombra(665, 445, 110, 80);
  alfombra(835, 440, 120, 90); sofa(835, 395, 66, 24, 0.84, -1); sofa(770, 455, 22, 56, 0.84, -1); sofa(900, 440, 22, 56, 0.84, 1); caja(G, 832, 438, 32, 30, 0.4, mat.madera);
  mesada(587, 420, 22, 92); caja(G, 587, 365, 22, 14, 1.9, mat.acero);
  mesa(688, 545, 62, 34); pla(880, 555); // balcón interior seguro (X=1.28, Y=15.86)

  scene.add(G);
  return G;
}
