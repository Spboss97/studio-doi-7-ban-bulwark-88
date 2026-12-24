"""Boss 5, the Crimson Abbot: he hated the one honest bell of his abbey and stopped it with wax. He reads the names of the children aloud, and every name becomes a knife.
Behind his head stand the leaves torn from the register, strips with names hang from him, in one hand the book, in the other the bell; his own mouth is sealed."""
from bosses import *
from beasts import _orb
from human import Human
from moves import Mover, kf, wave, pulse
from npc import face
from vu_bo import Way, danced
from boss_09 import ember, lit
import copy

CRIM, DARK, GILT, LEAF, WAX, INK_ = hexc('a01620'), hexc('3c0a12'), hexc('d3a24a'), hexc('e2d3ac'), hexc('e9dfc4'), hexc('3a2018')
def blend(a, b, k): k = np.asarray(k)[..., None]; return np.asarray(a) * (1 - k) + np.asarray(b) * k


def press(p, fn, on=None):
    """Works a finished skin: every point goes out by fn(points) along its normal, and the normals follow the new shape."""
    i = np.arange(len(p.v)) if on is None else np.nonzero(on)[0]; v, n = p.v[i], p.n[i]; e = .0015; g = np.stack([(fn(v + d) - fn(v - d)) / (2 * e) for d in np.eye(3) * e], 1); g -= n * (g * n).sum(1)[:, None]; p.v[i] = v + n * fn(v)[:, None]; p.n[i] = unit(n - g); return p


def leaf(w, L, curl=.0, seed=0, rows=62, cols=17, burnt=.5):
    """A written page that stands on (0,0,0) and looks ahead: lines of ink, a burnt upper edge."""
    g = np.random.default_rng(seed); y = np.linspace(0, 1, rows); x = np.linspace(-1, 1, cols); X, Y = np.meshgrid(x, y); top = 1 - burnt * .16 * np.interp(x, np.linspace(-1, 1, 6), g.random(6)); G = np.stack([X * w * .5 * (.80 + .20 * Y), Y * top[None] * L, curl * L * Y ** 2 + .10 * w * X ** 2 * (1 - .5 * Y)], -1); p = sheet(G, .012, (0, 0, 1), stuff=CLOTH, col=LEAF); n = rows * cols; T = np.tile(Y.ravel(), 2); Q = np.tile(X.ravel(), 2); word = np.where(np.arange(rows)[:, None] % 3 == 1, (g.random((rows, cols)) < .80) * (np.arange(cols)[None] < cols - 2 - g.integers(0, 6, rows)[:, None]), 0.); stain = fbm(G.reshape(-1, 3) * 9. + seed, 1.); c = np.tile(LEAF * g.uniform(.62, .84) * (.55 + .62 * stain[:, None]), (2, 1)); c = blend(c, INK_ * .8, .85 * np.tile(word.ravel(), 2) * (np.abs(Q) < .80) * (T > .08) * (T < .82)); c = blend(c, C_('5a3a20'), .55 * smooth(.72, 1., np.abs(Q))); c = blend(c, C_('3a150c'), smooth(.86, 1., T) * burnt * 1.6 * .9); p.col[:2 * n] = np.clip(c, 0, 1); return p


C_ = hexc


def tongues(seed=0, n=5, tall=.20, wide=.05):
    """A small fire: tongues, pale at the root and dark red at the tips. BONE with its own light, kept low: the shader makes it five times as strong."""
    g = np.random.default_rng(seed); out = []
    for i in range(n):
        a = i / n * TAU + g.uniform(-.3, .3); r = wide * (.60 if i else 0.); H = tall * (g.uniform(.45, .80) if i else 1.); b = wide * g.uniform(.36, .50) * (1.25 if n == 1 else 1); t = np.linspace(0, 1, 10); tw = g.uniform(-.8, .8)
        c = np.stack([np.cos(a + tw * t) * r * (1 - .35 * t) + .10 * wide * np.sin(t * 5 + i), H * t, np.sin(a + tw * t) * r * (1 - .35 * t) + .10 * wide * np.cos(t * 4 + i)], 1); q = tube(c, np.maximum(b * np.sin(PI * (t * .80 + .20)) ** .9 * (1 - t * .55), .0015), 8, n=12, stuff=BONE); h_ = np.clip(.06 + q.v[:, 1] / tall * 1.05, 0, 1); q.col = ember(h_); q.glow = np.interp(h_, [0, .3, 1.], [.24, .17, .10]); out.append(q)
    return join(out)


def taper(h_, r, seed=0):
    """A candle of white wax with what has run down from it, and its flame."""
    g = np.random.default_rng(seed + 9); y = np.linspace(0, 1, 9); q = [lathe([(r * 1.9, -.10 * h_), (r * 1.55, .02 * h_)] + [(r * (1.08 + .10 * np.sin(t * 9 + seed)), h_ * t) for t in y[1:-1]] + [(r * .98, h_), (r * .55, h_ * .985), (0, h_ * .97)], 14, stuff=SKIN, col=C_('a88a5c'))]
    for a in np.linspace(0, TAU, 6)[:-1] + g.uniform(-.4, .4, 5): L_ = g.uniform(.25, .75); q.append(tube([[np.cos(a) * r * .9, h_ * 1.0, np.sin(a) * r * .9], [np.cos(a) * r * 1.15, h_ * (1 - L_ * .6), np.sin(a) * r * 1.15], [np.cos(a) * r * 1.2, h_ * (1 - L_), np.sin(a) * r * 1.2]], [r * .20, r * .24, r * .36], 6, n=6, stuff=SKIN, col=C_('9a7c50')))
    return join(q), tongues(seed, 1, r * 6.0, r * 1.5)


def knife(L, w, seed=0):
    """A name that has become a knife: a straight blade of black iron with a bright edge and a red groove, a plain cross for its guard. It stands on (0,0,0), its point up, and is flat towards z."""
    n = 18; t = np.linspace(0, 1, n); wd = w * np.interp(t, [0, .06, .80, .93, 1], [1.0, .92, .66, .42, .02]); p = tube(np.stack([0 * t, t * L, 0 * t], 1), np.stack([wd, np.maximum(wd * .22, .0015)], 1), 8, ref=(1, 0, 0), stuff=METAL); T = np.clip(p.v[:, 1] / L, 0, 1); x = np.abs(p.v[:, 0]) / np.interp(T, t, wd).clip(1e-4); p.col = blend(C_('4a4248'), C_('d9d2cc'), smooth(.55, .95, x)); gr = smooth(.35, .10, x) * smooth(.90, .75, T); p.col = blend(p.col, C_('b0141c'), gr)
    gd = tube(np.array([[-w * 3.1, .010 * L, 0], [-w * 1.6, -.006 * L, 0], [0, -.010 * L, 0], [w * 1.6, -.006 * L, 0], [w * 3.1, .010 * L, 0]]), np.array([.40, .30, .42, .30, .40]) * w, 6, n=7, stuff=METAL, col=GILT * .85); hd = tube(np.array([[0, -.01 * L, 0], [0, -.16 * L, 0]]), w * .36, 7, n=4, stuff=LEATHER, col=C_('3a0d12')); return join([p, gd, hd, _orb((0, -.175 * L, 0), w * .62, 9, (1, 1, .7), stuff=METAL, col=GILT * .85)])


def tolling(s, rage):
    """The honest bell, finer: a waist with two raised bands, small crosses between them, a lip that has been struck a thousand times. rage: the wax is gone from its mouth and a fire stands in it."""
    prof = [(.0, 0), (.012, -.001), (.022, -.005), (.034, -.014), (.044, -.028), (.0485, -.042), (.0500, -.054), (.0530, -.056), (.0535, -.062), (.0508, -.065), (.0525, -.082), (.0555, -.100), (.0590, -.117), (.0625, -.119), (.0635, -.126), (.0610, -.130), (.0655, -.142), (.0730, -.154), (.0820, -.164), (.0900, -.1715), (.0925, -.177), (.0915, -.182), (.0860, -.183), (.0800, -.178), (.0660, -.158), (.0540, -.130), (.0440, -.080), (.030, -.045), (0, -.036)]
    b = lathe(prof, 44, stuff=METAL, col=C_('b98a44'), edge=.25); inside = np.zeros(len(b.v)); r_ = np.hypot(b.v[:, 0], b.v[:, 2]); inside = (r_ < np.interp(-b.v[:, 1], [.036, .080, .130, .158, .178], [.034, .0465, .0565, .069, .083])) & (b.v[:, 1] < -.036); b.col = b.col * (.55 + .75 * fbm(b.v * s, 4.)[:, None]) * np.where(inside, .35, 1.)[:, None]; low = smooth(-.150, -.176, b.v[:, 1])[:, None]; b.col = blend(b.col, C_('7d8a5a') * .8, .35 * low[:, 0] * noise(b.v * s, 9.)); q = [b]
    if rage: h_ = np.clip((b.v[:, 1] + .183) / .13, 0, 1); f = inside * 1.; b.stuff[inside] = BONE; b.col = blend(b.col, ember(.25 + .6 * h_), f); b.glow = f * .16
    q += [tube(np.stack([np.cos(np.arange(18) / 18 * TAU) * .020, np.sin(np.arange(18) / 18 * TAU) * .020 + .012, 0 * np.arange(18)], 1), .006, 8, closed=True, stuff=METAL, col=C_('b98a44')), tube([[0, -.04, 0], [0, -.185, 0]], .0055, 8, stuff=METAL, col=C_('6a5636')), _orb((0, -.192, 0), .020, 14, (1, 1, 1), stuff=METAL, col=C_('6a5636'))]
    for i in range(8):
        a = i / 8 * TAU; d = A(np.cos(a), 0, np.sin(a)); R = np.stack([np.cross((0, 1, 0), d), A(0, 1, 0), d], 1); o = d * .0562 + A(0, -.091, 0)
        q += [box((0, 0, 0), (.0042, .030, .004), None, .001, stuff=METAL, col=C_('e0b566')).map(R, o), box((0, .004, 0), (.017, .0042, .004), None, .001, stuff=METAL, col=C_('e0b566')).map(R, o)]
    for i in range(22): a = i / 22 * TAU; q.append(_orb((np.cos(a) * .0665, -.1395, np.sin(a) * .0665), .0032, 6, (1, 1, 1), stuff=METAL, col=C_('e0b566')))
    return join(q).map(None, (0, 0, 0), s)


@boss
def trum_05(): return abbot('trum_05')


@boss
def trum_05_2(): return abbot('trum_05_2', True)


