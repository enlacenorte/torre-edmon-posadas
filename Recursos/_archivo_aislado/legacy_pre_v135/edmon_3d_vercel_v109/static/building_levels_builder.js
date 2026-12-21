/**
 * Harmonized Building Levels Builder (V108 — Unified Global Coordinates from 01_GEOMETRIA_MAESTRA_EDMON.json).
 *
 * ALL 4 LEVELS SHARE THE EXACT SAME (X, Y, Z) FRAME AS EXTERIOR V107 AND FLOOR 10:
 *   - Planta Baja (PB ±0,00 — Plano 2B): Calle Beato Roque Gonzalez on EAST (+X = 36.4..46.5).
 *     Looking West (-X) from street: LEFT (South Y=0..3.4) = Gate #1 (+2.80 Entrepiso next to Neighbor) |
 *     CENTER = Ybira Pita Tree + Portal 414 + 5.23m Hall de Acceso (Elevators A & B separated 10.4m!) |
 *     RIGHT (North Y=16.7..23.9) = Paired Gates #2 (PB 17 garages b1..b17) & #3 (Subsuelo -2.80 ramp).
 *   - Subsuelo (SS -2,80 — Plano 1B): Exact 22 bays (a1..a22), Cabina Trafo, Grupo Electrogeno, Bauleras,
 *     and Central 20m² Elevator Hall with Elevators A & B & Service in EXACT vertical plumb!
 *   - Entrepiso (EP +2,80 — Plano 3B): Arrival of South ramp from Gate #1, exact 16 bays (c1..c16),
 *     Gym/Bauleras sector, and Elevators A & B & Service in EXACT vertical plumb!
 *   - Terraza (P14 +47,00 — Plano 04): 25m T-shaped infinity pool + pure glass parapet + 57-slat pergola
 *     + Gym + SUM + closed overrun boxes for A & B + active Service Elevator & Staircase opening to terrace!
 */
import * as THREE from 'three';
import {
  archBox,
  archVec,
  buildParanaPanorama,
  buildPlumbCores,
  createCanonMaterials,
  localBox,
} from '/static/canon_geom.js';

function addStylizedCar(parent, ax, ay, rotY, colorHex, mats) {
  const car = new THREE.Group();
  car.position.copy(archVec(ax, ay, 0));
  car.rotation.y = rotY;
  const bodyMat = new THREE.MeshStandardMaterial({ color: colorHex, roughness: 0.28, metalness: 0.65 });
  car.add(localBox('Car_Body', 1.80, 0.56, 4.30, 0, 0.50, 0, bodyMat));
  car.add(localBox('Car_Cabin', 1.54, 0.52, 2.20, 0, 1.02, -0.18, mats.windowGlass));
  car.add(localBox('Car_Roof', 1.50, 0.08, 1.80, 0, 1.30, -0.18, bodyMat));
  for (const wx of [-0.86, 0.86]) {
    for (const wz of [-1.32, 1.32]) {
      const w = new THREE.Mesh(new THREE.CylinderGeometry(0.30, 0.30, 0.20, 14), mats.aluarBlack);
      w.rotation.z = Math.PI / 2;
      w.position.set(wx, 0.30, wz);
      car.add(w);
    }
  }
  parent.add(car);
}

function addParkingBayArch(parent, ax, ay, w, l, rotY, mats, carColor = null) {
  const g = new THREE.Group();
  g.position.copy(archVec(ax, ay, 0.018));
  g.rotation.y = rotY;
  const lineL = new THREE.Mesh(new THREE.PlaneGeometry(0.08, l), mats.parkingLine);
  lineL.rotation.x = -Math.PI / 2;
  lineL.position.set(-w / 2, 0, 0);
  const lineR = new THREE.Mesh(new THREE.PlaneGeometry(0.08, l), mats.parkingLine);
  lineR.rotation.x = -Math.PI / 2;
  lineR.position.set(w / 2, 0, 0);
  const lineB = new THREE.Mesh(new THREE.PlaneGeometry(w, 0.08), mats.parkingLine);
  lineB.rotation.x = -Math.PI / 2;
  lineB.position.set(0, 0, -l / 2);
  g.add(lineL, lineR, lineB);
  parent.add(g);
  if (carColor !== null) addStylizedCar(parent, ax, ay, rotY, carColor, mats);
}

function addFireExtinguisherArch(parent, name, ax, ay, mats) {
  const g = new THREE.Group();
  g.name = name;
  g.position.copy(archVec(ax, ay, 0));
  const plate = localBox(`${name}_Plate`, 0.34, 0.72, 0.03, 0, 1.32, 0, mats.fireRed);
  const cyl = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.085, 0.46, 14), mats.fireRed);
  cyl.position.set(0, 1.18, 0.11);
  const nozzle = localBox(`${name}_Noz`, 0.04, 0.12, 0.06, 0, 1.46, 0.11, mats.aluarBlack);
  g.add(plate, cyl, nozzle);
  parent.add(g);
}

function addFloorArrowArch(parent, name, ax, ay, rotY, mats) {
  const g = new THREE.Group();
  g.name = name;
  g.position.copy(archVec(ax, ay, 0.022));
  g.rotation.y = rotY;
  const shaft = new THREE.Mesh(new THREE.PlaneGeometry(0.28, 1.8), mats.parkingLine);
  shaft.rotation.x = -Math.PI / 2;
  const head = new THREE.Mesh(new THREE.ConeGeometry(0.45, 0.7, 3), mats.parkingLine);
  head.rotation.x = -Math.PI / 2;
  head.position.set(0, 0.01, -1.15);
  g.add(shaft, head);
  parent.add(g);
}

