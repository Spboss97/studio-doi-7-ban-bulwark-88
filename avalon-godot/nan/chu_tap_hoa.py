"""Người bán tạp hóa (Quill Gánh Hàng, Ông Finn Vớt Sông, Zeb Nhát Gan): nón rơm rộng vành, ria, đòn gánh trên vai phải với hai sọt đầy đồ lặt vặt."""
from chu import *
DAI, CAO = .66, 1.500      # nửa đòn gánh, độ cao đòn trên vai (cỡ người)
SOT = -.62      # đáy sọt dưới đầu đòn


def sot(kind):
    """Sọt đan bốn dây treo ở 0, đồ hàng lặt vặt bên trong."""
    y0, y1 = SOT, SOT + .20; q = weave([(y0 + i * .025, *[.125 + .055 * (i / 8) ** .8] * 2) for i in range(9)], 26, .0125, 12, 'b08a52', seed=3 + kind); g = np.random.default_rng(11 + kind)
    for i in range(4): a = PI / 4 + i * PI / 2; q.append(tube([[0, -.02, 0], [np.sin(a) * .176, y1 + .01, np.cos(a) * .176]], .0042, 4, n=3, stuff=CLOTH, col=hexc('a58a58')))
    q.append(tube(ringpts(8, .012) @ rot((1, 0, 0), PI / 2) + A(0, -.012, 0), .0052, 5, closed=True, stuff=METAL, col=IRON)); c = Clay((-.19, y0, -.19), (.19, y1 + .05, .19), .012); c.ball((0, y1 - .028, 0), (.140, .046, .140), 0); q.append(c.part(500, stuff=CLOTH, col=hexc('6d5a44' if kind else '4f5b58')))
    top = y1 + .005
    if kind == 0:      # nồi đồng, thang gãy, chổi, cuộn dây, lọ
        q.append(lathe([(0, 0), (.060, 0), (.078, .025), (.080, .060), (.070, .085), (.074, .092), (.066, .092), (.062, .080), (.060, .030), (0, .020)], 18, stuff=METAL, col=hexc('b5683a')).map(rot((0, 0, 1), .30), (.055, top - .020, .045))); a = np.linspace(-PI / 2, PI / 2, 9); q.append(tube(np.stack([np.sin(a) * .072, .085 + np.cos(a) * .070, 0 * a], 1) @ rot((0, 0, 1), .30).T + A(.055, top - .020, .045), .0036, 5, stuff=METAL, col=IRON))
        for x in (-.030, .030): q.append(tube([[-.10 + x, top - .06, -.05], [-.13 + x, top + .30, -.075]], .0095, 6, n=3, stuff=WOOD, col=hexc('8a6a42')))
        for i in range(4): u = .25 + i * .22; o = A(-.10, top - .06, -.05) * (1 - u) + A(-.13, top + .30, -.075) * u; q.append(tube([o + A(-.034, 0, 0), o + A(.034, 0, 0)], .0065, 5, stuff=WOOD, col=hexc('9a7a4c')))
        for i in range(4): q.append(tube(ringpts(14, .044 - .003 * i, None, .012 * i, (-.035, top + .010, .095)), .0075, 5, closed=True, stuff=CLOTH, col=hexc('b59a66')))
        q.append(lo('4f8f8a', .028, .110, label=True).map(rot((1, 0, 0), .15), (.095, top + .095, -.070))); q.append(tube([[.03, top - .05, -.09], [.045, top + .36, -.12]], .0070, 6, n=4, stuff=WOOD, col=hexc('9a7a4c'))); m = 22; q.append(locks(np.tile(A(.045, top + .33, -.12), (m, 1)) + g.normal(size=(m, 3)) * .006, A(.05, 1, -.08) + g.normal(size=(m, 3)) * .16, .12, .0045, .5, 3, 3, (0, 1, 0), .1, seed=4, col=hexc('c9a24e'), stuff=WOOD))
    else:      # cuộn vải, đèn lồng, la bàn, lồng bẫy chuột, sách
        for i, (cl, z) in enumerate((('8c3a34', -.060), ('3f6a78', .000), ('c9a24e', .055))): t = np.linspace(-.115, .115, 5); q.append(tube(np.stack([t - .020, 0 * t + top + .030 + .008 * (i % 2), 0 * t + z - .03], 1) @ rot((0, 1, 0), .2 * i - .2).T, .030, 10, stuff=CLOTH, col=hexc(cl)))
        q.append(lantern(.62, 'ffb347', BRASS * .8).map(None, (.110, top + .150, .060))); q.append(box((-.075, top + .035, .100), (.110, .030, .080), rot((0, 1, 0), .5) @ rot((1, 0, 0), .2), .004, stuff=LEATHER, col=hexc('6a3a2c'))); q.append(box((-.075, top + .035, .101), (.106, .024, .081), rot((0, 1, 0), .5) @ rot((1, 0, 0), .2), .001, stuff=CLOTH, col=hexc('e4dac0')))
        cg = A(-.095, top + .080, -.075); q += [box(cg + A(0, y, 0), (.110, .007, .075), None, .002, stuff=WOOD, col=hexc('8a6a42')) for y in (-.030, .035)] + [tube([cg + A(x, -.030, z), cg + A(x, .035, z)], .0020, 3, stuff=METAL, col=IRON) for z in (-.032, .032) for x in np.linspace(-.048, .048, 6)]
    return join(q)


