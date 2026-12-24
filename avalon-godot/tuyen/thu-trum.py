"""Every boss in his own place, with the creatures of his map: python tuyen/thu-trum.py [--that] [--lot 3] [--side 4] [c05 | c03-m07 ...]
The ten maps cNN-m10, the ten a side boss haunts (Rival.HOMES) and the Black Castle. Without --that: a Cai whom nothing kills, and every fault of the ground, the way and the fight is looked for (scripts/boss_trial.gd).
With --that: a middling Cai of that chapter with one life; how often does he win, and in how many seconds?
--ne 90: he sees 90 of 100 blows early enough and steps out of their way (50 if not said). --binh 6: with six flasks, not three.
--diem manh | deu: he has spent the points of his level, on strength and life, or evenly on all five (scripts/merit.gd); not said: none.
--trum 120: the boss has 120 of 100 of his life and his strength.
With --ket (all maps that have a file, or those named): creatures whose leap was cut off, and Cai pressed into a slope or a bank."""
import json, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from lam_map import GODOT, ROOT
v = sys.argv[1:]; opt = lambda k, d: int(v[v.index(k) + 1]) if k in v else d; that = "--that" in v; want = [a for a in v if re.match(r"c\d\d|mo-dau", a)]
homes = re.findall(r'"(c\d\d-m\d\d)": \d+', re.search(r"const HOMES := \{(.*?)\}", (ROOT / "scripts/rival.gd").read_text(encoding="utf8"))[1])
maps = [k for k in sorted([f"c{n:02d}-m10" for n in range(1, 11)] + homes) + ["mo-dau-hac-thanh"] if not want or any(k.startswith(a) for a in want)]

ket = "--ket" in v
if ket: maps = [p.stem for p in sorted((ROOT / "maps").glob("*.json")) if re.match(r"c\d\d-|tran-\d|thanh-\d|mo-dau", p.stem) and (not any(re.match(r"c\d\d|tran|thanh|mo-dau", a) for a in v) or any(p.stem.startswith(a) for a in v))]
if ket:
    def look(k):
        try: r = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--fixed-fps", "60", "--", "quest", "san-ket", f"res://maps/{k}.json"], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=170); out = r.stdout + r.stderr
        except subprocess.TimeoutExpired: out = "FAIL no answer in 170 s"
        return k, re.findall(r"^(?:FAIL|SCRIPT ERROR:?) .*$", out, re.M) + ([] if "\nKET " in "\n" + out else ["no result"])
    with ThreadPoolExecutor(opt("--side", 4)) as ex: found = list(ex.map(look, maps))
    for k, bad in found: print("FAIL" if bad else "ok  ", k, " | ".join(bad)[:200])
    print(f"{len(maps)} maps, {sum(bool(b) for _, b in found)} with a fault"); sys.exit(int(any(b for _, b in found)))


def run(q, *more):
    k, lot = q
    try: r = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--fixed-fps", "60", "--", "quest", "san-that" if that else "san", f"res://maps/{k}.json", f"lot={lot}", f"ne={opt('--ne', 50) / 100}", f"binh={opt('--binh', 3)}", *([f"diem={v[v.index('--diem') + 1]}"] if "--diem" in v else []), f"trum={opt('--trum', 100) / 100}", *more], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=170); out = r.stdout + r.stderr
    except subprocess.TimeoutExpired as e: out = (e.stdout or b"").decode("utf8", "replace") + "\nFAIL no answer in 170 s"
    m = re.search(r"^TRAN (.*)$", out, re.M); return k, lot, json.loads(m[1]) if m else {}, re.findall(r"^(?:FAIL|SCRIPT ERROR:?) (.*)$", out, re.M) + ([] if m else ["no result"])


t = time.time(); wrong = 0; seen = []
if not that: caught = any("no room" in b for b in run((maps[0], 1), "bay")[3]); wrong += not caught; print("ok   " if caught else "FAIL ", "a boss put into a rock is found out")      # does this test see anything at all?
with ThreadPoolExecutor(opt("--side", 4)) as ex:
    for k, lot, o, bad in ex.map(run, [(k, n + 1) for k in maps for n in range(opt("--lot", 3 if that else 1))]):
        seen.append((k, o)); wrong += bool(bad); print("FAIL" if bad else "ok  ", k, lot, " ".join(f"{a}={o.get(a)}" for a in ("ten", "kq", "con", "con_lai", "giay", "thanh", "mau", "tren", "chieu", "binh", "cai", "buong")), flush=True)
        for q in bad[:10]: print("       ", q[:220], flush=True)
if that:
    for k in maps: l = [o for a, o in seen if a == k and o]; print(f"{k:18s} won {sum(o['kq'] == 'THANG' for o in l)}/{len(l)}  {sum(o['giay'] for o in l) / max(1, len(l)):4.0f} s  left of him {sum(max(0, o['mau']) / o['tren'] + (o['thanh'] == 1 and k not in homes) for o in l) / max(1, len(l)):.2f} bars  drunk {sum(o['binh'] for o in l) / max(1, len(l)):.1f}  Cai {sum(o['cai'][0] / o['cai'][1] for o in l) / max(1, len(l)):.0%}")
print(f"{len(maps)} maps, {wrong} runs with a fault, {time.time() - t:.0f} s"); sys.exit(int(wrong > 0))
