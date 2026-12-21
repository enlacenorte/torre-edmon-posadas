/**
 * Harmonized FULL Floor 10 Builder (V108.2 — Exact A-05 / 29_ref / 21_ref Proportions).
 *
 * Driven 100% by 01_GEOMETRIA_MAESTRA_EDMON.json + exact cotas from PLANTA_TIPO_OFICIAL_A05.pdf:
 *   - ZERO door blocking the transition between Private Elevator Hall / Distribution Hall and Living-Dining (matches 29_ref & 21_ref)
 *   - ZERO oversized/phantom corridors: exact compact 3.24 x 2.46m Hall Íntimo + 1.10m Service Passage
 *   - Exact A-05 room dimensions:
 *       * Dormitorio 2: 4.99 x 3.21m (aligned with exterior V2 Y=7.20..9.27)
 *       * Baño Secundario: 4.17 x 1.40m (aligned with exterior V1 Y=5.90..6.70)
 *       * Master Suite + Vestidor Doble (2.29m) + Baño Master (4.46 x 1.44m): 6.24m total (aligned with V2 Y=3.06..5.03 & V1 Y=0.98..1.78)
 *       * Dormitorio 3 en Suite: 3.97 x 2.60m + Baño 3 (2.74 x 1.26m) tucked directly against Staircase/Service core
 *       * Social 13.60m: Living (boiserie 21_ref) + Comedor (art wall 20_ref) + Kitchen (1.29m clear north aisle, 4-stool Calacatta peninsula, wall-to-wall upper cabinets + concealed extractor + double-door Fridge)
 *       * Balcony 12.24 x 2.78m: Parrilla + Mesadita con Bacha + Barra + 100% Pure Frameless Glass railings
 */
import * as THREE from 'three';
import {
  archBox,
  archDoorWallX,
  archDoorWallY,
  archVec,
  buildParanaPanorama,
  buildPlumbCores,
  createCanonMaterials,
  localBox,
} from '/static/canon_geom.js';

function addToiletArch(parent, x, y, rotY, mats) {
  const t = new THREE.Group();
  t.position.copy(archVec(x, y, 0));
  t.rotation.y = rotY;
  t.add(localBox('Tank', 0.40, 0.76, 0.18, 0, 0.42, -0.22, mats.ceramicWhite));
  t.add(localBox('Bowl', 0.36, 0.40, 0.46, 0, 0.22, 0.08, mats.ceramicWhite));
  parent.add(t);
}

function addVanityArch(parent, name, sx, sy, x, y, mats, doubleSink = false, wallSide = 'N') {
  const v = new THREE.Group();
  v.position.copy(archVec(x, y, 0));
  v.add(localBox(`${name}_Cab`, sx, 0.48, sy, 0, 0.54, 0, mats.walnutFlute));
  v.add(localBox(`${name}_Top`, sx + 0.04, 0.06, sy + 0.04, 0, 0.81, 0, mats.calacatta));
  const offsets = doubleSink ? [-sx * 0.26, sx * 0.26] : [0];
  // Three.js z = -Y: North wall (+Y) is local z < 0; South wall (-Y) is local z > 0!
  const faucetZ = wallSide === 'S' ? sy * 0.35 : -sy * 0.35;
  for (const ox of offsets) {
    v.add(localBox(`${name}_Basin`, 0.42, 0.11, 0.34, ox, 0.88, 0, mats.ceramicWhite));
    v.add(localBox(`${name}_Faucet`, 0.04, 0.18, 0.08, ox, 0.92, faucetZ, mats.bronze));
  }
  parent.add(v);
}

function addClosetArch(parent, name, x0, x1, y0, y1, h, mats) {
  archBox(parent, `${name}_Body`, x0, x1, y0, y1, 0, h, mats.closetDoor);
  const sx = Math.abs(x1 - x0);
  const sy = Math.abs(y1 - y0);
  const xa = Math.min(x0, x1);
  const ya = Math.min(y0, y1);
  if (sx > sy) {
    const n = Math.max(2, Math.round(sx / 0.65));
    for (let i = 1; i < n; i++) {
      const lx = xa + (sx * i) / n;
      archBox(parent, `${name}_S${i}`, lx - 0.008, lx + 0.008, ya - 0.008, ya + sy + 0.008, 0.04, h - 0.04, mats.aluarBlack);
    }
  } else {
    const n = Math.max(2, Math.round(sy / 0.65));
    for (let i = 1; i < n; i++) {
      const ly = ya + (sy * i) / n;
      archBox(parent, `${name}_S${i}`, xa - 0.008, xa + sx + 0.008, ly - 0.008, ly + 0.008, 0.04, h - 0.04, mats.aluarBlack);
    }
  }
}

function addSwingDoor(parent, swingDoors, name, hingeX, hingeY, width, height, axis, swingDir, mats) {
  // Creates a closed solid security door leaf (P1) with stainless steel handle & latch plate.
  // Stays cleanly closed by default (eliminating endless-tunnel sightlines) and swings open on proximity!
  const pivot = new THREE.Group();
  pivot.name = `${name}_Pivot`;
  pivot.position.copy(archVec(hingeX, hingeY, 0));
  const thick = 0.055;
  if (axis === 'x') {
    // Leaf spans along +X (width * swingDir)
    const cx = (width * 0.5) * swingDir;
    pivot.add(localBox(`${name}_Leaf`, width, height, thick, cx, height * 0.5, 0, mats.walnutSmooth));
    pivot.add(localBox(`${name}_TrimT`, width - 0.14, 0.03, thick + 0.01, cx, height - 0.18, 0, mats.steelDark));
    pivot.add(localBox(`${name}_TrimB`, width - 0.14, 0.08, thick + 0.01, cx, 0.12, 0, mats.steelDark));
    const hx = (width - 0.11) * swingDir;
    pivot.add(localBox(`${name}_HandleF`, 0.13, 0.03, 0.06, hx, 1.04, 0.05, mats.steel));
    pivot.add(localBox(`${name}_HandleB`, 0.13, 0.03, 0.06, hx, 1.04, -0.05, mats.steel));
  } else {
    // Leaf spans along Y (which is -Z in Three.js)
    const cz = -(width * 0.5) * swingDir;
    pivot.add(localBox(`${name}_Leaf`, thick, height, width, 0, height * 0.5, cz, mats.walnutSmooth));
    pivot.add(localBox(`${name}_TrimT`, thick + 0.01, 0.03, width - 0.14, 0, height - 0.18, cz, mats.steelDark));
    pivot.add(localBox(`${name}_TrimB`, thick + 0.01, 0.08, width - 0.14, 0, 0.12, cz, mats.steelDark));
    const hz = -(width - 0.11) * swingDir;
    pivot.add(localBox(`${name}_HandleF`, 0.06, 0.03, 0.13, 0.05, 1.04, hz, mats.steel));
    pivot.add(localBox(`${name}_HandleB`, 0.06, 0.03, 0.13, -0.05, 1.04, hz, mats.steel));
  }
  parent.add(pivot);
  const midX = axis === 'x' ? hingeX + (width * 0.5) * swingDir : hingeX;
  const midY = axis === 'y' ? hingeY + (width * 0.5) * swingDir : hingeY;
  swingDoors.push({
    name,
    pivot,
    triggerPos: archVec(midX, midY, 1.5),
    openAngle: (Math.PI * 0.46) * (axis === 'x' ? -swingDir : swingDir),
    curAngle: 0,
  });
}

