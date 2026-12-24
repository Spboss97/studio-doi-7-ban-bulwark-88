"""Plants, stuffs and raw food for the bag, and the rare plants that grow on the maps: python3 vat_cay.py [names]
Real size in metres, standing on (0, 0, 0). A new thing: write a function under @cay(light), its name is the file (vp-NAME)."""
from gear import *
CAY = {}
Y = A(0, 1, 0)


def cay(light='cfe4ff', **meta):
    def put(f): CAY[f.__name__] = (f, dict(pal={'5': light}, **meta)); return f
    return put


def petal(P, d, n, L, W, col, tip=None, cup=.30, curl=.20, at=.55, sharp=.8, nu=7, nv=3, thick=.0012, ruff=0., glow=0., lit=.0, stuff=SKIN, seed=0, vein=.12):
    """A petal or a leaf: root P, running along d, its face to n. at: where it is widest; cup: its sides rise; curl: its end bends to n (or away, below 0); glow with lit: from where on it shines."""
    d = unit(A(*d)); n = unit(A(*n) - d * (A(*n) @ d)); x = np.cross(d, n); t = np.linspace(0, 1, nu); s = np.linspace(-1, 1, nv); w = W * np.sin(PI * np.clip(t, .02, .985) ** (np.log(.5) / np.log(at))) ** sharp; T, S = np.meshgrid(t, s, indexing='ij')
    G = A(*P) + d * (L * T * (1 - .18 * abs(curl) * T))[..., None] + x * (S * w[:, None])[..., None] + n * (L * curl * T ** 2 + cup * w[:, None] * S ** 2 + ruff * W * np.sin(T * 17 + seed + S * 2.2) * np.abs(S))[..., None]
    q = sheet(G, thick, n, (L, W), hem=False, stuff=stuff, slot=0); a = np.tile(T.ravel(), 2)[:len(q.v)]; b = np.tile(S.ravel(), 2)[:len(q.v)]; c0, c1 = A(*col), A(*(col if tip is None else tip)); q.col = (c0 + (c1 - c0) * smooth(.1, .95, a)[:, None]) * (1 - vein * np.exp(-(b * 3.2) ** 2) + .05 * np.sin(a * 21))[:, None]
    if glow: k = smooth(lit, 1, a) if lit < 1 else 1 - smooth(0, lit - 1, a); q.glow = glow * k; q.slot[:] = 5; q.col = np.clip(q.col, 0, 1)
    return q


def stem(pts, r0, r1, col, n=9, sides=6, stuff=SKIN, tip=None): t = np.repeat(np.linspace(0, 1, n), sides + 1); q = tube(curve([A(*p) for p in pts], n), np.linspace(r0, r1, n), sides, stuff=stuff); k = np.r_[t, np.ones(len(q.v))][:len(q.v)][:, None]; c1 = A(*(col if tip is None else tip)); q.col = A(*col) * (1 - k) + c1 * k; return q


def lump(balls, res, tris, col, rough=.10, f=30., stuff=BONE, seed=0, flat=True):
    """A stone, a root, a piece of meat: balls (c, r) grown together, with a rough skin."""
    B = [(A(*c), (r,) * 3 if np.isscalar(r) else tuple(r)) for c, r in balls]; m = max(max(r) for _, r in B); lo = np.min([c - r for c, r in ((c, max(r)) for c, r in B)], 0) - m * .25; hi = np.max([c + r for c, r in ((c, max(r)) for c, r in B)], 0) + m * .25
    c = Clay(tuple(lo), tuple(hi), res); [c.ball(tuple(p), r, 0 if i == 0 else m * .35) for i, (p, r) in enumerate(B)]; c.bend(lambda p: m * rough * (fbm(p + seed, f) - .5) * 2)
    if flat: c.d = np.maximum(c.d, np.float32(-c.ax[1][None, :, None]))
    return c.part(tris, stuff=stuff, col=A(*col))


def mottled(p, f=26., lo=.7, hi=1.3, seed=0, moss=None): k = fbm(p.v + seed, f)[:, None]; p.col = p.col * (lo + (hi - lo) * k); return p if moss is None else p.tint(lambda v, c: c + (A(*moss) - c) * (smooth(.35, .8, p.n[:, 1]) * smooth(.40, .58, fbm(v + 3, f * .8)))[:, None])


def grass(n, R, L, W, col, tip, seed=0, out=.45, curl=-.25, y=0., **kw):
    g = np.random.default_rng(seed); o = []
    for i in range(n): a = i * 2.4 + g.uniform(-.3, .3); r = R * np.sqrt((i + .5) / n); d = A(np.cos(a) * out * (.3 + r / R), 1, np.sin(a) * out * (.3 + r / R)); o.append(petal((np.cos(a) * r, y, np.sin(a) * r), d, (-np.cos(a), .4, -np.sin(a)), L * g.uniform(.65, 1.1), W * g.uniform(.8, 1.2), A(*col) * g.uniform(.8, 1.2), tip, .5, curl * g.uniform(.5, 1.6), .35, .7, 7, 3, seed=i, stuff=STONE, **kw))
    return o


def around(n, P, tilt, L, W, col, tip, ph=0., axis=Y, **kw):
    """n petals round a place; tilt: 0 upright, 1.57 flat, more hangs."""
    R = onto(unit(A(*axis))) if abs(unit(A(*axis))[1]) < .999 else np.eye(3); o = []
    for i in range(n): a = ph + i * TAU / n; r = R @ A(np.cos(a), 0, np.sin(a)); u = R @ Y; o.append(petal(P, u * np.cos(tilt) + r * np.sin(tilt), u * np.sin(tilt) - r * np.cos(tilt), L, W, col, tip, seed=i, **kw))
    return o


def drop(P, r, **kw): return lathe([(0, r * 2.4), (r * .16, r * 1.95), (r * .42, r * 1.35), (r * .78, r * .70), (r * .98, r * .15), (r * .94, -r * .35), (r * .60, -r * .80), (0, -r)], 16, **kw).map(None, P)
def soil(r, h, col, seed=0): return mottled(lump([((0, 0, 0), (r, h, r)), ((r * .4, 0, r * .3), (r * .6, h * .8, r * .55)), ((-r * .4, 0, -.2 * r), (r * .6, h * .7, r * .6))], r / 11, 420, col, .10, 60., BONE, seed), 70., .6, 1.4)


# ---------------------------------------------------------------- stuffs for the healer
@cay('cfeaff')
def hoa_suong():
    """Frost flower: bent stems, white bells with blue mouths, dew on the leaves."""
    o = around(7, (0, .004, 0), 1.05, .095, .011, hexc('3f7a78'), hexc('9fd0cf'), stuff=SKIN, curl=.35, cup=.6, at=.4)
    for i, (a, H, r) in enumerate(((.4, .165, .058), (2.5, .140, .062), (4.4, .118, .055), (5.6, .185, .022))):
        d = A(np.cos(a), 0, np.sin(a)); P = d * r + Y * (H - .020); o.append(stem([(0, .004, 0), d * r * .25 + Y * H * .55, d * r * .62 + Y * H, P + Y * .004], .0030, .0018, hexc('4e8a80'), tip=hexc('a8d6d6'))); ax = unit(d * .45 - Y); o += around(6, P, .52, .042, .0125, hexc('f4fbff'), hexc('8fc4ee'), ph=i, axis=ax, cup=.45, curl=-.35, at=.55)
        o += [ball(P + ax * .017, .0050, 8, stuff=BONE, col=hexc('f2d774')), ball(P + ax * .002, .0062, 8, .8, stuff=SKIN, col=hexc('5f9a8c'))]
    return o + [ball((np.cos(a) * r, y, np.sin(a) * r), .0042, 7, stuff=STONE, col=hexc('d8f2ff')) for a, r, y in ((.2, .050, .042), (1.9, .062, .043), (3.3, .040, .038), (4.7, .066, .045))]


