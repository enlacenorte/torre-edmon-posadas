import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { TransformControls } from 'three/addons/controls/TransformControls.js';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { buildFloor10FullScene } from '/static/floor10_full_builder.js';
import {
  buildEntrepisoScene,
  buildPlantaBajaScene,
  buildRooftopP14Scene,
  buildSubsueloScene,
} from '/static/building_levels_builder.js';

const $ = (id) => document.getElementById(id);

// --- Core State ---
const state = {
  sceneMode: 'interior_10a', // 'interior_10a' (P10 full) | 'planta_baja' | 'subsuelo' | 'rooftop_p14' | 'exterior_v107'
  cameraMode: 'human',       // 'human' | 'drone'
  toolMode: 'nav',           // 'nav' | 'edit' | 'pin'
  eyeHeight: 1.55,
  moveSpeed: 3.5,
  lensMm: 19,
  yaw: 0,
  pitch: 0,
  keys: new Set(),
  dragging: false,
  lastPointer: { x: 0, y: 0 },
  presets: [],
  humanBounds: null,
  editableMap: new Map(),
  elevators: [],
  activeElevator: null,
  activeCeilingGroup: null,
  dollhouseActive: false,
  dollhouseTarget: new THREE.Vector3(14.45, 0.8, -8.5),
  panDragging: false,
  selectedObj: null,
  hiddenIds: new Set(),
  pins: [],
  keyframes: [],
  recording: false,
  mediaRecorder: null,
  recordedChunks: [],
  recStartMs: 0,
  gimbalPlaying: false,
  gallery: { captures: [], videos_3d: [], drafts_ai: [], approved: [], refs_v107: [] },
  maskTargetRelPath: null,
  pendingConfirmFn: null,
};

// --- Toast Notification ---
let toastTimer = null;
function showToast(msg, ms = 3200) {
  const el = $('status-toast');
  el.textContent = msg;
  el.classList.add('visible');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('visible'), ms);
}

// --- Three.js Renderer & Scene ---
const canvas = $('three-canvas');
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  preserveDrawingBuffer: true,
  powerPreference: 'high-performance',
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xcfdbe6);
scene.fog = new THREE.FogExp2(0xdfd6c9, 0.00055);

const camera = new THREE.PerspectiveCamera(56, 16 / 9, 0.08, 9500);
const gltfLoader = new GLTFLoader();

// TransformControls for on-the-fly furniture editing
const transformControls = new TransformControls(camera, renderer.domElement);
transformControls.addEventListener('dragging-changed', (ev) => {
  if (ev.value) state.dragging = false;
});
scene.add(transformControls.getHelper());

// Lighting rig (Golden Hour Posadas)
const hemiLight = new THREE.HemisphereLight(0xffe9cf, 0x625a52, 0.95);
scene.add(hemiLight);

const sunLight = new THREE.DirectionalLight(0xffcf99, 2.2);
sunLight.position.set(-28, 32, -22);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(1024, 1024);
sunLight.shadow.camera.near = 2;
sunLight.shadow.camera.far = 140;
sunLight.shadow.camera.left = -22;
sunLight.shadow.camera.right = 22;
sunLight.shadow.camera.top = 22;
sunLight.shadow.camera.bottom = -22;
sunLight.shadow.bias = -0.0006;
scene.add(sunLight);

const interiorFill = new THREE.PointLight(0xffe2be, 1.45, 32, 1.2);
interiorFill.position.set(8.0, 2.55, 2.8);
scene.add(interiorFill);

const bedroomFill = new THREE.PointLight(0xffe6c8, 1.35, 32, 1.2);
bedroomFill.position.set(21.0, 2.55, 5.5);
scene.add(bedroomFill);

const rearFill = new THREE.PointLight(0xffe9d2, 1.15, 30, 1.2);
rearFill.position.set(14.45, 2.55, 11.2);
scene.add(rearFill);

// Golden Hour sky dome
function buildSkyDome() {
  const geo = new THREE.SphereGeometry(7200, 24, 16);
  const c = document.createElement('canvas');
  c.width = 64;
  c.height = 256;
  const ctx = c.getContext('2d');
  const grad = ctx.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0.0, '#4f76a8');
  grad.addColorStop(0.36, '#87a8cb');
  grad.addColorStop(0.50, '#f2cfa5');
  grad.addColorStop(0.56, '#f4b578');
  grad.addColorStop(0.65, '#9ea8b0');
  grad.addColorStop(1.0, '#495a66');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 64, 256);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, side: THREE.BackSide, fog: false }));
}
scene.add(buildSkyDome());

// Scene Containers
const activeContentGroup = new THREE.Group();
scene.add(activeContentGroup);

const pinsGroup = new THREE.Group();
scene.add(pinsGroup);

let canonMaster = null;
let cachedFloor10 = null;
let cachedPB = null;
let cachedEP = null;
let cachedSS = null;
let cachedP14 = null;
let cachedExterior = null;
let exteriorMeta = null;

// --- Resize Handling ---
function resizeViewport() {
  const stage = canvas.parentElement;
  const w = Math.max(320, stage.clientWidth);
  const h = Math.max(240, stage.clientHeight);
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  updateCameraLens();
}
window.addEventListener('resize', resizeViewport);

function updateCameraLens() {
  // Full-frame 36mm horizontal -> vertical FOV
  const sensorH = 24.0;
  const vFovRad = 2 * Math.atan(sensorH / (2 * state.lensMm));
  camera.fov = THREE.MathUtils.radToDeg(vFovRad);
  camera.updateProjectionMatrix();
  $('tel-lens').textContent = `${state.lensMm}mm`;
  $('lbl-lens-mm').textContent = `${state.lensMm} mm`;
}

// --- Camera Pose Helpers ---
function setCameraPose(posArr, targetArr, fovOrMm = null) {
  camera.position.set(posArr[0], posArr[1], posArr[2]);
  const tgt = new THREE.Vector3(targetArr[0], targetArr[1], targetArr[2]);
  const dir = tgt.clone().sub(camera.position).normalize();
  state.yaw = Math.atan2(-dir.x, -dir.z);
  state.pitch = Math.asin(THREE.MathUtils.clamp(dir.y, -0.95, 0.95));
  applyYawPitch();
  if (fovOrMm) {
    state.lensMm = Math.round(THREE.MathUtils.clamp(fovOrMm < 15 ? 24 : fovOrMm > 50 ? 24 : fovOrMm, 18, 50));
    $('slider-lens').value = String(state.lensMm);
    updateCameraLens();
  }
}

function applyYawPitch() {
  const euler = new THREE.Euler(state.pitch, state.yaw, 0, 'YXZ');
  camera.quaternion.setFromEuler(euler);
}

function getCameraTargetPoint(dist = 8.0) {
  const fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
  return camera.position.clone().addScaledVector(fwd, dist);
}

