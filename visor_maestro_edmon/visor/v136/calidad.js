// V155 · Calidad adaptativa y modo ahorro (Alto / Medio / Ahorro) + autodetección de hardware/SwiftShader + histéresis.
// Sin bucle rAF propio: recibe muestras de tiempo de cuadro activo desde el bucle principal.
import { Estado } from './estado.js';

const LS_KEY = 'torre_edmon_calidad_v155';

export const PERFILES = {
  alto: {
    id: 'alto',
    label: 'Alto',
    dprMax: 2.0,
    shadowSize: 2048,
    shadowIdleOnly: false,
    anisotropy: 8,
    aguaAnimada: true,
    fogMul: 1.0,
    envMul: 1.0,
  },
  medio: {
    id: 'medio',
    label: 'Medio',
    dprMax: 1.25,
    shadowSize: 1024,
    shadowIdleOnly: false,
    anisotropy: 4,
    aguaAnimada: true,
    fogMul: 1.12,
    envMul: 0.92,
  },
  ahorro: {
    id: 'ahorro',
    label: 'Ahorro',
    dprMax: 1.0,
    shadowSize: 1024,
    shadowIdleOnly: true,
    anisotropy: 2,
    aguaAnimada: false,
    fogMul: 1.65,
    envMul: 0.85,
  },
};

export function detectarGPU(renderer) {
  try {
    const gl = renderer.getContext();
    const ext = gl.getExtension('WEBGL_debug_renderer_info');
    if (ext) return String(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) || '');
  } catch {}
  return '';
}

export function elegirPerfilInicial(renderer) {
  const qs = new URLSearchParams(location.search).get('calidad');
  if (qs && PERFILES[qs]) return { nivel: qs, manual: true };
  try {
    const saved = localStorage.getItem(LS_KEY);
    if (saved && PERFILES[saved]) return { nivel: saved, manual: true };
  } catch {}
  const gpu = detectarGPU(renderer);
  const esSoftware = /SwiftShader|llvmpipe|Software|Basic Render/i.test(gpu);
  const mem = Number(navigator.deviceMemory || 8);
  const cores = Number(navigator.hardwareConcurrency || 8);
  if (esSoftware || mem <= 4 || cores <= 4) return { nivel: 'ahorro', manual: false, gpu };
  return { nivel: 'alto', manual: false, gpu };
}

export function crearControlCalidad({ renderer, scene, sun, onAplicar }) {
  const init = elegirPerfilInicial(renderer);
  let actual = init.nivel;
  let manual = init.manual;
  let accMs = 0, frames = 0, lowStreak = 0, highStreak = 0;

  function aplicar(nivel, esManual = false) {
    if (!PERFILES[nivel]) return;
    actual = nivel;
    if (esManual) {
      manual = true;
      try { localStorage.setItem(LS_KEY, nivel); } catch {}
    }
    const p = PERFILES[nivel];
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, p.dprMax));
    if (sun && sun.shadow && (sun.shadow.mapSize.x !== p.shadowSize)) {
      sun.shadow.mapSize.set(p.shadowSize, p.shadowSize);
      if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; }
      renderer.shadowMap.needsUpdate = true;
    }
    const maxA = Math.min(p.anisotropy, renderer.capabilities.getMaxAnisotropy());
    const vistos = new Set();
    scene.traverse((o) => {
      if (!o.isMesh || !o.material) return;
      for (const m of (Array.isArray(o.material) ? o.material : [o.material])) {
        if (vistos.has(m)) continue; vistos.add(m);
        if (m.map) { m.map.anisotropy = maxA; m.map.needsUpdate = true; }
      }
    });
    Estado.set('calidad', nivel);
    if (onAplicar) onAplicar(p);
  }

  /** Llamado desde el bucle principal solo en cuadros que realmente renderizaron movimiento. */
  function registrarCuadroActivo(dtMs) {
    if (manual || dtMs <= 0 || dtMs > 500) return;
    accMs += dtMs; frames++;
    if (accMs < 2000) return;
    const fps = (frames * 1000) / accMs;
    accMs = 0; frames = 0;
    if (fps < 36) {
      lowStreak++; highStreak = 0;
      if (lowStreak >= 1) {
        if (actual === 'alto') aplicar('medio', false);
        else if (actual === 'medio') aplicar('ahorro', false);
        lowStreak = 0;
      }
    } else if (fps > 58) {
      highStreak++; lowStreak = 0;
      if (highStreak >= 3) {
        if (actual === 'ahorro') aplicar('medio', false);
        else if (actual === 'medio') aplicar('alto', false);
        highStreak = 0;
      }
    } else {
      lowStreak = 0; highStreak = 0;
    }
  }

  aplicar(actual, false);
  return {
    get nivel() { return actual; },
    get perfil() { return PERFILES[actual]; },
    aplicar,
    registrarCuadroActivo,
    autoInfo: init,
  };
}
