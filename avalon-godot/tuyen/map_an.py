"""The twenty hidden maps, two to a chapter: python tuyen/map_an.py [c01-an1 ...]. Writes maps/cNN-an1.json (creatures) and cNN-an2.json (quiet), maps/an.json, the talk in maps/loi/ and their lines in maps/troi.json.
Each map is drawn by hand below: the ground one can walk on (vale: lines of changing width), ways, water, what stands where. The surveyor here only moves a thing to the nearest free place, plants the edge and looks for places for the creatures.
x goes to the right, z towards the viewer, both in metres. A thing is (kind, x, z[, turn in degrees[, size]])."""
import json, math, random, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; MAPS = ROOT / "maps"
FOOT = 0.8; BEFORE = FOOT + 0.65      # scripts/hidden.gd: the way in, and where he stands before it


def kinds():      # the feet of all things, as scripts/world.gd has them: kind -> (radius for the surveyor, stands in water)
    s = (ROOT / "scripts" / "world.gd").read_text(encoding="utf8"); s = s[s.index("const KINDS := {"):s.index("const TREES")]; out = {}
    for f in ("pho", "haven", "joinery", "shore", "thanh"):      # and those of the towns, the castle and the shore
        t = (ROOT / "scripts" / f"{f}.gd").read_text(encoding="utf8"); s += "\n" + t[t.index("const KINDS := {"):]
    for m in re.finditer(r'"(\w+)": \["\w+", Vector2(?:\(([^)]*)\)|\.ZERO), Vector2(?:\([^)]*\)|\.ZERO), \[.*?\], ([01])\]', s):
        a, b = (float(v) for v in (m[2] or "0,0").split(",")); out[m[1]] = (a if b == 0 else math.hypot(a, b) / 2, m[3] == "1", (a, b))
    return out


K = kinds(); LOW = {"rail", "dock"}; TREES = {"willow", "autumn_tree", "dead_tree", "oak", "hollow_oak", "apple_tree", "silver_tree", "pine", "yew", "ash_tree"}
LAND_TREES = {1: ["ash_tree", "dead_tree", "apple_tree"], 2: ["oak", "oak", "autumn_tree", "hollow_oak"], 3: ["willow", "autumn_tree", "dead_tree"], 4: ["pine", "dead_tree", "basalt"], 5: ["yew", "yew", "dead_tree"], 6: ["willow", "dead_tree"], 7: ["autumn_tree", "dead_tree", "oak"], 8: ["pine", "pine", "dead_tree"], 9: ["ash_tree", "basalt", "basalt"], 10: ["silver_tree", "silver_tree", "willow", "oak"]}


def seg(p, a, b):      # signed: below 0 is inside
    dx, dz = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1))); return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz) - (a[2] + (b[2] - a[2]) * t)
def line(p, l): return min(seg(p, a, b) for a, b in zip(l, l[1:]))
def curve(pts, n=4):
    out = []; q = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(q) - 2):
        for k in range(n):
            t = k / n; out.append([round(.5 * (2 * q[i][j] + (q[i + 1][j] - q[i - 1][j]) * t + (2 * q[i - 1][j] - 5 * q[i][j] + 4 * q[i + 1][j] - q[i + 2][j]) * t * t + (3 * q[i][j] - q[i - 1][j] - 3 * q[i + 1][j] + q[i + 2][j]) * t ** 3), 2) for j in range(3)])
    return out + [[round(v, 2) for v in pts[-1]]]
def blob(x, z, r): return [[x - .05, z, r], [x + .05, z, r]]
def hall(x0, z0, x1, z1, r=1.6):      # a room with (nearly) square corners
    out = []; z = z0 + r
    while z < z1 - r + .01: out.append([[x0 + r, z, r], [x1 - r, z, r]]); z += max(.8, min(r * 1.2, (z1 - z0 - 2 * r) or 9))
    return out + [[[x0 + r, z1 - r, r], [x1 - r, z1 - r, r]]]
def ring(kind, n, x, z, rx, rz=None, first=0.0, look=True, size=None, skip=()): rz = rz or rx; return [(kind, x + rx * math.cos(a), z + rz * math.sin(a), (math.degrees(math.atan2(-math.cos(a), -math.sin(a))) if look else None)) + ((size,) if size else ()) for i in range(n) for a in [first + math.tau * i / n] if i not in skip]


