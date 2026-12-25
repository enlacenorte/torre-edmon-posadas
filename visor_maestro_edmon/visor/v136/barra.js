// Interfaz V150: barra flotante responsiva (desktop y móvil 375px), indicador de nivel/fps y secciones plegables de la barra lateral.
export function crearBarra({ W, nivelesZ, getMode, reubicar, aside }) {
  const css = document.createElement('style');
  css.textContent = `
  #v-barra{position:fixed;left:calc(50% + 90px);bottom:14px;transform:translateX(-50%);z-index:35;display:flex;flex-wrap:wrap;justify-content:center;gap:6px;padding:6px;border-radius:12px;background:rgba(14,18,24,.86);border:1px solid rgba(255,255,255,.10);backdrop-filter:blur(8px);box-shadow:0 6px 22px rgba(0,0,0,.45);max-width:calc(100vw - 24px)}
  body.collapsed #v-barra{left:50%}
  #v-barra button{min-width:44px;min-height:40px;padding:0 12px;border-radius:8px;border:1px solid #3a4655;background:#1b2531;color:#e8eef5;font:600 13px system-ui,sans-serif;cursor:pointer;white-space:nowrap}
  #v-barra button:hover{background:#26364a}
  #v-barra button:focus-visible{outline:2px solid #d4b078;outline-offset:2px}
  #v-barra button.on{background:#a8321f;border-color:#d9503a}
  #v-hud{position:fixed;right:12px;top:12px;z-index:35;padding:6px 10px;border-radius:8px;background:rgba(14,18,24,.82);border:1px solid rgba(255,255,255,.10);color:#e8eef5;font:12px/1.4 system-ui,sans-serif;pointer-events:none;text-align:right}
  .v-plegable>.sec-title{cursor:pointer;user-select:none}
  .v-plegable>.sec-title::before{content:'\\25BE  '} .v-plegable.v-cerrada>.sec-title::before{content:'\\25B8  '}
  .v-plegable.v-cerrada>:not(.sec-title){display:none!important}
  @media (max-width:768px){
    #v-barra{left:50%;bottom:8px;padding:4px;gap:4px}
    #v-barra button{min-height:44px;padding:0 10px;font-size:12px}
  }`;
  document.head.appendChild(css);

  const barra = document.createElement('div'); barra.id = 'v-barra';
  const mk = (txt, titulo, fn) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = txt; b.title = titulo; b.addEventListener('click', fn); barra.appendChild(b); return b; };
  const click = (id) => () => { const e = document.getElementById(id); if (e) e.click(); };
  mk('Foto', 'Tomar foto JPG', click('btn-photo'));
  const bClip = mk('Clip', 'Grabar clip de video 720p', click('v-rec'));
  const bTray = mk('Trayecto', 'Grabar trayecto de cámara para video→video', click('v-tray'));
  mk('Reubicar', 'Volver a un punto válido de este nivel', reubicar);
  mk('Panel', 'Mostrar u ocultar la barra lateral', click('toggle-ui'));
  document.body.appendChild(barra);

  setInterval(() => {
    const r = document.getElementById('v-rec'), t = document.getElementById('v-tray');
    bClip.classList.toggle('on', !!r && r.classList.contains('on')); bClip.textContent = r && r.classList.contains('on') ? 'Detener' : 'Clip';
    bTray.classList.toggle('on', !!t && t.classList.contains('on')); bTray.textContent = t && t.classList.contains('on') ? 'Detener' : 'Trayecto';
  }, 450);

  const hud = document.createElement('div'); hud.id = 'v-hud'; document.body.appendChild(hud);
  let n = 0, t0 = performance.now(), fps = 0;
  const tick = () => { n++; requestAnimationFrame(tick); }; tick();
  setInterval(() => {
    const ahora = performance.now(); fps = Math.round((n * 1000) / Math.max(1, ahora - t0)); n = 0; t0 = ahora;
    let nivel = '—';
    if (W.activo) { let mejor = Infinity; for (const [k, z] of Object.entries(nivelesZ)) { const d = Math.abs(z - W.feet); if (d < mejor) { mejor = d; nivel = k === 'P1' ? 'P1 · 2° piso' : k; } } if (mejor > 1.6) nivel = 'entre niveles'; }
    const modo = { orbit: 'Órbita', fly: 'Vuelo', walk: 'Caminata' }[getMode()] || '';
    hud.innerHTML = `<b>${modo}</b>${W.activo ? ` · nivel ${nivel}` : ''}<br>${fps} fps${W.colisiones ? '' : ' · sin colisiones'}`;
  }, 700);

  // secciones plegables de la barra lateral
  const cerrar = /Pines|Tags|Grabaci|Casa de mu|Lumion/i;
  aside.querySelectorAll('.sec-title').forEach((t) => {
    const sec = t.parentElement; if (!sec || sec === aside) return;
    sec.classList.add('v-plegable'); if (cerrar.test(t.textContent)) sec.classList.add('v-cerrada');
    t.addEventListener('click', () => sec.classList.toggle('v-cerrada'));
  });
}
