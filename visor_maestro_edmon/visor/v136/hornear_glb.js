// V155 · Exportador GLB 2.0 binario optimizado para hornear la escena estática consolidada (cero dependencia de Blender).
// Conserva coordenadas glTF exactas, nombres de materiales originales, fusiona geometrías por material (<= 80 primitivas),
// deduplica texturas por hash y usa JPEG para texturas opacas / PNG para texturas con transparencia.
import * as THREE from 'three';

function align4(n) { return (n + 3) & ~3; }

function fnv1a(u8) {
  let h = 0x811c9dc5;
  for (let i = 0; i < u8.length; i++) { h ^= u8[i]; h = Math.imul(h, 0x01000193); }
  return (h >>> 0).toString(16).padStart(8, '0') + '_' + u8.length;
}

async function texToEncodedBytes(tex, needsAlpha) {
  const img = tex && tex.image;
  if (!img) return null;
  let w = img.width || img.naturalWidth || 0;
  let h = img.height || img.naturalHeight || 0;
  if (!w || !h) return null;
  // Tope razonable 1024px para mantener descarga total <= 5 MB con alta definición
  const maxDim = 1024;
  if (w > maxDim || h > maxDim) {
    const sc = maxDim / Math.max(w, h);
    w = Math.round(w * sc); h = Math.round(h * sc);
  }
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  c.getContext('2d').drawImage(img, 0, 0, w, h);
  const mime = needsAlpha ? 'image/png' : 'image/jpeg';
  const blob = await new Promise((res) => c.toBlob(res, mime, needsAlpha ? undefined : 0.86));
  if (!blob) return null;
  return { bytes: new Uint8Array(await blob.arrayBuffer()), mime };
}

/** Determina si un material anónimo opaco sin textura puede agruparse usando COLOR_0 (vertex colors) sin pérdida visual. */
function esCandidatoVC(m) {
  const nm = m.name || '';
  if (nm && !nm.startsWith('Mat_') && !nm.startsWith('M_V155_')) return false;
  if (m.map || m.transparent || (m.alphaTest && m.alphaTest > 0)) return false;
  if (m.emissive && (m.emissive.r > 0.01 || m.emissive.g > 0.01 || m.emissive.b > 0.01) && (m.emissiveIntensity ?? 1) > 0) return false;
  return true;
}

function vcBucketDef(m) {
  const sideTag = m.side === THREE.DoubleSide ? '2' : '1';
  const met = m.metalness ?? 0;
  const rgh = m.roughness ?? 0.85;
  if (met >= 0.55) return { key: `VC_Metal_${sideTag}`, name: `V155_VC_Metal_${sideTag}`, metalness: 0.82, roughness: 0.26, doubleSided: sideTag === '2' };
  if (rgh <= 0.28) return { key: `VC_Gloss_${sideTag}`, name: `V155_VC_Gloss_${sideTag}`, metalness: 0.28, roughness: 0.18, doubleSided: sideTag === '2' };
  if (rgh <= 0.64) return { key: `VC_Satin_${sideTag}`, name: `V155_VC_Satin_${sideTag}`, metalness: 0.10, roughness: 0.48, doubleSided: sideTag === '2' };
  return { key: `VC_Matte_${sideTag}`, name: `V155_VC_Matte_${sideTag}`, metalness: 0.04, roughness: 0.85, doubleSided: sideTag === '2' };
}

/** Clave semántica de material para deduplicar clones equivalentes sin romper nombres canónicos. */
function matBucketKey(m) {
  if (esCandidatoVC(m)) return 'VC:' + vcBucketDef(m).key;
  const nm = m.name || '';
  if (nm && !nm.startsWith('Mat_')) return 'N:' + nm;
  const col = m.color ? m.color.getHexString() : 'ffffff';
  const em = m.emissive ? m.emissive.getHexString() : '000000';
  const r = Math.round((m.roughness ?? 0.85) * 100);
  const mt = Math.round((m.metalness ?? 0) * 100);
  const op = Math.round((m.opacity ?? 1) * 100);
  const tx = m.map ? `${m.map.uuid}:${m.map.repeat?.x || 1},${m.map.repeat?.y || 1}` : '0';
  return `A:${col}_${em}_${r}_${mt}_${op}_${m.side}_${m.alphaTest || 0}_${tx}`;
}

