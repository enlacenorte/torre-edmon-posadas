import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const ROOT_PREFIX = ROOT + path.sep;
const PORT = Number(process.argv[2] || 4177);
const MAX_BODY_BYTES = 120 * 1024 * 1024; // 120 MB cap (suficiente para .dae/.glb Lumion y clips 720p)

const ONEDRIVE_DESK = path.join(os.homedir(), "OneDrive", "Desktop");
const DESKTOP_DIR = path.resolve(fs.existsSync(ONEDRIVE_DESK) ? ONEDRIVE_DESK : path.join(os.homedir(), "Desktop"));
const DESKTOP_PREFIX = DESKTOP_DIR + path.sep;
const PINS_FILE = path.join(ROOT, "canon", "pines_errores_usuario.json");
const TAGS_FILE = path.join(ROOT, "canon", "tags_objetos.json");
const GEO_CANON_FILE = path.join(ROOT, "canon", "geo_canon.json");
// V155 (Fase 4.2): el visor nunca sobrescribe _ground/CANON_DEFINITIVO/* (solo lectura).
// Las propuestas de tags del usuario se guardan en _ground/propuestas/ para promoción manual con compuerta.
const TAGS_PROPUESTAS_DIR = path.resolve(ROOT, "..", "_ground", "propuestas");

const ALLOWED_ORIGINS = new Set([
  `http://127.0.0.1:${PORT}`,
  `http://localhost:${PORT}`,
]);

function loadGeoCanon() {
  try {
    if (fs.existsSync(GEO_CANON_FILE)) {
      return JSON.parse(fs.readFileSync(GEO_CANON_FILE, "utf-8"));
    }
  } catch {}
  return {
    origen: { lat0: -27.35351, lon0: -55.8940528 },
    orientacion: { az_plus_y_deg: 6.85, az_plus_x_deg: 96.85 },
    proyeccion_local: { dx_anchor_m: 7.57, dy_anchor_m: 8.16 },
    altimetria: { z_msnm_pb: 100.70 },
  };
}

function checkWriteSecurity(req, res, requireJson = true) {
  const origin = req.headers.origin;
  if (origin && !ALLOWED_ORIGINS.has(origin)) {
    res.writeHead(403, { "Content-Type": "application/json; charset=utf-8" });
    res.end(JSON.stringify({ ok: false, error: "Origen no autorizado para escritura local" }));
    return false;
  }
  if (requireJson) {
    const ct = String(req.headers["content-type"] || "").toLowerCase();
    if (!ct.includes("application/json")) {
      res.writeHead(415, { "Content-Type": "application/json; charset=utf-8" });
      res.end(JSON.stringify({ ok: false, error: "Content-Type debe ser application/json" }));
      return false;
    }
  }
  return true;
}

function readBody(req, maxBytes = MAX_BODY_BYTES) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let total = 0;
    req.on("data", (c) => {
      total += c.length;
      if (total > maxBytes) { req.destroy(); reject(new Error("Payload excede el límite")); return; }
      chunks.push(c);
    });
    req.on("end", () => resolve(Buffer.concat(chunks)));
    req.on("error", reject);
  });
}

function loadTagsDoc() {
  try {
    if (fs.existsSync(TAGS_FILE)) {
      const parsed = JSON.parse(fs.readFileSync(TAGS_FILE, "utf-8"));
      if (Array.isArray(parsed.tags)) return parsed.tags;
      if (Array.isArray(parsed)) return parsed;
    }
  } catch {}
  return [];
}

function saveTagsDoc(tags) {
  const now = new Date();
  const ymd = now.toISOString().slice(0, 10).replace(/-/g, "");
  const payload = {
    version: "TAGS_V155_2026_12_29",
    updated_at: now.toISOString(),
    descripcion: "Propuesta de tags del visor 3D (promover manualmente a _ground/CANON_DEFINITIVO/04_TAGS_OBJETOS_VISOR.json tras compuerta).",
    total: tags.length,
    tags,
  };
  const json = JSON.stringify(payload, null, 2);
  fs.mkdirSync(path.dirname(TAGS_FILE), { recursive: true });
  fs.writeFileSync(TAGS_FILE, json, "utf-8");
  const propFile = path.join(TAGS_PROPUESTAS_DIR, `tags_visor_${ymd}.json`);
  try {
    fs.mkdirSync(TAGS_PROPUESTAS_DIR, { recursive: true });
    fs.writeFileSync(propFile, json, "utf-8");
  } catch (err) { console.log(`[TAGS] No se pudo guardar propuesta: ${err}`); }
  return { payload, propuesta: propFile };
}

function loadPinsDoc() {
  try {
    if (fs.existsSync(PINS_FILE)) {
      const parsed = JSON.parse(fs.readFileSync(PINS_FILE, "utf-8"));
      if (Array.isArray(parsed.pins)) return parsed.pins;
      if (Array.isArray(parsed)) return parsed;
    }
  } catch {}
  return [];
}

