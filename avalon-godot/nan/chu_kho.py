"""Năm bà chủ tiệm vũ khí còn lại: chung khuôn mặt và động tác với chu_vu_khi (Brenna), khác tóc, trang phục, màu mắt, mày, môi và dấu riêng trên da theo tuổi, nghề và nơi ở.
python3 chu_kho.py [nesse isolt signe hedda cerys]      ra: chu_vu_khi_TÊN"""
from chu import *
from chu_vu_khi import mat_ba, dong_tac, DA


def nguoi(tall, wide, seed, **kw):
    h = Human(tall, fem=1., headk=1.11, wide=wide, limb=kw.pop('limb', 1.04), bust=.55, seed=seed, **{**dict(belly=.04), **kw}); return h, h.k, h.J, h.up, h.M


KHUYU = (-1., -.12, -.05)      # khuỷu phải đưa ra ngoài, không lún vào áo
HONG = (.232, .985, .150), (1., .05, -.22)      # tay chống hông: khuỷu trái ra ngang, không lún vào lưng áo


def ngoai(h, day=.040):
    """Khối phủ ngoài cả áo lẫn vai áo phồng, để khăn choàng và cổ lông nằm lên trên."""
    c = h.trunk.like(); c.d -= day; h.sleeves(c, day, 0., .012, .05); return c


def vien(h, G, y0, y1, col='d9b45e', r=(.0040, .0062), hem=True):
    """Nẹp thêu chạy theo hai mép và gấu của vạt áo, đung đưa cùng vạt."""
    L = [G[:, 0], G[:, -1]] + [G[-1]] * hem; c = G.mean(1, keepdims=True); o = unit((G - c) * A(1, 0, 1))
    for P, n in zip(L, (o[:, 0], o[:, -1], o[-1])): q = tube(P + n * .0035, np.tile(r, (len(P), 1)), 5, ref=n, stuff=CLOTH, col=hexc(col)); h.hang(q, np.clip((y0 - q.v[:, 1]) / (y0 - y1), 0, 1), 1., y0)


# mắt, da tay (khớp nước da trên tấm mặt), khoé cười của từng người; mày, môi, tàn nhang, sẹo, nốt ruồi ở SAU_CO trong mat_moi.py
NET = dict(nesse=dict(SK='d6b09a', iris='7f93a3', sag=.004), isolt=dict(SK='bc8762', iris='3b2415'), signe=dict(SK='dcab90', iris='3f7a3c'), hedda=dict(SK='d29c7c', iris='a8742a'), cerys=dict(SK='e8cabb', iris='7db0d6'))


