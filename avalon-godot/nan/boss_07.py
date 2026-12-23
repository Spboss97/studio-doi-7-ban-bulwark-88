"""Boss 7, the Thunder Smith of the copper mine: he forged the king's sword, was told to melt it, and kept one piece back.
A furnace grows out of his back with five copper rods that call the lightning; his hammer is his own anvil on a pole; on the door over his breast the sword glows, and its point is missing."""
from bosses import *
from beasts import _orb, _strip
from human import Human
from moves import Mover, kf, wave, pulse

COPPER, VERD, SOOT, HIDE_, EMBER, VOLT = hexc('b5683a'), hexc('4f9a86'), hexc('2b2a2e'), hexc('5a3823'), hexc('ff8a2a'), hexc('a8d8ff')
HL = .92                       # from the upper fist to the middle of the anvil (units of a man of 1.78 m)
def mix(a, b, k): k = np.clip(np.asarray(k, float), 0, 1)[..., None]; return np.asarray(a) * (1 - k) + np.asarray(b) * k


def copper(p, seed=0., green=.5):
    """Beaten copper: soot in the hollows, verdigris where rain stood."""
    n = fbm(p.v + seed, 5.); p.col = mix(COPPER * (.55 + .8 * fbm(p.v + seed, 11.)[:, None]), VERD, smooth(.56, .74, n) * green); return p


def iron(p, seed=0.): p.col = hexc('5b5c63') * (.50 + .85 * fbm(p.v + seed, 7.)[:, None]); return p


def rivets(P, N, r): return [_orb(q + n * r * .2, r, 7, (1, 1, 1), stuff=METAL, col=COPPER * 1.1) for q, n in zip(P, N)]


def bolt(a, b, r, seed=0, n=8, wild=.09):
    """A thread of lightning."""
    g = np.random.default_rng(seed); a, b = A(*a), A(*b); t = np.linspace(0, 1, n); q = a + (b - a) * t[:, None] + g.normal(size=(n, 3)) * wild * np.linalg.norm(b - a) * np.sin(PI * t)[:, None]; return tube(q, r * (1 - .3 * np.sin(PI * t)), 4, stuff=GLOW, col=VOLT, glow=1.)


