"""Boss 9, the Ash Dragon of the sleeping mountain: a fire that has almost gone out, under a crust of cinders.
Nine plates still glow on its back, and where the tenth stood there is only a socket; its right horn is broken off, and over the left one hangs a king's crown, with nobody under it."""
from scipy.spatial import cKDTree
from bosses import *
from beasts import _orb, Quad, horn
from moves import kf, wave, pulse

CRUST, COAL, ASH, FIRE, HOT, BONE_, GOLD_ = hexc('4a4442'), hexc('1d1a1c'), hexc('a39c94'), hexc('ff5a1e'), hexc('ffc45a'), hexc('8c7f6d'), hexc('d3a24a')
NN, NT, NG = 5, 10, 4          # joints of the neck and of the tail, fingers of a wing
def mix(a, b, k): k = np.clip(np.asarray(k, float), 0, 1)[..., None]; return np.asarray(a) * (1 - k) + np.asarray(b) * k
NECK = [(0, 1.92, .78), (0, 2.25, 1.05), (0, 2.62, 1.18), (0, 2.98, 1.22), (0, 3.28, 1.32)]; HEAD = A(0, 3.48, 1.52); DOWN = .34
TAIL = [(0, y, -1.12 - .37 * i) for i, y in enumerate((1.60, 1.38, 1.10, .80, .54, .36, .25, .20, .17, .15, .14))]
W1, W2, W3 = A(.26, 2.02, .35), A(.85, 2.75, -.15), A(1.10, 3.55, .10)
FD = [(.30, -.70, -.66), (.12, -.80, -.62), (-.04, -.86, -.52), (-.24, -.90, -.36)]; FL = (2.45, 2.35, 2.05, 1.65); FL0 = FL


def crust(p, seed=0., heat=.9, low=0., f=2.6):
    """Cinder skin: coal in the hollows, pale ash on whatever looks up, fire in the cracks."""
    n = fbm(p.v * 1. + seed, 3.4); p.col = mix(mix(CRUST, COAL, smooth(.40, .68, n)), ASH, smooth(.35, .95, p.n[:, 1]) * smooth(.38, .62, fbm(p.v + 7 + seed, 5.)) * .75) * (.75 + .5 * fbm(p.v, 16.)[:, None])
    c = np.clip(cracks(p.v, f, .040, seed) * (.35 + .65 * smooth(.2, -.6, p.n[:, 1]) + low), 0, 1) * heat; p.col = mix(p.col, mix(FIRE, HOT, c), c); p.glow = c; return p


def ember(h):
    """The colour of the fire in the rock: pale yellow only at the root (0), orange in the middle, dark red at the tip (1)."""
    h = np.clip(np.asarray(h, float), 0, 1); return np.stack([np.interp(h, [0, .13, .42, .72, 1.], c) for c in zip(*[hexc(q) for q in ('ffcf74', 'ff8a1c', 'f2480a', 'b01c06', '5e0a04')])], 1)


def lit(p, k, h, dark=None):
    """Paints a part as near-black rock with fire where k is; h: how far from the root of the fire. BONE, not STONE: STONE is polished like a gem and shines by itself. The shader makes the light five times as strong, so it is kept low here: above that the red turns to pink."""
    k = np.clip(k, 0, 1); d = mix(hexc('150807'), hexc('38110b'), fbm(p.v, 11.)) if dark is None else dark; p.stuff[:] = BONE; p.slot[:] = 0; p.col = mix(d, ember(h), k); p.glow = k * np.interp(h, [0, .2, .6, 1.], [.30, .30, .26, .22]); return p


