// V155 · Estilismo arquitectónico y detalles de mobiliario para Planta Tipo (P2..P13) y Terraza P14.
// Complementa el mobiliario canónico existente del GLB sin alterar ningún Candado P0 (cocina lineal + heladera 2 puertas,
// parrilla junto a cocina + balcón libre, barandas vidrio laminado h=1,11m, pileta rectangular 3,5x9m sin pérgola de lamas).
// Todas las piezas son estáticas (sinColision: true) y consolidadas por lote.js a costo casi cero en draw calls.
import * as THREE from 'three';

const X_MID = 14.455;
const c2g = (X, Y, Z) => new THREE.Vector3(X, Z, -Y);

export function aplicarMobiliarioV155({ scene, datos }) {
  const G = new THREE.Group();
  G.name = 'Mobiliario_Detalle_V155';

  const M = (hex, r = 0.7, m = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: hex, roughness: r, metalness: m, ...extra });
  const matLaton = M(0xcfa96c, 0.26, 0.84); matLaton.name = 'M_V155_Laton';
  const matLed = M(0xfff4df, 0.35, 0, { emissive: 0xffe4b8, emissiveIntensity: 2.3 }); matLed.name = 'M_V155_LedCalido';
  const matCojinTierra = M(0xa67858, 0.88); matCojinTierra.name = 'M_V155_CojinTierra';
  const matCojinArena = M(0xd8cbb8, 0.88); matCojinArena.name = 'M_V155_CojinArena';
  const matCojinOliva = M(0x6d7763, 0.88); matCojinOliva.name = 'M_V155_CojinOliva';
  const matCeramica = M(0xf0ebe2, 0.22, 0.05); matCeramica.name = 'M_V155_Ceramica';
  const matTravertino = M(0xdfd6c7, 0.34, 0.04); matTravertino.name = 'M_V155_Travertino';
  const matTeca = M(0x9b6e42, 0.54); matTeca.name = 'M_V155_Teca';
  const matLinoOut = M(0xefe9dd, 0.86); matLinoOut.name = 'M_V155_LinoOut';
  const matToalla = M(0xc4b49e, 0.90); matToalla.name = 'M_V155_Toalla';
  const matOscuro = M(0x1f2227, 0.36, 0.55); matOscuro.name = 'M_V155_MetalOscuro';
  const matAcero = M(0xc8ced3, 0.24, 0.86); matAcero.name = 'M_V155_Acero';
  const matHoja = M(0x3f6e35, 0.80); matHoja.name = 'M_V155_Follaje';

  const box = (X, Y, Z, w, h, d, mt, rotY = 0, rotX = 0, rotZ = 0) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mt);
    m.position.copy(c2g(X, Y, Z));
    if (rotX || rotY || rotZ) m.rotation.set(rotX, rotY, rotZ);
    m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
    G.add(m); return m;
  };
  const cyl = (X, Y, Z, rt, rb, h, seg, mt, rotX = 0) => {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mt);
    m.position.copy(c2g(X, Y, Z));
    if (rotX) m.rotation.x = rotX;
    m.castShadow = true; m.receiveShadow = true; m.userData.sinColision = true;
    G.add(m); return m;
  };

  // ===================================================================================================================
  // 1) PLANTA TIPO (P2..P13): detalles boutique en Living, Comedor, Cocina, Master Suite y Balcón (Unidades A y B)
  // ===================================================================================================================
  const N = (datos && datos.niveles) || {};
  // Colocamos detalles ricos en P10 (piso muestra) y elementos clave de iluminación/estilo en todos los niveles P2..P13
  for (let p = 2; p <= 13; p++) {
    const z0 = N['P' + p];
    if (z0 === undefined) continue;
    const esMuestra = (p === 10 || p === 8 || p === 12 || p === 2);

    for (const isA of [true, false]) {
      const ux = (xA) => (isA ? xA : 2 * X_MID - xA);
      const sgn = isA ? 1 : -1;

      // ---- Lámpara colgante lineal arquitectónica sobre mesa comedor (X_A=20.00..22.25, Y=12.00)
      const cxCom = ux(21.12);
      box(cxCom, 12.00, z0 + 1.88, 1.48, 0.045, 0.06, matLaton);
      box(cxCom, 12.00, z0 + 1.855, 1.42, 0.015, 0.04, matLed);
      for (const ox of [-0.54, 0.54]) cyl(cxCom + ox, 12.00, z0 + 2.15, 0.006, 0.006, 0.54, 6, matOscuro);

      // ---- Tira LED cálida bajo alacena cocina (X_A=14.95, Y=11.0..13.2) + tira LED living cielorraso
      box(ux(14.94), 12.10, z0 + 1.48, 0.04, 0.015, 2.20, matLed);
      box(ux(25.55), 12.35, z0 + 2.41, 2.60, 0.02, 0.06, matLed);

      // ---- Camino de mesa + centro de mesa escultórico sobre mesa de comedor (Z = z0 + 0.78)
      box(cxCom, 12.00, z0 + 0.785, 1.85, 0.008, 0.34, matCojinArena);
      cyl(cxCom, 12.00, z0 + 0.83, 0.16, 0.10, 0.08, 12, matCeramica);

      // ---- Almohadones en los 2 sofás enfrentados del living (X_A = 23.60..24.48 y 26.68..27.56, Y = 11.20..13.55)
      for (const [xBase, xOff, rot] of [[23.88, 0, 0.18], [27.28, 0, -0.18]]) {
        box(ux(xBase), 11.62, z0 + 0.58, 0.14, 0.32, 0.36, matCojinTierra, 0, 0, sgn * rot);
        box(ux(xBase), 12.38, z0 + 0.58, 0.14, 0.30, 0.34, matCojinArena, 0, 0, sgn * rot);
        box(ux(xBase), 13.14, z0 + 0.58, 0.14, 0.32, 0.36, matCojinOliva, 0, 0, sgn * rot);
      }

      if (esMuestra) {
        // ---- Mesa ratona estilizada (X_A=25.02..26.14, Y=11.82..12.92, Z=z0+0.40): bandeja travertino + libros + florero
        const mxL = ux(25.58);
        box(mxL - sgn * 0.16, 12.35, z0 + 0.415, 0.42, 0.025, 0.34, matTravertino);
        cyl(mxL - sgn * 0.16, 12.35, z0 + 0.51, 0.065, 0.085, 0.17, 10, matCeramica);
        box(mxL + sgn * 0.20, 12.48, z0 + 0.418, 0.28, 0.032, 0.22, matCojinTierra);
        box(mxL + sgn * 0.20, 12.48, z0 + 0.448, 0.24, 0.026, 0.19, matCeramica);

        // ---- Lámpara de pie arquitectónica en esquina Sur-Este del Living (X_A=27.45, Y=10.75)
        const lx = ux(27.45);
        cyl(lx, 10.75, z0 + 0.05, 0.16, 0.17, 0.03, 12, matOscuro);
        cyl(lx, 10.75, z0 + 0.82, 0.015, 0.015, 1.54, 8, matLaton);
        cyl(lx, 10.75, z0 + 1.62, 0.16, 0.20, 0.24, 14, matLed);

        // ---- Detalles sobre barra desayunadora (X_A=17.56, Y=11.90, Z=z0+0.93): frutera + cafetera espresso
        cyl(ux(17.55), 11.45, z0 + 0.97, 0.14, 0.08, 0.075, 12, matCeramica);
        box(ux(17.54), 12.56, z0 + 1.07, 0.22, 0.28, 0.28, matOscuro);
        box(ux(17.64), 12.56, z0 + 1.12, 0.04, 0.18, 0.16, matAcero);

        // ---- Master Suite (X_A=25.00..27.05, Y=1.85..3.92): 2 lámparas de mesa de luz + cojines lumbares
        for (const nx of [24.70, 27.34]) {
          cyl(ux(nx), 2.14, z0 + 0.65, 0.06, 0.08, 0.18, 10, matLaton);
          cyl(ux(nx), 2.14, z0 + 0.80, 0.10, 0.13, 0.16, 12, matLed);
        }
        box(ux(26.02), 2.52, z0 + 0.68, 0.72, 0.22, 0.14, matCojinTierra, 0, -0.22, 0);

        // ---- Maceta decorativa con follaje y farol cálido en el balcón (respetando paso libre Candado 5!)
        const bxP = ux(27.55);
        cyl(bxP, 16.55, z0 + 0.24, 0.24, 0.18, 0.44, 12, matTravertino);
        const f1 = new THREE.Mesh(new THREE.IcosahedronGeometry(0.32, 1), matHoja);
        f1.position.copy(c2g(bxP, 16.55, z0 + 0.72)); f1.castShadow = true; f1.userData.sinColision = true; G.add(f1);
      }
    }
  }

  // ===================================================================================================================
  // 2) TERRAZA P14 (Z = 47.01, Candado 10 intacto: pileta 3,5x9m, galería semicubierta, sin pérgola de lamas)
  // ===================================================================================================================
  const zT = (datos && datos.terraza && datos.terraza.z) || 47.01;

  // Par de camastros de teca + lino en Solárium Oeste (X=5.4, Y=12.6) + mesa auxiliar travertino
  for (const dy of [-0.62, 0.62]) {
    const cy = 12.6 + dy;
    for (const lx of [-0.88, 0.88]) for (const ly of [-0.30, 0.30]) box(5.4 + lx, cy + ly, zT + 0.12, 0.06, 0.24, 0.06, matTeca);
    box(5.4, cy, zT + 0.25, 2.06, 0.08, 0.74, matTeca);
    box(5.12, cy, zT + 0.335, 1.42, 0.09, 0.68, matLinoOut);
    box(6.06, cy, zT + 0.52, 0.66, 0.085, 0.68, matLinoOut, 0, 0, -0.46);
    cyl(6.24, cy, zT + 0.69, 0.065, 0.065, 0.54, 10, matToalla, Math.PI / 2);
    box(4.78, cy, zT + 0.39, 0.56, 0.025, 0.64, matToalla);
  }
  cyl(5.7, 12.6, zT + 0.42, 0.26, 0.26, 0.035, 14, matTravertino);
  cyl(5.7, 12.6, zT + 0.205, 0.03, 0.14, 0.41, 10, matTeca);

  // Juegos de living exterior en ambas galerías semicubiertas (Este X=24.4 y Oeste X=4.6, Y=8.4)
  for (const gx of [24.4, 4.6]) {
    // Sofá exterior de teca 3 cuerpos mirando al Norte (río)
    box(gx, 7.65, zT + 0.20, 2.15, 0.12, 0.82, matTeca);
    box(gx, 7.68, zT + 0.34, 2.02, 0.16, 0.74, matLinoOut);
    box(gx, 7.34, zT + 0.60, 2.02, 0.38, 0.18, matLinoOut);
    box(gx - 0.65, 7.48, zT + 0.54, 0.38, 0.30, 0.14, matCojinTierra);
    box(gx + 0.65, 7.48, zT + 0.54, 0.38, 0.30, 0.14, matCojinOliva);
    // Mesa baja de travertino y teca + farol cálido
    box(gx, 8.75, zT + 0.34, 1.24, 0.045, 0.68, matTravertino);
    for (const sx of [-0.52, 0.52]) for (const sy of [-0.26, 0.26]) box(gx + sx, 8.75 + sy, zT + 0.16, 0.05, 0.32, 0.05, matTeca);
    cyl(gx, 8.75, zT + 0.46, 0.075, 0.075, 0.18, 10, matLed);
    // 2 sillones individuales flanqueando
    for (const sx of [-1.42, 1.42]) {
      box(gx + sx, 8.75, zT + 0.20, 0.78, 0.12, 0.78, matTeca);
      box(gx + sx, 8.75, zT + 0.34, 0.70, 0.16, 0.70, matLinoOut);
      box(gx + sx + (sx > 0 ? 0.30 : -0.30), 8.75, zT + 0.58, 0.16, 0.36, 0.70, matLinoOut);
    }
  }

  // Pasamanos de acero inoxidable en la escalera de ingreso de la pileta rectangular (X=9.9..11.2, Y=11.11..12.6)
  cyl(10.05, 11.45, zT + 0.38, 0.022, 0.022, 0.76, 10, matAcero);
  cyl(10.05, 12.25, zT + 0.38, 0.022, 0.022, 0.76, 10, matAcero);
  box(10.05, 11.85, zT + 0.76, 0.044, 0.044, 0.84, matAcero);

  scene.add(G);
  return { grupo: G };
}
