"""Layer cutter (P21): takes each painted map apart into layers by kind (water, trees, fire, houses...), so that water can flow
and trees can sway on their own. Runs SAM 3.1 on the local ComfyUI server; needs ComfyUI's python (Pillow, numpy).

  python_embeded\\python.exe layer19.py cut 1-100 [--redo] [--refine N]   bg/lop/mNNN-kind.png, white where the kind is
  python_embeded\\python.exe layer19.py pack 1-100              what the game needs: bg/lop/lop.json (where liquid is, what moves) and mNNN-dong.png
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


MW, MH = 1280, 896   # the map at twice its own pixels (40 x 28 tiles of 16)
CODE = {"water": 1, "lava": 2, "fire": 3, "tree": 4, "bush": 5, "flag": 6, "smoke": 7, "boat": 8}


def pack(n):
    """One map: the liquid grid (2 px cells, bridges cut out of it), the moving parts with their feet, and the picture of codes."""
    import base64
    import numpy as np
    from PIL import Image
    from scipy import ndimage as nd
    pic = Image.open(BG / ("m%03d.jpg" % n)).convert("RGB"); sc = max(MW / pic.width, MH / pic.height)
    size = (round(pic.width * sc), round(pic.height * sc)); left, top = (size[0] - MW) // 2, (size[1] - MH) // 2; box = (left, top, left + MW, top + MH)
    rgb = np.asarray(pic.resize(size, Image.LANCZOS).crop(box)).astype("float32"); red, green, blue = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    m = {k: np.zeros((MH, MW), bool) for k in KINDS}
    for k in kinds_of(n): m[k] = np.asarray(Image.open(OUT / ("m%03d-%s.png" % (n, k))).convert("L").resize(size, Image.BILINEAR).crop(box)) > 127
    def keep(k, least, test, most=1.0):
        lab, c = nd.label(m[k]); out = np.zeros_like(m[k])
        for i, s in enumerate(nd.find_objects(lab)):
            part = lab[s] == i + 1; a = part.sum()
            if least <= a <= most * MW * MH and test(rgb[s][part]): out[s] |= part
        m[k] = out
    mean = lambda f: (lambda px: f(*px.mean(0)))
    m["water"] &= ~m["bridge"]   # the boards would colour the water brown
    keep("water", 250, (lambda q: True) if (n - 1) // 10 == 1 else mean(lambda R, G, B: B > R + 4 or (G > R + 4 and B > R - 10)), 0.4)   # blue, or mossy green; never brown like the ground nor yellow-green like grass; the forest's streams are amber in the autumn light
    m["lava"] &= nd.binary_dilation((red > 140) & (red > blue + 80), iterations=2)   # what glows flows: the dark slope of a volcano is rock
    keep("lava", 40, mean(lambda R, G, B: R > 1.35 * G and R > 1.6 * B), 0.015 if n < 11 else 0.3)
    keep("fire", 12, mean(lambda R, G, B: R > 1.3 * B and R > 110), 0.02)
    keep("smoke", 200, mean(lambda R, G, B: max(R, G, B) - min(R, G, B) < 45), 0.03)
    keep("tree", 300, lambda px: True, 0.12 if not 31 <= n <= 40 else 0);   # no trees down the mine
    for k, most in (("house", 0.08), ("wall", 0.08), ("thing", 0.03), ("tent", 0.04), ("bridge", 0.08)): keep(k, 20, lambda px: True, most)   # a layer that covers the whole field is a mistake
    keep("bush", 60, lambda px: True, 0.012); keep("flag", 60, lambda px: True, 0.01); keep("boat", 300, lambda px: True, 0.04); keep("lamp", 30, lambda px: True, 0.01)
    liquid = m["water"] | m["lava"] if n > 10 else m["water"]
    near = nd.binary_dilation(liquid, iterations=10); lab, c = nd.label(nd.binary_closing(m["bridge"], iterations=3))   # loose planks on the ground are no bridge
    bridge = np.isin(lab, [i for i in np.unique(lab[near & (lab > 0)]) if (near & (lab == i)).sum() > 0.06 * (lab == i).sum()]) if c else np.zeros_like(liquid)
    wet = nd.binary_closing(np.pad(liquid, 8, mode="edge"), iterations=5)[8:-8, 8:-8] & ~bridge
    lab, c = nd.label(wet); sizes = nd.sum(wet, lab, range(1, c + 1)) if c else []; wet = np.isin(lab, [i + 1 for i, a in enumerate(sizes) if a > 400])
    cells = lambda a: base64.b64encode(np.packbits(a.reshape(MH // 4, 4, MW // 4, 4).mean((1, 3)) > 0.5)).decode()
    code = np.zeros((MH, MW), "uint8"); solid = m["house"] | m["tent"] | m["thing"] | m["lamp"] | m["wall"] | bridge
    for k in ("water", "lava"): code[m[k] & ~solid] = CODE[k]
    for k in ("bush", "tree", "flag", "boat", "smoke", "fire"): code[m[k] & ~(m["tent"] | bridge if k in ("bush", "tree", "flag") else np.zeros_like(bridge))] = CODE[k]
    parts = []
    for k in ("tree", "bush", "flag", "boat", "smoke", "fire"):
        lab, c = nd.label(code == CODE[k])
        for i, s in enumerate(nd.find_objects(lab)):
            a = int((lab[s] == i + 1).sum())
            if a >= {"tree": 300, "bush": 60, "flag": 60, "boat": 300, "smoke": 200, "fire": 12}[k]: parts.append([k, s[1].start / 2, s[0].start / 2, s[1].stop / 2, s[0].stop / 2])
    light = rgb.max(2); lab, c = nd.label(m["lamp"])
    for i, s in enumerate(nd.find_objects(lab)):   # where the lamp itself shines, not its post
        on = lab[s] == i + 1; v = light[s]; hot = on & (v >= np.percentile(v[on], 93)) & (v > 120)
        if hot.sum() > 5: y, x = np.nonzero(hot); parts.append(["lamp", (s[1].start + float(np.median(x))) / 2, (s[0].start + float(np.median(y))) / 2, "#%02x%02x%02x" % tuple(int(q) for q in rgb[s][hot].mean(0))])
    out = {"parts": [[round(q, 1) if isinstance(q, float) else q for q in p] for p in parts]}
    if wet.any(): out["wet"] = cells(wet)
    if bridge.any(): out["bridge"] = cells(bridge)
    if m["mill"].sum() > 800:   # the sails come off the picture whole and what is behind them is filled in from around
        sails = nd.binary_dilation(m["mill"], iterations=2); hole = nd.binary_dilation(sails, iterations=3); ys, xs = np.nonzero(sails); half = int(max(np.ptp(xs), np.ptp(ys)) / 2) + 8; mx, my = int((xs.min() + xs.max()) / 2), int((ys.min() + ys.max()) / 2)
        if my - half >= -40 and half < 220:
            fill = rgb.copy(); todo = hole.copy()
            for sig in (2, 4, 8, 16, 32):
                w = nd.gaussian_filter((~hole).astype("float32"), sig); ok = todo & (w > 0.05)
                for q in range(3): fill[..., q][ok] = (nd.gaussian_filter(rgb[..., q] * ~hole, sig) / np.maximum(w, 1e-6))[ok]
                todo &= ~ok
            pad = lambda a: np.pad(a, ((half, half), (half, half)) + ((0, 0),) * (a.ndim - 2))[my:my + 2 * half, mx:mx + 2 * half]
            soft = lambda a: pad((nd.gaussian_filter(a.astype("float32"), 0.8) * 255).clip(0, 255))
            both = np.concatenate([np.dstack([pad(rgb), soft(sails)]), np.dstack([pad(fill), soft(hole)])], 1)
            Image.fromarray(both.astype("uint8"), "RGBA").save(OUT / ("m%03d-coi.png" % n), optimize=True); out["mill"] = [mx / 2, my / 2, half / 2]
    im = Image.fromarray(code, "P"); im.putpalette(sum(([i * 28, 0, 0] for i in range(9)), []) + [0] * 741); im.save(OUT / ("m%03d-dong.png" % n), optimize=True)
    return out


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
    if argv[0] == "pack":
        f = OUT / "lop.json"; all_ = json.loads(f.read_text(encoding="utf8")) if f.exists() else {}
        for n in numbers(argv[1]):
            try: all_[str(n)] = pack(n); done += 1; q = all_[str(n)]["parts"]; print("pack m%03d" % n, {k: sum(p[0] == k for p in q) for k in sorted({p[0] for p in q})}, "wet" in all_[str(n)], "bridge" in all_[str(n)], "mill" in all_[str(n)], flush=True)
            except Exception as e: failed += 1; print("FAIL m%03d %r" % (n, e), flush=True)
        f.write_text(json.dumps(all_, separators=(",", ":")), encoding="utf8"); print("PACK done=%d failed=%d %d KB" % (done, failed, f.stat().st_size // 1024)); return 1 if failed else 0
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