// --- Load Scenes (SS / PB / EP / P10 Full / P14 / Exterior V107) driven by /api/canon ---
async function switchScene(mode, arrivalPresetId = null) {
  state.sceneMode = mode;
  $('btn-lvl-ss').classList.toggle('active', mode === 'subsuelo');
  $('btn-lvl-pb').classList.toggle('active', mode === 'planta_baja');
  $('btn-lvl-ep').classList.toggle('active', mode === 'entrepiso');
  $('btn-lvl-p10').classList.toggle('active', mode === 'interior_10a');
  $('btn-lvl-p14').classList.toggle('active', mode === 'rooftop_p14');
  $('btn-lvl-ext').classList.toggle('active', mode === 'exterior_v107');

  transformControls.detach();
  state.selectedObj = null;
  state.activeElevator = null;
  $('elevator-hud').classList.remove('visible');
  $('selected-obj-box').textContent = 'Ningún objeto seleccionado';
  activeContentGroup.clear();
  clearPinsVisual();
  state.keyframes = [];
  renderKeyframesUI();

  const banner = $('loading-banner');
  banner.classList.remove('hidden');

  if (!canonMaster) {
    canonMaster = await fetch('/api/canon').then((r) => r.json());
  }

  let bundle = null;
  if (mode === 'interior_10a') {
    $('loading-text').textContent = 'Cargando Piso 10 Armonizado V108 (10A + 10B + Servicio)...';
    if (!cachedFloor10) cachedFloor10 = await buildFloor10FullScene(gltfLoader, canonMaster);
    bundle = cachedFloor10;
  } else if (mode === 'planta_baja') {
    $('loading-text').textContent = 'Cargando Planta Baja 2B (Calle 414 + 3 Portones + Hall 5.23m + 17 Coch.)...';
    if (!cachedPB) cachedPB = buildPlantaBajaScene(canonMaster);
    bundle = cachedPB;
  } else if (mode === 'entrepiso') {
    $('loading-text').textContent = 'Cargando Entrepiso 3B (+2.80 · 16 Cocheras + Rampa Portón #1)...';
    if (!cachedEP) cachedEP = buildEntrepisoScene(canonMaster);
    bundle = cachedEP;
  } else if (mode === 'subsuelo') {
    $('loading-text').textContent = 'Cargando Subsuelo 1B (-2.80 · 22 Cocheras + Hall 20m² a plomo)...';
    if (!cachedSS) cachedSS = buildSubsueloScene(canonMaster);
    bundle = cachedSS;
  } else if (mode === 'rooftop_p14') {
    $('loading-text').textContent = 'Cargando Terraza P14 V109 (Pileta 3,50×9,00 + Soláriums + Salón/Gym + Quincho)...';
    if (!cachedP14) cachedP14 = buildRooftopP14Scene(canonMaster);
    bundle = cachedP14;
  }

  if (bundle) {
    activeContentGroup.add(bundle.root);
    state.editableMap = bundle.editableMap || new Map();
    state.presets = bundle.presets || [];
    state.humanBounds = bundle.humanBounds || null;
    state.elevators = bundle.elevators || [];
    state.swingDoors = bundle.swingDoors || [];
    state.activeCeilingGroup = bundle.ceilingGroup || null;
    interiorFill.visible = true;
    bedroomFill.visible = true;
    rearFill.visible = true;
    scene.fog.density = mode === 'subsuelo' ? 0.0001 : 0.00008;
    setCeilingVisible(true);
    setCameraMode('human');
    state.moveSpeed = 4.0;
    $('slider-speed').value = '4';
    $('lbl-speed').textContent = '4.0 m/s';
    $('btn-toggle-ceiling').style.display = state.activeCeilingGroup ? 'inline-flex' : 'none';
    $('btn-dollhouse').style.display = state.activeCeilingGroup ? 'inline-flex' : 'none';
    $('btn-dollhouse').classList.remove('active');

    let startP = arrivalPresetId ? state.presets.find((p) => p.id === arrivalPresetId) : null;
    if (!startP) startP = mode === 'interior_10a' ? (state.presets[1] || state.presets[0]) : state.presets[0];
    if (startP) {
      setCameraPose(startP.pos, startP.target, startP.lens || 19);
      $('inp-room-tag').value = startP.id;
    }
  } else {
    $('loading-text').textContent = 'Cargando Exterior Torre Edmon V109 (Croquis 14/12 + Encarnación NE + Puente 134,7° SE)...';
    if (!cachedExterior) {
      const [gltf, metaResp] = await Promise.all([
        gltfLoader.loadAsync(`/assets/exterior_v109.glb?v=${Date.now()}`),
        fetch(`/assets/exterior_meta.json?v=${Date.now()}`).then((r) => r.json()),
      ]);
      cachedExterior = gltf.scene;
      exteriorMeta = metaResp;
      cachedExterior.traverse((o) => {
        if (o.isMesh) {
          o.userData = { canonLocked: true, editable: false, label: o.name };
        }
      });
    }
    activeContentGroup.add(cachedExterior);
    state.editableMap = new Map();
    state.humanBounds = null;
    state.elevators = [];
    state.swingDoors = [];
    state.activeCeilingGroup = null;
    interiorFill.visible = false;
    bedroomFill.visible = false;
    rearFill.visible = false;
    $('btn-toggle-ceiling').style.display = 'none';
    $('btn-dollhouse').style.display = 'none';
    $('btn-dollhouse').classList.remove('active');
    scene.fog.density = 0.00008;
    setCameraMode('drone');
    state.moveSpeed = 16.0;
    $('slider-speed').value = '16';
    $('lbl-speed').textContent = '16.0 m/s';

    const cams = (exteriorMeta && exteriorMeta.cameras_gltf) || [];
    const preferred = [
      'CAM_V109_Aerea_Puente_SE',
      'CAM_V109_Fachada_Norte_Dron',
      'CAM_V109_Terraza_Pileta_3x9',
      'CAM_V109_Peatonal_Costanera',
      'CAM_V109_Acceso_Calle_414',
      'CAM_V109_Balcon_P10_Encarnacion',
      'CAM_V109_Balcon_P10_Puente_SE',
    ];
    state.presets = [];
    for (const cname of preferred) {
      const found = cams.find((c) => c.name === cname);
      if (found) {
        state.presets.push({
          id: found.name,
          label: found.name.replace(/^CAM_V109_/, '').replace(/_/g, ' ').slice(0, 22),
          pos: found.pos,
          target: found.target,
          lens: found.lens_mm || 24,
        });
      }
    }
    // Dedicated V108.5 territorial & barranca-height presets
    state.presets.push(
      { id: 'ext_barranca_costanera', label: 'Barranca + Costanera', pos: [-22.0, 5.2, -130.0], target: [14.5, 29.0, -14.0], lens: 28 },
      { id: 'ext_aerea_cercana', label: 'Aérea 3/4 Barranca', pos: [108.0, 74.0, -124.0], target: [22.0, 28.0, -8.0], lens: 25 },
      { id: 'ext_rocha_chalet', label: 'Calle Rocha + Chalet', pos: [48.5, 34.5, -49.0], target: [16.0, 17.5, -24.0], lens: 24 },
      { id: 'ext_parque_leg', label: 'Parque + Legislatura', pos: [148.0, 62.0, 48.0], target: [84.0, 18.0, 145.0], lens: 24 },
      { id: 'ext_skyline_enc', label: 'Skyline Encarnación', pos: [14.5, 58.0, -18.0], target: [180.0, 26.0, -2800.0], lens: 32 },
    );
    if (state.presets.length === 0) {
      state.presets.push({ id: 'ext_front', label: 'Fachada NE', pos: [-26, 22, -95], target: [14, 24, -10], lens: 24 });
    }
    setCameraPose(state.presets[0].pos, state.presets[0].target, state.presets[0].lens || 24);
    $('inp-room-tag').value = state.presets[0].id.toLowerCase();
  }

  renderPresetButtons();
  await loadSavedEdits(mode);
  banner.classList.add('hidden');
}

function setCameraMode(mode) {
  state.cameraMode = mode;
  $('btn-mode-human').classList.toggle('active', mode === 'human');
  $('btn-mode-drone').classList.toggle('active', mode === 'drone');
  $('tel-mode').textContent = mode === 'human' ? `Humano (${state.eyeHeight.toFixed(2)}m)` : 'Dron Libre 6-DoF';
  if (mode === 'human' && state.sceneMode === 'interior_10a') {
    camera.position.y = state.eyeHeight;
  }
}

function setToolMode(tool) {
  state.toolMode = tool;
  $('btn-tool-nav').classList.toggle('active', tool === 'nav');
  $('btn-tool-edit').classList.toggle('active', tool === 'edit');
  $('btn-tool-pin').classList.toggle('active', tool === 'pin');
  if (tool !== 'edit') {
    transformControls.detach();
  }
  canvas.style.cursor = tool === 'pin' ? 'crosshair' : tool === 'edit' ? 'pointer' : 'grab';
}

function setCeilingVisible(show) {
  if (state.activeCeilingGroup) {
    state.activeCeilingGroup.visible = show;
  }
  state.dollhouseActive = !show && Boolean(state.activeCeilingGroup);
  // Hide foreground panorama trees in Dollhouse view so the floor plan stays 100% clean!
  activeContentGroup.traverse((o) => {
    if (o.name === 'Panorama_Trees_Toggleable') {
      o.visible = show;
    }
  });
  const btn = $('btn-toggle-ceiling');
  if (btn) {
    btn.textContent = show ? 'Techo: ON' : 'Techo: OFF (Maqueta)';
    btn.classList.toggle('active', !show);
  }
  const dhBtn = $('btn-dollhouse');
  if (dhBtn) {
    dhBtn.classList.toggle('active', !show);
  }
}

function syncYawPitchFromLookAt(targetVec) {
  camera.lookAt(targetVec);
  const euler = new THREE.Euler().setFromQuaternion(camera.quaternion, 'YXZ');
  state.yaw = euler.y;
  state.pitch = THREE.MathUtils.clamp(euler.x, -1.45, 1.45);
}

