#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
edmon_rag.py — Motor RAG Hibrido Canonico de Torre Edmon (Fideicomiso Costa Posadas)
-------------------------------------------------------------------------------------
Combina:
  1. SQLite FTS5 (BM25 + coincidencia exacta de cotas, hex y reglas) -> _ground/edmon_rag.db
  2. Google TurboVec 4-bit + Ollama nomic-embed-text (busqueda semantica local $0) -> _ground/turbovec_index/
  3. Jerarquia de Autoridad (CANON_VIGENTE > CANON_COMPLEMENTARIO > LEGACY_DEPRECATED)
  4. Manifiesto Visual + Compuerta Determinista Pre-Generacion (`gate`)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import time
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import requests

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

try:
    from turbovec import TurboQuantIndex
    HAS_TURBOVEC = True
except ImportError:
    HAS_TURBOVEC = False

GROUND_DIR = Path(__file__).resolve().parent
ROOT_DIR = GROUND_DIR.parent
CORPUS_DIR = GROUND_DIR / "corpus_canonico"
MANIFEST_PATH = CORPUS_DIR / "00_MANIFIESTO_JERARQUIA_Y_FUENTES.json"
VISUAL_MANIFEST_PATH = CORPUS_DIR / "05_VISUAL_GROUNDING_MANIFEST.json"
PIPELINE_CFG_PATH = ROOT_DIR / "edmon_pipeline_config.json"

DB_PATH = GROUND_DIR / "edmon_rag.db"
TV_DIR = GROUND_DIR / "turbovec_index"
TV_INDEX_FILE = TV_DIR / "corpus.tv"
TV_META_FILE = TV_DIR / "corpus_metadata.json"
TV_CACHE_FILE = TV_DIR / "embed_cache.npz"
GATE_AUDIT_LOG = GROUND_DIR / "gate_audit.jsonl"

OLLAMA_URL = "http://localhost:11434/api/embeddings"
EMBED_MODEL = "nomic-embed-text"
EMBED_DIM = 768

TIER_WEIGHTS = {
    "CANON_VIGENTE": 2.6,
    "CANON_COMPLEMENTARIO": 1.2,
    "LEGACY_DEPRECATED_DO_NOT_CITE": 0.15,
}

