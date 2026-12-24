"""Boss 6, the Frost Queen of Camlann: every stroke of the bell makes her armour shine again.
From the waist down she is a great bell of ice, twelve plates with a jagged rim and cold light inside; icicles are her crown, and a small bell is frozen into her breast."""
from bosses import *
from beasts import _orb
from human import Human
from moves import Mover, kf, wave, pulse
from npc import face
from people import longhair
from vu_bo import Way, danced
from bones import ONLY
from scipy import ndimage
from scipy.spatial import cKDTree
import copy

PALE = dict(ICE=hexc('466c80'), DEEP=hexc('0f2230'), SNOW=hexc('8ba0aa'), COLD=hexc('4f9fbe')); DARK = dict(ICE=hexc('1b4259'), DEEP=hexc('050f18'), SNOW=hexc('668899'), COLD=hexc('3cb4dc')); MUD, GORE = hexc('1a1a19'), hexc('3a0d10')      # clear ice; and ice as dark as deep water, for the second body
ICE, DEEP, SNOW, COLD = PALE.values()
NP, NS, NV = 12, 6, 9                 # plates of the bell, splinters that float about her
def mix(a, b, k): k = np.clip(np.asarray(k, float), 0, 1)[..., None]; return np.asarray(a) * (1 - k) + np.asarray(b) * k


def shard(p, d, tall, wide, seed=0, glow=.35, sides=6, deep=.75, kids=2):
    """A splinter of ice: dark blue at the root, white at the point, cut in flat faces of different depth; smaller ones stand at its foot."""
    d = unit(A(*d)); g = np.random.default_rng(seed + 7); X = frame(d); a = np.arange(sides) / sides * TAU + g.random(); w = 1 + g.uniform(-.22, .22, sides); rows = [(0., .70), (.22, .92), (.55, 1.02), (.74, .84), (.90, .40)] if tall > .16 else [(0., .75), (.64, 1.)]
    P = [np.stack([np.cos(a) * wide * r * w, np.sin(a) * wide * r * w * .82, np.full(sides, t * tall) + (g.uniform(-.05, .05, sides) * tall if 0 < i else 0.)], 1) for i, (t, r) in enumerate(rows)]; tip = A(g.uniform(-.15, .15) * wide, g.uniform(-.15, .15) * wide, tall); V, F, N, C_, = [], [], [], []
    for i in range(sides):
        j = (i + 1) % sides
        for r in range(len(P)):
            q = [P[r][i], P[r][j], P[r + 1][j], P[r + 1][i]] if r + 1 < len(P) else [P[r][i], P[r][j], tip]; n = unit(np.cross(q[1] - q[0], q[2] - q[0])); n = n if n @ (np.mean(q, 0) * [1, 1, 0]) > 0 else -n; m = len(V); V += q; N += [n] * len(q); C_ += [g.uniform(.80, 1.16)] * len(q); F += [[m, m + b, m + b + 1] for b in range(1, len(q) - 1)]
    V = np.array(V); t = np.clip(V[:, 2] / tall, 0, 1); q = wind(Part(V, F, np.array(N), uv=V[:, :2], edge=smooth(.3, 1, t), stuff=STONE, col=ICE)); q.col = mix(mix(DEEP, ICE, t * 1.5 + 1 - deep), SNOW, smooth(.62, 1.05, t) * .85) * np.array(C_)[:, None]; q.glow = glow * .10 * smooth(.45, 1., t); q = q.map(X, p)
    return q if not kids else join([q] + [shard(A(*p) + X @ A(np.cos(b_), np.sin(b_), 0) * wide * .55, d + X @ A(np.cos(b_), np.sin(b_), 0) * g.uniform(.45, .8), tall * g.uniform(.26, .44), wide * g.uniform(.36, .50), seed + 31 * i_, glow, 5, deep, 0) for i_, b_ in enumerate(g.random() * 6 + np.arange(kids) * 2.4)])


def crust(p, k, col=None):
    """Where k is high (0..1 at every point) the ice is overgrown with rime: rough and dull like felt; between it one sees the clear ice. The two do not share points, for a point is of one stuff."""
    hi = k[p.f].mean(1) > .5; out = []
    for on in (False, True):
        f = p.f[hi == on]
        if not len(f): continue
        u = np.unique(f); m = np.zeros(len(p.v), int); m[u] = np.arange(len(u)); q = p.copy()
        for a in ('v', 'n', 'col', 'uv', 'stuff', 'slot', 'glow', 'edge', 'group'):
            x = getattr(p, a, None)
            if x is not None and np.ndim(x) and len(x) == len(p.v): setattr(q, a, np.array(x)[u])
        q.f = m[f]
        if on: q.stuff[:] = CLOTH; q.edge[:] = 0; n_ = fbm(q.v, 13.); q.col = mix(q.col, (SNOW if col is None else col) * (.42 + .62 * n_)[:, None], .55 + .35 * k[u]); q.glow = q.glow * .25
        out.append(q)
    return join(out)


