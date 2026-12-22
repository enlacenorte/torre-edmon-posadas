// Amoblamiento esencial del 2° PISO (P1, NPT +5,72) según el croquis PLANTA 2° PISO.pdf (3 unidades: A 68,82 / B 98,90 / C 217,00 m²).
// Coordenadas del croquis (px) -> canon (X oeste→este, Y sur→norte): X = 20.07 - (px-320)/29.8 ; Y = 8.98 + (py-350)/29.8
// (calibrado con ascensores A/B y de servicio, que aparecen en el croquis en (320,350), (655,350) y (555,240)).
import * as THREE from 'three';

const PX = 29.8;
const mx = (px) => 20.07 - (px - 320) / PX;
const my = (py) => 8.98 + (py - 350) / PX;
const Z0 = 5.73;

const M = (hex, r = 0.7, m = 0) => new THREE.MeshStandardMaterial({ color: hex, roughness: r, metalness: m });
const mat = {
  madera: M(0x8a6a48, 0.6), tela: M(0xd7c9b2, 0.9), tela2: M(0x9aa0a6, 0.9), cama: M(0xece6da, 0.85), cabecera: M(0x6d5236, 0.6),
  piedra: M(0xb5b2ab, 0.4), blanco: M(0xf2f2f0, 0.3, 0.1), acero: M(0x9aa3aa, 0.35, 0.7), negro: M(0x22262b, 0.5, 0.4),
  alfombra: M(0xcdbfa8, 0.95), planta: M(0x4f7a3c, 0.85), maceta: M(0x6b5a49, 0.8), parrilla: M(0x2b2e32, 0.5, 0.5),
};

function caja(g, cx, cy, w, h, alto, mt, z0 = Z0) {
  // (cx,cy) centro en px del croquis; w,h tamaño en px (w a lo largo de X del croquis, h a lo largo de Y)
  const X = mx(cx), Y = my(cy), dx = w / PX, dy = h / PX;
  const m = new THREE.Mesh(new THREE.BoxGeometry(dx, alto, dy), mt);
  m.position.set(X, z0 + alto / 2, -Y); m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
  g.add(m); return m;
}

export function amoblarP1({ scene }) {
  const G = new THREE.Group(); G.name = 'Amoblado_P1_V144';
  const silla = (cx, cy) => caja(G, cx, cy, 15, 15, 0.45, mat.tela2);
  const mesa = (cx, cy, w = 62, h = 36) => { caja(G, cx, cy, w, h, 0.76, mat.madera); silla(cx - 16, cy - h / 2 - 9); silla(cx + 16, cy - h / 2 - 9); silla(cx - 16, cy + h / 2 + 9); silla(cx + 16, cy + h / 2 + 9); };
  const alfombra = (cx, cy, w, h) => caja(G, cx, cy, w, h, 0.012, mat.alfombra);
  const sofa = (cx, cy, w, h, alto = 0.85) => { caja(G, cx, cy, w, h, 0.42, mat.tela); caja(G, cx, cy, w * (w > h ? 1 : 0.35), h * (w > h ? 0.35 : 1), alto, mat.tela); };
  const cama = (cx, cy, w, h) => { caja(G, cx, cy, w, h, 0.45, mat.cama); caja(G, cx, cy, w * (w > h ? 0.12 : 1), h * (w > h ? 1 : 0.12), 0.9, mat.cabecera, Z0); };
  const inodoro = (cx, cy) => caja(G, cx, cy, 14, 20, 0.4, mat.blanco);
  const lavabo = (cx, cy) => caja(G, cx, cy, 18, 12, 0.85, mat.blanco);
  const mesada = (cx, cy, w, h) => { caja(G, cx, cy, w, h, 0.88, mat.piedra); };
  const pla = (cx, cy) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.17, 0.4, 14), mat.maceta); m.position.set(mx(cx), Z0 + 0.2, -my(cy)); G.add(m); const f = new THREE.Mesh(new THREE.SphereGeometry(0.32, 12, 10), mat.planta); f.position.set(mx(cx), Z0 + 0.7, -my(cy)); G.add(f); };

  // ---------------- UNIDAD A (68,82 m²) — arriba-izquierda del croquis (X este, Y sur)
  mesa(135, 120);                                  // comedor
  alfombra(120, 228, 100, 72); sofa(110, 198, 62, 26); caja(G, 125, 232, 32, 30, 0.4, mat.madera); sofa(172, 236, 22, 52); // estar
  mesada(205, 125, 20, 88); caja(G, 205, 80, 20, 14, 1.9, mat.acero);        // cocina lineal + heladera
  inodoro(232, 258); lavabo(222, 238);                                       // toilette
  inodoro(272, 98); lavabo(292, 100);                                        // baño en suite
  cama(332, 108, 34, 58); cama(368, 108, 34, 58);                            // dormitorio 2 camas

  // ---------------- UNIDAD B (98,90 m²) — abajo-izquierda
  mesa(140, 327);                                                            // comedor
  alfombra(125, 455, 100, 76); sofa(130, 403, 62, 26); caja(G, 135, 460, 32, 30, 0.4, mat.madera); sofa(182, 467, 22, 52); // estar
  mesada(212, 455, 18, 112); caja(G, 212, 395, 18, 14, 1.9, mat.acero);      // cocina + heladera
  mesada(278, 478, 18, 58);                                                  // cocina del dormitorio lateral
  cama(318, 452, 60, 28); cama(318, 484, 60, 28);                            // dormitorio 2 camas
  cama(452, 462, 46, 54);                                                    // dormitorio principal (cabecera al este)
  inodoro(382, 327); lavabo(402, 337); inodoro(452, 327); lavabo(432, 337);  // baños
  mesa(262, 552, 64, 34);                                                    // balcón
  caja(G, 372, 548, 28, 50, 0.9, mat.parrilla);                              // parrilla

  // ---------------- UNIDAD C (217,00 m²) — derecha del croquis (oeste)
  cama(627, 95, 60, 28); cama(627, 152, 60, 28);                             // dormitorio superior 2 camas
  cama(838, 172, 70, 56); caja(G, 806, 172, 14, 14, 0.5, mat.madera); caja(G, 870, 172, 14, 14, 0.5, mat.madera); // master
  inodoro(836, 88); lavabo(858, 92); inodoro(655, 215); lavabo(640, 235);    // baños
  cama(815, 345, 34, 56); cama(858, 345, 34, 56);                            // dormitorio 2 camas
  mesa(665, 445, 66, 38); alfombra(665, 445, 110, 80);                       // comedor
  alfombra(835, 440, 120, 90); sofa(835, 395, 66, 24); sofa(770, 455, 22, 56); sofa(900, 440, 22, 56); caja(G, 832, 438, 32, 30, 0.4, mat.madera); // estar
  mesada(587, 420, 22, 92); caja(G, 587, 365, 22, 14, 1.9, mat.acero);       // cocina + heladera
  mesa(688, 545, 62, 34); caja(G, 600, 535, 24, 52, 0.9, mat.parrilla); pla(880, 555); // balcón
  pla(515, 232); pla(60, 250);

  scene.add(G);
  return G;
}