TOPIC_RULES: Dict[str, Dict[str, Any]] = {
    "costanera": {
        "must_any_groups": [
            ["doble via", "double avenue", "divided two-way", "two-way divided", "dual carriageway", "dos calzadas", "dual asphalt"],
            ["curving", "curve", "curva", "punta gomez", "bends southeast", "concave bend", "curvo"],
            ["boulevard central", "cinta central", "central median", "cantero central", "median strip"],
            ["rectas", "straight metal", "straight lighting", "straight pole", "straight light", "straight vertical", "recto"],
            ["doble luminaria", "double-arm", "doble brazo", "dual fixture", "double arm", "two-arm", "double straight"],
            ["90-degree", "90 degree", "90 grados", "90°", "sharp square", "ortogonales"],
            ["espesura", "dense", "frondoso", "lush", "tupida"],
            ["bipartit", "twin-wing", "12.55", "12,55", "12.24", "12,24", "espina central", "central spine"],
            ["parrilla", "asador", "bbq niche", "grill niche", "built-in grill", "firebox"],
            ["short stone retaining wall", "compact stone retaining wall", "murallon corto", "murallon acotado", "confined to the left", "confined strictly to the far-left", "only at the amphitheatre base", "se interrumpe y termina", "solo en la base del anfiteatro", "contiguous amphitheatre base"],
            ["alcibiades", "stage columns", "black steel columns", "columnas negras", "slate-blue", "gris pizarra", "escenario"],
            ["bike lane next to the road", "bicycle path along the street", "bicisenda junto a la calle", "bicisenda pegada a la calzada", "between the road and the terracotta", "entre la calle y el paseo terracota", "franja 5"],
            ["mirando al rio", "facing the river", "proximas a la calle", "near the road", "bancas escasas", "sparse benches", "black slatted", "listones negros", "patas blancas", "white cylindrical legs"],
            ["mineral basalt", "mineral revetment", "purely mineral", "unplanted rock", "bare basalt slope", "talud mineral", "sin vegetacion en el talud"],
            ["vereda angosta", "narrow concrete sidewalk", "narrow inner sidewalk", "narrow inner concrete sidewalk", "narrow hillside sidewalk", "vereda junto a la barranca"],
            ["nubes livianas", "wispy clouds", "soft clouds", "light clouds", "nubes suaves", "light wispy clouds", "scattered clouds"],
        ],
        "forbid": [
            "curved streetlamp", "curved light pole", "luminaria curva", "en v curva",
            "curved balcony", "rounded balcony", "esquina curva", "ochava",
            "roman colonnade", "roman pergola", "pergola romana", "columnata romana",
            "vertical pipes", "chimney", "chimeneas",
            "cloudless sky", "cielo sin nubes", "clear cloudless",
            "benches along the railing", "de espaldas al rio", "edificio de ladrillo rojo",
            "long continuous retaining wall", "murallon largo continuo",
            "bike lane next to the river railing", "bicisenda junto a la baranda del rio",
            "trees along the river", "trees on the riverbank", "palms along the river railing", "vegetation along the river wall",
            "straight endless highway", "recta interminable", "125.49", "u=+125,49",
            "gable roof", "pitched roof", "techo a dos aguas", "enclosed balcony", "boxed balcony",
        ],
        "visual_key": "costanera_real_entorno_y_luminarias",
    },
    "arquitectura": {
        "must_any_groups": [
            ["13", "trece", "55.97", "55,97"],
            ["bipartit", "espina central", "central spine", "twin"],
            ["12.55", "12,55", "12.24", "12,24", "86.82%", "3.29"],
            ["parrilla", "asador", "bbq niche", "grill niche", "built-in grill"],
            ["90-degree", "90 grados", "90°", "ortogonales"],
            ["#ede6db", "arena-marfil", "ivory", "marfil", "claro"],
        ],
        "forbid": ["curved balcony", "rounded balcony", "ochava", "chimeneas negras", "vertical pipes", "edificio negro"],
        "visual_key": "arquitectura_torre_edmon_4_frentes",
    },
    "fachada": {
        "must_any_groups": [
            ["beato roque gonzalez", "roque gonzález"],
            ["90-degree", "90 grados", "90°", "rectilinear", "ortogonales"],
            ["13", "trece"],
            ["golden hour", "golden", "3200k", "atardecer"],
            ["nubes livianas", "wispy clouds", "soft clouds", "light clouds", "nubes suaves"],
        ],
        "forbid": ["curved balcony", "rounded balcony", "4 vehicular gates", "cuatro portones", "6.0-meter", "6.00 m", "cloudless sky", "cielo sin nubes"],
        "visual_key": "fachada_beato_roque_gonzalez_y_linderos",
    },
    "balcon": {
        "must_any_groups": [
            ["90-degree", "90 grados", "90°", "ortogonal", "straight"],
            ["parana", "paraná", "2,5", "2.5", "3.5", "3,5"],
            ["golden hour", "golden", "calida", "cálida"],
        ],
        "forbid": ["curved balcony", "rounded balcony", "esquina curva", "ochava", "catarata", "waterfall"],
        "visual_key": "balcon_parrilla_y_terraza_p14",
    },
    "cocina": {
        "must_any_groups": [
            ["2.55", "2,55"],
            ["1.05", "1,05"],
            ["4.09", "4,09"],
            ["calacatta", "nogal", "walnut"],
        ],
        "forbid": ["ladrillo visto", "brick kitchen", "7.45", "14.00"],
        "visual_key": "interiores_living_cocina_master",
    },
    "terraza": {
        "must_any_groups": [
            ["piscina infinita en t", "t-shaped infinity", "25,00", "25.00"],
            ["57", "casetonada", "blanca", "white coffered"],
            ["nubes livianas", "wispy clouds", "soft clouds", "light clouds", "nubes suaves"],
        ],
        "forbid": ["catarata", "waterfall", "dark steel shade pergola", "dark bronze steel pergola", "chimney", "caños", "cloudless sky", "cielo sin nubes"],
        "visual_key": "balcon_parrilla_y_terraza_p14",
    },
    "master": {
        "must_any_groups": [
            ["1.80", "1,80"],
            ["0.90", "0,90"],
        ],
        "forbid": ["floor-to-ceiling", "pared a pared", "de piso a techo"],
        "visual_key": "interiores_living_cocina_master",
    },
    "anfiteatro": {
        "must_any_groups": [
            ["manuel antonio ramirez", "anfiteatro"],
            ["5 sectores", "cinco sectores", "radial", "gradas"],
            ["mural", "escenario", "explanada"],
            ["nubes livianas", "wispy clouds", "soft clouds", "light clouds", "nubes suaves"],
        ],
        "forbid": ["pergola romana frente a torre edmon", "esquina curva", "curved balcony", "cloudless sky", "cielo sin nubes"],
        "visual_key": "drone_anfiteatro_aereo",
    },
    "parque_paraguayo": {
        "must_any_groups": [
            ["parque paraguayo", "parque republica del paraguay", "punta gomez"],
            ["monolito", "asperon", "sarmiento", "solano lopez", "el guitarrista", "museo cambas", "legislatura", "camara de representantes"],
            ["arbolado", "verde", "camineria", "plazoleta", "vereda"],
            ["nubes livianas", "wispy clouds", "soft clouds", "light clouds", "nubes suaves"],
        ],
        "forbid": ["monolito de marmol blanco", "obelisk white marble", "cupula neoclasica legislatura", "cloudless sky", "cielo sin nubes"],
        "visual_key": "parque_paraguayo_legislatura_y_monumentos",
    },
    "drone_entorno": {
        "must_any_groups": [
            ["doble via", "two-way divided", "dual carriageway", "boulevard central", "cinta central"],
            ["curving", "curve", "curva", "punta gomez", "bends southeast", "concave bend"],
            ["rectas", "straight", "doble brazo", "double-arm"],
            ["left (east)", "izquierda (este)", "on the left", "a la izquierda"],
            ["short", "compact", "acotado", "confined strictly", "corto"],
            ["parrilla", "asador", "bbq niche", "12.55", "12,24"],
            ["alcibiades", "stage columns", "black steel columns", "columnas negras", "slate-blue", "escenario"],
            ["mineral basalt", "mineral revetment", "purely mineral", "unplanted rock", "talud mineral"],
            ["2,5", "2.5", "3,5", "3.5", "parana", "paraná"],
            ["nubes livianas", "wispy clouds", "soft clouds", "light clouds", "nubes suaves"],
        ],
        "forbid": [
            "curved streetlamp", "curved light pole", "luminaria curva",
            "curved balcony", "rounded balcony", "puente al oeste", "bridge on the left",
            "amphitheatre on the right", "anfiteatro a la derecha",
            "long continuous retaining wall", "murallon largo continuo",
            "trees along the river", "trees on the riverbank", "palms along the river railing",
            "straight endless highway", "125.49", "u=+125,49",
            "cloudless sky", "cielo sin nubes",
            "gable roof", "pitched roof", "techo a dos aguas", "enclosed balcony", "boxed balcony",
        ],
        "visual_key": "drone_anfiteatro_aereo",
    },
    "hall": {
        "must_any_groups": [
            ["5.23", "5,23", "doble altura", "double height"],
            ["beato roque gonzalez", "3 portones", "tres portones", "piel vidriada", "arbol patrimonial"],
        ],
        "forbid": ["4 vehicular gates", "cuatro portones", "6.00 m", "6.0-meter"],
        "visual_key": "fachada_beato_roque_gonzalez_y_linderos",
    },
    "living": {
        "must_any_groups": [
            ["13.60", "13,60", "10.14", "10,14", "integrado"],
            ["boiserie", "roble", "nogal", "boucle", "arena"],
            ["golden hour", "2700k", "calida", "calido"],
        ],
        "forbid": ["pared de ladrillo", "brick interior", "7.45", "14.00", "curved balcony"],
        "visual_key": "interiores_living_cocina_master",
    },
}


