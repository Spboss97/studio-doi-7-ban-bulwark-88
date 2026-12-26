"""Crowspire: the graveyard and the cathedral fortress north of Amber Vale, seat of the Crow Knight. Out of the owner's four pictures. This file holds the plan, the land and what is built of stone; rong.py lays it into the great map.
Land z in metres; the castle is planned about the middle of its arena, CC: u = x - CC[0] (east), v = y - CC[1] (north). A line of wall has its outer side on the right hand of who walks it."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
import rung as r
import khoi
from khoi import Body, BOX, unit, rot, fbm
from rung import smooth, mix, n2, curve, inside, dist, limb, put_rock, pole, at, WOOD
CC = np.array([0., 292.]); LOWER, MID, LAND, ARENA, TERR, WEST, EAST, YARD = 14.2, 18.2, 20.9, 23.6, 25.6, 17., 15.4, 14.6; SEA = -5.
NL = curve([(-72, 138), (-104, 158), (-126, 190), (-134, 240), (-131, 300), (-116, 350), (-84, 392), (-40, 410), (0, 414), (40, 410), (86, 392), (118, 350), (133, 300), (136, 240), (126, 190), (104, 158), (72, 138)], close=True)
RING = np.array([(-18, -66), (-2, -66), (10, -64), (20, -58), (26, -48), (36, -46), (44, -44), (58, -41), (62, -26), (70, -14), (74, 4), (72, 28), (62, 52), (46, 70), (26, 84), (0, 90), (-26, 84), (-46, 70), (-60, 50), (-67, 28), (-66, 6), (-58, -8), (-46, -14), (-42, -24), (-42, -36), (-36, -46), (-32, -56)], float)
def poly_line(p, step=.25, close=True): p = np.vstack([p, p[:1]]) if close else np.asarray(p, float); return np.vstack([np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / step))) for a, b in zip(p[:-1], p[1:])])
EDGE = poly_line(RING + CC); PLAT = np.array([(-28, -6), (-19, -6), (-13, -17), (13, -17), (19, -6), (28, -6), (28, 25), (-28, 25)], float)
W1 = (np.array([-41.6, -30.]), np.array([-64., -31.])); W2 = (np.array([-66.4, 15.]), np.array([-90., 17.])); E1 = (np.array([53., -41.6]), np.array([63., -62.])); F1 = (np.array([-10., -65.5]), np.array([-10., -88.]))      # the bridges: at the castle, at the land beyond
GRAVE = np.array([2., 187.])
PASS = [(50, 91), (53, 100), (55, 111), (52, 122), (44, 132), (34, 141), (25, 150), (17, 159), (11, 168), (8, 175)]      # rong.py's way 16
NW = [curve(q) for q in (PASS, [(8, 172), (7, 178), (3, 186), (-3, 193), (-8, 199), (-10, 203.5)], [(-2, 191), (-14, 193), (-32, 196), (-52, 204), (-70, 218), (-79, 234), (-79, 248), (-73, 257), (-65, 261)], [(-79, 240), (-91, 256), (-97, 276), (-96, 294), (-91, 308.6)], [(3, 186), (16, 189), (36, 193), (55, 201), (67, 212), (68, 222), (64, 229.5)])]; PASSZ = [None]; NWZ = [None]; ENDS = {1: (14.6, 14.2), 2: (None, 17.4), 3: (None, 17.), 4: (None, 14.7)}
def loose(x, y): return 14.6 + 6 * n2(x, y, .022, 80) + 1.7 * n2(x, y, .11, 81)
def inland(x, y): d, _ = dist(NL, x, y); return np.where(inside(NL, x, y), d, -d)      # metres in from the northern coast
def shore_in(x, y): return inland(x, y) + 7 * n2(x, y, .04, 97) + 2 * n2(x, y, .15, 98)
def nways():
    if NWZ[0] is None:
        l = []
        for k, q in enumerate(NW):
            if not k: l.append(PASSZ[0] if PASSZ[0] is not None else np.linspace(7., 14.6, len(q))); continue
            z = gaussian_filter1d(loose(q[:, 0], q[:, 1]), 60, mode='nearest'); a, b = ENDS[k]; t = np.linspace(0, 1, len(q)); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]
            if k in (2, 4): a = l[1][dist(NW[1], at(q[0, 0]), at(q[0, 1]))[1][0]]
            if k == 3: a = l[2][dist(NW[2], at(q[0, 0]), at(q[0, 1]))[1][0]]
            z = z + (a - z[0]) * smooth(24, 0, s) + (b - z[-1]) * smooth(30, 3, s[-1] - s) if k > 1 else np.linspace(a, b, len(q)); l.append(z)
        NWZ[0] = l
    return NWZ[0]
def far_line(): return CC + (RING[None] * 0 + RING)[0:0] if 0 else np.stack([gaussian_filter1d(q, 24, mode='wrap') for q in _far().T], 1)
def _far():      # the gorge's other edge: the castle's outline pushed outwards, wider and narrower
    p = EDGE; d = unit(np.roll(p, -8, 0) - np.roll(p, 8, 0)); o = np.c_[d[:, 1], -d[:, 0]]; o = unit(np.stack([gaussian_filter1d(o[:, i], 26, mode='wrap') for i in (0, 1)], 1)); return p + o * (17.6 + 4 * n2(p[:, 0], p[:, 1], .035, 85) + 1.5 * n2(p[:, 0], p[:, 1], .12, 83))[:, None]
FAR = far_line()
def gorge(x, y): d, _ = dist(FAR, x, y); return np.where(inside(FAR, x, y), d, -d)      # metres in from its far edge
def gorge_wall(i):
    import vach as V
    from rung import lie
    import rung
    p = EDGE if i < 2 else FAR; n = len(p); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1))]; t = np.arange(0, u[-1] + .3, .22); q = np.stack([np.interp(t % u[-1], u, np.r_[p[:, k], p[0, k]]) for k in (0, 1)], 1); q = np.stack([gaussian_filter1d(q[:, k], 5, mode='wrap') for k in (0, 1)], 1); d = unit(np.gradient(q, axis=0)); o = np.c_[d[:, 1], -d[:, 0]]; m = len(q) // 2; s = slice(0, m + 1) if i % 2 == 0 else slice(m, None)
    if i < 2: u_, v_ = (q - CC).T; tp = np.minimum(tier(*(q - o * 1.2 - CC).T), 15.8) - .5; tp = gaussian_filter1d(tp, 8, mode='wrap'); return V.wall(q[s] - o[s] * .6, tp[s], np.full(m + 1 if i % 2 == 0 else len(q) - m, -5.), None, near=1.2, bold=.75)
    q, o = q[::-1], -o[::-1]; o = -o; o = np.c_[np.gradient(q, axis=0)[:, 1], -np.gradient(q, axis=0)[:, 0]]; o = unit(o); tp = gaussian_filter1d(np.max([rung.lie(*(q - o * w).T) for w in (1.4, 2.2)], 0), 3, mode='wrap'); s = slice(0, m + 1) if i % 2 == 0 else slice(m, None); return V.wall(q[s], tp[s] + .1, np.full(len(q[s]), -5.), None, near=1.2, bold=.7)
def tier(u, v):      # how high the courts lie
    z = np.where(u < 0, WEST, EAST); a = (v > -42) & (v < -14) & (u < 36) & ~((u > 28) & (v > -16 - (u - 28))); z = np.where(a | ((u >= 28) & (u < 36) & (v < -24)), MID, z); z = np.where((v <= -42) & (u < 28), LOWER, z); z = np.where((u >= 36) & (v < -25), YARD, z)
    z = np.where((np.abs(u) > 19) & (np.abs(u) < 28) & (v > -22) & (v < -5), LAND, z); rad = np.hypot(u, v); up = inside(PLAT, u, v); bowl = np.where((rad < 20.2) & ((v > -4) | (rad < 15.5) | (np.abs(u) < 14)), ARENA, TERR); bowl = np.where((v < -6) & (np.abs(u) < 19), ARENA, bowl); return np.where(up, bowl, z)
def landing(x, y, h):      # the land at the far end of each bridge: level with its deck where it stops, and well under its beams before that
    for (a, c), z0, z1 in ((F1, LOWER, LOWER), (W1, MID, MID - .8), (W2, WEST, WEST), (E1, YARD, YARD + .1)):
        d = c - a; L = np.linalg.norm(d); d = d / L; px, py = x - CC[0] - a[0], y - CC[1] - a[1]; t = px * d[0] + py * d[1]; s = np.abs(py * d[0] - px * d[1]); k = smooth(8.5, 3.4, s) * smooth(L * .5, L * .6, t) * smooth(L + 9, L + 2.5, t); h = mix(h, z0 + (z1 - z0) * np.clip(t / L, 0, 1) + mix(-.95, -.04, smooth(L - 1., L - .1, t)), k)
    return h
def ground(x, y):
    """the northern land -> height, distance to a road, distance outside the castle's edge, metres in from the coast"""
    dn = shore_in(x, y); u, v = x - CC[0], y - CC[1]; q = [dist(l, x, y) for l in NW]; D = np.stack([k[0] for k in q]); dr = D.min(0); near = 1 / (D + .35) ** 3; Z = sum(m * w[k[1]] for m, w, k in zip(near, nways(), q)) / near.sum(0); rad = np.hypot(x, y)
    h = loose(x, y); g = np.exp(-(((x - GRAVE[0]) / 27) ** 6 + ((y - GRAVE[1]) / 14.5) ** 6)); h = mix(h, 14.7 + 1.1 * n2(x, y, .09, 82) + .03 * (GRAVE[1] - y) * 1., g); h = h + smooth(34, 10, dn) * (8 + 22 * n2(x, y, .045, 73)) * smooth(160, 185, y) + 13 * np.exp(-(np.hypot(x + 106, y - 214) / 17) ** 2) + 12 * np.exp(-(np.hypot(x - 106, y - 236) / 19) ** 2)
    h = mix(Z, h, smooth(2.2, 8.5, dr)); fine = n2(x, y, .62, 5) * .3 + n2(x, y, 2.3, 9) * .07; h = h + fine * (1 - .7 * np.exp(-(dr / 1.9) ** 4))
    de, _ = dist(EDGE, x, y); de = np.where(inside(RING + CC, x, y), -de, de); wob = 2.6 * n2(x, y, .16, 83) + 1.2 * n2(x, y, .5, 84); gw = 15.5 + 8 * n2(x, y, .035, 85) + wob; floor = -1.5 + 5 * n2(x, y, .06, 86) + 1.2 * n2(x, y, .4, 87); t = tier(u, v)
    h = landing(x, y, h); far_ = gorge(x, y); deep = np.where(de > 9, mix(h, floor, smooth(0., 1., far_)), floor); lip = np.minimum(t, 15.6) - .9 - .5 * np.maximum(de, 0) + wob * .3; h = np.where(de > 0, mix(lip, deep, smooth(.2, 1.1, de)), t - .36 + n2(x, y, 1.2, 88) * .1)
    h = np.where((de > 0) & (de < 9) & (de >= 1.1), floor, h); bank = smooth(157, 168, rad); h = mix(h, mix(mix(-14., h, smooth(-1., 0., dn)), h, 0) - 5 * smooth(-3, -16, dn), bank); return h, dr, de, dn
def layers(x, y, h, dr, de, dn, steep, Z):      # the stuffs of the ground there
    f = lambda s, o: n2(x, y, s, o); path = smooth(2.3, 1., dr + f(.7, 40) * 1.7); path = np.maximum(path, np.exp(-(((x - GRAVE[0]) / 25) ** 6 + ((y - GRAVE[1]) / 13) ** 6)) * smooth(.02, .2, f(.3, 45)) * .7); path = np.maximum(path, (de < 0) * .55); grav = np.maximum(smooth(.9, 1.7, steep), smooth(.02, .22, f(.13, 46)) * .8); grav = np.maximum(grav, (de < 16) * (h < 9) * .9); W = {}; rest = np.ones_like(h)
    for n, q in (('Sand', 0 * h), ('Path', path), ('Gravel', grav), ('Moss', 0 * h), ('Leaf', smooth(205, 168, y) * smooth(-.05, .15, f(.3, 44)) * .6)): W[n] = np.clip(q, 0, 1) * rest; rest = rest - W[n]
    W['Earth'] = rest; k = smooth(1.5, 1.9, steep); W = {n: q * (1 - k) for n, q in W.items()}; W['Sand'] = W['Sand'] + k; return W

# ---- the stones ----
def _cham():
    c = np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], float); id_ = {tuple(q): i for i, q in enumerate(c)}; s = np.repeat(c, 3, 0); ax = np.tile(np.arange(3), 8); no = np.zeros((24, 3)); no[np.arange(24), ax] = s[np.arange(24), ax]; P = s * (1 - .2 * (np.eye(3)[ax] == 0)); F = []
    def tri(*q): q = list(q); n = np.cross(P[q[1]] - P[q[0]], P[q[2]] - P[q[0]]); F.append(q if n @ P[q].mean(0) > 0 else q[::-1])
    for a in range(3):
        b, d = (a + 1) % 3, (a + 2) % 3
        for sg in (-1, 1):
            def w(i, j): p = [0, 0, 0]; p[a], p[b], p[d] = sg, i, j; return id_[tuple(map(float, p))] * 3 + a
            tri(w(-1, -1), w(1, -1), w(1, 1)); tri(w(-1, -1), w(1, 1), w(-1, 1))
        for i in (-1, 1):
            for j in (-1, 1): e = []; [e.append(id_[tuple(float(v) for v in np.eye(3)[a] * t + np.eye(3)[b] * i + np.eye(3)[d] * j)] * 3) for t in (-1, 1)]; tri(e[0] + b, e[1] + b, e[1] + d); tri(e[0] + b, e[1] + d, e[0] + d)
    for i in range(8): tri(i * 3, i * 3 + 1, i * 3 + 2)
    return s, no, np.array(F), np.repeat(np.arange(8), 3)
SGN, NOR, CF, COR = _cham()
def lay(b, P, H, M=None, col=.42, e=.028, wob=.02, stuff='gothic', vary=.16, tone=(1.03, 1., .95)):
    """cut stones with a soft edge: middles, half sizes, turns"""
    P = np.atleast_2d(np.asarray(P, float)); n = len(P)
    if not n: return b
    H = np.broadcast_to(np.asarray(H, float), (n, 3)); M = np.broadcast_to(np.eye(3) if M is None else M, (n, 3, 3)); R = khoi.R; ee = np.minimum(e, H.min(1) * .45)[:, None, None]; V = SGN[None] * (H[:, None] - ee * (NOR[None] == 0)) + ((R.rand(n, 8, 3) - .5) * wob)[:, COR]; W = np.einsum('nij,nkj->nki', M, V) + P[:, None]; Q = np.einsum('nij,kj->nki', M, NOR); F = (CF[None] + (np.arange(n) * 24)[:, None, None]).reshape(-1, 3)
    c = np.broadcast_to(np.asarray(col, float).reshape(-1, 1) if np.ndim(col) < 2 else col, (n, 3 if np.ndim(col) == 2 else 1)) * R.uniform(1 - vary, 1 + vary, (n, 1)) * np.asarray(tone); W = W.reshape(-1, 3); b.add(stuff, W, Q.reshape(-1, 3), F, np.repeat(np.clip(c, 0, 1), 24, 0), W[:, :2] * .5); return b
def fill(s0, s1, rs, lo, hi):      # stones side by side from s0 to s1 -> middles, half lengths
    if s1 - s0 < .06: return np.zeros(0), np.zeros(0)
    l = rs.uniform(lo, hi, max(1, int(np.ceil((s1 - s0) / ((lo + hi) / 2))))); l *= (s1 - s0) / l.sum(); e = s0 + np.r_[0, np.cumsum(l)]; return (e[1:] + e[:-1]) / 2, l / 2
def arch(hw, spring, z, k=1.7):      # half width of a pointed opening at a height
    R0 = hw * k; return np.where(z <= spring, hw, np.sqrt(np.maximum(R0 ** 2 - (np.maximum(z, spring) - spring) ** 2, 0)) - (R0 - hw))
def crown(hw, k=1.7): R0 = hw * k; return np.sqrt(R0 ** 2 - (R0 - hw) ** 2)
def panel(L, z0, z1, holes=(), span=None, seed=0, bh=.44, bl=(.62, 1.15), th=.3, col=.42, y=0., rough=.03, b=None, s0=0.):
    """a face of coursed stone along +x, its outer side at y towards -y. holes: (middle, half width, sill, spring); span(z) -> (from, to)"""
    b = b or Body(); rs = np.random.RandomState(seed + 77); n = max(1, int(round((z1 - z0) / bh))); h = (z1 - z0) / n; P, H = [], []
    for k in range(n):
        z = z0 + (k + .5) * h; a, e = span(z) if span else (s0, L); cuts = [(a, e)]
        for c, hw, zb, zs in holes:
            if zb < z < zs + crown(hw): w = float(arch(hw, zs, z)); cuts = [q for i, j in cuts for q in (((i, c - w), (c + w, j)) if i < c < j else ((i, j),))]
        for i, j in cuts: m, l = fill(i, j, rs, *bl); P += [(x, 0, z) for x in m]; H += [(q * .988, th, h / 2 * .975) for q in l]
    if P: P = np.array(P); P[:, 1] = y + th + rs.normal(size=len(P)) * rough * .5; lay(b, P, H, col=col)
    return b
def beam(b, a, c, w, h, stuff='gothic', col=.44, up=(0, 0, 1), **k):
    a, c = np.atleast_2d(np.asarray(a, float)), np.atleast_2d(np.asarray(c, float)); x = c - a; l = np.linalg.norm(x, axis=1); x = unit(x); u = np.broadcast_to(np.asarray(up, float), x.shape); y = np.cross(u, x); y = np.where(np.linalg.norm(y, axis=1, keepdims=True) < 1e-3, np.cross(np.broadcast_to([0., 1, 0], x.shape), x), y); y = unit(y); z = np.cross(x, y); return lay(b, (a + c) / 2, np.stack([l / 2, np.full(len(l), w / 2), np.full(len(l), h / 2)], 1), np.stack([x, y, z], -1), col, stuff=stuff, **k)
def bow(hw, spring, n=9, k=1.7, grow=0.):      # the line of a pointed arch, left foot to right foot
    R0 = hw * k; top = np.arccos((R0 - hw) / R0); t = np.linspace(0, top, n); R1 = R0 + grow; x = -hw + R0 - R1 * np.cos(t); z = spring + R1 * np.sin(t); x = np.minimum(x, 0); return np.r_[np.c_[x, z], np.c_[-x[::-1], z[::-1]][1:]]