function toggleDollhouseView() {
  if (!state.activeCeilingGroup) return;
  const entering = state.activeCeilingGroup.visible;
  if (entering) {
    setCeilingVisible(false);
    setCameraMode('drone');
    const dhPreset = state.presets.find((p) => p.dollhouse);
    if (dhPreset) {
      state.dollhouseTarget.set(dhPreset.target[0], dhPreset.target[1], dhPreset.target[2]);
      setCameraPose(dhPreset.pos, dhPreset.target, dhPreset.lens || 26);
      $('inp-room-tag').value = dhPreset.id;
    } else {
      state.dollhouseTarget.set(14.45, 0.5, -8.5);
      setCameraPose([14.45, 25.5, 9.5], [14.45, 0.5, -8.5], 26);
    }
    showToast('Casa de Muñecas: Izq. orbita 360° · Der. desplaza · Rueda zoom · WASD/Q/E flyby');
  } else {
    setCeilingVisible(true);
    setCameraMode('human');
    const walkPreset = state.presets.find((p) => !p.dollhouse) || state.presets[0];
    if (walkPreset) {
      setCameraPose(walkPreset.pos, walkPreset.target, walkPreset.lens || 19);
      $('inp-room-tag').value = walkPreset.id;
    }
    showToast('Regresaste a vista Humano (1.55 m)');
  }
}

function renderPresetButtons() {
  const bar = $('preset-bar');
  bar.innerHTML = '';
  for (const p of state.presets) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'hud-chip';
    btn.textContent = p.label;
    btn.addEventListener('click', () => {
      if (state.activeCeilingGroup) {
        if (p.dollhouse) {
          state.dollhouseTarget.set(p.target[0], p.target[1], p.target[2]);
          setCeilingVisible(false);
          setCameraMode('drone');
        } else {
          setCeilingVisible(true);
          setCameraMode('human');
        }
      }
      setCameraPose(p.pos, p.target, p.lens || 19);
      $('inp-room-tag').value = p.id;
    });
    bar.appendChild(btn);
  }
}

// --- Raycasting for On-the-Fly Editing & 3D Error Pins ---
const raycaster = new THREE.Raycaster();
function pick3D(clientX, clientY) {
  const rect = canvas.getBoundingClientRect();
  const ndc = new THREE.Vector2(
    ((clientX - rect.left) / rect.width) * 2 - 1,
    -((clientY - rect.top) / rect.height) * 2 + 1,
  );
  raycaster.setFromCamera(ndc, camera);
  return raycaster.intersectObjects(activeContentGroup.children, true);
}

function addPinVisual(pin, idx) {
  const g = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ color: 0xd98a2b, emissive: 0x8a4c0a, emissiveIntensity: 0.7 });
  const sphere = new THREE.Mesh(new THREE.SphereGeometry(0.11, 14, 14), mat);
  sphere.position.set(pin.pos[0], pin.pos[1] + 0.14, pin.pos[2]);
  g.add(sphere);
  g.userData.pinIndex = idx;
  pinsGroup.add(g);
}

function clearPinsVisual() {
  pinsGroup.clear();
}

function rebuildPins() {
  clearPinsVisual();
  state.pins.forEach((p, i) => addPinVisual(p, i));
  const list = $('pins-list');
  if (state.pins.length === 0) {
    list.innerHTML = '<p class="help-hint">Sin pins marcados todavía.</p>';
    return;
  }
  list.innerHTML = '';
  state.pins.forEach((p, i) => {
    const row = document.createElement('div');
    row.className = 'pin-row';
    row.innerHTML = `
      <div>
        <strong>#${i + 1}</strong> ${escapeHtml(p.note)}
        <div style="font-family:var(--font-mono);font-size:10px;color:var(--text-muted);">(${p.pos.map((n) => n.toFixed(2)).join(', ')})</div>
      </div>
      <div style="display:flex;gap:4px;">
        <button class="mini-btn" data-act="go" type="button">Ir</button>
        <button class="mini-btn" data-act="del" type="button">×</button>
      </div>`;
    row.querySelector('[data-act="go"]').addEventListener('click', () => {
      if (p.camPos) setCameraPose(p.camPos, p.pos);
    });
    row.querySelector('[data-act="del"]').addEventListener('click', () => {
      state.pins.splice(i, 1);
      rebuildPins();
      saveEdits();
    });
    list.appendChild(row);
  });
}

// --- Pointer & Keyboard Interaction ---
let pointerDownPos = { x: 0, y: 0 };

canvas.addEventListener('contextmenu', (e) => {
  if (state.dollhouseActive) e.preventDefault();
});

canvas.addEventListener('pointerdown', (e) => {
  pointerDownPos = { x: e.clientX, y: e.clientY };
  if (e.button === 2 && state.dollhouseActive) {
    state.panDragging = true;
    state.lastPointer = { x: e.clientX, y: e.clientY };
    return;
  }
  if (e.button !== 0) return;
  if (state.toolMode === 'nav' || e.altKey) {
    if (state.dollhouseActive && e.shiftKey) {
      state.panDragging = true;
    } else {
      state.dragging = true;
    }
    state.lastPointer = { x: e.clientX, y: e.clientY };
  }
});

window.addEventListener('pointermove', (e) => {
  if (!state.dragging && !state.panDragging) return;
  const dx = e.clientX - state.lastPointer.x;
  const dy = e.clientY - state.lastPointer.y;
  state.lastPointer = { x: e.clientX, y: e.clientY };

  if (state.dollhouseActive && state.panDragging) {
    // Smooth horizontal pan across floor plan in Dollhouse mode
    const dist = Math.max(4, camera.position.distanceTo(state.dollhouseTarget));
    const scale = dist * 0.0018;
    const right = new THREE.Vector3(1, 0, 0).applyQuaternion(camera.quaternion);
    right.y = 0; right.normalize();
    const fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
    fwd.y = 0; fwd.normalize();
    const delta = new THREE.Vector3()
      .addScaledVector(right, -dx * scale)
      .addScaledVector(fwd, dy * scale);
    camera.position.add(delta);
    state.dollhouseTarget.add(delta);
    return;
  }

  if (state.dollhouseActive && state.dragging) {
    // Smooth 360° spherical orbit around dollhouseTarget (Matterport/Sketchfab style!)
    const offset = camera.position.clone().sub(state.dollhouseTarget);
    const sph = new THREE.Spherical().setFromVector3(offset);
    sph.theta -= dx * 0.0065;
    sph.phi = THREE.MathUtils.clamp(sph.phi - dy * 0.0055, 0.14, Math.PI * 0.46);
    offset.setFromSpherical(sph);
    camera.position.copy(state.dollhouseTarget).add(offset);
    syncYawPitchFromLookAt(state.dollhouseTarget);
    return;
  }

  const sensitivity = 0.0032;
  state.yaw -= dx * sensitivity;
  state.pitch = THREE.MathUtils.clamp(state.pitch - dy * sensitivity, -1.35, 1.35);
  applyYawPitch();
});

window.addEventListener('pointerup', (e) => {
  const moved = Math.hypot(e.clientX - pointerDownPos.x, e.clientY - pointerDownPos.y);
  state.dragging = false;
  state.panDragging = false;
  if (e.button !== 0 || moved > 5 || e.target !== canvas) return;

  if (state.toolMode === 'edit') {
    const hits = pick3D(e.clientX, e.clientY);
    if (!hits.length) {
      transformControls.detach();
      state.selectedObj = null;
      $('selected-obj-box').textContent = 'Ningún objeto seleccionado';
      return;
    }
    const hitObj = hits[0].object;
    if (hitObj.userData && hitObj.userData.editable && state.editableMap.has(hitObj.userData.editId)) {
      const targetRoot = state.editableMap.get(hitObj.userData.editId);
      state.selectedObj = targetRoot;
      transformControls.attach(targetRoot);
      $('selected-obj-box').innerHTML = `<strong>${escapeHtml(targetRoot.userData.label)}</strong><small>Editable · G mover · R rotar · S escalar · Del ocultar</small>`;
      $('tel-selection').textContent = `Editando: ${targetRoot.userData.label}`;
    } else {
      transformControls.detach();
      state.selectedObj = null;
      $('selected-obj-box').innerHTML = `<strong>${escapeHtml(hitObj.name || 'Estructura')}</strong><small>Candado P0 protegido (no borrable)</small>`;
      showToast('Elemento protegido por Candado P0 del canon');
    }
  } else if (state.toolMode === 'pin') {
    const hits = pick3D(e.clientX, e.clientY);
    if (!hits.length) return;
    const pt = hits[0].point;
    const note = window.prompt('Descripción del error o ajuste a realizar en este punto:');
    if (!note || !note.trim()) return;
    state.pins.push({
      note: note.trim(),
      pos: [Number(pt.x.toFixed(2)), Number(pt.y.toFixed(2)), Number(pt.z.toFixed(2))],
      camPos: [Number(camera.position.x.toFixed(2)), Number(camera.position.y.toFixed(2)), Number(camera.position.z.toFixed(2))],
    });
    rebuildPins();
    saveEdits();
    showToast(window.__EDMON_STATIC_WEB__
      ? 'Pin 3D guardado en este navegador (usá Exportar Correcciones o Copiar Notas)'
      : 'Pin 3D guardado en 05_Correcciones_JSON');
  }
});

