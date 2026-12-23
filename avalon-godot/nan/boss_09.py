"""Boss 9, the Ash Dragon of the sleeping mountain: a fire that has almost gone out, under a crust of cinders.
Nine plates still glow on its back, and where the tenth stood there is only a socket; its right horn is broken off, and over the left one hangs a king's crown, with nobody under it."""
from bosses import *
from beasts import _orb, Quad, horn
from moves import kf, wave, pulse

CRUST, COAL, ASH, FIRE, HOT, BONE_, GOLD_ = hexc('4a4442'), hexc('1d1a1c'), hexc('a39c94'), hexc('ff5a1e'), hexc('ffc45a'), hexc('8c7f6d'), hexc('d3a24a')
NN, NT, NG = 5, 10, 4          # joints of the neck and of the tail, fingers of a wing
def mix(a, b, k): k = np.clip(np.asarray(k, float), 0, 1)[..., None]; return np.asarray(a) * (1 - k) + np.asarray(b) * k
NECK = [(0, 1.92, .78), (0, 2.25, 1.05), (0, 2.62, 1.18), (0, 2.98, 1.22), (0, 3.28, 1.32)]; HEAD = A(0, 3.48, 1.52); DOWN = .34
TAIL = [(0, y, -1.12 - .37 * i) for i, y in enumerate((1.60, 1.38, 1.10, .80, .54, .36, .25, .20, .17, .15, .14))]
W1, W2, W3 = A(.26, 2.02, .35), A(.85, 2.75, -.15), A(1.10, 3.55, .10)
FD = [(.30, -.70, -.66), (.12, -.80, -.62), (-.04, -.86, -.52), (-.24, -.90, -.36)]; FL = (2.45, 2.35, 2.05, 1.65)


def crust(p, seed=0., heat=.9, low=0., f=2.6):
    """Cinder skin: coal in the hollows, pale ash on whatever looks up, fire in the cracks."""
    n = fbm(p.v * 1. + seed, 3.4); p.col = mix(mix(CRUST, COAL, smooth(.40, .68, n)), ASH, smooth(.35, .95, p.n[:, 1]) * smooth(.38, .62, fbm(p.v + 7 + seed, 5.)) * .75) * (.75 + .5 * fbm(p.v, 16.)[:, None])
    c = np.clip(cracks(p.v, f, .040, seed) * (.35 + .65 * smooth(.2, -.6, p.n[:, 1]) + low), 0, 1) * heat; p.col = mix(p.col, mix(FIRE, HOT, c), c); p.glow = c; return p


class Dragon(Quad):
    """Four legs, a long neck, a long tail, two wings."""
    def __init__(s, J, r):
        s.J = J = {k: A(*v) for k, v in J.items()}; s.p = ''; s.r = r; sk = s.sk = Skel(); s.M = Model(sk); sk.add('root', None, (0, 0, 0)); sk.add('hips', 'root', J['hips'], J['spine'], r['hips']); sk.add('spine', 'hips', J['spine'], J['chest'], r['belly']); sk.add('chest', 'spine', J['chest'], NECK[0], r['chest'])
        for i in range(NN): sk.add('co%d' % i, 'chest' if i == 0 else 'co%d' % (i - 1), NECK[i], NECK[i + 1] if i + 1 < NN else HEAD, .27 - .026 * i)
        R = rot((1, 0, 0), DOWN); sk.add('head', 'co%d' % (NN - 1), HEAD, HEAD + R @ A(0, 0, .75), .17); sk.add('jaw', 'head', HEAD + R @ A(0, -.10, .02), HEAD + R @ A(0, -.13, .66), .08)
        for i in range(NT): sk.add('duoi%d' % i, 'hips' if i == 0 else 'duoi%d' % (i - 1), TAIL[i], TAIL[i + 1], .28 - .025 * i)
        for S, g in (('L', 1), ('R', -1)):
            m = A(g, 1, 1)
            for a, b, c, w, w2 in (('scap', 'chest', 'arm', 'scap', 'arm'), ('arm', 'scap' + S, 'fore', 'arm', 'fore'), ('fore', 'arm' + S, 'paw', 'fore', 'paw'), ('paw', 'fore' + S, 'toe', 'paw', 'paw'), ('thigh', 'hips', 'shin', 'thigh', 'shin'), ('shin', 'thigh' + S, 'hock', 'shin', 'hock'), ('hock', 'shin' + S, 'hpaw', 'hock', 'hock'), ('hpaw', 'hock' + S, 'htoe', 'hpaw', 'hpaw')): sk.add(a + S, b, J[a] * m, J[c] * m, r[w], r[w2])
            sk.add('canhA' + S, 'chest', W1 * m, W2 * m, .10); sk.add('canhB' + S, 'canhA' + S, W2 * m, W3 * m, .08)
            for i in range(NG): sk.add('gio%d%s' % (i, S), 'canhB' + S, W3 * m, (W3 + unit(A(*FD[i])) * FL[i]) * m, .04)
        sk.meta = dict(speed={})
    TR = property(lambda s: ['hips', 'spine', 'chest'] + ['co%d' % i for i in range(NN)])

    def fleg(s, p, S, x=0., y=0., z=0., pitch=0.): return super().fleg(p, S, x, y + .22 * max(-pitch, 0.), z, pitch)      # a paw that lifts its toes stands on its heel, not in the ground

    def hleg(s, p, S, x=0., y=0., z=0., pitch=0.):
        """As in Quad, but the leg may fold up quite small: this one crouches and lies down."""
        g = 1 if S == 'L' else -1; m = A(g, 1, 1); a = [q + S for q in ('thigh', 'shin', 'hock', 'hpaw')]; J = s.J; b = (J['htoe'] - J['hpaw']) * m; R = eul(pitch); f = J['hpaw'] * m + A(g * x, y + .22 * max(-pitch, 0.), z); f = f + (b - R @ b if pitch > 0 else 0); h = f - R @ ((J['hpaw'] - J['hock']) * m); o = p.glob(a[0])[1]; u = h - o; h = o + u * max(1., .34 * (np.linalg.norm(J['shin'] - J['thigh']) + np.linalg.norm(J['hock'] - J['shin'])) / np.linalg.norm(u)); p.limb(a[0], a[1], a[2], h, (g * .12, 0, 1), (0, 0, 1), R)
        if pitch > 0: p.turn(a[3], -pitch * .8)
        return p

    def body(s, p, y=0., z=0., pitch=0., bend=0., side=0., roll=0., neck=0., head=0., turn=0., jaw=0., x=0., c=None):
        """neck, c: how far the lower and the upper joints of the neck go down; head: how far the head looks down, whatever the neck does."""
        c = neck * -.35 if c is None else c; p.move('hips', x, y, z); p.turn('hips', pitch - bend * .5, side * .5, roll); p.turn('spine', bend * .5, side * .3, -roll * .3); p.turn('chest', bend * .5, side * .3, -roll * .4); w = (.55, .28, .17, 0, 0); w2 = (0, 0, .2, .4, .4); tot = pitch + bend * .5
        for i in range(NN): d = neck * w[i] + c * w2[i] - (pitch + bend * .5) * (.5 if i < 2 else 0); tot += d; p.turn('co%d' % i, d, turn * (.12 + .03 * i), 0)
        p.turn('head', head - tot, turn * .10, 0); p.turn('jaw', jaw)
        return p