/**
 * Builds ONE unit in spine-relative coordinate u = distance from Central Spine (0 = spine .. 13.895 = outer wall).
 *   Unit 10A (East wing):  world X = X_MID + u   (14.455 .. 28.35)
 *   Unit 10B (West wing):  world X = X_MID - u   (14.455 ..  0.56)
 */
function buildUnitFromCanon(root, ceilingGroup, canon, mats, editableMap, swingDoors, unitTag, isEast10A) {
  const X_MID = canon.tower_envelope.x_mid; // 14.455
  const U_OUT = canon.tower_envelope.x_max - X_MID; // 13.895
  const H = canon.tower_envelope.interior_clear_h || canon.tower_envelope.interior_clear_slab_h || 2.74; // 2.70
  const Y_N = canon.tower_envelope.y_north_glazing; // 14.24
  const Y_BALC = canon.tower_envelope.y_balcony_edge; // 17.30
  const WT = 0.14;
  const WEXT = 0.22;

  const sgn = isEast10A ? 1 : -1;
  const wx = (u) => X_MID + sgn * u;
  const bx = (parent, name, u0, u1, y0, y1, z0, z1, mat, opts = {}) =>
    archBox(parent, `${unitTag}_${name}`, wx(u0), wx(u1), y0, y1, z0, z1, mat, opts);

  const doorX = (prefix, yMid, uMin, uMax, uD0, uD1, hDoor, matFrame) =>
    archDoorWallX(root, `${unitTag}_${prefix}`, yMid, WT, wx(uMin), wx(uMax), wx(uD0), wx(uD1), hDoor, H, mats.plaster, matFrame);

  const doorY = (prefix, uMid, yMin, yMax, yD0, yD1, hDoor, matFrame) =>
    archDoorWallY(root, `${unitTag}_${prefix}`, wx(uMid), WT, yMin, yMax, yD0, yD1, hDoor, H, mats.plaster, matFrame);

  const regEdit = (obj, id, label) => {
    const fullId = `${unitTag}_${id}`;
    obj.name = fullId;
    obj.userData = { canonLocked: false, editable: true, editId: fullId, label: `${unitTag} · ${label}` };
    obj.traverse((c) => {
      if (c.isMesh) {
        c.castShadow = true;
        c.receiveShadow = true;
        c.userData = { canonLocked: false, editable: true, editId: fullId, label: `${unitTag} · ${label}` };
      }
    });
    editableMap.set(fullId, obj);
    root.add(obj);
    return obj;
  };

  // =========================================================================
  // 1. FLOORS & CEILINGS (Exact A-05 footprint: zero phantom dead-space halls!)
  // =========================================================================
  // Social wood floor (Living + Dining + Private Elevator Hall open flow!)
  bx(root, 'Fl_Social_Wood', 3.65, U_OUT, 10.12, Y_N, -0.14, 0, mats.woodFloor);
  bx(root, 'Fl_HallPriv_Wood', 7.14, 8.90, 7.88, 10.12, -0.14, 0, mats.woodFloor);
  // Bedroom wood floors (exact A-05 areas)
  bx(root, 'Fl_Dorm2_Wood', 8.90, U_OUT, 6.91, 10.12, -0.14, 0, mats.woodFloor);
  bx(root, 'Fl_Master_Wood', 9.15, U_OUT, 1.58, 5.42, -0.14, 0, mats.woodFloor);
  bx(root, 'Fl_Vestidor_Wood', 6.86, 9.15, 0.0, 5.42, -0.14, 0, mats.woodFloor);
  bx(root, 'Fl_Dorm3_Wood', 2.60, 6.86, 0.0, 3.25, -0.14, 0, mats.woodFloor);
  bx(root, 'Fl_Dorm3Hall_Wood', 5.45, 6.86, 3.25, 5.42, -0.14, 0, mats.woodFloor);

  // Porcelain floors (Kitchen, Lavadero, Toilette, Compact Hall Íntimo 3.24x2.46, Service Passage 1.10m, Baths)
  bx(root, 'Fl_Kitchen_Porc', 0.08, 3.65, 10.12, Y_N, -0.14, 0, mats.porcelain);
  bx(root, 'Fl_Lavadero_Porc', 0.08, 2.85, 8.15, 10.12, -0.14, 0, mats.porcelain);
  bx(root, 'Fl_Toilette_Porc', 3.55, 5.20, 8.20, 9.45, -0.14, 0, mats.porcelain);
  bx(root, 'Fl_HallIntimo_Porc', 5.45, 9.15, 5.42, 7.88, -0.14, 0, mats.porcelain);
  bx(root, 'Fl_ServicePass_Porc', 2.85, 5.66, 7.21, 8.20, -0.14, 0, mats.porcelain);
  bx(root, 'Fl_BanoSec_Porc', 9.15, U_OUT, 5.42, 6.91, -0.14, 0, mats.porcelain);
  bx(root, 'Fl_BanoMaster_Porc', 9.15, U_OUT, 0.0, 1.58, -0.14, 0, mats.porcelain);
  bx(root, 'Fl_Bano3_Porc', 2.60, 5.45, 3.25, 4.55, -0.14, 0, mats.porcelain);
  // In 10B, where the Staircase is absent (X=9.0..10.85, u=3.60..5.45, Y=4.55..7.21), Bano 3 extends north as storage/vestibule (matches 29_ref B)
  if (!isEast10A) {
    bx(root, 'Fl_10B_ServiceAnexo', 3.60, 5.45, 4.55, 7.21, -0.14, 0, mats.porcelain);
  }

  // Flush 90-deg Cantilevered Balcony (u = 0.08..U_OUT, Y = 14.24..17.30) — ZERO wrap-around fin!
  bx(root, 'Fl_Balcony', 0.08, U_OUT, Y_N, Y_BALC, -0.18, -0.02, mats.balconyFloor);
  bx(root, 'Balc_Slab_Front', 0.08, U_OUT, Y_BALC - 0.04, Y_BALC + 0.04, -0.40, 0.0, mats.plaster);
  bx(root, 'Balc_Slab_Outer', U_OUT - 0.04, U_OUT + 0.04, Y_N, Y_BALC + 0.04, -0.40, 0.0, mats.plaster);

  // Toggleable Matte-Black Architectural Ceilings (V109 Canon) with Perimeter Warm 2700K Recessed LED Coves!
  bx(ceilingGroup, 'Ceil_Unit_N', 0.0, U_OUT, 4.55, Y_N, H, H + 0.18, mats.ceiling);
  bx(ceilingGroup, 'Ceil_Unit_S', 2.60, U_OUT, 0.0, 4.55, H, H + 0.18, mats.ceiling);
  bx(ceilingGroup, 'Balc_Soffit_Wood', 0.10, U_OUT - 0.04, Y_N, Y_BALC - 0.04, H - 0.04, H + 0.04, mats.oakSoffit);
  bx(ceilingGroup, 'Balc_Fascia_TopN', 0.08, U_OUT, Y_BALC - 0.06, Y_BALC + 0.04, H - 0.04, H + 0.36, mats.plaster);
  bx(ceilingGroup, 'Balc_Fascia_TopOut', U_OUT - 0.04, U_OUT + 0.04, Y_N, Y_BALC + 0.04, H - 0.04, H + 0.36, mats.plaster);
  // Continuous Perimeter 2700K LED Coves across Social, Kitchen, Master Suite, Dorm 2 & Baths!
  bx(ceilingGroup, 'Cove_LED_SocialN', 0.3, U_OUT - 0.3, Y_N - 0.24, Y_N - 0.16, H - 0.025, H, mats.led2700k, { castShadow: false });
  bx(ceilingGroup, 'Cove_LED_SocialS', 3.7, U_OUT - 0.3, 10.24, 10.32, H - 0.025, H, mats.led2700k, { castShadow: false });
  bx(ceilingGroup, 'Cove_LED_SocialOut', U_OUT - 0.28, U_OUT - 0.20, 10.30, Y_N - 0.22, H - 0.025, H, mats.led2700k, { castShadow: false });
  bx(ceilingGroup, 'Cove_LED_MasterS', 9.25, U_OUT - 0.25, 1.72, 1.80, H - 0.025, H, mats.led2700k, { castShadow: false });
  bx(ceilingGroup, 'Cove_LED_MasterN', 9.25, U_OUT - 0.25, 5.24, 5.32, H - 0.025, H, mats.led2700k, { castShadow: false });
  bx(ceilingGroup, 'Cove_LED_BanoM', 9.3, U_OUT - 0.3, 1.38, 1.44, H - 0.025, H, mats.led2700k, { castShadow: false });
  bx(ceilingGroup, 'Cove_LED_BanoS', 9.3, U_OUT - 0.3, 5.54, 5.60, H - 0.025, H, mats.led2700k, { castShadow: false });

  // =========================================================================
  // 2. BALCONY: 100% PURE GLASS BALUSTRADE (h=1.11m V109) + PARRILLA + MESADITA + BARRA EXT
  // =========================================================================
  const railH = (canon && canon.tower_envelope && canon.tower_envelope.balcony_railing_pure_glass_h) || 1.11;
  bx(root, 'Balc_PureGlass_N', 1.55, U_OUT - 0.02, Y_BALC - 0.03, Y_BALC, 0.0, railH, mats.pureBalconyGlass, { castShadow: false });
  bx(root, 'Balc_PureGlass_Out', U_OUT - 0.03, U_OUT, Y_N + 0.02, Y_BALC, 0.0, railH, mats.pureBalconyGlass, { castShadow: false });

  // Built-in Parrilla (next to central spine: u = 0.10..0.95, Y = 14.38..15.72)
  bx(root, 'Parrilla_SpineWall', 0.0, 0.12, Y_N, 17.05, 0, H, mats.plaster);
  bx(root, 'Parrilla_Bajo', 0.12, 0.88, 14.42, 15.66, 0, 0.85, mats.oakCabinet);
  bx(root, 'Parrilla_Hogar', 0.12, 0.92, 14.38, 15.70, 0.85, 0.93, mats.plaster);
  bx(root, 'Parrilla_JambaS', 0.12, 0.92, 14.38, 14.52, 0.93, H, mats.plaster);
  bx(root, 'Parrilla_JambaN', 0.12, 0.92, 15.56, 15.70, 0.93, H, mats.plaster);
  bx(root, 'Parrilla_Campana', 0.12, 0.92, 14.38, 15.70, 1.82, H, mats.plaster);
  bx(root, 'Parrilla_Refract', 0.12, 0.24, 14.52, 15.56, 0.93, 1.82, mats.refract);
  bx(root, 'Parrilla_Guill', 0.86, 0.92, 14.54, 15.54, 1.62, 1.82, mats.aluarBlack);
  bx(root, 'Parrilla_Grilla', 0.28, 0.80, 14.58, 15.50, 1.06, 1.10, mats.steel);
  bx(root, 'Parrilla_Brasas', 0.30, 0.66, 14.84, 15.26, 0.94, 0.99, mats.embers, { castShadow: false });

  // Mesadita Exterior con Bacha de Lavado + Grifería beside Parrilla (Y = 15.72..17.02)
  bx(root, 'Balc_Mesadita_Bajo', 0.12, 0.82, 15.74, 17.00, 0, 0.84, mats.oakCabinet);
  bx(root, 'Balc_Mesadita_Top', 0.12, 0.86, 15.72, 17.04, 0.84, 0.90, mats.calacatta);
  bx(root, 'Balc_Mesadita_Bacha', 0.26, 0.72, 16.08, 16.62, 0.902, 0.92, mats.steel);
  bx(root, 'Balc_Mesadita_GrifoV', 0.20, 0.25, 16.33, 16.38, 0.90, 1.18, mats.aluarBlack);
  bx(root, 'Balc_Mesadita_GrifoH', 0.22, 0.42, 16.34, 16.37, 1.16, 1.19, mats.aluarBlack);

  // Unified FULL-DEPTH Calacatta Outdoor Bar Counter extending cleanly toward the front (matches #17!)
  const extBar = new THREE.Group();
  extBar.position.copy(archVec(wx(2.85), 15.72, 0));
  extBar.add(localBox('ExtBar_Base', 0.66, 0.92, 2.38, 0, 0.46, 0, mats.taupeLac));
  extBar.add(localBox('ExtBar_Top', 0.78, 0.06, 2.46, 0, 0.95, 0, mats.calacatta));
  const stoolX = sgn * 0.56;
  for (const sz of [-0.52, 0.46]) {
    extBar.add(localBox(`ExtSt_S_${sz}`, 0.38, 0.07, 0.38, stoolX, 0.68, sz, mats.aluarBlack));
    extBar.add(localBox(`ExtSt_L_${sz}`, 0.05, 0.66, 0.05, stoolX, 0.33, sz, mats.aluarBlack));
  }
  regEdit(extBar, 'Balcon_Barra', 'Barra Exterior Completa Balcón');

  // =========================================================================
  // 3. OUTER LATERAL FACADE — DRIVEN 100% BY canon.lateral_openings_harmonized!
  // =========================================================================
  const openings = [...canon.lateral_openings_harmonized].sort((a, b) => a.y_range[0] - b.y_range[0]);
  const xWall = wx(U_OUT);
  let yCursor = 0.0;
  for (const op of openings) {
    const [oy0, oy1] = op.y_range;
    if (oy0 > yCursor + 0.01) {
      archBox(root, `${unitTag}_LatWall_${op.id}`, xWall - WEXT / 2, xWall + WEXT / 2, yCursor, oy0, 0, H, mats.plaster);
    }
    if (op.sill_z > 0.02) {
      archBox(root, `${unitTag}_Sill_${op.id}`, xWall - WEXT / 2, xWall + WEXT / 2, oy0, oy1, 0, op.sill_z, mats.plaster);
    }
    if (H > op.head_z + 0.02) {
      archBox(root, `${unitTag}_Lintel_${op.id}`, xWall - WEXT / 2, xWall + WEXT / 2, oy0, oy1, op.head_z, H, mats.plaster);
    }
    archBox(root, `${unitTag}_FB_${op.id}`, xWall - 0.05, xWall + 0.05, oy0, oy1, op.sill_z, op.sill_z + 0.05, mats.aluarBlack);
    archBox(root, `${unitTag}_FT_${op.id}`, xWall - 0.05, xWall + 0.05, oy0, oy1, op.head_z - 0.05, op.head_z, mats.aluarBlack);
    const mCount = op.mullions || 2;
    for (let i = 0; i <= mCount; i++) {
      const ym = oy0 + ((oy1 - oy0) * i) / mCount;
      archBox(root, `${unitTag}_M_${op.id}_${i}`, xWall - 0.05, xWall + 0.05, ym - 0.025, ym + 0.025, op.sill_z, op.head_z, mats.aluarBlack);
    }
    archBox(root, `${unitTag}_Gl_${op.id}`, xWall - 0.01, xWall + 0.01, oy0 + 0.03, oy1 - 0.03, op.sill_z + 0.04, op.head_z - 0.04, mats.windowGlass, { castShadow: false });
    yCursor = oy1;
  }
  if (Y_N > yCursor + 0.01) {
    archBox(root, `${unitTag}_LatWall_CornerN`, xWall - WEXT / 2, xWall + WEXT / 2, yCursor, Y_N, 0, H, mats.plaster);
  }

  // North Front Glazing (Y = 14.24): PV2 + PV3 (Living + Dining) + Structural Pier + PV4 (Direct Kitchen Exit to Parrilla)
  bx(root, 'N_Slider_Sill', 3.45, U_OUT - 0.15, Y_N - 0.06, Y_N + 0.06, 0, 0.04, mats.aluarBlack);
  bx(root, 'N_Slider_Head', 3.45, U_OUT - 0.15, Y_N - 0.07, Y_N + 0.07, H - 0.10, H, mats.aluarBlack);
  bx(root, 'N_Slider_Gl', 3.50, U_OUT - 0.18, Y_N - 0.01, Y_N + 0.01, 0.04, H - 0.10, mats.windowGlass, { castShadow: false });
  for (const um of [3.50, 6.05, 8.65, 11.25, U_OUT - 0.18]) {
    bx(root, `N_Mull_${um.toFixed(1)}`, um - 0.03, um + 0.03, Y_N - 0.06, Y_N + 0.06, 0, H, mats.aluarBlack);
  }
  bx(root, 'N_Machon_T', 2.92, 3.48, Y_N - 0.14, Y_N + 0.16, 0, H, mats.plaster);
  bx(root, 'Kit_Exit_Head', 1.72, 2.92, Y_N - 0.08, Y_N + 0.08, 2.42, H, mats.plaster);
  bx(root, 'Kit_Exit_F1', 1.72, 1.78, Y_N - 0.06, Y_N + 0.06, 0, 2.42, mats.aluarBlack);
  bx(root, 'Kit_Exit_F2', 2.86, 2.92, Y_N - 0.06, Y_N + 0.06, 0, 2.42, mats.aluarBlack);
  bx(root, 'Kit_Exit_Gl', 1.78, 2.45, Y_N - 0.01, Y_N + 0.01, 0.03, 2.40, mats.windowGlass, { castShadow: false });
  bx(root, 'N_Wall_SpineKit', 0.0, 1.72, Y_N - 0.10, Y_N + 0.12, 0, H, mats.plaster);

  // South Rear Contrafrente Wall (Y = 0.00): Master Bath + Vestidor + Dorm 3 solid rear wall (Dorm 3 window faces Patio Técnico V4!)
  bx(root, 'S_Wall_Master', 6.86, U_OUT, -0.10, 0.12, 0, H, mats.plaster);
  bx(root, 'S_Wall_D3', 2.60, 6.86, -0.10, 0.12, 0, H, mats.plaster);

  // =========================================================================
  // 4. KITCHEN — CANON V109 (CROQUIS 14/12/2026: PLANTA TIPO SIN PISO.pdf)
  //    - Linear kitchen counter strictly along central spine wall (double sink N + 4-burner cooktop + integrated extractor)
  //    - Clear kitchen corridor 2.66m between linear counter and breakfast bar
  //    - Breakfast bar 0.74m wide with EXACTLY 2 barstools facing dining room (u = 2.71..3.45, Y = 11.00..13.05)
  //    - Recessed Refrigerator niche (HE) between breakfast bar and toilette/laundry wall (u = 2.71..3.45, Y = 10.05..10.95)
  //    - Direct 0.90m door to Lavadero behind and 1.30m exit to balcony parrilla
  // =========================================================================
  doorX('Wall_Kit_Lav', 9.95, 0.10, 2.71, 1.81, 2.71, 2.15, mats.aluarBlack);

  // Main linear spine counter run (u = 0.10..0.75, Y = 10.05..14.05)
  bx(root, 'Kit_Base', 0.10, 0.74, 10.05, 14.05, 0, 0.88, mats.walnutSmooth);
  bx(root, 'Kit_Top', 0.10, 0.76, 10.05, 14.05, 0.88, 0.94, mats.calacatta);
  bx(root, 'Kit_Splash', 0.10, 0.14, 10.05, 14.05, 0.94, 1.54, mats.calacatta);
  // Wall-to-wall walnut upper cabinets + concealed extractor + under-cabinet LED
  bx(root, 'Kit_Alacena_ParedAPared', 0.10, 0.54, 10.05, 14.05, 1.54, 2.42, mats.walnutFlute);
  bx(root, 'Kit_Alacena_Soffit', 0.10, 0.60, 10.05, 14.05, 2.42, H, mats.plaster);
  bx(root, 'Kit_Alacena_LED', 0.48, 0.53, 10.12, 13.98, 1.52, 1.54, mats.led2700k, { castShadow: false });
  // Double sink (North) + 4-burner cooktop (Center) + concealed extractor
  bx(root, 'Kit_DoubleSink', 0.20, 0.66, 12.20, 13.05, 0.942, 0.956, mats.steel);
  bx(root, 'Kit_Faucet', 0.16, 0.20, 12.60, 12.64, 0.94, 1.26, mats.steel);
  bx(root, 'Kit_Cooktop', 0.20, 0.68, 11.10, 11.78, 0.942, 0.958, mats.aluarBlack);
  bx(root, 'Kit_Extractor_Oculto', 0.16, 0.52, 11.10, 11.78, 1.515, 1.54, mats.steelDark);

  // Enclosed Masonry Niche for Refrigerator (HE) at EXACT V109 coordinates (u = 2.71..3.45, Y = 10.05..10.95)
  bx(root, 'Kit_NicheBack_Out', 3.45, 3.57, 9.95, 11.00, 0, H, mats.plaster);
  bx(root, 'Kit_NicheSide_S', 2.68, 3.57, 9.95, 10.06, 0, H, mats.plaster);
  bx(root, 'Kit_NicheDiv_N', 2.68, 3.57, 10.94, 11.04, 0, H, mats.plaster);
  bx(root, 'Kit_Heladera_Body', 2.74, 3.42, 10.08, 10.90, 0, 2.02, mats.steel);
  bx(root, 'Kit_Heladera_TopCab', 2.72, 3.44, 10.08, 10.90, 2.04, H, mats.walnutFlute);

  // V109 Breakfast Bar (0.74m wide, Y = 11.00..13.05) with EXACTLY 2 barstools facing dining room
  const barraV109 = new THREE.Group();
  barraV109.position.copy(archVec(wx(3.08), 12.02, 0));
  barraV109.add(localBox('Barra_Base', 0.62, 0.88, 1.98, -sgn * 0.06, 0.44, 0, mats.walnutFlute));
  barraV109.add(localBox('Barra_Top', 0.74, 0.08, 2.05, 0, 0.92, 0, mats.calacatta));
  const bsOffX = sgn * 0.54;
  for (const sz of [-0.48, 0.48]) {
    barraV109.add(localBox(`St_Seat_${sz}`, 0.38, 0.06, 0.38, bsOffX, 0.66, sz, mats.walnutSmooth));
    barraV109.add(localBox(`St_Back_${sz}`, 0.05, 0.20, 0.38, bsOffX + sgn * 0.16, 0.80, sz, mats.walnutSmooth));
    barraV109.add(localBox(`St_Leg_${sz}`, 0.04, 0.64, 0.04, bsOffX, 0.32, sz, mats.aluarBlack));
  }
  regEdit(barraV109, 'Kitchen_Barra_2Banquetas', 'Barra Desayunadora 0.74m (2 Banquetas · Canon V109)');

  // Render exact structural H°A° columns from V109 JSON (unit-filtered)
  if (canon && Array.isArray(canon.columns_ha_planta_tipo)) {
    for (const c of canon.columns_ha_planta_tipo) {
      const [cx0, cx1] = c.x_range;
      const [cy0, cy1] = c.y_range;
      const belongs = (unitTag === '10A' && cx1 >= X_MID) || (unitTag === '10B' && cx0 <= X_MID);
      if (belongs) {
        archBox(root, `${unitTag}_ColHA_${c.id}`, cx0, cx1, cy0, cy1, 0, H, mats.concrete);
      }
    }
  }

  // =========================================================================
  // 5. OPEN PRIVATE ELEVATOR HALL (NO DOOR TO LIVING!) + COMPACT HALL ÍNTIMO (3.24 x 2.46m)
  //    + TOILETTE + LAVADERO + 1.10m SERVICE PASSAGE
  // =========================================================================
  // Private Elevator shaft sits at u = 5.20..7.14, Y = 8.20..10.47 (from buildPlumbCores).
  // Brochure 20_ref / 21_ref accent art wall on the Dining (North) face of the elevator shaft:
  bx(root, 'Dining_ArtWall_Panel', 5.20, 7.14, 10.47, 10.52, 0, H, mats.taupeLac);
  bx(root, 'Dining_ArtFrame', 5.75, 6.55, 10.52, 10.56, 1.15, 2.15, mats.aluarBlack);
  bx(root, 'Dining_ArtCanvas', 5.80, 6.50, 10.55, 10.57, 1.20, 2.10, mats.ceramicWhite);

  // Private Entry Hall (u = 7.14..8.90, Y = 7.88..10.47):
  //   - 100% OPEN to Living/Dining at Y = 10.47 (matches 21_ref & 29_ref — ZERO door!)
  //   - 100% OPEN to compact Hall Íntimo at Y = 7.88 (NO door blocking the corridor to Living!)
  //   - Warm fluted boiserie returns smoothly from Living wall along the outer side of the entry hall (matches 21_ref)
  bx(root, 'HallPriv_BoiserieReturn', 8.85, 8.91, 8.20, 10.12, 0, 2.62, mats.walnutFlute);
  // Subtle bronze sculptural pedestal at rear of Private Hall (signature 21_ref focal element)
  bx(root, 'HallPriv_Pedestal', 8.38, 8.82, 8.40, 8.84, 0, 0.85, mats.walnutSmooth);
  bx(root, 'HallPriv_Sculpt', 8.48, 8.72, 8.50, 8.74, 0.85, 1.75, mats.bronze);

  // SOCIAL TOILETTE (1.60 x 1.12m: u = 3.55..5.20, Y = 8.20..9.45) — Door P4 opens NORTH to Social!
  bx(root, 'Toil_Wall_S', 3.50, 5.20, 8.14, 8.28, 0, H, mats.plaster);
  bx(root, 'Toil_Wall_In', 3.48, 3.62, 8.14, 9.48, 0, H, mats.plaster);
  doorX('Toil_Door_SocialN', 9.45, 3.55, 5.20, 4.18, 4.94, 2.15, mats.walnutSmooth);
  addToiletArch(root, wx(3.98), 8.65, isEast10A ? -Math.PI / 2 : Math.PI / 2, mats);
  addVanityArch(root, `${unitTag}_ToilVan`, 0.70, 0.40, wx(4.65), 8.50, mats, false, 'S');
  bx(root, 'Toil_Mirror', 4.30, 5.00, 8.29, 8.32, 1.05, 2.08, mats.mirror);

  // LAVADERO INDEPENDIENTE (2.64 x 1.99m: u = 0.12..2.85, Y = 8.15..10.12)
  // Physical Service Entry Door P1 (closed by default, auto-opens on proximity) between Lavadero & Shared Service Palier!
  doorX('Lav_Door_PalierS', 8.15, 0.12, 2.85, 1.15, 2.05, 2.15, mats.aluarBlack);
  addSwingDoor(root, swingDoors, `${unitTag}_ServDoor_Lav`, wx(1.17), 8.15, 0.86, 2.13, 'x', sgn, mats);
  doorY('Lav_Door_Corr', 2.85, 8.15, 10.12, 8.55, 9.40, 2.15, mats.aluarBlack);
  bx(root, 'Lav_Counter', 0.12, 0.74, 8.24, 10.02, 0, 0.88, mats.calacatta);
  bx(root, 'Lav_Sink', 0.22, 0.64, 9.30, 9.80, 0.882, 0.90, mats.steel);
  bx(root, 'Lav_Washer', 0.14, 0.74, 8.45, 9.05, 0, 0.85, mats.ceramicWhite);

  // UNIT MAIN SERVICE ENTRY DOOR P1 (closes the 1.10m service passage Y=7.21..8.20 at u = 3.55!)
  // Eliminates the "infinite connecting tunnel" between 10A and 10B while still allowing walkthrough on proximity!
  doorY('Unit_ServEntry_Frame', 3.55, 7.21, 8.20, 7.28, 8.14, 2.15, mats.aluarBlack);
  addSwingDoor(root, swingDoors, `${unitTag}_ServDoor_Main`, wx(3.55), 7.28, 0.84, 2.13, 'y', 1, mats);

  // Compact Service Passage (1.10m wide: Y = 7.21..8.20) separating Service Core from Private Hall Íntimo
  // In 10A: South wall is the Staircase North wall (Y = 7.21, u = 0.35..4.50). Close u = 4.50..5.45 cleanly against Dorm 3 Suite!
  if (isEast10A) {
    bx(root, 'Corr_Wall_StairToD3', 4.50, 5.45, 5.42, 7.28, 0, H, mats.plaster);
  } else {
    // In 10B: Enclose the extra wardrobe/storage room beside the Service Elevator (matches 29_ref unit B!)
    bx(root, '10B_Anexo_WallN', 3.60, 5.45, 7.14, 7.28, 0, H, mats.plaster);
    doorY('10B_Anexo_Door', 5.45, 5.42, 7.21, 5.85, 6.65, 2.12, mats.oakCabinet);
    addClosetArch(root, '10B_Anexo_Placard', wx(3.68), wx(4.35), 4.70, 7.05, 2.60, mats);
  }

  // =========================================================================
  // 6. EXACT A-05 BEDROOMS & BATHS (4.99m Dorm2, 4.17m BañoSec, 6.24m Master+Vestidor, 3.97m Dorm3 Suite)
  // =========================================================================
  // Wall dividing Living (Y=10.12..14.24) from Bedroom 2 (Y=6.91..10.12) with brochure 18_ref/21_ref Boiserie!
  bx(root, 'Wall_Liv_D2', 8.90, U_OUT, 10.05, 10.20, 0, H, mats.plaster);
  bx(root, 'Liv_Boiserie', 8.92, 13.05, 10.20, 10.26, 0, 2.64, mats.walnutFlute);

  // DORMITORIO 2 (EXACT A-05: 4.99 x 3.21m -> u = 8.90..13.895, Y = 6.91..10.12)
  bx(root, 'D2_Wall_S', 8.90, U_OUT, 6.84, 6.98, 0, H, mats.plaster);
  doorY('D2_Door_In', 8.90, 6.91, 10.12, 7.04, 7.88, 2.15, mats.oakCabinet);
  addClosetArch(root, `${unitTag}_D2_Placard`, wx(8.98), wx(9.62), 7.98, 9.98, 2.60, mats);

  const d2Beds = new THREE.Group();
  d2Beds.position.copy(archVec(wx(11.75), 8.45, 0));
  for (const ox of [-1.02, 1.02]) {
    d2Beds.add(localBox(`D2H_${ox}`, 1.08, 1.08, 0.10, ox, 0.54, 1.10, mats.walnutSmooth));
    d2Beds.add(localBox(`D2B_${ox}`, 1.00, 0.42, 1.96, ox, 0.25, 0.10, mats.boucle));
    d2Beds.add(localBox(`D2T_${ox}`, 1.02, 0.08, 0.64, ox, 0.48, -0.42, mats.taupeFabric));
    d2Beds.add(localBox(`D2P_${ox}`, 0.70, 0.14, 0.38, ox, 0.52, 0.80, mats.ceramicWhite));
  }
  d2Beds.add(localBox('D2Night', 0.50, 0.46, 0.42, 0, 0.23, 0.90, mats.oakCabinet));
  regEdit(d2Beds, 'Dorm2_Beds', 'Camas Dormitorio 2');

  // BAÑO SECUNDARIO COMPLETO (EXACT A-05: 4.17 x 1.40m -> u = 9.15..13.895, Y = 5.42..6.91)
  bx(root, 'BanoSec_Wall_S', 9.15, U_OUT, 5.35, 5.49, 0, H, mats.plaster);
  doorY('BanoSec_Mid', 11.55, 5.42, 6.91, 5.95, 6.70, 2.10, mats.oakCabinet);
  doorY('BanoSec_Door', 9.15, 5.42, 6.91, 5.75, 6.52, 2.10, mats.oakCabinet);
  addVanityArch(root, `${unitTag}_BSVan`, 1.45, 0.48, wx(10.35), 5.75, mats, false, 'S');
  bx(root, 'BanoSec_Mirror', 9.65, 11.05, 5.50, 5.53, 1.05, 2.12, mats.mirror);
  // Toilet tucked cleanly against South wall (Y=5.72) facing North so doorway path (Y=5.95..6.70) to tub is 100% clear!
  addToiletArch(root, wx(12.20), 5.72, 0, mats);
  bx(root, 'BanoSec_Tub', 12.80, U_OUT - 0.14, 5.52, 6.80, 0, 0.48, mats.ceramicWhite);
  bx(root, 'BanoSec_Gl', 12.76, 12.79, 5.80, 6.80, 0.48, 2.12, mats.pureBalconyGlass, { castShadow: false });

  // MASTER SUITE + VESTIDOR DOBLE + BAÑO MASTER (EXACT A-05: 6.24m + 2.29m Vestidor -> u = 6.86..13.895, Y = 0.00..5.42)
  doorX('Master_Entry_N', 5.42, 6.86, 9.15, 7.60, 8.48, 2.15, mats.oakCabinet);
  bx(root, 'Master_Bano_WallN', 9.15, U_OUT, 1.51, 1.65, 0, H, mats.plaster);
  bx(root, 'Master_InnerWall', 6.79, 6.93, 0.0, 5.42, 0, H, mats.plaster);
  // Double Walk-in Vestidor (EXACT A-05 2.29m wide: u = 6.86..9.15, Y = 0.15..5.25)
  addClosetArch(root, `${unitTag}_Vest_A`, wx(6.95), wx(7.52), 0.20, 5.05, 2.62, mats);
  addClosetArch(root, `${unitTag}_Vest_B`, wx(8.56), wx(9.12), 1.75, 4.95, 2.62, mats);
  doorY('Master_Bano_Door', 9.15, 0.0, 1.58, 0.35, 1.18, 2.12, mats.oakCabinet);

  // King bed headboard seated 100% FLUSH against Master_Bano_WallN (Y=1.65 -> ZERO gap/corridor behind headboard!)
  const masterBed = new THREE.Group();
  masterBed.position.copy(archVec(wx(11.65), 3.12, 0));
  masterBed.add(localBox('MS_Rug', 3.2, 0.02, 2.7, 0, 0.01, 0.15, mats.rug));
  masterBed.add(localBox('MS_Head', 3.2, 1.55, 0.12, 0, 0.78, 1.42, mats.walnutFlute));
  masterBed.add(localBox('MS_Base', 2.04, 0.30, 2.12, 0, 0.18, 0.30, mats.taupeFabric));
  masterBed.add(localBox('MS_Matt', 1.96, 0.24, 2.04, 0, 0.44, 0.30, mats.boucle));
  masterBed.add(localBox('MS_Throw', 1.98, 0.10, 0.80, 0, 0.54, -0.24, mats.terracotta));
  masterBed.add(localBox('MS_PilL', 0.72, 0.16, 0.42, -0.48, 0.62, 1.03, mats.ceramicWhite));
  masterBed.add(localBox('MS_PilR', 0.72, 0.16, 0.42, 0.48, 0.62, 1.03, mats.ceramicWhite));
  masterBed.add(localBox('MS_NL', 0.54, 0.46, 0.42, -1.35, 0.28, 1.20, mats.walnutSmooth));
  masterBed.add(localBox('MS_NR', 0.54, 0.46, 0.42, 1.35, 0.28, 1.20, mats.walnutSmooth));
  regEdit(masterBed, 'Master_Bed', 'Cama King Master Suite');
  // Large wall-mounted TV + floating walnut console on Master Suite North wall facing the King bed!
  bx(root, 'Master_TV_Deck', 10.45, 12.85, 5.02, 5.34, 0.34, 0.54, mats.walnutSmooth);
  bx(root, 'Master_TV_Screen', 10.85, 12.45, 5.29, 5.35, 1.05, 1.92, mats.aluarBlack);

  // Master Bath (EXACT A-05: 4.46 x 1.44m -> u = 9.15..13.895, Y = 0.00..1.58)
  addVanityArch(root, `${unitTag}_MasterVan`, 1.85, 0.52, wx(10.60), 1.26, mats, true, 'N');
  bx(root, 'Master_Mirror', 9.70, 11.50, 1.48, 1.51, 1.05, 2.15, mats.mirror);
  doorY('Master_BanoDiv', 11.85, 0.0, 1.58, 0.22, 0.98, 2.10, mats.oakCabinet);
  addToiletArch(root, wx(12.32), 1.18, Math.PI, mats);
  bx(root, 'Master_Hydro', 12.78, U_OUT - 0.14, 0.16, 1.45, 0, 0.52, mats.ceramicWhite);
  bx(root, 'Master_ShowerGl', 12.74, 12.77, 0.48, 1.45, 0.52, 2.15, mats.pureBalconyGlass, { castShadow: false });

  // DORMITORIO 3 EN SUITE (EXACT A-05: 3.97 x 2.60m + 1.35m dressing + Baño 2.74 x 1.26m -> u = 2.60..6.86, Y = 0.00..5.42!)
  // Side wall facing Balcón Técnico (u = 2.60) includes Window V4 (1.50 x 1.34m) opening to the airshaft!
  bx(root, 'D3_PatioWall_N', 2.52, 2.68, 2.45, 4.55, 0, H, mats.plaster);
  bx(root, 'D3_PatioWall_S', 2.52, 2.68, 0.0, 0.95, 0, H, mats.plaster);
  bx(root, 'D3_V4_Sill', 2.52, 2.68, 0.95, 2.45, 0, 1.00, mats.plaster);
  bx(root, 'D3_V4_Head', 2.52, 2.68, 0.95, 2.45, 2.34, H, mats.plaster);
  bx(root, 'D3_V4_Gl', 2.59, 2.61, 0.98, 2.42, 1.02, 2.32, mats.windowGlass, { castShadow: false });

  // Entry door from compact Hall Íntimo at Y = 5.42 (right next to Master Suite entry, exact A-05!)
  doorX('D3_Entry_N', 5.42, 5.45, 6.86, 5.75, 6.58, 2.15, mats.oakCabinet);
  // Wall dividing Baño 3 (Y=3.25..4.55) from Dorm 3 (Y=0..3.25) and Staircase/Hall (Y=4.55)
  bx(root, 'Bano3_Wall_N', 2.60, 5.45, 4.48, 4.62, 0, H, mats.plaster);
  bx(root, 'Bano3_Wall_S', 2.60, 5.45, 3.18, 3.32, 0, H, mats.plaster);
  doorY('Bano3_Door', 5.45, 3.25, 4.55, 3.50, 4.25, 2.10, mats.oakCabinet);
  addVanityArch(root, `${unitTag}_B3Van`, 0.95, 0.44, wx(4.65), 3.56, mats, false);
  addToiletArch(root, wx(3.82), 3.65, 0, mats);
  bx(root, 'Bano3_ShGl', 3.35, 3.38, 3.55, 4.48, 0, 2.10, mats.pureBalconyGlass, { castShadow: false });
  addClosetArch(root, `${unitTag}_D3_Plac`, wx(6.18), wx(6.78), 0.20, 3.10, 2.60, mats);

  const d3Bed = new THREE.Group();
  d3Bed.position.copy(archVec(wx(4.35), 1.62, 0));
  d3Bed.add(localBox('D3H', 2.10, 1.15, 0.10, 0, 0.58, -1.30, mats.walnutSmooth));
  d3Bed.add(localBox('D3B', 1.80, 0.44, 2.02, 0, 0.26, -0.20, mats.boucle));
  d3Bed.add(localBox('D3T', 1.82, 0.08, 0.65, 0, 0.50, 0.30, mats.terracotta));
  regEdit(d3Bed, 'Dorm3_Bed', 'Cama Dormitorio 3 Suite');

  // LIVING LOUNGE + TV CONSOLE (u = 9.4..13.4, Y = 10.4..14.0)
  const living = new THREE.Group();
  living.position.copy(archVec(wx(11.35), 12.20, 0));
  living.add(localBox('Liv_Rug', 3.8, 0.02, 2.9, 0, 0.01, 0, mats.rug));
  living.add(localBox('SofaA_B', 0.90, 0.34, 2.40, -1.28, 0.20, 0, mats.boucle));
  living.add(localBox('SofaA_R', 0.22, 0.62, 2.40, -1.66, 0.46, 0, mats.boucle));
  living.add(localBox('SofaB_B', 0.90, 0.34, 2.40, 1.28, 0.20, 0, mats.boucle));
  living.add(localBox('SofaB_R', 0.22, 0.62, 2.40, 1.66, 0.46, 0, mats.boucle));
  living.add(localBox('Coffee_T', 1.15, 0.06, 1.15, 0, 0.36, 0, mats.calacatta));
  living.add(localBox('Coffee_B', 0.70, 0.33, 0.70, 0, 0.165, 0, mats.walnutSmooth));
  regEdit(living, 'Living_Lounge', 'Living Sofás Enfrentados');

  const tv = new THREE.Group();
  tv.position.copy(archVec(wx(11.35), 10.48, 0));
  tv.add(localBox('TV_Cred', 3.20, 0.24, 0.46, 0, 0.38, 0, mats.walnutSmooth));
  tv.add(localBox('TV_CredLED', 3.12, 0.02, 0.04, 0, 0.25, -0.18, mats.led2700k, { castShadow: false }));
  tv.add(localBox('TV_75', 1.88, 1.06, 0.05, 0, 1.36, 0.18, mats.aluarBlack));
  regEdit(tv, 'Living_TV', 'Deck Flotante + TV 75"');
}

