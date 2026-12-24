"""Bà chủ tiệm vũ khí (Hàn Nesse, Isolt, Signe, Brenna Một Tai, Hedda Sứt Tai, Cerys Im Tiếng): cụt tai phải, tạp dề da, kiếm gác vai phải, đá mài trong tay trái."""
from chu import *


def kiem():
    """Thanh kiếm thẳng: chỗ nắm ở 0, lưỡi vươn lên +y."""
    t = np.linspace(0, 1, 12); w = np.interp(t, [0, .85, 1], [.0245, .0165, .0012]); P = np.stack([0 * t, .085 + .80 * t, 0 * t], 1); b = tube(P, np.stack([w, .0042 * (1 - .5 * t)], 1), 4, ref=(1, 0, 0), stuff=METAL, col=STEEL * 1.02, edge=.6)
    q = [b, tube(np.stack([0 * t[:9], .09 + .52 * t[:9], 0 * t[:9]], 1), [.0052, .0050], 6, ref=(1, 0, 0), stuff=METAL, col=STEEL * .62)]
    g = np.linspace(-1, 1, 9); q.append(tube(np.stack([g * .098, .078 + .016 * np.abs(g) ** 2.4, 0 * g], 1), np.stack([.0075 + .003 * np.abs(g) ** 3, .0095 + .001 * np.abs(g)], 1), 6, stuff=METAL, col=BRASS)); q.append(box((0, .080, 0), (.034, .026, .022), None, .005, stuff=METAL, col=BRASS * .9))
    q.append(lathe([(.0125, -.088), (.0145, -.050), (.0155, -.010), (.0140, .035), (.0125, .070)], 10, stuff=LEATHER, col=hexc('3a241a'))); a = np.linspace(0, 9 * TAU, 82); q.append(tube(np.stack([np.sin(a) * .0152, np.linspace(-.080, .066, 82), np.cos(a) * .0152], 1), .0014, 3, cap=False, stuff=METAL, col=BRASS * .8))
    q.append(lathe([(0, -.128), (.012, -.127), (.0205, -.112), (.0205, -.102), (.012, -.090), (0, -.088)], 12, stuff=METAL, col=BRASS)); return join(q)


DA = 'c98f6c'


def mat_ba(h, theo=True, luoi=21000, mat='chu_vu_khi', SK=DA, **net):
    """Gương mặt chung của sáu bà chủ tiệm vũ khí, cụt tai phải; theo: có sẹo."""
    sink(h, .026); was = H.sculpt; H.sculpt = cat_tai(-1)
    try: dau(h, {**dict(jaw=.98, chin=.96, brow=.78, nose=1.02, nosew=.96, bridge=.35, cheek=1.12, fem=1., age=.20, eye=1.10, open=.90, slant=.05, iris='5a6b60', browthick=1.15, browtilt=.003, lips='9c564c', lipc=.8, smile=.55, mouthw=1.10, ruddy=1.1, dirt=.10, luoi=luoi), **net}, SK, hollow=.3, mat=mat)
    finally: H.sculpt = was
    if not theo: return
    seo(h, [(-.077, .096, .004), (-.072, .088, .026), (-.064, .080, .048), (-.054, .070, .066)], .0020, 'b9705c'); seo(h, [(-.080, .076, -.006), (-.078, .060, .004), (-.072, .044, .016)], .0016, 'b9705c')


