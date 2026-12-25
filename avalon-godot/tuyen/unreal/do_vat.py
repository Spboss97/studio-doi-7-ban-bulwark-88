"""Houses, mill, forge, stalls, trees: each made the way the real thing is put together. Local frame: the ridge along x, the foot at z = 0."""
import numpy as np
from khoi import *
OAK, CHAR, PLASTER, GREY = np.array([.315, .245, .185]), np.array([.10, .085, .075]), np.array([.72, .63, .49]), np.array([.47, .45, .42])
def tint(c, n, v=.14): c = np.asarray(c, float); return np.clip(c[None] * (1 + (R.rand(n, 1) - .5) * 2 * v) + (R.rand(n, 3) - .5) * .03, 0, 1)
X, Y, Z = np.eye(3)

def stones(b, a, e, z0, z1, holes=(), deep=.17, size=.42, col=GREY):
    """a wall of field stones in courses from a to e; holes: (from, to, low, high) along the wall"""
    a, e = np.array(a, float), np.array(e, float); l = np.linalg.norm(e - a); d = (e - a) / l; n = np.array([d[1], -d[0]]); at, half, z = [], [], z0
    while z < z1 - .06:
        h = min(R.uniform(.2, .34), z1 - z); h = z1 - z if z1 - z - h < .12 else h; u = -.04
        while u < l:
            w = R.uniform(.6, 1.45) * size; w = min(w, l + .04 - u); w = l + .04 - u if l - u - w < .14 else w; m = u + w / 2
            if not any(p - .02 < u + w and u < q + .02 and lo < z + h - .03 and z + .03 < hi for p, q, lo, hi in holes): at.append([m, z + h / 2]); half.append([w / 2 + .004, h / 2 + .004])
            elif w > .22 and not any(p < m < q and lo < z + h / 2 < hi for p, q, lo, hi in holes):
                lo_, hi_ = u, u + w
                for p, q, lo, hi in holes:
                    if lo < z + h - .03 and z + .03 < hi: hi_ = min(hi_, p) if lo_ < p else hi_; lo_ = max(lo_, q) if hi_ > q else lo_
                if hi_ - lo_ > .08: at.append([(lo_ + hi_) / 2, z + h / 2]); half.append([(hi_ - lo_) / 2, h / 2 + .004])
            u += w
        z += h
    at, half = np.array(at), np.array(half); k = len(at); P = np.c_[a + at[:, :1] * d + n * (R.rand(k, 1) - .4) * .06, at[:, 1]]
    b.stamp('stone', STONE, np.stack([[*d, 0], [-n[0], -n[1], 0], Z], -1), P, np.c_[half[:, 0], np.full(k, deep), half[:, 1]], np.clip(col * np.array([.92, .89, .83]) * (1 + (R.rand(k, 1) - .5) * .5), 0, 1), .22)

def lathe(b, stuff, prof, col, n=20, at=(0, 0, 0)):      # profile [(radius, z)...]
    p = np.array(prof, float); w = np.linspace(0, 2 * np.pi, n + 1); V = np.stack([p[:, None, 0] * np.cos(w), p[:, None, 0] * np.sin(w), np.repeat(p[:, None, 1], n + 1, 1)], -1).reshape(-1, 3) + at
    F = [t for i in range(len(p) - 1) for j in range(n) for q in [i * (n + 1) + j] for t in ([q, q + 1, q + n + 2], [q, q + n + 2, q + n + 1])]; b.tris(stuff, V, F, col, np.stack([V[:, 2], np.tile(w, len(p)) * .4], 1))

def planks(b, stuff, o, x, y, lx, ly, w=.2, t=.035, col=OAK, gap=.012, rough=.05):
    """boards that run along x, laid side by side along y"""
    n = max(1, round(ly / w)); w = ly / n; z = np.cross(x, y); i = np.arange(n); long = lx / 2 * (1 - R.rand(n) * rough); c = np.asarray(o) + np.outer((i + .5) * w, y) + np.outer(lx / 2 + (R.rand(n) - .5) * lx * rough * .5, x) + np.outer((R.rand(n) - .5) * .02, z)
    b.stamp(stuff, BOX, np.stack([x, y, z], -1), c, np.c_[long, np.full(n, w / 2 - gap / 2), np.full(n, t / 2)], tint(col, n, .22))

def window(b, at, x, n, w, h, broken=False):      # frame, cross bars, the dark room behind; at: the middle, on the wall
    up = Z; at = np.asarray(at, float); M = np.stack([x, -n, up], -1); b.box('dark', at + n * .012, [w / 2, .02, h / 2], [.02, .017, .015], M)
    for s in (-1, 1): b.box('timber', at + x * s * w / 2 + n * .05, [.05, .07, h / 2 + .05], tint(OAK, 1)[0], M); b.box('timber', at + up * s * h / 2 + n * .05, [w / 2 + (.12 if s < 0 else .05), .07 + (.04 if s < 0 else 0), .05], tint(OAK, 1)[0], M)
    b.box('timber', at + n * .045, [.022, .025, h / 2], OAK, M)
    if not broken: b.box('timber', at + n * .045, [w / 2, .025, .022], OAK, M)

def frame(b, a, e, z0, z1, open_=(), soot=0.):
    """timber frame filled with clay: sill, plate, posts, a rail, braces at both ends; open_: bays with a window"""
    a, e = np.array(a, float), np.array(e, float); l = np.linalg.norm(e - a); d2 = (e - a) / l; d, n = np.array([*d2, 0]), np.array([d2[1], -d2[0], 0]); M = np.stack([d, -n, Z], -1); m = np.array([*(a + e) / 2, (z0 + z1) / 2]); h = z1 - z0
    b.box('plaster', m - n * .06, [l / 2, .07, h / 2], PLASTER * R.uniform(.88, 1.04) * (1 - soot), M); k = max(2, round(l / 1.35)); P = lambda u, z: np.array([*(a + d2 * u), z]) + n * .035; bay = l / k; w = lambda: R.uniform(.15, .2)
    for i in range(k + 1): b.beam('timber', P(i * bay, z0), P(i * bay, z1), w(), .13, tint(OAK * (1 - soot), 1), n, STONE, .05)
    for z in (z0 + .08, z1 - .08): b.beam('timber', P(-.12, z), P(l + .12, z), .18, .15, tint(OAK * (1 - soot), 1), n, STONE, .05)
    for i in range(k):
        if i in open_: window(b, P(i * bay + bay / 2, (z0 + z1) / 2 + .08), d, n, min(.72, bay * .56), h * .46, R.rand() < .3); b.beam('timber', P(i * bay, z0 + h * .3 - .06), P((i + 1) * bay, z0 + h * .3 - .06), .1, .1, tint(OAK, 1), n); continue
        if i in (0, k - 1): s = i == 0; b.beam('timber', P(i * bay + (.06 if s else bay - .06), z1 - .15), P(i * bay + (bay - .06 if s else .06), z0 + .15), .13, .1, tint(OAK * (1 - soot), 1), n, STONE, .05)
        else: b.beam('timber', P(i * bay, z0 + h * .52), P((i + 1) * bay, z0 + h * .52), .12, .1, tint(OAK * (1 - soot), 1), n, STONE, .05)

def inside(u, v, holes):
    o = np.zeros(np.shape(u), bool)
    for u0, v0, ru, rv in holes:      # torn, not round: a skewed patch whose rim runs up and down with the straw, and smaller tears beside it
        a = (u - u0 + .35 * (v - v0)) / ru; b = (v - v0) / rv; o |= np.abs(a) ** 3 + np.abs(b) ** 3 < .35 + 1.3 * f2(u, v * .45, 2.6, u0 * 3 + 5)
        o |= (np.hypot(a / 1.7, b / 1.5) < 1) & (f2(u, v * .5, 2.1, v0 * 7 + 40) > .66)
    return o
def by_fire(u, v, holes):      # 1 at the edge of a hole, 0 a metre away
    o = np.zeros(np.shape(u))
    for u0, v0, ru, rv in holes: r = np.sqrt(((u - u0) / ru) ** 2 + ((v - v0) / rv) ** 2); o = np.maximum(o, np.clip(1 - (r - .9) / (.8 / min(ru, rv)), 0, 1) * (.35 + .9 * f2(u, v, 1.7, u0 + 60)))
    return o