canvas.addEventListener('wheel', (e) => {
  e.preventDefault();
  if (state.dollhouseActive) {
    const offset = camera.position.clone().sub(state.dollhouseTarget);
    const dist = offset.length();
    const factor = e.deltaY < 0 ? 0.88 : 1.14;
    const nextDist = THREE.MathUtils.clamp(dist * factor, 4.0, 68.0);
    offset.setLength(nextDist);
    camera.position.copy(state.dollhouseTarget).add(offset);
    syncYawPitchFromLookAt(state.dollhouseTarget);
    return;
  }
  const fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
  if (state.cameraMode === 'human') fwd.y = 0;
  fwd.normalize();
  const step = (e.deltaY < 0 ? 1 : -1) * (state.sceneMode === 'exterior_v107' ? 3.5 : 0.45);
  camera.position.addScaledVector(fwd, step);
  clampHumanBounds();
}, { passive: false });

window.addEventListener('keydown', (e) => {
  const tag = (e.target && e.target.tagName) || '';
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
  const k = e.key.toLowerCase();
  state.keys.add(k);

  if (k === 'h') setCameraMode('human');
  if (k === 'm') toggleDollhouseView();
  else if (k === 'f') setCameraMode('drone');
  else if (k === 'p') capturePhoto();
  else if (k === 'r' && !state.selectedObj) toggleLiveRecording();
  else if (k === 'k') addKeyframe();
  else if (k === 'g' && state.selectedObj) transformControls.setMode('translate');
  else if (k === 'r' && state.selectedObj) transformControls.setMode('rotate');
  else if (k === 's' && state.selectedObj && state.toolMode === 'edit') transformControls.setMode('scale');
  else if (k === 'delete' && state.selectedObj) hideSelectedObject();
});

window.addEventListener('keyup', (e) => {
  state.keys.delete(e.key.toLowerCase());
});

function clampHumanBounds() {
  if (state.cameraMode !== 'human' || !state.humanBounds) return;
  const b = state.humanBounds;
  camera.position.x = THREE.MathUtils.clamp(camera.position.x, b.minX, b.maxX);
  camera.position.z = THREE.MathUtils.clamp(camera.position.z, b.minZ, b.maxZ);
  camera.position.y = state.eyeHeight;
}

// --- Edit Persistence & GLB Export ---
function hideSelectedObject() {
  if (!state.selectedObj) return;
  const id = state.selectedObj.userData.editId;
  state.selectedObj.visible = false;
  state.hiddenIds.add(id);
  transformControls.detach();
  state.selectedObj = null;
  $('selected-obj-box').textContent = `Ocultado: ${id}`;
  saveEdits();
}

async function saveEdits() {
  const transforms = {};
  for (const [id, obj] of state.editableMap.entries()) {
    transforms[id] = {
      pos: obj.position.toArray().map((n) => Number(n.toFixed(3))),
      rot: [obj.rotation.x, obj.rotation.y, obj.rotation.z].map((n) => Number(n.toFixed(4))),
      scale: obj.scale.toArray().map((n) => Number(n.toFixed(3))),
    };
  }
  await fetch('/api/edits', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      scene_mode: state.sceneMode,
      transforms,
      hidden: Array.from(state.hiddenIds),
      pins: state.pins,
    }),
  });
}

async function loadSavedEdits(mode) {
  try {
    const data = await fetch(`/api/edits/${mode}`).then((r) => r.json());
    state.hiddenIds = new Set(data.hidden || []);
    for (const [id, tr] of Object.entries(data.transforms || {})) {
      const obj = state.editableMap.get(id);
      if (!obj) continue;
      if (tr.pos) obj.position.fromArray(tr.pos);
      if (tr.rot) obj.rotation.set(tr.rot[0], tr.rot[1], tr.rot[2]);
      if (tr.scale) obj.scale.fromArray(tr.scale);
      obj.visible = !state.hiddenIds.has(id);
    }
    state.pins = data.pins || [];
    rebuildPins();
  } catch (err) {
    console.warn('No se pudieron cargar ediciones previas:', err);
  }
}

function collectAllCorrections() {
  const levels = ['subsuelo', 'planta_baja', 'entrepiso', 'interior_10a', 'rooftop_p14', 'exterior_v107'];
  const byLevel = {};
  for (const lvl of levels) {
    try {
      const raw = localStorage.getItem(`edmon_3d_edits_${lvl}`);
      if (raw) byLevel[lvl] = JSON.parse(raw);
    } catch (_) {}
  }
  const liveTransforms = {};
  for (const [id, obj] of state.editableMap.entries()) {
    liveTransforms[id] = {
      pos: obj.position.toArray().map((n) => Number(n.toFixed(3))),
      rot: [obj.rotation.x, obj.rotation.y, obj.rotation.z].map((n) => Number(n.toFixed(4))),
      scale: obj.scale.toArray().map((n) => Number(n.toFixed(3))),
    };
  }
  byLevel[state.sceneMode] = {
    scene_mode: state.sceneMode,
    transforms: liveTransforms,
    hidden: Array.from(state.hiddenIds),
    pins: state.pins,
  };
  const totalPins = Object.values(byLevel).reduce((acc, v) => acc + ((v && v.pins && v.pins.length) || 0), 0);
  const totalHidden = Object.values(byLevel).reduce((acc, v) => acc + ((v && v.hidden && v.hidden.length) || 0), 0);
  return {
    schema: 'torre_edmon_correcciones_v109/1.0',
    exported_at: new Date().toISOString(),
    active_scene: state.sceneMode,
    total_pins: totalPins,
    total_hidden: totalHidden,
    levels: byLevel,
  };
}

function formatCorrectionsText(bundle) {
  const lines = [`TORRE EDMON V109 — CORRECCIONES 3D (${bundle.exported_at})`, `Total pins: ${bundle.total_pins} | Ocultos: ${bundle.total_hidden}`, ''];
  for (const [lvl, data] of Object.entries(bundle.levels)) {
    const pins = (data && data.pins) || [];
    const hidden = (data && data.hidden) || [];
    if (!pins.length && !hidden.length) continue;
    lines.push(`[NIVEL: ${lvl}]`);
    pins.forEach((p, idx) => {
      lines.push(`  Pin #${idx + 1}: ${p.note} | pos=(${(p.pos || []).join(', ')}) | cam=(${(p.camPos || []).join(', ')})`);
    });
    if (hidden.length) lines.push(`  Ocultos: ${hidden.join(', ')}`);
    lines.push('');
  }
  if (bundle.total_pins === 0 && bundle.total_hidden === 0) {
    lines.push('(Sin pins ni objetos ocultos guardados en este navegador todavía.)');
  }
  return lines.join('\n');
}

