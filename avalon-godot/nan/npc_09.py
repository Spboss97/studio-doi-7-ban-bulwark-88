"""Chương 9, Núi Lửa Ngủ: Renard, người thổi thuỷ tinh bằng dung nham. Vạm vỡ, đầu trọc; ống thổi dài với quả cầu đỏ rực, chùm phao thuỷ tinh sau lưng, mặt nạ chịu nhiệt hất lên, tạp dề da vảy."""
from npc import *

SOOT, SCALE, COPPER = '2b2a2e', '5b2723', 'b5683a'
END, TIP, MOUTH = 1.02, 1.055, -.34         # ống thổi, tính từ nắm tay phải: chỗ dính quả cầu, miệng ngậm
R0, R1 = .072, .158                 # bán kính quả cầu lúc nhỏ và lúc phồng
FLOATS = (('2f8f8c', (-.13, 1.42, -.30), .105), ('3f6fb0', (.12, 1.44, -.31), .115), ('7fc0a4', (.0, 1.62, -.27), .085), ('d9a03c', (-.02, 1.25, -.35), .110), ('2f8f8c', (.21, 1.24, -.27), .090), ('8c4f9c', (-.21, 1.22, -.26), .088), ('3f6fb0', (-.11, 1.05, -.31), .092), ('7fc0a4', (.10, 1.04, -.32), .098), ('c9d6d4', (.24, 1.58, -.24), .062), ('d9a03c', (-.22, 1.57, -.23), .060))