def chu_tap_hoa():
    h = Human(1.74, headk=1.13, wide=1.00, belly=.10, limb=1.00, seed=951); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'cf9c74'
    sink(h, .030); dau(h, dict(jaw=1.0, chin=.96, brow=.88, nose=1.35, nosew=1.10, bridge=.3, cheek=1.12, thin=.25, age=.30, eye=1.12, open=1.0, ear=1.15, iris='5b4a2c', browup=.006, browthick=1.25, lips='9f5b4d', smile=1.5, ruddy=1.3, mouthw=1.20, stubble=.25), SK, hollow=.5)
    with fine(FINE[0], 5, 3): H.hairdo(h, H.fringe(.164, .098, .010), TOC, CHAN, ((130, .052, .0078, .05, .45), (110, .058, .0070, .13, .45)), 9, wild=.09, hat=(.146, -.06)); ria(h, .0060, .040, bend=.65)
    # nón rơm bện, dải vải, quai dưới cằm
    X = rot((1, 0, 0), -.10) @ rot((0, 0, 1), .05) @ rot((0, 1, 0), PI); br = coil([(.262, .128), (.236, .142), (.210, .152), (.184, .159), (.158, .163), (.132, .166), (.108, .170)], 26, .0165, 'd2b06a', '9a7a40', sides=4, flat=.42); cr = coil([(.104, .172), (.101, .192), (.097, .212), (.090, .232), (.076, .248), (.054, .258), (.028, .263), (.004, .264)], 22, .0135, 'd8b872', '9a7a40', sides=4, flat=.55); u = coil([(.258, .122), (.216, .146), (.172, .157), (.130, .161), (.098, .165)], 20, .0215, '8f7440', '6b5228', sides=3, flat=.20)
    for q in (br, cr, u): h.onhead(q.map(X, (0, .004, -.010)))
    a = circ(28); h.onhead(tube(ringpts(28, .1105, None, .182), np.tile([.0040, .0145], (28, 1)), 6, ref=ringout(28), closed=True, shape=SQ, stuff=CLOTH, slot=4).map(X, (0, .004, -.010))); fe = np.stack([curve([[.106, .175, .010], [.128, .225, -.010], [.128, .275, -.055], [.104, .300, -.100]], 12) + A(0, .8, .35) * w * np.sin(np.linspace(.12, PI, 12))[:, None] ** .7 for w in np.linspace(-.020, .020, 5)], 1); h.onhead(sheet(fe, .0014, (1, 0, 0), stuff=FEATHER, col=hexc('5f7f8a')))
    h.onhead(tube(h.h['clay'].onto(curve([(.082, .150, -.006), (.080, .080, .012), (.050, .008, .040), (0, -.022, .052), (-.050, .008, .040), (-.080, .080, .012), (-.082, .150, -.006)], 28), .0035), np.tile([.0016, .0040], (28, 1)), 5, ref=(0, 0, 1), stuff=LEATHER, col=hexc('4a2f1e')))
    # quần túm, tất, giày; áo rộng, áo ghi-lê nhiều túi, dây lưng vải
    h.trousers(col='59513f', low=.26, loose=.007, tris=5200); h.boots(.32, '6b5a42', straps=0, grow=.006); h.boots(.13, '4a3222', straps=0, grow=.012); s_ = ao(h, .60, 1.2, 1.445); vs, v_ = ghi_le(h, [s_], .026, low=.93, neck=(.082, 1.478, .150), arm=(.200, 1.372, .062, .116), amp=.5, tris=5600); h.skirt(up(1.01), up(.76), .060, 7, .012, W, grow=.034, a0=.06, a1=TAU - .06, cols=54, rows=9, slot=1, trim='a8a094', trimw=.09)
    forearms(h, SK, n=1000, r=(.0395, .0285)); q = last(h)[0]; c = q.v * A(1, 1, 1); c[:, 0] = np.abs(c[:, 0]); q.f = q.f[(((c - J['fore']) @ h.d2) > .48 * np.linalg.norm(J['hand'] - J['fore']))[q.f].all(1)]; h.hands(skin=SK, tris=2800); cuffroll(h, .60, .0470, W, .009, .020); last(h)[0].slot[:] = 2
    dinh(h, vs, [(.006, up(y), .5) for y in (1.285, 1.235, 1.185, 1.135, 1.085)], .0072, BRASS); n = lambda a: int(round(a / TAU * 40)) % 40
    for y, l_ in ((1.035, .022), (1.012, .025)): b = h.band(vs.core, up(y), .024, .009, W, ['hips', 'spine'], lift=l_, stuff=CLOTH, slot=4)
    for g in (1, -1):      # túi vuông trên áo, có nắp
        for y, x in ((1.250, .085), (1.120, .095)): o = vs.onto(np.array([[g * x * k, up(y), .25]]), .004)[0]; N = vs.slope(o[None])[0]; X_ = frame(N); M.add(join([box((0, -.008, 0), (.062, .062, .010), None, .004, stuff=CLOTH, slot=1, col=A(.86, .86, .86)), box((0, .022, .004), (.066, .024, .009), None, .004, stuff=CLOTH, slot=1, col=A(.74, .74, .74)), lathe([(0, .003), (.0045, .002), (.0055, 0)], 7, stuff=METAL, col=BRASS).map(rot((1, 0, 0), PI / 2), (0, .016, .009))]).map(X_, o), h.TR, eps=.03)
    tui_deo(h, b, n(1.15), 'coc', [lathe([(0, -.075), (.027, -.075), (.030, -.010), (.033, -.004), (.028, -.006), (.025, -.066), (0, -.066)], 13, stuff=METAL, col=hexc('b0ada4')), tube([[.030, -.018, 0], [.052, -.030, 0], [.050, -.055, 0], [.030, -.062, 0]], .0032, 5, n=9, stuff=METAL, col=IRON), tube([[0, .02, 0], [.028, -.012, 0]], .0022, 4, stuff=CLOTH, col=hexc('a58a58'))], (0, -.07, 0)); tui_deo(h, b, n(-1.55), 'khoa', vong_khoa(5), (0, -.1, 0)); h.pouch(b[1][n(1.75)], b[2][n(1.75)], (.080, .085, .05), '7a5533')
    for y, r_, th in ((1.456, .076, 1.), (1.440, .090, .85)): a = circ(28); P = np.stack([np.sin(a) * r_, up(y) / k - .012 * np.cos(a), -.014 + np.cos(a) * r_ * .90], 1) * k; M.add(tube(P, np.stack([.011 * th * (1 + .16 * np.sin(5 * a)), .019 * th * (1 + .12 * np.sin(4 * a + 1))], 1), 8, ref=ringout(28), closed=True, stuff=CLOTH, slot=4, shape=lambda b: 1 + .10 * np.sin(5 * b)), ['chest', 'neck'], eps=.03)
    # miếng lót vai và đòn gánh chạy trước sau
    xg = -.150 * k; yg = up(CAO); yaw = -.16; D = A(np.sin(yaw), 0, np.cos(yaw)); x = np.linspace(-1, 1, 23); P = A(xg, yg, -.010) + D * (x * (DAI + .05) * k)[:, None] + A(0, 1, 0) * (-.030 * np.abs(x) ** 2.2)[:, None]; w = tube(P, np.stack([.012 + .006 * (1 - x * x), .021 + .012 * (1 - x * x)], 1), 8, ref=(0, 1, 0), shape=SQ, stuff=WOOD, col=hexc('a9874f')); smear(w, '6f522c', .55, 14.); M.add(w, 'chest', soft=0)
    M.add(tube([A(xg, yg - .018, -.010) + D * z for z in np.linspace(-.075, .075, 6)], [[.018, .046]] * 6, 10, ref=(0, 1, 0), stuff=CLOTH, slot=4, shape=lambda b: 1 + .05 * np.sin(6 * b)), 'chest', soft=0); ends = []
    for i, s in enumerate((1, -1)): at = A(xg, yg - .040, -.010) + D * s * DAI * k; M.add(tube(np.stack([A(xg, yg - .028, -.010) + D * s * DAI * k + np.cross(D, (0, 1, 0)) * np.cos(u) * .027 + A(0, 1, 0) * np.sin(u) * .020 for u in circ(10)]), .0055, 5, closed=True, stuff=CLOTH, col=hexc('a58a58')), 'chest', soft=0); nm = dangle(h, 'sot%d' % i, 'chest', at, (0, -.5, 0), 1.4, .42, .9); put(h, sot(i), nm, rot((0, 1, 0), .4 + 1.3 * i), at); ends.append(at)
    # món hàng anh lấy ra khoe: con lật đật gỗ
    h.sk.add('hang', 'root', ends[0] + A(.02, SOT + .24, -.02)); pad(h); put(h, [lathe([(0, -.045), (.026, -.042), (.034, -.022), (.028, .002), (.017, .012), (.021, .026), (.017, .042), (0, .050)], 14, stuff=WOOD, col=hexc('c0503a')), lathe([(.0215, .018), (.0225, .026), (.0195, .036)], 14, stuff=WOOD, col=hexc('f0dcb8')), lathe([(.0345, -.026), (.0350, -.020), (.0335, -.014)], 14, stuff=METAL, col=GOLD)], 'hang', None, h.sk.at('hang'))

    m, C = san(h, .06, dict(feet=((.03, .03), (.03, -.03)), hipr=-.02, shift=-.010, tilt=.05), dict(cuoi=.55, nheo=.15, lam=.10, may=.8))

    def don(p, S='R', z=.30, e=(-.6, -.6, -.4)): G, o = p.glob('chest'); q = o + G @ (A(xg, yg - .004 - .012 * (z / DAI) ** 2, -.010) + D * z * k - J['chest']); m.grip(p, S, q / k, G @ D, G @ A(0, 1, 0), elbow=e, own=False)

    def nho_(i=0): return ends[i] + A(.02, SOT + .24, -.02)
    def cho(p): G, o = p.glob('chest'); return o + G @ (ends[0] - J['chest']) + A(.03, SOT + .225, -.03)      # chỗ nằm trong sọt trước
    def hang(p, q, R=None): p.t['hang'] = q - h.sk.off('hang'); p.R['hang'] = np.eye(3) if R is None else R

    def arms(p, t, mode):
        don(p); b = p.glob('armL')[1] / k; hang(p, cho(p))
        if mode == 'walk': m.swing(p, t, 0, .9, 'L')
        elif mode == 'talk': w = wave(t, 2, .1) * .5 + .5; m.hand(p, 'L', (.27 + .05 * wave(t, 1), 1.05 + .16 * w, .30 + .03 * wave(t, 3)), (.8, -.8, -.5), along=(.35, .3 + .3 * wave(t, 2, .2), .8), palm=(-.35, .85, .1), curl=.28)
        else: m.hand(p, 'L', (.215, 1.000 + .003 * wave(t), .100), (1., -.1, -.6), along=(-.72, -.35, .45), palm=(-.35, .1, -.9), curl=.55)
    common(m, C, arms, None, dict(stride=.50, lift=.07, sway=.026, bob=.024, lean=.03), wspeed=1.10, secs=4.2)

    def rao(t):
        """Rao hàng: thò tay trái vào sọt trước lấy con lật đật, giơ lên lắc lắc chào mời hai bên, rồi thả lại vào sọt."""
        dn = pulse(t, .04, .16, .20, .30) + pulse(t, .74, .84, .87, .96); hi = pulse(t, .20, .34, .66, .80); p = m.pose(); tr = wave(t, 1, -.25) * hi; m.trunk(p, .20 * dn - .03 * hi, -.20 * dn + .12 * tr, -.04 * dn, (-.010, -.014 - .05 * dn, 0), .08 * dn, 0, 0, (.20 * dn - .08 * hi, -.22 * dn + .30 * tr, .06 * hi)); m.leg(p, 'L', .04, .08, yaw=.22); m.leg(p, 'R', .05, -.07, yaw=.30); don(p)
        c = cho(p); rest = A(.215, 1.000, .100); lo_ = c / k + A(.060, .085, -.050); up__ = A(.24 + .05 * tr, 1.40 + .02 * wave(t, 8) * hi, .36); T_ = [0, .06, .16, .20, .27, .36, .66, .76, .84, .87, .95, 1]; at = kf(t, T_, [rest, rest + A(0, .05, .12), lo_, lo_, lo_ + A(.08, .16, 0), up__, up__, lo_ + A(.08, .16, 0), lo_, lo_, rest + A(0, .05, .12), rest]) if 0 else None
        K = [(0, rest), (.06, rest + A(.03, .06, .14)), (.16, lo_), (.20, lo_), (.27, lo_ + A(.12, .20, .02)), (.36, up__), (.66, up__), (.76, lo_ + A(.12, .20, .02)), (.84, lo_), (.87, lo_), (.95, rest + A(.03, .06, .14)), (1., rest)]; i = min(max(j for j, e in enumerate(K) if e[0] <= t), len(K) - 2); f = smooth(K[i][0], K[i + 1][0], t); at = K[i][1] * (1 - f) + K[i + 1][1] * f
        al = unit(mix(mix(A(-.72, -.35, .45), A(-.35, -.80, .45), min(dn, 1.)), A(-.10, .92, .35), hi)); pa = unit(mix(mix(A(-.35, .1, -.9), A(-.75, .25, -.55), min(dn, 1.)), A(-.55, -.15, .80), hi)); m.hand(p, 'L', at, (.9, -.6, -.4), along=al, palm=pa, curl=.55 + .30 * (.16 < t < .87)); H0, w_ = p.glob('handL'); g_ = w_ + H0 @ (h.d2 * .088 * k - A(.766, .643, 0) * .044 * k); e = pulse(t, .17, .195, .855, .885); hang(p, mix(c, g_, e), H0 @ eul(0, 0, 0) @ Rmid if e > .5 else None); return m.skirts(p)
    Rmid = np.eye(3); z = m.pose(); m.hand(z, 'L', (.24, 1.40, .36), (.9, -.6, -.4), along=unit(A(-.10, .92, .35)), palm=unit(A(-.55, -.15, .80)), curl=.85); Rmid = z.glob('handL')[0].T; C.bake('work', rao, 8.0); xong(h, 'chu_tap_hoa', C, ('5f6b45', 'd9cba8', W, 'b5552e', W, '6b3f22'))
