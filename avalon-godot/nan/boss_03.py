"""Boss 3, the Stone Knight: the last of the ten who swore to hold the road, grown together with the gate he held.
His shoulders are its two towers, its arch stands behind his head with the bell that has no voice, its portcullis hangs on his back.
Nine candles burn on him, each down to another hour; the tenth light is his own heart, seen through the broken breastplate."""
from bosses import *
from beasts import _orb, _strip
from human import Human
from moves import Mover
PALE = '77756e'; WARM = '7d705d'; DARK_ = '5d5c5a'; MOSS = '5f7338'; AMBER = 'ffab4a'
LB, LS, HS = 1.16, .26, .60      # the blade from the fist to its point; the fist above the middle of the shield; half the height of the shield (units of a man of 1.78 m)


def blocks(u, y, tall, long, seed=0):
    """Laid stone: how deep in a joint a point lies (0..1), and a number 0..1 for its block."""
    r = np.floor(y / tall); x = u / long + .5 * (r % 2) + .17 * np.sin(r * 3.1 + seed); c = np.floor(x); a = np.minimum(y / tall - r, 1 - (y / tall - r)) * tall; b = np.minimum(x - c, 1 - (x - c)) * long; h = np.sin(r * 12.9 + c * 78.2 + seed) * 43758.5; return smooth(.020, .006, np.minimum(a, b)), h - np.floor(h)


def rock(c, tris, col=PALE, seed=0., amp=.010, f=5., moss=.7, crack=.012, cf=1.6, joint=None, mosscol=MOSS):
    """Clay turned to old cut stone. joint(p): the (u, y, tall, long) of its masonry. Edges are worn pale, corners hold dirt."""
    if joint: c.bend(lambda p: blocks(*joint(p), seed)[0] * .016 + (blocks(*joint(p), seed)[1] - .5) * .012, .05)
    hewn(c, amp, f, crack, cf, .035, seed); p = c.part(tris, stuff=BONE); d = c.d; soft = ndimage.gaussian_filter(np.clip(d, -.12, .12), 3.); o = c.like(); o.d = soft - np.clip(d, -.12, .12); bow = o.at(p.v) / c.res; weather(p, col, .60, seed, cf, .045, moss, mosscol)
    if joint: j, h = blocks(*joint(p.v), seed); p.col *= ((.80 + .40 * h) * (1 - .45 * j))[:, None]
    p.col = np.clip(p.col * (1 + np.clip(bow * .9, -.45, .55))[:, None], 0, 1); return p


def flowers(P, N, seed=0, size=.030):
    """Small white flowers, the ones that somebody laid at the smallest statue and that went on growing."""
    g = np.random.default_rng(seed); out = []
    for q, n in zip(P, N):
        R = frame(unit(n + g.normal(size=3) * .3)); s = size * g.uniform(.7, 1.2); a = np.arange(10) / 10 * TAU + g.random(); r = np.where(np.arange(10) % 2, .42, 1.) * s; v = np.r_[[[0, 0, .016]], np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + .024], 1)]; i = np.arange(10); f = np.stack([0 * i, 1 + i, 1 + (i + 1) % 10], 1); c = hexc(g.choice(['f0ead8', 'e8dcf0', 'f6f0e4'])); o = join([wind(Part(v + A(0, 0, e * .001), f, np.tile(A(0, 0, e), (11, 1)), stuff=CLOTH, col=c)) for e in (1., -1.)]); y = _orb((0, 0, .028), s * .26, 6, (1, 1, .6), stuff=CLOTH, col=hexc('e8b23c')); out.append(join([o, y]).map(R, q))
    return join(out)