def window(b, c, hw, sill, spring, y=0., lights=2, deep=.42, glass='glass', bar=.09, seed=0):
    """stained glass behind stone bars, a moulded frame about it"""
    k = bow(hw, spring, 9); q = np.vstack([[(-hw, sill)], k, [(hw, sill)]]); V = np.c_[q[:, 0] + c, np.full(len(q), y + deep), q[:, 1]]; m = np.array([[c, y + deep, spring]]); F = np.array([[len(q), i, (i + 1) % len(q)] for i in range(len(q))]); V = np.vstack([V, m]); n = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]); F = F if n[1] < 0 else F[:, ::-1]
    lw = 2 * hw / max(lights, 1); hh = spring + float(crown(hw)) - sill; UV = np.c_[(V[:, 0] - c + hw) / lw, (sill - V[:, 2]) / hh * max(1, round(hh / lw / 3)) + seed * .37 % 1 * 0]
    b.add(glass, V, np.tile([0, -1., 0], (len(V), 1)), F, (.8, .8, .8), UV); glass == 'glass' and b.add('daylight', V + [0, .03, 0], np.tile([0, 1., 0], (len(V), 1)), F[:, ::-1], (.8, .8, .8), UV * [-1, 1])
    p = lambda l, dy: np.c_[l[:, 0] + c, np.full(len(l), y + dy), l[:, 1]]; o = bow(hw + .1, spring, 9); f = p(np.vstack([[(-hw - .1, sill)], o, [(hw + .1, sill)]]), .02); beam(b, f[:-1], f[1:], .2, .3, up=(0, 1, 0), col=.5); g = p(np.vstack([[(-hw + .02, sill)], k * [.97, 1], [(hw - .02, sill)]]), deep - .1); beam(b, g[:-1], g[1:], .14, .2, up=(0, 1, 0), col=.46); beam(b, (c - hw - .3, y - .04, sill - .1), (c + hw + .3, y - .04, sill - .1), .5, .2, col=.5)
    if lights > 1:
        w = 2 * hw / lights; top = spring - .12 * hw; s = [(-hw + w * i) for i in range(1, lights)]; beam(b, [(c + v, y + deep - .1, sill) for v in s], [(c + v, y + deep - .1, spring + float(crown(hw)) * (.3 if lights > 2 else .28)) for v in s], bar, bar * 2.1, up=(0, 1, 0))
        for i in range(lights): l = bow(w / 2, top, 5); l[:, 0] += -hw + w * (i + .5); l = p(l, deep - .1); beam(b, l[:-1], l[1:], bar, bar * 1.8, up=(0, 1, 0))
        rr = min(hw * .42, w * .55); a = np.linspace(0, 2 * np.pi, 13); zc = top + w * .9 + rr * .75; l = np.c_[c + np.cos(a) * rr, np.full(13, y + deep - .1), zc + np.sin(a) * rr]; beam(b, l[:-1], l[1:], bar, bar * 1.8, up=(0, 1, 0))
    if (spring - sill) > 2.6: z = np.arange(sill + .9, spring, .9); b.beam('iron', [(c - hw, y + deep - .03, q) for q in z], [(c + hw, y + deep - .03, q) for q in z], .03, .03, (.1, .1, .1))
    return b
def ring_(b, c, w, zb, zs, y, n=11, big=.34, out=.1, col=.5):      # the stones that make an arch
    l = bow(w, zs, n, grow=big / 2); P = np.c_[(l[1:, 0] + l[:-1, 0]) / 2 + c, np.full(len(l) - 1, y - out + .32), (l[1:, 1] + l[:-1, 1]) / 2]; d = unit(np.diff(l, axis=0)); M = np.stack([np.c_[d[:, 0], 0 * d[:, 0], d[:, 1]], np.tile([0, 1., 0], (len(d), 1)), np.c_[-d[:, 1], 0 * d[:, 0], d[:, 0]]], -1); M[..., 1] *= np.sign(np.linalg.det(M))[:, None]; lay(b, P, np.c_[np.linalg.norm(np.diff(l, axis=0), axis=1) / 2 * 1.02, np.full(len(d), .32), np.full(len(d), big / 2)], M, col); return b
def pinnacle(b, x, y, z, h=3., w=.55, seed=0):      # a slim shaft with a steep cap, leaves up its edges
    lay(b, [(x, y, z + h * .2)], (w / 2, w / 2, h * .2), col=.44); lay(b, [(x, y, z + h * .4)], (w * .62, w * .62, .07), col=.5); n = 5; e = np.linspace(0, 1, n + 1); zz = z + h * (.42 + .52 * e); ww = w * .5 * (1 - e * .93); lay(b, np.c_[np.full(n, x), np.full(n, y), (zz[1:] + zz[:-1]) / 2], np.c_[(ww[1:] + ww[:-1]) / 2, (ww[1:] + ww[:-1]) / 2, np.diff(zz) / 2 * 1.04], col=.40)
    for sx in (-1, 1):
        for sy in (-1, 1): lay(b, np.c_[x + sx * ww[1:-1] * 1.15, y + sy * ww[1:-1] * 1.15, zz[1:-1]], .06 + .05 * w, rot(.78), .5)
    lay(b, [(x, y, z + h * .97)], (.09, .09, .09), rot(.6), .5); return b
def balustrade(b, a, c, za, zc, piers=True, seed=0, tall=1.):      # a pierced stone rail; za, zc: the floor at both ends
    a, c = np.asarray(a, float), np.asarray(c, float); L = np.linalg.norm(c - a); d = (c - a) / L
    if L < .5: return b
    f = lambda t, z: np.c_[a[0] + d[0] * t, a[1] + d[1] * t, za + (zc - za) * t / L + z]; T = lambda *t: np.array(t, float); beam(b, f(T(0), .1), f(T(L), .1), .42, .2); beam(b, f(T(0), tall - .02), f(T(L), tall - .02), .44, .18, col=.5); n = max(2, int(L / .42)); t = (np.arange(n) + .5) * L / n; beam(b, f(t, .2), f(t, tall - .1), .15, .15, up=(d[0], d[1], 0), col=.46)
    s = L / n; m = t[:-1] + s / 2; beam(b, f(t[:-1], tall - .32), f(m, tall - .13), .12, .09, col=.46); beam(b, f(m, tall - .13), f(t[1:], tall - .32), .12, .09, col=.46)
    if piers:
        k = max(1, int(round(L / 4.4))); t = np.linspace(0, L, k + 1); p = f(t, .62 * tall); M = rot(np.arctan2(d[1], d[0])); lay(b, p, (.3, .3, .72 * tall), M, .45); lay(b, p + [0, 0, .74 * tall], (.38, .38, .08), M, .52); lay(b, p + [0, 0, .92 * tall], (.2, .2, .12), M, .48)
    return b
def merlons(b, a, c, z, th=.3, low=.55, tall=1.15, w=1., gap=.72, y=0.):      # a battlement along a line, standing on its outer side
    a, c = np.asarray(a, float), np.asarray(c, float); L = np.linalg.norm(c - a); d = (c - a) / L; o = np.array([d[1], -d[0]]); M = rot(np.arctan2(d[1], d[0])); n = max(1, int(round(L / (w + gap)))); s = L / n; t = (np.arange(n) + .5) * s; p = lambda t, zz: np.c_[a[0] + d[0] * t + o[0] * (y - th), a[1] + d[1] * t + o[1] * (y - th), np.full(len(t), zz)]
    m, l = fill(0, L, np.random.RandomState(int(L * 10)), .7, 1.2); lay(b, p(m, z + low / 2), np.c_[l * .985, np.full(len(l), th), np.full(len(l), low / 2)], M); k = (s - gap) / 2; lay(b, p(t, z + low + (tall - low) / 2 * 1.), (k, th * .96, (tall - low) / 2), M); lay(b, p(t, z + tall + .06), (k + .06, th + .08, .08), M, .52); return b
def curtain(b, a, c, court, foot, top, gate=None, th=1.7, seed=0, butt=5.4, ends=(0., 0.)):      # ends: how much of its battlement the towers at both ends take up
    """a wall with a walk on it. court: the ground inside, foot: how far down outside, gate: (how far along, half width, spring above the court)"""
    a, c = np.asarray(a, float), np.asarray(c, float); L = np.linalg.norm(c - a); d = (c - a) / L; ang = np.arctan2(d[1], d[0]); q = Body(); hole = [(gate[0], gate[1], court - .1, court + gate[2])] if gate else []
    panel(L, foot, top, hole, seed=seed, b=q); inner = panel(L, court - .5, top, [(L - h[0], *h[1:]) for h in hole], seed=seed + 1); q.join(inner, rot(np.pi), (L, th, 0))
    m, l = fill(0, L, np.random.RandomState(seed), .8, 1.3); [lay(q, np.c_[m, np.full(len(m), y), np.full(len(m), top + .03)], np.c_[l * .985, np.full(len(m), (th - .6) / 4 * .98), np.full(len(m), .09)], col=.40) for y in (.6 + (th - .6) * .25 - .3, .6 + (th - .6) * .75 - .3, th - .15)]
    for z, w, h in ((top - .16, .16, .14), (court + .1 if court - foot > 3 else top - 2.2, .1, .1)): m, l = fill(0, L, np.random.RandomState(seed + 3), 1., 1.6); keep = np.ones(len(m), bool) if not gate or z > court + gate[2] + 2 else np.abs(m - gate[0]) > gate[1] + .8; lay(q, np.c_[m, np.full(len(m), -w / 2), np.full(len(m), z)][keep], np.c_[l * .99, np.full(len(m), w / 2 + .1), np.full(len(m), h)][keep], col=.48)
    e = np.arange(.35, L, .7); lay(q, np.c_[e, np.full(len(e), -.13), np.full(len(e), top - .42)], (.13, .2, .15), col=.46); merlons(q, (ends[0], 0), (L - ends[1], 0), top + .1, y=.24)      # corbels under the battlement
    for x in np.arange(butt / 2, L, butt):
        if gate and abs(x - gate[0]) < gate[1] + 1.2: continue
        for z0, z1, o in ((foot, foot + (top - foot) * .45, .75), (foot + (top - foot) * .45, top - 1.1, .45)): panel(x + .5, z0, z1, s0=x - .5, seed=seed + int(x * 7), y=-o, th=.32, b=q, bl=(.4, .7))
    if gate:
        g, w, s = gate; ring_(q, g, w, 0, court + s, 0., big=.5, out=.12, n=8); lay(q, [(g + sg * (w + .2), .1, court + z) for sg in (-1, 1) for z in np.arange(.25, s, .5)], (.26, .34, .235), col=.5)
        for sg in (-1, 1): side = panel(th, court - .1, court + s + .05, seed=seed + 9); q.join(side, rot(np.pi / 2 * sg), (g + sg * w * 1., th if sg < 0 else 0, 0) if sg > 0 else (g - w, th, 0))
        l = bow(w, court + s, 8); l3 = np.c_[(l[1:, 0] + l[:-1, 0]) / 2 + g, np.full(len(l) - 1, th / 2), (l[1:, 1] + l[:-1, 1]) / 2 + .12]; dd = unit(np.diff(l, axis=0)); M = np.stack([np.c_[dd[:, 0], 0 * dd[:, 0], dd[:, 1]], np.tile([0, 1., 0], (len(dd), 1)), np.c_[-dd[:, 1], 0 * dd[:, 0], dd[:, 0]]], -1); lay(q, l3, np.c_[np.linalg.norm(np.diff(l, axis=0), axis=1) / 2 * 1.05, np.full(len(dd), th / 2 - .05), np.full(len(dd), .1)], M, .36)
    b.join(q, rot(ang), (*a, 0)); return b
def round_tower(seed, R0=3., h=12., foot=4., door=None):      # z = 0 the walk of the wall beside it; stands from -h; its head is above
    rs = np.random.RandomState(seed); b = Body(); P, H, M = [], [], []; top = foot; n = int(2 * np.pi * R0 / .82); bh = .44; rows = int((h + top) / bh); slit = [(rs.rand() * 6.28, rs.uniform(-h * .7, top - 1.6)) for _ in range(7)]
    for k in range(rows):
        z = -h + (k + .5) * bh; rr = R0 + .55 * smooth(-h * .55, -h, z); a0 = (k % 2) * np.pi / n + rs.rand() * .04
        for i in range(n):
            a = a0 + i * 2 * np.pi / n
            if any(abs(np.angle(np.exp(1j * (a - w)))) * rr < .3 and v < z < v + 1.3 for w, v in slit): continue
            M.append(rot(a + np.pi / 2)); P.append((np.cos(a) * (rr - .3), np.sin(a) * (rr - .3), z)); H.append((np.pi * rr / n * .985, .3, bh / 2 * .975))
    lay(b, P, H, np.array(M)); b.box('dark', [(np.cos(w) * (R0 - .55), np.sin(w) * (R0 - .55), v + .65) for w, v in slit], (.3, .12, .75), (.02, .02, .02), np.array([rot(w + np.pi / 2) for w, v in slit]))
    k = int(2 * np.pi * R0 / .62); a = np.arange(k) * 2 * np.pi / k; T = np.array([rot(q + np.pi / 2) for q in a]); lay(b, np.c_[np.cos(a) * (R0 + .12), np.sin(a) * (R0 + .12), np.full(k, top - .1)], (.14, .3, .28), T, .46); m = max(8, int(2 * np.pi * (R0 + .35) / 1.7)); a = np.arange(m * 2) * np.pi / m; T = np.array([rot(q + np.pi / 2) for q in a]); w = np.pi * (R0 + .35) / m / 2
    lay(b, np.c_[np.cos(a) * (R0 + .1), np.sin(a) * (R0 + .1), np.full(2 * m, top + .42)], (w * .985, .32, .3), T, .43); o = np.arange(0, 2 * m, 2); lay(b, np.c_[np.cos(a[o]) * (R0 + .1), np.sin(a[o]) * (R0 + .1), np.full(m, top + 1.06)], (w * 1.12, .31, .36), T[o], .43); lay(b, np.c_[np.cos(a[o]) * (R0 + .1), np.sin(a[o]) * (R0 + .1), np.full(m, top + 1.48)], (w * 1.2, .4, .08), T[o], .52)
    g = np.arange(-R0, R0, .7); X, Y = np.meshgrid(g + .35, g + .35); q = np.hypot(X, Y) < R0 - .1; lay(b, np.c_[X[q], Y[q], np.full(q.sum(), top + .02)], (.34, .34, .12), col=.36); return b
def stair(b, foot, ang, w, z0, z1, run=.315, rail=True, seed=0, pier=True):      # steps that climb along ang from foot
    n = max(1, int(round((z1 - z0) / .173))); h = (z1 - z0) / n; q = Body(); rs = np.random.RandomState(seed + 5); L = n * run
    for k in range(n): m, l = fill(-w / 2, w / 2, rs, 1.1, 2.1); lay(q, np.c_[np.full(len(m), (k + .5) * run + .1), m, np.full(len(m), z0 + (k + 1) * h - .11 - .05)], np.c_[np.full(len(m), run / 2 + .1), l * .99, np.full(len(m), .16)], col=.47)
    q.box('dark', (L / 2 + .4, 0, z0 - .5), (L / 2, w / 2 - .1, .3), (.05, .05, .05))
    if rail:
        for s in (-1, 1):
            f = lambda z: (max(0., (z - z0 - .55) / (h / run)), L + .2); side = panel(L, z0 - .3, z1, span=(lambda z: (max(-.1, (z - z0) / (h / run) - .25), L + .2)) if s < 0 else (lambda z: (-.2, min(L + .1, L + .25 - (z - z0) / (h / run)))), seed=seed + s, bl=(.5, .9)); q.join(side, rot(0) if s < 0 else rot(np.pi), (0, -w / 2 - .5, 0) if s < 0 else (L, w / 2 + .5, 0))
            y = s * (w / 2 + .22); balustrade(q, (.35, y), (L, y), z0 + h * 1.4, z1 + .05, piers=False)
            for x, z in ((.1, z0), (L + .1, z1)): lay(q, [(x, y, z + .5)], (.36, .36, .95), col=.46); lay(q, [(x, y, z + 1.5)], (.45, .45, .09), col=.53)
    b.join(q, rot(ang), (*foot, 0)); return b
def paving(b, poly, z, size=(.8, 1.7), seed=0, lost=.02, not_in=None, col=.40):      # great flags, cracked, a few gone
    rs = np.random.RandomState(seed); poly = np.asarray(poly, float); lo, hi = poly.min(0), poly.max(0); P, H, M = [], [], []; y = lo[1]
    while y < hi[1]:
        w = rs.uniform(.75, 1.25); m, l = fill(lo[0] - rs.rand(), hi[0] + .5, rs, *size); P += [(x, y + w / 2, z - .1 + rs.normal() * .012) for x in m]; H += [(q * .985, w / 2 * .985, .11) for q in l]; y += w
    P, H = np.array(P), np.array(H); k = inside(poly, P[:, 0], P[:, 1]) & (rs.rand(len(P)) > lost)
    if not_in is not None: k &= ~not_in(P[:, 0], P[:, 1])
    P, H = P[k], H[k]; t = rs.normal(size=(len(P), 2)) * .006; M = np.tile(np.eye(3), (len(P), 1, 1)); M[:, 2, 0], M[:, 2, 1] = t[:, 0], t[:, 1]; crack = rs.rand(len(P)) < .16; Q, G = P[crack].copy(), H[crack].copy(); s = rs.uniform(-.3, .3, len(Q)); P[crack, 0] += (s - 1) * H[crack, 0] / 2 - .015; H[crack, 0] *= (1 + s) / 2; Q[:, 0] += (1 + s) * G[:, 0] / 2 + .015; G[:, 0] *= (1 - s) / 2; Q[:, 2] -= rs.rand(len(Q)) * .03
    return lay(b, np.vstack([P, Q]), np.vstack([H, G]), np.concatenate([M, M[crack]]), col, vary=.2, wob=.03)
def slates(b, A, B, C, D, col=(.30, .33, .40), w=.46, show=.36, stuff='slate', seed=0):      # a slope of slates: eave from A to B, ridge from D to C (above A, B)
    A, B, C, D = [np.asarray(q, float) for q in (A, B, C, D)]; rs = np.random.RandomState(seed); S = np.linalg.norm((D + C - A - B) / 2); n = max(1, int(S / show)); up = unit((D + C - A - B) / 2); P, H, M = [], [], []
    for k in range(n + 1):
        t = min((k + .3) / n, 1); a, e = A + (D - A) * t, B + (C - B) * t; L = np.linalg.norm(e - a)
        if L < .15: continue
        x = unit(e - a); no = np.cross(x, up); no = no * np.sign(no[2] or 1); u2 = unit(up - no * .10); n2_ = np.cross(x, u2); m, l = fill(-(k % 2) * w * .3, L + .1, rs, w * .85, w * 1.15); P += list(a + x * m[:, None] + no * (.03 + rs.rand(len(m))[:, None] * .012)); H += [(q * .97, show * .72, .018) for q in l]; M += [np.stack([x, u2, n2_], -1)] * len(m)
    if not P: return b
    M = np.array(M); d = np.linalg.det(M) < 0; M[d, :, 0] *= -1; lay(b, P, H, M, np.array([col]) * np.ones((len(P), 1)), e=.008, wob=.02, stuff=stuff, vary=.28, tone=(1, 1, 1)); q = np.array([A, B, C, D]); F = np.array([[0, 1, 2], [0, 2, 3]]); no = np.cross(B - A, D - A); F = F if no[2] >= 0 else F[:, ::-1]; b.tris(stuff, q - unit(no * np.sign(no[2] or 1)) * .05, F, np.array(col) * .5); return b
