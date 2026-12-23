"""Dơi Bụng Đèn: con dơi già hút no máu, bụng căng trong suốt sáng như lồng đèn, cánh rách khâu lại bằng dây, tai xỏ khuyên sắt, cổ cánh còn vòng cùm."""
from tinh_anh import *
from beasts import _orb, Flyer
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)


@ta
def doi_do():
    k = 1.62; y0 = 1.95; V = lambda x, y, z: A(x * k, y0 + y * k, z * k); K = lambda *v: A(*v) * k; g_ = np.random.default_rng(23); m3 = dict(stuff=METAL, slot=3)
    J = {n: V(*v) for n, v in dict(hips=(0, -.02, -.12), chest=(0, .03, .08), neck=(0, .09, .19), head=(0, .15, .27), nose=(0, .11, .46), jaw=(0, .110, .295), w1=(.10, .09, .10), w2=(.36, .20, .00), w3=(.74, .17, .20), tip=(1.42, .14, .02), thigh=(.07, -.09, -.17), shin=(.11, -.15, -.27), foot=(.115, -.26, -.30), toe=(.115, -.30, -.25), tail=(0, -.05, -.25)).items()}
    F = Flyer(J, {n: r * k for n, r in dict(hips=.12, chest=.14, neck=.085, head=.085, wing=.028, leg=.019).items()}); J = F.J; sk, M = F.sk, F.M; W3 = J['w3']; tips = [V(1.42, .14, .02), V(1.24, .11, -.42), V(.90, .08, -.74), V(.54, .05, -.72)]
    for S, g in (('L', 1), ('R', -1)): [sk.add('fin%d%s' % (i, S), 'wing3' + S, W3 * A(g, 1, 1), tips[i] * A(g, 1, 1), .014 * k) for i in range(4)]; sk.add('ear' + S, 'head', V(g * .045, .215, .265), V(g * .15, .47, .22), .02)
    bc = V(0, -.185, .03); sk.add('bung', 'chest', V(0, -.02, .02), bc, .20 * k); flows(sk, 'chest', [V(.09, .15, .05), V(0, .18, .05), V(-.09, .15, .05)], K(0, -.02, -.16)); sk.add('orbit', 'root', (0, y0, 0)); sk.shield('chest', V(0, .0, .06), V(0, -.02, -.14), .13 * k); sk.meta['looks_at'] = False
    # ---- mình lông xù, đầu cáo già
    c = Clay(V(-.27, -.40, -.42), V(.27, .36, .56), .0125); B = lambda p, r, b, *a, **o: c.ball(V(*p), K(*r), b * k, *a, **o); B((0, .03, .05), (.140, .135, .150), 0); B((0, -.02, -.12), (.105, .105, .150), .07); c.cone(V(0, .06, .13), J['head'], .095 * k, .080 * k, .05 * k); B((0, .160, .285), (.086, .082, .086), .03); c.cone(V(0, .150, .33), V(0, .122, .425), .050 * k, .030 * k, .03 * k); B((.058, .135, .305), (.028, .036, .040), .03, sym=True); c.path([V(.020, .205, .355), V(.050, .212, .345), V(.076, .196, .315)], np.array([.012, .014, .010]) * k, .014 * k, sym=True); c.cone(J['thigh'], J['shin'], .044 * k, .021 * k, .03 * k, sym=True); c.cone(J['shin'], J['foot'], .021 * k, .014 * k, .02 * k, sym=True); B((.045, .178, .352), (.021, .017, .021), .008, '-', sym=True); c.cone(V(0, .100, .35), V(0, .098, .46), .010 * k, .008 * k, .005 * k, '-', flat=(4.2, .8, 1))
    body = c.like(); p = c.part(4600, stuff=HAIR, slot=1); v = p.v; W = sk.weigh(p, ['hips', 'chest', 'neck', 'head', 'thighL', 'thighR', 'shinL', 'shinR'], .03, soft=6); q_ = (v - A(0, y0, 0)) / k; jw = smooth(.104, .096, q_[:, 1]) * smooth(.30, .345, q_[:, 2]); W *= (1 - jw)[:, None]; W[:, sk.i('jaw')] += jw; mz = q_[:, 2] > .375; p.stuff[mz] = SKIN; p.slot[mz] = 0; p.col[mz] = hexc('5a2426') * (.75 + .5 * fbm(v[mz], 14.))[:, None]; furry(p, 0); M.add(p, w=W)
    ins = lambda m: (m - A(0, y0, 0)) / k; nb = lambda m: smooth(.185, .225, np.linalg.norm(m - bc, axis=1) / k)
    pelt(M, p, 1100, .085 * k, .0068 * k, (0, -.25, -1), ['hips', 'chest', 'neck', 'head', 'thighL', 'thighR'], 1, seed=2, where=lambda m: (ins(m)[:, 2] < .37) * nb(m) * (np.linalg.norm(np.stack([np.abs(ins(m)[:, 0]) - .050, ins(m)[:, 1] - .178, ins(m)[:, 2] - .345], 1), axis=1) > .032), lift=.40, tip=(1.3, 1.25, 1.2), size=lambda x: 1 - .62 * smooth(.20, .34, ins(x)[:, 2]), sides=3, segs=3)
    pelt(M, p, 480, .165 * k, .0095 * k, lambda x: np.stack([x[:, 0] * 4, .25 + 0 * x[:, 0], -.4 + 0 * x[:, 0]], 1), ['chest', 'neck'], 2, seed=6, where=lambda m: smooth(.07, .16, ins(m)[:, 2]) * (ins(m)[:, 2] < .25), lift=.62, tip=(1.35, 1.3, 1.3), sides=3)
    for s in (1, -1): e = V(s * .047, .178, .352); M.add(deep_eye(e, (s * .55, .20, 1), .024 * k, .10, 1.3), 'head', soft=0); M.add(orb_(e + A(s * .006, .004, .014), .0215 * k, 10, stuff=GLOW, slot=5, glow=1.4), 'head', soft=0)
    # mũi hình lá
    lf = lambda w, h_, t: slab([(-w * .35, 0), (-w, h_ * .30), (-w * .62, h_ * .62), (0, h_), (w * .62, h_ * .62), (w, h_ * .30), (w * .35, 0)], t, .004, stuff=SKIN, slot=2, col=(.9,) * 3); M.add(join([lf(.042 * k, .115 * k, .016).map(rot(X, -.38), V(0, .125, .440)), lf(.022 * k, .070 * k, .022).map(rot(X, -.30), V(0, .125, .452)), tube([V(0, .118, .458) + A(np.cos(a) * .036, np.sin(a) * .022, 0) * k for a in np.linspace(PI * .95, TAU + .15, 13)], .0070 * k, 6, stuff=SKIN, slot=2)]), 'head', soft=0)
    # răng dài qua cằm
    for s in (1, -1): M.add(horn([V(s * .024, .108, .430), V(s * .027, .050, .446), V(s * .023, -.018, .432)], .0125 * k, 12, 8), 'head', soft=0); M.add(horn([V(s * .017, .090, .428), V(s * .019, .125, .438)], .0065 * k, 7, 6), 'jaw', soft=0); [M.add(horn([V(s * x, .108, z), V(s * x, .078, z + .004)], .0060 * k, 5, 5), 'head', soft=0) for x, z in ((.032, .405), (.037, .382), (.040, .358))]
    # ---- cái bụng đèn lồng: túi máu trong, gân máu ôm quanh
    P_ = lambda th, ph, r=1.: bc + A(np.sin(ph) * np.sin(th) * .205, np.cos(ph) * .215, np.sin(ph) * np.cos(th) * .200) * k * r
    bl = _orb(bc, 1., 26, tuple(K(.205, .215, .200)), stuff=GLOW, slot=5, glow=.40); d = (bl.v - bc) / K(.205, .215, .200); bl.glow = .20 + .55 * smooth(-.9, .5, -d[:, 1]) * (.6 + .5 * fbm(bl.v, 4.)); M.add(bl, 'bung', soft=0); core = orb_(bc + K(0, -.05, 0), .02 * k, 8, stuff=GLOW, slot=5, glow=1.); M.add(core, 'bung', soft=0)
    ve = []
    for i in range(11):
        th = i / 11 * TAU + g_.uniform(-.15, .15); ph = np.linspace(.35, g_.uniform(2.3, 2.9), 14); wob = np.cumsum(g_.normal(size=14) * .07); ve.append(tube([P_(th + w, a, 1.012) for w, a in zip(wob, ph)], np.linspace(.0105, .0035, 14) * k, 5, stuff=SKIN, slot=0, col=hexc('3a0a0e')))
        for j in (4, 7, 10): s = g_.choice((-1, 1)); n = 6; ve.append(tube([P_(th + wob[j] + s * u * .42, ph[j] + u * .32, 1.012) for u in np.linspace(0, 1, n)], np.linspace(.0062, .0020, n) * k, 4, stuff=SKIN, slot=0, col=hexc('3a0a0e')))
    M.add(join(ve), 'bung', soft=0); M.add(join([tube([P_(a, ph, 1.02) for a in np.arange(26) / 26 * TAU], np.tile([.007 * k, .016 * k], (26, 1)), 6, ref=Y, closed=True, stuff=LEATHER, col=hexc('2c1a14')) for ph in (.62,)] + [orb_(P_(0, PI, 1.0), .026 * k, 9, stuff=SKIN, col=hexc('3a0a0e'))]), 'bung', soft=0)
    r, nn = strew(p, 170, 31, lambda m: smooth(.26, .20, np.linalg.norm(m - bc, axis=1) / k) * (ins(m)[:, 1] < .03)); M.add(locks(r, A(0, -.6, 0) + nn * .6, .13 * k, .0095 * k, .4, 4, 4, (0, -1, 0), .4, seed=9, slot=1, stuff=HAIR, norm=nn), ['hips', 'chest'], eps=.03, soft=0)
    # ---- tai buồm rách, khuyên sắt
    for S, g in (('L', 1), ('R', -1)):
        a, b = V(g * .045, .200, .268), V(g * .175, .500, .215); t = np.linspace(0, 1, 15); w = np.linspace(0, PI, 11); G = np.stack([[a * (1 - u) + b * u + A(np.cos(x) * .105 * np.sin(PI * (.18 + .82 * u)) ** .7 * (1 - .22 * (np.sin(u * 19 + g) > .55) * (abs(np.cos(x)) > .8)), 0, .045 * np.sin(x) * -(1 - u) ** .5 + .006) * k for x in w] for u in t]); M.add(sheet(G, .007, Z, stuff=SKIN, slot=2, col=(1.1,) * 3), 'ear' + S, soft=0); [M.add(tube(G[:-1, j], .0036 * k, 4, stuff=SKIN, slot=2, col=(.65,) * 3), 'ear' + S, soft=0) for j in (2, 4, 6, 8)]
        for i, j in ((5, 0), (8, 0), (4, 10)): o = G[i, j]; M.add(tube([o + A(np.cos(x) * .030, np.sin(x) * .034 - .026, .004) * k for x in np.arange(14) / 14 * TAU], .0056 * k, 6, closed=True, col=(1.05,) * 3, **m3), 'ear' + S, soft=0)
    # ---- cánh: tay, ngón, màng rách khâu dây
    W1, W2 = J['w1'], J['w2']; wa = tube(np.concatenate([curve([W1 - K(.05, .03, 0), W1, W2], 10), curve([W2, W3], 9)[1:]]), np.interp(np.arange(18), [0, 9, 17], [.044, .027, .021]) * k, 9, stuff=HAIR, slot=1); M.add(wa, ['chest', 'wing1L', 'wing2L'], eps=.02, mirror=True); r, nn = strew(wa, 170, 4); d1, d2 = unit(W2 - W1), unit(W3 - W2); dn = np.where((r[:, 0] < W2[0])[:, None], d1, d2); M.add(locks(r, dn + nn * .5, .075 * k, .0075 * k, .4, 3, 3, (0, -1, 0), .3, seed=8, slot=1, stuff=HAIR, norm=nn), ['chest', 'wing1L', 'wing2L'], eps=.02, soft=0, mirror=True)
    for i, q in enumerate(tips): M.add(tube(curve([W3, (W3 + q) / 2 + K(0, .03, 0) + (q - W3)[[2, 1, 0]] * A(.06, 0, -.06), q], 13), np.linspace(.0165, .0050, 13) * k, 7, stuff=SKIN, slot=2, col=(.7,) * 3), 'fin%dL' % i, mirror=True, soft=0); M.add(horn([q, q + unit(q - W3) * .05 * k], .007 * k, 5, 5, col=(.5,) * 3), 'fin%dL' % i, mirror=True, soft=0)
    M.add(join([orb_(W3, .034 * k, 10, stuff=SKIN, slot=2, col=(.7,) * 3), horn([W3, W3 + K(-.01, .055, .07), W3 + K(-.02, .045, .145), W3 + K(-.015, -.01, .175)], .020 * k, 12, 8, col=(.45,) * 3)]), 'wing3L', mirror=True, soft=0)

    def panel(Pf, Wf, nu, nv, holes=(), col=(1, 1, 1)):
        """Màng da giữa hai ngón; holes: (u, v, ru, rv) là chỗ thủng, có dây khâu bắc qua."""
        u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); G = Pf(u[..., None], v[..., None]); q = sheet(G, .004, Y, (.5, .5), hem=False, stuff=SKIN, slot=2, col=col); ve_ = .74 + .24 * np.abs(np.sin(v * PI)) + .16 * noise(np.stack([u * 6, v * 9, 0 * u], -1)); q.col = q.col * np.tile(ve_.ravel(), 2)[:, None]; uu, vv = np.tile(u.ravel(), 2), np.tile(v.ravel(), 2)

        def ws(n, a, b):
            W = np.zeros((n, len(sk.names)))
            for bn, w in Wf(a, b): W[:, sk.i(bn)] += w
            return W
        mu, mv = uu[q.f].mean(1), vv[q.f].mean(1); bad = np.zeros(len(q.f), bool)
        for cu, cv, ru, rv in holes: bad |= np.hypot((mu - cu) / ru, (mv - cv) / rv) < 1 + .25 * np.sin(np.arctan2(mv - cv, mu - cu) * 5)
        q.f = q.f[~bad]; M.add(q, w=ws(len(q.v), uu, vv), mirror=True)
        for cu, cv, ru, rv in holes:
            if cu + ru > .97: continue
            for j in range(4):
                a = cu + ru * (j - 1.5) * .42; hw = rv * np.sqrt(max(1.35 - ((a - cu) / ru) ** 2, .1)) + .03; t = np.linspace(-1, 1, 7); vv_ = np.clip(cv + hw * t, .01, .99); uu_ = np.full(7, a) + .12 * ru * t * (1 if j % 2 else -1); s_ = tube(Pf(uu_[:, None], vv_[:, None]) + A(0, .008, 0) + Y * .012 * (1 - t ** 2)[:, None], .0060, 4, stuff=CLOTH, slot=0, col=hexc('b59a6a')); tt = np.array([np.linalg.norm(Pf(uu_[:, None], vv_[:, None]) - x, axis=1).argmin() for x in s_.v]); M.add(s_, w=ws(len(s_.v), uu_[tt], vv_[tt]), mirror=True)
    HO = [((.62, .45, .13, .20), (1., .55, .20, .16)), ((.48, .55, .15, .20), (1., .30, .16, .13), (.86, .78, .07, .10)), ((.66, .5, .14, .22), (1., .72, .22, .13))]
    for i in range(3): a, b = tips[i], tips[i + 1]; panel(lambda u, v, a=a, b=b: W3 + ((a - W3) * (1 - v) + (b - W3) * v) * u * (1 - .24 * np.sin(PI * v) * u ** 2) + K(0, -.040, 0) * np.sin(PI * v) * u, lambda u, v, i=i: [('fin%dL' % i, 1 - v), ('fin%dL' % (i + 1), v)], 20, 14, HO[i])
    top = np.concatenate([W1 * A(.6, 1, 1)[None] + K(0, -.01, 0), curve([W1, W2], 5), curve([W2, W3], 7)[1:]]); nT = len(top); bot0 = V(.075, -.10, -.27); bot = lambda s_: bot0 * (1 - s_) + tips[3] * s_ + K(0, 0, .16) * np.sin(PI * s_) + K(0, -.02, 0) * np.sin(PI * s_)
    def Pt(u, v): s_ = u[..., 0] * (nT - 1); T_ = np.stack([np.interp(s_, np.arange(nT), top[:, j]) for j in range(3)], -1); return T_ * (1 - v) + bot(u) * v + K(0, -.045, 0) * np.sin(PI * v) * np.sin(PI * u)
    def Wt(u, v): s_ = u * (nT - 1); a = np.clip(1 - s_ / 1.5, 0, 1); b = np.clip((s_ - 4) / 2, 0, 1); w1 = (1 - a) * (1 - b); fz = smooth(.75, 1, u); return [('chest', a * (1 - v)), ('wing1L', w1 * (1 - v)), ('wing2L', b * (1 - fz) * (1 - v)), ('wing3L', b * fz * (1 - v)), ('hips', (1 - u) * v), ('fin3L', u * v)]
    panel(Pt, Wt, 25, 14, ((.42, .52, .07, .17), (.72, .62, .08, .16), (.58, 1., .07, .20), (.30, 1., .05, .14)))
    # vòng cùm ở cổ cánh, xích đứt
    ax = unit(W3 - W2); Rr = frame(ax, Y); cf = W2 + (W3 - W2) * .86
    for S, g in (('L', 1), ('R', -1)):
        m_ = A(g, 1, 1); cu = join([tube(np.stack([cf + o * ax * .034 + (Rr[:, 0] * np.cos(w) + Rr[:, 1] * np.sin(w)) * .040 * k for w in np.arange(18) / 18 * TAU]) * m_, .013, 6, closed=True, **m3) for o in (-1, 1)] + [tube(np.stack([cf + (Rr[:, 0] * np.cos(w) + Rr[:, 1] * np.sin(w)) * .039 * k for w in np.arange(18) / 18 * TAU]) * m_, np.tile([.008, .034], (18, 1)), 6, ref=ax * m_, closed=True, col=(.7,) * 3, **m3)]); M.add(cu, 'wing2' + S, soft=0)
        hang(sk, M, 'xich' + S, 'wing2' + S, (cf - A(0, .040 * k, 0)) * m_, .46, None, 3, lambda P: links(P, .050, .011), dict(stiff=.5, drag=.16, grav=2.6))
    for i in range(4): M.add(horn([J['foot'] + K((i - 1.5) * .013, 0, 0), J['foot'] + K((i - 1.5) * .022, -.032, .020), J['foot'] + K((i - 1.5) * .022, -.062, .0)], .0085 * k, 7, 5, col=(.4,) * 3), 'footL', mirror=True, soft=0)
    panel_ = sheet(np.stack([[J['tail'] * (1 - v) + (V(s * .10, -.22, -.29) * abs(s) + J['tail'] * (1 - abs(s))) * v + K(0, 0, -.06) * v * (1 - abs(s)) for s in np.linspace(-1, 1, 9)] for v in np.linspace(0, 1, 5)]), .004, Y, hem=False, stuff=SKIN, slot=2); pad(sk, M); M.add(panel_, 'hips', soft=0)
    sk.meta['lights'] = [dict(bone='bung', off=[0, float(-.18 * k), 0], col='slot5', range=4.5, power=1.2)]

    # ================================================================ động tác
    C = Clips(sk); amp = .70; UP = -.62; beat = lambda t, n: -.070 * k * np.sin(TAU * (n * t - .02)); of = F.flap

    def flap(p, t, n, a=amp):
        fold = .35; of(p, t, a, .14, .0, fold * .7, .25, n); f = max(0, np.cos(TAU * (n * t - .05))) * fold; [[p.turn('fin%d%s' % (i, S), 0, g * -f * (.10 + .20 * i) * .8, g * -.10 * np.sin(TAU * (n * t - .30)) * i * .3) for i in range(4)] for S, g in (('L', 1), ('R', -1))]; return p

    def soft_(p, t, n=2, q=1.):
        p.turn('earL', .08 * wave(t, n)); p.turn('earR', .08 * wave(t, n, .2)); p.turn('bung', .10 * wave(t, n, -.18) * q, 0, .06 * wave(t, 1, .1) * q); return p
    def base(t, pitch, n, a=amp, y=0., **o): p = Pose(sk); F.air(p, y + beat(t, n) * a / amp, pitch=pitch, tail=.25, **o); soft_(p, t, n); return flap(p, t, n, a)
    C.bake('idle', lambda t: base(t, UP + .03 * wave(t), 3, neck=.12, head=.10, turn=.14 * wave(t), y=.07 * wave(t, 1, .1), legs=.35 + .08 * wave(t, 1, .2)), 2.4)
    C.bake('walk', lambda t: base(t, UP * .55, 2, neck=.05, legs=.7), 1.5); C.bake('run', lambda t: base(t, .02, 2, amp * 1.08, neck=-.05, legs=1.1), .92)
    WB = ['wing%d%s' % (i, S) for i in (1, 2, 3) for S in 'LR'] + ['fin%d%s' % (i, S) for i in range(4) for S in 'LR']

    def wings(p, w):
        """w: (nâng, đưa ra trước, gập khuỷu, cụp ngón) cho từng bên."""
        for S, s, v in (('L', 1, w[0]), ('R', -1, w[1])): p.turn('wing1' + S, 0, -s * v[1] * .60, s * v[0] * .60); p.turn('wing2' + S, 0, -s * (v[1] * .30 + v[2]), s * v[0] * .28); p.turn('wing3' + S, 0, -s * (v[1] * .25 - v[2] * .9), s * v[0] * .22); [p.turn('fin%d%s' % (i, S), 0, -s * v[3] * (.12 + .26 * i)) for i in range(4)]
        return p

    def act_(name, secs, T, rows, W, marks, extra=None):
        """rows: cao, tới, chúc đầu, nghiêng, cổ, đầu, xoay, mỏ, chân, bụng; W: hai cánh; hai đầu trộn vào nhịp vỗ."""
        T = np.asarray(T, float) / secs; N_ = (0, 0, UP, 0, .12, .10, 0, 0, .35, 0); rows = [N_ if r is None else r for r in rows]; W = np.array([np.zeros((2, 4)) if w is None else (w if np.ndim(w) == 2 else [w, w]) for w in W], float)

        def fn(t):
            v = kf(t, T, rows); p = Pose(sk); F.air(p, v[0] * k, v[1] * k, v[2], v[3], v[4], v[5], v[6], v[7], .25, v[8]); w = pulse(t, .02, T[1] * .9, T[-2], 1.); P2 = Pose(sk); n = max(round(secs / .8), 1); flap(P2, t, n); p.move('hips', 0, beat(t, n) * (1 - w), 0); wings(p, kf(t, T, W.reshape(len(W), -1)).reshape(2, 4)); soft_(p, t, n, 1 - w); p.turn('bung', v[9])
            for b in WB: p.R[b] = blend(P2.R.get(b, np.eye(3)), p.R.get(b, np.eye(3)), w)
            if extra: extra(p, t * secs)
            return p
        C.bake(name, fn, secs, False, marks=marks)
    # attack1: lấy đà rồi bổ xuống cắn, hai răng dài cắm tới
    act_('attack1', 1.4, [0, .40, .55, .68, .86, 1.4], [None, (.20, -.20, UP - .25, 0, -.35, .2, 0, .2, .2, .2), (.22, -.22, UP - .30, 0, -.42, .25, 0, .5, .1, .25), (-.38, .58, .35, 0, .35, -.50, 0, .85, 1.2, -.45), (-.36, .58, .28, 0, .25, -.15, 0, .05, 1.1, -.2), None], [None, (.95, -.2, 0, .1), (1.05, -.3, 0, .1), (.60, -.9, -.2, .5), (.50, -.7, -.1, .4), None], dict(strike=.68))
    # attack2: hai cánh rách quạt chéo tới trước, bụng ưỡn
    act_('attack2', 1.4, [0, .42, .56, .70, .90, 1.4], [None, (.10, -.14, UP - .30, 0, -.1, .1, 0, .1, .4, .3), (.11, -.16, UP - .34, 0, -.1, .1, 0, .2, .4, .3), (-.05, .28, -.05, 0, .15, -.1, 0, .7, .8, -.35), (-.05, .30, -.08, 0, .10, -.1, 0, .4, .7, -.25), None], [None, (.70, -.65, -.1, -.1), (.80, -.75, -.1, -.1), (-.05, 1.75, .1, .1), (-.2, 1.95, .15, .2), None], dict(strike=.70))

    def flipped(p, s):
        """Lộn đầu xuống đất rồi quay lại: cả thân lật quanh trục ngang."""
        u = smooth(.16, .58, s) * (1 - smooth(1.45, 2.15, s)); p.R['hips'] = blend(p.R['hips'], rot(Y, PI - .02) @ rot(X, 1.42), u); c = smooth(.30, .68, s) * (1 - smooth(.95, 1.05, s))
        for S, g in (('L', 1), ('R', -1)): [p.R.__setitem__(b + S, blend(p.R.get(b + S, np.eye(3)), rot(Z, -g * a) @ rot(Y, -g * .10), c)) for b, a in (('wing1', .66), ('wing2', 1.05), ('wing3', 1.15 + .06 * (g > 0)))]; [p.R.__setitem__('fin%d%s' % (i, S), blend(p.R['fin%d%s' % (i, S)], rot(Y, -g * .16 * i), c)) for i in range(4)]
        if .5 < s < 1.02: p.turn('bung', .05 * np.sin(s * 55), 0, .05 * np.sin(s * 47))
    # howl: lộn ngược, cánh khép quanh thân như kén, rung lên rồi bung hết cỡ
    act_('howl', 2.6, [0, .30, .60, .92, 1.05, 1.40, 1.85, 2.6], [None, (.05, 0, UP * .6, 0, .1, .1, 0, 0, .3, .1), (.12, 0, .0, 0, .3, .3, 0, 0, .0, .1), (.10, 0, .05, 0, .4, .4, 0, 0, .0, .15), (.16, .05, -.10, 0, -.45, -.35, 0, .95, -.2, -.15), (.15, .05, -.10, 0, -.40, -.30, 0, .8, -.2, -.1), (.10, 0, UP * .5, 0, 0, 0, 0, .2, .2, 0), None], [None, (.2, .5, .2, .5), (0, 0, 0, .3), (0, 0, 0, .3), (.35, -.35, -.3, -.15), (.25, -.25, -.25, -.1), (.35, 0, 0, 0), None], dict(strike=1.05), flipped)
    act_('hit', .55, [0, .11, .24, .55], [None, (-.08, -.14, UP - .35, .30, -.3, .3, .5, .7, .6, .35), (-.07, -.12, UP - .28, .25, -.2, .2, .4, .5, .5, .3), None], [None, [(.55, -.3, .3, .3), (.15, -.45, .4, .4)], [(.45, -.2, .2, .2), (.10, -.35, .3, .3)], None], {})

    def die(t):
        """Chới với, cánh cụp ngược lên trời, rơi ngồi trên cái bụng căng: bụng nảy như bóng hai lần rồi đổ nghiêng, cánh rũ phủ quanh, cằm gục."""
        s = t * 2.1; a = pulse(s, 0, .16, .28, .55); f = np.clip((s - .22) / .56, 0, 1) ** 2; b1 = np.sin(PI * np.clip((s - .78) / .30, 0, 1)); b2 = np.sin(PI * np.clip((s - 1.08) / .20, 0, 1)); d = smooth(1.02, 1.62, s); spin = .7 * smooth(.22, .78, s); H = J['hips'][1]; rest_ = (.418 * k) * (1 - d) + .285 * k * d
        p = Pose(sk); F.air(p, .05 * a - (H - rest_ - .02) * f + .17 * b1 + .05 * b2, .04 * f, UP * (1 - f) - .5 * a + (-.12 * (1 - d) + .10 * d) * f, 0, -.35 * a + .35 * f, .2 * a + .3 * d, .25 * d, .8 * a + .22 * d, .4 + .8 * f, 0); p.R['hips'] = rot(Y, spin) @ rot(Z, 1.02 * d) @ p.R['hips']; p.turn('bung', -.25 * a - .12 * b1, 0, .10 * b2)
        up_ = np.sin(PI * np.clip((s - .12) / .75, 0, 1)); wings(p, [(1.15 * up_, -.4 * up_, .4 * up_, .5 * up_), (.95 * up_, -.6 * up_, .6 * up_, .7 * up_)]); lay = smooth(.70, 1.45, s)
        for S, g_, dn, yw, cl in (('L', 1, (.86, .06, -.04), .55, .35), ('R', -1, (.24, .0, -.06), .70, .75)):
            for b, q, ya in (('wing1', dn[0], yw), ('wing2', dn[1], yw - .55), ('wing3', dn[2], yw + .15)): p.face(b + S, blend(p.glob(b + S)[0], rot(Y, spin + g_ * ya) @ rot(Z, -g_ * q), lay))
            for i in range(4): p.R['fin%d%s' % (i, S)] = blend(p.R.get('fin%d%s' % (i, S), np.eye(3)), rot(Y, -g_ * cl * (.12 + .26 * i)), lay)
        return p
    C.bake('die', die, 2.1, False)
    hit = lambda z: body.hit(V(0, .6, z)[None], A(0, -1, 0), 0.)[0]; S_ = (('L', 1), ('R', -1))
    fit = Fit(sk, (V(0, .238, .275), unit(A(0, 1, -.05)), Z, .062 * k, .070 * k, 'head'), [(hit(z), unit(A(0, 1, dz)), b, s_ * k) for z, dz, b, s_ in ((.12, .2, 'chest', .70), (.02, 0, 'chest', .80), (-.08, -.05, 'hips', .74), (-.19, -.2, 'hips', .55))], [(V(g * .145, .145, .085), unit(A(g * .5, 1, 0)), 'wing1' + S, .75 * k) for S, g in S_], [('wing2' + S, W2 * A(g, 1, 1), W3 * A(g, 1, 1), .026 * k) for S, g in S_] + [('shin' + S, J['shin'] * A(g, 1, 1), J['foot'] * A(g, 1, 1), .018 * k) for S, g in S_], (V(0, .095, .20), unit(A(0, .5, .8)), .118 * k, .118 * k, 'neck'), [(V(g * .016, .085, z), 'jaw', .7 * k) for g in (1, -1) for z in (.42, .37)], (V(0, -.03, 0), .42 * k, .42 * k, 'chest'), .76 * k, c, .034 * k)
    done('doi_do', sk, M, C, fit, dict(main='4a1a1e', second='7a2a2c', metal='7d756c', cloth='4a1a24', glow='ff4a22', pale='ece0cc'), 2.6, dict(walk=2.4, run=6.4))
