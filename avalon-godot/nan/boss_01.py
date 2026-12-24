"""Boss 1, the Gravekeeper Stag: a white stag as high as a house. It carries the graveyard of Camlann on its back and a soldier inside its skin.
Elen's red thread holds the skin together, runs through its antlers and carries the soldier's badge between them."""
from bosses import *
from beasts import _orb, _strip
from vu_bo import Way, _sm
RED = '430c0e'; EARTH = hexc('43352a'); MOSS = hexc('3f4a26'); JADE = hexc('8fe6bd')


class Stag(Quad):
    """Four long legs that bend like a deer's: the knee forward, the hock back."""
    gape = .5

    def __init__(s, J, r):
        super().__init__(J, r); sk = s.sk; wedge(sk, 'spine2', 'chest', (0, 1.85, .02), r['belly'])
        for S, e in (('L', 1), ('R', -1)): sk.add('gac' + S, 'head', A(e * .080, 2.90, 1.10), A(e * .8, 3.16, .74), .05)
    def hleg(s, p, S, x=0., y=0., z=0., pitch=0.):
        """When the haunches sink, the hock slides back and down and the hoof stays where it is."""
        m = A(1 if S == 'L' else -1, 1, 1); J = s.J; b = (J['htoe'] - J['hpaw']) * m; f = J['hpaw'] * m + A(m[0] * x, y, z) + (b - eul(pitch) @ b if pitch > 0 else 0); u = (J['hock'] - J['hpaw']) * m; o = p.glob('thigh' + S)[1]; need = .64 * (np.linalg.norm(J['shin'] - J['thigh']) + np.linalg.norm(J['hock'] - J['shin'])); down = 1 - smooth(.10, .46, y)
        q = np.clip(1.42 + pitch, 0., 1.20) * down * smooth(0, .34, 1 - np.linalg.norm(f + eul(pitch) @ u - o) / need); R = eul(pitch - q); h = f + R @ u; L = np.linalg.norm(h - o); h = o + (h - o) * (1 + (max(1., need / L) - 1) * (1 - down)); p.limb('thigh' + S, 'shin' + S, 'hock' + S, h, (m[0] * .12, 0, 1), (0, 0, 1), R); p.turn('hpaw' + S, q - max(pitch, 0) * .8); return p

    def step(s, q, duty, half, lift, heel, run):
        """At a gallop a hoof already travels back with the ground when it lands and still does when it leaves, so it never drags."""
        if not run: return super().step(q, duty, half, lift, heel, run)
        if q < duty: a = q / duty; return 0., half * (1 - 2 * a), 0.
        a = (q - duty) / (1 - duty); v = -2 * half * (1 - duty) / duty * .55; h1 = a ** 3 - 2 * a ** 2 + a; h2 = a ** 3 - a ** 2; z = -half + 2 * half * (3 * a ** 2 - 2 * a ** 3) + v * (h1 + h2)
        return lift * np.sin(PI * a ** .8), z, heel * 1.5 * np.sin(PI * a) ** 1.5 * (1 - .5 * a)

    TR = property(lambda s: ['hips', 'spine', 'spine2', 'chest', 'neck'])

    def body(s, p, y=0., z=0., pitch=0., bend=0., side=0., roll=0., neck=0., head=0., turn=0., jaw=0., x=0.):
        """As Quad's, over four joints of the back; the neck keeps level while the back rises."""
        p.move('hips', x, y, z); p.turn('hips', pitch - bend * .5, side * .4, roll)
        for b, w in (('spine', .30), ('spine2', .35), ('chest', .35)): p.turn(b, bend * w, side * .2, -roll * .2)
        p.turn('neck', neck * .5 - pitch * .5 - bend * .2, turn * .4, 0); p.turn('neck2', neck * .5 - pitch * .5 - bend * .3, turn * .35, 0); p.turn('head', head, turn * .35, 0); p.turn('jaw', jaw * s.gape); return p

    def fleg(s, p, S, x=0., y=0., z=0., pitch=0., fold=0.):
        g = 1 if S == 'L' else -1; m = A(g, 1, 1); J = s.J; p.turn('scap' + S, -z * .45 / J['scap'][1]); R = eul(pitch); b = (J['toe'] - J['paw']) * m; f = J['paw'] * m + A(g * x, y, z) + (b - R @ b if pitch > 0 else 0); p.limb('arm' + S, 'fore' + S, 'paw' + S, f, (g * .10, 0, 1), (0, 0, 1), R); return p