@cay('ffb33a')
def mat_ong():
    """Wild honey: a squat pot running over, a wooden dipper in it."""
    pot = lathe([(0, .002), (.040, .002), (.056, .018), (.062, .042), (.054, .068), (.043, .080), (.043, .085), (.050, .090), (.050, .097), (.043, .099), (.038, .094), (.038, .088), (0, .088)], 22, stuff=BONE, col=hexc('9a5c38')); pot.tint(lambda v, c: c * (.75 + .5 * fbm(v, 40.))[:, None] * (1 - .35 * ((v[:, 1] > .046) & (v[:, 1] < .052)))[:, None])
    hon = dict(stuff=STONE, glow=.02, col=hexc('d87408')); o = [pot, lathe([(0, .098), (.030, .097), (.042, .092), (.042, .086), (0, .086)], 18, **hon)]
    for a, L, w in ((.75, .070, .0110), (1.35, .040, .0085), (1.95, .056, .0095), (.10, .034, .0075), (3.3, .050, .0095), (4.6, .036, .0085), (5.6, .060, .0095)):
        d = A(np.cos(a), 0, np.sin(a)); ys = np.linspace(0, 1, 9); P = np.stack([d * np.interp(.101 - L * y, [.030, .042, .068, .080, .090, .097, .101], [.0605, .0625, .056, .046, .0515, .052, .044]) + Y * (.101 - L * y) for y in ys]); o.append(tube(P, w * (.75 + .1 * ys + .45 * np.exp(-((ys - .93) / .09) ** 2)), 8, **hon))
    d = unit(A(-.42, 1, .10)); R = onto(d); o += [tube([A(0, .085, 0), A(0, .085, 0) + d * .115], .0042, 8, stuff=WOOD, col=hexc('b98a54')), ball(A(0, .085, 0) + d * .117, .0066, 8, stuff=WOOD, col=hexc('a87844'))] + [lathe([(.004, -.004), (.0135 - abs(i - 1.5) * .0018, -.0035), (.0135 - abs(i - 1.5) * .0018, .0025), (.004, .0035)], 12, stuff=WOOD, col=hexc('c89a5e')).map(R, A(0, .092, 0) + d * (.004 + .0095 * i)) for i in range(4)]
    return o + around(3, (.034, .002, .046), 1.35, .050, .016, hexc('3f7030'), hexc('83a84a'), ph=.3, stuff=SKIN, curl=.1)


@cay('ff4a30')
def re_son():
    """Red root: a forked root like a little man, broken ends with red sap."""
    o = []; g = np.random.default_rng(8); bark = hexc('7a3a26'); red = dict(stuff=STONE, glow=.03, col=hexc('d01c1c'))
    for pts, r0, r1, cut in (([(0, .142, 0), (.004, .105, .006), (-.004, .070, 0), (.012, .035, .010), (.046, .006, .020)], .0185, .0070, 0), ([(-.002, .074, 0), (-.022, .046, .006), (-.034, .022, .016), (-.062, .008, .010)], .0135, .0055, 0), ([(.002, .110, .002), (.034, .098, .010), (.060, .106, .016)], .0125, .0095, 1), ([(0, .098, 0), (-.030, .090, -.006), (-.050, .102, .002)], .0100, .0075, 1), ([(.004, .060, 0), (.010, .030, -.022), (.004, .006, -.050)], .0115, .005, 0)):
        n = 15; P = curve([A(*p) for p in pts], n); t = np.linspace(0, 1, n); q = tube(P, (r0 + (r1 - r0) * t) * (1 + .09 * np.sin(t * 34 + r0 * 900)), 10, stuff=WOOD, col=bark); q.tint(lambda v, c: c * (.65 + .75 * fbm(v, 60.))[:, None]); o.append(q); d = unit(P[-1] - P[-2])
        if cut: o += [ball(P[-1], r1 * .93, 10, .8, **red), drop(P[-1] + A(0, -r1 * 1.1, 0) + d * .003, r1 * .42, **red)]
        for i in range(4): j = g.integers(5, n - 2); e = unit(g.normal(size=3) * A(1, .3, 1) - Y * .25); o.append(stem([P[j], P[j] + e * .016, P[j] + e * .030 - Y * .010], .0022, .0006, bark * 1.25, 6, 4, WOOD))
    o += [ball((0, .143, 0), .0165, 10, .55, stuff=WOOD, col=bark * .8)] + around(4, (0, .145, 0), .55, .050, .011, hexc('5f7a34'), hexc('b0a84a'), stuff=SKIN, curl=-.5, ph=.4)
    a = curve([A(.017, .086, .016), A(.019, .070, .017), A(.013, .056, .018)], 9); return o + [tube(a, .0035 * np.sin(np.linspace(.3, 2.9, 9)), 6, **red), drop((.047, .0065, .040), .0060, **red)]


@cay('ff6a26')
def tro_lua():
    """Ash that will not go cold, carried in a piece of a broken pot."""
    g = np.random.default_rng(3); n, m = 8, 22; T, Q = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, TAU, m), indexing='ij'); e = .010 * np.sin(Q * 3 + 1) + .008 * np.sign(np.sin(Q * 5)) * np.abs(np.sin(Q * 5)) ** .4; R = .030 + .050 * T ** .7; G = np.stack([np.cos(Q) * R, .003 + T ** 1.6 * (.036 + e), np.sin(Q) * R], -1); pot = sheet(G, .0055, (0, -1, 0), (.2, .1), stuff=BONE, col=hexc('8a4e34')); pot.col *= (.7 + .6 * fbm(pot.v, 45.))[:, None]
    ash = mottled(lump([((0, .030, 0), (.062, .024, .062)), ((.010, .046, .004), (.036, .024, .034)), ((-.026, .040, -.012), (.028, .018, .026))], .0042, 900, hexc('9a948e'), .10, 55., BONE, flat=False), 60., .55, 1.35); o = [pot, ash]
    for i in range(11): a = i * 2.4; r = .046 * np.sqrt((i + .4) / 11); y = .068 - 9. * r * r + g.uniform(-.002, .003); s = g.uniform(.0065, .012); c = _coal(i, s).map(rot(Y, a), (np.cos(a) * r, y, np.sin(a) * r)); o.append(c); o.append(light_(ball((np.cos(a) * r, y - .001, np.sin(a) * r), s * .98, 7, .75, stuff=GLOW, glow=.75)))
    return o + [light_(ball((np.cos(a) * .022, .085 + .012 * i, np.sin(a) * .022), .0022, 5, stuff=GLOW, glow=1.)) for i, a in enumerate((.4, 2.6, 4.1, 5.5))]


def _coal(seed, s): g = np.random.default_rng(seed + 40); p = crystal((0, -s * .5, 0), (g.normal() * .3, 1, g.normal() * .3), s * 1.5, s * .95, 6, seed, stuff=STONE, col=hexc('231c1a')); return p


