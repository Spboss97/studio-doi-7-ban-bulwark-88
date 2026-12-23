"""The workshop of the hundred maps. For every brief (de_bai.py) a frame is drawn (khung.py); the hired builder, a language model on the
graphics card, decides what stands in which zone; the surveyor below works out the metres; Godot grades; the builder mends.
python lam_map.py 1-3 [--rounds 3]   chapters 1 to 3     |   --fake 1-10   drawn lots instead of the builder   |   --lay 1-10   maps anew from the designs that were kept"""
import json, math, os, random, re, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import khung; from khung import seg, line; from de_bai import briefs
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; WIN = os.name == "nt"; BAI = HERE / "bai"; BC = HERE / "bo-cuc"
GODOT = r"E:\AI\Godot\Godot_v4.8-stable_win64_console.exe" if WIN else "/home/user/godot-bin/godot"; PORT = int(os.environ.get("PORT", 8123)); MODEL = r"C:\Users\PC\Doi7-Studio-19\models\Qwen3-8B-Q4_K_M.gguf"
BURNS = ("tent", "round_tent", "stall", "bench", "house", "cart", "crates", "barrels", "haystack", "fence")
R = dict(tent=2.05, round_tent=1.72, stall=1.6, forge=1.2, anvil=.4, trough=.6, campfire=.8, bench=.8, crates=1.0, barrels=.85, lantern=.25, ghost_lantern=.25, gate_tall=.75, gate_broken=.75, sign=.2, willow=.75, autumn_tree=.6, dead_tree=.6, rocks=.85, stump=.5, fallen_log=1.55, stilt_hut=2.5, boat=1.4,
 house=2.2, burnt_house=2.15, well=.95, windmill=1.6, haystack=1.1, scarecrow=.4, fence=1.45, cart=1.3, grave=.5, chest=.6, banner=.3, standing_stone=.6, mushrooms=.5, altar=1.2, skull_pile=.6, net_rack=1.15, mine_gate=2.1, mine_cart=.85, rail=.1, ore=.95, crystal=.75, crane=1.4, statue=.75, swan=.9, candles=.55, chapel=2.4, bell_tower=1.7, abbey_wall=1.75, crypt=1.85, castle_wall=1.8, tower=1.75, white_tower=1.5, lighthouse=1.5, column=.75, dummy=.45, weapon_rack=1.05, sword_grave=.65, horse_bones=1.2, ice_spikes=.85, obsidian=.9, cairn=.65, basalt=1.5, dragon_bones=2.5, vent=.95, arch=1.75, throne=1.6, dock=1.2, wreck=2.0, ship=2.9, oak=.65, hollow_oak=1.0, apple_tree=.6, silver_tree=.6, pine=.55, yew=.5, ash_tree=.6)
TREES = "willow autumn_tree dead_tree oak hollow_oak apple_tree silver_tree pine yew ash_tree".split(); TALL = TREES + "house burnt_house windmill chapel bell_tower tower white_tower lighthouse castle_wall crane arch crypt abbey_wall mine_gate".split(); LAMPS = ("lantern", "ghost_lantern"); WATER = ("boat", "stilt_hut", "dock", "wreck", "ship"); GATES = ("gate_tall", "gate_broken")
NATURE = TREES + "rocks stump fallen_log mushrooms basalt ice_spikes obsidian crystal vent".split()


