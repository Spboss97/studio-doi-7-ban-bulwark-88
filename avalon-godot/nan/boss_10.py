"""Boss 10, the Nameless King: black armour with nothing inside but the dark, a crown of ten points for the ten bells, and behind his head the ring of the sun he put out.
He took the names of his people one by one; the last one he lost was his own, and with it his face."""
from bosses import *
from beasts import _orb
from human import Human
from moves import Mover

NIGHT = '1c1b24'; COAL_ = '1f1e27'; GOLD_ = hexc('d2a044'); BLOOD_ = '6a0f1a'; EMBER = 'ff5a26'; PALE_ = 'ffd9a0'
LB = 1.34      # the blade from the fist to its point, in units of a man of 1.78 m
MET = dict(stuff=METAL)


def steel(c, tris, col=NIGHT, seed=0., amp=.0035, lines=None):
    """Clay turned to blackened steel: hammered a little, edges rubbed bright, soot in the hollows. lines(p): 1 on engraved lines."""
    c.bend(lambda p: (fbm(p + seed, 5., 2) - .5) * amp * 2 - (lines(p) * .010 if lines else 0), .04); p = c.part(tris, **MET); d = np.clip(c.d, -.12, .12); o = c.like(); o.d = ndimage.gaussian_filter(d, 3.) - d; bow = o.at(p.v) / c.res
    q = hexc(col) * (.75 + .5 * fbm(p.v + seed, 3.2, 3))[:, None]; e = smooth(.10, .55, bow)[:, None]; q = q * (1 - e) + hexc('55526a') * e; q = q * (1 - .55 * smooth(-.08, -.45, bow))[:, None]
    if lines: l = np.clip(lines(p.v), 0, 1)[:, None]; q = q * (1 - l) + GOLD_ * .9 * l
    p.col = np.clip(q, 0, 1); p.edge[:] = e[:, 0] * .5; return p


def gild(pts, r, n=30, closed=False, sides=7, ref=None, col=None): return tube(curve(pts, n) if not closed else np.asarray(pts, float), r, sides, ref=ref, closed=closed, stuff=METAL, col=GOLD_ if col is None else col, edge=.4)


def thorn(a, b, c_, r, n=9, sides=8, col=None, flat=.75):
    """A long bent spike from a over b to c_."""
    t = np.linspace(0, 1, n); return tube(curve([a, b, c_], n), np.stack([r * (1 - t) ** .8 + .0015, r * flat * (1 - t) ** .8 + .0012], 1), sides, stuff=METAL, col=hexc(COAL_) * 1.5 if col is None else col, edge=.5)