@cay()
def vo_soi():
    """Oak bark: two thick curled pieces with deep furrows, an oak leaf and an acorn."""
    o = []
    for i, (L, w, ro, tip, P, c, n, m) in enumerate(((.165, .052, .15, -.12, (-.014, 0, -.012), '665040', 13, 37), (.105, .040, -.55, -.30, (.040, 0, .022), '786250', 9, 27))):
        T, Q = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1.5, 1.5, m), indexing='ij'); k = np.abs(np.sin(Q * 6.5 + .9 * np.sin(T * 6 + i * 2) + .5 * np.sin(T * 13 + Q))); fur = .0085 * np.clip(k * 1.6, 0, 1) - .0030 * np.exp(-((((T * 5 + np.sin(Q * 2.2) * 1.3) % 1) - .5) / .10) ** 2) * k; R = w * .72 + fur; e = .012 * np.sin(Q * 4 + i) + .007 * np.sin(Q * 9)
        G = np.stack([np.sin(Q) * R, T * L + e * T, np.cos(Q) * R - w * .55], -1); q = sheet(G, .0065, (0, 0, 1), (L, w), stuff=WOOD, col=hexc(c)); a = np.arctan2(q.v[:, 0], q.v[:, 2] + w * .55); rr = np.hypot(q.v[:, 0], q.v[:, 2] + w * .55) / w - .72; out = q.n[:, 0] * np.sin(a) + q.n[:, 2] * np.cos(a)
        q.col = np.where((out < -.15)[:, None], hexc('c48a52') * (.85 + .3 * fbm(q.v, 30.))[:, None], hexc(c) * (.12 + 5.6 * np.clip(rr, 0, .17) + .25 * fbm(q.v, 60.))[:, None]); g = (smooth(.50, .60, fbm(q.v + i, 24.)) * (out > 0) * .75)[:, None]; q.col = q.col * (1 - g) + hexc('7f9a48') * g * (.5 + 4 * np.clip(rr, 0, .17))[:, None]; o.append(q.map(rot((0, 1, 0), ro) @ rot((1, 0, 0), tip), A(*P) + Y * .004))
    n = 17; t = np.linspace(0, 1, n); w = .021 * np.sin(PI * np.clip(t, .03, .97) ** .8) ** .6 * (.72 + .42 * np.abs(np.sin(t * PI * 4))); s_ = np.linspace(-1, 1, 5); G = np.stack([np.stack([.092 * t - .5 * np.abs(b) * w, .010 + .010 * np.sin(t * 3) + .25 * np.abs(b) * w, b * w], 1) for b in s_], 1); q = sheet(G, .0012, Y, (.09, .04), hem=False, stuff=SKIN, col=hexc('b0702a')); q.col = q.col * (.8 + .5 * smooth(0, .1, np.abs(q.v[:, 2])) * 0 + .35 * fbm(q.v, 50.))[:, None]; o.append(q.map(rot((0, 1, 0), .35) @ rot((0, 0, 1), .62) @ rot((1, 0, 0), 1.15), (-.062, .012, .044)))
    P = A(.036, .014, .066); R = rot((0, 0, 1), 1.2) @ rot((1, 0, 0), .3); return o + [lathe([(0, -.024), (.003, -.020), (.0110, -.009), (.0132, .003), (.011, .011)], 14, stuff=STONE, col=hexc('a87430')).map(R, P), lathe([(.0145, .005), (.0162, .010), (.012, .019), (.003, .023), (.002, .034), (0, .034)], 14, stuff=WOOD, col=hexc('6e4e2c')).map(R, P)]


@cay('bff8ee')
def long_gio():
    """A feather of the wind: it hangs in the air, a breath of light goes round it."""
    o = [_feather(.200, .034, hexc('58b4ac'), hexc('f2fffc'), .20, ((.52, 1), (.74, -1))).map(rot((0, 0, 1), -.35) @ rot((0, 1, 0), -.35), (-.030, .030, 0)), _feather(.105, .020, hexc('3f908e'), hexc('d8f6f0'), -.25, ((.6, 1),)).map(rot((0, 0, 1), .75) @ rot((0, 1, 0), -.45), (.012, .036, .012))]
    for r, h, ph in ((.062, .018, 0.), (.050, .075, 2.4), (.038, .130, 4.3)): t = np.linspace(0, 1, 26); a = ph + t * 4.4; q = tube(np.stack([np.cos(a) * r * (.7 + .3 * t), h + .030 * t, np.sin(a) * r * (.7 + .3 * t)], 1), np.stack([.0045 * np.sin(PI * np.clip(t, .02, .98)), .0010 * np.ones(26)], 1), 5, ref=Y, stuff=GLOW, glow=.30); o.append(light_(q))
    return o


def _feather(L, W, col, tip, bend, cuts=(), n=30):
    """A broad feather from the origin along y, its face to z, with the clefts the wind made (where, side)."""
    t = np.linspace(0, 1, n); u = np.linspace(-1, 1, 9); w = W * np.clip(np.sin(PI * np.clip(t * .93 + .06, 0, 1) ** .85), .04, 1) ** .65 * smooth(.02, .22, t); G = np.zeros((n, 9, 3))
    for j, b in enumerate(u):
        k = w.copy()
        for c, s in cuts:
            if b * s > 0: k *= 1 - .75 * np.exp(-((t - c) / .022) ** 2)
        G[:, j] = np.stack([bend * L * t ** 2 + b * k + .10 * L * np.sin(t * 3), L * t + abs(b) * k * .55, .012 * np.sin(t * 5) - .16 * abs(b) * k], 1)
    q = sheet(G, .0014, (0, 0, 1), hem=False, stuff=FEATHER, col=col); T = np.tile(np.repeat(t, 9), 2)[:len(q.v)]; U = np.tile(np.tile(u, n), 2)[:len(q.v)]; q.uv = np.stack([T * L, (U + 1) / 2], 1); k = smooth(.35, .95, T)[:, None]; q.col = (A(*col) * (1 - k) + A(*tip) * k) * (1 - .55 * np.exp(-((T - .62) / .035) ** 2) - .45 * np.exp(-((T - .80) / .03) ** 2))[:, None]
    P = np.stack([bend * L * t ** 2 + .10 * L * np.sin(t * 3), L * t - .06 * L * (1 - t) ** 3, .012 * np.sin(t * 5) + .001], 1); return join([q, tube(P[::2], (.0028 * (1 - .85 * t))[::2], 6, stuff=BONE, col=hexc('f0f4ea'))] + [petal(A(.004 * i, L * .05 + .006 * i, .002), A((-1) ** i * .8, .55, .3), (0, 0, 1), L * .14, .006, A(*tip), None, curl=.4, stuff=FEATHER, nu=6, nv=3) for i in range(6)])


