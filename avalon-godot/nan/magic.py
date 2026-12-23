"""The solid things skills call up: thorns, ice, boulders, the great bell, a gate, a serpent's coil. python3 magic.py [names]
They stand on y = 0 and look to +z; what flies lies along +y. Light in colour slot 5 takes the colour of whoever casts."""
import sys
from gear import *
ALL = {}


def called(f): ALL[f.__name__] = f; return f


def spine(P, r, sides=9, n=22, **kw): P = curve(np.asarray(P, float), n); t = np.linspace(0, 1, n); return tube(P, r * (1 - t) ** .75 + .001, sides, **kw)


@called
def gai():
    """A clump of bramble that bursts from the earth."""
    g = np.random.default_rng(3); o = []
    for i in range(6):
        a = i * TAU / 6 + g.uniform(-.3, .3); d = A(np.sin(a), 0, np.cos(a)); H = g.uniform(.62, 1.05); w = g.uniform(.16, .34); q = np.cross((0, 1, 0), d); P = [d * .06 - A(0, .12, 0), d * w * .9 + A(0, H * .35, 0), d * w * 1.25 + q * .05 + A(0, H * .72, 0), d * w * .7 + q * .12 + A(0, H, 0)]; r = .046 * g.uniform(.8, 1.15); o.append(spine(P, r, 9, 24, stuff=WOOD, col=hexc('4a5a2e') * g.uniform(.8, 1.1))); C = curve(np.asarray(P), 24)
        for j in range(4, 22, 2): u = unit(g.normal(size=3) + d * .6); rr = r * (1 - j / 23) ** .75; e = unit(C[j] - C[j - 1]); u = unit(u - e * (u @ e)); o.append(spike(C[j] + u * rr * .5, unit(u + e * .5), .055 + rr * 1.1, .010 + rr * .16, (0, 1, 0), .35, 6, 6, stuff=BONE, col=hexc('c8b487')))
        o.append(leaf(.11, .042, hexc('5f7a34')).map(frame(unit(d + A(0, .4, 0))), C[12])) if i % 2 else None
    return [q for q in o if q is not None]


@called
def bang():
    """Ice that stands up where the cold strikes."""
    g = np.random.default_rng(5); o = [crystal((0, -.08, 0), (.05, 1, .08), .98, .120, 6, 1, stuff=STONE, col=hexc('8fc4e4'), glow=.05)]
    for i in range(8): a = i / 8 * TAU + g.uniform(-.2, .2); d = A(np.sin(a), 0, np.cos(a)); o.append(crystal(d * g.uniform(.10, .20) - A(0, .06, 0), d * g.uniform(.35, .8) + A(0, 1, 0), g.uniform(.36, .68), g.uniform(.050, .085), 6, i + 2, stuff=STONE, col=hexc('8fc4e4') * g.uniform(.8, 1.15), glow=.04))
    return o


def rock(r, seed, col, tris=1500, cracks=0):
    g = np.random.default_rng(seed); c = Clay((-r * 1.5,) * 3, (r * 1.5,) * 3, r / 17); c.ball((0, 0, 0), (r, r * .86, r * .94), 0)
    for i in range(13): n = unit(g.normal(size=3)); d = r * g.uniform(.74, .92); X = np.stack(np.meshgrid(*c.ax, indexing='ij'), -1); c.d = np.maximum(c.d, np.float32(X @ n - d))
    c.bend(lambda p: r * .06 * (fbm(p / r * 2.2 + seed, 1.) - .5)); p = c.part(tris, stuff=BONE, col=col); p.tint(lambda v, q: q * (.62 + .76 * fbm(v / r * 4, 1.))[:, None]); o = [p]
    for i in range(cracks):
        a = unit(g.normal(size=3)); b = unit(a + g.normal(size=3) * .9); t = np.linspace(0, 1, 9)[:, None]; P = unit(a * (1 - t) + b * t + g.normal(size=(9, 3)) * .06); P = c.hit(P * r * 1.45, -P, .001); o.append(tube(P, np.stack([r * .055 * (1 - .75 * t[:, 0]), np.full(9, r * .018)], 1), 6, ref=np.cross(P, b - a), stuff=GLOW, slot=5, glow=1.))
    return o


