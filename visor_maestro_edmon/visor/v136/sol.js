// Efemérides solares NOAA reales para Posadas, Misiones (UTC-3), sin dependencias externas.
// Convierte fecha + hora local a azimut (N=0°, E=90°), elevación y vectores de luz en el sistema glTF de Torre Edmón.
import * as THREE from 'three';

const DEG = Math.PI / 180;
const RAD = 180 / Math.PI;

export const POSADAS_DEF = {
  lat: -27.35351,
  lon: -55.8940528,
  tzOffsetHours: -3, // Argentina ART (UTC-3, sin horario de verano)
  azPlusYDeg: 6.85,  // Fachada río (+Y canon -> -Z glTF)
};

export const ESTACIONES = {
  verano: { id: 'verano', label: 'Verano (21 Dic)', month: 12, day: 21 },
  equinoccio: { id: 'equinoccio', label: 'Equinoccio (21 Mar)', month: 3, day: 21 },
  invierno: { id: 'invierno', label: 'Invierno (21 Jun)', month: 6, day: 21 },
};

function dayOfYear(year, month, day) {
  const start = Date.UTC(year, 0, 0);
  const curr = Date.UTC(year, month - 1, day);
  return Math.floor((curr - start) / 86400000);
}

/**
 * Calcula posición solar NOAA (aproximación analítica de alta precisión, error < 0.08°).
 * @param {{ year?: number, month: number, day: number, hourLocal: number, lat?: number, lon?: number, tzOffsetHours?: number, azPlusYDeg?: number }} opts
 */
export function posicionSolarNOAA(opts) {
  const year = opts.year ?? 2026;
  const month = opts.month ?? 12;
  const day = opts.day ?? 21;
  const hourLocal = opts.hourLocal ?? 12.75;
  const lat = opts.lat ?? POSADAS_DEF.lat;
  const lon = opts.lon ?? POSADAS_DEF.lon;
  const tz = opts.tzOffsetHours ?? POSADAS_DEF.tzOffsetHours;
  const azPlusY = opts.azPlusYDeg ?? POSADAS_DEF.azPlusYDeg;

  const doy = dayOfYear(year, month, day);
  // Ángulo fraccional del año (radianes)
  const gamma = (2 * Math.PI / 365) * (doy - 1 + (hourLocal - 12) / 24);

  // Ecuación del tiempo (minutos)
  const eqTime = 229.18 * (
    0.000075
    + 0.001868 * Math.cos(gamma)
    - 0.032077 * Math.sin(gamma)
    - 0.014615 * Math.cos(2 * gamma)
    - 0.040849 * Math.sin(2 * gamma)
  );

  // Declinación solar (radianes)
  const decl = 0.006918
    - 0.399912 * Math.cos(gamma)
    + 0.070257 * Math.sin(gamma)
    - 0.006758 * Math.cos(2 * gamma)
    + 0.000907 * Math.sin(2 * gamma)
    - 0.002697 * Math.cos(3 * gamma)
    + 0.001480 * Math.sin(3 * gamma);

  const timeOffset = eqTime + 4 * lon - 60 * tz;
  const tst = ((hourLocal * 60 + timeOffset) % 1440 + 1440) % 1440; // Tiempo solar verdadero (min)
  const haDeg = tst / 4 - 180;
  const ha = haDeg * DEG;
  const latR = lat * DEG;

  const cosZenith = Math.max(-1, Math.min(1,
    Math.sin(latR) * Math.sin(decl) + Math.cos(latR) * Math.cos(decl) * Math.cos(ha)
  ));
  const zenith = Math.acos(cosZenith);
  const elevDeg = 90 - zenith * RAD;

  // Azimut geográfico (0°=N, 90°=E, 180°=S, 270°=O)
  let azDeg = 0;
  const sinZ = Math.sin(zenith);
  if (sinZ > 1e-6) {
    const cosAz = Math.max(-1, Math.min(1,
      (Math.sin(decl) - Math.sin(latR) * cosZenith) / (Math.cos(latR) * sinZ)
    ));
    azDeg = Math.acos(cosAz) * RAD;
    if (haDeg > 0) azDeg = 360 - azDeg;
  } else {
    azDeg = decl >= latR ? 0 : 180;
  }
  azDeg = ((azDeg % 360) + 360) % 360;

  // Conversión al sistema local glTF de Torre Edmón:
  // +Y canon (azPlusY) -> -Z glTF; +X canon (azPlusY + 90°) -> +X glTF; +Z canon (arriba) -> +Y glTF
  const rel = (azDeg - azPlusY) * DEG;
  const elClamp = Math.max(4, elevDeg) * DEG; // evita sombras rasantes degeneradas en el horizonte
  const cosEl = Math.cos(elClamp);
  const xLocal = Math.sin(rel) * cosEl;
  const yLocal = Math.cos(rel) * cosEl;
  const dir = new THREE.Vector3(xLocal, Math.sin(elClamp), -yLocal).normalize();

  // Luz de relleno contraria al sol a 25° de elevación
  const relOpp = rel + Math.PI;
  const fillEl = 25 * DEG;
  const fillDir = new THREE.Vector3(
    Math.sin(relOpp) * Math.cos(fillEl),
    Math.sin(fillEl),
    -Math.cos(relOpp) * Math.cos(fillEl)
  ).normalize();

  return {
    azDeg: +azDeg.toFixed(2),
    elevDeg: +elevDeg.toFixed(2),
    hourLocal,
    declDeg: +(decl * RAD).toFixed(2),
    eqTimeMin: +eqTime.toFixed(2),
    dir,
    fillDir,
  };
}

