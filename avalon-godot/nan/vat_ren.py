"""Ores for the forge, the smith's three helpers and five things that people miss. python3 vat_ren.py [names]
Real size in metres, standing on the ground at the origin; ores are also set out on the maps, blown up to about 0.6 m, and seen from above."""
import os, sys
from gear import *
from gear import LOOSE as _OLD
ALL_ = {}


def ore(light='cfe4ff', **meta):
    def put(f): ALL_[f.__name__] = (f, dict(pal={'5': light}, **meta)); return f
    return put


H = hexc
ROCK = dict(stuff=BONE)      # dull; STONE is wet and shines


def flat(p):
    """Every face its own plane: struck stone."""
    f = p.f; v = p.v[f].reshape(-1, 3); n = unit(np.cross(v[1::3] - v[::3], v[2::3] - v[::3])); m = p.n[f].mean(1); n = unit(n * np.sign((n * m).sum(1))[:, None] * .75 + m * .25); return Part(v, np.arange(len(v)).reshape(-1, 3), np.repeat(n, 3, 0), stuff=BONE)


def lump(r, seed=0, cuts=14, deep=.52, res=.0030, tris=1500, rough=.004, fine=60., add=None, base=0., at=(0, 0, 0), **kw):
    """A broken rock: a ball struck flat on `cuts` sides, standing on the ground."""
    g = np.random.default_rng(seed); r = np.broadcast_to(np.asarray(r, float), 3); at = A(*at); m = r * 1.15 + .012; c = Clay(at - m * [1, 0, 1] - [0, .02, 0], at + m * [1, 2, 1], res); o = at + A(0, r[1] * .82, 0); c.ball(o, r, 0); X, Y, Z = np.meshgrid(*c.ax, indexing='ij')
    for d in unit(g.normal(size=(cuts, 3)) * [1, .9, 1]): h = np.sqrt(((d * r) ** 2).sum()) * g.uniform(deep, .84); q = (X - o[0]) * d[0] + (Y - o[1]) * d[1] + (Z - o[2]) * d[2] - h; c.d = np.maximum(c.d, np.float32(q))
    if add: add(c)
    if rough: c.bend(lambda p: rough * (fbm(p + seed, fine, 3) - .5) * 2)
    c.d = np.maximum(c.d, np.float32(base - c.ax[1][None, :, None])); return flat(c.part(tris, **{**ROCK, **kw})), c


def dyed(p, a, b, f=30., lo=.40, hi=.62, seed=0):
    """Two colours in patches, darker towards the ground."""
    a, b = H(a), H(b)
    def fn(v, c): k = smooth(lo, hi, fbm(v + seed * 1.7, f))[:, None]; return (a * (1 - k) + b * k) * (.72 + .28 * smooth(0, .05, v[:, 1]))[:, None]
    return p.tint(fn)


def crumbs(n, r, size, col, seed=0, stuff=STONE, **kw):
    g = np.random.default_rng(seed); o = []
    for i in range(n): a = g.random() * TAU; q = r * g.uniform(.75, 1.15); s = size * g.uniform(.5, 1.2); o.append(crystal((np.cos(a) * q, -.2 * s, np.sin(a) * q), (g.normal() * .5, 1, g.normal() * .5), s, s * .7, 5, i, stuff=stuff, col=H(col) * g.uniform(.7, 1.2), edge=.08, **kw))
    return o


def nail(p, d, L, r=.0042, bent=0., col='4a3a34', seed=0):
    """A forged nail: square, tapering, with a hammered head."""
    d = unit(A(*d)); R = frame(d); p = A(*p); t = np.linspace(0, 1, 7); P = p + d * (t * L)[:, None] + R[:, 0] * (bent * L * t ** 2)[:, None]
    return [tube(P, r * (1.05 - .85 * t), 4, stuff=METAL, col=H(col), edge=.35), crystal(p + d * -.002, d, .006, r * 2.5, 6, seed, stuff=METAL, col=H(col) * 1.15, edge=.4).map(None, d * -.003)]


# ---------------------------------------------------------------- ores
@ore('ff7a2a')
def qu_01():
    """Nails and a strap hinge raked out of the ashes of a house; some of it still glows."""
    ash, c = lump((.082, .026, .066), 3, 4, .80, .0034, 1100, .007, 45.); o = [dyed(ash, '6a645e', '2c2826', 40)]; g = np.random.default_rng(7)
    y = lambda x, z: c.hit(A(x, .12, z)[None], A(0, -1, 0))[0]
    n = 34; t = np.linspace(0, 1, 26); w = .0135 * (1.05 - .42 * t) + .016 * np.exp(-((t - .90) / .055) ** 2); u = np.linspace(-1, 1, 7); G = np.stack([np.stack([w * q, .185 * t, .0024 * np.sin(t * 9) + 0 * t], 1) for q in u], 1); strap = sheet(G, .0055, (0, 0, 1), stuff=METAL, col=H('2c2422')); strap = strap.tint(lambda v, k: k * (.6 + .8 * fbm(v, 60))[:, None]); T = rot((1, 0, 0), -.22) @ rot((0, 0, 1), PI - .38); at = A(.030, .172, -.040)
    hinge = [strap, tube([[-.022, 0, 0], [.022, 0, 0]], .0088, 12, stuff=METAL, col=H('3a302c'), edge=.3)] + [ball((0, q, .0045), .0052, 8, stuff=METAL, col=H('7a6a60')) for q in (.045, .100)]
    o += [q.map(T, at) for q in hinge]
    for i, (x, z, d, L, b) in enumerate(((-.040, .022, (-.35, -1, .15), .105, .10), (-.058, -.010, (.30, -1, -.2), .085, -.12), (-.012, .040, (.55, -.75, .55), .090, .25), (.022, .046, (-.9, -.30, .25), .085, .1), (-.030, -.036, (-.1, -1, -.35), .100, 0), (.004, -.004, (.25, -1, .30), .120, -.10))):
        d = unit(A(*d)); q = y(x, z); o += nail(q - d * (L * .72), d, L, .0044, b, ('5a4238', '3e342f', '6e4a36')[i % 3], i)
    for i in range(6): a = i * 1.05 + .4; q = y(np.cos(a) * .048, np.sin(a) * .040); o.append(light_(crystal(q - A(0, .004, 0), (g.normal() * .4, 1, g.normal() * .4), .012, .0075, 5, i, stuff=GLOW, glow=.75)))
    for i in range(5): a = i * 1.27 + 1.; q = y(np.cos(a) * .060, np.sin(a) * .046); o.append(box(q, (.034, .012, .013), rot((0, 1, 0), a * 2.3) @ rot((0, 0, 1), .25), .003, stuff=WOOD, col=H('1e1a18')))
    return o


