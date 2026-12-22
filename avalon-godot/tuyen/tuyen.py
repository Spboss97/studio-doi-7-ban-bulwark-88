"""Hiring a map builder for Godot. A candidate (a local language model) gets a brief and writes a plan; Godot itself grades the plan and
says what is wrong; the candidate may mend it. python tuyen.py MODEL.gguf NAME [--rounds 3] | --fake (tries the harness without a model)"""
import json, os, re, subprocess, sys, time, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; WIN = os.name == "nt"
GODOT = r"E:\AI\Godot\Godot_v4.8-stable_win64_console.exe" if WIN else "/home/user/godot-bin/godot"; PORT = 8123
SIZE = {"tent": "2.8 x 3.1", "round_tent": "round 3.4", "stall": "2.8 x 1.5", "forge": "1.9 x 1.5", "anvil": "0.7", "trough": "1.1 x 0.5", "campfire": "1.5", "bench": "1.5 x 0.4", "crates": "1.6 x 1.2", "barrels": "1.3 x 1.0", "lantern": "0.4 (warm light)", "ghost_lantern": "0.4 (cold teal light)", "gate_tall": "1.1", "gate_broken": "1.1", "sign": "0.3", "willow": "1.3", "autumn_tree": "1.0", "dead_tree": "1.0", "rocks": "1.6", "stump": "0.9", "fallen_log": "3.0 x 0.6", "stilt_hut": "4 x 4, ONLY in deep lake water", "boat": "2.6 x 0.8, ONLY in deep water"}
BRIEFS = {
 "cho-ca": {"seed": 31, "text": "A fishing market on the shore of a misty lake. The lake is in the north. One stream leaves the lake and runs south through the east half of the map. The market with stalls, barrels and crates lies in the west by the shore; a road leads from it over a bridge to the exit at the right edge. Boats lie in the lake, a stilt hut stands in it.", "needs": {"stall": 3, "boat": 2, "stilt_hut": 1, "campfire": 1, "barrels": 3, "crates": 2, "lantern": 4, "willow": 4, "autumn_tree": 3, "rocks": 3}},
 "lo-ren-hoang": {"seed": 32, "text": "A forsaken forge deep in the swamp wood. No lake. One stream runs from the north edge to the south edge a little left of the middle. The forge with its anvil and trough stands right of the stream among dead trees and cold ghost lanterns; two tents of travellers stand in the far left, where the hero starts. The road goes over a bridge, past the forge, and through an old broken gate at the right edge.", "needs": {"forge": 1, "anvil": 1, "trough": 1, "tent": 2, "campfire": 1, "gate_tall": 1, "gate_broken": 1, "ghost_lantern": 4, "dead_tree": 7, "willow": 3, "rocks": 5, "stump": 2}}}
SYSTEM = """You lay out maps for a top-down role-playing game. You write a plan in JSON; the game engine builds the 3D map from it.
Metres. x grows to the right, from -19 (left edge) to 19 (right edge). z grows towards the viewer: north is negative, south is positive. The walkable land lies between z = -8 and z = 13.
Order of work:
1. Water. water_north: z of the shore of a lake in the north (about -8.5), or null. water_south: about 13.6, or null. streams: each a list of points [x, z, half_width], half_width 1.1 to 1.5, going on past the edge of the map (z -11 to z 16).
2. Roads: lists of points [x, z, half_width], half_width 1.0 to 1.5. The main road goes from the start to the exit at x = 19 and on to x = 24.
3. Bridges: [x1, z1, x2, z2, half_width 1.1]. Where a road crosses a stream there must be a bridge. A bridge follows the road. Work out where the middle of the stream is at that z; the two ends lie 2.7 m to the left and to the right of it, on dry land.
4. Ponds: [x, z, half_length, half_depth, "deep" or "shallow"], away from roads and things.
5. Things: at least 32, spread over the whole map, each on dry land, none inside another, none on a road or closer than 0.8 m to its side, none on the banks of the stream (stay 1.5 m off the water). Big things face the road. Trees and rocks stand along the north and south sides and in the corners. turn is in degrees; at 0 the front looks to the south.
start: where the hero begins, on free ground near the camp. exit: [18.6, z of the road there]. camp: [x, z, radius] of the worn ground in the camp."""
num = {"type": "number"}; pt = lambda n: {"type": "array", "items": num, "minItems": n, "maxItems": n}
SCHEMA = {"type": "object", "additionalProperties": False, "properties": {
 "water_north": {"anyOf": [num, {"type": "null"}]}, "water_south": {"anyOf": [num, {"type": "null"}]}, "streams": {"type": "array", "items": {"type": "array", "items": pt(3), "minItems": 4, "maxItems": 9}, "minItems": 1, "maxItems": 2},
 "roads": {"type": "array", "items": {"type": "array", "items": pt(3), "minItems": 2, "maxItems": 8}, "minItems": 1, "maxItems": 3}, "bridges": {"type": "array", "items": pt(5), "minItems": 1, "maxItems": 3},
 "ponds": {"type": "array", "items": {"type": "object", "properties": {"x": num, "z": num, "half_length": num, "half_depth": num, "kind": {"enum": ["deep", "shallow"]}}, "required": ["x", "z", "half_length", "half_depth", "kind"], "additionalProperties": False}, "maxItems": 5},
 "start": pt(2), "exit": pt(2), "camp": pt(3),
 "things": {"type": "array", "minItems": 28, "maxItems": 60, "items": {"type": "object", "properties": {"kind": {"enum": list(SIZE)}, "x": num, "z": num, "turn": num}, "required": ["kind", "x", "z", "turn"], "additionalProperties": False}}},
 "required": ["water_north", "water_south", "streams", "roads", "bridges", "ponds", "start", "exit", "camp", "things"]}


