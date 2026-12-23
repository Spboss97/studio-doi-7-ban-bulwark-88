"""Mẹ Khâu Trăng: đầu đàn nhện đêm. Bụng dựng cao mang vầng trăng tơ căng trên sáu cọc gai, đôi chân trước là kim khâu bằng xương."""
from tinh_anh import *
from beasts import _orb
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)


def silk(n, r, h, seed=0, col='d8d4e4'):
    """Kén tơ: thân bầu quấn sợi, đỉnh ở gốc, buông xuống -y, dài h, nửa bề ngang r."""
    t = np.linspace(0, 1, 12); P = np.stack([np.sin(PI * t ** .85) ** .75 * r, -h * t], 1); P[0, 0] = P[-1, 0] = 0; b = lathe(P[::-1], 14, stuff=CLOTH, slot=6, col=hexc(col)); b.v += (b.n * (fbm(b.v + seed, 9.)[:, None] - .5) * r * .35); g = np.random.default_rng(seed); q = [b]
    for i in range(n):
        s = np.linspace(0, 1, 26); a = g.uniform(0, TAU) + s * TAU * g.uniform(.8, 1.7) * (1 if i % 2 else -1); y = np.clip(g.uniform(.12, .8) + (s - .5) * g.uniform(-.4, .4), .06, .94); rr = np.sin(PI * y ** .85) ** .75 * r * 1.06; q.append(tube(np.stack([np.cos(a) * rr, -h * y, np.sin(a) * rr], 1), .0075 * (r / .13), 4, stuff=CLOTH, slot=6, col=hexc(col) * 1.1))
    q.append(tube([[0, .02, 0], [0, -h * .06, 0]], r * .22, 7, n=3, stuff=CLOTH, slot=6, col=hexc(col))); return join(q)


def baby(s=1.):
    """Nhện con: hai cục và tám chân, bám vào mặt y=0."""
    q = [_orb((0, .035, .025), .026, 8, (1, .8, 1.1), stuff=HIDE, slot=1, col=(1.2,) * 3), _orb((0, .050, -.040), .042, 9, (1, .9, 1.15), stuff=HIDE, slot=2, col=(1.1,) * 3), orb_((0, .043, .050), (.017, .008, .008), 6, stuff=GLOW, slot=5, glow=.8)]
    for g in (1, -1):
        for a in (.45, 1.1, 1.9, 2.6): d = A(np.sin(a) * g, 0, np.cos(a)); q.append(tube([A(0, .035, .02) + d * .02, A(0, .075, .015) + d * .062, A(0, .0, .01) + d * .115], [.0065, .0055, .002], 4, stuff=HIDE, slot=1))
    return join(q).map(None, (0, 0, 0), s)


