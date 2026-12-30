// Amoblamiento boutique del 2° PISO (P1, NPT +5,72) según el croquis PLANTA 2° PISO.pdf (3 unidades: A 68,82 / B 98,90 / C 217,00 m²).
// V155: mobiliario multi-pieza de alta definición (patas estilizadas, apoyabrazos, almohadones, mesadas con bacha y anafe,
// heladeras dos puertas, camas con acolchado/almohadas y lámparas). Todas las piezas comparten materiales para batching en lote.js.
import * as THREE from 'three';

const PX = 29.8;
const mx = (px) => 20.07 - (px - 320) / PX;
const my = (py) => 8.98 + (py - 350) / PX;
const Z0 = 5.73;

const M = (hex, r = 0.7, m = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: hex, roughness: r, metalness: m, ...extra });
const mat = {
  madera: M(0x9c764e, 0.48),
  nogal: M(0x63452d, 0.44),
  tela: M(0xddd4c6, 0.86),
  tela2: M(0xb3aba0, 0.86),
  cojin: M(0xa67c5b, 0.88),
  cama: M(0xf3efe8, 0.84),
  pieCama: M(0x98826e, 0.88),
  cabecera: M(0x6f5338, 0.52),
  piedra: M(0xe0dad0, 0.26, 0.04),
  blanco: M(0xf5f4f0, 0.18, 0.04),
  acero: M(0xb8c0c6, 0.28, 0.80),
  negro: M(0x1b1e23, 0.32, 0.48),
  alfombra: M(0xc8bcab, 0.94),
  planta: M(0x477337, 0.84),
  maceta: M(0x4b433c, 0.72),
  laton: M(0xcda869, 0.28, 0.82),
  led: M(0xfff3dc, 0.35, 0, { emissive: 0xffe2b0, emissiveIntensity: 1.9 }),
};

function caja(g, cx, cy, w, h, alto, mt, z0 = Z0) {
  const X = mx(cx), Y = my(cy), dx = w / PX, dy = h / PX;
  const m = new THREE.Mesh(new THREE.BoxGeometry(dx, alto, dy), mt);
  m.position.set(X, z0 + alto / 2, -Y); m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
  g.add(m); return m;
}
function cajaM(g, X, Y, dx, dy, alto, mt, z0 = Z0) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(dx, alto, dy), mt);
  m.position.set(X, z0 + alto / 2, -Y); m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
  g.add(m); return m;
}