# ---------------------------------------------------------------- footwork on four feet
class Tread:
    """The feet of a beast that goes somewhere while it strikes (Dance of vu_bo.py is for two feet, this is for four).
    want(t) gives what the keys ask of the feet, seen from the body: rows LF RF LH RH of x (outwards), y, z, pitch. foot: where they stand at rest (x, z). A foot stands where it was set down until it has to go; then it is lifted, flown and set down, never both fore or both hind feet at once and rather one across from the other. What a key lifts goes with the body and stands where it comes down. In a leap of the Way all four are drawn up.
    at(t) gives where the root is, how high, the four rows as the body sees them (and how far each hoof is turned), what the back does about it, how far the head looks ahead into a turn, and the root's road once more, late: for what floats behind."""
    N = 120; SIDE = np.array([1, -1, 1, -1])

    def __init__(s, want, foot, secs, way=None, near=.08, quick=.25, high=.17, lean=1., tuck=.24, late=.11, hind=.35):
        n = s.n = int(np.ceil(secs * s.N)); tt = np.arange(n + 1) / s.N; s.secs, s.high, s.lean, s.tuck, s.hind = secs, high, lean, tuck, hind; s.f0 = np.asarray(foot, float); s.up = way.up if way else []; s.low = way.low if way else []; g = s.SIDE
        if way: r, end = way.road(); X = r(np.clip(tt, 0, end))
        else: X = np.zeros((n + 1, 3))
        s.X = X; W = s.W = np.stack([np.asarray(want(min(q / secs, 1.)), float).reshape(4, 4) for q in tt]); air = np.zeros(n + 1, bool)
        for a, b, h in s.up: air |= (tt > a) & (tt < b)
        c, d = np.cos(X[:, 2])[:, None], np.sin(X[:, 2])[:, None]; qx, qz = g * (s.f0[:, 0] + W[..., 0]), s.f0[:, 1] + W[..., 2]; G = np.stack([X[:, :1] + c * qx + d * qz, X[:, 1:2] - d * qx + c * qz, np.repeat(X[:, 2:], 4, 1)], 2)
        held = (W[..., 1] > .03) | air[:, None]; out = s.out = np.zeros((n + 1, 4, 5)); now = G[0].copy(); off = np.zeros((4, 5)); fly = [None] * 4; aloft = held[0].copy(); last = -1; size = lambda a, b: np.hypot(*(a[:2] - b[:2])) + .16 * abs(a[2] - b[2]); fade = np.exp(-1 / (s.N * .055)); mate = [1, 0, 3, 2]; cross = [3, 2, 1, 0]; tail = .80 * s.N
        for i in range(n + 1):
            for f in range(4):
                if held[i, f]:
                    if not aloft[f]: off[f] = [*(now[f] - G[i, f]), *out[max(i - 1, 0), f, 3:]]; aloft[f] = True; fly[f] = None
                    off[f] *= fade; now[f] = G[i, f] + off[f, :3]; out[i, f] = [*now[f], *off[f, 3:]]; continue
                aloft[f] = False
                if fly[f]:
                    i0, i1, a, b = fly[f]; u = (i - i0) / (i1 - i0)
                    if u >= 1: now[f] = b.copy(); fly[f] = None; last = f
                    else: w = _sm(.10, .93, u); m = size(a, b); now[f] = a + (b - a) * w; out[i, f] = [*now[f], min(high, .045 + .20 * m) * np.sin(PI * u) ** .70, min(.75, .25 + .9 * m) * (1. if f < 2 else hind) * np.sin(PI * np.clip(u / .8, 0, 1))]; continue
                out[i, f] = [*now[f], 0, 0]
            if air[i]: last = -1; continue
            rest = n - i; j = min(i + int(.22 * s.N), n); close = rest < tail; goal = lambda f, k: G[n if close else k, f]
            e = [max(size(goal(f, j), now[f]), .8 * size(goal(f, i), now[f])) for f in range(4)]
            for f in sorted(range(4), key=lambda f: -(e[f] - (.10 if f == last else 0))):
                if fly[f] or held[i, f] or e[f] < (.015 if close else near): continue
                m = mate[f]; go = [q for q in range(4) if fly[q]]
                if held[i, m] and e[f] < .45: continue
                if fly[m] and (i - fly[m][0]) / (fly[m][1] - fly[m][0]) < (.82 if e[f] < .5 else .5): continue
                if len(go) > 1 or go and go[0] != cross[f] and go[0] != m and e[f] < .30: continue
                T = int(np.clip(quick - .10 * (e[f] - .3), .17, .30) * s.N); i1 = min(i + T, n)
                if i1 - i < 8 or held[i:min(i1 + 6, n + 1), f].any(): continue
                to = goal(f, min(i1 + int(.09 * s.N), n)).copy()
                if size(to, now[f]) < .012: continue
                fly[f] = (i, i1, now[f].copy(), to)
        for f in range(4): d_ = G[n, f] - out[n, f, :3]; s.off = max(getattr(s, 'off', 0.), float(np.hypot(*d_[:2]))); out[:, f, :3] += d_ * _sm(n - .25 * s.N, n, np.arange(n + 1))[:, None]
        w_ = np.hanning(int(.16 * s.N) | 1); w_ /= w_.sum(); v = np.gradient(X[:, :2], 1 / s.N, axis=0); a = np.gradient(v, 1 / s.N, axis=0); a = np.stack([np.convolve(a[:, q], w_, 'same') for q in range(2)], 1); c, d = c[:, 0], d[:, 0]; s.push = np.stack([c * a[:, 0] - d * a[:, 1], d * a[:, 0] + c * a[:, 1]], 1); s.speed = np.convolve(np.hypot(*v.T), w_, 'same')
        k = int(.17 * s.N); ah = X[np.minimum(np.arange(n + 1) + k, n), 2] - X[:, 2]; s.ahead = np.convolve(np.pad(np.clip(ah, -.8, .8), len(w_) // 2, 'edge'), w_, 'valid'); L = X.copy(); q = 1 - np.exp(-1 / (s.N * late))
        for _ in range(2):
            for i in range(1, n + 1): L[i] = L[i - 1] + (L[i] - L[i - 1]) * q
        k = _sm(n - .5 * s.N, n, np.arange(n + 1))[:, None]; s.L = L * (1 - k) + X * k

    def at(s, t):
        x = np.clip(t, 0, 1) * s.secs * s.N; i = min(int(x), s.n - 1); u = min(x - i, 1.); mix = lambda q: q[i] * (1 - u) + q[i + 1] * u; X, o, w, ts = mix(s.X), mix(s.out), mix(s.W), t * s.secs; qs = [(np.clip((ts - a) / (b - a), 0, 1), h) for a, b, h in s.up]; y = sum(h * 4 * q * (1 - q) for q, h in qs); tk = sum(min(1., h / .45 + .25) * (1 - np.abs(2 * q - 1) ** 4) for q, h in qs); c, d = np.cos(X[2]), np.sin(X[2]); r = np.zeros((4, 5))
        dx, dz = o[:, 0] - X[0], o[:, 1] - X[1]; r[:, 0] = s.SIDE * (c * dx - d * dz) - s.f0[:, 0]; r[:, 2] = d * dx + c * dz - s.f0[:, 1]; r[:, 1] = w[:, 1] + o[:, 3] + s.tuck * tk * np.array([1.15, .85, .9, 1.1]); r[:, 3] = w[:, 3] + o[:, 4] + tk * np.array([1.1, 1.1, .6 * s.hind, .6 * s.hind]); r[:, 4] = o[:, 2] - X[2]
        a = mix(s.push); low = .030 * min(mix(s.speed), 1.8) + sum(q * np.exp(-((ts - b) / .09) ** 2) for b, q in s.low); return X, y, r, (float(np.clip(-.012 * a[1], -.10, .10)) * s.lean, float(np.clip(.012 * a[0], -.12, .12)) * s.lean, low), float(np.clip(mix(s.ahead), -.7, .7)), mix(s.L)


def carried(p, X, y):
    """Takes the whole body along its road."""
    p.turn('root', 0, X[2], 0); return p.move('root', X[0], y, X[1])


# ---------------------------------------------------------------- antlers
BEAM = ((.080, 2.90, 1.10), (.20, 3.00, .97), (.46, 3.06, .82), (.80, 3.16, .74), (1.10, 3.36, .78), (1.32, 3.62, .88), (1.40, 3.84, .98))
PALM = unit(A(-.50, .62, .60))      # where the flat of the palm looks: up, ahead and to the middle, so it is seen from the camera
TINES = (  # share of the beam, how far out on the palm (-1 back edge, 1 front edge), direction, length, thickness, curl
    (.05, 0, (.30, .05, 1.), .66, .038, .60), (.17, 0, (.50, .10, .90), .54, .034, .60), (.36, 0, (.20, .30, 1.), .62, .038, .50), (.50, -1, (.25, .55, -.90), .46, .036, .35),
    (.58, 1, (-.10, .45, 1.), .66, .042, .45), (.70, 1, (.05, .80, .85), .66, .042, .30), (.82, 1, (-.10, 1., .55), .62, .040, .15), (.94, .8, (.10, 1., .15), .56, .038, .05), (1., -.2, (.60, 1., -.10), .50, .036, .10), (.90, -1, (.90, .55, -.35), .50, .036, .35), (.72, -1, (.75, .40, -.75), .52, .036, .40))


def antler(side, broken=(), grow=None):
    """One antler, wide as a tree: a beam, a palm like that of the giant deer of old, and tines that end in jade. Gives its clay, its skin and the tips."""
    m = A(side, 1, 1); B = curve(BEAM, 60); at = lambda s: B[int(round(min(s, 1.) * 59))]; c = Clay((-.14, 2.76, .02), (2.02, 4.40, 1.98), .0085); t = np.linspace(0, 1, 16); c.path(curve(BEAM, 16), .068 - .026 * t, .02); tips = []; wide = lambda s: .27 * smooth(.40, .72, s) * (1 - .35 * smooth(.8, 1., s))
    for s in np.linspace(.46, 1.0, 9): i = min(int(s * 59), 56); d = unit(B[i + 3] - B[i - 3]); n = unit(PALM - d * (PALM @ d)); c.ball(at(s), (.13, .030, wide(s) + .02), .05, turn=np.stack([d, n, np.cross(d, n)], 1))
    for i, (s, e, d, L, r, up_) in enumerate(TINES):
        j = min(int(s * 59), 56); f = unit(B[j + 3] - B[max(j - 3, 0)]); n = unit(PALM - f * (PALM @ f)); w_ = np.cross(f, n); w_ = w_ if w_[2] > 0 else -w_; o = at(s) + w_ * e * wide(s) * .8; d = unit(A(*d)); cut = .42 if i in broken else 1.; q = np.linspace(0, cut, 9)[:, None]; T = o + d * L * q + A(0, 1, 0) * L * up_ * q ** 2; T = curve(T, 22); q = np.linspace(0, cut, 22)[:, None]; w = r * (1 - q[:, 0] ** 1.5 * .90); c.cone(T[0], T[3], w[0] * 1.12, w[3], .05); c.path(T, w, .004); tips.append((T[-1], unit(T[-1] - T[-2]), i in broken))
    c.cone(BEAM[0], A(*BEAM[0]) + A(.012, .035, -.01), .094, .088, .012)      # the burr
    c.bend(lambda p: (grain(p, 26., 2.) - .5) * .007 + (np.abs(grain(p, 8., 4.) - .5) - .12) * .012, .03)
    c.bend(lambda p: (grain(p, 60., 7.) - .5) * .006 - .007 * smooth(.42, .5, grain(p * A(1, .35, 1), 34., 5.)) * smooth(.62, .5, grain(p * A(1, .35, 1), 34., 5.)), .02)      # old bone: grooves and pores
    p = lump(c.part(26000 if side > 0 else 25000, stuff=BONE, slot=0)); v = p.v; far = np.linalg.norm(v - A(*BEAM[0]), axis=1); tip = np.min([np.linalg.norm(v - q, axis=1) if not br else np.full(len(v), 9.) for q, _, br in tips], 0); k = smooth(.0, .60, far); base = hexc('2f261e') * (1 - k[:, None]) + hexc('b9ac90') * k[:, None]; j = smooth(.20, .02, tip); old = smooth(.40, .62, fbm(v * A(1, .5, 1), 5.5))[:, None]; p.col = base * (.62 + .6 * fbm(v, 7.)[:, None]) * (1 - .32 * old) * (1 - .5 * smooth(.50, .60, grain(v * A(1, .4, 1), 30., 5.))[:, None]) * (1 - j[:, None]) + JADE * .62 * j[:, None]; p.glow = .10 * j ** 2; p.edge = .5 * smooth(.02, .0, tip)
    if grow is not None:      # enraged: taller, charred, and the fire shows in the cracks
        o = A(*BEAM[0]); G = A(*grow); lift = lambda q: o + (q - o) * (1 + (G - 1) * smooth(0, .35, np.linalg.norm(np.atleast_2d(q) - o, axis=1))[:, None]); r_ = np.abs(fbm(v * A(1, .7, 1), 4.6) - .5); k = smooth(.017, .003, r_) * smooth(.10, .5, far) * (.25 + .75 * smooth(.42, .6, fbm(v, 1.7))); p.col = p.col * (.34 + .5 * j[:, None]) * (1 - k[:, None]) + hexc('17a35e') * k[:, None]; p.glow = np.maximum(p.glow * 2, .32 * k)
        p.v = lift(p.v); p.n = unit(p.n / G); tips = [(lift(q)[0], unit(d * G), br) for q, d, br in tips]; B = list(lift(np.array(B)))
    if side < 0: p = wind(p.flip())
    return c, p, [(q * m, d * m, br) for q, d, br in tips], [q * m for q in B]


# ---------------------------------------------------------------- what stands on its back
def stone(kind, w, h, seed, col='6f7069', torn=False):
    """A grave stone standing on (0,0,0), looking to +z, sunk a little into the ground. No name on it. torn: pulled out of the ground, with a clod of the grave and its roots still hanging on it, and the fire in its cracks."""
    d = .075; c = Clay((-w - .06, -.22, -.12), (w + .06, h + .30, .12), .0075)
    if kind == 'round': c.block((0, h * .40 - .10, 0), (w * .5, h * .40 + .10, d * .5), .012); c.ball((0, h * .76, 0), (w * .5, w * .52, d * .62), .008)
    if kind == 'gable': c.block((0, h * .38 - .10, 0), (w * .5, h * .38 + .10, d * .5), .012); c.block((0, h * .74, 0), (w * .36, w * .36, d * .48), .012, .01, turn=rot((0, 0, 1), PI / 4))
    if kind == 'broken': c.block((0, h * .45 - .10, 0), (w * .5, h * .45 + .10, d * .5), .012); c.block((w * .30, h * 1.05, 0), (w * .8, h * .22, .3), .0, .004, '-', rot((0, 0, 1), -.55))
    if kind == 'cross':
        c.block((0, h * .45 - .10, 0), (w * .15, h * .52 + .10, d * .55), .014); c.block((0, h * .72, 0), (w * .50, w * .14, d * .50), .014, .01); a = np.linspace(0, TAU, 25); c.path(np.stack([np.sin(a) * w * .34, h * .72 + np.cos(a) * w * .34, 0 * a], 1), np.full(25, .030), .012); c.block((0, .02, 0), (w * .30, .09, d * .95), .02, .02)
    if kind in ('round', 'gable'):
        i = Clay(c.lo, c.lo + (c.n - 1) * c.res, c.res); i.block((0, h * .42, d * .55), (w * .37, h * .30, .022), .01); c.d = np.maximum(c.d, -i.d)      # an empty field where the name should be
    z = d * .5; f = w / .30
    if kind == 'round':      # a skull in relief, as they cut them then
        c.ball((0, h * .82, z), (.050 * f, .054 * f, .026), .006); c.block((0, h * .82 - .050 * f, z), (.028 * f, .022 * f, .018), .008, .006); [c.ball((e * .020 * f, h * .82 - .004 * f, z + .026), (.013 * f, .015 * f, .016), .003, '-') for e in (1, -1)]; c.cone((0, h * .82 - .022 * f, z + .03), (0, h * .82 - .034 * f, z + .03), .006 * f, .009 * f, .002, '-')
    if kind == 'gable': c.block((0, h * .80, z), (.012 * f, .070 * f, .014), .003, .002); c.block((0, h * .82, z), (.044 * f, .012 * f, .014), .003, .002)
    if kind in ('round', 'gable'): [c.block((e * w * .44, h * .36, z), (.012, h * .34, .012), .004, .003) for e in (1, -1)]; c.block((0, .015, 0), (w * .58, .045, d * .85), .012, .006)      # a raised border, a foot
    if kind == 'broken': c.block((-w * .12, h * .50, 0), (.007, h * .7, .3), .0, .003, '-', rot((0, 0, 1), .42))
    [c.ball((w * .5 * np.cos(k), h * (.5 + .45 * np.sin(k)), .03 * (-1) ** i), (.045 * f, .05 * f, .06), .008, '-') for i, k in enumerate((.35 + seed, 2.2 + seed * .7, 4.1 + seed * 1.3))]      # bites out of the edge
    hewn(c, .013, 6., .012, 4., .06, seed); p = c.part(4200 if kind != 'cross' else 5200, stuff=BONE); weather(p, col, .62, seed, 4., .06, moss=.8, mosscol='434d28'); lo = smooth(.16, -.02, p.v[:, 1])[:, None]; run = smooth(.50, .66, fbm(p.v * A(3.2, .35, 1.) + seed, 5.))[:, None]; p.col = (p.col * (1 - .6 * lo) + EARTH * .6 * lo) * (1 - .40 * run)      # rain has run down it
    if not torn: return p
    r_ = np.abs(fbm(p.v + seed, 4.5) - .5); k = smooth(.016, .003, r_) * smooth(.42, .58, fbm(p.v + seed, 2.2)); p.col = p.col * (.72 - .5 * smooth(.05, .01, r_))[:, None] * (1 - k[:, None]) + hexc('12804a') * k[:, None]; p.glow = .34 * k
    g = np.random.default_rng(seed + 40); e = Clay((-w * .5 - .16, -.30, -.20), (w * .5 + .16, .14, .20), .012); e.ball((0, -.03, 0), (w * .47, .075, .095), 0); [e.ball((g.uniform(-.45, .45) * w, -.09 - .05 * g.random(), g.uniform(-.04, .04)), (.07, .06, .06), .03) for _ in range(4)]; e.bend(lambda q: (grain(q, 14., seed) - .5) * .05 + (grain(q, 34., seed) - .5) * .02, .05); q = e.part(1500, stuff=CLOTH); q.col = EARTH * (.30 + .60 * fbm(q.v, 12.)[:, None]); q.col = q.col * (.65 + .5 * smooth(-.14, .06, q.v[:, 1]))[:, None]; rs = []
    for i in range(7): x = g.uniform(-.46, .46) * w; L = g.uniform(.16, .36); rs.append(tube(curve([(x, -.04, g.uniform(-.05, .05)), (x + g.normal() * .05, -.10 - L * .4, g.uniform(-.07, .07)), (x + g.normal() * .10, -.10 - L, g.uniform(-.09, .09))], 7), np.linspace(.014, .002, 7) * g.uniform(.7, 1.3), 5, stuff=WOOD, col=hexc('3a2c20')))
    return join([p, q] + rs)


def arrow(L=.62, col='8a2a24'):
    q = [tube([[0, 0, 0], [0, L, 0]], .0085, 6, n=3, stuff=WOOD, col=hexc('6e5638'))]
    for w in (0, 2.09, 4.19): u = np.linspace(0, 1, 5); q.append(sheet(np.array([[[0, L - .17 + .17 * k, 0], [.040 * np.sin(PI * (.12 + .74 * k)), L - .19 + .17 * k, 0]] for k in u]), .003, (0, 0, 1), hem=False, stuff=FEATHER, col=hexc(col)).map(rot((0, 1, 0), w)))
    return join(q)


def sword():
    bl = [(-.034, .16), (-.030, .55), (-.012, .60), (.010, .52), (.030, .62), (.034, .16)]; return join([slab([(-.034, 0), (-.034, .52), (0, .52), (.034, .52), (.034, 0)], .016, .006, stuff=METAL, slot=3, col=(.8, .8, .82)), box((0, .535, 0), (.27, .032, .036), None, .008, stuff=METAL, slot=3, col=(.62, .52, .36)), tube([[0, .55, 0], [0, .70, 0]], .016, 8, n=4, stuff=LEATHER, col=hexc('4a2a20')), _orb((0, .725, 0), .030, 10, (1, 1, .7), stuff=METAL, slot=3, col=(.62, .52, .36))])


def stag(name, rage=False):
    """The whole boss. rage: his second form, which the game puts in his place at the burst of 'phase' (CHUAN-TRUM.md); the same bones and moves."""
    J = dict(hips=(0, 1.86, -.78), spine=(0, 1.86, -.28), chest=(0, 1.82, .30), neck=(0, 2.02, .70), neck2=(0, 2.42, .98), head=(0, 2.78, 1.14), nose=(0, 2.40, 1.62), jaw=(0, 2.66, 1.24), chin=(0, 2.36, 1.52), ear=(.105, 2.86, 1.06), eartip=(.37, 2.90, .96), scap=(.17, 2.02, .50), arm=(.235, 1.32, .52), fore=(.235, .74, .58), paw=(.235, .22, .54), toe=(.235, .06, .63), thigh=(.20, 1.74, -.76), shin=(.265, 1.28, -.50), hock=(.235, .80, -.98), hpaw=(.235, .22, -.90), htoe=(.235, .06, -.81))
    r = dict(hips=.24, belly=.26, chest=.32, neck=.21, head=.12, scap=.16, arm=.10, fore=.062, paw=.052, thigh=.21, shin=.105, hock=.058, hpaw=.052); Q = Stag(J, r); J = Q.J; sk, M = Q.sk, Q.M; g = np.random.default_rng(11); LEGS = sum((list(a) + list(b) for a, b in (Q.legs('L'), Q.legs('R'))), [])
    # ---- the body
    c = Clay((-.58, -.01, -1.35), (.58, 3.06, 1.42), .0095); c.ball((0, 1.68, .36), (.315, .46, .43), 0); c.ball((0, 1.74, -.14), (.285, .35, .52), .20); c.ball((0, 1.82, -.72), (.265, .31, .36), .20); c.ball((0, 2.03, .30), (.15, .17, .36), .16); c.path([A(0, 1.90, .52), A(0, 2.34, .88), A(0, 2.70, 1.08)], [.285, .195, .135], .16, flat=(.82, 1, 1)); c.ball((0, 1.55, .66), (.19, .30, .20), .14)
    c.cone(J['scap'], J['arm'], .185, .112, .10, sym=True); c.path([J['arm'], J['arm'] * .5 + J['fore'] * .5 + A(0, 0, .01), J['fore'] + A(0, .04, 0), J['fore'], J['fore'] * .5 + J['paw'] * .5, J['paw']], [.122, .086, .056, .066, .035, .052], .035, sym=True); c.path([J['thigh'] + A(.02, .02, .04), J['shin'], J['shin'] * .5 + J['hock'] * .5 + A(0, 0, .02), J['hock'], J['hock'] * .5 + J['hpaw'] * .5, J['hpaw']], [.240, .138, .068, .058, .036, .052], .05, sym=True)
    c.ball(J['fore'] + A(0, .005, .026), (.064, .080, .052), .016, sym=True); c.ball(J['fore'] + A(0, .045, -.050), (.026, .040, .026), .018, sym=True); c.ball(J['arm'] * .72 + J['fore'] * .28 + A(.012, 0, .020), (.066, .19, .078), .04, sym=True); c.cone(J['fore'] + A(0, -.06, -.046), J['paw'] + A(0, .05, -.040), .017, .021, .009, sym=True); c.cone(J['arm'] + A(-.01, .02, -.10), J['fore'] + A(0, .10, -.045), .040, .018, .03, sym=True)      # the knob of the knee, the sinew behind the shank
    c.ball(J['hock'] + A(0, .085, -.062), (.029, .058, .036), .022, sym=True); c.ball(J['hock'] + A(0, .0, .012), (.050, .064, .046), .025, sym=True); c.cone(J['hock'] + A(0, .11, -.066), J['shin'] * .62 + J['hock'] * .38 + A(.0, .02, -.105), .017, .034, .014, sym=True); c.cone(J['hock'] + A(0, -.05, -.044), J['hpaw'] + A(0, .05, -.040), .016, .020, .009, sym=True); c.ball(J['shin'] * .74 + J['hock'] * .26 + A(.02, .02, .0), (.070, .17, .095), .045, sym=True); c.ball(J['shin'] + A(.02, .0, .075), (.056, .075, .046), .03, sym=True)      # hock, heel sinew, shank, knee cap
    c.cone((.16, 2.015, -.60), (.245, 1.925, -.63), .040, .030, .055, sym=True); c.cone((.07, 1.98, -1.02), (.115, 1.86, -1.085), .045, .038, .05, sym=True); c.ball((.300, 1.80, -.44), (.055, .16, .12), .06, '-', sym=True); c.ball((.330, 1.60, -.93), (.055, .15, .055), .05, '-', sym=True)      # hip bones stand out, the flanks have fallen in
    for i in range(7): z = .30 - i * .105; c.path(curve([(.20, 2.00 - .012 * i, z), (.318 - .006 * i, 1.72, z - .05), (.20, 1.42 + .018 * i, z + .02)], 9), [.013] * 9, .045, sym=True)      # ribs: it has eaten little
    for a, b in (((.235, 1.24, .60), (.235, .84, .60)), ((.22, 1.72, .72), (.26, 1.46, .66))): c.cone(a, b, .035, .025, .06, sym=True)
    c.bend(lambda p: (np.abs(grain(p * A(1, .55, 1), 13., 8.) - .5) - .12) * -.016 + .0045 * smooth(.62, .8, grain(p * A(1, .4, 1), 30., 4.)), .03)      # loose hide, veins
    # the breast stands open: under the skin lies a soldier's iron
    slit = Clay(c.lo, c.lo + (c.n - 1) * c.res, c.res); slit.ball((0, 1.74, .86), (.105, .34, .30), 0); rind = c.like(); iron = c.like(); iron.d = np.maximum(c.d + .045, slit.d - .045); c.d = np.maximum(c.d, -np.minimum(np.maximum(slit.d, -(rind.d + .11)), .2)); c.bend(lambda p: -.018 * np.exp(-(np.abs(slit.at(p) - .012) / .014) ** 2) * (p[:, 2] > .4), .03)
    p = c.part(42000, stuff=HAIR, slot=1); v = p.v; furry(p, 1.25, .12); low = smooth(1.15, .35, v[:, 1])[:, None]; blot = fbm(v, 3.2)[:, None]; old = smooth(.42, .66, fbm(v * A(1.3, .6, 1.), 5.2))[:, None]; p.col = np.ones((len(v), 3)) * (.80 + .30 * blot) * (1 - .22 * smooth(1.6, 1.30, v[:, 1])[:, None]) * (1 - .20 * old) * (1 - .22 * smooth(.45, .62, grain(v * A(1, .3, 1), 24., 3.))[:, None]); second(p, .90 * low[:, 0] + .38 * smooth(.52, .70, blot[:, 0]) * (v[:, 1] > 1.0) + .5 * smooth(-1.0, -1.12, v[:, 2])); ins = (slit.at(v) < -.004) & (v[:, 2] > .45); p.stuff[ins] = SKIN; p.slot[ins] = 0; p.glow[ins] = 0; p.col[ins] = hexc('3a1214')
    if rage: r_ = np.abs(fbm(v, 2.6) - .5); k = smooth(.016, .003, r_) * smooth(.44, .6, fbm(v, 1.3)); burnt = smooth(.05, .012, r_) * smooth(.40, .56, fbm(v, 1.3)); second(p, np.maximum(-p.glow, .95 * burnt)); cr = (k > .25) & ~ins; p.stuff[cr] = SKIN; p.slot[cr] = 0; p.glow[cr] = .40 * k[cr]; p.col[cr] = hexc('12804a'); p.stuff[ins] = SKIN; p.slot[ins] = 0; p.glow[ins] = .45; p.col[ins] = hexc('17784a')      # the hide splits and the fire of the graves looks out
    M.add(p, Q.TR + ['neck2'] + LEGS, eps=.03, soft=12); body = c; ax = np.abs(v[:, 0])
    hush(sk, p, [(['thighL', 'thighR', 'shinL', 'shinR'], np.maximum(smooth(-.20, -.52, v[:, 2]) * smooth(.02, .16, ax), smooth(1.22, 1.10, v[:, 1]))), (['armL', 'armR', 'foreL', 'foreR', 'scapL', 'scapR'], np.maximum(smooth(.10, .32, v[:, 2]) * smooth(.02, .16, ax), smooth(1.20, 1.10, v[:, 1]))), (['shinL', 'shinR', 'foreL', 'foreR'], smooth(1.42, 1.18, v[:, 1]))], 60)
    ip = iron.part(4000, stuff=METAL, slot=3, col=(.52, .54, .58)); ip = cull(ip, ip.v[:, 2] > .55); M.add(ip, ['chest', 'neck'], eps=.05)
    # ---- the head: long and white, mild once; blind lights for eyes
    ax = unit(A(0, -.62, .78)); up = unit(A(0, .78, .62)); H = lambda a, u, x=0.: A(0, 2.80, 1.19) + ax * a + up * u + A(x, 0, 0)      # a: from the crown to the nose (.50), u: out of the face, x: aside
    h = Clay((-.22, 2.26, .88), (.22, 3.02, 1.76), .0042); h.ball(H(0, 0), (.104, .120, .150), 0); h.cone(H(.10, .015), H(.45, .010), .084, .043, .05, flat=(.84, 1, 1)); h.ball(H(.470, .0), (.050, .046, .050), .025); h.cone((.050, 2.862, 1.290), (.108, 2.806, 1.240), .030, .024, .03, sym=True); h.cone((.075, 2.86, 1.12), (.084, 2.93, 1.10), .066, .070, .05, sym=True); h.cone((0, 2.55, .98), (0, 2.76, 1.12), .128, .110, .07, flat=(.82, 1, 1)); h.path([H(.02, .125), H(.16, .100), H(.32, .070), H(.44, .052)], [.024, .021, .017, .011], .022)
    h.path([H(.02, -.030, .112), H(.11, -.042, .106), H(.21, -.050, .076)], [.024, .021, .010], .018, sym=True); h.path([H(-.02, .062, .092), H(.045, .078, .108), H(.115, .060, .096)], [.022, .023, .014], .014, sym=True); h.ball(H(.06, -.10, .066), (.040, .070, .080), .04, sym=True); h.path([H(.24, -.060, .046), H(.36, -.054, .040), H(.45, -.040, .034)], [.016, .013, .010], .012, sym=True)      # cheek bone, the ridge of the brow, the jaw's muscle, the gum
    h.ball(H(-.085, .030, .118), (.030, .060, .055), .03, '-', sym=True); h.ball(H(.045, .012, .118), (.046, .038, .046), .010, '-', sym=True); h.path([H(.13, .022, .092), H(.26, .012, .070), H(.38, .008, .056)], [.026, .024, .014], .022, '-', sym=True); h.path([H(.425, .024, .046), H(.455, .012, .050), H(.462, -.008, .040)], [.007, .013, .006], .006, '-', sym=True); h.path([H(.20, -.078, .064), H(.34, -.076, .054), H(.47, -.050, .040)], [.007, .006, .005], .006, '-', sym=True)      # hollow temples, deep sockets, hollow cheeks, the slits of the nose, the lips
    h.path([H(.012, .028, .094), H(.048, .044, .104), H(.086, .022, .092)], [.009, .012, .008], .006, sym=True); h.path([H(.010, .000, .094), H(.046, -.026, .102), H(.088, .004, .092)], [.007, .010, .007], .006, sym=True)      # heavy lids
    gone = lambda p: smooth(-.005, .012, .055 + .10 * (fbm(p, 9.) - .5) - np.linalg.norm(((p - H(.31, -.045, .055)) @ np.stack([ax, up, A(1, 0, 0)], 1)) * A(.40, .85, .8), axis=1))      # where the hide has rotted off, on its left cheek
    h.bend(lambda p: -.0075 * gone(p) - .0045 * smooth(.40, .5, grain(p * A(1, .5, .5), 42., 3.)) * smooth(.60, .5, grain(p * A(1, .5, .5), 42., 3.)) + .0040 * smooth(.62, .8, grain(p, 24., 9.)) - .004 * smooth(.56, .74, fbm(p * A(1, .6, .6), 13.)), .015)      # thin hide over the bone: veins, folds, scars
    q = h.part(24000, stuff=HAIR, slot=1); v = q.v; furry(q, 0); al = (v - A(0, 2.80, 1.19)) @ ax; W = np.zeros((len(v), len(sk.names))); nk = smooth(1.10, .98, v[:, 2] - (v[:, 1] - 2.7) * .3); W[:, sk.i('head')] = 1 - nk; W[:, sk.i('neck2')] = nk
    side = np.abs(v[:, 0]); upf = (v - A(0, 2.80, 1.19)) @ up; mir = np.stack([side, v[:, 1], v[:, 2]], 1); eyeh = np.linalg.norm(mir - H(.046, .010, .100), axis=1); tear = np.linalg.norm((mir - H(.17, -.02, .085)) * A(1.6, .7, .7), axis=1); fb = fbm(v * A(1.4, 1, 1), 7.)
    q.col = np.ones((len(v), 3)) * (.96 - .22 * smooth(.46, .64, fb) - .16 * smooth(.45, .6, grain(v * A(1, .5, .5), 30., 6.)))[:, None]; second(q, np.clip(1. * smooth(.105, .050, eyeh) + .8 * smooth(.075, .030, tear) + .9 * smooth(.38, .47, al) + .55 * smooth(.50, .64, fb) + .5 * smooth(-.04, -.085, upf) * (al > .1), 0, 1))
    dark = eyeh < .046; q.stuff[dark] = SKIN; q.slot[dark] = 0; q.glow[dark] = 0; q.col[dark] = hexc('140c0b'); un = smooth(-.03, -.055, (v - A(0, 2.77, 1.27)) @ A(0, .78, .62)) * (al > .18) * smooth(.045, .03, side); q.stuff[un > .5] = SKIN; q.slot[un > .5] = 0; q.glow[un > .5] = 0; q.col[un > .5] = hexc('32100f'); nz = (al > .470) & (upf > -.05); q.stuff[nz] = HIDE; q.slot[nz] = 0; q.glow[nz] = 0; q.col[nz] = hexc('1b1614')
    go = gone(v); fl = go > .12; bo = go > .62; q.stuff[fl] = SKIN; q.slot[fl] = 0; q.glow[fl] = 0; q.col[fl] = hexc('451512') * (.7 + .6 * fbm(v[fl], 22.)[:, None]); q.stuff[bo] = BONE; q.col[bo] = hexc('8f8468') * (.55 + .75 * fbm(v[bo], 16.)[:, None]); lp = np.min([np.linalg.norm(mir - H(a, u, x), axis=1) for a, u, x in zip(np.linspace(.20, .47, 12), np.interp(np.linspace(.20, .47, 12), [.20, .34, .47], [-.078, -.076, -.050]), np.linspace(.064, .040, 12))], 0) < .010; lp |= bo & (upf < -.062);  q.stuff[lp] = SKIN; q.slot[lp] = 0; q.glow[lp] = 0; q.col[lp] = hexc('1d0b0a'); M.add(q, w=W); skull_ = q
    for i, a in enumerate(np.linspace(.215, .425, 8)):      # the teeth of the bare cheek, worn and brown
        k = (a - .215) / .21; b = H(a, -.066 + .012 * k, .064 - .015 * k); M.add(horn([b, b - up * .016 + A(.002, 0, 0), b - up * (.034 - .008 * k) + ax * .003], .0125 - .003 * k, 5, 6, col=hexc('8a7850') * (.75 + .1 * (i % 3)), slot=0), 'head', soft=0)
        if i < 6: b = A(.040 - .006 * k, 0, 0) + A(0, 2.655, 1.245) + unit(A(0, -.24, .285)) * (.13 + .19 * k) + up * .030; M.add(horn([b, b + up * .014, b + up * .026], .0105 - .002 * k, 5, 6, col=hexc('83714c') * (.75 + .1 * (i % 2)), slot=0), 'jaw', soft=0)
    j = Clay((-.12, 2.30, 1.10), (.12, 2.76, 1.66), .0045); j.cone((0, 2.655, 1.245), (0, 2.415, 1.530), .050, .027, 0, flat=(.88, 1, 1)); j.ball((0, 2.402, 1.545), (.034, .029, .032), .02); j.bend(lambda p: -.004 * smooth(.45, .55, fbm(p, 16.)), .012); jp = j.part(6000, stuff=HAIR, slot=1); furry(jp, 0); jp.col = np.ones((len(jp.v), 3)) * .80; second(jp, smooth(.38, .62, fbm(jp.v, 9.)) * .8); tp = ((jp.v - A(0, 2.655, 1.245)) @ A(0, .77, .64)) > .012; jp.stuff[tp] = SKIN; jp.slot[tp] = 0; jp.glow[tp] = 0; jp.col[tp] = hexc('32100f'); M.add(jp, 'jaw', soft=0)
    for e in (1, -1): M.add(eye_(H(.047, .008, e * .080), .0235, (e, -.02, .62), glow=.05 if not rage else .5), 'head'); [M.add(horn([(e * x, 2.425, 1.560), (e * x * 1.05, 2.450, 1.578), (e * x, 2.470, 1.583)], .0085, 5, 6, col=hexc('b8a888'), slot=0), 'jaw', soft=0) for x in (.008, .024)]
    for S, e in (('L', 1), ('R', -1)):      # long ears, one of them torn
        a, b = J['ear'] * A(e, 1, 1), J['eartip'] * A(e, 1, 1); t = np.linspace(0, 1, 11); wd = .085 * np.sin(PI * np.clip(t * .86 + .12, 0, 1)) ** .8; u = np.linspace(-1, 1, 9); G = np.stack([a + (b - a) * k + A(0, 1, .1) * (u * w_)[:, None] + A(0, 0, -1) * ((1 - u ** 2) * .045 * np.sin(PI * min(k + .15, 1)))[:, None] for k, w_ in zip(t, wd)]); G[:, :, 1] -= (.06 * t ** 2)[:, None]
        if e < 0: G[6:9, 6:] -= (b - a) * .10 * np.array([.3, 1, .2])[:, None, None] * np.array([.3, .7, 1])[None, :, None]
        z = sheet(G, .008, (0, .2, 1), stuff=HAIR, slot=1); n_ = 99; z.col[n_:2 * n_] *= .8; second(z, np.r_[np.tile(.55 * (1 - np.abs(u)), 11), np.zeros(len(z.v) - n_)]); z.col = z.col * (.42 + .55 * fbm(z.v, 14.))[:, None]; M.add(z, 'ear' + S, soft=0); ed = G[:, ::4].reshape(-1, 3); M.add(locks(ed, np.tile(b - a, (len(ed), 1)) + g.normal(size=ed.shape) * .1, .075, .006, .4, 3, 3, (0, -1, 0), .3, seed=3, slot=1, stuff=HAIR), 'ear' + S, soft=0)
    ant = {}
    for e, br in ((1, ()), (-1, (3, 9))): cl, ap, tips, B = antler(e, br, (1.10, 1.48, 1.12) if rage else None); ant[e] = (cl, tips, B); M.add(ap, 'gacL' if e > 0 else 'gacR', soft=0)
    # ---- hooves
    for P, T, Bn in ((J['paw'], J['toe'], 'paw'), (J['hpaw'], J['htoe'], 'hpaw')):
        hf = Clay(P - A(.13, .23, .14), P + A(.13, .08, .24), .0045); [hf.cone((P[0] + x, .135, P[2] + .045), (P[0] + x * 1.12, .042, P[2] + .125), .040, .046, .006, flat=(.74, 1, 1.05)) for x in (-.036, .036)]; [hf.cone((P[0] + x, .195, P[2] - .055), (P[0] + x * 1.2, .150, P[2] - .075), .020, .012, .01) for x in (-.034, .034)]; hf.d = np.maximum(hf.d, np.float32(.002 - hf.ax[1][None, :, None])); z = hf.part(3200, stuff=BONE, slot=0); z.col[:] = hexc('2b2420'); z.edge = smooth(.04, .0, z.v[:, 1]) * .6; M.add(z, Bn + 'L', mirror=True, soft=0)
        w = np.arange(26) / 26 * TAU; ro = np.stack([P[0] + np.sin(w) * .045, np.full(26, .225) + .03 * np.sin(w * 3), P[2] + .012 + np.cos(w) * .045], 1); M.add(locks(ro, np.stack([np.sin(w) * .55, -1 + 0 * w, np.cos(w) * .55 - .15], 1), np.where(np.cos(w) < .3, .165, .10), .015, .5, 5, 4, (0, -1, 0), .4, .05, 3, slot=2, tipcol=(1.7, 1.65, 1.55), stuff=HAIR), Bn + 'L', mirror=True, soft=0)
    # ---- the graveyard it carries
    md = c.like(); md.d -= .040; md.ball((0, 2.09, -.30), (.26, .115, .66), .10); md.ball((0, 2.17, .16), (.17, .10, .26), .10); edge_ = lambda x, y, z: np.minimum(np.minimum(y - 1.93 - .22 * (fbm(np.stack(np.broadcast_arrays(x, y * .4, z), -1), 4.2) - .5) - .10 * np.sin(z * 11 + 1) * .6 + .34 * np.maximum(np.abs(z + .30) - .55, 0), .40 - z), z + 1.02); cutout(md, edge_); md.d = np.maximum(md.d, -(c.d + .02)); md.bend(lambda p: (grain(p, 13.) - .5) * .034 + (grain(p, 34.) - .5) * .014, .05); gp = md.part(16000, stuff=CLOTH, slot=0); v = gp.v; up_ = smooth(.25, .8, gp.n[:, 1] + (fbm(v, 5.) - .5) * 1.1)[:, None]; gp.col = EARTH * (.7 + .7 * fbm(v, 9.)[:, None]) * (1 - up_) + MOSS * (.55 + .9 * grain(v, 21.)[:, None]) * up_; M.add(gp, Q.TR, eps=.06, soft=8); on = lambda x, z: md.hit(A(x, 3., z)[None], A(0, -1, 0), 0., 2.)[0]; plant = lambda q, P: rooted(sk, M, q, P, Q.TR, .06)
    BIA = []

    def loose_(q, P, S):
        """A thing that stands on its back until it falls: a bone of its own. S: how it is turned as it stands."""
        b = sk.add('bia%d' % len(BIA), max(Q.TR, key=lambda n: sk.weigh(At(P), Q.TR, .06, soft=0)[0, sk.i(n)]), P); pad(sk, M); M.add(q, b, soft=0); BIA.append((b, P, S, q.v[::5] - P))

    for kind, w, hh, x, z, lean, yaw, tilt, sd in (('cross', .46, .74, .05, .20, .10, .15, -.13, 1), ('round', .32, .48, -.17, -.06, -.24, -.35, .10, 2), ('gable', .30, .56, .15, -.30, .17, .30, .10, 3), ('broken', .33, .44, -.13, -.44, -.20, -.10, -.18, 4), ('round', .21, .30, .19, -.62, .34, .5, .12, 5), ('gable', .28, .46, -.06, -.80, -.09, .1, -.30, 6)):
        P = on(x, z); S = rot((0, 1, 0), yaw) @ rot((0, 0, 1), -lean) @ rot((1, 0, 0), tilt); big = 1.45 if rage else 1.; st_ = stone(kind, w, hh, sd, torn=rage); st_.v = st_.v * big; loose_(st_.map(S, P - A(0, .035, 0)), P, S)
    P = on(.02, -.55); S = rot((0, 0, 1), .22) @ rot((1, 0, 0), .20); loose_(sword().map(S, P - A(0, .06, 0)), P, S)
    for x, z, a, b, L in ((.23, .06, -.65, .15, .56), (-.24, .14, .75, -.25, .60), (.24, -.44, -.80, -.3, .50), (-.25, -.66, .70, -.5, .58), (-.22, -.24, 1.0, .35, .46)): P = on(x, z); plant(arrow(L).map(rot((0, 0, 1), a) @ rot((1, 0, 0), b), P - rot((0, 0, 1), a) @ A(0, .08, 0)), P)
    for x, z, hh, r_ in ((.17, .10, .10, .024), (.22, .04, .06, .022), (-.04, -.10, .11, .025), (-.03, -.18, .07, .023), (.02, -.36, .09, .024), (.08, -.68, .10, .024), (.12, -.74, .06, .022), (-.18, -.62, .08, .023)): P = on(x, z); plant(candle(hh, r_).map(None, P - A(0, .008, 0)), P)
    r_, nn = strew(gp, 260, 4, lambda m: (m[:, 1] > 2.0) * 1.); M.add(locks(r_ - nn * .004, nn + g.normal(size=r_.shape) * .35 + A(0, .4, 0), g.uniform(.06, .15, 260), .0085, .3, 3, 3, (0, -.4, -.2), .4, .1, 5, col=hexc('4a5430'), tipcol=hexc('85805a'), vary=.3, stuff=HAIR), Q.TR, eps=.06, soft=0)
    r_, nn = strew(gp, 46, 9, lambda m: (m[:, 1] > 1.98) * 1.)
    for i in range(46): q0 = r_[i] + nn[i] * .05; plant(join([_orb(q0, .011, 6, (1, .7, 1), stuff=BONE, col=hexc('f4efdc')), tube([r_[i], q0], .004, 3, n=2, stuff=CLOTH, col=hexc('5f7a38'))]), r_[i])       # small white flowers
    # roots of the graveyard grip the ribs
    for e in (1, -1):
        for i, (z0, z1, low_, rr) in enumerate(((.30, .42, 1.42, .030), (.10, .02, 1.36, .036), (-.12, -.20, 1.46, .030), (-.34, -.22, 1.44, .034), (-.62, -.80, 1.50, .036), (-.86, -.98, 1.62, .028))):
            n_ = 22; t = np.linspace(0, 1, n_); y = 2.03 + (low_ - 2.03) * t; z = z0 + (z1 - z0) * t + .035 * np.sin(t * 9 + i * 2 + e) + .02 * np.sin(t * 17 + i); q = body.hit(np.stack([np.full(n_, e * .9), y, z], 1), A(-e, 0, 0), rr * .15, 1.2); q = q[np.abs(q[:, 0]) > .10]; n2 = len(q); follow(M.add(tube(q, np.linspace(rr, rr * .28, n2) * (1 + .15 * np.sin(np.arange(n2) * 1.9)), 7, stuff=WOOD, col=hexc('5d4833')), Q.TR + ['scapL', 'scapR'], eps=.05, soft=0), p)
            for s0, dz in ((.35, .16), (.62, -.15)):
                k = int(s0 * (n2 - 1)); m_ = 9; tt = np.linspace(0, 1, m_); y = q[k, 1] - .26 * tt; zz = q[k, 2] + dz * tt ** .8; b_ = body.hit(np.stack([np.full(m_, e * .9), y, zz], 1), A(-e, 0, 0), .004, 1.2); follow(M.add(tube(b_, np.linspace(rr * .55, rr * .12, m_), 5, stuff=WOOD, col=hexc('5d4833')), Q.TR + ['scapL', 'scapR'], eps=.05, soft=0), p)
    # ---- mane, beard and the hair along its belly
    AL = Q.TR + ['neck2', 'scapL', 'scapR']; back_ = lambda x: np.stack([x[:, 0] * 1.4, np.full(len(x), -1.), -.55 + 0 * x[:, 0]], 1); gap = lambda m: np.where(m[:, 2] > .5, smooth(.07, .13, np.abs(m[:, 0])), 1.)
    mane = follow(pelt(M, p, 1150, .34, .0130, back_, AL, 2, seed=5, where=lambda m: smooth(.42, .66, m[:, 2] + (m[:, 1] - 1.9) * .30) * smooth(1.42, 1.62, m[:, 1]) * gap(m), lift=.22, tip=(1.45, 1.38, 1.26), droop=.60, segs=5, sides=3, wild=.24, size=lambda x: .60 + .40 * smooth(2.5, 1.9, x[:, 1])), p, 24)
    follow(pelt(M, p, 130, .30, .017, (0, .2, -1), ['neck', 'neck2', 'chest'], 2, seed=8, where=lambda m: (np.abs(m[:, 0]) < .07) * (m[:, 1] > 2.12) * (m[:, 2] < 1.05) * (m[:, 1] - 2.0 > (m[:, 2] - .45) * .7) * 1., lift=.75, droop=.4, tip=(1.7, 1.6, 1.5), sides=4, segs=5), p, 30); follow(pelt(M, p, 330, .13, .013, (0, -.35, -1), Q.TR + ['thighL', 'thighR'], 1, seed=12, where=lambda m: smooth(1.62, 1.44, m[:, 1]) * (m[:, 1] > 1.2) * (m[:, 2] < .5) * (np.abs(m[:, 0]) < .26) + .5 * (m[:, 2] < -.85) * (m[:, 1] > 1.5), lift=.30, droop=.5, tip=(1.1, 1.08, 1.02), sides=3, segs=4), p, 20)
    follow(pelt(M, skull_, 150, .11, .0085, lambda x: np.stack([np.sign(x[:, 0]) * .6, -.8 + 0 * x[:, 0], -.6 + 0 * x[:, 0]], 1), ['head', 'neck2'], 1, seed=9, where=lambda m: (m[:, 2] < 1.24) * (m[:, 1] < 2.86) * 1., lift=.2, tip=(1.1, 1.1, 1.1), sides=3, segs=3), skull_, 16); bd = g.normal(size=(34, 3)) * A(.018, .012, .03) + A(0, 2.40, 1.46); beard = M.add(locks(bd, np.tile(A(0, -1, -.1), (34, 1)) + g.normal(size=(34, 3)) * .15, g.uniform(.12, .24, 34), .009, .5, 5, 4, (0, -1, -.1), .4, .08, 4, slot=2, tipcol=(1.8, 1.7, 1.6), stuff=HAIR), 'jaw', soft=0)
    legs_ = ['thighL', 'thighR', 'shinL', 'shinR', 'hockL', 'hockR', 'armL', 'armR', 'foreL', 'foreR']
    follow(pelt(M, p, 1050, .135, .0115, lambda x: np.stack([x[:, 0] * .3, -.75 + 0 * x[:, 0], -.60 + .35 * smooth(1.5, 1.0, x[:, 1])], 1), Q.TR + legs_, 1, col=(.92, .90, .86), seed=31, where=lambda m: (m[:, 2] < -.30) * (m[:, 1] > .92) * (np.abs(m[:, 0]) > .05) * smooth(2.04, 1.94, m[:, 1]), lift=.16, droop=.35, tip=(.80, .75, .67), sides=3, segs=3, wild=.20, size=lambda x: .6 + .5 * smooth(1.0, 1.5, x[:, 1])), p, 16)      # a matted winter coat on the haunches
    follow(pelt(M, p, 520, .085, .0095, lambda x: np.stack([0 * x[:, 0], -1. + 0 * x[:, 0], -.55 + 0 * x[:, 0]], 1), legs_ + ['scapL', 'scapR'], 1, col=(.66, .62, .56), seed=33, where=lambda m: (m[:, 1] < 1.45) * (m[:, 1] > .72) * (m[:, 2] > .30) * smooth(.60, .44, m[:, 2]) + .8 * (m[:, 1] < .92) * (m[:, 1] > .60) * (m[:, 2] < -.86), lift=.20, droop=.4, tip=(.58, .53, .46), sides=3, segs=3, wild=.18), p, 16)      # feathers behind the fore legs and the heels
    follow(pelt(M, p, 900, .095, .0095, lambda x: np.stack([x[:, 0] * .2, -1. + 0 * x[:, 0], -.35 + 0 * x[:, 0]], 1), legs_ + ['scapL', 'scapR', 'chest'], 1, col=(.84, .81, .76), seed=39, where=lambda m: (m[:, 2] > .20) * (m[:, 2] < .90) * smooth(1.62, 1.50, m[:, 1]) * smooth(.62, .74, m[:, 1]) * (np.abs(m[:, 0]) > .06), lift=.15, droop=.35, tip=(.66, .60, .52), sides=3, segs=3, wild=.20, size=lambda x: .55 + .55 * smooth(.9, 1.4, x[:, 1])), p, 16)      # the same coat down the fore legs, to the knee
    follow(pelt(M, p, 330, .10, .0085, (0, -1., .1), ['neck', 'neck2', 'chest'], 1, col=(.66, .62, .56), seed=37, where=lambda m: (m[:, 2] > .62) * (m[:, 1] > 1.95) * smooth(.03, .06, np.abs(m[:, 0])) * 1., lift=.12, droop=.4, tip=(.42, .37, .32), sides=3, segs=3, wild=.16), p, 16)      # the throat
    follow(pelt(M, skull_, 420, .034, .0036, lambda x: np.stack([np.sign(x[:, 0]) * .35, .45 + 0 * x[:, 0], -.8 + 0 * x[:, 0]], 1), ['head', 'neck2'], 1, col=(.80, .77, .72), seed=35, where=lambda m: ((m - H(0, 0)) @ ax < .30) * (np.linalg.norm(np.stack([np.abs(m[:, 0]), m[:, 1], m[:, 2]], 1) - H(.046, .010, .100), axis=1) > .058) * (gone(m) < .05) * 1., lift=.04, tip=(.62, .57, .50), sides=3, segs=2, wild=.16), skull_, 12)      # short hair on brow and cheek
    swing = []
    for i, L in enumerate([[(e * x, y, z) for x, y, z in l] for e in (1, -1) for l in (((.17, 2.02, .92), (.22, 1.74, 1.02), (.23, 1.46, 1.04), (.22, 1.22, 1.02)), ((.24, 2.10, .58), (.34, 1.80, .62), (.38, 1.52, .64), (.38, 1.28, .62)))]): swing.append((sk.chain('bom%d_' % i, 'chest', L, .04, kind='hair', stiff=7., drag=.66, grav=.8), L))
    loosen(sk, M, mane, swing, 5, 3, .34); rl = [(0, 2.40, 1.46), (0, 2.31, 1.455), (0, 2.21, 1.445)]; loosen(sk, M, beard, [(sk.chain('rau', 'jaw', rl, .02, kind='hair', stiff=1.2, drag=.35, grav=.8), rl)], 5, 4, .9, 1.)
    # ---- Elen's stitches, and the iron hand that holds them shut from within
    red = hexc(RED); ys = np.arange(1.32, 2.30, .078); hw = lambda y: .034 + .105 * np.sqrt(np.maximum(1 - ((y - 1.74) / .335) ** 2, 0)); fr = lambda x, y, lift=.004: body.hit(A(x, y, 1.6)[None], A(0, 0, -1), lift, 1.6)[0]
    for i, y in enumerate(ys[:-1]):
        if rage and 3 <= i <= 8: continue      # her thread has snapped where the fire comes out
        for e in (1, -1): a, b = fr(e * hw(y), y), fr(-e * hw(ys[i + 1]), ys[i + 1]); mid = (a + b) / 2 + A(0, 0, .016 + .3 * max(hw(y) - .05, 0)); M.add(tube(curve([a, mid, b], 9), .0095, 5, stuff=CLOTH, col=red), ['chest', 'neck'], eps=.06, soft=0); M.add(_orb(a, .017, 6, (1, 1, .8), stuff=CLOTH, col=red * .8), ['chest', 'neck'], eps=.06, soft=0)
    for y0, y1 in ((1.26, 1.42), (2.06, 2.34)): M.add(tube(np.stack([fr(0, y, .001) for y in np.linspace(y0, y1, 7)]), .009, 5, stuff=SKIN, col=hexc('4a1a1c')), ['chest', 'neck'], eps=.06, soft=0)
    for i in range(4):
        y = 1.70 - .044 * i; b = fr(.112, y, .016); a = A(.015, y + .02, b[2] - .075); d_ = fr(.165, y - .018, .012); P = curve([a, A(.075, y + .012, b[2] + .008), b, d_], 12); M.add(tube(P, spread([.017, .019, .018, .013], 12), 7, stuff=METAL, slot=3, col=(.62, .64, .68)), 'chest', soft=0); [M.add(tube(P[k:k + 2] + (P[k + 1] - P[k]) * .1, .0225, 8, stuff=METAL, slot=3, col=(.8, .8, .82), edge=.4), 'chest', soft=0) for k in (4, 7, 9)]
    # ---- red thread from antler to antler, the soldier's badge in the middle, and what the dead were given
    bc = A(0, 3.30, 1.06); L_, R_ = ant[1][2], ant[-1][2]; I_ = lambda Bm, s: Bm[int(s * 59)]
    for a, b, sg in ((I_(L_, .22), bc + A(.10, -.05, 0), .02), (I_(L_, .42), bc + A(.12, .03, 0), .03), (I_(L_, .60) + A(0, .10, .10), bc + A(.08, .10, 0), .05), (I_(R_, .24), bc + A(-.10, -.05, 0), .02), (I_(R_, .45), bc + A(-.12, .03, 0), .03), (I_(R_, .62) + A(0, .10, .10), bc + A(-.08, .10, 0), .05), (I_(L_, .33), I_(R_, .36), .07), (I_(L_, .52), I_(R_, .55), .16)): q = cord(a, b, .0105, RED, 12, sg); k = np.clip((q.v - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); W = np.zeros((len(q.v), len(sk.names))); W[:, sk.i('gacL' if a[0] > 0 else 'gacR')] = 1 - k; W[:, sk.i('gacR' if b[0] < -.5 else 'head')] += k; M.add(q, w=W)
    for Bm in (L_, R_):       # wound round the beams
        for s0 in (.24, .44): i = int(s0 * 59); d = unit(Bm[i + 1] - Bm[i]); F = frame(d); w = np.linspace(0, 5 * TAU, 60); M.add(tube(Bm[i] + F[:, 0] * (np.cos(w) * .066)[:, None] + F[:, 1] * (np.sin(w) * .066)[:, None] + d * (np.linspace(-.045, .045, 60))[:, None], .0085, 4, stuff=CLOTH, col=red), 'gacL' if Bm is L_ else 'gacR', soft=0)
    cr = [(-.060, -.030), (-.075, .045), (-.034, .012), (0, .062), (.034, .012), (.075, .045), (.060, -.030)]; bg = join([lathe([(0, .016), (.095, .016), (.112, .026), (.128, .022), (.134, .004), (.128, -.010), (0, -.012)], 28, edge=.2, stuff=METAL, slot=3, col=(.50, .47, .44)).map(rot((1, 0, 0), PI / 2)), slab(cr, .018, .005, (0, .0, .022), stuff=METAL, slot=3, col=(.80, .76, .70))] + [_orb((np.sin(w) * .112, np.cos(w) * .112, .026), .009, 6, (1, 1, 1), stuff=METAL, slot=3) for w in np.arange(10) / 10 * TAU]); M.add(bg.map(rot((1, 0, 0), -.25), bc), 'head', soft=0)
    HANG = []; lk = lambda sz=.030, wr=.0065: (lambda a, b: links([a, b], sz, wr, col=(.6, .58, .54))); thr = lambda a, b: (cord(a, b, .0085, RED, 4), 0)
    for nm, P, dr, th, ck, n_ in (('lampA', I_(L_, .66) + A(.02, -.06, .06), .20, lamp(1.05), lk(), 2), ('lampB', I_(R_, .80) + A(0, -.06, .10), .15, lamp(.78), lk(), 1), ('bellA', I_(R_, .55) + A(0, -.05, .02), .16, bell(.95, 3, (1.1, 1.05, 1.)), lk(), 1), ('bellB', I_(R_, .40) + A(0, -.05, .03), .10, bell(.70, 3, (1.1, 1.05, 1.)), thr, 1)): HANG.append(hung(sk, M, nm, 'gacL' if P[0] > 0 else 'gacR', P, dr, th, n_, ck, spring=dict(stiff=11., drag=.62, grav=5.))[0])
    for i, (B_, s_, dr) in enumerate(((L_, .36, .17), (L_, .88, .22), (R_, .92, .20), (L_, .50, .12))): tag = slab([(-.034, 0), (-.034, -.12), (0, -.145), (.034, -.12), (.034, 0), (0, .02)], .014, .004, stuff=WOOD, col=hexc('b89a6c')).map(rot((0, 1, 0), i * .9)); HANG.append(hung(sk, M, 'ten%d_' % i, 'gacL' if B_ is L_ else 'gacR', B_[int(s_ * 59)] + A(0, -.05, 0), dr, tag, 1, thr, spring=dict(stiff=11., drag=.62, grav=5.))[0])     # wooden name tags, all blank
    for i, (B_, s_, L) in enumerate(((L_, .98, .62), (L_, .30, .46), (R_, .70, .66), (R_, .20, .42))): P = B_[int(s_ * 59)] + A(0, -.03, 0); ribbon(sk, M, 'day%d_' % i, 'gacL' if B_ is L_ else 'gacR', [P + A(0, -L / 3 * k, -.03 * k) for k in range(4)], .030, .006, red, 0, side=(1, 0, .5 * (-1) ** i), tatter=.10, seed=i, n=12, cols=3, spring=dict(stiff=9., drag=.70, grav=5.)); HANG.append('day%d_1' % i)
    # ---- the shroud it was buried in trails behind it
    ln = [[(x * .27, 1.99 + .10 * (1 - x * x), -.80), (x * .31, 1.86 + .10 * (1 - x * x), -1.08), (x * .33, 1.66 + .05 * (1 - x * x), -1.34), (x * .35, 1.36, -1.56), (x * .37, 1.04, -1.72)] for x in (1., 0., -1.)]; sh, G, _ = drape(sk, M, 'lien', 'hips', ln, 34, 65, .009, .062, 4.6, .80, slot=4, seed=2, spring=dict(stiff=15., drag=.80, grav=5.)); e_ = smooth(.62, .66, sh.T) * smooth(.80, .76, sh.T); sh.col = sh.col * ((.80 - .45 * smooth(.35, 1., sh.T) * smooth(.30, .62, fbm(sh.v, 5.))) * (1 - .35 * smooth(.50, .62, fbm(sh.v * A(3., .5, 1.), 6.))))[:, None]; fm = sh.f; X_, T_ = sh.X[fm].mean(1), sh.T[fm].mean(1); rip = np.zeros(len(fm), bool)
    for x_, t_, w_ in ((.17, .50, .020), (.31, .28, .034), (.44, .62, .022), (.58, .36, .030), (.71, .66, .018), (.85, .44, .036)): rip |= (T_ > t_) & (np.abs(X_ - x_ - .022 * np.sin(T_ * 17 + x_ * 30)) < w_ * (T_ - t_) / (1 - t_) + .004)      # long tears that run up from the hem
    rip |= (fbm(sh.v[fm].mean(1) * A(1.6, 1, 1), 7.) > .66) & (T_ > .25) & (T_ < .96); sh.f = fm[~rip]
    sk.shield('root', (0, -30, -1), (0, -30, 1), 30.08)      # the ground: shroud and mane lie on it when he has fallen
    sk.shield('chest', (0, 1.98, .50), (0, 1.55, .52), .30); sk.shield('hips', (0, 1.80, -.62), (0, 1.84, -.86), .33); [sk.shield('thigh' + S, J['thigh'] * A(e, 1, 1), J['shin'] * A(e, 1, 1), .17) for S, e in (('L', 1), ('R', -1))]; [sk.shield('shin' + S, J['shin'] * A(e, 1, 1), J['hock'] * A(e, 1, 1), .10) for S, e in (('L', 1), ('R', -1))]; [sk.shield('hock' + S, J['hock'] * A(e, 1, 1), J['hpaw'] * A(e, 1, 1), .07) for S, e in (('L', 1), ('R', -1))]
    # ---- thorns that sleep under the skin and wake for the first spell
    GAI = []; spots = [(.13, 2.10, .30, .34, .90, .22, .90), (.27, 1.90, .16, 1., .55, .15, .60), (.15, 2.10, .04, .42, .88, .06, .84), (.27, 1.88, -.16, 1., .60, -.05, .60), (.14, 2.10, -.30, .40, .90, -.10, .86), (.26, 1.90, -.46, 1., .65, -.20, .58), (.12, 2.08, -.66, .36, .88, -.26, .80), (.13, 2.04, -.92, .45, .72, -.62, .62)]
    for i, (P, n_, L, inner) in enumerate([(A(e * x, y, z), unit(A(e * nx, ny, nz)), L, j < 4) for j, (x, y, z, nx, ny, nz, L) in enumerate(spots) for e in (1, -1)]):
        for L in L * (np.linspace(1, .5, 11) if not rage else A(1.5)[:1]):      # asleep it must lie wholly inside the body: the longest that fits
            F = frame(n_); q = join([spike(P - n_ * (L + .05), n_, L, .052, (0, 1, 0), .20, 12, 8, stuff=WOOD, slot=0, col=hexc('54402e'))] + [spike(P - n_ * (L * (1 - s_)), n_ + (F[:, 0] * np.cos(w) + F[:, 1] * np.sin(w)) * .85, L * .30, .022, (0, 1, 0), .1, 6, 5, stuff=WOOD, slot=0, col=hexc('6a4e34')) for s_, w in ((.30, i * 1.3), (.46, i * 1.3 + 2.2), (.62, i * 1.3 + 4.1))])
            if rage or body.at(q.v[(q.v - P) @ n_ < -.12]).max() < -.012: break
        b = sk.add('gai%d' % i, 'chest' if P[2] > .2 else 'spine2' if P[2] > -.1 else 'spine' if P[2] > -.5 else 'hips', P - n_ * L); GAI.append((b, n_ * (L + .05), inner)); d_ = (q.v - (P - n_ * (L + .05))) @ n_ / L; k = smooth(.70, 1., d_)[:, None]; q.col = q.col * (.62 if rage else .85) * (1 - k) + JADE * (.30 if rage else .5) * k; q.glow = .16 * smooth(.72, 1., d_); pad(sk, M); M.add(q, b, soft=0)
    if os.environ.get('RAYS'): print('  thorns', [round(float(np.linalg.norm(d)), 2) for _, d, _ in GAI])
    LUA = []
    if rage:      # green fire: every tongue on a bone of its own, so that it always stands up, whatever the horn does
        def lua(b0, at, n, h, w, spread_, seed, own=True, up_=(0, 1, 0)):
            q = np.random.default_rng(seed); b = sk.add('lua%d' % len(LUA), b0, at); pad(sk, M); d = np.tile(A(*up_), (n, 1)) + q.normal(size=(n, 3)) * .22; r0 = A(*at) + q.normal(size=(n, 3)) * A(*spread_); z = locks(r0, d, h * q.uniform(.45, 1.25, n), w * q.uniform(.8, 1.3, n), .75, 9, 7, up_, .8, .45, seed + 1, stuff=GLOW, slot=0, vary=.10); u = np.tile(np.repeat(np.linspace(0, 1, 10), 8), n); hot = (smooth(.04, .16, u) * smooth(.36, .18, u))[:, None]; z.col = hexc('8ff5b8') * hot * .7 + (hexc('0b8f47') * (1 - u[:, None]) + hexc('0a4f3a') * u[:, None]) * (1 - .7 * hot); z.glow = .46 - .22 * u; W = np.zeros((len(z.v), len(sk.names) + 1))
            if h > .4 and own: b2 = sk.add('lua%db' % len(LUA), b, A(*at) + unit(A(*up_)) * h * .42); pad(sk, M); k_ = smooth(.25, .75, u); W[:, sk.i(b2)] = k_; W[:, sk.i(b)] = 1 - k_; M.add(z, w=W); LUA.append((b, own, seed * 1.7)); LUA.append((b2, False, seed * 2.9 + 1))
            else: M.add(z, b, soft=0); LUA.append((b, own, seed * 1.7))
        k = 0
        for e, S in ((1, 'L'), (-1, 'R')):
            _, tips, B = ant[e]
            for i, (q, d, br) in enumerate(tips):
                if i > 2: k += 1; lua('gac' + S, q - d * .10, 2, (.62, .40, .74, .50)[k % 4] if not br else .26, .024, (.014, .03, .014), 100 + k)      # tall at the ends of the tines, none over the brow
            for s0, h in ((.42, .16), (.56, .22), (.70, .20), (.84, .26), (.96, .20)): k += 1; lua('gac' + S, B[int(s0 * 59)], 4, h, .022, (.10, .03, .10), 100 + k)      # low licks along the beam
        for b0, P, h in (('neck', (0, 2.34, .58), .30), ('neck', (0, 2.20, .42), .38), ('chest', (0, 2.16, .20), .42)): k += 1; lua(b0, P, 4, h, .030, (.04, .05, .08), 100 + k)      # and down the nape
        lua('chest', (0, 1.66, .84), 5, .30, .028, (.03, .13, .02), 190, True, (0, .75, .65))      # out of the open breast
    return motion(Q, M, sk, J, HANG, GAI, BIA, name, rage, LUA, {'gac' + S: np.array([q for q, _, _ in ant[e][1]]) * (1., 1., 1.) for S, e in (('L', 1), ('R', -1))})


@boss
def trum_01(): return stag('trum_01')


@boss
def trum_01_2(): return stag('trum_01_2', True)




def row(y=0., z=0., pitch=0., bend=0., side=0., neck=.05, head=0., turn=0., jaw=0., LF=(0, 0, .03, 0), RF=(0, 0, -.03, 0), LH=(0, 0, .04, 0), RH=(0, 0, -.05, 0), x=0., roll=0., gac=0., gai=0., wide=0., veil=.5):
    """One pose of the stag. LF.. feet: x, y, z, pitch. gac: antlers open (+) or close (-); gai: how far the first thorns have grown, wide: the outer ones; veil: how much the shroud hangs down by itself."""
    return (y, z, pitch, bend, side, neck, head, turn, jaw, *LF, *RF, *LH, *RH, x, roll, gac, gai, wide, veil)


def motion(Q, M, sk, J, HANG, GAI, BIA, name='trum_01', rage=False, LUA=(), TIPS={}):
    """How it moves: slow and stately like a deer of the old woods, terrible when it rises."""
    C = Clips(sk); spin = {'f': None}; road = {'X': None}      # road: where the root is now, and where what floats behind still is
    HALO = [-20, -63, -106, 20, 63, 106, 0]      # enraged: where each stone hangs in the wheel of graves behind him, degrees from the top

    def wheel(p, t):
        """The stones have left his back and hang in a half wheel behind him; in the great spells the wheel turns."""
        h = p.glob('hips')[1]; fwd = p.glob('hips')[0] @ A(0, 0, 1); turn_, out = spin['f'](t) if spin['f'] else (0., 0.)
        for i, (b, P, S, V) in enumerate(BIA):
            a = np.radians(HALO[i]) + .07 * wave(t, 1, i * .13) + turn_; r = (1.66 if i < 6 else 1.95) + out + .05 * wave(t, 1, .3 + i * .21); c = np.cos(a)
            o = A(h[0] + r * 1.12 * np.sin(a), h[1] + .42 + r * c, h[2] - .32 - .62 * max(fwd[1], 0) - .42 * (1 - c)); G = rot((0, 0, 1), -.62 * np.sin(a) + .05 * wave(t, 1, i * .53)) @ rot((0, 1, 0), .30 * np.sin(a) + .16 * wave(t, 1, i * .29)) @ rot((1, 0, 0), .10 * wave(t, 1, i * .37) - .10) @ S.T
            if i == 6: G = rot((0, 0, 1), -a) @ rot((0, 0, 1), PI) @ S.T      # the sword hangs over him, point down
            if road['X'] is not None: (x0, z0, a0), (x1, z1, a1) = road['X']; q = rot((0, 1, 0), a1) @ o + A(x1, 0, z1); B = rot((0, 1, 0), -a0); o = B @ (q - A(x0, 0, z0)); G = B @ rot((0, 1, 0), a1) @ G      # they come after him
            low_ = (o + V @ G.T)[:, 1].min() + road.get('y', 0.) - .12; o[1] += .5 * (np.sqrt(low_ ** 2 + .01) - low_)
            R, u = p.up(b); p.R[b] = R.T @ G; p.t[b] = R.T @ (o - u) - sk.off(b)

    def loose(p, t, gac=0., gai=0., wide=0., veil=.5, n=1):
        """Everything small: ears, antlers, thorns, what hangs."""
        for S, e in (('L', 1), ('R', -1)): p.turn('gac' + S, 0, 0, -e * gac)
        for _ in range(3):      # the horns must not go into the ground: he lifts his nose as much as it takes
            for b, q in TIPS.items():
                R, o = p.glob(b); h = (o + (q - sk.at(b)) @ R.T)[:, 1].min() - .03
                if h < 0: p.turn('head', max(h, -.6) * .55)
        if rage: gai, wide, gac = .62 + .38 * min(gai, 1.), .62 + .38 * min(wide, 1.), gac + .04; wheel(p, t)      # its thorns never sleep again
        for i, (b, own, ph) in enumerate(LUA):
            if own: p.face(b, rot((0, 0, 1), .10 * wave(t, 2, ph)) @ rot((1, 0, 0), -.10 + .09 * wave(t, 1, ph * 1.3)))
            else: p.turn(b, .16 * wave(t, 3, ph), 0, .22 * wave(t, 2, ph * 1.3))      # the upper half of a tongue licks about
        for b, d, inner in GAI: p.move(b, *(d * (gai if inner else wide)))
        for i in range(3): R = p.up('lien%d_1' % i)[0]; q = Rotation.from_matrix(R).as_rotvec(); p.face('lien%d_1' % i, Rotation.from_rotvec(q * (1 - veil)).as_matrix())
        return upright(p, HANG)

    def pose(v, t):
        if rage and spin['f']: v = v.copy(); v[5] *= .70 if v[5] > 0 else 1; v[6] *= .35 if v[6] > 0 else 1      # in the great spells the burning crown stays off his face
        p = Pose(sk); Q.body(p, v[0], v[1], v[2], v[3], v[4], v[26], v[5], v[6], v[7], v[8], v[25])
        for i, S in enumerate('LR'): Q.fleg(p, S, *v[9 + 4 * i:13 + 4 * i]); Q.hleg(p, S, *v[17 + 4 * i:21 + 4 * i])
        return loose(p, t, *v[27:31])

    FEET = [(J[k][0], J[k][2]) for k in ('paw', 'paw', 'hpaw', 'hpaw')]; mk = lambda T: {'strike' + (str(i + 1) if i else ''): q for i, q in enumerate(T)}

    def play_(name, secs, keys, marks=None, more=None, way=None, feet=True, **o):
        """keys: (second, pose). The curve through them has no corners, so nothing starts or stops with a jerk. way: where the body goes meanwhile; the feet carry it there (Tread)."""
        T = [k / secs for k, _ in keys]; R_ = [r for _, r in keys]; D = Tread(lambda t: kf(t, T, R_)[9:25], FEET, secs, way, **o) if feet else None
        if D and D.off > .06: print('BƯỚC: %s: chân cuối động tác còn lệch %.2f' % (name, D.off))

        def fn(t):
            v = kf(t, T, R_)
            if D: v = v.copy(); X, y, L, (dp, dr, low), ahead, late = D.at(t); v[9:25] = L[:, :4].ravel(); v[0] -= low; v[2] += dp; v[26] += dr; v[4] += .30 * ahead; v[7] += .9 * ahead; road['X'], road['y'] = (X, late), y
            p = pose(v, t); road['X'], road['y'] = None, 0.
            if D: [p.turn(b, 0, L[i, 4], 0) for i, b in enumerate(('pawL', 'pawR', 'hpawL', 'hpawR'))]
            if more: more(p, t)
            return carried(p, X, y) if way else p
        C.bake(name, fn, secs, False, marks=marks)
    ears = lambda p, t: (p.turn('earL', .10 - .30 * pulse(t, .30, .34, .40, .46), 0, .15 * pulse(t, .30, .34, .40, .46)), p.turn('earR', .10 - .35 * pulse(t, .62, .66, .70, .78), 0, 0))

    def idle(t):      # it breathes, looks about, listens
        b = wave(t); s_ = wave(t, 1, .15); p = Pose(sk); Q.body(p, -.012 + .008 * b, 0, .006 * b, .014 * b, .02 * s_, .008 * s_, .06 + .03 * b, .03 - .03 * b, .22 * s_ + .08 * wave(t, 2, .3), .03 + .04 * b, .012 * s_); Q.stand(p, ((0, .03), (0, -.03)), ((0, .04), (0, -.05))); ears(p, t); return loose(p, t, .010 * b)
    C.bake('idle', idle, 4.0)
    st, du, sp = 1.36, .64, 1.8
    C.bake('walk', lambda t: (lambda p: (ears(p, t), loose(p, t, veil=.4))[1])(Q.go(t, st, .20, du, (0., .22, .50, .72), .55, .022, neck=.06, nod=.07)), st / du / sp)
    sq = 5.6; dr = 11 / 36; sr = sq * 11 / 30      # a round of 36 pictures; every hoof lands and leaves exactly on one of them
    C.bake('run', lambda t: loose(Q.go(t, sr, .42, dr, (0., 16 / 36, 4 / 36, 21 / 36), 1.0, .11, 1., .16, .08, bend=.24, pitch=.13, low=-.06), t, veil=.15), 1.2); sk.meta['speed'] = dict(walk=sp, run=sq)
    A0 = row()
    # ---- the poses the blows are made of; what is not named is as he stands
    U = lambda *d, **k: row(**{**{a: b for q in d for a, b in q.items()}, **k})
    CROUCH = dict(y=-.24, z=-.12, pitch=.05, bend=.24, neck=.58, head=.36, jaw=.1, gac=-.03, veil=.6)
    REAR = dict(y=-.33, z=-.08, pitch=-.90, bend=-.10, neck=-.45, head=-.30, jaw=.8, LF=(.04, 1.52, .16, 1.25), RF=(.02, 1.26, .34, 1.35), LH=(.05, 0, .24, 0), RH=(.05, 0, .16, 0), gac=.08, veil=.7)
    PAW = dict(REAR, pitch=-.96, y=-.30, z=-.05, neck=-.60, head=-.38, jaw=1.1, LF=(.05, 1.22, .48, .70), RF=(.03, 1.62, .18, 1.30))      # the fore hooves strike the air in turn
    SLAM = dict(y=-.17, z=.10, pitch=.11, bend=.11, neck=.58, head=.26, jaw=.5, LF=(.05, 0, .30, 0), RF=(.05, 0, .25, 0), LH=(.04, 0, .10, .10), RH=(.04, 0, .02, .10), gac=-.06, veil=.3)
    DRIVE = dict(SLAM, y=-.31, z=.14, pitch=.17, bend=.21, neck=.88, head=.38, jaw=.2, gac=-.10, veil=.4)
    TOSS = dict(y=-.08, z=-.02, pitch=-.20, bend=-.14, neck=-.48, head=-.46, jaw=1.1, LF=(.05, 0, .20, 0), RF=(.05, 0, .14, 0), LH=(.05, 0, .12, 0), RH=(.05, 0, .04, 0), gac=.14, veil=.7)
    LOW = dict(y=-.27, z=.06, pitch=.14, bend=.20, neck=.96, head=.36, jaw=.2, LF=(.08, 0, .24, 0), RF=(.08, 0, .16, 0), LH=(.06, 0, .10, 0), RH=(.06, 0, .02, 0), gac=-.04, veil=.5)      # the horns just over the grass
    AIRY = dict(y=.02, z=.06, pitch=-.30, bend=-.10, neck=-.45, head=-.30, jaw=1., LF=(.05, .34, .30, .5), RF=(.05, .22, .40, .5), LH=(.05, .20, -.10, .2), RH=(.05, .12, -.20, .2), gac=.12, veil=.2)
    # ---- spell 1, Rung Gai Thuc Giac: he gives ground, rises and walks at you on his hind legs, beating the air, and comes down with both fore hooves: the thorns wake; he wheels a quarter round and a second stamp sends out the two outer rows
    play_('attack1', 2.4, [(0, A0), (.20, U(CROUCH, y=-.14, turn=.22)), (.34, U(CROUCH, y=-.28, turn=-.12)), (.64, U(REAR, gai=.10)), (.80, U(PAW, gai=.12)), (.92, U(REAR, y=-.29, pitch=-.88, gai=.16, LF=(.05, 1.60, .24, 1.0), RF=(.04, 1.35, .40, 1.1))),
        (1.05, U(SLAM, gai=.55)), (1.13, U(DRIVE, gai=1., wide=.15)), (1.27, U(SLAM, y=-.12, pitch=-.10, neck=.12, head=-.05, turn=.45, side=.12, roll=.05, RF=(.10, .62, .30, 1.0), gai=.96, wide=.30, gac=.05, veil=.6)),
        (1.42, U(SLAM, y=-.24, neck=.66, turn=-.40, side=-.10, RF=(.12, 0, .40, 0), gai=.92, wide=.85)), (1.52, U(DRIVE, neck=.78, turn=-.62, side=-.14, roll=-.05, RF=(.12, 0, .40, 0), gai=.88, wide=1.)), (1.76, U(DRIVE, y=-.24, neck=.55, head=.20, turn=-.30, side=-.06, gai=.6, wide=.7)),
        (1.98, U(TOSS, pitch=-.08, neck=-.12, head=-.22, turn=.18, jaw=.6, gai=.34, wide=.36)), (2.4, A0)], mk([1.05, 1.42]), way=Way().at(.32, .10, -.26, .10).at(.62, .06, -.02).at(1.03, 0, .50, 0).hold(1.18).at(1.41, .08, .58, -.42).hold(1.66).home(2.4, .36))
    # ---- spell 2, Gac Xe Trang: a false step aside, down on all fours, a leap over your head; both antlers come down like a gate, and he tears them up out of the ground with a wrench of his whole neck
    GATE = dict(y=-.34, z=.04, pitch=.22, bend=.20, neck=1.24, head=.50, jaw=.4, LF=(.16, 0, .36, 0), RF=(.16, 0, .24, 0), LH=(.10, 0, .30, .25), RH=(.10, 0, .16, .25), gac=-.06, veil=.2)
    play_('attack2', 2.6, [(0, A0), (.18, U(CROUCH, y=-.12, side=.12, turn=.40, roll=.04)), (.42, U(CROUCH, y=-.35, z=-.06, pitch=-.04, bend=.30, neck=.78, turn=-.05, gac=.06)),
        (.56, U(y=-.12, z=.0, pitch=-.40, bend=.02, neck=.05, head=0, jaw=.4, LF=(.05, .30, .20, .9), RF=(.05, .16, .24, .9), LH=(.06, 0, .10, 0), RH=(.06, 0, .04, 0), gac=.10)), (.70, U(AIRY, pitch=-.46, bend=-.18, neck=-.25)), (.82, U(AIRY, pitch=-.26, neck=-.62, head=-.38, gac=.14)),
        (.94, U(AIRY, y=.0, pitch=.02, bend=.06, neck=.30, head=.05, LF=(.10, .12, .52, .3), RF=(.10, .05, .42, .3), LH=(.08, .16, .16, .2), RH=(.08, .10, .06, .2))), (1.05, U(GATE)), (1.15, U(GATE, y=-.58, z=.08, pitch=.30, bend=.26, neck=1.34, head=.56, gac=-.12)),
        (1.30, U(GATE, y=-.50, pitch=.27, neck=1.30, side=-.12, turn=.26, roll=.05, gac=-.10)), (1.42, U(GATE, y=-.54, pitch=.27, neck=1.30, side=.12, turn=-.26, roll=-.05, gac=-.10)),      # he works them loose, left and right
        (1.59, U(GATE, y=-.16, z=0, pitch=-.18, bend=-.08, neck=.22, head=-.34, turn=.10, jaw=1., gac=.14, gai=.8, wide=.7, veil=.6)), (1.72, U(GATE, y=-.05, z=-.08, pitch=-.34, bend=-.14, neck=-.50, head=-.52, jaw=1.1, LF=(.10, .34, .30, .8), RF=(.10, .10, .26, .5), gac=.10, gai=.9, wide=.9, veil=.6)),
        (1.94, U(SLAM, y=-.14, neck=.10, head=-.06, turn=.20, gai=.5, wide=.5)), (2.18, U(y=-.08, neck=.16, turn=-.08, gai=.14, wide=.14)), (2.6, A0)], mk([1.05, 1.59]), way=Way().at(.22, .30, -.06, .14).at(.44, .16, -.20, 0).leap(.60, 1.03, .80, 0, 1.12).hold(1.42).at(1.60, 0, 1.02).at(1.82, 0, .72, -.08).home(2.6, .34))
    # ---- a blow of his own: he hooks up from the left, wheels round on his fore feet and kicks out behind with both hind hooves
    KICK = dict(y=.10, z=.02, pitch=.34, bend=.16, neck=.30, head=.20, jaw=.9, LF=(.10, 0, .10, 0), RF=(.10, 0, .02, 0), gac=.04, gai=.3, veil=.1)
    play_('attack3', 3.0, [(0, A0), (.26, U(CROUCH, y=-.16, turn=-.30, side=-.10)), (.60, U(LOW, turn=-.80, side=-.22, roll=-.08)), (.84, U(LOW, y=-.34, turn=-.86, side=-.26, neck=1.04, roll=-.10)),
        (1.05, U(SLAM, y=-.12, pitch=-.06, bend=-.02, neck=.18, head=-.22, turn=.52, side=.20, roll=.12, jaw=1., gac=.08)), (1.16, U(TOSS, neck=-.40, turn=.80, side=.24, roll=.12)),      # the tines go up under your ribs
        (1.42, U(CROUCH, y=-.20, neck=.35, head=.10, turn=.30, side=.16)), (1.68, U(CROUCH, y=-.22, z=.06, neck=.50, turn=.55, side=.14, LF=(.10, 0, .10, 0), RF=(.10, 0, .02, 0), LH=(.04, 0, .16, 0), RH=(.04, 0, .10, 0))),      # he looks back over his shoulder
        (1.77, U(KICK, y=.0, pitch=.20, LH=(.04, .55, .20, .9), RH=(.04, .48, .12, .9))), (1.86, U(KICK, LH=(.06, 1.02, -.62, 1.15), RH=(.06, .92, -.56, 1.15))), (1.93, U(KICK, pitch=.38, y=.13, LH=(.06, 1.06, -.74, 1.2), RH=(.06, .98, -.70, 1.2))),
        (2.10, U(CROUCH, y=-.10, neck=.30, LH=(.05, .10, .10, .4), RH=(.05, .02, .02, .2))), (2.34, U(CROUCH, y=-.16, neck=.20, head=.05, turn=.10)), (3.0, A0)], mk([1.05, 1.86]), way=Way().at(.34, -.16, -.14, -.22).at(.80, -.10, .08, -.36).at(1.05, .10, .42, .42).hold(1.14).at(1.40, .10, .60, 1.75).at(1.66, 0, .66, 3.05).at(1.98, 0, .70, 3.14).at(2.24, 0, .46, 4.6).at(2.50, 0, .20, 6.0).home(3.0, .34))
    # ---- and another: he lowers his head, scrapes the ground twice, charges in one bound with the horns before him, and throws what they have caught over his back
    play_('attack4', 2.8, [(0, A0), (.16, U(CROUCH, y=-.12, neck=.70, RF=(.03, .20, .20, .6))), (.28, U(CROUCH, y=-.16, neck=.80, RF=(.03, .035, -.16, .5))), (.40, U(CROUCH, y=-.18, neck=.84, RF=(.03, .22, .20, .6))), (.52, U(CROUCH, y=-.26, neck=.90, RF=(.03, .035, -.14, .5))),
        (.66, U(LOW, y=-.36, z=-.14, pitch=.02, LH=(.06, 0, .16, 0), RH=(.06, 0, .10, 0))), (.80, U(AIRY, y=-.06, pitch=-.06, bend=-.06, neck=.62, head=.26, jaw=.5)), (.94, U(AIRY, y=-.10, pitch=.10, bend=.06, neck=.86, head=.30, jaw=.5, LF=(.08, .04, .48, .2), RF=(.08, .10, .36, .2))),
        (1.05, U(LOW, y=-.30, z=.16, pitch=.18, neck=.98, LF=(.10, 0, .42, 0), RF=(.10, 0, .34, 0))), (1.17, U(LOW, y=-.38, z=.20, pitch=.20, neck=1.04, turn=.12, LF=(.10, 0, .42, 0), RF=(.10, 0, .34, 0))), (1.40, U(LOW, y=-.42, z=.10, pitch=.14, neck=1.06, turn=-.22, roll=-.05, LF=(.10, 0, .42, 0), RF=(.10, 0, .34, 0))),
        (1.62, U(TOSS, y=-.20, pitch=-.52, neck=-.30, head=-.40, turn=.25, LF=(.06, .62, .28, 1.0), RF=(.06, .44, .34, 1.1))), (1.74, U(TOSS, y=-.22, pitch=-.60, neck=-.70, head=-.58, turn=.40, LF=(.06, .84, .28, 1.0), RF=(.06, .66, .34, 1.1))),
        (1.98, U(SLAM, y=-.18, neck=.30, turn=.05)), (2.22, U(TOSS, y=-.06, pitch=-.06, neck=-.05, head=-.10, turn=-.22, jaw=.4)), (2.8, A0)], mk([1.05, 1.62]), way=Way().at(.50, 0, -.24).hold(.62).leap(.68, .99, .24, 0, 1.00).at(1.16, 0, 1.12).at(1.42, 0, 1.0).at(1.62, 0, 1.12).hold(1.80).at(2.1, .10, .70, .14).home(2.8, .34))
    # ---- he calls the dead of Camlann: scrapes, rises a little, and bells to one side and the other
    shake = lambda p, t: (p.turn('neck2', 0, .10 * wave(t, 9) * pulse(t, .30, .42, .66, .80), 0), p.turn('head', 0, 0, .10 * wave(t, 9, .12) * pulse(t, .30, .42, .66, .80)))
    play_('howl', 2.8, [(0, A0), (.16, U(CROUCH, y=-.10, RF=(.03, .20, .18, .6))), (.32, U(CROUCH, y=-.18, RF=(.03, .035, -.16, .5))), (.48, U(CROUCH, y=-.20, RF=(.03, .16, .06, .5))), (.66, U(TOSS, pitch=-.46, y=-.20, neck=-.40, LF=(.05, .62, .20, 1.1), RF=(.05, .44, .26, 1.2), gai=.3, wide=.2)), (.86, U(TOSS, pitch=-.30, y=-.16, neck=-.62, head=-.52, jaw=1.2, LF=(.05, .16, .22, .5), gai=.5, wide=.5)),
        (1.05, U(TOSS, y=-.18, neck=-.66, turn=-.30, side=-.08, gai=.7, wide=.7)), (1.80, U(TOSS, y=-.10, neck=-.78, head=-.56, turn=.34, side=.08, jaw=1.3, gai=.7, wide=.7)), (2.20, U(CROUCH, y=-.12, neck=.40, head=.22, jaw=.3, gai=.2, wide=.2)), (2.8, A0)], more=shake, way=Way().at(.46, 0, -.16).at(.84, 0, .06).at(1.10, -.06, .10, -.16).at(1.80, .08, .10, .18).home(2.8, .36))
    play_('hit', .6, [(0, A0), (.13, row(-.10, -.16, -.10, .12, .18, -.20, -.25, -.45, .8, (.02, 0, .03, 0), (.04, .10, -.02, .3), (.03, 0, .04, 0), (.03, 0, -.05, 0), roll=.05, gac=.05)), (.6, A0)], feet=False)
    # ---- spell 3, the wood closes round you: antlers thrown wide, clapped shut over the ground; dragged back and torn up out of the earth; and a leap with a great swing that shuts the wood round another place
    if rage: spin['f'] = lambda t: (TAU / 3 * (smooth(.80, 1.16, t * 4.7) + smooth(1.95, 2.31, t * 4.7) + smooth(3.26, 3.66, t * 4.7)), .30 * sum(pulse(t * 4.7, q - .15, q, q + .10, q + .50) for q in (1.05, 2.20, 3.55)))
    play_('great3', 4.7, [(0, A0), (.34, U(CROUCH, y=-.22, neck=.80, turn=.30, side=.08)), (.68, U(REAR, pitch=-.52, y=-.16, neck=-.40, gac=.22, gai=.15, LF=(.05, .66, .14, 1.0), RF=(.04, .50, .20, 1.1))), (.90, U(REAR, pitch=-.62, y=-.18, neck=-.60, head=-.42, jaw=1., gac=.27, gai=.20, LF=(.06, .84, .22, .8), RF=(.05, .74, .26, .9))),
        (1.05, U(SLAM, neck=.72, head=.35, gac=-.16, gai=.60, wide=.2)), (1.15, U(DRIVE, neck=1.00, head=.46, gac=-.20, gai=.75, wide=.35)), (1.42, U(DRIVE, neck=1.12, head=.50, turn=-.20, side=-.08, gac=-.12, gai=.50, wide=.30)), (1.62, U(DRIVE, y=-.36, neck=1.16, head=.52, turn=.18, side=.08, gac=-.12, gai=.45, wide=.26)),
        (1.95, U(DRIVE, y=-.44, z=-.02, neck=1.22, head=.54, turn=-.06, gac=-.08, gai=.35, wide=.2, LF=(.10, 0, .34, 0), RF=(.10, 0, .28, 0))), (2.20, U(TOSS, neck=-.30, head=-.40, jaw=1.2, gac=.22, gai=.95, wide=.9)), (2.34, U(TOSS, pitch=-.34, neck=-.66, head=-.56, jaw=1.3, gac=.28, gai=1., wide=1., LF=(.06, .30, .24, .8), RF=(.06, .16, .20, .7))),
        (2.66, U(CROUCH, y=-.16, side=.16, neck=.05, head=-.10, turn=.60, jaw=.5, gac=.12, gai=.6, wide=.6)), (3.02, U(CROUCH, y=-.40, side=.16, neck=.40, head=.12, turn=.62, gac=.12, gai=.4, wide=.4)), (3.20, U(AIRY, y=-.08, pitch=-.42, turn=.45, side=.12, gac=.26, gai=.35, wide=.3)), (3.38, U(AIRY, pitch=-.34, neck=-.50, turn=.10, gac=.30, gai=.40, wide=.4)),
        (3.55, U(SLAM, neck=.62, turn=-.42, side=-.12, gac=-.12, gai=.9, wide=.8)), (3.66, U(DRIVE, y=-.40, neck=.98, head=.42, turn=-.60, side=-.14, gac=-.20, gai=1., wide=1.)), (3.92, U(DRIVE, y=-.32, neck=.80, turn=-.44, side=-.10, gac=-.14, gai=.9, wide=.9)), (4.22, U(TOSS, y=-.06, pitch=-.05, neck=.0, head=-.12, turn=.10, jaw=.4, gai=.3, wide=.3)), (4.7, A0)], mk([1.05, 2.20, 3.55]),
        way=Way().at(.36, .12, -.24, .10).at(.86, .04, .10, 0).at(1.04, 0, .40).hold(1.60).at(1.96, 0, .18).at(2.18, 0, .24).hold(2.40).at(2.98, .34, .0, .55).leap(3.18, 3.53, .42, -.12, .72).hold(3.96).home(4.7, .36))
    # ---- spell 4, the roots follow you: he comes on, treading them out of the ground left and right and left, ever harder, then rises and brings both hooves down
    K = [(0, A0), (.40, U(CROUCH, y=-.20, side=-.05, turn=.12))]; W = Way().at(.60, -.05, -.18)
    for i in range(6):
        t0 = 1.05 + .5 * i; e = 1 if i % 2 == 0 else -1; k = .80 + .06 * i; up_ = (.05, .56 + .06 * i, .22, 1.0); dn = (.05, 0, .16, 0); L, R = (up_, dn) if e > 0 else (dn, up_); o = dict(LF=dn, RF=dn, LH=(.04, 0, .10, 0), RH=(.04, 0, .02, 0))
        K += [(t0 - .19, U(y=-.06, z=-.05, pitch=-.26 * k, bend=-.07, side=-.12 * e, neck=-.20 * k, head=-.18, turn=-.34 * e, jaw=.5 * k, LF=L, RF=R, LH=o['LH'], RH=o['RH'], roll=.10 * e * k, gac=.10 * k, gai=.20 + .06 * i, wide=.05 * i, veil=.6)),
              (t0, U(o, y=-.16 * k, z=.04, pitch=.08, bend=.11, side=.09 * e, neck=.42 * k, head=.18, turn=.30 * e, jaw=.5 * k, roll=-.06 * e * k, gac=-.05, gai=.45 + .08 * i, wide=.10 + .10 * i, veil=.4)), (t0 + .08, U(o, y=-.26 * k, z=.05, pitch=.11, bend=.17, side=.11 * e, neck=.62 * k, head=.24, turn=.38 * e, jaw=.2, roll=-.08 * e * k, gac=-.08, gai=.50 + .08 * i, wide=.15 + .10 * i, veil=.45))]
        W.at(t0 - .22, .06 * -e, .07 * i, -.10 * e).at(t0 - .01, .17 * e, .07 * i + .10, .20 * e)
    K += [(3.84, U(CROUCH, y=-.34, z=-.14, gai=.5, wide=.4)), (4.06, U(REAR, gac=.14, gai=.45, wide=.35)), (4.17, U(PAW, pitch=-.90, gac=.18, gai=.5, wide=.4)), (4.32, U(SLAM, gac=-.08, gai=.95, wide=.9)), (4.43, U(DRIVE, y=-.38, pitch=.20, bend=.26, neck=1.00, head=.42, gac=-.12, gai=1., wide=1.)), (4.70, U(DRIVE, neck=.85, turn=.10, gac=-.08, gai=.9, wide=.9)), (5.02, U(TOSS, y=-.08, pitch=-.06, neck=0, head=-.10, turn=-.10, jaw=.4, gai=.3, wide=.3)), (5.5, A0)]
    if rage: spin['f'] = lambda t: (TAU * smooth(3.60, 4.50, t * 5.5), -.26 * sum(pulse(t * 5.5, 1.05 + .5 * i - .16, 1.05 + .5 * i, 1.09 + .5 * i, 1.30 + .5 * i) for i in range(6)) + .35 * pulse(t * 5.5, 4.0, 4.34, 4.5, 5.0))
    play_('great4', 5.5, K, mk([1.05 + .5 * i for i in range(6)] + [4.32]), way=W.at(3.84, 0, .26, 0).at(4.31, 0, .82).hold(4.72).home(5.5, .36))
    # ---- spell 5, the graves come up: he paces a ring, and at every sixth of it a hoof calls a stone; the last one he calls with both
    K = [(0, A0), (.40, U(CROUCH, y=-.20, turn=.30))]; W = Way().at(.50, .10, -.16, -.12)
    for i in range(6):
        t0 = 1.05 + .42 * i; e = 1 if i % 2 == 0 else -1; k = .85 + .05 * i; up_ = (.06, .60 + .04 * i, .24, 1.05); dn = (.06, 0, .16, 0); big = i == 5; o = dict(LF=dn, RF=dn, LH=(.04, 0, .10, 0), RH=(.04, 0, .02, 0)); L, R = (up_, up_) if big else (up_, dn) if e > 0 else (dn, up_)
        K += [(t0 - .17, U(y=-.07 - .10 * big, z=-.04, pitch=-.24 * k - .28 * big, bend=-.06, side=.10, neck=-.22, head=-.20, turn=.20 - .24 * e, jaw=.6, LF=L, RF=R, LH=o['LH'], RH=o['RH'], roll=.09 * e * k * (not big), gac=.10, gai=.25, veil=.6)), (t0, U(o, y=-.18 * k, z=.04, pitch=.09, bend=.12, side=.10, neck=.55 * k, head=.24, turn=.20 + .30 * e, jaw=.4, roll=-.06 * e, gac=-.06, gai=.55, wide=.1 + .08 * i, veil=.4)), (t0 + .08, U(o, y=-.27 * k, z=.05, pitch=.12, bend=.18, side=.12, neck=.80 * k, head=.32, turn=.20 + .36 * e, roll=-.07 * e, gac=-.09, gai=.6, wide=.15 + .08 * i, veil=.45))]
        W._put(t0 - .20, .14 * np.sin(1.05 * i), .10 + .10 * np.cos(1.05 * i), W.P[-1][3] + .25); W._put(t0 + .02, .16 * np.sin(1.05 * i + .5), .16 + .10 * np.cos(1.05 * i + .5), TAU / 6 * (i + 1))
    if rage: spin['f'] = lambda t: (-TAU * smooth(.8, 3.6, t * 4.6), .25 * sum(pulse(t * 4.6, 1.05 + .42 * i - .14, 1.05 + .42 * i, 1.09 + .42 * i, 1.28 + .42 * i) for i in range(6)))
    play_('great5', 4.6, K + [(3.55, U(DRIVE, y=-.24, neck=.70, turn=.10, gai=.7, wide=.7)), (3.86, U(TOSS, y=-.10, neck=-.50, head=-.44, turn=-.16, gai=.5, wide=.5)), (4.6, A0)], mk([1.05 + .42 * i for i in range(6)]), way=W.hold(3.50).home(4.6, .38))
    # ---- spell 6, the hedge of horns: head down he goes across from his right to his left, mowing, tosses, and mows all the way back
    K = [(0, A0), (.36, U(CROUCH, turn=-.40, side=-.10)), (.80, U(LOW, y=-.32, turn=-.92, side=-.28, roll=-.08, neck=1.02))]; W = Way().at(.40, -.20, -.12, -.20).at(.86, -.42, .02, -.44); mow = lambda u, e: U(LOW, y=-.26 - .05 * np.sin(PI * u), turn=e * (-.80 + 1.60 * u), side=e * (-.24 + .48 * u), roll=e * (-.09 + .18 * u), neck=.94 + .08 * np.sin(u * TAU * 3), gac=.06, gai=.5, wide=.4)
    for k_, e in ((0, 1), (2.45, -1)):
        K += [(1.05 + k_ + .26 * i, mow(i / 6, e)) for i in range(7)]; W.at(1.05 + k_, -.34 * e, .16, -.36 * e).at(1.05 + k_ + .78, 0, .34, 0).at(1.05 + k_ + 1.56, .36 * e, .18, .38 * e)
        if e > 0: K += [(2.80, U(TOSS, y=-.12, neck=-.35, turn=.70, side=.20, roll=.08, gai=.5, wide=.4)), (3.08, U(TOSS, pitch=-.40, y=-.18, neck=-.55, turn=.60, side=.18, LF=(.06, .50, .24, 1.), RF=(.06, .34, .28, 1.), gai=.5, wide=.4)), (3.30, U(LOW, y=-.34, turn=.90, side=.28, roll=.08, neck=.98, gai=.5, wide=.4))]; W.hold(3.20)
    if rage: spin['f'] = lambda t: (TAU / 2 * (smooth(1.0, 2.7, t * 6.2) - smooth(3.4, 5.1, t * 6.2)), .2 * pulse(t * 6.2, .9, 1.2, 4.9, 5.3))
    play_('great6', 6.2, K + [(5.34, U(TOSS, y=-.12, neck=-.40, turn=-.55, side=-.16, gai=.5, wide=.4)), (5.62, U(TOSS, y=-.08, neck=-.10, head=-.12, turn=-.10, jaw=.4, gai=.2, wide=.2)), (6.2, A0)], mk([1.05, 3.50]), way=W.hold(5.20).home(6.2, .38))
    # ---- spell 7, the wood flowers and closes: a stamp, a hop, a great rearing; then he drags the ring shut with his horns, and leaps up and comes down on all fours in the middle of it
    if rage: spin['f'] = lambda t: (TAU / 3 * sum(smooth(q - .2, q + .2, t * 5.8) for q in (1.05, 1.85, 2.65)) - TAU / 2 * (smooth(3.4, 3.9, t * 5.8) + smooth(4.3, 4.8, t * 5.8)), .16 * smooth(.9, 1.1, t * 5.8) + .18 * smooth(1.7, 1.9, t * 5.8) + .20 * smooth(2.5, 2.7, t * 5.8) - .27 * smooth(3.6, 3.8, t * 5.8) - .27 * smooth(4.5, 4.7, t * 5.8))
    play_('great7', 5.8, [(0, A0), (.36, U(CROUCH, turn=.20)), (.82, U(TOSS, pitch=-.32, y=-.12, neck=-.30, turn=-.20, roll=-.08, LF=(.06, .74, .24, 1.1), gac=.12, gai=.15)), (1.05, U(SLAM, turn=.16, gai=.45)), (1.14, U(DRIVE, y=-.26, neck=.72, turn=.22, gai=.55)),
        (1.46, U(CROUCH, y=-.34, neck=.50, gai=.45)), (1.66, U(AIRY, y=-.04, pitch=-.24, neck=-.20, gai=.40)), (1.85, U(SLAM, y=-.22, neck=.62, gai=.8, wide=.35)), (1.94, U(DRIVE, y=-.34, gai=.85, wide=.45)), (2.22, U(CROUCH, y=-.30, gai=.6, wide=.4)), (2.40, U(REAR, gac=.16, gai=.5, wide=.4)), (2.50, U(PAW, pitch=-.88, neck=-.50, gac=.20, gai=.5, wide=.4)), (2.65, U(SLAM, gai=.95, wide=.9)), (2.74, U(DRIVE, y=-.36, gai=1., wide=1.)),
        (3.05, U(TOSS, y=-.12, neck=-.50, gac=.26, gai=1., wide=1.)), (3.40, U(TOSS, y=-.18, pitch=-.30, neck=-.66, head=-.54, gac=.32, jaw=1.3, gai=1., wide=1., LF=(.06, .22, .24, .6))), (3.62, U(LOW, y=-.26, neck=.70, gac=.10, gai=.9, wide=.8)), (3.75, U(DRIVE, y=-.34, neck=1.04, head=.44, gac=-.22, gai=.7, wide=.45)), (3.98, U(DRIVE, y=-.40, z=-.02, neck=1.10, head=.46, gac=-.20, gai=.55, wide=.3)),
        (4.24, U(CROUCH, y=-.46, z=-.10, bend=.30, neck=.80, gac=.04, gai=.4, wide=.2)), (4.40, U(AIRY, y=.0, pitch=-.36, gac=.24, gai=.3, wide=.1)), (4.52, U(AIRY, pitch=-.10, bend=.04, neck=-.10, gac=.16, gai=.3, wide=.1, LF=(.08, .20, .34, .4), RF=(.08, .16, .26, .4))), (4.65, U(SLAM, y=-.30, gac=-.16, gai=1., wide=.3)), (4.75, U(DRIVE, y=-.48, pitch=.14, neck=.98, head=.42, gac=-.20, gai=1., wide=.35)),
        (5.05, U(DRIVE, y=-.28, neck=.60, turn=.12, gai=.6, wide=.2)), (5.32, U(TOSS, y=-.06, pitch=-.05, neck=-.02, head=-.10, jaw=.4, gai=.2, wide=.1)), (5.8, A0)], mk([1.05, 1.85, 2.65, 3.75, 4.65]),
        way=Way().at(.40, .12, -.18, .10).at(1.03, 0, .16, -.10).hold(1.30).leap(1.56, 1.83, .20, .14, .44).hold(2.05).at(2.30, .06, .36, 0).at(2.63, 0, .80).hold(2.82).at(3.36, 0, .58).at(3.60, 0, .76).at(4.00, 0, .40).leap(4.30, 4.63, .62, 0, .55).hold(4.92).home(5.8, .38))
    # ---- spell 8, the hunt: hooves and horns in turn, from ever another side; he bounds in with his fore feet, thrusts with his horns, springs aside
    K = [(0, A0), (.30, U(CROUCH, y=-.20, RF=(.03, .18, .16, .6))), (.52, U(CROUCH, y=-.26, RF=(.03, .035, -.14, .5)))]; W = Way().at(.50, -.10, -.22, -.10)
    for i in range(8):
        t0 = 1.05 + .52 * i; e = (1, -1, -1, 1)[i // 2]; a_ = e * (.42 if i % 2 == 0 else .20); x = -.26 * e
        if i % 2 == 0:      # hooves
            K += [(t0 - .25, U(CROUCH, y=-.30, neck=.30, turn=.2 * e)), (t0 - .12, U(AIRY, y=-.06, pitch=-.34, neck=-.36, turn=.2 * e, LF=(.05, .50, .28, .9), RF=(.05, .36, .36, .9), gai=.3))] + [(t0, U(SLAM, y=-.22, turn=-.2 * e, gai=.6, wide=.4)), (t0 + .09, U(DRIVE, y=-.32, neck=.74, turn=-.26 * e, gai=.65, wide=.5))]; W.leap(t0 - .22, t0 - .02, .19, x, .34 + .05 * i); W.P[-1][3] = a_; W.P[-2][3] = a_ * .7 + W.P[-4][3] * .3; W.P[-3][3] = a_ * .3 + W.P[-4][3] * .7
        else: K += [(t0 - .20, U(LOW, y=-.30, z=-.10, turn=.62 * e, side=.20 * e, roll=.06 * e, neck=.86, gai=.4, wide=.3)), (t0, U(LOW, y=-.24, z=.18, pitch=.06, neck=.60, head=.10, turn=-.34 * e, side=-.12 * e, jaw=.9, gac=.06, gai=.5, wide=.4)), (t0 + .10, U(TOSS, y=-.12, z=.12, pitch=-.10, neck=-.06, head=-.24, turn=-.56 * e, side=-.18 * e, roll=-.08 * e, gac=.12, gai=.4, wide=.3))]; W.at(t0 - .20, x, .20 + .04 * i, a_).at(t0 - .01, x * .5, .56 + .04 * i, -a_).hold(t0 + .08)
    if rage: spin['f'] = lambda t: (.5 * np.sin(TAU * t * 2) + TAU * smooth(.2, .8, t), .22 * sum(pulse(t * 6.0, q - .12, q, q + .06, q + .26) for q in 1.05 + .52 * np.arange(8)))
    play_('great8', 6.0, K + [(5.02, U(TOSS, y=-.18, pitch=-.36, neck=-.60, head=-.50, jaw=1.2, LF=(.05, .44, .24, 1.), RF=(.05, .28, .28, 1.), gai=.4, wide=.3)), (5.34, U(SLAM, y=-.14, neck=.20, head=.0, gai=.2, wide=.2)), (6.0, A0)], mk([1.05 + .52 * i for i in range(8)]), way=W.home(6.0, .40))
    spin['f'] = None
    # ---- its first bar is empty: it goes down on its knees among its stones, and what sleeps under them pushes it up again
    kn = lambda y, pi, nk, hd, tn, jw, rl, a=1., **o: row(y, .06, pi, .10, .0, nk, hd, tn, jw, (.04, .02 + .04 * a, .03 - .47 * a, 1.55), (.04, .02 + .04 * a, .08 - .42 * a, 1.55), (.05, 0, .14, 0), (.05, 0, .06, 0), roll=rl, **o)      # on its knees, the shins folded back under it
    tremble = lambda p, t: (lambda a: (p.turn('spine2', 0, 0, .030 * wave(t, 26) * a), p.turn('neck2', 0, .05 * wave(t, 24, .1) * a, 0), [None if rage else p.turn(b, .05 * wave(t, 22, i * .17) * a, 0, .06 * wave(t, 25, i * .31) * a) for i, (b, *_) in enumerate(BIA)]))(pulse(t, .30, .42, .55, .66))
    play_('phase', 2.4, [(0, A0), (.22, row(-.12, -.12, -.10, .04, .12, -.20, -.25, .35, .9, (.03, 0, .03, 0), (.05, .16, .02, .5), (.04, 0, .05, 0), (.04, 0, -.03, 0), roll=.06, gac=.04, veil=.5)),
        (.56, kn(-.10, .50, .70, .20, .15, .5, .05, gac=-.03, veil=.3)), (.84, kn(-.27, .76, 1.05, .06, -.05, .1, -.02, gac=-.10, veil=.2)), (1.12, kn(-.30, .78, 1.12, .08, -.05, .1, .0, gac=-.12, gai=.12, veil=.2)),
        (1.24, kn(-.30, .74, 1.0, .10, -.03, .4, .0, gac=.02, gai=.95, wide=.90, veil=.3)),      # at the burst he is still down, in a cage of his own thorns: here the game changes the body
        (1.34, row(-.22, .04, .34, .04, 0, .62, -.05, 0, .9, (.06, .12, -.04, 1.3), (.06, .12, .02, 1.3), (.05, 0, .12, 0), (.05, 0, .04, 0), gac=.14, gai=1., wide=1., veil=.5)),
        (1.52, row(-.10, -.06, -.62, -.16, 0, -.62, -.52, 0, 1.3, (.06, .86, .22, 1.1), (.05, .76, .28, 1.2), (.05, 0, .18, 0), (.05, 0, .10, 0), gac=.26, gai=1., wide=1., veil=.7)), (1.70, row(-.10, -.05, -.64, -.16, 0, -.68, -.56, .05, 1.3, (.06, .90, .22, 1.1), (.05, .82, .28, 1.2), (.05, 0, .18, 0), (.05, 0, .10, 0), gac=.28, gai=1., wide=1., veil=.7)),
        (1.96, row(-.18, .04, .08, .12, 0, .45, .20, 0, .4, (.05, 0, .18, 0), (.05, 0, .12, 0), (.04, 0, .10, 0), (.04, 0, .02, 0), gac=-.05, gai=.7, wide=.7, veil=.4)), (2.4, A0)], more=tremble)
    # ---- its death: the fore legs give way, it will not lie down, then the haunches go and it falls on its right side; the stones slide off its back; the crown comes down last
    down = lambda y, rl, nk, hd, tn, jw, a=1., **o: row(y, .02, -.04, .02, .02, nk, hd, tn, jw, (.05 + .33 * a, .03, .10 + .42 * a, 1.45), (.05 - .52 * a, .03, .22 + .48 * a, 1.45), (.10 + .46 * a, .01, .40, -1.3 * a), (.10 - .55 * a, .01, .46, -1.3 * a), roll=rl, **o)
    KEY = [(0, A0), (.26, row(-.08, -.14, -.16, 0, .12, -.50, -.40, .30, 1.1, (.02, 0, .03, 0), (.04, .24, .05, .6), roll=.05, gac=.05)),
        (.60, kn(-.06, .52, .30, .05, .10, .7, .04, veil=.4)), (.74, kn(-.26, .78, .75, .10, .05, .4, .04, veil=.3)), (1.18, kn(-.22, .62, .05, -.30, -.12, .9, -.03, gac=.04, veil=.4)), (1.40, kn(-.24, .66, .15, -.15, -.05, .8, .02, veil=.4)),
        (1.86, down(-1.02, .36, .10, -.10, .05, .7, .7, veil=.3)), (2.06, down(-1.22, .66, .35, .05, .05, .4, 1., veil=.2)), (2.18, down(-1.20, .72, .45, .05, .05, .3, 1., veil=.2)), (2.32, down(-1.23, .78, .50, .0, .05, .3, 1., veil=.2)),
        (2.62, down(-1.23, .80, .85, -.15, .05, .3, 1., veil=.2)), (2.92, down(-1.23, .80, 1.44, -1.36, .05, .2, 1., veil=.2)), (3.04, down(-1.23, .80, 1.42, -1.36, .05, .3, 1., veil=.2)), (3.20, down(-1.23, .80, 1.44, -1.36, .05, .2, 1., veil=.2)), (4.0, down(-1.23, .80, 1.44, -1.36, .05, .15, 1., veil=.2))]
    slide = [(1.00, -1.02, .62, .5), (1.62, -.92, .02, -.4), (1.74, -1.70, -.34, .7), (1.70, -.92, -.66, -.3), (1.86, -1.74, -1.16, .2), (1.66, -.92, -1.34, -.5), (1.90, -2.02, -.75, 1.2)]      # when each begins to slip, where it comes to rest (x, z), which way its head then points
    if rage: slide = [(1.72, -1.02, .42, .5), (1.50, -1.55, -.42, -.4), (1.96, -1.35, -1.62, .7), (1.84, 1.10, -1.62, 2.6), (1.60, 1.62, -.30, -2.8), (2.10, 2.20, -1.25, 3.6), (2.24, -.45, -1.95, 1.2)]      # the wheel breaks: they fall out of the air where they hung
    SD = 4.0; at_ = lambda t: pose(kf(t / SD, [k / SD for k, _ in KEY], [r for _, r in KEY]), t / SD); held = {}

    def slip(b, P, t, a):
        """While it slips it stays on the back: over the edge of it, ever faster."""
        E = A(-.40, 1.84, P[2]); m = A(min(P[0], 0) * .4 - .19, 2.10, P[2]); k = a * a; q = P * (1 - k) ** 2 + m * 2 * k * (1 - k) + E * k * k; R, o = t.up(b); return o + R @ (q - sk.pos[sk.parent[sk.i(b)]]), R

    def fall(p, t):
        t *= SD; c = smooth(2.60, 2.95, t); p.turn('neck', .88 * c); p.turn('neck2', -.80 * c); p.turn('head', 0, 0, .36 * smooth(2.72, 3.06, t) - .06 * pulse(t, 3.06, 3.14, 3.16, 3.30))      # the neck lies stretched out, the chin on the ground
        for b in ('bom2_1', 'bom3_1'): p.turn(b, 0, 0, -1.05 * smooth(1.55, 2.05, t))      # the mane on the side he lies on is swept out from under him
        for b in HANG:      # what hangs from the horn that lies on the ground lies down too
            if sk.names[sk.parent[sk.i(b)]] == 'gacR' or b.startswith(('lampB', 'bellA', 'bellB', 'ten2', 'day2', 'day3')): p.face(b, rot((0, 0, 1), -(2.05 if b[:3] == 'day' else 1.85) * smooth(2.78, 3.10, t)))
        for i, (b, P, S, V) in enumerate(BIA):
            t0, X, Zz, yaw = slide[i]; t1 = t0 + (0 if rage else .46)
            if t <= t0: continue
            y_ = A(-np.cos(yaw), 0, np.sin(yaw)); G1 = np.stack([np.cross(y_, (0, 1, 0)), y_, A(0, 1, 0)], 1) @ S.T
            if t < t1: a = (t - t0) / .46; o, R = slip(b, P, p, a); G = R @ rot((0, 0, 1), .55 * a * a)
            else:
                if b not in held: q = at_(t1); o0, R0 = slip(b, P, q, 1.) if not rage else q.glob(b)[::-1]; held[b] = o0, R0 @ (rot((0, 0, 1), .55) if not rage else np.eye(3))
                o0, R0 = held[b]; dt = t - t1; T = np.sqrt(2 * max(o0[1] - .10, .02) / 9.8) + .02; x = min(dt / T, 1.); far = 1 - np.exp(-3.2 * max(dt - T, 0) / .25); o = o0 + (A(X, 0, Zz) - o0) * (.80 * x + .20 * far); o[1] = max(o0[1] - 4.9 * dt * dt, .02); r = Rotation.from_matrix(R0.T @ G1).as_rotvec(); G = R0 @ Rotation.from_rotvec(r * smooth(0, 1, min(dt / (T + .16), 1.))).as_matrix(); w = max(dt - T - .16, 0); G = G @ S @ rot((1, 0, 0), .10 * np.exp(-w * 9) * abs(np.sin(w * 16)) * (w > 0)) @ S.T
                o[1] += max(.004 - (V @ G.T)[:, 1].min() - o[1], -.3 if dt > T + .16 else 0)
            R, u = p.up(b); p.R[b] = R.T @ G; p.t[b] = R.T @ (o - u) - sk.off(b)
    play_('die', SD, KEY, more=fall, feet=False)
    lights = [dict(bone='lampA2', off=[0, -.22, 0], col='ffb35a', range=3.2, power=.9), dict(bone='spine', off=[0, .55, -.1], col='ffb860', range=2.6, power=.6)]
    return finish(name, sk, M, C, ('d8d2c4', '463c33', '9a7a42', 'c4bba8', '2fb583', 'c9bd9f') if not rage else ('b9bcb0', '1c1e1c', '7d683c', '868880', '0a8a4c', 'c9bd9f'), sk.meta['speed'], 5.0 if rage else 4.1, lights=lights if not rage else [dict(bone='head', off=[0, .7, .1], col='3dffa8', range=5.0, power=1.5), dict(bone='chest', off=[0, .1, .75], col='3dffa8', range=3.0, power=1.0)], rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.1, bias=2.5, near=13., feet=['pawL', 'pawR', 'hpawL', 'hpawR'], vet=[('gacL', .55), ('gacR', .55), ('pawL', -.8), ('pawR', -.8), ('hpawL', -.8), ('hpawR', -.8)]))
