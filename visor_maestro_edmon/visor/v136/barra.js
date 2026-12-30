// Interfaz V155 · Barra flotante 2.0 centrada en #viewport-main, 100% dirigida por eventos (0 setInterval, 0 rAF propio).
// Grupos: Modo · Nivel · Sol (efemérides NOAA) · Captura (con cronómetro/cuadros) · Revisión · Vista · Calidad.
// Atajos: 1/2/3 modos · F foto · R clip · T trayecto · P pin · G tag · H panel · PgUp/PgDn nivel · Home reset · F11 pantalla completa.
import { Estado } from './estado.js';
import { ESTACIONES, formatearHora } from './sol.js';

const NIVELES_UI = [
  ['SS', 'SS · Subsuelo'],
  ['PB', 'PB · Hall'],
  ['EP', 'EP · Entrepiso'],
  ['P1', '2° Piso (P1)'],
  ...Array.from({ length: 12 }, (_, i) => [`P${i + 2}`, `P${i + 2}`]),
  ['P14', 'Terraza P14'],
  ['CALLE', 'Calle / Parque'],
];

const SVG = {
  orbit: '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="10" cy="10" r="6.5"/><ellipse cx="10" cy="10" rx="6.5" ry="2.6"/><line x1="10" y1="3.5" x2="10" y2="16.5"/></svg>',
  fly: '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M2.5 10.5L17.5 4.5L11.5 17.5L9.5 11.5L2.5 10.5Z"/></svg>',
  walk: '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="10" cy="4.2" r="1.8"/><path d="M7.5 17.5L9.2 11.8L7.2 9.5L9.8 7.5L12.5 9.2L14 11.2M10.4 12.2L12.8 17.5"/></svg>',
  sun: '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="10" cy="10" r="3.5"/><path d="M10 2.5V4.5M10 15.5V17.5M2.5 10H4.5M15.5 10H17.5M4.7 4.7L6.1 6.1M13.9 13.9L15.3 15.3M15.3 4.7L13.9 6.1M6.1 13.9L4.7 15.3"/></svg>',
  photo: '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="2.5" y="5.5" width="15" height="10.5" rx="2"/><circle cx="10" cy="10.7" r="2.8"/><path d="M7 5.5L8.2 3.8H11.8L13 5.5"/></svg>',
  clip: '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="2.5" y="5.5" width="10.5" height="9" rx="1.8"/><path d="M13 8.8L17.5 6.4V13.6L13 11.2Z"/></svg>',
  tray: '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3.5 14.5C6.5 5.5 13.5 14.5 16.5 5.5"/><circle cx="3.5" cy="14.5" r="1.6" fill="currentColor"/><circle cx="16.5" cy="5.5" r="1.6" fill="currentColor"/></svg>',
  pin: '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M10 17.2C10 17.2 15 12.2 15 8.2A5 5 0 1 0 5 8.2C5 12.2 10 17.2 10 17.2Z"/><circle cx="10" cy="8.2" r="1.8"/></svg>',
  tag: '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3.5 10.2V4.5A1 1 0 0 1 4.5 3.5H10.2L16.8 10.1L10.1 16.8L3.5 10.2Z"/><circle cx="7.2" cy="7.2" r="1.1" fill="currentColor"/></svg>',
  reset: '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4.2 10A5.8 5.8 0 1 0 5.8 6"/><path d="M4 3.5V6.5H7"/></svg>',
  full: '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3.5 7.5V3.5H7.5M12.5 3.5H16.5V7.5M16.5 12.5V16.5H12.5M7.5 16.5H3.5V12.5"/></svg>',
  panel: '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="2.8" y="3.5" width="14.4" height="13" rx="1.8"/><line x1="7.8" y1="3.5" x2="7.8" y2="16.5"/></svg>',
  more: '<svg viewBox="0 0 20 20" width="16" height="16" fill="currentColor" aria-hidden="true"><circle cx="4.5" cy="10" r="1.5"/><circle cx="10" cy="10" r="1.5"/><circle cx="15.5" cy="10" r="1.5"/></svg>',
};

