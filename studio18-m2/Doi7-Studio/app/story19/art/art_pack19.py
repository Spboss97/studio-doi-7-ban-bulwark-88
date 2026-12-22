"""Cut the painter's object pictures (art/raw/cNN-kind.png, drawn on flat magenta) out of their background
and pack them into art/atlas.png + art/sprites.json for the game. Needs Pillow and numpy
(the ComfyUI portable python has both):  python art_pack19.py [ART_DIR]
"""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image

ART = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
BIG = {"great_tree", "city_gate", "broken_tower", "ruined_house", "house", "shipwreck", "lighthouse", "crystal_spire", "mine_mouth", "lava_vent", "standing_stones", "wall_seg"}
ATLAS_W = 2048

# only kinds that never have a square foot of their own; houses, walls and carts rightly end in a corner
NO_TILE = re.compile(r"tree|pine|willow|birch|oak|fern|bush|reeds|mushroom|flower|stump|bonfire|campfire|rock|boulder|totem|post|haystack|barrel")


def on_tile(solid):
    """True when the lower outline is the wide flat V of an isometric ground tile (sides rise 1 for every 2 across)."""
    ys, xs = np.nonzero(solid)
    x0, x1 = xs.min(), xs.max() + 1
    cols = np.arange(x0, x1)
    cols = cols[solid[:, x0:x1].any(axis=0)]
    low = solid.shape[0] - 1 - np.argmax(solid[::-1][:, cols], axis=0)
    c = cols[low >= low.max() - 2].mean()
    left, right = cols < c - 4, cols > c + 4
    if left.sum() < 0.3 * (x1 - x0) or right.sum() < 0.3 * (x1 - x0):
        return False
    for side in (left, right):
        fit = np.polyfit(np.abs(cols[side] - c), low[side], 1)
        off = np.abs(np.polyval(fit, np.abs(cols[side] - c)) - low[side])
        if not -0.72 < fit[0] < -0.38 or np.percentile(off, 85) > 0.035 * (x1 - x0):
            return False
    return True


def cut(path):
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    white = (im.min(axis=2) > 225)      # the painter sometimes leaves a white frame round the magenta
    for _ in range(4):
        rows, cols = np.nonzero(white.mean(axis=1) < 0.7)[0], np.nonzero(white.mean(axis=0) < 0.7)[0]
        if len(rows) and len(cols) and (rows[0] or cols[0] or rows[-1] < len(white) - 1 or cols[-1] < white.shape[1] - 1):
            box = (slice(rows[0] + 2 * (rows[0] > 0), rows[-1] + 1 - 2 * (rows[-1] < len(white) - 1)), slice(cols[0] + 2 * (cols[0] > 0), cols[-1] + 1 - 2 * (cols[-1] < white.shape[1] - 1)))
            im, white = im[box].copy(), white[box]
    border = np.concatenate([im[:8].reshape(-1, 3), im[-8:].reshape(-1, 3), im[:, :8].reshape(-1, 3), im[:, -8:].reshape(-1, 3)])
    key = np.median(border, axis=0)
    dist = np.sqrt(((im - key) ** 2).sum(axis=2))
    alpha = np.clip((dist - 60) / 70, 0, 1)
    # take the magenta cast off the soft edge
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    spill = np.clip(np.minimum(r, b) - g, 0, None) * (1 - alpha)
    im[..., 0] -= spill; im[..., 2] -= spill
    ys, xs = np.nonzero(alpha > 0.5)
    if len(xs) < 400:
        return None, "nothing left after the cut"
    if alpha[:4].mean() > 0.5 or alpha[-4:].mean() > 0.5:
        return None, "background is not flat magenta"
    solid = alpha > 0.5
    pink = solid & (im[..., 0] > 140) & (im[..., 2] > 140) & (im[..., 1] < 110) & (np.abs(im[..., 0] - im[..., 2]) < 90)
    if pink.sum() > 0.08 * solid.sum():
        return None, "magenta background left inside the object (%.0f%%)" % (100 * pink.sum() / solid.sum())
    if NO_TILE.search(path.stem[4:]) and not re.search(r"wall|watch|shrine", path.stem) and on_tile(solid):
        return None, "stands on a square of ground"
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    H, W = alpha.shape
    if (x1 - x0) > 0.97 * W and (y1 - y0) > 0.97 * H:
        return None, "background was not cut away (object fills the whole picture)"
    rgba = np.dstack([np.clip(im, 0, 255), alpha * 255]).astype(np.uint8)[y0:y1, x0:x1]
    return Image.fromarray(rgba, "RGBA"), None


def main():
    raw = sorted((ART / "raw").glob("c??-*.png"))
    pieces, bad = [], []
    for f in raw:
        ch, kind = int(f.stem[1:3]), f.stem[4:]
        pic, why = cut(f)
        if pic is None:
            bad.append((f.name, why)); continue
        h = 224 if kind in BIG else 128
        w = max(8, round(pic.width * h / pic.height))
        if w > 2 * h:
            w = 2 * h; h = max(8, round(pic.height * w / pic.width))
        pieces.append((ch, kind, pic.resize((w, h), Image.LANCZOS)))
    pieces.sort(key=lambda p: -p[2].height)
    x = y = row = 0; spots = []
    for ch, kind, pic in pieces:
        if x + pic.width > ATLAS_W:
            x, y, row = 0, y + row + 2, 0
        spots.append((ch, kind, pic, x, y)); x += pic.width + 2; row = max(row, pic.height)
    atlas = Image.new("RGBA", (ATLAS_W, max(1, y + row)), (0, 0, 0, 0))
    sprites = {}
    for ch, kind, pic, sx, sy in spots:
        atlas.paste(pic, (sx, sy)); sprites["%d/%s" % (ch, kind)] = [sx, sy, pic.width, pic.height]
    atlas.save(ART / "atlas.png", optimize=True)
    groups = {}
    plan = ART / "plan.json"
    if plan.is_file():
        for ch, c in json.loads(plan.read_text(encoding="utf8"))["chapters"].items():
            groups[ch] = {g: [k for k in names if "%s/%s" % (ch, k) in sprites] for g, names in c.get("groups", {}).items()}
    (ART / "sprites.json").write_text(json.dumps({"sprites": sprites, "groups": groups}, indent=0), encoding="utf8")
    for name, why in bad:
        print("REJECT", name, why)
    print("ART PACK %d sprites, %d rejected, atlas %dx%d" % (len(sprites), len(bad), atlas.width, atlas.height))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
