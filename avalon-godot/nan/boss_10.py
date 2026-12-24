"""Boss 10, the Nameless King: black armour with nothing inside but the dark, a crown of ten points for the ten bells, and behind his head the ring of the sun he put out.
He took the names of his people one by one; the last one he lost was his own, and with it his face.
Every plate is a surface of its own (giap.py), every finger has its bones, and the plates of shoulder, hip, elbow and knee ride on bones between the limbs."""
import multiprocessing
from bosses import *
from beasts import _orb
from human import Human
from moves import Mover, aim_
from giap import *
from khop import Limb, lead
import vua_2 as V2

TWO = [False]      # which body is made: the first, or the one he rises in for his second life

NIGHT = '1c1b24'; COAL_ = '1f1e27'; GOLD_ = GOLD; BLOOD_ = '6a0f1a'; EMBER = 'ff5a26'; PALE_ = 'ffd9a0'
LB = 1.36      # the blade from the fist to its point, in units of a man of 1.78 m
MET = dict(stuff=METAL); SHAFT = .0215; GS = 1.14      # the radius of the grip, and how large his hands are: both belong to the gauntlet
HELP = .150 * GS      # how far below the right fist the left one holds


def steel(c, tris, col=NIGHT, seed=0., amp=.0035, lines=None):
    """Clay turned to blackened steel: hammered a little, edges rubbed bright, soot in the hollows. lines(p): 1 on engraved lines."""
    c.bend(lambda p: (fbm(p + seed, 5., 2) - .5) * amp * 2 - (lines(p) * .010 if lines else 0), .04); p = c.part(tris, **MET); d = np.clip(c.d, -.12, .12); o = c.like(); o.d = ndimage.gaussian_filter(d, 3.) - d; bow = o.at(p.v) / c.res
    q = hexc(col) * (.75 + .5 * fbm(p.v + seed, 3.2, 3))[:, None]; e = smooth(.10, .55, bow)[:, None]; q = q * (1 - e) + hexc('55526a') * e; q = q * (1 - .55 * smooth(-.08, -.45, bow))[:, None]
    if lines: l = np.clip(lines(p.v), 0, 1)[:, None]; q = q * (1 - l) + GOLD_ * .9 * l
    p.col = np.clip(q, 0, 1); p.edge[:] = e[:, 0] * .5; return p


def gild(pts, r, n=30, closed=False, sides=8, ref=None, col=None): return tube(curve(pts, n) if not closed else np.asarray(pts, float), r, sides, ref=ref, closed=closed, stuff=METAL, col=GOLD_ if col is None else col, edge=.4)


def thorn(a, b, c_, r, n=22, sides=12, col=None, flat=.75, comb=.10):
    """A long bent spike from a over b to c_, with a comb along its back."""
    t = np.linspace(0, 1, n); return tube(curve([a, b, c_], n), np.stack([r * (1 - t) ** .8 + .0012, r * flat * (1 - t) ** .8 + .0010], 1), sides, shape=lambda w: 1 + comb * abs(np.cos(w)) ** 6, stuff=METAL, col=hexc(COAL_) * 1.5 if col is None else col, edge=.5)


def flat_(G, sign):
    """Where on a hanging cloth (row share, column share) a picture drawn flat at (x, y) falls, seen from the front (1) or from behind (-1)."""
    from scipy.interpolate import LinearNDInterpolator as L; R, C = np.meshgrid(np.linspace(0, 1, G.shape[0]), np.linspace(0, 1, G.shape[1]), indexing='ij'); m = G[..., 2] * sign > np.median(G[..., 2] * sign) - .60; f = L(G[..., :2][m], np.stack([R[m], C[m]], -1))
    def at(x, y): q = f(np.stack(np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)), -1)); assert np.isfinite(q).all(), 'the picture leaves the cloth'; return q[..., 0], q[..., 1]
    return at


def around(c, k, y0, y1, ny=60, na=145):
    """How far the clay reaches from the middle line: a smooth R(y, angle), 0 = front, to his left."""
    from scipy.interpolate import RectBivariateSpline
    y, a = np.linspace(y0, y1, ny), np.linspace(-np.pi, np.pi, na); Y, W = np.meshgrid(y, a, indexing='ij'); d = np.stack([np.sin(W), 0 * W, np.cos(W)], -1); p = c.hit(d * .62 * k + np.stack([0 * Y, Y, 0 * Y], -1), -d, far=.62 * k); R = np.hypot(p[..., 0], p[..., 2]); R = ndimage.gaussian_filter(R, (1.2, 2.), mode=('nearest', 'wrap')); m = 12; R = np.concatenate([R[:, -m - 1:-1], R, R[:, 1:m + 1]], 1); a = np.r_[a[-m - 1:-1] - TAU, a, a[1:m + 1] + TAU]; f = RectBivariateSpline(y, a, R, kx=3, ky=3)
    return lambda q, w: f.ev(np.clip(q, y0, y1), (np.asarray(w) + np.pi) % TAU - np.pi)


def skull(s, seed=0):
    """A small crowned death's head, looking along z."""
    c = Clay(A(-.75, -1.05, -.7) * s, A(.75, .85, 1.0) * s, .036 * s); c.ball((0, .16 * s, 0), A(.56, .55, .62) * s, 0); c.ball((0, -.22 * s, .22 * s), A(.36, .34, .36) * s, .16 * s); c.block((0, -.56 * s, .30 * s), A(.22, .20, .20) * s, .07 * s, .14 * s)
    for e in (1, -1): c.cone(A(e * .12, .20, .60) * s, A(e * .44, .16, .40) * s, .085 * s, .075 * s, .10 * s); c.cone(A(e * .34, -.16, .46) * s, A(e * .50, -.10, .06) * s, .085 * s, .06 * s, .10 * s); c.ball(A(e * .22, .015, .56) * s, A(.150, .135, .17) * s, .05 * s, '-'); c.cone(A(e * .30, -.42, .36) * s, A(e * .40, -.30, .0) * s, .05 * s, .06 * s, .09 * s)
    c.cone(A(0, -.12, .66) * s, A(0, -.24, .62) * s, .035 * s, .075 * s, .03 * s, '-'); c.block(A(0, -.50, .52) * s, A(.20, .014, .10) * s, .003 * s, .02 * s, '-'); [c.block(A(x, -.50, .53) * s, A(.012, .10, .08) * s, .002 * s, .015 * s, '-') for x in (-.15, -.09, -.03, .03, .09, .15)]
    p = steel(c, 2600, '8a6a34', seed, .0); p.col = np.minimum(p.col, hexc('c99b4c')); return p


def bell_(r): return lathe([(r * .12, r * 1.0), (r * .42, r * .92), (r * .56, r * .55), (r * .66, r * .05), (r * .95, -r * .45), (r * .86, -r * .48), (r * .5, -r * .1)], 14, stuff=METAL, col=GOLD_ * 1.05, edge=.3)


def vine(c, p, d, size, hand=1, r=.004, lift=.25):
    """A scroll of gold laid on clay at p, running along d."""
    n = c.slope(A(*p)[None])[0]; x = unit(A(*d) - n * (A(*d) @ n)); y = np.cross(n, x); t = np.linspace(0, 1, 26); a = hand * 1.3 * TAU * t ** 1.25; R = size * (1 - t) ** .9 * .52 + size * .05; q = A(size * .75, 0) - np.stack([np.cos(a) * R, np.sin(a) * R], 1); q = np.r_[np.linspace(0, 1, 8)[:-1, None] * q[:1], q]; o = []

    def lay(q, w0): u = np.linspace(0, 1, len(q)); g = c.onto(A(*p) + q[:, :1] * x + q[:, 1:] * y, w0 * lift); w = w0 * (.3 + .7 * np.sin(np.pi * (.15 + .85 * (1 - u)))); return tube(g, np.stack([w * .75, w], 1), 6, ref=c.slope(g), stuff=METAL, col=GOLD_, edge=.4)
    o.append(lay(q, r))
    for j, L in ((9, .42), (14, .34), (19, .26)): e = unit(q[j + 1] - q[j - 1]); w = -hand * A(-e[1], e[0]); s = np.linspace(0, 1, 7)[:, None]; o.append(lay(q[j] + e * L * size * s * (1 - .35 * s) + w * L * size * .75 * s ** 1.7, r * .85))
    return join(o)


@boss
def trum_10(): TWO[0] = False; return king_()


@boss
def trum_10_2(): TWO[0] = True; return king_()


