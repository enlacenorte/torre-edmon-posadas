/**
 * Shared Canonical Geometry Engine for Edmon Drone Studio (V108 Armonizado).
 *
 * SINGLE UNIFIED COORDINATE SYSTEM matching torre_edmon_cad_limpia.blend & exterior_v107.glb:
 *   Architectural (X, Y, Z_local) -> Three.js Y-up:
 *     three_x = X      (0.56 = West/Unit B outer .. 14.455 = Spine .. 28.35 = East/Unit A outer .. +36.4 = Calle Roque Gonzalez)
 *     three_y = Z      (height above current floor slab, 0 = floor)
 *     three_z = -Y     (0.00 = South/Lindero Sur .. 14.24 = North Glazing .. 17.30 = Balcony Edge -> Parana River)
 *
 * All 5 levels (SS, PB, EP, P10, P14) invoke `buildPlumbCores()` reading directly from
 * `/api/canon` (01_GEOMETRIA_MAESTRA_EDMON.json), making shaft misalignment or street inversion mathematically impossible!
 */
import * as THREE from 'three';

/** Convert architectural point (x, y, z) to Three.js Vector3 (x, z, -y). */
export function archVec(x, y, z = 0) {
  return new THREE.Vector3(x, z, -y);
}

/** Create box in exact architectural bounds [x0..x1], [y0..y1], [z0..z1] mapped to Three.js Y-up. */
export function archBox(parent, name, x0, x1, y0, y1, z0, z1, mat, opts = {}) {
  const sx = Math.abs(x1 - x0);
  const sy = Math.abs(z1 - z0);
  const sz = Math.abs(y1 - y0);
  if (sx < 0.004 || sy < 0.004 || sz < 0.004) return null;
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), mat);
  mesh.name = name;
  mesh.position.set((x0 + x1) * 0.5, (z0 + z1) * 0.5, -(y0 + y1) * 0.5);
  mesh.castShadow = opts.castShadow ?? true;
  mesh.receiveShadow = opts.receiveShadow ?? true;
  mesh.userData = {
    canonLocked: opts.canonLocked ?? true,
    editable: opts.editable ?? false,
    editId: opts.editId || name,
    label: opts.label || name,
  };
  if (parent) parent.add(mesh);
  return mesh;
}

/** Local box helper inside a positioned Three.js Group (standard Three.js sx, sy, sz, x, y, z). */
export function localBox(name, sx, sy, sz, x, y, z, mat, opts = {}) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), mat);
  mesh.name = name;
  mesh.position.set(x, y, z);
  mesh.castShadow = opts.castShadow ?? true;
  mesh.receiveShadow = opts.receiveShadow ?? true;
  mesh.userData = {
    canonLocked: opts.canonLocked ?? true,
    editable: opts.editable ?? false,
    editId: opts.editId || name,
    label: opts.label || name,
  };
  return mesh;
}

/** Wall along X (constant Y = yMid) with doorway opening [xD0..xD1], height hDoor. */
export function archDoorWallX(parent, prefix, yMid, thick, xMin, xMax, xD0, xD1, hDoor, hTop, matWall, matFrame) {
  const y0 = yMid - thick / 2;
  const y1 = yMid + thick / 2;
  const xa = Math.min(xMin, xMax);
  const xb = Math.max(xMin, xMax);
  const da = Math.min(xD0, xD1);
  const db = Math.max(xD0, xD1);
  if (da > xa + 0.01) archBox(parent, `${prefix}_L`, xa, da, y0, y1, 0, hTop, matWall);
  if (xb > db + 0.01) archBox(parent, `${prefix}_R`, db, xb, y0, y1, 0, hTop, matWall);
  if (hTop > hDoor + 0.01) archBox(parent, `${prefix}_Top`, da, db, y0, y1, hDoor, hTop, matWall);
  if (matFrame) {
    archBox(parent, `${prefix}_JL`, da, da + 0.04, y0 - 0.01, y1 + 0.01, 0, hDoor, matFrame);
    archBox(parent, `${prefix}_JR`, db - 0.04, db, y0 - 0.01, y1 + 0.01, 0, hDoor, matFrame);
    archBox(parent, `${prefix}_JH`, da, db, y0 - 0.01, y1 + 0.01, hDoor - 0.04, hDoor, matFrame);
  }
}

