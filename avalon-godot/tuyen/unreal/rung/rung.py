"""The autumn forest with the stone bridge, out of the owner's three pictures: ground (heights, weights), water, everything sculpted, and where all of it stands -> Nguon/. numpy + scipy, no Unreal.
Frame: metres, x right and y away in picture 1, z up; Unreal is (x, -y, z) * 100. Places were solved from the three pictures together (may.json holds the cameras)."""
import json, os, sys, time, zlib
from multiprocessing import Pool
import numpy as np
from scipy.interpolate import splprep, splev
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/..']
import khoi
from khoi import Body, STONE, BOX, unit, fbm, rot
OUT = HERE + '/Nguon'; os.makedirs(OUT, exist_ok=True); N, HALF = 1009, 63.0; R = np.random.RandomState(11)
def smooth(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def n2(x, y, k, o=0.): return fbm(np.stack([np.asarray(x) * k + o, np.asarray(y) * k + o * 1.7, np.full(np.shape(x), o + .5)], -1), 4) - .5
def curve(p, step=.12, close=False):      # a smooth line through the points, evenly spaced
    p = np.asarray(p, float); p = np.vstack([p, p[:1]]) if close else p; t, _ = splprep(p.T, s=0, per=close, k=3); q = np.stack(splev(np.linspace(0, 1, 4000), t), 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; m = max(4, int(l[-1] / step)); u = np.linspace(0, l[-1], m); return np.stack([np.interp(u, l, q[:, i]) for i in range(q.shape[1])], 1)
def inside(poly, x, y):
    c = np.zeros(np.shape(x), bool); p = np.asarray(poly)[:, :2]; q = np.roll(p, -1, 0); y = np.asarray(y); lo, hi = (y.min(), y.max()) if y.size else (0, 0); k = (np.minimum(p[:, 1], q[:, 1]) <= hi) & (np.maximum(p[:, 1], q[:, 1]) > lo)      # only the edges at this height
    for (x0, y0), (x1, y1) in zip(p[k], q[k]):
        if y0 != y1: c ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return c

# ---- the plan ----
ROADS = [curve(q) for q in ([(-66, 31), (-52, 25.5), (-41, 20.5), (-33, 16.4), (-27, 11.4), (-21.2, 4.6), (-16, -1), (-12.4, -3.7), (-8.4, -3), (-4.7, -1.2), (-2.4, 2.1), (-.2, 4.6), (2.1, 7.5), (5.6, 9.1), (9.9, 8.9), (14.4, 11.2), (17.9, 15.5), (21, 21.2), (24.3, 26.2), (29, 33), (37, 41), (50, 50), (64, 60)],
    [(-13.6, -3.4), (-12.3, -7.3), (-13.6, -11), (-16.9, -14.8), (-20.5, -18.6), (-24.5, -22), (-31, -27), (-42, -34), (-54, -40), (-66, -45)], [(-5.2, -1.6), (-3.9, -5.5), (-1.3, -9.4), (1.9, -12), (5.8, -13.9), (8.3, -16), (8.6, -19.5), (7.8, -23.5), (6.9, -29), (5, -37), (3, -48), (4, -66)])]
S0 = [(-22, 66, 4.6, 1.3), (-19.5, 50, 3.6, 1.2), (-17.2, 40.2, 2.7, 1.1), (-15.5, 33.5, 1.9, 1.05), (-12.7, 25.4, 1., 1.), (-9.2, 20.3, .5, .95), (-5.2, 16.4, .15, .9), (-4.2, 13.2, -.05, .85), (-5.4, 10, -.22, .95), (-4.2, 7.6, -.4, .9), (-2, 6, -.55, .85), (-.2, 4.6, -.62, .8), (1.7, 2.5, -.67, .85), (3, -.6, -.7, .95), (3.5, -3.3, -.73, 1.1), (5.4, -5.7, -.75, 1.35), (8.5, -6.5, -.75, 1.6), (12, -6.4, -.75, 2.1), (16.5, -5.8, -.75, 3.)]
STREAM = curve(S0); LEVEL = -.75
LAKE = curve([(13.5, -5), (19, -2.7), (22, .8), (26, 2.4), (32, 2), (40, .5), (47, -4), (49, -11), (45, -17), (38, -19), (31, -16.5), (25.5, -16), (22, -14.2), (19.6, -12), (17.6, -8.6), (13.8, -7.4)], close=True)
BRINK = [('hard', curve([(-4.6, -13), (-1.6, -14.5), (.4, -16.6), (1, -19.5), (.5, -22.8), (-1.7, -25.9), (-4.9, -27.5), (-8.6, -28.8), (-12.6, -31), (-17, -35)])), ('soft', np.array([(-30, -46.), (-34, -30), (-22, -12), (-9, -9.5)]))]
UP = [('hard', curve([(-27.5, 19.6), (-25, 18.2), (-21.6, 16.6), (-18.7, 16.4), (-17.4, 18.5), (-17.4, 22.5), (-17.9, 27), (-20.2, 31.5), (-20.6, 37), (-22.6, 46), (-25.5, 66)])), ('soft', np.array([(-66, 66.), (-66, 46), (-45, 36), (-33, 27)]))]
OAKS = dict(oak=(-9.8, 5.2, 9.6, 1), treeLake=(13, -11.6, 8.2, 2), treeW=(-21.1, -11.7, 7.4, 3), treeN=(3.5, 15.2, 9.2, 4), treeNE=(12.1, 17.6, 9.6, 5), treeE=(22.6, 6.4, 7.8, 6), treeS=(5.3, -23.8, 6.2, 7), treeNW=(-23.4, 21.5, 9, 8), treeFar=(24.8, 23.6, 9, 9), treeOut=(-34.5, 2.5, 7, 10))
at = lambda *p: np.array(p, float)
_T = {}
def dist(line, x, y): k = id(line); _T.setdefault(k, (line, cKDTree(line[:, :2]))); d, i = _T[k][1].query(np.stack([np.ravel(x), np.ravel(y)], 1)); return d.reshape(np.shape(x)), i.reshape(np.shape(x))
def plateau(parts, x, y, w):      # 0 below, 1 on top: steep along the hard part of the edge, a long slope along the soft one
    p = np.vstack([q[:, :2] for _, q in parts]); ins = inside(p, x, y); hard, _ = dist(parts[0][1], x, y); ring = np.vstack([p, p[:1]]); l = np.vstack([np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / .2))) for a, b in zip(ring[:-1], ring[1:])]); d, i = dist(l, x, y); own, _ = dist(parts[0][1], l[:, 0], l[:, 1]); k = np.where(own[i] < .3, .55, w); return np.where(ins, smooth(0, 1, d / k), 0), hard
def ground(x, y, all_=False):
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x * .95, y); rough = n2(x, y, .11) * .9; fine = n2(x, y, .62, 5) * .22 + n2(x, y, 2.3, 9) * .06
    dr = np.min([dist(q, x, y)[0] for q in ROADS], 0); ds, si = dist(STREAM, x, y); zw, hw = STREAM[si, 2], STREAM[si, 3] * (1 + n2(x, y, .5, 3) * .9); dl, _ = dist(LAKE, x, y); dl = np.where(inside(LAKE, x, y), dl, -dl)
    h = rough + smooth(38, 62, r) * (6.5 + 7 * n2(x, y, .06, 7)) - .55 * smooth(-8, -16, y) * smooth(-5, 3, x) * (1 - smooth(36, 55, r)); h = mix(h, -.35, np.exp(-(np.hypot(x - 14.6, y + 25.4) / 6.5) ** 4))
    h = mix(zw + .75 + .3 * rough, h, mix(1, smooth(2.5, 13, ds), smooth(6, 16, y)))      # the land comes down to the stream where it runs out of the hills
    a, _ = plateau(UP, x, y, 9.); h = h + a * (2.9 + n2(x, y, .2, 4) * .8); b, hb = plateau(BRINK, x, y, 4.); h = h + b * 2.35 * np.exp(-(np.maximum(hb - 1.5, 0) / 6.5) ** 2)
    way = np.exp(-(dr / 1.9) ** 4); h = h + fine * (1 - .75 * way) - way * .1 - .085 * np.exp(-((dr - .72) / .17) ** 2) * (.55 + 1.1 * (n2(x, y, .35, 12) + .4))
    t = smooth(.5, 1, ds / (hw + .75)); bed = zw - mix(.32, .55, smooth(8, 0, y)) - .12 * (1 - np.clip(ds / hw, 0, 1)) + n2(x, y, 1.9, 21) * .28; h = np.where(ds < 6, mix(bed, h, t), h)
    h = mix(LEVEL - .12 + (h - LEVEL) * .12, h, np.where(dl > 0, 0, smooth(0, 3.6, -dl + n2(x, y, .5, 31) * 1.6))) - np.where(dl > 0, 1.7 * smooth(0, 8, dl) + .1, 0)
    return (h, dict(dr=dr, ds=ds, hw=hw, dl=dl, r=r, up=a, brink=hb)) if all_ else h