def plan_of(a, name):   # the candidate's answer in the form the engine reads
    b = BRIEFS[name]; p = {"name": name, "seed": b["seed"], "needs": b["needs"], **{k: a[k] for k in ("water_north", "water_south", "camp", "streams", "roads", "bridges", "start", "exit")}}
    p["ponds"] = [[q["x"], q["z"], max(0.6, q["half_length"]), max(0.5, q["half_depth"]), q["kind"]] for q in a["ponds"]]; p["things"] = [[q["kind"], q["x"], q["z"], q["turn"]] for q in a["things"]]; return p


def grade(plan, file):
    file.parent.mkdir(parents=True, exist_ok=True); file.write_text(json.dumps(plan), encoding="utf8")
    r = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--", "grade", str(file)], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=60)
    m = re.search(r"^GRADE (.*)$", r.stdout, re.M)
    if not m: raise SystemExit("the grader did not answer:\n" + (r.stdout + r.stderr)[-1500:])
    return json.loads(m[1])


def ask(msgs):
    body = {"messages": msgs, "temperature": 0.4, "seed": 7, "max_tokens": 6000, "response_format": {"type": "json_schema", "json_schema": {"name": "plan", "schema": SCHEMA}}, "chat_template_kwargs": {"enable_thinking": False}}
    q = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}); return json.loads(urllib.request.urlopen(q, timeout=300).read())["choices"][0]["message"]["content"]


def exam(who, asker, rounds, briefs):
    out = []
    for name in briefs:
        b = BRIEFS[name]; first = f"Brief: {b['text']}\nThings it must have at least: {json.dumps(b['needs'])}\nSizes in metres: {json.dumps(SIZE)}\nWrite the plan."; msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": first}]; best = None
        for i in range(rounds):
            t = time.time(); text = ""
            try: text = asker(msgs); a = json.loads(text); g = grade(plan_of(a, name), HERE / "bai" / f"{who}-{name}-{i + 1}.json")
            except (json.JSONDecodeError, KeyError, OSError) as e: g = {"score": 0, "walkable": False, "faults": [f"the answer is not a whole plan: {e!r}"], "things": 0, "kinds": 0}
            print(f"{who} {name} round {i + 1}: {g['score']} walkable={g['walkable']} things={g['things']} faults={len(g['faults'])} {time.time() - t:.0f}s", flush=True)
            for f in g["faults"][:5]: print("   -", f)
            if best is None or (g["walkable"], g["score"]) > (best["walkable"], best["score"]): best = {**g, "round": i + 1}
            if g["score"] >= 95 and g["walkable"]: break
            msgs = msgs[:2] + [{"role": "assistant", "content": text}, {"role": "user", "content": "The engine tested your plan and found these faults:\n- " + "\n- ".join(g["faults"][:24]) + "\nWrite the whole plan again with every fault mended. Keep what was right."}]
        out.append({"brief": name, **best})
    s = sum(o["score"] for o in out) / len(out); ok = all(o["walkable"] and o["score"] >= 85 for o in out); print(f"RESULT {who}: {s:.0f} {'PASSED' if ok else 'not passed'}"); (HERE / "bai").mkdir(exist_ok=True); (HERE / "bai" / f"KQ-{who}.json").write_text(json.dumps({"who": who, "score": s, "passed": ok, "tasks": out}, indent=1), encoding="utf8")


def main(v):
    rounds = int(v[v.index("--rounds") + 1]) if "--rounds" in v else 3; briefs = [v[v.index("--brief") + 1]] if "--brief" in v else list(BRIEFS)
    if v[0] == "--fake":   # the sample camp in the shape of an answer: the harness must grade it, and must refuse half an answer
        c = json.loads((ROOT / "maps/trai-dam-lay.json").read_text(encoding="utf8")); a = {k: c[k] for k in ("water_north", "water_south", "camp", "streams", "roads", "bridges", "start", "exit")}; a["ponds"] = [dict(zip(("x", "z", "half_length", "half_depth", "kind"), q)) for q in c["ponds"]]; a["things"] = [dict(kind=q[0], x=q[1], z=q[2], turn=(q[3] if len(q) > 3 and q[3] else 0)) for q in c["things"]]
        n = [0]
        def fake(msgs): n[0] += 1; return json.dumps(a)[:900] if n[0] == 1 else json.dumps(a)
        return exam("fake", fake, 2, briefs)
    exe = next(Path(r"C:\Users\PC\Doi7-Studio-19\app\runtime\vulkan").rglob("llama-server.exe")); log = open(HERE / "llama.log", "w")
    p = subprocess.Popen([str(exe), "-m", v[0], "--port", str(PORT), "--host", "127.0.0.1", "-c", "24576", "-ngl", "99", "-np", "1"], stdout=log, stderr=log)
    try:
        for _ in range(90):
            try: urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2); break
            except Exception:
                if p.poll() is not None: raise SystemExit("the model server stopped; see llama.log")
                time.sleep(1)
        if "no usable GPU" in (HERE / "llama.log").read_text(errors="replace"): raise SystemExit("the model server does not use the graphics card; exam not held")
        exam(v[1], ask, rounds, briefs)
    finally: p.terminate(); p.wait(20)
if __name__ == "__main__": main(sys.argv[1:])
