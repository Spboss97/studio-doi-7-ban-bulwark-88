"""Draughts, elixirs, things that somebody is looking for, and meals (Quan ly 4). python3 vat_thuoc.py [names] -> ra/vp-*.bin
Every bottle has a shape of its own, so that it is known in a small field of the bag. Slot 5 is the light of the thing."""
import os, sys
import arms, clans, gear
from gear import *
FINE = [1.]      # below 1 every turned and drawn thing has fewer sides and steps (see build)
_tube, _lathe = tube, lathe


def tube(path, r, sides=8, ref=None, cap=True, n=None, **kw):
    q = FINE[0]
    if q < 1:
        sides = max(min(sides, 4), round(sides * q))
        if n: n = max(5, round(n * q))
        elif len(path) >= 12:
            m = len(path); i = np.round(np.linspace(0, m - (m / round(m * q) if kw.get('closed') else 1), round(m * q))).astype(int); path = np.asarray(path, float)[i]; r = np.asarray(r, float)
            if r.ndim and len(r) == m: r = r[i]
            if ref is not None and np.ndim(ref) == 2: ref = np.asarray(ref)[i]
    return _tube(path, r, sides, ref, cap, n, **kw)


def lathe(prof, sides=20, bend=None, **kw): return _lathe(prof, sides if sides <= 8 else max(7, round(sides * FINE[0])), bend, **kw)


def whole(f):
    """A thorn counts its own points: it is made in full."""
    def g(*a, **k): q, FINE[0] = FINE[0], 1.; p = f(*a, **k); FINE[0] = q; return p
    return g


for m_ in (arms, clans, gear):
    m_.tube, m_.lathe = tube, lathe
    if hasattr(m_, 'spike'): m_.spike = whole(m_.spike)
spike = gear.spike
ALL = {}


def new(light='cfe4ff', **meta):
    def put(f): ALL[f.__name__] = (f, dict(pal={'5': light}, **meta)); return f
    return put


# ---------------------------------------------------------------- tools
def glass(prof, fill, n=26, sides=24, lobes=0, deep=0., twist=0., squash=1., glow=.05, dark=.28, lit=.85, smooth_=True):
    """A bottle: (radius, y) from the ground up; up to fill it is full of light."""
    P = curve(prof, n) if smooth_ else np.asarray(prof, float); P[:, 0] = np.maximum(P[:, 0], 0); p = lathe(np.concatenate([[[0, P[0, 1]]], P]), sides, stuff=STONE, slot=5, col=(1, 1, 1))
    if lobes: a = np.arctan2(p.v[:, 2], p.v[:, 0]); k = 1 + deep * np.cos(lobes * a + twist * p.v[:, 1]); p.v[:, [0, 2]] *= k[:, None]; p.n = normals_(p)
    p.v[:, 2] *= squash; k = smooth(fill, fill - .012, p.v[:, 1]); p.glow = glow * k; p.col = np.ones((len(p.v), 3)) * (dark + (lit - dark) * k)[:, None]; return p


def normals_(p):
    """New normals after a form was pressed; points that lie together share one."""
    n = normals(p.v, p.f); q = np.round(p.v, 5); _, i = np.unique(q, axis=0, return_inverse=True); i = i.ravel(); s = np.zeros((i.max() + 1, 3)); np.add.at(s, i, n); s = unit(s[i]); return np.where((s * p.n).sum(1, keepdims=True) < 0, -s, s)


def facet(p):
    """Flat faces with hard edges."""
    v = p.v[p.f].reshape(-1, 3); c = np.cross(p.v[p.f[:, 1]] - p.v[p.f[:, 0]], p.v[p.f[:, 2]] - p.v[p.f[:, 0]]); o = p.n[p.f].sum(1); c = np.where((c * o).sum(1, keepdims=True) < 0, -c, c); ok = np.linalg.norm(c, axis=1) > 1e-12; k = p.f[ok].ravel()
    return Part(p.v[k], np.arange(len(k)).reshape(-1, 3), np.repeat(unit(c[ok]), 3, 0), col=p.col[k] if np.ndim(p.col) == 2 else p.col, uv=p.uv[k], stuff=int(p.stuff[0]), slot=int(p.slot[0]), glow=np.broadcast_to(p.glow, len(p.v))[k].copy())


def cork(y, r, h=.022, col='8a6844'): return lathe([(r * .92, y - .004), (r, y + h * .7), (r * .86, y + h), (0, y + h)], 14, stuff=WOOD, col=hexc(col))
def lip(y, r, col=None, **kw): a = np.arange(26) / 26 * TAU; k = dict(stuff=STONE, slot=5, col=(.55, .55, .55)) if col is None else dict(stuff=METAL, col=col); k.update(kw); return tube(np.stack([np.cos(a) * r, 0 * a + y, np.sin(a) * r], 1), .0042, 7, closed=True, **k)
def loop(c, r, w, turn=None, n=30, sides=8, **kw): a = np.arange(n) / n * TAU; return tube(np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a], 1), w, sides, closed=True, **kw).map(turn, c)
def soil(p, dark, much=.5, f=30., low=.3): k = smooth(low, .75, noise(p.v, f))[:, None] * much; p.col = p.col * (1 - k) + np.asarray(dark) * k; return p
def oakleaf(L, col):
    t = np.linspace(0, 1, 40); w = L * .30 * np.sin(PI * np.clip(t, .02, 1) ** .75) ** .8 * (1 + .38 * np.sin(t * TAU * 4.2)); P = np.concatenate([np.stack([w, t * L], 1), np.stack([-w, t * L], 1)[::-1]]); u = np.linspace(-1, 1, 5); G = np.stack([np.stack([w * q, t * L, .10 * L * np.sin(t * 3) + .05 * L * np.abs(q)], 1) for q in u], 1)
    p = sheet(G, .0018, (0, 0, 1), hem=False, stuff=CLOTH, col=hexc(col)); p.col = p.col * (.72 + .5 * smooth(0, .02, np.abs(p.v[:, 0])))[:, None]; return join([p, tube([[0, -.18 * L, 0], [0, 0, .001], [0, .5 * L, .10 * L], [0, .9 * L, .06 * L]], [.0016, .0014, .0011, .0006], 5, n=10, stuff=WOOD, col=hexc('5a3c22'))])
def acorn(c, r, turn=None): return join([lathe(curve([(0, -r * 1.35), (r * .35, -r * 1.15), (r * .86, -r * .3), (r * .9, r * .25), (r * .6, r * .5)], 9), 12, stuff=WOOD, col=hexc('b5813f')), lathe(curve([(r * 1.12, r * .12), (r * 1.10, r * .5), (r * .6, r * .92), (0, r)], 8), 12, stuff=HIDE, col=hexc('5c4128')), tube([[0, r * .9, 0], [r * .15, r * 1.5, 0]], r * .13, 5, stuff=WOOD, col=hexc('4a3220'))]).map(turn, c)
def flower(c, r, up, petals, col, heart, wide=.42, rows=1, light=0.):
    R = onto(up); o = []
    for j in range(rows):
        for i in range(petals): a = (i + .5 * j) / petals * TAU; d = A(np.cos(a), .30 + .5 * j, np.sin(a)); o.append(leaf(r * (1 - .25 * j), r * wide, col, .5).map(frame(unit(A(-np.cos(a) * .3, 1, -np.sin(a) * .3)), unit(d))))
    q = ball((0, r * .10, 0), r * .24, 8, .7, stuff=GLOW if light else HIDE, col=heart)
    if light: q.glow[:] = light; light_(q)
    return join(o + [q]).map(R, c)
def veins(r_of, y0, y1, n, seed, w=.0022, glow=.9, wild=.9, twigs=2):
    """Glowing cracks that run over a turned thing whose radius at height y is r_of(y)."""
    g = np.random.default_rng(seed); o = []
    def line(a, y, da, dy, k, w_):
        t = np.linspace(0, 1, k); aa = a + da * t + np.cumsum(g.normal(size=k)) * wild * .10; yy = np.clip(y + dy * t + np.cumsum(g.normal(size=k)) * abs(y1 - y0) * .035, y0, y1); R = np.array([r_of(q) for q in yy]); P = np.stack([np.cos(aa) * R, yy, np.sin(aa) * R], 1); out = np.stack([np.cos(aa), 0 * aa, np.sin(aa)], 1)
        o.append(tube(P, np.stack([np.full(k, .0012), w_ * (1 - .75 * t)], 1), 5, ref=out, stuff=GLOW, slot=5, glow=glow)); return aa, yy
    for i in range(n):
        a = (i + g.uniform(-.3, .3)) / n * TAU; up = g.random() < .5; aa, yy = line(a, y0 if up else y1, g.uniform(-.9, .9), (y1 - y0) * g.uniform(.55, .95) * (1 if up else -1), 11, w)
        for j in range(twigs): k = int(g.integers(3, 8)); line(aa[k], yy[k], g.choice([-1, 1]) * g.uniform(.35, .7), (y1 - y0) * g.uniform(-.2, .25), 5, w * .7)
    return join(o)
def radius(prof): P = np.asarray(prof); return lambda y: float(np.interp(y, P[:, 1], P[:, 0]))
def plate_(r=.115, col='8a6239', y=.012): p = lathe([(0, 0), (r * .70, 0), (r * .96, y * .7), (r, y * 1.25), (r * .97, y * 1.55), (r * .82, y), (0, y * .92)], 34, stuff=WOOD, col=hexc(col), edge=.2); p.col = p.col * (.85 + .3 * noise(p.v * [1, 1, 5], 26))[:, None]; return p


