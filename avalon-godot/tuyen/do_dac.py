"""The surveyor: turns a design in words (which group stands in which part of the map) into a plan in metres.
The map has 8 columns from left (1) to right (8) and three rows: north, south (of the main road) and lake."""
import math, random
R = {"tent": 2.05, "round_tent": 1.72, "stall": 1.6, "forge": 1.2, "anvil": .4, "trough": .6, "campfire": .8, "bench": .8, "crates": 1.0, "barrels": .85, "lantern": .25, "ghost_lantern": .25, "gate_tall": .75, "gate_broken": .75, "sign": .2, "willow": .75, "autumn_tree": .6, "dead_tree": .6, "rocks": .85, "stump": .5, "fallen_log": 1.55, "stilt_hut": 2.5, "boat": 1.4}
TALL = ("willow", "autumn_tree", "dead_tree"); LAMPS = ("lantern", "ghost_lantern"); WATER = ("boat", "stilt_hut"); NATURE = ("willow", "autumn_tree", "dead_tree", "rocks", "stump", "fallen_log"); ROW = {"north": -0.9, "middle": 0.5, "south": 2.4}   # never so near the lake that a stall has no room behind the road
col = lambda c: -19.2 + 4.8 * (c - 0.5)


def seg(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1))); return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz)


def plan(d, name, seed, needs):
    g = random.Random(seed); north = -8.5 if d["lake_north"] else None; south = 13.6 if d["lake_south"] else None; notes = []
    top, low = (-8.5 if north else -12.4), 13.2
    c1, c2, c3 = (col(max(2, min(7, c))) for c in d["stream_columns"]); zw, ze = ROW[d["road_left"]], ROW[d["road_right"]]
    # the stream runs straight down where the road crosses it, so that one straight bridge fits
    xs = c2; st = [[c1, -14, 1.5], [c1, -9.5, 1.45], [(c1 + xs) / 2, -6.6, 1.3], [xs, -4.6, 1.25], [xs, 5.2, 1.25], [(c3 + xs) / 2, 8, 1.3], [c3, 11, 1.4], [c3, 17, 1.6]]
    zb = zw; turn_at = xs + 4.2   # the road keeps its height over the bridge and changes it after
    road = [[-24, zw, 1.4], [xs, zb, 1.3], [turn_at, zb, 1.3], [min(turn_at + 4.5, 15.5), ze, 1.3], [24, ze, 1.4]]; roads = [road]; bridges = [[xs - 3.0, zb, xs + 3.0, zb, 1.1]]
    zr = lambda x: zb if x <= turn_at else ze if x >= road[3][0] else zb + (ze - zb) * (x - turn_at) / (road[3][0] - turn_at)
    if d["side_road"]["to"] != "none":
        x = col(d["side_road"]["column"])
        if abs(x - xs) < 5 or abs(x - (c1 if d["side_road"]["to"] == "north" else c3)) < 4.5: notes.append("the side road was left out: its column is too near the stream")
        else: roads.append([[x, zr(x), 1.0], [x + .8, (zr(x) + (top + 1.6 if d["side_road"]["to"] == "north" else 10)) / 2, .95], [x, top + 1.6 if d["side_road"]["to"] == "north" else 11, .9]])
    ponds = []
    for c, side in ((q["column"], q["side"]) for q in d["ponds"][:3]):
        x, z = col(c), (zr(col(c)) + (-4.6 if side == "north" else 5.6))
        if min(seg((x, z), a, b) for a, b in zip(st, st[1:])) > 5 and z - 1.6 > top and all(seg((x, z), a, b) > 3 for r in roads for a, b in zip(r, r[1:])): ponds.append([x, z, 2.3, 1.2, "deep"])
        else: notes.append(f"the pond in column {c} {side} was left out: no room")
    placed = []; things = []

    def free(k, x, z):
        r = R[k]; p = (x, z)
        if k in WATER: return north is not None and abs(x) < 17 and all(math.hypot(x - q[0], z - q[1]) > r + q[2] + .4 for q in placed) and -17 < z < north - r - .9
        if not (-18.6 + r * .5 < x < 18.6 - r * .5 and top + 1.0 + r < z < low - r - (0.8 if south else 0)): return False
        if any(seg(p, a, b) < 2.35 + r for a, b in zip(st, st[1:])): return False
        if any(math.hypot((x - q[0]) / (q[2] + 1.0 + r), (z - q[1]) / (q[3] + 1.0 + r)) < 1 for q in ponds): return False
        if any(seg(p, a, b) < a[2] + .15 + r for rd in roads for a, b in zip(rd, rd[1:])): return False
        if k in TALL and z > zr(x) and any(seg(p, a, b) < a[2] + 2.9 + r for rd in roads[:1] for a, b in zip(rd, rd[1:])): return False   # its crown would hide the road and the bridge
        if k in LAMPS and any(t[0] in LAMPS and math.hypot(x - t[1], z - t[2]) < 3.6 for t in things): return False   # lamps light the way, they do not stand in a bunch
        return all(math.hypot(x - q[0], z - q[1]) > r + q[2] + (.35 if k not in NATURE else .55) for q in placed)

    def put(k, x, z, turn):
        for i in range(260):   # outwards in a spiral to the nearest free place
            a, q = i * 2.4, .42 * math.sqrt(i); u, v = x + q * math.cos(a), z + q * math.sin(a)
            if free(k, u, v): placed.append((u, v, R[k])); things.append([k, round(u, 2), round(v, 2), round(turn)]); return True
        return False
    camp = [0, 0, 0]; todo = []; lost = []
    for q in d["groups"]:
        x = col(q["column"]); z = (north or -12) - 4 if q["row"] == "lake" else zr(x) + (-3.7 if q["row"] == "north" else 4.1); items = [t["kind"] for t in q["things"] for _ in range(max(1, min(8, t["count"])))]
        items.sort(key=lambda k: (k in NATURE, k != "campfire", -R[k])); n = len(items)
        if "campfire" in items: camp = [round(x, 1), round(z, 1), 4.2]
        for i, k in enumerate(items):
            a = i * 6.283 / max(1, n - ("campfire" in items)); how = q["arrangement"]; turn = g.uniform(-14, 14)
            if k == "campfire": u, v = x, z
            elif how == "ring": u, v = x + 2.7 * math.cos(a), z + 2.2 * math.sin(a); turn = math.degrees(-a) + 90 if k == "bench" else turn
            elif how == "row": u, v = x + (i - (n - 1) / 2) * 2.6, z
            else: u, v = x + g.uniform(-3.4, 3.4), z + g.uniform(-2.8, 2.8)
            if k in ("gate_tall", "gate_broken"): u, v = 17.6, ze + (-2.4 if k == "gate_tall" else 2.4)
            elif k in ("lantern", "ghost_lantern", "sign"): v = zr(u) + (-1.75 if q["row"] == "north" else 1.75); turn = g.uniform(-20, 20)
            elif k in NATURE: turn = g.uniform(0, 360)
            if k in WATER and north is None: notes.append(f"{k} left out: there is no lake in the north"); continue
            if k in WATER: v = north - 4
            todo.append((k in NATURE, k, u, v, turn, q))
    for _, k, u, v, t, q in sorted(todo, key=lambda a: a[0]):   # what people built first, then trees and stones
        if not put(k, u, v, t): lost.append((k, q))
    said = set()
    for k, q in lost:
        if (k, q["column"], q["row"]) in said: continue
        said.add((k, q["column"], q["row"])); room = [f"column {c} {w}" for c in range(1, 9) for w in ("north", "south") if any(free(k, col(c) + dx, zr(col(c)) + (-3.7 if w == "north" else 4.1) + dz) for dx in (-1.5, 0, 1.5) for dz in (-1.2, 0, 1.2))] if k not in WATER else []
        notes.append(f"no room for {k} in column {q['column']} {q['row']}: too much stands there" + (f"; there is room in {', '.join(room[:6])}" if room else ""))
    return {"name": name, "seed": seed, "needs": needs, "water_north": north, "water_south": south, "camp": camp, "streams": [st], "roads": roads, "bridges": bridges, "ponds": ponds, "start": [-16.5, zw], "exit": [18.4, ze], "things": things}, notes