@called
def da(): return rock(.36, 2, hexc('8a8478'), 1700)
@called
def thien_thach(): return rock(.42, 6, hexc('3a3230'), 1900, 9)


@called
def chuong():
    """The great bell of the tenth stroke."""
    prof = [(0, 1.02), (.06, 1.02), (.13, 1.00), (.21, .94), (.25, .84), (.27, .66), (.31, .44), (.39, .24), (.49, .10), (.52, .03), (.52, .0), (.47, .0), (.43, .08), (.34, .24), (.26, .46), (.22, .70), (.18, .86), (0, .90)]
    o = [lathe(prof[::-1], 48, stuff=METAL, col=GOLD * .9, edge=.1)] + [lathe([(r, y - .014), (r + .018, y), (r, y + .014)], 48, stuff=METAL, col=BRASS, edge=.5) for r, y in ((.268, .72), (.300, .48), (.452, .155))] + [tube([[np.cos(a) * .10, 1.02 + np.sin(a) * .13, 0] for a in np.linspace(0, PI, 12)], .032, 9, stuff=METAL, col=BRASS), ball((0, .06, 0), .075, 14, stuff=METAL, col=IRON), pole(.06, .8, .014, IRON, stuff=METAL)]
    for i in range(10): a = i / 10 * TAU; o.append(light_(rune(0, .15, i, 0).map(frame((np.sin(a), .22, np.cos(a))), (np.sin(a) * .345, .345, np.cos(a) * .345))))
    return o


def bricks(W, H, D, col, seed=1, rows=6, merlons=0, arch=None):
    g = np.random.default_rng(seed); o = []; h = H / rows
    for j in range(rows):
        n = max(int(W / (h * 1.9)), 2); w = W / n
        for i in range(n + (j % 2)):
            x0 = max(-W / 2 + (i - .5 * (j % 2)) * w, -W / 2); x1 = min(-W / 2 + (i + 1 - .5 * (j % 2)) * w, W / 2); x = (x0 + x1) / 2; y = (j + .5) * h
            if arch and abs(x) < arch[0] and y < arch[1]: continue
            o.append(box((x + g.normal() * .003, y, g.normal() * .012), (x1 - x0 - .012, h - .012, D * g.uniform(.92, 1.06)), rot((0, 1, 0), g.normal() * .02), .014, stuff=BONE, col=np.asarray(col) * g.uniform(.72, 1.12)))
    for i in range(merlons): o.append(box((-W / 2 + W * (i + .5) / merlons, H + h * .55, 0), (W / merlons * .58, h * 1.1, D), None, .014, stuff=BONE, col=np.asarray(col) * g.uniform(.8, 1.1)))
    return o


@called
def tuong(): return bricks(1.5, 1.05, .24, hexc('9a9082'), 2, 6, 4) + [light_(rune(.56, .50, 4, .135))]


@called
def cong():
    """A gate with its iron teeth down."""
    o = bricks(2.5, 2.5, .40, hexc('8c8478'), 4, 9, 5, (.80, 1.95)); o += [tube([[np.cos(a) * .82, 1.35 + np.sin(a) * .66, 0] for a in np.linspace(0, PI, 22)], np.tile([.085, .21], (22, 1)), 8, ref=A(0, .01, 1), shape=SQ, stuff=BONE, col=hexc('a39a8a'))]
    for i in range(7): x = -.66 + i * .22; o += [pole(-.02, 1.35 + np.sqrt(max(.66 ** 2 - (x * .8) ** 2, 0)), .022, IRON, stuff=METAL, sides=8).map(None, (x, 0, 0)), spike((x, .05, 0), (0, -1, 0), .13, .030, (0, 0, 1), 0, 8, 5, stuff=METAL, col=IRON)]
    for y in (.35, .80, 1.25, 1.70): w = .78 if y < 1.4 else .62; o.append(tube([[-w, y, 0], [w, y, 0]], .020, 8, stuff=METAL, col=IRON))
    return o + [light_(ball((x, y, .0), .030, 8, stuff=GLOW, glow=1.)) for x in (-.44, 0, .44) for y in (.80, 1.25)]


