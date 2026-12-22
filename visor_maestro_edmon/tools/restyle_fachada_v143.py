"""Restyling CAD-fiel de la fachada exterior de Torre Edmon con fal-ai/flux-pro/kontext."""
import os, json, time, base64, urllib.request

IMG_IN = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\animatic_v140\frame_ref_acceso.png"
IMG_OUT = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\animatic_v140\fachada_noche_estrellada_hd.jpg"
ENDPOINT = "fal-ai/flux-pro/kontext"
PROMPT = (
    "Keep the exact architectural geometry, camera angle, window frames, balconies and light-toned facade unchanged. "
    "Transform into a sharp, hyperrealistic night architectural photograph under a clear starry night sky. "
    "Add natural warm interior light reflections visible through some window glass panes while other windows stay dark. "
    "Add uneven, varied warm lighting across the balconies (some warmly lit, some softly dimmed, some off). "
    "Crisp, well-defined architectural edges and contours, natural anodized silver aluminum frames, subtle upward warm glow on the left tree."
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
    print("Enviando fachada a fal-ai/flux-pro/kontext...", flush=True)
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
    urllib.request.urlretrieve(res["images"][0]["url"], IMG_OUT)
    print("OK", IMG_OUT, os.path.getsize(IMG_OUT), flush=True)

if __name__ == "__main__":
    main()