@boss
def trum_09():
    J = dict(hips=(0, 1.62, -.85), spine=(0, 1.66, -.30), chest=(0, 1.66, .30), scap=(.34, 1.85, .42), arm=(.50, 1.42, .50), fore=(.60, .80, .30), paw=(.58, .20, .54), toe=(.60, .07, .82), thigh=(.36, 1.52, -.85), shin=(.56, .98, -.50), hock=(.54, .50, -1.00), hpaw=(.56, .15, -.86), htoe=(.58, .06, -.58))
    r = dict(hips=.36, belly=.42, chest=.46, scap=.22, arm=.17, fore=.12, paw=.10, thigh=.28, shin=.17, hock=.10, hpaw=.10); D = Dragon(J, r); J, sk, M = D.J, D.sk, D.M; g = np.random.default_rng(9)
    # ---- trunk, legs and neck out of one piece of clay
    c = Clay((-1.02, -.01, -1.62), (1.02, 3.66, 1.86), .0185); c.ball((0, 1.66, .28), (.47, .50, .60), 0); c.ball((0, 1.55, -.28), (.40, .42, .62), .20); c.ball((0, 1.60, -.86), (.37, .37, .46), .18); c.path([A(0, 1.80, .55)] + [A(*q) for q in NECK] + [HEAD], [.40, .33, .27, .235, .205, .185, .165], .16, flat=(.90, 1, 1)); c.cone((0, 1.60, -1.0), (0, 1.36, -1.52), .31, .25, .15)
    c.path([J['scap'] + A(0, .02, 0), J['arm'], (J['arm'] + J['fore']) / 2, J['fore'], (J['fore'] + J['paw']) / 2, J['paw']], [.25, .20, .155, .125, .095, .110], .09, sym=True); c.path([J['thigh'] + A(.02, .02, .05), J['shin'], (J['shin'] + J['hock']) / 2, J['hock'], J['hpaw']], [.34, .20, .125, .090, .105], .10, sym=True); c.ball(J['thigh'] + A(.06, -.12, .14), (.20, .34, .30), .10, sym=True)
    toes = []
    for P0, P1 in ((J['paw'], J['toe']), (J['hpaw'], J['htoe'])):
        for dx in (-.15, 0, .15): e = A(P1[0] + dx, .062, P1[2] - abs(dx) * .35); c.path([P0 + A(dx * .3, -.03, .02), (P0 + e) / 2 + A(dx * .15, .035, 0), e], [.075, .062, .052], .035, sym=True); toes.append((P0 is J['paw'], e))
    for i in range(9): z = .62 - .17 * i; c.path(curve([(.10, 2.06 - .02 * i, z), (.44 - .012 * i, 1.72, z - .05), (.20, 1.22 + .012 * i, z)], 10), [.022] * 10, .05, sym=True)       # ribs that show
    hewn(c, .022, 2.6, .020, 2.6, .04, 9.); p = c.part(34000, stuff=STONE); crust(p, 9.); th = smooth(-.1, .8, -p.n[:, 1] + .3 * p.n[:, 2]) * smooth(1.2, 2.2, p.v[:, 1]) * smooth(.4, .9, p.v[:, 2]); M.add(p, D.TR + sum([list(a) for S in 'LR' for a in D.legs(S)], []), eps=.05, soft=14)
    for fore, e in toes: M.add(horn([e + A(0, .005, .020), e + A(0, .022, .115), e + A(0, -.052, .200)], .042, 10, 8, col=COAL * 1.6, slot=0), ('pawL' if fore else 'hpawL'), soft=0, mirror=True)
    # ---- belly plates, one behind another, light between them
    for i in range(15):
        if i < 6: t = i / 6 * (NN); a, f_ = int(t), t - int(t); Q = [A(*q) for q in NECK] + [HEAD]; o = Q[a] * (1 - f_) + Q[a + 1] * f_; ax = unit(Q[a + 1] - Q[a]); w = .20 - .014 * i; fr = unit(A(0, -ax[2], ax[1])); fr = fr if fr[2] > 0 else -fr; rr = (.30 - .025 * i); b = 'co%d' % a
        else: j = i - 6; o = A(0, 1.60, .52 - .19 * j); ax = A(0, 0, 1); w = .26 - .012 * j; fr = A(0, -1, 0); rr = .47 - .015 * j; b = 'chest' if o[2] > .1 else ('spine' if o[2] > -.55 else 'hips')
        x = np.linspace(-1, 1, 9); G = np.stack([np.stack([x * w, 0 * x, 0 * x], 1) + o + fr * (rr + .010 + .020 * v - .16 * w * x[:, None] ** 2 * 2.2) - ax * (v - .5) * .24 for v in np.linspace(0, 1, 5)]); q = sheet(G, .030, fr, stuff=STONE, col=CRUST); v = np.clip((o - q.v) @ ax / .24 + .5, 0, 1); q.col = mix(mix(BONE_ * .55, CRUST, .5 * fbm(q.v, 7.)), FIRE, smooth(.82, 1., v) * .9); q.glow = smooth(.82, 1., v) * .8; M.add(q, b, soft=0)
    # ---- tail: rings that grow thin, spikes on both sides, a clinker at the end
    pts = np.array([(0, 1.62, -.90)] + TAIL); n = 74; q = curve(pts, n); t = np.linspace(0, 1, n); rad = (.30 * (1 - t) ** .85 + .045) * (1 + .05 * np.sin(t * 118)); tb = tube(q, np.stack([rad, rad * .92], 1), 16, ref=(0, 1, 0), stuff=STONE, col=CRUST); crust(tb, 4., .9, 0.); ch = ['duoi%d' % i for i in range(NT)]; far_ = lambda v: np.clip((-1.12 - v[:, 2]) / (.37 * NT), 0, .9999); wt = lambda z_: 'duoi%d' % int(np.clip((-1.12 - z_) / .37, 0, NT - 1))
    W = np.zeros((len(tb.v), len(sk.names))); x = far_(tb.v) * NT - .5; i0 = np.clip(np.floor(x).astype(int), -1, NT - 1); f_ = smooth(0, 1, x - i0); ids = np.array([sk.i('hips')] + [sk.i(b) for b in ch]); N_ = np.arange(len(tb.v)); np.add.at(W, (N_, ids[i0 + 1]), 1 - f_); np.add.at(W, (N_, ids[np.minimum(i0 + 2, NT)]), f_); M.add(tb, w=W)
    for i in range(4, n - 4, 5):
        o, k_ = q[i], rad[i]; L = .30 * (1 - t[i]) + .09
        for e in (1, -1): M.add(horn([o + A(e * k_ * .75, k_ * .30, 0), o + A(e * (k_ + L * .55), k_ * .5, -L * .5), o + A(e * (k_ + L * .7), k_ * .55, -L * 1.15)], .035 * (1.2 - t[i]) + .008, 9, 7, col=BONE_ * .7, slot=0), wt(o[2]) if o[2] < -1.12 else 'hips', soft=0)
    e = A(*TAIL[-1]); M.add(join([crystal(e + A(0, .01, .10), d, l_, .055, 5, i, stuff=STONE, col=COAL * 1.5) for i, (d, l_) in enumerate((((0, .1, -1), .52), ((.7, .25, -1), .34), ((-.7, .25, -1), .34), ((0, .8, -.9), .30)))]), 'duoi%d' % (NT - 1), soft=0)
    # ---- nine plates that glow, and the socket of the tenth
    sp = curve([HEAD + A(0, .05, -.16)] + [A(*NECK[i]) + A(0, .19 + .02 * (4 - i), -.20 - .012 * (4 - i)) for i in (3, 1)] + [A(0, 2.17, .30), A(0, 2.04, -.35), A(0, 1.93, -.95), A(*TAIL[1]) + A(0, .22, 0)], 200); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))]; near = lambda o: (lambda B: B[int(np.argmin([np.linalg.norm(o - (sk.at(b) + b2) / 2) for b, b2 in B2]))])([b for b, _ in B2]); C_ = [A(*q) for q in NECK] + [HEAD]; B2 = [('co%d' % i, C_[i + 1]) for i in range(NN)] + [('chest', C_[0]), ('spine', J['chest']), ('hips', J['spine']), ('duoi0', A(*TAIL[1]))]
    for i in range(10):
        o = A(*[np.interp((.05 + .92 * i / 9) * s_[-1], s_, sp[:, j]) for j in range(3)]); k0 = int(np.interp((.05 + .92 * i / 9) * s_[-1], s_, np.arange(200))); ax = unit(sp[min(k0 + 3, 199)] - sp[max(k0 - 3, 0)]); up_ = unit(np.cross(np.cross(ax, A(0, .85, -.55)), ax)); hgt = (.26, .34, .44, .58, .74, .84, .76, .58, .42, .30)[i]
        if i == 6: M.add(join([_orb(o - up_ * .02, .13, 12, (1., .42, 1.25), stuff=STONE, col=COAL)] + [crystal(o + ax * np.cos(a_) * .12 + A(1, 0, 0) * np.sin(a_) * .09 - up_ * .05, up_ + .5 * (ax * np.cos(a_) + A(1, 0, 0) * np.sin(a_)), .10 + .06 * (j % 3), .035, 5, j, stuff=STONE, col=COAL * 1.8) for j, a_ in enumerate(np.arange(8) / 8 * TAU)]), near(o), soft=0); continue
        out = np.array([(-.42, -.10), (-.34, .35), (-.02, .72), (.30, 1.), (.34, .62), (.52, .40), (.40, -.10)]) * [hgt * .62, hgt]; prof = curve(np.c_[out, np.zeros(len(out))], 40)[:, :2]; m_ = prof.mean(0); G = np.stack([m_ + (prof - m_) * w for w in (0.02, .35, .7, 1.)]); th = np.array([.060, .050, .032, .006])
        for sd in (1, -1): V = o + ax * G[..., :1] + up_ * G[..., 1:2] + A(1, 0, 0) * (sd * th[:, None, None]); q = sheet(V, .004, (sd, 0, 0), hem=False, stuff=STONE, col=COAL); y_ = np.clip((q.v - o) @ up_ / hgt, 0, 1); ed = np.tile(np.repeat(np.array([0, 0, .45, 1.]), 40), 2); c_ = np.maximum(cracks(q.v, 6., .05, i), ed * .9) * (.35 + .65 * y_); q.col = mix(COAL * 1.4, mix(FIRE, HOT, y_), c_); q.glow = c_; M.add(q, near(o), soft=0)
    # ---- the head, made level and then tipped down
    R = rot((1, 0, 0), DOWN); put = lambda q, b='head': M.add(q.map(R, HEAD), b, soft=0); hc = Clay((-.36, -.30, -.34), (.36, .36, .92), .0090); hc.path([(0, .00, -.16), (0, .045, .12), (0, .020, .42), (0, -.005, .72)], [.185, .175, .122, .088], .06, flat=(1.02, .86, 1)); hc.path([(.085, .150, -.14), (.135, .155, .08), (.115, .110, .25), (.060, .085, .40)], [.050, .058, .046, .026], .035, sym=True); hc.ball((.048, .070, .72), (.042, .040, .055), .03, sym=True); hc.ball((.150, .000, .00), (.060, .085, .14), .05, sym=True); hc.path([(0, .13, .18), (0, .100, .42), (0, .085, .62)], [.028, .024, .02], .03); hc.ball((.150, .078, .205), (.055, .036, .055), .015, '-', sym=True); hc.ball((.052, .082, .775), (.018, .016, .03), .008, '-', sym=True)
    y = hc.grid()[1]; z = hc.grid()[2]; hc.d = np.where(z > .02, np.maximum(hc.d, np.float32(-.050 - y)), hc.d); hewn(hc, .008, 6., .009, 5., .04, 2.); p = hc.part(15000, stuff=STONE); crust(p, 2., .85, 0., 4.6); put(p)
    jc = Clay((-.28, -.30, -.12), (.28, .02, .80), .0085); jc.path([(0, -.115, -.02), (0, -.140, .28), (0, -.118, .66)], [.150, .115, .076], .05, flat=(1.05, .60, 1)); jc.d = np.maximum(jc.d, np.float32(jc.grid()[1] + .072)); jc.path([(0, -.17, .40), (0, -.24, .36)], [.03, .008], .02); hewn(jc, .007, 6., .008, 5., .04, 3.); p = jc.part(6000, stuff=STONE); crust(p, 5., .85, .2, 4.6); put(p, 'jaw')
    put(join([_orb((e * .152, .082, .205), .036, 12, (.7, .8, 1.15), stuff=GLOW, col=HOT, glow=1.) for e in (1, -1)])); put(_orb((0, -.065, .16), .085, 14, (1.15, .30, 2.6), stuff=GLOW, col=FIRE, glow=1.))
    tt = np.linspace(.12, .74, 11); wd = lambda z_, a, b: a + (b - a) * (z_ - .1) / .65; put(join([horn([(e * wd(z_, .140, .066), -.045, z_), (e * wd(z_, .143, .068), -.085 - l_ * .3, z_ + .006), (e * wd(z_, .132, .06), -.055 - l_, z_ - .010)], .016, 7, 6, col=BONE_ * 1.3, slot=0) for e in (1, -1) for z_, l_ in zip(tt, (.05, .06, .05, .08, .05, .06, .055, .05, .12, .07, .08))])); put(join([horn([(e * wd(z_, .120, .056), -.085, z_ - .02), (e * wd(z_, .124, .058), -.050, z_ - .02), (e * wd(z_, .115, .052), -.070 + l_, z_ - .03)], .014, 7, 6, col=BONE_ * 1.3, slot=0) for e in (1, -1) for z_, l_ in zip(tt[:-1] + .03, (.05, .06, .05, .06, .05, .06, .05, .08, .10, .06))]), 'jaw')
    big = [(.105, .150, -.10), (.210, .330, -.34), (.300, .420, -.66), (.310, .610, -.98)]; hs = [horn(big, .072, 26, 10, .05, col=BONE_ * .8, slot=0)]
    stub = curve([(-a, b, c_) for a, b, c_ in big], 26)[:11]; hs += [tube(stub, .072 * (1 - (np.arange(11) / 25) ** 1.5), 10, stuff=BONE, col=BONE_ * .7)] + [crystal(stub[-1] - unit(stub[-1] - stub[-2]) * .02 + A(g.normal() * .02, g.normal() * .02, 0), stub[-1] - stub[-2] + g.normal(size=3) * .015, .05 + .05 * g.random(), .020, 5, j, stuff=BONE, col=BONE_ * 1.1) for j in range(6)]
    for e in (1, -1): hs += [horn([(e * .165, .03 - .055 * j, -.06 - .02 * j), (e * (.27 - .02 * j), .03 - .075 * j, -.22), (e * (.30 - .03 * j), .06 - .09 * j, -.42 + .05 * j)], .034 - .005 * j, 10, 7, col=BONE_ * .7, slot=0) for j in range(3)] + [horn([(e * .11, .195, .10 - .10 * j), (e * .14, .27, .02 - .10 * j), (e * .15, .31, -.08 - .10 * j)], .020, 8, 6, col=BONE_ * .7, slot=0) for j in range(2)]
    put(join(hs)); hp = curve(big, 40); o = hp[24]; ax = unit(hp[26] - hp[22]); X = frame(unit(ax + A(.25, .35, .15))); a = np.arange(28) / 28 * TAU; cr = 0.150      # the crown rests on the horn, askew
    ring = lambda r_, z_: (np.cos(a)[:, None] * X[:, 0] + np.sin(a)[:, None] * X[:, 1]) * r_ + o + X[:, 2] * z_ - A(0, .085, 0); put(join([tube(ring(cr, 0), np.tile([.008, .034], (28, 1)), 8, closed=True, ref=X[:, 2] if False else ring(cr, 0) - ring(cr, 0).mean(0), stuff=METAL, col=GOLD_), tube(ring(cr * 1.02, -.030), .009, 6, closed=True, stuff=METAL, col=GOLD_), tube(ring(cr * 1.02, .030), .009, 6, closed=True, stuff=METAL, col=GOLD_)] + [horn([ring(cr, .02)[i], ring(cr * 1.05, .085)[i], ring(cr * 1.06, .13 + .05 * (i % 8 == 0))[i]], .020, 6, 6, col=GOLD_, slot=0, stuff=METAL) for i in range(0, 28, 4)] + [_orb(ring(cr * 1.05, 0)[i], .017, 8, (1, 1, 1), stuff=GLOW, col=hexc('c02030'), glow=.5) for i in range(2, 28, 4)]))
    # ---- wings: two bones, four fingers, a burnt sail between them that has holes at its hem
    F_ = [unit(A(*f)) for f in FD]; arm = [tube([W1 - A(.10, .10, 0), W1, (W1 + W2) / 2, W2], [.15, .125, .085, .085], 12, n=12, stuff=STONE, col=CRUST), tube([W2, (W2 + W3) / 2, W3], [.085, .060, .070], 12, n=10, stuff=STONE, col=CRUST), _orb(W2, .095, 12, (1, 1, 1), stuff=STONE, col=CRUST), horn([W2, W2 + A(.04, .06, -.14), W2 + A(.02, .14, -.30)], .045, 10, 8, col=BONE_ * .8, slot=0)]; [crust(q, 3.) for q in arm[:3]]; M.add(arm[0], ['chest', 'canhAL'], eps=.05, soft=6, mirror=True); M.add(join(arm[2:]), 'canhAL', soft=0, mirror=True); M.add(join([arm[1], crust(_orb(W3, .085, 12, (1, 1, 1), stuff=STONE, col=CRUST), 6.), horn([W3, W3 + A(.02, .16, .06), W3 + A(.10, .32, .20)], .050, 12, 8, col=BONE_, slot=0), horn([W3, W3 + A(-.06, .12, .10), W3 + A(-.06, .20, .22)], .035, 10, 8, col=BONE_, slot=0)]), 'canhBL', soft=0, mirror=True)
    for i in range(NG): q = tube([W3, W3 + F_[i] * FL[i] * .5 + A(.03, 0, .02), W3 + F_[i] * FL[i]], [.050, .032, .010], 8, n=16, stuff=STONE, col=CRUST); crust(q, i, .7); M.add(q, 'gio%dL' % i, soft=0, mirror=True)
    nc, nr = 8, 20; tv = np.linspace(0, 1, nr)
    def sail(lines, bones, seed):
        """The skin between fingers: lines[j](t) is a point on the j-th edge, bones[j](t) the bones that hold it."""
        gg = np.random.default_rng(seed); G, W = [], []; K = len(lines) - 1; U = np.linspace(0, K, K * nc + 1)
        for v in tv:
            row, wr = [], []
            for u in U:
                j = min(int(u), K - 1); f = u - j; hem = 1 - .20 * np.sin(PI * f) ** .7 - .10 * abs(np.sin(u * 9.7 + seed)) * np.sin(PI * f); t_ = v * hem; a, b = lines[j](t_), lines[j + 1](t_); nn = np.cross(b - a, A(0, -1, -.4)); row.append(a * (1 - f) + b * f + unit(nn + 1e-9) * .09 * np.sin(PI * f) * np.sin(PI * min(v * .8 + .1, 1)) * np.linalg.norm(b - a)); w = np.zeros(len(sk.names))
                for ff, bb in ((1 - f, bones[j](t_)), (f, bones[j + 1](t_))):
                    for nme, ww in bb: w[sk.i(nme)] += ff * ww
                wr.append(w)
            G.append(row); W.append(wr)
        G, W = np.array(G), np.array(W); q = sheet(G, .012, (.6, 0, -1), stuff=CLOTH, col=COAL, hem=False); W = np.tile(W.reshape(-1, W.shape[-1]), (2, 1)); T = np.tile(np.repeat(tv, len(U)), 2); fu = np.tile(np.abs((U % 1) - .5) * 2, nr * 2); n_ = fbm(q.v, 4.); q.col = mix(mix(hexc('5a231c'), COAL, .25 + .9 * n_ + .25 * fu), CRUST * 1.2, smooth(.93, 1., fu) * .8); hot = smooth(.86, 1., T) * smooth(.35, .65, fbm(q.v, 7.)) + .55 * cracks(q.v, 2.4, .022, seed) * smooth(.25, .8, T); q.col = mix(q.col, mix(FIRE, HOT, hot * .6), hot); q.glow = np.clip(hot, 0, 1) * .9; M.add(q, w=W, mirror=True)
    fl = lambda i: (lambda t: W3 + F_[i] * FL[i] * t); fb = lambda i: (lambda t: [('gio%dL' % i, 1.)]); sail([fl(i) for i in range(NG)], [fb(i) for i in range(NG)], 3)
    side = [(0, W3), (.30, W2), (.55, W1 + A(.02, .02, -.10)), (1., A(.34, 1.66, -.92))]; line = lambda t: A(*[np.interp(t, [q[0] for q in side], [q[1][j] for q in side]) for j in range(3)])
    def hold(t): k_ = np.interp(t, [0, .30, .55, 1.], [0, 1, 2, 3]); nm = ('canhBL', 'canhAL', 'chest', 'hips'); i = min(int(k_), 2); return [(nm[i], 1 - (k_ - i)), (nm[i + 1], k_ - i)]
    sail([fl(NG - 1), line], [fb(NG - 1), hold], 5)
    return motion(D, sk, M)


