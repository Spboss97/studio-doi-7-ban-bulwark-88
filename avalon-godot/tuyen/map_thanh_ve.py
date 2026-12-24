"""The three walled cities, read by tuyen/map_pho.py: ALL(Map, curve, blob, hall, ring) gives back three drawings with the same face as those of map_an_ve.py (key, name, hour, sky, idea ..., make() -> the plan).
Unlike the hidden maps nothing here is moved by the surveyor: each stone of a city has its place. make() only checks what was drawn and says in .lost what overlaps, stands on a street or cannot be walked to.
By itself: python tuyen/map_thanh_ve.py [--ra DIR] writes them to look at (DIR, or nowhere) and prints the check; kinds of scripts/pho.gd that are not there yet are shown as plain houses (--tam).
x to the right, z towards the viewer, in metres; a turn of 0 looks to the viewer, 90 to the right."""
import json, math, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
WALL, TOWER, GATE = 4.0, 1.5, 6.9      # how long a piece of wall is, how much of a side a corner tower takes, how wide a gate is
SHOP = (4.2, 3.7); AHEAD = .30      # the ground a shop has in scripts/pho.gd, and how far its counter pushes that ground forward: City moves every shop back by as much
FEET = {"tiem": SHOP, "nha_pho": SHOP, "quan_tro": (5.6, 4.2), "gieng_pho": (.9, 0), "sap_cho": (2.6, 1.4), "cot_den_pho": (.2, 0), "bang_tin": (1.6, .5), "cay_soi_gia": (1.2, 0)}
STAND_IN = {"tiem": "house", "nha_pho": "house", "quan_tro": "long_house", "gieng_pho": "well", "sap_cho": "stall", "cot_den_pho": "lantern", "bang_tin": "sign", "cay_soi_gia": "hollow_oak"}
# towns stand beyond the wall: seen, never reached. What may lie under a street: it stops no feet
FREE = {"cong_thanh", "rail", "dock", "boat", "flagstones", "hens"}


def feet():      # kind -> (width, depth) or (radius, 0), and its offset, as the scripts have them
    out = {}
    for f in ("world", "haven", "shore", "joinery", "thanh", "pho"):
        p = ROOT / "scripts" / f"{f}.gd"
        if not p.exists(): continue
        for m in re.finditer(r'"(\w+)": \["\w+", Vector2(?:\(([^)]*)\)|\.ZERO), Vector2(?:\(([^)]*)\)|\.ZERO), \[', p.read_text(encoding="utf8")): out.setdefault(m[1], ([float(v) for v in (m[2] or "0,0").split(",")], [float(v) for v in (m[3] or "0,0").split(",")]))
    return out


def way(turn): t = math.radians(turn); return math.sin(t), math.cos(t)      # where a thing with this turn looks
def at(x, z, turn, right=0.0, ahead=0.0): s, c = way(turn); return round(x + right * c + ahead * s, 2), round(z - right * s + ahead * c, 2)
def look(a, b): return round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 1)


def side(a, b, turn, kind="tuong_thanh", size=1.0, ends=TOWER):      # pieces of wall from corner a to corner b, between the towers
    long = math.dist(a, b); n = round((long - 2 * ends) / (WALL * size)); d = ((b[0] - a[0]) / long, (b[1] - a[1]) / long); step = (long - 2 * ends) / n
    if step > WALL * size + .02: size = round(step / WALL + .005, 3)      # a little larger rather than a slit between two pieces
    return [[kind, round(a[0] + d[0] * (ends + step * (i + .5)), 2), round(a[1] + d[1] * (ends + step * (i + .5)), 2), turn] + ([size] if size != 1 else []) for i in range(n)]


def gate(x, z, turn):      # the arch, what stops feet on both its sides, the bar at its far end
    return [["cong_thanh", x, z, turn]] + [["chan_cong", *at(x, z, turn, sg * 2.3), turn] for sg in (-1, 1)] + [["can_cong", *at(x, z, turn, 0, -1.55), turn]]


