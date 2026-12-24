"""Does somebody of the village let Cai by where the way is narrow? python tuyen/thu-nhuong.py [--side 4] [c01 | c05-m03 ...]
On every map one of them stands at the six narrowest places of the way to the exit (world.gd: nhuong); Cai only walks on. Whoever still holds him up after ten seconds is a fault."""
import re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from lam_map import GODOT, ROOT
v = sys.argv[1:]; side = int(v[v.index("--side") + 1]) if "--side" in v else 4; want = [a for a in v if re.match(r"c\d\d|tran-|thanh-|mo-dau|trai", a)]
maps = [f.stem for f in sorted((ROOT / "maps").glob("*.json")) if '"start"' in f.read_text(encoding="utf8") and (not want or any(f.stem.startswith(a) for a in want))]


def run(k):
    try: r = subprocess.run([GODOT, "--headless", "--fixed-fps", "60", "--path", str(ROOT), "--", "nhuong", f"res://maps/{k}.json"], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=120); out = r.stdout + r.stderr
    except subprocess.TimeoutExpired: out = "FAIL no answer in 120 s"
    return k, re.findall(r"^(?:FAIL|SCRIPT ERROR:?) (.*)$", out, re.M) + ([] if "NHUONG OK" in out else ["not passed"])


t = time.time(); wrong = 0
with ThreadPoolExecutor(side) as ex:
    for k, bad in ex.map(run, maps):
        wrong += bool(bad)
        if bad: print("FAIL", k, bad[:6], flush=True)
print(f"{len(maps)} maps, {wrong} with a fault, {time.time() - t:.0f} s"); sys.exit(int(wrong > 0))