def khan_choang(h, ao_, y=1.12, ho=.10, ho2=.34, rows=16, cols=64, slot=4):
    """Khăn choàng len ôm cổ, đổ theo vai rồi rủ quanh bắp tay; mép trước xòe dần, ghim đồng ở cổ, tua ở gấu. Đi theo cùng xương với áo bên dưới."""
    k, up, M = h.k, h.up, h.M; c = ngoai(h, .034); O = A(0, up(1.335), -.012 * k); T, U = np.meshgrid(np.linspace(0, 1, rows), np.linspace(0, 1, cols), indexing='ij'); mo = ho + (ho2 - ho) * T; Q = mo + (TAU - 2 * mo) * U; e = 1.24 - 1.24 * smooth(0, 1, T) ** .8
    d = np.stack([np.sin(Q) * np.cos(e), np.sin(e), np.cos(Q) * np.cos(e)], -1); P = c.hit((O + d * .5).reshape(-1, 3), -d.reshape(-1, 3), .004).reshape(d.shape); r = np.maximum.accumulate(np.hypot(P[..., 0], P[..., 2] - O[2]), 0); n1 = rows // 2; y0 = P[..., 1]; G = P.copy()
    day = up(y) - .040 * k - .045 * k * np.cos(Q) * -1 + .012 * k * np.sin(Q * 7); f = np.clip((T - .5) / .5, 0, 1); h0 = y0[n1 - 1:n1]; Y = np.where(T < .5, y0, h0 + (day - h0) * f); r = np.where(T < .5, r, np.maximum(r[n1 - 1:n1], r[-1:] * .98) * (1 - .0 * f) + .014 * k * f + .008 * k * f * np.sin(Q * 11 + 1)); G = np.stack([np.sin(Q) * r, Y, np.cos(Q) * r + O[2]], -1)
    for _ in range(4): G[1:-1, 1:-1] = (G[1:-1, 1:-1] * 2 + G[:-2, 1:-1] + G[2:, 1:-1] + G[1:-1, :-2] + G[1:-1, 2:]) / 6
    for _ in range(8): G[1:-1, 0] = (G[1:-1, 0] * 2 + G[:-2, 0] + G[2:, 0]) / 4; G[1:-1, -1] = (G[1:-1, -1] * 2 + G[:-2, -1] + G[2:, -1]) / 4      # hai mép trước thẳng
    N = unit(np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))); N = N * np.sign((N * (G - O)).sum(-1, keepdims=True)); q = sheet(G, .006, N, (up(1.47) - up(y), 1.4), stuff=CLOTH, slot=slot, col=C_(W)); tr = cKDTree(ao_.v)

    def nang(v): D, i = tr.query(v, 24); w = np.exp(-(D / (.030 * k)) ** 2) + 1e-6; w = (ao_.w[i] * w[..., None]).sum(1); w = np.pad(w, ((0, 0), (0, len(h.sk.names) - w.shape[1]))); s = h.sk.i('chest'); w = w * .72; w[:, s] += .28 * 1.; return w / w.sum(1, keepdims=True)
    M.add(q, w=nang(q.v)); x = np.linspace(.01, .99, 84) * (cols - 1); a = x.astype(int); u = (x - a)[:, None]; P = G[-1][a] * (1 - u) + G[-1][a + 1] * u; g = np.random.default_rng(4); t = locks(P + A(0, .004, 0), A(0, -1, 0) + g.normal(size=P.shape) * .10, .040 * g.uniform(.8, 1.2, len(P)), .0046, .6, 3, 4, (0, -1, 0), .3, .05, 4, col=C_(W) * .92, stuff=CLOTH); t.slot[:] = slot; M.add(t, w=nang(t.v))
    o = (G[1, 0] + G[1, -1]) / 2; o = o + unit(o - O) * .008; M.add(lathe([(0, .006), (.014, .004), (.020, 0), (.016, -.005)], 16, stuff=METAL, col=BRASS).map(rot((1, 0, 0), PI / 2 - .5), o), 'chest', soft=0)


def khan_co(h, y=1.452, r=.078, day=1., slot=4, col=W):
    k, up = h.k, h.up; a = circ(30); P = np.stack([np.sin(a) * r, up(y) / k - .010 * np.cos(a) + .004 * np.sin(3 * a), -.014 + np.cos(a) * r * .90], 1) * k
    h.M.add(tube(P, np.stack([.012 * day * (1 + .15 * np.sin(5 * a)), .021 * day * (1 + .12 * np.sin(4 * a + 1))], 1), 9, ref=ringout(30), closed=True, stuff=CLOTH, slot=slot, col=C_(col), shape=lambda b: 1 + .10 * np.sin(5 * b)), ['chest', 'neck'], eps=.03)


def tay_dai(h, skin=DA): h.hands(skin=skin, tris=2400)


def nesse():
    """Hàn Nesse, 62, Ngã Ba Sồi: búi tóc bạc thấp sau gáy, khăn choàng len, váy dài, tạp dề vải."""
    h, k, J, up, M = nguoi(1.65, 1.14, 921, belly=.16); mat_ba(h, True, 15000, mat='chu_vu_khi_nesse', **NET['nesse'])
    bun(h, TOC, CHAN, line=H.fringe(.180, .112, .036), at=(0, .098, -.122), r=(.044, .038, .036), n=(95, 80), wide=.0122, wild=.05, seed=6, strands=16)
    h.boots(.20, '3f3026', straps=1, buckle=IRON, grow=.008); s_ = ao(h, tris=5600, amp=.5, cao=1.455, loose=.010); vs, v_ = ghi_le(h, [s_], .024, low=.93, neck=(.080, 1.470, .095), arm=(.205, 1.372, .060, .112), amp=.7, tris=4400); tay(h, NET['nesse']['SK'], .30, 2, .0480, rr=(.0385, .0278))
    h.skirt(up(1.02), up(.085), .150, 10, .020, W, grow=.026, rows=15, cols=62, slot=1, trim='a8a098', trimw=.05)
    p_, G = h.skirt(up(1.035), up(.34), .150, 4, .008, W, grow=.052, a0=-.80, a1=.80, rows=14, cols=30, slot=3, trim='c9c0b0', trimw=.05)
    b = h.band(vs.core, up(1.035), .034, .007, '3a2a1e', ['hips', 'spine'], lift=.030); h.buckle(b[1][0], b[2][0], .020, IRON, 'hips'); n = lambda a: int(round(a / TAU * 40)) % 40; tui_deo(h, b, n(1.30), 'khoa', vong_khoa(5), (0, -.12, 0), out=.034); h.pouch(b[1][n(-1.5)], b[2][n(-1.5)], (.080, .090, .045), '5a3b26')
    # khăn choàng len phủ vai, tua ở mép, ghim đồng trước ngực
    khan_choang(h, s_, y=1.225)
    dong_tac(h, 'chu_vu_khi_nesse', ('4a4438', 'c9c2b2', '8a7f6c', '4d5a63', 'f2ddd0', 'b9b4aa'), KHUYU, HONG, -.302)


