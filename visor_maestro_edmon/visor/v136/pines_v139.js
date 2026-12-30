// PINs V139 / V150 del usuario. Se aplican en tiempo de ejecución sobre el visor Three.js.
// V150: escenario del Anfiteatro limpio (se conserva M_AnfiStageFloor intacto y se retira M_AnfiSlate flotante a Z=-8.75),
// tabique de mármol negro del Hall PB subido hasta la altura real del techo doble altura (5,40 m) y brazo al Ascensor B a 2,55 m,
// y eliminado el solape de césped P1 con ext_v146.js.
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

/** Reasigna al mármol negro los triángulos de PARED (normal ~horizontal) cuya cara mira al interior del hall PB y al vestíbulo del Ascensor B. */
function revestirHall(raices, marmol) {
  revestirHall.salida.clear();
  const HALL = { x: [7.7, 25.4], y: [7.9, 13.95], z: [0.0, 5.6] };
  const NUCLEOS = [[18.9, 21.25, 7.8, 10.15], [7.65, 10.0, 7.8, 10.15]];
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
      if (Math.abs(n.y) < 0.25) {
        const cx = (v[0].x + v[1].x + v[2].x) / 3, cy = -(v[0].z + v[1].z + v[2].z) / 3, cz = (v[0].y + v[1].y + v[2].y) / 3;
        const px = cx + n.x * 0.12, py = cy - n.z * 0.12;
        // V152: mármol negro estrictamente en Hall PB doble altura (X>=11.30, Z<5.6) y vestíbulo PB Ascensor B (Z<2.62), sin filtrar a cochera EP!
        const enHallDoble = px >= 11.30 && px < HALL.x[1] && py > HALL.y[0] && py < HALL.y[1] && cz > HALL.z[0] && cz < HALL.z[1];
        const enVestibuloB = px > HALL.x[0] && px < 11.38 && py > HALL.y[0] && py < 10.42 && cz > HALL.z[0] && cz < 2.62;
        const dentro = enHallDoble || enVestibuloB;
        const enNucleo = NUCLEOS.some((q) => px > q[0] && px < q[1] && py > q[2] && py < q[3]);
        ok = dentro && !enNucleo;
      }
      (ok ? mover : keep).push(ix[t], ix[t + 1], ix[t + 2]);
    }
    if (!mover.length) continue;
    const pos = [], uv = [];
    for (let t = 0; t < mover.length; t += 3) {
      for (let j = 0; j < 3; j++) v[j].fromBufferAttribute(p, mover[t + j]).applyMatrix4(m.matrixWorld);
      e1.subVectors(v[1], v[0]); e2.subVectors(v[2], v[0]); n.crossVectors(e1, e2).normalize();
      for (let j = 0; j < 3; j++) { pos.push(v[j].x, v[j].y, v[j].z); const u = Math.abs(n.x) > Math.abs(n.z) ? -v[j].z : v[j].x; uv.push(u / 2.0, v[j].y / 2.0); }
    }
    const ng = new THREE.BufferGeometry();
    ng.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); ng.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); ng.computeVertexNormals();
    const nm = new THREE.Mesh(ng, marmol); nm.name = 'MarmolHall'; nm.receiveShadow = true;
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

  const alu = new THREE.MeshStandardMaterial({ color: 0xc3c7ca, metalness: 0.72, roughness: 0.28 });
  const oscuro = new THREE.MeshStandardMaterial({ color: 0x22262b, metalness: 0.65, roughness: 0.35 });
  const dorado = new THREE.MeshStandardMaterial({ color: 0xc9a66b, metalness: 0.8, roughness: 0.25 });
  const ledMat = new THREE.MeshStandardMaterial({ color: 0xfff0d4, emissive: 0xffd599, emissiveIntensity: 2.2, roughness: 0.2 });
  const madera = new THREE.MeshStandardMaterial({ color: 0x8b6239, roughness: 0.65 });
  const tela = new THREE.MeshStandardMaterial({ color: 0xefe9dc, roughness: 0.85 });

  const cespedMat = new THREE.MeshStandardMaterial({ map: texCesped(), roughness: 0.92, metalness: 0.0 });
  cespedMat.map.wrapS = cespedMat.map.wrapT = THREE.RepeatWrapping; cespedMat.map.repeat.set(3, 1.5);

  // PIN #3 V140 [PB] — césped sobre losa exterior Norte PB
  const cespedPB = new THREE.Mesh(new THREE.BoxGeometry(8.6, 0.06, 4.4), cespedMat);
  cespedPB.position.copy(c2g(19.591, 17.118, 1.70));
  cespedPB.receiveShadow = true; cespedPB.userData.sinColision = true;
  G.add(cespedPB);

  // PIN #4 [PB] — gran cuadro moderno con marco en relieve e iluminación en pared Norte del hall
  const qG = new THREE.Group();
  qG.position.copy(c2g(20.654, 13.90, 1.95));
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
  qG.add(marco, lienzo, barraLuz, tiraLuz);
  qG.traverse((o) => { if (o.isMesh) o.userData.sinColision = true; });
  G.add(qG);

  // PIN #6 [Entorno] — postes bloqueadores de tránsito vehicular en calle (45.523, 26.607, -1.845)
  for (let i = -2; i <= 2; i++) {
    const px = 45.523 + i * 1.15;
    const poste = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.095, 0.92, 16), oscuro);
    poste.position.copy(c2g(px, 26.607, -1.845 + 0.46));
    poste.castShadow = true; poste.userData.sinColision = true;
    const banda = new THREE.Mesh(new THREE.CylinderGeometry(0.088, 0.088, 0.09, 16), ledMat);
    banda.position.copy(c2g(px, 26.607, -1.845 + 0.78)); banda.userData.sinColision = true;
    G.add(poste, banda);
  }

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
  intG.traverse((o) => { if (o.isMesh) o.userData.sinColision = true; });
  G.add(intG);

  // PIN #10 [Terraza P14] — dos camastros solares refinados en solárium Este + mesa auxiliar travertino/teca
  const zT = 47.01;
  const matTeca = new THREE.MeshStandardMaterial({ color: 0x9b6e42, roughness: 0.56 });
  const matToalla = new THREE.MeshStandardMaterial({ color: 0xc2b29c, roughness: 0.88 });
  for (const dy of [-0.62, 0.62]) {
    const cg = new THREE.Group();
    cg.position.copy(c2g(22.4, 12.6 + dy, zT));
    // Patas estilizadas + bastidor de teca
    for (const lx of [-0.88, 0.88]) for (const lz of [-0.30, 0.30]) {
      const leg = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.24, 0.06), matTeca);
      leg.position.set(lx, 0.12, lz); leg.castShadow = true; cg.add(leg);
    }
    const base = new THREE.Mesh(new THREE.BoxGeometry(2.06, 0.08, 0.74), matTeca);
    base.position.y = 0.25; base.castShadow = true; base.receiveShadow = true;
    const colchon = new THREE.Mesh(new THREE.BoxGeometry(1.42, 0.09, 0.68), tela);
    colchon.position.set(0.28, 0.335, 0); colchon.receiveShadow = true;
    const resp = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.085, 0.68), tela);
    resp.position.set(-0.66, 0.52, 0); resp.rotation.z = 0.46; resp.castShadow = true;
    const alm = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.065, 0.54, 10), matToalla);
    alm.rotation.x = Math.PI / 2; alm.position.set(-0.84, 0.69, 0);
    const toalla = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.025, 0.64), matToalla);
    toalla.position.set(0.62, 0.39, 0);
    cg.add(base, colchon, resp, alm, toalla);
    cg.traverse((o) => { if (o.isMesh) o.userData.sinColision = true; });
    G.add(cg);
  }
  // Mesa auxiliar redonda entre camastros
  const mAux = new THREE.Group();
  mAux.position.copy(c2g(22.1, 12.6, zT));
  const mTop = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.035, 16), new THREE.MeshStandardMaterial({ color: 0xe3ddd3, roughness: 0.32 }));
  mTop.position.y = 0.42; mTop.castShadow = true;
  const mPie = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.14, 0.41, 12), matTeca);
  mPie.position.y = 0.205;
  mAux.add(mTop, mPie);
  mAux.traverse((o) => { if (o.isMesh) o.userData.sinColision = true; });
  G.add(mAux);

  // PIN #12 & PIN #14 — tira LED vertical doble en ambas cornisas (Z=5.72..47.01)
  for (const [cx, cy] of [[28.494, 0.292], [0.446, 0.305]]) {
    for (const off of [-0.07, 0.07]) {
      const strip = new THREE.Mesh(new THREE.BoxGeometry(0.055, 41.3, 0.055), ledMat);
      strip.position.copy(c2g(cx + off, cy - 0.04, 26.36)); strip.userData.sinColision = true;
      G.add(strip);
    }
  }

  // PIN #5 [Entorno] — angostar Paseo Rocha (sector peatonal ~1.6 m, no pasa vehículo)
  const veredaMat = new THREE.MeshStandardMaterial({ color: 0x9b9f9a, roughness: 0.85 });
  const cespedR = new THREE.MeshStandardMaterial({ map: texCesped(), roughness: 0.92 });
  const pR1 = caja(14, 46, 26.8, 30.78, -2.14, -2.06, cespedR, false); pR1.userData.sinColision = true;
  const pR2 = caja(14, 46, 32.38, 36.2, -2.14, -2.06, veredaMat, false); pR2.userData.sinColision = true;
  G.add(pR1, pR2);

  // V152 [Anfiteatro Manuel Antonio Ramírez]:
  // Retirar la mancha beige superpuesta M_AnfiStageFloor (Z=-9.60..-9.54) y las losas/polígonos flotantes confusos
  // para dejar expuesta e intacta la losa original completa del escenario M_AnfiConcrete (Z=-9.60) en su diseño, forma y tamaño original.
  if (entorno) {
    retirarTriangulos(entorno, [
      { tag: 'vecino_sur_recorte', mat: null, caja: [9.5, 25.5, -10.5, -0.2, 0.2, 55.0] },
      // Retirar parche/mancha M_AnfiStageFloor que flotaba 6 cm encima de la losa original M_AnfiConcrete del escenario
      { tag: 'anfi_mancha_escenario', mat: 'M_AnfiStageFloor', caja: [88.5, 122.0, 11.0, 32.5, -9.65, -9.45] },
      // Retirar losa/visera gris flotante irregular de M_AnfiSlate (Z=-8.75) sobre el escenario
      { tag: 'anfi_losa_slate_sup', mat: 'M_AnfiSlate', caja: [76.0, 126.0, 4.0, 35.0, -9.45, 2.0] },
      // Retirar cualquier polígono suelto gris que sobresalga sobre la cubierta del escenario (-9.52..0.0)
      { tag: 'anfi_poligonos_confusos', mat: 'M_AnfiConcrete', caja: [87.0, 123.0, 11.0, 33.0, -9.52, -4.0] },
      // Retirar bote low-poly espurio frente a la barranca (X=24..31, Y=126..133)
      { tag: 'bote_espurio', mat: null, caja: [23.0, 32.0, 125.0, 134.0, -18.5, -13.0] },
    ]);
  }

  // V150 [P1]: franja de césped Norte del 2° piso SOLO donde no solapa con ext_v146 (X=10.0..16.8, evitando Z-fighting!)
  const cespedP1 = new THREE.Mesh(new THREE.BoxGeometry(6.8, 0.06, 3.2), cespedMat);
  cespedP1.position.copy(c2g(13.4, 18.7, 5.73)); cespedP1.receiveShadow = true; cespedP1.userData.sinColision = true;
  G.add(cespedP1);

  // PIN #4 [Entorno]: terraplén bajo la plataforma mirador y escalera a Costanera
  const terrMat = new THREE.MeshStandardMaterial({ map: texCesped(), roughness: 0.95, color: 0xb9c7a0 });
  terrMat.map.wrapS = terrMat.map.wrapT = THREE.RepeatWrapping; terrMat.map.repeat.set(0.35, 0.35);
  const perfil = new THREE.Shape();
  perfil.moveTo(43.0, -2.16); perfil.lineTo(49.0, -2.16); perfil.lineTo(51.6, -5.0); perfil.lineTo(55.0, -7.6); perfil.lineTo(58.0, -9.0); perfil.lineTo(58.0, -9.6); perfil.lineTo(43.0, -9.6); perfil.closePath();
  const geoT = new THREE.ExtrudeGeometry(perfil, { depth: 11.0, bevelEnabled: false });
  const terraplen = new THREE.Mesh(geoT, terrMat);
  terraplen.position.z = -36.5;
  terraplen.receiveShadow = true; terraplen.userData.sinColision = true; G.add(terraplen);

  // PIN #5 [Hall PB]: TODAS las paredes y columnas del hall en mármol Nero Marquina brillante veteado (Candado 3b, V155 PBR Physical)
  const texMarmol = texCanvas(1024, 1024, (g, w, h) => {
    const bg = g.createLinearGradient(0, 0, w, h); bg.addColorStop(0, '#0a0b0e'); bg.addColorStop(0.48, '#14161b'); bg.addColorStop(1, '#090a0d');
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    let s = 20261221;
    const rndM = () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296);
    // Nubes minerales sutiles de piedra natural
    for (let i = 0; i < 36; i++) {
      const rx = rndM() * w, ry = rndM() * h, rad = 90 + rndM() * 190;
      const gr = g.createRadialGradient(rx, ry, 0, rx, ry, rad);
      gr.addColorStop(0, rndM() > 0.5 ? 'rgba(38,40,46,0.22)' : 'rgba(6,7,9,0.28)');
      gr.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = gr; g.fillRect(rx - rad, ry - rad, rad * 2, rad * 2);
    }
    g.lineCap = 'round'; g.lineJoin = 'round';
    const vena = (x, y, ang, largo, ancho, col, blur = 4) => {
      g.save(); g.shadowColor = col; g.shadowBlur = blur;
      g.strokeStyle = col; g.lineWidth = ancho; g.beginPath(); g.moveTo(x, y);
      for (let k = 0; k < largo; k++) {
        ang += (rndM() - 0.5) * 0.42;
        x += Math.cos(ang) * 18; y += Math.sin(ang) * 18;
        g.lineTo(x, y);
        if (k % 12 === 6 && ancho > 1.1) {
          g.stroke();
          // micro-ramificación natural
          g.beginPath(); g.moveTo(x, y);
          let bx = x, by = y, ba = ang + (rndM() > 0.5 ? 0.55 : -0.55);
          g.lineWidth = ancho * 0.45;
          for (let j = 0; j < 7; j++) { ba += (rndM() - 0.5) * 0.4; bx += Math.cos(ba) * 12; by += Math.sin(ba) * 12; g.lineTo(bx, by); }
          g.stroke();
          g.beginPath(); g.lineWidth = ancho; g.moveTo(x, y);
        }
      }
      g.stroke(); g.restore();
    };
    // Vetas principales blancas calcita + acentos dorados cálidos sutiles
    for (let i = 0; i < 12; i++) vena(rndM() * w, rndM() * h, -0.55 + rndM() * 1.1, 38 + rndM() * 28, 1.3 + rndM() * 1.9, 'rgba(232,226,214,0.44)', 5);
    for (let i = 0; i < 9; i++) vena(rndM() * w, rndM() * h, -0.65 + rndM() * 1.3, 32 + rndM() * 26, 0.9 + rndM() * 1.4, 'rgba(216,184,126,0.52)', 4);
    for (let i = 0; i < 42; i++) vena(rndM() * w, rndM() * h, -0.9 + rndM() * 1.8, 20 + rndM() * 32, 0.4 + rndM() * 0.7, 'rgba(220,224,230,0.18)', 2);
  });
  texMarmol.wrapS = texMarmol.wrapT = THREE.RepeatWrapping; texMarmol.anisotropy = 8;
  const marmol = new THREE.MeshPhysicalMaterial({
    map: texMarmol, roughness: 0.11, metalness: 0.10, clearcoat: 0.85, clearcoatRoughness: 0.08, envMapIntensity: 1.65,
  });
  marmol.name = 'M_MarmolNegroHall';
  const nHall = revestirHall([torre, parches && parches.grupo, relleno], marmol);
  scene.add(revestirHall.salida);

  // V150 [Hall PB — Candado #3b]: revestir en mármol negro veteado las 4 columnas estructurales del Hall PB (Z=0.04..5.40 m)
  // y retirar los 2 matafuegos flotantes de EP (Z=3.64..4.12 m) que quedaban colgando en el aire de la doble altura del Hall.
  if (torre) {
    retirarTriangulos(torre, [
      { tag: 'hall_matafuegos_flotantes_ep', mat: 'M_FireRed', caja: [11.4, 25.3, 8.0, 14.0, 2.75, 5.40] },
    ]);
  }
  const colsHall = [
    [14.258, 14.569, 9.369, 10.081],   // columna central Sur del Hall
    [14.328, 14.563, 13.579, 14.080],  // columna central Norte del Hall
    [17.700, 17.967, 13.941, 14.080],  // pilastra Norte intermedia
    [22.799, 23.161, 13.941, 14.080],  // pilastra Norte Este
  ];
  for (const [x0, x1, y0, y1] of colsHall) {
    const colM = caja(x0, x1, y0, y1, 0.04, 5.40, marmol);
    colM.userData.sinColision = true;
    G.add(colM);
  }

  // V150 [Hall PB]: tabique en L en mármol negro con ALTURAS EXACTAS DE TECHO:
  // - Tramo Norte (X=11.32..11.52, Y=10.06..14.42): sube hasta Z = 5.40 m (techo real doble altura del Hall, cero hueco arriba!)
  // - Brazo del vestíbulo hacia Ascensor B (X=9.90..11.52, Y=10.06..10.40): llega a Z = 2.55 m (a ras de losa EP +2.80 m!)
  const marmolMuro = (x0, x1, y0, y1, zTop) => {
    const m = caja(x0, x1, y0, y1, 0.0, zTop, marmol);
    m.userData.sinColision = true;
    G.add(m);
    bloqueos.push({ x0, x1, z0: -y1, z1: -y0, yMin: -0.6, yMax: zTop, activo: () => true });
    return m;
  };
  marmolMuro(11.32, 11.52, 10.06, 14.42, 5.40);
  marmolMuro(9.90, 11.52, 10.06, 10.40, 2.55);
  // V152: cara Oeste del tabique del Hall en nivel EP (+2,80..5,40) en hormigón claro hacia cochera EP (el lado Este del Hall sigue en mármol negro!)
  const matHormEP = (parches && parches.mats && parches.mats.M_ConcreteHA) || new THREE.MeshStandardMaterial({ color: 0xaca69c, roughness: 0.88 });
  const tapaEP = caja(11.295, 11.322, 10.06, 14.42, 2.80, 5.40, matHormEP, false);
  tapaEP.userData.sinColision = true;
  G.add(tapaEP);

  scene.add(G);
  return { grupo: G, marmolGrupo: revestirHall.salida, bloqueos, informe: { triangulosMarmol: nHall } };
}