@ore('d8e0d0')
def qu_02():
    """An antler that lay so long that it became stone: grey outside, ringed like a gem where it broke."""
    c = Clay((-.13, -.02, -.07), (.13, .25, .07), .0031); beam = curve([(-.052, .012, .0), (-.050, .070, .008), (-.018, .130, .004), (.032, .172, -.006), (.062, .222, -.004)], 12); c.path(beam, np.linspace(.0215, .0085, 12), .012)
    for i, d, L, r in ((2, (-.75, .75, .35), .062, .0125), (5, (-.45, 1, -.15), .085, .0120), (8, (.95, .28, .1), .070, .0100), (9, (-.15, 1, .25), .056, .0085)): d = unit(A(*d)); c.path(curve([beam[i], beam[i] + d * L * .55 + A(0, -.004, 0), beam[i] + d * L + A(0, L * .22, 0)], 6), np.linspace(r, .0030, 6), .012)
    c.ball((-.052, .014, 0), (.034, .017, .032), .015); c.bend(lambda p: .0042 * (fbm(p * [1, .35, 1], 90) - .5)); c.d = np.maximum(c.d, np.float32(-c.ax[1][None, :, None])); X, Y, Z = np.meshgrid(*c.ax, indexing='ij'); d = unit(A(.45, .75, .85)); c.d = np.maximum(c.d, np.float32((X - .053) * d[0] + (Y - .205) * d[1] + (Z + .004) * d[2]))
    p = c.part(2300, stuff=BONE, col=H('8f897c')); p.edge = p.edge * .3; p.tint(lambda v, k: k * (.52 + .75 * fbm(v * [1, .3, 1], 70))[:, None] * (.70 + .30 * smooth(0, .06, v[:, 1]))[:, None])
    q = A(.053, .205, -.004); R = frame(d); rings = [lathe([(0, .0012 - i * .0003), (r, .0012 - i * .0003), (r * 1.02, -.002)], 14, stuff=BONE, col=H(k), edge=0.).map(np.stack([R[:, 0], d, R[:, 1]], 1), q) for i, (r, k) in enumerate(((.0035, 'f4ead0'), (.0062, 'b8683a'), (.0088, 'ecd8b0'), (.0108, '7a5a44')))]
    rock, _ = lump((.082, .030, .056), 5, 12, .60, .0036, 700, .003); rock = dyed(rock, '6e6a62', '8c8574', 30)
    return [p, rock] + rings + [ball((x, y, z), r, 7, .55, stuff=CLOTH, col=H('6f7f3e')) for x, y, z, r in ((-.072, .020, .022, .010), (-.060, .024, .028, .007), (.040, .020, .018, .009), (.052, .017, .008, .006))] + crumbs(5, .062, .016, '6e6a60', 2)


@ore('d07a30')
def qu_03():
    """Bog iron: black wet knobs that grew together under the mud, rusty red where it broke, with roots and duckweed."""
    g = np.random.default_rng(3); c = Clay((-.10, -.02, -.09), (.10, .13, .09), .0031); c.ball((0, .035, 0), (.062, .042, .052), 0)
    for i in range(22): a = i * 2.4; e = np.arccos(1 - .95 * (i + .5) / 22); d = A(np.sin(e) * np.cos(a), np.cos(e), np.sin(e) * np.sin(a)); r = g.uniform(.013, .024); c.ball(A(0, .032, 0) + d * [.060, .048, .050], r, .007)
    c.d = np.maximum(c.d, np.float32(-c.ax[1][None, :, None])); X, Y, Z = np.meshgrid(*c.ax, indexing='ij'); n = unit(A(.55, .45, .75)); cut = (X * n[0] + (Y - .035) * n[1] + Z * n[2]) - .050; c.d = np.maximum(c.d, np.float32(cut)); c.bend(lambda p: .0022 * (fbm(p, 110) - .5))
    p = c.part(2300, stuff=STONE); k = smooth(-.0035, -.0005, (p.v @ n) - .035 * n[1] - .050); rust = H('8a3a14') * (.55 + .9 * fbm(p.v, 75))[:, None]; p.col = np.clip((H('26211e') * (.7 + .8 * fbm(p.v, 40))[:, None]) * (1 - k)[:, None] + rust * k[:, None], 0, 1)
    o = [p]
    for i in range(6): a = i * 1.1 + .5; q = c.onto(np.stack([A(np.cos(b) * .055, .085 - .085 * u, np.sin(b) * .050) for u, b in zip(np.linspace(0, 1, 9), a + np.linspace(0, .9, 9) * (1 if i % 2 else -1))]), .0012); o.append(tube(q, np.linspace(.0032, .0012, 9), 5, stuff=WOOD, col=H('6b4a2c')))
    q = c.hit(np.stack([g.uniform(-.045, .035, 13), 0 * g.random(13) + .13, g.uniform(-.045, .020, 13)], 1), A(0, -1, 0), .0008); s = c.slope(q); return o + [ball((0, 0, 0), .0062 * g.uniform(.7, 1.1), 8, .22, stuff=CLOTH, col=H('7fa03a') * g.uniform(.75, 1.15)).map(np.stack([frame(m)[:, 0], m, frame(m)[:, 1]], 1), v) for v, m in zip(q, s)]


@ore('5fe0b0')
def qu_04():
    """Native copper: a red metal tree growing out of green stone."""
    rock, c = lump((.070, .036, .058), 11, 14, .52, .0032, 1100, .003); o = [dyed(rock, '2f7a5c', '6a5848', 34, .36, .52, 2)]; g = np.random.default_rng(6)
    for i, (x, z, d, L, r) in enumerate(((.004, .0, (.12, 1, .10), .125, .0105), (-.028, .006, (-.55, 1, .2), .085, .0085), (.030, -.008, (.70, 1, -.1), .090, .0085), (.010, .026, (.25, .8, .95), .066, .0070), (-.004, -.026, (-.2, .9, -.85), .070, .0070))):
        b = c.hit(A(x, .13, z)[None], A(0, -1, 0))[0] - A(0, .010, 0); d = unit(A(*d)); s = unit(np.cross(d, A(0, .2, 1))); P = b + d * (np.linspace(0, 1, 7) * L)[:, None] + s * (.006 * np.sin(np.linspace(0, 5, 7) + i))[:, None]; col = H('c8643a'); o.append(tube(P, r * np.linspace(1, .42, 7), 6, stuff=METAL, col=col, edge=.45))
        for j in range(5): e = 1 if j % 2 else -1; q = P[j + 1]; o.append(crystal(q, d * .75 + s * e * .9 + np.cross(d, s) * g.uniform(-.5, .5), L * (.36 - .045 * j), r * .62, 5, j + i * 7, stuff=METAL, col=col * g.uniform(.85, 1.2)))
        o.append(crystal(P[-1] - d * .004, d, .016, r * .62, 5, i, stuff=METAL, col=col * 1.2))
    return o + [crystal((np.cos(a) * .047, .004, np.sin(a) * .039), (np.cos(a), .9, np.sin(a)), .026, .0085, 5, i, stuff=STONE, slot=5, col=(.8, .8, .8), glow=.05) for i, a in enumerate((.6, 2.1, 3.7, 5.2))]


