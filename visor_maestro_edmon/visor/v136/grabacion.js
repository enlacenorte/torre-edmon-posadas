// Grabación de clips y trayectos de cámara para renderizado video→video (V150).
// Salida siempre 1280×720 (720p). Oculta trazados y pines QA durante el renderizado y libera materiales en try/finally.
import * as THREE from 'three';

const W720 = 1280, H720 = 720, FPS = 30;

function mejorMime() {
  for (const m of ['video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm', 'video/mp4']) if (window.MediaRecorder && MediaRecorder.isTypeSupported(m)) return m;
  return '';
}
function marcaTiempo() { const d = new Date(), p = (n) => String(n).padStart(2, '0'); return `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}_${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}`; }

export function crearGrabador(api) {
  const { renderer, scene, camera, statusEl } = api;
  const cv = document.createElement('canvas'); cv.width = W720; cv.height = H720;
  const cx = cv.getContext('2d');
  const G = { grabando: false, trayecto: null, grabandoTrayecto: false, reproduciendo: false, rec: null, partes: [], t0: 0, ultimo: null };

  function copiarFrame() {
    const src = renderer.domElement, sw = src.width, sh = src.height, ar = W720 / H720;
    let w = sw, h = sw / ar; if (h > sh) { h = sh; w = sh * ar; }
    cx.drawImage(src, (sw - w) / 2, (sh - h) / 2, w, h, 0, 0, W720, H720);
  }

  async function guardar(blob, nombre) {
    const local = location.hostname === 'localhost' || location.hostname === '127.0.0.1';
    if (local) {
      try {
        const r = await fetch(`/api/save-clip?name=${encodeURIComponent(nombre)}`, { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: blob });
        const j = await r.json(); if (j.ok) { statusEl.textContent = `Guardado en Escritorio: ${j.file}`; return; }
      } catch (e) { /* cae a descarga */ }
    }
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = nombre; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    statusEl.textContent = `Descargado: ${nombre}`;
  }

  function iniciarClip(tag = 'clip') {
    if (G.grabando) return;
    const mime = mejorMime(); const stream = cv.captureStream(FPS);
    G.rec = new MediaRecorder(stream, mime ? { mimeType: mime, videoBitsPerSecond: 8_000_000 } : undefined); G.partes = [];
    G.rec.ondataavailable = (e) => { if (e.data && e.data.size) G.partes.push(e.data); };
    G.rec.onstop = () => { const tipo = (G.rec.mimeType || 'video/webm'); const ext = tipo.includes('mp4') ? 'mp4' : 'webm'; guardar(new Blob(G.partes, { type: tipo }), `Torre_Edmon_${tag}_${marcaTiempo()}.${ext}`); };
    G.rec.start(250); G.grabando = true; G.tag = tag;
    statusEl.textContent = 'Grabando clip 1280×720 · 30 fps… (volvé a pulsar para detener)';
  }
  function detenerClip() { if (!G.grabando) return; G.grabando = false; G.rec.stop(); }

  function iniciarTrayecto() { G.trayecto = { version: 'V150', fps: FPS, cuadros: [] }; G.t0 = performance.now(); G.grabandoTrayecto = true; statusEl.textContent = 'Grabando trayecto de cámara…'; }
  function detenerTrayecto() {
    if (!G.grabandoTrayecto) return; G.grabandoTrayecto = false;
    statusEl.textContent = `Trayecto grabado: ${G.trayecto.cuadros.length} cuadros (${(G.trayecto.cuadros.length / FPS).toFixed(1)} s).`;
    return G.trayecto;
  }
  function alCuadro(pose) {
    if (G.grabando && !G.reproduciendo) copiarFrame();
    if (G.grabandoTrayecto) {
      const t = (performance.now() - G.t0) / 1000;
      if (!G.ultimo || t - G.ultimo >= 1 / FPS - 0.002) { G.ultimo = t; G.trayecto.cuadros.push({ t: +t.toFixed(3), ...pose() }); }
    } else G.ultimo = null;
  }

  async function renderizarPases(track, pases, tag, aplicarPose, simular) {
    if (!track || !track.cuadros.length) { statusEl.textContent = 'No hay trayecto grabado/cargado.'; return; }
    G.reproduciendo = true;
    const sky = scene.children.find((o) => o.isMesh && o.geometry && o.geometry.type === 'SphereGeometry' && o.geometry.parameters.radius > 10000);
    const ocultos = [];
    for (const c of scene.children) {
      if (c.name === 'Recorrido_trazado' || (c.children && c.children.some((x) => x.userData && x.userData.pinNumber !== undefined))) {
        ocultos.push([c, c.visible]); c.visible = false;
      }
    }
    const fog = scene.fog, bg = scene.background;
    const clay = new THREE.MeshStandardMaterial({ color: 0xd9d5cc, roughness: 0.92, metalness: 0 });
    const prof = new THREE.MeshDepthMaterial(); const norm = new THREE.MeshNormalMaterial();
    const near = camera.near, far = camera.far;
    try {
      for (const pase of pases) {
        statusEl.textContent = `Renderizando pase «${pase}» (${track.cuadros.length} cuadros)…`;
        if (pase !== 'color') { if (sky) sky.visible = false; scene.fog = null; scene.background = new THREE.Color(0x000000); }
        scene.overrideMaterial = pase === 'arcilla' ? clay : pase === 'profundidad' ? prof : pase === 'normales' ? norm : null;
        if (pase === 'profundidad') { camera.near = 0.3; camera.far = 90; camera.updateProjectionMatrix(); }
        const stream = cv.captureStream(0), track0 = stream.getVideoTracks()[0], mime = mejorMime();
        const rec = new MediaRecorder(stream, mime ? { mimeType: mime, videoBitsPerSecond: 8_000_000 } : undefined); const partes = [];
        rec.ondataavailable = (e) => { if (e.data && e.data.size) partes.push(e.data); };
        const fin = new Promise((res) => { rec.onstop = res; });
        rec.start(250);
        let tPrev = track.cuadros[0].t;
        for (const f of track.cuadros) {
          aplicarPose(f); simular(Math.max(0.001, f.t - tPrev)); tPrev = f.t;
          renderer.render(scene, camera); copiarFrame(); if (track0.requestFrame) track0.requestFrame();
          await new Promise((r) => setTimeout(r, 1000 / FPS));
        }
        rec.stop(); await fin;
        const tipo = rec.mimeType || 'video/webm';
        await guardar(new Blob(partes, { type: tipo }), `Torre_Edmon_${tag}_pase-${pase}_${marcaTiempo()}.${tipo.includes('mp4') ? 'mp4' : 'webm'}`);
        scene.overrideMaterial = null; scene.fog = fog; scene.background = bg; if (sky) sky.visible = true; camera.near = near; camera.far = far; camera.updateProjectionMatrix();
      }
      statusEl.textContent = 'Pases renderizados.';
    } finally {
      scene.overrideMaterial = null; scene.fog = fog; scene.background = bg;
      if (sky) sky.visible = true;
      camera.near = near; camera.far = far; camera.updateProjectionMatrix();
      for (const [c, vis] of ocultos) c.visible = vis;
      clay.dispose(); prof.dispose(); norm.dispose();
      G.reproduciendo = false;
    }
  }

  return { G, iniciarClip, detenerClip, iniciarTrayecto, detenerTrayecto, alCuadro, renderizarPases, guardar };
}