class City:
    def __init__(s, key, name, seed, land, walls, things, streets, doors, folk, gates, edge, hour, sky, idea, tone, border=(), camp=(0, 1, 5), bridges=(), flat=(), loot=(), more=None):
        s.__dict__.update({k: v for k, v in locals().items() if k != "s"}); s.host = s.hint = ""; s.door = "cong"; s.by = (); s.quai = 0; s.talk = None; s.lost = []; s.moved = 0.0; s.size = (edge[2], edge[3]); s.area = 0.0
        s.things = [[q[0], *at(q[1], q[2], q[3], 0, -AHEAD), *q[3:]] if q[0].startswith("tiem_") else q for q in things]

    def make(s):
        K = feet(); kind_of = lambda k: next((q for q in FEET if k.startswith(q)), k); (ax, az, at_), (bx, bz, bt) = s.gates
        things = [list(q) for q in s.walls] + gate(*s.gates[0]) + gate(*s.gates[1]) + [list(q) for q in s.things]
        start, exit_ = at(ax, az, at_, 0, 2.3), at(bx, bz, bt, 0, .5); people = []; roads = [list(map(list, l)) for l in s.streets]
        for shop, who, right in s.doors:      # a street to each door (1.8 wide), its keeper beside it
            q = next(q for q in s.things if q[0] == shop); d = (K.get(shop) or [FEET[kind_of(shop)]])[0]; deep = (d[1] or d[0] * 2) / 2 + AHEAD; door = at(q[1], q[2], q[3], 0, deep + .85); near = min((p for l in s.streets for a, b in zip(l, l[1:]) for p in ([a[0] + (b[0] - a[0]) * i / 8, a[1] + (b[1] - a[1]) * i / 8] for i in range(9))), key=lambda p: math.dist(p, door))
            roads.append([[*door, .9], [round(near[0], 2), round(near[1], 2), .9]]); people.append([f"nguoi:{who}", *at(q[1], q[2], q[3], right, deep + .60), q[3], "work"])
        people += [[f"nguoi:{q[0]}", *q[1:]] for q in s.folk]
        p = {"name": s.name, "seed": s.seed, "land": s.land, "chapter": s.land, "stage": 1, "city": True, "quai": 0, "edge": list(s.edge), "camp": list(s.camp), "streams": [], "roads": roads, "ponds": [], "bridges": [list(b) for b in s.bridges], "flat": [list(f) for f in s.flat],
             "start": list(start), "exit": list(exit_), "things": things, "border": [list(q) for q in s.border], "spawns": [], "people": [], "folk": people, "loot": [list(q) for q in s.loot], "secret": False, "boss": None, "least": 0, "light": "sang", "tone": s.tone, **(s.more or {})}
        s.check(p, K, kind_of); return p

    def check(s, p, K, kind_of):
        def boxes(q):      # what stops feet: (x, z, half width, half depth, turn); round things as circles
            k = q[0]; (w, d), off = K.get(k) or (FEET[kind_of(k)], (0, AHEAD if k.startswith("tiem_") else 0)); g = q[4] if len(q) > 4 else 1; x, z = at(q[1], q[2], q[3] or 0, off[0] * g, off[1] * g); return x, z, (w if d == 0 else w / 2) * g, d / 2 * g, q[3] or 0
        def gap(x, z, b):      # from a place to such a thing; below 0: inside
            dx, dz = x - b[0], z - b[1]
            if b[3] == 0: return math.hypot(dx, dz) - b[2]
            sn, cs = way(b[4]); u, v = abs(dx * cs - dz * sn) - b[2], abs(dx * sn + dz * cs) - b[3]; return math.hypot(max(u, 0), max(v, 0)) + min(max(u, v), 0)
        s.lost = []; solid = [(q[0], boxes(q), n) for n, q in enumerate(p["things"]) if q[0] not in FREE and (K.get(q[0]) or [FEET.get(kind_of(q[0]), (0, 0))])[0][0] > 0]; mine = len(s.walls) + 8
        for k, b, n in solid[:]:
            if n < mine: continue
            rim = [(b[0] + b[2] * math.cos(a), b[1] + b[2] * math.sin(a)) for a in (i * .52 for i in range(12))] if b[3] == 0 else [at(b[0], b[1], b[4], u * b[2], v * b[3]) for u in (-1, -.5, 0, .5, 1) for v in (-1, 0, 1)]
            for k2, b2, n2 in solid:
                if n2 != n and min(gap(*c, b2) for c in rim) < -.02 and (n2 < n or n2 < mine): s.lost.append(f"{k} at {b[0]:.1f} {b[1]:.1f} stands in {k2} at {b2[0]:.1f} {b2[1]:.1f}")
        def pace(l):
            for a, b in zip(l, l[1:]):
                n = max(1, int(math.dist(a[:2], b[:2]) / .3))
                for i in range(n + 1): yield a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
        inner = lambda x, z: s.edge[0] < x < s.edge[0] + s.edge[2] and s.edge[1] < z < s.edge[1] + s.edge[3] and all(math.dist((x, z), g[:2]) > 1.2 and (x - g[0]) * way(g[2])[0] + (z - g[1]) * way(g[2])[1] > 0 for g in s.gates)
        for l in p["roads"]:
            for x, z in pace(l):
                hit = min(((gap(x, z, b), k) for k, b, n in solid), default=(9, "")) if inner(x, z) else (9, "")
                if hit[0] < .8: s.lost.append(f"the street at {x:.1f} {z:.1f} is only {2 * max(hit[0], 0):.2f} wide beside {hit[1]}"); break
        for q in p["folk"]:
            hit = min((gap(q[1], q[2], b), k) for k, b, n in solid)
            if hit[0] < .34: s.lost.append(f"{q[0]} at {q[1]} {q[2]} stands in {hit[1]}")
        # can he walk everywhere he has to? a grid of 0.3 m, half a man wide
        E = s.edge; nx, nz = int(E[2] / .3), int(E[3] / .3); ok = [[all(gap(E[0] + i * .3, E[1] + j * .3, b) > .36 for _, b, _ in solid) for i in range(nx + 1)] for j in range(nz + 1)]; cell = lambda x, z: (max(0, min(nx, round((x - E[0]) / .3))), max(0, min(nz, round((z - E[1]) / .3))))
        todo = [cell(*p["start"])]; seen = set(todo)
        while todo:
            i, j = todo.pop()
            for u, v in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= u <= nx and 0 <= v <= nz and ok[v][u] and (u, v) not in seen: seen.add((u, v)); todo.append((u, v))
        for what, x, z in [("the exit", *p["exit"])] + [(q[0], q[1], q[2]) for q in p["folk"]]:
            c = cell(x, z)
            if not any((c[0] + u, c[1] + v) in seen for u in range(-3, 4) for v in range(-3, 4)): s.lost.append(f"nobody can walk to {what} at {x} {z}")
        s.area = len(seen) * .09
        if len(s.edge) and any(i in (0, nx) or j in (0, nz) for i, j in seen): s.open = True


