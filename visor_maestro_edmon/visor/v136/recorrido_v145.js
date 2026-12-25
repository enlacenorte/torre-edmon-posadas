// Recorridos de cámara por puntos (modo Caminar y modo Vuelo): velocidad por tramo, zoom (FOV) con velocidad, paneos y pausas.
// Se reproducen en tiempo real o se exportan como secuencia de imágenes PNG 1280×720 / trayecto para renderizar pases (V2V).
import * as THREE from 'three';

const FPS_DEF = 30;
const DEG = Math.PI / 180;
const lerp = (a, b, t) => a + (b - a) * t;
const angDif = (a, b) => { let d = b - a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
const suave = (t) => t * t * (3 - 2 * t);

export function crearRecorrido(deps) {
  const { scene, camera, renderer, statusEl, aside, api, W, aplicarPose, simular, onResize, guardarBlob } = deps;
  const R = { pts: [], sel: -1, reproduciendo: false, capturando: false, t: 0, bucle: false, suavizado: true, fps: FPS_DEF, fov0: camera.fov, verTrazado: true };
  const dirVec = new THREE.Vector3();
  const quat = new THREE.Quaternion(), eul = new THREE.Euler(0, 0, 0, 'YXZ');

  // ------------------------------------------------------------------ puntos
  function poseCamara() {
    camera.getWorldDirection(dirVec);
    return { yaw: Math.atan2(-dirVec.x, -dirVec.z), pitch: Math.asin(Math.max(-0.99, Math.min(0.99, dirVec.y))) };
  }
  function nuevoPunto() {
    const { yaw, pitch } = poseCamara();
    const modo = api.getMode() === 'walk' ? 'walk' : 'fly';
    return {
      pos: camera.position.toArray().map((v) => +v.toFixed(3)), yaw: +yaw.toFixed(4), pitch: +pitch.toFixed(4), fov: +camera.fov.toFixed(1), modo,
      vel: modo === 'walk' ? 1.4 : 4.0,   // m/s hacia este punto
      giro: 35,                           // °/s máximo de paneo hacia este punto
      zoomVel: 10,                        // °FOV/s de zoom hacia este punto
      pausa: 0,                           // s detenido al llegar
    };
  }

  // ------------------------------------------------------------------ línea de tiempo
  let tramos = [], duracion = 0;
  function construirTiempos() {
    tramos = []; let t = 0;
    const P = R.pts;
    if (!P.length) { duracion = 0; return; }
    if (P[0].pausa > 0) { tramos.push({ i: 0, t0: 0, t1: P[0].pausa, quieto: true }); t = P[0].pausa; }
    for (let i = 1; i < P.length; i++) {
      const a = P[i - 1], b = P[i];
      const d = Math.hypot(b.pos[0] - a.pos[0], b.pos[1] - a.pos[1], b.pos[2] - a.pos[2]);
      const ang = Math.max(Math.abs(angDif(a.yaw, b.yaw)), Math.abs(b.pitch - a.pitch)) / DEG;
      const dur = Math.max(0.1, d / Math.max(0.05, b.vel), ang / Math.max(1, b.giro), Math.abs(b.fov - a.fov) / Math.max(0.5, b.zoomVel));
      tramos.push({ i, t0: t, t1: t + dur, quieto: false }); t += dur;
      if (b.pausa > 0) { tramos.push({ i, t0: t, t1: t + b.pausa, quieto: true }); t += b.pausa; }
    }
    duracion = t;
  }
  const cr = (p0, p1, p2, p3, u) => 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
  function poseEn(t) {
    const P = R.pts; if (!P.length) return null;
    if (P.length === 1 || t <= 0) return { pos: P[0].pos.slice(), yaw: P[0].yaw, pitch: P[0].pitch, fov: P[0].fov, modo: P[0].modo };
    let s = tramos.find((q) => t >= q.t0 && t <= q.t1);
    if (!s) { const L = P[P.length - 1]; return { pos: L.pos.slice(), yaw: L.yaw, pitch: L.pitch, fov: L.fov, modo: L.modo }; }
    if (s.quieto) { const Q = P[s.i]; return { pos: Q.pos.slice(), yaw: Q.yaw, pitch: Q.pitch, fov: Q.fov, modo: Q.modo }; }
    const i = s.i, a = P[i - 1], b = P[i], p0 = P[Math.max(0, i - 2)], p3 = P[Math.min(P.length - 1, i + 1)];
    let u = (t - s.t0) / (s.t1 - s.t0); const ue = R.suavizado ? suave(u) : u;
    const pos = [0, 1, 2].map((k) => cr(p0.pos[k], a.pos[k], b.pos[k], p3.pos[k], ue));
    return { pos, yaw: a.yaw + angDif(a.yaw, b.yaw) * ue, pitch: lerp(a.pitch, b.pitch, ue), fov: lerp(a.fov, b.fov, ue), modo: b.modo };
  }
  function aplicar(p, dt) {
    camera.position.set(p.pos[0], p.pos[1], p.pos[2]);
    eul.set(p.pitch, p.yaw, 0, 'YXZ'); quat.setFromEuler(eul); camera.quaternion.copy(quat);
    const fov = Math.max(28, Math.min(62, p.fov));
    if (Math.abs(camera.fov - fov) > 1e-3) { camera.fov = fov; camera.updateProjectionMatrix(); }
    camera.updateMatrixWorld(true);
    if (p.modo === 'walk') { W.x = p.pos[0]; W.z = p.pos[2]; W.feet = p.pos[1] - 1.62; W.X = W.x; W.Y = -W.z; }
  }

  // ------------------------------------------------------------------ reproducción en tiempo real
  function reproducir() {
    if (!R.pts.length) { statusEl.textContent = 'Agregá al menos un punto de recorrido.'; return; }
    construirTiempos(); R.t = 0; R.reproduciendo = true; R.fov0 = camera.fov;
    statusEl.textContent = `Reproduciendo recorrido · ${duracion.toFixed(1)} s · ${R.pts.length} puntos`;
    actualizarBotones();
  }
  function detener(sincronizar = true) {
    if (!R.reproduciendo) return; R.reproduciendo = false;
    if (sincronizar) {
      const { yaw, pitch } = poseCamara(); api.setLook(yaw, pitch);
      dirVec.set(0, 0, -1).applyQuaternion(camera.quaternion);
      if (deps.controls) { deps.controls.target.copy(camera.position).addScaledVector(dirVec, 12); }
    }
    camera.fov = R.fov0; camera.updateProjectionMatrix();
    statusEl.textContent = 'Recorrido detenido.'; actualizarBotones();
  }
  /** Llamado desde el bucle principal. Devuelve true si el recorrido controla la cámara (el bucle no mueve nada). */
  function tick(dt) {
    if (R.capturando) return true;
    if (!R.reproduciendo) return false;
    R.t += dt;
    if (R.t >= duracion) { if (R.bucle) { R.t = 0; } else { aplicar(poseEn(duracion), dt); detener(true); return true; } }
    aplicar(poseEn(R.t), dt);
    const e = document.getElementById('rc-tiempo'); if (e) e.textContent = `${R.t.toFixed(1)} / ${duracion.toFixed(1)} s`;
    return true;
  }

  // ------------------------------------------------------------------ secuencia de imágenes y trayecto
  function cuadrosTrayecto(fps) {
    construirTiempos(); const n = Math.max(1, Math.round(duracion * fps)); const cuadros = [];
    for (let k = 0; k <= n; k++) {
      const p = poseEn(Math.min(duracion, k / fps)); aplicar(p, 0);
      cuadros.push({ t: +(k / fps).toFixed(3), p: camera.position.toArray(), q: camera.quaternion.toArray(), fov: camera.fov, W: { x: W.x, z: W.z, feet: W.feet, activo: W.activo }, modo: p.modo });
    }
    return { version: 'V145', fps, cuadros };
  }
  async function secuencia() {
    if (!R.pts.length || R.capturando) return;
    detener(false); R.capturando = true; actualizarBotones();
    const fps = R.fps, ts = new Date(); const pad = (n) => String(n).padStart(2, '0');
    const dir = `Recorrido_${ts.getFullYear()}${pad(ts.getMonth() + 1)}${pad(ts.getDate())}_${pad(ts.getHours())}${pad(ts.getMinutes())}${pad(ts.getSeconds())}`;
    construirTiempos(); const n = Math.max(1, Math.round(duracion * fps));
    const sizeAnt = renderer.getSize(new THREE.Vector2()), prAnt = renderer.getPixelRatio(), aspAnt = camera.aspect, fov0 = camera.fov;
    const trazVis = trazado.visible;
    const pinGrp = scene.getObjectByName('PinGroup');
    const pinVis = pinGrp ? pinGrp.visible : false;
    trazado.visible = false;
    if (pinGrp) pinGrp.visible = false;
    renderer.setPixelRatio(1); renderer.setSize(1280, 720, false); camera.aspect = 16 / 9; camera.updateProjectionMatrix();
    const local = location.hostname === 'localhost' || location.hostname === '127.0.0.1';
    let guardados = 0;
    try {
      for (let k = 0; k <= n; k++) {
        const p = poseEn(Math.min(duracion, k / fps)); aplicar(p, 1 / fps);
        simular(1 / fps); renderer.shadowMap.needsUpdate = true;
        renderer.render(scene, camera);
        const blob = await new Promise((res) => renderer.domElement.toBlob(res, 'image/png'));
        const nombre = `frame_${String(k + 1).padStart(5, '0')}.png`;
        if (local) { try { const r = await fetch(`/api/save-clip?dir=${encodeURIComponent(dir)}&name=${nombre}`, { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: blob }); if ((await r.json()).ok) guardados++; } catch (e) { /* sigue */ } }
        else { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `${dir}_${nombre}`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 3000); guardados++; }
        statusEl.textContent = `Secuencia PNG ${k + 1}/${n + 1} · ${dir}`;
        if (k % 4 === 0) await new Promise((r) => setTimeout(r, 0));
      }
      statusEl.textContent = `Secuencia lista: ${guardados} imágenes 1280×720 en ${local ? 'Escritorio\\' + dir : 'Descargas'} (${fps} fps, ${duracion.toFixed(1)} s).`;
    } finally {
      trazado.visible = trazVis;
      if (pinGrp) pinGrp.visible = pinVis;
      renderer.setPixelRatio(prAnt); renderer.setSize(sizeAnt.x, sizeAnt.y, false); camera.aspect = aspAnt; camera.fov = fov0; camera.updateProjectionMatrix(); onResize();
      R.capturando = false; actualizarBotones();
    }
  }

  // ------------------------------------------------------------------ trazado 3D
  const trazado = new THREE.Group(); trazado.name = 'Recorrido_trazado'; trazado.userData.noClip = true; scene.add(trazado);
  const matLinea = new THREE.LineBasicMaterial({ color: 0xffb02e, depthTest: false }), matPunto = new THREE.MeshBasicMaterial({ color: 0xffb02e, depthTest: false }), matSel = new THREE.MeshBasicMaterial({ color: 0x5cc8ff, depthTest: false });
  function dibujarTrazado() {
    while (trazado.children.length) { const o = trazado.children.pop(); o.geometry && o.geometry.dispose(); }
    trazado.visible = R.verTrazado;
    if (!R.pts.length) return;
    construirTiempos(); const pts = [];
    for (let k = 0; k <= 80; k++) { const p = poseEn(duracion * k / 80); if (p) pts.push(new THREE.Vector3(...p.pos)); }
    if (pts.length > 1) { const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), matLinea); l.renderOrder = 998; trazado.add(l); }
    R.pts.forEach((q, i) => {
      const s = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), i === R.sel ? matSel : matPunto); s.position.set(...q.pos); s.renderOrder = 999; trazado.add(s);
      const d = new THREE.Vector3(0, 0, -1).applyEuler(new THREE.Euler(q.pitch, q.yaw, 0, 'YXZ')).multiplyScalar(0.9).add(new THREE.Vector3(...q.pos));
      trazado.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(...q.pos), d]), matSel));
    });
  }

  // ------------------------------------------------------------------ interfaz
  const sec = document.createElement('div'); sec.className = 'v136-sec'; sec.id = 'rc-sec';
  sec.innerHTML = `<div class="sec-title">Recorrido de cámara · puntos (Caminar y Vuelo)</div>
    <div style="font-size:11px;color:var(--muted);margin-bottom:4px">Ubicá la cámara, pulsá «+ Punto aquí» (o tecla <b>N</b>) y repetí. Cada punto guarda posición, dirección de mirada y zoom (FOV rectilíneo 28–62°).</div>
    <div class="fila"><button id="rc-add">+ Punto aquí</button><button id="rc-upd">Actualizar punto</button></div>
    <div id="rc-lista" style="display:grid;gap:6px;margin:6px 0"></div>
    <div class="fila"><button id="rc-play" class="primary">Reproducir</button><button id="rc-stop">Detener</button></div>
    <div id="rc-tiempo" style="font-size:11px;color:var(--muted);text-align:center">0.0 / 0.0 s</div>
    <label><input type="checkbox" id="rc-bucle"> Repetir en bucle</label>
    <label><input type="checkbox" id="rc-suave" checked> Arranque y frenado suaves por tramo</label>
    <label><input type="checkbox" id="rc-traz" checked> Ver trazado en la escena</label>
    <div class="fila"><select id="rc-fps"><option value="24">24 fps</option><option value="30" selected>30 fps</option><option value="60">60 fps</option></select><button id="rc-seq">Secuencia PNG 720p</button></div>
    <div class="fila"><button id="rc-tray">Enviar a trayecto</button><button id="rc-clear">Vaciar</button></div>
    <div class="fila"><button id="rc-save">Guardar recorrido</button><button id="rc-load">Cargar…</button></div>
    <input id="rc-file" type="file" accept=".json" style="display:none">`;
  const ref = aside.querySelector('#cams-ext') ? aside.querySelector('#cams-ext').parentElement : null;
  if (ref) aside.insertBefore(sec, ref); else aside.appendChild(sec);
  const $ = (id) => sec.querySelector('#' + id);

  function num(label, val, min, step, onc) {
    const w = document.createElement('label'); w.style.cssText = 'display:grid;gap:1px;font-size:10px;color:var(--muted);margin:0';
    w.textContent = label; const i = document.createElement('input'); i.type = 'number'; i.value = val; i.min = min; i.step = step;
    i.style.cssText = 'width:100%;padding:3px;border-radius:5px;border:1px solid var(--border);background:var(--panel2,#1b2531);color:inherit;font:inherit;font-size:11px';
    i.addEventListener('change', () => { const v = Number(i.value); if (Number.isFinite(v)) { onc(v); dibujarTrazado(); } }); w.appendChild(i); return w;
  }
  function refrescarLista() {
    const L = $('rc-lista'); L.innerHTML = '';
    R.pts.forEach((p, i) => {
      const c = document.createElement('div');
      c.style.cssText = `padding:6px;border-radius:8px;border:1px solid ${i === R.sel ? '#5cc8ff' : 'var(--border)'};background:${i === R.sel ? 'rgba(92,200,255,.08)' : 'rgba(0,0,0,.12)'}`;
      const h = document.createElement('div'); h.style.cssText = 'display:flex;gap:4px;align-items:center;margin-bottom:4px';
      const tt = document.createElement('b'); tt.style.cssText = 'flex:1;font-size:11.5px;cursor:pointer'; tt.textContent = `Punto ${i + 1} · ${p.modo === 'walk' ? 'Caminar' : 'Vuelo'} · (${p.pos[0].toFixed(1)}, ${(-p.pos[2]).toFixed(1)}, ${p.pos[1].toFixed(1)})`;
      tt.addEventListener('click', () => { R.sel = i; irA(i); refrescarLista(); dibujarTrazado(); });
      const mkb = (txt, fn, ttl) => { const b = document.createElement('button'); b.textContent = txt; b.title = ttl; b.style.cssText = 'width:auto;margin:0;padding:2px 7px;font-size:11px'; b.addEventListener('click', (e) => { e.stopPropagation(); fn(); }); return b; };
      h.append(tt, mkb('↑', () => { if (i > 0) { [R.pts[i - 1], R.pts[i]] = [R.pts[i], R.pts[i - 1]]; R.sel = i - 1; refrescarLista(); dibujarTrazado(); } }, 'Subir'),
        mkb('↓', () => { if (i < R.pts.length - 1) { [R.pts[i + 1], R.pts[i]] = [R.pts[i], R.pts[i + 1]]; R.sel = i + 1; refrescarLista(); dibujarTrazado(); } }, 'Bajar'),
        mkb('⧉', () => { R.pts.splice(i + 1, 0, JSON.parse(JSON.stringify(p))); refrescarLista(); dibujarTrazado(); }, 'Duplicar'),
        mkb('✕', () => { R.pts.splice(i, 1); R.sel = Math.min(R.sel, R.pts.length - 1); refrescarLista(); dibujarTrazado(); }, 'Borrar'));
      const g = document.createElement('div'); g.style.cssText = 'display:grid;grid-template-columns:repeat(5,1fr);gap:4px';
      g.append(num('Vel m/s', p.vel, 0.05, 0.1, (v) => { p.vel = v; }), num('Paneo °/s', p.giro, 1, 1, (v) => { p.giro = v; }), num('FOV °', p.fov, 28, 1, (v) => { p.fov = Math.max(28, Math.min(62, v)); }), num('Zoom °/s', p.zoomVel, 0.5, 0.5, (v) => { p.zoomVel = v; }), num('Pausa s', p.pausa, 0, 0.5, (v) => { p.pausa = v; }));
      c.append(h, g); L.appendChild(c);
    });
    if (!R.pts.length) { const e = document.createElement('div'); e.style.cssText = 'font-size:11px;color:var(--muted)'; e.textContent = 'Sin puntos todavía.'; L.appendChild(e); }
  }
  function irA(i) {
    const p = R.pts[i]; if (!p) return;
    aplicar(p, 0); R.fov0 = p.fov;
    api.setLook(p.yaw, p.pitch);
    if (p.modo === 'walk' && api.getMode() !== 'walk' && deps.V) { deps.V.colocarCamina(p.pos[0], p.pos[2], p.pos[1] - 1.62, p.yaw, p.pitch); }
    else if (p.modo !== 'walk' && api.getMode() === 'orbit') api.setMode('fly');
    if (deps.controls) { dirVec.set(0, 0, -1).applyQuaternion(camera.quaternion); deps.controls.target.copy(camera.position).addScaledVector(dirVec, 12); }
  }
  function actualizarBotones() {
    $('rc-play').disabled = R.reproduciendo || R.capturando; $('rc-stop').disabled = !R.reproduciendo; $('rc-seq').disabled = R.capturando;
  }
  $('rc-add').addEventListener('click', () => { R.pts.push(nuevoPunto()); R.sel = R.pts.length - 1; refrescarLista(); dibujarTrazado(); statusEl.textContent = `Punto ${R.pts.length} agregado.`; });
  $('rc-upd').addEventListener('click', () => { if (R.sel < 0) { statusEl.textContent = 'Elegí un punto en la lista (clic en su título).'; return; } const n = nuevoPunto(), o = R.pts[R.sel]; Object.assign(o, { pos: n.pos, yaw: n.yaw, pitch: n.pitch, fov: n.fov, modo: n.modo }); refrescarLista(); dibujarTrazado(); statusEl.textContent = `Punto ${R.sel + 1} actualizado con la cámara actual.`; });
  $('rc-play').addEventListener('click', reproducir);
  $('rc-stop').addEventListener('click', () => detener(true));
  $('rc-bucle').addEventListener('change', (e) => { R.bucle = e.target.checked; });
  $('rc-suave').addEventListener('change', (e) => { R.suavizado = e.target.checked; dibujarTrazado(); });
  $('rc-traz').addEventListener('change', (e) => { R.verTrazado = e.target.checked; trazado.visible = R.verTrazado; });
  $('rc-fps').addEventListener('change', (e) => { R.fps = Number(e.target.value); });
  $('rc-seq').addEventListener('click', secuencia);
  $('rc-clear').addEventListener('click', () => { R.pts = []; R.sel = -1; refrescarLista(); dibujarTrazado(); });
  $('rc-tray').addEventListener('click', () => {
    if (!R.pts.length) return; const t = cuadrosTrayecto(R.fps); if (deps.rec) deps.rec.G.trayecto = t;
    statusEl.textContent = `Trayecto con ${t.cuadros.length} cuadros (${(t.cuadros.length / R.fps).toFixed(1)} s) listo en «Renderizar trayecto».`;
  });
  $('rc-save').addEventListener('click', () => { const b = new Blob([JSON.stringify({ version: 'V145', fps: R.fps, puntos: R.pts }, null, 1)], { type: 'application/json' }); guardarBlob(b, `Torre_Edmon_recorrido_${Date.now()}.json`); try { localStorage.setItem('torre_edmon_recorrido_v145', JSON.stringify(R.pts)); } catch (e) { /* nada */ } });
  $('rc-load').addEventListener('click', () => $('rc-file').click());
  $('rc-file').addEventListener('change', async () => { const f = $('rc-file').files[0]; if (!f) return; try { const j = JSON.parse(await f.text()); R.pts = j.puntos || []; R.sel = R.pts.length ? 0 : -1; refrescarLista(); dibujarTrazado(); statusEl.textContent = `Recorrido cargado: ${R.pts.length} puntos.`; } catch (e) { statusEl.textContent = 'Archivo de recorrido inválido.'; } });
  window.addEventListener('keydown', (e) => {
    if (e.code !== 'KeyN' || e.target.closest && e.target.closest('input,textarea,select')) return;
    if (api.getMode() === 'orbit') return; $('rc-add').click();
  });
  try { const g = JSON.parse(localStorage.getItem('torre_edmon_recorrido_v145') || 'null'); if (Array.isArray(g) && g.length) R.pts = g; } catch (e) { /* nada */ }
  refrescarLista(); dibujarTrazado(); actualizarBotones();

  R.tick = tick; R.poseEn = poseEn; R.cuadrosTrayecto = cuadrosTrayecto;
  Object.defineProperty(R, 'activo', { get: () => R.reproduciendo || R.capturando });
  return R;
}