# ---------------------------------------------------------------- five draughts
@new('ff4a34', turn=.25)
def ruou_manh():
    """The wine of fury: a drinking horn, stopped with red cloth."""
    P = curve([(-.092, .062, 0), (-.078, .024, 0), (-.034, .012, 0), (.018, .036, 0), (.048, .092, 0), (.052, .150, 0)], 30); t = np.linspace(0, 1, 30); p = tube(P, .0045 + .031 * t ** .85, 18, stuff=BONE, col=(1, 1, 1)); k = smooth(.03, .15, p.v[:, 1] + .35 * (p.v[:, 0] + .05))[:, None]; p.col = hexc('3a2a20') * (1 - k) + hexc('d9b98a') * k; soil(p, hexc('6a4a30'), .55, 38)
    R = lambda y: frame((0, 0, 1), (.03, 1, 0)); up = A(.052, .150, 0); o = [p, ring_(0, .0345, .020, GOLD, .003, 24).map(None, up + A(0, -.004, 0)), ring_(0, .0270, .010, GOLD, .003, 20).map(frame(A(0, 0, 1), P[19] - P[17]), P[18]), ball((-.093, .066, 0), .0085, 12, stuff=METAL, col=GOLD)]
    c = lathe(curve([(.034, .0), (.036, .010), (.028, .024), (.014, .032), (0, .034)], 10), 22, stuff=CLOTH, col=RED * 1.25).map(None, up); a = np.arctan2(c.v[:, 2], c.v[:, 0] - up[0]); c.v[:, 1] += .0022 * np.cos(a * 9); o += [c, wrap(-.002, .006, .035, hexc('c9a25a'), .003, .003, stuff=CLOTH).map(None, up + A(0, .006, 0)), tassel(up + A(.034, .008, .012), .060, RED * 1.2, 12, 5)]
    o += [gem_((.049, .118, .032), (.05, .1, 1), .0115, (.9, .8, .8), .10), loop((.049, .118, .0315), .0135, .0026, stuff=METAL, col=GOLD), tube([[.018, .150, -.004], [-.040, .162, -.008], [-.092, .125, -.006], [-.090, .070, 0]], np.tile([.0018, .006], (20, 1)), 6, n=20, shape=SQ, ref=A(0, 1, .01), stuff=LEATHER, col=hexc('5a3620'))]
    return o + [tube([[-.034 + x, .0, z], [-.034, .016, 0]], .0045, 7, stuff=METAL, col=BRASS) for x, z in ((-.022, .024), (-.022, -.024), (.024, .024), (.024, -.024))]


@new('d8881e', turn=.35)
def cao_soi():
    """Balm of oak: an open pot of bark, its lid leaning on it."""
    p = lathe([(0, 0), (.052, 0), (.060, .008), (.062, .030), (.060, .058), (.054, .060), (.050, .050), (.0, .050)], 40, stuff=WOOD, col=hexc('5f452e')); a = np.arctan2(p.v[:, 2], p.v[:, 0]); r = np.hypot(p.v[:, 0], p.v[:, 2]); k = np.abs(np.sin(a * 10 + 2.2 * np.sin(p.v[:, 1] * 90 + a * 3))) ** .6 * (r > .056); p.v[:, [0, 2]] *= (1 - .075 * (1 - k) * (r > .056))[:, None]; p.col = p.col * (.50 + .75 * k)[:, None]; p.n = normals_(p)
    c = Clay((-.056, .036, -.056), (.056, .082, .056), .003); c.ball((0, .046, 0), (.052, .014, .052), 0); q = np.linspace(0, TAU * 1.7, 26); c.path(np.stack([np.cos(q) * .030 * (1 - q / 13), .056 + .0008 * q, np.sin(q) * .030 * (1 - q / 13)], 1), np.full(26, .008), .006); b = c.part(900, stuff=STONE, col=hexc('c9832a'))
    lid = join([lathe([(0, 0), (.057, 0), (.061, .004), (.061, .011), (.050, .016), (0, .017)], 30, stuff=WOOD, col=hexc('8f6a42'), edge=.2), acorn((0, .036, 0), .0125, rot((1, 0, 0), PI))]).map(rot((0, 0, 1), -.95) @ rot((0, 1, 0), .4), (.088, .053, .012))
    return [p, b, lid, wrap(.022, .034, .0605, hexc('c2a878'), .005, .004, stuff=CLOTH), oakleaf(.085, '9a7a2c').map(frame((0, .85, .55), (-.75, .15, .55)), (-.022, .014, .060)), oakleaf(.070, '6f8a34').map(frame((.2, .9, .35), (.35, .1, .9)), (-.030, .010, .058)), acorn((.020, .012, .078), .0105, rot((0, 0, 1), 1.35)), acorn((.000, .011, .086), .0090, rot((1, 0, 0), 1.2))]


@new('9fe8ff', turn=.2)
def thuoc_gio():
    """The draught of wind feet: a bottle turned like a gust, with wings."""
    p = glass([(.018, .0), (.034, .010), (.044, .042), (.036, .082), (.019, .122), (.0125, .150), (.0125, .176)], .128, 34, 40, 5, .13, 34.); o = [p, lip(.176, .0145), cork(.174, .0115, .020, 'c9b48a')]
    for s in (1, -1):
        for i, (L, a) in enumerate(((.088, .95), (.074, 1.32), (.056, 1.72))): o.append(plume(L, .0125, hexc('f4f7fa'), hexc('a9c6d8'), -.22, i, 0).map(rot((0, 1, 0), 0 if s > 0 else PI) @ rot((0, 0, 1), -a), (s * .012, .150 - .004 * i, .002 * i)))
    return o + [ring_(.150, .0135, .016, SILVER, .003), gem_((0, .150, .0150), (0, 0, 1), .0062, (1, 1, 1), .5)]


@new('62f0a4', turn=.3)
def thuoc_hoi():
    """The draught of slow healing: a gourd out of whose stopper something grows."""
    p = glass([(.022, 0), (.044, .014), (.053, .044), (.042, .076), (.022, .094), (.029, .112), (.033, .128), (.024, .148), (.013, .158), (.012, .170)], .142, 40, 28); o = [p, lip(.170, .0138), cork(.168, .0112)]
    o += [wrap(.088, .100, .0235, hexc('b89a66'), .0045, .004, stuff=CLOTH), slab(round_([(-.012, .016), (-.012, -.018), (0, -.026), (.012, -.018), (.012, .016), (0, .020)], 24), .004, .0012, stuff=WOOD, col=hexc('b98f58')).map(rot((1, 0, 0), -.30), (.004, .060, .0575)), tube([[.004, .092, .026], [.004, .084, .046], [.004, .077, .053]], .0013, 5, n=8, stuff=CLOTH, col=hexc('b89a66'))]
    o += [tube([[.004 - .010, .060, .0605], [.004 + .010, .060, .0605]], .0016, 5, stuff=GLOW, slot=5, glow=.5), tube([[.004, .049, .0635], [.004, .071, .0575]], .0016, 5, stuff=GLOW, slot=5, glow=.5)]
    o += [tube([[0, .188, 0], [.003, .204, 0], [-.002, .222, .002]], .0022, 6, n=8, stuff=WOOD, col=hexc('7fae48'))] + [leaf(L, L * .30, hexc(c), .7).map(frame(unit(A(-np.cos(a) * .4, 1, -np.sin(a) * .4)), unit(A(np.cos(a), e, np.sin(a)))), (-.002 * (y > .21), y, 0)) for L, a, e, y, c in ((.052, .2, .55, .204, '6fb84a'), (.046, 3.3, .75, .212, '86cc58'), (.034, 1.7, 1.3, .222, 'a6e070'))]
    return o


@new('ffb52e', turn=.12)
def thuoc_qua():
    """The draught of the raven's eye: a flat black flask that looks back."""
    k = hexc('2c2338'); p = glass([(.012, .018), (.040, .034), (.056, .070), (.044, .106), (.018, .128), (.013, .140), (.013, .158)], 0, 34, 30, squash=.62); p.slot[:] = 0; p.glow[:] = 0; p.col = np.tile(k, (len(p.v), 1)) * (.8 + .9 * smooth(.02, .13, p.v[:, 1]))[:, None]; o = [p, lip(.158, .0148, SILVER), lathe([(.012, .156), (.015, .162), (.013, .172), (.006, .180), (0, .181)], 14, stuff=METAL, col=SILVER)]
    q = np.linspace(-1, 1, 14); up = np.stack([q * .040, .070 + .023 * (1 - q ** 2), .034 - .013 * q ** 2 + 0 * q], 1); lo = np.stack([q * .040, .070 - .020 * (1 - q ** 2), .034 - .013 * q ** 2], 1); G = np.stack([lo + (up - lo) * t + A(0, 0, .0035) * np.sin(t * PI) for t in np.linspace(0, 1, 5)], 0)
    o += [sheet(G, .002, (0, 0, 1), hem=False, stuff=STONE, slot=5, col=(.95, .80, .55), glow=.35), tube(up, .0034, 7, stuff=HIDE, col=hexc('15111c')), tube(lo, .0028, 7, stuff=HIDE, col=hexc('15111c')), lathe([(.0165, 0), (.0150, .0018), (0, .0030)], 22, stuff=STONE, slot=5, col=(.75, .38, .12), glow=.15).map(rot((1, 0, 0), PI / 2), (0, .071, .0358)), slab(np.stack([np.cos(np.arange(16) / 16 * TAU) * .0052, np.sin(np.arange(16) / 16 * TAU) * .0135], 1), .004, .001, stuff=STONE, col=hexc('050406')).map(None, (0, .071, .0385)), ball((.006, .079, .0405), .0024, 6, stuff=GLOW, col=(1, 1, 1), glow=.8)]
    for a in (PI / 2, PI / 2 + 2.1, PI / 2 - 2.1): d = A(np.cos(a), 0, np.sin(a)); o += [tube([d * .006 + A(0, .012, 0), d * .034 + A(0, .024, 0), d * .046 + A(0, .012, 0), d * .058 + A(0, .0, 0)], [.0065, .006, .0052, .0012], 8, n=14, stuff=HIDE, col=hexc('4c4650')), spike(d * .046 + A(0, .014, 0), d + A(0, -.55, 0), .024, .0042, (0, -1, 0), .2, 7, 6, stuff=METAL, col=DARK)]
    return o + [ball((0, .012, 0), .0105, 12, stuff=HIDE, col=hexc('4c4650'))] + [plume(L, .011, hexc('1d1a2a'), hexc('4a4a8a'), .15 * s, i).map(rot((0, 0, 1), s * a) @ rot((1, 0, 0), .15), (-s * .012, .140, -.004)) for i, (s, a, L) in enumerate(((-1, 2.05, .075), (-1, 2.45, .062), (1, 2.05, .075), (1, 2.45, .062)))]


