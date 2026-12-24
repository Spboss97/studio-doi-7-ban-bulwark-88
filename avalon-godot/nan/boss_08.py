"""Boss 8, the Crow Knight: he never takes off his helmet, and at night he scrapes one name from every stone.
His cloak is a pair of folded wings whose bends stand above his head, each with six fingers of two joints; three ravens sit on him and do his errands; his gauntlets are talons.
At his belt hang the chisel, the mallet and three chips of stone with a name scraped off each; at his neck, where only he can see it, a small bird carved of wood.
The second body (trum_08_2): what he scraped away comes back. The names burn in his feathers, a second pair of wings, all bone and rags, opens under the first, and the beak stands open."""
from copy import deepcopy as cp
from bosses import *
from beasts import _orb, gorget, horn
from human import Human
from moves import Mover, kf, wave, pulse
from giap import Gauntlet, Plate, round_, ridge, flutes
from boss_10 import around
from vu_bo import Way, danced
from bones import ONLY

NIGHT, BLUE, STEEL_, OLD, AMBER = hexc('141313'), hexc('201f1f'), hexc('3b3f4b'), hexc('8d7a4e'), hexc('ffb23a')
TEAL, PLUM, BONE_, DUST = hexc('1d2422'), hexc('262125'), hexc('a59c88'), hexc('332a23')
NF, NG = 6, 4                   # fingers of a wing, of a lower wing
WR = (.40, 1.86, -.17)          # the bend of the wing
WS = (.46, 1.30, -.30)          # the bend of the lower wing
def mix(a, b, k): k = np.clip(np.asarray(k, float), 0, 1)[..., None]; return np.asarray(a) * (1 - k) + np.asarray(b) * k
def rest(i): return -.17 + .105 * i       # how far a finger points outward while the cloak hangs
def flen(i): return (1.50, 1.62, 1.60, 1.50, 1.34, 1.12)[i]
def rest2(i): return .10 + .26 * i
def flen2(i): return (.98, 1.06, 1.00, .84)[i]


def plume(root, d, up_, L, W, bend=.12, n=7, col=(1, 1, 1), tipcol=(1, 1, 1), blunt=.55, **o):
    """plume of beasts.py with a flatter vane: the light mesh can then leave out its middle line."""
    d = unit(A(*d)); s = unit(np.cross(up_, d)); u = np.cross(d, s); t = np.linspace(0, 1, n); w = W * np.sin(PI * np.clip(t * .90 + .07, 0, 1)) ** blunt * (1 - .75 * smooth(.80, 1., t)); e = A(-1, 0, 1); G = A(*root) + d * (L * t)[:, None, None] + s * (e[None, :] * w[:, None])[..., None] + u * ((-bend * L * t ** 2)[:, None] - np.abs(e)[None, :] * w[:, None] * .09)[..., None]; q = sheet(G, .0012, u, (L, 1), hem=False, stuff=FEATHER, col=np.asarray(col, float)); k = np.tile(np.repeat(t, 3), 2)[:, None]; q.col = q.col * (1 - k) + np.asarray(tipcol) * k; return q


def shine(g): return mix(mix(NIGHT, BLUE, g.uniform(.3, 1.)), (TEAL, PLUM, DUST)[g.integers(3)], g.uniform(.1, .75))      # soot black, and in it a little of the green, the purple and the dust of old plumage
def quill(root, d, up_, L, W, seed=0, **o): g = np.random.default_rng(seed); return plume(root, d, up_, L, W, col=NIGHT * g.uniform(.8, 1.5), tipcol=shine(g), n=o.pop('n', 7), **o)      # a black feather with a blue shine


