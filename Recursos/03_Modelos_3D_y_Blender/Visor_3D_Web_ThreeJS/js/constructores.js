/**
 * Constructores de geometria para la escena de Torre Edmond.
 * Todo se acumula en buffers unicos para minimizar draw calls (iGPU).
 */
import * as THREE from 'three';

/** Acumula triangulos con posicion, normal y color. */
export class Constructor {
  constructor() {
    this.pos = [];
    this.nor = [];
    this.col = [];
  }

  tri(a, b, c, normal, color) {
    this.pos.push(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z);
    for (let i = 0; i < 3; i++) this.nor.push(normal.x, normal.y, normal.z);
    for (let i = 0; i < 3; i++) this.col.push(color.r, color.g, color.b);
  }

  quad(a, b, c, d, normal, color) {
    this.tri(a, b, c, normal, color);
    this.tri(a, c, d, normal, color);
  }

  /** Prisma vertical a partir de un poligono en planta [[x,z],...]. */
  prisma(puntos, y0, alto, color, colorTecho) {
    let area = 0;
    for (let i = 0; i < puntos.length; i++) {
      const a = puntos[i];
      const b = puntos[(i + 1) % puntos.length];
      area += a[0] * b[1] - b[0] * a[1];
    }
    if (area < 0) puntos = [...puntos].reverse();
    const n = puntos.length;
    const c = new THREE.Color(color);
    const ct = new THREE.Color(colorTecho !== undefined ? colorTecho : color);

    // caras laterales
    for (let i = 0; i < n; i++) {
      const p = puntos[i];
      const q = puntos[(i + 1) % n];
      const dx = q[0] - p[0];
      const dz = q[1] - p[1];
      const len = Math.hypot(dx, dz);
      if (len < 1e-4) continue;
      const nx = dz / len;
      const nz = -dx / len;
      const nrm = new THREE.Vector3(nx, 0, nz);
      const a = new THREE.Vector3(p[0], y0, p[1]);
      const b = new THREE.Vector3(q[0], y0, q[1]);
      const cc = new THREE.Vector3(q[0], y0 + alto, q[1]);
      const d = new THREE.Vector3(p[0], y0 + alto, p[1]);
      this.quad(a, b, cc, d, nrm, c);
    }

    // techo (triangulacion por orejas de Three)
    const contorno = puntos.map((p) => new THREE.Vector2(p[0], p[1]));
    let caras = [];
    try {
      caras = THREE.ShapeUtils.triangulateShape(contorno, []);
    } catch (e) {
      caras = [];
    }
    const arriba = new THREE.Vector3(0, 1, 0);
    for (const f of caras) {
      const a = new THREE.Vector3(contorno[f[0]].x, y0 + alto, contorno[f[0]].y);
      const b = new THREE.Vector3(contorno[f[1]].x, y0 + alto, contorno[f[1]].y);
      const cc = new THREE.Vector3(contorno[f[2]].x, y0 + alto, contorno[f[2]].y);
      this.tri(a, cc, b, arriba, ct);
    }
  }

  /** Caja alineada a un segmento (para muros). */
  muro(x1, z1, x2, z2, grosor, y0, alto, color) {
    const dx = x2 - x1;
    const dz = z2 - z1;
    const len = Math.hypot(dx, dz);
    if (len < 1e-4) return;
    const ux = dx / len;
    const uz = dz / len;
    const px = -uz * grosor * 0.5;
    const pz = ux * grosor * 0.5;
    const poly = [
      [x1 + px, z1 + pz],
      [x2 + px, z2 + pz],
      [x2 - px, z2 - pz],
      [x1 - px, z1 - pz],
    ];
    this.prisma(poly, y0, alto, color);
  }

  /** Caja generica con centro y tamaño. */
  caja(cx, cy, cz, sx, sy, sz, color, giro = 0) {
    const hx = sx / 2;
    const hz = sz / 2;
    const cos = Math.cos(giro);
    const sin = Math.sin(giro);
    const pts = [
      [-hx, -hz],
      [hx, -hz],
      [hx, hz],
      [-hx, hz],
    ].map(([x, z]) => [cx + x * cos - z * sin, cz + x * sin + z * cos]);
    this.prisma(pts, cy - sy / 2, sy, color);
  }

  build(material) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3));
    const m = new THREE.Mesh(g, material);
    m.castShadow = true;
    m.receiveShadow = true;
    return m;
  }
}

/** Material estandar con colores por vertice. */
export function materialVertices(opciones = {}) {
  return new THREE.MeshStandardMaterial(
    Object.assign(
      {
        vertexColors: true,
        roughness: 0.85,
        metalness: 0.0,
      },
      opciones
    ),
  );
}
