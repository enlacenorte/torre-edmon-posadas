// V145 — correcciones de entorno pedidas por el usuario (PIN #1 escalera a la costanera, PIN #2 muro de la escalera del frente).
// Todo se aplica en tiempo de ejecución sobre el GLB (Blender desinstalado). Coordenadas canon (X, Y, Z) -> glTF (x=X, y=Z, z=-Y).
import * as THREE from 'three';
import { retirarTriangulos } from './puertas.js';

const c2g = (X, Y, Z) => new THREE.Vector3(X, Z, -Y);
const rnd = (() => { let s = 1234567; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); })();

/** Reasigna a un material nuevo los triángulos (de los materiales dados) que cumplan pred(centroide canon, normal canon). Devuelve cantidad. */
function reasignar(raices, nombresMat, pred, material, salida) {
  const v = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()], e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), n = new THREE.Vector3();
  let total = 0; const meshes = [];
  for (const r of raices) r && r.traverse((m) => { if (m.isMesh && m.geometry && m.geometry.index && m.material && nombresMat.has(m.material.name)) meshes.push(m); });
  for (const m of meshes) {
    m.updateWorldMatrix(true, false);
    const g = m.geometry, p = g.attributes.position, ix = g.index.array, keep = [], mover = [];
    for (let t = 0; t < ix.length; t += 3) {
      for (let j = 0; j < 3; j++) v[j].fromBufferAttribute(p, ix[t + j]).applyMatrix4(m.matrixWorld);
      e1.subVectors(v[1], v[0]); e2.subVectors(v[2], v[0]); n.crossVectors(e1, e2).normalize();
      const cx = (v[0].x + v[1].x + v[2].x) / 3, cy = -(v[0].z + v[1].z + v[2].z) / 3, cz = (v[0].y + v[1].y + v[2].y) / 3;
      (pred(cx, cy, cz, n.x, -n.z, n.y) ? mover : keep).push(ix[t], ix[t + 1], ix[t + 2]);
    }
    if (!mover.length) continue;
    const pos = [], uv = [], nor = [];
    for (let t = 0; t < mover.length; t += 3) {
      for (let j = 0; j < 3; j++) v[j].fromBufferAttribute(p, mover[t + j]).applyMatrix4(m.matrixWorld);
      e1.subVectors(v[1], v[0]); e2.subVectors(v[2], v[0]); n.crossVectors(e1, e2).normalize();
      for (let j = 0; j < 3; j++) {
        pos.push(v[j].x, v[j].y, v[j].z); nor.push(n.x, n.y, n.z);
        const horiz = Math.abs(n.y) > 0.6; uv.push(horiz ? v[j].x * 0.8 : (Math.abs(n.x) > Math.abs(n.z) ? -v[j].z : v[j].x) * 0.8, horiz ? -v[j].z * 0.8 : v[j].y * 0.8);
      }
    }
    const ng = new THREE.BufferGeometry();
    ng.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); ng.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); ng.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    const nm = new THREE.Mesh(ng, material); nm.receiveShadow = true; nm.castShadow = true; nm.userData.sinColision = true;
    g.setIndex(new THREE.BufferAttribute(new (ix.constructor)(keep), 1)); g.computeBoundingSphere();
    total += mover.length / 3; salida.add(nm);
  }
  return total;
}

function texGris() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#3b3e42'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2600; i++) { const v = 40 + Math.floor(rnd() * 40); g.fillStyle = `rgb(${v},${v + 2},${v + 5})`; g.fillRect(rnd() * 256, rnd() * 256, 2 + rnd() * 3, 2 + rnd() * 3); }
  g.strokeStyle = 'rgba(10,10,12,0.55)'; g.lineWidth = 2; for (let i = 0; i < 8; i++) { g.beginPath(); g.moveTo(0, i * 32); g.lineTo(256, i * 32); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t;
}

