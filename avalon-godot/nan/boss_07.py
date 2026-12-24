"""Boss 7, the Thunder Smith of the copper mine: he forged the king's sword, was told to melt it, and kept one piece back.
A furnace grows out of his back with five copper rods that call the lightning; his hammer is his own anvil on a pole; on the door over his breast the sword glows, and its point is missing."""
from bosses import *
from beasts import _orb, _strip
from human import Human
from moves import Mover, kf, wave, pulse
from boss_09 import ember as embers
from boss_05 import tongues, press
from vu_bo import Way, danced
import copy

def ember(h): h = np.asarray(h, float); return embers(h) if h.ndim else embers(h[None])[0]

COPPER, VERD, SOOT, HIDE_, EMBER, VOLT = hexc('93512c'), hexc('4a8a7a'), hexc('1d1b1e'), hexc('33211a'), hexc('ff8a2a'), hexc('a8d8ff')
HL = .92                       # from the upper fist to the middle of the anvil (units of a man of 1.78 m)
def mix(a, b, k): k = np.clip(np.asarray(k, float), 0, 1)[..., None]; return np.asarray(a) * (1 - k) + np.asarray(b) * k


def copper(p, seed=0., green=.5):
    """Beaten copper: soot in the hollows, verdigris where rain stood."""
    n = fbm(p.v + seed, 5.); f = fbm(p.v + seed, 11.); q = fbm(p.v * [1., .35, 1.] + seed + 9., 7.); p.col = mix(COPPER * (.40 + 1.05 * f[:, None]), VERD * (.7 + .6 * f[:, None]), smooth(.54, .70, n) * min(green * 1.35, 1.)); p.col = mix(p.col, SOOT * .9, smooth(.52, .72, q) * .80); return p


def iron(p, seed=0.): p.col = hexc('5b5c63') * (.50 + .85 * fbm(p.v + seed, 7.)[:, None]); return p


def rivets(P, N, r): return [_orb(q + n * r * .1, r, 8 if r < .015 else 12, (1, 1, 1), stuff=METAL, col=COPPER * 1.1) for q, n in zip(P, N)]


def bolt(a, b, r, seed=0, n=8, wild=.09):
    """A thread of lightning: halved again and again, each half thrown aside; thin at its ends, with side branches that die away."""
    g = np.random.default_rng(seed); a, b = A(*a), A(*b); L = np.linalg.norm(b - a); q = np.stack([a, b]); w = wild * 1.5 * L; m_ = 3 if n < 12 else 4
    for _ in range(m_): mid = (q[1:] + q[:-1]) / 2 + g.normal(size=(len(q) - 1, 3)) * w * A(1, 1, .7); o = np.empty((len(q) * 2 - 1, 3)); o[::2] = q; o[1::2] = mid; q = o; w *= .56
    t = np.linspace(0, 1, len(q)); out = [tube(q, np.maximum(r * .62 * (.55 + .45 * np.sin(PI * t)) * g.uniform(.75, 1.2, len(q)), .0016), 5, stuff=BONE, col=VOLT, glow=.46)]
    for i in g.choice(np.arange(1, len(q) - 1), min(2 if n < 12 else 4, len(q) - 2), replace=False):
        d = unit(q[i + 1] - q[i - 1]) + g.normal(size=3) * .75; e = min(L * g.uniform(.12, .24), .30); s_ = np.linspace(0, 1, 5)[:, None]; f = q[i] + unit(d) * e * s_ + g.normal(size=(5, 3)) * e * .13 * s_; out.append(tube(f, np.maximum(r * .34 * (1 - .8 * s_[:, 0]), .0012), 4, stuff=BONE, col=VOLT * .92, glow=.36))
    return join(out)


def coals(p, seed=0., glow=.20):
    """Burning coal: dark crusts, and between them fire."""
    n = fbm(p.v + seed, 9.); h_ = np.clip(1.15 - 1.5 * n, 0, 1); p.stuff[:] = BONE; p.col = mix(ember(.10 + .75 * h_), hexc('1a0a07'), smooth(.52, .66, n)); p.glow = glow * (1 - smooth(.50, .66, n)) * (1 - .4 * h_); return p


@boss
def trum_07(): return smith('trum_07')


@boss
def trum_07_2(): return smith('trum_07_2', True)


