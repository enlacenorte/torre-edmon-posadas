// Extensión V150 del visor: caminata libre con colisiones post-parches, puertas/ascensores por proximidad,
// casa de muñeca por nivel sin corromper DoubleSide, grabación de clips/trayectos (V2V) y exportación Lumion.
// Coordenadas glTF salvo "canon".
import * as THREE from 'three';
import { Mundo } from './colision.js';
import { parchearPuertas, materialesPorNombre } from './puertas.js';
import { mejorarMateriales, vestirHall, crearRellenos } from './detalle_v137.js';
import { aplicarPinesV139 } from './pines_v139.js';
import { amoblarP1 } from './amoblado_p1.js';
import { aplicarEntornoV145 } from './entorno_v145.js';
import { aplicarV146 } from './ext_v146.js';
import { aplicarV151Torre } from './ext_v151_torre.js';
import { aplicarV151Parque } from './ext_v151_parque.js';
import { poblarCocheras } from './cocheras_v145.js';
import { crearRecorrido } from './recorrido_v145.js';
import { crearAscensores } from './ascensores.js';
import { crearGrabador } from './grabacion.js';
import { crearBarra } from './barra.js';
import { crearExportadorLumion } from './lumion_export.js';

// V150: radio más cómodo (0.23 m) y escalón/caída generosos para transiciones limpias en escaleras, rampas y ascensores
const R_CUERPO = 0.23, OJOS = 1.62, ESCALON = 0.50, CAIDA = 0.90;

