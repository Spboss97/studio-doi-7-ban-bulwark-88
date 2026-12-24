"""Plays the four measures of hardness (scripts/grade.gd) and says how often each is won: python tuyen/thu-do-kho.py [quai] [tinh-anh] [trum] [--lot 2] [--side 4] [--ne 50] [--kho 0,1,2,3] [--tay kiem] [c03 ...]
quai: a middling Cai clears the maps 3 and 8 of every chapter, three flasks, one life (world.gd, choi). tinh-anh: every elite with one of its kin beside it, in the first and the last chapter where it lives. trum: the 21 bosses in their own places (boss_trial.gd, san-that); --ne 90: with a good hand. --tay thuong, nang, dao: he fights with a spear, a heavy weapon, two knives (a FILE for each).
Each run is one line of JSON in --ra FILE, if given; the runs that stand there already are not played again. GODOT=path of the engine."""
import json, os, re, subprocess, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; GODOT = os.environ.get("GODOT", "godot"); A = sys.argv[1:]
def opt(n, d): return A[A.index(n) + 1] if n in A else d
LOT, SIDE, NE, LEVELS, OUT = int(opt("--lot", 2)), int(opt("--side", 4)), int(opt("--ne", 50)), [int(x) for x in opt("--kho", "0,1,2,3").split(",")], opt("--ra", ""); HAND = opt("--tay", "kiem")
taken = {A.index(n) + 1 for n in ("--lot", "--side", "--ne", "--kho", "--ra", "--tay") if n in A}; words = [a for i, a in enumerate(A) if i not in taken and not a.startswith("--")]
KINDS = ["quai", "tinh-anh", "trum"]; what = [w for w in words if w in KINDS] or KINDS; only = [w for w in words if w not in KINDS]
NAMES = ["Dễ", "Trung bình", "Khó", "Siêu khó"]; NEAR = [f"c{c:02d}-m{m:02d}" for c in range(1, 11) for m in (3, 8)]
homes = re.search(r"const HOMES := \{(.*?)\}", (ROOT / "scripts/rival.gd").read_text(encoding="utf8"), re.S)[1]; HOMES = re.findall(r'"(c\d\d-m\d\d)"', homes)
SEATS = HOMES + [f"c{c:02d}-m10" for c in range(1, 11)] + ["mo-dau-hac-thanh"]
lands = json.loads((ROOT / "maps/quai.json").read_text(encoding="utf8"))["vung"]; live = defaultdict(list)
for c, q in lands.items():
    for x in q["loai"]:
        if (ROOT / f"nhan-vat/ta_{x}.res").exists(): live[x].append(int(c))
CHIEFS = [f"c{c:02d}-m{9 if c == 10 else 3:02d}:{x}" for x, l in live.items() for c in dict.fromkeys((l[0], l[-1]))]      # a map on which one stands (quai.json, tinh_anh)
old = [json.loads(l) for l in Path(OUT).read_text(encoding="utf8").splitlines()] if OUT and Path(OUT).exists() else []; have = {(r["w"], r["k"], r["kho"], r["lot"], r["ne"]) for r in old}


def went(w, d):      # how far he got, 0 to 1: the creatures felled, or the life the boss has lost (a chapter's boss has two of them)
    if d.get("kq") == "THANG" or not d: return float(bool(d))
    if w != "trum": return d["ha"] / max(1, d["con"])
    p = 1 - d["mau"] / max(1, d["tren"]); return round(p if d["ai"].startswith("phu") else (p + d["thanh"] - 1) / 2, 3)


def run(j):
    w, k, kho, lot, ne = j; cmd = ["choi", f"res://maps/{k}.json"] if w == "quai" else ["choi", f"res://maps/{k[:7]}.json", "con=1", f"only={k[8:]}"] if w == "tinh-anh" else ["quest", "san-that", f"res://maps/{k}.json", f"ne={ne / 100}"]
    try: o = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--fixed-fps", "60", "--", *cmd, f"lot={lot}", f"kho={kho}", f"tay={HAND}"], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=420).stdout
    except subprocess.TimeoutExpired: o = ""
    m = re.search(r"^(?:CHOI|TRAN) (\{.*)$", o, re.M); d = json.loads(m[1]) if m else {}
    return dict(w=w, k=k, kho=kho, lot=lot, ne=ne, kq=d.get("kq", "HONG"), giay=d.get("giay", 0), binh=d.get("binh", 0), con=d.get("con", 0), xa=went(w, d), ta=len(d.get("tinh_anh", [])), cai=d.get("cai"), bad=re.findall(r"^(?:FAIL|SCRIPT ERROR).*", o, re.M)[:3])


jobs = [j for lot in range(1, LOT + 1) for w in what for k in (NEAR if w == "quai" else CHIEFS if w == "tinh-anh" else SEATS) if not only or any(k.startswith(x) for x in only) for kho in LEVELS for j in [(w, k, kho, lot, NE if w == "trum" else 0)] if j not in have]
with ThreadPoolExecutor(SIDE) as ex:
    for r in ex.map(run, jobs):
        old.append(r)
        if OUT:
            with open(OUT, "a", encoding="utf8") as f: f.write(json.dumps(r, ensure_ascii=False) + "\n")
        if r["bad"] or r["kq"] == "HONG" or r["w"] == "tinh-anh" and not r["ta"]: print("FAIL", r)
T = defaultdict(list)
for r in old: T["quái" if r["w"] == "quai" else "tinh anh" if r["w"] == "tinh-anh" else ("trùm phụ" if r["k"] in HOMES else "trùm chương") + f", né {r['ne']}%", r["kho"]].append(r)
for (n, kho), l in sorted(T.items()): print(f"{n:24} {NAMES[kho]:11} thắng {sum(r['kq'] == 'THANG' for r in l):3}/{len(l):<3} {100 * sum(r['kq'] == 'THANG' for r in l) // len(l):3}%  {sum(r['giay'] for r in l) / len(l):5.0f} giây  {sum(r['binh'] for r in l) / len(l):.1f} bình  đi được {100 * sum(r.get("xa", r["kq"] == "THANG") for r in l) / len(l):3.0f}%")