def king_():
    h = Human(3.55, wide=1.24, limb=1.18, headk=1.16, leg=1.04, seed=101, arm=1.06); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; P = lambda x, y, z: A(x, y, z) * k; U = lambda x, y, z: A(x * k, up(y), z * k); z = k * h.limb; res = .0066 * k; G_ = Gauntlet(h, GS, SHAFT); G_.cuff = 'cang2L'
    S, E, H_ = J['arm'], J['fore'], J['hand']; d, d2 = h.d, h.d2; T, N, F, O = J['thigh'], J['shin'], J['foot'], J['toe']; q0 = S; out_ = unit(A(.766, .643, 0))
    for s_, e in (('L', 1), ('R', -1)):      # the bones between: four plates on each shoulder, elbow, knee, two plates on each hip
        m = A(e, 1, 1); up_ = 'clavi' + s_
        for i in range(4): sk.add('vai%s%s' % ('' if i == 0 else i + 1, s_), up_, (q0 + d * .02 * i * k) * m, (q0 + d * (.02 * i + .1) * k) * m, .1); up_ = 'vai%s%s' % ('' if i == 0 else i + 1, s_)
        # an elbow is no single hinge here: the skin goes round it over three bones, the tip of the ulna slides out as it bends, and two bones in the forearm share the turn of the wrist as radius and ulna do
        sk.add('bap' + s_, 'clavi' + s_, S * m, (S + d * .06 * k) * m, .05); sk.add('khuyu1' + s_, 'arm' + s_, (E - d * .026 * k) * m, E * m, .04); sk.add('khuyu' + s_, 'arm' + s_, E * m, (E + d2 * .05 * k) * m, .05); sk.add('khuyu2' + s_, 'arm' + s_, (E + d2 * .026 * k) * m, (E + d2 * .05 * k) * m, .04)
        sk.add('mom' + s_, 'khuyu' + s_, (E + A(0, 0, -.03 * k)) * m, (E + A(0, 0, -.07 * k)) * m, .04); sk.add('cang1' + s_, 'fore' + s_, (E + d2 * .09 * k) * m, (E + d2 * .14 * k) * m, .04); sk.add('cang2' + s_, 'fore' + s_, (E + d2 * .19 * k) * m, H_ * m, .04)
        sk.add('goi' + s_, 'thigh' + s_, N * m, (N - A(0, .05 * k, 0)) * m, .05)
    for i, a in enumerate((.74, 1.48)):
        for s_, e in (('L', 1), ('R', -1)): q = A(e * np.sin(a) * .27, 0, np.cos(a) * .22) * k + A(0, up(.915), 0); sk.add('hong%d%s' % (i, s_), 'hips', q, q - A(0, .28 * k, 0), .1)
    pad(sk, M); both = dict(soft=0, mirror=True)
    # ---- under the plates: a mail of night
    h.trousers(col='1c1b22', low=.12, amp=.5, grow=-.004 * k); h.shirt(.008 * k, .96, .004, .92, col='1c1b22', amp=.5, tris=6500); hush(sk, M.parts[0], [], 4)
    M.parts[-1].w = sk.weigh(M.parts[-1], ['hips', 'spine', 'chest', 'claviL', 'claviR', 'armL', 'armR', 'foreL', 'foreR', 'neck'], .02, soft=26)      # the armpits give way slowly when he swings
    w_ = M.parts[-1].w; v_ = M.parts[-1].v; mid_ = unit(d + d2)
    for s_, e in (('L', 1), ('R', -1)):      # the sleeve shares itself out over the bones of the elbow and the forearm
        q = v_ * A(e, 1, 1); I = sk.i; both_ = w_[:, I('arm' + s_)] + w_[:, I('fore' + s_)]; x = (q - E) @ mid_ / k; names_ = ['bap', 'arm', 'khuyu1', 'khuyu', 'khuyu2', 'fore', 'cang1', 'cang2']; at_ = [-.235, -.13, -.040, 0, .040, .075, .125, .215]; w_[:, I('arm' + s_)] = 0; w_[:, I('fore' + s_)] = 0
        far_ = np.linalg.norm(q - E - ((q - E) @ mid_)[:, None] * mid_, axis=1) / k; near_ = smooth(.125, .085, far_) * smooth(.70, .97, both_ / np.maximum(w_.sum(1) + both_, 1e-9))      # the flank and the armpit only know the arm as a whole
        for i, n_ in enumerate(names_): w_[:, I(n_ + s_)] = both_ * near_ * np.interp(x, at_, np.eye(8)[i])
        w_[:, I('arm' + s_)] += both_ * (1 - near_)
    M.parts[-1].w = four(w_)
    for q in M.parts: q.col *= (.8 + .6 * (np.sin(q.v[:, 1] * 150) * np.sin((q.v[:, 0] + q.v[:, 2]) * 130) > 0))[:, None]
    # ---- the breast: steel in twenty combs that run out from a black sun over the heart
    c = h.trunk.like(); c.d -= .024 * k; c.ball(U(0, 1.30, .080), A(.165, .150, .085) * k, .06 * k); c.ball(U(0, 1.30, -.070), A(.155, .150, .075) * k, .06 * k); Rb = around(c, k, up(.80), up(1.475)); ys = up(1.318)

    lo_y = lambda a: up(1.075) + .035 * k * (a / 1.7) ** 2; hi_y = lambda a: up(1.462) - .200 * k * smooth(.40, 1.18, np.abs(a)); al_ = np.linspace(-np.pi, np.pi, 721); far_ = []; st = np.linspace(.05, .60, 1100) * k; RC = .235 * k
    for q in al_: a = st * np.sin(q) / RC; y = ys + st * np.cos(q); ok = (np.abs(a) < 1.72) & (y > lo_y(a)) & (y < hi_y(a)); far_.append(st[np.argmin(ok)] if not ok.all() else st[-1])
    far_ = ndimage.gaussian_filter1d(np.array(far_[:-1]), 2.5, mode='wrap'); far_ = np.r_[far_, far_[:1]]

    def breast(u, v):      # u: from the sun to the edge, v: round it; every comb is a line of the mesh
        q = (np.asarray(v) + 1) % 2 - 1; q = q * np.pi; L = np.interp(q, al_, far_); r = .012 * k + (L - .012 * k) * u; a = r * np.sin(q) / RC; y = ys + r * np.cos(q); R = Rb(y, a) + .010 * k
        R = R + .0125 * k * smooth(.080 * k, .150 * k, r) * flutes(q / TAU * 20) ** 1.3 - .024 * k * smooth(.084 * k, .060 * k, r) + .006 * k * np.exp(-((r - .088 * k) / (.009 * k)) ** 2); return np.stack([np.sin(a) * R, y, np.cos(a) * R], -1)

    def rays_(u, v):      # every second comb is gilded: ten rays
        q = br.fn(u, v); dx, dy = q[..., 0], q[..., 1] - ys; r = np.hypot(dx, dy); ph = np.arctan2(dx, dy) / TAU * 20; n = np.round(ph); return smooth(.0050 * k, .0028 * k, np.abs(ph - n) * r * TAU / 20) * (n % 2 == 0) * (r > .100 * k)
    br = Plate(breast, 64, 241, cen=U(0, 1.3, 0), loop=True, thick=.012 * k); o = [br.steel(rays_, seed=1.), br.rim(.0085 * k, 'U', n=240), br.line(np.full(150, .945), np.linspace(-1, 1, 151)[:-1], .0030 * k, closed=True, sides=5), br.rivets(np.full(20, .905), (np.arange(20) + .5) / 10 - 1, .0055 * k)]
    for e in (1, -1): o += [br.scroll(.42, e * .375, .070 * k, np.radians(0), e, .0050 * k), br.scroll(.42, e * .625, .075 * k, np.radians(0), -e, .0050 * k), br.scroll(.50, e * .125, .055 * k, np.radians(0), e, .0044 * k)]
    M.add(join(o), 'chest', soft=0); SUN = br.at(0., 0.); SUN[0] = 0.; SUN[1] = ys; a = np.arange(96) / 96 * TAU; ci = lambda r_, zz: np.stack([np.cos(a) * r_, np.sin(a) * r_, 0 * a + zz], 1) * k + SUN
    disc = [_orb(SUN + P(0, 0, .004), .050 * k, 28, (1, 1, .42), stuff=CLOTH, col=hexc('050408')) if not TWO[0] else _orb(SUN + P(0, 0, .006), .054 * k, 28, (1, 1, .62), stuff=GLOW, col=hexc(V2.WHITE_), glow=.75), tube(ci(.0545, .012), .0062 * k, 8, closed=True, stuff=GLOW, col=hexc(EMBER), glow=1.), tube(ci(.0665, .018), .0060 * k, 8, closed=True, stuff=METAL, col=GOLD_, edge=.4), tube(ci(.082, .029), .0042 * k, 8, closed=True, stuff=METAL, col=GOLD_, edge=.4)]
    for i in range(20): b = i / 20 * TAU; D = A(np.sin(b), np.cos(b), 0); disc.append(thorn(SUN + D * .066 * k + P(0, 0, .018), SUN + D * .076 * k + P(0, 0, .027), SUN + D * ((.108 if i % 2 == 0 else .092) if not TWO[0] else (.165 if i % 2 == 0 else .120)) * k + P(0, 0, .040), .0062 * k, 9, 7, GOLD_, .6))
    if TWO[0]: M.add(join(V2.rents(br, k)), 'chest', soft=0)
    n_ = br.nor(np.array(.12), np.array([0., 1.])).mean(0); D_ = join(disc); D_.v = (D_.v - SUN) @ frame(n_).T + SUN + n_ * .006 * k; D_.n = D_.n @ frame(n_).T; M.add(D_, 'chest', soft=0)

    def backp(u, v): a = np.pi + v * 1.42; y0 = up(1.075) + .03 * k * v ** 2; y1 = up(1.455) - .185 * k * smooth(.45, 1.15, np.abs(v * 1.42)); y = y0 + (y1 - y0) * u; R = Rb(y, a) + .010 * k + .008 * k * flutes(np.arctan2(v * .26 * k, y - up(.86)) * 7) ** 1.3; return np.stack([np.sin(a) * R, y, np.cos(a) * R], -1)
    b_ = Plate(backp, 26, 70, cen=U(0, 1.3, 0), thick=.012 * k); M.add(join([b_.steel(seed=2.), b_.rim(.008 * k, n=120)]), 'chest', soft=0)
    # ---- the belly: a second plate that rises to a point, and hoops below it
    def belly(u, v):
        yp = up(.55); a0 = v * 1.50; y0 = up(.968) + 0 * a0; y1 = up(1.085) + .125 * k * np.exp(-np.abs(a0 / .30) ** 1.15); y = y0 + (y1 - y0) * u; a = a0 * (y - yp) / (up(.968) - yp); R = Rb(y, a) + .022 * k + .0100 * k * flutes(v * 8) ** 1.3 * smooth(0, .12, u) * smooth(1., .90, u); return np.stack([np.sin(a) * R, y, np.cos(a) * R], -1)
    be = Plate(belly, 34, 161, cen=U(0, 1.05, 0), thick=.010 * k); o = [be.steel(lambda u, v: smooth(.12, .06, np.abs(v * 8 - np.round(v * 8))) * (np.round(v * 8) % 2 == 0) * (u > .10) * (u < .93), seed=3.), be.rim(.0080 * k, n=140), be.rivets(np.full(16, .055), np.linspace(-.9, .9, 16), .0050 * k)]
    for e in (1, -1): o.append(be.scroll(.30, e * .06, .085 * k, np.radians(90 * e + (-20 if e > 0 else 20)), -e, .0050 * k))
    M.add(join(o), 'spine', soft=0)
    for i, (y0, y1, gr, b) in enumerate(((.955, 1.022, .024, 'hips'), (.905, .972, .036, 'hips'), (.852, .922, .050, 'hips'))):
        def hoop_(u, v, y0=y0, y1=y1, gr=gr): a = v * np.pi; lo = up(y0) - .014 * k * (1 - np.abs(np.sin(a * 5)) ** .7); y = lo + (up(y1) - lo) * u; R = Rb(y, a) + gr * k + .005 * k * flutes(a / TAU * 30) * smooth(1, .4, u) + .006 * k * (1 - u); return np.stack([np.sin(a) * R, y, np.cos(a) * R], -1)
        f = Plate(hoop_, 9, 151, cen=U(0, .95, 0), loop=True, thick=.008 * k); M.add(join([f.steel(seed=4. + i), f.rim(.0062 * k, 'u', n=121, ), f.rivets(np.full(20, .40), np.arange(20) / 10 - 1, .0045 * k)]), b, soft=0)
    # ---- hip plates, each on its own bone: they swing with the thighs
    M.hips = []; M.robe = []; proud = lambda q, d: (q.v.__iadd__(unit(q.v * [1, 0, 1]) * d), q)[1]      # proud: stands out of the hollows it was drawn over
    for i, (ac, hw, L_) in enumerate(((.74, .335, .33), (1.48, .36, .29))):
        M.hips.append((ac, hw, L_, Rb))
        def hip_(u, v, ac=ac, hw=hw, L_=L_): w = hw * (1 - .10 * u - .90 * smooth(.60, 1.02, u) ** 1.2); a = ac + v * w; y = up(.918) - u * L_ * k; R = Rb(up(.90), a) + (.066 + .20 * u * L_ + .020 * (1 - v ** 2) + .012 * ridge(v, .12)) * k + .004 * k * flutes(v * 3) * smooth(.0, .2, u); return np.stack([np.sin(a) * R, y, np.cos(a) * R], -1)
        f = Plate(hip_, 34, 43, cen=U(0, .8, 0), thick=.009 * k); s0 = [f.steel(lambda u, v: smooth(.10, .06, np.abs(np.abs(v) - .80)) * (u > .03) * (u < .8), seed=7. + i, back=True), f.rim(.0068 * k, 'uvV', n=44), _orb(f.at(.985, 0., .004 * k), .0125 * k, 12, (1, 1.5, 1), stuff=METAL, col=GOLD_), f.rivets(np.linspace(.08, .62, 6).repeat(2), np.tile([-.92, .92], 6), .0045 * k), proud(f.scroll(.40, .10, .085 * k, np.radians(150), 1, .0050 * k), .0052 * k), proud(f.scroll(.40, -.10, .085 * k, np.radians(210), -1, .0050 * k), .0052 * k), proud(f.scroll(.48, .08, .07 * k, np.radians(28), -1, .0046 * k), .0052 * k), proud(f.scroll(.48, -.08, .07 * k, np.radians(-28), 1, .0046 * k), .0052 * k)]
        sk_ = skull(.034 * k, i).map(frame(f.nor(.20, 0.)), f.at(.20, 0., .006 * k)); M.add(join(s0 + [sk_]), 'hong%dL' % i, **both)
    # ---- the gorget: two collars
    for i, (y0, y1, r0, r1) in enumerate(((1.415, 1.490, .158, .112), (1.468, 1.552, .114, .098))):
        def col_(u, v, y0=y0, y1=y1, r0=r0, r1=r1): a = v * np.pi; y = up(y0) + (up(y1) - up(y0)) * u - .012 * k * np.cos(a) * u + .012 * k * (1 - u) * -np.exp(-(a / .4) ** 2); R = (r0 + (r1 - r0) * u ** .7 + .010 * u ** 4 + .0045 * flutes(a / TAU * 20) * smooth(1, .6, u)) * k; return np.stack([np.sin(a) * R * 1.06, y, np.cos(a) * R - .014 * k], -1)
        f = Plate(col_, 14, 121, cen=U(0, 1.5, 0), loop=True, thick=.007 * k); M.add(join([f.steel(seed=8. + i, back=True), f.rim(.0060 * k, 'uU', n=101)]), 'chest', soft=0)
    # ---- the head: a helm open on nothing. Two slits of light are all that is left of a face
    he = Clay((-.17, -.19, -.19), (.17, .30, .21), .0027); he.cone((0, .010, .000), (0, .165, -.004), .098, .104, 0, flat=(.94, 1, 1.12)); he.ball((0, .170, -.004), (.102, .080, .116), .02); he.d = np.maximum(he.d, np.float32(-.070 - he.grid()[1])); he.path([(0, .200, .108), (0, .245, .080), (0, .264, 0), (0, .225, -.09), (0, .10, -.128), (0, -.03, -.112)], [.006, .011, .014, .012, .008, .006], .012)
    for e in (1, -1): he.path([(e * .088, .090, .070), (e * .086, .0, .078), (e * .066, -.075, .098), (e * .030, -.150, .118)], [.012, .016, .017, .004], .018); he.path([(e * .100, .12, .02), (e * .104, .02, .0), (e * .098, -.06, -.02)], [.006, .010, .005], .012)
    X, Y, Z_ = he.grid(); half = np.interp(he.ax[1], [-.20, -.12, -.05, .04, .115, .150, .176, .190], [.010, .020, .036, .058, .066, .050, .020, 0.])[None, :, None]; he.d = np.maximum(he.d, np.float32(-np.maximum(np.abs(X) - half, .015 - Z_))); he.ball((0, .060, .050), (.078, .125, .078), .004, '-')
    for e in (1, -1):      # his brow and three slots in each cheek
        he.path([(e * .010, .186, .118), (e * .050, .150, .112), (e * .078, .100, .086)], [.007, .010, .006], .008)
    h.onhead(steel(he, 17000, NIGHT, 2., amp=.001, lines=lambda p: smooth(.0022, .0012, np.abs((np.arctan2(p[:, 0], p[:, 2] + .004) / TAU * 20) % 1 - .5) * TAU / 20 * .10) * (p[:, 2] < .01) * (p[:, 1] > -.05) * (p[:, 1] < .16))); h.onhead(_orb((0, .070, .000), .088, 28, (.92, 1.30, .90), stuff=CLOTH, col=hexc('030206')) if not TWO[0] else _orb((0, .070, .000), .088, 28, (.92, 1.30, .90), stuff=CLOTH, col=hexc('0a0203')))
    if TWO[0]: V2.mane(h.onhead)
    for e in (1, -1):
        h.onhead(gild([(e * .013, -.128, .124), (e * .028, -.080, .118), (e * .044, -.040, .112), (e * .066, .045, .100), (e * .073, .118, .098), (e * .054, .158, .106), (0, .196, .116)], .0046, 44)); h.onhead(join([vine(he, (e * .092, .060, .050), (0, .6, -1), .042, e, .0034), vine(he, (e * .094, .040, .045), (0, -.7, -1), .038, -e, .0032)]))
        h.onhead(tube(curve([(e * .012, .088, .084), (e * .033, .099, .081), (e * .057, .120, .066)], 15), np.stack([.0010 + .0046 * np.sin(np.linspace(.12, 1, 15) ** .8 * np.pi).clip(0), .0010 + .0040 * np.sin(np.linspace(.12, 1, 15) ** .8 * np.pi).clip(0)], 1), 10, ref=(0, 1, 0), stuff=GLOW, col=hexc('ffb45e' if not TWO[0] else 'fff0c8'), glow=1.))
    # ---- the crown: ten points for ten bells, a bell under every arch. It has its own bone, he can lift it before the sun
    H0 = J['head']; hk = h.hk; sk.add('vuong_mien', 'head', H0 + A(0, .190, -.004) * hk, H0 + A(0, .32, -.004) * hk, .05); pad(sk, M); cr = []; t = np.arange(80) / 80 * TAU; oz = A(0, 0, -.004); at_c = lambda b, r_, y_: A(np.sin(b) * r_, y_, np.cos(b) * r_ * 1.10) + oz
    band_ = lambda y_, r_, w, th, col, tw=0: tube(np.stack([np.sin(t) * r_, 0 * t + y_, np.cos(t) * r_ * 1.10 - .004], 1), np.tile([th, w], (80, 1)) * (1 + (.22 * np.sin(t * tw) if tw else 0 * t))[:, None], 10, ref=np.stack([np.sin(t), 0 * t, np.cos(t)], 1), closed=True, stuff=METAL, col=col, edge=.4)
    cr += [band_(.197, .1155, .022, .0055, GOLD_ * .92), band_(.176, .118, .0052, .0085, GOLD_ * 1.1, 40), band_(.218, .1185, .0052, .0085, GOLD_ * 1.1, 40), band_(.184, .1195, .0018, .0040, GOLD_), band_(.210, .1200, .0018, .0040, GOLD_)]
    for i in range(10):
        b = i / 10 * TAU; tall = (.225 if i % 2 == 0 else .160) * (1.45 if TWO[0] else 1.); b2 = b + TAU / 20; cr.append(thorn(at_c(b, .118, .210), at_c(b, .156, .210 + tall * .5), at_c(b, .146, .210 + tall), .0165, 24, 12, GOLD_ * (.98 if i % 2 == 0 else .86), .55, .22))
        for e in (1, -1): cr.append(thorn(at_c(b + e * .05, .140, .210 + tall * .34), at_c(b + e * .17, .156, .210 + tall * .42), at_c(b + e * .19, .160, .210 + tall * .60), .0070, 12, 8, GOLD_ * .95, .6)); cr.append(tube(curve([at_c(b, .119, .212), at_c(b + e * .11, .127, .250), at_c(b + e * TAU / 20, .134, .272)], 14), .0036, 7, stuff=METAL, col=GOLD_, edge=.4))
        cr.append(_orb(at_c(b, .1235, .197), .0125, 14, (1, 1.25, .8), stuff=GLOW, col=hexc('ff2a18'), glow=.85)); cr.append(tube(np.array([at_c(b, .1225, .197) + np.sin(w) * A(0, .0165, 0) + np.cos(w) * .0135 * A(np.cos(b), 0, -np.sin(b)) for w in np.arange(16) / 16 * TAU]), .0024, 6, closed=True, stuff=METAL, col=GOLD_ * 1.1, edge=.4)); cr.append(bell_(.0105).map(None, at_c(b2, .134, .254)))
        cr += [_orb(at_c(b2 + e * .10, .1225, .197), .0042, 8, (1, 1, .8), stuff=GLOW, col=hexc(PALE_), glow=.55) for e in (1, -1)]
    cr = join(cr)
    if TWO[0]: cr.glow = np.maximum(cr.glow, .10 * smooth(.20, .40, cr.v[:, 1]) + .04)
    M.add(cr.map(None, H0, hk), 'vuong_mien', soft=0)
    # ---- the ring of the dead sun behind his head: an outer wheel with flames, an inner one that turns against it
    HC = U(0, 1.700, -.225); sk.add('quang', 'chest', HC, HC + P(0, .1, 0), .1); sk.add('quang2', 'chest', HC, HC + P(0, .1, 0), .1); pad(sk, M); a = np.arange(120) / 120 * TAU; ringo = lambda r_, th, st, col, gl=0., zz_=0., tw=0, fl=1., s_=9: tube(np.stack([np.cos(a) * r_, np.sin(a) * r_, 0 * a + zz_], 1) * k, np.stack([0 * a + th, 0 * a + th * fl], 1) * k * (1 + (.25 * np.sin(a * tw) if tw else 0 * a))[:, None], s_, ref=np.stack([np.cos(a), np.sin(a), 0 * a], 1), closed=True, stuff=st, col=col, glow=gl, edge=.4)
    if TWO[0]: V2.wheel(HC, k, sk, M, thorn, bell_, hexc(COAL_), GOLD_); V2.blades(U(0, 1.50, -.37), k, sk, M, thorn, hexc(COAL_), GOLD_, pad); return limbs(h, k, z, res, sk, M, G_, P, U, up, Rb, both, HC)
    q = [ringo(.312, .0130, METAL, hexc(COAL_) * 1.6), ringo(.327, .0042, METAL, GOLD_, zz_=.005, tw=80), ringo(.294, .0062, GLOW, hexc(EMBER), 1.), ringo(.280, .0046, METAL, GOLD_, zz_=.003)]
    for i in range(40):
        b = i / 40 * TAU; D = A(np.sin(b), np.cos(b), 0); X_ = A(np.cos(b), -np.sin(b), 0)
        if i % 4 == 0: L_ = .175 if i % 8 == 0 else .135; q.append(thorn(D * .318 * k, D * (.318 + L_ * .5) * k, D * (.318 + L_) * k, .0165 * k, 18, 10, GOLD_ * .95, .5, .25))
        elif i % 4 == 2: t_ = np.linspace(0, 1, 26); L_ = .118; q.append(tube((D * (.318 + L_ * t_[:, None]) + X_ * (.0125 * np.sin(t_ * 9.5) * t_ ** .5)[:, None]) * k, np.stack([.0130 * (1 - t_) ** .75 + .0008, .0062 * (1 - t_) ** .75 + .0008], 1) * k, 8, ref=X_, stuff=METAL, col=GOLD_ * .85, edge=.4))
        else: q.append(thorn(D * .318 * k, D * .338 * k, D * .362 * k, .0085 * k, 7, 7, None, .6))
        if i % 4 == 0: q.append(_orb(D * .312 * k + P(0, 0, .010), .0125 * k, 12, (1, 1, .7), stuff=METAL, col=GOLD_)); q.append(_orb(D * .312 * k + P(0, 0, .016), .0072 * k, 10, (1, 1, .8), stuff=GLOW, col=hexc('ff2a18'), glow=.9))
    M.add(join(q).map(None, HC), 'quang', soft=0); q = [ringo(.246, .0058, METAL, hexc(COAL_) * 1.8, zz_=.006, tw=20), ringo(.236, .0026, GLOW, hexc(EMBER), 1., .008, s_=6), ringo(.228, .0030, METAL, GOLD_, zz_=.006)]
    for i in range(20): b = (i + .5) / 20 * TAU; D = A(np.sin(b), np.cos(b), 0); q.append(thorn(D * .246 * k + P(0, 0, .006), D * .254 * k + P(0, 0, .006), D * (.274 if i % 2 else .264) * k + P(0, 0, .006), .0072 * k, 7, 7, GOLD_ * .9, .6)); q.append(thorn(D * .228 * k + P(0, 0, .006), D * .216 * k + P(0, 0, .006), D * (.186 if i % 2 else .205) * k + P(0, 0, .006), .0068 * k, 10, 7, GOLD_, .6))
    M.add(join(q).map(None, HC), 'quang2', soft=0); M.add(join([tube([U(e * .055, 1.44, -.13), U(e * .10, 1.50, -.20), HC + P(e * .19, -.225, -.006)], .010 * k, 9, n=16, stuff=METAL, col=hexc(COAL_) * 1.6) for e in (1, -1)]), 'chest', soft=0)
    return limbs(h, k, z, res, sk, M, G_, P, U, up, Rb, both, HC)