def shard(o, d, tall, wide, sides=6, seed=0, h0=0., h1=1., nl=20, nu=7):
    """A splinter of rock with the fire inside it: flat dark faces, light along the ridges and in a few cracks."""
    g = np.random.default_rng(seed + 50); R = frame(d); a = np.sort(np.arange(sides) / sides * TAU + g.uniform(-.22, .22, sides)); k = g.uniform(.78, 1.22, sides); knee = g.uniform(.50, .74, sides); lean = A(*g.uniform(-.35, .35, 2) * wide, 0); V, N, F, E = [], [], [], []; y = np.linspace(0, 1, nl); u = np.array([0, .10, .26, .5, .74, .90, 1.]) if nu == 7 else np.linspace(0, 1, nu)
    P = [np.stack([np.cos(a[i]) * wide * k[i] * np.interp(y, [0, knee[i], 1], [.80, 1., .02]), np.sin(a[i]) * wide * k[i] * np.interp(y, [0, knee[i], 1], [.80, 1., .02]), y * tall], 1) + lean * y[:, None] ** 2 for i in range(sides)]
    for i in range(sides):
        a_, b_ = P[i], P[(i + 1) % sides]; G = a_[:, None] * (1 - u)[None, :, None] + b_[:, None] * u[None, :, None]; m_ = G.mean(1); m_[:, 2] = 0; n = unit(np.cross(b_[nl // 3] - a_[nl // 3], a_[nl // 2] - a_[nl // 4])); n = n if n @ (m_[nl // 3] - lean * .1) > 0 else -n; q = G.reshape(-1, 3); e = np.tile(np.minimum(u, 1 - u), nl) * np.repeat(np.linalg.norm(b_ - a_, axis=1), nu); q = q - n * (.05 * wide * grain(q / wide + seed, 1.6, i) * smooth(0, .15 * wide, e))[:, None]
        j = (np.arange(nl - 1)[:, None] * nu + np.arange(nu - 1)).ravel(); F.append(np.concatenate([np.stack([j, j + 1, j + nu], 1), np.stack([j + 1, j + nu + 1, j + nu], 1)]) + len(V) * nl * nu); V.append(q); N.append(np.tile(n, (len(q), 1))); E.append(e)
    V, N, E = np.concatenate(V), np.concatenate(N), np.concatenate(E); p = Part(V, np.concatenate(F), N, stuff=STONE); p = wind(p); h = V[:, 2] / tall
    p.n = unit(p.n * .7 + .3 * (noise(V, 30.)[:, None] - .5)); ridge = smooth(.017, .002, E) * (.45 + .55 * smooth(.35, .6, noise(V + seed, 7.))); vein = cracks(V + seed * 3.1, 3.2, .026, seed) * smooth(.80, .35, h); root = smooth(.30, .14, h + .16 * (noise(V, 12.) - .5)); return lit(p, np.maximum(np.maximum(ridge, vein), root), h0 + (h1 - h0) * h).map(R, o)


class Dragon(Quad):
    """Four legs, a long neck, a long tail, two wings."""
    def __init__(s, J, r, FL=FL):
        s.J = J = {k: A(*v) for k, v in J.items()}; s.p = ''; s.r = r; sk = s.sk = Skel(); s.M = Model(sk); sk.add('root', None, (0, 0, 0)); sk.add('hips', 'root', J['hips'], J['spine'], r['hips']); sk.add('spine', 'hips', J['spine'], J['chest'], r['belly']); sk.add('chest', 'spine', J['chest'], NECK[0], r['chest'])
        for i in range(NN): sk.add('co%d' % i, 'chest' if i == 0 else 'co%d' % (i - 1), NECK[i], NECK[i + 1] if i + 1 < NN else HEAD, .27 - .026 * i)
        R = rot((1, 0, 0), DOWN); sk.add('head', 'co%d' % (NN - 1), HEAD, HEAD + R @ A(0, 0, .75), .17); sk.add('jaw', 'head', HEAD + R @ A(0, -.10, .02), HEAD + R @ A(0, -.13, .66), .08)
        for i in range(NT): sk.add('duoi%d' % i, 'hips' if i == 0 else 'duoi%d' % (i - 1), TAIL[i], TAIL[i + 1], .28 - .025 * i)
        for S, g in (('L', 1), ('R', -1)):
            m = A(g, 1, 1)
            for a, b, c, w, w2 in (('scap', 'chest', 'arm', 'scap', 'arm'), ('arm', 'scap' + S, 'fore', 'arm', 'fore'), ('fore', 'arm' + S, 'paw', 'fore', 'paw'), ('paw', 'fore' + S, 'toe', 'paw', 'paw'), ('thigh', 'hips', 'shin', 'thigh', 'shin'), ('shin', 'thigh' + S, 'hock', 'shin', 'hock'), ('hock', 'shin' + S, 'hpaw', 'hock', 'hock'), ('hpaw', 'hock' + S, 'htoe', 'hpaw', 'hpaw')): sk.add(a + S, b, J[a] * m, J[c] * m, r[w], r[w2])
            sk.add('canhA' + S, 'chest', W1 * m, W2 * m, .10); sk.add('canhB' + S, 'canhA' + S, W2 * m, W3 * m, .08)
            for i in range(NG):
                d_ = unit(A(*FD[i])) * FL[i]
                for k, (q, a_, b_) in enumerate((('', 0, .36), ('b', .36, .70), ('c', .70, 1.))): sk.add('gio%d%s%s' % (i, q, S), 'canhB' + S if k == 0 else 'gio%d%s%s' % (i, ('', 'b')[k - 1], S), (W3 + d_ * a_) * m, (W3 + d_ * b_) * m, .04)
            for i, dx in enumerate((-.15, 0, .15)):
                for nm, b, P0, P1 in (('nf', 'paw', J['paw'], J['toe']), ('nh', 'hpaw', J['hpaw'], J['htoe'])): e = A(P1[0] + dx, .062, P1[2] - abs(dx) * .35); sk.add('%s%d%s' % (nm, i, S), b + S, ((P0 + e) / 2 + A(dx * .15, .035, 0)) * m, e * m, .05)
            H_ = lambda *q: HEAD + R @ A(*q)
            for i in range(3): sk.add('vanh%d%s' % (i, S), 'head', H_(g * .165, .03 - .055 * i, -.06 - .02 * i), H_(g * (.30 - .03 * i), .06 - .09 * i, -.42 + .05 * i), .03)
            sk.add('mat' + S, 'head', H_(g * .152, .082, .205), None, .03)
        sk.add('hong', 'head', H_(0, -.065, .16), None, .05); [sk.add('luoi%d' % (i + 1), 'jaw' if i == 0 else 'luoi%d' % i, H_(0, -.082, .20 + .17 * i), H_(0, -.082, .37 + .17 * i), .03) for i in range(3)]
        sk.meta = dict(speed={})
    def toes(s, S='L'): return ['nf%d%s' % (i, S) for i in range(3)] + ['nh%d%s' % (i, S) for i in range(3)]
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


def scales(M, p, keep, gap, size, seed, dull=1.):
    """Cinder scales laid over a skin, each hinged at its fore edge and held by the bones that hold the skin there."""
    g = np.random.default_rng(seed); q = g.permutation(np.nonzero(keep)[0]); T = cKDTree(p.v[q]); dead = np.zeros(len(q), bool); ok = []
    for i in range(len(q)):
        if not dead[i]: ok.append(q[i]); dead[T.query_ball_point(p.v[q[i]], gap)] = True
    ok = np.array(ok); o, n = p.v[ok], p.n[ok]; Nk = np.array([NECK[0], HEAD]); fl_ = np.tile(A(0, -.15, -1.), (len(ok), 1)); up_ = (smooth(2.0, 2.3, o[:, 1]) * smooth(.45, .75, o[:, 2]))[:, None]; leg = (smooth(1.35, 1.05, o[:, 1]) * smooth(.30, .42, np.abs(o[:, 0])))[:, None]
    fl_ = fl_ * (1 - up_) * (1 - leg) + unit(Nk[0] - Nk[1]) * up_ + A(0, -1, -.1) * leg; fl_ = unit(fl_ - n * (fl_ * n).sum(1, keepdims=True)); sd = np.cross(fl_, n); k = size * g.uniform(.75, 1.25, len(ok)) * (1 - .35 * leg[:, 0]) * (1 - .30 * up_[:, 0])
    y = np.linspace(-1, 1, 3); G = np.stack([np.stack([l_ + 0 * y, y * w_, .10 * (1 - np.abs(y)) + h_ - .10 * y * y], 1) for l_, w_, h_ in ((-.55, .36, -.08), (-.05, .62, .08), (.60, .42, .18), (1.0, .03, .25))]); t = sheet(G, .05, (0, 0, 1), stuff=STONE); m = len(t.v); ex = np.stack([fl_, sd, n], 1); V = (o[:, None] + np.einsum('kj,ijl->ikl', t.v, ex) * k[:, None, None]).reshape(-1, 3); N_ = np.einsum('kj,ijl->ikl', t.n, ex).reshape(-1, 3); F = (t.f[None] + np.arange(len(ok))[:, None, None] * m).reshape(-1, 3)
    z = Part(V, F, N_, stuff=STONE); z = wind(z); a = np.repeat(g.random(len(ok)), m)[:, None]; l_ = np.tile(np.clip((t.v[:, 0] + .55) / 1.55, 0, 1), len(ok)); hot = np.repeat(p.glow[ok], m) * smooth(.55, 0., l_); z.col = (COAL * (1 - a) + CRUST * a) * (.75 + .7 * l_[:, None] ** 2) * dull; z.col = mix(z.col, ASH, smooth(.5, 1., N_[:, 1]) * .5 * smooth(.3, .8, a[:, 0]) * dull); z.col = mix(z.col, FIRE, hot); z.glow = hot * .9; z.edge[:] = l_ * .5; M.add(z, w=np.repeat(p.w[ok], m, 0)); return z


def dragon(name, rage=False):
    """The whole boss. rage: the second body, which comes at the burst of 'phase': the crust has burst open, the wings burn away; the same bones (and some more) and moves."""
    FL = tuple(np.array(FL0) * (1.22 if rage else 1.))
    J = dict(hips=(0, 1.62, -.85), spine=(0, 1.66, -.30), chest=(0, 1.66, .30), scap=(.34, 1.85, .42), arm=(.50, 1.42, .50), fore=(.60, .80, .30), paw=(.58, .20, .54), toe=(.60, .07, .82), thigh=(.36, 1.52, -.85), shin=(.56, .98, -.50), hock=(.54, .50, -1.00), hpaw=(.56, .15, -.86), htoe=(.58, .06, -.58))
    r = dict(hips=.36, belly=.42, chest=.46, scap=.22, arm=.17, fore=.12, paw=.10, thigh=.28, shin=.17, hock=.10, hpaw=.10); D = Dragon(J, r, FL); J, sk, M = D.J, D.sk, D.M; g = np.random.default_rng(9)
    # ---- trunk, legs and neck out of one piece of clay
    c = Clay((-1.02, -.01, -1.62), (1.02, 3.66, 1.86), .0130); c.ball((0, 1.66, .28), (.47, .50, .60), 0); c.ball((0, 1.55, -.28), (.40, .42, .62), .20); c.ball((0, 1.60, -.86), (.37, .37, .46), .18); c.path([A(0, 1.80, .55)] + [A(*q) for q in NECK] + [HEAD], [.40, .33, .27, .235, .205, .185, .165], .16, flat=(.90, 1, 1)); c.cone((0, 1.60, -1.0), (0, 1.36, -1.52), .31, .25, .15)
    c.path([J['scap'] + A(0, .02, 0), J['arm'], (J['arm'] + J['fore']) / 2, J['fore'], (J['fore'] + J['paw']) / 2, J['paw']], [.25, .20, .155, .125, .095, .110], .09, sym=True); c.path([J['thigh'] + A(.02, .02, .05), J['shin'], (J['shin'] + J['hock']) / 2, J['hock'], J['hpaw']], [.34, .20, .125, .090, .105], .10, sym=True); c.ball(J['thigh'] + A(.06, -.12, .14), (.20, .34, .30), .10, sym=True)
    toes = []
    for P0, P1 in ((J['paw'], J['toe']), (J['hpaw'], J['htoe'])):
        for dx in (-.15, 0, .15): e = A(P1[0] + dx, .062, P1[2] - abs(dx) * .35); c.path([P0 + A(dx * .3, -.03, .02), (P0 + e) / 2 + A(dx * .15, .035, 0), e], [.075, .062, .052], .035, sym=True); toes.append((P0 is J['paw'], e))
    for i in range(9): z = .62 - .17 * i; c.path(curve([(.10, 2.06 - .02 * i, z), (.44 - .012 * i, 1.72, z - .05), (.20, 1.22 + .012 * i, z)], 10), [.022] * 10, .05, sym=True)       # ribs that show
    hewn(c, .022, 2.6, .020, 2.6, .04, 9.); p = c.part(64000, stuff=STONE); crust(p, 9., 1., .22, 2.1) if rage else crust(p, 9.); th = smooth(-.1, .8, -p.n[:, 1] + .3 * p.n[:, 2]) * smooth(1.2, 2.2, p.v[:, 1]) * smooth(.4, .9, p.v[:, 2]); M.add(p, D.TR + sum([list(a) for S in 'LR' for a in D.legs(S)], []) + D.toes('L') + D.toes('R'), eps=.05, soft=14); skin = p
    p.stuff[(p.n[:, 1] < -.35) & (p.v[:, 1] > .9)] = BONE; bare = fbm(p.v + 31, 1.5) > .50 if rage else np.zeros(len(p.v), bool); scales(M, p, (p.v[:, 1] > .42) & ((p.n[:, 1] > -.55) | (np.abs(p.v[:, 0]) > .17)) & (p.v[:, 1] < 3.30) & ~bare & ~((np.abs(p.v[:, 0]) < .10) & (p.n[:, 1] > .6)), .079 if rage else .066, .070 if rage else .064, 5, .75 if rage else 1.)
    for i_, (fore, e) in enumerate(toes): M.add(horn([e + A(0, .005, .020), e + A(0, .022, .115), e + A(0, -.052, .200)], .042, 10, 8, col=COAL * 1.6, slot=0), '%s%dL' % ('nf' if fore else 'nh', i_ % 3), soft=0, mirror=True)
    # ---- belly plates, one behind another, light between them
    for i in range(15):
        if i < 6: t = i / 6 * (NN); a, f_ = int(t), t - int(t); Q = [A(*q) for q in NECK] + [HEAD]; o = Q[a] * (1 - f_) + Q[a + 1] * f_; ax = unit(Q[a + 1] - Q[a]); w = .20 - .014 * i; fr = unit(A(0, -ax[2], ax[1])); fr = fr if fr[2] > 0 else -fr; rr = (.30 - .025 * i); b = 'co%d' % a
        else: j = i - 6; o = A(0, 1.60, .52 - .19 * j); ax = A(0, 0, 1); w = .26 - .012 * j; fr = A(0, -1, 0); rr = .47 - .015 * j; b = 'chest' if o[2] > .1 else ('spine' if o[2] > -.55 else 'hips')
        x = np.linspace(-1, 1, 17); G = np.stack([np.stack([x * w, 0 * x, 0 * x], 1) + o + fr * (rr + .010 + .020 * v - .16 * w * x[:, None] ** 2 * 2.2) - ax * (v - .5) * .24 for v in np.linspace(0, 1, 7)]); q = sheet(G, .030, fr, stuff=BONE, col=CRUST); v = np.clip((o - q.v) @ ax / .24 + .5, 0, 1); rg = np.floor(grain(q.v, 11., i) * 5) / 5; q.v = q.v + fr * (.030 * (rg - .5) + .012 * (noise(q.v, 34.) - .5) + .010 * np.abs(np.sin(q.v[:, 0] * 38)))[:, None]; nn_ = normals(q.v, q.f); q.n = nn_ * np.sign((nn_ * q.n).sum(1, keepdims=True) + 1e-9)
        hot = np.clip(np.maximum(smooth(.82, 1., v) * .9, cracks(q.v, 4.6, .030, i) * .6), 0, 1); q.col = mix(mix(COAL * .9, CRUST * .62, rg * .8 + .3 * fbm(q.v, 7.)), FIRE, hot); q.glow = hot * .42; M.add(q, b, soft=0)
    # ---- tail: rings that grow thin, spikes on both sides, a clinker at the end
    pts = np.array([(0, 1.62, -.90)] + TAIL); n = 150; q = curve(pts, n); t = np.linspace(0, 1, n); rad = (.30 * (1 - t) ** .85 + .045) * (1 + .06 * np.abs(np.sin(t * 88))); tb = tube(q, np.stack([rad, rad * .92], 1), 26, ref=(0, 1, 0), stuff=STONE, col=CRUST); crust(tb, 4., 1., .25, 2.2) if rage else crust(tb, 4., .9, 0.); ch = ['duoi%d' % i for i in range(NT)]; far_ = lambda v: np.clip((-1.12 - v[:, 2]) / (.37 * NT), 0, .9999); wt = lambda z_: 'duoi%d' % int(np.clip((-1.12 - z_) / .37, 0, NT - 1))
    W = np.zeros((len(tb.v), len(sk.names))); x = far_(tb.v) * NT - .5; i0 = np.clip(np.floor(x).astype(int), -1, NT - 1); f_ = smooth(0, 1, x - i0); ids = np.array([sk.i('hips')] + [sk.i(b) for b in ch]); N_ = np.arange(len(tb.v)); np.add.at(W, (N_, ids[i0 + 1]), 1 - f_); np.add.at(W, (N_, ids[np.minimum(i0 + 2, NT)]), f_); M.add(tb, w=W)
    for i in range(8, n - 8, 8):
        o, k_ = q[i], rad[i]; L = (.30 * (1 - t[i]) + .09) * (1.7 if rage else 1.)
        for e in (1, -1): M.add(horn([o + A(e * k_ * .75, k_ * .30, 0), o + A(e * (k_ + L * .55), k_ * .5, -L * .5), o + A(e * (k_ + L * .7), k_ * .55, -L * 1.15)], .035 * (1.2 - t[i]) + .008, 9, 7, col=BONE_ * .7, slot=0), wt(o[2]) if o[2] < -1.12 else 'hips', soft=0)
    e = A(*TAIL[-1]); M.add(join(([_orb(e + A(0, .02, -.10), .14, 14, (1, .8, 1.5), stuff=GLOW, col=FIRE, glow=.9)] if rage else []) + [crystal(e + A(0, .01, .10), d, l_ * (1.9 if rage else 1.), .055 * (1.5 if rage else 1), 5, i, stuff=STONE, col=COAL * 1.5) for i, (d, l_) in enumerate((((0, .1, -1), .52), ((.7, .25, -1), .34), ((-.7, .25, -1), .34), ((0, .8, -.9), .30)))]), 'duoi%d' % (NT - 1), soft=0)
    # ---- nine plates that glow, and the socket of the tenth
    sp = curve([HEAD + A(0, .05, -.16)] + [A(*NECK[i]) + A(0, .19 + .02 * (4 - i), -.20 - .012 * (4 - i)) for i in (3, 1)] + [A(0, 2.17, .30), A(0, 2.04, -.35), A(0, 1.93, -.95), A(*TAIL[1]) + A(0, .22, 0)], 200); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))]; near = lambda o: (lambda B: B[int(np.argmin([np.linalg.norm(o - (sk.at(b) + b2) / 2) for b, b2 in B2]))])([b for b, _ in B2]); C_ = [A(*q) for q in NECK] + [HEAD]; B2 = [('co%d' % i, C_[i + 1]) for i in range(NN)] + [('chest', C_[0]), ('spine', J['chest']), ('hips', J['spine']), ('duoi0', A(*TAIL[1]))]
    D.PL = {}
    for i in range(10):
        o = A(*[np.interp((.05 + .92 * i / 9) * s_[-1], s_, sp[:, j]) for j in range(3)]); k0 = int(np.interp((.05 + .92 * i / 9) * s_[-1], s_, np.arange(200))); ax = unit(sp[min(k0 + 3, 199)] - sp[max(k0 - 3, 0)]); up_ = unit(np.cross(np.cross(ax, A(0, .85, -.55)), ax)); hgt = (.26, .34, .44, .58, .74, .84, .76, .58, .42, .30)[i] * (1.30 if rage else 1.); nm_ = 'tam%d' % i; sk.add(nm_, near(o), o, o + up_ * hgt, .05); pad(sk, M); D.PL[nm_] = (up_, ax, hgt)
        if i == 6 and rage: D.FIRE = [len(M.parts)]; M.add(join([shard(o - up_ * .10 + ax * dx, up_ + ax * dx * 1.2 + A(dy, 0, 0), l_, .115, 6, j) for j, (dx, dy, l_) in enumerate(((0, 0, 1.45), (.13, .12, .95), (-.13, -.14, 1.05), (.05, -.20, .65), (-.06, .22, .7)))]), nm_, soft=0)      # where the tenth plate was missing stands the fire itself
        if i == 6: M.add(join([_orb(o - up_ * .02, .13, 12, (1., .42, 1.25), stuff=STONE, col=COAL)] + [crystal(o + ax * np.cos(a_) * .12 + A(1, 0, 0) * np.sin(a_) * .09 - up_ * .05, up_ + .5 * (ax * np.cos(a_) + A(1, 0, 0) * np.sin(a_)), .10 + .06 * (j % 3), .035, 5, j, stuff=STONE, col=COAL * 1.8) for j, a_ in enumerate(np.arange(8) / 8 * TAU)]), near(o), soft=0); continue
        out = np.array([(-.42, -.10), (-.34, .35), (-.02, .72), (.30, 1.), (.34, .62), (.52, .40), (.40, -.10)]) * [hgt * .62, hgt]; prof = curve(np.c_[out, np.zeros(len(out))], 56)[:, :2]; prof = prof + unit(prof - prof.mean(0)) * (.030 * hgt * np.sin(np.arange(56) * 2.4) * smooth(.1, .4, prof[:, 1] / hgt))[:, None]; m_ = prof.mean(0); G = np.stack([m_ + (prof - m_) * w for w in (0.02, .2, .4, .6, .8, .92, 1.)]); th = np.array([.060, .056, .048, .037, .024, .014, .005])
        for sd in (1, -1): V = o + ax * G[..., :1] + up_ * G[..., 1:2] + A(1, 0, 0) * (sd * th[:, None, None]); q = sheet(V, .004, (sd, 0, 0), hem=False, stuff=STONE, col=COAL); q.v = q.v + A(1, 0, 0) * (sd * .012 * (grain(q.v, 9., i) - .5))[:, None]; y_ = np.clip((q.v - o) @ up_ / hgt, 0, 1); ed = np.tile(np.repeat(np.array([0, 0, 0, .15, .45, .8, 1.]), 56), 2); c_ = np.maximum(cracks(q.v, 6., .05, i), ed * .9) * (.35 + .65 * y_); q.col = mix(COAL * 1.4, mix(FIRE, HOT, y_), c_); q.glow = c_; M.add(q, nm_, soft=0)
    # ---- the head, made level and then tipped down
    R = rot((1, 0, 0), DOWN); put = lambda q, b='head': M.add(q.map(R, HEAD), b, soft=0); hc = Clay((-.36, -.30, -.34), (.36, .36, .92), .0062); hc.path([(0, .00, -.16), (0, .045, .12), (0, .020, .42), (0, -.005, .72)], [.185, .175, .122, .088], .06, flat=(1.02, .86, 1)); hc.path([(.085, .150, -.14), (.135, .155, .08), (.115, .110, .25), (.060, .085, .40)], [.050, .058, .046, .026], .035, sym=True); hc.ball((.048, .070, .72), (.042, .040, .055), .03, sym=True); hc.ball((.150, .000, .00), (.060, .085, .14), .05, sym=True); hc.path([(0, .13, .18), (0, .100, .42), (0, .085, .62)], [.028, .024, .02], .03); hc.ball((.150, .078, .205), (.055, .036, .055), .015, '-', sym=True); hc.ball((.052, .082, .775), (.018, .016, .03), .008, '-', sym=True)
    y = hc.grid()[1]; z = hc.grid()[2]; hc.d = np.where(z > .02, np.maximum(hc.d, np.float32(-.050 - y)), hc.d); hewn(hc, .008, 6., .009, 5., .04, 2.); p = hc.part(40000, stuff=STONE); crust(p, 2., 1., .12, 4.2) if rage else crust(p, 2., .85, 0., 4.6); put(p); put_ = lambda v_: (v_ - HEAD) @ R; hv = put_(p.v); scales(M, p, (hv[:, 1] > -.02) & (hv[:, 2] < .60) & (np.linalg.norm(np.abs(hv) - A(.150, .078, .205), axis=1) > .075), .034, .030, 8)
    jc = Clay((-.28, -.30, -.12), (.28, .02, .80), .0065); jc.path([(0, -.115, -.02), (0, -.140, .28), (0, -.118, .66)], [.150, .115, .076], .05, flat=(1.05, .60, 1)); jc.d = np.maximum(jc.d, np.float32(jc.grid()[1] + .072)); jc.path([(0, -.17, .40), (0, -.24, .36)], [.03, .008], .02); hewn(jc, .007, 6., .008, 5., .04, 3.); p = jc.part(15000, stuff=STONE); crust(p, 5., .85, .2, 4.6); put(p, 'jaw')
    [put(_orb((e * .152, .082, .205), .036, 16, (.7, .8, 1.15), stuff=GLOW, col=HOT, glow=1.), 'mat' + S_) for S_, e in (('L', 1), ('R', -1))]; put(_orb((0, -.065, .16), .085, 16, (1.15, .30, 2.6), stuff=GLOW, col=FIRE, glow=1.), 'hong')
    q = sheet(np.stack([np.stack([y_ * w_ * np.ones(1)[0] + 0 * y_, -.080 - .012 * (1 - y_ ** 2) + 0 * y_, z_ + .03 * np.abs(y_) * (z_ > .6)], 1) for z_, w_ in zip(np.linspace(.18, .70, 14), np.interp(np.linspace(0, 1, 14), [0, .5, .85, 1], [.060, .052, .034, .028])) for y_ in [np.linspace(-1, 1, 7)]]), .012, (0, 1, 0), stuff=SKIN, col=hexc('7a2a18')).map(R, HEAD); W = np.zeros((len(q.v), len(sk.names))); x = np.clip((put_(q.v)[:, 2] - .20) / .17 - .5, 0, 1.999); i0 = x.astype(int); N_ = np.arange(len(x)); ids = np.array([sk.i('luoi%d' % (j + 1)) for j in range(3)]); W[N_, ids[i0]] = 1 - (x - i0); W[N_, ids[i0 + 1]] = x - i0; M.add(q, w=W)
    tt = np.linspace(.12, .74, 11); wd = lambda z_, a, b: a + (b - a) * (z_ - .1) / .65; put(join([horn([(e * wd(z_, .140, .066), -.045, z_), (e * wd(z_, .143, .068), -.085 - l_ * .3, z_ + .006), (e * wd(z_, .132, .06), -.055 - l_, z_ - .010)], .016, 7, 6, col=BONE_ * 1.3, slot=0) for e in (1, -1) for z_, l_ in zip(tt, (.05, .06, .05, .08, .05, .06, .055, .05, .12, .07, .08))])); put(join([horn([(e * wd(z_, .120, .056), -.085, z_ - .02), (e * wd(z_, .124, .058), -.050, z_ - .02), (e * wd(z_, .115, .052), -.070 + l_, z_ - .03)], .014, 7, 6, col=BONE_ * 1.3, slot=0) for e in (1, -1) for z_, l_ in zip(tt[:-1] + .03, (.05, .06, .05, .06, .05, .06, .05, .08, .10, .06))]), 'jaw')
    big = [(.105, .150, -.10), (.210, .330, -.34), (.300, .420, -.66), (.310, .610, -.98)]; hs = [horn(big, .072, 26, 10, .05, col=BONE_ * .8, slot=0)]
    stub = curve([(-a, b, c_) for a, b, c_ in big], 26)[:11]
    if rage:      # the broken horn has grown again, out of fire
        fh = curve([(-a, b, c_) for a, b, c_ in big], 40); fh = fh + np.c_[-.22 * np.linspace(0, 1, 40) ** 1.5, .28 * np.linspace(0, 1, 40) ** 2.2, 0 * fh[:, 0]]; fq = tube(fh[12:], np.linspace(.060, .005, 28) * (1 + .24 * np.sin(np.arange(28) * 1.7)), 18, n=54, stuff=STONE, shape=lambda t_: 1 + .22 * np.abs(np.cos(2.5 * t_)) - .1); fi = cKDTree(curve(fh[12:], 200)).query(fq.v)[1] / 199.; lit(fq, np.maximum(cracks(fq.v, 9., .055, 4) * smooth(1.1, .5, fi), smooth(.16, .04, fi + .1 * (noise(fq.v, 25.) - .5))), fi); fh_ = [fq] + [shard(fh[k_] - A(-.03, .19, -.09) * .15 * sc, A(-.034, .19, -.09), .22 * sc, .026, 5, k_, (k_ - 12) / 40, .55 + (k_ - 12) / 50, 9, 5) for k_, sc in ((14, .9), (17, 1.5), (20, 1.1), (23, 1.7), (26, 1.2), (30, 1.4), (34, .9))]; o_ = R @ fh[9] + HEAD; e_ = R @ fh[-1] + HEAD; sk.add('sung', 'head', o_, e_, .05); pad(sk, M); D.FIRE.append(len(M.parts)); put(join(fh_), 'sung'); D.HORN = (unit(e_ - o_), np.linalg.norm(e_ - o_)); hs += [horn([(e * .20, .24, -.22), (e * .36, .36, -.40), (e * .44, .62, -.62)], .040, 16, 8, .05, col=BONE_ * .8, slot=0) for e in (1, -1)]
    hs += [tube(stub, .072 * (1 - (np.arange(11) / 25) ** 1.5), 10, stuff=BONE, col=BONE_ * .7)] + [crystal(stub[-1] - unit(stub[-1] - stub[-2]) * .02 + A(g.normal() * .02, g.normal() * .02, 0), stub[-1] - stub[-2] + g.normal(size=3) * .015, .05 + .05 * g.random(), .020, 5, j, stuff=BONE, col=BONE_ * 1.1) for j in range(6)]
    for S_, e in (('L', 1), ('R', -1)): fl9 = 1.7 if rage else 1.; [put(horn([(e * .165, .03 - .055 * j, -.06 - .02 * j), (e * (.27 - .02 * j), .03 - .075 * j, -.06 - .16 * fl9), (e * (.30 - .03 * j), .06 - .09 * j, -.06 - .36 * fl9 + .05 * j)], .034 - .005 * j, 14, 9, col=BONE_ * .7, slot=0), 'vanh%d%s' % (j, S_)) for j in range(3)]; hs += [horn([(e * .11, .195, .10 - .10 * j), (e * .14, .27, .02 - .10 * j), (e * .15, .31, -.08 - .10 * j)], .020, 8, 6, col=BONE_ * .7, slot=0) for j in range(2)]
    put(join(hs)); hp = curve(big, 40); o = hp[24]; ax = unit(hp[26] - hp[22]); X = frame(unit(ax + A(.25, .35, .15))); a = np.arange(28) / 28 * TAU; cr = 0.150      # the crown rests on the horn, askew
    ring = lambda r_, z_: (np.cos(a)[:, None] * X[:, 0] + np.sin(a)[:, None] * X[:, 1]) * r_ + o + X[:, 2] * z_ - A(0, .085, 0); put(join([tube(ring(cr, 0), np.tile([.008, .034], (28, 1)), 8, closed=True, ref=X[:, 2] if False else ring(cr, 0) - ring(cr, 0).mean(0), stuff=METAL, col=GOLD_), tube(ring(cr * 1.02, -.030), .009, 6, closed=True, stuff=METAL, col=GOLD_), tube(ring(cr * 1.02, .030), .009, 6, closed=True, stuff=METAL, col=GOLD_)] + [horn([ring(cr, .02)[i], ring(cr * 1.05, .085)[i], ring(cr * 1.06, .13 + .05 * (i % 8 == 0))[i]], .020, 6, 6, col=GOLD_, slot=0, stuff=METAL) for i in range(0, 28, 4)] + [_orb(ring(cr * 1.05, 0)[i], .017, 8, (1, 1, 1), stuff=GLOW, col=hexc('c02030'), glow=.5) for i in range(2, 28, 4)]))
    # ---- wings: two bones, four fingers, a burnt sail between them that has holes at its hem
    F_ = [unit(A(*f)) for f in FD]; arm = [tube([W1 - A(.10, .10, 0), W1, (W1 + W2) / 2, W2], [.15, .125, .085, .085], 12, n=12, stuff=STONE, col=CRUST), tube([W2, (W2 + W3) / 2, W3], [.085, .060, .070], 12, n=10, stuff=STONE, col=CRUST), _orb(W2, .095, 12, (1, 1, 1), stuff=STONE, col=CRUST), horn([W2, W2 + A(.04, .06, -.14), W2 + A(.02, .14, -.30)], .045, 10, 8, col=BONE_ * .8, slot=0)]; [crust(q, 3.) for q in arm[:3]]; M.add(arm[0], ['chest', 'canhAL'], eps=.05, soft=6, mirror=True); M.add(join(arm[2:]), 'canhAL', soft=0, mirror=True); M.add(join([arm[1], crust(_orb(W3, .085, 12, (1, 1, 1), stuff=STONE, col=CRUST), 6.), horn([W3, W3 + A(.02, .16, .06), W3 + A(.10, .32, .20)], .050, 12, 8, col=BONE_, slot=0), horn([W3, W3 + A(-.06, .12, .10), W3 + A(-.06, .20, .22)], .035, 10, 8, col=BONE_, slot=0)]), 'canhBL', soft=0, mirror=True)
    kf_ = lambda t_: (1 - smooth(.30, .42, t_), smooth(.30, .42, t_) * (1 - smooth(.64, .76, t_)), smooth(.64, .76, t_)); names_ = lambda i: ['gio%d%sL' % (i, q_) for q_ in ('', 'b', 'c')]
    def seg(q, i):
        W = np.zeros((len(q.v), len(sk.names))); t_ = (q.v - W3) @ F_[i] / FL[i]
        for b_, k_ in zip(names_(i), kf_(t_)): W[:, sk.i(b_)] = k_
        return W
    for i in range(NG): q = tube([W3, W3 + F_[i] * FL[i] * .5 + A(.03, 0, .02), W3 + F_[i] * FL[i]], [.050, .032, .010], 11, n=34, stuff=STONE, col=CRUST); q.v += q.n * (.010 * np.abs(np.sin((q.v - W3) @ F_[i] * 16)))[:, None]; crust(q, i, .7, .25 if rage else 0.); M.add(q, w=seg(q, i), mirror=True); e_ = W3 + F_[i] * FL[i]; M.add(horn([e_ - F_[i] * .05, e_ + F_[i] * .12, e_ + F_[i] * .20 + A(0, -.06, .08)], .022, 10, 7, col=BONE_ * .8, slot=0), 'gio%dcL' % i, soft=0, mirror=True)
    nc, nr = 14, 40; tv = np.linspace(0, 1, nr)
    def sail(lines, bones, seed):
        """The skin between fingers: lines[j](t) is a point on the j-th edge, bones[j](t) the bones that hold it."""
        gg = np.random.default_rng(seed); G, W = [], []; K = len(lines) - 1; U = np.linspace(0, K, K * nc + 1)
        for v in tv:
            row, wr = [], []
            for u in U:
                j = min(int(u), K - 1); f = u - j; hem = 1 - (.42 if rage else .20) * np.sin(PI * f) ** .7 - (.26 if rage else .10) * abs(np.sin(u * 9.7 + seed)) * np.sin(PI * f); t_ = v * hem; a, b = lines[j](t_), lines[j + 1](t_); nn = np.cross(b - a, A(0, -1, -.4)); row.append(a * (1 - f) + b * f + unit(nn + 1e-9) * .09 * np.sin(PI * f) * np.sin(PI * min(v * .8 + .1, 1)) * np.linalg.norm(b - a)); w = np.zeros(len(sk.names))
                for ff, bb in ((1 - f, bones[j](t_)), (f, bones[j + 1](t_))):
                    for nme, ww in bb: w[sk.i(nme)] += ff * ww
                wr.append(w)
            G.append(row); W.append(wr)
        G, W = np.array(G), np.array(W); q = sheet(G, .012, (.6, 0, -1), stuff=CLOTH, col=COAL, hem=False); W = np.tile(W.reshape(-1, W.shape[-1]), (2, 1)); T = np.tile(np.repeat(tv, len(U)), 2); fu = np.tile(np.abs((U % 1) - .5) * 2, nr * 2); n_ = fbm(q.v, 4.); q.col = mix(mix(hexc('5a231c'), COAL, .25 + .9 * n_ + .25 * fu), CRUST * 1.2, smooth(.93, 1., fu) * .8); hot = smooth(.86, 1., T) * smooth(.35, .65, fbm(q.v, 7.)) + .55 * cracks(q.v, 2.4, .022, seed) * smooth(.25, .8, T); q.col = mix(q.col, mix(FIRE, HOT, hot * .6), hot); q.glow = np.clip(hot, 0, 1) * .9; ho = fbm(q.v + 40, 2.1 if rage else 3.0) + .10 * smooth(.35, 1., T) - .25 * smooth(.75, 1., fu); lim = .565 if rage else .655; rim = smooth(lim - (.075 if rage else .04), lim, ho); q.col = mix(q.col, mix(FIRE, HOT, rim * .7), rim); q.glow = np.maximum(q.glow, rim * .95); q.f = q.f[ho[q.f].mean(1) < lim]; M.add(q, w=W, mirror=True)
    fl = lambda i: (lambda t: W3 + F_[i] * FL[i] * t); fb = lambda i: (lambda t: list(zip(names_(i), kf_(t)))); sail([fl(i) for i in range(NG)], [fb(i) for i in range(NG)], 3)
    side = [(0, W3), (.30, W2), (.55, W1 + A(.02, .02, -.10)), (1., A(.34, 1.66, -.92))]; line = lambda t: A(*[np.interp(t, [q[0] for q in side], [q[1][j] for q in side]) for j in range(3)])
    def hold(t): k_ = np.interp(t, [0, .30, .55, 1.], [0, 1, 2, 3]); nm = ('canhBL', 'canhAL', 'chest', 'hips'); i = min(int(k_), 2); return [(nm[i], 1 - (k_ - i)), (nm[i + 1], k_ - i)]
    sail([fl(NG - 1), line], [fb(NG - 1), hold], 5)
    if rage:
        ruin(D, sk, M, skin); pad(sk, M); eyes = [sk.i('matL'), sk.i('matR')]
        wing_ = [i for i, b in enumerate(sk.names) if b.startswith(('canh', 'gio'))]
        for i_, q in enumerate(M.parts):      # fire in rock: thin light, dark between; the wings burn palest at the arm and dark red at the rims
            if i_ in D.FIRE or q.w[:, eyes].any(): continue
            k_ = np.clip(q.glow, 0, 1); own_ = q.w[:, wing_].sum(1) > .5; h_ = np.where(own_, np.clip(np.linalg.norm(q.v - W3 * np.where(q.v[:, :1] < 0, A(-1, 1, 1), 1.), axis=1) / 2.6, .12, 1), .42 + .25 * noise(q.v, 3.)); k2 = smooth(.40, .95, k_); gl_ = (q.stuff == GLOW) & (k_ > .5); q.stuff[gl_] = STONE
            un = np.where(k_[:, None] > .02, mix(q.col, hexc('1c0b08'), smooth(.02, .40, k_)), q.col); q.col = np.where(k_[:, None] > .02, mix(un, ember(h_), k2), q.col); q.glow = k2 * np.interp(h_, [0, .5, 1], [.28, .24, .20])
    return motion(D, sk, M, name)


