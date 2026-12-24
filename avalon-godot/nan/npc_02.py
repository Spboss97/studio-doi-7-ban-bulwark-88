"""Chương 2, Rừng Hươu Trắng: Perrin, chàng nuôi ong rừng. Cao lêu nghêu, trùm áo vải, mặt nạ đan hất lên trán như vầng trăng, sau lưng là cái tổ ong rơm còn cả đàn."""
from npc import *

HONEY, STRAW, LINEN = 'f0a12a', 'c79c4c', 'd8c79c'


def skep(R=.215, H_=.40):
    """Tổ ong bằng rơm bện: cái chuông tròn, cửa tổ, mật chảy, dây buộc."""
    n = 12; t = np.linspace(0, 1, n + 1); q = [coil(np.stack([R * np.sqrt(np.clip(1 - (t * .985) ** 3.0, 0, 1)) * (1 - .10 * np.exp(-(t / .10) ** 2)) + .004, H_ * t], 1), 22, .0205, STRAW, '6f4d22', 5, flat=1.05, stitch=5)]
    q.append(lathe([(0, -.012), (R * .92, -.012), (R * .97, 0), (R * .9, .012), (0, .012)], 20, stuff=WOOD, col=hexc('7a5a33'))); q.append(lathe([(0, .055), (.018, .050), (.026, .034), (.016, .010), (.030, 0)], 10, stuff=WOOD, col=hexc(STRAW) * .8).map(None, (0, H_ - .004, 0)))
    c = Clay((-.07, 0, -.06), (.07, .14, .06), .005); c.ball((0, .055, 0), (.040, .034, .022), 0); q.append(c.part(420, stuff=CLOTH, col=hexc('1c120a')).map(None, (0, .02, -R * 1.02)))
    g = np.random.default_rng(3)
    for x, L in ((-.030, .055), (-.006, .10), (.022, .038), (.040, .07)): q.append(tube([[x, .060, -R - .022], [x * 1.05, .060 - L * .5, -R - .030], [x * 1.05, .060 - L, -R - .027]], [.0050, .0060, .0085], 6, n=5, stuff=STONE, col=hexc(HONEY), glow=.16))
    return join(q)


def bee(s=1.):
    q = [lathe([(0, -.017), (.006, -.012), (.0085, -.003), (.007, .006), (.0045, .008), (.0065, .012), (.005, .018), (0, .020)], 7, stuff=HAIR, col=hexc('e3a02c'))]; b = q[0]; st = (np.sin(b.v[:, 1] * 620) > .1) & (b.v[:, 1] < .008); b.col[st] = hexc('2a1a0d'); b.map(rot((1, 0, 0), PI / 2)); b.glow[~st] = .10
    for g in (1, -1): q.append(sheet(np.array([[[0, .005, .004], [0, .005, -.001]], [[g * .012, .011, .006], [g * .011, .010, -.007]], [[g * .021, .013, .002], [g * .017, .012, -.008]]]), .0004, (0, 1, 0), stuff=FEATHER, col=(.95, .93, .85), hem=False))
    return join(q).map(None, (0, 0, 0), s)


