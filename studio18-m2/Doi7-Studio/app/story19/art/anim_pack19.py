"""Cut the animator's frames (art/anim_raw/cNN-kind/fNN.png, on magenta) and pack 8 of each into
art/anim.png + art/anim.json for the game. Needs Pillow and numpy:  python anim_pack19.py [ART_DIR]
A clip is rejected when nothing moves, when the object drifts or melts, or when the background is not cut away.
"""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

ART = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
BIG = {"great_tree", "city_gate", "broken_tower", "ruined_house", "house", "shipwreck", "lighthouse", "crystal_spire", "mine_mouth", "lava_vent", "standing_stones", "wall_seg"}
KEEP = 8
FIRE = re.compile(r"fire|lava|forge|furnace|brazier|candle")


def key_alpha(im):
    border = np.concatenate([im[:6].reshape(-1, 3), im[-6:].reshape(-1, 3), im[:, :6].reshape(-1, 3), im[:, -6:].reshape(-1, 3)])
    dist = np.sqrt(((im - np.median(border, axis=0)) ** 2).sum(axis=2))
    a = np.clip((dist - 60) / 70, 0, 1)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    spill = np.clip(np.minimum(r, b) - g, 0, None) * (1 - a)
    im[..., 0] -= spill; im[..., 2] -= spill
    return a


def clip(folder):
    files = sorted(folder.glob("f*.png"))
    if len(files) < KEEP:
        return None, "too few frames"
    pick = [files[round(i * (len(files) - 1) / (KEEP - 1))] for i in range(KEEP)]
    frames, alphas = [], []
    for f in pick:
        im = np.asarray(Image.open(f).convert("RGB")).astype(np.float32)
        alphas.append(key_alpha(im)); frames.append(im)
    # the model sometimes adds specks or a stray leaf in the empty margin: keep only what is near the object as painted.
    # Fire and lava may throw sparks and smoke further, but never touch the picture's edge.
    H, W = alphas[0].shape
    small = Image.fromarray(((alphas[0] > 0.5) * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BOX)
    def around(px):
        return np.asarray(small.filter(ImageFilter.MaxFilter(2 * (px // 4) + 1)).resize((W, H), Image.NEAREST)) > 0
    near = around(H // 24)
    if FIRE.search(folder.name):
        edge, wide = H // 20, around(H // 5).copy()
        wide[:edge] = wide[-edge:] = False; wide[:, :edge] = wide[:, -edge:] = False
        near = near | wide
    alphas = [a * near for a in alphas]
    union = np.max(alphas, axis=0) > 0.5
    ys, xs = np.nonzero(union)
    if len(xs) < 300:
        return None, "nothing left after the cut"
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    if (x1 - x0) > 0.97 * W and (y1 - y0) > 0.97 * H:
        return None, "background was not cut away"
    first, last = alphas[0] > 0.5, alphas[-1] > 0.5
    overlap = (first & last).sum() / max(1, (first | last).sum())
    if overlap < 0.6:
        return None, "the object drifts or changes shape (overlap %.2f)" % overlap
    move = np.mean([np.abs(frames[i] - frames[i - 1]).mean() for i in range(1, KEEP)])
    if move < 0.6:
        return None, "nothing moves (%.2f)" % move
    out = [Image.fromarray(np.dstack([np.clip(f, 0, 255), a * 255]).astype(np.uint8)[y0:y1, x0:x1], "RGBA") for f, a in zip(frames, alphas)]
    return out, None


def main():
    rows, bad = [], []
    for d in sorted((ART / "anim_raw").glob("c??-*")):
        ch, kind = int(d.name[1:3]), d.name[4:]
        fr, why = clip(d)
        if fr is None:
            bad.append((d.name, why)); continue
        h = 160 if kind in BIG else 96
        w = max(8, round(fr[0].width * h / fr[0].height))
        rows.append((ch, kind, [f.resize((w, h), Image.LANCZOS) for f in fr]))
    width = max([len(fr) * (fr[0].width + 2) for _, _, fr in rows] or [1])
    height = sum(fr[0].height + 2 for _, _, fr in rows) or 1
    atlas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    meta, y = {}, 0
    for ch, kind, fr in rows:
        for i, f in enumerate(fr):
            atlas.paste(f, (i * (f.width + 2), y))
        meta["%d/%s" % (ch, kind)] = [0, y, fr[0].width, fr[0].height, len(fr), 2]
        y += fr[0].height + 2
    atlas.save(ART / "anim.png", optimize=True)
    (ART / "anim.json").write_text(json.dumps({"clips": meta}, indent=0), encoding="utf8")
    for n, why in bad:
        print("REJECT", n, why)
    print("ANIM PACK %d clips, %d rejected, atlas %dx%d" % (len(meta), len(bad), width, height))
    return 0


if __name__ == "__main__":
    sys.exit(main())