/** Calcula hora local aproximada de ocaso y mediodía solar para una fecha dada en Posadas. */
export function horasClaveDia({ year = 2026, month = 12, day = 21, lat = POSADAS_DEF.lat, lon = POSADAS_DEF.lon, tzOffsetHours = POSADAS_DEF.tzOffsetHours } = {}) {
  const doy = dayOfYear(year, month, day);
  const gamma = (2 * Math.PI / 365) * (doy - 1);
  const eqTime = 229.18 * (0.000075 + 0.001868 * Math.cos(gamma) - 0.032077 * Math.sin(gamma) - 0.014615 * Math.cos(2 * gamma) - 0.040849 * Math.sin(2 * gamma));
  const decl = 0.006918 - 0.399912 * Math.cos(gamma) + 0.070257 * Math.sin(gamma) - 0.006758 * Math.cos(2 * gamma) + 0.000907 * Math.sin(2 * gamma);
  const latR = lat * DEG;
  const cosHa = Math.max(-0.99, Math.min(0.99, (Math.cos(90.833 * DEG) / (Math.cos(latR) * Math.cos(decl))) - Math.tan(latR) * Math.tan(decl)));
  const haDeg = Math.acos(cosHa) * RAD;
  const mediodiaSolarMin = 720 - 4 * lon - eqTime + 60 * tzOffsetHours;
  const amanecerMin = mediodiaSolarMin - 4 * haDeg;
  const ocasoMin = mediodiaSolarMin + 4 * haDeg;
  return {
    amanecerH: +(amanecerMin / 60).toFixed(2),
    mediodiaH: +(mediodiaSolarMin / 60).toFixed(2),
    ocasoH: +(ocasoMin / 60).toFixed(2),
    atardecerGoldenH: +((ocasoMin - 50) / 60).toFixed(2),
  };
}

/** Devuelve parámetros completos de iluminación, cielo y niebla interpolados según elevación solar real. */
export function atmosferaPorSol(sol) {
  const el = sol.elevDeg;
  // Factor golden hour (0 = mediodía alto, 1 = sol bajo < 18°)
  const tLow = Math.max(0, Math.min(1, 1 - (el - 6) / 28));
  const isEvening = sol.azDeg > 180;

  const lerpHex = (a, b, t) => new THREE.Color(a).lerp(new THREE.Color(b), t).getHex();
  const sunCol = lerpHex(0xfff5e6, isEvening ? 0xffcb8c : 0xffdfad, tLow);
  const hemiSky = lerpHex(0xedf4fc, isEvening ? 0xf3d8bc : 0xe9eef6, tLow);
  const hemiGround = lerpHex(0x525b4b, 0x4b443c, tLow);
  const fillCol = lerpHex(0xb8d0e8, 0x97b4d6, tLow);
  const top = lerpHex(0x4478b0, isEvening ? 0x355c8c : 0x3d6da2, tLow);
  const horizon = lerpHex(0xdce7f0, isEvening ? 0xecd0b1 : 0xe6e0d6, tLow);
  const bottom = lerpHex(0x9cb0bc, 0x8b99a6, tLow);
  const fogCol = lerpHex(0xd8e5f0, isEvening ? 0xe5d4c0 : 0xe0e3e7, tLow);

  const sunInt = 2.45 + tLow * 0.25;
  const hemiInt = 0.88 - tLow * 0.08;
  const fillInt = 0.54;
  const fogDen = 0.000044 + tLow * 0.000008;

  return {
    ...sol,
    sunCol, sunInt, hemiSky, hemiGround, hemiInt, fillCol, fillInt,
    top, horizon, bottom, fogCol, fogDen,
  };
}

export function formatearHora(h) {
  const totalMin = Math.round(((h % 24) + 24) % 24 * 60);
  const hh = Math.floor(totalMin / 60);
  const mm = totalMin % 60;
  return `${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}`;
}