@cay('9cff38')
def noc_nhen():
    """Spider's venom: the two fangs still on their root, one drop hanging."""
    ch = hexc('2a2030'); o = [mottled(lump([((0, .118, 0), (.036, .024, .026)), ((.020, .110, .006), .020), ((-.020, .110, .006), .020)], .0042, 700, ch, .05, 40., STONE, flat=False), 30., .7, 1.5)]
    for s in (1, -1): P = curve([A(s * .020, .108, .006), A(s * .040, .080, .012), A(s * .036, .045, .020), A(s * .012, .030, .024)], 18); t = np.linspace(0, 1, 18); q = tube(P, .0135 * (1 - t ** 1.3 * .93) + .001, 10, stuff=STONE, col=ch); k = smooth(.45, 1, np.repeat(t, 11)); k = np.r_[k, np.ones(len(q.v))][:len(q.v)][:, None]; q.col = q.col * (1 - k) + hexc('a83a2a') * k; o += [q, ring_(0, .0135, .008, hexc('6a4a7a'), sides=12, stuff=STONE).map(onto(unit(P[3] - P[1])), P[2])]
    g = np.random.default_rng(6); r_ = np.stack([g.uniform(-.034, .034, 70), g.uniform(.108, .138, 70), g.uniform(-.020, .020, 70)], 1); o.append(locks(r_, (r_ - A(0, .100, 0)) * A(1, 1.6, 1), .024, .0011, 1, 3, 3, seed=2, stuff=HAIR, col=hexc('8a6a9a')))
    o += [light_(drop(A(s * .012, .0165, .025), r, stuff=STONE, glow=.35)) for s, r in ((0, .0165),)] + [light_(ball((-.014, .052, .024), .0034, 7, stuff=STONE, glow=.35))] + [light_(lathe([(0, .004), (.022, .0036), (.038, .001), (.040, 0)], 14, stuff=STONE, glow=.25).map(None, (.006, 0, .026)))]
    return o


@cay('ffc24a', turn=.2)
def mat_qua():
    """A crow's eye, dried on a string, and still looking."""
    c = A(0, .066, 0); g = np.random.default_rng(2); b = lump([((0, .066, 0), (.044, .046, .040))], .0045, 1000, hexc('d8c8a4'), .05, 40., SKIN, flat=False); front = lambda v: np.arccos(np.clip(unit(v - c) @ unit(A(.0, .10, 1)), -1, 1))
    b.tint(lambda v, q: q * (.60 + .5 * fbm(v, 34.))[:, None] * (1 - .55 * smooth(.62, .54, front(v)))[:, None]); f = unit(A(0, .10, 1)); R = onto(f)
    o = [b, light_(lathe([(.0275, -.004), (.0265, .002), (.020, .0065), (.011, .0085), (0, .0090)], 22, stuff=STONE, glow=.10).map(R, c + f * .036)), lathe([(0, .0104), (.007, .0100), (.0125, .0080)], 14, stuff=SKIN, col=(.004, .003, .005)).map(R @ np.diag([.55, 1., 1.25]), c + f * .0368), ball(c + f * .0460 + A(.006, .009, 0), .0026, 6, stuff=BONE, col=hexc('ffffff'))]
    for i in range(9): a = i / 9 * TAU + .2; e = lambda r: c + R @ A(np.cos(a) * np.sin(r), np.cos(r), np.sin(a) * np.sin(r)) * A(.045, .047, .041); o.append(tube([e(.66), e(.95 + .1 * (i % 2)), e(1.4 + .2 * (i % 3))], [.0020, .0015, .0005], 5, n=8, stuff=SKIN, col=hexc('8a2a22')))
    o += [tube([c + A(0, .044, 0), A(.004, .135, 0), A(-.006, .165, .002), A(.012, .178, .004)], .0024, 6, n=12, stuff=SKIN, col=hexc('7a2430')), ball((.002, .122, 0), .0085, 10, stuff=BONE, col=hexc('e8dcc0')), ball((0, .138, 0), .0065, 10, stuff=METAL, col=hexc('8a7040'))]
    return o + [plume(.095, .016, hexc('17161f'), hexc('3a4668'), .2, i).map(rot((0, 0, 1), ro) @ rot((0, 1, 0), .3), (0, .120, -.012)) for i, ro in ((1, 2.35), (2, -2.5))] + [tube([(0, .022, 0), (.006, .010, .003), (0, .0, .0)], [.007, .004, .0015], 7, n=7, stuff=SKIN, col=hexc('6a2a22'))]


# ---------------------------------------------------------------- rare plants, one for each chapter
@cay('ff7a3a')
def co_01():
    """Ash grass: silver blades out of a burnt floor, their tips still glow."""
    o = [soil(.060, .018, hexc('4a4644'))] + grass(24, .034, .165, .0052, hexc('4e5452'), hexc('a9b0ac'), 2, .42, -.35, .008)
    g = np.random.default_rng(5)
    for i in range(7): a = i * 2.4 + .5; r = .020 + .004 * i; H = g.uniform(.135, .195); P = A(np.cos(a) * r * 1.6, H, np.sin(a) * r * 1.6); o += [stem([(np.cos(a) * r * .4, .01, np.sin(a) * r * .4), (np.cos(a) * r * .8, H * .6, np.sin(a) * r * .8), P], .0022, .0012, hexc('8a8478'), 7, 5)]; o += [light_(petal(P - Y * .006 + Y * .006 * j, A(np.cos(j * 2.4 + i) * .5, 1, np.sin(j * 2.4 + i) * .5), (0, .2, 1), .017, .0036, (1, 1, 1), curl=.1, nu=5, nv=3, stuff=GLOW, glow=.8, lit=.0)) for j in range(6)]
    for P, ro, L in (((.030, .010, .034), .5, .085), ((-.034, .008, -.022), 1.9, .070)): q = box((0, 0, 0), (L, .012, .020), rot(Y, ro) @ rot((0, 0, 1), .10), .002, stuff=WOOD, col=hexc('1d1918')).map(None, P); o.append(q)
    return o


@cay('fff0c8')
def co_02():
    """Antler orchid: the stem forks like a stag's horn, a pale flower at each tine."""
    o = [mottled(lump([((0, .0, 0), (.046, .022, .042)), ((.022, .004, .012), .024)], .0050, 380, hexc('5d7a38'), .16, 70., HIDE), 80., .6, 1.5)] + around(5, (0, .014, 0), 1.15, .085, .015, hexc('2f6236'), hexc('7fa658'), stuff=SKIN, curl=.30, cup=.5, ph=.5); horn_ = hexc('b8956a'); pale = hexc('f0e2c4')
    for s in (1, -1):
        main = curve([A(s * .006, .012, 0), A(s * .030, .070, .004), A(s * .062, .115, 0), A(s * .060, .172, -.004), A(s * .046, .205, 0)], 18); o.append(stem([main[i] for i in range(0, 18, 3)] + [main[-1]], .0068, .0026, horn_, 12, 6, BONE, pale)); ends = [(main[-1], A(-s * .2, 1, .25))]
        for j, d, L in ((6, A(s * .55, .55, .5), .050), (10, A(s * 1., .55, .1), .046), (13, A(-s * .4, .8, .6), .038)): e = main[j] + unit(d) * L; o.append(stem([main[j], main[j] + unit(d + Y * -.3) * L * .5, e], .0042, .0022, horn_, 5, 5, BONE, pale)); ends.append((e, d))
        for k, (e, d) in enumerate(ends): f = unit(A(*d) * .5 + A(0, .15, .9)); o += around(5, e, 1.15, .026 - .002 * (k % 2), .0085, hexc('fff6e2'), hexc('f2c27a'), ph=PI / 2 + k, axis=f, cup=.35, curl=.15, nu=5, vein=.25); o += [petal(e, f - Y * .9, f, .017, .0070, hexc('b0503a'), hexc('f0a050'), curl=.5, nu=4, nv=3), ball(e + f * .005, .0036, 7, stuff=BONE, col=hexc('fff0b0'))]
    return o