_H = []
def lie(x, y):      # the height of the finished ground, read out of cao.f32
    if not _H: _H.append(np.fromfile(OUT + '/cao.f32', '<f4').reshape(N, N))
    k = (N - 1) / (2 * HALF); return map_coordinates(_H[0], [(HALF - np.asarray(y, float)) * k, (np.asarray(x, float) + HALF) * k], order=1, mode='nearest')
def strip(j):      # some rows of the ground: heights, and how much of each stuff lies there
    v = np.linspace(-HALF, HALF, N); x, y = np.meshgrid(v, -v[j[0]:j[1]]); h, k = ground(x, y, True)      # row 0 is the far side: Unreal's -y first
    steep = np.hypot((ground(x + .06, y) - h) / .06, (ground(x, y + .06) - h) / .06); trees = np.array([q[:2] for q in OAKS.values()]); under = np.exp(-(dist(trees, x, y)[0] / 4.2) ** 2); f = lambda s, o: n2(x, y, s, o)
    path = smooth(2.15, 1.05, k['dr'] + f(.7, 40) * 1.7) * (k['ds'] > 1.3); shore = np.maximum(smooth(1.7, .2, k['ds'] - k['hw'] + f(.6, 41) * 1.6), smooth(-2.1, -.2, k['dl'] + f(.6, 42) * 2.4)); wet = np.maximum(smooth(7, 1.5, k['ds']), smooth(-7, -1.5, k['dl'])); rim = smooth(24, 36, k['r'])
    moss = smooth(.02, .2, f(.21, 43) + .16 * wet + .1 * rim + .1 * k['up'] - .12) * .95; leaf = smooth(-.03, .16, f(.3, 44) + .2 * under + .17 * rim - .02); leaf = np.maximum(leaf * .95, .12); w = {}; rest = np.ones_like(h)
    for n, q in (('Path', path), ('Gravel', np.maximum(shore, smooth(1.1, 1.9, steep) * .8)), ('Moss', moss), ('Leaf', leaf)): w[n] = np.clip(q, 0, 1) * rest; rest = rest - w[n]
    w['Earth'] = rest; return h, w
def land(pool):
    e = np.linspace(0, N, 25).astype(int); p = pool.map(strip, list(zip(e[:-1], e[1:])), 1); h = np.vstack([q[0] for q in p]); w = {n: np.vstack([q[1][n] for q in p]) for n in p[0][1]}
    h.astype('<f4').tofile(OUT + '/cao.f32'); [q.astype('<f4').tofile(OUT + '/lop_%s.f32' % n) for n, q in w.items()]; print('land %.2f .. %.2f' % (h.min(), h.max()), {n: round(float(q.mean()), 2) for n, q in w.items()})
def make(j):      # one body, the same whenever and wherever it is made
    global R; name, fn, a = j; R = np.random.RandomState(zlib.crc32(name.encode())); khoi.R = np.random.RandomState(zlib.crc32(name.encode()) ^ 5); t = time.time(); b = globals()[fn](*a); b.glb(OUT + '/%s.glb' % name, name); print('%-14s %8d  %.1f s' % (name, b.count(), time.time() - t), flush=True); return name, b.count()
def boulder(i, half, n): b = Body(); put_rock(b, 60 + i, half, n=n, cuts=18); return b

# ---- bodies ----
def limb(b, stuff, pts, rad, n, col, rough=.12, tile=.9, twist=1.2, lobes=None, seed=0., end=False):      # a crooked tube with ridges that run along it
    pts, rad = np.asarray(pts, float), np.asarray(rad, float); m = len(pts); t = unit(np.gradient(pts, axis=0)); a = np.zeros((m, 3)); v = np.cross(t[0], [.31, .95, .12]); a[0] = v / np.linalg.norm(v)
    for i in range(1, m): v = a[i - 1] - t[i] * (a[i - 1] @ t[i]); a[i] = v / max(np.linalg.norm(v), 1e-9)
    c = np.cross(t, a); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; w = np.linspace(0, 2 * np.pi, n + 1); q = w[None] + twist * L[:, None] * .35; r = np.repeat(rad[:, None], n + 1, 1)
    if n > 5: s = np.stack([np.cos(q) * 2.6 + seed, np.sin(q) * 2.6, np.repeat(L[:, None] * .9, n + 1, 1)], -1); g = np.stack([np.cos(q) * 6 + seed, np.sin(q) * 6, np.repeat(L[:, None] * 1.4, n + 1, 1)], -1); r = r * (1 + rough * ((fbm(s, 3) - .5) * 3.2 + (.5 - np.abs(fbm(g, 2) - .5) * 4) * .8))
    ring = np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * c[:, None]; V = pts[:, None] + ring * r[..., None]
    if lobes is not None: V = lobes(V, ring)
    V[:, -1] = V[:, 0]; dv = np.gradient(V, axis=0); dw = np.roll(V[:, :-1], -1, 1) - np.roll(V[:, :-1], 1, 1); dw = np.concatenate([dw, dw[:, :1]], 1); nn = unit(np.cross(dw, dv)); nn = np.where((nn * ring).sum(-1, keepdims=True) < 0, -nn, nn)
    k = max(1, round(2 * np.pi * rad[0] / tile)); U = np.stack([np.repeat(np.linspace(0, k, n + 1)[None], m, 0), np.repeat(L[:, None] / tile, n + 1, 1)], -1); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); q = (i * (n + 1) + j).ravel(); F = np.concatenate([np.stack([q, q + 1, q + n + 2], 1), np.stack([q, q + n + 2, q + n + 1], 1)]); b.add(stuff, V.reshape(-1, 3), nn.reshape(-1, 3), F, col, U.reshape(-1, 2))
    if end:
        for e, sg in ((0, -1), (m - 1, 1)): C = np.vstack([V[e, :-1], pts[e]]); f = np.stack([np.arange(n), (np.arange(n) + 1) % n, np.full(n, n)], 1); f = f if sg > 0 else f[:, ::-1]; b.add('cut', C, np.repeat(t[e:e + 1] * sg, n + 1, 0), f, np.array(col) * 1.6, np.stack([(C - pts[e]) @ a[e], (C - pts[e]) @ c[e]], 1))
def wander(rs, p, d, L, n, bend, up=.0, kink=.0):      # a way that turns as it goes
    d = np.asarray(d, float) / np.linalg.norm(d); o = [np.asarray(p, float)]; s = L / n; drift = rs.normal(size=3) * bend * .35
    for i in range(n):
        d = d + rs.normal(size=3) * bend * .55 + drift + [0, 0, up]; d = d + (rs.normal(size=3) * kink if rs.rand() < .3 else 0); d /= np.linalg.norm(d); o.append(o[-1] + d * s)
        if rs.rand() < .25: drift = rs.normal(size=3) * bend * .35
    return np.array(o)
def bough(rs, p, d, L, n, wild, up, low=-9.):      # a way that turns as it goes, the same whatever the number of its steps
    d = np.asarray(d, float) / np.linalg.norm(d); o = [np.asarray(p, float)]; s = L / n; turn = rs.normal(size=3) * wild * .55
    for i in range(n):
        d = d + rs.normal(size=3) * wild * np.sqrt(s) * .55 + turn * s + [0, 0, up * s]
        if rs.rand() < s * .9: d = d + rs.normal(size=3) * wild * .62; turn = rs.normal(size=3) * wild * .55      # an elbow
        d /= np.linalg.norm(d); d[2] += max(low - d[2], 0) * .5; d /= np.linalg.norm(d); o.append(o[-1] + d * s)
    return np.array(o)