function exportCorrectionsJSON() {
  const bundle = collectAllCorrections();
  const blob = new Blob([JSON.stringify(bundle, null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `Torre_Edmon_Correcciones_${Date.now()}.json`;
  a.click();
  showToast(`Exportadas correcciones (.json): ${bundle.total_pins} pins, ${bundle.total_hidden} ocultos`);
}

async function copyCorrectionsText() {
  const bundle = collectAllCorrections();
  const txt = formatCorrectionsText(bundle);
  try {
    await navigator.clipboard.writeText(txt);
    showToast(`Copiado al portapapeles (${bundle.total_pins} pins). Pegalo directo en el chat o mail.`, 5000);
  } catch (_) {
    window.prompt('Copiá este resumen de correcciones:', txt);
  }
}

function exportEditedGLB() {
  if (state.sceneMode !== 'interior_10a' || !cachedFloor10) {
    showToast('La exportación GLB aplica al Piso 10 editable');
    return;
  }
  // Embed all pins & corrections directly into GLB root extras so exports never lose notes
  cachedFloor10.root.userData.edmon_correcciones = collectAllCorrections();
  const exporter = new GLTFExporter();
  exporter.parse(
    cachedFloor10.root,
    (res) => {
      const blob = new Blob([res], { type: 'model/gltf-binary' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `Torre_Edmon_Piso10_completo_${Date.now()}.glb`;
      a.click();
      showToast('Descargado .glb del Piso 10 con correcciones y pins embebidos');
    },
    (err) => showToast(`Error al exportar GLB: ${err}`),
    { binary: true },
  );
}

// --- Photo Capture (480p default / 720p) ---
async function capturePhoto() {
  const resChoice = $('sel-capture-res').value;
  const [tw, th] = resChoice === '720p' ? [1280, 720] : [854, 480];

  // Temporarily hide gizmos and pins for clean architectural capture
  const prevGizmo = transformControls.getHelper().visible;
  const prevPins = pinsGroup.visible;
  transformControls.getHelper().visible = false;
  pinsGroup.visible = false;
  // Interactive Elevator Automatic Proximity Doors + Floor Keypad HUD
  let nearestElev = null;
  let nearestDist = 999;
  for (const el of state.elevators) {
    const dTrig = camera.position.distanceTo(el.triggerPos);
    const dCab = camera.position.distanceTo(el.cabinCenter);
    const d = Math.min(dTrig, dCab);
    const shouldOpen = d < 3.0;
    const targetAmt = shouldOpen ? 1.0 : 0.0;
    el.openAmt += (targetAmt - el.openAmt) * Math.min(1, dt * 5.5);
    if (el.slideAxis === 'z') {
      el.doorLeft.position.z = el.closedL - el.openAmt * el.slideDist;
      el.doorRight.position.z = el.closedR + el.openAmt * el.slideDist;
    } else {
      el.doorLeft.position.x = el.closedL - el.openAmt * el.slideDist;
      el.doorRight.position.x = el.closedR + el.openAmt * el.slideDist;
    }
    if (shouldOpen && d < nearestDist) {
      nearestDist = d;
      nearestElev = el;
    }
  }
  const hud = $('elevator-hud');
  if (nearestElev && state.cameraMode === 'human') {
    if (state.activeElevator !== nearestElev) {
      state.activeElevator = nearestElev;
      $('elev-hud-label').textContent = `${nearestElev.label} · Abierto`;
    }
    hud.classList.add('visible');
  } else if (state.activeElevator) {
    state.activeElevator = null;
    hud.classList.remove('visible');
  }

  renderer.render(scene, camera);

  const off = document.createElement('canvas');
  off.width = tw;
  off.height = th;
  const ctx = off.getContext('2d');
  ctx.drawImage(canvas, 0, 0, tw, th);
  const dataUrl = off.toDataURL('image/png');

  transformControls.getHelper().visible = prevGizmo;
  pinsGroup.visible = prevPins;

  const tgt = getCameraTargetPoint();
  const payload = {
    data_url: dataUrl,
    scene_mode: state.sceneMode,
    camera_mode: state.cameraMode,
    room_tag: $('inp-room-tag').value || state.sceneMode,
    resolution: resChoice,
    camera_pose: {
      pos: camera.position.toArray().map((n) => Number(n.toFixed(3))),
      target: tgt.toArray().map((n) => Number(n.toFixed(3))),
      lens_mm: state.lensMm,
    },
  };
  const resp = await fetch('/api/capture/photo', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  }).then((r) => r.json());

  showToast(`Foto ${resChoice} guardada: ${resp.name}`);
  $('txt-ai-img-prompt').value = resp.canonical_prompt;
  await refreshGallery();
  $('sel-ai-img-src').value = resp.rel_path;
}

// --- Live Video & Smooth Gimbal Keyframe Recorder (480p All-Intra MP4) ---
function addKeyframe() {
  state.keyframes.push({
    pos: camera.position.clone(),
    target: getCameraTargetPoint(8.0),
    lensMm: state.lensMm,
  });
  renderKeyframesUI();
  showToast(`Keyframe #${state.keyframes.length} agregado`);
}

function renderKeyframesUI() {
  $('kf-count').textContent = `${state.keyframes.length} puntos`;
  const list = $('kf-list');
  list.innerHTML = '';
  state.keyframes.forEach((kf, i) => {
    const row = document.createElement('div');
    row.className = 'keyframe-row';
    row.innerHTML = `<span>KF #${i + 1} (${kf.pos.x.toFixed(1)}, ${kf.pos.y.toFixed(1)}, ${kf.pos.z.toFixed(1)})</span><button class="mini-btn" type="button">×</button>`;
    row.querySelector('button').addEventListener('click', () => {
      state.keyframes.splice(i, 1);
      renderKeyframesUI();
    });
    list.appendChild(row);
  });
}

async function startRecorderStream(roomTag, camMode) {
  const stream = canvas.captureStream(24);
  const mime = MediaRecorder.isTypeSupported('video/webm;codecs=vp9')
    ? 'video/webm;codecs=vp9'
    : 'video/webm';
  state.recordedChunks = [];
  state.mediaRecorder = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: 3500000 });
  state.mediaRecorder.ondataavailable = (ev) => {
    if (ev.data && ev.data.size > 0) state.recordedChunks.push(ev.data);
  };
  state.mediaRecorder.onstop = async () => {
    const blob = new Blob(state.recordedChunks, { type: mime });
    const fd = new FormData();
    fd.append('file', blob, 'recording.webm');
    fd.append('scene_mode', state.sceneMode);
    fd.append('room_tag', roomTag);
    fd.append('camera_mode', camMode);
    showToast('Convirtiendo grabación a MP4 480p All-Intra...');
    const resp = await fetch('/api/capture/video', { method: 'POST', body: fd }).then((r) => r.json());
    showToast(`Video 480p guardado: ${resp.name}`);
    $('txt-ai-vid-prompt').value = resp.canonical_prompt;
    await refreshGallery();
    $('sel-ai-vid-src').value = resp.rel_path;
  };
  state.recording = true;
  state.recStartMs = performance.now();
  $('rec-badge').classList.add('visible');
  $('btn-rec-live').textContent = 'Detener Rec (R)';
  $('btn-rec-live').classList.add('btn-danger');
  state.mediaRecorder.start(200);
}

function stopRecorderStream() {
  if (!state.recording || !state.mediaRecorder) return;
  state.recording = false;
  $('rec-badge').classList.remove('visible');
  $('btn-rec-live').textContent = 'Grabar 480p (R)';
  $('btn-rec-live').classList.remove('btn-danger');
  state.mediaRecorder.stop();
}

function toggleLiveRecording() {
  if (state.recording) {
    stopRecorderStream();
  } else {
    startRecorderStream($('inp-room-tag').value || 'vuelo_vivo', state.cameraMode);
  }
}

function playGimbalPath(recordIt = false) {
  if (state.keyframes.length < 2) {
    showToast('Agregá al menos 2 Keyframes (Tecla K) para crear una trayectoria gimbal');
    return;
  }
  const durSec = Math.max(3, Math.min(12, Number($('inp-kf-duration').value) || 5));
  const posCurve = new THREE.CatmullRomCurve3(state.keyframes.map((k) => k.pos));
  const tgtCurve = new THREE.CatmullRomCurve3(state.keyframes.map((k) => k.target));

  const prevGizmo = transformControls.getHelper().visible;
  const prevPins = pinsGroup.visible;
  if (recordIt) {
    transformControls.getHelper().visible = false;
    pinsGroup.visible = false;
    startRecorderStream(($('inp-room-tag').value || 'gimbal') + '_gimbal', 'gimbal');
  }

  state.gimbalPlaying = true;
  const startT = performance.now();
  function stepGimbal(now) {
    const t = Math.min(1, (now - startT) / (durSec * 1000));
    // Smoothstep ease in/out
    const s = t * t * (3 - 2 * t);
    const p = posCurve.getPoint(s);
    const tgt = tgtCurve.getPoint(s);
    camera.position.copy(p);
    camera.lookAt(tgt);
    if (t < 1 && state.gimbalPlaying) {
      requestAnimationFrame(stepGimbal);
    } else {
      state.gimbalPlaying = false;
      const dir = tgt.clone().sub(p).normalize();
      state.yaw = Math.atan2(-dir.x, -dir.z);
      state.pitch = Math.asin(THREE.MathUtils.clamp(dir.y, -0.95, 0.95));
      if (recordIt) {
        stopRecorderStream();
        transformControls.getHelper().visible = prevGizmo;
        pinsGroup.visible = prevPins;
      }
    }
  }
  requestAnimationFrame(stepGimbal);
}

// --- AI Cost Estimates, Confirmation Gate & Execution ---
async function updateCostBox(kind) {
  const modelId = kind === 'image' ? $('sel-ai-img-model').value : $('sel-ai-vid-model').value;
  const box = kind === 'image' ? $('img-cost-box') : $('vid-cost-box');
  try {
    const est = await fetch('/api/ai/estimate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model_id: modelId, duration_s: 5 }),
    }).then((r) => r.json());
    box.innerHTML = `<strong>${escapeHtml(est.cost_label)}</strong><small>Resolución: ${escapeHtml(est.resolution)} · Motor: ${escapeHtml(est.provider)}</small>`;
  } catch (err) {
    box.textContent = 'No se pudo estimar costo';
  }
}

function openConfirmModal(summaryHtml, onConfirm) {
  $('confirm-details').innerHTML = summaryHtml;
  state.pendingConfirmFn = onConfirm;
  $('confirm-modal').classList.add('open');
}

async function triggerAIImage(maskDataUrl = null, overrideSource = null, overridePrompt = null, overrideModel = null) {
  const modelId = overrideModel || $('sel-ai-img-model').value;
  const srcRel = overrideSource || $('sel-ai-img-src').value;
  const prompt = overridePrompt || $('txt-ai-img-prompt').value;
  const extraRef = $('sel-ai-img-ref').value;
  if (!srcRel) {
    showToast('Primero sacá una Foto 480p o elegí una captura de la lista');
    return;
  }
  const est = await fetch('/api/ai/estimate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ model_id: modelId, has_mask: Boolean(maskDataUrl) }),
  }).then((r) => r.json());

  openConfirmModal(
    `<strong>${escapeHtml(est.label)}</strong><small>Costo estimado: ${escapeHtml(est.cost_label)}<br>Fuente: ${escapeHtml(srcRel)}${maskDataUrl ? '<br>Modo: Edición quirúrgica con máscara' : ''}</small>`,
    async () => {
      showToast('Generando render IA... esto puede demorar 15-45 segundos');
      const resp = await fetch('/api/ai/render-image', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model_id: modelId,
          source_rel_path: srcRel,
          prompt,
          extra_ref_rel_paths: extraRef ? [extraRef] : [],
          mask_data_url: maskDataUrl,
          confirmed: true,
        }),
      });
      const data = await resp.json();
      if (!resp.ok) {
        showToast(`Error IA: ${data.detail || 'fallo de generación'}`, 6000);
        return;
      }
      showToast('Render IA guardado en 03_Borradores_IA_480p');
      await refreshStatus(true);
      await refreshGallery('drafts_ai');
      switchTab('galeria');
    },
  );
}