def smith(name, rage=False):
    """rage: the furnace has burst. Two great flues have been torn out of it and stand over his shoulders like the horns of a bull, fire in their mouths and lightning from one to the other; the door on his breast hangs open, his skin has cracked like a cooling ingot, the anvil has split and only the lightning holds it together."""
    h = Human(3.30, wide=1.42, belly=.75, limb=1.62, headk=1.16, leg=.90, arm=1.14, seed=77); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; P = lambda x, y, z: A(x, y, z) * k; U = lambda x, y, z: A(x * k, up(y), z * k); H0, hk = J['head'], h.hk; g = np.random.default_rng(7); z = k * h.limb
    # ---- the man: burnt skin, bare arms, leather trousers, iron boots
    SK = '6a4c42'; h.trousers(col='3a2c26', low=.12, amp=.7); h.boots(.36, '2c2624', straps=2, buckle=COPPER, grow=.012 * k)
    h.shirt(.004 * k, .92, .004, .20, col='ffffff', amp=.25, tris=16000, open_neck=1.49); p = M.parts[-1]; n = fbm(p.v, 5.); p.col = mix(hexc(SK) * (.72 + .5 * fbm(p.v, 14.)[:, None]), SOOT * 1.3, smooth(.50, .75, n) * .7); p.stuff = np.full_like(p.stuff, SKIN); hot = lambda q, k_: (setattr(q, 'col', mix(q.col, ember(.66 - .34 * k_), k_)), setattr(q, 'glow', np.maximum(q.glow, .20 * k_)))
    if rage: hot(p, cracks(p.v, 3.0, .034, 6.))
    a_ = Clay(np.minimum(J['arm'], J['hand']) - .16 * k, np.maximum(J['arm'], J['hand']) + .16 * k, .007 * k); d, d2 = h.d, h.d2; S_, E, H_ = J['arm'], J['fore'], J['hand']; a_.cone(S_ - d * .02 * k, E, .060 * z, .043 * z, 0); a_.ball(S_ + d * .12 * k + P(0, 0, .018), A(.052, .070, .050) * z, .03 * k, turn=np.stack([unit(np.cross(d, (0, 0, 1))), d, A(0, 0, 1)], 1)); a_.cone(E, H_ + d2 * .01 * k, .047 * z, .030 * z, .02 * k); a_.ball(E + d2 * .08 * k, A(.045, .060, .043) * z, .03 * k)
    q = a_.part(10000, stuff=SKIN); q.col = mix(hexc(SK) * (.72 + .5 * fbm(q.v, 14.)[:, None]), SOOT * 1.3, smooth(.48, .72, fbm(q.v, 5.)) * .75); c_ = cracks(q.v, 3.6, .030, 3.) * smooth(E[1] + .10 * k, E[1] - .10 * k, q.v[:, 1]); q.glow = np.zeros(len(q.v)); hot(q, c_ if not rage else np.maximum(c_, cracks(q.v, 3.0, .034, 6.))); M.add(q, ['chest', 'claviL', 'armL', 'foreL', 'handL'], eps=.03, soft=8, mirror=True)
    h.hands('3a261c', glove=True, grow=.008 * k, tris=11000)
    # ---- cuffs of beaten copper, a coil wound round the upper arm
    c = Clay(np.minimum(E, H_) - .16 * k, np.maximum(E, H_) + .16 * k, .006 * k); X = np.linalg.norm(H_ - E); c.cone(E + d2 * X * .36, E + d2 * X * .90, .047 * z, .043 * z, 0); c.cone(E + d2 * X * .34, E + d2 * X * .40, .053 * z, .053 * z, .006); c.cone(E + d2 * X * .86, E + d2 * X * .92, .049 * z, .049 * z, .006); M.add(copper(c.part(4000, stuff=METAL), 2.), 'foreL', soft=0, mirror=True)
    t = np.linspace(0, 1, 150); R = frame(d); th = t * TAU * 5; rr = (.066 - .006 * t) * z + .010 * k; M.add(tube(S_ + d * (.10 + .11 * t)[:, None] * k + (R[:, 0] * np.cos(th)[:, None] + R[:, 1] * np.sin(th)[:, None]) * rr[:, None], .0085 * k, 8, stuff=METAL, col=COPPER), 'armL', soft=0, mirror=True)
    # ---- shoulders: two copper boiler ends, riveted
    c = Clay(S_ - .22 * k, S_ + .22 * k, .0075 * k); o = S_ + P(.004, .010, -.005); c.ball(o, A(.150, .125, .150) * k, 0); c.d = np.maximum(c.d, np.float32((o[1] - .035 * k - c.grid()[1]) + (c.grid()[0] - o[0]) * -.45)); c.bend(lambda v: (.012 * smooth(.62, .80, noise(v, 7. / k * 2)) + .0045 * (noise(v, 26.) - .5) - .0045 * np.exp(-((v[:, 2] - o[2]) / (.006 * k)) ** 2)) * k); c.d = np.maximum(c.d, -(c.d + .020 * k)); q = [copper(c.part(9000, stuff=METAL), 5.)]; ex = np.abs(q[0].v[:, 2] - o[2]) / k; q[0].col = mix(q[0].col, SOOT, .7 * smooth(.016, .006, ex) + .55 * smooth(.60, .78, noise(q[0].v, 7. / k * 2)))
    for i in range(9): b_ = -1.9 + 3.8 * i / 8; v = unit(A(np.cos(b_) * .9, .10 + .42 * np.cos(b_), np.sin(b_))); q += rivets([o + v * A(.150, .125, .150) * k], [v], .014 * k)
    aa = np.linspace(-.05, 2.75, 40); bd = c.onto(o + np.stack([np.cos(aa) * .152, np.sin(aa) * .127, 0 * aa], 1) * k, .003 * k); q.append(tube(bd, np.tile([.020 * k, .0065 * k], (40, 1)), 8, ref=(0, 0, 1), stuff=METAL, col=hexc('5b5c63') * .8)); nn = unit(bd - o); q += [_orb(bd[i_] + nn[i_] * .006 * k + P(0, 0, e_ * .011), .0062 * k, 8, (1, 1, 1), stuff=METAL, col=COPPER * 1.1) for i_ in range(2, 39, 4) for e_ in (1, -1)]; M.add(join(q), ['claviL', 'armL'], eps=.04, soft=0, mirror=True)      # an iron strap across the seam
    # ---- the apron: thick hide, burnt at the hem
    h.skirt(up(1.06), .30, .10 * k, 5, .014 * k, 'ffffff', grow=.030 * k, rows=42, cols=88, thick=.020, a0=-1.05, a1=1.05, stuff=LEATHER, edgefn=lambda Q: .05 * k * np.sin(Q * 5) + .03 * k * np.sin(Q * 13)); q = M.parts[-1]; q.col = HIDE_ * (.55 + .9 * fbm(q.v, 4.)[:, None]); q.col = mix(q.col, SOOT * .6, smooth(.62, .34, q.v[:, 1] + .15 * fbm(q.v, 6.)))
    AP = q; an_ = np.arctan2(q.v[:, 0], q.v[:, 2]); seam = np.max([np.exp(-((an_ - s_) / .012) ** 2) for s_ in (-.62, 0., .62)], 0); q.col = mix(q.col, SOOT * .35, seam * .8); q.col = mix(q.col, hexc('6a4a34') * (.6 + .6 * fbm(q.v, 9.)[:, None]), .55 * smooth(.60, .72, fbm(q.v + 7., 3.2))); q.col = mix(q.col, SOOT * .3, .8 * smooth(.60, .70, fbm(q.v + 3., 6.5)))
    singe = lambda q, lo_: (lambda y_: (setattr(q, 'col', mix(q.col, hexc('0d0908'), smooth(lo_ + .16, lo_ + .03, y_))), hot(q, .85 * smooth(lo_ + .035, lo_ - .05, y_) * smooth(.36, .58, fbm(q.v + 4., 11.)))))(q.v[:, 1] + .20 * (fbm(q.v, 6.) - .5))
    if rage: q.col *= .55; singe(q, .40)
    h.skirt(up(1.04), .62, .07 * k, 6, .014 * k, 'ffffff', grow=.024 * k, rows=26, cols=112, thick=.016, a0=1.0, a1=TAU - 1.0, stuff=LEATHER, edgefn=lambda Q: .06 * k * np.sin(Q * 7)); q = M.parts[-1]; q.col = hexc('3b2a22') * (.6 + .8 * fbm(q.v, 4.)[:, None])
    if rage: q.col *= .6; singe(q, .92)
    _, pb, nb = h.band(h.trunk, up(1.045), .062 * k, .016 * k, '2f1d14', ['hips', 'spine'], lift=.036 * k); h.buckle(pb[0], nb[0], .055 * k, COPPER, 'hips', round_=True)
    lay = lambda a_, y_: (lambda v, m_: (v[m_].mean(0), unit(A(np.sin(a_), .08, np.cos(a_)))))(AP.v, np.argsort((np.arctan2(AP.v[:, 0], AP.v[:, 2]) - a_) ** 2 * k * k * .16 + (AP.v[:, 1] - y_) ** 2 - .002 * np.hypot(AP.v[:, 0], AP.v[:, 2]))[:6])      # a place on the outside of the apron
    aw = AP.w; near_ = lambda v: aw[((AP.v[None] - v[:, None]) ** 2).sum(-1).argmin(1)]
    for row, (y0_, n_, w_, h_) in enumerate(((up(.80), 9, .052, .085), (up(.70), 10, .052, .085), (up(.60), 11, .052, .085))):      # three rows of iron scales, riveted on where the sparks fall thickest
        for j in range(n_):
            a_ = (j - (n_ - 1) / 2) * .175 + (.04 if row % 2 else 0.); o, nn = lay(a_, y0_); s_ = unit(np.cross((0, 1, 0), nn)); u_ = np.cross(nn, s_); X_ = np.stack([s_, u_, nn], 1); q = box((0, 0, 0), (w_ * 1.7 * k, h_ * 1.15 * k, .010 * k), None, .004 * k, stuff=METAL).map(X_ @ rot((1, 0, 0), -.12), o + nn * .016 * k); iron(q, row + j * .7); q.col *= (.55 if (j + row) % 4 else .32); q.col = mix(q.col, COPPER * .8, .5 * ((j * 7 + row * 3) % 5 == 0)); q = join([q] + rivets([o + nn * .024 * k + u_ * .036 * k + s_ * e_ * .030 * k for e_ in (1, -1)], [nn] * 2, .0065 * k)); M.add(q, w=near_(q.v))
    # ---- the furnace door on his breast, and in it the sword he was told to melt; its point is missing
    c = h.trunk.like(); c.d -= .030 * k; x, y, zz = c.grid(); c.d = np.maximum(c.d, np.float32(np.maximum(np.maximum(np.abs(x) - .150 * k, y - up(1.385)), np.maximum(up(1.075) - y, .02 - zz)))); q = iron(c.part(9000, stuff=METAL), 3.); M.add(q, ['chest', 'spine'], eps=.05, soft=10); DZ = lambda xx, yy: float(h.trunk.hit(U(xx, yy, .33)[None], A(0, 0, -1)[None], .036 * k)[0][2])
    line = lambda a, b, w, lift=.004, **o: tube(np.stack([[*(U(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0)[:2]), DZ(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) + lift * k] for t in np.linspace(0, 1, 9)]), np.tile([.007 * k, w * k], (9, 1)), 6, ref=(0, 0, 1), **o)
    def pane(x0, x1, y0, y1, lift, nx, ny): return np.array([[[U(x_, y_, 0)[0], U(x_, y_, 0)[1], DZ(x_, y_) + lift * k] for x_ in np.linspace(x0, x1, nx)] for y_ in np.linspace(y1, y0, ny)])
    q = coals(sheet(pane(-.112, .112, 1.112, 1.350, .007, 15, 17), .006 * k, A(0, 0, 1), stuff=BONE), 2., .24); M.add(q, ['chest', 'spine'], eps=.05, soft=4)      # the fire behind the door
    HG = A(*U(-.120, 1.230, 0)[:2], DZ(-.120, 1.23) + .020 * k); sk.add('cua', 'chest', HG, HG + P(.24, 0, 0), .02); pad(sk, M); q = iron(sheet(pane(-.118, .118, 1.106, 1.356, .020, 21, 23), .013 * k, A(0, 0, 1), stuff=METAL), 4.); q.col *= .62; do = [q]
    steel = dict(stuff=BONE, col=ember(.42), glow=.20); bl = line((0, 1.300), (.0, 1.146), .0225, .034, **steel); bl.col = np.where((np.abs(bl.v[:, 0]) < .006 * k)[:, None], ember(.80), ember(.28 + .3 * noise(bl.v, 9.))); do += [bl, line((-.0155, 1.150), (-.005, 1.129), .0085, .034, **steel), line((.005, 1.150), (.014, 1.141), .0075, .034, **steel)]      # the king's sword: it breaks off where the point should be
    do += [line((-.058, 1.303), (.058, 1.303), .0085, .038, stuff=METAL, col=COPPER), line((0, 1.306), (0, 1.334), .0072, .036, stuff=METAL, col=hexc('3a2418')), _orb(A(*U(0, 1.341, 0)[:2], DZ(0, 1.341) + .042 * k), .0115 * k, 10, (1, 1, .7), stuff=METAL, col=COPPER * 1.1)]
    do += [line((-.106, y_), (.106, y_), .010, .029, stuff=METAL, col=COPPER * .85) for y_ in (1.122, 1.349)] + rivets([A(*U(x_, y_, 0)[:2], DZ(x_, y_) + .037 * k) for x_ in (-.09, -.03, .03, .09) for y_ in (1.122, 1.349)], [A(0, 0, 1)] * 8, .0085 * k) + [tube([HG + A(0, y_ - .030 * k, 0), HG + A(0, y_ + .030 * k, 0)], .011 * k, 10, n=4, stuff=METAL, col=COPPER) for y_ in (-.09 * k, .09 * k)] + [tube([HG + A(.205 * k, -.03 * k, .012 * k), HG + A(.205 * k, 0, .045 * k), HG + A(.205 * k, .03 * k, .012 * k)], .007 * k, 7, n=8, stuff=METAL, col=COPPER)]; M.add(join(do), 'cua', soft=0)
    M.add(join([line(a, b, .012, .002, stuff=METAL, col=COPPER) for a, b in (((-.135, 1.095), (-.135, 1.365)), ((.135, 1.095), (.135, 1.365)), ((-.135, 1.365), (.135, 1.365)), ((-.135, 1.095), (.135, 1.095)))] + rivets([A(*U(x_, y_, 0)[:2], DZ(x_, y_) + .010 * k) for x_ in (-.135, .135) for y_ in (1.095, 1.185, 1.275, 1.365)], [A(0, 0, 1)] * 8, .015 * k)), ['chest', 'spine'], eps=.05, soft=4)
    for e in (1, -1): h.strap(h.trunk, [U(e * .13, 1.36, .16), U(e * .15, 1.43, .02), U(e * .12, 1.34, -.16)], .024 * k, '2f1d14', 'chest', thick=.010 * k, lift=.018 * k)
    # ---- the mask: a riveted pot with a slit; under it a beard of copper wire
    he = Clay((-.18, -.12, -.20), (.18, .30, .22), .0055); he.cone((0, .000, .004), (0, .150, .000), .118, .112, 0, flat=(.96, 1, 1.10)); he.ball((0, .150, .0), (.110, .080, .122), .015); he.d = np.maximum(he.d, np.float32(-.045 - he.grid()[1])); he.path([(0, .235, -.05), (0, .205, .09), (0, .09, .133), (0, -.03, .130)], [.012] * 4, .012); he.block((0, .108, .15), (.085, .013, .06), .004, 0, op='-'); he.bend(lambda v: .0055 * smooth(.60, .80, noise(v, 24.)) + .0016 * (noise(v, 70.) - .5)); q = [iron(he.part(15000, stuff=METAL), 9.), _strip([(-.080, .108), (.080, .108)], .112, .024)]; q[1].stuff[:] = BONE; q[1].col[:] = VOLT if not rage else ember(.12); q[1].glow = np.full(len(q[1].v), .26); v = q[0].v; sc_ = smooth(.80, .90, noise(v * [6, 60, 6] + v[:, [1, 1, 1]] * 25, 1.)); q[0].col = mix(q[0].col, hexc('a7a9b0'), .55 * sc_); q[0].col = mix(q[0].col, hexc('4a2616'), .65 * smooth(.52, .70, fbm(v + 4., 9.)) * smooth(.16, .02, v[:, 1])); q[0].col = mix(q[0].col, SOOT * .7, .7 * smooth(.60, .80, noise(v, 24.)) + .6 * smooth(.02, .0, np.abs(v[:, 1] - .108)) * (v[:, 2] > .09))
    an = np.linspace(-.12, PI + .12, 30); bd = he.onto(np.stack([np.cos(an) * .119, .150 + np.sin(an) * .092, 0 * an - .012], 1), .0015); q.append(tube(bd, np.tile([.0150, .0042], (30, 1)), 8, ref=(0, 0, 1), stuff=METAL, col=COPPER * .75)); q += rivets(bd[2:-1:3], unit(bd[2:-1:3] - A(0, .145, -.012)), .0062)
    sp = np.array([(.030 + .010 * np.sin(j * 2.3), .222 - .010 * j, .040 + .0125 * j) for j in range(7)]); q += [_orb(he.onto(p_[None], .0005)[0], .0058, 7, (1, .7, 1), stuff=METAL, col=hexc('8a7f78') * (.7 + .1 * (j % 4))) for j, p_ in enumerate(sp)]      # a split, closed with beads of weld
    q += [tube([(e * .030, .072 - .014 * j, .134), (e * .052, .074 - .014 * j, .126), (e * .072, .078 - .014 * j, .113)], [.0036, .0044, .003], 7, n=8, stuff=METAL, col=SOOT * .6) for e in (1, -1) for j in range(5)] + [tube([(-.088, .138, .098), (-.045, .146, .130), (0, .141, .141), (.045, .146, .130), (.088, .138, .098)], [.007, .010, .012, .010, .007], 9, n=20, stuff=METAL, col=COPPER * .9)]      # vents and a brow of copper
    b_ = np.arange(22) / 22 * TAU; q += rivets(np.stack([np.sin(b_) * .116, 0 * b_ - .020, np.cos(b_) * .132], 1), np.stack([np.sin(b_), 0 * b_, np.cos(b_)], 1), .008) + [tube([(e * .105, .120, .0), (e * .150, .125, -.005)], [.034, .026], 12, stuff=METAL, col=COPPER) for e in (1, -1)]; h.onhead(join(q))
    M.add(join([shard_ for shard_ in [tube(curve([H0 + A(x_ * .8, -.030, .100 - abs(x_) * .5) * hk, H0 + A(x_ * 1.5, -.13, .150 - abs(x_) * .4) * hk, H0 + A(x_ * 1.5, -.22 + abs(x_) * .5, .150 - abs(x_) * .4) * hk + A(g.normal() * .02, 0, .02)], 13), np.linspace(.0085, .003, 13) * hk, 6, stuff=METAL, col=COPPER * g.uniform(.7, 1.25)) for x_ in np.linspace(-.088, .088, 43)]]), ['head', 'neck'], eps=.04, soft=0)
    if rage: q = M.parts[-1]; hot(q, smooth(H0[1] - .10 * hk, H0[1] - .20 * hk, q.v[:, 1]) * .9)      # the wire is red-hot at its ends
    for i, x_ in enumerate((-.055, 0, .055)): top = H0 + A(x_ * 1.3, -.17, .150) * hk; hung(sk, M, 'rau%d_' % i, 'head', top, .17 * k, join([tube([[0, 0, 0], [0, -.10 * k, 0]], [.016 * k, .010 * k], 7, n=5, stuff=METAL, col=COPPER), lathe([(0, .012), (.020, .010), (.022, -.010), (0, -.014)], 9, stuff=METAL, col=hexc('5b5c63')).map(None, (0, -.05 * k, 0), k)]))
    # ---- the furnace on his back: a boiler with a barred mouth on each side, its pipe, five copper rods
    B0 = U(0, 1.235, -.325); bo = [copper(lathe(np.array([(0, .345), (.075, .340), (.150, .300), (.190, .235), (.195, .200), (.205, .195), (.205, .165), (.195, .160), (.200, -.120), (.210, -.125), (.210, -.160), (.195, -.165), (.150, -.225), (0, -.240)]) * k, 52, stuff=METAL), 8., .8 if not rage else .3).map(None, B0)]
    for y_ in (.180, -.142): b_ = np.arange(18) / 18 * TAU; bo += rivets(B0 + np.stack([np.sin(b_) * .207, 0 * b_ + y_, np.cos(b_) * .207], 1) * k, np.stack([np.sin(b_), 0 * b_, np.cos(b_)], 1), .013 * k)
    for a0 in (PI, PI - 1.15, PI + 1.15):
        v = A(np.sin(a0), 0, np.cos(a0)); s_ = np.cross((0, 1, 0), v); o = B0 + v * .190 * k; bo += [coals(_orb(o, .072 * k, 22, (1, 1, 1), stuff=BONE), a0, .24)] + [tube([o + v * .020 * k + s_ * w_ * k + A(0, -.085 * k, 0), o + v * .066 * k + s_ * w_ * k, o + v * .020 * k + s_ * w_ * k + A(0, .085 * k, 0)], .010 * k, 6, n=7, stuff=METAL, col=SOOT * 1.6) for w_ in (-.045, -.015, .015, .045)]
        e = np.arange(20) / 20 * TAU; bo.append(tube(o + (s_ * np.cos(e)[:, None] + A(0, 1, 0) * np.sin(e)[:, None]) * .088 * k + v * .012 * k, .015 * k, 7, closed=True, stuff=METAL, col=COPPER))
    if rage:      # it has burst: seams of fire run over the boiler
        cc = cracks(bo[0].v, 2.6, .05, 4.); hot(bo[0], cc)
    M.add(join(bo), 'chest', soft=0); FIRES, HORN, BOLTS = [], [], []
    for e, S0 in ((1, 'L'), (-1, 'R')):      # a pair of bellows under the boiler: boards of wood, folds of hide; the outer board moves
        o = B0 + P(e * .070, -.195, .10); X_ = rot((0, 0, 1), e * .30); sk.add('be' + S0, 'chest', o, o + X_ @ P(0, -.26, 0), .03); pad(sk, M); shp = [(-.030, 0), (-.085, -.10), (-.095, -.19), (-.060, -.27), (.0, -.29), (.060, -.27), (.095, -.19), (.085, -.10), (.030, 0)]; n_ = 13
        G = np.array([[X_ @ A(e * (.012 + .085 * t * min(-y_ / .20, 1.)), y_, x_ * (1.0 if j % 2 == 0 else .84)) * k + o for x_, y_ in curve([(a_, b_, 0) for a_, b_ in shp], 25)[:, :2]] for j, t in enumerate(np.linspace(0, 1, n_))]); q = sheet(G, .006 * k, None, stuff=LEATHER, col=HIDE_ * .8); T_ = np.concatenate([np.repeat(np.linspace(0, 1, n_), 25)] * 2); T_ = np.r_[T_, np.full(len(q.v) - len(T_), .5)]; T_[2 * n_ * 25:] = [T_[np.argmin(((G.reshape(-1, 3) - v) ** 2).sum(1))] for v in q.v[2 * n_ * 25:]]; W_ = np.zeros((len(q.v), len(sk.names))); W_[:, sk.i('be' + S0)] = T_; W_[:, sk.i('chest')] = 1 - T_; M.add(q, w=W_)
        for x_, b_ in ((.006, 'chest'), (.104, 'be' + S0)): M.add(join([box(o + X_ @ P(e * x_, -.155, 0), (.014 * k, .27 * k, .165 * k), None, .006, stuff=WOOD, col=hexc('4a3020')).map(None) if False else tube([o + X_ @ P(e * (x_ if y_ < -.1 else .012 + (x_ - .012) * .3), y_, 0) for y_ in (-.005, -.10, -.19, -.285)], np.array([[.030, .012], [.088, .012], [.098, .012], [.045, .012]]) * k, 10, ref=(0, 0, 1), n=14, stuff=WOOD, col=hexc('4a3020')), _orb(o + X_ @ P(e * (x_ + .010), -.19, 0), .020 * k, 10, (.6, 1, 1), stuff=METAL, col=COPPER)]), b_, soft=0)
    FW = B0 + P(.0, .02, -.262); sk.add('banh', 'chest', FW, FW + P(0, 0, -.1), .03); pad(sk, M); e = np.arange(44) / 44 * TAU; ring = lambda r, w_, c_: tube(FW + np.stack([np.cos(e) * r, np.sin(e) * r, 0 * e], 1) * k, w_ * k, 8, closed=True, stuff=METAL, col=c_)
    M.add(join([ring(.150, .013, COPPER), ring(.036, .012, COPPER * 1.1)] + [tube([FW + P(np.cos(b_) * .03, np.sin(b_) * .03, 0), FW + P(np.cos(b_ + .35) * .09, np.sin(b_ + .35) * .09, 0), FW + P(np.cos(b_) * .148, np.sin(b_) * .148, 0)], .008 * k, 7, n=9, stuff=METAL, col=hexc('5b5c63')) for b_ in np.arange(6) / 6 * TAU] + [box((0, 0, 0), (.026 * k, .020 * k, .022 * k), None, .003, stuff=METAL, col=COPPER * .9).map(rot((0, 0, 1), b_), FW + P(np.cos(b_) * .168, np.sin(b_) * .168, 0)) for b_ in np.arange(18) / 18 * TAU]), 'banh', soft=0); M.add(tube([FW + P(0, 0, .09), FW + P(0, 0, -.02)], .016 * k, 10, stuff=METAL, col=hexc('5b5c63')), 'chest', soft=0)      # a fly-wheel that never stands still while he lives
    for e_, S0 in ((1, 'L'), (-1, 'R')):
        if not rage: pts = [B0 + P(e_ * .115, .235, -.06), B0 + P(e_ * .155, .33, -.07), B0 + P(e_ * .175, .43, -.07)]; rr_ = [.040, .036, .044]; fl_ = (.13, .032)
        else: pts = [B0 + P(e_ * .115, .235, -.06), B0 + P(e_ * .29, .36, -.08), B0 + P(e_ * .50, .50, -.08), B0 + P(e_ * .64, .72, -.05), B0 + P(e_ * .60, 1.00, .02)]; rr_ = [.066, .076, .070, .060, .062]; fl_ = (.30, .058)
        nm = 'ong' + S0; sk.add(nm, 'chest', pts[0], pts[-1], .04); pad(sk, M); c_ = curve(pts, 34 if rage else 14); q = copper(tube(c_, np.interp(np.linspace(0, 1, len(c_)), np.linspace(0, 1, len(rr_)), rr_) * k, 18, stuff=METAL), 3. * e_, .5); th = [q]; tg = unit(np.gradient(c_, axis=0))
        if rage: hot(q, smooth(.70, 1., np.linspace(0, 1, len(c_))[np.argmin(((q.v[:, None] - c_[None]) ** 2).sum(-1), 1)]) * .8 * noise(q.v, 6.) + .8 * cracks(q.v, 2.6, .034, 2.))
        for f_ in ((.12, .32, .52, .72, .90) if rage else (.25, .9)): i_ = int(f_ * (len(c_) - 1)); X_ = frame(tg[i_]); b_ = np.arange(26) / 26 * TAU; r_ = np.interp(f_, np.linspace(0, 1, len(rr_)), rr_) * k; th += [tube(c_[i_] + (X_[:, 0] * np.cos(b_)[:, None] + X_[:, 1] * np.sin(b_)[:, None]) * r_ * 1.04, .013 * k, 8, closed=True, stuff=METAL, col=COPPER * .8 if not rage else hexc('5b5c63'))] + rivets([c_[i_] + (X_[:, 0] * np.cos(a_) + X_[:, 1] * np.sin(a_)) * r_ * 1.2 for a_ in np.arange(8) / 8 * TAU], [X_[:, 0] * np.cos(a_) + X_[:, 1] * np.sin(a_) for a_ in np.arange(8) / 8 * TAU], .010 * k)
        M.add(join(th), nm, soft=0); ln = ('lua' if not rage else 'lua2') + S0; sk.add(ln, nm, pts[-1], pts[-1] + P(0, .1, 0), .03); pad(sk, M); M.add(tongues(5 + e_, 7 if rage else 4, fl_[0] * k, fl_[1] * k).map(None, pts[-1] - tg[-1] * .02 * k), ln, soft=0); FIRES.append((ln, nm, np.concatenate([c_[::-1], [B0 + P(e_ * .06, .05, 0), B0 + P(e_ * .06, -.17, 0)]]))); HORN.append(pts[-1])
    if rage:
        mid = (HORN[0] + HORN[1]) / 2; sk.add('ho', 'chest', mid, mid + P(0, .1, 0), .03)
        for S0 in 'LR': sk.add('ho' + S0, 'chest', mid, mid + P(0, .1, 0), .03)
        pad(sk, M); q = join([bolt(HORN[0] + P(-.02, .05 + .10 * j, 0), HORN[1] + P(.02, .05 + .10 * j, 0), (.012 - .004 * j) * k, 300 + j, 30, .070) for j in range(3)] + [bolt(HORN[0] + (HORN[1] - HORN[0]) * t_, HORN[0] + (HORN[1] - HORN[0]) * t_ + P(g.normal() * .06, .12 + .08 * g.random(), g.normal() * .05), .005 * k, 320 + i, 7) for i, t_ in enumerate((.24, .74))]); W_ = np.zeros((len(q.v), len(sk.names))); W_[q.v[:, 0] > mid[0], sk.i('hoL')] = 1; W_[q.v[:, 0] <= mid[0], sk.i('hoR')] = 1; M.add(q, w=W_); BOLTS += [('hoL', 'ho', HORN[0], mid), ('hoR', 'ho', HORN[1], mid)]
    TIP = []
    for i, (a_, L_) in enumerate(((-.95, .60), (-.48, .80), (0., .98), (.48, .80), (.95, .60)) if not rage else ((-1.45, .56), (-.70, .44), (0., .52), (.70, .44), (1.45, .56))):
        ar = (-.95, -.48, 0., .48, .95)[i]; r0 = B0 + P(np.sin(ar) * .12, .285 - .05 * abs(ar), -.01); dr = unit(A(np.sin(a_) * .85, 1, -.16)); r1 = r0 + dr * L_ * k; TIP.append(r1); rod_ = 'cot%d' % i; sk.add(rod_, 'chest', r0, r1, .03); pad(sk, M); t = np.linspace(0, 1, 110); F_ = frame(dr); th = t * TAU * 6
        q = [tube([r0 - dr * .03 * k, r0 + dr * L_ * .5 * k, r1], [.022 * k, .017 * k, .010 * k], 8, n=10, stuff=METAL, col=COPPER), tube(r0 + dr * (.10 + .20 * t)[:, None] * k + (F_[:, 0] * np.cos(th)[:, None] + F_[:, 1] * np.sin(th)[:, None]) * .034 * k, .0075 * k, 7, stuff=METAL, col=COPPER * 1.15), _orb(r1, .036 * k, 16, (1, 1, 1), stuff=BONE, col=VOLT, glow=.30)]
        q += [lathe(np.array([(0, .012), (.050 - .006 * j, .008), (.050 - .006 * j, -.008), (0, -.012)]) * k, 22, stuff=BONE, col=hexc('d8d2c4')).map(frame(dr) @ rot((1, 0, 0), PI / 2), r0 + dr * (.40 + .055 * j) * k * min(1, L_ / .56)) for j in range(3)] + [bolt(r1, r1 + unit(A(np.sin(a_ + s) * 1., .55, g.normal() * .7)) * .16 * k, .0065 * k, 10 * i + j) for j, s in enumerate((-1., .0, 1.))]; M.add(join(q), rod_, soft=0)
    for i in range(4 if not rage else 0):      # lightning from rod to rod: each end has its own bone, so that it can run home into the furnace when he dies
        a, b = TIP[i], TIP[i + 1]; na, nb = 'set%da' % i, 'set%db' % i; ra, rb = sk.at('cot%d' % i), sk.at('cot%d' % (i + 1)); sk.add(na, 'chest', ra, ra + P(0, .05, 0), .02); sk.add(nb, 'chest', rb, rb + P(0, .05, 0), .02); pad(sk, M); q = bolt(a + P(.004, .003, .005), b + P(-.004, .003, .005), .0085 * k, 60 + i, 14, .075); T_ = np.clip((q.v - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); W_ = np.zeros((len(q.v), len(sk.names))); W_[:, sk.i(na)] = 1 - T_; W_[:, sk.i(nb)] = T_; M.add(q, w=W_); BOLTS += [(na, 'cot%d' % i, a, b), (nb, 'cot%d' % (i + 1), a, b)]
    # ---- what hangs at his belt: tongs, a cold bar, a ring of nails
    for i, (x_, zz_, th_) in enumerate(((.225, .06, 0), (-.225, .04, 1), (.20, -.10, 2))):
        top = U(x_, 1.02, zz_); th = [join([tube([[-.012 * k, 0, 0], [.018 * k, -.20 * k, 0], [-.014 * k, -.30 * k, 0]], .009 * k, 6, n=8, stuff=METAL, col=SOOT * 2), tube([[.012 * k, 0, 0], [-.018 * k, -.20 * k, 0], [.014 * k, -.30 * k, 0]], .009 * k, 6, n=8, stuff=METAL, col=SOOT * 2)]), join([box((0, -.14 * k, 0), (.030 * k, .26 * k, .018 * k), None, .003, stuff=METAL, col=hexc('5b5c63')), box((0, -.25 * k, 0), (.032 * k, .05 * k, .020 * k), None, .003, stuff=BONE, col=ember(.35), glow=.20)]), join([tube([[np.sin(q_) * .03 * k, -.02 * k, 0], [np.sin(q_) * .06 * k, -.15 * k, .01 * k * i_]], [.006 * k, .002 * k], 5, stuff=METAL, col=COPPER) for i_, q_ in enumerate(np.linspace(-1.2, 1.2, 6))])][th_]; hung(sk, M, 'do%d_' % i, 'hips', top, .28 * k, th)
    # ---- the hammer: his anvil on a pole bound with copper
    s_ = k; an = Clay(A(-.15, -.21, -.40) * s_, A(.15, .19, .44) * s_, .0058 * s_); an.block((0, .075 * s_, -.03 * s_), A(.092, .078, .238) * s_, .005 * s_, 0); an.cone((0, .085 * s_, .18 * s_), (0, .110 * s_, .40 * s_), .082 * s_, .012 * s_, .03 * s_); an.block((0, -.045 * s_, -.02 * s_), A(.056, .078, .115) * s_, .010 * s_, .022 * s_); an.block((0, -.150 * s_, -.02 * s_), A(.110, .036, .190) * s_, .005 * s_, .010 * s_); an.block((0, .158 * s_, -.03 * s_), A(.099, .012, .246) * s_, .003 * s_, .004 * s_)
    q = iron(an.part(26000, stuff=METAL), 1.); q.col *= .52; rub = smooth(.140 * s_, .165 * s_, q.v[:, 1]); q.col = mix(q.col, hexc('8d8f96') * (.6 + .6 * fbm(q.v * [1, 1, .2], 18.)[:, None]), rub * .7); q.col = mix(q.col, hexc('5a2f1c'), .55 * smooth(.56, .70, fbm(q.v + 2., 5.)) * (1 - rub)); c_ = cracks(q.v, 2.6, .010 if not rage else .013, 5.); q.col = mix(q.col, VOLT, c_ * .9); q.glow = c_ * (.12 if not rage else .26)
    sp_ = q.v[:, 2] + .035 * k * np.sin(q.v[:, 1] * 22 / k) + .02 * k
    if rage: q.v = q.v * 1.10 + A(0, .012, .022) * k * np.where(sp_ > 0, 1, -1)[:, None]; w_ = smooth(.014 * k, .003, np.abs(sp_)); q.col = mix(q.col, VOLT, w_); q.glow = np.maximum(q.glow, w_ * .30)      # split across, held by the lightning      # the anvil's face looks ahead of the pole
    HM = [q.map(rot((0, 1, 0), PI), (0, (HL + .06) * k, 0)), tube([[0, -.50 * k, 0], [0, .2 * k, 0], [0, (HL + .02) * k, 0]], .0225 * k, 14, n=20, stuff=WOOD, col=hexc('3d2a1c')), lathe(np.array([(0, .02), (.034, .015), (.040, -.01), (.028, -.045), (0, -.05)]) * k, 12, stuff=METAL, col=COPPER).map(None, (0, -.51 * k, 0))]
    HM += [lathe(np.array([(.022, .03), (.034, .025), (.034, -.025), (.022, -.03)]) * k, 12, stuff=METAL, col=COPPER).map(None, (0, y_ * k, 0)) for y_ in (-.22, .22, .58, HL - .22)] + [tube(np.stack([np.cos(t_ := np.linspace(0, TAU * 7, 200)) * .031, np.linspace(HL - .42, HL - .24, 200), np.sin(t_) * .031], 1) * k, .0085 * k, 5, stuff=METAL, col=COPPER * 1.1)]
    b_ = np.arange(8) / 8 * TAU; HM += [box((e * .097 * k, (HL + .135) * k, z_ * k), (.012 * k, .05 * k, .05 * k), None, .003, stuff=METAL, col=COPPER) for e in (1, -1) for z_ in (-.12, .06, .22)]      # copper cramps on its cheeks
    if rage: HM += [bolt((e * .10 * k, (HL + .06 + .10 * j) * k, -.10 * k), (e * .10 * k, (HL + .10 + .05 * j) * k, .16 * k), .007 * k, 400 + 7 * j + e, 9, .10) for e in (1, -1) for j in range(2)]
    h.held(join(HM), 'R')
    for q in sk.springs:
        if q['root'].startswith('do'): q['kind'] = 'hair'      # what hangs at the belt lies on the ground and on his thighs, not in them
    sk.shield('root', (0, -30, -1), (0, -30, 1), 30.10); return motion(h, k, sk, M, name, rage, FIRES, BOLTS, B0)


def pose_(x=0., y=0., z=0., hip=(0, -.03, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.08, .08, 0, 0), R=(.08, -.08, 0, 0), at=(-.40, .98, .26), u=(-.42, .80, .22), f=(-.3, .1, 1), lg=(.42, .90, .16), ls=(.1, .25, 1.), w=0., rod=0., jaw=0., gap=.36, spin=0., door=0., pump=0., hn=0.):
    """One pose in units of the body. at, u: the upper fist and where the pole points; f: where the anvil's face looks; lg, ls: the left fist when it is free; w: 1 when it holds the pole too; rod: how far the rods spread. spin: turns of the whole body; door: how far the furnace door stands open; pump: the bellows; hn: the horns lie folded behind him."""
    return np.array([x, y, z, *hip, *hr, *head, *L, *R, *at, *u, *f, *lg, *ls, w, rod, jaw, gap, spin, door, pump, hn], float)


def motion(h, k, sk, M, name='trum_07', rage=False, FIRES=(), BOLTS=(), B0=None):
    m = Mover(h, .12); C = Clips(sk); now = dict(t=0., beats=[], secs=1., live=1., ajar=1. if rage else 0.); HANG = [q['root'] for q in sk.springs if q.get('kind') == 'hang']
    slerp = lambda R0, R1, q: R0 @ Rotation.from_rotvec(Rotation.from_matrix(R0.T @ R1).as_rotvec() * q).as_matrix()
    def align(a, b): ax = np.cross(a, b); n_ = np.linalg.norm(ax); return rot(ax / n_, np.arctan2(n_, a @ b)) if n_ > 1e-7 else np.eye(3)
    def put(p, b, G1, o): p.face(b, G1); Gr, r0 = p.up(b); p.t[b] = Gr.T @ (o - r0) - sk.off(b)

    def small(p, v):
        """What moves by itself: the fly-wheel, the bellows that breathe, the door that rattles after a blow, the flames and the lightning."""
        t, T_ = now['t'], now['secs']; n_ = max(round(T_ / 1.1), 1); w_ = TAU * t / T_; n3 = max(round(T_ / .40), 1); ring = sum(np.exp(-3.5 * (t - b)) * smooth(0, .05, t - b) for b in now['beats'] if t > b); lv = now['live']; p.R['banh'] = rot((0, 0, 1), -(now['roll'] if 'roll' in now else w_ * n_)); br = v[41] + .10 * np.sin(w_ * max(round(T_ / 2.3), 1)) * lv
        for S, e in (('L', 1), ('R', -1)): p.R['be' + S] = rot((0, 0, 1), e * (.05 + .26 * br))
        p.R['cua'] = rot((0, 1, 0), -max(v[40] + now['ajar'] * (.55 + .04 * np.sin(w_ * n_)) + .10 * ring * abs(np.sin(15 * t)), 0.))
        for S, e in (('L', 1), ('R', -1)): p.R['ong' + S] = rot((1, 0, 0), -2.3 * v[42] * rage) @ rot((0, 0, 1), e * (.025 * np.sin(w_ * n_ + e) * lv + .06 * ring * np.sin(12 * t)) + (0. if not rage else -e * .05 * v[36]))
        if rage: p.R['ho'] = rot((1, 0, 0), -2.3 * v[42]) @ rot((1, 0, 0), .32 * np.sin(w_ * n3) + .14 * np.sin(w_ * 2 * n3 + 1)); Gc = p.glob('chest')[0]; o0 = (sk.at('ongL') + sk.at('ongR')) / 2; r_ = sk.at('ho') - o0; p.t['ho'] = rot((1, 0, 0), -2.3 * v[42]) @ r_ - r_
        for n, f, a, b in BOLTS:
            Gf, of = p.glob(f); o = Gf @ (sk.at(n) - sk.at(f)) + of; x = now['dark'](f, n) if 'dark' in now else 0.
            if x > 0: Gc, oc = p.glob('chest'); Gh = Gc @ align(unit(b - a), A(0, 1, 0)); o = o * (1 - x) + x * (Gc @ (B0 - sk.at('chest')) + oc + Gh @ (sk.at(n) - (a + b) / 2)); Gf = slerp(Gf, Gh, x)
            put(p, n, Gf, o)
        for i, (b, nm, way) in enumerate(FIRES):      # when he dies the fire goes home through its pipe
            G_ = rot((0, 0, 1), .10 * np.sin(w_ * n_ * 2 + i)) @ rot((1, 0, 0), .10 * np.cos(w_ * n_ * 3 + i)) @ rot((0, 1, 0), .5 * np.sin(w_ * n_ + i)); x = (1 - lv) * (len(way) - 1)
            if x > 0: j = min(int(x), len(way) - 2); o = way[j] + (way[j + 1] - way[j]) * (x - j); p.t[b] = o - way[0]; G_ = slerp(G_, p.glob(nm)[0] @ (align(A(0, 1, 0), unit(way[max(j - 1, 0)] - way[j + 1])) if j < len(way) - 3 else np.eye(3)), smooth(0, 4, x))
            p.face(b, G_)
        return p

    def arms(p, v):
        at, u, w = v[20:23], unit(v[23:26]), np.clip(v[35], 0, 1); m.grip(p, 'R', at, u, unit(v[26:29]), elbow=(-.90, -.35, -.40)); g_ = v[29:32] * (1 - w) + (at - u * v[38]) * w; s_ = unit(unit(v[32:35]) * (1 - w) + u * w + 1e-6); m.grip(p, 'L', g_, s_, (0, 0, 1), elbow=A(.90, -.35, -.40) * (1 - w) + A(1., .25, .20) * w, own=False)
        for i in range(5): p.R['cot%d' % i] = rot((0, 0, 1), -(i - 2) * .12 * v[36]) @ rot((1, 0, 0), -.10 * v[36])
        return small(p, v)

    def sole(p, v):
        """Falling and sitting down, no foot goes through the floor."""
        if not now.get('floor'): return
        for S, o, y in (('L', 12, .28), ('R', 16, .32)):
            up_ = 0.
            for _ in range(3):
                lo = min(((OWN[n] @ G1.T)[:, 1] + q[1]).min() for n in ('foot' + S, 'toe' + S) for G1, q in (p.glob(n),))
                if lo > -.012: break
                up_ += -lo / k; m.leg(p, S, v[o], v[o + 1], v[o + 2] + up_, v[o + 3], y)

    def show(v):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); 
        if not v[39]: m.leg(p, 'L', *v[12:16], .28); m.leg(p, 'R', *v[16:20], .32); sole(p, v)
        else:      # he turns on the spot with short steps: each foot stays where it stands while he turns over it, then it is lifted on
            st_ = TAU / 3; th = TAU * v[39]
            for S, e, o, off_, y0 in (('L', 1, 12, 0., .28), ('R', -1, 16, .5, .32)): f_ = np.clip(th / st_, 0, 9) + off_; n_ = np.floor(f_); fr = f_ - n_; q = smooth(.62, 1., fr); de = (q * (1 - off_) if n_ < 1 else n_ + q - off_ if n_ < 8 else min(8 - off_ + q * (1 + off_) + (n_ - 8) * (1 + off_), 9)) * st_ - th; f0 = A(e * (m.foot[0] / k + v[o]), 0, m.foot[2] / k + v[o + 1]); f1 = rot((0, 1, 0), de) @ f0; m.leg(p, S, e * f1[0] - m.foot[0] / k, f1[2] - m.foot[2] / k, v[o + 2] + .13 * np.sqrt(max(np.sin(PI * q), 0.)), v[o + 3], y0 + e * de)
        arms(p, v); m.skirts(p)
        if v[39]: p.R['root'] = rot((0, 1, 0), TAU * v[39])
        return p

    def feet(t, T, K, v):
        """Between two poses a foot that has to go elsewhere is lifted and set down, first one, then the other; it does not slide."""
        i = int(np.clip(np.searchsorted(T, t, 'right') - 1, 0, len(T) - 2)); x = (t - T[i]) / (T[i + 1] - T[i]); a, b = K[i], K[i + 1]; long_ = (T[i + 1] - T[i]) * now['secs'] > .34; first = 12 if a[1] <= b[1] else 16
        for o in (12, 16):
            q = smooth(*((.04, .54) if o == first else (.48, .98)) if long_ and not now.get('both') else (.05, .95), x); d = np.hypot(*(b[o:o + 2] - a[o:o + 2])); v[o:o + 4] = a[o:o + 4] + (b[o:o + 4] - a[o:o + 4]) * q; v[o + 2] += min(.08, .6 * d) * np.sin(PI * q)
        return v

    def play_(name, secs, keys, marks=None):
        T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; bt = sorted(marks.values()) if marks else []; way = WAY.get(name)
        def f(t): now.update(t=t * secs, beats=bt, secs=secs); v = kf(t, T, K); v[39] = 0.; return hangs(show(v))
        C.bake(name, danced(m, f, secs, way, quick=.34), secs, False, marks=marks)
    def wheel():      # three turns behind the flying anvil, and he wanders over the ground meanwhile
        w = Way().at(.40, -.05, 0, .30).at(.74, -.06, -.06, .42)
        for i, t in enumerate(np.linspace(1.05, 4.09, 17)): u = (t - 1.05) / 3.04; w.at(t, .34 * np.sin(u * TAU), .30 - .30 * np.cos(u * TAU), (2.86 * u + .06) * TAU)
        return w.lunge(4.36, .30, .0, back=-.05, wind=.22).home(5.4)
    WAY = {
        'attack1': Way().at(.30, .06, -.10, .16).leap(.74, 1.03, .22, x=0, z=.42).at(1.34, 0, .34).leap(1.36, 1.50, .10, z=.62).home(2.40),
        'attack2': Way().at(.38, -.10, .06, .22).at(.92, -.18, -.04, -.10).leap(.94, 1.06, .07).at(1.40, .10, .10, .18).leap(1.48, 1.62, .09, x=.14, z=.18).home(2.45),
        'attack3': Way().at(.30, .10, -.16, .30).lunge(1.05, .46, -.12, back=.12, a=-.22, wind=.40).at(1.40, .16, .30, .40).leap(1.52, 1.78, .24, x=.06, z=.74).home(2.7),
        'attack4': Way().at(.34, .14, -.12, .55).at(.72, .18, -.16, .72).at(1.05, -.04, .20, -.25).spin(1.10, 1.92, -1, x=-.12, z=.36).lunge(2.02, .60, 0, back=-.04, wind=.08).home(3.0),
        'howl': Way().at(.42, 0, -.08).at(.86, -.10, .04, .22).at(1.30, .12, .08, -.22).at(1.74, 0, .12, .10).home(2.7),
        'great3': Way().lunge(1.05, .24, -.12, a=.12).lunge(1.63, .34, .15, a=.16, back=.06, wind=.34).lunge(2.21, .32, -.15, a=-.16, back=.06, wind=.34).lunge(2.79, .44, 0, a=0, back=.04, wind=.34).lunge(3.37, .36, .12, a=.12, back=.04, wind=.34).lunge(3.95, .34, -.12, a=-.12, back=.04, wind=.34).at(4.36, 0, -.06, .12).leap(4.80, 5.12, .34, x=0, z=.58).home(6.3),
        'great4': wheel(),
        'great5': Way().at(.84, -.10, .22, .20).lunge(1.05, -.06, .06, back=-.06, a=-.10, wind=.18).at(1.47, .10, .16, .22).at(1.85, .16, -.10, -.12).at(2.27, -.12, .12, .22).at(2.65, -.18, -.14, -.12).at(3.07, .04, .10, .22).at(3.45, .0, -.18, -.12).leap(4.24, 4.52, .30, z=.46).at(5.02, -.12, .20, -.20).lunge(5.45, .46, .06, a=.0, back=-.02, wind=.34).home(6.7),
        'great6': Way().at(.84, 0, -.24).lunge(1.05, .26, 0, back=-.10, wind=.18).at(1.58, .14, .30, .30).at(2.14, -.14, .32, -.30).at(2.72, 0, .10).lunge(2.95, .36, 0, back=-.08, wind=.20).at(3.56, 0, -.14, .10).at(4.14, .0, -.22, -.08).leap(4.62, 4.93, .32, z=.44).home(6.4),
        'great7': Way().at(.80, -.10, -.18, .34).lunge(1.05, .24, .08, a=-.14, back=-.04, wind=.22).lunge(1.71, .52, 0, a=.10, back=.02, wind=.34).at(2.16, -.06, .14, .16).lunge(2.37, .32, .06, a=-.10, back=-.02, wind=.18).lunge(3.03, .62, -.04, a=.10, back=.02, wind=.34).at(3.48, .06, .16, .16).lunge(3.69, .34, .08, a=-.10, back=-.02, wind=.18).lunge(4.35, .72, 0, a=0, back=.02, wind=.34).home(5.8),
        'great8': Way().at(.92, 0, -.10).leap(.94, 1.07, .08).leap(1.78, 2.08, .30, z=.40).at(3.00, 0, .14).leap(3.02, 3.17, .10, z=.12).leap(3.84, 4.18, .42, x=0, z=.62).home(5.7),
    }
    def hangs(p): return p
    N = pose_()

    def idle(t): now.update(t=t * 4.6, beats=[], secs=4.6); b = wave(t); s_ = wave(t, 1, .2); return show(pose_(x=.02 + .025 * b, y=.05 * s_, z=.012 * s_, hip=(.010 * s_, -.03 - .006 * b, 0), head=(.04, .14 * wave(t, 1, .35), 0), at=(-.40, .98 + .012 * b, .26), u=(-.42, .80, .22 + .03 * s_), lg=(.42, .90 + .010 * b, .16), rod=.15 * b))
    C.bake('idle', idle, 4.6)

    def goer(t, fast): a = np.cos(TAU * t); b = wave(t, 2, .05); return pose_(at=(-.40, 1.00 + .014 * b, .24 + .03 * a), u=(-.42, .80, .20 + .05 * a), lg=(.42, .90 + .012 * b, .14 - .16 * a), rod=.15 * b) if not fast else pose_(at=(-.22, 1.10 + .014 * b, .42), u=(-.72, .55, .20 + .05 * a), f=(-.3, .3, 1), w=1., rod=-.6 + .2 * b, gap=.40)
    def go(fast, **o):
        def f(t): now.update(t=t * 1.2, beats=[], secs=1.2); return m.go(t, arms=lambda p, t, r: arms(p, goer(t, fast)), **o)
        return f
    wv, wn, wd = 1.3, 40, 26; C.bake('walk', go(0, stride=wv * wd / 30 / k, duty=wd / wn, lift=.075, lean=.07, bob=.022, sway=.040, heel=.38, width=.07), wn / 30)
    rv, rn, rd = 4.2, 24, 10; C.bake('run', go(1, stride=rv * rd / 30 / k, duty=rd / rn, lift=.17, lean=.26, bob=.034, sway=.018, twist=.10, run=1., heel=.80, width=.05), rn / 30); sk.meta['speed'] = dict(walk=wv, run=rv)
    WL, WR = (.13, .26, 0, 0), (.14, -.24, 0, .1); UP_ = dict(at=(-.12, 1.72, .10), u=(-.10, .40, -.92), f=(0, .92, .40), w=1.)
    hi = lambda e_=0.: pose_(-.26, -.06, 0, (0, .0, -.05), (0, 0, 0), (-.05, .05, 0), WL, WR, rod=.8, **{**UP_, 'at': (-.12, 1.72 + .03 * e_, .10 - .02 * e_)})
    dn = lambda y_, lift, dp: pose_(.58, .04, 0, (0, -.17 - dp, .09), (.10, 0, 0), (-.34, 0, 0), WL, WR, at=(-.02, y_ + .115, .72), u=(.16, -.52 + lift, .84), f=(0, -.88, -.46), w=1., rod=-.5)
    # ---- spell 1, De Troi Sap: both hands bring the anvil down from over his head; it jumps once, then he brings it down again
    play_('attack1', 2.40, [(0, N), (.30, pose_(.14, -.20, 0, (0, -.10, .0), (0, -.05, 0), (.05, .15, 0), WL, WR, at=(-.24, .96, .34), u=(-.45, .75, .30), f=(-.3, .1, 1), w=.8)), (.66, hi()), (.82, hi(1.)), (.95, pose_(.16, 0, 0, (0, -.05, .04), (0, 0, 0), (-.20, 0, 0), WL, WR, at=(-.08, 1.48, .48), u=(-.02, .62, .62), f=(0, -.50, .85), w=1., rod=.2)), (1.05, dn(.66, 0., 0.)), (1.11, dn(.74, .20, -.02)), (1.17, dn(.66, 0., .01)), (1.25, pose_(.20, .04, 0, (0, -.09, .04), (.03, 0, 0), (-.20, 0, 0), WL, WR, at=(-.06, 1.20, .50), u=(-.03, .70, .66), f=(0, -.60, .78), w=1., rod=.4)), (1.34, pose_(-.08, .03, 0, (0, -.03, 0), (0, 0, 0), (-.08, 0, 0), WL, WR, at=(-.10, 1.62, .22), u=(-.06, .86, -.40), f=(0, .42, .90), w=1., rod=.9)), (1.42, pose_(.18, 0, 0, (0, -.07, .05), (0, 0, 0), (-.22, 0, 0), WL, WR, at=(-.08, 1.46, .48), u=(-.02, .58, .64), f=(0, -.52, .82), w=1., rod=.2)), (1.51, dn(.64, 0., .04)), (1.66, dn(.64, .01, .045)), (2.0, pose_(x=.26, hip=(0, -.12, .04), head=(-.10, 0, 0), L=(.12, .18, 0, 0), R=(.12, -.18, 0, .05), at=(-.38, .95, .46), u=(-.45, .55, .60), f=(-.3, -.4, .8), w=.5, rod=0.)), (2.40, N)], dict(strike=1.05, strike2=1.17, strike3=1.51))
    # ---- spell 2, Luoi Loi Dinh: he thrusts the hammer at the sky, and once more; the rods open
    sky = lambda y_, x_, dp, rod: pose_(x_, .10, .04, (0, -.02 - dp, 0), (0, 0, 0), (-.36, .10, 0), WL, WR, at=(-.30, y_, .16), u=(.06, 1., .06), f=(0, 0, 1), lg=(.60, .98, .06), ls=(.6, .3, .9), rod=rod)
    play_('attack2', 2.45, [(0, N), (.38, pose_(.22, .10, 0, (0, -.17, .0), (0, 0, 0), (.10, 0, 0), WL, WR, at=(-.38, .96, .34), u=(-.20, .95, .30), lg=(.40, .92, .26), rod=-.6)), (.80, sky(1.36, .06, .10, 0.)), (.92, sky(1.38, .05, .10, .2)), (1.05, sky(1.86, -.14, -.02, 1.6)), (1.18, sky(1.86, -.14, -.02, 1.3)), (1.40, sky(1.42, .05, .10, .4)), (1.47, sky(1.42, .05, .10, .4)), (1.60, sky(1.88, -.17, -.03, 1.9)), (1.76, sky(1.87, -.16, -.02, 1.5)), (2.10, pose_(.06, .05, 0, (0, -.07, 0), (0, 0, 0), (0, 0, 0), (.10, .16, 0, 0), (.10, -.16, 0, .05), at=(-.38, 1.18, .26), u=(-.24, .95, .16), rod=.4)), (2.45, N)], dict(strike=1.05, strike2=1.60))
    ro = lambda e_, r_: pose_(-.20, .06 * e_, .03 * e_, (0, -.05, -.02), (0, 0, 0), (-.40, .10 * e_, 0), WL, WR, at=(-.56, 1.20, .16), u=(-.45, .85, .05), lg=(.62, 1.22, .16), ls=(-.3, .9, .3), rod=r_)
    play_('howl', 2.7, [(0, N), (.42, pose_(.36, 0, 0, (0, -.15, .02), (0, 0, 0), (.20, 0, 0), WL, WR, at=(-.36, .92, .36), u=(-.30, .85, .35), lg=(.30, .90, .38), rod=-.8)), (.86, ro(1, 1.9)), (1.08, ro(-1, 1.3)), (1.30, ro(1, 1.9)), (1.52, ro(-1, 1.3)), (1.74, ro(.5, 1.7)), (2.2, pose_(.10, 0, 0, (0, -.07, 0), (0, 0, 0), (0, 0, 0), (.10, .14, 0, 0), (.10, -.14, 0, .05), rod=.3)), (2.7, N)])
    play_('hit', .6, [(0, N), (.14, pose_(-.12, .20, .05, (0, -.05, -.05), (-.04, .08, 0), (.12, -.22, .08), (.08, .08, 0, 0), (.09, -.16, 0, .2), at=(-.46, 1.04, .20), u=(-.50, .75, .10), lg=(.46, 1.06, .20), rod=.7)), (.6, N)])
    # ==== the six later spells (crowns.gd, crowns2.gd): the first blow falls at 1.05 s
    mk = lambda q: {'strike' + (str(i + 1) if i else ''): t for i, t in enumerate(q)}; ST = dict(L=(.13, .20, 0, 0), R=(.14, -.20, 0, .05))
    G = lambda **q: pose_(**{**dict(hip=(0, -.08, 0), **ST), **q}); END = lambda **q: G(**{**dict(x=.14, hip=(0, -.10, .02), at=(-.43, 1.0, .42), u=(-.40, .78, .34), lg=(.42, .92, .24), rod=.2), **q})
    HI = lambda e=0., **q: G(**{**dict(x=-.24, y=-.06, hip=(0, .0, -.05), head=(-.06, .05, 0), rod=.9, at=(-.12, 1.72 + .03 * e, .10 - .02 * e), u=(-.10, .40, -.92), f=(0, .92, .40), w=1.), **q})
    MD = lambda s_=0., **q: G(**{**dict(x=.14, y=.12 * s_, hip=(0, -.06, .04), head=(-.20, -.10 * s_, 0), at=(-.02 + .08 * s_, 1.46, .56), u=(-.02 + .15 * s_, .60, .62), f=(0, -.50, .85), w=1., rod=.3), **q})
    DN = lambda s_=0., d=0., **q: G(**{**dict(x=.56, y=.04 + .20 * s_, hip=(0, -.20 - d, .09), hr=(.10, .06 * s_, 0), head=(-.40, -.16 * s_, 0), at=(-.02 + .08 * s_, .765, .72), u=(.16 + .28 * s_, -.52, .84), f=(0, -.88, -.46), w=1., rod=-.5), **q})
    UPW = lambda d=0., **q: G(**{**dict(x=.38, y=-.10, hip=(0, -.15, .06), head=(-.20, .05, 0), at=(-.36, .96, .62), u=(-.10, .06, .98), f=(-.1, -.9, .1), lg=(.44, 1.06, .80), ls=(-.2, .5, .8), w=.1, rod=-.1), **q})      # the anvil is lifted off the ground ahead of him before he straightens
    # his ordinary blows: a stroke from below that ends in a leap; the anvil round his head and down
    SLG = lambda s_, y_=1.02, **q: G(**{**dict(x=.10, y=.30 * s_, hip=(0, -.10, .02), head=(-.10, -.20 * s_, 0), at=(-.10 + .06 * s_, y_, .52), u=(.62 * s_, .10, .78), f=(-.75 * s_, 0, .6), w=1., gap=.32, rod=.4), **q})
    play_('attack3', 2.7, [(0, N), (.34, G(x=.22, y=-.34, hip=(0, -.16, 0), at=(-.30, .92, .30), u=(-.72, -.10, .66), f=(-.6, 0, -.7), w=1., rod=-.4)), (.76, G(x=.20, y=-.44, hip=(0, -.18, -.02), at=(-.34, .90, .24), u=(-.86, -.14, .40), f=(-.4, 0, -.9), w=1., rod=-.6)), (.92, SLG(-.3, .96, u=(-.20, -.10, .96))), (1.05, SLG(.8, 1.24, u=(.55, .50, .62), rod=1.2)), (1.22, SLG(1., 1.46, u=(.62, .74, .10), x=-.06, rod=.8)), (1.50, HI(0.)), (1.66, HI(1., rod=1.6)), (1.72, MD()), (1.80, DN(0., .04, x=.60)), (1.87, DN(0., .02, u=(.16, -.40, .84), at=(-.02, .81, .72))), (2.02, DN(0., .04)), (2.26, UPW()), (2.46, END()), (2.7, N)], mk([1.05, 1.80]))
    play_('attack4', 3.0, [(0, N), (.36, G(x=.14, y=.30, hip=(0, -.12, 0), at=(-.10, 1.02, .42), u=(.70, .16, .60), f=(.6, 0, -.8), w=1., gap=.32, rod=-.4)), (.76, G(x=.12, y=.40, hip=(0, -.16, 0), at=(-.05, .96, .40), u=(.84, .06, .46), f=(.5, 0, -.85), w=1., gap=.32, rod=-.6)), (.92, SLG(.1, .98, y=-.05)), (1.05, SLG(-.8, 1.04, rod=1.)), (1.30, SLG(-.9, 1.10)), (1.72, SLG(-.6, 1.24, u=(-.5, .50, .5))), (1.88, HI(1.)), (1.95, MD()), (2.04, DN(-.3, .04, x=.60)), (2.11, DN(-.3, .02, u=(.10, -.40, .84), at=(-.04, .81, .72))), (2.28, DN(-.3, .04)), (2.52, UPW()), (2.74, END()), (3.0, N)], mk([1.05, 2.04]))
    # 3, beats: he forges: six strokes in one measure, left and right, the hammer springs back from every one; the seventh with all his weight
    B3 = [1.05 + .58 * i for i in range(6)]; st = [(0, N), (.34, END(x=.20, hip=(0, -.14, .02), w=.6)), (.70, HI()), (.86, HI(1.)), (.95, MD())]
    for i, b_ in enumerate(B3):
        s_ = (.0, .55, -.55, .0, .55, -.55)[i]; hard = i % 3 == 0; nx = (.0, .55, -.55, .0, .55, -.55, 0)[i + 1]; st += [(b_, DN(s_, .02 if hard else -.02)), (b_ + .07, DN(s_, .0 if hard else -.04, u=(.16 + .28 * s_, -.40, .84), at=(-.02 + .08 * s_, .81, .72)))]
        if i < 5: st += [(b_ + .33, MD(nx, x=.04 if not hard else -.02, at=(-.10 + .08 * nx, 1.40, .36), u=(.05 + .15 * nx, .92, .20), f=(0, .0, 1), hip=(0, -.05, .01), rod=.6)), (b_ + .45, MD(nx))]
    play_('great3', 6.3, st + [(4.36, G(x=.20, y=-.20, hip=(0, -.16, 0), at=(-.22, .98, .36), u=(-.40, .78, .30), w=.9, rod=-.4)), (4.78, HI(0., x=-.28, rod=1.5)), (4.96, HI(1., x=-.31, rod=1.8)), (5.05, MD(0., x=.16)), (5.14, DN(0., .06, x=.62)), (5.21, DN(0., .04, u=(.16, -.38, .84), at=(-.02, .82, .72))), (5.28, DN(0., .07, x=.62)), (5.42, DN(0., .07, x=.61)), (5.68, UPW()), (5.98, END()), (6.3, N)], mk(B3 + [5.14]))
    # 4, wheel: he turns on his heels and the anvil flies round him at the end of its pole, three times; then it bites into the ground and stops him
    SW = lambda s_, a=1., **q: G(**{**dict(x=-.14 * a, z=.10 * a, hip=(.03, -.12, -.05 * a), hr=(0, 0, .04), head=(.02, .30, 0), at=(-.14, .98 + .06 * a, .54), u=(-.42, .10 * a - .06, .90), f=(-.9, .0, -.42), w=1., gap=.32, rod=-.3 + .9 * a, spin=s_), **q}); tn = lambda t: (lambda x: 2.86 * (x + .10 * np.sin(PI * x) ** 2 * 0) if x <= 1 else 2.86)((t - 1.05) / 3.04) + .06
    st = [(0, N), (.40, G(x=.22, y=.34, hip=(0, -.14, 0), head=(-.10, -.30, 0), at=(-.10, .98, .42), u=(.60, .20, .70), f=(.75, 0, -.6), w=1., gap=.32, rod=-.4)), (.74, G(x=.16, y=.42, hip=(0, -.16, 0), head=(-.10, -.36, 0), at=(-.04, .94, .42), u=(.80, .10, .50), f=(.55, 0, -.8), w=1., gap=.32, rod=-.4, spin=-.03))]
    st += [(t, SW(tn(t), min(.5 + (t - 1.05) * 1.2, 1.) * (1 + .06 * np.cos(TAU * t / .76)))) for t in np.linspace(1.05, 4.09, 17)] + [(4.24, SW(2.99, .7, u=(-.10, -.20, .96), at=(-.14, .92, .58)))]
    play_('great4', 5.4, st + [(4.36, DN(-.3, .02, spin=3.)), (4.44, DN(-.3, .0, spin=3., u=(.08, -.44, .84), at=(-.17, .78, .62))), (4.58, DN(-.3, .02, spin=3.)), (4.82, UPW(spin=3.)), (5.08, END(spin=3.)), (5.4, pose_(spin=3.))], mk([1.05, 1.81, 2.57, 3.33, 4.09]))
    # 5, chain: the hammer calls the lightning, the free fist hauls the cage of it in, hand over hand, from far to near; then he strikes where it meets, and strikes sparks
    SK = lambda d=0., **q: G(**{**dict(x=-.14, y=.10, z=.04, hip=(0, .0 - d, 0), head=(-.30, .06, 0), at=(-.30, 1.82, .16), u=(.06, 1., .06), f=(0, 0, 1), rod=1.6), **q}); RCH = lambda i: dict(lg=(.40 - .04 * i, 1.20 - .05 * i, .66 - .03 * i), ls=(.95, .10, .2)); PUL = lambda i: dict(lg=(.40 - .02 * i, 1.02 - .02 * i, .16 - .02 * i), ls=(.9, .3, .35))
    st = [(0, N), (.36, G(x=.22, hip=(0, -.17, 0), at=(-.38, .96, .34), u=(-.20, .95, .30), lg=(.40, .92, .26), rod=-.6)), (.84, SK(.10, x=.08, y=-.18, at=(-.32, 1.42, .16), **RCH(0), rod=.3))]
    for i, b_ in enumerate((1.05, 1.85, 2.65, 3.45)): st += [(b_, SK(.0, y=.20, x=-.14 - .02 * i, **PUL(i))), (b_ + .16, SK(.0, y=.22, x=-.14 - .02 * i, **PUL(i), rod=1.3))] + ([(b_ + .48, SK(.09, x=.08, y=-.16, at=(-.32, 1.46, .16), **RCH(i + 1), rod=.4)), (b_ + .62, SK(.10, x=.10, y=-.20, at=(-.32, 1.44, .16), **RCH(i + 1), rod=.3))] if i < 3 else [])
    play_('great5', 6.7, st + [(3.98, HI(0., rod=1.5)), (4.34, HI(1., x=-.30, rod=1.9)), (4.45, MD()), (4.55, DN(0., .05, x=.62)), (4.62, DN(0., .03, u=(.16, -.40, .84), at=(-.02, .81, .72))), (4.78, DN(0., .05)), (5.10, G(x=-.10, y=-.30, hip=(0, -.04, 0), head=(-.05, .24, 0), at=(-.12, 1.44, .30), u=(-.35, .80, -.40), f=(.2, .5, .8), w=1., rod=.7)), (5.30, G(x=-.12, y=-.36, hip=(0, -.03, -.01), head=(-.05, .28, 0), at=(-.12, 1.48, .28), u=(-.38, .78, -.44), f=(.2, .5, .8), w=1., rod=.9)), (5.45, DN(.5, .04, rod=1.6)), (5.54, DN(.5, .02, u=(.30, -.40, .84), at=(.02, .81, .72), rod=1.3)), (5.68, DN(.5, .04, rod=.6)), (5.98, UPW()), (6.32, END()), (6.7, N)], mk([1.05, 1.85, 2.65, 3.45, 4.55, 5.45]))
    # 6, bellows: the door opens and the furnace blows: he leans into it with his arms thrown back; the fire runs round; then he draws the breath in, and everything with it, on to the anvil
    BL = lambda e=0., **q: G(**{**dict(x=.20 + .04 * e, y=.05 * e, hip=(0, -.12, .06), head=(-.34, 0, 0), at=(-.56, .98, -.02), u=(-.50, .60, -.62), f=(-.6, .2, .75), lg=(.62, 1.00, -.06), ls=(.2, .6, .7), rod=1.0 + .3 * e, door=2.0 + .1 * e, pump=-.2 + .3 * e), **q}); IN = lambda e=0., **q: G(**{**dict(x=-.24 + .03 * e, hip=(0, -.04, -.06), head=(-.06, 0, 0), at=(-.34, 1.22, .24), u=(-.30, .92, .10), lg=(.30, 1.18, .30), ls=(-.4, .9, .2), rod=-.6 + .2 * e, door=1.9, pump=1.1 - .3 * e), **q})
    st = [(0, N), (.46, IN(0., door=.0, pump=.6, x=-.14)), (.84, IN(1., door=.1, x=-.26, pump=1.3)), (1.05, BL(0., pump=-.25)), (1.30, BL(1.))] + [(1.58 + .28 * j, BL(1. if j % 2 else -1., x=.20 + .02 * j)) for j in range(4)]
    st += [(2.72, G(x=.10, hip=(0, -.20, 0), head=(-.10, 0, 0), at=(-.36, 1.02, .34), u=(-.50, .80, .10), lg=(.32, 1.0, .38), ls=(-.5, .8, .2), rod=-.6, door=1.7, pump=1.1)), (2.95, G(x=-.18, hip=(0, -.02, -.02), head=(-.26, 0, 0), at=(-.60, 1.26, .08), u=(-.75, .62, .0), f=(-.4, -.2, .9), lg=(.64, 1.32, .08), ls=(-.4, .9, .2), rod=1.9, door=2.1, pump=-.3))]
    st += [(3.24, G(x=.06, y=-.10, hip=(0, -.08, .03), head=(-.20, 0, 0), at=(-.44, 1.16, .42), u=(-.45, .85, .25), lg=(.42, 1.22, .60), ls=(.9, .2, .2), rod=1.2, door=2.0, pump=.1)), (3.56, IN(0., y=.12)), (3.84, G(x=.02, y=-.10, hip=(0, -.08, .03), head=(-.18, 0, 0), at=(-.42, 1.20, .40), u=(-.40, .88, .22), lg=(.40, 1.20, .58), ls=(.9, .2, .2), rod=.6, door=1.9, pump=.3)), (4.14, IN(1., y=.10, lg=(.30, 1.14, .30)))]
    play_('great6', 6.4, st + [(4.50, HI(0., door=1.0, rod=1.6, pump=1.0)), (4.76, HI(1., x=-.31, door=.8, rod=1.9, pump=1.2)), (4.86, MD(0., door=.5)), (4.95, DN(0., .06, x=.62, pump=-.3)), (5.03, DN(0., .04, u=(.16, -.38, .84), at=(-.02, .82, .72))), (5.12, DN(0., .07, x=.61)), (5.34, DN(0., .07)), (5.64, UPW()), (5.98, END()), (6.4, N)], mk([1.05, 2.95, 4.95]))
    # 7, sword: he touches the broken sword on his breast and points on with it, fist first; every second time the anvil goes, like a ram
    TCH = lambda i, **q: G(**{**dict(x=-.04, y=.24, hip=(0, -.06, -.03), head=(-.06, -.20, 0), at=(-.46, 1.04, .10), u=(-.35, .90, .05), lg=(.10, 1.26, .40), ls=(.35, .9, .2), rod=.3), **q}); PNT = lambda i, **q: G(**{**dict(x=.22, y=-.42, hip=(0, -.12, .08), head=(-.24, .36, 0), at=(-.56, 1.04, .0), u=(-.40, .88, -.10), lg=(.16, 1.34, .70), ls=(.96, .25, .1), rod=1.0), **q})
    BCK = lambda i, **q: G(**{**dict(x=-.08, y=-.34, hip=(0, -.07, -.05), head=(-.06, .28, 0), at=(-.36, 1.10, .16), u=(.10, .14, .98), f=(0, 1, -.14), w=1., gap=-.34, rod=.0), **q}); RAM = lambda i, **q: G(**{**dict(x=.30, y=.16, hip=(0, -.16, .09), head=(-.30, -.12, 0), at=(-.24, 1.14, .50), u=(.12, .12, .98), f=(0, 1, -.12), w=1., gap=-.34, rod=1.0), **q})
    B7 = [1.05 + .66 * i for i in range(6)]; st = [(0, N), (.42, TCH(0, x=.02)), (.80, TCH(0, x=-.08, y=.30))]
    for i, b_ in enumerate(B7): A_, B_ = (TCH, PNT) if i % 2 == 0 else (BCK, RAM); st += ([(b_ - .17, A_(i))] if i else []) + [(b_, B_(i)), (b_ + .16, B_(i, x=.24 if i % 2 == 0 else .32))]
    play_('great7', 5.8, st + [(4.86, G(x=.10, at=(-.34, 1.06, .32), u=(-.20, .70, .66), w=.7, gap=.0, rod=.3)), (5.32, END()), (5.8, N)], mk(B7))
    # 8, skyfall: up, and the sky answers; down, and the ground does; twice, the second time with both hands
    st = [(0, N), (.38, G(x=.22, hip=(0, -.17, 0), at=(-.38, .96, .34), u=(-.20, .95, .30), lg=(.40, .92, .26), rod=-.6)), (.82, SK(.11, x=.06, at=(-.32, 1.38, .16), lg=(.52, .98, .10), rod=.1)), (.92, SK(.11, x=.05, at=(-.32, 1.38, .16), lg=(.52, .98, .10), rod=.2)), (1.05, SK(0., lg=(.62, 1.46, .10), ls=(-.4, .9, .1), rod=1.9)), (1.24, SK(0., lg=(.62, 1.44, .10), ls=(-.4, .9, .1), rod=1.5)), (1.62, HI(0., rod=1.2)), (1.90, HI(1., x=-.29, rod=1.5)), (2.00, MD()), (2.10, DN(0., .02, rod=1.4)), (2.17, DN(0., .0, u=(.16, -.40, .84), at=(-.02, .81, .72), rod=1.)), (2.34, DN(0., .02, rod=-.4))]
    BO = lambda d=0., **q: G(**{**dict(x=-.18, y=-.08, hip=(0, .02 - d, -.01), head=(-.34, .04, 0), at=(-.30, 1.80, .10), u=(-.10, 1., .02), f=(0, 0, 1), w=1., gap=.30, rod=1.9), **q})
    play_('great8', 5.7, st + [(2.76, BO(.18, x=.10, at=(-.22, 1.22, .34), rod=.0)), (3.00, BO(.20, x=.10, at=(-.22, 1.20, .34), rod=.1)), (3.15, BO()), (3.34, BO(rod=1.5)), (3.72, HI(0., y=-.16, rod=1.4)), (3.99, HI(1., x=-.31, rod=1.9)), (4.10, MD()), (4.20, DN(0., .06, x=.62, rod=1.8)), (4.27, DN(0., .04, u=(.16, -.38, .84), at=(-.02, .82, .72), rod=1.4)), (4.36, DN(0., .07, x=.62, rod=.9)), (4.52, DN(0., .07, x=.61, rod=-.2)), (4.90, UPW()), (5.28, END()), (5.7, N)], mk([1.05, 2.10, 3.15, 4.20]))

    # ==== down, and up again
    def twin(p): q = copy.copy(p); q.R, q.t, q.hold = dict(p.R), dict(p.t), dict(p.hold); return q
    def mixp(a, b, q):
        if q <= 0: return a
        if q >= 1: return b
        for n in set(a.R) | set(b.R): a.R[n] = slerp(a.R.get(n, np.eye(3)), b.R.get(n, np.eye(3)), q)
        for n in set(a.t) | set(b.t): a.t[n] = np.asarray(a.t.get(n, np.zeros(3))) * (1 - q) + np.asarray(b.t.get(n, np.zeros(3))) * q
        return a
    pad(sk, M); OWN = {}
    for q in M.parts:
        w = q.w.argmax(1)
        for i in np.unique(w): OWN.setdefault(sk.names[i], []).append((q.v[w == i] - sk.pos[i])[::3 if (w == i).sum() > 60 else 1])
    OWN = {n: np.concatenate(v) for n, v in OWN.items()}; now['floor'] = True
    def lowest(p, b): return min((lambda G1, o: ((OWN[n] @ G1.T)[:, 1] + o[1]).min())(*p.glob(n)) for n in (b, 'lua' + b[-1]) if n in OWN and (n == b or b.startswith('ong')))
    free_ = {}
    def drop(p, b, t, t0, T, to, G1):
        """A part comes loose at t0: it falls, turns to G1 within T and lies where it meets the ground."""
        if t < t0 or b not in free_: return
        G0, o0 = free_[b]; x = np.clip((t - t0) / T, 0, 1); s_ = t - t0; to = A(*to) * k; cur = p.glob(b); G_ = slerp(G0, G1, x ** 1.4); o = A(o0[0] + (to[0] - o0[0]) * x, max(o0[1] - 6.5 * s_ * s_, -3.), o0[2] + (to[2] - o0[2]) * x); c = smooth(0, .10, s_); G_, o = slerp(cur[0], G_, c), cur[1] * (1 - c) + o * c; put(p, b, G_, o); lo = lowest(p, b)
        if lo < .003: put(p, b, G_, o - A(0, lo - .003, 0))
    HL_ = {}
    for b in HANG: base = b.rstrip('0123456789'); v_ = np.concatenate([OWN[n] + sk.at(n) for n in OWN if n.startswith(base) and n[len(base):].isdigit()]); HL_[b] = (max(sk.at(b)[1] - v_[:, 1].min(), .05), min(np.ptp(v_[:, 0]), np.ptp(v_[:, 2])) / 2)
    def lay(p):
        """What hangs lies down when there is no room left under it, and the leather spreads on the floor."""
        for b, (L_, r_) in HL_.items():
            o = p.glob(b)[1]; room = (o[1] - r_ * .8 - .05) / L_
            if room < 1: an = np.arccos(np.clip(room, -.10, 1)); d = o - p.glob('hips')[1]; d = A(d[0], 0, d[2]) if np.hypot(d[0], d[2]) > .05 else A(0, 0, 1); p.face(b, rot(unit(np.cross(A(0, -1, 0), d)), an) @ p.glob(b)[0])
        for i in (0, 5, 1, 4) if now.get('sit') else ():      # over his legs the apron bends down as far as they let it
            b = 'sk%db' % i; G1, o = p.glob(b); e_ = unit(G1 @ A(0, -1, 0)); fl = .23 if i in (0, 5) else .08; to = lambda x: align(e_, unit(e_ * (1 - x) + A(0, -1, 0) * x)) @ G1; y_ = lambda R_: ((OWN[b] @ R_.T)[:, 1] + o[1]).min(); l_, h_ = 0., .97
            for _ in range(9): x = (l_ + h_) / 2; l_, h_ = (l_, x) if y_(to(x)) < fl else (x, h_)
            p.face(b, to(l_ * now['sit']))
        for b in ['sk%d%s' % (i, c_) for i in range(6) for c_ in 'ab']:
            if b not in OWN: continue
            G1, o = p.glob(b); y_ = lambda R_: ((OWN[b] @ R_.T)[:, 1] + o[1]).min(); fl = .09 if b[-1] == 'a' else .17
            if y_(G1) > fl: continue
            i = int(b[2]); d = p.glob('hips')[0] @ A(np.sin((i + .5) / 6 * TAU), 0, np.cos((i + .5) / 6 * TAU)); e_ = G1 @ A(0, -1, 0); hz = unit(A(e_[0], 0, e_[2]) + .6 * unit(A(d[0], 0, d[2]))); to = lambda x: align(unit(e_), unit(unit(e_) * (1 - x) + (hz + A(0, .35, 0)) * x)) @ G1; l_, h_ = 0., 1.
            for _ in range(9): x = (l_ + h_) / 2; l_, h_ = (l_, x) if y_(to(x)) > fl else (x, h_)
            p.face(b, to(h_))
        return p

    STR_ = pose_(-.20, .14, .05, (0, -.05, -.06), (-.04, .06, 0), (-.10, -.2, .08), (.08, .08, 0, 0), (.09, -.18, .02, .25), at=(-.50, 1.10, .20), u=(-.55, .75, .05), lg=(.50, 1.12, .20), rod=1.4, door=.5)
    MID = pose_(.16, -.05, -.03, (0, -.14, -.02), (0, 0, 0), (.10, .1, .08), (.09, .18, .01, 0), (.09, -.24, .02, .45), at=(-.42, .90, .42), u=(-.35, .45, .75), f=(0, -.7, .3), lg=(.38, .86, .36), rod=.2)
    # phase: he goes down over the hammer and holds the furnace door shut with his fist; the pressure rises, the rods shake; at 1.3 s it bursts and throws him upright
    SHUT = lambda d=0., **q: pose_(**{**dict(x=.40 + d, hip=(0, -.345 - d * .2, .02), hr=(.05, 0, 0), head=(.14 + d, .05, .04), L=(.09, .30, 0, 0), R=(.09, -.34, 0, 1.2), at=(-.40, .80, .52), u=(-.20, -.42, .84), f=(0, -.88, -.42), lg=(.16, .92, .50), ls=(.5, .8, .2), rod=-1., pump=1.), **q})
    OUT = lambda d=0., **q: pose_(**{**dict(x=-.26 + d, hip=(0, -.02, -.02), head=(-.34, 0, 0), L=(.13, .20, 0, 0), R=(.14, -.20, 0, .05), at=(-.60, 1.36, .10), u=(-.62, .78, .0), f=(-.4, -.1, .9), lg=(.66, 1.40, .10), ls=(-.4, .9, .1), rod=2., door=2.0, pump=-.3), **q})
    PK = [(0, N), (.18, STR_), (.46, MID), (.82, SHUT(hn=.35)), (.94, SHUT(.05, rod=-.4, door=.12, hn=.6)), (1.06, SHUT(.0, rod=-1.2, hn=.85)), (1.18, SHUT(.07, rod=.2, door=.20, hn=1.)), (1.30, SHUT(.03, rod=-.6, door=.1, hn=1.)), (1.50, OUT(.12, hip=(0, -.12, 0), at=(-.52, 1.12, .28), lg=(.54, 1.16, .32), hn=.25, door=1.9)), (1.66, OUT()), (1.82, OUT(.04, y=.05, rod=1.5)), (2.00, OUT(.09, y=-.04, rod=1.4, at=(-.54, 1.22, .16), lg=(.58, 1.22, .14), door=1.2)), (2.4, N)]
    TP, KP = [q / 2.4 for q, _ in PK], [v for _, v in PK]
    def phase(t):
        t_ = t * 2.4; now.update(t=t_, beats=[.94, 1.18, 1.45], secs=2.4, ajar=float(smooth(1.3, 1.6, t_)) if rage else 0.); return lay(show(feet(t, TP, KP, kf(t, TP, KP))))
    C.bake('phase', phase, 2.4, False); now['ajar'] = 1. if rage else 0.

    # die: the fire goes out of him. He leans on the hammer, it slides away; his knees give, he sits down backwards against his own furnace, which carries him one last time; the hand goes to the sword on the door, falls, the head sinks on the breast; the wheel turns out, the rods have dropped one by one
    DS = 4.4; LEAN = pose_(.30, .0, -.04, (-.02, -.14, .04), (.03, 0, 0), (.06, .08, .06), (.10, .14, 0, 0), (.10, -.18, 0, .10), at=(-.30, 1.02, .40), u=(-.10, -.90, .42), f=(0, -.4, -.9), lg=(-.16, 1.06, .46), ls=(.8, .4, .2), rod=-.4)
    BEN = pose_(.34, .04, .04, (.02, -.42, -.12), (.0, 0, .02), (.10, -.06, -.04), (.10, .22, 0, 0), (.12, .06, 0, .0), at=(-.40, .84, .40), u=(-.10, -.90, .42), f=(0, -.4, -.9), lg=(.34, .74, .40), ls=(.3, .2, .95), rod=-.6)
    SIT = lambda d=0., **q: pose_(**{**dict(x=.0 + d, y=.03, z=.02, hip=(.0, -.645, -.30), hr=(-.06, 0, 0), head=(.10, .04, .03), L=(.16, .62, .01, -.20), R=(.20, .47, .01, -.10), at=(-.40, .84, .40), u=(-.10, -.90, .42), f=(0, -.4, -.9), lg=(.10, .62, .16), ls=(.35, .9, .2), rod=-.9, door=.0), **q})
    DK = [(0, N), (.22, STR_), (.56, MID), (.92, LEAN), (1.24, LEAN), (1.58, BEN), (2.10, SIT(.16)), (2.24, SIT(-.02, head=(-.16, .04, .03))), (2.46, SIT(.0)), (2.80, SIT(.02, head=(.16, .06, .05), door=.12)), (3.20, SIT(.05, head=(.44, .08, .08), door=.5)), (3.42, SIT(.07, head=(.54, .10, .10), door=1.5)), (3.64, SIT(.06, head=(.50, .10, .10), door=1.7)), (DS, SIT(.06, head=(.52, .10, .10), door=1.66))]
    TD, KD_ = [q / DS for q, _ in DK], [v for _, v in DK]; RELR, HOLD, DOWN = 1.30, 2.50, 2.98
    FALL = [('itemR', RELR, .62, (-.62, 0, .52), None)]
    for i in range(5): a_ = (-1.9, 2.75, -2.75, 2.35, 1.75)[i]; FALL.append(('cot%d' % i, (1.45, 2.30, 1.95, 1.70, 2.60)[i], .62, (np.sin(a_) * (.56 + .06 * (i % 2)), 0, np.cos(a_) * (.50 + .06 * (i % 2)) - .42), ('rod', a_)))
    def fallen(t, loose=True):
        roll = 6.0 * min(t, 1.2) + (6.0 * 1.9 * (1 - np.exp(-(max(t, 1.2) - 1.2) / 1.0))) * .55; now.update(t=t, beats=[.22, 2.12], both=float(1.5 < t < 2.2), secs=DS, sit=float(smooth(1.55, 2.2, t)), live=float(smooth(3.2, 1.6, t)), roll=roll, ajar=float(smooth(3.0, 1.6, t)) if rage else 0.); v = kf(t / DS, TD, KD_); p = show(feet(t / DS, TD, KD_, v))
        for S, e, r_ in (('L', 1, DOWN), ('R', -1, RELR)):      # the empty hands: the right one falls beside him, the left one lies on the sword, then in his lap
            q1 = smooth(r_ - .02, r_ + .42, t)
            if S == 'L':
                q0 = smooth(HOLD - .45, HOLD - .05, t)
                if q0 > 0 and q1 < 1: Gc, oc = p.glob('chest'); g_ = (Gc @ (U_(.075, 1.235, .315) - sk.at('chest')) + oc) / k; p = mixp(p, m.hand(twin(p), S, g_, (.9, -.5, .1), along=unit(Gc @ A(-.75, .35, .05)), palm=unit(Gc @ A(-.1, 0, -1)), curl=.35), q0)
                if q1 > 0: p = mixp(p, m.hand(twin(p), S, (.46, .115, .06), (.9, -.1, -.4), along=(.15, -.12, 1), palm=(-.2, -1, 0), curl=.45), q1)
            elif q1 > 0: p = mixp(p, m.hand(twin(p), S, (-.40, .70 - .585 * smooth(1.45, 2.05, t), .10), (-.9, -.1, -.4), along=(-.2, -.12, 1), palm=(.2, -1, 0), curl=.45), q1)
        if loose:
            for b, t0, T, to, G1 in FALL:
                if b not in free_: continue
                if G1 is None: G1 = REST_[0]
                elif isinstance(G1, tuple): j = int(b[3]); d0 = unit(sk.cap[b][1] - sk.at(b)); G1 = align(d0, unit(A(np.sin(G1[1]), .02, np.cos(G1[1]))))
                drop(p, b, t, t0, T, to, G1)
        return p
    U_ = lambda x, y, z: A(x * k, h.up(y), z * k)
    TT = {b: t0 for b, t0, *_ in FALL}; now['dark'] = lambda f, n: float(smooth(*((TT[f] - .20, TT[f] - .02) if f[:3] != 'cot' else (lambda q: (q - .20, q - .02))(min(TT['cot' + n[3]], TT['cot%d' % (int(n[3]) + 1)]))), now['t'])) if f != 'ho' else float(smooth(1.35, 1.50, now['t']))
    for b, t0, *_ in FALL: free_[b] = fallen(t0, False).glob(b)
    q_ = OWN['itemR']; ax_ = np.linalg.svd(q_ - q_.mean(0), full_matrices=False)[2][0]; ax_ = ax_ * np.sign(ax_ @ (q_.mean(0) - (q_.min(0) + q_.max(0)) / 2)); R0_ = free_['itemR'][0]; s_ = q_ @ ax_; mid_ = (s_.min() + s_.max()) / 2; REST_ = [None]; l_, h_ = -.1, .5      # the hammer lies on its head and on the end of its pole
    for _ in range(14):
        x = (l_ + h_) / 2; REST_[0] = align(R0_ @ ax_, unit(A(-.30, x, .95))) @ R0_; y_ = q_ @ REST_[0][1]; l_, h_ = (x, h_) if y_[s_ > mid_].min() < y_[s_ <= mid_].min() else (l_, x)
    C.bake('die', lambda t: lay(fallen(t * DS)), DS, False); now.pop('roll', None)
    lights = [dict(bone='chest', off=[0, .15 * k, -.40 * k], col='ff8a2a', range=3.6, power=.7 if not rage else 1.1), dict(bone='cot2', off=[0, .95 * k, 0], col='a8d8ff', range=3.4, power=.6 if not rage else .9)]
    return finish(name, sk, M, C, ('b5683a', '4f9a86', '5a3823', 'ff8a2a', 'a8d8ff', '5b5c63'), sk.meta['speed'], 4.2, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, bias=2.5, near=13., vet=['itemR'], feet=['footL', 'footR', 'toeL', 'toeR']))
