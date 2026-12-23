"""The eleven clans every family of monsters is born into. Each clan has its own growths, metal and light (geometry), its colours and its spell on the skin (shader)."""
from bones import *
from clay import *
import os
PI, TAU = np.pi, 2 * np.pi
GOLD = hexc('d9a53c')
#         name          main      second    metal     cloth     glow      pale     how far from the family's own colour
CLANS = [('Rừng Thẳm', '55703a', '7d6a42', '6d705a', '3f5c2e', 'b4ec5c', 'cfc59c', .62), ('Thiết Giáp', '5b6168', '3d4248', 'b9c0c8', '3a434e', 'ffb050', 'b5b8ba', .75), ('Băng Lam', '8cc2e6', 'd8eefc', 'b6d8ec', '3f7fb6', '7fe0ff', 'e6f7ff', .82), ('Tro Đỏ', '3b2c28', '74301e', '5c4c46', '8c321c', 'ff6426', '8c7c70', .85), ('Dạ Tinh', '2b2856', '51458f', '8c92c6', '221f4c', 'cdbcff', 'dcd8f6', .85), ('Hoàng Kim', 'c79a3c', 'f2dc98', 'f2c352', 'f0e6cf', 'ffe48c', 'fff2cc', .80), ('Huyết Nguyệt', '641a20', '36101a', '6c3c40', 'a31c26', 'ff2c3e', 'e6c6b6', .85), ('Gió Lốc', 'b4cfc6', '7ba89f', 'c6d6d6', 'e6f2ec', '9cfff0', 'f6fbf7', .75), ('Độc Nha', '5c6e2a', '8c4a90', '6c725c', '5c2c6e', '9cff38', 'dce4a4', .80), ('Sấm Tím', '5b3b90', '2b2356', '9c8ccc', '45227e', 'd284ff', 'e0d0f8', .82), ('Vương Miện', 'd9d2c6', 'b89a62', 'eebb48', '9c1a2c', 'ffd45c', 'fff4dc', .58)]
LOOKS = [dict(moss_k=.75, rim_col='a8d878', rim=.32), dict(rim_col='c8d4e0', rim=.40), dict(frost=.75, rim_col='8fdcff', rim=.65), dict(vein=1.0, vein_col='ff5a1a', rim_col='ff7a3a', rim=.35), dict(stars=1.0, rim_col='8a7aff', rim=.60), dict(rim_col='ffdc8a', rim=.55), dict(vein=.45, vein_col='ff1a2a', rim_col='ff4050', rim=.55), dict(rim_col='b0fff0', rim=.60), dict(wet=.7, vein=.30, vein_col='8aff2a', rim_col='a0ff50', rim=.40), dict(vein=.70, vein_col='c060ff', rim_col='c890ff', rim=.60), dict(rim_col='ffd890', rim=.45)]
SIZE = [1.0, 1.06, 1.0, 1.0, .97, 1.05, 1.08, .94, .98, 1.02, 1.16]


def mix(a, b, t): return '%02x%02x%02x' % tuple(int(round(v * 255)) for v in np.clip(hexc(a) * (1 - t) + hexc(b) * t, 0, 1))


def pal_of(i, own):
    k = CLANS[i]; return {str(j + 1): mix(own[n], k[j + 1], k[7] if n != 'glow' else (.92 if i != 10 else .5)) for j, n in enumerate(('main', 'second', 'metal', 'cloth', 'glow', 'pale'))}


# ---- small things to fasten
def onto(n, along_=(0, 0, 1)):
    """A turn whose y looks along n (out of the skin) and whose z follows along_."""
    y = unit(A(*n)); z = A(*along_); z = z - y * (z @ y); z = unit(z) if np.linalg.norm(z) > .1 else unit(np.cross(y, A(1, 0, 0))); return np.stack([np.cross(y, z), y, z], 1)


def leaf(L, W, col, curl_=.3, stuff=CLOTH, slot=0, glow=0.):
    t = np.linspace(0, 1, 6); w = W * np.sin(PI * np.clip(t, .03, 1) ** .8) ** .9; G = np.stack([np.stack([w * u, L * t * np.cos(curl_ * t) + 0 * w, L * t * np.sin(curl_ * t) - abs(u) * w * -.35], 1) for u in (-1, 0, 1)], 1); return sheet(G, .0016, (0, 0, 1), (L, 1), hem=False, stuff=stuff, slot=slot, col=col, glow=glow)


def star(r, inner=.36, pts=4, thick=.012, **kw):
    a = np.arange(pts * 2) / (pts * 2) * TAU; q = np.where(np.arange(pts * 2) % 2, inner, 1.) * r; return slab(np.stack([np.sin(a) * q, np.cos(a) * q], 1), thick, thick * .35, **kw)


def crescent(r, thick=.02, open_=.9, fat=.30, **kw):
    """A moon with its horns up."""
    n = 34; a = np.linspace(-PI + open_, PI - open_, n); w = fat * r * np.maximum(np.cos(a / (PI - open_) * PI / 2), .02) ** .8 / 2; R = r - w; o = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); kw.pop('edge', None); q = tube(o * R[:, None], np.stack([w, np.minimum(np.full(n, thick / 2), w * .9)], 1), 10, ref=o, shape=lambda b: 1 / (abs(np.cos(b)) ** 3 + abs(np.sin(b)) ** 3) ** (1 / 3), **kw); return q


def zig(a, b, r, seed, n=7, wild=.16, **kw):
    """A stroke of lightning from a to b."""
    g = np.random.default_rng(seed); a, b = A(*a), A(*b); L = np.linalg.norm(b - a); t = np.linspace(0, 1, n); P = a + (b - a) * t[:, None] + g.normal(size=(n, 3)) * L * wild * np.sin(PI * t)[:, None]; q = [tube(P, r * (1 - .75 * t) + r * .12, 4, stuff=GLOW, slot=5, **kw)]
    for i in (2, 4): d = unit(P[i] - P[i - 1] + g.normal(size=3) * .9); e = P[i] + d * L * .28; m = (P[i] + e) / 2 + g.normal(size=3) * L * .06; q.append(tube([P[i], m, e], [r * .55, r * .4, r * .06], 4, stuff=GLOW, slot=5, **kw))
    return join(q)


