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

/** Reasigna al mármol negro los triángulos de PARED (normal ~horizontal) cuya cara mira al interior del hall PB. */
function revestirHall(raices, marmol) {
  const HALL = { x: [7.7, 25.4], y: [7.9, 13.95], z: [0.0, 5.6] };
  const NUCLEOS = [[18.9, 21.25, 7.8, 10.15], [7.65, 10.0, 7.8, 10.15]]; // A y B (interior de cabina/hueco)
  const MATS = new Set(['M_InteriorWall', 'M_ConcreteHA', 'M_IvoryPlaster', 'M_CeramicWhite', 'M_PorticoSand']);
  const v = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()], n = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3();
  let total = 0;
  const meshes = [];
  for (const r of raices) r && r.traverse((m) => { if (m.isMesh && m.geometry && m.geometry.index && m.material && MATS.has(m.material.name)) meshes.push(m); });
  for (const m of meshes) {
    m.updateWorldMatrix(true, false);
    const g = m.geometry, p = g.attributes.position, ix = g.index.array;
    const keep = [], mover = [];
    for (let t = 0; t < ix.length; t += 3) {
      for (let j = 0; j < 3; j++) v[j].fromBufferAttribute(p, ix[t + j]).applyMatrix4(m.matrixWorld);
      e1.subVectors(v[1], v[0]); e2.subVectors(v[2], v[0]); n.crossVectors(e1, e2).normalize();
      let ok = false;
      if (Math.abs(n.y) < 0.25) { // pared (y glTF = arriba)
        const cx = (v[0].x + v[1].x + v[2].x) / 3, cy = -(v[0].z + v[1].z + v[2].z) / 3, cz = (v[0].y + v[1].y + v[2].y) / 3;
        const px = cx + n.x * 0.12, py = cy - n.z * 0.12; // punto 12 cm delante de la cara (canon)
        const dentro = px > HALL.x[0] && px < HALL.x[1] && py > HALL.y[0] && py < HALL.y[1] && cz > HALL.z[0] && cz < HALL.z[1];
        const enNucleo = NUCLEOS.some((q) => px > q[0] && px < q[1] && py > q[2] && py < q[3]);
        ok = dentro && !enNucleo;
      }
      (ok ? mover : keep).push(ix[t], ix[t + 1], ix[t + 2]);
    }
    if (!mover.length) continue;
    // nueva malla solo con los triángulos movidos, en coordenadas de mundo, con UV planares (2 m por repetición)
    const pos = [], uv = [];
    for (let t = 0; t < mover.length; t += 3) {
      for (let j = 0; j < 3; j++) v[j].fromBufferAttribute(p, mover[t + j]).applyMatrix4(m.matrixWorld);
      e1.subVectors(v[1], v[0]); e2.subVectors(v[2], v[0]); n.crossVectors(e1, e2).normalize();
      for (let j = 0; j < 3; j++) { pos.push(v[j].x, v[j].y, v[j].z); const u = Math.abs(n.x) > Math.abs(n.z) ? -v[j].z : v[j].x; uv.push(u / 2.0, v[j].y / 2.0); }
    }
    const ng = new THREE.BufferGeometry();
    ng.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); ng.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); ng.computeVertexNormals();
    const nm = new THREE.Mesh(ng, marmol); nm.name = 'MarmolHall'; nm.receiveShadow = true; nm.userData.sinColision = true;
    g.setIndex(new THREE.BufferAttribute(new (ix.constructor)(keep), 1)); g.computeBoundingSphere();
    total += mover.length / 3;
    revestirHall.salida.add(nm);
  }
  return total;
}
revestirHall.salida = new THREE.Group(); revestirHall.salida.name = 'Marmol_Hall_V144';