# ---------------------------------------------------------------- ten elixirs, one of every chapter
@new('ff8a3c', turn=.3)
def tl_01():
    """Balm of the ash: an old burnt pot with embers in it, and grass out of its cloth."""
    pr = curve([(.030, 0), (.052, .012), (.068, .046), (.060, .080), (.040, .098), (.036, .108)], 22); p = lathe(np.concatenate([[[0, 0]], pr]), 32, stuff=BONE, col=hexc('8d8a88')); soil(p, hexc('4a4646'), .7, 34); p.col *= (.65 + .45 * smooth(.0, .05, p.v[:, 1]))[:, None]; R = radius(pr); o = [p, veins(lambda y: R(y) + .0004, .006, .074, 6, 5, .0026, .8)]
    c = lathe(curve([(.052, .094), (.044, .104), (.040, .112), (.040, .122), (.026, .130), (0, .132)], 14), 36, stuff=CLOTH, col=hexc('b9ab94')); a = np.arctan2(c.v[:, 2], c.v[:, 0]); k = smooth(.108, .092, c.v[:, 1]); c.v[:, [0, 2]] *= (1 + .16 * k * np.cos(a * 8 + 1))[:, None]; c.v[:, 1] += .004 * k * np.cos(a * 5); c.n = normals_(c); soil(c, hexc('6e6258'), .5, 40)
    o += [c, wrap(.108, .118, .0405, hexc('7a4a2a'), .004, .0035, stuff=CLOTH)]; g = np.random.default_rng(2)
    for i in range(11): a = i * 2.4; t = g.uniform(.15, .75); d = unit(A(np.cos(a) * t, 1, np.sin(a) * t)); L = g.uniform(.045, .080); o.append(leaf(L, .0042, hexc('9fb86a') * g.uniform(.8, 1.15), .5).map(frame(unit(A(np.cos(a), -.2, np.sin(a))), d), A(np.cos(a), 0, np.sin(a)) * .008 + A(0, .128, 0)))
    return o + [ball(A(np.cos(b) * .020, y, np.sin(b) * .020), .0042, 7, stuff=GLOW, slot=5, glow=.9) for b, y in ((.6, .188), (2.7, .176), (4.6, .194))]


@new('c4ffb0', turn=.1)
def tl_02():
    """Water of the stag's orchid: a drop of glass between two antlers."""
    p = glass([(.010, .022), (.030, .034), (.042, .064), (.034, .098), (.016, .130), (.0105, .150), (.0105, .164)], .120, 34, 26); o = [p, lip(.164, .0125, SILVER), cork(.162, .0098)]; b = lathe([(0, 0), (.050, 0), (.054, .006), (.050, .016), (.034, .022), (.028, .030), (0, .030)], 28, stuff=WOOD, col=hexc('6e4c30'), edge=.2); o.append(b)
    for s in (1, -1):
        P = curve([(s * .030, .014, 0), (s * .066, .048, -.004), (s * .080, .096, -.010), (s * .066, .146, -.004), (s * .042, .176, .004)], 20); t = np.linspace(0, 1, 20); o.append(tube(P, .0086 * (1 - .72 * t) + .0008, 9, stuff=BONE, col=hexc('e2d4b0')))
        for k, d, L in ((3, (.75, .10, .55), .034), (7, (1, .75, .05), .050), (11, (.95, 1, .10), .052), (15, (.75, 1.2, -.05), .042), (13, (-.55, 1, .35), .026)): o.append(spike(P[k], (s * d[0], d[1], d[2]), L, .0066 * (1 - .5 * t[k]), (-s * .25, 1, 0), .30, 8, 7, stuff=BONE, col=hexc('efe4c6')))
    o += [flower((.010, .134, .018), .026, (.25, .35, 1), 5, hexc('fbf6ff'), hexc('d06ab0'), .46), flower((-.016, .118, .024), .020, (-.45, .1, 1), 5, hexc('f2e6fa'), hexc('d06ab0'), .46)]
    return o + [leaf(.058, .010, hexc('4f8a44'), .8).map(frame((0, .5, 1), (s, -.35, .5)), (s * .010, .124, .018)) for s in (1, -1)] + [wrap(.126, .136, .0185, hexc('cfc3a4'), .0035, .003, stuff=CLOTH)]


@new('b48cff', turn=.2)
def tl_03():
    """Wine of the night lotus: a round flask that a lotus holds."""
    p = glass([(.014, .020), (.032, .030), (.040, .056), (.030, .084), (.013, .104), (.0105, .134), (.0150, .162), (.0165, .170)], .100, 36, 26); o = [p, ball((0, .182, 0), .0145, 14, 1.15, stuff=STONE, slot=5, col=(.9, .9, 1.), glow=.18), lip(.170, .0170, SILVER), ring_(.112, .0118, .010, SILVER, .003)]
    for n, L, w, e, c, y, r in ((9, .088, .021, .28, 'e7a6cf', .010, .010), (8, .080, .021, .95, 'f3c6e2', .013, .012), (7, .064, .018, 1.9, 'fff0fa', .016, .016)):
        for i in range(n):
            a = (i + (.5 if e > .5 and e < 1.5 else 0)) / n * TAU; t = np.linspace(0, 1, 7); W = w * np.sin(PI * np.clip(t, .05, .985) ** .72) ** .85; u = np.linspace(-1, 1, 5); H = L * (t * e / np.hypot(1, e) + .34 * t ** 2.2); F = L * t / np.hypot(1, e) * (1 - .22 * t ** 2) + r; G = np.stack([np.stack([W * q, y + H + .28 * W * q * q, F - .10 * W * q * q], 1) for q in u], 1)
            s = sheet(G, .0016, (0, 1, -.4), hem=False, stuff=CLOTH, col=(1, 1, 1)); k = smooth(.0, .75, np.linalg.norm(s.v * [0, 1, 1] - [0, y, r], axis=1) / L)[:, None]; s.col = hexc(c) * (1 - k) + hexc('b05aa8') * k if n == 9 else hexc('fff6fb') * (1 - k) + hexc(c) * k; o.append(s.map(rot((0, 1, 0), a)))
    return o + [lathe([(0, 0), (.030, 0), (.036, .008), (.024, .022), (0, .024)], 20, stuff=CLOTH, col=hexc('4f7a4a'))] + [leaf(.090, .030, hexc('4a7f58'), .15).map(frame((0, 1, 0), (np.cos(a), .02, np.sin(a))), (0, .004, 0)) for a in (.5, 2.2, 3.9, 5.5)]


@new('8affb8', turn=.5)
def tl_04():
    """Balm of copper moss: a six-sided box of old copper."""
    y = [(.050, 0), (.050, .006), (.044, .010), (.050, .020), (.054, .030), (.054, .043), (.054, .057), (.054, .070), (.050, .077), (.046, .084)]; p = facet(lathe([(0, 0)] + y + [(0, .084)], 6, stuff=METAL, col=(1, 1, 1))); lid = facet(lathe([(.052, .084), (.055, .088), (.055, .096), (.040, .110), (.016, .122), (0, .123)], 6, stuff=METAL, col=(1, 1, 1))); o = []
    for q in (p, lid): k = smooth(.30, .62, noise(q.v + 3, 30) + .22 * smooth(.035, .0, q.v[:, 1]) + .10 * (q is lid))[:, None]; q.col = hexc('e07a3e') * (1 - k) + hexc('58c8a8') * k; q.stuff[:] = METAL; o.append(q)
    o += [loop((0, .138, 0), .0135, .0036, rot((0, 1, 0), .5), stuff=METAL, col=COPPER * 1.1), ball((0, .124, 0), .008, 10, stuff=METAL, col=COPPER * 1.1)]; g = np.random.default_rng(8)
    for i in range(6):      # studs, and a mark that shines on every second face
        a = (i + .5) / 6 * TAU; d = A(np.cos(a), 0, np.sin(a)); R = frame(d); w = .054 * np.cos(PI / 6)
        if i % 2 == 0: o += [loop(d * (w + .001) + A(0, .050, 0), .0135, .0022, R, 22, 6, stuff=METAL, col=GOLD), gem_(d * w + A(0, .050, 0), d, .0085, (1, 1, 1), .30, .006)]
        else: o += [box(d * w + A(0, .050, 0), (.030, .004, .004), R, .001, stuff=METAL, col=COPPER * .8), box(d * w + A(0, .050, 0), (.004, .030, .004), R, .001, stuff=METAL, col=COPPER * .8)]
    c = Clay((-.075, .075, -.075), (.075, .135, .075), .0036)
    for a, r, y_, s in ((.7, .046, .094, .017), (1.15, .050, .090, .013), (.35, .038, .103, .014), (.95, .030, .110, .013), (3.6, .048, .092, .012)): c.ball((np.cos(a) * r, y_, np.sin(a) * r), (s, s * .62, s), .008)
    c.bend(lambda q: .007 * (noise(q, 120) - .5)); m = c.part(900, stuff=HIDE, col=hexc('5f9a4a')); m.col = m.col * (.65 + .8 * noise(m.v, 90))[:, None]; o.append(m)
    for i in range(7): a = g.uniform(.2, 1.4); r = g.uniform(.028, .050); h = g.uniform(.016, .028); q = A(np.cos(a) * r, .100, np.sin(a) * r); e = q + A(g.normal() * .004, h, g.normal() * .004); o += [tube([q, e], .0011, 5, stuff=WOOD, col=hexc('8fbf5a')), ball(e, .0030, 6, stuff=GLOW, slot=5, glow=.6)]
    return o + [vine(.012, .082, .049, hexc('4f7a3c'), .75, .0028, 4, 0, None, 7, hexc('6fae58'), 1.2)]


