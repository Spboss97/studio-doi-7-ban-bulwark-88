"""Layer cutter (P21): takes each painted map apart into layers by kind (water, trees, fire, houses...), so that water can flow
and trees can sway on their own. Runs SAM 3.1 on the local ComfyUI server; needs ComfyUI's python (Pillow, numpy).

  python_embeded\\python.exe layer19.py cut 1-100 [--redo] [--refine N]   bg/lop/mNNN-kind.png, white where the kind is
  python_embeded\\python.exe layer19.py sheet OUT.jpg 1,11,21  the pictures with each layer in its colour, to look at
  python_embeded\\python.exe layer19.py report 1-100           share of the picture each layer takes

--refine redraws every object N times: sharper, but minutes a map instead of seconds. The card is the limit, so one server is enough.

Model: checkpoints/sam3.1_multiplex_fp16.safetensors from huggingface.co/Comfy-Org/sam3.1 (SAM License).
"""
import io, json, sys, time, urllib.parse, urllib.request, uuid
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))   # ComfyUI's embedded python does not look beside the script
from painter19 import SERVER, call

HERE = Path(__file__).resolve().parent
BG, OUT = HERE / "bg", HERE / "bg" / "lop"
# kind: (words asked for, most objects of each, threshold, colour on the sheets)
KINDS = {
    "water": ("water:12, river:8, pond:8, puddle:12", 0.4, (40, 120, 255)),
    "bridge": ("wooden bridge:8, wooden boardwalk:8, wooden pier:8", 0.4, (255, 200, 120)),   # stands over water: walkable
    "lava": ("lava:16, molten lava river:8", 0.45, (255, 90, 0)),
    "fire": ("fire:16, flame:16", 0.4, (255, 230, 0)),
    "tree": ("tree:40, pine tree:40", 0.4, (0, 220, 60)),
    "bush": ("bush:40, grass tuft:40", 0.45, (150, 255, 120)),
    "house": ("house:16, building:16, tower:12", 0.45, (255, 0, 160)),
    "tent": ("tent:10, market stall:8", 0.45, (255, 160, 220)),
    "wall": ("stone wall:16, fence:20", 0.45, (170, 90, 255)),
    "flag": ("flag:20, banner:20", 0.45, (255, 0, 0)),
    "lamp": ("lantern:20, street lamp:20", 0.45, (0, 255, 255)),
    "smoke": ("smoke:12, chimney smoke:12", 0.35, (230, 230, 230)),
    "mill": ("windmill blades:4, windmill sails:4", 0.4, (255, 255, 255)),
    "boat": ("boat:8", 0.5, (150, 75, 0)),
    "thing": ("rock:40, crate:20, barrel:20, treasure chest:8, water well:4, furnace:4, statue:12, gravestone:40, crystal:30, cart:10", 0.45, (255, 140, 60)),
}

# asked for something that is not there, the model points at the ground instead: each chapter is only asked for the liquids it has
ONLY = {"water": (2, 3, 6, 10), "lava": (1, 9), "mill": (1,), "boat": (6, 10), "bridge": (2, 3, 6, 9, 10)}


def kinds_of(n):
    return [k for k in KINDS if (n - 1) // 10 + 1 in ONLY.get(k, range(1, 11))]


def upload(path):
    mark, name = uuid.uuid4().hex, "doi7-" + path.name
    body = ("--%s\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--%s\r\nContent-Disposition: form-data; name=\"image\"; filename=\"%s\"\r\nContent-Type: image/jpeg\r\n\r\n" % (mark, mark, name)).encode() + path.read_bytes() + ("\r\n--%s--\r\n" % mark).encode()
    req = urllib.request.Request(SERVER + "/upload/image", data=body, headers={"Content-Type": "multipart/form-data; boundary=" + mark})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())["name"]