@boss
def trum_09(): return dragon('trum_09')


@boss
def trum_09_2(): return dragon('trum_09_2', True)


def ruin(D, sk, M, skin):
    """What only the second body has: slabs of crust that stand off its flanks over the melt, and what the fire of a great house left in its back: charred beams and half a window."""
    T = cKDTree(skin.v); D.SL = {}; g = np.random.default_rng(91)
    for S, e in (('L', 1), ('R', -1)):
        for i, (b, z_, y_, a_, L_) in enumerate((('chest', .42, 1.98, .75, .62), ('chest', .30, 1.55, .15, .58), ('spine', -.05, 1.98, .85, .66), ('spine', -.12, 1.52, .20, .60), ('hips', -.62, 1.95, .80, .60), ('hips', -.78, 1.55, .25, .56), ('co1', .95, 2.45, .35, .40), ('co3', 1.12, 3.05, .35, .34))):
            out = unit(A(e * np.cos(a_), np.sin(a_), 0)); far = skin.v[(np.abs(skin.v[:, 2] - z_) < .10) & (np.abs(skin.v[:, 1] - y_) < .25) & (skin.v[:, 0] * e > 0)]; o = far[np.argmax(far @ out)]; fw = unit(A(0, .1, -1.) if i < 6 else A(0, -.75, -.6)); lift = unit(out * .80 + fw * .75); sd = unit(np.cross(lift, out)); nm = 'vay%d%s' % (i, S); sk.add(nm, b, o, o + lift * L_, .05); pad(sk, M); D.SL[nm] = (sd, e)
            u = np.linspace(-1, 1, 21); pr = np.array([.70, .98, 1.04, .98, .84, .62, .36]); G = np.stack([o + lift * (L_ * l_) - out * .05 + sd * u[:, None] * (.46 * L_ * w_) - np.cross(sd, lift) * 0 + out * ((.10 * (1 - u ** 2) + .025 * np.sin(u * 7 + i) - .16 * l_ ** 2) * L_)[:, None] + lift * (.05 * L_ * np.sin(u * 5 + i * 2) * l_)[:, None] for l_ in np.linspace(-.12, 1, 17) for w_ in [np.interp(l_, np.linspace(-.12, 1, 7), pr)]]); q = sheet(G, .055, out, stuff=BONE, col=CRUST); q.v += q.n * (.045 * (np.floor(grain(q.v, 6., i) * 5) / 5 - .5))[:, None] + (lift * (.16 * L_ * (grain(q.v @ np.outer(sd, sd), 9., i) - .5) * smooth(.4, 1., (q.v - o) @ lift / L_))[:, None]); nn_ = normals(q.v, q.f); q.n = nn_ * np.sign((nn_ * q.n).sum(1, keepdims=True) + 1e-9); q.col = mix(COAL * .9, CRUST * .8, fbm(q.v, 9.)); under = smooth(.1, -.4, q.n @ out); l_ = np.clip((q.v - o) @ lift / L_, 0, 1); hot = np.clip(under * (1 - .6 * l_) + smooth(.88, 1., l_) * .7 + cracks(q.v, 3.5, .04, i) * .7, 0, 1); q.col = mix(q.col, mix(FIRE, HOT, hot * .5), hot); q.glow = hot * .9; M.add(q, nm, soft=0)
    CH = hexc('241c18')
    def beam(a, b, w, seed):      # a squared timber burnt to charcoal
        a, b = A(*a), A(*b); L = np.linalg.norm(b - a); q = tube([a, a + (b - a) * .5, b], [w, w * .92, w * .45], 12, n=30, shape=lambda t_: 1 + .16 * np.cos(4 * t_), stuff=WOOD, col=CH); x = (q.v - a) @ unit(b - a) / L; q.v += q.n * (.030 * (grain(q.v, 8., seed) - .6) * (1 + x))[:, None]; hot = np.clip(cracks(q.v, 5., .05, seed) * smooth(.2, .8, x) + smooth(.93, 1., x), 0, 1); q.col = mix(CH * (.7 + .8 * fbm(q.v, 12.)[:, None]), mix(FIRE, HOT, hot * .5), hot); q.glow = hot * .85; return q
    M.add(join([beam((.10, 1.70, -.45), (1.05, 3.05, -1.55), .085, 1), beam((-.05, 1.75, -.70), (-.95, 3.35, -1.30), .095, 2), beam((-.95, 2.62, -1.42), (.85, 2.60, -1.62), .060, 3)]), 'hips', soft=0)
    # half a pointed window, its lead still in it
    arc = lambda k: np.array([(-.52 + .98 * (1 - np.cos(a_)) * 1.0, 1.02 * np.sin(a_) * k) for a_ in np.linspace(0, 1.06, 16)]); X, Y, O = unit(A(.80, .10, .55)), unit(A(-.18, 1., -.28)), A(-.52, 1.95, -.22); Q = [O + X * x + Y * (.25 + y) for x, y in arc(1.1)]; st = hexc('8b8178') * .55; pc = [tube([O - Y * .30 + X * -.52] + Q, .062, 9, n=40, stuff=STONE, col=st, shape=lambda t_: 1 + .13 * np.cos(4 * t_)), tube([O - Y * .30 + X * .02, O + Y * .55 + X * .02, O + Y * 1.02 + X * -.05], [.040, .034, .030], 8, n=16, stuff=STONE, col=st)] + [tube([O + Y * h_ + X * -.50, O + Y * h_ + X * (.02 - .0 * h_)], .012, 6, stuff=METAL, col=COAL * 1.6) for h_ in (.10, .32, .54)] + [tube([O + X * x_ - Y * .1, O + X * x_ + Y * .62], .010, 6, stuff=METAL, col=COAL * 1.6) for x_ in (-.34, -.17)]
    for q in pc[:2]: q.v += q.n * (.014 * (grain(q.v, 9., 4) - .5))[:, None]; q.col = mix(q.col, COAL, smooth(.35, .7, fbm(q.v, 4.)) * .85)
    for x_, h_, c_ in ((-.42, .21, 'c0392b'), (-.25, .43, 'd98a2b'), (-.09, .21, '2f5f8a')): pc.append(sheet(np.stack([[O + X * (x_ + a_) + Y * (h_ + b_) for a_ in (-.07, .07)] for b_ in (-.10, .10)]), .008, np.cross(X, Y), stuff=GLOW, col=hexc(c_), glow=.35))
    M.add(join(pc), 'chest', soft=0)