@new('ffd45a', turn=.35)
def tl_05():
    """Water of the candle daisy: a bottle like a burning candle on its dish."""
    p = glass([(.0225, .014), (.0235, .020), (.0235, .110), (.0215, .124), (.0110, .132), (.0085, .136)], .100, 0, 24, smooth_=False, glow=.09); o = [p, lathe([(0, .004), (.030, .004), (.050, .010), (.062, .022), (.066, .023), (.064, .018), (.050, .003), (.030, 0), (0, 0)][::-1], 34, stuff=METAL, col=BRASS, edge=.3), ring_(.018, .0245, .014, BRASS, .003, 24), loop((-.080, .022, 0), .017, .0042, stuff=METAL, col=BRASS, n=22)]
    c = Clay((-.036, .055, -.036), (.036, .142, .036), .0028); c.cone((0, .114, 0), (0, .128, 0), .0245, .016, 0); g = np.random.default_rng(3)
    for i in range(9): a = (i + g.uniform(-.25, .25)) / 9 * TAU; L = g.uniform(.014, .050); q = A(np.cos(a), 0, np.sin(a)) * .0245; c.cone(q + A(0, .120, 0), q + A(0, .114 - L, 0), .0046, .0036, .006); c.ball(q + A(0, .113 - L, 0), .0050, .004)
    o += [c.part(1100, stuff=BONE, col=hexc('fbf0d2')), tube([[0, .130, 0], [.001, .142, 0]], .0016, 5, stuff=WOOD, col=hexc('2a2018'))]
    f = lathe(curve([(.002, .138), (.0105, .148), (.0095, .164), (.0035, .182), (0, .192)], 14), 14, stuff=GLOW, slot=5, col=(1, 1, 1), glow=.85); f.v[:, 0] += .004 * np.sin((f.v[:, 1] - .138) * 60); o.append(f)
    return o + [flower(q, r, n_, 11, hexc('fffaf0'), hexc('ffb830'), .20, 1, .35) for q, r, n_ in (((.036, .028, .034), .025, (.4, .75, .6)), ((-.012, .026, .050), .022, (-.1, .7, .8)), ((.054, .026, -.010), .020, (.7, .8, -.1)))] + [leaf(.042, .009, hexc('5f8f3a'), .4).map(frame((0, 1, .2), unit(A(np.cos(a), .2, np.sin(a)))), A(np.cos(a) * .030, .018, np.sin(a) * .030)) for a in (.35, 1.15, 2.1, 5.8)]


@new('28c8a0', turn=.25)
def tl_06():
    """The draught of black weed: a broad ferryman's bottle in a net."""
    pr = curve([(.040, 0), (.066, .012), (.076, .038), (.062, .066), (.030, .088), (.0155, .106), (.0135, .150)], 34); p = glass(pr, .070, 0, 30, smooth_=False, glow=.05, dark=.20, lit=.62); R = radius(pr); o = [p, lip(.150, .0160), cork(.148, .0125, .020, '6a5038')]; rope = hexc('b59a68')
    n = 9; yy = np.linspace(.004, .096, 17)
    for s in (1, -1):
        for i in range(n): a = i / n * TAU + s * (yy - .004) * 11.; r = np.array([R(q) for q in yy]) + .0015; o.append(tube(np.stack([np.cos(a) * r, yy, np.sin(a) * r], 1), .0017, 5, stuff=CLOTH, col=rope))
    o += [wrap(.094, .110, .0185, rope, .0045, .004, stuff=CLOTH), tube([[.018, .102, 0], [.052, .128, .006], [.046, .150, .004], [.014, .138, 0]], .0024, 6, n=16, stuff=CLOTH, col=rope)]; g = np.random.default_rng(5)
    for i, a in enumerate((1.25, 1.75, 2.5, .6, 4.2)):      # weed that hangs from its neck
        t = np.linspace(0, 1, 12); Y = .104 - (.094 + .012 * (i % 2)) * t; Y = np.maximum(Y, .003); b = a + .22 * np.sin(t * 6 + i); r = np.array([R(q) for q in Y]) + .0045 + .030 * smooth(.85, 1., t); W = .0075 * np.sin(PI * np.clip(t * .9 + .08, 0, 1)) ** .6 * (1 + .25 * np.sin(t * 25)); C = np.stack([np.cos(b) * r, Y, np.sin(b) * r], 1); d = np.stack([-np.sin(b), 0 * b, np.cos(b)], 1); o.append(sheet(np.stack([C - d * W[:, None], C + A(np.cos(a), 0, np.sin(a)) * .002, C + d * W[:, None]], 1), .0016, (np.cos(a), .2, np.sin(a)), hem=False, stuff=LEATHER, col=hexc('1f3a30') * g.uniform(.8, 1.5)))
    return o + [ball((.054 * np.cos(a), .009, .054 * np.sin(a) + .030), .0062, 9, stuff=STONE, slot=5, col=(.8, .8, .8), glow=.25) for a in (1.1, 1.9)] + [lathe([(0, 0), (.012, .002), (.010, .008), (0, .013)], 9, stuff=BONE, col=hexc('d9c9b0')).map(rot((0, 0, 1), .3), (.058, .002, .052))]


def rose(c, r, up, col):
    o = []
    for j, (n, R, e, w) in enumerate(((3, .42, 3.2, .50), (4, .66, 1.8, .56), (5, .95, .75, .60))):
        for i in range(n):
            a = (i + j * .37) / n * TAU; t = np.linspace(0, 1, 5); u = np.linspace(-1, 1, 4); W = r * w * np.sin(PI * np.clip(t * .82 + .10, 0, 1)) ** .5; H = r * R * t * e / np.hypot(1, e) * 1.3; F = r * .10 + r * R * t / np.hypot(1, e) + r * .20 * t ** 4; G = np.stack([np.stack([W * q, H - .10 * r * q * q * t, F - .55 * W * q * q], 1) for q in u], 1); o.append(sheet(G, .0014, (0, .2, 1), hem=False, stuff=CLOTH, col=np.asarray(col) * (.62 + .22 * j)).map(rot((0, 1, 0), a)))
    return join(o + [ball((0, r * .12, 0), r * .22, 8, stuff=CLOTH, col=np.asarray(col) * .5)]).map(onto(up), c)


@new('e8204a', turn=.2)
def tl_07():
    """Wine of the thorn rose: a tall bottle that a rose has climbed."""
    p = glass([(.030, 0), (.036, .004), (.0365, .020), (.0365, .118), (.032, .138), (.0150, .160), (.0130, .172), (.0130, .222)], .132, 0, 28, smooth_=False, glow=.02, lit=.60); o = [p, lip(.214, .0150), lathe([(.0145, .200), (.0150, .226), (.0125, .232), (0, .233)], 16, stuff=HIDE, col=hexc('5a1420'))]; k = hexc('4a5a2c')
    o += [vine(.004, .176, .036, k, 2.4, .0042, 7, 13, hexc('c9b48a'), 9, hexc('557a34'), .4)]; v = o[-1]; y = v.v[:, 1]; s = np.interp(y, [.12, .165, .18], [1, .52, .46]); v.v[:, [0, 2]] *= s[:, None]
    return o + [rose((.012, .100, .046), .034, (.2, .35, 1), hexc('d8243c')), rose((-.026, .044, .042), .023, (-.5, .3, 1), hexc('b81a34')), rose((.030, .146, .020), .019, (.8, .6, .6), hexc('e8405a'))] + [leaf(.040, .012, hexc('4f7a34'), .5).map(frame((0, .3, 1), unit(d)), c) for d, c in (((1, .3, .3), (.024, .096, .036)), ((-1, .5, .2), (-.010, .104, .038)), ((-1, -.3, .2), (-.036, .040, .034)), ((.2, -1, .4), (.010, .074, .042)))]


@new('ff2438', turn=.3)
def tl_08():
    """Wine of blood ice: a red heart in claws of ice."""
    o = [facet(glass([(.012, .022), (.034, .046), (.044, .074), (.030, .112), (.013, .136), (.012, .150)], .125, 0, 8, smooth_=False, glow=.05, lit=.66))]; ice = hexc('bfe6fa'); g = np.random.default_rng(4)
    for i in range(9): a = i / 9 * TAU + g.uniform(-.15, .15); L = g.uniform(.062, .098) if i % 2 == 0 else g.uniform(.036, .055); r = .030 if i % 2 == 0 else .044; o.append(crystal(A(np.cos(a) * r, -.002, np.sin(a) * r), A(np.cos(a) * .42, 1, np.sin(a) * .42), L, .0125 if i % 2 == 0 else .0095, 5, i, stuff=STONE, col=ice * g.uniform(.82, 1.08), glow=.02))
    o += [crystal((0, .146, 0), (.06, 1, .02), .062, .0135, 6, 3, stuff=STONE, col=ice, glow=.03), facet(lathe([(.012, .134), (.020, .140), (.020, .148), (.010, .152)], 8, stuff=METAL, col=SILVER))] + [crystal(A(np.cos(a) * .017, .144, np.sin(a) * .017), (np.cos(a) * .2, -1, np.sin(a) * .2), L, .0045, 5, i, stuff=STONE, col=hexc('e6f6ff')) for i, (a, L) in enumerate(((.2, .030), (1.4, .044), (2.5, .026), (3.6, .040), (4.9, .034)))]
    for i in range(22): a = g.uniform(0, TAU); q = g.uniform(.030, .062); o.append(crystal((np.cos(a) * q, .002, np.sin(a) * q), (np.cos(a) * g.uniform(.2, 1.1), 1, np.sin(a) * g.uniform(.2, 1.1)), g.uniform(.014, .034), g.uniform(.0028, .0055), 5, i + 20, stuff=STONE, col=ice * g.uniform(.9, 1.1)))
    o += [flower((np.cos(a) * .043, y, np.sin(a) * .043), .012, (np.cos(a), .1, np.sin(a)), 6, hexc('eef9ff'), hexc('ffffff'), .16) for a, y in ((1.35, .082), (2.6, .070), (.3, .068), (4.4, .080))]
    c = Clay((-.072, -.004, -.072), (.072, .03, .072), .0036); c.ball((0, .004, 0), (.058, .014, .058), 0); c.bend(lambda q: .012 * (noise(q, 60) - .5)); c.d = np.maximum(c.d, np.float32(-c.ax[1][None, :, None])); return o + [c.part(900, stuff=STONE, col=hexc('e4f3fb'))]