def oak(x, y, H, seed, lift=None):
    """an old bare oak, its roots lying on the very ground it stands on"""
    rs = np.random.RandomState(seed * 101); b = Body(); k = H / 9.; gz = (lambda u, v: ground(u, v)) if lift is None else (lambda u, v: np.zeros(np.shape(u))); z0 = float(gz(at(x), at(y))[0]); bark = (.5, .5, .5); nr = rs.randint(8, 11); ang = np.sort(np.linspace(0, 2 * np.pi, nr, endpoint=False) + rs.uniform(-.25, .25, nr)); big = rs.uniform(.7, 1.25, nr)
    r0 = .52 * k * rs.uniform(.95, 1.15); top = 3.1 * k * rs.uniform(.9, 1.2); lean = rs.normal(size=2) * .13; m = 34; t = np.linspace(0, 1, m); tr = np.stack([x + lean[0] * t * top + .15 * k * np.sin(t * 4 + seed), y + lean[1] * t * top + .13 * k * np.cos(t * 5 + seed), z0 - .35 + t * (top + .35)], 1); rad = r0 * (1 - .26 * t - .55 * smooth(.84, 1, t) * t)
    def flare(V, ring):
        a = np.arctan2(ring[..., 1], ring[..., 0]); z = V[..., 2] - z0; e = np.exp(-np.maximum(z, 0) / (.5 * k)); f = sum(g * np.exp(-((np.angle(np.exp(1j * (a - q)))) / .24) ** 2) for q, g in zip(ang, big)); f2 = sum(g * np.exp(-((np.angle(np.exp(1j * (a - q - .22 * z)))) / .3) ** 2) for q, g in zip(ang, big)); return V + ring * ((f * 1.15 * e + .3 * e + .16 * f2) * r0)[..., None]
    limb(b, 'bark', tr, rad, 56, bark, .17, 1.1, .9, flare, seed)
    for a, g in zip(ang, big):      # roots
        def root(p, a, r, L, deep):
            n = max(6, int(L / .16)); q = np.zeros((n, 3)); u = np.array(p[:2])
            for i in range(n): q[i, :2] = u; a = a + rs.normal() * .24; u = u + np.array([np.cos(a), np.sin(a)]) * L / n
            f = np.linspace(0, 1, n); rr = r * (1 - f) ** .75 + .012; g0 = gz(q[:, 0], q[:, 1]); q[:, 2] = g0 + rr * (.5 - 1.15 * f ** 2) + (p[2] - g0[0]) * np.exp(-f * L / (.42 * k)) * 1. + np.sin(f * L * 3 + seed) * .035; limb(b, 'bark', q, rr, 14 if r > .08 else 7, bark, .16, .7, .8, None, a)
            if deep < 2:
                for f0 in rs.uniform(.15, .8, rs.randint(2, 4) if deep == 0 else rs.randint(0, 3)): i = int(f0 * n); root(q[i], a + rs.choice([-1, 1]) * rs.uniform(.4, 1.), rr[i] * .72, L * (1 - f0) * rs.uniform(.6, 1.1) + .4, deep + 1)
        root((x + np.cos(a) * r0 * 1.1, y + np.sin(a) * r0 * 1.1, z0 + .3 * k * g), a, .19 * k * g, rs.uniform(2., 3.9) * k * g, 0)
    def grow(p, d, L, r, deep):      # boughs bend in elbows; every order is about half as long as the last and leaves it sideways and upwards
        n = max(5, int(L / (.17 if deep < 2 else .12))); q = bough(rs, p, d, L, n, (.55, .8, 1., 1.2, 1.3)[deep], (.10, .16, .2, .15, .1)[deep], (.2, .05, -.2, -.5, -.9)[deep]); f = np.linspace(0, 1, n + 1); rr = np.maximum(r * (1 - f * (.62 if deep < 3 else .7)), .011); limb(b, 'bark', q, rr, (24, 14, 8, 5, 4)[deep], bark, .18 if deep < 2 else .1, .8, 1., None, L)
        if deep >= 4 or L < .3: return
        kids = (3, 4, 3, 2)[deep]; e = unit(q[-1] - q[-2]); way = rs.choice([-1, 1])
        for j, f0 in enumerate(np.r_[1., np.linspace(.28, .9, kids) + rs.uniform(-.07, .07, kids)]):
            i = min(n, int(round(f0 * n))); d0 = unit(q[i] - q[max(i - 1, 0)]); side = unit(np.cross(d0, [0, 0, 1.]) * way + rs.normal(size=3) * .45); way = -way; a = .3 if j == 0 else rs.uniform(.6, 1.05); grow(q[i], d0 * np.cos(a) + side * np.sin(a) + [0, 0, .14], L * (rs.uniform(.5, .68) if j == 0 else rs.uniform(.42, .62) * (1.15 - .4 * f0)), max(rr[i] * (.92 if j == 0 else rs.uniform(.5, .68)), .012), deep + 1)
    ml = rs.randint(4, 6); a0 = rs.rand() * 6.28
    for i in range(ml):      # two go up out of the top, the others leave the trunk lower and reach out
        a = a0 + i * 2 * np.pi / ml + rs.normal() * .2; low = i % 5 in (1, 3, 4); j = int((rs.uniform(.58, .78) if low else rs.uniform(.84, .9)) * (m - 1)); el = rs.uniform(.25, .6) if low else rs.uniform(.75, 1.15); grow(tr[j] + np.array([np.cos(a), np.sin(a), 0]) * r0 * .15, [np.cos(a) * np.cos(el), np.sin(a) * np.cos(el), np.sin(el)], rs.uniform(4., 5.1) * k * (.86 if low else 1.), r0 * (rs.uniform(.38, .48) if low else rs.uniform(.56, .68)), 0)
    return b
def snag(seed, H=9.):      # a dead thin conifer: a pole and drooping stubs
    rs = np.random.RandomState(seed + 500); b = Body(); m = 26; t = np.linspace(0, 1, m); p = np.stack([np.sin(t * 3 + seed) * .12, np.cos(t * 2.3 + seed) * .1, t * H - .2], 1); r = .13 * (1 - t) ** .8 + .012; limb(b, 'bark', p, r, 12, (.42, .42, .42), .14, .5, .5, None, seed)
    for z in np.sort(rs.uniform(.14, .98, 84)):
        i = int(z * (m - 1)); a = rs.rand() * 6.28; L = (1.05 - z) * rs.uniform(.5, 1.75) + .2; q = wander(rs, p[i], [np.cos(a), np.sin(a), .1], L, 7, .13, -.05); limb(b, 'bark', q, np.linspace(max(.036 * (1.2 - z), .014), .006, 8), 5, (.4, .4, .4), 0, .5)
        for f in rs.uniform(.3, 1, rs.randint(3, 7)): j = int(f * 7); limb(b, 'bark', wander(rs, q[j], [np.cos(a + rs.choice([-1, 1]) * .8), np.sin(a + rs.normal()), -.25], L * .42, 4, .25, -.04), np.linspace(.012, .005, 5), 4, (.38, .38, .38), 0, .5)
    return b
def scrub(seed, H=2.2):      # a small bare thorn bush
    rs = np.random.RandomState(seed + 900); b = Body()
    def g(p, d, L, r, k):
        q = wander(rs, p, d, L, 7, .22, .02, .3); limb(b, 'bark', q, np.linspace(r, r * .45, 8), 7 if k == 0 else 4, (.4, .38, .36), .1, .5)
        if k < 3:
            for f in rs.uniform(.25, 1, (4, 4, 3)[k]): i = int(f * 7); g(q[i], unit(q[i] - q[max(i - 1, 0)]) + rs.normal(size=3) * .6 + [0, 0, .15], L * rs.uniform(.45, .7), max(r * .5, .003), k + 1)
    for i in range(rs.randint(2, 5)): a = rs.rand() * 6.28; g([0, 0, -.05], [np.cos(a) * .5, np.sin(a) * .5, 1], H * rs.uniform(.4, .6), .035 * H / 2, 0)
    return b
def trunk(seed, L=4.2, r=.34):      # a fallen hollow trunk along x, splintered at one end
    rs = np.random.RandomState(seed + 1300); b = Body(); m = 34; t = np.linspace(0, 1, m); p = np.stack([(t - .5) * L, .12 * np.sin(t * 3.4 + seed), r * .72 + .05 * np.sin(t * 5 + seed)], 1); rad = r * (1.12 - .3 * t) * (1 + .1 * np.sin(t * 9 + seed)); n = 40; w = np.linspace(0, 2 * np.pi, n + 1); jag = fbm(np.stack([np.cos(w) * 3 + seed, np.sin(w) * 3, 0 * w], -1), 3)
    def torn(V, ring): e = np.clip((t - .72) / .28, 0, 1)[:, None]; V = V.copy(); V[..., 0] += e * (jag[None] - .62) * 2.4; e = np.clip((.16 - t) / .16, 0, 1)[:, None]; V[..., 0] -= e * (np.roll(jag, 9)[None] - .5) * 1.1; return V
    limb(b, 'bark', p, rad, n, (.56, .54, .52), .2, 1., .3, torn, seed); inner = Body(); limb(inner, 'plank', p, rad * .74, n, (.44, .36, .28), .1, .7, .3, torn, seed); st, l = 'plank', inner.p['plank']; b.p[st] = [(V, -Q, F[:, ::-1], C, U) for V, Q, F, C, U in l]
    for e in (0, m - 1):      # the torn rim joins bark and wood
        A = l[0][0].reshape(m, n + 1, 3)[e]; B = b.p['bark'][0][0].reshape(m, n + 1, 3)[e]; V = np.vstack([A, B]); i = np.arange(n); f = np.concatenate([np.stack([i, i + n + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + 1], 1)]); b.tris('plank', V, f if e else f[:, ::-1], (.62, .5, .36), np.stack([V[:, 1], V[:, 2]], 1))
    for i in range(rs.randint(2, 5)): f = rs.uniform(.12, .75); a = rs.uniform(.2, 2.9); q = p[int(f * m)] + [0, np.cos(a) * r * .8, np.sin(a) * r * .8]; limb(b, 'bark', wander(rs, q, [rs.normal() * .4, np.cos(a), np.sin(a)], rs.uniform(.25, .9), 6, .15), np.linspace(.07, .03, 7), 9, (.5, .5, .5), .14, .6, end=True)
    return b