async function triggerAIVideo() {
  const modelId = $('sel-ai-vid-model').value;
  const srcRel = $('sel-ai-vid-src').value;
  const endRel = $('sel-ai-vid-end').value || null;
  const prompt = $('txt-ai-vid-prompt').value;
  if (!srcRel) {
    showToast('Primero grabá un video 3D 480p o elegí una foto aprobada');
    return;
  }
  const est = await fetch('/api/ai/estimate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ model_id: modelId, duration_s: 5 }),
  }).then((r) => r.json());

  openConfirmModal(
    `<strong>${escapeHtml(est.label)}</strong><small>Costo estimado: ${escapeHtml(est.cost_label)}<br>Resolución tope: ${escapeHtml(est.resolution)}<br>Fuente: ${escapeHtml(srcRel)}</small>`,
    async () => {
      showToast('Generando video borrador IA... puede tardar 1-3 minutos', 6000);
      const resp = await fetch('/api/ai/render-video', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model_id: modelId,
          source_rel_path: srcRel,
          prompt,
          end_frame_rel_path: endRel,
          duration_s: 5,
          confirmed: true,
        }),
      });
      const data = await resp.json();
      if (!resp.ok) {
        showToast(`Error Video IA: ${data.detail || 'fallo'}`, 6000);
        return;
      }
      showToast('Video borrador guardado en 03_Borradores_IA_480p');
      await refreshStatus(true);
      await refreshGallery('drafts_ai');
      switchTab('galeria');
    },
  );
}

// --- 2D Surgical Mask Brush (Nano Banana 3) ---
const maskCanvas = $('mask-draw-canvas');
const maskCtx = maskCanvas.getContext('2d');
let maskDrawing = false;

function openMaskModal(item) {
  state.maskTargetRelPath = item.rel_path;
  $('mask-bg-img').src = item.url;
  maskCtx.clearRect(0, 0, maskCanvas.width, maskCanvas.height);
  $('inp-mask-instruction').value = '';
  $('mask-modal').classList.add('open');
}

maskCanvas.addEventListener('pointerdown', (e) => {
  maskDrawing = true;
  drawMaskDot(e);
});
maskCanvas.addEventListener('pointermove', (e) => {
  if (maskDrawing) drawMaskDot(e);
});
window.addEventListener('pointerup', () => {
  maskDrawing = false;
});

function drawMaskDot(e) {
  const rect = maskCanvas.getBoundingClientRect();
  const x = ((e.clientX - rect.left) / rect.width) * maskCanvas.width;
  const y = ((e.clientY - rect.top) / rect.height) * maskCanvas.height;
  const r = Number($('mask-brush-size').value) || 24;
  maskCtx.fillStyle = 'rgba(255, 255, 255, 0.85)';
  maskCtx.beginPath();
  maskCtx.arc(x, y, r, 0, Math.PI * 2);
  maskCtx.fill();
}

function exportBinaryMaskDataUrl() {
  const out = document.createElement('canvas');
  out.width = maskCanvas.width;
  out.height = maskCanvas.height;
  const ctx = out.getContext('2d');
  ctx.fillStyle = '#000000';
  ctx.fillRect(0, 0, out.width, out.height);
  ctx.drawImage(maskCanvas, 0, 0);
  return out.toDataURL('image/png');
}

// --- Gallery & Status Sync ---
async function refreshStatus(forceFlow = false) {
  try {
    const st = await fetch(`/api/status?refresh_flow=${forceFlow ? 'true' : 'false'}`).then((r) => r.json());
    const flow = st.google_flow || {};
    $('flow-credit-text').textContent = flow.available
      ? `Flow: ${flow.credits} créditos`
      : 'Flow: sin sesión';
  } catch (err) {
    $('flow-credit-text').textContent = 'Backend desconectado';
  }
}

async function refreshGallery(selectBucket = null) {
  const g = await fetch('/api/gallery').then((r) => r.json());
  state.gallery = g;
  if (selectBucket) $('sel-gallery-bucket').value = selectBucket;

  // Populate AI source dropdowns
  const fillSel = (selEl, items, includeEmpty = false, emptyLabel = '(Ninguno)') => {
    const prev = selEl.value;
    selEl.innerHTML = includeEmpty ? `<option value="">${emptyLabel}</option>` : '';
    for (const it of items) {
      const opt = document.createElement('option');
      opt.value = it.rel_path;
      opt.textContent = it.name;
      selEl.appendChild(opt);
    }
    if (prev && items.some((i) => i.rel_path === prev)) selEl.value = prev;
  };

  const allImages = [...g.captures, ...g.drafts_ai.filter((i) => !i.is_video), ...g.approved.filter((i) => !i.is_video)];
  fillSel($('sel-ai-img-src'), allImages);
  fillSel($('sel-ai-img-ref'), g.refs_v107, true, '(Ninguna extra — solo captura 3D)');
  fillSel($('sel-ai-vid-src'), [...g.videos_3d, ...g.drafts_ai.filter((i) => !i.is_video), ...g.approved.filter((i) => !i.is_video), ...g.captures]);
  fillSel($('sel-ai-vid-end'), allImages, true, '(Ninguna — solo 1 frame)');

  renderGalleryBucket();
}