@new('ff7a1c', turn=.3)
def tl_09():
    """Wine of the fire's heart: an amphora of black stone that burns."""
    pr = curve([(.022, 0), (.030, .008), (.052, .044), (.058, .080), (.044, .114), (.024, .130), (.021, .146), (.030, .160)], 30); p = lathe(np.concatenate([[[0, 0]], pr, [[.024, .160], [.016, .146], [0, .146]]]), 26, stuff=STONE, col=hexc('2a2628')); p.col = p.col * (.7 + .8 * noise(p.v, 45))[:, None]; R = radius(pr); o = [p, veins(lambda y: R(y) + .0006, .010, .118, 7, 11, .0036, 1., .9, 3)]
    for s in (1, -1): o.append(tube([[s * .024, .146, 0], [s * .056, .150, 0], [s * .070, .118, 0], [s * .054, .086, 0]], [.0055, .0062, .0062, .0070], 9, n=16, stuff=STONE, col=hexc('38302e')))
    return o + [ring_(.136, .0235, .012, GOLD, .003, 24), ring_(.010, .032, .010, GOLD, .003, 24), lathe([(.024, .150), (0, .153)], 20, stuff=GLOW, slot=5, glow=.8), flames((0, .148, 0), .068, .020, 7, 6)]


@new('fff0b4', turn=.18)
def tl_10():
    """Water of the silver apple of Avalon."""
    pr = curve([(.006, .010), (.022, .004), (.044, .016), (.062, .052), (.060, .086), (.040, .108), (.018, .108), (.008, .098)], 40); p = lathe(pr, 40, stuff=METAL, col=hexc('e6ebf2')); a = np.arctan2(p.v[:, 2], p.v[:, 0]); k = .040 * np.cos(a * 5 - PI / 2) * smooth(.075, .0, p.v[:, 1]) + .018 * np.cos(a * 5 - PI / 2) * smooth(.08, .11, p.v[:, 1]); p.v[:, [0, 2]] *= (1 + k)[:, None]; p.n = normals_(p); R = radius(pr[(pr[:, 1] > .012)][:28]); o = [p]
    q = np.linspace(0, TAU, 30, endpoint=False); C = np.stack([np.cos(q) * .021, .062 + np.sin(q) * .027, 0 * q], 1); C[:, 2] = [np.sqrt(max(R(y) ** 2 - x * x, 0)) + .0008 for x, y in C[:, :2]]; m = A(0, .062, R(.062) + .003); G = np.stack([C * (1 - t) + m * t for t in np.linspace(0, .98, 5)], 0); G = np.concatenate([G, G[:, :1]], 1)
    o += [sheet(G, .0016, (0, 0, 1), hem=False, stuff=STONE, slot=5, col=(.85, .80, .65), glow=.16), tube(C, .0032, 8, closed=True, stuff=METAL, col=GOLD), star(.017, .30, 4, .004, stuff=METAL, col=GOLD).map(None, m + A(0, 0, .001))]
    for s in (1, -1):      # golden twigs round the window
        t = np.linspace(0, 1, 16); b = PI / 2 - s * (.50 + 1.25 * t); y = .024 + .070 * t - .006 * np.sin(t * PI); r = np.array([R(v) for v in y]) + .0010; P = np.stack([np.cos(b) * r, y, np.sin(b) * r], 1); o.append(tube(P, .0017, 6, stuff=METAL, col=GOLD))
        for i in range(2, 15, 3): n_ = unit(P[i] * [1, 0, 1]); o.append(leaf(.017, .0050, GOLD, .3, METAL).map(frame(n_, unit(A(0, 1, 0) + n_ * .3 + np.cross(A(0, 1, 0), n_) * (.8 if i % 2 else -.8))), P[i]))
    o += [tube([[0, .096, 0], [.002, .118, 0], [.010, .140, .002]], [.0060, .0046, .0062], 9, n=12, stuff=METAL, col=GOLD), ball((.0105, .143, .002), .0072, 12, stuff=METAL, col=GOLD)]
    for d, L in (((1, .55, .35), .062), ((-1, .75, .15), .050)): o.append(leaf(L, L * .27, hexc('d4dfe8'), .7, METAL).map(frame(unit(A(-d[0] * .5, 1, .25)), unit(A(*d))), (.002, .118, 0)))
    return o + [lathe([(0, 0), (.036, 0), (.040, .005), (.032, .011), (.022, .013)], 28, stuff=METAL, col=GOLD, edge=.3)]


# ---------------------------------------------------------------- what somebody is looking for
@new('8fb8c8', turn=.45)
def nv_06():
    """The ring of an anchor, torn off with a rest of rope."""
    def rust(p): k = smooth(.40, .66, noise(p.v + 1, 60))[:, None]; p.col = hexc('5c5f66') * (1 - k) + hexc('a0552c') * k; return p
    T = rot((1, 0, 0), -.22); a = np.linspace(.2, TAU - .2, 34); o = [rust(tube(np.stack([np.sin(a) * .056, .068 - np.cos(a) * .056, 0 * a], 1), .0105 * (1 + .10 * np.sin(a * 5)), 12, stuff=METAL, edge=.0)).map(T)]
    o += [rust(tube([[-.011, .012, 0], [.011, .012, 0]], .0130, 12, stuff=METAL)).map(T), rust(tube([[0, .118, -.026], [0, .138, -.018], [0, .150, 0], [0, .138, .018], [0, .118, .026]], .0088, 10, n=20, stuff=METAL)).map(T), rust(tube([[0, .120, -.040], [0, .120, .042]], .0070, 10, stuff=METAL)).map(T), rust(lathe([(.0, 0), (.013, 0), (.013, .008), (0, .010)], 6, stuff=METAL)).map(T @ rot((1, 0, 0), PI / 2), T @ A(0, .120, .040))]
    rope = hexc('b39a6c'); t = np.linspace(0, 1, 60)
    for i in range(3):      # three strands laid round one another, wound twice round the ring and frayed
        b = t * TAU * 2.0; C = np.stack([.056 * np.sin(1.9 - .28 * t) + np.cos(b) * .0175 * np.sin(1.9), .068 - .056 * np.cos(1.9 - .28 * t) - np.cos(b) * .0175 * np.cos(1.9), np.sin(b) * .0175], 1); w = t * 46 + i * TAU / 3; C += np.stack([np.cos(w), np.sin(w), np.cos(w + 1)], 1) * .0026; o.append(tube(C, .0036, 6, stuff=CLOTH, col=rope * (.85 + .12 * i)).map(T))
        e = C[-1]; P = curve([e, e + A(.022, -.020, .010), e + A(.034, -.060, .016), A(.080, .004, .030 + .004 * i), A(.108, .004, .010 + .010 * i)], 40); w = np.linspace(0, 30, 40) + i * TAU / 3; P = P + np.stack([np.cos(w), np.sin(w), np.cos(w + 1)], 1) * .0026; P[:, 1] = np.maximum(P[:, 1], .0038); o.append(tube(P, .0036, 6, stuff=CLOTH, col=rope * (.85 + .12 * i)))
    return o + [locks(np.tile(A(.106, .006, .020), (18, 1)), A(1, .15, 0) + np.random.default_rng(2).normal(size=(18, 3)) * .45, .026, .0016, .8, 4, 4, (0, -1, 0), .4, col=rope * 1.1, stuff=CLOTH)]