def pose_(y=0., z=0., pitch=0., bend=0., side=0., roll=0., neck=0., c=0., head=0., turn=0., jaw=.06, op=.0, flap=0., sweep=0., tl=.0, tw=.16, F=(0, 0, 0, 0), Fr=(0, 0, 0, 0), H=(0, 0, 0, 0), Hr=(0, 0, 0, 0)):
    """op: how far the wings open; flap: up; sweep: forward; tl: the tail lifts; tw: how it lies to one side."""
    return np.array([y, z, pitch, bend, side, roll, neck, c, head, turn, jaw, op, flap, sweep, tl, tw, *F, *H, *Fr, *Hr], float)


def motion(D, sk, M):
    C = Clips(sk); TAIL_ = [A(*q) for q in TAIL]; LIE = [.30 * (1 - i / NT) ** .85 + .085 for i in range(NT + 1)]      # LIE: the middle of the tail above the ground where it lies

    def rest(p, t, op, flap, sweep, tl, tw, lag=0., sway=.05):
        for S, g in (('L', 1), ('R', -1)):
            p.R['canhA' + S] = rot((0, 1, 0), -g * sweep) @ rot((0, 0, 1), g * (-.38 * op + flap)); p.R['canhB' + S] = rot((0, 0, 1), g * (-.52 * op + .30 * flap + .20 * lag))
            for i in range(NG): p.R['gio%d%s' % (i, S)] = rot((0, 0, 1), g * (.88 * op + op * (1.12 - .36 * i) + (.35 - .05 * i) * lag + .012 * np.sin(TAU * t + i)))
        o = p.glob('duoi0')[1]; y0, y, yaw = o[1], o[1], 0.      # the tail finds its own height: whatever the back does, it comes down to the ground and lies on it
        for i in range(NT):
            f = i / (NT - 1); v = TAIL_[i + 1] - TAIL_[i]; L = np.linalg.norm(v); k_ = (TAIL_[i + 1][1] - TAIL_[-1][1]) / (TAIL_[0][1] - TAIL_[-1][1]); aim_y = LIE[i + 1] + max(y0 - LIE[i + 1], 0) * k_ + tl * .55 * np.sin(PI * min(f * 1.15, 1.)) ** 1.5; e = np.arcsin(np.clip((aim_y - y) / L, -.93, .93)); y += L * np.sin(e)
            yaw += tw * np.sin(PI * (.25 + 1.2 * f)) * 1.1 + sway * np.sin(TAU * (t - .09 * i)) * (.4 + f); p.face('duoi%d' % i, rot((0, 1, 0), yaw) @ rot((1, 0, 0), e - np.arcsin(v[1] / L)))
        return p

    def show(v, t=0., lag=0.):
        p = Pose(sk); D.body(p, v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[8], v[9], v[10], 0., v[7])
        for i, S in enumerate('LR'): D.fleg(p, S, *v[16 + 8 * i:20 + 8 * i]); D.hleg(p, S, *v[20 + 8 * i:24 + 8 * i])
        return rest(p, t, *v[11:16], lag)

    def play_(name, secs, keys, marks=None, more=None):
        T = [q / secs for q, _ in keys]; K = [v for _, v in keys]

        def fn(t): v = kf(t, T, K).copy(); lag = more(v, t * secs) if more else 0.; return show(v, t, lag)
        C.bake(name, fn, secs, False, marks=marks)
    N = pose_()

    def idle(t): b = wave(t); s_ = wave(t, 1, .2); return show(pose_(y=-.012 * b, bend=.02 * b, neck=.05 + .05 * b, c=-.04 * b, head=.05 + .03 * s_, turn=.22 * wave(t, 1, .35), jaw=.07 + .05 * b, op=.05 + .05 * b, flap=.03 * s_), t)
    C.bake('idle', idle, 5.0)
    wv, wT, wd = 1.4, 1.5, .62; C.bake('walk', lambda t: rest(D.go(t, wv * wT * wd, .16, wd, (0., .25, .5, .75), .28, .020, neck=.45, nod=.04, low=-.05), t, .06 + .03 * wave(t, 2), .02 * wave(t, 2), 0., .0, .10, 0., .07), wT)
    rv, rT, rd = 4.8, .60, .36; C.bake('run', lambda t: rest(D.go(t, rv * rT * rd, .26, rd, (0., .5, .5, 0.), .20, .05, 1., .95, .03, bend=.08, pitch=.04, low=-.16), t, .30 + .05 * wave(t, 1), .10 * wave(t, 1, .1), -.35, .5, .04, 0., .05), rT); sk.meta['speed'] = dict(walk=wv, run=rv)
    ST = dict(F=(.06, 0, .14, 0), Fr=(.06, 0, .10, 0), H=(.05, 0, -.10, 0), Hr=(.05, 0, -.14, 0))
    # ---- spell 1, Hoa Tuc Tan The: the breath is drawn, the neck comes down, the head sweeps from its right to its left with the fire
    br = lambda tn, y_=0.: pose_(-.16 + y_, .16, .08, 0, tn * .10, -tn * .03, 1.05, -.10, .02, tn, .62, .62, .10, .10, .5, -.10, **ST)
    play_('attack1', 2.55, [(0, N), (.45, pose_(.03, -.12, -.08, -.10, 0, 0, -.30, .30, -.10, -.10, .10, .30, .20, 0, .2, .10, **ST)), (.78, pose_(.05, -.18, -.12, -.14, -.05, 0, -.42, .62, .05, -.42, .16, .48, .34, 0, .3, .05, **ST)), (1.05, br(-.95)), (1.22, br(-.48, -.02)), (1.38, br(0., -.02)), (1.55, br(.48, -.02)), (1.71, br(.95)), (1.84, br(1.02)), (2.15, pose_(-.06, .04, .02, 0, 0, 0, .50, -.10, .05, .40, .15, .30, .05, 0, .2, .08, **ST)), (2.55, N)], dict(strike=1.05, strike2=1.22, strike3=1.38, strike4=1.55, strike5=1.71))
    # ---- spell 2, Mua Tro Sao: head to the sky, the wings beat at every other star
    def beat(v, s):
        w = smooth(.62, .84, s) * (1 - smooth(2.12, 2.42, s)); ph = TAU * (s - 1.05) / .34; v[12] += w * .36 * np.cos(ph + PI); v[0] += w * .035 * np.cos(ph + 2.2); return w * .8 * np.cos(ph + PI - .9)      # lowest at 1.05, 1.39, 1.73, 2.07
    sky = lambda e: pose_(.04, -.12, -.16, -.10, 0, 0, -.40, -.62, -1.02 - .05 * e, .10 * e, .66, 1.0, .12, .06, .5, .08, F=(.10, 0, .10, 0), Fr=(.10, 0, .06, 0), H=(.07, 0, .02, 0), Hr=(.07, 0, -.04, 0))
    play_('attack2', 2.95, [(0, N), (.42, pose_(-.16, .02, .06, .06, 0, 0, .55, .10, .20, 0, .08, .20, .10, 0, 0., .10, **ST)), (.86, sky(0)), (1.05, sky(0)), (1.40, sky(1)), (1.75, sky(-1)), (2.07, sky(0)), (2.2, sky(0)), (2.6, pose_(-.04, 0, .02, 0, 0, 0, .20, 0, .10, 0, .12, .28, .04, 0, .1, .12, **ST)), (2.95, N)], {'strike' + ('' if i == 0 else str(i + 1)): round(1.05 + .17 * i, 2) for i in range(7)}, beat)
    ro = lambda e_, q: pose_(-.04, .06, -.04, -.04, 0, 0, .35, -.25, -.38 + .04 * q, .22 * e_, .66, .85, .10 + .10 * q, .10, .6, .10, **ST)
    play_('howl', 2.9, [(0, N), (.45, pose_(-.10, -.10, .05, .08, 0, 0, .10, .45, .30, 0, .10, .10, .08, 0, 0, .12, **ST)), (.90, ro(1, 1)), (1.12, ro(-1, 0)), (1.34, ro(1, 1)), (1.56, ro(-1, 0)), (1.80, ro(.4, 1)), (2.35, pose_(-.02, 0, 0, 0, 0, 0, .15, 0, .08, 0, .12, .25, .03, 0, .1, .12, **ST)), (2.9, N)])
    play_('hit', .6, [(0, N), (.14, pose_(-.05, -.10, -.05, -.06, .08, .04, -.25, .10, -.18, .35, .35, .28, .12, 0, .3, .10)), (.6, N)])
    # ---- the forelegs give way first, then the rest; the wings come down like a tent whose poles are drawn; the neck lies along the ground
    DN = dict(F=(.34, 0, .52, 0), Fr=(.34, 0, .44, 0), H=(.30, 0, .30, 0), Hr=(.30, 0, .22, 0)); LO = lambda q: pose_(-1.02, .12, .02, 0, .04, .02, 2.10 + q, -1.20, .02, .30, .16, 1.05, -.02, .0, 0., .14, **DN)
    play_('die', 3.2, [(0, N), (.30, pose_(.02, -.12, -.10, -.08, .06, .03, -.40, .10, -.35, .25, .50, .60, .25, 0, .4, .10)), (.75, pose_(-.45, .05, .10, .04, .04, .04, .40, .10, .10, .15, .40, .75, .25, 0, .3, .12, F=(.24, 0, .36, 0), Fr=(.24, 0, .30, 0), H=(.24, 0, .24, 0), Hr=(.24, 0, .18, 0))), (1.05, pose_(-.80, .10, .05, .02, .04, .03, 1.30, -.60, .06, .24, .28, .95, .10, 0, .1, .13, F=(.33, 0, .50, 0), Fr=(.33, 0, .42, 0), H=(.32, 0, .34, 0), Hr=(.32, 0, .26, 0))), (1.35, LO(-.02)), (1.65, LO(0)), (2.1, LO(0)), (3.2, LO(0))])
    lights = [dict(bone='jaw', off=[0, .05, .45], col='ff6a24', range=3.6, power=1.0), dict(bone='chest', off=[0, .85, 0], col='ff5a1e', range=3.6, power=.8)]
    return finish('trum_09', sk, M, C, ('4a4442', '1d1a1c', 'a39c94', 'ff5a1e', 'ffc45a', 'd3a24a'), sk.meta['speed'], 4.0, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.1, feet=['pawL', 'pawR', 'hpawL', 'hpawR']))