def rock(seed, half=(1, 1, 1), n=26, cuts=16, rough=.05):      # a round cube cut by planes: broken faces, sharp edges, then weathered
    rs = np.random.RandomState(seed + 2000); P, _, F = khoi._cube(n, 4.); half = np.asarray(half, float); V = P * half * 1.12; q = unit(rs.normal(size=(cuts, 3)))
    for v in q: d = (np.abs(v) * half).sum() * rs.uniform(.5, .82); V = V - np.maximum(V @ v - d, 0)[:, None] * v
    s = half.min(); o = seed * 3.1; g = unit(P); V = V + g * ((fbm(V / s * .9 + o, 4) - .5) * s * .32 + (.5 - np.abs(fbm(V / s * 2.6 + o, 4) - .5) * 2)[...] * s * rough * 2 + (fbm(V / s * 9 + o, 3) - .5) * s * .05)[:, None]; key = np.round(P * 9973).astype(int); _, inv = np.unique(key, axis=0, return_inverse=True); return V, F, inv.reshape(-1)
def put_rock(b, seed, half, M=np.eye(3), pos=(0, 0, 0), col=(.5, .5, .5), **k):
    V, F, inv = rock(seed, half, **k); V = V @ np.asarray(M).T + np.asarray(pos); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); A = np.zeros((inv.max() + 1, 3)); [np.add.at(A, inv[F[:, i]], n) for i in range(3)]; b.add('rock', V, unit(A)[inv], F, col, V[:, :2])
def cliff(line, seed, foot, tall, back=1):      # tall blocks standing shoulder to shoulder along an edge, cracks between, broken ones at the foot; `back` = which side the high ground is on
    rs = np.random.RandomState(seed); b = Body(); s = 0.; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line[:, :2], axis=0), axis=1))]
    while s < l[-1]:
        w = rs.uniform(.7, 1.5); i = min(np.searchsorted(l, s + w / 2), len(line) - 2); p = line[i, :2]; t = unit(line[i + 1, :2] - line[i, :2]); q = np.array([-t[1], t[0]]) * back; up = float(ground(at(p[0] + q[0] * 1.6), at(p[1] + q[1] * 1.6))[0]); low = float(ground(at(p[0] - q[0] * 1.8), at(p[1] - q[1] * 1.8))[0]); T = np.array([[t[0] * back, q[0], 0], [t[1] * back, q[1], 0], [0, 0, 1.]]); h = up - low; out = rs.uniform(-.2, .28); parts = [1.] if h < 1.3 or rs.rand() < .45 else [(c := rs.uniform(.4, .66)), 1 - c]; z = low - .45
        for j, f in enumerate(parts): e = f * (h + .45) + (rs.uniform(.02, .3) if j == len(parts) - 1 else .06); c = p + q * (.45 - out + j * rs.uniform(.05, .3)); put_rock(b, rs.randint(9999), (w * .57, rs.uniform(.75, 1.05), e / 2), T @ rot(rs.normal() * .1), (c[0], c[1], z + e / 2), np.full(3, rs.uniform(.42, .56)), n=24, cuts=9, rough=.08); z += e - .06
        for _ in range(rs.randint(0, 3)): c = p - q * rs.uniform(.9, 2.3) + t * rs.normal() * .4; k = rs.uniform(.16, .5); put_rock(b, rs.randint(9999), (k, k * .85, k * .7), rot(rs.rand() * 6), (c[0], c[1], float(ground(at(c[0]), at(c[1]))[0]) + k * .2), np.full(3, .5), n=14)
        s += w * .93
    return b
WOOD = (.44, .42, .40)
def pole(b, p0, p1, r, col=WOOD, stuff='timber', n=14, tip=0., seed=0., rough=.07):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); m = 14; t = np.linspace(0, 1, m); L = np.linalg.norm(p1 - p0); rad = np.full(m, r) * (1.05 - .1 * t); side = unit(np.cross(p1 - p0, [.3, .5, .1])); P = p0 + (p1 - p0) * t[:, None] + side * (np.sin(t * 3 + seed) * min(.02 * L, .07))[:, None]
    if tip: q = np.linspace(1 - tip / L, 1, 5)[1:]; P = np.vstack([P[t < 1 - tip / L], p0 + (p1 - p0) * np.r_[1 - tip / L, q][:, None]]); rad = np.r_[rad[t < 1 - tip / L], r * .95 * np.linspace(1, .06, 5)]
    limb(b, stuff, P, rad, n, col, rough, .55, .2, None, seed + r * 40, end=not tip)
def band(b, p, r, col=(.42, .34, .24), k=5, d=(0, 0, 1)):      # rope wound round a pole
    for i in range(k): w = np.linspace(0, 2 * np.pi, 17); d0 = unit(np.asarray(d, float)); u = unit(np.cross(d0, [.3, .9, .1])); v = np.cross(d0, u); limb(b, 'rope', np.asarray(p) + d0 * (i - k / 2) * .035 + np.cos(w)[:, None] * u * r + np.sin(w)[:, None] * v * r, np.full(17, .02), 7, col, 0, .3)
def palisade(line, seed, first=0.):
    rs = np.random.RandomState(seed); b = Body(); l = curve(line, .05); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]; s = first; ends = []
    while s < L[-1]:
        r = rs.uniform(.1, .145); i = np.searchsorted(L, s + r); i = min(i, len(l) - 1); x, y = l[i] + rs.normal(size=2) * .025; z = float(lie(at(x), at(y))[0]); h = rs.uniform(2.15, 2.75); e = rs.normal(size=2) * .06; pole(b, (x, y, z - .3), (x + e[0], y + e[1], z + h), r, np.array(WOOD) * rs.uniform(.75, 1.15), 'timber', 12, rs.uniform(.38, .6), s); s += 2 * r * rs.uniform(.97, 1.1); ends.append((x, y, z))
    e = np.array(ends); t = unit(np.gradient(e[:, :2], axis=0)); q = np.stack([-t[:, 1], t[:, 0]], 1)
    for h in (.75, 1.75):
        for i in range(0, len(e) - 2, 12): j = min(i + 13, len(e) - 1); a, c = e[i] + [*(q[i] * .17), h], e[j] + [*(q[j] * .17), h]; pole(b, a, c, .07, np.array(WOOD) * .8, seed=i + h)
    return b
def gate(L, Rr):      # two great posts, a beam with a gap in the middle that ropes hold, props against the thrust
    b = Body(); L, Rr = np.array(L), np.array(Rr); t = unit(Rr - L); q = np.array([-t[1], t[0]]); W = np.linalg.norm(Rr - L)
    for p, sg in ((L, 1), (Rr, -1)):
        z = float(lie(at(p[0]), at(p[1]))[0]); top = z + 4.05; pole(b, (*p, z - .5), (*p, top), .2, np.array(WOOD) * .95, n=22, seed=sg, rough=.09); band(b, (*p, z + 2.2), .225); band(b, (*p, z + 3.35), .23, k=7); m = p + t * sg * W * (.47 if sg > 0 else .4); pole(b, (*(p - t * sg * .55), top - .42), (*m, top - .42 + sg * .05), .145, np.array(WOOD) * .9, n=18, seed=sg + 3)
        pole(b, (*(p + t * sg * .12), z + 2.75), (*(p + t * sg * .95), top - .52), .075, WOOD, seed=2); pole(b, (*(p + q * 1.5 - t * sg * .25), z - .1), (*(p + q * .1), z + 2.3), .085, WOOD, seed=5); pole(b, (*(p - q * 1.35 - t * sg * .2), z - .1), (*(p - q * .1), z + 1.9), .085, WOOD, seed=6)
        for i in range(5): pole(b, (*(p + q * np.cos(i * 1.3) * .3 + t * np.sin(i * 1.3) * .3), z - .2), (*(p + q * np.cos(i * 1.3) * .27 + t * np.sin(i * 1.3) * .27), z + .35 + .1 * i % .3), .07, np.array(WOOD) * .8, seed=i)
    return b
def lamp():      # post, arm, brace and a hook; the lantern itself is a model of its own
    b = Body(); pole(b, (0, 0, -.4), (.03, 0, 3.05), .085, WOOD, n=16, seed=1, rough=.09); pole(b, (-.18, 0, 2.72), (.92, 0, 2.86), .06, WOOD, n=12, seed=2); pole(b, (.03, 0, 2.2), (.55, 0, 2.78), .04, WOOD, n=10, seed=3); band(b, (.02, 0, 2.74), .1, k=5); limb(b, 'iron', [(.82, 0, 2.86), (.82, 0, 2.7), (.82, 0, 2.55)], [.012] * 3, 6, (.3, .3, .3), 0)
    for i in range(6): a = i * 1.05; put_rock(b, 40 + i, (.14, .12, .1), rot(a), (np.cos(a) * .2, np.sin(a) * .2, .02), n=10, cuts=9)
    return b
def lantern():      # iron cage, a flame behind horn panes
    b = Body(); K = (.22, .2, .18)
    for sx in (-1, 1):
        for sy in (-1, 1): b.beam('iron', (sx * .1, sy * .1, .03), (sx * .1, sy * .1, .33), .02, .02, K)
    for z, w in ((.015, .13), (.345, .135)): b.box('iron', (0, 0, z), (w, w, .017), K)
    for i in range(4): a = i * np.pi / 2; b.tris('iron', [(np.cos(a + .785) * .19, np.sin(a + .785) * .19, .36), (np.cos(a + 2.356) * .19, np.sin(a + 2.356) * .19, .36), (0, 0, .5)], [[0, 1, 2]], K)
    limb(b, 'iron', [(0, 0, .48), (0, 0, .56), (0, 0, .62)], [.014] * 3, 6, K, 0); b.box('glow', (0, 0, .18), (.088, .088, .135), (1, .55, .2)); return b
