"""Hiring a map builder for Godot. A candidate (a local language model) gets a brief and writes a plan; Godot itself grades the plan and
says what is wrong; the candidate may mend it. python tuyen.py MODEL.gguf NAME [--rounds 3] | --fake (tries the harness without a model)"""
import json, os, re, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import do_dac, random
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; WIN = os.name == "nt"
GODOT = r"E:\AI\Godot\Godot_v4.8-stable_win64_console.exe" if WIN else "/home/user/godot-bin/godot"; PORT = int(os.environ.get("PORT", 8123))
KINDS = list(do_dac.R)
BRIEFS = {
 "cho-ca": {"seed": 31, "text": "A fishing market on the shore of a misty lake. The lake is in the north. One stream leaves the lake and runs south through the right half of the map. The market with its stalls, barrels and crates lies in the left half; a road leads from it over a bridge to the exit at the right edge. Boats and a stilt hut stand in the lake. Autumn trees and willows frame the map.", "needs": {"stall": 3, "boat": 2, "stilt_hut": 1, "campfire": 1, "barrels": 3, "crates": 2, "lantern": 4, "willow": 4, "autumn_tree": 3, "rocks": 3},
  "check": lambda p, x: [("the lake must be in the north", p["water_north"] is not None), ("the stream must run through the right half", x > 0), ("all stalls must stand in the left half (columns 1 to 4)", near(p, "stall", -19.2, 0)), ("barrels and crates belong to the market in the left half", near(p, "barrels", -19.2, 1) and near(p, "crates", -19.2, 1)), ("the market is torn apart: stalls, barrels and crates belong together", tight(p, ("stall", "barrels", "crates"), 7.5))]},
 "lo-ren-hoang": {"seed": 32, "text": "A forsaken forge deep in the swamp wood. There is no lake. One stream runs from north to south a little left of the middle (column 3 or 4). The forge with its anvil and trough stands right of the stream among dead trees and cold ghost lanterns. Two tents of travellers with a campfire stand at the far left, where the hero starts. The road goes over a bridge, past the forge, and through an old broken gate at the right edge.", "needs": {"forge": 1, "anvil": 1, "trough": 1, "tent": 2, "campfire": 1, "gate_tall": 1, "gate_broken": 1, "ghost_lantern": 4, "dead_tree": 7, "willow": 3, "rocks": 5, "stump": 2},
  "check": lambda p, x: [("there must be no lake", p["water_north"] is None and p["water_south"] is None), ("the stream must run a little left of the middle", -11 < x < 0), ("the forge must stand right of the stream", near(p, "forge", x, 19)), ("the tents must stand at the far left (columns 1 and 2)", near(p, "tent", -19.2, -9.2)), ("the campfire belongs to the tents", tight(p, ("tent", "campfire"), 6)), ("forge, anvil and trough belong together", tight(p, ("forge", "anvil", "trough"), 5)), ("most dead trees belong around the forge, right of the stream", sum(q[1] > x for q in p["things"] if q[0] == "dead_tree") >= 4)]},
 "ben-do": {"seed": 33, "text": "A lonely ferry landing in the evening. The lake is in the north, one boat waits in it. A single round tent of the ferryman with a campfire and two benches stands at the right end of the map, right of the stream. The stream runs through the left half. The left part is wild: willows, stumps and a fallen log, no buildings there. Lanterns light the road.", "needs": {"round_tent": 1, "boat": 1, "campfire": 1, "bench": 2, "lantern": 4, "willow": 6, "stump": 2, "fallen_log": 1, "rocks": 4, "crates": 1},
  "check": lambda p, x: [("the lake must be in the north", p["water_north"] is not None), ("the stream must run through the left half", x < 0), ("the round tent must stand at the right end (columns 7 and 8)", near(p, "round_tent", 9, 19.2)), ("the campfire and the benches belong to the round tent", tight(p, ("round_tent", "campfire", "bench"), 5)), ("no buildings in the left half", not any(q[0] in ("tent", "round_tent", "stall", "forge") and q[1] < 0 for q in p["things"])), ("the willows belong mostly to the left half", sum(q[1] < 0 for q in p["things"] if q[0] == "willow") >= 4)]}}
near = lambda p, k, a, b: any(q[0] == k for q in p["things"]) and all(a <= q[1] <= b for q in p["things"] if q[0] == k)


def tight(p, kinds, r):
    q = [t for t in p["things"] if t[0] in kinds]
    if not q: return False
    x, z = sum(t[1] for t in q) / len(q), sum(t[2] for t in q) / len(q); return all(((t[1] - x) ** 2 + (t[2] - z) ** 2) ** .5 <= r for t in q)


