"""Ejecuta prueba técnica de 5s en fal.ai Wan V2V 480p usando FAL_KEY desde ~/.antigravity/secrets.env."""
import os, json, time, base64, urllib.request, urllib.error

VIDEO_IN = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\animatic_v140\test_5s_480p.mp4"
VIDEO_OUT = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\animatic_v140\wan_v2v_test_5s_480p.mp4"
ENDPOINT = "fal-ai/wan/v2.2-a14b/video-to-video"
PROMPT = (
    "Hyperrealistic architectural walkthrough, fluid 24fps, night warm golden lighting. "
    "Ybyra Pyta tree lit upward, lush vertical hanging garden with large leaves, ferns and wildflowers. "
    "Lobby clad in glossy black gold-veined marble, grand reception desk, luxury furniture and decor, "
    "mirror-gloss black marbled floors, warm wood-lined elevator cabin. "
    "Natural anodized aluminum frames, 20mm rectilinear lens."
)

def load_fal_key():
    p = os.path.expanduser(r"~\.antigravity\secrets.env")
    with open(p, encoding="utf8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if line.startswith("FAL_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("FAL_KEY no encontrada en secrets.env")

def main():
    key = load_fal_key()
    with open(VIDEO_IN, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    video_uri = f"data:video/mp4;base64,{b64}"

    payload = {
        "video_url": video_uri,
        "prompt": PROMPT,
        "resolution": "480p",
        "strength": 0.65,
        "enable_safety_checker": False,
    }
    headers = {
        "Authorization": f"Key {key}",
        "Content-Type": "application/json",
    }

    req = urllib.request.Request(
        f"https://queue.fal.run/{ENDPOINT}",
        data=json.dumps(payload).encode("utf8"),
        headers=headers,
        method="POST",
    )
    print("Enviando job a fal.ai:", ENDPOINT, flush=True)
    with urllib.request.urlopen(req, timeout=60) as r:
        job = json.loads(r.read().decode("utf8"))
    print("Job creado:", job.get("request_id"), flush=True)
    status_url = job["status_url"]
    response_url = job["response_url"]

    for _ in range(120):
        time.sleep(5)
        sreq = urllib.request.Request(status_url, headers={"Authorization": f"Key {key}"})
        with urllib.request.urlopen(sreq, timeout=30) as sr:
            st = json.loads(sr.read().decode("utf8"))
        print("Estado:", st.get("status"), flush=True)
        if st.get("status") == "COMPLETED":
            break
        if st.get("status") in ("FAILED", "CANCELLED"):
            raise RuntimeError(f"Job fallo: {st}")

    rreq = urllib.request.Request(response_url, headers={"Authorization": f"Key {key}"})
    with urllib.request.urlopen(rreq, timeout=60) as rr:
        res = json.loads(rr.read().decode("utf8"))
    out_url = res["video"]["url"]
    print("Descargando resultado...", flush=True)
    urllib.request.urlretrieve(out_url, VIDEO_OUT)
    print("OK", VIDEO_OUT, os.path.getsize(VIDEO_OUT), flush=True)

if __name__ == "__main__":
    main()