def isolt():
    """Isolt, 49, Bến Đèn: búi cao cài trâm bạc, áo khoác dài xanh đêm viền vàng mở vạt trước, váy trong, thắt lưng lụa."""
    h, k, J, up, M = nguoi(1.74, 1.02, 922); mat_ba(h, False, 15000, mat='chu_vu_khi_isolt', **NET['isolt'])
    st = join([tube([[.092, .262, -.060], [0, .238, -.082], [-.088, .212, -.104]], [.0030, .0042, .0034], 7, n=7, stuff=METAL, col=SILVER if 'SILVER' in globals() else hexc('c4ccd9')), lathe([(0, .009), (.007, .005), (.009, 0), (.006, -.006), (0, -.008)], 12, stuff=METAL, col=GOLD).map(None, (.094, .263, -.059))])
    bun(h, TOC, CHAN, line=H.fringe(.182, .108, .034), at=(0, .226, -.082), r=(.046, .038, .044), n=(100, 85), wide=.0116, wild=.03, seed=9, strands=10, stick=st)
    h.boots(.30, '2c2226', straps=1, buckle=BRASS, grow=.008); s_ = ao(h, tris=5600, tay_=.93, amp=1.0, cao=1.462, loose=.014); tay_dai(h, NET['isolt']['SK']); vs, v_ = ghi_le(h, [s_], .022, low=.93, neck=(.078, 1.470, .120), arm=(.205, 1.372, .060, .112), amp=.35, tris=4600)
    h.skirt(up(1.01), up(.10), .120, 9, .016, W, grow=.014, rows=13, cols=50, slot=3); _, G = h.skirt(up(1.02), up(.17), .180, 8, .014, W, grow=.036, a0=.42, a1=TAU - .42, rows=15, cols=62, slot=1, edgefn=lambda Q: .05 * np.cos(Q)); vien(h, G, up(1.02), up(.17))
    b = h.band(vs.core, up(1.045), .062, .008, W, ['hips', 'spine'], lift=.018, stuff=CLOTH, slot=4); h.buckle(b[1][0], b[2][0], .024, GOLD, 'hips', round_=True); n = lambda a: int(round(a / TAU * 40)) % 40
    dinh(h, vs, [(0, up(y), .5) for y in (1.315, 1.270, 1.225, 1.180, 1.135)], .0068, GOLD)
    for s in (1, -1): y = np.linspace(1.345, 1.11, 14); P = mat(vs, np.stack([s * (.042 + .010 * np.sin(PI * (y - 1.11) / .24)) * k, up(y), 0 * y + 1], 1), .003); M.add(tube(P, [.0030, .0045], 6, stuff=CLOTH, col=hexc('d9b45e')), h.TR, eps=.03)      # nẹp thêu vàng
    [cuffroll(h, t, .0345, c, d, w_, bump=.0) for t, c, d, w_ in ((.86, 'd9b45e', .0050, .012), (.80, '2f3a4a', .0046, .040))]; khan_co(h, 1.462, .072, .55, 4); h.pouch(b[1][n(1.5)], b[2][n(1.5)], (.070, .080, .040), '33262a')
    tui_deo(h, b, n(-1.35), 'dao', [tube([[0, .080, 0], [0, .0, 0]], [[.010, .008], [.009, .007]], 8, n=4, stuff=METAL, col=hexc('c4ccd9')), box((0, .0, 0), (.044, .008, .014), None, .003, stuff=METAL, col=GOLD), tube([[0, -.01, 0], [0, -.13, 0], [0, -.19, 0]], [[.0150, .007], [.0125, .006], [.003, .003]], 8, n=7, stuff=LEATHER, col=hexc('27304a'))], (0, -.19, 0), out=.034)
    dong_tac(h, 'chu_vu_khi_isolt', ('2f3d55', 'cfc6b4', '4a2f3a', 'a8792e', W, '6a5a4c'), KHUYU, HONG)