@new('ffcf6a', turn=.22)
def nv_07():
    """The mask of a troupe: half white, half red, and it laughs."""
    c = Clay((-.078, -.095, -.03), (.078, .085, .075), .0029); X, Y, Z = np.meshgrid(*c.ax, indexing='ij'); f = lambda g: (np.sqrt((X / (.062 + g - .10 * np.maximum(-Y, 0))) ** 2 + (Y / (.082 + g)) ** 2 + (Z / (.050 + g)) ** 2) - 1) * .05
    d = np.maximum(np.maximum(f(0.), -f(-.0065)), .004 - Z); nose = np.sqrt((X / .011) ** 2 + ((Y + .004) / .026) ** 2 + ((Z - .050) / .017) ** 2) - 1; d = np.minimum(d, np.maximum(nose * .011, -f(-.004))); cheek = np.sqrt(((np.abs(X) - .034) / .019) ** 2 + ((Y + .018) / .016) ** 2 + ((Z - .036) / .014) ** 2) - 1; d = np.minimum(d, np.maximum(cheek * .014, -f(-.004))); x = np.abs(X)
    eye = np.maximum(np.hypot((x - .025) / 1.25, Y - .016) - .0125, -(np.hypot((x - .025) / 1.4, Y - .001) - .0135)); mouth = np.maximum(np.hypot(X, Y + .012) - .044, -(np.hypot(X, Y - .006) - .046)); d = np.maximum(d, -np.maximum(eye, -Z)); d = np.maximum(d, -np.maximum(mouth, -Z)); c.d = np.float32(d); p = c.part(2100, stuff=BONE, col=(1, 1, 1)); p.v[np.abs(p.v[:, 0]) < .0016, 0] = 0
    side_ = p.v[p.f][:, :, 0].mean(1) > 0; k = len(p.v); both = np.unique(p.f[side_]); m_ = np.full(k, -1); m_[both] = np.arange(len(both)); w = Part(p.v[p.f[~side_]].reshape(-1, 3), np.arange(3 * (~side_).sum()).reshape(-1, 3), p.n[p.f[~side_]].reshape(-1, 3), uv=p.uv[p.f[~side_]].reshape(-1, 2), stuff=BONE, col=hexc('f1e8d6')); e = Part(p.v[both], m_[p.f[side_]], p.n[both], uv=p.uv[both], stuff=BONE, col=hexc('b3202a')); p = join([w, e]); marks = []
    for s in (1, -1):
        for y0, y1 in ((.031, .056), (-.001, -.022)): t = np.linspace(0, 1, 7); C = np.stack([s * .025 + np.linspace(-1, 1, 4)[None] * (.0085 * (1 - t) + .0004)[:, None], np.repeat((y0 + (y1 - y0) * t)[:, None], 4, 1)], -1).reshape(-1, 2); H = c.hit(np.column_stack([C, np.full(len(C), .10)]), A(0, 0, -1), .0010); marks.append(sheet(H.reshape(7, 4, 3), .0010, (0, 0, 1), hem=False, stuff=BONE, col=hexc('f1e8d6' if s > 0 else 'b3202a')))
    a = np.linspace(0, TAU, 44, endpoint=False); o = marks + [p, tube(np.stack([np.sin(a) * (.061 - .10 * np.maximum(-np.cos(a) * .082, 0)), np.cos(a) * .082, 0 * a + .005], 1), np.tile([.0034, .0052], (44, 1)), 7, ref=A(0, 0, 1), closed=True, shape=SQ, stuff=METAL, col=GOLD, edge=.4)]
    for i, (x, b, col) in enumerate(((-.046, .85, 'b3202a'), (0, 0, 'd9a53c'), (.046, -.85, 'f1e8d6'))):
        P = curve([(x, .062 + .018 * (x == 0), .010), (x * 1.55, .104 + .018 * (x == 0), .016), (x * 2.25 + (.012 if x == 0 else 0), .104 + .032 * (x == 0), .026)], 12); o += [tube(P, spread([.021, .014, .0035], 12), 10, stuff=CLOTH, col=hexc(col)), ball(P[-1], .0088, 12, stuff=METAL, col=GOLD), loop(P[-1], .0090, .0012, rot((1, 0, 0), PI / 2), 18, 5, stuff=METAL, col=BRASS)]
    for s in (1, -1): t = np.linspace(0, 1, 14); C = np.stack([s * (.062 + .020 * t + .008 * np.sin(t * 7)), .002 - .084 * t, .004 + .012 * np.sin(t * 5 + s)], 1); o.append(sheet(np.stack([C - A(.006, 0, 0), C + A(.006, 0, .002)], 1), .0014, (0, 0, 1), hem=False, stuff=CLOTH, col=hexc('b3202a' if s < 0 else 'e8dcc4')))
    o.append(ball((-.024, -.010, .0475), .0030, 7, stuff=STONE, slot=5, col=(1, 1, 1), glow=.25)); return join(o).map(rot((1, 0, 0), -.20), (0, .092, .012))


@new('a8dcff', turn=.3)
def nv_08():
    """The name tags of a soldier who froze: one bent, one still to be read."""
    def tag(col, marks, seed):
        a = np.arange(48) / 48 * TAU; P = np.stack([np.cos(a) * .030, np.sin(a) * .043], 1); h = np.stack([np.cos(-a) * .0050, .033 + np.sin(-a) * .0050], 1); p = plate(P, .0062, .9, .0022, (h,), 620, stuff=METAL, col=col); soil(p, hexc('4a4440'), .5, 60); o = [p, loop((0, .033, 0), .0062, .0014, None, 18, 5, stuff=METAL, col=col * .8), tube(np.column_stack([P * .90, 0 * a + .0024]), .0012, 5, closed=True, stuff=METAL, col=col * .75)]; g = np.random.default_rng(seed)
        for y in marks:
            x = -.019 + .004 * abs(y) / .02
            while x < .016: k = g.uniform(.0035, .0065); o += [tube([[x, y - .0040, .0031], [x + k * .5, y + .0040, .0031]], .0011, 5, stuff=STONE, col=hexc('1c1a1c'))]; o += [tube([[x + k * .5, y + .0040, .0031], [x + k, y - .0005, .0031]], .0010, 5, stuff=STONE, col=hexc('1c1a1c'))] if g.random() < .7 else []; x += k + .0035
        return join(o)
    a = tag(hexc('a8783c'), (.016, .002, -.012, -.025), 1).map(rot((0, 0, 1), .10) @ rot((1, 0, 0), -.28), (.012, .046, .022)); q = tag(hexc('7c8794'), (.016, .002, -.012), 2); q.v[:, 2] += 9. * np.maximum(-q.v[:, 1] - .005, 0) ** 2; b = q.map(rot((0, 0, 1), -.42) @ rot((1, 0, 0), -.30), (-.024, .046, -.006)); o = [a, b]
    C = curve([(.010, .080, .016), (.034, .092, -.004), (.056, .052, -.012), (.062, .006, .006), (.044, .0055, .050), (.0, .0055, .062), (-.044, .0055, .046), (-.056, .008, .010), (-.050, .056, -.012), (-.036, .086, -.016)], 200); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); k = 30; C = np.stack([np.interp(np.linspace(0, L[-1], k), L, C[:, q]) for q in range(3)], 1); D = unit(np.gradient(C, axis=0)); step = L[-1] / (k - 1)
    for i in range(k):      # each link lies along the chain, turned a quarter against the one before
        n_ = unit(np.cross(D[i], A(.1, 1, .2))); n_ = n_ if i % 2 else np.cross(D[i], n_); y = np.cross(n_, D[i]); b_ = np.arange(7) / 7 * TAU; o.append(tube(C[i] + np.cos(b_)[:, None] * D[i] * step * .72 + np.sin(b_)[:, None] * y * .0040, .0015, 4, closed=True, stuff=METAL, col=STEEL * .85))
    for i, (x, y, z, r) in enumerate(((-.040, .004, .000, .010), (-.020, .003, .012, .008), (.028, .003, .030, .008), (.008, .002, .034, .006))): o += [crystal((x, -.001, z), (np.sin(i * 3) * .5, 1, np.cos(i * 2) * .4), r * 2.4, r * .55, 5, i, stuff=STONE, slot=5, col=(.95, .97, 1), glow=.06)]
    return o


@new('ff8a3a', turn=.35)
def nv_09():
    """Glass of the volcano: black, sharp, and still warm at its foot."""
    g = np.random.default_rng(9); o = []
    for i, (x, z, dx, dz, L, w) in enumerate(((0, 0, .06, .0, .150, .030), (.030, .010, .45, .10, .098, .022), (-.030, .006, -.50, .12, .108, .023), (.006, .030, .12, .60, .070, .019), (-.010, -.028, -.10, -.5, .085, .020), (.046, -.016, .85, -.2, .056, .014), (-.048, -.010, -.95, -.1, .050, .013))):
        p = crystal((x, -.004, z), (dx, 1, dz), L, w, 4 + i % 2, i + 3, stuff=METAL, col=hexc('1a1620')); e = smooth(.55, 1., p.edge)[:, None] * .6; p.col = hexc('1a1620') * (1 - e) + hexc('4a3470') * e; p.edge[:] = 0; p.v[:, 1] = np.maximum(p.v[:, 1], 0); o.append(p)
        P = p.v[p.f].mean(1); n = p.n[p.f[:, 0]]
        for k in g.choice(len(P), 3): t = unit(np.cross(n[k], A(.2, 1, .1))); o.append(tube([P[k] - t * w * .42 + n[k] * .0002, P[k] + A(0, .004, 0) + n[k] * .0005, P[k] + t * w * .42 + n[k] * .0002], .0008, 4, stuff=METAL, col=hexc('6a5a98')))      # the shells in which glass breaks
    c = Clay((-.082, -.004, -.072), (.082, .032, .072), .0042); c.ball((0, .002, 0), (.066, .016, .056), 0); c.bend(lambda q: .016 * (noise(q, 55) - .5)); c.d = np.maximum(c.d, np.float32(-c.ax[1][None, :, None])); r = c.part(800, stuff=STONE, col=hexc('3a3232')); k = smooth(.60, .72, noise(r.v + 7, 48)) * smooth(.020, .006, r.v[:, 1]); r.glow = .0 * k; o.append(r)
    R = lambda y: .040 + (.014 - y) * 1.6; return o + [veins(R, .010, .0175, 7, 3, .0028, .75, 1.6, 2)]


@new('dfeaff', turn=.2)
def nv_10():
    """A coil of silver harp string with its peg."""
    T = rot((1, 0, 0), -.32); o = []; a = np.linspace(0, TAU, 44, endpoint=False); g = np.random.default_rng(3)
    for i in range(7): r = .052 + .0017 * (i % 3) + g.uniform(-.001, .001); o.append(tube(np.stack([np.cos(a) * r + g.uniform(-.0015, .0015), .060 + np.sin(a) * r * g.uniform(.97, 1.01), (i - 3) * .0024 + .0012 * np.sin(a * 2 + i)], 1), .0014, 5, closed=True, stuff=METAL, col=SILVER * g.uniform(.86, 1.05)).map(T))
    for b in (.5, 2.4, 4.4): q = A(np.cos(b) * .053, .060 + np.sin(b) * .053, 0); t = np.linspace(0, TAU * 4, 44); d = A(-np.sin(b), np.cos(b), 0); n = A(np.cos(b), np.sin(b), 0); o.append(tube(q + n * (np.cos(t) * .0058)[:, None] + A(0, 0, 1) * (np.sin(t) * .0112)[:, None] + d * np.linspace(-.008, .008, 44)[:, None], .0014, 5, stuff=METAL, col=GOLD).map(T))
    e = curve([(.030, .103, .004), (.058, .124, .010), (.086, .108, .018), (.080, .078, .026), (.060, .070, .032), (.050, .086, .034), (.064, .098, .034)], 40); o.append(tube(e, .0014, 5, stuff=METAL, col=SILVER))      # the loose end curls
    peg = join([lathe([(0, 0), (.0052, .001), (.0062, .040), (.0075, .056), (.0105, .060), (.0075, .064), (.0060, .070)], 14, stuff=METAL, col=GOLD), slab(round_([(-.007, 0), (-.017, .014), (-.013, .030), (0, .024), (.013, .030), (.017, .014), (.007, 0)], 40), .0085, .0025, stuff=WOOD, col=hexc('4a2c1c')).map(None, (0, .068, 0)), ball((0, .082, .0045), .0042, 9, stuff=STONE, slot=5, col=(1, 1, 1), glow=.35), wrap(.014, .030, .0060, SILVER, .0014, .0014, 8, METAL)])
    return o + [peg.map(rot((0, 0, 1), 1.15) @ rot((1, 0, 0), .1), (.046, .008, .044)), tube(curve([(.024, .016, .046), (.0, .004, .056), (-.036, .002, .046), (-.050, .012, .020), (-.030, .020, .006)], 26), .0014, 5, stuff=METAL, col=SILVER)]