def spire(b, x, y, z, w, h, sides=8, seed=0, col=(.17, .21, .31)):      # a steep pointed roof, ribs with leaves, a cross
    a = np.arange(sides + 1) * 2 * np.pi / sides + np.pi / sides; R0 = w / 2 / np.cos(np.pi / sides); p = np.c_[x + np.cos(a) * R0, y + np.sin(a) * R0, np.full(sides + 1, z)]; tip = np.array([x, y, z + h])
    for i in range(sides): slates(b, p[i], p[i + 1], tip + (p[i + 1] - tip) * .02, tip + (p[i] - tip) * .02, col, w=.42, show=.42, seed=seed + i)
    beam(b, p[:-1] + [0, 0, .02], tip + (p[:-1] - tip) * .02, .14 + w * .012, .14 + w * .012, col=.34)
    for t in np.arange(.08, .95, 1.1 / h): q = p[:-1] + (tip - p[:-1]) * t; o = unit((q - [x, y, 0]) * [1, 1, 0]); lay(b, q + o * .1, .10 + .006 * w, rot(.7), .46)
    lay(b, [tip], (.16, .16, .22), col=.5); beam(b, tip, tip + [0, 0, 1.5], .07, .07, stuff='iron', col=.12); beam(b, tip + [-.38, 0, 1.], tip + [.38, 0, 1.], .07, .07, stuff='iron', col=.12); return b
def square_tower(w, h, spire_h, foot=8., wins=((3.2, .55, 3.4),), seed=0, sides=8, belfry=True, stages=3, pin=3.4, doors={}, floors=()):      # a church tower: z = 0 its floor, faces -y; buttresses at its corners, a spire
    b = Body(); hh = w / 2; zs = [h * (i + 1) / stages for i in range(stages)]
    for i in range(4):
        q = Body(); holes = []
        for j in range(stages):
            z0, z1 = (0 if not j else zs[j - 1]), zs[j]; tall = z1 - z0; last = j == stages - 1; hw = w * (.10 if last else .085); 
            for c in ((-w * .15, w * .15) if last or w > 6 else (0.,)): holes.append((c + hh, hw if w > 6 or last else w * .13, z0 + tall * .18, z0 + tall * (.62 if last else .58), last))
        panel(w, -foot, h, [k[:4] for k in holes] + list(doors.get(i, ())), seed=seed + i, b=q); [doorway(q, *k, deep=.6) for k in doors.get(i, ())]; [window(q, c, a, s, t, lights=1 if a < .45 else 2, glass='louvre' if last and belfry else 'glass', seed=seed + i, deep=.45) for c, a, s, t, last in holes]
        for z in zs[:-1] + [0.]: m, l = fill(-.1, w + .1, np.random.RandomState(i), .9, 1.5); lay(q, np.c_[m, np.full(len(m), -.06), np.full(len(m), z)], np.c_[l * .99, np.full(len(m), .22), np.full(len(m), .13)], col=.5)
        for sx in (0, 1):      # stepped buttresses
            x = .38 if not sx else w - .38
            for z0, z1, o in ((-foot, h * .3, 1.15), (h * .3, h * .62, .8), (h * .62, h * .9, .45)): panel(x + .42, z0, z1, s0=x - .42, y=-o, th=.42 if o > .5 else .3, seed=seed + int(z0), b=q, bl=(.5, .9)); lay(q, [(x, -o + .22, z1 + .1)], (.5, .42, .14), np.array([[1, 0, 0], [0, .92, -.38], [0, .38, .92]]), .5); 
            pinnacle(q, x, -.55, h * .62 + .1, 2.4, .5)
        m, l = fill(-.2, w + .2, np.random.RandomState(9), .7, 1.2); lay(q, np.c_[m, np.full(len(m), -.1), np.full(len(m), h + .1)], np.c_[l * .985, np.full(len(m), .32), np.full(len(m), .16)], col=.5); balustrade(q, (.3, .12), (w - .3, .12), h + .2, h + .2, piers=False)
        b.join(q, rot(i * np.pi / 2) , rot(i * np.pi / 2) @ np.array([-hh, -hh, 0]))
    [floor_(b, hh - .6, z) for z in floors]; [pinnacle(b, sx * (hh - .2), sy * (hh - .2), h, pin + w * .28, .5 + w * .05) for sx in (-1, 1) for sy in (-1, 1)]; g = np.arange(-hh + .5, hh, 1.); X, Y = np.meshgrid(g, g); lay(b, np.c_[X.ravel(), Y.ravel(), np.full(X.size, h)], (.5, .5, .15), col=.36); lay(b, [(0, 0, h + .5)], (w * .42, w * .42, .5)); spire(b, 0, 0, h + .9, w * .86, spire_h, sides, seed); return b

def doorway(q, c, hw, sill, spring, deep=.9, y=0.):      # the dressed stones about a way through a wall, and its sill
    ring_(q, c, hw, 0, spring, y, n=8, big=.26, out=.07); lay(q, [(c + sg * (hw + .13), y + .15, z) for sg in (-1, 1) for z in np.arange(sill + .25, spring, .5)], (.15, .24, .24), col=.5); lay(q, [(c, y + deep / 2 - .06, sill - .09)], (hw + .06, deep / 2 + .16, .1), col=.46); lay(q, [(c + sg * hw * 1.04, y + deep / 2 + .1, z) for sg in (-1, 1) for z in np.arange(sill + .3, spring, .6)], (.05, deep / 2 - .06, .29), col=.40)
def floor_(b, r, z):      # boards on beams from wall to wall, their face at z
    beam(b, [(x, -r, z - .22) for x in np.arange(-r + .6, r, 1.25)], [(x, r, z - .22) for x in np.arange(-r + .6, r, 1.25)], .26, .28, 'timber', .3); [b.beam('plank', (-r, y, z - .03), (r, y, z - .03), .235, .055, np.array(WOOD) * khoi.R.uniform(.8, 1.1)) for y in np.arange(-r + .12, r, .245)]
def mirror(b):
    for k, l in b.p.items(): b.p[k] = [(V * np.array([-1, 1, 1], 'f4'), N * np.array([-1, 1, 1], 'f4'), F[:, ::-1], C, U) for V, N, F, C, U in l]
    return b
def handrail(b, pts, tall=.95, posts=1.):      # wrought iron along a line
    pts = np.asarray(pts, float); up = np.array([0, 0, tall]); c = (.10, .10, .11); b.tube('iron', pts + up, np.full(len(pts), .024), c, 7); b.tube('iron', pts + up * .52, np.full(len(pts), .013), c, 6); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; t = np.linspace(0, L[-1], max(2, int(round(L[-1] / posts)) + 1)); q = np.stack([np.interp(t, L, pts[:, i]) for i in range(3)], 1); b.beam('iron', q - [0, 0, .06], q + up, .03, .03, c)
STEPS = ((-1, -1), (-1, 1), (1, 1), (1, -1))      # the corners in the order in which one climbs past them
def stair_tower(w, z0, k0, stops, doors, spire_h, foot, seed=0, flip=False, blind=(), bridge=None, bell=5.4):
    """a tower one can climb: steps along its four walls about a pier of stone, up to a floor with open arches under the spire. z0, k0: where the steps begin and at which corner (STEPS);
    stops: ((height, flights up to there), ...), the last one is the upper floor; doors: ((side, corner, height), ...), sides 0 to -y, 1 to +x, 2 to +y, 3 to -x; blind: ((side, up to this height), ...) without slits; bridge: (height, how long): from the door in side 3"""
    b = Body(); hh = w / 2; wall = .9; ri = hh - wall; fw = 1.4 if w > 7 else 1.12; ci = ri - fw; cm = ri - fw / 2; Z = [z0]; k = k0; R_ = np.random.RandomState(seed + 40)
    for z, n in stops: Z += list(np.linspace(Z[-1], z, n + 1)[1:])
    Z = np.array(Z); top = Z[-1]; n = len(Z) - 1; cor = lambda j: np.array(STEPS[(k0 + j) % 4], float); h = top + bell; face_of = {0: 3, 1: 2, 2: 1, 3: 0}; along = lambda i, c: hh + {0: c[0], 1: c[1], 2: -c[0], 3: -c[1]}[i] * cm
    H = {i: [] for i in range(4)}; D = {i: [] for i in range(4)}
    for i, c, z in doors: D[i].append((along(i, STEPS[c]), .52, z, z + 1.62))
    for j in range(n):      # a slit of light for every flight
        i = face_of[(k0 + j) % 4]; z = (Z[j] + Z[j + 1]) / 2 + 1.0
        if z < top - 1.4 and not any(i == s and z < q for s, q in blind): H[i].append((hh, .2, z, z + .95))
    A = [(hh + e * w * .19, w * .125, top + 1., top + bell * .56) for e in (-1, 1)]
    for i in range(4):
        q = Body(); holes = D[i] + H[i] + A; panel(w, -foot, h, holes, seed=seed + i, b=q); panel(w - .62, z0 - .3, h, [(c - .31, a, s, t) for c, a, s, t in holes], seed=seed + 20 + i, y=0, th=.15, b=(e := Body()), bl=(.5, .95)); q.join(e, np.eye(3), (.31, .6, 0)); [doorway(q, *d) for d in D[i]]; [window(q, *d, lights=1, deep=.5, seed=i) for d in H[i]]; [(ring_(q, a[0], a[1], 0, a[3], 0., n=9, big=.26, out=.09), lay(q, [(a[0], .4, a[2] - .06)], (a[1] + .14, .58, .1), col=.5)) for a in A]
        for z in (top - .15, top + bell * .56 + 1.9): m, l = fill(-.1, w + .1, np.random.RandomState(i), .9, 1.5); lay(q, np.c_[m, np.full(len(m), -.06), np.full(len(m), z)], np.c_[l * .99, np.full(len(m), .22), np.full(len(m), .13)], col=.5)
        for x in (.36, w - .36):
            for a, c, o in ((-foot, top * .45, .95 if w > 7 else .8), (top * .45, top - .3, .62), (top - .3, h - .9, .34)): panel(x + .36, a, c, s0=x - .36, y=-o, th=.36 if o > .5 else .24, seed=seed + int(a) + 60, b=q, bl=(.42, .75)); lay(q, [(x, -o + .22, c + .1)], (.44, .38, .13), np.array([[1, 0, 0], [0, .92, -.38], [0, .38, .92]]), .5)
            pinnacle(q, x, -.36, top - .1, 2.3, .42)
        m, l = fill(-.2, w + .2, np.random.RandomState(9), .7, 1.2); lay(q, np.c_[m, np.full(len(m), -.1), np.full(len(m), h + .1)], np.c_[l * .985, np.full(len(m), .32), np.full(len(m), .16)], col=.5); balustrade(q, (.3, .12), (w - .3, .12), h + .2, h + .2, piers=False); b.join(q, rot(i * np.pi / 2), rot(i * np.pi / 2) @ np.array([-hh, -hh, 0]))
        e = panel(2 * ci, z0 - .3, top - .22, seed=seed + 30 + i, th=.14, bl=(.45, .85)); b.join(e, rot(i * np.pi / 2), rot(i * np.pi / 2) @ np.array([-ci, -ci, 0]))      # the pier within
    box = lambda x0, x1, y0, y1, z, t=.15: lay(b, [((x0 + x1) / 2, (y0 + y1) / 2, z - t)], (abs(x1 - x0) / 2 * .995, abs(y1 - y0) / 2 * .995, t), col=.44, vary=.08)
    def cell(c, z, t=.15): x, y = c * cm; box(x - fw / 2 - .06 * (x < 0), x + fw / 2 + .06 * (x > 0), y - fw / 2 - .06 * (y < 0), y + fw / 2 + .06 * (y > 0), z, t)
    for i in range(-3, 4): m, l = fill(-ri - .05, ri + .05, R_, .7, 1.2); lay(b, np.c_[m, np.full(len(m), i * ri / 3.5), np.full(len(m), z0 - .12)], np.c_[l * .985, np.full(len(m), ri / 7 * .985), np.full(len(m), .12)], col=.40)      # the floor below
    for j in range(n):
        c, d = cor(j), cor(j + 1); u = (d - c) / 2; o = (c + d) / 2; m = max(3, int(round((Z[j + 1] - Z[j]) / .178))); r_ = (Z[j + 1] - Z[j]) / m; run = 2 * ci / (m - 1); j and cell(c, Z[j])
        for i in range(m - 1): p = o * cm + u * (-ci + (i + .5) * run); half = np.abs(u) * (run / 2 + .02) + np.abs(o) * (fw / 2 + .05); lay(b, [(*p, Z[j] + (i + 1) * r_ - .15)], (*half, .15), col=.45, vary=.1)
        q = np.array([[*(o * (ci + .10) + u * (-ci + t * 2 * ci)), Z[j] + (Z[j + 1] - Z[j]) * t] for t in (0., .5, 1.)]); b.tube('rope', q + [0, 0, .95], np.full(3, .022), (.40, .27, .16), 7); b.box('iron', q + [0, 0, .95], (.03, .03, .03), (.1, .1, .1))      # a rope along the pier to hold on to
    e, c, a = cor(n), cor(n - 1), cor(n - 2); m, l = fill(-ci, ci, R_, .8, 1.3)      # the upper floor, open over the last two flights
    for y in np.linspace(-ci, ci, 5)[:-1] + ci / 4: lay(b, np.c_[m, np.full(len(m), y), np.full(len(m), top - .12)], np.c_[l * .985, np.full(len(m), ci / 4 * .985), np.full(len(m), .12)], col=.42)
    cell(e, top); cell(-c, top); cell(a, top)
    for p, q in ((e, -c), (-c, a)): o = (p + q) / 2; u = np.abs(p - q) / 2; v = o * cm; box(v[0] - u[0] * ci - abs(o[0]) * (fw / 2 + .05), v[0] + u[0] * ci + abs(o[0]) * (fw / 2 + .05), v[1] - u[1] * ci - abs(o[1]) * (fw / 2 + .05), v[1] + u[1] * ci + abs(o[1]) * (fw / 2 + .05), top)
    X3_ = lambda p: (float(p[0]), float(p[1]), top); u = (c - a) / 2; handrail(b, [X3_(a * ri * (1 - np.abs(u)) + a * ci * np.abs(u)), X3_(a * ci), X3_(c * ci), X3_(e * ci)])
    g = np.arange(-hh + .5, hh, 1.); X, Y = np.meshgrid(g, g); lay(b, np.c_[X.ravel(), Y.ravel(), np.full(X.size, h)], (.5, .5, .15), col=.36); lay(b, [(0, 0, h + .5)], (w * .42, w * .42, .5)); spire(b, 0, 0, h + .9, w * .84, spire_h, 8, seed); [pinnacle(b, sx * (hh - .2), sy * (hh - .2), h, 2.4 + w * .25, .5 + w * .04) for sx in (-1, 1) for sy in (-1, 1)]
    if bridge:      # out of side 3 over an arch to the next tower
        z, L = bridge; y = next(cm * STEPS[c][1] for i, c, q in doors if i == 3 and abs(q - z) < .1); x0 = -hh - L; q = Body(); W_ = .84; r0 = (L - .5) / 2; sp = z - .75 - r0 * .62
        for sg in (-1, 1):
            e = panel(L + .3, sp - .8, z - .02, [((L + .3) / 2, r0, -99, sp)], seed=seed + 50 + sg, th=.2, bh=.34, bl=(.4, .8)); l = bow(r0, sp, 9, k=.76)
            f = Body(); m, l_ = fill(0, L + .3, R_, .5, .9); t = m - (L + .3) / 2; low = sp + np.sqrt(np.maximum(r0 ** 2 * 1.02 - t ** 2, 0)) * .62 * 1.; low = np.minimum(low, z - .42); lay(f, np.c_[m, np.full(len(m), .2), (low + z - .05) / 2], np.c_[l_ * .985, np.full(len(m), .2), (z - .05 - low) / 2], col=.43)
            a_ = np.linspace(np.pi, 0, 12); P = np.c_[(L + .3) / 2 + np.cos(a_) * (r0 + .12), np.full(12, .16), sp + np.sin(a_) * (r0 + .12) * .62]; beam(f, P[:-1], P[1:], .5, .26, up=(0, 1, 0), col=.5); lay(f, np.c_[m, np.full(len(m), .02), np.full(len(m), z - .05)], np.c_[l_ * .99, np.full(len(m), .24), np.full(len(m), .1)], col=.5); balustrade(f, (.1, .12), (L + .2, .12), z, z, piers=False); [lay(f, [(x, .1, v) for v in np.arange(sp - 1.1, sp + .1, .4)], (.16, .22, .19), col=.45) for x in (.1, L + .2)]
            q.join(f, rot(0 if sg < 0 else np.pi), (x0 - .15, y - W_, 0) if sg < 0 else (-hh + .15, y + W_, 0))
        m, l_ = fill(x0 - .15, -hh + .15, R_, .45, .8); lay(q, np.c_[m, np.full(len(m), y), np.full(len(m), z - .1)], np.c_[l_ * .985, np.full(len(m), W_ - .02), np.full(len(m), .1)], col=.42); a_ = np.linspace(np.pi, 0, 12); P = np.c_[(x0 - hh) / 2 + np.cos(a_) * (r0 + .1), np.full(12, y), sp + np.sin(a_) * (r0 + .1) * .62]; beam(q, P[:-1], P[1:], .2, W_ * 2 - .5, up=(0, 1, 0), col=.38); b.join(q)
    return mirror(b) if flip else b
WALK = 1.15      # how far in from the outer line of a wall one walks
SIZE = {0: 2, 1: 2, 3: 1, 8: 1, 11: 2, 12: 1, 14: 1, 16: 1, 18: 2, 20: 1}
def edge(i):      # a stretch of the outer ring -> which part it belongs to, the ground within, its foot, its top (None: only a rail)
    a, c = RING[i % len(RING)], RING[(i + 1) % len(RING)]; i = i % len(RING); m = (a + c) / 2; k = 0 if m[1] < -44 and m[0] < 30 else 1 if m[0] > 30 and m[1] < 60 else 2 if m[1] > 45 else 3
    if i in (4, 5, 6, 7, 21, 22, 23): return k, None, None, None
    if i == 24: return k, LOWER, LOWER - 3.6, MID + .6
    return (k, *((LOWER, LOWER - 3.6, LOWER + 4.6 + 1.6 * (i == 0)) if k == 0 else (EAST, EAST - 4.4, EAST + 7.2) if m[0] > 0 and k != 3 else (WEST, WEST - 4.4, WEST + 6.4)))
def corner_plan(i):      # a tower of the ring -> size, radius, foot, floor (at the height of the walks that meet there), head
    k = SIZE.get(i, 0); x, y = RING[i]; z = LOWER + 5. if y < -50 else MID + .4 if x < 0 and y < -10 else YARD + 3. if y < -30 else MID + 1.6 if (x > 0 and y < -13 and x < 60) else (EAST + 7.2 if x > 0 else WEST + 6.4); z = z + (1.6 if i < 2 else 0); R0, h, f = ((1.9, 9.5, 2.4), (2.8, 14., 3.6), (4.1, 16., 7.))[k]; w = [edge(i - 1)[3], edge(i)[3]]; w = [None if q is None else q + .13 for q in w]; l = [q for q in w if q is not None]; fl = max(l) if l else z; return k, R0, z - h, fl, max(z + f, fl + 3.05) if l else z + f, w