@boss
def trum_10():
    h = Human(3.55, wide=1.24, limb=1.18, headk=1.16, leg=1.04, seed=101, arm=1.06); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; P = lambda x, y, z: A(x, y, z) * k; U = lambda x, y, z: A(x * k, up(y), z * k); z = k * h.limb; res = .0066 * k
    # ---- under the plates: a mail of night
    h.trousers(col='1c1b22', low=.12, amp=.5, grow=-.004 * k); h.shirt(.008 * k, .96, .004, .92, col='1c1b22', amp=.5, tris=4500); hush(sk, M.parts[0], [], 4)
    M.parts[-1].w = sk.weigh(M.parts[-1], ['hips', 'spine', 'chest', 'claviL', 'claviR', 'armL', 'armR', 'foreL', 'foreR', 'neck'], .02, soft=26)      # the armpits give way slowly when he swings
    for q in M.parts: q.col *= (.8 + .6 * (np.sin(q.v[:, 1] * 150) * np.sin((q.v[:, 0] + q.v[:, 2]) * 130) > 0))[:, None]
    # ---- breastplate: ribs of steel that run to a black sun over the heart
    SUN = U(0, 1.335, .150); c = h.trunk.like(); c.d -= .030 * k; c.ball(U(0, 1.30, .080), A(.165, .150, .085) * k, .06 * k); c.ball(U(0, 1.30, -.070), A(.155, .150, .075) * k, .06 * k); x, y, zz = c.grid(); c.d = np.maximum(c.d, np.float32(up(1.120) - .035 * k * np.exp(-(x / (.07 * k)) ** 2) - y)); c.d = np.maximum(c.d, np.float32(-(np.sqrt((np.abs(x) - .250 * k) ** 2 + (y - up(1.36)) ** 2 * .55) - .080 * k))); c.d = np.maximum(c.d, np.float32(y - up(1.470)))
    c.path([U(0, 1.45, .135), U(0, 1.30, .188), U(0, 1.10, .150)], [.012 * k, .020 * k, .012 * k], .03 * k); ch_ = c

    def rays_(p):      # ten engraved rays round the sun on his breast
        d = p - SUN; r = np.linalg.norm(d[:, :2], axis=1); a = np.arctan2(d[:, 0], d[:, 1]) / TAU * 10; f = np.abs(a - np.round(a)) * r * TAU / 10; return (smooth(.0075 * k, .0040 * k, f * 1.) * smooth(.050 * k, .060 * k, r) * smooth(.150 * k, .120 * k, r) + smooth(.004 * k, .002 * k, np.abs(r - .062 * k))) * (p[:, 2] > .02)
    M.add(steel(c, 11500, NIGHT, 1., lines=rays_), 'chest', soft=0)
    a = np.arange(28) / 28 * TAU; disc = [_orb(SUN + P(0, 0, .030), .044 * k, 18, (1, 1, .35), stuff=CLOTH, col=hexc('050408')), tube(np.stack([np.cos(a) * .047, np.sin(a) * .047, 0 * a + .032], 1) * k + SUN, .0055 * k, 6, closed=True, stuff=GLOW, col=hexc(EMBER), glow=1.), tube(np.stack([np.cos(a) * .056, np.sin(a) * .056, 0 * a + .026], 1) * k + SUN, .0060 * k, 6, closed=True, stuff=METAL, col=GOLD_, edge=.4)]; M.add(join(disc), 'chest', soft=0)
    for e in (1, -1): q = c.onto(np.array([U(e * x_, y_, z_) for x_, y_, z_ in ((.006, 1.093, .16), (.09, 1.128, .14), (.165, 1.150, .05), (.17, 1.15, -.04))]), .002); M.add(gild(q, .0085 * k, 26), 'chest', soft=0)      # its lower hem
    # ---- the plates of the belly and hips, each a little wider
    for i, (y0, y1, gr, b) in enumerate(((1.060, 1.140, .014, 'spine'), (1.000, 1.075, .018, 'spine'), (.930, 1.015, .028, 'hips'), (.865, .950, .044, 'hips'))):
        c = h.trunk.like(); c.d -= gr * k; y = c.grid()[1]; c.d = np.maximum(c.d, np.float32(np.maximum(up(y0) - y, y - up(y1)))); c.d = np.maximum(c.d, -(c.d + 9)); M.add(steel(c, 2600, NIGHT, 4. + i), b, soft=0); h.band(h.trunk, up(y0 + .006), .012 * k, .006 * k, GOLD_, b, lift=(gr + .001) * k, stuff=METAL)
    # ---- gorget, and the fur of the coronation cloak
    c = Clay(U(-.17, 1.40, -.18), U(.17, 1.58, .16), .006 * k); c.cone(U(0, 1.425, -.02), U(0, 1.500, -.012), .125 * k, .092 * k, 0); c.d = np.maximum(c.d, np.float32(c.grid()[1] - up(1.520) - .10 * np.maximum(-c.grid()[2], 0))); M.add(steel(c, 2600, NIGHT, 8.), 'chest', soft=0); t = np.arange(30) / 30 * TAU; M.add(gild(np.stack([np.sin(t) * .099 * k, up(1.520) + .10 * np.maximum(-np.cos(t) * .099, 0) * k, np.cos(t) * .099 * k - .012 * k], 1), .0065 * k, closed=True), 'chest', soft=0)
    # ---- the head: a helm open on nothing. Two slits of light are all that is left of a face
    he = Clay((-.17, -.12, -.19), (.17, .30, .20), .0046); he.cone((0, .010, .000), (0, .165, -.004), .098, .104, 0, flat=(.96, 1, 1.12)); he.ball((0, .170, -.004), (.103, .078, .116), .02); he.d = np.maximum(he.d, np.float32(-.070 - he.grid()[1])); he.path([(0, .245, .080), (0, .262, 0), (0, .225, -.09), (0, .10, -.128)], [.010, .014, .012, .008], .015)
    X, Y, Z_ = he.grid(); half = np.interp(he.ax[1], [-.12, -.05, .06, .135, .175, .185], [.022, .040, .062, .072, .045, 0.])[None, :, None]; he.d = np.maximum(he.d, np.float32(-np.maximum(np.abs(X) - half, .015 - Z_))); he.ball((0, .060, .055), (.078, .125, .080), .004, '-'); [he.cone((e * .070, -.060, .075), (e * .052, -.110, .100), .022, .008, .02) for e in (1, -1)]
    h.onhead(steel(he, 6500, NIGHT, 2., amp=.002)); h.onhead(_orb((0, .070, .000), .088, 20, (.92, 1.30, .92), stuff=CLOTH, col=hexc('030206')))
    for e in (1, -1): h.onhead(gild([(e * .024, -.072, .118), (e * .044, -.045, .112), (e * .066, .06, .100), (e * .074, .135, .093), (e * .046, .176, .102), (0, .190, .112)], .0048, 26)); h.onhead(tube(curve([(e * .017, .098, .080), (e * .034, .106, .078), (e * .050, .116, .068)], 7), np.array([[.0015, .0015], [.0070, .0045], [.0015, .0015]]), 7, stuff=GLOW, col=hexc(PALE_), glow=1.))
    # ---- the crown: ten points for ten bells. It has its own bone, he can lift it before the sun
    H0 = J['head']; hk = h.hk; sk.add('vuong_mien', 'head', H0 + A(0, .190, -.004) * hk, H0 + A(0, .32, -.004) * hk, .05); pad(sk, M); cr = []; band_ = lambda y_, r_, w, th, col, st=METAL, gl=0.: tube(np.stack([np.sin(t) * r_, 0 * t + y_, np.cos(t) * r_ * 1.10 - .004], 1), np.tile([th, w], (30, 1)), 8, ref=np.stack([np.sin(t), 0 * t, np.cos(t)], 1), closed=True, stuff=st, col=col, glow=gl, edge=.4)
    cr += [band_(.196, .116, .021, .007, GOLD_), band_(.177, .118, .005, .010, GOLD_ * 1.1), band_(.216, .119, .005, .010, GOLD_ * 1.1)]
    for i in range(10):
        b = i / 10 * TAU; D = A(np.sin(b), 0, np.cos(b) * 1.10); tall = .205 if i % 2 == 0 else .135; o = A(0, 0, -.004); cr.append(thorn(D * .117 + A(0, .205, 0) + o, D * .158 + A(0, .205 + tall * .50, 0) + o, D * .150 + A(0, .205 + tall, 0) + o, .021, 11, 8, GOLD_ * (.95 if i % 2 == 0 else .8), .5)); cr.append(_orb(D * .124 + A(0, .196, 0) + o, .0085 if i % 2 else .0125, 10, (1, 1.2, 1), stuff=GLOW, col=hexc('ff2a18'), glow=.85))
    M.add(join(cr).map(None, H0, hk), 'vuong_mien', soft=0)
    # ---- the ring of the dead sun behind his head
    HC = U(0, 1.690, -.215); sk.add('quang', 'chest', HC, HC + P(0, .1, 0), .1); pad(sk, M); a = np.arange(60) / 60 * TAU; ringo = lambda r_, th, st, col, gl=0., zz_=0.: tube(np.stack([np.cos(a) * r_, np.sin(a) * r_, 0 * a + zz_], 1) * k, th * k, 7, closed=True, stuff=st, col=col, glow=gl, edge=.4); q = [ringo(.300, .0120, METAL, hexc(COAL_) * 1.6), ringo(.283, .0065, GLOW, hexc(EMBER), 1.), ringo(.262, .0060, METAL, GOLD_)]
    for i in range(20):
        b = i / 20 * TAU; D = A(np.sin(b), np.cos(b), 0); L_ = (.125 if i % 4 == 0 else .085) if i % 2 == 0 else .045; q.append(thorn(D * .300 * k, D * (.300 + L_ * .5) * k + P(0, 0, -.006), D * (.300 + L_) * k, .0150 * k if i % 2 == 0 else .009 * k, 6, 6, GOLD_ * .9 if i % 2 == 0 else None, .5))
    M.add(join(q).map(None, HC), 'quang', soft=0); M.add(join([tube([U(e * .055, 1.44, -.13), U(e * .10, 1.50, -.20), HC + P(e * .19, -.19, .0)], .010 * k, 7, n=9, stuff=METAL, col=hexc(COAL_) * 1.6) for e in (1, -1)]), 'chest', soft=0)
    # ---- arms and legs
    lim = lambda a_, b_: Clay(np.minimum(a_, b_) - .16 * k, np.maximum(a_, b_) + .16 * k, res * .85); S, E, H_ = J['arm'], J['fore'], J['hand']; d, d2 = h.d, h.d2; off_ = lambda c_, q, n: np.float32((np.stack(np.meshgrid(*c_.ax, indexing='ij'), -1) - q) @ n)
    hoop = lambda q, n, r_, th=.0065: gild(np.array([q + frame(n) @ A(np.cos(b) * r_, np.sin(b) * r_, 0) for b in np.arange(22) / 22 * TAU]), th * k, closed=True)
    c = lim(S, E); c.cone(S + d * .03 * k, S + d * .225 * k, .066 * z, .056 * z, 0); c.d = np.maximum(c.d, off_(c, S + d * .235 * k, d)); M.add(steel(c, 2200, NIGHT, 11.), 'armL', soft=0, mirror=True); M.add(hoop(S + d * .222 * k, d, .0585 * z), 'armL', soft=0, mirror=True)
    c = lim(E, E); c.ball(E, A(.057, .057, .061) * z, 0); c.cone(E + P(0, 0, -.02), E + P(.020, .015, -.115), .036 * z, .004 * z, .02 * k); M.add(steel(c, 1600, NIGHT, 12.), 'foreL', soft=0, mirror=True)
    c = lim(E, H_); c.cone(E + d2 * .045 * k, H_ - d2 * .030 * k, .060 * z, .047 * z, 0); c.cone(H_ - d2 * .075 * k, H_ - d2 * .012 * k, .049 * z, .066 * z, .01); c.d = np.maximum(c.d, np.maximum(off_(c, H_ - d2 * .006 * k, d2), -off_(c, E + d2 * .02 * k, d2))); M.add(steel(c, 2800, NIGHT, 13.), 'foreL', soft=0, mirror=True); M.add(hoop(H_ - d2 * .010 * k, d2, .066 * z), 'foreL', soft=0, mirror=True); M.add(hoop(E + d2 * .050 * k, d2, .061 * z), 'foreL', soft=0, mirror=True)
    out_ = unit(A(.766, .643, -.35)); M.add(join([thorn(E + d2 * (.09 + .055 * i) * k + out_ * .045 * z, E + d2 * (.07 + .055 * i) * k + out_ * (.085 - .008 * i) * z, E + d2 * (.035 + .055 * i) * k + out_ * (.135 - .018 * i) * z, .014 * k, 7, 6) for i in range(3)]), 'foreL', soft=0, mirror=True)
    h.hands('2a2931', glove=True, grow=.0050 * k)
    for q in M.parts[-2:]: q.stuff[:] = METAL; q.col = hexc(NIGHT) * (.75 + .5 * fbm(q.v, 6.)[:, None])
    T, N, F, O = J['thigh'], J['shin'], J['foot'], J['toe']
    c = lim(T, N); c.cone(T * .86 + N * .14 + P(.010, 0, .004), T * .14 + N * .86 + P(0, 0, .006), .096 * z, .074 * z, 0); c.ball(T * .78 + N * .22 + P(.045, 0, .010), A(.048, .090, .078) * z, .03 * k); c.d = np.maximum(c.d, np.float32(np.maximum(N[1] + .030 * k - c.grid()[1], c.grid()[1] - T[1] + .02 * k))); M.add(steel(c, 1900, NIGHT, 14.), 'thighL', soft=0, mirror=True)
    c = lim(N, N); c.ball(N + P(0, 0, .010), A(.066, .066, .068) * z, 0); c.cone(N + P(0, .010, .05), N + P(0, .070, .118), .034 * z, .004 * z, .025 * k); c.cone(N + P(.045, 0, 0), N + P(.105, .020, -.02), .034 * z, .006 * z, .02 * k); M.add(steel(c, 2000, NIGHT, 15.), 'shinL', soft=0, mirror=True)
    c = lim(N, F); c.path([N + P(0, -.05, .004), N * .62 + F * .38 + P(.002, 0, -.010), F + P(0, .030, 0)], [.066 * z, .070 * z, .054 * z], .02 * k); c.path([N + P(0, -.05, .060), N * .5 + F * .5 + P(0, 0, .060), F + P(0, .05, .040)], [.008 * k, .013 * k, .008 * k], .02 * k); c.d = np.maximum(c.d, np.float32(np.maximum(F[1] + .004 * k - c.grid()[1], c.grid()[1] - N[1] + .035 * k))); M.add(steel(c, 3000, NIGHT, 16.), 'shinL', soft=0, mirror=True); M.add(hoop(F + P(0, .018, 0), A(0, 1, 0), .056 * z), 'shinL', soft=0, mirror=True)
    c = Clay((F[0] - .14 * k, -.02, -.17 * k), (F[0] + .14 * k, .22 * k, .34 * k), res * .8); c.block((F[0] + .004 * k, .045 * k, .040 * k), (.056 * k, .046 * k, .115 * k), .035 * k, 0); c.cone((F[0] + .005 * k, .040 * k, .130 * k), (F[0] + .012 * k, .024 * k, .275 * k), .048 * k, .008 * k, .03 * k, flat=(1.1, .8, 1)); c.cone(F + P(0, -.01, 0), F + P(.002, -.04, .10), .052 * z, .036 * z, .03 * k); c.d = np.maximum(c.d, np.float32(.004 - c.grid()[1])); [c.block((F[0], .10 * k, q * k), (.12 * k, .09 * k, .0030 * k), .001, .002, '-', rot((1, 0, 0), -.35)) for q in (.05, .085, .12)]; p = steel(c, 2400, NIGHT, 17.); p.v[:, 1] = np.maximum(p.v[:, 1], .003); M.add(p, w=None, bind=['footL', 'toeL'], eps=.02, mirror=True)
    # ---- the shoulders: three plates like a raven's wing, and long thorns
    for S_, e in (('L', 1), ('R', -1)): sk.add('vai' + S_, 'clavi' + S_, J['arm'] * A(e, 1, 1), J['arm'] * A(e, 1.1, 1), .1)
    pad(sk, M); q0 = J['arm']
    for i in range(3):
        o = q0 + P(.012 + .030 * i, .020 - .048 * i, -.004); r_ = A(.142 - .010 * i, .098 - .004 * i, .140 - .012 * i) * k; c = Clay(o - r_ * 1.4, o + r_ * 1.5, res * .8); tl = rot((0, 0, 1), -.42 - .16 * i); c.ball(o, r_, 0, turn=tl); n_ = tl @ A(0, 1, 0); c.d = np.maximum(c.d, -off_(c, o - n_ * .018 * k, n_)); in_ = c.like(); in_.d[:] = .2; in_.ball(o - n_ * .012 * k, r_ * .90, 0, turn=tl); c.d = np.maximum(c.d, -in_.d); M.add(steel(c, 3600 - 500 * i, NIGHT, 20. + i, amp=.004), 'vaiL', soft=0, mirror=True)
        rr = np.sqrt(1 - (.018 * k / r_[1]) ** 2) * 1.0; b = np.arange(34) / 34 * TAU; M.add(gild(np.stack([np.cos(b) * r_[0] * rr, 0 * b - .018 * k, np.sin(b) * r_[2] * rr], 1) @ tl.T + o, .0085 * k, closed=True), 'vaiL', soft=0, mirror=True)
    spk = [((.045, .100, .010), (.135, .235, .000), (.150, .390, -.050)), ((.110, .070, .015), (.225, .150, .005), (.300, .270, -.055)), ((.150, .020, .010), (.270, .050, .000), (.375, .115, -.060)), ((.060, .085, -.070), (.135, .175, -.130), (.170, .280, -.215)), ((.075, .080, .080), (.150, .145, .125), (.200, .235, .130))]
    M.add(join([thorn(q0 + P(*a_), q0 + P(*b_), q0 + P(*c_), (.030 if i < 3 else .022) * k, 11, 8) for i, (a_, b_, c_) in enumerate(spk)] + [gild(np.array([q0 + P(*a_) + frame(A(*b_) - A(*a_)) @ A(np.cos(b) * .026, np.sin(b) * .022, .014) * k for b in np.arange(12) / 12 * TAU]), .0055 * k, closed=True) for a_, b_, c_ in spk]), 'vaiL', soft=0, mirror=True)
    # ---- cloth: a robe in long panels, the red cloak that lies on the ground behind him, black fur on his shoulders
    torn = lambda q: .13 * np.interp((q % TAU) / TAU, np.linspace(0, 1, 46), np.random.default_rng(5).random(46)) * k
    for a0, a1, y1, sd, cl in ((-.40, .40, .22, 0, BLOOD_), (.55, 2.02, .30, 1, '1b1a21'), (-2.02, -.55, .30, 2, '1b1a21'), (PI - .60, PI + .60, .20, 3, '1b1a21')):
        _p, G = h.skirt(up(.955), y1 * k * .55, .080 * k if sd == 3 else .135 * k, 6, .016 * k, 'ffffff', grow=.030 * k if sd == 3 else .048 * k, rows=28, cols=44 if sd in (1, 2) else 34, thick=.012, a0=a0, a1=a1, edgefn=torn); q = M.parts[-1]; q.col = hexc(cl) * (.62 + .7 * fbm(q.v, 2.4)[:, None])
        if sd == 0:      # gold sewn on the front panel: two borders and the sign of the crown. Cloth of its own, so that it stays sharp from afar
            def sew(r, c_, wide_=.05):
                r, c_ = np.asarray(r, float), np.asarray(c_, float); g = np.stack([ndimage.map_coordinates(G[..., q], [r * (G.shape[0] - 1), c_ * (G.shape[1] - 1)], order=1) for q in range(3)], -1); o = unit(g * [1, 0, 1]); t = sheet(g + o * .009 * k, .005 * k, o, (np.ptp(r), wide_), stuff=CLOTH, col=GOLD_ * .92); h.hang(t, None, 1., up(.955))
            rr_ = np.linspace(.01, .985, 30)[:, None]
            for c0 in (.055, .880): sew(rr_ + np.zeros((1, 3)), np.linspace(c0, c0 + .065, 3)[None] + 0 * rr_)
            v0 = np.linspace(0, 1, 5)[:, None]; sew(.560 + .035 * v0 + np.zeros((1, 9)), np.linspace(.26, .74, 9)[None] + 0 * v0)
            for q in range(5):      # five points, the middle one the tallest
                m_ = .30 + .10 * q; w_ = np.linspace(-1, 1, 3)[None]; v1 = np.linspace(0, 1, 7)[:, None]; sew(.540 - (.150 - .032 * abs(q - 2)) * v1 + 0 * w_, m_ + (m_ - .5) * .28 * v1 + w_ * .042 * (1 - v1 * .97))
    bl_, pb, nb = h.band(h.trunk, up(.955), .030 * k, .012 * k, '2a1a14', 'hips', lift=.048 * k); h.buckle(pb[0], nb[0], .036 * k, GOLD_, 'hips', round_=True)
    base = h.trunk.like(); base.d -= .045 * k; base.ball(J['arm'] + P(0, .02, 0), A(.10, .085, .10) * k, .05 * k, sym=True)
    G, wt, TT, UU = h.cape(up(1.445), .03, 2.75, .46 * k, 'ffffff', folds=8, amp=.040 * k, lift=.016 * k, rows=34, cols=64, thick=.012, segs=5, tatter=.10 * k, stiff=.75, base=base, bottom=lambda u: .015 * np.sin(u * 7)); q = M.parts[-1]; nn = 34 * 64; q.col = hexc(BLOOD_) * (.60 + .75 * fbm(q.v, 1.7)[:, None]); q.col[nn:2 * nn] = hexc('17131a'); lo = smooth(.55 * k, .02, q.v[:, 1])[:, None]; q.col *= 1 - .45 * lo
    e_ = np.concatenate([np.abs(UU.ravel()) / 1.375] * 2); g_ = (smooth(.925, .935, e_) * smooth(.985, .975, e_))[:, None]; q.col[:2 * nn] = q.col[:2 * nn] * (1 - g_) + GOLD_ * .8 * g_
    fp = np.array([U(e_ * x_, y_, z_) for e_, rows_ in ((1, ((.075, 1.440, .125), (.120, 1.468, .090), (.165, 1.480, .010), (.135, 1.490, -.080), (.06, 1.495, -.125), (0, 1.497, -.135))),) for x_, y_, z_ in rows_]); line = np.r_[curve(fp, 26), (curve(fp, 26) * [-1, 1, 1])[::-1][1:]]; line = base.onto(line, .012 * k); h.furband(line, 440, .095 * k, .0085 * k, '17151c', 'chest', seed=4, droop=.45, spreadk=.055 * k, tipcol='4a4756')
    for e in (1, -1): M.add(join([_orb(U(e * .078, 1.438, .150), .021 * k, 12, (1, 1, .5), stuff=METAL, col=GOLD_), _orb(U(e * .078, 1.438, .162), .010 * k, 9, (1, 1, 1), stuff=GLOW, col=hexc('ff2a18'), glow=.8)]), 'chest', soft=0)
    M.add(links(curve([U(-.078, 1.438, .158), U(0, 1.402, .200), U(.078, 1.438, .158)], 20), .030, .006, slot=0, col=GOLD_)[0], 'chest', soft=0)
    HANG = []
    # ---- the sword that put out the sun: black, longer than a man, a line of fire down its middle
    o_ = np.array([(-.030, .02), (-.034, .12), (-.060, .17), (-.046, .24), (-.044, .80), (-.052, 1.02), (0, LB), (.052, 1.02), (.044, .80), (.046, .24), (.060, .17), (.034, .12), (.030, .02)]); o_ = np.stack([np.interp(np.linspace(0, 12, 90), np.arange(13), o_[:, i]) for i in (0, 1)], 1); bl = slab(o_ * k, .034 * k, .013 * k, stuff=METAL, col=hexc('3a3947')); ed = smooth(.012 * k, .002, np.abs(np.abs(bl.v[:, 2]) - .004 * k))[:, None]; bl.col = bl.col * (1 - ed) + hexc('b9b8c8') * ed
    sw = [bl, slab([(-.0055 * k, .15 * k), (-.0080 * k, .55 * k), (0, 1.14 * k), (.0080 * k, .55 * k), (.0055 * k, .15 * k)], .038 * k, .001, stuff=GLOW, col=hexc(EMBER), glow=.9)]
    for e in (1, -1): sw += [thorn(P(0, .035, 0), P(e * .13, .030, 0), P(e * .215, .120, 0), .026 * k, 11, 8, GOLD_ * .8, .8), thorn(P(e * .07, .038, 0), P(e * .115, .085, 0), P(e * .105, .150, 0), .014 * k, 8, 6, None, .8)]
    sw += [_orb(P(0, .036, 0), .036 * k, 16, (1, 1, .85), stuff=CLOTH, col=hexc('050408')), tube(np.stack([np.cos(a[::3]) * .037, np.sin(a[::3]) * .037 + .036, 0 * a[::3]], 1) * k, .0060 * k, 6, closed=True, stuff=GLOW, col=hexc(EMBER), glow=1.), tube(np.array([[0, -.31, 0], [0, .02, 0]]) * k, .0175 * k, 9, n=8, stuff=LEATHER, col=hexc('2a1216'))] + [tube(np.stack([np.cos(a[::5]) * .0195, 0 * a[::5] + y_, np.sin(a[::5]) * .0195], 1) * k, .0040 * k, 5, closed=True, stuff=METAL, col=GOLD_ * .8) for y_ in np.linspace(-.29, -.02, 8)] + [lathe([(0, -.385), (.014, -.372), (.034, -.350), (.030, -.325), (.019, -.308)], 12, stuff=METAL, col=GOLD_).map(None, (0, 0, 0), k)]
    h.held(join(sw), 'R'); return motion(h, k, sk, M, HANG)