def dong_tac(h, name, pal, khuyu=(-.7, -.6, -.6), hong=((.215, .985, .115), (1., -.1, -.7)), gac=-.225):
    """Kiếm gác vai, đá mài trong tay trái, bốn động tác chung."""
    k = h.k
    h.held(kiem()); h.held(join([box((0, 0, 0), (.026, .125, .038), None, .006, stuff=STONE, col=hexc('8d948f')), box((0, 0, 0), (.0275, .034, .0395), None, .005, stuff=LEATHER, col=hexc('4a2f1e'))]), 'L')

    m, C = san(h, .02, dict(hipr=.035, shift=.016, tilt=.02, feet=((.02, .03), (.03, -.03))), dict(cuoi=.22, nheo=.22, cau=.10, may=.5))
    VAI = A(gac, 1.050, .240), A(0, .88, -.42)      # kiếm gác vai

    def vai(p, t, dz=0.): m.grip(p, 'R', VAI[0] + A(0, .004 * wave(t), dz), VAI[1], (-.3, .4, .8), elbow=khuyu)

    def arms(p, t, mode):
        vai(p, t, .012 * wave(t) if mode == 'walk' else 0.); b = p.glob('armL')[1] / k
        if mode == 'walk': a = -np.cos(TAU * t); m.grip(p, 'L', b + A(.10, -.50, .07 + .20 * a), (.15, .25, 1), elbow=(.6, -.2, -1))
        elif mode == 'talk': w = wave(t, 2, .1) * .5 + .5; m.grip(p, 'L', (.25 + .04 * wave(t, 1), 1.06 + .12 * w, .30 + .03 * wave(t, 3)), (.25, .75 + .3 * wave(t, 2, .2), .55), elbow=(.8, -.7, -.5))
        else: m.grip(p, 'L', A(*hong[0]) + A(0, .003 * wave(t), 0), (-.55, .20, .80), elbow=hong[1])      # tay chống hông, nắm viên đá
    common(m, C, arms, None, dict(stride=.60, lift=.075, sway=.030, width=-.004), wspeed=1.20, secs=4.6)

    def mai(t):
        """Mài kiếm: lưỡi nằm chếch trước bụng, viên đá đi từ chuôi ra mũi bốn lượt, rồi nâng kiếm ngang mắt ngắm sống lưỡi."""
        x = np.clip(t / .66, 0, 1) * 4; u = x % 1.; on = 1 - smooth(.64, .70, t) + smooth(.95, 1., t); soi = pulse(t, .66, .76, .90, .99); go = (smooth(0, .62, u) if u < .62 else 1 - smooth(.62, 1., u)) if t < .66 else 0.; off = pulse(u, .60, .70, .88, 1.) if t < .66 else 0.
        p = m.pose(); m.trunk(p, .12 - .10 * soi + .012 * wave(t, 8) * on, .06 * go - .05 * soi, 0, (0, -.018, -.01), .03, 0, 0, (.24 - .22 * soi, .10 * go - .12 * soi, -.10 * soi)); m.leg(p, 'L', .05, .07, yaw=.25); m.leg(p, 'R', .05, -.07, yaw=.35)
        a = mix(A(-.215, .985, .300), A(-.10, 1.36, .20), soi); d = unit(mix(A(.86, .42, .12), A(.12, .10, 1.), soi)); f = unit(mix(A(-.42, .85, -.1), A(0, 1., 0), soi)); m.grip(p, 'R', a, d, f, elbow=(-.8, -.4, -.6)); G, o = p.glob('itemR'); dd = G @ A(0, 0, 1); nn = G @ A(0, -1, 0); q = o / k + dd * (.34 + .32 * go) + nn * (.026 + .050 * off)
        m.grip(p, 'L', mix(A(.235, 1.02, .20), q, on), unit(mix(A(.3, .3, .8), dd - nn * .12, on)), mix(A(0, 0, 1), -nn, on), elbow=(.8, -.9, -.2)); return m.skirts(p)
    C.bake('work', mai, 9.0); xong(h, name, C, pal)


