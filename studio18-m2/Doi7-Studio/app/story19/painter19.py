"""Painter (P20): the studio's image staff member. Sends paint jobs to a local ComfyUI server
(Z-Image-Turbo, Apache-2.0) and saves the results for the story maps.

  python painter19.py bg 1-10            map backgrounds m001.png ... (story19/bg)
  python painter19.py bg 11,12 --redo    paint again even if the file exists
  python painter19.py --check            is the painter's server up

Prompts come from chatgpt/PROMPTS-100-MAP.md (one fenced block per stage, written from the chapter script).
The server must listen on 127.0.0.1 (ComfyUI portable: python_embeded\\python.exe -s ComfyUI\\main.py --listen 127.0.0.1).
Only the standard library is used, so the studio's own python runs it.
"""
import json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERVER = "http://127.0.0.1:8188"
MODEL = {"unet": "z_image_turbo_int8_convrot.safetensors", "clip": "qwen_3_4b_fp8_mixed.safetensors", "vae": "ae.safetensors"}
NEGATIVE_HINT = " Clean edges, crisp pixels, no blur, no watermark, no signature, no text, no letters, no people."


def call(path, data=None, timeout=60):
    req = urllib.request.Request(SERVER + path, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Content-Type": "application/json"} if data is not None else {})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read()
    return json.loads(body) if body[:1] in (b"{", b"[") else body


def workflow(prompt, seed, w, h, steps=8):
    """Z-Image-Turbo as in ComfyUI's own image_z_image_turbo_int8 template."""
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": MODEL["unet"], "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": MODEL["clip"], "type": "lumina2", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": MODEL["vae"]}},
        "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": 3}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": prompt}},
        "6": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["5", 0]}},
        "7": {"class_type": "EmptySD3LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "8": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["5", 0], "negative": ["6", 0], "latent_image": ["7", 0],
                                                   "seed": seed, "steps": steps, "cfg": 1, "sampler_name": "res_multistep", "scheduler": "simple", "denoise": 1}},
        "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["3", 0]}},
        "10": {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": "doi7/painter"}},
    }


def paint(prompt, seed, w, h, out):
    job = call("/prompt", {"prompt": workflow(prompt, seed, w, h), "client_id": "doi7-painter"})
    pid = job["prompt_id"]
    for _ in range(600):
        time.sleep(1)
        hist = call("/history/" + pid)
        if pid in hist:
            st = hist[pid].get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError("ComfyUI error: " + json.dumps(st.get("messages", []))[:400])
            for node in hist[pid].get("outputs", {}).values():
                for im in node.get("images", []):
                    q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
                    data = call("/view?" + q, timeout=120)
                    if len(data) < 20000:
                        raise RuntimeError("image too small (%d bytes): blank?" % len(data))
                    out.write_bytes(data)
                    return len(data)
    raise RuntimeError("timed out waiting for the painter")


def stage_prompts():
    text = (HERE / "chatgpt" / "PROMPTS-100-MAP.md").read_text(encoding="utf8")
    out = {}
    for m in re.finditer(r"^## m(\d{3})\.png.*?```\n(.*?)\n```", text, re.S | re.M):
        out[int(m.group(1))] = " ".join(m.group(2).split())
    return out


def stages(spec):
    got = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        got += range(int(a), int(b or a) + 1)
    return [s for s in got if 1 <= s <= 100]


def main(argv):
    global SERVER
    if "--server" in argv:
        SERVER = argv[argv.index("--server") + 1].rstrip("/")
    if "--check" in argv or not argv:
        try:
            dev = call("/system_stats")["devices"][0]
            print("PAINTER OK", dev["name"], int(dev["vram_total"] / 2**20), "MB")
            return 0
        except OSError as e:
            print("PAINTER DOWN", e)
            return 1
    if argv[0] == "bg":
        prompts, outdir, redo = stage_prompts(), HERE / "bg", "--redo" in argv
        outdir.mkdir(exist_ok=True)
        done = fail = 0
        for s in stages(argv[1] if len(argv) > 1 else "1-100"):
            out = outdir / ("m%03d.png" % s)
            if out.exists() and not redo:
                continue
            t0 = time.time()
            try:
                n = paint(prompts[s] + NEGATIVE_HINT, s * 7919 + 17, 1344, 896, out)
                done += 1
                print("painted m%03d.png %d KB %.0fs" % (s, n // 1024, time.time() - t0), flush=True)
            except (RuntimeError, OSError, KeyError) as e:
                fail += 1
                print("FAILED m%03d: %s" % (s, e), flush=True)
        print("PAINTER BG done=%d failed=%d" % (done, fail))
        return 1 if fail else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
