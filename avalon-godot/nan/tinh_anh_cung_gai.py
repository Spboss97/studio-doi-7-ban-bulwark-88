"""Cụ Gai Mọc Rễ: cây khô biết đi, lưng còng. Thân cây mọc xuyên lưng xoè tán gai ngang trời, có tổ chim, sọ chim và lục lạc hạt khô treo cành. Cung bện từ rễ, cao hơn thân. Chân trái đã hoá rễ."""
from tinh_anh import *
from beasts import plume
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
WD = dict(stuff=WOOD, slot=1)


def bark(p, amp=.012, f=9., seed=0.):
    """Vỏ cây: đẩy mặt theo thớ dọc, rãnh sâu tối, gờ sáng."""
    v = p.v; n = np.zeros_like(v); a, b, c = (v[p.f[:, i]] for i in range(3)); q = np.cross(b - a, c - a); [np.add.at(n, p.f[:, i], q) for i in range(3)]; n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9); r = (1 - np.abs(2 * fbm(v * A(1, .28, 1) + seed, f) - 1)) ** 2; p.v = v + n * (amp * (r - .45))[:, None]; p.col = p.col * (.45 + .85 * r)[:, None]; return p


def limb_(P, r, n=16, sides=8, seed=0, **kw):
    """Cành: ống cong, u bướu, thớ gỗ."""
    P = curve(P, n); g = np.random.default_rng(seed); R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r) * (1 + .16 * np.interp(np.arange(n), np.arange(0, n + 2, 3), g.uniform(-1, 1, len(np.arange(0, n + 2, 3))))); q = tube(P, R, sides, **{**WD, **kw}); return bark(q, .25 * R.mean(), 14., seed)