@cay('a88cff')
def co_03():
    """Night-mist lotus: half shut over a cold light, on its round leaf."""
    n, m = 5, 28; T, Q = np.meshgrid(np.linspace(0, 1, n), np.linspace(.22, TAU - .22, m), indexing='ij'); R = .098 * T * (1 + .03 * np.sin(Q * 9)); G = np.stack([np.sin(Q) * R, .010 + .014 * T ** 3 + .003 * np.sin(Q * 9) * T, np.cos(Q) * R], -1); pad_ = sheet(G, .0022, Y, (.2, .2), stuff=SKIN, col=hexc('2f5a56')); pad_.tint(lambda v, c: c * (.75 + .5 * np.abs(np.sin(np.arctan2(v[:, 0], v[:, 2]) * 8)) ** .3)[:, None])
    o = [pad_, lathe([(0, 0), (.020, 0), (.016, .012), (0, .016)], 10, stuff=SKIN, col=hexc('2a4a48'))]; deep, mid, pale = hexc('3a2e86'), hexc('7a6ad8'), hexc('dcd2ff')
    for k, (N, tl, L, W, y) in enumerate(((9, 1.18, .076, .0190, .018), (8, .78, .080, .0195, .020), (7, .42, .078, .0190, .022), (5, .16, .068, .0170, .024))): o += around(N, (0, y, 0), tl, L, W, (deep, deep * 1.2, mid * .9, mid)[k], (mid, mid * 1.15, pale * .9, pale)[k], ph=k * .37, cup=.75, curl=.22 + .06 * k, at=.60, nu=7, nv=5 if k > 1 else 3, vein=.2)
    o += [light_(ball((0, .052, 0), .0130, 12, 1.2, stuff=GLOW, glow=.8))] + [light_(ball((np.cos(a) * r, y, np.sin(a) * r), .0024, 6, stuff=GLOW, glow=.7)) for a, r, y in ((.5, .080, .030), (2.1, .070, .028), (3.6, .084, .031), (5.0, .062, .110), (1.2, .040, .126))]
    return o


@cay('5affc4')
def co_04():
    """Copper moss: a verdigris cushion over a vein of ore, small copper caps on threads."""
    g = np.random.default_rng(9); rock = mottled(lump([((0, .018, 0), (.062, .038, .050)), ((.036, .012, .018), (.034, .030, .030)), ((-.034, .010, -.010), (.034, .034, .032))], .0055, 700, hexc('5a4a40'), .16, 28., BONE, 3), 34., .6, 1.4)
    rock.tint(lambda v, c: c + (hexc('c8743a') - c) * smooth(.60, .66, fbm(v + 1, 22.))[:, None]); o = [rock]
    for i, (x, z, r, h) in enumerate(((0, 0, .044, .026), (.034, .016, .030, .020), (-.034, -.008, .032, .022), (.006, .034, .026, .018), (-.014, -.032, .026, .018))): p = rock.v[np.argmin(np.hypot(rock.v[:, 0] - x, rock.v[:, 2] - z) - rock.v[:, 1] * .6)]; q = lump([((x, p[1] * .92, z), (r, h, r))], .0060, 160, hexc('2f9a80'), .22, 90., HIDE, i, flat=False); q.col *= (.45 + 1.0 * smooth(p[1] - h, p[1] + h, q.v[:, 1]) + .3 * fbm(q.v, 120.))[:, None]; o.append(q)
    r_ = np.stack([g.normal(size=110) * .026, np.full(110, .052), g.normal(size=110) * .022], 1); r_ = np.clip(r_, -.038, .038); r_[:, 1] = .064 - 9. * (r_[:, 0] ** 2 + r_[:, 2] ** 2); o.append(locks(r_, A(0, 1, 0) + (r_ * A(9, 0, 9)), .016, .0020, 1, 2, 3, seed=4, stuff=HIDE, col=hexc('58c8a4'), tipcol=hexc('b8f4dc')))
    for i in range(13): a = i * 2.4; r = .010 + .0030 * i; H = .092 + .030 * g.random() - .3 * r; P = A(np.cos(a) * r * 1.35, H, np.sin(a) * r * 1.35); o += [stem([(np.cos(a) * r, .050, np.sin(a) * r), (np.cos(a) * r * 1.1, H * .8, np.sin(a) * r * 1.1), P], .0013, .0010, hexc('b0603a'), 5, 3), lathe([(0, .0085), (.0042, .0065), (.0056, .0012), (.0046, -.0030), (0, -.0036)], 6, stuff=STONE, col=hexc('c8642c')).map(onto(unit(A(np.cos(a) * .5, 1, np.sin(a) * .5))), P)] + ([light_(ball(P - Y * .004, .0030, 6, stuff=GLOW, glow=.7))] if i % 3 == 0 else [])
    return o


@cay('ffb02e')
def co_05():
    """Candle daisy: stems like wax, petals that stand up and burn without heat."""
    o = around(6, (0, .004, 0), 1.10, .070, .013, hexc('4a6a3a'), hexc('a0b070'), stuff=SKIN, curl=.3, cup=.4, ruff=.25); wax = hexc('f0e4c8')
    for i, (a, H, r, k) in enumerate(((.6, .175, .012, 1.), (2.7, .125, .046, .80), (4.7, .105, .044, .72))):
        P = A(np.cos(a) * r, H, np.sin(a) * r); o.append(stem([(np.cos(a) * r * .3, .002, np.sin(a) * r * .3), P * A(.8, .5, .8), P], .0075 * k, .0060 * k, wax * .92, 7, 8, BONE, wax)); [o.append(tube([P + A(np.cos(b), 0, np.sin(b)) * .0068 * k, P + A(np.cos(b), 0, np.sin(b)) * .0085 * k - Y * L * .6, P + A(np.cos(b), 0, np.sin(b)) * .0078 * k - Y * L], [.0022, .0026, .0034], 6, n=6, stuff=BONE, col=wax * 1.03)) for b, L in ((.3, .030), (2.2, .045), (4.4, .022))]
        o += [lathe([(0, -.004), (.010, -.003), (.0125, .002), (.009, .006), (0, .007)], 12, stuff=BONE, col=wax).map(None, P, k)]
        for N, tl, L, g_ in ((11, 1.38, .046, .10), (8, .95, .036, .22)): o += [light_(q) for q in around(N, P + Y * .004 * k, tl, L * k, .0085 * k, (1, 1, 1), None, ph=i + tl, cup=.4, curl=.30, at=.60, nu=4, nv=3, stuff=SKIN, glow=g_, lit=.0)]
        o += [ball(P + Y * .006 * k, .0105 * k, 10, .7, stuff=BONE, col=hexc('c8701a')), light_(drop(P + Y * .026 * k, .0100 * k, stuff=GLOW, glow=.8))]
    return o


@cay('4ad0b0')
def co_06():
    """River-bottom weed: long dark ribbons still moving as in the water, a few bubbles held."""
    g = np.random.default_rng(12); o = [mottled(lump([((x, 0, z), (r, r * .62, r * .9))], .0050, 170, hexc(c), .06, 30., BONE, i), 40., .7, 1.3) for i, (x, z, r, c) in enumerate(((0, .012, .030, '6a7476'), (.036, -.006, .022, '8a8478'), (-.034, -.004, .026, '565f66'), (.010, -.030, .020, '7a7a72')))]
    for i in range(13):
        a = i * 2.4; r = .006 + .0022 * i; H = g.uniform(.13, .215) * (1.05 - .02 * i); n = 15; t = np.linspace(0, 1, n); ph = g.uniform(0, TAU); w = .0075 * g.uniform(.8, 1.25) * np.sin(PI * np.clip(t * .88 + .08, 0, 1)) ** .5; c = np.stack([np.cos(a) * (r + .030 * t) + .014 * np.sin(t * 7 + ph) * t, .010 + H * t, np.sin(a) * (r + .030 * t) + .012 * np.cos(t * 6 + ph) * t], 1); tw = a + 1.6 * t; x = np.stack([-np.sin(tw), 0 * t, np.cos(tw)], 1); s = A(-1, 0, 1); G = c[:, None] + x[:, None] * (s[None, :] * w[:, None])[..., None]; G[:, 1] += np.cross(x, Y) * .0022
        q = sheet(G, .0010, np.cross(x[0], Y), (H, .01), hem=False, stuff=SKIN, col=(1, 1, 1)); k = np.clip((q.v[:, 1] - .01) / H, 0, 1)[:, None]; base, tip = (hexc('12382f'), hexc('3f9a64')) if i % 3 else (hexc('3a1f2e'), hexc('8a4a5a')); q.col = base * (1 - k) + tip * k; o.append(q)
    return o + [light_(ball((np.cos(a) * r, y, np.sin(a) * r), s, 9, stuff=STONE, glow=.30)) for a, r, y, s in ((.4, .030, .090, .0070), (2.2, .034, .140, .0052), (3.9, .028, .060, .0060), (5.2, .026, .170, .0044), (1.3, .020, .200, .0034))]