export async function exportarRaicesGLB(raices) {
  const meshes = [];
  const esDin = (o, root) => {
    let c = o;
    while (c && c !== root) {
      if (c.userData && c.userData.dinamico) return true;
      c = c.parent;
    }
    return !!(o.userData && o.userData.dinamico);
  };
  for (const r of raices) {
    if (!r) continue;
    r.updateMatrixWorld(true);
    r.traverse((o) => {
      if (!o.isMesh || !o.visible || !o.geometry || !o.material) return;
      if (esDin(o, r)) return;
      if (Array.isArray(o.material)) return;
      meshes.push(o);
    });
  }

  const binChunks = [];
  let binLen = 0;
  const bufferViews = [];
  const accessors = [];
  const images = [];
  const textures = [];
  const materials = [];
  const matIdxByKey = new Map();
  const imgIdxByHash = new Map();
  const texIdxByKey = new Map();
  const samplers = [{ magFilter: 9729, minFilter: 9987, wrapS: 10497, wrapT: 10497 }];

  const addBufferView = (u8, target) => {
    const pad = align4(binLen) - binLen;
    if (pad) { binChunks.push(new Uint8Array(pad)); binLen += pad; }
    const byteOffset = binLen;
    binChunks.push(u8);
    binLen += u8.byteLength;
    const bv = { buffer: 0, byteOffset, byteLength: u8.byteLength };
    if (target) bv.target = target;
    const idx = bufferViews.length;
    bufferViews.push(bv);
    return idx;
  };

  async function ensureTex(tex, needsAlpha) {
    if (!tex || !tex.image) return null;
    const tKey = `${tex.uuid}_${needsAlpha ? 1 : 0}`;
    if (texIdxByKey.has(tKey)) return texIdxByKey.get(tKey);
    const enc = await texToEncodedBytes(tex, needsAlpha);
    if (!enc) return null;
    const h = fnv1a(enc.bytes) + '_' + enc.mime;
    let imgIdx = imgIdxByHash.get(h);
    if (imgIdx === undefined) {
      const bvIdx = addBufferView(enc.bytes, 0);
      imgIdx = images.length;
      images.push({ bufferView: bvIdx, mimeType: enc.mime });
      imgIdxByHash.set(h, imgIdx);
    }
    const texIdx = textures.length;
    textures.push({ sampler: 0, source: imgIdx });
    texIdxByKey.set(tKey, texIdx);
    return texIdx;
  }

  const matIsVC = [];

  async function ensureMat(m) {
    const key = matBucketKey(m);
    if (matIdxByKey.has(key)) return matIdxByKey.get(key);
    if (esCandidatoVC(m)) {
      const vb = vcBucketDef(m);
      const def = {
        name: vb.name,
        pbrMetallicRoughness: {
          baseColorFactor: [1.0, 1.0, 1.0, 1.0],
          metallicFactor: vb.metalness,
          roughnessFactor: vb.roughness,
        },
        doubleSided: vb.doubleSided,
      };
      const idx = materials.length;
      materials.push(def);
      matIsVC[idx] = true;
      matIdxByKey.set(key, idx);
      return idx;
    }
    const needsAlpha = !!(m.transparent || (m.alphaTest && m.alphaTest > 0));
    const col = m.color ? m.color : new THREE.Color(0xffffff);
    const pbr = {
      baseColorFactor: [col.r, col.g, col.b, m.opacity !== undefined ? m.opacity : 1.0],
      metallicFactor: m.metalness !== undefined ? m.metalness : 0.0,
      roughnessFactor: m.roughness !== undefined ? m.roughness : 0.85,
    };
    const tIdx = await ensureTex(m.map, needsAlpha);
    if (tIdx !== null) {
      const ti = { index: tIdx };
      if (m.map && m.map.repeat && (Math.abs(m.map.repeat.x - 1) > 1e-4 || Math.abs(m.map.repeat.y - 1) > 1e-4)) {
        ti.extensions = { KHR_texture_transform: { scale: [m.map.repeat.x, m.map.repeat.y] } };
      }
      pbr.baseColorTexture = ti;
    }
    const def = {
      name: m.name || `Mat_${materials.length}`,
      pbrMetallicRoughness: pbr,
      doubleSided: m.side === THREE.DoubleSide,
    };
    if (m.emissive && (m.emissive.r > 0 || m.emissive.g > 0 || m.emissive.b > 0) && (m.emissiveIntensity ?? 1) > 0) {
      const ei = m.emissiveIntensity ?? 1;
      def.emissiveFactor = [
        Math.min(1, m.emissive.r * ei),
        Math.min(1, m.emissive.g * ei),
        Math.min(1, m.emissive.b * ei),
      ];
    }
    if (m.alphaTest && m.alphaTest > 0) { def.alphaMode = 'MASK'; def.alphaCutoff = m.alphaTest; }
    else if (m.transparent && (m.opacity ?? 1) < 0.999) { def.alphaMode = 'BLEND'; }

    const idx = materials.length;
    materials.push(def);
    matIsVC[idx] = false;
    matIdxByKey.set(key, idx);
    return idx;
  }

  // Agrupar todas las mallas estáticas por matIdx -> 1 primitiva por material (mínimos draw calls!)
  const byMat = new Map();
  for (const m of meshes) {
    const matIdx = await ensureMat(m.material);
    let arr = byMat.get(matIdx);
    if (!arr) byMat.set(matIdx, arr = []);
    arr.push(m);
  }

  const prims = [];
  let usedTransform = false;
  const tmpV = new THREE.Vector3(), tmpN = new THREE.Vector3(), tmpMat = new THREE.Matrix4(), nMat = new THREE.Matrix3();

  for (const [matIdx, list] of byMat.entries()) {
    if (materials[matIdx]?.pbrMetallicRoughness?.baseColorTexture?.extensions?.KHR_texture_transform) usedTransform = true;

    let totalVerts = 0, totalIdx = 0, anyUv = false;
    for (const m of list) {
      const src = m.geometry, pos = src.attributes.position;
      if (!pos || pos.count < 3) continue;
      const ic = m.isInstancedMesh ? m.count : 1;
      totalVerts += pos.count * ic;
      totalIdx += (src.index ? src.index.count : pos.count) * ic;
      if (src.attributes.uv) anyUv = true;
    }
    if (totalVerts < 3 || totalIdx < 3) continue;

    const useVC = !!matIsVC[matIdx];
    const posOut = new Float32Array(totalVerts * 3);
    const norOut = new Float32Array(totalVerts * 3);
    const uvOut = (!useVC && anyUv) ? new Float32Array(totalVerts * 2) : null;
    const colOut = useVC ? new Float32Array(totalVerts * 3) : null;
    const useU32 = totalVerts > 65535;
    const idxOut = useU32 ? new Uint32Array(totalIdx) : new Uint16Array(totalIdx);
    const minP = [Infinity, Infinity, Infinity], maxP = [-Infinity, -Infinity, -Infinity];

    let vCursor = 0, iCursor = 0;
    for (const m of list) {
      const src = m.geometry, basePos = src.attributes.position;
      if (!basePos || basePos.count < 3) continue;
      const baseNor = src.attributes.normal;
      const baseUv = src.attributes.uv;
      const baseIdx = src.index;
      const isInst = !!m.isInstancedMesh;
      const instCount = isInst ? m.count : 1;
      const vertPerInst = basePos.count;
      const cr = m.material && m.material.color ? m.material.color.r : 1;
      const cg = m.material && m.material.color ? m.material.color.g : 1;
      const cb = m.material && m.material.color ? m.material.color.b : 1;

      for (let ins = 0; ins < instCount; ins++) {
        if (isInst) { m.getMatrixAt(ins, tmpMat); tmpMat.premultiply(m.matrixWorld); }
        else tmpMat.copy(m.matrixWorld);
        nMat.getNormalMatrix(tmpMat);
        const vBase = vCursor;
        for (let i = 0; i < vertPerInst; i++) {
          tmpV.fromBufferAttribute(basePos, i).applyMatrix4(tmpMat);
          const o3 = (vBase + i) * 3;
          posOut[o3] = tmpV.x; posOut[o3 + 1] = tmpV.y; posOut[o3 + 2] = tmpV.z;
          if (tmpV.x < minP[0]) minP[0] = tmpV.x; if (tmpV.x > maxP[0]) maxP[0] = tmpV.x;
          if (tmpV.y < minP[1]) minP[1] = tmpV.y; if (tmpV.y > maxP[1]) maxP[1] = tmpV.y;
          if (tmpV.z < minP[2]) minP[2] = tmpV.z; if (tmpV.z > maxP[2]) maxP[2] = tmpV.z;

          if (baseNor) {
            tmpN.fromBufferAttribute(baseNor, i).applyMatrix3(nMat).normalize();
            norOut[o3] = tmpN.x; norOut[o3 + 1] = tmpN.y; norOut[o3 + 2] = tmpN.z;
          } else {
            norOut[o3] = 0; norOut[o3 + 1] = 1; norOut[o3 + 2] = 0;
          }
          if (colOut) {
            colOut[o3] = cr; colOut[o3 + 1] = cg; colOut[o3 + 2] = cb;
          }
          if (uvOut) {
            const o2 = (vBase + i) * 2;
            uvOut[o2] = baseUv ? baseUv.getX(i) : 0;
            uvOut[o2 + 1] = baseUv ? 1.0 - baseUv.getY(i) : 0;
          }
        }
        if (baseIdx) {
          for (let k = 0; k < baseIdx.count; k++) idxOut[iCursor++] = baseIdx.getX(k) + vBase;
        } else {
          for (let k = 0; k < vertPerInst; k++) idxOut[iCursor++] = k + vBase;
        }
        vCursor += vertPerInst;
      }
    }

    const bvPos = addBufferView(new Uint8Array(posOut.buffer), 34962);
    const accPos = accessors.length;
    accessors.push({ bufferView: bvPos, componentType: 5126, count: totalVerts, type: 'VEC3', min: minP, max: maxP });

    const bvNor = addBufferView(new Uint8Array(norOut.buffer), 34962);
    const accNor = accessors.length;
    accessors.push({ bufferView: bvNor, componentType: 5126, count: totalVerts, type: 'VEC3' });

    const attributes = { POSITION: accPos, NORMAL: accNor };
    if (colOut) {
      const bvCol = addBufferView(new Uint8Array(colOut.buffer), 34962);
      const accCol = accessors.length;
      accessors.push({ bufferView: bvCol, componentType: 5126, count: totalVerts, type: 'VEC3' });
      attributes.COLOR_0 = accCol;
    }
    if (uvOut) {
      const bvUv = addBufferView(new Uint8Array(uvOut.buffer), 34962);
      const accUv = accessors.length;
      accessors.push({ bufferView: bvUv, componentType: 5126, count: totalVerts, type: 'VEC2' });
      attributes.TEXCOORD_0 = accUv;
    }

    const bvIdx = addBufferView(new Uint8Array(idxOut.buffer), 34963);
    const accIdx = accessors.length;
    accessors.push({ bufferView: bvIdx, componentType: useU32 ? 5125 : 5123, count: totalIdx, type: 'SCALAR' });
    prims.push({ attributes, indices: accIdx, material: matIdx });
  }

  const binPad = align4(binLen) - binLen;
  if (binPad) { binChunks.push(new Uint8Array(binPad)); binLen += binPad; }

  const gltf = {
    asset: { version: '2.0', generator: 'TorreEdmon-V155-Horneador' },
    scene: 0,
    scenes: [{ nodes: [0] }],
    nodes: [{ name: 'EscenaHorneada', mesh: 0 }],
    meshes: [{ name: 'MallaHorneada', primitives: prims }],
    materials,
    accessors,
    bufferViews,
    buffers: [{ byteLength: binLen }],
  };
  if (images.length) { gltf.images = images; gltf.textures = textures; gltf.samplers = samplers; }
  if (usedTransform) gltf.extensionsUsed = ['KHR_texture_transform'];

  const jsonBytes = new TextEncoder().encode(JSON.stringify(gltf));
  const jsonPad = align4(jsonBytes.byteLength) - jsonBytes.byteLength;
  const jsonChunkLen = jsonBytes.byteLength + jsonPad;
  const totalLen = 12 + 8 + jsonChunkLen + 8 + binLen;

  const out = new Uint8Array(totalLen);
  const dv = new DataView(out.buffer);
  dv.setUint32(0, 0x46546C67, true);
  dv.setUint32(4, 2, true);
  dv.setUint32(8, totalLen, true);
  dv.setUint32(12, jsonChunkLen, true);
  dv.setUint32(16, 0x4E4F534A, true);
  out.set(jsonBytes, 20);
  for (let i = 0; i < jsonPad; i++) out[20 + jsonBytes.byteLength + i] = 0x20;
  const binStart = 20 + jsonChunkLen;
  dv.setUint32(binStart, binLen, true);
  dv.setUint32(binStart + 4, 0x004E4942, true);
  let ptr = binStart + 8;
  for (const ch of binChunks) { out.set(ch, ptr); ptr += ch.byteLength; }

  return { bytes: out, stats: { prims: prims.length, materials: materials.length, images: images.length, bytes: out.byteLength } };
}
