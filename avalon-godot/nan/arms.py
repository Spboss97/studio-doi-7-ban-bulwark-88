"""Every weapon Cai can hold. python3 arms.py [names]
Made round the fist at (0, 0, 0): the shaft runs along y, the edge (or the arrow) looks to +x while building and to +z when saved.
The light of a weapon sits in colour slot 5, so the forge can make it burn brighter."""
import os, sys
from clay import *
from bones import Skel, save, shade
from clans import leaf, star, crescent, zig, spike
PI, TAU = np.pi, 2 * np.pi
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ra')
GOLD = hexc('d9a53c'); STEEL = hexc('b4bcc6'); IRON = hexc('70767e'); DARK = hexc('3c4048'); BRASS = hexc('b58a4a'); COPPER = hexc('b0633a'); SILVER = hexc('dfe4ea'); BLACK = hexc('23252b')
OAK = hexc('6d4a2e'); ASH = hexc('9a7850'); EBON = hexc('33261f'); HIDE_ = hexc('4a2f1e'); BONEC = hexc('d8ccae'); RED = hexc('8f1f1b')
FIRE, ICE, BOLT, VENOM, SHADE, HOLY, WATER, BLOOD, WIND, WOODS = (hexc(q) for q in ('ff6a26', '7fe0ff', 'c98aff', '9cff38', '8a6aff', 'ffd98a', '4fb6ff', 'ff2c3e', '9cfff0', '8af06a'))
SQ = lambda a: 1 / (abs(np.cos(a)) ** 6 + abs(np.sin(a)) ** 6) ** (1 / 6)
ALL = {}


def weapon(kind, tip, root=None, light=None, element='', **meta):
    """tip and root: how high on the shaft the trail begins and ends."""
    def put(f): ALL[f.__name__] = (f, dict(kind=kind, tip=tip, root=root if root is not None else tip * .4, element=element, light=light, **meta)); return f
    return put


# ---------------------------------------------------------------- parts
def polygon(P, X, Y):
    """How far each place is from a closed line (minus inside)."""
    P = np.asarray(P, float); d = np.full(X.shape, 9.); ins = np.zeros(X.shape, bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a; t = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / max(e @ e, 1e-12), 0, 1); d = np.minimum(d, np.hypot(X - a[0] - e[0] * t, Y - a[1] - e[1] * t)); c = (a[1] > Y) != (b[1] > Y)
        if abs(e[1]) > 1e-12: ins ^= c & (X < e[0] * (Y - a[1]) / e[1] + a[0])
    return np.where(ins, -d, d)


def round_(P, n=80, closed=True):
    """A smooth line through corners; a corner given twice stays sharp."""
    P = np.asarray(P, float); out = []; Q = [P[0]]; runs = []
    if closed: P = np.concatenate([P, P[:1]])
    for a in P[1:]:
        if np.allclose(a, Q[-1]): runs.append(Q); Q = [a]
        else: Q.append(a)
    runs.append(Q)
    for r in runs:
        if len(r) > 1: out.append(curve(r, max(3, int(n * len(r) / len(P))))[:-1])
    return np.concatenate(out)


def plate(P, th, slope=.55, res=.0028, holes=(), tris=2600, add=None, sharp=None, **kw):
    """A forged flat thing: thick in the middle, thin at its rim. holes: more closed lines cut out. add(clay): more clay on it."""
    P = np.asarray(P, float); m = .012; z = th / 2 + .008; c = Clay((P[:, 0].min() - m, P[:, 1].min() - m, -z), (P[:, 0].max() + m, P[:, 1].max() + m, z), res); X, Y = np.meshgrid(c.ax[0], c.ax[1], indexing='ij'); d = polygon(P, X, Y)
    for h in holes: d = np.maximum(d, -polygon(h, X, Y))
    h = np.clip(-d * slope, 0, th / 2); Z = np.abs(c.ax[2][None, None, :]); k = 1 / np.sqrt(1 + slope ** 2); c.d = np.float32(np.where(d[..., None] > 0, np.hypot(np.maximum(d, 0)[..., None], Z), np.maximum((Z - h[..., None]) * k, d[..., None])))
    if add: add(c)
    p = c.part(tris, **kw); e = polygon(P, p.v[:, 0], p.v[:, 1]); p.edge = np.clip(1 + e / (sharp or .012), 0, 1) ** 1.5 if kw.get('edge') is None else p.edge; p.uv = p.v[:, [1, 0]].copy(); return p