# ---------------------------------------------------------------- meals
def crust(p, light, dark, f=30., lo=.35, hi=.7): k = smooth(lo, hi, noise(p.v + 5, f))[:, None]; p.col = hexc(light) * (1 - k) + hexc(dark) * k; return p


@new('ffd9a0', turn=.35)
def mon_thit():
    """A roast on its bone."""
    c = Clay((-.10, .0, -.075), (.10, .125, .075), .0040); c.ball((.018, .054, 0), (.060, .042, .048), 0); c.ball((-.030, .050, .004), (.044, .034, .038), .022); c.ball((.046, .062, -.006), (.036, .036, .038), .02); c.bend(lambda q: .009 * (noise(q, 34) - .5) + .004 * (noise(q, 95) - .5)); T = rot((0, 1, 0), .35); m = crust(c.part(1700, stuff=HIDE, col=(1, 1, 1)), 'b5622c', '6a2c14', 26)
    k = smooth(.75, .98, np.sin(m.v[:, 0] * 210 + m.v[:, 2] * 40)) * smooth(.045, .075, m.v[:, 1]); m.col *= (1 - .68 * k)[:, None]; m.stuff[:] = SKIN; o = [plate_(.118), m.map(T)]
    b = Clay((-.150, .02, -.03), (-.03, .09, .03), .0032); b.cone((-.120, .058, 0), (-.05, .052, 0), .0085, .0100, 0); b.ball((-.128, .066, .004), .0125, .006); b.ball((-.130, .051, -.004), .0120, .006); o.append(b.part(500, stuff=BONE, col=hexc('efe2c6')).map(T)); g = np.random.default_rng(4)
    for x, z, a in ((.060, .070, .4), (-.010, .088, -.3)):      # twigs of rosemary
        d = A(np.cos(a), .10, -np.sin(a)); o.append(tube([A(x, .016, z) - d * .034, A(x, .022, z), A(x, .018, z) + d * .034], .0013, 5, n=8, stuff=WOOD, col=hexc('5a6a34')))
        for i in range(12): t = i / 11 * 2 - 1; e = i * 2.4; o.append(leaf(.015, .0024, hexc('5f8a44') * g.uniform(.8, 1.2)).map(frame((0, 1, .1), unit(d * .8 + A(np.sin(e) * .7, .5 + .3 * np.cos(e), np.cos(e) * .7))), A(x, .020, z) + d * .033 * t))
    return o + [ball((x, .022, z), .0095, 10, stuff=STONE, col=hexc('b3202a')) for x, z in ((.086, .036), (.080, .052), (.092, .018))] + [tube([[-.070, .016, .050], [-.050, .018, .058], [-.026, .016, .078]], [.004, .012, .003], 9, n=10, stuff=SKIN, col=hexc('d98f3a'))]


@new('ffe0a8', turn=.25)
def mon_ca():
    """A fish grilled on a leaf."""
    t = np.linspace(0, 1, 16); u = np.linspace(-1, 1, 7); W = .056 * np.sin(PI * np.clip(t, .015, .985)) ** .55; o = []
    for a, k, dy in ((.0, 1., .0), (.35, .86, .003)):
        G = np.stack([np.stack([(t - .5) * .30 * k, .003 + dy + .010 * q * q + .016 * (2 * t - 1) ** 4 + .0025 * np.cos(t * 44) * abs(q), W * q * k], 1) for q in u], 1); p = sheet(G, .0020, (0, 1, 0), hem=False, stuff=CLOTH, col=hexc('4f8a3c' if k == 1 else '3f7234')); p.col = p.col * (.70 + .5 * smooth(0, .006, np.abs(p.v[:, 2])))[:, None]; o.append(p.map(rot((0, 1, 0), a)))
    c = Clay((-.115, .0, -.045), (.082, .082, .045), .0036); c.ball((-.022, .038, 0), (.074, .029, .025), 0); c.ball((-.070, .037, 0), (.032, .023, .020), .018); c.ball((.036, .036, 0), (.036, .013, .011), .018); m = crust(c.part(1500, stuff=SKIN, col=(1, 1, 1)), 'e0a04c', '9a5522', 34)
    cuts = []
    for x in (-.040, -.018, .004, .024): y = np.linspace(.056, .024, 7) - abs(x + .02) * .10; H = c.hit(np.column_stack([x + .45 * (y - .038), y, 0 * y + .10]), A(0, 0, -1), .0002); cuts.append(tube(H, spread([.0004, .0024, .0026, .0006], 7), 5, stuff=SKIN, col=hexc('4a2210')))
    e = smooth(-.068, -.074, m.v[:, 0])[:, None]; m.col = m.col * (1 - .25 * e); T = rot((0, 1, 0), .12) @ rot((1, 0, 0), -.62); f = []
    def fin(P, Q, n=8, col='b86f2e'): P, Q = curve(P, n), curve(Q, n); G = np.stack([P + (Q - P) * s + A(0, 0, 1) * (.0012 * np.cos(np.arange(n) * PI))[:, None] * s for s in np.linspace(0, 1, 4)], 1); return sheet(G, .0018, (0, 0, 1), hem=False, stuff=SKIN, col=hexc(col))
    f += [fin([(.066, .030, 0), (.070, .036, 0), (.066, .043, 0)], [(.108, .002, 0), (.090, .037, 0), (.110, .074, 0)], 10), fin([(-.050, .062, 0), (-.015, .066, 0), (.022, .054, 0)], [(-.030, .080, 0), (.004, .083, 0), (.034, .066, 0)]), fin([(-.020, .010, 0), (.000, .011, 0), (.014, .017, 0)], [(-.004, .0, 0), (.014, .001, 0), (.028, .008, 0)]), fin([(-.052, .034, .024), (-.050, .028, .025)], [(-.026, .040, .030), (-.026, .020, .030)], 6)]
    f += [ball((-.082, .042, .0165), .0058, 10, stuff=BONE, col=hexc('fff6e4')), ball((-.0825, .042, .0205), .0030, 8, stuff=STONE, col=hexc('1c1410')), tube([[-.060, .058, .016], [-.054, .040, .0235], [-.060, .022, .017]], .0014, 5, n=8, stuff=SKIN, col=hexc('7a4420')), tube([[-.101, .034, .003], [-.092, .032, .012]], .0014, 5, stuff=SKIN, col=hexc('5a2c14'))]
    o.append(join([m] + f + cuts).map(T, (.004, .002, .012))); w = lathe([(0, 0), (.021, 0), (.0225, .003), (.021, .006), (0, .006)], 20, stuff=SKIN, col=hexc('f2d24a')); w.col = np.where((np.hypot(w.v[:, 0], w.v[:, 2]) > .0205)[:, None], hexc('e0a818'), w.col); spokes = [tube([[0, .0064, 0], [np.cos(a) * .017, .0064, np.sin(a) * .017]], .0009, 4, stuff=BONE, col=hexc('fff4c0')) for a in np.arange(7) / 7 * TAU]; w = join([w] + spokes)
    return o + [w.copy().map(rot((1, 0, 0), .25), (.052, .013, .046)), w.copy().map(rot((1, 0, 0), .5) @ rot((0, 0, 1), .15), (.082, .014, .030))] + [ball((x, .012, z), .0062, 8, stuff=STONE, col=hexc('b3202a')) for x, z in ((-.052, .046), (-.066, .040), (-.044, .052))]


def bowl(r, H, col, stuff=WOOD, sides=34): p = lathe(np.concatenate([[(0, 0), (r * .46, 0), (r * .48, H * .08)], curve([(r * .52, H * .10), (r * .86, H * .45), (r, H * .97)], 10), [(r * .985, H), (r * .93, H * .98)], curve([(r * .90, H * .90), (r * .84, H * .70)], 4)]), sides, stuff=stuff, col=hexc(col), edge=0); p.col = p.col * (.82 + .35 * noise(p.v * [1, 6, 1], 24))[:, None]; return p
def shroom(c, r, turn=None): return join([lathe(curve([(r * .34, -r * .9), (r * .28, -r * .2), (r * .30, 0)], 5), 9, stuff=BONE, col=hexc('f0e2c8')), lathe(curve([(r * .25, r * .05), (r * .9, -r * .10), (r, r * .10), (r * .62, r * .58), (0, r * .75)], 9), 14, stuff=HIDE, col=hexc('a8673a'))]).map(turn, c)


