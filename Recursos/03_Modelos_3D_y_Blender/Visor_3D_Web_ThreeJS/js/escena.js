/**
 * Torre Edmond — Departamento A, piso 10. Recorrido virtual.
 *
 * El emplazamiento no es decorado: esta construido con datos reales.
 *  - Huella del barrio: OpenStreetMap (1.154 edificios, 142 vias) descargados por Overpass.
 *  - Orientacion: el balcon mira al rumbo 47.1 deg (NE), hacia Encarnacion.
 *  - Sol: calculado con el algoritmo NOAA para lat -27.35351 / lon -55.89405.
 *  - Planta del departamento: extraida del DWG del estudio (378 segmentos de muro).
 */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Constructor, materialVertices } from './constructores.js';

// ============================================================ DATOS DEL SITIO
const SITIO = {
  lat: -27.35351,
  lon: -55.8940528,
  // rumbo del balcon (hacia el rio y Encarnacion)
  rumboBalcon: 47.1,
  // el sol: azimut y altura por defecto (golden hour, 20 de octubre, 18:50)
  solAzimut: 255.0,
  solAltura: 6.5,
  // niveles del terreno
  cotaTerreno: 0,
  cotaCostanera: -11.0,   // la costanera esta ~11 m abajo de la barranca
  cotaAgua: -13.5,        // espejo de agua
  orillaM: 150,           // distancia a la orilla
  orillaOpuestaM: 1600,   // ancho del rio en este sector
};

const DEPTO = {
  piso: 10,
  alturaEntrepiso: 2.95,
  alturaLibre: 2.60,
  // caja del departamento (medidas auditadas sobre el CAD)
  ancho: 13.62,
  fondo: 14.77,
  balconFondo: 2.78,
};

const AZ = THREE.MathUtils.degToRad;

// ============================================================ RENDERER
const canvas = document.getElementById('lienzo');
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  powerPreference: 'high-performance',
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const escena = new THREE.Scene();
escena.fog = new THREE.FogExp2(0x9fb4c8, 0.00016);

const camara = new THREE.PerspectiveCamera(52, window.innerWidth / window.innerHeight, 0.1, 20000);
camara.position.set(6, 30.6, 12);

const controles = new OrbitControls(camara, canvas);
controles.target.set(4, 30.4, 6);
controles.enableDamping = true;
controles.dampingFactor = 0.05;
controles.maxPolarAngle = Math.PI * 0.52;
controles.minDistance = 1.2;
controles.maxDistance = 900;

// ============================================================ CIELO
const uniformsCielo = {
  uSol: { value: new THREE.Vector3(0, 1, 0) },
  uAlturaSol: { value: SITIO.solAltura },
  uAmarillo: { value: new THREE.Color(0xffb469) },
  uHorizonte: { value: new THREE.Color(0xd9a887) },
  uZenit: { value: new THREE.Color(0x2a4d7a) },
  uTierra: { value: new THREE.Color(0x2b2f33) },
};

const matCielo = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  uniforms: uniformsCielo,
  vertexShader: /* glsl */ `
    varying vec3 vDir;
    void main() {
      vDir = normalize(position);
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    varying vec3 vDir;
    uniform vec3 uSol;
    uniform float uAlturaSol;
    uniform vec3 uAmarillo;
    uniform vec3 uHorizonte;
    uniform vec3 uZenit;
    uniform vec3 uTierra;

    void main() {
      vec3 d = normalize(vDir);
      float h = d.y;

      // gradiente base: horizonte calido -> zenit azul
      float t = pow(clamp(h, 0.0, 1.0), 0.55);
      vec3 col = mix(uHorizonte, uZenit, t);

      // calidez extra cerca del horizonte
      col = mix(col, uAmarillo, pow(clamp(1.0 - abs(h), 0.0, 1.0), 7.0) * 0.55);

      // halo y disco solar
      float cosAng = dot(d, normalize(uSol));
      float cerca = pow(clamp(cosAng, 0.0, 1.0), 90.0);
      float halo = pow(clamp(cosAng, 0.0, 1.0), 6.0);
      col += uAmarillo * halo * 0.55;
      col += vec3(1.0, 0.93, 0.82) * cerca * 3.2;

      // disco
      float radio = 0.012 + 0.02 * (1.0 - clamp(uAlturaSol / 20.0, 0.0, 1.0));
      float disco = smoothstep(1.0 - radio, 1.0 - radio * 0.35, cosAng);
      col = mix(col, vec3(1.0, 0.97, 0.90) * 6.0, disco);

      // suelo / niebla bajo el horizonte
      col = mix(col, uTierra, smoothstep(0.0, -0.12, h));

      gl_FragColor = vec4(col, 1.0);
    }
  `,
});

