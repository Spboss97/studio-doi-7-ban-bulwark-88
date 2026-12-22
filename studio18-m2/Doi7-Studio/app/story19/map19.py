"""Map builder (P22): a map made layer by layer, like a painting: ground, plants, water, bridges, standing things, air.
What a place MEANS (land, water, bridge) is drawn first, in maps/mNNN.json; the pictures are laid on afterwards and never guess it back.

  python_embeded\\python.exe map19.py paint 3 [--takes 2] [--only a,b]   queue the chapter's pieces (maps/kit03.json) at the painter
  python_embeded\\python.exe map19.py fetch 3                            bring in what is finished: maps/raw/k03-NAME-TAKE.png
  python_embeded\\python.exe map19.py look 3 OUT.jpg                     every take side by side, cut out, to choose from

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
            for t in range(takes): yield name, t, k["style"] + " " + s["say"], s["size"]
    for name, s in k["pieces"].items():
        if not only or name in only:
            for t in range(takes): yield name, t, k["style"] + " A game map object: " + s["say"] + "." + KEY, (1024, 1024)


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


def cut(path):
    """The object without its magenta: told by hue, so the darker pink of a shadow goes too. Returns an RGBA picture cropped to the object."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage as nd
    a = np.asarray(Image.open(path).convert("RGB")).astype("float32"); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    pink = (np.minimum(r, b) - g) / np.maximum(a.max(2), 40)
    alpha = 1 - np.clip((pink - 0.10) / 0.22, 0, 1)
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


def main(argv):
    opt = lambda name, d: argv[argv.index(name) + 1] if name in argv else d
    if len(argv) < 2: print(__doc__); return 2
    ch = int(argv[1])
    if argv[0] == "paint": paint(ch, int(opt("--takes", 2)), [q for q in opt("--only", "").split(",") if q], int(opt("--first", 0)))
    elif argv[0] == "fetch": fetch(ch)
    elif argv[0] == "look": look(ch, argv[2])
    else: print(__doc__); return 2
    return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