def drum(b, R0, z0, z1, holes=(), th=.3, grow=None, seed=0, long=(.62, 1.02), col=.42):      # a round wall of stones, its outer side at R0; holes: (angle, half width, sill, spring)
    rs = np.random.RandomState(seed); n = max(1, int(round((z1 - z0) / .44))); bh = (z1 - z0) / n; P, H, M = [], [], []
    for k in range(n):
        z = z0 + (k + .5) * bh; r_ = R0 + (grow(z) if grow else 0); cut = sorted(((a % (2 * np.pi)), float(arch(hw, sp, z)) / r_) for a, hw, sill, sp in holes if sill < z < sp + crown(hw)); spans = [(a + w, (cut[j + 1][0] - cut[j + 1][1]) if j + 1 < len(cut) else cut[0][0] - cut[0][1] + 2 * np.pi) for j, (a, w) in enumerate(cut)] or [((k % 2) * .5 / r_ + rs.rand() * .05,) * 2]; spans = spans if cut else [(spans[0][0], spans[0][0] + 2 * np.pi)]
        for a, e in spans: m, l = fill(a * r_, e * r_, rs, *long); m = m / r_; P += list(np.c_[np.cos(m) * (r_ - th), np.sin(m) * (r_ - th), np.full(len(m), z)]); H += [(q * .985, th, bh / 2 * .975) for q in l]; M += [rot(q + np.pi / 2) for q in m]
    return lay(b, P, H, np.array(M), col) if P else b
def corner(i):
    """a round tower of the ring, z = 0 the floor in it: the walks on the walls lead in at one door and out at the other, steps to its head in the greater ones"""
    k, R0, foot, fl, head, w = corner_plan(i); b = Body(); rs = np.random.RandomState(300 + i); h, top = fl - foot, head - fl; p = RING[i]; n = len(RING); Ri = R0 - .8; doors = []; tall = 1.7
    for side, q, z in ((-1, RING[i - 1], w[0]), (1, RING[(i + 1) % n], w[1])):
        if z is None: continue
        d = unit((q - p)[None])[0]; inn = np.array([-d[1], d[0]]) * side; t = np.sqrt(R0 ** 2 - WALK ** 2); c = d * t + inn * WALK; doors.append((np.arctan2(c[1], c[0]), d, inn, t, fl - z, side))
    court_ = {4: (np.arctan2(2.5, 3.5), MID), 24: (.55, MID)}.get(i); holes = [(a, .56, 0., tall) for a, *_ in doors] + ([(court_[0], .56, 0., tall)] if court_ else []); far = lambda a: all(abs(np.angle(np.exp(1j * (a - q[0])))) * R0 > 1.25 for q in holes)
    slit = [(rs.rand() * 6.28, rs.uniform(-h * .7, -2.2)) for _ in range(6)]; lit = [a for a in rs.rand(30) * 6.28 if far(a)][:3 if k else 1]; high = [(a, .17, v, v + .9) for j, a in enumerate(lit) for v in ([.9] if k < 2 else [1. + 1.1 * j, 4.2 + .5 * j])] if doors else []; drum(b, R0, -h, top, holes + high + [(a, .17, v, v + 1.) for a, v in slit], grow=lambda z: .55 * smooth(-h * .55, -h, z), seed=300 + i); b.box('dark', [(np.cos(a) * (R0 - .62), np.sin(a) * (R0 - .62), v + .65) for a, v in slit], (.36, .1, .85), (.02, .02, .02), np.array([rot(a + np.pi / 2) for a, v in slit]))
    if doors: drum(b, R0 - .6, -.4, top - .1, holes + high, th=.1, seed=330 + i, long=(.4, .7), col=.40)
    for a, hw, sill, sp in holes: q = Body(); doorway(q, 0, hw, sill, sp, deep=.8, y=.03); b.join(q, rot(a + np.pi / 2), (np.cos(a) * R0, np.sin(a) * R0, 0))
    g = np.arange(-R0, R0, .7); X, Y = np.meshgrid(g + .35, g + .35); X, Y = X.ravel(), Y.ravel(); r_, an = np.hypot(X, Y), np.arctan2(Y, X)
    if doors: q = r_ < R0 - .3; lay(b, np.c_[X[q], Y[q], np.full(q.sum(), -.12)], (.345, .345, .12), col=.38)
    for a, d, inn, t, dz, side in doors:      # a walk that lies lower climbs to the door
        if dz > .06: m = int(np.ceil(dz / .19)); e = lambda s, z, l: (d * s + inn * WALK, z, l); [lay(b, [(*(d * (t + .05 + s) + inn * (WALK - .02)), (z - dz) / 2 - .02)], (l / 2 + .01, .56, (z + dz) / 2 + .02), rot(np.arctan2(d[1], d[0])), .45, vary=.1) for s, z, l in [(.3, 0., .6)] + [(.6 + .3 * (j + .5), -dz * (j + 1) / m, .3) for j in range(m - 1)]]
    if court_: a, z = court_; dz = fl - z; m = int(np.ceil(dz / .19)); o = np.array([np.cos(a), np.sin(a)]); [lay(b, [(*(o * (R0 - .05 + s)), (zz - dz - 1.6) / 2)], (l / 2 + .01, .7, (zz + dz + 1.6) / 2), rot(a), .45, vary=.1) for s, zz, l in [(.3, -.01, .6)] + [(.6 + .32 * (j + .5), -dz * (j + 1) / m, .32) for j in range(m)]]
    hole = np.zeros(len(X), bool)
    if k and doors:      # the steps to its head, turning the way that leaves the passage free
        rise = top + .14; m = int(round(rise / .215)); da = np.radians((0, 17.5, 8.6)[k]); r0 = (0, .20, 1.85)[k]; r1 = Ri + .08; go = [q for q in doors if q[5] > 0] or doors; a0 = go[0][0] - (.62 if k == 1 else .34) - da / 2; A = a0 - da * np.arange(m); zz = rise * (np.arange(m) + 1) / m; lay(b, np.c_[np.cos(A) * (r0 + r1) / 2, np.sin(A) * (r0 + r1) / 2, zz - .11], (np.full((m, 3), 1.) * [(r1 - r0) / 2, da * r1 / 2 * 1.04, .11]), np.array([rot(a) for a in A]), .45, vary=.1); open_ = zz < rise - .1; open_ &= zz > rise - 2.35; A0, A1 = A[open_][0] + da / 2, A[-1] - da / 2 + .02; off = (A0 - an) % (2 * np.pi); hole = (off < A0 - A1) & (r_ < Ri + .1) & (r_ > r0 - .15)
        if k == 1: [lay(b, [(0, 0, z)], (.17, .17, .21), rot(z), .47, vary=.06) for z in np.arange(.2, top + 1.1, .42)]
        else: handrail(b, np.c_[np.cos(A) * (r0 + .06), np.sin(A) * (r0 + .06), zz], posts=.8)
        t = np.linspace(A0, A1, 14); u = lambda a, r: np.array([np.cos(a) * r, np.sin(a) * r, top + .14]); l = [u(A0, Ri), u(A0, max(r0, .25))]; handrail(b, l + ([u(a, r0 + .02) for a in t[1:]] if k == 2 else []), posts=.8)
    m = int(2 * np.pi * R0 / .62); a = np.arange(m) * 2 * np.pi / m; T = np.array([rot(q + np.pi / 2) for q in a]); lay(b, np.c_[np.cos(a) * (R0 + .12), np.sin(a) * (R0 + .12), np.full(m, top - .1)], (.14, .3, .28), T, .46); m = max(8, int(2 * np.pi * (R0 + .35) / 1.7)); a = np.arange(m * 2) * np.pi / m; T = np.array([rot(q + np.pi / 2) for q in a]); v = np.pi * (R0 + .35) / m / 2
    lay(b, np.c_[np.cos(a) * (R0 + .1), np.sin(a) * (R0 + .1), np.full(2 * m, top + .42)], (v * .985, .32, .3), T, .43); o = np.arange(0, 2 * m, 2); lay(b, np.c_[np.cos(a[o]) * (R0 + .1), np.sin(a[o]) * (R0 + .1), np.full(m, top + 1.06)], (v * 1.12, .31, .36), T[o], .43); lay(b, np.c_[np.cos(a[o]) * (R0 + .1), np.sin(a[o]) * (R0 + .1), np.full(m, top + 1.48)], (v * 1.2, .4, .08), T[o], .52)
    q = (r_ < R0 - .1) & ~hole; lay(b, np.c_[X[q], Y[q], np.full(q.sum(), top + .02)], (.34, .34, .12), col=.36); return b
def wall_stair(b, i, t0):      # from the court up to the walk on a wall, along its inner side
    k, court_, _, top = edge(i); a, c = RING[i], RING[(i + 1) % len(RING)]; d = unit((c - a)[None])[0]; inn = np.array([-d[1], d[0]]); ang = np.arctan2(d[1], d[0]); z0, z1 = court_ - .38, top + .12; m = int(round((z1 - z0) / .173)); L = m * .3; f = a + d * t0 + inn * (1.72 + .5 + .75); stair(b, f, ang, 1.5, z0, z1, run=.3, seed=i); q = Body(); w = 2.5; y0 = -1.25
    for y, tt in ((y0, 0), (y0 + w, np.pi)): e = panel(1.9, z0 - .3, z1 - .2, seed=i + 5, th=.3); q.join(e, rot(tt), (0, y, 0) if not tt else (1.9, y, 0))
    e = panel(w, z0 - .3, z1 - .2, seed=i + 6, th=.3); q.join(e, rot(np.pi / 2), (1.9, y0, 0)); lay(q, [(x, y, z1 - .1) for x in (.48, 1.43) for y in (y0 + w / 4, y0 + w * 3 / 4)], (.47, w / 4 * .985, .1), col=.42); balustrade(q, (0, y0 + w - .2), (1.9, y0 + w - .2), z1, z1, piers=False); balustrade(q, (1.75, y0 + .2), (1.75, y0 + w), z1, z1, piers=False); b.join(q, rot(ang), (*(f + d * (L + .1)), 0)); return b

# ---- the castle ----
X3 = lambda p, z=0.: (float(p[0]), float(p[1]), float(z))
def retain(b, a, c, z0, z1, rail=True, gaps=(), holes=(), seed=0, bands=True, arcade=False):
    """the wall between two courts, a pierced rail on top; gaps: pieces of its length where stairs arrive"""
    a, c = np.asarray(a, float), np.asarray(c, float); L = np.linalg.norm(c - a); d = (c - a) / L; ang = np.arctan2(d[1], d[0]); q = panel(L, z0 - 1., z1 - .1, holes, seed=seed, th=.4); m, l = fill(-.05, L + .05, np.random.RandomState(seed), .9, 1.6); k = np.ones(len(m), bool)
    for g, e in gaps: k &= ~((m > g + .2) & (m < e - .2))
    lay(q, np.c_[m, np.full(len(m), .22), np.full(len(m), z1 - .02)][k], np.c_[l * .99, np.full(len(m), .5), np.full(len(m), .13)][k], col=.5); lay(q, np.c_[m, np.full(len(m), -.02), np.full(len(m), z0 + .15)], np.c_[l * .99, np.full(len(m), .16), np.full(len(m), .2)], col=.47)
    for x in np.arange(.5, L, 3.6):
        if any(g - .3 < x < e + .3 for g, e in gaps) or any(abs(x - h[0]) < h[1] + .7 for h in holes): continue
        panel(x + .38, z0 - .6, z1 - .5, s0=x - .38, y=-.36, th=.25, b=q, bl=(.4, .8), seed=seed + int(x))
    e = [0.] + [v for g in sorted(gaps) for v in g] + [L]
    if rail: [(arches if arcade else balustrade)(q, (i, .3), (j, .3), z1, z1) for i, j in zip(e[::2], e[1::2]) if j - i > .6]
    b.join(q, rot(ang), (*a, 0)); return b
def arches(b, a, c, za, zc):      # an open gallery of pointed arches, as tall as a man
    a, c = np.asarray(a, float), np.asarray(c, float); L = np.linalg.norm(c - a); n = max(1, int(round(L / 1.9))); s = L / n; q = Body(); holes = [((i + .5) * s, s * .36, za + .75, za + 1.95) for i in range(n)]; panel(L, za, za + 3.2, holes, th=.24, y=-.24, bh=.32, bl=(.35, .8), b=q); [ring_(q, h[0], h[1], 0, h[3], -.24, n=6, big=.2, out=.05) for h in holes]; m, l = fill(0, L, khoi.R, .8, 1.3); lay(q, np.c_[m, 0 * m, np.full(len(m), za + 3.28)], np.c_[l * .985, np.full(len(m), .36), np.full(len(m), .1)], col=.52); d = (c - a) / L; b.join(q, rot(np.arctan2(d[1], d[0])), (*a, 0)); return b
TOWERS = {'s': (1.9, 9.), 'm': (3., 15.), 'l': (4.5, 22.)}
def court():
    """all the floors"""
    b = Body(); u = lambda *p: np.array(p, float); st = [(-28, 6.4), (-8, 7.4), (14, 6.4)]
    paving(b, [(-36, -46), (-32, -56), (-18, -66), (-2, -66), (10, -64), (20, -58), (26, -48), (28, -42), (-40, -42)], LOWER, seed=1); paving(b, [(-42, -42), (28, -42), (28, -46), (36, -46), (36, -24), (28, -16), (28, -14), (-46, -14), (-42, -24)], MID, seed=2, not_in=lambda x, y: inside(PLAT, x, y) | ((np.abs(x) > 19.4) & (np.abs(x) < 27.6) & (y > -21.6)) | ((x > 31) & (y < -38 + khoi.fbm(np.stack([x, y, 0 * x], -1) * .4, 2) * 9 - 6)))
    for s in (-1, 1): paving(b, [(s * 19, -22), (s * 28, -22), (s * 28, -5), (s * 19, -5)][::s], LAND, seed=3 + s)
    paving(b, PLAT, TERR, seed=5, not_in=lambda x, y: (np.hypot(x, y) < 20) | ((y < -4.6) & (np.abs(x) < 19))); paving(b, [(-19, -6), (-13, -17), (13, -17), (19, -6), (20, 20), (-20, 20)], ARENA, seed=6, lost=.01, not_in=lambda x, y: (np.hypot(x, y) < 9.3) | (np.hypot(x, y) > 15.4) & (y > -4))
    paving(b, [(36, -46), (44, -44), (58, -41), (62, -26), (36, -24)], YARD, seed=7, lost=.12); paving(b, [(-28, -12), (-44, -12), (-56, -7), (-64, 6), (-64, 20), (-50, 24), (-28, 20)], WEST, seed=8, lost=.3); paving(b, [(40, -23), (60, -24), (68, -12), (60, 6), (34, 20), (30, 0)], EAST, seed=9, lost=.3); return b
def terraces():
    """what holds the courts up, the stairs between them"""
    b = Body(); retain(b, (-41, -42), (28, -42), LOWER, MID, gaps=((9.8, 16.2), (29.3, 36.7), (51.8, 58.2)), seed=1)
    for k, (x, w) in enumerate(((-28, 5.4), (-8, 6.4), (14, 5.4))): stair(b, (x, -42 - 7.4), np.pi / 2, w, LOWER, MID, seed=k)
    retain(b, (28, -42), (28, -46.6), LOWER, MID, gaps=((2.9, 4.6),), seed=2); retain(b, (36, -46), (36, -38.2), YARD, MID, seed=3); retain(b, (36, -33.2), (36, -24), YARD, MID, seed=4); stair(b, (36 + 6.7, -35.7), np.pi, 4., YARD, MID, seed=4)
    retain(b, (36, -24), (28, -15.8), EAST, MID, seed=5)
    retain(b, (-19, -6), (-13, -17), MID, ARENA, seed=6); retain(b, (-13, -17), (13, -17), MID, ARENA, holes=((13, 1.35, MID - .1, MID + 2.3),), seed=7); retain(b, (13, -17), (19, -6), MID, ARENA, seed=8); ring_(b, 0, 1.35, 0, MID + 2.3, -17., big=.5, out=.2); ring_(b, 0, 1.85, 0, MID + 2.3, -17., big=.34, out=.1); door(b, 0, -16.75, MID, 1.35, 2.3); [lay(b, [(0, -18. - .4 * i, MID + .32 - .1 * i)], (3.2 + .4 * i, 1. + .4 * i, .12)) for i in range(3)]
    for s in (-1, 1):
        e = lambda *p: [(s * x, y) for x, y in p]; w = lambda q, *k, **o: retain(b, *(q if s > 0 else q[::-1]), *k, **o)
        stair(b, (s * 23.5, -22 - 4.9), np.pi / 2, 6.6, MID, LAND, seed=10 + s); stair(b, (s * 23.5, -14.4), np.pi / 2, 6.6, LAND, TERR, seed=20 + s); w(e((19, -22), (28, -22)), MID, LAND, gaps=((.6, 8.4),), rail=False, seed=11); w(e((28, -22), (28, -5.8)), EAST if s > 0 else WEST, LAND, seed=12); w(e((19, -14.4), (19, -22)), MID, LAND, seed=13)
        w(e((28, -6), (28, 25)), EAST if s > 0 else WEST, TERR, seed=14, arcade=True); w(e((28, 25), (13.6, 25)), EAST if s > 0 else WEST, TERR, gaps=((2.5, 10.5) if s > 0 else (3.9, 11.9),), seed=15); lay(b, [(s * 27.4, -5.9, TERR + .5), (s * 19.6, -5.9, TERR + .5)], (.36, .36, .95), col=.46)
    for s in (-1, 1): m, l = fill(17.1, 25.9, np.random.RandomState(5), .8, 1.3); lay(b, np.c_[s * m, np.full(len(m), 24.9), np.full(len(m), TERR - .1)], np.c_[l * .99, np.full(len(m), .62), np.full(len(m), .11)], col=.46)      # the threshold of the stair towers
    P, H, M = [], [], []      # the seats round the arena
    for i in range(12):
        ro = 15.2 + .42 * (i + 1); z = ARENA + (TERR - ARENA) * (i + 1) / 12; n = int(ro * 3.4 / 1.5); a = np.linspace(-.26, np.pi + .26, n + 1); m = (a[1:] + a[:-1]) / 2; P += [(np.cos(q) * ro, np.sin(q) * ro, z - .17) for q in m]; H += [((ro * (a[1] - a[0])) / 2 * 1.0, .3, .16)] * n; M += [rot(q + np.pi / 2) for q in m]
    lay(b, P, H, np.array(M), .46, vary=.1); [panel(1.2, 0, 1.2, b=b) for _ in ()]
    for s in (-1, 1): retain(b, *[(s * x, y) for x, y in ((14.9, -4.), (20.2, -5.6))][::s], ARENA, TERR, rail=False, seed=18)
    return b
