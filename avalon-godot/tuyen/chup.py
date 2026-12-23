"""Pictures of every map, some programs side by side, and one sheet for each chapter: python chup.py 1-10 [--side 3] [--sheets]"""
import re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from lam_map import GODOT, ROOT
from de_bai import briefs
v = sys.argv; lo, hi = (next((a for a in v[1:] if re.fullmatch(r"\d+(-\d+)?", a)), "1-10").split("-") * 2)[:2]; side = int(v[v.index("--side") + 1]) if "--side" in v else 3; t = time.time(); out = ROOT / "anh" / "100"; out.mkdir(parents=True, exist_ok=True); (ROOT / "maps" / "nho").mkdir(exist_ok=True)
B = [b for b in briefs().values() if int(lo) <= b["land"] <= int(hi) and (ROOT / "maps" / f"{b['key']}.json").exists()]; B = [b for b in B if "--only" not in v or b["key"] in v[v.index("--only") + 1].split(",")]; keys = [b["key"] for b in B]
if "--sheets" not in v:
    run = [subprocess.Popen([GODOT.replace("_console", "_console"), "--path", str(ROOT), "--resolution", "1600x900", "--", "album", out.as_posix(), *keys[i::side]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf8", errors="replace") for i in range(side) if keys[i::side]]; text = [p.communicate(timeout=520)[0] for p in run]
    for q in text:
        for l in q.splitlines():
            if re.search("SCRIPT ERROR|SHADER ERROR|Parse Error", l): print(l)
    print(sum(q.count("album c") for q in text), "maps photographed in", round(time.time() - t), "s")
from PIL import Image, ImageDraw
for land in ([0] if "--only" in v else range(int(lo), int(hi) + 1)):   # --only: one sheet for all, called chuong-00
    m = [b for b in B if land in (0, b["land"])]; w, h = 400, 225; s = Image.new("RGB", (w * 6, (h + 3) * ((len(m) + 1) // 2))); d = ImageDraw.Draw(s)
    for i, b in enumerate(m):
        for k in (1, 2, 3):
            f = out / f"{b['key']}-{k}.jpg"
            if f.exists(): s.paste(Image.open(f).resize((w, h)), ((i % 2) * 3 * w + (k - 1) * w, (i // 2) * (h + 3)))
        d.rectangle([(i % 2) * 3 * w, (i // 2) * (h + 3), (i % 2) * 3 * w + 74, (i // 2) * (h + 3) + 14], fill=(0, 0, 0)); d.text(((i % 2) * 3 * w + 4, (i // 2) * (h + 3) + 2), f"{b['key']}", fill=(255, 230, 150))
    s.save(ROOT / "anh" / f"chuong-{land:02}.jpg", quality=88)
