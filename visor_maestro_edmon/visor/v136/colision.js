// Colisión y suelo para la caminata libre (V150). Grilla uniforme de triángulos en planta (XZ).
// Corregido: `paredes()` y `techo()` ahora incluyen `this.big`, y `FLOOR`/`WALL` son mutuamente excluyentes
// para que rampas de cocheras y escaleras nunca empujen hacia atrás al caminante.
// Coordenadas = glTF (x, y arriba, z = -Y canon).

const FLOOR = 1, WALL = 2;

function closest2D(px, pz, ax, az, bx, bz, cx, cz, out) {
  const v0x = cx - ax, v0z = cz - az, v1x = bx - ax, v1z = bz - az, v2x = px - ax, v2z = pz - az;
  const d00 = v0x * v0x + v0z * v0z, d01 = v0x * v1x + v0z * v1z, d11 = v1x * v1x + v1z * v1z;
  const den = d00 * d11 - d01 * d01;
  if (Math.abs(den) > 1e-9) {
    const d02 = v0x * v2x + v0z * v2z, d12 = v1x * v2x + v1z * v2z;
    const u = (d11 * d02 - d01 * d12) / den, v = (d00 * d12 - d01 * d02) / den;
    if (u >= 0 && v >= 0 && u + v <= 1) { out[0] = px; out[1] = pz; return true; }
  }
  let best = Infinity;
  const E = [ax, az, bx, bz, bx, bz, cx, cz, cx, cz, ax, az];
  for (let i = 0; i < 12; i += 4) {
    const sx = E[i], sz = E[i + 1], ex = E[i + 2] - sx, ez = E[i + 3] - sz;
    const l2 = ex * ex + ez * ez;
    let t = l2 > 1e-12 ? ((px - sx) * ex + (pz - sz) * ez) / l2 : 0;
    t = t < 0 ? 0 : t > 1 ? 1 : t;
    const qx = sx + ex * t, qz = sz + ez * t, d = (px - qx) * (px - qx) + (pz - qz) * (pz - qz);
    if (d < best) { best = d; out[0] = qx; out[1] = qz; }
  }
  return false;
}

export class Mundo {
  constructor() { this.cell = 2; this.n = 0; this.grid = new Map(); this.big = []; this.stamp = 0; }

  /** meshes: array de THREE.Mesh con matrixWorld actualizada. filtro(mesh) -> false para ignorar. */
  construir(meshes, filtro, centro, radio) {
    this.grid.clear();
    this.big = [];
    this.stamp = 0;
    let total = 0;
    const usables = [];
    for (const m of meshes) {
      if (filtro && !filtro(m)) continue;
      const g = m.geometry; if (!g || !g.attributes.position) continue;
      usables.push(m); total += g.index ? g.index.count / 3 : g.attributes.position.count / 3;
    }
    this.v = new Float32Array(total * 9); this.nrm = new Float32Array(total * 3);
    this.fl = new Uint8Array(total); this.ymin = new Float32Array(total); this.ymax = new Float32Array(total);
    let n = 0;
    for (const m of usables) {
      m.updateWorldMatrix(true, false); const me = m.matrixWorld.elements;
      const g = m.geometry, pos = g.attributes.position, idx = g.index;
      const cnt = idx ? idx.count : pos.count;
      const get = (i, o) => {
        const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
        this.v[o] = me[0] * x + me[4] * y + me[8] * z + me[12];
        this.v[o + 1] = me[1] * x + me[5] * y + me[9] * z + me[13];
        this.v[o + 2] = me[2] * x + me[6] * y + me[10] * z + me[14];
      };
      for (let t = 0; t < cnt; t += 3) {
        const o = n * 9;
        get(idx ? idx.getX(t) : t, o); get(idx ? idx.getX(t + 1) : t + 1, o + 3); get(idx ? idx.getX(t + 2) : t + 2, o + 6);
        const v = this.v;
        if (centro) {
          const cx = (v[o] + v[o + 3] + v[o + 6]) / 3, cz = (v[o + 2] + v[o + 5] + v[o + 8]) / 3;
          if ((cx - centro[0]) ** 2 + (cz - centro[1]) ** 2 > radio * radio) continue;
        }
        const ux = v[o + 3] - v[o], uy = v[o + 4] - v[o + 1], uz = v[o + 5] - v[o + 2];
        const wx = v[o + 6] - v[o], wy = v[o + 7] - v[o + 1], wz = v[o + 8] - v[o + 2];
        let nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx;
        const L = Math.hypot(nx, ny, nz); if (L < 1e-9) continue;
        nx /= L; ny /= L; nz /= L;
        this.nrm[n * 3] = nx; this.nrm[n * 3 + 1] = ny; this.nrm[n * 3 + 2] = nz;
        // V150: FLOOR y WALL estrictamente separados -> rampas y escaleras nunca empujan hacia atrás
        let f = 0;
        if (ny >= 0.50) f = FLOOR;
        else if (Math.abs(ny) < 0.50) f = WALL;
        this.fl[n] = f;
        this.ymin[n] = Math.min(v[o + 1], v[o + 4], v[o + 7]); this.ymax[n] = Math.max(v[o + 1], v[o + 4], v[o + 7]);
        n++;
      }
    }
    this.n = n; this.seen = new Int32Array(n);
    // Ajustar buffers al tamaño real n para serialización compacta
    if (n < total) {
      this.v = this.v.subarray(0, n * 9).slice();
      this.nrm = this.nrm.subarray(0, n * 3).slice();
      this.fl = this.fl.subarray(0, n).slice();
      this.ymin = this.ymin.subarray(0, n).slice();
      this.ymax = this.ymax.subarray(0, n).slice();
    }
    return this._indexarGrilla();
  }

