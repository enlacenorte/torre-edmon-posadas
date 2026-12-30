// Extensión V155 del visor: caminata libre con colisiones precalculadas/post-parches, puertas/ascensores,
// mobiliario y materiales PBR refinados, consolidación estática (<=400 draw calls), soporte GLB horneado + ?dev=1,
// barra flotante 2.0 dirigida por eventos, panel lateral en 4 pestañas, <= 5 luces en escena y exportación Lumion.
import * as THREE from 'three';
import { Mundo } from './colision.js';
import { parchearPuertas, materialesPorNombre } from './puertas.js';
import { mejorarMateriales, vestirHall, crearRellenos } from './detalle_v137.js';
import { aplicarPinesV139 } from './pines_v139.js';
import { amoblarP1 } from './amoblado_p1.js';
import { aplicarMobiliarioV155 } from './mobiliario_v155.js';
import { aplicarEntornoV145 } from './entorno_v145.js';
import { aplicarV146 } from './ext_v146.js';
import { aplicarV151Torre } from './ext_v151_torre.js';
import { aplicarV151Parque } from './ext_v151_parque.js';
import { poblarCocheras } from './cocheras_v145.js';
import { crearRecorrido } from './recorrido_v145.js';
import { crearAscensores } from './ascensores.js';
import { crearGrabador } from './grabacion.js';
import { crearBarra, resolverNivelPorZ } from './barra.js';
import { crearExportadorLumion } from './lumion_export.js';
import { consolidarGrupo, construirBVHPickables } from './lote.js';
import { Estado } from './estado.js';
import { exportarRaicesGLB } from './hornear_glb.js';

const R_CUERPO = 0.23, OJOS = 1.62, ESCALON = 0.50, CAIDA = 0.90;
// Temporales reutilizables a nivel de módulo (0 asignaciones por cuadro en paso())
const _f = new THREE.Vector3(), _r = new THREE.Vector3(), _v = new THREE.Vector3();