def pen(root, d, up_, L, W, seed=0, n=11, bend=.03, hot=0., ash=0., names=0):
    """A great feather: narrow before its shaft and broad behind it, split where the wind has torn it. hot: its shaft burns; names: strokes of a scraped name on it."""
    g = np.random.default_rng(seed); d = unit(A(*d)); s = unit(np.cross(up_, d)); u = np.cross(d, s); t = np.linspace(0, 1, n); w = W * np.sin(PI * np.clip(t * .90 + .07, 0, 1)) ** .5 * (1 - .82 * smooth(.80, 1., t)); e = A(-1.12, -.5, 0, .42, .84); wide = np.tile(w[:, None], (1, 5))
    for _ in range(2): i = g.integers(n // 3, n - 1); j = g.random() < .6; wide[i, 0 if j else 4] *= g.uniform(.35, .62); wide[i, 1 if j else 3] *= .92
    at = lambda t_, x, lift: A(*root) + d * L * t_ + s * x + u * (-bend * L * t_ ** 2 - abs(x) * .10 + lift)
    G = A(*root) + d * (L * t)[:, None, None] + s * (e[None, :] * wide)[..., None] + u * ((-bend * L * t ** 2)[:, None] - np.abs(e)[None, :] * w[:, None] * .10)[..., None]; q = sheet(G, .0014, u, (L, 1), hem=False, stuff=FEATHER, col=mix(NIGHT * g.uniform(.8, 1.5), hexc('4a4640'), ash)); k = np.tile(np.repeat(t, 5), 2); q.col = mix(q.col, mix(shine(g), hexc('6a6256'), ash), k * .9)
    if hot:      # the fire has gone along the shaft and eaten at the edge: embers there, and nothing between
        ee = np.tile(np.abs(e), n * 2); near = np.exp(-ee * 2.2); q.col = mix(q.col, hexc('5a2408'), near * (1 - k) * .6 * hot); m_ = len(q.v) - len(ee); ee, kk = np.r_[ee, np.ones(m_)], np.r_[k, np.zeros(m_)] if m_ else k; bite = smooth(.56, .70, fbm(q.v * A(1, 1, 1) + seed * .37, 11.)) * smooth(.45, .95, ee) * smooth(.12, .40, kk); q.col = mix(q.col, hexc('ff6a1c'), bite * .9); q.glow = .30 * bite * hot
    m = 5; r_ = np.linspace(.085, .012, m) * W; ts = np.linspace(0, .93, m); o = [q]
    if n > 7 or hot: o.append(tube(np.array([at(x, 0, .0008) for x in ts]), r_ * (1.25 if hot else 1), 3, stuff=GLOW if hot else BONE, col=mix(AMBER, hexc('ff5a18'), ts.mean()) if hot else hexc('2f2b28') if not ash else BONE_ * .6, glow=.60 * hot))
    if hot: z = o[-1]; f_ = smooth(.30, .62, fbm(z.v + seed * .61, 13.)); z.glow = z.glow * (.06 + 1.1 * f_); z.col = mix(z.col * .35, z.col, f_)      # here it glows, there it is out
    for i in range(names): x0 = .20 + .09 * i + g.uniform(-.01, .01); c = g.uniform(.25, .60) * W; a, b = at(x0, c - .20 * W, .004), at(x0 + g.uniform(-.035, .035), c + .20 * W, .004); o.append(tube(np.array([a, (a + b) / 2 + d * g.uniform(-.02, .02) * L * .5, b]), .05 * W, 3, stuff=GLOW, col=AMBER, glow=1.))
    return join(o)


def sharp(root, d, up_, L, W, n=6, keel=.30, bend=.06, col=STEEL_, seed=0, thick=.004, hem=True):
    """A feather forged of steel: a keel, two bevels and a point."""
    g = np.random.default_rng(seed); d = unit(A(*d)); s = unit(np.cross(up_, d)); u = np.cross(d, s); t = np.linspace(0, 1, n); w = W * np.interp(t, [0, .25, .72, 1], [.62, .95, 1., .10]); e = A(-1, 0, 1)
    G = A(*root) + d * (L * t)[:, None, None] + s * (e[None, :] * w[:, None])[..., None] + u * ((-bend * L * t ** 2)[:, None] - np.abs(e)[None, :] * w[:, None] * keel)[..., None]; q = sheet(G, thick, u, (1, 1), hem=hem, stuff=METAL, col=np.asarray(col) * g.uniform(.75, 1.2)); m = len(q.v); near = np.zeros(m); near[:2 * 3 * n] = np.tile(np.tile([1., .25, 1.], n), 2); near[2 * 3 * n:] = 1; q.edge = near * .32; q.col = mix(q.col, hexc('6a7284'), near * .16); return q


def raven(s, rage=False):
    """A raven, its body along z, about 0 at its feet: body, head, left wing (for the right one mirror it)."""
    b = [_orb((0, .10, 0), .085, 16, (.80, .85, 1.55), stuff=FEATHER, col=NIGHT * 1.2)]
    for r in range(4):      # the breast in rows
        for i in range(7): a = (i - 3 + .5 * (r % 2)) * .36; y = .145 - .030 * r; z = .118 - .012 * r - .035 * abs(a); b.append(quill((np.sin(a) * .066, y, z * np.cos(a) + .004), (np.sin(a) * .25, -1, .10 - .25 * r), (np.sin(a), .1, np.cos(a)), .055, .016, 70 + 7 * r + i, n=4, bend=.1))
    b += [quill((x * .02, .095, -.10), (x * .25, -.12, -1), (0, 1, 0), .22, .026, i, n=6) for i, x in enumerate((-1.4, -.8, -.3, .3, .8, 1.4))] + [quill(A(np.sin(a) * .045, .16 + .03 * np.cos(a), .10 - .03 * j), (np.sin(a) * .5, -.1, -1), (np.sin(a), 1, 0), .09, .022, 9 * j + i, n=4) for j in range(4) for i, a in enumerate(np.linspace(-1.4, 1.4, 5))]
    for e in (1, -1):      # feet that hold on
        b.append(tube([(e * .030, .055, .005), (e * .032, .018, .012), (e * .032, .004, .010)], [.012, .006, .006], 6, n=6, stuff=BONE, col=hexc('2b2a2c')))
        for a in (-.5, 0, .5, PI): b.append(tube([(e * .032, .006, .010), (e * .032 + np.sin(a) * .030, .008, .010 + np.cos(a) * .030), (e * .032 + np.sin(a) * .044, -.010, .010 + np.cos(a) * .044)], [.005, .0045, .001], 5, n=5, stuff=BONE, col=hexc('2b2a2c')))
    hd = [_orb((0, .175, .125), .050, 14, (.88, .92, 1.1), stuff=FEATHER, col=NIGHT * 1.3), horn([(0, .180, .165), (0, .178, .218), (0, .152, .262)], .019, 8, 8, col=hexc('2a2a2e'), slot=0), horn([(0, .164, .160), (0, .158, .205), (0, .150, .238)], .012, 7, 7, col=hexc('232327'), slot=0)] + [_orb((e * .036, .188, .152), .0105 if rage else .0095, 9, (1, 1, 1), stuff=GLOW, col=AMBER, glow=1.) for e in (1, -1)]
    hd += [quill((np.sin(a) * .036, .185 + .034 * np.cos(a), .118 - .016 * j), (np.sin(a) * .4, .10, -1), (np.sin(a), 1, 0), .055, .012, 200 + 9 * j + i, n=4) for j in range(3) for i, a in enumerate(np.linspace(-1.5, 1.5, 6))] + [quill((np.sin(a) * .024, .138, .150 + .010 * np.cos(a)), (np.sin(a) * .3, -.9, -.1), (np.sin(a), 0, 1), .050, .010, 240 + i, n=4) for i, a in enumerate(np.linspace(-1.3, 1.3, 5))]
    w = [quill((.05 + .050 * i, .135, .045 - .010 * i), (.30 + .13 * i, 0, -1 + .12 * i), (0, 1, 0), .20 + .035 * i, .030, 40 + i, n=7) for i in range(9)] + [quill((.05 + .050 * i, .142, .060 - .010 * i), (.3 + .1 * i, 0, -1), (0, 1, 0), .12, .026, 60 + i, n=5) for i in range(8)] + [quill((.05 + .050 * i, .147, .066 - .010 * i), (.3 + .1 * i, 0, -1), (0, 1, 0), .065, .022, 80 + i, n=4) for i in range(8)] + [tube([(.03, .135, .05), (.24, .140, .055), (.44, .135, -.02)], np.array([.018, .015, .008]), 6, n=7, stuff=FEATHER, col=NIGHT)]
    return [join(q).map(None, (0, 0, 0), s) for q in (b, hd, w)]


@boss
def trum_08(): return crow('trum_08')


@boss
def trum_08_2(): return crow('trum_08_2', True)


def crow(name, rage=False):
    h = Human(3.30, wide=1.02, limb=.95, headk=1.20, leg=1.12, arm=1.16, seed=88); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; P = lambda x, y, z: A(x, y, z) * k; U = lambda x, y, z: A(x * k, up(y), z * k); H0, hk = J['head'], h.hk; g = np.random.default_rng(8); z = k * h.limb; HOT = 1. if rage else 0.
    S, E, H_, T, N, F, O = (J[n] for n in ('arm', 'fore', 'hand', 'thigh', 'shin', 'foot', 'toe')); d, d2 = h.d, h.d2; out_ = unit(A(.766, .643, 0)); both = dict(soft=0, mirror=True); G_ = Gauntlet(h, 1.10); G_.fine = .5
    for s_, e in (('L', 1), ('R', -1)):
        m_ = A(e, 1, 1); up_ = 'clavi' + s_
        for i in range(3): sk.add('vai%d%s' % (i + 1, s_), up_, (S + d * .03 * i * k) * m_, (S + d * (.03 * i + .1) * k) * m_, .08); up_ = 'vai%d%s' % (i + 1, s_)
        sk.add('goi' + s_, 'thigh' + s_, N * m_, (N - A(0, .05 * k, 0)) * m_, .05)
    HB = lambda x, y, z_: H0 + A(x, y, z_) * hk; sk.add('mo', 'head', HB(0, .085, .055), HB(0, .050, .20), .03); sk.add('mao', 'head', HB(0, .215, -.01), HB(0, .32, -.16), .03); pad(sk, M)
    def rim_(f, r, sides, n): return join([f.line(*q, r, col=OLD * .75, sides=4, closed=f.loop) for q in ([(np.full(n - 1, 1. * (e == 'U')), np.linspace(-1, 1, n)[:-1]) for e in sides if e in 'uU'] if f.loop else [(np.full(n, 1. * (e == 'U')), np.linspace(-1, 1, n)) if e in 'uU' else (np.linspace(0, 1, n // 2), np.full(n // 2, 1. if e == 'V' else -1.)) for e in sides])])
    plate = lambda f, seed, rim='uUvV', n=70, r=.0042, **o: join([f.steel(col=STEEL_ * o.pop('tone', 1.), seed=seed, wear=1., **o), rim_(f, r * k, rim, int(n * .6))])
    # ---- black mail
    h.trousers(col='1d1f27', low=.12, amp=.5, grow=.004 * k, tris=3000); h.boots(.36, '22242c', straps=0, grow=.006 * k); h.shirt(.012 * k, .96, .004, .90, col='22252e', amp=.6, tris=5000); SH = M.parts[-1]
    SH.col *= (.75 + .5 * (np.sin(SH.v[:, 1] * 150) * np.sin((SH.v[:, 0] + SH.v[:, 2]) * 130) > 0))[:, None]
    # ---- the coat: forged feathers in rows from the neck to the belt, front and back
    c = h.trunk.like(); c.d -= .020 * k; c.ball(U(0, 1.30, .070), A(.150, .150, .080) * k, .06 * k); Rb = around(c, k, up(.90), up(1.475)); at = lambda y, a, l: A(np.sin(a) * (Rb(y, a) + l * k), y, np.cos(a) * (Rb(y, a) + l * k)); q = []
    for r in range(11):
        y = up(1.455 - .0385 * r); num = 30
        for i in range(num):
            a = (i + .5 * (r % 2)) / num * TAU; a = (a + PI) % TAU - PI
            if abs(abs(a) - PI / 2) < .62 and y > up(1.31) or abs(a) < .20: continue
            o, b_ = at(y, a, .006), at(y - .075 * k, a, .022); n_ = unit(A(np.sin(a), .25, np.cos(a))); W_ = TAU * Rb(y, a) / num * .66; q.append(sharp(o, b_ - o, n_, .088 * k, W_, 4, .35, .05, STEEL_ * (.85 + .35 * (r % 2)), 40 * r + i, .0035 * k, hem=False))
    p = join(q); pad(sk, M); M.add(follow(p, SH, len(q[0].v)), w=p.w)
    def keel(u, v): y = up(1.075) + (up(1.462) - up(1.075)) * u; wd = .13 + .20 * smooth(0, .75, u) - .10 * smooth(.80, 1., u); a = v * wd; R = Rb(y, a) + .020 * k + .030 * k * ridge(v, .34) * smooth(-.1, .5, u) * smooth(1.12, .7, u) + .0035 * k * flutes(u * 9 - np.abs(v) * 2.2); return np.stack([np.sin(a) * R, y, np.cos(a) * R], -1)
    if not rage: f = Plate(keel, 46, 41, cen=U(0, 1.27, 0), thick=.006 * k); M.add(join([plate(f, 1., n=130, r=.0055), f.line(np.linspace(.04, .96, 40), 0 * np.linspace(0, 1, 40), .0040 * k, col=OLD), f.rivets(np.tile(np.linspace(.12, .90, 6), 2), np.repeat([-.80, .80], 6), .0050 * k, col=OLD)]), 'chest', soft=0)
    else:      # the breastbone has parted; behind it burns what he knows
        for e in (1, -1): half_ = lambda u, v, e=e: keel(u, e * (.30 + .85 * (v + 1) / 2 + .10 * np.sin(u * 23 + e) * (v < -.9))) + np.stack([0 * u + e * .010 * k, 0 * u, 0 * u + .012 * k], -1); f = Plate(half_, 46, 18, cen=U(0, 1.27, 0), thick=.007 * k); M.add(join([plate(f, 1., n=90, r=.0050), f.rivets(np.linspace(.12, .90, 6), 0 * np.arange(6) + .5, .0050 * k, col=OLD)]), 'chest', soft=0)
        f = Plate(lambda u, v: keel(u * .92 + .04, v * .42) * [1, 1, .985] - A(0, 0, .012 * k), 40, 9, cen=U(0, 1.27, 0), thick=.003 * k); p = f.steel(col=hexc('ff7a20'), stuff=GLOW, wear=0, soot=0); x = np.abs(p.v[:, 0]) / k; c_ = cracks(p.v, 9., .10, 4.); n_ = fbm(p.v, 16.); p.col = mix(hexc('2a0d06'), mix(hexc('c23a0a'), hexc('ffb040'), c_), np.clip(c_ + smooth(.42, .62, n_) * .8, 0, 1) * smooth(.075, .020, x)); p.glow[:] = (.10 + .75 * c_ + .35 * smooth(.45, .65, n_)) * smooth(.07, .015, x) + .02; M.add(p, 'chest', soft=0)
        for i in range(6):
            for e in (1, -1): y = up(1.15 + .05 * i); a0 = .03; M.add(tube(np.array([at(y + .012 * k * np.sin(t_ * 3), e * (a0 + t_ * .17), .030 + .012 * np.sin(PI * t_)) for t_ in np.linspace(0, 1, 7)]), .0085 * k, 6, stuff=BONE, col=BONE_ * .50), 'chest', soft=0)      # ribs of a bird across the gap
    gorget(h, 0, STEEL_ * .9)
    # ---- the belt, and what hangs from it
    _, pb, nb = h.band(h.trunk, up(1.045), .042 * k, .012 * k, '2a211b', ['hips', 'spine'], lift=.040 * k); h.buckle(pb[0], nb[0], .036 * k, OLD, 'hips'); M.add(join([_orb(pb[i] + nb[i] * .011 * k, .0062 * k, 7, (1, 1, 1), stuff=METAL, col=OLD) for i in range(2, len(pb) - 1, 2)]), ['hips', 'spine'])
    # ---- skirts: torn cloth, long black feathers over it, forged ones over the thighs
    h.skirt(up(1.03), .34, .12 * k, 9, .02 * k, 'ffffff', grow=.020 * k, rows=22, cols=84, thick=.010, a0=.30, a1=TAU - .30, edgefn=lambda Q: .10 * k * np.sin(Q * 9) + .06 * k * np.sin(Q * 23) + .03 * k * np.sin(Q * 61)); q = M.parts[-1]; q.col = hexc('27211d') * (.5 + 1. * fbm(q.v, 4.)[:, None])
    ring0, _ = h.ring(h.trunk, up(1.03), 96, lift=.034 * k); an_ = np.arctan2(ring0[:, 0], ring0[:, 2]) % TAU; o_ = np.argsort(an_); hip = lambda a, l: A(np.sin(a), 0, np.cos(a)) * (np.interp(a % TAU, an_[o_], np.hypot(ring0[o_, 0], ring0[o_, 2]), period=TAU) + l * k)
    q = []
    for lay, (num, L_, lift, y) in enumerate(((30, .56, .012, 1.00), (28, .40, .024, 1.012), (26, .24, .036, 1.022))):
        for i in range(num): a = .46 + (i + .5 * (lay % 2)) / num * (TAU - .92); q.append(pen(hip(a, lift) + A(0, up(y), 0), (np.sin(a) * .20, -1, np.cos(a) * .20), (np.sin(a), 0, np.cos(a)), L_ * k * g.uniform(.88, 1.1), .040 * k, 700 + 40 * lay + i, n=9 if lay < 2 else 7, bend=-.04))
    p = join(q); h.hang(p, np.clip((up(1.03) - p.v[:, 1]) / (.60 * k), 0, 1), 1., up(1.03)); q = []
    for s_ in (1, -1):
        for r in range(4):
            for i in range(4): a = s_ * (.42 + .24 * i + .12 * (r % 2)); o = hip(a, .046 + .004 * (3 - r)) + A(0, up(1.018) - .078 * k * r, 0); q.append(sharp(o, (np.sin(a) * .16, -1, np.cos(a) * .16), (np.sin(a), .1, np.cos(a)), .125 * k, .036 * k, 6, .35, .03, STEEL_ * (.85 + .2 * (r % 2)), 900 + 10 * r + i, .004 * k))
    p = join(q); h.hang(p, np.clip((up(1.03) - p.v[:, 1]) / (.60 * k), 0, 1), 1., up(1.03))
    h.skirt(up(1.03), .50, .10 * k, 4, .012 * k, 'ffffff', grow=.030 * k, rows=20, cols=26, thick=.010, a0=-.40, a1=.40, edgefn=lambda Q: -.10 * k * np.cos(Q * 3.6) + .035 * k * np.sin(Q * 31)); q = M.parts[-1]; q.col = hexc('1c1e28') * (.6 + .8 * fbm(q.v, 5.)[:, None]); q.col = mix(q.col, OLD * .55, smooth(.034, .030, np.abs(np.abs(q.v[:, 0]) / k - .070 - .05 * (up(1.03) - q.v[:, 1]) / k * .5) * 8))
    # ---- the helmet: a raven's skull of steel with a beak that opens, two amber lights, feathers forged over the crown
    he = Clay((-.16, -.12, -.20), (.16, .30, .42), .0042); he.cone((0, .000, .004), (0, .145, -.004), .100, .100, 0, flat=(.95, 1, 1.14)); he.ball((0, .145, -.004), (.096, .085, .116), .015); he.path([(0, .128, .07), (0, .104, .175), (0, .064, .265), (0, -.004, .328)], [.064, .046, .029, .006], .03, flat=(.72, 1, 1)); he.path([(.026, .168, .096), (.074, .156, .060), (.103, .128, -.01), (.098, .100, -.06)], [.012, .016, .012, .006], .010, sym=True); he.ball((.050, .124, .104), (.030, .017, .030), .006, '-', sym=True)
    he.d = np.maximum(he.d, np.float32(-.050 - he.grid()[1])); X_, Y_, Z_ = he.grid(); lip = lambda q: .078 - .62 * np.maximum(q - .10, 0) * .62; he.d = np.maximum(he.d, np.float32(np.minimum(lip(Z_) - Y_, Z_ - .072)))      # the lower beak is a piece of its own
    he.bend(lambda p: -.005 * np.exp(-((p[:, 1] - lip(p[:, 2]) - .016) / .0035) ** 2) * (p[:, 2] > .08)); he.bend(lambda p: -.0035 * (np.abs(np.sin((p[:, 1] - .3 * p[:, 2]) * 170)) > .93) * (p[:, 2] < .02) * (p[:, 1] < .10)); [he.ball((e * .018, .098, .215), (.0045, .005, .014), .002, '-') for e in (1, -1)]
    q = he.part(15000, stuff=METAL); q.col = STEEL_ * 1.05 * (.55 + .8 * fbm(q.v, 9.)[:, None]); q.col = mix(q.col, OLD * .9, smooth(.20, .30, q.v[:, 2]) * .8); it = [q] + [_orb((e * .050, .124, .098), .0135 if rage else .0125, 12, (1.5, .8, .8), stuff=GLOW, col=AMBER, glow=1.) for e in (1, -1)]
    a = np.arange(20) / 20 * TAU; it += [tube(np.stack([e * (.062 + .0215 * np.cos(a) * .75), .124 + .0150 * np.sin(a), .112 - .010 * np.cos(a)], 1), .0026, 5, closed=True, stuff=METAL, col=OLD) for e in (1, -1)]
    for r in range(5):      # the crown
        for i in range(11 - r % 2):
            w = (i - (10 - r % 2) / 2) * .27; e_ = .62 + .46 * r; D = A(np.sin(w) * .95, np.cos(w) * np.sin(e_) * .9 + .12, np.cos(e_) * .8 + .1 * np.cos(w)); D = unit(D); o = he.hit((A(0, .125, .0) + D * .30)[None], -D[None], .001, .30)[0]
            if o[2] > .085 or o[1] < .150 and o[2] > .03: continue      # the brow and the eyes stay free
            n_ = he.slope(o[None])[0]; dr = A(np.sin(w) * .25, -.10 - .10 * r, -1); dr = unit(dr - n_ * (dr @ n_)); it.append(sharp(o + n_ * .002, dr + n_ * .12, n_, .062, .0150, 5, .35, .08, STEEL_ * 1.05, 1000 + 12 * r + i, .0028))
    it += [_orb(he.onto(A(e * .06, lip(z_) + .030, z_)[None], .001)[0], .0036, 6, (1, 1, 1), stuff=METAL, col=OLD) for z_ in (.10, .13, .16, .19, .22) for e in (1, -1)]
    if rage: it.append(join([tube(he.onto(np.array(l_, float), .0008), .0024, 4, n=14, stuff=GLOW, col=AMBER, glow=1.) for l_ in ([(.02, .22, .06), (.05, .19, .07), (.045, .165, .10), (.07, .15, .10)], [(.045, .165, .10), (.02, .15, .14), (.035, .12, .17), (.03, .10, .22)], [(-.07, .14, .09), (-.09, .10, .05), (-.08, .05, .06), (-.09, .01, .03)], [(.05, .19, .07), (.09, .17, .02), (.10, .12, -.03)])]))
    h.onhead(join(it)); c = Clay((-.09, -.10, -.02), (.09, .11, .34), .0040); c.path([(0, .040, .060), (0, .030, .160), (0, .000, .235), (0, -.040, .288)], [.052, .036, .022, .005], .02, flat=(.80, .85, 1)); X_, Y_, Z_ = c.grid(); c.d = np.maximum(c.d, np.float32(Y_ - lip(Z_) + .003)); c.d = np.maximum(c.d, np.float32(.050 - Z_)); q = c.part(3200, stuff=METAL); q.col = STEEL_ * .95 * (.55 + .8 * fbm(q.v, 9.)[:, None]); q.col = mix(q.col, OLD * .8, smooth(.18, .28, q.v[:, 2]) * .8); it = [q]
    tg = [(0, .055, .07), (0, .052, .14), (0, .030, .20)]; it.append(tube(np.array(tg), [.018, .014, .004], 7, n=9, stuff=GLOW if rage else CLOTH, col=hexc('ff8a28') if rage else hexc('120d10'), glow=.9 * HOT)); h.onhead(join(it), 'mo'); it = []
    for i in range(11): e = (i - 5) / 5; it.append(pen((e * .050, .226 - .022 * e * e, .02 - .02 * abs(e)), (e * .34, .52 + .25 * HOT, -.85), (0, 1, .4), (.33 - .09 * abs(e)) * (1.18 if rage else 1), .022, 100 + i, n=10, hot=HOT * .8))
    for i in range(7): e = (i - 3) / 3; it.append(sharp((e * .056, .222 - .020 * e * e, .045 - .02 * abs(e)), (e * .40, .60 + .35 * HOT, -.55), (0, 1, .4), (.17 - .05 * abs(e)) * (1.7 if rage else 1), .013, 7, .4, .10, STEEL_ * 1.3, 130 + i, .003))
    h.onhead(join(it), 'mao')
    # ---- a ruff of feathers round the neck; under it the little wooden bird
    rf = []
    for lay in range(4):
        for i in range(26): a_ = (i + .5 * lay) / 26 * TAU; o = U(np.sin(a_) * (.085 + .026 * lay), 1.482 - .018 * lay - .020 * np.cos(a_), -.018 + np.cos(a_) * (.080 + .022 * lay)); rf.append(pen(o, (np.sin(a_), .42 - .36 * lay - (.20 + .10 * lay) * np.cos(a_) - 1.15 * max(np.cos(a_), 0) ** 1.2, np.cos(a_) * .9), (0, 1, 0), (.20 + .025 * lay) * k * g.uniform(.85, 1.12) * (1 - .34 * max(np.cos(a_), 0) ** 3), .024 * k, 200 + 30 * lay + i, n=7, bend=.12, hot=HOT * .55 * (i % 3 == 0)))
    M.add(join(rf), 'chest', soft=0); wd = hexc('9a6b3c'); hung(sk, M, 'chim_', 'chest', U(.0, 1.33, .185), .10 * k, join([_orb((0, -.02 * k, .004), .022 * k, 12, (.8, .8, 1.5), stuff=WOOD, col=wd), _orb((0, -.004 * k, .030 * k), .013 * k, 10, (1, 1, 1), stuff=WOOD, col=wd), horn([(0, -.004 * k, .038 * k), (0, -.008 * k, .056 * k)], .005 * k, 5, 5, col=wd, slot=0, stuff=WOOD), sheet(np.array([[[x * k, (-.012 + .02 * abs(x) / .04) * k, z_ * k] for x in (-.045, 0, .045)] for z_ in (-.03, .012)]), .004, (0, 1, 0), stuff=WOOD, col=wd * 1.1)]), chain=(cord(U(.0, 1.33, .185), U(0, 1.33, .185) - P(0, .10, 0), .004 * k, '6e5a3c'), np.linspace(0, 1, 8)))
    # ---- the chisel, the mallet, and the chips of three stones: a name on each, and the scrape across it
    hung(sk, M, 'duc_', 'hips', hip(-1.15, .062) + A(0, up(1.03), 0), .10 * k, join([tube([[0, .06 * k, 0], [0, -.05 * k, 0]], .014 * k, 8, n=5, stuff=WOOD, col=hexc('5a4028')), tube(ringof(.0155 * k, 10) - A(0, .046 * k, 0), .003 * k, 5, closed=True, stuff=METAL, col=OLD), box((0, -.13 * k, 0), (.024 * k, .17 * k, .010 * k), None, .003, stuff=METAL, col=hexc('a9adb5'))]))
    hung(sk, M, 'vo_', 'hips', hip(-1.55, .066) + A(0, up(1.03), 0), .10 * k, join([tube([[0, .05 * k, 0], [0, -.17 * k, 0]], .010 * k, 7, n=6, stuff=WOOD, col=hexc('5a4028')), lathe([(0, -.225 * k), (.030 * k, -.225 * k), (.036 * k, -.215 * k), (.036 * k, -.165 * k), (.030 * k, -.155 * k), (0, -.155 * k)], 12, stuff=WOOD, col=hexc('6b4b2c'))]))
    for i, (a, L_) in enumerate(((1.02, .15), (1.36, .20), (1.70, .16))):
        w = np.array([(-.052, .055), (.030, .064), (.056, .020), (.044, -.050), (-.010, -.066), (-.055, -.030)]) * (1 + .12 * g.uniform(-1, 1, (6, 1))) * k; s0 = slab(w, .018 * k, .003 * k, stuff=STONE, col=hexc(('7d7a72', '8b8377', '6f7075')[i])); it = [s0.map(None, A(0, -L_ * k, 0))]
        for r in range(3):
            for j in range(4): x = -.030 + .018 * j + g.uniform(-.003, .003); y = .030 - .026 * r; it.append(tube(np.array([(x, y + .008, .0095), (x + g.uniform(-.005, .008), y - .008, .0095)]) * k - A(0, L_ * k, 0), .0016 * k, 3, stuff=GLOW if rage else STONE, col=AMBER if rage else hexc('3a3834'), glow=HOT))
        for j in range(4): it.append(tube(np.array([(-.044, -.022 + .014 * j, .0098), (.040, .010 + .012 * j, .0098)]) * k - A(0, L_ * k, 0), .0022 * k, 3, stuff=STONE, col=hexc('c9c4b6')))
        hung(sk, M, 'bia%d_' % i, 'hips', hip(a, .066) + A(0, up(1.03), 0), L_ * k, join(it), chain=(cord(hip(a, .066) + A(0, up(1.03), 0), hip(a, .066) + A(0, up(1.03) - (L_ - .055) * k, 0), .004 * k, '4a3a2a'), np.linspace(0, 1, 8)))
    # ---- shoulders: three plates each, a fan of forged feathers on every one
    for i, (t0, t1, sh, q_) in enumerate(((118, 26, 0, 1.), (46, 2, .036, .95), (26, -16, .075, .90))):
        o = S + d * sh * k + P(.002, .002, -.004)
        def shell_(u, v, t0=t0, t1=t1, o=o, q_=q_): f_ = v * 1.20; c_ = np.cos(f_) ** .72; t = np.radians(t0 + (t1 - 8 * ridge(v, .22) - t0) * u); g_ = (1 + .06 * ridge(v, .10) * smooth(0, .5, u) + .03 * flutes(v * 5) * smooth(.10, .55, u)) * q_; return o + np.stack([np.cos(t) * c_ * .128 * g_, np.sin(t) * c_ * .112 * g_, np.sin(f_) * .128 * g_], -1) * k
        f = Plate(shell_, 13 if i == 0 else 7, 29, cen=o - P(.03, .06, 0), thick=.006 * k); q = [plate(f, 20. + i, n=70, r=.0046)]
        for r in range(3 if i == 0 else 1):
            m = 9 - r % 2; vv = np.linspace(-.84, .84, m) * (1 if r % 2 == 0 else .92); uu = np.full(m, (.80 - .27 * r) if i == 0 else .62); o_p = f.at(uu, vv, .003 * k); n_p = f.nor(uu, vv); dn = f.at(np.minimum(uu + .15, 1.), vv) - f.at(uu, vv)
            q += [sharp(o_p[j], unit(dn[j]) + n_p[j] * .16, n_p[j], (.105 + .025 * (i == 2)) * k, .023 * k, 6, .38, .06, STEEL_ * .95, 1100 + 100 * i + 10 * r + j, .004 * k) for j in range(m)]
        M.add(join(q), 'vai%dL' % (i + 1), **both)
    # ---- arms: hoops, an elbow with a spur, a bracer whose outer edge is a row of blades
    for i in range(3): t0, t1 = .34 + .19 * i, .56 + .19 * i; L_ = np.linalg.norm(E - S); f = round_(S + d * t0 * L_, S + d * t1 * L_, out_, lambda u, w, i=i: (.0610 - .0022 * i + .0045 * u) * z + .004 * k * ridge(w, .16), np.pi, 4, 31, thick=.005 * k); M.add(plate(f, 30. + i, 'U', 60, .0040), 'armL', **both)
    el = unit(A(0, 0, -1) + out_ * .3); M.add(join([_orb(E + el * .012 * k, .062 * z, 16, (1, 1, 1), stuff=METAL, col=STEEL_ * 1.1, edge=.2)] + [horn([E + el * .05 * k + d * .02 * j * k, E + el * (.115 - .02 * j) * k + d * (.02 * j - .02) * k, E + el * (.19 - .05 * j) * k - d * (.06) * k], .019 * k, 12, 8, col=STEEL_ * 1.5, slot=0, stuff=METAL) for j in (0, 1)]), 'foreL', **both)
    LF = np.linalg.norm(H_ - E); q = []
    for i in range(3): t0, t1 = .16 + .24 * i, .44 + .22 * i; f = round_(E + d2 * t0 * LF, E + d2 * t1 * LF, out_, lambda u, w, i=i: (.0560 - .0040 * i + .0050 * (1 - u)) * z + .005 * k * ridge(w, .20) + .0022 * k * flutes(w / TAU * 10), np.pi, 5, 41, thick=.005 * k); q.append(plate(f, 40. + i, 'uU', 75, .0038))
    fin = unit(out_ + A(0, 0, -.9)); fin = unit(fin - d2 * (fin @ d2)); q += [sharp(E + d2 * (.20 + .145 * i) * LF + fin * .050 * z, fin * .62 - d2 * .80, np.cross(fin, d2), (.165 - .014 * i) * k, .021 * k, 7, .30, .10, STEEL_ * .62, 1500 + i, .004 * k) for i in range(5)]; M.add(join(q), 'foreL', **both)
    # ---- the hands: steel fingers with bones of their own, a hooked blade on each
    n0 = len(M.parts); G_.build(M, 5.)
    for q in M.parts[n0:]:
        c_ = q.col; gold = (c_[:, 0] > c_[:, 2] * 1.6) & (q.stuff == METAL); q.col = np.where(gold[:, None], OLD * .8 * (c_.max(1) / .82)[:, None], c_ * np.where((q.stuff == METAL)[:, None], [1.25, 1.42, 1.5], 1.)); q.col[q.stuff == GLOW] = AMBER * (1. if rage else .35); q.glow[q.stuff == GLOW] *= .9 if rage else .12
    for i, (n_, K_, L_) in enumerate(zip(G_.NAMES, G_.KN, G_.LEN)): q = K_ + A(L_.sum() - .010, 0, 0); TL = (.150, .170, .160, .128)[i]; M.add(horn([G_.P(q), G_.P(q + A(TL * .48, .012, 0)), G_.P(q + A(TL * .93, -.042, 0))], .0125 * k, 14, 9, col=hexc('b9bdc8'), slot=0, stuff=METAL), n_ + '3L', **both)
    q = G_.THr[3]; a = unit(G_.THr[3] - G_.THr[2]); M.add(horn([G_.P(q - a * .010), G_.P(q + a * .055 + A(0, .006, 0)), G_.P(q + a * .100 + A(.01, -.028, 0))], .0135 * k, 12, 9, col=hexc('b9bdc8'), slot=0, stuff=METAL), 'cai3L', **both)
    # ---- legs, and feet like a bird's
    for i in range(2): f = round_(T * (.80 - .30 * i) + N * (.20 + .30 * i), T * (.42 - .30 * i) + N * (.58 + .30 * i), (.35, 0, 1), lambda u, w, i=i: (.088 - .008 * i - .010 * u) * z + .006 * k * ridge(w, .16) + .002 * k * flutes(w / 1.9 * 4), 1.75, 8, 25, thick=.005 * k); M.add(plate(f, 50. + i, n=60, r=.0040), 'thighL', **both)
    q = [_orb(N + P(0, 0, .014), .070 * z, 18, (1, 1.05, 1), stuff=METAL, col=STEEL_ * 1.15, edge=.2), horn([N + P(0, .010, .070), N + P(0, .030, .125), N + P(0, .085, .165)], .018 * k, 12, 8, col=STEEL_ * 1.5, slot=0, stuff=METAL)] + [sharp(N + P(e * .025, .045, .070), (e * .55, -.25, -.45), (e * .4, .2, 1), .11 * k, .020 * k, 6, .35, .05, STEEL_ * 1.2, 1600 + e, .004 * k) for e in (-1, 1)]; M.add(join(q), 'goiL', **both)
    f = round_(N + (F - N) * .10, N + (F - N) * .93, (0, 0, 1), lambda u, w: (.066 - .010 * u + .006 * np.sin(PI * u)) * z + .010 * k * ridge(w, .14) + .0022 * k * flutes(u * 8 - np.abs(w) * .9), 2.3, 18, 27, thick=.005 * k); M.add(plate(f, 55., n=80, r=.0044), 'shinL', **both); M.add(join([sharp(N + (F - N) * (.30 + .14 * i) + P(e * .010, 0, -.058), (e * .35, .75, -.75), (e, 0, .2), (.12 - .012 * i) * k, .018 * k, 6, .3, .1, STEEL_ * 1.3, 1620 + i, .004 * k) for i in range(4) for e in (1, -1)]), 'shinL', **both)
    fx = F[0] + .005 * k
    for i, (z0, z1, b_) in enumerate(((-.045, .020, 'footL'), (.008, .058, 'footL'), (.046, .096, 'footL'), (.084, .150, 'toeL'))): r0 = (.074, .062, .053, .047)[i]; f = round_((fx, .022 * k, z0 * k), (fx, .020 * k, z1 * k), (0, 1, 0), lambda u, w, r0=r0: (r0 - .010 * u) * k * (1 - .10 * np.sin(w) ** 2) + .005 * k * ridge(w, .18), 1.42, 5, 19, thick=.004 * k); M.add(plate(f, 60. + i, n=44, r=.0034), b_, **both)
    M.add(join([horn([(fx + x * .30 * k, .026 * k, .128 * k), (fx + x * .75 * k, .046 * k, .200 * k), (fx + x * k, .003 * k, .262 * k - abs(x) * .3 * k)], .0165 * k, 13, 8, col=hexc('b9bdc8'), slot=0, stuff=METAL) for x in (-.062, .0, .062)]), 'toeL', **both); M.add(horn([(fx, .040 * k, -.075 * k), (fx, .050 * k, -.125 * k), (fx, .006 * k, -.170 * k)], .014 * k, 11, 8, col=hexc('b9bdc8'), slot=0, stuff=METAL), 'footL', **both)
    # ---- the cloak: two wings; every finger has two joints
    W0, W1 = U(.12, 1.40, -.13), A(*WR) * k; V0, V1 = U(.10, 1.20, -.13), A(WS[0] * k, up(WS[1]), WS[2] * k); fd = lambda a_: unit(A(np.sin(a_), -np.cos(a_), -.10)); fd2 = lambda a_: unit(A(np.sin(a_), -np.cos(a_), -.22))
    for s_, e in (('L', 1), ('R', -1)):
        m_ = A(e, 1, 1); sk.add('canh' + s_, 'chest', W0 * m_, W1 * m_, .06)
        for i in range(NF): dr = fd(rest(i)) * flen(i) * k; sk.add('long%d%s' % (i, s_), 'canh' + s_, W1 * m_, (W1 + dr * .46) * m_, .05); sk.add('ngon%d%s' % (i, s_), 'long%d%s' % (i, s_), (W1 + dr * .46) * m_, (W1 + dr) * m_, .05)
        if rage:
            sk.add('canhd' + s_, 'chest', V0 * m_, V1 * m_, .05)
            for i in range(NG): dr = fd2(rest2(i)) * flen2(i) * k; sk.add('longd%d%s' % (i, s_), 'canhd' + s_, V1 * m_, (V1 + dr * .5) * m_, .04); sk.add('ngond%d%s' % (i, s_), 'longd%d%s' % (i, s_), (V1 + dr * .5) * m_, (V1 + dr) * m_, .04)
    pad(sk, M); ax = W1 - W0; arm = [tube(curve([W0, W0 * .5 + W1 * .5 + P(.05, -.02, -.02), W1], 14), np.linspace(.050, .036, 14) * k, 10, stuff=FEATHER, col=NIGHT), horn([W1 - P(.02, .02, 0), W1 + P(.03, .09, .02), W1 + P(.10, .15, .08)], .028 * k, 14, 10, col=hexc('8f929c'), slot=0, stuff=METAL)]
    for r, (num, L_, wd_, zz) in enumerate(((15, .46, .054, -.030), (15, .40, .054, .030), (14, .26, .044, .046), (14, .26, .044, -.046), (13, .15, .034, .056))):
        for i in range(num): t = (i + .5 + .25 * (r % 2)) / num; o = W0 + ax * t + P(.05 * 4 * t * (1 - t) * .5, -.01, zz); arm.append(pen(o, (.10 + .25 * t, -1, -.12 + (.06 if zz > 0 else -.10)), (0, 0, 1 if zz > 0 else -1), (L_ + .20 * t * (r < 2)) * k, wd_ * k, 300 + 20 * r + i, n=(7 if rage else 8) if r < 2 else 6, hot=HOT * .6 * (r == 2 and i % 2 == 0)))
    ff = unit(np.cross(ax, A(0, 0, 1))); arm += [sharp(W0 + ax * (.16 + .115 * i) + P(0, 0, .058) - ff * .012 * k, ax / np.linalg.norm(ax) + A(0, -.10, .02), (0, 0, 1), .125 * k, .040 * k, 6, .40, .05, STEEL_ * .80, 1700 + i, .005 * k) for i in range(8)]; M.add(join(arm), 'canhL', **both)
    for i in range(NF):
        a_ = rest(i); q = []; dz = -.014 * i * k; Lk = flen(i) * k
        for j, (da, fl, wd_, back) in enumerate((max(da, (-.05, -.12, -.17)[min(i, 2)]), *q_) for da, *q_ in ((-.17, .97, .066, 0), (-.06, 1., .068, -.010), (.05, 1., .068, .006), (.16, .96, .066, -.016), (-.11, .70, .074, .018), (.10, .68, .074, .024), (-.05, .46, .070, .032), (.08, .32, .066, .040), (-.08, .70, .074, -.028), (.10, .66, .074, -.034), (.0, .42, .078, -.042))): q.append(pen(W1 + A(0, 0, dz + back * k), fd(a_ + da), (0, 0, 1 if back >= 0 else -1), Lk * fl * g.uniform(.96, 1.03), wd_ * k, 400 + 11 * i + j, n=(14 if rage else 11) if fl > .6 else 10 if rage else 8, hot=HOT * (j in (1, 2, 4, 8))))
        q.append(tube([W1 + A(0, 0, dz), W1 + fd(a_) * .55 * Lk + A(0, 0, dz)], np.array([.022, .008]) * k, 6, n=8, stuff=BONE, col=hexc('2a2c34'))); p = join(q); x = smooth(.34, .60, ((p.v - W1) @ fd(a_)) / Lk); w = np.zeros((len(p.v), len(sk.names))); w[:, sk.i('long%dL' % i)] = 1 - x; w[:, sk.i('ngon%dL' % i)] = x; M.add(p, None, w=w, mirror=True)
    if rage:      # the lower pair: bone and rags
        q = [tube(curve([V0, V0 * .5 + V1 * .5 + P(.03, .05, -.02), V1], 12), np.linspace(.026, .020, 12) * k, 8, stuff=BONE, col=BONE_ * .62), _orb(V1, .030 * k, 10, (1, 1, 1), stuff=BONE, col=BONE_ * .62), horn([V1, V1 + P(.05, .06, .0), V1 + P(.12, .075, .04)], .018 * k, 10, 8, col=BONE_, slot=0, stuff=BONE)] + [pen(V0 + (V1 - V0) * t + P(0, -.01, .01 * (-1) ** i), (.25, -1, -.25), (0, 0, 1), (.26 + .1 * t) * k, .036 * k, 600 + i, n=7, ash=.8) for i, t in enumerate(np.linspace(.15, .95, 8))]; M.add(join(q), 'canhdL', **both)
        for i in range(NG):
            a_ = rest2(i); Lk = flen2(i) * k; q = []; r_ = np.array([.022, .012, .018, .009, .002]) * k; q.append(tube(np.array([V1 + fd2(a_) * Lk * t + P(0, 0, .02 * np.sin(PI * t)) for t in (0, .25, .5, .75, 1.)]), r_, 7, n=12, stuff=BONE, col=BONE_ * .62)); q.append(_orb(V1 + fd2(a_) * Lk * .5 + P(0, 0, .02), .025 * k, 10, (1, 1, 1), stuff=BONE, col=BONE_ * .62))
            for j in range(10): t = .06 + .090 * j; q.append(pen(V1 + fd2(a_) * Lk * t + P(0, 0, -.004), fd2(a_ - (.34 - .20 * t) + .05 * g.uniform(-1, 1)), (0, 0, 1), (.50 - .10 * t) * k * g.uniform(.55, 1.15), .020 * k, 640 + 12 * i + j, n=7, ash=.40 + .25 * (j % 2), hot=.9 * (j % 4 == 1), bend=.10))      # all on the one side, as in a wing that has lost its flesh
            for j in range(5): t = .16 + .17 * j; r0 = V1 + fd2(a_) * Lk * t; d_ = unit(fd2(a_) * .25 + A(.12 * g.uniform(-1, 1), -1, -.15)); L_ = g.uniform(.12, .30) * k; q.append(tube([r0, r0 + d_ * L_ * .5 + P(.012 * g.uniform(-1, 1), 0, 0), r0 + d_ * L_], np.array([.011, .008, .001]) * k, 4, n=7, stuff=CLOTH, col=hexc('2a2422')))      # rags
            p = join(q); x = smooth(.42, .58, ((p.v - V1) @ fd2(a_)) / Lk); w = np.zeros((len(p.v), len(sk.names))); w[:, sk.i('longd%dL' % i)] = 1 - x; w[:, sk.i('ngond%dL' % i)] = x; M.add(p, None, w=w, mirror=True)
    # ---- the tail: seven long feathers under the wings
    o = A(0, up(1.02), 0) + hip(PI, .03); ch = sk.chain('duoi', 'hips', [o, o + P(0, -.34, -.16), o + P(0, -.70, -.26)], .04, kind='cape', stiff=3.0, drag=.5, grav=.4); pad(sk, M); q = [pen(o + P(.030 * (i - 3), 0, -.004 * abs(i - 3)), (.10 * (i - 3), -1, -.42 + .03 * abs(i - 3)), (0, .3, -1), (.92 - .05 * abs(i - 3)) * k, .056 * k, 800 + i, n=14, hot=HOT * (0, 0, .8, 0, 0, .45, 0)[i]) for i in range(7)]; p = join(q); x = smooth(.38, .62, (o[1] - p.v[:, 1]) / (.78 * k)); w = np.zeros((len(p.v), len(sk.names))); w[:, sk.i(ch[0])] = 1 - x; w[:, sk.i(ch[1])] = x; M.add(p, None, w=w)
    # ---- three ravens
    rb, rh, rw = raven(1.45, rage)
    for i in range(3):
        o = A(.6 * (i - 1), 2.2, -.3); sk.add('qua%d' % i, 'root', o, o + A(0, 0, .2), .05); sk.add('qua%dd' % i, 'qua%d' % i, o + A(0, .23, .15), o + A(0, .26, .30), .03); [sk.add('qua%dc%s' % (i, s_), 'qua%d' % i, o + A(e * .06, .195, .06), o + A(e * .5, .195, .02), .03) for s_, e in (('L', 1), ('R', -1))]
    pad(sk, M)
    for i in range(3): o = A(.6 * (i - 1), 2.2, -.3); M.add(cp(rb).map(None, o), 'qua%d' % i, soft=0); M.add(cp(rh).map(None, o), 'qua%dd' % i, soft=0); M.add(cp(rw).map(None, o), 'qua%dcL' % i, soft=0); w = cp(rw); w.v = w.v * A(-1, 1, 1); w.n = w.n * A(-1, 1, 1); w.f = w.f[:, ::-1]; M.add(w.map(None, o), 'qua%dcR' % i, soft=0)
    return motion(h, k, sk, M, W1, G_, name, rage)


def pose_(x=0., y=0., z=0., hip=(0, -.03, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.03, .10, 0, 0), R=(.04, -.10, 0, 0), l=(.34, .94, .18), la=(.10, -.80, .55), lp=(-.9, .0, -.3), r=None, ra=None, rp=None, wl=(0., 0., 0.), wr=None, curl=.45, curlr=None, tip=0., tipr=None, jaw=0., crest=0., splay=0., splayr=None):
    """One pose in units of the body. l, la, lp: left wrist, fingers, palm (right mirrors it unless given); wl, wr: a wing: how far its arm goes out, how far the fingers fan, how far it all swings forward; tip: how far the ends of its fingers close forward."""
    m = lambda q: (-q[0], q[1], q[2]); return np.array([x, y, z, *hip, *hr, *head, *L, *R, *l, *la, *lp, *(r or m(l)), *(ra or m(la)), *(rp or m(lp)), *wl, *(wr or wl), curl, curl if curlr is None else curlr, tip, tip if tipr is None else tipr, jaw, crest, splay, splay if splayr is None else splayr], float)


def between(V, t):
    """A row of a move at any moment."""
    x = np.clip(t, 0, 1) * (len(V) - 1); i = min(int(x + 1e-6), len(V) - 2); q = x - i; return V[i] if q < 1e-5 else V[i] * (1 - q) + V[i + 1] * q


def steps(V, T, K, secs):
    """He steps from stance to stance: one foot at a time, lifted, while the other one bears him. A foot that would only creep stays where it stands."""
    n = len(V) - 1; tt = np.arange(n + 1) * secs / n; at = [K[0][c:c + 2].copy() for c in (12, 16)]; way = [np.tile(a, (n + 1, 1)) for a in at]; up_ = np.zeros((n + 1, 2))
    for i in range(1, len(K)):
        t0, t1 = T[i - 1], T[i]; last = i == len(K) - 1; d = [np.linalg.norm(K[i][c:c + 2] - a) for c, a in zip((12, 16), at)]; todo = [f for f in (0, 1) if d[f] > (.004 if last else .03)]; todo.sort(key=lambda f: -d[f])
        if len(todo) == 2 and t1 - t0 < .30 and not last: todo = todo[:1]      # no time for two: the other foot follows in the next stretch
        w = (t1 - t0) / max(len(todo), 1)
        for j, f in enumerate(sorted(todo) if len(todo) == 2 and w > .3 else todo[::-1]):
            w_ = min(w, .34); b = t1 - (len(todo) - 1 - j) * w if not last else t0 + j * w + w_; a = b - w_; u = np.clip((tt - a) / w_, 0, 1); q = K[i][(12, 16)[f]:(12, 16)[f] + 2]; l = np.linalg.norm(q - at[f]); go_ = u * u * (3 - 2 * u); way[f] = way[f] * (1 - go_[:, None]) + q * go_[:, None]; up_[:, f] += np.sin(PI * u) * min(.065, .02 + .25 * l); at[f] = q.copy()
    for f, c in enumerate((12, 16)): V[:, c:c + 2] = way[f]; V[:, c + 2] = np.maximum(V[:, c + 2], up_[:, f])


def soft(go, s=.055):
    """The lean that a dance gives the trunk (Dance.push) turns over within one picture when he stops short; with long wings, or a long oar, that is a jerk of a metre. Here it swings over instead."""
    for c in go.__closure__:
        D = c.cell_contents
        if hasattr(D, 'push') and hasattr(D, 'want'): lim = lambda i, q, a, b: ndimage.gaussian_filter1d(np.clip(q * D.push[:, i], a, b), s * D.N, mode='nearest') / q; D.push = np.stack([lim(0, -.022, -.12, .12), lim(1, .030, -.16, .20)], 1)
    return go


def motion(h, k, sk, M, W1, G_, name='trum_08', rage=False):
    from scipy.interpolate import CubicSpline
    m = Mover(h, .06); C = Clips(sk); half = lambda R, q: Rotation.from_rotvec(Rotation.from_matrix(R).as_rotvec() * q).as_matrix(); X = A(1, 0, 0); Z = A(0, 0, 1); now = dict(vel=None, t=0., sat=0., up=0., w=0.)
    SEAT = (('chest', h.J['arm'] + A(.02, .085, .0) * k, .25), ('canhR', W1 * A(-1, 1, 1) + A(.02, .025, 0) * k, -.35), ('canhL', W1 + A(-.03, .025, 0) * k, .30))      # who sits where
    turned_ = lambda a, b: rot(unit(np.cross(a, b)), np.arccos(np.clip(a @ b, -1, 1))) if np.linalg.norm(np.cross(a, b)) > 1e-5 else np.eye(3)

    def heading(d): d = unit(d); x = unit(np.cross(A(0, 1, 0), d)); return np.stack([x, np.cross(d, x), d], 1)

    def grounded(p, b, d0, L, floor):
        """The end of a feather that would go into the ground lies along it instead; one that hangs straight down gives way to the outside, so that it never flaps from back to front."""
        G, o = p.glob(b); d = G @ d0
        if o[1] + d[1] * L < floor: y = np.clip((floor - o[1]) / L, -.98, .6); f = A(d[0], 0, d[2]); w_ = (o - p.glob('chest')[1]) * [1, 0, 1]; f = f + unit(w_ + 1e-6) * .7 * smooth(.75, .05, np.linalg.norm(f)); f = f / max(np.linalg.norm(f), 1e-6); to = f * np.sqrt(1 - y * y) + A(0, y, 0); p.face(b, turned_(d, to) @ G)

    def fan(p, S, g, v, dv, t, arm, long_, ngon, n, ang, ln, own, lean=0.):
        a_, f_, s_, c_ = v; da, df, ds, _ = dv; p.R[arm + S] = rot(X, -lean * smooth(.5, 1.2, s_)) @ rot((0, 1, 0), -g * s_) @ rot(Z, -g * a_)
        for i in range(n):
            q = i * (NF - 1) / (n - 1); a = ang(i); axis = A(np.cos(a), g * np.sin(a), 0); d0 = unit(A(g * np.sin(a), -np.cos(a), -.10)); ripple = np.sin(TAU * t + i * .5); near_ = .08 + .92 * (q / (NF - 1)) ** 1.3; hi_ = max(c_ - .6, 0) * near_; lo_ = min(c_, .6) * (1 - (1 - near_) * smooth(.7, 1.3, c_))      # when he closes them over himself the outer fingers go round to the front and the inner ones hang down his sides
            p.R[long_ % (i, S)] = rot(Z, g * (f_ * (.50 + .315 * q) * own + a_ * .55)) @ rot(axis, .02 * ripple - .10 * lo_ - .30 * hi_ + .010 * ds); p.R[ngon % (i, S)] = rot(axis, .035 * np.sin(TAU * t - .9 + i * .5) - (.52 + .06 * q) * lo_ - .38 * hi_ + np.clip(.045 * ds, -.42, .42)) @ rot(Z, -g * np.clip(.030 * df + .02 * da, -.35, .35))      # the ends come after
            for b, d, l in ((long_, d0, None), (ngon, d0, None)): L = ln(i) * k * (.47 if b == long_ else .53); grounded(p, b % (i, S), d, L, (.050 if b == long_ else .022 + .012 * (i % 3)) * k - now['up'] * k)

    def arms(p, v, t=0., fly=None, dv=None):
        dv = np.zeros(len(v)) if dv is None else dv; st_ = getattr(m, 'step', None); now['up'] = st_[1] if st_ else 0.
        for o, S, g in ((20, 'L', 1), (29, 'R', -1)):
            j = 0 if g > 0 else 1; m.hand(p, S, v[o:o + 3], (g * .85, -.40, -.55), along=unit(v[o + 3:o + 6]), palm=unit(v[o + 6:o + 9])); G_.bend(p, S, v[44 + j], splay=v[50 + j])
            y_ = (p.glob('arm' + S)[0] @ (h.d * A(g, 1, 1)))[1]; up_ = smooth(-.75, .80, y_); p.turn('vai1' + S, -.15 * up_, 0, g * .42 * up_)      # the plates ride up with the arm
            for i in (2, 3): p.turn('vai%d%s' % (i, S), 0, 0, g * .16 * up_)
            p.R['goi' + S] = half(p.R['shin' + S], .5) if 'shin' + S in p.R else np.eye(3)
        p.turn('mo', .62 * v[48]); p.turn('mao', .55 * v[49] - .05 * np.clip(dv[0], -4, 4))
        for o, S, g in ((38, 'L', 1), (41, 'R', -1)):
            j = 46 if g > 0 else 47; w_ = np.r_[v[o:o + 3], v[j]]; w_[2] += g * .20 * np.tanh(now['w'] / 9.); d_ = np.r_[dv[o:o + 3], dv[j]]; fan(p, S, g, w_, d_, t, 'canh', 'long%d%s', 'ngon%d%s', NF, rest, flen, 1., .85 * (v[0] + v[6]))
            if rage: u_ = np.clip(w_, -1.2, 1.3); fan(p, S, g, np.r_[.55 * u_[0] - .10, .62 * u_[1], .55 * u_[2] - .25 + .75 * smooth(.75, 1.25, u_[2]), u_[3] * .8], d_ * .6, t + .13, 'canhd', 'longd%d%s', 'ngond%d%s', NG, rest2, flen2, .9, .85 * (v[0] + v[6]))
        for i, (b, at, yaw) in enumerate(SEAT):
            G, o = p.glob(b); pos = o + G @ (at - sk.at(b)); d = fly(i, now['t']) if fly else None; w = 0. if d is None else d[0]
            if st_ and d is not None: Rt = rot((0, 1, 0), st_[0][2]).T; d = (d[0], Rt @ (d[1] - A(st_[0][0], st_[1], st_[0][1]) * k), Rt @ d[2], *d[3:])      # a bird in the air does not turn and leap with him
            n = 'qua%d' % i; bob = .5 + .5 * np.sin(TAU * t + 2 * i); sit = rot((0, 1, 0), yaw) @ rot(X, -.30 + .05 * bob)
            look = .55 * np.tanh(2.5 * np.sin(TAU * t + 1.9 * i)) + .25 * np.sin(TAU * 2 * t + i); nod = .16 * np.tanh(3 * np.sin(TAU * 2 * t + 2.3 * i))
            if w > 0: pos = pos * (1 - w) + d[1] * w; r_ = Rotation.from_matrix(sit.T @ d[2]).as_rotvec(); G2 = sit @ Rotation.from_rotvec(r_ * w).as_matrix()
            else: G2 = sit
            Y, y0 = p.glob('root'); p.t[n] = Y.T @ (pos - y0) - sk.off(n); p.R[n] = Y.T @ G2; beat = d[3] if w > 0 else 0.; w = w * (1 - d[4]) if w > 0 and len(d) > 4 else w; p.R[n + 'd'] = rot((0, 1, 0), look * (1 - w)) @ rot(X, nod * (1 - w) + .30 * w)
            for S, g in (('L', 1), ('R', -1)): p.R[n + 'c' + S] = rot((0, 1, 0), g * 1.12 * (1 - w)) @ rot(Z, g * (-.55 * (1 - w) + beat * w))
        return p

    def show(v, t=0., fly=None, dv=None):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', *v[12:16], .20); m.leg(p, 'R', *v[16:20], .26); arms(p, v, t, fly, dv); s_ = smooth(-.30, -.475, v[4]); m.skirts(p, 0., s_, True, 2.) if s_ > 0 else m.skirts(p); return p

    def play_(name, secs, keys, marks=None, fly=None):
        if ONLY and name not in ONLY: return
        T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; n = int(round(secs * 60)); V = np.array([kf(i / n, T, K) for i in range(n + 1)]); low = np.array(K); low[:, [14, 18]] *= low[:, [14, 18]] > .055; V[:, [14, 18]] = [kf(i / n, T, low[:, [14, 18]]) for i in range(n + 1)]; way = WAY.get(name); vel = way.road()[0].derivative() if way else None
        if not way: steps(V, [q * secs for q in T], K, secs)
        late = lambda: ndimage.gaussian_filter1d(np.gradient(V, secs / n, axis=0), 3., axis=0) * np.minimum(1, np.minimum(np.arange(n + 1), n - np.arange(n + 1)) / 8.)[:, None]      # how fast everything goes: ends of feathers come after
        D = late()

        def f(t): now.update(t=t * secs, w=float(vel(min(t * secs, way.P[-1][0]))[2]) if way else 0.); return show(between(V, t), t * secs / 4.4, fly, between(D, t))
        go_ = soft(danced(m, f, secs, way, quick=.27)) if way else f
        # a wing of that length must not be faster than the eye: where its fingers would jump, it starts earlier and arrives later
        ends = ['giua3L', 'giua3R'] + ['ngon%d%s' % (i, S) for S in 'LR' for i in range(NF)] + (['ngond%d%s' % (i, S) for S in 'LR' for i in range(NG)] if rage else []); cols = [1, 7, *range(20, 44), 46, 47]; at_ = {}; todo = range(n + 1)
        for _ in range(15):
            for i in todo: sk.turns, sk.asked, sk.elbows, sk.bends, sk.calls, sk.was, sk.now, sk.astray, sk.short, sk.frame = {}, {}, {}, {}, {}, {}, {}, 0., (0., 0), 0; p = go_(i / n); at_[i] = np.array([p.glob(b)[1] for b in ends])
            hot = np.array([np.linalg.norm(at_[i + 1] - at_[i], axis=1).max() for i in range(n)]) > .36
            if not hot.any(): break
            w_ = np.clip(ndimage.gaussian_filter1d(ndimage.maximum_filter1d(np.r_[hot, False].astype(float), 9), 2.5), 0, 1)[:, None]; V[:, cols] = V[:, cols] * (1 - w_) + ndimage.gaussian_filter1d(V[:, cols], 3., axis=0) * w_; D = late(); todo = np.flatnonzero(ndimage.maximum_filter1d(w_[:, 0], 13) > .003)
        C.bake(name, go_, secs, False, marks=marks); now.update(w=0., up=0.)
    # where he goes: he is quick, he crosses the ground in one bound, and a beat of the wings carries him back
    WAY = {
        'attack1': Way().at(.40, .04, -.10, .09).at(.76, 0, -.20).leap(.80, 1.04, .20, x=0, z=.34).at(1.18, 0, .34).at(1.33, -.12, .42, .17).at(1.46, -.12, .42, .15).at(1.66, .12, .54, -.17).at(1.86, .12, .54, -.14).leap(2.02, 2.34, .26, x=0, z=.10).home(3.1),
        'attack2': Way().at(.36, 0, -.12, -.09).at(.76, .12, -.20, .27).lunge(1.05, -.04, 0, back=-.12, a=-.10, wind=.24, stay=.02).at(1.26, .30, .05, .09).at(1.46, .50, 0, -.17).at(1.58, .52, 0, -.15).leap(1.74, 2.0, .20, x=0, z=.10).home(2.35),
        'howl': Way().at(.44, 0, -.10).leap(.62, .86, .14, x=0, z=.06).at(1.08, -.10, .06, .17).at(1.48, .10, .08, -.17).at(1.80, 0, .08, 0).home(2.8),
        'attack3': Way().at(.34, -.06, -.16, .09).at(.74, -.16, -.24, -.29).lunge(1.05, .32, .06, back=0, a=.14, wind=.24).at(1.44, .04, .22, .09).leap(1.54, 1.90, .46, x=0, z=.60).home(3.0),
        'attack4': Way().at(.36, .06, -.18, .12).at(.72, .14, -.24, .16).lunge(1.05, .38, -.08, back=0, a=-.08, wind=.32, stay=.06).spin(1.16, 1.94, -1, x=.08, z=.42).lunge(2.10, .54, .12, back=-.04, wind=.17).leap(2.38, 2.66, .22, x=0, z=.10).home(3.0),
        'great3': Way().lunge(1.05, .20, .10, a=-.07).lunge(1.67, .24, -.15, a=.10, back=.06, wind=.36).lunge(2.29, .26, .15, a=-.10, back=.06, wind=.36).lunge(2.91, .22, -.15, a=.10, back=.06, wind=.36).lunge(3.53, .20, .12, a=-.09, back=.06, wind=.36).leap(3.80, 4.13, .30, x=0, z=.52).home(5.25),
        'great4': Way().at(.42, 0, .14).at(.78, 0, .02).leap(.82, 1.08, .26, z=-.22).at(1.65, -.22, -.10, .20).at(2.25, .20, -.06, -.20).at(2.92, 0, .06, 0).spin(3.36, 4.16, 1).leap(4.40, 4.74, .34, z=.22).home(5.35),
        'great5': Way().at(.68, -.06, -.12, -.10).lunge(1.05, .30, .12, back=0, a=.08, wind=.36).at(1.66, .24, .10, -.09).lunge(2.0, .12, -.28, back=0, a=-.17, wind=.24).at(2.60, -.20, -.10, .09).lunge(2.95, .38, .20, back=0, a=.17, wind=.24).spin(2.98, 3.90, 1, x=-.04, z=.52).at(3.98, -.02, .54, -.02).at(4.16, -.02, .50, -.10).home(4.85),
        'great6': Way().at(.66, .05, -.12, .12).lunge(1.05, .16, -.05, back=0, a=-.06, wind=.38).at(1.72, -.06, .02, -.12).lunge(2.15, .22, .04, back=0, a=.06, wind=.40).spin(2.30, 3.24, -1, x=0, z=.16).at(3.40, 0, .19, -.10).at(3.64, .04, .06, -.10).lunge(4.05, .24, .06, back=0, a=.06, wind=.38).spin(4.16, 5.10, -1, x=-.03, z=.20).at(5.30, -.03, .20, -.02).leap(5.44, 5.70, .18, x=0, z=.32).home(6.75),
        'great7': Way().at(.66, -.05, -.12, .10).lunge(1.05, .24, .04, back=0, a=-.06, wind=.36).at(1.80, -.16, -.06, .19).at(2.10, -.12, .06, .09).at(2.80, .18, -.08, -.19).at(3.10, .12, .06, -.09).at(3.70, 0, -.18, 0).leap(4.06, 4.64, .78, x=0, z=.52).home(5.75),
        'great8': Way().at(.60, 0, -.10).leap(.76, 1.04, .18, z=.06).leap(1.90, 2.19, .24, x=-.18, z=.18).leap(3.05, 3.34, .30, x=.16, z=.22).leap(4.18, 4.49, .42, x=0, z=.36).spin(4.62, 5.58, 1, x=0, z=.10).leap(5.95, 6.29, .32, z=.26).home(7.0),
    }
    N = pose_(); IDW = lambda b: (.02 * b, .02 + .03 * b, 0); W = 1.05; mk = lambda B: {'strike' + (str(i + 1) if i else ''): b for i, b in enumerate(B)}

    def facing(T_, c, end):
        """Where a bird looks on its road: ahead, but it turns no faster than a bird can."""
        s = np.arange(T_[0], T_[-1] + .01, 1 / 120); out = [np.eye(3)]
        for q in s:
            d = c(q, 1); d = d / max(np.linalg.norm(d), 1e-6); d = unit(A(d[0], np.clip(d[1], -.6, .6), d[2]) + A(0, 0, 1e-5)); on = smooth(T_[-1] - .55, T_[-1] - .15, q); G = heading(unit(d * (1 - on) + end * on + A(1e-4, 0, 0)))
            r_ = Rotation.from_matrix(out[-1].T @ G).as_rotvec(); a = np.linalg.norm(r_); G = out[-1] @ Rotation.from_rotvec(r_ * min(1., .16, .085 / max(a, 1e-6))).as_matrix()
            out.append(G)
        return lambda q: out[int(np.clip(round((q - T_[0]) * 120), 0, len(out) - 1))]

    def flight(T, Q, beat=5.2, glide=(), late=.05):
        """The errand of the three ravens: Q(i) are the places one passes at the seconds T. They leave their seats and come back to them."""
        roads = []
        for i in range(3): T_ = np.array(T, float) + late * i; c = CubicSpline(T_, np.array(Q(i), float)); roads.append((T_, c, facing(T_, c, A(0, 0, 1))))
        def fly(i, s):
            T_, c, look_ = roads[i]; w = smooth(T_[0], T_[0] + .30, s) * (1 - smooth(T_[-1] - .34, T_[-1], s))
            if w <= 0: return None
            s_ = np.clip(s, T_[0], T_[-1]); still = max([pulse(s, a - .08, a, b, b + .10) for a, b in glide] or [0.]); return w, c(s_), look_(s_), .12 + .72 * np.sin(TAU * s * beat + i) * (1 - .8 * still)
        return fly

    def idle(t): b = wave(t); s_ = wave(t, 1, .2); return show(pose_(x=.02 + .02 * b, y=.05 * s_, z=.008 * s_, hip=(.008 * s_, -.03 - .005 * b, 0), head=(.06, .20 * wave(t, 1, .35), .04 * s_), l=(.34, .94 + .010 * b, .18), wl=IDW(b), curl=.40 + .10 * b, tip=.10 + .04 * b, jaw=(.30 + .10 * b) * rage, crest=.15 * b + .3 * rage), t)
    C.bake('idle', idle, 4.4)

    def goer(t, fast): a = np.cos(TAU * t); b = wave(t, 2, .05); return pose_(l=(.34, .94 + .012 * b, .14 - .12 * a), r=(-.34, .94 + .012 * b, .14 + .12 * a), wl=IDW(b), tip=.06 + .05 * wave(t, 2, .3), jaw=.3 * rage, crest=.3 * rage) if not fast else pose_(l=(.40, 1.00, -.10 - .06 * a), r=(-.40, 1.00, -.10 + .06 * a), la=(.30, -.70, .10), lp=(-.6, .1, -.9), wl=(.35 + .05 * b, .30 + .06 * b, -.45), curl=.3, tip=-.12 + .10 * wave(t, 2, .3), jaw=.25 + .3 * rage, crest=.5)
    def go(fast, **o): return lambda t: m.go(t, arms=lambda p, t, r: arms(p, goer(t, fast), t), **o)
    wv, wn, wd = 1.5, 38, 24; C.bake('walk', go(0, stride=wv * wd / 30 / k, duty=wd / wn, lift=.070, lean=.05, bob=.016, sway=.020, heel=.42), wn / 30)
    rv, rn, rd = 5.0, 22, 8; C.bake('run', go(1, stride=rv * rd / 30 / k, duty=rd / rn, lift=.19, lean=.34, bob=.030, sway=.010, twist=.10, run=1., heel=.80), rn / 30); sk.meta['speed'] = dict(walk=wv, run=rv)
    WL, WR_ = (.08, .22, 0, 0), (.08, -.22, 0, .1); LF, RF = (.09, .40, 0, 0), (.09, -.34, 0, .25); LB, RB = (.09, -.26, 0, .20), (.09, .38, 0, 0)
    # ---- spell 1, Bong Qua Bo Nhao: the cloak is thrown open and three ravens dive out of it, turn, and come home
    side_ = (.9, -1.0, .1)
    fly1 = flight([.74, .92, 1.14, 1.36, 1.56, 1.90, 2.24, 2.62], lambda i: [(side_[i] * .5, 3.2, .2), (side_[i] * .7, 2.5, 1.2), (side_[i] * 1.0, 1.25, 3.2), (side_[i] * 1.8, 1.4, 5.0), (side_[i] * 1.6 + .5, 2.0, 5.5), (-side_[i] * .3, 2.3, 3.4), (-side_[i] * .6, 3.0, .6), (side_[i] * .3, 3.4, -.3)], glide=[(.98, 1.20)])
    open_ = lambda e_, x_: pose_(x_, 0, 0, (0, -.05, .04), (0, 0, 0), (.02, 0, 0), WL, WR_, l=(.60, 1.30, .22), la=(.80, .25, .50), lp=(-.1, -.5, .9), wl=(.62 + .06 * e_, .92 + .06 * e_, .30 + .10 * e_), curl=.10, tip=.20 - .15 * e_, jaw=.6 + .3 * e_, crest=1., splay=.9)
    def cast_(s, e_=1.):      # one hand sends them on, the wing on that side goes with it
        fr = dict(l=(.24, 1.20, .62), la=(.05, .05, 1.), lp=(-.25, -.95, .1)); bk = dict(r=(-.62, 1.28, -.02), ra=(-.80, .40, .10), rp=(.0, -.3, .95)); m_ = lambda q: (-q[0], q[1], q[2]); w = (.42, .66, .55 * e_), (.64, 1.0, -.35 * e_)
        if s < 0: fr, bk, w = dict(r=m_(fr['l']), ra=m_(fr['la']), rp=m_(fr['lp'])), dict(l=m_(bk['r']), la=m_(bk['ra']), lp=m_(bk['rp'])), w[::-1]
        return pose_(.16, -.40 * s * e_, 0, (.02 * s, -.12, .05), (0, -.08 * s, 0), (-.08, .32 * s * e_, 0), WL, WR_, wl=w[0], wr=w[1], curl=.12, tip=.12, jaw=.5 + .4 * e_, crest=1., splay=.9, **fr, **bk)
    play_('attack1', 3.1, [(0, N), (.40, pose_(.20, .10, 0, (0, -.12, .0), (0, 0, 0), (.15, 0, 0), WL, WR_, l=(.16, 1.16, .34), la=(-.80, .30, .45), lp=(-.3, -.2, -.9), wl=(-.10, -.05, .75), curl=.5, tip=.55)), (.78, pose_(.26, .06, 0, (0, -.14, .0), (0, 0, 0), (.12, 0, 0), WL, WR_, l=(.13, 1.18, .35), la=(-.85, .30, .40), lp=(-.3, -.2, -.9), wl=(-.10, -.06, .90), curl=.55, tip=.70)), (W, open_(0, -.10)), (1.17, open_(1, -.13)), (1.33, cast_(1)), (1.45, cast_(1, .8)), (1.66, cast_(-1)), (1.86, cast_(-1, .8)), (2.45, pose_(.05, 0, 0, (0, -.06, .02), (0, 0, 0), (.05, 0, 0), WL, WR_, l=(.44, 1.08, .24), la=(.3, -.3, .9), lp=(-.7, -.5, -.2), wl=(.25, .30, .10), jaw=.2, crest=.3)), (3.1, N)], dict(strike=1.05, strike2=1.33, strike3=1.66), fly1)
    # ---- spell 2, Mong Vuot Dem: three strokes of the talons, on his left, down the middle, on his right
    wg = lambda a_, b_: dict(wl=(a_, .30 + .5 * a_, -.30), wr=(b_, .30 + .5 * b_, -.30), jaw=.5, crest=.6); gl = (.38, .92, .14); gr = (-.42, 1.00, .06)
    play_('attack2', 2.35, [(0, N),
        (.36, pose_(.16, -.10, 0, (0, -.13, 0), (0, 0, 0), (.05, .1, 0), WL, WR_, l=(.40, .96, .16), r=(-.36, 1.00, .22), wl=(.10, .10, -.2), curl=.7, tip=.3)),
        (.78, pose_(-.05, .55, .06, (0, -.10, -.03), (0, .10, 0), (0, -.45, 0), WL, WR_, l=(.62, 1.48, -.02), la=(.55, .80, .25), lp=(-.2, .2, 1.), r=gr, curl=.15, curlr=.5, splay=.9, **wg(.5, .2))),
        (.94, pose_(.10, .25, .04, (.03, -.12, .06), (0, .05, 0), (0, -.20, 0), LF, RF, l=(.58, 1.34, .36), la=(.35, .20, .95), lp=(-.65, -.7, .2), r=(-.36, 1.36, .10), ra=(-.4, .8, .4), rp=(.2, .1, 1.), curl=.12, curlr=.2, splay=.6, **wg(.45, .3))),
        (1.05, pose_(.30, -.20, 0, (.03, -.16, .11), (.05, 0, 0), (-.12, .15, 0), LF, RF, l=(.34, .98, .60), la=(-.05, -.45, .95), lp=(-.8, -.6, -.2), r=(-.24, 1.66, .16), ra=(-.1, .95, .3), rp=(0, -.1, 1.), curl=.22, curlr=.15, splay=.4, splayr=.9, **wg(.35, .45))),
        (1.17, pose_(.14, -.20, 0, (.01, -.13, .10), (0, 0, 0), (-.06, .12, 0), LF, RF, l=(.26, .92, .42), la=(-.3, -.5, .8), lp=(-.8, -.4, -.4), r=(-.12, 1.68, .34), ra=(.0, .70, .7), rp=(.0, -.70, .70), curl=.35, curlr=.12, splayr=.9, **wg(.3, .5))),
        (1.26, pose_(.40, .06, 0, (0, -.18, .12), (.06, 0, 0), (-.20, 0, 0), LF, RF, l=(.38, .98, .16), la=(.1, -.6, .8), lp=(-.8, -.2, -.5), r=(-.05, .92, .66), ra=(.02, -.50, .87), rp=(.05, -.87, -.50), curl=.5, curlr=.22, splayr=.6, **wg(.4, .4))),
        (1.36, pose_(.24, .34, 0, (-.01, -.15, .11), (0, .05, 0), (-.10, -.25, 0), LF, RF, l=gl, r=(-.02, 1.16, .52), ra=(.50, .10, .85), rp=(.5, -.2, -.9), curl=.5, curlr=.18, splayr=.6, **wg(.4, .35))),
        (1.46, pose_(.24, -.32, 0, (-.03, -.16, .11), (0, -.08, 0), (-.10, .25, 0), LF, RF, l=gl, r=(-.50, 1.04, .46), ra=(-.45, -.15, .90), rp=(.75, -.55, .35), curl=.5, curlr=.14, splayr=.8, **wg(.3, .6))),
        (1.60, pose_(.20, -.52, -.03, (-.03, -.14, .10), (0, -.12, 0), (-.08, .40, 0), LF, RF, l=gl, r=(-.64, 1.02, .20), ra=(-.80, -.20, .55), rp=(.45, -.35, .80), curl=.5, curlr=.25, **wg(.25, .55))),
        (1.95, pose_(.12, -.20, 0, (0, -.09, .05), (0, 0, 0), (.02, .1, 0), LF, RF, l=(.38, .96, .16), r=(-.44, .98, .20), ra=(-.2, -.6, .7), rp=(.8, -.2, .1), curl=.45, **wg(.10, .15))), (2.35, N)], dict(strike=1.05, strike2=1.26, strike3=1.46))
    # ---- howl: the wings stand up on both sides and shake
    ro = lambda e_, q: pose_(-.20, .05 * e_, 0, (0, -.03, -.02), (0, 0, 0), (-.40, .10 * e_, 0), WL, WR_, l=(.54, .98, .20), la=(.55, -.35, .75), lp=(-.2, .45, .9), wl=(.55 + .10 * q, 1.0 + .12 * q, .05), curl=.35, tip=.15 * q, jaw=1., crest=1., splay=.8)
    play_('howl', 2.8, [(0, N), (.44, pose_(.34, 0, 0, (0, -.15, .02), (0, 0, 0), (.30, 0, 0), WL, WR_, l=(.24, .92, .34), la=(-.2, -.4, .9), lp=(-.8, .3, -.5), wl=(-.08, -.05, .5), curl=.8, tip=.5)), (.88, ro(1, 1)), (1.08, ro(-1, 0)), (1.28, ro(1, 1)), (1.48, ro(-1, 0)), (1.70, ro(.5, 1)), (2.25, pose_(.08, 0, 0, (0, -.07, 0), (0, 0, 0), (.05, 0, 0), WL, WR_, wl=(.15, .20, 0), jaw=.3, crest=.4)), (2.8, N)])
    play_('hit', .6, [(0, N), (.14, pose_(-.16, .24, .06, (0, -.05, -.05), (-.04, .08, 0), (.16, -.28, .10), (.03, .10, 0, 0), (.04, -.10, 0, .1), l=(.44, 1.08, .20), la=(.3, .2, .9), lp=(-.6, -.6, .4), wl=(.22, .22, -.1), curl=.3, jaw=.7, crest=.8, splay=.5)), (.6, N)])
    # ---- the great spells of the second half. BASE: how he stands between two blows
    base = lambda **o: pose_(**{**dict(x=.12, hip=(0, -.10, .02), L=WL, R=WR_, l=(.46, 1.06, .22), la=(.3, -.2, .95), lp=(-.7, -.6, -.1), wl=(.34, .46, -.10), curl=.30, tip=.10, jaw=.3, crest=.7), **o}); END_ = base(x=.05, hip=(0, -.06, 0), wl=(.15, .18, 0), jaw=.1, crest=.3, l=(.38, .98, .20), la=(.15, -.6, .75), lp=(-.85, -.2, -.3))
    # murder: he conducts them; every stroke of a hand sends the flock across the field
    B3 = [W + .62 * i for i in range(6)]
    def lead(s, e_):      # s 1: his left hand has come down, the right one is up
        dn = dict(l=(.40, .98, .52), la=(.15, -.25, .95), lp=(-.3, -.95, -.1)); uh = dict(r=(-.44, 1.72, .16), ra=(-.25, .90, .35), rp=(.2, -.2, .95)); a = dict(wl=(.40, .55, .35 * e_), wr=(.50, .80, -.35)); m_ = lambda q: (-q[0], q[1], q[2])
        if s < 0: dn, uh, a = dict(r=m_(dn['l']), ra=m_(dn['la']), rp=m_(dn['lp'])), dict(l=m_(uh['r']), la=m_(uh['ra']), lp=m_(uh['rp'])), dict(wl=a['wr'], wr=a['wl'])
        return base(x=.16 + .06 * e_, y=-.26 * s, hip=(.02 * s, -.12 - .03 * e_, .04), head=(-.05, .20 * s, 0), curl=.14, splay=.7, jaw=.25 + .6 * e_, crest=.8, **dn, **uh, **a)
    ring_ = [(np.sin(a) * 1.7, 2.9 + .35 * np.sin(2 * a), np.cos(a) * 1.7 + .2) for a in np.linspace(0, 4 * PI, 13)]
    fly3 = flight(np.linspace(.70, 4.75, 13), lambda i: [(np.sin(a + 2.1 * i) * (1.2 + .5 * np.sin(PI * u)), 3.0 + .4 * np.sin(2 * a + i), np.cos(a + 2.1 * i) * (1.2 + .5 * np.sin(PI * u)) + .2) for u, a in zip(np.linspace(0, 1, 13), np.linspace(0, 5.2 * PI, 13))], beat=4.6)
    ks = [(0, N), (.45, base(x=-.02, hip=(0, -.08, 0), l=(.30, 1.10, .34), la=(-.3, .3, .9), lp=(-.6, -.4, -.6), wl=(.05, .10, .30), tip=.4)), (.80, lead(-1, 0))]
    for i, b in enumerate(B3[:-1]): s = 1 if i % 2 == 0 else -1; ks += [(b, lead(s, 1.)), (b + .36, lead(s, .25))]
    ks += [(B3[-1] - .16, base(x=-.10, hip=(0, -.05, -.02), l=(.40, 1.66, .20), la=(.1, .9, .4), lp=(-.1, -.3, .95), wl=(.45, 1.0, -.35), curl=.12, splay=.8, crest=1., head=(-.1, 0, 0))), (B3[-1], base(x=.32, hip=(0, -.18, .10), l=(.24, 1.08, .64), la=(.0, -.1, 1.), lp=(-.2, -.95, .1), wl=(.50, .75, .75), curl=.10, splay=.9, jaw=1., crest=1., head=(-.2, 0, 0))), (B3[-1] + .30, base(x=.26, hip=(0, -.16, .08), l=(.30, 1.06, .56), la=(.1, -.2, .97), lp=(-.3, -.9, .0), wl=(.45, .65, .45), curl=.2, splay=.6, jaw=.6)), (4.75, END_), (5.25, N)]; play_('great3', 5.25, ks, mk(B3), fly3)
    # return: feathers thrown out of both wings; he waits with open hands; he calls them in, and stands in the middle of them
    HUG = lambda q=1., **o: pose_(**{**dict(x=.30, hip=(0, -.20 - .06 * q, .02), head=(.30, 0, 0), L=WL, R=WR_, l=(.13, 1.16, .33), la=(-.85, .30, .40), lp=(-.3, -.2, -.9), wl=(-.10, .22, 1.05 + .12 * q), curl=.6, tip=1.0 + .5 * q, crest=-.1), **o}); BURST = lambda e_=0., **o: pose_(**{**dict(x=-.22, hip=(0, -.05, .02), head=(-.35, 0, 0), L=WL, R=WR_, l=(.66, 1.42 + .02 * e_, .10), la=(.75, .55, .30), lp=(.1, -.4, .9), wl=(.58 + .06 * e_, 1.06 + .06 * e_, -.12), curl=.08, tip=-.10 + .2 * e_, jaw=1., crest=1., splay=1.), **o})
    WAIT = lambda e_: base(x=-.04, hip=(0, -.06, .02), head=(-.05, 0, 0), l=(.62, 1.10 + .02 * e_, .34), la=(.55, .05, .80), lp=(-.1, .95, .25), wl=(.55, .75 + .04 * e_, .05), curl=.15, splay=.7, tip=.05, jaw=.2, crest=.6 + .2 * e_)
    B4 = [W, 3.25, 4.40]; play_('great4', 5.35, [(0, N), (.42, base(x=.10, hip=(0, -.12, 0), wl=(.15, .20, -.35), l=(.36, 1.10, .10), la=(.1, .2, .95), curl=.5)), (.82, base(x=-.14, hip=(0, -.07, -.03), wl=(.55, .75, -.85), l=(.56, 1.34, -.12), la=(.5, .6, -.2), lp=(.2, .2, 1.), curl=.2, tip=-.25, crest=1., head=(-.10, 0, 0))), (W, base(x=.34, hip=(0, -.17, .11), wl=(.48, .66, .80), l=(.36, 1.12, .62), la=(.15, -.1, .97), lp=(-.3, -.9, .1), curl=.08, tip=.30, jaw=1., crest=1., splay=1., head=(-.25, 0, 0))), (1.32, base(x=.24, hip=(0, -.15, .08), wl=(.46, .62, .55), l=(.44, 1.10, .52), curl=.15, tip=.15, jaw=.6)), (1.95, WAIT(0)), (2.45, WAIT(1)), (2.92, WAIT(.2)), (3.25, HUG(.2, wl=(.0, .06, .80), tip=.60)), (3.60, HUG(1.)), (4.18, HUG(1.2)), (4.40, BURST(0)), (4.58, BURST(1)), (4.80, base(x=.02, wl=(.45, .70, -.05), jaw=.5)), (5.35, N)], mk(B4))
    # shades: three shadows cut across you and he is each of them: he folds himself up and is thrown open to the other side
    B5 = [W + .95 * i for i in range(4)]
    def cut(s, e_=1.):
        near = (.58, 1.06, -.06); fw = (.02, 1.14, .60); m_ = lambda q: (-q[0], q[1], q[2]); o = dict(l=near, la=(.7, -.45, -.2), lp=(-.3, .1, .95), r=fw, ra=(.75, .0, .66), rp=(.35, -.4, -.85), wl=(.60, .85, -.50), wr=(.25, .30, .70), tip=-.1, tipr=.45, curl=.35, curlr=.10, splayr=.9, L=LB, R=RB)
        if s < 0: o = dict(r=m_(o['l']), ra=m_(o['la']), rp=m_(o['lp']), l=m_(o['r']), la=m_(o['ra']), lp=m_(o['rp']), wl=o['wr'], wr=o['wl'], tip=.45, tipr=-.1, curl=.10, curlr=.35, splay=.9, L=LF, R=RF)
        return pose_(**{**dict(x=.30, y=.50 * s * e_, hip=(0, -.21, .07), hr=(.04, .10 * s, 0), head=(-.18, -.35 * s * e_, 0), jaw=.7 * e_, crest=.9), **o})
    ks = [(0, N), (.42, HUG(.1)), (.76, HUG(.45, y=-.25))]
    for i, b in enumerate(B5[:-1]): s = 1 if i % 2 == 0 else -1; ks += [(b, cut(s)), (b + .24, cut(s, .75)), (b + .66, HUG(.4, y=.22 * s, L=LB if s > 0 else LF, R=RB if s > 0 else RF))]
    play_('great5', 4.85, ks + [(B5[-1], cut(-1, 1.1)), (B5[-1] + .26, cut(-1, .8)), (4.42, END_), (4.85, N)], mk(B5))
    # blades: his left wing, his right, and quicker: each one goes round like a scythe, his whole body behind it
    B6 = [W, 2.15, 3.15, 4.05, 4.90, 5.70]
    def scythe(s, q):      # q -1: drawn back .. 1: gone round to the front. s: which wing
        w_ = (.60 + .06 * (1 - abs(q)), .72, .13 + .56 * q); o_ = (.30, .30, -.30); a_ = dict(l=(.60 - .16 * max(q, 0), 1.20 - .12 * q, .04 + .40 * q), la=(.75 - .5 * max(q, 0), .1, .35 + .5 * q), lp=(-.2 - .4 * max(q, 0), -.6, .7 - .8 * max(q, 0)), r=(-.40, 1.02, .16), ra=(-.1, -.5, .85), rp=(.85, -.4, -.1)); m_ = lambda u: (-u[0], u[1], u[2])
        if s < 0: a_ = dict(l=m_(a_['r']), la=m_(a_['ra']), lp=m_(a_['rp']), r=m_(a_['l']), ra=m_(a_['la']), rp=m_(a_['lp']))
        return pose_(x=.14 + .10 * q, y=-.34 * s * q, z=.03 * s * q, hip=(-.02 * s * q, -.15 - .03 * q, .04 + .04 * q), hr=(0, -.14 * s * q, 0), head=(-.05, .45 * s * q, 0), wl=w_ if s > 0 else o_, wr=o_ if s > 0 else w_, tip=.10 + .20 * max(q, 0) if s > 0 else .15, tipr=.15 if s > 0 else .10 + .20 * max(q, 0), curl=.22, jaw=.45 + .4 * q, crest=.9, L=LF if s < 0 else LB, R=RF if s < 0 else RB, **a_)
    ks = [(0, N), (.40, base(x=.14, hip=(0, -.14, 0), wl=(.15, .15, .1))), (.72, scythe(1, -.95))]
    for i, b in enumerate(B6): s = 1 if i % 2 == 0 else -1; ks += [(b, scythe(s, .40)), (b + .20, scythe(s, 1.))] + ([(B6[i + 1] - .27, scythe(-s, -.95))] if i < 5 else [])
    play_('great6', 6.75, ks + [(6.25, END_), (6.75, N)], mk(B6))
    # nest: he shows them the place, calls them home, calls again, and comes down on it himself
    B7 = [W, 2.05, 3.05, 4.65]; CALL = lambda e_: base(x=-.12 + .22 * e_, hip=(0, -.05 - .09 * e_, .02), head=(-.20 + .1 * e_, 0, 0), l=(.50 - .16 * e_, 1.62 - .42 * e_, .18 + .16 * e_), la=(.35 - .4 * e_, .85, .3), lp=(-.3, .3 - .2 * e_, .9 - 1.6 * e_), wl=(.42 + .12 * (1 - e_), 1.05 - .55 * e_, -.10 + .30 * e_), curl=.10 + .75 * e_, splay=.9 * (1 - e_), tip=.35 * e_, jaw=.4 + .6 * (1 - e_), crest=1.)
    fly7 = flight(np.linspace(1.15, 4.45, 9), lambda i: [(np.sin(a + 2.1 * i) * r_, y_, .6 + np.cos(a + 2.1 * i) * r_) for a, r_, y_ in zip(np.linspace(0, 3.4 * PI, 9), (.7, 1.6, 2.6, 3.2, 3.3, 3.2, 2.6, 1.7, .8), (3.3, 3.1, 2.7, 2.5, 2.5, 2.6, 2.8, 3.1, 3.4))], beat=4.6)
    SLAM = lambda q: pose_(x=.62 + .05 * q, hip=(0, -.36 - .02 * q, .10), hr=(.12, 0, 0), head=(-.45, 0, 0), L=(.12, .46, 0, 0), R=(.10, -.36, 0, .85), l=(.26, .50 - .03 * q, .74), la=(.05, -.72, .70), lp=(-.05, -.80, -.6), wl=(.50, .78, .35), curl=.20, splay=.9, tip=.25, jaw=1. - .4 * q, crest=1.)
    play_('great7', 5.75, [(0, N), (.44, base(x=-.04, y=.25, l=(.42, 1.02, .16), r=(-.46, 1.50, .02), ra=(-.3, .85, .2), rp=(.1, -.1, 1.), curlr=.25, wl=(.25, .35, -.3))), (.84, base(x=-.10, y=.42, hip=(0, -.07, -.02), head=(0, -.35, 0), l=(.40, 1.00, .20), r=(-.48, 1.64, -.06), ra=(-.3, .9, .1), rp=(.1, .0, 1.), curlr=.15, splayr=.7, wl=(.35, .50, -.3), wr=(.50, .80, -.5))), (W, base(x=.34, y=-.38, hip=(0, -.18, .12), head=(-.22, .30, 0), L=LB, R=RB, l=(.46, 1.04, .02), la=(.4, -.4, .6), r=(-.10, 1.02, .72), ra=(.05, -.32, .95), rp=(.1, -.94, -.3), curlr=.08, splayr=.8, wl=(.45, .60, -.3), wr=(.40, .55, .45), jaw=1.)), (1.35, base(x=.28, y=-.30, hip=(0, -.16, .10), head=(-.18, .25, 0), L=LB, R=RB, l=(.46, 1.04, .06), la=(.4, -.4, .6), r=(-.14, 1.04, .66), ra=(.05, -.28, .95), rp=(.1, -.94, -.3), curlr=.15, wl=(.42, .55, -.2), wr=(.40, .50, .30))), (1.85, CALL(0)), (2.05, CALL(.8)), (2.25, CALL(1.)), (2.82, CALL(0)), (3.05, CALL(.8)), (3.28, CALL(1.)), (3.80, base(x=.24, hip=(0, -.22, .0), l=(.34, .94, .10), la=(.1, -.6, .7), wl=(.20, .30, -.45), curl=.4)), (4.38, pose_(x=-.18, hip=(0, .02, .0), head=(-.05, 0, 0), L=WL, R=(.08, -.22, 0, .35), l=(.40, 1.78, .06), la=(.1, .95, .1), lp=(-.1, .1, 1.), wl=(.45, 1.10, -.45), curl=.15, splay=.8, tip=-.1, jaw=.8, crest=1.)), (4.65, SLAM(0)), (4.90, SLAM(1)), (5.30, base(x=.20, hip=(0, -.22, .04), L=(.10, .34, 0, 0), R=(.09, -.30, 0, .4), wl=(.30, .35, .05))), (5.75, N)], mk(B7), fly7)
    # wake: four beats of all his wings, ring after ring; then he opens the last one with everything he has
    B8 = [W, 2.20, 3.35, 4.50, 5.95]; UP = lambda e_=0.: pose_(x=-.10, hip=(0, .012, -.01), head=(-.10, 0, 0), L=WL, R=WR_, l=(.54, 1.60, .02), la=(.45, .80, .1), lp=(-.1, -.2, .95), wl=(.40, 1.14 + .03 * e_, -.25), curl=.15, tip=-.15, jaw=.3, crest=1., splay=.6); DOWN = lambda q=0.: pose_(x=.26 - .04 * q, hip=(0, -.24 + .03 * q, .04), head=(-.18, 0, 0), L=WL, R=WR_, l=(.56, .82, .22), la=(.45, -.70, .45), lp=(-.05, -.85, -.4), wl=(.62, .34, .12), curl=.10, tip=.45 - .2 * q, jaw=.9, crest=.8, splay=1.)
    ks = [(0, N), (.38, base(x=.18, hip=(0, -.17, 0), wl=(.15, .10, .10)))]
    for b in B8[:-1]: ks += [(b - .26, UP()), (b, DOWN(0)), (b + .28, DOWN(1)), (b + .55, base(x=.12, hip=(0, -.15, .02), wl=(.45, .55, -.05)))]
    play_('great8', 7.0, ks + [(5.42, HUG(.8)), (5.74, HUG(1.2)), (5.95, BURST(0)), (6.12, BURST(1)), (6.28, BURST(0)), (6.55, END_), (7.0, N)], mk(B8))
    # his ordinary blows: one wing goes round low and he comes down from above with both hands; and a cut in passing, a turn with both wings out, the cut from the other side
    play_('attack3', 3.0, [(0, N), (.34, HUG(.1, hip=(0, -.12, 0))), (.76, scythe(1, -.95)), (W, scythe(1, .40)), (1.24, scythe(1, 1.)), (1.46, base(x=.22, hip=(0, -.22, .0), l=(.34, .94, .10), la=(.1, -.6, .7), wl=(.20, .30, -.45), curl=.4)), (1.74, pose_(x=-.16, hip=(0, .02, .0), head=(-.05, 0, 0), L=WL, R=WR_, l=(.40, 1.76, .10), la=(.1, .95, .1), lp=(-.1, .1, 1.), wl=(.45, 1.08, -.40), curl=.15, splay=.8, tip=-.1, jaw=.8, crest=1.)), (1.92, SLAM(0)), (2.10, SLAM(1)), (2.46, base(x=.20, hip=(0, -.20, .04), wl=(.30, .35, .05))), (3.0, N)], mk([W, 1.92]))
    OUT_ = lambda e_=1.: base(x=.10, y=.10 * e_, hip=(0, -.12, .02), l=(.62, 1.12, .10), la=(.8, -.2, .4), lp=(-.1, -.5, .8), wl=(.50, .60, -.15), wr=(.58, .70, .10), curl=.2, splay=.7, jaw=.6)
    play_('attack4', 3.0, [(0, N), (.40, HUG(.1)), (.80, HUG(.4, y=-.30)), (W, cut(1)), (1.18, cut(1, .8)), (1.50, OUT_()), (1.80, HUG(.2, y=.22, wl=(.10, .20, .75), tip=.6)), (2.10, cut(-1, 1.1)), (2.28, cut(-1, .85)), (2.54, base(x=-.04, hip=(0, -.05, 0), wl=(.48, .90, -.10), tip=-.1, l=(.52, 1.20, .16), la=(.5, .2, .8))), (3.0, N)], mk([W, 2.10]))
    # ---- he kneels as a man does at a grave
    KN = pose_(.46, .04, 0, (0, -.475, .02), (.05, 0, 0), (.42, .05, .04), (.05, .28, 0, 0), (.05, -.36, 0, 1.25), l=(.26, .60, .40), la=(-.15, -.65, .7), lp=(-.7, -.6, -.3), wl=(.42, .80, .15), curl=.5, tip=.10)
    # phase: brought to his knee he pulls the wings over himself; at 1.3 s nothing of him can be seen; then they are thrown open
    COCOON = lambda q=0.: pose_(.60 + .04 * q, 0, 0, (0, -.475, .02), (.05, 0, 0), (.50, 0, 0), (.05, .28, 0, 0), (.05, -.36, 0, 1.25), l=(.12, .98, .34), la=(-.80, .40, .40), lp=(-.3, -.2, -.9), wl=(-.12, .30, 1.22 + .04 * q), curl=.8, tip=1.75 + .05 * q, crest=-.1)
    play_('phase', 2.4, [(0, N), (.20, pose_(-.18, .16, .05, (0, -.06, -.05), (-.04, .06, 0), (-.10, -.2, .08), (.03, .10, 0, 0), (.05, -.20, .02, .25), l=(.48, 1.16, .20), la=(.4, .4, .8), lp=(-.4, -.7, .6), wl=(.45, .60, .0), curl=.2, jaw=.9, crest=1.)), (.62, pose_(.38, .0, 0, (0, -.42, .0), (.03, 0, 0), (.35, 0, .05), (.05, .28, 0, 0), (.05, -.36, 0, 1.1), l=(.30, .80, .36), la=(-.2, -.3, .9), lp=(-.7, -.6, -.2), wl=(.30, .55, .25), curl=.4, tip=.3, jaw=.4)), (1.02, COCOON(0)), (1.32, COCOON(1)), (1.64, pose_(-.10, 0, 0, (0, -.26, .02), (0, 0, 0), (-.30, 0, 0), (.05, .28, 0, 0), (.05, -.36, 0, .8), l=(.62, 1.10, .16), la=(.75, .35, .4), lp=(.0, -.4, .9), wl=(.52, 1.02, -.10), curl=.08, splay=1., tip=-.1, jaw=1., crest=1.)), (1.86, BURST(1, L=(.05, .28, 0, 0), R=(.06, -.26, 0, .2))), (2.02, BURST(0, L=(.05, .20, 0, 0), R=(.06, -.20, 0, .1))), (2.4, N)])
    # die: the three leave him first; then the wings sink; he kneels before them as at a grave and does not get up
    LOW = KN.copy(); LOW[0] += .14; LOW[9] += .16; LOW[38:44] = (.34, .62, .30) * 2; LOW[46:48] = .35; DOWN_ = [A(.62, .0, 1.55), A(-.75, 0, 1.35), A(.05, .0, 1.95)]
    def flyd(i, s):
        T_, c, look_ = roads_[i]; w = smooth(T_[0], T_[0] + .30, s)
        if w <= 0: return None
        s_ = np.clip(s, T_[0], T_[-1]); on = smooth(T_[-1] - .35, T_[-1], s); G2 = look_(s_); fold = on; return w, c(s_), G2 @ rot(X, -.12 * on), (.12 + .72 * np.sin(TAU * s * 5. + i)) * (1 - fold) - .55 * fold, fold
    roads_ = [(np.array([.50, .85, 1.25, 1.70, 2.15]) + .22 * i, CubicSpline(np.array([.50, .85, 1.25, 1.70, 2.15]) + .22 * i, np.array([DOWN_[i] * A(.5, 0, .1) + A(0, 3.1, 0), DOWN_[i] * A(1.4, 0, .5) + A(0, 3.0, 0), DOWN_[i] * A(1.8, 0, 1.1) + A(0, 2.0, 0), DOWN_[i] * A(1.2, 0, 1.15) + A(0, .62, 0), DOWN_[i] + A(0, .012, 0)]), bc_type=((2, np.zeros(3)), (1, np.zeros(3))))) for i in range(3)]
    roads_ = [(T_, c, facing(T_, c, unit(A(0, 0, .30) - DOWN_[i] * A(1, 0, 1)))) for i, (T_, c) in enumerate(roads_)]
    play_('die', 4.2, [(0, N), (.26, pose_(-.22, .14, .05, (0, -.05, -.06), (-.04, .06, 0), (-.15, -.2, .08), (.03, .10, 0, 0), (.05, -.20, .02, .25), l=(.48, 1.16, .20), la=(.4, .4, .8), lp=(-.4, -.7, .6), wl=(.45, .60, .0), curl=.25, jaw=1., crest=1., splay=.5)), (.70, pose_(.12, -.05, -.03, (0, -.18, -.02), (0, 0, 0), (.12, .1, .08), (.05, .24, .01, 0), (.05, -.30, .02, .45), l=(.36, .92, .34), la=(.0, -.3, .95), wl=(.55, 1.05, .05), curl=.4, jaw=.5, crest=.5)), (1.35, KN), (1.75, KN), (2.60, LOW), (3.0, LOW), (4.2, LOW)], None, flyd)
    lights = [dict(bone='head', off=[0, .12 * h.hk, .22 * h.hk], col='ffb23a', range=2.2, power=.6)] + ([dict(bone='chest', off=[0, .0, .32 * k], col='ff9030', range=3.8, power=.9)] if rage else [])
    return finish(name, sk, M, C, ('161515', '262423', '3b3f4b', '8d7a4e', 'ffb23a', '9a6b3c'), sk.meta['speed'], 4.0, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, bias=2.5, near=13., vet=[('ngon4L', .5), ('ngon4R', .5), (G_.NAMES[1] + '3L', -.6), (G_.NAMES[1] + '3R', -.6)], feet=['footL', 'footR', 'toeL', 'toeR']))
