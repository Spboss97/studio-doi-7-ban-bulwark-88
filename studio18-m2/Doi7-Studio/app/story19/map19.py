"""Map builder (P22): a map made layer by layer, like a painting: ground, plants, water, bridges, standing things, air.
What a place MEANS (land, water, bridge) is drawn first, in maps/mNNN.json; the pictures are laid on afterwards and never guess it back.

  python_embeded\\python.exe map19.py paint 3 [--takes 2] [--only a,b]   queue the chapter's pieces (maps/kit03.json) at the painter
  python_embeded\\python.exe map19.py fetch 3                            bring in what is finished: maps/raw/k03-NAME-TAKE.png
  python_embeded\\python.exe map19.py stop 3                             take what is still waiting off the painter's list
  python_embeded\\python.exe map19.py look 3 OUT.jpg                     every take side by side, cut out, to choose from
  python_embeded\\python.exe map19.py build 21 [--steps DIR]             lay map 21 together: maps/m021/ (pictures) and lop.json (what the game must know);
                                                                         --steps saves the painting after every layer

Needs Pillow, numpy and scipy (ComfyUI's python). Pictures stay on the studio's computer.
"""
import json, sys, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from painter19 import call, workflow

HERE = Path(__file__).resolve().parent
MAPS, RAW = HERE / "maps", HERE / "maps" / "raw"
KEY = " One isolated object, all of it in the picture, centered with a wide empty margin. The background is one flat solid magenta colour #FF00FF from edge to edge, also directly below the object."


def kit(ch): return json.loads((MAPS / ("kit%02d.json" % ch)).read_text(encoding="utf8"))


def jobs(ch, takes, only):
    k = kit(ch)
    for name, s in k["surfaces"].items():
        if not only or name in only:
            for t in range(takes): yield name, t, s["say"], s["size"]
    for name, s in k["pieces"].items():
        if not only or name in only:
            for t in range(takes): yield name, t, k["style"] + " " + s["say"][0].upper() + s["say"][1:] + "." + KEY, (1024, 1024)


def paint(ch, takes, only, first=0):
    RAW.mkdir(parents=True, exist_ok=True); book = RAW / ("k%02d.json" % ch); ids = json.loads(book.read_text()) if book.is_file() else {}
    for name, t, prompt, (w, h) in jobs(ch, takes, only):
        t += first; ids["%s-%d" % (name, t)] = call("/prompt", {"prompt": workflow(prompt, 2100 + 977 * t + sum(map(ord, name)), w, h), "client_id": "doi7-map"})["prompt_id"]
    book.write_text(json.dumps(ids, indent=0)); print("queued; in the book:", len(ids))


def fetch(ch):
    ids = json.loads((RAW / ("k%02d.json" % ch)).read_text()); got = wait = 0
    for key, pid in ids.items():
        out = RAW / ("k%02d-%s.png" % (ch, key)); note = out.with_suffix(".id")
        if out.is_file() and note.is_file() and note.read_text() == pid: got += 1; continue
        hist = call("/history/" + pid)
        if pid not in hist: wait += 1; continue
        if hist[pid].get("status", {}).get("status_str") == "error": print("ERROR", key, json.dumps(hist[pid]["status"].get("messages", []))[-300:]); continue
        for node in hist[pid]["outputs"].values():
            for im in node.get("images", []):
                out.write_bytes(call("/view?" + urllib.parse.urlencode({"filename": im["filename"], "subfolder": im["subfolder"], "type": im["type"]}), timeout=120)); note.write_text(pid); got += 1
    print("have", got, "still painting", wait); return wait


def stop(ch):
    """Take this builder's own waiting jobs off the painter's list; nobody else's."""
    book = RAW / ("k%02d.json" % ch); ids = json.loads(book.read_text()); mine = {i for q, i in ids.items() if not (RAW / ("k%02d-%s.png" % (ch, q))).is_file()}; wait = [q[1] for q in call("/queue").get("queue_pending", []) if q[1] in mine]
    if wait: call("/queue", {"delete": wait})
    book.write_text(json.dumps({q: i for q, i in ids.items() if i not in mine or i in {j[1] for j in call("/queue").get("queue_running", [])}}, indent=0))
    print("taken off the list:", len(wait))