def bench():
    b = Body(); 
    for x in (-.8, .8):
        for y in (-.2, .2): pole(b, (x, y, -.15), (x * .97, y * .9, .44), .05, WOOD, n=10, seed=x + y)
        pole(b, (x, .25, .3), (x, .36, 1.), .045, WOOD, n=10, seed=x)
    for i, y in enumerate((-.19, 0., .19)): b.beam('plank', (-1.02 + .03 * i, y, .465), (1. - .04 * i, y, .47), .17, .05, np.array(WOOD) * (1.05 - .1 * i), wob=.35)
    for i, z in enumerate((.68, .9)): b.beam('plank', (-1., .3 + z * .06, z), (1., .3 + z * .06, z + .015), .045, .15, np.array(WOOD) * (.95 + .1 * i), wob=.35)
    return b
def sign():
    b = Body(); pole(b, (0, 0, -.35), (.04, .01, 1.95), .065, WOOD, n=12, seed=4)
    for z, a, l, c in ((1.62, .25, .95, 1.1), (1.28, 2.75, .82, .95)):
        d = np.array([np.cos(a), np.sin(a), 0]); q = np.array([-d[1], d[0], 0]); o = np.array([.03, 0, z]) + q * .085; w = [(-.2, -.11), (l - .2, -.1), (l + .02, 0), (l - .2, .11), (-.2, .1)]; F = [[0, 1, 2], [0, 2, 3], [0, 3, 4]]
        for s in (-1, 1): V = [o + d * u + np.array([0, 0, v]) + q * s * .022 for u, v in w]; b.tris('plank', V, F if s < 0 else [f[::-1] for f in F], np.array(WOOD) * c * 1.15, np.array([(u, v) for u, v in w]))
        for i in range(5): j = (i + 1) % 5; V = [o + d * w[k][0] + np.array([0, 0, w[k][1]]) + q * s * .022 for k in (i, j) for s in (-1, 1)]; b.tris('plank', V, [[0, 1, 3], [0, 3, 2]], np.array(WOOD) * .8, np.array([(0, 0), (0, .04), (.2, 0), (.2, .04)]))
    return b
def milestone(seed):
    b = Body(); P, _, F = khoi._cube(18, 5.); V = P * [.21, .15, .72]; z = np.clip((V[:, 2] - .42) / .3, 0, 1); V[:, 0] *= 1 - .35 * z ** 2; V = V + (fbm(V * 3 + seed, 4)[:, None] - .5) * unit(P) * .07; V[:, 2] += .5; _, inv = np.unique(np.round(P * 9973).astype(int), axis=0, return_inverse=True); inv = inv.reshape(-1); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); A = np.zeros((inv.max() + 1, 3)); [np.add.at(A, inv[F[:, i]], n) for i in range(3)]; b.add('rock', V, unit(A)[inv], F, (.62, .61, .58), V[:, :2]); return b
def stones(b, at_, half, M, col=.5, wob=.35, stuff='block'): n = len(at_); c = np.repeat(R.uniform(col * .8, col * 1.2, (n, 1)), 3, 1); b.stamp(stuff, khoi._cube(5, 6.), M, at_, half, c, wob)
def bridge(a=np.arctan2(5.4, 4.7), L=6., W=1.3):
    """along x in its own frame: an arch of cut stones, a cobbled deck, parapets that end in pillars"""
    b = Body(); rise = lambda u: .62 * (1 - (u / (L / 2)) ** 2) + .02; z0 = .1; r, zc = 1.62, -.95; M, P, H = [], [], []
    for th in np.linspace(.12, np.pi - .12, 15):      # the ring
        c, s = np.cos(th), np.sin(th)
        for y in np.linspace(-W, W, 5): M.append(np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])); P.append((c * (r + .17), y, zc + s * (r + .17))); H.append((.2, W / 4.15, r * (np.pi - .24) / 14 / 2 * .97))
    for y in (-W, W):      # the walls over it
        for z in np.arange(-1.15, 1., .25):
            x = -L / 2 - .3 + R.rand() * .2
            while x < L / 2 + .3:
                w = R.uniform(.28, .55); c = x + w / 2
                if np.hypot(c, z - zc) > r + .33 and z < z0 + rise(c) - .02: M.append(np.eye(3)); P.append((c, y, z)); H.append((w / 2 * .97, .19, .122))
                x += w
    for y in (-W - .02, W + .02):      # parapets, stepped along the bow
        for k in range(3):
            x = -L / 2
            while x < L / 2: w = R.uniform(.3, .56); c = x + w / 2; sl = np.arctan(-2 * .62 * c / (L / 2) ** 2); q = np.array([[np.cos(sl), 0, -np.sin(sl)], [0, 1, 0], [np.sin(sl), 0, np.cos(sl)]]); M.append(q); P.append((c, y, z0 + rise(c) + .1 + k * .2)); H.append((w / 2 * .97, .19 if k < 2 else .235, .1 if k < 2 else .075)); x += w
        for x in (-L / 2 - .12, L / 2 + .12):
            for k in range(4): M.append(rot(R.normal() * .06)); P.append((x, y, z0 - .05 + k * .24)); H.append((.27, .27, .12))
    for x in np.arange(-L / 2 - .3, L / 2 + .31, .2): u = np.clip(x, -L / 2, L / 2); sl = np.arctan(-2 * .62 * u / (L / 2) ** 2); M.append(np.array([[np.cos(sl), 0, -np.sin(sl)], [0, 1, 0], [np.sin(sl), 0, np.cos(sl)]])); P.append((x, 0, z0 + rise(u) - .11)); H.append((.13, W - .1, .1))      # what the paving lies on
    stones(b, P, np.array(H), np.array(M)); M, P, H = [], [], []
    for x in np.arange(-L / 2 - .35, L / 2 + .36, .27):
        y = -W + .2
        while y < W - .15: w = R.uniform(.24, .42); sl = np.arctan(-2 * .62 * x / (L / 2) ** 2); q = np.array([[np.cos(sl), 0, -np.sin(sl)], [0, 1, 0], [np.sin(sl), 0, np.cos(sl)]]); M.append(q @ rot(R.normal() * .05)); P.append((x + R.normal() * .015, y + w / 2, z0 + rise(np.clip(x, -L / 2, L / 2)) - .03 + R.normal() * .012)); H.append((.133, w / 2 * .98, .1)); y += w
    stones(b, P, np.array(H), np.array(M), .46, .4); o = Body(); return o.join(b, rot(a))
def ruin():      # what is left of a small stone house, on the ground it stands on
    b = Body(); C = [np.array(q, float) for q in ((9.6, -26.6), (15.2, -22.6), (20.4, -26.2), (15.6, -32.2))]; walls = [(C[0], C[1], [(0, 1.1), (.1, 2.9), (.34, 2.5), (.42, 1.2), (.6, .55), (.72, .5), (.86, 2.6), (1, 2.9)]), (C[1], C[2], [(0, 2.9), (.12, 1.6), (.3, .6), (.55, .5), (.75, 1.3), (1, 1.7)]), (C[2], C[3], [(0, 1.7), (.3, 1.2), (.6, 2.2), (1, 2.6)]), (C[3], C[0], [(0, 2.6), (.25, 2.9), (.5, 2.3), (.72, .5), (.86, .4), (1, 1.4)])]; M, P, H = [], [], []
    for a, c, prof in walls:
        t = unit(c - a); L = np.linalg.norm(c - a); q = np.array([-t[1], t[0]]); T = np.array([[t[0], q[0], 0], [t[1], q[1], 0], [0, 0, 1.]]); pz = float(lie(at((a[0] + c[0]) / 2), at((a[1] + c[1]) / 2))[0]) - .35
        for k in range(14):
            h = .245; z = pz + k * h
            for y in (-.17, .17):
                x = -R.rand() * .3
                while x < L:
                    w = R.uniform(.3, .62); m = x + w / 2; top = np.interp(m / L, *zip(*prof)) + pz + .3
                    if z < top + R.normal() * .1: M.append(T @ rot(R.normal() * .025)); P.append((*(a + t * m + q * y), z + R.normal() * .008)); H.append((w / 2 * .97, .18, h / 2 * .97))
                    x += w
    n0 = len(P)
    for i in range(170):      # fallen stones round about
        a, c, _ = walls[R.randint(4)]; p = a + (c - a) * R.rand() + R.normal(size=2) * .95; g = float(lie(at(p[0]), at(p[1]))[0]); M.append(rot(R.rand() * 6.3) @ np.linalg.qr(np.eye(3) + R.normal(size=(3, 3)) * .22)[0]); P.append((*p, g + .05)); H.append(np.array([R.uniform(.14, .29), .16, .11]) * R.uniform(.6, 1.05))
    M = np.array(M); d = np.linalg.det(M) < 0; M[d, :, 1] *= -1; stones(b, P, np.array(H), M, .46); M, P, H = [], [], []
    for i in range(12):      # the floor
        for j in range(13):
            u, v = (i + .5 + R.normal() * .04) / 12, (j + .5) / 13; p = (C[0] * (1 - u) + C[1] * u) * (1 - v) + (C[3] * (1 - u) + C[2] * u) * v
            if R.rand() < .8: g = float(lie(at(p[0]), at(p[1]))[0]); M.append(rot(np.arctan2(4, 5.6) + R.normal() * .06)); P.append((*p, g + .015 + R.normal() * .012)); H.append((.26 * R.uniform(.85, 1.02), .3 * R.uniform(.85, 1.02), .06))
    stones(b, P, np.array(H), np.array(M), .4); return b