@called
def long_(): return [plume(.62, .085, hexc('20222c'), hexc('5a66b8'), .10, 3), tube([[0, -.16, 0], [0, .02, 0]], .0052, 6, stuff=BONE, col=hexc('c8c0b0')), light_(tube([[0, .02, .004], [.012, .30, .004], [.05, .56, .004]], .0035, 5, stuff=GLOW, glow=.8))]


@called
def ken():
    """A cocoon of silk with something in it."""
    c = Clay((-.42, -.06, -.42), (.42, 1.06, .42), .014); c.ball((0, .46, 0), (.24, .42, .24), 0); c.ball((0, .20, 0), (.27, .20, .27), .1); p = c.part(1500, stuff=CLOTH, col=hexc('c9ccd6')); o = [p]; g = np.random.default_rng(2)
    for i in range(16): t = np.linspace(0, 1, 34); a = g.uniform(0, TAU) + t * TAU * g.uniform(1.0, 1.8) * (1 if i % 2 else -1); y = np.clip(.08 + .80 * (t if i % 3 else 1 - t) + .05 * np.sin(a * 2), .05, .86); D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); P = c.hit(D * .41 + np.stack([0 * a, y, 0 * a], 1), -D, .004); o.append(tube(P, .0085, 5, stuff=CLOTH, col=hexc('eef0f6') * g.uniform(.8, 1.)))
    for i in range(9): a = i / 9 * TAU; d = A(np.sin(a), 0, np.cos(a)); o.append(tube([d * .20 + A(0, .30, 0), d * .42 + A(0, .10, 0), d * .66], [.014, .007, .004], 5, n=10, stuff=CLOTH, col=hexc('dfe2ea')))
    return o + [light_(ball((s * .06, .55, .222), .020, 8, stuff=GLOW, glow=1.)) for s in (1, -1)]


@called
def so():
    """A skull with fire in its eyes."""
    c = Clay((-.2, -.2, -.2), (.2, .2, .22), .0068); c.ball((0, .045, -.02), (.108, .105, .125), 0); c.block((0, -.045, .062), (.056, .046, .044), .02, .035); c.ball((.078, -.005, .050), (.030, .020, .034), .02, sym=True); c.ball((.045, .022, .100), (.031, .028, .040), .008, '-', sym=True); c.ball((0, -.020, .118), (.013, .021, .028), .006, '-'); c.cone((.100, -.02, .0), (.088, -.065, .03), .018, .012, .015, sym=True)
    p = c.part(2600, stuff=BONE, col=BONEC); o = [p, light_(ball((.045, .022, .084), .017, 10, stuff=GLOW, glow=1.2)), light_(ball((-.045, .022, .084), .017, 10, stuff=GLOW, glow=1.2))]
    for i in range(8): x = -.038 + i * .0109; o.append(spike((x, -.082, .104 - 3.2 * x * x), (0, -1, .05), .026 if i % 7 else .036, .0056, (0, 0, 1), 0, 6, 4, stuff=BONE, col=BONEC))
    j = Clay((-.12, -.22, -.12), (.12, -.04, .16), .006); j.path([A(.082, -.075, -.01), A(.070, -.128, .040), A(.030, -.140, .098), A(-.030, -.140, .098), A(-.070, -.128, .040), A(-.082, -.075, -.01)], np.array([.013, .017, .018, .018, .017, .013]), .005); return o + [j.part(700, stuff=BONE, col=BONEC * .9)]