export async function buildFloor10FullScene(gltfLoader, canon) {
  const root = new THREE.Group();
  root.name = 'Planta_Entera_Piso10_V108';
  const ceilingGroup = new THREE.Group();
  ceilingGroup.name = 'Techos_Piso10';
  root.add(ceilingGroup);

  const mats = createCanonMaterials();
  const editableMap = new Map();
  const elevators = [];
  const swingDoors = [];
  const X_MID = canon.tower_envelope.x_mid;
  const H = canon.tower_envelope.interior_clear_h || canon.tower_envelope.interior_clear_slab_h || 2.74;

  root.add(buildParanaPanorama(mats, -48));

  // Central Spine Dividing Wall between 10A and 10B Kitchens & Lavaderos (Y = 8.15..14.24)
  archBox(root, 'Central_Spine_AB', X_MID - 0.10, X_MID + 0.10, 8.15, 14.24, 0, H, mats.plaster);

  // Build BOTH mirrored units in exact exterior coordinates (10A = East X=14.455..28.35, 10B = West X=0.56..14.455)
  buildUnitFromCanon(root, ceilingGroup, canon, mats, editableMap, swingDoors, '10A', true);
  buildUnitFromCanon(root, ceilingGroup, canon, mats, editableMap, swingDoors, '10B', false);

  // Shared Rear Service Lobby (Palier Técnico: X = 10.85..18.95, Y = 4.55..8.15)
  // South boundary at Y = 4.55 (between Ascensor de Servicio X=12.75 and Escalera X=14.80) overlooks an OPEN VERTICAL VOID (Hueco de Vacío)!
  // NO door to the void — replaced by solid masonry parapet (0..1.05m) + aluminum-framed window V1 (1.05..2.35m) per Plano Carpintería 03!
  archBox(root, 'Service_Palier_Fl', 10.85, 18.95, 4.55, 8.15, -0.14, 0, mats.serviceFloor);
  archBox(ceilingGroup, 'Service_Palier_Ceil', 10.85, 18.95, 4.55, 8.15, H, H + 0.18, mats.ceiling);
  // Solid parapet + side jambs + lintel + Window V1 facing the open vertical airshaft/void (Y = 4.55)
  archBox(root, 'Palier_VoidWall_Sill', 12.75, 14.80, 4.48, 4.62, 0.0, 1.05, mats.plaster);
  archBox(root, 'Palier_VoidWall_Head', 12.75, 14.80, 4.48, 4.62, 2.35, H, mats.plaster);
  archBox(root, 'Palier_VoidWall_JambW', 12.75, 13.15, 4.48, 4.62, 1.05, 2.35, mats.plaster);
  archBox(root, 'Palier_VoidWall_JambE', 14.40, 14.80, 4.48, 4.62, 1.05, 2.35, mats.plaster);
  // Window V1 frame, center mullion & glazing
  archBox(root, 'Palier_VoidWin_Bot', 13.15, 14.40, 4.50, 4.60, 1.05, 1.10, mats.aluarBlack);
  archBox(root, 'Palier_VoidWin_Top', 13.15, 14.40, 4.50, 4.60, 2.30, 2.35, mats.aluarBlack);
  archBox(root, 'Palier_VoidWin_L', 13.15, 13.20, 4.50, 4.60, 1.05, 2.35, mats.aluarBlack);
  archBox(root, 'Palier_VoidWin_R', 14.35, 14.40, 4.50, 4.60, 1.05, 2.35, mats.aluarBlack);
  archBox(root, 'Palier_VoidWin_Mid', 13.75, 13.80, 4.50, 4.60, 1.05, 2.35, mats.aluarBlack);
  archBox(root, 'Palier_VoidWin_Glass', 13.20, 14.35, 4.54, 4.56, 1.10, 2.30, mats.windowGlass, { castShadow: false });
  // Compact recessed technical ledge ONLY outside the stair (Y=3.40..4.55) — leaving Y=0..3.40 open vertical airshaft void!
  archBox(root, 'Void_TechLedge_Fl', 14.80, 17.05, 3.40, 4.55, -0.14, 0, mats.concrete);
  archBox(root, 'Void_TechLedge_Rail', 14.80, 17.05, 3.36, 3.44, 0, 1.05, mats.aluarBlack);
  archBox(root, 'VRV_Unit_0', 15.10, 15.85, 3.65, 4.25, 0, 1.10, mats.taupeLac);
  archBox(root, 'VRV_Unit_1', 16.05, 16.80, 3.65, 4.25, 0, 1.10, mats.taupeLac);

  // Build ALL 4 PLUMB CORES (Ascensor A, Ascensor B, Escalera Presurizada, Ascensor Servicio) from master JSON!
  buildPlumbCores(root, 'P10', H, canon, mats, elevators);

  // Wall-mounted Red ABC Fire Extinguisher (Matafuego) + Safety Sign in Service Palier (V109 Safety Canon)
  const extCyl = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.085, 0.48, 14), mats.fireRed);
  extCyl.position.copy(archVec(14.52, 7.05, 1.25));
  root.add(extCyl);
  archBox(root, 'Service_Ext_Plate', 14.34, 14.70, 7.18, 7.21, 1.00, 1.80, mats.fireRed);

  // Real 3D furniture & plants in BOTH 10A (East) and 10B (West)
  const kitPlacements = [
    // Unit 10A (East wing X > 14.455)
    { file: 'Kit_DiningSet.glb', id: '10A_Dining', label: '10A · Comedor 3D', x: X_MID + 6.75, y: 12.15, rotY: 0, scale: 1.05 },
    { file: 'Kit_OutdoorSofa.glb', id: '10A_OutSofa', label: '10A · Lounge Balcón', x: X_MID + 11.2, y: 15.65, rotY: Math.PI / 2, scale: 0.92 },
    { file: 'Kit_OutdoorTableSet.glb', id: '10A_OutTable', label: '10A · Mesa Balcón', x: X_MID + 6.8, y: 15.65, rotY: 0, scale: 0.90 },
    { file: 'Kit_PlantIndoor.glb', id: '10A_PlantIn', label: '10A · Planta Living', x: X_MID + 13.1, y: 13.5, rotY: 0.4, scale: 0.95 },
    { file: 'Kit_PlantsOutdoor_1.glb', id: '10A_PlantBalc', label: '10A · Planta Balcón', x: X_MID + 13.2, y: 16.5, rotY: 0.2, scale: 1.1 },
    // Unit 10B (West wing X < 14.455)
    { file: 'Kit_DiningSet.glb', id: '10B_Dining', label: '10B · Comedor 3D', x: X_MID - 6.75, y: 12.15, rotY: 0, scale: 1.05 },
    { file: 'Kit_OutdoorSofa.glb', id: '10B_OutSofa', label: '10B · Lounge Balcón', x: X_MID - 11.2, y: 15.65, rotY: -Math.PI / 2, scale: 0.92 },
    { file: 'Kit_OutdoorTableSet.glb', id: '10B_OutTable', label: '10B · Mesa Balcón', x: X_MID - 6.8, y: 15.65, rotY: 0, scale: 0.90 },
    { file: 'Kit_PlantIndoor.glb', id: '10B_PlantIn', label: '10B · Planta Living', x: X_MID - 13.1, y: 13.5, rotY: -0.4, scale: 0.95 },
    { file: 'Kit_PlantsOutdoor_1.glb', id: '10B_PlantBalc', label: '10B · Planta Balcón', x: X_MID - 13.2, y: 16.5, rotY: -0.2, scale: 1.1 },
  ];

  await Promise.all(
    kitPlacements.map(async (item) => {
      try {
        const gltf = await gltfLoader.loadAsync(`/assets/kit/${item.file}`);
        const w = new THREE.Group();
        w.position.copy(archVec(item.x, item.y, 0));
        w.rotation.y = item.rotY;
        w.scale.setScalar(item.scale);
        w.add(gltf.scene);
        w.name = item.id;
        w.userData = { canonLocked: false, editable: true, editId: item.id, label: item.label };
        w.traverse((c) => {
          if (c.isMesh) {
            c.castShadow = true;
            c.receiveShadow = true;
            c.userData = { canonLocked: false, editable: true, editId: item.id, label: item.label };
          }
        });
        editableMap.set(item.id, w);
        root.add(w);
      } catch (err) {
        console.warn(`Kit skip ${item.file}:`, err);
      }
    }),
  );

  // Architectural presets converted cleanly via archVec(x, y, z) -> [tx, ty, tz]
  const p = (id, label, ax, ay, az, tx, ty, tz, lens = 19, extra = {}) => ({
    id,
    label,
    pos: [ax, az, -ay],
    target: [tx, tz, -ty],
    lens,
    ...extra,
  });

  const presets = [
    p('planta_completa_3d', 'Caja Muñecas (10A+10B)', 14.45, -9.5, 25.5, 14.45, 8.5, 0.4, 26, { dollhouse: true }),
    p('10a_social', '10A · Social 13.6m', 27.4, 11.0, 1.55, 16.5, 12.6, 1.35, 19),
    p('10a_cocina_paso', '10A · Cocina Lineal + Barra + HE', 20.4, 12.6, 1.55, 15.2, 11.6, 1.25, 19),
    p('10a_balcon_bacha', '10A · Balcón + Bacha', 19.6, 15.8, 1.55, 14.8, 15.8, 1.15, 20),
    p('10a_hall_abierto', '10A · Hall Ascensor (Abierto)', 22.5, 11.4, 1.55, 22.2, 6.2, 1.30, 19),
    p('10a_master', '10A · Master + Vestidor', 27.3, 3.6, 1.55, 22.4, 3.6, 1.25, 20),
    p('servicio_puente', 'Servicio (10A ↔ 10B)', 13.8, 6.2, 1.55, 13.8, 9.2, 1.30, 19),
    p('10b_social', '10B · Social Espejo', 1.5, 11.0, 1.55, 12.4, 12.6, 1.35, 19),
    p('10b_hall_abierto', '10B · Hall Ascensor', 6.4, 11.4, 1.55, 6.7, 6.2, 1.30, 19),
  ];

  // Full walkable bounds in Three.js (X: 0.8..28.1, Z = -Y: -17.0.. -0.3)
  const humanBounds = { minX: 0.85, maxX: 28.05, minZ: -16.95, maxZ: -0.35 };

  return { root, ceilingGroup, editableMap, presets, humanBounds, elevators, swingDoors };
}
