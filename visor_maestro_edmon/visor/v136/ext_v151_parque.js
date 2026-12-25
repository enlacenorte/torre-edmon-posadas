// V151 — Entorno Parque Paraguayo, Monolito de piedra roja misionera (PIN #10), Estatua del Mariscal Francisco Solano López (PIN #11),
// limpieza de mancha en calle (PIN #7) y sendero (PIN #8), vegetación multi-especie, banquetas alineadas, veredas anchas (PIN #9)
// y viviendas tipo chalet lado Este (PIN #12). Coordenadas canon (X, Y, Z) -> glTF (x=X, y=Z, z=-Y).
import * as THREE from 'three';
import { retirarTriangulos } from './puertas.js';

const c2g = (X, Y, Z) => new THREE.Vector3(X, Z, -Y);

function mkSeed(s) {
  let a = s >>> 0;
  return () => ((a = (Math.imul(a, 1664525) + 1013904223) >>> 0) / 4294967296);
}

// ---------------------------------------------------------------------------------------------------------------------
// Texturas procedurales (piedra roja misionera, baldosas terracota, vereda parque, teja colonial, hormigón pedestal)
// ---------------------------------------------------------------------------------------------------------------------
function texPiedraRoja() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  const R = mkSeed(15110);
  g.fillStyle = '#9f4e37'; g.fillRect(0, 0, 256, 256);
  const filas = 8, ah = 256 / filas;
  for (let f = 0; f < filas; f++) {
    const cols = 4, aw = 256 / cols, off = (f % 2) * (aw / 2);
    for (let col = -1; col <= cols; col++) {
      const r = 148 + Math.floor(R() * 34), gr = 68 + Math.floor(R() * 24), b = 46 + Math.floor(R() * 18);
      g.fillStyle = `rgb(${r},${gr},${b})`;
      g.fillRect(col * aw + off + 1, f * ah + 1, aw - 2, ah - 2);
      for (let k = 0; k < 28; k++) {
        g.fillStyle = R() > 0.5 ? 'rgba(218,145,108,0.16)' : 'rgba(58,24,14,0.22)';
        g.fillRect(col * aw + off + R() * aw, f * ah + R() * ah, 2 + R() * 5, 2 + R() * 4);
      }
    }
    g.fillStyle = 'rgba(52,22,14,0.68)'; g.fillRect(0, f * ah, 256, 2);
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function texBaldosaTerracota() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  const R = mkSeed(15111), n = 8, step = 256 / n;
  g.fillStyle = '#a86b52'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const d = Math.floor((R() - 0.5) * 18);
    g.fillStyle = `rgb(${176 + d},${116 + Math.floor(d * 0.7)},${90 + Math.floor(d * 0.5)})`;
    g.fillRect(i * step + 1.5, j * step + 1.5, step - 3, step - 3);
  }
  g.strokeStyle = 'rgba(232,218,200,0.45)'; g.lineWidth = 2;
  for (let k = 0; k <= n; k++) {
    g.beginPath(); g.moveTo(k * step, 0); g.lineTo(k * step, 256); g.stroke();
    g.beginPath(); g.moveTo(0, k * step); g.lineTo(256, k * step); g.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function texVeredaParque() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  const R = mkSeed(15109), n = 4, step = 256 / n;
  g.fillStyle = '#cbc5b9'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
    const v = 196 + Math.floor((R() - 0.5) * 16);
    g.fillStyle = `rgb(${v},${v - 4},${v - 11})`;
    g.fillRect(i * step + 1.5, j * step + 1.5, step - 3, step - 3);
  }
  g.strokeStyle = 'rgba(95,90,82,0.42)'; g.lineWidth = 2;
  for (let k = 0; k <= n; k++) {
    g.beginPath(); g.moveTo(k * step, 0); g.lineTo(k * step, 256); g.stroke();
    g.beginPath(); g.moveTo(0, k * step); g.lineTo(256, k * step); g.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function texTejaColonial() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  const R = mkSeed(15112);
  g.fillStyle = '#9c4830'; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 16) {
    for (let x = 0; x < 256; x += 16) {
      const r = 148 + Math.floor(R() * 34), gr = 64 + Math.floor(R() * 20), b = 42 + Math.floor(R() * 14);
      g.fillStyle = `rgb(${r},${gr},${b})`;
      g.fillRect(x + 1, y + 1, 14, 14);
    }
    g.fillStyle = 'rgba(52,20,12,0.42)'; g.fillRect(0, y, 256, 2.5);
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// ---------------------------------------------------------------------------------------------------------------------
// PIN #10: Monolito / Obelisco del Parque Paraguayo (fiel a la foto: piedra roja misionera escalonada + collarín + fuste)
// ---------------------------------------------------------------------------------------------------------------------
function crearMonolito(cx, cy, zBase, bloqueos) {
  const M = new THREE.Group();
  M.name = 'Monolito_Parque_Paraguayo';
  M.position.copy(c2g(cx, cy, zBase));

  const texR = texPiedraRoja();
  const matPiedra = new THREE.MeshStandardMaterial({ map: texR, color: 0xffffff, roughness: 0.86, metalness: 0.04 });
  matPiedra.name = 'M_MonolitoPiedraRoja';
  const matPiedraOsc = new THREE.MeshStandardMaterial({ map: texR, color: 0xd8b4a4, roughness: 0.90, metalness: 0.03 });
  const matCord = new THREE.MeshStandardMaterial({ color: 0x8d4a35, roughness: 0.88 });

  const box = (w, h, d, y, mat = matPiedra) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
    m.position.y = y + h / 2; m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
    M.add(m); return m;
  };
  const frustum = (rTop, rBot, h, y, mat = matPiedra) => {
    // 4 lados rotados 45° -> pirámide truncada cuadrada exacta
    const m = new THREE.Mesh(new THREE.CylinderGeometry(rTop * Math.SQRT1_2, rBot * Math.SQRT1_2, h, 4), mat);
    m.rotation.y = Math.PI / 4;
    m.position.y = y + h / 2; m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
    M.add(m); return m;
  };

  // Plataforma perimetral baja en piedra roja
  box(4.20, 0.14, 4.20, 0.00, matCord);
  // 3 escalones de sillería de piedra roja (base ancha -> angosta)
  box(3.38, 0.36, 3.38, 0.14);
  box(2.86, 0.34, 2.86, 0.50);
  box(2.40, 0.32, 2.40, 0.84);
  frustum(2.04, 2.38, 0.22, 1.16);
  // Dado/pedestal cuadrado alto con pilastras en esquinas y paños en relieve en las 4 caras
  box(1.94, 1.92, 1.94, 1.38);
  for (const sx of [-0.82, 0.82]) for (const sz of [-0.82, 0.82]) {
    const pil = new THREE.Mesh(new THREE.BoxGeometry(0.36, 1.92, 0.36), matPiedraOsc);
    pil.position.set(sx, 1.38 + 0.96, sz); pil.castShadow = true; pil.userData.sinColision = true; M.add(pil);
  }
  // Tableros/placas talladas en las 4 caras del dado
  for (let k = 0; k < 4; k++) {
    const pan = new THREE.Mesh(new THREE.BoxGeometry(1.12, 1.28, 0.08), matPiedraOsc);
    const a = (k * Math.PI) / 2;
    pan.position.set(Math.sin(a) * 0.96, 2.34, Math.cos(a) * 0.96);
    pan.rotation.y = a; pan.userData.sinColision = true; M.add(pan);
  }
  // Cornisa moldurada proyectada sobre el dado
  box(2.26, 0.14, 2.26, 3.30, matPiedraOsc);
  box(2.44, 0.18, 2.44, 3.44);
  frustum(1.78, 2.34, 0.28, 3.62);
  // Base acampanada del fuste con guirnalda/collarín esculpido en relieve
  frustum(1.24, 1.66, 0.88, 3.90);
  const collar = new THREE.Mesh(new THREE.TorusGeometry(0.76, 0.085, 8, 16), matPiedraOsc);
  collar.rotation.x = Math.PI / 2; collar.position.y = 4.24; collar.userData.sinColision = true; M.add(collar);
  // Fuste esbelto ahusado del obelisco + piramidión superior
  frustum(0.30, 1.12, 4.95, 4.78);
  frustum(0.02, 0.30, 0.62, 9.73);

  bloqueos.push({ x0: cx - 1.85, x1: cx + 1.85, z0: -(cy + 1.85), z1: -(cy - 1.85), yMin: zBase - 0.5, yMax: zBase + 4.0, activo: () => true });
  return M;
}