function renderGalleryBucket() {
  const bucket = $('sel-gallery-bucket').value;
  const items = state.gallery[bucket] || [];
  const list = $('gallery-list');
  if (!items.length) {
    list.innerHTML = '<p class="help-hint">Todavía no hay archivos en esta carpeta.</p>';
    return;
  }
  list.innerHTML = '';
  for (const it of items) {
    const card = document.createElement('div');
    card.className = 'media-item';
    const mediaEl = it.is_video
      ? `<video class="media-thumb" src="${it.url}" muted loop playsinline></video>`
      : `<img class="media-thumb" src="${it.preview_url}" alt="${escapeHtml(it.name)}" />`;
    card.innerHTML = `
      ${mediaEl}
      <div class="media-meta">
        <div class="media-name" title="${escapeHtml(it.abs_path)}">${escapeHtml(it.name)}</div>
        <div class="media-actions">
          <a class="mini-btn" href="${it.url}" target="_blank" style="text-decoration:none;">Ver</a>
          <button class="mini-btn" data-act="use" type="button">Usar en IA</button>
          ${!it.is_video ? '<button class="mini-btn" data-act="mask" type="button">Máscara</button>' : ''}
          ${bucket !== 'approved' ? '<button class="mini-btn ok" data-act="approve" type="button">Aprobar 1080p ($0)</button>' : ''}
        </div>
      </div>`;

    card.querySelector('[data-act="use"]').addEventListener('click', () => {
      if (it.is_video) {
        $('sel-ai-vid-src').value = it.rel_path;
        if (it.meta && it.meta.canonical_prompt) $('txt-ai-vid-prompt').value = it.meta.canonical_prompt;
      } else {
        $('sel-ai-img-src').value = it.rel_path;
        if (it.meta && it.meta.canonical_prompt) $('txt-ai-img-prompt').value = it.meta.canonical_prompt;
      }
      switchTab('ia');
      showToast(`Cargado en panel IA: ${it.name}`);
    });

    const maskBtn = card.querySelector('[data-act="mask"]');
    if (maskBtn) maskBtn.addEventListener('click', () => openMaskModal(it));

    const appBtn = card.querySelector('[data-act="approve"]');
    if (appBtn) {
      appBtn.addEventListener('click', async () => {
        showToast('Aprobando y escalando localmente a 1080p ($0.00)...');
        const r = await fetch('/api/approve/upscale', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ source_rel_path: it.rel_path, target: '1080p' }),
        });
        const data = await r.json();
        if (!r.ok) {
          showToast(`Error upscale: ${data.detail}`, 5000);
          return;
        }
        showToast('Aprobado y escalado a 1080p en 04_Aprobados_HD_4K ($0.00)');
        await refreshGallery('approved');
      });
    }
    list.appendChild(card);
  }
}

// --- Tabs & UI Wiring ---
function switchTab(tabName) {
  document.querySelectorAll('.tab-btn').forEach((b) => b.classList.toggle('active', b.dataset.tab === tabName));
  document.querySelectorAll('.tab-pane').forEach((p) => p.classList.toggle('active', p.id === `tab-${tabName}`));
}

document.querySelectorAll('.tab-btn').forEach((btn) => {
  btn.addEventListener('click', () => switchTab(btn.dataset.tab));
});

$('btn-lvl-ss').addEventListener('click', () => switchScene('subsuelo'));
$('btn-lvl-pb').addEventListener('click', () => switchScene('planta_baja'));
$('btn-lvl-ep').addEventListener('click', () => switchScene('entrepiso'));
$('btn-lvl-p10').addEventListener('click', () => switchScene('interior_10a'));
$('btn-lvl-p14').addEventListener('click', () => switchScene('rooftop_p14'));
$('btn-lvl-ext').addEventListener('click', () => switchScene('exterior_v107'));
$('btn-mode-human').addEventListener('click', () => setCameraMode('human'));
$('btn-mode-drone').addEventListener('click', () => setCameraMode('drone'));
$('btn-tool-nav').addEventListener('click', () => setToolMode('nav'));
$('btn-tool-edit').addEventListener('click', () => { setToolMode('edit'); switchTab('corregir'); });
$('btn-tool-pin').addEventListener('click', () => { setToolMode('pin'); switchTab('corregir'); });
$('btn-dollhouse').addEventListener('click', toggleDollhouseView);
$('btn-toggle-ceiling').addEventListener('click', () => {
  if (!state.activeCeilingGroup) return;
  setCeilingVisible(!state.activeCeilingGroup.visible);
});

// Interactive Elevator Destination Keypad
document.querySelectorAll('[data-elev-dest]').forEach((btn) => {
  btn.addEventListener('click', async () => {
    const dest = btn.dataset.elevDest;
    if (dest === 'ss') await switchScene('subsuelo', 'ss_ascensores');
    else if (dest === 'pb') await switchScene('planta_baja', 'pb_ascensores');
    else if (dest === 'ep') await switchScene('entrepiso', 'ep_ascensores');
    else if (dest === 'p10a') await switchScene('interior_10a', '10a_ascensor_toil');
    else if (dest === 'p10b') await switchScene('interior_10a', '10b_ascensor');
    else if (dest === 'p10s') await switchScene('interior_10a', 'servicio_puente');
    else if (dest === 'p14') await switchScene('rooftop_p14', 'p14_ascensores');
    showToast(`Ascensor arribó a ${btn.textContent}`);
  });
});

$('slider-lens').addEventListener('input', (e) => {
  state.lensMm = Number(e.target.value);
  updateCameraLens();
});
$('slider-eye-h').addEventListener('input', (e) => {
  state.eyeHeight = Number(e.target.value);
  $('lbl-eye-h').textContent = `${state.eyeHeight.toFixed(2)} m`;
  if (state.cameraMode === 'human') {
    camera.position.y = state.eyeHeight;
    $('tel-mode').textContent = `Humano (${state.eyeHeight.toFixed(2)}m)`;
  }
});
$('slider-speed').addEventListener('input', (e) => {
  state.moveSpeed = Number(e.target.value);
  $('lbl-speed').textContent = `${state.moveSpeed.toFixed(1)} m/s`;
});

$('btn-snap-480').addEventListener('click', capturePhoto);
$('btn-rec-live').addEventListener('click', toggleLiveRecording);
$('btn-add-kf').addEventListener('click', addKeyframe);
$('btn-kf-preview').addEventListener('click', () => playGimbalPath(false));
$('btn-kf-record').addEventListener('click', () => playGimbalPath(true));
$('btn-kf-clear').addEventListener('click', () => { state.keyframes = []; renderKeyframesUI(); });

$('btn-gizmo-translate').addEventListener('click', () => transformControls.setMode('translate'));
$('btn-gizmo-rotate').addEventListener('click', () => transformControls.setMode('rotate'));
$('btn-gizmo-scale').addEventListener('click', () => transformControls.setMode('scale'));
$('btn-gizmo-hide').addEventListener('click', hideSelectedObject);
$('btn-save-edits').addEventListener('click', async () => {
  await saveEdits();
  showToast(window.__EDMON_STATIC_WEB__
    ? 'Guardado en este navegador · Usá Exportar Correcciones (.json) o Copiar Notas para enviármelas'
    : 'Cambios guardados en C:\\Torre_Edmon_Studio\\05_Correcciones_JSON', 5000);
});
$('btn-reset-hidden').addEventListener('click', async () => {
  state.hiddenIds.clear();
  for (const obj of state.editableMap.values()) obj.visible = true;
  await saveEdits();
  showToast('Todos los muebles visibles nuevamente');
});
$('btn-export-glb').addEventListener('click', exportEditedGLB);
if ($('btn-export-corrections-json')) $('btn-export-corrections-json').addEventListener('click', exportCorrectionsJSON);
if ($('btn-copy-corrections-txt')) $('btn-copy-corrections-txt').addEventListener('click', copyCorrectionsText);

$('sel-ai-img-model').addEventListener('change', () => updateCostBox('image'));
$('sel-ai-vid-model').addEventListener('change', () => updateCostBox('video'));
$('btn-run-ai-img').addEventListener('click', () => triggerAIImage());
$('btn-run-ai-vid').addEventListener('click', () => triggerAIVideo());

$('sel-gallery-bucket').addEventListener('change', renderGalleryBucket);
$('btn-refresh-gallery').addEventListener('click', () => refreshGallery());
$('btn-export-colab').addEventListener('click', async () => {
  const res = await fetch('/api/approve/export-colab', { method: 'POST' }).then((r) => r.json());
  showToast(`Script Colab listo (${res.approved_count} aprobados): ${res.colab_command}`, 6000);
});

$('btn-open-folder').addEventListener('click', async () => {
  await fetch('/api/open-folder', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ folder_key: 'root' }),
  });
});

// Modal wiring
$('btn-mask-close').addEventListener('click', () => $('mask-modal').classList.remove('open'));
$('btn-mask-clear').addEventListener('click', () => maskCtx.clearRect(0, 0, maskCanvas.width, maskCanvas.height));
$('btn-mask-submit').addEventListener('click', () => {
  const instr = $('inp-mask-instruction').value.trim();
  if (!instr) {
    showToast('Escribí qué corregir en el sector pintado');
    return;
  }
  const maskUrl = exportBinaryMaskDataUrl();
  $('mask-modal').classList.remove('open');
  triggerAIImage(maskUrl, state.maskTargetRelPath, instr, 'gemini_nano_banana_3');
});

$('btn-confirm-cancel').addEventListener('click', () => {
  state.pendingConfirmFn = null;
  $('confirm-modal').classList.remove('open');
});
$('btn-confirm-go').addEventListener('click', async () => {
  const fn = state.pendingConfirmFn;
  state.pendingConfirmFn = null;
  $('confirm-modal').classList.remove('open');
  if (fn) await fn();
});

