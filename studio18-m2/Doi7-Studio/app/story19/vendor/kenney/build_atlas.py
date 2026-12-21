"""Pack the Kenney tiles the story maps use into one atlas (atlas.png + sprites.json).
Kenney's packs are CC0 (see LICENSE.txt). Run: python build_atlas.py <kenney checkout>/2d"""
import json, sys
from pathlib import Path
from PIL import Image
PACK = {"TT": "Tiny Town", "TD": "Tiny Dungeon", "RTS": "RTS Medieval (Pixel)", "TB": "Tiny Battle"}
# name: rows of [pack, tile] (a sprite is a grid of 16x16 tiles, drawn standing on its bottom edge)
SPRITES = {
  "tree_round": [[["TT", 16]]], "tree_bush": [[["TT", 5]]], "tree_autumn": [[["TT", 27]]], "tree_pine": [[["TT", 28]]],
  "tree_pine_gold": [[["TT", 3]]], "tree_young": [[["TT", 4]]], "tree_small": [[["RTS", 74]]], "tree_fir": [[["RTS", 75]]],
  "mushroom": [[["TT", 29]]], "sign": [[["TT", 83]]], "beehive": [[["TT", 94]]], "logs": [[["TT", 106]]], "pot": [[["TT", 107]]],
  "house_red": [[["TT", 52], ["TT", 53], ["TT", 54]], [["TT", 72], ["TT", 74], ["TT", 75]]],
  "house_grey": [[["TT", 48], ["TT", 49], ["TT", 50]], [["TT", 76], ["TT", 78], ["TT", 79]]],
  "house_tall": [[["TT", 52], ["TT", 55], ["TT", 54]], [["TT", 64], ["TT", 65], ["TT", 66]], [["TT", 73], ["TT", 85], ["TT", 75]]],
  "castle_wall": [[["TT", 96], ["TT", 97], ["TT", 98]], [["TT", 108], ["TT", 109], ["TT", 110]]],
  "castle_gate": [[["TT", 99], ["TT", 100], ["TT", 101]], [["TT", 112], ["TT", 113], ["TT", 114]]],
  "tower": [[["TT", 96]], [["TT", 125]], [["TT", 126]]],
  "fence": [[["TT", 44], ["TT", 45], ["TT", 46]]], "fence_post": [[["TT", 47]]],
  "grave_cross": [[["TD", 64]]], "gravestone": [[["TD", 65]]], "barrel": [[["TD", 66]]], "crate": [[["TD", 63]]],
  "rails": [[["TD", 69], ["TD", 70]]], "brick": [[["TD", 40]]], "pillar": [[["TD", 13]]],
  "rock_grey": [[["RTS", 97]]], "rock_grey2": [[["RTS", 99]]], "rocks_grey": [[["RTS", 100]]], "rocks_grey2": [[["RTS", 101]]],
  "rock_brown": [[["RTS", 121]]], "rocks_brown": [[["RTS", 123]]], "rocks_brown2": [[["RTS", 124]]], "plant": [[["RTS", 102]]],
  "keep": [[["RTS", 184], ["RTS", 185]]], "tent": [[["RTS", 170]]], "tent_small": [[["RTS", 167]]], "stall": [[["RTS", 171]]], "stall_red": [[["RTS", 172]]],
  "cottage_teal": [[["RTS", 144]]], "cottage_red": [[["RTS", 161]]], "cottage_small": [[["RTS", 163]]], "hut_red": [[["RTS", 164]]],
  "hall": [[["RTS", 168]]], "watchtower": [[["RTS", 169]]], "palisade": [[["RTS", 193], ["RTS", 194]]], "flag": [[["RTS", 195]]],
  "banner_red": [[["TB", 70]]], "banner_blue": [[["TB", 52]]], "banner_grey": [[["TB", 16]]], "mound": [[["TB", 5]]],
}
def main(root):
    root = Path(root); used = sorted({(p, t) for rows in SPRITES.values() for r in rows for p, t in r})
    cols = 16; atlas = Image.new("RGBA", (cols * 16, ((len(used) + cols - 1) // cols) * 16), (0, 0, 0, 0)); at = {}
    for i, (p, t) in enumerate(used):
        tile = Image.open(root / PACK[p] / "Tiles" / ("tile_%04d.png" % t)).convert("RGBA")
        atlas.paste(tile, ((i % cols) * 16, (i // cols) * 16)); at[(p, t)] = i
    here = Path(__file__).parent; atlas.save(here / "atlas.png", optimize=True)
    out = {n: [[at[(p, t)] for p, t in r] for r in rows] for n, rows in SPRITES.items()}
    (here / "sprites.json").write_text(json.dumps({"cols": cols, "tile": 16, "sprites": out}, separators=(",", ":")), encoding="utf8")
    print("atlas", atlas.size, len(used), "tiles", len(out), "sprites")
if __name__ == "__main__": main(sys.argv[1])
