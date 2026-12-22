"""Checks layer19.pack() on small made-up paintings, in the real swamp's colours. Needs Pillow, numpy, scipy: python test_layer19.py"""
import base64, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw
import layer19 as y

W, H, U = 1280, 853, 853 / 28
LEFT = (W - 40 * U) / 2
fails = 0


def ok(good, what):
    global fails
    if not good: fails += 1; print("FAIL", what)


def box(a, b, c, d): return [LEFT + a * U, b * U, LEFT + c * U, d * U]


def paint(n, ground, items):
    im = Image.new("RGB", (W, H), ground); d = ImageDraw.Draw(im); masks = {k: Image.new("1", (W, H)) for k in y.KINDS}
    for kind, colour, where in items:
        if colour: d.rectangle(where, fill=colour)
        ImageDraw.Draw(masks[kind]).rectangle(where, fill=1)
    im.save(y.BG / ("m%03d.jpg" % n), quality=95)
    for k, m in masks.items(): m.save(y.OUT / ("m%03d-%s.png" % (n, k)))
    return y.pack(n)


def grid(e, key): return np.unpackbits(np.frombuffer(base64.b64decode(e[key]), "uint8")).reshape(224, 320) if key in e else np.zeros((224, 320), "uint8")
def at(g, x, row): return int(g[int(row * 8), int(x * 8)])


with tempfile.TemporaryDirectory() as t:
    y.BG = Path(t); y.OUT = y.BG / "lop"; y.OUT.mkdir()
    everything = [0, 0, W, H]
    for name, colour in (("mossy", (71, 84, 68)), ("dark mossy", (71, 80, 64)), ("night", (42, 44, 60)), ("misty", (126, 146, 137)), ("blue", (50, 110, 150))):
        e = paint(21, (90, 72, 50), [("water", colour, box(12, 6, 16, 28)), ("bridge", (83, 68, 50), box(11.5, 13, 16.5, 16)), ("bridge", (87, 74, 54), box(24, 20, 27, 22)), ("flag", None, everything), ("house", None, everything)])
        wet, bridge = grid(e, "wet"), grid(e, "bridge")
        ok(at(wet, 14, 10) and at(wet, 14, 20), name + " water is liquid")
        ok(at(bridge, 14, 14.5) and not at(wet, 14, 14.5), name + " water: the bridge over it is a bridge")
        ok(not at(bridge, 25.5, 21), name + " water: loose planks on dry ground are no bridge")
        ok(not at(wet, 9, 14) and not at(wet, 20, 14), name + " water stays inside its banks")
        ok(not [p for p in e["parts"] if p[0] == "flag"], "a flag that covers the whole field is dropped")
        code = np.asarray(Image.open(y.OUT / "m021-dong.png")); ok(code[20 * 32, 14 * 32] == y.CODE["water"], name + " water moves although a false house covers it"); ok(code[int(14.5 * 32), 14 * 32] == 0, name + " water: the bridge stands still")
    e = paint(21, (90, 72, 50), [("water", None, everything)]); ok("wet" not in e, "brown ground called water is dropped")
    e = paint(21, (90, 72, 50), [("water", (70, 90, 45), box(12, 6, 16, 28))]); ok("wet" not in e, "grass called water is dropped")
    e = paint(84, (60, 30, 25), [("lava", (95, 31, 27), box(5, 2, 15, 10)), ("lava", (222, 87, 10), box(9, 2, 11, 10))]); wet = grid(e, "wet"); ok(at(wet, 10, 6), "the glowing stream is lava"); ok(not at(wet, 6, 6) and not at(wet, 14, 6), "the dark slope beside it is rock")
    e = paint(15, (80, 80, 50), [("water", (119, 79, 34), box(1, 8, 6, 14))]); ok(at(grid(e, "wet"), 3, 11), "an amber forest stream is liquid")
print("LAYER19 " + ("%d checks failed" % fails if fails else "OK")); sys.exit(1 if fails else 0)