@boss
def trum_07():
    h = Human(3.30, wide=1.42, belly=.75, limb=1.62, headk=1.16, leg=.90, arm=1.14, seed=77); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; P = lambda x, y, z: A(x, y, z) * k; U = lambda x, y, z: A(x * k, up(y), z * k); H0, hk = J['head'], h.hk; g = np.random.default_rng(7); z = k * h.limb
    # ---- the man: burnt skin, bare arms, leather trousers, iron boots
    SK = '80503c'; h.trousers(col='3a2c26', low=.12, amp=.7); h.boots(.36, '2c2624', straps=2, buckle=COPPER, grow=.012 * k)
    h.shirt(.004 * k, .92, .004, .20, col='ffffff', amp=.25, tris=9000, open_neck=1.49); p = M.parts[-1]; n = fbm(p.v, 5.); p.col = mix(hexc(SK) * (.72 + .5 * fbm(p.v, 14.)[:, None]), SOOT * 1.3, smooth(.50, .75, n) * .7); p.stuff = SKIN if np.ndim(p.stuff) == 0 else np.full_like(p.stuff, SKIN)
    a_ = Clay(np.minimum(J['arm'], J['hand']) - .16 * k, np.maximum(J['arm'], J['hand']) + .16 * k, .007 * k); d, d2 = h.d, h.d2; S_, E, H_ = J['arm'], J['fore'], J['hand']; a_.cone(S_ - d * .02 * k, E, .060 * z, .043 * z, 0); a_.ball(S_ + d * .12 * k + P(0, 0, .018), A(.052, .070, .050) * z, .03 * k, turn=np.stack([unit(np.cross(d, (0, 0, 1))), d, A(0, 0, 1)], 1)); a_.cone(E, H_ + d2 * .01 * k, .047 * z, .030 * z, .02 * k); a_.ball(E + d2 * .08 * k, A(.045, .060, .043) * z, .03 * k)
    q = a_.part(5200, stuff=SKIN); q.col = mix(hexc(SK) * (.72 + .5 * fbm(q.v, 14.)[:, None]), SOOT * 1.3, smooth(.48, .72, fbm(q.v, 5.)) * .75); c_ = cracks(q.v, 3.6, .030, 3.) * smooth(E[1] + .10 * k, E[1] - .10 * k, q.v[:, 1]); q.col = mix(q.col, EMBER, c_); q.glow = c_ * .9; M.add(q, ['chest', 'claviL', 'armL', 'foreL', 'handL'], eps=.03, soft=8, mirror=True)
    h.hands('4a3022', glove=True, grow=.012 * k, tris=2600)
    # ---- cuffs of beaten copper, a coil wound round the upper arm
    c = Clay(np.minimum(E, H_) - .16 * k, np.maximum(E, H_) + .16 * k, .006 * k); X = np.linalg.norm(H_ - E); c.cone(E + d2 * X * .36, E + d2 * X * .90, .047 * z, .043 * z, 0); c.cone(E + d2 * X * .34, E + d2 * X * .40, .053 * z, .053 * z, .006); c.cone(E + d2 * X * .86, E + d2 * X * .92, .049 * z, .049 * z, .006); M.add(copper(c.part(1800, stuff=METAL), 2.), 'foreL', soft=0, mirror=True)
    t = np.linspace(0, 1, 90); R = frame(d); th = t * TAU * 5; rr = (.066 - .006 * t) * z + .010 * k; M.add(tube(S_ + d * (.10 + .11 * t)[:, None] * k + (R[:, 0] * np.cos(th)[:, None] + R[:, 1] * np.sin(th)[:, None]) * rr[:, None], .0085 * k, 6, stuff=METAL, col=COPPER), 'armL', soft=0, mirror=True)
    # ---- shoulders: two copper boiler ends, riveted
    c = Clay(S_ - .22 * k, S_ + .22 * k, .0075 * k); o = S_ + P(.004, .010, -.005); c.ball(o, A(.150, .125, .150) * k, 0); c.d = np.maximum(c.d, np.float32((o[1] - .035 * k - c.grid()[1]) + (c.grid()[0] - o[0]) * -.45)); c.d = np.maximum(c.d, -(c.d + .020 * k)); q = [copper(c.part(3000, stuff=METAL), 5.)]
    for i in range(9): b_ = -1.9 + 3.8 * i / 8; v = unit(A(np.cos(b_) * .9, .10 + .42 * np.cos(b_), np.sin(b_))); q += rivets([o + v * A(.150, .125, .150) * k], [v], .014 * k)
    q.append(_orb(o + P(.05, .125, 0), .036 * k, 10, (1, .8, 1), stuff=METAL, col=COPPER * 1.1)); M.add(join(q), ['claviL', 'armL'], eps=.04, soft=0, mirror=True)
    # ---- the apron: thick hide, burnt at the hem
    h.skirt(up(1.06), .30, .10 * k, 5, .014 * k, 'ffffff', grow=.030 * k, rows=22, cols=46, thick=.020, a0=-1.05, a1=1.05, stuff=LEATHER, edgefn=lambda Q: .05 * k * np.sin(Q * 5) + .03 * k * np.sin(Q * 13)); q = M.parts[-1]; q.col = HIDE_ * (.55 + .9 * fbm(q.v, 4.)[:, None]); q.col = mix(q.col, SOOT * .6, smooth(.62, .34, q.v[:, 1] + .15 * fbm(q.v, 6.)))
    h.skirt(up(1.04), .62, .07 * k, 6, .014 * k, 'ffffff', grow=.024 * k, rows=14, cols=60, thick=.016, a0=1.0, a1=TAU - 1.0, stuff=LEATHER, edgefn=lambda Q: .06 * k * np.sin(Q * 7)); q = M.parts[-1]; q.col = hexc('3b2a22') * (.6 + .8 * fbm(q.v, 4.)[:, None])
    _, pb, nb = h.band(h.trunk, up(1.045), .062 * k, .016 * k, '2f1d14', ['hips', 'spine'], lift=.036 * k); h.buckle(pb[0], nb[0], .055 * k, COPPER, 'hips', round_=True)
    # ---- the furnace door on his breast, and in it the sword he was told to melt; its point is missing
    c = h.trunk.like(); c.d -= .030 * k; x, y, zz = c.grid(); c.d = np.maximum(c.d, np.float32(np.maximum(np.maximum(np.abs(x) - .150 * k, y - up(1.385)), np.maximum(up(1.075) - y, .02 - zz)))); q = iron(c.part(5200, stuff=METAL), 3.); M.add(q, ['chest', 'spine'], eps=.05, soft=10); DZ = lambda xx, yy: float(h.trunk.hit(U(xx, yy, .33)[None], A(0, 0, -1)[None], .036 * k)[0][2])
    line = lambda a, b, w, lift=.004, **o: tube(np.stack([[*(U(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0)[:2]), DZ(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) + lift * k] for t in np.linspace(0, 1, 9)]), np.tile([.007 * k, w * k], (9, 1)), 6, ref=(0, 0, 1), **o)
    fire = dict(stuff=GLOW, col=EMBER, glow=1.); M.add(join([line((0, 1.265), (.0, 1.120), .017, **fire), line((-.062, 1.272), (.062, 1.272), .011, **fire), line((0, 1.275), (0, 1.330), .009, **fire), line((-.010, 1.123), (.014, 1.112), .010, **fire)] + [line(a, b, .012, .002, stuff=METAL, col=COPPER) for a, b in (((-.135, 1.095), (-.135, 1.365)), ((.135, 1.095), (.135, 1.365)), ((-.135, 1.365), (.135, 1.365)), ((-.135, 1.095), (.135, 1.095)))] + rivets([A(*U(x_, y_, 0)[:2], DZ(x_, y_) + .010 * k) for x_ in (-.135, .135) for y_ in (1.095, 1.185, 1.275, 1.365)], [A(0, 0, 1)] * 8, .015 * k)), ['chest', 'spine'], eps=.05, soft=4)
    for e in (1, -1): h.strap(h.trunk, [U(e * .13, 1.36, .16), U(e * .15, 1.43, .02), U(e * .12, 1.34, -.16)], .024 * k, '2f1d14', 'chest', thick=.010 * k, lift=.018 * k)
    # ---- the mask: a riveted pot with a slit; under it a beard of copper wire
    he = Clay((-.18, -.12, -.20), (.18, .30, .22), .0055); he.cone((0, .000, .004), (0, .150, .000), .118, .112, 0, flat=(.96, 1, 1.10)); he.ball((0, .150, .0), (.110, .080, .122), .015); he.d = np.maximum(he.d, np.float32(-.045 - he.grid()[1])); he.path([(0, .235, -.05), (0, .205, .09), (0, .09, .133), (0, -.03, .130)], [.012] * 4, .012); he.block((0, .108, .15), (.085, .013, .06), .004, 0, op='-'); q = [iron(he.part(5200, stuff=METAL), 9.), _strip([(-.080, .108), (.080, .108)], .112, .024)]; q[1].col[:] = VOLT
    b_ = np.arange(22) / 22 * TAU; q += rivets(np.stack([np.sin(b_) * .116, 0 * b_ - .020, np.cos(b_) * .132], 1), np.stack([np.sin(b_), 0 * b_, np.cos(b_)], 1), .008) + [tube([(e * .105, .120, .0), (e * .150, .125, -.005)], [.034, .026], 12, stuff=METAL, col=COPPER) for e in (1, -1)]; h.onhead(join(q))
    M.add(join([shard_ for shard_ in [tube(curve([H0 + A(x_ * .8, -.030, .100 - abs(x_) * .5) * hk, H0 + A(x_ * 1.5, -.13, .150 - abs(x_) * .4) * hk, H0 + A(x_ * 1.5, -.22 + abs(x_) * .5, .150 - abs(x_) * .4) * hk + A(g.normal() * .02, 0, .02)], 9), np.linspace(.010, .004, 9) * hk, 5, stuff=METAL, col=COPPER * g.uniform(.7, 1.25)) for x_ in np.linspace(-.085, .085, 27)]]), ['head', 'neck'], eps=.04, soft=0)
    for i, x_ in enumerate((-.055, 0, .055)): top = H0 + A(x_ * 1.3, -.17, .150) * hk; hung(sk, M, 'rau%d_' % i, 'head', top, .17 * k, join([tube([[0, 0, 0], [0, -.10 * k, 0]], [.016 * k, .010 * k], 7, n=5, stuff=METAL, col=COPPER), lathe([(0, .012), (.020, .010), (.022, -.010), (0, -.014)], 9, stuff=METAL, col=hexc('5b5c63')).map(None, (0, -.05 * k, 0), k)]))
    # ---- the furnace on his back: a boiler with a barred mouth on each side, its pipe, five copper rods
    B0 = U(0, 1.235, -.325); bo = [copper(lathe(np.array([(0, .345), (.075, .340), (.150, .300), (.190, .235), (.195, .200), (.205, .195), (.205, .165), (.195, .160), (.200, -.120), (.210, -.125), (.210, -.160), (.195, -.165), (.150, -.225), (0, -.240)]) * k, 26, stuff=METAL), 8., .8).map(None, B0)]
    for y_ in (.180, -.142): b_ = np.arange(18) / 18 * TAU; bo += rivets(B0 + np.stack([np.sin(b_) * .207, 0 * b_ + y_, np.cos(b_) * .207], 1) * k, np.stack([np.sin(b_), 0 * b_, np.cos(b_)], 1), .013 * k)
    for a0 in (PI, PI - 1.15, PI + 1.15):
        v = A(np.sin(a0), 0, np.cos(a0)); s_ = np.cross((0, 1, 0), v); o = B0 + v * .190 * k; bo += [_orb(o, .072 * k, 14, (1, 1, 1), stuff=GLOW, col=EMBER, glow=.95)] + [tube([o + v * .020 * k + s_ * w_ * k + A(0, -.085 * k, 0), o + v * .066 * k + s_ * w_ * k, o + v * .020 * k + s_ * w_ * k + A(0, .085 * k, 0)], .010 * k, 6, n=7, stuff=METAL, col=SOOT * 1.6) for w_ in (-.045, -.015, .015, .045)]
        e = np.arange(20) / 20 * TAU; bo.append(tube(o + (s_ * np.cos(e)[:, None] + A(0, 1, 0) * np.sin(e)[:, None]) * .088 * k + v * .012 * k, .015 * k, 7, closed=True, stuff=METAL, col=COPPER))
    M.add(join(bo), 'chest', soft=0); TIP = []
    for i, (a_, L_) in enumerate(((-.95, .60), (-.48, .80), (0., .98), (.48, .80), (.95, .60))):
        r0 = B0 + P(np.sin(a_) * .12, .285 - .05 * abs(a_), -.01); dr = unit(A(np.sin(a_) * .85, 1, -.16)); r1 = r0 + dr * L_ * k; TIP.append(r1); name = 'cot%d' % i; sk.add(name, 'chest', r0, r1, .03); pad(sk, M); t = np.linspace(0, 1, 60); F_ = frame(dr); th = t * TAU * 6
        q = [tube([r0 - dr * .03 * k, r0 + dr * L_ * .5 * k, r1], [.022 * k, .017 * k, .010 * k], 8, n=10, stuff=METAL, col=COPPER), tube(r0 + dr * (.10 + .20 * t)[:, None] * k + (F_[:, 0] * np.cos(th)[:, None] + F_[:, 1] * np.sin(th)[:, None]) * .034 * k, .0075 * k, 5, stuff=METAL, col=COPPER * 1.15), _orb(r1, .040 * k, 12, (1, 1, 1), stuff=GLOW, col=VOLT, glow=1.)]
        q += [lathe(np.array([(0, .012), (.050 - .006 * j, .008), (.050 - .006 * j, -.008), (0, -.012)]) * k, 14, stuff=BONE, col=hexc('d8d2c4')).map(frame(dr) @ rot((1, 0, 0), PI / 2), r0 + dr * (.40 + .055 * j) * k) for j in range(3)] + [bolt(r1, r1 + unit(A(np.sin(a_ + s) * 1., .55, g.normal() * .7)) * .16 * k, .0065 * k, 10 * i + j) for j, s in enumerate((-1., .0, 1.))]; M.add(join(q), name, soft=0)
    M.add(join([bolt(TIP[i], TIP[i + 1], .0085 * k, 60 + i, 10, .075) for i in range(4)]), ['cot%d' % i for i in range(5)], eps=.05, soft=0)
    # ---- what hangs at his belt: tongs, a cold bar, a ring of nails
    for i, (x_, zz_, th_) in enumerate(((.225, .06, 0), (-.225, .04, 1), (.20, -.10, 2))):
        top = U(x_, 1.02, zz_); th = [join([tube([[-.012 * k, 0, 0], [.018 * k, -.20 * k, 0], [-.014 * k, -.30 * k, 0]], .009 * k, 6, n=8, stuff=METAL, col=SOOT * 2), tube([[.012 * k, 0, 0], [-.018 * k, -.20 * k, 0], [.014 * k, -.30 * k, 0]], .009 * k, 6, n=8, stuff=METAL, col=SOOT * 2)]), join([box((0, -.14 * k, 0), (.030 * k, .26 * k, .018 * k), None, .003, stuff=METAL, col=hexc('5b5c63')), box((0, -.25 * k, 0), (.032 * k, .05 * k, .020 * k), None, .003, stuff=GLOW, col=EMBER, glow=.8)]), join([tube([[np.sin(q_) * .03 * k, -.02 * k, 0], [np.sin(q_) * .06 * k, -.15 * k, .01 * k * i_]], [.006 * k, .002 * k], 5, stuff=METAL, col=COPPER) for i_, q_ in enumerate(np.linspace(-1.2, 1.2, 6))])][th_]; hung(sk, M, 'do%d_' % i, 'hips', top, .28 * k, th)
    # ---- the hammer: his anvil on a pole bound with copper
    s_ = k; an = Clay(A(-.15, -.21, -.40) * s_, A(.15, .19, .44) * s_, .0085 * s_); an.block((0, .075 * s_, -.03 * s_), A(.090, .075, .235) * s_, .012 * s_, 0); an.cone((0, .085 * s_, .18 * s_), (0, .110 * s_, .40 * s_), .082 * s_, .012 * s_, .03 * s_); an.block((0, -.045 * s_, -.02 * s_), A(.058, .070, .120) * s_, .02 * s_, .05 * s_); an.block((0, -.150 * s_, -.02 * s_), A(.105, .035, .185) * s_, .012 * s_, .03 * s_); hewn(an, .004, 6., .004, 3.4, .03, 5.)
    q = iron(an.part(6500, stuff=METAL), 1.); q.col *= .8; c_ = cracks(q.v, 3.4, .030, 5.); q.col = mix(q.col, VOLT, c_ * .9); q.glow = c_ * .9;      # the anvil's face looks ahead of the pole
    HM = [q.map(rot((0, 1, 0), PI), (0, (HL + .06) * k, 0)), tube([[0, -.50 * k, 0], [0, .2 * k, 0], [0, (HL + .02) * k, 0]], .0225 * k, 10, n=12, stuff=WOOD, col=hexc('3d2a1c')), lathe(np.array([(0, .02), (.034, .015), (.040, -.01), (.028, -.045), (0, -.05)]) * k, 12, stuff=METAL, col=COPPER).map(None, (0, -.51 * k, 0))]
    HM += [lathe(np.array([(.022, .03), (.034, .025), (.034, -.025), (.022, -.03)]) * k, 12, stuff=METAL, col=COPPER).map(None, (0, y_ * k, 0)) for y_ in (-.22, .22, .58, HL - .22)] + [tube(np.stack([np.cos(t_ := np.linspace(0, TAU * 7, 120)) * .031, np.linspace(HL - .42, HL - .24, 120), np.sin(t_) * .031], 1) * k, .0085 * k, 5, stuff=METAL, col=COPPER * 1.1)]
    h.held(join(HM), 'R'); return motion(h, k, sk, M)


