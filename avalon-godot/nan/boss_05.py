"""Boss 5, the Crimson Abbot: he hated the one honest bell of his abbey and stopped it with wax. He reads the names of the children aloud, and every name becomes a knife.
Behind his head stand the leaves torn from the register, strips with names hang from him, in one hand the book, in the other the bell; his own mouth is sealed."""
from bosses import *
from beasts import _orb
from human import Human
from moves import Mover, kf, wave, pulse
from npc import face

CRIM, DARK, GILT, LEAF, WAX, INK_ = hexc('a01620'), hexc('3c0a12'), hexc('d3a24a'), hexc('e2d3ac'), hexc('e9dfc4'), hexc('3a2018')
def blend(a, b, k): k = np.asarray(k)[..., None]; return np.asarray(a) * (1 - k) + np.asarray(b) * k


def leaf(w, L, curl=.0, seed=0, rows=20, cols=7, burnt=.5):
    """A written page that stands on (0,0,0) and looks ahead: lines of ink, a burnt upper edge."""
    g = np.random.default_rng(seed); y = np.linspace(0, 1, rows); x = np.linspace(-1, 1, cols); X, Y = np.meshgrid(x, y); top = 1 - burnt * .16 * np.interp(x, np.linspace(-1, 1, 6), g.random(6)); G = np.stack([X * w * .5 * (.80 + .20 * Y), Y * top[None] * L, curl * L * Y ** 2 + .10 * w * X ** 2 * (1 - .5 * Y)], -1); p = sheet(G, .012, (0, 0, 1), stuff=CLOTH, col=LEAF); n = rows * cols; T = np.tile(Y.ravel(), 2); Q = np.tile(X.ravel(), 2); c = blend(np.tile(LEAF * g.uniform(.86, 1.06), (2 * n, 1)), INK_ * 1.4, .72 * (np.tile(np.repeat(np.arange(rows) % 2, cols), 2) == 1) * (np.abs(Q) < .75) * (T > .10) * (T < .84)); c = blend(c, C_('3a150c'), smooth(.86, 1., T) * burnt * 1.6 * .9); p.col[:2 * n] = np.clip(c, 0, 1); return p


C_ = hexc