def door(b, x, y, z, hw, sp, col=(.30, .21, .14)):      # two leaves of oak, bound with iron; faces -y
    for i in np.arange(-hw + .11, hw, .22): t = z + sp + float(arch(hw, sp, sp + 0.) * 0 + np.sqrt(max((hw * 1.7) ** 2 - (abs(i) + hw * .7) ** 2, 0))); b.box('plank', (x + i, y, (z + t) / 2), (.105, .05, (t - z) / 2), np.array(col) * khoi.R.uniform(.8, 1.15))
    for k in np.arange(.45, sp + .3, .8): b.box('iron', (x, y - .07, z + k), (hw - .06, .025, .05), (.10, .10, .11))
    for s in (-1, 1): a = np.linspace(0, 6.3, 13); b.tube('iron', np.c_[x + s * .22 + np.cos(a) * .12, np.full(13, y - .12), z + 1.2 + np.sin(a) * .12], np.full(13, .018), (.14, .13, .12), 6)
def walls(part):
    """the outer ring: curtains between the towers. part 0 the front, 1 the east, 2 the back, 3 the west"""
    b = Body(); n = len(RING); l = []
    for i in range(n):
        a, c = RING[i], RING[(i + 1) % n]; k, court_, foot, top = edge(i)
        if k != part: continue
        if i in (5, 6, 7) or i in (21, 22, 23):      # an open rail over the depth
            z = YARD if i in (5, 6, 7) else MID; L = np.linalg.norm(c - a); q = ((L - 1.95, L),) if i == 23 else ()
            if i == 6: t = (W := (E1[0] - a) @ unit(c - a)); q = ((t - 2.3, t + 2.3),)
            if i == 23 - 1: t = (W1[0] - a) @ unit(c - a); q = ((t - 2.3, t + 2.3),)
            retain(b, a, c, z - 3.4, z, gaps=q, seed=30 + i); continue
        if i == 4: retain(b, a, c, MID - 6, MID, gaps=((0., 1.95),), seed=30 + i); continue
        gate = (8., 1.9, 2.7) if i == 0 else None
        if i == 19: gate = (float((W2[0] - a) @ unit(c - a)), 1.9, 2.7)
        curtain(b, a, c, court_, foot, top, gate, seed=30 + i, ends=(corner_plan(i)[1] + .1, corner_plan((i + 1) % n)[1] + .1)); i in (10, 17) and wall_stair(b, i, 5.)
        if gate: x = a + unit(c - a) * gate[0]; grate(b, x, unit(c - a), court_, 1.9, 2.7)
    if part == 1: curtain(b, (36, -24), (62, -26), EAST, YARD - .8, EAST + 6.6, (12., 1.8, 2.5), seed=70, ends=(0., 2.95))
    if part == 3: curtain(b, (-28, -14), (-46, -14), WEST, WEST - .8, MID + 5., (7.5, 1.7, 2.6), seed=71)
    return b
def grate(b, x, d, z, hw, sp):      # an iron grate drawn up into the gate's arch
    q = Body(); [q.box('iron', (i, 0, z + sp + 1.6), (.045, .045, 1.5), (.09, .09, .1)) for i in np.arange(-hw + .2, hw, .42)]; [q.box('iron', (0, 0, z + sp + k), (hw, .03, .05), (.09, .09, .1)) for k in (.5, 1.1, 1.8)]; b.join(q, rot(np.arctan2(d[1], d[0])), (x[0] - d[1] * .8, x[1] + d[0] * .8, 0))
def seal():      # the great round in the middle of the arena: rings of wedges, a star of raised bands, the crow in its heart
    b = Body(); V = []; rs = np.random.RandomState(3); z = 0.
    def ring(r0, r1, n, h, col, off=0.):
        for i in range(n):
            a0, a1 = (i + off) * 2 * np.pi / n + .012 / r1, (i + 1 + off) * 2 * np.pi / n - .012 / r1; m = max(2, int((a1 - a0) * r1 / .3)); t = np.linspace(a0, a1, m); o = np.c_[np.cos(t) * r1, np.sin(t) * r1]; q = np.c_[np.cos(t) * r0, np.sin(t) * r0]; c = col * rs.uniform(.82, 1.14); hh = h + rs.normal() * .006; top = np.vstack([o, q]); P = np.vstack([np.c_[top, np.full(2 * m, hh)], np.c_[top, np.full(2 * m, -.25)]]); k = np.arange(m - 1); F = [np.c_[k, k + 1, k + m + 1], np.c_[k, k + m + 1, k + m], np.c_[k, k + 2 * m + 1, k + 1], np.c_[k, k + 2 * m, k + 2 * m + 1], np.c_[k + m, k + m + 1, k + 3 * m + 1], np.c_[k + m, k + 3 * m + 1, k + 3 * m]]; F = np.vstack(F); f = F[0]; F = F if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])[2] > 0 else F[:, ::-1]; b.tris('gothic', P, F, np.array([1.03, 1., .95]) * c)
    ring(.02, 1.5, 6, .03, .46); ring(1.54, 1.74, 12, .09, .56); ring(1.78, 3.1, 14, .02, .40, .5); ring(3.14, 3.36, 24, .09, .56); ring(3.4, 5.1, 24, .015, .43); ring(5.14, 5.36, 32, .09, .56); ring(5.4, 7.2, 32, .02, .38, .5); ring(7.24, 7.5, 40, .10, .56); ring(7.54, 9.3, 40, .01, .42)
    p = lambda k, r_: np.array([np.cos(k), np.sin(k), 0]) * r_ + [0, 0, .035]
    for i in range(8): beam(b, p(i * np.pi / 4, 7.2), p((i + 3) * np.pi / 4, 7.2), .13, .1, col=.54)
    for i in range(40): a = (i + .5) * np.pi / 20; [beam(b, p(a + rs.normal() * .02, 7.8 + j * .4), p(a + rs.normal() * .05, 8.1 + j * .4), .07, .07, col=.55) for j in range(3) if rs.rand() < .8]
    for s in (-1, 1):
        for k in range(6): a = np.pi / 2 - s * (.55 + k * .30); beam(b, p(np.pi / 2, .15) * [1, 1, 1], p(a, 1.35 - .05 * k), .16, .08, col=.52, wob=.0)
    lay(b, [(0, .75, .06), (.17, 1.02, .06)], [(.17, .26, .05), (.17, .06, .05)], None, .55); return b
def feathers(b, root, tip, n, l0, l1, w, d, col=.40, stuff='gothic'):      # a wing: long blades from its bone
    root, tip, d = np.asarray(root, float), np.asarray(tip, float), unit(np.asarray(d, float)); t = np.linspace(0, 1, n); p = root + (tip - root) * t[:, None]; o = unit(tip - root); e = unit(d + o * (t[:, None] - .25) * 1.1); L = l0 + (l1 - l0) * t ** .8 * (1 - .35 * smooth(.75, 1, t)); beam(b, p, p + e * L[:, None], w, .05, stuff, col, up=np.cross(o, d)); beam(b, p, p + e * L[:, None] * .5, w * 1.1, .09, stuff, col * 1.1, up=np.cross(o, d))
def crow(b, at_=(0, 0, 0), k=1., spread=1., stuff='gothic', col=.42, up=.9):      # faces -y, perched at its feet
    q = Body(); limb(q, stuff, [(0, .62, .42), (0, .35, .62), (0, .05, .85), (0, -.18, 1.15), (0, -.24, 1.38), (0, -.30, 1.52)], [.06, .20, .30, .25, .15, .10], 14, (col,) * 3, .05); limb(q, stuff, [(0, -.12, 1.42), (0, -.28, 1.56), (0, -.42, 1.57), (0, -.52, 1.52)], [.06, .15, .13, .05], 12, (col,) * 3, .03, end=True); limb(q, stuff, [(0, -.45, 1.55), (0, -.66, 1.53), (0, -.86, 1.41), (0, -.9, 1.33)], [.075, .06, .03, .005], 8, (col * .9,) * 3, 0)
    for s in (-1, 1):
        a, c = np.array([s * .2, .02, 1.12]), np.array([s * (.55 + .75 * spread), .12, 1.12 + up * spread]); limb(q, stuff, [a, (a + c) / 2 + [0, 0, .12], c], [.12, .10, .05], 8, (col,) * 3, .04); feathers(q, a, c, 11, .75, 1.05, .15, (s * .12, .38, -1), col, stuff); limb(q, stuff, [(s * .13, .1, .7), (s * .14, 0, .35), (s * .14, .02, .04)], [.10, .06, .035], 8, (col,) * 3, 0); beam(q, [(s * .14, .06, .03)] * 3, [(s * .14 + v, -.22, .02) for v in (-.1, 0, .1)], .05, .05, stuff, col)
    feathers(q, (-.16, .5, .5), (.16, .5, .5), 6, .6, .6, .12, (0, .75, -.55), col, stuff); b.join(q, np.eye(3) * k, at_); return b
def crow_column(seed=0, h=5.2):      # a tall shaft with a stone crow on it
    b = Body(); lay(b, [(0, 0, .2), (0, 0, .52)], [(.95, .95, .22), (.78, .78, .14)], col=.47); n = 12; rs = np.random.RandomState(seed); z = .65
    while z < h - .6: a = np.linspace(0, 2 * np.pi, n + 1)[:-1] + np.pi / n; q = np.array([rot(v + np.pi / 2) for v in a]); lay(b, np.c_[np.cos(a) * .36, np.sin(a) * .36, np.full(n, z + .32)], (.128, .12, .31), q, .43); lay(b, [(0, 0, z + .32)], (.32, .32, .31), rot(.4), .4); z += .64
    for k, (w, t) in enumerate(((.62, .1), (.74, .14), (.9, .12))): lay(b, [(0, 0, z + .1 + k * .2)], (w, w, t), rot(np.pi / 4 if k == 0 else 0), .5)
    [lay(b, [(sx * .55, sy * .55, z - .05)], (.12, .12, .2), rot(.78), .5) for sx in (-1, 1) for sy in (-1, 1)]; crow(b, (0, .1, z + .62), 1.25, (1., .75, .9)[seed % 3], up=(.9, .55, .75)[seed % 3]); return b
def fire_mesh(b, at_, w, h, n=3):      # a candle's flame: a drop of light, uv.y how high (a large fire is a body of its own: blaze)
    t = np.linspace(0, 1, 10); r = w * .42 * np.sin(np.pi * t ** .62) ** .9; r[0] = w * .06; r[-1] = 0; m = 9; a = np.linspace(0, 2 * np.pi, m); V = np.stack([np.cos(a)[None] * r[:, None], np.sin(a)[None] * r[:, None], np.repeat(t[:, None] * h, m, 1)], -1).reshape(-1, 3) + np.asarray(at_, float); i, k = np.meshgrid(np.arange(9), np.arange(m - 1), indexing='ij'); q = (i * m + k).ravel(); b.tris('flame', V, np.vstack([np.c_[q, q + 1, q + m + 1], np.c_[q, q + m + 1, q + m]]), (1, 1, 1), np.stack([np.tile(a / 6.2832, 10), np.repeat(t, m)], -1), smooth=True)
def wick(b, p, r): p = np.asarray(p, float); b.box('iron', p + [0, 0, .006], (.0022, .0022, .010), (.03, .025, .02)); b.tris('melt', p + np.vstack([[0, 0, .002], np.c_[np.cos(np.arange(8) * .785) * r * .8, np.sin(np.arange(8) * .785) * r * .8, np.full(8, .003)]]), np.array([[0, 1 + i, 1 + (i + 1) % 8] for i in range(8)]), (.9, .8, .6)); fire_mesh(b, p + [0, 0, .008], .030, .078)      # a black wick in a small pool of melted wax, its flame
BLAZE = ((.62, 1.55), (.98, 2.55), (.50, 1.35), (.62, 1.0))      # half as wide, how tall: a camp fire, a great bowl, a small one, a hearth
def blaze(k): r, h = BLAZE[k]; b = Body(); V = np.array([(x * r, y * r, z * h) for z in (0, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], float); F = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7]] + [q for i in range(4) for q in ([i, (i + 1) % 4, (i + 1) % 4 + 4], [i, (i + 1) % 4 + 4, i + 4])]); b.tris('blaze', V, F, (1, 1, 1)); return b      # the room in which a fire burns: its stuff looks into it and paints tongues of flame there
def sparks(n=34):      # glowing specks, all in one point: their stuff lets each one rise on its own way
    b = Body(); rs = np.random.RandomState(8); s = .0045; T = np.array([(0, 0, 1.6), (1, 0, -.5), (-.5, .87, -.5), (-.5, -.87, -.5)]) * s; F = np.array([[0, 1, 2], [0, 2, 3], [0, 3, 1], [1, 3, 2]])
    for i in range(n): b.tris('spark', T * rs.uniform(.6, 1.3), F, tuple(rs.rand(3)))
    return b
def burnt(b, *names):      # wood that has caught: the stuff of the embers
    for n in names or ('bark', 'cut', 'timber', 'wood'):
        if n in b.p: q = Body(); q.p['than'] = b.p.pop(n); b.join(q)
    return b
def coals(b, at_, r, n, seed=0, size=.07):      # charred lumps with fire in their cracks
    rs = np.random.RandomState(seed); q = Body()
    for i in range(n): a, k = rs.rand() * 6.28, r * np.sqrt(rs.rand()); z = size * rs.uniform(.7, 1.3); put_rock(q, 900 + i % 7, (z, z * .8, z * .6), rot(a), (at_[0] + np.cos(a) * k, at_[1] + np.sin(a) * k, at_[2] + rs.rand() * size * .8), (.5, .5, .5), n=4, cuts=5)
    q.p['than'] = q.p.pop('rock'); b.join(q); return b
def brazier(big=True):      # a wide iron bowl on a stone block, or a tall one on three legs
    b = Body(); z = .0
    if big: lay(b, [(0, 0, .3), (0, 0, .68)], [(.85, .85, .32), (.7, .7, .08)], col=.46); z = .72; rr = .72
    else:
        rr = .42; z = 1.05; [b.beam('iron', (np.cos(a) * .42, np.sin(a) * .42, 0), (np.cos(a) * .24, np.sin(a) * .24, 1.15), .05, .05, (.1, .1, .1)) for a in (0, 2.1, 4.2)]
    limb(b, 'iron', [(0, 0, z), (0, 0, z + .12), (0, 0, z + .3), (0, 0, z + .42)], [rr * .45, rr * .8, rr, rr * 1.06], 18, (.11, .105, .10), .02); a = np.linspace(0, 6.2832, 19); b.tube('iron', np.c_[np.cos(a) * rr * 1.04, np.sin(a) * rr * 1.04, np.full(19, z + .42)], np.full(19, .035), (.13, .12, .11), 6); rs = np.random.RandomState(4)
    coals(b, (0, 0, z + .33), rr * .86, 46 if big else 30, 4, .09 if big else .065)
    for i in range(5): a = i * 1.3; pole(b, (np.cos(a) * rr * .8, np.sin(a) * rr * .8, z + .34), (-np.cos(a) * rr * .5, -np.sin(a) * rr * .5, z + .62), .05, (.12, .08, .06), n=7, seed=i); burnt(b)
    return b
def banner_(seed):      # dark red cloth with the crow, hung from an iron bar; its back to +y
    b = Body(); b.beam('iron', (-.75, -.12, 0), (.75, -.12, 0), .05, .05, (.1, .1, .1)); n, m = 13, 22; X, Z = np.meshgrid(np.linspace(-.62, .62, n), np.linspace(0, -3.1, m)); rag = khoi.fbm(np.stack([X * 3 + seed, X * 0, X * 0], -1), 2); Zz = np.where(Z < -2.4, -2.4 + (Z + 2.4) * (.35 + 1.3 * np.abs(X) / .62 * .5 + rag * .6), Z); Y = -.12 - .06 * np.sin(X * 7 + seed) * np.abs(Z) / 3 - .05 * np.abs(Z) / 3; V = np.stack([X, Y, Zz], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing='ij'); k = (i * n + j).ravel(); F = np.vstack([np.c_[k, k + n + 1, k + 1], np.c_[k, k + n, k + n + 1]]); c = np.tile([.30, .055, .05], (len(V), 1)) * (.7 + .5 * khoi.fbm(V * 2.2, 3))[:, None]; q = np.abs(X.ravel()) > .53; c[q] = (.34, .26, .14)
    b.tris('banner', V, F, c, np.c_[V[:, 0] / 1.24 + .5, V[:, 2] / -3.1], smooth=True); return b; d = lambda x, z: (x, -.24, z); [b.beam('cloth', d(0, -1.15), d(s * (.42 - .05 * i), -.80 - .22 * i), .07, .012, (.05, .05, .05), up=(0, 1, 0)) for s in (-1, 1) for i in range(5)]; b.box('cloth', d(0, -1.2), (.09, .012, .3), (.05, .05, .05)); b.beam('cloth', d(0, -.92), d(.2, -.8), .09, .012, (.05, .05, .05), up=(0, 1, 0)); return b
def statue(kind=0):      # 0 a hooded king leaning on his sword, 1 a mourner with bowed head
    b = Body(); lay(b, [(0, 0, .35), (0, 0, .78)], [(.8, .8, .36), (.68, .68, .1)], col=.46); g = (.45, .44, .42)
    def robe(V, ring): z = V[:, :, 2]; a = np.arctan2(ring[..., 1], ring[..., 0]); return V + ring * (np.sin(a * 9 + z * .6) * .05 * smooth(2.7, 1., z) + .03 * np.sin(a * 17))[..., None]
    lean = .28 if kind else 0.; limb(b, 'gothic', [(0, 0, .85), (0, 0, 1.3), (0, 0, 2.), (0, -.02, 2.55), (0, -.03 - lean * .3, 2.95), (0, -.04 - lean * .5, 3.12)], [.60, .52, .42, .40, .34, .16], 40, g, .02, lobes=robe); limb(b, 'gothic', [(0, .0 - lean * .5, 3.05), (0, -.06 - lean, 3.28 - lean * .3), (0, -.10 - lean * 1.3, 3.46 - lean * .5), (0, .0 - lean, 3.62 - lean * .4)], [.17, .21, .20, .04], 16, g, .03); b.box('dark', (0, -.27 - lean * 1.35, 3.33 - lean * .5), (.10, .05, .13), (.03, .03, .03))
    for s in (-1, 1): limb(b, 'gothic', [(s * .34, -.02 - lean * .3, 2.86), (s * .47, -.10, 2.45), (s * .30, -.38, 2.2), (s * .04, -.50, 2.18)], [.15, .15, .12, .08], 12, g, .04)
    if not kind: lay(b, [(0, -.53, 1.55)], (.07, .03, .72), col=.5); lay(b, [(0, -.53, 2.28)], (.30, .05, .045), col=.5); lay(b, [(0, -.53, 2.45)], (.035, .035, .16), col=.5); a = np.linspace(0, 2 * np.pi, 9)[:-1]; lay(b, np.c_[np.cos(a) * .19, -.09 + np.sin(a) * .19, np.full(8, 3.68)], (.03, .03, .1), col=.5)
    else: [feathers(b, (s * .1, .28, 2.75), (s * .85, .5, 3.3), 10, 1.1, 1.7, .17, (s * .1, .15, -1)) for s in (-1, 1)]
    return b