@ore('eaf2ff')
def qu_05():
    """Silver that ran out of forgotten candlesticks in a fire and froze: a stick half sunk in its own pool."""
    g = np.random.default_rng(5); c = Clay((-.10, -.012, -.09), (.10, .06, .09), .0030); c.ball((0, .003, 0), (.070, .0105, .058), 0)
    for i in range(9): a = i * .7 + .3; L = g.uniform(.055, .085); c.cone((0, .004, 0), (np.cos(a) * L, .003, np.sin(a) * L * .85), .011, g.uniform(.006, .011), .012)
    c.d = np.maximum(c.d, np.float32(-c.ax[1][None, :, None])); S_ = H('c4ccd8'); pool = c.part(900, stuff=METAL, col=S_); T = rot((0, 0, 1), -.30) @ rot((1, 0, 0), .12)
    stick = [lathe([(.040, -.006), (.040, .004), (.030, .012), (.014, .018), (.0095, .032), (.0165, .041), (.0165, .046), (.0085, .055), (.0080, .080), (.0145, .090), (.0145, .096), (.0095, .104), (.0110, .116), (.0260, .122), (.0275, .128), (.0110, .130), (.0110, .142), (.0085, .142), (.0085, .130)], 22, stuff=METAL, col=S_ * .92, edge=.12)]
    k = Clay((-.05, -.01, -.05), (.05, .17, .05), .0028)      # what ran down it
    for i in range(6): a = i * 1.05; y0 = .128; L = g.uniform(.030, .085); r = .0268; P = curve([(np.cos(a) * r * .6, y0 + .003, np.sin(a) * r * .6), (np.cos(a) * r, y0, np.sin(a) * r), (np.cos(a) * r * 1.03, y0 - L * .5, np.sin(a) * r * 1.03), (np.cos(a) * r * .98, y0 - L, np.sin(a) * r * .98)], 7); k.path(P, [.0038, .0040, .0032, .0028, .0030, .0042, .0056], .006)
    k.ball((0, .134, 0), (.020, .008, .020), .006); stick += [k.part(900, stuff=METAL, col=S_ * 1.08), ball((0, .143, 0), .0082, 9, 1.2, stuff=CLOTH, col=H('e8dcc0')), tube([[0, .150, 0], [.002, .160, .001]], .0013, 5, stuff=CLOTH, col=H('1a1614'))]
    return [pool.tint(lambda v, q: q * (.75 + .5 * fbm(v, 50))[:, None])] + [q.map(T, (-.012, .010, 0)) for q in stick] + [ball((x, .004, z), r, 8, .75, stuff=METAL, col=S_) for x, z, r in ((.082, .030, .009), (.074, .052, .006), (-.078, -.040, .008), (-.050, .066, .0065))]


@ore('7fd0ff')
def qu_06():
    """Three stones that the river ground flat, one on the other, with a white vein; no blade wears them down."""
    o = []; g = np.random.default_rng(1)
    for i, (r, at, tilt, a, b) in enumerate((((.074, .023, .056), (0, .021, 0), .03, '3d5666', '5a7484'), ((.054, .019, .043), (.008, .059, -.004), -.07, '6e8794', '94a6ac'), ((.034, .014, .028), (-.002, .090, .003), .10, '2c4250', '4a6472'))):
        c = Clay(A(-r[0], -r[1], -r[2]) * 1.2, A(*r) * 1.2, .0028); c.ball((0, 0, 0), r, 0); c.bend(lambda p: .0035 * (noise(p + i * 3, 22) - .5)); p = c.part(780, stuff=STONE); n = unit(A(.55, .5, .35 - .5 * i)); v = p.v; k = smooth(.4, .6, noise(v + i, 26))[:, None]; p.col = H(a) * (1 - k) + H(b) * k; p.edge = p.edge * 0; q = np.arange(40) / 40 * TAU; F = frame(n); w_ = [tube(c.onto((F[:, 0] * np.cos(q)[:, None] + F[:, 1] * np.sin(q)[:, None]) * np.array(r) + n * (e + .0025 * np.sin(q * 3 + i))[:, None], -.0004), h, 5, closed=True, stuff=STONE, col=H('eef4f4')) for e, h in ((.002, .0022), (.011, .0010))]; o += [s.map(rot((0, 0, 1), tilt) @ rot((0, 1, 0), i * 1.1), at) for s in [p] + w_]
    o += [ball((np.cos(a) * .078, .006, np.sin(a) * .062), .010 * s, 9, .65, stuff=STONE, col=H(c_)) for a, s, c_ in ((.5, 1.2, '94a6ac'), (1.1, .8, '5a7484'), (2.7, 1., '3d5666'), (4.2, 1.25, '8a7f6c'), (5.3, .75, '94a6ac'))]
    for i in range(4): a = 3.3 + i * .22; o.append(leaf(.050 + .012 * (i % 3), .0042, H('4f7a4a') * (1 + .1 * i), .9).map(frame((np.cos(a), .25, np.sin(a)), (np.cos(a) * .6, 1, np.sin(a) * .6)), (np.cos(a) * .060, .002, np.sin(a) * .050)))
    return o + [light_(ball(A(*p), .0036, 7, stuff=GLOW, glow=.35)) for p in ((.030, .041, .036), (-.040, .036, .030), (.022, .076, .024))]