def jaw(s):
    """Half a mouth of fangs, turned to +z."""
    o = [tube([[np.sin(a) * .42, 0, np.cos(a) * .34] for a in np.linspace(-1.75, 1.75, 26)], np.tile([.052, .036], (26, 1)), 9, stuff=HIDE, col=hexc('5a2a2c'))]
    for i in range(13): a = -1.6 + i * 3.2 / 12; big = 1.5 if i in (4, 8) else 1.; o.append(spike((np.sin(a) * .42, s * .02, np.cos(a) * .34), (np.sin(a) * -.12, s, np.cos(a) * .10), .17 * big * (1 - .25 * abs(a) / 1.6), .034 * big ** .5, (0, 0, -1), .25, 9, 7, stuff=BONE, col=BONEC))
    return o + [light_(tube([[np.sin(a) * .42, s * .034, np.cos(a) * .34 + .030] for a in np.linspace(-1.6, 1.6, 26)], .0075, 5, stuff=GLOW, glow=.9))]


@called
def ham_tren(): return jaw(-1)
@called
def ham_duoi(): return jaw(1)


@called
def ran():
    """The serpent of the lake floor, its tail in its teeth. The ring has a radius of one."""
    a = np.linspace(.20, TAU - .02, 90); t = np.linspace(0, 1, 90); r = .15 * np.sin(PI * np.clip(t * .93 + .07, 0, 1)) ** .45 * (1 - .55 * t) + .004; P = np.stack([np.sin(a), .13 + .05 * np.sin(a * 5), np.cos(a)], 1) * A(1, 1, 1); o = [tube(P, np.stack([r, r * .86], 1), 13, ref=P * [1, 0, 1], stuff=SCALE, col=hexc('3f8a76'))]
    for i in range(3, 84, 3): e = unit(P[i + 1] - P[i - 1]); o.append(spike(P[i] + A(0, r[i] * .72, 0), unit(A(0, 1, 0) - e * .8), .10 * (1 - .6 * t[i]), .020, (0, 1, 0), .2, 6, 5, stuff=BONE, col=hexc('9ad8b8')))
    c = Clay((-.25, -.22, -.30), (.25, .24, .36), .010); c.ball((0, 0, -.05), (.135, .10, .16), 0); c.block((0, -.015, .14), (.075, .050, .12), .035, .06); c.ball((.075, .060, .02), (.040, .032, .06), .03, sym=True); h = [c.part(1500, stuff=SCALE, col=hexc('4c9a84')), light_(ball((.088, .058, .058), .021, 10, stuff=GLOW, glow=1.1)), light_(ball((-.088, .058, .058), .021, 10, stuff=GLOW, glow=1.1))] + [spike((s * .05, -.05, .235), (0, -1, -.15), .085, .013, (0, 0, -1), .3, 7, 6, stuff=BONE, col=BONEC) for s in (1, -1)] + [spike((s * .085, .07, -.10), (s * .5, .6, -1), .22, .024, (0, 1, 0), .3, 8, 7, stuff=BONE, col=hexc('9ad8b8')) for s in (1, -1)]
    return o + [join(h).map(frame((-1, .05, .25)), (.12, .17, 1.0))]