@cay('ff6a7a')
def co_07():
    """Briar of the fallen town: a dark rose through broken bricks, thorns longer than the flower."""
    o = []; g = np.random.default_rng(7)
    for x, y, z, ro, ti, c, L in ((-.030, .014, .004, .2, .05, '9a5a44', .060), (.034, .013, .014, -.5, -.08, 'a8705a', .052), (.002, .040, -.006, 1.1, .16, '8a5040', .050)): q = box((0, 0, 0), (L, .026, .032), None, .004, stuff=BONE, col=hexc(c)); o.append(mottled(q.map(rot(Y, ro) @ rot((0, 0, 1), ti), (x, y, z)), 40., .7, 1.3))
    cane = hexc('3a4a2a')
    def briar(pts, r0, r1, th):
        P = curve([A(*p) for p in pts], 26); o.append(tube(P[::2], np.linspace(r0, r1, 13), 6, stuff=WOOD, col=cane))
        for i in range(th): j = 2 + int(i * 22 / th); d = unit(P[j + 1] - P[j]); a = i * 2.2; e = unit(np.cross(d, A(np.sin(a), .3, np.cos(a)))); o.append(spike(P[j], e + d * .25, .021 * g.uniform(.8, 1.2), .0032, tuple(-d), .25, 4, 4, stuff=BONE, col=hexc('8a3a30')))
        return P
    a = briar([(-.040, .004, .034), (-.050, .060, .020), (-.010, .092, .024), (.014, .125, .010), (.004, .160, .008)], .0048, .0034, 11); briar([(.050, .004, -.010), (.058, .058, .006), (.030, .098, .016), (.048, .128, .024)], .0040, .0020, 8); briar([(-.010, .004, -.040), (-.034, .070, -.026), (-.062, .100, -.004)], .0036, .0014, 6)
    P = a[-1]; ax = unit(A(.05, .75, .62)); deep, red = hexc('4a0612'), hexc('b01a2c')
    for k, (N, tl, L, W) in enumerate(((5, 1.22, .034, .0190), (5, .92, .033, .0185), (5, .60, .031, .0165), (4, .34, .028, .0130), (3, .12, .025, .0095))): o += around(N, P + ax * .002 * k, tl, L, W, deep, red * (1.15 - .10 * k), ph=k * .67, axis=ax, cup=.75, curl=(-.10 if k < 2 else .30), at=.68, sharp=.55, nu=6, nv=5, vein=0., ruff=.10)
    o += around(5, P - ax * .003, 1.5, .022, .0040, hexc('48662e'), hexc('7a9a4a'), axis=ax, stuff=SKIN, curl=-.3, nu=5, nv=3)
    for j, s in ((9, 1), (13, -1), (18, 1)): d = A(s * .8, .25, .5); o += [petal(a[j] + unit(d) * .006 + unit(d) * .014 * i, d + A(0, .5 * e, -.6 * e), (0, 1, .3), .027, .0095, hexc('24401f'), hexc('5f8038'), curl=-.15, stuff=SKIN, nu=6, ruff=.3) for i, e in ((1, 0), (0, 1), (0, -1))]
    P = A(.048, .128, .024); return o + around(5, P, .22, .020, .0070, deep, red, axis=(.3, 1, .2), cup=.9, curl=.25, nu=6, vein=0.) + around(4, P, .5, .015, .0034, hexc('48662e'), hexc('7a9a4a'), axis=(.3, 1, .2), stuff=SKIN, nu=5, nv=3) + [light_(ball(P * 0 + a[-1] + ax * .026, .0032, 7, stuff=GLOW, glow=.6))]


@cay('8fd4ff')
def co_08():
    """Blood-ice herb: a red plant that a split block of ice still holds."""
    o = []; ice = dict(stuff=STONE, col=(1, 1, 1)); g = np.random.default_rng(3)
    for p, d, L, w, s in (((-.026, 0, -.010), (-.30, 1, -.10), .125, .024, 1), ((.030, 0, -.012), (.34, 1, -.12), .110, .022, 2), ((.004, 0, -.030), (.04, 1, -.38), .135, .024, 3), ((-.034, 0, .022), (-.55, 1, .30), .070, .018, 4), ((.036, 0, .024), (.55, 1, .34), .062, .017, 5), ((.002, 0, .036), (.02, 1, .50), .048, .017, 6), ((-.052, 0, .0), (-.95, 1, .05), .048, .012, 7), ((.054, 0, .004), (1., 1, .1), .044, .012, 8)): q = crystal(p, d, L, w, 6, s, **ice); k = np.exp(-(np.hypot(q.v[:, 0], q.v[:, 2] - .004) / .030) ** 2) * smooth(.12, .0, q.v[:, 1]); q.col = hexc('8ccbe8') + (hexc('b01028') - hexc('8ccbe8')) * np.clip(k * 1.7, 0, 1)[:, None]; o.append(q)
    red, dark = hexc('d8142a'), hexc('5a0412'); o += [stem([(0, .004, .002), (.004, .070, .006), (-.004, .130, .004), (.002, .176, .008)], .0048, .0022, dark, 12, 7, SKIN, red)]
    for i in range(11): y = .052 + .0118 * i; a = i * 2.4; d = A(np.cos(a), .55, np.sin(a)); o.append(petal((.002, y, .005), d, (-np.cos(a) * .5, 1, -np.sin(a) * .5), .062 - .0032 * i, .0105 - .0004 * i, dark, red * 1.1, curl=-.12, cup=.5, at=.45, nu=9, nv=5, ruff=.35, seed=i, vein=-.5))
    o += [light_(q) for q in around(6, (.002, .176, .008), .42, .022, .0060, (1, 1, 1), None, cup=.6, curl=.2, nu=5, nv=3, stuff=GLOW, glow=.35)] + [ball((.002, .184, .008), .0060, 8, 1.3, stuff=STONE, col=red)]
    return o + [ball((np.cos(a) * r, y, np.sin(a) * r), .0034, 6, stuff=STONE, col=red) for a, r, y in ((.6, .046, .112), (3.0, .042, .128), (4.6, .040, .146))]