def cut(n, kinds, refine=0):
    flow = {"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "sam3.1_multiplex_fp16.safetensors"}},
            "2": {"class_type": "LoadImage", "inputs": {"image": upload(BG / ("m%03d.jpg" % n))}}}
    for i, k in enumerate(kinds):
        words, threshold, _ = KINDS[k]; a = 10 * (i + 1)
        flow[str(a)] = {"class_type": "CLIPTextEncode", "inputs": {"clip": ["1", 1], "text": words}}
        flow[str(a + 1)] = {"class_type": "SAM3_Detect", "inputs": {"model": ["1", 0], "image": ["2", 0], "conditioning": [str(a), 0], "threshold": threshold, "refine_iterations": refine, "individual_masks": False}}
        flow[str(a + 2)] = {"class_type": "MaskToImage", "inputs": {"mask": [str(a + 1), 0]}}
        flow[str(a + 3)] = {"class_type": "PreviewImage", "inputs": {"images": [str(a + 2), 0]}}
    pid = call("/prompt", {"prompt": flow, "client_id": "doi7-layer"})["prompt_id"]
    for _ in range(600):
        time.sleep(0.5); hist = call("/history/" + pid)
        if pid not in hist: continue
        st = hist[pid].get("status", {})
        if st.get("status_str") == "error": raise RuntimeError(json.dumps(st.get("messages", []))[-900:])
        got = hist[pid].get("outputs", {})
        for i, k in enumerate(kinds):
            im = got[str(10 * (i + 1) + 3)]["images"][0]
            data = urllib.request.urlopen(SERVER + "/view?" + urllib.parse.urlencode({"filename": im["filename"], "subfolder": im.get("subfolder", ""), "type": im["type"]}), timeout=60).read()
            from PIL import Image
            Image.open(io.BytesIO(data)).convert("L").point(lambda v: 255 if v > 127 else 0).convert("1").save(OUT / ("m%03d-%s.png" % (n, k)), optimize=True)
        return
    raise RuntimeError("timed out")


def numbers(spec):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-"); out += range(int(a), int(b or a) + 1)
    return out


def main(argv):
    global OUT
    OUT.mkdir(parents=True, exist_ok=True); done = failed = 0
    if argv[0] == "cut":
        for n in numbers(argv[1]):
            kinds = [k for k in kinds_of(n) if "--redo" in argv or not (OUT / ("m%03d-%s.png" % (n, k))).exists()]
            if not kinds: continue
            t = time.time()
            try: cut(n, kinds, int(argv[argv.index("--refine") + 1]) if "--refine" in argv else 0); done += 1; print("cut m%03d %.0fs" % (n, time.time() - t), flush=True)
            except Exception as e: failed += 1; print("FAIL m%03d %s" % (n, e), flush=True)
        print("LAYER done=%d failed=%d" % (done, failed)); return 1 if failed else 0
    import numpy as np
    from PIL import Image, ImageDraw
    if argv[0] == "report":
        for n in numbers(argv[1]):
            print("m%03d " % n + " ".join("%s %.1f" % (k, 100 * np.asarray(Image.open(OUT / ("m%03d-%s.png" % (n, k)))).mean()) for k in kinds_of(n)))
        return 0
    if len(argv) > 3: OUT = Path(argv[3])
    todo, W, H = numbers(argv[2]), 960, 640
    sheet = Image.new("RGB", (W * 2, H * ((len(todo) + 1) // 2)))
    for i, n in enumerate(todo):
        im = np.asarray(Image.open(BG / ("m%03d.jpg" % n)).convert("RGB")).astype("float32")
        for k in kinds_of(n):
            c = KINDS[k][2]; m = np.asarray(Image.open(OUT / ("m%03d-%s.png" % (n, k)))); im[m] = im[m] * 0.45 + np.array(c) * 0.55
        p = Image.fromarray(im.astype("uint8")).resize((W, H)); d = ImageDraw.Draw(p); d.text((8, 8), "MAP %d" % n, fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
        for j, (k, v) in enumerate(KINDS.items()): d.text((8 + j * 70, H - 16), k, fill=v[2], stroke_width=2, stroke_fill=(0, 0, 0))
        sheet.paste(p, (W * (i % 2), H * (i // 2)))
    sheet.save(argv[1], quality=88); print("sheet", argv[1]); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