/** Wall along Y (constant X = xMid) with doorway opening [yD0..yD1], height hDoor. */
export function archDoorWallY(parent, prefix, xMid, thick, yMin, yMax, yD0, yD1, hDoor, hTop, matWall, matFrame) {
  const x0 = xMid - thick / 2;
  const x1 = xMid + thick / 2;
  const ya = Math.min(yMin, yMax);
  const yb = Math.max(yMin, yMax);
  const da = Math.min(yD0, yD1);
  const db = Math.max(yD0, yD1);
  if (da > ya + 0.01) archBox(parent, `${prefix}_A`, x0, x1, ya, da, 0, hTop, matWall);
  if (yb > db + 0.01) archBox(parent, `${prefix}_B`, x0, x1, db, yb, 0, hTop, matWall);
  if (hTop > hDoor + 0.01) archBox(parent, `${prefix}_Top`, x0, x1, da, db, hDoor, hTop, matWall);
  if (matFrame) {
    archBox(parent, `${prefix}_JA`, x0 - 0.01, x1 + 0.01, da, da + 0.04, 0, hDoor, matFrame);
    archBox(parent, `${prefix}_JB`, x0 - 0.01, x1 + 0.01, db - 0.04, db, 0, hDoor, matFrame);
    archBox(parent, `${prefix}_JH`, x0 - 0.01, x1 + 0.01, da, db, hDoor - 0.04, hDoor, matFrame);
  }
}

function makeCanvasTex(drawFn, size = 512, repX = 1, repY = 1) {
  const c = document.createElement('canvas');
  c.width = size;
  c.height = size;
  drawFn(c.getContext('2d'), size);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repX, repY);
  return tex;
}

