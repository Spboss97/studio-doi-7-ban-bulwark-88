# do-fps.py 1-10 5 [100]: FPS on stage 5 of chapters 1 to 10 with 100 creatures, 1080p, one map after the other (two at once would spoil each other's numbers).
# "all" for the stage: every map of those chapters. Writes anh/fps-LO-HI-STAGE.txt, prints the slowest first. About 14 seconds a map.
import re, subprocess, sys, pathlib
sys.stdout.reconfigure(encoding="utf-8"); here = pathlib.Path(__file__).resolve().parent.parent; godot = here.parent / "Godot" / "Godot_v4.8-stable_win64_console.exe"
lo, hi = map(int, sys.argv[1].split("-")); stage = sys.argv[2]; n = sys.argv[3] if len(sys.argv) > 3 else "100"; rows = []
for c in range(lo, hi + 1):
    for m in range(1, 11) if stage == "all" else [int(stage)]:
        f = f"c{c:02}-m{m:02}"
        if not (here / "maps" / f"{f}.json").exists(): continue
        try: out = subprocess.run([str(godot), "--path", str(here), "--resolution", "1920x1080", "--", "fps", f"res://maps/{f}.json", f"quai={n}", "nhanh"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90).stdout
        except subprocess.TimeoutExpired: out = ""
        got = re.findall(r"^fps (\S+)\s+(\S+)\s+([\d.]+)\s+slowest hundredth\s+([\d.]+)\s+picture\s+([\d.]+) ms\s+game\s+([\d.]+)", out, re.M)
        if not got: rows.append((0.0, 0.0, f + "  NO ANSWER")); continue
        for g in got: rows.append((float(g[2]), float(g[3]), f"{f} {g[0]:8} {g[1]:10} {float(g[2]):6.1f} fps  slowest hundredth {float(g[3]):6.1f}  picture {g[4]} ms  game {g[5]} ms"))
rows.sort(); text = "\n".join(r[2] for r in rows); (here / "anh").mkdir(exist_ok=True); (here / "anh" / f"fps-{lo}-{hi}-{stage}.txt").write_text(text, encoding="utf-8"); print(text)
print(f"places {len(rows)}, under 60: {sum(r[0] < 60 for r in rows)}, slowest hundredth under 60: {sum(r[1] < 60 for r in rows)}, 120 and more: {sum(r[0] >= 120 for r in rows)}")