@ta
def cung_gai():
    h = Human(2.55, wide=1.0, limb=.98, headk=1.30, seed=43); k, up, J, M, sk, hk = h.k, h.up, h.J, h.M, h.sk, h.hk; V = lambda x, y, z: A(x * k, up(y), z * k); g = np.random.default_rng(12); thorn = lambda p, d, L, r=.13: horn([p, A(*p) + unit(A(*d)) * L * .6 + A(0, .10 * L, 0), A(*p) + unit(A(*d)) * L + A(0, .28 * L, 0)], r * L, 5, 5, slot=1, stuff=WOOD, col=(1.25, 1.15, 1.0))
    h.trunk.ball(V(0, 1.33, -.110), A(.165, .135, .110) * k, .07 * k)      # lưng còng
    n0 = len(M.parts); h.trousers(col='ffffff', slot=1, amp=.4, tris=5200, low=.05); h.shirt(.020, .98, .020, .95, col='ffffff', slot=1, amp=.4, tris=8200); [bark(q, .030 * k, 8., 3.) for q in M.parts[n0:]]
    h.hands('5a4634', glove=True, grow=.010, tris=2200)
    # váy lá khô và rêu, khố vải rách của người từng là ông lão
    h.skirt(up(1.02), up(.66), .10 * k, 7, .018 * k, 'e8e8e8', slot=2, grow=.050, a0=.42, a1=TAU - .42, rows=14, cols=60, thick=.012, edgefn=lambda Q: .12 * k * np.abs(np.sin(Q * 8 + 1)) + .05 * k * np.sin(Q * 19)); h.skirt(up(1.03), up(.50), .08 * k, 2, .012 * k, 'ffffff', slot=4, grow=.062, a0=-.42, a1=.42, rows=14, cols=16, thick=.012, edgefn=lambda Q: .10 * k * np.abs(np.sin(Q * 9)))
    # ---- đầu: khúc gỗ nứt đôi, mắt sáng trong khe
    c = Clay((-.15, -.13, -.15), (.15, .30, .20), .0048); c.ball((0, .115, .005), (.092, .125, .105), 0); c.cone((0, .20, -.01), (.012, .285, -.03), .070, .045, .04); c.cone((0, .135, .095), (0, .060, .150), .022, .017, .02); c.path([(-.080, .160, .070), (-.035, .148, .112), (0, .165, .108), (.035, .148, .112), (.080, .160, .070)], [.019] * 5, .016); c.cone((0, .03, .055), (0, -.07, .07), .052, .018, .03)
    for s in (1, -1): c.ball((s * .042, .116, .108), (.029, .017, .040), .006, '-', turn=rot(Z, -s * .30))
    c.path([(-.055, .028, .13), (-.02, .036, .13), (.02, .028, .13), (.055, .038, .13)], [.009] * 4, .004, '-'); c.path([(.010, .33, .02), (.004, .24, .08), (.014, .18, .115), (-.004, .12, .135), (.008, .07, .150)], [.012, .012, .010, .006, .003], .003, '-'); q = c.part(5200, stuff=WOOD, slot=1); bark(q, .011, 16., 7.); q.col = q.col * (1.15, 1.08, 1.); h.onhead(q)
    [h.onhead(deep_eye((s * .041, .116, .087), (s * .12, 0, 1), .0250, .12, 1.35, flat=(1.1, .70))) or h.onhead(orb_((s * .041, .116, .094), A(.021, .012, .013), 9, stuff=GLOW, slot=5, glow=1.4)) for s in (1, -1)]; h.onhead(tube(curve([(.010, .30, .035), (.004, .24, .066), (.012, .18, .092)], 8), [.007] * 7 + [.002], 5, stuff=GLOW, slot=5, glow=1.0))
    for s in (1, -1):
        for a_, b_, d_, r in (((.06, .22, .0), (.15, .28, .0), (.21, .40, -.04), .021), ((.08, .16, -.02), (.18, .17, -.02), (.27, .22, -.08), .015)): h.onhead(limb_([A(*a_) * A(s, 1, 1), A(*b_) * A(s, 1, 1), A(*d_) * A(s, 1, 1)], [r, r * .7, .003], 9, 6, 3)); h.onhead(thorn(A(*b_) * A(s, 1, 1), (s * .3, 1, .2), .08))
    n = 90; a = g.uniform(-1.25, 1.25, n); r0 = np.stack([np.sin(a) * .070, .045 - .05 * np.cos(a) + g.uniform(-.02, .02, n), .015 + np.cos(a) * .075], 1); br = locks(r0, np.stack([np.sin(a) * .3, -1 + 0 * a, .35 * np.cos(a) + .1], 1), .26 * g.uniform(.5, 1.15, n) * (.55 + .45 * np.cos(a)), .011, .4, 6, 4, (0, -1, .1), .5, .10, 5, slot=2, stuff=HAIR, vary=.3); h.onhead(br)      # râu rêu
    # ---- rễ quấn tay chân, vai mọc gai
    for S, s in (('L', 1), ('R', -1)):
        for a_, e_, b1, r0, tn in ((J['arm'], J['fore'], 'arm', .062, 1.6), (J['fore'], J['hand'], 'fore', .056, 1.9), (J['thigh'], J['shin'], 'thigh', .096, 1.3), (J['shin'], J['foot'], 'shin', .072, 1.6)):
            a_, e_ = a_ * A(s, 1, 1), e_ * A(s, 1, 1); R = frame(e_ - a_)
            for ph in (0, 2.6): t = np.linspace(.06, .90, 20); w = t * tn * TAU + ph; o = R[:, 0] * np.cos(w)[:, None] + R[:, 1] * np.sin(w)[:, None]; P = a_ + (e_ - a_) * t[:, None] + o * (r0 * k * (1 - .25 * t))[:, None]; M.add(bark(tube(P, .0165 * k - .004 * t, 6, col=(.8, .72, .65), **WD), .004, 20.), b1 + S, soft=0); [M.add(thorn(P[i], o[i] - unit(e_ - a_) * .3, .075 * k), b1 + S, soft=0) for i in range(2, 20, 6)]
        S0 = J['arm'] * A(s, 1, 1) + A(s * .015, .040, 0) * k; M.add(bark(orb_(S0, A(.098, .080, .095) * k, 14, **WD), .02 * k, 9., s), 'clavi' + S, soft=0); [M.add(thorn(S0 + A(s * .05 + np.cos(w) * .03, .04, np.sin(w) * .05) * k, (s * .8 + .3 * np.cos(w), .8, .7 * np.sin(w)), (.17 + .07 * (i == 0)) * k), 'clavi' + S, soft=0) for i, w in enumerate((0, 1.5, 3.1, 4.6))]
    for ph, y0_, y1_, tn in ((0., .98, 1.44, 1.35), (2.2, .98, 1.40, -1.2), (4.1, 1.00, 1.46, 1.1)):
        t = np.linspace(0, 1, 34); w = ph + t * tn * TAU; yy = up(y0_) + (up(y1_) - up(y0_)) * t; o = np.stack([np.sin(w), 0 * w, np.cos(w)], 1); P = h.trunk.hit(o * .9 + Y * yy[:, None], -o, .030 * k, 1.2); P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4; M.add(bark(tube(P, np.linspace(.024, .013, 34) * k, 7, col=(.82, .74, .66), **WD), .005, 18., ph), h.TR, eps=.05); [M.add(thorn(P[i], o[i] + Y * .3, .10 * k), h.TR, eps=.05, soft=0) for i in range(5, 32, 6)]
    # ---- bàn chân: phải là móng rễ, trái là cả bụi rễ lê trên đất
    for S, s in (('L', 1), ('R', -1)):
        F = J['foot'] * A(s, 1, 1); big = S == 'L'; an = np.linspace(-1.9, 1.9, 5) if not big else np.linspace(-2.9, 2.5, 9)
        for i, a in enumerate(an): L = g.uniform(.17, .22) * k if not big else g.uniform(.22, .40) * k; dr = A(np.sin(a), 0, np.cos(a)); M.add(limb_([F + A(0, .07 * k, 0) + dr * .03 * k, F * A(1, 0, 1) + dr * L * .45 + A(0, .050 * k, 0), F * A(1, 0, 1) + dr * L * .8 + X * g.uniform(-.03, .03) + A(0, .022 * k, 0), F * A(1, 0, 1) + dr * L * 1.1 + A(0, .012, 0)], [.052 * k, .036 * k, .022 * k, .005], 10, 7, i + 20 * big), 'foot' + S, soft=0)
        M.add(bark(orb_(F + A(0, .02 * k, 0), A(.075, .085, .085) * k * (1.35 if big else 1), 12, **WD), .016 * k, 10.), 'foot' + S, soft=0)
    # ---- cây mọc xuyên lưng
    b0, b1, b2 = V(0, 1.10, -.13), V(.02, 1.50, -.34), V(-.01, 1.80, -.30); sk.add('cay', 'chest', b0, b2, .07); sk.add('canhL', 'cay', b2 + A(.10, 0, 0)); sk.add('canhR', 'cay', b2 + A(-.10, 0, 0)); pad(sk, M); wood = {'cay': [limb_([b0, (b0 + b1) / 2 + A(.03, 0, -.05), b1, b2 + A(0, .06, 0)], [.115 * k, .100 * k, .082 * k, .060 * k], 18, 11, 1)], 'canhL': [], 'canhR': []}; leaf = {b: [] for b in wood}; tips_ = []
    for i, (e, r) in enumerate((((1.12, .20, .02), .046), ((.78, .42, .42), .040), ((.72, .34, -.50), .040), ((-1.16, .26, -.04), .046), ((-.80, .40, .38), .040), ((-.66, .44, -.52), .040), ((.10, .62, .05), .036), ((-.05, .46, -.62), .036))):
        e = A(*e); bn = 'canhL' if e[0] > .2 else 'canhR' if e[0] < -.2 else 'cay'; s0 = b2 + A(np.sign(e[0]) * .03 * (abs(e[0]) > .2), -.05 * (i % 3), 0); P = curve([s0, s0 + e * A(.35, .75, .35), s0 + e * A(.72, .85, .72) + A(0, .03, 0), s0 + e], 20); wood[bn].append(limb_(P[::3], [r * k, r * .75 * k, r * .45 * k, .006], 16, 7, i + 40)); tips_.append(P)
        for j, u in enumerate((6, 9, 12, 15, 17, 19)):
            q = P[u]; d = unit(A(e[2] * (-1) ** j * 1.2 + e[0] * .5, g.uniform(.15, .75), -e[0] * (-1) ** j * 1.2 + e[2] * .5)); L = g.uniform(.20, .40) * (1 - .3 * (u == 19)); tw = curve([q, q + d * L * .5 + A(0, .03, 0), q + d * L + A(0, .10 * L, 0)], 7); wood[bn].append(tube(tw, np.linspace(.017, .004, 7), 5, **WD)); wood[bn].append(thorn(q, d * A(-1, 1, -1), .13, .11)); wood[bn].append(thorn(tw[3], np.cross(d, Y) + A(0, .4, 0), .11, .11))
            for m_ in range(6): z = tw[int(g.integers(2, 7))]; dl = unit(d * .5 + g.normal(size=3) * A(.8, .45, .8)); leaf[bn].append(plume(z, dl, unit(Y + g.normal(size=3) * .3), g.uniform(.10, .19), g.uniform(.026, .040), .30, 4, slot=2, col=np.ones(3) * g.uniform(.65, 1.3)))
    for b in wood: M.add(join(wood[b] + leaf[b]), b, soft=0)
    # tổ chim với ba quả trứng, trên cành phải
    nb = tips_[4][10] + A(0, .055, 0); st = []
    for i in range(70): a = g.uniform(0, TAU); r_ = g.uniform(.095, .145); y = g.uniform(-.045, .050); q = nb + A(np.sin(a) * r_, y, np.cos(a) * r_); d = A(np.cos(a), g.uniform(-.25, .25), -np.sin(a)); st.append(tube([q - d * .10, q + A(np.sin(a), 0, np.cos(a)) * .015, q + d * .10], .0055, 4, stuff=WOOD, col=hexc('8a6f4c') * g.uniform(.6, 1.2)))
    st += [lathe([(0, -.05), (.09, -.04), (.13, .0), (.10, .0), (0, -.02)][::-1], 12, stuff=WOOD, col=hexc('5a452e')).map(None, nb)] + [orb_(nb + A(np.sin(a) * .042, .022, np.cos(a) * .042), A(.034, .045, .034), 9, stuff=BONE, slot=6, col=(.80, .95, 1.)) for a in (0, 2.1, 4.2)]; M.add(join(st), 'canhR', soft=0)
    # sọ chim và lục lạc hạt khô treo cành
    def birdskull(): c = Clay((-.07, -.13, -.07), (.07, .03, .16), .0045); c.ball((0, -.055, 0), (.044, .042, .052), 0); c.cone((0, -.062, .035), (0, -.090, .135), .024, .004, .02); c.ball((.030, -.050, .022), (.018, .018, .018), .004, '-', sym=True); q = c.part(700, stuff=BONE, slot=6, col=(1.05, 1.0, .92)); return join([q] + [orb_((s * .026, -.050, .020), .010, 6, stuff=GLOW, slot=5, glow=.9) for s in (1, -1)])
    pod = lambda: join([orb_((np.sin(a) * .030, -.04 - .035 * (i % 3), np.cos(a) * .030), A(.026, .034, .026), 7, stuff=WOOD, col=hexc('9a6a3a') * (.8 + .1 * (i % 4))) for i, a in enumerate(np.linspace(0, 5.6, 7))]); ln = lambda P: rope(P, .0065, '9a8458', 5)
    for i, (t_, u, dr, th) in enumerate(((0, 16, .30, birdskull()), (0, 10, .20, pod()), (3, 17, .26, birdskull()), (3, 11, .34, pod()), (1, 17, .24, pod()), (4, 17, .30, birdskull()), (2, 16, .22, birdskull()))): q = tips_[t_][u]; hang(sk, M, 'treo%d_' % i, 'canhL' if q[0] > 0 else 'canhR', q, dr, th.map(None, (0, 0, 0), 1.35), 2, ln, dict(stiff=.35, drag=.18, grav=2.2), bob=.14)
    # ---- cung bện từ ba sợi rễ, dây gân; tên là cành gai
    BS = 1.72; gl = h.grip.copy(); toZ = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]); ba = .15 * BS; f2 = lambda q: q @ toZ.T + gl; ends = [f2(A(0, s * .16 * BS, 0)) for s in (1, -1)]; tps = [A(0, s * .74 * BS, -ba) for s in (1, -1)]; sk.add('bowU', 'itemL', ends[0], f2(tps[0]), .02); sk.add('bowD', 'itemL', ends[1], f2(tps[1]), .02); sk.add('nock', 'itemL', f2(A(0, 0, -ba)), None, .01); pad(sk, M)
    core = lambda s: np.array([(0, s * .0, .0), (0, s * .14, .003), (0, s * .34, .045), (0, s * .58, -.02), (0, s * .74, -.15), (0, s * .84, -.13)]) * BS
    M.add(tube([[0, -.16 * BS, .004], [0, 0, -.004], [0, .16 * BS, .004]], [.030, .027, .030], 9, n=11, **WD).map(toZ, gl), 'itemL', soft=0); M.add(tube(np.stack([np.cos(np.linspace(0, 9 * TAU, 60)) * .030, np.linspace(-.10, .10, 60), np.sin(np.linspace(0, 9 * TAU, 60)) * .030], 1), .006, 4, stuff=LEATHER, col=hexc('3a2a1c')).map(toZ, gl), 'itemL', soft=0)
    for s, B in ((1, 'bowU'), (-1, 'bowD')):
        P = curve(core(s)[1:], 30); t = np.linspace(0, 1, 30)
        for ph in range(3): w = t * 3.5 * TAU + ph * TAU / 3; M.add(bark(tube(P + np.stack([np.cos(w), 0 * w, np.sin(w)], 1) * (.021 * (1 - .75 * t))[:, None], .019 - .012 * t, 6, col=(.85 + .15 * ph,) * 3, **WD), .004, 22.).map(toZ, gl), B, soft=0)
        [M.add(thorn(P[i], (np.sin(i * 2.), .3 * s, 1.), .12, .12).map(toZ, gl), B, soft=0) for i in range(4, 28, 4)]; [M.add(plume(P[27], unit(A(x, s, .4)), Z, .15, .032, .3, 4, slot=2).map(toZ, gl), B, soft=0) for x in (-.6, 0, .6)]
        q = tube(np.linspace(tps[0 if s > 0 else 1], (0, 0, -ba), 9), .0042, 5, stuff=CLOTH, col=hexc('e6dcc0')).map(toZ, gl); W_ = np.zeros((len(q.v), len(sk.names))); t = np.clip(np.linalg.norm(q.v - f2(tps[0 if s > 0 else 1]), axis=1) / np.linalg.norm(tps[0] - A(0, 0, -ba)), 0, 1); W_[:, sk.i(B)] = 1 - t; W_[:, sk.i('nock')] = t; M.add(q, w=W_)
    AS = 1.55; arrow = lambda: join([limb_([(0, -.42 * AS, 0), (.006, 0, .004), (0, .34 * AS, 0)], [.011, .012, .010], 8, 5, 2), horn([(0, .30 * AS, 0), (0, .38 * AS, 0), (0, .48 * AS, 0)], .024, 6, 6, slot=6, stuff=BONE), orb_((0, .31 * AS, 0), .024, 7, stuff=GLOW, slot=5, glow=.9)] + [thorn(A(0, (.26 - .06 * i) * AS, 0), (np.cos(i * 2.1), .5, np.sin(i * 2.1)), .06, .13) for i in range(4)] + [plume(A(0, (-.40 + .04 * i) * AS, 0), unit(A(np.cos(w), .9, np.sin(w))), unit(A(-np.sin(w), 0, np.cos(w))), .13, .026, .1, 4, slot=2) for i in range(2) for w in (0, 2.1, 4.2)])
    Qp, Qd = V(-.10, 1.10, -.21), unit(A(-.42, 1, -.12)); RQ = clans.onto(Qd); M.add(bark(lathe([(0, -.34), (.070, -.34), (.082, -.30), (.076, .0), (.092, .22), (.076, .22), (.060, .16), (0, .16)], 14, **WD), .012, 12.).map(RQ, Qp), 'chest', soft=0); [M.add(arrow().map(RQ @ rot(Y, w) @ rot(X, PI), Qp + RQ @ A(np.cos(w) * .036, .16 + .04 * np.sin(w * 3), np.sin(w) * .036)), 'chest', soft=0) for w in (0, 1.6, 3.1, 4.6)]
    sk.add('arrow', 'chest', Qp + RQ @ A(0, .10, 0)); pad(sk, M); M.add(arrow().map(RQ, sk.at('arrow')), 'arrow', soft=0)
    flows(sk, 'chest', [V(.25, 1.40, -.16), V(0, 1.44, -.26), V(-.25, 1.40, -.16)], A(0, -.30, -.05) * k); sk.add('orbit', 'root', (0, up(1.05), 0)); pad(sk, M); sk.meta['looks_at'] = False; sk.meta['flies'] = ['arrow']; sk.meta['lights'] = [dict(bone='head', off=[0, .15, .25], col='slot5', range=4., power=.8)]

    # ================================================================ động tác
    m = Mover(h, .34, dict(feet=((.10, .14), (.08, -.14)), turn=-.35, bend=.10)); C = Clips(sk)
    N = (.30, -.32, 0, 0, -.07, 0, .06, -.10, -.22, .30, .10, .18, 0, 0, .09, -.16, 0, .2)
    REST = dict(L=(.24, 1.02, .36), up_=(.22, 1, .16), look=(.35, -.05, 1), Rg=(-.26, 1.00, .22))

    def tree(p, t, a=.03, back=0., side=0.):
        p.turn('cay', -.35 * back + .4 * a * wave(t, 1, .2), 0, side + .5 * a * wave(t, 1)); p.turn('canhL', 0, 0, a * wave(t, 2, .15) - .10 * back); p.turn('canhR', 0, 0, -a * wave(t, 2, .3) + .10 * back); return p

    def shoot(p, L, up_, look, Rg, string=0., arrow_=0, d=None):
        """L: nắm tay cầm cung, up_: dọc cung, look: hướng ngắm. string 1: dây trong tay phải. arrow_: 0 trong ống, 1 trên tay, hơn 1 đã bay."""
        u = unit(A(*up_)); f = A(*look); f = unit(f - u * (f @ u)); m.grip(p, 'L', L, u, f, elbow=(.7, -.6, -.4)); GI, qI = p.glob('itemL'); on = bool(arrow_) or string > .5; m.hand(p, 'R', Rg, (-.9, .15, -.6), curl=1.1 if on else .5, along=unit(A(*L) - A(*Rg)) if on else None, palm=(.6, 0, .1) if on else None); fist = p.glob('fingR')[1]; rest = GI @ (sk.off('nock')) + qI
        if string > 0: place(p, 'nock', GI, rest * (1 - string) + fist * string); bend = min(np.linalg.norm(fist - rest) * string * .42 / BS, .30); p.turn('bowU', -bend); p.turn('bowD', bend)
        if arrow_: dv = unit(qI - fist) if d is None else unit(A(*d)); place(p, 'arrow', clans.onto(dv) @ RQ.T, fist + dv * (.40 * AS + max(arrow_ - 1, 0)))
        return p
    rest = lambda p, t, n=1: shoot(p, A(*REST['L']) + A(0, .008 * wave(t, n), 0), REST['up_'], REST['look'], A(*REST['Rg']) + A(0, .010 * wave(t, n, .1), .03 * wave(t, 1) * (n > 1)))

    def arms(p, t, mode):
        if mode in ('walk', 'run'):      # bàn chân rễ không gập mũi được: giữ gần như nằm ngang, cả bụi rễ nhấc theo
            for S in 'LR': G, _ = p.glob('foot' + S); f = G @ Z; p.face('foot' + S, blend(G, rot(Y, np.arctan2(f[0], f[2])), .92))
        return tree(rest(p, t, 1 if mode == 'idle' else 2), t, .03 if mode == 'idle' else .05)
    fight(m, C, arms, dict(stride=.44, lift=.045, lean=.14, sway=.045, width=.05, bob=.022), dict(speed=3.6, stride=.70, lift=.13, lean=.26, bob=.034, duty=.42, width=.04), 1.15, 3.8); struck(m, C, N, arms, .6)
    DR = (.10, -1.05, 0, 0, -.10, .02, .04, -.40, -.06, 1.28, .12, .26, 0, 0, .10, -.24, 0, .15); LO = (.44, -1.05, .06, 0, -.24, .04, .10, -.40, -.26, 1.26, .16, .34, 0, 0, .12, -.30, 0, .5); HI = (-.26, -.95, .04, 0, -.12, -.02, -.02, -.40, -.42, 1.20, .12, .24, 0, 0, .10, -.26, 0, .15)

    def draws(secs, shots, aim, Lh, ch, up_, back=0., first=0.):
        """shots: các lúc buông dây (giây). Trước mỗi lần là rút tên, lắp, kéo; sau là tay văng ra sau."""
        aim = unit(A(*aim)); ks = [(0, REST['L'], REST['up_'], REST['look'], REST['Rg'])]; mid_ = A(*Lh) * .85 + A(-.05, .02, .02)
        for i, s in enumerate(shots): p0 = 0 if i == 0 else shots[i - 1]; w = s - p0; ks += [(p0 + w * .30, (A(*REST['L']) * .5 + A(*Lh) * .5) if i == 0 else Lh, up_, aim, (-.24, 1.50, -.10)), (p0 + w * .52, mid_ if i == 0 else Lh, up_, aim, A(*Lh) + aim * -.20 + A(-.05, -.02, 0)), (p0 + w * .82, Lh, up_, aim, ch), (s, Lh, up_, aim, ch), (s + .06, A(*Lh) + aim * .03, up_, aim, A(*ch) + A(-.07, .03, -.12))]
        ks += [(secs, REST['L'], REST['up_'], REST['look'], REST['Rg'])]; T = [q[0] / secs for q in ks]; col = [[tuple(q[j]) for q in ks] for j in (1, 2, 3, 4)]

        def f(p, t):
            s = t * secs; st, ar = 0., 0
            for i, q in enumerate(shots):
                p0 = 0 if i == 0 else shots[i - 1]; w = q - p0
                if p0 + w * .30 < s < q: ar = 1.; st = 1. if s >= p0 + w * .52 else 0.
                elif q <= s < q + min(.16, .3 * w): ar = 1 + (s - q) * 40
            fly = ar > 1; shoot(p, kf(t, T, col[0]), kf(t, T, col[1]), kf(t, T, col[2]), kf(t, T, col[3]), st, ar, aim if fly else None); jolt = sum(np.exp(-(s - q) * 8) * np.sin((s - q) * 40) for q in shots if s >= q); return tree(p, t, .03 + .05 * min(abs(jolt), 1), back * float(smooth(.0, .22, t) * (1 - smooth(.78, .98, t))), .05 * jolt)
        return f
    act(m, C, 'attack1', 1.6, *steps([0, .16, .34, .47, .56, 1], [N, (.20, -.6, 0, 0, -.08, 0, .04, -.2, -.1, .7, .11, .20, 0, 0, .10, -.20, 0, .15), DR, DR, DR, N]), draws(1.6, [.76], (.02, -.02, 1), (.05, 1.44, .60), (-.10, 1.46, .02), (.14, 1, 0)), dict(strike=.76))
    act(m, C, 'attack2', 1.7, *steps([0, .16, .34, .46, .56, 1], [N, (.34, -.6, 0, 0, -.12, 0, .08, -.2, -.2, .7, .12, .24, 0, 0, .11, -.22, 0, .25), LO, LO, LO, N]), draws(1.7, [.78], (.0, -.10, 1), (.12, 1.16, .66), (-.10, 1.22, .08), (-1, .42, .0)), dict(strike=.78))
    sh = [1.05, 1.60, 2.15]; act(m, C, 'howl', 3.0, *steps([0, .14, .30, .72, .80, 1], [N, (.34, -.5, 0, 0, -.16, 0, .06, -.2, -.1, .6, .12, .22, .0, 0, .10, -.24, 0, .15), HI, HI, HI, N]), draws(3.0, sh, (.04, 1., .62), (.05, 1.80, .35), (-.11, 1.41, .05), (.12, .55, -1), .6), dict(strike=sh[0], strike2=sh[1], strike3=sh[2]))

    def die(p, t):
        """Gối gãy trước, thân đổ sấp, tán cây đập xuống sau cùng; cây cung văng nằm cạnh tay."""
        w = smooth(.12, .72, t); R, q = p.glob('chest'); L0 = (q + R @ (A(.24, 1.02, .36) * k - A(0, up(1.21), 0))) / k; Lg = A(.52, .060, .62); L = L0 * (1 - w) + Lg * w; wu = smooth(.04, .46, t); u = unit(unit(A(.22, 1, .16)) * (1 - wu) + A(.75, .02, .65) * wu); L[1] = max(L[1], .06 + 1.42 * abs(u[1]) / k); f = unit(A(.35, -.05, 1)) * (1 - wu) + A(-.65, .0, .75) * wu; f = unit(f - u * (u @ f)); m.grip(p, 'L', L, u, f, elbow=(.8, .1, -.5)); g0 = (q + R @ (A(-.26, 1.0, .22) * k - A(0, up(1.21), 0))) / k; g1 = A(-.42, .055, .55); G_ = g0 * (1 - w) + g1 * w; G_[1] = max(G_[1], .055); m.hand(p, 'R', G_, (-.9, .3, -.3), curl=.4, along=unit(A(-.1, 0, 1)), palm=(0, -1, 0))
        for S in 'LR': G, _ = p.glob('foot' + S); f = G @ Z; p.face('foot' + S, rot(Y, .15 if S == 'L' else -.2)); clear(p, 'thigh' + S, 'shin' + S, 'foot' + S, [('foot' + S, A(0, -sk.at('footL')[1], 0))], .0)      # bụi rễ ở lại, bám nguyên trên đất
        b = smooth(.50, .86, t) ** 1.5; bo = np.sin(PI * np.clip((t - .86) / .10, 0, 1)); G0, _ = p.glob('cay'); p.face('cay', blend(G0 @ p.R.get('cay', np.eye(3)) if False else G0, rot(Y, .25) @ rot(X, 1.30), b * (1 - .04 * bo))); [p.turn('canh' + S, 0, 0, -s * .12 * bo) for S, s in (("L", 1), ("R", -1))]; return p
    collapse(m, C, N, die, 2.0)
    fit = manfit(h, .270, .100, .108, .060, 1.35, .090, .070, 'head', (.150, .135), (.60, .90), 1.05, forearm=.070, shin=.078)
    done('cung_gai', sk, M, C, fit, dict(main='6b5640', second='6c6630', metal='8a8478', cloth='5a3a2a', glow='c8ff5a', pale='cfc0a0'), 2.55, dict(walk=1.15, run=3.6))
