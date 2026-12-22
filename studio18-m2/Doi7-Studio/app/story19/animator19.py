"""Animator (P21): the studio's motion staff member. Brings the painter's objects to life on the local ComfyUI
server with Wan 2.2 TI2V 5B (Apache-2.0): fire flickers, smoke rises, lava bubbles, water ripples, leaves and
banners sway. Each object becomes 25 frames (art/anim_raw/cNN-kind/), then art/anim_pack19.py cuts them and
packs 12 of them into art/anim.png + art/anim.json, which the game plays back and forth.

  python animator19.py anim 1-10           every chapter's moving objects
  python animator19.py anim 9 --redo       again, even if done
  python animator19.py anim 9 bonfire      one object
"""
import json, sys, time, uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import painter19 as P

MODEL = {"unet": "wan2.2_ti2v_5B_fp16.safetensors", "clip": "umt5_xxl_fp8_e4m3fn_scaled.safetensors", "vae": "wan2.2_vae.safetensors"}
SIZE, FRAMES, STEPS = 512, 25, 20
NEGATIVE = ("camera movement, zoom, pan, rotation, the object moving across the frame, changing shape, new objects, people, "
            "text, watermark, blurry, background change, gradient background, shadows on the background")
# what moves, by the object's name (first match wins)
MOTION = [
    (r"stump|river_stones|standing_stones|rubble|bone", None),
    (r"vent$", "the lava in the top glows and pulses softly, everything else stands perfectly still"),
    (r"lava|magma|volcan", "glowing lava bubbles and flows slowly, embers rise, thin smoke drifts up"),
    (r"forge|furnace", "the fire inside the opening glows and flickers softly, everything else stands perfectly still"),
    (r"bonfire|campfire|brazier|fire|torch|candle", "the flames flicker and dance, sparks and embers rise, a little smoke drifts up"),
    (r"lantern|lamp|lighthouse", "the light inside glows and flickers softly, faint glow pulses"),
    (r"fountain|pool|well|mirror|water|waterfall", "the water ripples and shimmers gently, light glints move on the surface"),
    (r"banner|flag|standard", "the cloth banners wave and ripple in the wind"),
    (r"crystal|rune|spire|moonstone|shrine|altar", "magical light pulses slowly inside, tiny sparkles twinkle"),
    (r"reed|cattail|grass|fern|flower|bush|hedge", "the plants sway gently in the wind"),
    (r"tree|oak|pine|willow|birch|yew", "the leaves and branches sway gently in the wind, a few leaves flutter"),
    (r"ghost|mist|fog", "pale mist swirls slowly around it"),
]
import re


def motion_of(kind):
    return next((m for pat, m in MOTION if re.search(pat, kind)), None)   # a None entry means: this one stays still


def upload(path):
    name = "doi7-%s.png" % uuid.uuid4().hex[:12]
    b = "----doi7" + uuid.uuid4().hex
    body = (("--%s\r\nContent-Disposition: form-data; name=\"image\"; filename=\"%s\"\r\nContent-Type: image/png\r\n\r\n" % (b, name)).encode()
            + Path(path).read_bytes() + ("\r\n--%s\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--%s--\r\n" % (b, b)).encode())
    import urllib.request
    req = urllib.request.Request(P.SERVER + "/upload/image", data=body, headers={"Content-Type": "multipart/form-data; boundary=" + b})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())["name"]


def workflow(image, prompt, seed):
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": MODEL["unet"], "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": MODEL["clip"], "type": "wan", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": MODEL["vae"]}},
        "4": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["1", 0], "shift": 8}},
        "5": {"class_type": "LoadImage", "inputs": {"image": image}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": prompt}},
        "7": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": NEGATIVE}},
        "8": {"class_type": "Wan22ImageToVideoLatent", "inputs": {"vae": ["3", 0], "start_image": ["5", 0], "width": SIZE, "height": SIZE, "length": FRAMES, "batch_size": 1}},
        "9": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["6", 0], "negative": ["7", 0], "latent_image": ["8", 0],
              "seed": seed, "steps": STEPS, "cfg": 5, "sampler_name": "uni_pc", "scheduler": "simple", "denoise": 1}},
        "10": {"class_type": "VAEDecode", "inputs": {"samples": ["9", 0], "vae": ["3", 0]}},
        "11": {"class_type": "SaveImage", "inputs": {"images": ["10", 0], "filename_prefix": "doi7/anim"}},
    }


def animate(src, prompt, seed, outdir):
    import urllib.parse
    job = P.call("/prompt", {"prompt": workflow(upload(src), prompt, seed), "client_id": "doi7-animator"})
    pid = job["prompt_id"]
    for _ in range(3600):
        time.sleep(2)
        hist = P.call("/history/" + pid)
        if pid in hist:
            st = hist[pid].get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError("ComfyUI error: " + json.dumps(st.get("messages", []))[-500:])
            imgs = [im for node in hist[pid].get("outputs", {}).values() for im in node.get("images", [])]
            if len(imgs) < FRAMES - 4:
                raise RuntimeError("only %d frames" % len(imgs))
            outdir.mkdir(parents=True, exist_ok=True)
            for i, im in enumerate(imgs):
                q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]})
                (outdir / ("f%02d.png" % i)).write_bytes(P.call("/view?" + q, timeout=120))
            return len(imgs)
    raise RuntimeError("timed out waiting for the animator")


def jobs(chapters, only=None):
    raw = HERE / "art" / "raw"
    for ch in chapters:
        for f in sorted(raw.glob("c%02d-*.png" % ch)):
            kind = f.stem[4:]
            if only and kind != only:
                continue
            m = motion_of(kind)
            if m:
                yield ch, kind, f, ("16-bit pixel art game sprite of %s on a flat magenta background. %s. The camera is completely still, "
                                    "the object stays in the same place and keeps its shape, the flat magenta background never changes. "
                                    "Smooth gentle looping motion." % (kind.replace("_", " "), m[0].upper() + m[1:]))


def main(argv):
    if not argv or argv[0] != "anim":
        print(__doc__); return 2
    spec = argv[1] if len(argv) > 1 and argv[1][0].isdigit() else "1-10"
    only = argv[2] if len(argv) > 2 and not argv[2].startswith("--") else None
    redo = "--redo" in argv
    done = fail = 0
    for ch, kind, src, prompt in jobs([s for s in P.stages(spec) if s <= 10], only):
        out = HERE / "art" / "anim_raw" / ("c%02d-%s" % (ch, kind))
        if (out / "f00.png").exists() and not redo:
            continue
        t0 = time.time()
        try:
            n = animate(src, prompt, ch * 15485863 % 100000 + sum(map(ord, kind)), out)
            done += 1
            print("animated c%02d-%s %d frames %.0fs" % (ch, kind, n, time.time() - t0), flush=True)
        except (RuntimeError, OSError, KeyError) as e:
            fail += 1
            print("FAILED c%02d-%s: %s" % (ch, kind, e), flush=True)
    print("ANIMATOR done=%d failed=%d" % (done, fail), flush=True)
    import subprocess
    r = subprocess.run([P.pack_python(), "-s", str(HERE / "art" / "anim_pack19.py"), str(HERE / "art")])
    return 1 if fail or r.returncode else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