// ---------------------------------------------------------------------------------------------------------------------
// PIN #11: Estatua del Mariscal Francisco Solano López (fiel a fotos 2 y 3: pedestal troncocónico + placas + uniforme + 2 mástiles)
// ---------------------------------------------------------------------------------------------------------------------
function crearSolanoLopez(cx, cy, zBase, bloqueos) {
  const S = new THREE.Group();
  S.name = 'Monumento_Solano_Lopez';
  S.position.copy(c2g(cx, cy, zBase));
  // Orientación fiel a Foto 2 y Foto 3: frente (+Z local) mirando hacia el Noreste / Monolito del Parque Paraguayo
  S.rotation.y = Math.atan2(7.6, -25.7);

  // Plazoleta de baldosas terracota cuadriculadas (8.6 x 8.6 m, transitable)
  const texTerr = texBaldosaTerracota(); texTerr.repeat.set(4.5, 4.5);
  const matTerr = new THREE.MeshStandardMaterial({ map: texTerr, roughness: 0.86, polygonOffset: true, polygonOffsetFactor: -1 });
  const plaza = new THREE.Mesh(new THREE.BoxGeometry(8.6, 0.08, 8.6), matTerr);
  plaza.position.y = 0.04; plaza.receiveShadow = true; S.add(plaza);

  // Pedestal trapezoidal en hormigón/granito gris (base 2.34 m -> tope 1.68 m, altura 2.52 m)
  const matPed = new THREE.MeshStandardMaterial({ color: 0x9ea2a4, roughness: 0.84, metalness: 0.05 });
  matPed.name = 'M_PedestalSolanoLopez';
  const matCorn = new THREE.MeshStandardMaterial({ color: 0x868a8d, roughness: 0.82 });
  const ped = new THREE.Mesh(new THREE.CylinderGeometry(1.68 * Math.SQRT1_2, 2.34 * Math.SQRT1_2, 2.52, 4), matPed);
  ped.rotation.y = Math.PI / 4; ped.position.y = 0.08 + 1.26; ped.castShadow = true; ped.receiveShadow = true; ped.userData.sinColision = true;
  S.add(ped);
  // Cornisa escalonada superior del pedestal
  for (const [w, h, y] of [[1.86, 0.10, 2.60], [2.04, 0.14, 2.70], [1.90, 0.08, 2.84]]) {
    const c = new THREE.Mesh(new THREE.BoxGeometry(w, h, w), matCorn);
    c.position.y = y + h / 2; c.castShadow = true; c.userData.sinColision = true; S.add(c);
  }

  // 5 placas conmemorativas en la cara frontal (+Z local, inclinadas ~7.4° igual que el pedestal)
  const matPlata = new THREE.MeshStandardMaterial({ color: 0xc2c8ce, metalness: 0.72, roughness: 0.34 });
  const matBronce = new THREE.MeshStandardMaterial({ color: 0x5c4632, metalness: 0.65, roughness: 0.42 });
  const matOroPlaca = new THREE.MeshStandardMaterial({ color: 0xc8a44e, metalness: 0.76, roughness: 0.30 });
  const placas = [
    [-0.34, 1.98, 0.44, 0.50, matPlata],
    [-0.34, 1.38, 0.44, 0.50, matPlata],
    [-0.36, 0.82, 0.56, 0.36, matOroPlaca],
    [0.34, 2.02, 0.52, 0.34, matBronce],
    [0.34, 1.54, 0.58, 0.38, matBronce],
    [0.34, 1.06, 0.40, 0.46, matPlata],
  ];
  for (const [px, py, pw, ph, mt] of placas) {
    // Superficie frontal en Z = 1.17 - (py - 0.08) * (0.33 / 2.52)
    const pz = 1.17 - ((py - 0.08) * 0.33) / 2.52 + 0.015;
    const pl = new THREE.Mesh(new THREE.BoxGeometry(pw, ph, 0.025), mt);
    pl.position.set(px, py, pz); pl.rotation.x = -0.13; pl.userData.sinColision = true;
    S.add(pl);
  }

  // ---- ESTATUA POLICROMADA DEL MARISCAL FRANCISCO SOLANO LÓPEZ (y0 = 2.92 m sobre el suelo) ----
  const E = new THREE.Group();
  E.name = 'Estatua_Mariscal_Solano_Lopez';
  E.position.y = 2.92;
  const matBota = new THREE.MeshStandardMaterial({ color: 0x1b1d20, roughness: 0.32, metalness: 0.25 });
  const matPantalon = new THREE.MeshStandardMaterial({ color: 0xf0ede6, roughness: 0.72 });
  const matCasaca = new THREE.MeshStandardMaterial({ color: 0x17458f, roughness: 0.52, metalness: 0.08 });
  const matOro = new THREE.MeshStandardMaterial({ color: 0xdcb03e, roughness: 0.30, metalness: 0.78 });
  const matRojo = new THREE.MeshStandardMaterial({ color: 0xc72626, roughness: 0.55 });
  const matPiel = new THREE.MeshStandardMaterial({ color: 0xd8a888, roughness: 0.68 });
  const matPelo = new THREE.MeshStandardMaterial({ color: 0x26201c, roughness: 0.85 });

  // Zócalo escultórico de la figura
  const baseFig = new THREE.Mesh(new THREE.BoxGeometry(0.76, 0.09, 0.58), matCorn);
  baseFig.position.y = 0.045; E.add(baseFig);

  // Botas altas negras hasta la rodilla + muslos de pantalón blanco
  for (const sx of [-0.145, 0.145]) {
    const bota = new THREE.Mesh(new THREE.CylinderGeometry(0.088, 0.075, 0.54, 12), matBota);
    bota.position.set(sx, 0.09 + 0.27, 0); bota.castShadow = true; E.add(bota);
    const pie = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.09, 0.24), matBota);
    pie.position.set(sx, 0.135, 0.06); E.add(pie);
    const muslo = new THREE.Mesh(new THREE.CylinderGeometry(0.115, 0.092, 0.44, 12), matPantalon);
    muslo.position.set(sx, 0.63 + 0.22, 0); muslo.castShadow = true; E.add(muslo);
  }
  // Cadera en pantalón blanco + faja militar blanca/dorada en cintura
  const cad = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.24, 0.26, 14), matPantalon);
  cad.scale.set(1.1, 1, 0.78); cad.position.y = 1.07; E.add(cad);
  const faja = new THREE.Mesh(new THREE.CylinderGeometry(0.235, 0.23, 0.10, 14), matPantalon);
  faja.scale.set(1.12, 1, 0.80); faja.position.y = 1.21; E.add(faja);
  const hebilla = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.08, 0.04), matOro);
  hebilla.position.set(0, 1.21, 0.19); E.add(hebilla);

  // Levita azul Prusia (torso + faldones traseros icónicos de la foto 3, estrictamente detrás de la cadera sin Z-fighting)
  const matCasacaDoble = matCasaca.clone(); matCasacaDoble.side = THREE.DoubleSide;
  const torso = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.21, 0.56, 14), matCasaca);
  torso.scale.set(1.18, 1, 0.76); torso.position.y = 1.50; torso.castShadow = true; E.add(torso);
  const faldon = new THREE.Mesh(new THREE.CylinderGeometry(0.245, 0.295, 0.42, 16, 1, true, Math.PI * 0.47, Math.PI * 1.06), matCasacaDoble);
  faldon.scale.set(1.12, 1, 0.84); faldon.position.set(0, 1.01, -0.02); faldon.castShadow = true; E.add(faldon);
  // Cuello alto militar con ribete dorado
  const cuello = new THREE.Mesh(new THREE.CylinderGeometry(0.105, 0.125, 0.11, 12), matCasaca);
  cuello.position.y = 1.81; E.add(cuello);
  const ribete = new THREE.Mesh(new THREE.TorusGeometry(0.115, 0.015, 6, 14), matOro);
  ribete.rotation.x = Math.PI / 2; ribete.position.y = 1.85; E.add(ribete);

  // Banda presidencial tricolor paraguaya (rojo-blanco-azul celeste) nítida por fuera de pecho y espalda (Fotos 2 y 3)
  const matAzulBanda = new THREE.MeshStandardMaterial({ color: 0x1e66cc, roughness: 0.46 });
  for (const [zSide, ang] of [[0.202, -0.58], [-0.202, -0.58]]) {
    for (const [off, mt] of [[-0.028, matRojo], [0, matPantalon], [0.028, matAzulBanda]]) {
      const tira = new THREE.Mesh(new THREE.BoxGeometry(0.028, 0.60, 0.022), mt);
      tira.position.set(off * 0.85, 1.50 - off * 0.55, zSide);
      tira.rotation.z = ang;
      E.add(tira);
    }
  }
  // Nudo / borla blanca de la banda sobre la cadera izquierda (+X local)
  const borla = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.048, 0.22, 8), matPantalon);
  borla.position.set(0.24, 1.15, 0.08); borla.rotation.z = 0.24; E.add(borla);
  // Charreteras doradas voluminosas en ambos hombros
  for (const sx of [-0.30, 0.30]) {
    const ch = new THREE.Mesh(new THREE.BoxGeometry(0.19, 0.09, 0.16), matOro);
    ch.position.set(sx, 1.75, 0); ch.rotation.z = sx > 0 ? -0.18 : 0.18; ch.castShadow = true; E.add(ch);
  }
  // Brazos en azul Prusia + puños dorados + manos
  for (const sx of [-1, 1]) {
    const br = new THREE.Mesh(new THREE.CylinderGeometry(0.072, 0.064, 0.56, 10), matCasaca);
    br.position.set(sx * 0.32, 1.44, 0.02); br.rotation.z = sx * 0.12; br.castShadow = true; E.add(br);
    const puno = new THREE.Mesh(new THREE.CylinderGeometry(0.068, 0.066, 0.06, 10), matOro);
    puno.position.set(sx * 0.35, 1.16, 0.03); E.add(puno);
    const mano = new THREE.Mesh(new THREE.SphereGeometry(0.055, 8, 8), matPiel);
    mano.position.set(sx * 0.36, 1.10, 0.04); E.add(mano);
  }
  // Sombrero bicornio/quepis sostenido en la mano derecha (-X local frente a la cámara = derecha del personaje)
  const somb = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.18, 0.24), matBota);
  somb.position.set(-0.37, 1.06, 0.12); somb.rotation.set(0.25, 0.2, 0.1); E.add(somb);
  // Sable con empuñadura dorada en costado izquierdo (+X)
  const vaina = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.012, 0.78, 8), matBota);
  vaina.position.set(0.30, 0.78, -0.05); vaina.rotation.set(-0.22, 0, -0.12); E.add(vaina);
  const emp = new THREE.Mesh(new THREE.SphereGeometry(0.038, 8, 8), matOro);
  emp.position.set(0.34, 1.14, 0.04); E.add(emp);

  // Cabeza esculpida con cabello oscuro y barba característica
  const cab = new THREE.Mesh(new THREE.SphereGeometry(0.145, 14, 12), matPiel);
  cab.scale.set(0.92, 1.10, 0.96); cab.position.y = 1.99; cab.castShadow = true; E.add(cab);
  const pelo = new THREE.Mesh(new THREE.SphereGeometry(0.15, 12, 10, 0, Math.PI * 2, 0, Math.PI * 0.62), matPelo);
  pelo.position.set(0, 2.02, -0.02); E.add(pelo);
  const barba = new THREE.Mesh(new THREE.SphereGeometry(0.105, 10, 8), matPelo);
  barba.scale.set(1.0, 0.85, 0.75); barba.position.set(0, 1.89, 0.075); E.add(barba);

  E.traverse((o) => { if (o.isMesh) o.userData.sinColision = true; });
  S.add(E);

  // ---- Dos mástiles metálicos grises sobre bases cuadradas de hormigón flanqueando el monumento (Foto 2) ----
  const matMastil = new THREE.MeshStandardMaterial({ color: 0xb0b6bc, metalness: 0.72, roughness: 0.34 });
  for (const sx of [-3.1, 3.1]) {
    const b1 = new THREE.Mesh(new THREE.BoxGeometry(0.88, 0.22, 0.88), matPed);
    b1.position.set(sx, 0.19, 0.45); b1.castShadow = true; b1.receiveShadow = true; b1.userData.sinColision = true; S.add(b1);
    const b2 = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.16, 0.42), matCorn);
    b2.position.set(sx, 0.38, 0.45); b2.userData.sinColision = true; S.add(b2);
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.072, 6.8, 12), matMastil);
    pole.position.set(sx, 0.46 + 3.4, 0.45); pole.castShadow = true; pole.userData.sinColision = true; S.add(pole);
    const finial = new THREE.Mesh(new THREE.SphereGeometry(0.065, 10, 8), matOro);
    finial.position.set(sx, 7.28, 0.45); finial.userData.sinColision = true; S.add(finial);
  }

  bloqueos.push({ x0: cx - 1.35, x1: cx + 1.35, z0: -(cy + 1.35), z1: -(cy - 1.35), yMin: zBase - 0.5, yMax: zBase + 3.5, activo: () => true });
  return S;
}