def smoker():
    """Nồi đất xông khói, treo ba sợi dây ở vòng 0: lá mục âm ỉ, lửa hắt qua các lỗ."""
    cl = hexc('9b5a38'); q = [lathe([(0, -.300), (.040, -.300), (.070, -.270), (.080, -.235), (.074, -.200), (.058, -.182), (.064, -.174), (.056, -.170), (.050, -.182), (0, -.20)], 18, stuff=STONE, col=cl), lathe([(.0585, -.180), (.062, -.172), (.050, -.146), (.026, -.128), (.018, -.112), (.012, -.112), (.012, -.128), (0, -.125)], 16, stuff=STONE, col=cl * .85), tube(ringpts(12, .020, None, -.0) @ np.array([[1., 0, 0], [0, 0, 1], [0, 1, 0]]) + A(0, -.020, 0), .0032, 5, closed=True, stuff=METAL, col=IRON)]
    for i in range(3): a = i / 3 * TAU + .5; q.append(tube([[np.sin(a) * .005, -.038, np.cos(a) * .005], [np.sin(a) * .063, -.172, np.cos(a) * .063]], .0024, 4, stuff=METAL, col=IRON))
    for j, (y, r, m) in enumerate(((-.235, .0795, 7), (-.262, .0745, 6), (-.156, .055, 5))):
        for i in range(m): a = (i + .5 * (j % 2)) / m * TAU; q.append(lathe([(0, .0025), (.0085, .0005), (.0095, -.004)], 7, stuff=GLOW, col=hexc('ff8a2c'), glow=.5).map(frame((np.sin(a), -.1, np.cos(a))) @ rot((1, 0, 0), PI / 2), (np.sin(a) * r, y, np.cos(a) * r)))
    return join(q)


def goosewing():
    """Cánh ngỗng phẩy ong: nắm ở 0, lông xoè lên trên."""
    q = [tube([[0, -.07, 0], [0, .03, 0], [0, .09, .012], [.0, .15, .055]], [.010, .012, .012, .006], 8, n=8, stuff=FEATHER, col=hexc('e9e2d0')), tube([[0, -.075, 0], [0, .015, 0]], .0125, 8, stuff=LEATHER, col=hexc('6d4526'))]
    for i in range(11):
        t = i / 10; o = A(0, .02 + .125 * t, .004 + .045 * t); an = .20 + 1.25 * (1 - t) ** 1.0 - .55 * t; d = A(0, np.cos(an), -np.sin(an)); L = .15 + .19 * np.sin(PI * (.25 + .55 * t)); s = unit(np.cross(d, (1, 0, 0))); m = 6; u = np.linspace(0, 1, m); w = .021 * np.sin(PI * np.clip(u * .86 + .12, 0, 1)) ** .6; c = o + d * (u * L)[:, None] - s * (.05 * L * u ** 2)[:, None] * 1.5
        G = np.stack([c - s * w[:, None], c + A(.0025, 0, 0), c + s * w[:, None]], 1) + A(.0016 * (i % 3) - .0016, 0, 0); f = sheet(G, .0012, (1, 0, 0), stuff=FEATHER, col=hexc('f0eadb'), hem=False); k = np.concatenate([np.repeat(u, 3)] * 2); f.uv = np.stack([k * L, np.tile([0, .5, 1], m * 2)], 1); f.col = mix(f.col, hexc('8c8578'), (smooth(.62, .95, k) * .8)[:, None]); q.append(f)
    return join(q)


def jar(col, r=.028, tall=.075):
    return join([lathe([(0, -tall), (r * .92, -tall), (r, -tall + .008), (r, -.022), (r * .72, -.008), (r * .72, .004), (0, .004)], 12, stuff=STONE, col=hexc(col), glow=.10), lathe([(r * .84, -.004), (r * .90, .012), (r * .4, .018), (0, .018)], 10, stuff=CLOTH, col=hexc('e8dcbb')), tube(ringpts(10, r * .76, None, -.004), .003, 4, closed=True, stuff=CLOTH, col=hexc('8a5a2c'))])