def strip_accents_lower(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).lower()


def ollama_embed(text: str, timeout_s: float = 12.0) -> Optional[np.ndarray]:
    try:
        r = requests.post(
            OLLAMA_URL,
            json={"model": EMBED_MODEL, "prompt": text[:2000]},
            timeout=timeout_s,
        )
        if r.status_code != 200:
            return None
        vec = np.array(r.json()["embedding"], dtype=np.float32)
        if len(vec) != EMBED_DIM:
            return None
        norm = float(np.linalg.norm(vec))
        if norm > 0:
            vec = vec / norm
        return vec
    except Exception:
        return None


def chunk_markdown(text: str, source_rel: str, max_chars: int = 1250) -> List[Tuple[str, str]]:
    """Divide Markdown por encabezados y párrafos conservando título de sección."""
    lines = text.splitlines()
    sections: List[Tuple[str, List[str]]] = []
    cur_title = Path(source_rel).stem
    cur_buf: List[str] = []
    for ln in lines:
        if re.match(r"^#{1,3}\s+", ln):
            if cur_buf:
                sections.append((cur_title, cur_buf))
            cur_title = ln.lstrip("#").strip()
            cur_buf = [ln]
        else:
            cur_buf.append(ln)
    if cur_buf:
        sections.append((cur_title, cur_buf))

    out: List[Tuple[str, str]] = []
    for title, buf in sections:
        block = "\n".join(buf).strip()
        if len(block) < 30:
            continue
        if len(block) <= max_chars:
            out.append((title, block))
        else:
            sub = []
            acc = 0
            part_no = 1
            for ln in buf:
                sub.append(ln)
                acc += len(ln) + 1
                if acc >= max_chars:
                    chunk_s = "\n".join(sub).strip()
                    if len(chunk_s) >= 30:
                        out.append((f"{title} (parte {part_no})", chunk_s))
                        part_no += 1
                    sub = []
                    acc = 0
            if sub:
                chunk_s = "\n".join(sub).strip()
                if len(chunk_s) >= 30:
                    out.append((f"{title} (parte {part_no})", chunk_s))
    return out


