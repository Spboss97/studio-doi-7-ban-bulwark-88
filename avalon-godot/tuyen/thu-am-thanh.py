"""Tests the sounds, headless: python tuyen/thu-am-thanh.py. No sound file is needed and none is made.
Everything that happens in the game must ask for its sound by a name that tuyen/am-thanh.py makes (scripts/sound_trial.gd plays it through), and the voices must keep their limits."""
import re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from lam_map import GODOT, ROOT

src = (ROOT / "tuyen/am-thanh.py").read_text(encoding="utf8"); a = src.index("\nT = {}"); q = {}; exec(compile(src[a:src.index("\ndef ", a)], "am-thanh.py", "exec"), q)      # only its lists: the rest wants numpy and a graphics card
names = [k + (f"-{i + 1}" if v[2] > 1 else "") for k, v in q["T"].items() for i in range(v[2])] + ["canh-" + k for k in q["P"]] + ["nhac-" + k for k in q["M"]] + q["OWN"] + [p.stem for p in (ROOT / "am/trum").glob("*.ogg")]      # these last from tieng-trum.py
import giong; names += [f"loi/quai-{w}/{giong.name(l[0])}" for w, v in __import__("json").loads((ROOT / "maps/quai-noi.json").read_text(encoding="utf8")).items() for g in v.values() for l in g]; names += [f"loi/quai-{w}/{giong.name(l)}" for w, v in __import__("json").loads((ROOT / "maps/loi/boss-phu.json").read_text(encoding="utf8")).items() for g in v.values() for l in g]      # what the creatures say


def run(part):
    try: r = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--fixed-fps", "30", "--", "am", part, "res://maps/c03-m01.json", "ten=" + f.as_posix()], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=170); return r.stdout + r.stderr
    except subprocess.TimeoutExpired as e: return (e.stdout or b"").decode("utf8", "replace") + "\nFAIL no answer in 170 s"


with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(4) as ex:
    f = Path(d) / "ten.txt"; f.write_text("\n".join(names), encoding="utf8"); outs = list(ex.map(run, ["cai", "quai", "vua", "bay", "than0", "than1", "than2", "than3"]))
bad = 0; asked = set()
kinds = {n for n in names} | {re.sub(r"-\d$", "", n) for n in names}; lost = sorted({f"{n} ({p.name})" for p in (ROOT / "scripts").glob("*.gd") if p.name != "sound_trial.gd" for n in re.findall(r'Sound\.(?:at|flat|later)\("([^"]+)"[,)]', p.read_text(encoding="utf8")) if n not in kinds})
print("FAIL names in the scripts that nobody makes: " + ", ".join(lost) if lost else "ok   every name written in the scripts is made by somebody"); bad += bool(lost)
files = {p.stem for d in ("am", "am/trum") for p in (ROOT / d).glob("*.ogg")}; files |= {re.sub(r"-\d$", "", n) for n in files}; still = sorted({n.split("-")[0] for n in names if "/" not in n and n not in files}); print("no file yet for: " + (" ".join(still) or "none"))
for out in outs:
    lines = out.splitlines(); wrong = sorted({l for l in lines if re.search(r"SCRIPT ERROR|Parse Error", l)}); bad += "AM OK" not in out or bool(wrong)
    for l in lines:
        if l.startswith(("ok ", "FAIL", "AM ")): print(l)
        if l.startswith("ASKED "): asked |= set(l.split()[1:])
    for l in wrong[:12]: print("FAIL", l[:300])
print("not asked for in this test:", " ".join(n for n in names if not n.startswith("loi/") and n not in asked and n.rsplit("-", 1)[0] not in asked) or "none"); sys.exit(int(bad > 0))