export function amoblarP1({ scene }) {
  const G = new THREE.Group(); G.name = 'Amoblado_P1_V155';

  // Silla comedor con patas estilizadas, asiento tapizado y respaldo separado
  const silla = (cx, cy, faceDir = 0) => {
    const X = mx(cx), Y = my(cy);
    for (const lx of [-0.18, 0.18]) for (const ly of [-0.17, 0.17]) {
      cajaM(G, X + lx, Y + ly, 0.035, 0.035, 0.43, mat.nogal, Z0);
    }
    cajaM(G, X, Y, 0.44, 0.42, 0.06, mat.tela2, Z0 + 0.42);
    const by = faceDir === 1 ? Y + 0.19 : faceDir === -1 ? Y - 0.19 : Y - 0.19;
    cajaM(G, X, by, 0.43, 0.05, 0.38, mat.tela2, Z0 + 0.48);
  };

  // Mesa comedor con tapa biselada, faldón, 4 patas y cuenco central
  const mesa = (cx, cy, w = 62, h = 36) => {
    const X = mx(cx), Y = my(cy), dx = w / PX, dy = h / PX;
    cajaM(G, X, Y, dx, dy, 0.055, mat.madera, Z0 + 0.71);
    cajaM(G, X, Y, dx - 0.14, dy - 0.14, 0.06, mat.nogal, Z0 + 0.65);
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) {
      cajaM(G, X + sx * (dx / 2 - 0.12), Y + sy * (dy / 2 - 0.10), 0.06, 0.06, 0.71, mat.nogal, Z0);
    }
    const bowl = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.09, 0.08, 12), mat.blanco);
    bowl.position.set(X, Z0 + 0.805, -Y); bowl.userData.sinColision = true; G.add(bowl);
    silla(cx - 16, cy - h / 2 - 9, -1); silla(cx + 16, cy - h / 2 - 9, -1);
    silla(cx - 16, cy + h / 2 + 9, 1); silla(cx + 16, cy + h / 2 + 9, 1);
  };

  const mesaRatona = (cx, cy, w = 32, h = 30) => {
    const X = mx(cx), Y = my(cy), dx = w / PX, dy = h / PX;
    cajaM(G, X, Y, dx, dy, 0.04, mat.piedra, Z0 + 0.36);
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) {
      cajaM(G, X + sx * (dx / 2 - 0.08), Y + sy * (dy / 2 - 0.08), 0.035, 0.035, 0.36, mat.negro, Z0);
    }
    // Bandeja decorativa + libro de arte
    cajaM(G, X - 0.12, Y + 0.06, 0.32, 0.24, 0.025, mat.madera, Z0 + 0.40);
    cajaM(G, X + 0.16, Y - 0.08, 0.26, 0.20, 0.03, mat.cojin, Z0 + 0.40);
  };

  const alfombra = (cx, cy, w, h) => caja(G, cx, cy, w, h, 0.015, mat.alfombra);

  // Sofá con patas de madera, base, almohadones divididos, respaldo en el borde, apoyabrazos y cojines
  const sofa = (cx, cy, w, h, alto = 0.84, dir = -1) => {
    const X = mx(cx), Y = my(cy), dx = w / PX, dy = h / PX;
    cajaM(G, X, Y, dx - 0.06, dy - 0.06, 0.14, mat.nogal, Z0 + 0.06); // bastidor suspendido
    cajaM(G, X, Y, dx, dy, 0.22, mat.tela, Z0 + 0.20); // asiento
    if (w >= h) {
      const bh = dy * 0.26;
      const by = Y + dir * (dy - bh) / 2;
      cajaM(G, X, by, dx, bh, alto - 0.40, mat.tela, Z0 + 0.40);
      // Apoyabrazos laterales
      cajaM(G, X - dx / 2 + 0.09, Y, 0.18, dy, 0.26, mat.tela, Z0 + 0.38);
      cajaM(G, X + dx / 2 - 0.09, Y, 0.18, dy, 0.26, mat.tela, Z0 + 0.38);
      // Cojines de acento
      for (const sx of [-dx * 0.30, dx * 0.30]) {
        cajaM(G, X + sx, by - dir * 0.12, 0.36, 0.13, 0.30, mat.cojin, Z0 + 0.42);
      }
    } else {
      const bw = dx * 0.26;
      const bx = X - dir * (dx - bw) / 2; // mx invierte signo X respecto a px
      cajaM(G, bx, Y, bw, dy, alto - 0.40, mat.tela, Z0 + 0.40);
      cajaM(G, X, Y - dy / 2 + 0.09, dx, 0.18, 0.26, mat.tela, Z0 + 0.38);
      cajaM(G, X, Y + dy / 2 - 0.09, dx, 0.18, 0.26, mat.tela, Z0 + 0.38);
      for (const sy of [-dy * 0.28, dy * 0.28]) {
        cajaM(G, bx + dir * 0.12, Y + sy, 0.13, 0.36, 0.30, mat.cojin, Z0 + 0.42);
      }
    }
  };

  // Cama con sommier madera, colchón, pie de cama, cabecera tapizada/madera y almohadas
  const cama = (cx, cy, w, h, dir = -1) => {
    const X = mx(cx), Y = my(cy), dx = w / PX, dy = h / PX;
    cajaM(G, X, Y, dx, dy, 0.22, mat.nogal, Z0 + 0.04);
    cajaM(G, X, Y, dx - 0.04, dy - 0.04, 0.24, mat.cama, Z0 + 0.26);
    if (w >= h) {
      const bw = Math.min(0.16, dx * 0.12);
      const hx = X - dir * (dx - bw) / 2;
      cajaM(G, hx, Y, bw, dy + 0.08, 0.98, mat.cabecera, Z0);
      // Pie de cama en el extremo opuesto + almohadas junto a cabecera
      cajaM(G, X + dir * dx * 0.26, Y, dx * 0.40, dy - 0.02, 0.035, mat.pieCama, Z0 + 0.50);
      const nPil = dy > 1.3 ? 2 : 1;
      for (let i = 0; i < nPil; i++) {
        const py = nPil === 2 ? Y + (i === 0 ? -dy * 0.22 : dy * 0.22) : Y;
        cajaM(G, hx + dir * 0.26, py, 0.34, Math.min(0.60, dy * 0.38), 0.12, mat.cama, Z0 + 0.50);
      }
    } else {
      const bh = Math.min(0.16, dy * 0.12);
      const hy = Y + dir * (dy - bh) / 2;
      cajaM(G, X, hy, dx + 0.08, bh, 0.98, mat.cabecera, Z0);
      cajaM(G, X, Y - dir * dy * 0.26, dx - 0.02, dy * 0.40, 0.035, mat.pieCama, Z0 + 0.50);
      const nPil = dx > 1.3 ? 2 : 1;
      for (let i = 0; i < nPil; i++) {
        const px = nPil === 2 ? X + (i === 0 ? -dx * 0.22 : dx * 0.22) : X;
        cajaM(G, px, hy - dir * 0.26, Math.min(0.60, dx * 0.38), 0.34, 0.12, mat.cama, Z0 + 0.50);
      }
    }
  };

  const mesaLuz = (cx, cy) => {
    const X = mx(cx), Y = my(cy);
    cajaM(G, X, Y, 0.46, 0.44, 0.48, mat.madera, Z0);
    const lBase = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.08, 0.18, 10), mat.laton);
    lBase.position.set(X, Z0 + 0.57, -Y); lBase.userData.sinColision = true; G.add(lBase);
    const lShade = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.12, 0.14, 12), mat.led);
    lShade.position.set(X, Z0 + 0.70, -Y); lShade.userData.sinColision = true; G.add(lShade);
  };

  const inodoro = (cx, cy) => {
    const X = mx(cx), Y = my(cy);
    cajaM(G, X, Y - 0.18, 0.40, 0.18, 0.78, mat.blanco, Z0);
    cajaM(G, X, Y + 0.08, 0.36, 0.42, 0.41, mat.blanco, Z0);
  };
  const lavabo = (cx, cy) => {
    const X = mx(cx), Y = my(cy);
    cajaM(G, X, Y, 0.62, 0.42, 0.40, mat.madera, Z0 + 0.44);
    cajaM(G, X, Y, 0.64, 0.44, 0.05, mat.blanco, Z0 + 0.84);
    cajaM(G, X, Y - 0.12, 0.04, 0.04, 0.16, mat.acero, Z0 + 0.89);
  };
  const mesada = (cx, cy, w, h) => {
    const X = mx(cx), Y = my(cy), dx = w / PX, dy = h / PX;
    cajaM(G, X, Y, dx - 0.03, dy - 0.02, 0.84, mat.madera, Z0);
    cajaM(G, X, Y, dx, dy, 0.05, mat.piedra, Z0 + 0.84);
    // Bacha + anafe vitrocerámico
    cajaM(G, X, Y - dy * 0.22, Math.min(0.42, dx * 0.68), Math.min(0.56, dy * 0.20), 0.02, mat.acero, Z0 + 0.885);
    cajaM(G, X, Y + dy * 0.20, Math.min(0.46, dx * 0.74), Math.min(0.58, dy * 0.22), 0.02, mat.negro, Z0 + 0.885);
  };
  const heladera2P = (cx, cy, w, h) => {
    const X = mx(cx), Y = my(cy), dx = w / PX, dy = h / PX;
    cajaM(G, X, Y, dx, dy, 1.92, mat.acero, Z0);
    cajaM(G, X, Y, dx + 0.02, 0.018, 1.88, mat.negro, Z0 + 0.02); // junta vertical 2 puertas
  };
  const pla = (cx, cy) => {
    const X = mx(cx), Y = my(cy);
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.18, 0.44, 14), mat.maceta);
    m.position.set(X, Z0 + 0.22, -Y); m.castShadow = true; m.userData.sinColision = true; G.add(m);
    for (const [ox, oy, oz, r] of [[0, 0.68, 0, 0.30], [0.14, 0.82, 0.08, 0.22], [-0.12, 0.78, -0.10, 0.24]]) {
      const f = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 1), mat.planta);
      f.position.set(X + ox, Z0 + oy, -Y + oz); f.castShadow = true; f.userData.sinColision = true; G.add(f);
    }
  };

  // ---------------- UNIDAD A (68,82 m²) — arriba-izquierda del croquis (X este, Y sur)
  mesa(135, 120);
  alfombra(120, 228, 100, 72); sofa(110, 198, 62, 26, 0.84, -1); mesaRatona(125, 232, 32, 30); sofa(172, 236, 22, 52, 0.84, 1);
  mesada(205, 125, 20, 88); heladera2P(205, 80, 20, 16);
  inodoro(232, 258); lavabo(222, 238);
  inodoro(272, 98); lavabo(292, 100);
  cama(332, 108, 34, 58, -1); cama(368, 108, 34, 58, -1);

  // ---------------- UNIDAD B (98,90 m²) — abajo-izquierda
  mesa(140, 327);
  alfombra(125, 455, 100, 76); sofa(130, 403, 62, 26, 0.84, -1); mesaRatona(135, 460, 32, 30); sofa(182, 467, 22, 52, 0.84, 1);
  mesada(212, 455, 18, 112); heladera2P(212, 395, 18, 16);
  mesada(278, 478, 18, 58);
  cama(318, 452, 60, 28, -1); cama(318, 484, 60, 28, -1);
  cama(452, 462, 46, 54, -1);
  inodoro(382, 327); lavabo(402, 337); inodoro(452, 327); lavabo(432, 337);
  mesa(262, 552, 64, 34);

  // ---------------- UNIDAD C (217,00 m²) — derecha del croquis (oeste)
  cama(627, 95, 60, 28, -1); cama(627, 152, 60, 28, -1);
  cama(838, 172, 70, 56, 1); mesaLuz(806, 172); mesaLuz(870, 172);
  inodoro(836, 88); lavabo(858, 92); inodoro(655, 215); lavabo(640, 235);
  cama(815, 345, 34, 56, -1); cama(858, 345, 34, 56, -1);
  mesa(665, 445, 66, 38); alfombra(665, 445, 110, 80);
  alfombra(835, 440, 120, 90); sofa(835, 395, 66, 24, 0.84, -1); sofa(770, 455, 22, 56, 0.84, -1); sofa(900, 440, 22, 56, 0.84, 1); mesaRatona(832, 438, 32, 30);
  mesada(587, 420, 22, 92); heladera2P(587, 365, 22, 16);
  mesa(688, 545, 62, 34); pla(880, 555);

  scene.add(G);
  return G;
}