def stone_bridge(L=22., w=4.4, drop=1.2, depth=17., spans=2):
    """along +x from the castle (z = 0) to the land (z = -drop), on pointed arches"""
    b = Body(); hh = w / 2; s = L / spans; pier = 1.5; z = lambda x: -drop * x / L
    for sg in (-1, 1):
        q = Body(); f = lambda zz: (0, L); holes = [(s * (i + .5), (s - pier) / 2, -depth - 1, -(s - pier) / 2 * 1.35 - 1.1) for i in range(spans)]; panel(L, -depth, -.15, holes, th=.45, b=q, seed=int(L) + sg)
        for h in holes: ring_(q, h[0], h[1], 0, h[3], 0., n=14, big=.55, out=.12)
        m, l = fill(0, L, khoi.R, .9, 1.5); lay(q, np.c_[m, np.full(len(m), .1), np.full(len(m), -.08)], np.c_[l * .985, np.full(len(m), .4), np.full(len(m), .14)], col=.5); 
        for i in range(1, spans): panel(s * i + .8, -depth, -2., s0=s * i - .8, y=-.8, th=.45, b=q, seed=i)
        b.join(q, rot(0 if sg < 0 else np.pi), (0, -hh, 0) if sg < 0 else (L, hh, 0))
    for h in [(s * (i + .5), (s - pier) / 2, 0, -(s - pier) / 2 * 1.35 - 1.1) for i in range(spans)]:      # the vault
        l = bow(h[1], h[3], 10); d = unit(np.diff(l, axis=0)); M = np.stack([np.c_[d[:, 0], 0 * d[:, 0], d[:, 1]], np.tile([0, 1., 0], (len(d), 1)), np.c_[-d[:, 1], 0 * d[:, 0], d[:, 0]]], -1); [lay(b, np.c_[(l[1:, 0] + l[:-1, 0]) / 2 + h[0], np.full(len(d), y), (l[1:, 1] + l[:-1, 1]) / 2 + .2], np.c_[np.linalg.norm(np.diff(l, axis=0), axis=1) / 2 * 1.03, np.full(len(d), w / 6), np.full(len(d), .2)], M, .36) for y in (-w / 3, 0, w / 3)]
    for i in range(spans + 1): x = np.clip(s * i, .4, L - .4); [panel(hh, -depth, -1.5, s0=-hh, b=(q := Body())), b.join(q, rot(np.pi / 2), (x + pier / 2, 0, 0)), b.join(q, rot(-np.pi / 2), (x - pier / 2, 0, 0))]
    for k, l in b.p.items(): b.p[k] = [(np.c_[V[:, :2], V[:, 2] + z(V[:, 0]) * (V[:, 2] > -1.5)].astype('f4'), *o) for V, *o in l]
    paving(b, [(-.6, -hh + .1), (L + .6, -hh + .1), (L + .6, hh - .1), (-.6, hh - .1)], 0., (.6, 1.2), seed=int(L)); V, *o = b.p['gothic'][-1]; V[:, 2] += z(V[:, 0]); 
    for sg in (-1, 1): balustrade(b, (.2, sg * (hh - .05)), (L - .2, sg * (hh - .05)), z(0), z(L)); [lay(b, [(x, sg * (hh - .02), z(x) + .7), (x, sg * (hh - .02), z(x) + 1.62)], [(.42, .42, .95), (.52, .52, .1)], col=.47) for x in (.1, L - .1)]
    return b
def wood_bridge(L=20., w=4.2, depth=15.):      # the front: planks on trestles, along +x, z = 0 both ends
    b = Body(); rs = np.random.RandomState(4); x = -.4
    while x < L + .4: t = rs.uniform(.26, .42); b.box('plank', (x + t / 2, rs.normal() * .05, .0 + rs.normal() * .008), (t / 2 * .97, w / 2 + rs.uniform(-.08, .1), .055), np.array(WOOD) * rs.uniform(.55, .9), rot(rs.normal() * .008)); x += t
    for y in (-w / 2 + .3, 0, w / 2 - .3): pole(b, (-1., y, -.25), (L + .7, y, -.25), .15, np.array(WOOD) * .7, n=10, seed=y)
    for x in np.linspace(L * .2, L * .8, 4):
        for s in (-1, 1): pole(b, (x, s * (w / 2 - .3), -.2), (x, s * (w / 2 + 1.1), -depth), .17, np.array(WOOD) * .65, n=10, seed=x + s); pole(b, (x, -s * (w / 2 - .1), -.8), (x, s * (w / 2 + .3), -depth * .4), .09, np.array(WOOD) * .65, n=8, seed=x - s)
        pole(b, (x, -w / 2 - .3, -.5), (x, w / 2 + .3, -.5), .15, np.array(WOOD) * .7, n=10, seed=x)
    for s in (-1, 1):
        for x in np.linspace(0, L, 8): pole(b, (x, s * (w / 2 - .05), -.3), (x, s * (w / 2 - .05), 1.15), .08, np.array(WOOD) * .75, n=9, seed=x)
        pole(b, (0, s * (w / 2 - .05), 1.05), (L, s * (w / 2 - .05), 1.05), .06, np.array(WOOD) * .8, n=9, seed=s); pole(b, (0, s * (w / 2 - .05), .58), (L, s * (w / 2 - .05), .58), .045, np.array(WOOD) * .8, n=9, seed=s * 2)
    return b

# ---- the cathedral: z = 0 at the terrace before its doors, it looks to -y ----
FOOT = 11.4
def nave_bay(b=None, L=5.5, high=True, pier=True):      # one bay of one side: x along it, outside at -y; the wall of the aisle stands at y = 0, of the nave at y = 5.4
    b = b or Body(); window_ = lambda *a, **k: window(b, *a, **k); panel(L, -FOOT, 9.4, [(L / 2, 1.15, 1.8, 6.2)], b=b, seed=3); window_(L / 2, 1.15, 1.8, 6.2, seed=1); panel(L, 12.6, 21.2, [(L / 2, 1.25, 13.6, 18.6)], y=5.4, b=b, seed=4); window(b, L / 2, 1.25, 13.6, 18.6, y=5.4, seed=2)
    panel(L, -FOOT, -.4, [(L / 2, .5, -5.5, -3.6)], y=-.01, th=.05, b=Body()); window_(L / 2, .55, -5.6, -3.4, lights=1, y=-.05, deep=.1, seed=5)
    for z, y in ((0., 0.), (9.5, 0.), (21.3, 5.4), (12.7, 5.4)): m, l = fill(0, L, np.random.RandomState(2), .8, 1.3); lay(b, np.c_[m, np.full(len(m), y - .08), np.full(len(m), z)], np.c_[l * .99, np.full(len(m), .24), np.full(len(m), .14)], col=.5)
    slates(b, (0, -.2, 9.75), (L, -.2, 9.75), (L, 5.4, 12.9), (0, 5.4, 12.9), seed=5); balustrade(b, (0, .1), (L, .1), 9.6, 9.6, piers=False, tall=.8); balustrade(b, (0, 5.5), (L, 5.5), 21.4, 21.4, piers=False, tall=.8); slates(b, (0, 5.7, 21.5), (L, 5.7, 21.5), (L, 11., 31.5), (0, 11., 31.5), seed=6)
    if not pier: return b      # a tower stands in its place
    for z0, z1, o in ((-FOOT, 3., 3.), (3., 8., 2.5), (8., 13.5, 2.)):      # the pier, stepped
        q = Body(); w = .62; panel(w, z0, z1, s0=-w, y=-o, b=q, seed=int(z0) + 9); s = panel(o + .3, z0, z1, seed=int(z0) + 5); q.join(s, rot(np.pi / 2), (w, -o, 0)); q.join(s, rot(-np.pi / 2), (-w, .3, 0)); lay(q, [(0, -o + .28, z1 + .12)], (w + .08, .5, .15), np.array([[1, 0, 0], [0, .9, -.43], [0, .43, .9]]), .5); b.join(q)
    lay(b, [(0, -.95, 13.6)], (.7, 1.15, .16), col=.5); pinnacle(b, 0, -1.2, 13.7, 5.2, 1.05); t = np.linspace(0, 1, 10); P = np.c_[0 * t, -.6 + 6. * t, 11.6 + 6.4 * np.sin(t * 1.45) / np.sin(1.45)]; beam(b, P[:-1], P[1:], .62, .55, up=(1, 0, 0), col=.45); T = np.c_[0 * t, -.6 + 6. * t, 13.9 + 5.4 * t]; beam(b, T[:-1], T[1:], .7, .3, up=(1, 0, 0), col=.5)      # the flying arch
    i = np.arange(1, 9); beam(b, P[i] + [0, 0, .2], T[i], .34, .3, up=(1, 0, 0), col=.43); panel(.5, 12.6, 21., s0=-.5, y=4.95, th=.3, b=b, seed=8); pinnacle(b, 0, 5.4, 21.4, 2.6, .5); return b
def front():      # between the two towers: the great door, a window over it, the gable
    b = Body(); W = 8.8; hw = 1.9; sp = 4.2; panel(W, -1, 27., [(W / 2, hw, -.2, sp), (W / 2, 2.6, 12., 18.4)], b=b, seed=1); window(b, W / 2, 2.6, 12., 18.4, lights=4, seed=3)
    for i in range(5): ring_(b, W / 2, hw + i * .42, 0, sp, -.25 * i, n=12, big=.42, out=.1, col=.42 + .03 * (i % 2)); lay(b, [(W / 2 + s * (hw + .21 + i * .42), -.25 * i + .2, z) for s in (-1, 1) for z in np.arange(.3, sp, .6)], (.17, .3, .29), col=.42 + .03 * (i % 2)); limb(b, 'gothic', [(W / 2 - hw - .05 - i * .42, -.25 * i - .14, 0), (W / 2 - hw - .05 - i * .42, -.25 * i - .14, sp)], [.09, .09], 8, (.5, .49, .47), 0); limb(b, 'gothic', [(W / 2 + hw + .05 + i * .42, -.25 * i - .14, 0), (W / 2 + hw + .05 + i * .42, -.25 * i - .14, sp)], [.09, .09], 8, (.5, .49, .47), 0)
    top = np.array([W / 2, -1.4, 11.6]); L = [np.array([W / 2 + s * 4.3, -1.4, 5.6]) for s in (-1, 1)]; [beam(b, q, top, .5, .5, col=.5) for q in L]
    for s, q in zip((-1, 1), L):
        for t in np.arange(.08, .95, .1): p = q + (top - q) * t; lay(b, [p + [s * .22, 0, .30]], (.13, .13, .13), rot(.7), .52)
        panel(.55, -1, 5.6, s0=-.55, y=-1.7, th=.55, b=(z := Body()), seed=4, bl=(.5, 1.1)); b.join(z, np.eye(3), (q[0], 0, 0)); pinnacle(b, q[0], -1.3, 5.7, 4.2, .8)
    f = lambda z: (W / 2 - 4.2 * (11.4 - z) / 6., W / 2 + 4.2 * (11.4 - z) / 6.); panel(W, 5.8, 11.3, [(W / 2, 3.1, 0, sp)], span=f, y=-1.35, th=.3, b=b, seed=6); lay(b, [top + [0, 0, .3]], (.2, .2, .4), col=.5); a = np.linspace(0, 2 * np.pi, 15); c = np.c_[W / 2 + np.cos(a) * .55, np.full(15, -1.5), 9.2 + np.sin(a) * .55]; beam(b, c[:-1], c[1:], .16, .3, up=(0, 1, 0), col=.52)
    for z in (11.2, 22.6): m, l = fill(0, W, np.random.RandomState(2), .8, 1.4); lay(b, np.c_[m, np.full(len(m), -.1), np.full(len(m), z)], np.c_[l * .99, np.full(len(m), .28), np.full(len(m), .15)], col=.5)
    for i in range(7): x = .9 + i * (W - 1.8) / 6; statue_niche(b, x, 23.2)
    g = lambda z: (W / 2 - W / 2 * (1 - (z - 27.) / 7.6), W / 2 + W / 2 * (1 - (z - 27.) / 7.6)); panel(W, 27., 34.3, [(W / 2, .9, 28.4, 30.4)], span=g, b=b, seed=7); window(b, W / 2, .9, 28.4, 30.4, seed=5); [beam(b, (W / 2 + s * W / 2, .2, 27.), (W / 2, .2, 34.8), .8, .3, col=.5) for s in (-1, 1)]; pinnacle(b, W / 2, .2, 34.6, 2.4, .5); return b
def statue_niche(b, x, z): limb(b, 'gothic', [(x, -.18, z), (x, -.18, z + 1.2), (x, -.2, z + 1.9), (x, -.2, z + 2.15)], [.22, .19, .2, .08], 10, (.46, .45, .43), .06); limb(b, 'gothic', [(x, -.2, z + 2.1), (x, -.22, z + 2.35), (x, -.2, z + 2.5)], [.1, .13, .04], 9, (.46, .45, .43), .03); ring_(b, x, .42, 0, z + 1.9, 0., n=6, big=.18, out=.22)
def transept(b, s):      # an arm of the cross, to s * x, as far as the great tower; the aisles open into it
    W = 11.; q = Body(); D = 13.5; panel(W, -FOOT, 21.2, [(W / 2, 2.7, 4., 13.)], b=q, seed=11); window(q, W / 2, 2.7, 4., 13., lights=4, seed=6); g = lambda z: (W / 2 - W / 2 * (1 - (z - 21.2) / 9.8), W / 2 + W / 2 * (1 - (z - 21.2) / 9.8)); panel(W, 21.2, 30.8, [(W / 2, .9, 23., 25.4)], span=g, b=q, seed=12); window(q, W / 2, .9, 23., 25.4, seed=7); [beam(q, (W / 2 + e * W / 2, .2, 21.2), (W / 2, .2, 31.4), .8, .32, col=.5) for e in (-1, 1)]
    for x in (0, W):
        for z0, z1, o in ((-FOOT, 6., 1.7), (6., 14., 1.2), (14., 20.5, .7)): p = Body(); panel(.7, z0, z1, s0=-.7, y=-o, b=p, seed=int(x) + 3); w = panel(o + .5, z0, z1, seed=4); p.join(w, rot(np.pi / 2), (.7, -o, 0)); p.join(w, rot(-np.pi / 2), (-.7, .5, 0)); lay(p, [(0, -o + .3, z1 + .1)], (.78, .5, .14), np.array([[1, 0, 0], [0, .9, -.43], [0, .43, .9]]), .5); q.join(p, np.eye(3), (x, 0, 0))
        pinnacle(q, x, .2, 21.2, 6., 1.2)
    for e in (0, 1): w = Body(); c = 2.8 if e else D - 2.8; o = D - 2.75 if e else 2.75; panel(D, -FOOT, 21.2, [(c, 1.1, 3., 11.), (o, 2.1, 0., 5.5)], b=w, seed=13); window(w, c, 1.1, 3., 11., seed=8); balustrade(w, (0, .1), (D, .1), 21.3, 21.3, piers=False, tall=.8); q.join(w, rot(np.pi / 2), (W, 0, 0)) if e else q.join(w, rot(-np.pi / 2), (0, D, 0))
    slates(q, (0, D, 21.4), (0, 0, 21.4), (W / 2, 0, 31.2), (W / 2, D, 31.2), seed=9); slates(q, (W, 0, 21.4), (W, D, 21.4), (W / 2, D, 31.2), (W / 2, 0, 31.2), seed=10); b.join(q, rot(s * np.pi / 2), (s * 19., 36.2 if s < 0 else 25.2, 0)); return b
def crossing(): b = square_tower(11.4, 21., 21., 2., seed=5, stages=2, pin=5., belfry=False); return b
def apse():      # five sides round the altar's end, z as the rest; its middle at the origin, opens to -y
    b = Body(); n = 5; R0 = 11.; a = np.linspace(0, np.pi, n + 1)
    for rr, z0, z1, w in ((11., -FOOT, 9.4, (1.2, 1.8, 6.2)), (5.6, 9.4, 21.2, (.85, 13.6, 18.4))):
        for i in range(n):
            p, q = np.array([np.cos(a[i]), np.sin(a[i])]) * rr, np.array([np.cos(a[i + 1]), np.sin(a[i + 1])]) * rr; L = np.linalg.norm(q - p); e = Body(); panel(L, z0, z1, [(L / 2, *w)], b=e, seed=i); window(e, L / 2, *w, seed=i); balustrade(e, (0, .1), (L, .1), z1 + .2, z1 + .2, piers=False, tall=.8); d = unit(q - p); b.join(e, rot(np.arctan2(d[1], d[0])), (*p, 0))
            if rr > 9: u, v = p * .52, q * .52; slates(b, (*p, 9.7), (*q, 9.7), (*v, 12.9), (*u, 12.9), seed=i)
            else: slates(b, (*p, 21.5), (*q, 21.5), (0, .1, 31.4), (0, .1, 31.4), seed=i)
    for t in a[1:-1]:
        o = np.array([np.cos(t), np.sin(t)]); q = Body()
        for z0, z1, w in ((-FOOT, 3., 2.6), (3., 8., 2.1), (8., 13.5, 1.6)): panel(.6, z0, z1, s0=-.6, y=-w, b=q, seed=int(z0) + 9); s = panel(w + .3, z0, z1, seed=5); q.join(s, rot(np.pi / 2), (.6, -w, 0)); q.join(s, rot(-np.pi / 2), (-.6, .3, 0)); lay(q, [(0, -w + .28, z1 + .12)], (.68, .5, .15), np.array([[1, 0, 0], [0, .9, -.43], [0, .43, .9]]), .5)
        pinnacle(q, 0, -.9, 13.6, 5., 1.); f = np.linspace(0, 1, 9); P = np.c_[0 * f, -.5 + 5.8 * f, 11.6 + 6.4 * np.sin(f * 1.45) / np.sin(1.45)]; beam(q, P[:-1], P[1:], .55, .5, up=(1, 0, 0), col=.45); T = np.c_[0 * f, -.5 + 5.8 * f, 13.7 + 5.4 * f]; beam(q, T[:-1], T[1:], .6, .3, up=(1, 0, 0), col=.5); beam(q, P[1:-1], T[1:-1], .3, .3, up=(1, 0, 0), col=.43); b.join(q, rot(t + np.pi / 2), (*(o * 11), 0))
    return b
def church_body():      # what is not repeated: front, arms, the floor of the choir
    b = Body(); b.join(front(), np.eye(3), (-4.4, 0, 0)); transept(b, 1); transept(b, -1)
    for s in (-1, 1): e = Body(); panel(5.4, -FOOT, 9.4, b=e, seed=2); b.join(e, np.eye(3), (-11.4 if s < 0 else 6., 8.6, 0))
    return b
