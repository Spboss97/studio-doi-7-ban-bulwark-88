"""What he owns when he comes to each chapter: python tuyen/thu-cua-cai.py [--lot 2] [--side 4] [--ra FILE]
Every map of the game is opened once a lot (quest tui, trial.gd): its chests, what lies about, what its creatures and its boss leave, all by the game's own hand. Then two players walk through the ten chapters:
ky: opens everything he sees, every hidden chest, fells every creature. vua: seven of ten plain chests and creatures, four of ten hidden ones, half of the barrels. Side quests: ky all of them, vua every other one.
Nobody buys or sells; the last table says how far a weapon and six pieces of gear can be forged from what he has (mean cost of a level: craft.gd, CHANCE, PITY, FEE).
GODOT=path of the engine."""
import json, os, re, subprocess, sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; GODOT = os.environ.get("GODOT", "godot"); A = sys.argv[1:]
def opt(n, d): return A[A.index(n) + 1] if n in A else d
LOT, SIDE, OUT = int(opt("--lot", 2)), int(opt("--side", 4)), Path(opt("--ra", "cua-cai.jsonl"))
MAPS = [f"c{c:02d}-m{m:02d}" for c in range(1, 11) for m in range(1, 11)]
src = (ROOT / "scripts/items.gd").read_text(encoding="utf8"); RANK = {k: int(r) for k, r in re.findall(r'"((?:vk|tb)-\w+)": \["[^"]*", (\d)', src)}
craft = (ROOT / "scripts/craft.gd").read_text(encoding="utf8"); CHANCE = json.loads(re.search(r"const CHANCE := (\[.*?\])", craft)[1]); FEE = json.loads(re.search(r"const FEE := (\[\[.*?\]\])", craft)[1]); PITY = float(re.search(r"const PITY := ([\d.]+)", craft)[1])
WARES = ["Thường", "Khá", "Quý", "Sử thi", "Truyền thuyết"]


def tries(f):      # how many strokes a level takes on the average, each that fails makes the next likelier
    n = 0.0; left = 1.0; k = 0
    while left > 1e-6 and k < 2000: p = min(1.0, CHANCE[f] * (1 + PITY * k) / 100); n += left; left *= 1 - p; k += 1
    return n


def level(x):      # Bag.need
    n = 1
    while x >= 60 + 25 * (n - 1) and n < 50: x -= 60 + 25 * (n - 1); n += 1
    return n


def run(j):
    m, lot = j; o = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--fixed-fps", "30", "--", "quest", "tui", f"res://maps/{m}.json", f"lot={lot}"], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=300).stdout
    x = re.search(r"^CUA (\{.*)$", o, re.M); return dict(json.loads(x[1]), lot=lot) if x else {"map": m, "lot": lot, "hong": o[-300:]}


old = [json.loads(l) for l in OUT.read_text(encoding="utf8").splitlines()] if OUT.exists() else []; have = {(r["map"], r["lot"]) for r in old}
with ThreadPoolExecutor(SIDE) as ex, open(OUT, "a", encoding="utf8") as f:
    for r in ex.map(run, [(m, l) for l in range(1, LOT + 1) for m in MAPS if (m, l) not in have]):
        if "hong" in r: print("FAIL", r); continue
        old.append(r); f.write(json.dumps(r, ensure_ascii=False) + "\n")
gifts = defaultdict(lambda: [0, 0, 0])
for c in range(1, 11):
    for q in json.loads((ROOT / f"maps/nhiem-vu/c{c:02d}.json").read_text(encoding="utf8")).values(): gifts[c][0] += q["gold"]; gifts[c][1] += len(q.get("give", [])); gifts[c][2] += q.get("xp", 0)
SHARE = {"ky": dict(ruong=1, an=1, nam=1, vo=1, quai=1, trum=1, viec=1), "vua": dict(ruong=.7, an=.4, nam=.6, vo=.5, quai=.7, trum=1, viec=.5)}
STEPS = [(tries(f), *FEE[f]) for f in range(10)]
print("Mỗi cấp rèn cần trung bình bao nhiêu lần gõ:", "  ".join(f"+{i + 1}: {s[0]:.1f}" for i, s in enumerate(STEPS)))
for who, w in SHARE.items():
    print(f"\n{'Người chơi kỹ' if who == 'ky' else 'Người chơi vừa'}: có được khi xong chương (cộng dồn, chưa mua bán)\nchương   " + "  ".join(f"{n:>9}" for n in WARES + ["Vàng", "Mảnh ch.", "Quặng sao", "Quặng", "Chìa"]) + "   vũ khí   cả bộ 7 món   cấp"); T = Counter()
    for c in range(1, 11):
        for r in old:
            if r["land"] != c: continue
            for k in ("ruong", "an", "vo", "nam", "quai", "trum"):
                for x in ([i for b in r[k] for i in b[1]] if k in ("ruong", "an", "vo") else r[k]):
                    p = w[k] / LOT
                    if x in RANK: T[RANK[x]] += p
                    elif x == "vp-tui_vang": T["vang"] += 35 * p
                    elif x == "vp-dong_vang": T["vang"] += 5.5 * p
                    elif x.startswith("vp-qu_"): T["quang"] += p
                    else: T[x] += p
        T["vang"] += gifts[c][0] * w["viec"]
        T["xp"] += gifts[c][2] * w["viec"] + sum(r.get("xp", 0) * w["quai"] + r.get("xp_trum", r.get("xp", 0)) - r.get("xp", 0) for r in old if r["land"] == c) / LOT
        def reach(n):      # the highest level n things can all be brought to
            f = 0; use = [0, 0]
            while f < 10:
                use = [use[0] + n * STEPS[f][0] * STEPS[f][1], use[1] + n * STEPS[f][0] * STEPS[f][2]]
                if use[0] > min(T["vp-manh_chuong"], T["vp-quang_sao"], T["quang"]) or use[1] > T["vang"]: break
                f += 1
            return f
        print(f"{c:6}   " + "  ".join(f"{T[k]:9.0f}" for k in [0, 1, 2, 3, 4, "vang", "vp-manh_chuong", "vp-quang_sao", "quang", "vp-chia_khoa"]) + f"   +{reach(1):<6}  +{reach(7):<9}   {level(T['xp'])}")