def leafy(b, stuff, P, D, l, w, col, bow=.25):      # blades: many small leaves, two quads each, bent
    n = len(P); D = unit(D); s = unit(np.cross(D, R.normal(size=(n, 3)))); u = np.cross(s, D); l, w = np.broadcast_to(l, n)[:, None], np.broadcast_to(w, n)[:, None]; m = P + D * l * .55 + u * l * bow * .5; e = P + D * l + u * l * 0; V = np.stack([P, m - s * w / 2, m + s * w / 2, e], 1); Q = unit(np.cross(V[:, 2] - V[:, 1], V[:, 3] - V[:, 0])); F = np.array([[0, 2, 1], [1, 2, 3]]); C = np.repeat(np.asarray(col, float), 4, 0) if np.ndim(col) == 2 else col; b.add(stuff, V.reshape(-1, 3), np.repeat(Q, 4, 0), (F[None] + np.arange(n)[:, None, None] * 4).reshape(-1, 3), C, np.tile([[.5, 0], [0, .5], [1, .5], [.5, 1.]], (n, 1)))
_LA = {}
def leaves(b, stuff, P, D, l, kinds, col=(.66, .66, .66), curl=.3, rs=None, plain=False):
    """real leaves (la.py): each a small sheet cut close to one photographed leaf, folded along its rib and curled along its length. P where its stem is, D the way to its tip, l how long. plain: flat, a leaf in the air"""
    rs = rs or R; _LA or _LA.update(json.load(open(OUT + '/la.json'))); cells = [c for k in kinds for c in _LA[k]]; n = len(P); X = np.array([[(q[0], q[1], q[2]) for q in c['rows']] for c in cells]); mid = np.array([c['mid'] for c in cells]); i = rs.randint(len(cells), size=n); X, mid = X[i][:, ::-1], mid[i]; m = 2 if plain else 6; X = X[:, [0, -1]] if plain else X
    if plain: X = np.concatenate([np.repeat(X[:, :, :1] * 0 + (mid - .055)[:, None, None], 1, 2), X[:, :, :1] * 0 + (mid + .055)[:, None, None], X[:, :, 2:]], 2)
    D = unit(np.asarray(D, float)); s = unit(np.cross(D, rs.normal(size=(n, 3)))); u = np.cross(s, D); l = np.broadcast_to(l, n)[:, None]; v = (X[:, :1, 2] - X[:, :, 2]) / (X[:, :1, 2] - X[:, -1:, 2]); k = 1 / (X[:, :1, 2] - X[:, -1:, 2]); w0, w1 = (X[..., 0] - mid[:, None]) * k, (X[..., 1] - mid[:, None]) * k; c = (rs.uniform(-1, 1, (n, 1)) * curl); f = rs.uniform(.05, .5, (n, 1)) * curl * 1.6; V, U = [], []
    for w in ((w0, 0 * w0, w1) if not plain else (w0, w1)): up = c * v * v + f * np.abs(w) + (0 if plain else rs.normal(size=v.shape) * .035 * curl * (np.abs(w) > 0)); V.append(P[:, None] + D[:, None] * (v * l)[..., None] * (1 - .35 * np.abs(c)[..., None] * v[..., None]) + s[:, None] * (w * l)[..., None] + u[:, None] * (up * l)[..., None]); U.append(np.stack([mid[:, None] + w / k, X[:, :, 2]], -1))
    e = len(V); V, U = np.stack(V, 2), np.stack(U, 2); g = np.array([[r0 * e + a, r0 * e + a + 1, r0 * e + a + e + 1, r0 * e + a + e] for r0 in range(m - 1) for a in range(e - 1)]); F = np.concatenate([g[:, [0, 1, 2]], g[:, [0, 2, 3]]]); q = V.reshape(n, -1, 3); N = np.repeat(unit(np.cross(q[:, e] - q[:, 0], q[:, 1] - q[:, 0]))[:, None], m * e, 1);  C = np.repeat(np.asarray(col, float), m * e, 0) if np.ndim(col) == 2 else col; F = F[:, ::-1]; turn = N[:, 0, 2] < 0; N[turn] *= -1; F = np.repeat(F[None], n, 0); F[turn] = F[turn][..., ::-1]; b.add(stuff, q.reshape(-1, 3), N.reshape(-1, 3), (F + np.arange(n)[:, None, None] * m * e).reshape(-1, 3), C, U.reshape(-1, 2))      # the side with the light on it looks up
def sprig(seed, kind):
    """gold: a bush of shining yellow blossom; ember: low red leaves that glow; blue: small shining stars; reed; fallen: loose leaves; rust: a small autumn bush"""
    b = Body()
    if kind == 'gold':
        for i in range(34): a = R.rand() * 6.28; e = R.uniform(.35, 1.4); L = R.uniform(.35, .72); q = wander(R, (0, 0, 0), (np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)), L, 6, .09, .02); limb(b, 'leaf', q, np.linspace(.007, .003, 7), 4, (.25, .25, .1), 0); k = R.randint(3, 5); leaves(b, 'leafage', q[R.randint(1, 6, 9)], R.normal(size=(9, 3)) + [0, 0, .5], R.uniform(.05, .09, 9), ('green',), (.62, .60, .42), .3); c = q[-1] + R.normal(size=(k, 3)) * .035; [leafy(b, 'shine', np.repeat(v[None], 9, 0), R.normal(size=(9, 3)) + [0, 0, .3], .042, .034, (1., .74, .12)) for v in c]
    if kind == 'ember':
        for i in range(15): a = R.rand() * 6.28; p = np.array([np.cos(a), np.sin(a), 0]) * R.uniform(0, .42); q = wander(R, p, (np.cos(a), np.sin(a), .35), R.uniform(.12, .32), 5, .3, -.05); leaves(b, 'redleaf', q[R.randint(1, 6, 12)], R.normal(size=(12, 3)) * [1, 1, .4] + [0, 0, .35], R.uniform(.07, .14, 12), ('beech',), np.array([1., .34, .26]) * R.uniform(.6, 1, (12, 1)), .3); limb(b, 'leaf', q, np.linspace(.006, .003, 6), 4, (.25, .06, .04), 0)
    if kind == 'blue':
        for i in range(17): a = R.rand() * 6.28; p = np.array([np.cos(a), np.sin(a), 0]) * R.uniform(.02, .24); q = wander(R, p, (np.cos(a) * .5, np.sin(a) * .5, 1), R.uniform(.1, .28), 5, .15); limb(b, 'leaf', q, np.linspace(.005, .003, 6), 4, (.18, .28, .3), 0); leafy(b, 'shine', np.repeat(q[-1:], 8, 0), R.normal(size=(8, 3)) + [0, 0, .2], .062, .024, (.22, .68, 1.)); leafy(b, 'leaf', q[R.randint(0, 4, 5)], R.normal(size=(5, 3)) + [0, 0, .6], .08, .022, (.2, .33, .34))
    if kind == 'reed':
        for i in range(46): a = R.rand() * 6.28; p = np.array([np.cos(a), np.sin(a), 0]) * R.uniform(0, .34) - [0, 0, .25]; h = R.uniform(.7, 1.6); d = unit(np.array([np.cos(a) * .25, np.sin(a) * .25, 1]) + R.normal(size=3) * .1); k = 6; t = np.linspace(0, 1, k); c = p + d * (t * h)[:, None] + np.array([np.cos(a), np.sin(a), -.5]) * (t ** 2.6 * h * R.uniform(.05, .4))[:, None]; s = unit(np.cross(d, R.normal(size=3))) * .011; V = np.stack([c - s * (1 - t[:, None] ** 3), c + s * (1 - t[:, None] ** 3)], 1).reshape(-1, 3); F = [f for j in range(k - 1) for f in ([2 * j, 2 * j + 1, 2 * j + 3], [2 * j, 2 * j + 3, 2 * j + 2])]; b.tris('leaf', V, F, np.array(((.45, .36, .17), (.36, .33, .15), (.52, .40, .2))[i % 3]), np.repeat(t, 2)[:, None] * [0, 1.] + [.5, 0], True)
    if kind == 'fallen':
        n = 300; rr = np.sqrt(R.rand(n)) * 1.05; a = R.rand(n) * 6.28; P = np.stack([np.cos(a) * rr, np.sin(a) * rr, R.uniform(.004, .022, n)], 1); leaves(b, 'litter', P, np.stack([R.normal(size=n), R.normal(size=n), R.uniform(-.04, .16, n)], 1), R.uniform(.065, .125, n), (('elm', 'brown', 'brown', 'horn', 'maple'), ('oak', 'oak', 'horn', 'brown', 'beech'), ('red', 'maple', 'elm', 'brown', 'oak'))[seed % 3], np.array([.66, .66, .66]) * R.uniform(.55, 1.1, (n, 1)), .34)
    if kind == 'rust':
        pal = np.array([(.5, .2, .05), (.58, .3, .07), (.42, .14, .05)])
        for i in range(26): a = R.rand() * 6.28; e = R.uniform(.3, 1.4); q = wander(R, (0, 0, -.03), (np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)), R.uniform(.35, .85), 8, .16, .02); limb(b, 'bark', q, np.linspace(.009, .003, 9), 4, (.3, .25, .2), 0); k = 24; leaves(b, 'leafage', q[R.randint(2, 9, k)] + R.normal(size=(k, 3)) * .03, R.normal(size=(k, 3)) + [0, 0, .3], R.uniform(.06, .10, k), (('beech', 'red'), ('beech', 'horn', 'brown'), ('red', 'elm', 'brown'))[seed % 3], np.array([.66, .66, .66]) * R.uniform(.6, 1.1, (k, 1)), .3)
    return b