@called
def qua():
    """A crow with its wings out."""
    k = hexc('1d1f28'); tip = hexc('3f4a8c'); c = Clay((-.10, -.10, -.22), (.10, .12, .24), .008); c.cone((0, 0, -.12), (0, .015, .06), .030, .052, .03); c.ball((0, .040, .125), (.036, .036, .042), .03); c.cone((0, .034, .155), (0, .022, .215), .016, .003, .01); o = [c.part(800, stuff=FEATHER, col=k)] + [light_(ball((s * .024, .050, .145), .0075, 8, stuff=GLOW, glow=1.2)) for s in (1, -1)]
    for s in (1, -1):
        o.append(tube([[s * .03, .02, .04], [s * .20, .07, .06], [s * .40, .04, .0]], [.018, .014, .005], 7, n=12, stuff=FEATHER, col=k))
        for i in range(11): u = i / 10; p = A(s * (.05 + .36 * u), .025 + .045 * np.sin(PI * min(u * 1.2, 1)), .045 - .05 * u ** 2); d = unit(A(s * (.15 + 1.2 * u ** 1.6), 0, -1 + .55 * u)); o.append(quill(.17 + .12 * u, .022, k * 1.2, tip).map(frame((0, 1, .02), tuple(d)), p))
    return o + [quill(.17, .024, k * 1.2, tip).map(frame((0, 1, .02), (q * .28, 0, -1)), (0, 0, -.11)) for q in (-1, -.5, 0, .5, 1)]


@called
def thuyen():
    """The ferry of souls: a lamp at the stem and no one at the oar."""
    n, m = 22, 11; t = np.linspace(-1, 1, n); u = np.linspace(-1, 1, m); w = .33 * (1 - np.abs(t) ** 2.6); G = np.zeros((n, m, 3))
    for i in range(n): a = u * PI / 2; G[i] = np.stack([np.sin(a) * (w[i] + .012), .36 + .30 * abs(t[i]) ** 3 - np.cos(a) ** .7 * (.30 - .10 * abs(t[i]) ** 2), np.full(m, t[i] * 1.05)], 1)
    o = [sheet(G, .026, (0, -1, 0), (2.1, .8), stuff=WOOD, col=hexc('4c4438'))] + [tube(np.stack([s * (w + .02), .37 + .30 * np.abs(t) ** 3, t * 1.05], 1), .020, 7, stuff=WOOD, col=hexc('6a5c48')) for s in (1, -1)] + [box((0, .27, z), (.50, .024, .12), None, .006, stuff=WOOD, col=hexc('5c5040')) for z in (-.42, .30)]
    o += [tube([[0, .62, 1.02], [0, .98, 1.12], [0, 1.06, 1.26], [0, 1.00, 1.36]], [.026, .018, .014, .010], 8, n=16, stuff=WOOD, col=hexc('4c4438')), lathe([(0, .92), (.05, .90), (.085, .86)], 6, stuff=METAL, col=IRON, edge=.3).map(None, (0, .05, 1.36)), lathe([(0, .68), (.06, .69), (.075, .72)], 6, stuff=METAL, col=IRON, edge=.3).map(None, (0, .05, 1.36)), light_(ball((0, .84, 1.36), .050, 12, 1.25, stuff=GLOW, glow=1.))]
    return o


@called
def thap_tu():
    """The red cross of the convent."""
    P = [(-.055, 0), (-.045, .74), (-.045, .74), (-.30, .72), (-.33, .69), (-.33, .69), (-.33, .87), (-.33, .87), (-.30, .84), (-.045, .82), (-.045, .82), (-.055, 1.10), (-.08, 1.14), (-.08, 1.14), (0, 1.22), (0, 1.22)]; P = P + [(-x, y) for x, y in P[::-1]]
    return [plate(round_(P, 150), .070, .8, .008, stuff=METAL, col=hexc('8f1a24'), tris=1800, sharp=.03)] + [light_(tube([a, b], np.tile([.008, .004], (2, 1)), 6, ref=A(1, .01, 0), stuff=GLOW, glow=1.)) for z in (.034, -.034) for a, b in (((0, .06, z), (0, 1.12, z)), ((-.28, .78, z), (.28, .78, z)))] + [gem_((0, .78, z * .036), (0, 0, z), .040, (1, 1, 1), .6) for z in (1, -1)]