def pose_(x=.0, y=.0, z=.0, hip=(0, -.02, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.05, .07, 0, 0), R=(.06, -.09, 0, 0), at=(-.42, .93, .20), u=(-.22, -.42, .88), fr=(0, .6, .7), lh=(.40, .84, .16), two=0., al=(.25, -.9, .35), pa=(-.9, 0, -.3), curl=.45, crown=(0, 0, 0), ring=0., sink=.02):
    """One pose, lengths in units of the body. at, u: the sword fist and where the blade points. lh: the left wrist; two: 1 when it helps at the hilt; al, pa: where its fingers and its palm look. crown: how far the crown has left the head; ring: how far the ring behind him has turned; sink: how deep the point may enter the ground."""
    return np.array([x, y, z, *hip, *hr, *head, *L, *R, *at, *u, *fr, *lh, two, *al, *pa, curl, *crown, ring, sink], float)


def motion(h, k, sk, M, HANG):
    m = Mover(h, .02); C = Clips(sk)

    def arms(p, v):
        at, u, fr = v[20:23].copy(), unit(v[23:26]), v[26:29]; low = at[1] + u[1] * LB
        if low < -v[44]: y_ = np.clip((-v[44] - at[1]) / LB, -1, 1); w = unit(A(u[0], 0, u[2])) * np.sqrt(1 - y_ ** 2); u = A(w[0], y_, w[2])
        m.grip(p, 'R', at, u, fr, elbow=(-.80, -.35, -.55)); two = np.clip(v[32], 0, 1); q = v[29:32] * (1 - two) + (at - u * .20) * two
        if two > .5: m.grip(p, 'L', q, u, fr, elbow=(.85, -.35, -.40), own=False)
        else: m.hand(p, 'L', q, (.80, -.35, -.60), along=unit(v[33:36]), palm=unit(v[36:39]), curl=v[39] + (1.25 - v[39]) * smooth(0, .5, two))
        for S, e in (('L', 1), ('R', -1)):
            up_ = smooth(-.45, .80, (p.glob('arm' + S)[0] @ (h.d * A(e, 1, 1)))[1]); p.turn('vai' + S, -.20 * up_, 0, e * .42 * up_)      # the plates ride up with the arm
        p.move('vuong_mien', *(p.glob('head')[0].T @ v[40:43] * k))      # told as the world sees it, however the head is bent
        p.turn('quang', 0, 0, v[43]); return p

    def show(v):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', v[12], v[13], v[14], v[15], .22); m.leg(p, 'R', v[16], v[17], v[18], v[19], .30); arms(p, v); return m.skirts(p)

    def play_(name, secs, keys, marks=None):
        T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; C.bake(name, lambda t: show(kf(t, T, K)), secs, False, marks=marks)
    N = pose_(); RT = TAU / 10      # the ring has ten rays: a tenth of a turn looks like none

    def idle(t): b = wave(t); s_ = wave(t, 1, .2); return show(pose_(x=-.03 + .022 * b, y=.05 * s_, z=.006 * s_, hip=(.008 * s_, -.02 - .004 * b, 0), head=(.10 - .02 * b, .14 * wave(t, 1, .35), .03 * s_), at=(-.42, .93 + .008 * b, .20), u=(-.22, -.42 - .02 * b, .88), lh=(.40, .84 + .010 * b, .16), curl=.45 + .12 * wave(t, 2, .1), ring=RT * t * 2))
    C.bake('idle', idle, 5.0)

    def goer(t, mode):
        a = -np.cos(TAU * t); b = wave(t, 2, .05)
        if mode == 'walk': return pose_(at=(-.44, .93 + .012 * b, .16 + .06 * a), u=(-.30, -.40, .86), lh=(.40, .84 + .010 * b, .12 - .13 * a), curl=.55, ring=RT * t)
        return pose_(at=(-.42, 1.02 + .03 * b, -.02 + .06 * a), u=(-.42, -.22, -.88), fr=(0, .7, -.5), lh=(.34, 1.12 + .02 * b, .36 - .10 * a), al=(.1, .2, 1), pa=(-.6, -.6, 0), curl=.7, ring=RT * t)

    def go(mode, **o): return lambda t: m.go(t, arms=lambda p, t, r: arms(p, goer(t, mode)), **o)
    wv, wn, wd = 1.5, 38, 24; C.bake('walk', go('walk', stride=wv * wd / 30 / k, duty=wd / wn, lift=.080, lean=.01, bob=.016, sway=.024, heel=.42), wn / 30)      # upright and slow: nobody has ever made him hurry
    rv, rn, rd = 5.0, 24, 9; C.bake('run', go('run', stride=rv * rd / 30 / k, duty=rd / rn, lift=.19, lean=.30, bob=.034, sway=.012, twist=.14, run=1., heel=.82), rn / 30); sk.meta['speed'] = dict(walk=wv, run=rv)
    WL, WR = (.09, .22, 0, 0), (.11, -.20, 0, 0); UP = dict(two=1., fr=(0, -.5, .86))
    # ---- spell 1, Phan Quyet Vuong Quyen: the sword goes up to the dead sun, falls point first into the ground, and he turns it twice in the wound: three rings
    dn = lambda s_, tw, by=0.: pose_(.34 + by, tw, 0, (0, -.20 - by * .3, .07), (.06, 0, 0), (.30 - by, -tw, 0), WL, (.11, -.20, 0, .35), at=(-.03, .98 - by * .2, .50), u=(.01, -.985, .10), fr=(np.sin(tw * 1.6), .1, np.cos(tw * 1.6)), two=1., sink=s_, ring=RT)
    play_('attack1', 2.7, [(0, N),
        (.30, pose_(.14, -.26, -.03, (-.02, -.10, -.02), (0, -.12, 0), (.05, .20, 0), WL, (.11, -.16, 0, .1), at=(-.28, .98, .26), u=(-.20, -.30, .93), two=.9)),
        (.62, pose_(-.10, -.14, -.02, (-.02, -.04, -.04), (0, -.08, 0), (-.25, .10, 0), WL, WR, at=(-.14, 1.50, .34), u=(-.02, .92, .30), **UP)),
        (.86, pose_(-.24, -.03, 0, (0, .01, -.05), (0, 0, 0), (-.45, 0, 0), WL, WR, at=(-.05, 1.92, .22), u=(0, 1., .02), **UP)),      # he shows it to the sun
        (.95, pose_(-.16, -.02, 0, (0, -.02, -.02), (0, 0, 0), (-.20, 0, 0), WL, WR, at=(-.05, 1.78, .42), u=(0, .35, .94), two=1., fr=(0, .3, .8), ring=RT * .5)),
        (1.05, dn(.36, 0.)), (1.16, dn(.38, .02, .04)), (1.30, dn(.30, -.30, -.06)), (1.43, dn(.40, .26, .03)), (1.52, dn(.40, .28, .04)), (1.70, dn(.26, .30, -.16)), (1.84, dn(.44, -.10, .08)), (2.00, dn(.44, -.10, .09)),
        (2.34, pose_(.12, -.04, 0, (0, -.09, .03), (0, 0, 0), (.05, 0, 0), (.07, .12, 0, 0), (.08, -.14, 0, .1), at=(-.26, 1.06, .42), u=(-.12, -.62, .74), two=.35, ring=RT)), (2.7, pose_(ring=RT))], dict(strike=1.05, strike2=1.43, strike3=1.84))
    # ---- spell 2, Nhat Thuc Den: he lifts the crown from the dark and holds it before the sun; four times the shadow falls
    cr = lambda y_, tw, by, w_=0.: pose_(-.18 + by, tw, .04, (0, -.03 - by * .4, -.03), (0, tw * .4, 0), (-.42 + by, -tw * .5, 0), WL, WR, at=(-.60, 1.16 + by * .3, .06), u=(-.80, -.12 - by, .50), lh=(.13, y_, .30), al=(-.25, .95, .1), pa=(-.35, .1, -.95), curl=.55, crown=(.04 + w_, y_ - 1.62, .22), ring=RT * 3 * smooth(0, 1, (y_ - 1.6) * 2))
    play_('attack2', 2.6, [(0, N),
        (.34, pose_(.16, .10, .02, (0, -.08, 0), (0, .05, 0), (.38, -.05, 0), WL, WR, at=(-.50, .98, .14), u=(-.55, -.35, .76), lh=(.20, 1.58, .28), al=(-.5, .85, -.1), pa=(-.5, .2, -.85), curl=.30)),
        (.52, pose_(.10, .08, .02, (0, -.07, 0), (0, .05, 0), (.34, -.05, 0), WL, WR, at=(-.54, 1.04, .12), u=(-.62, -.28, .73), lh=(.15, 1.66, .27), al=(-.4, .9, 0), pa=(-.4, .15, -.9), curl=.6, crown=(0, .02, .02))),
        (.86, cr(2.04, .10, -.10)), (.97, cr(2.10, .10, -.14)), (1.05, cr(1.96, .05, .06)), (1.18, cr(2.08, -.16, -.10, .02)), (1.30, cr(1.96, -.20, .06, .02)), (1.43, cr(2.08, .20, -.10, -.02)), (1.55, cr(1.96, .24, .06, -.02)), (1.67, cr(2.12, 0., -.16)), (1.79, cr(1.90, 0., .16)), (1.94, cr(1.92, 0., .14)),
        (2.22, pose_(.10, .06, .02, (0, -.06, 0), (0, .04, 0), (.30, -.05, 0), WL, WR, at=(-.52, 1.00, .14), u=(-.55, -.32, .76), lh=(.15, 1.66, .27), al=(-.4, .9, 0), pa=(-.4, .15, -.9), curl=.6, crown=(0, .02, .02), ring=RT * 3)), (2.32, pose_(.08, .06, .01, (0, -.05, 0), (0, .03, 0), (.24, -.05, 0), at=(-.48, .97, .16), u=(-.42, -.36, .80), lh=(.20, 1.56, .28), al=(-.4, .85, .1), pa=(-.5, .2, -.85), curl=.4, ring=RT * 3)), (2.6, pose_(ring=RT * 3))], dict(strike=1.05, strike2=1.30, strike3=1.55, strike4=1.79))
    # ---- his common blow: one wide cut from his right to his left, both hands
    play_('attack3', 1.9, [(0, N),
        (.36, pose_(.10, -.55, -.05, (-.03, -.12, -.03), (0, -.25, 0), (.05, .60, 0), WL, (.12, -.20, 0, .1), at=(-.40, 1.22, .00), u=(-.62, .30, -.72), fr=(-.6, .2, .6), two=1.)),
        (.62, pose_(.04, -.64, -.06, (-.04, -.12, -.05), (0, -.32, 0), (.05, .72, 0), WL, (.12, -.20, 0, .1), at=(-.36, 1.20, .04), u=(-.55, .32, -.78), fr=(-.6, .2, .6), two=1.)),
        (.80, pose_(.20, .02, .02, (.02, -.16, .06), (.04, .05, 0), (0, -.05, 0), (.10, .26, 0, 0), (.12, -.22, 0, .3), at=(-.05, 1.02, .56), u=(-.25, -.10, .96), fr=(-.9, .1, 0), two=1., ring=RT * .5)),
        (.92, pose_(.22, .60, .05, (.04, -.17, .07), (.04, .25, 0), (0, -.45, 0), (.10, .26, 0, 0), (.12, -.22, 0, .5), at=(.26, .98, .44), u=(.80, -.05, .55), fr=(-.4, .1, -.9), two=1., ring=RT)),
        (1.10, pose_(.20, .72, .05, (.04, -.16, .06), (.04, .28, 0), (0, -.55, 0), (.10, .26, 0, 0), (.12, -.22, 0, .5), at=(.30, 1.02, .34), u=(.90, .10, .25), fr=(-.2, .1, -.9), two=1., ring=RT)),
        (1.50, pose_(.08, .15, .01, (0, -.07, .02), (0, .05, 0), (0, -.10, 0), (.07, .14, 0, 0), (.09, -.14, 0, .1), at=(-.22, 1.00, .42), u=(.05, -.30, .95), two=.4, ring=RT)), (1.9, pose_(ring=RT))], dict(strike=.86))
    # ---- laughter that is a roar: arms wide, the crown rises from the dark by itself and the ring spins
    ro = lambda y, c_, r_: pose_(-.28, y, 0, (0, -.01, -.02), (0, 0, 0), (-.38, y, 0), (.10, .12, 0, 0), (.12, -.12, 0, 0), at=(-.66, 1.24, .12), u=(-.72, .50, .48), fr=(0, -.2, 1), lh=(.66, 1.28, .14), al=(.75, .55, .30), pa=(-.2, .5, .85), curl=.20, crown=(0, c_, 0), ring=RT * r_)
    play_('howl', 2.8, [(0, N), (.44, pose_(.34, 0, 0, (0, -.14, .02), head=(.40, 0, 0), at=(-.36, .98, .26), lh=(.26, .98, .32), al=(-.4, .3, .8), curl=1.0)), (.92, ro(.12, .10, 1.5)), (1.18, ro(-.06, .16, 2.6)), (1.44, ro(.08, .12, 3.7)), (1.70, ro(-.05, .16, 4.7)), (1.94, ro(.0, .08, 5.5)), (2.24, pose_(.14, 0, 0, (0, -.08, .02), head=(.2, 0, 0), at=(-.44, .98, .24), u=(-.30, -.40, .84), lh=(.42, .90, .22), ring=RT * 6)), (2.8, pose_(ring=RT * 6))])
    play_('hit', .6, [(0, N), (.14, pose_(-.14, .22, .06, (0, -.03, -.05), (-.04, .08, 0), (.16, -.20, .08), (.05, .07, 0, 0), (.07, -.16, 0, .2), at=(-.46, 1.00, .12), u=(-.28, -.42, .84), lh=(.42, .92, .16), crown=(0, .015, -.01))), (.6, N)])
    # ---- for the films: he speaks; he takes the point of the spear in his bare hand, and thrusts the man away
    def talk(t): b = wave(t); e = wave(t, 2, .2); return show(pose_(x=-.04 + .02 * b, y=.06 * wave(t, 1, .1), hip=(.01 * b, -.02, 0), head=(.14 + .05 * e, .10 * wave(t, 1, .3), .05 * wave(t, 1, .6)), at=(-.42, .93, .20), lh=(.36 + .03 * e, 1.06 + .05 * b, .36), al=(.15, .35, .90), pa=(-.25, .90, -.2), curl=.40 + .15 * e, ring=RT * t * 2))
    C.bake('talk', talk, 5.0); cat = lambda b, y_=0.: pose_(.06 + b, .32 + y_, 0, (.01, -.06, .04), (0, .15, 0), (.12, -.30, 0), (.08, .16, 0, 0), (.10, -.18, 0, .1), at=(-.50, .94, .10), u=(-.40, -.40, .82), lh=(.10, 1.20, .62), al=(-.35, .45, .80), pa=(-.75, -.1, .6), curl=1.05)
    play_('catch', 3.0, [(0, N), (.16, cat(0.)), (.30, cat(-.05, .05)), (1.6, cat(-.02, .03)), (2.0, cat(.03, 0.)), (2.6, cat(0., .06)), (3.0, cat(0., .06))], dict(strike=.16))
    play_('blast', 1.9, [(0, cat(0., .06)), (.42, pose_(-.10, .60, 0, (0, -.08, -.05), (0, .20, 0), (.05, -.55, 0), WL, WR, at=(-.40, .96, .30), u=(-.20, -.35, .90), lh=(.38, 1.30, .06), al=(.1, .8, .55), pa=(0, -.2, 1), curl=.55, crown=(0, .03, 0), ring=RT * 2)),
        (.70, pose_(.24, -.42, .03, (.02, -.16, .10), (.05, -.20, 0), (.0, .35, 0), (.09, .30, 0, 0), (.12, -.24, 0, .4), at=(-.52, 1.00, -.04), u=(-.55, -.30, .70), lh=(.12, 1.26, .66), al=(.05, .85, .45), pa=(0, -.35, .95), curl=.05, ring=RT * 5)), (1.05, pose_(.26, -.44, .03, (.02, -.16, .10), (.05, -.20, 0), (.0, .35, 0), (.09, .30, 0, 0), (.12, -.24, 0, .4), at=(-.52, 1.00, -.04), u=(-.55, -.30, .70), lh=(.12, 1.27, .67), al=(.05, .85, .45), pa=(0, -.35, .95), curl=.05, ring=RT * 6)), (1.9, pose_(ring=RT * 7))], dict(strike=.68))
    # ---- he sinks on his knees, the crown slips from the dark and falls: there was nobody under it
    KN = pose_(.34, 0, 0, (.01, -.430, .02), (.05, 0, 0), (.55, .06, .05), (.06, .28, 0, 0), (.06, -.38, 0, 1.25), at=(-.20, .84, .44), u=(.02, -.97, .20), fr=(0, .16, .98), lh=(.30, .52, .34), al=(.2, -.8, .5), pa=(-.5, -.5, -.5), curl=.4, crown=(0, .0, .01), sink=.44)
    MID = pose_(.10, -.10, -.04, (-.02, -.14, -.04), (0, -.04, 0), (.10, .15, .1), (.06, .20, .02, 0), (.07, -.28, .02, .45), at=(-.30, 1.06, .36), u=(-.06, -.80, .58), fr=(0, .5, .86), lh=(.30, 1.10, .30), al=(-.4, .5, .6), pa=(-.6, 0, -.7), curl=.5, crown=(0, .01, 0), ring=RT)
    LOW = KN.copy(); LOW[0] += .16; LOW[4] -= .02; LOW[9] += .22; F1, F2 = LOW.copy(), LOW.copy(); at_ = show(LOW).glob('vuong_mien')[1] / k; sk.was, sk.now = {}, {}; F2[40:43] = A(.12, .135, .98) - at_; F1[40:43] = F2[40:43] * (.50, .30, .50)
    play_('die', 3.0, [(0, N), (.24, pose_(-.20, .18, .06, (0, -.05, -.06), (-.04, .08, 0), (-.10, -.2, .08), (.05, .07, 0, 0), (.06, -.18, .02, .25), at=(-.48, 1.04, .16), u=(-.26, -.45, .82), lh=(.36, 1.10, .24), crown=(0, .02, 0))), (.80, MID), (1.30, KN), (1.50, LOW), (1.70, LOW), (1.95, F1), (2.20, F2), (3.0, F2)])
    lights = [dict(bone='quang', off=[0, 0, -.05 * k], col='ff5a26', range=4.2, power=1.1)]
    return finish('trum_10', sk, M, C, (NIGHT, BLOOD_, 'd2a044', '1b1a21', EMBER, PALE_), sk.meta['speed'], 4.2, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, feet=['footL', 'footR', 'toeL', 'toeR']))