def waters():
    """the stream as a sheet that runs down its bed: u along (metres), v across; colour: r white water, g how near the bank"""
    b = Body(); s = STREAM[::2]; i = len(s) - int(np.argmin(np.linalg.norm(s[::-1, :2] - [13.8, -6.2], axis=1))); s = s[:i]; t = unit(np.gradient(s[:, :2], axis=0)); q = np.stack([-t[:, 1], t[:, 0]], 1); n = 17; v = np.linspace(-1, 1, n); w = s[:, 3] + .8; P = s[:, None, :2] + q[:, None] * (v[None] * w[:, None])[..., None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s[:, :2], axis=0), axis=1))]; fall = np.abs(np.gradient(s[:, 2], L)); fall = np.convolve(np.pad(fall, 6, 'edge'), np.ones(13) / 13, 'valid'); z = s[:, 2][:, None] + (n2(P[..., 0], P[..., 1], 1.3, 60)) * np.clip(fall, .02, .12)[:, None] * 1.6
    deep = z - lie(P[..., 0], P[..., 1]); foam = np.clip(smooth(.012, .09, fall)[:, None] * .7 + smooth(.22, .03, deep) * .45 + .3 * np.exp(-((L[:, None] - L[np.argmin(np.linalg.norm(s[:, :2] - [-.2, 4.6], axis=1))]) / 2.5) ** 2), 0, 1); C = np.stack([foam, np.clip(deep, 0, 1), smooth(9, 0, L[-1] - L)[:, None] * np.ones(n), np.ones_like(foam)], -1); m = len(s); V = np.concatenate([P, z[..., None]], -1); ii, jj = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing='ij'); k = (ii * n + jj).ravel(); F = np.concatenate([np.stack([k, k + n + 1, k + 1], 1), np.stack([k, k + n, k + n + 1], 1)]); nz = np.cross(V.reshape(-1, 3)[F[0, 1]] - V.reshape(-1, 3)[F[0, 0]], V.reshape(-1, 3)[F[0, 2]] - V.reshape(-1, 3)[F[0, 0]])[2]; F = F if nz > 0 else F[:, ::-1]; U = np.stack([np.repeat(L[:, None], n, 1), v[None] * w[:, None]], -1); b.add('stream', V.reshape(-1, 3), np.tile([0, 0, 1.], (m * n, 1)), F, C.reshape(-1, 4), U.reshape(-1, 2)); return b

def in_the_way(x, y, tall=7.5):      # does a tree here stand before one of the owner's three views?
    bad = np.zeros(np.shape(x), bool)
    for yaw, pit, dist_, tx, ty, f in json.load(open(HERE + '/may.json'))['cam']:
        fw = np.array([np.sin(yaw) * np.cos(pit), np.cos(yaw) * np.cos(pit), -np.sin(pit)]); r = np.array([np.cos(yaw), -np.sin(yaw), 0]); u = np.cross(r, fw); e = np.array([tx, ty, 0]) * 3.2 - fw * dist_ * 3.2; g = lie(x, y); v = []
        for h in (0, tall): p = np.stack([x, y, g + h], -1) - e; d = np.maximum(p @ fw, .1); v.append((.5 + f * (p @ r) / d, .5 - f * (p @ u) / d * 1344 / 756))
        bad |= (v[0][0] > -.03) & (v[0][0] < 1.03) & (v[0][1] > .72) & (v[1][1] < .84)
    return bad
