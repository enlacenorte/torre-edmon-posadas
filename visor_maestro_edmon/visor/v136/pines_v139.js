// PINs V139 del usuario (21/12/2026). Se aplican en tiempo de ejecución sobre el visor Three.js.
// Coordenadas de entrada en canon (X, Y, Z = NPT) -> glTF (x=X, y=Z, z=-Y).
import * as THREE from 'three';
import { retirarTriangulos } from './puertas.js';

const c2g = (X, Y, Z) => new THREE.Vector3(X, Z, -Y);

function caja(x0, x1, y0, y1, z0, z1, mat, cast = true) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, z1 - z0, y1 - y0), mat);
  m.position.set((x0 + x1) / 2, (z0 + z1) / 2, -(y0 + y1) / 2);
  m.castShadow = cast;
  m.receiveShadow = true;
  return m;
}

function texCanvas(w, h, dibujar) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  dibujar(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function texCesped() {
  return texCanvas(256, 256, (g, w, h) => {
    g.fillStyle = '#3f6b2f'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 4500; i++) {
      const x = Math.random() * w, y = Math.random() * h;
      const v = 70 + Math.floor(Math.random() * 55);
      g.fillStyle = `rgb(${Math.floor(v * 0.55)},${v},${Math.floor(v * 0.38)})`;
      g.fillRect(x, y, 2, 4);
    }
  });
}

function texCuadro() {
  return texCanvas(512, 300, (g, w, h) => {
    const bg = g.createLinearGradient(0, 0, w, h);
    bg.addColorStop(0, '#f3efe6'); bg.addColorStop(1, '#dfd6c7');
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.fillStyle = '#1f2833'; g.fillRect(28, 30, 180, 240);
    g.fillStyle = '#c48f5a';
    g.beginPath(); g.arc(290, 148, 92, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#3d5a52';
    g.fillRect(340, 44, 130, 175);
    g.strokeStyle = '#d4af7a'; g.lineWidth = 4;
    g.beginPath(); g.moveTo(60, 230); g.lineTo(445, 70); g.stroke();
    g.fillStyle = '#e7dfd1';
    g.beginPath(); g.arc(170, 130, 42, 0, Math.PI * 2); g.fill();
  });
}

function texLetras(texto, sub = '') {
  return texCanvas(1024, 220, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#d7dce0';
    g.font = 'bold 104px Georgia, serif';
    g.fillText(texto, w / 2, sub ? h * 0.43 : h * 0.52);
    if (sub) {
      g.fillStyle = '#c9a66b';
      g.font = '600 34px system-ui, sans-serif';
      g.fillText(sub, w / 2, h * 0.78);
    }
  });
}

