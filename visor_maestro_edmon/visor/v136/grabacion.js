// Grabación determinista V153 de clips y pases V2V a 24 fps CFR exactos (0 GPU / sin pérdida de fotogramas).
// Salida estándar 1280×720 (720p) sin audio. Usa WebCodecs (VideoEncoder) + mp4-muxer local con fallback automático a MediaRecorder.
import * as THREE from 'three';
import { Muxer, ArrayBufferTarget } from '../vendor/mp4-muxer.mjs';

const W720 = 1280, H720 = 720, FPS = 24;

function mejorMime() {
  for (const m of ['video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm', 'video/mp4']) {
    if (window.MediaRecorder && MediaRecorder.isTypeSupported(m)) return m;
  }
  return '';
}
function marcaTiempo() {
  const d = new Date(), p = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}_${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}`;
}
function webcodecsSoportado() {
  return typeof window.VideoEncoder === 'function' && typeof window.VideoFrame === 'function';
}
const cederUI = () => new Promise((r) => setTimeout(r, 0));

/** Remuestrea poses de cámara a intervalo CFR uniforme (1/fps s) con slerp de cuaterniones y recorte de pausas quietas extremas. */
function remuestrearCFR(cuadros, fps = FPS) {
  if (!cuadros || cuadros.length < 2) return cuadros ? cuadros.slice() : [];
  const quieto = (a, b) => {
    const dp = Math.hypot(a.p[0] - b.p[0], a.p[1] - b.p[1], a.p[2] - b.p[2]);
    const dq = Math.abs(a.q[0] * b.q[0] + a.q[1] * b.q[1] + a.q[2] * b.q[2] + a.q[3] * b.q[3]);
    return dp < 0.01 && dq > 0.99998 && Math.abs((a.fov || 50) - (b.fov || 50)) < 0.05;
  };
  let i0 = 0, i1 = cuadros.length - 1;
  while (i0 < i1 && quieto(cuadros[i0], cuadros[i0 + 1])) i0++;
  while (i1 > i0 && quieto(cuadros[i1 - 1], cuadros[i1])) i1--;
  const base = cuadros.slice(i0, i1 + 1);
  if (base.length < 2) return base;

  const tStart = base[0].t, tEnd = base[base.length - 1].t;
  const dur = Math.max(1 / fps, tEnd - tStart);
  const n = Math.max(2, Math.round(dur * fps));
  const qa = new THREE.Quaternion(), qb = new THREE.Quaternion();
  const out = [];
  let k = 0;
  for (let i = 0; i <= n; i++) {
    const t = tStart + i / fps;
    while (k < base.length - 2 && base[k + 1].t < t) k++;
    const a = base[k], b = base[Math.min(base.length - 1, k + 1)];
    const span = Math.max(1e-5, b.t - a.t);
    const f = Math.max(0, Math.min(1, (t - a.t) / span));
    qa.fromArray(a.q); qb.fromArray(b.q); qa.slerp(qb, f);
    out.push({
      t: +(i / fps).toFixed(4),
      p: [a.p[0] + (b.p[0] - a.p[0]) * f, a.p[1] + (b.p[1] - a.p[1]) * f, a.p[2] + (b.p[2] - a.p[2]) * f],
      q: qa.toArray(),
      fov: (a.fov || 50) + ((b.fov || 50) - (a.fov || 50)) * f,
      W: f < 0.5 ? a.W : b.W,
      modo: a.modo,
    });
  }
  return out;
}

export function crearGrabador(api) {
  const { renderer, scene, camera, statusEl, aplicarPose, simular } = api;
  const cv = document.createElement('canvas'); cv.width = W720; cv.height = H720;
  const cx = cv.getContext('2d');
  const G = { grabando: false, trayecto: null, grabandoTrayecto: false, reproduciendo: false, rec: null, partes: [], t0: 0, ultimo: null, clipCuadros: [] };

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

  /** Codifica una lista de cuadros CFR a MP4 H.264 silencioso usando WebCodecs + mp4-muxer. */
  async function codificarMP4({ cuadros, fps, applyFn, simFn, etiqueta }) {
    const target = new ArrayBufferTarget();
    const muxer = new Muxer({
      target,
      video: { codec: 'avc', width: W720, height: H720 },
      fastStart: 'in-memory',
    });
    const encoder = new VideoEncoder({
      output: (chunk, meta) => muxer.addVideoChunk(chunk, meta),
      error: (e) => { console.error('[V153 VideoEncoder]', e); },
    });
    const cfgBase = { codec: 'avc1.42001f', width: W720, height: H720, bitrate: 6_000_000, framerate: fps };
    const sup = await VideoEncoder.isConfigSupported(cfgBase);
    encoder.configure(sup.supported ? cfgBase : { ...cfgBase, codec: 'avc1.4d002a' });

    let tPrev = cuadros[0].t;
    for (let i = 0; i < cuadros.length; i++) {
      const f = cuadros[i];
      if (applyFn) applyFn(f);
      if (simFn) simFn(Math.max(1 / fps, f.t - tPrev));
      tPrev = f.t;
      renderer.render(scene, camera);
      copiarFrame();
      const timestampUs = Math.round((i * 1_000_000) / fps);
      const durationUs = Math.round(1_000_000 / fps);
      const vf = new VideoFrame(cv, { timestamp: timestampUs, duration: durationUs });
      encoder.encode(vf, { keyFrame: i % fps === 0 });
      vf.close();
      if (i % 4 === 0) {
        statusEl.textContent = `Codificando «${etiqueta}» MP4 24 fps CFR (${i + 1}/${cuadros.length})…`;
        await cederUI();
      }
    }
    await encoder.flush();
    encoder.close();
    muxer.finalize();
    return new Blob([target.buffer], { type: 'video/mp4' });
  }

  /** Fallback clásico si el navegador no soporta WebCodecs. */
  async function codificarWebM({ cuadros, fps, applyFn, simFn }) {
    const stream = cv.captureStream(0), track0 = stream.getVideoTracks()[0], mime = mejorMime();
    const rec = new MediaRecorder(stream, mime ? { mimeType: mime, videoBitsPerSecond: 8_000_000 } : undefined);
    const partes = [];
    rec.ondataavailable = (e) => { if (e.data && e.data.size) partes.push(e.data); };
    const fin = new Promise((res) => { rec.onstop = res; });
    rec.start(250);
    let tPrev = cuadros[0].t;
    for (const f of cuadros) {
      if (applyFn) applyFn(f);
      if (simFn) simFn(Math.max(1 / fps, f.t - tPrev));
      tPrev = f.t;
      renderer.render(scene, camera); copiarFrame();
      if (track0 && track0.requestFrame) track0.requestFrame();
      await cederUI();
    }
    rec.stop(); await fin;
    const tipo = rec.mimeType || 'video/webm';
    return { blob: new Blob(partes, { type: tipo }), ext: tipo.includes('mp4') ? 'mp4' : 'webm' };
  }

  // En V153, iniciarClip captura poses livianas (cero pérdida en 0 GPU) y al detener renderiza offline 24 fps CFR exactos!
  function iniciarClip(tag = 'clip') {
    if (G.grabando) return;
    G.clipCuadros = []; G.t0 = performance.now(); G.ultimo = null; G.grabando = true; G.tag = tag;
    statusEl.textContent = 'Capturando recorrido (al detener se exportará en MP4 24 fps CFR sin saltos)…';
  }
  async function detenerClip() {
    if (!G.grabando) return;
    G.grabando = false;
    const raw = G.clipCuadros.slice();
    G.clipCuadros = [];
    if (raw.length < 2) { statusEl.textContent = 'Clip demasiado corto (mové la cámara antes de detener).'; return; }
    const cfr = remuestrearCFR(raw, FPS);
    G.reproduciendo = true;
    try {
      const nombreBase = `Torre_Edmon_${G.tag || 'clip'}_24fps_${marcaTiempo()}`;
      if (webcodecsSoportado()) {
        const blob = await codificarMP4({ cuadros: cfr, fps: FPS, applyFn: aplicarPose, simFn: simular, etiqueta: G.tag || 'clip' });
        await guardar(blob, `${nombreBase}.mp4`);
      } else {
        const { blob, ext } = await codificarWebM({ cuadros: cfr, fps: FPS, applyFn: aplicarPose, simFn: simular });
        await guardar(blob, `${nombreBase}.${ext}`);
      }
      statusEl.textContent = `Clip exportado: ${cfr.length} cuadros exactos a ${FPS} fps CFR (${(cfr.length / FPS).toFixed(1)} s, sin sonido).`;
    } catch (e) {
      console.error('[V153 detenerClip]', e);
      statusEl.textContent = `Error al codificar clip: ${e.message || e}`;
    } finally {
      G.reproduciendo = false;
    }
  }

  function iniciarTrayecto() {
    G.trayecto = { version: 'V153', fps: FPS, cuadros: [] }; G.t0 = performance.now(); G.ultimo = null; G.grabandoTrayecto = true;
    statusEl.textContent = 'Grabando trayecto de cámara (24 fps)…';
  }
  function detenerTrayecto() {
    if (!G.grabandoTrayecto) return; G.grabandoTrayecto = false;
    statusEl.textContent = `Trayecto grabado: ${G.trayecto.cuadros.length} cuadros (${(G.trayecto.cuadros.length / FPS).toFixed(1)} s).`;
    return G.trayecto;
  }
  function alCuadro(pose) {
    if (!G.reproduciendo && (G.grabando || G.grabandoTrayecto)) {
      const t = (performance.now() - G.t0) / 1000;
      if (G.ultimo === null || t - G.ultimo >= 1 / FPS - 0.002) {
        G.ultimo = t;
        const item = { t: +t.toFixed(4), ...pose() };
        if (G.grabando) G.clipCuadros.push(item);
        if (G.grabandoTrayecto && G.trayecto) G.trayecto.cuadros.push(item);
      }
    } else {
      G.ultimo = null;
    }
  }

  async function renderizarPases(track, pases, tag, applyFn, simFn) {
    if (!track || !track.cuadros.length) { statusEl.textContent = 'No hay trayecto grabado/cargado.'; return; }
    const cfr = remuestrearCFR(track.cuadros, FPS);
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
        statusEl.textContent = `Renderizando pase «${pase}» (${cfr.length} cuadros · ${FPS} fps CFR)…`;
        if (pase !== 'color') { if (sky) sky.visible = false; scene.fog = null; scene.background = new THREE.Color(0x000000); }
        scene.overrideMaterial = pase === 'arcilla' ? clay : pase === 'profundidad' ? prof : pase === 'normales' ? norm : null;
        if (pase === 'profundidad') { camera.near = 0.3; camera.far = 160; camera.updateProjectionMatrix(); }
        const nombreBase = `Torre_Edmon_${tag}_pase-${pase}_24fps_${marcaTiempo()}`;
        if (webcodecsSoportado()) {
          const blob = await codificarMP4({ cuadros: cfr, fps: FPS, applyFn, simFn, etiqueta: pase });
          await guardar(blob, `${nombreBase}.mp4`);
        } else {
          const { blob, ext } = await codificarWebM({ cuadros: cfr, fps: FPS, applyFn, simFn });
          await guardar(blob, `${nombreBase}.${ext}`);
        }
        scene.overrideMaterial = null; scene.fog = fog; scene.background = bg; if (sky) sky.visible = true; camera.near = near; camera.far = far; camera.updateProjectionMatrix();
      }
      statusEl.textContent = `Pases exportados en 24 fps CFR (${cfr.length} cuadros sin saltos).`;
    } finally {
      scene.overrideMaterial = null; scene.fog = fog; scene.background = bg;
      if (sky) sky.visible = true;
      camera.near = near; camera.far = far; camera.updateProjectionMatrix();
      for (const [c, vis] of ocultos) c.visible = vis;
      clay.dispose(); prof.dispose(); norm.dispose();
      G.reproduciendo = false;
    }
  }

  return { G, iniciarClip, detenerClip, iniciarTrayecto, detenerTrayecto, alCuadro, renderizarPases, guardar, remuestrearCFR };
}