@cay('ff5a1e')
def co_09():
    """Flower of the ember heart: petals of black slag round a core of fire."""
    rock = mottled(lump([((0, .008, 0), (.056, .022, .050)), ((.030, .006, .016), (.034, .020, .030)), ((-.030, .006, -.012), (.030, .024, .030))], .0050, 520, hexc('2a2422'), .16, 40., BONE, 5), 40., .6, 1.5); o = [rock]
    for a in (.3, 1.5, 2.6, 3.9, 5.1): P = np.stack([A(np.cos(a + .5 * np.sin(t * 5)) * (.010 + .050 * t), 0, np.sin(a + .5 * np.sin(t * 5)) * (.010 + .050 * t)) for t in np.linspace(0, 1, 9)]); P[:, 1] = [rock.v[np.argmin(np.hypot(rock.v[:, 0] - p[0], rock.v[:, 2] - p[2]) - rock.v[:, 1] * .5), 1] + .0006 for p in P]; o.append(light_(tube(P, .0030 * np.sin(np.linspace(.3, 2.9, 9)), 5, stuff=GLOW, glow=.7)))
    o.append(stem([(0, .024, 0), (.004, .055, .002), (0, .084, .004)], .0085, .0065, hexc('1f1a1a'), 8, 8, STONE, hexc('3a2620'))); C = A(0, .090, .004); ax = unit(A(0, 1, .55))
    for k, (N, tl, L, W) in enumerate(((8, 1.42, .072, .0175), (7, 1.05, .064, .0165), (6, .66, .050, .0135))):
        for i, q in enumerate(around(N, C, tl, L, W, (1., 1., 1.), (.10, .085, .09), ph=k * .45, axis=ax, cup=.55, curl=.28, at=.52, stuff=BONE, nu=8, vein=0., ruff=.12, glow=.55, lit=1.62)): o.append(q)
        if k: 
            for i in range(N): a = k * .45 + i * TAU / N; R = onto(ax); u, r = R @ Y, R @ A(np.cos(a), 0, np.sin(a)); d = u * np.cos(tl) + r * np.sin(tl); n_ = u * np.sin(tl) - r * np.cos(tl); o.append(light_(tube(np.stack([C + d * L * t * .95 + n_ * (L * .28 * t * t + .0016) for t in np.linspace(.05, .82, 7)]), np.linspace(.0030, .0008, 7), 5, stuff=GLOW, glow=.8)))
    return o + [light_(ball(C + ax * .014, .0150, 12, 1.1, stuff=GLOW, glow=.95))] + [light_(ball(C + ax * (.045 + .014 * i) + A(np.cos(i * 2.2), 0, np.sin(i * 2.2)) * .018, .0026 - .0003 * i, 5, stuff=GLOW, glow=1.)) for i in range(5)]


@cay('dfeaff')
def co_10():
    """The silver apple of Avalon: a small old tree that bears for those who are lost."""
    o = [mottled(lump([((0, 0, 0), (.052, .020, .048)), ((.026, 0, .018), (.032, .016, .028))], .0055, 300, hexc('5a7048'), .12, 60., HIDE), 70., .6, 1.5)]; bk = hexc('a8a49c')
    def limb(pts, r0, r1, n=12): P = curve([A(*p) for p in pts], n); q = tube(P, np.linspace(r0, r1, n) * (1 + .10 * np.sin(np.arange(n) * 2.1)), 6, stuff=WOOD, col=bk); q.col *= (.65 + .6 * fbm(q.v, 60.))[:, None]; o.append(q); return P
    limb([(.004, .004, 0), (-.012, .035, .004), (.008, .070, 0), (-.002, .104, .004)], .0135, .0085); ends = []
    for a in (.4, 2.4, 4.5): limb([(np.cos(a) * .010, .016, np.sin(a) * .010), (np.cos(a) * .030, .012, np.sin(a) * .030), (np.cos(a) * .050, .002, np.sin(a) * .050)], .0070, .0020, 7)
    for pts in ([(-.002, .100, .004), (-.034, .124, .012), (-.062, .150, .010), (-.080, .146, .012)], [(-.002, .100, .004), (.030, .130, .006), (.052, .166, .0), (.078, .170, .006)], [(0, .102, .002), (.004, .146, -.012), (-.012, .186, -.010), (-.004, .206, -.004)], [(.0, .098, .006), (.014, .118, .036), (.010, .142, .058)]): ends.append(limb(pts, .0072, .0024))
    g = np.random.default_rng(6)
    for P in ends:
        for j in range(4, 12): 
            for s in (1, -1): d = unit(A(g.normal(), .35 + .3 * g.random(), g.normal() + .2)); o.append(petal(P[j], d, Y + g.normal(size=3) * .3, .031 * g.uniform(.8, 1.2), .0088, hexc('6f9484'), hexc('c8d8d0'), curl=-.2, cup=.4, stuff=STONE, nu=4, nv=3))
    prof = [(0, .0025), (.006, -.001), (.014, .002), (.0195, .012), (.0200, .021), (.0165, .031), (.0085, .0355), (.003, .0325), (0, .0305)]
    for P, s in ((ends[0][-1] - Y * .036, .85), (ends[1][-1] - Y * .038, .92), (ends[3][-1] - Y * .036, .88), (ends[2][8] + A(-.026, -.030, .016), .75)): q = lathe([(r * s, y * s) for r, y in prof], 16, stuff=METAL, col=hexc('dfe6ee')); q.glow[:] = .035; q.slot[:] = 5; q.tint(lambda v, c: c * (.86 + .28 * fbm(v, 50.))[:, None]); o += [q.map(None, P), tube([P + Y * .031 * s, P + A(.002, .038 * s, 0), P + A(0, .044 * s, 0)], .0014, 5, n=5, stuff=WOOD, col=bk * .6)]
    return o


# ---------------------------------------------------------------- raw food for the campfire
@cay(turn=.80)
def thit():
    """Game meat: a haunch with its bone, a white rim of fat, a cut that shows the grain."""
    c = Clay((-.09, -.01, -.06), (.10, .14, .06), .0045); c.ball((-.018, .056, 0), (.056, .050, .040), 0); c.ball((.020, .066, 0), (.036, .034, .030), .03); c.cone((.020, .068, 0), (.062, .092, 0), .022, .010, .02); c.bend(lambda p: .004 * (noise(p, 40) - .5)); c.d = np.maximum(c.d, np.float32(-(c.ax[0][:, None, None] * .92 + c.ax[1][None, :, None] * -.10 + .060))); p = c.part(2300, stuff=SKIN, col=hexc('a83238'))
    cut = p.n[:, 0] < -.80; r = np.hypot((p.v[:, 1] - .054) / .034, p.v[:, 2] / .027); fat = hexc('f0dcc0'); m = fbm(p.v * A(1, 1, 1), 46.); p.col = np.where(cut[:, None], hexc('b83a40') * (.80 + .4 * m)[:, None] + (fat - hexc('b83a40')) * (smooth(.56, .64, fbm(p.v + 5, 60.)) * .75 + smooth(.74, .90, r))[:, None].clip(0, 1), hexc('8e2a2e') * (.7 + .6 * m)[:, None] + (fat - hexc('8e2a2e')) * np.clip(smooth(.50, .60, fbm(p.v + 2, 30.)) * smooth(-.2, .5, p.n[:, 1]) * .85 + smooth(-.050, -.057, p.v[:, 0]), 0, 1)[:, None])
    bone = dict(stuff=BONE, col=hexc('efe6d0')); o = [p, tube([(.050, .084, 0), (.080, .103, 0), (.100, .116, 0)], [.0095, .0080, .0090], 10, n=8, **bone), ball((.106, .114, .007), .0105, 10, **bone), ball((.102, .124, -.006), .0105, 10, **bone), tube([(-.066, .058, .002), (-.055, .058, .002)], .0105, 12, **bone), ball((-.0665, .058, .002), .0060, 8, stuff=SKIN, col=hexc('c85a50'))]
    return o + [petal((x, .002, z), d, Y, L, .020, hexc('3f6a30'), hexc('7a9a48'), curl=.08, cup=.15, stuff=SKIN, vein=.3) for x, z, d, L in ((.0, .0, (-1, 0, .5), .105), (.0, .0, (1, 0, .55), .100), (0, 0, (.1, 0, 1), .080), (0, 0, (.7, 0, -.8), .085))]