class Map:
    def __init__(s, key, name, seed, vale, rim="da", ways=(), start=None, exit=None, mouths=None, streams=(), ponds=(), bridges=(), things=(), loot=(), folk=(), quai=0, loai=(), camp=None, tone=None, hour=9.0, sky=("quang",), idea="", host="", by=(), door="khe", hint="", talk=None, grow=1.0, stones=(), bank=None, stage=None, border=(), wild=1.0, plain=(), land=0):
        s.__dict__.update({k: v for k, v in locals().items() if k != "s"}); s.land = land or int(key[1:3]); s.g = random.Random(seed)

    def out(s, x, z): return min(line((x, z), l) for l in s.vale)      # how far outside the walkable ground (below 0: inside)
    def water(s, x, z):      # how far from the nearest water, roughly
        d = [line((x, z), l) for l in s.streams] + [(math.hypot((x - q[0]) / q[2], (z - q[1]) / q[3]) - 1.0) * min(q[2], q[3]) for q in s.ponds]
        if s.rim == "nuoc": d.append(-s.out(x, z))
        return min(d) if d else 9.0
    def on_bridge(s, x, z, r): return any(seg((x, z), [b[0], b[1], b[4]], [b[2], b[3], b[4]]) < r for b in s.bridges)

    def feet_of(s, k, x, z, turn, size):      # what stands on the ground, as circles: a long thing is a row of them
        a, b = K[k][2]
        if b == 0: return [(x, z, a * size)]
        a *= size; b *= size; along = a >= b; long, r = (a, b / 2 * 1.12) if along else (b, a / 2 * 1.12); n = max(1, math.ceil((long - 2 * r) / (r * 1.5)) + 1) if long > 2 * r else 1; t = math.radians(turn or 0); out = []
        for i in range(n):
            u = (-(long / 2 - r) + (long - 2 * r) * i / (n - 1)) if n > 1 else 0; dx, dz = (u, 0) if along else (0, u); out.append((x + dx * math.cos(t) + dz * math.sin(t), z - dx * math.sin(t) + dz * math.cos(t), r))
        return out

    def free(s, k, x, z, size=1.0, turn=None):
        r = K[k][0] * size; me = s.feet_of(k, x, z, turn, size)
        if K[k][1]: return s.water(x, z) < -max(.6, min(r, 1.3)) and not s.on_bridge(x, z, r + .3) and all(math.hypot(x - q[0], z - q[1]) > r + q[2] + .3 for q in s.feet)
        for x, z, r in me:
            if s.out(x, z) > -r - (.05 if k not in TREES else .25) or s.water(x, z) < r + (.5 if s.rim != "nuoc" else .3) or s.on_bridge(x, z, r + 1.0): return False
            if any(line((x, z), l) < r - .1 for l in s.roads): return False
            if any(math.hypot(x - q[0], z - q[1]) < r + 1.2 for q in (s.start, s.exit)) or any(math.hypot(x - q[0], z - q[1]) < r + FOOT + .3 for q in s.mouths): return False
            if any(math.hypot(x - q[1], z - q[2]) < r + (.9 if "ruong" in q[0] else .45) for q in s.loot): return False
            if any(math.hypot(x - q[0], z - q[1]) < r + q[2] + .12 for q in s.feet): return False
        return True

    def put(s, q, far=2.6):
        k, x, z = q[:3]; turn = q[3] if len(q) > 3 else None; size = q[4] if len(q) > 4 else 1.0
        if k in LOW: s.things.append([k, x, z, turn or 0] + ([size] if size != 1 else [])); return True
        for i in range(500):
            a, d = i * 2.4, .16 * math.sqrt(i)
            if d > far: break
            u, v = x + d * math.cos(a), z + d * math.sin(a)
            if s.free(k, u, v, size, turn): s.feet += s.feet_of(k, u, v, turn, size); s.things.append([k, round(u, 2), round(v, 2), None if turn is None else round(turn, 1)] + ([size] if size != 1 else [])); s.moved = max(s.moved, d); return True
        s.lost.append(f"{k} at {x:.1f} {z:.1f}"); return False

    def make(s):
        s.streams = [curve(l) for l in s.streams]; s.roads = [curve(l) for l in s.ways]; s.feet = []; hand = s.things; s.things = []; s.lost = []; s.moved = 0.0
        if s.mouths is None: s.mouths = [[s.start[0] - BEFORE, s.start[1], 90], [s.exit[0] + BEFORE, s.exit[1], -90]]
        else: s.start, s.exit = ([round(m[0] + BEFORE * math.sin(math.radians(m[2])), 2), round(m[1] + BEFORE * math.cos(math.radians(m[2])), 2)] for m in s.mouths)
        s.feet += [(m[0], m[1], FOOT) for m in s.mouths] + [(q[1], q[2], .7) for q in s.folk]
        for q in hand: s.put(q)
        made = len(s.things); xs = [q[0] for l in s.vale for q in l]; zs = [q[1] for l in s.vale for q in l]; box = (min(xs) - 6, max(xs) + 6, min(zs) - 6, max(zs) + 6)
        # what grows by itself along the foot of the edge
        area = sum(s.out(x * .5, z * .5) < 0 for x in range(int(box[0] * 2), int(box[1] * 2)) for z in range(int(box[2] * 2), int(box[3] * 2))) / 4; wild = s.stones or ["rocks", "stump"] if s.land not in (8, 9) else s.stones or ["rocks"]; n = 0
        for i in range(3000):
            if n >= area / 17 * s.wild: break
            x, z = s.g.uniform(box[0], box[1]), s.g.uniform(box[2], box[3]); d = s.out(x, z)
            if -2.3 < d < -.5: n += s.put((s.g.choice(wild), x, z, None, round(s.g.uniform(.7, 1.05), 2)), .3) if not s.lost else s.quiet((s.g.choice(wild), x, z, None, round(s.g.uniform(.7, 1.05), 2)))
        s.lost = [l for l in s.lost if any(abs(float(l.split()[2]) - q[1]) < .06 and l.split()[0] == q[0] for q in hand)]
        # beyond the edge: trees on the bank, none between the viewer and the ground
        edge = [list(q) for q in s.border]; trees = s.bank or LAND_TREES[s.land]; gap = {"da": 2.7, "rung": 1.9, "nuoc": 4.4}[s.rim] / s.grow
        for i in range(5000):
            x, z = s.g.uniform(max(-31, box[0] - 2), min(31, box[1] + 2)), s.g.uniform(max(-27, box[2] - 5), min(21, box[3] + 5)); d = s.out(x, z)
            if not {"da": 1.5, "rung": 1.2, "nuoc": 3.4}[s.rim] < d < {"da": 9.5, "rung": 9.0, "nuoc": 12}[s.rim] or any(math.hypot(x - q[1], z - q[2]) < gap for q in edge) or any(s.out(x, z - k * .7) < 1.1 for k in range(1, 19)): continue
            if s.rim == "nuoc" and any(math.hypot(x - q[1], z - q[2]) < 4 for q in s.things if K[q[0]][1]): continue
            if any(line((x, z), l) < 1.4 for l in s.streams): continue
            edge.append([s.g.choice(trees if s.rim != "nuoc" else ["dead_tree", "rocks", "dead_tree"] if s.land != 9 else ["basalt"]), round(x, 2), round(z, 2)])
        # towards the viewer the land rises too, but its slope is turned away from him: a row of low stones shows where the ground ends
        low = {"da": ["rocks"], "rung": ["rocks", "stump", "rocks", "mushrooms"], "nuoc": []}[s.rim]; x = box[0]
        while x < box[1] and low:
            z = box[2]
            while z < box[3]:      # every place where, going towards the viewer, the walkable part ends: also between two rooms
                z += .15
                if s.out(x, z - .15) < .7 <= s.out(x, z) and s.g.random() < .86 and all(math.hypot(x - q[1], z - q[2]) > 1.0 for q in edge): edge.append([s.g.choice(low), round(x, 2), round(z, 2)])
            x += s.g.uniform(.95, 1.5)
        # places for creatures: free, reachable, away from where he comes in, far from each other
        spawns = []
        if s.quai:
            c = [(x * .4, z * .4) for x in range(int(box[0] / .4), int(box[1] / .4)) for z in range(int(box[2] / .4), int(box[3] / .4))]; c = [p for p in c if s.out(*p) < -1.0 and s.water(*p) > 1.2 and not s.on_bridge(*p, 1.2) and math.dist(p, s.start) > 9 and all(math.hypot(p[0] - q[0], p[1] - q[1]) > q[2] + .8 for q in s.feet)]; s.g.shuffle(c)
            while c and len(spawns) < 10:
                p = max(c, key=lambda p: min([math.dist(p, q) for q in spawns] or [math.dist(p, s.start) * .5]))
                if spawns and min(math.dist(p, q) for q in spawns) < 2.2: break
                spawns.append(p)
        for q in s.loot:      # scripts/hidden.gd: CLEAR
            for f in (s.start, s.exit):
                if math.hypot(q[1] - f[0], q[2] - f[1]) < 2.55: s.lost.append(f"{q[0]} at {q[1]} {q[2]}: {math.hypot(q[1] - f[0], q[2] - f[1]):.1f} m from the mouth's place {f}")
        p = {"name": s.name, "seed": s.seed, "land": s.land, "chapter": s.land, "stage": s.stage or (8 if s.quai and s.land >= 8 else 5 if s.quai else 2), "hidden": True, "quai": s.quai, "rim": s.rim, "vale": [[[round(v, 2) for v in q] for q in l] for l in s.vale], "camp": s.camp or [0, 0, 0], "streams": s.streams, "roads": s.roads, "ponds": [list(q) for q in s.ponds], "bridges": [list(b) for b in s.bridges], "start": list(s.start), "exit": list(s.exit), "mouths": [list(m) for m in s.mouths], "things": s.things, "border": edge, "spawns": [[round(a, 1), round(b, 1)] for a, b in spawns], "folk": [list(q) for q in s.folk], "loot": [list(q) for q in s.loot], "secret": True, "boss": None, "least": 0, "light": "sang"}
        if s.loai: p["loai"] = list(s.loai)
        if s.tone: p["tone"] = s.tone
        s.size = (max(q[0] + q[2] for l in s.vale for q in l) - min(q[0] - q[2] for l in s.vale for q in l), max(q[1] + q[2] for l in s.vale for q in l) - min(q[1] - q[2] for l in s.vale for q in l)); s.area = area
        return p

    def quiet(s, q): n = len(s.lost); ok = s.put(q, .3); del s.lost[n:]; return ok


