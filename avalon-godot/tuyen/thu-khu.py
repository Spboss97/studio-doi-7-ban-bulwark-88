"""Walks Cai over every map and looks whether wind, weather, ground and sound go with him, headless: python tuyen/thu-khu.py [--side 3] [--so FILE.json] [c01 | c05-m03 ...]
scripts/place_trial.gd does the work: he keeps to the ground and never leaps; what is heard changes from place to place; every weather of the map can be seen, felt and heard. No sound file is needed.
--so: keep all numbers in this file. dai_nhat is how far (m, straight) he gets from where the sound last changed before it changes again, khu how many places the ear can tell apart."""
import json, re, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from lam_map import GODOT, ROOT
v = sys.argv[1:]; opt = lambda k, d: v[v.index(k) + 1] if k in v else d; side = int(opt("--side", 3)); keep = opt("--so", ""); want = [a for a in v if re.match(r"c\d\d|tran-|thanh-|mo-dau", a)]
maps = sorted(f.stem for f in (ROOT / "maps").glob("*.json") if re.fullmatch(r"c\d\d-(m\d\d|an\d)|(tran|thanh)-\d|mo-dau-.*", f.stem) and (not want or any(f.stem.startswith(a) for a in want)))
src = (ROOT / "tuyen/am-thanh.py").read_text(encoding="utf8"); a = src.index("\nT = {}"); q = {}; exec(compile(src[a:src.index("\ndef ", a)], "am-thanh.py", "exec"), q)      # only its lists
names = [k + (f"-{i + 1}" if x[2] > 1 else "") for k, x in q["T"].items() for i in range(x[2])] + ["canh-" + k for k in q["P"]] + ["nhac-" + k for k in q["M"]] + q["OWN"]


def run(k):
    try: r = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--fixed-fps", "60", "--", "khu", f"res://maps/{k}.json", "ten=" + f.as_posix()], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=100); out = r.stdout + r.stderr
    except subprocess.TimeoutExpired as e: out = (e.stdout or b"").decode("utf8", "replace") + "\nFAIL no answer in 100 s"
    m = re.search(r"^KHU (\{.+\})$", out, re.M); return k, json.loads(m[1]) if m else {}, re.findall(r"^FAIL (.*)$", out, re.M) + sorted(set(re.findall(r"^SCRIPT ERROR: .*", out, re.M))) + ([] if m else ["no result"])


t = time.time(); wrong = 0; book = {}
with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(side) as ex:
    f = Path(d) / "ten.txt"; f.write_text("\n".join(names), encoding="utf8")
    for k, o, bad in ex.map(run, maps):
        book[k] = {**o, "bad": bad}; wrong += bool(bad); print("FAIL" if bad else "ok  ", k, " ".join(f"{a}={o[a]}" for a in ("met", "khu", "doi", "dai_nhat", "tieng", "lech_dat", "toc_do", "toc_do_nuoc", "vai_bay") if a in o), flush=True)
        for q in bad[:12]: print("       ", q[:220], flush=True)
if keep: Path(keep).write_text(json.dumps(book, ensure_ascii=False, indent=0), encoding="utf8")
print(f"{len(maps)} maps, {wrong} with a fault, {time.time() - t:.0f} s"); sys.exit(int(wrong > 0))