@ta
def nhen_dem():
    sk = Skel(); M = Model(sk); g = np.random.default_rng(7); y0 = .95; cy = A(0, y0, .18); ab = A(0, 1.56, -.64); sk.add('root', None, (0, 0, 0)); sk.add('hips', 'root', (0, y0, .10), (0, y0, .40), .26); sk.add('abdomen', 'hips', (0, 1.03, -.18), ab, .15, .44); L = {}
    for s, S in ((1, 'L'), (-1, 'R')):
        m = A(s, 1, 1); sk.add('jaw' + S, 'hips', A(.085, y0 - .04, .46) * m, A(.095, y0 - .28, .56) * m, .08); sk.add('fang' + S, 'jaw' + S, A(.095, y0 - .28, .57) * m, A(.055, y0 - .52, .50) * m, .03); sk.add('palp' + S, 'hips', A(.17, y0 - .05, .44) * m, A(.21, y0 + .04, .74) * m, .045); sk.add('palp2' + S, 'palp' + S, A(.21, y0 + .04, .74) * m, A(.17, y0 - .38, .92) * m, .035)
        for i, (an, R, H_) in enumerate(((0, 0, 0), (60, 1.42, 1.50), (100, 1.50, 1.42), (150, 1.72, 1.36))):
            n = 'leg%d' % i
            if i == 0: d = unit(A(.42, 0, 1)); a, k, e, f = A(.13, y0 + .02, .44), A(.44, 1.80, .72), A(.52, 1.46, 1.30), A(.34, 0, 1.66); w = (.060, .050, .045, .035, .035, .010)
            else: w_ = np.radians(an); d = A(np.sin(w_), 0, np.cos(w_)); a = cy + d * .24 + A(0, .01, 0); k = cy + d * (.24 + (R - .24) * .42); k[1] = H_; e = cy + d * (.24 + (R - .24) * .86); e[1] = .50; f = cy + d * R; f[1] = 0.; w = (.062, .046, .048, .032, .028, .012)
            sk.add(n + 'a' + S, 'hips', a * m, k * m, w[0], w[1]); sk.add(n + 'b' + S, n + 'a' + S, k * m, e * m, w[2], w[3]); sk.add(n + 'c' + S, n + 'b' + S, e * m, f * m, w[4], w[5]); L[(i, S)] = (a * m, k * m, e * m, f * m, d * m)
    flows(sk, 'abdomen', [(.34, 1.90, -.50), (0, 2.02, -.62), (-.34, 1.90, -.50)], (0, -.10, -.28)); sk.add('orbit', 'root', (0, y0 + .15, -.1)); sk.shield('abdomen', ab + A(0, .06, .08), ab - A(0, .10, .10), .43)
    # ---- thân: đất nặn
    c = Clay((-.62, .50, -1.32), (.62, 2.20, .78), .0135); c.ball((0, y0, .16), (.265, .185, .315), 0); c.ball((0, y0 + .065, .36), (.195, .145, .190), .08); c.ball((0, y0 + .02, -.10), (.11, .10, .15), .08); c.path([A(0, 1.0, -.10), A(0, 1.12, -.26), A(0, 1.30, -.42)], [.105, .10, .17], .08); tilt = rot(X, .45); c.ball(ab, (.430, .470, .455), .08, turn=tilt); c.ball(ab + A(0, .20, .02), (.33, .30, .33), .10); c.cone(ab + A(0, -.30, -.28), ab + A(0, -.44, -.50), .13, .045, .10)
    for q in (.45, 1.05): c.path([A(0, y0 + .195, .40 - q * .36), A(.13 * q, y0 + .185, .26 - q * .30), A(.25, y0 + .08, .20 - q * .34)], [.012] * 3, .025, '-', sym=True)
    c.path([A(0, y0 + .215, .36), A(0, y0 + .185, .02)], [.013, .013], .03, '-')
    for i in range(1, 4): d = L[(i, 'L')][4]; c.cone(cy + d * .16, cy + d * .285 + A(0, .02, 0), .078, .074, .035, sym=True)
    c.cone((.09, y0, .34), L[(0, 'L')][0] + A(.02, .05, .02), .085, .078, .04, sym=True); c.cone(sk.at('jawL') + A(0, .02, -.02), (.095, y0 - .27, .555), .088, .060, .035, sym=True)
    p = c.part(9500, stuff=HIDE, slot=1); v = p.v; fz = smooth(-.22, -.34, v[:, 2]); p.col = np.ones((len(v), 3)) * (.80 + .42 * fbm(v, 7))[:, None]; rel = (v - ab) @ tilt; band_ = fz * (np.sin(rel[:, 1] * 24 + 3.5 * np.abs(rel[:, 0])) > .45) * smooth(.36, .28, np.abs(rel[:, 0])); second(p, np.clip(band_ * .9, 0, 1)); M.add(p, ['hips', 'abdomen', 'jawL', 'jawR'], eps=.035, soft=6)
    on = lambda o, d, lift=0.: c.hit(A(*o)[None], unit(A(*d)), lift, 1.6)[0]
    # vết khâu dọc bụng trước: đường may chữ thập
    for x0, n in ((0., 8), (.20, 5), (-.22, 5)):
        for i in range(n):
            y = 1.36 + i * .068 + .10 * (x0 != 0); a, b = [on((x0 + s * .036, y + t, .6), (0, 0, -1), .006) for s, t in ((-1, -.022), (1, .022))]; a2, b2 = [on((x0 + s * .036, y - t, .6), (0, 0, -1), .008) for s, t in ((-1, -.022), (1, .022))]; M.add(join([tube([a, (a + b) / 2 + Z * .008, b], .0068, 5, stuff=CLOTH, slot=6), tube([a2, (a2 + b2) / 2 + Z * .012, b2], .0068, 5, stuff=CLOTH, slot=6)]), 'abdomen', soft=0)
    # ---- tám mắt xếp vành trăng khuyết
    for s in (1, -1):
        for j, (x, y, r) in enumerate(((.050, .035, .043), (.120, .070, .034), (.166, .125, .026), (.150, .185, .020))):
            q = on((s * x, y0 + y, 1.), (0, 0, -1)); o = unit(c.slope(q[None])[0] + Z * .5); q = q - o * r * .25; M.add(tube(np.stack([np.cos(np.arange(14) / 14 * TAU), np.sin(np.arange(14) / 14 * TAU), 0 * np.arange(14.)], 1) @ (frame(o) * r * 1.10).T + q + o * r * .3, r * .17, 5, closed=True, stuff=HIDE, slot=1, col=(.45,) * 3), 'hips', soft=0); M.add(eye_(q, r, o, glow=.62), 'hips')
            if j < 2: M.add(orb_((0, 0, 0), A(1.10, 1.05, 2.4) * r, 12, stuff=GLOW, slot=5, glow=.75).map(frame(o), q - o * r * 1.62), 'hips', soft=0)
    # ---- hàm, nanh bọc sắt, xúc tu
    for s, S in ((1, 'L'), (-1, 'R')):
        P = curve([(s * .095, y0 - .265, .565), (s * .118, y0 - .40, .655), (s * .055, y0 - .585, .545)], 18); M.add(horn(P, .042, 18, 9, col=(.62, .56, .55)), 'fang' + S, soft=0)
        for i, rr in ((3, .043), (7, .038)): t = unit(P[i + 1] - P[i - 1]); R = frame(t); a = np.arange(14) / 14 * TAU; M.add(band(P[i] + (R[:, 0] * np.cos(a)[:, None] + R[:, 1] * np.sin(a)[:, None]) * rr, t, .036, .008, stuff=METAL, slot=3, col=(.85,) * 3, edge=.3), 'fang' + S, soft=0); M.add(join([_orb(P[i] + (R[:, 0] * np.cos(w) + R[:, 1] * np.sin(w)) * (rr + .008), .009, 6, (1, 1, 1), stuff=METAL, slot=3, col=(.6,) * 3) for w in (0, 1.57, 3.14, 4.71)]), 'fang' + S, soft=0)
        jw = strew(p, 34, 3 + s, lambda m: (np.abs(m[:, 0] - s * .09) < .07) * (m[:, 1] < y0 - .14) * (m[:, 2] > .5) * 1.); M.add(locks(jw[0], jw[1] + A(0, -.6, .3), .12, .009, .5, 4, 4, (0, -1, 0), .3, .03, 5, slot=2, stuff=HAIR, norm=jw[1]), 'jaw' + S, soft=0)
        M.add(tube(curve([(s * .17, y0 - .05, .40), (s * .20, y0 + .05, .62), (s * .21, y0 + .02, .77), (s * .17, y0 - .38, .92)], 16), spread([.036, .044, .042, .017], 16), 8, stuff=HIDE, slot=1), ['palp' + S, 'palp2' + S], eps=.02); M.add(horn([(s * .17, y0 - .36, .915), (s * .165, y0 - .43, .945), (s * .15, y0 - .47, .92)], .017, 7, 6, col=(.45,) * 3), 'palp2' + S, soft=0)
    # ---- sáu chân bò
    for (i, S), (a, k, e, f, d) in L.items():
        if i == 0: continue
        n = 'leg%d' % i; B3 = [n + 'a' + S, n + 'b' + S, n + 'c' + S]; P = np.concatenate([curve([a, (a + k) / 2 + A(0, .06, 0), k], 10), curve([k, (k + e) / 2 + d * .06, e], 10)[1:], curve([e, (e + f) / 2 + d * .02, f], 7)[1:]]); w = np.r_[[.064, .080, .078, .071, .063, .057, .053, .052, .056, .062], [.058, .052, .047, .043, .039, .035, .032, .031, .034], [.030, .024, .019, .015, .011, .006]]; q = tube(P, w, 10, stuff=HIDE, slot=1); r_ = np.repeat(np.arange(25), 11); r_ = np.r_[r_, np.zeros(len(q.v) - len(r_), int)]; second(q, np.isin(r_ % 8, (3, 4)) * .85); q.col *= (.8 + .4 * fbm(q.v, 9))[:, None]; M.add(q, B3, eps=.014, soft=3)
        r, nn = strew(q, 84, i, lambda m: (m[:, 1] > .12) * 1.); dn = np.where((np.linalg.norm(r - a, axis=1) < np.linalg.norm(k - a))[:, None], unit(k - a), unit(e - k)); hr = locks(r, dn * .8 + nn * .8, .115, .0078, .6, 3, 4, (0, -1, 0), .1, seed=i, slot=2, stuff=HAIR, norm=nn); M.add(hr, B3, eps=.014, soft=0); rooted(hr, 3, 4)
        for u in (.25, .5, .75): q_ = k * (1 - u) + e * u + d * .05 * np.sin(PI * u); M.add(horn([q_, q_ + d * .07 + Y * .035, q_ + d * .115 + Y * .10], .019, 7, 6, col=(.62, .58, .56)), n + 'b' + S, soft=0)
        M.add(horn([k - d * .03, k + Y * .10 + d * .02, k + Y * .19 + d * .10], .034, 9, 7, col=(.62, .58, .56)), n + 'b' + S, soft=0); M.add(join([horn([f + A(0, .06, 0) - d * .004, f + d * .024 + A(0, .022, 0) + np.cross(Y, d) * t, f + d * .042 + np.cross(Y, d) * t * 2 + A(0, .004, 0)], .013, 7, 5, col=(.4,) * 3) for t in (.014, -.014)]), n + 'c' + S, soft=0)
    # ---- hai chân trước: kim khâu
    TH = []; ND = {}
    for S, s in (('L', 1), ('R', -1)):
        a, k, e, f, d = L[(0, S)]; u = unit(f - e); P = np.concatenate([curve([a, (a + k) / 2 + A(0, .05, -.06), k], 11), curve([k, (k + e) / 2 + A(0, .06, 0), e - unit(e - k) * .02], 9)[1:]]); w = np.r_[[.072, .084, .080, .072, .064, .058, .054, .052, .054, .058, .062], [.056, .050, .046, .042, .040, .040, .042, .046]]; q = tube(P, w, 10, stuff=HIDE, slot=1); r_ = np.repeat(np.arange(19), 11); r_ = np.r_[r_, np.zeros(len(q.v) - len(r_), int)]; second(q, np.isin(r_ % 6, (3,)) * .85); q.col *= (.8 + .4 * fbm(q.v, 9))[:, None]; M.add(q, ['leg0a' + S, 'leg0b' + S], eps=.014, soft=3); r, nn = strew(q, 90, 9); dn = np.where((np.linalg.norm(r - a, axis=1) < np.linalg.norm(k - a))[:, None], unit(k - a), unit(e - k)); hr = locks(r, dn * .8 + nn * .8, .12, .0078, .6, 3, 4, (0, -1, 0), .1, seed=9, slot=2, stuff=HAIR, norm=nn); M.add(hr, ['leg0a' + S, 'leg0b' + S], eps=.014, soft=0); rooted(hr, 3, 4); M.add(horn([k, k + A(s * .02, .13, -.03), k + A(s * .05, .26, -.12)], .038, 10, 7, col=(.62, .58, .56)), 'leg0a' + S, soft=0)
        R = frame(u, A(s, 0, .3)); side = R[:, 0]; bo = dict(stuff=BONE, slot=6); ec = e + u * .235; th = np.arange(22) / 22 * TAU; loop = ec + side * (np.cos(th) * .043)[:, None] + u * (np.sin(th) * .135)[:, None]; q = [tube(loop, .0200, 8, closed=True, **bo), tube([e - u * .05, e + u * .02, e + u * .12], [.050, .050, .030], 10, **bo)]; ln = np.linspace(.35, np.linalg.norm(f - e), 20); bow = np.cross(u, side) * .035; Q = e + u * ln[:, None] + bow * np.sin(np.linspace(0, PI, 20))[:, None]; q.append(tube(Q, .036 * (1 - np.linspace(0, 1, 20) ** 1.6 * .93), 10, **bo, edge=np.repeat(np.linspace(.2, .8, 20), 11))); nb = join(q); nb.col *= (.74 + .42 * fbm(nb.v, 11))[:, None]; M.add(nb, 'leg0c' + S, soft=0)
        for y, r in ((-.03, .054), (.045, .052), (.395, .042), (.43, .042)): c_ = e + u * y; M.add(band(c_ + side * (np.cos(th) * r)[:, None] + np.cross(u, side) * (np.sin(th) * r)[:, None], u, .024, .008, stuff=METAL, slot=3, col=(.9,) * 3, edge=.3), 'leg0c' + S, soft=0)
        ND[S] = (np.linalg.norm(f - e), u)
        # chỉ luồn qua lỗ kim: mấy vòng quấn
        kn = np.linspace(0, TAU * 2.5, 40); M.add(tube(ec + np.cross(u, side) * (np.cos(kn) * .030)[:, None] + side * (np.sin(kn) * .016)[:, None] + u * (.075 + .012 * kn / TAU)[:, None], .0065, 5, stuff=GLOW, slot=5, glow=.8), 'leg0c' + S, soft=0)
    # ---- vầng trăng: sáu cọc gai căng lưới
    nm = unit(A(0, .42, 1)); U = unit(Y - nm * (Y @ nm)); M0 = ab + A(0, .06, -.06); ang = np.radians([28, 80, 134, 226, 280, 332]); D = lambda w: X * np.sin(w)[..., None] + U * np.cos(w)[..., None]; RR = .92; tip = {}
    for w in ang:
        d = D(np.array(w)); base = c.hit((ab + d * 1.2)[None], -d, -.05, 1.6)[0]; end = M0 + d * (RR + .07); h_ = horn([base, (base + end) / 2 - nm * .07 + d * .02, end + nm * .02], .062, 18, 9, col=(.70, .64, .62), ribs=.05); M.add(h_, 'abdomen', soft=0); tip[w] = M0 + d * RR; M.add(tube(tip[w] - d * .02 + (np.cross(nm, d) * np.cos(np.linspace(0, TAU * 3, 24))[:, None] + nm * np.sin(np.linspace(0, TAU * 3, 24))[:, None]) * .024 + d * np.linspace(-.03, .03, 24)[:, None], .0085, 5, stuff=CLOTH, slot=6), 'abdomen', soft=0)
    aw = np.r_[ang, ang[0] + TAU]; full = np.linspace(ang[0], ang[0] + TAU, 85)[:-1]; j = np.clip(np.searchsorted(aw, full, 'right') - 1, 0, 5); fr = (full - aw[j]) / (aw[j + 1] - aw[j]); sag = 1 - .17 * np.sin(PI * fr) * ((aw[j + 1] - aw[j]) / 1.0) ** 1.2 * .8; thr = lambda r=.006, gl=.45, **q: dict(stuff=GLOW, slot=5, glow=gl)
    for rr, r, gl in ((1., .0105, .42), (.90, .0065, .30), (.80, .0065, .30), (.70, .0060, .35), (.61, .0060, .35)): M.add(tube(M0 + D(full) * (RR * rr * sag * (1 + .012 * np.sin(full * 9 + rr * 20)))[:, None] - nm * (.03 * (1 - rr)), r, 4, closed=True, **thr(gl=gl)), 'abdomen', soft=0)
    for w in np.r_[ang, (aw[:-1] + aw[1:]) / 2, ang + .27, ang - .27]: s_ = np.interp(w % TAU, np.sort(full % TAU), sag[np.argsort(full % TAU)]); d = D(np.array(w)); M.add(tube([M0 + d * .40, M0 + d * .65 - nm * .01, M0 + d * RR * s_], .0058, 4, n=6, **thr(gl=.4)), 'abdomen', soft=0)
    # trăng khuyết dệt dày: mảng sáng đọc được từ xa
    w = np.linspace(-1.75, 1.75, 40); w0 = -.60; o_ = .895; off = .20; cr = np.stack([off * np.cos(w) + np.sqrt(np.maximum(.755 ** 2 - (off * np.sin(w)) ** 2, 0)) * 0 + .70 - .70 * 0 for _ in (0,)], 0)[0]; inn = o_ - .235 * np.cos(w / 1.75 * PI / 2) ** .8 - .006; G = np.stack([M0 + D(w + w0) * (RR * .93 * (inn + (o_ - inn) * t))[:, None] - nm * (.012 + .02 * np.sin(PI * t)) for t in np.linspace(0, 1, 6)]); cs = sheet(G, .012, nm, (.3, 2.), stuff=CLOTH, slot=5, glow=.24); cs.col *= (.50 + .65 * noise(cs.v, 26))[:, None]; M.add(cs, 'abdomen', soft=0)
    for x in np.linspace(-1.55, 1.55, 17): t0 = o_ - .235 * np.cos(x / 1.75 * PI / 2) ** .8; d = D(np.array(x + w0)); a = M0 + d * RR * .93 * (t0 - .035) + nm * .004; b = M0 + D(np.array(x + w0 + .05)) * RR * .93 * (t0 + .045) + nm * .006; M.add(tube([a, (a + b) / 2 + nm * .012, b], .0075, 5, stuff=CLOTH, slot=6), 'abdomen', soft=0)
    # chỉ sáng từ cọc hai bên qua lỗ kim
    for S, s, w in (('L', 1, ang[1]), ('R', -1, ang[4])):
        a = tip[w]; b = L[(0, S)][2] + ND[S][1] * .235; t = np.linspace(0, 1, 34); P = a + (b - a) * t[:, None] - Y * (.10 * np.sin(PI * t))[:, None]; q = tube(P, .0085, 5, stuff=GLOW, slot=5, glow=.75); tv = np.clip(((q.v - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); W = np.zeros((len(q.v), len(sk.names))); W[:, sk.i('abdomen')] = 1 - tv; W[:, sk.i('leg0c' + S)] = tv; M.add(q, w=W)
    # ---- lông
    pf = coat(M, p, 330, .140, .0130, (0, .15, -1), ['hips', 'abdomen'], 2, seed=3, where=lambda m: (m[:, 1] > y0 - .10) * (m[:, 2] < .36) * (m[:, 2] > -.30) * 1., lift=.55, wild=.22, tip=(1.3,) * 3, droop=.1, segs=3); coat(M, p, 370, .165, .0135, lambda m: m - ab + A(0, .5, -.3), 'abdomen', 2, seed=5, where=lambda m: (np.linalg.norm((m - ab) / A(1, 1, 1), axis=1) > .38) * (m[:, 2] < -.42) * 1., lift=.65, wild=.22, tip=(1.35,) * 3, droop=.12, segs=3)
    # ---- khăn vá quanh cổ và hai vạt sau
    for i, (s, z, w, h) in enumerate(((1, .10, .42, .70), (-1, .06, .42, .62))): ln = []; [ln.append([A(s * (.20 + .02 * u), 1.10, z + .10 - w * u), A(s * (.36 + .02 * u), .99, z + .10 - w * u), A(s * (.44 + .03 * u), .72 + .08 * u, z + .08 - w * 1.15 * u), A(s * (.44 + .05 * u), 1.02 - h * (1 - .25 * u), z + .06 - w * 1.3 * u)]) for u in (0, .5, 1)]; q, G, ch = cloth(sk, M, 'shawl%d_' % i, 'hips', ln, 14, 13, .012, .022, 2.2, .14, 3, 4, out=(s, .3, 0), seed=11 + i, spring=dict(stiff=.9, drag=.4, grav=.8)); pat = (noise(q.v * A(1, 1, 1), 5.5) > .52); q.col *= np.where(pat, .85, 1.55)[:, None]
    a = np.linspace(0, TAU, 27)[:-1]; ring_ = []
    for w in a: d = A(np.sin(w), np.cos(w), 0); ring_.append(on(A(0, 1.03, -.13) + d * .7, -d, .022))
    ring_ = np.array(ring_); ring_[:, 2] += .02 * np.sin(a * 5); q = tube(ring_, .034, 8, closed=True, stuff=CLOTH, slot=4); q.v += q.n * (.018 * np.sin(np.arctan2(q.v[:, 0], q.v[:, 1] - 1.03) * 13 + q.v[:, 2] * 60))[:, None]; M.add(q, ['hips', 'abdomen'], eps=.04)
    # ---- ba kén treo ở cọc hai bên và cọc dưới
    def held_(): h_ = lathe([(.098, -.10), (.104, -.085), (.100, -.03), (.082, .045), (.045, .088), (0, .102)], 16, stuff=METAL, slot=3, col=(.85,) * 3, edge=.3); sl = box((0, -.045, .098), (.13, .018, .02), None, .004, stuff=METAL, col=hexc('0c0a0e')); cr = tube(np.stack([0 * np.arange(9.), np.linspace(0, 1, 9) * 0 + .0, 0 * np.arange(9.)], 1) + np.array([(0, .105 * np.cos(q), .105 * np.sin(q)) for q in np.linspace(-1.2, 1.5, 9)]), .011, 6, stuff=METAL, slot=3, col=(.7,) * 3); return join([h_, sl, cr, _orb((0, -.085, 0), .085, 10, (1, 1, 1), stuff=CLOTH, col=hexc('17131c'))])
    def hand_(s=1.):
        q = [longbone_(A(0, .10, 0), A(0, -.05, .02), .015)]
        for i in range(4): x = (i - 1.5) * .020; k0 = A(x, -.07, .025); k1 = k0 + A(x * .4, -.050, .020); k2 = k1 + A(x * .2, -.030, -.018 + .012 * (i % 2)); q += [longbone_(k0, k1, .0075), longbone_(k1, k2, .0065), longbone_(A(x * .4, -.03, .02), k0, .0070)]
        q += [longbone_(A(-.02, -.035, .02), A(-.055, -.075, .045), .0075), _orb((0, -.055, .02), .030, 8, (1.2, .7, .6), stuff=METAL, slot=3, col=(.8,) * 3), tube([[0, .05, .005], [0, -.035, .018]], [.030, .037], 9, stuff=METAL, slot=3, col=(.8,) * 3)]; return join(q).map(None, (0, 0, 0), s)
    k1 = join([silk(9, .165, .64, 1), held_().map(rot(X, .5), (.015, -.13, .105)), hand_(1.25).map(rot(Z, .5) @ rot(X, -.9), (.10, -.36, .13))]); k2 = silk(8, .130, .50, 2); k3 = silk(7, .105, .40, 3)
    for i, (w, u, q, dr) in enumerate(((ang[1], .74, k1, .10), (ang[4], .80, k2, .16), (ang[4], .56, k3, .24))): d = D(np.array(w)); top = M0 + d * RR * u - nm * .06 - Y * .03; hang(sk, M, 'ken%d_' % i, 'abdomen', top, dr, q, 1, lambda P: rope(P, .012, 'd8d4e4', 5, slot=6), dict(stiff=.9, drag=.3, grav=2.), bob=.35)
    # ---- bọc trứng dưới bụng, nhện con
    ec = A(0, 1.03, -.98); eg = [_orb(ec, .165, 16, (1.1, 1, 1), stuff=CLOTH, slot=6, col=(.72, .70, .78))]
    for i in range(26): z = 1 - 2 * (i + .5) / 26; a = i * 2.39996; d = A(np.sqrt(1 - z * z) * np.cos(a), z, np.sqrt(1 - z * z) * np.sin(a)); eg.append(_orb(ec + d * A(.165, .150, .150), .046, 7, (1, 1, 1), stuff=CLOTH, slot=6, col=(.95, .93, 1.)) if i % 5 else orb_(ec + d * A(.165, .150, .150), .050, 8, stuff=GLOW, slot=5, glow=.35))
    M.add(join(eg), 'abdomen', soft=0)
    for i, (o, bone, sz) in enumerate((((.16, 2.6, -.55), 'abdomen', 1.35), ((-.10, 2.6, -.78), 'abdomen', 1.1), ((-.25, 2.6, -.45), 'abdomen', 1.2), ((.02, 1.9, .10), 'hips', 1.15), ((-.13, 1.9, .24), 'hips', .95), ((.12, 1.9, .30), 'hips', .9))): q = on(o, (0, -1, 0)); n_ = c.slope(q[None])[0]; f_ = unit(A(np.sin(i * 2.1), 0, np.cos(i * 2.1))); R = frame(unit(f_ - n_ * (f_ @ n_)), n_); M.add(baby(sz).map(R, q), bone, soft=0)
    pad(sk, M)

    # ================================================================ động tác
    C = Clips(sk); LEGS = [(i, S) for i in (1, 2, 3) for S in 'LR']; rest = {S: L[(0, S)][3] for S in 'LR'}

    def needle(p, S, tipp, u=None):
        """Đưa mũi kim tới điểm tipp, kim nằm theo hướng u."""
        ln, u0 = ND[S]; g_ = 1 if S == 'L' else -1; u = u0 if u is None else unit(A(*u)); h0 = unit(A(g_, 0, .3)); R = aim(u0, h0, u, unit(h0 - u * (h0 @ u))); t = A(*tipp); p.limb('leg0a' + S, 'leg0b' + S, 'leg0c' + S, t - u * ln, A(g_ * .35, 1, -.15), Y, R); return p

    def pose(y=0., z=0., pitch=0., tw=0., roll=0., abd=0., jaw=0., feet=None, palp=0., x=0., abt=0., ndl=None, abr=0.):
        p = Pose(sk); p.move('hips', x, y, z); p.turn('hips', pitch, tw, roll); p.turn('abdomen', abd, abt, abr)
        for S, s in (('L', 1), ('R', -1)): p.turn('jaw' + S, -jaw * .5, s * jaw * .35); p.turn('fang' + S, -jaw * .9); p.turn('palp' + S, -.15 * palp - .2 * jaw, 0); p.turn('palp2' + S, .3 * palp)
        for i, S in LEGS: a, k, e, f, d = L[(i, S)]; o = A(*(feet(i, S) if feet else (0, 0, 0))); n = 'leg%d' % i; p.limb(n + 'a' + S, n + 'b' + S, n + 'c' + S, e + o, Y + d * .25, Y, np.eye(3))
        for S in 'LR':
            t, u = ndl(S) if ndl else (rest[S], None); needle(p, S, t, u)
        return p
    def ph(i, S): return ((i % 2) + (S == 'R')) % 2 * .5 + i * .05

    def crawl(t, st, lift, dy=0., duty=.60):
        def ft(i, S, k_=1.):
            q = (t - ph(i, S)) % 1.
            if q < duty: return A(0, 0, st / 2 * (1 - 2 * q / duty))
            a = (q - duty) / (1 - duty); return A(0, lift * k_ * np.sin(PI * a), -st / 2 + st * smooth(0, 1, a))
        def nd(S): o = ft(0, S, 1.5); return rest[S] + o, ND[S][1] + A(0, 0, .28 * o[1] - .10 * o[2])
        return pose(dy + .022 * wave(t, 2), 0, .02 * wave(t, 2, .1), .045 * wave(t, 1), .025 * wave(t, 1, .2), .05 * wave(t, 2, .1), .12, ft, wave(t, 2), abt=-.05 * wave(t, 1, .1), ndl=nd, abr=.04 * wave(t, 1, .15))

    def idle(t):
        def nd(S): k_ = pulse(t, .42, .47, .52, .58) if S == 'L' else pulse(t, .62, .67, .70, .76); return rest[S] + A(0, .16 * k_, -.04 * k_), ND[S][1] + A(0, 0, .05 * k_)
        return pose(.020 * wave(t), 0, .012 * wave(t), .03 * wave(t, 1, .2), 0, .045 * wave(t, 1, .1), .10 + .12 * max(0, wave(t, 2)), lambda i, S: (0, .06 * pulse(t, .14, .19, .23, .30) if (i, S) == (2, 'R') else 0, 0), wave(t, 3), abt=.03 * wave(t), ndl=nd)
    C.bake('idle', idle, 4.0); C.bake('walk', lambda t: crawl(t, .76, .19), .76 / .60 / 1.4); C.bake('run', lambda t: crawl(t, 1.28, .28, -.07), 1.28 / .60 / 4.2)

    def keyed(name, secs, T, B_, N_, mark, feet=None):
        """B_: y z gập xoay nghiêng bụng-gập hàm bụng-xoay; N_[S]: mũi kim x y z và hướng kim x y z."""
        T = np.asarray(T) / secs

        def fn(t):
            v = kf(t, T, B_); ns = {S: kf(t, T, N_[S]) for S in 'LR'}; return pose(v[0], v[1], v[2], v[3], v[4], v[5], v[6], (lambda i, S: feet(i, S, t * secs)) if feet else None, 1.5 * v[6], abt=v[7], ndl=lambda S: (ns[S][:3], ns[S][3:]))
        C.bake(name, fn, secs, False, marks=mark if isinstance(mark, dict) else dict(strike=mark))
    r0 = {S: np.r_[rest[S], ND[S][1]] for S in 'LR'}; mi = lambda q: np.asarray(q, float) * A(-1, 1, 1, -1, 1, 1) if len(q) == 6 else q; mi = lambda q: np.asarray(q, float) * np.array([-1, 1, 1, -1, 1, 1.]); O = (0, 0, 0, 0, 0, 0, .1, 0)
    # attack1: khâu hai mũi, trái rồi phải
    up_ = (.34, 1.05, 1.62, .02, -.62, .80); hit_ = (.10, .02, 2.28, -.12, -.72, .72)
    keyed('attack1', 1.7, [0, .42, .52, .64, .78, .90, 1.02, 1.20, 1.7], [O, (.06, -.22, -.16, -.22, .05, .10, .5, .10), (.07, -.24, -.18, -.25, .05, .12, .6, .12), (-.06, .20, .10, .16, -.03, -.10, .3, -.08), (-.03, .14, .04, .10, 0, -.05, .5, -.04), (-.09, .30, .12, -.18, .04, -.12, .3, .10), (-.09, .30, .12, -.18, .04, -.12, .2, .10), (-.04, .16, .05, -.08, .02, -.04, .2, .04), O], dict(L=[r0['L'], up_, up_, hit_, hit_, (.24, .02, 2.12, -.05, -.80, .60), (.30, .30, 1.90, 0, -.9, .45), (.34, .22, 1.75, 0, -.95, .3), r0['L']], R=[r0['R'], mi((.36, .60, 1.70, .02, -.80, .55)), mi(up_), mi(up_), mi((.32, 1.15, 1.60, .02, -.60, .82)), mi(hit_), mi(hit_), mi((.26, .20, 1.95, -.05, -.9, .4)), r0['R']]), dict(strike=.64, strike2=.90))
    # attack2: ôm hai kim kẹp lại rồi cắn
    op = (1.05, 1.10, 1.45, .10, -.55, .80); cl = (.16, .30, 1.75, -.45, -.70, .55)
    keyed('attack2', 1.8, [0, .55, .70, .84, 1.05, 1.35, 1.8], [O, (.20, -.28, -.42, 0, 0, .34, .9, 0), (.22, -.30, -.46, 0, 0, .38, 1.0, 0), (-.10, .48, .24, 0, 0, -.20, .05, 0), (-.10, .46, .22, .06, .03, -.16, 0, 0), (0, .10, .02, 0, 0, .05, .4, 0), O], dict(L=[r0['L'], op, op, cl, cl, (.38, .18, 1.70, 0, -.95, .3), r0['L']], R=[r0['R'], mi(op), mi(op), mi(cl), mi(cl), mi((.38, .18, 1.70, 0, -.95, .3)), r0['R']]), .84)
    # howl: bắt chéo kim trên đầu, kéo căng chỉ, khâu mạnh xuống đất
    X1 = (-.42, 2.75, 1.10, -.62, .78, .20); X2 = (-.46, 2.86, .98, -.66, .74, .10); ST = (.30, .02, 1.95, -.04, -.92, .40); PU = (.34, .02, 1.95, -.04, -.86, .50)
    X1 = (-.34, 3.30, .98, -.45, .88, .14); X2 = (-.42, 3.36, .84, -.50, .86, .04); XM = (.16, 2.05, 2.30, -.10, .05, 1.)
    keyed('howl', 3.6, [0, .30, .72, .88, .98, 1.10, 1.45, 1.75, 2.2, 2.7, 3.6], [O, (.02, -.10, -.18, 0, 0, .10, .3, 0), (.46, -.24, -.84, 0, 0, .44, 1.0, 0), (.50, -.30, -.92, .02, 0, .50, 1.15, 0), (.22, -.05, -.35, 0, 0, .15, .7, 0), (-.20, .16, .16, 0, 0, -.16, .3, 0), (-.20, .15, .16, 0, 0, -.18, .3, 0), (-.10, -.12, .02, .05, 0, .20, .7, .06), (-.02, -.18, -.06, -.04, 0, .26, .8, -.05), (.01, -.05, -.02, 0, 0, .08, .4, 0), O], dict(L=[r0['L'], (.55, .90, 1.75, .20, -.35, .90), X1, X2, XM, ST, ST, PU, PU, (.34, .24, 1.80, 0, -.93, .36), r0['L']], R=[r0['R'], mi((.55, .90, 1.75, .20, -.35, .90)), mi(X1), mi(X2), mi(XM), mi(ST), mi(ST), mi(PU), mi(PU), mi((.34, .10, 1.75, 0, -.95, .3)), r0['R']]), 1.10)
    C.bake('hit', lambda t: (lambda e: pose(-.09 * e, -.18 * e, -.16 * e, .20 * e, .10 * e, .18 * e, .1 + .7 * e, abt=-.15 * e, ndl=lambda S: (rest[S] + A(0, .30 * e, -.25 * e) * (1 if S == 'L' else .6), ND[S][1] + A(0, 0, .3 * e))))(pulse(t, 0, .18, .36, 1)), .60, False)

    def die(t):
        """Chồm lên lần cuối, chân co quắp, thân sập xuống, vầng trăng nghiêng tắt dần sang phải."""
        r = pulse(t, 0, .16, .22, .42); b = smooth(.24, .60, t) ** 1.2; c_ = smooth(.30, .92, t); p = Pose(sk); p.move('hips', .05 * b, .16 * r - (y0 - .45) * b + .03 * np.sin(PI * np.clip((t - .60) / .14, 0, 1)), -.12 * r - .05 * b); p.turn('hips', -.35 * r + .03 * b, .12 * b, .10 * b); p.turn('abdomen', .20 * r - .10 * b, -.10 * b, .34 * smooth(.40, .80, t))
        for S, s in (('L', 1), ('R', -1)): p.turn('jaw' + S, -.4 * r - .1 * b, s * (.25 * r + .15 * b)); p.turn('fang' + S, -.7 * r - 1.15 * b); p.turn('palp' + S, -.5 * b); p.turn('palp2' + S, .7 * b)
        for i, S in LEGS:
            a, k, e, f, d = L[(i, S)]; n = 'leg%d' % i; s = 1 if S == 'L' else -1; j_ = .06 * np.sin(i * 2.3 + s); k_ = smooth(.10 + .05 * i, .72 + .05 * i, t); G, q = p.glob('hips'); foot = f * (1 - .46 * k_) + cy * A(1, 0, 1) * .46 * k_ + A(0, .10 * np.sin(PI * k_), 0); R = rot(np.cross(Y, d), .95 * k_ + j_ * k_); p.limb(n + 'a' + S, n + 'b' + S, n + 'c' + S, foot + A(0, .012, 0) * k_ + R @ (e - f), Y + d * .25, Y, R)
        for S, s in (('L', 1), ('R', -1)): q = smooth(.18, .74 if S == 'L' else .86, t); u = unit(ND[S][1] * (1 - q) + A(-s * .85, -.10 - .18 * np.sin(PI * q), .55) * q); tp = rest[S] * (1 - q) + A(-s * .52, .045 if S == 'L' else .13, 1.72) * q + A(0, .35 * np.sin(PI * q) * (1 - q), 0); needle(p, S, tp, u)
        return p
    C.bake('die', die, 2.2, False); upz = lambda x, z: on((x, 2.6, z), (0, -1, 0))
    fit = Fit(sk, (A(0, y0 + .205, .32), unit(A(0, 1, .15)), Z, .125, .130, 'hips'), [(q, unit(c.slope(q[None])[0]), b, s) for q, b, s in ((upz(0, .02), 'hips', .6), (on((0, 2.2, .2), (0, -.72, -1)), 'abdomen', .8), (upz(0, -.62), 'abdomen', 1.), (on((0, 2.0, -1.8), (0, -.35, 1)), 'abdomen', 1.), (on((0, 1.5, -1.8), (0, 0, 1)), 'abdomen', .8))], [(on((s * 1.2, 1.72, -.60), (-s, 0, 0)), unit(A(s, .6, 0)), 'abdomen', 1.) for s in (1, -1)], [('leg%d%s%s' % (i, 'b', S), L[(i, S)][1], L[(i, S)][2], .046) for i in (0, 3) for S in 'LR'] + [('leg%d%s%s' % (i, 'b', S), L[(i, S)][1], L[(i, S)][2], .046) for i in (1,) for S in 'LR'], (A(0, 1.02, -.14), unit(A(0, .55, -1)) * -1, .150, .145, 'hips'), [(A(s * .080, y0 - .26, .58), 'jaw' + S, .8) for s, S in ((1, 'L'), (-1, 'R'))], (A(0, y0 + .2, -.2), 1.05, .85, 'hips'), 1.5, c, .02)
    sk.meta['looks_at'] = False; done('nhen_dem', sk, M, C, fit, dict(main='2a2636', second='5a4e72', metal='8a8f9c', cloth='3a2450', glow='c08aff', pale='b8a894'), 1.75, dict(walk=1.4, run=4.2))


from beasts_men import longbone as _old


def longbone_(a, b, r): p = _old(a, b, r, 6); p.n = -p.n if ((p.v - p.v.mean(0)) * p.n).sum() < 0 else p.n; return p