function savePinsDoc(pins) {
  fs.mkdirSync(path.dirname(PINS_FILE), { recursive: true });
  const geo = loadGeoCanon();
  const azY = geo.orientacion?.az_plus_y_deg ?? 6.85;
  const azX = geo.orientacion?.az_plus_x_deg ?? 96.85;
  const payload = {
    version: "V155",
    updated_at: new Date().toISOString(),
    crs_local: `Torre Edmon V155 local_m (+Y fachada río = ${azY} deg NNE, +X fachada calle = ${azX} deg ESE, Z = NPT m)`,
    wgs84_ref: {
      lat0: geo.origen?.lat0 ?? -27.35351,
      lon0: geo.origen?.lon0 ?? -55.8940528,
      z_msnm_pb: geo.altimetria?.z_msnm_pb ?? 100.70,
      az_deg: azY,
      dx_anchor_m: geo.proyeccion_local?.dx_anchor_m ?? 7.57,
      dy_anchor_m: geo.proyeccion_local?.dy_anchor_m ?? 8.16,
    },
    total: pins.length,
    pins,
  };
  fs.writeFileSync(PINS_FILE, JSON.stringify(payload, null, 2), "utf-8");
  return payload;
}

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".mjs": "application/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".glb": "model/gltf-binary",
  ".gltf": "model/gltf+json",
  ".bin": "application/octet-stream",
  ".gz": "application/octet-stream",
  ".wasm": "application/wasm",
  ".ktx2": "image/ktx2",
  ".ico": "image/x-icon",
};

