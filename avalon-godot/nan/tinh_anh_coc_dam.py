"""Cóc Cõng Miếu: con cóc già bè như gò đất, lưỡi dài như roi. Trên lưng nó một ngôi miếu gỗ mái cong nghiêng ngả, cây đèn còn cháy, lau sậy và lá súng mọc quanh."""
from tinh_anh import *
from beasts import _orb, leaf_pad, second
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1); WOODC = dict(stuff=WOOD, slot=0)


def shrine(g):
    """Miếu gỗ, gốc 0 ở giữa nền, mặt quay về +z. Cao chừng 1,05 m."""
    q = []; st = dict(stuff=STONE, slot=0); wd = lambda: dict(col=hexc('5a3f2a') * g.uniform(.75, 1.2), **WOODC)
    for x, y, z, w, h, d in ((0, .05, 0, .74, .12, .66), (0, .12, -.01, .64, .07, .56), (.0, .04, .39, .34, .08, .12), (.0, -.02, .48, .40, .08, .12)): q.append(box((x, y, z), (w, h, d), rot(Y, g.uniform(-.04, .04)), .014, col=hexc('56574c') * g.uniform(.85, 1.1), **st))
    for x in (-.245, .245):
        for z in (-.20, .22): q.append(tube([(x, .14, z), (x * 1.01, .60, z)], [.030, .025], 8, n=6, **wd()))
    for k_ in range(5): q.append(box((-.20 + .10 * k_, .37, -.215), (.092, .44, .018), rot(Z, g.uniform(-.02, .02)), .004, **wd()))
    for s in (1, -1): q += [box((s * .25, .37, -.10 + .10 * k_), (.018, .44, .092), None, .004, **wd()) for k_ in range(3)] + [box((s * .165, .37, .225), (.10, .42, .018), rot(Y, -s * .55), .004, **wd())]
    q += [box((0, .605, z), (.60, .045, .045), None, .008, **wd()) for z in (-.20, .23)] + [box((s * .25, .615, .01), (.045, .045, .54), None, .008, **wd()) for s in (1, -1)] + [box((0, .545, .245), (.30, .075, .016), rot(X, -.12), .005, col=(.95,) * 3, stuff=CLOTH, slot=4)]
    # hai tầng mái cong, góc hất lên, ngói rêu
    for y0, W, D, H, top in ((.62, .56, .52, .20, .16), (.84, .36, .33, .22, .03)):
        for a in range(4):
            u = np.linspace(-1, 1, 15); v = np.linspace(0, 1, 8); R = rot(Y, a * PI / 2); w, d = (W, D) if a % 2 == 0 else (D, W); G = np.stack([np.stack([u * (w * (1 - v_) + top * v_), y0 + H * v_ ** 1.55 + .10 * (1 - v_) ** 2 * np.abs(u) ** 3.2, np.full(15, d * (1 - v_) + top * v_ * .9)], 1) for v_ in v]) @ R.T; s_ = sheet(G, .022, R @ A(0, 1, .7), stuff=STONE, slot=0, col=hexc('4f5a48')); ti = .5 + .5 * np.sin(s_.v @ (R @ X) * 62); s_.col = s_.col * (.62 + .55 * ti)[:, None] * (.7 + .5 * fbm(s_.v, 8.))[:, None]; mo = smooth(.50, .66, fbm(s_.v + 3, 5.)); s_.col = s_.col * (1 - mo)[:, None] + hexc('6f8a35') * mo[:, None]; q.append(s_)
        for sx in (1, -1):
            for sz in (1, -1): t = np.linspace(0, 1, 8); P = np.stack([sx * (W * (1 - t) + top * t), y0 + .025 + H * t ** 1.55 + .10 * (1 - t) ** 2, sz * (D * (1 - t) + top * t * .9)], 1); P = np.concatenate([[P[0] + A(sx * .05, .06, sz * .05)], P]); q.append(tube(P, np.linspace(.012, .024, 9), 6, stuff=STONE, slot=0, col=hexc('6a6f5c')))
    q += [tube([(-.06, 1.075, 0), (.06, 1.075, 0)], .034, 8, n=4, stuff=STONE, slot=0, col=hexc('6a6f5c')), lathe([(.0, 1.26), (.020, 1.20), (.045, 1.15), (.030, 1.11), (.05, 1.07)], 10, stuff=METAL, slot=3)]
    # trong miếu: bệ thờ, tượng nhỏ sáng
    q += [box((0, .22, -.05), (.26, .12, .18), None, .010, col=hexc('7d2e24'), stuff=WOOD, slot=4), orb_((0, .37, -.05), .075, 12, stuff=GLOW, slot=5, glow=1.2), orb_((0, .465, -.05), .045, 10, stuff=GLOW, slot=5, glow=1.2)] + [tube([(x, .27, .02), (x, .36, .02)], .006, 5, stuff=GLOW, slot=5, glow=.9) for x in (-.09, .09)]
    return join(q)


