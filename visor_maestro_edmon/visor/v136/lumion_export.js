// Exportador directo del visor 3D Torre Edmon hacia Lumion (11 / 12 / 2023 / 2024 / 2025+).
// 100% autocontenido (cero dependencias CDN). Exporta el Scene Graph vivo (incluyendo parches V136-V146,
// marmol negro del Hall PB y carpinteria aluminio natural #C3C7CA) con pivote canonico compartido para
// "Align Positions" en Lumion, materiales semanticos unicos, UVs cubicas 1:1 m donde falten y guia de materiales.
import * as THREE from 'three';

// Pivote fijo compartido entre TODAS las capas (centro en planta de Torre Edmon, PB +-0.00 m).
const PIVOT_GLTF = new THREE.Vector3(14.455, 0.0, -8.65);
const TORRE_BOX_CANON = { x0: -5.5, x1: 41.2, y0: -9.5, y1: 22.0 };

const nextFrame = () => new Promise((r) => setTimeout(r, 0));

// --------------------------------------------------------------------------- diccionario semantico de materiales
const MAT_MAP = {
  M_AluarA40Black:      { pre: 'Metal',    edmon: 'Aluminio_Anodizado',      entorno: 'Carpinteria_Metal',      hint: 'Anodized Aluminum natural #C3C7CA (Candado P0 #2: siempre aluminio satinado claro)' },
  M_ChampagneAlum:      { pre: 'Metal',    edmon: 'Aluminio_Champagne',      entorno: 'Metal_Claro',            hint: 'Anodized Aluminum champagne satinado' },
  M_GymFrame:           { pre: 'Metal',    edmon: 'Aluminio_Gym',            entorno: 'Metal_Marco',            hint: 'Anodized Aluminum satinado' },
  M_GlassRail:          { pre: 'Glass',    edmon: 'Baranda_Vidrio_Perfil',   entorno: 'Vidrio_Baranda',         hint: 'Lumion PureGlass Clear (h=1,11m perfil laminado, Reflectivity 0.85, Transparency 0.90)' },
  M_WindowGlass:        { pre: 'Glass',    edmon: 'Ventanas_Aberturas',      entorno: 'Ventanas_Vecinos',       hint: 'Lumion Architectural Glass (Reflectivity 0.80, ligera tonalidad neutra)' },
  M_SkylineGlass:       { pre: 'Glass',    edmon: 'Vidrio_Piel',             entorno: 'Vidrio_Torres_Contexto', hint: 'Lumion Exterior Reflective Glass' },
  M_GlassFrosted:       { pre: 'Glass',    edmon: 'Vidrio_Esmerilado',       entorno: 'Vidrio_Esmerilado',      hint: 'Lumion Frosted Glass (Roughness 0.35)' },
  M_GymMirror:          { pre: 'Glass',    edmon: 'Espejo_Gym',              entorno: 'Espejo',                 hint: 'Lumion Mirror / Metal Chromium 100% reflectivo' },
  M_PoolWater:          { pre: 'Water',    edmon: 'Pileta_Terraza_P14',      entorno: 'Piletas_Contexto',       hint: 'Lumion Pool Water (agua turquesa clara, oleaje suave)' },
  M_RiverParana:        { pre: 'Water',    edmon: 'Agua_Rio',                entorno: 'Rio_Parana',             hint: 'Lumion River Water (tono pardo-verdoso/bronce reflectivo al atardecer)' },
  M_MarmolNegroHall:    { pre: 'Stone',    edmon: 'Marmol_Negro_Hall_PB',    entorno: 'Piedra_Oscura',          hint: 'Marmol negro brillante veteado (Candado P0 #3b, conservar textura PNG, Gloss 0.92)' },
  M_HallMarmol:         { pre: 'Stone',    edmon: 'Piso_Marmol_Hall_PB',     entorno: 'Solado_Piedra',          hint: 'Porcelanato / marmol pulido claro en damero (conservar textura PNG, Gloss 0.78)' },
  M_ConcreteHA:         { pre: 'Concrete', edmon: 'Hormigon_Armado',         entorno: 'Hormigon_Contexto',      hint: 'Lumion Architectural Concrete (hormigon visto)' },
  M_AnfiConcrete:       { pre: 'Concrete', edmon: 'Hormigon_Gradas',         entorno: 'Anfiteatro_Hormigon',    hint: 'Hormigon cepillado exterior gris medio' },
  M_AnfiStageFloor:     { pre: 'Concrete', edmon: 'Escenario_Piso',          entorno: 'Anfiteatro_Escenario',   hint: 'Hormigon alisado oscuro de escenario' },
  M_IvoryPlaster:       { pre: 'Plaster',  edmon: 'Revoque_Fachada_Marfil',  entorno: 'Revoque_Vecinos',        hint: 'Lumion Plaster / Stucco marfil fino' },
  M_InteriorWall:       { pre: 'Plaster',  edmon: 'Pared_Interior_Yeso',     entorno: 'Muro_Yeso',              hint: 'Yeso interior mate blanco calido' },
  M_PorticoSand:        { pre: 'Stone',    edmon: 'Portico_Arena',           entorno: 'Piedra_Arena_Contexto',  hint: 'Revestimiento petreo / revoque arena calido' },
  M_CeramicWhite:       { pre: 'Ceramic',  edmon: 'Ceramico_Blanco',         entorno: 'Demarcacion_Blanca',     hint: 'Ceramico satinado blanco / pintura vial blanca' },
  M_WoodDoor:           { pre: 'Wood',     edmon: 'Puertas_Madera',          entorno: 'Madera_Exterior',        hint: 'Madera roble/petiribi satinada' },
  M_WalnutWood:         { pre: 'Wood',     edmon: 'Cabina_Nogal',            entorno: 'Madera_Oscura',          hint: 'Nogal lustrada para cabinas de ascensor A y B' },
  M_PlacardWood:        { pre: 'Wood',     edmon: 'Placards_Carpinteria',    entorno: 'Bancas_Madera',          hint: 'Madera melamina/roble claro' },
  M_OakCeiling:         { pre: 'Wood',     edmon: 'Cielorraso_Roble',        entorno: 'Madera_Cielorraso',      hint: 'Listones de roble natural' },
  M_SteelAppliance:     { pre: 'Metal',    edmon: 'Acero_Electrodomesticos', entorno: 'Acero_Contexto',         hint: 'Brushed Stainless Steel' },
  M_BrushedSteel:       { pre: 'Metal',    edmon: 'Acero_Cepillado_Asc',     entorno: 'Acero_Cepillado',        hint: 'Brushed Stainless Steel (cabina servicio y marcos)' },
  M_SteelRail:          { pre: 'Metal',    edmon: 'Barandas_Metalicas_Serv', entorno: 'Barandas_Postes_Cost',   hint: 'Acero pintado gris claro / postes costanera' },
  M_MetalMesh:          { pre: 'Metal',    edmon: 'Reja_Portones_Cochera',   entorno: 'Malla_Metalica',         hint: 'Reja metalica oscura semiabierta' },
  M_AnfiBlackSteel:     { pre: 'Metal',    edmon: 'Estructura_Acero_Osc',    entorno: 'Anfiteatro_Acero',       hint: 'Acero estructural negro mate' },
  M_GoldBrass:          { pre: 'Metal',    edmon: 'Bronce_Detalles',         entorno: 'Bronce_Parroquia',       hint: 'Polished Brass' },
  M_FabricSofa:         { pre: 'Fabric',   edmon: 'Tapizado_Sofas',          entorno: 'Tela_Contexto',          hint: 'Lumion Linen / Cotton Fabric neutro' },
  M_FurnitureCream:     { pre: 'Fabric',   edmon: 'Mobiliario_Crema',        entorno: 'Mobiliario_Claro',       hint: 'Laca / tapizado crema' },
  M_BarrancaGrass:      { pre: 'Grass',    edmon: 'Cesped_Terraza_P1',       entorno: 'Cesped_Barranca',        hint: 'Lumion 3D Grass / Landscape Grass' },
  M_TreeFoliage:        { pre: 'Foliage',  edmon: 'Follaje_Torre',           entorno: 'Arboles_Copa_Oscura',    hint: 'Reemplazar o aplicar Lumion Foliage / arboles nativos (lapacho, tipa, pindo)' },
  M_TreeFoliageLight:   { pre: 'Foliage',  edmon: 'Follaje_Claro_Torre',     entorno: 'Arboles_Copa_Clara',     hint: 'Aplicar Lumion Foliage / copas claras' },
  M_TreeTrunk:          { pre: 'Wood',     edmon: 'Troncos_Torre',           entorno: 'Arboles_Troncos',        hint: 'Lumion Tree Bark' },
  M_Fern:               { pre: 'Foliage',  edmon: 'Jardin_Vertical_Helechos',entorno: 'Helechos_Barranca',      hint: 'Lumion Foliage (muro verde medianero Sur)' },
  M_LeafBig:            { pre: 'Foliage',  edmon: 'Jardin_Vertical_Hojas_A', entorno: 'Hojas_Subtropicales_A',  hint: 'Lumion Foliage hojas grandes' },
  M_LeafBig2:           { pre: 'Foliage',  edmon: 'Jardin_Vertical_Hojas_B', entorno: 'Hojas_Subtropicales_B',  hint: 'Lumion Foliage hojas claras' },
  M_RoadAsphalt:        { pre: 'Asphalt',  edmon: 'Asfalto_Acceso',          entorno: 'Calzada_Asfalto',        hint: 'Lumion Aged Asphalt (calzada oscura #343A44)' },
  M_PromenadeStone:     { pre: 'Stone',    edmon: 'Vereda_Piedra',           entorno: 'Paseo_Costanera',        hint: 'En Costanera Franja 6 aplicar baldosa roja terracota #A8483B con guardas crema' },
  M_BikePathRed:        { pre: 'Asphalt',  edmon: 'Bicisenda',               entorno: 'Bicisenda_Costanera',    hint: 'Acrilico deportivo verde #3B6E4C segun canon Costanera' },
  M_CostaneraMedian:    { pre: 'Grass',    edmon: 'Cantero_Acceso',          entorno: 'Cantero_Central_Cost',   hint: 'Cesped de cantero central + Palmeras Pindo en Lumion' },
  M_BasaltStone:        { pre: 'Stone',    edmon: 'Piedra_Basalto',          entorno: 'Escollera_Basalto',      hint: 'Piedra mora / basalto misionero oscuro #2C2E33' },
  M_BasaltTalud:        { pre: 'Stone',    edmon: 'Talud_Basalto',           entorno: 'Talud_Costanera',        hint: 'Escollera de basalto o bloques articulados ocre' },
  M_LinderoBrick:       { pre: 'Brick',    edmon: 'Ladrillo_Visto',          entorno: 'Ladrillo_Lindero_Muros', hint: 'Ladrillo visto misionero / piedra mora segun sector' },
  M_Neighbor:           { pre: 'Plaster',  edmon: 'Volumen_Adyacente',       entorno: 'Edificios_Barrios',      hint: 'Revoque urbano neutro para contexto Villa Sarita / Aguacates' },
  M_SanRoqueGreenRoof:  { pre: 'Metal',    edmon: 'Chapa_Verde',             entorno: 'Parroquia_Techo_Verde',  hint: 'Chapa acanalada verde oscuro Parroquia San Roque' },
  M_TerracottaTile:     { pre: 'Roof',     edmon: 'Teja_Terracota',          entorno: 'Techos_Teja_Barrio',     hint: 'Teja colonial/francesa terracota' },
  M_FireRed:            { pre: 'Paint',    edmon: 'Matafuegos_Rojo',         entorno: 'Detalle_Rojo',           hint: 'Pintura esmalte rojo seguridad' },
  M_GrillHearth:        { pre: 'Brick',    edmon: 'Parrilla_Refractario',    entorno: 'Refractario',            hint: 'Ladrillo refractario interior parrilla' },
  M_OvenGlass:          { pre: 'Glass',    edmon: 'Vidrio_Horno_Anafe',      entorno: 'Vidrio_Oscuro',          hint: 'Vidrio templado negro brillante' },
  M_ParkLampWarm:       { pre: 'Emissive', edmon: 'Luminaria_Calida',        entorno: 'Farolas_Parque_3000K',   hint: 'Material emisivo calido 3000K para Golden/Blue Hour' },
  M_ParaguayShore:      { pre: 'Grass',    edmon: 'Costa_Horizonte',         entorno: 'Costa_Encarnacion',      hint: 'Terreno verde lejano Encarnacion' },
  M_BeachSand:          { pre: 'Sand',     edmon: 'Arena_Detalle',           entorno: 'Playa_San_Jose_Arena',   hint: 'Arena clara Playa San Jose / Isla del Medio' },
};