def limbs(h, k, z, res, sk, M, G_, P, U, up, Rb, both, HC):
    J = h.J; S, E, H_ = J['arm'], J['fore'], J['hand']; d, d2 = h.d, h.d2; T, N, F, O = J['thigh'], J['shin'], J['foot'], J['toe']; q0 = S; out_ = unit(A(.766, .643, 0)); a = np.arange(48) / 48 * TAU

    def cup(o, ax, r, half=1.30, combs=8, amp=.006, side=(0, 1, 0), nu=14, nv=61, sx=1.):      # a bowl over a joint, its combs meet in the middle
        ax = unit(A(*ax)); X_ = A(*side); X_ = unit(X_ - ax * (X_ @ ax)); Y_ = np.cross(ax, X_)
        def fn(u, v): q = .04 + half * u; w = v * np.pi; r_ = r * (1 + .0 * u) + amp * k * flutes(w / TAU * combs) * smooth(.05, .5, u); return o + r_[..., None] * (np.cos(q)[..., None] * ax + np.sin(q)[..., None] * (np.cos(w)[..., None] * X_ * sx + np.sin(w)[..., None] * Y_))
        return Plate(fn, nu, nv, cen=o - ax * r, loop=True, thick=.006 * k)

    def fan(o, ax, X_, r0, r1, half=1.25, combs=7, nu=12, nv=57, cupd=.022):      # a scallop beside a joint
        ax = unit(A(*ax)); X_ = unit(A(*X_) - ax * (A(*X_) @ ax)); Y_ = np.cross(ax, X_)
        def fn(u, v): w = v * half; r = r0 + (r1 * (1 + .10 * flutes(v * combs / 2)) - r0) * u; q = cupd * k * (1 - (1 - u) ** 2) * -1 + .005 * k * flutes(v * combs / 2) * u; return o + ax * q[..., None] + r[..., None] * (np.cos(w)[..., None] * X_ + np.sin(w)[..., None] * Y_)
        return Plate(fn, nu, nv, cen=o - ax * .1 * k, thick=.006 * k)
    # ---- the shoulders: four plates like a raven's wing, a death's head on the first, and long thorns
    pl = []
    for i, (t0, t1, sh, q_) in enumerate(((124, 24, 0, 1.), (42, 4, .032, .965), (24, -10, .068, .925), (9, -20, .106, .875))):
        o = q0 + d * sh * k + P(.004, .004, -.004)
        def shell(u, v, t0=t0, t1=t1, o=o, q_=q_, i=i):
            f_ = v * 1.24; c = np.cos(f_) ** .72; t = np.radians(t0 + (t1 - 9 * ridge(v, .22) - t0) * u); g = (1 + .075 * ridge(v, .085) * smooth(0, .5, u) + .042 * flutes(v * 5) ** 1.2 * smooth(.10, .55, u)) * q_ + .035 * u ** 5; return o + np.stack([np.cos(t) * c * .158 * g, np.sin(t) * c * .136 * g, np.sin(f_) * .152 * g], -1) * k
        f = Plate(shell, 40 if i == 0 else 18, 101, cen=o - P(.03, .06, 0), thick=.009 * k); pl.append(f); n = 'vaiL' if i == 0 else 'vai%dL' % (i + 1)
        q = [f.steel(lambda u, v: smooth(.10, .05, np.abs(v * 5 - np.round(v * 5))) * (np.round(v * 5) % 2 == 0) * (u > .45) * (u < .90), seed=20. + i, back=True), f.rim(.0066 * k, 'uUvV', n=110), f.line(np.full(60, .93 if i == 0 else .88), np.linspace(-.93, .93, 60), .0030 * k, sides=5), f.rivets(np.full(11, .965 if i == 0 else .94), np.linspace(-.86, .86, 11), .0048 * k)]
        if i == 0: q += [f.scroll(.42, e * .30, .080 * k, np.radians(e * 70), e, .0050 * k) for e in (1, -1)] + [f.scroll(.70, e * .22, .070 * k, np.radians(e * 100), -e, .0046 * k) for e in (1, -1)]
        M.add(join(q), n, **both)
    f = pl[0]; M.add(skull(.066 * k, 3).map(frame(unit(f.nor(.62, .50) + A(-.20, -.12, .45))), f.at(.62, .50, .020 * k)), 'vaiL', **both)
    spk = [((.045, .118, .010), (.128, .245, .000), (.140, .420, -.055)), ((.105, .095, .012), (.225, .170, .005), (.305, .300, -.055)), ((.150, .040, .010), (.275, .070, .000), (.385, .140, -.062)), ((.050, .100, -.075), (.125, .190, -.135), (.160, .300, -.225)), ((.150, .010, -.070), (.245, .030, -.120), (.325, .085, -.195))]
    if TWO[0]: spk = [(a_, tuple(A(*a_) + (A(*b_) - A(*a_)) * g_), tuple(A(*a_) + (A(*c_) - A(*a_)) * g_)) for (a_, b_, c_), g_ in zip(spk, (1.12, 1.30, 1.38, 1.15, 1.30))]
    hot_ = (lambda p_, a_, b_: V2.ember(p_, a_, b_)) if TWO[0] else (lambda p_, a_, b_: p_); M.add(join([hot_(thorn(q0 + P(*a_), q0 + P(*b_), q0 + P(*c_), (.030 if i < 3 else .023) * k, 30, 14), q0 + P(*a_), q0 + P(*c_)) for i, (a_, b_, c_) in enumerate(spk)] + [gild(np.array([q0 + P(*a_) + frame(A(*b_) - A(*a_)) @ A(np.cos(b) * r_, np.sin(b) * r_ * .85, z_) * k for b in np.arange(24) / 24 * TAU]), .0052 * k, closed=True) for a_, b_, c_ in spk for r_, z_ in ((.030, .012), (.0265, .030), (.0225, .052))]), 'vaiL', **both)
    # ---- the arms
    for i in range(4):
        t0, t1 = .30 + .135 * i, .47 + .135 * i; f = round_(S + d * t0 * .275 * k * 1.06, S + d * t1 * .275 * k * 1.06, out_, lambda u, w, i=i: (.0665 - .0022 * i + .0045 * u) * z + .0040 * k * ridge(w, .16) + .0025 * k * flutes(w / TAU * 12), np.pi, 7, 73, thick=.006 * k); M.add(join([f.steel(seed=30. + i), f.rim(.0045 * k, 'U', n=85), f.rivets([.5] * 6, np.arange(6) / 3 - 1 + .16, .0036 * k)]), 'armL', **both)
    el = unit(A(0, 0, -1) + out_ * .25); f = cup(E, el, .0690 * z, 1.35, 10, .0055, side=d); q = [f.steel(seed=35.), f.rim(.0052 * k, 'U', n=73), thorn(E + el * .066 * z, E + el * .115 * z + d * .004 * k, E + el * .175 * z - d * .020 * k, .017 * k, 18, 10, GOLD_ * .95, .8)]
    M.add(join(q), 'momL', **both); q = []
    f = fan(E + out_ * .070 * z, out_, unit(A(0, .0, -1) + d2 * .0), .012 * k, .088 * k); q += [f.steel(lambda u, v: smooth(.12, .06, np.abs(v * 3.5 - np.round(v * 3.5))) * (u > .25) * (u < .9), seed=36., back=True), f.rim(.0045 * k, 'UvV', n=64), _orb(E + out_ * .072 * z, .014 * k, 14, (1, 1, 1), stuff=METAL, col=GOLD_), _orb(E + out_ * .082 * z, .008 * k, 10, (1, 1, 1), stuff=GLOW, col=hexc('ff2a18'), glow=.85)]; M.add(join(q), 'khuyuL', **both)
    fo = lambda u, w: np.interp(u, [0, .10, .55, .80, 1.], [.0640, .0610, .0520, .0500, .0610]) * z + .0045 * k * flutes(w / TAU * 12) ** 1.2 * smooth(.02, .15, u) * smooth(.98, .80, u) + .003 * k * ridge(w, .14); L_ = np.linalg.norm(H_ - E); f = round_(E + d2 * .040 * k, H_ - d2 * .022 * k, out_, fo, np.pi, 34, 109, thick=.006 * k)
    q = [f.steel(lambda u, v: smooth(.11, .05, np.abs(v * 6 - np.round(v * 6))) * (np.round(v * 6) % 2 == 1) * (u > .12) * (u < .74), seed=37., back=True), f.rim(.0062 * k, 'uU', n=91), f.line(np.full(100, .80), np.linspace(-1, 1, 101)[:-1], .0042 * k, closed=True, twist=30), f.line(np.full(100, .12), np.linspace(-1, 1, 101)[:-1], .0034 * k, closed=True), f.rivets(np.full(14, .90), np.arange(14) / 7 - 1, .0046 * k)]
    for e in (1, -1): q += [f.scroll(.46, e * .10, .070 * k, np.radians(e * 35), e, .0046 * k), f.scroll(.46, e * .10, .060 * k, np.radians(180 - e * 35), -e, .0044 * k)]
    for i in range(4): u0 = .18 + .155 * i; p_, n_ = f.at(u0, 0.), f.nor(np.array(u0), np.array(0.)); q.append(thorn(p_ - n_ * .004 * k, p_ + n_ * .042 * k - d2 * .012 * k, p_ + n_ * (.105 - .014 * i) * k - d2 * .060 * k, .0140 * k, 16, 9, None, .7)); q.append(gild(np.array([p_ + n_ * .003 * k + frame(n_) @ A(np.cos(b), np.sin(b), 0) * .0150 * k for b in np.arange(16) / 16 * TAU]), .0028 * k, closed=True))
    M.add(join(q), 'cang1L', **both); G_.build(M, 40.)
    # ---- the legs
    f = round_(T * .84 + N * .16 + P(.012, 0, .004), T * .12 + N * .88 + P(0, 0, .006), (.25, 0, 1), lambda u, w: np.interp(u, [0, .5, 1], [.100, .090, .077]) * z + .006 * k * ridge(w, .12) + .006 * k * flutes(w / 2.2 * 5) ** 1.2 * smooth(0, .12, u) * smooth(1, .9, u), 2.35, 24, 66, thick=.007 * k); M.add(join([f.steel(lambda u, v: smooth(.10, .05, np.abs(v * 5.34 - np.round(v * 5.34))) * (np.round(v * 5.34) % 2 == 0) * (u > .1) * (u < .88), seed=50.), f.rim(.0060 * k, n=120), f.rivets(np.full(9, .94), np.linspace(-.85, .85, 9), .0045 * k)]), 'thighL', **both)
    kn = A(0, .05, 1.); f = cup(N + P(0, 0, .004), kn, .078 * z, 1.35, 10, .0060); q = [f.steel(seed=52.), f.rim(.0055 * k, 'U', n=73), thorn(N + P(0, .004, .075), N + P(0, .030, .128), N + P(0, .090, .172), .020 * k, 18, 10, GOLD_ * .95, .8)]; f = fan(N + P(.080, 0, .002), (1, 0, .15), (0, .15, -1), .014 * k, .100 * k); q += [f.steel(lambda u, v: smooth(.12, .06, np.abs(v * 3.5 - np.round(v * 3.5))) * (u > .25) * (u < .9), seed=53., back=True), f.rim(.0050 * k, 'UvV', n=64), _orb(N + P(.084, 0, .002), .015 * k, 14, (1, 1, 1), stuff=METAL, col=GOLD_)]; M.add(join(q), 'goiL', **both)
    gr = lambda u, w: np.interp(u, [0, .12, .38, .75, 1.], [.072, .071, .072, .058, .057]) * z * (1 + .05 * np.cos(w) * -1 * np.sin(np.pi * u)) + .010 * k * ridge(w, .10) * np.sin(np.pi * np.clip(u * 1.1, 0, 1)) + .0045 * k * flutes(w / TAU * 14) ** 1.2 * smooth(.02, .15, u) * smooth(.98, .85, u)
    f = round_(N + P(0, -.045, .004), F + P(0, .004, 0), (0, 0, 1), gr, np.pi, 34, 99, thick=.006 * k); q = [f.steel(lambda u, v: smooth(.11, .05, np.abs(v * 7 - np.round(v * 7))) * (np.round(v * 7) % 2 == 1) * (u > .14) * (u < .86), seed=54.), f.rim(.0058 * k, 'uU', n=91), f.line(np.full(100, .90), np.linspace(-1, 1, 101)[:-1], .0040 * k, closed=True, twist=30), f.rivets(np.full(12, .95), np.arange(12) / 6 - 1, .0042 * k)]
    for e in (1, -1): q += [f.scroll(.30, e * .06, .070 * k, np.radians(e * 40), e, .0048 * k), f.scroll(.30, e * .06, .060 * k, np.radians(180 - e * 40), -e, .0044 * k)]
    M.add(join(q), 'shinL', **both)
    zz = lambda t: -.070 + .355 * t; wd = lambda t: np.interp(t, [0, .10, .30, .50, .72, .90, 1.], [.030, .049, .053, .058, .048, .024, .0]); ht = lambda t: np.interp(t, [0, .10, .22, .40, .65, .88, 1.], [.090, .118, .122, .092, .060, .036, .012])
    from scipy.interpolate import PchipInterpolator as Pc
    tt = np.linspace(0, 1, 60); wd_, ht_ = Pc(tt, ndimage.gaussian_filter1d(wd(tt), 2.)), Pc(tt, ndimage.gaussian_filter1d(ht(tt), 2.)); feet = {'footL': [], 'toeL': []}
    for i, (t0, t1) in enumerate(((.0, .34), (.30, .44), (.40, .53), (.49, .62), (.58, .71), (.67, .80), (.76, 1.))):
        def lam(u, v, t0=t0, t1=t1, i=i): t = t0 + (t1 - .02 * np.abs(v) - t0) * u; w = v * 1.56; g = (.0060 - .0009 * i + .0030 * u + (0 if i in (0, 6) else 0)); x = (wd_(t) + g) * np.sin(w); y = (ht_(t) + g + .008 * ridge(v, .14)) * np.maximum(np.cos(w), 0) ** .62; return np.stack([F[0] / k + .006 * t + x, y + .003, zz(t) + 0 * x], -1) * k
        f = Plate(lam, 26 if i in (0, 6) else 9, 44, cen=A(F[0], 0, zz((t0 + t1) / 2) * k), thick=.005 * k); b = 'footL' if zz((t0 + t1) / 2) * k < O[2] else 'toeL'; feet[b] += [f.steel(seed=60. + i), f.rim(.0036 * k, 'U' if i < 6 else 'u', n=45)] + ([f.rivets([.5] * 2, [-.55, .55], .0036 * k)] if 0 < i < 6 else [])
    so = np.array([(F[0] / k + .006 * t + e * (wd_(t) + .004), zz(t)) for e, tr in ((1, np.linspace(0, 1, 18)), (-1, np.linspace(1, 0, 18)[1:-1])) for t in tr]); sole = slab(so * k, .014 * k, .002 * k, (0, .0075 * k, 0), rot((1, 0, 0), -PI / 2) @ np.diag([1, -1, -1.]), stuff=LEATHER, col=hexc('17131a')); M.add(sole, ['footL', 'toeL'], mirror=True)
    for b in feet: M.add(join(feet[b]), b, **both)
    # ---- cloth: a robe in long panels, the red cloak that lies on the ground behind him, black fur on his shoulders
    torn = lambda q: .13 * np.interp((q % TAU) / TAU, np.linspace(0, 1, 46), np.random.default_rng(5).random(46)) * k
    for a0, a1, y1, sd, cl in ((-.40, .40, .22, 0, BLOOD_), (.55, 2.02, .30, 1, '1b1a21'), (-2.02, -.55, .30, 2, '1b1a21'), (PI - .60, PI + .60, .20, 3, '1b1a21')):
        _p, G = h.skirt(up(.955), y1 * k * .55, .080 * k if sd == 3 else .135 * k, 6, .016 * k, 'ffffff', grow=.030 * k if sd == 3 else .048 * k, rows=44, cols=57, thick=.012, a0=a0, a1=a1, edgefn=torn); q = M.parts[-1]; M.robe += [q] * (sd < 3); q.col = hexc(cl) * (.62 + .7 * fbm(q.v, 2.4)[:, None])
        if TWO[0]: V2.burn(q, y1 * k * .45, up(.70), k, sd)
        mk_ = len(M.parts)

        def sew(r, c_, wide_=.05, lift=.009, col=GOLD_ * .92):      # gold sewn on the cloth: cloth of its own, so that it stays sharp from afar
            r, c_ = np.asarray(r, float), np.asarray(c_, float); g = np.stack([ndimage.map_coordinates(G[..., q], [r * (G.shape[0] - 1), c_ * (G.shape[1] - 1)], order=1) for q in range(3)], -1); o = unit(g * [1, 0, 1]); t = sheet(g + o * lift * k, .005 * k, o, (np.ptp(r), wide_), stuff=CLOTH, col=col); h.hang(t, None, 1., up(.955))
        rr_ = np.linspace(.01, .985, 40)[:, None]
        if sd == 0:
            fl = flat_(G, 1); W_ = .5 * np.ptp(G[24, :, 0]); sew2 = lambda X, Y: sew(*fl(X * W_, Y * W_ + yc), lift=.013)
            for c0 in (.050, .880): sew(rr_ + np.zeros((1, 3)), np.linspace(c0, c0 + .070, 3)[None] + 0 * rr_)
            for c0 in (.145, .845): sew(rr_ + np.zeros((1, 2)), np.linspace(c0, c0 + .012, 2)[None] + 0 * rr_)
            yc = G[24, 28, 1]; w_ = np.linspace(-1, 1, 3)[None]; x_ = np.linspace(-.50, .50, 17)[None]; v0 = np.linspace(0, 1, 3)[:, None]; sew2(x_ + 0 * v0, .17 * v0 - .03 * np.cos(x_ * 3) + 0 * x_); sew2(x_ + 0 * v0, -.11 + .045 * v0 - .03 * np.cos(x_ * 3) + 0 * x_)
            for q in range(5): v1 = np.linspace(0, 1, 11)[:, None]; m_ = (q - 2) * .20; sew2(m_ * (1 + .30 * v1) + w_ * .085 * (1 - v1 * .97), .19 + (.78 - .17 * abs(q - 2)) * v1 + 0 * w_)      # five points, the middle one the tallest
            yc = G[33, 28, 1]; t_ = np.linspace(0, TAU, 37)[:, None]; q_ = np.linspace(.155, .215, 3)[None]; sew2(np.sin(t_) * q_, np.cos(t_) * q_)
            for i in range(10): b = i / 10 * TAU; v1 = np.linspace(0, 1, 7)[:, None]; ra = .25 + (.36 if i % 2 == 0 else .22) * v1; s_ = w_ * .060 * (1 - v1 * .95); sew2(np.sin(b) * ra + np.cos(b) * s_, np.cos(b) * ra - np.sin(b) * s_)      # and under it the sun with ten rays
        elif sd in (1, 2):
            for c0 in (.012, .964): sew(rr_ + np.zeros((1, 2)), np.linspace(c0, c0 + .024, 2)[None] + 0 * rr_, col=GOLD_ * .62)
            x_ = np.linspace(.04, .96, 90)[None]; v0 = np.linspace(0, 1, 2)[:, None]; sew(.800 + .012 * v0 + 0 * x_, x_ + 0 * v0, col=GOLD_ * .62); sew(.862 + .022 * (1 - 2 * np.abs((x_ * 12) % 1 - .5)) * 1. + .012 * v0, x_ + 0 * v0, col=GOLD_ * .62)
    bl_, pb, nb = h.band(h.trunk, up(.955), .026 * k, .012 * k, '2a1a14', 'hips', lift=.062 * k); q = []
    for i in range(20):
        if i in (0,): continue
        j = i * 2; q.append(_orb((0, 0, 0), .0165 * k, 10, (1, 1, .45), stuff=METAL, col=GOLD_, edge=.4).map(frame(nb[j]), pb[j] + unit(nb[j] * [1, 0, 1]) * .012 * k))
    n_ = unit(nb[0] * [0, 0, 1]); o = pb[0] + n_ * .012 * k; ci = lambda r_, zz: np.stack([np.cos(a) * r_, np.sin(a) * r_, 0 * a + zz], 1) * k + o; q += [_orb(o, .040 * k, 24, (1, 1, .35), stuff=METAL, col=GOLD_ * .9), tube(ci(.041, .004), .0060 * k, 8, closed=True, stuff=METAL, col=GOLD_, edge=.4), tube(ci(.052, .000), .0042 * k, 8, closed=True, stuff=METAL, col=GOLD_, edge=.4), skull(.034 * k, 5).map(None, o + P(0, .004, .012))] + [thorn(o + A(np.sin(b), np.cos(b), 0) * .044 * k, o + A(np.sin(b), np.cos(b), .1) * .056 * k, o + A(np.sin(b), np.cos(b), .1) * (.078 if i % 2 == 0 else .066) * k, .0068 * k, 8, 7, GOLD_, .6) for i, b in enumerate(np.arange(20) / 20 * TAU)]; M.add(join(q), 'hips', soft=0)
    base = h.trunk.like(); base.d -= .045 * k; base.ball(J['arm'] + P(0, .02, 0), A(.10, .085, .10) * k, .05 * k, sym=True); R_, C_ = 48, 110
    G, wt, TT, UU = h.cape(up(1.445), .03, 2.75, .46 * k, 'ffffff', folds=8, amp=.040 * k, lift=.016 * k, rows=R_, cols=C_, thick=.012, segs=6, tatter=(.10 if not TWO[0] else .30) * k, stiff=.75, base=base, bottom=lambda u: .015 * np.sin(u * 7), ways=5, reach=.80); q = M.parts[-1]; nn = R_ * C_; q.col = hexc(BLOOD_) * (.60 + .75 * fbm(q.v, 1.7)[:, None]); q.col[nn:2 * nn] = hexc('17131a'); lo = smooth(.55 * k, .02, q.v[:, 1])[:, None]; q.col *= 1 - .45 * lo
    if TWO[0]: q.col[:] = hexc('24090d') * (.6 + .75 * fbm(q.v, 1.7)[:, None]); V2.burn(q, .10 * k, .80 * k, k, 7.)
    mk_ = len(M.parts)

    def sewc(r, c_, col=GOLD_ * .85, lift=.0085):      # on the cloak: r down 0..1, c_ across -1..1
        r, c_ = np.asarray(r, float), np.asarray(c_, float); g, n = h.on_sheet(G, r, (c_ + 1) / 2, lift * k); n = n * np.sign((n * (g - A(0, 0, .3 * k)) * [1, 0, 1]).sum()); t = sheet(g, .004 * k, n, (np.ptp(r), .05), stuff=CLOTH, col=col); m = r.size; rim = len(t.v) - 2 * m; t_, u_ = r.ravel(), c_.ravel() * 1.375; R, C = r.shape; ed = np.concatenate([np.arange(C), np.arange(1, R) * C + C - 1, (R - 1) * C + np.arange(C - 1)[::-1], np.arange(1, R - 1)[::-1] * C, [0]]); M.add(t, w=wt(np.r_[t_, t_, t_[ed], t_[ed]], np.r_[u_, u_, u_[ed], u_[ed]]))
    r_ = np.linspace(.10, .985, 70)[:, None]
    for e in (1, -1): sewc(r_ + np.zeros((1, 3)), e * np.linspace(.925, .985, 3)[None] + 0 * r_); sewc(r_ + np.zeros((1, 2)), e * np.linspace(.895, .905, 2)[None] + 0 * r_); y_ = np.linspace(.14, .96, 110)[:, None]; w_ = np.linspace(-1, 1, 2)[None]; sewc(y_ + 0 * w_, e * (.860 + .018 * np.sin(y_ * 60) + w_ * .0045), GOLD_ * .7)
    x_ = np.linspace(-.92, .92, 150)[None]; v0 = np.linspace(0, 1, 2)[:, None]; sewc(.900 + .014 * v0 + 0 * x_, x_ + 0 * v0); sewc(.945 + .016 * np.sin(x_ * 70) + .010 * v0, x_ + 0 * v0, GOLD_ * .7)
    fl = flat_(G, -1); yc = up(.72); Q = .235 * k      # the dead sun on his back: a ring, ten long rays, ten that wind like flames, and the crown inside

    def sun(X, Y): r, c_ = fl(X * Q, Y * Q + yc); sewc(r, c_ * 2 - 1, lift=.012)
    w_ = np.linspace(-1, 1, 3)[None]
    for r0, r1 in ((.80, .92), (1.0, 1.045)): t_ = np.linspace(0, TAU, 73)[:, None]; q_ = np.linspace(r0, r1, 3)[None]; sun(np.sin(t_) * q_, np.cos(t_) * q_)
    for i in range(20):
        b = i / 20 * TAU; v1 = np.linspace(0, 1, 18)[:, None]; ra = 1.09 + (.86 if i % 2 == 0 else .56) * v1; s_ = w_ * .100 * (1 - v1 * .96) + (0 if i % 2 == 0 else .065 * np.sin(v1 * 8) * v1); sun(np.sin(b) * ra + np.cos(b) * s_, np.cos(b) * ra - np.sin(b) * s_)
    for i in range(5): v1 = np.linspace(0, 1, 9)[:, None]; sun((i - 2) * .185 * (1 + .32 * v1) + w_ * .078 * (1 - v1 * .96), -.18 + (.66 - .13 * abs(i - 2)) * v1 + 0 * w_)
    x_ = np.linspace(-.47, .47, 15)[None]; v1 = np.linspace(0, 1, 3)[:, None]; sun(x_ + 0 * v1, -.38 + .15 * v1 + 0 * x_); sun(x_ + 0 * v1, -.47 + .045 * v1 + 0 * x_)
    if TWO[0]:      # what was sewn in gold on the cloak now burns
        for q in M.parts[mk_:]: t_ = smooth(up(1.40), .30 * k, q.v[:, 1])[:, None]; q.col = hexc(V2.WHITE_) * (1 - t_) + hexc(V2.FIRE) * t_; q.glow = np.full(len(q.v), .13)
    fp = np.array([U(x_, y_, z_) for x_, y_, z_ in ((.075, 1.440, .125), (.120, 1.468, .090), (.165, 1.480, .010), (.135, 1.490, -.080), (.06, 1.495, -.125), (0, 1.497, -.135))]); line = np.r_[curve(fp, 26), (curve(fp, 26) * [-1, 1, 1])[::-1][1:]]; line = base.onto(line, .012 * k); h.furband(line, 720, .092 * k, .0058 * k, '17151c', 'chest', seed=4, droop=.45, spreadk=.060 * k, tipcol='565266'); h.furband(line, 260, .055 * k, .0060 * k, '0f0e13', 'chest', seed=9, droop=.30, spreadk=.050 * k)
    for e in (1, -1): o = U(e * .092, 1.436, .150); M.add(join([_orb(o, .023 * k, 18, (1, 1, .5), stuff=METAL, col=GOLD_), tube(np.stack([np.cos(a) * .027, np.sin(a) * .027, 0 * a + .003], 1) * k + o, .0036 * k, 7, closed=True, stuff=METAL, col=GOLD_, edge=.4), _orb(o + P(0, 0, .010), .0115 * k, 12, (1, 1, .8), stuff=GLOW, col=hexc('ff2a18'), glow=.8)] + [thorn(o + A(np.sin(b), np.cos(b), 0) * .024 * k, o + A(np.sin(b), np.cos(b), .1) * .034 * k, o + A(np.sin(b), np.cos(b), .1) * .046 * k, .0055 * k, 7, 7, GOLD_, .6) for b in np.arange(10) / 10 * TAU]), 'chest', soft=0)
    # ---- the sword that put out the sun: black, longer than a man, an eye of fire over the guard and runes down its middle
    def half_(y): return np.interp(y, [.092, .125, .150, .185, .215, .260, .60, .98, 1.12, 1.24, LB], [.030, .034, .052, .072, .060, .046, .050, .058, .054, .034, 0.])
    ys_ = np.unique(np.r_[np.linspace(.092, LB - .10, 80), np.linspace(LB - .10, LB, 20)]); hw = ndimage.gaussian_filter1d(half_(ys_), 1.6); hw[-1] = 0; xs = np.linspace(-1, 1, 33); X = xs[None] * hw[:, None]; Y = ys_[:, None] + 0 * X; ax_ = np.abs(xs)[None]; prof = np.interp(np.abs(xs), [0, .16, .30, .40, .74, 1.], [.0085, .0090, .0165, .0175, .0110, .0004])[None]; th = prof * smooth(0, .18, (LB - Y)) ** .5 * (1 + .25 * smooth(.30, .10, Y)); Gf = np.stack([X, Y, th], -1) * k
    q = []
    for e in (1, -1):
        g = Gf * [1, 1, e]; du, dv = np.gradient(g, axis=0), np.gradient(g, axis=1); n = unit(np.cross(du, dv)); n = n * np.where(n[..., 2:] * e < 0, -1, 1); i, j = np.meshgrid(np.arange(len(ys_) - 1), np.arange(32), indexing='ij'); m = (i * 33 + j).ravel(); f_ = np.concatenate([np.stack([m, m + 1, m + 33], 1), np.stack([m + 1, m + 34, m + 33], 1)]); p = Part(g.reshape(-1, 3), f_, n.reshape(-1, 3), stuff=METAL); w = np.tile(np.abs(xs), len(ys_)); base_ = hexc('33323f') * (.8 + .4 * fbm(p.v, 5., 3))[:, None]; ed = smooth(.74, .80, w)[:, None]; fu = smooth(.32, .26, w)[:, None]; p.col = base_ * (1 - ed) + hexc('b9b8c8') * ed; p.col = p.col * (1 - fu) + hexc('121118') * fu; p.edge[:] = ed[:, 0] * .5; q.append(wind(p))
        # runes: ten, one for each bell
        g_ = np.random.default_rng(10)
        for r in range(10):
            y0 = .285 + .075 * r; w = .0060; st = [[(-1, -1), (-1, 1)], [(1, -1), (1, .2)], [(-1, g_.uniform(-.2, .9)), (1, g_.uniform(-.9, .6))]] + ([[(-1, -1), (1, g_.uniform(-.6, .2))]] if r % 2 else [[(0, -1.2), (0, 1.2)]])
            for s_ in st: b_ = np.array([(x * w, y0 + y * .021, .0094) for x, y in s_]) * k * [1, 1, e]; q.append(tube(b_, .0016 * k, 6, n=3, stuff=GLOW, col=hexc(EMBER), glow=1.))
        for s_ in (1, -1): q.append(tube(np.stack([0 * ys_[14:-24] + s_ * np.interp(ys_[14:-24], ys_, hw) * .30, ys_[14:-24], 0 * ys_[14:-24] + .0166], 1) * k * [1, 1, e], .0014 * k, 5, stuff=METAL, col=GOLD_, edge=.4))
    if not TWO[0]:      # the ground edge: both faces end in it, so that the light runs along it in one line
        yy = ys_[2:-1]; hh = np.interp(yy, ys_, hw) - .0010; q += [tube(np.stack([e * hh, yy, 0 * yy], 1) * k, np.stack([0 * yy + .0034, 0 * yy + .0017], 1) * k * np.clip((LB - yy) / .06, .25, 1)[:, None], 8, ref=A(1, 0, 0), stuff=METAL, col=hexc('b9b8c8'), edge=.5) for e in (1, -1)]
    GY = .100      # the guard: above the thumb, so that the whole fist has the grip to itself
    for e in (1, -1): q += [thorn(P(0, GY, 0), P(e * .135, GY - .012, 0), P(e * .235, GY + .085, 0), .0270 * k, 26, 12, GOLD_ * .9, .8, .16), thorn(P(e * .085, GY + .004, 0), P(e * .135, GY + .055, 0), P(e * .118, GY + .130, 0), .0145 * k, 18, 9, None, .8), thorn(P(e * .120, GY - .008, 0), P(e * .160, GY - .040, 0), P(e * .205, GY - .046, 0), .0115 * k, 14, 9, GOLD_ * .85, .8)] + [tube(np.stack([0 * a + e * x_, np.cos(a) * r_ + GY - o_, np.sin(a) * r_ * .85], 1) * k, .0036 * k, 7, closed=True, stuff=METAL, col=GOLD_, edge=.4) for x_, r_, o_ in ((.045, .0275, .003), (.056, .0268, .004), (.105, .0225, .004))]
    ci = lambda r_, zz: np.stack([np.cos(a) * r_, np.sin(a) * r_ + GY + .012, 0 * a + zz], 1) * k
    q += [_orb(P(0, GY + .012, 0), .036 * k, 24, (1, 1, .90), stuff=CLOTH, col=hexc('050408'))] + [tube(ci(.034, e * .017), .0050 * k, 8, closed=True, stuff=GLOW, col=hexc(EMBER), glow=1.) for e in (1, -1)] + [tube(ci(.043, e * .010), .0050 * k, 8, closed=True, stuff=METAL, col=GOLD_, edge=.4) for e in (1, -1)]
    q += [thorn(P(np.sin(b) * .042, np.cos(b) * .042 + GY + .012, e * .022), P(np.sin(b) * .052, np.cos(b) * .052 + GY + .012, e * .029), P(np.sin(b) * .066, np.cos(b) * .066 + GY + .012, e * .032), .0058 * k, 7, 7, GOLD_, .6) for e in (1, -1) for b in np.arange(10) / 10 * TAU]
    lo_ = -HELP - .072; t_ = np.linspace(0, 1, 400); an = t_ * 34 * PI; hr = SHAFT * GS - .0016      # leather, with a gold wire wound round it; both lie inside what the fingers close on
    q += [tube(np.array([[0, lo_, 0], [0, GY - .010, 0]]) * k, hr * k, 18, n=30, stuff=LEATHER, col=hexc('2a1216')), tube(np.stack([np.cos(an) * hr, lo_ + (GY - .014 - lo_) * t_, np.sin(an) * hr], 1) * k, .0014 * k, 5, stuff=METAL, col=GOLD_ * .8)] + [lathe([(hr, y_ - .010), (hr + .007, y_ - .006), (hr + .009, y_), (hr + .007, y_ + .006), (hr, y_ + .010)], 22, stuff=METAL, col=GOLD_).map(None, (0, 0, 0), k) for y_ in (lo_ + .004, GY - .020)]
    py = lo_ - .046; q += [lathe([(.012, py + .050), (.020, py + .040), (.017, py + .034), (.012, py + .020)], 18, stuff=METAL, col=GOLD_).map(None, (0, 0, 0), k), _orb(P(0, py, 0), .030 * k, 22, (1, 1, .8), stuff=METAL, col=GOLD_ * .9)] + [_orb(P(0, py, e * .019), .014 * k, 14, (1, 1, .8), stuff=GLOW, col=hexc('ff2a18'), glow=.9) for e in (1, -1)] + [thorn(P(np.sin(b) * .028, py + np.cos(b) * .028, 0), P(np.sin(b) * .038, py + np.cos(b) * .038, 0), P(np.sin(b) * .054, py + np.cos(b) * .054, 0), .0080 * k, 9, 8, GOLD_, .7) for b in (np.arange(1, 10)) / 10 * TAU]
    if TWO[0]:      # the blade has caught fire: both edges white hot, tongues along them that lean towards the point
        yy = np.linspace(.17, LB - .012, 90); hh = np.interp(yy, ys_, hw)
        for e in (1, -1):
            q.append(tube(np.stack([e * hh, yy, 0 * yy], 1) * k, np.stack([0 * yy + .0046, 0 * yy + .0062], 1) * k * np.clip((LB - yy) / .10, .15, 1)[:, None], 7, ref=A(0, 0, 1), stuff=GLOW, col=hexc(V2.WHITE_), glow=.55))
            for i, y_ in enumerate(np.linspace(.24, LB - .16, 9) + .045 * e): q.append(V2.tongue(P(e * np.interp(y_, ys_, hw) * .90, y_, 0), (e * (.34 if i % 2 else .50), 1, 0), (e, 0, 0), (.17 if i % 2 else .10) * k, (.0170 if i % 2 else .0120) * k, .13, 14, 7, ref=A(0, 0, 1)))
    h.held(join(q), 'R'); return motion(h, k, sk, M, G_)