def pose_(x=0., y=0., z=0., hip=(0, -.03, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.08, .08, 0, 0), R=(.08, -.08, 0, 0), at=(-.40, .98, .26), u=(-.42, .80, .22), f=(-.3, .1, 1), lg=(.42, .90, .16), ls=(.1, .25, 1.), w=0., rod=0., jaw=0., gap=.36):
    """One pose in units of the body. at, u: the upper fist and where the pole points; f: where the anvil's face looks; lg, ls: the left fist when it is free; w: 1 when it holds the pole too; rod: how far the rods spread."""
    return np.array([x, y, z, *hip, *hr, *head, *L, *R, *at, *u, *f, *lg, *ls, w, rod, jaw, gap], float)


def motion(h, k, sk, M):
    m = Mover(h, .12); C = Clips(sk)

    def arms(p, v):
        at, u, w = v[20:23], unit(v[23:26]), np.clip(v[35], 0, 1); m.grip(p, 'R', at, u, unit(v[26:29]), elbow=(-.90, -.35, -.40)); g_ = v[29:32] * (1 - w) + (at - u * v[38]) * w; s_ = unit(unit(v[32:35]) * (1 - w) + u * w + 1e-6); m.grip(p, 'L', g_, s_, (0, 0, 1), elbow=(.90, -.35, -.40), own=False)
        for i in range(5): p.R['cot%d' % i] = rot((0, 0, 1), -(i - 2) * .12 * v[36]) @ rot((1, 0, 0), -.10 * v[36])
        return p

    def show(v):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', *v[12:16], .28); m.leg(p, 'R', *v[16:20], .32); arms(p, v); return m.skirts(p)

    def play_(name, secs, keys, marks=None): T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; C.bake(name, lambda t: show(kf(t, T, K)), secs, False, marks=marks)
    N = pose_()

    def idle(t): b = wave(t); s_ = wave(t, 1, .2); return show(pose_(x=.02 + .025 * b, y=.05 * s_, z=.012 * s_, hip=(.010 * s_, -.03 - .006 * b, 0), head=(.04, .14 * wave(t, 1, .35), 0), at=(-.40, .98 + .012 * b, .26), u=(-.42, .80, .22 + .03 * s_), lg=(.42, .90 + .010 * b, .16), rod=.15 * b))
    C.bake('idle', idle, 4.6)

    def goer(t, fast): a = np.cos(TAU * t); b = wave(t, 2, .05); return pose_(at=(-.40, 1.00 + .014 * b, .24 + .03 * a), u=(-.42, .80, .20 + .05 * a), lg=(.42, .90 + .012 * b, .14 - .16 * a), rod=.15 * b) if not fast else pose_(at=(-.26, 1.06 + .014 * b, .30), u=(-.70, .55, .12 + .05 * a), f=(-.3, .3, 1), w=1., rod=-.6 + .2 * b, gap=.40)
    def go(fast, **o): return lambda t: m.go(t, arms=lambda p, t, r: arms(p, goer(t, fast)), **o)
    wv, wn, wd = 1.3, 40, 26; C.bake('walk', go(0, stride=wv * wd / 30 / k, duty=wd / wn, lift=.075, lean=.07, bob=.022, sway=.040, heel=.38, width=.07), wn / 30)
    rv, rn, rd = 4.2, 24, 10; C.bake('run', go(1, stride=rv * rd / 30 / k, duty=rd / rn, lift=.17, lean=.26, bob=.034, sway=.018, twist=.10, run=1., heel=.80, width=.05), rn / 30); sk.meta['speed'] = dict(walk=wv, run=rv)
    WL, WR = (.13, .26, 0, 0), (.14, -.24, 0, .1); UP_ = dict(at=(-.12, 1.72, .10), u=(-.10, .40, -.92), f=(0, .92, .40), w=1.)
    hi = lambda e_=0.: pose_(-.26, -.06, 0, (0, .0, -.05), (0, 0, 0), (-.05, .05, 0), WL, WR, rod=.8, **{**UP_, 'at': (-.12, 1.72 + .03 * e_, .10 - .02 * e_)})
    dn = lambda y_, lift, dp: pose_(.58, .04, 0, (0, -.17 - dp, .09), (.10, 0, 0), (-.34, 0, 0), WL, WR, at=(-.04, y_ + .085, .60), u=(.02, -.46 + lift, .88), f=(0, -.88, -.46), w=1., rod=-.5)
    # ---- spell 1, De Troi Sap: both hands bring the anvil down from over his head; it jumps once, then he brings it down again
    play_('attack1', 2.40, [(0, N), (.30, pose_(.14, -.20, 0, (0, -.10, .0), (0, -.05, 0), (.05, .15, 0), WL, WR, at=(-.24, .96, .34), u=(-.45, .75, .30), f=(-.3, .1, 1), w=.8)), (.66, hi()), (.82, hi(1.)), (.95, pose_(.16, 0, 0, (0, -.05, .04), (0, 0, 0), (-.20, 0, 0), WL, WR, at=(-.08, 1.48, .48), u=(-.02, .62, .62), f=(0, -.50, .85), w=1., rod=.2)), (1.05, dn(.66, 0., 0.)), (1.11, dn(.74, .20, -.02)), (1.17, dn(.66, 0., .01)), (1.25, pose_(.20, .04, 0, (0, -.09, .04), (.03, 0, 0), (-.20, 0, 0), WL, WR, at=(-.06, 1.20, .50), u=(-.03, .70, .66), f=(0, -.60, .78), w=1., rod=.4)), (1.34, pose_(-.08, .03, 0, (0, -.03, 0), (0, 0, 0), (-.08, 0, 0), WL, WR, at=(-.10, 1.62, .22), u=(-.06, .86, -.40), f=(0, .42, .90), w=1., rod=.9)), (1.42, pose_(.18, 0, 0, (0, -.07, .05), (0, 0, 0), (-.22, 0, 0), WL, WR, at=(-.08, 1.46, .48), u=(-.02, .58, .64), f=(0, -.52, .82), w=1., rod=.2)), (1.51, dn(.64, 0., .04)), (1.66, dn(.64, .01, .045)), (2.0, pose_(.26, -.06, 0, (0, -.12, .04), (0, 0, 0), (-.10, 0, 0), (.10, .16, 0, 0), (.10, -.16, 0, .05), at=(-.26, .92, .40), u=(-.40, .45, .65), f=(-.3, -.4, .8), w=.5)), (2.40, N)], dict(strike=1.05, strike2=1.17, strike3=1.51))
    # ---- spell 2, Luoi Loi Dinh: he thrusts the hammer at the sky, and once more; the rods open
    sky = lambda y_, x_, dp, rod: pose_(x_, .10, .04, (0, -.02 - dp, 0), (0, 0, 0), (-.36, .10, 0), WL, WR, at=(-.30, y_, .16), u=(.06, 1., .06), f=(0, 0, 1), lg=(.60, .98, .06), ls=(.6, .3, .9), rod=rod)
    play_('attack2', 2.45, [(0, N), (.38, pose_(.22, .10, 0, (0, -.17, .0), (0, 0, 0), (.10, 0, 0), WL, WR, at=(-.38, .96, .34), u=(-.20, .95, .30), lg=(.40, .92, .26), rod=-.6)), (.80, sky(1.36, .06, .10, 0.)), (.92, sky(1.38, .05, .10, .2)), (1.05, sky(1.86, -.14, -.02, 1.6)), (1.18, sky(1.86, -.14, -.02, 1.3)), (1.40, sky(1.42, .05, .10, .4)), (1.47, sky(1.42, .05, .10, .4)), (1.60, sky(1.88, -.17, -.03, 1.9)), (1.76, sky(1.87, -.16, -.02, 1.5)), (2.10, pose_(.06, .05, 0, (0, -.07, 0), (0, 0, 0), (0, 0, 0), (.10, .16, 0, 0), (.10, -.16, 0, .05), at=(-.38, 1.18, .26), u=(-.24, .95, .16), rod=.4)), (2.45, N)], dict(strike=1.05, strike2=1.60))
    ro = lambda e_, r_: pose_(-.20, .06 * e_, .03 * e_, (0, -.05, -.02), (0, 0, 0), (-.40, .10 * e_, 0), WL, WR, at=(-.56, 1.20, .16), u=(-.45, .85, .05), lg=(.62, 1.22, .16), ls=(-.3, .9, .3), rod=r_)
    play_('howl', 2.7, [(0, N), (.42, pose_(.36, 0, 0, (0, -.15, .02), (0, 0, 0), (.20, 0, 0), WL, WR, at=(-.36, .92, .36), u=(-.30, .85, .35), lg=(.30, .90, .38), rod=-.8)), (.86, ro(1, 1.9)), (1.08, ro(-1, 1.3)), (1.30, ro(1, 1.9)), (1.52, ro(-1, 1.3)), (1.74, ro(.5, 1.7)), (2.2, pose_(.10, 0, 0, (0, -.07, 0), (0, 0, 0), (0, 0, 0), (.10, .14, 0, 0), (.10, -.14, 0, .05), rod=.3)), (2.7, N)])
    play_('hit', .6, [(0, N), (.14, pose_(-.12, .20, .05, (0, -.05, -.05), (-.04, .08, 0), (.12, -.22, .08), (.08, .08, 0, 0), (.09, -.16, 0, .2), at=(-.46, 1.04, .20), u=(-.50, .75, .10), lg=(.46, 1.06, .20), rod=.7)), (.6, N)])
    # ---- he goes down on his knees over the anvil; the fire behind him leans after him
    KN = pose_(.46, 0, 0, (0, -.345, .02), (.05, 0, 0), (.36, .05, .04), (.09, .30, 0, 0), (.09, -.34, 0, 1.2), at=(-.40, .74, .60), u=(-.12, -.40, .88), f=(0, -.88, -.42), lg=(.40, .50, .56), ls=(-.3, .3, 1.), rod=-1.); LOW = KN.copy(); LOW[0] += .16; LOW[9] += .18; LOW[21] -= .03
    play_('die', 3.0, [(0, N), (.26, pose_(-.20, .14, .05, (0, -.05, -.06), (-.04, .06, 0), (-.10, -.2, .08), (.08, .08, 0, 0), (.09, -.18, .02, .25), at=(-.50, 1.10, .20), u=(-.55, .75, .05), lg=(.50, 1.12, .20), rod=1.4)), (.64, pose_(.16, -.05, -.03, (0, -.14, -.02), (0, 0, 0), (.10, .1, .08), (.09, .18, .01, 0), (.09, -.24, .02, .45), at=(-.44, .86, .44), u=(-.35, .30, .80), f=(0, -.7, .3), lg=(.42, .80, .36), rod=.2)), (1.2, KN), (1.5, LOW), (1.75, LOW), (3.0, LOW)])
    lights = [dict(bone='chest', off=[0, .15 * k, -.40 * k], col='ff8a2a', range=3.6, power=1.0), dict(bone='cot2', off=[0, .95 * k, 0], col='a8d8ff', range=3.4, power=.9)]
    return finish('trum_07', sk, M, C, ('b5683a', '4f9a86', '5a3823', 'ff8a2a', 'a8d8ff', '5b5c63'), sk.meta['speed'], 4.2, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, feet=['footL', 'footR', 'toeL', 'toeR']))
