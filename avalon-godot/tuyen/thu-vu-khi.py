"""Weighs the six kinds of weapons against each other: python tuyen/thu-vu-khi.py [bia] [tran] [--lot 2] [--side 4] [--kho 2] --ra FOLDER
bia: what every weapon does to one who stands still, and to three (trial.gd, quest suc). tran: a middling Cai fights with each kind through the maps and the bosses of thu-do-kho.py; what was played already stands in FOLDER/KIND.jsonl and is not played again.
What is to be level is Hero.FORCE. A weapon that must go near may strike harder than one that need not. GODOT=path of the engine."""
import json, os, subprocess, sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; GODOT = os.environ.get("GODOT", "godot"); A = sys.argv[1:]
def opt(n, d): return A[A.index(n) + 1] if n in A else d
OUT = Path(opt("--ra", "vu-khi")); OUT.mkdir(parents=True, exist_ok=True); SIDE = opt("--side", "4"); KINDS = {"kiem": "Kiếm", "thuong": "Thương", "nang": "Vũ khí nặng", "dao": "Song dao", "cung": "Cung", "gay": "Trượng"}; both = not ({"bia", "tran"} & set(A))


def still(k):
    o = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--fixed-fps", "60", "--", "quest", "suc", "res://maps/tran-1.json", f"loai={k}"], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=900).stdout
    return k, [json.loads(l[4:]) for l in o.splitlines() if l.startswith("SUC ")]


if both or "bia" in A:
    print("Sức đánh mỗi giây khi không có chỉ số cộng thêm (đồ thường, chưa rèn): một bia, ba bia")
    with ThreadPoolExecutor(int(SIDE)) as ex:
        for k, l in ex.map(still, KINDS):
            (OUT / f"bia-{k}.json").write_text(json.dumps(l, ensure_ascii=False), encoding="utf8")
            if l: a = min(l, key=lambda r: r["bac"]); print(f"  {KINDS[k]:12} {a['tran']:5.1f} {a['tran3']:6.1f}   ({len(l)} món)")
if both or "tran" in A:
    for k in KINDS: subprocess.run([sys.executable, str(ROOT / "tuyen/thu-do-kho.py"), "quai", "trum", "--kho", opt("--kho", "2"), "--lot", opt("--lot", "2"), "--side", SIDE, "--tay", k, "--ra", str(OUT / f"{k}.jsonl")], stdout=subprocess.DEVNULL)
    print(f"{'':12} {'quái':>14} {'trùm phụ':>14} {'trùm chương':>14} {'tất cả':>16}      (thắng, đi được bao xa)")
    homes = (ROOT / "scripts/rival.gd").read_text(encoding="utf8").split("const HOMES := {")[1].split("}")[0]
    for k in KINDS:
        T = defaultdict(list)
        for x in (OUT / f"{k}.jsonl").read_text(encoding="utf8").splitlines(): r = json.loads(x); T["quai" if r["w"] == "quai" else "phu" if r["k"] in homes else "chuong"].append(r); T["tat"].append(r)
        cell = lambda l: f"{sum(r['kq'] == 'THANG' for r in l)}/{len(l)} {100 * sum(r['xa'] for r in l) / max(1, len(l)):.0f}%"
        print(f"{KINDS[k]:12} {cell(T['quai']):>14} {cell(T['phu']):>14} {cell(T['chuong']):>14} {cell(T['tat']):>16}")