def clump(q, seed=4):
    """Her hair has never been cut and never dries: some strands are short, some long, and many are frozen together below into one lock."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    f = q.f; lb = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(q.v),) * 2), False)[1]; m = int((lb == lb[0]).sum()); R_ = next((r for r in (6, 5, 4, 3) if m % r == 0 and np.allclose(q.v[0], q.v[r - 1], atol=1e-6)), 0); N = len(q.v) // m
    if not R_ or N * m != len(q.v) or N < 60: return q
    n = m // R_; segs = n - 1; g = np.random.default_rng(seed); V = q.v[:N * m].reshape(N, n, R_, 3); C = V.mean(2); O = V - C[:, :, None]; W = q.w[:N * m].reshape(N, n, R_, -1)[:, :, 0]; t = np.linspace(0, 1, n); back = smooth(.0, -.06, C[:, -1, 2] - C[:, 0, 2].max() + .02); cut = 1 - np.where(g.random(N) < .62, g.uniform(.0, .16, N), g.uniform(.16, .50, N)); C2, W2 = C.copy(), W.copy()
    for i in range(N): x = t * cut[i] * segs; a = np.minimum(x.astype(int), segs - 1); u = (x - a)[:, None]; C2[i] = C[i][a] * (1 - u) + C[i][a + 1] * u; W2[i] = W[i][a] * (1 - u) + W[i][a + 1] * u
    lead = g.permutation(N)[:max(N // 9, 6)]; d, j = cKDTree(C2[lead][:, n // 2]).query(C2[:, n // 2]); pull = np.where(g.random(N) < .72, .80, .25) * smooth(.22, .06, d); s_ = smooth(.30, .85, t)[None, :, None] * pull[:, None, None]; C2 = C2 * (1 - s_) + (C2[lead][j] + (C2 - C2[lead][j]) * .12) * s_
    ax_ = np.median(C[:, 0], 0); rad = (C2 - ax_) * A(1, 0, 1); rad[..., 2] -= .06; rad /= np.maximum(np.linalg.norm(rad, axis=-1, keepdims=True), 1e-3); C2 = C2 + rad * (.034 * smooth(.25, .60, t))[None, :, None]
    q.v[:N * m] = (C2[:, :, None] + O).reshape(-1, 3); q.w[:N * m] = np.repeat(W2[:, :, None], R_, 2).reshape(N * m, -1); T = np.tile(np.repeat(t, R_), N); ice = smooth(.45, 1., T) * np.repeat(pull, m); q.col[:N * m] = mix(q.col[:N * m] * np.repeat(g.uniform(.6, 1.15, N), m)[:, None], hexc('a3b2b9'), ice * .65); return q


def frost(p, seed=0., light=.8, f=5.):
    """Ice on a grown surface: deep and pale patches, and cracks that hold light."""
    n = fbm(p.v + seed, f); c = cracks(p.v, 4.2, .035, seed); p.col = mix(mix(DEEP * 1.15, ICE, .35 + 1.1 * n), SNOW, smooth(.62, .85, n)); p.col = mix(p.col, COLD, c * .9); p.glow = c * light * .14; p.col = p.col * (.55 + .75 * fbm(p.v + 8., 10.))[:, None]; return crust(p, np.clip(.5 + 2.2 * (fbm(p.v + seed + 13., 6.) - .5) + .35 * p.n[:, 1] - c, 0, 1))


@boss
def trum_06(): return queen('trum_06')


@boss
def trum_06_2(): return queen('trum_06_2', True)


def oldbell(s=1., seed=0):
    """A small bell of old bronze: a round shoulder, a waist, a thick lip with a bite out of it; green in the turns, and rime where snow would lie."""
    pr = [(0, .000), (.016, -.001), (.034, -.010), (.046, -.028), (.050, -.052), (.0505, -.060), (.0535, -.062), (.0535, -.068), (.0510, -.070), (.0535, -.098), (.0600, -.122), (.0635, -.126), (.0635, -.132), (.0610, -.134), (.0720, -.156), (.0840, -.172), (.0860, -.180), (.0820, -.186), (.0740, -.182), (.0600, -.150), (.044, -.09), (0, -.05)]
    p = lathe(pr, 16, stuff=METAL, col=hexc('57462c'), edge=.3); q = np.arctan2(p.v[:, 0], p.v[:, 2]); g = np.random.default_rng(seed); a0 = g.uniform(-3, 3); bite = np.exp(-((((q - a0 + PI) % TAU) - PI) / .30) ** 2) * smooth(-.145, -.185, p.v[:, 1]); p.v[:, 1] += .030 * bite
    n = fbm(p.v * 9 + seed, 2.6); p.col = mix(mix(hexc('231e17'), hexc('54452f'), n), hexc('2f4a42'), smooth(.52, .70, fbm(p.v * 9 + seed + 7, 3.4)) * .8); p.col = mix(p.col, hexc('8fa0a6'), smooth(-.045, -.005, p.v[:, 1] + .03 * (n - .5)) * .75)
    ear = tube(np.stack([np.cos(np.arange(12) / 12 * TAU) * .016, np.sin(np.arange(12) / 12 * TAU) * .018 + .012, 0 * np.arange(12)], 1), .0058, 6, closed=True, stuff=METAL, col=hexc('40352a')); return join([p, ear, tube([[0, -.05, 0], [.008, -.188, .004]], .0055, 6, n=4, stuff=METAL, col=hexc('2f2a24')), _orb((.008, -.194, .004), .019, 10, (1, 1.1, 1), stuff=METAL, col=hexc('2f2a24'))]).map(None, (0, 0, 0), s)


def petal(o, d, L, w, bend=.25, seed=0, rows=30, cols=11, glow=.10):
    """A tall blade of ice with a ridge, like a leaf of a flower: it leans out along d and its edges are chipped."""
    g = np.random.default_rng(seed); d = unit(A(*d)); hz = unit(A(d[0], 0, d[2])); sd = unit(np.cross(d, hz) if abs(d @ hz) < .999 else A(1, 0, 0)); nr = unit(np.cross(sd, d)); nr = nr if nr @ hz > 0 else -nr; t = np.linspace(0, 1, rows)[:, None]; u = np.linspace(-1, 1, cols)[None]
    ch = 1 + .16 * np.interp(t, np.linspace(0, 1, 13), g.uniform(-1, 1, 13)) * smooth(.1, .3, t); wd = w * ch * np.where(t < .45, .50 + .50 * smooth(0, .45, t), 1 - smooth(.40, 1.02, t) ** 1.15); G = A(*o) + d * (t * L)[..., None] * 1. + hz * (bend * L * t ** 2.4)[..., None] + sd * (u * wd)[..., None] - nr * ((np.abs(u) * .42) * wd)[..., None]
    p = sheet(G, .045 * w + .008, None, stuff=STONE, col=ICE); T = np.clip((p.v - A(*o)) @ d / L, 0, 1); U_ = np.abs((p.v - A(*o)) @ sd) / w; n = fbm(p.v + seed, 5.); cc = cracks(p.v * A(1, .32, 1), 4.0, .022, seed + 3.); p.col = mix(mix(DEEP, ICE, .05 + .9 * T + .6 * (n - .5)), SNOW, np.maximum(smooth(.72, 1., T), .8 * smooth(.06, .0, U_))); p.col = mix(p.col, COLD, cc * .8) * (.55 + .7 * fbm(p.v + 6., 7.))[:, None]; p.glow = cc * glow * 1.6 * (1 - .5 * T); return crust(p, np.clip(.9 * smooth(.16, .0, U_) + .6 * smooth(.62, 1., T) + .8 * (n - .5) + .10 - cc, 0, 1))


def queen(name, rage=False):
    """rage: the bell has rung once too often: a second bell, turned over, has grown out of her shoulders, nine tall leaves of ice open round her head like a cup; the lower one is split into spears and one sees the cold light in it; the ice has gone as dark as deep water and only its cracks shine."""
    global ICE, DEEP, SNOW, COLD
    ICE, DEEP, SNOW, COLD = (DARK if rage else PALE).values()
    h = Human(3.45, fem=1., wide=.92, limb=.88, headk=1.12, leg=1.10, bust=.8, arm=1.12, seed=66); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; P = lambda x, y, z: A(x, y, z) * k; U = lambda x, y, z: A(x * k, up(y), z * k); H0, hk = J['head'], h.hk; g = np.random.default_rng(6)
    # ---- the face, pale as a drowned one, the eyes without pupils
    SK = '8d9ba3'; n0 = len(M.parts); face(h, dict(jaw=.90, chin=1.06, brow=1.10, nose=1.05, nosew=.80, bridge=.9, cheek=1.22, thin=.85, age=.62, eye=1.0, open=.62, iris='cfeaf2', haircol='6f8088', browcol='39464e', browthick=1.25, browtilt=.007, lips='2f3c4c', mouthw=1.0, long=1.08), SK, 17000 if not rage else 14000, hollow=.95)
    for q in M.parts[n0:]:      # frozen long ago: black round the eyes, dark veins under the skin, frost on the bones of the face
        v = (q.v - H0) / hk; sk_ = np.asarray(q.stuff) == SKIN; ax = np.abs(v[:, 0]); fr_ = smooth(.0, .05, v[:, 2]); so = smooth(.027, .009, np.hypot(ax - .0325, (v[:, 1] - .106) * 1.15)) * fr_; ve = cracks(v, 26., .055, 4.) * np.maximum(smooth(.035, .065, ax), smooth(.02, -.04, v[:, 1])) * .75; ho = smooth(.020, .006, np.hypot((ax - .046) * .9, (v[:, 1] - .052) * .6)) * fr_
        c_ = mix(q.col, hexc('10161c'), so * .80); c_ = mix(c_, hexc('26323e'), ho * .55); c_ = mix(c_, hexc('1c2c3e'), ve); c_ = mix(c_, hexc('c2d0d6'), smooth(.56, .74, fbm(v * 3 + 2., 9.)) * np.maximum(smooth(.055, .075, ax), smooth(.150, .175, v[:, 1])) * .7); c_ = mix(c_, hexc('2a3a48'), smooth(-.02, -.11, v[:, 1]) * .55); q.col = np.where(sk_[:, None], c_, q.col)
    for e in (1, -1): h.onhead(_orb((e * .0325, .1085, .0800), .0100, 10, (1.3, .62, .7), stuff=GLOW, col=hexc('9fe4f6'), glow=.30)); h.onhead(join([shard((e * (.056 + .004 * i), .074 + .017 * i, .060 - .010 * i), (e * .55, .45 + .1 * i, -.55), .034 + .010 * i, .0062, i, .3, kids=0) for i in range(3)]))
    n0 = len(M.parts); longhair(h, '3f4c54', '9fb0b8', length=.92, n=290, wide=.0062, high=.172, curl=.16, seed=8)
    for i_, q in enumerate(M.parts[n0:]):
        if i_ and (np.asarray(q.stuff) == HAIR).all(): clump(q, 4 + i_)
    # ---- the crown: icicles that stand up, tallest over the brow, two broken off. It hangs on a bone of its own and will fall
    sk.add('mu', 'head', H0 + A(0, .175, -.010) * hk, H0 + A(0, .60, -.02) * hk, .05); pad(sk, M); an = np.arange(56) / 56 * TAU; cr = [tube(np.stack([np.sin(an) * .101, .182 + .016 * np.cos(an) + e_, np.cos(an) * .112 - .010], 1), np.tile([.0075, .0080], (56, 1)), 8, closed=True, ref=(0, 1, 0), stuff=METAL, col=hexc('4e5a62')) for e_ in (-.009, .009)]
    big = 1.42 if rage else 1.
    for i in range(15):
        a_ = (i - 7) / 7 * 2.55; tl = (.50 * np.exp(-(a_ / 1.05) ** 2) + .16) * (1. if i % 2 else .62) * (.45 if i in (3, 12) else 1.) * big; d = unit(A(np.sin(a_) * .42 * big, 1, -.16 - .10 * np.cos(a_))); cr.append(shard((np.sin(a_) * .103, .180 + .016 * np.cos(a_), np.cos(a_) * .114 - .010), d, tl, .015 + .012 * tl, i, .55))
    for i in range(24): a_ = (i + .5) / 24 * TAU; cr.append(shard((np.sin(a_) * .107, .176 + .016 * np.cos(a_), np.cos(a_) * .118 - .010), (np.sin(a_) * .9, .9, np.cos(a_) * .7 - .3 * max(np.cos(a_), 0)), (.045 + .03 * (i % 2)) * (1 - .45 * max(np.cos(a_), 0)), .0075, 70 + i, .4, 5, kids=0)); cr.append(_orb((np.sin(a_ + .13) * .1085, .182 + .016 * np.cos(a_ + .13), np.cos(a_ + .13) * .1195 - .010), .0052, 8, (1, 1, 1), stuff=STONE, col=COLD))
    if rage:
        for e_ in (1, -1): cr += [shard((e_ * .098, .182, -.012 - .03 * j), (e_ * (1.0 - .25 * j), .75 + .3 * j, -.15 - .35 * j), .46 - .10 * j, .026, 90 + j, .6, kids=3) for j in range(2)]
    M.add(join(cr).map(None, H0, hk), 'mu', soft=0)
    for S_, e_ in (('L', 1), ('R', -1)):      # an icicle from each ear
        o = H0 + A(e_ * .078, .052, -.004) * hk; sk.add('tai' + S_, 'head', o, o - A(0, .10, 0) * hk, .02); pad(sk, M); M.add(join([_orb(o - A(0, .004, 0), .007 * hk, 10, (1, 1, 1), stuff=METAL, col=hexc('4e5a62')), shard(o - A(0, .010, 0) * hk, (0, -1, 0), .085 * hk, .0085 * hk, 5, .5, 6, .4, 0), _orb(o - A(0, .014, 0) * hk, .008 * hk, 8, (1, .6, 1), stuff=METAL, col=hexc('4e5a62'))]), 'tai' + S_, soft=0)
    # ---- under the ice: a dress of frozen cloth
    h.trousers(col='22303a', low=.12, amp=.4); h.boots(.34, '3d4a52', straps=0, grow=.004 * k)
    h.shirt(.008 * k, .90, .006, .93, col='ffffff', amp=.5, tris=13000, open_neck=1.47); p = M.parts[-1]; p.col = mix(mix(hexc('1c2f3d'), hexc('48616e'), .15 + .7 * fbm(p.v, 4.)), hexc('7f939c'), smooth(.60, .78, fbm(p.v + 4., 11.)) * .7) * (A(.42, .62, .82) if rage else 1.); p.w = sk.weigh(p, ['hips', 'spine', 'chest', 'claviL', 'claviR', 'armL', 'armR', 'foreL', 'foreR', 'neck'], .02, soft=26)
    _, G0 = h.skirt(up(1.04), .035, .17 * k, 12, .020 * k, 'ffffff', grow=.016 * k, rows=34 if not rage else 30, cols=116 if not rage else 96, thick=.012); q = M.parts[-1]; t = np.clip(1 - q.v[:, 1] / up(1.04), 0, 1); q.col = mix(mix(hexc('1b3444'), hexc('50697a'), t * .9 + .5 * (fbm(q.v, 3.) - .5)), MUD, smooth(.72, 1., t + .25 * (fbm(q.v + 9., 5.) - .5)) * .8) * (.8 if rage else 1.); q.glow = (.13 if rage else .03) * smooth(.15, .6, t) * (1 - .6 * smooth(.85, 1., t)); q.col = mix(q.col, COLD * .55, .55 * smooth(.2, .7, t)) if rage else q.col
    # ---- breastplate and collar of clear ice; the bell frozen in it
    c0 = h.trunk.like(); c0.d -= .014 * k; c = h.trunk.like(); c.d -= .024 * k; x, y, z = c.grid(); top = up(1.375) - 1.1 * np.abs(np.abs(x) - .085 * k); c.d = np.maximum(c.d, np.float32(np.maximum(y - top, up(1.035) + .35 * np.abs(x) - .05 * k - y))); c.path([U(0, 1.37, .135), U(0, 1.24, .160), U(0, 1.06, .115)], [.010 * k, .018 * k, .010 * k], .03 * k); hewn(c, .010, 5., .008, 3.4, .04, 6.); M.add(frost(c.part(24000 if not rage else 17000, stuff=STONE), 1., 1.4 if rage else .8), ['chest', 'spine', 'hips'], eps=.04, soft=10)
    BP = U(0, 1.300, .172); be = oldbell(.60 * k, 3); be.v -= A(0, (be.v[:, 1].max() + be.v[:, 1].min()) / 2, 0); M.add(join([be.map(None, BP + P(0, 0, .012)), _orb(BP - P(0, 0, .006), .058 * k, 16, (1, 1.15, .45), stuff=GLOW, col=COLD, glow=.30 if rage else .10)] + [shard(BP + P(np.sin(b_) * .046, np.cos(b_) * .054, -.004), (np.sin(b_), np.cos(b_), .45), (.055 + .035 * (i % 2)) * k * (1.35 if rage else 1), .014 * k, i, .4, kids=1) for i, b_ in enumerate(np.arange(11) / 11 * TAU)]), 'chest', soft=0)
    M.add(join([shard(U(np.sin(b_) * .085, 1.425 - .022 * np.cos(b_), -.02 + np.cos(b_) * .078), (np.sin(b_) * .75, .80 - .25 * np.cos(b_), np.cos(b_) * .55 - .15), (.15 + .13 * smooth(-.2, -1., np.cos(b_))) * k, .021 * k, i, .5) for i, b_ in enumerate(np.linspace(.75, TAU - .75, 17))]), 'chest', soft=0)
    an_ = np.linspace(0, TAU, 97); hs = np.linspace(0, 1, 12); jag = .010 * np.interp(an_, np.linspace(0, TAU, 27), np.r_[g.uniform(-1, 1, 26), 0.]) - .016 * np.exp(-((an_ - PI) / PI - np.sign(an_ - PI)) ** 2 / .012); ro_ = np.stack([np.sin(an_), 0 * an_, np.cos(an_)], 1); nk = lambda y: np.array([.050 + .040 * (1 - y) ** 2.2, .054 + .030 * (1 - y) ** 2.2]) * k
    CG = np.stack([ro_ * np.r_[nk(q_)[0], 1, nk(q_)[1]] * (1 + .035 * np.sin(an_ * 17)[:, None] * (1 - .4 * q_)) + np.stack([0 * an_, np.full(97, up(1.425)) + (.082 * k + jag * k) * q_ + .012 * k * np.cos(an_) * -1, np.full(97, J['neck'][2] + (H0[2] - J['neck'][2]) * q_ + .004 * k)], 1) for q_ in hs])
    cg = sheet(CG, .007 * k, None, stuff=CLOTH, col=hexc('24343f')); tq = np.clip((cg.v[:, 1] - up(1.425)) / (.085 * k), 0, 1); cg.col = mix(mix(hexc('16242e'), hexc('3f535f'), fbm(cg.v, 7.)), hexc('8a9ca5'), smooth(.62, 1., tq + .5 * (fbm(cg.v, 15.) - .5)) * .8); M.add(cg, ['chest', 'neck'], eps=.03, soft=8)
    for i_, hr in ((0, .30), (6, .62)): pt = CG[int(hr * 11)] + ro_ * .008 * k; M.add(tube(pt[:-1], .0042 * k, 6, closed=True, stuff=METAL, col=hexc('4e5a62')), ['chest', 'neck'], eps=.03, soft=8)
    x_ = np.linspace(-.092, .092, 13); y_ = 1.392 - .042 * np.cos(x_ / .092 * PI / 2); hit = c0.hit(np.stack([x_ * k, [up(v) for v in y_], np.full(13, .6 * k)], 1), A(0, 0, -1)[None], .020 * k)      # a string of icicles under the throat
    M.add(join([tube(hit, .0042 * k, 7, n=40, stuff=METAL, col=hexc('4e5a62'))] + [shard(hit[i], (0, -1, .10), (.040 + .035 * np.cos(x_[i] / .092 * PI / 2)) * k, .0062 * k, 200 + i, .4, 6, .4, 0) for i in range(13)]), 'chest', soft=0)
    if rage:      # the second bell, turned over: nine leaves, the tallest behind her; open to the front, so that her face is seen
        for i in range(NV):
            a_ = np.radians(74 + (360 - 148) * i / (NV - 1)); bk = -np.cos(a_); o = U(np.sin(a_) * .125, 1.405, -.03 + np.cos(a_) * .095); L_ = (.52 + .30 * smooth(-.4, 1., bk) - .07 * (i % 2)) * k; d = A(np.sin(a_) * .80, 1., np.cos(a_) * .72); sk.add('vanh%d' % i, 'chest', o, o + unit(d) * L_, .03); pad(sk, M); M.add(petal(o, d, L_, (.085 + .02 * bk) * k, .26, 300 + i), 'vanh%d' % i, soft=0)
    # ---- shoulders: a burst of splinters on each side, the back ones long
    sp = [];
    for i, (dx, dy, dz, L_, w_) in enumerate(((.55, 1, -.10, .42, .040), (1, .70, 0, .34, .038), (1, .22, .1, .24, .034), (.75, .7, .65, .20, .030), (.45, .9, -.7, .36, .034), (1, .35, -.6, .27, .032), (.2, 1, .25, .20, .026), (.9, .55, .35, .16, .026))): sp.append(shard(J['arm'] + P(-.010, .010, 0) + unit(A(dx, dy, dz)) * .020 * k, (dx, dy, dz), L_ * k * (1. if not rage else 1.18), w_ * k, 20 + i, .55))
    c = Clay(J['arm'] - .13 * k, J['arm'] + .13 * k, .006 * k); c.ball(J['arm'] + P(.006, .006, 0), A(.078, .070, .076) * k, 0); c.d = np.maximum(c.d, np.float32(J['arm'][1] - .030 * k - c.grid()[1])); hewn(c, .020, 9., .014, 5., .05, 3.); g3 = np.random.default_rng(31); sp += [shard(J['arm'] + unit(d_) * A(.066, .058, .064) * k, d_ + A(.2, .35, 0), g3.uniform(.05, .13) * k, g3.uniform(.016, .026) * k, 60 + i, .3, 5, kids=0) for i, d_ in enumerate(np.stack([g3.uniform(.05, 1, 26), g3.uniform(-.25, 1, 26), g3.uniform(-1, 1, 26)], 1))]; sp.append(frost(c.part(4500, stuff=STONE), 4.)); M.add(join(sp), ['claviL', 'armL'], eps=.03, soft=6, mirror=True)
    # ---- arms: ice grown round the forearm, blades that look back over the elbow, claws of ice
    X = frame(h.d2); L = np.linalg.norm(J['hand'] - J['fore']); c = Clay(np.minimum(J['fore'], J['hand']) - .12 * k, np.maximum(J['fore'], J['hand']) + .12 * k, .0055 * k); c.cone(J['fore'] + h.d2 * L * .10, J['fore'] + h.d2 * L * .88, .056 * k, .042 * k, 0); hewn(c, .008, 6., .006, 4., .04, 9.); q = [frost(c.part(5000, stuff=STONE), 7.)]
    for i, (t, w_, L_) in enumerate(((.18, .030, .30), (.40, .026, .24), (.62, .022, .18))): q.append(shard(J['fore'] + h.d2 * L * t + P(.018, .010, -.026), -h.d2 * .75 + A(.45, .35, -.65), L_ * k * (1. if not rage else 1.35), w_ * k, 40 + i, .55))
    M.add(join(q), 'foreL', soft=0, mirror=True); n0 = len(M.parts); h.hands(skin=SK, tris=6500)
    for q in M.parts[n0:]:      # frost has eaten the fingers black from the ends
        dd = np.minimum(*[np.linalg.norm(q.v * A(e_, 1, 1) - sk.at('f_middle_03_L'), axis=1) for e_ in (1, -1)]) / k; ve = cracks(q.v, 16., .06, 5.); q.col = mix(mix(q.col, hexc('20303e'), ve * .6), hexc('12161c'), smooth(.105, .015, dd + .03 * (fbm(q.v, 16.) - .5)) * .92)
    kk = h.k * (.96 + .1 * (h.limb - 1))
    for S_ in 'LR':      # a claw of ice on the last joint of every finger
        for f_, L_ in (('index', .94), ('middle', 1.03), ('ring', .97), ('pinky', .78)):
            nm = 'f_%s_03_%s' % (f_, S_); a_ = sk.at(nm); u_ = unit(a_ - sk.pos[sk.parent[sk.i(nm)]]); M.add(shard(a_ + u_ * .002 * kk, u_, .095 * kk * L_ * (1. if not rage else 1.5), .0100 * kk, 60, .6, 6, kids=0), nm, soft=0)
    # ---- a mantle of rime over the upper half of the bell, torn below after its bones are set
    CR, CC, YC = 40, 84 if not rage else 76, up(.66); G, wt, TT, UU = h.cape(up(1.415), YC, 2.30, .23 * k, 'ffffff', folds=7, amp=.024 * k, lift=.030 * k, rows=CR, cols=CC, thick=.010, segs=4, stiff=1.3, ways=5, reach=.90); q = M.parts[-1]; nn = CR * CC; hf = 2.30 / 2; gt = np.random.default_rng(3); a_, b_ = gt.random(15), gt.random(41); up_ = lambda t_, u_: (.42 if rage else .26) * k * .8 * (np.interp(u_, np.linspace(-hf, hf, 15), a_) + .35 * np.interp(u_, np.linspace(-hf, hf, 41), b_) - .25) * smooth(.40, 1, t_)
    rim = np.concatenate([np.arange(CC), np.arange(1, CR) * CC + CC - 1, (CR - 1) * CC + np.arange(CC - 1)[::-1], np.arange(1, CR - 1)[::-1] * CC, [0]]); e_ = up_(TT.ravel(), UU.ravel()); q.v[:, 1] += np.r_[e_, e_, e_[rim], e_[rim]]; tq = np.clip(TT.ravel() - e_ / (up(1.415) - YC), 0, 1); W_ = wt(np.r_[tq, tq, tq[rim], tq[rim]], np.r_[UU.ravel(), UU.ravel(), UU.ravel()[rim], UU.ravel()[rim]]); q.w = W_ if W_.shape[1] == len(sk.names) else np.pad(W_, ((0, 0), (0, len(sk.names) - W_.shape[1])))
    t = np.clip((up(1.415) - q.v[:, 1]) / (up(1.415) - YC), 0, 1); q.col = mix(hexc('1c2326'), hexc('78858a'), smooth(.55, 1.05, t + .5 * (fbm(q.v, 5.) - .5)) * .9 + .3 * (fbm(q.v, 3.) - .4)) * (.66 if rage else 1.); q.glow = np.zeros(len(q.v))
    ed = G[-1] + np.stack([0 * G[-1][:, 0], up_(np.ones(CC), UU[-1]), 0 * G[-1][:, 0]], 1); W1 = wt(np.clip(1 - up_(np.ones(CC), UU[-1]) / (up(1.415) - YC), 0, 1), UU[-1]); ic = [shard(ed[i] + A(0, .015, 0), (0, -1, 0), (.05 + .05 * ((i * 7) % 5) / 4) * k, .0085 * k, 400 + i, .4, 5, .3, 0) for i in range(1, CC - 1, 2)]; M.add(join(ic), w=np.repeat(np.stack([W1[i] for i in range(1, CC - 1, 2)]), [len(z.v) for z in ic], 0))      # icicles along its hem
    # ---- the bell of ice: twelve plates in two rounds, hung from the hips; they open like a flower
    Y0, Y1 = up(1.005), .13; ang = np.arange(NP) / NP * TAU + TAU / NP / 2
    for i, a_ in enumerate(ang): o = A(np.sin(a_) * .150 * k, Y0, np.cos(a_) * .125 * k); sk.add('canh%d' % i, 'hips', o, o + A(np.sin(a_) * .30, -(Y0 - Y1) * .9, np.cos(a_) * .30) * 1., .05)
    TH = .49; prof = lambda t: (.150 + .175 * smooth(0, .22, t) + .075 * t + .235 * t ** 3.2 + (.13 * smooth(.45, 1., t) if rage else 0.)) * k; prof0 = lambda t: (.150 + .175 * smooth(0, .22, t) + .075 * t + .235 * t ** 3.2) * k          # the outline of a bell: shoulder, waist, lip
    for i, a_ in enumerate(ang): o = A(np.sin(a_) * prof0(TH), Y0 - (Y0 - Y1) * TH, np.cos(a_) * prof0(TH) * .96); sk.add('canhb%d' % i, 'canh%d' % i, o, o + A(np.sin(a_) * .3, -(Y0 - Y1) * .45, np.cos(a_) * .3), .05)
    for i, a_ in enumerate(ang): o = A(np.sin(a_) * (prof0(.31) + .052 * k), Y0 - (Y0 - Y1) * .315, np.cos(a_) * (prof0(.31) + .052 * k) * .96); sk.add('nho%d' % i, 'canh%d' % i, o, o - A(0, .09 * k, 0), .03)
    pad(sk, M)
    for i, a_ in enumerate(ang):      # every plate is two, one hinged under the other, so that the bell can close round her and lie down flat
        out = i % 2; gg = np.random.default_rng(80 + i); nu = 23; deep_ = .10 if not rage else .20; teeth_ = np.r_[.0, gg.uniform(.35, 1.), gg.uniform(0, .3), 1.15, gg.uniform(0, .3), gg.uniform(.35, 1.), 0.]; half = TAU / NP * ((.62 if out else .56) if not rage else (.55 if out else .49)); R_, o_ = [], A(np.sin(a_), 0, np.cos(a_))
        for pt, (t0, t1, nv) in enumerate(((0., .53, 26), (.46, 1., 32))):
            u = np.linspace(-1, 1, nu); v = np.linspace(t0, t1, nv); V_, U_ = np.meshgrid(v, u, indexing='ij'); teeth = np.interp(u, np.linspace(-1, 1, 7), teeth_); sp_ = 1 - (.55 * smooth(.45, 1., V_) if rage else 0.) * np.abs(U_) ** .8 * 0; hw = half * (1 - .10 * V_) * (1 - (.34 * smooth(.50, 1., V_) if rage else 0.))
            ridge = (1 - np.abs(U_)) * .034 * k; bnd = np.maximum(smooth(.022, .014, np.abs(V_ - .30)), smooth(.022, .014, np.abs(V_ - .80))) * .013 * k; pan = -.010 * k * smooth(.86, .78, np.abs(U_)) * smooth(.20, .28, np.abs(U_)); yy = Y0 - (Y0 - Y1) * V_ * (1 - deep_ + deep_ * teeth[None]) + (0 if out else .02) * k; r = prof(V_) + ridge + bnd + pan + (.020 if out else 0) * k - (.016 * k * smooth(.56, .46, V_) if pt else 0.); an = a_ + U_ * hw; Gp = np.stack([np.sin(an) * r, yy, np.cos(an) * r * .96], -1)
            p = sheet(Gp, .018 * k, None, stuff=STONE, col=ICE); T = np.r_[np.tile(V_.ravel(), 2), np.full(len(p.v) - 2 * nu * nv, .5 * (t0 + t1))]; T[2 * nu * nv:] = np.clip((Y0 - p.v[2 * nu * nv:, 1]) / (Y0 - Y1), 0, 1); uu = np.abs(np.r_[np.tile(U_.ravel(), 2), np.ones(len(p.v) - 2 * nu * nv)]); n = fbm(p.v, 4.); p.col = mix(mix(DEEP, ICE, .02 + .85 * T + .7 * (n - .5)), SNOW, smooth(.86, 1.04, T + .12 * (n - .5)) * .40)
            fern = smooth(.16, .05, np.abs((T * 15 - uu * 1.5 + .3 * n) % 1 - .5) * (1 + 1.5 * uu)) * smooth(1., .5, uu) * (.25 + .55 * n); band = np.maximum(smooth(.026, .016, np.abs(T - .30)), smooth(.026, .016, np.abs(T - .80))); an_ = np.arctan2(p.v[:, 0], p.v[:, 2]); cc = cracks(np.stack([an_ * .62, p.v[:, 1] * .30, 0 * an_ + i], 1), 3.4, .020 if not rage else .026, 2.) * smooth(.40, .58, fbm(p.v * A(1, .4, 1) + 21., 2.2)); p.col = mix(p.col, SNOW, np.maximum.reduce([fern * (.34 if not rage else .20), band * .40, smooth(.90, 1., uu) * .55, smooth(.05, 0, uu) * .35])); so = smooth(.60, 1.0, T + .55 * (fbm(p.v + 3., 3.4) - .5)); p.col = mix(p.col, MUD, so * .70); p.col = mix(p.col, GORE, smooth(.60, .74, fbm(p.v * A(1, .35, 1) + 11., 3.)) * smooth(.45, .80, T) * .55); p.col = p.col * (.62 + .62 * fbm(p.v + 6., 9.))[:, None]; p.col = mix(p.col, COLD, cc * (.6 if not rage else 1.)); p.glow = cc * (.05 if not rage else .20)
            rime = .62 * (1 - uu) + .75 * smooth(.80, 1., uu) + .45 * band + .75 * (fbm(p.v * A(1, .55, 1) + 4., 6.) - .5) + .22 * smooth(.55, 1., T) + .16; bits = [crust(p, np.clip(rime - cc * .9, 0, 1))]
            if pt: bits += [shard(A(np.sin(a_ + e_ * half * .5) * prof(.90), Y0 - (Y0 - Y1) * .90, np.cos(a_ + e_ * half * .5) * prof(.90) * .96), (np.sin(a_ + e_ * .3), -.10 + .5 * gg.random(), np.cos(a_ + e_ * .3)), gg.uniform(.10, .19) * k, .026 * k, 90 + i, .5) for e_ in (-1, 1)] + [shard(A(np.sin(a_ + e_ * half) * prof(.80), Y0 - (Y0 - Y1) * .815, np.cos(a_ + e_ * half) * prof(.80) * .96) + o_ * .03 * k, (0, -1, 0), gg.uniform(.05, .10) * k, .010 * k, 130 + i, .4, 6, .3, 0) for e_ in np.linspace(-.8, .8, 7)]
            for z in bits[1:]: z.col = mix(z.col * .55, MUD, .30); z.glow = z.glow * 0      # (they are of the same dirty ice, not teeth)
            M.add(join(bits), ('canhb%d' if pt else 'canh%d') % i, soft=0)
        o = sk.at('nho%d' % i); be = oldbell((.46 + .10 * (i * 5 % 4) / 3) * k, i); M.add(join([be.map(None, o - A(0, .012 * k, 0)), tube([o - o_ * .036 * k + A(0, .010 * k, 0), o - o_ * .012 * k + A(0, .014 * k, 0), o + A(0, -.004 * k, 0)], .0055 * k, 7, n=7, stuff=METAL, col=hexc('4e5a62'))]), 'nho%d' % i, soft=0)      # twelve small bells hang from its upper band
        if np.cos(a_) < .35:      # the mantle rides on the plates
            for b_, t0, t1 in (('canh', .06, .46), ('canhb', .50, .85)): f_ = lambda t: A(np.sin(a_) * (prof(t) - .030 * k), Y0 - (Y0 - Y1) * t, np.cos(a_) * (prof(t) - .030 * k) * .96); sk.shield(b_ + str(i), f_(t0), f_(t1), .080 * k)
    bn = np.arange(60) / 60 * TAU; M.add(join([tube(np.stack([np.sin(bn) * .172, 0 * bn + .012 * np.cos(bn), np.cos(bn) * .142], 1) * k + A(0, Y0 + .015 * k, 0), np.tile([.012 * k, .026 * k], (60, 1)), 10, ref=(0, 1, 0), closed=True, stuff=METAL, col=hexc('56626a'))] + [shard(A(np.sin(b_) * .172 * k, Y0 + .02 * k, np.cos(b_) * .142 * k), (np.sin(b_), .7, np.cos(b_)), .07 * k, .014 * k, i, .5, kids=1) for i, b_ in enumerate(np.arange(16) / 16 * TAU)]), 'hips', soft=0)
    # ---- six splinters that never touch the ground
    for i in range(NS): sk.add('manh%d' % i, 'root', A(np.sin(i * TAU / NS), up(1.25), np.cos(i * TAU / NS)), None, .05)
    pad(sk, M)
    for i in range(NS): o = sk.at('manh%d' % i); L_ = (.15 + .05 * (i % 3)) * k * (1. if not rage else 1.45); M.add(join([shard(o, (0, 1, 0), L_ * .6, .032 * k, 120 + i, .7, deep=.2), shard(o + A(0, .004, 0), (0, -1, 0), L_, .032 * k, 120 + i, .7, deep=.2)]), 'manh%d' % i, soft=0)
    sk.shield('root', (0, -30, -1), (0, -30, 1), 30.10)      # the ground
    for q in sk.springs:
        if q['root'].startswith('cape'): q['r'] = .08 if q['root'][4] in '123' else .15
        if q['root'].startswith('hair'): q['r'], q['stiff'], q['drag'] = .15, 2.6, .60
    return motion(h, k, sk, M, ang, name, rage)


def pose_(x=0., y=0., z=0., hip=(0, -.02, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.03, .06, 0, 0), R=(.03, -.06, 0, 0), l=(.36, .98, .20), la=(.35, -.30, .90), lp=(-.2, -.9, -.3), r=None, ra=None, rp=None, op=0., orb=(.62, 1.30, 0., 0.), curl=.22, spin=0., jaw=0., alt=0., lo=0., wa=0., wd=0., cv=0., gr=0., bo=0.):
    """One pose in units of the body. l, la, lp: left wrist, fingers, palm (the right one mirrors it unless given); op: how far the bell opens; orb: radius, height, turn of the splinters and how far they lean out; spin: turns of the whole body.
    Later spells only: alt: every other plate opens more, the rest less; lo: how far the lower halves bend out; wa, wd: the plates open towards one side (0 in front, to the left); cv: the leaves round her head fold back; gr: 1 they are still hidden in her back; bo: 1 the hands are placed as on her standing body and go where her breast goes."""
    m = lambda q: (-q[0], q[1], q[2]); return np.array([x, y, z, *hip, *hr, *head, *L, *R, *l, *la, *lp, *(r or m(l)), *(ra or m(la)), *(rp or m(lp)), op, *orb, curl, spin, jaw, alt, lo, wa, wd, cv, gr, bo], float)


def soft(go, s=.055):
    """The lean that a dance gives the trunk (Dance.push) turns over within one picture when he stops short; with long wings, or a long oar, that is a jerk of a metre. Here it swings over instead."""
    for c in go.__closure__:
        D = c.cell_contents
        if hasattr(D, 'push') and hasattr(D, 'want'): lim = lambda i, q, a, b: ndimage.gaussian_filter1d(np.clip(q * D.push[:, i], a, b), s * D.N, mode='nearest') / q; D.push = np.stack([lim(0, -.022, -.12, .12), lim(1, .030, -.16, .20)], 1)
    return go


def motion(h, k, sk, M, ang, name='trum_06', rage=False):
    m = Mover(h, .0); C = Clips(sk); now = dict(t=0., beats=[], secs=1.); pad(sk, M); OWN = {}; AX = [A(-np.cos(a_), 0, np.sin(a_)) for a_ in ang]
    for q in M.parts:      # which points hang on which bone, for things that fall or touch the ground
        w = q.w.argmax(1)
        for i in np.unique(w): OWN.setdefault(sk.names[i], []).append((q.v[w == i] - sk.pos[i])[::3 if (w == i).sum() > 60 else 1])
    OWN = {n: np.concatenate(v) for n, v in OWN.items()}; LIP = [(lambda q: q[q[:, 1] < np.quantile(q[:, 1], .30)])(OWN['canhb%d' % i]) for i in range(NP)]
    SK_ = [n for n in OWN if n.startswith('sk') and n[2:3].isdigit()]; t_ = np.linspace(.02, 1, 40); pr_ = (.150 + .175 * smooth(0, .22, t_) + .075 * t_ + .235 * t_ ** 3.2) * k - .150 * k; yy_ = (sk.at('canh0')[1] - .13) * t_; PR = np.hypot(pr_, yy_), np.arctan2(pr_, yy_)
    VD = [unit(sk.cap['vanh%d' % i][1] - sk.at('vanh%d' % i)) for i in range(NV)] if rage else []; VL = [np.linalg.norm(sk.cap['vanh%d' % i][1] - sk.at('vanh%d' % i)) for i in range(NV)] if rage else []

    def small(p, v):
        """What moves by itself: the twelve small bells ring after every blow, the earrings hang, the leaves round the head breathe and give way to raised arms."""
        t, w_ = now['t'], TAU * now['t'] / now['secs'] * max(round(now['secs'] / 2.5), 1); ring = sum(np.exp(-3.2 * (t - b)) * smooth(0, .05, t - b) for b in now['beats'] if t > b)
        for i in range(NP): p.R['nho%d' % i] = rot(AX[i], .07 + .05 * np.sin(w_ * 2 + i * 1.7) + .42 * ring * abs(np.sin(11. * t + i * 2.4)))
        for S, e in (('L', 0), ('R', 1)): G, o = p.glob('tai' + S); p.face('tai' + S, rot((0, 0, 1), .10 * np.sin(w_ + e)) @ rot((0, 1, 0), 0.))
        for i in range(len(VD)):
            d = VD[i]; ax = unit(np.cross(d, (0, 1, 0))); q = v[50] + .030 * np.sin(w_ + i * .8) + .10 * ring * np.sin(13. * t + i); g_ = v[51]; p.R['vanh%d' % i] = rot(ax, -.42 * q + np.arccos(np.clip(d[1], -1, 1)) * g_); p.t['vanh%d' % i] = A(0, -.86 * VL[i] * g_, 0) + A(d[0], 0, d[2]) * .02 * g_
        return p

    seek = [True]

    def clear(p):
        """No plate goes into the ground: where the lip would, the lower half bends out, and the upper one with it."""
        if not seek[0]: return p
        Gh, oh = p.glob('hips'); Q = np.concatenate([((OWN[n] @ G_.T + o_) - oh) @ Gh for n in SK_ for G_, o_ in [p.glob(n)]]) + sk.at('hips'); dn = sk.at('canh0')[1] - Q[:, 1]      # the dress, as it hangs now: the plates lie over it, a knee lifts them
        for i in range(NP):
            d = A(np.sin(ang[i]), 0, np.cos(ang[i])); x = Q @ d; z = np.abs(Q @ A(d[2], 0, -d[0])); ok = (z < .30 * np.maximum(x, .1)) & (x > .1); rr = x[ok] - sk.at('canh%d' % i) @ d; far_ = np.hypot(rr, dn[ok]); th = np.arctan2(rr, dn[ok]) - np.interp(far_, PR[0], PR[1]); th = th[(far_ > .25 * k) & (far_ < PR[0][-1])]
            if len(th) < 8: continue
            need = float(np.sort(th)[-3]) + .035; now_ = p.R['canh%d' % i]; have = float(Rotation.from_matrix(now_).as_rotvec() @ AX[i]); p.R['canh%d' % i] = rot(AX[i], min(max(need - have, 0.), 1.1)) @ now_
        for i in range(NP):
            a, b = 'canh%d' % i, 'canhb%d' % i; Ra, Rb = p.R[a], p.R.get(b, np.eye(3))
            def low(x): p.R[a] = rot(AX[i], .55 * x) @ Ra; p.R[b] = rot(AX[i], .75 * x) @ Rb; G, o = p.glob(b); return ((LIP[i] @ G.T)[:, 1] + o[1]).min()
            if low(0.) > .012: continue
            l_, h_ = 0., 1.4
            for _ in range(9): x = (l_ + h_) / 2; l_, h_ = (l_, x) if low(x) > .012 else (x, h_)
            low(h_)
        return p

    def arms(p, v, t=0.):
        for S, o, g in (('L', 20, 1), ('R', 29, -1)):
            w, al, pa = v[o:o + 3], unit(v[o + 3:o + 6]), unit(v[o + 6:o + 9])
            if v[52] > 0: Gc, oc = p.glob('chest'); q = float(np.clip(v[52], 0, 1)); w = w * (1 - q) + (Gc @ (w * k - sk.at('chest')) + oc) / k * q; al = unit(al * (1 - q) + Gc @ al * q); pa = unit(pa * (1 - q) + Gc @ pa * q)
            m.hand(p, S, w, (g * .80, -.45, -.50), along=al, palm=pa, curl=v[43])
        for i, a_ in enumerate(ang): p.R['canh%d' % i] = rot((-np.cos(a_), 0, np.sin(a_)), v[38] * (1. if i % 2 else .82) + v[46] * (1 if i % 2 == 0 else -.25) + v[48] * max(np.cos(a_ - v[49]), -.25)); p.R['canhb%d' % i] = rot(AX[i], v[47] - .34 * max(v[46] * (1 if i % 2 == 0 else -1), 0))
        for i in range(NS):
            a_ = i * TAU / NS + v[41]; b = 'manh%d' % i; q = A(np.sin(a_) * v[39], v[40] + .035 * np.sin(TAU * t + i * 2.1) + .10 * (i % 2), np.cos(a_) * v[39]) * k; p.t[b] = q - sk.off(b); p.R[b] = rot((np.cos(a_), 0, -np.sin(a_)), v[42]) @ rot((0, 1, 0), .4 * np.sin(TAU * t + i))
        if v[45]: p.turn('jaw', v[45])
        return small(p, v)

    def show(v, t=0.):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', *v[12:16], .18); m.leg(p, 'R', *v[16:20], .18); arms(p, v, t); m.skirts(p)
        if v[44] and not now.get('way'): p.R['root'] = rot((0, 1, 0), TAU * v[44])
        return p

    def feet(t, T, K, v):
        """Between two poses a foot that has to go elsewhere is lifted and set down, first one, then the other; it does not slide."""
        i = int(np.clip(np.searchsorted(T, t, 'right') - 1, 0, len(T) - 2)); x = (t - T[i]) / (T[i + 1] - T[i]); a, b = K[i], K[i + 1]; long_ = (T[i + 1] - T[i]) * now['secs'] > .34; first = 12 if a[1] <= b[1] else 16
        for o in (12, 16):
            q = smooth(*((.04, .54) if o == first else (.48, .98)) if long_ else (.05, .95), x); d = np.hypot(*(b[o:o + 2] - a[o:o + 2])); v[o:o + 4] = a[o:o + 4] + (b[o:o + 4] - a[o:o + 4]) * q; v[o + 2] += min(.07, .6 * d) * np.sin(PI * q)
        return v

    def play_(name, secs, keys, marks=None):
        if ONLY and name not in ONLY: return
        T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; bt = sorted(marks.values()) if marks else []; new = name.startswith('great')
        way = WAY.get(name); n = int(round(secs * 60)); V = np.array([kf(i / n, T, K) for i in range(n + 1)]); cols = [*range(12), *range(20, 44), *range(45, 53)]
        def row(t): x = np.clip(t, 0, 1) * n; i = min(int(x + 1e-6), n - 1); q = x - i; return V[i] * (1 - q) + V[i + 1] * q

        def f(t): now.update(t=t * secs, beats=bt, secs=secs, way=way); v = row(t); return clear(show(v if way else feet(t, T, K, v), t)) if new or way else show(v, t)
        go_ = soft(danced(m, f, secs, way, quick=.30)) if way else f; ends = ['mu', 'head', 'f_middle_03_L', 'f_middle_03_R', 'handL', 'handR'] + ['nho%d' % i for i in range(0, NP, 2)] + ['manh%d' % i for i in range(NS)] + ['vanh%d' % i for i in range(len(VD))]; at_ = {}; todo = range(n + 1); fc = seek
        for _ in range(8 if way else 0):      # what would be quicker than the eye starts earlier and arrives later
            fc[0] = False      # (the plates need not look for the ground here)
            for i in todo: sk.turns, sk.asked, sk.elbows, sk.bends, sk.calls, sk.was, sk.now, sk.astray, sk.short, sk.frame = {}, {}, {}, {}, {}, {}, {}, 0., (0., 0), 0; p = go_(i / n); at_[i] = np.array([p.glob(b)[1] for b in ends])
            fc[0] = True; hot = np.array([np.linalg.norm(at_[i + 1] - at_[i], axis=1).max() for i in range(n)]) > .33
            if not hot.any(): break
            w_ = np.clip(ndimage.gaussian_filter1d(ndimage.maximum_filter1d(np.r_[hot, False].astype(float), 9), 2.5), 0, 1)[:, None]; V[:, cols] = V[:, cols] * (1 - w_) + ndimage.gaussian_filter1d(V[:, cols], 2.5, axis=0) * w_; todo = np.flatnonzero(w_[:, 0] > .003)
        C.bake(name, go_, secs, False, marks=marks); now.update(way=None)
    # she skates: long glides on one edge, slow turns that grow quick, a leap only where the great bell falls
    WAY = {
        'attack1': Way().at(.32, -.05, -.12, .10).at(.74, .06, -.24, -.06).lunge(1.05, .32, 0, back=-.04, wind=.27, stay=.04).at(1.38, -.12, .20, .16).lunge(1.59, .56, 0, back=0, wind=.18, stay=.12).home(2.55),
        'attack2': Way().at(.40, -.10, -.14, -.28).spin(.50, 1.26, 1, x=.16, z=.28).spin(1.26, 2.0, 1, x=-.10, z=.46).home(2.75),
        'howl': Way().at(.42, 0, -.12).at(.88, .10, .04, .14).at(1.32, -.10, .08, -.14).at(1.76, 0, .08, 0).home(2.8),
        'attack3': Way().at(.38, .08, -.14, .20).at(.60, .12, -.22, .24).lunge(1.05, .40, -.08, back=0, a=-.12, wind=.42, stay=.08).at(1.46, -.04, .16, 0).leap(1.62, 2.02, .44, x=0, z=.58).at(2.26, 0, .56).home(3.0),
        'attack4': Way().at(.34, -.08, -.12, -.25).spin(.44, 1.18, 1, x=.08, z=.42).at(1.68, -.12, -.12, -.20).lunge(2.10, .44, .04, back=0, a=.05, wind=.40, stay=.10).home(3.0),
        'great3': Way().at(.34, 0, -.12).at(.80, -.04, -.08, -.06).at(1.05, .02, .18, .06).at(1.60, .22, .06, -.22).at(2.0, .28, .20, -.10).at(2.52, .02, -.06, .16).at(2.95, -.26, .16, .10).spin(3.05, 3.82, 1, x=0, z=.24).at(4.10, 0, .34, 0).home(5.2),
        'great4': Way().at(.36, 0, -.10).at(.74, 0, -.12).leap(.80, 1.05, .18, z=.14).at(1.70, -.16, -.02, -.10).leap(2.36, 2.70, .32, x=.14, z=.20).at(3.40, .06, -.12, .08).leap(3.94, 4.35, .62, x=0, z=.50).at(4.80, 0, .48).home(5.8),
        'great5': Way().at(.42, -.10, -.12, -.30).spin(.76, 1.68, 1, x=.28, z=.30).spin(1.68, 2.44, 1, x=-.24, z=.44).spin(2.44, 3.12, 1, x=.08, z=.24).spin(3.12, 3.78, 1, x=0, z=.14).leap(3.86, 4.15, .42, x=0, z=.36).at(4.60, 0, .34).home(5.6),
        'great6': Way().at(.79, 0, -.16).lunge(1.05, .26, 0, back=0, wind=.24).at(1.69, -.22, .06, .20).lunge(1.95, .14, .10, back=0, a=-.12, wind=.32).at(2.59, 0, .28).at(2.85, 0, -.02).at(3.49, .22, .06, -.20).lunge(3.75, .14, -.10, back=0, a=.12, wind=.32).at(4.22, 0, -.10).leap(4.30, 4.65, .40, x=0, z=.50).at(5.0, 0, .48).home(6.0),
        'great7': Way().at(.38, 0, -.10).at(.78, -.10, -.16, .22).lunge(1.05, .26, .06, back=0, a=-.20, wind=.25).at(1.78, .14, -.04, -.22).lunge(2.05, .24, -.08, back=0, a=.12, wind=.32, stay=.04).spin(2.16, 2.88, 1, x=-.02, z=.10).lunge(3.05, .36, .06, back=.02, a=-.16, wind=.14).at(3.70, 0, -.14, .10).lunge(4.05, .40, 0, back=0, wind=.30, stay=.20).home(5.4),
        'great8': Way().at(.76, .12, -.08, .16).at(1.05, -.12, .14, -.16).at(1.76, -.14, .0, -.18).at(2.05, .12, .22, .16).at(2.76, .14, .08, .18).at(3.05, -.10, .30, -.14).at(3.76, -.12, .14, -.16).at(4.05, .10, .36, .12).at(4.62, 0, .02, 0).leap(4.70, 5.05, .52, x=0, z=.48).at(5.55, 0, .46).home(6.4),
    }
    N = pose_()

    def idle(t): now.update(t=t * 5., beats=[], secs=5.); b = wave(t); s_ = wave(t, 1, .2); return show(pose_(x=-.02 + .015 * b, y=.05 * s_, z=.010 * s_, hip=(.008 * s_, -.02 - .004 * b, 0), head=(.05, .14 * wave(t, 1, .35), .03 * s_), l=(.36, .98 + .012 * b, .20), r=(-.36, .98 + .012 * wave(t, 1, -.1), .20), op=.02 + .02 * b, orb=(.62, 1.30, .30 * s_, .10 * b), curl=.24 + .05 * b), t)
    C.bake('idle', idle, 5.0)

    def goer(t, fast): b = wave(t, 2, .05); a = np.cos(TAU * t); return pose_(l=(.39, .985 + .012 * b, .185 - .03 * a) if not fast else (.40, 1.00 + .012 * b, -.06 - .03 * a), r=(-.39, .985 + .012 * b, .185 + .03 * a) if not fast else (-.40, 1.00 + .012 * b, -.06 + .03 * a), la=(.35, -.35, .85) if not fast else (.55, -.55, .35), op=.03 + .015 * b if not fast else .10 + .02 * b, orb=(.62, 1.30, 0, .1) if not fast else (.66, 1.34, .1 * a, .45))
    def go(fast, **o): now.update(t=0., beats=[], secs=1.); return lambda t: m.go(t, arms=lambda p, t, r: arms(p, goer(t, fast), t), **o)
    wv, wn, wd = 1.5, 38, 24; C.bake('walk', go(0, stride=wv * wd / 30 / k, duty=wd / wn, lift=.050, lean=.0, bob=.010, sway=.018, heel=.35, twist=.07), wn / 30)
    rv, rn, rd = 4.6, 24, 8; C.bake('run', go(1, stride=rv * rd / 30 / k, duty=rd / rn, lift=.13, lean=.20, bob=.020, sway=.008, twist=.07, run=1., heel=.70), rn / 30); sk.meta['speed'] = dict(walk=wv, run=rv)
    WL, WR = (.05, .16, 0, 0), (.05, -.16, 0, .1); IN = (-1, .05, -.1)
    # ---- spell 1, Long Pha Le: she gathers the cold wide and shuts both hands on it; then a second time, lower, over the middle
    wide_ = lambda y_, z_, x_, op, r_: pose_(x_, 0, 0, (0, -.03, -.03), (0, 0, 0), (-.10, 0, 0), WL, WR, l=(.62, y_, z_), la=(.75, .30, .60), lp=(-.45, .10, .90), op=op, orb=(r_, 1.32, .5, .6), curl=.10)
    shut = lambda x_, y_, z_, op, r_, tw, dp: pose_(x_, 0, 0, (0, -.05 - dp, .03), (0, 0, 0), (-x_ * .4, 0, 0), WL, WR, l=(.055, y_, z_), la=(-.05, .45, .90), lp=IN, op=op, orb=(r_, 1.20, tw, -.5), curl=.12)
    play_('attack1', 2.55, [(0, N), (.32, pose_(.10, 0, 0, (0, -.06, 0), (0, 0, 0), (.15, 0, 0), WL, WR, l=(.30, .94, .30), la=(.1, -.1, 1.), lp=(-.7, .6, 0), op=-.03, orb=(.50, 1.15, -.2, 0), curl=.3)), (.74, wide_(1.36, .10, -.16, .16, .86)), (.86, wide_(1.38, .08, -.18, .18, .90)), (1.05, shut(.14, 1.20, .46, .02, .44, .9, 0.)), (1.14, shut(.15, 1.19, .46, .01, .42, .95, 0.)),
        (1.36, wide_(1.46, .14, -.14, .20, .92)), (1.42, wide_(1.46, .14, -.14, .20, .92)), (1.59, shut(.34, 1.02, .50, .30, .34, 1.2, .07)), (1.72, shut(.36, 1.00, .50, .32, .33, 1.25, .08)), (2.12, pose_(.08, 0, 0, (0, -.05, .01), (0, 0, 0), (.02, 0, 0), l=(.26, 1.02, .32), la=(.1, .0, 1.), lp=(-.8, -.4, -.2), op=.10, orb=(.56, 1.26, .5, .1))), (2.55, N)], dict(strike=1.05, strike2=1.59))
    # ---- spell 2, Bao Tuyet Mu: arms wide, she turns like a bell that is swung; the wind goes across, then along
    fly = lambda s_, tilt, op, up_: pose_(-.06, 0, tilt, (0, .0, 0), (0, 0, 0), (-.12, 0, 0), (.0, .02, .03, .5), (.0, -.02, .03, .5), l=(.66, 1.30 + up_, .10), la=(.95, .20, .15), lp=(.1, -.8, .6), r=(-.66, 1.30 - up_, .10), ra=(-.95, .10, .15), rp=(-.1, -.8, .6), op=op, orb=(.85, 1.35, -PI * s_, .8), curl=.06, spin=s_)
    play_('attack2', 2.75, [(0, N), (.42, pose_(.12, -.45, 0, (0, -.09, 0), (0, -.10, 0), (.10, .3, 0), WL, WR, l=(.14, 1.10, .40), la=(-.7, .2, .6), lp=(-.3, -.8, -.4), op=.10, orb=(.48, 1.20, -.4, 0), curl=.3, spin=-.07)), (.62, fly(.17, .02, .12, .02)), (.84, fly(.59, .05, .36, .05)), (1.05, fly(1.00, .06, .46, .08)), (1.24, fly(1.32, .0, .40, .0)), (1.46, fly(1.68, -.04, .42, -.05)), (1.65, fly(2.0, -.06, .50, -.08)), (1.84, fly(2.08, -.02, .36, -.03)), (2.25, pose_(.05, 0, 0, (0, -.06, 0), (0, 0, 0), (.08, 0, 0), l=(.42, 1.06, .24), op=.10, orb=(.70, 1.30, -TAU, .2), spin=2.01)), (2.75, pose_(spin=2., orb=(.62, 1.30, -TAU, 0.)))], dict(strike=1.05, strike2=1.65))
    # ---- howl: head back, the whole bell of ice opens and rings
    ro = lambda e_, op: pose_(-.22, 0, .03 * e_, (0, -.02, -.02), (0, 0, 0), (-.42, .10 * e_, 0), WL, WR, l=(.60, 1.42, .06), la=(.6, .75, .25), lp=(-.3, .5, .8), op=op, orb=(.95, 1.50, .4 + .1 * e_, .7), curl=.35, jaw=.34)
    play_('howl', 2.8, [(0, N), (.42, pose_(.30, 0, 0, (0, -.12, .02), (0, 0, 0), (.35, 0, 0), WL, WR, l=(.16, 1.02, .34), la=(-.4, .3, .8), lp=(-.6, .3, -.6), op=.12, orb=(.46, 1.10, -.3, -.2), curl=.7)), (.88, ro(1, .50)), (1.10, ro(-1, .34)), (1.32, ro(1, .50)), (1.54, ro(-1, .34)), (1.76, ro(.5, .46)), (2.25, pose_(.08, 0, 0, (0, -.05, 0), (0, 0, 0), (.10, 0, 0), op=.08, l=(.40, 1.04, .22))), (2.8, N)])
    play_('hit', .6, [(0, N), (.14, pose_(-.16, .22, .06, (0, -.04, -.05), (-.04, .08, 0), (.16, -.25, .10), (.03, .06, 0, 0), (.05, -.14, 0, .2), l=(.42, 1.12, .20), la=(.4, .5, .8), op=.14, orb=(.72, 1.34, .1, .4), curl=.5)), (.6, N)])
    # ==== the six later spells (crowns.gd, crowns2.gd): the first blow falls at 1.05 s
    mk = lambda q: {'strike' + (str(i + 1) if i else ''): t for i, t in enumerate(q)}; ST = dict(L=(.05, .15, 0, 0), R=(.05, -.15, 0, .05)); mir = lambda q: (-q[0], q[1], q[2])
    G = lambda x_=0., **q: pose_(**{**dict(x=x_, hip=(0, -.05, 0), head=(-x_ * .4 - .05, 0, 0), curl=.14, **ST), **q}); END = lambda **q: G(.06, **{**dict(l=(.38, 1.04, .26), la=(.25, -.05, .95), lp=(-.5, -.8, -.2), op=.08, curl=.2), **q})
    FRONT = dict(la=(.05, .95, .35), lp=(-.1, -.25, 1)); WIDE = dict(la=(.85, .45, .30), lp=(-.1, .35, .95)); HIGH = dict(la=(.10, .97, .15), lp=(-.55, -.05, .85)); DOWN = dict(la=(.10, -.25, .95), lp=(-.1, -1, -.2))
    # 3, mirrors: six panes rise round one, and with every blow she turns them, so that the light runs another way; her splinters turn with them
    PI3 = PI / 3; P3 = [lambda s=0.: G(.10, y=.06, l=(.27, 1.26, .50 + s), r=(-.27, 1.26, .50 + s), **FRONT, orb=(.98, 1.30, PI3, .1), op=.10, wa=.32, wd=0.),
        lambda s=0.: G(.08, y=-.34, hr=(0, -.10, 0), head=(-.10, .34, 0), l=(-.06 - s, 1.30, .46), la=(-.55, .75, .35), lp=(-.45, -.25, .85), r=(-.52 - s, 1.16, .26), ra=(-.75, .45, .45), rp=(.2, .1, 1), orb=(.98, 1.34, 2 * PI3, .5), op=.10, wa=.34, wd=-1.4),
        lambda s=0.: G(.04, y=.34, hr=(0, .10, 0), head=(-.12, -.30, 0), l=(.52 + s, 1.50, .24), la=(.65, .70, .35), lp=(-.2, .1, 1), r=(.10 + s, 1.08, .47), ra=(.65, .55, .50), rp=(.45, -.25, .85), orb=(.98, 1.38, 3 * PI3, -.4), op=.10, wa=.34, wd=1.4),
        lambda s=0.: G(-.06, l=(.60 + s, 1.34, .24), **{**WIDE, 'lp': (.1, .0, 1)}, orb=(1.08, 1.42, 4 * PI3, .7), op=.40)]
    CK = lambda i, **q: G(.0, **{**dict(l=(.20, 1.24, .28), la=(-.10, .90, .35), lp=(-.55, .0, .8), y=(.10, .12, -.12, .0)[i], orb=(.70, 1.28, i * PI3 + .15, .0), op=.02, hip=(0, -.08, -.01)), **q})
    st = [(0, N), (.34, G(.16, l=(.14, 1.06, .34), la=(-.2, .2, .9), lp=(-.6, .7, 0), orb=(.48, 1.05, -.3, -.2), op=.0, hip=(0, -.10, 0))), (.78, G(-.10, l=(.50, 1.52, .20), **WIDE, orb=(.95, 1.50, .1, .3), op=.22)), (.90, CK(0))]
    for i, b_ in enumerate((1.05, 2.00, 2.95, 3.90)): st += [(b_, P3[i]()), (b_ + .16, P3[i](.03))] + ([(b_ + .50, P3[i](.02)), (b_ + .76, CK(i + 1))] if i < 3 else [])
    play_('great3', 5.2, st + [(4.30, P3[3](.02)), (4.76, END(orb=(.70, 1.32, TAU - .2, .1))), (5.2, pose_(orb=(.62, 1.30, TAU, 0.)))], mk([1.05, 2.00, 2.95, 3.90]))
    # 4, shelter: three strokes of the great bell; she herself is the bell: the plates rise, stand still, and shut
    UPP = lambda e=0., **q: G(-.14, **{**dict(z=.03 * e, hip=(0, .0, -.03), head=(-.18, .06 * e, 0), L=(.05, .15, 0, 0), R=(.05, -.15, 0, 0), l=(.34, 1.74, .12), **HIGH, op=.62, lo=-.10, orb=(1.00, 1.72, .5, .5), cv=.7), **q})
    SHUT = lambda d=0., **q: G(.26 + .06 * d, **{**dict(hip=(0, -.14 - .05 * d, .05), head=(-.34, 0, 0), l=(.24, .90 - .05 * d, .50), **DOWN, op=-.05, lo=-.04, orb=(.62, .75, 1.1, -.4), cv=-.25), **q})
    st = [(0, N), (.36, G(.12, l=(.22, .92, .36), la=(0, -.2, 1), lp=(-.8, .5, 0), op=.02, orb=(.52, 1.05, -.2, 0)))]
    HOW = [({}, {}), (dict(l=(.62, 1.44, .06), **WIDE, y=-.12), dict(l=(.10, 1.02, .50), la=(-.35, .10, .95), lp=(-.75, -.6, -.1), y=.05)), (dict(l=(.20, 1.80, .10), x=-.18, op=.78, L=(.05, .15, 0, .35), R=(.05, -.15, 0, .35), hip=(0, .03, -.03)), dict(l=(.30, .66, .54), R=(.05, -.22, 0, .55), hip=(0, -.29, .06), x=.36, head=(-.44, 0, 0), op=.0))]
    for i, b_ in enumerate((1.05, 2.70, 4.35)):
        up_, dn = HOW[i]; wait = b_ - .30 if i == 0 else b_ - .62; st += [(wait, UPP(1., **up_)), (b_ - (.14 if i < 2 else .19), UPP(-1., **{**up_, 'x': up_.get('x', -.14) - .04})), (b_, SHUT(0., **dn)), (b_ + .12, SHUT(.6, **{**dn, 'op': .13, 'lo': .05})), (b_ + .26, SHUT(.7, **{**dn, 'op': -.02})), (b_ + .42, SHUT(.5, **{**dn, 'op': .06}))]
        if i < 2: st += [(b_ + .74, G(.05, l=(.36, 1.12, .30), la=(.2, .3, .9), lp=(-.5, .5, .4), op=.14, orb=(.76, 1.10, .9, .1)))]
    play_('great4', 5.8, st + [(5.24, END(orb=(.66, 1.20, .5, .1))), (5.8, N)], mk([1.05, 2.70, 4.35]))
    # 5, skates: she dances on the ice, slow and wide at first, then ever faster and closer; at last she stands still and the bell falls to
    AIR = lambda s_, a, **q: G(**{**dict(x=.10 * (1 - a), hr=(.16 * (1 - a), 0, 0), hip=(0, .02, 0), head=(-.20 * (1 - a) - .06, .10, 0), L=(.0, .02, .035, .45), R=(-.02, -.42 * (1 - a) - .04, .06 + .30 * (1 - a), .75 - .25 * a), l=(.62 - .44 * a, 1.36 + .42 * a, .16), la=(.95 - .9 * a, .15 + .8 * a, .20), lp=(-.1 - .4 * a, -.9 + .9 * a, .4), r=(-.66 + .48 * a, 1.20 + .58 * a, -.02 + .16 * a), ra=(-.95 + .9 * a, .10 + .85 * a, -.05), rp=(.1 + .4 * a, -.9 + .9 * a, .3), curl=.08, op=.16 + .34 * np.sin(PI * min(a * .8 + .1, 1)), lo=.10, orb=(1.02 - .40 * a, 1.20 + .30 * a, 0., .7), spin=s_), **q})
    T5 = np.linspace(1.05, 3.62, 14); a5 = (T5 - 1.05) / 2.57; st = [(0, N), (.42, G(.14, y=-.40, hip=(0, -.10, 0), hr=(0, -.10, 0), head=(-.10, .34, 0), l=(.10, 1.14, .42), la=(-.7, .15, .7), lp=(-.3, -.9, -.2), r=(-.58, 1.06, -.04), ra=(-.9, -.1, .2), rp=(.1, -.9, .3), spin=-.05, op=.06)), (.74, AIR(.03, 0.))]
    SP = lambda a: .17 + 1.35 * a + 2.48 * a * a      # turns: 4 when the last ring of ice springs up
    st += [(t, AIR(SP(a), a ** 1.2)) for t, a in zip(T5, a5)] + [(3.80, G(-.12, l=(.24, 1.80, .10), **HIGH, L=(.03, .10, 0, .30), R=(.03, -.10, 0, .30), hip=(0, .03, -.02), op=.60, orb=(.80, 1.75, 0., .4), spin=4.0, cv=.6)), (4.00, G(-.17, l=(.26, 1.83, .08), **HIGH, L=(.05, .15, 0, .30), R=(.05, -.15, 0, .30), hip=(0, .03, -.03), op=.74, lo=-.1, orb=(.90, 1.80, .2, .5), spin=4., cv=.7)), (4.15, SHUT(.6, spin=4., orb=(.60, .75, .5, -.4))), (4.28, SHUT(.8, spin=4., op=.14, orb=(.62, .75, .6, -.4))), (4.46, SHUT(.8, spin=4., op=.0, orb=(.62, .76, .6, -.3))), (5.00, END(spin=4., orb=(.64, 1.15, .3, 0.))), (5.6, pose_(spin=4.))]
    play_('great5', 5.6, st, mk([1.05, 1.65, 2.25, 2.85, 3.45, 4.15]))
    # 6, hailstorm: she calls a row of ice from each of the four winds, with the hand on that side; the last time with both
    W4 = [(lambda b=0., **q: G(-.16 + b * .02, l=(.30, 1.62, -.02), la=(.15, .85, -.45), lp=(-.1, .3, .95), hip=(0, -.03, -.05), op=.12, wa=.30, wd=PI, orb=(.95, 1.60, 0., .6), **q), lambda b=0., **q: G(.20, l=(.22, 1.12, .54), la=(.0, .05, 1), lp=(-.1, -1, .1), hip=(0, -.09, .05), op=.04, wa=.38, wd=0., orb=(.72, 1.10, .5, -.5), **q)),
        (lambda b=0., **q: G(.0, y=.42, z=-.06, hr=(0, .10, 0), head=(-.10, -.34, 0), l=(.64, 1.42, .02), la=(.9, .35, .1), lp=(-.1, .4, .9), r=(-.36, 1.00, .28), ra=(-.2, 0, 1), rp=(.6, -.8, 0), op=.06, wa=.44, wd=1.5, orb=(.95, 1.40, .8, .6), **q), lambda b=0., **q: G(.12, y=-.36, z=.07, hr=(0, -.10, 0), head=(-.16, .32, 0), l=(-.02, 1.16, .52), la=(-.65, .05, .75), lp=(-.55, -.55, -.6), r=(-.50, 1.02, .06), ra=(-.6, -.3, .6), rp=(.4, -.9, 0), op=.06, wa=.42, wd=-1.5, orb=(.74, 1.12, 1.6, -.4), **q)),
        (lambda b=0., **q: G(.24, l=(.24, 1.08, .56), la=(.05, .1, 1), lp=(-.2, 1, .1), hip=(0, -.12, .06), head=(-.32, 0, 0), op=.04, wa=.36, wd=0., orb=(.80, 1.00, 2.0, -.5), **q), lambda b=0., **q: G(-.16, l=(.34, 1.40, .10), la=(-.05, .95, -.1), lp=(-.2, .25, -.95), hip=(0, -.04, -.06), op=.10, wa=.42, wd=PI, orb=(.78, 1.55, 2.6, .5), curl=.7, **q)),
        (lambda b=0., **q: G(.0, y=-.42, z=.06, hr=(0, -.10, 0), head=(-.10, .34, 0), r=(-.64, 1.42, .02), ra=(-.9, .35, .1), rp=(.1, .4, .9), l=(.36, 1.00, .28), la=(.2, 0, 1), lp=(-.6, -.8, 0), op=.06, wa=.44, wd=-1.5, orb=(.95, 1.40, 3.2, .6), **q), lambda b=0., **q: G(.12, y=.36, z=-.07, hr=(0, .10, 0), head=(-.16, -.32, 0), r=(.02, 1.16, .52), ra=(.65, .05, .75), rp=(.55, -.55, -.6), l=(.50, 1.02, .06), la=(.6, -.3, .6), lp=(-.4, -.9, 0), op=.06, wa=.42, wd=1.5, orb=(.74, 1.12, 4.0, -.4), **q)),
        (lambda b=0., **q: G(-.20, l=(.40, 1.76, .02), la=(.25, .95, -.1), lp=(-.2, .1, .95), hip=(0, .0, -.05), op=.50, orb=(.98, 1.60, 5.1, .6), cv=.6, **q), lambda b=0., **q: G(.28, l=(.28, .97, .60), **DOWN, hip=(0, -.18, .06), head=(-.38, 0, 0), op=.14, lo=.12, orb=(.66, .80, 5.6, -.5), **q))]
    st = [(0, N), (.40, END(orb=(.70, 1.35, -.2, .2)))]
    for i, b_ in enumerate((1.05, 1.95, 2.85, 3.75, 4.65)): st += [(b_ - .26, W4[i][0]()), (b_ - (.12 if i < 4 else .17), W4[i][0](1.)), (b_, W4[i][1]()), (b_ + .22, W4[i][1](1.))]
    play_('great6', 6.0, st + [(4.98, W4[4][1]()), (5.50, END(orb=(.66, 1.20, TAU - .1, .1))), (6.0, pose_(orb=(.62, 1.30, TAU, 0.)))], mk([1.05, 1.95, 2.85, 3.75, 4.65]))
    # 7, lattice: one hand draws the bar that lies, the other the bar that stands; each time the hands change
    def LA(i, e):
        """i: which of the four; e: 0 drawn back, 1 struck."""
        s_ = 1 if i % 2 == 0 else -1; hi = 1.70 - .06 * i; a = dict(hi=(.34, hi, .16), hia=(.10, .97, .1), hip_=(-.5, -.1, .85), lo_=(.56, 1.16 - .06 * i, .14), loa=(.85, .1, .5), lop=(-.1, -.95, .2)) if e == 0 else dict(hi=(.14, .86 - .05 * i, .54), hia=(.0, -.15, 1), hip_=(-1, -.1, .0), lo_=(-.10, 1.20 - .06 * i, .50), loa=(-.75, .05, .65), lop=(-.25, -.95, -.2))
        A_, B_ = (a['hi'], a['hia'], a['hip_']), (a['lo_'], a['loa'], a['lop']); lf, rt = (B_, tuple(mir(z) for z in A_)) if s_ > 0 else (A_, tuple(mir(z) for z in B_))      # first the right hand comes down, the left one goes across
        return G(-.10 if e == 0 else .20, y=(.26 if e == 0 else -.20) * s_, z=(.05 if e == 0 else -.03) * s_, hr=(0, (.06 if e == 0 else -.05) * s_, 0), hip=(0, -.03 if e == 0 else -.11 - .02 * i, -.03 if e == 0 else .05), head=(-.12 if e == 0 else -.30, (-.20 if e == 0 else .18) * s_, 0), l=lf[0], la=lf[1], lp=lf[2], r=rt[0], ra=rt[1], rp=rt[2], curl=.08, op=.20 if e == 0 else .0, alt=0. if e == 0 else .24 * s_, orb=(.95 if e == 0 else .74, 1.45 if e == 0 else 1.00, .5 * i + .25 * e, .5 if e == 0 else 1.45), cv=.3 if e == 0 else 0.)
    st = [(0, N), (.38, END(orb=(.66, 1.3, .0, .2)))]
    for i, b_ in enumerate((1.05, 2.05, 3.05)): st += [(b_ - .28, LA(i, 0)), (b_ - .13, LA(i, 0)), (b_, LA(i, 1)), (b_ + .30, LA(i, 1))]
    X_ = lambda e, **q: G(.02 if e < 1 else -.12, **{**dict(l=(-.10, 1.30, .46), la=(-.55, .75, .35), lp=(-.6, -.3, -.7), r=(.10, 1.22, .50), ra=(.55, .75, .35), rp=(.6, -.3, -.7), hip=(0, -.10, .02), op=.02, orb=(.60, 1.25, 1.7, .0)), **q}) if e < 1 else G(-.12, **{**dict(l=(.62, 1.02, .24), la=(.85, -.25, .45), lp=(.1, -.6, .8), hip=(0, -.05, -.02), op=.10, alt=.40, orb=(1.05, 1.25, 2.0, 1.45)), **q})
    play_('great7', 5.4, st + [(3.68, X_(0)), (3.91, X_(0, x=.05, hip=(0, -.13, .02))), (4.05, X_(1)), (4.20, X_(1, l=(.64, 1.02, .22))), (4.50, X_(1, alt=.32)), (4.95, END(orb=(.70, 1.30, 1.9, .3))), (5.4, pose_(orb=(.62, 1.30, TAU / 6 * 2, 0.)))], mk([1.05, 2.05, 3.05, 4.05]))
    # 8, plates: the twelve plates of her bell: every other one flies up and strikes, then the ones between; her hands ring them, once on each side, at last both
    PL = lambda i, e, **q: (lambda s_: G(**{**dict(x=-.10 if e == 0 else .16, z=(.10 if e == 0 else -.10) * s_, y=(-.14 if e == 0 else .14) * s_, hip=(-.05 * s_ if e == 0 else .05 * s_, -.02 if e == 0 else -.11, 0), head=(-.10 if e == 0 else -.26, .10 * s_, (-.05 if e == 0 else .05) * s_), curl=.10, op=.02 if e == 0 else .22, alt=0. if e == 0 else .46 * s_, lo=.0, orb=(.80, 1.60 if e == 0 else .95, .52 * i + .3 * e, .2), cv=.3 if e == 0 else -.1), **(dict(l=(.48, 1.66, .12), la=(.3, .93, .15), lp=(-.3, -.2, .9), r=(-.42, 1.00, .22), ra=(-.4, -.4, .8), rp=(.3, -.9, 0)) if s_ > 0 and e == 0 else dict(l=(.54, .96, .36), la=(.35, -.25, .9), lp=(.0, -1, -.1), r=(-.58, 1.28, .10), ra=(-.85, .45, .3), rp=(.1, .3, .95)) if s_ > 0 else dict(r=(-.48, 1.66, .12), ra=(-.3, .93, .15), rp=(.3, -.2, .9), l=(.42, 1.00, .22), la=(.4, -.4, .8), lp=(-.3, -.9, 0)) if e == 0 else dict(r=(-.54, .96, .36), ra=(-.35, -.25, .9), rp=(.0, -1, -.1), l=(.58, 1.28, .10), la=(.85, .45, .3), lp=(-.1, .3, .95))), **q}))(1 if i % 2 == 0 else -1)
    st = [(0, N), (.38, END(orb=(.70, 1.35, -.1, .1)))]
    for i, b_ in enumerate((1.05, 2.05, 3.05, 4.05)): st += [(b_ - .30, PL(i, 0)), (b_ - .13, PL(i, 0, op=-.03)), (b_, PL(i, 1)), (b_ + .16, PL(i, 1)), (b_ + .42, PL(i, 1, alt=.26 * (-1) ** i, op=.12))]
    play_('great8', 6.4, st + [(4.72, UPP(0., op=.05, orb=(.95, 1.70, 2.2, .4))), (4.92, UPP(0., op=-.02, x=-.18, orb=(.98, 1.74, 2.3, .5))), (5.05, SHUT(.3, op=.20, alt=.46, l=(.50, .88, .40), orb=(.90, .80, 2.6, .9))), (5.22, SHUT(.5, op=.20, alt=.45, l=(.51, .87, .40), orb=(.90, .80, 2.6, .9))), (5.50, SHUT(.2, op=.12, alt=.30, l=(.48, .90, .38), orb=(.84, .90, 2.5, .6))), (5.95, END(orb=(.68, 1.22, 2.2, .1))), (6.4, pose_(orb=(.62, 1.30, TAU / 6 * 2, 0.)))], mk([1.05, 2.05, 3.05, 4.05, 5.05]))

    # her ordinary blows: she comes past on one edge and rakes with the right hand, springs, and the bell falls; and a turn with the plates flung out like blades, a glide back, and both hands driven forward with the ice before them
    RAKE = lambda q, **o: G(-.04 + .26 * q, **{**dict(y=-.55 + 1.0 * q, z=.06 - .12 * q, hr=(0, -.12 + .24 * q, 0), hip=(0, -.08 - .07 * q, .04 * q), head=(-.08 - .10 * q, .42 - .75 * q, 0), r=(-.60 + .70 * q, 1.56 - .56 * q, .02 + .50 * q), ra=(-.55 + .95 * q, .75 - .95 * q, -.15 + .95 * q), rp=(.1 + .4 * q, .1 - .4 * q, .95), l=(.30 + .26 * q, 1.12 - .10 * q, .36 - .40 * q), la=(.1 + .5 * q, -.2, .9 - .9 * q), lp=(-.5, -.8, 0), curl=.10, op=.04 + .16 * q, wa=.30 * q, wd=1.4, orb=(.60 + .30 * q, 1.35, .3 + 1.0 * q, .6)), **o})
    play_('attack3', 3.0, [(0, N), (.38, RAKE(.25, r=(-.40, 1.10, .20), ra=(-.5, .1, .8), op=.02)), (.80, RAKE(0.)), (.93, RAKE(.42)), (1.05, RAKE(.88)), (1.18, RAKE(1.1)), (1.48, G(.18, hip=(0, -.14, 0), l=(.28, .98, .40), la=(.0, .1, 1), lp=(-.7, .5, 0), op=.02, orb=(.56, 1.0, 1.4, -.1))), (1.78, UPP(0.)), (1.90, UPP(0., x=-.20, op=.72)), (2.03, SHUT(.3)), (2.16, SHUT(.7, op=.15, lo=.05)), (2.34, SHUT(.5, op=.0)), (2.62, END(orb=(.64, 1.15, 1.0, 0.))), (3.0, N)], mk([1.05, 2.03]))
    FL = lambda q, **o: G(-.05, **{**dict(z=.05 * q, L=(.0, .02, .02, .35), R=(.0, -.06, .02, .35), l=(.66, 1.26 + .10 * q, .06), la=(.95, .15, .15), lp=(.1, -.8, .6), r=(-.66, 1.26 - .04 * q, .06), ra=(-.95, .10, .15), rp=(-.1, -.8, .6), op=.14 + .48 * q, lo=.10 * q, orb=(.70 + .25 * q, 1.30, -1.6 * q, .8), curl=.06), **o}); DRAW = lambda q=0., **o: G(.02, **{**dict(y=-.42, hr=(0, -.10, 0), hip=(-.02, -.13 - .03 * q, -.05), head=(-.06, .38, 0), l=(-.02, 1.02, .42), la=(-.55, .25, .8), lp=(-.5, -.2, -.8), r=(-.44, 1.00, .12), ra=(.15, .2, .95), rp=(.4, .3, .8), op=.0, orb=(.50, 1.10, -2.2, -.3), curl=.35), **o})
    play_('attack4', 3.0, [(0, N), (.34, DRAW(0., orb=(.52, 1.20, -.3, 0.), hip=(0, -.08, 0))), (.72, FL(.35)), (1.05, FL(1.)), (1.20, FL(.85)), (1.58, DRAW(0.)), (1.86, DRAW(1.)), (2.10, G(.24, y=.10, l=(.13, 1.22, .56), r=(-.13, 1.18, .56), **{**FRONT, 'la': (.05, .75, .6)}, hip=(0, -.14, .07), head=(-.26, 0, 0), op=.06, wa=.46, wd=0., orb=(.62, 1.20, -3.1, 1.3))), (2.28, G(.26, y=.10, l=(.14, 1.20, .57), r=(-.14, 1.16, .57), **{**FRONT, 'la': (.05, .75, .6)}, hip=(0, -.15, .07), head=(-.26, 0, 0), op=.06, wa=.40, wd=0., orb=(.64, 1.20, -3.0, 1.2))), (2.68, END(orb=(.62, 1.25, -2.4, .1))), (3.0, pose_(orb=(.62, 1.30, -TAU / 6 * 2, 0.)))], mk([1.05, 2.10]))
    # ==== down, and up again
    slerp = lambda R0, R1, q: R0 @ Rotation.from_rotvec(Rotation.from_matrix(R0.T @ R1).as_rotvec() * q).as_matrix()
    def align(a, b): ax = np.cross(a, b); n_ = np.linalg.norm(ax); return rot(ax / n_, np.arctan2(n_, a @ b)) if n_ > 1e-7 else np.eye(3)
    def twin(p): q = copy.copy(p); q.R, q.t, q.hold = dict(p.R), dict(p.t), dict(p.hold); return q
    def mixp(a, b, q):
        if q <= 0: return a
        if q >= 1: return b
        for n in set(a.R) | set(b.R): a.R[n] = slerp(a.R.get(n, np.eye(3)), b.R.get(n, np.eye(3)), q)
        for n in set(a.t) | set(b.t): a.t[n] = np.asarray(a.t.get(n, np.zeros(3))) * (1 - q) + np.asarray(b.t.get(n, np.zeros(3))) * q
        return a
    def chain_(n):
        i = sk.parent[sk.i(n)]; out = []
        while i >= 0: out.append(sk.names[i]); i = sk.parent[i]
        return out
    UND = {b: [n for n in OWN if n == b or b in chain_(n)] for b in ['canh%d' % i for i in range(NP)] + ['manh%d' % i for i in range(NS)] + ['mu'] + ['vanh%d' % i for i in range(len(VD))]}
    lowest = lambda p, b: min((lambda G1, o: ((OWN[n] @ G1.T)[:, 1] + o[1]).min())(*p.glob(n)) for n in UND[b])
    def put(p, b, G1, o): p.face(b, G1); Gr, r0 = p.up(b); p.t[b] = Gr.T @ (o - r0) - sk.off(b)
    free_ = {}
    def drop(p, b, t, t0, T, to, G1):
        """A part comes loose at t0: it falls, turns to G1 within T and lies where it meets the ground."""
        if t < t0 or b not in free_: return
        G0, o0 = free_[b]; x = np.clip((t - t0) / T, 0, 1); s_ = t - t0; to = A(*to) * k; cur = p.glob(b); G1_ = slerp(G0, G1, x ** 1.4); o = A(o0[0] + (to[0] - o0[0]) * x, max(o0[1] - 6.0 * s_ * s_, -3.), o0[2] + (to[2] - o0[2]) * x); c = smooth(0, .10, s_); G1_, o = slerp(cur[0], G1_, c), cur[1] * (1 - c) + o * c
        if b.startswith('canh'): j = b[4:]; p.R['canhb' + j] = rot(AX[int(j)], -.16 * smooth(0, T, s_)) @ slerp(p.R['canhb' + j], np.eye(3), smooth(0, T, s_)); p.R['nho' + j] = rot(AX[int(j)], .10 + .12 * np.exp(-3 * s_) * np.sin(12 * s_))
        put(p, b, G1_, o); lo = lowest(p, b)
        if lo < .004: put(p, b, G1_, o - A(0, lo - .004, 0))
    def lay(p):
        """The dress spreads on the floor, and the mantle lies on from where it meets it."""
        for i in range(6):
            q_ = (i + .5) / 6 * TAU; d = A(np.sin(q_), 0, np.cos(q_))
            for b, L_ in (('sk%da' % i, None), ('sk%db' % i, max(sk.at('sk%db' % i)[1] - .03, .12))):
                G1, o = p.glob(b); e_ = G1 @ (sk.off('sk%db' % i) if L_ is None else A(0, -L_, 0)); L_ = np.linalg.norm(e_); r_ = (.12 if b[-1] == 'a' else .11) + .08 * (abs(d[2]) > .5)
                if o[1] + e_[1] < r_: h1 = np.arcsin(np.clip((r_ - o[1]) / L_, -1, .8)); hz = unit(A(e_[0], 0, e_[2]) + .25 * L_ * d); p.face(b, align(unit(e_), hz * np.cos(h1) + A(0, np.sin(h1), 0)) @ G1)
        for b in ['sk%d%s' % (i, c_) for i in range(6) for c_ in 'ab']:      # and no point of it goes into the floor
            G1, o = p.glob(b); y_ = lambda R_: ((OWN[b] @ R_.T)[:, 1] + o[1]).min()
            fl = .11 if b[-1] == 'a' else .18 if b[2] in '051' else .15      # the lower ones swing, and their weight pulls them down from here
            if y_(G1) > fl: continue
            e_ = G1 @ A(0, -1, 0); ax = unit(np.cross(unit(A(e_[0], .02, e_[2])), (0, 1, 0))); l_, h_ = 0., 1.5
            for _ in range(9): x = (l_ + h_) / 2; l_, h_ = (l_, x) if y_(rot(ax, x) @ G1) > fl else (x, h_)
            p.face(b, rot(ax, h_) @ G1)
        TIP = {q['end']: q['tip'] for q in sk.springs}
        for n_ in sk.names:
            if n_.startswith(('cape', 'hair')) and n_[-2] == '_':      # (.24: they are heavy, too)
                kids = [j for j, pa in enumerate(sk.parent) if pa == sk.i(n_)]; e0 = sk.pos[kids[0]] - sk.at(n_) if kids else A(*TIP[n_]); G1, o = p.glob(n_); e_ = G1 @ e0; L_ = np.linalg.norm(e_)
                if o[1] + e_[1] < .24: h1 = np.arcsin(np.clip((.24 - o[1]) / L_, -1, .8)); d = o - p.glob('chest')[1]; hz = unit(A(e_[0], 0, e_[2]) + .5 * L_ * unit(A(d[0], 0, d[2]))); p.face(n_, align(unit(e_), hz * np.cos(h1) + A(0, np.sin(h1), 0)) @ G1)
        return p

    STR_ = pose_(-.22, .14, .05, (0, -.05, -.06), (-.04, .06, 0), (-.14, -.2, .08), (.03, .06, 0, 0), (.05, -.16, .02, .25), l=(.48, 1.26, .22), la=(.4, .8, .5), lp=(-.2, .1, 1), op=.26, orb=(.90, 1.45, .1, .8), curl=.5, jaw=.2)
    MID = pose_(.12, -.05, -.03, (0, -.20, -.02), (0, 0, 0), (-.02, .1, .08), (.05, .16, .01, 0), (.05, -.24, .02, .45), l=(.34, 1.00, .36), la=(.1, .1, 1), lp=(-.7, -.6, 0), op=.12, orb=(.80, 1.10, .25, .6), curl=.35)
    # phase: she sinks and the bell shuts round her, both hands on the small bell in her breast; it rings; at 1.3 s the ice springs open and she stands up in it
    HUG = dict(l=(.125, 1.33, .275), la=(-.80, .50, .10), lp=(-.15, .0, -1), r=(-.115, 1.28, .285), ra=(.80, .42, .10), rp=(.15, .0, -1), bo=1.); SHELL = lambda d=0., **q: pose_(**{**dict(x=.34 + d, hip=(0, -.40 - d * .3, .0), hr=(.04, 0, 0), head=(.10 + d, .0, 0), L=(.05, .20, 0, 0), R=(.05, -.30, 0, 1.0), op=-.02, orb=(.50, .95, .7, -.2), curl=.30, **HUG), **q})
    BLOW = lambda d=0., **q: pose_(**{**dict(x=-.24 + d, hip=(0, .0, -.02), head=(-.26, .0, 0), L=(.05, .15, 0, .25), R=(.05, -.15, 0, .25), l=(.62, 1.60, .10), **WIDE, op=.85, lo=.05, orb=(1.10, 1.70, 1.6, .8), curl=.10, jaw=.22), **q})
    PK = [(0, N), (.18, STR_), (.46, MID), (.84, SHELL()), (.96, SHELL(.05, orb=(.47, .95, .8, -.2))), (1.08, SHELL(.01, op=.03, orb=(.50, .95, .9, -.2))), (1.20, SHELL(.07, op=-.03, orb=(.45, .95, 1.0, -.2))), (1.30, SHELL(.04, op=.04, orb=(.50, 1.0, 1.05, -.1), gr=1.)), (1.52, BLOW(.05, l=(.52, 1.40, .24), hip=(0, -.12, .0), op=.62, gr=.15, cv=.4)), (1.68, BLOW(cv=1.)), (1.84, BLOW(.04, op=.66, z=.03, cv=.3)), (2.02, BLOW(.08, op=.60, z=-.02, L=ST['L'], R=ST['R'], l=(.60, 1.46, .14), cv=.4, jaw=.08)), (2.4, N)]
    TP, KP = [q / 2.4 for q, _ in PK], [v for _, v in PK]
    def phase(t): now.update(t=t * 2.4, beats=[.96, 1.20, 1.45], secs=2.4); v = kf(t, TP, KP); return clear(lay(show(feet(t, TP, KP, v), t)))
    C.bake('phase', phase, 2.4, False)

    # die: the plates of the bell fall from her one after the other, like the leaves of a flower, all round; her knees give way, she sits down among them, takes the small bell in both hands and hears that it does not ring any more; then she bends down over it to the ground, and the crown rolls away
    DS = 4.4
    KB = pose_(.08, .0, .0, (0, -.50, .0), (.02, 0, 0), (-.06, .05, .05), (.05, .02, 0, .9), (.05, -.34, 0, 1.22), l=(.36, .84, .34), la=(.2, -.3, .9), lp=(-.3, -.9, 0), op=.20, orb=(.80, .9, .3, .8), curl=.3)
    SI = pose_(.10, .06, .04, (.03, -.845, -.12), (-.06, .10, .02), (.20, .10, .10), (.07, .74, 0, -.25), (.10, -.24, 0, 1.22), op=.3, orb=(.8, .5, .3, 1.), curl=.3, **HUG)
    LK = SI.copy(); LK[0] += .14; LK[9] += .24; UPL = SI.copy(); UPL[0] -= .06; UPL[9] -= .42; UPL[10] += .15
    FO = pose_(1.02, .20, .06, (.03, -.865, -.10), (.42, .10, .02), (.16, .46, .20), (.09, .76, 0, -.25), (.10, -.24, 0, 1.22), l=(.36, .130 if not rage else .19, 1.02), la=(.25, .0, 1), lp=(0, -1, -.05), r=(-.10, .140, .96), ra=(.45, -.02, .9), rp=(0, -1, -.05), op=.3, orb=(.8, .5, .3, 1.), curl=.22); FO2 = FO.copy(); FO2[0] += .06; FO2[9] += .06
    DK = [(0, N), (.22, STR_), (.60, MID), (1.02, KB), (1.18, KB), (1.62, SI), (1.95, LK), (2.35, UPL), (2.58, UPL), (3.16, FO), (3.34, FO2), (3.52, FO), (3.8, FO2), (DS, FO2)]
    TD, KD_ = [q / DS for q, _ in DK], [v for _, v in DK]; order = [0, 7, 3, 10, 5, 1, 8, 4, 11, 2, 9, 6]; T0 = {j: .52 + .085 * n for n, j in enumerate(order)}
    flat = lambda i, a1, tilt: rot((0, 1, 0), a1 - ang[i]) @ rot(AX[i], tilt)
    FALL = []
    for i, a_ in enumerate(ang): b_ = (a_ + PI) % TAU - PI; a1 = np.sign(b_) * (.36 + abs(b_) * (PI - .36 - .10) / PI) if i % 2 else np.sign(b_) * (.36 + abs(b_) * (PI - .36 - .10) / PI); FALL.append(('canh%d' % i, T0[i], .62, (np.sin(a1) * .34, 0, np.cos(a1) * .34 - .02), flat(i, a1, 1.30)))
    for i in range(NS): a_ = i * TAU / NS + .55; FALL.append(('manh%d' % i, .95 + .13 * ((i * 5) % 6), .55, (np.sin(a_) * 1.02, 0, np.cos(a_) * 1.02), rot((0, 1, 0), a_ + .6 * (-1) ** i) @ rot((1, 0, 0), PI / 2)))
    FALL.append(('mu', 3.02, .62, (.52, 0, 1.30), rot((0, 1, 0), .5) @ rot((1, 0, 0), 1.62)))
    for i in range(len(VD)): a_ = np.arctan2(VD[i][0], VD[i][2]); a1 = PI + ((a_ - PI + PI) % TAU - PI) * .80; tilt = np.arccos(np.clip(VD[i][1], -1, 1)); FALL.append(('vanh%d' % i, 1.30 + .11 * ((i * 4) % 9), .66, (np.sin(a1) * (.44 + .10 * (i % 2)), 0, np.cos(a1) * (.44 + .10 * (i % 2)) - .06), rot((0, 1, 0), a1 - a_) @ rot(unit(np.cross((0, 1, 0), VD[i])), PI / 2 - tilt - .16)))
    def fallen(t, loose=True):
        now.update(t=t, beats=[.22], secs=DS); v = kf(t / DS, TD, KD_); p = show(feet(t / DS, TD, KD_, v), t / DS); lay(p)
        clear(p)
        if loose:
            for b, t0, T, to, G1 in FALL: drop(p, b, t, t0, T, to, G1)
        return p
    for b, t0, *_ in FALL: free_[b] = fallen(t0, False).glob(b)
    C.bake('die', lambda t: fallen(t * DS), DS, False)
    lights = [dict(bone='hips', off=[0, -.35 * k, 0], col='7fe4ff', range=4.0, power=.6 if not rage else 1.1)]
    return finish(name, sk, M, C, ('5d8296', '232f35', '93a6b0', '63bcd8', '5a666e', '6b5636'), sk.meta['speed'], 4.1, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, bias=2.5, near=13., vet=[('f_middle_03_L', .55), ('f_middle_03_R', .55)], feet=['footL', 'footR', 'toeL', 'toeR']))
