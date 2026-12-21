"""Auditoría de huecos sobre la MALLA REAL del visor (V136).

Corta el GLB de la torre con un plano horizontal por nivel, reconstruye la huella sólida (número de vueltas con las normales)
y busca RANURAS: espacios libres de menos de 0,30 m entre elementos sólidos (tabiques que no se tocan, cuñas sin cerrar).
Salida: canon/auditoria_huecos_v136.json y PNG de cada nivel en capturas_qa/auditoria_v136/.
"""
import json
import struct
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[2]
M = ROOT / "visor_maestro_edmon"
GLB = M / "assets/v112_torre_integral.glb"
RES = 0.04
NIVELES = {"SS": (-2.8, (0, 41, 0, 22)), "PB": (0.0, (0, 41, 0, 22)), "EP": (2.8, (0, 41, 0, 22)), "P1": (5.72, (0, 29, 0, 18)),
           "P5": (17.96, (0, 29, 0, 18)), "P14": (47.01, (0, 29, 0, 18))}
H_CORTE = 1.2


def cargar():
    b = GLB.read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    binb = b[20 + n + 8:]
    V, T = [], []
    off = 0
    for p in j["meshes"][0]["primitives"]:
        a = j["accessors"][p["attributes"]["POSITION"]]; bv = j["bufferViews"][a["bufferView"]]
        pos = np.frombuffer(binb, np.float32, a["count"] * 3, bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3)
        ia = j["accessors"][p["indices"]]; iv = j["bufferViews"][ia["bufferView"]]
        dt = np.uint32 if ia["componentType"] == 5125 else np.uint16
        idx = np.frombuffer(binb, dt, ia["count"], iv.get("byteOffset", 0) + ia.get("byteOffset", 0)).astype(np.int64)
        V.append(np.stack([pos[:, 0], -pos[:, 2], pos[:, 1]], 1)); T.append(idx.reshape(-1, 3) + off); off += len(pos)
    return np.concatenate(V), np.concatenate(T)


def solido(V, T, z, caja):
    x0, x1, y0, y1 = caja
    nx, ny = int((x1 - x0) / RES), int((y1 - y0) / RES)
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    zmin, zmax = np.minimum(np.minimum(A[:, 2], B[:, 2]), C[:, 2]), np.maximum(np.maximum(A[:, 2], B[:, 2]), C[:, 2])
    k = (zmin < z) & (zmax > z)
    A, B, C = A[k], B[k], C[k]
    nrm = np.cross(B - A, C - A)
    wind = np.zeros((ny, nx), np.int32)
    segs = []
    for P, Q in ((A, B), (B, C), (C, A)):
        t = (z - P[:, 2]) / (Q[:, 2] - P[:, 2] + 1e-12)
        ok = (t > 0) & (t < 1)
        segs.append((np.where(ok[:, None], P[:, :2] + (Q[:, :2] - P[:, :2]) * t[:, None], np.nan), ok))
    n = len(A)
    for i in range(n):
        pts = [s[0][i] for s in segs if s[1][i]]
        if len(pts) != 2:
            continue
        p, q = pts
        dx, dy = q[0] - p[0], q[1] - p[1]
        if abs(dy) < 1e-9:
            continue
        nxn = nrm[i, 0] * (1 if dy > 0 else -1) * 0 + 0  # placeholder (normal x se usa abajo)
        # el vector normal horizontal de la cara: perpendicular al segmento orientado por la normal del triángulo
        nh = nrm[i, :2]
        if np.hypot(*nh) < 1e-9:
            continue
        signo = 1 if nh[0] < 0 else -1   # normal hacia -x: el rayo +x entra al sólido
        ya, yb = (p[1], q[1]) if p[1] < q[1] else (q[1], p[1])
        r0, r1 = int(np.ceil((ya - y0) / RES)), int(np.floor((yb - y0) / RES))
        for r in range(max(r0, 0), min(r1, ny - 1) + 1):
            yy = y0 + r * RES
            t = (yy - p[1]) / dy
            xc = p[0] + dx * t
            c = int(np.ceil((xc - x0) / RES))
            if 0 <= c < nx:
                wind[r, c:] += signo
    return wind > 0, (x0, y0)


def disco(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def main():
    V, T = cargar()
    print("triángulos", len(T))
    out, resumen = [], {}
    png = M / "capturas_qa/auditoria_v136"; png.mkdir(parents=True, exist_ok=True)
    try:
        from PIL import Image
    except Exception:
        Image = None
    for nombre, (z0, caja) in NIVELES.items():
        S, (ox, oy) = solido(V, T, z0 + (H_CORTE if nombre != "P14" else 0.6), caja)
        C = ndi.binary_closing(S, structure=disco(4))
        gaps = C & ~S
        lab, n = ndi.label(gaps, structure=np.ones((3, 3)))
        hall = []
        for i, sl in enumerate(ndi.find_objects(lab), 1):
            m = lab[sl] == i
            area = m.sum() * RES * RES
            h, w = (sl[0].stop - sl[0].start) * RES, (sl[1].stop - sl[1].start) * RES
            largo = max(h, w)
            if area < 0.012 or largo < 0.30 or area / largo > 0.27:
                continue
            cy, cx = (sl[0].start + sl[0].stop) / 2 * RES + oy, (sl[1].start + sl[1].stop) / 2 * RES + ox
            hall.append({"nivel": nombre, "tipo": "ranura", "x": round(cx, 2), "y": round(cy, 2), "ancho_m": round(area / largo, 2), "largo_m": round(largo, 2), "z": round(z0 + 1.2, 2)})
        hall.sort(key=lambda d: -d["largo_m"])
        out += hall; resumen[nombre] = len(hall)
        if Image:
            img = np.full(S.shape + (3,), 255, np.uint8); img[S] = (90, 90, 90); img[gaps & ~S] = (230, 40, 40)
            Image.fromarray(img[::-1]).save(png / f"{nombre}.png")
        print(nombre, len(hall))
        for d in hall[:8]:
            print("   ", d)
    (M / "canon/auditoria_huecos_v136.json").write_text(json.dumps({"version": "V136", "metodo": "corte horizontal de la malla a 1,20 m sobre cada nivel; ranuras < 0,30 m", "resumen": resumen, "hallazgos": out}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