function escapeHtml(str) {
  return String(str || '').replace(/[&<>"']/g, (m) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));
}

// --- Animation Loop (60 FPS target on Intel UHD) ---
let lastFrame = performance.now();
let fpsAcc = 0;
let fpsCount = 0;

function animate(now) {
  requestAnimationFrame(animate);
  const dt = Math.min(0.05, (now - lastFrame) / 1000);
  lastFrame = now;

  // WASD / Arrows movement (level horizontal flyby in Dollhouse mode so it glides cleanly over the floor plan!)
  if (!state.gimbalPlaying) {
    const baseSpeed = state.dollhouseActive ? Math.max(state.moveSpeed * 2.4, 9.0) : state.moveSpeed;
    const speed = baseSpeed * (state.keys.has('shift') ? 2.4 : 1.0) * dt;
    const fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
    const right = new THREE.Vector3(1, 0, 0).applyQuaternion(camera.quaternion);
    if (state.cameraMode === 'human' || state.dollhouseActive) {
      fwd.y = 0;
      right.y = 0;
    }
    fwd.normalize();
    right.normalize();

    const moveDelta = new THREE.Vector3();
    if (state.keys.has('w') || state.keys.has('arrowup')) moveDelta.addScaledVector(fwd, speed);
    if (state.keys.has('s') || state.keys.has('arrowdown')) moveDelta.addScaledVector(fwd, -speed);
    if (state.keys.has('d') || state.keys.has('arrowright')) moveDelta.addScaledVector(right, speed);
    if (state.keys.has('a') || state.keys.has('arrowleft')) moveDelta.addScaledVector(right, -speed);
    camera.position.add(moveDelta);
    if (state.dollhouseActive) {
      state.dollhouseTarget.add(moveDelta);
    }
    if (state.cameraMode === 'drone') {
      if (state.keys.has('e')) camera.position.y += speed;
      if (state.keys.has('q')) camera.position.y = Math.max(2.2, camera.position.y - speed);
      if (state.dollhouseActive && (state.keys.has('e') || state.keys.has('q'))) {
        syncYawPitchFromLookAt(state.dollhouseTarget);
      }
    }
    clampHumanBounds();
  }

  if (state.recording) {
    $('rec-timer').textContent = `${((now - state.recStartMs) / 1000).toFixed(1)}s`;
  }

  fpsAcc += dt;
  fpsCount += 1;
  if (fpsAcc >= 0.5) {
    $('tel-fps').textContent = String(Math.round(fpsCount / fpsAcc));
    $('tel-pos').textContent = `${camera.position.x.toFixed(1)}, ${camera.position.y.toFixed(2)}, ${camera.position.z.toFixed(1)}`;
    fpsAcc = 0;
    fpsCount = 0;
  }

  // Interactive Elevator Automatic Proximity Doors + Floor Keypad HUD
  let nearestElev = null;
  let nearestDist = 999;
  for (const el of state.elevators) {
    const dTrig = camera.position.distanceTo(el.triggerPos);
    const dCab = camera.position.distanceTo(el.cabinCenter);
    const d = Math.min(dTrig, dCab);
    const shouldOpen = d < 3.0;
    const targetAmt = shouldOpen ? 1.0 : 0.0;
    el.openAmt += (targetAmt - el.openAmt) * Math.min(1, dt * 5.5);
    if (el.slideAxis === 'z') {
      el.doorLeft.position.z = el.closedL - el.openAmt * el.slideDist;
      el.doorRight.position.z = el.closedR + el.openAmt * el.slideDist;
    } else {
      el.doorLeft.position.x = el.closedL - el.openAmt * el.slideDist;
      el.doorRight.position.x = el.closedR + el.openAmt * el.slideDist;
    }
    if (shouldOpen && d < nearestDist) {
      nearestDist = d;
      nearestElev = el;
    }
  }
  const hud = $('elevator-hud');
  if (nearestElev && state.cameraMode === 'human') {
    if (state.activeElevator !== nearestElev) {
      state.activeElevator = nearestElev;
      $('elev-hud-label').textContent = `${nearestElev.label} · Abierto`;
    }
    hud.classList.add('visible');
  } else if (state.activeElevator) {
    state.activeElevator = null;
    hud.classList.remove('visible');
  }

  // Interactive Service Entry Doors (closed by default, swing smoothly open on proximity < 1.85m!)
  for (const sd of state.swingDoors || []) {
    const dDoor = camera.position.distanceTo(sd.triggerPos);
    const targetAng = (state.cameraMode === 'human' && dDoor < 1.85) ? sd.openAngle : 0.0;
    sd.curAngle += (targetAng - sd.curAngle) * Math.min(1, dt * 6.0);
    sd.pivot.rotation.y = sd.curAngle;
  }

  renderer.render(scene, camera);
}

// --- Boot ---
async function initRenderTagsUI() {
  try {
    const spec = await fetch('/api/tags').then((r) => r.json());
    const groups = spec.groups || {};
    const defs = spec.defaults || {};
    const fillSel = (id, gkey) => {
      const sel = $(id);
      if (!sel || !groups[gkey]) return;
      sel.innerHTML = '';
      for (const [k, opt] of Object.entries(groups[gkey].options || {})) {
        const o = document.createElement('option');
        o.value = k;
        o.textContent = opt.label;
        if (defs[gkey] === k) o.selected = true;
        sel.appendChild(o);
      }
    };
    fillSel('tag-time', 'time_of_day');
    fillSel('tag-season', 'season_flora');
    fillSel('tag-materials', 'materials_palette');
    fillSel('tag-furnish', 'furnishing_style');

    const envBox = $('tag-env-checks');
    if (envBox && groups.env_blocks) {
      envBox.innerHTML = '';
      const defSet = new Set(defs.env_blocks || []);
      for (const [k, opt] of Object.entries(groups.env_blocks.options || {})) {
        const lbl = document.createElement('label');
        lbl.style.cssText = 'display:flex;align-items:center;gap:6px;font-size:11px;color:var(--text-secondary);cursor:pointer;';
        const cb = document.createElement('input');
        cb.type = 'checkbox';
        cb.value = k;
        cb.checked = defSet.has(k);
        cb.dataset.envTag = k;
        lbl.appendChild(cb);
        lbl.appendChild(document.createTextNode(opt.label));
        envBox.appendChild(lbl);
      }
    }

    const collectTags = () => ({
      time_of_day: $('tag-time')?.value || defs.time_of_day,
      season_flora: $('tag-season')?.value || defs.season_flora,
      materials_palette: $('tag-materials')?.value || defs.materials_palette,
      furnishing_style: $('tag-furnish')?.value || defs.furnishing_style,
      env_blocks: Array.from(document.querySelectorAll('#tag-env-checks input:checked')).map((el) => el.value),
    });

    const applyTags = async () => {
      const tags = collectTags();
      const resp = await fetch('/api/prompt/compose', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          scene_mode: state.sceneMode,
          room_tag: $('inp-room-tag')?.value || '',
          tags,
        }),
      }).then((r) => r.json());
      if (resp.prompt) {
        $('txt-ai-img-prompt').value = resp.prompt;
        $('txt-ai-vid-prompt').value = `Smooth stabilized architectural drone movement, strictly preserving geometry and lighting. ${resp.prompt}`;
        showToast('Etiquetas canónicas aplicadas a los prompts de Foto y Video');
      }
    };

    $('btn-apply-tags')?.addEventListener('click', applyTags);
  } catch (err) {
    console.warn('Tags UI init skip:', err);
  }
}

window.__edmonStudio = {
  switchScene,
  setCameraPose,
  setCameraMode,
  setCeilingVisible,
  getPresets: () => state.presets,
  renderCleanFrame(tw = 854, th = 480) {
    const prevGizmo = transformControls.getHelper().visible;
    const prevPins = pinsGroup.visible;
    const prevW = canvas.width;
    const prevH = canvas.height;
    const prevAspect = camera.aspect;
    transformControls.getHelper().visible = false;
    pinsGroup.visible = false;
    renderer.setSize(tw, th, false);
    camera.aspect = tw / th;
    camera.updateProjectionMatrix();
    renderer.render(scene, camera);
    const dataUrl = canvas.toDataURL('image/png');
    renderer.setSize(prevW, prevH, false);
    camera.aspect = prevAspect;
    camera.updateProjectionMatrix();
    transformControls.getHelper().visible = prevGizmo;
    pinsGroup.visible = prevPins;
    return dataUrl;
  },
};

async function boot() {
  resizeViewport();
  await switchScene('interior_10a');
  await Promise.all([refreshStatus(false), refreshGallery(), updateCostBox('image'), updateCostBox('video'), initRenderTagsUI()]);
  requestAnimationFrame(animate);
}

boot();
