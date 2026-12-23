"""The frames: where water, roads, rocks and open ground lie, before anything is set out. 14 kinds, each drawn anew for every map
(seed) and mirrored for half of them. A frame also names its zones: the open places, largest first, with what lies beside them."""
import math, random
W, TOP, LOW = 19.2, -12.4, 13.2


def seg(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1))); return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz)
def line(p, l): return min(seg(p, a, b) - (a[2] + b[2]) / 2 for a, b in zip(l, l[1:]))
def curve(pts, n=3):   # a soft line through the points (Catmull-Rom)
    out = []; q = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(q) - 2):
        for k in range(n):
            t = k / n; out.append([round(.5 * (2 * q[i][j] + (q[i + 1][j] - q[i - 1][j]) * t + (2 * q[i - 1][j] - 5 * q[i][j] + 4 * q[i + 1][j] - q[i + 2][j]) * t * t + (3 * q[i][j] - q[i - 1][j] - 3 * q[i + 1][j] + q[i + 2][j]) * t ** 3), 2) for j in range(3)])
    return out + [[round(v, 2) for v in pts[-1]]]


class Frame:
    def __init__(s, seed): s.g = random.Random(seed * 7919); s.streams, s.roads, s.bridges, s.ponds, s.mounds, s.arena, s.north, s.south, s.cliff = [], [], [], [], [], None, None, None, None; s.start = s.exit = None
    def u(s, a, b): return s.g.uniform(a, b)
    def main(s, zs, xs=None):   # the main road from the left edge to the right edge through these heights
        xs = xs or [-24 + 48 * i / (len(zs) - 1) for i in range(len(zs))]; s.roads.insert(0, curve([[x, z, 1.35] for x, z in zip(xs, zs)])); s.start, s.exit = [-16.8, s.z(-16.8)], [18.4, s.z(18.4)]
    def z(s, x, road=0):
        r = s.roads[road]
        for a, b in zip(r, r[1:]):
            if min(a[0], b[0]) <= x <= max(a[0], b[0]) and a[0] != b[0]: return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
        return r[-1][1]
    def stream(s, x, zb, lean_n=0, lean_s=0, w=1.4):   # north to south, straight where the road crosses it at height zb
        t = s.north if s.north is not None else -14; s.streams.append([[x + lean_n, t - 3, w + .3], [x + lean_n * .8, t + 2, w + .15], [x, zb - 4.4, w], [x, zb + 4.6, w], [x + lean_s * .7, zb + 7.6, w + .1], [x + lean_s, 17, w + .3]]); s.bridges.append([x - 3, zb, x + 3, zb, 1.1])


def suoi_doc(f):
    f.north = -8.6 if f.g.random() < .4 else None; x = f.u(-6, 6); z = f.u(-1, 1.6); z2 = f.u(-1.5, 3); f.main([z, z, z, z, (z + z2) / 2, z2, z2], [-24, x - 7, x - 3.4, x + 3.4, x + 6.5, max(x + 10, 13), 24]); f.stream(x, z, f.u(-4, 4), f.u(-4, 4))
def ho_bac(f):
    f.north = -7.2; x = f.u(2, 9) * f.g.choice([-1, 1]); z = f.u(.8, 2); f.main([z + f.u(-.4, 1.6), z, z, z, z + f.u(0, 1.5), z + f.u(-.5, 2)], [-24, min(-13, x - 6.5), x - 3.4, x + 3.4, max(13, x + 7), 24]); f.stream(x, z, 0, f.u(-5, 5))
def khong_nuoc(f):
    a = f.u(2.6, 4.2) * f.g.choice([-1, 1]); f.main([a * .3, a, a * .4, -a * .8, -a, -a * .2], [-24, -12, -3, 6, 13, 24]); f.ponds.append([-9, (-1 if a > 0 else 1) * 5.2 + .8, 2.6, 1.6, "deep"]); f.ponds.append([10.5, (1 if a > 0 else -1) * 5.0 + .8, 2.4, 1.5, "shallow"])
def suoi_cheo(f):
    x = f.u(-3, 3); z = f.u(-.8, 1.2); f.main([f.u(1, 4), z + 1, z, z, z - 1, f.u(-4, 0)], [-24, -11, x - 3.4, x + 3.4, 12, 24]); k = f.g.choice([-1, 1]); f.stream(x, z, 9 * k, -10 * k, 1.42)
def suoi_ngang(f):
    z = f.u(-3.4, -2); zs = f.u(4.2, 5.2); x = f.u(-6, 6); f.main([z, z + .8, z - .8, z, z + 1, z], [-24, -13, -4, 4, 12, 24]); f.streams.append([[-26, zs + 1, 1.4], [x - 7, zs + .6, 1.25], [x - 3.5, zs, 1.42], [x + 3.5, zs, 1.42], [x + 8, zs + .8, 1.3], [26, zs + f.u(-1, 3), 1.5]])
    f.roads.append([[x, f.z(x), 1.1], [x, zs - 3, 1.05], [x, zs + 3, 1.05], [x + f.u(-4, 4), 11, 1.0]]); f.bridges.append([x, zs - 3, x, zs + 3, 1.05])