def signe():
    """Signe, 26, Chân Núi Khói: hai bím tóc đỏ, cổ lông, áo săn da ngắn, quần da, ủng cao viền lông, vảy rồng đeo cổ."""
    h, k, J, up, M = nguoi(1.72, 1.03, 923); mat_ba(h, False, 15000, mat='chu_vu_khi_signe', **NET['signe']); hd, hk = J['head'], h.hk
    line = H.fringe(.180, .118, .036); h.onhead(H.cap(h.h, line, .0055, 2200, hexc(TOC) * .55))
    for s in (1, -1):
        B = A(s * .078, .062, -.040)
        for i, m in enumerate((60, 52)): h.onhead(combed(h, lambda p: np.minimum(line(p), s * p[..., 0] + .004), B, m, .0122, .0062 + .0034 * i, hexc(TOC) * (.84 + .12 * i), hexc(CHAN) * (.86 + .12 * i), 11 + i + s, .05))
        bim(h, [hd + B * hk, hd + A(s * .102, -.030, -.005) * hk, A(s * .112, up(1.445), .085), A(s * .100, up(1.345), .172), A(s * .094, up(1.235), .182)], name='bim' + ('L' if s > 0 else 'R'), r=.0148, turns=6)
    h.trousers(col='4a3a30', low=.28, loose=.004, tris=4000, stuff=LEATHER); h.boots(.38, '3f2c20', straps=3, buckle=IRON, grow=.020, cuffcol='5a4030'); s_ = ao(h, tris=5600, amp=1.1, cao=1.452); vs, v_ = ghi_le(h, [s_], .024, low=.93, neck=(.078, 1.470, .080), arm=(.205, 1.372, .060, .112), amp=.5, tris=4400, stuff=LEATHER); tay(h, NET['signe']['SK'], .06, 2, .0505, rr=(.0385, .0280))
    h.skirt(up(1.00), up(.60), .085, 7, .012, W, grow=.030, a0=.30, a1=TAU - .30, rows=9, cols=48, slot=1, stuff=LEATHER, edgefn=lambda Q: .035 * np.abs(np.sin(Q * 5)))
    b = h.band(vs.core, up(1.030), .046, .008, '2f1f16', ['hips', 'spine'], lift=.020); h.buckle(b[1][0], b[2][0], .026, IRON, 'hips'); n = lambda a: int(round(a / TAU * 40)) % 40
    a = np.linspace(0, TAU, 41)[:-1]; c_ = ngoai(h, .030); r1, n1 = h.ring(c_, up(1.462), 40, (0, 0, -.01), .002); r2, n2 = h.ring(c_, up(1.438), 40, (0, 0, -.01), .004)
    with fine(1., 3, 3): h.furband(np.concatenate([r1, r2]), 250, .066 * k, .0125, '6e5f50', ['chest', 'neck'], seed=4, spreadk=.022, tipcol='cbbda4', droop=.8)
    last(h)[0].giu = True
    # dây chéo có đinh, vảy rồng đỏ trước ngực, găng da
    h.strap(vs.core, [tuple(mat(vs, [[-.110 * k, up(1.380), 1]])[0]), tuple(mat(vs, [[0, up(1.220), 1]])[0]), tuple(mat(vs, [[.130 * k, up(1.060), 1]])[0])], .030 * k, '3a261a', h.TR, lift=.006)
    q = mat(vs, [[.004, up(1.262), 1]], .016)[0]; M.add(lathe([(0, .030), (.014, .012), (.017, -.004), (.010, -.020), (0, -.026)], 10, stuff=STONE, col=hexc('b23a24'), glow=.10).map(np.diag([1., 1., .35]), q), 'chest', soft=0); P = curve([A(-.074 * k, up(1.440), .085), q + A(-.010, .034, 0), q + A(0, .026, 0), q + A(.010, .034, 0), A(.074 * k, up(1.440), .085)], 22); M.add(tube(vs.onto(P, .006), .0022, 5, stuff=LEATHER, col=hexc('2a1a12')), h.TR, eps=.03)
    [cuffroll(h, t, r_, c, d, w_, bump=.02) for t, r_, c, d, w_ in ((.80, .0355, '3f2c20', .0050, .070), (.52, .0400, '6f4b2e', .0060, .010), (.93, .0325, '6f4b2e', .0050, .008))]
    h.pouch(b[1][n(1.9)], b[2][n(1.9)], (.080, .085, .050), '5a3b26'); h.pouch(b[1][n(-1.6)], b[2][n(-1.6)], (.065, .080, .045), '6b4630')
    dong_tac(h, 'chu_vu_khi_signe', ('6b2f2a', 'e0d8c4', '7a5236', 'd9c9a0', 'fff2ea', 'b06a34'), KHUYU, HONG)