function makePlaqueMat(text, bg = '#1c1917', fg = '#e8c47a', fontPx = 44) {
  const cv = document.createElement('canvas');
  cv.width = 512;
  cv.height = 128;
  const ctx = cv.getContext('2d');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, 512, 128);
  ctx.strokeStyle = fg;
  ctx.lineWidth = 4;
  ctx.strokeRect(4, 4, 504, 120);
  ctx.fillStyle = fg;
  ctx.font = `700 ${fontPx}px "Space Grotesk", "Segoe UI", sans-serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 256, 66);
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  return new THREE.MeshStandardMaterial({ map: tex, roughness: 0.35, metalness: 0.3 });
}

const p = (id, label, ax, ay, az, tx, ty, tz, lens = 19, extra = {}) => ({
  id,
  label,
  pos: [ax, az, -ay],
  target: [tx, tz, -ty],
  lens,
  ...extra,
});

// =============================================================================
// 1. PLANTA BAJA (PB ±0,00 — Plano Ejecutivo 2B + 01 Carpintería PB)
// =============================================================================
export function buildPlantaBajaScene(canon) {
  const root = new THREE.Group();
  root.name = 'Planta_Baja_2B_Armonizada';
  const ceilingGroup = new THREE.Group();
  ceilingGroup.name = 'Techos_PB';
  root.add(ceilingGroup);

  const mats = createCanonMaterials();
  const elevators = [];
  const H_HALL = canon.tower_envelope.pb_hall_clear_h; // 5.23m
  const H_GAR = 3.05;

  // Calle Beato Roque Gonzalez on EAST (X = 36.4..48.0), Gutter (Cordón Cuneta X = 36.22..36.82),
  // Pedestrian Sidewalks (X = 34.2..36.22) + Lowered Concrete Vehicle Aprons (Vados) at Gate #1 & Gates #2/#3!
  const curbMat = new THREE.MeshStandardMaterial({ color: 0x9b968d, roughness: 0.78 });
  const apronMat = new THREE.MeshStandardMaterial({ color: 0x5c5853, roughness: 0.85 });
  archBox(root, 'PB_Street', 36.4, 48.0, -6.0, 30.0, -0.25, -0.04, mats.asphalt);
  // Continuous concrete street gutter (cuneta) along asphalt edge
  archBox(root, 'PB_Gutter', 36.40, 36.85, -6.0, 30.0, -0.20, -0.035, curbMat);
  // Raised Pedestrian Sidewalk + Cordón Cuneta (ONLY outside the vehicle driveways!)
  for (const [ya, yb] of [[-6.0, 0.10], [3.40, 16.62], [24.10, 30.0]]) {
    archBox(root, `PB_Sidewalk_${ya}`, 34.20, 36.22, ya, yb, -0.20, 0.10, mats.balconyFloor);
    archBox(root, `PB_Curb_${ya}`, 36.22, 36.42, ya, yb, -0.20, 0.11, curbMat);
  }
  // Lowered Vehicle Driveway Apron (Vado) — Gate #1 South (Y = 0.10..3.40) + transition wings
  archBox(root, 'PB_Vado1_Apron', 33.20, 36.42, 0.25, 3.25, -0.20, -0.015, apronMat);
  archBox(root, 'PB_Vado1_WingS', 34.20, 36.42, 0.10, 0.25, -0.20, 0.04, curbMat);
  archBox(root, 'PB_Vado1_WingN', 34.20, 36.42, 3.25, 3.40, -0.20, 0.04, curbMat);
  // Lowered Vehicle Driveway Apron (Vado) — Paired North Gates #2 & #3 (Y = 16.62..24.10) + lane divider
  archBox(root, 'PB_Vado23_Apron', 32.80, 36.42, 16.82, 23.90, -0.20, -0.015, apronMat);
  archBox(root, 'PB_Vado23_WingS', 34.20, 36.42, 16.62, 16.82, -0.20, 0.04, curbMat);
  archBox(root, 'PB_Vado23_WingN', 34.20, 36.42, 23.90, 24.10, -0.20, 0.04, curbMat);
  archBox(root, 'PB_Vado23_LaneLine', 34.10, 36.32, 20.28, 20.40, -0.012, -0.004, mats.parkingLine);

  // Adjacent South Neighbor Building (Parcela 17) strictly at Y < 0.00 (LEFT when looking West from street!)
  archBox(root, 'Lindero_Sur_Brick', 10.0, 34.2, -9.0, 0.0, 0, 2.95, mats.brick);
  archBox(root, 'Lindero_Sur_Upper', 10.0, 34.2, -9.0, 0.0, 2.95, 10.15, mats.plaster);

  // Main Ground Slab covering West Garage Deck (X = -11.5..0) + Tower Footprint (X = 0..34.2, Y = 0..24.4)
  archBox(root, 'PB_Slab', -11.8, 34.2, 0.0, 24.4, -0.22, 0.0, mats.concrete);
  // Double-Height Lobby GLOSSY DARK VEINED MARBLE Floor (V109 Ultra-Luxury Canon!) + Matte Black LED Ceiling
  archBox(root, 'PB_Hall_Floor', 7.2, 28.5, 8.0, 16.5, 0.0, 0.03, mats.darkMarbleFloor);
  archBox(ceilingGroup, 'PB_Hall_Ceil', 7.0, 28.8, 7.8, 16.6, H_HALL, H_HALL + 0.25, mats.ceiling);
  archBox(ceilingGroup, 'PB_Hall_LED_N', 7.8, 28.0, 16.1, 16.25, H_HALL - 0.04, H_HALL, mats.led2700k, { castShadow: false });
  archBox(ceilingGroup, 'PB_Hall_LED_S', 7.8, 28.0, 8.2, 8.35, H_HALL - 0.04, H_HALL, mats.led2700k, { castShadow: false });
  archBox(ceilingGroup, 'PB_Gar_CeilW', -11.8, 7.0, 0.0, 24.4, H_GAR, H_GAR + 0.22, mats.concrete);
  archBox(ceilingGroup, 'PB_Gar_CeilN', 7.0, 34.2, 16.6, 24.4, H_GAR, H_GAR + 0.22, mats.concrete);
  archBox(ceilingGroup, 'PB_Gar_LED1', -4.2, -3.9, 2.0, 22.0, H_GAR - 0.04, H_GAR, mats.led2700k, { castShadow: false });
  archBox(ceilingGroup, 'PB_Gar_LED2', 8.0, 28.0, 18.8, 19.1, H_GAR - 0.04, H_GAR, mats.led2700k, { castShadow: false });

  // =========================================================================
  // STREET FACADE AT X = 33.8 (COHERENT WITH BROCHURE 07_ref / 09_ref / 11_ref / 17_ref!)
  // LEFT=South Gate #1 | CENTER=Ybira Pita + Grand Portal 414 | RIGHT=Paired Gates #2 & #3
  // =========================================================================
  const darkMarble = new THREE.MeshStandardMaterial({ color: 0x5c534c, roughness: 0.24, metalness: 0.14 });
  const warmGold = new THREE.MeshStandardMaterial({
    color: 0xe8c47a,
    emissive: 0xdca54b,
    emissiveIntensity: 0.65,
    roughness: 0.25,
    metalness: 0.78,
  });

  // Helper: crisp architectural '414' signage texture (matches 09_ref)
  function makeSignTexture(text, bg = '#6e6a64', fg = '#f5f0e6', fontPx = 92) {
    const cv = document.createElement('canvas');
    cv.width = 256;
    cv.height = 128;
    const ctx = cv.getContext('2d');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 256, 128);
    ctx.fillStyle = fg;
    ctx.font = `700 ${fontPx}px "Space Grotesk", "Segoe UI", sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, 128, 66);
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace;
    return new THREE.MeshStandardMaterial({ map: tex, roughness: 0.4, metalness: 0.25 });
  }

  // GATE #1 (SOUTH, LEFT from street, Y = 0.0..3.45, ramp +2.80 to Entrepiso — 100% unobstructed!)
  archBox(root, 'Gate1_PierS', 33.2, 34.3, 0.0, 0.30, 0, 3.20, mats.concrete);
  archBox(root, 'Gate1_PierN', 33.2, 34.3, 3.25, 3.55, 0, 3.20, mats.concrete);
  archBox(root, 'Gate1_Lintel', 33.2, 34.3, 0.0, 3.55, 2.65, 3.25, mats.concrete);
  archBox(root, 'Gate1_LED', 34.26, 34.32, 0.25, 3.30, 2.62, 2.67, mats.led2700k, { castShadow: false });
  // Smooth flush vehicle apron (zero curb/wall obstruction!)
  archBox(root, 'Gate1_Apron', 33.2, 36.6, 0.28, 3.28, -0.06, 0.01, mats.balconyFloor);
  // Top-retracted/partially-open black slatted gate slats (clear vehicle entry height!)
  for (let i = 0; i < 6; i++) {
    archBox(root, `Gate1_Slat_${i}`, 33.74, 33.82, 0.32, 3.22, 2.02 + i * 0.10, 2.07 + i * 0.10, mats.aluarBlack);
  }
  const rampEP = localBox('PB_Ramp_EP', 15.0, 0.18, 3.0, 24.5, 1.15, -1.75, mats.concreteDark);
  rampEP.rotation.z = -Math.atan(2.4 / 15.0);
  root.add(rampEP);
  archBox(root, 'Gate1_RampWall', 10.0, 33.8, 3.45, 3.70, 0, 3.15, mats.concrete);

  // PATRIMONIAL TREE YBIRA PITA + FROSTED GLASS FRONTAGE (CENTER-LEFT, Y = 3.55..11.15 — matches 09_ref & 11_ref!)
  archBox(root, 'PB_GlassFence_Top', 33.78, 33.83, 3.55, 11.15, 1.25, 2.75, mats.pureBalconyGlass, { castShadow: false });
  archBox(root, 'PB_GlassFence_Frost', 33.78, 33.83, 3.55, 11.15, 0.08, 1.25, mats.windowGlass, { castShadow: false });
  for (let py = 3.55; py <= 11.20; py += 1.26) {
    archBox(root, `PB_FPost_${py.toFixed(1)}`, 33.74, 33.86, py - 0.045, py + 0.045, 0, 2.80, mats.aluarBlack);
  }
  archBox(root, 'PB_Garden_Bed', 29.5, 33.7, 3.8, 10.8, 0.0, 0.35, mats.foliageGreen);
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.44, 4.6, 14), mats.bark);
  trunk.position.copy(archVec(31.2, 7.2, 2.3));
  root.add(trunk);
  const canopy = new THREE.Mesh(new THREE.DodecahedronGeometry(3.1, 1), mats.foliageGreen);
  canopy.position.copy(archVec(31.2, 7.2, 5.5));
  canopy.scale.set(1.3, 0.85, 1.3);
  root.add(canopy);

  // MONUMENTAL PORTAL '414' + 6-STEP GRAND STAIRCASE + 4-PANEL GLAZED DOORS (matches 09_ref, 11_ref, 17_ref!)
  archBox(root, 'PB_Port414_S', 32.0, 34.4, 11.12, 11.50, 0, 3.65, mats.concrete);
  archBox(root, 'PB_Port414_N', 32.0, 34.4, 16.05, 16.46, 0, 3.65, mats.concrete);
  archBox(root, 'PB_Port414_Top', 32.0, 34.4, 11.12, 16.46, 3.22, 3.68, mats.concrete);
  // Warm linear LED strips recessed inside the monumental portal (signature 17_ref detail!)
  archBox(root, 'PB_Port414_LED_L', 34.15, 34.21, 11.49, 11.54, 0.25, 3.20, mats.led2700k, { castShadow: false });
  archBox(root, 'PB_Port414_LED_Top1', 34.05, 34.11, 11.52, 16.02, 3.19, 3.23, mats.led2700k, { castShadow: false });
  archBox(root, 'PB_Port414_LED_Top2', 33.45, 33.51, 11.52, 16.02, 3.19, 3.23, mats.led2700k, { castShadow: false });
  // Crisp '414' number on the right concrete pier facing Calle Roque Gonzalez (+X)
  const sign414Mat = makeSignTexture('414', '#726e68', '#faf6ee', 86);
  archBox(root, 'PB_Sign414', 34.40, 34.45, 16.06, 16.45, 2.05, 2.52, sign414Mat);

  // 4-panel black-aluminum entrance glass portal with WIDE-OPEN central sliding doors (clear walk-in entry!)
  archBox(root, 'PB_Vest_FrameT', 33.15, 33.30, 11.50, 16.05, 3.08, 3.22, mats.aluarBlack);
  for (const my of [11.52, 12.70, 14.85, 16.03]) {
    archBox(root, `PB_Vest_Mull_${my.toFixed(2)}`, 33.16, 33.28, my - 0.035, my + 0.035, 0.42, 3.15, mats.aluarBlack);
  }
  // Fixed side glass leaves only — central 2.15m doorway (Y=12.70..14.85) is WIDE OPEN!
  archBox(root, 'PB_Vest_GlassL', 33.20, 33.24, 11.55, 12.68, 0.42, 3.10, mats.pureBalconyGlass, { castShadow: false });
  archBox(root, 'PB_Vest_GlassR', 33.20, 33.24, 14.87, 16.00, 0.42, 3.10, mats.pureBalconyGlass, { castShadow: false });
  // Retracted door pull handles parked cleanly at the outer open edges
  archBox(root, 'PB_Vest_HandleL', 33.30, 33.38, 12.60, 12.64, 1.35, 2.35, mats.aluarBlack);
  archBox(root, 'PB_Vest_HandleR', 33.30, 33.38, 14.91, 14.95, 1.35, 2.35, mats.aluarBlack);
  // Flanking white planters with tropical foliage inside the portal entrance (matches 11_ref!)
  for (const py of [12.05, 15.48]) {
    const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.20, 0.48, 14), mats.ceramicWhite);
    pot.position.copy(archVec(32.5, py, 0.66));
    root.add(pot);
    const bush = new THREE.Mesh(new THREE.DodecahedronGeometry(0.45, 1), mats.foliageGreen);
    bush.position.copy(archVec(32.5, py, 1.25));
    bush.scale.set(0.85, 1.25, 0.85);
    root.add(bush);
  }

  // Grand 6-step concrete entrance staircase ascending from sidewalk (X=36.2) to raised landing (X=33.2)
  archBox(root, 'PB_Landing', 28.4, 34.0, 11.15, 16.40, 0.0, 0.42, mats.balconyFloor);
  for (let s = 0; s < 6; s++) {
    const xStep = 36.15 - s * 0.42;
    const hStep = 0.07 * (s + 1);
    archBox(root, `PB_Step_${s}`, xStep - 0.44, xStep, 9.8 + s * 0.25, 16.40, 0, hStep, mats.balconyFloor);
  }
  // Low wing-wall flanking staircase ONLY (never blocking North vehicle gates!)
  archBox(root, 'PB_Stair_WingN', 34.4, 36.15, 16.36, 16.64, 0, 1.25, mats.concrete);

  // PAIRED NORTH VEHICULAR GATES #2 (PB) & #3 (Subsuelo) — RIGHT from street (Y = 16.65..24.15, 100% UNOBSTRUCTED!)
  archBox(root, 'Gate23_PierS', 33.2, 34.3, 16.64, 16.96, 0, 3.25, mats.concrete);
  archBox(root, 'Gate23_PierMid', 33.2, 34.3, 20.18, 20.52, 0, 3.25, mats.concrete);
  archBox(root, 'Gate23_PierN', 33.2, 34.3, 23.82, 24.20, 0, 3.25, mats.concrete);
  archBox(root, 'Gate23_Lintel', 33.2, 34.3, 16.64, 24.20, 2.70, 3.30, mats.concrete);
  archBox(root, 'Gate23_LED', 34.26, 34.32, 16.92, 23.86, 2.66, 2.72, mats.led2700k, { castShadow: false });
  // Smooth flush vehicle driveway apron directly from street into both gates (ZERO bollards, ZERO curb wall!)
  archBox(root, 'Gate23_Apron', 33.2, 36.6, 16.68, 24.00, -0.06, 0.01, mats.balconyFloor);
  for (let i = 0; i < 6; i++) {
    archBox(root, `Gate2_Sl_${i}`, 33.74, 33.82, 16.98, 20.16, 2.08 + i * 0.10, 2.13 + i * 0.10, mats.aluarBlack);
    archBox(root, `Gate3_Sl_${i}`, 33.74, 33.82, 20.54, 23.80, 2.08 + i * 0.10, 2.13 + i * 0.10, mats.aluarBlack);
  }
  // Descending Ramp from Gate #3 Westward toward Subsuelo (-2.80m)
  const rampSS = localBox('PB_Ramp_SS', 13.5, 0.18, 3.2, 26.5, -1.05, -22.2, mats.concreteDark);
  rampSS.rotation.z = Math.atan(2.2 / 13.5);
  root.add(rampSS);

  // =========================================================================
  // MONUMENTAL DOUBLE-HEIGHT HALL DE ACCESO (5.23m) & LUXURY RECEPTION
  // (Coherent with brochure 14_ref & 16_ref!)
  // =========================================================================
  // Monolithic rectangular architectural concrete piers (matches 11_ref & 16_ref!)
  for (const cy of [8.4, 11.1, 13.8, 16.2]) {
    archBox(root, `PB_MonolithCol_${cy}`, 28.05, 28.85, cy - 0.32, cy + 0.32, 0, H_HALL, mats.concreteDark);
  }
  // Double-height mullioned curtain wall facing Calle Roque Gonzalez (+X) & North garden
  archBox(root, 'PB_Hall_GlazeE_S', 28.32, 28.38, 8.2, 11.8, 0.03, H_HALL, mats.pureBalconyGlass, { castShadow: false });
  archBox(root, 'PB_Hall_GlazeE_Top', 28.32, 28.38, 11.8, 15.6, 2.75, H_HALL, mats.pureBalconyGlass, { castShadow: false });
  archBox(root, 'PB_Hall_GlazeE_N', 28.32, 28.38, 15.6, 16.4, 0.03, H_HALL, mats.pureBalconyGlass, { castShadow: false });
  archBox(root, 'PB_Hall_GlazeN', 7.4, 28.3, 16.38, 16.44, 0.03, H_HALL, mats.pureBalconyGlass, { castShadow: false });
  // Architectural horizontal & vertical transoms on 5.23m curtain wall (matches 14_ref & 16_ref)
  archBox(root, 'PB_Curtain_Transom1', 28.28, 28.42, 8.2, 16.4, 2.70, 2.80, mats.aluarBlack);
  archBox(root, 'PB_Curtain_Transom2', 28.28, 28.42, 8.2, 16.4, 4.10, 4.18, mats.aluarBlack);
  archBox(root, 'PB_CurtainN_Transom1', 7.4, 28.3, 16.34, 16.48, 2.70, 2.80, mats.aluarBlack);
  for (let mx = 9.5; mx <= 27.5; mx += 2.2) {
    archBox(root, `PB_CurtainN_M_${mx.toFixed(1)}`, mx - 0.04, mx + 0.04, 16.34, 16.48, 0.03, H_HALL, mats.aluarBlack);
  }

  // SIGNATURE BROCHURE 14_ref L-SHAPED RECEPTION DESK + FEATURE BACKDROP WALL!
  // Positioned prominently on the South-East quadrant of the 5.23m Lobby so visitors immediately see Reception upon entering!
  // 1. Full-height veined dark marble + fluted walnut concierge backdrop wall with vertical warm LED coves
  archBox(root, 'PB_Recep_BackMarble', 21.8, 26.2, 8.15, 8.42, 0.03, H_HALL, darkMarble);
  archBox(root, 'PB_Recep_BackFluteL', 21.2, 21.8, 8.18, 8.40, 0.03, H_HALL, mats.walnutFlute);
  archBox(root, 'PB_Recep_BackFluteR', 26.2, 26.8, 8.18, 8.40, 0.03, H_HALL, mats.walnutFlute);
  archBox(root, 'PB_Recep_BackLED_L', 21.78, 21.84, 8.40, 8.46, 0.20, H_HALL - 0.15, mats.led2700k, { castShadow: false });
  archBox(root, 'PB_Recep_BackLED_R', 26.16, 26.22, 8.40, 8.46, 0.20, H_HALL - 0.15, mats.led2700k, { castShadow: false });
  const logoMat = makeSignTexture('TORRE EDMON', '#5c534c', '#e8c47a', 32);
  archBox(root, 'PB_Recep_LogoWall', 22.8, 25.2, 8.43, 8.46, 3.35, 3.95, logoMat);
  // Large Modern Framed Statement Artwork + Dedicated Brass Picture Light above Reception Desk (V109 Canon!)
  archBox(root, 'PB_Recep_ArtFrame', 22.35, 25.65, 8.42, 8.48, 1.38, 3.12, mats.bronze);
  archBox(root, 'PB_Recep_ArtCanvas', 22.44, 25.56, 8.47, 8.50, 1.46, 3.04, mats.terracotta);
  archBox(root, 'PB_Recep_ArtLightBar', 23.10, 24.90, 8.50, 8.72, 3.16, 3.22, mats.bronze);
  archBox(root, 'PB_Recep_ArtLightLED', 23.15, 24.85, 8.60, 8.68, 3.14, 3.16, mats.led2700k, { castShadow: false });

  // 2. Monumental L-shaped Reception Counter (fluted warm walnut base + under-glow LED + thick dark veined marble waterfall top!)
  // Main front run (X = 22.2..26.0, Y = 10.15..10.95) + L return (X = 25.2..26.0, Y = 8.9..10.15)
  archBox(root, 'PB_Recep_FluteBase', 22.25, 25.95, 10.22, 10.85, 0.03, 0.72, mats.walnutFlute);
  archBox(root, 'PB_Recep_LED_Underglow', 22.20, 25.98, 10.84, 10.90, 0.69, 0.73, mats.led2700k, { castShadow: false });
  archBox(root, 'PB_Recep_MarbleFascia', 22.12, 26.06, 10.15, 10.98, 0.72, 1.16, darkMarble);
  archBox(root, 'PB_Recep_MarbleLegL', 22.12, 22.34, 10.15, 10.98, 0.03, 0.72, darkMarble);
  archBox(root, 'PB_Recep_Shelf', 22.4, 24.4, 10.85, 11.12, 0.34, 0.39, mats.walnutSmooth);
  // L-return wing
  archBox(root, 'PB_Recep_ReturnBase', 25.30, 25.95, 9.05, 10.22, 0.03, 0.72, mats.walnutFlute);
  archBox(root, 'PB_Recep_ReturnTop', 25.22, 26.06, 9.00, 10.22, 0.72, 1.16, darkMarble);
  // Concierge workstation monitor inside reception
  archBox(root, 'PB_Recep_Mon', 23.7, 24.3, 10.25, 10.32, 0.85, 1.24, mats.aluarBlack);

  // 3. SCULPTURAL ORGANIC CHANDELIER (14_ref signature double-height atrium focal piece!)
  const chand = new THREE.Group();
  chand.position.copy(archVec(22.2, 13.3, 4.15));
  for (let i = 0; i < 16; i++) {
    const ang = (i / 16) * Math.PI * 2;
    const rad = 1.15 + (i % 3) * 0.42;
    const leaf = new THREE.Mesh(new THREE.OctahedronGeometry(0.16, 0), warmGold);
    leaf.scale.set(1.6, 0.25, 0.7);
    leaf.position.set(Math.cos(ang) * rad, Math.sin(ang * 2) * 0.28, Math.sin(ang) * rad * 0.75);
    leaf.rotation.set(0.3, -ang, 0.2);
    chand.add(leaf);
  }
  const ring1 = new THREE.Mesh(new THREE.TorusGeometry(1.45, 0.022, 8, 36), warmGold);
  ring1.rotation.x = Math.PI / 2 + 0.14;
  const ring2 = new THREE.Mesh(new THREE.TorusGeometry(0.95, 0.018, 8, 32), warmGold);
  ring2.rotation.set(Math.PI / 2 - 0.18, 0.3, 0.2);
  ring2.position.y = -0.25;
  chand.add(ring1, ring2);
  root.add(chand);

  // 4. BROCHURE 16_ref LOBBY LOUNGE + TROPICAL PLANTERS
  archBox(root, 'PB_Lounge_Rug', 12.2, 18.2, 11.4, 15.4, 0.03, 0.05, mats.rug);
  archBox(root, 'PB_Lounge_Sofa1', 12.8, 17.2, 14.3, 15.2, 0.05, 0.44, mats.boucle);
  archBox(root, 'PB_Lounge_Sofa1B', 12.8, 17.2, 15.0, 15.22, 0.44, 0.84, mats.boucle);
  archBox(root, 'PB_Lounge_Sofa2', 12.8, 17.2, 11.6, 12.5, 0.05, 0.44, mats.boucle);
  archBox(root, 'PB_Lounge_Sofa2B', 12.8, 17.2, 11.58, 11.80, 0.44, 0.84, mats.boucle);
  archBox(root, 'PB_Lounge_ChairE', 17.4, 18.3, 12.9, 13.8, 0.05, 0.76, mats.cognac);
  archBox(root, 'PB_Lounge_Table', 13.9, 16.1, 13.0, 13.9, 0.05, 0.40, darkMarble);
  // Sculptural tropical lobby planters (matches 14_ref & 16_ref)
  for (const [px, py] of [[27.4, 15.5], [27.4, 10.4], [19.2, 15.5], [11.8, 15.4]]) {
    const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.26, 0.62, 14), mats.concreteDark);
    pot.position.copy(archVec(px, py, 0.34));
    root.add(pot);
    const leaves = new THREE.Mesh(new THREE.DodecahedronGeometry(0.68, 1), mats.foliageGreen);
    leaves.position.copy(archVec(px, py, 1.35));
    leaves.scale.set(0.85, 1.55, 0.85);
    root.add(leaves);
  }

  // EXACT PLUMB CORES (Ascensor A at X=19.65..21.60, Ascensor B at X=7.31..9.26, Escalera, Ascensor Servicio!)
  buildPlumbCores(root, 'PB', H_HALL, canon, mats, elevators);
  // Backlit Metallic 'CUERPO A' & 'CUERPO B' Plaques on Wood/Marble Elevator Columns (V109 Canon!)
  const matCuerpoA = makePlaqueMat('CUERPO A', '#1e1b18', '#e8c47a', 54);
  const matCuerpoB = makePlaqueMat('CUERPO B', '#1e1b18', '#e8c47a', 54);
  archBox(root, 'PB_Sign_CuerpoA', 19.58, 19.65, 8.85, 9.85, 2.48, 2.86, matCuerpoA);
  archBox(root, 'PB_Sign_CuerpoB', 9.26, 9.33, 8.85, 9.85, 2.48, 2.86, matCuerpoB);
  // Garage Wayfinding Signage, Circulation Arrows & Red Fire Extinguishers in PB Cocheras (2B)
  const matSignPB = makePlaqueMat('PLANTA BAJA · COCHERAS B01-B17', '#181a1e', '#f0c850', 26);
  archBox(root, 'PB_Gar_OverheadSign', -6.0, -2.0, 12.0, 12.12, 2.42, 2.88, matSignPB);
  addFireExtinguisherArch(root, 'PB_Ext_1', -11.4, 10.5, mats);
  addFireExtinguisherArch(root, 'PB_Ext_2', 6.8, 16.5, mats);
  addFloorArrowArch(root, 'PB_Arr_1', -3.6, 13.5, Math.PI, mats);
  addFloorArrowArch(root, 'PB_Arr_2', -3.6, 6.5, Math.PI, mats);

  // =========================================================================
  // EXACT 17 COVERED PB COCHERAS (b1..b17 matching Plano Ejecutivo 2B!)
  // =========================================================================
  archBox(root, 'PB_Gar_WallW', -11.8, -11.55, 0.0, 24.4, 0, H_GAR, mats.concrete);
  archBox(root, 'PB_Gar_WallS', -11.8, 10.0, 0.0, 0.25, 0, H_GAR, mats.concrete);
  archBox(root, 'PB_Gar_WallN', -11.8, 34.2, 24.15, 24.4, 0, H_GAR, mats.concrete);
  const cc = [0x2a313b, 0xc7c4be, 0x3b4d5e, 0x7b322b, 0x1e2024, 0x8a8e94];
  // b1..b11 along West rear wall (11 horizontal bays, X = -8.8, Y = 1.6..22.6)
  for (let i = 0; i < 11; i++) {
    addParkingBayArch(root, -8.8, 1.5 + i * 2.08, 2.0, 5.0, Math.PI / 2, mats, i % 3 === 0 ? cc[i % cc.length] : null);
  }
  // b12..b14 along inner West row (3 bays, X = 1.5..3.5, Y = 1.6..7.6)
  for (let i = 0; i < 3; i++) {
    addParkingBayArch(root, 2.5, 2.2 + i * 2.5, 2.35, 5.0, Math.PI / 2, mats, i === 1 ? cc[2] : null);
  }
  // b15..b16 immediately North of Ascensor B (2 bays, X = 6.2 & 8.8, Y = 13.5)
  addParkingBayArch(root, 5.2, 13.4, 2.45, 5.0, 0, mats, cc[0]);
  addParkingBayArch(root, 7.8, 13.4, 2.45, 5.0, 0, mats, null);
  // b17 along North drive aisle (1 bay, X = 13.5, Y = 22.0) -> TOTAL EXACTLY 17 COCHERAS PB!
  addParkingBayArch(root, 13.5, 22.2, 2.50, 5.0, Math.PI / 2, mats, cc[4]);

  // LOWER RESIDENTIAL TOWER FLOORS (P1..P5) rising cleanly above the 5.23m PB Lobby!
  // Prevents PB street views from ever showing empty sky above the portico.
  for (let fl = 0; fl < 5; fl++) {
    const zb = 5.72 + fl * 3.06;
    archBox(ceilingGroup, `PB_TowerSlab_${fl}`, 0.56, 28.35, 0.0, 17.30, zb - 0.38, zb, mats.plaster);
    archBox(ceilingGroup, `PB_TowerWallE_${fl}`, 28.12, 28.35, 0.0, 14.38, zb, zb + 2.74, mats.plaster);
    archBox(ceilingGroup, `PB_TowerWallS_${fl}`, 0.56, 28.35, 0.0, 0.24, zb, zb + 2.74, mats.plaster);
    archBox(ceilingGroup, `PB_TowerBalcGlE_${fl}`, 28.32, 28.35, 14.38, 17.28, zb, zb + 1.11, mats.pureBalconyGlass, { castShadow: false });
    archBox(ceilingGroup, `PB_TowerBalcGlN_${fl}`, 0.58, 28.33, 17.26, 17.29, zb, zb + 1.11, mats.pureBalconyGlass, { castShadow: false });
    archBox(ceilingGroup, `PB_TowerSoffit_${fl}`, 0.66, 28.25, 14.28, 17.18, zb + 2.64, zb + 2.68, mats.oakSoffit);
    // Exterior aligned lateral openings on East wall (V1, V2, V1, V2, PV1)
    for (const [oy0, oy1, oz0, oz1] of [[0.48, 1.38, 1.03, 2.43], [3.06, 5.03, 0.12, 2.52], [5.90, 6.70, 1.03, 2.43], [7.20, 9.27, 0.12, 2.52], [10.77, 14.04, 0.08, 2.48]]) {
      archBox(ceilingGroup, `PB_TWin_${fl}_${oy0}`, 28.34, 28.39, oy0, oy1, zb + oz0, zb + oz1, mats.windowGlass, { castShadow: false });
    }
  }

  const presets = [
    p('pb_fachada_3portones', 'Calle 414 (3 Portones)', 44.5, 13.2, 2.1, 32.0, 13.0, 1.9, 18),
    p('pb_portico_414', 'Pórtico 414 + Escalinata', 39.2, 14.5, 1.65, 32.5, 13.6, 1.7, 20),
    p('pb_porton1_sur', 'Izq: Portón Sur (+2.80 EP)', 41.5, 2.0, 1.6, 30.0, 1.8, 1.4, 20),
    p('pb_portones23_norte', 'Der: 2 Portones Norte (PB/SS)', 41.8, 20.3, 1.6, 30.0, 20.3, 1.3, 19),
    p('pb_hall_recepcion', 'Hall Recepción 5.23m (14_ref)', 27.6, 14.4, 1.65, 20.8, 10.6, 1.6, 18),
    p('pb_ascensores', 'Ascensores A y B (Hall PB)', 15.0, 11.2, 1.55, 20.6, 9.3, 1.4, 19),
    p('pb_cocheras_17', '17 Cocheras PB (b1..b17)', -2.8, 17.5, 1.6, -5.0, 5.0, 1.2, 19),
    p('pb_maqueta', 'Maqueta PB (2B)', 14.0, -14.0, 34.0, 14.0, 11.5, 0.5, 26, { dollhouse: true }),
  ];

  const humanBounds = { minX: -11.0, maxX: 45.0, minZ: -23.8, maxZ: 3.0 };
  return { root, ceilingGroup, editableMap: new Map(), presets, humanBounds, elevators };
}

