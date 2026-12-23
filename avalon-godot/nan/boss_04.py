"""Boss 4, the Serpent of the Deep: it lay coiled round the bell rope of the marsh chapel. When the rope was cut it sank with the chapel and drank the silence of the bell.
The rope is still wound round its throat, the cracked bell hangs there, and behind its head opens a hood of fins like a window of green glass.
It goes as sidewinders go: the parts of the belly that touch the ground lie still, the arcs between them are carried forward."""
from bosses import *
from beasts import _orb
from moves import kf, wave, pulse
from scipy.interpolate import PchipInterpolator

TEAL, SEA, PALE, VENOM, WEED = hexc('123238'), hexc('2f7263'), hexc('c3c79c'), hexc('7dff5a'), hexc('4d5f2b')
NN, NL, GN, GL = 9, .50, 24, .40      # joints of the neck and their length, joints of the body on the ground and theirs
PH0 = np.radians([12, 48, 80, 100, 106, 98, 76, 44, 14]); S_ = np.arange(GN + 1) * GL
def girth(s): return np.interp(s, [-NN * NL, -3.6, -2.2, -.8, 0, 1.5, 4.5, 7.5, GN * GL], [.205, .235, .285, .345, .365, .375, .30, .165, .030])
LOWY = .80 * girth(S_)      # the axis of the body above the ground, where the belly lies on it


def turnof(psi, phi, lam=0.): """Where a joint looks: turned by psi, raised by phi, leaning to its side by lam."""; return rot((0, 1, 0), psi) @ rot((0, 0, 1), -lam) @ rot((1, 0, 0), -phi)


def rest_():
    N = [A(0, LOWY[0], 0)]
    for f in PH0: N.append(N[-1] + A(0, np.sin(f), np.cos(f)) * NL)
    B = [A(0, LOWY[0], 0)]
    for i in range(GN): d = LOWY[i + 1] - LOWY[i]; B.append(B[-1] + A(0, d, -np.sqrt(GL ** 2 - d * d)))
    return np.array(N), np.array(B)


