"""Chương 8, Đồng Băng Camlann: Sigrun, người nhặt tên lính ngã xuống. To, chậm; bó gươm gãy và cờ rách xoè sau lưng như lông nhím, áo lông trắng xám nhiều lớp, dây thẻ tên."""
from npc import *

FUR, FUR2, HIDE, ICE, FROST = 'd8d3c6', '9b958c', '6a5c50', '58798c', 'eef4f7'


def broken(L, w=.022, seed=0):
    """Một thanh gươm gãy: chuôi ở trên, lưỡi cụt cắm xuống bó. Gốc ở chắn tay."""
    g = np.random.default_rng(seed); q = [slab(np.array([[-w, 0], [w, 0], [w * .92, -L * .9], [w * .2, -L], [-w * .35, -L * .93], [-w * .9, -L * .97]])[::-1], .007, .003, stuff=METAL, col=STEEL * g.uniform(.62, .85)), box((0, .008, 0), (.120 + .03 * g.random(), .018, .020), None, .004, stuff=METAL, col=(IRON, BRASS * .8)[seed % 2]), tube([[0, .015, 0], [0, .115, 0]], .0115, 7, n=4, stuff=LEATHER, col=C_(('3c2a20', '5b2a28', '2c3a4a')[seed % 3])), lathe([(0, .150), (.014, .145), (.019, .130), (.014, .116), (0, .112)], 9, stuff=METAL, col=(IRON, BRASS * .8)[seed % 2])]
    return smear(join(q), FROST, .55, 22., .45, .65, seed)


def helmet():
    """Mũ sắt của một người lính, thấy được bên trong có khắc tên."""
    q = [lathe([(.112, -.075), (.121, -.074), (.124, -.02), (.114, .048), (.078, .104), (.030, .132), (0, .138)], 20, stuff=METAL, col=STEEL * .72), lathe([(0, .128), (.070, .096), (.104, .044), (.113, -.02), (.112, -.075)], 20, stuff=LEATHER, col=C_('4a392c')), tube(ringpts(22, .1235, None, -.060), np.tile([.004, .014], (22, 1)), 6, closed=True, ref=ringout(22), stuff=METAL, col=BRASS * .75), slab([(-.012, 0), (.012, 0), (.016, -.085), (0, -.100), (-.016, -.085)], .009, .003, stuff=METAL, col=BRASS * .75).map(None, (0, -.050, .127)), lathe([(0, .165), (.006, .160), (.012, .138), (0, .134)], 8, stuff=METAL, col=BRASS * .75)]
    for w in (0, PI / 2): a = np.linspace(-1.25, 1.25, 11); P = np.stack([np.sin(a) * .119, -.014 + np.cos(a) * .152, 0 * a], 1); q.append(tube(P @ rot((0, 1, 0), w).T, np.tile([.004, .010], (11, 1)), 5, ref=P @ rot((0, 1, 0), w).T, stuff=METAL, col=STEEL * .55))
    q += [box((-.028 + .014 * i, .010 - .003 * (i % 2), -.106), (.003, .022 + .006 * (i % 3), .003), rot((0, 0, 1), .3 * (-1) ** i), .0008, stuff=METAL, col=C_('d8b56a'), glow=.15) for i in range(5)]
    return smear(join(q), '7a4a30', .5, 16., .52, .70)