def hai_suoi(f):
    a, b = f.u(-10, -7), f.u(6.5, 9.5); z = f.u(-.8, 1.6); f.main([z, z, z, z, z + f.u(-.5, .5), z, z, z + f.u(-2, 2)], [-24, a - 3.4, a, a + 3.4, (a + b) / 2, b - 3.4, b + 3.4, 24]); f.stream(a, z, f.u(-3, 2), f.u(-3, 2), 1.38); f.stream(b, z, f.u(-2, 3), f.u(-2, 3), 1.38)
def nga_ba(f):
    z = f.u(-1, 2); x = f.u(-5, 5); f.main([z + f.u(-3, 3), z + .6, z, z - .6, z + f.u(-3, 3)], [-24, -12, x, 12, 24]); f.roads.append(curve([[x, z, 1.15], [x + f.u(-2, 2), -5, 1.1], [x + f.u(-3, 3), -11, 1.0]])); f.roads.append(curve([[x, z, 1.15], [x + f.u(-3, 3), 6, 1.1], [x + f.u(-5, 5), 11.6, 1.0]])); f.ponds.append([x + 9 * f.g.choice([-1, 1]), 8, 2.6, 1.5, f.g.choice(["deep", "shallow"])])
def ho_nam(f):
    f.south = 10.6; z = f.u(1, 3); f.main([z, z + 2.4, z + 3.2, z + 1, z - 2, z - 1], [-24, -13, -3, 5, 12, 24]); f.roads.append(curve([[f.u(-4, 0), z + 3, 1.0], [f.u(-7, -2), -3, 1.0], [f.u(-8, 2), -10, .95]]))
def vach_da(f):
    f.cliff = -8.8; z = f.u(-1.4, .6); f.main([z + 3, z + 1.6, z - 1.6, z + .6, z + 3.4, z + 2], [-24, -12, -4, 4, 12, 24])
    for x, w in ((f.u(-14, -9), 2.6), (f.u(3, 7), 2.2), (f.u(-4, 0), 1.7)): f.mounds.append([x, f.z(x) + 5.4 + w * .6, w, w * .72, 1.7])
def hem_nui(f):
    f.cliff = -9.6; a = f.u(2.4, 3.4) * f.g.choice([-1, 1]); f.main([a * .4, a * .9, 0, -a, -a * .3, a * .4], [-24, -13, -5, 4, 12, 24])
    for x in (-14.5, -6.5, 1.5, 9, 15.5): d = f.u(3.7, 4.6); f.mounds.append([x + f.u(-1, 1), f.z(x) - d - 1.4, f.u(1.7, 2.6), 1.7, f.u(1.8, 2.8)]) if f.z(x) - d > -8 else None; f.mounds.append([x + 3 + f.u(-1, 1), f.z(x + 3) + d + 3, f.u(1.8, 2.7), 1.6, 1.5])
def dao_giua(f):
    r, cz = f.u(3.6, 4.6), .6; f.ponds.append([0, cz, r + .6, r * .72, "deep"]); f.main([.6, .6, cz - r * .55, cz - r * .72 - 3.0, cz - r * .55, .6, .6], [-24, -11.5, -7.2, 0, 7.2, 11.5, 24]); f.roads.append(curve([[-10.5, .8, 1.1], [-6.4, cz + r * .72 + 1.4, 1.05], [0, cz + r * .72 + 3.0, 1.05], [6.4, cz + r * .72 + 1.4, 1.05], [10.5, .8, 1.1]]))
def bac_thang(f):
    k = f.g.choice([-1, 1]); f.main([6.4 * k + .5, 6.2 * k + .5, 1.8 * k + .5, 1.2 * k + .5, -4.4 * k + .5, -5 * k + .5], [-24, -11, -6, 5, 10, 24]); f.mounds.append([-7 - f.u(0, 3), -6.4 if k > 0 else 8.6, 2.8, 1.8, 2.0]); f.mounds.append([8 + f.u(0, 3), 8.8 if k > 0 else -6.6, 2.7, 1.7, 1.7]); f.ponds.append([f.u(-2, 2), (8.6 if k < 0 else 9) if k < 0 else -5.6, 2.5, 1.4, "shallow"])
def quang_truong(f):
    f.arena = [0, .6, 4.6]; f.main([f.u(-1, 3), .6, .6, .6, f.u(-2, 2)], [-24, -10, 0, 10, 24]); f.roads += [curve([[0, .6, 1.1], [f.u(-1, 1), -5.5, 1.1], [f.u(-3, 3), -11, 1.0]]), curve([[0, .6, 1.1], [f.u(-1, 1), 6.5, 1.1], [f.u(-3, 3), 11.6, 1.0]])]