def pose_(x=.0, y=.0, z=.0, hip=(0, -.02, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.05, .07, 0, 0), R=(.06, -.09, 0, 0), at=(-.42, .87, .07), u=(-.27, -.38, .885), fr=(0, .6, .7), lh=(.40, .84, .16), two=0., al=(.25, -.9, .35), pa=(-.9, 0, -.3), curl=.45, crown=(0, 0, 0), ring=0., sink=.02, pt=0., sp=0., ry=0., sun=(0, 0, 0), flat=0., eR=0., eL=0., cg=0., cs=0.):
    """One pose, lengths in units of the body. at, u: the sword fist and where the blade points. lh: the left wrist; two: 1 when it helps at the hilt; al, pa: where its fingers and its palm look. crown: how far the crown has left the head; ring: how far the ring behind him has turned; sink: how deep the point may enter the ground. pt, sp: the first finger of the left hand stretched (2: the first two), and the fingers spread. ry: he turns whole, feet and all. sun, flat: how far the wheel has left his back, and 1 when it lies flat in the air. eR, eL: how far the elbows are swung from where they would hang."""
    return np.array([x, y, z, *hip, *hr, *head, *L, *R, *at, *u, *fr, *lh, two, *al, *pa, curl, *crown, ring, sink, pt, sp, ry, *sun, flat, eR, eL, cg, cs], float)


_PATH = None
def _path(job): return _PATH(job)


def U_(h, x, y, z): return A(x * h.k, h.up(y), z * h.k)