// ---------------------------------------------------------------------------------------------------------------------
// Mobiliario y vegetación multi-especie del Parque Paraguayo (PIN #9) + Chalets Este (PIN #12)
// ---------------------------------------------------------------------------------------------------------------------
function crearBanco(x, y, z, rotY, matMad, matHierro) {
  const b = new THREE.Group();
  b.position.copy(c2g(x, y, z));
  b.rotation.y = rotY;
  // Asiento de 3 listones + respaldo de 2 listones + 2 patas de hierro fundido
  const seat = new THREE.Mesh(new THREE.BoxGeometry(1.75, 0.06, 0.46), matMad);
  seat.position.set(0, 0.45, 0); seat.castShadow = true; seat.receiveShadow = true; b.add(seat);
  const back = new THREE.Mesh(new THREE.BoxGeometry(1.75, 0.36, 0.055), matMad);
  back.position.set(0, 0.72, -0.22); back.rotation.x = -0.18; back.castShadow = true; b.add(back);
  for (const sx of [-0.68, 0.68]) {
    const leg = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.45, 0.44), matHierro);
    leg.position.set(sx, 0.225, 0); b.add(leg);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.38, 0.06), matHierro);
    arm.position.set(sx, 0.64, -0.20); b.add(arm);
  }
  b.traverse((o) => { if (o.isMesh) o.userData.sinColision = true; });
  return b;
}