def san_trum(f):
    f.arena = [2.5, .4, 7.4]; f.cliff = -10.6; f.main([1.2, .8, .4, .4, .4], [-24, -11, -3, 8, 24])
    for x, z in ((-7.6, -6.4), (12.8, -6.4), (-7.2, 9.2), (12.6, 9.4)): f.mounds.append([x, z, f.u(1.5, 2.1), f.u(1.2, 1.6), f.u(1.4, 2.2)])
def san_dao(f):
    R = 8.1; cx, cz = 1.5, .4; ring = [[cx + R * math.cos(i * math.pi / 14), cz + R * .98 * math.sin(i * math.pi / 14), 1.4] for i in range(29)]; f.streams.append([[round(v, 2) for v in q] for q in ring]); f.arena = [cx, cz, 5.4]; f.main([1.4, .4, .4, .4, .4], [-24, cx - R - 3.4, cx, cx + R + 3.4, 24]); f.bridges += [[cx - R - 3, cz, cx - R + 3, cz, 1.2], [cx + R - 3, cz, cx + R + 3, cz, 1.2]]
FRAMES = {k.__name__: k for k in (suoi_doc, ho_bac, khong_nuoc, suoi_cheo, suoi_ngang, hai_suoi, nga_ba, ho_nam, vach_da, hem_nui, dao_giua, bac_thang, quang_truong, san_trum, san_dao)}


def make(kind, seed, lava=False):
    f = Frame(seed); FRAMES[kind](f)
    if f.g.random() < .5:   # mirrored; the hero still starts at the left
        m = lambda l: [[-q[0]] + list(q[1:]) for q in l]; f.streams = [m(l) for l in f.streams]; f.roads = [m(l) for l in f.roads]; f.ponds, f.mounds = m(f.ponds), m(f.mounds); f.bridges = [[-b[2], b[3], -b[0], b[1], b[4]] for b in f.bridges]; f.arena = f.arena and [-f.arena[0]] + f.arena[1:]; f.roads[0].reverse()
    f.start, f.exit = [-16.8, round(f.z(-16.8), 2)], [18.4, round(f.z(18.4), 2)]
    if f.arena: f.roads.append([[f.arena[0] - .1, f.arena[1], f.arena[2]], [f.arena[0] + .1, f.arena[1], f.arena[2]]])
    f.top = f.north if f.north is not None else (f.cliff + 1.2 if f.cliff is not None else TOP); f.low = f.south if f.south is not None else LOW; zones(f); return f


def room(f, x, z):   # how far it is from here to the next thing one must keep clear of
    p = (x, z); d = [W - abs(x), z - f.top - .6, f.low - z - .4] + [line(p, l) - .15 for l in f.roads] + [line(p, l) - .9 for l in f.streams]
    d += [(math.hypot((x - q[0]) / q[2], (z - q[1]) / q[3]) - 1.15) * min(q[2], q[3]) for q in f.ponds + f.mounds]; return min(d)


def zones(f):
    c = [(room(f, x * .5, z * .5), x * .5, z * .5) for x in range(-38, 39) for z in range(-25, 27)]; c = sorted((q for q in c if q[0] > .95), reverse=True); f.zones = []
    for r, x, z in c:
        if len(f.zones) < 14 and all(math.hypot(x - q["x"], z - q["z"]) > 1.0 + .75 * (min(r, 3.6) + min(q["r"], 3.6)) for q in f.zones): f.zones.append({"x": x, "z": z, "r": round(r, 1)})
    f.zones.sort(key=lambda q: q["x"])
    for i, q in enumerate(f.zones):
        x, z = q["x"], q["z"]; near = [w for w, ok in (("near the start", x < -11), ("near the exit", x > 12), ("beside the stream", f.streams and min(line((x, z), l) for l in f.streams) < 3.4), ("by the lake shore", (f.north is not None and z - f.north < 4.2) or (f.south is not None and f.south - z < 4)), ("at the foot of the cliff", f.cliff is not None and z - f.top < 3.8), ("by a pond", any(math.hypot(x - p[0], z - p[1]) < 5.2 for p in f.ponds)), ("among rocks", any(math.hypot(x - p[0], z - p[1]) < 4.8 for p in f.mounds)), ("at the edge of the open ground", f.arena and math.hypot(x - f.arena[0], z - f.arena[1]) < f.arena[2] + 4)) if ok]
        q["id"] = f"Z{i + 1}"; q["behind"] = z < f.z(x); q["size"] = "large" if q["r"] > 3.1 else "medium" if q["r"] > 1.9 else "small"; q["text"] = f'{q["id"]}: {"left" if x < -6.5 else "right" if x > 6.5 else "middle"}, {"behind (north of) the road" if q["behind"] else "in front (south) of the road"}, {q["size"]}' + (", " + ", ".join(near) if near else "")