const cielo = new THREE.Mesh(new THREE.SphereGeometry(9000, 48, 32), matCielo);
cielo.frustumCulled = false;
escena.add(cielo);

// ============================================================ SOL Y LUCES
const solDir = new THREE.Vector3(
  Math.sin(AZ(SITIO.solAzimut)) * Math.cos(AZ(SITIO.solAltura)),
  Math.sin(AZ(SITIO.solAltura)),
  -Math.cos(AZ(SITIO.solAzimut)) * Math.cos(AZ(SITIO.solAltura))
).normalize();

const luzSol = new THREE.DirectionalLight(0xffc48a, 3.2);
luzSol.position.copy(solDir.clone().multiplyScalar(60)).add(new THREE.Vector3(4, DEPTO.piso * DEPTO.alturaEntrepiso, 6));
luzSol.target.position.set(4, DEPTO.piso * DEPTO.alturaEntrepiso, 6);
luzSol.castShadow = true;
luzSol.shadow.mapSize.set(1024, 1024);
luzSol.shadow.camera.near = 1;
luzSol.shadow.camera.far = 120;
luzSol.shadow.camera.left = -18;
luzSol.shadow.camera.right = 18;
luzSol.shadow.camera.top = 18;
luzSol.shadow.camera.bottom = -18;
luzSol.shadow.bias = -0.0012;
luzSol.shadow.normalBias = 0.02;
escena.add(luzSol);
escena.add(luzSol.target);

// luz de cielo (el rebote azulado del cielo sobre la escena)
const luzCielo = new THREE.HemisphereLight(0xa8c6e8, 0x6b5a48, 1.15);
escena.add(luzCielo);

// rebote calido del piso de la terraza
const luzRebote = new THREE.DirectionalLight(0xffd9b0, 0.35);
luzRebote.position.set(4, 24, -8);
escena.add(luzRebote);

// ============================================================ TERRENO, RIO Y BARRANCA
const grupoSitio = new THREE.Group();
escena.add(grupoSitio);

// giro del conjunto: el eje del edificio respecto del norte
const giroEdificio = AZ(132.9);

function construirTerreno() {
  const c = new Constructor();

  // suelo urbano: solo el lado sur (el norte es barranca y rio)
  const R = 1800;
  c.prisma(
    [
      [-R, R],
      [R, R],
      [R, -55],
      [-R, -55],
    ],
    -0.6,
    0.6,
    0x4a5a3c,
    0x55663f
  );

  // barranca: talud hacia el rio (franja inclinada)
  const pasos = 24;
  const ancho = 260;
  for (let i = 0; i < pasos; i++) {
    const t0 = i / pasos;
    const t1 = (i + 1) / pasos;
    const z0 = -55 - t0 * ancho;
    const z1 = -55 - t1 * ancho;
    const y0 = SITIO.cotaTerreno - Math.pow(t0, 1.5) * (SITIO.cotaTerreno - SITIO.cotaCostanera);
    const y1 = SITIO.cotaTerreno - Math.pow(t1, 1.5) * (SITIO.cotaTerreno - SITIO.cotaCostanera);
    const col = 0x46603a;
    c.quad(
      new THREE.Vector3(-900, y0, z0),
      new THREE.Vector3(900, y0, z0),
      new THREE.Vector3(900, y1, z1),
      new THREE.Vector3(-900, y1, z1),
      new THREE.Vector3(0, 1, 0.25).normalize(),
      new THREE.Color(col)
    );
  }

  grupoSitio.add(c.build(materialVertices({ roughness: 1 })));
}
construirTerreno();

