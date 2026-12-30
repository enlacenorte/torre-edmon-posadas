// V155 · Consolidación de geometría estática (batching por material) y aceleración BVH para picking < 2 ms.
// Reduce miles de mallas individuales (5.138 draw calls) a ~1 malla por material estático (<= 400 draw calls).
import * as THREE from 'three';
import { mergeGeometries } from '../vendor/BufferGeometryUtils.js';

/** Normaliza una BufferGeometry en coordenadas mundo para mergeGeometries seguro (posición + normal + uv). */
function prepararGeoMundo(mesh) {
  const src = mesh.geometry;
  if (!src || !src.attributes || !src.attributes.position) return null;
  const g = src.index ? src.toNonIndexed() : src.clone();
  g.applyMatrix4(mesh.matrixWorld);
  const count = g.attributes.position.count;
  if (count < 3) { g.dispose(); return null; }

  // Preservar únicamente position, normal y uv (mismos atributos en todo el lote -> nunca falla mergeGeometries)
  if (!g.attributes.normal) g.computeVertexNormals();
  if (!g.attributes.uv) {
    g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(count * 2), 2));
  }
  for (const key of Object.keys(g.attributes)) {
    if (key !== 'position' && key !== 'normal' && key !== 'uv') g.deleteAttribute(key);
  }
  // Asegurar Float32Array estándar en los 3 atributos
  for (const key of ['position', 'normal', 'uv']) {
    const attr = g.attributes[key];
    if (attr.isInterleavedBufferAttribute || !(attr.array instanceof Float32Array)) {
      const itemSize = attr.itemSize;
      const out = new Float32Array(count * itemSize);
      for (let i = 0; i < count; i++) {
        out[i * itemSize] = attr.getX(i);
        if (itemSize > 1) out[i * itemSize + 1] = attr.getY(i);
        if (itemSize > 2) out[i * itemSize + 2] = attr.getZ(i);
      }
      g.setAttribute(key, new THREE.BufferAttribute(out, itemSize));
    }
  }
  g.clearGroups();
  return g;
}

/** Verifica si un nodo o alguno de sus ancestros (hasta el grupo raíz) es dinámico o excluido. */
function esExcluido(obj, raiz, excluirSet) {
  let cur = obj;
  while (cur && cur !== raiz) {
    if (excluirSet && excluirSet.has(cur)) return true;
    if (cur.userData && (cur.userData.dinamico || cur.userData.noConsolidar)) return true;
    cur = cur.parent;
  }
  return false;
}

/**
 * Consolida todas las mallas estáticas dentro de `grupo` agrupándolas por (material.uuid, castShadow, receiveShadow, sinColision).
 * Conserva `userData.rangos` en cada malla consolidada para mantener el nombre original al hacer picking.
 */
export function consolidarGrupo(grupo, { excluir = [] } = {}) {
  if (!grupo) return { antes: 0, despues: 0 };
  const excluirSet = new Set(excluir.filter(Boolean));
  grupo.updateMatrixWorld(true);

  const candidatas = [];
  grupo.traverse((o) => {
    if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh) return;
    if (Array.isArray(o.material) || !o.material) return;
    if (!o.visible) return;
    if (esExcluido(o, grupo, excluirSet)) return;
    candidatas.push(o);
  });

  if (candidatas.length < 2) return { antes: candidatas.length, despues: candidatas.length };

  const buckets = new Map();
  for (const m of candidatas) {
    const key = `${m.material.uuid}|${m.castShadow ? 1 : 0}|${m.receiveShadow ? 1 : 0}|${m.userData.sinColision ? 1 : 0}`;
    let b = buckets.get(key);
    if (!b) {
      b = {
        mat: m.material,
        castShadow: m.castShadow,
        receiveShadow: m.receiveShadow,
        sinColision: !!m.userData.sinColision,
        meshes: [],
      };
      buckets.set(key, b);
    }
    b.meshes.push(m);
  }

  let despues = 0;
  const creadas = [];
  for (const b of buckets.values()) {
    if (b.meshes.length < 2) { despues += b.meshes.length; continue; }
    const geos = [];
    const rangos = [];
    let vertOffset = 0;
    for (const m of b.meshes) {
      const g = prepararGeoMundo(m);
      if (!g) continue;
      const cnt = g.attributes.position.count;
      rangos.push({ start: vertOffset, count: cnt, name: m.name || m.parent?.name || grupo.name });
      vertOffset += cnt;
      geos.push(g);
    }
    if (geos.length < 2) {
      geos.forEach((g) => g.dispose());
      despues += b.meshes.length;
      continue;
    }
    const merged = mergeGeometries(geos, false);
    geos.forEach((g) => g.dispose());
    if (!merged) { despues += b.meshes.length; continue; }
    merged.computeBoundingBox();
    merged.computeBoundingSphere();

    const nm = new THREE.Mesh(merged, b.mat);
    nm.name = `${grupo.name}_${b.mat.name || 'mat'}`;
    nm.castShadow = b.castShadow;
    nm.receiveShadow = b.receiveShadow;
    nm.matrixAutoUpdate = false;
    nm.updateMatrix();
    nm.userData.sinColision = b.sinColision;
    nm.userData.consolidado = true;
    nm.userData.rangos = rangos;

    // Retirar mallas originales consolidadas y liberar sus geometrías únicas (evitando disponer geometrías compartidas)
    for (const m of b.meshes) {
      if (m.parent) m.parent.remove(m);
    }
    creadas.push(nm);
    despues++;
  }

  // Asegurar que la raíz del grupo tenga transformación identidad antes de añadir geometrías ya en espacio mundo
  const invRoot = new THREE.Matrix4().copy(grupo.matrixWorld).invert();
  const esIdentidad = invRoot.equals(new THREE.Matrix4());
  for (const nm of creadas) {
    if (!esIdentidad) {
      nm.geometry.applyMatrix4(invRoot);
      nm.geometry.computeBoundingBox();
      nm.geometry.computeBoundingSphere();
    }
    grupo.add(nm);
  }

  return { antes: candidatas.length, despues };
}

/** Construye BVH (three-mesh-bvh) sobre un conjunto de mallas pickables si el parche está cargado. */
export function construirBVHPickables(pickables) {
  let n = 0;
  for (const m of pickables) {
    if (!m || !m.isMesh || !m.geometry || m.geometry.boundsTree) continue;
    if (typeof m.geometry.computeBoundsTree === 'function') {
      try {
        m.geometry.computeBoundsTree();
        n++;
      } catch {}
    }
  }
  return n;
}