// =============================================================================
// 2. SUBSUELO COCHERAS (SS -2,80 — Plano Ejecutivo 1B: 22 COCHERAS a1..a22 + PLUMB CORES!)
// =============================================================================
export function buildSubsueloScene(canon) {
  const root = new THREE.Group();
  root.name = 'Subsuelo_1B_22_Cocheras';
  const ceilingGroup = new THREE.Group();
  ceilingGroup.name = 'Techos_Subsuelo';
  root.add(ceilingGroup);

  const mats = createCanonMaterials();
  const elevators = [];
  const H = 2.65;

  // Floor & Ceiling covering full basement (-11.8..34.2 x 0..24.4)
  archBox(root, 'SS_Floor', -11.8, 34.2, 0.0, 24.4, -0.20, 0.0, mats.concreteDark);
  archBox(ceilingGroup, 'SS_Ceil', -11.8, 34.2, 0.0, 24.4, H, H + 0.25, mats.concrete);
  archBox(root, 'SS_WallW', -11.8, -11.55, 0.0, 24.4, 0, H, mats.concrete);
  archBox(root, 'SS_WallS', -11.8, 34.2, 0.0, 0.25, 0, H, mats.concrete);
  archBox(root, 'SS_WallN', -11.8, 34.2, 24.15, 24.4, 0, H, mats.concrete);
  archBox(root, 'SS_WallE', 33.95, 34.2, 0.0, 24.4, 0, H, mats.concrete);

  // Central 20m² Elevator Lobby Floor between Ascensor B (X=9.26) & Ascensor A (X=19.65)
  archBox(root, 'SS_CentralHall_Fl', 9.26, 19.65, 8.20, 10.50, 0.0, 0.03, mats.porcelain);
  // Bright Continuous Linear LED Strips on FULLY ENCLOSED Concrete Ceiling (prevents any dark-sky hallucination!)
  archBox(ceilingGroup, 'SS_LED_Aisle1', -5.0, 26.0, 18.8, 19.1, H - 0.05, H, mats.led2700k, { castShadow: false });
  archBox(ceilingGroup, 'SS_LED_Aisle2', -5.0, 26.0, 11.4, 11.65, H - 0.05, H, mats.led2700k, { castShadow: false });
  archBox(ceilingGroup, 'SS_LED_Hall1', 9.5, 19.4, 9.2, 9.45, H - 0.05, H, mats.led2700k, { castShadow: false });
  archBox(ceilingGroup, 'SS_LED_Hall2', 11.0, 18.0, 8.4, 8.55, H - 0.05, H, mats.led2700k, { castShadow: false });

  // EXACT PLUMB CORES: Ascensor A, Ascensor B, Escalera Presurizada, Ascensor Servicio!
  buildPlumbCores(root, 'SS', H, canon, mats, elevators);
  // 'CUERPO A' & 'CUERPO B' Plaques + Garage Signage + Circulation Arrows + Red Fire Extinguishers in Subsuelo (1B)
  const matSS_A = makePlaqueMat('CUERPO A · SUBSUELO', '#1e1b18', '#e8c47a', 34);
  const matSS_B = makePlaqueMat('CUERPO B · SUBSUELO', '#1e1b18', '#e8c47a', 34);
  archBox(root, 'SS_Sign_CuerpoA', 19.58, 19.65, 8.75, 9.95, 2.22, 2.52, matSS_A);
  archBox(root, 'SS_Sign_CuerpoB', 9.26, 9.33, 8.75, 9.95, 2.22, 2.52, matSS_B);
  const matSignSS = makePlaqueMat('SUBSUELO -2.80 · COCHERAS A01-A22', '#181a1e', '#f0c850', 24);
  archBox(root, 'SS_Gar_OverheadSign', 10.0, 14.5, 18.0, 18.12, 2.15, 2.55, matSignSS);
  addFireExtinguisherArch(root, 'SS_Ext_Hall', 18.2, 10.4, mats);
  addFireExtinguisherArch(root, 'SS_Ext_Nave', 14.0, 24.0, mats);
  addFloorArrowArch(root, 'SS_Arr_1', 16.0, 19.2, Math.PI / 2, mats);
  addFloorArrowArch(root, 'SS_Arr_2', 6.0, 19.2, Math.PI / 2, mats);

  // Technical Rooms matching Plano 1B: Cabina Trafo (SE/NE East), Grupo Electrogeno, Bauleras
  archBox(root, 'SS_Cabina_Trafo', 27.5, 33.9, 13.5, 19.8, 0, H, mats.concrete);
  archBox(root, 'SS_Grupo_Electrogeno', 23.0, 27.2, 7.2, 10.5, 0, H, mats.concrete);
  archBox(root, 'SS_Bauleras', 13.5, 21.5, 0.4, 4.2, 0, H, mats.concrete);

  // Arrival of North Ramp from Gate #3 (X = 24..33.8, Y = 20.4..23.9)
  const rampIn = localBox('SS_Ramp_Arrival', 10.5, 0.18, 3.2, 28.5, 0.95, -22.2, mats.concrete);
  rampIn.rotation.z = Math.atan(1.9 / 10.5);
  root.add(rampIn);

  // EXACT 22 PARKING BAYS (a1..a22 matching Plano Ejecutivo 1B!)
  const cc = [0x2a313b, 0xd4d0c8, 0x3b4d5e, 0x6b2f28, 0x222428, 0x777c82];
  // a1..a11 along West rear wall (11 horizontal bays)
  for (let i = 0; i < 11; i++) {
    addParkingBayArch(root, -8.8, 1.5 + i * 2.08, 2.0, 5.0, Math.PI / 2, mats, i % 3 === 0 ? cc[i % cc.length] : null);
  }
  // a12..a14 beside West inner row (3 bays)
  for (let i = 0; i < 3; i++) {
    addParkingBayArch(root, 2.5, 2.2 + i * 2.5, 2.35, 5.0, Math.PI / 2, mats, i === 0 ? cc[1] : null);
  }
  // a15..a22 directly North of the 20m² Elevator Hall (8 vertical bays, X = 6.2..25.8, Y = 13.5 -> TOTAL 22 BAYS!)
  for (let i = 0; i < 8; i++) {
    addParkingBayArch(root, 6.2 + i * 2.72, 13.5, 2.52, 5.1, 0, mats, i % 2 === 0 ? cc[(i + 2) % cc.length] : null);
  }

  const presets = [
    p('ss_ascensores', 'Hall 20m² (Ascensores A y B)', 14.45, 9.3, 1.55, 20.6, 9.3, 1.4, 19),
    p('ss_servicio', 'Ascensor Servicio + Escalera SS', 13.6, 6.0, 1.55, 11.8, 6.0, 1.4, 19),
    p('ss_nave_22', 'Nave 22 Cocheras (a1..a22)', 22.0, 19.2, 1.65, 2.0, 16.0, 1.3, 18),
    p('ss_rampa', 'Llegada Rampa Norte', 20.0, 21.8, 1.6, 30.0, 22.2, 1.4, 19),
    p('ss_maqueta', 'Maqueta Subsuelo (1B)', 11.0, -14.0, 34.0, 11.0, 11.5, 0.5, 26, { dollhouse: true }),
  ];

  const humanBounds = { minX: -11.0, maxX: 33.2, minZ: -23.6, maxZ: -0.5 };
  return { root, ceilingGroup, editableMap: new Map(), presets, humanBounds, elevators };
}