def motion(h, k, sk, M, G_):
    m = Mover(h, .02); C = Clips(sk)

    m.easy = lambda p, side, w, el, *_, **__: el      # his elbows are led by swivel() over a whole blow, not frame by frame
    m.reach = lambda p, side, w: w; m.shoulder = lambda *_: None; m.clear = m.onto = lambda p, side, goal, u: (goal, u); m.yields = lambda *_: (np.eye(3), np.eye(3), 0.); m.share = lambda *_: None      # and human(), clear() and arms() below do for him what Mover does for the others

    def elbow_(p, S, to, q=0.):
        """Where the tip of an elbow points, as in a human arm: straight back while the arm hangs, down once it is raised in front, back once it is raised to the side. q: how far the upper arm is turned in its socket from there, outward positive."""
        e = 1 if S == 'L' else -1; T_ = p.glob('chest')[0]; d = T_.T @ unit(to * k - p.glob('arm' + S)[1]); c = -d[1]; x = np.cross(A(0, -1, 0), d); r = A(0, 0, -1); h = r * c + np.cross(x, r) + x * (x @ r) / max(1 + c, .05); h = unit(h - d * (h @ d)); return T_ @ (rot(d, e * q) @ h)

    def aloft(p, v):
        """The crown over his left hand (v[54] 0..1): it leaves his head upwards and stands on nothing, a finger's breadth above the claws, whatever the hand does. v[55]: how far it has turned."""
        Rh, oh = p.glob('head'); at0 = oh + Rh @ (sk.off('vuong_mien') + p.t['vuong_mien']); H = p.glob('handL')[0] @ h.d2; T4 = np.array([(lambda g: g[1] + g[0] @ h.d2 * L_[2] * G_.k)(p.glob(n + '3L')) for n, L_ in zip(G_.NAMES, G_.LEN)])
        ax = unit(unit(H) * .55 + A(0, 1, 0)); c = T4.mean(0); c = c + ax * (((T4 - c) @ ax).max() + .034 * k + .020 * h.hk); q = v[54]; to = at0 + (c - at0) * A(smooth(.30, 1., q), smooth(0, .75, q), smooth(.30, 1., q))
        y = Rh @ A(0, 1, 0); Rt = aim_(y, ax) @ Rh; d = Rotation.from_matrix(Rt @ Rh.T).as_rotvec(); Rt = Rotation.from_rotvec(d * smooth(0, 1, q)).as_matrix() @ Rh @ rot((0, 1, 0), v[55]); p.t['vuong_mien'] = Rh.T @ (to - oh) - sk.off('vuong_mien'); p.R['vuong_mien'] = Rh.T @ Rt

    # ---- the robe swells before a lifted leg: every hip plate rides on the piece of cloth under it, and stands off it wherever that cloth is not flat
    CL = []; hp0 = sk.at('hips'); seen_ = {}
    for q in M.robe:
        n = 44 * 57; o_ = [np.hypot(q.v[s_, 0], q.v[s_, 2]).mean() for s_ in (slice(0, n), slice(n, 2 * n))]; ix = (np.arange(n).reshape(44, 57)[:32, ::2]).ravel() + n * int(o_[1] > o_[0]); CL.append((q.v[ix], q.w[ix]))
    CV, CW = np.concatenate([a for a, _ in CL]), np.concatenate([b for _, b in CL]); cb = [i for i in range(len(sk.names)) if CW[:, i].max() > 1e-4]; CW = CW[:, cb]; cb = [sk.names[i] for i in cb]; AN = np.linspace(-.6, 2.8, 341)
    def plate_(X, q):      # where a point lies on a plate at rest (u down, v across) and how far it stands out of it
        ac, hw, L_, P_, rb, y1 = q; u = (y1 - X[:, 1]) / (L_ * k); a = np.arctan2(X[:, 0], X[:, 2]); u_ = np.clip(u, 0, 1); v = (a - ac) / np.maximum(hw * (1 - .10 * u_ - .90 * smooth(.60, 1.02, u_) ** 1.2), .02)
        return u, v, np.hypot(X[:, 0], X[:, 2]) - np.interp(a, AN, rb) - (.066 + .20 * u_ * L_ + .020 * (1 - np.clip(v, -1, 1) ** 2)) * k
    HIP = [(ac, hw, L_, sk.at('hong%dL' % i), R_(h.up(.90), AN), h.up(.918)) for i, (ac, hw, L_, R_) in enumerate(M.hips)]
    UNDER = [[(lambda u, v: np.where((u > 0) & (u < .95) & (np.abs(v) < 1.05) & (CV[:, 0] * e > 0))[0])(*plate_(CV * A(e, 1, 1), q)[:2]) for q in HIP] for e in (1, -1)]

    def ride(p, S):
        """Turn and place of the two hip plates of one side, as seen from the hips."""
        e = 1 if S == 'L' else -1; Gh, oh = p.glob('hips'); V = np.zeros_like(CV); F = np.diag([e, 1., 1.]); out = []
        for j, b in enumerate(cb): R, o = p.glob(b); V += CW[:, j:j + 1] * ((CV - sk.at(b)) @ (Gh.T @ R).T + Gh.T @ (o - oh) + hp0)
        for q, ix in zip(HIP, UNDER[0 if e > 0 else 1]):
            a, b = CV[ix], V[ix]; ma, mb = a.mean(0), b.mean(0); U_s, _, Vt = np.linalg.svd((a - ma).T @ (b - mb)); R = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U_s.T))]) @ U_s.T
            w = Rotation.from_matrix(R).as_rotvec(); l_ = np.linalg.norm(w); R = Rotation.from_rotvec(w * (1 - .45 * max(l_ - .75, 0) / max(l_, 1e-6))).as_matrix()      # past the level it lags behind: its tip lies down on the thigh
            u, v, d = plate_(((V - mb) @ R + ma) * A(e, 1, 1), q); on = (u > 0) & (u < 1.02) & (np.abs(v) < 1.04) & (d < .20 * k); off_ = max(float(np.where(on, d, -k).max()) + .012 * k, 0.) if on.any() else 0.
            P_ = F @ q[3]; out.append((R, mb + R @ (P_ - ma) - P_ + R @ A(np.sin(q[0]) * e, 0, np.cos(q[0])) * off_))
        return out

    def arms(p, v):
        at, u, fr = v[20:23].copy(), unit(v[23:26]), v[26:29]; low = at[1] + u[1] * LB
        if low < -v[44]: y_ = np.clip((-v[44] - at[1]) / LB, -1, 1); w = unit(A(u[0], 0, u[2])) * np.sqrt(1 - y_ ** 2); u = A(w[0], y_, w[2])
        m.grip(p, 'R', at, u, fr, elbow=elbow_(p, 'R', at, v[52])); two = np.clip(v[32], 0, 1); q = v[29:32] * (1 - two) + (at - u * HELP) * two
        if two > .5: m.grip(p, 'L', q, u, fr, elbow=elbow_(p, 'L', q, v[53]), own=False)
        else: m.hand(p, 'L', q, elbow_(p, 'L', q, v[53]), along=unit(v[33:36]), palm=unit(v[36:39]))
        for S, e in (('L', 1), ('R', -1)):      # a forearm turns palm up to palm down and no farther
            if S == 'R' or two > .5: continue
            d_ = h.d2 * A(e, 1, 1); q = Rotation.from_matrix(p.R['hand' + S]).as_quat(); a = 2 * np.arctan2(q[:3] @ d_, q[3]); a = (a + np.pi) % TAU - np.pi; p.R['hand' + S] = p.R['hand' + S] @ rot(d_, 1.45 * np.tanh(a / 1.45) * .5 + np.clip(a, -1.45, 1.45) * .5 - a)
        G_.bend(p, 'R', hold=1.); G_.bend(p, 'L', v[39] * (1 - smooth(0, .5, two)) + .12 * smooth(0, .5, two), smooth(.55, 1., two), v[45], v[46])
        for S, e in (('L', 1), ('R', -1)):
            y_ = (p.glob('arm' + S)[0] @ (h.d * A(e, 1, 1)))[1]; up_ = smooth(-.55, .80, y_); low_ = smooth(-.80, -1., y_); p.turn('vai' + S, -.20 * up_, 0, e * .40 * up_)      # the plates ride up with the arm, the lower ones further
            for i in (2, 3, 4): p.turn('vai%d%s' % (i, S), 0, 0, e * (.17 * up_ - .055 * low_))
        p.move('vuong_mien', *(p.glob('head')[0].T @ v[40:43] * k))      # told as the world sees it, however the head is bent
        if v[54] > 1e-4: aloft(p, v)
        far = np.linalg.norm(v[48:51])
        for n_, g in (('quang', 1), ('quang2', -1)):
            if far + v[51] < 1e-4: p.turn(n_, 0, 0, g * v[43]); continue
            Y = p.glob('root')[0]; C_ = p.glob('chest')[0]; own_ = Rotation.from_rotvec(Rotation.from_matrix(Y.T @ C_).as_rotvec() * (1 - smooth(0, .3, far))).as_matrix(); p.move(n_, *(C_.T @ Y @ v[48:51] * k)); p.R[n_] = C_.T @ Y @ own_ @ rot((1, 0, 0), -1.45 * v[51]) @ rot((0, 0, 1), g * v[43])      # torn from his back it goes its own way
        return p

    def joints(p, last=True):
        """Elbow and knee plates turn half as far as the joint; the hip plates give way to the thigh."""
        half = lambda R, q: Rotation.from_rotvec(Rotation.from_matrix(R).as_rotvec() * q).as_matrix()
        for S, e in (('L', 1), ('R', -1)):
            m = A(e, 1, 1); d_, d2_ = h.d * m, h.d2 * m; F_ = p.R['fore' + S]; p.R['goi' + S] = half(p.R['shin' + S], .5)
            for a_, q in (('khuyu1', .22), ('khuyu', .5), ('khuyu2', .78)): p.R[a_ + S] = half(F_, q)
            l_ = d2_ * .026 * k; p.t['khuyu2' + S] = half(F_, .9) @ l_ - l_; w = np.arccos(np.clip(d_ @ (F_ @ d2_), -1, 1)); p.t['mom' + S] = A(0, 0, -.010 * k * np.sin(w / 2))
            def turned(R, ax): q = Rotation.from_matrix(R).as_quat(); a = 2 * np.arctan2(q[:3] @ ax, q[3]); return (a + np.pi) % TAU - np.pi
            a = turned(p.R['hand' + S], d2_); p.R['cang1' + S] = rot(d2_, .38 * a); p.R['cang2' + S] = rot(d2_, .78 * a); a = turned(p.R['arm' + S], d_); p.R['bap' + S] = p.R['arm' + S] @ rot(d_, -.6 * a)
            if last:
                key = (S,) + tuple(np.round(np.concatenate([p.R.get(b, np.eye(3)).ravel() for b in ('thighL', 'thighR', 'shinL', 'shinR')]), 6)); seen_[key] = got = seen_.get(key) or ride(p, S)
                for i, (R, x) in enumerate(got): p.R['hong%d%s' % (i, S)] = R; p.t['hong%d%s' % (i, S)] = x
        return p

    def show(v, last=False):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', v[12], v[13], v[14], v[15], .22); m.leg(p, 'R', v[16], v[17], v[18], v[19], .30); arms(p, v); p = joints(m.skirts(p), last); p.turn('root', 0, v[47], 0); return p

    def swivel(V, held=True):
        """Leads both elbows through a whole blow at once: the wrists straight, the elbows out of the ribs and clear of the pommel, and never a jump from one side to the other."""
        q_ = np.linspace(-.5, 1.45, 40); s_ = np.linspace(0, 1, 7); la = np.linalg.norm(sk.off('foreR')); lb = np.linalg.norm(sk.off('handR')); V = V.copy(); n = len(V); cost = np.zeros((2, n, len(q_)))
        for i in range(n):
            v = V[i].copy(); v[47] = 0; v[48:54] = 0; p = show(v); I, o = p.glob('itemR'); ax = I @ A(0, 0, 1); T_ = p.glob('chest'); hp = p.glob('hips')[1]; tk = T_[1]; hd = p.glob('head')[1]
            for j, (S, e) in enumerate((('R', -1), ('L', 1))):
                a = p.glob('arm' + S)[1]; w = p.glob('hand' + S)[1]; d = w - a; L = np.clip(np.linalg.norm(d), abs(la - lb) + 1e-3, (la + lb) * .999); d = unit(d); c = (la * la + L * L - lb * lb) / (2 * L); r = np.sqrt(max(la * la - c * c, 0)); h0 = elbow_(p, S, w / k); hs = np.array([rot(d, e * q) @ h0 for q in q_]); E_ = a + d * c + hs * r; f = unit(w - E_); high = smooth(.10, .55, (d @ T_[0])[1]); C_ = .30 * (q_ - .22) ** 2 + 9 * np.maximum(0, q_ - .75 - .45 * high) ** 2 + 6 * np.maximum(0, (hs @ T_[0])[:, 2] - .10) ** 2 * (1 - high)      # a shoulder turns only so far in its socket, and the tip of the elbow never looks ahead unless the hand is above it
                if j == 0 or v[32] > .5: C_ += 5 * np.maximum(0, np.arcsin(np.clip(np.abs(f @ ax), 0, 1)) - .42) ** 2
                tip = hs - f * (hs * f).sum(1)[:, None]; tip = tip / np.maximum(np.linalg.norm(tip, axis=1), 1e-6)[:, None]; th = p.glob('hand' + S)[0] @ A(0, 0, 1); th = ax if j == 0 or v[32] > .5 else th; th = th - f * (f @ th)[:, None]; a_ = np.arctan2((np.cross(-tip, th) * f).sum(1), (-tip * th).sum(1)); C_ += 2.5 * np.maximum(0, np.abs(a_) - 1.25) ** 2 * smooth(.1, .4, np.linalg.norm(th, axis=1))      # palm up to palm down: no farther
                for x0, x1, rb in ((hp, tk, .20), (tk, tk + T_[0] @ A(0, .16, 0) * k, .215), (hd, hd + A(0, .3, 0), .125)):
                    for u_ in (0., .3, .6): P_ = E_ + (w - E_) * u_; t = np.clip((P_ - x0) @ (x1 - x0) / ((x1 - x0) @ (x1 - x0)), 0, 1)[:, None]; C_ += 60 * np.maximum(0, rb + .085 - np.linalg.norm(P_ - x0 - (x1 - x0) * t, axis=1) / k) ** 2
                if j == 0:
                    for u_ in s_[1:]: P_ = a + (E_ - a) * u_; b0 = o - ax * .10 * k; b1 = o - ax * .345 * k; t = np.clip((P_ - b0) @ (b1 - b0) / ((b1 - b0) @ (b1 - b0)), 0, 1)[:, None]; C_ += 80 * np.maximum(0, .125 - np.linalg.norm(P_ - b0 - (b1 - b0) * t, axis=1) / k) ** 2
                cost[j, i] = C_
        step = .9 * (q_[:, None] - q_[None]) ** 2 / .1 ** 2 * .02; step[np.abs(q_[:, None] - q_[None]) > .26] = 1e3
        for j in range(2):
            rest_ = 4 * (q_ - (eR_, eL_)[j]) ** 2 if held else 0; D = cost[j, 0] + rest_; back = []
            for i in range(1, n): X = D[None] + step; b_ = X.argmin(1); back.append(b_); D = X[np.arange(len(q_)), b_] + cost[j, i]
            z = int((D + rest_).argmin()); path = [z]
            for b_ in back[::-1]: z = int(b_[z]); path.append(z)
            V[:, 52 + j] = ndimage.gaussian_filter1d(q_[np.array(path[::-1])], 1.5, mode='nearest')
        return V

    def clear(V, much=9):
        """Goes through a blow frame by frame and pushes the fists away from the body wherever the hilt, a hand or a forearm would enter the armour; where the pommel meets his own sword arm the blade tilts."""
        n = len(V); J = h.J; off = np.zeros((n, 3, 3)); V = V.copy(); s_ = np.linspace(0, 1, 9)[:, None]
        for turn_ in range(much):
            add = np.zeros((n, 3, 3))
            for i in range(n):
                v = V[i].copy(); v[47] = 0; v[48:52] = 0; v[20:23] += off[i, 0]; v[29:32] += off[i, 1]; v[23:26] = unit(v[23:26]) + off[i, 2]; p = show(v); G = {b: p.glob(b) for b in ('hips', 'spine', 'chest', 'head', 'armL', 'armR', 'foreL', 'foreR', 'handL', 'handR', 'itemL', 'itemR', 'thighL', 'thighR', 'shinL', 'shinR')}
                up_ = G['chest'][0] @ A(0, 1, 0); hd = G['head'][0] @ A(0, 1, 0); solid = [(G['hips'][1], G['chest'][1], .20), (G['chest'][1], G['chest'][1] + up_ * .16 * k, .215), (G['head'][1], G['head'][1] + hd * .40, .125), (G['thighL'][1], G['shinL'][1], .095), (G['thighR'][1], G['shinR'][1], .095)]
                I, o = G['itemR']; ax = I @ A(0, 0, 1); both = v[32] > .5; hilt = (o - ax * .10 * k, o - ax * .345 * k, .024)
                own = [(0, *hilt), (0, G['foreR'][1] * .3 + G['handR'][1] * .7, G['handR'][1], .065), (0 if both else 1, G['handL'][1], G['itemL'][1], .048), (0 if both else 1, G['foreL'][1] * .3 + G['handL'][1] * .7, G['handL'][1], .068)]
                for w, a, b, ra in own:
                    q = a + (b - a) * s_
                    for z, (c0, c1, rb) in enumerate(solid + ([(G['armR'][1], G['foreR'][1], .080)] if a is hilt[0] else [])):
                        x = c1 - c0; t = np.clip((q - c0) @ x / max(x @ x, 1e-9), 0, 1)[:, None]; d = q - (c0 + x * t); l = np.linalg.norm(d, axis=1); j = l.argmin(); deep = ra + rb + .008 - l[j] / k
                        if deep > 0: g = d[j] * A(1, .25, 1) + A(0, 0, .35) * k * .1; add[i, w if z < 5 else 2] += unit(g) * deep * (.7 if z < 5 else -2.)
            if np.abs(add).max() < .002: break
            off += ndimage.gaussian_filter1d(add, 1.6, axis=0, mode='nearest') * 1.5; off[0] = off[-1] = 0; L_ = np.linalg.norm(off, axis=2, keepdims=True); off *= np.minimum(1, A(.34, .34, .6)[None, :, None] / np.maximum(L_, 1e-6))
        V[:, 20:23] += off[:, 0]; V[:, 29:32] += off[:, 1]; V[:, 23:26] = unit(V[:, 23:26]) + off[:, 2]; return V

    AR, AL = Limb(h, 'R'), Limb(h, 'L')

    def human(V):
        """Moves fist, blade and elbows as little as it takes for a man's joints to bear the blow (khop.py)."""
        V = swivel(V); n = len(V); rows = {q: np.zeros((n, 3)) for q in ('aR', 'aL', 'hi', 'ch', 'br', 'he', 'h2', 'tL', 'sL', 'tR', 'sR', 'nL', 'nR')}; T_ = np.zeros((n, 3, 3))
        for i in range(n):
            v = V[i].copy(); v[47] = 0; v[48:52] = 0; p = show(v); g = lambda b: p.glob(b)[1] / k; T_[i] = p.glob('chest')[0]
            for a, b in (('aR', 'armR'), ('aL', 'armL'), ('hi', 'hips'), ('ch', 'chest'), ('he', 'head'), ('tL', 'thighL'), ('sL', 'shinL'), ('tR', 'thighR'), ('sR', 'shinR'), ('nL', 'footL'), ('nR', 'footR')): rows[a][i] = g(b)
            rows['br'][i] = rows['ch'][i] + T_[i] @ A(0, .16, 0); rows['h2'][i] = rows['he'][i] + p.glob('head')[0] @ A(0, .18, 0)
        r = rows; solid = [(r['hi'], r['ch'], .20), (r['ch'], r['br'], .215), (r['he'], r['h2'], .125), (r['tL'], r['sL'], .095), (r['tR'], r['sR'], .095), (r['sL'], r['nL'], .075), (r['sR'], r['nR'], .075)]
        ends = np.minimum(np.arange(n), np.arange(n)[::-1]); V[:, 20:23], V[:, 23:26], V[:, 52], q = lead(AR, AL, r['aR'], r['aL'], T_, V[:, 20:23], unit(V[:, 23:26]), V[:, 52], V[:, 53], V[:, 32], HELP, solid, (-.10, -.345, .024), (.10, LB, .015), fixed=1 + 30 * np.exp(-ends / 1.5)); V[:, 53] = np.where(V[:, 32] > .5, q, V[:, 53]); return V

    plays = []; play_ = lambda name, secs, keys, marks=None, feet=None: plays.append((name, secs, keys, marks, feet))      # feet: (seconds, left, right) where the feet keep a time of their own

    def between(V, t):
        """A row of a blow at any moment: some moves are asked for 60 times a second, the rows stand 30 to the second."""
        x = np.clip(t, 0, 1) * (len(V) - 1); i = min(int(x + 1e-6), len(V) - 2); q = x - i; return V[i] if q < 1e-5 else V[i] * (1 - q) + V[i + 1] * q

    def steps(V, T, K, secs):
        """He steps from stance to stance: one foot at a time, lifted, while the other one bears him. A foot that would only creep stays where it stands."""
        n = len(V) - 1; tt = np.arange(n + 1) * secs / n; at = [K[0][c:c + 2].copy() for c in (12, 16)]; way = [np.tile(a, (n + 1, 1)) for a in at]; up_ = np.zeros((n + 1, 2))
        for i in range(1, len(K)):
            t0, t1 = T[i - 1], T[i]; last = i == len(K) - 1; d = [np.linalg.norm(K[i][c:c + 2] - a) for c, a in zip((12, 16), at)]; todo = [f for f in (0, 1) if d[f] > (.004 if last else .03)]; todo.sort(key=lambda f: -d[f]); slot = .15
            if len(todo) == 2 and t1 - t0 < 2 * slot and not last: todo = todo[:1]      # no time for two: the other foot follows in the next stretch
            w = (t1 - t0) / max(len(todo), 1)
            for j, f in enumerate(sorted(todo) if len(todo) == 2 and w > .3 else todo[::-1]):
                w_ = min(w, .34); b = t1 - (len(todo) - 1 - j) * w if not last else t0 + j * w + w_; a = b - w_; u = np.clip((tt - a) / w_, 0, 1); q = K[i][(12, 16)[f]:(12, 16)[f] + 2]; l = np.linalg.norm(q - at[f]); go_ = u * u * (3 - 2 * u); way[f] = way[f] * (1 - go_[:, None]) + q * go_[:, None]; up_[:, f] += np.sin(PI * u) * min(.065, .02 + .25 * l); at[f] = q.copy()
        for f, c in enumerate((12, 16)): V[:, c:c + 2] = way[f]; V[:, c + 2] = np.maximum(V[:, c + 2], up_[:, f])

    def path_(job):
        """The course of one blow, a row of numbers for every frame. Wherever the blade is fast its edge leads: the flat of it never slaps the air."""
        name, secs, keys, marks, feet = job
        T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; n = int(round(secs * 30)); V = np.array([kf(i / n, T, K) for i in range(n + 1)])
        if feet: V[:, 12:20] = [kf(i / n, [q[0] / secs for q in feet], [np.r_[q[1], q[2]] for q in feet]) for i in range(n + 1)]
        elif name != 'roi': low = np.array(K); low[:, [14, 18]] *= low[:, [14, 18]] > .055; V[:, [14, 18]] = [kf(i / n, T, low[:, [14, 18]]) for i in range(n + 1)]; steps(V, [q * secs for q in T], K, secs)      # small lifts that were told are left to the steps
        else: steps(V, [q * secs for q in T], K, secs)
        V = clear(human(V), 5)
        if name == 'die': a = int(round(2.2 * 30)); u_ = np.arange(n - a + 1) / (n - a); V[a:] = [between(V.copy(), (a + (n - a) * .5 * (1 - (1 - q) ** 2)) / n) for q in u_]      # he lies there: the last movement dies away, nothing pulls him back to where the pose was told
        w_ = unit(V[:, 23:26]); tip = V[:, 20:23] + w_ * LB * .8; c, s_ = np.cos(V[:, 47]), np.sin(V[:, 47]); W = np.stack([c * tip[:, 0] + s_ * tip[:, 2], tip[:, 1], c * tip[:, 2] - s_ * tip[:, 0]], 1); vel = np.gradient(W, axis=0) * 30; vel = np.stack([c * vel[:, 0] - s_ * vel[:, 2], vel[:, 1], s_ * vel[:, 0] + c * vel[:, 2]], 1)
        across = np.cross(w_, vel); sp = np.linalg.norm(across, axis=1); f = unit(V[:, 26:29] - w_ * (V[:, 26:29] * w_).sum(1, keepdims=True)); last = f[0]; out = []
        for i in range(n + 1):
            e = across[i] / max(sp[i], 1e-6); e = e if e @ last >= 0 else -e; g = f[i] if f[i] @ last >= 0 else -f[i]; q = smooth(1.2, 4.5, sp[i]); last = unit(g * (1 - q) + e * q); out.append(last)
        V[:, 26:29] = unit(ndimage.gaussian_filter1d(np.array(out), 1.1, axis=0)); return V

    def bake_plays():      # every blow is worked out by itself, so several at once
        global _PATH; _PATH = path_; own = os.environ.get('CHI'); todo = [q for q in plays if not own or q[0] in own.split(',')]
        with multiprocessing.get_context('fork').Pool(min(4, os.cpu_count())) as pool: rows = pool.map(_path, todo, chunksize=1)
        for (name, secs, keys, marks, _), V in zip(todo, rows): C.bake(name, lambda t: show(between(V, t), True), secs, False, marks=marks)

    eR_, eL_ = swivel(np.array([pose_()] * 3), False)[1, 52:54]; HOLD_ = dict(eR=eR_, eL=eL_); N = pose_(**HOLD_); RT = TAU / 10      # the ring has ten rays: a tenth of a turn looks like none

    def idle(t): b = wave(t); s_ = wave(t, 1, .2); return show(pose_(x=-.03 + .022 * b, y=.05 * s_, z=.006 * s_, hip=(.008 * s_, -.02 - .004 * b, 0), head=(.10 - .02 * b, .14 * wave(t, 1, .35), .03 * s_), at=(-.42, .87 + .008 * b, .07), u=(-.27, -.38 - .015 * b, .885), lh=(.40, .84 + .010 * b, .16), curl=.45 + .12 * wave(t, 2, .1), ring=RT * t * 2, **HOLD_), True)
    C.bake('idle', idle, 5.0)

    def goer(t, mode):
        a = -np.cos(TAU * t); b = wave(t, 2, .05)
        if mode == 'walk': return pose_(at=(-.42, .88 + .012 * b, .06 + .06 * a), u=(-.28, -.34, .90), lh=(.40, .84 + .010 * b, .12 - .13 * a), curl=.55, ring=RT * t)
        return pose_(at=(-.43, .90 + .02 * b, -.04 + .07 * a), u=(-.34, .10, .94), fr=(0, .7, .3), lh=(.34, 1.12 + .02 * b, .36 - .10 * a), al=(.1, .2, 1), pa=(-.6, -.6, 0), curl=.7, ring=RT * t)

    go_ = {q: dict(zip(('eR', 'eL'), swivel(np.array([goer(t, q) for t in np.arange(8) / 8]), False)[:, 52:54].mean(0))) for q in ('walk', 'run')}

    def go(mode, **o): return lambda t: joints(m.go(t, arms=lambda p, t, r: arms(p, goer(t, mode) + np.r_[np.zeros(52), go_[mode]['eR'], go_[mode]['eL'], 0, 0]), **o))
    wv, wn, wd = 1.5, 38, 24; C.bake('walk', go('walk', stride=wv * wd / 30 / k, duty=wd / wn, lift=.080, lean=.01, bob=.016, sway=.024, heel=.42), wn / 30)      # upright and slow: nobody has ever made him hurry
    rv, rn, rd = 5.0, 24, 9; C.bake('run', go('run', stride=rv * rd / 30 / k, duty=rd / rn, lift=.19, lean=.30, bob=.034, sway=.012, twist=.14, run=1., heel=.82), rn / 30); sk.meta['speed'] = dict(walk=wv, run=rv)
    WL, WR = (.09, .22, 0, 0), (.11, -.20, 0, 0); UP = dict(two=1., fr=(0, -.5, .86))
    # ---- spell 1, Phan Quyet Vuong Quyen: the sword goes up to the dead sun, falls point first into the ground, and he turns it twice in the wound: three rings
    dn = lambda s_, tw, by=0.: pose_(.26 + by, tw, 0, (0, -.20 - by * .3, .09), (.06, 0, 0), (.30 - by, -tw, 0), WL, (.11, -.20, 0, .35), at=(-.04, 1.00 - by * .2, .64), u=(.01, -.985, .08), fr=(np.sin(tw * 1.6), .1, np.cos(tw * 1.6)), lh=(.18, 1.25 - by * .3, .52), al=(-.60, .0, .80), pa=(0, -1, .05), curl=.30, sp=.5, sink=s_, ring=RT)
    UL = dict(fr=(0, -.5, .86), lh=(.58, 1.20, .14), al=(.70, .45, .50), pa=(-.2, .75, .5), curl=.20, sp=.7)
    play_('attack1', 2.7, [(0, N),
        (.30, pose_(.14, -.26, -.03, (-.02, -.10, -.02), (0, -.12, 0), (.05, .20, 0), WL, (.11, -.16, 0, .1), at=(-.44, 1.04, .44), u=(-.20, .10, .97), lh=(.42, 1.02, .30), al=(-.1, .1, 1.), pa=(-.6, -.6, .1))),
        (.62, pose_(-.10, -.14, -.02, (-.02, -.04, -.04), (0, -.08, 0), (-.25, .10, 0), WL, WR, at=(-.14, 1.44, .60), u=(-.02, .94, .32), **UL)),
        (.86, pose_(-.24, -.03, 0, (0, -.045, -.05), (0, 0, 0), (-.45, 0, 0), WL, WR, at=(-.06, 1.78, .46), u=(0, 1., .03), **UL)),      # he shows it to the sun
        (.95, pose_(-.16, -.02, 0, (0, -.02, -.02), (0, 0, 0), (-.20, 0, 0), WL, WR, at=(-.05, 1.52, .64), u=(0, -.10, .99), lh=(.40, 1.22, .40), al=(-.2, .3, .9), pa=(-.3, -.8, .3), curl=.25, sp=.6, fr=(0, .3, .8), ring=RT * .5)),
        (1.05, dn(.36, 0.)), (1.16, dn(.38, .02, .04)), (1.30, dn(.30, -.30, -.06)), (1.43, dn(.40, .26, .03)), (1.52, dn(.40, .28, .04)), (1.70, dn(.26, .30, -.16)), (1.84, dn(.44, -.10, .08)), (2.00, dn(.44, -.10, .09)),
        (2.34, pose_(.12, -.04, 0, (0, -.09, .03), (0, 0, 0), (.05, 0, 0), (.07, .12, 0, 0), (.08, -.14, 0, .1), at=(-.44, 1.00, .44), u=(-.18, -.32, .93), lh=(.34, 1.00, .40), ring=RT)), (2.7, pose_(ring=RT))], dict(strike=1.05, strike2=1.43, strike3=1.84))
    # ---- spell 2, Nhat Thuc Den: he lifts the crown from the dark and holds it before the sun; four times the shadow falls
    cr = lambda y_, tw, by, s_=0.: pose_(-.18 + by, tw, .04, (0, -.075 - by * .12, -.03), (0, tw * .4, 0), (-.42 + by, -tw * .5, 0), WL, WR, at=(-.60, 1.16 + by * .3, .06), u=(-.80, -.12 - by, .50), lh=(.13, y_, .30), al=(-.25, .95, .1), pa=(-.35, .1, -.95), curl=.34, sp=1., cg=1., cs=s_ * TAU, ring=RT * 3 * smooth(0, 1, (y_ - 1.6) * 2))
    play_('attack2', 2.7, [(0, N),
        (.34, pose_(.16, .10, .02, (0, -.08, 0), (0, .05, 0), (.38, -.05, 0), WL, WR, at=(-.50, .98, .14), u=(-.55, -.35, .76), lh=(.28, 1.44, .36), al=(-.5, .85, -.1), pa=(-.5, .2, -.85), curl=.30)),
        (.52, pose_(.10, .08, .02, (0, -.07, 0), (0, .05, 0), (.34, -.05, 0), WL, WR, at=(-.54, 1.04, .12), u=(-.62, -.28, .73), lh=(.24, 1.54, .40), al=(-.4, .9, 0), pa=(-.4, .15, -.9), curl=.6, crown=(0, .02, .02))),
        (.86, cr(1.96, .10, -.10)), (.97, cr(2.00, .10, -.14, .05)), (1.05, cr(1.90, .05, .06, .14)), (1.18, cr(1.99, -.16, -.10, .30)), (1.30, cr(1.90, -.20, .06, .40)), (1.43, cr(1.99, .20, -.10, .56)), (1.55, cr(1.90, .24, .06, .66)), (1.67, cr(2.01, 0., -.16, .84)), (1.79, cr(1.88, 0., .16, .96)), (1.94, cr(1.90, 0., .14, 1.)),
        (2.26, pose_(.10, .06, .02, (0, -.06, 0), (0, .04, 0), (.30, -.05, 0), WL, WR, at=(-.50, .98, .16), u=(-.44, -.36, .80), lh=(.24, 1.54, .40), al=(-.4, .9, 0), pa=(-.4, .15, -.9), curl=.6, crown=(0, .02, .02), cs=TAU, ring=RT * 3)), (2.36, pose_(.08, .06, .01, (0, -.05, 0), (0, .03, 0), (.24, -.05, 0), at=(-.46, .95, .18), u=(-.32, -.38, .84), lh=(.28, 1.42, .36), al=(-.4, .85, .1), pa=(-.5, .2, -.85), curl=.4, cs=TAU, ring=RT * 3)), (2.7, pose_(ring=RT * 3, cs=TAU))], dict(strike=1.05, strike2=1.30, strike3=1.55, strike4=1.79))
    # ---- his common blow: one wide cut from his right to his left, both hands
    play_('attack3', 1.9, [(0, N),
        (.36, pose_(.10, -.46, -.05, (-.03, -.12, -.03), (0, -.22, 0), (.05, .52, 0), WL, (.12, -.20, 0, .1), at=(-.52, 1.18, .02), u=(-.72, .26, -.64), lh=(.26, 1.12, .48), al=(-.1, .1, 1), pa=(-.3, -.9, 0), curl=.2, sp=.6)),
        (.62, pose_(.04, -.58, -.06, (-.04, -.12, -.05), (0, -.29, 0), (.05, .66, 0), WL, (.12, -.20, 0, .1), at=(-.52, 1.20, -.02), u=(-.66, .28, -.70), lh=(.22, 1.14, .50), al=(-.1, .1, 1), pa=(-.3, -.9, 0), curl=.1, sp=.8)),
        (.80, pose_(.20, .02, .02, (.02, -.16, .06), (.04, .05, 0), (0, -.05, 0), (.10, .26, 0, 0), (.12, -.22, 0, .3), at=(-.12, 1.02, .60), u=(-.25, -.10, .96), lh=(.50, 1.00, .12), al=(.5, -.3, .8), curl=.5, ring=RT * .5)),
        (.92, pose_(.20, .50, .05, (.04, -.17, .07), (.04, .22, 0), (0, -.38, 0), (.10, .26, 0, 0), (.12, -.22, 0, .5), at=(.13, 1.00, .62), u=(.78, .0, .62), lh=(.52, .98, -.10), al=(.6, -.4, .5), curl=.7, ring=RT)),
        (1.10, pose_(.18, .60, .05, (.04, -.16, .06), (.04, .26, 0), (0, -.48, 0), (.10, .26, 0, 0), (.12, -.22, 0, .5), at=(.16, 1.04, .60), u=(.80, .16, .56), lh=(.52, .98, -.12), al=(.6, -.4, .5), curl=.7, ring=RT)),
        (1.50, pose_(.08, .15, .01, (0, -.07, .02), (0, .05, 0), (0, -.10, 0), (.07, .14, 0, 0), (.09, -.14, 0, .1), at=(-.26, .98, .50), u=(.0, -.28, .96), lh=(.44, .92, .12), ring=RT)), (1.9, pose_(ring=RT))], dict(strike=.86))
    # ---- laughter that is a roar: arms wide, the crown rises from the dark by itself and the ring spins
    ro = lambda y, c_, r_: pose_(-.28, y, 0, (0, -.01, -.02), (0, 0, 0), (-.38, y, 0), (.10, .12, 0, 0), (.12, -.12, 0, 0), at=(-.66, 1.24, .12), u=(-.72, .50, .48), fr=(0, -.2, 1), lh=(.66, 1.28, .14), al=(.75, .55, .30), pa=(-.2, .5, .85), curl=.20, crown=(0, c_, 0), ring=RT * r_)
    play_('howl', 2.8, [(0, N), (.44, pose_(.34, 0, 0, (0, -.14, .02), head=(.40, 0, 0), at=(-.36, .98, .26), lh=(.26, .98, .32), al=(-.4, .3, .8), curl=1.0)), (.92, ro(.12, .10, 1.5)), (1.18, ro(-.06, .16, 2.6)), (1.44, ro(.08, .12, 3.7)), (1.70, ro(-.05, .16, 4.7)), (1.94, ro(.0, .08, 5.5)), (2.24, pose_(.14, 0, 0, (0, -.08, .02), head=(.2, 0, 0), at=(-.44, .98, .24), u=(-.30, -.40, .84), lh=(.42, .90, .22), ring=RT * 6)), (2.8, pose_(ring=RT * 6))])
    play_('hit', .6, [(0, N), (.14, pose_(-.14, .22, .06, (0, -.03, -.05), (-.04, .08, 0), (.16, -.20, .08), (.05, .07, 0, 0), (.07, -.16, 0, .2), at=(-.46, 1.00, .12), u=(-.28, -.42, .84), lh=(.42, .92, .16), crown=(0, .015, -.01))), (.6, N)])
    # ---- for the films: he speaks; he takes the point of the spear in his bare hand, and thrusts the man away
    def talk(t): b = wave(t); e = wave(t, 2, .2); return show(pose_(eR=eR_, x=-.04 + .02 * b, y=.06 * wave(t, 1, .1), hip=(.01 * b, -.02, 0), head=(.14 + .05 * e, .10 * wave(t, 1, .3), .05 * wave(t, 1, .6)), at=(-.42, .87, .07), u=(-.27, -.38, .885), lh=(.36 + .03 * e, 1.06 + .05 * b, .36), al=(.15, .35, .90), pa=(-.25, .90, -.2), curl=.40 + .15 * e, ring=RT * t * 2), True)
    C.bake('talk', talk, 5.0); cat = lambda b, y_=0.: pose_(.06 + b, .32 + y_, 0, (.01, -.06, .04), (0, .15, 0), (.12, -.30, 0), (.08, .16, 0, 0), (.10, -.18, 0, .1), at=(-.50, .94, .10), u=(-.40, -.40, .82), lh=(.10, 1.20, .62), al=(-.35, .45, .80), pa=(-.75, -.1, .6), curl=1.05)
    play_('catch', 3.0, [(0, N), (.16, cat(0.)), (.30, cat(-.05, .05)), (1.6, cat(-.02, .03)), (2.0, cat(.03, 0.)), (2.6, cat(0., .06)), (3.0, cat(0., .06))], dict(strike=.16))
    play_('blast', 1.9, [(0, cat(0., .06)), (.42, pose_(-.10, .60, 0, (0, -.08, -.05), (0, .20, 0), (.05, -.55, 0), WL, WR, at=(-.40, .96, .30), u=(-.20, -.35, .90), lh=(.38, 1.30, .06), al=(.1, .8, .55), pa=(0, -.2, 1), curl=.55, crown=(0, .03, 0), ring=RT * 2)),
        (.70, pose_(.24, -.42, .03, (.02, -.16, .10), (.05, -.20, 0), (.0, .35, 0), (.09, .30, 0, 0), (.12, -.24, 0, .4), at=(-.52, 1.00, -.04), u=(-.55, -.30, .70), lh=(.12, 1.26, .66), al=(.05, .85, .45), pa=(0, -.35, .95), curl=.05, ring=RT * 5)), (1.05, pose_(.26, -.44, .03, (.02, -.16, .10), (.05, -.20, 0), (.0, .35, 0), (.09, .30, 0, 0), (.12, -.24, 0, .4), at=(-.52, 1.00, -.04), u=(-.55, -.30, .70), lh=(.12, 1.27, .67), al=(.05, .85, .45), pa=(0, -.35, .95), curl=.05, ring=RT * 6)), (1.9, pose_(ring=RT * 7))], dict(strike=.68))
    # ---- the opening films, one after the other: each begins as the one before it ends. He sits on the stairs, rises, catches the point between two fingers, looks at the spear, bends down to the man, breaks him
    sit = lambda b=0., s_=0., **o: pose_(**{**dict(x=.16 + b, y=.03 * s_, hip=(0, -.40 + b * .1, -.34), hr=(-.06, 0, 0), head=(.38 + b, .05 * s_, .10), L=(.10, .10, 0, 0), R=(.12, -.06, 0, .05), at=(-.44, .80, .34), u=(-.10, -.70, .70), fr=(0, .7, .7), lh=(.36, .66, .22), al=(-.15, -.45, .9), pa=(-.1, -.9, -.3), curl=.45, crown=(0, 0, 0), sink=.10, ring=RT * s_ * 0), **o})
    play_('phim_ngoi', 6.0, [(0, sit())] + [(i * .75, sit(.022 * np.sin(TAU * i / 8), np.sin(TAU * i / 4))) for i in range(1, 8)] + [(6.0, sit())])
    play_('phim_dung', 4.6, [(0, sit()), (.7, sit(-.02, 0, head=(-.05, 0, .02))), (1.3, sit(.20, 0, head=(-.06, 0, 0), lh=(.36, .72, .20), at=(-.42, .84, .40))),
        (2.1, pose_(.52, 0, 0, (0, -.26, -.16), (.06, 0, 0), (-.20, 0, 0), (.10, .10, 0, 0), (.12, -.10, 0, .1), at=(-.42, .92, .46), u=(-.10, -.76, .64), fr=(0, .7, .7), lh=(.40, .74, .26), al=(.0, -.8, .6), pa=(-.7, -.2, -.5), curl=.35, sink=.10)),
        (3.0, pose_(.16, .06, 0, (0, -.08, -.02), (0, 0, 0), (-.02, 0, 0), (.08, .10, 0, 0), (.10, -.10, 0, 0), at=(-.44, 1.00, .36), u=(-.16, -.74, .66), fr=(0, .7, .7), lh=(.42, .82, .20), sink=.08, ring=RT)),
        (3.6, pose_(-.06, .02, 0, (0, -.01, 0), head=(.12, 0, 0), at=(-.44, .96, .22), u=(-.20, -.56, .80), lh=(.42, .86, .16), ring=RT * 2)), (4.6, pose_(ring=RT * 2))])
    nip = lambda **o: pose_(**{**dict(x=.10, y=.30, hip=(.01, -.06, .04), hr=(0, .14, 0), head=(.16, -.28, 0), L=(.08, .16, 0, 0), R=(.10, -.18, 0, .1), at=(-.50, .92, .06), u=(-.42, -.40, .80), lh=(.24, 1.27, .40), al=(-.38, .88, .28), pa=(-.05, -.28, .96), curl=1.0, pt=2., sp=.9), **o})
    play_('phim_bat', 2.0, [(0, N), (.17, nip(x=.04, y=.34)), (.30, nip(x=.0, y=.38, hip=(.01, -.07, .0), lh=(.25, 1.27, .34))), (.62, nip()), (1.3, nip(ring=RT)), (2.0, nip(ring=RT))], dict(strike=.17))
    play_('phim_nghieng', 6.4, [(0, nip()), (.9, nip(head=(.30, -.20, .10))), (1.7, nip(x=.14, head=(.34, -.24, .42))), (2.6, nip(x=.05, head=(.10, -.30, .36), crown=(0, .008, 0))), (2.85, nip(x=.11, head=(.22, -.30, .38))), (3.1, nip(x=.05, head=(.10, -.30, .36))), (3.35, nip(x=.10, head=(.20, -.30, .37))),
        (4.4, nip(x=.16, head=(.34, -.22, .20), lh=(.23, 1.25, .42))), (5.4, nip(x=.13, head=(.26, -.32, -.04), lh=(.24, 1.28, .39))), (6.4, nip(x=.13, head=(.24, -.30, 0)))])
    low_ = lambda **o: nip(**{**dict(x=.82, y=.20, hip=(.01, -.41, .06), hr=(.12, .10, 0), head=(-.42, -.20, .10), L=(.10, .34, 0, 0), R=(.10, -.36, 0, 1.2), at=(-.56, .62, .22), u=(-.52, -.26, .80), lh=(.40, .82, .72), al=(-.45, .80, .40), pa=(-.10, -.45, .89)), **o})
    play_('phim_cui', 4.4, [(0, nip(x=.13, head=(.24, -.30, 0))), (.5, nip(x=.10, head=(.10, -.30, 0))), (1.8, low_()), (2.5, low_(x=.84, head=(-.40, -.22, .20))), (3.3, low_(x=.81, head=(-.46, -.20, .04))), (4.4, low_())])
    fist = lambda c_, **o: pose_(**{**dict(x=-.10, y=.12, hip=(0, -.05, -.02), head=(.24, -.10, 0), L=(.10, .20, 0, 0), R=(.12, -.20, 0, .1), at=(-.54, .96, .10), u=(-.50, -.34, .79), lh=(.26, 1.24, .52), al=(-.25, .90, .35), pa=(-.10, -.30, .95), curl=c_, sp=.7 * (1 - c_ / 1.25), sun=(0, .95, .10), flat=0., crown=(0, .03, 0)), **o}); T4 = (1.70, 2.15, 2.60, 3.05); K4 = [(0, low_()), (.30, low_(x=.66, head=(-.20, -.2, 0), pt=1., curl=.5)), (.75, pose_(.20, -.20, 0, (0, -.10, 0), (0, -.10, 0), (.10, .25, 0), (.10, .20, 0, 0), (.12, -.20, 0, .1), at=(-.54, .94, .10), u=(-.50, -.34, .79), lh=(.52, 1.02, .34), al=(.50, .30, .80), pa=(.3, -.85, .2), curl=.1, sp=.6, ring=RT)), (1.45, fist(.05, ring=RT * 6))]      # he lets the point go; the sun leaves his back and rises
    for i, t_ in enumerate(T4): c0, c1 = .05 + .28 * i, .05 + .28 * (i + 1); K4 += [(t_ - .10, fist(c0, x=-.12, lh=(.26, 1.26, .50), ring=RT * (6 + i * 3))), (t_, fist(c1, x=.02, hip=(0, -.08, .02), lh=(.25, 1.18, .55), head=(.12, -.10, 0), ring=RT * (8 + i * 3))), (t_ + .14, fist(c1, x=-.06, ring=RT * (8 + i * 3)))]      # the hand closes in four jerks: helmet, shoulders, breast, shield
    K4 += [(3.62, pose_(-.16, .62, 0, (0, -.10, -.06), (0, .22, 0), (.05, -.56, 0), WL, WR, at=(-.44, .98, .28), u=(-.24, -.35, .90), lh=(.44, 1.22, .06), al=(.1, .8, .55), pa=(0, -.2, 1), curl=.6, sun=(0, .75, .0), ring=RT * 20)), (3.84, pose_(.32, -.44, .03, (.02, -.20, .14), (.05, -.20, 0), (-.04, .36, 0), (.09, .36, 0, 0), (.12, -.26, 0, .5), at=(-.54, .98, -.04), u=(-.55, -.30, .70), lh=(.12, 1.12, .70), al=(.05, .85, .45), pa=(0, -.35, .95), curl=.03, sp=.7, sun=(0, .35, .30), ring=RT * 28)),
        (4.30, pose_(.33, -.45, .03, (.02, -.20, .14), (.05, -.20, 0), (-.04, .36, 0), (.09, .36, 0, 0), (.12, -.26, 0, .5), at=(-.54, .98, -.04), u=(-.55, -.30, .70), lh=(.12, 1.13, .70), al=(.05, .85, .45), pa=(0, -.35, .95), curl=.05, sp=.6, sun=(0, .25, .15), ring=RT * 31)), (5.6, pose_(ring=RT * 33))]
    play_('phim_vo', 5.6, K4, dict(vo_mu=T4[0], vo_vai=T4[1], vo_nguc=T4[2], vo_khien=T4[3], strike=3.82))
    # ---- he sinks on his knees, the crown slips from the dark and falls: there was nobody under it
    KN = pose_(.34, 0, 0, (.01, -.430, .02), (.05, 0, 0), (.55, .06, .05), (.06, .28, 0, 0), (.06, -.38, 0, 1.25), at=(-.20, .84, .44), u=(.02, -.97, .20), fr=(0, .16, .98), lh=(.40, .62, .42), al=(.2, -.7, .6), pa=(-.5, -.5, -.5), curl=.4, crown=(0, .0, .01), sink=.44)
    MID = pose_(.10, -.10, -.04, (-.02, -.14, -.04), (0, -.04, 0), (.10, .15, .1), (.06, .20, .02, 0), (.07, -.28, .02, .45), at=(-.30, 1.06, .36), u=(-.06, -.80, .58), fr=(0, .5, .86), lh=(.30, 1.10, .30), al=(-.4, .5, .6), pa=(-.6, 0, -.7), curl=.5, crown=(0, .01, 0), ring=RT)
    LOW = KN.copy(); LOW[0] += .16; LOW[4] -= .02; LOW[9] += .22; F1, F2 = LOW.copy(), LOW.copy(); at_ = show(LOW).glob('vuong_mien')[1] / k; sk.was, sk.now = {}, {}; F2[40:43] = A(.12, .135, .98) - at_; F1[40:43] = F2[40:43] * (.50, .30, .50)
    play_('die', 3.0, [(0, N), (.24, pose_(-.20, .18, .06, (0, -.05, -.06), (-.04, .08, 0), (-.10, -.2, .08), (.05, .07, 0, 0), (.06, -.18, .02, .25), at=(-.48, 1.04, .16), u=(-.26, -.45, .82), lh=(.36, 1.10, .24), crown=(0, .02, 0))), (.80, MID), (1.30, KN), (1.50, LOW), (1.70, LOW), (1.95, F1), (2.20, F2), (3.0, F2)])
    # ================================================================ his own arts: each has a movement that no other has
    ST = dict(two=1., ring=RT)
    # ---- Tam Tram Vo Danh: from the right, from the left, and down from above. He walks into every blow
    play_('tram', 2.9, [(0, N),
        (.34, pose_(.12, -.44, -.04, (-.03, -.10, -.04), (0, -.20, 0), (.02, .50, 0), (.08, .14, 0, 0), (.12, -.22, 0, .1), at=(-.52, 1.10, .06), u=(-.80, .10, -.58), lh=(.28, 1.10, .46), al=(-.1, .1, 1), pa=(-.3, -.9, 0), curl=.2, sp=.6)),
        (.60, pose_(.08, -.58, -.06, (-.05, -.11, -.06), (0, -.28, 0), (.02, .66, 0), (.08, .14, .02, .1), (.12, -.22, 0, .1), at=(-.52, 1.12, .0), u=(-.76, .14, -.64), lh=(.24, 1.14, .50), al=(-.1, .1, 1), pa=(-.3, -.9, 0), curl=.15, sp=.8)),
        (.80, pose_(.20, .02, .02, (.02, -.16, .08), (.04, .05, 0), (-.06, -.02, 0), (.10, .32, 0, 0), (.12, -.22, 0, .4), at=(-.12, 1.06, .60), u=(-.25, -.06, .97), lh=(.50, 1.00, .12), al=(.5, -.3, .8), curl=.5)),
        (.92, pose_(.18, .50, .05, (.04, -.15, .08), (.03, .22, 0), (-.04, -.36, 0), (.10, .32, 0, 0), (.12, -.20, 0, .5), at=(.13, 1.06, .62), u=(.80, .06, .60), lh=(.52, .98, -.10), al=(.6, -.4, .5), curl=.7, ring=RT * .5)),
        (1.08, pose_(.10, .60, .05, (.05, -.12, .08), (.02, .28, 0), (0, -.48, 0), (.10, .32, 0, 0), (.10, .02, .06, .3), at=(.17, 1.14, .58), u=(.60, .78, .16), lh=(.52, .98, -.14), al=(.6, -.4, .5), curl=.8, ring=RT)),
        (1.30, pose_(.20, .0, -.02, (-.02, -.16, .16), (.04, -.05, 0), (-.06, .02, 0), (.10, .10, 0, .45), (.10, .42, 0, 0), at=(-.06, 1.02, .70), u=(.14, -.10, .98), lh=(.48, 1.00, .20), al=(.4, -.2, .9), curl=.5, ring=RT)),
        (1.42, pose_(.18, -.42, -.05, (-.04, -.15, .17), (.03, -.22, 0), (-.04, .32, 0), (.10, .10, 0, .5), (.10, .42, 0, 0), at=(-.46, 1.04, .50), u=(-.84, .0, .54), lh=(.32, 1.06, .52), al=(0, 0, 1), curl=.4, ring=RT)),
        (1.62, pose_(.02, -.16, -.03, (-.02, -.08, .14), (0, -.10, 0), (-.10, .12, 0), (.10, .20, .05, .2), (.10, .42, 0, 0), at=(-.26, 1.42, .60), u=(-.30, .88, .36), lh=(.14, 1.24, .60), al=(-.7, .3, .6), curl=.3, two=.3, ring=RT)),
        (1.80, pose_(-.14, -.02, 0, (0, -.09, .10), (-.02, 0, 0), (-.18, .02, 0), (.10, .40, .10, 0), (.10, .42, 0, 0), at=(-.06, 1.74, .48), u=(0, 1., .06), **ST)),
        (2.00, pose_(.32, .02, 0, (0, -.24, .20), (.10, 0, 0), (-.16, 0, 0), (.10, .62, 0, 0), (.10, .30, 0, .5), at=(-.05, .86, .84), u=(0, -.52, .85), sink=.03, **ST)),
        (2.16, pose_(.33, .02, 0, (0, -.25, .20), (.10, 0, 0), (-.14, 0, 0), (.10, .62, 0, 0), (.10, .30, 0, .5), at=(-.05, .85, .84), u=(0, -.52, .85), sink=.03, **ST)),
        (2.50, pose_(.16, -.04, 0, (0, -.12, .12), (.04, 0, 0), (0, 0, 0), (.08, .40, .02, 0), (.09, .10, .03, .2), at=(-.30, .96, .54), u=(-.16, -.34, .92), lh=(.34, .94, .40), ring=RT)), (2.9, pose_(ring=RT))], dict(strike=.80, strike2=1.30, strike3=2.00))
    # ---- Xuyen Nhat: the sword drawn back along his side like a spear, then he goes through the sun with it
    dp = lambda z_: pose_(.30, .46, .02, (.02, -.26, .26), (.08, .28, 0), (-.18, -.60, 0), (.09, .62, 0, 0), (.12, -.36, 0, .7), at=(-.20, .93, .92 - z_), u=(.02, .06, 1.), fr=(1, 0, 0), lh=(.52, .96, -.06), al=(.5, -.4, -.7), pa=(.2, -.9, .1), curl=.2, sp=.5, ring=RT * 2)
    play_('dam', 2.1, [(0, N),
        (.40, pose_(.14, -.50, 0, (-.02, -.16, -.10), (0, -.30, 0), (.0, .70, 0), (.08, .22, 0, 0), (.12, -.30, 0, .1), at=(-.56, 1.04, .0), u=(.16, .10, .98), fr=(1, 0, 0), lh=(.12, 1.20, .52), al=(-.15, .10, .98), pa=(-.5, -.8, 0), curl=.10, sp=.4)),
        (.78, pose_(.16, -.60, 0, (-.03, -.20, -.16), (0, -.36, 0), (.0, .86, 0), (.08, .22, 0, 0), (.12, -.30, 0, .1), at=(-.58, 1.04, -.10), u=(.18, .10, .98), fr=(1, 0, 0), lh=(.10, 1.21, .54), al=(-.15, .10, .98), pa=(-.5, -.8, 0), curl=.05, sp=.6)),
        (.95, dp(0.)), (1.30, dp(.01)),
        (1.65, pose_(.12, .10, 0, (0, -.12, .10), (.02, .06, 0), (0, -.10, 0), (.08, .30, .03, 0), (.10, -.14, 0, .2), at=(-.38, .96, .48), u=(-.12, -.25, .96), lh=(.44, .90, .10), ring=RT * 2)), (2.1, pose_(ring=RT * 2))], dict(strike=.95))
    # ---- Buoc Vao Hu Khong: he folds into his cloak and is gone; behind the man he rises out of the ground with the sword
    LO = dict(at=(-.54, .84, .06), u=(-.62, -.36, -.62))
    play_('buoc', 2.5, [(0, N),
        (.30, pose_(.24, -.20, 0, (0, -.24, .0), (.06, -.05, 0), (.30, .1, 0), (.08, .14, 0, 0), (.10, -.18, 0, .3), lh=(.16, 1.16, .52), al=(-.80, .50, .2), pa=(-.2, -.1, -.95), curl=.35, **LO)),
        (.60, pose_(.36, -.35, 0, (0, -.42, .02), (.10, -.10, 0), (.40, .2, 0), (.10, .20, 0, 0), (.12, -.26, 0, .8), lh=(.14, 1.00, .62), al=(-.85, .45, .1), pa=(-.1, -.1, -.95), curl=.55, ring=RT, at=(-.54, .70, .06), u=(-.62, -.30, -.70))),
        (1.02, pose_(.34, -.56, -.04, (-.02, -.40, .02), (.10, -.20, 0), (.10, .62, 0), (.10, .22, 0, 0), (.12, -.26, 0, .8), at=(-.54, .70, .02), u=(-.60, -.24, -.76), lh=(.30, .86, .52), al=(-.1, -.2, 1), pa=(-.4, -.9, 0), curl=.2, sp=.6, ring=RT)),
        (1.26, pose_(.12, .05, .0, (0, -.14, .06), (.02, .05, 0), (-.12, 0, 0), (.10, .26, 0, 0), (.12, -.22, 0, .4), at=(-.12, 1.02, .62), u=(-.10, .05, .99), lh=(.50, .94, .14), al=(.4, -.5, .7), curl=.6, ring=RT * 1.5)),
        (1.42, pose_(-.14, .46, .06, (.04, -.03, .06), (-.02, .20, 0), (-.20, -.32, 0), (.10, .26, 0, 0), (.11, -.20, 0, .6), at=(.08, 1.54, .54), u=(.36, .90, .24), lh=(.54, .96, -.06), al=(.6, -.6, .3), curl=.9, ring=RT * 2)),
        (1.62, pose_(-.16, .50, .06, (.04, -.03, .05), (-.02, .22, 0), (-.20, -.35, 0), (.10, .26, 0, 0), (.11, -.20, 0, .6), at=(.09, 1.58, .52), u=(.40, .90, .16), lh=(.54, .96, -.08), al=(.6, -.6, .3), curl=.9, ring=RT * 2)),
        (2.06, pose_(.04, .10, 0, (0, -.07, .02), (0, .05, 0), (0, -.1, 0), (.07, .14, 0, 0), (.08, -.14, 0, .1), at=(-.28, 1.08, .52), u=(-.12, .10, .98), lh=(.44, .92, .16), ring=RT * 2)), (2.5, pose_(ring=RT * 2))], dict(strike=1.26))
    # ---- Goi Kiem Nguoi Chet: an open hand lifts the swords of the fallen out of the ground, one finger sends them
    li = lambda y_, c_, r_, **o: pose_(-.10, .14, .03, (.01, -.03, -.03), (0, .08, 0), (-.16, -.10, 0), WL, WR, at=(-.50, .92, .12), u=(-.46, -.42, .78), lh=(.42, y_, .34), al=(.25, .55, .80), pa=(0, .9, -.3), curl=c_, ring=RT * r_, **o)
    po = lambda x_, r_, y_=0.: pose_(.10, -.22 + y_, 0, (.02, -.09, .05), (.02, -.10, 0), (-.02, .20 - y_, 0), (.08, .22, 0, 0), WR, at=(-.50, .94, .06), u=(-.50, -.42, .72), lh=(.14 + x_, 1.36, .66), al=(-.10 + x_, .06, 1.), pa=(-.55, -.80, 0), curl=1.15, pt=1., ring=RT * r_)
    play_('goi', 3.0, [(0, N),
        (.36, pose_(.22, .20, 0, (.02, -.12, .02), (.02, .08, 0), (.35, -.1, 0), WL, WR, at=(-.46, .92, .16), u=(-.36, -.42, .82), lh=(.40, .66, .34), al=(.25, -.25, .90), pa=(0, .95, .2), curl=.15, sp=.8)),
        (.80, li(1.34, .25, 1., sp=.7)), (1.02, li(1.42, .60, 2.)), (1.20, po(0., 3.)), (1.36, po(-.03, 3.3, .03)), (1.50, po(.05, 4., .06)), (1.66, po(.02, 4.3, .03)), (1.80, po(-.06, 5., -.05)), (1.96, po(-.04, 5.3)), (2.10, po(.02, 6., .06)), (2.30, po(.0, 6.3)),
        (2.62, pose_(.04, .02, 0, (0, -.05, 0), head=(.05, 0, 0), at=(-.45, .93, .16), u=(-.32, -.42, .84), lh=(.36, 1.02, .34), al=(.1, .2, .9), pa=(-.5, -.8, 0), curl=.6, ring=RT * 7)), (3.0, pose_(ring=RT * 7))], dict(strike=1.20, strike2=1.50, strike3=1.80, strike4=2.10))
    # ---- Tuoc Ten: the empty hand closes on the name of the man and drags him near; the sword waits there
    play_('tuoc', 2.7, [(0, N),
        (.36, pose_(.02, .46, 0, (.01, -.06, -.05), (0, .20, 0), (0, -.42, 0), WL, WR, at=(-.48, .98, .16), u=(-.42, -.40, .80), lh=(.44, 1.26, .02), al=(.20, .85, .35), pa=(-.1, -.3, 1), curl=.75)),
        (.70, pose_(.18, -.30, .02, (.02, -.14, .10), (.03, -.14, 0), (-.05, .26, 0), (.09, .30, 0, 0), (.12, -.22, 0, .3), at=(-.50, 1.00, -.04), u=(-.70, -.30, .55), lh=(.12, 1.32, .74), al=(-.02, .42, .90), pa=(-.1, -.88, .42), curl=.05, sp=1., ring=RT)),
        (.92, pose_(.20, -.34, .02, (.02, -.15, .11), (.03, -.16, 0), (-.05, .30, 0), (.09, .30, 0, 0), (.12, -.22, 0, .3), at=(-.50, 1.00, -.05), u=(-.70, -.30, .55), lh=(.11, 1.32, .76), al=(-.02, .42, .90), pa=(-.1, -.88, .42), curl=.10, sp=1., ring=RT)),
        (1.02, pose_(.16, -.26, .02, (.02, -.14, .09), (.03, -.12, 0), (-.05, .22, 0), (.09, .30, 0, 0), (.12, -.22, 0, .3), at=(-.50, 1.00, -.06), u=(-.72, -.28, .52), lh=(.14, 1.32, .66), al=(-.02, .60, .75), pa=(-.1, -.75, .60), curl=1.25, ring=RT * 1.5)),
        (1.34, pose_(-.04, .46, -.02, (-.02, -.10, -.08), (0, .20, 0), (0, -.42, 0), (.09, .30, 0, 0), (.12, -.22, 0, .1), at=(-.48, .98, .26), u=(-.50, -.10, .84), lh=(.42, 1.04, .10), al=(-.20, .55, .80), pa=(-.6, -.6, .3), curl=1.25, ring=RT * 2)),
        (1.60, pose_(.18, -.10, .02, (.0, -.18, .16), (.05, -.06, 0), (-.10, .10, 0), (.09, .34, 0, 0), (.12, -.24, 0, .6), at=(-.20, .98, .74), u=(.16, .04, .98), fr=(0, 1, 0), lh=(.46, .96, -.02), al=(.1, -.3, .9), pa=(-.9, -.2, 0), curl=1.2, ring=RT * 3)),
        (1.80, pose_(.18, -.08, .02, (.0, -.18, .16), (.05, -.05, 0), (-.10, .08, 0), (.09, .34, 0, 0), (.12, -.24, 0, .6), at=(-.20, .97, .74), u=(.16, .04, .98), fr=(0, 1, 0), lh=(.46, .95, -.02), al=(.1, -.3, .9), pa=(-.9, -.2, 0), curl=1.2, ring=RT * 3)),
        (2.24, pose_(.08, -.02, 0, (0, -.08, .04), head=(0, 0, 0), L=(.07, .16, .02, 0), at=(-.34, .98, .42), u=(-.16, -.28, .94), curl=.8, ring=RT * 3)), (2.7, pose_(ring=RT * 3))], dict(strike=1.02, strike2=1.60))
    # ---- Vanh Nhat Bay: he tears the wheel of the sun off his back and it flies, flat and burning, there and back again
    th = lambda **o: pose_(.24, .52, .02, (.02, -.14, .10), (.03, .24, 0), (-.08, -.52, 0), (.09, .30, 0, 0), (.12, -.22, 0, .4), at=(-.43, .92, .30), u=(-.56, -.42, .70), **o)
    play_('vanh', 3.1, [(0, N),
        (.34, pose_(.0, .34, 0, (.01, -.05, -.03), (0, .14, 0), (-.05, -.25, 0), WL, WR, at=(-.46, .94, .20), u=(-.34, -.42, .84), lh=(.46, 1.52, .16), al=(.10, .95, -.2), pa=(-.9, 0, -.3), curl=.30, sp=.8, ring=RT * 2)),
        (.66, pose_(-.10, .62, .02, (.01, -.07, -.08), (0, .28, 0), (-.05, -.50, 0), WL, WR, at=(-.46, .96, .22), u=(-.32, -.40, .86), lh=(.50, 1.54, .02), al=(.25, .80, -.5), pa=(-.7, .1, -.7), curl=.75, ring=RT * 6, sun=(.0, .10, -.02), flat=.0)),
        (.92, th(lh=(.10, 1.34, .66), al=(-.20, .20, .96), pa=(-.3, -.9, .1), curl=.15, sp=1., ring=RT * 12, sun=(.10, -.18, .95), flat=.92)),
        (1.12, th(lh=(.02, 1.26, .70), al=(-.45, .05, .90), pa=(-.3, -.9, .1), curl=.10, sp=1., ring=RT * 19, sun=(.0, -.60, 2.1), flat=1.)),
        (1.50, th(lh=(.06, 1.24, .68), al=(-.35, .10, .92), pa=(-.3, -.9, .1), curl=.20, sp=.8, ring=RT * 31, sun=(.0, -.66, 3.0), flat=1.)),
        (1.88, th(lh=(.12, 1.30, .64), al=(-.10, .55, .80), pa=(0, -.75, .6), curl=.65, ring=RT * 43, sun=(.0, -.60, 2.0), flat=1.)),
        (2.16, pose_(-.06, .30, 0, (0, -.06, -.02), (0, .12, 0), (-.08, -.22, 0), WL, WR, at=(-.46, .96, .14), u=(-.42, -.40, .80), lh=(.46, 1.44, .22), al=(.1, .95, .1), pa=(-.6, 0, .7), curl=.35, sp=.7, ring=RT * 51, sun=(.12, .06, .55), flat=.75)),
        (2.40, pose_(-.05, .16, 0, (0, -.04, -.02), (0, .06, 0), (-.05, -.10, 0), at=(-.44, .94, .18), u=(-.32, -.42, .84), lh=(.46, 1.36, .20), al=(.1, .9, .3), pa=(-.7, 0, .6), curl=.40, ring=RT * 56)), (3.1, pose_(ring=RT * 60))], dict(strike=1.02, strike2=1.88))
    # ---- Quy Truoc Ta: his foot comes down and the stones kneel; then the sword ploughs a furrow of fire out of the ground
    play_('quy', 2.8, [(0, N),
        (.34, pose_(-.06, .05, .05, (-.05, .0, -.02), (-.02, 0, .04), (-.12, 0, 0), (.07, .16, .22, -.1), (.06, -.09, 0, 0), at=(-.50, 1.02, .10), u=(-.62, -.26, .70), lh=(.50, 1.18, .16), al=(.4, .7, .4), pa=(-.4, -.4, .7), curl=.9)),
        (.66, pose_(-.14, .06, .07, (-.06, -.04, -.03), (-.04, 0, .06), (-.16, 0, 0), (.08, .24, .36, -.2), (.06, -.09, 0, 0), at=(-.52, 1.08, .08), u=(-.66, -.20, .70), lh=(.52, 1.28, .12), al=(.4, .75, .4), pa=(-.4, -.4, .7), curl=1.1)),
        (.84, pose_(.30, -.04, 0, (.02, -.20, .10), (.06, 0, 0), (.0, 0, 0), (.09, .30, 0, 0), (.06, -.09, 0, .2), at=(-.50, .92, .02), u=(-.66, -.22, .68), lh=(.46, .78, .20), al=(.3, -.75, .5), pa=(-.4, -.6, -.3), curl=1.2, ring=RT)),
        (1.04, pose_(.26, -.38, -.03, (.0, -.22, .06), (.06, -.18, 0), (-.06, .40, 0), (.09, .30, 0, 0), (.12, -.20, 0, .3), at=(-.54, .80, .0), u=(-.52, -.44, -.70), lh=(.36, .96, .46), al=(-.1, .1, 1), pa=(-.4, -.9, 0), curl=.4, sp=.4, ring=RT, sink=.05)),
        (1.30, pose_(.28, -.50, -.04, (-.02, -.23, .04), (.06, -.24, 0), (-.06, .52, 0), (.09, .30, 0, 0), (.12, -.20, 0, .3), at=(-.54, .79, -.04), u=(-.46, -.44, -.75), lh=(.32, 1.00, .50), al=(-.1, .1, 1), pa=(-.4, -.9, 0), curl=.2, sp=.7, ring=RT, sink=.05)),
        (1.52, pose_(.26, .05, .02, (.02, -.20, .12), (.05, .04, 0), (-.14, 0, 0), (.09, .32, 0, 0), (.12, -.20, 0, .5), at=(-.14, .88, .72), u=(-.05, -.48, .87), lh=(.50, .92, .22), al=(.4, -.4, .8), curl=.5, ring=RT * 2, sink=.05)),
        (1.66, pose_(-.10, .32, .05, (.03, -.05, .08), (-.02, .14, 0), (-.18, -.22, 0), (.09, .32, 0, 0), (.11, -.20, 0, .5), at=(.02, 1.44, .62), u=(.16, .86, .48), lh=(.54, .98, -.02), al=(.6, -.5, .4), curl=.8, ring=RT * 2.5)),
        (1.90, pose_(-.14, .36, .05, (.03, -.04, .07), (-.02, .16, 0), (-.18, -.25, 0), (.09, .32, 0, 0), (.11, -.20, 0, .5), at=(.03, 1.54, .56), u=(.20, .90, .36), lh=(.54, .98, -.05), al=(.6, -.5, .4), curl=.8, ring=RT * 3)),
        (2.34, pose_(.05, .05, 0, (0, -.07, .02), (0, .02, 0), (0, -.02, 0), (.07, .14, .02, 0), (.08, -.14, 0, .1), at=(-.28, 1.06, .52), u=(-.12, .05, .98), lh=(.44, .92, .16), ring=RT * 3)), (2.8, pose_(ring=RT * 3))], dict(strike=.84, strike2=1.52))
    # ---- Vong Xoay Hoang Hon: he turns twice on his heel, the sword a wheel round him
    sp_ = lambda ry, y_, hipy=-.16, **o: pose_(.10, -.10, -.06, (0, hipy, 0), (.02, -.04, 0), (.0, .16, 0), (.13, .10, 0, .15), (.13, -.14, 0, .15), at=(-.54, y_, .34), u=(-.88, -.04, .46), lh=(.56, y_ + .06, .06), al=(.90, .10, .3), pa=(0, -1, .1), curl=.15, sp=.8, ry=ry, ring=RT * ry, **o)
    b_ = m.J['toe'] / k; f_ = m.foot / k; px, pz = .015 - b_[0], -b_[2]      # the ball of his left foot stands on the axis and stays there, the right one is off the ground
    TURN = [(0, (.05, .07, 0, 0), (.06, -.09, 0, 0)), (.14, (.07, .10, .035, .1), (.06, -.09, 0, 0)), (.28, (.10, .14, 0, 0), (.06, -.09, 0, 0)), (.42, (.10, .14, 0, 0), (.10, -.14, .035, .2)), (.56, (.10, .14, 0, 0), (.13, -.18, 0, .1)), (.68, (.03, .06, .045, .2), (.13, -.18, 0, .15)), (.80, (px, pz, 0, .28), (.13, -.18, 0, .3)),
        (.96, (px, pz, 0, .34), (.12, -.20, .10, .55)), (1.40, (px, pz, 0, .34), (.10, -.22, .13, .65)), (1.80, (px, pz, 0, .30), (.12, -.24, .09, .55)), (1.95, (px, pz, 0, .06), (.13, -.34, 0, .45)), (2.24, (px, pz, 0, 0), (.13, -.34, 0, .45)), (2.42, (px, pz, 0, 0), (.09, -.20, .045, .3)), (2.58, (px, pz, 0, 0), (.06, -.09, 0, 0)), (2.72, (.02, .04, .03, .1), (.06, -.09, 0, 0)), (2.86, (.05, .07, 0, 0), (.06, -.09, 0, 0)), (2.9, (.05, .07, 0, 0), (.06, -.09, 0, 0))]
    play_('xoay', 2.9, [(0, N),
        (.38, pose_(.14, -.42, -.04, (-.02, -.14, -.02), (0, -.22, 0), (.02, .50, 0), (.10, .14, 0, 0), (.13, -.18, 0, .1), at=(-.54, 1.04, .06), u=(-.82, .04, -.56), lh=(.30, 1.10, .48), al=(-.4, 0, .9), pa=(-.3, -.9, 0), curl=.4)),
        (.76, pose_(.16, -.54, -.05, (-.03, -.18, -.02), (0, -.30, 0), (.02, .66, 0), (.10, .14, 0, 0), (.13, -.18, 0, .1), at=(-.54, 1.03, .0), u=(-.76, .06, -.64), lh=(.22, 1.12, .54), al=(-.5, 0, .85), pa=(-.3, -.9, 0), curl=.6, ry=-.25)),
        (1.00, sp_(1.05, 1.02)), (1.20, sp_(3.6, 1.05)), (1.40, sp_(TAU, 1.10)), (1.60, sp_(TAU + 2.6, 1.16)), (1.80, sp_(TAU * 2 - .9, 1.20)), (1.98, pose_(.20, .40, .04, (.02, -.18, .06), (.03, .18, 0), (-.04, -.34, 0), (.12, .24, 0, 0), (.13, -.20, 0, .4), at=(-.02, 1.06, .64), u=(.56, .02, .82), lh=(.52, 1.00, -.06), al=(.6, -.4, .5), curl=.6, ry=TAU * 2, ring=RT * TAU * 2)),
        (2.16, pose_(.20, .48, .04, (.02, -.18, .06), (.03, .22, 0), (-.02, -.44, 0), (.12, .24, 0, 0), (.13, -.20, 0, .4), at=(.04, 1.07, .64), u=(.70, .06, .70), lh=(.52, .98, -.10), al=(.6, -.4, .5), curl=.7, ry=TAU * 2, ring=RT * TAU * 2)), (2.54, pose_(.08, .10, 0, (0, -.08, .02), (0, .03, 0), (0, -.06, 0), (.08, .16, .01, 0), (.09, -.14, 0, .1), at=(-.30, .98, .50), u=(-.12, -.25, .96), ry=TAU * 2, ring=RT * 13)), (2.9, pose_(ry=TAU * 2, ring=RT * 13))], dict(strike=1.00, strike2=1.40, strike3=1.98), feet=TURN)
    # ---- Hoi Chuong Thu Muoi: the sword stands in the ground like a bell, and his fist tolls it three times
    be_ = lambda ly, lz, x_, tw=0.: pose_(.20 + x_ * .8, tw, 0, (0, -.13 - x_ * .3, .05), (.05, 0, 0), (.22 - x_, -tw, 0), WL, (.11, -.20, 0, .3), at=(-.10, 1.00, .66), u=(.02, -.99, .04), fr=(0, .05, 1), lh=(.10, ly, lz), al=(-.45, .60, .55), pa=(-.75, -.60, -.1), curl=1.25, ring=RT, sink=.36)
    play_('chuong', 4.4, [(0, N),
        (.36, pose_(-.08, -.12, 0, (0, -.03, -.03), (0, -.05, 0), (-.20, .08, 0), WL, WR, at=(-.26, 1.44, .40), u=(-.20, .55, .80), lh=(.38, 1.05, .24), curl=.6)),
        (.66, pose_(-.12, -.06, 0, (0, -.01, -.04), (0, -.03, 0), (-.25, .05, 0), WL, WR, at=(-.18, 1.42, .66), u=(-.06, -.50, .86), fr=(0, .7, .7), lh=(.36, 1.14, .26), curl=.6)),
        (.86, be_(1.34, .50, 0.)), (1.06, be_(1.70, .34, -.18, .12)), (1.24, be_(1.36, .62, .06, -.06)), (1.40, be_(1.40, .61, .02, -.03)), (1.78, be_(1.76, .30, -.24, .18)), (1.98, be_(1.36, .62, .06, -.06)), (2.14, be_(1.41, .61, .02, -.03)), (2.56, be_(1.82, .26, -.30, .24)), (2.80, be_(1.35, .63, .10, -.08)), (3.10, be_(1.38, .62, .07, -.05)),
        (3.56, pose_(-.04, -.08, 0, (0, -.05, -.01), (0, -.03, 0), (-.05, .05, 0), WL, WR, at=(-.26, 1.30, .62), u=(-.12, -.60, .79), fr=(0, .6, .8), lh=(.40, 1.02, .20), curl=.7, ring=RT)), (3.92, pose_(.02, -.03, 0, (0, -.04, 0), at=(-.46, 1.02, .36), u=(-.28, -.24, .93), ring=RT)), (4.4, pose_(ring=RT))], dict(strike=1.24, strike2=1.98, strike3=2.80))
    # ================================================================ what he keeps for his second life
    # ---- he stands up again: on one knee, the wheel dark; then it turns, the hand closes, and he throws his arms wide
    kn = lambda b=0., hd=.46, r=0.: pose_(.34 + b, .06, .03, (0, -.44 + b * .2, .04), (.05, 0, 0), (hd, .05, .04), (.10, .36, 0, 0), (.12, -.30, .0, .9), at=(-.34, .92, .50), u=(-.06, -.93, .36), fr=(0, .3, .9), lh=(.26, .74, .44), al=(-.1, -.6, .8), pa=(-.3, -.9, -.2), curl=.4, ring=r, sink=.10)
    wd = lambda b, y_=1.36: pose_(-.24 + b, .02, 0, (0, -.04 + b * .2, .02), (-.04, 0, 0), (-.34 - b, 0, 0), (.12, .16, 0, 0), (.13, -.16, 0, .1), at=(-.62, y_ - .10, .14), u=(-.62, .52, .58), lh=(.68, y_, .06), al=(.72, .60, .30), pa=(-.2, .5, .85), curl=.12, sp=1., ring=RT * 6)
    play_('day', 4.6, [(0, N), (.22, pose_(-.16, .16, .05, (0, -.05, -.05), (-.03, .07, 0), (.05, -.2, .08), (.06, .08, 0, 0), (.08, -.18, .02, .2), at=(-.46, 1.00, .22), u=(-.24, -.42, .85), lh=(.32, 1.10, .30))),
        (.62, pose_(.20, .10, .03, (0, -.26, 0), (.03, .03, 0), (.30, 0, .04), (.10, .32, 0, 0), (.11, -.26, 0, .5), at=(-.40, .98, .46), u=(-.16, -.72, .66), lh=(.30, .90, .38), al=(0, -.5, .8), curl=.5)), (.95, kn()), (1.40, kn(-.02, .52)), (1.90, kn(.02, .50, RT)), (2.25, kn(-.04, .24, RT * 3)),
        (2.55, pose_(.30, -.04, 0, (0, -.30, .04), (.05, 0, 0), (.04, 0, 0), (.10, .34, 0, 0), (.12, -.28, 0, .6), at=(-.40, .98, .42), u=(-.22, -.62, .74), lh=(.18, 1.10, .44), al=(-.4, .5, .6), pa=(-.4, .3, -.8), curl=1.3, ring=RT * 5)),
        (2.85, wd(0.)), (3.05, wd(-.03, 1.40)), (3.50, wd(.01, 1.36)), (3.80, wd(-.02, 1.37)), (4.20, pose_(-.02, .03, 0, (0, -.04, 0), head=(.02, 0, 0), at=(-.48, .98, .16), u=(-.40, -.12, .90), lh=(.50, 1.02, .16), al=(.4, -.3, .7), curl=.4, ring=RT * 6)), (4.6, pose_(ring=RT * 6))], dict(strike=2.85))
    # ---- Mat Troi Roi: he leaps (king.gd lifts him), hangs below the wheel that lies flat over him, and comes down behind his point
    hg = lambda b, y_: pose_(-.16 + b, -.05, 0, (0, .0, -.04), (.02, 0, 0), (.36, 0, 0), (.07, .12, .20, .5), (.09, -.18, .10, .7), at=(-.30, y_, .36), u=(-.14, .10, .98), fr=(0, -.5, .86), lh=(.50, y_ - .22, .16), al=(.6, .4, .5), pa=(-.3, -.3, .8), curl=.2, sp=.8, ring=RT * 8 * (y_ - 1.), sun=(0, .95, .10), flat=1.)
    play_('roi', 3.2, [(0, N), (.32, pose_(.36, .05, 0, (0, -.30, .02), (.08, 0, 0), (-.20, 0, 0), (.09, .16, 0, .1), (.10, -.14, 0, .3), at=(-.52, .86, .14), u=(-.62, -.40, .67), lh=(.46, .80, .02), al=(.2, -.8, .2), curl=.7)), (.44, pose_(.34, .05, 0, (0, -.32, .02), (.08, 0, 0), (-.26, 0, 0), (.09, .16, 0, .1), (.10, -.14, 0, .3), at=(-.52, .85, .14), u=(-.62, -.42, .66), lh=(.46, .78, .0), al=(.2, -.8, .2), curl=.8)),
        (.70, pose_(-.10, 0, 0, (0, .02, 0), (0, 0, 0), (-.20, 0, 0), (.07, .04, .06, .9), (.08, -.12, .04, 1.), at=(-.40, 1.40, .30), u=(-.30, .30, .90), lh=(.46, 1.36, .24), al=(.4, .8, .4), curl=.3, ring=RT * 2, sun=(0, .4, .04), flat=.45)), (1.00, hg(0., 1.56)), (1.45, hg(-.06, 1.64)),
        (1.60, pose_(.16, 0, 0, (0, -.06, .02), (.10, 0, 0), (.24, 0, 0), (.08, .16, .14, .3), (.10, -.20, .10, .6), at=(-.32, 1.24, .54), u=(-.06, -.62, .78), fr=(0, .3, .9), lh=(.56, 1.26, .06), al=(.8, .3, .2), pa=(0, -.8, .4), curl=.4, ring=RT * 6, sun=(0, .5, .05), flat=.6)),
        (1.72, pose_(.40, .02, 0, (0, -.42, .10), (.08, 0, 0), (-.10, 0, 0), (.11, .38, 0, 0), (.12, -.30, 0, .8), at=(-.33, .88, .54), u=(-.05, -.92, .38), fr=(0, .3, .9), lh=(.58, 1.02, .04), al=(.8, .1, .2), pa=(0, -.9, .3), curl=.5, sp=.5, sink=.16, ring=RT * 7)), (1.86, pose_(.42, .02, 0, (0, -.43, .10), (.08, 0, 0), (-.06, 0, 0), (.11, .38, 0, 0), (.12, -.30, 0, .8), at=(-.33, .87, .54), u=(-.05, -.92, .38), fr=(0, .3, .9), lh=(.57, .98, .05), al=(.8, 0, .2), pa=(0, -.9, .3), curl=.6, sink=.16, ring=RT * 7)),
        (2.30, pose_(.34, .02, 0, (0, -.38, .08), (.07, 0, 0), (-.02, 0, 0), (.11, .38, 0, 0), (.12, -.30, 0, .7), at=(-.33, .92, .52), u=(-.06, -.90, .43), fr=(0, .3, .9), lh=(.50, .90, .10), curl=.5, sink=.14, ring=RT * 7)), (2.75, pose_(.08, .02, 0, (0, -.12, .03), head=(.04, 0, 0), L=(.08, .20, 0, 0), R=(.09, -.18, 0, .2), at=(-.38, .92, .28), u=(-.22, -.44, .87), lh=(.42, .86, .16), ring=RT * 7)), (3.2, pose_(ring=RT * 7))], dict(strike=1.72))
    # ---- Bao Kiem: three cuts without a breath, right, left and up from below, and the point at the end of them. One hand, the other thrown out behind
    bk = lambda x, y, hip, at, u, lh, rn, L=(.10, .30, 0, 0), R=(.12, -.22, 0, .4), **o: pose_(x, y, .03 * np.sign(y), hip, (.03, y * .4, 0), (-.04, -y * .8, 0), L, R, at=at, u=u, lh=lh, al=(.6, -.3, -.2), curl=.35, sp=.5, ring=RT * rn, **o)
    play_('bao', 3.2, [(0, N), (.30, bk(.06, -.46, (-.03, -.12, -.04), (-.56, 1.14, .04), (-.80, .20, -.56), (.36, 1.14, .42), 0)), (.50, bk(.06, -.54, (-.04, -.13, -.05), (-.56, 1.16, .0), (-.78, .22, -.60), (.34, 1.16, .46), 0)),
        (.70, bk(.18, .04, (.02, -.17, .07), (-.18, 1.08, .60), (-.24, -.04, .97), (.56, 1.02, .02), 1)), (.84, bk(.14, .42, (.04, -.15, .07), (.10, 1.10, .58), (.78, .10, .62), (.60, 1.00, -.14), 2)), (.94, bk(.10, .46, (.04, -.14, .06), (.12, 1.16, .54), (.70, .60, .38), (.60, 1.00, -.16), 2)),
        (1.12, bk(.18, .02, (.01, -.17, .10), (-.14, 1.10, .62), (.20, -.02, .98), (.56, 1.06, .0), 3, L=(.09, .24, 0, 0))), (1.26, bk(.12, -.38, (-.03, -.15, .06), (-.46, 1.06, .40), (-.80, -.10, .58), (.44, 1.12, .26), 4, L=(.09, .24, 0, 0))), (1.38, bk(.20, -.44, (-.04, -.20, .04), (-.52, .88, .16), (-.66, -.52, .54), (.38, 1.10, .36), 4, L=(.09, .24, 0, 0))),
        (1.54, bk(.16, .0, (.01, -.14, .10), (-.22, 1.10, .66), (-.10, .14, .98), (.56, .96, .0), 5)), (1.68, bk(-.12, .26, (.02, -.05, .06), (-.10, 1.56, .48), (.10, .92, .36), (.58, .92, -.12), 6)), (1.86, bk(.02, -.40, (-.03, -.15, -.08), (-.52, 1.24, -.02), (-.20, .02, .98), (.30, 1.18, .50), 7)), (1.98, bk(.02, -.46, (-.03, -.16, -.10), (-.52, 1.24, -.06), (-.16, .0, .98), (.28, 1.18, .52), 7)),
        (2.16, bk(.28, .34, (.03, -.24, .20), (-.16, 1.10, .82), (-.02, -.02, 1.), (.56, 1.10, -.26), 8, L=(.10, .46, 0, 0), R=(.12, -.34, 0, .7))), (2.40, bk(.28, .32, (.03, -.24, .20), (-.17, 1.09, .80), (-.02, -.03, 1.), (.56, 1.08, -.24), 8, L=(.10, .46, 0, 0), R=(.12, -.34, 0, .7))), (2.75, pose_(.08, .04, 0, (0, -.10, .04), L=(.08, .22, 0, 0), R=(.09, -.18, 0, .2), at=(-.36, .96, .36), u=(-.16, -.22, .96), lh=(.46, .92, .10), ring=RT * 8)), (3.2, pose_(ring=RT * 8))], dict(strike=.70, strike2=1.12, strike3=1.54, strike4=2.16))
    # ---- Khoa Hai Loi: the open hand lifts two walls of fire out of the ground, falls like an axe, and the sword falls after it
    play_('khoa', 3.5, [(0, N), (.50, pose_(.22, .16, .02, (.01, -.14, 0), (.04, .06, 0), (.16, -.10, 0), (.09, .20, 0, 0), (.11, -.18, 0, .2), at=(-.52, .94, -.04), u=(-.60, -.40, -.68), lh=(.30, .72, .46), al=(-.2, -.3, .9), pa=(-.2, .9, .3), curl=.5)), (.78, pose_(.24, .18, .02, (.01, -.16, .01), (.04, .06, 0), (.12, -.12, 0), (.09, .20, 0, 0), (.11, -.18, 0, .2), at=(-.52, .94, -.06), u=(-.58, -.42, -.70), lh=(.30, .72, .47), al=(-.2, -.2, .9), pa=(-.2, .9, .3), curl=.6)),
        (1.10, pose_(-.14, -.06, 0, (0, -.05, .02), (-.02, 0, 0), (-.22, .05, 0), (.10, .20, 0, 0), (.11, -.18, 0, .2), at=(-.56, 1.00, .0), u=(-.70, -.20, .68), lh=(.46, 1.60, .36), al=(.2, .8, .5), pa=(-.3, .5, -.8), curl=.25, sp=.9, ring=RT * 2)), (1.35, pose_(-.16, -.08, 0, (0, -.05, .02), (-.02, 0, 0), (-.22, .07, 0), (.10, .20, 0, 0), (.11, -.18, 0, .2), at=(-.56, 1.00, .0), u=(-.70, -.20, .68), lh=(.46, 1.64, .30), al=(.2, .9, .3), pa=(-.7, .1, .6), curl=.1, sp=.2, ring=RT * 3)), (1.66, pose_(-.14, -.20, -.02, (0, -.06, 0), (-.02, -.05, 0), (-.16, .18, 0), (.10, .20, 0, 0), (.11, -.18, 0, .2), at=(-.56, 1.00, .0), u=(-.70, -.20, .68), lh=(.46, 1.68, .20), al=(.1, .95, .1), pa=(-.9, .1, .3), curl=.1, ring=RT * 3)),
        (1.90, pose_(.24, .22, .02, (.02, -.17, .09), (.05, .08, 0), (-.08, -.16, 0), (.10, .34, 0, 0), (.12, -.22, 0, .4), at=(-.56, 1.02, -.08), u=(-.64, .20, -.70), lh=(.36, .98, .62), al=(.05, -.2, .95), pa=(-1, 0, .1), curl=.1, ring=RT * 4)), (2.08, pose_(.12, -.06, -.02, (0, -.14, .05), (.02, 0, 0), (-.08, .05, 0), (.10, .34, 0, 0), (.12, -.22, 0, .4), at=(-.48, 1.40, .14), u=(-.44, .84, -.30), lh=(.44, .96, .44), al=(.2, -.4, .8), pa=(-1, 0, 0), curl=.2, ring=RT * 4)), (2.28, pose_(-.06, -.28, -.03, (-.02, -.10, .02), (-.01, -.10, 0), (-.14, .26, 0), (.10, .34, 0, 0), (.12, -.22, 0, .4), at=(-.40, 1.60, .16), u=(-.26, .88, -.40), lh=(.44, 1.04, .40), al=(.2, -.2, .9), pa=(-.6, -.8, 0), curl=.3, ring=RT * 5)),
        (2.50, pose_(.32, .10, .02, (.01, -.24, .12), (.06, .04, 0), (-.18, -.05, 0), (.10, .36, 0, 0), (.12, -.24, 0, .5), at=(-.24, .88, .68), u=(-.06, -.24, .97), lh=(.56, .96, .02), al=(.6, -.3, .3), curl=.5, ring=RT * 6)), (2.76, pose_(.32, .10, .02, (.01, -.24, .12), (.06, .04, 0), (-.16, -.05, 0), (.10, .36, 0, 0), (.12, -.24, 0, .5), at=(-.24, .87, .67), u=(-.06, -.26, .96), lh=(.54, .94, .04), al=(.6, -.4, .3), curl=.5, ring=RT * 6)), (3.10, pose_(.08, .03, 0, (0, -.09, .03), L=(.08, .20, 0, 0), R=(.09, -.18, 0, .2), at=(-.38, .92, .28), u=(-.20, -.34, .92), lh=(.44, .88, .14), ring=RT * 6)), (3.5, pose_(ring=RT * 6))], dict(strike=1.10, strike2=1.90, strike3=2.50))
    bake_plays()
    if os.environ.get('NHIN'): return h, sk, M, show, m, G_, C
    for nm, n in (('idle', 2), ('talk', 2), ('walk', 1), ('run', 1)):      # where a loop closes the wheels stand a tenth of a turn further, which looks the same: they never spin back to where they began
        if nm in C.all:
            q = C.all[nm]['q']
            for w_, g in (('quang', 1), ('quang2', -1)): e = Rotation.from_quat(q[0, sk.i(w_)]) * Rotation.from_rotvec((0, 0, g * n * TAU / 10)); e = e.as_quat(); q[-1, sk.i(w_)] = e * (1 if e @ q[-2, sk.i(w_)] >= 0 else -1)
    if TWO[0]:
        V2.fold(C, sk, k, LB, U_(h, 0, 1.700, -.225)); lights = [dict(bone='quang', off=[0, 0, .10 * k], col='ff9a3c', range=6.5, power=2.2), dict(bone='itemR', off=[0, 0, .75 * k], col='ff8a2a', range=3.5, power=1.0)]
        return finish('trum_10_2', sk, M, C, (NIGHT, '24090d', 'd2a044', '1b1a21', V2.FIRE, V2.WHITE_), sk.meta['speed'], 4.4, looks=dict(vein=.22, vein_col='ff4a0c', rim=.60, rim_col='ff8a4a', power=1.0), lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, bias=1.5, near=13., feet=['footL', 'footR', 'toeL', 'toeR']))
    lights = [dict(bone='quang', off=[0, 0, -.05 * k], col='ff5a26', range=4.2, power=1.1)]
    return finish('trum_10', sk, M, C, (NIGHT, BLOOD_, 'd2a044', '1b1a21', EMBER, PALE_), sk.meta['speed'], 4.2, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, bias=1.5, near=13., feet=['footL', 'footR', 'toeL', 'toeR']))