SYSTEM = """You design maps for a role-playing game seen from above. You decide what stands where; a surveyor works out the exact metres afterwards.
The map has 8 columns, from 1 (left edge) to 8 (right edge). The main road runs from the left edge, where the hero starts, to the exit at the right edge. The row "north" lies behind the road, "south" lies in front of it, "lake" is the water of the northern lake (only boats and stilt huts stand there, and only when lake_north is true).
stream_columns: the columns the stream passes in the north, at the road, and in the south (2 to 7 each; neighbours differ by at most 1). The road crosses it on a bridge. Put no group in the column of the stream.
road_left, road_right: how far north or south the road runs left and right of the stream.
groups: 8 to 14 groups. Each has a column, a row, an arrangement (ring: around a fire; row: side by side; scattered: natural) and a list of kinds with counts. Things that belong together go into one group. A group holds 2 to 7 things.
Rules: at least 32 things in all, every pair of columns (1-2, 3-4, 5-6, 7-8) gets at least 5 things, both rows are used, trees and rocks frame the map. Follow the brief exactly: what it says about left, right, lake and stream is tested."""
c18 = {"type": "integer", "minimum": 1, "maximum": 8}; obj = lambda **p: {"type": "object", "properties": p, "required": list(p), "additionalProperties": False}
SCHEMA = obj(lake_north={"type": "boolean"}, lake_south={"type": "boolean"}, stream_columns={"type": "array", "items": {"type": "integer", "minimum": 2, "maximum": 7}, "minItems": 3, "maxItems": 3}, road_left={"enum": list(do_dac.ROW)}, road_right={"enum": list(do_dac.ROW)}, side_road=obj(column=c18, to={"enum": ["north", "south", "none"]}),
 ponds={"type": "array", "maxItems": 2, "items": obj(column=c18, side={"enum": ["north", "south"]})},
 groups={"type": "array", "minItems": 7, "maxItems": 15, "items": obj(name={"type": "string", "maxLength": 40}, column=c18, row={"enum": ["north", "south", "lake"]}, arrangement={"enum": ["ring", "row", "scattered"]}, things={"type": "array", "minItems": 1, "maxItems": 5, "items": obj(kind={"enum": KINDS}, count={"type": "integer", "minimum": 1, "maximum": 6})})})


def plan_of(a, name): return do_dac.plan(a, name, BRIEFS[name]["seed"], BRIEFS[name]["needs"])


def judge(a, name, file):   # the engine's faults, the surveyor's notes and what the brief says about places
    p, notes = plan_of(a, name); g = grade(p, file); wrong = [t for t, ok in BRIEFS[name]["check"](p, p["streams"][0][3][0]) if not ok]
    say = lambda f: re.sub(r"the part x (-?\d+)\S*", lambda m: "the part of the map in columns " + {-19: "1 and 2", -9: "3 and 4", 0: "5 and 6", 9: "7 and 8"}.get(int(m[1]), m[1]), f)
    have = {q[0] for q in p["things"]}; g["missing"] = [k for k in BRIEFS[name]["needs"] if k not in have]
    g["surveyor"] = [f for f in g["faults"] if re.search(r"stands? in(side)? |middle line|must stand|outside|bridge from|deep water|cannot walk", f)]
    g["faults"] = [say(f) for f in g["faults"]] + wrong + notes; g["score"] = max(0, g["score"] - 8 * len(wrong) - 2 * len(notes)); return g


def grade(plan, file):
    file.parent.mkdir(parents=True, exist_ok=True); file.write_text(json.dumps(plan), encoding="utf8")
    r = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--", "grade", str(file)], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=60)
    m = re.search(r"^GRADE (.*)$", r.stdout, re.M)
    if not m: raise SystemExit("the grader did not answer:\n" + (r.stdout + r.stderr)[-1500:])
    return json.loads(m[1])


def ask(msgs):
    body = {"messages": msgs, "temperature": 0.4, "seed": 7 + len(msgs) + int(time.time()) % 1000, "max_tokens": 3000, "response_format": {"type": "json_schema", "json_schema": {"name": "plan", "schema": SCHEMA}}, "chat_template_kwargs": {"enable_thinking": False}}
    q = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}); return json.loads(urllib.request.urlopen(q, timeout=300).read())["choices"][0]["message"]["content"]