def ringpts(f, n=28, grow=0., lift=0.):
    """A ring round the head."""
    c, up, fr, rx, rz, b = f.crown; up = unit(up); fr = unit(fr - up * (fr @ up)); s = np.cross(up, fr); a = np.arange(n) / n * TAU; o = s * np.sin(a)[:, None] + fr * np.cos(a)[:, None]; return c + up * lift + s * (np.sin(a) * (rx + grow))[:, None] + fr * (np.cos(a) * (rz + grow))[:, None], o, up, b


def neckring(f, n=30, grow=0.): c, ax, rx, rz, b = f.neck; R = frame(ax); a = np.arange(n) / n * TAU; o = R[:, 0] * np.sin(a)[:, None] + R[:, 1] * np.cos(a)[:, None]; return c + R[:, 0] * (np.sin(a) * (rx + grow))[:, None] + R[:, 1] * (np.cos(a) * (rz + grow))[:, None], o, b


def cuff(M, l, t, wide, thick=.008, grow=.006, **kw):
    """A band round a limb at the share t of its length."""
    b, a, e, r = l; R = frame(e - a); w = np.arange(18) / 18 * TAU; m = a + (e - a) * t; o = R[:, 0] * np.cos(w)[:, None] + R[:, 1] * np.sin(w)[:, None]; P = m + o * (r + grow); M.add(tube(P, np.tile([thick, wide], (18, 1)), 8, ref=o, closed=True, shape=lambda q: 1 / (abs(np.cos(q)) ** 6 + abs(np.sin(q)) ** 6) ** (1 / 6), **kw), b); return m, o, r + grow


def mantle(f, M, wide, col=(1, 1, 1), slot=4, long=1., tatter=0., drop=0.):
    """A cloak on the three loose chains. Returns nothing; hangs from the shoulders."""
    fl = f.sk.flow; L, Mi, R = (np.array(q[1]) for q in fl); n = len(L); rows, cols = 16, 25; t = np.linspace(0, 1, rows) * (n - 1); u = np.linspace(-1, 1, cols); G = np.zeros((rows, cols, 3)); g = np.random.default_rng(3); I = lambda P, x: np.stack([np.interp(x, np.arange(n), P[:, k]) for k in range(3)], 1); PL, PM, PR = I(L, t), I(Mi, t), I(R, t)
    side = unit(L[0] - R[0]); step = unit(L[1] - L[0]); out = unit(np.cross(side, step)); out = out if out[1] > -.2 and (out[1] > .2 or out[2] < 0) else -out
    for j, x in enumerate(u):
        q = np.abs(x); base = PM * (1 - q) + (PL if x > 0 else PR) * q; fan = side * (np.sign(x) * q * wide * np.linspace(.0, 1, rows) ** .8)[:, None]; fold = out * (np.sin(x * 11 + 1) * .035 * f.size * np.linspace(0, 1, rows) ** .7 + .05 * f.size * (1 - q ** 2) * 1.)[:, None]; G[:, j] = base + fan + fold + out * .02
    if tatter: G += (step * -1)[None, None] * (tatter * np.interp(u, np.linspace(-1, 1, 17), g.random(17)))[None, :, None] * smooth(.5, 1, np.linspace(0, 1, rows))[:, None, None]
    p = sheet(G, .007 * f.size, out, (.6, .8), stuff=CLOTH, slot=slot, col=col); N = rows * cols; T = np.repeat(np.linspace(0, 1, rows), cols); X = np.tile(u, rows); rim = np.concatenate([np.arange(cols), np.arange(1, rows) * cols + cols - 1, (rows - 1) * cols + np.arange(cols - 1)[::-1], np.arange(1, rows - 1)[::-1] * cols, [0]]); T, X = np.r_[T, T, T[rim], T[rim]], np.r_[X, X, X[rim], X[rim]]; bn = f.sk.names[f.sk.parent[f.sk.i(fl[0][0][0])]]; W = sum(along(f.sk, p, fl[k][0], T, bn) * w[:, None] for k, w in ((0, np.clip(X, 0, 1)), (1, 1 - np.abs(X)), (2, np.clip(-X, 0, 1)))); M.add(p, w=W); return G


def tuft(M, c, n_, b, n, L, w, col, tip, seed, spread_=.05, slot=0, stuff=HAIR, lift=.9, droop=.5): g = np.random.default_rng(seed); R = onto(n_); r = c + (R[:, [0, 2]] @ (g.normal(size=(2, n)) * spread_)).T; M.add(locks(r - n_ * .006, n_ * lift + g.normal(size=(n, 3)) * .45, L * g.uniform(.6, 1.2, n), w, .5, 4, 4, (0, -1, 0), droop, .08, seed, col=col, tipcol=tip, vary=.25, stuff=stuff, slot=slot, norm=np.tile(n_, (n, 1))), b)


def spike(p, d, L, r, bendto=(0, 0, -1), bend=.35, n=9, sides=7, **kw): d = unit(A(*d)); e = A(*bendto); t = np.linspace(0, 1, n)[:, None]; P = A(*p) - d * r * .5 + d * L * t + e * L * bend * t ** 2; w = r * (1 - np.linspace(0, 1, n) ** 1.4 * .97); q = tube(P, w, sides, **kw); q.edge[:] = 0; k = np.repeat(t[:, 0], sides + 1); q.edge[:len(k)] = smooth(.6, 1, k) * .7; q.col[:len(k)] *= (.60 + .45 * k)[:, None]; return q