function crearPalmeraPindo(x, y, z, h, R, matTronco, matPalma) {
  const g = new THREE.Group();
  g.position.copy(c2g(x, y, z));
  const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.21, h, 8), matTronco);
  tr.position.y = h / 2; tr.rotation.z = (R() - 0.5) * 0.09; tr.castShadow = true; g.add(tr);
  const top = new THREE.Vector3(Math.sin(-tr.rotation.z) * h * 0.45, h, 0);
  const frondGeo = new THREE.BoxGeometry(0.32, 0.04, 1.95);
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI * 2 + R() * 0.3;
    const f = new THREE.Mesh(frondGeo, matPalma);
    f.position.set(top.x + Math.sin(a) * 0.88, top.y - 0.12 + (i % 2) * 0.18, top.z + Math.cos(a) * 0.88);
    f.rotation.set(0.32 + (i % 3) * 0.12, a, 0, 'YXZ');
    f.castShadow = true; g.add(f);
  }
  g.traverse((o) => { if (o.isMesh) o.userData.sinColision = true; });
  return g;
}

function crearArbolCopa(x, y, z, hTronco, rCopa, R, matTronco, matCopa, capas = 4) {
  const g = new THREE.Group();
  g.position.copy(c2g(x, y, z));
  const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.25, hTronco, 8), matTronco);
  tr.position.y = hTronco / 2; tr.castShadow = true; g.add(tr);
  const sph = new THREE.IcosahedronGeometry(rCopa, 1);
  for (let i = 0; i < capas; i++) {
    const m = new THREE.Mesh(sph, matCopa);
    const ox = i === 0 ? 0 : (R() - 0.5) * rCopa * 1.15;
    const oz = i === 0 ? 0 : (R() - 0.5) * rCopa * 1.15;
    const oy = hTronco + rCopa * 0.55 + (R() - 0.3) * rCopa * 0.45;
    const sc = i === 0 ? 1.0 : 0.65 + R() * 0.32;
    m.scale.set(sc * 1.12, sc * 0.82, sc * 1.08);
    m.position.set(ox, oy, oz);
    m.castShadow = true; m.receiveShadow = true;
    g.add(m);
  }
  g.traverse((o) => { if (o.isMesh) o.userData.sinColision = true; });
  return g;
}