def hall(seed, L=14., W=8.4, h=8.2, foot=1., lit=True):      # a long house of the same stone, steep slates; x along it
    b = Body(); n = int(L / 3.4); s = L / n; rise = W * .72
    for e in (0, 1):
        q = Body(); holes = [(s * (i + .5), .62, 4.3, 6.2) for i in range(n)] + [(s * (i + .5), .5, 1.1, 2.6) for i in range(n) if i != 1 or e] + ([(s * 1.5, .8, -.1, 2.)] if not e else []); panel(L, -foot, h, holes, b=q, seed=seed + e); [window(q, *k, lights=2 if k[1] > .6 else 1, seed=seed + i) for i, k in enumerate(holes) if k[1] < .7]
        if not e: ring_(q, s * 1.5, .8, 0, 2., 0., n=7, big=.3)
        for i in range(n + 1): x = np.clip(s * i, .35, L - .35); [panel(x + .35, z0, z1, s0=x - .35, y=-o, th=.35, b=q, seed=i, bl=(.4, .7)) for z0, z1, o in ((-foot, 3.6, .8), (3.6, 7., .45))]; lay(q, [(x, -.5, 3.7), (x, -.25, 7.1)], (.42, .42, .1), np.array([[1, 0, 0], [0, .9, -.43], [0, .43, .9]]), .5)
        for z in (3.7, h + .1): m, l = fill(0, L, np.random.RandomState(3), .8, 1.3); lay(q, np.c_[m, np.full(len(m), -.05), np.full(len(m), z)], np.c_[l * .99, np.full(len(m), .2), np.full(len(m), .12)], col=.5)
        b.join(q, rot(np.pi * e), (0, -W / 2, 0) if not e else (L, W / 2, 0))
        g = Body(); f = lambda z: (max(0, (z - h) / rise * W / 2), W - max(0, (z - h) / rise * W / 2)); panel(W, -foot, h + rise, [(W / 2, 1., 4.2, 7.4)], span=f, b=g, seed=seed + 5 + e); window(g, W / 2, 1., 4.2, 7.4, lights=3, seed=seed); [beam(g, (W / 2 + k * (W / 2 + .1), .2, h), (W / 2, .2, h + rise + .4), .7, .26, col=.5) for k in (-1, 1)]; pinnacle(g, W / 2, .2, h + rise, 1.8, .4); [pinnacle(g, x, .1, h, 2.4, .5) for x in (0, W)]; b.join(g, rot(-np.pi / 2), (0, W / 2, 0)) if e else b.join(g, rot(np.pi / 2), (L, -W / 2, 0))
    slates(b, (.1, -W / 2 - .3, h - .1), (L - .1, -W / 2 - .3, h - .1), (L - .1, 0, h + rise), (.1, 0, h + rise), seed=seed); slates(b, (L - .1, W / 2 + .3, h - .1), (.1, W / 2 + .3, h - .1), (.1, 0, h + rise), (L - .1, 0, h + rise), seed=seed + 1); m, l = fill(0, L, np.random.RandomState(4), .5, .8); lay(b, np.c_[m, 0 * m, np.full(len(m), h + rise + .06)], np.c_[l * .97, np.full(len(m), .12), np.full(len(m), .1)], col=.3); return b

def climb(s):      # the stair tower beside the front: from the outer court to the terrace, over a bridge into the front tower and the gallery with the organ, on up to the arches under its spire
    low = (EAST if s > 0 else WEST) - .2 - TERR; k0, n = (2, 6) if s > 0 else (3, 5); return stair_tower(7.6, low, k0, ((0., n), (7.92, 5), (17.0, 5)), ((1, 2 if s > 0 else 3, low), (0, 0, 0.), (3, 1, 7.92)), 14., 11.4, seed=3 + s, flip=s < 0, blind=((0, -.5),), bridge=(7.92, 4.9))
def turret(s):      # the stair turret in the corner between choir and apse: from the outer court to a floor above the roofs of the aisles
    low = (EAST if s > 0 else WEST) - .2 - TERR; n = 21 if s > 0 else 20; return stair_tower(6., low, 2, ((13.6, n),), ((1, 2, low),), 11., 11.4, seed=13 + s, flip=s < 0, blind=((3, 9.4),), bell=4.8)
def torch():      # an iron ring on a wall with a torch in it, along +x
    b = Body(); b.beam('iron', (0, 0, 0), (.24, 0, .02), .04, .05, (.1, .1, .1)); a = np.linspace(0, 6.2832, 11); b.tube('iron', np.c_[.3 + np.cos(a) * .06, np.sin(a) * .06, np.full(11, .03)], np.full(11, .012), (.1, .1, .1), 5); limb(b, 'timber', [(.27, 0, -.28), (.31, 0, .05), (.34, 0, .3)], [.022, .03, .036], 9, WOOD, .06, end=True); q = Body(); limb(q, 'timber', [(.33, 0, .24), (.345, 0, .34), (.35, 0, .42)], [.05, .06, .035], 9, (.1, .08, .07), .2, end=True); q.p['than'] = q.p.pop('timber') + q.p.pop('cut', []); b.join(q); [fire_mesh(b, (.35 + .025 * np.cos(i * 2.1), .025 * np.sin(i * 2.1), .36), .13 - .02 * i, .34 - .06 * i) for i in range(3)]; return b
# ---- the graveyard ----
def plate(b, prof, t, stuff='gothic', col=.42, pos=(0, 0, 0), M=np.eye(3), e=.03):      # an outline (x, z) cut out of a slab t thick, its edge dulled
    p = np.asarray(prof, float); n = len(p); c = p.mean(0); q = c + (p - c) * (1 - e / np.linalg.norm(p - c, axis=1).mean()); L = [np.c_[q[:, 0], np.full(n, -t / 2), q[:, 1]], np.c_[p[:, 0], np.full(n, -t / 2 + e), p[:, 1]], np.c_[p[:, 0], np.full(n, t / 2 - e), p[:, 1]], np.c_[q[:, 0], np.full(n, t / 2), q[:, 1]]]; V = np.vstack(L + [[(c[0], -t / 2, c[1]), (c[0], t / 2, c[1])]]); i = np.arange(n); j = (i + 1) % n; F = [np.c_[np.full(n, 4 * n), i, j], np.c_[np.full(n, 4 * n + 1), 3 * n + j, 3 * n + i]] + [np.vstack([np.c_[k * n + i, (k + 1) * n + j, k * n + j], np.c_[k * n + i, (k + 1) * n + i, (k + 1) * n + j]]) for k in range(3)]; F = np.vstack(F)
    f = F[0]; F = F if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])[1] < 0 else F[:, ::-1]; V = V + khoi.R.normal(size=V.shape) * .004; b.tris(stuff, V @ np.asarray(M).T + pos, F, np.array([1.03, 1., .95]) * col * khoi.R.uniform(.9, 1.1)); return b
def runes(b, x0, x1, zs, y):      # lines of worn letters
    for z in zs: m, l = fill(x0, x1, khoi.R, .05, .16); k = khoi.R.rand(len(m)) < .78; lay(b, np.c_[m, np.full(len(m), y), np.full(len(m), z)][k], np.c_[l * .8, np.full(len(m), .012), np.full(len(m), .018)][k], col=.26, e=.004, wob=.004)
def cross_(b, z, h, w, t=.13, ring=0., y=0.): lay(b, [(0, y, z + h / 2), (0, y, z + h * .68)], [(t * .62, t / 2, h / 2), (w / 2, t / 2, t * .62)], col=.46); [lay(b, [(s * w / 2, y, z + h * .68)], (t * .3, t * .62, t * .95), col=.48) for s in (-1, 1)]; lay(b, [(0, y, z + h)], (t * .95, t * .62, t * .3), col=.48); a = np.linspace(0, 2 * np.pi, 17); c = np.c_[np.cos(a) * ring, 0 * a + y, z + h * .68 + np.sin(a) * ring]; ring and beam(b, c[:-1], c[1:], t * .7, t * .6, up=(0, 1, 0), col=.45)
def tomb(kind):      # faces -y
    b = Body(); a = np.linspace(0, np.pi, 11); w = .42
    if kind in (0, 5): p = np.vstack([[(-w, -.4), (-w, .82)], np.c_[-np.cos(a) * w * .8, .9 + np.sin(a) * .34][1:-1], [(w, .82), (w, -.4)]])[::-1]
    if kind == 5: p = np.array([(w, -.4), (w, .34), (.21, .52), (.08, .43), (-.1, .72), (-.25, .66), (-w, .88), (-w, -.4)])
    if kind == 1: q = bow(w, .72, 7); p = np.vstack([[(w, -.4)], q[::-1], [(-w, -.4)]])
    if kind in (0, 1, 5): plate(b, p, .17); lay(b, [(0, 0, .04)], (w + .13, .2, .1), col=.4); runes(b, -.27, .27, (.62, .53, .44) if kind != 5 else (.28, .19), -.088); kind == 5 and plate(b, [(.3, 0), (.34, .5), (0, .62), (-.35, .4), (-.3, .02)], .16, pos=(.12, -.72, .07), M=np.array([[.9, .43, 0], [-.43, .9, 0], [0, 0, 1.]]) @ np.array([[1, 0, 0], [0, .05, -1], [0, 1, .05]]))
    if kind == 0: lay(b, [(0, -.09, .95), (0, -.09, 1.0)], [(.03, .02, .15), (.10, .02, .028)], col=.5, e=.008)
    if kind == 2: lay(b, [(0, 0, .1), (0, 0, .34)], [(.44, .34, .14), (.31, .24, .12)], col=.42); cross_(b, .44, 1.5, .78, .17, .27)
    if kind == 3: lay(b, [(0, 0, .1), (0, 0, .32), (0, 0, .52)], [(.62, .62, .13), (.46, .46, .11), (.32, .32, .1)], col=.42); cross_(b, .6, 2.1, 1.02, .2)
    if kind == 4: lay(b, [(0, 0, .15), (0, 0, .55), (0, 0, .92)], [(.5, .5, .2), (.36, .36, .28), (.43, .43, .06)], col=.43); k = np.linspace(0, 1, 5); z = .98 + 1.9 * k; q = .27 - .1 * k; lay(b, np.c_[0 * k[1:], 0 * k[1:], (z[1:] + z[:-1]) / 2], np.c_[q[1:], q[1:], np.diff(z) / 2 * 1.02], col=.45); lay(b, [(0, 0, 2.93)], (.13, .13, .12), rot(.78), .5); runes(b, -.25, .25, (.66, .56, .46), -.37)
    if kind == 6: lay(b, [(0, 0, .12)], (.62, 1.2, .16), col=.4); [lay(b, [(s * .46, t * .98, .5)], (.09, .09, .24), col=.46) for s in (-1, 1) for t in (-1, 1)]; lay(b, [(0, 0, .5)], (.42, .95, .22), col=.36); lay(b, [(.03, .02, .82)], (.64, 1.24, .1), rot(.04), .47); lay(b, [(0, .1, .95), (0, .32, .96)], [(.07, .62, .04), (.3, .07, .04)], rot(.04), .5)
    return b
def grave(kind):      # 0 a heap of fresh earth before a stone, 1 an open one: kerb, dark, its slab pushed aside
    b = Body(); rs = np.random.RandomState(kind + 60)
    if not kind:
        for i in range(26): t = rs.rand(2); put_rock(b, 700 + i % 6, (.34, .3, .17), rot(rs.rand() * 6), ((t[0] - .5) * .75, -(t[1]) * 1.75, .02), (.40, .34, .28), n=9, cuts=5)
        b.p['soil'] = b.p.pop('rock'); return b
    b.box('dark', (0, -1., .1), (.44, .98, .03), (.012, .011, .01)); [lay(b, [(s * .56, -1., .12)], (.12, 1.12, .2), col=.42) for s in (-1, 1)]; [lay(b, [(0, y, .12)], (.46, .12, .2), col=.42) for y in (.02, -2.02)]; lay(b, [(.62, -1.25, .4)], (.6, 1.08, .075), rot(.24) @ np.array([[.93, 0, -.36], [0, 1, 0], [.36, 0, .93]]).T, .45); [b.beam('iron', (.1 * i - .3, -1.6 + .2 * i, .2), (.1 * i - .25, -1.3 + .2 * i, .27), .04, .03, (.42, .40, .34)) for i in range(4)]; return b
def ironfence(L=3.2):      # a stone pier and the railing to the next one, along +x
    b = Body(); lay(b, [(0, 0, .1), (0, 0, .85), (0, 0, 1.66)], [(.36, .36, .4), (.27, .27, .75), (.36, .36, .07)], col=.44); lay(b, [(0, 0, 1.84)], (.2, .2, .14), rot(.0), .5); m, l = fill(.27, L - .27, np.random.RandomState(1), .6, 1.); lay(b, np.c_[m, 0 * m, np.full(len(m), .1)], np.c_[l * .985, np.full(len(m), .17), np.full(len(m), .3)], col=.42); c = (.10, .10, .11)
    for z in (.62, 1.42): b.box('iron', (L / 2, 0, z), (L / 2 - .25, .018, .025), c)
    for i, x in enumerate(np.arange(.4, L - .3, .165)): h = 1.72 if i % 2 else 1.56; b.beam('iron', (x, 0, .36), (x, 0, h), .026, .026, c); b.beam('iron', (x, 0, h - .02), (x, 0, h + .13), .055, .014, c); b.box('iron', (x, 0, h - .02), (.03, .03, .012), c)
    return b