# ---- the clans
def k0(f, M, g):
    """Deep forest: moss, leaves, toadstools, branches on the brow, a vine round every limb."""
    s = f.size; mo, mt = hexc('4c6428'), hexc('86a448')
    for i, (p, n, b, z) in enumerate(f.back):
        tuft(M, p, n, b, 26, .075 * s * z, .009 * s, mo, mt, i, .055 * s * z)
        for j in range(4): R = onto(n + g.normal(size=3) * .55); M.add(leaf(.085 * s * z, .024 * s, hexc(('5f7f34', '7a9440', '98a24a', 'b0763a')[(i + j) % 4])).map(R @ rot((1, 0, 0), -.5), p + n * .006 + g.normal(size=3) * .035 * s), b)
        if i % 2 == 1:
            for j in range(3): h = (.075 - .018 * j) * s * z; q = p + onto(n) @ A(.045 * (j - 1), 0, .03 * (j % 2)) * s; M.add(join([lathe([(0, -.01), (.010, -.01), (.008, h * .5), (.007, h * .9)], 8, stuff=BONE, col=hexc('e6dcc0')).map(None, (0, 0, 0), 1.), lathe([(0, h * .78), (.022, h * .80), (.032, h * .84), (.027, h * 1.06), (.012, h * 1.20), (0, h * 1.22)], 12, stuff=SKIN, col=hexc('b8432c'))] + [lathe([(0, .004), (.004, .002), (.005, 0)], 6, stuff=BONE, col=hexc('f2ead6')).map(onto((np.cos(a), 1.2, np.sin(a))), (np.cos(a) * .019, h * 1.05, np.sin(a) * .019)) for a in (0, 2.1, 4.2)]).map(onto(n + A(.2 * (j - 1), 0, 0)), q, s ** .2), b)
    c, up, fr, rx, rz, b = f.crown; sd = unit(np.cross(up, fr))
    for w in (1, -1):
        r0 = c + sd * w * rx * .7; L = .30 * s; P = curve([r0, r0 + (up * .55 + sd * w * .5) * L, r0 + (up * 1.0 + sd * w * .55 + fr * .1) * L], 12); M.add(tube(P, np.linspace(.015, .006, 12) * s, 7, stuff=WOOD, col=hexc('5e4a30')), b)
        for k_, (i, d) in enumerate(((4, sd * w + up * .3), (7, -sd * w * .5 + up), (9, sd * w * .6 + up * .7 + fr * .5))): e = P[i] + unit(d) * L * .38; M.add(tube([P[i], (P[i] + e) / 2 + up * .012, e], [.009 * s, .006 * s, .002 * s], 6, stuff=WOOD, col=hexc('5e4a30')), b); [M.add(leaf(.060 * s, .018 * s, hexc(('6a8c38', '8aa648')[j % 2])).map(onto(unit(d) + g.normal(size=3) * .6), P[i] + (e - P[i]) * (.45 + .25 * j)), b) for j in range(3)]
    for l in f.limbs[:4]:
        bn, a, e, r = l; R = frame(e - a); w = np.linspace(0, 9, 34); t = np.linspace(.05, .95, 34); P = a + (e - a) * t[:, None] + (R[:, 0] * np.cos(w)[:, None] + R[:, 1] * np.sin(w)[:, None]) * (r + .006); M.add(tube(P, .0065 * s ** .5, 5, stuff=WOOD, col=hexc('4f6a2c')), bn); [M.add(leaf(.045 * s, .015 * s, hexc('6f9038')).map(onto(P[i] - (a + (e - a) * t[i]) + g.normal(size=3) * .02), P[i]), bn) for i in range(3, 34, 6)]


def k1(f, M, g):
    """Iron: overlapping plates down the back, domes with spikes on the shoulders, a helm, riveted cuffs."""
    s = f.size; R_ = lambda **k: dict(stuff=METAL, slot=3, **k); riv = lambda: lathe([(0, .006), (.005, .0045), (.007, 0)], 8, stuff=METAL, slot=3, col=(.8, .8, .8))
    for i, (p, n, b, z) in enumerate(f.back):
        w, h = .150 * s * z, .095 * s * z; T = onto(n); u = np.linspace(-1.15, 1.15, 13); G = np.stack([np.stack([np.sin(u) * w, (np.cos(u) - 1) * w * .75 + .020 * s - .012 * s * v, np.full(13, -v * h)], 1) for v in np.linspace(-1, 1, 5)]); q = sheet(G, .008 * s, (0, 1, 0), stuff=METAL, slot=3, col=(.92, .92, .92)); q.edge = np.maximum(q.edge, 0); q.edge[-(len(q.v) - 2 * 65):] = .9; M.add(q.map(T, p), b); [M.add(riv().map(T @ rot((0, 0, 1), -x), p + T @ A(np.sin(x) * w, (np.cos(x) - 1) * w * .75 + .034 * s, h * .6)), b) for x in (-.9, 0, .9)]
        if i % 2 == 0: M.add(spike(p + n * .02 * s, n, .11 * s * z, .020 * s * z, bend=.25, stuff=METAL, slot=3), b)
    for p, n, b, z in f.shoulders:
        a = np.linspace(0, 1.35, 8); r = .125 * s * z; q = lathe(np.stack([np.sin(a[::-1]) * r, np.cos(a[::-1]) * r * .75], 1), 20, stuff=METAL, slot=3); T = onto(n); M.add(q.map(T, p - n * r * .42), b); M.add(tube(np.stack([np.cos(np.arange(20) / 20 * TAU), 0 * np.arange(20), np.sin(np.arange(20) / 20 * TAU)], 1) * np.sin(1.35) * r + A(0, np.cos(1.35) * r * .75, 0), .008 * s, 6, closed=True, stuff=METAL, slot=3, edge=.6).map(T, p - n * r * .42), b); [M.add(spike(p + n * r * .28 + T @ A(np.cos(w) * .05, 0, np.sin(w) * .05) * s, n + T @ A(np.cos(w), 0, np.sin(w)) * .5, .085 * s, .013 * s, bend=0, stuff=METAL, slot=3), b) for w in (0, 2.1, 4.2)]
    for l in f.limbs: [cuff(M, l, t, .050 * s ** .5, .007, .006, stuff=METAL, slot=3, edge=.25) for t in (.30, .62)]
    c, up, fr, rx, rz, b = f.crown; T = onto(up, fr); a = np.linspace(0, 1.50, 9); q = lathe(np.stack([np.sin(a[::-1]) * 1.10, np.cos(a[::-1]) * .95], 1), 26, stuff=METAL, slot=3); q.v *= A(rx * 1.18, max(rx, rz) * .95, rz * 1.18); M.add(q.map(T, c - unit(up) * max(rx, rz) * .30), b); P, o, u_, _ = ringpts(f, 26, rx * .30, -max(rx, rz) * .28); M.add(tube(P, np.tile([.006, .014], (26, 1)) * s ** .5, 7, ref=o, closed=True, stuff=METAL, slot=3, edge=.7), b); w = np.linspace(-1.3, 1.45, 12); cr = np.stack([np.stack([0 * w, np.cos(w) * k_, np.sin(w) * k_], 1) for k_ in (1.0, 1.42)]); cr *= A(1, max(rx, rz) * .95, rz * 1.3); M.add(sheet(cr.transpose(1, 0, 2), .010 * s, (1, 0, 0), stuff=METAL, slot=3, col=(.8, .8, .8)).map(T, c - unit(up) * max(rx, rz) * .30), b)