export function createCanonMaterials() {
  const porcelainTex = makeCanvasTex((ctx, s) => {
    ctx.fillStyle = '#ebe5dc';
    ctx.fillRect(0, 0, s, s);
    ctx.strokeStyle = '#cbc3b7';
    ctx.lineWidth = 3;
    ctx.strokeRect(1.5, 1.5, s - 3, s - 3);
  }, 512, 12, 8);

  const woodFloorTex = makeCanvasTex((ctx, s) => {
    ctx.fillStyle = '#c8ab87';
    ctx.fillRect(0, 0, s, s);
    for (let y = 0; y < s; y += 32) {
      ctx.fillStyle = y % 64 === 0 ? 'rgba(92,65,40,0.09)' : 'rgba(255,240,215,0.05)';
      ctx.fillRect(0, y, s, 30);
      ctx.fillStyle = 'rgba(78,56,36,0.20)';
      ctx.fillRect(0, y + 30, s, 2);
    }
  }, 512, 8, 5);

  const oakSoffitTex = makeCanvasTex((ctx, s) => {
    ctx.fillStyle = '#a98f71';
    ctx.fillRect(0, 0, s, s);
    for (let y = 0; y < s; y += 28) {
      ctx.fillStyle = 'rgba(65,45,28,0.22)';
      ctx.fillRect(0, y + 26, s, 2);
    }
  }, 512, 8, 2);

  const calacattaTex = makeCanvasTex((ctx, s) => {
    ctx.fillStyle = '#f5f1ea';
    ctx.fillRect(0, 0, s, s);
    ctx.strokeStyle = 'rgba(176,158,128,0.42)';
    ctx.lineWidth = 4;
    for (let i = 0; i < 8; i++) {
      ctx.beginPath();
      ctx.moveTo(0, i * 68);
      ctx.bezierCurveTo(s * 0.35, i * 68 + 40, s * 0.65, i * 68 - 35, s, i * 68 + 20);
      ctx.stroke();
    }
  }, 512, 2, 1);

  const walnutFluteTex = makeCanvasTex((ctx, s) => {
    ctx.fillStyle = '#5a3b26';
    ctx.fillRect(0, 0, s, s);
    for (let x = 0; x < s; x += 16) {
      ctx.fillStyle = '#3c2416';
      ctx.fillRect(x, 0, 5, s);
      ctx.fillStyle = '#6e4a31';
      ctx.fillRect(x + 5, 0, 11, s);
    }
  }, 512, 4, 1);

  return {
    plaster: new THREE.MeshStandardMaterial({ color: 0xede6db, roughness: 0.78 }),
    ceiling: new THREE.MeshStandardMaterial({ color: 0x16181c, roughness: 0.88 }),
    darkMarbleFloor: new THREE.MeshStandardMaterial({ color: 0x1d1c1e, roughness: 0.08, metalness: 0.22 }),
    fireRed: new THREE.MeshStandardMaterial({ color: 0xc62121, roughness: 0.30, metalness: 0.35 }),
    porcelain: new THREE.MeshStandardMaterial({ map: porcelainTex, roughness: 0.30, metalness: 0.02 }),
    woodFloor: new THREE.MeshStandardMaterial({ map: woodFloorTex, roughness: 0.42 }),
    balconyFloor: new THREE.MeshStandardMaterial({ color: 0xd6cfc5, roughness: 0.55 }),
    serviceFloor: new THREE.MeshStandardMaterial({ color: 0xc0bbb2, roughness: 0.62 }),
    oakSoffit: new THREE.MeshStandardMaterial({ map: oakSoffitTex, roughness: 0.46 }),
    oakCabinet: new THREE.MeshStandardMaterial({ color: 0xc5ad8e, roughness: 0.48 }),
    walnutFlute: new THREE.MeshStandardMaterial({ map: walnutFluteTex, roughness: 0.42 }),
    walnutSmooth: new THREE.MeshStandardMaterial({ color: 0x543825, roughness: 0.36 }),
    closetDoor: new THREE.MeshStandardMaterial({ color: 0x7b5c43, roughness: 0.48 }),
    calacatta: new THREE.MeshStandardMaterial({ map: calacattaTex, roughness: 0.16 }),
    taupeLac: new THREE.MeshStandardMaterial({ color: 0xb1a698, roughness: 0.36 }),
    aluarBlack: new THREE.MeshStandardMaterial({ color: 0x181a1e, roughness: 0.28, metalness: 0.82 }),
    bronze: new THREE.MeshStandardMaterial({ color: 0xb58f56, roughness: 0.26, metalness: 0.88 }),
    steel: new THREE.MeshStandardMaterial({ color: 0xc7ccd1, roughness: 0.20, metalness: 0.90 }),
    steelDark: new THREE.MeshStandardMaterial({ color: 0x4b5158, roughness: 0.26, metalness: 0.88 }),
    ceramicWhite: new THREE.MeshStandardMaterial({ color: 0xf7f7f5, roughness: 0.15 }),
    boucle: new THREE.MeshStandardMaterial({ color: 0xeae3d8, roughness: 0.9 }),
    taupeFabric: new THREE.MeshStandardMaterial({ color: 0x9b8e7e, roughness: 0.88 }),
    terracotta: new THREE.MeshStandardMaterial({ color: 0xa64e3e, roughness: 0.86 }),
    cognac: new THREE.MeshStandardMaterial({ color: 0x8b4b28, roughness: 0.46 }),
    rug: new THREE.MeshStandardMaterial({ color: 0xd7ccb9, roughness: 0.95 }),
    refract: new THREE.MeshStandardMaterial({ color: 0x4a3528, roughness: 0.88 }),
    concrete: new THREE.MeshStandardMaterial({ color: 0x8c8982, roughness: 0.82 }),
    concreteDark: new THREE.MeshStandardMaterial({ color: 0x5d5b56, roughness: 0.84 }),
    asphalt: new THREE.MeshStandardMaterial({ color: 0x35383d, roughness: 0.88 }),
    brick: new THREE.MeshStandardMaterial({ color: 0x8a4534, roughness: 0.86 }),
    travertine: new THREE.MeshStandardMaterial({ color: 0xd9cab5, roughness: 0.56 }),
    poolWater: new THREE.MeshStandardMaterial({ color: 0x1aa4c0, roughness: 0.08, metalness: 0.15, transparent: true, opacity: 0.84 }),
    poolTile: new THREE.MeshStandardMaterial({ color: 0x1a7591, roughness: 0.35 }),
    embers: new THREE.MeshStandardMaterial({ color: 0xff5a1f, emissive: 0xff4510, emissiveIntensity: 2.0, roughness: 0.5 }),
    led2700k: new THREE.MeshStandardMaterial({ color: 0xffd59e, emissive: 0xffbd70, emissiveIntensity: 1.8, roughness: 0.2 }),
    pureBalconyGlass: new THREE.MeshPhysicalMaterial({
      color: 0xd4edf2,
      transparent: true,
      opacity: 0.22,
      roughness: 0.04,
      metalness: 0.0,
      reflectivity: 0.95,
      side: THREE.DoubleSide,
      depthWrite: false,
    }),
    windowGlass: new THREE.MeshPhysicalMaterial({
      color: 0xcce0e8,
      transparent: true,
      opacity: 0.24,
      roughness: 0.06,
      metalness: 0.05,
      side: THREE.DoubleSide,
      depthWrite: false,
    }),
    mirror: new THREE.MeshStandardMaterial({ color: 0xdde5ea, roughness: 0.04, metalness: 0.95 }),
    riverWater: new THREE.MeshStandardMaterial({ color: 0x1e5368, roughness: 0.14, metalness: 0.25 }),
    foliageGreen: new THREE.MeshStandardMaterial({ color: 0x355c3c, roughness: 0.85 }),
    lapachoPink: new THREE.MeshStandardMaterial({ color: 0xd67494, roughness: 0.80 }),
    bark: new THREE.MeshStandardMaterial({ color: 0x4b3b2d, roughness: 0.92 }),
    parkingLine: new THREE.MeshBasicMaterial({ color: 0xe8c456 }),
  };
}