def lych():      # the graveyard's gate: two tall piers with stone crows, an iron arch between, its leaves open; along x, 4 m to walk through
    b = Body(); c = (.10, .10, .11)
    for s in (-1, 1):
        z = 0.
        for k in range(8): lay(b, [(s * 2.55, 0, z + .24)], (.52 if k else .66, .52 if k else .66, .24), rot(khoi.R.normal() * .01), .43); z += .48
        lay(b, [(s * 2.55, 0, z + .06), (s * 2.55, 0, z + .22)], [(.72, .72, .1), (.58, .58, .08)], col=.5); crow(b, (s * 2.55, .1, z + .3), 1.15, .8, up=.7); [lay(b, [(s * 2.55, y, 2.4)], (.2, .03, .42), col=.36) for y in (-.53, .53)]
        q = Body(); [q.beam('iron', (x, 0, .12), (x, 0, 2.2 + .55 * np.sin(x / 1.9 * 1.4)), .03, .03, c) for x in np.arange(.08, 1.95, .19)]; [q.box('iron', (.98, 0, z_), (.95, .02, .03), c) for z_ in (.25, 1.25, 2.05)]; [q.beam('iron', (x, 0, 2.2 + .55 * np.sin(x / 1.9 * 1.4)), (x, 0, 2.36 + .55 * np.sin(x / 1.9 * 1.4)), .06, .015, c) for x in np.arange(.08, 1.95, .19)]; b.join(q, rot((np.pi / 2 - .28) if s < 0 else (np.pi / 2 + .18)), (s * 2.02, .1, 0))
    for g in (0., .42): l = bow(2.05, 3.5, 11, 1.2, g); v = np.c_[l[:, 0], 0 * l[:, 0], l[:, 1]]; b.beam('iron', v[:-1], v[1:], .05, .05, c)
    l, o = bow(2.05, 3.5, 11, 1.2, 0.), bow(2.05, 3.5, 11, 1.2, .42); [b.beam('iron', (l[i, 0], 0, l[i, 1]), (o[i + (1 if i % 2 else -1) if 0 < i < len(l) - 1 else i, 0], 0, o[i, 1]), .03, .03, c) for i in range(len(l))]; m = l[len(l) // 2]; b.beam('iron', (0, 0, m[1] + .4), (0, 0, m[1] + 1.35), .05, .05, c); b.beam('iron', (-.26, 0, m[1] + 1.02), (.26, 0, m[1] + 1.02), .05, .05, c); return b
def crypt(seed, W=4.4, D=5.6, h=3.5):      # a small house of the dead, looks to -y
    b = Body(); rise = 2.5; f = lambda z: (max(0., (z - h) / rise * W / 2), W - max(0., (z - h) / rise * W / 2)); g = panel(W, -.6, h + rise - .1, [(W / 2, .72, -.1, 1.75)], span=f, seed=seed, bh=.36, bl=(.45, .85)); door(g, W / 2, .28, 0, .72, 1.75, (.16, .15, .15)); ring_(g, W / 2, .74, 0, 1.75, 0., n=8, big=.3); ring_(g, W / 2, 1.02, 0, 1.75, -.12, n=8, big=.22); cross_(g, 3.35, 1.15, .62, .14, .2, y=-.08); [beam(g, (W / 2 + s * (W / 2 + .12), .12, h - .05), (W / 2, .12, h + rise + .15), .62, .2, col=.5) for s in (-1, 1)]; b.join(g, np.eye(3), (-W / 2, -D / 2, 0)); k = panel(W, -.6, h + rise - .1, span=f, seed=seed + 1, bh=.36); b.join(k, rot(np.pi), (W / 2, D / 2, 0))
    for s in (-1, 1): w = panel(D, -.6, h, [(D * .3, .26, 1.3, 2.2), (D * .7, .26, 1.3, 2.2)], seed=seed + 2, bh=.36); [window(w, D * t, .26, 1.3, 2.2, lights=1, seed=seed) for t in (.3, .7)]; [lay(w, [(x, -.18, z)], (.24, .2, .34), col=.45) for x in (.24, D / 2, D - .24) for z in np.arange(-.3, 2.8, .7)]; b.join(w, rot(s * np.pi / 2), (s * W / 2, -s * D / 2, 0))
    slates(b, (-W / 2 - .22, D / 2, h - .1), (-W / 2 - .22, -D / 2, h - .1), (0, -D / 2, h + rise), (0, D / 2, h + rise), (.36, .36, .37), .55, .45, seed=seed); slates(b, (W / 2 + .22, -D / 2, h - .1), (W / 2 + .22, D / 2, h - .1), (0, D / 2, h + rise), (0, -D / 2, h + rise), (.36, .36, .37), .55, .45, seed=seed + 1)
    [pinnacle(b, s * W / 2, y * D / 2, h - .3, 1.9, .42) for s in (-1, 1) for y in (-1, 1)]; [lay(b, [(0, -D / 2 - .35 - .32 * i, .24 - .16 * i)], (1.1 + .2 * i, .4, .09), col=.46) for i in range(3)]; crow(b, (0, -D / 2 + .15, h + rise + .2), .8, .9); return b
def candles(seed):      # wax that ran down, small flames
    b = Body(); rs = np.random.RandomState(seed)
    for i in range(9): a, k, h = rs.rand() * 6.28, .3 * np.sqrt(rs.rand()), rs.uniform(.06, .26); x, y = np.cos(a) * k, np.sin(a) * k; limb(b, 'wax', [(x, y, 0), (x, y, .02), (x, y, h)], [.055, .034, .03], 9, (.72, .64, .48), .12, end=True); wick(b, (x, y, h), .03)
    return b
def crowbird(kind):      # the living ones: 0 sits, 1 about to rise
    b = Body(); crow(b, (0, 0, 0), .33, (.05, .85)[kind], 'feather', .05, up=(-.35, .8)[kind]); return b
def flock(n=15):      # crows that wheel round the spires. colour: r its own time, g how far out on the wing
    b = Body(); rs = np.random.RandomState(12)
    for i in range(n):
        a, k, z, u = rs.rand() * 6.28, rs.uniform(11, 27), rs.uniform(-6, 9), rs.rand(); t = np.array([-np.sin(a), np.cos(a), 0]); o = np.array([np.cos(a), np.sin(a), 0]); c = o * k + [0, 0, z]; q = lambda f, s, h: c + t * f + o * s + [0, 0, h]; V = [q(.62, 0, 0), q(.1, .12, .05), q(.1, -.12, .05), q(-.45, .1, 0), q(-.45, -.1, 0), q(-.72, .16, 0), q(-.72, -.16, 0)]; F = [(0, 1, 2), (1, 3, 2), (2, 3, 4), (3, 5, 4), (4, 5, 6)]; g = [0] * 7
        for s in (-1, 1): e = len(V); V += [q(.22, s * .08, .03), q(-.28, s * .08, .02), q(.30, s * .62, .10), q(-.22, s * .58, .08), q(.05, s * 1.18, .06), q(-.30, s * 1.02, .05)]; F += [(e, e + 1, e + 2), (e + 1, e + 3, e + 2), (e + 2, e + 3, e + 4), (e + 3, e + 5, e + 4)]; g += [0, 0, .5, .5, 1., .9]
        b.tris('flock', np.array(V), np.array(F), np.c_[np.full(len(V), u), g, np.full(len(V), .5)])
    return b
def gnarl(seed, H=8.):      # an old bare tree, twisted
    b = Body(); rs = np.random.RandomState(seed); g = (.30, .27, .25)
    def go(p, d, L, w, k):
        n = max(5, int(L * 3)); l = [np.array(p, float)]; d = unit(np.array(d, float))
        for i in range(n): d = unit(d + rs.normal(size=3) * (.20 + .03 * k) + [0, 0, .05 if k else .1]); l.append(l[-1] + d * L / n)
        l = np.array(l); e = np.linspace(1, .45 if k < 4 else .1, n + 1) * w
        if not k: e = e * (1 + 1.0 * np.exp(-np.linspace(0, H * .5, n + 1) * 2.2))
        limb(b, 'bark', l, e, (18, 12, 8, 6, 5)[k], g, .10 if k < 2 else .03, end=True)
        if k < 4:
            for i in range((5, 4, 4, 3)[k]): t = int(n * rs.uniform(.42 if not k else .3, 1.)); dd = unit(l[min(t + 1, n)] - l[max(t - 1, 0)]); s = rs.normal(size=3); s = unit(s - dd * (s @ dd)); go(l[t], dd * .55 + s * .95 + [0, 0, .12], L * rs.uniform(.45, .72), e[t] * rs.uniform(.5, .7), k + 1)
    go((0, 0, -.2), (rs.normal() * .18, rs.normal() * .18, 1), H * .5, H * .042, 0)
    for i in range(6): a = i * 1.05 + rs.rand() * .4; t = np.linspace(0, 1, 6); limb(b, 'bark', np.c_[np.cos(a + t * .4) * (.15 + t * H * .17), np.sin(a + t * .4) * (.15 + t * H * .17), .42 * (1 - t) ** 2 * 1.3 - .16 * t], np.linspace(.2, .05, 6) * H / 8, 8, g, .08)
    return b

# ---- what is made, where it stands ----
BODY = dict(**{'lua_%d' % i: (blaze, i) for i in range(4)}, tia=(sparks,), q_court=(court,), q_terraces=(terraces,), q_seal=(seal,), q_church=(church_body,), q_bay=(nave_bay,), q_bay_end=(nave_bay, None, 5.5, True, False), q_apse=(apse,), q_crossing=(crossing,), q_tower=(square_tower, 8.4, 34., 17., 11.4, ((3.2, .55, 3.4),), 0, 8, True, 3, 3.4, {1: ((6.3, .52, 7.92, 9.54),), 3: ((2.1, .52, 7.92, 9.54),)}, (7.92,)), q_climb_e=(climb, 1), q_climb_w=(climb, -1), q_turret_e=(turret, 1), q_turret_w=(turret, -1), q_torch=(torch,), q_spire_1=(square_tower, 3.2, 12., 8., 7., ((3.2, .55, 3.4),), 3, 8, True, 2, 2.4), **{'q_drum_%02d' % i: (corner, i) for i in range(len(RING))},
    q_wood=(wood_bridge, 22.5, 4.2, 15.), q_bridge_0=(stone_bridge, 22.42, 4.4, .8, 20., 2), q_bridge_1=(stone_bridge, 23.7, 4.4, 0., 20., 3), q_bridge_2=(stone_bridge, 22.71, 4.4, -.1, 18., 2), q_hall_0=(hall, 4), q_hall_1=(hall, 9, 11., 7., 6.6), q_braz_0=(brazier, True), q_braz_1=(brazier, False), q_lych=(lych,), q_fence=(ironfence,), q_flock=(flock,), **{'q_wall_%d' % i: (walls, i) for i in range(4)}, **{'q_col_%d' % i: (crow_column, i) for i in range(3)}, **{'q_banner_%d' % i: (banner_, i) for i in range(2)}, **{'q_statue_%d' % i: (statue, i) for i in range(2)}, **{'q_tomb_%d' % i: (tomb, i) for i in range(7)}, **{'q_grave_%d' % i: (grave, i) for i in range(2)}, **{'q_crypt_%d' % i: (crypt, 3 + i, 4.4 - .8 * i, 5.6 - 1.2 * i, 3.5 - .4 * i) for i in range(2)}, **{'q_candle_%d' % i: (candles, i) for i in range(3)}, **{'q_crow_%d' % i: (crowbird, i) for i in range(2)}, **{'q_gnarl_%d' % i: (gnarl, 5 + i, 7. + 1.6 * i) for i in range(3)})
def q_make(name):
    if name.startswith('gorge_'): return gorge_wall(int(name[6:]))
    import trong; fn, *a = {**BODY, **trong.BODY}[name]; return fn(*a)
YARDF = np.array([(-24, 174.6), (28, 174.6), (28, 199.6), (-24, 199.6)], float)      # the fence of the graveyard
def stand(put, lamp, lamps, fires, windows, burns, trees_, lie, R):
    C = lambda n, u, v, z, a=0., k=1., t=0.: put(n, u + CC[0], v + CC[1], a, k, 0., t, z); hy = lambda p: np.hypot(p[0], p[1])
    for n in ('court', 'terraces', *['wall_%d' % i for i in range(4)]): C('q_' + n, 0, 0, 0)
    C('q_seal', 0, 0, ARENA + .02); C('q_church', 0, 25, TERR); [C('q_tower', s * 8.6, 29.2, TERR) for s in (-1, 1)]; C('q_crossing', 0, 55.7, TERR + 21.2); C('q_apse', 0, 66.7, TERR)
    for v in (33.6, 39.1, 44.6, 61.2): C('q_bay' if v < 60 else 'q_bay_end', -11, v + 5.5, TERR, -np.pi / 2); C('q_bay', 11, v, TERR, np.pi / 2)
    for n, s in (('e', 1), ('w', -1)): C('q_climb_' + n, s * 21.5, 29.1, TERR); C('q_turret_' + n, s * 13.4, 68.9, TERR)
    glim = lambda u, v, z, p=9., r=7.: fires.append([u + CC[0], v + CC[1], z, p, r, 2900.]); [(glim(s * (21.5 + x), 29.1 + y, TERR + z), C('q_torch', s * (21.5 + x), 29.1 + y, TERR + z - .25, t if s > 0 else np.pi - t)) for s in (-1, 1) for x, y, z, t in ((1.66, 0, -6.6, 0.), (-1.66, 0, 2.2, np.pi), (0, 1.66, 7.6, np.pi / 2), (1.66, 0, 12.6, 0.))]; [(glim(s * (13.4 + x), 68.9 + y, TERR + z), C('q_torch', s * (13.4 + x), 68.9 + y, TERR + z - .25, t if s > 0 else np.pi - t)) for s in (-1, 1) for x, y, z, t in ((1.1, 0, -6.4, 0.), (0, 1.1, 1.8, np.pi / 2), (1.1, 0, 8.6, 0.))]; [glim(s * 8.6, 29.2, TERR + 11., 14., 8.) for s in (-1, 1)]
    C('q_hall_0', -54, 34, WEST, .22); C('q_hall_1', 36, 32, EAST, -.1); C('q_hall_1', -40, 56, WEST, .9); C('q_hall_0', 40, 6, EAST, 1.75, .9); [C('q_spire_1', *(np.array(p) + rot(t)[:2, :2] @ np.array(o)), z, t) for p, t, o, z in (((-54, 34), .22, (-1.15, -2.95), WEST), ((36, 32), -.1, (-1.15, -2.6), EAST + .4), ((40, 6), 1.75, (-1.05, 2.7), EAST + .4), ((-40, 56), .9, (-1.15, 2.6), WEST))]
    for i, p in enumerate(RING): k, _, _, fl, _, w = corner_plan(i); C('q_drum_%02d' % i, *p, fl)
    for i in (0, 1, 11, 18): p = RING[i]; fl = corner_plan(i)[3]; C('q_braz_1', *p, fl, i, .7); burns.append([p[0] + CC[0], p[1] + CC[1], fl + 1.0, 2, .7, False]); fires.append([p[0] + CC[0], p[1] + CC[1], fl + 1.6, 16., 8.])
    a = lambda p: np.arctan2(p[1][1] - p[0][1], p[1][0] - p[0][0]); C('q_wood', *F1[0], LOWER, a(F1)); C('q_bridge_0', *W1[0], MID, a(W1)); C('q_bridge_1', *W2[0], WEST, a(W2)); C('q_bridge_2', *E1[0], YARD, a(E1))
    # the arena: nine stone crows about it, fires, banners
    for i in range(9): t = -.42 + i * (np.pi + .84) / 8; C('q_col_%d' % (i % 3), np.cos(t) * 12.7, np.sin(t) * 12.7, ARENA, t - np.pi / 2)
    fire_ = lambda u, v, z, k=0, s=1.: (C('q_braz_%d' % k, u, v, z, u * 3., s), fires.append([u + CC[0], v + CC[1], z + (1.75 if k == 0 else 2.) * s, 60. if k == 0 else 26., 19. if k == 0 else 12.]), burns.append([u + CC[0], v + CC[1], z + (1.12 if k == 0 else 1.42) * s, 1 if k == 0 else 2, s, k == 0]))
    for u, v in ((-9.6, -11.6), (9.6, -11.6), (-17.6, 18.6), (17.6, 18.6)): fire_(u, v, ARENA if v < 0 else TERR)
    for s in (-1, 1): fire_(s * 4.6, 21.6, TERR, 0, 1.1); fire_(s * 4.2, -19.6, MID); [fire_(x + s * 4.3, -43.2 + 1.9, MID, 1) for x in (-8, 14)]; fire_(s * 18., -24.4, MID, 0, .9); [C('q_banner_%d' % (i % 2), s * u, -17.02, ARENA - .55, 0., 1.05) for i, u in enumerate((3.4, 6.2, 9.6))]; C('q_statue_0', s * 2.6 - 0, -20.6, MID, 0., .9); C('q_statue_1', s * 11.6, 22.8, TERR, 0., 1.1)
    for u, v, z in ((-14.6, -68.6, LOWER + .5), (-5.4, -68.6, LOWER + .5)): 0
    for u, v, z in ((-14, -57, LOWER), (0, -57, LOWER), (17, -54, LOWER), (-30, -52, LOWER), (-37, -22, MID), (30, -22, MID), (50, -30, YARD), (-36, 6, WEST), (-55, 12, WEST), (44, -10, EAST), (32, 22, EAST), (-30, 22, WEST), (-44, 44, WEST), (54, 24, EAST)): fire_(u, v, z, 1)
    for u, v, z, t in ((-20, -60, LOWER, .4), (6, -60, LOWER, -.3), (-24, -38, MID, .2), (2, -31, MID, 0.), (-2.4, -31, MID, 0.), (24, -37, MID, -.3), (-34, -7, WEST, .8), (36, -14, EAST, -.8)): C('q_statue_%d' % (int(abs(u)) % 2), u, v, z, t)
    for i in range(46):      # the dead who were laid inside the walls
        s = -1 if i % 2 else 1; u, v = s * R.uniform(31, 60), R.uniform(12, 66)
        if inside(RING * .9, at(u), at(v))[0] and all(np.hypot(u - p, v - q) > w for p, q, w in ((-47, 35, 10), (42, 32, 8.5), (-37, 60, 7), (39, 13, 8), (32, 22, 2), (54, 24, 2), (-44, 44, 2), (-30, 22, 2), (-26.6, 42, 3), (26.6, 42, 3), (-21.5, 29, 7), (21.5, 29, 7), (13.4, 69, 6.5), (-13.4, 69, 6.5))): C('q_tomb_%d' % R.choice([0, 1, 2, 3, 5]), u, v, (WEST if u < 0 else EAST) - .3, R.normal() * .25, R.uniform(.95, 1.25), R.normal() * 5)
    import trong; trong.stand(C, fires, windows, burns, R)
    # the graveyard
    X, Y = GRAVE; put('q_lych', 7.8, 174.6, .06, 1.); taken = [(17.6, 195., 5.), (-16.6, 184., 5.), (20.5, 180.6, 4.4), (-17.5, 196.6, 3.6)]; put('q_crypt_0', 17.6, 195., -.25, 1., -.1); put('q_crypt_0', -16.6, 184., 1.45, 1., -.1); put('q_crypt_1', 20.5, 180.8, -1.9, 1., -.1); put('q_crypt_1', -17.5, 197., .3, 1., -.1); way = lambda x, y: min(dist(l, at(x), at(y))[0][0] for l in NW)
    for j, (x, y) in enumerate((( 1.6, 181.2), (11., 193.), (-9.5, 189.))): put('q_gnarl_%d' % j, x, y, j * 2., (.9, 1., .8)[j]) if way(x, y) > 1.7 else put('q_gnarl_%d' % j, x + 2.4, y - 1.4, j * 2., .9); taken.append((x, y, 1.9))
    put('q_statue_1', 12.4, 184.4, -.9, 1.1); taken.append((12.4, 184.4, 1.8)); put('q_statue_1', -5.4, 183.4, .7, 1.1); taken.append((-5.4, 183.4, 1.8)); k = 0
    for i, y in enumerate(np.arange(176.8, 199, 2.65)):
        for x in np.arange(-22.4, 27, 1.95):
            x_, y_ = x + R.normal() * .22 + (i % 2) * .8, y + R.normal() * .22
            if way(x_, y_) < 1.75 or any(np.hypot(x_ - p, y_ - q) < w for p, q, w in taken) or R.rand() < .17 or not (-23 < x_ < 27): continue
            n = int(R.choice([0, 0, 0, 1, 1, 2, 2, 3, 4, 5, 5, 6])); put('q_tomb_%d' % n, x_, y_, R.normal() * .13, R.uniform(.92, 1.22), -.05, R.normal() * (6 if n < 6 else 1.5)); e = R.rand(); k += 1
            if e < .13 and n < 6: put('q_grave_0', x_, y_ - .3, 0, R.uniform(.9, 1.1), -.04)
            elif e < .19 and n < 6: put('q_grave_1', x_, y_ - .45, 0, 1., -.05)
            elif e < .42: put('q_candle_%d' % (k % 3), x_ + .1, y_ - .42, e * 20, 1.)
            if .55 < e < .66 and n in (0, 1, 2, 3, 4): put('q_crow_%d' % (k % 5 == 0), x_, y_, e * 40, 1.1, {0: 1.2, 1: 1.18, 2: 1.93, 3: 2.75, 4: 3.05}[n] * 1.02)
    for a_, b_ in zip(YARDF, np.roll(YARDF, -1, 0)):      # its railing, open where the paths go through
        L = np.linalg.norm(b_ - a_); m = int(round(L / 3.2)); d = (b_ - a_) / m
        for i in range(m):
            p = a_ + d * i; q = p + d / 2; w = way(*q); gate = 3.4 if abs(q[1] - 174.6) < .1 else 2.3
            if w > gate: h = [float(lie(at(v[0]), at(v[1]))[0]) for v in (p, p + d)]; put('q_fence', *p, np.arctan2(d[1], d[0]), np.hypot(*d) / 3.2, 0, np.degrees(np.arctan2(h[1] - h[0], 3.2)), z=h[0])
    for x, y, t in ((4.4, 172.2, .3), (11.4, 171.8, 2.6), (5.4, 187.6, 3.4), (-9.6, 196.4, 1.2), (24.4, 188.6, 2.2), (-21., 191.4, 1.), (-13.4, 205.2, .2), (-6.6, 205.2, 2.9), (-60, 260.6, 1.4), (-86, 306, .4), (60, 227.4, 2.8), (-50, 201, 1.8), (46, 199, 1.)): lamp(x, y, t)
    # bones of the land: thorn trees, rocks, forgotten stones, things that wars left
    g = R.uniform([-134, 156], [134, 412], (5200, 2)); x, y = g.T; dn = shore_in(x, y); de, _ = dist(EDGE, x, y); de = np.where(inside(RING + CC, x, y), -1, de); dw = np.min([dist(l, x, y)[0] for l in NW], 0); h = lie(x, y); sl = np.hypot(lie(x + .7, y) - h, lie(x, y + .7) - h) / .7; yard = (np.abs(x - 2) < 28) & (np.abs(y - 187) < 15); free = (dn > 4) & (de > 19) & (dw > 3.) & ~yard & (np.hypot(x, y) > 161); l = []
    for i in np.flatnonzero(free & (sl < .8)):
        if len(l) > 150: break
        if all(np.hypot(x[i] - p, y[i] - q) > 6.5 for p, q in l): l.append((x[i], y[i])); e = R.rand(); (put('q_gnarl_%d' % R.randint(3), x[i], y[i], e * 60, R.uniform(.7, 1.25), -.15) if e < .30 else trees_.append(dict(kind='snag', x=float(x[i]), y=float(y[i]), z=float(h[i]) - .1, yaw=float(R.rand() * 360), size=float(R.uniform(.55, 1.05)), hue=.5, n=int(R.randint(99)))) if e < .75 else put('rock_%d' % R.randint(3), x[i], y[i], e * 50, R.uniform(1., 2.4), -.2))
    for i in np.flatnonzero(free)[-260:]: put('rock_%d' % R.choice([2, 3, 3, 4, 4, 5]), x[i], y[i], R.rand() * 6, R.uniform(.7, 1.7), -.08)
    for i in np.flatnonzero(free & (sl < .5) & (y < 232))[-46:]: put('q_tomb_%d' % R.choice([0, 1, 2, 5, 5]), x[i], y[i], R.normal() * .5, R.uniform(.9, 1.2), -.12, R.normal() * 11)
    # the photographed cliffs: at the foot of the castle's rock, on the far side of the gorge, along the coast
    [put('gorge_%d' % i, 0, 0, z=0) for i in range(4)]
    for i in range(150):
        j = R.randint(len(EDGE)); p = EDGE[j]; c = CC + (p - CC) * R.uniform(1.09, 1.3); put('rock_%d' % R.choice([0, 1, 1, 2]), *c, R.rand() * 6, R.uniform(.9, 2.3), -.3)
    for x_, y_, z_, q in ((0, 292 + 40, 66, 1.), (-6, 292 - 2, 46, .7), (2, 188, 27, .55)): put('q_flock', x_, y_, 0., q, z=z_)
    for i in range(14): t = R.rand() * 6.28; k_ = R.uniform(1.5, 8.5); C('q_crow_%d' % (i % 4 == 0), np.cos(t) * k_ * 1.5, np.sin(t) * k_ * 1.4 - 2, ARENA + .05, t * 3)
places_cliff = []