@new('ffd890', turn=.3)
def mon_canh():
    """Soup of mushrooms and roots in a wooden bowl."""
    s = lathe([(.084, .056), (.050, .062), (0, .065)], 30, stuff=STONE, col=hexc('d99a45')); s.col = s.col * (.8 + .4 * noise(s.v, 36))[:, None]; o = [bowl(.092, .064, '7a5030'), s, loop((0, .046, 0), .0885, .0030, rot((1, 0, 0), PI / 2), 40, 6, stuff=METAL, col=BRASS)]
    o += [shroom((-.026, .076, .026), .0215, rot((1, 0, 0), .5) @ rot((0, 0, 1), .5)), shroom((.014, .073, .046), .0180, rot((1, 0, 0), .8)), shroom((-.052, .072, -.012), .0180, rot((0, 0, 1), .9)), shroom((-.006, .078, -.026), .0190, rot((1, 0, 0), -.6))]; g = np.random.default_rng(7)
    for x, z, c in ((.034, .012, 'e2762a'), (.014, .008, 'f0d8a0'), (.046, -.020, 'e2762a'), (-.022, -.004, 'f0d8a0'), (.022, -.044, 'e2762a'), (-.046, .040, 'e2762a')): o.append(box((x, .066, z), (.021, .015, .018), rot(g.normal(size=3), .7), .003, stuff=SKIN, col=hexc(c)))
    for i in range(16): a, r = g.uniform(0, TAU), .072 * np.sqrt(g.random()); o.append(leaf(.012, .0034, hexc('5f9a3c') * g.uniform(.8, 1.2), .2).map(frame((0, 1, 0), (np.cos(i * 2.), .05, np.sin(i * 2.))), (np.cos(a) * r, (.0665 - .11 * r), np.sin(a) * r)))
    P = [(.040, .048, -.018), (.074, .082, -.034), (.120, .124, -.054)]; q = lathe(curve([(0, 0), (.012, .001), (.018, .007), (.0165, .008), (.010, .003), (0, .002)], 12), 16, stuff=WOOD, col=hexc('b98a54')); return o + [tube(P, [.0050, .0040, .0056], 8, n=12, stuff=WOOD, col=hexc('b98a54')), q.map(rot((0, 0, 1), .5), (.036, .047, -.016))] + [leaf(.040, .013, hexc('6fae44'), .5).map(frame((0, 1, .2), unit(A(np.cos(a), .45, np.sin(a)))), (-.004, .070, .012)) for a in (.4, 1.7, 2.8)]


@new('ffae24', turn=.55)
def mon_banh():
    """A root cake with honey; one piece is gone."""
    c = Clay((-.095, .008, -.095), (.095, .078, .095), .0038); X, Y, Z = np.meshgrid(*c.ax, indexing='ij'); r = np.hypot(X, Z); d = np.maximum(r - .080, np.abs(Y - .040) - .025); q = np.minimum(d, 0); k = np.maximum(r - .068, 0) ** 2 + np.maximum(np.abs(Y - .040) - .013, 0) ** 2; d = np.sqrt(k) - .012; d = np.where((r < .068) & (np.abs(Y - .040) < .013), -.01, d); a = np.arctan2(X, Z); w = .42
    cut = np.minimum(X * np.cos(w) + Z * np.sin(w), -X * np.cos(w) + Z * np.sin(w)); c.d = np.float32(np.maximum(d, cut)); c.bend(lambda p: .003 * (noise(p, 60) - .5)); m = crust(c.part(1700, stuff=SKIN, col=(1, 1, 1)), 'c98a42', '9a5a26', 26); ins = np.minimum(m.v[:, 0] * np.cos(w) + m.v[:, 2] * np.sin(w), -m.v[:, 0] * np.cos(w) + m.v[:, 2] * np.sin(w)); k = smooth(-.0040, -.0016, ins) * smooth(.0, .02, m.v[:, 2]); crumb = hexc('f0cf86') * (.80 + .4 * noise(m.v, 130))[:, None]; m.col = m.col * (1 - k[:, None]) + crumb * k[:, None]
    h = Clay((-.095, .024, -.095), (.095, .086, .095), .0036); hx, hy, hz = np.meshgrid(*h.ax, indexing='ij'); hr = np.hypot(hx, hz); ha = np.arctan2(hz, hx); edge = .062 + .010 * np.sin(ha * 5 + 1) + .005 * np.sin(ha * 9); hd = np.maximum(hr - edge, np.abs(hy - .066) - .0036); h.d = np.float32(hd); g = np.random.default_rng(2)
    for i in range(11): b = (i + g.uniform(-.2, .2)) / 11 * TAU; L = g.uniform(.008, .034); u = A(np.cos(b), 0, np.sin(b)); h.path(np.array([u * .056 + A(0, .066, 0), u * .074 + A(0, .063, 0), u * .0815 + A(0, .052, 0), u * .0820 + A(0, .050 - L, 0)]), (.0055, .0060, .0048, .0052), .006)
    h.d = np.maximum(h.d, np.float32(np.minimum(hx * np.cos(w) + hz * np.sin(w), -hx * np.cos(w) + hz * np.sin(w)) - .001)); y = h.part(1200, stuff=STONE, col=hexc('e8960f'), glow=.05)
    comb = join([lathe([(.0125, 0), (.0125, .010), (.0100, .010), (.0100, .003), (0, .003)], 6, stuff=STONE, col=hexc('f0a81e'), glow=.05).map(None, (x * .0225, 0, z * .0195 + (.0)))for x, z in ((0, 0), (1, 0), (.5, 1), (-.5, 1), (.5, -1))])
    return [plate_(.106, '6e4a2c'), m, y, comb.map(rot((1, 0, 0), .15), (-.020, .069, -.026)), box((.010, .020, .072), (.012, .010, .010), rot((1, 1, 0), .7), .003, stuff=SKIN, col=hexc('e8c478')), box((-.012, .018, .080), (.008, .007, .008), rot((0, 1, 1), .9), .002, stuff=SKIN, col=hexc('e8c478'))] + [flower((.034, .070, -.012), .013, (0, 1, .2), 6, hexc('fff6e8'), hexc('e8a020'), .40)]


@new('ff9440', turn=.35)
def mon_ham():
    """The traveller's stew in an iron pot, still over its embers."""
    pr = curve([(.030, .030), (.068, .040), (.088, .072), (.082, .108), (.070, .122)], 16); p = lathe(np.concatenate([[[0, .028]], pr, [[.080, .126], [.080, .133], [.070, .133], [.066, .120]]]), 34, stuff=METAL, col=hexc('3e4046')); soil(p, hexc('6a4a34'), .45, 40); s = lathe([(.070, .126), (.045, .134), (0, .138)], 28, stuff=STONE, col=hexc('a0481c')); s.col = s.col * (.75 + .5 * noise(s.v, 38))[:, None]; o = [p, s]; g = np.random.default_rng(5)
    o += [tube([[np.cos(a) * .056, .042, np.sin(a) * .056], [np.cos(a) * .070, .020, np.sin(a) * .070], [np.cos(a) * .078, 0, np.sin(a) * .078]], [.010, .0075, .0070], 8, n=8, stuff=METAL, col=hexc('35373c')) for a in (PI / 2, PI / 2 + 2.09, PI / 2 - 2.09)]
    a = np.linspace(0, PI, 26); o.append(tube(np.stack([np.cos(a) * .088, .116 + np.sin(a) * .092, -.012 * np.sin(a)], 1), .0036, 7, stuff=METAL, col=IRON)); o += [loop((s_ * .087, .114, 0), .0090, .0032, rot((0, 1, 0), PI / 2), 18, 6, stuff=METAL, col=IRON) for s_ in (1, -1)]; o.append(tube([[-.022, .2060, -.012], [.022, .2060, -.012]], .0070, 9, stuff=WOOD, col=hexc('8a6238')))
    for x, z, c, k in ((-.022, .034, '7a3c1c', .024), (.026, .024, 'e2762a', .017), (-.044, .004, 'f0dca8', .020), (.006, .046, 'f0dca8', .016), (.044, -.010, '7a3c1c', .022), (.004, -.004, 'e2762a', .018), (-.018, -.036, '7a3c1c', .022), (.024, -.040, 'f0dca8', .017)): o.append(box((x, .139 - 1.6 * (x * x + z * z), z), (k * 1.1, k * .8, k * .95), rot(g.normal(size=3), .8), .004, stuff=SKIN, col=hexc(c)))
    o += [shroom((-.040, .146, .032), .0165, rot((0, 0, 1), .7))] + [leaf(.030, .010, hexc('5f9a3c'), .4).map(frame((0, 1, .2), unit(A(np.cos(b), .30, np.sin(b)))), (.012, .146, .020)) for b in (.3, 2., 4.)]
    o += [tube([(.030, .130, -.018), (.058, .160, -.034), (.092, .206, -.052)], [.0042, .0036, .0050], 7, n=12, stuff=WOOD, col=hexc('b98a54'))]
    for i in range(7): b = i / 7 * TAU + .3; r = .030 + .014 * (i % 2); L = .062; d = A(np.cos(b + 1.), 0, np.sin(b + 1.)); q = A(np.cos(b) * r, .008, np.sin(b) * r); o.append(tube([q - d * L * .5, q + A(0, .004, 0), q + d * L * .5], .0075, 7, n=5, stuff=WOOD, col=hexc('2c211b')))
    return o + [ball((np.cos(b) * r, .013, np.sin(b) * r), .0085, 7, stuff=GLOW, slot=5, glow=.7) for b, r in ((.4, .024), (1.5, .040), (2.6, .022), (3.8, .036), (5.0, .026), (5.8, .042))]


if __name__ == '__main__':
    import multiprocessing as mp, traceback
    os.makedirs(OUT, exist_ok=True); names = sys.argv[1:] or list(ALL)
    def go(n):
        try:
            f, m = ALL[n]
            while True:
                p = f(); p = [q for q in (p if isinstance(p, list) else [p])]; k = sum(len(q.f) for q in p)
                if k <= 4000 or FINE[0] < .5: break
                FINE[0] *= max(.80, min(.95, (4000 / k) ** .5))
            FINE[0] = 1.; y = min(q.v[:, 1].min() for q in p)
            if y < 0: [q.map(None, (0, -y, 0)) for q in p]
            p = thing('vp-' + n, p, m); lo = p.v.min(0); lo[1] < -.012 and print('  under the ground', n, lo.round(3)); return 0
        except Exception as e: print('FAILED', n, type(e).__name__, e, [f'{q.name}:{q.lineno}' for q in traceback.extract_tb(e.__traceback__)][-4:], flush=True); return 1
    with mp.get_context('fork').Pool(4) as pool: bad = sum(pool.map(go, names, 1))
    if bad: sys.exit(f'failed: {bad}')
