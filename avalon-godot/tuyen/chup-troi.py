"""Pictures of the hours and the weathers: python chup-troi.py NAME c01-m01 c03-m08=dong,mua@14 ...  -> anh/troi-NAME.jpg, a row for each map
Without "=" a map shows one whole day and then its own weathers. "kind@hour" sets the hour."""
import re, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from lam_map import GODOT, ROOT
from PIL import Image, ImageDraw
name, jobs = sys.argv[1], sys.argv[2:]; t = time.time(); run = []; base = ROOT / "anh" / "troi"
for i, j in enumerate(jobs):
    key, _, kinds = j.partition("="); d = base / f"{name}-{i}"; d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("sky-*.jpg"): f.unlink()
    run.append((key, d, [GODOT, "--path", str(ROOT), "--resolution", "1600x900", "--", "sky", d.as_posix(), f"res://maps/{key}.json", *(kinds.split(",") if kinds else [])]))
out = []
for a in range(0, len(run), 4):
    ps = [subprocess.Popen(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf8", errors="replace") for _, _, c in run[a:a + 4]]; out += [p.communicate(timeout=200)[0] for p in ps]
for q in out:
    for l in q.splitlines():
        if re.search("SCRIPT ERROR|SHADER ERROR|Parse Error|Invalid|nonexistent", l): print(l)
rows = []
for (key, d, _), q in zip(run, out): rows.append((key, [(d / f"sky-{int(n):02}.jpg", h, k) for n, h, k in re.findall(r"^sky (\d+) ([\d.]+) (\w+)", q, re.M)]))
W, H, per = 480, 270, 5; lines = [(key, r[i:i + per]) for key, r in rows for i in range(0, len(r), per)]; s = Image.new("RGB", (W * per, H * len(lines))); g = ImageDraw.Draw(s)
for y, (key, r) in enumerate(lines):
    for x, (f, h, k) in enumerate(r): s.paste(Image.open(f).resize((W, H)), (x * W, y * H)); g.rectangle([x * W, y * H, x * W + 150, y * H + 14], fill=(0, 0, 0)); g.text((x * W + 4, y * H + 2), f"{key} {h}h {k}", fill=(255, 230, 150))
s.save(ROOT / "anh" / f"troi-{name}.jpg", quality=88); print(len(lines), "rows,", sum(len(r) for _, r in rows), "pictures in", round(time.time() - t), "s")