@boss
def trum_05():
    h = Human(3.40, wide=.90, limb=.86, headk=1.16, leg=1.06, arm=1.10, seed=55); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; P = lambda x, y, z: A(x, y, z) * k; U = lambda x, y, z: A(x * k, up(y), z * k); H0, hk = J['head'], h.hk; g = np.random.default_rng(5)
    # ---- the face: grey, starved, the mouth closed with a seal of red wax
    SK = 'b7a698'; face(h, dict(jaw=.92, chin=1.15, brow=1.15, nose=1.30, nosew=.86, nosel=1.15, bridge=.7, cheek=1.12, thin=.9, age=.95, eye=1.05, open=.95, iris='ff3a22', haircol='8a8078', browcol='6a605a', browthick=.9, browtilt=.006, lips='7c5a55', mouthw=1.05, long=1.10), SK, hollow=.8)
    for e in (1, -1): h.onhead(_orb((e * .0325, .1085, .0800), .0105, 10, (1.25, .85, .7), stuff=GLOW, col=C_('ff4a2a'), glow=1.))
    seal = [lathe([(0, .012), (.020, .012), (.024, .008), (.034, .007), (.037, .002), (.034, -.004)], 15, stuff=SKIN, col=C_('b3121c')), box((0, .014, 0), (.007, .005, .034), None, .001, stuff=SKIN, col=C_('7a0a12')), box((0, .014, -.004), (.024, .005, .007), None, .001, stuff=SKIN, col=C_('7a0a12'))] + [tube(curve([(x, .004, .024), (x * 1.1, .003, .050), (x * 1.15, -.004, .050 + L_)], 7), [.0075, .0055, .0065], 6, stuff=SKIN, col=C_('b3121c')) for x, L_ in ((-.014, .040), (.006, .062), (.020, .026))]; h.onhead(join(seal).map(rot((1, 0, 0), PI / 2), (0, .030, .112)))
    # ---- alb and cassock, down to the ground
    h.trousers(col='2a0b10', low=.12, amp=.4); h.boots(.30, '2a1512', straps=1, buckle=GILT, grow=.006 * k)
    sh = h.shirt(.012 * k, .90, .010, .93, col='ffffff', amp=.8, tris=7000, open_neck=1.49); p = M.parts[-1]; p.col = CRIM * (.62 + .6 * fbm(p.v, 2.6)[:, None]); p.w = sk.weigh(p, ['hips', 'spine', 'chest', 'claviL', 'claviR', 'armL', 'armR', 'foreL', 'foreR', 'neck'], .02, soft=26)
    fr = lambda Q: .10 * k * np.exp(-(np.minimum(Q % TAU, TAU - Q % TAU) / .45) ** 2)
    _, G0 = h.skirt(up(1.04), .035, .16 * k, 13, .020 * k, 'ffffff', grow=.020 * k, rows=26, cols=96, thick=.012, edgefn=lambda Q: fr(Q) * .5); q = M.parts[-1]; q.col = C_('cfc4ac') * (.55 + .7 * fbm(q.v, 3.)[:, None]); lo = smooth(.45, .03, q.v[:, 1]); q.col = blend(q.col, C_('5a1016'), lo * .75)
    _, G = h.skirt(up(1.06), .17, .19 * k, 11, .024 * k, 'ffffff', grow=.036 * k, rows=28, cols=104, thick=.014, a0=.26, a1=TAU - .26); q = M.parts[-1]; q.col = CRIM * (.55 + .65 * fbm(q.v, 2.2)[:, None]); n = 28 * 104; R_, Q_ = np.repeat(np.linspace(0, 1, 28), 104), np.tile(np.linspace(0, 1, 104), 28); ed = np.maximum(smooth(.93, .945, R_), np.maximum(smooth(.035, .025, Q_), smooth(.965, .975, Q_))); q.col[:n] = blend(q.col[:n], GILT * .95, ed); q.col[n:2 * n] = blend(q.col[n:2 * n], DARK, np.ones(n) * .8)
    b, pb, nb = h.band(h.trunk, up(1.065), .040 * k, .012 * k, '3a1a10', ['hips', 'spine'], lift=.040 * k); h.buckle(pb[0], nb[0], .036 * k, GILT, 'hips', round_=True)
    # ---- sleeves that hang to the knee, lined with gold
    X = frame(h.d2); e = np.arange(33) / 32 * TAU; L = np.linalg.norm(J['hand'] - J['fore']); rows = []
    for t in np.linspace(-.55, .80, 13): v = max(t + .15, 0) / .95; r = (.060 + .085 * v ** 1.3) * k; o = X[:, 0] * np.cos(e)[:, None] + X[:, 1] * np.sin(e)[:, None]; low = np.clip(-o[:, 1], 0, 1)[:, None]; rows.append((J['fore'] + h.d2 * L * t if t > 0 else J['fore'] + h.d * L * t) + o * r + A(0, -1, 0) * low ** 1.5 * (.34 * v ** 2.2 * k) + o * .010 * k * np.sin(e * 7)[:, None] * v)
    Gs = np.stack(rows); s = sheet(Gs, .012, None, stuff=CLOTH, col=CRIM); n = Gs.shape[0] * 33; T = np.tile(np.repeat(np.linspace(0, 1, 13), 33), 2); s.col[:] = CRIM * (.6 + .6 * fbm(s.v, 3.)[:, None]); s.col[:2 * n] = blend(s.col[:2 * n], GILT, smooth(.90, .92, T)); inn = np.arange(len(s.v)); s.col[n:2 * n] = blend(s.col[n:2 * n], DARK, (T[n:] < .9) * .7)
    for S, e_ in (('L', 1), ('R', -1)): pts = [(J['fore'] + h.d2 * L * .55 + P(0, -.09 - .10 * i, 0)) * A(e_, 1, 1) for i in range(4)]; sk.chain('tay%s_' % S, 'fore' + S, pts, .03, stiff=.95, drag=.62, grav=.8, kind='cape')
    pad(sk, M); W = sk.weigh(s, ['armL', 'foreL'], .05, soft=10); dn = smooth(.0, .30 * k, (J['fore'] + h.d2 * L * np.clip((s.v - J['fore']) @ h.d2 / L, -.5, 1)[:, None])[:, 1] - s.v[:, 1] - .10 * k)[:, None]; Wc = along(sk, s, ['tayL_%d' % i for i in (1, 2, 3)], np.clip(dn[:, 0] * 1.05, 0, 1), 'foreL'); M.add(s, w=W * (1 - dn) + Wc * dn, mirror=True)
    h.hands(skin='a9978a', tris=2800)
    # ---- the cope: crimson, a broad gold border, the lamb's cross on its back; a clasp like a seal
    base = h.trunk.like(); base.d -= .040 * k; G, wt, TT, UU = h.cape(up(1.440), .05, 3.55, .40 * k, 'ffffff', folds=9, amp=.034 * k, lift=.018 * k, rows=32, cols=78, thick=.014, segs=5, stiff=.8, base=base); q = M.parts[-1]; nn = 32 * 78; q.col = CRIM * .92 * (.55 + .70 * fbm(q.v, 1.8)[:, None]); q.col[nn:2 * nn] = C_('c9b98f') * (.55 + .5 * fbm(q.v[nn:2 * nn], 2.)[:, None]); tt, uu = TT.ravel(), UU.ravel() / (3.55 / 2); y_ = q.v[:nn, 1] / k; x_ = q.v[:nn, 0] / k
    gold = np.maximum(smooth(.88, .90, np.abs(uu)), smooth(.935, .95, tt)); cross_ = (tt > .16) & (tt < .84) & ((np.abs(uu) < .055) | ((np.abs(tt - .36) < .040) & (np.abs(uu) < .28))); q.col[:nn] = blend(q.col[:nn], GILT * .92, np.maximum(gold, cross_ * 1.)); lo = smooth(.40, .03, q.v[:, 1])[:, None]; q.col *= 1 - .35 * lo
    M.add(join([_orb(U(0, 1.375, .170), .050 * k, 16, (1.25, 1, .45), stuff=METAL, col=GILT), _orb(U(0, 1.375, .190), .026 * k, 12, (1.2, 1, .6), stuff=GLOW, col=C_('ff2f22'), glow=.7)] + [tube(curve([U(e_ * .05, 1.378, .165), U(e_ * .10, 1.400, .140), U(e_ * .145, 1.425, .085)], 8), np.tile([.008 * k, .020 * k], (8, 1)), 7, ref=(0, 1, 0), stuff=METAL, col=GILT) for e_ in (1, -1)]), 'chest', soft=0)
    # ---- the leaves of the register, a fan behind his head; six joints let it open and shut
    FC = U(0, 1.475, -.105)
    for i in range(6): a_ = -1.75 + 3.5 * (i + .5) / 6; sk.add('trang%d' % i, 'chest', FC + P(np.sin(a_) * .07, np.cos(a_) * .05, 0), FC + P(np.sin(a_) * .4, np.cos(a_) * .4, -.1), .05)
    pad(sk, M)
    for lay, (n_, L_, w_, zz, back) in enumerate(((17, .60, .165, -.035, .30), (16, .47, .150, -.005, .22), (13, .33, .130, .025, .16))):
        for i in range(n_):
            a_ = (-1.80 + 3.6 * i / (n_ - 1)) * (1 - .04 * lay) + g.normal() * .025; d = unit(A(np.sin(a_), np.cos(a_), -back)); side = unit(np.cross(d, (0, 0, 1))); side = -side if side @ A(np.cos(a_), -np.sin(a_), 0) < 0 else side; nrm = np.cross(side, d); R = np.stack([side, d, nrm], 1); LL = L_ * (1 - .16 * abs(a_) / 1.8) * g.uniform(.93, 1.06); q = leaf(w_ * k, LL * k, -.10 + g.normal() * .04, 100 * lay + i).map(R, FC + d * .085 * k + P(0, 0, zz)); M.add(q, 'trang%d' % int(np.clip((a_ + 1.75) / 3.5 * 6, 0, 5)), soft=0)
    a = np.linspace(-1.75, 1.75, 30); M.add(tube(np.stack([np.sin(a) * .125, np.cos(a) * .115, 0 * a + .030], 1) * k + FC, np.tile([.016 * k, .030 * k], (30, 1)), 8, ref=(0, 0, 1), stuff=METAL, col=GILT), 'chest', soft=0)
    # ---- the mitre: two tall horns of crimson and gold, split like a tongue
    HM = .60; v, u = np.meshgrid(np.linspace(0, 1, 34), np.linspace(-1, 1, 33), indexing='ij'); th = 1.50 * (1 - np.clip((v - .30) / .70, 0, 1) ** 1.7 * .985); grow_ = 1 + .30 * np.sin(PI * np.clip(v * .85, 0, 1)); mi = []
    for f in (1, -1):
        an = u * th; Gm = np.stack([np.sin(an) * .104 * grow_, .150 + v * HM, f * (np.cos(an) * .110 * grow_ + .030 * v ** 1.5) - .008], -1); p = sheet(Gm, .010, (0, 0, f), stuff=CLOTH, col=CRIM); n = v.size; T, X_ = np.tile(v.ravel(), 2), np.tile(u.ravel(), 2); xx = np.tile(Gm[..., 0].ravel(), 2); gl = np.maximum.reduce([smooth(.86, .90, np.abs(X_)), smooth(.13, .11, T), (np.abs(xx) < .0125) * (T < .93) * 1., (np.abs(T - .50) < .030) * (np.abs(xx) < .060) * 1.]); p.col[:2 * n] = blend(CRIM * (.75 + .5 * fbm(p.v[:2 * n], 9.)[:, None]), GILT, gl); p.col[n:2 * n] = blend(p.col[n:2 * n], DARK, np.ones(n) * .7); mi.append(p); mi.append(_orb((0, .150 + HM + .010, f * (.110 + .030) - .008), .017, 10, (1, 1.3, 1), stuff=METAL, col=GILT))
    for i in range(9): b_ = (i / 8 * 2 - 1) * 1.35; mi.append(_orb((np.sin(b_) * .108, .183, np.cos(b_) * .114 - .008), .0085, 8, (1, 1, .8), stuff=GLOW if i % 2 == 0 else STONE, col=C_('ff2f22') if i % 2 == 0 else LEAF, glow=.7 if i % 2 == 0 else 0))
    h.onhead(join(mi))
    for i, e_ in enumerate((1, -1)): r0 = H0 + A(e_ * .055, .165, -.115) * hk; ribbon(sk, M, 'dai%d_' % i, 'head', [r0, r0 + P(e_ * .02, -.14, -.09), r0 + P(e_ * .03, -.32, -.14), r0 + P(e_ * .03, -.50, -.15)], .036 * k, .010, GILT * .85, 0, CLOTH, (1, 0, 0), 16, -.25, .01, seed=i)
    # ---- strips of parchment with the names, a red seal at the end of each
    STR = [(.085, 1.40, .150, .92, 'chest'), (-.085, 1.40, .150, 1.02, 'chest'), (.150, 1.395, .110, .74, 'chest'), (-.150, 1.395, .110, .66, 'chest'), (.105, 1.045, .175, .62, 'hips'), (-.110, 1.045, .175, .70, 'hips'), (.205, 1.04, .060, .56, 'hips'), (-.205, 1.04, .060, .64, 'hips'), (.19, 1.04, -.12, .60, 'hips'), (-.19, 1.04, -.12, .52, 'hips')]
    for i, (x, y, z_, L_, bone) in enumerate(STR):
        o = U(x, y, z_); out = unit(A(x * .6, 0, z_)); f = lambda q: o + P(0, -L_ * q, 0) + out * (.03 + (.13 if bone == 'chest' else .20) * q) * k; ch, p = ribbon(sk, M, 'ten%d_' % i, bone, [f(q) for q in (0, .33, .66, 1.)], .034 * k, .010, LEAF, 0, CLOTH, unit(np.cross((0, 1, 0), out)), 30, 0., .008 * k, .10, dict(stiff=.8, drag=.35, grav=1.0), 5, i); r_ = np.arange(len(p.v)); m_ = r_[:300] // 5 % 30; c_ = np.tile(np.arange(5), 60); p.col[:300] = blend(p.col[:300] * g.uniform(.85, 1.05), INK_ * 1.4, .75 * (m_ % 2 == 1) * (c_ > 0) * (c_ < 4) * (m_ > 1)); M.add(join([lathe([(0, .010), (.026, .010), (.034, .004), (.030, -.005), (0, -.006)], 12, stuff=SKIN, col=C_('b3121c'))]).map(frame(out) @ rot((1, 0, 0), PI / 2), f(1.) + out * .012 * k + P(0, .03, 0), k), ch[-1], soft=0)
    # ---- the register: open, chained to his wrist, its letters burning
    sk.add('sach', 'root', U(.5, .9, .3), None, .1); pad(sk, M); bk = []; W2, H2 = .175 * k, .27 * k
    for e_ in (1, -1):
        x = np.linspace(0, 1, 9); y = np.linspace(-.5, .5, 25); X_, Y_ = np.meshgrid(x, y); lift = .050 * k * np.sin(PI * np.clip(X_ * .95 + .05, 0, 1)) ** .8 + .020 * k * X_
        top = sheet(np.stack([e_ * X_ * W2, lift + .012 * k, Y_ * H2], -1), .006, (0, 1, 0), stuff=CLOTH, col=LEAF); n = X_.size; ln = (np.tile(np.repeat(np.arange(25) % 2, 9), 2) == 1) * (np.tile(X_.ravel(), 2) > .15) * (np.tile(X_.ravel(), 2) < .9); top.col[:2 * n] = blend(top.col[:2 * n], C_('ff4422'), ln * .9); top.glow[:n] = ln[:n] * .8; bk += [top, box((e_ * W2 * .5, .004 * k, 0), (W2 * .98, .022 * k, H2 * .98), rot((0, 0, 1), e_ * .11), .003, stuff=CLOTH, col=LEAF * .8), box((e_ * W2 * .53, -.012 * k, 0), (W2 * 1.10, .012 * k, H2 * 1.08), rot((0, 0, 1), e_ * .11), .003, stuff=LEATHER, col=C_('3a0d12'))] + [_orb((e_ * W2 * 1.02, .000, z_ * H2 * .5), .016 * k, 8, (1, .7, 1), stuff=METAL, col=GILT) for z_ in (1, -1)]
    bk += [tube([[0, -.012 * k, -H2 * .54], [0, -.012 * k, H2 * .54]], .017 * k, 8, stuff=LEATHER, col=C_('3a0d12')), sheet(np.stack([np.stack([np.full(9, x), .055 * k - .06 * k * smooth(.45, 1, np.linspace(0, 1, 9)) * 1.1, np.linspace(-.1, .5, 9) * H2 * 1.45], -1) for x in np.linspace(.01, .03, 3) * k]), .004, (0, 1, 0), stuff=CLOTH, col=C_('c01a22'))]; M.add(join(bk).map(None, sk.at('sach')), 'sach', soft=0)
    # ---- the honest bell: bronze, taller than a child, white wax running from its mouth
    s_ = 2.05 * k; be = bell(s_, 0, C_('b98a44')); be.col = be.col * (.55 + .75 * fbm(be.v, 4.)[:, None]); it = [be.map(None, (0, -.095 * k, 0)), tube([[0, -.11 * k, 0], [0, .085 * k, 0]], .0165 * k, 9, n=6, stuff=WOOD, col=C_('3b2115')), _orb((0, .105 * k, 0), .028 * k, 12, (1, 1, 1), stuff=METAL, col=GILT)] + [tube(np.stack([np.cos(e) * r_, 0 * e + y, np.sin(e) * r_], 1)[:-1], .006 * k, 6, closed=True, stuff=METAL, col=GILT) for y, r_ in ((-.095 * k - .080 * s_, .054 * s_), (-.095 * k - .135 * s_, .068 * s_))]
    mouth = -.095 * k - .178 * s_; it.append(lathe([(0, mouth - .020 * k), (.055 * s_, mouth - .024 * k), (.084 * s_, mouth - .006 * k), (.086 * s_, mouth + .008 * k), (.080 * s_, mouth + .014 * k)], 18, stuff=SKIN, col=WAX))
    for i in range(13): b_ = i / 13 * TAU + g.normal() * .1; L_ = g.uniform(.03, .13) * k; r_ = .072 * s_; o = A(np.cos(b_) * r_, mouth - .008 * k, np.sin(b_) * r_); it.append(tube([o, o + A(0, -L_ * .6, 0), o + A(0, -L_, 0)], np.array([.013, .008, .011]) * k, 7, n=6, stuff=SKIN, col=WAX))
    for b_, L_ in ((.7, .10), (2.4, .07), (4.0, .12), (5.3, .08)): t = np.linspace(0, 1, 7); y = mouth + .02 * k + t * L_ * s_; r_ = np.interp(y, [mouth, mouth + .045 * s_, mouth + .10 * s_, mouth + .16 * s_], np.array([.093, .068, .055, .046]) * s_); it.append(tube(np.stack([np.cos(b_) * r_, y, np.sin(b_) * r_], 1), np.linspace(.016, .005, 7) * k, 7, stuff=SKIN, col=WAX))
    h.held(join(it), 'R'); return motion(h, k, sk, M)