export function iniciarV136(api) {
  const { scene, camera, renderer, controls, sun, hemi, statusEl, aside, skyMat } = api;
  const V = { datos: null, listo: false };
  const W = { activo: false, x: 0, z: 0, feet: 0, X: 0, Y: 0, colisiones: true };
  const mundo = new Mundo();
  let torre = null, entorno = null, asc = null, parches = null, relleno = null, ascM = null, rec = null;
  let hall = null, pines = null, ent145 = null, v146 = null, v151Torre = null, v151Parque = null, coch = null, amobP1 = null, mobV155 = null;
  let nivelesZ = {}, nivelesOrdenados = [], casaZ = null, casaActiva = false, recorrido = null;
  let bloqueosFijos = [];
  let sombrasSucias = true, ultimaSombra = 0, ultimoCentroSombra = [1e9, 1e9], sombraWalkActiva = false;
  let modoClic = false, down = [0, 0];
  let envRT = null, barraUI = null;
  let hitTagsBaked = null;

  // Luz dinámica interior (mantiene total de luces <= 5 en toda la escena: hemi + sun + fill + luzInterior + luzHall)
  const luzInterior = new THREE.PointLight(0xfff1de, 0, 14, 1.6);
  luzInterior.castShadow = false;
  scene.add(luzInterior);

  const pedirRender = () => { if (api.pedirRender) api.pedirRender(); };
  const getHemiBase = () => (api.getHemiBase ? api.getHemiBase() : hemi.intensity);
  const getNieblaBase = () => (api.getFogBase ? api.getFogBase() : (scene.fog ? scene.fog.density : 0));

  renderer.shadowMap.autoUpdate = false;
  renderer.shadowMap.needsUpdate = true;

  // IBL PMREM enriquecido (domo celeste + sol + rebote cálido arquitectónico inferior -> mejor definición en aluminio, mármol y madera)
  function hornearIBL() {
    const pmrem = new THREE.PMREMGenerator(renderer);
    const envGeo = new THREE.SphereGeometry(50, 28, 18);
    const sunDiscGeo = new THREE.SphereGeometry(4.8, 16, 12);
    const sunDiscMat = new THREE.MeshBasicMaterial({ color: sun.color.clone().multiplyScalar(2.8) });
    const bounceGeo = new THREE.PlaneGeometry(60, 60);
    const bounceMat = new THREE.MeshBasicMaterial({ color: 0x9b8e7c, side: THREE.DoubleSide });
    try {
      const envScene = new THREE.Scene();
      envScene.add(new THREE.Mesh(envGeo, skyMat));
      const sd = (api.getSunDir ? api.getSunDir() : new THREE.Vector3(120, 165, -90).normalize());
      const sunDisc = new THREE.Mesh(sunDiscGeo, sunDiscMat);
      sunDisc.position.copy(sd).multiplyScalar(42);
      envScene.add(sunDisc);
      const bounce = new THREE.Mesh(bounceGeo, bounceMat);
      bounce.rotation.x = -Math.PI / 2; bounce.position.y = -18;
      envScene.add(bounce);
      const prev = envRT;
      envRT = pmrem.fromScene(envScene, 0.022);
      scene.environment = envRT.texture;
      scene.environmentIntensity = W.activo ? 0.42 : 0.72;
      if (prev) prev.dispose();
    } catch (e) {
      console.warn('entorno PMREM', e);
    } finally {
      envGeo.dispose(); sunDiscGeo.dispose(); sunDiscMat.dispose(); bounceGeo.dispose(); bounceMat.dispose(); pmrem.dispose();
    }
  }
  // hornearIBL() se invoca una sola vez en applySunPreset('atardecer') -> alCambiarSol() (evita doble PMREM en el arranque)

  const pedirSombras = () => { sombrasSucias = true; pedirRender(); };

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

  const FILTRO_COLISION = (m) => {
    const n = (m.material && m.material.name) || '';
    if (/PoolWater|RiverParana|Water|Foliage|Leaf|Crown|Tree|Canopy|Hedge|Sky|Cloud/i.test(n)) return false;
    if (m.userData && m.userData.sinColision) return false;
    return true;
  };

  const SIN_SOMBRA_RE = /Glass|RiverParana|PoolWater|Water|ParkingLine|Sign_|Display|HallMarmol|HallCuadro|CocherasEtiquetas|BarrancaGrass|RoadAsphalt|CostaneraMedian|PromenadeStone|AnfiStageFloor|BikePathRed|BeachSand|ParaguayShore|Soil|PoolTile|PoolDeck|RugWarm|CespedP1|GymRubber|GymMirror|LedPanel|ParkLampWarm|ExitGreen|EVGreen|Flower|Fern|VerticalGarden|RampaCemento|BalconTecnicoDesplegado|InteriorFloor|InteriorWall|OakCeiling|BedLinen|BedThrow|PlacardWood|CeramicWhite|OvenGlass|GrillHearth|ACUnitWhite|FireRed|Skyline|Obelisk|TinRoof|AnfiMural|BasaltTalud|V155_VC_Matte/i;

  function aplicarEsteticaMateriales(raices, incluirEntorno = true) {
    const aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
    const centro = new THREE.Vector3(14.5, 0, -8.65);
    const bs = new THREE.Sphere();
    for (const raiz of raices) raiz && raiz.traverse((n) => {
      if (!n.isMesh || !n.material) return;
      const matsArr = Array.isArray(n.material) ? n.material : [n.material];
      let noSombra = false;
      for (const m of matsArr) {
        if (m.map) m.map.anisotropy = aniso;
        if (SIN_SOMBRA_RE.test(m.name || '')) noSombra = true;
        if (/Glass/i.test(m.name)) {
          m.envMapIntensity = 1.85; m.roughness = Math.min(m.roughness ?? 0.08, 0.06);
        } else if (/LogoRelieveMetal/i.test(m.name)) {
          m.envMapIntensity = 2.0;
        } else if (/Aluar|Steel|Metal|Brass/i.test(m.name)) {
          m.envMapIntensity = 1.40;
        } else if (/MarmolNegroHall/i.test(m.name)) {
          m.roughness = 0.11; m.metalness = 0.10; m.envMapIntensity = 1.65;
          if (m.clearcoat !== undefined) { m.clearcoat = 0.85; m.clearcoatRoughness = 0.08; }
        }
      }
      if (noSombra) n.castShadow = false;
      else if (incluirEntorno && raiz === entorno && n.geometry) {
        if (!n.geometry.boundingSphere) n.geometry.computeBoundingSphere();
        bs.copy(n.geometry.boundingSphere).applyMatrix4(n.matrixWorld);
        if (bs.center.distanceTo(centro) - bs.radius > 110) n.castShadow = false;
      }
    });
    mejorarMateriales(raices, renderer);
    if (api.aplicarAgua) api.aplicarAgua(raices);
  }

  /** Llamado cuando llega el entorno en carga progresiva (si se mostró la torre primero). */
  function alCargarEntornoTardio(ent) {
    entorno = ent;
    aplicarEsteticaMateriales([entorno], true);
    entorno.traverse((n) => { n.matrixAutoUpdate = false; n.updateMatrix(); });
    if (api.reconstruirPickables) api.reconstruirPickables();
    pedirSombras();
  }

  async function alCargar(r) {
    torre = r.torre; entorno = r.entorno; asc = r.asc;
    const horneado = !!r.horneado;
    const meta = r.horneadoMeta || null;
    try {
      V.datos = r.datosPre || await (await fetch(`../canon/puertas_animadas_v136.json?rev=${api.rev}`)).json();
    } catch (e) { statusEl.textContent = 'No se pudo cargar puertas_animadas_v136.json'; return; }
    nivelesZ = { ...V.datos.niveles, P14: V.datos.terraza.z };
    nivelesOrdenados = Object.entries(nivelesZ).sort((a, b) => a[1] - b[1]);

    if (horneado && meta) {
      // =========================================================================
      // CAMINO RÁPIDO HORNEADO (V155): 0 retirarTriangulos, 0 parches estáticos, colisión binaria directa (< 4 s!)
      // =========================================================================
      const t0 = performance.now();
      parches = parchearPuertas({ torre, datos: V.datos, scene, soloDinamicas: true, hitTags: meta.hitTags || {} });
      let man = r.ascManPre || null;
      if (!man) { try { man = await (await fetch(`../assets/ascensores.json?rev=${api.rev}`)).json(); } catch { man = null; } }
      ascM = crearAscensores({ scene, statusEl, datos: V.datos, caminando: () => W.activo, colocarCamina });
      if (man && asc) await ascM.iniciar(man, asc, parches, parches.mats);

      // Restaurar únicamente la luz única cálida del atrio doble altura + bloqueos estáticos + puertas técnicas/convoy dinámicos
      const luzHall = new THREE.PointLight(0xffe8c6, 11.0, 18.0, 1.8);
      luzHall.position.set(19.2, 4.75, -11.2); luzHall.castShadow = false; scene.add(luzHall);
      hall = { grupo: null, luces: [luzHall], bloqueos: [] };

      v151Torre = aplicarV151Torre({ scene, torre, entorno, v146: null, datos: V.datos, mats: parches.mats, parches, soloDinamicas: true });
      bloqueosFijos.push(...v151Torre.bloqueos);
      for (const b of (meta.bloqueosFijos || [])) {
        bloqueosFijos.push({ x0: b[0], x1: b[1], z0: b[2], z1: b[3], yMin: b[4], yMax: b[5], activo: () => true });
      }
      // Cargar colisión binaria precalculada y liberar inmediatamente el buffer temporal
      if (r.colisionBuf) {
        const tc = performance.now();
        const info = mundo.cargarBinario(r.colisionBuf);
        r.colisionBuf = null;
        console.info('[V155] colisión binaria', info, `${(performance.now() - tc).toFixed(0)} ms`);
      }
      aplicarEsteticaMateriales([torre, entorno, asc, parches.grupo, v151Torre.grupo], true);
      for (const raiz of [torre, entorno]) raiz && raiz.traverse((n) => { n.matrixAutoUpdate = false; n.updateMatrix(); });
      console.info(`[V155] inicio horneado listo en ${(performance.now() - t0).toFixed(0)} ms`);
    } else {
      // =========================================================================
      // CAMINO LIVE (?dev=1 o ?hornear=1): aplica parches en vivo, mobiliario V155 y consolida con lote.js
      // =========================================================================
      const t0 = performance.now();
      parches = parchearPuertas({ torre, datos: V.datos, scene });
      hitTagsBaked = parches.informe.retirados || {};
      console.info('[V155] parches', parches.informe, `${(performance.now() - t0).toFixed(0)} ms`);

      try {
        const rj = await (await fetch(`../canon/rellenos_v137.json?rev=${api.rev}`)).json();
        relleno = crearRellenos({ datos: V.datos, rellenos: rj, mats: parches.mats }); scene.add(relleno);
      } catch (e) { console.warn('[V155] rellenos', e); }

      let man = r.ascManPre || null;
      if (!man) { try { man = await (await fetch(`../assets/ascensores.json?rev=${api.rev}`)).json(); } catch { man = null; } }
      ascM = crearAscensores({ scene, statusEl, datos: V.datos, caminando: () => W.activo, colocarCamina });
      if (man && asc) await ascM.iniciar(man, asc, parches, parches.mats);

      let hitos = null;
      try {
        const hj = await (await fetch(`../canon/hitos_v155.json?rev=${api.rev}`)).json();
        hitos = hj.hitos || null;
      } catch {}

      try {
        hall = vestirHall({ scene, mats: { ...materialesPorNombre(asc), ...parches.mats }, nucleoA: V.datos.nucleos.ascensor_a });
        bloqueosFijos.push(...hall.bloqueos);
        pines = aplicarPinesV139({ scene, hall, entorno, torre, parches, relleno });
        bloqueosFijos.push(...pines.bloqueos);
        amobP1 = amoblarP1({ scene });
        mobV155 = aplicarMobiliarioV155({ scene, datos: V.datos });
        ent145 = aplicarEntornoV145({ scene, torre, entorno, mats: parches.mats });
        try {
          v146 = aplicarV146({ scene, torre, entorno, mats: parches.mats });
          bloqueosFijos.push(...v146.bloqueos);
          window.__v146 = v146.informe;
        } catch (e) { console.warn('[V146] falló', e); }
        try {
          v151Torre = aplicarV151Torre({ scene, torre, entorno, v146, datos: V.datos, mats: parches.mats, parches });
          bloqueosFijos.push(...v151Torre.bloqueos);
          window.__v151Torre = v151Torre.informe;
        } catch (e) { console.warn('[V151] torre falló', e); }
        try {
          v151Parque = aplicarV151Parque({ scene, entorno, mats: parches.mats, hitos });
          bloqueosFijos.push(...v151Parque.bloqueos);
          window.__v151Parque = v151Parque.informe;
        } catch (e) { console.warn('[V151] parque falló', e); }
        coch = poblarCocheras({ scene });
        if (coch && Array.isArray(coch.bloqueos)) bloqueosFijos.push(...coch.bloqueos);
      } catch (e) { console.warn('[V155] detalle falló', e); }

      // Colisión construida ANTES de consolidar geometría estática (conserva intactos todos los triángulos caminables)
      const mesh = [];
      const raicesCol = [
        torre, parches && parches.grupo, entorno, relleno,
        pines && pines.marmolGrupo, ent145 && ent145.grupo,
        v146 && v146.grupo, v151Torre && v151Torre.grupo, v151Parque && v151Parque.grupo,
      ];
      for (const raiz of raicesCol) raiz && raiz.traverse((n) => { if (n.isMesh) mesh.push(n); });
      const t1 = performance.now();
      const info = mundo.construir(mesh, FILTRO_COLISION, [14.5, -8], 260);
      console.info('[V155] colisión', info, `${(performance.now() - t1).toFixed(0)} ms`);

      for (const z of V.datos.terraza.no_ir) {
        bloqueosFijos.push({ x0: z.x[0], x1: z.x[1], z0: -z.y[1], z1: -z.y[0], yMin: V.datos.terraza.z - 2.5, yMax: V.datos.terraza.z + 4, activo: () => true });
      }

      // Fase 2.2: Consolidación de mallas estáticas por material (5.138 draw calls -> <= 350!)
      const tb = performance.now();
      const gruposBatch = [
        parches && parches.grupo, relleno, hall && hall.grupo, pines && pines.grupo, pines && pines.marmolGrupo,
        amobP1, mobV155 && mobV155.grupo, ent145 && ent145.grupo, v146 && v146.grupo,
        v151Torre && v151Torre.grupo, v151Parque && v151Parque.grupo, coch && coch.grupo,
      ];
      let sumAntes = 0, sumDespues = 0;
      for (const g of gruposBatch) {
        if (!g) continue;
        const rB = consolidarGrupo(g);
        sumAntes += rB.antes; sumDespues += rB.despues;
      }
      console.info(`[V155] batching estático: ${sumAntes} -> ${sumDespues} mallas (${(performance.now() - tb).toFixed(0)} ms)`);

      aplicarEsteticaMateriales([torre, entorno, asc, ...gruposBatch.filter(Boolean)], true);
      for (const raiz of [torre, entorno]) raiz && raiz.traverse((n) => { n.matrixAutoUpdate = false; n.updateMatrix(); });
    }

    // Reconstruir pickables limpios + BVH (< 2 ms por clic)
    if (api.reconstruirPickables) api.reconstruirPickables();
    else if (api.registrarPickables) {
      api.registrarPickables(
        parches && parches.grupo, relleno, hall && hall.grupo, pines && pines.grupo, pines && pines.marmolGrupo,
        amobP1, mobV155 && mobV155.grupo, ent145 && ent145.grupo, v146 && v146.grupo,
        v151Torre && v151Torre.grupo, v151Parque && v151Parque.grupo, coch && coch.grupo,
      );
    }

    V.listo = true;
    if (ascM) ascM.actualizarVisibilidad(casaActiva ? casaZ : camera.position.y, true);
    restaurarSombrasGlobales();
    construirUI();
    pedirRender();
    statusEl.textContent = `Visor V155 listo (${horneado ? 'horneado meshopt' : 'dev'}) · PBR refinado, sol NOAA, colisiones y barra 2.0.`;
    if (api.getMode() === 'walk') entrarCaminata();
  }

  // ------------------------------------------------------------------ exportación de horneado (?hornear=1)
  async function exportarHorneado() {
    const torreStatic = [
      torre, parches && parches.grupo, relleno, hall && hall.grupo, pines && pines.grupo, pines && pines.marmolGrupo,
      amobP1, mobV155 && mobV155.grupo, v146 && v146.grupo, v151Torre && v151Torre.grupo, coch && coch.grupo,
    ].filter(Boolean);
    const entornoStatic = [
      entorno, ent145 && ent145.grupo, v151Parque && v151Parque.grupo,
    ].filter(Boolean);
    const tGLB = await exportarRaicesGLB(torreStatic);
    const eGLB = await exportarRaicesGLB(entornoStatic);
    const colBuf = new Uint8Array(mundo.serializar());
    const bloqArr = bloqueosFijos.map((b) => [b.x0, b.x1, b.z0, b.z1, b.yMin, b.yMax]);
    const meta = {
      version: 'V155',
      created_at: new Date().toISOString(),
      hitTags: hitTagsBaked || {},
      bloqueosFijos: bloqArr,
      stats: { torre: tGLB.stats, entorno: eGLB.stats, colisionBytes: colBuf.byteLength, colisionTris: mundo.n },
    };
    return { torreBytes: tGLB.bytes, entornoBytes: eGLB.bytes, colisionBytes: colBuf, meta };
  }

  // ------------------------------------------------------------------ caminata
  function bloqueosActivos() { return [...(ascM ? ascM.bloqueos() : []), ...bloqueosFijos, ...(parches ? parches.bloqueos : [])]; }
  function empujarRect(pos, b, feet) {
    if (feet < b.yMin || feet > b.yMax || !b.activo()) return;
    const cx = Math.max(b.x0, Math.min(pos[0], b.x1)), cz = Math.max(b.z0, Math.min(pos[1], b.z1));
    const dx = pos[0] - cx, dz = pos[1] - cz, d = Math.hypot(dx, dz);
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
  // Cero asignaciones por cuadro: usa _f, _r, _v a nivel de módulo
  function paso(dt, keys, speedMul) {
    const q = camera.quaternion;
    _f.set(0, 0, -1).applyQuaternion(q); _f.y = 0;
    if (_f.lengthSq() < 1e-6) _f.set(0, 0, -1); else _f.normalize();
    _r.set(-_f.z, 0, _f.x);
    _v.set(0, 0, 0);
    if (keys.has('KeyW') || keys.has('ArrowUp')) _v.add(_f);
    if (keys.has('KeyS') || keys.has('ArrowDown')) _v.sub(_f);
    if (keys.has('KeyD') || keys.has('ArrowRight')) _v.add(_r);
    if (keys.has('KeyA') || keys.has('ArrowLeft')) _v.sub(_r);
    let movio = false;
    if (_v.lengthSq() > 0) {
      _v.normalize().multiplyScalar(2.45 * speedMul * (keys.has('ShiftLeft') || keys.has('ShiftRight') ? 2.15 : 1) * dt);
      mover(_v.x, _v.z, dt);
      movio = true;
    }
    if (W.colisiones) {
      const g = sueloEn(W.x, W.z, W.feet, W.feet - 6);
      if (g > -Infinity) {
        const en = ascM && ascM.plataforma(W.x, W.z, W.feet) > -Infinity;
        const nuevo = en ? g : W.feet + (g - W.feet) * Math.min(1, dt * 15);
        if (Math.abs(nuevo - W.feet) > 1e-4) movio = true;
        W.feet = nuevo;
      }
    }
    actualizarW(); camera.position.set(W.x, W.feet + OJOS, W.z);
    return movio;
  }
  function actualizarW() {
    W.X = W.x; W.Y = -W.z;
    if (W.activo && nivelesOrdenados.length) {
      Estado.set('nivel', resolverNivelPorZ(nivelesOrdenados, W.feet));
    }
  }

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
    W.x = p.x; W.z = p.z; W.feet = p.feet;
    api.setMode('walk'); api.setLook(yaw ?? api.getLook().yaw, pitch);
    W.activo = true; W.enColocacion = false;
    actualizarW();
    camera.position.set(W.x, W.feet + OJOS, W.z); pedirSombras();
  }
  function entrarCaminata() {
    const g = mundo.suelo(camera.position.x, camera.position.z, camera.position.y - 1.1, camera.position.y - 4);
    if (g > -Infinity && camera.position.y - g < 3.1 && W.colisiones) { colocarCamina(camera.position.x, camera.position.z, g, api.getLook().yaw); return; }
    irA('PB', 'Hall de entrada');
  }
  function alCambiarModo(m) {
    Estado.set('modo', m);
    if (m !== 'walk') {
      W.activo = false;
      Estado.set('nivel', '—');
      if (sombraWalkActiva) restaurarSombrasGlobales();
      return;
    }
    if (!V.listo || !mundo.n) { W.activo = false; return; }
    if (W.enColocacion) { W.activo = true; return; }
    entrarCaminata();
  }

  const PUNTOS = {
    SS: [['Cocheras oeste', 4.2, 18.2], ['Rampa de acceso norte', 32.0, 19.2], ['Centro del nivel', 14.4, 12.0]],
    PB: [['Hall de entrada', 24.2, 10.2], ['Vestíbulo Ascensor B', 10.9, 9.0], ['Palier de servicio y escalera', 13.9, 7.4], ['Cocheras PB', 3.2, 17.5], ['Rampa acceso cocheras (vereda)', 40.5, 16.3], ['Frente · vereda y portones', 37.5, 8.0]],
    EP: [['Gym', 25.0, 4.5], ['Cocheras y motos', 3.5, 16.5], ['Palier de servicio', 13.9, 7.0]],
    P1: [['Palier de ascensores', 14.0, 6.2], ['Unidad C (oeste)', 6.0, 10.0], ['Unidad B (este-norte)', 24.0, 11.0]],
    TIPO: [['Depto A · living', 25.8, 11.4], ['Palier de ascensores', 14.0, 6.2], ['Depto A · master suite', 24.2, 3.5], ['Depto B · living', 3.1, 11.4], ['Depto B · master suite', 4.7, 3.5], ['Balcón A', 24.0, 15.8], ['Balcón B', 5.0, 15.8]],
    P14: [['Solárium este', 24.0, 12.5], ['Solárium oeste', 5.0, 12.5], ['Quincho', 6.0, 3.5], ['Salón o gym', 24.0, 3.5], ['Galería semicubierta', 24.0, 8.4]],
    CALLE: [['Vereda frente · calle Roque González', 41.5, 8.0], ['Parque Paraguayo · Solano López y Monolito', 74.5, -92.0], ['Costanera norte', 30.0, 30.0]],
  };
  const clavePuntos = (lv) => (lv === 'P14' ? 'P14' : (/^P\d+$/.test(lv) && lv !== 'P1' ? 'TIPO' : lv));
  function irA(lv, nombre) {
    const lista = PUNTOS[clavePuntos(lv)] || PUNTOS.TIPO; const p = (nombre && lista.find((q) => q[0] === nombre)) || lista[0];
    const hint = lv === 'CALLE' ? 0 : (nivelesZ[lv] ?? 0);
    const yaw = (lv === 'CALLE' || p[0].startsWith('Frente') || p[0].includes('Ascensor B')) ? Math.PI / 2 : 0;
    colocarCamina(p[1], -p[2], hint, yaw);
    if (barraUI && barraUI.selNivel) barraUI.selNivel.value = lv;
    statusEl.textContent = `Caminata libre · ${lv === 'CALLE' ? 'Exterior' : lv} · ${p[0]} (WASD, arrastrar para mirar, Shift corre).`;
  }

  // ------------------------------------------------------------------ casa de muñeca optimizada (evita recompilar materiales innecesarios)
  let ultimoEstadoCasa = false;
  function casaMuneca(zPiso) {
    casaZ = (zPiso === null || zPiso === undefined) ? null : zPiso;
    casaActiva = casaZ !== null;
    const planos = casaActiva ? [new THREE.Plane(new THREE.Vector3(0, -1, 0), casaZ + 2.45), new THREE.Plane(new THREE.Vector3(0, 1, 0), -(casaZ - 0.38))] : [];
    const cambioModo = casaActiva !== ultimoEstadoCasa;
    ultimoEstadoCasa = casaActiva;
    const hechos = new Set();
    const aplicar = (n) => {
      if (!n.isMesh || !n.material) return;
      for (const m of (Array.isArray(n.material) ? n.material : [n.material])) {
        if (m === skyMat || hechos.has(m)) continue;
        hechos.add(m);
        if (m.userData.origSide === undefined) m.userData.origSide = m.side;
        m.clippingPlanes = planos;
        m.clipShadows = casaActiva;
        if (cambioModo) {
          m.side = casaActiva ? THREE.DoubleSide : m.userData.origSide;
          m.needsUpdate = true;
        }
      }
    };
    for (const hijo of scene.children) { if (hijo === entorno || hijo.isLight || hijo.userData.noClip) continue; hijo.traverse(aplicar); }
    if (entorno) entorno.visible = !casaActiva;
    if (scene.fog) scene.fog.density = casaActiva ? 0 : getNieblaBase();
    if (ascM) ascM.actualizarVisibilidad(casaActiva ? casaZ : camera.position.y, true);
    Estado.patch({ casaActiva, casaZ });
    if (casaActiva) statusEl.textContent = `Casa de muñeca activa (nivel NPT ${casaZ.toFixed(2)} m). Arrastrá, WASD o cambiá a Vuelo/Caminata.`;
    pedirSombras();
  }

  // ------------------------------------------------------------------ interfaz: 4 pestañas en barra lateral + Barra Flotante 2.0
  function seccion(titulo, html, tab = 'explorar') {
    const d = document.createElement('div');
    d.innerHTML = `<div class="sec-title">${titulo}</div>${html}`;
    d.className = 'v136-sec';
    d.dataset.tab = tab;
    return d;
  }

  function organizarPestanasSidebar() {
    const TAB_LS = 'torre_edmon_tab_v155';
    const css = document.createElement('style');
    css.textContent = `
      .edmon-tabs{ display:grid; grid-template-columns:repeat(4,1fr); gap:4px; background:#121417; padding:4px; border-radius:8px; border:1px solid var(--border); }
      .edmon-tabs button{ min-height:44px; padding:6px 4px; font-size:11.5px; font-weight:600; border-radius:6px; border:1px solid transparent; background:transparent; color:#b3aea6; }
      .edmon-tabs button:hover{ color:#f0eae0; background:#1c2026; }
      .edmon-tabs button[aria-selected="true"]{ background:#2b241a; border-color:var(--accent); color:#f5e2bc; }
      aside [data-tab].tab-hidden{ display:none !important; }
    `;
    document.head.appendChild(css);

    const nav = document.createElement('div');
    nav.className = 'edmon-tabs';
    nav.setAttribute('role', 'tablist');
    nav.setAttribute('aria-label', 'Secciones del panel');
    const defs = [
      ['explorar', 'Explorar'],
      ['capturar', 'Capturar'],
      ['revisar', 'Revisar'],
      ['exportar', 'Exportar'],
    ];
    const tabBtns = {};
    for (const [id, lbl] of defs) {
      const b = document.createElement('button');
      b.type = 'button'; b.role = 'tab'; b.textContent = lbl; b.dataset.tabBtn = id;
      b.addEventListener('click', () => activarTab(id));
      nav.appendChild(b);
      tabBtns[id] = b;
    }

    // Insertar barra de pestañas justo debajo del encabezado (primer hijo de aside)
    const headerDiv = aside.firstElementChild;
    if (headerDiv && headerDiv.nextSibling) aside.insertBefore(nav, headerDiv.nextSibling);
    else aside.prepend(nav);

    function activarTab(id) {
      for (const [k, b] of Object.entries(tabBtns)) b.setAttribute('aria-selected', String(k === id));
      aside.querySelectorAll('[data-tab]').forEach((el) => {
        el.classList.toggle('tab-hidden', el.dataset.tab !== id);
        if (el.dataset.tab === id) el.classList.remove('v-cerrada');
      });
      try { localStorage.setItem(TAB_LS, id); } catch {}
    }

    let saved = 'explorar';
    try { const s = localStorage.getItem(TAB_LS); if (s && tabBtns[s]) saved = s; } catch {}
    activarTab(saved);
    return { activarTab };
  }

  function construirUI() {
    const niveles = ['SS', 'PB', 'EP', 'P1', ...Array.from({ length: 12 }, (_, i) => 'P' + (i + 2)), 'P14'];
    const rotulo = (l) => ({ SS: 'SS · Subsuelo −2,80', PB: 'PB · ±0,00', EP: 'EP · Entrepiso +2,80', P1: '2° Piso (P1) · 3 unidades', P14: 'Terraza P14' }[l] || `${l} · Planta tipo`);
    const css = document.createElement('style');
    css.textContent = '.v136-sec select,.v136-sec button{width:100%;margin:3px 0;padding:8px 10px;border-radius:6px;border:1px solid var(--border);background:#1b212a;color:inherit;font:inherit;cursor:pointer;min-height:44px}.v136-sec button.on{background:#a8321f;border-color:#d9503a}.v136-sec .fila{display:grid;grid-template-columns:1fr 1fr;gap:6px}.v136-sec label{display:flex;gap:8px;align-items:center;font-size:12px;margin:4px 0;min-height:44px;cursor:pointer}.v136-sec input[type="checkbox"]{width:20px;height:20px;min-width:20px;min-height:20px;accent-color:var(--accent)}';
    document.head.appendChild(css);

    const cam = seccion('Caminata libre (con colisiones)', `
      <select id="v-nivel">${[...niveles, 'CALLE'].map((l) => `<option value="${l}">${l === 'CALLE' ? 'Exterior · calle y vereda' : rotulo(l)}</option>`).join('')}</select>
      <select id="v-punto"></select>
      <div class="fila"><button id="v-ir" class="primary">Caminar desde aquí</button><button id="v-clic">Elegir punto con clic</button></div>
      <label><input type="checkbox" id="v-colision" checked> Detección de colisiones</label>
      <div style="font-size:11px;color:var(--muted)">Puertas, portones y ascensores se abren al acercarte. Dentro de la cabina aparece la botonera sin interferir con WASD.</div>`, 'explorar');

    const casa = seccion('Casa de muñeca', `
      <select id="v-casa-nivel">${niveles.filter((l) => (/^P(\d+)$/.test(l) && l !== 'P14') || l === 'SS' || l === 'PB' || l === 'EP').map((l) => `<option value="${l}">${{ SS: 'SS −2,80 · 22 cocheras y accesos', PB: 'PB ±0,00 · 17 cocheras, hall y accesos', EP: 'EP +2,80 · 16 cocheras y gym', P1: '2° Piso (P1) · 3 unidades' }[l] || (l + ' · Planta tipo')}</option>`).join('')}</select>
      <div class="fila"><button id="v-casa-on">Ver planta</button><button id="v-casa-off">Salir</button></div>`, 'explorar');

    const grab = seccion('Grabación · clips y video a video (720p)', `
      <div class="fila"><button id="v-rec">Grabar clip</button><button id="v-tray">Grabar trayecto</button></div>
      <select id="v-pases"><option value="color">Pase: color</option><option value="color,arcilla,profundidad,normales">Pases: color + arcilla + profundidad + normales</option><option value="arcilla">Pase: arcilla</option><option value="profundidad">Pase: profundidad</option><option value="normales">Pase: normales</option></select>
      <div class="fila"><button id="v-play">Renderizar trayecto</button><button id="v-cargar">Cargar trayecto…</button></div>
      <input id="v-file" type="file" accept=".json" style="display:none">`, 'capturar');

    const ref = aside.querySelector('#cams-ext') ? aside.querySelector('#cams-ext').parentElement : null;
    if (ref) { aside.insertBefore(cam, ref); aside.insertBefore(casa, ref); aside.insertBefore(grab, ref); } else { aside.append(cam, casa, grab); }

    const selN = cam.querySelector('#v-nivel'), selP = cam.querySelector('#v-punto');
    const llenar = () => { selP.innerHTML = (PUNTOS[clavePuntos(selN.value)] || PUNTOS.TIPO).map((p) => `<option>${p[0]}</option>`).join(''); };
    selN.addEventListener('change', llenar); llenar();
    cam.querySelector('#v-ir').addEventListener('click', () => irA(selN.value, selP.value));
    cam.querySelector('#v-colision').addEventListener('change', (e) => { W.colisiones = e.target.checked; Estado.set('colisiones', W.colisiones); });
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

    window.addEventListener('keydown', (e) => { if (e.code === 'Escape' && modoClic) { modoClic = false; bClic.classList.remove('on'); } });
    casa.querySelector('#v-casa-on').addEventListener('click', () => {
      const lv = casa.querySelector('#v-casa-nivel').value, z = nivelesZ[lv];
      api.setMode('orbit'); casaMuneca(z);
      camera.position.set(14.455, z + 22.2, -27.5); controls.target.set(14.455, z + 0.7, -8.65); controls.update();
      pedirRender();
    });
    casa.querySelector('#v-casa-off').addEventListener('click', () => casaMuneca(null));

    rec = crearGrabador({ renderer, scene, camera, statusEl, aplicarPose, simular: (dt) => simular(dt) });
    const bRec = grab.querySelector('#v-rec'), bTr = grab.querySelector('#v-tray'), file = grab.querySelector('#v-file');

    async function toggleClip() {
      if (rec.G.grabando) {
        bRec.textContent = 'Codificando…'; bRec.disabled = true;
        Estado.set('grabandoClip', false);
        await rec.detenerClip();
        bRec.disabled = false; bRec.textContent = 'Grabar clip'; bRec.classList.remove('on');
      } else {
        rec.iniciarClip(api.getTag());
        bRec.textContent = 'Detener clip'; bRec.classList.add('on');
        Estado.patch({ grabandoClip: true, clipInicioMs: performance.now() });
      }
      pedirRender();
    }
    function toggleTrayecto() {
      if (rec.G.grabandoTrayecto) {
        const t = rec.detenerTrayecto();
        bTr.textContent = 'Grabar trayecto'; bTr.classList.remove('on');
        Estado.patch({ grabandoTrayecto: false, trayectoCuadros: t.cuadros.length });
        rec.guardar(new Blob([JSON.stringify(t)], { type: 'application/json' }), `Torre_Edmon_trayecto_${Date.now()}.json`);
      } else {
        rec.iniciarTrayecto();
        bTr.textContent = 'Detener trayecto'; bTr.classList.add('on');
        Estado.patch({ grabandoTrayecto: true, trayectoCuadros: 0 });
      }
      pedirRender();
    }
    bRec.addEventListener('click', toggleClip);
    bTr.addEventListener('click', toggleTrayecto);
    grab.querySelector('#v-cargar').addEventListener('click', () => file.click());
    file.addEventListener('change', async () => { const f = file.files[0]; if (!f) return; try { rec.G.trayecto = JSON.parse(await f.text()); statusEl.textContent = `Trayecto cargado: ${rec.G.trayecto.cuadros.length} cuadros.`; } catch { statusEl.textContent = 'Archivo de trayecto inválido.'; } });
    grab.querySelector('#v-play').addEventListener('click', async () => {
      const pases = grab.querySelector('#v-pases').value.split(',');
      await rec.renderizarPases(rec.G.trayecto, pases, api.getTag(), aplicarPose, (dt) => simular(dt));
    });

    recorrido = crearRecorrido({ scene, camera, renderer, statusEl, aside, api, W, simular, onResize: api.onResize, controls, V, rec, guardarBlob: (b, n) => rec.guardar(b, n) });
    const rcSec = aside.querySelector('#rc-sec');
    if (rcSec) rcSec.dataset.tab = 'capturar';

    crearExportadorLumion({ scene, statusEl, aside, V, nivelesZ, getContext: () => ({ torre, entorno, asc, parches, relleno, ascM }) });
    const lumSec = aside.querySelector('#lum-fmt')?.closest('.v136-sec');
    if (lumSec) { lumSec.dataset.tab = 'exportar'; lumSec.classList.remove('v-cerrada'); }

    organizarPestanasSidebar();

    // Crear Barra Flotante 2.0 (dentro de #viewport-main, desacoplada por API directa)
    barraUI = crearBarra({
      viewport: document.getElementById('viewport-main'),
      nivelesZ,
      acciones: {
        setMode: (m) => api.setMode(m),
        irANivel: (lv) => irA(lv),
        foto: () => api.tomarFoto && api.tomarFoto(),
        toggleClip,
        toggleTrayecto,
        togglePin: () => api.togglePin && api.togglePin(),
        toggleTag: () => api.toggleTag && api.toggleTag(),
        reset: () => api.resetVista && api.resetVista(),
        togglePanel: () => api.togglePanel && api.togglePanel(),
        setCalidad: (c) => api.setCalidad && api.setCalidad(c),
        setSolHora: (h, est) => api.setSolHora && api.setSolHora(h, est),
        applySunPreset: (k) => api.applySunPreset && api.applySunPreset(k),
      },
    });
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
    return mov;
  }

  // ------------------------------------------------------------------ bucle (devuelve true si hay animación activa -> render a demanda)
  function cuadro(dt) {
    if (!V.listo) return false;
    let mov = false;
    if (!rec || !rec.G.reproduciendo) mov = simular(dt);
    if (ascM) {
      ascM.refrescarPopup();
      ascM.actualizarVisibilidad(casaActiva ? casaZ : camera.position.y, false);
    }
    const hBase = getHemiBase();
    if (W.activo) {
      const adentro = mundo.techo(W.x, W.z, W.feet + 1.0, 3.8) < Infinity;
      const enCochera = W.feet < 5.0 && !(W.X > 10.5 && W.X < 25.5 && W.Y > 7.8 && W.Y < 14.2);
      luzInterior.position.set(W.x, W.feet + 2.15, W.z);
      if (adentro) {
        luzInterior.color.setHex(enCochera ? 0xf6f8fc : 0xfff0da);
        luzInterior.intensity = enCochera ? 7.2 : 6.4;
        luzInterior.distance = enCochera ? 18 : 13;
      } else {
        luzInterior.intensity = 0;
      }
      hemi.intensity = adentro ? hBase * 0.72 : hBase * 0.84;
      scene.environmentIntensity = adentro ? 0.42 : 0.72;
      if (Math.hypot(W.x - ultimoCentroSombra[0], W.z - ultimoCentroSombra[1]) > 6) {
        const d = 46; sun.shadow.camera.left = -d; sun.shadow.camera.right = d; sun.shadow.camera.top = d; sun.shadow.camera.bottom = -d; sun.shadow.camera.updateProjectionMatrix();
        const sd = api.getSunDir ? api.getSunDir() : new THREE.Vector3(120, 165, -90).normalize();
        sun.target.position.set(W.x, W.feet, W.z);
        sun.position.set(W.x + sd.x * 200, W.feet + sd.y * 200, W.z + sd.z * 200);
        sun.target.updateMatrixWorld();
        ultimoCentroSombra = [W.x, W.z]; sombraWalkActiva = true; pedirSombras();
      }
    } else {
      if (luzInterior.intensity) { luzInterior.intensity = 0; hemi.intensity = hBase * 0.84; scene.environmentIntensity = 0.72; }
      if (sombraWalkActiva) restaurarSombrasGlobales();
    }
    const ahora = performance.now();
    if (sombrasSucias && ahora - ultimaSombra > 220) {
      renderer.shadowMap.needsUpdate = true; sombrasSucias = false; ultimaSombra = ahora; mov = true;
    }
    if (rec && (rec.G.grabando || rec.G.grabandoTrayecto)) {
      if (rec.G.grabandoTrayecto && rec.G.trayecto) Estado.set('trayectoCuadros', rec.G.trayecto.cuadros.length);
      mov = true;
    }
    return mov;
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
    alCargar, alCargarEntornoTardio, cuadro, paso, alCambiarModo, casaMuneca, despuesDeRenderizar, pedirSombras,
    colocarCamina, irA, alCambiarSol, exportarHorneado,
    recorridoTick: (dt) => (recorrido ? recorrido.tick(dt) : false),
    caminando: () => W.activo && V.listo && mundo.n > 0,
  });
  Object.defineProperties(V, { casaActiva: { get: () => casaActiva }, casaZ: { get: () => casaZ } });
  return V;
}