const server = http.createServer(async (req, res) => {
  const urlPath = (req.url || "/").split("?")[0];

  if (req.method === "GET" && urlPath === "/api/pins") {
    res.writeHead(200, { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-cache" });
    res.end(JSON.stringify({ ok: true, file: PINS_FILE, pins: loadPinsDoc() }));
    return;
  }

  if (req.method === "POST" && urlPath === "/api/pins") {
    if (!checkWriteSecurity(req, res, true)) return;
    try {
      const body = JSON.parse((await readBody(req, 5 * 1024 * 1024)).toString("utf-8"));
      const pins = Array.isArray(body.pins) ? body.pins : (Array.isArray(body) ? body : null);
      if (!pins) { res.writeHead(400, { "Content-Type": "application/json; charset=utf-8" }); res.end(JSON.stringify({ ok: false, error: "Formato de pines inválido" })); return; }
      const saved = savePinsDoc(pins);
      console.log(`[PINES_ERROR] ${saved.total} pines guardados en ${PINS_FILE}`);
      res.writeHead(200, { "Content-Type": "application/json; charset=utf-8" });
      res.end(JSON.stringify({ ok: true, count: saved.total, file: PINS_FILE }));
    } catch (err) {
      res.writeHead(400, { "Content-Type": "application/json; charset=utf-8" });
      res.end(JSON.stringify({ ok: false, error: String(err) }));
    }
    return;
  }

  if (req.method === "DELETE" && urlPath === "/api/pins") {
    if (!checkWriteSecurity(req, res, false)) return;
    savePinsDoc([]);
    res.writeHead(200, { "Content-Type": "application/json; charset=utf-8" });
    res.end(JSON.stringify({ ok: true, count: 0, file: PINS_FILE }));
    return;
  }

  if (req.method === "GET" && urlPath === "/api/tags") {
    res.writeHead(200, { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-cache" });
    res.end(JSON.stringify({ ok: true, file: TAGS_FILE, tags: loadTagsDoc() }));
    return;
  }

  if (req.method === "POST" && urlPath === "/api/tags") {
    if (!checkWriteSecurity(req, res, true)) return;
    try {
      const body = JSON.parse((await readBody(req, 5 * 1024 * 1024)).toString("utf-8"));
      const tags = Array.isArray(body.tags) ? body.tags : (Array.isArray(body) ? body : null);
      if (!tags) { res.writeHead(400, { "Content-Type": "application/json; charset=utf-8" }); res.end(JSON.stringify({ ok: false, error: "Formato de tags inválido" })); return; }
      const { payload, propuesta } = saveTagsDoc(tags);
      res.writeHead(200, { "Content-Type": "application/json; charset=utf-8" });
      res.end(JSON.stringify({ ok: true, count: payload.total, file: TAGS_FILE, propuesta }));
    } catch (err) {
      res.writeHead(400, { "Content-Type": "application/json; charset=utf-8" });
      res.end(JSON.stringify({ ok: false, error: String(err) }));
    }
    return;
  }

  if (req.method === "POST" && urlPath === "/api/save-photo") {
    if (!checkWriteSecurity(req, res, true)) return;
    try {
      const body = JSON.parse((await readBody(req, 25 * 1024 * 1024)).toString("utf-8"));
      const dataUrl = String(body.dataUrl || "");
      const m = dataUrl.match(/^data:image\/jpe?g;base64,(.+)$/i);
      if (!m) { res.writeHead(400, { "Content-Type": "application/json" }); res.end(JSON.stringify({ ok: false, error: "Formato JPG inválido" })); return; }
      const now = new Date(), pad = (n) => String(n).padStart(2, "0");
      const stamp = `${now.getFullYear()}${pad(now.getMonth() + 1)}${pad(now.getDate())}_${pad(now.getHours())}${pad(now.getMinutes())}${pad(now.getSeconds())}`;
      const tag = String(body.tag || "vista").replace(/[^a-zA-Z0-9_-]/g, "_").slice(0, 32);
      const fname = `Torre_Edmon_${tag}_${stamp}.jpg`;
      const fullPath = path.resolve(DESKTOP_DIR, fname);
      if (!fullPath.startsWith(DESKTOP_PREFIX)) { res.writeHead(403); res.end("Forbidden"); return; }
      fs.writeFileSync(fullPath, Buffer.from(m[1], "base64"));
      console.log(`[FOTO_JPG] Guardada en Escritorio: ${fullPath}`);
      res.writeHead(200, { "Content-Type": "application/json; charset=utf-8" });
      res.end(JSON.stringify({ ok: true, file: fname, path: fullPath }));
    } catch (err) {
      res.writeHead(500, { "Content-Type": "application/json" });
      res.end(JSON.stringify({ ok: false, error: String(err) }));
    }
    return;
  }

  if (req.method === "POST" && urlPath === "/api/save-clip") {
    if (!checkWriteSecurity(req, res, false)) return;
    try {
      const q = new URL(req.url, "http://localhost").searchParams;
      // Sanitización estricta: sin ".." ni separadores en name ni dir
      const name = path.basename(String(q.get("name") || "clip.webm").replace(/[^a-zA-Z0-9_.-]/g, "_")).replace(/^\.+/, "_").slice(0, 96);
      const dirSeq = String(q.get("dir") || "").replace(/[^a-zA-Z0-9_-]/g, "_").slice(0, 64);
      const buf = await readBody(req, MAX_BODY_BYTES);
      const baseDir = dirSeq ? path.resolve(DESKTOP_DIR, dirSeq) : DESKTOP_DIR;
      const fullPath = path.resolve(baseDir, name);
      if (!fullPath.startsWith(DESKTOP_PREFIX)) { res.writeHead(403, { "Content-Type": "application/json" }); res.end(JSON.stringify({ ok: false, error: "Ruta fuera de Escritorio" })); return; }
      if (dirSeq) fs.mkdirSync(baseDir, { recursive: true });
      fs.writeFileSync(fullPath, buf);
      console.log(`[CLIP] Guardado en Escritorio: ${fullPath}`);
      res.writeHead(200, { "Content-Type": "application/json; charset=utf-8" });
      res.end(JSON.stringify({ ok: true, file: name, path: fullPath }));
    } catch (err) {
      res.writeHead(500, { "Content-Type": "application/json; charset=utf-8" });
      res.end(JSON.stringify({ ok: false, error: String(err) }));
    }
    return;
  }

  // Rechazar métodos no permitidos en /api/*
  if (urlPath.startsWith("/api/")) {
    if (!checkWriteSecurity(req, res, false)) return;
    res.writeHead(404, { "Content-Type": "application/json; charset=utf-8" });
    res.end(JSON.stringify({ ok: false, error: "Endpoint no encontrado" }));
    return;
  }

  let decoded;
  try { decoded = decodeURIComponent(urlPath); } catch { res.writeHead(400, { "Content-Type": "text/plain; charset=utf-8" }); res.end("URL malformada"); return; }
  let rel = decoded.replace(/^\/+/, "");
  if (!rel || rel === "visor" || rel === "visor/") rel = "visor/index.html";
  const target = path.resolve(ROOT, rel);
  if (!target.startsWith(ROOT_PREFIX) || !fs.existsSync(target) || fs.statSync(target).isDirectory()) {
    res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
    res.end("No encontrado");
    return;
  }
  const ext = path.extname(target).toLowerCase();
  res.writeHead(200, {
    "Content-Type": MIME[ext] || "application/octet-stream",
    "Cache-Control": ext === ".glb" || ext === ".bin" ? "public, max-age=3600" : "no-cache",
  });
  fs.createReadStream(target).pipe(res);
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`Torre Edmón · Visor Integral V155: http://127.0.0.1:${PORT}/visor/`);
  console.log(`Raíz servida: ${ROOT}`);
  console.log(`Escritorio: ${DESKTOP_DIR}`);
});