def chunk_json_doc(raw: str, source_rel: str, max_chars: int = 1250) -> List[Tuple[str, str]]:
    """Convierte cada clave de primer/segundo nivel en chunks legibles para RAG."""
    try:
        data = json.loads(raw)
    except Exception:
        return chunk_markdown(raw, source_rel, max_chars=max_chars)
    if not isinstance(data, dict):
        return [(Path(source_rel).stem, raw[:max_chars])]

    out: List[Tuple[str, str]] = []
    for k, v in data.items():
        rendered = f"[{Path(source_rel).name} :: {k}]\n" + json.dumps(v, ensure_ascii=False, indent=2)
        if len(rendered) <= max_chars:
            out.append((f"{k}", rendered))
        elif isinstance(v, dict):
            for sk, sv in v.items():
                sub_r = f"[{Path(source_rel).name} :: {k}.{sk}]\n" + json.dumps(sv, ensure_ascii=False, indent=2)
                if len(sub_r) <= max_chars:
                    out.append((f"{k}.{sk}", sub_r))
                else:
                    for idx in range(0, len(sub_r), max_chars - 120):
                        piece = sub_r[idx : idx + max_chars]
                        if len(piece) >= 40:
                            out.append((f"{k}.{sk}", piece))
        else:
            for idx in range(0, len(rendered), max_chars - 120):
                piece = rendered[idx : idx + max_chars]
                if len(piece) >= 40:
                    out.append((f"{k}", piece))
    return out