function crearChalet(cx, cy, zBase, wX, dY, pisos, matPared, matTeja, matAlu, matVid, matZoc, matPilar) {
  const C = new THREE.Group();
  C.position.copy(c2g(cx, cy, zBase));
  const h1 = 3.15, hTot = pisos > 1 ? 5.95 : h1;
  // Zócalo de piedra/revoque + cuerpo principal
  const zoc = new THREE.Mesh(new THREE.BoxGeometry(wX + 0.14, 0.55, dY + 0.14), matZoc);
  zoc.position.y = 0.275; zoc.receiveShadow = true; C.add(zoc);
  const cuerpo = new THREE.Mesh(new THREE.BoxGeometry(wX, hTot, dY), matPared);
  cuerpo.position.y = hTot / 2; cuerpo.castShadow = true; cuerpo.receiveShadow = true; C.add(cuerpo);

  // Techo a cuatro aguas en teja colonial cerámica con alero sobresaliente (+0.55 m)
  const rRoof = Math.hypot(wX + 1.1, dY + 1.1) * 0.52;
  const techo = new THREE.Mesh(new THREE.ConeGeometry(rRoof, pisos > 1 ? 2.15 : 1.85, 4), matTeja);
  techo.rotation.y = Math.PI / 4;
  techo.scale.set((wX + 1.1) / (rRoof * Math.SQRT2), 1, (dY + 1.1) / (rRoof * Math.SQRT2));
  techo.position.y = hTot + (pisos > 1 ? 1.075 : 0.925);
  techo.castShadow = true; techo.receiveShadow = true; C.add(techo);

  // Galería frontal Oeste (-X mirando hacia Parque Paraguayo) con pilares y techo inclinado
  const galW = 2.1, galD = dY * 0.72;
  const pisoGal = new THREE.Mesh(new THREE.BoxGeometry(galW, 0.18, galD), matZoc);
  pisoGal.position.set(-wX / 2 - galW / 2, 0.09, 0); pisoGal.receiveShadow = true; C.add(pisoGal);
  const tecGal = new THREE.Mesh(new THREE.BoxGeometry(galW + 0.35, 0.18, galD + 0.35), matTeja);
  tecGal.position.set(-wX / 2 - galW / 2, 2.86, 0); tecGal.rotation.z = 0.14; tecGal.castShadow = true; C.add(tecGal);
  for (const dz of [-galD / 2 + 0.22, 0, galD / 2 - 0.22]) {
    const pil = new THREE.Mesh(new THREE.BoxGeometry(0.22, 2.72, 0.22), matPilar);
    pil.position.set(-wX / 2 - galW + 0.16, 1.45, dz); pil.castShadow = true; C.add(pil);
  }
  // Aberturas de aluminio anodizado natural (#C3C7CA) + vidrio en fachada Oeste (-X)
  const nivelesWin = pisos > 1 ? [1.55, 4.45] : [1.55];
  for (const wz of nivelesWin) {
    for (const dy of [-dY * 0.26, dY * 0.24]) {
      const marco = new THREE.Mesh(new THREE.BoxGeometry(0.12, 1.35, 1.65), matAlu);
      marco.position.set(-wX / 2 - 0.03, wz, dy); C.add(marco);
      const vid = new THREE.Mesh(new THREE.BoxGeometry(0.15, 1.21, 1.51), matVid);
      vid.position.set(-wX / 2 - 0.04, wz, dy); C.add(vid);
    }
  }
  // Murete bajo de jardín frontal en línea municipal (-X)
  const muroJ = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.72, dY + 1.2), matZoc);
  muroJ.position.set(-wX / 2 - galW - 1.6, 0.36, 0); muroJ.castShadow = true; muroJ.receiveShadow = true; C.add(muroJ);
  C.traverse((o) => { if (o.isMesh) o.userData.sinColision = true; });
  return C;
}

