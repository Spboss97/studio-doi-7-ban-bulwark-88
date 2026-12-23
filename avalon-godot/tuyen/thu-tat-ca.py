"""Tests every map of the game: python thu-tat-ca.py [--chapters 1-10] [--side 8]. Four things for each: the grader's faults, a walk in all directions, a push at every thing from four sides, the places kept for creatures.
With --quai: 50 and then 100 creatures on every map; they stroll, hunt, strike and fall while the hero crosses it; nobody may stand in a thing, in deep water or in another.
With --only c02-m07,c10-m04: just these maps.
With --day: a whole day and all weathers of every map pass instead; the light must never jump, night and morning must come once.
With --ruong: every chest can be walked to, the way out stays open, three to five are well hidden."""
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
    ok = "RESULT OK" in out and g["walkable"] and not bad and not own; n = re.search(r"passed through (\d+)", out); return key, ok, f"{g['score']} points, {g['things']} things, passed through {n[1] if n else '?'}" + (f" | {(bad + own)[:3]}" if not ok else "") + ("" if "RESULT" in out else f" | no result, exit code {r.returncode}, last lines {out.strip().splitlines()[-6:]}")


def day(key):
    r = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--", "day", f"res://maps/{key}.json"], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=150); out = r.stdout + r.stderr
    m = re.search(r"^DAY (.*)$", out, re.M); e = re.findall(r"SCRIPT ERROR.*", out); return key, bool(m) and m[1].startswith("OK") and not e, (m[1] if m else "no answer") + str(e[:2] or "")


def quai(job):
    key, n = job; t = time.time(); r = subprocess.run([GODOT, "--headless", "--fixed-fps", "60", "--path", str(ROOT), "--", "quai", f"res://maps/{key}.json", f"quai={n}"], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=200); out = r.stdout + r.stderr
    m = re.search(r"^QUAI (.*)$", out, re.M); e = re.findall(r"SCRIPT ERROR.*", out); KINDS.update(k for l in re.findall(r"^KINDS (.*)$", out, re.M) for k in l.split(",")); return f"{key} x{n}", bool(m) and m[1].startswith("OK") and not e, (m[1] if m else f"no answer, exit code {r.returncode}, after {time.time() - t:.0f} s, last lines {out.strip().splitlines()[-6:]}") + (f" | {re.findall(r'^FAIL.*', out, re.M)[:4]} {e[:2]}" if e or not m or not m[1].startswith("OK") else "")


def ruong(key):
    r = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--", "ruong", f"res://maps/{key}.json"], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=100); out = r.stdout + r.stderr
    m = re.search(r"^RUONG (.*)$", out, re.M); e = re.findall(r"^FAIL.*|SCRIPT ERROR.*", out, re.M); return key, bool(m) and m[1].startswith("OK") and not e, (m[1] if m else "no answer") + str(e[:3] or "")


def ban(key):      # --ban: the friend walks with Cai to the way out and to six places all over the map
    r = subprocess.run([GODOT, "--headless", "--fixed-fps", "60", "--path", str(ROOT), "--", "ban", f"res://maps/{key}.json"], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=200); out = r.stdout + r.stderr
    m = re.search(r"^BAN (.*)$", out, re.M); e = re.findall(r"^FAIL.*|SCRIPT ERROR.*", out, re.M); return key, bool(m) and m[1].startswith("OK") and not e, (m[1] if m else "no answer") + str(e[:3] or "")


KINDS = set()
if __name__ == "__main__":
    v = sys.argv; lo, hi = (v[v.index("--chapters") + 1].split("-") * 2)[:2] if "--chapters" in v else (1, 10); side = int(v[v.index("--side") + 1]) if "--side" in v else 8; t = time.time(); keys = [b["key"] for b in briefs().values() if int(lo) <= b["land"] <= int(hi)]
    if "--only" in v: keys = v[v.index("--only") + 1].split(",")
    what = "quai" if "--quai" in v else "day" if "--day" in v else "ruong" if "--ruong" in v else "ban" if "--ban" in v else "one"; jobs = [(k, n) for n in (100, 50) for k in keys] if what == "quai" else keys
    with ThreadPoolExecutor(side) as ex: out = list(ex.map({"quai": quai, "day": day, "ruong": ruong, "ban": ban, "one": one}[what], jobs))
    for k, ok, text in out:
        if not ok: print("BAD", k, text)
    if what == "ruong": print("hidden chests:", sum(int(re.search(r"(\d+) hidden", o[2])[1]) for o in out if "hidden" in o[2]))
    print(f"TESTED {len(out)} {'runs' if what == 'quai' else 'maps'} in {time.time() - t:.0f} s: {sum(o[1] for o in out)} good, {sum(not o[1] for o in out)} with faults"); (ROOT / "anh").mkdir(exist_ok=True); (ROOT / "anh" / f"thu-{dict(day='ngay-', quai='quai-', ruong='ruong-', ban='ban-', one='')[what]}{lo}-{hi}.txt").write_text("\n".join(f"{'ok ' if o[1] else 'BAD'} {o[0]} {o[2]}" for o in out), encoding="utf8")
    if KINDS: print(f"of the 132 creatures {len(KINDS)} were met"); (ROOT / "anh" / f"loai-{lo}-{hi}.txt").write_text("\n".join(sorted(KINDS)), encoding="utf8")
