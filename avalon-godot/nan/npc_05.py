"""Chương 5, Tu Viện Câm: Sơ Odile, người thắp nến giữ mộ. Nhỏ, thẳng, im lặng; mũ vải trắng hai cánh rộng như con mòng biển, khay nến trước ngực."""
from npc import *

LINEN, HABIT, WAX = 'cfc9ba', '2d3146', 'efe3c0'
CAND = [(-.092, .030, .085), (-.048, .078, .120), (.006, .096, .070), (.056, .070, .105), (.098, .022, .080)]      # x, z, cao: năm cây sẽ được châm
TW = .078         # khay: tâm cách khớp


def candle(x, z, H_, r=.0125, seed=0):
    g = np.random.default_rng(seed); q = [lathe([(0, 0), (r * 1.25, 0), (r * 1.05, .010), (r, H_ - .006), (r * .82, H_), (r * .5, H_ - .003), (0, H_ - .004)], 9, stuff=BONE, col=hexc(WAX)).map(None, (x, .010, z)), tube([[x, H_ + .004, z], [x + .001, H_ + .017, z]], .0016, 3, stuff=CLOTH, col=hexc('2a221c'))]
    for i in range(3): a = g.uniform(0, TAU); L = g.uniform(.25, .6) * H_; q.append(tube([[x + np.sin(a) * r * .95, H_ + .007, z + np.cos(a) * r * .95], [x + np.sin(a) * r * 1.08, H_ + .007 - L, z + np.cos(a) * r * 1.08]], [[.003, .003], [.0052, .0052]], 5, n=4, stuff=BONE, col=hexc(WAX) * 1.03))
    return q


def flame(s=1.): return lathe([(0, 0), (.0058, .006), (.0066, .013), (.0042, .023), (0, .037)], 7, stuff=GLOW, col=hexc('ffc766'), glow=.95).map(None, (0, 0, 0), s)