def load_chunks_from_manifest() -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    chunks: List[Dict[str, Any]] = []
    idx_report = {"project": manifest["project"], "updated": manifest["updated"], "tiers": {}}

    for group in manifest["authority_hierarchy"]:
        tier = group["tier"]
        prio = group["priority"]
        weight = TIER_WEIGHTS.get(tier, 1.0)
        tier_files = []

        for rel in group["files"]:
            fp = ROOT_DIR / rel
            if not fp.exists():
                tier_files.append({"file": rel, "status": "MISSING", "chunks": 0})
                continue
            ext = fp.suffix.lower()
            if ext == ".pdf":
                tier_files.append({"file": rel, "status": "BINARY_REF_QUARANTINE", "chunks": 0})
                continue
            raw = fp.read_text(encoding="utf-8", errors="ignore")
            if ext == ".json":
                pairs = chunk_json_doc(raw, rel)
            else:
                pairs = chunk_markdown(raw, rel)

            fhash = hashlib.sha256(fp.read_bytes()).hexdigest()[:12]
            for j, (sec_title, body) in enumerate(pairs):
                cid = f"{Path(rel).stem}#{j:03d}"
                chunks.append({
                    "chunk_id": cid,
                    "source": rel.replace("\\", "/"),
                    "section": sec_title,
                    "tier": tier,
                    "priority": prio,
                    "weight": weight,
                    "sha256_12": fhash,
                    "content": body,
                })
            tier_files.append({"file": rel, "status": "INDEXED", "sha256_12": fhash, "chunks": len(pairs)})
        idx_report["tiers"][tier] = tier_files

    return chunks, idx_report