export function iniciarV136(api) {
  const { scene, camera, renderer, controls, sun, hemi, statusEl, aside, skyMat } = api;
  const V = { datos: null, listo: false };
  const W = { activo: false, x: 0, z: 0, feet: 0, X: 0, Y: 0, colisiones: true };
  const mundo = new Mundo();
  let torre = null, entorno = null, asc = null, parches = null, relleno = null, ascM = null, rec = null, v151Torre = null, v151Parque = null;
  let nivelesZ = {}, casaZ = null, casaActiva = false, recorrido = null;
  const bloqueosFijos = [];
  let sombrasSucias = true, ultimaSombra = 0, ultimoCentroSombra = [1e9, 1e9], sombraWalkActiva = false;
  let modoClic = false, down = [0, 0];
  let envRT = null;
  const luzInterior = new THREE.PointLight(0xfff0dd, 0, 11, 2); luzInterior.castShadow = false; scene.add(luzInterior);
  const getHemiBase = () => (api.getHemiBase ? api.getHemiBase() : hemi.intensity);
  const getNieblaBase = () => (api.getFogBase ? api.getFogBase() : (scene.fog ? scene.fog.density : 0));

  // ------------------------------------------------------------------ rendimiento, IBL y sombras
  renderer.shadowMap.autoUpdate = false;
  renderer.shadowMap.needsUpdate = true;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));

  function hornearIBL() {
    const pmrem = new THREE.PMREMGenerator(renderer);
    const envGeo = new THREE.SphereGeometry(50, 28, 18);
    const sunDiscGeo = new THREE.SphereGeometry(4.5, 16, 12);
    const sunDiscMat = new THREE.MeshBasicMaterial({ color: sun.color.clone().multiplyScalar(2.6) });
    try {
      const envScene = new THREE.Scene();
      envScene.add(new THREE.Mesh(envGeo, skyMat));
      const sd = (api.getSunDir ? api.getSunDir() : new THREE.Vector3(120, 165, -90).normalize());
      const sunDisc = new THREE.Mesh(sunDiscGeo, sunDiscMat);
      sunDisc.position.copy(sd).multiplyScalar(42);
      envScene.add(sunDisc);
      const prev = envRT;
      envRT = pmrem.fromScene(envScene, 0.025);
      scene.environment = envRT.texture;
      scene.environmentIntensity = W.activo ? 0.24 : 0.58;
      if (prev) prev.dispose();
    } catch (e) {
      console.warn('entorno PMREM', e);
    } finally {
      envGeo.dispose(); sunDiscGeo.dispose(); sunDiscMat.dispose(); pmrem.dispose();
    }
  }
  hornearIBL();

  const pedirSombras = () => { sombrasSucias = true; };

  function restaurarSombrasGlobales() {
    const d = 140;
    sun.shadow.camera.left = -d; sun.shadow.camera.right = d;
    sun.shadow.camera.top = d; sun.shadow.camera.bottom = -d;
    sun.shadow.camera.updateProjectionMatrix();
    const sd = api.getSunDir ? api.getSunDir() : new THREE.Vector3(120, 165, -90).normalize();
    sun.target.position.set(14.5, 18, -8.65);
    sun.position.set(14.5 + sd.x * 225, 18 + sd.y * 225, -8.65 + sd.z * 225);
    sun.target.updateMatrixWorld();
    sombraWalkActiva = false;
    ultimoCentroSombra = [1e9, 1e9];
    pedirSombras();
  }

  // ------------------------------------------------------------------ carga de modelos
  const FILTRO_COLISION = (m) => {
    const n = (m.material && m.material.name) || '';
    if (/PoolWater|RiverParana|Water|Foliage|Leaf|Crown|Tree|Canopy|Hedge|Sky|Cloud/i.test(n)) return false;
    if (m.userData && m.userData.sinColision) return false;
    return true;
  };

  async function alCargar(r) {
    torre = r.torre; entorno = r.entorno; asc = r.asc;
    try {
      V.datos = await (await fetch(`../canon/puertas_animadas_v136.json?rev=${api.rev}`)).json();
    } catch (e) { statusEl.textContent = 'No se pudo cargar puertas_animadas_v136.json'; return; }
    nivelesZ = V.datos.niveles; nivelesZ.P14 = V.datos.terraza.z;

    // 1) Parches, puertas animadas y cierre de ranuras
    const t0 = performance.now();
    parches = parchearPuertas({ torre, datos: V.datos, scene });
    console.info('[V150] parches', parches.informe, `${(performance.now() - t0).toFixed(0)} ms`);
    relleno = null;
    try {
      const rj = await (await fetch(`../canon/rellenos_v137.json?rev=${api.rev}`)).json();
      relleno = crearRellenos({ datos: V.datos, rellenos: rj, mats: parches.mats }); scene.add(relleno);
      console.info('[V150] rellenos', relleno.userData.informe);
    } catch (e) { console.warn('[V150] rellenos', e); }

    // 2) Ascensores A, B y Servicio
    let man; try { man = await (await fetch(`../assets/ascensores.json?rev=${api.rev}`)).json(); } catch (e) { man = null; }
    ascM = crearAscensores({ scene, statusEl, datos: V.datos, caminando: () => W.activo, colocarCamina });
    if (man && asc) await ascM.iniciar(man, asc, parches, parches.mats);

    // 3) Detalle visual, Hall PB, pines V139/V150, mobiliario P1, entorno V145, subsuelo/fachadas V146 y cocheras
    let hall = null, pines = null, ent145 = null, v146 = null, coch = null;
    try {
      hall = vestirHall({ scene, mats: { ...materialesPorNombre(asc), ...parches.mats }, nucleoA: V.datos.nucleos.ascensor_a });
      bloqueosFijos.push(...hall.bloqueos);
      const nDet = mejorarMateriales([torre, entorno, asc, parches.grupo, hall.grupo], renderer);
      pines = aplicarPinesV139({ scene, hall, entorno, torre, parches, relleno });
      bloqueosFijos.push(...pines.bloqueos);
      amoblarP1({ scene });
      ent145 = aplicarEntornoV145({ scene, torre, entorno, mats: parches.mats });
      try {
        v146 = aplicarV146({ scene, torre, entorno, mats: parches.mats });
        bloqueosFijos.push(...v146.bloqueos);
        console.info('[V146] pines', v146.informe);
        window.__v146 = v146.informe;
      } catch (e) {
        console.warn('[V146] falló', e);
        window.__v146 = { error: String(e && e.stack || e) };
      }
      try {
        v151Torre = aplicarV151Torre({ scene, torre, entorno, v146, datos: V.datos, mats: parches.mats, parches });
        bloqueosFijos.push(...v151Torre.bloqueos);
        console.info('[V151] torre y rampas', v151Torre.informe);
        window.__v151Torre = v151Torre.informe;
      } catch (e) { console.warn('[V151] torre falló', e); }
      try {
        v151Parque = aplicarV151Parque({ scene, entorno, mats: parches.mats });
        bloqueosFijos.push(...v151Parque.bloqueos);
        console.info('[V151] parque paraguayo', v151Parque.informe);
        window.__v151Parque = v151Parque.informe;
      } catch (e) { console.warn('[V151] parque falló', e); }
      coch = poblarCocheras({ scene });
      if (coch && Array.isArray(coch.bloqueos)) bloqueosFijos.push(...coch.bloqueos);
      console.info('[V151] cocheras', coch.conteo);
      console.info('[V151] detalle', { materialesConTextura: nDet, luces: hall.luces.length });
    } catch (e) { console.warn('[V151] detalle falló', e); }

    // 4) Colisión construida DESPUÉS de todos los recortes (terrenoSS, rampas V151, balcones técnicos, parque, mármol hall)
    const mesh = [];
    const raicesCol = [
      torre,
      parches && parches.grupo,
      entorno,
      relleno,
      pines && pines.marmolGrupo,
      ent145 && ent145.grupo,
      v146 && v146.grupo,
      v151Torre && v151Torre.grupo,
      v151Parque && v151Parque.grupo,
    ];
    for (const raiz of raicesCol) raiz && raiz.traverse((n) => { if (n.isMesh) mesh.push(n); });
    const t1 = performance.now();
    const info = mundo.construir(mesh, FILTRO_COLISION, [14.5, -8], 260);
    console.info('[V151] colisión', info, `${(performance.now() - t1).toFixed(0)} ms`);
    for (const z of V.datos.terraza.no_ir) {
      bloqueosFijos.push({ x0: z.x[0], x1: z.x[1], z0: -z.y[1], z1: -z.y[0], yMin: V.datos.terraza.z - 2.5, yMax: V.datos.terraza.z + 4, activo: () => true });
    }

    // Registrar los nuevos grupos dinámicos para selección de Pines y Tags
    if (api.registrarPickables) {
      api.registrarPickables(
        parches && parches.grupo,
        relleno,
        hall && hall.grupo,
        pines && pines.grupo,
        pines && pines.marmolGrupo,
        ent145 && ent145.grupo,
        v146 && v146.grupo,
        v151Torre && v151Torre.grupo,
        v151Parque && v151Parque.grupo,
        coch && coch.grupo,
      );
    }

    // 5) Materiales: anisotropía, reflejos y optimización de sombras (sin castShadow en vidrios, agua y entorno lejano)
    const aniso = renderer.capabilities.getMaxAnisotropy();
    const centro = new THREE.Vector3(14.5, 0, -8.65);
    const bs = new THREE.Sphere();
    for (const raiz of [torre, entorno, asc]) raiz && raiz.traverse((n) => {
      if (!n.isMesh || !n.material) return;
      const matsArr = Array.isArray(n.material) ? n.material : [n.material];
      let noSombra = false;
      for (const m of matsArr) {
        if (m.map) m.map.anisotropy = aniso;
        if (/Glass/i.test(m.name)) {
          m.envMapIntensity = 1.65; m.roughness = Math.min(m.roughness ?? 0.1, 0.08);
          noSombra = true;
        } else if (/RiverParana|PoolWater|Water/i.test(m.name)) {
          noSombra = true;
        } else if (/Aluar|Steel|Metal/i.test(m.name)) {
          m.envMapIntensity = 1.25;
        }
      }
      if (noSombra) n.castShadow = false;
      else if (raiz === entorno && n.geometry) {
        if (!n.geometry.boundingSphere) n.geometry.computeBoundingSphere();
        bs.copy(n.geometry.boundingSphere).applyMatrix4(n.matrixWorld);
        if (bs.center.distanceTo(centro) - bs.radius > 110) n.castShadow = false;
      }
    });
    if (api.aplicarAgua) api.aplicarAgua([torre, entorno]);
    for (const raiz of [torre, entorno]) raiz && raiz.traverse((n) => { n.matrixAutoUpdate = false; n.updateMatrix(); });

    V.listo = true;
    restaurarSombrasGlobales();
    construirUI();
    statusEl.textContent = 'Visor V152 listo · Anfiteatro y Costanera armonizados, cocheras SS/PB/EP unificadas, Parque Paraguayo, rampas transitables y exportador Lumion.';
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
    const n = Math.max(1, Math.ceil(dist / 0.11)), sx = dx / n, sz = dz / n;
    for (let i = 0; i < n; i++) {
      const pos = [W.x + sx, W.z + sz];
      if (W.colisiones) {
        mundo.paredes(pos, W.feet + ESCALON + 0.05, W.feet + OJOS, R_CUERPO);
        for (const b of bloqueosActivos()) empujarRect(pos, b, W.feet);
        mundo.paredes(pos, W.feet + ESCALON + 0.05, W.feet + OJOS, R_CUERPO);
        const g = sueloEn(pos[0], pos[1], W.feet, W.feet - CAIDA);
        if (g === -Infinity) {
          const gx = sueloEn(pos[0], W.z, W.feet, W.feet - CAIDA), gz = sueloEn(W.x, pos[1], W.feet, W.feet - CAIDA);
          if (gx > -Infinity && Math.abs(pos[0] - W.x) > 1e-4) { W.x = pos[0]; W.alvo = gx; }
          else if (gz > -Infinity && Math.abs(pos[1] - W.z) > 1e-4) { W.z = pos[1]; W.alvo = gz; }
          continue;
        }
        W.x = pos[0]; W.z = pos[1]; W.alvo = g;
        W.feet += Math.max(-0.24, Math.min(0.24, (g - W.feet))) * 0.62;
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
    if (v.lengthSq() > 0) { v.normalize().multiplyScalar(2.45 * speedMul * (keys.has('ShiftLeft') || keys.has('ShiftRight') ? 2.15 : 1) * dt); mover(v.x, v.z, dt); }
    if (W.colisiones) {
      const g = sueloEn(W.x, W.z, W.feet, W.feet - 6);
      if (g > -Infinity) { const en = ascM && ascM.plataforma(W.x, W.z, W.feet) > -Infinity; W.feet = en ? g : W.feet + (g - W.feet) * Math.min(1, dt * 15); }
    }
    actualizarW(); camera.position.set(W.x, W.feet + OJOS, W.z);
  }
  function actualizarW() { W.X = W.x; W.Y = -W.z; }

  function ubicarValido(x, z, hint) {
    const cand = [[0, 0]];
    for (let r = 0.45; r <= 3; r += 0.45) for (let a = 0; a < 8; a++) cand.push([Math.cos((a * Math.PI) / 4) * r, Math.sin((a * Math.PI) / 4) * r]);
    for (const [ox, oz] of cand) {
      const pos = [x + ox, z + oz];
      mundo.paredes(pos, hint + ESCALON + 0.05, hint + OJOS, R_CUERPO);
      const g = mundo.suelo(pos[0], pos[1], hint + 0.9, hint - 1.3);
      if (g > -Infinity && Math.hypot(pos[0] - (x + ox), pos[1] - (z + oz)) < 0.22) return { x: pos[0], z: pos[1], feet: g };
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
    const g = mundo.suelo(camera.position.x, camera.position.z, camera.position.y - 1.1, camera.position.y - 4);
    if (g > -Infinity && camera.position.y - g < 3.1 && W.colisiones) { colocarCamina(camera.position.x, camera.position.z, g, api.getLook().yaw); return; }
    irA('PB', 'Hall de entrada');
  }
  function alCambiarModo(m) {
    if (m !== 'walk') {
      W.activo = false;
      if (sombraWalkActiva) restaurarSombrasGlobales();
      return;
    }
    if (!V.listo || !mundo.n) { W.activo = false; return; }
    if (W.enColocacion) { W.activo = true; return; }
    entrarCaminata();
  }

  // puntos de partida
  const PUNTOS = {
    SS: [['Cocheras oeste', 4.2, 18.2], ['Rampa de acceso norte', 32.0, 19.2], ['Centro del nivel', 14.4, 12.0]],
    PB: [['Hall de entrada', 24.2, 10.2], ['Vestíbulo Ascensor B', 10.9, 9.0], ['Palier de servicio y escalera', 13.9, 7.4], ['Cocheras PB', 3.2, 17.5], ['Rampa acceso cocheras (vereda)', 40.5, 16.3], ['Frente · vereda y portones', 37.5, 8.0]],
    EP: [['Gym', 25.0, 4.5], ['Cocheras y motos', 3.5, 16.5], ['Palier de servicio', 13.9, 7.0]],
    P1: [['Palier de ascensores', 14.0, 6.2], ['Unidad C (oeste)', 6.0, 10.0], ['Unidad B (este-norte)', 24.0, 11.0]],
    TIPO: [['Palier de ascensores', 14.0, 6.2], ['Depto A · living', 25.8, 11.4], ['Depto A · master suite', 24.2, 3.5], ['Depto B · living', 3.1, 11.4], ['Depto B · master suite', 4.7, 3.5], ['Balcón A', 24.0, 15.8], ['Balcón B', 5.0, 15.8]],
    P14: [['Solárium este', 24.0, 12.5], ['Solárium oeste', 5.0, 12.5], ['Quincho', 6.0, 3.5], ['Salón o gym', 24.0, 3.5], ['Galería semicubierta', 24.0, 8.4]],
    CALLE: [['Vereda frente · calle Roque González', 41.5, 8.0], ['Parque Paraguayo · Solano López y Monolito', 74.5, -92.0], ['Costanera norte', 30.0, 30.0]],
  };
  const clavePuntos = (lv) => (lv === 'P14' ? 'P14' : (/^P\d+$/.test(lv) && lv !== 'P1' ? 'TIPO' : lv));
  function irA(lv, nombre) {
    const lista = PUNTOS[clavePuntos(lv)] || PUNTOS.TIPO; const p = lista.find((q) => q[0] === nombre) || lista[0];
    const hint = lv === 'CALLE' ? 0 : nivelesZ[lv];
    const yaw = (lv === 'CALLE' || nombre.startsWith('Frente') || nombre.includes('Ascensor B')) ? Math.PI / 2 : 0;
    colocarCamina(p[1], -p[2], hint, yaw);
    statusEl.textContent = `Caminata libre · ${lv === 'CALLE' ? 'Exterior' : lv} · ${p[0]} (WASD, arrastrar para mirar, Shift corre).`;
  }

  // ------------------------------------------------------------------ casa de muñeca por nivel (preserva origSide!)
  function casaMuneca(zPiso) {
    casaZ = (zPiso === null || zPiso === undefined) ? null : zPiso; casaActiva = casaZ !== null;
    const planos = casaActiva ? [new THREE.Plane(new THREE.Vector3(0, -1, 0), casaZ + 2.45), new THREE.Plane(new THREE.Vector3(0, 1, 0), -(casaZ - 0.38))] : [];
    const aplicar = (n) => {
      if (!n.isMesh || !n.material) return;
      for (const m of (Array.isArray(n.material) ? n.material : [n.material])) {
        if (m === skyMat) continue;
        if (m.userData.origSide === undefined) m.userData.origSide = m.side;
        m.clippingPlanes = planos;
        m.clipShadows = casaActiva;
        m.side = casaActiva ? THREE.DoubleSide : m.userData.origSide;
        m.needsUpdate = true;
      }
    };
    for (const hijo of scene.children) { if (hijo === entorno || hijo.isLight || hijo.userData.noClip) continue; hijo.traverse(aplicar); }
    if (entorno) entorno.visible = !casaActiva;
    if (scene.fog) scene.fog.density = casaActiva ? 0 : getNieblaBase();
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
    css.textContent = '.v136-sec select,.v136-sec button{width:100%;margin:3px 0;padding:6px 8px;border-radius:6px;border:1px solid var(--border);background:var(--panel2,#1b2531);color:inherit;font:inherit;cursor:pointer;min-height:38px}.v136-sec button.on{background:#a8321f;border-color:#d9503a}.v136-sec .fila{display:grid;grid-template-columns:1fr 1fr;gap:6px}.v136-sec label{display:flex;gap:6px;align-items:center;font-size:12px;margin:3px 0}';
    document.head.appendChild(css);
    const cam = seccion('Caminata libre (con colisiones)', `
      <select id="v-nivel">${[...niveles, 'CALLE'].map((l) => `<option value="${l}">${l === 'CALLE' ? 'Exterior · calle y vereda' : rotulo(l)}</option>`).join('')}</select>
      <select id="v-punto"></select>
      <div class="fila"><button id="v-ir" class="primary">Caminar desde aquí</button><button id="v-clic">Elegir punto con clic</button></div>
      <label><input type="checkbox" id="v-colision" checked> Detección de colisiones</label>
      <div style="font-size:11px;color:var(--muted)">Las puertas, portones y ascensores se abren al acercarte. Dentro de la cabina aparece la botonera sin interferir con WASD.</div>`);
    const casa = seccion('Casa de muñeca', `
      <select id="v-casa-nivel">${niveles.filter((l) => (/^P(\d+)$/.test(l) && l !== 'P14') || l === 'SS' || l === 'PB' || l === 'EP').map((l) => `<option value="${l}">${{ SS: 'SS −2,80 · 22 cocheras y accesos', PB: 'PB ±0,00 · 17 cocheras, hall y accesos', EP: 'EP +2,80 · 16 cocheras y gym', P1: '2° Piso (P1) · 3 unidades' }[l] || (l + ' · Planta tipo')}</option>`).join('')}</select>
      <div class="fila"><button id="v-casa-on">Ver planta</button><button id="v-casa-off">Salir</button></div>`);
    const grab = seccion('Grabación · clips y video a video (720p)', `
      <div class="fila"><button id="v-rec">Grabar clip</button><button id="v-tray">Grabar trayecto</button></div>
      <select id="v-pases"><option value="color">Pase: color</option><option value="color,arcilla,profundidad,normales">Pases: color + arcilla + profundidad + normales</option><option value="arcilla">Pase: arcilla</option><option value="profundidad">Pase: profundidad</option><option value="normales">Pase: normales</option></select>
      <div class="fila"><button id="v-play">Renderizar trayecto</button><button id="v-cargar">Cargar trayecto…</button></div>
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
      const p = hit.point;
      modoClic = false; bClic.classList.remove('on'); colocarCamina(p.x, p.z, p.y, api.getLook().yaw);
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

    rec = crearGrabador({ renderer, scene, camera, statusEl, aplicarPose, simular: (dt) => simular(dt) });
    const bRec = grab.querySelector('#v-rec'), bTr = grab.querySelector('#v-tray'), file = grab.querySelector('#v-file');
    bRec.addEventListener('click', async () => { if (rec.G.grabando) { bRec.textContent = 'Codificando…'; bRec.disabled = true; await rec.detenerClip(); bRec.disabled = false; bRec.textContent = 'Grabar clip'; bRec.classList.remove('on'); } else { rec.iniciarClip(api.getTag()); bRec.textContent = 'Detener clip'; bRec.classList.add('on'); } });
    bTr.addEventListener('click', () => {
      if (rec.G.grabandoTrayecto) { const t = rec.detenerTrayecto(); bTr.textContent = 'Grabar trayecto'; bTr.classList.remove('on'); rec.guardar(new Blob([JSON.stringify(t)], { type: 'application/json' }), `Torre_Edmon_trayecto_${Date.now()}.json`); }
      else { rec.iniciarTrayecto(); bTr.textContent = 'Detener trayecto'; bTr.classList.add('on'); }
    });
    grab.querySelector('#v-cargar').addEventListener('click', () => file.click());
    file.addEventListener('change', async () => { const f = file.files[0]; if (!f) return; try { rec.G.trayecto = JSON.parse(await f.text()); statusEl.textContent = `Trayecto cargado: ${rec.G.trayecto.cuadros.length} cuadros.`; } catch (e) { statusEl.textContent = 'Archivo de trayecto inválido.'; } });
    grab.querySelector('#v-play').addEventListener('click', async () => {
      const pases = grab.querySelector('#v-pases').value.split(',');
      await rec.renderizarPases(rec.G.trayecto, pases, api.getTag(), aplicarPose, (dt) => simular(dt));
    });
    recorrido = crearRecorrido({ scene, camera, renderer, statusEl, aside, api, W, simular, onResize: api.onResize, controls, V, rec, guardarBlob: (b, n) => rec.guardar(b, n) });
    crearExportadorLumion({ scene, statusEl, aside, V, nivelesZ, getContext: () => ({ torre, entorno, asc, parches, relleno, ascM }) });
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
    if (v151Torre) mov = v151Torre.tick(dt, W) || mov;
    if (ascM) mov = ascM.tick(dt, W) || mov;
    if (mov) pedirSombras();
  }

  // ------------------------------------------------------------------ bucle
  function cuadro(dt) {
    if (!V.listo) { renderer.shadowMap.needsUpdate = true; return; }
    if (!rec || !rec.G.reproduciendo) simular(dt);
    if (ascM) ascM.refrescarPopup();
    const hBase = getHemiBase();
    if (W.activo) {
      const adentro = mundo.techo(W.x, W.z, W.feet + 1.0, 3.8) < Infinity;
      luzInterior.position.set(W.x, W.feet + 2.1, W.z); luzInterior.intensity = adentro ? 4.2 : 0;
      hemi.intensity = adentro ? hBase * 0.55 : hBase * 0.78;
      scene.environmentIntensity = adentro ? 0.24 : 0.58;
      if (Math.hypot(W.x - ultimoCentroSombra[0], W.z - ultimoCentroSombra[1]) > 6) {
        const d = 46; sun.shadow.camera.left = -d; sun.shadow.camera.right = d; sun.shadow.camera.top = d; sun.shadow.camera.bottom = -d; sun.shadow.camera.updateProjectionMatrix();
        const sd = api.getSunDir ? api.getSunDir() : new THREE.Vector3(120, 165, -90).normalize();
        sun.target.position.set(W.x, W.feet, W.z);
        sun.position.set(W.x + sd.x * 200, W.feet + sd.y * 200, W.z + sd.z * 200);
        sun.target.updateMatrixWorld();
        ultimoCentroSombra = [W.x, W.z]; sombraWalkActiva = true; pedirSombras();
      }
    } else {
      if (luzInterior.intensity) { luzInterior.intensity = 0; hemi.intensity = hBase * 0.78; scene.environmentIntensity = 0.58; }
      if (sombraWalkActiva) restaurarSombrasGlobales();
    }
    const ahora = performance.now();
    if (sombrasSucias && ahora - ultimaSombra > 220) { renderer.shadowMap.needsUpdate = true; sombrasSucias = false; ultimaSombra = ahora; }
  }
  function despuesDeRenderizar() { if (rec) rec.alCuadro(poseActual); }
  function alCambiarSol() {
    hornearIBL();
    if (W.activo) { ultimoCentroSombra = [1e9, 1e9]; }
    else { restaurarSombrasGlobales(); }
    pedirSombras();
  }

  Object.assign(V, {
    _debug: { W, mundo, get asc() { return ascM; }, get parches() { return parches; }, get v151Torre() { return v151Torre; }, get v151Parque() { return v151Parque; }, mover, sueloEn },
    alCargar, cuadro, paso, alCambiarModo, casaMuneca, despuesDeRenderizar, pedirSombras, colocarCamina, irA, alCambiarSol,
    recorridoTick: (dt) => (recorrido ? recorrido.tick(dt) : false),
    caminando: () => W.activo && V.listo && mundo.n > 0,
  });
  Object.defineProperties(V, { casaActiva: { get: () => casaActiva }, casaZ: { get: () => casaZ } });
  return V;
}