// =============================================================================
// 3. ENTREPISO COCHERAS (EP +2,80 — V109: 16 COCHERAS c1..c16 + BAULERAS + PLUMB CORES)
// =============================================================================
export function buildEntrepisoScene(canon) {
  const root = new THREE.Group();
  root.name = 'Entrepiso_3B_16_Cocheras';
  const ceilingGroup = new THREE.Group();
  ceilingGroup.name = 'Techos_Entrepiso';
  root.add(ceilingGroup);

  const mats = createCanonMaterials();
  const elevators = [];
  const H = 2.65;

  archBox(root, 'EP_Floor', -11.8, 28.5, 0.0, 24.4, -0.20, 0.0, mats.concrete);
  archBox(ceilingGroup, 'EP_Ceil', -11.8, 28.5, 0.0, 24.4, H, H + 0.25, mats.concrete);
  archBox(root, 'EP_WallW', -11.8, -11.55, 0.0, 24.4, 0, H, mats.concrete);
  archBox(root, 'EP_WallS', -11.8, 28.5, 0.0, 0.25, 0, H, mats.concrete);
  archBox(root, 'EP_WallN', -11.8, 28.5, 24.15, 24.4, 0, H, mats.concrete);

  // Double-height void overlook over PB Hall on East side (X = 19.8..28.5, Y = 10.5..16.5) with glass rail!
  archBox(root, 'EP_Hall_Floor', 9.26, 26.5, 4.5, 10.5, 0.0, 0.03, mats.porcelain);
  archBox(root, 'EP_VoidRail', 19.8, 28.3, 10.48, 10.52, 0, 1.05, mats.pureBalconyGlass, { castShadow: false });

  // Arrival of South Ramp from Porton #1 (+2.80m) along Y = 0.25..3.45!
  const rampArr = localBox('EP_Ramp_South_Arrival', 12.0, 0.18, 3.0, 22.0, -0.8, -1.8, mats.concreteDark);
  rampArr.rotation.z = -Math.atan(1.6 / 12.0);
  root.add(rampArr);

  // EXACT PLUMB CORES!
  buildPlumbCores(root, 'EP', H, canon, mats, elevators);
  // Entrepiso Wayfinding Signage, Linear LEDs, Circulation Arrows & Red Fire Extinguisher (3B)
  archBox(ceilingGroup, 'EP_LED_Ramp', 10.0, 26.0, 1.8, 2.05, H - 0.05, H, mats.led2700k, { castShadow: false });
  const matSignEP = makePlaqueMat('ENTREPISO +2.80 · COCHERAS C01-C16', '#181a1e', '#f0c850', 24);
  archBox(root, 'EP_Gar_OverheadSign', 17.0, 17.12, 0.6, 3.2, 2.15, 2.55, matSignEP);
  addFireExtinguisherArch(root, 'EP_Ext_1', 14.5, 4.4, mats);
  addFloorArrowArch(root, 'EP_Arr_1', 16.5, 1.9, -Math.PI / 2, mats);

  // EXACT 16 PARKING BAYS (c1..c16 matching Plano Ejecutivo 3B!)
  const cc = [0x2a313b, 0xc7c4be, 0x3b4d5e, 0x7b322b, 0x1e2024];
  // c1..c11 along West rear wall (11 bays)
  for (let i = 0; i < 11; i++) {
    addParkingBayArch(root, -8.8, 1.5 + i * 2.08, 2.0, 5.0, Math.PI / 2, mats, i % 3 === 1 ? cc[i % cc.length] : null);
  }
  // c12 (1 bay)
  addParkingBayArch(root, 2.5, 3.5, 2.45, 5.0, Math.PI / 2, mats, cc[0]);
  // c13..c14 North of Ascensor B (2 bays)
  addParkingBayArch(root, 5.2, 13.4, 2.45, 5.0, 0, mats, cc[2]);
  addParkingBayArch(root, 7.8, 13.4, 2.45, 5.0, 0, mats, null);
  // c15..c16 North drive aisle (2 bays -> TOTAL EXACTLY 16 COCHERAS EP!)
  addParkingBayArch(root, 13.5, 19.2, 2.50, 5.1, Math.PI / 2, mats, cc[3]);
  addParkingBayArch(root, 13.5, 22.2, 2.50, 5.1, Math.PI / 2, mats, null);

  const presets = [
    p('ep_ascensores', 'Hall Entrepiso (Ascensores)', 14.45, 9.3, 1.55, 20.6, 9.3, 1.4, 19),
    p('ep_rampa_sur', 'Llegada Rampa Portón #1', 12.0, 2.2, 1.6, 24.0, 1.8, 1.2, 19),
    p('ep_cocheras_16', '16 Cocheras EP (c1..c16)', -2.8, 16.5, 1.65, -5.0, 4.0, 1.2, 19),
    p('ep_maqueta', 'Maqueta Entrepiso (3B)', 10.0, -14.0, 34.0, 10.0, 11.5, 0.5, 26, { dollhouse: true }),
  ];

  const humanBounds = { minX: -11.0, maxX: 27.8, minZ: -23.6, maxZ: -0.5 };
  return { root, ceilingGroup, editableMap: new Map(), presets, humanBounds, elevators };
}