def pose_(y=0., z=0., pitch=0., bend=0., side=0., roll=0., neck=0., c=0., head=0., turn=0., jaw=.06, op=.0, flap=0., sweep=0., tl=.0, tw=.16, F=(0, 0, 0, 0), Fr=(0, 0, 0, 0), H=(0, 0, 0, 0), Hr=(0, 0, 0, 0), opd=0., flapd=0., swd=0., yaw=0., up=0., out=0., x=0., grip=0., flare=0.):
    """op: how far the wings open; flap: up; sweep: forward; tl: the tail lifts; tw: how it lies to one side.
    opd, flapd, swd: how much more the left wing does so than the right one; yaw: the whole beast turned; up: the plates bristle; out: the fire goes out, from the tail to the head; grip: the claws close; flare: the frill of the jaws."""
    return np.array([y, z, pitch, bend, side, roll, neck, c, head, turn, jaw, op, flap, sweep, tl, tw, *F, *H, *Fr, *Hr, opd, flapd, swd, yaw, up, out, x, grip, flare], float)


def motion(D, sk, M, name='trum_09'):
    now = [False]; wide = 1.22 if hasattr(D, 'SL') else 1.
    C = Clips(sk); TAIL_ = [A(*q) for q in TAIL]; LIE = [.30 * (1 - i / NT) ** .85 + .085 for i in range(NT + 1)]      # LIE: the middle of the tail above the ground where it lies

    def rest(p, t, op, flap, sweep, tl, tw, lag=0., sway=.05, ex=np.zeros(9), ground=False):
        op0, flap0, sw0 = op, flap, sweep
        for S, g in (('L', 1), ('R', -1)):
            op, flap, sweep = op0 + g * ex[0], flap0 + g * ex[1], sw0 + g * ex[2]
            p.R['canhA' + S] = rot((0, 1, 0), -g * sweep) @ rot((0, 0, 1), g * (-.38 * op + flap)); p.R['canhB' + S] = rot((0, 0, 1), g * (-.52 * op + .30 * flap + .20 * lag))
            for i in range(NG): p.R['gio%d%s' % (i, S)] = rot((0, 0, 1), g * (.88 * op + op * (1.12 - .36 * i) + (.35 - .05 * i) * lag + .012 * np.sin(TAU * t + i))); p.R['gio%db%s' % (i, S)] = rot((0, 0, 1), g * (.05 * lag - .10 * (1 - min(op, 1.)) + .03 * np.sin(TAU * t - .8 + i * .5))); p.R['gio%dc%s' % (i, S)] = rot((0, 0, 1), g * (.06 * lag - .14 * (1 - min(op, 1.)) + .05 * np.sin(TAU * t - 1.6 + i * .5)))
            for i in range(NG if ground else 0):      # a wing that comes down lies on the ground, it does not go into it
                b_ = 'gio%d%s' % (i, S); G_, o_ = p.glob(b_); G2, o2 = p.glob('gio%dc%s' % (i, S)); tip = o2 + G2 @ (unit(A(*FD[i])) * A(g, 1, 1) * (FL0[i] * wide * .30 + .22)); d_ = tip - o_; L_ = np.linalg.norm(d_); mn = min(tip[1] - .07, 0.)
                if mn < 0: h0 = np.arcsin(np.clip(d_[1] / L_, -1, 1)); h1 = np.arcsin(np.clip((.07 - o_[1]) / L_, -.99, .99)); ax = np.cross(d_, A(0, 1, 0)); p.face(b_, rot(unit(ax), h1 - h0) @ G_)
            for i in range(3): p.turn('nf%d%s' % (i, S), ex[7]); p.turn('nh%d%s' % (i, S), ex[7]); p.turn('vanh%d%s' % (i, S), 0, g * (.10 * np.sin(TAU * t * 2 - i) * .3 + ex[8] * (.45 + .1 * i)), 0)
            for i in range(6 if ground else 0):      # and so do the toes
                nm, b0, b1 = (('nf', 'paw', 'toe'), ('nh', 'hpaw', 'htoe'))[i // 3]; k = i % 3; dx = (-.15, 0, .15)[k]; J_ = D.J; b_ = '%s%d%s' % (nm, k, S); e_ = A(J_[b1][0] + dx, .062, J_[b1][2] - abs(dx) * .35); v_ = (e_ - ((J_[b0] + e_) / 2 + A(dx * .15, .035, 0))) * A(g, 1, 1); v_ = v_ + unit(v_) * .10
                G_, o_ = p.glob(b_); d_ = G_ @ v_; L_ = np.linalg.norm(d_)
                if o_[1] + d_[1] < .03: h0 = np.arcsin(np.clip(d_[1] / L_, -1, 1)); h1 = np.arcsin(np.clip((.03 - o_[1]) / L_, -.9, .9)); p.face(b_, rot(unit(np.cross(d_, A(0, 1, 0))), h1 - h0) @ G_)
            p.move('mat' + S, -g * .075 * smooth(.90, .99, ex[5]), 0, 0)
        p.move('hong', 0, 0, -.42 * smooth(.80, .92, ex[5])); [p.turn('luoi%d' % (i + 1), -.10 * np.sin(TAU * t * 2 - i * .8) * (i > 0), .08 * np.sin(TAU * t - i), 0) for i in range(3)]
        if hasattr(D, 'HORN') and ex[5] > .7:      # the horn of fire is drawn back into the neck
            k_ = float(smooth(.80, .93, ex[5])); Rh, ph = p.up('sung'); o_ = ph + Rh @ sk.off('sung'); a_, b_ = p.glob('co4')[1], p.glob('co1')[1]; d0 = Rh @ D.HORN[0]; d1 = unit(b_ - a_); ax = np.cross(d0, d1); p.R['sung'] = Rh.T @ rot(unit(ax), np.arctan2(np.linalg.norm(ax), d0 @ d1) * k_) @ Rh; p.t['sung'] = Rh.T @ ((a_ + A(0, -.03, 0) - o_) * k_)
        for b, (u_, a_, h_) in D.PL.items(): i = int(b[3:]); dn = smooth(0, 1, ex[5] * 11.5 - (9 - i)); p.move(b, *(u_ * (.07 * ex[4] * h_ - min(h_ * 1.06, .92) * dn))); p.R[b] = rot(unit(np.cross(a_, u_)), .16 * ex[4] * (-1) ** (i // 5) * (.6 + .4 * np.sin(TAU * t * 3 + i)))
        for b, (d_, e_) in getattr(D, 'SL', {}).items(): i = int(b[3]); dn = smooth(0, 1, ex[5] * 4 - (2.6 - .4 * (i % 6))); p.R[b] = rot(d_, .10 * np.sin(TAU * t - i * .9) * (1 - dn) - .30 * ex[4] + .55 * dn)
        o = p.glob('duoi0')[1]; y0, y, yaw = o[1], o[1], 0.      # the tail finds its own height: whatever the back does, it comes down to the ground and lies on it
        for i in range(NT):
            f = i / (NT - 1); v = TAIL_[i + 1] - TAIL_[i]; L = np.linalg.norm(v); k_ = (TAIL_[i + 1][1] - TAIL_[-1][1]) / (TAIL_[0][1] - TAIL_[-1][1]); aim_y = LIE[i + 1] + max(y0 - LIE[i + 1], 0) * k_ + tl * .55 * np.sin(PI * min(f * 1.15, 1.)) ** 1.5; e = np.arcsin(np.clip((aim_y - y) / L, -.93, .93)); y += L * np.sin(e)
            yaw += tw * np.sin(PI * (.25 + 1.2 * f)) * 1.1 + sway * np.sin(TAU * (t - .09 * i)) * (.4 + f); p.face('duoi%d' % i, rot((0, 1, 0), yaw) @ rot((1, 0, 0), e - np.arcsin(v[1] / L)))
        return p

    def show(v, t=0., lag=0.):
        p = Pose(sk); D.body(p, v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[8], v[9], v[10], v[38], v[7])
        for i, S in enumerate('LR'): D.fleg(p, S, *v[16 + 8 * i:20 + 8 * i]); D.hleg(p, S, *v[20 + 8 * i:24 + 8 * i])
        rest(p, t, *v[11:16], lag, ex=v[32:41], ground=now[0]); p.R['root'] = rot((0, 1, 0), v[35]); return p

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
    now[0] = True; greats(play_, N, ST, ro)
    lights = [dict(bone='jaw', off=[0, .05, .45], col='ff6a24', range=3.6, power=1.0), dict(bone='chest', off=[0, .85, 0], col='ff5a1e', range=3.6, power=.8)] + ([dict(bone='tam6', off=[0, .7, 0], col='ff5a1e', range=5.5, power=.5)] if hasattr(D, 'SL') else [])
    return finish(name, sk, M, C, ('4a4442', '1d1a1c', 'a39c94', 'ff5a1e', 'ffc45a', 'd3a24a'), sk.meta['speed'], 4.0, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.1, feet=['pawL', 'pawR', 'hpawL', 'hpawR']))


def greats(play_, N, ST, ro):
    """Spells 3 to 8, the change to the second act, and the death."""
    W = 1.05; mk = lambda ts: {'strike' + (str(i + 1) if i else ''): round(float(x), 3) for i, x in enumerate(ts)}; bump = lambda s, ts, w=.05: sum(np.exp(-((s - x) / w) ** 2) for x in ts); P = lambda **o: pose_(**{**ST, **o})
    AIR = lambda y, **o: pose_(**{**dict(y=y, F=(.02, y * .86, -.12, .75), Fr=(.02, y * .80, -.05, .75), H=(.02, y * .84, -.22, .8), Hr=(.02, y * .90, -.16, .8), grip=.55, tl=1.4), **o})      # off the ground, legs drawn up
    REAR = lambda k, **o: pose_(**{**dict(y=-.06, z=-.16 * k, pitch=-.52 * k, bend=-.10, F=(.02, .78 * k, .10, .85 * k), Fr=(.02, .66 * k, .02, .85 * k), H=(.08, 0, .10, 0), Hr=(.08, 0, .02, 0), grip=.4 * k), **o})      # up on its hind legs

    # ---- 3, wings: one wing comes down like a door, then the other; then it breathes between them
    def blow_(e, **o): return P(**{**dict(y=-.16, z=.10, pitch=.06, side=-.16 * e, roll=-.16 * e, neck=.45, c=-.05, head=.05, turn=.35 * e, jaw=.35, op=.62, opd=.36 * e, flap=-.08, flapd=-.42 * e, sweep=.26, swd=.42 * e, tl=.3, tw=-.12 * e, up=.4), **o})
    def lift_(e, **o): return P(**{**dict(y=.02, z=-.08, pitch=-.06, side=.14 * e, roll=.16 * e, neck=-.10, c=.20, head=.0, turn=-.25 * e, jaw=.15, op=.60, opd=.28 * e, flap=.20, flapd=.30 * e, sweep=.0, swd=-.12 * e, tl=.3, tw=.18 * e, up=.5), **o})
    play_('great3', 5.0, [(0, N), (.30, P(y=-.10, bend=.06, neck=.30, head=.15, op=.25, flap=.05, roll=-.04, turn=.2)), (.64, lift_(1)), (W, blow_(1)), (W + .10, blow_(1, y=-.20)), (W + .55, P(y=-.08, op=.45, flap=.12, neck=.15, turn=.1, up=.4)), (W + .80, lift_(-1)), (W + 1.2, blow_(-1)), (W + 1.3, blow_(-1, y=-.20)), (W + 1.72, P(y=-.02, z=-.10, pitch=-.08, bend=-.08, neck=-.30, c=.35, head=-.05, op=.55, flap=.25, jaw=.12, up=.7)), (W + 2.15, P(y=.03, z=-.20, pitch=-.12, bend=-.14, neck=-.42, c=.62, head=.10, op=.70, flap=.42, jaw=.10, up=1., flare=.6)),
        (W + 2.45, P(y=-.18, z=.18, pitch=.08, neck=1.0, c=-.10, head=.04, op=.80, flap=.0, sweep=.15, jaw=.68, tl=.5, up=1., flare=1.)), (W + 3.10, P(y=-.17, z=.20, pitch=.08, neck=.98, c=-.10, head=.02, op=.76, flap=.05, sweep=.15, jaw=.66, tl=.5, up=.8, flare=1.)), (W + 3.45, P(y=-.06, z=.04, neck=.45, op=.3, flap=.05, jaw=.15)), (5.0, N)], mk([W, W + 1.2, W + 2.45]), lambda v, s: (v.__setitem__(9, v[9] + .05 * np.sin(s * 21) * pulse(s, 3.5, 3.6, 4.0, 4.2)), -.18 * (bump(s, [W - .16, W + 1.02], .10) - bump(s, [W + .12, W + 1.34], .10)))[1])

    # ---- 4, scales: it shakes itself like a wet dog and at every jerk a glowing plate flies up; then it rears and comes down on both forelegs
    B9 = [W + .24 * i for i in range(9)]; LOW = lambda **o: P(**{**dict(y=-.20, z=-.02, bend=.12, neck=.55, c=-.25, head=.10, op=.22, flap=.10, jaw=.20, up=1.3, flare=.4), **o}); end = W + 3.25
    def shake(v, s):
        k = smooth(.80, W, s) * (1 - smooth(B9[-1] + .06, B9[-1] + .30, s)); w = np.sin(PI * (s - W) / .24 + PI / 2); v[5] += .15 * k * w; v[4] += .08 * k * np.sin(PI * (s - W) / .24 + .9); v[9] -= .34 * k * np.sin(PI * (s - W) / .24 + .4); v[15] += .16 * k * np.sin(PI * (s - W) / .24 - .4); v[36] += .8 * bump(s, B9, .045) * k; v[0] += .03 * k * abs(w); v[33] += .10 * k * w; return .25 * k * np.sin(TAU * (s - W) / .24)
    play_('great4', 5.8, [(0, N), (.45, P(y=-.05, z=-.08, neck=-.2, c=.3, head=-.05, op=.2, flap=.12, up=.3)), (.85, LOW()), (B9[-1], LOW(y=-.23)), (W + 2.32, P(y=-.26, z=-.10, bend=.14, neck=.40, c=.1, head=.2, op=.40, flap=.10, up=.8, jaw=.1)), (W + 2.82, REAR(1., neck=-.35, c=.25, head=-.12, op=.95, flap=.45, jaw=.45, up=1.2, flare=.8)), (W + 3.0, REAR(1.05, neck=-.40, c=.35, head=-.05, op=1., flap=.52, jaw=.5, up=1.3, flare=1.)), (end, P(y=-.26, z=.16, pitch=.10, neck=.85, c=-.1, head=.05, op=1., flap=-.10, sweep=.10, jaw=.68, tl=.6, up=1.4, flare=1.)), (end + .14, P(y=-.30, z=.16, pitch=.12, neck=.95, c=-.1, head=.08, op=1., flap=-.16, sweep=.12, jaw=.6, tl=.4, up=1., flare=1.)), (end + .55, P(y=-.14, z=.06, neck=.5, op=.5, flap=.05, jaw=.2, up=.4)), (5.8, N)], mk(B9 + [end]), shake)

    # ---- 5, vents: up, and both fore claws driven into the ground; it leans on them and blows into the cracks
    KN = lambda **o: pose_(**{**dict(y=-.24, z=.12, pitch=.16, neck=1.02, c=-.05, head=.34, op=.45, flap=.20, jaw=.55, tl=.5, up=1.2, flare=1., F=(.12, 0, .22, 0), Fr=(.12, 0, .22, 0), H=(.07, 0, -.10, 0), Hr=(.07, 0, -.16, 0), grip=.30), **o})
    play_('great5', 4.4, [(0, N), (.38, P(y=-.20, z=-.10, bend=.10, neck=.3, head=.15, op=.25, up=.3)), (.78, REAR(.95, neck=-.25, c=.2, head=0, op=.75, flap=.42, jaw=.3, up=.8)), (W, KN(y=-.20, op=.55, flap=-.02)), (W + .12, KN(y=-.28)), (W + .45, KN(side=.06, turn=-.34, jaw=.66)), (W + .95, KN(side=-.06, turn=.34, y=-.27, jaw=.66)), (W + 1.25, KN(jaw=.6)), (W + 1.65, KN(y=-.18, neck=.75, head=.12, jaw=.2, up=.6, op=.3, grip=.45)), (W + 2.35, P(y=-.05, neck=.3, op=.15, jaw=.12)), (4.4, N)], mk([W]), lambda v, s: (v.__setitem__(2, v[2] + .010 * np.sin(s * 34) * pulse(s, W, W + .1, W + 1.1, W + 1.4)), .3 * bump(s, [W + .05], .09))[1])

    # ---- 6, square: it leaps, flies once round on the spot with a beat for every side, then drops on the cross twice
    B4 = [W + .4 * i for i in range(4)]; X1, X2 = W + 2.7, W + 3.9; Y = lambda t_: .5 * PI * (t_ - W) / .4
    LAND = lambda **o: P(**{**dict(yaw=TAU, y=-.34, z=.04, pitch=.08, neck=.75, c=-.05, head=.05, op=1.05, flap=-.10, sweep=.05, jaw=.6, tl=.3, up=1.3, flare=1.), **o})
    def fly(v, s): k = smooth(.55, .85, s) * (1 - smooth(W + 2.25, W + 2.45, s)); ph = TAU * (s - W) / .4; v[12] -= .22 * k * np.cos(ph); v[0] += .07 * k * np.cos(ph + 2.); return -.35 * k * np.cos(ph - .9)
    play_('great6', 6.1, [(0, N), (.40, P(y=-.38, bend=.10, neck=.45, head=.1, op=.55, flap=.45, up=.3)), (.62, AIR(.35, op=.95, flap=.20, F=(.02, .10, .05, .7), Fr=(.02, .06, .05, .7), H=(.04, 0, -.10, .5), Hr=(.04, 0, -.16, .5), yaw=-.10)), (W, AIR(1.05, yaw=Y(W), roll=.18, op=.95, flap=.05, neck=.35, c=.1, turn=.4, jaw=.5, up=.8)), (W + .4, AIR(1.2, yaw=Y(W + .4), roll=.22, op=.95, flap=.05, neck=.35, c=.1, turn=.5, jaw=.5, up=.8)), (W + .8, AIR(1.25, yaw=Y(W + .8), roll=.22, op=.95, flap=.05, neck=.35, c=.1, turn=.5, jaw=.5, up=.8)), (W + 1.2, AIR(1.25, yaw=Y(W + 1.2), roll=.18, op=.95, flap=.05, neck=.35, c=.1, turn=.4, jaw=.5, up=.8)), (W + 1.65, AIR(1.3, yaw=TAU - .02, op=.95, flap=.10, neck=.2, up=.6)),
        (W + 2.30, AIR(1.45, yaw=TAU, pitch=-.12, op=1., flap=.38, neck=.25, c=.1, head=.25, jaw=.2, up=1.)), (X1, LAND()), (X1 + .13, LAND(y=-.42, flap=-.14)), (X1 + .52, P(yaw=TAU, y=-.36, bend=.08, neck=.4, op=.7, flap=.38, up=.7)), (X1 + .86, AIR(.75, yaw=TAU, pitch=-.10, op=1., flap=.42, neck=.2, head=.2, jaw=.25, up=1.)), (X2, LAND(y=-.36)), (X2 + .13, LAND(y=-.45, flap=-.15)), (X2 + .55, P(yaw=TAU, y=-.18, neck=.45, op=.4, flap=.05, jaw=.2, up=.4)), (6.1, pose_(yaw=TAU))], mk(B4 + [X1, X2]), fly)

    # ---- 7, cinder: five quick gobs of fire, pecked at five places; then a breath so deep that it swells, and everything goes up
    B5 = [W + .18 * i for i in range(5)]; big = W + 3.2; AN = (0., -.50, -.18, .22, .55); K = [(0, N), (.40, P(y=.0, z=-.12, neck=-.3, c=.45, head=.05, op=.3, flap=.15, up=.4)), (.84, P(y=.02, z=-.18, pitch=-.08, bend=-.10, neck=-.35, c=.60, head=.12, op=.45, flap=.30, jaw=.15, up=.8, flare=.5))]
    for t0, y_ in zip(B5, AN): K += [(t0, P(y=-.12, z=.08, pitch=.04, neck=.55, c=.05, head=.14, turn=y_ * 1.4, side=y_ * .12, op=.5, flap=.15, jaw=.70, up=.9, flare=.8))]
    def peck(v, s): k = bump(s, [x + .09 for x in B5[:-1]], .045); v[6] -= .30 * k; v[7] += .16 * k; v[10] -= .42 * k; q = pulse(s, W + 1.4, W + 2.4, big - .12, big - .02); v[2] += .006 * np.sin(s * 47) * q; v[36] += .5 * q * np.sin(s * 31); return .6 * bump(s, [big + .05], .10) - .3 * q * np.sin(s * 9)
    play_('great7', 5.8, K + [(B5[-1] + .14, P(y=-.10, z=.05, neck=.5, turn=.6, op=.45, flap=.12, jaw=.3, up=.7)), (W + 1.45, P(y=-.20, z=-.04, bend=.06, neck=.35, c=.1, head=.12, op=.35, flap=.0, jaw=.35, up=.5)), (W + 2.3, P(y=-.02, z=-.16, pitch=-.10, bend=-.16, neck=-.40, c=.70, head=.16, op=.55, flap=.42, jaw=.25, up=1.3, flare=.6)), (big - .22, P(y=.04, z=-.22, pitch=-.14, bend=-.20, neck=-.48, c=.80, head=.20, op=.62, flap=.55, sweep=-.1, jaw=.08, up=1.8, flare=.3)), (big, P(y=-.24, z=.12, pitch=.04, neck=.45, c=-.35, head=-.25, op=1.10, flap=-.02, jaw=.74, tl=.9, up=2., flare=1.2)), (big + .20, P(y=-.28, z=.12, pitch=.05, neck=.45, c=-.35, head=-.28, op=1.10, flap=-.12, jaw=.72, tl=.6, up=1.6, flare=1.2)), (big + .75, P(y=-.12, neck=.4, op=.5, flap=.05, jaw=.25, up=.5)), (5.8, N)], mk(B5 + [big]), peck)

    # ---- 8, last: one breath from side to side with the whole neck; in the middle it catches; then all the way back
    sw = lambda a_, y_=0., **o: P(**{**dict(y=-.18 + y_, z=.14, pitch=.08, side=a_ * .20, roll=-a_ * .05, neck=1.0, c=-.10, head=.03, turn=a_ * 1.35, jaw=.68, op=.70, flap=.10, opd=-.12 * a_, flapd=-.10 * a_, sweep=.10, tl=.5, tw=-.20 * a_, up=1., flare=1.), **o}); L_ = 1.36; C2 = W + 2.7
    def catch(v, s): k = pulse(s, W + .44, W + .54, W + .80, W + .92) + pulse(s, C2 + .44, C2 + .54, C2 + .80, C2 + .92); v[10] -= .56 * k; v[8] += .10 * k * np.sin(s * 26); v[6] -= .14 * k; v[36] -= .7 * k; v[8] += .02 * np.sin(s * 38) * (1 - k); return 0.
    play_('great8', 6.4, [(0, N), (.42, P(y=.03, z=-.12, pitch=-.08, bend=-.10, neck=-.30, c=.35, turn=-.3, op=.35, flap=.2, jaw=.1, up=.4)), (.80, P(y=.05, z=-.20, pitch=-.12, bend=-.14, side=-.10, neck=-.42, c=.55, head=.05, turn=-1.0, op=.55, flap=.34, jaw=.16, up=.9, flare=.4)), (W, sw(-1.)), (W + L_ / 2, sw(0, -.03)), (W + L_, sw(1.)), (W + L_ + .14, sw(1.08, jaw=.4)), (W + 1.95, P(y=-.02, z=-.10, bend=-.08, side=.10, neck=.05, c=.3, turn=.85, op=.4, flap=.2, jaw=.15, up=.6)), (W + 2.4, P(y=.05, z=-.20, pitch=-.12, bend=-.14, side=.12, neck=-.42, c=.55, head=.05, turn=1.05, op=.55, flap=.34, jaw=.14, up=1., flare=.5)), (C2, sw(1.)), (C2 + L_ / 2, sw(0, -.03)), (C2 + L_, sw(-1.)), (C2 + L_ + .14, sw(-1.06, jaw=.4)), (5.75, P(y=-.05, neck=.35, turn=-.35, op=.25, jaw=.12, up=.2)), (6.4, N)], mk([W, C2]), catch)

    # ---- its first bar is empty: down on its belly, the wings drawn over it like a tent; at the burst they are thrown open
    DN = dict(F=(.34, 0, .52, 0), Fr=(.34, 0, .44, 0), H=(.30, 0, .30, 0), Hr=(.30, 0, .22, 0)); TENT = lambda **o: pose_(**{**dict(y=-1.0, z=.02, bend=.10, neck=1.45, c=-.75, head=.55, turn=.9, jaw=.05, op=.14, flap=-.46, sweep=.30, tl=0., tw=.30), **DN, **o})
    play_('phase', 2.4, [(0, N), (.22, P(y=.02, z=-.12, pitch=-.08, neck=-.3, c=.1, head=-.3, turn=.2, jaw=.55, op=.45, flap=.25)), (.62, pose_(y=-.62, z=.06, pitch=.08, neck=.75, c=-.2, head=.15, turn=.35, jaw=.35, op=.75, flap=.10, F=(.26, 0, .38, 0), Fr=(.26, 0, .32, 0), H=(.24, 0, .24, 0), Hr=(.24, 0, .18, 0))), (1.0, TENT()), (1.27, TENT(y=-1.01)), (1.52, P(y=-.35, z=-.02, pitch=-.06, neck=.35, c=-.1, head=-.1, op=.95, flap=.30, jaw=.5, up=1.6, flare=.8)), (1.74, P(y=.02, z=-.14, pitch=-.14, bend=-.10, neck=-.20, c=-.35, head=-.50, op=1.10, flap=.36, jaw=.72, tl=.8, up=2., flare=1.2)), (1.95, P(y=.0, z=-.12, pitch=-.13, bend=-.10, neck=-.18, c=-.35, head=-.48, op=1.10, flap=.22, jaw=.70, tl=.7, up=1.6, flare=1.2)), (2.4, N)], None, lambda v, s: (v.__setitem__(5, v[5] + .012 * np.sin(s * 55) * pulse(s, .95, 1.1, 1.24, 1.3)), 0.)[1])

    # ---- its death: it tries to rise into the air, but nothing carries it; the forelegs give way, the breast strikes, the neck follows, the head last; then the fire goes out from the tail to the eyes
    LO = lambda q, **o: pose_(**{**dict(y=-1.02, z=.12, pitch=.02, side=.04, roll=.02, neck=2.02 + q, c=-1.12, head=-.06, turn=.30, jaw=.10, op=1.05, flap=-.02, tl=0., tw=.14), **DN, **o})
    play_('die', 4.5, [(0, N), (.30, P(y=.02, z=-.12, pitch=-.10, bend=-.08, neck=-.40, c=.10, head=-.35, turn=.25, jaw=.55, op=.60, flap=.30, up=.8)), (.62, REAR(.45, neck=-.30, c=-.1, head=-.40, turn=.1, op=1.05, flap=.45, jaw=.70, up=1.4, flare=1.)), (.88, REAR(.40, neck=-.10, c=-.1, head=-.30, turn=0, op=1.05, flap=.05, jaw=.60, up=.8, flare=.6)), (1.20, pose_(y=-.42, z=.06, pitch=.14, bend=.04, roll=.05, neck=.30, c=.05, head=-.05, turn=.10, jaw=.45, op=.95, flap=.30, tl=.3, F=(.26, 0, .34, 0), Fr=(.24, 0, .28, 0), H=(.20, 0, .16, 0), Hr=(.20, 0, .10, 0), up=.3)), (1.55, pose_(y=-.86, z=.12, pitch=.08, roll=.04, side=.03, neck=.62, c=-.05, head=-.10, turn=.18, jaw=.35, op=1.0, flap=.26, tl=.1, F=(.33, 0, .50, 0), Fr=(.33, 0, .42, 0), H=(.28, 0, .26, 0), Hr=(.28, 0, .20, 0))),
        (1.80, LO(-.80, c=-.35, y=-1.02, head=-.12, jaw=.28, op=1.0, flap=.16)), (2.10, LO(0., jaw=.22, flap=.06)), (2.24, LO(-.07, jaw=.18, flap=.0)), (2.42, LO(0., jaw=.12)), (2.8, LO(0., out=.30, flap=-.10)), (3.3, LO(0., out=.61, flap=-.26, op=1.0)), (3.95, LO(0., out=1., flap=-.29, op=.98)), (4.5, LO(0., out=1., flap=-.29, op=.98))], None, None)