def k2(f, M, g):
    """Ice: crystals break through the back, icicles hang from jaw and limbs, a ring of ice on the brow."""
    s = f.size; ice = lambda p, d, L, w, i: crystal(p, d, L, w, 6, i, stuff=STONE, slot=5, col=hexc('d8f2ff') * (.8 + .2 * (i % 3)), glow=.05)
    for i, (p, n, b, z) in enumerate(f.back):
        T = onto(n)
        for j in range(4): d = n + T @ A(.6 * np.sin(j * 1.9 + i), 0, -.35 + .35 * np.cos(j * 2.3)) * (j > 0); M.add(ice(p + T @ A(.035 * np.sin(j * 2.1), -.015, .03 * np.cos(j * 2.1)) * s * (j > 0), d, (.20 if j == 0 else .11) * s * z * g.uniform(.8, 1.2), (.026 if j == 0 else .017) * s, i * 7 + j), b)
    for p, n, b, z in f.shoulders: T = onto(n); [M.add(ice(p - n * .015, n + T @ A(np.cos(w), 0, np.sin(w)) * (.0 if j == 0 else .75), (.21 if j == 0 else .13) * s * z, (.028 if j == 0 else .019) * s, j + 31), b) for j, w in enumerate((0, .5, 1.8, 3.1, 4.4, 5.6))]
    P, o, up, b = ringpts(f, 9, .006); [M.add(ice(P[i] - up * .01, up + o[i] * .35, (.13 if i % 2 == 0 else .08) * s * (1.25 if i == 0 else 1), .014 * s, i + 50), b) for i in range(9)]
    for p, b, z in f.jaw: [M.add(ice(p + A(g.normal() * .008, 0, g.normal() * .012), (0, -1, 0), g.uniform(.05, .10) * s * z, .0085 * s, int(g.integers(99))), b) for _ in range(2)]
    for bn, a, e, r in f.limbs: R = frame(e - a); [M.add(ice(a + (e - a) * t + (R[:, 0] * np.cos(w) + R[:, 1] * np.sin(w)) * r * .8, (R[:, 0] * np.cos(w) + R[:, 1] * np.sin(w)) + unit(a - e) * .9, .075 * s, .012 * s, k_ + 70), bn) for k_, (t, w) in enumerate(((.25, .4), (.35, 2.5), (.45, 4.4)))]


def k3(f, M, g):
    """Red ash: burnt rock and coals on the back, horns with burning tips, embers circling."""
    s = f.size; rock = lambda p, d, L, w, i: crystal(p, d, L, w, 5, i, stuff=BONE, col=hexc('2c2422'), edge=0.)
    for i, (p, n, b, z) in enumerate(f.back):
        T = onto(n); M.add(_coal(p + n * .004, .034 * s * z, i), b)
        for j in range(5): w = j / 5 * TAU + i; M.add(rock(p + T @ A(np.cos(w), -.25, np.sin(w)) * .040 * s * z, n + T @ A(np.cos(w), 0, np.sin(w)) * .55, g.uniform(.08, .16) * s * z, .024 * s * z, i * 9 + j), b)
    for p, n, b, z in f.shoulders: T = onto(n); M.add(_coal(p + n * .01, .050 * s * z, 5), b); [M.add(rock(p + T @ A(np.cos(w), -.2, np.sin(w)) * .055 * s, n + T @ A(np.cos(w), 0, np.sin(w)) * .4, .15 * s * z, .030 * s, int(w * 10)), b) for w in np.arange(6) / 6 * TAU]
    c, up, fr, rx, rz, b = f.crown; sd = unit(np.cross(up, fr))
    for w in (1, -1):
        for k_, (L, a, o) in enumerate(((.26, .35, .75), (.16, .8, .95))): P0 = c + sd * w * rx * o - up * .01; q = spike(P0, up + sd * w * a, L * s, .024 * s, -fr if k_ else fr, .35, 12, 7, stuff=BONE, col=hexc('3a2c28')); n_ = 12 * 8; t = np.repeat(np.linspace(0, 1, 12), 8); q.col[:n_] = q.col[:n_] * (1 - smooth(.6, .9, t))[:, None] + hexc('ff7a2a') * smooth(.6, .9, t)[:, None]; q.glow[:n_] = smooth(.55, 1., t) * .8; M.add(q, b)
    he, hr, hh, hb = f.heart
    for i in range(16): a = i * 2.4; r = hr * g.uniform(.85, 1.25); M.add(_coal(A(np.cos(a) * r, he[1] + g.uniform(-.5, .9) * hh, np.sin(a) * r) + he * A(1, 0, 1), g.uniform(.006, .016) * s, i, 6), 'orbit')
    for l in f.limbs[:4]: m, o, r = cuff(M, l, .55, .030 * s ** .5, .006, .004, stuff=GLOW, slot=5, col=(.55, .55, .55), glow=.55); [M.add(rock(m + o[i] * r, o[i] + unit(l[1] - l[2]) * .8, .060 * s, .014 * s, i), l[0]) for i in (0, 5, 10, 14)]


def _coal(p, r, seed, sides=8): g = np.random.default_rng(seed); a = np.linspace(-PI / 2, PI / 2, 6); q = lathe(np.stack([np.cos(a), np.sin(a)], 1), sides, stuff=GLOW, slot=5, glow=.9); q.v = q.v * r * (1 + .25 * (noise(q.v * 1. + seed, 1.7) - .5)[:, None]) + A(*p); return q


