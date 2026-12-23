"""Tests the twenty hidden maps, headless: python tuyen/thu-map-an.py [--side 4] [--quai] [--choi] [c01-an1 ...]
Always: the drawing's rules (two to a chapter, one with creatures and one without, no two of the same size, a way in that exists), everything on each map can be walked to, as many creatures as it says; the rule for the ways in finds room for all twenty on every main map of maps/; one walk in and out through the doors.
--quai: twice as many creatures as the map holds stroll, hunt, strike and fall while the hero crosses the map (world.gd: quai). --choi: Cai, in all the gear of that chapter, fights his way through by himself, and wins (world.gd: choi do=day)."""
import json, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from lam_map import GODOT, ROOT
v = sys.argv[1:]; side = int(v[v.index("--side") + 1]) if "--side" in v else 4; book = json.loads((ROOT / "maps/an.json").read_text(encoding="utf8")); keys = [a for a in v if re.fullmatch(r"c\d\d-an\d", a)] or list(book); t = time.time()


def run(*a, limit=170):
    try: r = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--fixed-fps", "60", "--", *a], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=limit); out = r.stdout + r.stderr
    except subprocess.TimeoutExpired as e: out = (e.stdout or b"").decode("utf8", "replace") + f"\nFAIL no answer in {limit} s"
    return out


def job(j):
    what, key = j; out = run(what, *(([key] if key in book else []) if what == "loi-an" else [f"res://maps/{key}.json"]), *([f"quai={2 * plans[key]['quai']}"] if what == "quai" else ["do=day"] if what == "choi" else [])); head = {"ke": "KE", "an": "AN", "quai": "QUAI", "choi": "CHOI", "loi-an": "LOI-AN", "ruong": "RUONG", "test": "RESULT", "grade": "GRADE", "day": "DAY"}[what]; m = re.search(rf"^{head} (.*)$", out, re.M); bad = re.findall(r"^FAIL.*|SCRIPT ERROR.*|no room for.*", out, re.M)
    if what == "grade":      # the grader of the main maps, only what is wrong on any map (that things do not overlap is the surveyor's work: this grader does not know their size and turn)
        g = json.loads(m[1]) if m else {"faults": ["no answer"], "walkable": False}; own = [f for f in g["faults"] if re.search(r"bridge|deep water|cannot walk|rock face|nobody can|must stand|in water|middle line|no answer", f)]; return what, key, g["walkable"] and not own, f"{g.get('things')} things {own[:4]}"
    return what, key, bool(m) and ("THANG" in m[1] if what == "choi" else m[1].startswith("OK")) and not bad, (m[1] if m else "no answer: " + " / ".join(out.strip().splitlines()[-3:])) + (f" | {bad[:4]}" if bad else "")


faults = []; tales = json.loads((ROOT / "maps/ke-an.json").read_text(encoding="utf8")); plans = {k: json.loads((ROOT / f"maps/{k}.json").read_text(encoding="utf8")) for k in book}; sky = json.loads((ROOT / "maps/troi.json").read_text(encoding="utf8")); main = {m["key"] for l in json.loads((ROOT / "maps/danh-sach.json").read_text(encoding="utf8")) for m in l["maps"]}
size = {k: tuple(round(f(s * q[i] + q[2] for l in p["vale"] for q in l)) for i in (0, 1) for s, f in ((1, max), (-1, max))) for k, p in plans.items()}; size = {k: (a + b, c + d) for k, (a, b, c, d) in size.items()}
for n in range(1, 11):
    two = [plans[k] for k in book if k.startswith(f"c{n:02}-")]
    if len(two) != 2 or sorted(p["quai"] > 0 for p in two) != [False, True] or any(p["land"] != n for p in two): faults.append(f"chapter {n}: not one with creatures and one without")
if len(set(size.values())) < len(size): faults.append("two maps have the same size")
if len({b["host"] for b in book.values()}) < len(book): faults.append("two ways in on one map")
for k, b in book.items():
    if b["host"] not in main or not b["host"].startswith(k[:4]): faults.append(f"{k}: its way in is on {b['host']}")
    if k not in sky: faults.append(f"{k}: no weather")
    if (ROOT / f"maps/{b['host']}.json").exists() and not {q[0] for q in json.loads((ROOT / f"maps/{b['host']}.json").read_text(encoding="utf8"))["things"]} & set(b["by"]): faults.append(f"{k}: on {b['host']} there is no {' or '.join(b['by'])}, though its hint says so")
for k, q in tales.items():      # who asks for something is met before the map in which it is done
    if book[k]["host"] > book[q["quest"]["at"]]["host"]: faults.append(f"{k}: asks on {book[k]['host']} for what is done on {book[q['quest']['at']]['host']}, which comes before")
if sorted(tales) != sorted(k for k in book if not plans[k]["quai"]): faults.append("not every quiet map has its tale, or a tale has no map")
jobs = [("an", k) for k in keys + sorted(f.stem for f in (ROOT / "maps").glob("*.json") if "land" in f.read_text(encoding="utf8")[:200000] and re.fullmatch(r"c\d\d-m\d\d", f.stem))] + ([("loi-an", "c03-m01")] if (ROOT / "maps/c03-m01.json").exists() else []) + [("loi-an", k) for k in keys if (ROOT / f"maps/{book[k]['host']}.json").exists()] + [(w, k) for w in ("test", "grade", "ruong") for k in keys] + [("ke", k) for k in keys if k in tales or any(q["quest"]["at"] == k for q in tales.values())] + [(w[2:], k) for w in ("--quai", "--choi", "--day") if w in v for k in keys if plans[k]["quai"] or w == "--day"]
done = []
with ThreadPoolExecutor(side) as ex:
    for d in ex.map(job, jobs): done.append(d); print("ok " if d[2] else "BAD", d[0], d[1], d[3][:420], flush=True)
for f in faults: print("BAD", f)
print("sizes:", ", ".join(f"{k} {a}x{b}" for k, (a, b) in size.items())); print(f"{sum(d[2] for d in done)} of {len(done)} tests good, {len(faults)} faults in the list, {time.time() - t:.0f} s"); sys.exit(int(bool(faults) or not all(d[2] for d in done)))