@ore('cfe4ff')
def qu_07():
    """The bolt of a city gate, broken at last: a square bar as thick as a wrist, bright where it snapped, its staple still on it."""
    def bar(L, seed, y0=0., W=.020):
        c = Clay((-.035, -.02, -.035), (.035, L + .03, .035), .0028); c.block((0, L / 2 + .005, 0), (W, L / 2 + .005, W), .0035); X, Y, Z = np.meshgrid(*c.ax, indexing='ij'); q = np.stack([X, 0 * Y + seed, Z], -1).reshape(-1, 3); h = (L - .006 + .020 * (fbm(q, 60) - .5) + .35 * X.ravel()).reshape(X.shape); c.d = np.maximum(c.d, np.float32((Y - h) * .8)); c.bend(lambda p: .0016 * (fbm(p, 60) - .5)); p = c.part(900, stuff=METAL); g_ = normals(p.v, p.f) if False else p.n; top = smooth(.55, .85, g_[:, 1]) * smooth(L - .035, L - .015, p.v[:, 1]); rust = smooth(.50, .66, fbm(p.v, 34))[:, None]; p.col = ((H('4c5460') * (1 - rust) + H('6e4430') * rust) * (1 - top[:, None]) + H('dfe6ee') * top[:, None]) * (.85 + .3 * fbm(p.v, 90))[:, None]; p.edge = np.maximum(p.edge, .15); return p
    a = [bar(.165, 1), box((0, .062, 0), (.058, .020, .058), bevel=.003, stuff=METAL, col=H('2e3238')), box((0, .018, 0), (.050, .012, .050), bevel=.003, stuff=METAL, col=H('2e3238'))] + [ball((x * .030, .062, z * .030), .0055, 8, stuff=METAL, col=H('8a94a0')) for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1))] + [tube(curve([(.026, .050, 0), (.052, .054, 0), (.058, .090, 0), (.036, .106, 0), (.020, .104, 0)], 14), .0055, 7, stuff=METAL, col=H('3a3f48'), edge=.3)]
    b = [bar(.098, 5)]; T = rot((0, 1, 0), .5) @ rot((0, 0, 1), -PI / 2 + .04)
    o = [q.map(rot((0, 0, 1), .16) @ rot((0, 1, 0), .35), (-.026, .004, -.012)) for q in a] + [q.map(T, (.004, .021, .046)) for q in b]
    return o + crumbs(7, .062, .014, 'c4ccd6', 3, stuff=METAL)


@ore('8fe6ff')
def qu_08():
    """Steel that froze in the lake of Camlann: grey blades of metal inside clear ice."""
    base, c = lump((.066, .022, .056), 21, 14, .52, .0034, 700, .003); o = [dyed(base, '7a94a8', 'c4d8e4', 36)]; g = np.random.default_rng(2)
    for i, (x, z, d, L, r) in enumerate(((.0, .0, (.05, 1, .05), .165, .0170), (-.030, .008, (-.42, 1, .10), .115, .0135), (.032, -.004, (.48, 1, -.05), .125, .0140), (.008, .030, (.15, 1, .62), .080, .0110), (-.010, -.030, (-.18, 1, -.58), .092, .0115), (-.045, -.018, (-.95, .8, -.3), .058, .0085), (.044, .024, (.95, .8, .5), .056, .0085))):
        d = unit(A(*d)); o.append(crystal((x, .004, z), d, L, r, 6, i, stuff=STONE, slot=5, col=(.75, .75, .75), glow=.12 + .05 * (i == 0)))
        if i < 5: s = unit(np.cross(d, A(0, .1, 1))); q = crystal(A(x, .004, z) + s * r * (.75 if i % 2 else -.75) + np.cross(d, s) * r * .5, d, L * .82, r * .52, 4, i + 9, stuff=METAL, col=H('8c98a8')); o.append(q)
    for i in range(9): a = i * .7; o.append(crystal((np.cos(a) * .060, .0, np.sin(a) * .050), (np.cos(a) * .9, 1, np.sin(a) * .9), .022 + .010 * (i % 3), .0060, 5, i, stuff=STONE, slot=5, col=(.9, .9, .9), glow=.08))
    return o


@ore('ff6a26')
def qu_09():
    """Three scales a young dragon shed beside the fire: ridged, black-red, and warm along the edge."""
    def scale(L, W, seed):
        n, m = 15, 11; t = np.linspace(0, 1, n); w = W * np.interp(t, [0, .10, .35, .62, .84, .95, 1], [.42, .62, .95, 1, .70, .34, .05]); u = np.linspace(-1, 1, m); G = np.stack([np.stack([w * q, L * t, -.26 * W * np.abs(q) ** 1.7 + .020 * np.sin(PI * t) + .0065 * np.exp(-(q / .12) ** 2) * (1 - t) ** .3 + .0022 * np.cos(q * 14) * np.sin(PI * t)], 1) for q in u], 1); p = sheet(G, .0065, (0, 0, 1), (L, W), stuff=BONE); T = np.clip(p.v[:, 1] / L, 0, 1); ww = np.interp(T, t, w); q = np.abs(p.v[:, 0]) / np.maximum(ww, 1e-4); e = np.maximum(smooth(.55, 1.0, q), smooth(.78, 1.0, T)); ring = .5 + .5 * np.sin(T * 46 + 3 * q ** 2); p.col = np.clip(H('2a0e12') * (1 - e)[:, None] + H('7a1e12') * e[:, None], 0, 1) * (.72 + .38 * ring)[:, None]; p.edge = p.edge * .4
        vein = [light_(tube(np.stack([s * .80 * np.interp(k, t, w), L * k, .020 * np.sin(PI * k) - .26 * W * .80 ** 1.7 + .0050 + 0 * k], 1), .0024 * np.sin(PI * np.linspace(.1, .95, 12)), 5, stuff=GLOW, glow=.8)) for s in (1, -1) for k in (np.linspace(.30, .97, 12),)]
        return [p] + vein
    o = []
    for i, (L, W, x, z, lean_, yaw, roll) in enumerate(((.165, .062, .0, -.014, -.16, .0, .05), (.128, .050, -.048, .020, -.30, -.45, .34), (.112, .045, .046, .026, -.36, .50, -.38))): T = rot((0, 1, 0), yaw) @ rot((1, 0, 0), lean_) @ rot((0, 0, 1), roll); o += [q.map(T, (x, .002, z)) for q in scale(L, W, i)]
    base, _ = lump((.064, .013, .048), 4, 14, .52, .0034, 420, .004); return o + [dyed(base, '2a2422', '4a3a34', 40)] + [light_(crystal((x, .008, z), (0, 1, .2), .012, .006, 5, i, stuff=GLOW, glow=.7)) for i, (x, z) in enumerate(((.026, .044), (-.020, .046), (.056, .006), (-.058, -.008)))]