def npc_05():
    h = Human(1.58, fem=1., headk=1.13, wide=.90, limb=.92, bust=.45, seed=251); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'dcb39a'
    face(h, dict(jaw=.92, chin=.94, brow=.60, nose=1.02, nosew=.90, nosel=1.08, bridge=.3, cheek=.98, fat=.45, age=.34, fem=1., eye=1.14, open=.92, iris='6f86a0', haircol='8a8178', browcol='7c736a', browthick=.9, browtilt=-.002, lips='a86a60', lip=.95, smile=.35, mouthw=1.0, ruddy=.8, long=1.03), SK, hollow=0., mat='npc_05')
    # khăn trùm cổ và cằm (wimple), viền gọn quanh mặt
    c = Clay((-.16, -.17, -.17), (.16, .28, .16), .0042); c.ball((0, .130, -.020), (.092, .116, .108), 0); c.cone((0, .045, -.012), (0, -.095, -.024), .078, .080, .05); c.ball((0, -.105, -.020), (.128, .050, .115), .05); i = Clay((-.16, -.17, -.17), (.16, .28, .16), .0042); i.d = c.d + .009; i.ball((0, .100, .105), (.0565, .080, .10), .008); c.d = np.maximum(c.d, -i.d); c.bend(lambda p: -(1 - np.abs(2 * noise(np.stack([p[:, 0] * 22, p[:, 1] * 9 + 40 * np.abs(p[:, 0]), p[:, 2] * 16], 1) + 2) - 1)) ** 3 * .006 * smooth(.04, -.02, p[:, 1]), .010); q = c.part(4200, stuff=CLOTH, col=hexc(LINEN)); hd = J['head']; w = np.zeros((len(q.v), len(h.sk.names))); lo = smooth(.03, -.07, q.v[:, 1]); q = q.map(None, hd, h.hk); w[:, h.sk.i('head')] = 1 - lo; w[:, h.sk.i('neck')] = lo * .45; w[:, h.sk.i('chest')] = lo * .55; M.add(q, w=w)
    # mũ hai cánh hồ bột: chỏm ôm đầu, hai cánh rộng vểnh lên, mép trước lùi sau trán
    cr = Clay((-.14, .09, -.17), (.14, .32, .13), .0045); cr.ball((0, .160, -.022), (.100, .116, .122), 0); X_, Y_, Z_ = np.abs(cr.ax[0][:, None, None]), cr.ax[1][None, :, None], cr.ax[2][None, None, :]; cr.d = np.maximum(cr.d, np.float32((.172 + .010 * (Z_ + .022) / .124) - Y_)); h.onhead(cr.part(1500, stuff=CLOTH, col=hexc(LINEN)))
    a = circ(28); d = ringout(28); P = np.stack([np.sin(a) * .101, .176 + .010 * np.cos(a), -.022 + np.cos(a) * .124], 1); h.onhead(tube(P, np.tile([.0035, .011], (28, 1)), 6, ref=d, closed=True, shape=SQ, stuff=CLOTH, col=hexc(LINEN) * .96))
    for g_, S_ in ((1, 'L'), (-1, 'R')):
        root = hd + A(g_ * .080, .190, -.045) * h.hk; h.sk.add('wing' + S_, 'head', root); h.sk.springs.append(dict(root='wing' + S_, end='wing' + S_, tip=[g_ * .28, .06, 0.], stiff=3.2, drag=.40, grav=.12, r=.02, kind='lamp')); u = np.linspace(0, 1, 13); v = np.linspace(-1, 1, 8); U, V = np.meshgrid(u, v, indexing='ij')
        X = -.040 + .420 * U; Y = -.012 + .085 * np.sin(PI * np.clip(U * .92, 0, 1)) ** .9 + .030 * U ** 3 - .030 * V * (1 - .5 * U) - .018 * V * V * (1 - U) + .005 * np.sin(U * 10 + V * 2); Z = -.020 - .055 * U ** 1.6 + V * (.108 - .052 * U ** 1.8); G = np.stack([g_ * X, Y, Z], -1); s = sheet(G, .0042, (0, 1, 0), stuff=CLOTH, col=hexc(LINEN)); s.col = s.col * (1 - .12 * smooth(.2, .0, np.abs(s.v[:, 0]) - .02))[:, None]; put(h, s, 'wing' + S_, None, root, h.hk)
        e = np.concatenate([G[:, 0], G[-1, 1:-1], G[::-1, -1]]); put(h, tube(e, .0042, 4, stuff=CLOTH, col=hexc(LINEN) * .93), 'wing' + S_, None, root, h.hk)
    # áo dòng chàm thẫm, tay rộng, khăn vai trắng, yếm dài xám
    with fine(.8): sh = h.shirt(.014, .88, .034, .985, col=HABIT, amp=1.0, tris=9500, open_neck=1.47)
    smear(last(h)[0], '45496a', .5, 9.); h.skirt(up(1.02), up(.075), .150, 11, .021, HABIT, grow=.020, rows=26, cols=76, trim='22263a', trimw=.04, thick=.006); smear(last(h)[0], '6a6872', .55, 8., by=lambda v: smooth(.35, .05, v[:, 1])); smear(last(h)[0], '45496a', .4, 9.)
    ys = np.linspace(up(1.40), up(1.035), 7); x = np.linspace(-.085, .085, 7) * k; Pt = sh.core.hit(np.array([[A(xx, y, .4) for xx in x] for y in ys]).reshape(-1, 3), A(0, 0, -1), .026).reshape(7, 7, 3); Pt[..., 2] = np.maximum(Pt[..., 2], Pt[..., 2].mean(1, keepdims=True) - .006); M.add(sheet(Pt, .004, (0, 0, 1), stuff=CLOTH, col=hexc('8d8f9b')), h.TR, eps=.03)
    ap, G = h.skirt(up(1.035), up(.15), .165, 2, .006, '8d8f9b', grow=.066, a0=-.50, a1=.50, cols=16, rows=20, trim='5d6072', trimw=.03, thick=.005); smear(ap, 'c9c2a8', .5, 22., .52, .66)
    b, p, n = h.band(sh.core, up(1.03), .016, .008, 'b9a37a', ['hips', 'spine'], lift=.052, stuff=CLOTH)
    a = circ(30); P = np.stack([np.sin(a) * .128, up(1.430) / k - .010 * np.cos(a), -.014 + np.cos(a) * .104], 1) * k; M.add(tube(P, np.tile([.010, .036], (30, 1)) * k, 8, closed=True, ref=np.stack([np.sin(a), .75 + 0 * a, np.cos(a)], 1), stuff=CLOTH, col=hexc(LINEN)), ['chest', 'neck', 'claviL', 'claviR'], eps=.03)
    # tràng hạt gỗ bên hông, thánh giá nhỏ
    q = p[6] + n[6] * .014; dangle(h, 'beads', 'hips', q, (0, -.30, 0), .6, .3, .8); be = []; cv = curve([[-.020, 0, 0], [-.030, -.14, .014], [0, -.25, .020], [.030, -.14, .014], [.020, 0, 0]], 24); g = np.random.default_rng(4)
    for i, c_ in enumerate(cv): be.append(lathe([(0, -.0068), (.0062, -.002), (.0062, .002), (0, .0068)], 6, stuff=WOOD, col=hexc('6b3f26') * (1.25 if i % 6 == 0 else 1.)).map(None, c_, 1.35 if i % 6 == 0 else 1.))
    be += [box((0, -.300, .020), (.009, .075, .008), None, .002, stuff=WOOD, col=hexc('4d2d1b')), box((0, -.285, .020), (.044, .009, .008), None, .002, stuff=WOOD, col=hexc('4d2d1b'))]; put(h, be, 'beads', frame(n[6] * [1, 0, 1]), q)
    # giày quấn vải để đi không tiếng
    h.boots(.13, 'a39a86', straps=2, buckle=IRON, grow=.016); h.hands(skin=SK, tris=2700)
    # ống nến dự trữ đeo chéo sau lưng, một dây duy nhất
    R = rot((0, 0, 1), -.50); at = A(-.02, up(1.24), -.175 * k - .02); qv = [lathe([(0, -.17), (.050, -.17), (.056, -.15), (.060, .10), (.066, .11), (.058, .118), (.052, .08), (0, .08)], 13, stuff=LEATHER, col=hexc('5a3b28')), tube(ringpts(13, .061, None, .02), np.tile([.003, .010], (13, 1)), 5, closed=True, stuff=LEATHER, col=hexc('38241a')), tube(ringpts(13, .057, None, -.11), np.tile([.003, .010], (13, 1)), 5, closed=True, stuff=LEATHER, col=hexc('38241a'))]
    for i in range(8): a = i * 2.4; r = .036 * np.sqrt((i + .4) / 8); L = .16 + .07 * np.sin(i * 1.9); qv += [lathe([(0, -.05), (.0125, -.05), (.0122, L), (0, L + .006)], 8, stuff=BONE, col=hexc(WAX) * (.94 + .02 * (i % 4))).map(None, (np.sin(a) * r, .06, np.cos(a) * r)), tube([[np.sin(a) * r, .06 + L, np.cos(a) * r], [np.sin(a) * r, .082 + L, np.cos(a) * r]], .0016, 3, stuff=CLOTH, col=hexc('cfc5ac'))]
    put(h, qv, 'chest', R, at); h.strap(sh.core, [(-.09, up(1.34), -.12), (-.105, up(1.425), -.01), (-.06, up(1.34), .11), (.02, up(1.22), .13), (.10, up(1.11), .11), (.135, up(1.07), .0), (.08, up(1.11), -.12)], .015, '5a3b28', h.TR, lift=.044, n=28)
    # khay nến trên tay trái: năm ngọn có khớp riêng để tắt và cháy
    at = J['hand'] + A(.10, .05, .16); h.sk.add('tray', 'handL', at); tr = [lathe([(0, 0), (.128, 0), (.138, .004), (.146, .022), (.139, .024), (.130, .010), (0, .010)], 26, stuff=METAL, col=hexc('b98d45')).map(np.diag([1., 1, .86]), (0, 0, .03))]
    for i, (x, z, H_) in enumerate(CAND): tr += candle(x, z, H_, seed=i)
    for i, (x, z, H_) in enumerate(((-.05, -.022, .055), (.045, -.015, .048), (0, .035, .036))): tr += candle(x, z, H_, .015, 9 + i)
    g = np.random.default_rng(6)
    for i in range(9): a = g.uniform(0, TAU); r = g.uniform(.03, .11); tr.append(lathe([(.018, 0), (.012, .003), (0, .004)], 8, stuff=BONE, col=hexc(WAX)).map(np.diag([1., 1, .9]), (np.sin(a) * r, .010, .03 + np.cos(a) * r * .8), g.uniform(.6, 1.3)))
    put(h, tr, 'tray', None, at)
    for i, (x, z, H_) in enumerate(CAND): f = at + A(x, H_ + .016, z); h.sk.add('fl%d' % i, 'tray', f); put(h, flame(1.12), 'fl%d' % i, None, f)
    # que mồi dài: chụp tắt và ngọn lửa ở đầu
    ROD = .40; h.held(join([tube([[0, -.10, 0], [0, .2, 0], [0, ROD - .02, 0]], [.0085, .0070, .0055], 7, n=5, stuff=WOOD, col=hexc('6b4a30')), lathe([(0, .02), (.008, .015), (.017, -.012), (.013, -.010), (0, .008)], 9, stuff=METAL, col=hexc('b98d45')).map(None, (.028, ROD - .02, 0)), tube(curve([[0, ROD - .06, 0], [.014, ROD - .02, 0], [.028, ROD + .008, 0], [.028, ROD, 0]], 7), .003, 4, stuff=METAL, col=hexc('b98d45')), tube([[0, ROD - .03, 0], [0, ROD, 0]], .0026, 4, stuff=BONE, col=hexc(WAX)), flame(.95).map(None, (0, ROD - .002, 0))]))
    h.sk.meta['lights'] = [dict(bone='tray', off=[0, .16, .16], col='ffb765', range=2.4, power=.16)]

    m = Mover(h, -.02, dict(feet=((-.02, .02), (-.015, -.02)), shift=.004, hipr=.005, nod=.10)); C = hop(h, dict(cuoi=.1, lo=.35))

    def tray(p, c, lit=(1, 1, 1, 1, 1), t=0.):
        """Khay ở c, lòng bàn tay trái đỡ dưới đáy."""
        c = A(*c); m.hand(p, 'L', c + A(.075, -.045, -.085), (.75, -.9, -.4), along=unit(A(-.45, .10, .88)), palm=(0, 1, .05), curl=.18); G, o = p.glob('handL'); p.R['tray'] = G.T; p.t['tray'] = G.T @ (c * k - o) - h.sk.off('tray')
        for i, l in enumerate(lit): p.t['fl%d' % i] = A(.0006 * np.sin(t * TAU * 11 + i * 2), -.056 * (1 - l) + .0008 * np.sin(t * TAU * 13 + i), 0)

    def rod(p, tip, d, elbow=(-.8, -.7, -.5)):
        d = unit(A(*d)); m.grip(p, 'R', A(*tip) - d * ROD / k, d, (0, 1, .3), elbow=elbow)

    def arms(p, t, mode):
        b = .004 * wave(t, 2 if mode == 'walk' else 1); tray(p, (.045, 1.085 + b, .335), t=t)
        if mode == 'talk': w = wave(t, 1) * .5 + .5; rod(p, (-.30 - .03 * wave(t, 2), 1.44 + .05 * w, .42), (-.12 + .2 * wave(t, 1), .85, .45))
        else: rod(p, (-.245, 1.41 + b, .30), (-.10, .97, .22))

    def talk(p, t, mode):      # giữ lời thề im lặng: đưa ngón tay... bằng que mồi, gật đầu
        arms(p, t, mode)
    common(m, C, arms, talk, dict(stride=.40, lift=.035, bob=.008, lean=.02, sway=.010, twist=.05), wspeed=.85, secs=5.6)

    def work(t):
        """Châm từng ngọn, từ trái sang phải; nhắm mắt cúi đầu; thổi tắt; làm lại."""
        ts = [.10, .22, .34, .46, .58]; lit = [smooth(a - .004, a + .030, t) * (1 - smooth(.905 + .006 * i, .925 + .006 * i, t)) for i, a in enumerate(ts)]; busy = pulse(t, .02, .08, .61, .69); bow = pulse(t, .66, .74, .82, .88); blow = pulse(t, .86, .90, .94, .985); c = A(.030, 1.085 + .004 * wave(t, 2), .345)
        row = [c * k + A(x, H_ + .030, z) for x, z, H_ in CAND]; T_ = [0]; V = [A(-.245, 1.41, .30)]
        for a, q in zip(ts, row): q = q / k; T_ += [a - .045, a - .012, a + .018]; V += [q + A(-.02, .055, -.01), q, q + A(0, .012, 0)]
        T_ += [.70, 1.]; V += [A(-.245, 1.41, .30)] * 2; tip = kf(t, T_, np.array(V)); look = (tip[0] - .03) * 1.4 * busy
        p = m.pose(); m.trunk(p, .05 * busy + .10 * bow + .13 * blow, .05 * busy + look * .25, 0, (0, -.006 - .006 * bow, 0), .01, 0, 0, (.20 * busy + .38 * bow + .22 * blow, look, .03 * wave(t, 1))); m.leg(p, 'L', -.02, .03); m.leg(p, 'R', -.015, -.02); tray(p, c, lit, t); rod(p, tip, unit(mix(A(-.10, .97, .22), A(.75, -.20, .22), busy)))
        if blow > 0: p.turn('jaw', .05 * blow)
        return m.skirts(p)
    C.bake('work', work, 9.0); finish(h, 'npc_05', C)