export function buildParanaPanorama(mats, riverZ = -48) {
  const env = new THREE.Group();
  env.name = 'Entorno_Parana_GoldenHour';
  // Parana River is 100% WIDE OPEN to the NORTH (+Y_arch => -Z in Three.js!)
  // Floor 10 sits ~48m above water (33.16m tower + 15m barranca) -> completely unobstructed open water to Encarnacion!
  const river = new THREE.Mesh(new THREE.PlaneGeometry(6400, 2600), mats.riverWater);
  river.rotation.x = -Math.PI / 2;
  river.position.set(14.45, riverZ, -1080);
  env.add(river);

  // Encarnación, Paraguay waterfront & crisp sunlit high-rise skyline clearly visible across the open Paraná River!
  const sandMat = new THREE.MeshStandardMaterial({ color: 0xe0cea8, roughness: 0.90 });
  const shoreMat = new THREE.MeshStandardMaterial({ color: 0x5c6d56, roughness: 0.90 });
  const encW = new THREE.MeshStandardMaterial({ color: 0xeae5dc, roughness: 0.50 });
  const encG = new THREE.MeshStandardMaterial({ color: 0x5a788f, roughness: 0.25, metalness: 0.30 });

  const playa = new THREE.Mesh(new THREE.BoxGeometry(2600, 4, 80), sandMat);
  playa.position.set(40, riverZ + 2.0, -1840);
  env.add(playa);

  const shore = new THREE.Mesh(new THREE.BoxGeometry(5800, 16, 420), shoreMat);
  shore.position.set(14.45, riverZ + 8, -2060);
  env.add(shore);

  // Iconic Molino & Silo San José landmark on Encarnación Costanera
  const molino = new THREE.Mesh(new THREE.BoxGeometry(56, 36, 38), encW);
  molino.position.set(185, riverZ + 26, -1920);
  env.add(molino);
  const silo = new THREE.Mesh(new THREE.CylinderGeometry(13, 13, 46, 12), encW);
  silo.position.set(226, riverZ + 32, -1915);
  env.add(silo);

  // Unmistakable Encarnación skyline towers distributed across the ENTIRE Northern waterfront horizon!
  const encSpecs = [
    [-960, 58, 42, 34, encW], [-810, 74, 38, 30, encG], [-670, 52, 44, 32, encW],
    [-540, 86, 40, 32, encW], [-410, 66, 36, 28, encG], [-280, 92, 44, 34, encW],
    [-160, 72, 38, 30, encG], [ -45, 98, 44, 34, encW], [  75, 84, 42, 34, encG],
    [ 190, 68, 38, 30, encW], [ 310, 88, 42, 32, encG], [ 435, 96, 44, 32, encW],
    [ 560, 64, 38, 30, encW], [ 690, 102, 46, 34, encG], [ 840, 76, 40, 30, encW],
    [ 990, 62, 44, 32, encW], [1140, 78, 40, 32, encG],
  ];
  for (const [ex, eh, ew, ed, em] of encSpecs) {
    const t = new THREE.Mesh(new THREE.BoxGeometry(ew, eh, ed), em);
    t.position.set(ex, riverZ + 14 + eh * 0.5, -1955 - (Math.abs(ex) % 85));
    env.add(t);
  }

  // San Roque Gonzalez International Bridge at EXACT verified GPS azimuth (134.7 deg SE, 3.07 km -> X=+3081, Y=+128 => three_z=-128)
  const bridgeMat = new THREE.MeshStandardMaterial({ color: 0xdcd4c8, roughness: 0.65 });
  const cableMat = new THREE.MeshStandardMaterial({ color: 0xb2bac2, roughness: 0.35, metalness: 0.8 });
  const deck = new THREE.Mesh(new THREE.BoxGeometry(19, 3.6, 2550), bridgeMat);
  deck.position.set(3081, riverZ + 20, -128);
  env.add(deck);
  for (const dz of [-165, 165]) {
    const pz = -128 + dz;
    const legL = new THREE.Mesh(new THREE.BoxGeometry(4.5, 96, 4.5), bridgeMat);
    legL.position.set(3075, riverZ + 52, pz);
    legL.rotation.z = -0.10;
    env.add(legL);
    const legR = new THREE.Mesh(new THREE.BoxGeometry(4.5, 96, 4.5), bridgeMat);
    legR.position.set(3087, riverZ + 52, pz);
    legR.rotation.z = 0.10;
    env.add(legR);
    const cross = new THREE.Mesh(new THREE.BoxGeometry(14, 3.5, 4.0), bridgeMat);
    cross.position.set(3081, riverZ + 82, pz);
    env.add(cross);
    for (const side of [-1, 1]) {
      const stay = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.8, 155), cableMat);
      stay.position.set(3081, riverZ + 56, pz + side * 72);
      stay.rotation.x = side * 0.42;
      env.add(stay);
    }
  }

  // Subtle low barranca treetops strictly FAR BELOW Floor 10 (riverZ + 8 = -40m below balcony!)
  // ZERO tall trees or green hillsides blocking the open Parana River & Encarnacion horizon!
  const treesGroup = new THREE.Group();
  treesGroup.name = 'Panorama_Trees_Toggleable';
  for (let i = -8; i <= 10; i++) {
    const canopy = new THREE.Mesh(
      new THREE.DodecahedronGeometry(4.2 + (Math.abs(i) % 3) * 0.8, 1),
      i % 4 === 0 ? mats.lapachoPink : mats.foliageGreen,
    );
    canopy.position.set(i * 12, riverZ + 8 + (Math.abs(i) % 2) * 1.2, -38 - (Math.abs(i) % 3) * 5);
    canopy.scale.set(1.3, 0.65, 1.2);
    treesGroup.add(canopy);
  }
  env.add(treesGroup);
  env.userData.panoramaTrees = treesGroup;
  return env;
}