def slope(b, top, x, down, l, s, holes, kind):
    """one side of a roof; top: the left end of the ridge as seen from outside, x along the ridge, down along the slope"""
    n = np.cross(x, -down); top = np.asarray(top, float); at = lambda u, v, h=0.: top + np.multiply.outer(u, x) + np.multiply.outer(v, down) + np.multiply.outer(np.broadcast_to(h, np.shape(u)), n)
    k = round(l / .62); us = np.linspace(.08, l - .08, k + 1)      # rafters under the skin, purlins under them
    for u in us:
        burnt = by_fire(np.array(u), np.array(s * .45), holes) > .2; c = CHAR * 2.1 if burnt else OAK * .8; end = s - .05
        if burnt and R.rand() < .3: cut = R.uniform(.25, .45) * s; b.beam('char', at(u, 0., -.1), at(u + R.uniform(-.1, .1), cut, -.12), .1, .12, c, n, STONE, .1); b.beam('char', at(u, end, -.1), at(u, cut + R.uniform(.8, 1.4), -.1), .1, .12, c, n, STONE, .1)
        else: b.beam('char' if burnt else 'timber', at(u, 0., -.1), at(u, end, -.1), .1, .12, c, n, STONE, .05)
    for v in np.arange(.5, s - .2, .62): b.beam('char', at(0., v, -.02), at(l, v + R.uniform(-.04, .04), -.02), .055, .04, CHAR * 2.2, n)
    if kind == 'shingle':
        U, V, W = [], [], []
        for r, v in enumerate(np.arange(s + .02, .12, -.27)):
            w = R.uniform(.17, .34, int(l / .2)); u = np.cumsum(w) - w + R.uniform(-.2, 0); g = (u + w > .02) & (u < l - .02); U += list((u + w / 2)[g]); V += [v] * g.sum(); W += list(w[g])
        U, V, W = map(np.array, (U, V, W)); g = ~inside(U, V, holes) & (R.rand(len(U)) > .012); U, V, W = U[g], V[g], W[g]; m = len(U); burn = by_fire(U, V, holes)[:, None]
        ang = R.normal(0, .035, m) + (R.rand(m) < .03) * R.normal(0, .25, m); lift = .085 + R.rand(m) * .03; c, q = np.cos(ang), np.sin(ang); ex = c[:, None] * x + q[:, None] * down; ey = unit(-(-q[:, None] * x + c[:, None] * down) - .085 * n); ez = np.cross(ex, ey)
        col = np.clip(np.array([.315, .29, .265]) * (1 + (R.rand(m, 1) - .5) * .5), 0, 1); col = col * (1 - .72 * burn) * (.86 + .3 * f2(U, V, .7, 3))[:, None]; P = top + np.outer(U, x) + np.outer(V - .17, down) + np.outer(lift, n); b.stamp('shingle', BOX, np.stack([ex, ey, ez], -1), P, np.c_[W / 2 - .006, .2 + R.rand(m) * .025, np.full(m, .013)], col)
        return
    h = .1; nu, nv = round((l + .5) / h), round((s + .25) / h); u = np.linspace(-.25, l + .25, nu + 1); v = np.linspace(-.08, s + .17, nv + 1); A, B_ = np.meshgrid(u, v, indexing='ij')
    keep = ~inside(A[:-1, :-1] + h / 2, B_[:-1, :-1] + h / 2, holes); edge = np.minimum(np.minimum(A - u[0], u[-1] - A), (v[-1] - B_)) ; course = ((B_ + .5 * f2(A, B_, 1.3)) % .95) / .95
    thick = .20 + .12 * np.sqrt(np.clip(edge / .35, 0, 1)) + .03 * course + .10 * (fbm(np.stack([A * 5, B_ * .9, A * 0], -1)) - .5) + .10 * (f2(A, B_, .9, 9) - .5); e = B_ + .10 * (noise(np.stack([A * 9, A * 0, A * 0], -1)) - .5) * (B_ > v[-2]); burn = by_fire(A, B_, holes); thick = thick - .09 * burn
    T, L = at(A, e, thick), at(A, e, -.02); c = np.array([.49, .415, .305]) * (.55 + .8 * fbm(np.stack([A * 11, B_ * 1.2, A * 0 + 4], -1)))[..., None] * (.80 + .4 * f2(A, B_, .6, 20))[..., None] * (.90 + .14 * course)[..., None] * (1 - .82 * burn ** 1.5)[..., None]
    i, j = np.nonzero(keep); q = lambda a, d: (i + a) * (nv + 1) + j + d; N = (nu + 1) * (nv + 1); VV = np.concatenate([T.reshape(-1, 3), L.reshape(-1, 3)]); CC = np.concatenate([c.reshape(-1, 3), c.reshape(-1, 3) * .35]); UU = np.tile(np.stack([B_.ravel(), A.ravel()], 1), (2, 1)); F = np.concatenate([np.stack([q(0, 0), q(0, 1), q(1, 1)], 1), np.stack([q(0, 0), q(1, 1), q(1, 0)], 1)]); g = np.cross(VV[F[0, 1]] - VV[F[0, 0]], VV[F[0, 2]] - VV[F[0, 0]]) @ n
    F = F if g > 0 else F[:, ::-1]; F = np.concatenate([F, F[:, ::-1] + N]); b.tris('thatch', VV, F, CC, UU, True); K = np.pad(keep, 1); side = []
    for di, dj, (a1, a2) in ((-1, 0, ((0, 0), (0, 1))), (1, 0, ((1, 1), (1, 0))), (0, -1, ((1, 0), (0, 0))), (0, 1, ((0, 1), (1, 1)))): o = ~K[i + 1 + di, j + 1 + dj]; p, r = q(*a1)[o], q(*a2)[o]; side += [np.stack([p, r, r + N], 1), np.stack([p, r + N, p + N], 1)]
    side = np.concatenate(side); b.tris('thatch', VV, np.concatenate([side, side[:, ::-1]]), CC * .7, UU)
    rim = np.zeros_like(keep); rim[i, j] = [(~K[a:a + 3, d:d + 3]).any() for a, d in zip(i, j)]; ri, rj = np.nonzero(rim); pick = np.r_[R.randint(0, len(ri), 5 * len(ri))]; ri, rj = ri[pick], rj[pick]; fi, fj = np.nonzero(keep); more = R.randint(0, len(fi), int(l * s * 26)); ri, rj = np.r_[ri, fi[more]], np.r_[rj, fj[more]]; m = len(ri)      # loose straws
    P = T[ri, rj] - n * R.rand(m)[:, None] * np.where(np.arange(m) < len(pick), .22, .01)[:, None] + np.outer(R.rand(m) * h, x); d = unit(down + np.outer(R.normal(0, .22, m), x) + np.outer(R.uniform(-.25, .16, m), n)); ln = R.uniform(.16, .42, m)[:, None]; wd = np.outer(R.uniform(.005, .012, m), x); V3 = np.stack([P - wd, P + wd, P + d * ln], 1).reshape(-1, 3); b.tris('straw', V3, np.arange(3 * m).reshape(-1, 3), np.repeat(np.clip(c[ri, rj] * R.uniform(.9, 1.6, (m, 1)), 0, 1), 3, 0), np.zeros((3 * m, 2)))

def chimney(b, x, y, z0, z1, w=.5):
    for a, e in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): stones(b, (x + a[0] * w, y + a[1] * w), (x + e[0] * w, y + e[1] * w), z0, z1, size=.34, deep=.12, col=GREY * .9)
    b.box('dark', [x, y, (z0 + z1) / 2 - .1], [w - .1, w - .1, (z1 - z0) / 2 - .06], [.03, .03, .03])
    for s in (-1, 1): b.beam('stone', [x - w - .12, y + s * w, z1 + .05], [x + w + .12, y + s * w, z1 + .05], .24, .13, GREY * .8, shape=STONE, wob=.1); b.beam('stone', [x + s * w, y - w, z1 + .05], [x + s * w, y + w, z1 + .05], .24, .13, GREY * .8, shape=STONE, wob=.1)

def lean_to(b, o, x, out, w, deep, z1, z0=2.0, posts=3):      # a board roof on posts against a wall
    o, x, out = map(np.asarray, (o, x, out)); d = unit(out * deep - Z * (z1 - z0)); l = np.hypot(deep, z1 - z0) + .3; p = o + Z * z1; planks(b, 'plank', p - x * .15, d, x, l, w + .3, .22, .04, OAK * 1.05, rough=.1)
    if np.cross(d, x)[2] < 0: pass
    for u in np.linspace(.1, w - .1, posts): q = o + x * u + out * deep; b.beam('timber', q, q + Z * z0, .14, .14, OAK, shape=STONE, wob=.05); b.beam('timber', p + x * u - Z * .08, q + Z * (z0 - .06), .1, .12, OAK)
    b.beam('timber', o + out * deep + Z * (z0 - .05), o + x * w + out * deep + Z * (z0 - .05), .14, .14, OAK, shape=STONE, wob=.05)