def ALL(Map=None, curve=None, blob=None, hall=None, ring=None):
    out = []; NW, NE = (-14.95, -9.05, 45), (14.95, -9.05, -45); W, N, S = 18.4, -12.5, 13.4      # half the width; the northern wall; the southern one
    a, b, c, d = (-11.5, N), (-W, -5.6), (11.5, N), (W, -5.6)
    def ring_wall(low=True):      # the wall round a city: a straight north side, two slanting sides with the gates, west and east, a low wall to look over in the south
        q = side(a, c, 0) + side(b, (-W, S), 90) + side(d, (W, S), -90)
        q += [["thap_goc", x, z, t] for x, z, t in ((*a, 20), (*b, 60), (*c, -20), (*d, -60))] + [["thap_goc", -W, S, 120, .86], ["thap_goc", W, S, -120, .86]]
        return q + (side((-W, S), (W, S), 180, "tuong_thap", 1.0, 1.4) if low else [])
    trees = lambda kinds, far, n, seed: [[kinds[(i * 7 + seed) % len(kinds)], round(x, 2), round(z, 2)] for i in range(n) for x, z in [far(i)]]
    north = lambda i: (-27 + i * 3.9 + 1.3 * math.sin(i * 2.3), -19.5 - 2.2 * abs(math.sin(i * 1.7)))      # beyond the northern wall
    flank = lambda i: ((-1 if i % 2 else 1) * (22.0 + 2.4 * abs(math.sin(i * 1.9))), -12 + (i // 2) * 3.7)

    # ---------------------------------------------------------------- after map 30: the city of founders
    out.append(City("thanh-1", "Thành Đồng Hoen", 3401, 4, ring_wall(), [
        ["lo_duc", -9.0, -9.7, 0], ["tiem_duoc_gach", -4.4, -9.8, 0], ["dinh_thu", 2.7, -8.9, 0], ["thap_chuong", 8.95, -9.2, 0],
        ["tiem_vu_khi_gach", -15.2, -1.2, 70], ["tiem_giap_gach", -15.3, 4.1, 78], ["tiem_quang_gach", -15.2, 9.4, 84], ["tiem_trang_suc_gach", 15.2, -1.2, -70], ["tiem_tap_hoa_gach", 15.3, 4.1, -78], ["tiem_luong_gach", 15.2, 9.4, -84],
        ["forge", -6.4, 9.8, 35], ["anvil", -4.6, 10.6, 20], ["trough", -8.4, 11.0, 60], ["cauldron", 6.0, 9.8, -25], ["crates", 7.6, 10.6, -30, .8], ["barrels", 4.4, 11.0, 0, .9],
        ["tuong_dai", 0, 1.4, 0], ["dai_phun", 7.0, 3.4, 0], ["bao_cong", -6.4, 1.6, 20], ["gia_vu_khi", -11.9, 1.8, 72], ["vong_gac", -11.3, -3.1, 30], ["vong_gac", 11.3, -3.1, -30],
        ["co_thanh", -2.2, -5.5, 0], ["co_thanh", 7.4, -5.6, 0], ["co_thanh", 1.6, 11.6, 0],
        ["cot_den_da", -3.4, 5.4, 0], ["cot_den_da", 3.4, 5.4, 0], ["cot_den_da", -3.8, -.4, 0], ["cot_den_da", 3.8, -.2, 0], ["cot_den_da", -11.9, 6.8, 0], ["cot_den_da", 11.9, 6.8, 0],
        ["ore", -11.6, -9.0, 0, .7], ["bench", -3.4, 3.4, 100], ["bench", 3.4, 2.4, -90], ["mine_cart", -7.3, -6.9, 35, .9], ["handcart", -4.6, 5.0, 40, .8], ["stall", -1.2, 10.6, 8, .9]],
        [[[-19.5, -13.6, 1.5], [-13.0, -7.1, 1.5], [-6.0, -3.6, 1.5], [0, -2.4, 1.7], [6.0, -3.4, 1.5], [13.0, -7.1, 1.5], [19.5, -13.6, 1.5]], [[-6.0, -3.6, 1.2], [-9.0, -.6, 1.2], [-9.2, 4.6, 1.2], [-6.4, 7.0, 1.3], [0, 7.8, 1.6], [6.8, 7.2, 1.3], [10.4, 4.6, 1.1], [9.8, -.6, 1.1], [6.0, -3.4, 1.2]], [[-9.2, 4.6, 1.0], [-10.0, 8.6, 1.0]], [[10.4, 4.6, 1.0], [10.4, 8.8, 1.0]], [[2.7, -4.4, 1.6], [2.4, -2.8, 1.6]], [[-1.9, -2.6, 1.1], [-2.0, 1.4, 1.1], [-1.2, 5.4, 1.1], [0, 7.8, 1.2]], [[1.9, -2.6, 1.1], [2.0, 1.0, 1.0], [1.4, 5.4, 1.1], [0, 7.8, 1.2]]],
        [("tiem_vu_khi_gach", "vu_khi", 1.2), ("tiem_giap_gach", "giap", 1.2), ("tiem_quang_gach", "quang", 1.2), ("tiem_trang_suc_gach", "trang_suc", -1.2), ("tiem_tap_hoa_gach", "tap_hoa", -1.2), ("tiem_luong_gach", "luong", -1.2), ("tiem_duoc_gach", "duoc", 1.2)],
        [["ren", -5.0, 9.4, 40, "work"], ["thuoc", 6.9, 8.9, -30, "work"], ["chu_thanh", 1.2, -4.6, 0, ""], ["gac", -10.2, -2.0, 40, ""], ["khach_1", 1.6, 3.4, -150, ""]],
        [NW, NE], [-19.2, -13.4, 38.4, 27.0], 17.2, ["quang", "bui", "may"], "Tường đá đỏ, mái đồng đã hoen xanh. Lò đúc lớn chưa bao giờ tắt, và mọi thứ ở đây đều kêu như chuông khi gõ vào.",
        {"paved": 1.0, "trod": ["6d5548", "9a7a66"], "green": .35, "flower": .1, "rubble": .1}, [["lo_duc", -20.5, -18.8], ["lo_duc", 14.5, -19.6]] + trees(["pine", "rocks", "dead_tree"], north, 14, 1) + trees(["pine", "rocks"], flank, 12, 3), (0, 2, 7), flat=[[0, -2, 64, 46, .06]], loot=[["vp-dong_vang", -9.8, 12.2, 0], ["vp-quang_sao", -6.7, -9.4, 0]]))

    # ---------------------------------------------------------------- after map 60: the city of soldiers
    far = side((-15.5, -17.6), (15.5, -17.6), 0, size=1.2, ends=1.9) + [["thap_goc", -15.5, -17.6, 0, 1.2], ["thap_goc", 15.5, -17.6, 0, 1.2]]      # the second, higher wall behind the first
    out.append(City("thanh-2", "Thành Cờ Trắng", 3702, 7, ring_wall() + far, [
        ["tiem_vu_khi_go", 8.0, -9.0, 0], ["dinh_thu", 1.0, -8.45, 0], ["thap_chuong", -5.4, -9.4, 0], ["round_tent", -8.6, -8.9, 20, .8],
        ["tiem_giap_go", 15.2, -1.2, -70], ["tiem_quang_go", 15.3, 4.1, -78], ["tiem_trang_suc_go", 15.2, 9.4, -84], ["tiem_duoc_go", -15.2, -1.2, 70], ["tiem_luong_go", -15.3, 4.1, 78], ["tiem_tap_hoa_go", -15.2, 9.4, 84],
        ["forge", 7.4, 10.6, -20], ["anvil", 5.6, 11.4, 0], ["trough", 9.4, 11.6, -60], ["cauldron", -8.6, 10.6, 30], ["crates", -10.0, 11.8, 30, .8],
        ["tuong_dai", -1.0, 1.3, 0], ["bao_cong", -6.5, -1.4, 14], ["dai_phun", -6.6, 3.4, 0, .9],
        ["hinh_nom", 4.4, 1.0, -20], ["hinh_nom", 6.4, .2, 0], ["hinh_nom", 8.4, .4, 20], ["hinh_nom", 4.2, 5.4, -30], ["gia_vu_khi", 10.4, 1.6, -80], ["gia_vu_khi", 6.4, 6.6, 0], ["vong_gac", -11.3, -3.1, 30], ["vong_gac", 11.3, -3.1, -30],
        ["tent", -4.4, 10.8, 25], ["round_tent", 2.6, 11.2, -20, .9], ["campfire", -1.2, 9.6, 0], ["clothesline", -.6, 12.2, 0, .8], ["bench", -2.4, 8.2, 20], ["handcart", -11.6, 1.8, 70, .8],
        ["co_thanh", -3.1, -5.0, 0], ["co_thanh", 5.2, -4.9, 0], ["co_thanh", 10.9, 6.8, 0], ["co_thanh", -10.9, 6.7, 0], ["co_thanh", 1.4, -.9, 0], ["co_thanh", -3.6, 5.4, 0],
        ["cot_den_da", -3.8, -.2, 0], ["cot_den_da", 2.0, 3.6, 0], ["cot_den_da", -7.9, 8.1, 0], ["cot_den_da", 9.2, 4.6, 0]],
        [[[-19.5, -13.6, 1.5], [-13.0, -7.1, 1.5], [-6.0, -4.4, 1.5], [0, -3.0, 1.7], [6.0, -3.6, 1.5], [13.0, -7.1, 1.5], [19.5, -13.6, 1.5]], [[-6.0, -4.4, 1.0], [-9.5, -1.6, 1.0], [-9.4, 4.4, 1.1], [-9.2, 8.6, 1.0]], [[-9.4, 5.2, 1.0], [-5.8, 6.8, 1.0], [0.2, 6.8, 1.3], [3.0, 8.4, 1.0], [8.6, 8.4, 1.1], [11.2, 8.8, 1.0]], [[-1.2, -3.0, 1.0], [-3.4, 1.4, 1.0], [-1.6, 4.4, 1.0], [0.2, 6.8, 1.2]], [[5.8, 2.6, 1.9], [7.6, 2.8, 1.9]], [[2.8, -3.2, 1.0], [2.9, -.6, 1.0], [3.0, 3.0, .9]], [[8.4, 3.0, 1.0], [11.4, 4.4, 1.0], [11.9, 2.6, .9]], [[6.0, -3.6, 1.0], [9.8, -1.2, 1.0], [11.4, -.6, .9]], [[1.0, -4.4, 1.4], [1.0, -3.0, 1.4]]],
        [("tiem_vu_khi_go", "vu_khi", 1.2), ("tiem_giap_go", "giap", -1.2), ("tiem_quang_go", "quang", -1.2), ("tiem_trang_suc_go", "trang_suc", -1.2), ("tiem_duoc_go", "duoc", 1.2), ("tiem_luong_go", "luong", 1.2), ("tiem_tap_hoa_go", "tap_hoa", 1.2)],
        [["ren", 6.4, 9.6, -20, "work"], ["thuoc", -7.5, 9.7, 30, "work"], ["chu_thanh", -.6, -4.6, 0, ""], ["gac", 6.4, 1.6, 180, ""], ["khach_1", -2.4, 9.9, 80, ""]],
        [NW, NE], [-19.2, -13.4, 38.4, 27.0], 8.0, ["may", "gio", "quang"], "Hai lớp tường và một rừng cờ trắng. Không ai nhớ cờ treo để xin hàng hay để gọi người lạc quay về, nên người ta cứ treo.",
        {"paved": .8, "trod": ["66635a", "928d80"], "green": .3, "flower": .1, "rubble": .35}, trees(["oak", "autumn_tree", "rocks"], lambda i: (north(i)[0], north(i)[1] - 4.2), 14, 2) + trees(["autumn_tree", "rocks", "oak"], flank, 12, 5), (0, 8, 6), flat=[[0, -2, 64, 46, .06]], loot=[["vp-dong_vang", 11.4, 11.8, 0], ["vp-thuoc_lon", -11.6, 12.2, 0]]))

    # ---------------------------------------------------------------- after map 90: the white city, where the road ends at the water
    quay = side((-W, S), (-.6, S), 180, "tuong_thap", ends=.9) + side((.6, S), (W, S), 180, "tuong_thap", ends=.9) + [["tru_thap", x, S, 0] for x in (-1.75, 1.75)]
    out.append(City("thanh-3", "Thành Bạc Cuối Đường", 3903, 10, ring_wall(False) + quay, [
        ["tiem_trang_suc_da", -6.0, -9.8, 0], ["thap_chuong", 0, -9.2, 0, 1.1], ["dinh_thu", 6.0, -8.3, 0, .95], ["forge", -9.7, -8.2, 25, .9], ["anvil", -8.6, -6.8, 30],
        ["tiem_vu_khi_da", -15.2, -1.2, 70], ["tiem_giap_da", -15.3, 4.1, 78], ["tiem_quang_da", -15.2, 9.4, 84], ["tiem_duoc_da", 15.2, -1.2, -70], ["tiem_luong_da", 15.3, 4.1, -78], ["tiem_tap_hoa_da", 15.2, 9.4, -84],
        ["dai_phun", 0, 1.6, 0], ["tuong_dai", 0, 8.5, 0, .9], ["bao_cong", -6.3, .1, 14], ["cauldron", 8.9, 8.9, -35], ["crates", 10.6, 11.6, -30, .8], ["vong_gac", -11.3, -3.1, 30], ["vong_gac", 11.9, -2.9, -30, .9], ["gia_vu_khi", -11.9, 1.8, 72],
        ["apple_tree", -6.4, 6.4, 0, .9], ["apple_tree", 5.4, .6, 0, .9], ["apple_tree", -8.2, 11.2, 0, .9], ["apple_tree", -4.6, 11.2, 0, .85], ["apple_tree", 4.6, 11.2, 0, .9], ["apple_tree", 6.6, 9.8, 0, .85], ["silver_tree", 5.8, 5.6, 0, .9],
        ["bench", -4.3, 1.9, 100], ["bench", 4.3, 1.9, -100], ["co_thanh", -2.8, -6.6, 0], ["co_thanh", 1.3, -6.2, 0], ["co_thanh", -3.2, 11.7, 0],
        ["cot_den_da", -2.4, 12.4, 0], ["cot_den_da", 2.4, 12.4, 0], ["cot_den_da", -4.0, -2.2, 0], ["cot_den_da", 4.0, -2.0, 0], ["cot_den_da", -11.9, 6.8, 0], ["cot_den_da", 11.9, 6.8, 0], ["barrels", 8.6, 12.4, 0, .8], ["handcart", 7.2, .6, -60, .85],
        ["boat", -4.4, 17.4, 80], ["boat", 3.4, 18.6, 100], ["ship", 11.4, 20.0, 170, .8]],
        [[[-19.5, -13.6, 1.5], [-13.0, -7.1, 1.5], [-6.0, -4.4, 1.5], [0, -4.0, 1.7], [6.4, -3.0, 1.5], [9.8, -3.8, 1.5], [13.0, -7.1, 1.5], [19.5, -13.6, 1.5]], [[0, -4.0, 1.5], [-2.6, -1.4, 1.0], [-3.0, 3.6, .9], [0, 5.6, 1.6], [3.0, 3.6, .9], [2.6, -1.4, 1.0], [0, -4.0, 1.5]], [[0, 5.6, 1.4], [-1.9, 6.6, 1.0], [-2.2, 8.5, 1.0], [-2.0, 10.4, 1.0], [0, 11.6, 1.5], [2.0, 10.4, 1.0], [2.3, 8.7, 1.0], [1.9, 6.6, 1.0], [0, 5.6, 1.4]], [[0, 11.6, 1.5], [0, 14.4, 1.5]], [[-6.0, -4.4, 1.0], [-9.2, -1.4, 1.1], [-9.2, 3.0, 1.1], [-9.4, 8.6, 1.0]], [[-9.2, 3.0, 1.0], [-6.0, 3.6, 1.0], [-3.0, 3.9, 1.0]], [[6.0, -3.6, 1.0], [9.2, -1.4, 1.1], [9.0, 3.0, 1.1], [9.0, 5.8, 1.0], [11.4, 8.6, 1.0]], [[9.0, 3.0, 1.0], [6.0, 3.4, 1.0], [3.0, 3.9, 1.0]]],
        [("tiem_vu_khi_da", "vu_khi", 1.2), ("tiem_giap_da", "giap", 1.2), ("tiem_quang_da", "quang", 1.2), ("tiem_duoc_da", "duoc", -1.2), ("tiem_luong_da", "luong", -1.2), ("tiem_tap_hoa_da", "tap_hoa", -1.2), ("tiem_trang_suc_da", "trang_suc", 1.2)],
        [["ren", -9.6, -6.3, 30, "work"], ["thuoc", 9.6, 7.9, -30, "work"], ["chu_thanh", 4.4, -4.3, 0, ""], ["gac", 1.4, 12.2, -20, ""], ["khach_1", -5.5, 1.3, -160, ""]],
        [NW, NE], [-19.2, -13.4, 38.4, 33.6], 6.4, ["suong", "quang", "tuyet"], "Đá trắng, mái bạc, vườn táo trong tường thành. Chuông treo trên tháp mà quả lắc bọc vải, và ai cũng nói khẽ như có người đang ngủ.",
        {"paved": 1.0, "trod": ["a3a9ad", "d3d8db"], "green": .9, "flower": .7, "snow": 0.0}, trees(["silver_tree", "pine", "rocks"], north, 14, 4) + trees(["silver_tree", "pine"], lambda i: (flank(i)[0], flank(i)[1] - 3.0), 10, 6), (0, 0, 5), bridges=[[0, 13.2, 0, 20.2, 1.3]], flat=[[0, -5.6, 64, 39.2, .06]], loot=[["vp-dong_vang", 7.8, 12.0, 0], ["vp-thuoc_xanh", -10.6, 12.0, 0]], more={"water_south": 14.6}))
    return out


if __name__ == "__main__":
    v = sys.argv[1:]; to = Path(v[v.index("--ra") + 1]) if "--ra" in v else None; have = feet()
    for m in ALL():
        p = m.make(); print(f"{m.key} {m.name}: {m.size[0]:.0f} x {m.size[1]:.0f} m, {m.area:.0f} m2 to walk on, {len(p['things'])} things, {len(p['folk'])} people" + "".join(f"\n   {q}" for q in m.lost))
        if "--tam" in v:
            for q in p["things"] + p["border"]: q[0] = q[0] if q[0] in have else next(STAND_IN[k] for k in STAND_IN if q[0].startswith(k))
            for q in p["folk"]: q[0] = {"ren": "tho_ren", "gac": "edric"}.get(q[0][6:], f"dan_{len(q[0]) % 3}")
        if to: (to / f"{m.key}.json").write_text(json.dumps(p, ensure_ascii=False), encoding="utf8", newline="\n")