// agua
const uniformAgua = {
  uTiempo: { value: 0 },
  uSol: { value: solDir.clone() },
  uCielo: { value: new THREE.Color(0x9db8d0) },
  uAmarillo: { value: new THREE.Color(0xffb066) },
};
const matAgua = new THREE.ShaderMaterial({
  uniforms: uniformAgua,
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    varying vec3 vPos;
    void main() {
      vUv = uv;
      vPos = position;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: /* glsl */ `
    varying vec2 vUv;
    varying vec3 vPos;
    uniform float uTiempo;
    uniform vec3 uSol;
    uniform vec3 uCielo;
    uniform vec3 uAmarillo;

    float onda(vec2 p, float t) {
      return sin(p.x * 0.35 + t * 0.6) * 0.5 + sin(p.y * 0.21 - t * 0.4) * 0.5;
    }

    void main() {
      vec2 p = vPos.xz;
      float w = onda(p * 0.8, uTiempo) * 0.5 + onda(p * 2.3, uTiempo * 1.7) * 0.25;
      vec3 n = normalize(vec3(w * 0.06, 1.0, w * 0.045));
      vec3 v = normalize(cameraPosition - vPos);

      // fresnel
      float f = pow(1.0 - max(dot(n, v), 0.0), 2.2);

      // reflejo del cielo
      vec3 r = reflect(-v, n);
      vec3 cieloRefl = mix(uCielo, uAmarillo, pow(clamp(1.0 - abs(r.y), 0.0, 1.0), 3.0));

      // brillo del sol
      float spec = pow(max(dot(r, normalize(uSol)), 0.0), 180.0);
      float camino = pow(max(dot(r, normalize(uSol)), 0.0), 12.0) * 0.25;

      vec3 col = mix(vec3(0.07, 0.14, 0.17), cieloRefl, clamp(0.25 + f * 0.9, 0.0, 1.0));
      col += uAmarillo * spec * 2.4;
      col += uAmarillo * camino;
      gl_FragColor = vec4(col, 1.0);
    }
  `,
});

const agua = new THREE.Mesh(new THREE.PlaneGeometry(11000, SITIO.orillaOpuestaM + 10, 1, 1), matAgua);
agua.rotation.x = -Math.PI / 2;
agua.position.set(0, SITIO.cotaAgua, -(SITIO.orillaM + SITIO.orillaOpuestaM * 0.5));
grupoSitio.add(agua);

// orilla opuesta (Encarnacion)
function construirOrillaOpuesta() {
  const c = new Constructor();
  const z0 = -(SITIO.orillaM + SITIO.orillaOpuestaM);
  // franja de tierra de la otra costa
  c.prisma(
    [
      [-6000, z0],
      [6000, z0],
      [6000, z0 - 2600],
      [-6000, z0 - 2600],
    ],
    SITIO.cotaAgua - 2,
    9,
    0x55633f,
    0x5f6d47
  );
  grupoSitio.add(c.build(materialVertices({ roughness: 1 })));
}
construirOrillaOpuesta();

// ============================================================ BARRIO REAL (OpenStreetMap)
async function cargarBarrio() {
  const r = await fetch('./datos/barrio.json');
  const j = await r.json();
  const c = new Constructor();

  const paleta = [0xd9d2c5, 0xcfc6b8, 0xe2dccf, 0xc8bfae, 0xb9b3a6, 0xd6c8b4, 0xbfae98];

  for (const b of j.edificios) {
    const pts = b.p.map(([x, z]) => [x, z]);
    if (pts.length < 3) continue;
    let cx = 0;
    let cz = 0;
    for (const p of pts) {
      cx += p[0];
      cz += p[1];
    }
    cx /= pts.length;
    cz /= pts.length;
    // achatado: el barrio no necesita detalle fino
    const simple = pts.filter((_, i) => i % 1 === 0);
    const col = paleta[Math.floor(Math.abs(cx * 7919 + cz * 104729)) % paleta.length];
    // los edificios altos, mas claros
    const cc = b.h > 15 ? 0xe6e2da : col;
    c.prisma(simple, 0, b.h, cc, 0x8d8578);
  }
  const malla = c.build(materialVertices({ roughness: 0.95, metalness: 0.02 }));
  malla.castShadow = false;
  malla.receiveShadow = true;
  grupoSitio.add(malla);

  // vias como cintas oscuras
  const cv = new Constructor();
  for (const v of j.vias) {
    if (!v.p || v.p.length < 2) continue;
    const ancho = v.k === 'secondary' ? 9 : v.k === 'residential' ? 6 : 2.5;
    for (let i = 0; i < v.p.length - 1; i++) {
      const [x1, z1] = v.p[i];
      const [x2, z2] = v.p[i + 1];
      cv.muro(x1, z1, x2, z2, ancho, 0.02, 0.04, v.k === 'footway' ? 0x6d6a62 : 0x3c3b39);
    }
  }
  grupoSitio.add(cv.build(materialVertices({ roughness: 1 })));
  return j;
}

// ============================================================ ENCARNACION REAL (OSM)
async function cargarEncarnacion() {
  const r = await fetch('./datos/encarnacion.json');
  const j = await r.json();
  const c = new Constructor();
  const baseY = SITIO.cotaAgua + 7;
  let n = 0;
  for (const b of j.edificios) {
    if (b.p.length < 3) continue;
    // descarta lo que queda fuera del campo visual (detras del edificio)
    const cz = b.p.reduce((a, p) => a + p[1], 0) / b.p.length;
    const cx = b.p.reduce((a, p) => a + p[0], 0) / b.p.length;
    if (cz > -1750) continue;
    if (Math.abs(cx) > 5200) continue;
    const alto = b.h;
    const col = alto > 25 ? 0xdfe4ea : alto > 12 ? 0xcbd0d4 : 0xc2c0b8;
    c.prisma(b.p, baseY, alto, col, 0x9a9a94);
    n++;
  }
  const m = c.build(materialVertices({ roughness: 1 }));
  m.castShadow = false;
  m.receiveShadow = false;
  grupoSitio.add(m);
  console.log('Encarnacion: ' + n + ' edificios');
}


// ============================================================ EL EDIFICIO
const alturaBase = DEPTO.piso * DEPTO.alturaEntrepiso;
const grupoTorre = new THREE.Group();
escena.add(grupoTorre);

function construirTorre() {
  const c = new Constructor();
  const W = 29.31;
  const D = 17.4;
  const H = DEPTO.alturaEntrepiso;
  const e = 0.28;
  // la fachada NE coincide con el vidriado del balcon: la torre termina ahi
  const Z0 = -2.8;

  for (let i = 0; i < 13; i++) {
    const y = i * H;
    c.prisma(
      [
        [-W / 2, -D / 2 + Z0],
        [W / 2, -D / 2 + Z0],
        [W / 2, D / 2 + Z0],
        [-W / 2, D / 2 + Z0],
      ],
      y - 0.22,
      0.22,
      0xc9c2b6,
      0xc9c2b6
    );
    c.muro(-W / 2 + e / 2, -D / 2 + Z0 + e / 2, W / 2 - e / 2, -D / 2 + Z0 + e / 2, e, y, H - 0.22, 0xdcd6ca);
    c.muro(W / 2 - e / 2, -D / 2 + Z0 + e / 2, W / 2 - e / 2, D / 2 + Z0 - e / 2, e, y, H - 0.22, 0xdcd6ca);
    c.muro(W / 2 - e / 2, D / 2 + Z0 - e / 2, -W / 2 + e / 2, D / 2 + Z0 - e / 2, e, y, H - 0.22, 0xe4ded2);
    c.muro(-W / 2 + e / 2, D / 2 + Z0 - e / 2, -W / 2 + e / 2, -D / 2 + Z0 + e / 2, e, y, H - 0.22, 0xdcd6ca);
  }
  c.prisma(
    [
      [-W / 2, -D / 2 + Z0],
      [W / 2, -D / 2 + Z0],
      [W / 2, D / 2 + Z0],
      [-W / 2, D / 2 + Z0],
    ],
    13 * H - 0.22,
    0.3,
    0xbfb8ac,
    0xbfb8ac
  );
  grupoTorre.add(c.build(materialVertices({ roughness: 0.9 })));
}
construirTorre();
grupoTorre.rotation.y = giroEdificio;

// ============================================================ INTERIOR
const grupoInterior = new THREE.Group();
escena.add(grupoInterior);
grupoInterior.rotation.y = giroEdificio;
grupoInterior.position.set(0, alturaBase, 0);

let datosInterior = null;

async function cargarInterior() {
  const r = await fetch('./datos/interior_A.json');
  datosInterior = await r.json();
  return datosInterior;
}

function construirInterior(datos) {
  const c = new Constructor();
  const H = datos.alto;
  const aMuros = 0.14;

  // coordenadas locales: x este, z hacia el balcon (norte)
  // se centra la caja en el origen
  const w = datos.ancho;
  const d = datos.profundidad;
  const ox = -w / 2;
  const oz = -d / 2;

  const segs = datos.segmentos;
  for (const s of segs) {
    const [x1, z1, x2, z2] = s;
    const ax = x1 + ox;
    const az = z1 + oz;
    const bx = x2 + ox;
    const bz = z2 + oz;
    const capa = (s[4] || '').toLowerCase();
    // el perimetro del balcon es baranda, no muro
    const esBaranda = capa.includes('pisos') || capa.includes('en vista') || capa.includes('0.05');
    const alto = esBaranda ? 1.05 : H;
    const mex = esBaranda ? 0.10 : aMuros;
    c.muro(ax, az, bx, bz, mex, 0, alto, esBaranda ? 0x8fa3b0 : 0xf2eee7);
  }

  // losa de piso
  c.prisma(
    [
      [ox - 0.3, oz - 0.3],
      [ox + w + 0.3, oz - 0.3],
      [ox + w + 0.3, oz + d + 0.3],
      [ox - 0.3, oz + d + 0.3],
    ],
    -0.12,
    0.12,
    0xcfc7bb,
    0xcfc7bb
  );

  // cielorraso
  if (!SIN_TECHO) c.prisma(
    [
      [ox - 0.3, oz - 0.3],
      [ox + w + 0.3, oz - 0.3],
      [ox + w + 0.3, oz + d + 0.3],
      [ox - 0.3, oz + d + 0.3],
    ],
    H,
    0.12,
    0xf6f3ec,
    0xf6f3ec
  );

  const malla = c.build(materialVertices({ roughness: 0.92 }));
  grupoInterior.add(malla);

  // piso de porcelanato calido
  const geoPiso = new THREE.PlaneGeometry(datos.ancho + 0.6, datos.profundidad + 0.6);
  const matPiso = new THREE.MeshStandardMaterial({
    color: 0xd8cbb8,
    roughness: 0.32,
    metalness: 0.02,
  });
  const piso = new THREE.Mesh(geoPiso, matPiso);
  piso.rotation.x = -Math.PI / 2;
  piso.position.set(0, 0.015, 0);
  piso.receiveShadow = true;
  grupoInterior.add(piso);

  return { ancho: w, prof: d, ox, oz, alto: H };
}

// ============================================================ MOBILIARIO
function construirMobiliario(box) {
  const c = new Constructor();
  const { ox, oz, ancho, prof } = box;

  const MADERA = 0x7a5230;
  const MADERA_CLARA = 0xa9805a;
  const BLANCO = 0xece7de;
  const GRIS = 0x6f6b66;
  const NEGRO = 0x2b2a28;
  const TELA = 0xcfc3b2;

  // --- zonas: el balcon esta en +z (norte)
  const frente = oz + prof; // borde del balcon
  const socialZ = oz + prof - DEPTO.balconFondo;

  // LIVING (izquierda, junto al vidriado)
  c.caja(ox + 3.1, 0.42, socialZ - 1.2, 2.6, 0.42, 1.0, TELA);
  c.caja(ox + 3.1, 0.75, socialZ - 1.2, 2.4, 0.32, 0.85, TELA);
  c.caja(ox + 3.1, 0.22, socialZ - 0.35, 1.2, 0.44, 0.7, MADERA_CLARA);
  // mueble TV
  c.caja(ox + 0.45, 0.35, socialZ - 1.2, 0.4, 0.7, 2.4, MADERA);
  c.caja(ox + 0.3, 1.55, socialZ - 1.2, 0.12, 0.9, 1.7, NEGRO);

  // COMEDOR (centro)
  c.caja(ox + 7.0, 0.74, socialZ - 1.3, 2.4, 0.08, 1.05, MADERA_CLARA);
  for (const [dx, dz] of [[-1.0, -0.5], [1.0, -0.5], [-1.0, 0.5], [1.0, 0.5]]) {
    c.caja(ox + 7.0 + dx, 0.37, socialZ - 1.3 + dz, 0.12, 0.74, 0.12, MADERA);
  }
  for (const [dx, dz] of [[-1.5, -0.55], [1.5, -0.55], [-1.5, 0.55], [1.5, 0.55]]) {
    c.caja(ox + 7.0 + dx, 0.45, socialZ - 1.3 + dz, 0.45, 0.9, 0.45, TELA);
  }

  // COCINA (derecha) — isla y mesada
  c.caja(ox + 10.6, 0.45, socialZ - 1.0, 0.9, 0.9, 3.0, BLANCO);
  c.caja(ox + 10.6, 0.93, socialZ - 1.0, 1.02, 0.06, 3.1, 0xe8e4dc);
  c.caja(ox + ancho - 0.35, 0.45, socialZ - 1.0, 0.6, 0.9, 3.4, MADERA_CLARA);
  // alacena alta
  c.caja(ox + ancho - 0.3, 2.15, socialZ - 1.0, 0.5, 0.7, 3.0, BLANCO);

  // BALCON: parrilla y mesa exterior
  c.caja(ox + 10.9, 0.9, frente - 0.55, 1.8, 1.8, 1.6, GRIS);
  c.caja(ox + 10.9, 1.85, frente - 0.55, 1.8, 0.12, 1.6, NEGRO);
  c.caja(ox + 2.8, 0.38, frente - 1.35, 2.0, 0.06, 0.9, MADERA);
  for (const [dx, dz] of [[-0.8, -0.35], [0.8, -0.35], [-0.8, 0.35], [0.8, 0.35]]) {
    c.caja(ox + 2.8 + dx, 0.22, frente - 1.35 + dz, 0.4, 0.44, 0.4, 0x8c8578);
  }
  // vegetacion
  for (const [dx, dz, r] of [[1.0, -0.5, 0.45], [6.5, -0.45, 0.35], [12.2, -0.6, 0.4]]) {
    c.caja(ox + dx, 0.3, frente - 1.2 + dz, r, 0.6, r, 0x7d5a3c);
    c.caja(ox + dx, 0.95, frente - 1.2 + dz, r * 1.7, 0.7, r * 1.7, 0x3f5a34);
  }

  // DORMITORIO PRINCIPAL (fondo)
  c.caja(ox + 3.0, 0.3, oz + 3.0, 2.0, 0.5, 2.2, TELA);
  c.caja(ox + 3.0, 0.62, oz + 2.4, 2.0, 0.2, 0.7, 0xefeae2);
  c.caja(ox + 3.0, 1.05, oz + 1.95, 2.0, 0.9, 0.16, MADERA);

  // aberturas: vidriado del balcon
  const vidrio = new THREE.MeshPhysicalMaterial({
    color: 0xdfeaf2,
    transparent: true,
    opacity: 0.16,
    roughness: 0.06,
    metalness: 0,
    transmission: 0.9,
    thickness: 0.02,
    side: THREE.DoubleSide,
  });
  const anchoVidrio = ancho - 2.6;
  const v = new THREE.Mesh(new THREE.PlaneGeometry(anchoVidrio, DEPTO.alturaLibre - 0.1), vidrio);
  v.position.set(ox + 0.4 + anchoVidrio / 2, (DEPTO.alturaLibre - 0.1) / 2 + 0.06, socialZ + 0.02);
  grupoInterior.add(v);

  // baranda de vidrio del balcon
  const baranda = new THREE.Mesh(new THREE.PlaneGeometry(ancho - 1.2, 1.05), vidrio.clone());
  baranda.material.opacity = 0.22;
  baranda.position.set(ox + 0.6 + (ancho - 1.2) / 2, 0.55, frente - 0.18);
  grupoInterior.add(baranda);

  const malla = c.build(materialVertices({ roughness: 0.75 }));
  grupoInterior.add(malla);
}



// ============================================================ SOL DINAMICO
const TABLA_SOL = [
  { h: 17.5, alt: 17.7, az: 267.0 },
  { h: 18.0, alt: 11.1, az: 263.7 },
  { h: 18.33, alt: 6.7, az: 261.5 },
  { h: 18.67, alt: 2.3, az: 259.3 },
  { h: 19.0, alt: -2.1, az: 257.0 },
];

function fijarSol(hora) {
  let a = TABLA_SOL[0];
  let b = TABLA_SOL[TABLA_SOL.length - 1];
  for (let i = 0; i < TABLA_SOL.length - 1; i++) {
    if (hora >= TABLA_SOL[i].h && hora <= TABLA_SOL[i + 1].h) {
      a = TABLA_SOL[i];
      b = TABLA_SOL[i + 1];
      break;
    }
  }
  const f = b.h === a.h ? 0 : (hora - a.h) / (b.h - a.h);
  const alt = a.alt + (b.alt - a.alt) * f;
  const az = a.az + (b.az - a.az) * f;

  SITIO.solAzimut = az;
  SITIO.solAltura = alt;

  const dir = new THREE.Vector3(
    Math.sin(AZ(az)) * Math.cos(AZ(alt)),
    Math.sin(AZ(alt)),
    -Math.cos(AZ(az)) * Math.cos(AZ(alt))
  ).normalize();

  solDir.copy(dir);
  uniformsCielo.uSol.value.copy(dir);
  uniformsCielo.uAlturaSol.value = alt;
  uniformAgua.uSol.value.copy(dir);

  // el sol se apaga a medida que baja
  const factor = THREE.MathUtils.clamp((alt + 2.0) / 14.0, 0, 1);
  luzSol.intensity = 3.6 * factor;
  luzSol.color.setRGB(1.0, 0.72 + 0.16 * factor, 0.48 + 0.25 * factor);
  luzCielo.intensity = 0.75 + 0.5 * (1 - factor);

  luzSol.position.copy(dir.clone().multiplyScalar(60)).add(new THREE.Vector3(0, alturaBase, 0));
}

function aMundo(v) {
  return v
    .clone()
    .applyAxisAngle(new THREE.Vector3(0, 1, 0), giroEdificio)
    .add(new THREE.Vector3(0, alturaBase, 0));
}

document.addEventListener('cambiar-hora', (e) => fijarSol(e.detail));

let vistaExterior = false;
document.addEventListener('vista-exterior', () => {
  vistaExterior = !vistaExterior;
  const dir = new THREE.Vector3(Math.sin(AZ(47.1)), 0, -Math.cos(AZ(47.1)));
  const destino = vistaExterior
    ? { p: dir.clone().multiplyScalar(120).add(new THREE.Vector3(0, 52, 0)), t: new THREE.Vector3(0, alturaBase, 0) }
    : { p: aMundo(new THREE.Vector3(-5.5, 1.7, 2.0)), t: aMundo(new THREE.Vector3(2, 1.5, 4)) };
  animacionRuta = {
    puntos: [destino],
    desde: { p: camara.position.clone(), t: controles.target.clone() },
    t0: performance.now(),
    dur: 2600,
  };
});


// ============================================================ STILLS Y PROFUNDIDAD
const POSES = {
  1: { n: 'ingreso', p: [0.3, 1.62, -1.9], t: [0.4, 1.50, 3.6], fov: 58 },
  2: { n: 'cocina',  p: [1.0, 1.62, 2.9],  t: [-2.2, 1.42, 5.4], fov: 55 },
  3: { n: 'social',  p: [-1.6, 1.62, 1.2], t: [2.0, 1.44, 6.2], fov: 60 },
  4: { n: 'balcon',  p: [-0.4, 1.64, 6.05], t: [0.9, 1.56, 16.0], fov: 58 },
  5: { n: 'suite',   p: [1.1, 1.58, -6.7], t: [4.2, 1.26, -4.2], fov: 56 },
  6: { n: 'bano',    p: [-2.9, 1.55, -5.6], t: [1.0, 1.14, -4.0], fov: 56 },
};

const matProfundidad = new THREE.ShaderMaterial({
  uniforms: { uNear: { value: 0.2 }, uFar: { value: 90.0 } },
  vertexShader: `
    varying float vZ;
    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      vZ = -mv.z;
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: `
    varying float vZ;
    uniform float uNear;
    uniform float uFar;
    void main() {
      float d = clamp((vZ - uNear) / (uFar - uNear), 0.0, 1.0);
      gl_FragColor = vec4(vec3(1.0 - d), 1.0);
    }`,
});

function aplicarStill() {
  const n = parseInt(PARAMS.get('still') || '0', 10);
  const pose = POSES[n];
  if (!pose) return false;
  camara.fov = pose.fov;
  camara.updateProjectionMatrix();
  camara.position.copy(aMundo(new THREE.Vector3(pose.p[0], pose.p[1], pose.p[2])));
  controles.target.copy(aMundo(new THREE.Vector3(pose.t[0], pose.t[1], pose.t[2])));
  controles.update();
  if (PARAMS.has('depth')) escena.overrideMaterial = matProfundidad;
  return true;
}

// ============================================================ ARRANQUE
let box = null;
(async function iniciar() {
  try {
    await cargarBarrio();
  } catch (e) {
    console.warn('sin datos de barrio', e);
  }
  if (!LIGERO) {
    try {
      await cargarEncarnacion();
    } catch (e) {
      console.warn('sin Encarnacion', e);
    }
  }
  try {
    const d = await cargarInterior();
    box = construirInterior(d);
    construirMobiliario(box);
  } catch (e) {
    console.warn('sin interior', e);
  }
  fijarSol(18.33);
  lucesInteriores();

  const vista = PARAMS.get('vista');
  if (vista === 'planta') grupoTorre.visible = false;
  if (vista === 'planta') {
    camara.position.set(0, alturaBase + 26, 0.01);
    controles.target.set(0, alturaBase, 0);
  } else if (vista === 'exterior') {
    const d = new THREE.Vector3(Math.sin(AZ(47.1)), 0, -Math.cos(AZ(47.1)));
    camara.position.copy(d.multiplyScalar(110)).add(new THREE.Vector3(0, alturaBase + 18, 0));
    controles.target.set(0, alturaBase, 0);
  } else if (vista === 'balcon') {
    camara.position.copy(aMundo(new THREE.Vector3(-1.2, 1.65, 6.4)));
    controles.target.copy(aMundo(new THREE.Vector3(-0.6, 1.50, 15.0)));
  }
  // posicion inicial dentro del departamento (solo si no se pidio una vista)
  if (!vista && !aplicarStill()) {
    camara.position.copy(aMundo(new THREE.Vector3(-3.0, 1.65, 0.6)));
    controles.target.copy(aMundo(new THREE.Vector3(0.8, 1.45, 6.6)));
  }
  controles.update();
  UI.estado('Escena lista · arrastra para recorrer');
  animar();
})();

// ============================================================ LUCES INTERIORES
function lucesInteriores() {
  const puntos = [
    [-4.5, 2.35, 3.5, 0xffc89a, 12],
    [-1.0, 2.35, 5.0, 0xffc89a, 10],
    [3.5, 2.35, 5.0, 0xffcf9f, 10],
    [6.5, 2.35, 3.0, 0xffc89a, 9],
  ];
  for (const [x, y, z, col, inten] of puntos) {
    const l = new THREE.PointLight(col, inten, 9, 2);
    l.position.set(x, y, z);
    grupoInterior.add(l);
  }
}

// ============================================================ RECORRIDO
const RUTAS = {
  balcon: {
    nombre: 'Balcón · vista al río',
    puntos: [
      { p: new THREE.Vector3(-1.5, 1.65, 9.5), t: new THREE.Vector3(0.5, 1.5, 14) },
      { p: new THREE.Vector3(2.0, 1.7, 13.2), t: new THREE.Vector3(6, 1.4, 30) },
    ],
  },
  social: {
    nombre: 'Living · comedor · cocina',
    puntos: [
      { p: new THREE.Vector3(-5.0, 1.7, 6.0), t: new THREE.Vector3(4, 1.3, 8) },
      { p: new THREE.Vector3(0, 1.7, 5.5), t: new THREE.Vector3(8, 1.3, 9) },
    ],
  },
  completo: {
    nombre: 'Recorrido completo',
    puntos: [
      { p: new THREE.Vector3(-5.5, 1.7, 2.0), t: new THREE.Vector3(2, 1.5, 4) },
      { p: new THREE.Vector3(-4.5, 1.7, 5.6), t: new THREE.Vector3(3, 1.4, 8) },
      { p: new THREE.Vector3(0.5, 1.7, 7.2), t: new THREE.Vector3(8, 1.4, 10) },
      { p: new THREE.Vector3(4.0, 1.7, 11.8), t: new THREE.Vector3(10, 1.3, 24) },
    ],
  },
};

// ============================================================ UI
const PARAMS = new URLSearchParams(location.search);
const LIGERO = PARAMS.has('ligero');
const SIN_TECHO = PARAMS.has('sintecho') || PARAMS.get('vista') === 'planta';
if (LIGERO) renderer.shadowMap.enabled = false;

const UI = {
  estado(txt) {
    const e = document.getElementById('estado');
    if (e) e.textContent = txt;
  },
};

document.querySelectorAll('[data-ruta]').forEach((b) => {
  b.addEventListener('click', () => iniciarRuta(b.dataset.ruta));
});

let animacionRuta = null;
function iniciarRuta(nombre) {
  const ruta = RUTAS[nombre];
  if (!ruta) return;
  const base = grupoInterior.position;
  const puntos = ruta.puntos.map((k) => ({
    p: k.p.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), giroEdificio).add(base),
    t: k.t.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), giroEdificio).add(base),
  }));
  animacionRuta = {
    puntos,
    desde: { p: camara.position.clone(), t: controles.target.clone() },
    t0: performance.now(),
    dur: 4200,
  };
  UI.estado(ruta.nombre);
}

// ============================================================ LOOP
const reloj = new THREE.Clock();
function animar() {
  requestAnimationFrame(animar);
  const dt = reloj.getDelta();
  uniformAgua.uTiempo.value += dt;

  if (animacionRuta) {
    const t = Math.min(1, (performance.now() - animacionRuta.t0) / animacionRuta.dur);
    const e = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
    const destino = animacionRuta.puntos[animacionRuta.puntos.length - 1];
    camara.position.lerpVectors(animacionRuta.desde.p, destino.p, e);
    controles.target.lerpVectors(animacionRuta.desde.t, destino.t, e);
    if (t >= 1) animacionRuta = null;
  }

  controles.update();
  renderer.render(escena, camara);
}

window.addEventListener('resize', () => {
  camara.aspect = window.innerWidth / window.innerHeight;
  camara.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