from map_an_ve import ALL      # the twenty drawings
if __name__ == "__main__":
    only = [a for a in sys.argv[1:] if a.startswith("c")]; maps = ALL(Map, curve, blob, hall, ring); book = {}; old = (MAPS / "troi.json").read_text(encoding="utf8"); sky = json.loads(old)
    for m in maps:
        book[m.key] = {"name": m.name, "host": m.host, "door": m.door, "by": list(m.by), "quai": bool(m.quai), "hint": m.hint}; sky[m.key] = {"gio": m.hour, "troi": list(m.sky), "y": m.idea}
        if only and m.key not in only: continue
        p = m.make(); (MAPS / f"{m.key}.json").write_text(json.dumps(p, ensure_ascii=False), encoding="utf8", newline="\n")
        if m.talk: (MAPS / "loi" / f"{m.key}.json").write_text(json.dumps(m.talk, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
        print(f"{m.key} {m.name}: {m.size[0]:.0f} x {m.size[1]:.0f} m, {m.area:.0f} m2 to walk on, {len(p['things'])} things, {len(p['border'])} beyond the edge, {m.quai} creatures at {len(p['spawns'])} places, moved up to {m.moved:.1f} m" + (f"\n   NO ROOM: {'; '.join(m.lost)}" if m.lost else ""))
    (MAPS / "an.json").write_text(json.dumps(book, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
    (MAPS / "troi.json").write_text("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sky.items()) + "\n}" + ("\n" if old.endswith("\n") else ""), encoding="utf8", newline="\n")