@ore('fff0b0')
def qu_10():
    """What stays of a star that fell on the island: a burnt shell, burst open, and the light inside it."""
    c = Clay((-.09, -.012, -.09), (.09, .165, .09), .0031); o_ = A(0, .066, 0); c.ball(o_, (.066, .066, .064), 0); c.bend(lambda p: .010 * (noise(p + 5, 34) - .5) + .006 * (noise(p, 80) - .5)); c.ball(o_ + A(.006, .010, .010), .048, .004, '-')
    for d, r in (((.25, .85, .75), .044), ((-.95, .35, .35), .026), ((.95, .15, .2), .022), ((-.2, .55, -.95), .030)): c.ball(o_ + unit(A(*d)) * .064, r, .006, '-')
    c.d = np.maximum(c.d, np.float32(-c.ax[1][None, :, None])); p = c.part(1700, stuff=STONE); r = np.linalg.norm(p.v - o_, axis=1); hot = smooth(.059, .050, r)[:, None]; p.col = np.clip(H('2a2a3c') * (.7 + .8 * fbm(p.v, 45))[:, None] * (1 - hot) + H('d89a3a') * hot, 0, 1)
    q = o_ + A(.004, .006, .006); core = [light_(crystal(q, d, L, .0115, 5, i, stuff=STONE, glow=.85)) for i, (d, L) in enumerate((((.1, 1, .2), .088), ((.75, .5, .7), .058), ((-.8, .6, .4), .056), ((-.1, -.7, .7), .040), ((.6, .5, -.7), .050), ((-.5, .5, -.8), .052), ((.0, .35, 1), .062)))] + [light_(ball(q, .0205, 10, stuff=GLOW, glow=1.))]
    return [p] + core + [crystal((np.cos(a) * .058, -.002, np.sin(a) * .054), (np.cos(a), .8, np.sin(a)), .022, .012, 5, i, stuff=BONE, col=H('2a2a3c'), edge=.08) for i, a in enumerate((.3, 1.4, 2.6, 3.9, 5.1))]


# ---------------------------------------------------------------- the smith's helpers
@ore('9cff9a')
def da_may():
    """A green stone the sea bored a hole through, on a red cord, with a clover of light on it."""
    c = Clay((-.065, -.012, -.035), (.065, .125, .035), .0025); c.ball((0, .050, 0), (.047, .050, .019), 0); c.ball((.020, .030, 0), (.026, .026, .016), .02); c.bend(lambda p: .004 * (noise(p, 26) - .5)); c.cone((-.012, .080, -.04), (-.012, .080, .04), .0105, .0105, .006, '-'); p = c.part(1300, stuff=STONE); v = p.v; band = np.sin(v[:, 0] * 90 + v[:, 1] * 130 + 5 * noise(v, 30)); k = smooth(-.3, .8, band)[:, None]; p.col = H('2f8a5a') * (1 - k) + H('8fd8a0') * k; p.edge = p.edge * 0
    a = np.arange(36) / 36 * TAU; loop = curve([(-.012, .080, .013), (-.020, .110, .012), (-.004, .134, .003), (.012, .118, -.010), (-.004, .094, -.015), (-.012, .080, -.013)], 20); o = [p, tube(loop, .0032, 7, stuff=CLOTH, col=H('b0242a')), tube(curve([(-.012, .080, .014), (-.034, .066, .022), (-.046, .036, .024), (-.040, .012, .026)], 10), .0030, 7, stuff=CLOTH, col=H('b0242a')), ball((-.040, .014, .026), .0062, 9, stuff=METAL, col=GOLD), tassel((-.040, .012, .026), .020, H('b0242a'), 9, 1, .0030, .5)]
    z = c.hit(A(.010, .042, .1)[None], A(0, 0, -1))[0]
    for i in range(4):
        b = i * PI / 2 + PI / 4; e = A(np.cos(b), np.sin(b), 0); f = A(-np.sin(b), np.cos(b), 0); P = z + e * .0045 + np.array([e * (.009 + .008 * np.sin(q) * 1.) + f * .0085 * np.cos(q) for q in np.linspace(PI * 1.5, PI * 3.5, 14)[:-1]]); P = c.onto(P, .0006); o.append(light_(tube(P, .0017, 5, closed=True, stuff=GLOW, glow=.8)))
    return o + [light_(tube(c.onto(np.array([z, z + A(.006, -.014, 0), z + A(.004, -.024, 0)]), .0006), .0014, 5, stuff=GLOW, glow=.8))]


@ore('ffb050')
def dau_toi():
    """Quenching oil: a squat square bottle, nearly black, with a handle, a wax seal and a run of oil down its side."""
    c = Clay((-.06, -.01, -.06), (.06, .15, .06), .0028); c.block((0, .046, 0), (.040, .046, .040), .012); c.ball((0, .090, 0), (.030, .018, .030), .014); c.cone((0, .09, 0), (0, .122, 0), .0125, .0115, .008); glass = c.part(1200, stuff=STONE, col=H('2c1608')); v = glass.v; glass.tint(lambda q, k: k * (.45 + 1.1 * smooth(.060, .072, q[:, 1]) * smooth(.105, .085, q[:, 1]) + .30 * fbm(q, 30))[:, None]); glass.edge = glass.edge * .5
    o = [glass, ring_(.121, .0120, .010, H('6a4a30'), stuff=LEATHER), lathe([(.0090, .122), (.0105, .136), (.0100, .141), (0, .142)], 12, stuff=WOOD, col=H('8a6440')), tube(curve([(.011, .112, 0), (.036, .120, 0), (.046, .098, 0), (.038, .080, 0)], 12), .0052, 7, stuff=STONE, col=H('3a2010'))]
    o += [box((.008, .030, .0405), (.044, .034, .003), bevel=.001, stuff=CLOTH, col=H('cdb88a')), tube([[-.002, .020, .0432], [-.002, .040, .0432]], .0020, 5, stuff=CLOTH, col=H('5a2418')), tube([[-.009, .036, .0432], [.008, .036, .0432]], .0036, 6, stuff=CLOTH, col=H('5a2418'))] + [light_(tube(curve([(.017, .021, .0432), (.023, .028, .0432), (.018, .042, .0432)], 8), [.0030, .0042, .0044, .0036, .0028, .0020, .0012, .0006], 6, stuff=GLOW, glow=.5))]
    drip = Clay((-.06, -.01, .0), (.0, .13, .06), .0024); drip.path(curve([(-.010, .122, .010), (-.018, .098, .024), (-.026, .080, .0400), (-.028, .050, .0425), (-.028, .012, .0425)], 9), [.0030, .0032, .0036, .0034, .0030, .0030, .0036, .0046, .0052], .004); o.append(drip.part(350, stuff=STONE, col=H('120a06')))
    return o + [lathe([(0, .0005), (.022, .0005), (.024, .0015), (.020, .0030), (0, .0034)], 16, stuff=STONE, col=H('120a06')).map(np.diag([1., 1, .7]), (-.030, 0, .056))]