@boss
def trum_03():
    h = Human(3.30, wide=1.30, limb=1.30, headk=1.34, leg=.98, seed=31, arm=1.06); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; P = lambda x, y, z: A(x, y, z) * k; U = lambda x, y, z: A(x * k, up(y), z * k); g = np.random.default_rng(3); z = k * h.limb; res = .0068 * k
    # ---- what is left of the man between the stones: dark mail
    h.trousers(col='34353a', low=.12, amp=.5, grow=-.010 * k); h.shirt(.010 * k, .96, .004, .92, col='34353a', amp=.6, tris=5000); hush(sk, M.parts[0], [], 4)
    for q in M.parts: q.col *= (.75 + .5 * (np.sin(q.v[:, 1] * 150) * np.sin((q.v[:, 0] + q.v[:, 2]) * 130) > 0))[:, None]
    # ---- breastplate, broken open over the heart
    HEART = U(.070, 1.295, .125); c = h.trunk.like(); c.d -= .040 * k; c.ball(U(0, 1.29, .085), A(.150, .150, .085) * k, .06 * k); c.ball(U(0, 1.29, -.075), A(.150, .150, .075) * k, .06 * k); x, y, zz = c.grid(); c.d = np.maximum(c.d, np.float32(up(1.135) + .05 * k * np.abs(x) / (.2 * k) * 0 - y)); c.d = np.maximum(c.d, np.float32(-(np.sqrt((np.abs(x) - .262 * k) ** 2 + (y - up(1.36)) ** 2 * .55) - .085 * k))); c.d = np.maximum(c.d, np.float32(y - up(1.475)))
    c.path([U(0, 1.45, .13), U(0, 1.30, .175), U(0, 1.15, .13)], [.012 * k, .016 * k, .012 * k], .03 * k)      # a keel down the breast
    c.bend(lambda p: .014 * np.exp(-((np.abs(np.linalg.norm((p - U(0, 1.60, .1)) * [1, 1, 0], axis=1) - .34 * k)) / .012) ** 2) * (p[:, 2] > 0)); c.ball(HEART + P(0, 0, .050), A(.062, .072, .075) * k, .006, '-')
    for a in np.arange(7) / 7 * TAU + .3: L_ = g.uniform(.07, .13); q = [HEART + P(np.cos(a) * r_ + .012 * np.sin(r_ * 90 + a), np.sin(a) * r_, .02) for r_ in (.03, L_ * .7, L_)]; [c.put(lambda X, Y, Z, u=u, v=v: np.sqrt(np.maximum((X - u[0] - (v[0] - u[0]) * (t_ := np.clip(((X - u[0]) * (v[0] - u[0]) + (Y - u[1]) * (v[1] - u[1])) / ((v[:2] - u[:2]) @ (v[:2] - u[:2])), 0, 1))) ** 2 + (Y - u[1] - (v[1] - u[1]) * t_) ** 2, 0)) - .010 * (1.2 - t_ * .5) + 9. * (Z < .05), np.minimum(u, v) - .2, np.maximum(u, v) + .2, 0, '-') for u, v in zip(q, q[1:])]
    M.add(rock(c, 16000, PALE, 1., amp=.009, crack=.010, moss=.75, joint=lambda v: (np.arctan2(v[:, 0], v[:, 2] + .02) * .20 * k + 3., v[:, 1] - up(1.135) + .083 * k + 1.007 - 1.007 % (.092 * k), .092 * k, .17 * k)), 'chest', soft=0)
    M.add(_orb(HEART + P(0, 0, .004), .046 * k, 14, (1, 1.15, .6), stuff=GLOW, col=hexc(AMBER), glow=1.), 'chest', soft=0); a = np.arange(24) / 24 * TAU; ring = lambda r, zz_: np.stack([np.cos(a) * r, np.sin(a) * r * 1.12, 0 * a + zz_], 1) * k + HEART
    M.add(join([tube(ring(.052, .040), .006 * k, 6, closed=True, stuff=METAL, slot=3)] + [tube([HEART + P(np.cos(b) * .037, np.sin(b) * .041, .040), HEART + P(np.cos(b) * .052, np.sin(b) * .058, .040)], .0032 * k, 5, stuff=METAL, slot=3) for b in np.arange(12) / 12 * TAU] + [tube([HEART + P(0, 0, .050), HEART + P(*q, .046)], .0036 * k, 5, stuff=METAL, slot=3) for q in ((.030, .012), (-.006, .044))]), 'chest', soft=0)      # a clock hand and its hours
    for i, (y0, y1, gr, b) in enumerate(((1.075, 1.150, .040, 'spine'), (1.015, 1.090, .046, 'spine'), (.940, 1.030, .054, 'hips'))):
        c = h.trunk.like(); c.d -= gr * k; y = c.grid()[1]; c.d = np.maximum(c.d, np.float32(np.maximum(up(y0) - y, y - up(y1)))); c.d = np.maximum(c.d, -(c.d + 9)); M.add(rock(c, 3000, PALE, 4. + i, amp=.010, moss=.3), b, soft=0)
    # ---- helm: a tower keep of a helmet, its crest broken off, two lights behind the slit
    he = Clay((-.17, -.10, -.19), (.17, .38, .20), .0048); he.cone((0, .010, .010), (0, .190, .002), .098, .106, 0, flat=(.96, 1, 1.10)); he.ball((0, .190, .0), (.106, .070, .116), .02); he.d = np.maximum(he.d, np.float32(-.060 - he.grid()[1])); he.path([(0, .235, .100), (0, .285, .05), (0, .300, -.02)], [.014, .017, .016], .012); he.path([(0, .285, -.055), (0, .250, -.105), (0, .160, -.130)], [.016, .015, .012], .012); he.block((0, .124, .13), (.072, .0085, .075), .003, .002, '-'); he.block((0, .050, .13), (.0055, .040, .06), .002, .002, '-'); [he.cone((e * x_, y_, .05), (e * x_, y_, .20), .0050, .0050, .001, '-') for e in (1, -1) for x_ in (.028, .052) for y_ in (.015, .045, .075)]
    he.bend(lambda p: -.008 * np.exp(-((p[:, 1] - .146) / .009) ** 6) - .008 * np.exp(-((p[:, 1] - .101) / .009) ** 6) * (p[:, 2] > 0) - .008 * np.exp(-((np.abs(p[:, 0]) - .012) / .009) ** 4) * (p[:, 2] > 0) * (p[:, 1] < .10)); he.block((-.095, .235, .07), (.050, .040, .055), .004, .004, '-', rot((1, .4, .8), .6)); p = rock(he, 8000, '625d55', 2., amp=.007, f=11., crack=.006, cf=5., moss=.40); h.onhead(p)
    w = np.linspace(.25, 1.75, 17); q = np.stack([0 * w, .180 + .108 * np.sin(w * PI / 2 + .35), .115 * np.cos(w * PI / 2 + .35)], 1).repeat(9, 0) + g.normal(size=(153, 3)) * [.007, .004, .006]; o = unit(q - A(0, .15, 0)); h.onhead(locks(q, o * .8 + A(0, .1, -.55) + g.normal(size=(153, 3)) * .12, .125 * g.uniform(.45, 1.1, 153), .0085, .5, 4, 4, (0, -.8, -.6), .5, .05, 9, slot=2, col=(1.05, .95, .9), tipcol=(.55, .5, .45), vary=.3, stuff=HAIR))      # what is left of a red crest
    p = p; h.onhead(_strip([(-.070, .124), (.070, .124)], .074, .020)); [h.onhead(_orb((e * .034, .124, .090), .0098, 12, (1.5, .75, .6), stuff=GLOW, col=hexc(AMBER), glow=1.)) for e in (1, -1)]
    c = Clay(U(-.17, 1.40, -.18), U(.17, 1.56, .16), .0065 * k); c.cone(U(0, 1.425, -.02), U(0, 1.475, -.015), .125 * k, .098 * k, 0); c.d = np.maximum(c.d, np.float32(c.grid()[1] - up(1.505))); M.add(rock(c, 2600, PALE, 8., amp=.010, moss=.5), 'chest', soft=0)      # the collar
    # ---- arms and legs: every plate goes with one bone
    lim = lambda a_, b_: Clay(np.minimum(a_, b_) - .16 * k, np.maximum(a_, b_) + .16 * k, res * .85); S, E, H_ = J['arm'], J['fore'], J['hand']; d, d2 = h.d, h.d2; off_ = lambda c_, q, n: np.float32((np.stack(np.meshgrid(*c_.ax, indexing='ij'), -1) - q) @ n)
    c = lim(S, E); c.cone(S + d * .03 * k, S + d * .215 * k, .070 * z, .060 * z, 0); c.d = np.maximum(c.d, off_(c, S + d * .235 * k, d)); c.cone(S + d * .095 * k, S + d * .10 * k, .074 * z, .070 * z, .01); M.add(rock(c, 2600, PALE, 11., moss=.4), 'armL', soft=0, mirror=True)
    c = lim(E, E); c.ball(E, A(.060, .060, .064) * z, 0); c.cone(E, E + P(.045, -.01, -.070), .034 * z, .012 * z, .03 * k); M.add(rock(c, 1700, WARM, 12., moss=.2), 'foreL', soft=0, mirror=True)
    c = lim(E, H_); c.cone(E + d2 * .045 * k, H_ - d2 * .020 * k, .062 * z, .052 * z, 0); c.cone(H_ - d2 * .050 * k, H_ - d2 * .012 * k, .054 * z, .064 * z, .01); c.d = np.maximum(c.d, np.maximum(off_(c, H_ - d2 * .004 * k, d2), -off_(c, E + d2 * .02 * k, d2))); M.add(rock(c, 3000, PALE, 13., moss=.3), 'foreL', soft=0, mirror=True)
    h.hands('8d887c', glove=True, grow=.0055 * k)
    for q in M.parts[-2:]: q.stuff[:] = BONE; weather(q, '8a8578', .6, 5., 4.)
    T, N, F, O = J['thigh'], J['shin'], J['foot'], J['toe']
    c = lim(T, N); c.cone(T * .88 + N * .12 + P(.012, 0, .004), T * .14 + N * .86 + P(0, 0, .006), .102 * z, .084 * z, 0); c.ball(T * .80 + N * .20 + P(.050, 0, .012), A(.050, .085, .080) * z, .03 * k); c.d = np.maximum(c.d, np.float32(np.maximum(N[1] + .025 * k - c.grid()[1], c.grid()[1] - T[1] + .015 * k))); M.add(rock(c, 3400, PALE, 14., moss=.4), 'thighL', soft=0, mirror=True)
    c = lim(N, N); c.ball(N + P(0, .0, .012), A(.074, .070, .074) * z, 0); c.cone(N + P(0, .0, .06), N + P(0, .012, .125), .030 * z, .010 * z, .03 * k); c.cone(N + P(.05, 0, 0), N + P(.105, .008, -.01), .036 * z, .014 * z, .02 * k); M.add(rock(c, 2000, WARM, 15., moss=.35), 'shinL', soft=0, mirror=True)
    c = lim(N, F); c.path([N + P(0, -.05, .004), N * .62 + F * .38 + P(.002, 0, -.010), F + P(0, .030, .0)], [.074 * z, .078 * z, .062 * z], .02 * k); c.cone(F + P(0, .055, 0), F + P(0, .020, 0), .062 * z, .076 * z, .012 * k); c.d = np.maximum(c.d, np.float32(np.maximum(F[1] + .004 * k - c.grid()[1], c.grid()[1] - N[1] + .035 * k))); M.add(rock(c, 3400, PALE, 16., moss=.75), 'shinL', soft=0, mirror=True)
    c = Clay((F[0] - .14 * k, -.02, -.16 * k), (F[0] + .14 * k, .22 * k, .28 * k), res * .8); c.block((F[0] + .004 * k, .048 * k, .045 * k), (.068 * k, .050 * k, .125 * k), .035 * k, 0); c.ball((F[0] + .006 * k, .040 * k, .150 * k), (.070 * k, .046 * k, .075 * k), .03 * k); c.cone(F + P(0, -.01, 0), F + P(.002, -.04, .10), .058 * z, .040 * z, .03 * k); c.d = np.maximum(c.d, np.float32(.004 - c.grid()[1])); [c.block((F[0], .10 * k, q * k), (.12 * k, .09 * k, .0035 * k), .001, .002, '-', rot((1, 0, 0), -.35)) for q in (.055, .095)]; p = rock(c, 3400, PALE, 17., moss=.95); p.v[:, 1] = np.maximum(p.v[:, 1], .003); M.add(p, w=None, bind=['footL', 'toeL'], eps=.02, mirror=True)
    # ---- the towers on his shoulders; the right one is a ruin
    def tower(e, ruin):
        o = A(e * .315 * k, up(1.455), -.030 * k); r = .142 * k; c = Clay(o - P(.23, .17, .23), o + P(.23, .27, .23), res); c.cone(o + P(0, -.030, 0), o + P(0, .13, 0), r * .97, r * .94, 0); y = c.grid()[1]; x, zz = c.grid()[0] - o[0], c.grid()[2] - o[2]; c.d = np.maximum(c.d, np.float32(y - o[1] - .20 * k)); rr = np.sqrt(x ** 2 + zz ** 2); top = np.maximum(rr - r * 1.20, np.abs(y - o[1] - .160 * k) - .055 * k); c.d = np.minimum(c.d, np.float32(np.maximum(top, -9))); c.d = np.minimum(c.d, np.float32(np.maximum(np.maximum(rr - r * 1.10, np.abs(y - o[1] - .095 * k) - .014 * k), -9)))
        w_ = (np.arctan2(x, zz) / TAU * 7 + .25) % 1; c.d = np.maximum(c.d, np.float32(-np.maximum(np.maximum(rr - r * .92, o[1] + .150 * k - y), -9))); c.d = np.maximum(c.d, np.float32(np.minimum(y - o[1] - .168 * k, (.5 - np.abs(w_ - .5) - .29) * TAU * r / 7)))
        if ruin: n_ = unit(A(-.75, .85, .35)); q = (np.stack(np.broadcast_arrays(x, y - o[1], zz), -1) @ n_); c.d = np.maximum(c.d, np.float32(q - .125 * k - .05 * (noise(np.stack(np.broadcast_arrays(x, y, zz), -1), 5.) - .5)))
        for b in (.15, 2.2, -1.9): D = A(np.sin(b), 0, np.cos(b)); c.block(o + P(0, .020, 0) + D * r * .95, (.012 * k, .048 * k, .05 * k), .003, .002, '-', frame(D))
        p = rock(c, 9500 if not ruin else 8000, PALE, 20. + e, amp=.012, moss=1.0, joint=lambda v: ((np.arctan2(v[:, 0] - o[0], v[:, 2] - o[2]) + PI) * r, v[:, 1] - o[1] + 1., .052 * k, .105 * k)); q = [p]
        for b in (.15, 2.2, -1.9): D = A(np.sin(b), 0, np.cos(b)); q.append(box(o + P(0, .020, 0) + D * r * .80, (.026 * k, .090 * k, .006), frame(D), .001, stuff=GLOW, col=hexc('ff9838'), glow=.75))
        return o, r, join(q)
    pad(sk, M)
    for S_, e in (('L', 1), ('R', -1)): sk.add('thap' + S_, 'clavi' + S_, J['arm'] * A(e, 1, 1), J['arm'] * A(e, 1.1, 1), .1)
    pad(sk, M); TW = {}
    for S_, e in (('L', 1), ('R', -1)): o, r, p = tower(e, e < 0); M.add(p, 'thap' + S_, soft=0); TW[S_] = (o, r, p)
    def lights_on(at, b, hs, sd):
        for i, (q, H) in enumerate(zip(at, hs)): M.add(candle(H, .021, fire='ffb050', glow=1.).map(rot((0, 1, 0), i * 2. + sd), q), b, soft=0)
    oL, oR = TW['L'][0], TW['R'][0]; lights_on([oL + P(np.sin(b) * .070, .148, np.cos(b) * .070) for b in (.3, 1.7, 3.3, 4.9)], 'thapL', (.20, .09, .15, .05), 1.); qR = oR + P(.045, 0, .060); vR = TW['R'][2].v; qR[1] = vR[np.linalg.norm((vR - qR)[:, [0, 2]], axis=1) < .045, 1].max() - .020; lights_on([qR], 'thapR', (.13,), 2.)
    # ---- the arch behind his head, with nine wedge stones, and the bell without a tongue
    AZ = -.235; pts = np.array([(.205, 1.13), (.215, 1.40), (.215, 1.62), (.190, 1.78), (.130, 1.93), (0, 2.06)]); lft = curve([(q[0], q[1], 0) for q in pts], 40); line = np.r_[lft, (lft * [-1, 1, 1])[::-1][1:]]; c = Clay(U(-.34, 1.03, AZ - .12), U(.34, 2.24, AZ + .12), res); L3 = np.stack([line[:, 0] * k, up(line[:, 1]), 0 * line[:, 0] + AZ * k], 1); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L3, axis=0), axis=1))]
    X, Y, Z_ = c.grid(); XY = np.stack(np.meshgrid(c.ax[0], c.ax[1], indexing='ij'), -1).reshape(-1, 2); fine = np.stack([np.interp(np.linspace(0, s_[-1], 700), s_, L3[:, i]) for i in (0, 1)], 1); tr = cKDTree(fine); dd, ii = tr.query(XY); dd = dd.reshape(len(c.ax[0]), -1); c.d = np.float32(np.maximum(dd[..., None] - .052 * k, np.abs(Z_ - AZ * k) - .060 * k)); c.d = np.maximum(c.d, np.float32(up(1.12) + .05 * np.sin(X * 23) - Y)); c.block(U(0, 2.085, AZ), P(.060, .090, .078), .012, .004, '+'); [c.block(U(e * .215, 1.60, AZ), P(.078, .022, .080), .01, .004) for e in (1, -1)]; [c.block(U(e * .195, y_, -.17), P(.040, .034, .085), .01, .01) for e in (1, -1) for y_ in (1.20, 1.40)]
    c.d = np.maximum(c.d, np.float32(-(np.stack(np.broadcast_arrays(X, Y, Z_), -1) - U(-.17, 1.955, AZ)) @ unit(A(1, -.55, .3)) - .035 * k + .06 * (noise(np.stack(np.broadcast_arrays(X, Y, Z_), -1), 4.) - .5) - 9. * (Y < up(1.80)) - 9. * (X > -.06 * k)))      # a bite is out of it
    along_ = lambda v: (np.abs(v[:, 2] - AZ * k) * 0 + .5 * .3, tr.query(v[:, :2])[1] / 699 * s_[-1] + .02, .115 * k, 1e3); p = rock(c, 12000, PALE, 30., amp=.014, moss=1.0, joint=along_); M.add(p, 'chest', soft=0); tops = lambda x_: U(x_, 1.2, AZ) * A(1, 0, 1) + A(0, p.v[(np.abs(p.v[:, 0] - x_ * k) < .030) & (np.abs(p.v[:, 2] - AZ * k) < .05), 1].max() - .055 * (x_ > 0) - .012, 0); lights_on([tops(0) + P(-.022, 0, 0), tops(0) + P(.026, 0, .02), tops(.14), tops(.205)], 'chest', (.16, .08, .11, .07), 4.)
    topb = U(0, 1.985, AZ + .01); cb = sk.chain('chuong', 'chest', [topb, topb + P(0, -.23, 0)], .05, kind='hang', stiff=12., drag=.5, grav=5.); pad(sk, M); bl = lathe([(0, 0), (.030, -.004), (.062, -.030), (.072, -.090), (.088, -.150), (.118, -.200), (.122, -.216), (.108, -.216), (.076, -.150), (0, -.06)], 22, stuff=BONE, col=hexc('8e8a80')); bl.v[:, :] *= k * .92; weather(bl, '8b867c', .7, 40., 4., .06, .8, MOSS); M.add(join([bl.map(None, topb + P(0, -.018, 0)), tube([topb + P(0, .03, 0), topb + P(0, -.03, 0)], .014 * k, 8, stuff=METAL, slot=3)]), cb[0], soft=0)
    # ---- the portcullis, in its groove behind the arch
    sk.add('cong', 'chest', U(0, 1.45, AZ - .085), U(0, 1.0, AZ - .085), .1); pad(sk, M); iron = dict(stuff=METAL, slot=3); gz = AZ - .085; bars = []
    for i, x_ in enumerate(np.linspace(-.185, .185, 5)): hi = 1.80 - .55 * abs(x_); lo = .72 + .02 * (i % 2); bars.append(tube([U(x_, lo, gz), U(x_, hi, gz)], np.array([[.0135, .0135], [.0135, .0135]]) * k, 6, n=5, col=(.75, .70, .66), edge=.3, **iron)); bars.append(lathe([(0, -.075), (.021, -.004), (.0135, .012)], 6, col=(1., .96, .9), edge=.4, **iron).map(None, (0, 0, 0), k).map(None, U(x_, lo, gz)))
    for y_ in np.linspace(.80, 1.66, 7): bars.append(tube([U(-.20, y_, gz + .012), U(.20, y_, gz + .012)], np.array([[.016, .008], [.016, .008]]) * k, 6, n=5, col=(.68, .62, .58), edge=.3, **iron)); bars += [lathe([(0, .012), (.008, .009), (.012, 0)], 7, **iron).map(rot((1, 0, 0), -PI / 2), (0, 0, 0), k).map(None, U(x_, y_, gz - .008)) for x_ in np.linspace(-.185, .185, 5)]
    pc = join(bars); ru = smooth(.45, .70, fbm(pc.v, 4.))[:, None]; pc.col = pc.col * (1 - .75 * ru) + hexc('7a4526') * .75 * ru; M.add(pc, 'cong', soft=0)
    # ---- cloth: the colours of his order, almost gone
    torn = lambda q: .16 * np.interp((q % TAU) / TAU, np.linspace(0, 1, 46), np.random.default_rng(5).random(46)) + .10 * np.interp((q % TAU) / TAU, np.linspace(0, 1, 15), np.random.default_rng(6).random(15))
    for a0, a1, y1, sd in ((-.32, .32, .34, 0), (PI - .55, PI + .55, .30, 1)):
        h.skirt(up(1.00), up(y1), .10 * k, 5, .014 * k, 'ffffff', grow=.052 * k, rows=26, cols=34, slot=2, thick=.012, a0=a0, a1=a1, edgefn=torn); q = M.parts[-1]; q.col = q.col * (.62 + .6 * fbm(q.v, 2.2)[:, None]); lo = smooth(.75 * k, .25 * k, q.v[:, 1])[:, None]; q.col = q.col * (1 - .5 * lo) + hexc('8a7d66') * .5 * lo
    bl_, pb, nb = h.band(h.trunk, up(.985), .034 * k, .014 * k, '3f2c20', 'hips', lift=.062 * k); h.buckle(pb[0], nb[0], .030 * k, IRON, 'hips')
    for S_, e, L in (('L', 1, .62), ('R', -1, .48)):
        o = TW[S_][0]; D = A(e * np.sin(.95), 0, np.cos(.95)); sd_ = A(D[2], 0, -D[0]); q0 = o + P(0, .085, 0) + D * .172 * k; ribbon(sk, M, 'co' + S_, 'thap' + S_, [q0 + P(0, -L / 4 * i, 0) + D * .010 * k * min(i, 1) for i in range(5)], .060 * k, .010, side=sd_, slot=2, col=(.95, .9, .86), n=20, cols=9, tatter=.22, wave_=.02, seed=int(9 + e), spring=dict(stiff=7., drag=.6, grav=4.)); q = M.parts[-1]; q.col = q.col * (.65 + .55 * fbm(q.v, 2.6)[:, None]); M.add(tube([q0 + P(0, .004, 0) - sd_ * .072 * k, q0 + P(0, .004, 0) + sd_ * .072 * k], .010 * k, 7, **iron), 'thap' + S_, soft=0); [M.add(tube([q0 + sd_ * j_ * k, o + P(0, .080, 0) + sd_ * j_ * k + D * .09 * k], .009 * k, 6, **iron), 'thap' + S_, soft=0) for j_ in (-.05, .05)]
    HANG = [cb[0], 'coL1', 'coR1']
    for S_, e in (('L', 1), ('R', -1)): o = TW[S_][0]; ring_ = tube(np.stack([np.cos(a) * .030, np.sin(a) * .036 - .03, 0 * a], 1) * k, .007 * k, 6, closed=True, col=(.8, .76, .7), **iron); HANG.append(hung(sk, M, 'xich' + S_, 'thap' + S_, o + P(e * .125, .03, -.105), .20 * k, ring_, 2, lambda a_, b_: links([a_, b_], .046, .0095, col=(.72, .68, .62)), dict(stiff=11., drag=.55, grav=5.))[0])
    # ---- the sword: steel under a crust of plaster that breaks off
    bw = [(-.050, .10), (-.052, .60), (-.046, .98), (0, 1.16), (.046, .98), (.052, .60), (.050, .10)]; o_ = np.array(bw); o_ = np.stack([np.interp(np.linspace(0, 6, 60), np.arange(7), o_[:, i]) for i in (0, 1)], 1); st = slab(o_ * k, .030 * k, .010 * k, stuff=METAL, slot=3, col=(.92, .93, .92)); c = Clay(P(-.10, .04, -.05), P(.10, 1.12, .05), .0048 * k); x, y, zz = c.grid(); half = np.interp(c.ax[1] / k, [.0, .10, .60, .98, 1.16], [.058, .066, .066, .056, .0])[None, :, None] * k; c.d = np.float32(np.maximum(np.abs(x) + np.abs(zz) * 1.1 - half, np.abs(zz) - .026 * k)); gr = np.stack(np.broadcast_arrays(x, y, zz), -1); keep = noise(gr, 2.6) * .7 + noise(gr + 5, 6.) * .3 - .36 - .30 * smooth(.35 * k, 1.05 * k, y) + .10 * (x < 0); c.d = np.maximum(c.d, np.float32(-keep * .25)); crust = lump(rock(c, 7000, '8b8574', 50., amp=.010, moss=.25), 80)
    sw = [st, crust, tube(np.array([[-.21, .078, 0], [-.10, .062, 0], [0, .058, 0], [.10, .062, 0], [.21, .078, 0]]) * k, np.array([[.026, .030], [.022, .026], [.028, .034], [.022, .026], [.026, .030]]) * k, 8, n=17, stuff=BONE, col=hexc('8f8a7d')), tube(np.array([[0, -.20, 0], [0, .05, 0]]) * k, .019 * k, 9, n=8, stuff=LEATHER, col=hexc('4a2f22'))] + [tube(np.stack([np.cos(a[::2]) * .0205, 0 * a[::2] + y_, np.sin(a[::2]) * .0205], 1) * k, .0052 * k, 5, closed=True, stuff=LEATHER, col=hexc('2f1e16')) for y_ in np.linspace(-.17, .03, 9)] + [lathe([(0, -.270), (.026, -.262), (.040, -.235), (.034, -.208), (.018, -.198)], 12, stuff=BONE, col=hexc('9a9486')).map(None, (0, 0, 0), k), slab([(-.030, 0), (0, .045), (.030, 0), (0, -.045)], .080, .006, stuff=GLOW, col=hexc(AMBER), glow=.5).map(None, (0, 0, 0), k * .8).map(None, P(0, .060, 0))]; weather(sw[2], '928d80', .6, 51., 4.); pad(sk, M); h.held(join(sw), 'R')
    # ---- the mason's shield: a piece of the fallen wall in a frame of dressed stone, with the key of the gate walled in
    W2 = .30; c = Clay(P(-.40, -.70, -.16), P(.40, .72, .14), res * .92); x, y, zz = c.grid(); bow_ = -.55 * x ** 2 / k; half = np.interp(c.ax[1] / k, [-.60, -.42, .3, .60], [.20, .285, .30, .285])[None, :, None] * k; q = np.maximum(np.abs(x) - half, np.maximum(-HS * k - y, y - HS * k - .03 * np.sin(x * 9))); c.d = np.float32(np.maximum(q, np.abs(zz - bow_) - .034 * k)); fr_ = np.maximum(np.maximum(q, -(q + .046 * k)), np.abs(zz - bow_ - .012 * k) - .040 * k); c.d = np.minimum(c.d, np.float32(fr_)); bite = np.stack(np.broadcast_arrays(x - .27 * k, y - .56 * k, zz * .3), -1); c.d = np.maximum(c.d, np.float32(-(np.linalg.norm(bite * [1, .8, 1], axis=-1) - .13 * k - .06 * (noise(bite, 6.) - .5))))
    c.ball(P(0, .10, .036), P(.105, .125, .028), .02 * k); inner = lambda v: smooth(.040 * k, .052 * k, np.minimum(np.interp(v[:, 1] / k, [-.60, -.42, .3, .60], [.20, .285, .30, .285]) * k - np.abs(v[:, 0]), HS * k - np.abs(v[:, 1])))
    ro = lambda v: np.linalg.norm((v - P(0, .10, 0)) / P(.100, .120, 1) * [1, 1, 0], axis=1); br = lambda v: blocks(v[:, 0] + 3., v[:, 1] + 3., .058 * k, .125 * k, 2.); c.bend(lambda v: inner(v) * (ro(v) > 1.03) * (br(v)[0] * .020 + (br(v)[1] - .5) * .026), .05); p = rock(c, 17000, '7f7b70', 60., amp=.011, moss=.5); i_ = (inner(p.v) * (ro(p.v) > 1.03))[:, None]; j, hh = br(p.v); brick = np.array([hexc('9a4f35'), hexc('a8603f'), hexc('83402e'), hexc('b0795a')])[(hh * 3.99).astype(int)] * (.72 + .5 * fbm(p.v, 5.)[:, None]); brick = brick * (1 - j[:, None]) + hexc('b8b09c') * .75 * j[:, None]; pl = smooth(.52, .60, fbm(p.v + 9, 2.3, 3))[:, None]; brick = brick * (1 - pl) + hexc('b3aa96') * (.75 + .3 * fbm(p.v, 8.)[:, None]) * pl; p.col = p.col * (1 - i_) + brick * i_
    key = [tube(np.stack([np.cos(a) * .040, .165 + np.sin(a) * .040, 0 * a + .075], 1) * k, .0105 * k, 7, closed=True, **iron), tube(np.array([[0, .125, .075], [0, .005, .075]]) * k, .0105 * k, 7, **iron), box(P(.026, .018, .075), P(.040, .018, .014), None, .003, **iron), box(P(.022, .048, .075), P(.032, .014, .014), None, .003, **iron)]; key = join(key); key.col *= A(1.35, 1.15, .75)
    back = [tube(np.array([[-.10, LS, -.050], [-.07, LS, -.105], [.07, LS, -.105], [.10, LS, -.050]]) * k, .016 * k, 8, n=14, stuff=LEATHER, col=hexc('3a261b')), box(P(0, LS, -.045), P(.30, .06, .02), None, .004, stuff=WOOD, col=hexc('5b4330')), box(P(0, -.2, -.045), P(.36, .06, .02), None, .004, stuff=WOOD, col=hexc('5b4330'))]; sd = join([p, key] + back); gl = h.grip.copy(); M.add(sd.map(None, gl - P(0, LS, -.105)), 'itemL', soft=0)
    # ---- flowers where the moss is thick
    for q in list(M.parts):
        if (q.stuff == BONE).mean() < .8 or len(q.v) < 700: continue
        w = q.w.argmax(1); nm = sk.names[np.bincount(w).argmax()]; n_ = dict(footL=12, footR=9, thapL=10, thapR=16, chest=8, itemL=4).get(nm, 0); ok = np.nonzero((q.n[:, 1] > .55) & (q.stuff == BONE) & (q.v[:, 1] > .05))[0]
        if n_ and len(ok) > 40: ii = g.choice(ok, n_, replace=False); M.add(flowers(q.v[ii], q.n[ii], int(q.v[0, 0] * 99) % 97, .046), w=np.repeat(q.w[ii], len(flowers(q.v[:1], q.n[:1], 0).v), 0))
    return motion(h, k, sk, M, HANG)