def k4(f, M, g):
    """Night star: a moon on the brow, stars down the back, a slow ring of stars turning about it."""
    s = f.size; c, up, fr, rx, rz, b = f.crown; T = np.stack([unit(np.cross(up, fr)), unit(up), unit(np.cross(np.cross(up, fr), up))], 1); M.add(crescent(.115 * s, .014 * s, .75, .34, stuff=METAL, slot=5, glow=.45, edge=None).map(T, c + unit(up) * .115 * s + unit(fr) * rz * .55), b); M.add(star(.040 * s, .34, 4, .012 * s, stuff=GLOW, slot=5).map(T, c + unit(up) * .125 * s + unit(fr) * (rz * .55 + .006)), b)
    for i, (p, n, b, z) in enumerate(f.back): R = frame(n, (0, 0, 1)); M.add(star((.070 if i % 2 == 0 else .045) * s * z, .36, 4, .016 * s, stuff=GLOW, slot=5, glow=.7).map(R, p + n * .035 * s), b); M.add(star(.092 * s * z, .55, 8, .008 * s, stuff=METAL, slot=3).map(R, p + n * .020 * s), b)
    for p, n, b, z in f.shoulders: R = frame(n); M.add(crescent(.095 * s * z, .016 * s, .8, .4, stuff=METAL, slot=3, edge=None).map(R, p + n * .03 * s), b); M.add(orb_(p + n * .045 * s, .026 * s, stuff=STONE, slot=5, glow=.35), b)
    he, hr, hh, hb = f.heart; R = rot((1, 0, 0), .30) @ rot((0, 0, 1), .22); a = np.arange(60) / 60 * TAU
    for k_, rr in enumerate((1.28, 1.42)): M.add(tube((np.stack([np.cos(a), 0 * a, np.sin(a)], 1) * hr * rr) @ R.T + he, .0032 * s, 4, closed=True, stuff=GLOW, slot=5, glow=.35), 'orbit')
    for i in range(11): w = i / 11 * TAU; q = R @ (A(np.cos(w), 0, np.sin(w)) * hr * (1.35 + .06 * np.sin(i * 5))) + he + A(0, g.uniform(-.03, .03), 0); M.add(star(g.uniform(.022, .050) * s, .30, 4 if i % 3 else 5, .010, stuff=GLOW, slot=5, glow=.9).map(frame((np.cos(w), .1, np.sin(w))), q), 'orbit')
    for l in f.limbs[:4]: m, o, r = cuff(M, l, .5, .014 * s, .006, .006, stuff=METAL, slot=3, edge=.4); M.add(star(.030 * s, .36, 4, .008, stuff=GLOW, slot=5, glow=.6).map(frame(o[4]), m + o[4] * (r + .008)), l[0])


