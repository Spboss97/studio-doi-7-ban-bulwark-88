"""Looks on every map for places where Cai gets stuck, headless: python tuyen/thu-ket.py [--side 4] [--n 160] [c01 | c05-m03 ...]
For each map scripts/stuck_trial.gd: how wide the way is to the exit and to everything there, whether he can walk it with his own body, and whether he comes out of every narrow corner again.
A map that has a fault is printed with it; "hep" is the narrowest way of all (he himself is 0.56 m wide), "o_kin" ground to which no way leads."""
import json, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from lam_map import GODOT, ROOT
v = sys.argv[1:]; opt = lambda k, d: int(v[v.index(k) + 1]) if k in v else d; side = opt("--side", 4); n = opt("--n", 160); want = [a for a in v if re.match(r"c\d\d|tran-|thanh-", a)]
maps = sorted(f.stem for f in (ROOT / "maps").glob("*.json") if re.fullmatch(r"c\d\d-(m\d\d|an\d)|(tran|thanh)-\d", f.stem) and (not want or any(f.stem.startswith(a) for a in want)))


def run(k, *more):
    try: r = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--fixed-fps", "60", "--", "ket", f"res://maps/{k}.json", f"n={n}", *more], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=170); out = r.stdout + r.stderr
    except subprocess.TimeoutExpired as e: out = (e.stdout or b"").decode("utf8", "replace") + "\nFAIL no answer in 170 s"
    m = re.search(r"^KET (.*)$", out, re.M); return k, json.loads(m[1]) if m else {}, re.findall(r"^(?:FAIL|SCRIPT ERROR:?) (.*)$", out, re.M) + ([] if m else ["no result"])


t = time.time(); wrong = 0; _k, _o, bad = run(maps[0], "bay"); caught = any(q.startswith("kẹt") for q in bad); wrong += not caught; print("ok   " if caught else "FAIL ", "four walls put round him are found out:", bad[:1])      # does this test see anything at all?
with ThreadPoolExecutor(side) as ex:
    for k, o, bad in ex.map(run, maps):
        wrong += bool(bad); print("FAIL" if bad else "ok  ", k, " ".join(f"{a}={o[a]}" for a in ("hep", "hep_toi", "noi", "goc", "go", "o_kin") if o.get(a) not in (None, [])), flush=True)
        for q in bad[:12]: print("       ", q[:220], flush=True)
print(f"{len(maps)} maps, {wrong} with a fault, {time.time() - t:.0f} s"); sys.exit(int(wrong > 0))