  _indexarGrilla() {
    this.grid.clear();
    this.big = [];
    this.stamp = 0;
    const n = this.n;
    this.seen = new Int32Array(n);
    const C = this.cell, K = (ix, iz) => (ix + 4096) * 8192 + (iz + 4096);
    for (let t = 0; t < n; t++) {
      // Conservar también techos (ny <= -0.50) en la grilla para techo()
      if (!this.fl[t] && this.nrm[t * 3 + 1] > -0.50) continue;
      const o = t * 9, v = this.v;
      const x0 = Math.min(v[o], v[o + 3], v[o + 6]), x1 = Math.max(v[o], v[o + 3], v[o + 6]);
      const z0 = Math.min(v[o + 2], v[o + 5], v[o + 8]), z1 = Math.max(v[o + 2], v[o + 5], v[o + 8]);
      const ix0 = Math.floor(x0 / C), ix1 = Math.floor(x1 / C), iz0 = Math.floor(z0 / C), iz1 = Math.floor(z1 / C);
      if ((ix1 - ix0 + 1) * (iz1 - iz0 + 1) > 120) { this.big.push(t); continue; }
      for (let ix = ix0; ix <= ix1; ix++) for (let iz = iz0; iz <= iz1; iz++) {
        const k = K(ix, iz); let a = this.grid.get(k); if (!a) this.grid.set(k, a = []); a.push(t);
      }
    }
    this.K = K;
    return { triangulos: n, celdas: this.grid.size, grandes: this.big.length };
  }

  /** V155: serializa la malla de colisión a formato compacto COL2 (solo vértices Float32; normales/flags se recomputan al cargar). */
  serializar() {
    const n = this.n;
    const totalBytes = 16 + n * 9 * 4;
    const buf = new ArrayBuffer(totalBytes);
    const dv = new DataView(buf);
    dv.setUint32(0, 0x324C4F43, true); // 'COL2'
    dv.setUint32(4, n, true);
    dv.setFloat32(8, this.cell, true);
    dv.setUint32(12, 0, true);
    new Float32Array(buf, 16, n * 9).set(this.v.subarray(0, n * 9));
    return buf;
  }

  /** V155: carga directa desde v155_colision.bin (COL1 o COL2). */
  cargarBinario(buf) {
    const dv = new DataView(buf);
    const magic = dv.getUint32(0, true);
    if (magic !== 0x314C4F43 && magic !== 0x324C4F43) throw new Error('Cabecera COL inválida');
    const n = dv.getUint32(4, true);
    this.cell = dv.getFloat32(8, true) || 2;
    this.n = n;
    if (magic === 0x314C4F43) {
      let off = 16;
      this.v = new Float32Array(buf, off, n * 9); off += n * 9 * 4;
      this.nrm = new Float32Array(buf, off, n * 3); off += n * 3 * 4;
      this.ymin = new Float32Array(buf, off, n); off += n * 4;
      this.ymax = new Float32Array(buf, off, n); off += n * 4;
      this.fl = new Uint8Array(buf, off, n);
      return this._indexarGrilla();
    }
    this.v = new Float32Array(buf, 16, n * 9);
    this.nrm = new Float32Array(n * 3);
    this.ymin = new Float32Array(n);
    this.ymax = new Float32Array(n);
    this.fl = new Uint8Array(n);
    const v = this.v;
    for (let t = 0; t < n; t++) {
      const o = t * 9;
      const ux = v[o + 3] - v[o], uy = v[o + 4] - v[o + 1], uz = v[o + 5] - v[o + 2];
      const wx = v[o + 6] - v[o], wy = v[o + 7] - v[o + 1], wz = v[o + 8] - v[o + 2];
      let nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx;
      const L = Math.hypot(nx, ny, nz) || 1;
      nx /= L; ny /= L; nz /= L;
      this.nrm[t * 3] = nx; this.nrm[t * 3 + 1] = ny; this.nrm[t * 3 + 2] = nz;
      this.fl[t] = ny >= 0.50 ? FLOOR : (Math.abs(ny) < 0.50 ? WALL : 0);
      this.ymin[t] = Math.min(v[o + 1], v[o + 4], v[o + 7]);
      this.ymax[t] = Math.max(v[o + 1], v[o + 4], v[o + 7]);
    }
    return this._indexarGrilla();
  }

