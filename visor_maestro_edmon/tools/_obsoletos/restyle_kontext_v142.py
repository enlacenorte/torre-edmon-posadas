"""Restyling CAD-fiel del frame de referencia con fal-ai/flux-pro/kontext
(preserva la geometria exacta del acceso/hall de Torre Edmon)."""
import os, json, time, base64, urllib.request

IMG_IN = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\animatic_v140\frame_ref_acceso.png"
IMG_OUT = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\animatic_v140\ref_acceso_kontext_hd.jpg"
ENDPOINT = "fal-ai/flux-pro/kontext"
PROMPT = (
    "Keep the exact architectural geometry, camera angle, walls, columns, desk and doors unchanged. "
    "Transform into a hyperrealistic night luxury architectural photograph with warm golden lighting: "
    "walls and columns clad in mirror-gloss black marble with fine gold and white veins, glossy black marbled floors, "
    "grand reception desk in black marble and fluted walnut with warm LED under-glow, luxury decor, "
    "lush vertical hanging garden with large tropical leaves, ferns and wildflowers, illuminated Ybyra Pyta tree, "
    "warm wood-lined elevator cabin interior, natural anodized silver aluminum frames."
)

def load_fal_key():
    p = os.path.expanduser(r"~\.antigravity\secrets.env")
    with open(p, encoding="utf8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if line.startswith("FAL_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("FAL_KEY no encontrada")

def main():
    key = load_fal_key()
    with open(IMG_IN, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    payload = {
        "image_url": f"data:image/png;base64,{b64}",
        "prompt": PROMPT,
        "guidance_scale": 3.5,
        "output_format": "jpeg",
    }
    headers = {"Authorization": f"Key {key}", "Content-Type": "application/json"}
    req = urllib.request.Request(
        f"https://queue.fal.run/{ENDPOINT}",
        data=json.dumps(payload).encode("utf8"),
        headers=headers,
        method="POST",
    )
    print("Enviando frame a fal-ai/flux-pro/kontext...", flush=True)
    with urllib.request.urlopen(req, timeout=60) as r:
        job = json.loads(r.read().decode("utf8"))
    print("Job creado:", job.get("request_id"), flush=True)
    status_url, response_url = job["status_url"], job["response_url"]
    for _ in range(60):
        time.sleep(3)
        with urllib.request.urlopen(urllib.request.Request(status_url, headers={"Authorization": f"Key {key}"}), timeout=30) as sr:
            st = json.loads(sr.read().decode("utf8"))
        print("Estado:", st.get("status"), flush=True)
        if st.get("status") == "COMPLETED":
            break
        if st.get("status") in ("FAILED", "CANCELLED"):
            raise RuntimeError(f"Job fallo: {st}")
    with urllib.request.urlopen(urllib.request.Request(response_url, headers={"Authorization": f"Key {key}"}), timeout=60) as rr:
        res = json.loads(rr.read().decode("utf8"))
    url = res["images"][0]["url"]
    urllib.request.urlretrieve(url, IMG_OUT)
    print("OK", IMG_OUT, os.path.getsize(IMG_OUT), flush=True)

if __name__ == "__main__":
    main()