def npc_02():
    h = Human(1.86, headk=1.12, wide=.93, limb=.90, leg=1.035, seed=211); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'dba27a'
    face(h, dict(jaw=.92, chin=.96, brow=.70, nose=1.10, nosew=1.06, nosel=1.05, cheek=1.08, young=.45, eye=1.22, open=.96, iris='7a5a24', haircol='b98336', browcol='a06d2c', browthick=1.1, browup=.004, lips='b0584a', lipc=.95, smile=2.0, mouthw=1.30, ear=1.42, freckles=1., ruddy=1.6, long=1.03), SK, grin=1.)
    people.messy(h, 'a8742c', 'e0b45c', n=74, seed=6, length=.064, wide=.0108, sweep=.35, high=.176, back=.02, wild=.18, lift=.20)
    # quần rêu tới gối, xà cạp quấn xoắn quanh ống chân, giày mềm
    h.trousers(col='5d6238', low=.42, tris=3000, loose=.008); h.boots(.17, '6a4a2c', straps=0, grow=.012); z = k * h.limb; F, N = J['foot'], J['shin']
    a = np.linspace(0, 7.2 * TAU, 105); y = (.162 + .288 * a / a[-1]) * k; u = (y - F[1]) / (N[1] - F[1]); q = F + (N - F) * u[:, None] + A(0, 0, -.012 * k) * np.sin(PI * np.clip(u, 0, 1))[:, None]; r = z * np.interp(y / k, [.17, .32, .45], [.056, .067, .063]) + .016; d = np.stack([np.sin(a), a * 0, np.cos(a)], 1); w = tube(q + d * r[:, None], np.stack([np.full(105, .0050), np.full(105, .0245 * k)], 1), 6, ref=d + A(0, .20, 0), shape=SQ, stuff=CLOTH, col=hexc('b39c69')); w.col[:] *= (.86 + .22 * noise(w.v * [30, 9, 30]))[:, None]; M.add(w, 'shinL', mirror=True)
    # áo thụng vải thô, thắt lưng vải vàng mật
    sh = h.shirt(.017, .90, .034, .972, col=LINEN, amp=1.35, tris=9000, open_neck=1.462); smear(last(h)[0], 'b08a4a', .45, 9.); core = sh.core
    cuffroll(h, .80, .050, 'b06a2a', .006, .010, bump=.05)
    h.skirt(up(1.00), up(.52), .105, 9, .017, LINEN, grow=.034, rows=16, cols=64, trim='b3702a', trimw=.07, thick=.005); smear(last(h)[0], 'a98444', .5, 8.)
    b, p, n = h.band(sh, up(1.005), .040, .010, 'c9862a', ['hips', 'spine'], lift=.012, stuff=CLOTH); sa = np.stack([curve([p[36] + n[36] * .012 + A(x, 0, 0), p[36] + n[36] * .036 + A(x * 1.2, -.14, .016), p[36] + n[36] * .062 + A(x * 1.5, -.34, .034)], 7) for x in np.linspace(-.022, .022, 4)], 1); M.add(sheet(sa, .005, (-.3, 0, 1), stuff=CLOTH, col=hexc('c9862a')), ['hips', 'sk5a'], eps=.03); c = Clay(p[36] - .06, p[36] + .06, .005); c.ball(p[36] + n[36] * .014, (.026, .024, .020), 0); M.add(c.part(300, stuff=CLOTH, col=hexc('b87722')), 'hips')
    # mũ trùm thả sau gáy; cuộn thừng leo cây đeo chéo ngực
    hood(h, '66703f', up_=False)
    for j in range(4):
        e = (j - 1.5) * .0185; o = A(.79, -.61, 0) * e; P = core.onto(curve([A(x, up(y_), z_) + o for x, y_, z_ in ((.098, 1.440, .0), (.080, 1.36, .10), (.0, 1.235, .13), (-.09, 1.125, .11), (-.155, 1.065, .01), (-.10, 1.115, -.11), (.0, 1.235, -.14), (.075, 1.36, -.12), (.098, 1.440, .0))], 35)[:-1], .030 + .004 * (j % 2))
        for _ in range(6): P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
        M.add(tube(P, .0098, 5, closed=True, stuff=CLOTH, col=hexc('b08d55') * (.88 + .08 * (j % 3)), shape=lambda b, j=j: 1 + .12 * np.sin(2 * b + j)), h.TR, eps=.03)
    # mặt nạ đan hất lên trán
    n_ = 7; t = np.linspace(0, 1, n_ + 1); D = [coil(np.stack([.140 - .103 * t, .022 * t ** 1.5], 1), 20, .0088, 'd2ab5e', '7a5426', 5, stitch=4), tube(ringpts(26, .146), .0085, 6, closed=True, stuff=WOOD, col=hexc('8d6432'))]
    for i in range(5): x = (i - 2) * .0135; L = np.sqrt(max(.036 ** 2 - x * x, 0)); D += [tube([[x, .021, -L], [x, .021, L]], .0016, 3, cap=False, stuff=METAL, col=IRON * .5), tube([[-L, .023, x], [L, .023, x]], .0016, 3, cap=False, stuff=METAL, col=IRON * .5)]
    h.onhead(join(D).map(rot((1, 0, 0), .50), (0, .276, -.050)))
    for g_ in (1, -1): h.onhead(tube(curve([[g_ * .142, .274, -.048], [g_ * .124, .225, -.050], [g_ * .098, .145, -.066]], 6), np.tile([.0035, .010], (6, 1)), 5, ref=(1, 0, 0), stuff=LEATHER, col=hexc('6d4526')))
    h.hands(skin=SK, tris=2700)
    # tổ ong sau lưng, giá gỗ, dây vai
    B = A(0, up(1.10), -.330 * k); put(h, skep(), 'chest', None, B); fr = []
    for x in (-.15, .15): fr.append(tube([[x, -.10, .145], [x, .16, .150], [x * .9, .43, .115]], .0115, 6, n=6, stuff=WOOD, col=hexc('8a6238')))
    fr += [tube([[-.17, y, .15], [.17, y, .15]], .010, 6, stuff=WOOD, col=hexc('8a6238')) for y in (-.04, .25)] + [box((x, -.028, 0), (.050, .018, .34), None, .004, stuff=WOOD, col=hexc('7a5530')) for x in (-.10, 0, .10)]
    for w_, y in ((.236, .10), (.205, .27)): fr.append(tube(ringpts(24, w_, None, y), .0065, 5, closed=True, stuff=CLOTH, col=hexc('8d6f3f')))
    put(h, fr, 'chest', None, B)
    for g_ in (1, -1): h.strap(core, [(g_ * .10, up(1.36), -.13), (g_ * .108, up(1.445), .0), (g_ * .108, up(1.36), .11), (g_ * .125, up(1.20), .12), (g_ * .145, up(1.08), .02), (g_ * .11, up(1.05), -.12)], .020, '6d4526', h.TR, lift=.010, n=24)
    # hũ mật ở thắt lưng: màu hổ phách của suối
    for j, (i, c) in enumerate(((5, 'f2a52c'), (31, 'd97a18'), (28, 'f6bd4a'))): q = p[i] + n[i] * .040 + A(0, -.030, 0); nm = dangle(h, 'jar%d' % j, 'hips', q + A(0, .02, 0), (0, -.08, 0), 1.0, .35, .6); put(h, jar(c), nm, None, q, 1.12)
    # đàn ong bay quanh tổ
    h.sk.add('orbit', 'chest', A(0, up(1.30), -.12)); g = np.random.default_rng(8); bs = []
    for i in range(11): a = i * 2.4 + g.uniform(-.4, .4); r = g.uniform(.46, .66); bs.append(bee(g.uniform(.9, 1.15)).map(rot((0, 1, 0), a + PI / 2) @ rot((0, 0, 1), g.uniform(-.3, .3)), (np.sin(a) * r, g.uniform(-.10, .62), np.cos(a) * r)))
    put(h, bs, 'orbit', None, h.sk.at('orbit'))
    # nồi khói ở tay trái, cánh ngỗng ở tay phải
    at = h.sk.at('itemL'); h.sk.add('smoke', 'itemL', at); put(h, smoker(), 'smoke', None, at + A(0, .012, 0), 1.10); h.held(goosewing()); h.sk.meta['lights'] = [dict(bone='smoke', off=[0, -.22, 0], col='ff9a44', range=2.4, power=.45)]

    m = Mover(h, .05, dict(hipr=.04, shift=.02, tilt=.04, feet=((.0, .04), (.02, -.03)))); C = hop(h, dict(cuoi=.35))

    def pot(p, at_, swing=0., side=0.):
        m.grip(p, 'L', at_, (0, .05, 1), (0, 1, 0), elbow=(.7, -.8, -.6)); p.face('smoke', eul(swing, 0, side))

    def arms(p, t, mode):
        b = .004 * wave(t, 2 if mode == 'walk' else 1); b_ = p.glob('armL')[1] / k; q = -np.cos(TAU * t)
        if mode == 'walk': pot(p, b_ + A(.13, -.43 + b, .13 + .10 * q), .22 * np.cos(TAU * t - .9), .06); bR = p.glob('armR')[1] / k; m.grip(p, 'R', bR + A(-.11, -.45, .07 - .17 * q), (.10, -.10, .95), elbow=(-.35, -.6, -1))
        else:
            pot(p, (.300, 1.00 + b, .205), .07 * wave(t, 1), .06 * wave(t, 1, .2))
            if mode == 'talk': w = wave(t, 1) * .5 + .5; m.grip(p, 'R', (-.28 - .05 * wave(t, 2), 1.10 + .12 * w, .27 + .02 * wave(t, 3)), (-.35 + .2 * wave(t, 2), .85, .45), (0, 0, 1), elbow=(-.7, -.8, -.5))
            else: m.grip(p, 'R', (-.225, 1.085 + b, .215), (.30, .90, .20 + .02 * wave(t)), (-.6, 0, 1), elbow=(-.8, -.8, -.5))
    common(m, C, arms, None, dict(stride=.66, lift=.10, bob=.030, sway=.026), wspeed=1.30, secs=4.6)

    def work(t):
        """Đưa nồi khói qua trái, qua phải, phẩy cánh ngỗng cho khói lên tổ; rồi ngả đầu ra sau nghe ong và cười."""
        fan = pulse(t, .02, .10, .56, .64); s_ = np.sin(TAU * t * 2 / .64) * fan if t < .64 else 0.; f = np.sin(TAU * t * 9 / .64) * fan if t < .64 else 0.; hear = pulse(t, .62, .74, .90, .99)
        p = m.pose(); m.trunk(p, .10 * fan - .10 * hear, .24 * s_ + .12 * hear, -.07 * hear, (.030 * s_ - .02 * hear, -.018 - .006 * abs(f), .0), .03 * fan, .09 * s_, .03 * s_, (.10 * fan - .16 * hear, .16 * s_ + .46 * hear, .24 * hear)); m.leg(p, 'L', .04, .07, yaw=.25); m.leg(p, 'R', .04, -.06, .0, .12 * max(s_, 0), yaw=.35)
        lo = A(.22 + .10 * s_, 1.15 + .05 * abs(s_), .36); re = A(.31, 1.02, .19); pot(p, mix(re, lo, fan), .08 * f + .05 * wave(t, 2), -.34 * np.cos(TAU * t * 2 / .64 - .5) * fan)
        a_ = A(-.20 + .05 * s_, 1.16 + .020 * f, .36 - .03 * f); c_ = A(-.26, 1.30, .20); r_ = A(-.225, 1.085, .215); gR = mix(r_, a_, fan) + (c_ - r_) * hear; sf = unit(mix(A(.30, .90, .20) + A(-.5, .1, -.1) * hear, A(.22, .85 + .22 * f, .42 - .42 * f), fan)); m.grip(p, 'R', gR, sf, unit(mix(A(-.6, 0, 1), A(-.55, .1, .85), fan)), elbow=(-.8, -.6, -.5)); return m.skirts(p)
    C.bake('work', work, 6.0); finish(h, 'npc_02', C)