def chu_vu_khi():
    h = Human(1.72, fem=1., headk=1.11, wide=1.10, limb=1.08, bust=.58, belly=.04, seed=911); k = h.k; J = h.J; up = h.up; M = h.M; SK = DA
    mat_ba(h)
    B = A(.036, .094, -.112); chai(h, B, H.fringe(.180, .128, .040), seed=7, strands=0); bim(h, [J['head'] + B * h.hk, J['head'] + A(.098, -.030, -.040) * h.hk, A(.122, up(1.455), .060), A(.112, up(1.34), .162), A(.106, up(1.20), .176)], r=.0175)
    # quần, ủng, áo xắn tay, áo chẽn
    h.trousers(col='4a4038', low=.24, loose=.006, tris=5200); h.boots(.40, '4a3222', straps=2, buckle=IRON, grow=.012, cuffcol='6a4a30'); s_ = ao(h, amp=1.1, cao=1.440); vs, v_ = ghi_le(h, [s_], .024, low=.93, neck=(.080, 1.470, .105), arm=(.205, 1.372, .060, .112), amp=.4, tris=5600, stuff=LEATHER)
    h.skirt(up(1.00), up(.70), .060, 7, .012, W, grow=.036, a0=.90, a1=TAU - .90, rows=8, cols=44, slot=1, stuff=LEATHER, trim='a8a098', trimw=.10); tay(h, SK, .14, 2, .0515, rr=(.0392, .0282))
    bb, G = tap_de(h, vs, top=1.335, low=.44, half=(.088, .150), under=[v_, s_], grow=.013, col=W, flare=.075, a=.98); w = lambda x, y: (x * k, up(y), .30)
    dinh(h, bb, [w(x, 1.318) for x in np.linspace(-.075, .075, 6)] + [w(g * (.088 + .062 * smooth(1.255, 1.12, y)) - g * .010, y) for g in (1, -1) for y in (1.275, 1.225, 1.175, 1.125)])
    # túi rộng trên tạp dề, đường chỉ
    b = h.band(vs.core, up(1.025), .040, .007, '2f1f16', ['hips', 'spine'], lift=.024); h.buckle(b[1][0], b[2][0], .025, BRASS, 'hips')
    n = lambda a: int(round(a / TAU * 40)) % 40
    tui_deo(h, b, n(1.25), 'dao', [tube([[0, .02, 0], [0, -.02, 0]], [[.013, .010]] * 2, 8, stuff=LEATHER, col=hexc('5a3522')), tube([[0, .095, 0], [0, .02, 0]], [[.0105, .0085], [.0095, .0075]], 8, n=4, stuff=WOOD, col=hexc('6b4a2e')), box((0, .024, 0), (.050, .010, .016), None, .003, stuff=METAL, col=BRASS), tube([[0, -.01, 0], [0, -.12, 0], [0, -.185, 0]], [[.0175, .008], [.0145, .007], [.003, .003]], 8, n=7, stuff=LEATHER, col=hexc('3f2618')), lathe([(0, -.195), (.006, -.190), (.007, -.178), (0, -.172)], 8, stuff=METAL, col=BRASS)], (0, -.19, 0))
    g_ = Clay((-.06, -.15, -.03), (.06, .04, .03), .004); g_.block((0, -.045, 0), (.030, .042, .008), .008, 0); [g_.cone((x, -.075, 0), (x * 1.25, -.075 - l, .003), .0088, .0072, .004) for x, l in ((-.022, .038), (-.007, .048), (.008, .045), (.022, .034))]; g_.cone((.030, -.035, 0), (.044, -.075, .004), .0095, .0075, .006); tui_deo(h, b, n(-1.35), 'gang', [g_.part(900, stuff=LEATHER, col=hexc('7a5636')), g_.part(700, stuff=LEATHER, col=hexc('6b4a2e')).map(rot((0, 0, 1), .16), (-.006, .004, .017))], (0, -.12, 0))
    h.pouch(b[1][n(2.2)], b[2][n(2.2)], (.075, .085, .045), '5a3b26')
    # khăn cổ, băng da cổ tay
    for y, r_, th in ((1.452, .078, 1.), (1.436, .092, .85)): a = circ(30); P = np.stack([np.sin(a) * r_, up(y) / k - .010 * np.cos(a) + .004 * np.sin(3 * a), -.014 + np.cos(a) * r_ * .90], 1) * k; M.add(tube(P, np.stack([.012 * th * (1 + .15 * np.sin(5 * a)), .021 * th * (1 + .12 * np.sin(4 * a + 1))], 1), 9, ref=ringout(30), closed=True, stuff=CLOTH, slot=4, shape=lambda b: 1 + .10 * np.sin(5 * b)), ['chest', 'neck'], eps=.03)
    cuffroll(h, .84, .0345, '4a2f1e', .0045, .055, bump=.02); cuffroll(h, .76, .0375, '6f4b2e', .0050, .008, bump=0.); cuffroll(h, .93, .0325, '6f4b2e', .0050, .008, bump=0.)
    dong_tac(h, 'chu_vu_khi', ('6b4a35', 'd8ccb4', '7a4e30', '8c2f2a', W, '4a2a1c'))