def npc_08():
    h = Human(1.86, fem=.55, headk=1.10, wide=1.20, belly=.30, limb=1.16, bust=.7, seed=283); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'd8a68c'; hd = J['head']; hk = h.hk
    face(h, dict(jaw=1.06, chin=1.02, brow=.95, nose=1.12, nosew=1.12, bridge=.4, cheek=1.12, fat=.35, age=.50, fem=.55, eye=1.02, open=.80, iris='7fb0cc', haircol='cdbb92', browcol='b7a578', browthick=1.2, lips='a4625a', lip=.95, mouthw=1.05, ruddy=1.8), SK, hollow=.2, mat='npc_08')
    cl = h.h['clay']; g = np.random.default_rng(8)
    # tóc vàng tro chải lệch về hai bím to rủ trước ngực, đuôi bím đóng băng
    line = H.fringe(.172, .092, .028); h.onhead(H.cap(h.h, line, .006, 2200, C_('b39f72') * .75))
    for s_ in (1, -1):
        B = A(s_ * .083, .070, -.030); q = combed(h, lambda p: np.minimum(line(p), s_ * p[:, 0] + .006), B, 60, .0150, .0085, 'bfae84', 'ded2ae', 5 + s_, .05); h.onhead(q); P0 = hd + B * hk; pts = [P0, P0 + A(s_ * .035, -.11, .050) * k, P0 + A(s_ * .020, -.21, .135) * k, P0 + A(-s_ * .004, -.36, .170) * k, P0 + A(-s_ * .012, -.53, .175) * k]; ch = h.sk.chain('braid' + ('L' if s_ > 0 else 'R'), 'head', pts, .03, stiff=1.0, drag=.45, grav=.4, kind='hair'); [setattr(z, 'w', np.pad(z.w, ((0, 0), (0, len(h.sk.names) - z.w.shape[1])))) for z in M.parts]
        n = 28; t = np.linspace(0, 1, n); P = curve(pts, n); r = np.interp(t, [0, .1, .85, .93, 1], [.020, .026, .021, .010, .018]) * k
        for j in range(3): ph = t * 26 + j * TAU / 3; q = tube(P + np.stack([np.cos(ph) * r * .62, 0 * t, np.sin(2 * ph) * r * .32], 1), np.stack([r * .60, r * .66], 1), 5, stuff=HAIR, col=C_('c9b88c')); f = np.repeat(t, 6)[:len(q.v)]; f = np.r_[f, np.ones(len(q.v) - len(f))]; q.col = mix(q.col, C_(FROST), .7 * smooth(.70, 1., f)[:, None]); M.add(q, w=along(h.sk, q, ch, np.clip((P0[1] - q.v[:, 1]) / (P0[1] - pts[-1][1]), 0, 1), 'head'))
        for f in (.10, .90): i = int(f * n); M.add(tube(P[i - 1:i + 2], .025 * k if f < .5 else .017 * k, 9, stuff=METAL, col=IRON * 1.2), ch[0] if f < .5 else ch[-1], soft=0)
    # kính tuyết bằng xương đẩy lên trán
    a = np.linspace(-.92, .92, 17); o = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); P = cl.hit(o * .24 + A(0, .168, -.01), -o, .017); P[:, 1] += .004 * np.cos(a * 3.4); h.onhead(tube(P, np.stack([np.full(17, .0055), .020 * (1 - .35 * np.exp(-(a / .16) ** 2)) * np.clip(1.25 - np.abs(a), .45, 1)], 1), 8, ref=o + A(0, .35, 0), shape=SQ, stuff=BONE, col=C_('eadfc4')))
    for s_ in (1, -1): b_ = np.linspace(.20, .66, 7) * s_; o = np.stack([np.sin(b_), 0 * b_, np.cos(b_)], 1); q = cl.hit(o * .24 + A(0, .170, -.01), -o, .0215); h.onhead(tube(q, np.tile([.0022, .0036], (7, 1)), 5, ref=o, stuff=LEATHER, col=C_('1c1512')))
    browband(h, .166, .006, .006, .003, .014, '5a4030', 30)
    # quần da, ủng lông; áo da dày, váy da hai lớp, thắt lưng rộng màu băng
    h.trousers(col='4d443d', low=.24, tris=4200, loose=.008); h.boots(.42, '574639', straps=2, buckle=IRON, grow=.030); m_ = J['shin'] * .75 + J['foot'] * .25; a = circ(26); M_ = lambda y, r: np.stack([m_[0] + np.sin(a) * r * k, np.full(26, y * k), m_[2] - .006 + np.cos(a) * r * k], 1); LOCK[:] = [3, 3]; [h.furband(np.concatenate([M_(y, r)] * 2)[:27], 34, .085 * k, .021, c_, ['shinL', 'footL'], seed=int(y * 100), mirror=True, tipcol=FROST, droop=.9) for y, r, c_ in ((.42, .088, FUR2), (.32, .086, FUR))]; LOCK[:] = [5, 4]
    with fine(.62): co = h.shirt(.040, .93, .030, .92, col=HIDE, amp=1.2, tris=7600, stuff=LEATHER, open_neck=1.47)
    smear(last(h)[0], '8b7a68', .5, 9.); s, G = h.skirt(up(1.03), up(.40), .15, 7, .018, HIDE, grow=.050, rows=12, cols=48, trim=ICE, trimw=.12, thick=.008, stuff=LEATHER); smear(s, '8b7a68', .5, 8.); smear(s, FROST, .55, 12., .45, .7, by=lambda v: smooth(up(.65), up(.42), v[:, 1]))
    s2, G2 = h.skirt(up(1.04), up(.72), .12, 6, .012, ICE, grow=.066, rows=7, cols=42, trim='c7ccc9', trimw=.10, thick=.006); smear(s2, '3f5a6c', .5, 10.); b, p, n = h.band(co.core, up(1.045), .066, .010, '3f3029', ['hips', 'spine'], lift=.026); h.buckle(p[0], n[0], .040, IRON * 1.3, 'hips', round_=True)
    # lông: gấu váy, gấu áo ngắn, cổ tay, ba tầng trên vai
    LOCK[:] = [3, 3]      # lông: ít đốt, ba cạnh, nhìn xa vẫn dày
    def fur(P, n, L, wd, c_, bind, seed, **o): h.furband(P, n, L * k, wd, c_, bind, seed=seed, tipcol=FROST, **o)
    n0 = len(M.parts); g_ = np.random.default_rng(5); P = G2[-1]; i = np.linspace(0, len(P) - 1.01, 112); q = P[i.astype(int)]; o = unit((q - q.mean(0)) * [1, 0, 1]); q = locks(q + A(0, .01, 0), o + g_.normal(size=q.shape) * .35 + A(0, -.3, 0), .080 * k * g_.uniform(.7, 1.2, len(q)), .021, .45, 4, 4, (0, -1, 0), .8, .05, 3, col=C_(FUR), tipcol=C_(FROST), stuff=HAIR); h.hang(q, np.full(len(q.v), .55), 1., up(1.04))
    a = circ(40)
    for y, rx, rz, L, n_, c_, wd in ((1.335, .262, .165, .130, 92, FUR2, .027), (1.405, .218, .148, .125, 90, FUR, .027), (1.462, .148, .122, .105, 82, FUR2, .024), (1.490, .110, .100, .085, 60, FUR, .021)):
        P = np.stack([np.sin(a) * rx * 1.10, up(y) / k - .012 * np.cos(a) + 0 * a, -.012 + np.cos(a) * rz], 1) * k; P = co.core.onto(P, .006) if rx > .12 else P; fur(np.concatenate([P, P[:1]]), n_, L, wd, c_, ['chest', 'neck', 'claviL', 'claviR'], int(y * 1000), droop=.75)
    X = frame(h.d2); e = circ(20); m_ = J['fore'] + (J['hand'] - J['fore']) * .86; P = m_ + (X[:, 0] * np.cos(e)[:, None] + X[:, 1] * np.sin(e)[:, None]) * .058 * k; fur(np.concatenate([P, P[:1]]), 42, .070, .020, FUR, ['foreL'], 9, mirror=True, bendto=h.d2, droop=.5)
    LOCK[:] = [5, 4]; h.hands('4a3c34', glove=True, grow=.004, tris=2700)
    # bó gươm gãy và cờ rách: xoè quạt sau lưng, buộc trong tấm da
    O = A(0, up(1.02), -.255 * k); q = []; g = np.random.default_rng(12)
    for i, w in enumerate(np.linspace(-1.12, 1.12, 11)): d = unit(A(np.sin(w), np.cos(w), -.34 - .10 * (i % 2))); L = .60 + .13 * (i % 3) - .12 * abs(w); R = clansonto(d) @ rot((0, 1, 0), g.uniform(-.5, .5)); q.append(broken(L - .02, seed=i).map(R, O + d * L * k + A(0, 0, -.025 * (i % 3)), k))
    put(h, q, 'chest'); poles = []
    for j, (w, L, c1, c2) in enumerate(((-.52, 1.06, '8d2f35', 'c9b27a'), (.13, 1.20, '31557f', 'd9dce0'), (.66, 1.02, '7a2b30', 'c9b27a'))):
        d = unit(A(np.sin(w), np.cos(w), -.26 - .05 * j)); T = O + d * L * k + A(0, 0, -.05); poles += [tube([O - d * .22 + A(0, 0, -.05), O + d * L * .5 * k + A(0, 0, -.05), T], .0125, 7, stuff=WOOD, col=C_('5d4632')), spike_(T, d)]; ch = h.sk.chain('flag%d_' % j, 'chest', [T - d * .04 + A(0, -.17 * i, -.035 * i) for i in range(4)], .02, stiff=.4, drag=.35, grav=.6, kind='cape'); [setattr(z, 'w', np.pad(z.w, ((0, 0), (0, len(h.sk.names) - z.w.shape[1])))) for z in M.parts]
        u, v = np.linspace(0, 1, 10), np.linspace(0, 1, 9); sd = 1 if w > 0 else -1; torn = np.random.default_rng(j).uniform(-.10, .06, 10); Gf = np.stack([np.stack([T - d * (.04 + .24 * uu) + A(sd * .015 * np.sin(vv * 7 + uu * 3), -(.50 + tt) * vv, -.10 * vv + .022 * np.sin(uu * 9 + vv * 4)) for uu, tt in zip(u, torn)]) for vv in v]); f = sheet(Gf, .004, (0, 0, -1), stuff=CLOTH, col=C_(c1)); r_ = f.v @ d; uu = np.clip(((T @ d) - .04 - r_) / .24, 0, 1); lv = np.clip((T[1] - f.v[:, 1]) / .55, 0, 1); f.col = np.where((np.abs(uu - .5) < .12)[:, None], C_(c2), f.col); smear(f, '2b2624', .6, 14., .5, .62); smear(f, FROST, .5, 18., .5, .66, 3.); M.add(f, w=along(h.sk, f, ch, lv))
    put(h, poles, 'chest'); c = Clay(O + A(-.24, -.30, -.16), O + A(.24, .20, .14), .007); c.cone(O + A(-.10, -.10, -.02), O + A(.10, -.10, -.02), .080, .080, 0); c.cone(O + A(0, -.18, -.02), O + A(0, .10, -.02), .070, .105, .05); s = c.part(1600, stuff=LEATHER, col=C_('54453a')); smear(s, FROST, .6, 13., .48, .66); M.add(s, 'chest', soft=0)
    for y, r in ((-.055, .128), (.060, .112)): M.add(tube(ringpts(18, r + .012, r * .80 + .012, y) + O + A(0, 0, -.02), .0095, 6, closed=True, stuff=CLOTH, col=C_('a58a5c')), 'chest', soft=0)
    for s_ in (1, -1): h.strap(co.core, [(s_ * .10, up(1.10), -.14), (s_ * .115, up(1.34), -.12), (s_ * .118, up(1.425), -.01), (s_ * .105, up(1.33), .10), (s_ * .115, up(1.14), .10), (s_ * .16, up(1.08), .0)], .020, '4a372b', h.TR, lift=.010, n=26)
    # dây thẻ tên: vòng qua ngực và một chùm bên hông phải
    P = co.core.onto(curve([(-.13, up(1.36), .10), (-.06, up(1.22), .17), (.04, up(1.17), .18), (.13, up(1.24), .14), (.14, up(1.36), .09)], 24), .014); M.add(tube(P, .0036, 4, stuff=LEATHER, col=C_('3a2a20')), h.TR, eps=.03); N = co.core.slope(P); tag = lambda i: join([slab([(-.013, 0), (.013, 0), (.015, -.034), (0, -.046), (-.015, -.034)], .004, .001, stuff=METAL, col=(STEEL * .9, BRASS * .9, C_('a56a45'))[i % 3])]); [M.add(tag(i).map(frame(N[j]) @ rot((0, 0, 1), .2 * np.sin(i * 2.)), P[j] + N[j] * .004, 1.15), 'chest' if P[j][1] > up(1.27) else 'spine', soft=0) for i, j in enumerate(range(2, 23, 2))]
    q = p[33] + n[33] * .055; dangle(h, 'tags', 'hips', q, (0, -.25, 0), .7, .3, .9); put(h, [tube([[0, .02, 0], [0, -.26, .01]], .004, 4, stuff=LEATHER, col=C_('3a2a20'))] + [tag(i).map(rot((0, 1, 0), i * 1.9) @ rot((1, 0, 0), .25), (.008 * np.sin(i * 1.9), -.03 - .024 * i, .008 * np.cos(i * 1.9)), 1.2) for i in range(10)], 'tags', None, q)
    # chiếc mũ sắt treo ở hông trái
    HP = J['hips'] + A(.315, -.075, .050) * k; HR = rot((0, 0, 1), .30) @ rot((0, 1, 0), 1.2); h.sk.add('helm', 'hips', HP); put(h, helmet(), 'helm', HR, HP); M.add(tube([HP + A(-.09, .16, 0), HP + A(-.03, .135, 0)], .006, 5, stuff=LEATHER, col=C_('3a2a20')), 'hips')

    m = Mover(h, .10, dict(feet=((.045, .05), (.055, -.05)), shift=.014, hipr=.012, nod=.08)); C = hop(h, dict(cuoi=.2, nheo=.25))

    def arms(p, t, mode):
        if mode == 'walk': m.swing(p, t, 0, .75, 'R'); b = p.glob('armL')[1] / k; m.hand(p, 'L', b + A(.20, -.40, .10 + .05 * np.cos(TAU * t)), (.8, -.1, -.9), curl=.5); return
        b = p.glob('armL')[1] / k; m.hand(p, 'L', b + A(.185, -.40 + .003 * wave(t), .125), (.9, -.1, -.8), curl=.45)      # bàn tay trên chiếc mũ
        if mode == 'talk': w = wave(t, 1) * .5 + .5; m.hand(p, 'R', (-.33 - .03 * wave(t, 2), 1.06 + .10 * w, .37), (-.8, -.7, -.5), along=(-.25, .15 + .2 * wave(t, 1), .9), palm=(.3, .85, .1), curl=.35)
        else: m.hand(p, 'R', (-.17, 1.115 + .004 * wave(t), .33), (-1, -.55, -.3), along=(.72, .22, .35), palm=(.2, .1, -1), curl=.8)      # nắm dây thẻ
    common(m, C, arms, None, dict(stride=.52, lift=.055, bob=.020, sway=.040, width=.03, lean=.07), wspeed=.90, secs=6.2)

    def work(t):
        """Quỳ một gối, gỡ mũ sắt, lau, lật lại đọc khẽ cái tên bên trong, áp lên trán; treo mũ lại và đứng lên."""
        kn = pulse(t, .03, .15, .86, .97); st = pulse(t, .02, .10, .905, .985); lift_ = pulse(t, .02, .055, .065, .105) + pulse(t, .90, .935, .945, .985); take = pulse(t, .15, .23, .76, .85); wipe = pulse(t, .23, .27, .42, .46); read = pulse(t, .45, .51, .60, .65); pray = pulse(t, .61, .68, .74, .79); reach = pulse(t, .08, .145, .16, .22) + pulse(t, .79, .845, .86, .93); b = wave(t, 3)
        p = m.pose(); m.trunk(p, .22 * kn + .06 * wipe + .10 * pray + .008 * b, .05 * kn + .22 * reach, -.05 * reach, (.014 * (1 - kn) - .015 * kn, -.012 - .435 * kn, .33 * kn), .06 * kn, .0, .012 * (1 - kn), (.08 + .24 * take + .16 * read + .10 * pray, .22 * reach - .03 * read, .02 * b * kn + .05 * read)); m.leg(p, 'L', .045 + .01 * st, .05 + .50 * st, .07 * min(lift_, 1.), 0, yaw=.22); m.leg(p, 'R', .055, -.05, 0, 1.14 * kn, yaw=.30)
        Gh, oh = p.glob('hips'); Gc, oc = p.glob('chest'); Hh, hh = p.glob('head'); rest = oh + Gh @ (HP - J['hips']); front = oc + Gc @ (A(.015, .135, .43) * k); brow = hh + Hh @ (A(0, .155, .098) * hk) ; c0 = mix(front, front + A(0, .05, -.02) * k, read)
        Rf = rot((1, 0, 0), -.25) @ rot((0, 1, 0), .25 * np.sin(TAU * t * 14) * wipe); Rr = rot((1, 0, 0), -2.05); Rp = Hh @ rot((1, 0, 0), .35); q_ = lambda R: Rotation.from_matrix(R); sl = lambda a_, b_, w: (q_(a_) * Rotation.from_rotvec((q_(a_).inv() * q_(b_)).as_rotvec() * w)).as_matrix(); RR = sl(sl(sl(Gh @ HR, Rf, take), Rr, read * (1 - pray)), Rp, pray); at_brow = brow + Rp @ A(0, .0, .124); c_ = mix(mix(rest, c0, take), at_brow, pray) + A(0, 0, .10) * k * np.sin(PI * take)
        p.R['helm'] = Gh.T @ RR @ HR.T; p.t['helm'] = Gh.T @ (c_ - oh) - h.sk.off('helm')
        # tay trái đỡ dưới mũ, tay phải lau vòng tròn rồi cùng đỡ
        bL = p.glob('armL')[1] / k + A(.185, -.40, .125); hold = max(take, min(reach, 1.)); gL = mix(bL, mix(c_ / k + A(.060, .11, .045) * 1., c_ / k + A(.085, -.115, -.085), take), hold); m.hand(p, 'L', gL, mix(A(.9, -.1, -.8), A(.9, -.75, -.35), take), along=unit(mix(mix(A(.1, -.9, .3), A(.15, -.85, .35), hold), A(-.55, .10, .80), take)), palm=unit(mix(A(-1, 0, .1), A(-.35, .90, .15), take)), curl=.40)
        ang = TAU * 5 * np.clip((t - .24) / .20, 0, 1); rub = A(-.075 + .030 * np.cos(ang), .115 + .030 * np.sin(ang), -.020); bR = (oc + Gc @ (A(-.17, 1.125, .345) * k - J['chest'])) / k; gR = mix(mix(bR, c_ / k + A(-.165, -.045, -.065), take), c_ / k + rub, wipe);
        m.hand(p, 'R', gR, (-1, -.55, -.3), along=unit(mix(mix(A(.72, .22, .35), A(.25, .30, .85), take), A(.55, .05, .75), wipe)), palm=unit(mix(mix(A(.2, .1, -1), A(.95, .10, -.10), take), A(.15, -.9, .15), wipe)), curl=mix(.8, .35, take)); p.turn('jaw', .07 * read * max(0, np.sin(TAU * t * 30)) * (.6 + .4 * np.sin(TAU * t * 13))); return m.skirts(p)
    C.bake('work', work, 14.0); finish(h, 'npc_08', C)


def clansonto(d):
    """Quay trục y về hướng d."""
    return aim_(A(0, 1, 0), unit(A(*d)))


def spike_(T, d): return lathe([(.013, -.03), (.016, -.01), (.020, .02), (.006, .085), (0, .10)], 7, stuff=METAL, col=IRON * 1.1).map(clansonto(d), T)