@ore('ffc860')
def an_tho():
    """The master smith's seal: a steel stamp lying on its side, a hammer and a star burning in its face."""
    fr = [(0, 0), (.034, 0), (.034, .010), (.026, .018), (.018, .040), (.0125, .060)]; body = [box((0, .012, 0), (.068, .024, .068), bevel=.006, stuff=METAL, col=H('78828e')), box((0, .027, 0), (.054, .008, .054), bevel=.003, stuff=METAL, col=BRASS), lathe([(.024, .030), (.022, .038), (.012, .046), (.011, .058), (.0165, .064), (.0165, .072)], 16, stuff=METAL, col=H('78828e'), edge=.2), lathe([(.0145, .070), (.0200, .088), (.0185, .112), (.0125, .126)], 14, stuff=WOOD, col=H('5a3420')), lathe([(.0150, .124), (.0190, .130), (.0190, .138), (.0120, .146), (0, .148)], 14, stuff=METAL, col=BRASS, edge=.2)]
    M = lambda P, r: light_(tube([[x, -.0008, -z] for x, z in P], np.tile([.0014, r], (len(P), 1)) if False else r, 5, stuff=GLOW, glow=.9)); s = .025; body += [M([(-s, -s), (s, -s), (s, s), (-s, s), (-s, -s)], .0014), M([(0, .020), (0, -.004)], .0030), M([(-.014, -.008), (.013, -.008)], .0058)]
    for i in range(5): a = i / 5 * TAU; body.append(M([(-.014, .012), (-.014 + .006 * np.sin(a), .012 + .006 * np.cos(a))], .0012))
    T = rot((0, 1, 0), .30) @ rot((1, 0, 0), -PI / 2 - .20) @ np.eye(3); o = [q.map(T, (0, 0, 0)) for q in body]; low = min(q.v[:, 1].min() for q in o); mid = np.concatenate([q.v for q in o]).mean(0) * [1, 0, 1]; o = [q.map(None, -mid - A(0, low, 0)) for q in o]
    return o


# ---------------------------------------------------------------- things people miss
@ore('ff7a2a')
def nv_01():
    """The key of a house that burned: a big door key, black with smoke, on a charred scrap of the door."""
    I_ = H('3a3634'); a = np.arange(26) / 26 * TAU; k = [tube(np.stack([np.cos(a) * r * 1.0 + x, .172 + dy + np.sin(a) * r, 0 * a], 1), .0050, 7, closed=True, stuff=METAL, col=I_, edge=.35) for r, x, dy in ((.0165, -.0150, 0), (.0165, .0150, 0), (.0150, 0, .021))] + [tube([[0, .160, 0], [0, .020, 0]], .0065, 9, stuff=METAL, col=I_, edge=.3), ring_(.146, .0070, .012, I_ * 1.3), ring_(.128, .0070, .007, I_ * 1.3)] + [box(p, s, bevel=.0015, stuff=METAL, col=I_ * 1.1) for p, s in (((.018, .036, 0), (.030, .030, .0065)), ((.036, .046, 0), (.010, .010, .0065)), ((.036, .026, 0), (.010, .010, .0065)))]
    k = join(k); k.tint(lambda v, c: np.where((fbm(v, 60) > .60)[:, None], H('8a7f74'), c * (.6 + .8 * fbm(v, 80))[:, None])); T = rot((1, 0, 0), -.24) @ rot((0, 0, 1), -.20); c = Clay((-.08, -.012, -.05), (.08, .06, .06), .0032); c.block((0, .013, .004), (.056, .013, .030), .004); c.bend(lambda p: .010 * (fbm(p * [.35, 1, 1.6], 70) - .5) + .012 * (fbm(p, 24) - .5)); c.d = np.maximum(c.d, np.float32(-c.ax[1][None, :, None])); w = c.part(1000, stuff=WOOD); w.tint(lambda v, q: (H('16120f') + (H('5a3c26') - H('16120f')) * smooth(.52, .68, fbm(v + 2, 28))[:, None])); g = np.random.default_rng(1)
    o = [k.map(T, (-.004, .004, .004)), w] + [light_(tube(c.onto(np.stack([np.linspace(x, x + .022, 5), 0 * np.linspace(0, 1, 5) + .024, z + .004 * np.sin(np.arange(5) * 2.)], 1), .0004), .0012, 5, stuff=GLOW, glow=.8)) for x, z in ((-.048, .012), (.022, .020), (.018, -.012))]
    tag = [box((0, -.016, 0), (.020, .030, .0030), bevel=.001, stuff=WOOD, col=H('7a5636')), tube([[-.005, -.022, .0022], [-.005, -.010, .0022], [.0, -.017, .0022], [.005, -.010, .0022], [.005, -.022, .0022]], .0010, 5, stuff=WOOD, col=H('1a1210')), tube([[0, .010, 0], [0, -.002, 0]], .0012, 5, stuff=CLOTH, col=H('9a8460'))]; q = T @ A(.030, .160, 0) + A(-.004, .004, .004); return o + [e.map(rot((0, 0, 1), .15), q - A(0, .006, -.004)) for e in tag]