def npc_09():
    h = Human(1.83, headk=1.08, wide=1.24, belly=.12, limb=1.30, seed=291); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'a8684a'; hd = J['head']; hk = h.hk; g = np.random.default_rng(9)
    face(h, dict(jaw=1.16, chin=1.12, brow=1.25, nose=1.18, nosew=1.25, bridge=.8, cheek=1.0, fat=.25, age=.42, eye=.98, open=.80, iris='7a5a30', haircol='1f1a1a', browcol='1f1a1a', browthick=1.7, lips='7c3f36', mouthw=1.08, ear=1.10, ruddy=1.6, stubble=.5), SK, hollow=.3)
    cl = h.h['clay']; people.beard(h, '1d1a1c', '4a4042', length=.045, n=54, wide=.010, chin=False, mlong=.075, seed=5, wild=.06, curlup=.75); smear(M.parts[0], SOOT, .35, 30., .52, .72, by=lambda v: smooth(hd[1] + .02, hd[1] + .12, v[:, 1]))
    # khuyên tai đồng, mặt nạ chịu nhiệt hất ngược lên đỉnh đầu
    for s_ in (1, -1): h.onhead(tube(ringpts(10, .012) @ rot((1, 0, 0), PI / 2) @ rot((0, 1, 0), PI / 2) + A(s_ * .088, .060, -.012), .0024, 5, closed=True, stuff=METAL, col=C_(COPPER)))
    browband(h, .168, .014, .010, .004, .004, '3a231a', 30); u, v = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(-1, 1, 11)); th = u * 1.15; sh_ = 1 - .16 * np.maximum(v, 0) ** 2; Gm = np.stack([np.sin(th) * .122 * sh_, v * .125, np.cos(th) * .112 * sh_ - .030], -1); mk = [sheet(Gm, .007, (0, 0, 1), stuff=METAL, col=C_(COPPER) * .72)]; e = np.concatenate([Gm[0], Gm[1:, -1], Gm[-1, ::-1][1:], Gm[::-1, 0][1:-1]]); mk += [tube(e, .0065, 6, closed=True, stuff=LEATHER, col=C_('2c1d17')), tube(Gm[4, 2:-2] + A(0, 0, .006), np.tile([.004, .017], (11, 1)), 6, ref=(0, 0, 1), shape=SQ, stuff=METAL, col=C_('0f1518')), tube(Gm[4, 2:-2] + A(0, 0, .009), np.tile([.002, .010], (11, 1)), 6, ref=(0, 0, 1), shape=SQ, stuff=GLOW, col=C_('ff8a3c'), glow=.25)] + [lathe([(0, .006), (.007, .004), (.009, 0)], 7, stuff=METAL, col=BRASS).map(rot((1, 0, 0), PI / 2), Gm[r_, c_] + A(0, 0, .008)) for r_ in (1, 9) for c_ in (2, 7, 12)] + [box((0, -.055 - .022 * i, .088 - .001 * i), (.050 - .008 * i, .006, .010), None, .001, stuff=METAL, col=C_('1c1614')) for i in range(3)]
    smear(mk[0], SOOT, .7, 17., .46, .66); h.onhead(join(mk).map(rot((1, 0, 0), -1.22), (0, .196, .030))); [h.onhead(lathe([(0, .012), (.016, .010), (.018, 0), (.016, -.006)], 10, stuff=METAL, col=IRON).map(rot((0, 0, 1), -s_ * PI / 2), (s_ * .090, .168, .005))) for s_ in (1, -1)]; [h.onhead(tube([(s_ * .094, .168, .005), (s_ * .108, .195, .020), (s_ * .110, .215, .040)], np.tile([.004, .010], (3, 1)), 6, ref=(1, 0, 0), stuff=METAL, col=IRON)) for s_ in (1, -1)]
    # quần dày, ủng thấp bọc đồng, thân trần dưới áo da cộc tay
    lb, h.limb = h.limb, 1.06; h.trousers(col='3a3433', low=.16, tris=5200, loose=.004, amp=1.0); h.limb = lb; smear(last(h)[0], '6d5a50', .5, 10.); h.boots(.27, '241c1b', straps=2, buckle=C_(COPPER), grow=.020)
    with fine(.9): a_ = h.trunk.like(); h.sleeves(a_, .002, .60, .0); a_.d = np.maximum(a_.d, np.float32(up(1.00) - a_.ax[1][None, :, None])); a_.d = np.maximum(a_.d, np.float32(a_.ax[1][None, :, None] - up(1.475))); q = a_.part(7600, stuff=SKIN, col=C_(SK))
    q.col = q.col * (.92 + .16 * fbm(q.v, 22)[:, None]); smear(q, SOOT, .45, 11., .50, .72); M.add(q, h.TR + ['neck', 'claviL', 'claviR', 'armL', 'armR', 'foreL', 'foreR'], eps=.02, soft=8)
    c = vest(h, .013, '3d3330', low=.95, neck=(.115, 1.485, .150), arm=(.205, 1.375, .085, .135), stuff=LEATHER, tris=5200, amp=.6); b, p, n = h.band(c.core, up(1.02), .056, .009, '2a1c18', ['hips', 'spine'], lift=.030); h.buckle(p[0], n[0], .030, C_(COPPER), 'hips')
    # tạp dề da vảy: yếm trên và vạt dưới phủ vảy đỏ sẫm, mép vảy ánh đồng
    def scales(P, N, sc, bind=None, w=None, tone=0.):
        up__ = A(0, 1, 0); out = []
        for i, (q, nn) in enumerate(zip(P, N)): R = frame(unit(nn + A(0, .28, 0))); s = slab(np.array([[-.5, .5], [-.56, -.25], [0, -.75], [.56, -.25], [.5, .5]]) * sc, .0045, .0012, stuff=LEATHER, col=mix(C_(SCALE), C_('8a3c2a'), g.random() * .7)); s.col = mix(s.col, C_(COPPER), (.75 * smooth(-.45 * sc, -.72 * sc, s.v[:, 1]))[:, None]); out.append(s.map(R, q))
        return out
    n1 = 7; ys = np.linspace(up(1.375), up(1.06), 9); P = []; N = []
    for i, y in enumerate(ys): wd = np.interp(i, [0, 8], [.095, .150]) * k; xs = np.linspace(-wd, wd, 5 + i // 3) + (.0 if i % 2 else .010); o = c.core.hit(np.stack([xs, 0 * xs + y, 0 * xs + .5], 1), A(0, 0, -1), .012); P.append(o); N.append(c.core.slope(o))
    M.add(join(scales(np.concatenate(P), np.concatenate(N), .050 * k)), h.TR, eps=.02)
    y = np.linspace(up(1.41), up(1.04), 8); x = np.linspace(-1, 1, 9); Pt = c.core.hit(np.array([[A(xx * np.interp(yy, [up(1.04), up(1.41)], [.165, .105]) * k, yy, .5) for xx in x] for yy in y]).reshape(-1, 3), A(0, 0, -1), .010).reshape(8, 9, 3); M.add(sheet(Pt, .005, (0, 0, 1), stuff=LEATHER, col=C_('3a1b18')), h.TR, eps=.03)
    ap, G = h.skirt(up(1.035), up(.42), .125, 0, 0, '3a1b18', grow=.052, a0=-.92, a1=.92, cols=17, rows=16, thick=.006, stuff=LEATHER); P, N = [], []
    for i in range(1, 12): cc = np.linspace(.06, .94, 7 - (i % 2)); q, nn = h.on_sheet(G, np.full(len(cc), i / 12), cc, .004); nn = np.where((nn @ A(0, 0, 1))[:, None] < 0, -nn, nn); P.append(q); N.append(nn)
    sc = join(scales(np.concatenate(P), np.concatenate(N), .078 * k)); h.hang(sc, np.clip((up(1.035) - sc.v[:, 1]) / (up(1.035) - up(.42)), 0, 1), 1., up(1.035))
    for s_ in (1, -1): h.strap(c.core, [(s_ * .085, up(1.385), .13), (s_ * .098, up(1.425), .0), (s_ * .06, up(1.33), -.13), (-s_ * .06, up(1.12), -.13), (-s_ * .10, up(1.05), -.10)], .016, '2a1c18', h.TR, lift=.010, n=24)
    # găng dài cháy sém tới quá khuỷu
    z_ = k * h.limb; gc = Clay(np.minimum(J['fore'], J['hand']) - .13, np.maximum(J['fore'], J['hand']) + .12, .0055); gc.cone(J['fore'] - h.d * .045 * k, J['hand'], .058 * z_, .040 * z_, 0); gc.ball(J['fore'] - h.d * .045 * k, A(.066, .030, .066) * z_, .02); gc.bend(lambda q: .004 * np.sin((q @ h.d2) * 95), .01); s = gc.part(1700, stuff=LEATHER, col=C_('8a5a34')); f = np.clip(((s.v - J['fore']) @ h.d2) / np.linalg.norm(J['hand'] - J['fore']), 0, 1); s.col = mix(s.col, C_('1d1614'), smooth(.35, 1., f + .25 * (fbm(s.v, 24) - .5))[:, None]); M.add(s, ['armL', 'foreL'], mirror=True, eps=.03); h.hands('2a201d', glove=True, grow=.006, tris=2700)
    # chùm phao thuỷ tinh màu trong lưới dây sau lưng, khung gỗ cong
    q = []; col_ = lambda c_, v_: mix(C_(c_), A(1, 1, 1), (.55 * smooth(.35, .95, unit(v_) @ unit(A(-.4, .8, -.5))))[:, None])
    dangle(h, 'floats', 'chest', A(0, up(1.38), -.13 * k), (0, -.3, -.12), 2.2, .45, .35)
    for i, (c_, at, r) in enumerate(FLOATS):
        o = A(at[0], up(at[1]) / k, at[2]) * k; e = np.linspace(0, PI, 9); b_ = lathe([(np.sin(a) * r, -np.cos(a) * r) for a in e], 14, stuff=STONE, col=C_(c_), glow=.10); b_.col = col_(c_, b_.v); q.append(b_.map(None, o)); q.append(lathe([(0, .016), (.014, .012), (.016, 0), (.010, -.006)], 8, stuff=STONE, col=C_(c_) * .7).map(None, o + A(0, r, 0)))
        for w in range(3): R = rot((0, 1, 0), w * PI / 3 + i); a = circ(16); q.append(tube(np.stack([np.cos(a) * (r + .003), np.sin(a) * (r + .003), 0 * a], 1) @ R.T + o, .0034, 3, closed=True, stuff=CLOTH, col=C_('b79a68')))
        q.append(tube(ringpts(14, r * .87 + .003, None, r * .48) + o, .0034, 3, closed=True, stuff=CLOTH, col=C_('b79a68'))); q.append(tube([o + A(0, r, 0), mix(o + A(0, r, 0), A(0, up(1.52), -.18 * k), .6)], .0045, 4, stuff=CLOTH, col=C_('b79a68')))
    put(h, q, 'floats'); put(h, [tube(curve([A(s_ * .10, up(1.02), -.15 * k), A(s_ * .11, up(1.30), -.17 * k), A(s_ * .09, up(1.56), -.20 * k), A(s_ * .02, up(1.70), -.22 * k)], 10), .013, 7, stuff=WOOD, col=C_('4a2e20')) for s_ in (1, -1)] + [tube([A(-.12, y, -.165 * k), A(.12, y, -.165 * k)], .011, 6, stuff=WOOD, col=C_('4a2e20')) for y in (up(1.10), up(1.34))], 'chest')
    # kìm và kéo cắt thuỷ tinh ở thắt lưng
    q0 = p[8] + n[8] * .030; dangle(h, 'tongs', 'hips', q0, (0, -.25, 0), 1., .4, .8); put(h, [tube(curve([(s_ * .020, .02, 0), (s_ * .026, -.05, 0), (-s_ * .006, -.13, .002 * s_), (-s_ * .022, -.22, 0), (-s_ * .003, -.29, 0)], 9), .0055, 5, stuff=METAL, col=IRON * 1.1) for s_ in (1, -1)] + [lathe([(0, .008), (.010, .006), (.012, 0), (0, -.008)], 8, stuff=METAL, col=C_(COPPER)).map(rot((1, 0, 0), PI / 2), (0, -.105, 0))], 'tongs', frame(n[8] * [1, 0, 1]), q0)
    # ống thổi: sắt, tay cầm quấn gỗ, đầu nung đỏ; quả cầu phồng được nhờ ba đôi khớp
    toZ = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]); gr = h.grip * A(-1, 1, 1); pt = lambda y: gr + toZ @ A(0, y, 0); pi_ = tube([[0, MOUTH, 0], [0, .3, 0], [0, .74, 0], [0, END, 0]], [.0105, .0105, .0105, .0125], 8, n=22, stuff=METAL, col=IRON * .9); hot = smooth(.62, .98, pi_.v[:, 1])[:, None]; pi_.col = mix(pi_.col, C_('ff5a1e'), hot); pi_.glow = pi_.glow + .75 * hot[:, 0]
    h.held(join([pi_, lathe([(.006, MOUTH - .030), (.0145, MOUTH - .028), (.0165, MOUTH - .012), (.0115, MOUTH + .012)], 10, stuff=METAL, col=BRASS), tube([[0, -.11, 0], [0, 0, 0], [0, .11, 0]], [.0175, .0195, .0175], 9, n=5, stuff=WOOD, col=C_('6b4128')), tube([[0, .30, 0], [0, .52, 0]], .0180, 9, stuff=WOOD, col=C_('6b4128'))] + [tube(ringpts(9, .019, None, y), .0035, 4, closed=True, stuff=METAL, col=C_(COPPER)) for y in (-.11, .11, .30, .52)]))
    ce = pt(TIP); h.sk.add('glass', 'itemR', ce, None, .02); AX = [toZ @ A(*e) for e in np.eye(3)]
    for i, d in enumerate(AX):
        for s_ in (1, -1): h.sk.add('gl%d%s' % (i, 'ab'[s_ < 0]), 'glass', ce + d * s_ * .02)
    for q in M.parts: q.w = np.pad(q.w, ((0, 0), (0, len(h.sk.names) - q.w.shape[1])))
    n_ = 13; e = np.linspace(0, PI, n_); s = lathe([(np.sin(a) * R0, -np.cos(a) * R0) for a in e], 22, stuff=GLOW, glow=.80); u_ = unit(s.v); sw = noise(np.stack([u_[:, 0] * 2.2 + u_[:, 1] * 2, u_[:, 1] * 3.5, u_[:, 2] * 2.2], 1) + 5); s.col = mix(mix(C_('ff6a1e'), C_('ffc24a'), smooth(.35, .75, sw)[:, None]), C_('d8361a'), smooth(.0, -.95, u_[:, 1])[:, None] * .5); W = np.zeros((len(s.v), len(h.sk.names)))
    for i in range(3):
        for s_ in (1, -1): W[:, h.sk.i('gl%d%s' % (i, 'ab'[s_ < 0]))] = np.maximum(u_[:, i] * s_, 0) / 3 ** .5
    W[:, h.sk.i('glass')] = 1 - W.sum(1); M.add(s.map(toZ, ce), w=W); M.add(lathe([(.0125, -.075), (.022, -.066), (.030, -.045), (.020, -.03)], 12, stuff=GLOW, col=C_('ff7a28'), glow=.8).map(toZ, ce), 'glass', soft=0)
    h.sk.meta['lights'] = [dict(bone='glass', off=[0, 0, 0], col='ff7a30', range=3.4, power=.70)]

    m = Mover(h, .05, dict(feet=((.070, .09), (.075, -.06)), shift=.010, turn=-.06, hipr=.01)); C = hop(h, dict(cuoi=.12, cau=.25))

    def blowpipe(p, at, d, spin=0., size=0., el=(-.8, -.45, -.6), el2=(.85, -.55, -.4), on=.41, left=1., free=None, flip=False):
        """Nắm tay phải ở at, ống chỉ theo d; tay trái đỡ ở on. size 0..1: quả cầu nhỏ hay phồng."""
        d = unit(A(*d)); x_ = unit(np.cross(d, (.3, 1, .1))); y_ = np.cross(d, x_); m.grip(p, 'R', at, d, x_ * np.cos(spin) + y_ * np.sin(spin), elbow=el, flip=flip); G, o = p.glob('itemR'); dd = unit(G @ (toZ @ A(0, 1, 0)))
        if left > .5: m.grip(p, 'L', (o + dd * on) / k, dd, (0, 1, 0), elbow=el2, own=False, flip=flip and on < 0)
        r = R0 + (R1 - R0) * size; back = r - R0; p.t['glass'] = toZ @ A(0, back * .93, 0)
        for i, a in enumerate(AX):
            for s_ in (1, -1): p.t['gl%d%s' % (i, 'ab'[s_ < 0])] = a * s_ * 3 ** .5 * (r - R0)
        return o, dd

    HOLD, DIR = A(-.205, 1.03, .22), A(.50, .52, .80)

    def arms(p, t, mode):
        b = .004 * wave(t, 2 if mode == 'walk' else 1)
        if mode == 'talk':
            blowpipe(p, HOLD + A(0, b, 0), DIR + A(0, .02 * wave(t, 1), 0), TAU * t, .42, left=0.); w = wave(t, 1) * .5 + .5; m.hand(p, 'L', (.35 + .05 * wave(t, 2), 1.06 + .14 * w, .30 + .03 * wave(t, 3)), (.85, -.7, -.5), along=(.40, .20 + .3 * wave(t, 2), .8), palm=(-.35, .85, .1), curl=.35)
        elif mode == 'walk': blowpipe(p, HOLD + A(.01, b + .012 * wave(t, 2), .015 * wave(t, 1)), DIR + A(0, .08 + .03 * wave(t, 2, .1), 0), 0., .42)
        else: blowpipe(p, HOLD + A(0, b, 0), DIR + A(.02 * wave(t, 1), .02 * wave(t, 1, .2), 0), TAU * t * 2, .42 + .03 * wave(t, 2))
    common(m, C, arms, None, dict(stride=.60, lift=.075, bob=.022, sway=.036, width=.03, lean=.05), wspeed=1.10, secs=5.6)

    def work(t):
        """Xoay ống, đưa lên miệng thổi ba hơi cho quả cầu phồng, giơ cao ra ngắm xuyên qua nó, lắc đầu, xoay nhanh cho thuỷ tinh rút lại rồi làm lại từ đầu."""
        bl = pulse(t, .10, .19, .50, .57); see = pulse(t, .55, .64, .78, .86); no = pulse(t, .70, .73, .78, .81); puffs = [pulse(t, a, a + .025, a + .070, a + .095) for a in (.20, .30, .40)]; pf = sum(puffs); size = .42 + .58 * sum(smooth(a + .01, a + .085, t) for a in (.20, .30, .40)) / 3 - .58 * smooth(.84, .955, t); spin = TAU * (6 * t + 3 * smooth(.82, .97, t)); b = .004 * wave(t, 2)
        p = m.pose(); m.trunk(p, .05 * bl - .03 * see + .05 * pf - .05 * pulse(t, .16, .19, .195, .22), -.06 - .10 * bl + .10 * see, .0, (.010 - .012 * see, -.012 - .012 * pf, .0), 0, 0, .01, (.06 * bl - .02 * see + .04 * pf, .04 * bl + .10 * see + .20 * no * np.sin(TAU * (t - .70) / .055), .05 * see)); m.leg(p, 'L', .070, .09, yaw=.22); m.leg(p, 'R', .075, -.06, yaw=.30)
        H0, oh = p.glob('head'); lip_ = oh + H0 @ (A(0, .034, .112) * hk); d1 = unit(A(.10, -.72, .74)); a1 = (lip_ + d1 * (-MOUTH + .022)) / k; a2, d2_ = A(-.20, 1.22, .34), unit(A(.30, .12, .95)); dh = unit(A(.45, -.28, .85)); at = mix(mix(HOLD + A(0, b, 0), a1, bl), a2, see); d = mix(mix(dh, d1, bl), d2_, see); blowpipe(p, at, d, spin, size, mix(A(-.8, -.45, -.6), A(-.8, -.9, -.1), bl), mix(A(.85, -.55, -.4), A(.8, -.9, -.1), bl), on=.41 - .16 * bl - .10 * see, flip=True); p.turn('jaw', .035 * pf); return m.skirts(p)
    C.bake('work', work, 11.0); finish(h, 'npc_09', C)