export function aplicarV151Parque({ scene, entorno, mats = {} }) {
  const G = new THREE.Group();
  G.name = 'Parque_Paraguayo_V151';
  const bloqueos = [];
  const informe = {};

  // ===================================================================================================================
  // 1) LIMPIEZA EN ENTORNO: PIN #7 (mancha blanca calle), PIN #8 (sendero), PIN #10 (monolito viejo), PIN #9 (bancos viejos)
  // ===================================================================================================================
  if (entorno) {
    const rr = retirarTriangulos(entorno, [
      // PIN #7: mancha blanca (M_PromenadeStone) invadiendo la calle Oeste en X=39.8..53.0, Y=-108..-84
      { tag: 'pin7_mancha_calle', mat: 'M_PromenadeStone', caja: [39.6, 53.2, -108.2, -83.8, -1.55, -0.95] },
      // PIN #8: sendero longitudinal recto no deseado en X=83.7..86.5, Y=-180..-81
      { tag: 'pin8_sendero', mat: 'M_PromenadeStone', caja: [83.6, 86.6, -180.5, -80.8, -1.50, -0.95] },
      // PIN #10: monolito de ladrillo viejo en X=76.5..81.8, Y=-80.5..-75.2
      { tag: 'pin10_monolito_viejo', mat: 'M_LinderoBrick', caja: [76.4, 81.9, -80.6, -75.0, -1.50, 6.80] },
      // PIN #9: bancos viejos desordenados dentro del Parque Paraguayo (X=43..128, Y=-174..-54, Z=-1.4..-0.4)
      { tag: 'pin9_bancos_madera', mat: 'M_PlacardWood', caja: [43.0, 128.0, -174.0, -54.0, -1.40, -0.40] },
      { tag: 'pin9_bancos_patas', mat: 'M_AluarA40Black', caja: [43.0, 128.0, -174.0, -54.0, -1.40, -0.85] },
    ]);
    informe.retiradosEntorno = Object.fromEntries(Object.entries(rr).filter(([, v]) => v.n).map(([k, v]) => [k, v.n]));
  }

  // Reparar paño de asfalto oscuro donde estaba la mancha blanca PIN #7 (X=39.8..46.8, Y=-107.5..-84.2)
  const matAsf = new THREE.MeshStandardMaterial({ color: 0x3a3f47, roughness: 0.90, polygonOffset: true, polygonOffsetFactor: -1 });
  const parcheCalle = new THREE.Mesh(new THREE.BoxGeometry(6.8, 0.08, 23.6), matAsf);
  parcheCalle.position.copy(c2g(43.2, -95.8, -1.27));
  parcheCalle.receiveShadow = true;
  G.add(parcheCalle);

  // ===================================================================================================================
  // 2) PIN #9: VEREDAS ANCHAS PERIMETRALES (4.2 m) EN TODO EL PARQUE PARAGUAYO + ENLACE A SOLANO LÓPEZ
  // ===================================================================================================================
  const texVer = texVeredaParque();
  const addVereda = (x0, x1, y0, y1, zTop = -1.24, name = 'Vereda_Parque') => {
    const w = x1 - x0, d = y1 - y0;
    const t = texVer.clone(); t.needsUpdate = true; t.repeat.set(Math.max(1, w / 3.2), Math.max(1, d / 3.2));
    const mt = new THREE.MeshStandardMaterial({ map: t, roughness: 0.86, polygonOffset: true, polygonOffsetFactor: -1 });
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.16, d), mt);
    m.name = name;
    m.position.copy(c2g((x0 + x1) / 2, (y0 + y1) / 2, zTop - 0.08));
    m.receiveShadow = true; // transitable (sinColision = false)
    G.add(m);
  };
  // Anillo perimetral ancho (4.2 m) bordeando el Parque Paraguayo por los 4 costados
  addVereda(48.2, 52.4, -164.0, -81.5, -1.23, 'Vereda_Parque_Oeste');
  addVereda(48.2, 121.8, -85.7, -81.5, -1.23, 'Vereda_Parque_Norte');
  addVereda(117.6, 121.8, -164.0, -81.5, -1.23, 'Vereda_Parque_Este');
  addVereda(48.2, 121.8, -164.0, -159.8, -1.23, 'Vereda_Parque_Sur');
  // Paseos interiores limpios hacia Solano López (71.5, -102.25) y la fuente central (89.8, -124.3)
  addVereda(52.4, 67.5, -104.2, -100.3, -1.24, 'Paseo_Solano_Oeste');
  addVereda(69.6, 73.4, -98.2, -85.7, -1.24, 'Paseo_Solano_Norte');
  addVereda(75.5, 86.2, -126.0, -122.6, -1.24, 'Paseo_Fuente_Oeste');
  addVereda(93.4, 117.6, -126.0, -122.6, -1.24, 'Paseo_Fuente_Este');

  // ===================================================================================================================
  // 3) PIN #10 (MONOLITO) & PIN #11 (ESTATUA MARISCAL SOLANO LÓPEZ)
  // ===================================================================================================================
  G.add(crearMonolito(79.13, -76.59, -1.28, bloqueos));
  G.add(crearSolanoLopez(71.50, -102.25, -1.33, bloqueos));

  // ===================================================================================================================
  // 4) PIN #9: BANQUETAS ALINEADAS PARALELAMENTE A TODAS LAS VEREDAS Y PLAZOLETAS
  // ===================================================================================================================
  const matMadBanco = new THREE.MeshStandardMaterial({ color: 0x8b5e36, roughness: 0.74 });
  const matHierroBanco = new THREE.MeshStandardMaterial({ color: 0x262a2e, metalness: 0.65, roughness: 0.45 });
  const bancos = [
    // Borde Oeste mirando al Este (hacia el parque)
    [52.8, -94, Math.PI / 2], [52.8, -112, Math.PI / 2], [52.8, -130, Math.PI / 2], [52.8, -148, Math.PI / 2],
    // Borde Norte mirando al Sur (hacia el parque)
    [60, -86.1, 0], [80, -86.1, 0], [96, -86.1, 0], [110, -86.1, 0],
    // Borde Este mirando al Oeste (hacia el parque)
    [117.2, -94, -Math.PI / 2], [117.2, -112, -Math.PI / 2], [117.2, -134, -Math.PI / 2], [117.2, -150, -Math.PI / 2],
    // Borde Sur mirando al Norte (hacia el parque)
    [60, -159.4, Math.PI], [78, -159.4, Math.PI], [96, -159.4, Math.PI], [110, -159.4, Math.PI],
    // Entorno fuente central (89.8, -124.3)
    [89.8, -118.2, 0], [89.8, -130.4, Math.PI], [83.6, -124.3, Math.PI / 2], [96.0, -124.3, -Math.PI / 2],
    // Plazoleta Solano López (71.5, -102.25)
    [66.2, -105.5, Math.PI / 2], [76.8, -105.5, -Math.PI / 2], [71.5, -107.6, Math.PI],
  ];
  for (const [bx, by, br] of bancos) G.add(crearBanco(bx, by, -1.32, br, matMadBanco, matHierroBanco));
  informe.banquetas = bancos.length;

  // ===================================================================================================================
  // 5) PIN #9: VEGETACIÓN MULTI-ESPECIE ABUNDANTE EN TODO EL PARQUE PARAGUAYO (Lapachos, Pindó, Ybyrá Pytá, Arbustos)
  // ===================================================================================================================
  const R = mkSeed(15199);
  const matTronco = new THREE.MeshStandardMaterial({ color: 0x4f3a2a, roughness: 0.94 });
  const matTroncoPalma = new THREE.MeshStandardMaterial({ color: 0x6e5b47, roughness: 0.92 });
  const matPalma = new THREE.MeshStandardMaterial({ color: 0x3a7032, roughness: 0.78, side: THREE.DoubleSide });
  const copasVerde = [
    new THREE.MeshStandardMaterial({ color: 0x2d5e2b, roughness: 0.88 }),
    new THREE.MeshStandardMaterial({ color: 0x3d7335, roughness: 0.86 }),
    new THREE.MeshStandardMaterial({ color: 0x4f8440, roughness: 0.86 }),
  ];
  const matLapachoRosa = new THREE.MeshStandardMaterial({ color: 0xd4749a, roughness: 0.82 });
  const matLapachoAmar = new THREE.MeshStandardMaterial({ color: 0xdfb842, roughness: 0.82 });
  const matArbusto = new THREE.MeshStandardMaterial({ color: 0x33692c, roughness: 0.90 });

  // Palmeras Pindó icónicas enmarcando el Monolito estrictamente sobre el cantero central (Y=-78.2..-75.4)
  for (const [px, py, ph] of [[74.2, -76.8, 5.4], [75.9, -76.6, 4.6], [82.4, -76.6, 5.8], [84.3, -76.9, 6.4]]) {
    G.add(crearPalmeraPindo(px, py, -1.24, ph, R, matTroncoPalma, matPalma));
  }

  // Zonas despejadas del parque donde NO se plantan árboles (veredas, Solano López, fuente central, caminos)
  const libreArbol = (x, y) => {
    if (x < 54.0 || x > 116.0 || y > -87.5 || y < -158.0) return false;
    if (Math.hypot(x - 71.5, y - (-102.25)) < 7.2) return false; // Solano López plaza
    if (Math.hypot(x - 89.8, y - (-124.3)) < 8.5) return false;   // Fuente central
    if (Math.abs(y - (-102.25)) < 3.4 && x < 72.0) return false;  // Paseo Solano Oeste
    if (Math.abs(x - 71.5) < 3.4 && y > -102.25) return false;    // Paseo Solano Norte
    if (Math.abs(y - (-124.3)) < 3.4 && x > 74.0) return false;   // Paseos Fuente
    return true;
  };

  let nArboles = 4;
  // Grilla orgánica con jitter por todo Parque Paraguayo (especies variadas + alturas 4.5..12.5 m)
  for (let gx = 56; gx <= 114; gx += 7.8) {
    for (let gy = -156; gy <= -90; gy += 8.2) {
      const x = gx + (R() - 0.5) * 4.4;
      const y = gy + (R() - 0.5) * 4.4;
      if (!libreArbol(x, y)) continue;
      const tipo = R();
      if (tipo < 0.20) {
        G.add(crearPalmeraPindo(x, y, -1.35, 5.4 + R() * 4.2, R, matTroncoPalma, matPalma));
      } else if (tipo < 0.34) {
        G.add(crearArbolCopa(x, y, -1.35, 3.4 + R() * 2.2, 2.2 + R() * 1.1, R, matTronco, matLapachoRosa, 4));
      } else if (tipo < 0.44) {
        G.add(crearArbolCopa(x, y, -1.35, 3.2 + R() * 2.0, 2.1 + R() * 1.0, R, matTronco, matLapachoAmar, 4));
      } else {
        const mc = copasVerde[Math.floor(R() * copasVerde.length)];
        G.add(crearArbolCopa(x, y, -1.35, 3.6 + R() * 3.8, 2.4 + R() * 1.6, R, matTronco, mc, 4));
      }
      nArboles++;
    }
  }
  // Arbustos y macizos ornamentales bajos en canteros de esquinas y junto a monumentos
  const geoArb = new THREE.DodecahedronGeometry(0.68, 0);
  const arbPts = [
    [54.2, -88.0], [55.4, -88.5], [115.6, -88.0], [114.2, -88.5],
    [54.2, -157.5], [55.6, -157.0], [115.6, -157.5], [114.2, -157.0],
    [66.2, -97.6], [76.8, -97.6], [85.0, -119.5], [94.5, -119.5], [85.0, -129.0], [94.5, -129.0],
    [98.0, -148.0], [103.5, -149.0], [108.0, -146.5], [101.0, -153.0],
  ];
  for (const [ax, ay] of arbPts) {
    for (let k = 0; k < 3; k++) {
      const m = new THREE.Mesh(geoArb, k === 1 && R() > 0.55 ? matLapachoRosa : matArbusto);
      const sc = 0.65 + R() * 0.55;
      m.scale.set(sc * 1.25, sc * 0.72, sc * 1.15);
      m.position.copy(c2g(ax + (R() - 0.5) * 1.4, ay + (R() - 0.5) * 1.4, -1.35 + sc * 0.35));
      m.castShadow = true; m.userData.sinColision = true;
      G.add(m);
    }
  }
  informe.arbolesParque = nArboles;

  // ===================================================================================================================
  // 6) PIN #12: VIVIENDAS TIPO CHALET LADO ESTE (X=141..158, Y=-168..-92) + VEREDA ANCHA COMPLETA
  // ===================================================================================================================
  // Completar vereda ancha Este frente a los chalets (bordeando calle X=122..136)
  addVereda(136.0, 140.0, -172.0, -86.0, -1.24, 'Vereda_Chalets_Este');

  const texTeja = texTejaColonial(); texTeja.repeat.set(3, 3);
  const matTeja = new THREE.MeshStandardMaterial({ map: texTeja, roughness: 0.84 });
  const matAlu = mats.M_AluarA40Black || new THREE.MeshStandardMaterial({ color: 0xc3c7ca, metalness: 0.62, roughness: 0.32 });
  const matVid = mats.M_WindowGlass || new THREE.MeshStandardMaterial({ color: 0x98b4c4, roughness: 0.12, metalness: 0.2 });
  const matZoc = new THREE.MeshStandardMaterial({ color: 0x9a9285, roughness: 0.90 });
  const matPilar = new THREE.MeshStandardMaterial({ color: 0xefe9de, roughness: 0.84 });
  const palChalet = [
    new THREE.MeshStandardMaterial({ color: 0xf1e8d9, roughness: 0.86 }),
    new THREE.MeshStandardMaterial({ color: 0xe7d6bf, roughness: 0.86 }),
    new THREE.MeshStandardMaterial({ color: 0xeadfd3, roughness: 0.86 }),
    new THREE.MeshStandardMaterial({ color: 0xdfc6ad, roughness: 0.86 }),
  ];

  const chalets = [
    [149.2, -96.5, 10.6, 8.8, 1],
    [149.6, -108.5, 11.2, 9.4, 2],
    [149.0, -120.5, 10.4, 9.0, 1],
    [149.8, -132.5, 11.4, 9.6, 2], // justo en el sector de PIN #12 (144.7, -132.5)
    [149.2, -144.5, 10.8, 9.0, 1],
    [149.6, -156.0, 11.0, 9.2, 2],
    [149.0, -167.0, 10.4, 8.6, 1],
  ];
  chalets.forEach(([cx, cy, wX, dY, pisos], idx) => {
    G.add(crearChalet(cx, cy, -1.34, wX, dY, pisos, palChalet[idx % palChalet.length], matTeja, matAlu, matVid, matZoc, matPilar));
    // Árbol ornamental en vereda frente a cada chalet
    G.add(crearArbolCopa(138.9, cy + 4.4, -1.24, 2.8 + (idx % 2) * 0.7, 1.85, R, matTronco, idx % 3 === 0 ? matLapachoRosa : copasVerde[idx % copasVerde.length], 3));
  });
  informe.chaletsEste = chalets.length;

  scene.add(G);
  return { grupo: G, bloqueos, informe };
}