def cmd_ingest() -> None:
    t0 = time.time()
    chunks, report = load_chunks_from_manifest()
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        CREATE TABLE chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chunk_id TEXT NOT NULL,
            source TEXT NOT NULL,
            section TEXT NOT NULL,
            tier TEXT NOT NULL,
            priority INTEGER NOT NULL,
            weight REAL NOT NULL,
            sha256_12 TEXT NOT NULL,
            content TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE VIRTUAL TABLE chunks_fts USING fts5(
            chunk_id,
            source,
            section,
            tier,
            content,
            tokenize='unicode61 remove_diacritics 2'
        )
    """)

    for ch in chunks:
        cur = conn.execute(
            "INSERT INTO chunks (chunk_id, source, section, tier, priority, weight, sha256_12, content) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (ch["chunk_id"], ch["source"], ch["section"], ch["tier"], ch["priority"], ch["weight"], ch["sha256_12"], ch["content"]),
        )
        rowid = cur.lastrowid
        conn.execute(
            "INSERT INTO chunks_fts (rowid, chunk_id, source, section, tier, content) VALUES (?, ?, ?, ?, ?, ?)",
            (rowid, ch["chunk_id"], ch["source"], ch["section"], ch["tier"], ch["content"]),
        )
    conn.commit()
    conn.close()

    # Build TurboVec 4-bit semantic index ONLY for active canonical tiers (with exact hash vector cache)
    active_chunks = [ch for ch in chunks if ch["tier"] != "LEGACY_DEPRECATED_DO_NOT_CITE"]
    tv_count = 0
    if HAS_TURBOVEC:
        TV_DIR.mkdir(parents=True, exist_ok=True)
        cached_vecs: Dict[str, np.ndarray] = {}
        if TV_CACHE_FILE.exists():
            try:
                with np.load(str(TV_CACHE_FILE), allow_pickle=False) as z:
                    for k in z.files:
                        cached_vecs[k] = z[k]
            except Exception:
                cached_vecs = {}

        vectors: List[np.ndarray] = []
        tv_meta: List[Dict[str, Any]] = []
        next_cache: Dict[str, np.ndarray] = {}
        for idx, ch in enumerate(active_chunks):
            embed_input = f"{ch['tier']} | {ch['source']} | {ch['section']}\n{ch['content']}"
            ehash = hashlib.sha256(embed_input.encode("utf-8")).hexdigest()[:16]
            v = cached_vecs.get(ehash)
            if v is None:
                v = ollama_embed(embed_input)
            if v is not None:
                next_cache[ehash] = v
                vectors.append(v)
                tv_meta.append({
                    "tv_id": len(tv_meta),
                    "chunk_id": ch["chunk_id"],
                    "source": ch["source"],
                    "section": ch["section"],
                    "tier": ch["tier"],
                    "weight": ch["weight"],
                    "content": ch["content"],
                })
        if next_cache:
            np.savez_compressed(str(TV_CACHE_FILE), **next_cache)
        if vectors:
            tv_index = TurboQuantIndex(dim=EMBED_DIM, bit_width=4)
            tv_index.add(np.array(vectors, dtype=np.float32))
            tv_index.write(str(TV_INDEX_FILE))
            TV_META_FILE.write_text(json.dumps(tv_meta, ensure_ascii=False, indent=2), encoding="utf-8")
            tv_count = len(tv_meta)

    report["total_chunks"] = len(chunks)
    report["active_canon_chunks"] = len(active_chunks)
    report["turbovec_vectors"] = tv_count
    report["elapsed_sec"] = round(time.time() - t0, 2)

    (GROUND_DIR / "GROUNDING_INDEX.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    md_lines = [
        f"# Grounding RAG Index — Torre Edmon ({report['updated']})",
        "",
        f"- **Total chunks en SQLite FTS5:** `{report['total_chunks']}` (`{report['active_canon_chunks']}` activos + legacy cuarentenado)",
        f"- **Vectores TurboVec 4-bit (`{EMBED_MODEL}`):** `{tv_count}`",
        f"- **Motor DB:** `_ground/edmon_rag.db`",
        "",
        "## Inventario por Nivel de Autoridad",
        "",
        "| Tier | Archivo | Estado | Chunks | SHA-12 |",
        "|---|---|---|---|---|",
    ]
    for tier, rows in report["tiers"].items():
        for r in rows:
            md_lines.append(f"| `{tier}` | `{r['file']}` | `{r['status']}` | {r['chunks']} | `{r.get('sha256_12', '-')}` |")
    (GROUND_DIR / "GROUNDING_INDEX.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print(json.dumps(report, ensure_ascii=False, indent=2))


def fts_search(query: str, include_legacy: bool, limit: int = 20) -> List[Dict[str, Any]]:
    if not DB_PATH.exists():
        raise SystemExit("ERROR: edmon_rag.db no existe. Ejecuta primero: python _ground/edmon_rag.py ingest")
    tokens = [t for t in re.findall(r"[0-9A-Za-záéíóúñÁÉÍÓÚÑüÜ]+", query.lower()) if len(t) >= 2]
    if not tokens:
        return []
    fts_expr = " OR ".join(f'"{t}"*' for t in tokens[:14])
    tier_filter = "" if include_legacy else "AND c.tier != 'LEGACY_DEPRECATED_DO_NOT_CITE'"

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    sql = f"""
        SELECT c.chunk_id, c.source, c.section, c.tier, c.weight, c.content,
               bm25(chunks_fts) AS raw_bm25
        FROM chunks_fts
        JOIN chunks c ON c.id = chunks_fts.rowid
        WHERE chunks_fts MATCH ? {tier_filter}
        ORDER BY (bm25(chunks_fts) / c.weight) ASC
        LIMIT ?
    """
    rows = [dict(r) for r in conn.execute(sql, (fts_expr, limit)).fetchall()]
    conn.close()
    return rows


def turbovec_search(query: str, top_k: int = 12) -> List[Dict[str, Any]]:
    if not (HAS_TURBOVEC and TV_INDEX_FILE.exists() and TV_META_FILE.exists()):
        return []
    qv = ollama_embed(query, timeout_s=6.0)
    if qv is None:
        return []
    tv = TurboQuantIndex.load(str(TV_INDEX_FILE))
    meta = json.loads(TV_META_FILE.read_text(encoding="utf-8"))
    k = min(top_k, len(meta))
    scores, indices = tv.search(np.array([qv], dtype=np.float32), k=k)
    res = []
    for sc, idx in zip(scores[0], indices[0]):
        if 0 <= int(idx) < len(meta):
            item = dict(meta[int(idx)])
            item["tv_score"] = float(sc)
            res.append(item)
    return res


def match_visual_refs(query: str) -> Dict[str, Any]:
    if not VISUAL_MANIFEST_PATH.exists():
        return {}
    vm = json.loads(VISUAL_MANIFEST_PATH.read_text(encoding="utf-8"))["views"]
    qn = strip_accents_lower(query)
    matched = {}
    keyword_map = {
        "costanera_real_entorno_y_luminarias": [
            "costanera", "barranca", "escalera", "luminaria", "farola", "columna",
            "doble via", "bicisenda", "exterior", "banca", "bancas", "murallon",
        ],
        "arquitectura_torre_edmon_4_frentes": [
            "diseno", "arquitectura", "volumetria", "alzados", "4 frentes",
            "cuatro frentes", "espina central", "bipartita", "torre edmon",
            "proporciones", "ventanas laterales",
        ],
        "fachada_beato_roque_gonzalez_y_linderos": [
            "fachada", "porton", "portones", "hall", "rampa", "acceso",
        ],
        "interiores_living_cocina_master": [
            "cocina", "isla", "living", "comedor", "master", "dormitorio",
            "boiserie", "alacena", "interior",
        ],
        "balcon_parrilla_y_terraza_p14": [
            "balcon", "balcones", "parrilla", "terraza", "piscina", "piso 14",
            "pergola", "90",
        ],
        "drone_anfiteatro_aereo": [
            "drone", "dron", "aerea", "aereo", "anfiteatro", "gradas",
        ],
        "parque_paraguayo_legislatura_y_monumentos": [
            "parque paraguayo", "parque republica del paraguay", "legislatura",
            "camara de representantes", "monolito", "asperon", "estatua",
            "busto", "monumento", "monumentos", "plazoleta", "plazoletas",
            "cambas", "sarmiento", "solano lopez", "guitarrista", "bustillo",
        ],
        "vecindario_villa_sarita_y_edificios": [
            "villa sarita", "vecino", "vecinos", "lindero", "linderos", "vecindario",
            "roque gonzalez", "pasaje rocha", "alberdi", "ivanowski",
            "constituyentes", "troazzi", "acuna", "sgto cabral", "sargento cabral",
            "roque perez", "vereda", "veredas", "empedrado", "guembe", "marwa",
            "aura 965", "villa angela",
        ],
        "skyline_encarnacion_y_rio": [
            "encarnacion", "skyline", "playa san jose", "molino", "silo",
            "parana", "puente internacional", "san roque gonzalez", "orilla opuesta",
        ],
    }
    for key, kws in keyword_map.items():
        if key in vm and any(re.search(r"\b" + re.escape(kw) + r"\b", qn) for kw in kws):
            matched[key] = vm[key]
    return matched


def cmd_query(query: str, top_k: int = 6, include_legacy: bool = False, as_json: bool = False) -> None:
    fts_rows = fts_search(query, include_legacy=include_legacy, limit=25)
    tv_rows = turbovec_search(query, top_k=15) if not include_legacy else []

    scores: Dict[str, float] = {}
    records: Dict[str, Dict[str, Any]] = {}

    for rank, r in enumerate(fts_rows):
        cid = r["chunk_id"]
        records[cid] = r
        scores[cid] = scores.get(cid, 0.0) + (r["weight"] * (1.0 / (25 + rank)))

    for rank, r in enumerate(tv_rows):
        cid = r["chunk_id"]
        if cid not in records:
            records[cid] = r
        scores[cid] = scores.get(cid, 0.0) + (r["weight"] * (1.1 / (20 + rank)))

    ranked_ids = sorted(scores.keys(), key=lambda c: scores[c], reverse=True)[:top_k]
    hits = []
    for cid in ranked_ids:
        rec = dict(records[cid])
        rec["hybrid_score"] = round(scores[cid], 5)
        hits.append(rec)

    visuals = match_visual_refs(query)
    out = {
        "query": query,
        "engine": {
            "sqlite_fts5": True,
            "turbovec_ollama": bool(tv_rows),
        },
        "hits": hits,
        "visual_references": visuals,
    }
    if as_json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return

    print(f"=== EDMON RAG QUERY: {query!r} (FTS5=ON, TurboVec={'ON' if tv_rows else 'OFF'}) ===")
    for i, h in enumerate(hits, 1):
        print(f"\n[{i}] {h['chunk_id']} ({h['tier']} | score={h['hybrid_score']}) :: {h['source']} -> {h['section']}")
        print(h["content"][:700] + ("..." if len(h["content"]) > 700 else ""))
    if visuals:
        print("\n=== REFERENCIAS VISUALES CANONICAS ASOCIADAS ===")
        print(json.dumps(visuals, ensure_ascii=False, indent=2))


def cmd_gate(topic: str, prompt: str) -> None:
    t = topic.lower().strip()
    if t not in TOPIC_RULES:
        raise SystemExit(f"Topic desconocido '{topic}'. Opciones: {list(TOPIC_RULES.keys())}")
    rule = TOPIC_RULES[t]
    pl = strip_accents_lower(prompt)

    global_forbid: List[str] = []
    if PIPELINE_CFG_PATH.exists():
        cfg = json.loads(PIPELINE_CFG_PATH.read_text(encoding="utf-8"))
        global_forbid.extend(cfg.get("qa_forbidden_terms", {}).get("global", []))
        global_forbid.extend(cfg.get("qa_forbidden_terms", {}).get("positive_prompt_linter_ban", []))

    forbid_hits = [tok for tok in (global_forbid + rule["forbid"]) if strip_accents_lower(tok) in pl]
    missing_groups = []
    for grp in rule["must_any_groups"]:
        if not any(strip_accents_lower(kw) in pl for kw in grp):
            missing_groups.append(grp[:3])

    passed = (len(forbid_hits) == 0) and (len(missing_groups) == 0)
    vm = json.loads(VISUAL_MANIFEST_PATH.read_text(encoding="utf-8"))["views"].get(rule["visual_key"], {})

    receipt = {
        "ts": time.time(),
        "gate": "edmon_rag",
        "topic": t,
        "status": "PASS" if passed else "BLOCKED",
        "forbidden_hits": forbid_hits,
        "missing_required_groups": missing_groups,
        "required_visual_refs": vm,
    }
    with open(GATE_AUDIT_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(receipt, ensure_ascii=False) + "\n")

    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    if not passed:
        sys.exit(2)


def main() -> None:
    ap = argparse.ArgumentParser(description="Torre Edmon Hybrid Canonical RAG Engine")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ingest", help="Indexa corpus canonico en SQLite FTS5 + TurboVec 4-bit")

    qp = sub.add_parser("query", help="Consulta hibrida RAG + referencias visuales")
    qp.add_argument("text", help="Pregunta o tema de consulta")
    qp.add_argument("--top-k", type=int, default=6)
    qp.add_argument("--include-legacy", action="store_true")
    qp.add_argument("--json", action="store_true")

    gp = sub.add_parser("gate", help="Valida prompt contra reglas canonicas antes de generar")
    gp.add_argument("--topic", required=True, choices=list(TOPIC_RULES.keys()))
    gp.add_argument("--prompt", required=True)

    args = ap.parse_args()
    if args.cmd == "ingest":
        cmd_ingest()
    elif args.cmd == "query":
        cmd_query(args.text, top_k=args.top_k, include_legacy=args.include_legacy, as_json=args.json)
    elif args.cmd == "gate":
        cmd_gate(args.topic, args.prompt)


if __name__ == "__main__":
    main()