def door(b, at, x, n, w=.95, h=2.0):
    at = np.asarray(at, float); o = at + n * .02; planks(b, 'plank', o - x * w / 2, Z, x, h, w, .19, .05, OAK * .85, rough=0); M = np.stack([x, -n, Z], -1)
    for s in (-1, 1): b.box('timber', o + x * s * (w / 2 + .08) + Z * h / 2, [.09, .13, h / 2 + .05], OAK, M)
    b.box('timber', o + Z * (h + .1), [w / 2 + .22, .14, .1], OAK, M)
    for z in (.35, 1.6): b.box('metal', o + Z * z + n * .04, [w * .42, .012, .035], [.12, .11, .10], M)
    b.box('stone', at + n * .42 + Z * .08, [w / 2 + .3, .34, .1], GREY * .95, M)

def house(L=9., W=6., roof='shingle', holes=((.3, .4), (.7, .45)), chim=None, wing=None, dormer=False, lean=None, stone_all=True, soot=.0, h1=2.35, h2=2.35, scaffold=False):
    """two storeys: stones below, a timber frame that juts out above, a steep roof with what the fire left of it"""
    b = Body(); a, c = L / 2, W / 2; holes = [(q[0] * L, q[1] * 4.4, 1. + .4 * R.rand(), .85 + .35 * R.rand()) for q in holes]
    dx = L * .5; corners = [(-a, -c), (a, -c), (a, c), (-a, c)]
    for k in range(4):
        p, q = corners[k], corners[(k + 1) % 4]; l = np.hypot(q[0] - p[0], q[1] - p[1]); gap = [(dx - .55, dx + .55, 0, 2.1), (dx + 1.7, dx + 2.4, 1.05, 1.75)] if k == 0 else ([(l * .5 - .35, l * .5 + .35, 1.05, 1.75)] if k != 1 else [])
        stones(b, p, q, -.5, h1, gap); d = np.array([q[0] - p[0], q[1] - p[1], 0]) / l; n = np.array([d[1], -d[0], 0]); b.box('mortar', np.array([(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, h1 / 2 - .25]) - n * .09, [l / 2, .1, h1 / 2 + .25], [.21, .19, .165], np.stack([d, -n, Z], -1))
        for g in gap: m = np.array([p[0], p[1], 0]) + d * (g[0] + g[1]) / 2; (door(b, m, d, n) if g[2] == 0 else window(b, m + Z * 1.4 + n * .02, d, n, .62, .62))
    j = .28; A, C_ = a + j, c + j; z0, z1 = h1 + .12, h1 + .12 + h2; up = [(-A, -C_), (A, -C_), (A, C_), (-A, C_)]
    for y in np.linspace(-c, c, 6): b.beam('timber', [-A - .1, y, h1 + .03], [A + .1, y, h1 + .03], .17, .17, OAK * .9, shape=STONE, wob=.05)
    for x in np.linspace(-a, a, 9): b.beam('timber', [x, -C_ - .1, h1 + .02], [x, C_ + .1, h1 + .02], .16, .16, OAK * .9, shape=STONE, wob=.05)
    for k in range(4): l = 2 * (A if k % 2 == 0 else C_); m = round(l / 1.35); frame(b, up[k], up[(k + 1) % 4], z0, z1, (1, m - 2) if k % 2 == 0 else (m // 2,), soot * R.rand())
    b.box('dark', [0, 0, z0 + .02], [A - .1, C_ - .1, .05], CHAR); rise = C_ * 1.08; zr = z1 + rise
    for s in (-1, 1):      # gables: clay, a king post, a collar and two struts
        x = s * A; V = np.array([[x, -C_, z1], [x, C_, z1], [x, 0, zr]]); V = np.concatenate([V, V - [s * .14, 0, 0]]); F = [[0, 1, 2], [3, 5, 4]] if s > 0 else [[0, 2, 1], [3, 4, 5]]; b.tris('plaster', V, F, PLASTER * .95 * (1 - soot), V[:, 1:]); o = x + s * .035; u = [s, 0, 0]
        for p, q in (((0, z1), (0, zr - .1)), ((-C_ * .5, z1 + rise * .5), (C_ * .5, z1 + rise * .5)), ((-C_ * .5, z1), (0, z1 + rise * .5)), ((C_ * .5, z1), (0, z1 + rise * .5)), ((-C_, z1), (0, zr)), ((C_, z1), (0, zr))): b.beam('timber', [o, *p], [o, *q], .15, .12, tint(OAK, 1), u, STONE, .05)
        if R.rand() < .7: window(b, [x, 0, z1 + rise * .27], np.array([0, s, 0.]), np.array([s, 0, 0.]), .5, .5)
    over, ex = .42, .4; run = C_ + over; s_ = np.hypot(run, run * 1.08); zt = zr + .12; lr = 2 * (A + ex)
    for sd in (-1, 1): dn = unit(np.array([0, sd * 1., -1.08])); xx = np.array([-sd * 1., 0, 0]); H = holes if sd < 0 else [(lr * .55, 2.0, .7, .7)]; slope(b, [sd * lr / 2, 0, zt], xx, dn, lr, s_, H, roof)
    if roof == 'shingle':
        for sd in (-1, 1): d = unit(np.array([0, sd, -1.08])); b.stamp('plank', BOX, np.stack([X * -sd, d, np.cross(X * -sd, d)], -1), [0, 0, zt + .13] + d * .12, [lr / 2, .14, .02], OAK * .8)
    else:
        b.tube('thatch', np.c_[np.linspace(-lr / 2 - .22, lr / 2 + .22, 30), .03 * (R.rand(30) - .5), zt + .16 + .05 * R.rand(30)], np.full(30, .27), [.42, .33, .2], 12)
        for x in np.arange(-lr / 2 + .3, lr / 2, .95):
            for sd in (-1, 1): d = unit(np.array([0, sd, -1.08])); q = np.array([x + .05 * sd, 0, zt + .42]); b.beam('timber', q - d * .38, q + d * 1.0, .06, .06, OAK * .8, shape=STONE, wob=.2)
    if chim: x = chim[0] * L - a; y = chim[1] * C_; chimney(b, x, y, z1 if abs(chim[1]) < .9 else -.4, zr + .75 - abs(chim[1]) * rise * .35, .46)
    if dormer: d = Body(); w = 1.15; zz = z0 + .1; frame(d, (-w, -C_ - .5), (w, -C_ - .5), zz, z1 + .35, (0,) if False else (0, 1)); [d.box('plaster', [s * w, -C_ + .3, (zz + z1 + .35) / 2], [.06, .85, (z1 + .35 - zz) / 2], PLASTER * .9) for s in (-1, 1)]; V = [[-w, -C_ - .5, z1 + .35], [w, -C_ - .5, z1 + .35], [0, -C_ - .5, z1 + 1.6]]; d.tris('plaster', V, [[0, 1, 2]], PLASTER * .95, np.array(V)[:, [0, 2]]); [slope(d, [0, -C_ - .85 if sd > 0 else -C_ + 2.0, z1 + 1.72], np.array([0, sd, 0.]), unit(np.array([sd, 0, -1.08])), 2.85, 1.95, [], 'shingle') for sd in (-1, 1)]; [d.beam('timber', [s * w * .85, -C_, z0 - .5], [s * w * .85, -C_ - .5, zz], .13, .13, OAK) for s in (-1, 1)]; b.join(d, at=(.6, 0, 0))
    if lean == 'side': lean_to(b, [a + .1, -c, 0], Y, X, W * .8, 1.9, 2.75, 2.0)
    if lean == 'front': lean_to(b, [-a + .2, -c - .1, 0], X, -Y, L * .36, 1.9, 2.6, 2.0)
    if wing: o = house(wing, W * .82, 'shingle', ((.4, .45),), None, None, False, None, h1=h1, h2=h2); b.join(o, rot(-np.pi / 2), (L * .22, -c - wing / 2 + 1.2, -.02))
    if scaffold: b.join(scaffolding(L * .7), at=(-L * .1, c + 1.1, 0))
    return b

def scaffolding(l):
    b = Body()
    for y in (-.45, .75):
        for x in np.linspace(-l / 2, l / 2, 4): b.beam('timber', [x, y, 0], [x, y, 4.6], .1, .1, OAK, X, STONE, .1)
        for z in (1.9, 3.8): b.beam('timber', [-l / 2 - .3, y, z], [l / 2 + .3, y, z], .09, .09, OAK, shape=STONE, wob=.1)
        b.beam('timber', [-l / 2, y, .1], [l / 6, y, 3.8], .07, .07, OAK); b.beam('timber', [l / 2, y, .1], [-l / 6, y, 3.8], .07, .07, OAK)
    for z in (1.95, 3.85): planks(b, 'plank', [-l / 2 - .2, -.5, z + .06], X, Y, l + .4, 1.3, .26, .045, OAK * 1.1)
    b.beam('timber', [-l / 2 - .2, .75, 4.6], [l / 2 + .2, .75, 4.6], .07, .07, OAK); return b

def mill():
    """a smock mill: eight sides of boards on a round stone foot, a cap that turns, four sails alike"""
    b = Body(); w = np.arange(9) * np.pi / 4 + np.pi / 8; r0, r1, z0, z1 = 2.9, 1.95, 2.3, 8.6; ring = np.c_[np.cos(w), np.sin(w)]
    for k in range(8): gap = [(r0 * .765 / 2 - .5, r0 * .765 / 2 + .5, 0, 2.0)] if k == 5 else []; stones(b, ring[k] * (r0 + .12), ring[k + 1] * (r0 + .12), -.8, z0, gap, .24)
    d = ring[5] + ring[6]; n = np.array([*unit(d), 0]); door(b, n * r0 * .94, np.array([-n[1], n[0], 0]), n, .9, 1.95); lathe(b, 'mortar', [(r0 - .12, -.8), (r0 - .12, z0), (.1, z0)], [.2, .18, .16], 8)
    for k in range(8):
        P0, P1, Q0, Q1 = [np.array([*(ring[k + i] * r), z]) for r, z in ((r0 - .05, z0), (r1, z1)) for i in (0, 1)]; m = 9
        for i in range(m): t0, t1 = i / m, (i + .94) / m; A, B_, C, D = P0 + (P1 - P0) * t0, P0 + (P1 - P0) * t1, Q0 + (Q1 - Q0) * t1, Q0 + (Q1 - Q0) * t0; o = np.array([*unit(ring[k] + ring[k + 1]), 0]) * R.uniform(0, .035); V = np.array([A, B_, C, D]) + o; b.tris('plank', np.concatenate([V, V - n * 0 - o * 0 - np.array([*unit(ring[k] + ring[k + 1]), 0]) * .05]), [[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2]], tint(OAK * .95, 1, .25)[0], np.tile([[0, 0], [0, .2], [z1 - z0, .2], [z1 - z0, 0]], (2, 1)) + R.rand(2) * 5)
        b.beam('timber', P0, Q0, .2, .2, OAK * .8, shape=STONE, wob=.05); e = np.array([*unit(ring[k] + ring[k + 1]), 0]); x = np.array([-e[1], e[0], 0])
        for t in (.02, .5, .98): b.beam('timber', P0 + (Q0 - P0) * t + e * .04, P1 + (Q1 - P1) * t + e * .04, .14, .14, OAK * .85)
        if k % 2: [window(b, (P0 + P1) / 2 * (1 - t) + (Q0 + Q1) / 2 * t + e * .06, x, e, .5, .62) for t in ((.3, .74) if k != 5 else (.55,))]
    c = Body(); c.box('plank', [0, 0, .12], [2.35, 2.2, .1], OAK * .8)      # the cap, looking along -y
    for s in (-1, 1): V = np.array([[-1.9, s * 2.1, .2], [1.9, s * 2.1, .2], [0, s * 2.1, 2.3]]); c.tris('plank', V, [[0, 1, 2]] if s < 0 else [[0, 2, 1]], OAK, V[:, [2, 0]]); c.tris('plank', V, [[0, 2, 1]] if s < 0 else [[0, 1, 2]], CHAR, V[:, [2, 0]])
    for sd in (-1, 1): slope(c, [0, -2.5 if sd > 0 else 2.5, 2.42], np.array([0, sd, 0.]), unit(np.array([sd, 0, -1.08])), 5.0, 3.35, [(3.6, 1.5, .6, .7)] if sd > 0 else [], 'shingle')
    tip = np.array([0, -3.1, 1.15]); c.beam('timber', [0, 1.6, 1.0], tip + [0, -.25, 0], .34, .34, OAK * .75, shape=STONE, wob=.05); lathe(c, 'metal', [(.0, 0), (.3, .02), (.3, .12)], [.15, .14, .13], 10, (0, 0, -50)); S_ = Body()
    for k in range(4):      # one sail: a stock, bars across it, three laths along, boards on its leading side; what is left of the cloth differs
        q = Body(); long = 6.6; q.beam('timber', [0, 0, 0], [0, 0, long], .17, .15, OAK * .85, Y, STONE, .05)
        for z in np.arange(1.2, long, .42): q.beam('timber', [-.32, -.05, z], [1.25, -.05, z], .05, .045, OAK, Y)
        for x in (.42, .84, 1.24): q.beam('timber', [x, -.05, 1.15], [x, -.05, long - .05], .05, .05, OAK, Y)
        planks(q, 'plank', [-.34, -.09, 1.2], Z, X, long - 1.3, .3, .15, .02, OAK * 1.1); lo, hi = ((1.3, 4.7), (3.4, 6.4), (1.3, 2.9), (2.2, 5.6))[k]; g = np.linspace(0, 1, 9); u, v = np.meshgrid(g, np.linspace(0, 1, 18), indexing='ij'); rag = .16 * (noise(np.stack([u * 7, v * 0 + k, v * 0], -1)) - .5) * 4; V = np.stack([.05 + 1.18 * u, -.1 - .07 * np.sin(u * np.pi * 3) ** 2 - .03 * R.rand(*u.shape), lo + (hi - lo) * v + rag * (v > .97)], -1).reshape(-1, 3); F = [t for i in range(8) for j in range(17) for a in [i * 18 + j] if R.rand() > .06 for t in ([a, a + 18, a + 19], [a, a + 19, a + 1])]; q.tris('cloth', V, F, np.array([.52, .46, .36]), V[:, [0, 2]], True)
        a = k * np.pi / 2 + .62; S_.join(q, np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]))
    S_.box('timber', [0, -.08, 0], [.32, .16, .32], OAK * .7); return b, c, Body().join(S_, rot(np.pi / 2)), tip      # the cap apart, so that it may turn to the wind; the sails by themselves, their shaft along x, so that they may go round

def barrel():
    b = Body(); z = np.linspace(0, .95, 9); r = .29 + .075 * np.sin(z / .95 * np.pi)
    for k in range(14):
        a0, a1 = 2 * np.pi * k / 14, 2 * np.pi * (k + .95) / 14; V = np.concatenate([np.c_[r * np.cos(a), r * np.sin(a), z] for a in (a0, (a0 + a1) / 2, a1)]); F = [t for i in range(2) for j in range(8) for q in [i * 9 + j] for t in ([q, q + 9, q + 10], [q, q + 10, q + 1])]; b.tris('plank', V, F, tint(OAK * 1.05, 1, .2)[0], np.c_[V[:, 2], np.repeat([0, .08, .15], 9) + k], True)
    for h in (.08, .3, .65, .87): q = .295 + .075 * np.sin(h / .95 * np.pi); lathe(b, 'metal', [(q, h - .025), (q + .012, h - .02), (q + .012, h + .02), (q, h + .025)], [.17, .15, .13], 20)
    planks(b, 'plank', [-.27, -.27, .9], X, Y, .54, .54, .135, .02, OAK); return b
def crate(s=.36):
    b = Body()
    for ax in (0, 1):
        for sd in (-1, 1): e = np.eye(3); o = e[1 - ax] * sd * s - e[ax] * s; planks(b, 'plank', o + Z * .02, e[ax], Z, 2 * s, 2 * s - .04, .17, .03, OAK * 1.1, rough=0)
    for x in (-1, 1):
        for y in (-1, 1): b.beam('timber', [x * (s - .01), y * (s - .01), 0], [x * (s - .01), y * (s - .01), 2 * s], .08, .08, OAK)
    planks(b, 'plank', [-s, -s, 2 * s - .02], X, Y, 2 * s, 2 * s, .18, .03, OAK * 1.1, rough=0); return b
def stall(col):
    b = Body(); w, d = 1.5, .95
    for x in (-w, w):
        for y, h in ((-d, 2.1), (d, 2.45)): b.beam('timber', [x, y, 0], [x, y, h], .11, .11, OAK, X, STONE, .08)
        b.beam('timber', [x, -d - .15, 2.07], [x, d + .1, 2.47], .08, .08, OAK)
    for y, h in ((-d, 2.1), (d, 2.45)): b.beam('timber', [-w - .15, y, h], [w + .15, y, h], .08, .08, OAK)
    g = np.linspace(-1, 1, 17); u, v = np.meshgrid(g, g, indexing='ij'); z = 2.32 + .2 * v - .16 * (1 - u ** 2) * (1 - v ** 2) - .03 * np.cos(u * 9) * (1 - v * v); x, y = u * (w + .22), v * (d + .28); hang = (np.abs(v) > .99); z = z - hang * (.12 + .1 * noise(np.stack([u * 6, v, v * 0], -1))); V = np.stack([x, y, z], -1).reshape(-1, 3); F = [t for i in range(16) for j in range(16) for q in [i * 17 + j] if R.rand() > .012 for t in ([q, q + 17, q + 18], [q, q + 18, q + 1])]; b.tris('cloth', V, F, col, V[:, :2], True)
    planks(b, 'plank', [-w, -d + .05, .88], X, Y, 2 * w, 1.0, .2, .05, OAK * 1.1)
    for x in (-w + .2, w - .2): b.beam('timber', [x, -d + .15, 0], [x, -d + .15, .86], .09, .09, OAK, X); b.beam('timber', [x, -.05, 0], [x, -.05, .86], .09, .09, OAK, X)
    planks(b, 'plank', [-w + .1, -d + .02, .25], X, Z, 2 * w - .2, .55, .18, .03, OAK); c = crate(.2); b.join(c, rot(.2), (-1.0, -.45, .91)); b.join(c, rot(-.1), (.1, -.4, .91))
    n = 26; b.stamp('fruit', SOFT, np.eye(3), np.c_[.75 + R.normal(0, .16, n), -.42 + R.normal(0, .14, n), .97 + R.rand(n) * .1], np.full((n, 3), .055), tint([.55, .2, .09], n, .3)); b.join(crate(.3), rot(.4), (1.05, .5, 0)); b.join(barrel(), at=(-1.05, .5, 0)); return b
def well():
    b = Body(); n = 14; w = np.arange(n + 1) * 2 * np.pi / n; p = np.c_[np.cos(w), np.sin(w)]
    for k in range(n): stones(b, p[k] * 1.05, p[k + 1] * 1.05, -.2, .85, size=.4, deep=.2); b.beam('stone', [*(p[k] * 1.03), .92], [*(p[k + 1] * 1.03), .92], .5, .16, tint(GREY * 1.1, 1), shape=STONE, wob=.1)
    lathe(b, 'dark', [(.84, .9), (.84, -.7), (.01, -.7)], [.03, .04, .04], 20); lathe(b, 'dark', [(.01, -.7), (.84, -.7), (.84, .9)], [.05, .05, .05], 20); lathe(b, 'water', [(.83, -.3), (.01, -.3)], [.05, .08, .08], 20)
    for s in (-1, 1): b.beam('timber', [s * 1.3, 0, -.2], [s * 1.3, 0, 2.7], .2, .2, OAK, X, STONE, .06); b.beam('timber', [s * 1.3, -.95, 2.35], [s * 1.3, .95, 2.35], .13, .13, OAK); b.beam('timber', [s * 1.3, -.9, 2.35], [s * 1.3, 0, 3.3], .12, .12, OAK); b.beam('timber', [s * 1.3, .9, 2.35], [s * 1.3, 0, 3.3], .12, .12, OAK)
    b.beam('timber', [-1.3, 0, 3.3], [1.3, 0, 3.3], .13, .13, OAK)
    for sd in (-1, 1): slope(b, [sd * 1.65, 0, 3.42], np.array([-sd, 0, 0.]), unit(np.array([0, sd, -1.03])), 3.3, 1.7, [], 'shingle')
    b.tube('timber', [[-1.45, 0, 1.75], [1.75, 0, 1.75]], [.1, .1], OAK, 10); b.tube('metal', [[1.72, 0, 1.75], [1.75, 0, 1.4], [2.0, 0, 1.4]], [.02] * 3, [.15, .14, .13], 6); b.tube('rope', [[0, .1, 1.75], [0, .1, 1.1]], [.018, .018], [.45, .36, .22], 6)
    for z in range(9): b.tube('rope', [[-.25 + z * .06, .12 * np.cos(q), 1.75 + .12 * np.sin(q)] for q in np.linspace(0, 2 * np.pi, 13)], [.018] * 13, [.45, .36, .22], 5)
    lathe(b, 'plank', [(.01, .78), (.14, .78), (.18, 1.1), (.165, 1.1), (.13, .82), (.01, .82)], OAK, 14, (0, .1, 0)); return b
def wheel(r=.55):
    b = Body(); n = 28; w = np.linspace(0, 2 * np.pi, n + 1); P = np.c_[r * np.cos(w), 0 * w, r * np.sin(w)]
    b.beam('timber', P[:-1], P[1:], .08, .1, tint(OAK * .9, n), Y); Q = P * 1.1; b.beam('metal', Q[:-1], Q[1:], .07, .016, [.16, .14, .12], unit(P[:-1] + P[1:])); k = 10; a = np.arange(k) * 2 * np.pi / k; b.beam('timber', np.zeros((k, 3)), np.c_[np.cos(a), 0 * a, np.sin(a)] * r, .05, .06, OAK, Y); b.tube('timber', [[0, -.13, 0], [0, .13, 0]], [.09, .09], OAK, 10); b.tube('timber', [[0, -.13, 0], [0, -.131, 0]], [.09, .001], OAK, 10); return b
def cart():
    b = Body(); z = .72; planks(b, 'plank', [-1.0, -.5, z], X, Y, 2.0, 1.0, .17, .04, OAK)
    for s in (-1, 1): planks(b, 'plank', [-1.0, s * .52, z + .03], X, Z, 2.0, .45, .15, .03, OAK * 1.1); planks(b, 'plank', [s * 1.0, -.5, z + .03], Y, Z, 1.0, .45, .15, .03, OAK * 1.1); b.join(wheel(), at=(-.1, s * .72, .6)); b.beam('timber', [.9, s * .4, z - .06], [2.5, s * .34, .12], .08, .09, OAK, shape=STONE, wob=.05); [b.beam('timber', [x, s * .56, z - .05], [x, s * .58, z + .55], .06, .06, OAK, X) for x in (-.9, 0, .9)]
    b.beam('timber', [-.1, -.78, .6], [-.1, .78, .6], .09, .09, OAK); b.beam('timber', [-.1, -.45, .68], [-.1, .45, .68], .14, .1, OAK); return b
def lamp():
    b = Body(); b.beam('timber', [0, 0, -.4], [0, 0, 3.0], .15, .15, OAK * .8, X, STONE, .08); b.beam('timber', [-.2, 0, 2.8], [.85, 0, 2.8], .1, .1, OAK * .8, shape=STONE, wob=.08); b.beam('timber', [0, 0, 2.2], [.55, 0, 2.76], .08, .08, OAK * .8); c = np.array([.72, 0, 2.35]); b.tube('metal', [c + Z * .4, c + Z * .2], [.01, .01], [.1, .1, .1], 5)
    lathe(b, 'metal', [(.13, -.18), (.13, -.14), (.01, -.14)], [.12, .11, .1], 6, c); lathe(b, 'metal', [(.17, .12), (.03, .26), (.01, .26)], [.12, .11, .1], 6, c); b.box('glow', c - Z * .02, [.055, .055, .1], [1., .62, .25, 0.])
    for a in np.arange(6) * np.pi / 3: q = c + np.array([np.cos(a), np.sin(a), 0]) * .12; b.tube('metal', [q - Z * .16, q + Z * .13], [.009, .009], [.12, .11, .1], 4)
    return b
def fence(l=2.4):
    b = Body(); b.beam('timber', [0, 0, -.4], [R.uniform(-.05, .05), R.uniform(-.05, .05), 1.15], .14, .13, OAK * .9, X, STONE, .15)
    for z in (.42, .85): b.beam('timber', [-.1, .07, z + R.uniform(-.05, .05)], [l + .1, .07, z + R.uniform(-.05, .05)], .06, .12, tint(OAK, 1), shape=STONE, wob=.15)
    return b
def woodpile(l=2.2):
    b = Body(); r = .1
    for j in range(8):
        for i in range(int(l / .21) - j % 2 - j // 3): x = -l / 2 + .2 + i * .21 + (j % 2) * .105 + (j // 3) * .1; q = r * R.uniform(.8, 1.05); y = R.uniform(-.05, .05); b.tube('bark', [[x, y - .42, .1 + j * .175], [x, y + .42, .1 + j * .175]], [q, q], [.24, .18, .13], 8); [lathe_disc(b, [x, y + s * .42, .1 + j * .175], q, s) for s in (-1, 1)]
    for s in (-1, 1): b.beam('timber', [s * (l / 2 + .02), 0, 0], [s * (l / 2 + .1), 0, 1.6], .09, .09, OAK, X)
    return b
def lathe_disc(b, c, r, s): w = np.arange(8) * np.pi / 4; V = np.concatenate([[c], np.asarray(c) + np.c_[np.cos(w), 0 * w, np.sin(w)] * r]); F = [[0, 1 + (k + 1) % 8, 1 + k] if s > 0 else [0, 1 + k, 1 + (k + 1) % 8] for k in range(8)]; F = [f[::-1] for f in F]; b.tris('cut', V, F, tint([.55, .42, .27], 1)[0], V[:, [0, 2]] - np.asarray(c)[[0, 2]])
def bench():
    b = Body(); planks(b, 'plank', [-.8, -.17, .45], X, Y, 1.6, .34, .17, .05, OAK * 1.1); [b.beam('timber', [s * .6, y, 0], [s * .55, y * .7, .43], .07, .07, OAK) for s in (-1, 1) for y in (-.17, .17)]; return b
def forge():
    """a smithy open at three sides: posts, a shingle roof, a stone hearth with its chimney, an anvil on a block, a trough, tools"""
    b = Body(); a, c = 2.6, 1.9
    for x in (-a, 0, a):
        for y in (-c, c): b.beam('timber', [x, y, -.3], [x, y, 2.3], .2, .2, OAK, X, STONE, .06); s = np.sign(y); b.beam('timber', [x, y - s * .7, 2.3], [x, y, 1.7], .1, .1, OAK)
    for y in (-c, c): b.beam('timber', [-a - .3, y, 2.38], [a + .3, y, 2.38], .18, .18, OAK, shape=STONE, wob=.05)
    for x in (-a, 0, a): b.beam('timber', [x, -c, 2.4], [x, c, 2.4], .16, .16, OAK); b.beam('timber', [x, 0, 2.4], [x, 0, 4.2], .14, .14, OAK, X)
    for sd in (-1, 1): slope(b, [sd * (a + .45), 0, 4.4], np.array([-sd, 0, 0.]), unit(np.array([0, sd, -.92])), 2 * a + .9, 3.25, [(3.6, 1.7, .55, .6)] if sd < 0 else [], 'shingle')
    x = a - .2; chimney(b, x + .5, .55, -.3, 5.2, .55); stones(b, (x - 1.4, -.5), (x + .3, -.5), -.2, .85, size=.35); stones(b, (x - 1.4, 1.5), (x - 1.4, -.5), -.2, .85, size=.35); stones(b, (x + .3, 1.5), (x - 1.4, 1.5), -.2, .85, size=.35); b.box('mortar', [x - .55, .5, .4], [.8, .95, .4], [.18, .16, .15]); n = 60; b.stamp('coal', STONE, np.eye(3), np.c_[x - .6 + R.normal(0, .28, n), .5 + R.normal(0, .3, n), .85 + R.rand(n) * .1], np.full((n, 3), .06), np.where(R.rand(n, 1) < .45, [[1., .32, .06, .1]], [[.05, .045, .04, 1.]]), .5)
    o = np.array([-.3, -.3, 0]); lathe(b, 'bark', [(.27, 0), (.25, .52), (.01, .52)], [.26, .19, .13], 14, o); b.box('metal', o + Z * .58, [.2, .11, .05], [.17, .165, .16]); b.box('metal', o + Z * .7, [.12, .07, .08], [.17, .165, .16]); b.box('metal', o + Z * .84, [.27, .1, .07], [.2, .195, .19]); b.tube('metal', [o + [.25, 0, .85], o + [.42, 0, .87], o + [.56, 0, .89]], [.075, .05, .008], [.2, .195, .19], 10)
    b.beam('timber', o + [-.1, -.02, .95], o + [-.05, .4, .97], .03, .03, OAK); b.box('metal', o + [-.1, -.02, .95], [.09, .035, .035], [.18, .17, .165]); planks(b, 'plank', [-2.2, .9, .5], X, Y, 1.3, .5, .17, .04, OAK); [planks(b, 'plank', [-2.2, y, .5], X, Z, 1.3, .32, .16, .035, OAK) for y in (.9, 1.4)]; b.box('water', [-1.55, 1.15, .7], [.62, .23, .01], [.05, .07, .07]); [b.beam('timber', [-2.1 + k * 1.1, 1.15, 0], [-2.1 + k * 1.1, 1.15, .5], .1, .4, OAK) for k in (0, 1)]
    b.beam('timber', [-a, c, 1.7], [0, c, 1.7], .1, .06, OAK); [b.beam('metal', [-2.3 + k * .33, c - .06, 1.7], [-2.3 + k * .33, c - .06, 1.05 + .2 * R.rand()], .03, .03, [.18, .17, .16]) for k in range(7)]; b.join(barrel(), at=(-2.1, -1.3, 0)); return b

def rock(seed, flat=.75):
    r = np.random.RandomState(seed); V, _, F = _dense; V = V.copy(); V /= np.linalg.norm(V, axis=1, keepdims=True)
    for k in range(16): n = r.randn(3); n /= np.linalg.norm(n); d = r.uniform(.55, .85); h = V @ n; V -= np.outer(np.maximum(h - d, 0), n)
    V *= 1 + .10 * (fbm(V * 2.3 + seed * 3) - .5)[:, None] + .05 * (fbm(V * 8 + seed) - .5)[:, None]; V *= [r.uniform(.85, 1.2), r.uniform(.7, 1), flat]; c = GREY * .66 * (.72 + .55 * fbm(V * 3 + 9))[:, None] * np.array([1.0, .99, .96]); moss = np.clip((V[:, 2] - .25) * 2 + (fbm(V * 4 + 20) - .5) * 3, 0, 1)[:, None] * .45; b = Body(); b.tris('rock', V, F, c * (1 - moss) + np.array([.27, .26, .12]) * moss, V[:, :2], True); return b
def _join(sh): V, N, F = sh; key = np.round(V, 5); u, i = np.unique(key, axis=0, return_inverse=True); return u, u, i.reshape(-1)[F]
_dense = _join(_cube_ := __import__('khoi')._cube(18, 2.))

def tree(seed, kind):
    """trunk and boughs grown as tubes; autumn: leaves in bunches at the twigs; burnt: bare and black, broken off; birch: slim and pale; spruce"""
    r = np.random.RandomState(seed); b = Body(); tips = []; H = dict(autumn=8.5, burnt=8., birch=9., spruce=11.)[kind]; col = dict(autumn=[.21, .165, .125], burnt=[.06, .053, .05], birch=[.62, .60, .55], spruce=[.19, .145, .11])[kind]; stuff = dict(autumn='bark', burnt='charbark', birch='birch', spruce='bark')[kind]
    if kind == 'spruce':
        b.tube(stuff, np.c_[0 * np.arange(9), 0 * np.arange(9), np.linspace(-.3, H, 9)], np.linspace(.2, .02, 9), col, 9); P, C = [], []
        for z in np.arange(1.0, H - .1, .24):
            m = 7; R0 = (1 - z / H) * 2.3 + .15
            for a in r.rand() * 6 + np.arange(m) * 2 * np.pi / m + r.normal(0, .15, m):
                q = R0 * r.uniform(.8, 1.1); d = np.array([np.cos(a), np.sin(a), 0]); s = np.array([-d[1], d[0], 0]); k = max(4, int(q / .07)); t = np.linspace(.08, 1, k); mid = np.outer(t * q, d) + Z * z - np.outer(.28 * t ** 2 * q, Z) + np.outer(.12 * t * q, Z)
                for sg in (-1, 1): w = (.34 * (1 - t) + .07) * min(1, q); tip = mid + np.outer(sg * w, s) + np.outer(w * .7, d) - np.outer(w * .35, Z); P.append(np.stack([mid - d * .045, mid + d * .045, tip], 1).reshape(-1, 3)); C.append(np.repeat(np.clip(np.array([.10, .15, .075]) * r.uniform(.6, 1.5, (k, 1)) + t[:, None] * [.05, .05, .01], 0, 1), 3, 0))
        P, C = np.concatenate(P), np.concatenate(C); b.tris('leaf', P, np.arange(len(P)).reshape(-1, 3), C, np.zeros((len(P), 2))); return b
    def grow(p, d, l, rad, deep):
        n = max(4, int(l / .35)); pts, rr = [p], [rad]; bend = dict(autumn=.17, burnt=.10, birch=.10)[kind]
        for i in range(n): d = unit(d + r.normal(0, bend, 3) + Z * (.05 if deep else .02)); p = p + d * l / n; pts.append(p); rr.append(rad * (1 - .62 * (i + 1) / n))
        if deep == 0: rr[0] *= 1.55; rr[1] *= 1.12
        if deep >= 3 or rad < .02: rr[-1] = .004
        b.tube(stuff, np.array(pts), rr, np.asarray(col) * r.uniform(.85, 1.15), 10 if deep == 0 else 7 if deep < 2 else 4)
        if deep >= 3: tips.append(p); return
        if deep == 2: tips.append(p); tips.append(pts[n // 2 + 1])
        k = {0: 7 if kind != 'birch' else 11, 1: 5, 2: 4}[deep]
        for i in range(k):
            t = r.uniform(.38 if deep == 0 else .25, 1.0) if i else 1.; j = min(int(t * n), n); a = r.rand() * 2 * np.pi; side = unit(np.cross(d, [np.cos(a), np.sin(a), .3])); nd = unit(d * (.55 if deep else .6) + side * r.uniform(.55, 1.)); grow(pts[j], nd, l * r.uniform(.42, .66) * (.62 if kind == 'birch' and deep == 0 else .55 if kind == 'burnt' and deep == 0 else 1), rr[j] * r.uniform(.45, .7), deep + 1)
    grow(np.array([0, 0, -.4]), Z.copy(), H * (.8 if kind == 'burnt' else .58), dict(autumn=.27, burnt=.27, birch=.14)[kind], 0)
    if kind != 'burnt':
        T = np.array(tips); m = 34 if kind == 'autumn' else 30; n = len(T) * m; P = np.repeat(T, m, 0) + r.normal(0, .30, (n, 3)); x = unit(r.normal(0, 1, (n, 3))); y = unit(np.cross(x, r.normal(0, 1, (n, 3)))); s = r.uniform(.055, .095, (n, 1)); V = np.stack([P - x * s, P + y * s * .62, P + x * s * 1.15, P - y * s * .62], 1).reshape(-1, 3); q = np.arange(n)[:, None] * 4; F = np.concatenate([q + [0, 1, 2], q + [0, 2, 3]]); pal = np.array([[.54, .37, .17], [.46, .30, .15], [.56, .42, .19], [.40, .27, .14]]) if kind == 'autumn' else np.array([[.64, .49, .20], [.58, .41, .17]]); c = pal[r.randint(0, len(pal), n)] * r.uniform(.65, 1.15, (n, 1)) * (.62 + .5 * np.clip((P[:, 2:] - 3) / 5, 0, 1)); b.tris('leaf', V, F, np.repeat(np.clip(c, 0, 1), 4, 0), np.zeros((4 * n, 2)))
    return b
def shrub(seed, col):
    r = np.random.RandomState(seed); b = Body(); n = 1500; d = unit(r.normal(0, 1, (n, 3))); d[:, 2] = np.abs(d[:, 2]); P = d * r.uniform(.45, 1, (n, 1)) * [.75, .75, .7]; x = unit(r.normal(0, 1, (n, 3))); y = unit(np.cross(x, d + .1)); s = r.uniform(.04, .075, (n, 1)); V = np.stack([P - x * s, P + y * s * .6, P + x * s, P - y * s * .6], 1).reshape(-1, 3); q = np.arange(n)[:, None] * 4; b.tris('leaf', V, np.concatenate([q + [0, 1, 2], q + [0, 2, 3]]), np.repeat(np.clip(np.asarray(col) * r.uniform(.5, 1.25, (n, 1)), 0, 1), 4, 0), np.zeros((4 * n, 2)))
    for k in range(14): e = P[k] * .9; b.tube('bark', [[0, 0, -.1], e * .5, e], [.018, .012, .004], [.2, .15, .11], 4)
    return b
def tuft(seed, n=34, high=.42, dry=.6):
    r = np.random.RandomState(seed); a = r.rand(n) * 6.28; o = np.c_[r.normal(0, .13, (n, 2)), np.zeros(n)]; d = np.c_[np.cos(a), np.sin(a), 0 * a]; s = np.c_[-d[:, 1], d[:, 0], 0 * a]; h = high * r.uniform(.5, 1.2, n)[:, None]; w = r.uniform(.005, .010, n)[:, None]; lean = r.uniform(.1, .55, n)[:, None] * h
    V = np.stack([o - s * w, o + s * w, o + d * lean * .35 + Z * h * .6 - s * w * .7, o + d * lean * .35 + Z * h * .6 + s * w * .7, o + d * lean + Z * h], 1).reshape(-1, 3); q = np.arange(n)[:, None] * 5; F = np.concatenate([q + [0, 1, 3], q + [0, 3, 2], q + [2, 3, 4]]); mix = (r.rand(n) < dry)[:, None]; c = np.where(mix, [[.56, .40, .16]], [[.33, .31, .12]]) * r.uniform(.7, 1.2, (n, 1)); C = (c[:, None] * np.array([.45, .45, .85, .85, 1.15])[None, :, None]).reshape(-1, 3); b = Body(); b.tris('grass', V, F, np.clip(C, 0, 1), np.repeat(np.array([[0, 0], [0, 0], [.6, 0], [.6, 0], [1, 0]]), 1, 0)[np.tile(np.arange(5), n)]); return b
def fallen(seed, n=26):      # leaves on the ground
    r = np.random.RandomState(seed); P = np.c_[r.normal(0, .55, (n, 2)), r.uniform(.012, .04, n)]; a = r.rand(n) * 6.28; x = np.c_[np.cos(a), np.sin(a), r.normal(0, .25, n)]; y = np.c_[-np.sin(a), np.cos(a), r.normal(0, .25, n)]; s = r.uniform(.05, .085, (n, 1)); V = np.stack([P - x * s, P + y * s * .6, P + x * s, P - y * s * .6], 1).reshape(-1, 3); q = np.arange(n)[:, None] * 4; pal = np.array([[.60, .37, .15], [.48, .28, .13], [.64, .46, .19], [.36, .25, .15]]); b = Body(); b.tris('leaf', V, np.concatenate([q + [0, 1, 2], q + [0, 2, 3]]), np.repeat(pal[r.randint(0, 4, n)] * r.uniform(.7, 1.1, (n, 1)), 4, 0), np.zeros((4 * n, 2))); return b
def stake(seed, tall=3.4, r=.155):
    """a trunk with its bark mostly off, its head hewn to a point with an axe"""
    q = np.random.RandomState(seed); b = Body(); tip = min(.56, r * 3.6); z = np.r_[-min(.5, tall * .15), np.linspace(0, 1, 5) * (tall - tip)]; c = np.c_[np.cumsum(q.normal(0, .012, 6)), np.cumsum(q.normal(0, .012, 6)), z]; g = OAK * q.uniform(.85, 1.2) * [1.05, 1., .92]; b.tube('timber', c, r * np.array([1.06, 1.03, 1., .97, .95, .92]) * q.uniform(.96, 1.04, 6), np.clip(g, 0, 1), 9)
    e = c[-1]; off = np.r_[q.normal(0, .02, 2), 0]; cut = np.array([.56, .44, .30]) * q.uniform(.85, 1.1); w = q.rand() * 6 + np.linspace(0, 2 * np.pi, 7); ring = lambda k, h: np.c_[np.cos(w) * k, np.sin(w) * k, np.full(7, h)] + e + off * h / tip; V = np.concatenate([ring(r * .925, 0) - off * 0, ring(r * .62, tip * .43), ring(.012, tip)])
    F = [t for i in range(2) for j in range(6) for k in [i * 7 + j] for t in ([k, k + 1, k + 8], [k, k + 8, k + 7])]; b.tris('timber', V, F, np.clip(cut, 0, 1), np.stack([V[:, 2], np.tile(w, 3) * .15], 1)); return b
def rope(b, c, d, rx, rz, turns=3):      # a lashing round a rail and a stake: rings across d
    d = unit(np.asarray(d, float)); u = np.cross(d, Z); a = np.linspace(0, 2 * np.pi, 9)
    for i in range(turns): b.tube('rope', np.asarray(c) + d * (i - (turns - 1) / 2) * .035 + np.outer(np.cos(a) * rx, u) + np.outer(np.sin(a) * rz, Z), np.full(9, .017), [.50, .40, .26], 5)
def gate(half, big):
    """the way goes along y, the land outside is at +y. big: a roofed gate with a stand for the watch beside it"""
    b = Body(); H = 4.9 if big else 3.9; r = .24 if big else .19; x0 = half + r
    def pole(x, y, h, rad, seed): q = stake(seed, h, rad); b.join(q, rot(seed), (x, y, 0))
    for sd in (-1, 1):
        for j, y in enumerate((-.55, .55) if big else (0,)): pole(sd * x0, y, H + (1.1 if big else .8), r, 50 + j + sd * 3)
        if big: b.beam('timber', [sd * x0, -.7, 1.0], [sd * x0, .7, 1.0], .16, .16, OAK, shape=STONE, wob=.06); b.beam('timber', [sd * x0, -.7, 3.0], [sd * x0, .7, 3.0], .16, .16, OAK, shape=STONE, wob=.06)
        for y in ((-.55, .55) if big else (0,)): b.beam('timber', [sd * (half - .75), y, H - .25], [sd * (x0 - .1), y, H - 1.25], .15, .15, OAK, X, STONE, .06)
    for y in ((-.55, .55) if big else (0,)):
        for z in ((H - .15, H + .22) if big else (H - .15,)): b.beam('timber', [-x0 - .45, y, z], [x0 + .45, y, z], .24, .24, OAK * 1.05, shape=STONE, wob=.05)
        for sd in (-1, 1): rope(b, [sd * x0, y, H], X, r + .05, .30, 5)
    if big:      # a small roof over the lintels, sharpened stakes between them, a board to hang the name on
        for x in np.linspace(-x0, x0, 5): b.beam('timber', [x, 0, H + .3], [x, 0, H + 1.5], .13, .13, OAK, X); b.beam('timber', [x, -.55, H + .38], [x, .55, H + .38], .14, .14, OAK)
        for sd in (-1, 1): slope(b, [sd * (x0 + .7), 0, H + 1.85], np.array([-sd, 0, 0.]), unit(np.array([0, sd, -.72])), 2 * x0 + 1.4, 1.75, [], 'shingle')
        planks(b, 'plank', [-1.45, .72, H - .98], X, Z, 2.9, .66, .22, .06, OAK * 1.25)
        for x in (-1.2, 1.2): b.tube('metal', [[x, .72, H - .34], [x, .72, H - .12]], [.018, .018], [.12, .11, .1], 5)
    else:
        for k, x in enumerate(np.linspace(-half + .15, half - .15, 9)): q = stake(80 + k, 1.25 + .25 * np.sin(k * 2.2), .07); b.join(Body().join(q), np.eye(3), (x, 0, H - .1))
    for sd in (-1, 1):      # two leaves, thrown open inwards: pointed planks on two bars, iron straps
        a = -sd * np.radians(100 if sd < 0 else 96); M = np.stack([[np.cos(a) * -sd, np.sin(a) * -sd, 0], [-np.sin(a), np.cos(a), 0], Z], -1); o = np.array([sd * (half - .02), -.62 if big else -.12, 0]); w = half - .06; n = int(w / .2); T = 3.3 if big else 2.7; P = lambda x, y, z: o + M @ np.array([x, y, z])
        for i in range(n): x = (i + .5) * w / n; h = T + .12 * np.sin(i * 2.1) + R.uniform(-.05, .05); c = OAK * R.uniform(.9, 1.3); q = w / n / 2 - .006; t = .035; V = np.array([P(x + u * q, v * t, z) for v in (-1, 1) for u, z in ((-1, .1), (1, .1), (1, h - .28), (0, h), (-1, h - .28))]); F = [[0, 1, 2], [0, 2, 4], [2, 3, 4], [5, 7, 6], [5, 9, 7], [7, 9, 8]] + [t_ for i_ in range(5) for j_ in [(i_ + 1) % 5] for t_ in ([i_, i_ + 5, j_ + 5], [i_, j_ + 5, j_])]; b.tris('plank', V, F if sd < 0 else [f[::-1] for f in F], np.clip(c, 0, 1), np.c_[V[:, 2], V[:, 0]])
        for z in (.55, T - .75): b.beam('timber', P(.02, .09, z), P(w - .04, .09, z), .12, .17, OAK, shape=STONE, wob=.05); b.beam('metal', P(0, -.05, z), P(w * .72, -.05, z), .02, .09, [.12, .11, .1])
        b.beam('timber', P(.1, .09, .6), P(w - .15, .09, T - .85), .1, .13, OAK, shape=STONE, wob=.05)
        c = np.array([sd * (x0 - .02), (.55 if big else 0) + r + .35, 2.55]); b.beam('metal', c + [0, -.42, .3], c + [0, .04, .3], .03, .03, [.12, .11, .1]); lathe(b, 'metal', [(.13, -.18), (.13, -.14), (.01, -.14)], [.12, .11, .1], 6, c); lathe(b, 'metal', [(.17, .12), (.03, .26), (.01, .30)], [.12, .11, .1], 6, c); b.box('glow', c - Z * .02, [.055, .055, .1], [1., .62, .25, 0.])
        for k in np.arange(6) * np.pi / 3: e = c + np.array([np.cos(k), np.sin(k), 0]) * .12; b.tube('metal', [e - Z * .16, e + Z * .13], [.009, .009], [.12, .11, .1], 4)
    if big:      # the watch's stand: four posts, a floor, a breastwork of stakes, a roof, a ladder
        cx, cy, f = x0 + 1.75, -2.0, 3.0; k = 1.05
        for u in (-k, k):
            for v in (-k, k): b.beam('timber', [cx + u, cy + v, -.4], [cx + u, cy + v, f + 2.35], .2, .2, OAK, X, STONE, .06)
            b.beam('timber', [cx + u, cy - k - .15, f - .12], [cx + u, cy + k + .15, f - .12], .17, .17, OAK, shape=STONE, wob=.05); b.beam('timber', [cx + u, cy - k, .5], [cx + u, cy + k, f - .3], .1, .1, OAK); b.beam('timber', [cx - k, cy + u, .5], [cx + k, cy + u, f - .3], .1, .1, OAK) if u > 0 else None; b.beam('timber', [cx - k - .2, cy + u, f + 2.3], [cx + k + .2, cy + u, f + 2.3], .14, .14, OAK, shape=STONE, wob=.05)
        planks(b, 'plank', [cx - k - .15, cy - k - .15, f], X, Y, 2 * k + .3, 2 * k + .3, .22, .05, OAK * 1.1)
        for i in range(11):
            e = -k + 2 * k * i / 10; [b.join(stake(100 + i, 1.15, .085), np.eye(3), (cx + u, cy + v, f + .02)) for u, v in ((e, k + .1), (k + .1, e), (-k - .1, e))]
        for sd in (-1, 1): slope(b, [cx + sd * (k + .45), cy, f + 3.15], np.array([-sd, 0, 0.]), unit(np.array([0, sd, -.6])), 2 * k + .9, 1.75, [], 'shingle')
        for u in (-.24, .24): b.beam('timber', [cx + u, cy - k - 1.0, 0], [cx + u, cy - k - .12, f + .9], .07, .07, OAK, X)
        for i in range(10): z = .3 + i * .3; y = cy - k - 1.0 + .88 * z / (f + .9); b.beam('timber', [cx - .28, y, z], [cx + .28, y, z], .05, .05, OAK)
    return b