/** Búsqueda binaria sobre niveles ordenados por Z para resolver el nivel actual en O(log n). */
export function resolverNivelPorZ(nivelesOrdenados, feetY) {
  if (!nivelesOrdenados.length) return '—';
  let lo = 0, hi = nivelesOrdenados.length - 1;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (nivelesOrdenados[mid][1] < feetY) lo = mid + 1;
    else hi = mid;
  }
  let best = nivelesOrdenados[lo];
  if (lo > 0 && Math.abs(nivelesOrdenados[lo - 1][1] - feetY) < Math.abs(best[1] - feetY)) {
    best = nivelesOrdenados[lo - 1];
  }
  if (Math.abs(best[1] - feetY) > 1.65) return 'entre niveles';
  return best[0] === 'P1' ? '2° Piso' : best[0];
}

export function crearBarra(ctx) {
  const { viewport, acciones, nivelesZ } = ctx;
  const host = viewport || document.getElementById('viewport-main') || document.body;
  const showDebugFps = new URLSearchParams(location.search).get('debug') === '1';

  const css = document.createElement('style');
  css.textContent = `
  #viewport-main{ container-type:inline-size; container-name:viewport; }
  #v-barra{
    position:absolute; left:50%; bottom:14px; transform:translateX(-50%); z-index:35;
    display:flex; align-items:center; flex-wrap:nowrap; gap:6px; padding:6px 8px;
    border-radius:12px; background:rgba(16,19,24,.90); border:1px solid rgba(255,255,255,.12);
    backdrop-filter:blur(10px); box-shadow:0 8px 28px rgba(0,0,0,.52);
    max-width:calc(100% - 20px);
  }
  #v-barra .vb-grp{ display:inline-flex; align-items:center; gap:4px; padding-right:6px; border-right:1px solid rgba(255,255,255,.10); }
  #v-barra .vb-grp:last-child{ padding-right:0; border-right:none; }
  #v-barra button, #v-barra select{
    min-width:44px; min-height:44px; padding:0 10px; border-radius:8px;
    border:1px solid #353b45; background:#1c2129; color:#f0eae0;
    font:600 12.5px "Bahnschrift","Trebuchet MS",sans-serif; cursor:pointer; white-space:nowrap;
    display:inline-flex; align-items:center; justify-content:center; gap:6px;
    transition:background .15s ease, border-color .15s ease, color .15s ease;
  }
  #v-barra select{ padding:0 8px; max-width:128px; }
  #v-barra button:hover, #v-barra select:hover{ background:#272d37; border-color:#d4b078; }
  #v-barra button:focus-visible, #v-barra select:focus-visible{ outline:2px solid #d4b078; outline-offset:2px; }
  #v-barra button[aria-pressed="true"], #v-barra button.vb-on{ background:#2e261b; border-color:#d4b078; color:#f7e4be; }
  #v-barra button.vb-rec-on{ background:#9f2a1d; border-color:#e05442; color:#ffffff; }
  #v-barra button.vb-tray-on{ background:#7d5616; border-color:#e3a840; color:#fff7e6; }
  #v-barra button.vb-pin-on{ background:#a63329; border-color:#e05a4f; color:#ffffff; }
  #v-barra button.vb-tag-on{ background:#235c73; border-color:#69b3d1; color:#f2fbff; }
  #v-barra .vb-dot{ width:8px; height:8px; border-radius:50%; background:#ff5a47; display:inline-block; }
  #v-barra .vb-dia{ color:#f3bc52; font-size:11px; }
  #v-barra .vb-more-btn{ display:none; }
  #v-sol-pop, #v-more-pop{
    position:absolute; bottom:74px; left:50%; transform:translateX(-50%); z-index:40;
    background:rgba(18,21,26,.96); border:1px solid #3a404a; border-radius:10px;
    padding:12px 14px; color:#ede6db; box-shadow:0 12px 32px rgba(0,0,0,.6);
    display:none; flex-direction:column; gap:10px; width:min(320px, calc(100% - 24px));
    font:12.5px "Bahnschrift","Trebuchet MS",sans-serif;
  }
  #v-sol-pop.open, #v-more-pop.open{ display:flex; }
  .vb-pop-head{ display:flex; justify-content:space-between; align-items:center; gap:8px; }
  .vb-pop-title{ font-size:11px; text-transform:uppercase; letter-spacing:.09em; color:#d4b078; font-weight:700; }
  .vb-pop-meta{ font-family:"Consolas",monospace; font-size:11px; color:#b8b3aa; }
  .vb-pop-row{ display:grid; grid-template-columns:repeat(3,1fr); gap:6px; }
  .vb-pop-row button{ min-height:44px; padding:6px 8px; border-radius:7px; border:1px solid #353b45; background:#1c2129; color:#ede6db; font:600 12px inherit; cursor:pointer; }
  .vb-pop-row button[aria-pressed="true"]{ background:#2e261b; border-color:#d4b078; color:#f7e4be; }
  .vb-sol-slider{ width:100%; accent-color:#d4b078; min-height:44px; }
  #v-hud{
    position:absolute; right:12px; top:12px; z-index:35;
    padding:7px 11px; border-radius:8px; background:rgba(16,19,24,.86);
    border:1px solid rgba(255,255,255,.12); color:#ede6db;
    font:12px/1.4 "Consolas",monospace; pointer-events:none; text-align:right;
  }
  #v-hud b{ color:#f2d29b; }
  @container viewport (max-width:1180px){
    #v-barra{ gap:4px; padding:5px 6px; }
    #v-barra .vb-grp{ gap:3px; padding-right:5px; }
    #v-barra .vb-lbl{ display:none; }
    #v-barra button{ padding:0 8px; }
    #v-barra select{ max-width:104px; padding:0 6px; font-size:12px; }
  }
  @media (max-width:1440px){
    #v-barra .vb-lbl{ display:none; }
    #v-barra button{ padding:0 8px; }
    #v-barra select{ max-width:104px; padding:0 6px; font-size:12px; }
  }
  @media (max-width:768px){
    #v-barra{ bottom:8px; padding:4px 6px; gap:4px; }
    #v-barra .vb-grp{ padding-right:4px; gap:3px; }
    #v-barra .vb-sec-opt{ display:none !important; }
    #v-barra .vb-more-btn{ display:inline-flex; }
    #v-barra select{ max-width:96px; font-size:11.5px; }
  }
  @media (prefers-reduced-motion:reduce){
    #v-barra button, #v-barra select{ transition:none; }
  }`;
  document.head.appendChild(css);

  const barra = document.createElement('div');
  barra.id = 'v-barra';
  barra.setAttribute('role', 'toolbar');
  barra.setAttribute('aria-label', 'Barra de herramientas del visor 3D');

  const mkGrp = (cls = '') => {
    const g = document.createElement('div');
    g.className = `vb-grp ${cls}`.trim();
    barra.appendChild(g);
    return g;
  };
  const mkBtn = (parent, icon, label, title, onClick, keepLabel = false) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.title = title;
    b.setAttribute('aria-label', label);
    b.innerHTML = `${icon}<span class="${keepLabel ? '' : 'vb-lbl'}">${label}</span>`;
    b.addEventListener('click', onClick);
    parent.appendChild(b);
    return b;
  };

  // 1) Modo (Órbita · Vuelo · Caminar)
  const gModo = mkGrp();
  const bOrbit = mkBtn(gModo, SVG.orbit, 'Órbita', 'Modo Órbita (tecla 1)', () => acciones.setMode('orbit'));
  const bFly = mkBtn(gModo, SVG.fly, 'Vuelo', 'Modo Vuelo (tecla 2)', () => acciones.setMode('fly'));
  const bWalk = mkBtn(gModo, SVG.walk, 'Caminar', 'Modo Caminata con colisiones (tecla 3)', () => acciones.setMode('walk'));

  // 2) Nivel selector
  const gNiv = mkGrp();
  const selNivel = document.createElement('select');
  selNivel.id = 'vb-nivel';
  selNivel.title = 'Saltar a nivel (PageUp / PageDown)';
  selNivel.setAttribute('aria-label', 'Seleccionar nivel del edificio');
  for (const [val, txt] of NIVELES_UI) {
    const opt = document.createElement('option');
    opt.value = val; opt.textContent = txt;
    selNivel.appendChild(opt);
  }
  selNivel.value = 'PB';
  selNivel.addEventListener('change', () => acciones.irANivel(selNivel.value));
  gNiv.appendChild(selNivel);

  // 3) Sol (popover con hora + estación)
  const gSol = mkGrp('vb-sec-opt');
  const bSol = mkBtn(gSol, SVG.sun, '18:15', 'Sol real Posadas (hora y estación)', () => {
    morePop.classList.remove('open');
    solPop.classList.toggle('open');
  }, true);

  // 4) Captura (Foto · Clip · Trayecto)
  const gCap = mkGrp();
  mkBtn(gCap, SVG.photo, 'Foto', 'Tomar foto JPG (tecla F)', () => acciones.foto());
  const bClip = mkBtn(gCap, SVG.clip, 'Clip', 'Grabar clip MP4 720p (tecla R)', () => acciones.toggleClip());
  const bTray = mkBtn(gCap, SVG.tray, 'Trayecto', 'Grabar trayecto V2V (tecla T)', () => acciones.toggleTrayecto());

  // 5) Revisión (Pin · Tag)
  const gRev = mkGrp('vb-sec-opt');
  const bPin = mkBtn(gRev, SVG.pin, 'Pin', 'Marcar Pin de Error (tecla P)', () => acciones.togglePin());
  const bTag = mkBtn(gRev, SVG.tag, 'Tag', 'Agregar Tag descriptivo (tecla G)', () => acciones.toggleTag());

  // 6) Vista (Reset · Pantalla completa · Panel)
  const gVis = mkGrp('vb-sec-opt');
  mkBtn(gVis, SVG.reset, 'Reset', 'Reiniciar vista maestra (tecla Home)', () => acciones.reset());
  const bFull = mkBtn(gVis, SVG.full, 'Pantalla', 'Pantalla completa (F11)', () => toggleFullscreen());
  const bPanel = mkBtn(gVis, SVG.panel, 'Panel', 'Mostrar u ocultar panel lateral (tecla H)', () => acciones.togglePanel());

  // 7) Calidad (Alto / Medio / Ahorro)
  const gCal = mkGrp('vb-sec-opt');
  const selCal = document.createElement('select');
  selCal.id = 'vb-calidad';
  selCal.title = 'Perfil de rendimiento visual';
  selCal.setAttribute('aria-label', 'Calidad gráfica');
  selCal.innerHTML = '<option value="alto">Alto</option><option value="medio">Medio</option><option value="ahorro">Ahorro</option>';
  selCal.addEventListener('change', () => acciones.setCalidad(selCal.value));
  gCal.appendChild(selCal);

  // Botón móvil "⋯" para grupos secundarios
  const bMore = mkBtn(barra, SVG.more, 'Más', 'Más herramientas (Sol, Pin, Tag, Calidad, Panel)', () => {
    solPop.classList.remove('open');
    morePop.classList.toggle('open');
  });
  bMore.classList.add('vb-more-btn');

  // Popover Sol (NOAA)
  const solPop = document.createElement('div');
  solPop.id = 'v-sol-pop';
  solPop.setAttribute('role', 'dialog');
  solPop.setAttribute('aria-label', 'Control solar de Posadas');
  solPop.innerHTML = `
    <div class="vb-pop-head">
      <span class="vb-pop-title">Sol Real · Posadas (UTC-3)</span>
      <span class="vb-pop-meta" id="vb-sol-meta">Az — · El —</span>
    </div>
    <input id="vb-sol-hora" class="vb-sol-slider" type="range" min="6" max="20" step="0.25" value="18.25" aria-label="Hora solar local" />
    <div class="vb-pop-row" id="vb-sol-est">
      <button type="button" data-est="verano">Verano</button>
      <button type="button" data-est="equinoccio">Equinoccio</button>
      <button type="button" data-est="invierno">Invierno</button>
    </div>
    <div class="vb-pop-row" id="vb-sol-pre">
      <button type="button" data-sun="manana">Mañana</button>
      <button type="button" data-sun="mediodia">Mediodía</button>
      <button type="button" data-sun="atardecer">Atardecer</button>
    </div>`;

  // Popover Móvil "⋯"
  const morePop = document.createElement('div');
  morePop.id = 'v-more-pop';
  morePop.setAttribute('role', 'dialog');
  morePop.setAttribute('aria-label', 'Herramientas adicionales');
  morePop.innerHTML = `
    <div class="vb-pop-head"><span class="vb-pop-title">Herramientas</span></div>
    <div class="vb-pop-row">
      <button type="button" id="vm-sol">Sol</button>
      <button type="button" id="vm-pin">Pin</button>
      <button type="button" id="vm-tag">Tag</button>
    </div>
    <div class="vb-pop-row">
      <button type="button" id="vm-reset">Reset</button>
      <button type="button" id="vm-full">Pantalla</button>
      <button type="button" id="vm-panel">Panel</button>
    </div>
    <div class="vb-pop-row" id="vm-cal">
      <button type="button" data-cal="alto">Alto</button>
      <button type="button" data-cal="medio">Medio</button>
      <button type="button" data-cal="ahorro">Ahorro</button>
    </div>`;

  host.append(barra, solPop, morePop);

  // Eventos del popover Sol
  const slHora = solPop.querySelector('#vb-sol-hora');
  const solMeta = solPop.querySelector('#vb-sol-meta');
  slHora.addEventListener('input', () => {
    acciones.setSolHora(Number(slHora.value), Estado.get('solEstacion'));
  });
  solPop.querySelectorAll('[data-est]').forEach((b) => {
    b.addEventListener('click', () => acciones.setSolHora(Number(slHora.value), b.dataset.est));
  });
  solPop.querySelectorAll('[data-sun]').forEach((b) => {
    b.addEventListener('click', () => acciones.applySunPreset(b.dataset.sun));
  });

  // Eventos del popover Móvil
  morePop.querySelector('#vm-sol').addEventListener('click', () => { morePop.classList.remove('open'); solPop.classList.add('open'); });
  morePop.querySelector('#vm-pin').addEventListener('click', () => { morePop.classList.remove('open'); acciones.togglePin(); });
  morePop.querySelector('#vm-tag').addEventListener('click', () => { morePop.classList.remove('open'); acciones.toggleTag(); });
  morePop.querySelector('#vm-reset').addEventListener('click', () => { morePop.classList.remove('open'); acciones.reset(); });
  morePop.querySelector('#vm-full').addEventListener('click', () => { morePop.classList.remove('open'); toggleFullscreen(); });
  morePop.querySelector('#vm-panel').addEventListener('click', () => { morePop.classList.remove('open'); acciones.togglePanel(); });
  morePop.querySelectorAll('#vm-cal [data-cal]').forEach((b) => {
    b.addEventListener('click', () => { acciones.setCalidad(b.dataset.cal); morePop.classList.remove('open'); });
  });

  // Cerrar popovers al hacer clic fuera
  host.addEventListener('pointerdown', (e) => {
    if (!barra.contains(e.target) && !solPop.contains(e.target)) solPop.classList.remove('open');
    if (!barra.contains(e.target) && !morePop.contains(e.target)) morePop.classList.remove('open');
  });

  function toggleFullscreen() {
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    else if (host.requestFullscreen) host.requestFullscreen().catch(() => {});
  }

  // HUD por evento (sin setInterval ni rAF propio; FPS solo con ?debug=1)
  const hud = document.createElement('div');
  hud.id = 'v-hud';
  const hudMain = document.createElement('div');
  const hudSub = document.createElement('div');
  hud.append(hudMain, hudSub);
  host.appendChild(hud);

  let clipTimer = null;
  let lastHudTxt = '';

  function fmtChrono(ms) {
    const s = Math.max(0, Math.floor(ms / 1000));
    return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
  }

  function sincronizarUI() {
    const d = Estado.datos;
    bOrbit.setAttribute('aria-pressed', String(d.modo === 'orbit'));
    bFly.setAttribute('aria-pressed', String(d.modo === 'fly'));
    bWalk.setAttribute('aria-pressed', String(d.modo === 'walk'));

    bPin.setAttribute('aria-pressed', String(d.pinMode));
    bPin.classList.toggle('vb-pin-on', d.pinMode);
    bTag.setAttribute('aria-pressed', String(d.tagMode));
    bTag.classList.toggle('vb-tag-on', d.tagMode);
    bPanel.setAttribute('aria-pressed', String(d.panelAbierto));

    // Clip con punto rojo + cronómetro mm:ss (sin polling permanente)
    bClip.classList.toggle('vb-rec-on', d.grabandoClip);
    bClip.setAttribute('aria-pressed', String(d.grabandoClip));
    if (d.grabandoClip) {
      bClip.innerHTML = `<span class="vb-dot" aria-hidden="true"></span><span>${fmtChrono(performance.now() - d.clipInicioMs)}</span>`;
      if (!clipTimer) {
        clipTimer = setInterval(() => {
          if (!Estado.get('grabandoClip')) { clearInterval(clipTimer); clipTimer = null; return; }
          bClip.innerHTML = `<span class="vb-dot" aria-hidden="true"></span><span>${fmtChrono(performance.now() - Estado.get('clipInicioMs'))}</span>`;
        }, 1000);
      }
    } else {
      if (clipTimer) { clearInterval(clipTimer); clipTimer = null; }
      bClip.innerHTML = `${SVG.clip}<span class="vb-lbl">Clip</span>`;
    }

    // Trayecto con rombo + contador de cuadros
    bTray.classList.toggle('vb-tray-on', d.grabandoTrayecto);
    bTray.setAttribute('aria-pressed', String(d.grabandoTrayecto));
    if (d.grabandoTrayecto) {
      bTray.innerHTML = `<span class="vb-dia" aria-hidden="true">◆</span><span>${d.trayectoCuadros}f</span>`;
    } else {
      bTray.innerHTML = `${SVG.tray}<span class="vb-lbl">Trayecto</span>`;
    }

    // Sol
    const hStr = formatearHora(d.solHora);
    const lblSol = bSol.querySelector('span');
    if (lblSol) lblSol.textContent = hStr;
    if (Math.abs(Number(slHora.value) - d.solHora) > 0.05) slHora.value = String(d.solHora);
    solMeta.textContent = `Az ${Math.round(d.solAz)}° · El ${Math.round(d.solElev)}°`;
    solPop.querySelectorAll('[data-est]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.est === d.solEstacion)));
    solPop.querySelectorAll('[data-sun]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.sun === d.solPreset)));

    // Calidad
    if (selCal.value !== d.calidad) selCal.value = d.calidad;
    morePop.querySelectorAll('#vm-cal [data-cal]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.cal === d.calidad)));

    // HUD (actualiza DOM solo si cambió)
    const modoLbl = { orbit: 'Órbita', fly: 'Vuelo', walk: 'Caminata' }[d.modo] || '';
    const calLbl = { alto: 'Alto', medio: 'Medio', ahorro: 'Ahorro' }[d.calidad] || d.calidad;
    const l1 = `${modoLbl}${d.modo === 'walk' && d.nivel !== '—' ? ' · ' + d.nivel : ''}`;
    const l2 = `${calLbl}${!d.colisiones && d.modo === 'walk' ? ' · libre' : ''}${showDebugFps ? ` · ${d.fps} fps` : ''}`;
    const combined = `${l1}|${l2}`;
    if (combined !== lastHudTxt) {
      lastHudTxt = combined;
      hudMain.innerHTML = `<b>${modoLbl}</b>${d.modo === 'walk' && d.nivel !== '—' ? ` · ${d.nivel}` : ''}`;
      hudSub.textContent = l2;
    }
  }

  Estado.addEventListener('cambio', sincronizarUI);
  sincronizarUI();

  // Atajos de teclado (ignorados cuando el foco está en un campo de texto)
  const clavesNivel = NIVELES_UI.map((x) => x[0]);
  window.addEventListener('keydown', (e) => {
    const tag = document.activeElement && document.activeElement.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.code === 'Digit1') { acciones.setMode('orbit'); }
    else if (e.code === 'Digit2') { acciones.setMode('fly'); }
    else if (e.code === 'Digit3') { acciones.setMode('walk'); }
    else if (e.code === 'KeyF') { e.preventDefault(); acciones.foto(); }
    else if (e.code === 'KeyR') { e.preventDefault(); acciones.toggleClip(); }
    else if (e.code === 'KeyT') { e.preventDefault(); acciones.toggleTrayecto(); }
    else if (e.code === 'KeyP') { e.preventDefault(); acciones.togglePin(); }
    else if (e.code === 'KeyG') { e.preventDefault(); acciones.toggleTag(); }
    else if (e.code === 'KeyH') { e.preventDefault(); acciones.togglePanel(); }
    else if (e.code === 'Home') { e.preventDefault(); acciones.reset(); }
    else if (e.code === 'F11') { e.preventDefault(); toggleFullscreen(); }
    else if (e.code === 'PageUp' || e.code === 'PageDown') {
      e.preventDefault();
      const idx = Math.max(0, clavesNivel.indexOf(selNivel.value));
      const next = e.code === 'PageUp' ? Math.min(clavesNivel.length - 1, idx + 1) : Math.max(0, idx - 1);
      selNivel.value = clavesNivel[next];
      acciones.irANivel(selNivel.value);
    }
  });

  return { barra, hud, selNivel, sincronizarUI };
}