// --------------------------------------------------------------------------- utilidades binarias, color y hashing
const sanitizeId = (s) => String(s || 'Material').replace(/[^a-zA-Z0-9_]/g, '_').replace(/_+/g, '_').replace(/^_|_$/g, '').slice(0, 64) || 'Material';
const xmlEsc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const fmt = (n) => {
  if (!Number.isFinite(n)) return '0';
  const v = Math.round(n * 10000) / 10000;
  return v === 0 ? '0' : String(v);
};
const linToSrgb = (c) => (c <= 0.0031308 ? c * 12.92 : 1.055 * Math.pow(Math.max(0, c), 1 / 2.4) - 0.055);
const srgbHex = (cLin) => {
  const ch = (v) => Math.max(0, Math.min(255, Math.round(linToSrgb(v) * 255))).toString(16).padStart(2, '0');
  return `#${ch(cLin[0])}${ch(cLin[1])}${ch(cLin[2])}`;
};

function fnv1a(bytes) {
  let h = 0x811c9dc5;
  for (let i = 0; i < bytes.length; i++) { h ^= bytes[i]; h = Math.imul(h, 0x01000193); }
  return (h >>> 0).toString(16).padStart(8, '0');
}

// CRC32 + ZIP Store (sin compresion, 0 dependencias externas, compatible con Windows/macOS/Lumion)
const CRC_TAB = (() => {
  const t = new Uint32Array(256);
  for (let i = 0; i < 256; i++) {
    let c = i;
    for (let k = 0; k < 8; k++) c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
    t[i] = c >>> 0;
  }
  return t;
})();
function crc32(bytes) {
  let c = 0xffffffff;
  for (let i = 0; i < bytes.length; i++) c = CRC_TAB[(c ^ bytes[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}
function buildZipStore(entries) {
  const enc = new TextEncoder();
  const localParts = [];
  const centralParts = [];
  let offset = 0;
  const now = new Date();
  const dosTime = ((now.getHours() & 31) << 11) | ((now.getMinutes() & 63) << 5) | ((now.getSeconds() >> 1) & 31);
  const dosDate = (((Math.max(1980, now.getFullYear()) - 1980) & 127) << 9) | (((now.getMonth() + 1) & 15) << 5) | (now.getDate() & 31);

  for (const e of entries) {
    const nameB = enc.encode(e.name);
    const dataB = e.data instanceof Uint8Array ? e.data : new Uint8Array(e.data);
    const crc = crc32(dataB);
    const lh = new ArrayBuffer(30);
    const lv = new DataView(lh);
    lv.setUint32(0, 0x04034b50, true);
    lv.setUint16(4, 20, true);
    lv.setUint16(6, 0x0800, true); // UTF-8 filename flag
    lv.setUint16(8, 0, true);      // STORE
    lv.setUint16(10, dosTime, true);
    lv.setUint16(12, dosDate, true);
    lv.setUint32(14, crc, true);
    lv.setUint32(18, dataB.length, true);
    lv.setUint32(22, dataB.length, true);
    lv.setUint16(26, nameB.length, true);
    lv.setUint16(28, 0, true);
    localParts.push(new Uint8Array(lh), nameB, dataB);

    const ch = new ArrayBuffer(46);
    const cv = new DataView(ch);
    cv.setUint32(0, 0x02014b50, true);
    cv.setUint16(4, 20, true);
    cv.setUint16(6, 20, true);
    cv.setUint16(8, 0x0800, true);
    cv.setUint16(10, 0, true);
    cv.setUint16(12, dosTime, true);
    cv.setUint16(14, dosDate, true);
    cv.setUint32(16, crc, true);
    cv.setUint32(20, dataB.length, true);
    cv.setUint32(24, dataB.length, true);
    cv.setUint16(28, nameB.length, true);
    cv.setUint16(30, 0, true);
    cv.setUint16(32, 0, true);
    cv.setUint16(34, 0, true);
    cv.setUint16(36, 0, true);
    cv.setUint32(38, 0, true);
    cv.setUint32(42, offset, true);
    centralParts.push(new Uint8Array(ch), nameB);
    offset += 30 + nameB.length + dataB.length;
  }
  const cdSize = centralParts.reduce((s, p) => s + p.length, 0);
  const eocd = new ArrayBuffer(22);
  const ev = new DataView(eocd);
  ev.setUint32(0, 0x06054b50, true);
  ev.setUint16(4, 0, true);
  ev.setUint16(6, 0, true);
  ev.setUint16(8, entries.length, true);
  ev.setUint16(10, entries.length, true);
  ev.setUint32(12, cdSize, true);
  ev.setUint32(16, offset, true);
  ev.setUint16(20, 0, true);
  return new Blob([...localParts, ...centralParts, new Uint8Array(eocd)], { type: 'application/zip' });
}

// --------------------------------------------------------------------------- extraccion sincrona de texturas a PNG + atlas cocheras
function canvasToPngBytesSync(cv) {
  const dataUrl = cv.toDataURL('image/png');
  const comma = dataUrl.indexOf(',');
  if (comma < 0) return null;
  const bin = atob(dataUrl.slice(comma + 1));
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return bytes;
}

function textureToPngSync(tex, maxDim = 1024) {
  const img = tex && tex.image;
  if (!img) return null;
  const sw = img.naturalWidth || img.videoWidth || img.width || 0;
  const sh = img.naturalHeight || img.videoHeight || img.height || 0;
  if (!sw || !sh) return null;
  const scale = Math.min(1, maxDim / Math.max(sw, sh));
  const w = Math.max(1, Math.round(sw * scale));
  const h = Math.max(1, Math.round(sh * scale));
  const cv = document.createElement('canvas');
  cv.width = w; cv.height = h;
  const ctx = cv.getContext('2d');
  ctx.drawImage(img, 0, 0, w, h);
  const bytes = canvasToPngBytesSync(cv);
  if (!bytes) return null;
  return { bytes, width: w, height: h, hash: fnv1a(bytes) };
}

function buildCocherasAtlas(decalEntries) {
  // Empaqueta hasta 64 etiquetas 128x64 en un unico atlas PNG 1024x512 (8x8 celdas)
  const cols = 8, rows = Math.max(1, Math.ceil(decalEntries.length / cols));
  const cw = 128, ch = 64;
  const cv = document.createElement('canvas');
  cv.width = cols * cw;
  cv.height = rows * ch;
  const ctx = cv.getContext('2d');
  ctx.clearRect(0, 0, cv.width, cv.height);
  const rects = new Map();
  decalEntries.forEach((entry, idx) => {
    const col = idx % cols, row = Math.floor(idx / cols);
    if (entry.image) ctx.drawImage(entry.image, col * cw, row * ch, cw, ch);
    rects.set(entry.mesh, {
      u0: col / cols, u1: (col + 1) / cols,
      // v en coordenadas Three.js flipY=true (0 abajo, 1 arriba)
      v0: 1 - (row + 1) / rows, v1: 1 - row / rows,
    });
  });
  return { canvas: cv, rects };
}

// --------------------------------------------------------------------------- clipping Sutherland-Hodgman en eje Y (Piso Actual)
function lerpVert(a, b, t) {
  const nx = a[3] + (b[3] - a[3]) * t, ny = a[4] + (b[4] - a[4]) * t, nz = a[5] + (b[5] - a[5]) * t;
  const nl = Math.hypot(nx, ny, nz) || 1;
  return [
    a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t,
    nx / nl, ny / nl, nz / nl,
    a[6] + (b[6] - a[6]) * t, a[7] + (b[7] - a[7]) * t,
  ];
}
function clipPolyPlaneY(poly, yVal, keepBelow) {
  const out = [];
  const n = poly.length;
  for (let i = 0; i < n; i++) {
    const a = poly[i], b = poly[(i + 1) % n];
    const da = keepBelow ? (yVal - a[1]) : (a[1] - yVal);
    const db = keepBelow ? (yVal - b[1]) : (b[1] - yVal);
    if (da >= -1e-6) out.push(a);
    if ((da >= 0) !== (db >= 0)) {
      const denom = da - db;
      if (Math.abs(denom) > 1e-9) out.push(lerpVert(a, b, da / denom));
    }
  }
  return out;
}
function clipTriY(v0, v1, v2, yMin, yMax) {
  let poly = [v0, v1, v2];
  poly = clipPolyPlaneY(poly, yMin, false);
  if (poly.length < 3) return [];
  poly = clipPolyPlaneY(poly, yMax, true);
  if (poly.length < 3) return [];
  const tris = [];
  for (let k = 1; k < poly.length - 1; k++) tris.push([poly[0], poly[k], poly[k + 1]]);
  return tris;
}

// --------------------------------------------------------------------------- clasificacion de escena, dominio y materiales
function topRootOf(obj, scene) {
  let cur = obj;
  while (cur && cur.parent && cur.parent !== scene) cur = cur.parent;
  return cur;
}

function isExcludedObject(obj, topRoot) {
  if (!obj.isMesh || !obj.geometry || !obj.material) return true;
  // Ignorar helpers, skybox, pines QA, lineas de recorrido
  if (obj.isSprite || obj.isLine || obj.isPoints) return true;
  if (obj.userData && (obj.userData.pinNumber !== undefined || obj.userData.noClip === true)) return true;
  if (topRoot && topRoot.userData && topRoot.userData.noClip === true) return true;
  if (topRoot && (topRoot.name === 'Recorrido_trazado' || topRoot.name === '__marca')) return true;
  if (obj.name === '__marca') return true;
  if (obj.material.isShaderMaterial) return true;
  if (obj.geometry.type === 'SphereGeometry' && obj.geometry.parameters && obj.geometry.parameters.radius > 5000) return true;
  // Verificar visibilidad de toda la cadena ancestral (excepto entorno que puede estar oculto por Casa de Muneca)
  let cur = obj;
  while (cur && cur.parent) {
    if (cur.visible === false) return true;
    cur = cur.parent;
  }
  // Verificar pinGroup (contiene hijos con userData.pinNumber)
  if (topRoot && topRoot.children && topRoot.children.some((c) => c.userData && c.userData.pinNumber !== undefined)) return true;
  return false;
}

function isMeshInTorreBox(mesh) {
  mesh.geometry.computeBoundingBox();
  const bb = mesh.geometry.boundingBox;
  if (!bb) return true;
  const wb = bb.clone().applyMatrix4(mesh.matrixWorld);
  const cx = (wb.min.x + wb.max.x) * 0.5;
  const cy = -(wb.min.z + wb.max.z) * 0.5; // Y canon
  return cx >= TORRE_BOX_CANON.x0 && cx <= TORRE_BOX_CANON.x1 && cy >= TORRE_BOX_CANON.y0 && cy <= TORRE_BOX_CANON.y1;
}

function classifyMeshDomain(mesh, topRoot, ctx) {
  if (topRoot === ctx.entorno) return 'ENTORNO';
  if (topRoot === ctx.torre || topRoot === ctx.asc || topRoot === ctx.parches?.grupo || topRoot === ctx.relleno) return 'EDMON';
  const rn = topRoot ? topRoot.name : '';
  if (rn === 'Hall_V137' || rn === 'Marmol_Hall_V144' || rn === 'Amoblado_P1_V144' || rn === 'Ascensores_extras_V136' || rn === 'Cocheras_V145') return 'EDMON';
  if (rn === 'Entorno_V145' || rn === 'Pines_V139' || rn === 'Pines_V146') {
    if (mesh.material && mesh.material.name === 'M_BarrancaGrass' && rn === 'Pines_V146') return 'ENTORNO';
    return isMeshInTorreBox(mesh) ? 'EDMON' : 'ENTORNO';
  }
  return isMeshInTorreBox(mesh) ? 'EDMON' : 'ENTORNO';
}

function isCocheraCarMesh(mesh, topRoot) {
  if (!topRoot || topRoot.name !== 'Cocheras_V145') return false;
  return !(mesh.geometry && mesh.geometry.type === 'PlaneGeometry' && mesh.material && mesh.material.map);
}
function isCocheraDecalMesh(mesh, topRoot) {
  if (!topRoot || topRoot.name !== 'Cocheras_V145') return false;
  return !!(mesh.geometry && mesh.geometry.type === 'PlaneGeometry' && mesh.material && mesh.material.map);
}

function classifyAnonymousMaterial(mat, mesh, topRoot, domain) {
  const rn = topRoot ? topRoot.name : '';
  const col = mat.color ? [mat.color.r, mat.color.g, mat.color.b] : [0.8, 0.8, 0.8];
  const hex = srgbHex(col).toLowerCase();
  const luma = 0.2126 * col[0] + 0.7152 * col[1] + 0.0722 * col[2];
  const hasEmissive = mat.emissive && (mat.emissive.r + mat.emissive.g + mat.emissive.b) > 0.15 && (mat.emissiveIntensity ?? 1) > 0.1;

  // Autos de Cocheras_V145: colapsar ~234 materiales en 6 slots limpios
  if (rn === 'Cocheras_V145') {
    if (mat.map && mat.transparent) return { pre: 'Decal', slug: 'Cocheras_Numeracion', hint: 'Numeracion de modulos SS/PB/EP (atlas PNG transparente)' };
    if (hasEmissive) return { pre: 'Emissive', slug: 'Autos_Luces', hint: 'Luces faros/pilotos vehiculos' };
    if ((mat.roughness ?? 1) < 0.15) return { pre: 'Glass', slug: 'Autos_Vidrios', hint: 'Vidrio polarizado oscuro vehiculos' };
    if ((mat.metalness ?? 0) > 0.72) return { pre: 'Metal', slug: 'Autos_Llantas', hint: 'Aluminio llantas vehiculos' };
    if ((mat.roughness ?? 0) > 0.82 && luma < 0.05) return { pre: 'Rubber', slug: 'Autos_Neumaticos', hint: 'Caucho negro neumaticos' };
    return luma > 0.22
      ? { pre: 'Paint', slug: 'Autos_Carroceria_Claro', hint: 'Pintura automotriz tonos claros (o reemplazar vehiculos con biblioteca Lumion)' }
      : { pre: 'Paint', slug: 'Autos_Carroceria_Oscuro', hint: 'Pintura automotriz tonos oscuros (o reemplazar vehiculos con biblioteca Lumion)' };
  }

  // Hall_V137
  if (rn === 'Hall_V137') {
    if (hasEmissive) return { pre: 'Emissive', slug: 'Hall_Tiras_LED', hint: 'Emisivo calido LED 3000K' };
    if (mat.map) {
      const w = mat.map.image?.width || 0, h = mat.map.image?.height || 0;
      if (w === 1024 && h === 1024) return { pre: 'Stone', slug: 'Piso_Marmol_Hall_PB', hint: 'Marmol/porcelanato claro en damero' };
      if (w === 512 && h === 256) return { pre: 'Wood', slug: 'Hall_Listones_Roble', hint: 'Madera roble natural en listones' };
      if (w === 256 && h === 256) return { pre: 'Fabric', slug: 'Hall_Alfombra', hint: 'Alfombra tejida de recepcion' };
      return { pre: 'Paint', slug: 'Hall_Cuadro_Arte', hint: 'Cuadro artistico decorativo (conservar PNG)' };
    }
    if ((mat.metalness ?? 0) > 0.65 && col[0] > col[2] * 1.15) return { pre: 'Metal', slug: 'Hall_Bronce', hint: 'Bronce cepillado' };
    if (col[1] > col[0] * 1.15 && col[1] > col[2] * 1.15) return { pre: 'Foliage', slug: 'Hall_Plantas_Hojas', hint: 'Follaje de interior en maceteros' };
    if (luma < 0.08) return { pre: 'Metal', slug: 'Hall_Cuadro_Bastidor', hint: 'Hierro oscuro satinado (bastidor de cuadros y mobiliario)' };
    return { pre: 'Wood', slug: 'Hall_Mobiliario', hint: 'Mobiliario / maceteros Hall PB' };
  }

  // Amoblado_P1_V144
  if (rn === 'Amoblado_P1_V144') {
    if (col[1] > col[0] * 1.15 && col[1] > col[2] * 1.15) return { pre: 'Foliage', slug: 'P1_Plantas', hint: 'Vegetacion macetas 2do Piso' };
    if ((mat.metalness ?? 0) > 0.55) return { pre: 'Metal', slug: 'P1_Acero_Metal', hint: 'Acero inoxidable / griferias P1' };
    if (luma > 0.78 && (mat.roughness ?? 1) < 0.4) return { pre: 'Ceramic', slug: 'P1_Sanitarios_Mesadas', hint: 'Porcelana sanitaria / mesadas P1' };
    if (col[0] > col[2] * 1.25 && luma > 0.08 && luma < 0.45) return { pre: 'Wood', slug: 'P1_Madera_Muebles', hint: 'Madera muebles 2do Piso' };
    if (luma < 0.08) return { pre: 'Paint', slug: 'P1_Detalles_Oscuros', hint: 'TV / herrajes oscuros P1' };
    return { pre: 'Fabric', slug: 'P1_Tapizados_Camas', hint: 'Telas de sofas y camas 2do Piso' };
  }

  // Entorno_V145
  if (rn === 'Entorno_V145') {
    if (mat.map) return { pre: 'Stone', slug: 'Escalera_Costanera_Gris', hint: 'Peldaños piedra/hormigon gris oscuro' };
    if ((mat.metalness ?? 0) > 0.65) return { pre: 'Metal', slug: 'Baranda_Aluminio_Frente', hint: 'Aluminio anodizado #C3C7CA baranda acceso frente' };
    if (col[1] > col[0] * 1.1 && col[1] > col[2] * 1.1) return { pre: 'Foliage', slug: 'Vegetacion_Barranca', hint: 'Reemplazar o aplicar Lumion Foliage en barranca' };
    if (col[0] > col[2] * 1.35 && luma > 0.08 && luma < 0.25) return { pre: 'Wood', slug: 'Pasamanos_Madera_Barranca', hint: 'Pasamanos de madera tratada exterior' };
    if (luma > 0.35) return { pre: 'Stone', slug: 'Muro_Acceso_Frente', hint: 'Revestimiento arena muro escalera frente' };
    return { pre: 'Soil', slug: 'Tierra_Talud_Barranca', hint: 'Tierra / talud barranca (en Posadas tierra colorada lateritica)' };
  }

  // Pines_V139 y Pines_V146
  if (rn === 'Pines_V139' || rn === 'Pines_V146') {
    if (hasEmissive && luma > 0.7) return { pre: 'Emissive', slug: rn === 'Pines_V146' ? 'SS_Luminarias_LED' : 'LED_Cornisas_Hall', hint: 'Tira LED emisiva (activar Glow en Lumion)' };
    if (hasEmissive) return { pre: 'Emissive', slug: 'Portero_Pantalla', hint: 'Pantalla emisiva portero visor' };
    if (mat.map) {
      const w = mat.map.image?.width || 0, h = mat.map.image?.height || 0;
      if (w === 512 && h === 300) return { pre: 'Paint', slug: 'Hall_Cuadro_Principal', hint: 'Cuadro principal Hall PB (conservar PNG)' };
      if (w === 256 && h === 256 && col[1] >= col[0] && luma < 0.85) return { pre: 'Grass', slug: domain === 'EDMON' ? 'Cesped_PB_P1' : 'Cesped_Paseo_Rocha', hint: 'Lumion 3D Grass' };
      if (w === 256 && h === 256) return { pre: 'Concrete', slug: 'SS_Piso_Hormigon', hint: 'Hormigon alisado con juntas Subsuelo (conservar PNG)' };
      if (w === 512) return { pre: 'Sign', slug: 'Carteleria_SS_PB', hint: 'Carteleria grafica SS/PB (conservar PNG)' };
    }
    if (hex === '#6b4630') return { pre: 'Plaster', slug: 'Fachada_Columnas_Parrilla_Marron', hint: 'Revoque marron columnas parrilla balcones' };
    if (hex === '#b48f66') return { pre: 'Plaster', slug: 'Fachada_Pared_Central_MarronClaro', hint: 'Revoque marron claro espina central fachada' };
    if (hex === '#a8916f') return { pre: 'Concrete', slug: 'Balcon_Canto_BeigeOscuro', hint: 'Canto de losa balcones beige oscuro' };
    if (hex === '#16181c') return { pre: 'Paint', slug: 'SS_Techo_Paredes_Negro', hint: 'Pintura negra mate techo y paredes Subsuelo' };
    if (hex === '#f1f1ee') return { pre: 'Paint', slug: 'SS_Columnas_Blanco', hint: 'Columnas pintadas blanco satinado Subsuelo' };
    if (hex === '#e3b505') return { pre: 'Paint', slug: 'SS_Banda_Seguridad_Amarilla', hint: 'Franja vial amarilla columnas Subsuelo' };
    if (hex === '#f4efe2') return { pre: 'Paint', slug: 'SS_Flechas_Circulacion', hint: 'Pintura vial flechas piso Subsuelo' };
    if (hex === '#c3c7ca') return { pre: 'Metal', slug: 'Aluminio_Anodizado', hint: 'Aluminio anodizado natural #C3C7CA' };
    if (hex === '#c9a66b') return { pre: 'Metal', slug: 'Bronce_Iluminacion', hint: 'Bronce cepillado' };
    if (hex === '#2f343a' || hex === '#5d646c') return { pre: 'Metal', slug: 'PB_Baulera_Acero', hint: 'Chapa de acero gris baulera de servicio PB' };
    if ((mat.metalness ?? 0) > 0.55) return { pre: 'Metal', slug: 'Herrajes_Postes_Metal', hint: 'Metal pintado satinado' };
    if (col[0] > col[2] * 1.25 && luma > 0.1 && luma < 0.35) return { pre: 'Wood', slug: 'Camastros_Madera_P14', hint: 'Madera deck / camastros Terraza P14' };
    if (luma > 0.65) return { pre: 'Fabric', slug: 'Camastros_Colchoneta_P14', hint: 'Tela exterior beige camastros' };
    return { pre: 'Paint', slug: `Detalle_${hex.slice(1)}`, hint: `Material auxiliar (${rn || 'runtime'})` };
  }

  // Ascensores_extras_V136
  if (rn === 'Ascensores_extras_V136') {
    if (mat.map) return { pre: 'Emissive', slug: 'Ascensores_Displays_LED', hint: 'Pantalla LED de piso/clima en ascensores' };
    if (hasEmissive) return { pre: 'Emissive', slug: 'Ascensores_Pulsadores_LED', hint: 'Botonera iluminada de ascensores' };
    if ((mat.metalness ?? 0) > 0.5) return { pre: 'Metal', slug: 'Ascensores_Acero_Marcos', hint: 'Acero inoxidable marcos y hojas ascensores' };
    return { pre: 'Wood', slug: 'Ascensores_Cabina_Detalle', hint: 'Detalle cabina ascensores' };
  }

  // Fallback determinista por huella PBR
  const prefix = (mat.transparent && (mat.opacity ?? 1) < 0.92) ? 'Glass'
    : hasEmissive ? 'Emissive'
    : (mat.metalness ?? 0) > 0.55 ? 'Metal'
    : 'Mat';
  return { pre: prefix, slug: `Auto_${hex.slice(1)}`, hint: `Material sintetizado (${hex})` };
}

function needsDoubleSideDuplication(mat, mesh, topRoot, ctx, forceSafeMode) {
  if (forceSafeMode) return true;
  const mn = (mat && mat.name) || '';
  if (/M_Fern|M_LeafBig|M_MetalMesh/i.test(mn)) return true;
  // Mallas runtime creadas explicitamente con DoubleSide fuera de los GLB base (ej. muroBajo de ext_v146 y hojas de entorno_v145)
  const fromBaseGlb = (topRoot === ctx.torre || topRoot === ctx.entorno || topRoot === ctx.asc);
  if (!fromBaseGlb && mat && mat.side === THREE.DoubleSide) {
    // Excluir planos pegados a pisos/muros (decals, flechas, alfombra) que no deben duplicarse
    if (mesh.geometry && (mesh.geometry.type === 'PlaneGeometry' || mesh.geometry.type === 'ShapeGeometry')) return false;
    return true;
  }
  return false;
}

// --------------------------------------------------------------------------- recoleccion y horneo de buckets
async function collectBuckets({ scene, ctx, opts, onProgress }) {
  const { scope, levelZ, levelSpan, includeCars, autoPrefix, safeDoubleSide, cleanPose } = opts;
  const maxRadius = scope === 'cercano' ? 85 : (scope === 'posadas' || scope === 'entorno_solo') ? 300 : Infinity;
  const clipYMin = scope === 'piso' ? (levelZ - 0.38) : -Infinity;
  const clipYMax = scope === 'piso' ? (levelZ + levelSpan) : Infinity;

  // Pose limpia temporal (puertas cerradas, ascensores en PB) restaurada en try/finally
  const savedState = [];
  const restorePose = () => { for (const fn of savedState) try { fn(); } catch {} };
  if (cleanPose) {
    if (ctx.parches && Array.isArray(ctx.parches.items)) {
      for (const it of ctx.parches.items) {
        if (it.amt !== undefined && it.amt > 1e-4 && typeof it.set === 'function') {
          const prev = it.amt;
          savedState.push(() => it.set(prev));
          it.set(0);
        }
      }
    }
    if (ctx.ascM && ctx.ascM.estado) {
      // No destruimos logica interna; si expone cabinas, las leemos tal cual
    }
  }

  // Asegurar matrices actualizadas (incluyendo entorno aunque Casa de Muneca lo tenga oculto)
  const prevEntVis = ctx.entorno ? ctx.entorno.visible : true;
  if (ctx.entorno && scope !== 'torre' && scope !== 'piso') ctx.entorno.visible = true;
  savedState.push(() => { if (ctx.entorno) ctx.entorno.visible = prevEntVis; });
  scene.updateMatrixWorld(true);

  const buckets = new Map();
  const textures = new Map(); // texKey -> { fileName, bytes, width, height, hash }
  const hashToTexKey = new Map();
  const matCache = new WeakMap(); // THREE.Material -> { texKey, ... }

  // Pre-escanear decals de cocheras para empaquetar en 1 solo Atlas PNG
  const cocheraDecals = [];
  const meshesToProcess = [];

  scene.traverse((obj) => {
    const topRoot = topRootOf(obj, scene);
    if (isExcludedObject(obj, topRoot)) return;
    if (topRoot === ctx.entorno && (scope === 'torre' || scope === 'piso')) return;

    const domain = classifyMeshDomain(obj, topRoot, ctx);
    if (scope === 'torre' && domain !== 'EDMON') return;
    if (scope === 'piso' && domain !== 'EDMON') return;
    if (scope === 'entorno_solo' && domain !== 'ENTORNO') return;
    if (!includeCars && isCocheraCarMesh(obj, topRoot)) return;

    if (isCocheraDecalMesh(obj, topRoot)) {
      cocheraDecals.push({ mesh: obj, image: obj.material.map?.image || null });
    }
    meshesToProcess.push({ obj, topRoot, domain });
  });

  // Construir atlas de decals de cocheras (si hay decals incluidos)
  let decalAtlas = null;
  let decalTexKey = null;
  if (cocheraDecals.length > 0) {
    decalAtlas = buildCocherasAtlas(cocheraDecals);
    const bytes = canvasToPngBytesSync(decalAtlas.canvas);
    if (bytes) {
      const hash = fnv1a(bytes);
      decalTexKey = 'tex_EDMON_Cocheras_Numeracion_Atlas';
      textures.set(decalTexKey, { fileName: `${decalTexKey}.png`, bytes, width: decalAtlas.canvas.width, height: decalAtlas.canvas.height, hash });
      hashToTexKey.set(hash, decalTexKey);
    }
  }

  const getTextureKey = (mat, slug) => {
    if (!mat || !mat.map || !mat.map.image) return null;
    if (matCache.has(mat)) return matCache.get(mat);
    const png = textureToPngSync(mat.map, 1024);
    if (!png) { matCache.set(mat, null); return null; }
    if (hashToTexKey.has(png.hash)) {
      const existing = hashToTexKey.get(png.hash);
      matCache.set(mat, existing);
      return existing;
    }
    const key = `tex_${sanitizeId(slug)}_${png.hash.slice(0, 6)}`;
    textures.set(key, { fileName: `${key}.png`, bytes: png.bytes, width: png.width, height: png.height, hash: png.hash });
    hashToTexKey.set(png.hash, key);
    matCache.set(mat, key);
    return key;
  };

  const resolveBucket = (mat, mesh, topRoot, domain) => {
    const isDecal = isCocheraDecalMesh(mesh, topRoot);
    let pre, slug, hint;
    if (isDecal) {
      pre = 'Decal'; slug = 'Cocheras_Numeracion'; hint = 'Numeracion de modulos a1..c16 (atlas PNG 1024x512)';
    } else if (mat.name && MAT_MAP[mat.name]) {
      const m = MAT_MAP[mat.name];
      pre = m.pre; slug = domain === 'EDMON' ? m.edmon : m.entorno; hint = m.hint;
    } else if (mat.name) {
      const clean = sanitizeId(mat.name.replace(/^M_/, ''));
      pre = /Glass/i.test(clean) ? 'Glass' : /Water/i.test(clean) ? 'Water' : /Metal|Alu|Steel/i.test(clean) ? 'Metal' : /Wood/i.test(clean) ? 'Wood' : /Grass/i.test(clean) ? 'Grass' : 'Mat';
      slug = clean;
      hint = `Material original ${mat.name}`;
    } else {
      const info = classifyAnonymousMaterial(mat, mesh, topRoot, domain);
      pre = info.pre; slug = info.slug; hint = info.hint;
    }

    let texKey = null;
    if (isDecal) {
      texKey = decalTexKey;
    } else if (mat.map) {
      texKey = getTextureKey(mat, `${domain}_${slug}`);
      // Carteles distintos con mismo slug (ej. Carteleria_SS_PB o Hall_Cuadro_Arte) se separan por hash de textura
      if (texKey && /Carteleria|Cuadro|Display|Sign/i.test(slug)) {
        const tObj = textures.get(texKey);
        slug = `${slug}_${tObj.hash.slice(0, 4)}`;
      }
    }

    const baseId = autoPrefix ? `${pre}_${domain}_${slug}` : `${domain}_${slug}`;
    const id = sanitizeId(baseId);

    if (!buckets.has(id)) {
      const c = mat.color ? [mat.color.r, mat.color.g, mat.color.b] : [0.8, 0.8, 0.8];
      const em = mat.emissive ? [
        Math.min(1, mat.emissive.r * (mat.emissiveIntensity ?? 1)),
        Math.min(1, mat.emissive.g * (mat.emissiveIntensity ?? 1)),
        Math.min(1, mat.emissive.b * (mat.emissiveIntensity ?? 1)),
      ] : [0, 0, 0];
      buckets.set(id, {
        id, domain, origName: mat.name || `<runtime:${topRoot?.name || 'anon'}>`,
        colorLinear: c,
        colorSrgb: [linToSrgb(c[0]), linToSrgb(c[1]), linToSrgb(c[2])],
        hex: srgbHex(c),
        opacity: mat.transparent ? (mat.opacity ?? 0.5) : 1.0,
        transparent: !!mat.transparent || (mat.opacity ?? 1) < 0.99 || isDecal,
        roughness: mat.roughness !== undefined ? mat.roughness : 0.75,
        metalness: mat.metalness !== undefined ? mat.metalness : 0.0,
        emissiveLinear: em,
        doubleSided: false,
        textureKey: texKey,
        lumionHint: hint,
        pos: [], nor: [], uv: [], triCount: 0,
      });
    }
    return buckets.get(id);
  };

  // Vectores temporales reutilizables
  const P0 = new THREE.Vector3(), P1 = new THREE.Vector3(), P2 = new THREE.Vector3();
  const N0 = new THREE.Vector3(), N1 = new THREE.Vector3(), N2 = new THREE.Vector3();
  const E1 = new THREE.Vector3(), E2 = new THREE.Vector3(), FN = new THREE.Vector3();
  const M_INST = new THREE.Matrix4(), M_WORLD = new THREE.Matrix4(), M_NORM = new THREE.Matrix3();

  let lastYield = performance.now();
  const maybeYield = async (msg) => {
    if (!onProgress || performance.now() - lastYield < 600) return;
    onProgress(msg);
    await nextFrame();
    lastYield = performance.now();
  };

  try {
    for (let mi = 0; mi < meshesToProcess.length; mi++) {
      if (mi % 200 === 0) await maybeYield(`Recolectando geometria (${mi}/${meshesToProcess.length})…`);
      const { obj, topRoot, domain } = meshesToProcess[mi];
      const geom = obj.geometry;
      const posAttr = geom.attributes.position;
      if (!posAttr || posAttr.count < 3) continue;
      const norAttr = geom.attributes.normal || null;
      const uvAttr = geom.attributes.uv || null;
      const indexAttr = geom.index || null;
      const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
      const groups = (geom.groups && geom.groups.length && Array.isArray(obj.material))
        ? geom.groups
        : [{ start: 0, count: indexAttr ? indexAttr.count : posAttr.count, materialIndex: 0 }];

      // Determinar si la geometria tiene UVs reales o degeneradas (ej. 52/65 mats del GLB en (0,0)/(0,1))
      let hasRealUv = false;
      if (uvAttr && uvAttr.count > 0) {
        let uMin = Infinity, uMax = -Infinity, vMin = Infinity, vMax = -Infinity;
        const step = Math.max(1, Math.floor(uvAttr.count / 128));
        for (let k = 0; k < uvAttr.count; k += step) {
          const u = uvAttr.getX(k), v = uvAttr.getY(k);
          if (u < uMin) uMin = u; if (u > uMax) uMax = u;
          if (v < vMin) vMin = v; if (v > vMax) vMax = v;
        }
        hasRealUv = (uMax - uMin > 1e-4) || (vMax - vMin > 1e-4);
      }

      const instCount = obj.isInstancedMesh ? obj.count : 1;
      const decalRect = decalAtlas ? decalAtlas.rects.get(obj) : null;

      for (let inst = 0; inst < instCount; inst++) {
        if (obj.isInstancedMesh) {
          obj.getMatrixAt(inst, M_INST);
          M_WORLD.multiplyMatrices(obj.matrixWorld, M_INST);
        } else {
          M_WORLD.copy(obj.matrixWorld);
        }
        const flipped = M_WORLD.determinant() < 0;
        M_NORM.getNormalMatrix(M_WORLD);

        for (const grp of groups) {
          const mat = mats[grp.materialIndex] || mats[0];
          if (!mat) continue;
          const bucket = resolveBucket(mat, obj, topRoot, domain);
          const dupBack = needsDoubleSideDuplication(mat, obj, topRoot, ctx, safeDoubleSide);
          if (dupBack) bucket.doubleSided = true;

          const tex = mat.map || null;
          const repX = tex?.repeat?.x ?? 1, repY = tex?.repeat?.y ?? 1;
          const offX = tex?.offset?.x ?? 0, offY = tex?.offset?.y ?? 0;
          // En Three.js: GLB tiene flipY=false (V=0 arriba -> invertir a bottom-up para espacio unificado de bucket);
          // CanvasTexture tiene flipY=true (V=0 abajo -> ya es bottom-up, estandar COLLADA/OBJ).
          const invertVToBottomUp = tex ? (tex.flipY === false) : false;

          const readVertex = (vi, P, N) => {
            P.fromBufferAttribute(posAttr, vi).applyMatrix4(M_WORLD).sub(PIVOT_GLTF);
            if (norAttr) {
              N.fromBufferAttribute(norAttr, vi).applyMatrix3(M_NORM).normalize();
            } else {
              N.set(0, 1, 0);
            }
            let u = 0, v = 0;
            if (decalRect && uvAttr) {
              const ru = uvAttr.getX(vi), rv = uvAttr.getY(vi);
              u = decalRect.u0 + ru * (decalRect.u1 - decalRect.u0);
              v = decalRect.v0 + rv * (decalRect.v1 - decalRect.v0);
            } else if (hasRealUv && uvAttr) {
              u = uvAttr.getX(vi) * repX + offX;
              v = uvAttr.getY(vi) * repY + offY;
              if (invertVToBottomUp) v = 1 - v;
            } else {
              // Se calculara Box UV 1:1 m despues de tener normal real de cara
              u = NaN; v = NaN;
            }
            return [P.x, P.y, P.z, N.x, N.y, N.z, u, v];
          };

          const end = grp.start + grp.count;
          for (let t = grp.start; t + 2 < end; t += 3) {
            const i0 = indexAttr ? indexAttr.getX(t) : t;
            const i1 = indexAttr ? indexAttr.getX(t + (flipped ? 2 : 1)) : (t + (flipped ? 2 : 1));
            const i2 = indexAttr ? indexAttr.getX(t + (flipped ? 1 : 2)) : (t + (flipped ? 1 : 2));

            const va = readVertex(i0, P0, N0);
            const vb = readVertex(i1, P1, N1);
            const vc = readVertex(i2, P2, N2);

            // Filtro radial para entorno (medido desde pivote Torre Edmon)
            if (domain === 'ENTORNO' && Number.isFinite(maxRadius)) {
              const cx = (va[0] + vb[0] + vc[0]) / 3;
              const cz = (va[2] + vb[2] + vc[2]) / 3;
              if (cx * cx + cz * cz > maxRadius * maxRadius) continue;
            }

            // Normal geometrica de respaldo + Box UV 1:1 m si falta UV real
            E1.set(vb[0] - va[0], vb[1] - va[1], vb[2] - va[2]);
            E2.set(vc[0] - va[0], vc[1] - va[1], vc[2] - va[2]);
            FN.crossVectors(E1, E2);
            const area2 = FN.length();
            if (area2 < 1e-10) continue; // descartar triangulos degenerados
            FN.divideScalar(area2);

            if (!norAttr || (va[3] === 0 && va[4] === 0 && va[5] === 0)) {
              va[3] = vb[3] = vc[3] = FN.x;
              va[4] = vb[4] = vc[4] = FN.y;
              va[5] = vb[5] = vc[5] = FN.z;
            }
            if (Number.isNaN(va[6])) {
              const ax = Math.abs(FN.x), ay = Math.abs(FN.y), az = Math.abs(FN.z);
              for (const vt of [va, vb, vc]) {
                if (ay >= ax && ay >= az) { vt[6] = vt[0]; vt[7] = -vt[2]; }
                else if (ax >= az)        { vt[6] = -vt[2]; vt[7] = vt[1]; }
                else                      { vt[6] = vt[0]; vt[7] = vt[1]; }
              }
            }

            // Recorte geometrico real en Y si alcance === 'piso'
            let outTris;
            if (scope === 'piso') {
              const minY = Math.min(va[1], vb[1], vc[1]);
              const maxY = Math.max(va[1], vb[1], vc[1]);
              if (maxY < clipYMin || minY > clipYMax) continue;
              if (minY >= clipYMin && maxY <= clipYMax) outTris = [[va, vb, vc]];
              else outTris = clipTriY(va, vb, vc, clipYMin, clipYMax);
            } else {
              outTris = [[va, vb, vc]];
            }

            for (const [a, b, c] of outTris) {
              bucket.pos.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
              bucket.nor.push(a[3], a[4], a[5], b[3], b[4], b[5], c[3], c[4], c[5]);
              bucket.uv.push(a[6], a[7], b[6], b[7], c[6], c[7]);
              bucket.triCount++;

              if (dupBack) {
                // Cara opuesta con offset infinitesimal 0.4 mm y normal invertida para backface culling de Lumion
                const eps = 0.0004;
                bucket.pos.push(
                  a[0] - a[3] * eps, a[1] - a[4] * eps, a[2] - a[5] * eps,
                  c[0] - c[3] * eps, c[1] - c[4] * eps, c[2] - c[5] * eps,
                  b[0] - b[3] * eps, b[1] - b[4] * eps, b[2] - b[5] * eps,
                );
                bucket.nor.push(-a[3], -a[4], -a[5], -c[3], -c[4], -c[5], -b[3], -b[4], -b[5]);
                bucket.uv.push(a[6], a[7], c[6], c[7], b[6], b[7]);
                bucket.triCount++;
              }
            }
          }
        }
      }
    }
  } finally {
    restorePose();
    scene.updateMatrixWorld(true);
  }

  // Filtrar buckets vacios y ordenar (EDMON primero, luego ENTORNO)
  const list = [...buckets.values()].filter((b) => b.triCount > 0);
  list.sort((a, b) => (a.domain === b.domain ? a.id.localeCompare(b.id) : (a.domain === 'EDMON' ? -1 : 1)));

  // Filtrar texturas realmente referenciadas
  const usedTexKeys = new Set(list.map((b) => b.textureKey).filter(Boolean));
  const usedTextures = new Map();
  for (const k of usedTexKeys) if (textures.has(k)) usedTextures.set(k, textures.get(k));

  return { buckets: list, textures: usedTextures };
}

// --------------------------------------------------------------------------- Encoder 1: COLLADA 1.4.1 (.dae) — Universal Lumion 11..2025+
async function encodeColladaDAE(buckets, textures, onProgress) {
  const chunks = [];
  const iso = new Date().toISOString();
  chunks.push(
    `<?xml version="1.0" encoding="utf-8"?>\n`,
    `<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">\n`,
    `  <asset>\n`,
    `    <contributor><author>Torre Edmon Visor 3D</author><authoring_tool>Torre Edmon Lumion Exporter</authoring_tool></contributor>\n`,
    `    <created>${iso}</created><modified>${iso}</modified>\n`,
    `    <unit name="meter" meter="1.0"/>\n`,
    `    <up_axis>Y_UP</up_axis>\n`,
    `  </asset>\n`,
  );

  // library_images
  if (textures.size > 0) {
    chunks.push(`  <library_images>\n`);
    for (const [k, tex] of textures.entries()) {
      chunks.push(`    <image id="${k}-img" name="${k}"><init_from>${xmlEsc(tex.fileName)}</init_from></image>\n`);
    }
    chunks.push(`  </library_images>\n`);
  }

  // library_effects
  chunks.push(`  <library_effects>\n`);
  for (const b of buckets) {
    const [r, g, bl] = b.colorSrgb;
    const [er, eg, eb] = b.emissiveLinear;
    const shininess = Math.max(2, Math.round((1 - Math.min(0.98, b.roughness)) * 96));
    chunks.push(`    <effect id="${b.id}-fx">\n      <profile_COMMON>\n`);
    if (b.textureKey) {
      chunks.push(
        `        <newparam sid="${b.id}-surf"><surface type="2D"><init_from>${b.textureKey}-img</init_from></surface></newparam>\n`,
        `        <newparam sid="${b.id}-samp"><sampler2D><source>${b.id}-surf</source><wrap_s>WRAP</wrap_s><wrap_t>WRAP</wrap_t></sampler2D></newparam>\n`,
      );
    }
    chunks.push(`        <technique sid="common">\n          <phong>\n`);
    chunks.push(`            <emission><color>${fmt(er)} ${fmt(eg)} ${fmt(eb)} 1</color></emission>\n`);
    chunks.push(`            <ambient><color>0.12 0.12 0.12 1</color></ambient>\n`);
    if (b.textureKey) {
      chunks.push(`            <diffuse><texture texture="${b.id}-samp" texcoord="UVMap"/></diffuse>\n`);
    } else {
      chunks.push(`            <diffuse><color>${fmt(r)} ${fmt(g)} ${fmt(bl)} 1</color></diffuse>\n`);
    }
    const spec = Math.max(0.05, b.metalness * 0.8 + (1 - b.roughness) * 0.3);
    chunks.push(`            <specular><color>${fmt(spec)} ${fmt(spec)} ${fmt(spec)} 1</color></specular>\n`);
    chunks.push(`            <shininess><float>${shininess}</float></shininess>\n`);
    if (b.transparent && b.opacity < 0.99) {
      chunks.push(`            <transparent opaque="A_ONE"><color>1 1 1 ${fmt(b.opacity)}</color></transparent>\n`);
      chunks.push(`            <transparency><float>${fmt(b.opacity)}</float></transparency>\n`);
    }
    chunks.push(`          </phong>\n        </technique>\n      </profile_COMMON>\n    </effect>\n`);
  }
  chunks.push(`  </library_effects>\n`);

  // library_materials
  chunks.push(`  <library_materials>\n`);
  for (const b of buckets) {
    chunks.push(`    <material id="${b.id}-mat" name="${b.id}"><instance_effect url="#${b.id}-fx"/></material>\n`);
  }
  chunks.push(`  </library_materials>\n`);

  // library_geometries (offset="0" unificado -> compacto y 100% compatible con Lumion)
  chunks.push(`  <library_geometries>\n`);
  let lastYield = performance.now();
  for (let bi = 0; bi < buckets.length; bi++) {
    if (onProgress && performance.now() - lastYield >= 600) {
      onProgress(`Serializando Collada .dae (${bi + 1}/${buckets.length} materiales)…`);
      await nextFrame();
      lastYield = performance.now();
    }
    const b = buckets[bi];
    const vCount = b.triCount * 3;
    const pStr = new Array(b.pos.length);
    for (let i = 0; i < b.pos.length; i++) pStr[i] = fmt(b.pos[i]);
    const nStr = new Array(b.nor.length);
    for (let i = 0; i < b.nor.length; i++) nStr[i] = fmt(b.nor[i]);
    const uStr = new Array(b.uv.length);
    for (let i = 0; i < b.uv.length; i++) uStr[i] = fmt(b.uv[i]);
    const idxStr = new Array(vCount);
    for (let i = 0; i < vCount; i++) idxStr[i] = String(i);

    chunks.push(
      `    <geometry id="${b.id}-geo" name="${b.id}">\n      <mesh>\n`,
      `        <source id="${b.id}-pos"><float_array id="${b.id}-pos-arr" count="${b.pos.length}">${pStr.join(' ')}</float_array>`,
      `<technique_common><accessor source="#${b.id}-pos-arr" count="${vCount}" stride="3"><param name="X" type="float"/><param name="Y" type="float"/><param name="Z" type="float"/></accessor></technique_common></source>\n`,
      `        <source id="${b.id}-nor"><float_array id="${b.id}-nor-arr" count="${b.nor.length}">${nStr.join(' ')}</float_array>`,
      `<technique_common><accessor source="#${b.id}-nor-arr" count="${vCount}" stride="3"><param name="X" type="float"/><param name="Y" type="float"/><param name="Z" type="float"/></accessor></technique_common></source>\n`,
      `        <source id="${b.id}-uv"><float_array id="${b.id}-uv-arr" count="${b.uv.length}">${uStr.join(' ')}</float_array>`,
      `<technique_common><accessor source="#${b.id}-uv-arr" count="${vCount}" stride="2"><param name="S" type="float"/><param name="T" type="float"/></accessor></technique_common></source>\n`,
      `        <vertices id="${b.id}-vtx"><input semantic="POSITION" source="#${b.id}-pos"/><input semantic="NORMAL" source="#${b.id}-nor"/><input semantic="TEXCOORD" source="#${b.id}-uv"/></vertices>\n`,
      `        <triangles material="${b.id}-sym" count="${b.triCount}"><input semantic="VERTEX" source="#${b.id}-vtx" offset="0"/><p>${idxStr.join(' ')}</p></triangles>\n`,
      `      </mesh>\n    </geometry>\n`,
    );
  }
  chunks.push(`  </library_geometries>\n`);

  // library_visual_scenes
  chunks.push(`  <library_visual_scenes>\n    <visual_scene id="Scene" name="Torre_Edmon_Posadas">\n`);
  for (const b of buckets) {
    chunks.push(
      `      <node id="${b.id}-node" name="${b.id}" type="NODE">\n`,
      `        <instance_geometry url="#${b.id}-geo"><bind_material><technique_common><instance_material symbol="${b.id}-sym" target="#${b.id}-mat">`,
      b.textureKey ? `<bind_vertex_input semantic="UVMap" input_semantic="TEXCOORD" input_set="0"/>` : '',
      `</instance_material></technique_common></bind_material></instance_geometry>\n`,
      `      </node>\n`,
    );
  }
  chunks.push(`    </visual_scene>\n  </library_visual_scenes>\n  <scene><instance_visual_scene url="#Scene"/></scene>\n</COLLADA>\n`);
  return new Blob(chunks, { type: 'model/vnd.collada+xml' });
}

// --------------------------------------------------------------------------- Encoder 2: glTF 2.0 Binario (.glb) — Lumion 2024 / 2025+ (1 archivo)
async function encodeGLB(buckets, textures, onProgress) {
  const binParts = [];
  let binOffset = 0;
  const bufferViews = [];
  const accessors = [];
  const materials = [];
  const meshes = [];
  const nodes = [];
  const images = [];
  const gltfTextures = [];
  const samplers = [{ magFilter: 9729, minFilter: 9987, wrapS: 10497, wrapT: 10497 }];

  const appendBin = (typedOrUint8, target = undefined) => {
    const u8 = typedOrUint8 instanceof Uint8Array
      ? typedOrUint8
      : new Uint8Array(typedOrUint8.buffer, typedOrUint8.byteOffset, typedOrUint8.byteLength);
    const pad = (4 - (binOffset % 4)) % 4;
    if (pad) { binParts.push(new Uint8Array(pad)); binOffset += pad; }
    const bvIndex = bufferViews.length;
    const bv = { buffer: 0, byteOffset: binOffset, byteLength: u8.byteLength };
    if (target) bv.target = target;
    bufferViews.push(bv);
    binParts.push(u8);
    binOffset += u8.byteLength;
    return bvIndex;
  };

  // Embeber texturas PNG dentro del chunk BIN
  const texKeyToIdx = new Map();
  for (const [k, tex] of textures.entries()) {
    const bvIdx = appendBin(tex.bytes);
    const imgIdx = images.length;
    images.push({ name: k, mimeType: 'image/png', bufferView: bvIdx });
    const texIdx = gltfTextures.length;
    gltfTextures.push({ sampler: 0, source: imgIdx, name: k });
    texKeyToIdx.set(k, texIdx);
  }

  let lastYield = performance.now();
  for (let bi = 0; bi < buckets.length; bi++) {
    if (onProgress && performance.now() - lastYield >= 600) {
      onProgress(`Empaquetando GLB 2.0 (${bi + 1}/${buckets.length} materiales)…`);
      await nextFrame();
      lastYield = performance.now();
    }
    const b = buckets[bi];
    const vCount = b.triCount * 3;
    const posArr = new Float32Array(b.pos);
    const norArr = new Float32Array(b.nor);
    // glTF 2.0 usa V=0 arriba (invertir desde bottom-up)
    const uvArr = new Float32Array(b.uv.length);
    for (let i = 0; i < b.uv.length; i += 2) { uvArr[i] = b.uv[i]; uvArr[i + 1] = 1 - b.uv[i + 1]; }

    // Min/max obligatorio en glTF 2.0 para POSITION
    const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
    for (let i = 0; i < posArr.length; i += 3) {
      for (let k = 0; k < 3; k++) {
        const val = posArr[i + k];
        if (val < min[k]) min[k] = val;
        if (val > max[k]) max[k] = val;
      }
    }

    const posBv = appendBin(posArr, 34962);
    const norBv = appendBin(norArr, 34962);
    const uvBv = appendBin(uvArr, 34962);

    const posAcc = accessors.length;
    accessors.push({ bufferView: posBv, componentType: 5126, count: vCount, type: 'VEC3', min, max });
    const norAcc = accessors.length;
    accessors.push({ bufferView: norBv, componentType: 5126, count: vCount, type: 'VEC3' });
    const uvAcc = accessors.length;
    accessors.push({ bufferView: uvBv, componentType: 5126, count: vCount, type: 'VEC2' });

    const matIdx = materials.length;
    const pbr = {
      baseColorFactor: b.textureKey
        ? [1, 1, 1, b.transparent ? b.opacity : 1]
        : [b.colorLinear[0], b.colorLinear[1], b.colorLinear[2], b.transparent ? b.opacity : 1],
      metallicFactor: Math.max(0, Math.min(1, b.metalness)),
      roughnessFactor: Math.max(0.04, Math.min(1, b.roughness)),
    };
    if (b.textureKey && texKeyToIdx.has(b.textureKey)) {
      pbr.baseColorTexture = { index: texKeyToIdx.get(b.textureKey) };
    }
    const gltfMat = { name: b.id, pbrMetallicRoughness: pbr, doubleSided: b.doubleSided };
    if (b.transparent) gltfMat.alphaMode = 'BLEND';
    if (b.emissiveLinear[0] + b.emissiveLinear[1] + b.emissiveLinear[2] > 0.01) {
      gltfMat.emissiveFactor = [b.emissiveLinear[0], b.emissiveLinear[1], b.emissiveLinear[2]];
    }
    materials.push(gltfMat);

    const meshIdx = meshes.length;
    meshes.push({ name: b.id, primitives: [{ attributes: { POSITION: posAcc, NORMAL: norAcc, TEXCOORD_0: uvAcc }, material: matIdx, mode: 4 }] });
    nodes.push({ name: b.id, mesh: meshIdx });
  }

  // Alinear chunk BIN a 4 bytes
  const binPad = (4 - (binOffset % 4)) % 4;
  if (binPad) { binParts.push(new Uint8Array(binPad)); binOffset += binPad; }

  const gltf = {
    asset: { version: '2.0', generator: 'Torre Edmon Lumion Exporter' },
    scene: 0,
    scenes: [{ name: 'Torre_Edmon_Posadas', nodes: nodes.map((_, i) => i) }],
    nodes, meshes, materials, accessors, bufferViews,
    buffers: [{ byteLength: binOffset }],
  };
  if (images.length) { gltf.images = images; gltf.textures = gltfTextures; gltf.samplers = samplers; }

  const enc = new TextEncoder();
  const jsonRaw = enc.encode(JSON.stringify(gltf));
  const jsonPad = (4 - (jsonRaw.length % 4)) % 4;
  const jsonLen = jsonRaw.length + jsonPad;
  const totalLen = 12 + 8 + jsonLen + 8 + binOffset;

  const header = new ArrayBuffer(20);
  const hv = new DataView(header);
  hv.setUint32(0, 0x46546c67, true); // 'glTF'
  hv.setUint32(4, 2, true);          // version 2
  hv.setUint32(8, totalLen, true);
  hv.setUint32(12, jsonLen, true);
  hv.setUint32(16, 0x4e4f534a, true); // 'JSON'

  const binHdr = new ArrayBuffer(8);
  const bv = new DataView(binHdr);
  bv.setUint32(0, binOffset, true);
  bv.setUint32(4, 0x004e4942, true); // 'BIN\0'

  const jsonPadBytes = new Uint8Array(jsonPad);
  jsonPadBytes.fill(0x20); // espacios ASCII para padding JSON glTF

  return new Blob([new Uint8Array(header), jsonRaw, jsonPadBytes, new Uint8Array(binHdr), ...binParts], { type: 'model/gltf-binary' });
}

// --------------------------------------------------------------------------- Encoder 3: Wavefront OBJ + MTL (fallback)
async function encodeOBJMTL(buckets, textures, mtlName, onProgress) {
  const objChunks = [`# Torre Edmon Posadas — Exportado para Lumion (1 unidad = 1 metro, Y-up)\nmtllib ${mtlName}\n`];
  const mtlChunks = [`# Torre Edmon Posadas — Materiales Lumion\n`];
  let vBase = 1;

  let lastYield = performance.now();
  for (let bi = 0; bi < buckets.length; bi++) {
    if (onProgress && performance.now() - lastYield >= 600) {
      onProgress(`Serializando OBJ/MTL (${bi + 1}/${buckets.length} materiales)…`);
      await nextFrame();
      lastYield = performance.now();
    }
    const b = buckets[bi];
    const [r, g, bl] = b.colorSrgb;
    mtlChunks.push(`newmtl ${b.id}\nKd ${fmt(r)} ${fmt(g)} ${fmt(bl)}\nKs ${fmt(b.metalness * 0.6)} ${fmt(b.metalness * 0.6)} ${fmt(b.metalness * 0.6)}\nd ${fmt(b.opacity)}\n`);
    if (b.textureKey && textures.has(b.textureKey)) mtlChunks.push(`map_Kd ${textures.get(b.textureKey).fileName}\n`);
    mtlChunks.push('\n');

    objChunks.push(`o ${b.id}\nusemtl ${b.id}\n`);
    const lines = [];
    for (let i = 0; i < b.pos.length; i += 3) lines.push(`v ${fmt(b.pos[i])} ${fmt(b.pos[i + 1])} ${fmt(b.pos[i + 2])}`);
    for (let i = 0; i < b.nor.length; i += 3) lines.push(`vn ${fmt(b.nor[i])} ${fmt(b.nor[i + 1])} ${fmt(b.nor[i + 2])}`);
    for (let i = 0; i < b.uv.length; i += 2) lines.push(`vt ${fmt(b.uv[i])} ${fmt(b.uv[i + 1])}`);
    for (let t = 0; t < b.triCount; t++) {
      const a = vBase + t * 3, c1 = a + 1, c2 = a + 2;
      lines.push(`f ${a}/${a}/${a} ${c1}/${c1}/${c1} ${c2}/${c2}/${c2}`);
    }
    lines.push('');
    objChunks.push(lines.join('\n'));
    vBase += b.triCount * 3;
  }
  return {
    objBlob: new Blob(objChunks, { type: 'text/plain;charset=utf-8' }),
    mtlBlob: new Blob(mtlChunks, { type: 'text/plain;charset=utf-8' }),
  };
}

// --------------------------------------------------------------------------- Manifiesto y guia de importacion 1-clic en Lumion
function buildLumionManifest(buckets, textures, meta) {
  const totalTris = buckets.reduce((s, b) => s + b.triCount, 0);
  const lines = [
    '====================================================================',
    'TORRE EDMON (POSADAS, MISIONES) — GUIA DE IMPORTACION EN LUMION',
    '====================================================================',
    `Fecha: ${new Date().toISOString()}`,
    `Formato: ${meta.format.toUpperCase()} · Alcance: ${meta.scopeLabel}`,
    `Triangulos: ${totalTris.toLocaleString('es-AR')} · Materiales unicos: ${buckets.length} · Texturas PNG: ${textures.size}`,
    'Unidades: 1 unidad = 1 metro (Y-Up, sin espejo).',
    'Pivote canonico fijo: Centro de Torre Edmon en PB +-0.00 m (X=14.455, Y=8.65, Z=0).',
    '-> Permite importar "Solo Torre" y "Solo Entorno" por separado y usar "Align Positions" en Lumion.',
    'Georreferencia Posadas: Lat -27.35351, Lon -55.8940528 | Frente +Y = 6.85 deg NNE | Sol Golden Hour: 262 deg OSO, elev 14 deg.',
    '',
    'PASOS RAPIDOS EN LUMION:',
    '1. Importar el archivo .dae (Lumion 11-2025+) o .glb (Lumion 2024/2025+).',
    '2. Si usaste .dae, descomprimir el .zip completo en una misma carpeta antes de importar para que carguen los PNG.',
    '3. En el Editor de Materiales de Lumion, cada superficie tiene nombre unico EDMON_* / ENTORNO_* listo para reemplazo 1-clic:',
    '',
    'SLOT DE MATERIAL | TRIS | HEX | TEXTURA | RECETA RECOMENDADA LUMION',
    '--------------------------------------------------------------------',
  ];
  const jsonMats = [];
  for (const b of buckets) {
    const texName = b.textureKey && textures.has(b.textureKey) ? textures.get(b.textureKey).fileName : '-';
    lines.push(`${b.id} | ${b.triCount} | ${b.hex} | ${texName} | ${b.lumionHint}`);
    jsonMats.push({
      name: b.id, domain: b.domain, original: b.origName, triangles: b.triCount,
      hex: b.hex, opacity: +b.opacity.toFixed(2), roughness: +b.roughness.toFixed(2),
      metalness: +b.metalness.toFixed(2), texture: texName === '-' ? null : texName,
      lumion_recipe: b.lumionHint,
    });
  }
  return {
    txt: lines.join('\n') + '\n',
    json: JSON.stringify({
      project: 'Torre Edmon Posadas', exported_at: new Date().toISOString(),
      format: meta.format, scope: meta.scope, pivot_local_m: [14.455, 8.65, 0.0],
      wgs84: { lat: -27.35351, lon: -55.8940528, front_azimuth_deg: 6.85 },
      totals: { triangles: totalTris, materials: buckets.length, textures: textures.size },
      materials: jsonMats,
    }, null, 2),
  };
}

// --------------------------------------------------------------------------- salida: Escritorio (local) o descarga (Vercel/fallback)
function stampNow() {
  const d = new Date(), p = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}_${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}`;
}
function triggerDownload(blob, filename) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 6000);
}
async function saveLocalFile(blob, name, dir = '') {
  const q = dir ? `dir=${encodeURIComponent(dir)}&name=${encodeURIComponent(name)}` : `name=${encodeURIComponent(name)}`;
  const r = await fetch(`/api/save-clip?${q}`, { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: blob });
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  const j = await r.json();
  if (!j.ok) throw new Error(j.error || 'Error guardando');
  return j;
}

// --------------------------------------------------------------------------- API publica y UI en barra lateral
export function crearExportadorLumion({ scene, statusEl, aside, V, nivelesZ, getContext }) {
  let exportando = false;

  const SCOPE_LABELS = {
    torre: 'Solo Torre Edmon (SS-Terraza)',
    cercano: 'Torre + Entorno Inmediato (85 m)',
    posadas: 'Torre + Costanera y Anfiteatro (300 m)',
    full: 'Escena Completa (14 km)',
    entorno_solo: 'Solo Entorno (300 m · mismo pivote)',
    piso: 'Piso Actual / Planta Aislada',
  };

  function resolveLevelBounds(selLevel) {
    if (V.casaActiva && V.casaZ !== null) return { z: V.casaZ, span: 2.52, label: `Casa_${V.casaZ.toFixed(2)}m` };
    const lv = selLevel || 'P10';
    const z = nivelesZ[lv] !== undefined ? nivelesZ[lv] : 0;
    const span = lv === 'P14' ? 8.8 : lv === 'PB' ? 2.85 : 2.52;
    return { z, span, label: lv };
  }

  function estimar(opts) {
    const ctx = getContext();
    const maxRadius = opts.scope === 'cercano' ? 85 : (opts.scope === 'posadas' || opts.scope === 'entorno_solo') ? 300 : Infinity;
    let tris = 0, meshes = 0;
    const mats = new Set();
    const texImgs = new Set();
    scene.traverse((obj) => {
      const topRoot = topRootOf(obj, scene);
      if (isExcludedObject(obj, topRoot)) return;
      if (topRoot === ctx.entorno && (opts.scope === 'torre' || opts.scope === 'piso')) return;
      const domain = classifyMeshDomain(obj, topRoot, ctx);
      if ((opts.scope === 'torre' || opts.scope === 'piso') && domain !== 'EDMON') return;
      if (opts.scope === 'entorno_solo' && domain !== 'ENTORNO') return;
      if (!opts.includeCars && isCocheraCarMesh(obj, topRoot)) return;
      const g = obj.geometry;
      if (!g.attributes.position) return;
      let t = (g.index ? g.index.count : g.attributes.position.count) / 3;
      if (obj.isInstancedMesh) t *= obj.count;
      if (domain === 'ENTORNO' && Number.isFinite(maxRadius)) t *= (maxRadius <= 85 ? 0.35 : 0.65);
      if (opts.scope === 'piso') t *= 0.085;
      tris += t;
      meshes++;
      for (const m of (Array.isArray(obj.material) ? obj.material : [obj.material])) {
        if (!m) continue;
        mats.add(m.name ? `${domain}:${m.name}` : `${domain}:${topRoot?.name}:${m.color?.getHexString?.() || '0'}`);
        if (m.map && m.map.image) texImgs.add(m.map.image);
      }
    });
    const trisEst = Math.round(tris * (opts.safeDoubleSide ? 2 : 1.03));
    const mbEst = opts.format === 'glb' ? (trisEst * 62 / 1e6 + 1.2) : (trisEst * 108 / 1e6 + 1.5);
    return { tris: trisEst, meshes, materiales: Math.min(mats.size, 95), texturas: Math.min(texImgs.size, 24), mb: Math.max(0.4, mbEst) };
  }

  async function generar(rawOpts, onProgress) {
    const ctx = getContext();
    const lvInfo = resolveLevelBounds(rawOpts.level);
    const opts = {
      format: rawOpts.format || 'dae',
      scope: rawOpts.scope || 'torre',
      scopeLabel: SCOPE_LABELS[rawOpts.scope || 'torre'] || rawOpts.scope,
      level: lvInfo.label,
      levelZ: lvInfo.z,
      levelSpan: lvInfo.span,
      includeCars: !!rawOpts.includeCars,
      autoPrefix: rawOpts.autoPrefix !== false,
      safeDoubleSide: !!rawOpts.safeDoubleSide,
      cleanPose: rawOpts.cleanPose !== false,
    };

    const t0 = performance.now();
    const { buckets, textures } = await collectBuckets({ scene, ctx, opts, onProgress });
    if (!buckets.length) throw new Error('No se encontro geometria visible para el alcance elegido.');

    const manifest = buildLumionManifest(buckets, textures, opts);
    const enc = new TextEncoder();
    const baseName = `Torre_Edmon_${opts.scope === 'piso' ? opts.level : opts.scope}_Lumion`;
    const files = [];

    if (opts.format === 'glb') {
      const glbBlob = await encodeGLB(buckets, textures, onProgress);
      files.push({ name: `${baseName}.glb`, blob: glbBlob });
      files.push({ name: 'LUMION_GUIA_MATERIALES.txt', blob: new Blob([manifest.txt], { type: 'text/plain;charset=utf-8' }) });
      files.push({ name: 'LUMION_MANIFIESTO.json', blob: new Blob([manifest.json], { type: 'application/json;charset=utf-8' }) });
    } else if (opts.format === 'obj') {
      const { objBlob, mtlBlob } = await encodeOBJMTL(buckets, textures, `${baseName}.mtl`, onProgress);
      files.push({ name: `${baseName}.obj`, blob: objBlob });
      files.push({ name: `${baseName}.mtl`, blob: mtlBlob });
      for (const tex of textures.values()) files.push({ name: tex.fileName, blob: new Blob([tex.bytes], { type: 'image/png' }) });
      files.push({ name: 'LUMION_GUIA_MATERIALES.txt', blob: new Blob([manifest.txt], { type: 'text/plain;charset=utf-8' }) });
      files.push({ name: 'LUMION_MANIFIESTO.json', blob: new Blob([manifest.json], { type: 'application/json;charset=utf-8' }) });
    } else {
      const daeBlob = await encodeColladaDAE(buckets, textures, onProgress);
      files.push({ name: `${baseName}.dae`, blob: daeBlob });
      for (const tex of textures.values()) files.push({ name: tex.fileName, blob: new Blob([tex.bytes], { type: 'image/png' }) });
      files.push({ name: 'LUMION_GUIA_MATERIALES.txt', blob: new Blob([manifest.txt], { type: 'text/plain;charset=utf-8' }) });
      files.push({ name: 'LUMION_MANIFIESTO.json', blob: new Blob([manifest.json], { type: 'application/json;charset=utf-8' }) });
    }

    const totalTris = buckets.reduce((s, b) => s + b.triCount, 0);
    const ms = Math.round(performance.now() - t0);
    return { opts, baseName, files, buckets, textures, manifest, stats: { tris: totalTris, materials: buckets.length, textures: textures.size, ms } };
  }

  async function exportarYGuardar(rawOpts, onProgress) {
    const res = await generar(rawOpts, onProgress);
    const stamp = stampNow();
    const isLocal = location.hostname === 'localhost' || location.hostname === '127.0.0.1';
    const dirName = `Lumion_${res.baseName}_${stamp}`;

    if (isLocal) {
      try {
        if (onProgress) onProgress(`Guardando carpeta en Escritorio (${res.files.length} archivos)…`);
        for (const f of res.files) await saveLocalFile(f.blob, f.name, dirName);
        return { ...res, destino: `Escritorio\\${dirName}` };
      } catch (e) {
        console.warn('[Lumion] Fallback a descarga web:', e);
      }
    }

    // Remoto (Vercel) o fallback: 1 archivo .glb directo, o .zip autocontenido para .dae / .obj
    if (res.opts.format === 'glb') {
      triggerDownload(res.files[0].blob, `${res.baseName}_${stamp}.glb`);
      return { ...res, destino: `${res.baseName}_${stamp}.glb` };
    }
    if (onProgress) onProgress('Empaquetando paquete .zip para Lumion…');
    await nextFrame();
    const zipEntries = [];
    for (const f of res.files) zipEntries.push({ name: f.name, data: new Uint8Array(await f.blob.arrayBuffer()) });
    const zipBlob = buildZipStore(zipEntries);
    const zipName = `${res.baseName}_${stamp}.zip`;
    triggerDownload(zipBlob, zipName);
    return { ...res, destino: zipName };
  }

  // --------------------------------------------------------------------------- UI plegable en barra lateral
  const niveles = ['SS', 'PB', 'EP', 'P1', ...Array.from({ length: 12 }, (_, i) => 'P' + (i + 2)), 'P14'];
  const sec = document.createElement('div');
  sec.className = 'v136-sec v-plegable v-cerrada';
  sec.innerHTML = `
    <div class="sec-title">Exportar a Lumion (.dae / .glb)</div>
    <select id="lum-fmt" aria-label="Formato para Lumion">
      <option value="dae">Collada .dae + Texturas (Lumion 11-2025+ · Universal)</option>
      <option value="glb">GLB 2.0 Binario (Lumion 2024/2025+ · 1 archivo)</option>
      <option value="obj">OBJ + MTL + Texturas (Fallback)</option>
    </select>
    <select id="lum-scope" aria-label="Alcance de exportacion">
      <option value="torre">Solo Torre Edmon (SS-Terraza)</option>
      <option value="cercano">Torre + Entorno Inmediato (85 m)</option>
      <option value="posadas">Torre + Costanera y Anfiteatro (300 m)</option>
      <option value="entorno_solo">Solo Entorno (300 m · mismo pivote p/ alinear)</option>
      <option value="piso">Piso Actual / Corte de Planta</option>
      <option value="full">Escena Completa (14 km · aviso precision)</option>
    </select>
    <select id="lum-level" aria-label="Nivel para corte de planta" style="display:none">
      ${niveles.map((l) => `<option value="${l}" ${l === 'P10' ? 'selected' : ''}>Nivel ${l}</option>`).join('')}
    </select>
    <label><input type="checkbox" id="lum-prefix" checked> Prefijos Auto-Lumion (Glass_/Water_/Metal_)</label>
    <label><input type="checkbox" id="lum-clean" checked> Pose limpia (puertas cerradas)</label>
    <label><input type="checkbox" id="lum-cars"> Incluir autos placeholder en cocheras</label>
    <label><input type="checkbox" id="lum-safe"> Forzar doble cara (modo seguro Lumion 11/12)</label>
    <div id="lum-stats" style="font-size:11px;color:var(--muted);margin:4px 0;line-height:1.35">Calculando estadisticas…</div>
    <button id="lum-go" class="primary">Exportar para Lumion</button>
    <div id="lum-warn" style="font-size:11px;color:#d6a760;display:none;margin-top:3px">Nota: Escena de 14 km puede degradar sombras en Lumion; se recomienda 300 m o capas separadas.</div>
  `;

  const ref = aside.querySelector('#cams-ext') ? aside.querySelector('#cams-ext').parentElement : null;
  if (ref) aside.insertBefore(sec, ref); else aside.appendChild(sec);
  sec.querySelector('.sec-title').addEventListener('click', () => {
    sec.classList.toggle('v-cerrada');
    if (!sec.classList.contains('v-cerrada')) refrescarStats();
  });

  const elFmt = sec.querySelector('#lum-fmt');
  const elScope = sec.querySelector('#lum-scope');
  const elLevel = sec.querySelector('#lum-level');
  const elPrefix = sec.querySelector('#lum-prefix');
  const elClean = sec.querySelector('#lum-clean');
  const elCars = sec.querySelector('#lum-cars');
  const elSafe = sec.querySelector('#lum-safe');
  const elStats = sec.querySelector('#lum-stats');
  const elWarn = sec.querySelector('#lum-warn');
  const elGo = sec.querySelector('#lum-go');

  const leerOpts = () => ({
    format: elFmt.value,
    scope: elScope.value,
    level: elLevel.value,
    autoPrefix: elPrefix.checked,
    cleanPose: elClean.checked,
    includeCars: elCars.checked,
    safeDoubleSide: elSafe.checked,
  });

  function refrescarStats() {
    elLevel.style.display = elScope.value === 'piso' ? 'block' : 'none';
    elWarn.style.display = elScope.value === 'full' ? 'block' : 'none';
    const s = estimar(leerOpts());
    elStats.textContent = `Est.: ~${s.tris.toLocaleString('es-AR')} tris · ~${s.materiales} materiales · ~${s.texturas} PNG · ~${s.mb.toFixed(1)} MB`;
  }
  for (const el of [elFmt, elScope, elLevel, elPrefix, elCars, elSafe]) el.addEventListener('change', refrescarStats);

  elGo.addEventListener('click', async () => {
    if (exportando) return;
    exportando = true;
    elGo.disabled = true;
    const prevTxt = elGo.textContent;
    const setMsg = (msg) => { elGo.textContent = msg; statusEl.textContent = `[Lumion] ${msg}`; };
    try {
      setMsg('Preparando escena…');
      const res = await exportarYGuardar(leerOpts(), setMsg);
      const st = res.stats;
      const fin = `Lumion listo (${res.opts.format.toUpperCase()}): ${st.tris.toLocaleString('es-AR')} tris · ${st.materials} mats · ${st.textures} PNG (${(st.ms / 1000).toFixed(1)} s) -> ${res.destino}`;
      statusEl.textContent = fin;
      elStats.textContent = fin;
    } catch (err) {
      console.error('[Lumion Export]', err);
      statusEl.textContent = `Error al exportar a Lumion: ${err.message || err}`;
    } finally {
      exportando = false;
      elGo.disabled = false;
      elGo.textContent = prevTxt;
    }
  });

  // Exponer API programatica para QA automatizado
  const apiLumion = { estimar, generar, exportarYGuardar };
  V.lumion = apiLumion;
  return apiLumion;
}