  _cell(x, z) { return this.grid.get(this.K(Math.floor(x / this.cell), Math.floor(z / this.cell))); }

  /** Altura del suelo más alta <= maxY y >= minY bajo (x,z). -Infinity si no hay. */
  suelo(x, z, maxY, minY) {
    let best = -Infinity; const v = this.v;
    const visit = (t) => {
      if (!(this.fl[t] & FLOOR)) return;
      const o = t * 9;
      const ax = v[o], az = v[o + 2], bx = v[o + 3], bz = v[o + 5], cx = v[o + 6], cz = v[o + 8];
      const d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz); if (Math.abs(d) < 1e-12) return;
      const l1 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d, l2 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d, l3 = 1 - l1 - l2;
      const eps = -0.002; if (l1 < eps || l2 < eps || l3 < eps) return;
      const y = l1 * v[o + 1] + l2 * v[o + 4] + l3 * v[o + 7];
      if (y <= maxY && y >= minY && y > best) best = y;
    };
    const a = this._cell(x, z); if (a) for (let i = 0; i < a.length; i++) visit(a[i]);
    for (let i = 0; i < this.big.length; i++) visit(this.big[i]);
    return best;
  }

  /** Techo más bajo sobre y (hasta maxDist) bajo (x,z): incluye `this.big`. Infinity si no hay. */
  techo(x, z, y, maxDist) {
    let best = Infinity; const v = this.v;
    const visit = (t) => {
      if (this.nrm[t * 3 + 1] > -0.5) return;
      const o = t * 9;
      const ax = v[o], az = v[o + 2], bx = v[o + 3], bz = v[o + 5], cx = v[o + 6], cz = v[o + 8];
      const d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz); if (Math.abs(d) < 1e-12) return;
      const l1 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d, l2 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d, l3 = 1 - l1 - l2;
      if (l1 < 0 || l2 < 0 || l3 < 0) return;
      const yy = l1 * v[o + 1] + l2 * v[o + 4] + l3 * v[o + 7];
      if (yy > y + 0.05 && yy < y + maxDist && yy < best) best = yy;
    };
    const a = this._cell(x, z); if (a) for (let i = 0; i < a.length; i++) visit(a[i]);
    for (let i = 0; i < this.big.length; i++) visit(this.big[i]);
    return best;
  }

  /** Empuja (pos[0]=x, pos[1]=z) fuera de las paredes en la banda vertical [y0,y1] (incluye `this.big`). */
  paredes(pos, y0, y1, r) {
    let hit = false; const out = [0, 0], v = this.v, C = this.cell;
    const check = (t) => {
      if (!(this.fl[t] & WALL) || this.seen[t] === this.stamp) return false;
      this.seen[t] = this.stamp;
      if (this.ymax[t] < y0 || this.ymin[t] > y1) return false;
      const o = t * 9;
      const inside = closest2D(pos[0], pos[1], v[o], v[o + 2], v[o + 3], v[o + 5], v[o + 6], v[o + 8], out);
      let dx = pos[0] - out[0], dz = pos[1] - out[1], d = Math.hypot(dx, dz);
      if (inside || d < 1e-6) { dx = this.nrm[t * 3]; dz = this.nrm[t * 3 + 2]; const l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l; d = 0; }
      else { dx /= d; dz /= d; }
      if (d < r) { pos[0] += dx * (r - d); pos[1] += dz * (r - d); return true; }
      return false;
    };
    for (let it = 0; it < 3; it++) {
      let moved = false; this.stamp++;
      const ix0 = Math.floor((pos[0] - r) / C), ix1 = Math.floor((pos[0] + r) / C), iz0 = Math.floor((pos[1] - r) / C), iz1 = Math.floor((pos[1] + r) / C);
      for (let ix = ix0; ix <= ix1; ix++) for (let iz = iz0; iz <= iz1; iz++) {
        const a = this.grid.get(this.K(ix, iz)); if (!a) continue;
        for (let i = 0; i < a.length; i++) if (check(a[i])) { moved = true; hit = true; }
      }
      for (let i = 0; i < this.big.length; i++) if (check(this.big[i])) { moved = true; hit = true; }
      if (!moved) break;
    }
    return hit;
  }
}