export function aplicarPinesV139({ scene, hall, entorno }) {
  const G = new THREE.Group();
  G.name = 'Pines_V139';
  const bloqueos = [];

  // PIN #1 [PB] — remover maceta/obstáculo que traba la circulación cerca de (11.411, 10.777, 0.04)
  if (hall && hall.grupo) {
    const p1 = c2g(11.411, 10.777, 0.04);
    const quitar = [];
    hall.grupo.traverse((n) => {
      if (!n.isMesh) return;
      const d = Math.hypot(n.position.x - p1.x, n.position.z - p1.z);
      if (d < 1.5 && n.position.y < 2.2) quitar.push(n);
    });
    for (const n of quitar) n.visible = false;
  }

  const alu = new THREE.MeshStandardMaterial({ color: 0xc3c7ca, metalness: 0.75, roughness: 0.28 });
  const oscuro = new THREE.MeshStandardMaterial({ color: 0x22262b, metalness: 0.65, roughness: 0.35 });
  const dorado = new THREE.MeshStandardMaterial({ color: 0xc9a66b, metalness: 0.8, roughness: 0.25 });
  const ledMat = new THREE.MeshStandardMaterial({ color: 0xfff0d4, emissive: 0xffd599, emissiveIntensity: 2.2, roughness: 0.2 });
  const vidrio = new THREE.MeshStandardMaterial({ color: 0xcde3ec, transparent: true, opacity: 0.38, roughness: 0.08, metalness: 0.1 });
  const madera = new THREE.MeshStandardMaterial({ color: 0x8b6239, roughness: 0.65 });
  const tela = new THREE.MeshStandardMaterial({ color: 0xefe9dc, roughness: 0.85 });

  // PIN #3 [P1] — agregar césped en (11.964, 19.131, 5.72)
  const cespedMat = new THREE.MeshStandardMaterial({ map: texCesped(), roughness: 0.92, metalness: 0.0 });
  const cesped = new THREE.Mesh(new THREE.BoxGeometry(5.2, 0.06, 3.6), cespedMat);
  cesped.position.copy(c2g(11.964, 19.131, 5.73));
  cesped.receiveShadow = true;
  G.add(cesped);

  // PIN #4 [PB] — gran cuadro moderno con marco en relieve e iluminación en (20.654, 13.94, 1.909)
  const qG = new THREE.Group();
  qG.position.copy(c2g(20.654, 13.90, 1.909));
  const marco = new THREE.Mesh(new THREE.BoxGeometry(2.6, 1.55, 0.08), oscuro);
  const lienzo = new THREE.Mesh(
    new THREE.PlaneGeometry(2.38, 1.33),
    new THREE.MeshStandardMaterial({ map: texCuadro(), roughness: 0.55 })
  );
  lienzo.position.z = 0.046;
  const barraLuz = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.045, 0.06), dorado);
  barraLuz.position.set(0, 0.88, 0.14);
  const tiraLuz = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.015, 0.02), ledMat);
  tiraLuz.position.set(0, 0.85, 0.14);
  const luzCuadro = new THREE.PointLight(0xffdfb0, 2.4, 4.5, 2);
  luzCuadro.position.set(0, 0.72, 0.35);
  qG.add(marco, lienzo, barraLuz, tiraLuz, luzCuadro);
  G.add(qG);

  // PIN #6 [Entorno] — postes bloqueadores de tránsito vehicular en calle (45.523, 26.607, -1.845)
  for (let i = -2; i <= 2; i++) {
    const px = 45.523 + i * 1.15;
    const poste = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.095, 0.92, 16), oscuro);
    poste.position.copy(c2g(px, 26.607, -1.845 + 0.46));
    poste.castShadow = true;
    const banda = new THREE.Mesh(new THREE.CylinderGeometry(0.088, 0.088, 0.09, 16), ledMat);
    banda.position.copy(c2g(px, 26.607, -1.845 + 0.78));
    G.add(poste, banda);
  }

  // PIN #7 [Entorno] — balcón mirador con barandas hacia la costanera (45.326, 30.701, -2.062)
  const bx = 45.326, by = 30.701, bz = -2.062;
  G.add(caja(bx - 2.6, bx + 2.6, by - 1.1, by + 1.1, bz - 0.18, bz + 0.04, new THREE.MeshStandardMaterial({ color: 0x9ea2a6, roughness: 0.7 })));
  G.add(caja(bx - 2.6, bx + 2.6, by + 1.04, by + 1.10, bz + 0.04, bz + 0.12, alu));
  G.add(caja(bx - 2.6, bx + 2.6, by + 1.05, by + 1.09, bz + 0.12, bz + 1.15, vidrio, false));
  G.add(caja(bx - 2.6, bx - 2.54, by - 1.1, by + 1.1, bz + 0.04, bz + 1.15, vidrio, false));
  G.add(caja(bx + 2.54, bx + 2.6, by - 1.1, by + 1.1, bz + 0.04, bz + 1.15, vidrio, false));

  // PIN #8 [Entorno] — letras metálicas en relieve "TORRE EDMON" sobre el pórtico de entrada (38.82, 11.816, 2.805)
  const cartelG = new THREE.Group();
  cartelG.position.copy(c2g(38.90, 11.816, 2.86));
  cartelG.rotation.y = Math.PI / 2;
  const fondoC = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.62, 0.08), oscuro);
  const txtC = new THREE.Mesh(
    new THREE.PlaneGeometry(3.25, 0.56),
    new THREE.MeshStandardMaterial({ map: texLetras('TORRE EDMON'), transparent: true, metalness: 0.85, roughness: 0.2 })
  );
  txtC.position.z = 0.05;
  const luzC = new THREE.Mesh(new THREE.BoxGeometry(3.25, 0.02, 0.03), ledMat);
  luzC.position.set(0, -0.32, 0.05);
  cartelG.add(fondoC, txtC, luzC);
  G.add(cartelG);

  // PIN #9 [Entorno] — pedestal de portero visor con botonera (38.753, 10.695, -0.05)
  const intG = new THREE.Group();
  intG.position.copy(c2g(38.753, 10.695, -0.05));
  const pie = new THREE.Mesh(new THREE.BoxGeometry(0.18, 1.24, 0.14), oscuro);
  pie.position.y = 0.62; pie.castShadow = true;
  const cab = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.34, 0.12), alu);
  cab.position.set(0.03, 1.22, 0); cab.rotation.z = -0.3;
  const visor = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.14, 0.09), new THREE.MeshStandardMaterial({ color: 0x102838, emissive: 0x3b8fb8, emissiveIntensity: 0.9 }));
  visor.position.set(0.09, 1.28, 0); visor.rotation.z = -0.3;
  const bot = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.10, 0.08), ledMat);
  bot.position.set(0.06, 1.13, 0); bot.rotation.z = -0.3;
  intG.add(pie, cab, visor, bot);
  G.add(intG);

  // PIN #10 [Terraza P14] — dos camastros solares en (25.265, 14.79, 47.01)
  const zT = 47.01;
  for (const dy of [-0.58, 0.58]) {
    const cg = new THREE.Group();
    cg.position.copy(c2g(25.265, 14.79 + dy, zT));
    const base = new THREE.Mesh(new THREE.BoxGeometry(2.05, 0.22, 0.72), madera);
    base.position.y = 0.22; base.castShadow = true;
    const colchon = new THREE.Mesh(new THREE.BoxGeometry(1.98, 0.09, 0.68), tela);
    colchon.position.y = 0.37;
    const resp = new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.08, 0.68), tela);
    resp.position.set(-0.68, 0.56, 0); resp.rotation.z = 0.48;
    cg.add(base, colchon, resp);
    G.add(cg);
  }

  // PIN #11 [Remate / Tanque] — gran logo TORRE EDMON con marco resaltado e iluminación LED (15.479, 6.85, 53.708)
  const logoG = new THREE.Group();
  logoG.position.copy(c2g(15.479, 6.85, 53.708));
  const lMarco = new THREE.Mesh(new THREE.BoxGeometry(6.4, 1.75, 0.22), oscuro);
  const lBorde = new THREE.Mesh(new THREE.BoxGeometry(6.62, 1.96, 0.10), ledMat);
  lBorde.position.z = -0.06;
  const lFace = new THREE.Mesh(
    new THREE.PlaneGeometry(6.1, 1.55),
    new THREE.MeshStandardMaterial({ map: texLetras('TORRE EDMON', 'POSADAS · COSTANERA'), transparent: true, emissive: 0xffe4b8, emissiveIntensity: 0.45, roughness: 0.3 })
  );
  lFace.position.z = 0.12;
  logoG.add(lBorde, lMarco, lFace);
  G.add(logoG);

  // PIN #12 & PIN #14 — tira LED vertical doble en ambas cornisas (Z=5.72..47.01)
  for (const [cx, cy] of [[28.494, 0.292], [0.446, 0.305]]) {
    for (const off of [-0.07, 0.07]) {
      const strip = new THREE.Mesh(new THREE.BoxGeometry(0.055, 41.3, 0.055), ledMat);
      strip.position.copy(c2g(cx + off, cy - 0.04, 26.36));
      G.add(strip);
    }
  }

  // PIN #5 [Entorno] — angostar Paseo Rocha (sector peatonal ~1.6 m, no pasa vehículo)
  const veredaMat = new THREE.MeshStandardMaterial({ color: 0x9b9f9a, roughness: 0.85 });
  const cespedR = new THREE.MeshStandardMaterial({ map: texCesped(), roughness: 0.92 });
  // Franja de vereda/verde a cada lado dejando paso peatonal central de ~1.6 m en Y=31.58
  G.add(caja(14, 46, 26.8, 30.78, -2.14, -2.06, cespedR, false));
  G.add(caja(14, 46, 32.38, 36.2, -2.14, -2.06, veredaMat, false));

  // PIN #13 [Entorno] — recortar fondo del edificio vecino Sur (Y < -0.2) para no obstruir área técnica de Torre Edmon
  if (entorno) {
    retirarTriangulos(entorno, [
      { tag: 'vecino_sur_recorte', mat: null, caja: [9.5, 25.5, -10.5, -0.2, 0.2, 55.0] },
    ]);
  }

  scene.add(G);
  return { grupo: G, bloqueos };
}