@ore('ffb52a')
def nv_02():
    """A broken piece of honeycomb, standing on edge, the honey running out of it."""
    o = []; g = np.random.default_rng(4); r = .0118; T = rot((1, 0, 0), -.22); W = H('d99a2c'); cells = []
    for i in range(-4, 5):
        for j in range(0, 9):
            x = (i + .5 * (j % 2)) * r * 1.76; y = .010 + j * r * 1.53; e = (x / .066) ** 2 + ((y - .058) / .068) ** 2 + .30 * np.sin(np.arctan2(y - .06, x) * 5 + 1)
            if e < 1.0: cells.append((x, y))
    for n, (x, y) in enumerate(cells):
        a = np.arange(6) / 6 * TAU + PI / 6; full = g.random() < .50; G = []
        for R_, z in ((r * 1.0, -.011), (r * 1.0, .011), (r * .80, .011), (r * .74, -.002)): G.append(np.stack([x + np.cos(a) * R_, y + np.sin(a) * R_, 0 * a + z + (g.uniform(-.0015, .0015) if z > .01 else 0)], 1))
        V = np.concatenate(G); F = [[s * 6 + i, s * 6 + (i + 1) % 6, (s + 1) * 6 + i] for s in range(3) for i in range(6)] + [[s * 6 + (i + 1) % 6, (s + 1) * 6 + (i + 1) % 6, (s + 1) * 6 + i] for s in range(3) for i in range(6)]; F = np.array(F); V = V[F].reshape(-1, 3); F = np.arange(len(V)).reshape(-1, 3); q = np.cross(V[1::3] - V[::3], V[2::3] - V[::3]); q = unit(q); s = np.arange(36) % 36; mid = V.reshape(-1, 3, 3).mean(1) - A(x, y, 0); inn = np.concatenate([np.tile([1, 1, 1, 1, 1, 1], 1), np.zeros(6), -np.ones(6)] * 2); o_ = np.where(inn > 0, 1, np.where(inn < 0, -1, 0)); s_ = np.sign((q * (mid * [1, 1, 0])).sum(1)); s_ = np.where(o_ == 0, np.sign(q[:, 2]) * 1., s_ * o_); s_[s_ == 0] = 1; q = q * s_[:, None]; F = np.where((s_ < 0)[:, None], F[:, ::-1], F); o.append(wind(Part(V, F, np.repeat(q, 3, 0), stuff=CLOTH, col=W * g.uniform(.80, 1.15), edge=0.)))
        b = np.append(a, a[0]); z = .0065 if full else -.0015; P = np.stack([x + np.cos(a) * r * .84, y + np.sin(a) * r * .84, 0 * a + z], 1); V = np.concatenate([[[x, y, z + (.003 if full else 0)]], P]); o.append(Part(V, np.array([[0, 1 + i, 1 + (i + 1) % 6] for i in range(6)]), np.tile([0., 0, 1], (7, 1)), stuff=STONE, slot=5 if full else 0, col=(.85, .85, .85) if full else H('7a4a14'), glow=.16 if full else 0.))
        o.append(Part(np.concatenate([[[x, y, -.011]], np.stack([x + np.cos(a) * r, y + np.sin(a) * r, 0 * a - .011], 1)]), np.array([[0, 1 + (i + 1) % 6, 1 + i] for i in range(6)]), np.tile([0., 0, -1], (7, 1)), stuff=CLOTH, col=W * .8, edge=0.))
    o = [q.map(T, (0, 0, 0)) for q in o]; c = Clay((-.09, -.01, -.05), (.09, .12, .09), .0030); top = T @ A(0, 0, 0)
    for x, y0, y1 in ((-.030, .060, .004), (.012, .085, .020), (.034, .045, .004)): p0, p1 = T @ A(x, y0, .013), T @ A(x + .002, y1, .014); c.path([p0, (p0 + p1) / 2, p1], [.0045, .0036, .0060], .006)
    c.ball((-.004, .002, .030), (.062, .0062, .034), .010); c.ball((.030, .002, .050), (.022, .0052, .018), .010); c.d = np.maximum(c.d, np.float32(-c.ax[1][None, :, None])); h = light_(c.part(900, stuff=STONE)); h.col[:] = .8; h.glow = h.glow * 0 + .13
    bee = [ball((0, 0, 0), .0060, 9, stuff=HIDE, col=H('3a2410')).map(np.diag([.8, .8, 1.5])), ball((0, 0, -.002), .0062, 9, stuff=HIDE, col=H('e8a020')).map(np.diag([.86, .86, .5])), ball((0, .001, .0095), .0040, 8, stuff=HIDE, col=H('3a2410'))] + [leaf(.014, .0045, H('e8f0f4'), .1).map(frame((0, 1, 0), (s, .3, -.7)), (0, .004, .002)) for s in (1, -1)]
    return o + [h] + [q.map(T @ rot((0, 0, 1), .5) @ rot((1, 0, 0), -PI / 2 + PI) @ np.eye(3) * 1.25, T @ A(-.022, .094, .0175)) for q in bee]


@ore('ffd98a')
def nv_03():
    """Old Hobb's float: painted cork on a quill, his name cut into it, the line still wound about its foot."""
    R_, W_, K = H('b8322a'), H('e8dcc4'), H('8a6038'); prof = [(0, .042), (.010, .043), (.020, .052), (.0275, .068), (.0300, .086), (.0275, .104), (.0180, .120), (.0080, .128), (0, .129)]; P = np.array(curve([(a, b, 0) for a, b in prof], 26))[:, :2]; P[0, 0] = P[-1, 0] = 0; f = lathe(P, 24, stuff=WOOD, col=W_, edge=0.); y = f.v[:, 1]; k = smooth(.0855, .0865, y)[:, None]; band = (smooth(.079, .0795, y) * smooth(.0835, .083, y))[:, None]; f.col = (W_ * (1 - k) + R_ * k) * (1 - band) + H('2c3a48') * band; wear = smooth(.60, .70, fbm(f.v, 46))[:, None]; f.col = f.col * (1 - wear) + K * wear
    o = [f, tube([[0, .130, 0], [0, .182, 0]], [.0042, .0022], 7, stuff=BONE, col=H('d8c8a0')), ball((0, .183, 0), .0045, 8, stuff=WOOD, col=R_), tube([[0, .044, 0], [0, .006, 0]], [.0050, .0034], 7, stuff=BONE, col=H('6a4a30')), wrap(.020, .042, .0052, H('cfc4a4'), .0011, .0012, 9, stuff=CLOTH), ring_(.128, .0050, .008, BRASS)]
    g = lambda pts, r=.0011: tube([[np.sin(x / .0285) * q, yy, np.cos(x / .0285) * q] for x, yy in pts for q in (np.interp(yy, P[:, 1], P[:, 0]) + .0004,)], r, 5, stuff=WOOD, col=H('2a1a12')); u, h = .0052, .0105
    x0 = -.0205
    for L in ('H', 'o', 'b', 'b'):      # the name, cut with a knife
        y0 = .064
        if L == 'H': o += [g([(x0, y0), (x0, y0 + h)]), g([(x0 + u * 1.3, y0), (x0 + u * 1.3, y0 + h)]), g([(x0, y0 + h / 2), (x0 + u * 1.3, y0 + h / 2)])]
        else:
            q = np.arange(9) / 8 * TAU; o.append(g([(x0 + u * .55 + np.cos(e) * u * .55, y0 + u * .55 + np.sin(e) * u * .55) for e in q]))
            if L == 'b': o.append(g([(x0, y0), (x0, y0 + h)]))
        x0 += u * 2.05
    T = rot((0, 0, 1), -.0); coil = [tube(np.stack([np.cos(t) * (.030 + .0016 * np.sin(t * 2.7)), .004 + .0011 * t / TAU + .0010 * np.sin(t * 3.1), np.sin(t) * (.026 + .0018 * np.cos(t * 1.9))], 1), .0014, 5, stuff=CLOTH, col=H('d8ceae')) for t in (np.linspace(0, TAU * 5, 90),)]; hook = tube(curve([(.030, .006, 0), (.052, .008, .010), (.066, .006, .012), (.074, .010, .004), (.066, .018, -.002), (.060, .015, .0)], 16), np.linspace(.0016, .0009, 16), 6, stuff=METAL, col=H('a8b0b8')); lead = ball((.044, .0062, .006), .0062, 9, 1.3, stuff=METAL, col=H('5a626c')); return [q.map(rot((0, 0, 1), -.10) @ rot((1, 0, 0), -.06), (0, .002, 0)) for q in o] + coil + [hook, lead]