def sit(who, asker, rounds, name):   # one brief
    b = BRIEFS[name]; first = f"Brief: {b['text']}\nThings it must have at least: {json.dumps(b['needs'])}\nWrite the plan."; msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": first}]; best = None; rank = lambda g: (g["walkable"], not g.get("missing"), g["score"])
    for i in range(rounds):
        t = time.time(); text = ""
        try: text = asker(msgs); a = json.loads(text); g = judge(a, name, HERE / "bai" / f"{who}-{name}-{i + 1}.json")
        except (json.JSONDecodeError, KeyError, OSError) as e: g = {"score": 0, "walkable": False, "faults": [f"the answer is not a whole plan: {e!r}"], "things": 0, "kinds": 0}
        out = [f"{who} {name} round {i + 1}: {g['score']} walkable={g['walkable']} things={g['things']} faults={len(g['faults'])} {time.time() - t:.0f}s"] + ["   - " + f for f in g["faults"][:4]]
        if g.get("surveyor"): out.append(f"   ! the surveyor's own faults: {g['surveyor'][:4]}")
        print("\n".join(out), flush=True)
        if best is None or rank(g) > rank(best): best = {**g, "round": i + 1}; (HERE / "bai" / f"{who}-{name}-bo-cuc.json").write_text(text, encoding="utf8")
        if g["score"] >= 95 and g["walkable"] and not g.get("missing"): break
        msgs = msgs[:2] + [{"role": "assistant", "content": text}, {"role": "user", "content": "The engine tested your plan and found these faults:\n- " + "\n- ".join(g["faults"][:24]) + "\nWrite the whole plan again with every fault mended. Keep what was right."}]
    return {"brief": name, **best}


def exam(who, asker, rounds, briefs, side=1):   # `side` briefs at the same time
    with ThreadPoolExecutor(side) as ex: out = list(ex.map(lambda n: sit(who, asker, rounds, n), briefs))
    s = sum(o["score"] for o in out) / len(out); ok = all(o["walkable"] and not o.get("missing") and o["score"] >= 85 for o in out); print(f"RESULT {who}: " + ", ".join(str(o["score"]) + (" missing " + "+".join(o["missing"]) if o.get("missing") else "") for o in out) + f" = {s:.0f} {'PASSED' if ok else 'not passed'}", flush=True)
    (HERE / "bai").mkdir(exist_ok=True); (HERE / "bai" / f"KQ-{who}.json").write_text(json.dumps({"who": who, "score": s, "passed": ok, "tasks": out}, indent=1), encoding="utf8")


def main(v):
    rounds = int(v[v.index("--rounds") + 1]) if "--rounds" in v else 3; briefs = [v[v.index("--brief") + 1]] if "--brief" in v else list(BRIEFS)
    if v[0] == "--fake":   # no model: lots are drawn. Every draw has the right things in the right number, only the places are luck: the mark a candidate must clearly beat
        g = random.Random(int(v[1]) if len(v) > 1 and v[1].isdigit() else 1)
        def lots(msgs):
            n = json.loads(re.search(r"at least: (.*)", msgs[1]["content"])[1]); c = g.randint(2, 7); gr = []
            for k, m in n.items():
                while m > 0: q = min(m, g.randint(1, 3)); m -= q; gr.append(dict(name="lot", column=g.randint(1, 8), row="lake" if k in do_dac.WATER else g.choice(["north", "south"]), arrangement=g.choice(["ring", "row", "scattered"]), things=[dict(kind=k, count=q)]))
            for _ in range(4): gr.append(dict(name="lot", column=g.randint(1, 8), row=g.choice(["north", "south"]), arrangement="scattered", things=[dict(kind=g.choice(do_dac.NATURE), count=3)]))
            return json.dumps(dict(lake_north=g.random() < .5, lake_south=g.random() < .3, stream_columns=[c, c, max(2, c - 1)], road_left=g.choice(list(do_dac.ROW)), road_right=g.choice(list(do_dac.ROW)), side_road=dict(column=g.randint(1, 8), to=g.choice(["north", "south", "none"])), ponds=[dict(column=g.randint(1, 8), side="south")], groups=gr))
        return exam("boc-tham" + (v[1] if len(v) > 1 and v[1].isdigit() else ""), lots, rounds, briefs)
    exe = next(Path(r"C:\Users\PC\Doi7-Studio-19\app\runtime\vulkan").rglob("llama-server.exe")); logf = HERE / "bai" / f"llama-{PORT}.log"; logf.parent.mkdir(exist_ok=True); log = open(logf, "w")
    p = subprocess.Popen([str(exe), "-m", v[0], "--port", str(PORT), "--host", "127.0.0.1", "-c", "24576", "-ngl", "99", "-np", "3"], stdout=log, stderr=log)
    try:
        for _ in range(90):
            try: urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2); break
            except Exception:
                if p.poll() is not None: raise SystemExit("the model server stopped; see its log in bai")
                time.sleep(1)
        if "no usable GPU" in logf.read_text(errors="replace"): raise SystemExit("the model server does not use the graphics card; exam not held")
        exam(v[1], ask, rounds, briefs, 3)
        if "--keep" in v:   # the maps of a candidate who passed go into the game
            k = json.loads((HERE / "bai" / f"KQ-{v[1]}.json").read_text(encoding="utf8"))
            for o in k["tasks"] if k["passed"] else []: (ROOT / "maps" / f"{o['brief']}.json").write_bytes((HERE / "bai" / f"{v[1]}-{o['brief']}-{o['round']}.json").read_bytes()); print("kept", o["brief"], "round", o["round"])
    finally: p.terminate(); p.wait(20)
if __name__ == "__main__": main(sys.argv[1:])