export function aplicarEntornoV145({ scene, torre, entorno, mats = {} }) {
  const G = new THREE.Group(); G.name = 'Entorno_V145';
  const informe = {};
  const gris = new THREE.MeshStandardMaterial({ map: texGris(), color: 0xffffff, roughness: 0.88, metalness: 0.05 });
  const madera = new THREE.MeshStandardMaterial({ color: 0x8a5a33, roughness: 0.7 });
  const alu = new THREE.MeshStandardMaterial({ color: 0xc3c7ca, metalness: 0.75, roughness: 0.3 });
  const tierra = new THREE.MeshStandardMaterial({ color: 0x5a4a3a, roughness: 1 });

  // ============ PIN #1: escalera a la costanera (gris oscuro, apoyada en la barranca, baranda de madera de un solo lado) ============
  // Eje de la escalera (medido del modelo): línea de la baranda de madera de (46.20, 34.90) con dirección (0.331, 0.943); cae 0.453 m por metro.
  const RX = 46.20, RY = 34.90, AX = 0.331, AY = 0.943, WX = -0.943, WY = 0.331, PEND = 0.453, S_FIN = 10.5;
  const zTop = (s) => -2.15 - PEND * s; // nivel de pisada a lo largo del eje (s en m)
  const enEscalera = (x, y, z) => {
    const s = (x - RX) * AX + (y - RY) * AY, lat = (x - RX) * WX + (y - RY) * WY;
    return s > 0.25 && s < S_FIN && lat > -0.35 && lat < 2.8 && z < -2.14 && z > -7.2;
  };
  informe.escalonesGris = reasignar([entorno, torre], new Set(['M_PromenadeStone']), (x, y, z) => enEscalera(x, y, z), gris, G);
  // postes de madera existentes: se conservan. Pasamanos continuo de madera sobre los postes (un solo lado)
  const pasamanos = (a, b, r, mt) => { const d = b.clone().sub(a), L = d.length(); const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, L, 10), mt); m.position.copy(a).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); m.castShadow = true; G.add(m); };
  for (let k = 0; k < 7; k++) {
    const p0 = c2g(RX + 0.52 * k, RY + 1.48 * k, -1.21 - 0.71 * k), p1 = c2g(RX + 0.52 * (k + 1), RY + 1.48 * (k + 1), -1.21 - 0.71 * (k + 1));
    pasamanos(p0.clone().add(new THREE.Vector3(0, 0.02, 0)), p1.clone().add(new THREE.Vector3(0, 0.02, 0)), 0.04, madera);
    pasamanos(p0.clone().add(new THREE.Vector3(0, -0.38, 0)), p1.clone().add(new THREE.Vector3(0, -0.38, 0)), 0.025, madera);
  }
  // macizo de apoyo sobre la barranca (la escalera NO tiene estructura elevada): prisma bajo todo el trazado
  const forma = new THREE.Shape();
  forma.moveTo(0.2, zTop(0.2) - 0.06); forma.lineTo(S_FIN, zTop(S_FIN) - 0.06); forma.lineTo(S_FIN, -9.4); forma.lineTo(0.2, -9.4); forma.closePath();
  const relleno = new THREE.Mesh(new THREE.ExtrudeGeometry(forma, { depth: 3.1, bevelEnabled: false }), tierra);
  const phi = Math.atan2(AY, AX); // local +x -> eje de la escalera (canon)
  relleno.rotation.y = phi; relleno.userData.sinColision = true; relleno.receiveShadow = true;
  const o = c2g(RX + WX * 2.8, RY + WY * 2.8, 0); relleno.position.set(o.x, 0, o.z); G.add(relleno);
  // rellanos de acople: arriba a ras de la explanada (z -2.10) y abajo a ras del terreno (z -6.65)
  const losa = (s0, s1, z0, z1) => {
    const L = s1 - s0, m = new THREE.Mesh(new THREE.BoxGeometry(L, z1 - z0, 3.1), gris);
    m.rotation.y = phi; m.userData.sinColision = true; m.castShadow = true; m.receiveShadow = true;
    const cs = (s0 + s1) / 2, cl = 2.8 - 1.55, cx = RX + AX * cs + WX * cl, cy = RY + AY * cs + WY * cl;
    m.position.copy(c2g(cx, cy, (z0 + z1) / 2)); return m;
  };
  G.add(losa(-0.7, 0.45, -2.45, -2.11));
  G.add(losa(S_FIN - 0.1, S_FIN + 1.5, -7.05, zTop(S_FIN) + 0.02));

  // vegetación de hojas grandes y helechos alrededor, con tramos de arboleda cerrada sobre el recorrido
  const hojaMat = new THREE.MeshStandardMaterial({ color: 0x2f6b34, roughness: 0.75, side: THREE.DoubleSide });
  const hojaMat2 = new THREE.MeshStandardMaterial({ color: 0x3f8a3d, roughness: 0.75, side: THREE.DoubleSide });
  const heleMat = new THREE.MeshStandardMaterial({ color: 0x4d9a45, roughness: 0.8, side: THREE.DoubleSide });
  const troncoMat = new THREE.MeshStandardMaterial({ color: 0x4a3626, roughness: 0.95 });
  const copaMat = new THREE.MeshStandardMaterial({ color: 0x2a5e2e, roughness: 0.9 });
  const hojaGeo = new THREE.SphereGeometry(1, 10, 6); hojaGeo.scale(0.22, 0.012, 0.75);
  const planta = (cx, cy, cz, esc) => {
    const g = new THREE.Group(); g.position.copy(c2g(cx, cy, cz));
    const n = 7 + Math.floor(rnd() * 5);
    for (let i = 0; i < n; i++) {
      const h = new THREE.Mesh(hojaGeo, rnd() > 0.5 ? hojaMat : hojaMat2); const a = rnd() * Math.PI * 2, inc = 0.5 + rnd() * 0.6;
      h.scale.setScalar(esc * (0.8 + rnd() * 0.6)); h.rotation.set(-inc, a, 0, 'YXZ'); h.position.set(Math.cos(a) * 0.12 * esc, 0.35 * esc, Math.sin(a) * 0.12 * esc);
      h.castShadow = true; g.add(h);
    }
    G.add(g);
  };
  const helecho = (cx, cy, cz, esc) => {
    const g = new THREE.Group(); g.position.copy(c2g(cx, cy, cz));
    for (let i = 0; i < 11; i++) {
      const f = new THREE.Mesh(new THREE.ConeGeometry(0.05 * esc, 0.9 * esc, 4), heleMat); const a = (i / 11) * Math.PI * 2 + rnd() * 0.4;
      f.position.set(Math.cos(a) * 0.18 * esc, 0.38 * esc, Math.sin(a) * 0.18 * esc); f.rotation.set(Math.sin(a) * 0.9, 0, -Math.cos(a) * 0.9); g.add(f);
    }
    G.add(g);
  };
  const enEje = (s, lat) => ({ x: RX + AX * s + WX * lat, y: RY + AY * s + WY * lat });
  for (let s = 0.8; s < S_FIN + 1.5; s += 0.95) {
    for (const lat of [-1.1 - rnd() * 0.9, 3.0 + rnd() * 1.2]) {
      const q = enEje(s + rnd() * 0.5, lat), z = zTop(Math.min(s, S_FIN)) - 0.2;
      planta(q.x, q.y, z, 1.0 + rnd() * 0.9);
      if (rnd() > 0.35) { const r = enEje(s + 0.45, lat + (lat < 0 ? -0.6 : 0.6)); helecho(r.x, r.y, z - 0.05, 0.9 + rnd() * 0.7); }
    }
  }
  const arbol = (cx, cy, cz, alto) => {
    const t = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.2, alto, 8), troncoMat); t.position.copy(c2g(cx, cy, cz + alto / 2)); t.castShadow = true; G.add(t);
    for (let i = 0; i < 4; i++) { const c = new THREE.Mesh(new THREE.IcosahedronGeometry(1.05 + rnd() * 0.5, 0), copaMat); c.position.copy(c2g(cx + (rnd() - 0.5) * 1.2, cy + (rnd() - 0.5) * 1.2, cz + alto + 0.2 + rnd() * 0.8)); c.castShadow = true; G.add(c); }
  };
  for (const [s, lat] of [[2.3, 3.6], [4.2, -1.6], [6.0, 3.8], [7.8, -1.7], [9.6, 3.6]]) { const q = enEje(s, lat), z = zTop(Math.min(s, S_FIN)) - 0.4; arbol(q.x, q.y, z, 3.6 + rnd() * 1.2); }
  // copas que cierran el paso sobre dos tramos de la escalera (sin tapar la vista cenital completa)
  for (const [s, lat] of [[3.6, 0.9], [8.2, 1.0]]) { const q = enEje(s, lat), z = zTop(s) + 2.7; for (let i = 0; i < 3; i++) { const c = new THREE.Mesh(new THREE.IcosahedronGeometry(1.0 + rnd() * 0.4, 0), copaMat); c.position.copy(c2g(q.x + (rnd() - 0.5) * 1.6, q.y + (rnd() - 0.5) * 1.6, z + rnd() * 0.5)); G.add(c); } }

  // ============ PIN #2: muro de la escalera del frente — más bajo y con barandas ============
  const quitado = torre ? retirarTriangulos(torre, [{ tag: 'muro_escalera_frente', mat: 'M_PorticoSand', caja: [38.49, 40.61, 14.69, 14.93, -1.66, 0.86] }]) : {};
  informe.muroRetirado = quitado.muro_escalera_frente ? quitado.muro_escalera_frente.n : 0;
  const zEsc = (x) => -0.05 - 0.655 * (x - 38.5); // pisada de la escalera del frente
  const matPortico = mats.M_PorticoSand || new THREE.MeshStandardMaterial({ color: 0xcdbd9a, roughness: 0.85 });
  const perfil = new THREE.Shape();
  perfil.moveTo(38.5, -1.65); perfil.lineTo(40.6, -1.65); perfil.lineTo(40.6, zEsc(40.6) + 0.5); perfil.lineTo(38.5, zEsc(38.5) + 0.5); perfil.closePath();
  const muro = new THREE.Mesh(new THREE.ExtrudeGeometry(perfil, { depth: 0.22, bevelEnabled: false }), matPortico);
  muro.position.z = -14.92; muro.castShadow = true; muro.receiveShadow = true; muro.userData.sinColision = false; G.add(muro);
  // baranda de aluminio sobre el muro: postes + pasamanos paralelo a la escalera (h = 0.95 m sobre la pisada)
  const yb = 14.81;
  for (const x of [38.58, 39.28, 39.98, 40.54]) {
    const p = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.5 + 0.0, 10), alu); p.position.copy(c2g(x, yb, zEsc(x) + 0.5 + 0.25)); p.castShadow = true; G.add(p);
  }
  pasamanos(c2g(38.5, yb, zEsc(38.5) + 0.97), c2g(40.6, yb, zEsc(40.6) + 0.97), 0.03, alu);
  pasamanos(c2g(38.5, yb, zEsc(38.5) + 0.72), c2g(40.6, yb, zEsc(40.6) + 0.72), 0.018, alu);
  scene.add(G);
  return { grupo: G, informe };
}