def cut(path):
    """The object without its magenta: told by hue, so the darker pink of a shadow goes too. Returns an RGBA picture cropped to the object."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage as nd
    a = np.asarray(Image.open(path).convert("RGB")).astype("float32"); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    white = nd.label(a.min(2) > 235)[0]; edge = np.unique(np.concatenate([white[0], white[-1], white[:, 0], white[:, -1]])); frame = nd.binary_dilation(np.isin(white, edge[edge > 0]), iterations=5)   # now and then a white frame is painted round the magenta
    pink = (np.minimum(r, b) - g) / np.maximum(a.max(2), 40); rim = np.ones(pink.shape, bool); m = pink.shape[0] // 8; rim[m:-m, m:-m] = False; rim &= ~frame
    base = float(np.median(pink[rim]))   # some come on a dull mauve instead: the measure follows the background
    if base < 0.05: raise ValueError(path.name + ": the background is not magenta")
    lo, hi = min(0.10, base * 0.3), min(0.32, base * 0.72); alpha = (1 - np.clip((pink - lo) / (hi - lo), 0, 1)) * ~frame
    lab, n = nd.label(alpha > 0.5)
    if n:   # specks left in the empty margin
        size = nd.sum(alpha > 0.5, lab, range(1, n + 1)); small = np.isin(lab, [i + 1 for i, s in enumerate(size) if s < 60]); alpha[small] = 0
        alpha *= nd.binary_dilation((alpha > 0.5), iterations=2)
    over = np.clip(np.minimum(r, b) - g, 0, None); a[..., 0] -= over; a[..., 2] -= over   # the pink cast of the edge
    ys, xs = np.nonzero(alpha > 0.4)
    if len(xs) < 300: raise ValueError(path.name + ": nothing left after the cut")
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    return Image.fromarray(np.dstack([a.clip(0, 255), alpha * 255]).astype("uint8"), "RGBA").crop(box)


def look(ch, out):
    from PIL import Image, ImageDraw
    k = kit(ch); names = list(k["surfaces"]) + list(k["pieces"]); files = {n: sorted(RAW.glob("k%02d-%s-[0-9]*.png" % (ch, n))) for n in names}
    cells = [(n, f) for n in names for f in files[n]]; S, cols = 220, 8
    sheet = Image.new("RGB", (S * cols, (S + 14) * ((len(cells) + cols - 1) // cols)), (92, 98, 88)); d = ImageDraw.Draw(sheet)
    for i, (n, f) in enumerate(cells):
        x, y = i % cols * S, i // cols * (S + 14)
        try:
            im = Image.open(f).convert("RGB").convert("RGBA") if n in k["surfaces"] else cut(f)
            im.thumbnail((S - 6, S - 6)); sheet.paste(im, (x + 3, y + 14), im)
        except ValueError as e: d.text((x + 3, y + 40), "CUT FAILED", fill=(255, 80, 80)); print(e)
        d.text((x + 3, y + 1), f.stem[4:], fill=(255, 255, 255))
    sheet.save(out, quality=88); print("sheet", len(cells), out)


U, W, H = 40, 40, 28   # a tile is 40 px in every picture, so ground and things have the same grain
CELL = 5               # the game's cell of 2 px


def rough(seed, step, shape=None):
    """Smooth noise about 0, from -1 to 1, with hills about `step` tiles wide."""
    import numpy as np
    from scipy import ndimage as nd
    h, w = shape or (H * U, W * U); n = np.random.RandomState(seed).uniform(-1, 1, (int(h / U / step) + 4, int(w / U / step) + 4))
    a = nd.zoom(n, step * U / 4, order=3); a = nd.zoom(a[:h // 4 + 2, :w // 4 + 2], 4, order=1); return a[:h, :w]


def field(shapes, bend, wide=0.0):
    """Distance in tiles to the edge of the shapes, below 0 inside. A line is [x, y, width]...; a pool is x, y, rx, ry."""
    import numpy as np
    y, x = np.mgrid[0:H * U, 0:W * U].astype("float32") / U; d = np.full(x.shape, 99, "float32")
    for s in shapes:
        if "pool" in s:
            a, b, rx, ry = s["pool"]; q = np.hypot((x - a) / rx, (y - b) / ry); d = np.minimum(d, (q - 1) * min(rx, ry)); continue
        for (ax, ay, aw), (bx, by, bw) in zip(s["line"], s["line"][1:]):
            t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
            d = np.minimum(d, np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)) - (aw + t * (bw - aw)) / 2)
    return d + bend - wide


def step01(v, a, b):
    import numpy as np
    t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def meaning(m):
    """The grid the game walks on, from the plan alone: no picture is read. Returns distances and masks at 40 px a tile."""
    import numpy as np
    bend = rough(m["seed"], 1.6) * 0.42 + rough(m["seed"] + 1, 0.5) * 0.12
    deep, low = field(m["water"], bend), field(m.get("shallow", []), bend * 0.6)
    y, x = np.mgrid[0:H * U, 0:W * U].astype("float32") / U; over = np.zeros(x.shape, bool)
    for b in m.get("bridges", []):
        (ax, ay), (bx, by), w = b["from"], b["to"], b["wide"] / 2
        over |= (x >= min(ax, bx) - (w if ax == bx else 0)) & (x <= max(ax, bx) + (w if ax == bx else 0)) & (y >= min(ay, by) - (w if ay == by else 0)) & (y <= max(ay, by) + (w if ay == by else 0))
    return deep, low, over


def pack_bits(mask):
    import base64
    import numpy as np
    return base64.b64encode(np.packbits(mask.reshape(H * U // CELL, CELL, W * U // CELL, CELL).mean((1, 3)) > 0.5)).decode()


def build(n, steps=None, flat=False):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    from scipy import ndimage as nd
    m = json.loads((MAPS / ("m%03d.json" % n)).read_text(encoding="utf8")); k = kit(m["kit"]); P = k["pieces"]; pick = k.get("pick", {})
    out = MAPS / ("m%03d" % n); out.mkdir(exist_ok=True); R = np.random.RandomState(m["seed"]); size = (W * U, H * U)
    raw = lambda name: RAW / ("k%02d-%s-%d.png" % (m["kit"], name, pick.get(name, 0)))
    tone = k.get("tone", {})
    def surface(name, wh=size):
        im = Image.open(raw(name)).convert("RGB"); cut_ = k.get("crop", {}).get(name)
        if cut_:   # only the good part of the painting, laid out again and again with every second one mirrored, so there is no seam
            im = im.crop([round(v * q) for v, q in zip(cut_, (im.width, im.height) * 2)]); a = np.asarray(im); a = np.concatenate([a, a[:, ::-1]], 1); a = np.concatenate([a, a[::-1]], 0)
            im = Image.fromarray(np.tile(a, (wh[1] // a.shape[0] + 1, wh[0] // a.shape[1] + 1, 1))[:wh[1], :wh[0]])
        a = np.asarray(im.resize(wh, Image.LANCZOS)).astype("float32")
        small = nd.gaussian_filter(a[::8, ::8], (20, 20, 0)); a = a - np.asarray([np.asarray(Image.fromarray(small[..., c]).resize(wh, Image.BILINEAR)) for c in range(3)]).transpose(1, 2, 0) + a.mean((0, 1))   # an even ground: the painter's own light and dark patches would read as shapes
        return a * np.array(tone.get(name, [1, 1, 1]), "float32")
    stock = {}
    def piece(name, scale=1.0, flip=False):
        if name not in stock:
            im = cut(raw(name)); h = P[name]["tall"] * U; stock[name] = im.resize((max(1, round(im.width * h / im.height)), max(1, round(h))), Image.LANCZOS)
            if name in tone or "*" in tone: stock[name] = Image.merge("RGBA", [c.point(lambda v, f=f: min(255, int(v * f))) for c, f in zip(stock[name].split(), list(tone.get(name) or tone["*"]) + [1])])
        im = stock[name]
        if scale != 1: im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)
        return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    # ---- meaning
    deep, low, over = meaning(m); wet, puddle = deep < 0, (low < 0) & (deep > 0.15)
    road = field([{"line": r} for r in m["road"]], rough(m["seed"] + 5, 1.2) * 0.5)
    # ---- layer 1: the ground
    land = surface("mud"); shot = []
    def show(tag, img): shot.append((tag, img.convert("RGB")))
    show("1-nen-dat", Image.fromarray(land.clip(0, 255).astype("uint8")))
    # ---- layer 2: plants that lie on the ground
    hill = rough(m["seed"] + 2, 2.6) * 0.75 + rough(m["seed"] + 3, 0.8) * 0.35 + rough(m["seed"] + 4, 0.16) * 0.22
    green = step01(hill + 0.45 * np.exp(-np.maximum(deep, 0) / 0.9) - 0.75 * step01(-road, -0.9, 0.35) + 0.12, -0.05, 0.22)
    land = land * (1 - green[..., None]) + surface("grass") * green[..., None]
    damp = np.maximum(np.exp(-np.maximum(deep, 0) / 0.35) * 0.42, np.exp(-np.abs(low) / 0.22) * 0.45); land *= (1 - damp * ~wet)[..., None]   # wet earth is darker
    sheet = Image.fromarray(land.clip(0, 255).astype("uint8")).convert("RGBA"); show("2-co-reu", sheet)
    def lay(name, x, y, flip=False, scale=1.0, turn=0):   # flat on the ground: centred on x, y
        im = piece(name, scale, flip)
        if turn: im = im.rotate(turn, Image.BICUBIC, expand=True)
        sheet.alpha_composite(im, (max(0, min(size[0] - im.width, round(x * U - im.width / 2))), max(0, min(size[1] - im.height, round(y * U - im.height / 2)))))
    for _ in range(int(m.get("leaves", 150))):
        x, y = R.uniform(1, W - 1), R.uniform(7, 26); i = int(y * U), int(x * U)
        if deep[i] > 0.7 and not over[i] and low[i] > 0.4: lay("leaves", x, y, R.rand() < 0.5, R.uniform(0.7, 1.1), R.uniform(0, 360))
    for q in m.get("flat", []):
        if q[0] != "stones": lay(q[0], q[1], q[2], "flip" in q[3:]); continue
        for i in range(5): lay("stones", q[1] + (i - 2) * 0.95 + R.uniform(-0.2, 0.2), q[2] + (0.35 if i % 2 else -0.25) + R.uniform(-0.15, 0.15), R.rand() < 0.5, R.uniform(0.75, 1.15), R.uniform(0, 360))   # a trodden row, no two alike
    # ---- layer 3: water below the land; the land gets a hole with a bank
    lip = nd.binary_dilation(~wet, np.array([[1]] * 13 + [[0]] * 12, bool)) & wet   # the bank one sees: water just below (south of) land
    a = np.asarray(sheet).astype("float32"); rgb = a[..., :3]; depth = np.zeros(wet.shape, "float32")
    from_top = np.where(wet, 0, 1); run = np.zeros(wet.shape, "float32")
    for r in range(1, wet.shape[0]): run[r] = np.where(wet[r], run[r - 1] + 1, 0)
    face = lip & (run > 0) & (run < 13); src = np.maximum(0, np.arange(H * U)[:, None] - run.astype(int)); cols = np.arange(W * U)[None, :]
    dark = (0.62 - 0.32 * run / 13)[..., None]; rgb = np.where(face[..., None], rgb[src, np.broadcast_to(cols, src.shape)] * dark, rgb)
    alpha = np.where(face, 1.0, step01(deep, -0.02, 0.05)); alpha *= 1 - 0.8 * step01(-low, 0, 0.16) * (deep > 0.15)   # a puddle lets half the water through
    water = surface("water"); depth = step01(-deep, 0.1, 1.7)[..., None]; water = water * (1.12 - 0.34 * depth)
    far = Image.open(raw("far")).convert("RGB").resize((size[0], round(7.2 * U)), Image.LANCZOS) if m.get("far", True) else None
    if far is not None:
        fa = np.asarray(far).astype("float32") * np.array(tone.get("far", [1, 1, 1]), "float32"); hgt = fa.shape[0]; fade = 1 - step01(np.arange(hgt) / U, 3.2, 6.6)[:, None, None]
        water[:hgt] = water[:hgt] * (1 - fade) + fa * fade
    ring = lambda c, w: (np.clip(1 - np.abs(-deep - c + rough(m["seed"] + 9, 0.35) * 0.05) / w, 0, 1) * wet * ~face * (rough(m["seed"] + 8, 0.9) > -0.35)) * (np.arange(H * U)[:, None] > 6.2 * U)
    Image.fromarray(water.clip(0, 255).astype("uint8")).save(out / "nuoc.webp", quality=90)
    for i, (c, w) in enumerate(((0.10, 0.05), (0.24, 0.05), (0.42, 0.045))):
        s = Image.fromarray((ring(c, w) * 255).astype("uint8")).resize((size[0] // 2, size[1] // 2), Image.BILINEAR); Image.merge("LA", [Image.new("L", s.size, 255), s]).save(out / ("bot%d.png" % i), optimize=True)
    sheet = Image.fromarray(np.dstack([rgb.clip(0, 255), alpha * 255]).astype("uint8"), "RGBA")
    under = Image.fromarray(water.clip(0, 255).astype("uint8")).convert("RGBA")
    for i in (0, 1): f = Image.open(out / ("bot%d.png" % i)).convert("RGBA").resize(size); f.putalpha(f.getchannel("A").point(lambda v: v // 3)); under.alpha_composite(f)
    view = lambda: Image.alpha_composite(under, sheet)
    show("3-nuoc", view())
    # ---- layer 4: bridges, board by board, with their shadow on the water
    things = []; shade = Image.new("L", size, 0); d = ImageDraw.Draw(shade)
    for b in m.get("bridges", []):
        (ax, ay), (bx, by), w = b["from"], b["to"], b["wide"]; flat_ = ay == by; box = (ax, ay - w / 2, bx, by + w / 2) if flat_ else (ax - w / 2, ay, bx + w / 2, by)
        d.rectangle([v * U for v in (box[0] + 0.1, box[1] + 0.25, box[2] + 0.1, box[3] + 0.4)], fill=150)
    sh = Image.new("RGBA", size, (4, 10, 12, 255)); sh.putalpha(shade.filter(ImageFilter.GaussianBlur(5))); sheet = Image.alpha_composite(sheet, sh)
    for b in m.get("bridges", []):
        (ax, ay), (bx, by), w = b["from"], b["to"], b["wide"]; flat_ = ay == by; length = (bx - ax) if flat_ else (by - ay); thick = 0.5; count = round(length / thick)
        plank = piece("board").resize((round((w + 0.25) * U), round(thick * U) + 1), Image.LANCZOS)
        for i in range(count):
            im = plank.transpose(Image.FLIP_LEFT_RIGHT) if R.rand() < 0.5 else plank; shade_ = R.uniform(0.82, 1.08); im = Image.merge("RGBA", [c.point(lambda v, f=shade_: min(255, int(v * f))) if j < 3 else c for j, c in enumerate(im.split())])
            im = im.rotate((90 if flat_ else 0) + R.uniform(-1.6, 1.6), Image.BICUBIC, expand=True); off = R.uniform(-0.06, 0.06)
            x, y = (ax + (i + 0.5) * length / count, ay + off) if flat_ else (ax + off, ay + (i + 0.5) * length / count)
            sheet.alpha_composite(im, (round(x * U - im.width / 2), round(y * U - im.height / 2)))
        for i in range(3 if length > 5 else 2):
            t = i / (2 if length > 5 else 1)
            for side in (-1, 1): things.append(["post", ax + (0.2 + t * (length - 0.4)) if flat_ else ax + side * (w / 2 + 0.02), ay + side * (w / 2) + 0.12 if flat_ else ay + 0.3 + t * (length - 0.4)])
    show("4-cau", view())
    # ---- layer 5: what stands up. The foot decides who is in front and what one bumps into
    for q in m["things"]: things.append(list(q))
    def spare(x, y): return all(abs(x - q[1]) > 0.9 or abs(y - q[2]) > 0.7 for q in things)
    plants = []
    for _ in range(5000):
        if len(plants) >= m.get("plants", 230): break
        x, y = R.uniform(0.4, W - 0.4), R.uniform(6.6, 27); i = int(y * U), int(x * U)
        if deep[i] < 0.25 or over[i] or low[i] < 0.2 or green[i] < 0.6 or not spare(x, y) or any(abs(x - q[1]) < 0.7 and abs(y - q[2]) < 0.4 for q in plants): continue
        plants.append([["tuft_a", "tuft_a", "tuft_b", "fern"][R.randint(4)], round(x, 2), round(y, 2)] + (["flip"] if R.rand() < 0.5 else []))
    grove = rough(m["seed"] + 6, 2.2)
    for _ in range(4000):   # reeds have their feet in the edge of the water
        if sum(q[0].startswith("reeds") for q in plants) >= m.get("reeds", 46): break
        x, y = R.uniform(0.3, W - 0.3), R.uniform(6.4, 27.6); i = min(H * U - 1, int(y * U)), int(x * U)
        if not -0.45 < deep[i] < 0.12 or over[max(0, i[0] - 60):i[0] + 60, max(0, i[1] - 50):i[1] + 50].any() or not spare(x, y) or any(abs(x - q[1]) < 0.9 and abs(y - q[2]) < 0.6 for q in plants if q[0].startswith("reeds")): continue
        if grove[i] < -0.1: continue
        plants.append([["reeds_a", "reeds_b"][R.randint(2)], round(x, 2), round(y, 2)] + (["flip"] if R.rand() < 0.5 else []))
    stand = things + plants; blob = Image.new("L", size, 0); d = ImageDraw.Draw(blob)
    for q in stand:   # a soft shadow where it touches the ground
        w = max(P[q[0]]["foot"][0], piece(q[0]).width / U * (0.45 if P[q[0]].get("anchor", 0.5) == 0.5 else 0.2)) / 2; hgt = max(0.12, min(0.5, w * 0.34)); i = min(H * U - 1, int(q[2] * U)), min(W * U - 1, int(q[1] * U))
        if deep[i] > -0.1 or over[i]: d.ellipse([(q[1] - w) * U, (q[2] - hgt) * U, (q[1] + w) * U, (q[2] + hgt * 0.7) * U], fill=120)
    sh = Image.new("RGBA", size, (8, 10, 8, 255)); sh.putalpha(Image.fromarray((np.asarray(blob.filter(ImageFilter.GaussianBlur(4))).astype("float32") * (np.asarray(sheet)[..., 3] / 255)).astype("uint8"))); sheet = Image.alpha_composite(sheet, sh)
    sheet.save(out / "dat.webp", quality=90, alpha_quality=95)
    # the pieces on one sheet
    names = sorted({q[0] for q in stand} | ({"lily"} if m.get("lily") else set()), key=lambda c: -piece(c).height); x = y = row = 0; at = {}; AW = 1600
    for c in names:
        im = piece(c)
        if x + im.width > AW: x, y, row = 0, y + row + 2, 0
        at[c] = [x, y, im.width, im.height, P[c].get("anchor", 0.5)]; x += im.width + 2; row = max(row, im.height)
    atlas = Image.new("RGBA", (AW, y + row), (0, 0, 0, 0))
    for c, (x, y, *_) in at.items(): atlas.paste(piece(c), (x, y))
    atlas.save(out / "vat.webp", quality=92, alpha_quality=100)
    foot = []
    for q in things:
        p = P[q[0]]; (w, dp) = p["foot"]
        if p["block"] != "none": foot.append([round(v, 2) for v in (q[1] - w / 2, q[2] - dp * 0.75, q[1] + w / 2, q[2] + dp * 0.25)] + ([1] if p["block"] == "walk" else []))
    e = m["edge"]; dry = over & (deep < 0.3)
    info = {"room": {"L": e["L"], "T": e["T"], "R": e["R"], "B": e["B"], "cutL": 0, "cutR": 0, "boxes": foot}, "wet": pack_bits(wet & ~over), "bridge": pack_bits(dry), "slow": pack_bits(puddle & ~over), "people": m["people"],
            "atlas": at, "stand": [[q[0], round(q[1], 2), round(q[2], 2), 1 if "flip" in q[3:] else 0] for q in stand], "lily": m.get("lily", []), "moves": {c: P[c]["moves"] for c in at}, "lights": {c: P[c]["light"] for c in at if "light" in P[c]}}
    (out / "lop.json").write_text(json.dumps(info, separators=(",", ":")))
    whole = view()
    for q in m.get("lily", []): im = piece("lily"); whole.alpha_composite(im, (max(0, round(q[0] * U - im.width / 2)), round(q[1] * U - im.height / 2)))
    def put(img, some):
        for q in sorted(some, key=lambda q: q[2]):
            im = piece(q[0], 1, "flip" in q[3:]); ax = P[q[0]].get("anchor", 0.5); ax = 1 - ax if "flip" in q[3:] else ax; x, y = round(q[1] * U - im.width * ax), round(q[2] * U - im.height + 0.12 * U); cx, cy = max(0, -x), max(0, -y); part = im.crop((cx, cy, min(im.width, size[0] - x), min(im.height, size[1] - y)))
            if part.width > 0 and part.height > 0: img.alpha_composite(part, (x + cx, y + cy))
    small = whole.copy(); put(small, plants); show("5-cay-co-lau-say", small); put(whole, stand); show("6-vat-dung", whole)
    mark = Image.fromarray(np.dstack([np.where(wet & ~over, 230, np.where(dry, 255, np.where(puddle, 90, 0))), np.where(wet & ~over, 40, np.where(dry, 210, np.where(puddle, 200, 0))), np.where(wet & ~over, 40, np.where(dry, 0, np.where(puddle, 255, 0))), np.where((wet & ~over) | dry | puddle, 105, 0)]).astype("uint8"), "RGBA"); g = whole.copy(); g.alpha_composite(mark); d = ImageDraw.Draw(g)
    for f in foot: d.rectangle([v * U for v in f[:4]], outline=(255, 0, 255) if len(f) < 5 else (255, 160, 0), width=3)
    for i, (x, y) in enumerate(m["people"]): d.ellipse([x * U - 8, y * U - 8, x * U + 8, y * U + 8], fill=(255, 255, 255)); d.text((x * U - 3, y * U - 6), str(i), fill=(0, 0, 0))
    show("7-kiem-tra", g)
    if steps:
        Path(steps).mkdir(parents=True, exist_ok=True)
        for tag, im in shot: im.save(Path(steps) / ("m%03d-%s.jpg" % (n, tag)), quality=90)
    print("BUILD19 map", n, len(things), "things", len(plants), "plants", sum(f.stat().st_size for f in out.iterdir()) // 1024, "KB"); return info


def main(argv):
    opt = lambda name, d: argv[argv.index(name) + 1] if name in argv else d
    if len(argv) < 2: print(__doc__); return 2
    ch = int(argv[1])
    if argv[0] == "paint": paint(ch, int(opt("--takes", 2)), [q for q in opt("--only", "").split(",") if q], int(opt("--first", 0)))
    elif argv[0] == "fetch": fetch(ch)
    elif argv[0] == "stop": stop(ch)
    elif argv[0] == "look": look(ch, argv[2])
    elif argv[0] == "build": build(ch, opt("--steps", None))
    else: print(__doc__); return 2
    return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
