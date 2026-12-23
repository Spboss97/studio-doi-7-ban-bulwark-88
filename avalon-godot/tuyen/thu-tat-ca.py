"""Tests every map of the game: python thu-tat-ca.py [--chapters 1-10] [--side 8]. Four things for each: the grader's faults, a walk in all directions, a push at every thing from four sides, the places kept for creatures.
With --day: a whole day and all weathers of every map pass instead; the light must never jump, night and morning must come once."""
import json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from lam_map import GODOT, ROOT
from de_bai import briefs


def one(key):
    f = ROOT / "maps" / f"{key}.json"
    if not f.exists(): return key, False, "no such map"
    run = lambda what: subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--", what, str(f)], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=100)
    g = json.loads(re.search(r"^GRADE (.*)$", run("grade").stdout, re.M)[1]); r = run("test"); out = r.stdout + r.stderr; p = json.loads(f.read_text(encoding="utf8")); bad = re.findall(r"^FAIL.*|SCRIPT ERROR.*", out, re.M)
    own = [t for t in g["faults"] if re.search(r"stands? in(side)? |middle line|must stand|outside|bridge from|deep water|cannot walk|rock face|nobody can", t)]
    if len(p.get("spawns", [])) < (4 if p.get("stage") == 10 else 10): own.append(f"only {len(p.get('spawns', []))} places for creatures")
    ok = "RESULT OK" in out and g["walkable"] and not bad and not own; n = re.search(r"passed through (\d+)", out); return key, ok, f"{g['score']} points, {g['things']} things, passed through {n[1] if n else '?'}" + (f" | {(bad + own)[:3]}" if not ok else "")


def day(key):
    r = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--", "day", f"res://maps/{key}.json"], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=150); out = r.stdout + r.stderr
    m = re.search(r"^DAY (.*)$", out, re.M); e = re.findall(r"SCRIPT ERROR.*", out); return key, bool(m) and m[1].startswith("OK") and not e, (m[1] if m else "no answer") + str(e[:2] or "")


if __name__ == "__main__":
    v = sys.argv; lo, hi = (v[v.index("--chapters") + 1].split("-") * 2)[:2] if "--chapters" in v else (1, 10); side = int(v[v.index("--side") + 1]) if "--side" in v else 8; t = time.time(); keys = [b["key"] for b in briefs().values() if int(lo) <= b["land"] <= int(hi)]
    with ThreadPoolExecutor(side) as ex: out = list(ex.map(day if "--day" in v else one, keys))
    for k, ok, text in out:
        if not ok: print("BAD", k, text)
    print(f"TESTED {len(out)} maps in {time.time() - t:.0f} s: {sum(o[1] for o in out)} good, {sum(not o[1] for o in out)} with faults"); (ROOT / "anh").mkdir(exist_ok=True); (ROOT / "anh" / f"thu-{'ngay-' if '--day' in v else ''}{lo}-{hi}.txt").write_text("\n".join(f"{'ok ' if o[1] else 'BAD'} {o[0]} {o[2]}" for o in out), encoding="utf8")