def orb_(c, r, sides=12, **kw): a = np.linspace(-PI / 2, PI / 2, max(sides // 2 + 1, 5)); p = lathe(np.stack([np.cos(a), np.sin(a)], 1), sides, **kw); p.v = p.v * r + A(*c); return p


def k5(f, M, g):
    """Gold: a wreath of laurel, a heavy collar of coins, discs with gems, rings on every limb."""
    s = f.size; go = dict(stuff=METAL, slot=3)
    P, o, up, b = ringpts(f, 26, .010); M.add(tube(P, .0055 * s, 6, closed=True, **go), b)
    for i in range(26):
        if i in (0, 1, 25): continue
        side = 1 if i < 13 else -1; tn = unit(np.cross(up, o[i])) * -side
        for v in (.5, -.35): M.add(leaf(.072 * s, .015 * s, (1, 1, 1), .25, METAL, 3).map(onto(tn + up * v * .8 + o[i] * .45, o[i]), P[i]), b)
    M.add(orb_(P[0] + o[0] * .012 * s, .017 * s, stuff=STONE, slot=0, col=hexc('c8283a'), glow=.15), b)
    P, o, b = neckring(f, 30, .014 * s); M.add(tube(P, np.tile([.010, .020], (30, 1)) * s, 8, ref=o, closed=True, edge=.3, **go), b)
    for i in range(30): d = o[i]; q = P[i] - f.neck[1] * -.0 + d * .012 * s; low = unit(-unit(A(*f.neck[1])) if f.neck[1][1] > .3 else A(0, -1, 0)); M.add(join([lathe([(0, .004), (.012, .004), (.016, .002), (.016, -.002), (0, -.002)], 12, edge=.4, **go).map(rot((1, 0, 0), PI / 2) @ np.eye(3))]).map(frame(d + low * -.2), q + low * .030 * s, s ** .5), b)
    for i, (p, n, b, z) in enumerate(f.back): T = onto(n); r = .062 * s * z; M.add(lathe([(0, .026), (r * .35, .024), (r * .45, .014), (r * .8, .012), (r, .016), (r * 1.08, .006), (r * 1.02, -.012)], 20, edge=.25, **go).map(T, p + n * .006), b); M.add(crystal(p + n * .022, n, .030 * s, r * .34, 8, i, stuff=STONE, col=hexc(('c8283a', '2a7ac8', '2aa86a')[i % 3]), glow=.12), b); [M.add(spike(p + T @ A(np.cos(w), .1, np.sin(w)) * r, n * .6 + T @ A(np.cos(w), 0, np.sin(w)), r * .7, r * .14, bend=0, **go), b) for w in np.arange(8) / 8 * TAU]
    for p, n, b, z in f.shoulders:
        T = onto(n); r = .105 * s * z; a = np.linspace(0, 1.25, 7); M.add(lathe(np.stack([np.sin(a[::-1]) * r, np.cos(a[::-1]) * r * .6], 1), 22, **go).map(T, p - n * r * .22), b); [M.add(leaf(r * 1.25, r * .24, (1, 1, 1), .5, METAL, 3).map(T @ rot((0, 1, 0), w) @ rot((1, 0, 0), .95), p + n * r * .32), b) for w in np.arange(7) / 7 * TAU]; M.add(orb_(p + n * r * .42, .022 * s, stuff=STONE, col=hexc('2a7ac8'), glow=.15), b)
    for l in f.limbs: [cuff(M, l, t, .012 * s, .008, .006, edge=.4, **go) for t in (.35, .47, .59)]


def k6(f, M, g):
    """Blood moon: a red moon behind it, curved horns, thorns, torn red cloth."""
    s = f.size; he, hr, hh, hb = f.heart; p, n, b, z = f.back[min(1, len(f.back) - 1)]; r = (hr + hh) * .37; T = np.stack([A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)], 1); c = p + A(0, r * .52, -.05 * s); M.add(crescent(r, .030 * s, .80, .26, stuff=GLOW, slot=5, col=(.55, .55, .55), glow=.30, edge=None).map(T, c), b); M.add(crescent(r * 1.05, .020 * s, .86, .20, stuff=METAL, slot=3, edge=None).map(T, c - A(0, 0, .010 * s)), b)
    c, up, fr, rx, rz, b = f.crown; sd = unit(np.cross(up, fr))
    for w in (1, -1): r0 = c + sd * w * rx * .80 - up * .01; L = .27 * s; P = curve([r0, r0 + (sd * w * .62 + up * .30) * L, r0 + (sd * w * .80 + up * .85 + fr * .25) * L, r0 + (sd * w * .45 + up * 1.25 + fr * .55) * L], 18); t = np.linspace(0, 1, 18); q = tube(P, .030 * s * (1 - t ** 1.5 * .96) * (1 + .05 * np.sin(t * 55)), 9, stuff=BONE, slot=0, col=hexc('2a1416')); M.add(q, b)
    for i, (p, n, b, z) in enumerate(f.back):
        for j in (-1, 0, 1): T = onto(n); M.add(spike(p + T @ A(j * .045, 0, 0) * s * z, n + T @ A(j * .7, 0, 0), (.17 if j == 0 else .11) * s * z, .018 * s * z, (0, 0, -1), .45, stuff=BONE, col=hexc('3a1a1c')), b)
    for p, n, b, z in f.shoulders: T = onto(n); [M.add(spike(p + T @ A(np.cos(w) * .03, 0, np.sin(w) * .03) * s, n + T @ A(np.cos(w), 0, np.sin(w)) * .45, L_ * s * z, .020 * s, (0, 1, 0), .35, stuff=BONE, col=hexc('3a1a1c')), b) for w, L_ in ((0, .20), (2.1, .15), (4.2, .13))]
    mantle(f, M, .10 * s, tatter=.30 * s)
    for l in f.limbs[:4]:
        bn, a, e, r = l; R = frame(e - a); w = np.linspace(0, 13, 44); t = np.linspace(.12, .80, 44); o = R[:, 0] * np.cos(w)[:, None] + R[:, 1] * np.sin(w)[:, None]; M.add(tube(a + (e - a) * t[:, None] + o * (r + .004), np.tile([.004, .014 * s ** .5], (44, 1)), 6, ref=o, stuff=CLOTH, slot=4), bn)


def k7(f, M, g):
    """Whirlwind: long pale feathers, streamers from the shoulders, coils of wind turning about it."""
    s = f.size
    def quill(L, W): t = np.linspace(0, 1, 8); w = W * np.sin(PI * np.clip(t * .92 + .05, 0, 1)) ** .55; G = np.stack([np.stack([w * u, L * t, -.22 * L * t ** 2 + abs(u) * w * .2], 1) for u in (-1, 0, 1)], 1); return sheet(G, .0015, (0, 0, 1), (L, 1), hem=False, stuff=FEATHER, slot=2, col=(1.25, 1.25, 1.25))
    for i, (p, n, b, z) in enumerate(f.back): T = onto(n, (0, 0, -1)); [M.add(quill(.20 * s * z * (1 - .12 * abs(j)), .020 * s).map(T @ rot((0, 0, 1), -.42 * j) @ rot((1, 0, 0), .65), p + T @ A(j * .022, 0, 0) * s), b) for j in (-2, -1, 0, 1, 2)]
    for p, n, b, z in f.shoulders: T = onto(n, (0, -.3, -1)); [M.add(quill(.27 * s * z * (1 - .06 * abs(j)), .026 * s).map(T @ rot((0, 0, 1), -.30 * j) @ rot((1, 0, 0), .85), p + T @ A(j * .018, 0, 0) * s), b) for j in (-3, -2, -1, 0, 1, 2, 3)]
    P, o, up, b = ringpts(f, 14, .004); [M.add(quill((.17 - .010 * abs(i)) * s, .016 * s).map(onto(up * .8 - unit(f.crown[2]) * .7 + o[i % 14] * .55, -f.crown[2]), P[i % 14]), b) for i in (-6, -5, -4, -3, 3, 4, 5, 6)]
    he, hr, hh, hb = f.heart
    for k_ in range(10): f_ = k_ / 9; n_ = int(14 + 16 * g.random()); t = np.linspace(0, 1, n_); a = t * (1.3 + 1.9 * g.random()) + k_ * 2.4; r = hr * (.82 + .42 * f_ + .10 * g.random()) * (1 + .10 * t); w = np.sin(PI * t) ** .9; M.add(tube(np.stack([np.cos(a) * r, he[1] + hh * (-.95 + 1.75 * f_ + (.16 + .10 * g.random()) * t) + 0 * a, np.sin(a) * r], 1) + he * A(1, 0, 1), np.stack([w * .003 + .0005, w * (.010 + .018 * g.random()) * s + .001], 1), 5, ref=(0, 1, 0), stuff=GLOW, slot=5, col=(.8, .8, .8), glow=.16), 'orbit')
    fl = f.sk.flow
    for k_ in (0, 2):
        ch, pts = fl[k_]; C = curve(pts, 26); t = np.linspace(0, 1, 26)
        for j in (-1, 1): G = C[:, None] + A(1, 0, 0) * (np.linspace(-1, 1, 5)[None, :, None] * (.020 + .020 * t)[:, None, None] * s) + (A(.04 * j, .01 * j, 0) * s) * t[:, None, None] + A(0, 1, 0) * (.02 * np.sin(t * 9 + j))[:, None, None] * s; q = sheet(G, .004, (0, 1, 0), stuff=CLOTH, slot=4); T = np.repeat(t, 5); rim = np.concatenate([np.arange(5), np.arange(1, 26) * 5 + 4, 125 + np.arange(4)[::-1], np.arange(1, 25)[::-1] * 5, [0]]); T = np.r_[T, T, T[rim], T[rim]]; M.add(q, w=along(f.sk, q, ch, T, f.sk.names[f.sk.parent[f.sk.i(ch[0])]]))
    for l in f.limbs[:4]: m, o, r = cuff(M, l, .35, .022 * s ** .5, .005, .004, stuff=CLOTH, slot=4); [M.add(quill(.095 * s, .012 * s).map(onto(o[i] * .7 + unit(l[1] - l[2]) * .9, o[i]), m + o[i] * r), l[0]) for i in range(0, 18, 4)]


def k8(f, M, g):
    """Poison: great fangs, sacs of venom swelling on the back, stings, drops."""
    s = f.size; h = dict(stuff=BONE, slot=6)
    for i, (p, n, b, z) in enumerate(f.back):
        T = onto(n)
        for j in range(5): r = (.052 if j == 0 else g.uniform(.018, .034)) * s * z; w = j * 1.7 + i; q = p + T @ A(np.cos(w), 0, np.sin(w)) * .060 * s * z * (j > 0) + n * r * .35; e = orb_(q, r, 12, stuff=STONE, slot=5, col=(.75, .75, .75), glow=.10); up_ = smooth(-.2, .9, ((e.v - q) / r) @ n); e.glow = .03 + .22 * up_; e.col *= (.35 + .75 * up_)[:, None]; M.add(e, b); M.add(tube(q - n * r * .15 + (T[:, [0, 2]] @ np.stack([np.cos(np.arange(12) / 12 * TAU), np.sin(np.arange(12) / 12 * TAU)]) * r * .98).T, r * .24, 6, closed=True, stuff=HIDE, slot=1, col=(.7, .7, .7)), b)
        if i % 2 == 0: [M.add(spike(p + T @ A(j * .05, 0, .04) * s * z, n + T @ A(j * .5, 0, 0), .15 * s * z, .014 * s, (0, 0, -1), .55, **h), b) for j in (-1, 1)]
    for p, b, z in f.jaw: q = spike(p, (np.sign(p[0]) * .35, -1, .25), .115 * s * z, .014 * s * z, (0, 0, -1), .30, 10, 8, **h); M.add(q, b); L = .02 * s; M.add(lathe([(0, -L * 1.0), (L * .32, -L * .75), (L * .30, -L * .4), (L * .08, 0), (0, L * .5)], 8, stuff=GLOW, slot=5, glow=.6).map(None, p + unit(A(np.sign(p[0]) * .35, -1, .25)) * .105 * s * z + A(0, -.012, -.030) * s), b)
    for p, n, b, z in f.shoulders: T = onto(n); [M.add(spike(p + T @ A(np.cos(w), -.1, np.sin(w)) * .035 * s, n + T @ A(np.cos(w), 0, np.sin(w)) * .8, L_ * s * z, .017 * s, (0, -1, 0), .40, **h), b) for w, L_ in ((.3, .19), (1.6, .15), (2.8, .17), (4.0, .14), (5.2, .16))]; e = orb_(p + n * .02 * s, .045 * s * z, 14, stuff=STONE, slot=5, col=(.7, .7, .7), glow=.14); M.add(e, b)
    c, up, fr, rx, rz, b = f.crown; sd = unit(np.cross(up, fr)); [M.add(spike(c + sd * w * rx * k_ - up * .006, up * u + sd * w * v, L_ * s, .015 * s, -fr, .6, **h), b) for w in (1, -1) for k_, u, v, L_ in ((.35, 1., .25, .15), (.75, .8, .7, .18), (.98, .3, 1., .14))]
    for l in f.limbs[:4]: bn, a, e, r = l; R = frame(e - a); [M.add(spike(a + (e - a) * t + R @ A(np.cos(w), np.sin(w), 0) * r * .8, R @ A(np.cos(w), np.sin(w), 0) + unit(a - e) * .5, .070 * s, .010 * s, unit(a - e), .3, **h), bn) for t, w in ((.2, 1.), (.4, 3.2), (.6, 5.2))]


def k9(f, M, g):
    """Purple thunder: prongs of metal with lightning leaping between them, crystals charged with it."""
    s = f.size; c, up, fr, rx, rz, b = f.crown; sd = unit(np.cross(up, fr)); tip = {}
    for w in (1, -1):
        r0 = c + sd * w * rx * .75; P = curve([r0, r0 + (sd * w * .10 + up * .12) * s, r0 + (sd * w * .05 + up * .26) * s], 14); M.add(tube(P, np.linspace(.016, .006, 14) * s, 7, stuff=METAL, slot=3), b); tip[w] = P[-1]; M.add(orb_(P[-1], .019 * s, stuff=GLOW, slot=5, glow=.9), b); a = np.linspace(0, 26, 60); i = np.linspace(1, 9, 60); Pi = np.stack([np.interp(i, np.arange(14), P[:, k_]) for k_ in range(3)], 1); M.add(tube(Pi + (sd * np.cos(a)[:, None] + fr * np.sin(a)[:, None]) * .022 * s, .0035 * s, 4, stuff=METAL, slot=3, col=(1.1, .8, .6)), b)
    [M.add(zig(tip[1], tip[-1], .0055 * s, k_ + 3, 8, .15, glow=1.1), b) for k_ in range(2)]
    last = None
    for i, (p, n, b, z) in enumerate(f.back):
        T = onto(n); q = p + n * .17 * s * z; M.add(crystal(p - n * .012, n + A(0, 0, -.2), .17 * s * z, .026 * s * z, 6, i, stuff=STONE, slot=5, col=(.62, .62, .62), glow=.10), b); [M.add(crystal(p + T @ A(j * .045, -.01, 0) * s, n + T @ A(j * .8, 0, 0), .095 * s * z, .017 * s, 5, i + 9 + j, stuff=STONE, slot=5, col=(.55, .55, .55), glow=.08), b) for j in (-1, 1)]
        if last is not None and last[1] == b or last is not None and i % 2: M.add(zig(last[0], q, .0045 * s, i + 20, 6, .14, glow=.9), b)
        last = (q, b)
    for p, n, b, z in f.shoulders: T = onto(n); M.add(orb_(p + n * .03 * s, .050 * s * z, 14, stuff=STONE, slot=5, col=(.6, .6, .6), glow=.22), b); M.add(tube(p + n * .03 * s + (T[:, [0, 2]] @ np.stack([np.cos(np.arange(20) / 20 * TAU), np.sin(np.arange(20) / 20 * TAU)])).T * .062 * s * z, .009 * s, 6, closed=True, stuff=METAL, slot=3), b); [M.add(zig(p + n * .06 * s, p + n * .10 * s + T @ A(np.cos(w), .2, np.sin(w)) * .20 * s, .0048 * s, int(w * 9), 6, .16, glow=1.), b) for w in (.4, 2.5, 4.6)]
    for k_, l in enumerate(f.limbs[:6]): bn, a, e, r = l; R = frame(e - a); w = np.linspace(0, 8, 14); t = np.linspace(.05, .95, 14); P = a + (e - a) * t[:, None] + (R[:, 0] * np.cos(w)[:, None] + R[:, 1] * np.sin(w)[:, None]) * (r + .012 + .014 * (np.arange(14) % 2))[:, None]; M.add(tube(P, .0038 * s ** .5, 4, stuff=GLOW, slot=5, glow=.8), bn)
    he, hr, hh, hb = f.heart
    for i in range(5): w = i / 5 * TAU; a = he + A(np.cos(w) * hr * 1.2, -hh * .7, np.sin(w) * hr * 1.2); M.add(zig(a, he + A(np.cos(w + .7) * hr * 1.3, hh * (.1 + .16 * i), np.sin(w + .7) * hr * 1.3), .0045 * s, i + 60, 8, .12, glow=.8), 'orbit')


def k10(f, M, g):
    """The crown: gold and gems, a mantle of red velvet with fur, rings, a medal."""
    s = f.size; go = dict(stuff=METAL, slot=3); P, o, up, b = ringpts(f, 32, .010, .004); q = max(f.crown[3], f.crown[4]) * .85 + .02
    M.add(tube(P, np.tile([.007, .024 * s ** .5], (32, 1)), 8, ref=o, closed=True, shape=lambda a: 1 / (abs(np.cos(a)) ** 6 + abs(np.sin(a)) ** 6) ** (1 / 6), edge=.2, **go), b); [M.add(tube(P + up * v * .021 * s ** .5, .0055 * s ** .5, 6, closed=True, edge=.5, **go), b) for v in (-1, 1)]
    for i in range(0, 32, 4):
        big = i % 8 == 0; h = q * (1.05 if big else .72); T = np.stack([np.cross(up, o[i]), up, o[i]], 1); w = q * .27; M.add(slab([(-w, 0), (-w * .55, h * .55), (-w * .95, h * .62), (0, h), (w * .95, h * .62), (w * .55, h * .55), (w, 0)], .009, .003, **go).map(T @ rot((1, 0, 0), .16), P[i] + up * .016), b); M.add(orb_(P[i] + up * (h + .010) + o[i] * h * .16, .0095 * s ** .5 * (1.3 if big else 1), 10, stuff=STONE, col=hexc('e8e0f0'), glow=.10), b); M.add(crystal(P[i] + o[i] * .006, o[i], .013 * s, .012 * s ** .5, 8, i, stuff=STONE, col=hexc(('c8203a', '2468c8', '20a060')[(i // 4) % 3]), glow=.18), b)
    G = mantle(f, M, .16 * s); rim = [G[0], G[-1]]; bn = f.sk.names[f.sk.parent[f.sk.i(f.sk.flow[0][0][0])]]; c0 = G.mean((0, 1)); r = np.repeat(G[0], 9, 0) + g.normal(size=(len(G[0]) * 9, 3)) * .016 * s; d = unit(r - A(0, r[:, 1].mean() - .15 * s, r[:, 2].mean())); fr_ = locks(r, d + g.normal(size=r.shape) * .4, .060 * s, .010 * s, .6, 4, 5, (0, -1, 0), .4, .05, 4, col=hexc('e8e2d6'), tipcol=hexc('ffffff'), norm=d, vary=.1, stuff=HAIR); M.add(fr_, bn)
    E = G[-1]; n_ = len(E); r = np.repeat(E, 5, 0) + g.normal(size=(n_ * 5, 3)) * .008 * s; stp = unit(np.array(f.sk.flow[1][1][-1]) - np.array(f.sk.flow[1][1][-2])); e_ = locks(r, np.tile(stp, (len(r), 1)) + g.normal(size=r.shape) * .5, .038 * s, .009 * s, .7, 3, 4, (0, -1, 0), .2, .05, 6, col=hexc('e8e2d6'), tipcol=hexc('ffffff'), vary=.1, stuff=HAIR); u = np.repeat(np.repeat(np.linspace(-1, 1, n_), 5), len(e_.v) // len(r)); W = sum(along(f.sk, e_, f.sk.flow[k_][0], np.ones(len(e_.v)), bn) * w[:, None] for k_, w in ((0, np.clip(u, 0, 1)), (1, 1 - np.abs(u)), (2, np.clip(-u, 0, 1)))); M.add(e_, w=W)
    P, o, b = neckring(f, 30, .016 * s); M.add(tube(P, .0085 * s, 7, closed=True, **go), b); i = int(np.argmax(P @ A(0, -.35, 1))); M.add(join([lathe([(0, .010), (.030, .009), (.038, .004), (.038, -.004), (0, -.004)], 20, edge=.4, **go), crystal((0, .008, 0), (0, 1, 0), .020, .017, 8, 3, stuff=STONE, col=hexc('c8203a'), glow=.2)]).map(onto(o[i]), P[i] + o[i] * .012 - A(0, .030, 0) * s, s), b)
    for p, n, b, z in f.shoulders: T = onto(n); r = .085 * s * z; M.add(lathe([(0, .030), (r * .3, .028), (r * .4, .016), (r * .75, .016), (r, .020), (r * 1.08, .004), (r, -.02)], 20, edge=.3, **go).map(T, p + n * .012), b); M.add(crystal(p + n * .034, n, .026 * s, r * .28, 8, 1, stuff=STONE, col=hexc('2468c8'), glow=.18), b)
    for l in f.limbs: [cuff(M, l, t, .012 * s ** .5, .008, .006, edge=.4, **go) for t in (.40, .54)]


KITS = [k0, k1, k2, k3, k4, k5, k6, k7, k8, k9, k10]


def finish(path, sk, M, C, fit, own, sheer=False, looks=None, rays=36, tweak=None, ao=None):
    """Writes the family and its eleven clans. tweak(i, looks) may change the spell of a clan for this family."""
    def pad(ms):
        for q in ms: q.w = np.pad(q.w, ((0, 0), (0, len(sk.names) - q.w.shape[1])))
    pad(M.parts)
    for j, q in enumerate(M.parts):
        bad = ~(q.w.sum(1) > 1e-6) | ~np.isfinite(q.w).all(1)
        if bad.any(): print('  UNBOUND', os.path.basename(path), 'part', j, 'points', bad.sum(), 'of', len(bad), 'near', q.v[bad].mean(0).round(2))
    p = M.whole(); sk.meta.update(looks=looks or {}, sheer=sheer, pal={str(j + 1): own[n] for j, n in enumerate(('main', 'second', 'metal', 'cloth', 'glow', 'pale'))}, kind='beast'); a = ao if ao is not None else shade(p, rays) ** 1.1; save(path + '.bin', sk, p, C, a); tot = len(p.f); ks = []
    for i, k in enumerate(KITS):
        m = Model(sk); k(fit, m, np.random.default_rng(i * 13 + len(os.path.basename(path)))); pad(m.parts); q = m.whole(); L = dict(LOOKS[i]); L.update(pal=pal_of(i, own)); L = tweak(i, L) if tweak else L; s2 = Skel(); s2.names, s2.parent, s2.pos = [], [], []; s2.meta = dict(looks=L, size=SIZE[i], clan=CLANS[i][0]); save(path + '-%02d.bin' % i, s2, q, None, shade(q, 16, .12)); ks.append(len(q.f))
    print(os.path.basename(path), 'points', len(p.v), 'faces', tot, 'bones', len(sk.names), 'clans', ks)