def survey(d, b):   # design -> plan in metres and what did not fit
    f = khung.make(b["frame"], b["seed"]); g = random.Random(b["seed"]); Z = {q["id"]: q for q in f.zones}; notes = []; placed = []; things = []; main = f.roads[0]; low = f.low - (.6 if f.south is not None else 0)
    def free(k, x, z):
        r = R[k]; p = (x, z)
        if k in WATER:
            deep = [f.north - z] if f.north is not None and z < f.north else [z - f.south] if f.south is not None and z > f.south else [-9]
            return abs(x) < 17 and deep[0] > (r + .9 if k != "dock" else .9) and abs(z) < 17.5 and all(math.hypot(x - q[0], z - q[1]) > r + q[2] + .3 for q in placed) and all(line(p, l) > r - .6 for l in f.streams)
        if not (abs(x) < 18.7 - r * .5 and f.top + .7 + r < z < low - r): return False
        if b["land"] == 9 and k in BURNS and (any(line(p, l) < 2.4 + r for l in f.streams) or any((math.hypot((x - q[0]) / q[2], (z - q[1]) / q[3]) - 1.18) * min(q[2:4]) < r + 1.5 for q in f.ponds)): return False   # cloth and wood keep away from lava
        if any(line(p, l) < 1.05 + r for l in f.streams) or any((math.hypot((x - q[0]) / q[2], (z - q[1]) / q[3]) - 1.18) * min(q[2:4]) < r for q in f.ponds + f.mounds): return False
        if any(line(p, l) < .15 + r for l in f.roads) or math.hypot(x - f.start[0], z - f.start[1]) < 1.6 + r: return False
        if k in TALL and z > f.z(max(-24, min(24, x))) and line(p, main) < 2.1 + r: return False   # it would hide the road
        if k in LAMPS and any(t[0] in LAMPS and math.hypot(x - t[1], z - t[2]) < 3.4 for t in things): return False
        return all(math.hypot(x - q[0], z - q[1]) > r + q[2] + (.35 if k not in NATURE else .5) for q in placed)
    def put(k, x, z, turn, far=150):
        for i in range(far):
            a, q = i * 2.4, .42 * math.sqrt(i); u, v = x + q * math.cos(a), z + q * math.sin(a)
            if free(k, u, v): placed.append((u, v, R[k])); things.append([k, round(u, 2), round(v, 2), round(turn)]); return True
        return False
    camp, todo, lost = [0, 0, 0], [], []
    for q in d["groups"]:
        o = Z[q["zone"]]; x, z, rr = o["x"], o["z"], max(1.6, min(o["r"], 3.8)); items = [t["kind"] for t in q["things"] for _ in range(max(1, min(10, t["count"])))]; items.sort(key=lambda k: (k in NATURE, k != "campfire", -R[k])); n = len(items); fire = "campfire" in items
        if fire: camp = [round(x, 1), round(z, 1), 4.2]
        step = max([2 * R[k] + .45 for k in items if k not in WATER + LAMPS] or [2]); per = max(2, min(n, int(2 * rr / step) + 1)); spin = g.uniform(0, 6.283)
        for i, k in enumerate(items):
            a = spin + i * 6.283 / max(1, n - fire); how = q["arrangement"]; turn = g.uniform(-14, 14)
            if k == "campfire": u, v = x, z
            elif how == "ring": u, v = x + rr * .85 * math.cos(a), z + rr * .8 * math.sin(a); turn = math.degrees(-a) + 90 if k == "bench" else turn
            elif how == "row": u, v = x + (i % per - (per - 1) / 2) * step, z + (i // per - (max(1, math.ceil(n / per)) - 1) / 2) * step * .95; turn *= .4
            else: s = rr * math.sqrt(g.random()); u, v = x + s * math.cos(a * 1.7), z + s * math.sin(a * 1.7)
            if k in GATES: e = f.exit; u, v = 17.4, f.z(17.4) + (-2.3 if k == "gate_tall" else 2.3)
            elif k in LAMPS or k == "sign": s = 1 if z > f.z(x) else -1; v = f.z(max(-18, min(18, u))) + s * 1.8; turn = g.uniform(-20, 20)
            elif k == "mine_gate" and f.cliff is not None: v = f.top + 2.9; turn = 0
            elif k in WATER:
                if f.north is None and f.south is None: notes.append(f"{k} left out: this map has no lake"); continue
                up = f.north is not None; v = (f.north - (1.0 if k == "dock" else R[k] + 1.2)) if up else (f.south + (1.0 if k == "dock" else R[k] + 1.2)); turn = turn if k != "dock" else 0 if up else 180
            elif k in NATURE or k in ("skull_pile", "sword_grave", "ore"): turn = g.uniform(0, 360)
            if k in ("swan", "cart", "wreck"): turn = g.choice([-1, 1]) * g.uniform(25, 70)
            if k == "rail": todo.append((-1, k, u, v, turn, q)); continue
            todo.append((0 if k in ("mine_gate", "chapel", "house", "burnt_house", "tower", "bell_tower", "windmill", "dragon_bones", "throne", "arch", "lighthouse", "campfire", "ship", "dock") else 2 if k in NATURE else 1, k, u, v, turn, q))
    rails = max(sum(t[1] == "rail" for t in todo), b["needs"].get("rail", 0)); x = -14 + g.uniform(0, 4)
    while rails and x < 17:   # rails lie on the main road, end to end
        z = f.z(x); t = math.atan2(f.z(x + 1.5) - f.z(x - 1.5), 3)
        if all(line((x, z), l) > 2.6 for l in f.streams): things.append(["rail", round(x, 2), round(z, 2), round(-math.degrees(t))]); rails -= 1
        x += 3.15 * math.cos(t)
    want = {k: n for k, n in b["needs"].items() if k != "rail"}; most = 40 if b["stage"] == 10 else 50; first, rest = [], []
    for t in sorted((t for t in todo if t[1] != "rail"), key=lambda a: a[0]): (first if want.get(t[1], 0) > 0 else rest).append(t); want[t[1]] = want.get(t[1], 0) - 1
    for k, n in want.items():   # what the design forgot stands beside what it belongs to, or in the emptiest zone
        if n > 0:
            mate = next((t[5]["zone"] for t in todo if k in b["together"] and t[1] in b["together"]), None); busy = [t[5]["zone"] for t in todo]; o = Z[mate] if mate else min(Z.values(), key=lambda o: (busy.count(o["id"]), -o["r"])); notes.append(f"the design forgot {n} {k}")
            if k in WATER: o = max(Z.values(), key=lambda o: (-abs(o["z"] - (f.north if f.north is not None else f.south if f.south is not None else 0)) // 3, -busy.count(o["id"])))
            up = f.north is not None; lake = 0 if k not in WATER or (f.north is None and f.south is None) else (f.north - (1.0 if k == "dock" else R[k] + 1.2)) if up else (f.south + (1.0 if k == "dock" else R[k] + 1.2))
            for _ in range(n): first.append((1, k, o["x"] + g.uniform(-2, 2), lake or o["z"] + g.uniform(-2, 2), (0 if up else 180) if k == "dock" else g.uniform(-14, 14), {"zone": o["id"]}))
    moved = {}
    for _, k, u, v, t, q in first:
        if put(k, u, v, t): continue
        z0 = Z[q["zone"]]
        for o in sorted(Z.values(), key=lambda o: math.hypot(o["x"] - z0["x"], o["z"] - z0["z"])):
            if k not in WATER and put(k, o["x"], o["z"], t, 60): moved.setdefault((k, q["zone"]), o["id"]); break
        else: lost.append((k, q["zone"]))
    for _, k, u, v, t, q in rest:
        if len(things) < most: put(k, u, v, t, 60)
    few, wild = (3 if b["stage"] == 10 else 5), [k for k in b["nature"] if k not in ("hollow_oak", "basalt")]; quarter = lambda x: max(0, min(3, int((x + 19.2) // 9.6))); fill = 0   # empty quarters get trees and stones
    for i in range(60):
        n = [sum(quarter(t[1]) == j for t in things) for j in range(4)]; j = n.index(min(n))
        if min(n) >= few and len(things) >= (25 if b["stage"] == 10 else 34): break
        o = g.choice([o for o in Z.values() if quarter(o["x"]) == j] or list(Z.values())); fill += put(g.choice(wild), o["x"] + g.uniform(-3, 3), o["z"] + g.uniform(-3, 3), g.uniform(0, 360), 90)
    survey.filled = fill
    notes += [f"{k} found no room in zone {z} and was moved to {o}" for (k, z), o in moved.items()] + [f"no room for {k} in zone {z}" for k, z in sorted(set(lost))]
    # places kept for those who live here: 10 for creatures (4 round the boss), 3 for people; far from the start, apart from each other
    def clear(x, z, r=1.0): return abs(x) < 18 and f.top + 1 < z < low - .8 and all(line((x, z), l) > .8 + r * .4 for l in f.streams) and all((math.hypot((x - q[0]) / q[2], (z - q[1]) / q[3]) - 1.2) * min(q[2:4]) > r * .4 for q in f.ponds + f.mounds) and all(math.hypot(x - q[0], z - q[1]) > q[2] + r for q in placed)
    spots = [(x * .5, z * .5) for x in range(-36, 37) for z in range(-24, 27)]; g.shuffle(spots); boss = f.arena[:2] if b["stage"] == 10 else None; sp = []
    for gap in (4.6, 3.6, 2.8, 2.0):
        for x, z in spots:
            if len(sp) < (4 if boss else 10) and clear(x, z) and math.hypot(x - f.start[0], z - f.start[1]) > (9 if b["stage"] > 1 else 13) and all(math.hypot(x - q[0], z - q[1]) > gap for q in sp) and (not boss or 4 < math.hypot(x - boss[0], z - boss[1]) < 7): sp.append([x, z])
    folk = []
    if b["stage"] == 1:
        for t in sorted(things, key=lambda t: t[0] not in ("stall", "forge", "campfire", "well")):
            if t[0] in ("stall", "forge", "campfire", "well", "tent", "round_tent", "house", "cart", "crates") and len(folk) < 3:
                q = R[t[0]] + .55; s = next(((t[1] + q * math.cos(a), t[2] + q * math.sin(a)) for a in (1.57, 2.4, .7, 3.14, 0, 4.7) if clear(t[1] + q * math.cos(a), t[2] + q * math.sin(a), .3)), None)
                if s: folk.append([round(s[0], 1), round(s[1], 1), t[0]])
    r2 = lambda l: [[round(v, 2) if isinstance(v, float) else v for v in q] for q in l]
    return dict(name=b["name"], land=b["land"], stage=b["stage"], light=b["light"], seed=b["seed"], needs=b["needs"], least=22 if b["stage"] == 10 else 30, water_north=f.north, water_south=f.south, cliff=f.cliff, camp=camp, streams=[r2(l) for l in f.streams], roads=[r2(l) for l in f.roads], bridges=r2(f.bridges), ponds=r2(f.ponds), mounds=r2(f.mounds), start=f.start, exit=f.exit, things=things, spawns=sp, people=folk, boss=boss), notes, Z


# what makes sense side by side: the measure of a design that luck does not reach
_sets = ["tent round_tent campfire bench", "stall crates barrels cart", "forge anvil trough", "house burnt_house well fence cart haystack crates", "windmill haystack cart fence scarecrow", "grave crypt candles statue skull_pile", "mine_gate mine_cart ore crane", "chapel altar candles statue bench", "bell_tower abbey_wall candles", "column statue altar candles swan bench", "net_rack barrels crates boat house", "castle_wall tower weapon_rack", "dummy weapon_rack bench", "sword_grave grave horse_bones cairn", "standing_stone altar", "dragon_bones skull_pile", "white_tower column statue", "throne column candles statue", "lighthouse crates barrels"]
PAIRS = {}
for q in _sets:
    for k in q.split(): PAIRS.setdefault(k, set()).update(q.split())


def grade(plan, file):
    file.parent.mkdir(parents=True, exist_ok=True); file.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf8")
    r = subprocess.run([GODOT, "--headless", "--path", str(ROOT), "--", "grade", str(file)], capture_output=True, text=True, encoding="utf8", errors="replace", timeout=90); m = re.search(r"^GRADE (.*)$", r.stdout, re.M)
    if not m: raise SystemExit("the grader did not answer:\n" + (r.stdout + r.stderr)[-1500:])
    return json.loads(m[1])


def judge(d, b, file):
    p, notes, Z = survey(d, b); g = grade(p, file); wrong = []; at = lambda ks: [t for t in p["things"] if t[0] in ks]
    if len(b["together"]) > 1:
        q = at(b["together"][:1]); far = [t for t in at(b["together"][1:]) if q and min(math.hypot(t[1] - o[1], t[2] - o[2]) for o in q) > 6.5]
        if far and len(far) > .34 * len(at(b["together"][1:])): wrong.append(f"{', '.join(b['together'])} belong together: put them into one zone or two zones side by side; now {', '.join(sorted({t[0] for t in far}))} stand far off")
    for k in b["at_start"]:
        if at([k]) and all(t[1] > -6 for t in at([k])): wrong.append(f"{k} must stand near the start")
    used = {q["zone"] for q in d["groups"]}
    if len(used) < 8: wrong.append(f"only {len(used)} zones are used; use at least 9 of the {len(Z)}")
    have = {q[0] for q in p["things"]}; built = [t for t in p["things"] if t[0] not in NATURE + ["lantern", "ghost_lantern", "rail", "sign", "banner"]]; have2 = [t for t in built if t[0] in PAIRS]; g["sense"] = None if len(have2) < 5 else round(100 * sum(sum(math.hypot(t[1] - o[1], t[2] - o[2]) < 5.5 and o[0] in PAIRS.get(t[0], ()) for o in built if o is not t) > 0 for t in built if t[0] in PAIRS) / max(1, sum(t[0] in PAIRS for t in built)))
    g["missing"] = [k for k in b["needs"] if k not in have]; mine = [f for f in g["faults"] if re.search(r"stands? in(side)? |middle line|must stand|outside|bridge from|deep water|cannot walk|rock face|nobody can", f)]
    say = lambda t: re.sub(r"the part x (-?\d+)\S*", lambda m: "of the map from left to right the " + {-19: "first", -9: "second", 0: "third", 9: "last"}.get(int(m[1]), m[1]) + " quarter", t)
    g["own"] = mine; g["faults"] = [say(t) for t in g["faults"]] + wrong + notes; g["score"] = max(0, g["score"] - 8 * len(wrong) - 2 * len(notes)); return g


SYSTEM = """You furnish maps for a role-playing game seen from above. Roads, water and rocks are laid already. You decide what stands in which zone; a surveyor works out the exact metres.
Answer on one line without spaces: an idea in one short sentence, then 9 to 13 groups. A group has z (its zone), a (arrangement: ring round a middle or a fire, row in straight rows, scattered as in nature) and t, a list of k (kind) and n (how many).
Rules:
- Give every thing the brief asks for, in at least that number. Then add trees, rocks and small things that suit the place until there are {least} things, never more than {most}: people must be able to walk and fight.
- Use at least 9 different zones, so that no part of the map is empty. One zone may hold two groups.
- A small zone takes 2 to 3 things, a medium zone 3 to 5, a large zone 4 to 8. Buildings, tents, towers and dragon_bones need a large or medium zone.
- Things that belong together go into the same zone or into zones side by side: benches round a campfire by the tents, crates and barrels by the stall, candles by graves, dummies by the weapon rack. Never one lonely bench or crate. Trees and rocks frame the others.
- Make this map differ from others: choose a clear main place and let it stand out."""
obj = lambda **p: {"type": "object", "properties": p, "required": list(p), "additionalProperties": False}


def task(b):
    Z = khung.make(b["frame"], b["seed"]).zones; least = 24 if b["stage"] == 10 else 34; schema = obj(idea={"type": "string", "maxLength": 90}, groups={"type": "array", "minItems": 9, "maxItems": 13, "items": obj(z={"enum": [q["id"] for q in Z]}, a={"enum": ["ring", "row", "scattered"]}, t={"type": "array", "minItems": 1, "maxItems": 4, "items": obj(k={"enum": b["kit"]}, n={"type": "integer", "minimum": 1, "maximum": 5})})})
    text = f"The land: {b['place']}.\nBrief: {b['text']}\nIt must have at least: {json.dumps(b['needs'])}\n" + (f"These belong together: {', '.join(b['together'])}\n" if b["together"] else "") + ("The boss waits on the open ground in the middle; keep it empty.\n" if b["stage"] == 10 else "") + f"Trees and wild things of this land: {', '.join(b['nature'])}\nZones:\n" + "\n".join(q["text"] for q in Z)
    return [{"role": "system", "content": SYSTEM.replace("{least}", str(least)).replace("{most}", str(least + 10))}, {"role": "user", "content": text}], schema


def ask(msgs, schema, seed):
    body = {"messages": msgs, "temperature": .5, "seed": seed, "max_tokens": 1500, "response_format": {"type": "json_schema", "json_schema": {"name": "map", "schema": schema}}, "chat_template_kwargs": {"enable_thinking": False}}; q = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}); return json.loads(urllib.request.urlopen(q, timeout=240).read())["choices"][0]["message"]["content"]


def plain(d): return dict(idea=d["idea"], groups=[dict(zone=q["z"], arrangement=q["a"], things=[dict(kind=t["k"], count=t["n"]) for t in q["t"]]) for q in d["groups"]])   # short words -> the surveyor's words


def lots(msgs, schema, seed):   # luck instead of a builder: the right things in the right number, only the places are drawn
    g = random.Random(seed); n = json.loads(re.search(r"at least: (.*)", msgs[1]["content"])[1]); zs = schema["properties"]["groups"]["items"]["properties"]["z"]["enum"]; wild = re.search(r"wild things of this land: (.*)", msgs[1]["content"])[1].split(", "); gr = []
    for k, m in n.items():
        while m > 0: q = min(m, g.randint(1, 3)); m -= q; gr.append(dict(z=g.choice(zs), a=g.choice(["ring", "row", "scattered"]), t=[dict(k=k, n=q)]))
    return json.dumps(dict(idea="drawn", groups=gr + [dict(z=g.choice(zs), a="scattered", t=[dict(k=g.choice(wild), n=3)]) for _ in range(5)]))


def make(b, asker, rounds, who):
    msgs, schema = task(b); best = None; rank = lambda g: (g["walkable"], not g.get("missing"), g["score"]); log = []
    for i in range(rounds):
        t = time.time(); text = ""
        try: text = asker(msgs, schema, b["seed"] * 10 + i); d = plain(json.loads(text)); g = judge(d, b, BAI / f"{who}-{b['key']}.json"); g["plan"] = (BAI / f"{who}-{b['key']}.json").read_text(encoding="utf8")
        except (json.JSONDecodeError, KeyError, OSError, subprocess.TimeoutExpired) as e: g = {"score": 0, "walkable": False, "faults": [f"the answer is not a whole design: {e!r}"], "things": 0}; d = None
        log.append(f"{g['score']}/{time.time() - t:.0f}s")
        if best is None or rank(g) > rank(best): best = {**g, "design": d, "round": i + 1, "filled": getattr(survey, "filled", 0)}
        if g["score"] >= 94 and g["walkable"] and not g.get("missing"): break
        msgs = msgs[:2] + [{"role": "assistant", "content": text}, {"role": "user", "content": "The engine tested your design and found:\n- " + "\n- ".join(g["faults"][:20]) + "\nWrite the whole design again with every fault mended. Keep what was right."}]
    ok = best["walkable"] and not best.get("missing") and best["score"] >= 85
    if ok and who == "tho":
        BC.mkdir(exist_ok=True); (ROOT / "maps" / f"{b['key']}.json").write_text(best["plan"], encoding="utf8"); (BC / f"{b['key']}.json").write_text(json.dumps({"score": best["score"], "round": best["round"], **best["design"]}, ensure_ascii=False), encoding="utf8")
    print(f"{b['key']} {'ok ' if ok else 'BAD'} {best['score']:3} things={best['things']:2} sense={best.get('sense') if best.get('sense') is not None else "-":>3} [{' '.join(log)}]" + (f" missing {best['missing']}" if best.get("missing") else "") + (f" | {best['faults'][:3]}" if not ok or best.get("own") else ""), flush=True); return ok, best["score"], best.get("sense")


def main(v):
    B = briefs(); part = next((a for a in v if re.fullmatch(r"\d+(-\d+)?", a)), "1-10"); lo, hi = (part.split("-") * 2)[:2]; todo = [b for b in B.values() if int(lo) <= b["land"] <= int(hi) and b["key"] != "c03-m01"]; rounds = int(v[v.index("--rounds") + 1]) if "--rounds" in v else 3
    if "--only" in v: todo = [B[k] for k in v[v.index("--only") + 1].split(",")]
    if "--rest" in v: todo = [b for b in todo if not (ROOT / "maps" / f"{b['key']}.json").exists()]
    def run(asker, who, side):
        with ThreadPoolExecutor(side) as ex: out = list(ex.map(lambda b: make(b, asker, rounds, who), todo))
        print(f"RESULT {who}: {sum(o[0] for o in out)} of {len(out)} maps passed, average {sum(o[1] for o in out) / max(1, len(out)):.1f}, sense {sum(o[2] for o in out if o[2] is not None) / max(1, sum(o[2] is not None for o in out)):.0f} of 100", flush=True)
    if "--fake" in v: return run(lots, "boc-tham", os.cpu_count() or 4)
    if "--lay" in v:
        for b in todo:
            d = BC / f"{b['key']}.json"
            if d.exists(): d = json.loads(d.read_text(encoding="utf8")); p, notes, _ = survey(d, b); (ROOT / "maps" / f"{b['key']}.json").write_text(json.dumps(p, ensure_ascii=False), encoding="utf8"); print(b["key"], len(p["things"]), notes[:2])
        return
    exe = next(Path(r"C:\Users\PC\Doi7-Studio-19\app\runtime\vulkan").rglob("llama-server.exe")); BAI.mkdir(exist_ok=True); logf = BAI / f"llama-{PORT}.log"; log = open(logf, "w"); s = subprocess.Popen([str(exe), "-m", MODEL, "--port", str(PORT), "--host", "127.0.0.1", "-c", "32768", "-ngl", "99", "-np", "4"], stdout=log, stderr=log)
    try:
        for _ in range(90):
            try: urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2); break
            except Exception:
                if s.poll() is not None: raise SystemExit("the model server stopped; see its log in bai")
                time.sleep(1)
        if "no usable GPU" in logf.read_text(errors="replace"): raise SystemExit("the model server does not use the graphics card")
        run(ask, "tho", 4)
    finally: s.terminate(); s.wait(20)
if __name__ == "__main__": main(sys.argv[1:])
