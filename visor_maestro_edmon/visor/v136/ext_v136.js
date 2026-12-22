// Extensión V136 del visor: caminata libre con colisiones, puertas/ascensores por proximidad, casa de muñeca por nivel,
// grabación de clips/trayectos (V2V) y mejoras de rendimiento y realismo. Coordenadas glTF salvo "canon".
import * as THREE from 'three';
import { Mundo } from './colision.js';
import { parchearPuertas, materialesPorNombre } from './puertas.js';
import { mejorarMateriales, vestirHall, crearRellenos } from './detalle_v137.js';
import { aplicarPinesV139 } from './pines_v139.js';
import { amoblarP1 } from './amoblado_p1.js';
import { aplicarEntornoV145 } from './entorno_v145.js';
import { poblarCocheras } from './cocheras_v145.js';
import { crearRecorrido } from './recorrido_v145.js';
import { crearAscensores } from './ascensores.js';
import { crearGrabador } from './grabacion.js';
import { crearBarra } from './barra.js';

const R_CUERPO = 0.25, OJOS = 1.62, ESCALON = 0.45, CAIDA = 0.7;

export function iniciarV136(api) {
  const { scene, camera, renderer, controls, sun, hemi, statusEl, aside, skyMat } = api;
  const V = { datos: null, listo: false };
  const W = { activo: false, x: 0, z: 0, feet: 0, X: 0, Y: 0, colisiones: true };
  const mundo = new Mundo();
  let torre = null, entorno = null, asc = null, parches = null, ascM = null, rec = null;
  let nivelesZ = {}, casaZ = null, casaActiva = false, recorrido = null;
  const bloqueosFijos = [];
  let sombrasSucias = true, ultimaSombra = 0, ultimoCentroSombra = [1e9, 1e9];
  let modoClic = false, down = [0, 0];
  const luzInterior = new THREE.PointLight(0xfff0dd, 0, 11, 2); luzInterior.castShadow = false; scene.add(luzInterior);
  const hemiBase = hemi.intensity;
  const nieblaBase = scene.fog.density;

  // ------------------------------------------------------------------ rendimiento y realismo
  renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = true;
  const pmrem = new THREE.PMREMGenerator(renderer);
  try {
    const envScene = new THREE.Scene(); envScene.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 20), skyMat));
    scene.environment = pmrem.fromScene(envScene, 0.02).texture; scene.environmentIntensity = 0.55; hemi.intensity = hemiBase * 0.7;
  } catch (e) { console.warn('entorno PMREM', e); }
  const pr = { max: Math.min(window.devicePixelRatio || 1, 1.5), actual: 0, ema: 16 };
  pr.actual = pr.max; renderer.setPixelRatio(pr.actual);
  function ajustarResolucion(dt) {
    pr.ema = pr.ema * 0.95 + dt * 1000 * 0.05;
    if (pr.ema > 24 && pr.actual > 0.7) { pr.actual = Math.max(0.7, pr.actual - 0.1); renderer.setPixelRatio(pr.actual); api.onResize(); pr.ema = 18; }
    else if (pr.ema < 12 && pr.actual < pr.max) { pr.actual = Math.min(pr.max, pr.actual + 0.1); renderer.setPixelRatio(pr.actual); api.onResize(); pr.ema = 16; }
  }
  const pedirSombras = () => { sombrasSucias = true; };

  // ------------------------------------------------------------------ carga de modelos
  const FILTRO_COLISION = (m) => {
    const n = (m.material && m.material.name) || '';
    if (/PoolWater|Water|Foliage|Leaf|Crown|Tree|Canopy|Hedge|Sky|Cloud/i.test(n)) return false;
    if (m.userData && m.userData.sinColision) return false;
    return true;
  };

  async function alCargar(r) {
    torre = r.torre; entorno = r.entorno; asc = r.asc;
    try {
      V.datos = await (await fetch(`../canon/puertas_animadas_v136.json?rev=${api.rev}`)).json();
    } catch (e) { statusEl.textContent = 'No se pudo cargar puertas_animadas_v136.json'; return; }
    nivelesZ = V.datos.niveles; nivelesZ.P14 = V.datos.terraza.z;
    // 1) parches y puertas animadas
    const t0 = performance.now();
    parches = parchearPuertas({ torre, datos: V.datos, scene });
    console.info('[V136] parches', parches.informe, `${(performance.now() - t0).toFixed(0)} ms`);
    let relleno = null; // V137: cierre de ranuras detectadas en la auditoría de malla
    try {
      const rj = await (await fetch(`../canon/rellenos_v137.json?rev=${api.rev}`)).json();
      relleno = crearRellenos({ datos: V.datos, rellenos: rj, mats: parches.mats }); scene.add(relleno);
      console.info('[V137] rellenos', relleno.userData.informe);
    } catch (e) { console.warn('[V137] rellenos', e); }
    // 2) ascensores (datos + extras)
    let man; try { man = await (await fetch(`../assets/ascensores.json?rev=${api.rev}`)).json(); } catch (e) { man = null; }
    ascM = crearAscensores({ scene, statusEl, datos: V.datos, caminando: () => W.activo, colocarCamina });
    if (man && asc) await ascM.iniciar(man, asc, parches, parches.mats);
    // 3) colisión (torre + parches + entorno cercano)
    const mesh = []; for (const raiz of [torre, parches.grupo, entorno, relleno]) raiz && raiz.traverse((n) => { if (n.isMesh) mesh.push(n); });
    const t1 = performance.now();
    const info = mundo.construir(mesh, FILTRO_COLISION, [14.5, -8], 260);
    console.info('[V136] colisión', info, `${(performance.now() - t1).toFixed(0)} ms`);
    for (const z of V.datos.terraza.no_ir) bloqueosFijos.push({ x0: z.x[0], x1: z.x[1], z0: -z.y[1], z1: -z.y[0], yMin: V.datos.terraza.z - 2.5, yMax: V.datos.terraza.z + 4, activo: () => true });
    // 3b) V137: vestido del hall + texturas procedurales triplanares
    try {
      const hall = vestirHall({ scene, mats: { ...materialesPorNombre(asc), ...parches.mats }, nucleoA: V.datos.nucleos.ascensor_a });
      bloqueosFijos.push(...hall.bloqueos);
      const nDet = mejorarMateriales([torre, entorno, asc, parches.grupo, hall.grupo], renderer);
      const pines = aplicarPinesV139({ scene, hall, entorno, torre, parches: parches, relleno });
      bloqueosFijos.push(...pines.bloqueos);
      amoblarP1({ scene });
      aplicarEntornoV145({ scene, torre, entorno, mats: parches.mats });
      console.info('[V145] cocheras', poblarCocheras({ scene }).conteo);
      console.info('[V137] detalle', { materialesConTextura: nDet, luces: hall.luces.length });
    } catch (e) { console.warn('[V137] detalle falló', e); }
    // 4) materiales: anisotropía y reflejos
    const aniso = renderer.capabilities.getMaxAnisotropy();
    for (const raiz of [torre, entorno, asc]) raiz && raiz.traverse((n) => {
      if (!n.isMesh || !n.material) return;
      for (const m of (Array.isArray(n.material) ? n.material : [n.material])) {
        if (m.map) m.map.anisotropy = aniso;
        if (/Glass/i.test(m.name)) { m.envMapIntensity = 1.6; m.roughness = Math.min(m.roughness ?? 0.1, 0.08); }
        else if (/Aluar|Steel|Metal/i.test(m.name)) m.envMapIntensity = 1.2;
      }
    });
    for (const raiz of [torre, entorno]) raiz && raiz.traverse((n) => { n.matrixAutoUpdate = false; n.updateMatrix(); });
    V.listo = true; pedirSombras();
    construirUI();
    statusEl.textContent = 'V136 listo · caminata libre con colisiones, puertas por proximidad, casa de muñeca por nivel y grabación de clips.';
    if (api.getMode() === 'walk') entrarCaminata();
  }

  // ------------------------------------------------------------------ caminata
  function bloqueosActivos() { return [...(ascM ? ascM.bloqueos() : []), ...bloqueosFijos, ...(parches ? parches.bloqueos : [])]; }
  function empujarRect(pos, b, feet) {
    if (feet < b.yMin || feet > b.yMax || !b.activo()) return;
    const cx = Math.max(b.x0, Math.min(pos[0], b.x1)), cz = Math.max(b.z0, Math.min(pos[1], b.z1));
    let dx = pos[0] - cx, dz = pos[1] - cz; const d = Math.hypot(dx, dz);
    if (d >= R_CUERPO) return;
    if (d > 1e-6) { pos[0] += (dx / d) * (R_CUERPO - d); pos[1] += (dz / d) * (R_CUERPO - d); return; }
    const izq = pos[0] - b.x0, der = b.x1 - pos[0], arr = pos[1] - b.z0, aba = b.z1 - pos[1], m = Math.min(izq, der, arr, aba);
    if (m === izq) pos[0] = b.x0 - R_CUERPO; else if (m === der) pos[0] = b.x1 + R_CUERPO; else if (m === arr) pos[1] = b.z0 - R_CUERPO; else pos[1] = b.z1 + R_CUERPO;
  }
  function sueloEn(x, z, feet, hasta) {
    const g = mundo.suelo(x, z, feet + ESCALON, hasta);
    const p = ascM ? ascM.plataforma(x, z, feet) : -Infinity;
    return Math.max(g, p);
  }
  function mover(dx, dz, dt) {
    const dist = Math.hypot(dx, dz); if (dist < 1e-6) return;
    const n = Math.max(1, Math.ceil(dist / 0.12)), sx = dx / n, sz = dz / n;
    for (let i = 0; i < n; i++) {
      const pos = [W.x + sx, W.z + sz];
      if (W.colisiones) {
        mundo.paredes(pos, W.feet + ESCALON + 0.05, W.feet + 1.7, R_CUERPO);
        for (const b of bloqueosActivos()) empujarRect(pos, b, W.feet);
        mundo.paredes(pos, W.feet + ESCALON + 0.05, W.feet + 1.7, R_CUERPO);
        const g = sueloEn(pos[0], pos[1], W.feet, W.feet - CAIDA);
        if (g === -Infinity) { // sin suelo: intento deslizar por cada eje
          const gx = sueloEn(pos[0], W.z, W.feet, W.feet - CAIDA), gz = sueloEn(W.x, pos[1], W.feet, W.feet - CAIDA);
          if (gx > -Infinity && Math.abs(pos[0] - W.x) > 1e-4) { W.x = pos[0]; W.alvo = gx; }
          else if (gz > -Infinity && Math.abs(pos[1] - W.z) > 1e-4) { W.z = pos[1]; W.alvo = gz; }
          continue;
        }
        W.x = pos[0]; W.z = pos[1]; W.alvo = g;
        W.feet += Math.max(-0.2, Math.min(0.2, (g - W.feet))) * 0.55; // asciende/desciende escalones sin saltos
      } else { W.x = pos[0]; W.z = pos[1]; }
    }
  }
  function paso(dt, keys, speedMul) {
    const q = camera.quaternion;
    const f = new THREE.Vector3(0, 0, -1).applyQuaternion(q); f.y = 0; if (f.lengthSq() < 1e-6) f.set(0, 0, -1); f.normalize();
    const r = new THREE.Vector3(-f.z, 0, f.x);
    const v = new THREE.Vector3();
    if (keys.has('KeyW') || keys.has('ArrowUp')) v.add(f); if (keys.has('KeyS') || keys.has('ArrowDown')) v.sub(f);
    if (keys.has('KeyD') || keys.has('ArrowRight')) v.add(r); if (keys.has('KeyA') || keys.has('ArrowLeft')) v.sub(r);
    if (v.lengthSq() > 0) { v.normalize().multiplyScalar(2.3 * speedMul * (keys.has('ShiftLeft') || keys.has('ShiftRight') ? 2.2 : 1) * dt); mover(v.x, v.z, dt); }
    // sin movimiento: asentar sobre el suelo (rampas, ascensor que se mueve)
    if (W.colisiones) {
      const g = sueloEn(W.x, W.z, W.feet, W.feet - 6);
      if (g > -Infinity) { const en = ascM && ascM.plataforma(W.x, W.z, W.feet) > -Infinity; W.feet = en ? g : W.feet + (g - W.feet) * Math.min(1, dt * 14); }
    }
    actualizarW(); camera.position.set(W.x, W.feet + OJOS, W.z);
  }
  function actualizarW() { W.X = W.x; W.Y = -W.z; }

  function ubicarValido(x, z, hint) {
    const cand = [[0, 0]]; for (let r = 0.5; r <= 3; r += 0.5) for (let a = 0; a < 8; a++) cand.push([Math.cos((a * Math.PI) / 4) * r, Math.sin((a * Math.PI) / 4) * r]);
    for (const [ox, oz] of cand) {
      const pos = [x + ox, z + oz]; mundo.paredes(pos, hint + ESCALON + 0.05, hint + 1.7, R_CUERPO);
      const g = mundo.suelo(pos[0], pos[1], hint + 0.9, hint - 1.3);
      if (g > -Infinity && Math.hypot(pos[0] - (x + ox), pos[1] - (z + oz)) < 0.2) return { x: pos[0], z: pos[1], feet: g };
    }
    return null;
  }
  function colocarCamina(x, z, feetHint, yaw, pitch = 0) {
    let p = W.colisiones && mundo.n ? ubicarValido(x, z, feetHint) : null;
    if (!p) p = { x, z, feet: feetHint };
    W.enColocacion = true;
    W.x = p.x; W.z = p.z; W.feet = p.feet; actualizarW();
    api.setMode('walk'); api.setLook(yaw ?? api.getLook().yaw, pitch);
    W.activo = true; W.enColocacion = false;
    camera.position.set(W.x, W.feet + OJOS, W.z); pedirSombras();
  }
  function entrarCaminata() {
    // si la cámara actual está sobre suelo válido, usarla; si no, hall de entrada
    const g = mundo.suelo(camera.position.x, camera.position.z, camera.position.y - 1.2, camera.position.y - 4);
    if (g > -Infinity && camera.position.y - g < 3 && W.colisiones) { colocarCamina(camera.position.x, camera.position.z, g, api.getLook().yaw); return; }
    irA('PB', 'Hall de entrada');
  }
  function alCambiarModo(m) {
    if (m !== 'walk') { W.activo = false; return; }
    if (!V.listo || !mundo.n) { W.activo = false; return; }
    if (W.enColocacion) { W.activo = true; return; }
    entrarCaminata();
  }

  // puntos de partida
  const PUNTOS = {
    SS: [['Cocheras oeste', 4.2, 18.2], ['Rampa de acceso norte', 32.0, 19.2], ['Centro del nivel', 14.4, 12.0]],
    PB: [['Hall de entrada', 24.2, 10.2], ['Palier de servicio y escalera', 13.9, 7.4], ['Cocheras PB', 3.2, 17.5], ['Frente · vereda y portones', 37.5, 8.0]],
    EP: [['Gym', 25.0, 4.5], ['Cocheras y motos', 3.5, 16.5], ['Palier de servicio', 13.9, 7.0]],
    P1: [['Palier de ascensores', 14.0, 6.2], ['Unidad C (oeste)', 6.0, 10.0], ['Unidad B (este-norte)', 24.0, 11.0]],
    TIPO: [['Palier de ascensores', 14.0, 6.2], ['Depto A · living', 25.8, 11.4], ['Depto A · master suite', 24.2, 3.5], ['Depto B · living', 3.1, 11.4], ['Depto B · master suite', 4.7, 3.5], ['Balcón A', 24.0, 15.8], ['Balcón B', 5.0, 15.8]],
    P14: [['Solárium este', 24.0, 12.5], ['Solárium oeste', 5.0, 12.5], ['Quincho', 6.0, 3.5], ['Salón o gym', 24.0, 3.5], ['Galería semicubierta', 24.0, 8.4]],
    CALLE: [['Vereda frente · calle Roque González', 41.5, 8.0], ['Costanera norte', 30.0, 30.0]],
  };
  const clavePuntos = (lv) => (lv === 'P14' ? 'P14' : (/^P\d+$/.test(lv) && lv !== 'P1' ? 'TIPO' : lv));
  function irA(lv, nombre) {
    const lista = PUNTOS[clavePuntos(lv)] || PUNTOS.TIPO; const p = lista.find((q) => q[0] === nombre) || lista[0];
    const hint = lv === 'CALLE' ? 0 : nivelesZ[lv];
    const yaw = (lv === 'CALLE' || nombre.startsWith('Frente')) ? Math.PI / 2 : 0; // calle: mirar al edificio (oeste)
    colocarCamina(p[1], -p[2], hint, yaw);
    statusEl.textContent = `Caminata libre · ${lv === 'CALLE' ? 'Exterior' : lv} · ${p[0]} (WASD, arrastrar para mirar, Shift corre).`;
  }

  // ------------------------------------------------------------------ casa de muñeca por nivel
  function casaMuneca(zPiso) {
    casaZ = (zPiso === null || zPiso === undefined) ? null : zPiso; casaActiva = casaZ !== null;
    const planos = casaActiva ? [new THREE.Plane(new THREE.Vector3(0, -1, 0), casaZ + 2.52), new THREE.Plane(new THREE.Vector3(0, 1, 0), -(casaZ - 0.38))] : [];
    // V144: se recortan TODOS los objetos de la escena (rellenos, hall, pines, mobiliario, reposeras, tiras LED), no solo la torre,
    // para que cada casa de muñeca quede aislada y no se vean objetos de otros pisos
    const aplicar = (n) => {
      if (!n.isMesh || !n.material) return;
      for (const m of (Array.isArray(n.material) ? n.material : [n.material])) {
        if (m === skyMat) continue;
        m.clippingPlanes = planos; m.clipShadows = casaActiva; m.side = casaActiva ? THREE.DoubleSide : THREE.FrontSide; m.needsUpdate = true;
      }
    };
    for (const hijo of scene.children) { if (hijo === entorno || hijo.isLight || hijo.userData.noClip) continue; hijo.traverse(aplicar); }
    if (entorno) entorno.visible = !casaActiva;
    scene.fog.density = casaActiva ? 0 : nieblaBase;
    if (casaActiva) statusEl.textContent = `Casa de muñeca activa (nivel NPT ${casaZ.toFixed(2)} m). Arrastrá, WASD o cambiá a Vuelo/Caminata.`;
    pedirSombras();
  }

  // ------------------------------------------------------------------ interfaz
  function seccion(titulo, html) {
    const d = document.createElement('div'); d.innerHTML = `<div class="sec-title">${titulo}</div>${html}`; d.className = 'v136-sec'; return d;
  }
  function construirUI() {
    const niveles = ['SS', 'PB', 'EP', 'P1', ...Array.from({ length: 12 }, (_, i) => 'P' + (i + 2)), 'P14'];
    const rotulo = (l) => ({ SS: 'SS · Subsuelo −2,80', PB: 'PB · ±0,00', EP: 'EP · Entrepiso +2,80', P1: '2° Piso (P1) · 3 unidades', P14: 'Terraza P14' }[l] || `${l} · Planta tipo`);
    const css = document.createElement('style');
    css.textContent = '.v136-sec select,.v136-sec button{width:100%;margin:3px 0;padding:6px;border-radius:6px;border:1px solid var(--border);background:var(--panel2,#1b2531);color:inherit;font:inherit;cursor:pointer}.v136-sec button.on{background:#a8321f;border-color:#d9503a}.v136-sec .fila{display:grid;grid-template-columns:1fr 1fr;gap:6px}.v136-sec label{display:flex;gap:6px;align-items:center;font-size:12px;margin:3px 0}';
    document.head.appendChild(css);
    const cam = seccion('Caminata libre (con colisiones)', `
      <select id="v-nivel">${[...niveles, 'CALLE'].map((l) => `<option value="${l}">${l === 'CALLE' ? 'Exterior · calle y vereda' : rotulo(l)}</option>`).join('')}</select>
      <select id="v-punto"></select>
      <div class="fila"><button id="v-ir" class="primary">Caminar desde aquí</button><button id="v-clic">Elegir punto con clic</button></div>
      <label><input type="checkbox" id="v-colision" checked> Detección de colisiones</label>
      <div style="font-size:11px;color:var(--muted)">Las puertas, portones y ascensores se abren solos al acercarte. Dentro del ascensor aparece la botonera. La pileta y el vacío de la terraza están bloqueados.</div>`);
    const casa = seccion('Casa de muñeca', `
      <select id="v-casa-nivel">${niveles.filter((l) => (/^P(\d+)$/.test(l) && l !== 'P14') || l === 'SS' || l === 'PB' || l === 'EP').map((l) => `<option value="${l}">${{ SS: 'SS −2,80 · 22 cocheras y accesos', PB: 'PB ±0,00 · 17 cocheras, hall y accesos', EP: 'EP +2,80 · 16 cocheras y gym', P1: '2° Piso (P1) · distinta' }[l] || (l + ' · Planta tipo')}</option>`).join('')}</select>
      <div class="fila"><button id="v-casa-on">Ver planta</button><button id="v-casa-off">Salir</button></div>`);
    const grab = seccion('Grabación · clips y video→video (720p)', `
      <div class="fila"><button id="v-rec">● Grabar clip</button><button id="v-tray">⏺ Grabar trayecto</button></div>
      <select id="v-pases"><option value="color">Pase: color</option><option value="color,arcilla,profundidad,normales">Pases: color + arcilla + profundidad + normales</option><option value="arcilla">Pase: arcilla</option><option value="profundidad">Pase: profundidad</option><option value="normales">Pase: normales</option></select>
      <div class="fila"><button id="v-play">▶ Renderizar trayecto</button><button id="v-cargar">Cargar trayecto…</button></div>
      <input id="v-file" type="file" accept=".json" style="display:none">`);
    const ref = aside.querySelector('#cams-ext') ? aside.querySelector('#cams-ext').parentElement : null;
    if (ref) { aside.insertBefore(cam, ref); aside.insertBefore(casa, ref); aside.insertBefore(grab, ref); } else { aside.append(cam, casa, grab); }
    const selN = cam.querySelector('#v-nivel'), selP = cam.querySelector('#v-punto');
    const llenar = () => { selP.innerHTML = (PUNTOS[clavePuntos(selN.value)] || PUNTOS.TIPO).map((p) => `<option>${p[0]}</option>`).join(''); };
    selN.addEventListener('change', llenar); llenar();
    cam.querySelector('#v-ir').addEventListener('click', () => irA(selN.value, selP.value));
    cam.querySelector('#v-colision').addEventListener('change', (e) => { W.colisiones = e.target.checked; });
    const bClic = cam.querySelector('#v-clic');
    bClic.addEventListener('click', () => { modoClic = !modoClic; bClic.classList.toggle('on', modoClic); statusEl.textContent = modoClic ? 'Hacé clic sobre un piso del modelo para caminar desde ese punto (Esc cancela).' : 'Selección por clic cancelada.'; });
    renderer.domElement.addEventListener('pointerdown', (e) => { down = [e.clientX, e.clientY]; });
    renderer.domElement.addEventListener('pointerup', (e) => {
      if (!modoClic || e.button !== 0 || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
      const hit = api.pickAt(e); if (!hit) return;
      const p = hit.point; let hint = p.y;
      if (hit.face && hit.face.normal.y < 0.5) { hint = p.y; }
      modoClic = false; bClic.classList.remove('on'); colocarCamina(p.x, p.z, hint, api.getLook().yaw);
      statusEl.textContent = `Caminata libre desde X=${p.x.toFixed(2)} Y=${(-p.z).toFixed(2)} Z=${p.y.toFixed(2)}.`;
    });
    crearBarra({ W, nivelesZ, getMode: api.getMode, reubicar, aside });
    window.addEventListener('keydown', (e) => { if (e.code === 'Escape' && modoClic) { modoClic = false; bClic.classList.remove('on'); } });
    casa.querySelector('#v-casa-on').addEventListener('click', () => {
      const lv = casa.querySelector('#v-casa-nivel').value, z = nivelesZ[lv];
      api.setMode('orbit'); casaMuneca(z);
      camera.position.set(14.455, z + 22.2, -27.5); controls.target.set(14.455, z + 0.7, -8.65); controls.update();
    });
    casa.querySelector('#v-casa-off').addEventListener('click', () => casaMuneca(null));
    // grabación
    rec = crearGrabador({ renderer, scene, camera, statusEl });
    const bRec = grab.querySelector('#v-rec'), bTr = grab.querySelector('#v-tray'), file = grab.querySelector('#v-file');
    bRec.addEventListener('click', () => { if (rec.G.grabando) { rec.detenerClip(); bRec.textContent = '● Grabar clip'; bRec.classList.remove('on'); } else { rec.iniciarClip(api.getTag()); bRec.textContent = '■ Detener clip'; bRec.classList.add('on'); } });
    bTr.addEventListener('click', () => {
      if (rec.G.grabandoTrayecto) { const t = rec.detenerTrayecto(); bTr.textContent = '⏺ Grabar trayecto'; bTr.classList.remove('on'); rec.guardar(new Blob([JSON.stringify(t)], { type: 'application/json' }), `Torre_Edmon_trayecto_${Date.now()}.json`); }
      else { rec.iniciarTrayecto(); bTr.textContent = '■ Detener trayecto'; bTr.classList.add('on'); }
    });
    grab.querySelector('#v-cargar').addEventListener('click', () => file.click());
    file.addEventListener('change', async () => { const f = file.files[0]; if (!f) return; try { rec.G.trayecto = JSON.parse(await f.text()); statusEl.textContent = `Trayecto cargado: ${rec.G.trayecto.cuadros.length} cuadros.`; } catch (e) { statusEl.textContent = 'Archivo de trayecto inválido.'; } });
    grab.querySelector('#v-play').addEventListener('click', async () => {
      const pases = grab.querySelector('#v-pases').value.split(',');
      await rec.renderizarPases(rec.G.trayecto, pases, api.getTag(), aplicarPose, (dt) => simular(dt));
    });
    // V145: recorridos de cámara por puntos (Caminar y Vuelo) con velocidad, zoom y paneos
    recorrido = crearRecorrido({ scene, camera, renderer, statusEl, aside, api, W, simular, onResize: api.onResize, controls, V, rec, guardarBlob: (b, n) => rec.guardar(b, n) });
  }

  function reubicar() { if (!W.activo) { irA('PB', 'Hall de entrada'); return; } colocarCamina(W.x, W.z, W.feet, api.getLook().yaw); }
  function poseActual() {
    return { p: camera.position.toArray(), q: camera.quaternion.toArray(), fov: camera.fov, W: { x: W.x, z: W.z, feet: W.feet, activo: W.activo }, modo: api.getMode() };
  }
  function aplicarPose(f) {
    camera.position.fromArray(f.p); camera.quaternion.fromArray(f.q); camera.updateMatrixWorld(true);
    if (f.fov && Math.abs(camera.fov - f.fov) > 1e-3) { camera.fov = f.fov; camera.updateProjectionMatrix(); }
    if (f.W) { W.x = f.W.x; W.z = f.W.z; W.feet = f.W.feet; W.activo = f.W.activo; actualizarW(); }
  }
  function simular(dt) {
    let mov = false;
    if (parches) mov = parches.tick(dt, W) || mov;
    if (ascM) mov = ascM.tick(dt, W) || mov;
    if (mov) pedirSombras();
  }

  // ------------------------------------------------------------------ bucle
  function cuadro(dt) {
    if (!V.listo) { renderer.shadowMap.needsUpdate = true; return; }
    if (!rec || !rec.G.reproduciendo) simular(dt);
    if (ascM) ascM.refrescarPopup();
    ajustarResolucion(dt);
    // iluminación interior y sombras de alta resolución alrededor del caminante
    if (W.activo) {
      const adentro = mundo.techo(W.x, W.z, W.feet + 1.0, 3.4) < Infinity;
      luzInterior.position.set(W.x, W.feet + 2.1, W.z); luzInterior.intensity = adentro ? 4.5 : 0;
      hemi.intensity = adentro ? hemiBase * 0.5 : hemiBase * 0.7;
      scene.environmentIntensity = adentro ? 0.2 : 0.55;
      if (Math.hypot(W.x - ultimoCentroSombra[0], W.z - ultimoCentroSombra[1]) > 6) {
        const d = 46; sun.shadow.camera.left = -d; sun.shadow.camera.right = d; sun.shadow.camera.top = d; sun.shadow.camera.bottom = -d; sun.shadow.camera.updateProjectionMatrix();
        sun.target.position.set(W.x, W.feet, W.z); sun.position.set(W.x + 120, W.feet + 165, W.z - 90); sun.target.updateMatrixWorld();
        ultimoCentroSombra = [W.x, W.z]; pedirSombras();
      }
    } else if (luzInterior.intensity) { luzInterior.intensity = 0; hemi.intensity = hemiBase * 0.7; scene.environmentIntensity = 0.55; }
    const ahora = performance.now();
    if (sombrasSucias && ahora - ultimaSombra > 220) { renderer.shadowMap.needsUpdate = true; sombrasSucias = false; ultimaSombra = ahora; }
  }
  function despuesDeRenderizar() { if (rec) rec.alCuadro(poseActual); }

  Object.assign(V, {
    _debug: { W, mundo, get asc() { return ascM; }, get parches() { return parches; }, mover, sueloEn },
    alCargar, cuadro, paso, alCambiarModo, casaMuneca, despuesDeRenderizar, pedirSombras, colocarCamina, irA,
    recorridoTick: (dt) => (recorrido ? recorrido.tick(dt) : false),
    caminando: () => W.activo && V.listo && mundo.n > 0,
  });
  Object.defineProperties(V, { casaActiva: { get: () => casaActiva }, casaZ: { get: () => casaZ } });
  return V;
}