@ore('ffc070')
def nv_04():
    """A miner's brass tag: who goes down hangs it up, who comes back takes it home. Number seven, and a pick."""
    a = np.arange(40) / 40 * TAU; D = np.stack([np.cos(a) * .046, .056 + np.sin(a) * .046], 1); hole = np.stack([np.cos(a[::4]) * .0065, .090 + np.sin(a[::4]) * .0065], 1); B_ = H('a87430'); p = plate(D, .0085, .35, .0024, holes=[hole], tris=1200, stuff=METAL, col=B_); p.tint(lambda v, c: c * (.62 + .7 * fbm(v, 45))[:, None] + (H('4a8a70') - c) * (.8 * smooth(.60, .72, fbm(v + 4, 40)))[:, None]); K = H('4a2c12'); z = .0046
    o = [p, tube(np.stack([np.cos(a) * .0395, .056 + np.sin(a) * .0395, 0 * a + z], 1), .0016, 5, closed=True, stuff=METAL, col=B_ * 1.25, edge=.4)] + [tube([(x, y, z) for x, y in q], np.tile([r, .0014], (len(q), 1)), 6, ref=A(1, .01, 0), stuff=METAL, col=B_ * 1.3 if False else K) for q, r in (([(-.013, .072), (.013, .072), (-.004, .032)], .0034),)] + [ball((np.cos(q) * .0335, .056 + np.sin(q) * .0335, z - .0004), .0021, 6, stuff=METAL, col=K) for q in np.arange(7) / 7 * TAU * .72 - 2.7 + .27]
    T = rot((1, 0, 0), -.30) @ rot((0, 0, 1), .12); o = [q.map(T, (0, .004, -.004)) for q in o]; h = T @ A(0, .090, 0) + A(0, .004, -.004); C_ = H('6a6660'); way = curve([h + A(0, .004, 0), h + A(.022, .018, -.010), h + A(.050, -.030, -.016), (.066, .008, -.010), (.070, .004, .020), (.046, .004, .040), (.014, .004, .036)], 17)
    for i in range(16): m = (way[i] + way[i + 1]) / 2; d = unit(way[i + 1] - way[i]); s = unit(np.cross(d, A(.2, 1, .1))); s = s if i % 2 else np.cross(d, s); q = np.arange(10) / 10 * TAU; o.append(tube(m + d * (np.cos(q) * .0072)[:, None] + s * (np.sin(q) * .0042)[:, None], .0014, 5, closed=True, stuff=METAL, col=C_, edge=.3))
    rock, _ = lump((.034, .024, .022), 8, 14, .52, .0032, 420, .003, at=(-.008, 0, -.030)); return o + [dyed(rock, '4a4440', '6a5a4c', 40)] + [light_(crystal((-.010, .036, -.034), (.2, 1, .2), .014, .006, 5, 1, stuff=STONE, glow=.35))]


@ore('ffcf70')
def nv_05():
    """What is left of a votive candle in its little dish, with a vow on a strip of paper tied to it. It went out."""
    D_ = H('8a7a5a'); o = [lathe([(0, .002), (.036, .002), (.050, .008), (.056, .017), (.0585, .017), (.0525, .005), (.038, 0), (0, 0)][::-1], 26, stuff=METAL, col=D_, edge=.25), tube(curve([(.056, .012, 0), (.078, .016, .004), (.082, .030, .002), (.066, .030, 0), (.056, .016, 0)], 14), .0032, 7, stuff=METAL, col=D_)]
    c = Clay((-.055, -.002, -.055), (.055, .115, .055), .0026); c.cone((0, .006, 0), (0, .070, 0), .0265, .0255, 0); X, Y, Z = np.meshgrid(*c.ax, indexing='ij'); q = np.arctan2(Z, X); c.d = np.maximum(c.d, np.float32((Y - .074 - .012 * np.sin(q + .6) - .004 * np.sin(q * 3)) * .85)); c.ball((0, .080, 0), (.0185, .013, .0185), .005, '-'); g = np.random.default_rng(6)
    for i in range(9): a = i * .70 + .2; y0 = .074 + .012 * np.sin(a + .6); L = g.uniform(.022, .062); r = .0262; c.path([(np.cos(a) * r * .9, y0, np.sin(a) * r * .9), (np.cos(a) * r * 1.02, y0 - .008, np.sin(a) * r * 1.02), (np.cos(a) * r * 1.03, y0 - L, np.sin(a) * r * 1.03)], [.0040, .0036, .0056], .005)
    c.ball((.006, .006, .010), (.040, .0055, .036), .008); w = c.part(2000, stuff=SKIN, col=H('ecdcb4')); w.tint(lambda v, k: k * (.80 + .20 * smooth(.01, .07, v[:, 1]))[:, None]); w.glow = w.glow + .05 * smooth(.055, .08, w.v[:, 1]); o += [w, tube(curve([(0, .066, 0), (.001, .084, 0), (.006, .094, .002)], 7), .0016, 5, stuff=CLOTH, col=H('17120f')), light_(ball((.0064, .0946, .002), .0022, 7, stuff=GLOW, glow=1.))]
    a = np.arange(30) / 30 * TAU; o.append(tube(np.stack([np.cos(a) * .0305, .036 + .002 * np.sin(a * 2), np.sin(a) * .0305], 1), .0020, 6, closed=True, stuff=CLOTH, col=H('a02a2a'))); t = np.linspace(0, 1, 14); G = np.stack([np.stack([-.010 + x * .0085 + .006 * t, .044 - .040 * np.minimum(t / .72, 1) + 0 * t, .0325 + .0040 * np.sin(t * 5) + .034 * np.maximum(t - .60, 0) / .4], 1) for x in (-1, -.3, .3, 1)], 1); G[..., 1] = np.maximum(G[..., 1], .019 - .012 * smooth(.9, 1, t)[:, None] * 0); o.append(sheet(G, .0008, (0, 0, 1), (.04, .02), stuff=CLOTH, col=H('e0d0a4')))
    o += [tube([[-.014 + .0045 * j, .0415 - .0048 * i, .0345 + .004 * np.sin(i * .6)] for j in (0, 1.4)], .0007, 4, stuff=CLOTH, col=H('4a2418')) for i in range(4)] + [ball((-.004, .036, .0335), .0044, 8, .7, stuff=CLOTH, col=H('a02a2a'))]
    return o


for _k, _v in ALL_.items(): _OLD[_k] = _v      # packed and drawn like the old ones


def tried(n):
    try: make(n); return 0
    except Exception as e: import traceback; print('FAILED', n, repr(e)[:200], [q.lineno for q in traceback.extract_tb(e.__traceback__)][-4:], flush=True); return 1


if __name__ == '__main__':
    import multiprocessing as mp
    names = sys.argv[1:] or list(ALL_)
    with mp.get_context('fork').Pool(4) as pool: bad = sum(pool.map(tried, names, 1))
    if bad: sys.exit(f'failed: {bad}')