def pose_(x=.0, y=.0, z=.0, hip=(0, -.03, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.05, .07, 0, 0), R=(.06, -.09, 0, 0), at=(-.38, .91, .17), u=(-.26, -.44, .86), fr=(0, .6, .7), lh=(.47, .88, .24), sh=(.72, -.05, 0), gate=0., sink=.03):
    """One pose, lengths in units of the body. at, u: the sword fist and where the blade points; lh, sh: the shield fist, and how the shield is turned (yaw to his left, pitch, roll); gate: how far the portcullis is drawn up; sink: how deep the point may enter the ground."""
    return np.array([x, y, z, *hip, *hr, *head, *L, *R, *at, *u, *fr, *lh, *sh, gate, sink], float)


def motion(h, k, sk, M, HANG):
    m = Mover(h, .06); C = Clips(sk); CORN = [A(x, -HS - LS, z) for x in (-.21, .21) for z in (.05, .16)]; back_ = h.d * A(-1, 1, 1)

    def arms(p, v):
        at, u, fr = v[20:23].copy(), unit(v[23:26]), v[26:29]; low = at[1] + u[1] * LB
        if low < -v[36]: y_ = np.clip((-v[36] - at[1]) / LB, -1, 1); w = unit(A(u[0], 0, u[2])) * np.sqrt(1 - y_ ** 2); u = A(w[0], y_, w[2])      # the point rests on the ground, or a little in it
        m.grip(p, 'R', at, u, fr, elbow=(-.85, -.30, -.55)); q = v[29:32].copy(); G = eul(v[33], v[32], v[34]); q[1] += max(-.02 - min((q + G @ c)[1] for c in CORN), 0); m.grip(p, 'L', q, G @ A(-1, 0, 0), elbow=(.90, -.25, -.55), own=False); p.face('itemL', G)
        for S, e in (('L', 1), ('R', -1)): up_ = smooth(-.35, .85, (p.glob('arm' + S)[0] @ (h.d * A(e, 1, 1)))[1]); p.turn('thap' + S, -.34 * up_, 0, -e * .10 * up_)      # a raised arm pushes its tower back
        p.move('cong', 0, v[35] * k, 0); return p

    def body(v):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', v[12], v[13], v[14], v[15], .24); m.leg(p, 'R', v[16], v[17], v[18], v[19], .32); return p

    def show(v): p = body(v); arms(p, v); m.skirts(p); return upright(p, HANG)

    def play_(name, secs, keys, marks=None):
        T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; C.bake(name, lambda t: show(kf(t, T, K)), secs, False, marks=marks)
    N = pose_()

    def idle(t): b = wave(t); s_ = wave(t, 1, .2); return show(pose_(x=.030 * b, y=.045 * s_, z=.008 * s_, hip=(.008 * s_, -.03 - .004 * b, 0), head=(-.02 * b, .20 * wave(t, 1, .35), 0), at=(-.38, .91 + .008 * b, .17), u=(-.26, -.44 - .02 * b, .86), lh=(.47, .88 + .002 * b, .24), gate=.012 * max(b, 0)))
    C.bake('idle', idle, 4.6)

    def goer(t, mode):
        a = -np.cos(TAU * t); b = wave(t, 2, .05)
        if mode == 'walk': return pose_(at=(-.40, .93 + .016 * b, .20 + .05 * a), u=(-.16, -.46, .88), lh=(.47, 1.02 + .014 * b, .16 - .04 * a), sh=(.95, -.04, .03 * a), gate=.02 + .02 * b)
        return pose_(at=(-.42, 1.00 + .03 * b, .22 + .04 * a), u=(-.22, -.10, .97), lh=(.42, 1.20 + .02 * b, .47), sh=(.40, -.10, .05 * a), gate=.05 + .04 * b)

    def go(mode, **o): return lambda t: upright(m.go(t, arms=lambda p, t, r: arms(p, goer(t, mode)), **o), HANG)
    wv, wn, wd = 1.4, 39, 25; C.bake('walk', go('walk', stride=wv * wd / 30 / k, duty=wd / wn, lift=.085, lean=.05, bob=.022, sway=.036, heel=.40, width=.02), wn / 30)
    rv, rn, rd = 4.2, 28, 11; C.bake('run', go('run', stride=rv * rd / 30 / k, duty=rd / rn, lift=.17, lean=.26, bob=.036, sway=.016, twist=.10, run=1., heel=.78, width=.02), rn / 30); sk.meta['speed'] = dict(walk=wv, run=rv)
    # ---- spell 1, Cong Thanh Do: one cut from the sky to the ground, and then the gate on his back comes down, and with it the one in front of him
    WL, WR = (.07, .20, 0, 0), (.09, -.20, 0, 0)
    play_('attack1', 2.4, [(0, N),
        (.34, pose_(.12, -.30, -.04, (-.03, -.10, -.03), (0, -.15, 0), (0, .22, 0), WL, (.09, -.16, 0, .1), at=(-.46, 1.00, .10), u=(-.35, -.30, .88), lh=(.47, .98, .32), sh=(.60, 0, 0), gate=.08)),
        (.62, pose_(-.08, -.34, -.05, (-.03, -.05, -.05), (0, -.18, 0), (-.10, .28, 0), WL, WR, at=(-.42, 1.52, .22), u=(-.20, .85, .35), fr=(0, -.35, 1), lh=(.48, .96, .24), sh=(.75, 0, 0), gate=.34)),
        (.84, pose_(-.26, -.26, -.03, (-.02, .0, -.06), (0, -.12, 0), (-.10, .22, 0), WL, WR, at=(-.30, 1.86, .24), u=(-.06, .80, -.60), fr=(0, .60, .80), lh=(.50, .98, .20), sh=(.85, .0, 0), gate=.55)),      # sword and gate stand at their highest
        (.94, pose_(-.02, -.10, 0, (0, -.06, .02), (0, -.05, 0), (-.05, .08, 0), WL, WR, at=(-.23, 1.62, .54), u=(-.02, .72, .70), fr=(0, -.5, .86), lh=(.50, .98, .20), sh=(.85, 0, 0), gate=.58)),
        (1.05, pose_(.36, .12, .02, (.02, -.16, .10), (.06, .06, 0), (-.22, -.05, 0), WL, (.09, -.20, 0, .35), at=(-.05, .92, .60), u=(.02, -.81, .59), fr=(0, .67, .74), lh=(.52, 1.00, .22), sh=(.85, 0, 0), gate=.60, sink=.07)),
        (1.16, pose_(.40, .12, .02, (.02, -.18, .10), (.06, .06, 0), (-.26, -.05, 0), WL, (.09, -.20, 0, .35), at=(-.05, .88, .58), u=(.02, -.81, .59), fr=(0, .67, .74), lh=(.52, 1.06, .26), sh=(.80, 0, 0), gate=.61, sink=.08)),
        (1.32, pose_(.02, .04, .03, (.02, -.08, .06), (0, .02, 0), (-.18, .0, 0), WL, (.09, -.20, 0, .2), at=(-.10, 1.02, .56), u=(.02, -.90, .44), fr=(0, .44, .90), lh=(.46, 1.30, .42), sh=(.40, -.10, 0), gate=.64, sink=.10)),      # left standing in the ground, the sword holds him while the shield goes up
        (1.47, pose_(.34, -.06, 0, (0, -.21, .08), (.06, 0, 0), (-.15, 0, 0), WL, (.09, -.20, 0, .35), at=(-.10, .94, .54), u=(.02, -.90, .44), fr=(0, .44, .90), lh=(.46, .84, .46), sh=(.35, .04, 0), gate=0., sink=.13)),
        (1.60, pose_(.36, -.06, 0, (0, -.22, .08), (.06, 0, 0), (-.12, 0, 0), WL, (.09, -.20, 0, .35), at=(-.10, .93, .54), u=(.02, -.90, .44), fr=(0, .44, .90), lh=(.46, .84, .46), sh=(.35, .04, 0), gate=.03, sink=.13)),
        (2.00, pose_(.10, -.04, 0, (0, -.09, .03), (0, 0, 0), (-.05, 0, 0), (.06, .12, 0, 0), (.07, -.14, 0, .1), at=(-.28, 1.00, .38), u=(-.10, -.72, .66), lh=(.47, .90, .34), sh=(.55, 0, 0))), (2.4, N)], dict(strike=1.05, strike2=1.47))
    # ---- spell 2, Da Tang Quan: the shield is rammed into the ground, a foot answers it, and then both arms fall to both sides
    W2, W3 = (.10, .14, 0, 0), (.12, -.14, 0, 0)
    play_('attack2', 2.4, [(0, N),
        (.36, pose_(.24, .22, .03, (.03, -.14, .0), (.04, .08, 0), (-.08, -.15, 0), W2, W3, at=(-.42, .98, .14), u=(-.42, -.30, .86), lh=(.42, .92, .46), sh=(.30, .10, 0), gate=.03)),
        (.82, pose_(-.28, .10, .02, (.01, .0, -.05), (0, .05, 0), (-.05, -.05, 0), W2, W3, at=(-.52, 1.12, .12), u=(-.62, -.10, .78), lh=(.17, 1.64, .46), sh=(-.02, -.24, 0), gate=.10)),      # the wall goes up over his head
        (.93, pose_(-.22, .06, 0, (.0, .0, -.02), (0, .02, 0), (-.05, -.02, 0), W2, W3, at=(-.52, 1.12, .12), u=(-.62, -.10, .78), lh=(.15, 1.60, .52), sh=(-.02, -.18, 0), gate=.12)),
        (1.05, pose_(.40, -.04, 0, (.0, -.20, .09), (.06, 0, 0), (-.25, .0, 0), W2, W3, at=(-.52, .98, .20), u=(-.62, -.25, .74), lh=(.10, .82, .62), sh=(-.02, .05, 0), gate=.0)),
        (1.15, pose_(.22, -.16, -.06, (.045, -.12, .05), (0, -.06, 0), (-.20, .10, 0), W2, (.12, -.02, .17, .1), at=(-.54, 1.10, .20), u=(-.62, .10, .78), lh=(.10, .84, .60), sh=(-.02, .03, 0), gate=.05)),      # leans on it, the right foot comes up
        (1.27, pose_(.32, -.10, .03, (-.02, -.18, .06), (.05, -.04, 0), (-.25, .06, 0), W2, (.12, .02, 0, 0), at=(-.54, 1.00, .22), u=(-.62, -.10, .78), lh=(.10, .82, .60), sh=(-.02, .04, 0), gate=.0)),
        (1.39, pose_(-.14, 0, 0, (0, -.04, .02), (0, 0, 0), (-.10, 0, 0), W2, (.12, .02, 0, 0), at=(-.52, 1.52, .30), u=(-.45, .85, .30), fr=(0, -.3, 1), lh=(.40, 1.34, .46), sh=(.35, -.12, -.10), gate=.12)),
        (1.51, pose_(.38, 0, 0, (0, -.22, .07), (.05, 0, 0), (-.25, 0, 0), W2, (.12, .02, 0, 0), at=(-.52, .84, .34), u=(-.66, -.62, .42), fr=(-.5, .7, .4), lh=(.54, .84, .34), sh=(.80, .04, -.03), gate=.0, sink=.06)),
        (1.64, pose_(.40, 0, 0, (0, -.23, .07), (.05, 0, 0), (-.22, 0, 0), W2, (.12, .02, 0, 0), at=(-.52, .82, .34), u=(-.66, -.62, .42), fr=(-.5, .7, .4), lh=(.54, .84, .34), sh=(.80, .04, -.03), gate=.02, sink=.07)),
        (2.02, pose_(.10, 0, 0, (0, -.10, .02), (0, 0, 0), (-.05, 0, 0), (.07, .10, 0, 0), (.08, -.05, .035, .1), at=(-.44, .94, .26), u=(-.40, -.66, .62), lh=(.46, .90, .30), sh=(.58, 0, 0))), (2.4, N)], dict(strike=1.05, strike2=1.27, strike3=1.51))
    roar = lambda y, gt: pose_(-.32, y, 0, (0, -.02, .0), (0, 0, 0), (-.34, y * 1.4, 0), (.09, .10, 0, 0), (.11, -.12, 0, 0), at=(-.42, 1.66, .34), u=(-.30, .92, .10), fr=(0, -.2, 1), lh=(.56, 1.12, .24), sh=(.75, -.10, 0), gate=gt)
    play_('howl', 2.6, [(0, N), (.42, pose_(.30, 0, 0, (0, -.16, .02), head=(.20, 0, 0), at=(-.38, .96, .26), lh=(.38, .92, .34), sh=(.25, .05, 0))), (.90, roar(.16, .42)), (1.12, roar(-.02, .30)), (1.34, roar(-.18, .44)), (1.56, roar(.0, .32)), (1.76, roar(.12, .42)), (2.02, pose_(.18, 0, 0, (0, -.12, .02), at=(-.42, .98, .28), u=(-.30, -.45, .80), lh=(.44, .88, .32), sh=(.45, .0, 0), gate=0.)), (2.6, N)])
    play_('hit', .6, [(0, N), (.14, pose_(-.16, .24, .06, (0, -.04, -.05), (-.04, .08, 0), (.20, -.22, .08), (.05, .07, 0, 0), (.07, -.16, 0, .2), at=(-.42, .98, .10), u=(-.30, -.45, .80), lh=(.42, .94, .20), sh=(.60, -.10, .06), gate=.08)), (.6, N)])

    # ---- he goes down on one knee behind his sword, as the statues of the road kneel, and does not get up
    KN = pose_(.30, 0, 0, (.01, -.445, .02), (.05, 0, 0), (.42, .10, .05), (.05, .28, 0, 0), (.05, -.38, 0, 1.25), at=(-.09, .80, .44), u=(.02, -.98, .16), fr=(0, .16, .98), lh=(.52, .84, .10), sh=(1.15, .03, .02), gate=0., sink=.32)
    MID = pose_(.12, -.10, -.04, (-.02, -.16, -.04), (0, -.04, 0), (.15, .15, .1), (.05, .20, .03, 0), (.06, -.28, .02, .45), at=(-.22, 1.04, .38), u=(-.02, -.86, .50), fr=(0, .5, .86), lh=(.50, .94, .22), sh=(.85, 0, .05), gate=.16, sink=.08)
    LOW = KN.copy(); LOW[0] += .10; LOW[4] -= .012; LOW[9] += .10
    play_('die', 2.4, [(0, N), (.22, pose_(-.18, .20, .06, (0, -.05, -.06), (-.04, .08, 0), (.10, -.2, .08), (.05, .07, 0, 0), (.06, -.18, .02, .25), at=(-.42, 1.00, .14), u=(-.24, -.50, .80), lh=(.44, .96, .22), sh=(.60, -.08, .05), gate=.12)), (.75, MID), (1.20, KN), (1.32, LOW), (1.60, KN), (1.95, LOW), (2.4, LOW)])
    lights = [dict(bone='chest', off=[.070 * k, .10 * k, .30 * k], col='ffa040', range=3.6, power=.9)]
    return finish('trum_03', sk, M, C, ('77756e', '64282a', '85817b', '64282a', 'ffab4a', 'd2c9b4'), sk.meta['speed'], 4.0, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, feet=['footL', 'footR', 'toeL', 'toeR']))