export function aplicarPinesV139({ scene, hall, entorno, torre, parches, relleno }) {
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

  // V144 PIN #2 [P1]: césped en toda la terraza del 2° piso (bloque V144 al final)
  const cespedMat = new THREE.MeshStandardMaterial({ map: texCesped(), roughness: 0.92, metalness: 0.0 });

  // PIN #3 V140 [PB] — césped en toda la superficie (19.591, 17.118, 1.70)
  const cespedPB = new THREE.Mesh(new THREE.BoxGeometry(8.6, 0.06, 4.4), cespedMat);
  cespedPB.position.copy(c2g(19.591, 17.118, 1.70));
  cespedPB.receiveShadow = true;
  G.add(cespedPB);

  // PIN #4 V140 [PB] — tapar puerta con pared en (11.422, 11.41, 0.04)
  G.add(caja(11.33, 11.51, 10.65, 12.15, 0.0, 2.42, new THREE.MeshStandardMaterial({ color: 0xe6e0d6, roughness: 0.85 })));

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

  // V144 PIN #3: balcón mirador del entorno removido por el usuario

  // PIN #8 suprimido por usuario (21/12/2026) — cartel sobre el portico removido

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

  // PIN #10 [Terraza P14] — dos camastros solares movidos hacia adentro de la azotea (PIN #1 V140)
  const zT = 47.01;
  for (const dy of [-0.58, 0.58]) {
    const cg = new THREE.Group();
    cg.position.copy(c2g(22.4, 12.6 + dy, zT));
    const base = new THREE.Mesh(new THREE.BoxGeometry(2.05, 0.22, 0.72), madera);
    base.position.y = 0.22; base.castShadow = true;
    const colchon = new THREE.Mesh(new THREE.BoxGeometry(1.98, 0.09, 0.68), tela);
    colchon.position.y = 0.37;
    const resp = new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.08, 0.68), tela);
    resp.position.set(-0.68, 0.56, 0); resp.rotation.z = 0.48;
    cg.add(base, colchon, resp);
    G.add(cg);
  }

  // V144 PIN #1: cartel/marco del remate removido por el usuario

  // PIN #12 & PIN #14 — tira LED vertical doble en ambas cornisas (Z=5.72..47.01)
  for (const [cx, cy] of [[28.494, 0.292], [0.446, 0.305]]) {
    for (const off of [-0.07, 0.07]) {
      const strip = new THREE.Mesh(new THREE.BoxGeometry(0.055, 41.3, 0.055), ledMat);
      strip.position.copy(c2g(cx + off, cy - 0.04, 26.36));
      G.add(strip);
    }
  }

  // V144 PIN #5: revestimiento real del hall (bloque V144 al final)

  // PIN #5 [Entorno] — angostar Paseo Rocha (sector peatonal ~1.6 m, no pasa vehículo)
  const veredaMat = new THREE.MeshStandardMaterial({ color: 0x9b9f9a, roughness: 0.85 });
  const cespedR = new THREE.MeshStandardMaterial({ map: texCesped(), roughness: 0.92 });
  // Franja de vereda/verde a cada lado dejando paso peatonal central de ~1.6 m en Y=31.58
  G.add(caja(14, 46, 26.8, 30.78, -2.14, -2.06, cespedR, false));
  G.add(caja(14, 46, 32.38, 36.2, -2.14, -2.06, veredaMat, false));

  // PIN #1 V142 [PB] — tabique completo cerrando la abertura en (9.763, 10.963, 0.032)
  G.add(caja(9.66, 9.88, 9.80, 12.15, 0.0, 3.32, new THREE.MeshStandardMaterial({ color: 0xe6e0d6, roughness: 0.85 })));

  // PIN #13 [Entorno] — recortar fondo del edificio vecino Sur (Y < -0.2) para no obstruir área técnica de Torre Edmon
  // PIN #2 V142 [Entorno] — remover estructura gris irregular sobre escenario del anfiteatro (105.064, 16.735, -9.54)
  if (entorno) {
    retirarTriangulos(entorno, [
      { tag: 'vecino_sur_recorte', mat: null, caja: [9.5, 25.5, -10.5, -0.2, 0.2, 55.0] },
      { tag: 'anfi_gris_irregular', mat: null, caja: [98.0, 112.0, 9.5, 24.0, -9.2, 5.0] },
    ]);
  }

  // ===================== V144 =====================
  // PIN #2 [P1]: césped sobre toda la losa de la terraza del 2° piso (piso medido en NPT +5,70; x 0..16.7, y 17.1..20.3)
  const cespedTex = cespedMat.map; cespedTex.wrapS = cespedTex.wrapT = THREE.RepeatWrapping; cespedTex.repeat.set(5, 1.5);
  const cespedP1 = new THREE.Mesh(new THREE.BoxGeometry(16.8, 0.07, 3.2), cespedMat);
  cespedP1.position.copy(c2g(8.4, 18.7, 5.735)); cespedP1.receiveShadow = true; G.add(cespedP1);

  // PIN #4 [Entorno]: terraplén (relleno de terreno) bajo la plataforma mirador y bajo la escalera que baja a la costanera
  const terrMat = new THREE.MeshStandardMaterial({ map: texCesped(), roughness: 0.95, color: 0xb9c7a0 });
  terrMat.map.wrapS = terrMat.map.wrapT = THREE.RepeatWrapping; terrMat.map.repeat.set(0.35, 0.35);
  const perfil = new THREE.Shape();
  perfil.moveTo(43.0, -2.16); perfil.lineTo(49.0, -2.16); perfil.lineTo(51.6, -5.0); perfil.lineTo(55.0, -7.6); perfil.lineTo(58.0, -9.0); perfil.lineTo(58.0, -9.6); perfil.lineTo(43.0, -9.6); perfil.closePath();
  const geoT = new THREE.ExtrudeGeometry(perfil, { depth: 11.0, bevelEnabled: false });
  const terraplen = new THREE.Mesh(geoT, terrMat);
  terraplen.position.z = -36.5; // y canon 25.5 .. 36.5
  terraplen.receiveShadow = true; terraplen.userData.sinColision = true; G.add(terraplen);

  // PIN #5 [Hall PB]: TODAS las paredes y columnas del hall en mármol negro brillante veteado (reasigna triángulos reales, respeta tabiquería)
  const texMarmol = texCanvas(1024, 1024, (g, w, h) => {
    const bg = g.createLinearGradient(0, 0, w, h); bg.addColorStop(0, '#07080a'); bg.addColorStop(0.5, '#101215'); bg.addColorStop(1, '#08090b');
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.lineCap = 'round'; g.lineJoin = 'round';
    const vena = (x, y, ang, largo, ancho, col) => {
      g.strokeStyle = col; g.lineWidth = ancho; g.beginPath(); g.moveTo(x, y);
      for (let s = 0; s < largo; s++) { ang += (Math.random() - 0.5) * 0.5; x += Math.cos(ang) * 22; y += Math.sin(ang) * 22; g.lineTo(x, y); }
      g.stroke();
    };
    g.shadowColor = 'rgba(230,205,150,0.55)'; g.shadowBlur = 6;
    for (let i = 0; i < 14; i++) vena(Math.random() * w, Math.random() * h, -0.6 + Math.random() * 1.2, 40 + Math.random() * 30, 1.2 + Math.random() * 2.2, 'rgba(214,184,128,0.75)');
    g.shadowBlur = 3; g.shadowColor = 'rgba(255,255,255,0.35)';
    for (let i = 0; i < 50; i++) vena(Math.random() * w, Math.random() * h, -0.9 + Math.random() * 1.8, 25 + Math.random() * 40, 0.4 + Math.random() * 1.0, 'rgba(235,235,235,0.22)');
  });
  texMarmol.wrapS = texMarmol.wrapT = THREE.RepeatWrapping;
  const marmol = new THREE.MeshStandardMaterial({ map: texMarmol, roughness: 0.08, metalness: 0.3, envMapIntensity: 1.6 });
  marmol.name = 'M_MarmolNegroHall';
  const nHall = revestirHall([torre, parches && parches.grupo, relleno], marmol);
  scene.add(revestirHall.salida);

  // V145 [Hall PB]: tabique en L entre el lobby y las cocheras vecinas (PLANTA BAJA.pdf, registrado contra los núcleos A/B/servicio; coincide con los pines del usuario x≈11,4 e y≈10,9)
  const marmolMuro = (x0, x1, y0, y1) => { const m = caja(x0, x1, y0, y1, 0.04, 3.32, marmol); m.userData.sinColision = false; G.add(m); return m; };
  marmolMuro(11.32, 11.52, 10.20, 14.42);
  marmolMuro(9.92, 11.52, 10.20, 10.40);

  scene.add(G);
  return { grupo: G, bloqueos, informe: { triangulosMarmol: nHall } };
}