def lantern():
    m = dict(stuff=METAL, slot=3); return join([lathe([(0, -.02), (.035, -.03), (.085, -.07), (.070, -.075)], 10, **m), _orb((0, -.145, 0), .070, 12, (1, 1.05, 1), stuff=GLOW, slot=5, glow=1.5), lathe([(.050, -.235), (.075, -.215), (.075, -.205), (.0, -.205)], 10, **m)] + [tube(curve([(np.cos(a) * .070, -.07, np.sin(a) * .070), (np.cos(a) * .082, -.145, np.sin(a) * .082), (np.cos(a) * .068, -.215, np.sin(a) * .068)], 5), .007, 4, **m) for a in np.arange(6) / 6 * TAU] + [tube([(0, -.23, 0), (0, -.42, 0)], [.020, .034], 6, n=5, stuff=CLOTH, slot=4)])


@ta
def coc_dam():
    k = 1.92; g_ = np.random.default_rng(15); sk = Skel(); M = Model(sk); K = lambda *v: A(*v) * k
    J = {n: K(*v) for n, v in dict(hips=(0, .36, -.24), chest=(0, .38, .06), head=(0, .44, .28), nose=(0, .42, .62), jaw=(0, .36, .22), chin=(0, .27, .62), throat=(0, .22, .34), arm=(.31, .32, .16), fore=(.47, .23, .15), hand=(.43, .055, .27), fin=(.45, .025, .37), thigh=(.29, .30, -.30), shin=(.61, .37, -.13), foot=(.53, .075, -.36), web=(.61, .030, -.08)).items()}
    sk.add('root', None, (0, 0, 0)); sk.add('hips', 'root', J['hips'], J['chest'], .30 * k); sk.add('chest', 'hips', J['chest'], J['head'], .31 * k); sk.add('head', 'chest', J['head'], J['nose'], .20 * k); sk.add('jaw', 'head', J['jaw'], J['chin'], .16 * k); sk.add('throat', 'chest', J['throat'], None, .16 * k)
    for S, g in (('L', 1), ('R', -1)): m = A(g, 1, 1); [sk.add(n + S, b, J[n] * m, J[e] * m, r * k, r2 * k) for n, b, e, r, r2 in (('arm', 'chest', 'fore', .095, .066), ('fore', 'arm' + S, 'hand', .066, .042), ('hand', 'fore' + S, 'fin', .042, .035), ('thigh', 'hips', 'shin', .135, .088), ('shin', 'thigh' + S, 'foot', .084, .042), ('foot', 'shin' + S, 'web', .042, .035))]
    tay = [K(.435 + x * 1.7, .024, .395 - abs(x - .005) * .4) for x in (-.065, -.018, .029, .076)]; chan = [K(.59 + x * 1.3, .024, -.13 + z) for x, z in ((-.11, .04), (-.03, .09), (.06, .08), (.14, .01))]; NG = []      # mỗi ngón một xương
    for S, g in (('L', 1), ('R', -1)):
        for nm, b, a, es in (('ngon', 'hand', J['hand'] + K(0, -.018, .01), tay), ('chan', 'foot', J['foot'] + K(.01, -.030, .03), chan)): NG += [sk.add('%s%s%d' % (nm, S, i), b + S, (a * .62 + e * .38) * A(g, 1, 1), e * A(g, 1, 1), .024 * k, .019 * k) for i, e in enumerate(es)]
    tg = sk.chain('tongue', 'jaw', [K(0, .355, z) for z in (.27, .36, .45, .54, .62)], .05)      # lưỡi bốn khúc
    flows(sk, 'chest', [K(.27, .60, .14), K(0, .68, .16), K(-.27, .60, .14)], K(0, -.03, -.12)); sk.add('orbit', 'root', K(0, .5, 0)); sk.shield('chest', K(.10, .38, .1), K(-.10, .38, -.1), .32 * k); sk.shield('hips', K(.10, .36, -.2), K(-.10, .36, -.3), .29 * k); sk.meta = dict(speed={}, looks_at=False)
    # ---- thân: gò đất bè ngang
    c = Clay(K(-.82, -.01, -.74), K(.82, .90, .80), .0145); B = lambda p, r, *a, **o: c.ball(K(*p), K(*r), *[x * k if i == 0 else x for i, x in enumerate(a)], **o)
    B((0, .365, -.18), (.385, .300, .365), 0); B((0, .385, .12), (.385, .290, .310), .12); B((0, .425, .36), (.330, .180, .265), .10); B((0, .250, .32), (.300, .170, .265), .10); B((0, .60, -.08), (.24, .11, .28), .12); B((.175, .575, .37), (.105, .100, .105), .05); B((-.170, .560, .36), (.080, .076, .082), .05); B((.21, .53, .12), (.065, .080, .125), .05, turn=rot(Y, .35), sym=True)
    c.path([J['arm'] + K(-.05, .02, 0), J['fore'], J['hand']], np.array([.112, .068, .044]) * k, .05 * k, sym=True); c.path([J['thigh'], (J['thigh'] + J['shin']) / 2 + K(0, .03, 0), J['shin'], (J['shin'] + J['foot']) / 2, J['foot']], np.array([.175, .150, .092, .072, .043]) * k, .06 * k, sym=True)
    for x in (-.065, -.018, .029, .076): a = J['hand'] + K(0, -.018, .01); e = K(.435 + x * 1.7, .024, .395 - abs(x - .005) * .4); c.cone(a, e, .027 * k, .018 * k, .015 * k, sym=True); c.ball(e, K(.026, .019, .026), .006 * k, sym=True)
    for x, z in ((-.11, .04), (-.03, .09), (.06, .08), (.14, .01)): a = J['foot'] + K(.01, -.030, .03); e = K(.59 + x * 1.3, .024, -.13 + z); c.cone(a, e, .031 * k, .019 * k, .018 * k, sym=True); c.ball(e, K(.027, .019, .027), .006 * k, sym=True)
    mth = lambda th: np.stack([np.sin(th) * .345, .372 + .020 * np.cos(th) - .034 * (np.abs(th) / 1.75) ** 3, .20 + np.cos(th) * .455], -1) * k
    c.path(mth(np.linspace(-1.75, 1.75, 44)), [.011 * k] * 44, .010 * k, '-'); [c.ball(K(s * .035, .490, .605), K(.012, .012, .012), .006 * k, '-') for s in (1, -1)]
    w = g_.normal(size=(150, 3)) * K(.17, .08, .20) + K(0, .60, -.04); q = c.hit(w * A(1, 0, 1) + K(0, .88, 0), A(0, -1, 0), 0., 1.6); [c.ball(q[i], (r_, r_ * .8, r_), .012 * k) for i, r_ in enumerate(g_.uniform(.012, .034, 150) * k) if q[i][1] > .45 * k]
    # ---- hai hàng bướu độc phát sáng
    bump = []
    for s in (1, -1):
        for i in range(6): y, z = .47 + .055 * np.sin(i * 1.3), -.40 + .125 * i; h_ = c.hit(K(s * .80, y, z)[None], A(-s, 0, 0), 0., 1.5)[0]; r_ = (.058 - .006 * abs(i - 2.5)) * k * g_.uniform(.85, 1.15); c.ball(h_ - A(s * r_ * .25, 0, 0), (r_ * 1.15,) * 3, .02 * k); bump.append((h_ + A(s * r_ * .30, r_ * .18, 0), r_, s, z))
    p = c.part(23000, stuff=HIDE, slot=1); v = p.v; q_ = v / k; be = smooth(.02, -.10, q_[:, 1] - .36 + .06 * np.abs(q_[:, 0]) - .25 * np.maximum(q_[:, 2] - .4, 0)) * (np.abs(q_[:, 0]) < np.where(q_[:, 1] < .095, .22, .36)) * (np.abs(q_[:, 2]) < .72); second(p, be * 1.1); sp = fbm(q_, 8); p.col = np.ones((len(v), 3)) * (.74 + .62 * smooth(.48, .62, sp))[:, None] * (1 + .25 * be)[:, None]; mo = smooth(.50, .62, fbm(q_ + 7, 4.5)) * smooth(.48, .60, q_[:, 1]) * smooth(.40, .20, q_[:, 2]); p.col = p.col * (1 - mo * .5)[:, None]
    W = sk.weigh(p, ['hips', 'chest', 'head', 'armL', 'armR', 'foreL', 'foreR', 'handL', 'handR', 'thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR'] + NG, .03 * k, soft=12); th = np.arctan2(q_[:, 0] / .345, (q_[:, 2] - .20) / .455); ml = .372 + .020 * np.cos(th) - .034 * np.clip(np.abs(th) / 1.75, 0, 1) ** 3; dy = q_[:, 1] - ml; body = smooth(.385, .335, np.abs(q_[:, 0])) * smooth(.105, .175, q_[:, 1]); moi = smooth(.20, .27, q_[:, 2]); lip = lambda g: smooth(-.006, .006, g * dy) * (1 - moi) + (g * dy > 0) * moi; jw = lip(-1) * smooth(.12, .26, q_[:, 2]) * smooth(.43, .34, np.abs(q_[:, 0])) * body; hd = lip(1) * smooth(.12, .28, q_[:, 2]) * body
    W *= (1 - np.maximum(jw, hd))[:, None]; tr = np.exp(-(np.linalg.norm((q_ - A(0, .21, .40)) / A(.21, .13, .19), axis=1)) ** 2) * jw; W[:, sk.i('jaw')] += jw - tr * .75; W[:, sk.i('throat')] += tr * .75; W[:, sk.i('head')] += hd * (1 - jw); W /= W.sum(1, keepdims=True); up_ = W[:, sk.i('head')] > .5; dn_ = W[:, sk.i('jaw')] + W[:, sk.i('throat')] > .5; F_ = p.f; p.f = F_[~((((dy[F_].max(1) > 0) & (dy[F_].min(1) < 0) & (body[F_].mean(1) > .4)) | (up_[F_].any(1) & dn_[F_].any(1))) & (np.abs(q_[F_][:, :, 1].mean(1) - .372) < .06) & (q_[F_][:, :, 2].mean(1) > .24))]; M.add(p, w=W)
    for h_, r_, s, z in bump: n_ = c.slope(h_[None])[0]; M.add(_orb(c.hit((h_ + n_ * .3)[None], -n_, 0., .6)[0] - n_ * r_ * .10, r_ * .62, 12, (1, 1, 1), stuff=GLOW, slot=5, glow=.34), 'chest' if z > -.09 else 'hips', soft=0)      # nọc nằm lọt trong bướu
    # ---- họng, vòm miệng, răng gãy, đồng tiền cúng
    M.add(_orb(K(0, .374, .165), 1., 18, tuple(K(.300, .078, .115)), stuff=SKIN, col=hexc('2a0c12')), 'head', soft=0)
    for nm, y1, s_ in (('head', .384, 1), ('jaw', .356, -1)): a_ = np.linspace(-1.70, 1.70, 35); r_ = np.linspace(.04, 1, 11); G_ = np.stack([np.stack([np.sin(a_) * .335 * u, y1 + .020 * np.cos(a_) * u - .024 * (np.abs(a_) / 1.7) ** 3 * u + s_ * .055 * (1 - u ** 2) ** .7, .20 + np.cos(a_) * .445 * u], 1) for u in r_]) * k; ls = sheet(G_, .024, (0, -s_, 0), hem=False, stuff=SKIN, col=hexc('7a2a36')); ls.col *= (.45 + .55 * np.clip((ls.v[:, 2] / k - .15) / .4, 0, 1))[:, None]; M.add(ls, nm, soft=0)
    tt = np.linspace(0, 1, 30); tn = tube(curve([K(0, .352, .25), K(0, .358, .38), K(0, .356, .50), K(0, .350, .625)], 30), np.stack([.074 + .014 * np.sin(tt * 3) + .014 * smooth(.8, 1, tt) - .045 * smooth(.96, 1, tt), np.full(30, .016) + .012 * smooth(.82, .95, tt)], 1) * k, 14, ref=X, stuff=SKIN, col=hexc('b84a58')); M.add(tn, w=along(sk, tn, tg, np.clip((tn.v[:, 2] / k - .27) / .35, 0, 1), 'jaw'))
    for i, a in enumerate(np.linspace(-1.25, 1.25, 13)):
        b = mth(np.array(a)); o = unit(A(np.sin(a), 0, np.cos(a))); h1 = (.105 if i in (2, 9) else .070 if i % 3 else .040) * g_.uniform(.8, 1.15) * k; M.add(horn([b - o * .018 * k - A(0, .035 * k, 0), b - o * .006 * k + A(0, h1 * .45, 0), b - o * .020 * k + A(0, h1, 0)], (.026 if h1 > .1 else .019) * k, 8, 7), 'jaw', soft=0)
        if i % 2: b = mth(np.array(a + .09)); M.add(horn([b - o * .02 * k + A(0, .03 * k, 0), b - o * .012 * k - A(0, .035 * k, 0)], .015 * k, 6, 6), 'head', soft=0)
    coin = lambda r: join([tube([A(np.cos(a) * r * .66, np.sin(a) * r * .66, 0) for a in np.arange(16) / 16 * TAU], np.array([r * .36, .012]), 6, ref=Z, closed=True, flatn=False, stuff=METAL, slot=0, col=hexc('c79a3c'), edge=.3)])
    for a, r_ in ((-.82, .085), (-.42, .10), (.12, .115), (.55, .09), (.95, .08)): o = A(np.sin(a), 0, np.cos(a)); b = mth(np.array(a)) + o * .020 * k - A(0, .055 * k, 0); hang(sk, M, 'xu%d' % int(a * 100 + 90), 'jaw', b, .05, coin(r_).map(rot(Y, a)), 1, None, dict(stiff=.8, drag=.25, grav=2.2), bob=.16)
    # ---- hai mắt khác cỡ: một mắt sáng to, một mắt đục có sẹo
    e = K(.200, .600, .400); d = unit(A(.65, .30, .80)); M.add(eye_(e, .078 * k, d, glow=.55), 'head'); M.add(tube(e + d * .090 * k * .3 + (frame(d) @ np.stack([np.cos(np.arange(22) / 22 * TAU) * .077 * k, np.sin(np.arange(22) / 22 * TAU) * .070 * k, np.full(22, .0)])).T, .019 * k, 8, closed=True, stuff=HIDE, slot=1, col=(.8,) * 3), 'head', soft=0); M.add(orb_(e + d * .055 * k, .038 * k, 12, stuff=GLOW, slot=5, glow=1.5), 'head', soft=0); M.add(box(e + d * .092 * k, (.014 * k, .062 * k, .006 * k), frame(d), .003, stuff=SKIN, col=hexc('0a0806')), 'head', soft=0)
    e = K(-.190, .578, .385); d = unit(A(-.65, .25, .80)); M.add(_orb(e, .056 * k, 14, (1, 1, 1), stuff=SKIN, col=hexc('c9cdbb')), 'head', soft=0); M.add(tube(e + d * .02 * k + (frame(d) @ np.stack([np.cos(np.arange(20) / 20 * TAU) * .055 * k, np.sin(np.arange(20) / 20 * TAU) * .048 * k, np.full(20, .0)])).T, .016 * k, 8, closed=True, stuff=HIDE, slot=1, col=(.75,) * 3), 'head', soft=0); M.add(tube(c.hit(K(-.10, .70, .47) + np.linspace(0, 1, 9)[:, None] * K(-.17, -.24, .04) + A(0, 0, .5), A(0, 0, -1), .004), .013, 5, stuff=SKIN, col=hexc('b98a7a')), 'head', soft=0)
    # ---- miếu trên lưng, nghiêng, rễ cây ôm chân miếu
    top = c.hit(K(0, .88, -.10)[None], A(0, -1, 0))[0]; o = top + A(0, -.05, 0); RM = eul(-.10, .10, .17); sk.add('mieu', 'chest', o, o + RM @ Y * .5, .1); pad(sk, M); ms = 1.02; M.add(shrine(g_).map(RM, o, ms), 'mieu', soft=0)
    tip_ = o + RM @ A(-.60, .745, .56) * ms; hang(sk, M, 'den', 'mieu', tip_, .16, lantern().map(None, (0, 0, 0), 1.35), 2, lambda P: links(P, .030, .006), dict(stiff=.5, drag=.16, grav=2.6), bob=.35)
    for x, z in ((.60, .56),): hang(sk, M, 'chuong', 'mieu', o + RM @ A(x, .745, z) * ms, .10, lathe([(0, 0), (.03, -.01), (.045, -.08), (.075, -.13), (.06, -.13)], 10, stuff=METAL, slot=3), 1, lambda P: links(P, .026, .005), dict(stiff=.5, drag=.16, grav=2.6), bob=.13)
    for i in range(9):
        a = i / 9 * TAU + .3; s0 = o + RM @ A(np.sin(a) * .34, .12, np.cos(a) * .30); L = np.linspace(0, 1, 8); P = np.stack([s0[0] + np.sin(a) * L * .62 + .05 * np.sin(L * 7 + i), 0 * L + 3., s0[2] + np.cos(a) * L * .48 + .05 * np.cos(L * 6 + i)], 1); H = c.hit(P, A(0, -1, 0), .012, 2.8); H[0] = s0; ok = np.r_[True, np.abs(np.diff(H[:, 1])) < .40]; H = H[:max(int(np.argmin(np.r_[ok, False])), 4)]; M.add(tube(curve(H, 16), np.linspace(.036, .009, 16), 6, stuff=WOOD, slot=0, col=hexc('4b3826')), ['hips', 'chest'], eps=.06, soft=4)
    # ---- lau sậy, lá súng, hoa súng
    reeds = [('say%d' % i, K(*q)) for i, q in enumerate(((.20, .60, -.36), (-.22, .60, -.34), (.27, .58, .02), (-.28, .58, .0)))]; chains = []
    for nm, q in reeds: b = c.hit(A(q[0], 3., q[2])[None], A(0, -1, 0), 0., 2.6)[0]; lean = unit(A(q[0] * .35, 1, q[2] * .30 - .1)); chains.append((sk.chain(nm + '_', 'hips' if q[2] < -.1 else 'chest', [b + lean * .34 * j for j in range(4)], .03, kind='hair', stiff=1.1, drag=.3, grav=.1), b, lean))
    pad(sk, M)
    for ch, b, lean in chains:
        for i in range(9):
            r0 = c.hit(A(b[0] + g_.normal() * .11, 3., b[2] + g_.normal() * .11)[None], A(0, -1, 0), 0., 2.6)[0]; h1 = g_.uniform(.65, 1.15); d = unit(lean + g_.normal(size=3) * .13); P = np.stack([r0 + d * h1 * t + A(np.sign(b[0]) * .10, -.05, -.06) * t ** 2 * h1 for t in np.linspace(-.03, 1, 9)]); T = lambda q: np.clip((q.v - r0) @ d / 1.05, 0, 1)
            q = tube(P, np.linspace(.013, .006, 9), 5, stuff=LEATHER, slot=0, col=hexc('8a8a48') * g_.uniform(.75, 1.15)); M.add(q, w=along(sk, q, ch, T(q)))
            if i % 3 == 0: q = tube(P[-1] + (P[-1] - P[-2]) / .12 * np.linspace(-.02, .15, 5)[:, None], [.012, .030, .032, .030, .010], 7, stuff=HAIR, slot=0, col=hexc('6a4426')); M.add(q, w=along(sk, q, ch, T(q)))
            else: a = g_.uniform(0, TAU); q = plume(P[2], unit(A(np.cos(a) * .5, 1, np.sin(a) * .5)), A(np.cos(a), .3, np.sin(a)), g_.uniform(.45, .75), .024, .45, 7, 0, 0, hexc('7f9a45') * g_.uniform(.7, 1.15)); q.stuff[:] = LEATHER; M.add(q, w=along(sk, q, ch, T(q)))
    for i in range(12):
        s = 1 if i % 2 else -1; q = c.hit(A(s * g_.uniform(.30, .62), 3., g_.uniform(-.85, .42))[None], A(0, -1, 0), .012, 2.6)[0]; n = unit(A(q[0] * .8, 1., q[2] * .25)); bn = 'chest' if q[2] > -.17 else 'hips'; M.add(leaf_pad(.17 * g_.uniform(.75, 1.25)).map(frame(n) @ rot(X, PI / 2) @ rot(Y, i), q), bn, soft=0)
        if i in (2, 5): M.add(join([plume(q, unit(A(np.cos(a), .55 + .5 * j, np.sin(a))), Y, .13 - .03 * j, .034, -.4, 5, 0, 6, (1.1, .9, .95)) for j in range(2) for a in np.arange(8) / 8 * TAU + j * .4]), bn, soft=0); M.add(orb_(q + A(0, .05, 0), .024, 7, stuff=GLOW, slot=5, glow=.8), bn, soft=0)
    # ---- vải: hai dải bùa trước hiên, một lá cờ rách sau mái
    for i, x in enumerate((-.30, .30)): cloth(sk, M, 'bua%d_' % i, 'mieu', [[o + RM @ A(x + w, .635 - .19 * j, .535 + .02 * j) * ms for j in range(3)] for w in (-.075, .075)], 12, 6, .006, .008, 1.2, tatter=.05, slot=6, out=RM @ Z, seed=i + 3, kind='cape')
    cloth(sk, M, 'co', 'mieu', [[o + RM @ A(x, .64 - .20 * j, -.54 - .05 * j) * ms for j in range(4)] for x in (-.30, .30)], 16, 12, .008, .020, 2.2, tatter=.14, holes=3, slot=4, out=RM @ -Z, seed=8)
    # ---- rêu rủ hai sườn
    reu = coat(M, p, 230, .30, .017, lambda x: np.stack([np.sign(x[:, 0]) * .5, -1 + 0 * x[:, 0], -.15 + 0 * x[:, 0]], 1), ['hips', 'chest'], 0, col=hexc('3a4a1e'), tip=hexc('6f8a35'), seed=21, where=lambda m: smooth(.44, .50, m[:, 1] / k) * smooth(.62, .55, m[:, 1] / k) * (np.abs(m[:, 0]) > .20 * k) * (m[:, 2] < .02 * k) * 1., lift=.25, droop=.8, sides=3, segs=4, vary=.35, thick=.35); reu.stuff[:] = CLOTH; reu.edge[:] = 0
    # ---- màng chân sau, móng
    def wb(bone, S, i):
        """Màng giữa hai ngón: gốc theo bàn, mép theo hai ngón hai bên."""
        t, u = [np.tile(q.ravel(), 2) for q in np.meshgrid(np.linspace(0, 1, 6), np.linspace(0, 1, 6), indexing='ij')]; W = np.zeros((72, len(sk.names))); n = ('chan' if bone == 'foot' else 'ngon') + S; W[:, sk.i(bone + S)] = 1 - t; W[:, sk.i(n + str(i))] = t * (1 - u); W[:, sk.i(n + str(i + 1))] = t * u; return W
    for s, S in ((1, 'L'), (-1, 'R')):
        for bone, a, es in (('foot', J['foot'] + K(.01, -.035, .02), [K(.59 + x * 1.3, .018, -.13 + z) for x, z in ((-.11, .04), (-.03, .09), (.06, .08), (.14, .01))]), ('hand', J['hand'] + K(0, -.030, .0), [K(.435 + x * 1.7, .018, .395 - abs(x - .005) * .4) for x in (-.065, -.018, .029, .076)])):
            for i in range(3): G_ = np.stack([np.stack([(a + (es[i] - a) * t * (1 - .18 * np.sin(u * PI))) * (1 - u) + (a + (es[i + 1] - a) * t * (1 - .18 * np.sin(u * PI))) * u for u in np.linspace(0, 1, 6)]) for t in np.linspace(.15, .98, 6)]) * A(s, 1, 1); M.add(sheet(G_, .010, Y, hem=False, stuff=HIDE, slot=2, col=(.8,) * 3), None, w=wb(bone, S, i))
            for i, e in enumerate(es): o_ = unit((e - a) * A(1, 0, 1)); M.add(horn([(e - o_ * .01) * A(s, 1, 1), (e + o_ * .055 + A(0, .012, 0)) * A(s, 1, 1), (e + o_ * .095 - A(0, .018, 0)) * A(s, 1, 1)], .020, 6, 6), '%s%s%d' % ('chan' if bone == 'foot' else 'ngon', S, i), soft=0)

    # ================================================================ động tác
    C = Clips(sk); vk = k

    def pose(y=0., z=0., pitch=0., head=0., jaw=0., thr=0., F=((0, 0, 0), (0, 0, 0)), H=((0, 0, 0), (0, 0, 0)), roll=0., tw=0., fp=0., hp=0., m=(0, 0), hr=0., tongue=0., sag=0., tap=0.):
        """Bụng, đầu, hàm, cổ họng phồng; F, H: bàn tay và bàn chân rời chỗ bao nhiêu (theo cỡ người thường); m: miếu lắc."""
        p = Pose(sk); p.move('hips', 0, y * vk, z * vk); p.turn('hips', pitch, tw, roll); p.turn('chest', 0, tw * .4); p.turn('head', head, 0, hr); p.turn('jaw', jaw); p.move('throat', 0, -.050 * thr * vk, .030 * thr * vk); p.turn('mieu', m[0], 0, m[1]); [p.move(b, 0, 0, tongue / 4 * vk) for b in tg]; [p.turn(b, sag - .95 * jaw * smooth(0, .8, tongue) * (j == 0) * (sag == 0)) for j, b in enumerate(tg)]
        for j in range(4):      # nhấc chân thì ngón rủ xuống, lúc nghỉ thì gõ ngón
            for i, S in enumerate('LR'): p.turn('ngon%s%d' % (S, j), .75 * smooth(.02, .16, F[i][1]) - .45 * (S == 'L') * pulse(tap, .30 + .05 * j, .33 + .05 * j, .34 + .05 * j, .38 + .05 * j)); p.turn('chan%s%d' % (S, j), .55 * smooth(.03, .16, H[i][1] - .235 * np.sin(max(hp, 0))) - .15 * hp)
        for i, (S, g) in enumerate((('L', 1), ('R', -1))): q = A(g, 1, 1); f = J['hand'] * q + K(g * F[i][0], F[i][1] + .022, F[i][2]); p.limb('arm' + S, 'fore' + S, 'hand' + S, f, (g, .1, -.8), (0, 0, -1), eul(fp)); f = J['foot'] * q + K(g * H[i][0], H[i][1], H[i][2]); p.limb('thigh' + S, 'shin' + S, 'foot' + S, f, (g, .9, 1.), (0, .3, 1), eul(hp))
        return p
    C.bake('idle', lambda t: pose(.007 * wave(t), 0, .012 * wave(t), -.02 * wave(t), .03, .55 + .45 * wave(t, 2), tap=t, tw=.025 * wave(t, 1, .2), m=(.010 * wave(t, 1, .1), .022 * wave(t, 1, .15))), 3.4)

    def step(t, st, up_, bob):
        """Bò nặng nề: hai chân chéo nhau cùng bước, bụng lệ sát đất."""
        def ft(ph): u = (t + ph) % 1; return ((0, 0, st / 2 - st * u / .64) if u < .64 else (0, up_ * np.sin(PI * (u - .64) / .36), -st / 2 + st * smooth(0, 1, (u - .64) / .36)))
        return pose(bob * wave(t, 2, .1), 0, .015 * wave(t, 2), -.02 * wave(t, 2), .03, .4 + .2 * wave(t, 2), (ft(0), ft(.5)), (ft(.55), ft(.05)), roll=.045 * wave(t, 1, .1), tw=.06 * wave(t, 1, .25), m=(.02 * wave(t, 2, .1), .05 * wave(t, 1, .2)))
    C.bake('walk', lambda t: step(t, .26, .07, .012), 1.5)

    def hop(t, v, hi, df, dh, early):
        """Ngồi, đạp, bay, chống tay rồi mới đặt chân; chân nào đang đứng thì lùi đúng bằng đất, không trượt. v: đường đi một vòng; df, dh: phần của vòng mà chân, tay còn đứng."""
        def foot_(a, du, lift, m_=.30):
            a = a % 1.; L = v * du
            if a < du: return L / 2 - v * a, 0., a / du, -1.
            b = (a - du) / (1 - du); q = -v * (1 - du) * m_; return (2 * b ** 3 - 3 * b * b + 1) * -L / 2 + (b ** 3 - 2 * b * b + b) * q + (3 * b * b - 2 * b ** 3) * L / 2 + (b ** 3 - b * b) * q, lift * np.sin(PI * b) ** .62, 1., b
        zf, yf, cf, bf = foot_(t, df, .09 + .25 * hi); zh, yh, ch, bh = foot_(t + early, dh, .07 + .30 * hi); a = t / df if t < df else 1.; b = (t - df) / (1 - df) if t >= df else 0.
        y = -.06 * np.sin(PI * min(a * 1.3, 1)) + .08 * smooth(.6, 1, a) if t < df else hi * 4 * b * (1 - b) + .08 * (1 - b) ** 2; hp = .9 * smooth(.40, 1, cf) if bf < 0 else .9 * (1 - smooth(0, .55, bf)); fp = 0. if bh < 0 else .6 * np.sin(PI * bh) ** 1.5
        pitch = -.20 * smooth(.30, 1, a) + .14 * (1 - smooth(0, .35, a)) if t < df else -.20 * (1 - smooth(0, .8, b)) + .14 * smooth(.45, 1, b); u = max(bh, 0); w = max(bf, 0)
        return pose(y, 0, pitch, -.6 * pitch, .04, .3 + .1 * wave(t), ((.08 * u * (1 - u), yh, zh + .06),) * 2, ((.03 * np.sin(PI * w), yf + .235 * np.sin(hp), zf + .235 * (1 - np.cos(hp)) + .045 * np.sin(hp)),) * 2, hp=hp, fp=fp, m=(-.45 * pitch, 0))
    C.bake('run', lambda t: hop(t, .62 / .46, .15, .36, .20, .09), .92, fps=60); sk.meta['speed'] = dict(walk=.26 * k / .64 / 1.5, run=.62 * k / .46 / .92)

    def bite(t):
        """Ngả ra sau, há toang miệng, vồ tới ngoạm."""
        v = kf(t, np.array([0, .40, .56, .72, .80, .92, 1.05, 1.5]) / 1.5, [(0, 0, 0, 0, .03, .55, 0, 0), (-.03, -.13, -.16, -.16, .20, 1.6, .02, 0), (-.03, -.12, -.18, -.24, .50, 1.4, .02, .1), (.05, .13, .12, -.24, .78, .1, .08, 1.0), (.03, .14, .15, -.18, .66, .2, .10, .85), (.02, .14, .16, .08, .06, .3, .08, 0), (.0, .14, .10, .04, .03, .5, .02, 0), (0, 0, 0, 0, .03, .55, 0, 0)]); return pose(v[0], v[1], v[2], v[3], v[4], v[5], m=(-v[2] * .5 + v[6], 0), tongue=v[7])
    C.bake('attack1', bite, 1.5, False, marks=dict(strike=.76))

    def slam(t):
        """Chống hai tay dựng cả thân trước lên rồi nện xuống, miếu nảy lắc."""
        s = t * 1.6; v = kf(s, [0, .30, .58, .70, .78, 1.0, 1.6], [(0, 0, 0, 0, .03, 0, 0), (-.08, -.06, .10, .05, .03, 0, .06), (.20, -.10, -.52, .16, .20, 1, .20), (.10, .05, -.10, .05, .30, .6, .0), (-.060, .07, .09, .02, .12, 0, -.14), (-.05, .04, .05, 0, .06, 0, .06), (0, 0, 0, 0, .03, 0, 0)]); a = v[5]; return pose(v[0], v[1], v[2], v[3], v[4], .5 + a, ((.12 * a, .42 * a, .14 * a),) * 2, fp=.6 * a, m=(v[6], .10 * np.exp(-max(s - .76, 0) * 4) * np.sin((s - .76) * 22) * (s > .76)))
    C.bake('attack2', slam, 1.6, False, marks=dict(strike=.76))

    def howl(t):
        """Phồng bụng hết cỡ, dập hai chân sau, ngửa mặt nhả nọc lên trời."""
        s = t * 2.6; v = kf(s, [0, .45, .85, 1.05, 1.55, 1.9, 2.6], [(0, 0, 0, 0, .03, .55), (-.05, -.04, .04, .06, .02, 1.6), (-.07, -.06, .02, .02, .03, 2.6), (.10, .02, -.34, -.36, .85, -.2), (.09, .02, -.32, -.34, .75, .1), (.03, 0, -.10, -.10, .25, .4), (0, 0, 0, 0, .03, .55)]); q = lambda t0: np.sin(PI * np.clip((s - t0) / .20, 0, 1)); fx = kf(s, [0, .85, 1.05, 1.55, 1.9, 2.6], [(0, 0), (0, 0), (.03, .0), (.03, .0), (0, 0), (0, 0)]); jit = .012 * np.sin(s * 40) * pulse(s, .98, 1.08, 1.5, 1.7)
        return pose(v[0] + jit, v[1], v[2], v[3], v[4], v[5], ((0, 0, 0),) * 2, ((.03 * q(.38), .10 * q(.38), 0), (.03 * q(.66), .10 * q(.66), 0)), roll=.05 * q(.38) - .05 * q(.66), tongue=.45 * pulse(s, .95, 1.10, 1.5, 1.8), m=(-v[2] * .6 + jit * 2, .05 * q(.42) - .05 * q(.70)))
    C.bake('howl', howl, 2.6, False, marks=dict(strike=1.05))
    C.bake('hit', lambda t: (lambda e: pose(-.05 * e, -.07 * e, -.08 * e, -.10 * e, .30 * e, 1.0 * e, roll=.10 * e, hr=.10 * e, m=(.10 * e, -.12 * e)))(pulse(t, 0, .2, .4, 1)), .55, False)

    def die(t):
        """Chân khuỵu, bụng xẹp bẹp xuống đất, bốn chân trượt choãi ra, lưỡi hàm há; sau cùng ngôi miếu đổ nghiêng xuống sườn."""
        s = t * 2.2; a = pulse(s, 0, .14, .30, .60); b = smooth(.20, .72, s); n = .035 * np.sin(PI * np.clip((s - .70) / .24, 0, 1)); d = smooth(.62, 1.10, s); f = np.clip((s - .75) / .80, 0, 1) ** 2.2; r = .06 * np.sin(PI * np.clip((s - 1.55) / .30, 0, 1))
        return pose(.05 * a - .088 * b + n, -.05 * a, -.14 * a + .02 * b, -.22 * a + .10 * d, .50 * a + .16 * d, 1.5 * a * (1 - b) - .5 * d, ((.15 * b, 0, .13 * b), (.17 * b, 0, .06 * b)), ((.05 * b, 0, -.05 * b), (.07 * b, 0, -.10 * b)), roll=.05 * a + .05 * d, hr=-.06 * d, tongue=.40 * d, sag=.20 * d, m=(.08 * a - .10 * f, .10 * a - .85 * f + r))
    C.bake('die', die, 2.2, False)
    hit = lambda x, z: c.hit(K(x, .88, z)[None], A(0, -1, 0), 0.)[0]; S_ = (('L', 1), ('R', -1))
    fit = Fit(sk, (K(0, .625, .36), unit(A(0, 1, .05)), Z, .10 * k, .10 * k, 'head'), [(hit(0, z), unit(A(0, 1, dz)), b, s_ * k) for z, dz, b, s_ in ((.20, .3, 'chest', .85), (.14, .2, 'chest', .8), (-.36, -.4, 'hips', .85), (-.44, -.7, 'hips', .8))], [(c.hit(K(g * .8, .50, .10)[None], A(-g, 0, 0), 0.)[0], unit(A(g, .8, 0)), 'chest', 1.1 * k) for S, g in S_], [(n_ + S, J[n_] * A(g, 1, 1), J[e] * A(g, 1, 1), r_ * k) for S, g in S_ for n_, e, r_ in (('fore', 'hand', .060), ('shin', 'foot', .076))], (K(0, .39, .22), A(0, .25, 1), .385 * k, .305 * k, 'chest'), [(K(g * np.sin(a) * .335, .335, .20 + np.cos(a) * .445), 'jaw', 1. * k) for g in (1, -1) for a in (.30, .75)], (K(0, .42, -.02), .70 * k, .48 * k, 'chest'), 1.0 * k, c)
    done('coc_dam', sk, M, C, fit, dict(main='4f5c2e', second='a89c62', metal='7a7f78', cloth='7a2e26', glow='b6ff3a', pale='e6dcb8'), 2.6, sk.meta['speed'])