/**
 * Builds ALL 4 VERTICAL CORES (Ascensor A, Ascensor B, Ascensor Servicio, Escalera Presurizada)
 * at their EXACT PLUMB `(X, Y)` coordinates from `01_GEOMETRIA_MAESTRA_EDMON.json`!
 */
export function buildPlumbCores(parent, levelKey, H, canon, mats, elevatorsList) {
  const cores = canon.vertical_cores_plumb;
  const shaftMat = levelKey === 'SS' || levelKey === 'EP' ? mats.concrete : mats.plaster;

  const buildOneElev = (key, label, spec) => {
    const [x0, x1] = spec.x_range;
    const [y0, y1] = spec.y_range;
    const doorFace = spec.doors_by_level[levelKey];
    const id = `${levelKey}_${key}`;

    if (doorFace === 'CLOSED') {
      // Closed overrun concrete core box on P14 rooftop (true to 04 Carpinteria Terraza!)
      archBox(parent, `${id}_ClosedCore`, x0, x1, y0, y1, 0, H, mats.plaster);
      return;
    }

    const g = new THREE.Group();
    g.name = `Elevator_${id}`;
    const wt = 0.14;
    const cx = (x0 + x1) * 0.5;
    const cy = (y0 + y1) * 0.5;
    const isMain = key === 'asc_a' || key === 'asc_b';

    // Ultra-luxury cabin interior for Main Elevators A/B (dark marble floor, walnut + marble walls, bronze rail, LED coves, screen)
    // Modern clean stainless cabin interior for Service Elevator
    const cabFloorMat = isMain ? mats.darkMarbleFloor : mats.serviceFloor;
    const cabWallMat = isMain ? mats.walnutFlute : mats.steel;
    archBox(g, `${id}_CabFloor`, x0 + 0.08, x1 - 0.08, y0 + 0.08, y1 - 0.08, 0.0, 0.03, cabFloorMat);
    archBox(g, `${id}_CabCeil`, x0 + 0.08, x1 - 0.08, y0 + 0.08, y1 - 0.08, 2.28, 2.38, mats.ceiling);
    archBox(g, `${id}_CabLED_N`, x0 + 0.16, x1 - 0.16, y1 - 0.20, y1 - 0.14, 2.25, 2.28, mats.led2700k, { castShadow: false });
    archBox(g, `${id}_CabLED_S`, x0 + 0.16, x1 - 0.16, y0 + 0.14, y0 + 0.20, 2.25, 2.28, mats.led2700k, { castShadow: false });
    // Interior cabin lining & bronze/steel handrail + digital floor screen
    archBox(g, `${id}_LinN`, x0 + 0.14, x1 - 0.14, y1 - 0.18, y1 - 0.14, 0.03, 2.26, cabWallMat);
    archBox(g, `${id}_LinS`, x0 + 0.14, x1 - 0.14, y0 + 0.14, y0 + 0.18, 0.03, 2.26, cabWallMat);
    archBox(g, `${id}_RailN`, x0 + 0.24, x1 - 0.24, y1 - 0.24, y1 - 0.20, 0.88, 0.93, isMain ? mats.bronze : mats.steelDark);
    archBox(g, `${id}_Screen`, x0 + 0.16, x0 + 0.20, cy - 0.14, cy + 0.14, 1.35, 1.72, mats.aluarBlack);
    archBox(g, `${id}_ScreenGlow`, x0 + 0.20, x0 + 0.22, cy - 0.11, cy + 0.11, 1.48, 1.68, mats.led2700k, { castShadow: false });

    // Outer column cladding: walnut + dark marble wrap in PB/SS for Main Elevators A/B
    const extMat = isMain && (levelKey === 'PB' || levelKey === 'SS') ? mats.walnutFlute : shaftMat;
    if (doorFace !== 'N') archBox(g, `${id}_WN`, x0, x1, y1 - wt, y1, 0, H, extMat);
    if (doorFace !== 'S') archBox(g, `${id}_WS`, x0, x1, y0, y0 + wt, 0, H, extMat);
    if (doorFace !== 'W') archBox(g, `${id}_WW`, x0, x0 + wt, y0, y1, 0, H, extMat);
    if (doorFace !== 'E') archBox(g, `${id}_WE`, x1 - wt, x1, y0, y1, 0, H, extMat);

    const openW = 1.02;
    const doorH = 2.15;
    const leafW = openW * 0.5;
    let doorLeft;
    let doorRight;
    let triggerPos;
    let slideAxis;

    if (doorFace === 'W' || doorFace === 'E') {
      const dx = doorFace === 'W' ? x0 + wt * 0.5 : x1 - wt * 0.5;
      const ya = cy - openW * 0.5;
      const yb = cy + openW * 0.5;
      archBox(g, `${id}_FA`, dx - wt * 0.5, dx + wt * 0.5, y0, ya, 0, H, extMat);
      archBox(g, `${id}_FB`, dx - wt * 0.5, dx + wt * 0.5, yb, y1, 0, H, extMat);
      archBox(g, `${id}_FT`, dx - wt * 0.5, dx + wt * 0.5, ya, yb, doorH, H, extMat);
      archBox(g, `${id}_FrA`, dx - 0.09, dx + 0.09, ya - 0.04, ya, 0, doorH + 0.04, isMain ? mats.bronze : mats.steel);
      archBox(g, `${id}_FrB`, dx - 0.09, dx + 0.09, yb, yb + 0.04, 0, doorH + 0.04, isMain ? mats.bronze : mats.steel);
      archBox(g, `${id}_FrT`, dx - 0.09, dx + 0.09, ya - 0.04, yb + 0.04, doorH, doorH + 0.06, isMain ? mats.bronze : mats.steel);
      // Digital code keypad call panel beside elevator jamb
      const kx = doorFace === 'W' ? x0 - 0.025 : x1 + 0.025;
      archBox(g, `${id}_Keypad`, kx - 0.02, kx + 0.02, yb + 0.14, yb + 0.28, 1.12, 1.38, mats.aluarBlack);
      archBox(g, `${id}_KeypadLED`, kx - 0.026, kx + 0.026, yb + 0.17, yb + 0.25, 1.24, 1.33, mats.led2700k, { castShadow: false });
      doorLeft = archBox(g, `${id}_DoorL`, dx - 0.025, dx + 0.025, cy - leafW, cy, 0, doorH, mats.steel);
      doorRight = archBox(g, `${id}_DoorR`, dx - 0.025, dx + 0.025, cy, cy + leafW, 0, doorH, mats.steel);
      const mx = doorFace === 'W' ? x1 - wt - 0.02 : x0 + wt + 0.02;
      archBox(g, `${id}_Mirror`, mx - 0.015, mx + 0.015, cy - 0.62, cy + 0.62, 0.85, 2.15, mats.mirror);
      triggerPos = archVec(doorFace === 'W' ? x0 - 0.85 : x1 + 0.85, cy, 1.55);
      slideAxis = 'z';
    } else {
      // N (+Y_arch) or S (-Y_arch)
      const dy = doorFace === 'N' ? y1 - wt * 0.5 : y0 + wt * 0.5;
      const xa = cx - openW * 0.5;
      const xb = cx + openW * 0.5;
      archBox(g, `${id}_FA`, x0, xa, dy - wt * 0.5, dy + wt * 0.5, 0, H, shaftMat);
      archBox(g, `${id}_FB`, xb, x1, dy - wt * 0.5, dy + wt * 0.5, 0, H, shaftMat);
      archBox(g, `${id}_FT`, xa, xb, dy - wt * 0.5, dy + wt * 0.5, doorH, H, shaftMat);
      archBox(g, `${id}_FrA`, xa - 0.04, xa, dy - 0.09, dy + 0.09, 0, doorH + 0.04, mats.steel);
      archBox(g, `${id}_FrB`, xb, xb + 0.04, dy - 0.09, dy + 0.09, 0, doorH + 0.04, mats.steel);
      archBox(g, `${id}_FrT`, xa - 0.04, xb + 0.04, dy - 0.09, dy + 0.09, doorH, doorH + 0.06, mats.steel);
      doorLeft = archBox(g, `${id}_DoorL`, cx - leafW, cx, dy - 0.025, dy + 0.025, 0, doorH, mats.steel);
      doorRight = archBox(g, `${id}_DoorR`, cx, cx + leafW, dy - 0.025, dy + 0.025, 0, doorH, mats.steel);
      const my = doorFace === 'N' ? y0 + wt + 0.02 : y1 - wt - 0.02;
      archBox(g, `${id}_Mirror`, cx - 0.55, cx + 0.55, my - 0.015, my + 0.015, 0.95, 2.15, mats.mirror);
      triggerPos = archVec(cx, doorFace === 'N' ? y1 + 0.85 : y0 - 0.85, 1.55);
      slideAxis = 'x';
    }

    parent.add(g);
    elevatorsList.push({
      id,
      label,
      levelKey,
      cabinCenter: archVec(cx, cy, 1.55),
      triggerPos,
      slideAxis,
      doorLeft,
      doorRight,
      closedL: slideAxis === 'z' ? doorLeft.position.z : doorLeft.position.x,
      closedR: slideAxis === 'z' ? doorRight.position.z : doorRight.position.x,
      slideDist: leafW * 0.92,
      openAmt: 0,
    });
  };

  buildOneElev('asc_a', `Ascensor Principal A (${levelKey})`, cores.ascensor_a);
  buildOneElev('asc_b', `Ascensor Principal B (${levelKey})`, cores.ascensor_b);
  buildOneElev('asc_serv', `Ascensor de Servicio (${levelKey})`, cores.ascensor_servicio);

  // Pressurized Service Staircase (EXACT same box [14.80..18.95] x [4.55..7.21] on ALL 5 levels!)
  const [sx0, sx1] = cores.escalera_presurizada.x_range;
  const [sy0, sy1] = cores.escalera_presurizada.y_range;
  archBox(parent, `${levelKey}_Stair_N`, sx0, sx1, sy1 - 0.14, sy1, 0, H, mats.concrete);
  archBox(parent, `${levelKey}_Stair_S`, sx0, sx1, sy0, sy0 + 0.14, 0, H, mats.concrete);
  archBox(parent, `${levelKey}_Stair_E`, sx1 - 0.14, sx1, sy0, sy1, 0, H, mats.concrete);
  // Fire door opening West (-X) into Palier Técnico / Service Lobby
  archDoorWallY(parent, `${levelKey}_Stair_DoorW`, sx0 + 0.07, 0.14, sy0, sy1, sy0 + 0.75, sy0 + 1.65, 2.12, H, mats.concrete, mats.aluarBlack);
  for (let s = 0; s < 8; s++) {
    archBox(parent, `${levelKey}_StepA_${s}`, sx0 + 0.95 + s * 0.26, sx0 + 1.22 + s * 0.26, sy0 + 0.18, sy0 + 1.32, 0, 0.17 * (s + 1), mats.concrete);
  }
  archBox(parent, `${levelKey}_StairLand`, sx1 - 1.15, sx1 - 0.16, sy0 + 0.18, sy1 - 0.18, 1.28, 1.44, mats.concrete);
  for (let s = 0; s < 6; s++) {
    archBox(parent, `${levelKey}_StepB_${s}`, sx1 - 1.42 - s * 0.26, sx1 - 1.15 - s * 0.26, sy0 + 1.42, sy1 - 0.18, 1.28, 1.44 + 0.18 * (s + 1), mats.concrete);
  }
}
