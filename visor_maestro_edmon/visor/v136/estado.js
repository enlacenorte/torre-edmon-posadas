// V155 · Bus de estado reactivo único (EventTarget). Elimina el polling con setInterval en barra.js y desacopla los módulos.
class BusEstado extends EventTarget {
  constructor() {
    super();
    this.datos = {
      modo: 'orbit',
      nivel: '—',
      colisiones: true,
      calidad: 'alto',
      solPreset: 'atardecer',
      solHora: 18.2,
      solEstacion: 'verano',
      solAz: 0,
      solElev: 0,
      grabandoClip: false,
      clipInicioMs: 0,
      grabandoTrayecto: false,
      trayectoCuadros: 0,
      casaActiva: false,
      casaZ: null,
      pinMode: false,
      tagMode: false,
      panelAbierto: true,
      fps: 0,
    };
  }
  get(k) { return this.datos[k]; }
  set(k, v) {
    if (this.datos[k] === v) return;
    this.datos[k] = v;
    this.dispatchEvent(new CustomEvent('cambio', { detail: { clave: k, valor: v, datos: this.datos } }));
  }
  patch(obj) {
    let changed = false;
    for (const [k, v] of Object.entries(obj)) {
      if (this.datos[k] !== v) { this.datos[k] = v; changed = true; }
    }
    if (changed) this.dispatchEvent(new CustomEvent('cambio', { detail: { clave: '*', valor: obj, datos: this.datos } }));
  }
}

export const Estado = new BusEstado();