def hedda():
    """Hedda, 33, Thành Cờ Trắng: tóc cột đuôi ngựa cao, áo giáp vải chần, tấm choàng quân kho, bao tay da, chùm khóa."""
    h, k, J, up, M = nguoi(1.77, 1.10, 924); mat_ba(h, True, 15000, mat='chu_vu_khi_hedda', **NET['hedda']); hd, hk = J['head'], h.hk
    B = A(0, .168, -.112); chai(h, B, H.fringe(.182, .124, .040), seed=13, strands=8, n=(105, 85), wide=.0120); L = [hd + p * hk for p in (B, B + A(0, .002, -.045), B + A(0, -.060, -.075), B + A(0, -.130, -.074), B + A(0, -.200, -.060))]; ch = h.sk.chain('duoi', 'head', L, .024, stiff=.8, drag=.38, grav=.5, kind='hair'); pad(h); g = np.random.default_rng(5)
    m = 64; d = unit(A(0, .55, -1) + g.normal(size=(m, 3)) * .22); q = locks(np.repeat(B[None], m, 0) + g.normal(size=(m, 3)) * A(.010, .010, .004), d, .255 * g.uniform(.80, 1.08, m), .0116, .42, 10, 4, (0, -1, .10), 2.2, .06, 6, col=hexc(TOC) * .92, tipcol=hexc(CHAN), vary=.16, stuff=HAIR); q = q.map(None, hd, hk); s_ = np.clip((hd[1] + B[1] * hk - q.v[:, 1]) / (.21 * hk), 0, 1); M.add(q, w=along(h.sk, q, ch, s_, 'head')); h.onhead(tube(ringpts(14, .0175, None, 0, (0, 0, 0)) @ rot((1, 0, 0), .9).T + B + A(0, .004, -.012), .0062, 7, closed=True, stuff=LEATHER, col=hexc('3a261a')))
    h.trousers(col='3c4048', low=.28, loose=.006, tris=4000); h.boots(.38, '33271f', straps=2, buckle=IRON, grow=.020, cuffcol='4a382c'); s_ = ao(h, tris=5600, tay_=.80, amp=.8, cao=1.462, loose=.018); vs, v_ = ghi_le(h, [s_], .030, low=.93, neck=(.076, 1.478, .070), arm=(.210, 1.372, .062, .114), amp=.25, tris=5600)
    v_.col = v_.col * (1 - .16 * np.cos(v_.v[:, :1] / k * TAU * 17) ** 8)      # đường chần dọc
    h.skirt(up(1.00), up(.62), .075, 6, .010, W, grow=.034, rows=9, cols=48, slot=1, trim='9aa0a6', trimw=.06)
    bb, G = tap_de(h, vs, top=1.345, low=.50, half=(.098, .118), under=[v_, s_], grow=.018, col=W, slot=4, stuff=CLOTH, flare=.115, a=.52, trim='7f8fae', straps='4a5a76')
    y = np.linspace(-1, 1, 9); P = mat(bb, np.stack([np.r_[-.034, 0, .034, 0, -.034] * k, up(1.235) + np.r_[0, .046, 0, -.046, 0] * k, np.ones(5)], 1), .003); P = np.concatenate([np.linspace(P[i], P[i + 1], 6)[:-1] for i in range(4)]); M.add(tube(P, [.0024, .0052], 5, closed=True, stuff=CLOTH, col=hexc('4a5a76')), h.TR, eps=.02)      # dấu quân kho hình thoi
    b = h.band(vs.core, up(1.030), .046, .008, '2a1c14', ['hips', 'spine'], lift=.032); h.buckle(b[1][0], b[2][0], .027, IRON, 'hips'); n = lambda a: int(round(a / TAU * 40)) % 40; tui_deo(h, b, n(1.25), 'khoa', vong_khoa(7), (0, -.12, 0), out=.030); h.pouch(b[1][n(-1.3)], b[2][n(-1.3)], (.085, .095, .050), '4a3324'); h.pouch(b[1][n(2.1)], b[2][n(2.1)], (.070, .080, .045), '4a3324')
    tay_dai(h, NET['hedda']['SK']); [cuffroll(h, t, r_, c, d, w_, bump=0.) for t, r_, c, d, w_ in ((.66, .0395, '4a3324', .0062, .080), (.42, .0440, '2a1c14', .0060, .009), (.88, .0350, '2a1c14', .0055, .009))]; khan_co(h, 1.458, .076, .9, 3)
    dong_tac(h, 'chu_vu_khi_hedda', ('46546c', 'a8a294', '5a6a86', 'e8e6de', W, 'c9a468'), KHUYU, HONG)