@cay(turn=.15)
def ca():
    """A river fish: green back, silver belly, red fins, on two reeds."""
    n = 26; t = np.linspace(0, 1, n); x = -.100 + .165 * t; y = .060 + .016 * np.sin(t * 3.4 + .4) + .022 * t ** 4; hgt = np.interp(t, [0, .04, .14, .34, .60, .85, 1], [.004, .013, .023, .030, .023, .010, .0075]); wd = hgt * np.interp(t, [0, .2, .6, 1], [.75, .56, .46, .28]); P = np.stack([x, y, .006 * np.sin(t * 4)], 1); q = tube(P, np.stack([wd, hgt], 1), 18, ref=A(0, 0, 1), stuff=STONE)
    k = np.clip((q.v[:, 1] - np.interp(q.v[:, 0], x, y)) / np.interp(q.v[:, 0], x, hgt), -1, 1); b = hexc('e8e6d6') * (1 - smooth(-.5, .1, k))[:, None] + hexc('8fae9a') * (smooth(-.5, .1, k) * (1 - smooth(.15, .8, k)))[:, None] + hexc('3a5a40') * smooth(.15, .8, k)[:, None]; u = (q.v[:, 0] + .100) / .165; spots = smooth(.60, .66, fbm(q.v + 4, 90.)) * smooth(0, .3, k) * (u > .22); q.col = b * (1 - .55 * spots)[:, None]; q.col = np.where((np.abs(u - .205) < .012)[:, None], q.col * .45, q.col); q.uv = np.stack([u * .165, k * .03], 1)
    fin = hexc('b8482e'); pale = hexc('e0a070'); f = lambda P, d, L, W, nn=(0, 0, 1), at=.7: petal(P, d, nn, L, W, fin, pale, curl=.06, cup=.1, at=at, sharp=.5, stuff=SKIN, nu=7, nv=7, ruff=.12, vein=0.); E = P[-1]
    o = [q, f(E - A(.004, 0, 0), (.75, .80, 0), .048, .0125), f(E - A(.004, 0, 0), (.92, -.42, .06), .044, .0120), f(P[11] + Y * .020, (.55, 1, 0), .036, .019), f(P[18] + Y * .012, (.8, .8, 0), .018, .008), f(P[17] - Y * .012, (.62, -1, 0), .022, .010)] + [f(P[7] + A(0, -.010, s * .012), (.8, -.55, s * .55), .030, .0090, (0, .5, s)) for s in (1, -1)]
    for s in (1, -1): e = P[3] + A(.0, .006, s * .0095); o += [ball(e, .0050, 10, stuff=STONE, col=hexc('f0d060')), ball(e + A(0, 0, s * .0028), .0030, 8, stuff=STONE, col=hexc('08080a'))]
    o.append(tube([P[0] + A(-.001, -.003, .009), P[0] + A(-.003, -.004, 0), P[0] + A(-.001, -.003, -.009)], .0022, 6, n=7, stuff=SKIN, col=hexc('8a5a4a')))
    return o + [petal((-.105, .010 + .003 * i, z), (1, .06, d), (0, 1, .5), .200, .014, hexc('3a6a34'), hexc('86a850'), curl=.10, cup=.35, at=.4, stuff=SKIN, vein=.35, nu=9) for i, (z, d) in enumerate(((.004, .10), (.014, -.10)))]


@cay(turn=.15)
def cu_rung():
    """Wild tubers: two in their earthy skins with the green still on, one cut open."""
    o = []; g = np.random.default_rng(11)
    for i, (x, z, r, h, le, c) in enumerate(((-.040, -.008, .036, .044, -.35, 'a8744a'), (.036, -.016, .031, .036, .40, 'b8845a'))):
        q = lump([((x, h * .92, z), (r, h, r)), ((x + r * .45, h * .7, z + r * .3), r * .62), ((x - r * .4, h * .55, z + r * .2), r * .60)], .0050, 620, hexc(c), .07, 46., SKIN, i); q.tint(lambda v, k: k * (.62 + .7 * fbm(v, 40.))[:, None] * (1 - .30 * smooth(.6, .95, np.sin(v[:, 1] * 420 + 3 * fbm(v, 20.))))[:, None]); o.append(q); T = A(x, h * 1.88, z)
        for j in range(5): a = j * 2.4 + i; d = A(np.cos(a) * .5 + le * .4, 1, np.sin(a) * .5); o += [stem([T - Y * .006, T + unit(d) * .024, T + unit(d) * .050 + A(np.cos(a), 0, np.sin(a)) * .006], .0030, .0018, hexc('a04a5a'), 6, 6, tip=hexc('6f9a44')), petal(T + unit(d) * .044, d + A(np.cos(a), -.1, np.sin(a)) * .7, Y, .044, .0135, hexc('3a6e2e'), hexc('8ab04e'), curl=-.30, cup=.3, ruff=.35, stuff=SKIN, seed=j, vein=.3)]
        for j in range(7): a = g.uniform(0, TAU); p = A(x + np.cos(a) * r * .85, h * g.uniform(.3, 1.2), z + np.sin(a) * r * .85); o.append(stem([p, p + A(np.cos(a), -.3, np.sin(a)) * .012, p + A(np.cos(a), -1., np.sin(a)) * .020], .0014, .0004, hexc('7a5638'), 5, 4))
    R = onto(unit(A(.12, .55, .85)), (1, 0, 0)); C = A(.006, .024, .050); o += [lathe([(0, -.022), (.014, -.019), (.023, -.009), (.0265, 0)], 20, stuff=SKIN, col=hexc('94643f')).map(R, C)]; f = lathe([(.0265, 0), (.0250, .0014), (.0190, .0018), (.0120, .0018), (.006, .0018), (0, .0018)], 20, stuff=BONE, col=(1, 1, 1)); rr = np.hypot(f.v[:, 0], f.v[:, 2]); f.col = np.where((rr > .0225)[:, None], hexc('c07a86'), hexc('f6e6bc')) * (.93 + .10 * np.sin(rr * 1500))[:, None]; o.append(f.map(R, C))
    return o


def make(name):
    f, m = CAY[name]; p = join([q for q in f() if q is not None]); p.v[:, 1] = np.maximum(p.v[:, 1], 0); sk = Skel(); sk.meta = {k: v for k, v in m.items() if v is not None}; p.w = None; ao = shade(p, 48, .10); save(OUT + '/vp-' + name + '.bin', sk, p, None, .50 + .50 * ao); print('vp-' + name, 'faces', len(p.f), 'size', np.ptp(p.v, 0).round(2))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); bad = 0
    for n in sys.argv[1:] or list(CAY):
        try: make(n)
        except Exception as e: import traceback; bad += 1; print('FAILED', n, type(e).__name__, e, [f'{q.name}:{q.lineno}' for q in traceback.extract_tb(e.__traceback__)][-4:])
    if bad: sys.exit(f'failed: {bad}')
