"""Boss 4, the Serpent of the Deep: it lay coiled round the bell rope of the marsh chapel. When the rope was cut it sank with the chapel and drank the silence of the bell.
The rope is still wound round its throat, the cracked bell hangs there, and behind its head opens a hood of fins like a window of green glass.
It goes as sidewinders go: the parts of the belly that touch the ground lie still, the arcs between them are carried forward."""
import copy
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


def serpent(name, rage=False):
    """The whole boss. rage: her second body, put in place of the first at the burst of 'phase'; the same bones (and some more) and moves."""
    sk = Skel(); N, B = rest_(); H0 = N[-1]; g = np.random.default_rng(4); sk.add('goc', None, (0, 0, 0)); sk.add('hips', 'goc', B[0], B[1], .3)
    for i in range(1, GN): sk.add('duoi%d' % i, 'goc', B[i], B[i + 1], .2)      # each on the still root: small errors do not add up along nine metres
    for i in range(NN): sk.add('co%d' % i, 'hips' if i == 0 else 'co%d' % (i - 1), N[i], N[i + 1], .2)
    sk.add('head', 'co%d' % (NN - 1), H0, H0 + A(0, 0, 1), .2); sk.add('jaw', 'head', H0 + A(0, -.075, .08), H0 + A(0, -.1, .95), .1); M = Model(sk)
    # ---- the long body: one skin from the neck to the tip of the tail
    path = np.r_[N[::-1], B[1:]]; m = 900; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; sp = PchipInterpolator(L, path); s = np.linspace(0, L[-1], m); P = sp(s); s = s - NN * NL; T = -unit(np.gradient(P, axis=0)); D = np.stack([0 * s, T[:, 2], -T[:, 1]], 1); r = girth(s); n = 76; a = np.arange(n + 1) / n * TAU; ca, sa = np.cos(a), np.sin(a)
    prof = np.where(ca < -.80, -.80 - .02 * np.abs(sa), ca)      # a flat belly; at the back a low ridge
    belly = smooth(-.38, -.62, ca)[None]; ss = s[:, None]; row = np.abs(((ss / .105) % 1) - .5) * 2; dia = np.abs(np.sin((a[None] * 11 + ss * 21) * 1.)) * np.abs(np.sin(a[None] * 11 - ss * 21)); bump = (1 - belly) * dia * .013 * (r[:, None] / .35) + belly * smooth(1, .55, row) * .010
    rr = r[:, None] * (1 + .10 * np.maximum(ca, 0)[None] ** 6) + bump; V = P[:, None] + rr[..., None] * (prof[None, :, None] * D[:, None] + 1.04 * sa[None, :, None] * A(1, 0, 0)); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); k = (i * (n + 1) + j).ravel(); F = np.concatenate([np.stack([k, k + 1, k + n + 1], 1), np.stack([k + 1, k + n + 2, k + n + 1], 1)]); body = wind(Part(V.reshape(-1, 3), F, normals(V.reshape(-1, 3), F), uv=np.stack([(ss + 0 * a[None]).ravel() * 1.4, np.tile(a, m) * .35], 1), stuff=SKIN))
    q = np.repeat(s, n + 1); up_ = np.tile(ca, m); w = fbm(body.v, 1.6); stripe = smooth(.30, .70, .5 + .5 * np.sin(q * 5.2 + 1.4 * np.sin(q * 1.7)) + (w - .5) * .9); col = mix(SEA * .95, TEAL, np.clip(smooth(-.2, .75, up_) * .7 + stripe * .55, 0, 1)[:, None]); col = mix(col, PALE, (smooth(-.40, -.66, up_))[:, None]); col = col * (.70 + .38 * dia.reshape(-1) + .10 * w)[:, None]; col = mix(col, WEED * .8, (.55 * smooth(.56, .70, fbm(body.v + 9, 2.4)) * smooth(.1, .8, up_))[:, None]); body.col = np.clip(col, 0, 1); body.edge[:] = dia.reshape(-1) * .22
    if rage:      # the green water shows through the torn hide
        cr = smooth(.030, .008, np.abs(fbm(body.v + 5, 2.3) - .5)) * smooth(.50, .60, fbm(body.v + 21, .9)) * smooth(-.7, -.2, up_); body.col = body.col * .62 * (1 - cr)[:, None] + VENOM * .8 * cr[:, None]; body.glow = np.maximum(body.glow, .75 * cr)

    def held(p, s_):      # skin and all that grows on it goes with the two nearest joints
        W = np.zeros((len(p.v), len(sk.names))); s_ = np.broadcast_to(np.asarray(s_, float), (len(p.v),)); names = ['co%d' % i for i in range(NN)][::-1] + ['hips'] + ['duoi%d' % i for i in range(1, GN)]; mid = np.r_[-(np.arange(NN)[::-1] + .5) * NL, (np.arange(GN) + .5) * GL]; ids = [sk.i(e) for e in names]; ids[NN] = sk.i('hips'); x = np.clip(np.interp(s_, mid, np.arange(len(mid))), 0, len(mid) - 1.001); i0 = x.astype(int); f = x - i0; f = f * f * (3 - 2 * f); ids = np.array(ids); z = np.arange(len(x)); W[z, ids[i0]] += 1 - f; W[z, ids[i0 + 1]] += f; return W
    W = held(body, q); top = smooth(-NN * NL + .16, -NN * NL - .0, q)[:, None]; hw = 0 * W; hw[:, sk.i('head')] = 1; M.add(body, w=W * (1 - top) + hw * top)
    at = lambda s_: (sp(s_ + NN * NL), -unit(sp(s_ + NN * NL + .01) - sp(s_ + NN * NL - .01))); dors = lambda t_: A(0, t_[2], -t_[1])
    # ---- keeled plates down its back, a torn sail on the tail, lights along the flanks
    pl = []; ps = []
    for i, s_ in enumerate(np.arange(-4.1, 8.9, .150)):
        o, t_ = at(s_); d = dors(t_); r_ = girth(s_)
        for e in (1, -1, 0) if i % 2 else (1, -1):
            b = e * .42 if e else 0; z_ = .62 * r_ * (1.15 if not e else .85); c_ = o + r_ * 1.0 * (np.cos(b) * d + 1.04 * np.sin(b) * A(1, 0, 0)); nn = unit(np.cos(b) * d + np.sin(b) * A(1, 0, 0)); out = nn * z_ * ((1.75 if rage else .42) if not e else (.55 if rage else .20)); y = np.linspace(-1, 1, 3)[:, None]; side = np.cross(t_, nn); lane = np.linspace(-.62, .75, 5); wd = np.array([.15, .42, .46, .30, .03]) * z_; G = np.stack([c_ - t_ * l_ * z_ + side * y[:, 0][:, None] * w_ + nn * ((1 - np.abs(y)) * .20 * z_ + .012) + out * max(l_ + .2, 0) ** 1.3 for l_, w_ in zip(lane, wd)]); p = sheet(G, .010, nn, stuff=BONE, col=mix((TEAL * .8 if rage else TEAL * 1.5), C_('87a07a'), g.random() * .45)); pl.append(p); ps.append(np.full(len(p.v), s_))
    p = join(pl); M.add(p, w=held(p, np.concatenate(ps)))
    sp_ = np.arange(5.4, 9.55, .26); hgt = (.95 if rage else .52) * np.sin(PI * np.clip((sp_ - 5.1) / 4.9, 0, 1)) ** .6 * (1 + .12 * np.sin(np.arange(len(sp_)) * 2.3)); rib = []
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
    c = Clay((-.44, -.34, -.34), (.44, .46, 1.22), .0065); c.path([(0, 0, -.22), (0, .055, .10), (0, .045, .42), (0, .000, .78), (0, -.030, 1.02)], [.225, .270, .225, .150, .105], .05, flat=(1.10, .82, 1)); c.ball((.165, .015, .02), (.150, .165, .240), .06, sym=True); c.path([(.075, .20, .02), (.165, .205, .30), (.115, .120, .62), (.05, .075, .93)], [.045, .060, .038, .024], .035, sym=True); c.path([(.21, -.055, .05), (.185, -.060, .45), (.105, -.075, .88), (0, -.085, 1.06)], [.05, .042, .034, .034], .03, sym=True); c.ball((.050, .055, .985), (.040, .032, .050), .025, sym=True); c.ball((.056, .070, 1.030), (.016, .014, .030), .006, '-', sym=True); c.ball((.215, .085, .335), (.055, .058, .085), .02, '-', sym=True)
    X, Y, Z = c.grid(); c.d = np.maximum(c.d, np.float32(np.where(Z > .02, -.085 - Y, -9.))); mouth = c.like(); c.path([(0, -.13, .12), (0, -.13, .55), (0, -.12, .90)], [.115, .100, .055], .012, '-'); c.bend(lambda p: (noise(p, 24.) - .5) * .012 - (np.abs(noise(p, 11.) - .5) < .07) * .006 - .007 * smooth(.30, .10, np.abs(np.sin(p[:, 0] * 58 + p[:, 2] * 40) * np.sin(p[:, 0] * 58 - p[:, 2] * 40))) * (p[:, 1] > -.03), .03); p = c.part(34000, stuff=SKIN); v = p.v; inside = smooth(-.055, -.080, v[:, 1]) * (v[:, 2] > .04) * (np.abs(v[:, 0]) < .16); w = fbm(v, 6.); p.col = mix(mix(SEA, TEAL, smooth(-.02, .16, v[:, 1] + (w - .5) * .2)[:, None]), PALE * .9, smooth(.02, -.08, v[:, 1])[:, None]) * (.72 + .5 * w)[:, None]; p.col = mix(p.col, C_('5c1f2c'), inside[:, None]); p.edge[:] = smooth(.55, .75, noise(v, 24.)) * .3; M.add(p.map(None, H0), 'head', soft=0)
    c = Clay((-.40, -.42, -.24), (.40, .10, 1.14), .0070); c.path([(0, -.120, -.05), (0, -.165, .35), (0, -.150, .72), (0, -.115, .98)], [.165, .165, .115, .070], .05, flat=(1.18, .62, 1)); c.ball((.17, -.100, .04), (.085, .085, .12), .04, sym=True); c.cone((0, -.17, .93), (0, -.29, 1.04), .038, .006, .03); Y = c.grid()[1]; c.d = np.maximum(c.d, np.float32(Y + .092)); c.path([(0, -.085, .12), (0, -.085, .85)], [.100, .050], .012, '-'); p = c.part(16000, stuff=SKIN); v = p.v; p.col = mix(PALE * .85, SEA, smooth(-.17, -.10, v[:, 1])[:, None]) * (.75 + .45 * fbm(v, 7.))[:, None]; p.col = mix(p.col, C_('6b2433'), (smooth(-.105, -.096, v[:, 1]) * (np.abs(v[:, 0]) < .14) * (v[:, 2] > .05))[:, None]); M.add(p.map(None, H0), 'jaw', soft=0)
    tooth = lambda o, d, L_, r_, b=0.: horn([A(*o), A(*o) + unit(A(*d)) * L_ * .55 + A(0, 0, b * .3), A(*o) + unit(A(*d)) * L_ + A(0, 0, -b)], r_, 9, 7, col=C_('e9e3c4'), slot=0); up1 = []; lo1 = []
    for e in (1, -1): up1 += [tooth((e * .080, -.075, .86), (e * .06, -1, .22), .33, .030, .10), tooth((e * .125, -.080, .70), (e * .1, -1, .1), .15, .018, .03)] + [tooth((e * (.200 - .045 * i), -.085, .22 + .13 * i), (e * .12, -1, .05), .085, .014, .02) for i in range(4)]; lo1 += [tooth((e * .055, -.100, .93), (e * .1, 1, .12), .14, .018, .03)] + [tooth((e * (.165 - .022 * i), -.105, .24 + .115 * i), (e * .15, 1, .02), .080, .013, .015) for i in range(6)]
    M.add(join(up1).map(None, H0), 'head', soft=0); M.add(join(lo1).map(None, H0), 'jaw', soft=0)
    hk = (1.75, 1.7, 2.0, 1.8) if rage else (1, 1, 1, 1); big = lambda k_, q_: [tuple(A(*q_[0]) + (A(*w_) - A(*q_[0])) * k_ + (A(0, .10 * j_ * j_, 0) if rage else 0)) for j_, w_ in enumerate(q_)]
    for e in (1, -1): M.add(eye_(H0 + A(e * .200, .088, .345), .074, (e * .88, .20, .46), 'b9ff4a', .9, 0), 'head', soft=0); M.add(join([horn(big(hk[0], [(e * .15, .19, .12), (e * .27, .34, -.12), (e * .30, .62, -.40)]), .058, 14, 9, .06, C_('8d8a63'), 0), horn(big(hk[1], [(e * .21, .10, .02), (e * .40, .16, -.20), (e * .52, .30, -.48)]), .048, 13, 9, .06, C_('8d8a63'), 0), horn(big(hk[2], [(e * .12, .235, .30), (e * .16, .33, .20), (e * .15, .42, .04)]), .030, 9, 7, .05, C_('8d8a63'), 0), horn(big(hk[3], [(e * .235, -.02, .02), (e * .36, -.05, -.10), (e * .44, -.03, -.27)]), .034, 9, 7, .05, C_('8d8a63'), 0)]).map(None, H0), 'head', soft=0)
    # tongue, and barbels that swing under the chin
    sk.add('luoi1', 'jaw', H0 + A(0, -.098, .45), H0 + A(0, -.098, .80), .02); sk.add('luoi2', 'luoi1', H0 + A(0, -.098, .72), H0 + A(0, -.098, 1.), .02); pad(sk, M); p = join([tube(np.stack([0 * a_, -.098 + 0 * a_, a_], 1), np.stack([np.full(7, .022), np.full(7, .008)], 1), 6, ref=(1, 0, 0), stuff=SKIN, col=C_('a01f4a')) for a_ in [np.linspace(.28, .80, 7)]] + [tube(curve([(0, -.098, .79), (e * .02, -.098, .87), (e * .055, -.085, .98)], 6), np.linspace(.013, .003, 6), 5, stuff=SKIN, col=C_('a01f4a')) for e in (1, -1)]).map(None, H0); W = np.zeros((len(p.v), len(sk.names))); f = smooth(.62, .82, p.v[:, 2] - H0[2]); W[:, sk.i('luoi1')] = 1 - f; W[:, sk.i('luoi2')] = f; M.add(p, w=W)
    for i, (x, z, L_) in enumerate(((.10, .78, .75), (-.10, .78, .82), (.17, .45, .60), (-.17, .45, .55), (.0, .92, .50))): o = H0 + A(x, -.17, z); pts = [o, o + A(x * .5, -L_ * .33, .02), o + A(x * .8, -L_ * .66, -.02), o + A(x, -L_, -.05)]; ch = sk.chain('rau%d_' % i, 'jaw', pts, .02, stiff=3.0, drag=.55, grav=.6, kind='hair'); pad(sk, M); p = tube(curve(pts, 12), np.linspace(.022, .004, 12), 6, stuff=SKIN, col=mix(SEA, C_('a8d86a'), .4)); M.add(p, w=along(sk, p, ch, np.clip((o[1] - p.v[:, 1]) / L_, 0, 1), 'jaw'))
    # ---- the hood: seven long spines on each side of the throat with a skin between them, each on its own joint so that it can open
    HS = np.linspace(-2.14, -4.38, 8); HL = np.array([.38, .72, 1.02, 1.22, 1.30, 1.24, 1.08, .80])
    for S, e in (('L', 1), ('R', -1)):
        ribs = []
        for i, (s_, L_) in enumerate(zip(HS, HL)):
            o, t_ = at(s_); d = dors(t_); u_ = t_ * (-.55 + .19 * i) ; dr = unit(A(e, 0, 0) * .90 + d * .38 + u_); root = o + (A(e, 0, 0) * .80 + d * .45) * girth(s_); b_ = min(int(-s_ / NL), NN - 1); sk.add('mang%d%s' % (i, S), 'co%d' % b_, root, root + dr * L_, .02); sk.add('mang%db%s' % (i, S), 'mang%d%s' % (i, S), root + dr * L_ * .55 + d * .048 * L_ + t_ * .03 * L_, root + dr * L_, .02); t2 = np.linspace(0, 1, 9)[:, None]; ribs.append(root + dr * L_ * t2 + d * .16 * L_ * t2 ** 2 + t_ * .10 * L_ * t2 ** 2)
        pad(sk, M); ribs_ = [curve(q_, 13) for q_ in ribs]; G, us, v = web(ribs_, np.arange(8.), .20, .10, 7 + e, 9)
        pane = lambda U, Q, v_: mix(mix(C_('12403f'), C_('2f8f78'), smooth(.05, .45, Q)[:, None]), C_('d4f06a'), (smooth(.50, .72, Q) * smooth(.98, .80, Q) * smooth(.12, .30, np.abs(U % 1 - .5) * -1 + .5) * .95)[:, None]) * (.80 + .35 * fbm(v_, 6.))[:, None]
        p, U, Q = skin_(G, us, v, pane, .008); p.glow = np.maximum(p.glow, 0); W = np.zeros((len(p.v), len(sk.names))); i0 = np.clip(U.astype(int), 0, 6); f = U - i0; f = f * f * (3 - 2 * f); z = np.arange(len(U)); ids = np.array([sk.i('mang%d%s' % (i, S)) for i in range(8)]); k_ = smooth(.40, .72, Q); np.add.at(W, (z, ids[i0]), (1 - f) * (1 - k_)); np.add.at(W, (z, ids[i0 + 1]), f * (1 - k_)); np.add.at(W, (z, ids[i0] + 1), (1 - f) * k_); np.add.at(W, (z, ids[i0 + 1] + 1), f * k_); M.add(p, w=W)
        for i in range(8):
            q_ = tube(curve(ribs[i], 17), np.linspace(.036, .007, 17) * (1 + .12 * (np.arange(17) % 4 == 0)), 9, stuff=BONE, col=C_('a39b6c')); h_ = (q_.v - ribs[i][0]) @ unit(ribs[i][-1] - ribs[i][0]) / np.linalg.norm(ribs[i][-1] - ribs[i][0]); W = np.zeros((len(q_.v), len(sk.names))); W[:, sk.i('mang%d%s' % (i, S))] = 1 - smooth(.40, .72, h_); W[:, sk.i('mang%db%s' % (i, S))] = smooth(.40, .72, h_); M.add(q_, w=W); M.add(_orb(ribs[i][-1], .030, 10, (1, 1, 1), stuff=GLOW, col=VENOM, glow=.9), 'mang%db%s' % (i, S), soft=0)
    if rage:      # a second hood breaks open behind the first: longer, torn, reaching over her head like a crown
        H2 = np.linspace(-1.75, -4.42, 8); L2 = np.array([.95, 1.45, 1.85, 2.10, 2.20, 2.10, 1.85, 1.45])
        for S, e in (('L', 1), ('R', -1)):
            ribs = []
            for i, (s_, L_) in enumerate(zip(H2, L2)):
                o, t_ = at(s_); d = dors(t_); dr = unit(A(e, 0, 0) * .78 + d * .60 + t_ * (-.62 + .235 * i)); root = o + (A(e, 0, 0) * .55 + d * .72) * girth(s_); b_ = min(int(-s_ / NL), NN - 1); mid_ = root + dr * L_ * .5; sk.add('quat%d%s' % (i, S), 'co%d' % b_, root, root + dr * L_, .02); sk.add('quat%db%s' % (i, S), 'quat%d%s' % (i, S), mid_ + d * .045 * L_, root + dr * L_, .02); t2 = np.linspace(0, 1, 13)[:, None]; ribs.append(root + dr * L_ * t2 + d * .18 * L_ * t2 ** 2 + t_ * .10 * L_ * t2 ** 2)
            pad(sk, M); G, us, v = web(ribs, np.arange(8.), .30, .34, 17 + e, 9); ids = np.array([sk.i('quat%d%s' % (i, S)) for i in range(8)]); assert (np.array([sk.i('quat%db%s' % (i, S)) for i in range(8)]) == ids + 1).all()
            pane2 = lambda U, Q, v_: mix(mix(C_('0a2226'), C_('14594f'), smooth(.10, .60, Q)[:, None]), C_('86f04a'), (smooth(.72, .97, Q) * .9 + .8 * smooth(.035, .010, np.abs(fbm(v_ + 3, 3.1) - .5)) * smooth(.2, .5, Q)).clip(0, 1)[:, None]) * (.75 + .4 * fbm(v_, 6.))[:, None]
            p, U, Q = skin_(G, us, v, pane2, .009); p.glow = np.maximum(p.glow, .55 * smooth(.80, 1., Q)); W = np.zeros((len(p.v), len(sk.names))); i0 = np.clip(U.astype(int), 0, 6); f = U - i0; f = f * f * (3 - 2 * f); z = np.arange(len(U)); k_ = smooth(.36, .66, Q)
            for a_, b_, c_ in ((ids[i0], 1 - f, 0), (ids[i0 + 1], f, 0)): np.add.at(W, (z, a_), b_ * (1 - k_)); np.add.at(W, (z, a_ + 1), b_ * k_)
            M.add(p, w=W)
            for i in range(8):
                q_ = tube(curve(ribs[i], 21), np.linspace(.046, .008, 21) * (1 + .14 * (np.arange(21) % 4 == 0)), 9, stuff=BONE, col=C_('6f6a4c')); L_ = np.linalg.norm(ribs[i][-1] - ribs[i][0]); h_ = (q_.v - ribs[i][0]) @ unit(ribs[i][-1] - ribs[i][0]) / L_; W = np.zeros((len(q_.v), len(sk.names))); W[:, ids[i]] = 1 - smooth(.36, .66, h_); W[:, ids[i] + 1] = smooth(.36, .66, h_); M.add(q_, w=W); M.add(horn([ribs[i][-1] - unit(ribs[i][-1] - ribs[i][-2]) * .05, ribs[i][-1] + unit(ribs[i][-1] - ribs[i][-2]) * .16], .026, 5, 8, col=VENOM, slot=0, stuff=GLOW, glow=.8), 'quat%db%s' % (i, S), soft=0)
    # venom sacs that swell under the throat
    for i, s_ in enumerate((-4.05, -3.72, -3.36)):
        o, t_ = at(s_); d = dors(t_); nm = 'tui%d' % i; c_ = o - d * girth(s_) * .78; sk.add(nm, 'co%d' % min(int(-s_ / NL), NN - 1), c_, None, .05); pad(sk, M)
        for e in (1, -1): M.add(_orb(c_ + A(e * .085, 0, 0), .098 - .012 * i, 14, (1, 1.15, .9), stuff=GLOW, col=mix(VENOM, C_('2f8a3a'), .35), glow=.55), nm, soft=0)
    # ---- the bell rope, three times round the neck, and the cracked bell of the drowned chapel
    q = np.linspace(0, 1, 90); s_ = -1.98 + .44 * q; o = np.array([at(e)[0] for e in s_]); t_ = np.array([at(e)[1] for e in s_]); d = np.stack([0 * q, t_[:, 2], -t_[:, 1]], 1); w = q * TAU * 3 + PI; r_ = girth(s_) * 1.0 + .036; R_ = o + r_[:, None] * (np.maximum(np.cos(w), -.86)[:, None] * d + 1.05 * np.sin(w)[:, None] * A(1, 0, 0)); p = tube(R_, .040, 8, stuff=CLOTH, col=C_('8d7a4e'), shape=lambda b: 1 + .10 * np.cos(3 * b)); p.col = p.col * (.7 + .5 * (np.sin(np.arange(len(p.v)) * .9) > 0))[:, None]; M.add(p, w=held(p, np.repeat(s_, len(p.v) // 90 + 1)[:len(p.v)]))
    o, t_ = at(-1.90); top = o - dors(t_) * (girth(-1.90) + .07); sprg = dict(stiff=3.2, drag=.62, grav=2.6) if rage else dict(stiff=3.2, drag=.50, grav=2.6); be = bell(2.5, 0, C_('5f8f7c')); be.col = mix(be.col * (.55 + .7 * fbm(be.v, 5.))[:, None], C_('b0793a'), (smooth(.56, .70, fbm(be.v + 3, 4.)) * .8)[:, None]); crack_ = tube(curve([(.04, -.45, .228), (.02, -.38, .212), (.04, -.31, .162), (.01, -.23, .140)], 9), np.linspace(.012, .003, 9), 5, stuff=GLOW, col=VENOM, glow=.8); 
    if rage:      # the bell has grown with what it drank and is split from lip to crown: two halves hang apart and the drowned light stands between them
        R_ = .37; bb = lathe([(q_[0] * R_, q_[1] * R_) for q_ in ((.02, 0), (.22, -.03), (.44, -.16), (.56, -.42), (.60, -.80), (.66, -1.15), (.80, -1.48), (1.02, -1.75), (1.05, -1.84), (.96, -1.86), (.70, -1.50), (.54, -1.10), (.46, -.60), (.30, -.25), (0, -.18))], 56, stuff=METAL, slot=3, col=C_('4c6f62'), edge=.35); bb.col = mix(bb.col * (.5 + .8 * fbm(bb.v, 7.))[:, None], C_('b0793a'), (smooth(.55, .70, fbm(bb.v + 3, 6.)) * .8)[:, None]); halves = []
        for e in (1, -1): h_ = copy.deepcopy(bb); m_ = bb.v[bb.f].mean(1); keep = e * (m_[:, 0] - .045 * np.sin(m_[:, 1] * 23) - .030 * np.sin(m_[:, 1] * 57 + 1)) > .012; h_.f = bb.f[keep]; halves.append(h_.map(rot((0, 0, 1), e * .17), (0, 0, 0)))
        be = join(halves + [tube([[np.cos(a_) * .10, .06 + np.sin(a_) * .10, 0] for a_ in np.linspace(0, TAU, 14)], .025, 8, closed=False, stuff=METAL, slot=3, col=C_('4c6f62')), _orb((0, -.36, 0), .125, 14, (1, 1.7, 1), stuff=GLOW, col=VENOM, glow=.9), _orb((0, -.72, 0), .075, 12, (1, 1, 1), stuff=METAL, slot=3, col=C_('3a4c44'))]); crack_ = join([tube(curve([(e * .03, -.30, .235), (e * .06, -.42, .245), (e * .13, -.50, .24)], 7), np.linspace(.010, .003, 7), 5, stuff=GLOW, col=VENOM, glow=.8).map(rot((0, 0, 1), e * .17), (0, 0, 0)) for e in (1, -1)])
    hung(sk, M, 'chuong', 'co3', top, .20, join([be, crack_]), 2, lambda a_, b_: (lambda t_: (t_, np.clip((a_ - t_.v) @ unit(a_ - b_) / .20, 0, 1)))(tube([a_, a_ * .5 + b_ * .5, b_], .032, 7, stuff=CLOTH, col=C_('8d7a4e'))), sprg)
    sk.springs[-1].update(kind='hair', r=.36 if rage else .20); sk.shield('goc', (0, -30, -1), (0, -30, 1), 30.03)      # the ground: bell, weed and barbels lie on it when she has fallen
    # ---- weed of the marsh hanging from its back and horns
    for i, (s_, e, L_) in enumerate(((-3.0, 1, .8), (-2.4, -1, .9), (-1.2, 1, .7), (-.9, -1, .75), (-3.6, -1, .6))): o, t_ = at(s_); d = dors(t_); r0 = o + (d * .5 + A(e, 0, 0) * .85) * girth(s_); ribbon(sk, M, 'reu%d_' % i, 'co%d' % min(int(-s_ / NL), NN - 1), [r0, r0 + A(e * .10, -L_ * .33, -.05), r0 + A(e * .12, -L_ * .66, -.05), r0 + A(e * .12, -L_, -.04)], .055, .006, WEED * g.uniform(.8, 1.25), 0, SKIN, (.2, 0, 1), 14, .5, .02, .15, spring=dict(stiff=2.4, drag=.50, grav=.6), seed=i)
    return motion(sk, M, name, rage)


@boss
def trum_04(): return serpent('trum_04')


@boss
def trum_04_2(): return serpent('trum_04_2', True)


C_ = hexc
def mix(a, b, k): return A(a) * (1 - k) + A(b) * k if not np.ndim(a) else np.asarray(a) * (1 - k) + np.asarray(b) * k


def spiral(r0, r1, sgn=1, lead=0.): """Headings of the body lying in a coil that opens outwards."""; r = np.linspace(r0, r1, GN); return sgn * (np.cumsum(GL / r) - GL / r[0] * .5) + lead


def pos(neck=None, side=0., yaw=0., hip=(0, 0, 0), ground=None, lift=0., head=(0, 0, 0), jaw=.0, hood=.35, sac=1., tongue=0., tone=0.):
    """One pose as a row of numbers. neck: how steep each joint of the neck stands (degrees); side: how far each leans over; yaw: where each looks; ground: headings of the body; lift: height over the ground."""
    f = lambda v, n: np.broadcast_to(np.asarray(v, float), (n,)); return np.r_[np.radians(f(np.degrees(PH0) if neck is None else neck, NN)), f(side, NN), f(yaw, NN), hip, f(0. if ground is None else ground, GN), f(lift, GN + 1), head, jaw, hood, sac, tongue]


def motion(sk, M, name='trum_04', rage=False):
    C = Clips(sk); now = {'t': 0., 'lie': 0.}; R0n = [turnof(0, f) for f in PH0]; d0 = np.diff(LOWY); R0g = [turnof(0, -np.arcsin(e / GL)) for e in d0]; J1, J2, J3 = NN, 2 * NN, 3 * NN

    def show(v, flat=None):
        """flat: places of the body on the ground (x, z), when the going gives them itself."""
        p = Pose(sk); ph, la, ps = v[:J1], v[J1:J2], v[J2:J3]; hip = v[J3:J3 + 3]; ga = v[J3 + 3:J3 + 3 + GN]; li = v[J3 + 3 + GN:J3 + 4 + 2 * GN]; hy, hyaw, hr, jaw, hood, sac, ton = v[-7:]; y = LOWY + li; dy = np.clip(np.diff(y), -GL * .9, GL * .9); o = A(hip[0], y[0] + hip[1], hip[2])
        for i in range(GN):
            f = turnof(ga[i], -np.arcsin((dy[i] if flat is None or i < 6 else d0[i]) / GL)); b = 'hips' if i == 0 else 'duoi%d' % i; p.R[b] = f @ R0g[i].T; o = o if flat is None else A(flat[i][0], y[i] + hip[1], flat[i][1]); p.move(b, *(o - sk.at(b))); o = o - f[:, 2] * GL
        G = p.R['hips']
        for i in range(NN): Gi = turnof(ps[i], ph[i], la[i]) @ R0n[i].T; p.R['co%d' % i] = G.T @ Gi; G = Gi
        p.R['head'] = G.T @ turnof(hyaw, hy, hr); p.turn('jaw', jaw); p.turn('luoi1', -.15 * ton); p.move('luoi1', 0, 0, .42 * ton); p.turn('luoi2', .5 * ton * np.sin(ton * 9))
        for S, e in (('L', 1), ('R', -1)):
            h2 = min(hood + .35 * smooth(-.05, .35, hood), 1.05)
            for i in range(8 if rage else 0): p.R['quat%d%s' % (i, S)] = rot((0, sk_t2[i][1], sk_t2[i][2]), e * .74 * (1 - h2)); p.turn('quat%db%s' % (i, S), .10 * np.sin(now['t'] * 3.9 - i * .6 + .8), 0, e * (.26 * (1 - h2) + .10 * np.sin(now['t'] * 3.3 - i * .5)) * np.clip(hood * 1.5, 0, 1))
            for i in range(8): sh = 1 - hood; p.R['mang%d%s' % (i, S)] = rot((0, sk_t[i][1], sk_t[i][2]), e * 1.02 * sh); p.turn('mang%db%s' % (i, S), .07 * np.sin(now['t'] * 5.2 - i * .7), 0, e * (.30 * sh + .10 * np.sin(now['t'] * 4.1 - i * .5)) * np.clip(hood * 1.5, 0, 1))      # folded back along the neck; the ends of the spines play in a wave
        for i in range(3): dd = sk_d[i]; p.move('tui%d' % i, *(-dd * .075 * (sac - 1)))
        if now['lie'] > 0:      # what hangs from her lies down beside her on the ground
            for b in ['chuong1'] + ['rau%d_1' % i for i in range(5)] + ['reu%d_1' % i for i in range(5)]:
                Ru, _ = p.up(b); d_ = Ru @ A(0, -1, 0); to = unit(unit(d_ * A(1, 0, 1) + A(.02, 0, 0)) + A(0, 2.7 if b == 'chuong1' else 1.0 if b[:3] == 'rau' else .70, 0)); ax = np.cross(d_, to); an_ = np.arctan2(np.linalg.norm(ax), d_ @ to); p.R[b] = Ru.T @ rot(unit(ax), an_ * now['lie']) @ Ru
        return p
    N, _ = rest_(); T = [unit(N[min(int(-s_ / NL), NN - 1) + 1] - N[min(int(-s_ / NL), NN - 1)]) for s_ in np.linspace(-2.14, -4.38, 8)]; sk_t = T; sk_t2 = [unit(N[min(int(-s_ / NL), NN - 1) + 1] - N[min(int(-s_ / NL), NN - 1)]) for s_ in np.linspace(-1.75, -4.42, 8)]; sk_d = [A(0, t_[2], -t_[1]) for t_ in (unit(N[i + 1] - N[i]) for i in (8, 7, 6))]
    COIL = spiral(.80, 1.62); q = np.cumsum(np.stack([-np.sin(COIL), -np.cos(COIL)], 1) * GL, 0); cen = q.mean(0); HIP = A(-cen[0], 0, -cen[1] - .1)
    st = lambda *d: np.degrees(PH0) + A(*d) if len(d) == NN else np.degrees(PH0)
    BASE = dict(ground=COIL, hip=HIP); P = lambda **o: pos(**{**BASE, **o}); u = np.arange(NN) / (NN - 1.); LEAN = lambda x, pw=1.: x * smooth(-.1, .7, u) ** pw
    def play_(name, secs, keys, marks=None, extra=None):
        TT = [t for t, _ in keys]; K = [v for _, v in keys]
        def fn(t):
            now['t'] = t * secs; now['lie'] = 0.; v = kf(t * secs, TT, K).copy(); v = extra(t * secs, v) if extra else v; return show(v)
        C.bake(name, fn, secs, False, marks=marks)
    I0 = P(head=(-.10, 0, 0))

    def idle(t):
        now['t'] = t * 6 * TAU / 5.2 * 5 / 6; b = wave(t); w = lambda n, d: np.sin(TAU * (t * n - u * d)); v = P(neck=np.degrees(PH0) + 3.0 * w(1, .5), side=.085 * w(1, .35) * u, yaw=.10 * wave(t, 1, .2) * u, head=(-.10 + .04 * b, .16 * wave(t, 1, .3), .05 * wave(t, 1, .1)), hood=.35 + .10 * wave(t, 2, .1), sac=1 + .25 * b, jaw=.03 + .10 * pulse(t, .58, .62, .72, .78), tongue=pulse(t, .60, .64, .66, .72) + pulse(t, .72, .75, .77, .82) * .8)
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
    exec_greats(**locals())
    lights = [dict(bone='tui1', off=[0, 0, .1], col='7dff5a', range=3.6, power=.9)] + ([dict(bone='tui0', off=[0, -.2, .3], col='7dff5a', range=5.0, power=1.3)] if rage else [])
    return finish(name, sk, M, C, ('123238', '2f7263', '8d8a63', '4d5f2b', '7dff5a', 'c3c79c'), sk.meta['speed'], 4.0, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.5, feet=['duoi%d' % i for i in range(8, 20)]))


def exec_greats(C, P, play_, show, now, I0, TALL, BACK, HIP, COIL, LEAN, u, st, shake, J1, J2, J3, **_):
    """Spells 3 to 8, the change to the second act, and the death."""
    W = 1.05; mk = lambda ts: {'strike' + (str(i + 1) if i else ''): round(float(x), 3) for i, x in enumerate(ts)}; NK = np.degrees(PH0); hp = lambda *d: HIP + A(*d); bump = lambda s, ts, w=.05: sum(np.exp(-((s - x) / w) ** 2) for x in ts)
    IY, IH, IR, IJ, IM, IS, IT = range(-7, 0)      # head up, head aside, head leaning, jaw, hood, sacs, tongue

    # ---- 3, the tail goes right round, and right round again the other way: she spins on her coil with nine metres of body behind her
    r_ = np.linspace(.62, 1.05, 11); tail_ = lambda trail: np.r_[np.cumsum(GL / r_) - GL / r_[0] * .5, np.zeros(GN - 11)] + np.r_[np.zeros(11), (GL / r_).sum() - GL / r_[0] * .5 + trail * np.linspace(0, 1, GN - 11) ** 1.2]
    def lay(h, back=.1):      # where the hips must be so that the coil turns about its own middle
        q_ = np.cumsum(np.stack([-np.sin(h), -np.cos(h)], 1) * GL, 0); return q_, A(-q_[:11].mean(0)[0], 0, -q_[:11].mean(0)[1] - back)
    q_, h0 = lay(tail_(0.), 0.); tip = q_[-1] + h0[[0, 2]]; al0 = np.arctan2(tip[0], tip[1]); th1 = (-1.35 - al0) % TAU; th1 = th1 if th1 > .9 else th1 + TAU; th1 = th1 - TAU if th1 > TAU else th1; e2 = th1 + 2.7 - 5.6; end = round(e2 / TAU) * TAU
    KT = [0, .38, W, W + .8, W + 1.6, W + 1.64, W + 2.55, W + 3.35, W + 4.15, W + 4.5, 6.4]; KV = [0, -.35, th1, th1 + 2.8, th1 + 5.6, th1 + 5.64, th1 + 2.7, th1 - .1, e2, e2 - (.25 if end < e2 else -.15), end]
    def tail(t):
        s_ = t * 6.4; now['t'] = s_; th = float(kf(s_, KT, np.array(KV)[:, None])[0]); ext = pulse(s_, .35, 1.02, W + 1.75, W + 2.25) + pulse(s_, W + 1.35, W + 1.95, W + 4.2, 6.1); ex = min(ext, 1.); w = pulse(s_, .8, W, W + 1.5, W + 1.8) - pulse(s_, W + 2.2, W + 2.6, W + 4.05, W + 4.35)
        h = COIL * (1 - ex) + tail_(-.75 * w) * ex; _, hip = lay(h, .1); c_, s1 = np.cos(th), np.sin(th); hip = A(c_ * hip[0] + s1 * (hip[2] + .1), 0, -s1 * hip[0] + c_ * (hip[2] + .1) - .1); look = -1.25 * np.sin(th); low = np.clip(ex, 0, 1); beat = abs(w)
        nk = NK + low * (A(6, 14, 14, 6, 0, -2, -4, -8, -8)); v = pos(neck=nk, side=.30 * w * smooth(-.1, .7, u), yaw=th + look * u ** 1.3, hip=hip, ground=h + th, lift=.16 * low * smooth(4., 7., S_) + .10 * beat * smooth(6., 9.6, S_), head=(-.22 - .12 * low, look * 1.12 + th, -.28 * w), jaw=.05 + .45 * beat, hood=.35 + .45 * low * (1 - .5 * beat), sac=1.)
        k = pulse(s_, .15, .38, .5, .8); v[:J1] += np.radians(A(0, 4, 8, 8, 8, 4, 0, -4, -8)) * k; return show(v)
    C.bake('great3', tail, 6.4, False, marks=mk([W, W + 2.55]))

    # ---- 4, her eggs burst one after another: five throes run up the throat and the head is thrown to the next one each time
    B5 = [W + .42 * i for i in range(5)]; AN = [.35, -.55, .60, -.40, .0]
    KN = [(0, I0), (.40, P(neck=NK + A(0, 6, 10, 10, 6, 2, -4, -14, -24), head=(-.75, 0, 0), hood=.25, sac=2.2, jaw=.05)), (.86, P(neck=(16, 66, 100, 116, 118, 108, 78, 36, 4), hip=hp(0, 0, -.2), side=LEAN(-.12), yaw=LEAN(-.3), head=(-.05, -.35, .1), hood=.95, sac=2.3, jaw=.15))]
    for i, (t0, y_) in enumerate(zip(B5, AN)):
        hit = P(neck=(14, 48, 74, 88, 92, 82, 52, 8, -26), hip=hp(0, 0, .12), side=LEAN(.16 * np.sign(y_) + .02), yaw=LEAN(y_), head=(-.62, y_ * 1.25, -.2 * y_), hood=1.05, sac=.7, jaw=.95); KN += [(t0, hit)]
        if i < 4: y2 = AN[i + 1]; KN += [(t0 + .22, P(neck=(16, 60, 92, 108, 110, 98, 70, 28, -4), hip=hp(0, 0, -.08), side=LEAN(.05 * np.sign(y2)), yaw=LEAN((y_ + y2) * .5), head=(-.18, (y_ + y2) * .6, .1 * y2), hood=.75, sac=1.9, jaw=.25))]
    KN += [(B5[-1] + .16, P(neck=(12, 44, 68, 82, 86, 76, 46, 2, -32), hip=hp(0, 0, .16), head=(-.72, 0, 0), hood=1.05, sac=.5, jaw=.8)), (3.45, P(neck=NK + A(0, -4, -6, -6, -6, -6, -6, -8, -8), head=(-.3, .1, 0), hood=.6, sac=.8, jaw=.2)), (4.0, I0)]
    def throe(s_, v): v[:J1] += .09 * sum(np.exp(-((s_ - x + .20 - u * .18) / .05) ** 2) for x in B5); v[IJ] += .15 * bump(s_, B5, .03); return v
    play_('great4', 4.0, KN, mk(B5), throe)

    # ---- 5, she floods the ground: the head goes low from side to side and pours, a gush for every step you take
    B6 = [W + .68 * i for i in range(6)]; low_ = lambda y_, up, **o: P(**{**dict(neck=A(10, 30, 46, 54, 52, 42, 22, 0, -18) + up * A(2, 10, 18, 22, 24, 22, 18, 12, 8), side=LEAN(.22 * y_), yaw=LEAN(y_, .8), head=(-.38 + .25 * up, y_ * 1.3, -.15 * y_), hood=.55 + .4 * up, sac=1.0 + .9 * up, jaw=.95 - .5 * up), **o})
    KN = [(0, I0), (.36, P(neck=NK + A(0, 6, 10, 12, 10, 6, 2, -4, -8), hood=.8, sac=2.1, head=(.0, 0, 0))), (.80, low_(-.75, 1.1, sac=2.3, jaw=.1))]
    for i, t0 in enumerate(B6):
        y_ = (-.70, .45, -.30, .75, -.55, .0)[i]; KN += [(t0, low_(y_, 0)), (t0 + .14, low_(y_ + .12 * (-1) ** i, -.1))]
        if i < 5: KN += [(t0 + .42, low_((y_ + (.45, -.30, .75, -.55, .0)[i]) * .5, .8))]
    play_('great5', 5.7, KN + [(5.05, P(neck=NK + A(0, -6, -8, -10, -8, -6, -6, -6, -6), head=(-.3, 0, 0), hood=.5, sac=.7, jaw=.25)), (5.7, I0)], mk(B6), lambda s_, v: (v.__setitem__(IY, v[IY] - .10 * bump(s_, B6, .04)), v.__setitem__(slice(J2, J3), v[J2:J3] + .05 * np.sin(s_ * 16) * u * pulse(s_, W, W + .1, 4.6, 4.9)), v)[2])

    # ---- 6, the fangs: a bite ahead, a bite to each side in one swing, the long lunge down the throat, and the whole coil thrown down
    coil_up = lambda k: k * (.55 + .35 * np.sin(S_ * 2.2)) * smooth(9.6, 5., S_); far_ = P(neck=(4, 10, 12, 10, 6, 2, -4, -6, -4), hip=hp(0, 0, .8), head=(-.02, 0, 0), hood=.12, sac=.8, jaw=1.05)
    KN = [(0, I0), (.40, BACK), (.74, P(neck=(18, 72, 108, 124, 124, 110, 68, 16, -20), hip=hp(0, 0, -.30), head=(.1, 0, 0), hood=.95, sac=1.6, jaw=.9)), (W, P(neck=(8, 26, 40, 44, 40, 28, 8, -12, -20), hip=hp(0, 0, .50), head=(-.32, 0, 0), hood=.62, sac=1., jaw=.75)), (W + .07, P(neck=(6, 22, 34, 38, 34, 22, 2, -16, -22), hip=hp(0, 0, .58), head=(-.40, 0, 0), hood=.55, sac=.9, jaw=-.02)),
        (W + .50, P(neck=(16, 58, 88, 104, 104, 92, 62, 22, -8), side=LEAN(-.25), yaw=LEAN(-1.1, .8), head=(-.1, -1.4, .2), hood=1., sac=1.5, jaw=.5)), (W + .90, P(neck=(16, 60, 92, 108, 108, 92, 58, 14, -14), side=LEAN(-.35), yaw=LEAN(-1.55, .8), head=(-.05, -2.0, .25), hood=1.05, sac=1.5, jaw=1.0)),
        (W + 1.10, P(neck=(14, 48, 74, 84, 78, 58, 26, -6, -20), side=LEAN(-.20), yaw=LEAN(-1.15, .7), head=(-.35, -1.6, .1), hood=.55, jaw=.05)), (W + 1.30, P(neck=(14, 50, 78, 90, 86, 66, 34, 0, -16), yaw=LEAN(-.05, .7), head=(-.32, -.05, 0), hood=.55, jaw=.9)), (W + 1.50, P(neck=(14, 48, 74, 84, 78, 58, 26, -6, -20), side=LEAN(.20), yaw=LEAN(1.15, .7), head=(-.35, 1.6, -.1), hood=.55, jaw=-.02)),
        (W + 1.72, P(neck=(16, 60, 92, 108, 108, 96, 66, 26, -4), side=LEAN(.1), yaw=LEAN(.5), head=(-.1, .6, 0), hood=.9, sac=1.5, jaw=.3)), (W + 2.08, P(neck=(20, 78, 116, 132, 130, 112, 68, 14, -22), hip=hp(0, 0, -.35), head=(.12, 0, 0), hood=1.15, sac=1.9, jaw=1.05)), (W + 2.50, far_), (W + 2.62, far_),
        (W + 3.05, P(neck=(14, 56, 84, 100, 102, 94, 70, 34, 6), head=(-.1, 0, 0), hood=.8, sac=1.4, jaw=.3)), (W + 3.33, P(neck=(26, 78, 98, 100, 96, 92, 86, 74, 50), hip=hp(0, .30, 0), head=(.6, 0, 0), hood=1.1, sac=1.8, jaw=.9, lift=coil_up(1.))), (W + 3.60, P(neck=(8, 34, 58, 74, 80, 72, 46, 4, -26), head=(-.6, 0, 0), hood=.7, sac=.8, jaw=.7)), (W + 3.74, P(neck=(6, 30, 52, 68, 74, 68, 42, 0, -30), head=(-.66, 0, 0), hood=.6, sac=.8, jaw=.5)), (W + 4.2, P(neck=NK + A(0, -4, -6, -8, -8, -6, -4, -4, -4), head=(-.25, 0, 0), hood=.5, jaw=.15)), (6.0, I0)]
    play_('great6', 6.0, KN, mk([W, W + 1.3, W + 2.5, W + 3.6]))

    # ---- 7, her young swim out: the open hood beats like a wing, left and right in turn, and each beat sends a shoal
    B4 = [W + .75 * i for i in range(4)]; KN = [(0, I0), (.42, P(neck=NK + A(0, 4, 6, 6, 4, 0, -6, -16, -26), head=(-.8, 0, 0), hood=-.05, sac=2.0)), (.84, P(neck=(20, 72, 100, 110, 108, 100, 84, 56, 26), side=LEAN(-.30), yaw=LEAN(.35), head=(.15, .4, .35), hood=.30, sac=2.3, jaw=.2))]
    for i, t0 in enumerate(B4):
        e = 1 if i % 2 == 0 else -1; KN += [(t0, P(neck=(16, 56, 80, 90, 90, 84, 66, 34, 2), hip=hp(.06 * e, 0, .12), side=LEAN(.36 * e), yaw=LEAN(-.45 * e), head=(-.35, -.5 * e, -.3 * e), hood=1.22, sac=1., jaw=1.0)), (t0 + .12, P(neck=(16, 54, 77, 87, 87, 80, 62, 30, -2), hip=hp(.08 * e, 0, .14), side=LEAN(.42 * e), yaw=LEAN(-.55 * e), head=(-.40, -.6 * e, -.35 * e), hood=1.12, sac=.8, jaw=.8))]
        if i < 3: KN += [(t0 + .50, P(neck=(20, 72, 100, 110, 108, 100, 84, 56, 26), side=LEAN(.30 * e), yaw=LEAN(-.35 * e), head=(.12, -.4 * e, -.35 * e), hood=.25, sac=2.1, jaw=.2))]
    play_('great7', 4.6, KN + [(3.95, P(head=(-.25, 0, 0), hood=.6, sac=.8, jaw=.2)), (4.6, I0)], mk(B4), lambda s_, v: (v.__setitem__(slice(J1, J2), v[J1:J2] + .06 * np.sin(s_ * 13 - u * 5) * u * pulse(s_, .7, W, 3.4, 3.9)), v)[1])

    # ---- 8, the hymn of the drowned bell: at her full height she swings like a bell herself and sings at every stroke
    B8 = [W + 1.05 * i for i in range(5)]; hi = lambda x, **o: P(**{**dict(neck=(26, 74, 92, 94, 92, 90, 86, 74, 44), hip=hp(.10 * x, 0, 0), side=.13 * x * np.r_[.2, .5, .9, 1.2, 1.5, 1.7, 1.8, 1.8, 1.8] * 1.4, head=(.30, 0, .42 * x), hood=1.0, sac=1.6, jaw=.35), **o})
    KN = [(0, I0), (.45, P(neck=NK + A(0, -6, -12, -14, -12, -8, -8, -12, -18), head=(-.6, 0, 0), hood=.1, sac=.9)), (.80, hi(-1.15, hood=.8))]
    for i, t0 in enumerate(B8): e = 1 if i % 2 == 0 else -1; KN += [(t0, hi(.75 * e, head=(.75, 0, .5 * e), jaw=1.05, hood=1.18, sac=1.1)), (t0 + .30, hi(1.25 * e, head=(.55, 0, .6 * e), jaw=.8, hood=1.05, sac=1.3)), (t0 + (.72 if i < 4 else .55), hi(.70 * e if i < 4 else .3, hood=.9, sac=1.9))]
    play_('great8', 6.7, KN + [(6.15, P(hood=.6, head=(-.15, 0, 0), jaw=.15)), (6.7, I0)], mk(B8), lambda s_, v: (v.__setitem__(IJ, v[IJ] + .04 * np.sin(s_ * 40) * bump(s_, [x + .12 for x in B8], .14)), v)[1])

    # ---- her first bar is empty: the neck sinks on to the coil, the hood shuts over it; at the burst she is a heap of her own rings, then she stands up out of it
    ROUND = -np.r_[0, .35, .9, 1.5, 2.1, 2.7, 3.3, 3.9, 4.45]; HEAP = P(neck=(40, 56, 30, 8, 0, -2, -3, -4, -6), side=LEAN(-.35), yaw=ROUND, head=(-.10, -4.95, -.1), hood=-.12, sac=.5, jaw=.0)
    play_('phase', 2.4, [(0, I0), (.20, P(neck=NK + A(2, 6, 10, 10, 8, 4, 6, 10, 20), side=LEAN(-.12), head=(.5, -.3, -.2), hood=.9, jaw=.9)), (.58, P(neck=(20, 60, 84, 90, 80, 50, 10, -30, -40), side=LEAN(-.15), yaw=ROUND * .42, head=(-.6, -2.1, -.2), hood=.3, jaw=.4, sac=.7)), (1.02, HEAP), (1.27, HEAP), (1.58, P(neck=(26, 66, 80, 82, 74, 60, 42, 24, 8), yaw=ROUND * .40, side=LEAN(-.2), head=(.0, -2.0, 0), hood=.45, sac=2., jaw=.6)), (1.86, TALL), (1.98, TALL), (2.4, I0)], None, lambda s_, v: (v.__setitem__(slice(J2, J3), v[J2:J3] + .05 * np.sin(s_ * 60) * u * pulse(s_, .9, 1.05, 1.24, 1.32)), shake(s_ + .1, v))[1])

    # ---- her death: she strikes up at the sky once more, the neck gives way from below and comes down in its whole length, the hood last; then the coil goes slack
    FLY = np.linspace(.15, 1.25, NN); SLACK = COIL * .86 + .10 * np.sin(np.arange(GN) * .55); down = lambda n=0., g_=0., **o: P(**{**dict(neck=A(3.5, 2.6, 1.8, 1.0, .4, 0, 0, .6, 1.6) + n, yaw=FLY, side=1.05 * smooth(0, .7, u), ground=COIL * (1 - g_) + SLACK * g_, head=(.03, 1.45, .70), hood=-.10, sac=.45, jaw=.16, tongue=.7), **o})
    twitch = lambda s_, v: (now.__setitem__('lie', float(smooth(1.80, 2.25, s_))), v.__setitem__(slice(J3 + 3, J3 + 3 + GN), v[J3 + 3:J3 + 3 + GN] + .28 * np.sin(s_ * 11 - np.arange(GN) * .5) * smooth(14, 23, np.arange(GN)) * (pulse(s_, .1, .5, 1.6, 2.4) + .7 * pulse(s_, 2.7, 2.85, 3.0, 3.5))), v)[2]
    play_('die', 4.2, [(0, I0), (.24, P(neck=NK + A(4, 10, 14, 14, 10, 4, 0, 4, 20), side=LEAN(-.15), head=(.7, -.2, -.2), hood=1.1, jaw=.95, sac=1.4)), (.62, P(neck=(22, 70, 96, 102, 98, 92, 82, 66, 40), side=LEAN(.10), yaw=FLY * .1, head=(.9, .1, .1), hood=1.15, jaw=1.05, sac=1.6)), (.95, P(neck=(18, 62, 92, 102, 100, 94, 80, 58, 26), side=LEAN(-.08), yaw=FLY * .15, head=(.6, .2, -.1), hood=.9, jaw=.9, sac=1.2)),
        (1.40, P(neck=(10, 40, 68, 88, 98, 94, 72, 34, -8), side=LEAN(.22), yaw=FLY * .35, head=(-.4, .5, .3), hood=.6, jaw=.6, sac=.8)), (1.82, P(neck=(5, 20, 36, 48, 54, 48, 28, 2, -20), side=.75 * smooth(0, .7, u), yaw=FLY * .75, head=(-.45, 1., .45), hood=.35, jaw=.5, sac=.6)), (2.12, down(1., .2, head=(.10, 1.35, .75), hood=.30, jaw=.25)), (2.26, down(A(.4, 1.2, 2.2, 3.4, 3.8, 2.2, 0, -2, -2), .3, head=(.2, 1.45, .8), hood=.22, jaw=.35)), (2.44, down(0, .5, hood=.10)), (3.1, down(0, .9)), (4.2, down(0, 1.))], None, twitch)