def cerys():
    """Cerys, 27, Thành Bạc: tóc đen dài xõa che chỗ tai cụt, áo nỉ xám bạc dài tới mắt cá, khăn mềm quấn cổ, dải lưng lụa."""
    h, k, J, up, M = nguoi(1.69, .98, 925, limb=1.0); mat_ba(h, False, 15000, mat='chu_vu_khi_cerys', **NET['cerys'])
    with fine(1., 7, 3): people.longhair(h, TOC, CHAN, part=.012, length=.165, n=125, wide=.0090, seed=7, back=.02, high=.178, curl=.03, face=.92)
    h.boots(.16, '5a5c62', straps=0, grow=.007); s_ = ao(h, tris=5600, tay_=.93, amp=1.1, cao=1.462, loose=.020); tay_dai(h, NET['cerys']['SK']); vs, v_ = ghi_le(h, [s_], .022, low=.93, neck=(.078, 1.476, .085), arm=(.205, 1.372, .060, .112), amp=.6, tris=4400)
    h.skirt(up(1.02), up(.075), .150, 9, .018, W, grow=.022, rows=15, cols=62, slot=1); _, G = h.skirt(up(1.03), up(.52), .115, 6, .012, W, grow=.040, a0=.75, a1=TAU - .75, rows=11, cols=48, slot=3, edgefn=lambda Q: -.05 * np.cos(Q)); vien(h, G, up(1.03), up(.52), 'cfd8e6')
    b = h.band(vs.core, up(1.045), .046, .007, W, ['hips', 'spine'], lift=.022, stuff=CLOTH, slot=4); n = lambda a: int(round(a / TAU * 40)) % 40
    for i, (s, L) in enumerate(((.012, .42), (-.030, .34))): q = b[1][n(.35)] + b[2][n(.35)] * .012; dangle(h, 'dai%d' % i, 'hips', q, (s, -L, .02), .9, .4, .5); put(h, sheet(np.stack([curve([q * 0 + A(u, 0, 0), A(s + u * 1.1, -L * .5, .016), A(s * 1.6 + u * 1.3, -L, .030)], 10) for u in (-.015, 0, .015)], 1), .0022, (0, 0, 1), stuff=CLOTH, slot=4), 'dai%d' % i)
    for s in (1, -1): y = np.linspace(1.36, 1.08, 14); P = mat(vs, np.stack([s * (.030 + .045 * ((y - 1.08) / .28) ** 1.5) * k, up(y), 0 * y + 1], 1), .003); M.add(tube(P, [.0026, .0045], 5, stuff=CLOTH, col=hexc('cfd8e6')), h.TR, eps=.03)      # nẹp bạc
    h.scarf(W, tails=1, length=.30, slot=4, side=-1); [cuffroll(h, t, .0350, 'aab4c4', .0046, .014, bump=0.) for t in (.88,)]
    dong_tac(h, 'chu_vu_khi_cerys', ('74819a', 'e4e6ea', '4a566e', 'a9bbd2', W, '2a2220'), KHUYU, HONG)


MOI = dict(nesse=nesse, isolt=isolt, signe=signe, hedda=hedda, cerys=cerys)
if __name__ == '__main__': a = sys.argv[1:] or list(MOI); [MOI[n]() for n in a]