def blade(y0, y1, w, th=.010, tip=.16, back=None, bow=None, fuller=.35, n=60, hollow=.55, stuff=METAL, col=STEEL, edgecol=None, slot=0, glow=0., wob=None):
    """A forged blade from y0 to y1. w: half width along its length; back: the other half (one-edged when thick); bow: how far it bends to +x."""
    t = np.concatenate([np.linspace(0, 1 - tip, n - n // 3, endpoint=False), 1 - tip + tip * np.linspace(0, 1, n // 3 + 1)]); f = lambda q, d=None: (d if q is None else np.asarray(q(t), float) + 0 * t if callable(q) else np.full(len(t), float(q)))
    point = np.clip((1 - t) / tip, 0, 1) ** .62; W = f(w) * point * 1.16; B = (f(back) if back is not None else f(w)) * point * 1.16; X = f(bow, 0 * t); y = y0 + (y1 - y0) * t; T = f(th) * (.45 + .55 * np.clip((1 - t) / tip, 0, 1)) * (1 - .25 * t)
    if wob is not None: W = W + wob(t) * point; B = B - wob(t) * point
    dx = np.gradient(X, y); nx, ny = 1 / np.hypot(1, dx), -dx / np.hypot(1, dx); one = back is not None and callable(th) is False and False
    rows = [(1., 0.), (hollow, .80), (.20, 1.), (.0, 1 - fuller), (-.20, 1.), (-hollow, .80), (-1., 0.)]; L = []
    for a, z in rows: s = np.where(a >= 0, a * W, a * B); L.append((X + nx * s, y + ny * s, z * T))
    out = []
    for g in (1, -1):
        for i in range(len(rows) - 1):
            a, b = (np.stack([q[0], q[1], g * q[2]], 1) for q in (L[i], L[i + 1])); G = np.stack([a, b], 1); du, dv = np.gradient(G, axis=0), np.repeat(np.diff(G, axis=1), 2, 1); nn = np.cross(du, dv); bad = np.linalg.norm(nn, axis=-1, keepdims=True) < 1e-11; nn = np.where(bad, [0, 0, g], nn); nn = unit(nn); nn = np.where(nn[..., 2:] * g < 0, -nn, nn); m = len(t); k = np.arange(m - 1) * 2; F = np.concatenate([np.stack([k, k + 1, k + 2], 1), np.stack([k + 1, k + 3, k + 2], 1)])
            e = np.zeros((m, 2)); e[:, 0] = 1. * (i == 0) + .25 * (i in (1, 5)); e[:, 1] = 1. * (i == 5) + .25 * (i in (0, 4)); p = Part(G.reshape(-1, 3), F, nn.reshape(-1, 3), uv=np.stack([G[..., 1], G[..., 0]], -1).reshape(-1, 2), stuff=stuff, col=col, slot=slot, glow=glow, edge=e.ravel()); out.append(wind(p))
            if edgecol is not None and i in (0, 5): q = np.zeros((m, 2)); q[:, 0 if i == 0 else 1] = 1; q = q.reshape(-1, 1); p.col = p.col * (1 - q) + np.asarray(edgecol) * q
    return join(out)


def pole(y0, y1, r=.0165, col=OAK, r1=None, knots=0, seed=1, bend=0., slot=0, stuff=WOOD, sides=12):
    g = np.random.default_rng(seed); n = 26; y = np.linspace(y0, y1, n); t = np.linspace(0, 1, n); calm = np.clip((np.abs(y) - .16) / .30, 0, 1); x = bend * (np.sin(t * PI * 2.2 + seed)) * calm; rr = r + ((r1 if r1 else r) - r) * t
    if knots: rr = rr * (1 + knots * (g.random(n) - .35)); x = x + knots * .012 * g.normal(size=n) * calm
    return tube(np.stack([x, y, knots * .012 * g.normal(size=n) * calm], 1), rr, sides, stuff=stuff, col=col, slot=slot)


def wrap(y0, y1, r, col=HIDE_, wide=.0085, thick=.0042, turns=None, stuff=LEATHER, gap=1.0, hand=1, slot=0):
    """A strap wound round a grip."""
    turns = turns or (y1 - y0) / (wide * 2 * gap); n = max(int(turns * 14), 12); a = np.linspace(0, turns * TAU, n) * hand; o = np.stack([np.cos(a), 0 * a, np.sin(a)], 1); P = o * (r + thick * .3) + np.stack([0 * a, np.linspace(y0, y1, n), 0 * a], 1); return tube(P, np.tile([thick, wide], (n, 1)), 6, ref=o, shape=SQ, stuff=stuff, col=col, slot=slot)


def ring_(y, r, h=.02, col=GOLD, lip=.004, sides=18, stuff=METAL): return lathe([(r * .8, y - h / 2), (r + lip, y - h / 2), (r + lip, y - h * .28), (r + lip * .3, y - h * .22), (r + lip * .3, y + h * .22), (r + lip, y + h * .28), (r + lip, y + h / 2), (r * .8, y + h / 2)], sides, stuff=stuff, col=col, edge=.35)
def butt(y, r=.017, col=IRON, L=.12): return lathe([(0, y - L), (r * .5, y - L * .8), (r * 1.25, y - L * .45), (r * 1.1, y - L * .1), (r * 1.25, y - L * .06), (r * 1.25, y + .02), (0, y + .02)], 14, stuff=METAL, col=col, edge=.2)
def ball(c, r, n=14, squash=1., **kw): a = np.linspace(-PI / 2, PI / 2, n // 2 + 2); return lathe([(r * np.cos(q), r * np.sin(q) * squash) for q in a], n, **kw).map(None, c)
def gem_(c, d, r, col, glow=.3, tall=None, seed=1, sides=8): return crystal(A(*c), A(*d), tall or r * 1.1, r, sides, seed, stuff=STONE, col=col, glow=glow, slot=5)
def light_(p): p.slot[:] = 5; p.col[:] = 1.; return p


def crack(a, b, z, w, seed=0, wild=.10, n=9, twigs=3, glow=.8, keep=None):
    """A glowing crack that stays in the face of a blade, on both sides. z: half thickness at its two ends."""
    g = np.random.default_rng(seed); a, b = A(*a), A(*b); L = np.linalg.norm(b - a); d = (b - a) / L; q = A(-d[1], d[0]); t = np.linspace(0, 1, n); P = a + (b - a) * t[:, None] + q * (g.uniform(-1, 1, n) * L * wild * np.sin(PI * t))[:, None]; za = np.interp(t, [0, 1], z); o = []
    for s in (1, -1):
        o.append(tube(np.column_stack([P, s * za]), np.stack([w * (1 - .7 * t), np.full(n, .0014)], 1), 6, ref=A(*q, 0), stuff=GLOW, slot=5, glow=glow))
        for i in range(twigs): k = 1 + int((i + .5) / twigs * (n - 3)); e = unit(d * .8 + q * (1 if (i + seed) % 2 else -1) * .8); l = L * wild * .9; m = P[k] + e * l * .5 + q * l * .15; o.append(tube(np.column_stack([[P[k], m, P[k] + e * l], np.full(3, s * za[k] * .96)]), np.array([[w * .6, .0012], [w * .4, .0012], [w * .1, .0008]]), 5, ref=A(*q, 0), stuff=GLOW, slot=5, glow=glow))
    return join(o)


def rune(y, s, k, z, col=(1, 1, 1), x=0., glow=1.):
    """One of ten marks, laid on both sides of a blade at half thickness z."""
    M = [[(0, -1, 0, 1), (0, 1, .6, .4), (0, .3, .6, -.3)], [(-.5, -1, .5, 1), (.5, -1, -.5, 1)], [(0, -1, 0, 1), (0, 1, .7, .5), (.7, .5, 0, 0)], [(-.5, -1, -.5, 1), (.5, -1, .5, 1), (-.5, .3, .5, -.3)], [(0, -1, 0, 1), (-.6, .4, 0, 1), (.6, .4, 0, 1)], [(-.5, 1, .5, .3), (.5, .3, -.5, -.3), (-.5, -.3, .5, -1)], [(0, -1, 0, 1), (-.6, 0, .6, 0)], [(-.5, 0, 0, 1), (0, 1, .5, 0), (.5, 0, 0, -1), (0, -1, -.5, 0)], [(-.5, -1, 0, 1), (0, 1, .5, -1)], [(0, -1, 0, 1), (0, 0, .6, .7), (0, 0, .6, -.7)]][k % 10]; o = []
    for a, b, c, d in M:
        for g in (1, -1): o.append(tube([[x + a * s * .5, y + b * s * .5, g * z], [x + c * s * .5, y + d * s * .5, g * z]], np.tile([s * .075, .0012], (2, 1)), 5, ref=A(1, .01, 0), stuff=GLOW, col=col, slot=5, glow=glow))
    return join(o)


def tassel(p, L, col, n=26, seed=0, wide=.0042, spreadk=.35, **kw): g = np.random.default_rng(seed); r = np.tile(A(*p), (n, 1)) + g.normal(size=(n, 3)) * .003; return locks(r, A(0, -1, 0) + g.normal(size=(n, 3)) * spreadk, L * g.uniform(.75, 1.1, n), wide, .7, 5, 5, (0, -1, 0), .5, .10, seed, col=col, vary=.2, stuff=kw.pop('stuff', CLOTH), **kw)


def quill(L, W, col, tipcol, bend=.1):
    """A feather of few points, for a cloak of hundreds."""
    t = np.linspace(0, 1, 7); w = W * A(.35, .85, 1, .98, .86, .55, .04); G = np.stack([np.stack([bend * L * t ** 2 + q * w, L * t - abs(q) * w * .5, -.16 * abs(q) * w], 1) for q in (-1, 0, 1)], 1); T = np.repeat(t, 3); n = np.stack([np.tile([-.35, 0, .35], 7), 0 * T, 0 * T + 1], 1); k = np.arange(6) * 3; F = np.concatenate([np.stack(q, 1) for q in ((k, k + 1, k + 3), (k + 1, k + 4, k + 3), (k + 1, k + 2, k + 4), (k + 2, k + 5, k + 4))]); p = wind(Part(G.reshape(-1, 3), F, unit(n), uv=np.stack([T * L, np.tile([0, .5, 1.], 7)], 1), stuff=FEATHER, col=col)); e = smooth(.55, 1, T)[:, None]; p.col = p.col * (1 - e) + np.asarray(tipcol) * e; return p


def plume(L, W, col, tipcol=None, bend=.2, seed=0, slot=0):
    """One feather from the origin along y, its face to z."""
    n = 14; t = np.linspace(0, 1, n); w = W * np.clip(np.sin(PI * (t * .93 + .07) ** .75), .05, 1) ** .7; g = np.random.default_rng(seed); u = np.linspace(-1, 1, 7); G = np.zeros((n, 7, 3))
    for j, q in enumerate(u): G[:, j] = np.stack([bend * L * t ** 2 + q * w, L * t - np.abs(q) * w * .5 + .004 * g.normal(size=n) * abs(q), -.10 * np.abs(q) * w], 1)
    p = sheet(G, .0016, (0, 0, 1), hem=False, stuff=FEATHER, slot=slot, col=col); N = n * 7; T = np.concatenate([np.repeat(t, 7)] * 2)[:len(p.v)]; p.uv = np.stack([T * L, np.concatenate([np.tile((u + 1) / 2, n)] * 2)], 1)
    if tipcol is not None: k = smooth(.55, 1, T)[:, None]; p.col = p.col * (1 - k) + np.asarray(tipcol) * k
    return join([p, tube(np.stack([bend * L * t ** 2, L * t - .02 * L * (t < .05), 0 * t + .001], 1), .0022 * (1 - .8 * t), 5, stuff=BONE, col=hexc('8a8078') if tipcol is None else np.asarray(col) * .5 + .3)])


def vine(y0, y1, r, col, turns=3., thick=.006, seed=0, thorns=0, tcol=None, leaves=0, lcol=None, ph=0.):
    """A creeper wound round a shaft, with thorns and leaves."""
    g = np.random.default_rng(seed); n = int(turns * 14) + 8; t = np.linspace(0, 1, n); a = ph + t * turns * TAU; rr = r + thick * .6 + .003 * np.sin(t * 40); P = np.stack([np.cos(a) * rr, y0 + (y1 - y0) * t, np.sin(a) * rr], 1); o = [tube(P, thick * (1 - .55 * t) * (1 + .15 * np.sin(t * 60)), 7, stuff=WOOD, col=col)]
    for i in range(thorns): k = int(g.random() * (n - 4)) + 2; d = unit(P[k] * [1, 0, 1] + g.normal(size=3) * .006); o.append(spike(P[k], d, .022 * g.uniform(.7, 1.2), .0045, (0, 1, 0), .25, 6, 5, stuff=BONE, col=tcol if tcol is not None else col))
    for i in range(leaves): k = int(g.random() * (n - 4)) + 2; d = unit(P[k] * [1, 0, 1]); o.append(leaf(.045 * g.uniform(.7, 1.2), .016, lcol).map(frame(d, (0, 1, 0)) @ rot((1, 0, 0), .5) @ rot((0, 0, 1), g.uniform(-.8, .8)), P[k]))
    return join(o)


def antler(p, d, L, r, side=1, seed=0, tines=4, stuff=BONE, col=BONEC, tipcol=None, curl_=.5, up=(0, 1, 0), out=None):
    """A branching horn that starts at p along d and curls to up."""
    n = 16; t = np.linspace(0, 1, n); d, u = unit(A(*d)), unit(A(*up)); P = A(*p) + d * (L * t * (1 - .35 * curl_ * t))[:, None] + u * (L * curl_ * t ** 2)[:, None]; w = r * (1 - t ** 1.5 * .88) * (1 + .10 * np.sin(t * 30)); o = [tube(P, w, 9, stuff=stuff, col=col)]; g = np.random.default_rng(seed)
    for i in range(tines):
        k = int((.22 + .62 * i / max(tines - 1, 1)) * (n - 1)); T = unit(P[min(k + 1, n - 1)] - P[k - 1]); e = unit(u * 1.0 + T * .45 + np.cross(d, u) * g.uniform(-.35, .35) - d * .25 * (i == 0)); o.append(spike(P[k], e, L * (.36 - .05 * i) * g.uniform(.85, 1.15), w[k] * .78, d, .22, 8, 7, stuff=stuff, col=col))
    q = join(o)
    if tipcol is not None: k = np.clip(np.linalg.norm(q.v - A(*p), axis=1) / L, 0, 1)[:, None] ** 2; q.col = q.col * (1 - k) + np.asarray(tipcol) * k
    return q


def cross(w, r, y=.045, droop=0., ends='ball', col=GOLD, flat=1.5, n=17):
    """A sword's guard."""
    t = np.linspace(-1, 1, n); P = np.stack([t * w, y - droop * t ** 2, 0 * t], 1); th = r * (1.15 - .35 * np.cos(t * PI) * -1 * .5) * (1 - .25 * np.abs(t)); o = [tube(P, np.stack([th * flat, th], 1), 10, ref=A(0, 1, 0), shape=lambda a: 1 / (abs(np.cos(a)) ** 3 + abs(np.sin(a)) ** 3) ** (1 / 3), stuff=METAL, col=col, edge=.35), box((0, y, 0), (r * 3.0, r * 3.4, r * 2.9), bevel=r * .5, stuff=METAL, col=col)]
    for g in (1, -1):
        e = P[-1 if g > 0 else 0]
        if ends == 'ball': o.append(ball(e, r * 1.35, stuff=METAL, col=col, edge=.3))
        elif ends == 'gem': o += [ball(e, r * 1.5, stuff=METAL, col=col, edge=.3), gem_(e + A(g * r, 0, 0), (g, 0, 0), r * 1.1, (1, 1, 1))]
        elif ends == 'spike': o.append(spike(e, (g, -droop * 4, 0), r * 4.5, r * 1.1, (0, 1, 0), .35, 8, 7, stuff=METAL, col=col))
        elif ends == 'curl': a = np.linspace(0, 4.6, 16); s = r * 2.2 * (1 - a / 6.4); o.append(tube(e + np.stack([g * np.sin(a) * s, (np.cos(a) - 1) * s * (1 if droop >= 0 else -1) * -1, 0 * a], 1), r * .75 * (1 - a / 9), 8, stuff=METAL, col=col, edge=.3))
    return join(o)


def hilt(L=.17, r=.0135, col=HIDE_, metal=GOLD, pom='disc', gem=None, down=None, wood=OAK, gap=1.):
    """Grip and pommel of a sword, the fist at the origin."""
    d = L * .5 if down is None else down; u = .035; o = [tube([[0, -d, 0], [0, 0, 0], [0, u, 0]], [r * .9, r * 1.12, r], 10, n=8, stuff=WOOD, col=wood), wrap(-d + .012, u - .004, r, col, .0068, .0034, gap=gap)]; y = -d
    if pom == 'disc': o.append(lathe([(0, -.014), (.017, -.012), (.024, -.004), (.024, .004), (.017, .012), (0, .014)], 20, stuff=METAL, col=metal, edge=.3).map(rot((1, 0, 0), PI / 2), (0, y - .02, 0)))
    elif pom == 'ball': o.append(ball((0, y - .014, 0), .019, stuff=METAL, col=metal))
    elif pom == 'nut': o.append(lathe([(0, y - .036), (.006, y - .034), (.017, y - .018), (.012, y - .004), (.012, y)], 8, stuff=METAL, col=metal, edge=.4))
    elif pom == 'claw': o += [spike((0, y - .004, 0), A(np.cos(a), -.5, np.sin(a)), .045, .006, (0, -1, 0), .7, 8, 6, stuff=METAL, col=metal) for a in np.arange(4) / 4 * TAU] + [ball((0, y - .026, 0), .013, stuff=STONE, col=(1, 1, 1), slot=5, glow=.5)]
    if gem is not None: o += [gem_((0, y - .02, g * .010), (0, 0, g), .010, gem, .35) for g in (1, -1)]
    return join(o)


def flames(c, h, r, n=5, seed=0, col=(1, 1, 1), lean=(0, 0, 0)):
    """Tongues of light standing on a place."""
    g = np.random.default_rng(seed); o = []
    for i in range(n): a = i / n * TAU + g.random(); b = A(*c) + A(np.cos(a), 0, np.sin(a)) * r * g.uniform(.2, .9); L = h * g.uniform(.6, 1.1); s = A(np.cos(a + 1.7), 0, np.sin(a + 1.7)) * r * .7; P = np.stack([b, b + A(0, .35, 0) * L + s * .6, b + A(0, .70, 0) * L - s * .3 + A(*lean) * L * .3, b + A(0, 1, 0) * L + A(*lean) * L * .6]); o.append(tube(P, spread([r * .34, r * .42, r * .22, r * .02], 10), 7, n=10, stuff=GLOW, slot=5, col=col, glow=.55))
    return join(o)


# ---------------------------------------------------------------- spears and poles
@weapon('thuong', 1.34, .95, light=[(0, 1.18, 0), '4fb6ff', .5, 2.2], element='nuoc')
def thuong_cu():
    """The old spear: ash wood, and in its tip a shard of the melted sword."""
    o = [pole(-1.08, .92, .0150, OAK, .0145), butt(-1.02), lathe([(.017, .80), (.022, .82), (.022, .85), (.017, .87), (.017, .93), (.026, .945), (.030, .97), (.022, 1.0), (.014, 1.02)], 16, stuff=METAL, col=GOLD, edge=.3), wrap(-.21, -.07, .0155, hexc('3a2417')), wrap(.29, .43, .0155, hexc('3a2417')), blade(1.0, 1.34, lambda t: .052 * np.interp(t, [0, .2, .26, 1], [.35, .6, 1, .75]), .013, .60, fuller=-.15, stuff=STONE, col=(.80, .90, 1), slot=5, glow=.16)]
    f = blade(1.0, 1.30, lambda t: .030 * np.interp(t, [0, .2, .26, 1], [.35, .6, 1, .75]), .010, .60, fuller=-.15, stuff=STONE, col=(.80, .90, 1), slot=5, glow=.16).map(rot((0, 1, 0), PI / 2)); o.append(f)
    for i, (y, L) in enumerate(((.93, .13), (.86, .11), (.90, .12), (.95, .10))): a = i * 1.7; P = [A(np.cos(a) * .02, y, np.sin(a) * .02), A(np.cos(a + .7) * .05, y - .03, np.sin(a + .7) * .05), A(np.cos(a + 1.5) * .06, y - .10, np.sin(a + 1.5) * .06), A(np.cos(a + 2.4) * .075, y - .10 - L * .6, np.sin(a + 2.4) * .075)]; o.append(light_(tube(P, spread([[.004, .001], [.010, .002], [.009, .002], [.001, .001]], 12), 6, n=12, stuff=GLOW, glow=.35)))
    return o


@weapon('thuong', 1.44, .95, light=[(0, 1.15, 0), '8af06a', .5, 2.2], element='la')
def gac_ngoc():
    """Jade antler spear: the white stag's own horn holds a leaf of jade."""
    jade = hexc('3f9a72'); o = [pole(-1.08, .96, .0155, hexc('7a5a3c'), .0145, .12, 3), butt(-1.02, col=GOLD), ring_(.86, .017, .03), ring_(.95, .019, .04), wrap(.87, .94, .017, RED, .006, .004, stuff=CLOTH), wrap(-.18, .10, .016, hexc('5a3c26')), blade(.98, 1.44, lambda t: .054 * np.interp(t, [0, .16, .34, 1], [.35, .8, 1, .62]), .013, .5, fuller=.5, stuff=STONE, col=jade, edgecol=hexc('b8f0cc'), glow=.10), rune(1.16, .05, 0, .0085), rune(1.23, .045, 4, .008)]
    for g in (1, -1): o.append(antler((g * .012, .94, 0), (g, .25, 0), .25, .0125, g, 5 + g, 4, col=BONEC, tipcol=hexc('8fd8ac'), curl_=.85))
    for g in (1, -1): o.append(antler((g * .008, .93, .01), (g * .5, -.1, .9), .12, .008, g, 9 + g, 2, col=BONEC, tipcol=hexc('8fd8ac'), curl_=.7))
    a = np.linspace(0, TAU * 2, 30); o.append(tube(np.stack([np.cos(a) * .021, .905 + a * .001, np.sin(a) * .021], 1), .0024, 5, stuff=CLOTH, col=RED)); o += [tassel((.02, .90, .008), .16, RED, 18, 3), tassel((-.018, .90, -.01), .12, RED, 14, 4), ball((.02, .895, .008), .008, stuff=STONE, col=jade)]
    return o


@weapon('thuong', 1.42, 1.0, light=[(0, .80, .09), '6fd8c4', .6, 2.4], element='nuoc')
def lao_dua_do():
    """The ferryman's javelin: a long barbed iron, wet rope, his lamp and a ticket with a name."""
    o = [pole(-1.15, .84, .0145, hexc('5a4a3c'), .0135, .06, 6), butt(-1.08, .016, hexc('4c6a64')), lathe([(.015, .78), (.022, .79), (.023, .84), (.012, .90), (.009, 1.10), (.0085, 1.14)], 14, stuff=METAL, col=hexc('5d6f70'), edge=.2), plate(round_([(0, 1.44), (0, 1.44), (.020, 1.33), (.046, 1.22), (.046, 1.22), (.016, 1.255), (.010, 1.12), (-.010, 1.12), (-.016, 1.255), (-.046, 1.22), (-.046, 1.22), (-.020, 1.33)], 60), .018, .8, .0022, stuff=METAL, col=hexc('8ba3a3'), tris=1500), plate(round_([(.004, 1.10), (.040, 1.02), (.040, 1.02), (.006, 1.045), (-.006, 1.045), (-.040, 1.02), (-.040, 1.02), (-.004, 1.10)], 40), .012, .8, .0022, stuff=METAL, col=hexc('8ba3a3'), tris=700)]
    o += [wrap(.44, .66, .0145, hexc('a48f68'), .0062, .0050, stuff=CLOTH), wrap(.47, .62, .0205, hexc('8f7a56'), .0062, .0046, stuff=CLOTH, hand=-1), wrap(-.2, .12, .0145, hexc('3b3f3c'))]; a = np.linspace(0, TAU, 26); o.append(tube(np.stack([.045 + .038 * np.cos(a), .50 - .060 * np.sin(a) - .02, .010 * np.sin(a * 2)], 1), .0052, 6, closed=False, stuff=CLOTH, col=hexc('a48f68')))
    o += [tube([[0, .845, .018], [0, .87, .05], [0, .86, .088], [0, .835, .092]], .0036, 6, n=10, stuff=METAL, col=IRON), lathe([(0, .055), (.006, .050), (.020, .036), (.020, .031), (.016, .030)], 10, stuff=METAL, col=IRON).map(None, (0, .775, .092)), lathe([(0, -.036), (.020, -.034), (.021, -.028), (.017, -.026)], 10, stuff=METAL, col=IRON).map(None, (0, .775, .092)), light_(ball((0, .777, .092), .0165, 12, 1.5, stuff=GLOW, glow=.42))] + [tube([[np.cos(q) * .019, .745, .092 + np.sin(q) * .019], [np.cos(q) * .019, .807, .092 + np.sin(q) * .019]], .0018, 5, stuff=METAL, col=IRON) for q in np.arange(4) / 4 * TAU]
    k = np.stack(np.meshgrid(np.linspace(0, 1, 7), np.linspace(-1, 1, 5), indexing='ij'), -1); G = np.stack([-.022 - .010 * np.sin(k[..., 0] * 3), .76 - .095 * k[..., 0], .021 * k[..., 1] + .006 * np.sin(k[..., 0] * 5)], -1); o += [sheet(G, .0014, (-1, 0, 0), stuff=CLOTH, col=hexc('d8c9a0')), tube([[-.012, .785, 0], [-.020, .775, 0], [-.022, .76, 0]], .0018, 5, stuff=CLOTH, col=RED)] + [tube([[-.0235 - .010 * np.sin(v * 3) , .76 - .095 * v, -.014], [-.0235 - .010 * np.sin(v * 3), .76 - .095 * v, .014 - .01 * (i % 2)]], .0012, 4, stuff=CLOTH, col=hexc('3a2a20')) for i, v in enumerate((.25, .42, .59, .76))]
    return o


@weapon('thuong', 1.50, 1.0, light=[(0, 1.22, 0), '9fd8ff', .8, 2.8], element='bang')
def sao_bang():
    """Falling star spear: a dead star of ice, with splinters that never quite fall off."""
    o = [pole(-1.10, .90, .0150, hexc('2f3a54'), .0145), butt(-1.04, col=SILVER), ring_(.40, .016, .024, SILVER), ring_(-.36, .016, .024, SILVER), wrap(-.34, .06, .0155, hexc('3d4d74'), gap=1.1), lathe([(.016, .82), (.024, .84), (.018, .88), (.030, .95), (.036, .98), (.020, 1.03), (.0, 1.05)], 8, stuff=METAL, col=SILVER, edge=.5)]
    o += [crystal((0, 1.0, 0), (0, 1, 0), .50, .044, 6, 4, stuff=STONE, col=hexc('4f9fe0'), glow=.06, slot=0), crystal((0, 1.0, 0), (.0, 1, .0), .36, .020, 5, 9, stuff=STONE, col=(1, 1, 1), slot=5, glow=.6)]
    for i in range(8): a = i / 8 * TAU; r = .032; d = A(np.cos(a) * .9, .55 + .35 * (i % 2), np.sin(a) * .9); o.append(crystal((np.cos(a) * r, 1.0 + .01 * (i % 3), np.sin(a) * r), d, .12 + .07 * (i % 2), .013, 5, i, stuff=STONE, col=hexc('5aa8e4'), glow=.05))
    for i in range(7): a = i * 2.4; r = .075 + .012 * (i % 3); o.append(crystal((np.cos(a) * r, 1.10 + .035 * i, np.sin(a) * r), (np.cos(a) * .3, 1, np.sin(a) * .3), .055, .009, 5, i + 20, stuff=STONE, col=(1, 1, 1), slot=5, glow=.45))
    for i in range(3): a = i / 3 * TAU + .4; P = [A(np.cos(a + q * 1.3) * (.022 + .030 * q), 1.0 - q * .33, np.sin(a + q * 1.3) * (.022 + .030 * q)) for q in np.linspace(0, 1, 6)]; o.append(light_(tube(P, spread([[.007, .002], [.009, .002], [.001, .001]], 14), 6, n=14, stuff=GLOW, glow=.30)))
    b = star(.062, .34, 4, .014, stuff=METAL, col=SILVER); o += [b.copy().map(None, (0, .985, 0))]; return o


@weapon('thuong', 1.24, .90)
def giao_dan(): return [pole(-1.05, .96, .0160, ASH, .0145, .08, 2), wrap(-.14, .10, .0162, hexc('6b5236'), stuff=CLOTH), lathe([(.0155, .88), (.0195, .89), (.0185, .98), (.011, 1.04)], 12, stuff=METAL, col=IRON), blade(1.0, 1.24, lambda t: .036 * np.interp(t, [0, .3, 1], [.35, 1, .7]), .009, .62, fuller=-.1, col=hexc('8f959b')), wrap(.84, .90, .0165, hexc('8a7a58'), .0040, .0034, stuff=CLOTH)]


@weapon('thuong', 1.36, .95, element='nuoc', light=[(0, 1.05, 0), '4fd8c8', .35, 1.8])
def dinh_ba():
    """Trident of the mist marsh."""
    c = hexc('4f9088'); o = [pole(-1.06, .90, .0160, hexc('4a5a4a'), .0150, .06, 8), butt(-1.0, col=c), lathe([(.017, .84), (.024, .86), (.021, .92), (.027, .955), (.018, .99)], 14, stuff=METAL, col=c, edge=.3), wrap(-.2, .1, .0162, hexc('2d3f3c')), vine(.45, .85, .0155, hexc('3c6a4a'), 2.4, .0055, 4, leaves=7, lcol=hexc('4f8a4a'))]
    def prong(x, y1, b): P = [A(0, .97, 0), A(x * .75, 1.0, 0), A(x, 1.07, 0), A(x * b, y1 - .10, 0)] if x else [A(0, .97, 0), A(0, 1.05, 0), A(0, y1 - .10, 0)]; e = P[-1]; return [tube(P, spread([.012, .0115, .010, .008], 14), 8, n=14, stuff=METAL, col=c, edge=.2), plate(np.array([(0, .13), (.024, .022), (.007, .03), (.006, -.01), (-.006, -.01), (-.007, .03), (-.024, .022)]) + e[:2], .012, .8, .0022, tris=600, stuff=METAL, col=hexc('9cc8c0'))]
    return o + prong(0, 1.40, 1) + prong(.082, 1.30, 1.08) + prong(-.082, 1.30, 1.08) + [gem_((0, .93, g * .020), (0, 0, g), .012, (1, 1, 1), .5) for g in (1, -1)]


@weapon('thuong', 1.40, .85)
def cau_liem():
    """A long knife on a pole with a hook behind."""
    o = [pole(-1.08, .90, .0165, EBON, .0155), butt(-1.02, .018), ring_(.80, .017, .022, BRASS), ring_(.60, .017, .022, BRASS), wrap(-.2, .16, .0165, hexc('5e2320')), lathe([(.0165, .84), (.023, .85), (.023, .92), (.013, .97)], 12, stuff=METAL, col=IRON), plate(round_([(-.012, .93), (-.020, 1.05), (-.030, 1.12), (-.085, 1.15), (-.085, 1.15), (-.034, 1.175), (-.030, 1.25), (.010, 1.36), (.075, 1.43), (.075, 1.43), (.066, 1.28), (.050, 1.12), (.016, 1.0), (.012, .93)], 80), .015, .55, .0026, stuff=METAL, col=STEEL, tris=2600)]
    return o + [tassel((.0, .845, .02), .14, RED, 20, 2), rune(1.12, .035, 2, .0076, hexc('6a6a6a'), .008, 0.)][:-1]


@weapon('thuong', 1.52, .90)
def kich():
    """Halberd of the castle guard."""
    o = [pole(-1.10, .98, .0170, hexc('5a2a22'), .0160), butt(-1.04, col=STEEL), wrap(-.2, .16, .017, hexc('2d2420'))] + [ring_(y, .0175, .02, GOLD) for y in (.62, .76)] + [box((g * .018, .96, 0), (.004, .34, .014), stuff=METAL, col=IRON) for g in (1, -1)]
    o += [plate(round_([(.014, 1.13), (.050, 1.12), (.115, 1.20), (.115, 1.20), (.158, 1.09), (.128, .955), (.128, .955), (.055, 1.02), (.014, 1.03)], 70), .020, .45, .0026, holes=[np.array([(.055, 1.075), (.070, 1.09), (.085, 1.075), (.070, 1.06)])], stuff=METAL, col=STEEL, tris=2200), plate(round_([(-.012, 1.11), (-.05, 1.10), (-.125, 1.05), (-.125, 1.05), (-.06, 1.07), (-.012, 1.045)], 40), .018, .7, .0026, stuff=METAL, col=STEEL, tris=900), lathe([(.016, 1.0), (.021, 1.01), (.021, 1.15), (.012, 1.19)], 8, stuff=METAL, col=GOLD, edge=.4), blade(1.17, 1.52, lambda t: .020 * np.interp(t, [0, .2, 1], [.7, 1, .5]), .012, .7, fuller=-.2, col=STEEL), tassel((0, .985, 0), .15, hexc('28407a'), 30, 1)]
    return o


@weapon('thuong', 1.36, .9, element='doc', light=[(0, 1.12, 0), '9cff38', .35, 1.8])
def giao_gai():
    """A spear the forest grew by itself, thorns and all."""
    w = hexc('5b4630'); o = [pole(-1.04, 1.0, .0175, w, .0165, .35, 5, .012), wrap(-.14, .10, .019, hexc('6f6240'), stuff=CLOTH), vine(-.55, .96, .0175, hexc('48602c'), 5.5, .0068, 2, 34, hexc('a8965c'), 15, hexc('5f8a34')), vine(.35, 1.02, .0175, hexc('5a3c26'), 3., .0085, 7, 14, hexc('a8965c'), ph=2.)]
    for i in range(5): a = i / 5 * TAU; o.append(spike((np.cos(a) * .012, .98, np.sin(a) * .012), (np.cos(a) * .8, 1, np.sin(a) * .8), .16, .009, (0, 1, 0), .5, 9, 7, stuff=WOOD, col=w))
    return o + [spike((0, .98, 0), (0, 1, 0), .38, .021, (1, 0, 0), .05, 12, 9, stuff=BONE, col=hexc('b8a468')), light_(ball((0, 1.03, 0), .019, stuff=GLOW, glow=.22))] + [ball((np.cos(a) * .024, 1.02 + .02 * np.sin(a * 3), np.sin(a) * .024), .0085, stuff=STONE, col=(1, 1, 1), slot=5, glow=.35) for a in np.arange(5) / 5 * TAU + .5]


@weapon('thuong', 1.46, .95, element='lua', light=[(0, 1.14, 0), 'ff6a26', .6, 2.4])
def giao_xuong():
    """A dragon's spine, the last rib still hot."""
    o = [pole(-1.08, .96, .013, hexc('3a2a24'), .013), butt(-1.02, .015, hexc('5a4a44'))]
    for i in range(17):
        y = -.42 + i * .078; s = .8 + .025 * i
        if -.17 < y < .13: continue
        o.append(lathe([(.010, -.026), (.021 * s, -.020), (.016 * s, 0), (.022 * s, .020), (.010, .026)], 9, stuff=BONE, col=BONEC * .9).map(None, (0, y, 0))); o.append(spike((-.012, y, 0), (-1, .5, 0), .040 * s, .0085, (0, 1, 0), .4, 7, 6, stuff=BONE, col=BONEC))
    o += [wrap(-.16, .12, .0135, hexc('5e2a1c')), plate(round_([(-.012, .97), (-.040, 1.05), (-.046, 1.18), (-.012, 1.34), (.040, 1.48), (.040, 1.48), (.042, 1.30), (.055, 1.16), (.044, 1.05), (.012, .97)], 60), .024, .6, .0026, stuff=BONE, col=BONEC * .82, tris=2400), crack((.0, 1.02), (.026, 1.38), (.0118, .0075), .0042, 3, .05)]
    return o + [spike((g * .014, .98, 0), (g, .4, 0), .13, .0115, (0, 1, 0), .7, 9, 7, stuff=BONE, col=BONEC) for g in (1, -1)]


# ---------------------------------------------------------------- swords for one hand
@weapon('kiem', .98, .12, element='da', light=[(0, .10, 0), 'ffb050', .3, 1.6])
def giu_thanh():
    """Citadel sword: walled up by a mason; its guard is a rampart and mortar still clings to it."""
    st = hexc('a59a88'); o = [hilt(.20, .0145, hexc('3c342e'), IRON, 'none'), box((0, .05, 0), (.215, .034, .042), bevel=.004, stuff=STONE, col=st * .62)]
    for i in range(7): o.append(box((-.093 + i * .031, .074, 0), (.0205, .022, .044), bevel=.003, stuff=STONE, col=st * (.60 + .08 * (i % 2))))
    for i in range(6): o.append(box((-.080 + i * .032 + .0, .050, .0225), (.028, .013, .003), bevel=.0012, stuff=STONE, col=st * (.72 + .06 * (i % 3)))); o.append(box((-.080 + i * .032 + .0, .050, -.0225), (.028, .013, .003), bevel=.0012, stuff=STONE, col=st * (.72 + .06 * ((i + 1) % 3))))
    b = blade(.08, .98, lambda t: .041 - .008 * t, .0095, .15, fuller=.5, n=70, col=hexc('a9aeb4')); b.tint(lambda v, c: c * (1 - .45 * (smooth(.52, .75, fbm(v, 16)) * smooth(.75, .2, v[:, 1]))[:, None]) + hexc('b8ac98') * (.28 * smooth(.58, .72, fbm(v + 4, 24)) * smooth(.6, .1, v[:, 1]))[:, None]); o.append(b)
    o += [box((0, -.125, 0), (.040, .040, .036), rot((0, 0, 1), PI / 4), .005, stuff=STONE, col=st * .66), ring_(-.098, .014, .014, IRON)] + [rune(.20 + .085 * i, .032, i, .0062) for i in range(5)] + [gem_((0, -.125, g * .017), (0, 0, g), .009, (1, 1, 1), .35) for g in (1, -1)]
    return o


@weapon('kiem', .94, .12, element='nuoc', light=[(.02, .5, 0), '49e8b0', .5, 2.0])
def nanh_song():
    """Green tide fang: the lake serpent's own tooth, set in coral and bronze."""
    g_ = hexc('2f8a6c'); o = [hilt(.19, .0135, hexc('1f4a44'), hexc('4f8a7c'), 'claw')]; bow = lambda t: -.055 * np.sin(PI * t * .9) + .10 * t ** 2.2
    o += [blade(.055, .94, lambda t: .046 * np.interp(t, [0, .15, .6, 1], [.75, 1, .85, .6]), .017, .42, back=lambda t: .030 * np.interp(t, [0, .2, 1], [.8, 1, .7]), bow=bow, fuller=.30, n=70, stuff=BONE, col=g_, edgecol=hexc('c8ffdc'))]
    t = np.linspace(.06, .84, 30); P = np.stack([bow(t) + .0, .055 + .885 * t, 0 * t], 1); o += [light_(tube(P + A(0, 0, g * .0120) * (1 - .35 * t)[:, None], np.stack([.0055 * (1 - t), .0022 * (1 - .5 * t)], 1), 6, ref=A(1, 0, 0), stuff=GLOW, glow=.5)) for g in (1, -1)]
    for g in (1, -1):
        a = np.linspace(0, 5.2, 24); s = .044 * (1 - a / 7); o.append(tube(np.stack([g * (.018 + np.sin(a * .55) * .055 + np.cos(a * 2) * .004), .050 + .020 * np.sin(a * .8) - .012 * (a / 5) ** 2, .006 * np.sin(a)], 1), .0095 * (1 - a / 6.5), 8, stuff=METAL, col=hexc('5f9a88'), edge=.3))
    o += [ball((0, .045, 0), .020, 14, .8, stuff=METAL, col=hexc('4f8a7c'))] + [ball((0, .047, g * .017), .0085, stuff=STONE, col=hexc('e8fff4'), glow=.1) for g in (1, -1)] + [spike((-.030 + .004 * i, .11 + .075 * i, 0), (-1, .35, 0), .032 - .002 * i, .0075, (0, 1, 0), .5, 7, 6, stuff=BONE, col=g_ * 1.2).map(None, (float(bow(np.array([.06 + .085 * i]))[0]) + .004, 0, 0)) for i in range(7)]
    return o


@weapon('kiem', .98, .10, element='mau', light=[(0, .9, 0), 'ff3a4a', .4, 1.8])
def but_kiem():
    """Crimson quillblade: the scribe's pen grown to a sword; the nib is still wet."""
    r = hexc('a81e24'); o = [hilt(.19, .0125, hexc('2a2126'), GOLD, 'nut'), ring_(.040, .014, .016, GOLD)]; bow = lambda t: .05 * t ** 2
    o += [blade(.05, .80, lambda t: .0115 + .004 * t, .0085, .02, bow=bow, fuller=-.3, n=40, col=hexc('c9ced6')), plate(np.array(round_([(0, .23), (0, .23), (.010, .15), (.030, .085), (.024, .030), (.010, 0), (-.010, 0), (-.024, .030), (-.030, .085), (-.010, .15)], 50)) + A(.043, .765), .011, .7, .0020, holes=[np.stack([np.cos(np.arange(12) / 12 * TAU) * .0065, .085 + np.sin(np.arange(12) / 12 * TAU) * .0065], 1) + A(.043, .765), np.array([(-.0012, .09), (.0012, .09), (.0012, .215), (-.0012, .215)]) + A(.043, .765)], stuff=METAL, col=GOLD, tris=1500), light_(tube([[.043, .99, 0], [.043, .945, .002], [.043, .90, .0065]], [.0012, .0034, .0052], 6, n=8, stuff=GLOW, glow=.6)), light_(tube([[.043, .99, 0], [.043, .945, -.002], [.043, .90, -.0065]], [.0012, .0034, .0052], 6, n=8, stuff=GLOW, glow=.6))]
    g = np.random.default_rng(4)
    for i in range(20):
        t = i / 19; y = .10 + .58 * t; x = float(bow(np.array([(y - .05) / .75]))[0]); L = .135 * (1 - .45 * t) * g.uniform(.92, 1.08)
        for s in (1, -1): o.append(plume(L, .013, r * g.uniform(.75, 1.15), hexc('3a0c14'), .10 * s, i + 40 * (s > 0)).map(rot((0, 0, 1), -s * (.62 - .10 * t)), (x + s * .006, y - .03, g.uniform(-.003, .003))))
    o += [join([tube(np.stack([g_ * (np.sin(a) * .034 + .010), .040 - np.cos(a) * .030 - .004, 0 * a], 1), .0058 * (1 - a / 9), 7, stuff=METAL, col=GOLD, edge=.3) for g_ in (1, -1) for a in [np.linspace(.2, 5., 20)]]), gem_((0, .045, .014), (0, 0, 1), .010, (1, 1, 1), .5), gem_((0, .045, -.014), (0, 0, -1), .010, (1, 1, 1), .5)]
    return o


@weapon('kiem', 1.0, .12, element='bong', light=[(0, .5, 0), '8a6aff', .4, 1.8])
def long_qua():
    """Raven feather sword: black steel under feathers that remember the last order."""
    k = hexc('20222c'); o = [hilt(.19, .0135, hexc('1b1a20'), hexc('5a5f70'), 'claw'), blade(.06, 1.0, lambda t: .026 - .006 * t, .009, .24, bow=lambda t: .035 * t ** 2, fuller=.4, col=hexc('3a3e4c'), edgecol=hexc('b8c4e8'))]; g = np.random.default_rng(8)
    for i in range(15):
        t = i / 14; y = .085 + .66 * t; x = .035 * ((y - .06) / .94) ** 2; L = .19 * (1 - .35 * t)
        for z in (1, -1): o.append(plume(L * g.uniform(.9, 1.1), .021 * (1 - .3 * t), k * g.uniform(.7, 1.2), hexc('3f4a78'), -.14, i * 2 + (z > 0)).map(rot((0, 0, 1), .42 - .18 * t) @ rot((0, 1, 0), .15 * z), (x - .012, y - .02, z * .006)))
    for s in (1, -1):
        for i in range(4): o.append(plume(.15 - .022 * i, .017, k, hexc('48507e'), .20 * s, 60 + i + 9 * (s > 0)).map(rot((0, 0, 1), -s * (1.25 - .22 * i)), (s * .008, .045 + .010 * i, .004 - .003 * i)))
    c = Clay((-.05, .01, -.04), (.07, .10, .04), .0026); c.ball((0, .055, 0), (.022, .024, .017), 0); c.cone((.012, .058, 0), (.056, .040, 0), .0105, .002, .012); o += [c.part(1200, stuff=METAL, col=hexc('6a7084'))] + [light_(ball((.012, .064, z * .0150), .0042, 8, stuff=GLOW, glow=1.)) for z in (1, -1)] + [rune(.80 + .06 * i, .026, 5 + i, .0056, x=.022 + .004 * i) for i in range(2)]
    return o


@weapon('kiem', 1.06, .12, element='thanh', light=[(0, .6, 0), 'ffd98a', .8, 2.6])
def vo_danh():
    """Sword of the nameless: ten empty places on the hilt, and in the blade ten names begin to shine."""
    o = [hilt(.22, .0145, hexc('7a1f26'), GOLD, 'none', gap=1.05), cross(.125, .0105, .052, -.022, 'gem', GOLD), blade(.07, 1.06, lambda t: .037 * np.interp(t, [0, .06, .75, 1], [.8, 1, .82, .7]), .0105, .20, fuller=.55, n=76, col=hexc('aab2c0'), edgecol=hexc('fff0c8'))]
    o += [lathe([(0, -.150), (.008, -.148), (.020, -.138), (.026, -.125), (.020, -.112), (.013, -.104), (.013, -.100)], 10, stuff=METAL, col=GOLD, edge=.5), gem_((0, -.146, 0), (0, -1, 0), .013, (1, 1, 1), .6)] + [rune(.17 + .074 * i, .040, i, .0060) for i in range(10)]
    for i in range(10): a = i / 10 * TAU; o.append(lathe([(0, .002), (.0036, .002), (.0044, .001), (.0044, -.001)], 8, stuff=METAL, col=GOLD).map(frame((np.cos(a), 0, np.sin(a))) @ rot((1, 0, 0), PI / 2), (np.cos(a) * .017, .030, np.sin(a) * .017)))
    for g in (1, -1): o += [plate(np.array(round_([(0, 0), (.030, .020), (.075, .018), (.115, .055), (.115, .055), (.070, .048), (.045, .050), (.085, .085), (.085, .085), (.035, .065), (.0, .05)], 60)) * [g, 1] + A(0, .055), .010, .8, .0022, stuff=METAL, col=GOLD, tris=1100)]
    return o + [ball((0, .056, z * .013), .012, stuff=STONE, col=(1, 1, 1), slot=5, glow=.6) for z in (1, -1)]


# ---------------------------------------------------------------- his own sword: Tenthbell. Short, all of ash wood that his father carved; the pommel is a small bell. Asleep nobody draws it from its sheath
PALE = hexc('b8966a')
def _muoi(lit):
    m = GOLD if lit else hexc('8d8778'); o = [hilt(.175, .0140, hexc('c9b48c'), m, 'none', wood=PALE, gap=1.9), cross(.074, .0088, .046, -.012, 'ball', m)]
    o += [lathe([(0, -.158), (.021, -.158), (.0235, -.155), (.0195, -.145), (.0165, -.128), (.0145, -.112), (.0100, -.103), (.0100, -.094)], 20, stuff=METAL, col=m, edge=.5), lathe([(0, -.170), (.0050, -.167), (.0062, -.161), (.0045, -.156), (0, -.155)], 10, stuff=METAL, col=m), ring_(-.086, .0125, .010, m, .0025)]      # the bell and its tongue
    return o + [lathe([(0, .004), (.010, .003), (.0125, 0), (.0125, -.004)], 14, stuff=METAL, col=m, edge=.4).map(rot((1, 0, 0), g * PI / 2), (0, .046, g * .0120)) for g in (1, -1)] + [gem_((0, .046, g * .0135), (0, 0, g), .0070, (1, 1, 1) if lit else hexc('5a5e66'), .9 if lit else 0.) for g in (1, -1)]


@weapon('kiem', .70, .10, element='thanh', light=[(0, .40, 0), 'ffe2a0', .9, 2.6])
def kiem_muoi():
    """Tenthbell awake: a short bright blade with ten marks in it."""
    return _muoi(True) + [blade(.058, .70, lambda t: .0300 * np.interp(t, [0, .08, .6, 1], [.82, 1, .90, .80]), .0095, .24, fuller=.60, n=76, col=hexc('d8dee8'), edgecol=hexc('fff3cf'))] + [rune(.125 + .049 * i, .030, i, .0056) for i in range(10)]


def kiem_ngu():
    """The same asleep: grey, fast in its sheath; one notch in the wood for every year of a child, the last one never finished."""
    o = _muoi(False); y = np.linspace(.060, .700, 40); t = (y - y[0]) / (y[-1] - y[0]); w = np.interp(t, [0, .05, .8, 1], [.037, .0355, .031, .026]); d = np.interp(t, [0, .8, 1], [.0165, .0145, .0125]); IR = hexc('5e6068')
    o.append(tube(np.stack([0 * y, y, 0 * y], 1), np.stack([w, d], 1), 16, ref=A(1, 0, 0), shape=lambda a: 1 / (abs(np.cos(a)) ** 2.6 + abs(np.sin(a)) ** 2.6) ** (1 / 2.6), stuff=WOOD, col=PALE))
    def band(a, b, k, col): q = np.linspace(a, b, 7); u = (q - y[0]) / (y[-1] - y[0]); return tube(np.stack([0 * q, q, 0 * q], 1), np.stack([np.interp(u, t, w) + k * np.array([.3, 1, .8, .8, .8, 1, .3]), np.interp(u, t, d) + k * np.array([.3, 1, .8, .8, .8, 1, .3])], 1), 16, ref=A(1, 0, 0), stuff=METAL, col=col, edge=.3)
    o += [band(.056, .108, .0034, IR), band(.255, .275, .0028, IR), band(.640, .712, .0036, IR), ball((0, .716, 0), .0085, stuff=METAL, col=IR)]
    for i in range(20):
        L = .017 if i < 19 else .007
        for g in (1, -1): o.append(box((-.004 + (L - .017) / 2, .300 + .0165 * i, g * float(np.interp((.300 + .0165 * i - y[0]) / (y[-1] - y[0]), t, d))), (L, .0032, .0022), bevel=.0006, stuff=WOOD, col=hexc('3a2415')))
    return o


ALL['kiem_ngu'] = (kiem_ngu, dict(kind='do', tip=.7, root=.1, element='', light=None))


@weapon('kiem', .86, .10)
def kiem_linh(): return [hilt(.17, .0135, HIDE_, IRON, 'disc'), cross(.090, .0085, .045, .0, 'ball', IRON), blade(.055, .86, lambda t: .028 - .007 * t, .0085, .18, fuller=.45, col=STEEL)]


@weapon('kiem', .84, .10)
def kiem_cong():
    """The pedlar's curved sword, brass and a red tassel."""
    bow = lambda t: -.02 * np.sin(PI * t) + .11 * t ** 2.4
    return [hilt(.17, .0135, hexc('6a1f1c'), BRASS, 'nut'), cross(.070, .0080, .045, -.018, 'curl', BRASS), blade(.05, .84, lambda t: .030 * np.interp(t, [0, .6, .8, 1], [.8, 1.15, 1.35, .9]), .009, .26, back=lambda t: .018 + 0 * t, bow=bow, fuller=.25, col=hexc('c4c8cc')), tassel((0, -.115, 0), .13, RED, 22, 5), rune(.30, .03, 6, .006, hexc('b58a4a'), -.012, .0), rune(.38, .03, 2, .006, hexc('b58a4a'), -.012, .0)][:4]


@weapon('kiem', .82, .10)
def kiem_gi():
    """Left on the field of Camlann: notched, rusted, the tip gone."""
    g = np.random.default_rng(3); n = 60; t = np.linspace(0, 1, n); bite = lambda q: -np.interp(q, t, np.where(g.random(n) > .80, g.uniform(.002, .010, n), 0.)); b = blade(.055, .82, lambda q: .030 - .006 * q + bite(q), .008, .05, back=lambda q: .030 - .006 * q + bite(1 - q), fuller=.4, n=80, col=hexc('8a7466')); b.tint(lambda v, c: c * (.55 + .7 * fbm(v, 22))[:, None] + hexc('8a3e1c') * (.45 * smooth(.48, .62, fbm(v + 3, 18)))[:, None])
    return [hilt(.17, .0135, hexc('4a4038'), hexc('6a5244'), 'disc', gap=1.6), cross(.085, .0085, .045, .012, 'ball', hexc('6a5244')), b, vine(-.05, .20, .015, hexc('5a6a3a'), 1.6, .004, 3, leaves=5, lcol=hexc('6a7a3a'))]


@weapon('kiem', .92, .12, element='bang', light=[(0, .5, 0), '7fe0ff', .6, 2.2])
def kiem_bang():
    """A blade of lake ice that has not melted for a hundred winters."""
    o = [hilt(.18, .0135, hexc('3d5a7a'), SILVER, 'nut'), ring_(.042, .015, .018, SILVER), blade(.06, .92, lambda t: .036 * np.interp(t, [0, .1, .5, .75, 1], [.7, 1.1, .85, 1.0, .7]), .015, .34, fuller=-.25, stuff=STONE, col=hexc('4c9ada'), edgecol=hexc('d8f4ff'), glow=.03)]; g = np.random.default_rng(2)
    for i in range(12): s = 1 if i % 2 else -1; y = .05 + .012 * i + .02 * (i > 7) * (i - 7); o.append(crystal((s * .012, y, g.uniform(-.008, .008)), (s, .35 + .12 * i, g.uniform(-.3, .3)), .125 - .007 * i, .013 - .0005 * i, 5, i, stuff=STONE, col=hexc('5aa8e4'), glow=.04))
    return o + [light_(tube([[0, .10, z * .0165], [.004, .45, z * .013], [0, .80, z * .008]], [.0030, .0024, .0008], 5, n=14, stuff=GLOW, glow=.45)) for z in (1, -1)]


@weapon('kiem', .90, .12, element='lua', light=[(0, .5, 0), 'ff6a26', .7, 2.4])
def kiem_dot():
    """Ember blade: black iron with the forge still inside."""
    b = blade(.055, .90, lambda t: .034 * np.interp(t, [0, .15, .7, 1], [.7, .95, 1.1, .8]), .012, .22, fuller=.2, col=hexc('3a2c28'), edgecol=hexc('ff9a4a')); o = [hilt(.18, .014, hexc('3a1c14'), hexc('5a4038'), 'claw'), cross(.080, .010, .046, -.03, 'spike', hexc('4a3630')), b]
    return o + [crack((0, .09), (0, .82), (.0098, .0060), .0044, 4, .018, 15, 7, .9)] + [flames((0, .10, 0), .09, .026, 6, 3)]


@weapon('kiem', .88, .10, element='mau', light=[(.02, .5, 0), 'ff2c3e', .5, 2.0])
def kiem_mau():
    """Blood moon: a crescent that drinks."""
    o = [hilt(.18, .0135, hexc('2c1418'), hexc('7a3038'), 'nut', None), plate(round_([(-.012, .05), (-.030, .20), (-.010, .42), (.055, .66), (.150, .88), (.150, .88), (.125, .62), (.070, .38), (.050, .20), (.075, .10), (.075, .10), (.030, .055)], 90), .016, .5, .0028, holes=[round_([(.000, .22), (.012, .34), (.050, .50), (.050, .50), (.028, .34), (.018, .22)], 30)], stuff=METAL, col=hexc('7c2a34'), tris=3000), cross(.060, .0085, .042, .02, 'spike', hexc('6a3038')), ball((.030, .13, 0), .0135, stuff=STONE, col=(1, 1, 1), slot=5, glow=.6)]
    return o + [light_(tube(curve([[-.018, .20, z * .0066], [.002, .42, z * .0070], [.060, .64, z * .0066], [.125, .80, z * .004]], 24), np.stack([np.linspace(.0030, .0010, 24), np.full(24, .0010)], 1), 5, ref=A(1, 0, 0), stuff=GLOW, glow=.7)) for z in (1, -1)]


@weapon('kiem', .98, .12)
def lieu_manh():
    """A thin court sword with a basket of silver."""
    o = [hilt(.17, .0120, hexc('24304c'), SILVER, 'ball'), blade(.05, .98, lambda t: .0125 - .006 * t, .0070, .22, fuller=-.3, col=hexc('d4dae2')), lathe([(.012, .040), (.034, .046), (.047, .058), (.050, .060), (.047, .062), (.032, .052), (.012, .048)], 22, stuff=METAL, col=SILVER, edge=.3), cross(.075, .0055, .038, .0, 'ball', SILVER, 1.)]
    for a in (0, .9, -.9): P = [A(np.cos(a) * .046, .058, np.sin(a) * .046), A(np.cos(a) * .056, .0, np.sin(a) * .050), A(np.cos(a) * .040, -.060, np.sin(a) * .030), A(0, -.088, 0)]; o.append(tube(P, .0036, 7, n=18, stuff=METAL, col=SILVER))
    return o


# ---------------------------------------------------------------- heavy ones, for two hands
@weapon('nang', .90, .55, element='set', light=[(0, .74, 0), 'c98aff', 1.0, 3.0])
def bua_sam():
    """Thunder hammer: a cracked bell on a shaft; the second blow shows the name under it."""
    b = hexc('8f7a52'); o = [pole(-.52, .80, .0190, hexc('3a2e3e'), .0185), butt(-.48, .021, BRASS, .08), wrap(-.40, .12, .019, hexc('4a2f5a'), .010, .0045)] + [ring_(y, .020, .024, BRASS) for y in (.16, .44, .56)]
    prof = [(0, -.165), (.040, -.165), (.060, -.150), (.066, -.125), (.070, -.060), (.082, .020), (.104, .085), (.116, .105), (.116, .120), (.104, .126), (.096, .118), (.080, .090), (.070, .070), (0, .070)]; bell = lathe(prof, 40, stuff=METAL, col=b, edge=.12).map(rot((0, 0, 1), -PI / 2), (.01, .74, 0)); a = np.arctan2(bell.v[:, 2], bell.v[:, 1] - .74); bell.tint(lambda v, c: c * (.75 + .5 * fbm(v, 14))[:, None]); o.append(bell)
    for x, w in ((-.115, .0075), (-.055, .006), (.075, .007)): r = np.interp(x - .01, [-.15, -.125, -.06, .02, .085], [.060, .066, .070, .082, .104]) + .002; q = np.arange(36) / 36 * TAU; o.append(tube(np.stack([np.full(36, x), .74 + np.cos(q) * r, np.sin(q) * r], 1), w, 6, closed=True, stuff=METAL, col=GOLD, edge=.4))
    for i, (a0, s) in enumerate(((.5, 1), (2.6, 2), (4.6, 3))):
        g = np.random.default_rng(s); n = 10; x = np.linspace(.115, -.10, n); q = a0 + np.cumsum(g.normal(size=n)) * .16; r = np.interp(x - .01, [-.15, -.125, -.06, .02, .085, .105], [.060, .066, .070, .082, .104, .116]) + .0008; P = np.stack([x, .74 + np.cos(q) * r, np.sin(q) * r], 1); o.append(light_(tube(P, .0048 * np.linspace(1, .3, n), 5, stuff=GLOW, glow=.9)))
    o += [box((.0, .74, 0), (.052, .150, .050), bevel=.008, stuff=METAL, col=IRON), lathe([(0, .845), (.012, .842), (.022, .825), (.022, .800), (.014, .79)], 12, stuff=METAL, col=GOLD, edge=.3), light_(ball((.085, .74, 0), .030, 14, stuff=GLOW, glow=.45)), lathe([(0, 0), (.045, .004), (.050, .010), (.045, .018), (0, .020)], 24, stuff=METAL, col=IRON).map(rot((0, 0, 1), PI / 2), (-.155, .74, 0))]
    return o + [rune(.74, .05, 5, .0, x=0).map(rot((0, 1, 0), PI / 2), (-.176, 0, 0))]


@weapon('nang', .96, .55, element='lua', light=[(.08, .72, 0), 'ff6a26', .8, 2.8])
def riu_rong():
    """Dragonfang axe: the broken tooth of a dragon that warmed poor people's houses."""
    o = [pole(-.52, .84, .0190, hexc('4a2a20'), .0180, .10, 4), butt(-.48, .022, hexc('6a4030'), .09), wrap(-.42, .14, .019, hexc('6a241a'), .010, .0045), ring_(.18, .020, .024, COPPER), ring_(.52, .021, .03, COPPER)]
    o += [plate(round_([(.010, .84), (.060, .86), (.120, .97), (.120, .97), (.205, .86), (.225, .70), (.190, .55), (.110, .45), (.110, .45), (.080, .58), (.010, .62)], 90), .040, .42, .0034, stuff=BONE, col=BONEC, tris=3600, sharp=.03), box((0, .73, 0), (.060, .24, .056), bevel=.012, stuff=METAL, col=hexc('5a4038')), plate(round_([(-.020, .80), (-.07, .83), (-.150, .80), (-.150, .80), (-.09, .755), (-.115, .70), (-.115, .70), (-.06, .70), (-.02, .67)], 50), .026, .7, .003, stuff=BONE, col=BONEC * .8, tris=1300), crack((.030, .76), (.185, .82), (.0205, .0170), .0055, 3, .08), crack((.030, .69), (.170, .60), (.0205, .0150), .0055, 6, .08), crack((.035, .725), (.205, .715), (.0205, .0110), .0045, 8, .05)]
    for z in (1, -1): o += [gem_((0, .73, z * .028), (0, 0, z), .018, (1, 1, 1), .6)]
    return o + [spike((0, .86, 0), (0, 1, 0), .10, .016, (1, 0, 0), .3, 9, 8, stuff=BONE, col=BONEC)] + [spike((-.016, .60 - .05 * i, 0), (-1, .3, 0), .045, .009, (0, 1, 0), .4, 7, 6, stuff=BONE, col=BONEC * .9) for i in range(3)] + [flames((0, .90, 0), .10, .026, 5, 2, lean=(-.3, 0, 0))]


@weapon('nang', 1.24, .30)
def dai_kiem(): return [hilt(.36, .0150, HIDE_, STEEL, 'disc', down=.31), cross(.155, .0110, .055, -.045, 'ball', STEEL), blade(.07, 1.24, lambda t: .037 - .009 * t, .0110, .14, fuller=.5, n=80, col=STEEL), plate(np.array([(-.034, .13), (-.072, .165), (-.034, .185), (.034, .185), (.072, .165), (.034, .13)]), .016, .8, .0026, stuff=METAL, col=STEEL, tris=700)]


@weapon('nang', 1.22, .30, element='da', light=[(0, .6, 0), 'ffb050', .4, 2.0])
def dai_da():
    """A standing stone somebody put a grip on."""
    st = hexc('7c776c'); P = round_([(-.050, .09), (-.066, .30), (-.058, .62), (-.070, .90), (-.058, 1.10), (-.058, 1.10), (.010, 1.24), (.010, 1.24), (.062, 1.07), (.070, .80), (.060, .50), (.068, .25), (.050, .09)], 90); s = plate(P, .042, 1.2, .0042, stuff=STONE, col=st, tris=4200, sharp=.02); s.stuff[:] = BONE; s.tint(lambda v, c: c * (.62 + .75 * fbm(v, 13))[:, None] * (1 - .35 * smooth(.60, .72, fbm(v + 7, 9)))[:, None] + hexc('4a5a2c') * (.30 * smooth(.50, .66, fbm(v + 2, 11)) * smooth(.8, .1, v[:, 1]))[:, None])
    return [hilt(.36, .0165, hexc('4a3a2a'), IRON, 'none', down=.31), box((0, -.33, 0), (.05, .05, .045), rot((0, 0, 1), PI / 4), .008, stuff=BONE, col=st), box((0, .072, 0), (.190, .046, .060), bevel=.012, stuff=BONE, col=st * .85), wrap(.040, .055, .030, hexc('6a5236'), .008, .005, turns=2, stuff=CLOTH), s] + [rune(.24 + .145 * i, .075, i + 1, .0215) for i in range(6)]


@weapon('nang', 1.28, .30, element='lua', light=[(0, .7, 0), 'ff6a26', .7, 2.6])
def dai_lua():
    """A waving blade that looks like fire and behaves like it."""
    o = [hilt(.36, .0150, hexc('5a1c16'), hexc('8a5a3a'), 'ball', down=.31), cross(.150, .0115, .055, -.05, 'spike', hexc('7a4a34')), blade(.07, 1.28, lambda t: .034 - .006 * t, .0115, .16, wob=lambda t: .011 * np.sin(t * TAU * 5.5) * smooth(.05, .15, t), fuller=.35, n=120, col=hexc('b09a90'), edgecol=hexc('ffb070'))]
    return o + [light_(tube(np.stack([.0 + .010 * np.sin(np.linspace(.08, .92, 40) * TAU * 5.5), .07 + 1.21 * np.linspace(.08, .92, 40), np.full(40, z * .0088) * np.linspace(1, .7, 40)], 1), np.stack([np.linspace(.0050, .0015, 40), np.full(40, .0012)], 1), 6, ref=A(1, 0, 0), stuff=GLOW, glow=.75)) for z in (1, -1)] + [gem_((0, .056, z * .014), (0, 0, z), .014, (1, 1, 1), .6) for z in (1, -1)]


@weapon('nang', .86, .50)
def riu_tieu(): return [tube([[0, -.50, 0], [.012, -.30, 0], [0, 0, 0], [-.006, .35, 0], [0, .80, 0]], spread([[.022, .016], [.020, .0145], [.021, .0145], [.022, .015], [.023, .016]], 24), 12, n=24, ref=A(1, 0, 0), stuff=WOOD, col=ASH), wrap(-.10, .10, .021, hexc('5a4630'), stuff=CLOTH), plate(round_([(-.050, .79), (.030, .785), (.085, .80), (.140, .86), (.140, .86), (.165, .74), (.135, .62), (.135, .62), (.080, .69), (.030, .705), (-.050, .70)], 70), .042, .40, .0032, stuff=METAL, col=hexc('8b9096'), tris=2200, sharp=.02), lathe([(.0, .795), (.018, .797), (.018, .815), (0, .817)], 10, stuff=WOOD, col=ASH * .8)]


@weapon('nang', 1.0, .55)
def riu_doi():
    """Two moons of steel back to back."""
    h = round_([(.012, .90), (.060, .90), (.125, .98), (.125, .98), (.190, .86), (.195, .74), (.165, .60), (.110, .52), (.110, .52), (.065, .62), (.012, .64)], 80); o = [pole(-.52, .92, .0185, EBON, .0180), butt(-.48, .021, STEEL, .09), wrap(-.42, .14, .0185, hexc('2c3f5a'), .010, .0045)]; hole = np.stack([.085 + .017 * np.cos(np.arange(16) / 16 * TAU), .765 + .024 * np.sin(np.arange(16) / 16 * TAU)], 1)
    for g in (1, -1): o.append(plate(h * [g, 1], .030, .42, .0033, holes=[hole * [g, 1]], stuff=METAL, col=STEEL, tris=2700, sharp=.024))
    return o + [box((0, .77, 0), (.056, .27, .052), bevel=.010, stuff=METAL, col=IRON), lathe([(.024, .90), (.026, .92), (.014, .95), (.008, 1.02), (0, 1.06)], 10, stuff=METAL, col=STEEL, edge=.4), ring_(.18, .0195, .024, STEEL), ring_(.54, .0195, .024, STEEL)] + [ball((0, y, z * .026), .008, 8, stuff=METAL, col=GOLD) for y in (.68, .86) for z in (1, -1)]


@weapon('nang', 1.02, .55, element='bong', light=[(.05, .80, 0), 'cdbcff', .6, 2.4])
def riu_trang():
    """Waning moon."""
    n = 60; a = np.linspace(-2.15, 2.15, n); out = np.stack([.045 + .195 * np.cos(a), .80 + .205 * np.sin(a)], 1); a2 = a[::-1] * .93; inn = np.stack([.005 + .150 * np.cos(a2), .80 + .158 * np.sin(a2)], 1); o = [pole(-.52, .95, .0180, hexc('2b2856'), .0170), butt(-.48, .020, SILVER, .10), wrap(-.42, .14, .018, hexc('51458f'), .010, .0045), ring_(.18, .019, .022, SILVER)]
    o += [plate(np.concatenate([out, inn]), .024, .60, .0032, stuff=METAL, col=hexc('b8bede'), tris=3600, sharp=.016), box((.075, .80, 0), (.170, .026, .016), bevel=.004, stuff=METAL, col=SILVER), box((.060, .86, 0), (.150, .012, .012), rot((0, 0, 1), .25), .003, stuff=METAL, col=SILVER), box((.060, .74, 0), (.150, .012, .012), rot((0, 0, 1), -.25), .003, stuff=METAL, col=SILVER), lathe([(.018, .93), (.022, .945), (.010, .98), (0, 1.02)], 10, stuff=METAL, col=SILVER, edge=.4)]
    for i in range(5): q = -1.1 + i * .55; o += [light_(star(.017 - .003 * (i % 2), .30, 4, .005, stuff=GLOW, glow=.8).map(None, (.045 + .172 * np.cos(q), .80 + .178 * np.sin(q), z * .0095))) for z in (1, -1)]
    return o + [light_(ball((0, .80, 0), .024, 16, stuff=GLOW, glow=.35))]


@weapon('nang', .82, .50)
def bua_mo():
    """The miner's tool: a hammer one side, a pick the other."""
    o = [tube([[0, -.48, 0], [0, 0, 0], [0, .80, 0]], [.0195, .0185, .021], 12, n=16, stuff=WOOD, col=OAK), wrap(-.36, -.10, .0190, hexc('6b5236'), .010, .005, stuff=CLOTH), box((.075, .74, 0), (.110, .085, .080), bevel=.012, stuff=METAL, col=hexc('6e6a68')), box((.135, .74, 0), (.024, .098, .092), bevel=.010, stuff=METAL, col=hexc('8a8683')), box((0, .74, 0), (.060, .075, .056), bevel=.008, stuff=METAL, col=COPPER), spike((-.02, .745, 0), (-1, .12, 0), .26, .027, (0, -1, 0), .28, 12, 6, stuff=METAL, col=hexc('77726f'))]
    return o + [ring_(.655, .021, .03, COPPER), lathe([(0, .775), (.017, .777), (.017, .800), (0, .803)], 10, stuff=WOOD, col=OAK * .8)] + [ball((0, .74 + .02 * g, z * .029), .006, 8, stuff=METAL, col=IRON) for g in (1, -1) for z in (1, -1)]


@weapon('nang', .92, .55)
def chuy_gai():
    """Iron head with twenty-six thorns."""
    o = [pole(-.52, .72, .0175, EBON, .0170), butt(-.48, .020, IRON, .08), wrap(-.42, .14, .0175, hexc('3a2620'), .010, .0045), ring_(.18, .019, .022, IRON), ring_(.62, .020, .05, IRON), lathe([(.017, .66), (.028, .68), (.034, .71)], 12, stuff=METAL, col=IRON), ball((0, .79, 0), .078, 24, stuff=METAL, col=hexc('5f656d'))]; g = np.random.default_rng(1); i = np.arange(28); z = 1 - (i + .5) * 2 / 28; a = i * 2.39996; r = np.sqrt(1 - z * z); D = np.stack([r * np.cos(a), z, r * np.sin(a)], 1)
    for d in D:
        if d[1] > -.88: o.append(lathe([(.0165, 0), (.0135, .008), (.0, .052)], 7, stuff=METAL, col=STEEL * .85, edge=.3).map(frame(d) @ rot((1, 0, 0), PI / 2), A(0, .79, 0) + d * .073))
    q = np.arange(40) / 40 * TAU; return o + [tube(np.stack([np.cos(q) * .080, np.full(40, .79), np.sin(q) * .080], 1), .006, 6, closed=True, stuff=METAL, col=IRON)]


@weapon('nang', .90, .50, element='thanh', light=[(0, .70, 0), 'ffd98a', .5, 2.2])
def chuy_chuong():
    """A cracked chapel bell on a staff: it still rings, a little false."""
    b = hexc('b0883e'); o = [pole(-.52, .86, .0170, hexc('5a4632'), .0165), butt(-.48, .019, BRASS, .08), wrap(-.42, .12, .017, hexc('4a4038'), .010, .0045), ring_(.17, .018, .022, BRASS), ring_(.88, .020, .05, BRASS), ball((0, .925, 0), .020, stuff=METAL, col=BRASS)]
    bell = lathe([(.018, .865), (.042, .860), (.060, .840), (.068, .80), (.074, .73), (.088, .66), (.112, .610), (.118, .600), (.114, .592), (.104, .594), (.082, .655), (.064, .73), (.056, .82), (.018, .84)], 40, stuff=METAL, col=b, edge=.15); bell.tint(lambda v, c: c * (.72 + .5 * fbm(v, 12))[:, None] + hexc('3a8a78') * (.30 * smooth(.55, .7, fbm(v + 5, 10)))[:, None]); o.append(bell)
    for y, r, w in ((.815, .0665, .004), (.70, .0800, .005), (.645, .0935, .004)): q = np.arange(36) / 36 * TAU; o.append(tube(np.stack([np.cos(q) * r, np.full(36, y), np.sin(q) * r], 1), w, 6, closed=True, stuff=METAL, col=GOLD, edge=.4))
    o += [light_(tube(np.stack([np.cos(q) * r, y, np.sin(q) * r], 1), .0036, 5, stuff=GLOW, glow=.7)) for q, r, y in [(np.array([.2, .35, .15, .32, .22]), np.array([.119, .100, .086, .078, .071]), np.array([.60, .635, .68, .73, .79]))]]
    return o + [ball((0, .585, 0), .024, stuff=METAL, col=IRON), tube([[0, .60, 0], [0, .70, 0]], .008, 7, stuff=METAL, col=IRON)] + [rune(0, .040, k, 0., glow=.8).map(frame((np.cos(a), .12, np.sin(a))), (np.cos(a) * .0795, .757, np.sin(a) * .0795)) for k, a in enumerate(np.arange(6) / 6 * TAU + .5)]


@weapon('nang', 1.05, .60, element='bong', light=[(.1, .95, 0), '8a6aff', .4, 2.0])
def luoi_hai():
    """The reaper's scythe: wheat once, names now."""
    o = [tube([[.02, -.62, 0], [.0, -.30, 0], [0, 0, 0], [-.012, .45, 0], [0, .95, 0]], [.0165, .0175, .018, .0175, .0165], 11, n=26, stuff=WOOD, col=hexc('4a3a30')), wrap(-.08, .10, .0185, hexc('2c2430')), wrap(-.42, -.26, .0178, hexc('2c2430')), ring_(.86, .019, .026, IRON), ring_(.70, .019, .02, IRON)]
    o += [plate(round_([(-.03, .915), (-.03, .915), (-.02, 1.0), (.10, 1.035), (.28, .990), (.46, .85), (.56, .66), (.56, .66), (.44, .79), (.28, .885), (.12, .925)], 90), .018, .5, .0034, stuff=METAL, col=hexc('8c90a4'), tris=3400, sharp=.018), box((0, .955, 0), (.062, .085, .048), bevel=.010, stuff=METAL, col=IRON), spike((-.02, .975, 0), (-1, .35, 0), .11, .013, (0, 1, 0), .5, 8, 7, stuff=METAL, col=IRON)]
    return o + [light_(tube(curve([[.03, .985, z * .0092], [.20, .965, z * .0092], [.36, .875, z * .0085], [.48, .755, z * .005]], 26), np.stack([np.linspace(.0040, .0010, 26), np.full(26, .0010)], 1), 5, ref=A(0, 1, 0), stuff=GLOW, glow=.6)) for z in (1, -1)] + [tassel((-.012, .88, 0), .20, hexc('2a2430'), 24, 6), ball((0, 1.005, 0), .016, stuff=BONE, col=BONEC)]


# ---------------------------------------------------------------- knives, one in each fist
@weapon('dao', .40, .08)
def dao_san(): return [hilt(.125, .0125, HIDE_, BRASS, 'nut', wood=OAK), cross(.034, .0060, .036, .0, 'ball', BRASS), blade(.042, .40, lambda t: .022 * np.interp(t, [0, .7, 1], [.85, 1.1, .8]), .0075, .32, back=lambda t: .012 + 0 * t, bow=lambda t: .018 * t ** 2, fuller=.2, n=40, col=STEEL)]


@weapon('dao', .44, .08, element='bang', light=[(0, .25, 0), '7fe0ff', .3, 1.5])
def dao_suong(): return [hilt(.125, .0125, hexc('35506e'), SILVER, 'ball'), blade(.030, .44, lambda t: .024 * np.interp(t, [0, .3, 1], [.7, 1, .7]), .010, .45, back=lambda t: .016 + 0 * t, bow=lambda t: -.035 * np.sin(PI * t * .9) + .095 * t ** 2, fuller=-.2, n=44, stuff=STONE, col=hexc('5aaade'), edgecol=hexc('e0f6ff'), glow=.03), ring_(.032, .0145, .014, SILVER)] + [crystal((s * .008, .034, 0), (s, .5, 0), .055, .008, 5, 3 + s, stuff=STONE, col=(1, 1, 1), slot=5, glow=.4) for s in (1, -1)]


@weapon('dao', .42, .08, element='doc', light=[(0, .25, 0), '9cff38', .3, 1.5])
def dao_doc():
    """A spider's two fangs."""
    c = hexc('3a3444'); return [hilt(.125, .0125, hexc('2c3a1c'), hexc('5a5262'), 'claw'), spike((0, .02, 0), (0, 1, 0), .40, .023, (1, 0, 0), .24, 18, 10, stuff=HIDE, col=c), light_(ball((.004, .075, 0), .021, 12, 1.4, stuff=GLOW, glow=.30))] + [spike((s * .012, .045 + .025 * i, 0), (s, .7, .3 * (-1) ** i), .035, .005, (0, 1, 0), .5, 7, 6, stuff=HIDE, col=c * 1.3) for s in (1, -1) for i in range(3)] + [light_(tube([[.012, .14, z * .014], [.030, .26, z * .010], [.062, .36, z * .005]], [.0028, .0022, .0006], 5, n=12, stuff=GLOW, glow=.8)) for z in (1, -1)]


@weapon('dao', .42, .10, element='bong', light=[(0, .22, 0), '8a6aff', .3, 1.5])
def dao_bong():
    """Raven's claws: three hooks over the knuckles."""
    c = hexc('4a4f62'); o = [tube([[0, -.055, 0], [0, .055, 0]], .0125, 10, stuff=WOOD, col=EBON), wrap(-.045, .045, .0125, hexc('1f1c28')), ball((0, -.062, 0), .015, stuff=METAL, col=c), ball((0, .062, 0), .015, stuff=METAL, col=c), box((.040, 0, 0), (.014, .125, .026), bevel=.005, stuff=METAL, col=c), tube([[0, .06, 0], [.022, .066, 0], [.040, .055, 0]], .008, 8, n=8, stuff=METAL, col=c), tube([[0, -.06, 0], [.022, -.066, 0], [.040, -.055, 0]], .008, 8, n=8, stuff=METAL, col=c)]
    for i, y in enumerate((-.045, 0, .045)): L = .30 if i == 1 else .27; q = blade(0, L, lambda t: .0135 + 0 * t, .0070, .55, back=lambda t: .008 + 0 * t, bow=lambda t: .045 * t ** 2, fuller=-.1, n=36, col=hexc('5a6078'), edgecol=hexc('c4ccf0')).map(rot((0, 0, 1), -PI / 2 + .10 * (i - 1)), (.045, y, 0)); o += [q, light_(ball((.046, y, .014), .0055, 8, stuff=GLOW, glow=.8)), light_(ball((.046, y, -.014), .0055, 8, stuff=GLOW, glow=.8))]
    return o + [plume(.12, .012, hexc('20222c'), hexc('3f4a78'), .2 * s, 5 + s).map(rot((0, 0, 1), PI + s * .35), (0, -.065, 0)) for s in (1, -1)]


@weapon('dao', .44, .08, element='thanh', light=[(0, .22, 0), 'ffd98a', .3, 1.5])
def dao_vang():
    """A king's parrying pair."""
    return [hilt(.125, .0125, hexc('6a1a24'), GOLD, 'ball'), cross(.048, .0065, .038, -.022, 'gem', GOLD), blade(.045, .44, lambda t: .019 * np.interp(t, [0, .12, .5, 1], [.7, 1.1, .8, .7]), .0085, .40, fuller=.4, n=44, col=hexc('f0dca8'), edgecol=hexc('fffaf0')), rune(.12, .022, 7, .0058), rune(.17, .022, 4, .0055), gem_((0, .040, .011), (0, 0, 1), .009, (1, 1, 1), .5), gem_((0, .040, -.011), (0, 0, -1), .009, (1, 1, 1), .5)]


# ---------------------------------------------------------------- bows: held in the left fist, the arrow leaves to +x. ends: where the string is tied
def limbs(H, back, r, col, stuff=WOOD, tipb=.05, w=1.35, n=26):
    """Both arms of a bow: they sweep back to -x and flick forward at the ends."""
    t = np.linspace(0, 1, n); o = []
    for g in (1, -1): x = -back * np.sin(PI * .5 * t) ** 1.6 + tipb * smooth(.72, 1, t) ; P = np.stack([x, g * (.05 + (H - .05) * t), 0 * t], 1); rr = r * (1 - .62 * t); o.append(tube(P, np.stack([rr, rr * w], 1), 10, ref=A(1, 0, 0), stuff=stuff, col=col))
    return o, [(-back + tipb, H), (-back + tipb, -H)]


BOWS = {}


@weapon('cung', .62, .0, ends=[-.075, .60])
def cung_san(): o, e = limbs(.60, .125, .0145, hexc('8a5a34')); return o + [tube([[0, -.07, 0], [.006, 0, 0], [0, .07, 0]], .0165, 10, n=8, stuff=WOOD, col=hexc('6a4226')), wrap(-.055, .055, .0168, hexc('4a2f1e')), *[wrap(-.025, .025, .0122, hexc('a08a60'), .005, .003, stuff=CLOTH).map(rot((0, 0, 1), g * .24), (-.0375, g * .225, 0)) for g in (1, -1)], box((.014, .012, 0), (.022, .006, .030), bevel=.002, stuff=LEATHER, col=HIDE_)]


@weapon('cung', .70, .0, ends=[-.100, .68], element='la', light=[(0, 0, 0), '8af06a', .3, 1.8])
def cung_gac():
    """The white stag gave both its antlers."""
    o, e = limbs(.68, .160, .0160, BONEC, BONE, .06); jade = hexc('3f9a72'); o += [tube([[0, -.075, 0], [.008, 0, 0], [0, .075, 0]], .0180, 10, n=8, stuff=WOOD, col=hexc('5a3c26')), wrap(-.058, .058, .0182, hexc('2f5a3c')), ring_(.075, .018, .018), ring_(-.075, .018, .018)]
    for g in (1, -1):
        for i in range(4): t = .22 + .19 * i; x = -.160 * np.sin(PI * .5 * t) ** 1.6; y = g * (.05 + .63 * t); o.append(spike((x + .008, y, 0), (.9, g * .7, 0), .115 - .018 * i, .0092 - .001 * i, (0, g, 0), .45, 9, 7, stuff=BONE, col=BONEC))
        o += [leaf(.05, .016, hexc('5f9a44')).map(rot((0, 0, 1), -g * 1.0 + (PI if g < 0 else 0)), (-.02, g * .11, .014)), tassel((-.06, g * .33, 0), .09, RED, 12, 3), gem_((.018, g * .075, 0), (1, 0, 0), .010, (1, 1, 1), .5)]
    return o


@weapon('cung', .72, .0, ends=[-.110, .70], element='gio', light=[(0, 0, 0), '9cfff0', .4, 2.0])
def cung_gio():
    """Two wings of a storm bird, tied to a silver grip."""
    o, e = limbs(.70, .160, .0140, hexc('b8c4cc'), METAL, .05); o += [tube([[0, -.075, 0], [.008, 0, 0], [0, .075, 0]], .0170, 10, n=8, stuff=METAL, col=SILVER), wrap(-.055, .055, .0172, hexc('5a8f8a'))]; g_ = np.random.default_rng(2)
    for g in (1, -1):
        for i in range(12): t = .10 + .070 * i; x = -.160 * np.sin(PI * .5 * t) ** 1.6; y = g * (.05 + .65 * t); L = .20 - .009 * i; p = plume(L, .0165, hexc('e6f2ee') * g_.uniform(.85, 1.0), hexc('7ab8b0'), .16, i).map(rot((0, 0, 1), -.95 + .058 * i)); p = p if g > 0 else p.map(np.diag([1., -1, 1])); p.f = p.f if g > 0 else p.f[:, ::-1]; o.append(wind(p.map(None, (x + .004, y, .004 * (-1) ** i))))
    return o + [ball((.016, 0, z * .013), .008, stuff=STONE, col=(1, 1, 1), slot=5, glow=.6) for z in (1, -1)] + [light_(tube(np.stack([-.158 * np.sin(PI * .5 * t) ** 1.6 + .013, g * (.05 + .62 * t), 0 * t], 1), .0028, 5, stuff=GLOW, glow=.5)) for g in (1, -1) for t in [np.linspace(.12, .9, 20)]]


@weapon('cung', .66, .0, ends=[-.090, .64], element='lua', light=[(0, 0, 0), 'ff6a26', .4, 2.0])
def cung_tro():
    """Charred wood that never stopped glowing."""
    o, e = limbs(.64, .145, .0170, hexc('2e2422'), WOOD, .055); g_ = np.random.default_rng(6); o += [tube([[0, -.08, 0], [.008, 0, 0], [0, .08, 0]], .0190, 10, n=8, stuff=WOOD, col=hexc('2a1f1c')), wrap(-.058, .058, .0192, hexc('6a2a18')), ring_(.08, .019, .02, COPPER), ring_(-.08, .019, .02, COPPER)]
    for g in (1, -1):
        for s in (1, -1): t = np.linspace(.16, .93, 14); x = -.145 * np.sin(PI * .5 * t) ** 1.6 + .055 * smooth(.72, 1, t); o.append(light_(tube(np.stack([x + g_.normal(size=14) * .003, g * (.05 + .59 * t), s * .0205 * (1 - .60 * t)], 1), .0036 * (1 - .5 * t), 5, stuff=GLOW, glow=.9)))
        o += [spike((-.06 - .05 * i, g * (.30 + .13 * i), 0), (.9, g * .5, 0), .06, .008, (0, g, 0), .4, 7, 6, stuff=WOOD, col=hexc('2e2422')) for i in range(2)] + [flames((-.085, g * .62 - .01, 0), .075, .015, 4, 3 + g)]
    return o


@weapon('cung', .72, .0, ends=[-.070, .70], element='thanh', light=[(0, 0, 0), 'dfe8ff', .5, 2.2])
def cung_trang():
    """A silver moon with its horns apart."""
    n = 40; t = np.linspace(-1, 1, n); a = t * 1.12; P = np.stack([-.36 + .39 * np.cos(a) - .03, .78 * np.sin(a), 0 * a], 1); w = .030 * np.cos(t * PI / 2) ** .8 + .004; o = [tube(P, np.stack([w, w * .42 + .002], 1), 10, ref=np.stack([np.cos(a), np.sin(a), 0 * a], 1), shape=lambda b: 1 / (abs(np.cos(b)) ** 1.4 + abs(np.sin(b)) ** 1.4) ** (1 / 1.4), stuff=METAL, col=SILVER, edge=.25), wrap(-.055, .055, .030, hexc('3a4270'), .0085, .004)]
    o += [light_(star(.015 if i % 2 else .021, .30, 4, .005, stuff=GLOW, glow=.8).map(None, (-.36 + .39 * np.cos(q) - .03, .78 * np.sin(q), z * (.0125 if abs(q) < .5 else .009)))) for i in range(7) for q in [(-.84 + i * .28)] if abs(q) > .1 for z in (1, -1)]
    return o + [gem_((.034, 0, 0), (1, 0, 0), .015, (1, 1, 1), .6)] + [ball((-.36 + .39 * np.cos(1.12) - .03, g * .78 * np.sin(1.12), 0), .009, stuff=METAL, col=GOLD) for g in (1, -1)]


# ---------------------------------------------------------------- staves
@weapon('gay', 1.12, .80, element='hon', light=[(.10, .86, 0), '6fd8c4', 1.0, 3.2])
def gay_den():
    """The lamp of the pier: a woman lit it nine nights for her child."""
    o = [pole(-1.05, .96, .0165, hexc('5a4838'), .0155, .16, 9, .008), wrap(-.16, .12, .0170, hexc('3b5450'), stuff=CLOTH), butt(-1.0, .018, hexc('4c6a64'), .08)]; a = np.linspace(0, PI * 1.25, 18); hook = np.stack([.050 - .050 * np.cos(a), .96 + .075 * np.sin(a) + .02 * a / 3, 0 * a], 1); o.append(tube(hook, spread([.0155, .012, .007], 18), 9, stuff=WOOD, col=hexc('5a4838'))); e = hook[-1]; c = A(e[0] - .002, e[1] - .15, 0)
    o += [tube([e, c + A(0, .075, 0)], .0024, 5, stuff=METAL, col=IRON), lathe([(0, .078), (.008, .072), (.020, .058), (.046, .044), (.050, .038), (.044, .036)], 6, stuff=METAL, col=hexc('4f5a58'), edge=.3).map(None, c), lathe([(0, -.062), (.030, -.060), (.048, -.050), (.048, -.040), (.042, -.038)], 6, stuff=METAL, col=hexc('4f5a58'), edge=.3).map(None, c), light_(flames(c - A(0, .030, 0), .060, .020, 5, 4)), light_(ball(c - A(0, .008, 0), .017, 12, 1.2, stuff=GLOW, glow=.8))] + [tube([c + A(np.cos(q) * .042, -.040, np.sin(q) * .042), c + A(np.cos(q) * .042, .038, np.sin(q) * .042)], .0030, 5, stuff=METAL, col=IRON) for q in np.arange(6) / 6 * TAU]
    return o + [tassel((-.004, .93, .014), .22, hexc('b8c4b8'), 16, 3, .006), wrap(.80, .92, .0165, hexc('b8c4b8'), .006, .004, stuff=CLOTH)]


@weapon('gay', 1.30, .90, element='bang', light=[(0, 1.10, 0), '7fe0ff', 1.0, 3.2])
def gay_bang():
    """Frost crystal held by silver roots."""
    o = [pole(-1.08, .92, .0155, hexc('7f93ac'), .0150, .05, 2), butt(-1.02, .017, SILVER, .10), wrap(-.16, .12, .0158, hexc('3f6f9a')), ring_(.60, .0165, .02, SILVER), ring_(.90, .018, .03, SILVER), crystal((0, .98, 0), (0, 1, 0), .30, .040, 6, 2, stuff=STONE, col=(.75, .88, 1), slot=5, glow=.14)]
    for i in range(5): a = i / 5 * TAU; P = [A(np.cos(a) * .012, .90, np.sin(a) * .012), A(np.cos(a) * .062, .97, np.sin(a) * .062), A(np.cos(a) * .070, 1.06, np.sin(a) * .070), A(np.cos(a) * .040, 1.15, np.sin(a) * .040)]; o += [tube(P, spread([.0090, .0085, .006, .0015], 16), 7, n=16, stuff=METAL, col=SILVER, edge=.2), crystal((np.cos(a + .6) * .02, .95, np.sin(a + .6) * .02), (np.cos(a + .6), .9, np.sin(a + .6)), .10, .010, 5, i, stuff=STONE, col=hexc('6ab4ea'), glow=.05)]
    for r, h in ((.115, 1.10), (.090, 1.19)): q = np.arange(48) / 48 * TAU; o.append(light_(tube(np.stack([np.cos(q) * r, h + .012 * np.sin(q * 6), np.sin(q) * r], 1), .0024, 5, closed=True, stuff=GLOW, glow=.5)))
    return o


@weapon('gay', 1.22, .90, element='lua', light=[(0, 1.05, 0), 'ff7a30', 1.1, 3.4])
def gay_lua():
    """An unhatched fire in a nest of iron."""
    k = hexc('4a3630'); o = [pole(-1.06, .90, .0170, hexc('4a2a1e'), .0165, .18, 4, .006), butt(-1.0, .019, COPPER, .08), wrap(-.16, .12, .0178, hexc('6a2a18')), ring_(.84, .019, .035, COPPER), light_(ball((0, 1.03, 0), .050, 20, 1.30, stuff=GLOW, glow=.30))]
    for i in range(6): a = i / 6 * TAU; P = [A(np.cos(a) * .014, .87, np.sin(a) * .014), A(np.cos(a + .25) * .060, .94, np.sin(a + .25) * .060), A(np.cos(a + .5) * .066, 1.03, np.sin(a + .5) * .066), A(np.cos(a + .8) * .045, 1.12, np.sin(a + .8) * .045), A(np.cos(a + 1.) * .052, 1.17, np.sin(a + 1.) * .052)]; o.append(tube(P, spread([.0100, .0090, .0075, .005, .0010], 18), 7, n=18, stuff=METAL, col=k))
    return o + [flames((0, 1.07, 0), .16, .040, 7, 5)] + [spike((np.cos(a) * .015, .80 - .05 * i, np.sin(a) * .015), (np.cos(a), .7, np.sin(a)), .045, .007, (0, 1, 0), .4, 7, 6, stuff=METAL, col=k) for i in range(3) for a in np.arange(3) / 3 * TAU + i]


@weapon('gay', 1.18, .85, element='thanh', light=[(0, .98, 0), 'ffd98a', .9, 3.0])
def gay_chuong():
    """A pilgrim's staff with three small bells of the silent abbey."""
    o = [pole(-1.06, .90, .0160, hexc('7a5c3c'), .0155), butt(-1.0, .018, BRASS, .08), wrap(-.16, .12, .0165, hexc('5a504a')), ring_(.70, .017, .02, BRASS), ring_(.88, .018, .035, BRASS)]; q = np.arange(44) / 44 * TAU; o.append(tube(np.stack([np.cos(q) * .105, 1.02 + np.sin(q) * .115, 0 * q], 1), .0085, 8, closed=True, stuff=METAL, col=GOLD, edge=.3)); o += [tube([[0, .905, 0], [0, 1.135, 0]], .0062, 7, stuff=METAL, col=GOLD), tube([[-.105, 1.02, 0], [.105, 1.02, 0]], .0062, 7, stuff=METAL, col=GOLD), light_(ball((0, 1.02, 0), .026, 14, stuff=GLOW, glow=.6)), lathe([(0, 1.175), (.007, 1.17), (.011, 1.155), (.007, 1.14), (.007, 1.13)], 8, stuff=METAL, col=GOLD)]
    def bell(c, s): return [lathe([(0, .030), (.006, .029), (.014, .020), (.017, .0), (.025, -.022), (.027, -.026), (.022, -.026), (.013, -.002), (0, .012)], 18, stuff=METAL, col=BRASS, edge=.2).map(None, c, s), ball(A(*c) + A(0, -.026, 0) * s, .006 * s, 8, stuff=METAL, col=IRON), tube([A(*c) + A(0, .03, 0) * s, A(*c) + A(0, .046, 0) * s], .002, 5, stuff=METAL, col=GOLD)]
    return o + bell((.070, .888, 0), 1.1) + bell((-.070, .888, 0), 1.1) + bell((.0, .80, .040), 1.0) + [tube([[0, .86, .018], [0, .862, .04], [0, .846, .040]], .0028, 5, n=8, stuff=METAL, col=GOLD)] + [light_(star(.030, .28, 4, .006, stuff=GLOW, glow=.8).map(rot((0, 0, 1), PI / 4), (0, 1.02, z * .012))) for z in (1, -1)]


@weapon('gay', 1.16, .85, element='la', light=[(0, 1.02, 0), '8af06a', .9, 3.0])
def gay_gai():
    """A root of the old oak, still putting out leaves."""
    w = hexc('5a4430'); g = np.random.default_rng(3); o = [pole(-1.05, .80, .0165, w, .0200, .30, 11, .014), wrap(-.14, .10, .0195, hexc('6f6240'), stuff=CLOTH)]
    for i in range(6): a = i / 6 * TAU; s = 1 + .2 * (i % 2); P = [A(0, .78, 0) + A(np.cos(a), 0, np.sin(a)) * .010, A(np.cos(a + .3) * .055 * s, .87, np.sin(a + .3) * .055 * s), A(np.cos(a + .7) * .080 * s, .98, np.sin(a + .7) * .080 * s), A(np.cos(a + 1.2) * .060, 1.09, np.sin(a + 1.2) * .060), A(np.cos(a + 1.9) * .030, 1.15 + .03 * (i % 3), np.sin(a + 1.9) * .030)]; o.append(tube(P, spread([.0125, .0110, .0090, .0065, .0015], 22), 7, n=22, stuff=WOOD, col=w)); C = curve(P, 22); o += [leaf(.055 * g.uniform(.7, 1.2), .019, hexc('6a9a3a') * g.uniform(.75, 1.15)).map(frame(unit(C[k] * [1, 0, 1] + g.normal(size=3) * .02)) @ rot((0, 0, 1), g.uniform(-1.2, 1.2)), C[k]) for k in (9, 14, 18, 21)]
    return o + [crystal((0, .93, 0), (0, 1, 0), .13, .030, 7, 5, stuff=STONE, col=(1, 1, 1), slot=5, glow=.5), crystal((0, .96, 0), (0, -1, 0), .07, .028, 7, 6, stuff=STONE, col=(1, 1, 1), slot=5, glow=.5), vine(.25, .80, .0185, hexc('48602c'), 2.6, .005, 6, 0, None, 10, hexc('5f8a34'))]


@weapon('gay', 1.26, .90, element='thanh', light=[(0, 1.06, 0), 'ffe08a', 1.3, 3.6])
def gay_sao():
    """The crown's sun, taken down from the throne."""
    o = [pole(-1.08, .88, .0160, hexc('e8dcc4'), .0155), butt(-1.02, .018, GOLD, .10), wrap(-.16, .12, .0165, hexc('8a1a2a')), ring_(.55, .017, .024, GOLD), ring_(.62, .017, .014, GOLD), lathe([(.016, .82), (.026, .84), (.020, .87), (.032, .92), (.018, .945), (0, .95)], 12, stuff=METAL, col=GOLD, edge=.4), light_(ball((0, 1.06, 0), .046, 20, stuff=GLOW, glow=.55))]; q = np.arange(48) / 48 * TAU
    o.append(tube(np.stack([np.cos(q) * .072, 1.06 + np.sin(q) * .072, 0 * q], 1), np.tile([.008, .013], (48, 1)), 8, ref=np.stack([np.cos(q), np.sin(q), 0 * q], 1), closed=True, stuff=METAL, col=GOLD, edge=.3))
    for i in range(12): a = i / 12 * TAU; L = .115 if i % 2 == 0 else .070; d = A(np.cos(a), np.sin(a), 0); o.append(plate(np.array([(-.014, 0), (0, L), (.014, 0)]) if i % 2 == 0 else round_([(-.011, 0), (-.004, L * .5), (.010, L), (.010, L), (.012, L * .4), (.011, 0)], 20), .010, .9, .0024, stuff=METAL, col=GOLD, tris=350).map(rot((0, 0, 1), a - PI / 2), A(0, 1.06, 0) + d * .074))
    return o + [plate(np.array(round_([(0, 0), (.03, .03), (.085, .03), (.13, .075), (.13, .075), (.075, .065), (.03, .055)], 40)) * [g, 1] + A(0, .90), .009, .9, .0024, stuff=METAL, col=GOLD, tris=700) for g in (1, -1)] + [gem_((0, .895, z * .024), (0, 0, z), .011, hexc('ff5a6a'), .3) for z in (1, -1)]


# ---------------------------------------------------------------- arrows
@weapon('ten', .60, .0)
def mui_ten():
    """An arrow along y, its nock at the origin."""
    o = [tube([[0, 0, 0], [0, .70, 0]], .0042, 7, stuff=WOOD, col=ASH), plate(np.array([(0, .78), (.013, .715), (.004, .725), (.004, .695), (-.004, .695), (-.004, .725), (-.013, .715)]), .008, .8, .0016, stuff=METAL, col=STEEL, tris=400)]
    return o + [sheet(np.stack([np.stack([np.cos(a) * r, y, np.sin(a) * r], 1) for r, y in ((np.full(6, .004), np.linspace(.03, .15, 6)), (np.array([.012, .020, .021, .019, .013, .005]), np.linspace(.015, .14, 6)))], 1), .0010, (-np.sin(a), 0, np.cos(a)), hem=False, stuff=FEATHER, col=hexc('b8342c') if i == 0 else hexc('d8d2c4')) for i, a in enumerate(np.arange(3) / 3 * TAU)]


def thing(name, parts, meta, rays=48):
    """Writes one thing that has no bones."""
    p = join(parts if isinstance(parts, list) else [parts]); sk = Skel(); sk.meta = {k: v for k, v in meta.items() if v is not None}; p.w = None; ao = shade(p, rays, .10); save(OUT + '/' + name + '.bin', sk, p, None, .30 + .70 * ao); print(name, 'points', len(p.v), 'faces', len(p.f), 'size', np.ptp(p.v, 0).round(2)); return p


SLOTS = {'nuoc': '4fb6ff', 'bang': '7fe0ff', 'lua': 'ff6a26', 'set': 'c98aff', 'doc': '9cff38', 'bong': '8a6aff', 'thanh': 'ffd98a', 'mau': 'ff2c3e', 'gio': '9cfff0', 'la': '8af06a', 'da': 'ffb050', 'hon': '6fd8c4', '': 'cfe4ff'}


def make(name):
    f, m = ALL[name]; m = dict(m); parts = f(); R = rot((0, 1, 0), -PI / 2)      # the edge looks ahead (+z)
    parts = [q.map(R) for q in parts]
    if m['light']: x, y, z = m['light'][0]; m['light'] = [[-z, y, x], m['light'][1], m['light'][2], m['light'][3]]
    m['pal'] = {'5': m['light'][1] if m['light'] else SLOTS[m['element']]}; thing(('vk-' if m['kind'] not in ('ten', 'do') else 'vp-') + name, parts, m)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); names = sys.argv[1:] or list(ALL)
    if len(names) > 3:
        from multiprocessing import Pool
        with Pool(4) as p: p.map(make, names, chunksize=1)
    else: [make(n) for n in names]