@boss
def trum_04():
    sk = Skel(); N, B = rest_(); H0 = N[-1]; g = np.random.default_rng(4); sk.add('goc', None, (0, 0, 0)); sk.add('hips', 'goc', B[0], B[1], .3)
    for i in range(1, GN): sk.add('duoi%d' % i, 'goc', B[i], B[i + 1], .2)      # each on the still root: small errors do not add up along nine metres
    for i in range(NN): sk.add('co%d' % i, 'hips' if i == 0 else 'co%d' % (i - 1), N[i], N[i + 1], .2)
    sk.add('head', 'co%d' % (NN - 1), H0, H0 + A(0, 0, 1), .2); sk.add('jaw', 'head', H0 + A(0, -.075, .08), H0 + A(0, -.1, .95), .1); M = Model(sk)
    # ---- the long body: one skin from the neck to the tip of the tail
    path = np.r_[N[::-1], B[1:]]; m = 420; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; sp = PchipInterpolator(L, path); s = np.linspace(0, L[-1], m); P = sp(s); s = s - NN * NL; T = -unit(np.gradient(P, axis=0)); D = np.stack([0 * s, T[:, 2], -T[:, 1]], 1); r = girth(s); n = 52; a = np.arange(n + 1) / n * TAU; ca, sa = np.cos(a), np.sin(a)
    prof = np.where(ca < -.80, -.80 - .02 * np.abs(sa), ca)      # a flat belly; at the back a low ridge
    belly = smooth(-.38, -.62, ca)[None]; ss = s[:, None]; row = np.abs(((ss / .105) % 1) - .5) * 2; dia = np.abs(np.sin((a[None] * 11 + ss * 21) * 1.)) * np.abs(np.sin(a[None] * 11 - ss * 21)); bump = (1 - belly) * dia * .013 * (r[:, None] / .35) + belly * smooth(1, .55, row) * .010
    rr = r[:, None] * (1 + .10 * np.maximum(ca, 0)[None] ** 6) + bump; V = P[:, None] + rr[..., None] * (prof[None, :, None] * D[:, None] + 1.04 * sa[None, :, None] * A(1, 0, 0)); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); k = (i * (n + 1) + j).ravel(); F = np.concatenate([np.stack([k, k + 1, k + n + 1], 1), np.stack([k + 1, k + n + 2, k + n + 1], 1)]); body = wind(Part(V.reshape(-1, 3), F, normals(V.reshape(-1, 3), F), uv=np.stack([(ss + 0 * a[None]).ravel() * 1.4, np.tile(a, m) * .35], 1), stuff=SKIN))
    q = np.repeat(s, n + 1); up_ = np.tile(ca, m); w = fbm(body.v, 1.6); stripe = smooth(.30, .70, .5 + .5 * np.sin(q * 5.2 + 1.4 * np.sin(q * 1.7)) + (w - .5) * .9); col = mix(SEA * .95, TEAL, np.clip(smooth(-.2, .75, up_) * .7 + stripe * .55, 0, 1)[:, None]); col = mix(col, PALE, (smooth(-.40, -.66, up_))[:, None]); col = col * (.70 + .38 * dia.reshape(-1) + .10 * w)[:, None]; col = mix(col, WEED * .8, (.55 * smooth(.56, .70, fbm(body.v + 9, 2.4)) * smooth(.1, .8, up_))[:, None]); body.col = np.clip(col, 0, 1); body.edge[:] = dia.reshape(-1) * .22

    def held(p, s_):      # skin and all that grows on it goes with the two nearest joints
        W = np.zeros((len(p.v), len(sk.names))); s_ = np.broadcast_to(np.asarray(s_, float), (len(p.v),)); names = ['co%d' % i for i in range(NN)][::-1] + ['hips'] + ['duoi%d' % i for i in range(1, GN)]; mid = np.r_[-(np.arange(NN)[::-1] + .5) * NL, (np.arange(GN) + .5) * GL]; ids = [sk.i(e) for e in names]; ids[NN] = sk.i('hips'); x = np.clip(np.interp(s_, mid, np.arange(len(mid))), 0, len(mid) - 1.001); i0 = x.astype(int); f = x - i0; f = f * f * (3 - 2 * f); ids = np.array(ids); z = np.arange(len(x)); W[z, ids[i0]] += 1 - f; W[z, ids[i0 + 1]] += f; return W
    W = held(body, q); top = smooth(-NN * NL + .16, -NN * NL - .0, q)[:, None]; hw = 0 * W; hw[:, sk.i('head')] = 1; M.add(body, w=W * (1 - top) + hw * top)
    at = lambda s_: (sp(s_ + NN * NL), -unit(sp(s_ + NN * NL + .01) - sp(s_ + NN * NL - .01))); dors = lambda t_: A(0, t_[2], -t_[1])
    # ---- keeled plates down its back, a torn sail on the tail, lights along the flanks
    pl = []; ps = []
    for i, s_ in enumerate(np.arange(-4.1, 8.9, .150)):
        o, t_ = at(s_); d = dors(t_); r_ = girth(s_)
        for e in (1, -1, 0) if i % 2 else (1, -1):
            b = e * .42 if e else 0; z_ = .62 * r_ * (1.15 if not e else .85); c_ = o + r_ * 1.0 * (np.cos(b) * d + 1.04 * np.sin(b) * A(1, 0, 0)); nn = unit(np.cos(b) * d + np.sin(b) * A(1, 0, 0)); out = nn * z_ * (.42 if not e else .20); y = np.linspace(-1, 1, 3)[:, None]; side = np.cross(t_, nn); lane = np.linspace(-.62, .75, 5); wd = np.array([.15, .42, .46, .30, .03]) * z_; G = np.stack([c_ - t_ * l_ * z_ + side * y[:, 0][:, None] * w_ + nn * ((1 - np.abs(y)) * .20 * z_ + .012) + out * max(l_ + .2, 0) ** 1.3 for l_, w_ in zip(lane, wd)]); p = sheet(G, .010, nn, stuff=BONE, col=mix(TEAL * 1.5, C_('87a07a'), g.random() * .45)); pl.append(p); ps.append(np.full(len(p.v), s_))
    p = join(pl); M.add(p, w=held(p, np.concatenate(ps)))
    sp_ = np.arange(5.4, 9.55, .26); hgt = .52 * np.sin(PI * np.clip((sp_ - 5.1) / 4.9, 0, 1)) ** .6 * (1 + .12 * np.sin(np.arange(len(sp_)) * 2.3)); rib = []
    for s_, h_ in zip(sp_, hgt): o, t_ = at(s_); d = dors(t_); rib.append(np.stack([o + d * girth(s_) * .85 + (d * h_ - t_ * h_ * .75) * v for v in np.linspace(0, 1, 6)]))
    def web(ribs, us, sag, tear, seed, m_=5):      # a skin between spines, its rim hollow and torn
        ribs = np.array(ribs); u = np.linspace(0, len(ribs) - 1, (len(ribs) - 1) * m_ + 1); G = PchipInterpolator(np.arange(len(ribs)), ribs, axis=0)(u); f = u % 1; cut = (sag * 4 * f * (1 - f) + tear * np.interp(u, np.arange(0, len(ribs), .5), np.random.default_rng(seed).random(len(np.arange(0, len(ribs), .5)))) * (np.abs(f - .5) < .45))[:, None]; v = np.linspace(0, 1, G.shape[1])[None] * (1 - cut); G = np.stack([np.stack([np.interp(v[i], np.linspace(0, 1, G.shape[1]), G[i, :, c_]) for c_ in range(3)], -1) for i in range(len(u))]); return G, np.interp(u, np.arange(len(ribs)), us), v
    def skin_(G, us, v, col_, th=.007):
        du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1); nn = unit(np.cross(du, dv)); p = sheet(G, th, nn, stuff=SKIN); R_, C2 = G.shape[:2]; rim = np.concatenate([np.arange(C2), np.arange(1, R_) * C2 + C2 - 1, (R_ - 1) * C2 + np.arange(C2 - 1)[::-1], np.arange(1, R_ - 1)[::-1] * C2, [0]]); U, Q = np.repeat(us, C2), v.ravel(); U, Q = np.r_[U, U, U[rim], U[rim]], np.r_[Q, Q, Q[rim], Q[rim]]; p.col = np.clip(col_(U, Q, p.v), 0, 1); p.stuff[:] = SKIN; return p, U, Q
    fin = lambda U, Q, v: mix(mix(SEA * .8, C_('1c5a55'), smooth(0, .5, Q)[:, None]), C_('a8d86a'), (smooth(.62, 1., Q) * .75)[:, None]) * (.8 + .35 * fbm(v, 9.))[:, None]
    G, us, v = web(rib, sp_, .30, .22, 1); p, U, Q = skin_(G, us, v, fin); M.add(p, w=held(p, U)); p = [tube(q_, np.linspace(.016, .004, 6), 6, stuff=BONE, col=C_('98a274')) for q_ in rib]; M.add(join(p), w=held(join(p), np.concatenate([np.full(len(e.v), s_) for e, s_ in zip(p, sp_)])))
    lt = []; ls = []
    for i, s_ in enumerate(np.arange(-3.9, 8.0, .31)):
        o, t_ = at(s_); d = dors(t_); r_ = girth(s_)
        for e in (1, -1): b = e * (1.62 + .10 * np.sin(i * 1.3)); p = _orb(o + r_ * 1.0 * (np.cos(b) * d + 1.045 * np.sin(b) * A(1, 0, 0)), .105 * r_ + .008, 9, (.6, 1, 1.3), stuff=GLOW, col=VENOM * .9, glow=.75); lt.append(p); ls.append(np.full(len(p.v), s_))
    M.add(join(lt), w=held(join(lt), np.concatenate(ls)))
    # ---- the head: long and flat as a pike's, thorned brows, two curved fangs
    c = Clay((-.44, -.34, -.34), (.44, .46, 1.22), .0105); c.path([(0, 0, -.22), (0, .055, .10), (0, .045, .42), (0, .000, .78), (0, -.030, 1.02)], [.225, .270, .225, .150, .105], .05, flat=(1.10, .82, 1)); c.ball((.165, .015, .02), (.150, .165, .240), .06, sym=True); c.path([(.075, .20, .02), (.165, .205, .30), (.115, .120, .62), (.05, .075, .93)], [.045, .060, .038, .024], .035, sym=True); c.path([(.21, -.055, .05), (.185, -.060, .45), (.105, -.075, .88), (0, -.085, 1.06)], [.05, .042, .034, .034], .03, sym=True); c.ball((.050, .055, .985), (.040, .032, .050), .025, sym=True); c.ball((.056, .070, 1.030), (.016, .014, .030), .006, '-', sym=True); c.ball((.215, .085, .335), (.055, .058, .085), .02, '-', sym=True)
    X, Y, Z = c.grid(); c.d = np.maximum(c.d, np.float32(np.where(Z > .02, -.085 - Y, -9.))); mouth = c.like(); c.path([(0, -.13, .12), (0, -.13, .55), (0, -.12, .90)], [.115, .100, .055], .012, '-'); c.bend(lambda p: (noise(p, 24.) - .5) * .012 - (np.abs(noise(p, 11.) - .5) < .07) * .006, .03); p = c.part(9500, stuff=SKIN); v = p.v; inside = smooth(-.055, -.080, v[:, 1]) * (v[:, 2] > .04) * (np.abs(v[:, 0]) < .16); w = fbm(v, 6.); p.col = mix(mix(SEA, TEAL, smooth(-.02, .16, v[:, 1] + (w - .5) * .2)[:, None]), PALE * .9, smooth(.02, -.08, v[:, 1])[:, None]) * (.72 + .5 * w)[:, None]; p.col = mix(p.col, C_('5c1f2c'), inside[:, None]); p.edge[:] = smooth(.55, .75, noise(v, 24.)) * .3; M.add(p.map(None, H0), 'head', soft=0)
    c = Clay((-.40, -.42, -.24), (.40, .10, 1.14), .0105); c.path([(0, -.120, -.05), (0, -.165, .35), (0, -.150, .72), (0, -.115, .98)], [.165, .165, .115, .070], .05, flat=(1.18, .62, 1)); c.ball((.17, -.100, .04), (.085, .085, .12), .04, sym=True); c.cone((0, -.17, .93), (0, -.29, 1.04), .038, .006, .03); Y = c.grid()[1]; c.d = np.maximum(c.d, np.float32(Y + .092)); c.path([(0, -.085, .12), (0, -.085, .85)], [.100, .050], .012, '-'); p = c.part(5200, stuff=SKIN); v = p.v; p.col = mix(PALE * .85, SEA, smooth(-.17, -.10, v[:, 1])[:, None]) * (.75 + .45 * fbm(v, 7.))[:, None]; p.col = mix(p.col, C_('6b2433'), (smooth(-.105, -.096, v[:, 1]) * (np.abs(v[:, 0]) < .14) * (v[:, 2] > .05))[:, None]); M.add(p.map(None, H0), 'jaw', soft=0)
    tooth = lambda o, d, L_, r_, b=0.: horn([A(*o), A(*o) + unit(A(*d)) * L_ * .55 + A(0, 0, b * .3), A(*o) + unit(A(*d)) * L_ + A(0, 0, -b)], r_, 9, 7, col=C_('e9e3c4'), slot=0); up1 = []; lo1 = []
    for e in (1, -1): up1 += [tooth((e * .080, -.075, .86), (e * .06, -1, .22), .33, .030, .10), tooth((e * .125, -.080, .70), (e * .1, -1, .1), .15, .018, .03)] + [tooth((e * (.200 - .045 * i), -.085, .22 + .13 * i), (e * .12, -1, .05), .085, .014, .02) for i in range(4)]; lo1 += [tooth((e * .055, -.100, .93), (e * .1, 1, .12), .14, .018, .03)] + [tooth((e * (.165 - .022 * i), -.105, .24 + .115 * i), (e * .15, 1, .02), .080, .013, .015) for i in range(6)]
    M.add(join(up1).map(None, H0), 'head', soft=0); M.add(join(lo1).map(None, H0), 'jaw', soft=0)
    for e in (1, -1): M.add(eye_(H0 + A(e * .200, .088, .345), .074, (e * .88, .20, .46), 'b9ff4a', .9, 0), 'head', soft=0); M.add(join([horn([(e * .15, .19, .12), (e * .27, .34, -.12), (e * .30, .62, -.40)], .058, 14, 9, .06, C_('8d8a63'), 0), horn([(e * .21, .10, .02), (e * .40, .16, -.20), (e * .52, .30, -.48)], .048, 13, 9, .06, C_('8d8a63'), 0), horn([(e * .12, .235, .30), (e * .16, .33, .20), (e * .15, .42, .04)], .030, 9, 7, .05, C_('8d8a63'), 0), horn([(e * .235, -.02, .02), (e * .36, -.05, -.10), (e * .44, -.03, -.27)], .034, 9, 7, .05, C_('8d8a63'), 0)]).map(None, H0), 'head', soft=0)
    # tongue, and barbels that swing under the chin
    sk.add('luoi1', 'jaw', H0 + A(0, -.098, .45), H0 + A(0, -.098, .80), .02); sk.add('luoi2', 'luoi1', H0 + A(0, -.098, .72), H0 + A(0, -.098, 1.), .02); pad(sk, M); p = join([tube(np.stack([0 * a_, -.098 + 0 * a_, a_], 1), np.stack([np.full(7, .022), np.full(7, .008)], 1), 6, ref=(1, 0, 0), stuff=SKIN, col=C_('a01f4a')) for a_ in [np.linspace(.28, .80, 7)]] + [tube(curve([(0, -.098, .79), (e * .02, -.098, .87), (e * .055, -.085, .98)], 6), np.linspace(.013, .003, 6), 5, stuff=SKIN, col=C_('a01f4a')) for e in (1, -1)]).map(None, H0); W = np.zeros((len(p.v), len(sk.names))); f = smooth(.62, .82, p.v[:, 2] - H0[2]); W[:, sk.i('luoi1')] = 1 - f; W[:, sk.i('luoi2')] = f; M.add(p, w=W)
    for i, (x, z, L_) in enumerate(((.10, .78, .75), (-.10, .78, .82), (.17, .45, .60), (-.17, .45, .55), (.0, .92, .50))): o = H0 + A(x, -.17, z); pts = [o, o + A(x * .5, -L_ * .33, .02), o + A(x * .8, -L_ * .66, -.02), o + A(x, -L_, -.05)]; ch = sk.chain('rau%d_' % i, 'jaw', pts, .02, stiff=.7, drag=.35, grav=1.2, kind='hair'); pad(sk, M); p = tube(curve(pts, 12), np.linspace(.022, .004, 12), 6, stuff=SKIN, col=mix(SEA, C_('a8d86a'), .4)); M.add(p, w=along(sk, p, ch, np.clip((o[1] - p.v[:, 1]) / L_, 0, 1), 'jaw'))
    # ---- the hood: seven long spines on each side of the throat with a skin between them, each on its own joint so that it can open
    HS = np.linspace(-2.14, -4.38, 8); HL = np.array([.38, .72, 1.02, 1.22, 1.30, 1.24, 1.08, .80])
    for S, e in (('L', 1), ('R', -1)):
        ribs = []
        for i, (s_, L_) in enumerate(zip(HS, HL)):
            o, t_ = at(s_); d = dors(t_); u_ = t_ * (-.55 + .19 * i) ; dr = unit(A(e, 0, 0) * .90 + d * .38 + u_); root = o + (A(e, 0, 0) * .80 + d * .45) * girth(s_); b_ = min(int(-s_ / NL), NN - 1); sk.add('mang%d%s' % (i, S), 'co%d' % b_, root, root + dr * L_, .02); t2 = np.linspace(0, 1, 9)[:, None]; ribs.append(root + dr * L_ * t2 + d * .16 * L_ * t2 ** 2 + t_ * .10 * L_ * t2 ** 2)
        pad(sk, M); G, us, v = web(ribs, np.arange(8.), .20, .10, 7 + e, 7)
        pane = lambda U, Q, v_: mix(mix(C_('12403f'), C_('2f8f78'), smooth(.05, .45, Q)[:, None]), C_('d4f06a'), (smooth(.50, .72, Q) * smooth(.98, .80, Q) * smooth(.12, .30, np.abs(U % 1 - .5) * -1 + .5) * .95)[:, None]) * (.80 + .35 * fbm(v_, 6.))[:, None]
        p, U, Q = skin_(G, us, v, pane, .008); p.glow = np.maximum(p.glow, 0); W = np.zeros((len(p.v), len(sk.names))); i0 = np.clip(U.astype(int), 0, 6); f = U - i0; f = f * f * (3 - 2 * f); z = np.arange(len(U)); ids = np.array([sk.i('mang%d%s' % (i, S)) for i in range(8)]); W[z, ids[i0]] = 1 - f; W[z, ids[i0 + 1]] = f; M.add(p, w=W)
        for i in range(8): M.add(tube(ribs[i], np.linspace(.034, .007, 9), 7, stuff=BONE, col=C_('a39b6c')), 'mang%d%s' % (i, S), soft=0); M.add(_orb(ribs[i][-1], .030, 8, (1, 1, 1), stuff=GLOW, col=VENOM, glow=.9), 'mang%d%s' % (i, S), soft=0)
    # venom sacs that swell under the throat
    for i, s_ in enumerate((-4.05, -3.72, -3.36)):
        o, t_ = at(s_); d = dors(t_); nm = 'tui%d' % i; c_ = o - d * girth(s_) * .78; sk.add(nm, 'co%d' % min(int(-s_ / NL), NN - 1), c_, None, .05); pad(sk, M)
        for e in (1, -1): M.add(_orb(c_ + A(e * .085, 0, 0), .098 - .012 * i, 14, (1, 1.15, .9), stuff=GLOW, col=mix(VENOM, C_('2f8a3a'), .35), glow=.55), nm, soft=0)
    # ---- the bell rope, three times round the neck, and the cracked bell of the drowned chapel
    q = np.linspace(0, 1, 90); s_ = -1.98 + .44 * q; o = np.array([at(e)[0] for e in s_]); t_ = np.array([at(e)[1] for e in s_]); d = np.stack([0 * q, t_[:, 2], -t_[:, 1]], 1); w = q * TAU * 3 + PI; r_ = girth(s_) * 1.0 + .036; R_ = o + r_[:, None] * (np.maximum(np.cos(w), -.86)[:, None] * d + 1.05 * np.sin(w)[:, None] * A(1, 0, 0)); p = tube(R_, .040, 8, stuff=CLOTH, col=C_('8d7a4e'), shape=lambda b: 1 + .10 * np.cos(3 * b)); p.col = p.col * (.7 + .5 * (np.sin(np.arange(len(p.v)) * .9) > 0))[:, None]; M.add(p, w=held(p, np.repeat(s_, len(p.v) // 90 + 1)[:len(p.v)]))
    o, t_ = at(-1.90); top = o - dors(t_) * (girth(-1.90) + .07); sprg = dict(stiff=1.1, drag=.38, grav=2.6); be = bell(2.5, 0, C_('5f8f7c')); be.col = mix(be.col * (.55 + .7 * fbm(be.v, 5.))[:, None], C_('b0793a'), (smooth(.56, .70, fbm(be.v + 3, 4.)) * .8)[:, None]); crack_ = tube(curve([(.04, -.45, .228), (.02, -.38, .212), (.04, -.31, .162), (.01, -.23, .140)], 9), np.linspace(.012, .003, 9), 5, stuff=GLOW, col=VENOM, glow=.8); hung(sk, M, 'chuong', 'co3', top, .20, join([be, crack_]), 2, lambda a_, b_: (lambda t_: (t_, np.clip((a_ - t_.v) @ unit(a_ - b_) / .20, 0, 1)))(tube([a_, a_ * .5 + b_ * .5, b_], .032, 7, stuff=CLOTH, col=C_('8d7a4e'))), sprg)
    # ---- weed of the marsh hanging from its back and horns
    for i, (s_, e, L_) in enumerate(((-3.0, 1, .8), (-2.4, -1, .9), (-1.2, 1, .7), (-.9, -1, .75), (-3.6, -1, .6))): o, t_ = at(s_); d = dors(t_); r0 = o + (d * .5 + A(e, 0, 0) * .85) * girth(s_); ribbon(sk, M, 'reu%d_' % i, 'co%d' % min(int(-s_ / NL), NN - 1), [r0, r0 + A(e * .10, -L_ * .33, -.05), r0 + A(e * .12, -L_ * .66, -.05), r0 + A(e * .12, -L_, -.04)], .055, .006, WEED * g.uniform(.8, 1.25), 0, SKIN, (.2, 0, 1), 14, .5, .02, .15, seed=i)
    return motion(sk, M)


C_ = hexc
def mix(a, b, k): return A(a) * (1 - k) + A(b) * k if not np.ndim(a) else np.asarray(a) * (1 - k) + np.asarray(b) * k


def spiral(r0, r1, sgn=1, lead=0.): """Headings of the body lying in a coil that opens outwards."""; r = np.linspace(r0, r1, GN); return sgn * (np.cumsum(GL / r) - GL / r[0] * .5) + lead


def pos(neck=None, side=0., yaw=0., hip=(0, 0, 0), ground=None, lift=0., head=(0, 0, 0), jaw=.0, hood=.35, sac=1., tongue=0., tone=0.):
    """One pose as a row of numbers. neck: how steep each joint of the neck stands (degrees); side: how far each leans over; yaw: where each looks; ground: headings of the body; lift: height over the ground."""
    f = lambda v, n: np.broadcast_to(np.asarray(v, float), (n,)); return np.r_[np.radians(f(np.degrees(PH0) if neck is None else neck, NN)), f(side, NN), f(yaw, NN), hip, f(0. if ground is None else ground, GN), f(lift, GN + 1), head, jaw, hood, sac, tongue]


def motion(sk, M):
    C = Clips(sk); R0n = [turnof(0, f) for f in PH0]; d0 = np.diff(LOWY); R0g = [turnof(0, -np.arcsin(e / GL)) for e in d0]; J1, J2, J3 = NN, 2 * NN, 3 * NN

    def show(v, flat=None):
        """flat: places of the body on the ground (x, z), when the going gives them itself."""
        p = Pose(sk); ph, la, ps = v[:J1], v[J1:J2], v[J2:J3]; hip = v[J3:J3 + 3]; ga = v[J3 + 3:J3 + 3 + GN]; li = v[J3 + 3 + GN:J3 + 4 + 2 * GN]; hy, hyaw, hr, jaw, hood, sac, ton = v[-7:]; y = LOWY + li; dy = np.clip(np.diff(y), -GL * .9, GL * .9); o = A(hip[0], y[0] + hip[1], hip[2])
        for i in range(GN):
            f = turnof(ga[i], -np.arcsin((dy[i] if flat is None or i < 6 else d0[i]) / GL)); b = 'hips' if i == 0 else 'duoi%d' % i; p.R[b] = f @ R0g[i].T; o = o if flat is None else A(flat[i][0], y[i] + hip[1], flat[i][1]); p.move(b, *(o - sk.at(b))); o = o - f[:, 2] * GL
        G = p.R['hips']
        for i in range(NN): Gi = turnof(ps[i], ph[i], la[i]) @ R0n[i].T; p.R['co%d' % i] = G.T @ Gi; G = Gi
        p.R['head'] = G.T @ turnof(hyaw, hy, hr); p.turn('jaw', jaw); p.turn('luoi1', -.15 * ton); p.move('luoi1', 0, 0, .42 * ton); p.turn('luoi2', .5 * ton * np.sin(ton * 9))
        for S, e in (('L', 1), ('R', -1)):
            for i in range(8): sh = 1 - hood; p.R['mang%d%s' % (i, S)] = rot((0, sk_t[i][1], sk_t[i][2]), e * 1.02 * sh)      # folded back along the neck
        for i in range(3): dd = sk_d[i]; p.move('tui%d' % i, *(-dd * .075 * (sac - 1)))
        return p
    N, _ = rest_(); T = [unit(N[min(int(-s_ / NL), NN - 1) + 1] - N[min(int(-s_ / NL), NN - 1)]) for s_ in np.linspace(-2.14, -4.38, 8)]; sk_t = T; sk_d = [A(0, t_[2], -t_[1]) for t_ in (unit(N[i + 1] - N[i]) for i in (8, 7, 6))]
    COIL = spiral(.80, 1.62); q = np.cumsum(np.stack([-np.sin(COIL), -np.cos(COIL)], 1) * GL, 0); cen = q.mean(0); HIP = A(-cen[0], 0, -cen[1] - .1)
    st = lambda *d: np.degrees(PH0) + A(*d) if len(d) == NN else np.degrees(PH0)
    BASE = dict(ground=COIL, hip=HIP); P = lambda **o: pos(**{**BASE, **o}); u = np.arange(NN) / (NN - 1.); LEAN = lambda x, pw=1.: x * smooth(-.1, .7, u) ** pw
    def play_(name, secs, keys, marks=None, extra=None):
        TT = [t for t, _ in keys]; K = [v for _, v in keys]
        def fn(t):
            v = kf(t * secs, TT, K).copy(); v = extra(t * secs, v) if extra else v; return show(v)
        C.bake(name, fn, secs, False, marks=marks)
    I0 = P(head=(-.10, 0, 0))

    def idle(t):
        b = wave(t); w = lambda n, d: np.sin(TAU * (t * n - u * d)); v = P(neck=np.degrees(PH0) + 3.0 * w(1, .5), side=.085 * w(1, .35) * u, yaw=.10 * wave(t, 1, .2) * u, head=(-.10 + .04 * b, .16 * wave(t, 1, .3), .05 * wave(t, 1, .1)), hood=.35 + .10 * wave(t, 2, .1), sac=1 + .25 * b, jaw=.03 + .10 * pulse(t, .58, .62, .72, .78), tongue=pulse(t, .60, .64, .66, .72) + pulse(t, .72, .75, .77, .82) * .8)
        v[J3 + 3:J3 + 3 + GN] += .05 * np.sin(TAU * (t - np.arange(GN) / GN)) * smooth(10, 23, np.arange(GN)); return show(v)
    C.bake('idle', idle, 6.0)

    # ---- going: a wave of arcs runs along the body, each part of the belly rests on the ground, then is carried over to the other side
    def goer(v_, lam, duty, th, height, lead, hood, bend):
        qq = np.linspace(0, 1, 801); w = np.where(qq > duty, th * np.sin(PI * (qq - duty) / (1 - duty)) ** 2, 0); dz, dx = np.cos(w), np.sin(w); Cz, Cx = np.r_[0, np.cumsum((dz[1:] + dz[:-1]) / 2)] / 800, np.r_[0, np.cumsum((dx[1:] + dx[:-1]) / 2)] / 800; e = 1 - Cz[-1]; f = v_ / (e * lam); X = Cx[-1] * lam
        def place(ph):      # where the endless wave has the point of phase ph, in lengths of the wave
            n = np.floor(ph); r = ph - n; s_ = np.where(n % 2 == 0, 1., -1.); return s_ * (np.interp(r, qq, Cx) * lam - X / 2), -(n * Cz[-1] + np.interp(r, qq, Cz)) * lam
        def fn(t):
            c = t * 2; ph = S_ / lam + c; x, z = place(ph); z = z + Cz[-1] * lam * c; r = ph % 1; e_ = .55 * GL / lam; a_ = ((r - duty + e_) % 1) / (1 - duty + 2 * e_); li = np.where(a_ < 1, height * np.sin(PI * np.minimum(a_, 1)) ** .9, 0); P2 = np.stack([x, z], 1); amp = smooth(.3, 2.4, S_); i0 = 6; Q = P2.copy(); hd = np.zeros(GN)
            for i in range(GN): d = P2[i + 1] - P2[i]; hd[i] = np.arctan2(-d[0], -d[1])
            for i in range(i0 - 1, -1, -1): hd[i] *= amp[i]; Q[i] = Q[i + 1] + A(np.sin(hd[i]), np.cos(hd[i])) * GL
            li = li + .16 * smooth(2.4, .6, S_); sway = np.sin(TAU * t); hipx, hipz = Q[0]
            v = pos(neck=np.degrees(PH0) + bend, side=-.10 * np.sin(TAU * (t - .12 * u)) * (1 - u) - np.arcsin(np.clip(hipx * .16, -.5, .5)) * np.sin(PI * u), yaw=hd[0] * (1 - u) ** 2, hip=(hipx, 0, hipz + lead), ground=hd, lift=li, head=(-.12 + .04 * np.sin(TAU * 2 * t), .06 * sway, -.03 * sway), hood=hood, jaw=.06, sac=1.)
            return show(v, Q + A(0, lead))
        return fn, 2 / f
    fn, sec = goer(1.3, 3.0, .32, 1.75, .17, 1.55, .30, A(0, -4, -8, -10, -10, -6, 0, 4, 4)); n_ = round(sec * 30) / 30; fn, _ = goer(1.3 * sec / n_, 3.0, .32, 1.75, .17, 1.55, .30, A(0, -4, -8, -10, -10, -6, 0, 4, 4)); C.bake('walk', fn, n_, fps=60); w_ = 1.3 * sec / n_
    B_ = A(0, -14, -28, -40, -44, -40, -28, -12, 0); fn, sec = goer(4.6, 3.3, .32, 2.15, .28, .60, .05, B_); n_ = round(sec * 30) / 30; fn, _ = goer(4.6 * sec / n_, 3.3, .32, 2.15, .28, .60, .05, B_); C.bake('run', fn, n_, fps=90); sk.meta['speed'] = dict(walk=w_, run=4.6 * sec / n_)

    # ---- spell 1, Vu Khuc Noc Xanh: the head draws back, the hood opens; then it dances a spiral and spits ten times, once every tenth of a second
    BACK = P(neck=(16, 66, 100, 118, 122, 112, 78, 30, -6), hip=HIP - A(0, 0, .25), head=(.02, 0, 0), hood=1.05, sac=1.9, jaw=.05); OUT_ = P(neck=(14, 46, 72, 88, 92, 82, 56, 18, -14), hip=HIP + A(0, 0, .15), head=(-.40, 0, 0), hood=1.0, sac=1.5, jaw=.85); hits = [1.05 + .1 * i for i in range(10)]

    def dance(s, v):
        k = pulse(s, .80, 1.05, 1.95, 2.35); w = 8.3 * (s - 1.05) + .4; big = (.16 + .20 * np.clip((s - 1.05) / .9, 0, 1)) * k; v[J1:J2] += big * 1.25 * np.sin(w - u * .9) * smooth(.05, .8, u); v[:J1] += big * .80 * np.cos(w - u * .9) * smooth(.05, .8, u); v[J2:J3] += .5 * big * np.sin(w) * u; v[-6] += .55 * big * np.sin(w); v[-5] += .8 * big * np.cos(w)
        kick = sum(np.exp(-((s - h_ - .015) / .028) ** 2) for h_ in hits); pre = pulse(s, .95, 1.03, 1.97, 2.05); v[-7] -= .10 * kick; v[-4] += pre * (.30 * kick - .18); v[-2] += pre * (.35 - .6 * kick); v[J1 - 3:J1] -= .10 * kick; return v
    play_('attack1', 3.0, [(0, I0), (.34, P(neck=np.degrees(PH0) + A(0, 6, 8, 8, 6, 4, 0, -6, -10), hood=.7, sac=1.4, head=(-.05, .1, .1))), (.72, BACK), (.88, BACK), (1.05, OUT_), (1.95, OUT_), (2.12, P(neck=np.degrees(PH0) + A(0, -6, -8, -10, -10, -10, -10, -10, -10), head=(-.35, 0, 0), hood=.8, sac=.8, jaw=.25)), (2.55, P(head=(-.16, 0, 0), hood=.5, sac=.9, jaw=.1)), (3.0, I0)], {'strike' + (str(i + 1) if i else ''): h_ for i, h_ in enumerate(hits)}, dance)

    # ---- spell 2, Vong Siet Day Ho: the body leaves its coil, runs round the man in front, and draws the ring tight twice
    LD = 9
    def ring(r):
        """Headings that lead from the hips back, round and forward at its side, then on in the same sense round a ring of radius r."""
        return np.r_[.30, .95, 1.60, 2.25, 2.85, 3.14, 3.14, 3.14, 3.14, PI + GL / r * (np.arange(GN - LD) + .5)]
    def loop_(r, cz, stack, **o):
        """That ring lies cz ahead of him; where the body has gone once round it lies on itself."""
        h_ = ring(r); q = np.r_[np.zeros((1, 2)), np.cumsum(np.stack([-np.sin(h_), -np.cos(h_)], 1) * GL, 0)]; nrm = A(np.cos(h_[LD - 1]), -np.sin(h_[LD - 1])); far = lambda c: np.std(np.linalg.norm(q[LD:] - c, axis=1)); mid = min((q[LD] + nrm * r, q[LD] - nrm * r), key=far); s_ = np.maximum(S_ - LD * GL, 0); over = np.clip((s_ - TAU * r * .90) / (TAU * r * .14), 0, 1); return pos(ground=h_, hip=A(-mid[0], 0, cz - mid[1]), lift=stack * smooth(0, 1, over) * 1.65 * np.interp(np.maximum(S_ - TAU * r, 0), S_, girth(S_)), **o)
    UPN = dict(neck=(20, 62, 90, 106, 108, 96, 68, 24, -14), head=(-.42, 0, 0)); wide_ = loop_(1.95, 3.0, 0., **UPN, hood=.9, sac=1.2, jaw=.15); st1 = loop_(1.25, 3.0, 1., neck=(16, 50, 76, 92, 96, 86, 58, 16, -20), head=(-.55, 0, 0), hood=1., sac=1.2, jaw=.45); ease_ = loop_(1.45, 3.0, 1., **UPN, hood=.9, sac=1.3, jaw=.2); st2 = loop_(.82, 3.0, 1., neck=(12, 40, 64, 80, 84, 74, 44, 4, -28), head=(-.70, 0, 0), hood=1.05, sac=1.4, jaw=.75)
    play_('attack2', 3.1, [(0, I0), (.30, P(neck=(18, 62, 94, 112, 116, 106, 78, 36, 2), hood=.7, head=(-.12, 0, 0))), (.80, wide_), (1.05, st1), (1.16, st1), (1.42, ease_), (1.68, st2), (1.84, st2), (2.30, loop_(1.65, 2.2, 0., **UPN, hood=.6, jaw=.1)), (3.1, I0)], dict(strike=1.05, strike2=1.68))

    # ---- the roar: it rises to its full height, the hood stands open like a window, the mouth looks to the sky
    TALL = P(neck=(24, 72, 96, 98, 94, 92, 90, 84, 66), head=(.95, 0, 0), hood=1.12, sac=1.8, jaw=1.0)
    def shake(s, v): k = pulse(s, .75, .95, 1.9, 2.25); v[J1:J2] += .05 * k * np.sin(s * 24 - u * 3) * u; v[-6] += .12 * k * np.sin(s * 20); v[-5] += .10 * k * np.sin(s * 26); v[-3] += .05 * k * np.sin(s * 40); return v
    play_('howl', 2.9, [(0, I0), (.42, P(neck=np.degrees(PH0) + A(0, -10, -16, -18, -14, -10, -10, -14, -20), head=(-.55, 0, 0), hood=.05, sac=.8)), (.92, TALL), (1.95, TALL), (2.4, P(hood=.7, head=(-.1, 0, 0), jaw=.2)), (2.9, I0)], None, shake)
    play_('hit', .6, [(0, I0), (.13, P(neck=np.degrees(PH0) + A(0, 4, 8, 12, 14, 14, 14, 12, 14), side=LEAN(.20), yaw=LEAN(-.25), head=(.25, -.45, .25), hood=.75, jaw=.55, sac=.7)), (.32, P(neck=np.degrees(PH0) + A(0, 0, 0, 2, 2, 0, -4, -6, -6), side=LEAN(-.05), head=(-.2, .1, 0), hood=.45, jaw=.15)), (.6, I0)])
    # ---- the neck gives way from below and falls to its side, the hood closes, the head comes down last
    FLY = np.linspace(.2, 1.35, NN); LIE = P(neck=(0, 0, 0, 1, 2, 4, 6, 6, 3), yaw=FLY, side=np.linspace(.0, .5, NN), head=(.04, 1.5, .8), hood=-.12, sac=.45, jaw=.26, tongue=.7); LIE[J3 + 1] = .0
    play_('die', 3.0, [(0, I0), (.26, P(neck=np.degrees(PH0) + A(4, 10, 14, 14, 10, 4, 0, 4, 20), side=LEAN(-.15), head=(.7, -.2, -.2), hood=1.1, jaw=.95, sac=1.4)), (.85, P(neck=(10, 40, 72, 98, 112, 110, 86, 40, -10), side=LEAN(.20), yaw=FLY * .25, head=(-.5, .4, .3), hood=.6, jaw=.6, sac=.8)), (1.35, P(neck=(4, 20, 40, 56, 62, 54, 30, 0, -24), side=np.linspace(0, .35, NN), yaw=FLY * .7, head=(-.6, 1., .6), hood=.3, jaw=.5, sac=.6)), (1.72, LIE), (1.90, P(neck=(1, 2, 2, 2, 3, 5, 7, 8, 6), yaw=FLY, side=np.linspace(.0, .5, NN), head=(.12, 1.5, .8), hood=-.10, sac=.45, jaw=.34, tongue=.7)), (2.1, LIE), (3.0, LIE)])
    lights = [dict(bone='tui1', off=[0, 0, .1], col='7dff5a', range=3.6, power=.9)]
    return finish('trum_04', sk, M, C, ('123238', '2f7263', '8d8a63', '4d5f2b', '7dff5a', 'c3c79c'), sk.meta['speed'], 4.0, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.5, feet=['duoi%d' % i for i in range(8, 20)]))