def stand_all(places, lamps, a, trees_):
    global R; R = np.random.RandomState(77)
    def stand(name, x, y, yaw=0., size=1., dz=0., tilt=0.): places.append(dict(mesh=name, x=float(x), y=float(y), z=float(lie(at(x), at(y))[0] + dz), yaw=float(np.degrees(yaw)), size=float(size), tilt=float(tilt)))
    places.append(dict(mesh='bridge', x=-.2, y=4.6, z=float(max(lie(at(-2.4), at(2.1))[0], lie(at(2), at(7.2))[0])), yaw=0., size=1., tilt=0.))
    for x, y, a in ((-5.75, 1.15, -.1), (-14.6, -18.5, 3.0), (15.9, 19.9, .2)): stand('lamp', x, y, a); z = places[-1]['z']; c, s = np.cos(a), np.sin(a); places.append(dict(mesh='lantern', x=x + .82 * c, y=y + .82 * s, z=z + 1.95, yaw=float(np.degrees(a)), size=1., tilt=0.)); lamps.append([x + .82 * c, y + .82 * s, z + 2.12])
    stand('bench', -16.8, -19.6, 2.45); stand('sign', -10.6, -7.1, .2); [stand('milestone_%d' % (i % 2), x, y, a) for i, (x, y, a) in enumerate(((-14.8, -7, .5), (-1.9, -4.2, .9), (4.8, 4.7, .3), (-30, 11, .2)))]
    for i, (p, q, s) in enumerate((((-20.8, -4.6), (-16.2, -7.9), 1.1), ((3., -5.9), (7.2, -1.9), 1.1), ((8.4, 1.4), (12, 5.5), 1.1), ((5.6, 19), (9.4, 12.9), 1.3), ((2, -21.6), (6.5, -19.3), 1.), ((18.5, 5.6), (21, 2.6), .8))): c = (np.array(p) + q) / 2; d = np.array(q) - p; stand('trunk_%d' % (i % 3), *c, np.arctan2(d[1], d[0]), s, .3 if i == 1 else -.03)
    for i, (x, y, k, s) in enumerate(((15.8, 3.3, 0, 1.15), (17.3, 1.4, 1, .75), (16.8, -9, 1, .85), (17.4, -10.3, 3, 1), (27.6, 5.4, 0, 1.2), (30, 4.6, 1, 1), (-6.6, -11.2, 0, 1.15), (-4.8, -11.9, 2, 1), (.3, -3.9, 1, .85), (-1.6, 10.7, 1, 1.05), (-.4, 9.7, 3, 1), (-16.2, 8.7, 2, 1), (-7.8, -.1, 2, .85), (-17.8, -23, 2, .95), (-21.4, -24.3, 1, .9), (4.4, -.4, 3, 1), (9.2, -4.4, 3, 1.1), (1.6, .2, 4, 1.2), (12.4, -4.2, 4, 1.2), (19.5, -14.6, 3, 1.1), (22.4, 2.4, 3, 1.2), (24.4, 4, 2, .9), (19.2, -21.2, 1, 1.1), (-10.5, 21, 2, 1), (-7.4, 17.6, 3, 1.1), (-3.4, 15.6, 3, 1), (-13.8, 23.6, 1, .9))): stand('rock_%d' % k, x, y, i * 1.9, s, [.35, .3, .2, .12, .1, .05][k] * s)
    for x, y in ((-18.9, -12.1), (-17.4, -11.8), (-11.3, -12.8), (13, 13.1), (5.7, 5.5), (17.6, -.6), (-13.9, 10.3)): [stand('gold_%d' % (j % 2), x + R.normal() * .4, y + R.normal() * .4, R.rand() * 6, R.uniform(1.1, 1.6)) for j in range(5)]
    for x, y in ((-18.9, -3), (-17.6, -2), (1.3, -15.7), (13.4, 1), (-22.4, 14), (-12.6, 4.4), (-7.2, 7.6), (9.8, -1), (-20.7, -5.6), (3.2, -16.5)): [stand('ember_%d' % (j % 3), x + R.normal() * .75, y + R.normal() * .75, R.rand() * 6, R.uniform(.8, 1.3), .02) for j in range(5)]
    for x, y in ((-24.2, -16.4), (-6.6, -19.3), (2.2, -19), (15.6, -9.6), (2.9, -9.2), (19.2, 9.6)): [stand('blue_%d' % (j % 2), x + R.normal() * .45, y + R.normal() * .45, R.rand() * 6, R.uniform(.8, 1.3)) for j in range(5)]
    for line, tall in ((BRINK[0][1], 2.4), (UP[0][1], 2.9)):      # great stones heaped against the cliffs: a row at the foot, a row leaning on the face, some on the edge
        q = np.array(line)[:, :2]; w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = 0.
        while u < w[-1] - .3:
            p = np.array([np.interp(u, w, q[:, 0]), np.interp(u, w, q[:, 1])]); p2 = np.array([np.interp(u + .3, w, q[:, 0]), np.interp(u + .3, w, q[:, 1])]); o = np.array([-(p2 - p)[1], (p2 - p)[0]]) / np.linalg.norm(p2 - p); a, b = p + o * 1.8, p - o * 1.8
            if lie(at(a[0]), at(a[1]))[0] > lie(at(b[0]), at(b[1]))[0]: o = -o
            foot = float(lie(at((p + o * 1.8)[0]), at((p + o * 1.8)[1]))[0])
            for out, up, big, chance in ((R.uniform(.9, 1.5), -.25, R.uniform(1.3, 2.1), .8), (R.uniform(.15, .5), tall * R.uniform(.32, .5), R.uniform(1.6, 2.3), .85), (R.uniform(-.7, -.2), tall * .82, R.uniform(1.2, 1.9), .7)):
                if R.rand() < chance: c = p + o * out + R.normal(size=2) * .2; stand('rock_3', *c, R.rand() * 6.28, big); places[-1]['z'] = foot + up; places[-1]['tilt'] = float(R.normal() * 9)
            u += R.uniform(1.3, 2.)
    for i, (x, y, k, up) in enumerate(((-5.3, -13., 2.2, .5), (-5.9, -13.6, 2.3, .55), (-6.5, -14.2, 2.2, .45), (-7.1, -14.9, 2., .3), (-4.6, -12.5, 2.1, .15), (-3.7, -13., 2.2, .5))): stand('rock_3', x, y, i * 1.7, k); places[-1]['z'] = float(lie(at(x - .9), at(y + .9))[0]) + up      # the end of the near cliff, round its corner
    n = 0
    xs, ys = R.uniform(9, 52, 9000), R.uniform(-21, 5, 9000); hs = lie(xs, ys); ok = (hs - LEVEL > -.35) & (hs - LEVEL < .12) & (n2(xs, ys, .25, 80) > .03)
    for x, y in np.stack([xs, ys], 1)[ok][:210]:      # reeds along the shore
        stand('reed_%d' % (n % 3), x, y, R.rand() * 6, R.uniform(.7, 1.15)); n += 1
    gold = [(-28.9, 22.2), (-1.2, 23), (-14.3, 12.3), (-25.4, -16.3), (27.6, 10.5), (-10.4, -26), (7.6, -28.6), (-31.1, -18.8), (10, 24.5), (18.9, -27.5), (28, -20), (-19.5, 27), (26, -27.5), (-32, 8.6), (15, 29.5), (-36, -10)]; fir = [(-18.5, 24.7), (-8.1, 28.8), (23.4, -17.5), (26, -18.8), (21, -27.2), (.9, -28.3), (-5, -30.6), (-18.8, -27.4), (-21.6, -29.5), (-5.6, 24.2), (24, 16.6), (30.4, 8.9), (15.8, -34), (-12, 35.9), (1.6, 34.6), (-30.4, -20.5), (17.6, 25.6), (-27.4, -23), (30, 15), (-40, -12)]; dead = [(-6.8, -18), (-20.3, 14.6), (-26, -5.2), (20.6, -18.6), (6.9, 25.8), (23.8, 29.5), (-29.6, -12.4), (-3.1, 32), (-16.5, -27), (-28, -9.4)]
    for i, (x, y) in enumerate(dead): stand('snag_%d' % (i % 3), x, y, i * 2.1, R.uniform(.75, 1.05), -.1)
    trees = np.array(gold + fir + dead + [q[:2] for q in OAKS.values()] + [q[1][0, :2] for q in ()]); rim = []; more = []
    c = R.uniform(-61, 61, (26000, 2)); r = np.hypot(c[:, 0], c[:, 1] * 1.02); ok = ~in_the_way(c[:, 0], c[:, 1]) & (r > 27.5) & (R.rand(len(c)) < smooth(26, 34, r)) & (np.min([dist(l, c[:, 0], c[:, 1])[0] for l in ROADS], 0) > 3) & (dist(STREAM, c[:, 0], c[:, 1])[0] > 3.2) & ~inside(LAKE, c[:, 0], c[:, 1]) & (dist(LAKE, c[:, 0], c[:, 1])[0] > 2.2)
    for x, y in c[ok]:      # the forest round about, thicker outwards
        q = np.vstack([trees] + ([np.array(rim)] if rim else []))
        if np.linalg.norm(q - [x, y], axis=1).min() < R.uniform(2.3, 3.5): continue
        rim.append((x, y)); more.append(('fir', 'gold', 'snag', 'fir', 'gold', 'fir')[R.randint(6)])
        if len(rim) > 760: break
    trees_ += [dict(kind='gold', x=x, y=y) for x, y in gold] + [dict(kind='fir', x=x, y=y) for x, y in fir] + [dict(kind=k, x=x, y=y) for (x, y), k in zip(rim, more)]
    for t in trees_: t.update(z=float(lie(at(t['x']), at(t['y']))[0]) - .08, yaw=float(R.rand() * 360), size=float(R.uniform(.8, 1.15)), hue=float(R.rand()), n=int(R.randint(99)), x=float(t['x']), y=float(t['y']))
def main():
    t0 = time.time(); only = sys.argv[1:]; say = lambda s: print('%5.1f s  %s' % (time.time() - t0, s), flush=True); jobs = []; places = []      # words after the name: only these are made anew (dat = the ground, cho = nothing but the places, else the beginning of a name)
    def keep(name, fn, *a): jobs.append((name, fn, a))
    def fixed(name): places.append(dict(mesh=name, x=0., y=0., z=0., yaw=0., size=1., tilt=0.))
    for n, (x, y, H, s) in OAKS.items(): keep('oak_' + n, 'oak', x, y, H, s); fixed('oak_' + n)
    for i in range(3): keep('snag_%d' % i, 'snag', i, 8.5 + i)
    for i in range(3): keep('scrub_%d' % i, 'scrub', i, 1.8 + .4 * i)
    for i in range(3): keep('trunk_%d' % i, 'trunk', i, 3.6 + .5 * i, .30 + .03 * i)
    for i, h in enumerate(((1.9, 1.5, 1.25), (1.35, 1.2, 1.), (1.0, .8, .75), (.75, .7, .5), (.5, .42, .36), (.34, .3, .22))): keep('rock_%d' % i, 'boulder', i, h, 40 if i < 3 else 22)
    keep('cliff_a', 'cliff', BRINK[0][1], 5, -.6, 2.4, -1); fixed('cliff_a'); keep('cliff_b', 'cliff', UP[0][1], 6, 0, 2.9, 1); fixed('cliff_b')
    gl, gr = (-19.8, 6.3), (-22.9, 3.1); keep('gate', 'gate', gl, gr); fixed('gate'); keep('palisade_a', 'palisade', [(-19.6, 6.7), (-18.4, 9.2), (-17.1, 11.8), (-16.6, 14.6)], 1, .1); fixed('palisade_a'); keep('palisade_b', 'palisade', [(-23.2, 2.8), (-25.8, .6), (-28.6, -1.6), (-32, -3.2), (-37, -4.4), (-44, -5)], 2, .1); fixed('palisade_b')
    a = np.arctan2(5.4, 4.7); keep('bridge', 'bridge', a); pass; keep('ruin', 'ruin'); fixed('ruin'); [keep(q, q) for q in ('lamp', 'lantern', 'bench', 'sign')]; [keep('milestone_%d' % i, 'milestone', i) for i in range(2)]
    [keep('%s_%d' % (k, i), 'sprig', i * 7 + j * 50, k) for j, (k, m) in enumerate((('gold', 2), ('ember', 3), ('blue', 2), ('reed', 3), ('fallen', 3), ('rust', 3))) for i in range(m)]; keep('stream', 'waters'); fixed('stream'); 
    book = OUT + '/so.json'; meshes = json.load(open(book)) if os.path.exists(book) else {}; todo = [j for j in jobs if not only or any(j[0].startswith(o) for o in only)]
    with Pool(min(10, os.cpu_count())) as pool:
        if not only or 'dat' in only: land(pool); say('land')
    with Pool(min(10, os.cpu_count())) as pool: meshes.update(pool.map(make, sorted(todo, key=lambda j: j[1] != 'oak'), 1)); say('bodies')
    stand_all(places, lamps := [], a, trees_ := []); say('places')
    json.dump(meshes, open(book, 'w')); meshes = {j[0]: meshes.get(j[0], 0) for j in jobs}
    json.dump(dict(meshes=meshes, places=places, trees=trees_, lamps=lamps, level=LEVEL, half=HALF, n=N, lake=LAKE[::8].tolist(), stream=STREAM[::14].tolist()), open(OUT + '/rung.json', 'w')); say('%d bodies, %d places, %d trees, %.1f M triangles' % (len(meshes), len(places), len(trees_), sum(meshes.values()) / 1e6))
if __name__ == '__main__': main()