def pose_(x=0., y=0., z=0., hip=(0, -.02, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.03, .06, 0, 0), R=(.04, -.07, 0, 0), at=(-.36, 1.02, .24), u=(.05, 1, .12), lh=(.27, 1.08, .30), al=(-.15, .10, 1.), pa=(-.1, 1, 0), bk=(0, .0, 0), by=(.15, .35), fan=0., jaw=0., free=0.):
    """One pose in units of the body. at, u: the fist on the bell and where its handle points; lh, al, pa: the left wrist, its fingers and palm; bk: the book beyond the palm; by: how it is turned and tipped to him; fan: how far the leaves open; free: 1 when the book lies where bk says."""
    return np.array([x, y, z, *hip, *hr, *head, *L, *R, *at, *u, *lh, *al, *pa, *bk, *by, fan, jaw, free], float)


def motion(h, k, sk, M):
    m = Mover(h, .10); C = Clips(sk); d2, bw = h.d2, A(.766, .643, 0)

    def arms(p, v):
        m.grip(p, 'R', v[20:23], unit(v[23:26]), (0, 0, 1), elbow=(-.85, -.40, -.45)); m.hand(p, 'L', v[26:29], (.85, -.55, -.45), along=unit(v[29:32]), palm=unit(v[32:35]), curl=.32); G, o = p.glob('handL'); c = o + G @ (d2 * .105 - bw * .062) * k; f = np.clip(v[42], 0, 1); c = c * (1 - f) + 0 + v[35:38] * k * (f if f > 0 else 1.) if f > 0 else c + v[35:38] * k; p.t['sach'] = c - sk.off('sach'); p.R['sach'] = rot((0, 1, 0), v[38]) @ rot((1, 0, 0), v[39])
        for i in range(6): a_ = -1.75 + 3.5 * (i + .5) / 6; p.R['trang%d' % i] = rot((0, 0, 1), -a_ * .16 * v[40]) @ rot((np.cos(a_), -np.sin(a_), 0), .22 * v[40])
        if v[41]: p.turn('jaw', v[41])
        return p

    def show(v):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', *v[12:16], .20); m.leg(p, 'R', *v[16:20], .28); arms(p, v); return m.skirts(p)

    def play_(name, secs, keys, marks=None): T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; C.bake(name, lambda t: show(kf(t, T, K)), secs, False, marks=marks)
    N = pose_()

    def idle(t): b = wave(t); s_ = wave(t, 1, .2); return show(pose_(x=.02 * b, y=.04 * s_, z=.008 * s_, hip=(.008 * s_, -.02 - .004 * b, 0), head=(.06 - .02 * b, .12 + .12 * wave(t, 1, .35), .05 * s_), at=(-.36, 1.02 + .008 * b, .24), u=(.05 + .06 * wave(t, 2), 1, .12 + .05 * wave(t, 2, .2)), lh=(.27, 1.08 + .010 * b, .30), by=(.15 + .02 * s_, .35), fan=.12 * b))
    C.bake('idle', idle, 5.0)

    def goer(t, run): b = wave(t, 2, .05); a = np.cos(TAU * t); return pose_(at=(-.36, (1.02 if not run else 1.08) + .015 * b, .24 + .03 * a), u=(.05 + .10 * a, 1, .12 + .12 * b), lh=(.27, 1.08 + .012 * b, .30 if not run else .26), by=(.15, .35), fan=.1 * b if not run else -.6)
    def go(fast, **o): return lambda t: m.go(t, arms=lambda p, t, r: arms(p, goer(t, fast)), **o)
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
    # ---- he sinks to his knees; the book falls open before him, he bows over the bell
    KN = pose_(.40, 0, 0, (.0, -.440, .02), (.05, 0, 0), (.55, .05, .04), (.05, .28, 0, 0), (.05, -.36, 0, 1.25), at=(-.50, .645, .56), u=(.10, .97, .10), lh=(.34, .60, .56), al=(.0, -.55, .8), pa=(-.3, -.8, -.4), bk=(.16, .055, 1.12), by=(.35, 0), fan=-.8, free=1.); LOW = KN.copy(); LOW[0] += .22; LOW[9] += .22; LOW[21] -= .05
    play_('die', 3.0, [(0, N), (.24, pose_(-.20, .16, .06, (0, -.05, -.06), (-.04, .08, 0), (-.05, -.2, .08), (.03, .06, 0, 0), (.05, -.16, .02, .25), at=(-.44, 1.10, .20), u=(.3, 1, 0), lh=(.36, 1.20, .28), by=(.3, .6), fan=1.4)), (.62, pose_(.10, -.06, -.03, (0, -.16, -.02), (0, 0, 0), (.15, .1, .08), (.05, .16, .01, 0), (.05, -.24, .02, .45), at=(-.34, .92, .34), u=(.1, 1, .1), lh=(.30, .98, .34), by=(.3, .3), fan=.3)), (1.25, KN), (1.55, LOW), (1.75, LOW), (3.0, LOW)])
    lights = [dict(bone='sach', off=[0, .12 * k, 0], col='ff4a28', range=3.4, power=.9)]
    return finish('trum_05', sk, M, C, ('a01620', '3c0a12', 'd3a24a', 'e2d3ac', 'ff4422', 'b98a44'), sk.meta['speed'], 4.0, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, feet=['footL', 'footR', 'toeL', 'toeR']))