// =============================================================================
// 4. TERRAZA / ROOFTOP PISO 14 (P14 NPT +47,01 — CANON V109 · 7-terraza.pdf)
//    - Rectangular Pool 3.50 x 9.00m (depth 1.47m, West steps) centered on North edge
//    - Flanking East & West Solariums (4.59m deep) + pure frameless glass railing (h=1.11m)
//    - Bilateral 3.21m semi-covered gallery on 6 slender circular columns (clean slab roof +50.13)
//    - Glazed Salon/Gym (7.00 x 6.40m, East) + Glazed Quincho with parrilla (9.00 x 6.40m, West)
//    - Central South bathrooms + pool filter cabin + exact plumb cores
// =============================================================================
export function buildRooftopP14Scene(canon) {
  const root = new THREE.Group();
  root.name = 'Terraza_P14_V109';
  const ceilingGroup = new THREE.Group();
  ceilingGroup.name = 'Techos_P14_V109';
  root.add(ceilingGroup);

  const mats = createCanonMaterials();
  const elevators = [];
  const H = 3.12;
  const railH = (canon && canon.tower_envelope && canon.tower_envelope.terraza_railing_pure_glass_h) || 1.11;

  root.add(buildParanaPanorama(mats, -48));

  // Travertine Rooftop Deck (Solariums + Semicubierto + Interior zones, leaving exact pool recess at X=9.90..18.99, Y=11.11..14.62)
  archBox(root, 'P14_Solarium_E', 18.99, 28.35, 10.08, 14.79, -0.35, 0.0, mats.travertine);
  archBox(root, 'P14_Solarium_O', 0.56, 9.90, 10.08, 14.79, -0.35, 0.0, mats.travertine);
  archBox(root, 'P14_Deck_Back', 0.56, 28.35, 0.46, 10.08, -0.35, 0.0, mats.travertine);
  archBox(root, 'P14_Pool_WalkS', 9.90, 18.99, 10.08, 11.11, -0.35, 0.0, mats.travertine);
  archBox(root, 'P14_Pool_ParapetN', 9.75, 19.14, 14.62, 14.79, -0.35, 0.04, mats.plaster);

  // Pure frameless glass parapet along North & lateral edges (h=1.11m, zero metal!)
  archBox(root, 'P14_PureGlass_N', 0.58, 28.33, 14.76, 14.79, 0.0, railH, mats.pureBalconyGlass, { castShadow: false });
  archBox(root, 'P14_PureGlass_W', 0.56, 0.59, 0.46, 14.79, 0.0, railH, mats.pureBalconyGlass, { castShadow: false });
  archBox(root, 'P14_PureGlass_E', 28.32, 28.35, 0.46, 14.79, 0.0, railH, mats.pureBalconyGlass, { castShadow: false });

  // V109 RECTANGULAR POOL (3.50 x 9.00m, depth 1.47m, West steps)
  archBox(root, 'P14_Pool_Floor', 9.90, 18.99, 11.11, 14.62, -1.55, -1.47, mats.poolTile);
  archBox(root, 'P14_Pool_WallW', 9.90, 10.02, 11.11, 14.62, -1.47, 0.0, mats.poolTile);
  archBox(root, 'P14_Pool_WallE', 18.87, 18.99, 11.11, 14.62, -1.47, 0.0, mats.poolTile);
  archBox(root, 'P14_Pool_WallS', 9.90, 18.99, 11.11, 11.23, -1.47, 0.0, mats.poolTile);
  archBox(root, 'P14_Pool_WallN', 9.90, 18.99, 14.50, 14.62, -1.47, 0.0, mats.poolTile);
  archBox(root, 'P14_Pool_Water', 10.02, 18.87, 11.23, 14.50, -0.14, -0.06, mats.poolWater, { castShadow: false });
  for (let s = 0; s < 4; s++) {
    archBox(root, `P14_Pool_Step_${s}`, 10.02 + s * 0.26, 10.28 + s * 0.26, 11.23, 12.50, -1.47, -0.22 - s * 0.28, mats.poolTile);
  }

  // Symmetric Teak & Cream Loungers in East and West Solariums
  for (const lx of [2.4, 4.8, 7.2, 21.6, 24.0, 26.4]) {
    archBox(root, `P14_LngB_${lx}`, lx - 0.38, lx + 0.38, 11.4, 13.4, 0.0, 0.26, mats.oakCabinet);
    archBox(root, `P14_LngC_${lx}`, lx - 0.36, lx + 0.36, 11.45, 13.35, 0.26, 0.36, mats.boucle);
  }

  // Bilateral 3.21m Semi-covered Gallery on 6 slender circular columns + clean slab overhang (+50.13)
  const semiCols = [[27.95, 9.85], [27.95, 7.15], [21.30, 9.85], [0.95, 9.85], [0.95, 7.15], [7.55, 9.85]];
  for (let i = 0; i < semiCols.length; i++) {
    const [cx, cy] = semiCols[i];
    const col = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, H - 0.32, 18), mats.plaster);
    col.position.copy(archVec(cx, cy, (H - 0.32) * 0.5));
    root.add(col);
  }
  archBox(ceilingGroup, 'P14_Clean_SlabRoof_5013', 0.56, 28.35, 0.35, 10.15, H - 0.32, H, mats.plaster);

  // SALON / GYM (EAST: X = 20.15..27.38, Y = 0.46..6.87, 7.00 x 6.40m) — ONLY Gym in building!
  archBox(root, 'P14_SalonGym_Fl', 20.15, 27.38, 0.46, 6.87, 0, 0.04, mats.woodFloor);
  archBox(root, 'P14_SalonGym_GlN', 20.35, 27.18, 6.84, 6.88, 0.04, H - 0.32, mats.windowGlass, { castShadow: false });
  archBox(root, 'P14_SalonGym_E', 27.18, 27.38, 0.46, 6.87, 0, H - 0.32, mats.plaster);
  archBox(root, 'P14_SalonGym_W', 20.15, 20.35, 0.46, 6.87, 0, H - 0.32, mats.plaster);
  archBox(root, 'P14_SalonGym_S', 20.15, 27.38, 0.46, 0.68, 0, H - 0.32, mats.plaster);
  for (let i = 0; i < 3; i++) {
    archBox(root, `P14_Tread_${i}`, 21.4 + i * 1.9, 22.2 + i * 1.9, 3.8, 5.5, 0.04, 0.24, mats.aluarBlack);
    archBox(root, `P14_TreadC_${i}`, 21.4 + i * 1.9, 22.2 + i * 1.9, 5.3, 5.55, 0.24, 1.25, mats.steelDark);
  }

  // QUINCHO WITH PARRILLA (WEST: X = 1.55..10.45, Y = 0.46..6.87, 9.00 x 6.40m)
  archBox(root, 'P14_Quincho_Fl', 1.55, 10.45, 0.46, 6.87, 0, 0.04, mats.porcelain);
  archBox(root, 'P14_Quincho_GlN', 1.75, 10.25, 6.84, 6.88, 0.04, H - 0.32, mats.windowGlass, { castShadow: false });
  archBox(root, 'P14_Quincho_W', 1.55, 1.75, 0.46, 6.87, 0, H - 0.32, mats.plaster);
  archBox(root, 'P14_Quincho_E', 10.25, 10.45, 0.46, 6.87, 0, H - 0.32, mats.plaster);
  archBox(root, 'P14_Quincho_S', 1.55, 10.45, 0.46, 0.68, 0, H - 0.32, mats.plaster);
  archBox(root, 'P14_Quincho_ParrillaBase', 9.20, 10.25, 0.70, 2.75, 0.04, 0.92, mats.calacatta);
  archBox(root, 'P14_Quincho_ParrillaHood', 9.20, 10.25, 0.70, 1.55, 1.55, H - 0.32, mats.plaster);
  archBox(root, 'P14_Quincho_Table', 3.2, 7.6, 2.8, 4.2, 0.72, 0.78, mats.walnutSmooth);
  archBox(root, 'P14_Quincho_Leg', 4.0, 6.8, 3.2, 3.8, 0.04, 0.72, mats.aluarBlack);

  // Bathrooms (South center) + Pool Filter Cabin (adjacent to core)
  archBox(root, 'P14_Banos_Central', 16.90, 20.15, 0.46, 2.70, 0, H - 0.32, mats.plaster);
  archBox(root, 'P14_Cabina_Filtro', 17.15, 18.95, 7.90, 10.05, 0, H - 0.32, mats.plaster);

  // EXACT PLUMB CORES: Ascensor A & B closed overrun boxes, Service Elevator & Staircase open to Terrace!
  buildPlumbCores(root, 'P14', H - 0.32, canon, mats, elevators);

  const presets = [
    p('p14_pileta_rio', 'Pileta 3,5×9 → Paraná', 22.8, 12.8, 1.75, 14.45, 13.0, 0.4, 20),
    p('p14_semicubierto', 'Semicubierto + Solárium', 26.5, 9.2, 1.65, 12.0, 12.5, 1.2, 19),
    p('p14_salon_gym', 'Salón / Gym (Este)', 23.8, 2.2, 1.55, 23.8, 14.0, 1.3, 19),
    p('p14_quincho', 'Quincho + Parrilla (Oeste)', 5.6, 2.2, 1.55, 6.2, 12.0, 1.3, 19),
    p('p14_ascensores', 'Ascensor Servicio P14', 11.8, 9.4, 1.55, 11.8, 5.5, 1.4, 19),
    p('p14_maqueta', 'Maqueta Terraza V109', 14.45, -10.0, 24.5, 14.45, 8.5, 0.5, 26, { dollhouse: true }),
  ];

  const humanBounds = { minX: 0.85, maxX: 28.05, minZ: -14.55, maxZ: -0.65 };
  return { root, ceilingGroup, editableMap: new Map(), presets, humanBounds, elevators };
}