def abbot(name, rage=False):
    """rage: the wax he poured into the bell has melted and runs over his own shoulders, candles stand in it; the mitre has split into two horns with fire between them; every torn leaf behind his head has become a knife, a wheel of them, wider than he is tall in the shoulders; the bell is open and burns."""
    h = Human(3.40, wide=.90, limb=.86, headk=1.16, leg=1.06, arm=1.10, seed=55); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; P = lambda x, y, z: A(x, y, z) * k; U = lambda x, y, z: A(x * k, up(y), z * k); H0, hk = J['head'], h.hk; g = np.random.default_rng(5)
    # ---- the face: grey, starved, the mouth closed with a seal of red wax
    SK = '9d8a7a'; face(h, dict(jaw=.92, chin=1.15, brow=1.15, nose=1.30, nosew=.86, nosel=1.15, bridge=.7, cheek=1.12, thin=.9, age=.95, eye=1.05, open=.95, iris='ff3a22', haircol='8a8078', browcol='6a605a', browthick=.9, browtilt=.006, lips='7c5a55', mouthw=1.05, long=1.10), SK, 17000 if not rage else 15000, hollow=.8)
    NZ = (J['neck'] + H0)[2] / 2; lo_, hi_ = up(1.44), H0[1] + .045 * hk
    def neck_(v):
        s_ = np.clip((v[:, 1] - lo_) / (hi_ - lo_), 0, 1); f_ = np.arctan2(np.abs(v[:, 0]), v[:, 2] - NZ); g_ = lambda c, w: np.exp(-((f_ - c) / w) ** 2); return (.0085 * g_(.30 + 1.35 * s_, .17) - .0070 * g_(.62 + 1.5 * s_, .22) - .0050 * g_(.02 + 1.10 * s_ ** 2 + .24, .10) + .0050 * g_(0, .17) * (1 + .35 * np.sin(v[:, 1] / k * 330)) + .0045 * g_(2.15, .16)) * k * smooth(0, .12, s_) * smooth(1., .72, s_)
    for q in M.parts:
        on = (q.stuff == SKIN) & (q.v[:, 1] > lo_) & (q.v[:, 1] < hi_) & (np.hypot(q.v[:, 0], q.v[:, 2] - NZ) < .12 * k)
        if on.sum() > 40: d_ = neck_(q.v[on]) / k; q.col[on] = blend(q.col[on], C_('5a2f2c'), .75 * smooth(.0005, -.0055, d_)); press(q, neck_, on)
    for e in (1, -1): h.onhead(_orb((e * .0325, .1085, .0800), .0105, 10, (1.25, .85, .7), stuff=GLOW, col=C_('ff4a2a'), glow=1.))
    q = [tube(curve([(x - .0012, .0405 - .006 * abs(x) * 20, .1045 - 1.9 * x * x), (x, .0325, .1125 - 1.9 * x * x), (x + .0014, .0215 + .004 * abs(x) * 20, .1055 - 1.9 * x * x)], 7), .00125, 6, stuff=METAL, col=C_('1c1516')) for x in np.linspace(-.030, .030, 9)] + [_orb((x + e_ * .0008, .0315 + e_ * .0095, .1055 - 1.9 * x * x), .0024, 7, (1, 1, .6), stuff=SKIN, col=C_('4a0c10')) for x in np.linspace(-.030, .030, 9) for e_ in (1, -1)]; h.onhead(join(q))
    gw = np.random.default_rng(12); an_ = np.linspace(0, TAU, 40, endpoint=False); wob = 1 + .10 * np.sin(an_ * 3 + 1) + .06 * np.sin(an_ * 7); rings = [(.0, .0052), (.010, .0050), (.0128, .0036), (.0168, .0046), (.0192, .0022), (.0186, -.0040)]; sv = np.concatenate([np.stack([np.cos(an_) * r_ * wob, np.sin(an_) * r_ * wob, 0 * an_ + z_], 1) for r_, z_ in rings]); sf = np.concatenate([[[a * 40 + i_, a * 40 + (i_ + 1) % 40, (a + 1) * 40 + (i_ + 1) % 40], [a * 40 + i_, (a + 1) * 40 + (i_ + 1) % 40, (a + 1) * 40 + i_]] for a in range(5) for i_ in range(40)]).reshape(-1, 3)
    seal = [tube(curve([(x, -.012, .0015), (x * 1.1, -.021, .0005), (x * 1.15, -.024 - L_, -.0045 - L_ * .25)], 9), np.interp(np.linspace(0, 1, 9), [0, .6, .9, 1], [.0044, .0022, .0032, .0010]), 8, stuff=SKIN, col=C_('4c070c')) for x, L_ in ((-.021, .012), (-.010, .030), (.004, .046), (.016, .018), (.024, .006))]; h.onhead(join(seal).map(rot((0, 0, 1), .16), (.004, .0300, .1175)))
    # ---- alb and cassock, down to the ground
    h.trousers(col='2a0b10', low=.12, amp=.4); h.boots(.30, '2a1512', straps=1, buckle=GILT, grow=.006 * k)
    sh = h.shirt(.012 * k, .90, .010, .93, col='ffffff', amp=.45, tris=34000, open_neck=1.49); p = sh_ = M.parts[-1]; p.col = CRIM * .95 * (.60 + .65 * fbm(p.v, 2.6)[:, None])
    def pleat(v, raw=False):      # gathered under the collar, they open out downwards; the arms keep their own creases
        x_, y_ = v[:, 0] / k, v[:, 1]; a_ = np.arctan2(x_, (up(1.60) - y_) / k) + .03 * (noise(v, 1.5) - .5); f_ = np.sqrt(np.sin(a_ * 14 + .8 * np.sin(y_ / k * 3)) ** 2 + .012); m_ = smooth(.25, .19, np.abs(x_)) * smooth(up(1.485), up(1.44), y_) * smooth(.022, .034, np.abs(x_) + .1 * (v[:, 2] < 0)); return f_ if raw else (f_ - .70) * .0150 * k * m_
    f_ = pleat(p.v, True); x_ = np.abs(p.v[:, 0]) / k; m_ = smooth(.25, .19, x_); p.col *= (1 - m_ * .55 * smooth(.60, .12, f_))[:, None]; p.col = blend(p.col, DARK * .7, .8 * np.exp(-((x_ - .024) / .0055) ** 2) * (p.v[:, 2] > 0)); p.col *= (1 - .32 * smooth(.42, .66, fbm(p.v + 5., 5.)) * smooth(up(1.12), up(1.40), p.v[:, 1]))[:, None]; press(p, pleat)
    y_ = np.linspace(1.10, 1.455, 15); y_ = y_[np.abs(y_ - 1.375) > .034]; o = h.trunk.hit(np.stack([0 * y_, up(y_), 0 * y_ + .6 * k], 1), A(0, 0, -1.), .017 * k, far=k); M.add(join([_orb(q_, .0098 * k, 12, (1, 1, .7), stuff=METAL, col=GILT * .62) for q_ in o]), ['hips', 'spine', 'chest'], eps=.03, soft=4)
    # a neckcloth wound three times about the throat, brown with sweat and wax
    an = np.linspace(0, TAU, 241)[:-1]
    for i_, (y0_, r_, w_) in enumerate(((1.470, .098, .017), (1.490, .086, .016), (1.508, .076, .014))):
        wob = .006 * np.sin(an * 2 + i_ * 2.1) + .003 * np.sin(an * 5 + i_); path = np.stack([np.sin(an) * r_ * k, up(y0_ + wob - .020 * np.cos(an)), NZ + np.cos(an) * r_ * 1.02 * k], 1); cl = tube(path, .0135 * k * (1 + .16 * np.sin(an * 7 + i_ * 3) + .08 * np.sin(an * 17 + i_)), 14, closed=True, stuff=CLOTH, col=C_('8c7a5e')); ga_ = 1 - np.abs(np.sin(np.arctan2(cl.v[:, 0], cl.v[:, 2] - NZ) * 23 + 260 * (cl.v[:, 1] - up(y0_)) / k * .35)); press(cl, lambda v: .0035 * k * (np.sqrt(np.sin(np.arctan2(v[:, 0], v[:, 2] - NZ) * 23 + 91 * (v[:, 1] - up(y0_)) / k) ** 2 + .02) - .6)); cl.col *= (1 - .55 * ga_ ** 2)[:, None]
        thr = np.sin((cl.v[:, 1] / k * 1.0 + .10 * np.arctan2(cl.v[:, 0], cl.v[:, 2] - NZ)) * 560); cl.col = blend(cl.col * (.45 + .75 * fbm(cl.v, 6.)[:, None]) * (1 + .10 * thr[:, None]), C_('4a1512'), .75 * smooth(.50, .66, fbm(cl.v + 3., 3.))); M.add(cl, ['neck', 'chest'], eps=.03, soft=6)
    ch_ = curve([U(-.150, 1.440, .085), U(-.105, 1.395, .150), U(0, 1.352, .195), U(.105, 1.395, .150), U(.150, 1.440, .085)], 90); ch_ = h.trunk.onto(ch_, .026 * k); M.add(links(ch_, .019 * k, .0044 * k, n=12, sides=6, col=GILT * .8)[0], ['chest'], eps=.03, soft=0)
    p = sh_; p.w = sk.weigh(p, ['hips', 'spine', 'chest', 'claviL', 'claviR', 'armL', 'armR', 'foreL', 'foreR', 'neck'], .02, soft=26)
    fr = lambda Q: .10 * k * np.exp(-(np.minimum(Q % TAU, TAU - Q % TAU) / .45) ** 2)
    _, G0 = h.skirt(up(1.04), .035, .16 * k, 13, .020 * k, 'ffffff', grow=.020 * k, rows=38 if not rage else 32, cols=126 if not rage else 108, thick=.012, edgefn=lambda Q: fr(Q) * .5); q = M.parts[-1]; q.col = C_('cfc4ac') * (.55 + .7 * fbm(q.v, 3.)[:, None]); lo = smooth(.45, .03, q.v[:, 1]); q.col = blend(q.col, C_('5a1016'), lo * .75)
    NR, NC = (42, 146) if not rage else (40, 138); _, G = h.skirt(up(1.06), .17, .19 * k, 11, .024 * k, 'ffffff', grow=.036 * k, rows=NR, cols=NC, thick=.014, a0=.26, a1=TAU - .26, edgefn=(lambda Q: .16 * k * np.interp(Q % TAU, np.linspace(0, TAU, 38), np.random.default_rng(8).random(38)) ** 2) if rage else None); q = M.parts[-1]; q.col = CRIM * (.55 + .65 * fbm(q.v, 2.2)[:, None]); n = NR * NC; R_, Q_ = np.repeat(np.linspace(0, 1, NR), NC), np.tile(np.linspace(0, 1, NC), NR); ed = np.maximum(smooth(.93, .945, R_), np.maximum(smooth(.035, .025, Q_), smooth(.965, .975, Q_))); q.col[:n] = blend(q.col[:n], GILT * .95, ed); q.col[n:2 * n] = blend(q.col[n:2 * n], DARK, np.ones(n) * .8)
    singe = lambda q, T_, lo_=.80, seed=0.: (lambda e_: (setattr(q, 'col', blend(blend(q.col, C_('1a0a08'), smooth(lo_ - .22, lo_, e_)), ember(.35 + .4 * noise(q.v, 7.)), smooth(lo_ + .10, lo_ + .13, e_))), setattr(q, 'glow', np.maximum(q.glow, .16 * smooth(lo_ + .10, lo_ + .13, e_)))))(T_ + .16 * (noise(q.v + seed, 5.) - .5))      # the hem glows where it burnt away
    if rage: singe(q, 1 - np.clip(q.v[:, 1] / up(1.06), 0, 1), .84)
    b, pb, nb = h.band(h.trunk, up(1.065), .040 * k, .012 * k, '3a1a10', ['hips', 'spine'], lift=.040 * k); h.buckle(pb[0], nb[0], .036 * k, GILT, 'hips', round_=True); HANG = []
    for i, (x_, L_) in enumerate(((.052, .34), (.085, .26))):
        top = U(x_, 1.055, .165); n_ = 40; t_ = np.linspace(0, 1, n_); tw = lambda f_: tube(np.stack([np.cos(t_ * 34 + f_) * .0045 * k, -t_ * L_ * k, np.sin(t_ * 34 + f_) * .0045 * k], 1) + top, .0055 * k, 6, stuff=CLOTH, col=GILT * .9); tas = [_orb((0, .0, 0), .016 * k, 12, (1, 1.1, 1), stuff=METAL, col=GILT), lathe([(.010 * k, -.012 * k), (.017 * k, -.022 * k), (.013 * k, -.034 * k), (.021 * k, -.075 * k), (.024 * k, -.110 * k), (0, -.108 * k)], 16, stuff=CLOTH, col=CRIM * .9)] + [tube([[np.cos(a) * .013 * k, -.03 * k, np.sin(a) * .013 * k], [np.cos(a) * .024 * k, -.085 * k, np.sin(a) * .024 * k], [np.cos(a) * .025 * k, -.122 * k, np.sin(a) * .025 * k]], .0032 * k, 5, n=5, stuff=CLOTH, col=GILT * .85) for a in np.arange(16) / 16 * TAU]; HANG.append(hung(sk, M, 'day%d_' % i, 'hips', top, L_ * k, join(tas), 3, lambda a_, b_: (join([tw(0), tw(PI)]), None))[0])
    # ---- sleeves that hang to the knee, lined with gold
    X = frame(h.d2); SR, SC = 26, 57; e = np.arange(SC) / (SC - 1) * TAU; L = np.linalg.norm(J['hand'] - J['fore']); rows = []
    for t in np.linspace(-.55, .80, SR): v = max(t + .15, 0) / .95; r = (.060 + .085 * v ** 1.3) * k; o = X[:, 0] * np.cos(e)[:, None] + X[:, 1] * np.sin(e)[:, None]; low = np.clip(-o[:, 1], 0, 1)[:, None]; rows.append((J['fore'] + h.d2 * L * t if t > 0 else J['fore'] + h.d * L * t) + o * r + A(0, -1, 0) * low ** 1.5 * (.34 * v ** 2.2 * k) + o * .010 * k * np.sin(e * 7)[:, None] * v)
    Gs = np.stack(rows); s = sheet(Gs, .012, None, stuff=CLOTH, col=CRIM); n = Gs.shape[0] * SC; T = np.tile(np.repeat(np.linspace(0, 1, SR), SC), 2); s.col[:] = CRIM * (.6 + .6 * fbm(s.v, 3.)[:, None]); s.col[:2 * n] = blend(s.col[:2 * n], GILT, smooth(.90, .92, T)); inn = np.arange(len(s.v)); s.col[n:2 * n] = blend(s.col[n:2 * n], DARK, (T[n:] < .9) * .7)
    for S, e_ in (('L', 1), ('R', -1)): pts = [(J['fore'] + h.d2 * L * .55 + P(0, -.09 - .10 * i, 0)) * A(e_, 1, 1) for i in range(4)]; sk.chain('tay%s_' % S, 'fore' + S, pts, .03, stiff=.95, drag=.62, grav=.8, kind='cape')
    pad(sk, M); W = sk.weigh(s, ['armL', 'foreL'], .05, soft=10); dn = smooth(.0, .30 * k, (J['fore'] + h.d2 * L * np.clip((s.v - J['fore']) @ h.d2 / L, -.5, 1)[:, None])[:, 1] - s.v[:, 1] - .10 * k)[:, None]; Wc = along(sk, s, ['tayL_%d' % i for i in (1, 2, 3)], np.clip(dn[:, 0] * 1.05, 0, 1), 'foreL'); M.add(s, w=W * (1 - dn) + Wc * dn, mirror=True)
    h.hands(skin='a9978a', tris=6500)
    for S, e_ in (('L', 1), ('R', -1)):      # the ring of his office, and a second one
        for f_, r_, big in (('f_ring_01_', .0125, 1), ('f_index_01_', .0122, 0)):
            if sk.has(f_ + S): i = sk.i(f_ + S); a_ = sk.pos[i]; ch_ = [j for j, pa in enumerate(sk.parent) if pa == i]; d_ = unit((sk.pos[ch_[0]] - a_) if ch_ else h.d2 * A(e_, 1, 1)); o = a_ + d_ * .016 * k; X_ = frame(d_); a = np.arange(20) / 20 * TAU; M.add(join([tube(o + (np.cos(a)[:, None] * X_[:, 0] + np.sin(a)[:, None] * X_[:, 1]) * r_ * k, .0028 * k, 6, closed=True, stuff=METAL, col=GILT)] + ([_orb(o + A(e_ * .766, .643, 0) * .0135 * k, .0070 * k, 10, (1, 1, 1), stuff=STONE, col=C_('b3121c'))] if big else [])), f_ + S, soft=0)
    # ---- the cope: crimson, a broad gold border, the lamb's cross on its back; a clasp like a seal
    base = h.trunk.like(); base.d -= .040 * k; CR, CC = 96, 210; G, wt, TT, UU = h.cape(up(1.440), .13, 3.55, .46 * k, 'ffffff', folds=9, amp=.034 * k, lift=.018 * k, rows=CR, cols=CC, ways=5, reach=.90, bottom=lambda u_: .20 * smooth(.62, 1., np.abs(u_) / 1.775), thick=.014, segs=5, stiff=.8, base=base); q = M.parts[-1]; nn = CR * CC
    if rage:      # torn after its bones are set, so that they stand where those of the first body stand
        gt = np.random.default_rng(3); a_, b_ = gt.random(15), gt.random(41); up_ = lambda t_, u_: .62 * (np.interp(u_, np.linspace(-1, 1, 15), a_) + .35 * np.interp(u_, np.linspace(-1, 1, 41), b_)) * smooth(.45, 1, t_); q.v[:nn, 1] += up_(TT.ravel(), UU.ravel() / (3.55 / 2)); q.v[nn:2 * nn, 1] += up_(TT.ravel(), UU.ravel() / (3.55 / 2)); rim = np.concatenate([np.arange(CC), np.arange(1, CR) * CC + CC - 1, (CR - 1) * CC + np.arange(CC - 1)[::-1], np.arange(1, CR - 1)[::-1] * CC, [0]]); e_ = up_(TT.ravel()[rim], UU.ravel()[rim] / (3.55 / 2)); q.v[2 * nn:, 1] += np.r_[e_, e_]; G = G.copy(); G[..., 1] += up_(TT, UU / (3.55 / 2)); te = TT - up_(TT, UU / (3.55 / 2)) / (up(1.44) - .13); W0 = wt(te.ravel(), UU.ravel()); q.w = np.concatenate([W0, W0, W0[rim], W0[rim]])      # each point hangs on the bone at its own height
    q.col = CRIM * .92 * (.55 + .70 * fbm(q.v, 1.8)[:, None]); q.col[nn:2 * nn] = C_('c9b98f') * (.55 + .5 * fbm(q.v[nn:2 * nn], 2.)[:, None]); tt, uu = TT.ravel(), UU.ravel() / (3.55 / 2); y_ = q.v[:nn, 1] / k; x_ = q.v[:nn, 0] / k
    gold = np.maximum(smooth(.88, .90, np.abs(uu)), smooth(.935, .95, tt)); cross_ = smooth(.155, .165, tt) * smooth(.845, .835, tt) * np.maximum(smooth(.058, .052, np.abs(uu)), smooth(.043, .037, np.abs(tt - .36)) * smooth(.284, .276, np.abs(uu))); q.col[:nn] = blend(q.col[:nn], GILT * .92, np.maximum(gold, cross_ * 1.)); lo = smooth(.40, .03, q.v[:, 1])[:, None]; q.col *= 1 - .35 * lo
    if rage: singe(q, np.concatenate([tt, tt, np.ones(len(q.v) - 2 * nn)]), .86, 3.)
    # pearls and bosses of gold sewn along its border and on the cross
    for u_, n_, r_ in ((-.94, 34, .0105), (.94, 34, .0105), (-.885, 60 if not rage else 44, .0042), (.885, 60 if not rage else 44, .0042), (-.062, 40, .0042), (.062, 40, .0042)):
        t_ = np.linspace(.04, .90 if abs(u_) > .5 else .80, n_); t_ = t_ if abs(u_) > .5 else t_[t_ > .17]; o, nr = h.on_sheet(G, t_, np.full(len(t_), (u_ + 1) / 2), .010); W1 = wt(t_, np.full(len(t_), u_ * 3.55 / 2)); big = r_ > .006; one = [_orb(o[i], r_ * k, 10 if big else 6, (1, 1, 1), stuff=(STONE if big and i % 3 == 0 else METAL), col=(C_('b3121c') if big and i % 3 == 0 else GILT * 1.05)) for i in range(len(t_))]; m_ = [len(z.v) for z in one]; pr = join(one); M.add(pr, w=np.repeat(W1, m_, 0))
    M.add(join([_orb(U(0, 1.375, .170), .050 * k, 26, (1.25, 1, .45), stuff=METAL, col=GILT), _orb(U(0, 1.375, .190), .026 * k, 12, (1.2, 1, .6), stuff=GLOW, col=C_('ff2f22'), glow=.7)]), 'chest', soft=0)
    # ---- the leaves of the register, a fan behind his head; six joints let it open and shut
    FC = U(0, 1.475, -.105)
    for i in range(6): a_ = -1.75 + 3.5 * (i + .5) / 6; sk.add('trang%d' % i, 'chest', FC + P(np.sin(a_) * .07, np.cos(a_) * .05, 0), FC + P(np.sin(a_) * .4, np.cos(a_) * .4, -.1), .05)
    pad(sk, M)
    for lay, (n_, L_, w_, zz, back) in enumerate(((17, .60, .165, -.035, .30), (16, .47, .150, -.005, .22), (13, .33, .130, .025, .16)) if not rage else ((13, .36, .150, -.005, .22), (10, .26, .130, .025, .16))):
        for i in range(n_):
            a_ = (-1.80 + 3.6 * i / (n_ - 1)) * (1 - .04 * lay) + g.normal() * .025; d = unit(A(np.sin(a_), np.cos(a_), -back)); side = unit(np.cross(d, (0, 0, 1))); side = -side if side @ A(np.cos(a_), -np.sin(a_), 0) < 0 else side; nrm = np.cross(side, d); R = np.stack([side, d, nrm], 1); LL = L_ * (1 - .16 * abs(a_) / 1.8) * g.uniform(.93, 1.06); q = leaf(w_ * k, LL * k, -.10 + g.normal() * .04, 100 * lay + i, burnt=.5 if not rage else 1.6)
            if rage: singe(q, np.clip(q.v[:, 1] / (LL * k), 0, 1), .74, float(i))
            q = q.map(R, FC + d * .085 * k + P(0, 0, zz)); M.add(q, 'trang%d' % int(np.clip((a_ + 1.75) / 3.5 * 6, 0, 5)), soft=0)
    a = np.linspace(-1.75, 1.75, 30); M.add(tube(np.stack([np.sin(a) * .125, np.cos(a) * .115, 0 * a + .030], 1) * k + FC, np.tile([.016 * k, .030 * k], (30, 1)), 8, ref=(0, 0, 1), stuff=METAL, col=GILT), 'chest', soft=0)
    BLADES, FIRES = [], []
    if rage:      # the wheel of knives, on twelve bones
        for i in range(12):
            a_ = -2.30 + 4.60 * i / 11; d = unit(A(np.sin(a_), np.cos(a_), -.24)); nm = 'dao%02d' % i; sk.add(nm, 'chest', FC + d * .20 * k, FC + d * .9 * k, .05); BLADES.append((nm, a_))
        pad(sk, M)
        for i, (nm, a_) in enumerate(BLADES):
            for da, L_, w_, r0, zz in ((0., (.80 if i % 2 else .66) * (1 - .10 * abs(a_) / 2.3), .024, .34, -.050), (.205, .36, .017, .36, -.028)):
                if da and i == 11: continue
                a2 = a_ + da; d = unit(A(np.sin(a2), np.cos(a2), -.24)); side = unit(np.cross(d, (0, 0, 1))); nrm = np.cross(side, d); M.add(knife(L_ * k, w_ * k, i * 2 + (da > 0)).map(np.stack([side, d, nrm], 1), FC + d * r0 * k + P(0, 0, zz)), nm, soft=0)
        a = np.linspace(-2.42, 2.42, 44); hoop = tube(np.stack([np.sin(a) * .300, np.cos(a) * .300, -.24 * .30 - .040 + 0 * a], 1) * k + FC, np.tile([.013 * k, .024 * k], (44, 1)), 8, ref=(0, 0, 1), stuff=METAL, col=C_('5a4a48')); sk.add('vong', 'chest', FC + P(0, 0, -.11), FC + P(0, .3, -.11), .05); pad(sk, M); M.add(hoop, 'vong', soft=0)
    # ---- the mitre: two tall horns of crimson and gold, split like a tongue
    sk.add('mu', 'head', H0 + A(0, .150, 0) * hk, H0 + A(0, .60, 0) * hk, .08)
    for S_, e_ in (('A', 1), ('B', -1)): rage and sk.add('mu' + S_, 'mu', H0 + A(e_ * .06, .19, 0) * hk, H0 + A(e_ * .30, .7, 0) * hk, .06)
    pad(sk, M); cap_ = Clay((-.13, .06, -.15), (.13, .26, .13), .004); cap_.ball((0, .135, -.012), (.0935, .108, .1080), .01); cap_.d = np.maximum(cap_.d, np.float32(.142 - cap_.grid()[1])); cp = cap_.part(1500, stuff=CLOTH, col=DARK * 1.5); h.onhead(cp)      # the cap under it: when the mitre falls he is not bare
    HM = .60; v, u = np.meshgrid(np.linspace(0, 1, 110), np.linspace(-1, 1, 101), indexing='ij'); th = 1.50 * (1 - np.clip((v - .30) / .70, 0, 1) ** 1.7 * .985); grow_ = 1 + .30 * np.sin(PI * np.clip(v * .85, 0, 1)); mi = []
    for f in (1, -1):
        an = u * th; Gm = np.stack([np.sin(an) * .104 * grow_, .150 + v * HM, f * (np.cos(an) * .110 * grow_ + .030 * v ** 1.5) - .008], -1); p = sheet(Gm, .010, (0, 0, f), stuff=CLOTH, col=CRIM); n = v.size; T, X_ = np.tile(v.ravel(), 2), np.tile(u.ravel(), 2); xx = np.tile(Gm[..., 0].ravel(), 2); gl = np.maximum.reduce([smooth(.86, .90, np.abs(X_)), smooth(.13, .11, T), smooth(.0130, .0115, np.abs(xx)) * (T < .93), smooth(.031, .028, np.abs(T - .50)) * smooth(.0605, .0585, np.abs(xx))]); y_ = p.v[:2 * n, 1]; ln_ = np.maximum(*(smooth(.0030, .0012, np.abs((xx * .9 + e_ * y_ * .62) % .036 - .018)) for e_ in (1, -1))) * smooth(.12, .15, T); p.col[:2 * n] = blend(blend(CRIM * .95 * (.65 + .65 * fbm(p.v[:2 * n], 9.)[:, None]), GILT * .7, ln_ * .55), GILT * (.62 + .6 * fbm(p.v[:2 * n] + 2., 7.)[:, None]), gl); p.col[:2 * n] = blend(p.col[:2 * n], C_('1c0c0a'), .7 * smooth(.30, .0, T + .25 * (fbm(p.v[:2 * n], 5.) - .5))); p.col[n:2 * n] = blend(p.col[n:2 * n], DARK, np.ones(n) * .7); orb_ = _orb((0, .150 + HM + .010, f * (.110 + .030) - .008), .017, 14, (1, 1.3, 1), stuff=METAL, col=GILT); st_ = f * (.110 * (1 + .30 * np.sin(PI * .425)) + .030 * .5 ** 1.5) - .008; half = join([p, orb_, _orb((0, .150 + .5 * HM, st_ + f * .006), .0125, 16, (1, 1.25, .6), stuff=STONE, col=C_('8a0f18'))] + [_orb((np.cos(b_) * .021, .150 + .5 * HM + np.sin(b_) * .024, st_ + f * .005), .0042, 8, (1, 1, 1), stuff=METAL, col=GILT) for b_ in np.arange(8) / 8 * TAU] + [_orb((np.sin(b_ * 1.5) * .104 * 1.13, .150 + .20 * HM, f * (np.cos(b_ * 1.5) * .110 * 1.13 + .003) - .008), .0060, 8, (1, 1, 1), stuff=METAL, col=GILT) for b_ in np.linspace(-.8, .8, 9)])
        if rage:      # torn apart: each half turns to its own side and bends outward like a horn
            singe(half, np.clip((half.v[:, 1] - .15) / HM, 0, 1), .80, f * 2.); half = half.map(rot((0, 1, 0), PI / 2)); y_ = np.clip((half.v[:, 1] - .15) / HM, 0, 1); half.v[:, 0] += f * (.17 * y_ ** 1.2 + .16 * y_ ** 3); half.v[:, 1] += .10 * y_ ** 2; half.n = unit(half.n - A(0, 1., 0) * (half.n[:, 0] * f * .45 * y_)[:, None]); h.onhead(half, 'mu' + ('A' if f > 0 else 'B'))
        else: mi.append(half)
    for i in range(9): b_ = (i / 8 * 2 - 1) * 1.35; mi.append(_orb((np.sin(b_) * .108, .183, np.cos(b_) * .114 - .008), .0085, 8, (1, 1, .8), stuff=GLOW if i % 2 == 0 else STONE, col=C_('ff2f22') if i % 2 == 0 else LEAF, glow=.7 if i % 2 == 0 else 0))
    if rage: sk.add('luaM', 'mu', H0 + A(0, .190, -.008) * hk, H0 + A(0, .5, 0) * hk, .05); pad(sk, M); M.add(tongues(3, 9, .48 * hk, .086 * hk).map(None, H0 + A(0, .170, -.008) * hk), 'luaM', soft=0); FIRES.append('luaM'); mi.append(lathe([(.106, .150), (.114, .155), (.115, .200), (.106, .206), (.085, .19), (0, .185)], 40, stuff=METAL, col=GILT).map(None, (0, 0, -.008)))
    h.onhead(join(mi), 'mu')
    for i, e_ in enumerate((1, -1)): r0 = H0 + A(e_ * .055, .165, -.115) * hk; ribbon(sk, M, 'dai%d_' % i, 'mu', [r0, r0 + P(e_ * .02, -.14, -.09), r0 + P(e_ * .03, -.32, -.14), r0 + P(e_ * .03, -.50, -.15)], .036 * k, .010, GILT * .85, 0, CLOTH, (1, 0, 0), 16, -.25, .01, seed=i)
    if rage:      # the wax that stopped the bell runs over his own shoulders; seven candles stand in it
        c = h.trunk.like(); c.d = ndimage.gaussian_filter(c.d, 1.2) - .050 * k; X, Y, Z = c.grid(); an = np.arctan2(X, Z); q_ = (an / TAU % 1) * 26; w_ = g.random(27); w_[-1] = w_[0]; i0 = np.floor(q_).astype(int); f_ = np.abs(q_ - i0 - .5) * 2; drip = np.maximum(0, 1 - f_ ** 2 * 1.5) * (.03 + .24 * w_[np.clip(i0, 0, 26)] ** 1.5); edge_ = up(1.300) - drip * k; r_ = np.hypot(X / .20, Z / .15) / k; hole = .085 * k - np.sqrt(X ** 2 + (Z - .0 * k) ** 2); c.d = c.d.astype(np.float32)
        side_ = (.088 + .030 * np.sin(Y / k * 23 + 1.3 * np.sign(X)) * .5) * k - np.abs(X)      # two caps on the shoulders: between them the crimson of his chest
        for q_ in ((edge_ - Y) * .8, side_ * .9, Y - up(1.485)): c.d = np.maximum(c.d, np.broadcast_to(np.float32(q_), c.d.shape))
        c.d = ndimage.gaussian_filter(c.d, 1.8)
        def runs(v):      # rills from the foot of the candles outwards, broken steps where one layer set over the other
            x_, z_ = np.abs(v[:, 0]) / k - .185, v[:, 2] / k; r_ = np.hypot(x_, z_) + .35 * np.maximum(up(1.44) - v[:, 1], 0) / k; a_ = np.arctan2(z_, x_) + 1.1 * (noise(v, 2.2 / k * 2) - .5); f_ = np.abs(np.sin(a_ * 6.5)) ** .6; st = (r_ * 13 + 1.6 * noise(v + 4., 3.)) % 1; return -(.013 * (f_ - .45) * smooth(.02, .09, r_) + .007 * (st - .4) + .010 * (noise(v, 14.) - .5)) * k
        rl = c.like(); c.bend(runs); p = lump(c.part(17000, stuff=SKIN, col=WAX)); dp = smooth(.010, -.012, -runs(p.v) / k); p.col = blend(C_('b39f7c') * (.55 + .55 * fbm(p.v * [2.2, .5, 2.2], 5.)[:, None]), C_('3c2016'), .85 * dp); p.col = blend(p.col, C_('6a1512'), .55 * smooth(.56, .72, fbm(p.v + 9., 4.)))
        gd = np.random.default_rng(21); dr_ = []
        for e_ in (1, -1):      # threads of it hang over the edge and end in a drop
            for a_ in np.linspace(.42, 1.25, 7): a_ = e_ * (a_ + gd.uniform(-.05, .05)); L_ = gd.uniform(.05, .22); y_ = np.linspace(1.42, 1.325 - L_, 16); q_ = np.stack([0 * y_ + np.sin(a_) * .5 * k, up(y_), 0 * y_ + np.cos(a_) * .5 * k], 1); path = h.trunk.hit(q_, -A(np.sin(a_), 0, np.cos(a_)), .030 * k, far=.5 * k); w_ = gd.uniform(.0065, .0105) * k; dr_.append(tube(path, w_ * np.interp(np.linspace(0, 1, 16), [0, .3, .85, .95, 1], [1.8, 1.1, .75, 1.5, .5]), 9, stuff=SKIN, col=C_('a8926c')))
        dr_ = join(dr_); dr_.col *= .55 + .6 * fbm(dr_.v, 5.)[:, None]; M.add(dr_, ['chest', 'claviL', 'claviR', 'spine_002'], eps=.05 * k, soft=10)
        for i, (x_, z_, h_, r_) in enumerate(((.120, .055, .035, .016), (.172, -.055, .060, .010), (.212, .030, .045, .015), (.245, .0, .030, .012), (-.118, .060, .050, .010), (-.170, -.050, .035, .016), (-.210, .035, .065, .010), (-.246, .0, .028, .013), (.150, -.02, .10, .009), (-.150, -.02, .085, .009))):      # the stumps of others, burnt down
            top = rl.hit(U(x_, 1.62, z_)[None], A(0, -1., 0)[None], 0., far=.8 * k)[0] - A(0, .010 * k, 0); wx, _ = taper(h_ * k, r_ * k, 40 + i); M.add(join([wx, tube([[0, h_ * .95 * k, 0], [.002 * k, (h_ + .010) * k, 0], [.007 * k, (h_ + .018) * k, .002 * k]], .0022 * k, 5, stuff=CLOTH, col=C_('140d0b'))]).map(rot((0, 0, 1), -np.sign(x_) * gd.uniform(.05, .35)), top), 'clavi' + ('L' if x_ > 0 else 'R'), soft=0)
        M.add(p, ['chest', 'claviL', 'claviR', 'spine_002'], eps=.05 * k, soft=20)
        for i, (x_, z_, h_, r_, tilt) in enumerate(((.150, .040, .085, .014, .16), (.190, -.005, .150, .017, .26), (.228, -.040, .080, .013, .38), (-.150, .040, .070, .014, .16), (-.188, .0, .125, .016, .26), (-.226, -.035, .095, .013, .38), (.120, -.090, .190, .016, .12))):
            top = c.hit(U(x_, 1.62, z_)[None], A(0, -1., 0)[None], 0., far=.8 * k)[0] - A(0, .012 * k, 0); Rt = rot((0, 0, 1), -np.sign(x_) * tilt); wx, fl = taper(h_ * k, r_ * k, i); at_ = 'clavi' + ('L' if x_ > 0 else 'R') if abs(x_) > .14 else 'chest'; tp = top + Rt @ A(0, h_ * .97 * k, 0); sk.add('lua%d' % i, at_, tp, tp + P(0, .05, 0), .02); pad(sk, M); M.add(wx.map(Rt, top), at_, soft=0); M.add(fl.map(None, tp), 'lua%d' % i, soft=0); FIRES.append('lua%d' % i)      # each flame on its own bone: fire burns upwards whatever he does
    # ---- strips of parchment with the names, a red seal at the end of each
    STR = [(.085, 1.40, .150, .92, 'chest'), (-.085, 1.40, .150, 1.02, 'chest'), (.150, 1.395, .110, .74, 'chest'), (-.150, 1.395, .110, .66, 'chest'), (.105, 1.045, .175, .62, 'hips'), (-.110, 1.045, .175, .70, 'hips'), (.205, 1.04, .060, .56, 'hips'), (-.205, 1.04, .060, .64, 'hips'), (.19, 1.04, -.12, .60, 'hips'), (-.19, 1.04, -.12, .52, 'hips')]
    for i, (x, y, z_, L_, bone) in enumerate(STR):
        o = U(x, y, z_); out = unit(A(x * .6, 0, z_)); f = lambda q: o + P(0, -L_ * q, 0) + out * (.03 + (.018 if rage and bone == 'chest' else 0.) + (.13 if bone == 'chest' else .20) * q) * k; ch, p = ribbon(sk, M, 'ten%d_' % i, bone, [f(q) for q in (0, .33, .66, 1.)], .034 * k, .010, LEAF * .62, 0, CLOTH, unit(np.cross((0, 1, 0), out)), 30, 0., .008 * k, .10, dict(stiff=.8, drag=.35, grav=1.0), 5, i); r_ = np.arange(len(p.v)); m_ = r_[:300] // 5 % 30; c_ = np.tile(np.arange(5), 60); p.col[:300] = blend(p.col[:300] * g.uniform(.85, 1.05), INK_ * 1.4, .75 * (m_ % 2 == 1) * (c_ > 0) * (c_ < 4) * (m_ > 1)); rage and singe(p, np.clip((o[1] - p.v[:, 1]) / (L_ * k), 0, 1), .80, float(i)); M.add(join([lathe([(0, .013), (.012, .013), (.015, .009), (.026, .010), (.034, .004), (.030, -.005), (0, -.006)], 24, stuff=SKIN, col=C_('b3121c'))]).map(frame(out) @ rot((1, 0, 0), PI / 2), f(1.) + out * .012 * k + P(0, .03, 0), k), ch[-1], soft=0)
    # ---- the register: open, chained to his wrist, its letters burning
    sk.add('sach', 'root', U(.5, .9, .3), None, .1); [sk.add('bia' + S_, 'sach', sk.at('sach'), sk.at('sach') + P(e_ * .1, 0, 0), .05) for S_, e_ in (('L', 1), ('R', -1))]; sk.add('lat', 'sach', sk.at('sach') + P(0, .012, 0), sk.at('sach') + P(-.1, .05, 0), .05); pad(sk, M); bk = []; W2, H2 = .175 * k, .27 * k
    for e_ in (1, -1):
        x = np.linspace(0, 1, 13); y = np.linspace(-.5, .5, 49); X_, Y_ = np.meshgrid(x, y); lift = .050 * k * np.sin(PI * np.clip(X_ * .95 + .05, 0, 1)) ** .8 + .020 * k * X_
        top = sheet(np.stack([e_ * X_ * W2, lift + .012 * k, Y_ * H2], -1), .006, (0, 1, 0), stuff=CLOTH, col=LEAF); n = X_.size; ln = (np.tile(np.repeat(np.arange(49) // 2 % 2, 13), 2) == 1) * (np.tile(X_.ravel(), 2) > .15) * (np.tile(X_.ravel(), 2) < .9); top.col[:2 * n] = blend(top.col[:2 * n], C_('8a1410'), ln * .9); top.col[:2 * n] = blend(top.col[:2 * n] * .55, C_('4a2c18'), smooth(.80, 1., np.tile(X_.ravel(), 2)) * .5); top.glow[:n] = ln[:n] * (.05 if not rage else .10); half = [top, box((e_ * W2 * .5, .004 * k, 0), (W2 * .98, .022 * k, H2 * .98), rot((0, 0, 1), e_ * .11), .003, stuff=CLOTH, col=LEAF * .8), box((e_ * W2 * .53, -.012 * k, 0), (W2 * 1.10, .012 * k, H2 * 1.08), rot((0, 0, 1), e_ * .11), .003, stuff=LEATHER, col=C_('3a0d12'))] + [_orb((e_ * W2 * 1.02, .000, z_ * H2 * .5), .016 * k, 14, (1, .7, 1), stuff=METAL, col=GILT) for z_ in (1, -1)] + [box((e_ * W2 * .53, -.0185 * k, 0), (W2 * .50, .003 * k, .020 * k), rot((0, 0, 1), e_ * .11), .001, stuff=METAL, col=GILT), box((e_ * W2 * .53, -.0185 * k, .02 * k), (.020 * k, .003 * k, H2 * .55), rot((0, 0, 1), e_ * .11), .001, stuff=METAL, col=GILT)] + [box((e_ * W2 * .5, (.006 + .006 * j) * k, 0), (W2 * .985, .0022 * k, H2 * 1.0), rot((0, 0, 1), e_ * .11), .0005, stuff=CLOTH, col=LEAF * (.62 + .1 * j)) for j in range(3)]
        if rage: half += [tongues(int(30 + e_ * j), 3, .085 * k * (1 + .3 * (j % 2)), .022 * k).map(None, P(e_ * (.150 - .02 * (j % 2)), .025, (-.10, -.035, .035, .10)[j])) for j in range(4)]
        M.add(join(half).map(None, sk.at('sach')), 'bia' + ('L' if e_ > 0 else 'R'), soft=0)
        if e_ < 0: pg = sheet(np.stack([-X_ * W2 * .96, lift + .017 * k, Y_ * H2 * .97], -1), .005, (0, 1, 0), stuff=CLOTH, col=LEAF * .55); pg.col[:2 * n] = blend(pg.col[:2 * n], C_('b3281a'), ln * .7); M.add(pg.map(None, sk.at('sach')), 'lat', soft=0)
    bk += [tube([[0, -.012 * k, -H2 * .54], [0, -.012 * k, H2 * .54]], .017 * k, 8, stuff=LEATHER, col=C_('3a0d12')), sheet(np.stack([np.stack([np.full(9, x), .055 * k - .06 * k * smooth(.45, 1, np.linspace(0, 1, 9)) * 1.1, np.linspace(-.1, .5, 9) * H2 * 1.45], -1) for x in np.linspace(.01, .03, 3) * k]), .004, (0, 1, 0), stuff=CLOTH, col=C_('c01a22'))]; M.add(join(bk).map(None, sk.at('sach')), 'sach', soft=0)
    # ---- the honest bell: bronze, taller than a child, white wax running from its mouth
    s_ = 2.05 * k; be = tolling(s_, rage); it = [be.map(None, (0, -.095 * k, 0)), tube([[0, -.11 * k, 0], [0, .085 * k, 0]], .0165 * k, 9, n=6, stuff=WOOD, col=C_('3b2115')), _orb((0, .105 * k, 0), .028 * k, 20, (1, 1, 1), stuff=METAL, col=GILT)] + [tube(np.stack([np.cos(e) * r_, 0 * e + y, np.sin(e) * r_], 1)[:-1], .006 * k, 6, closed=True, stuff=METAL, col=GILT) for y, r_ in ((-.095 * k - .080 * s_, .054 * s_), (-.095 * k - .135 * s_, .068 * s_))]
    mouth = -.095 * k - .178 * s_; None if rage else it.append(lathe([(0, mouth - .020 * k), (.055 * s_, mouth - .024 * k), (.084 * s_, mouth - .006 * k), (.086 * s_, mouth + .008 * k), (.080 * s_, mouth + .014 * k)], 40, stuff=SKIN, col=WAX))
    for i in range(13 if not rage else 0): b_ = i / 13 * TAU + g.normal() * .1; L_ = g.uniform(.03, .13) * k; r_ = .072 * s_; o = A(np.cos(b_) * r_, mouth - .008 * k, np.sin(b_) * r_); it.append(tube([o, o + A(0, -L_ * .6, 0), o + A(0, -L_, 0)], np.array([.013, .008, .011]) * k, 7, n=6, stuff=SKIN, col=WAX))
    for b_, L_ in ((.7, .10), (2.4, .07), (4.0, .12), (5.3, .08)) if not rage else (): t = np.linspace(0, 1, 7); y = mouth + .02 * k + t * L_ * s_; r_ = np.interp(y, [mouth, mouth + .045 * s_, mouth + .10 * s_, mouth + .16 * s_], np.array([.093, .068, .055, .046]) * s_); it.append(tube(np.stack([np.cos(b_) * r_, y, np.sin(b_) * r_], 1), np.linspace(.016, .005, 7) * k, 7, stuff=SKIN, col=WAX))
    h.held(join(it), 'R'); sk.shield('root', (0, -30, -1), (0, -30, 1), 30.10)      # the ground: what hangs lies on it when he has fallen
    for q in sk.springs:
        for n_, r_ in (('day', .05), ('cape', .08), ('ten', .07), ('dai', .06), ('tay', .05)):
            if q['root'].startswith(n_): q['r'] = r_
        if q['root'].startswith('cape'): q['stiff'] = 1.7; q['r'] = .12 if q['root'][4] in '04' else .08
        if q['root'].startswith('ten'): q['stiff'] = 1.2
        if q['root'].startswith('day'): q['kind'] = 'hair'
    return motion(h, k, sk, M, HANG, name, rage, BLADES, FIRES)


def pose_(x=0., y=0., z=0., hip=(0, -.02, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.03, .06, 0, 0), R=(.04, -.07, 0, 0), at=(-.36, 1.02, .24), u=(.05, 1, .12), lh=(.27, 1.08, .30), al=(-.15, .10, 1.), pa=(-.1, 1, 0), bk=(0, .0, 0), by=(.15, .35), fan=0., jaw=0., free=0., shut=0., lat=0., curl=.32, tip=0., sit=0.):
    """One pose in units of the body. at, u: the fist on the bell and where its handle points; lh, al, pa: the left wrist, its fingers and palm; bk: the book beyond the palm; by: how it is turned and tipped to him; fan: how far the leaves open; free: 1 when the book lies where bk says; shut: how far the book is closed; lat: the leaf that turns; curl: the fingers of the left hand; tip: the book leans to the side; sit: he sits on his heels."""
    return np.array([x, y, z, *hip, *hr, *head, *L, *R, *at, *u, *lh, *al, *pa, *bk, *by, fan, jaw, free, shut, lat, curl, tip, sit], float)


def motion(h, k, sk, M, HANG=(), name='trum_05', rage=False, BLADES=(), FIRES=()):
    m = Mover(h, .10); C = Clips(sk); d2, bw = h.d2, A(.766, .643, 0)

    now = dict(t=0., beats=[], secs=1., limp=0.)

    def wheel(p):
        """The knives behind him: they turn a little all the time; before a blow they draw back, with it they spring out. The horns of the mitre shiver with them."""
        if not rage: return p
        t, w_ = now['t'], TAU * now['t'] / now['secs'] * max(round(now['secs'] / 3.), 1); back = hit = 0.; B = now['beats']
        for i, b_ in enumerate(B): gap = b_ - (B[i - 1] if i else 0.); am = min(1., gap / .8); w0 = min(.5, gap * .7); back = max(back, am * pulse(t, b_ - w0, b_ - w0 * .5, b_ - w0 * .35, b_ + .02)); hit = max(hit, am * pulse(t, b_ - w0 * .35, b_ + .04, b_ + .10, b_ + min(.7, gap + .2)))
        for i, (b, a_) in enumerate(BLADES):
            r = A(np.sin(a_), np.cos(a_), 0); ph = np.sin(w_ - i * .9); p.R[b] = rot((np.cos(a_), -np.sin(a_), 0), -.20 * back + .26 * hit + .03 * ph) @ rot((0, 0, 1), .05 * np.sin(w_ + .4) + .10 * back * np.sign(a_)); p.move(b, *(r * (-.05 * back + .09 * hit + .012 * ph) * k))
        for S, e in (('A', 1), ('B', -1)): p.turn('mu' + S, 0, 0, -e * (.10 * hit - .08 * back + .015 * np.sin(w_ * 2)))
        return p

    def arms(p, v):
        m.grip(p, 'R', v[20:23], unit(v[23:26]), (0, 0, 1), elbow=(-.85, -.40, -.45)); m.hand(p, 'L', v[26:29], (.85, -.55, -.45), along=unit(v[29:32]), palm=unit(v[32:35]), curl=v[45]); G, o = p.glob('handL'); c = o + G @ (d2 * .105 - bw * .062) * k; f = np.clip(v[42], 0, 1); c = c * (1 - f) + 0 + v[35:38] * k * (f if f > 0 else 1.) if f > 0 else c + v[35:38] * k; p.t['sach'] = c - sk.off('sach'); p.R['sach'] = rot((0, 1, 0), v[38]) @ rot((1, 0, 0), v[39]) @ rot((0, 0, 1), v[46]); p.R['biaL'], p.R['biaR'] = rot((0, 0, 1), 1.38 * v[43]), rot((0, 0, 1), -1.38 * v[43]); p.R['lat'] = rot((0, 0, 1), -1.38 * v[43] * (1 - 2 * np.clip(v[44], 0, 1)) - 3.0 * v[44])
        for i in range(6): a_ = -1.75 + 3.5 * (i + .5) / 6; p.R['trang%d' % i] = rot((0, 0, 1), -a_ * .16 * v[40]) @ rot((np.cos(a_), -np.sin(a_), 0), .22 * v[40])
        if v[41]: p.turn('jaw', v[41])
        for S in p.hold: p.hold[S] *= float(smooth(1.0, .15, abs(p.hold[S])))      # where the handle lies along the palm its slant changes sign from one frame to the next (Mover.grip): there the fingers close evenly
        return wheel(p)

    def show(v):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', *v[12:16], .20); m.leg(p, 'R', *v[16:20], .28); arms(p, v); return upright(m.skirts(p), [*HANG, *FIRES])

    # where he goes while he does it: the bell is heavy, he throws himself after it
    WAY = {
        'attack1': Way().lunge(1.05, .42, -.10, a=.10).spin(1.10, 1.66, -1, x=.12, z=.30).lunge(1.74, .50, .12, back=0, wind=.11).home(2.75),
        'attack3': Way().at(.14, -.06, -.05, .10).spin(.16, .78, -1, x=-.10, z=.08).leap(.82, 1.03, .24, x=0, z=.52).lunge(1.60, .34, .16, back=.04, a=-.15, wind=.24).home(2.45),
        'attack4': Way().lunge(1.05, .44, -.18, a=.20, back=.22).spin(1.10, 1.70, 1, x=.20, z=.40).home(2.6),
        'attack2': Way().at(.60, -.22, -.10, .20).lunge(1.05, .22, -.12, .08, a=-.12, wind=.40, stay=.06).at(1.34, .16, .34, .12).at(1.62, -.12, .48, -.12).at(1.91, .10, .64, .0).home(3.0),
        'great3': Way().lunge(1.05, .28, -.12, a=.10, stay=.04).spin(1.09, 1.80, 1, x=.06, z=.14).lunge(1.90, .34, .18, a=-.14, wind=.16).at(2.22, -.24, .06, .34).at(2.50, -.16, -.02, .10).lunge(2.75, .12, -.10, a=.04, back=0, wind=.22).leap(3.22, 3.58, .26, x=0, z=.55, n=0).home(4.7),
        'great4': Way().at(.60, 0, -.18).leap(.72, 1.03, .20, z=.30).at(1.70, -.30, .12, .55).lunge(2.50, .30, -.34, a=.10, wind=.55).at(3.10, .10, .0, -.65).spin(3.14, 3.78, -1, x=.30, z=.0).lunge(3.95, .34, .30, back=.05, wind=.20).at(4.60, .0, .0, .30).leap(4.94, 5.38, .28, x=0, z=.50).home(6.6),
        'great5': Way().at(.80, -.34, .0, .35).at(1.41, -.22, .10, .22).at(2.13, .0, .20, .0).at(2.85, .22, .14, -.22).at(3.57, .36, .0, -.38).spin(3.90, 4.70, 1, x=.0, z=-.12).leap(5.16, 5.53, .32, z=.42).home(6.8),
        'great6': Way().at(.70, -.20, -.10, -.35).at(1.05, .0, .12, .0).lunge(1.80, .34, .10, wind=.34).at(2.20, .22, .0, .40).at(2.55, .0, .14, .0).lunge(3.30, .36, -.12, wind=.34).spin(3.35, 4.08, -1, x=0, z=.14).leap(4.44, 4.78, .28, z=.46).home(6.2),
        'great7': Way().at(.70, .10, .20, .15).lunge(1.05, -.20, 0, back=-.04, a=-.15, wind=.25).at(1.90, -.10, .26, .10).at(2.15, .06, -.22, -.18).at(3.0, .12, .34, .10).at(3.25, 0, -.24, -.20).spin(3.56, 4.22, 1, x=0, z=-.10).leap(4.40, 4.73, .30, z=.36).home(6.3),
        'great8': Way().lunge(1.05, .20, 0, a=.16).spin(1.13, 1.80, 1, x=-.24, z=.10).at(2.0, -.24, .26, -.14).spin(2.08, 2.75, -1, x=.24, z=.10).at(2.95, .24, .28, .14).spin(3.03, 3.70, 1, x=0, z=.0).at(3.90, 0, .30, 0),
    }

    def play_(name, secs, keys, marks=None):
        T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; bt = sorted(marks.values()) if marks else []; way = WAY.get(name)
        if name == 'great8': way.leap(4.48, 4.83, .30, z=.50).home(secs)
        def f(t): now.update(t=t * secs, beats=bt, secs=secs, limp=0.); return show(kf(t, T, K))
        C.bake(name, danced(m, f, secs, way), secs, False, marks=marks)
    N = pose_()

    def idle(t): now.update(t=t * 5., beats=[], secs=5.); b = wave(t); s_ = wave(t, 1, .2); return show(pose_(x=.02 * b, y=.04 * s_, z=.008 * s_, hip=(.008 * s_, -.02 - .004 * b, 0), head=(.06 - .02 * b, .12 + .12 * wave(t, 1, .35), .05 * s_), at=(-.36, 1.02 + .008 * b, .24), u=(.05 + .06 * wave(t, 2), 1, .12 + .05 * wave(t, 2, .2)), lh=(.27, 1.08 + .010 * b, .30), by=(.15 + .02 * s_, .35), fan=.12 * b))
    C.bake('idle', idle, 5.0)

    def goer(t, run): b = wave(t, 2, .05); a = np.cos(TAU * t); return pose_(at=(-.36, (1.02 if not run else 1.08) + .015 * b, .24 + .03 * a), u=(.05 + .10 * a, 1, .12 + .12 * b), lh=(.27, 1.08 + .012 * b, .30 if not run else .26), by=(.15, .35), fan=.1 * b if not run else -.6)
    def go(fast, **o):
        def f(t): now.update(t=t * 1.2, beats=[], secs=1.2); return upright(m.go(t, arms=lambda p, t, r: arms(p, goer(t, fast)), **o), [*HANG, *FIRES])
        return f
    wv, wn, wd = 1.4, 40, 26; C.bake('walk', go(0, stride=wv * wd / 30 / k, duty=wd / wn, lift=.060, lean=.03, bob=.012, sway=.022, heel=.38), wn / 30)      # he glides: the robe hardly tells of his steps
    rv, rn, rd = 4.6, 24, 9; C.bake('run', go(1, stride=rv * rd / 30 / k, duty=rd / rn, lift=.17, lean=.24, bob=.026, sway=.010, twist=.10, run=1., heel=.80), rn / 30); sk.meta['speed'] = dict(walk=wv, run=rv)
    WL, WR = (.06, .20, 0, 0), (.08, -.17, 0, .1)
    # ---- spell 1, Thap Tu Do: the book goes up, the bell draws a cross in the air, then a second one aslant
    up_ = dict(L=WL, R=WR, lh=(.34, 1.50, .26), al=(-.20, .55, .80), pa=(-.25, .75, -.60), by=(.25, 1.05), fan=1.)
    st = lambda x_, y_, z_, u, bend, tw, by=0.: pose_(bend, tw, -.10 * x_, (x_ * .08, -.08 - by, .02 + .05 * bend), (0, tw * .3, 0), (-bend * .5, -tw * .5, 0), at=(x_, y_, z_), u=u, **up_)
    play_('attack1', 2.75, [(0, N),
        (.36, pose_(.10, .15, .02, (0, -.07, -.01), (0, .05, 0), (.15, .15, 0), WL, WR, at=(-.30, 1.00, .26), u=(.1, 1, .1), lh=(.28, 1.16, .32), by=(.2, .5), fan=.3)),
        (.62, st(-.64, 1.32, .18, (.75, .65, .1), -.10, -.35)), (.70, st(-.66, 1.34, .16, (.78, .62, .1), -.10, -.38)), (.83, st(.10, 1.30, .52, (-.45, .85, .25), .06, .24)), (.94, st(-.24, 1.70, .34, (-.10, .90, .35), -.14, .05)), (1.05, st(-.20, .98, .66, (.05, .84, -.54), .30, .02, .08)), (1.15, st(-.20, .94, .65, (.05, .82, -.57), .32, .02, .09)),
        (1.34, st(-.66, 1.56, .18, (.70, .70, -.15), -.10, -.34)), (1.46, st(.04, .92, .56, (-.50, .80, .30), .22, .26, .06)), (1.57, st(.02, 1.58, .42, (-.40, .85, .25), -.10, .22)), (1.70, st(-.58, .86, .42, (.55, .80, .25), .26, -.26, .07)), (1.82, st(-.60, .84, .38, (.58, .78, .2), .27, -.30, .07)),
        (2.25, pose_(.10, -.08, 0, (0, -.06, .02), (0, 0, 0), (.05, .1, 0), (.045, .12, 0, 0), (.06, -.12, 0, .05), at=(-.42, .98, .28), u=(.15, 1, .15), lh=(.29, 1.20, .31), by=(.2, .6), fan=.4)), (2.75, N)], dict(strike=1.05, strike2=1.70))
    # ---- spell 2, Le Cau Hon: he lifts the bell to the height of his face and tolls it four times with his whole body
    tl = lambda e_, a_, dp: pose_(.02 + .10 * dp, -.06 + .20 * e_, .12 * e_, (.05 * e_, -.05 - .06 * dp, 0), (0, .10 * e_, 0), (.10 + .16 * dp, .18 * e_, .10 * e_), WL, WR, at=(-.46 + .10 * e_, 1.44 - .09 * dp, .42), u=(-a_, 1, .10), lh=(.42, 1.00 + .03 * dp, .16), by=(.30, .30), fan=.5 + .5 * dp)
    play_('attack2', 3.0, [(0, N), (.36, pose_(.16, .10, .02, (0, -.10, 0), (0, .05, 0), (.30, -.1, 0), WL, WR, at=(-.30, .90, .32), u=(.1, 1, .1), lh=(.33, 1.02, .24), by=(.15, .3), fan=-.3)),
        (.80, tl(-1., -.75, 0.)), (.92, tl(-1., -.85, 0.)), (1.05, tl(.9, .85, 1.)), (1.17, tl(1., .95, .2)), (1.34, tl(-.9, -.85, 1.)), (1.46, tl(-1., -.95, .2)), (1.62, tl(.9, .85, 1.)), (1.74, tl(1., .95, .2)), (1.91, tl(-.9, -.90, 1.2)), (2.06, tl(-.8, -.50, .7)), (2.45, pose_(.10, 0, 0, (0, -.06, 0), (0, 0, 0), (.2, 0, 0), (.045, .12, 0, 0), (.06, -.12, 0, .05), at=(-.36, 1.12, .30), u=(.10, 1, .12), lh=(.30, 1.06, .28), by=(.15, .33), fan=.3)), (3.0, N)], dict(strike=1.05, strike2=1.34, strike3=1.62, strike4=1.91))
    # ---- his roar: no mouth to roar with, so the leaves scream; arms wide, the fan bursts open
    ro = lambda y, f_: pose_(-.24, y, 0, (0, -.02, -.03), (0, 0, 0), (-.34, y * 1.5, .06), WL, WR, at=(-.66, 1.26, .16), u=(.35, 1, .1), lh=(.62, 1.30, .18), al=(.55, .35, .75), pa=(-.15, 1, -.1), by=(.5, .1), fan=f_, jaw=.05)
    play_('howl', 2.8, [(0, N), (.42, pose_(.34, 0, 0, (0, -.13, .02), (0, 0, 0), (.40, 0, 0), WL, WR, at=(-.24, 1.00, .34), u=(.1, 1, .1), lh=(.20, 1.06, .34), by=(.1, .4), fan=-1.)), (.90, ro(.08, 1.8)), (1.12, ro(-.06, 1.3)), (1.34, ro(.07, 1.9)), (1.56, ro(-.06, 1.3)), (1.78, ro(.04, 1.8)), (2.2, pose_(.12, 0, 0, (0, -.07, .02), (0, 0, 0), (.18, 0, 0), (.045, .12, 0, 0), (.06, -.12, 0, .05), at=(-.40, 1.02, .26), lh=(.32, 1.10, .28), fan=.4)), (2.8, N)])
    play_('hit', .6, [(0, N), (.14, pose_(-.15, .22, .06, (0, -.04, -.05), (-.04, .08, 0), (.18, -.25, .10), (.03, .06, 0, 0), (.05, -.14, 0, .2), at=(-.42, 1.08, .18), u=(.25, 1, .0), lh=(.33, 1.16, .24), by=(.25, .5), fan=.9)), (.6, N)])
    # ==== the six later spells (crowns.gd, crowns2.gd): the first blow falls at 1.05 s. His face stays up and the book beside it, so that he is seen from above
    mk = lambda q: {'strike' + (str(i + 1) if i else ''): t for i, t in enumerate(q)}; W1, W2 = (.07, .19, 0, 0), (.09, -.18, 0, .08); BO = dict(al=(.30, .35, .85), pa=(-.20, 1, -.15), by=(.45, .30))      # BO: the book carried out to his left
    UPB = lambda y=0., **q: pose_(**{**dict(x=-.20, y=-.14 + y, z=-.03, hip=(-.02, -.01, -.05), hr=(0, y * .3, 0), head=(-.12, .14 - y * .5, 0), L=W1, R=(.09, -.18, 0, 0), at=(-.32, 1.76, .24), u=(.18, .84, .50), lh=(.52, 1.18, .16), fan=1.3, **BO), **q})      # the bell at its highest
    MIDB = lambda y=0., **q: UPB(y + .10, **{**dict(x=.02, z=0., hip=(0, -.07, .01), head=(-.20, .05 - y * .5, 0), at=(-.26, 1.36, .54), u=(.10, .99, .05), fan=.6), **q})
    TOLL = lambda y=0., **q: pose_(**{**dict(x=.30, y=.08 + y, z=.02, hip=(.02, -.20, .08), hr=(.06, y * .3, 0), head=(-.46, -.05 - y * .5, 0), L=W1, R=(.09, -.20, 0, .35), at=(-.20 + .22 * y, .66, .58), u=(0, .96, -.28), lh=(.52, .98, .20), fan=-.4, **BO), **q})      # set down on the ground with all his weight
    SW = lambda e, a, d=0., **q: pose_(**{**dict(x=.02 + .10 * d, y=.32 * e, z=.13 * e, hip=(.05 * e, -.05 - .07 * d, .01), hr=(0, .12 * e, 0), head=(-.10 - .12 * d, -.18 * e, -.10 * e), L=W1, R=W2, at=(-.42 + .24 * e, 1.40 - .10 * d, .42), u=(-a, 1, .12), lh=(.55, 1.12 + .10 * d, .12 - .04 * e), fan=.4 + 1.0 * d, **BO), **q})      # tolled from side to side
    END = lambda **q: pose_(**{**dict(x=.10, hip=(0, -.07, .02), head=(-.05, .05, 0), L=(.045, .12, 0, 0), R=(.06, -.12, 0, .05), at=(-.38, 1.02, .28), u=(.10, 1, .12), lh=(.34, 1.08, .28), fan=.3), **q})
    # his ordinary blows: the bell as a hammer, and the bell as a flail
    play_('attack3', 2.45, [(0, N), (.28, SW(-.9, -.7)), (.52, SW(-1., -.9, .6)), (.80, UPB(-.10)), (.97, MIDB(-.04)), (1.05, TOLL(-.05)), (1.26, TOLL(-.05, x=.33, hip=(.02, -.22, .08))), (1.52, SW(.9, .85, .8)), (1.72, SW(1., .95, .2)), (2.02, END()), (2.45, N)], mk([1.05]))
    play_('attack4', 2.6, [(0, N), (.34, END(at=(-.46, 1.12, .22))), (.72, SW(-1.05, -.90)), (.88, SW(-1.1, -.98)), (1.05, SW(.9, .90, 1.)), (1.20, SW(1.05, .98, .4)), (1.50, SW(-.6, -.6, .5)), (1.72, SW(-1.05, -.95, 1.1)), (1.92, SW(-.6, -.4, .3)), (2.2, END()), (2.6, N)], mk([1.05]))
    # 3, choir: he leads a choir that has lost a verse: three times the bell goes over, the last time down
    play_('great3', 4.7, [(0, N), (.36, END(at=(-.44, 1.10, .26))), (.76, SW(-1., -.80)), (.90, SW(-1.05, -.90)), (1.05, SW(.9, .85, 1.)), (1.20, SW(1., .95, .3)), (1.52, SW(1.05, .90)), (1.74, SW(1.08, .95)), (1.90, SW(-.9, -.85, 1.)), (2.05, SW(-1., -.95, .3)), (2.36, SW(-1.05, -.85)), (2.59, SW(-1.08, -.92)), (2.75, SW(.9, .85, 1.1)), (2.91, SW(1., .90, .3)),
        (3.18, UPB(.10)), (3.42, UPB(.0)), (3.50, MIDB()), (3.60, TOLL()), (3.84, TOLL(x=.33, hip=(.02, -.22, .08))), (4.25, END()), (4.7, N)], mk([1.05, 1.90, 2.75, 3.60]))
    # 4, confess: where the bell is set down one must kneel; between two tolls he points on with it to the next place, or lays the book before one
    PT = lambda y, up_=0., **q: pose_(**{**dict(x=.02, y=y, hip=(.03 * y, -.05, 0), hr=(0, .2 * y, 0), head=(-.12, .3 * y, 0), L=W1, R=W2, at=(-.32 + .22 * y, 1.30 + up_, .50), u=(-.15 * y, .93, -.45), lh=(.54, 1.10, .14), fan=.7, **BO), **q})
    BUP = lambda **q: pose_(**{**dict(x=-.18, y=.26, z=.04, hip=(.02, -.01, -.05), head=(-.08, -.14, 0), L=W1, R=W2, at=(-.50, 1.04, .10), u=(.35, .90, .30), lh=(.52, 1.56, .10), al=(.10, .75, .65), pa=(-.10, .70, -.70), by=(.35, .75), fan=1.3), **q})      # the book held up
    BDN = lambda **q: pose_(**{**dict(x=.28, y=-.14, hip=(-.02, -.18, .08), hr=(.05, 0, 0), head=(-.44, .12, 0), L=(.08, .22, 0, 0), R=(.09, -.20, 0, .35), at=(-.54, 1.06, .02), u=(.35, .92, .20), lh=(.42, .82, .50), al=(.05, -.10, 1), pa=(-.10, 1, .1), by=(.20, .15), fan=-.4), **q})      # and laid down before one
    play_('great4', 6.6, [(0, N), (.40, PT(-.30)), (.74, UPB(-.10)), (.88, UPB(-.10, at=(-.32, 1.79, .22))), (.96, MIDB(-.08)), (1.05, TOLL(-.10)), (1.30, TOLL(-.10, x=.33, hip=(.02, -.22, .08))), (1.75, PT(.40)), (1.98, PT(.44, .04)),
        (2.22, BUP()), (2.36, BUP(lh=(.52, 1.59, .10))), (2.50, BDN()), (2.74, BDN(x=.31, hip=(-.02, -.20, .08))), (3.20, PT(-.45)), (3.42, PT(-.48, .04)), (3.66, UPB(-.25)), (3.80, UPB(-.22, at=(-.32, 1.79, .22))), (3.87, MIDB(.0)), (3.95, TOLL(.30)), (4.20, TOLL(.32, x=.33, hip=(.02, -.22, .08))), (4.66, PT(.0, .06)),
        (5.02, UPB(.0, lh=(.55, 1.46, .12), al=(.15, .7, .7), pa=(-.1, .75, -.6), by=(.35, .7))), (5.24, UPB(.0, at=(-.32, 1.80, .20), lh=(.55, 1.50, .12), al=(.15, .7, .7), pa=(-.1, .75, -.6), by=(.35, .7))), (5.31, MIDB(lh=(.50, 1.30, .30))), (5.40, TOLL(hip=(.0, -.25, .08), at=(-.22, .60, .58), lh=(.46, .82, .42))), (5.68, TOLL(x=.33, hip=(.0, -.27, .08), at=(-.22, .58, .58), lh=(.46, .80, .42))), (6.15, END()), (6.6, N)], mk([1.05, 2.50, 3.95, 5.40]))
    # 5, pages: he reads line after line, a leaf turns with every one and the bell marks it; then he shuts the book and every line burns
    BP = [1.05 + .36 * i for i in range(8)]; RD = lambda i, d=0., lat=0.: pose_(x=.04 + .10 * d, y=-.26 + .075 * i, z=.03 * np.cos(i * PI) * d, hip=(-.03 + .009 * i, -.05 - .05 * d, .01), head=(-.08 - .06 * d, .34 - .035 * i, .05 * d), L=W1, R=W2, at=(-.54 + .050 * i, 1.34 - .17 * d, .28 + .030 * i), u=(.30 - .10 * i * .6, .95, .30 - .55 * d), lh=(.50, 1.26 + .05 * d, .24), al=(.25, .45, .85), pa=(-.25, .95, -.35), by=(.42, .55), fan=.3 + .8 * d, lat=lat)
    st = [(0, N), (.42, RD(-.5)), (.86, RD(-.3))]
    for i, b_ in enumerate(BP): l_ = (lambda x: x if i % 2 == 0 else 1 - x); st += [(b_, RD(i, 1., l_(.55))), (b_ + .13, RD(i + .1, .35, l_(1.)))] + ([(b_ + .24, RD(i + .6, 0., l_(1.)))] if i < 7 else [])      # one leaf over, the next one back
    CLO = lambda **q: pose_(**{**dict(x=.30, y=.0, hip=(0, -.24, .08), hr=(.06, 0, 0), head=(-.48, 0, 0), L=W1, R=(.09, -.20, 0, .40), at=(-.22, .70, .56), u=(0, .95, -.30), lh=(.38, .86, .42), al=(.05, .10, 1.), pa=(-.30, 1, 0), by=(.25, .15), fan=-.6, shut=1.), **q})
    play_('great5', 6.8, st + [(4.25, PT(.2, .05)), (4.85, UPB(.0, lh=(.54, 1.48, .14), al=(.15, .6, .8), pa=(-.1, .85, -.5), by=(.35, .60))), (5.28, UPB(.0, x=-.24, at=(-.32, 1.80, .20), lh=(.54, 1.55, .12), al=(.15, .6, .8), pa=(-.1, .85, -.5), by=(.35, .60), fan=1.8)), (5.42, MIDB(lh=(.46, 1.34, .32), shut=.35)), (5.55, CLO()), (5.86, CLO(x=.33, hip=(0, -.26, .08))), (6.32, END(shut=.25)), (6.8, N)], mk(BP + [5.55]))
    # 6, wax: he pours a ring round one with the mouth of the bell, then he stops it; the other way round the second time
    PR = lambda a, **q: pose_(**{**dict(x=.08, y=.55 * a, z=.05 * a, hip=(.04 * a, -.12, .02), hr=(0, .18 * a, 0), head=(-.24, -.35 * a, 0), L=(.09, .18, 0, 0), R=(.11, -.17, 0, .1), at=(-.34 + .28 * a, 1.08, .26 + .28 * np.cos(a * .9)), u=(-.75 * np.sin(.9 * a - .35), .80, -.75 * np.cos(.9 * a - .35)), lh=(.55, 1.06, .12), fan=.5, **BO), **q})
    st = [(0, N), (.38, PR(-.7)), (.82, PR(-1.15, x=-.02))]
    for i, b_ in enumerate((1.05, 2.55, 4.05)):
        e = 1 if i != 1 else -1; st += [(b_, PR(.15 * e)), (b_ + .20, PR(.85 * e)), (b_ + .42, UPB(.12 * e)), (b_ + .56, UPB(.10 * e, at=(-.32, 1.79, .22))), (b_ + .65, MIDB(.05 * e)), (b_ + .75, TOLL(.12 * e, hip=(.02, -.20 - .025 * i, .08), at=(-.20 + .03 * e, .66 - .025 * i, .58))), (b_ + .95, TOLL(.12 * e, x=.33, hip=(.02, -.22 - .025 * i, .08), at=(-.20 + .03 * e, .65 - .025 * i, .58)))]
        if i < 2: st += [(b_ + 1.26, PR(-.95 * (-1 if i == 0 else 1), x=-.02))]
    play_('great6', 6.2, st + [(5.62, END()), (6.2, N)], mk([1.05, 1.80, 2.55, 3.30, 4.05, 4.80]))
    # 7, tithe: the book hangs in the air beside him, the free hand asks and takes, three times and each time more; then he calls the cross down
    FL = lambda i=0: dict(free=1., bk=(.62, 1.40 + .03 * i, -.04), by=(.45, .55)); ASK = lambda i, **q: pose_(**{**dict(x=.14, y=-.30, hip=(0, -.09, .04), hr=(0, -.05, 0), head=(-.24, .22, 0), L=(.07, .22, 0, 0), R=W2, at=(-.50, 1.10, .10), u=(.25, .95, .1), lh=(.30, 1.10, .52), al=(.0, -.05, 1), pa=(-.1, 1, .05), curl=.10, fan=.2, **FL(i)), **q})
    TAK = lambda i, **q: pose_(**{**dict(x=-.10 - .05 * i, y=.22, z=.02, hip=(.01, -.02 + .01 * i, -.04), hr=(0, .06, 0), head=(-.14 - .04 * i, -.16, 0), L=W1, R=W2, at=(-.54, 1.16 + .10 * i, .08), u=(.35, .92, .1), lh=(.34, 1.30 + .07 * i, .24), al=(-.35, .85, .35), pa=(-.3, -.1, -.95), curl=1.15, fan=.8 + .4 * i, **FL(i)), **q})
    st = [(0, N), (.30, ASK(0, free=.6, lh=(.32, 1.14, .42))), (.66, ASK(0)), (.86, ASK(0, x=.17, lh=(.30, 1.12, .55)))]
    for i, b_ in enumerate((1.05, 2.15, 3.25)): st += [(b_, TAK(i)), (b_ + .20, TAK(i + .3))] + ([(b_ + .62, ASK(i + 1)), (b_ + .88, ASK(i + 1, x=.18, lh=(.30, 1.13, .55)))] if i < 2 else [])
    HV = dict(lh=(.44, 1.72, .16), al=(.10, .95, .25), pa=(-.2, .25, 1), curl=.12); KD = lambda **q: pose_(**{**dict(x=.24, hip=(.01, -.42, .02), hr=(.05, 0, 0), head=(-.42, 0, 0), L=(.05, .28, 0, 0), R=(.05, -.36, 0, 1.20), at=(-.26, .56, .52), u=(0, .97, -.22), lh=(.42, .62, .42), al=(.10, -.35, .95), pa=(-.1, -1, -.2), curl=.15, fan=-.6, free=1., bk=(.66, 1.02, .0), by=(.45, .45)), **q})
    play_('great7', 6.3, st + [(4.05, UPB(.0, fan=1.6, **FL(3), **HV)), (4.46, UPB(.0, x=-.25, at=(-.32, 1.80, .20), fan=2.0, **FL(3.5), **{**HV, 'lh': (.44, 1.78, .14)})), (4.60, MIDB(lh=(.44, 1.30, .40), al=(.1, .3, .9), pa=(-.2, -.7, .7), curl=.15, free=1., bk=(.64, 1.25, -.02), by=(.45, .5))), (4.75, KD()), (5.06, KD(x=.28, hip=(.01, -.435, .02), bk=(.66, 1.00, .0))), (5.75, END(hip=(0, -.12, .02), R=(.06, -.20, .01, .25), free=.4, bk=(.45, 1.12, .28))), (6.3, N)], mk([1.05, 2.15, 3.25, 4.75]))
    # 8, doom: he himself is the cross: with every stroke his arms turn on by a step, at last he brings it down
    CR = lambda f, y=0., **q: pose_(**{**dict(x=-.04, y=y, z=-.16 * f, hip=(-.05 * f, -.05, 0), hr=(0, y * .3, 0), head=(-.16, -y * .4, .10 * f), L=(.12, .08, 0, 0), R=(.14, -.10, 0, 0), at=(-.17 - .50 * np.cos(f), 1.38 - .50 * np.sin(-f), .16), u=(.55 * np.sin(f) + .10, 1, .10), lh=(.17 + .46 * np.cos(f), 1.34 - .46 * np.sin(f), .16), al=(np.cos(f), -np.sin(f) * .8, .35), pa=(-.10, 1, -.05), by=(.50, .20), tip=.30 * f, fan=1.0), **q})
    F8 = [0., .50, -.45, .62]; st = [(0, N), (.40, END(at=(-.30, 1.08, .36), lh=(.28, 1.10, .34))), (.86, CR(-.35, -.10, x=.06, hip=(0, -.10, .01), fan=.0))]
    for i, b_ in enumerate((1.05, 2.00, 2.95, 3.90)): f_ = F8[i]; nx = F8[i + 1] if i < 3 else 0.; st += [(b_, CR(f_, .10 * (-1) ** i, x=-.12, hip=(-.05 * f_, -.02, -.02), fan=1.6)), (b_ + .20, CR(f_ * 1.08, .12 * (-1) ** i, x=-.13, hip=(-.05 * f_, -.02, -.02), fan=1.4))] + ([(b_ + .72, CR(f_ * 1.0 - .22 * np.sign(nx - f_), .02, x=.04, hip=(0, -.09, .01), fan=.3))] if i < 3 else [])
    play_('great8', 6.2, st + [(4.36, UPB(.0, fan=1.6, lh=(.55, 1.50, .12), al=(.15, .6, .8), pa=(-.1, .85, -.5), by=(.35, .60))), (4.62, UPB(.0, x=-.25, at=(-.32, 1.80, .20), fan=2.0, lh=(.55, 1.54, .10), al=(.15, .6, .8), pa=(-.1, .85, -.5), by=(.35, .60))), (4.74, MIDB(lh=(.50, 1.24, .30))), (4.85, TOLL(hip=(0, -.27, .08), at=(-.22, .58, .58), lh=(.50, .84, .36))), (5.14, TOLL(x=.33, hip=(0, -.29, .08), at=(-.22, .56, .58), lh=(.50, .82, .36))), (5.70, END()), (6.2, N)], mk([1.05, 2.00, 2.95, 3.90, 4.85]))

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
    pad(sk, M); OWN = {}
    for q in M.parts:      # which points hang on which bone, for things that fall
        w = q.w.argmax(1)
        for i in np.unique(w): OWN.setdefault(sk.names[i], []).append((q.v[w == i] - sk.pos[i])[::3 if (w == i).sum() > 60 else 1])
    OWN = {n: np.concatenate(v) for n, v in OWN.items()}
    def chain_(n):
        i = sk.parent[sk.i(n)]; out = []
        while i >= 0: out.append(sk.names[i]); i = sk.parent[i]
        return out
    under = lambda b: [n for n in OWN if (n == b or b in chain_(n)) and not n.startswith(('dai', 'lua'))]
    lowest = lambda p, b: min((lambda G1, o: ((OWN[n] @ G1.T)[:, 1] + o[1]).min())(*p.glob(n)) for n in under(b))
    def put(p, b, G1, o): p.face(b, G1); Gr, r0 = p.up(b); p.t[b] = Gr.T @ (o - r0) - sk.off(b)
    free_ = {}
    def drop(p, b, t, t0, T, to, G1, hop=.0):
        """A part comes loose at t0: it falls as heavy things fall (paper: slower), turns to G1 within T and lies where it meets the ground."""
        if t < t0 or b not in free_: return
        G0, o0 = free_[b]; x = np.clip((t - t0) / T, 0, 1); s_ = t - t0; to = A(*to) * k; cur = p.glob(b); G = slerp(G0, G1, x ** 1.4); fall = 6.5 if not b.startswith('trang') else 3.6; o = A(o0[0] + (to[0] - o0[0]) * x, max(o0[1] + hop * s_ - fall * s_ * s_, -3.), o0[2] + (to[2] - o0[2]) * x); c = smooth(0, .10, s_); G, o = slerp(cur[0], G, c), cur[1] * (1 - c) + o * c; put(p, b, G, o); lo = lowest(p, b)
        if lo < 0.: put(p, b, G, o - A(0, lo, 0))
    HL = {}; TIP = {q['end']: q['tip'] for q in sk.springs}
    for b in HANG:
        base = b.rstrip('0123456789'); v_ = np.concatenate([OWN[n] + sk.at(n) for n in OWN if n.startswith(base) and n[len(base):].isdigit()]); HL[b] = (max(sk.at(b)[1] - v_[:, 1].min(), .05), min(np.ptp(v_[:, 0]), np.ptp(v_[:, 2])) / 2)
    def lay(p, back=0.):
        """What hangs lies down when there is no room left under it, and the cloth spreads on the floor."""
        for b, (L_, r_) in HL.items():
            o = p.glob(b)[1]; room = (o[1] - r_ * .8 - .02) / L_
            if room < 1: an = np.arccos(np.clip(room, -.05, 1)); d = o - p.glob('hips')[1]; d = A(d[0], 0, d[2]) if np.hypot(d[0], d[2]) > .05 else A(0, 0, 1); p.face(b, rot(unit(np.cross(A(0, -1, 0), d)), an) @ p.glob(b)[0])
        for i in range(6):
            q_ = (i + .5) / 6 * TAU; d = A(np.sin(q_), 0, np.cos(q_))
            for b, L_ in (('sk%da' % i, None), ('sk%db' % i, max(sk.at('sk%db' % i)[1] - .03, .12))):
                G1, o = p.glob(b); e_ = G1 @ (sk.off('sk%db' % i) if L_ is None else A(0, -L_, 0)); L_ = np.linalg.norm(e_); r_ = (.12 if b[-1] == 'a' else .11) + .10 * (abs(d[2]) > .5)
                if o[1] + e_[1] < r_: h1 = np.arcsin(np.clip((r_ - o[1]) / L_, -1, .8)); hz = unit(A(e_[0], 0, e_[2]) + .25 * L_ * d); p.face(b, align(unit(e_), hz * np.cos(h1) + A(0, np.sin(h1), 0)) @ G1)
        for n_ in sk.names:      # cope, strips and ribbons lie on from where they meet the floor
            if n_.startswith(('cape', 'ten', 'dai')):
                kids = [j for j, pa in enumerate(sk.parent) if pa == sk.i(n_)]; e0 = sk.pos[kids[0]] - sk.at(n_) if kids else A(*TIP[n_]); G1, o = p.glob(n_); e_ = G1 @ e0; L_ = np.linalg.norm(e_)
                if o[1] + e_[1] < .14: h1 = np.arcsin(np.clip((.14 - o[1]) / L_, -1, .8)); d = o - p.glob('hips')[1]; hz = unit(A(e_[0], 0, e_[2]) + .5 * L_ * unit(A(d[0], 0, d[2]))); p.face(n_, align(unit(e_), hz * np.cos(h1) + A(0, np.sin(h1), 0)) @ G1)
                if n_.startswith('cape') and o[1] < 1.0:      # flat across, too: a cloth that lies does not stand on its edge
                    G1 = p.glob(n_)[0]; f_ = unit(G1 @ e0); r0 = sk.at(n_) * [1, 0, 1]; w_ = G1 @ unit(np.cross((0, 1, 0), r0)); lv = np.cross((0, 1, 0), f_); lv = unit(lv * (1 if lv @ w_ > 0 else -1)); w_ = unit(w_ - f_ * (w_ @ f_)); an = np.arctan2(np.cross(w_, lv) @ f_, w_ @ lv); p.face(n_, rot(f_, an * float(smooth(1.0, .6, o[1]))) @ G1)
        return p

    STR_ = pose_(-.18, .18, .06, (0, -.05, -.06), (-.04, .08, 0), (-.05, -.2, .08), (.03, .06, 0, 0), (.05, -.16, .02, .25), at=(-.46, 1.10, .20), u=(.3, 1, 0), lh=(.42, 1.18, .24), by=(.3, .6), fan=1.4)
    MID = pose_(.12, -.06, -.03, (0, -.18, -.02), (0, 0, 0), (-.05, .1, .08), (.05, .20, .01, 0), (.05, -.28, .02, .55), at=(-.34, .92, .38), u=(.1, 1, .1), lh=(.40, .96, .30), by=(.3, .3), fan=.2)
    KN = pose_(.28, 0, 0, (.0, -.440, .02), (.05, 0, 0), (.10, .05, .02), (.05, .28, 0, 0), (.05, -.36, 0, 1.20), at=(-.30, .60, .52), u=(.05, .98, -.1), lh=(.38, .80, .36), by=(.3, .2), fan=-.8)
    # phase: he sinks over his bell until the leaves close round him like a shell; at 1.3 s it bursts and he stands up with everything thrown wide
    LOWP = KN.copy(); LOWP[0] += .12; LOWP[9] += .22; LOWP[40] = -1.3
    WIDE = lambda d_=0., **q: pose_(**{**dict(x=-.28 + d_, y=.04, hip=(0, -.01, .0), head=(-.32, .0, 0), L=(.10, .10, 0, 0), R=(.12, -.12, 0, 0), at=(-.58, 1.62, .14), u=(.45, .88, .10), lh=(.56, 1.52, .10), al=(.50, .70, .50), pa=(-.25, .90, -.30), by=(.55, .40), fan=2.0), **q})
    PK = [(0, N), (.18, STR_), (.45, MID), (.86, KN), (1.02, LOWP), (1.14, KN), (1.26, LOWP), (1.42, TOLL(x=.02, hip=(0, -.24, .02), R=(.09, -.28, 0, .7), at=(-.42, 1.00, .42), lh=(.50, 1.05, .28), fan=.6)), (1.62, WIDE()), (1.84, WIDE(.03, y=-.05, fan=1.6)), (2.06, WIDE(.07, y=.0, at=(-.56, 1.50, .18), lh=(.54, 1.40, .14), fan=1.4)), (2.4, N)]
    TP, KP = [q / 2.4 for q, _ in PK], [v for _, v in PK]
    def phase(t): now.update(t=t * 2.4, beats=[1.45], secs=2.4, limp=0.); return lay(show(kf(t, TP, KP)))
    C.bake('phase', danced(m, phase, 2.4), 2.4, False)

    # die: one knee, both knees; the book and the bell leave his hands, one hand goes to the seal on his mouth and finds it does not open; then he bows down to the ground as he made others bow. The leaves fall from him one after the other, the mitre last
    KB = pose_(.05, .04, .0, (0, -.462, -.02), (.03, 0, 0), (-.16, .06, .04), (.05, -.30, 0, 1.22), (.05, -.32, 0, 1.22), at=(-.40, .78, .36), u=(.1, 1, .1), lh=(.36, .84, .36), by=(.3, .2), fan=.2)
    SL = KB.copy(); SL[0] += .10; SL[4] -= .03; SL[5] -= .04; SL[9] += .22
    BW = pose_(1.02, .0, .02, (0, -.585, -.20), (.16, 0, 0), (.34, .05, .03), (.05, -.32, 0, 1.22), (.05, -.34, 0, 1.22), at=(-.40, .78, .36), u=(.1, 1, .1), lh=(.36, .84, .36), fan=0., sit=.0); BW2 = BW.copy(); BW2[0] += .07; BW2[9] += .14; BW2[4] -= .015
    DS = 4.4; DK = [(0, N), (.20, STR_), (.56, MID), (.92, pose_(.16, .03, .02, (0, -.40, .0), (.04, 0, 0), (-.05, .05, .03), (.05, .06, .05, .3), (.05, -.34, 0, 1.15), at=(-.38, .80, .38), u=(.1, 1, .1), lh=(.38, .86, .34), by=(.3, .2), fan=.3)), (1.14, KB), (1.32, SL), (1.75, KB), (2.15, SL), (2.80, BW), (3.02, BW2), (3.20, BW), (3.5, BW2), (DS, BW2)]
    TD, KD_ = [q / DS for q, _ in DK], [v for _, v in DK]; RELB, RELR, MOUTH, DOWN = 1.10, 1.22, 1.62, 2.30
    flat = lambda yaw=0., up_=0.: rot((0, 1, 0), yaw) @ rot((1, 0, 0), -PI / 2 + up_)
    FALL = [('sach', RELB, .55, (.62, 0, .30), eul(0, .55, 0)), ('itemR', RELR, .60, (-.66, 0, .26), None), ('mu', 2.62, .55, (.30, 0, 1.12), rot((0, 1, 0), .7) @ rot((1, 0, 0), 1.42))]
    FALL += [('trang%d' % i, (1.90, 1.55, 2.25, 2.10, 1.72, 2.02)[i], .85, (np.sin(-1.75 + 3.5 * (i + .5) / 6) * .24, 0, -.52 - .10 * np.cos(-1.75 + 3.5 * (i + .5) / 6)), flat(.10 * (-1) ** i)) for i in range(6)]
    FALL += [(b, 1.50 + .95 * ((i * 5) % 12) / 11, .60, (np.sin(a_) * .62, 0, -.42 - .50 * np.cos(a_)), flat(.12 * (-1) ** i)) for i, (b, a_) in enumerate(BLADES)]
    if rage: FALL.append(('vong', 2.36, .70, (.10, 0, -.62), flat(.3)))
    def fallen(t, loose=True):
        now.update(t=t, beats=[], secs=DS, limp=0.); v = kf(t / DS, TD, KD_); p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', *v[12:16], .20); m.leg(p, 'R', *v[16:20], .28); arms(p, v); m.skirts(p)
        Gh, oh = p.glob('head')
        for S, e, r_ in (('L', 1, RELB), ('R', -1, RELR)):
            q0, q1 = smooth(r_ - .02, r_ + .34, t), smooth(DOWN, DOWN + .45, t)
            if q0 <= 0: continue
            if S == 'R': mo = (oh + Gh @ A(-.030, .012, .170) * h.hk) / k; o1 = m.hand(twin(p), S, mo, (-.95, -.25, .1), along=unit(A(.70, .70, .05)), palm=unit(A(.25, 0, -1)), curl=.55)      # to the seal: it does not come off
            else: o1 = m.hand(twin(p), S, (.21, .56, .34), (.95, -.1, -.3), along=(-.05, -.30, 1), palm=(-.1, -1, -.2), curl=.30)      # the other one on his thigh
            gd = A(e * .25, .115, .54); o2 = m.hand(twin(p), S, gd, (e * .9, .55, -.2), along=(-e * .15, -.18, 1), palm=(0, -1, -.05), curl=.12) if q1 > 0 else o1
            tgt = mixp(o1, o2, q1) if 0 < q1 < 1 else (o2 if q1 >= 1 else o1); p = mixp(p, tgt, q0)
        if loose:
            for b, t0, T, to, G1 in FALL:
                if b not in free_: continue
                if G1 is None: u0 = free_[b][0]; G1 = align(u0 @ A(0, 0, 1), unit(A(-.35, -.30, -.9))) @ u0
                drop(p, b, t, t0, T, to, G1)
        return p
    for b, t0, *_ in FALL: free_[b] = fallen(t0, False).glob(b)
    C.bake('die', lambda t: lay(upright(fallen(t * DS), [*HANG, *FIRES])), DS, False)
    lights = [dict(bone='sach', off=[0, .12 * k, 0], col='ff4a28', range=3.4, power=.9 if not rage else .7)] + ([dict(bone='mu', off=[0, .42 * h.hk, .10 * k], col='ff7a20', range=4.2, power=.9)] if rage else [])
    return finish(name, sk, M, C, ('a01620', '3c0a12', 'd3a24a', 'e2d3ac', 'ff4422', 'b98a44'), sk.meta['speed'], 4.0, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, bias=2.5, near=13., vet=['itemR'], feet=['footL', 'footR', 'toeL', 'toeR']))