@called
def sung():
    """The horn of a war bull, a lance of light round it."""
    o = [spine([(0, 0, 0), (.02, .5, .02), (0, 1.05, 0), (-.02, 1.45, 0)], .085, 13, 34, stuff=BONE, col=BONEC)] + [ring_(y, .083 * (1 - y / 1.5) ** .75 + .004, .03, GOLD * .9) for y in (.08, .16, .46)]; t = np.linspace(0, 1, 60); a = t * TAU * 3.2; r = .095 * (1 - t) ** .75 + .006
    return o + [light_(tube(np.stack([np.cos(a) * r + .01, t * 1.36, np.sin(a) * r], 1), .0075, 5, stuff=GLOW, glow=1.))]


@called
def neo():
    """The anchor of a ship that never came home; its crown flies ahead."""
    RS = hexc('6b5a50'); ang = np.linspace(PI, 0, 25); P = np.stack([np.cos(ang) * .36, .73 - .33 * (1 - np.sin(ang)), 0 * ang], 1); w = np.arange(18) / 18 * TAU
    o = [tube([(0, -.30, 0), (0, .10, 0), (0, .66, 0)], [.022, .025, .034], 8, n=12, stuff=METAL, col=RS), tube(P, np.r_[np.linspace(.012, .036, 12), .040, np.linspace(.036, .012, 12)], 8, stuff=METAL, col=RS), tube([(0, -.20, -.26), (0, -.20, 0), (0, -.20, .26)], [.018, .026, .018], 8, n=9, stuff=METAL, col=RS * .9), tube(np.stack([0 * w, -.36 + .055 * np.sin(w), .055 * np.cos(w)], 1), .013, 7, closed=True, stuff=METAL, col=RS)]
    o += [ball((0, -.20, z), .030, 10, stuff=METAL, col=RS) for z in (.27, -.27)] + [slab([(-.085, -.02), (0, .13), (.085, -.02), (.05, -.10), (-.05, -.10)], .022, .008, stuff=METAL, slot=3, col=(.8, .72, .66)).map(rot((0, 0, 1), s * -.50), (s * .335, .43, 0)) for s in (1, -1)]
    return o


@called
def soi():
    """An acorn as large as a head."""
    a = np.linspace(0, 1, 15); g = np.random.default_rng(4); nut = lathe([(0, -.40), (.030, -.37)] + [(.215 * np.sin(PI * (.10 + .52 * t)) ** .8, -.33 + .42 * t) for t in a] + [(0, .10)], 32, stuff=WOOD, col=hexc('a8692c')); nut.tint(lambda v, q: q * (.80 + .35 * fbm(v * A(16, 3, 16), 1.))[:, None])
    o = [nut, lathe([(.0, .04), (.225, .04), (.245, .075), (.235, .13), (.18, .20), (.09, .235), (0, .245)], 32, stuff=WOOD, col=hexc('5a4126')), tube([(0, .22, 0), (.01, .30, 0), (.05, .37, .01)], [.026, .020, .024], 7, n=8, stuff=WOOD, col=hexc('4a3420'))]
    for j, (r, y) in enumerate(((.238, .085), (.226, .130), (.195, .175), (.140, .213))):      # the scales of its cup
        for i in range(26 - 5 * j): w = (i + .5 * (j % 2)) / (26 - 5 * j) * TAU; d = A(np.sin(w), .35 + .3 * j, np.cos(w)); o.append(ball(A(np.sin(w) * r, y, np.cos(w) * r), .025, 6, .75, stuff=WOOD, col=hexc('6b4d2c') * g.uniform(.8, 1.15)))
    return o


def make(name): thing('hq-' + name.strip('_'), [q for q in ALL[name]()], dict(pal={'5': 'ffffff'}))


if __name__ == '__main__':
    names = sys.argv[1:] or list(ALL)
    if len(names) > 2:
        from multiprocessing import Pool
        with Pool(4) as p: p.map(make, names, chunksize=1)
    else: [make(n) for n in names]
