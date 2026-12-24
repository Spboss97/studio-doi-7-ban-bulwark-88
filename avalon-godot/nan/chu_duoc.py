"""Ông thuốc già (Ông Quillon Kính Dày, Cụ Emlyn Hay Quên): gầy, còng, râu dài, kính tròn dày, mũ nỉ, áo dài nhiều túi, chuỗi lọ thuốc và bó thảo dược; giã thuốc trong cối đá."""
from chu import *


def coi():
    """Cối đá: miệng quay lên +y, lòng bàn tay đỡ dưới đáy. Tâm miệng ở 0."""
    q = [lathe([(0, -.098), (.034, -.098), (.037, -.090), (.028, -.080), (.044, -.064), (.058, -.030), (.062, -.004), (.063, .002), (.055, .003), (.050, -.012), (.036, -.040), (0, -.048)], 20, stuff=STONE, col=hexc('a9a59a'))]; r = np.hypot(q[0].v[:, 0], q[0].v[:, 2]); q[0].col *= np.where((q[0].v[:, 1] > -.05) & (q[0].n[:, 1] > -.2) & (r < .054), .55, 1.)[:, None]
    q.append(tube(ringpts(20, .0605, None, -.018), np.tile([.0025, .004], (20, 1)), 5, ref=ringout(20), closed=True, stuff=STONE, col=hexc('7f7c72'))); q.append(lathe([(.044, -.024), (.030, -.020), (0, -.016)], 14, stuff=CLOTH, col=hexc('6f8a44'))); return join(q)


def chay(): return join([lathe([(0, -.095), (.012, -.093), (.0165, -.080), (.0140, -.060), (.0085, -.030), (.0080, .040), (.0110, .060), (.0095, .072), (0, .075)], 12, stuff=STONE, col=hexc('bdb8aa'))])


def bo_la(seed, col='6d8048', hoa='9a7fb0', L=.15):
    """Bó thảo dược khô, buộc dây, treo ngược."""
    g = np.random.default_rng(seed); q = [tube(ringpts(9, .0095, None, -.022), .0032, 4, closed=True, stuff=CLOTH, col=hexc('b59a66'))]
    for i in range(9): a = i * 2.4; d = A(np.sin(a), 0, np.cos(a)); e = A(0, -L * g.uniform(.75, 1.05), 0) + d * .026 * g.uniform(.5, 1.2); q.append(tube([d * .003 + A(0, .012, 0), d * .005 + A(0, -.03, 0), e], .0014, 3, n=5, cap=False, stuff=WOOD, col=hexc(col) * .8)); m = 5; u = np.linspace(.45, 1, m)[:, None]; P = (d * .005 + A(0, -.03, 0)) * (1 - u) + e * u; q.append(locks(P, d * .8 + g.normal(size=(m, 3)) * .6 + A(0, -.3, 0), .026, .0060, .25, 3, 3, (0, -1, 0), .3, seed=seed + i, col=hexc(col if i % 3 else hoa), stuff=FEATHER))
    return join(q)


def chu_duoc():
    h = Human(1.66, headk=1.15, wide=.90, belly=.10, limb=.88, seed=941); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'd6a586'
    sink(h, .026); dau(h, dict(jaw=.92, chin=1.05, brow=1.05, nose=1.42, nosew=1.10, bridge=.55, cheek=1.02, thin=.55, age=.80, eye=1.10, open=.90, ear=1.18, iris='6c7f92', browthick=2.0, browbush=1.4, browup=.003, lips='a0675c', smile=.7, ruddy=1.0, long=1.04), SK, hollow=.55, detail=8000)
    with fine(FINE[0], 6, 3): H.hairdo(h, H.fringe(.176, .100, .016), TOC, CHAN, ((95, .066, .0090, .03, .55), (85, .072, .0082, .10, .55)), 6, wild=.08, hat=(.152, -.12)); beard(h, TOC, CHAN, .135, 150, .0072, mous=False, taper=.62, wild=.035, chains=2); ria(h, .0062, .052, bend=.0)
    # mũ nỉ mềm, vành cuộn
    X = np.eye(3); c = Clay((-.14, .10, -.18), (.14, .31, .14), .0045); P = np.stack(np.meshgrid(*c.ax, indexing='ij'), -1); c.d = np.float32(np.where(P[..., 1] < h.h['clay'].lo[1] + (h.h['clay'].n[1] - 2) * h.h['clay'].res, h.h['clay'].at(P) - .015, .2)); c.ball((.010, .222, -.034), (.090, .048, .094), .03); c.cone((.006, .240, -.044), (.044, .272, -.070), .040, .016, .03)
    y = P[..., 1]; z = P[..., 2]; le = .160 + .16 * z; c.d = np.maximum(c.d, np.float32(le - y)); c.bend(lambda p: .006 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 4 + 1 + p[:, 1] * 40) * smooth(.17, .22, p[:, 1]), .012); h.onhead(c.part(2200, stuff=CLOTH, slot=1))
    a = circ(28); d = ringout(28); q = d * .2 + A(0, .172, -.015); P = c.hit(q, -d, .003); P[:, 1] = .166 + .16 * P[:, 2]; h.onhead(tube(P, np.tile([.0085, .016], (28, 1)), 7, ref=d, closed=True, stuff=CLOTH, slot=4, shape=lambda b: 1 + .08 * np.sin(4 * b)))
    # kính tròn dày, gọng đồng, càng vòng sau tai
    e = h.h['e']; r = .0205; R_ = []; a = circ(20)
    for s in (1, -1):
        cc = A(s * (e[0] + .001), e[1] - .003, e[2] + .0345); Y = rot((0, 1, 0), s * .16) @ rot((1, 0, 0), .10); ring = np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a], 1) @ Y.T + cc; R_.append(tube(ring, .0019, 6, closed=True, stuff=METAL, col=BRASS)); R_.append(tube([ring[0 if s > 0 else 10], A(s * .069, e[1] + .002, .060), A(s * .081, e[1] + .002, .010), A(s * .084, e[1] - .004, -.020), A(s * .080, e[1] - .022, -.034)], .0013, 5, n=16, stuff=METAL, col=BRASS))
    n0 = A(e[0] - r + .001, e[1] - .001, e[2] + .036); R_.append(tube([n0, A(0, e[1] + .006, e[2] + .043), n0 * A(-1, 1, 1)], .0018, 5, n=9, stuff=METAL, col=BRASS)); h.onhead(join(R_)); chain = 0
    # áo dài, áo khoác không tay, khăn quàng, đai
    h.shirt(.014, .90, .030, .90, col=W, amp=1.1, slot=1); r_ = last(h)[0]; h.skirt(up(1.02), up(.09), .12, 8, .020, W, trim='c9c0ae', trimw=.05, grow=.016, rows=17, cols=60, slot=1); h.boots(.13, '4a3526', straps=0, grow=.004)
    vs, v_ = ghi_le(h, [r_], .030, low=.92, neck=(.078, 1.475, .200), arm=(.196, 1.365, .062, .120), amp=.5, tris=5000); v_.slot[:] = 3; a0 = .22; h.skirt(up(1.00), up(.34), .115, 7, .014, W, grow=.036, a0=a0, a1=TAU - a0, cols=48, rows=12, slot=3, trim='bdb29c', trimw=.05)
    b = h.band(vs.core, up(1.02), .034, .008, '5a3d28', ['hips', 'spine'], lift=.030); h.buckle(b[1][0], b[2][0], .021, BRASS, 'hips'); n = lambda a: int(round(a / TAU * 40)) % 40
    for y, r_, th, z_ in ((1.462, .070, 1., .0), (1.440, .084, .9, .004)): a = circ(28); P = np.stack([np.sin(a) * r_, up(y) / k - .016 * np.cos(a), -.018 + np.cos(a) * r_ * .92 + z_], 1) * k; M.add(tube(P, np.stack([.012 * th * (1 + .16 * np.sin(5 * a)), .022 * th * (1 + .10 * np.sin(4 * a + 1))], 1), 9, ref=ringout(28), closed=True, stuff=CLOTH, slot=4, shape=lambda b: 1 + .10 * np.sin(5 * b)), ['chest', 'neck'], eps=.03)
    # đai chéo cắm lọ thuốc
    q, nn = h.strap(vs.core, [(.105 * k, up(1.425), .06), (.070 * k, up(1.33), .20), (-.030 * k, up(1.20), .22), (-.125 * k, up(1.08), .14), (-.150 * k, up(1.04), .02), (-.080 * k, up(1.12), -.18), (.060 * k, up(1.32), -.18), (.105 * k, up(1.43), -.05)], .024 * k, '5a3d28', h.TR, lift=.005, n=44, closed=True); cols = ('4f9a74', 'b5482f', '4a78b5', 'c98a2c', '8a5aa0')
    for i in range(5): j = 6 + int(i * 3.1); T = unit(q[j + 1] - q[j - 1]); o = q[j] + nn[j] * .015; Y = unit(A(0, 1, 0) - nn[j] * nn[j][1]); X = np.stack([np.cross(Y, nn[j]), Y, nn[j]], 1); M.add(lo(cols[i], .0125, .052, glow=.06).map(X, o + Y * .018), h.TR, soft=0); M.add(tube(np.stack([o + X @ A(np.cos(u) * .0150, -.012, np.sin(u) * .0145) for u in circ(12)]), np.tile([.0020, .006], (12, 1)), 5, ref=np.stack([X @ A(np.cos(u), 0, np.sin(u)) for u in circ(12)]), closed=True, stuff=LEATHER, col=hexc('3f2a1c')), h.TR, soft=0)
    tui_deo(h, b, n(-.95), 'la1', bo_la(3), (0, -.15, 0), out=.030); tui_deo(h, b, n(-1.35), 'la2', bo_la(9, '8a8a4a', 'd0a03c', .13), (0, -.13, 0), out=.030); tui_deo(h, b, n(1.05), 'lo1', lo('7fb08a', .024, .085, label=True), (0, -.08, 0), out=.034); tui_deo(h, b, n(1.40), 'lo2', lo('a5563c', .020, .070, label=True), (0, -.07, 0), out=.032); h.pouch(b[1][n(1.9)], b[2][n(1.9)], (.085, .095, .05), '7a5a3a')
    h.hands(skin=SK, tris=2900); h.sk.add('coi', 'root', h.sk.at('itemL')); pad(h); put(h, coi(), 'coi', None, h.sk.at('coi')); h.held(chay())
    for z in last(h, 4):
        if z.stuff[0] == SKIN: d = noise(z.v, 95); z.col *= (1 - .20 * smooth(.66, .78, d))[:, None]      # đốm đồi mồi

    m, C = san(h, .30, dict(hipz=-.02, feet=((.0, .02), (.0, -.03))), dict(cuoi=.35, nheo=.35, lam=.6, may=.5))

    def giu(p, at, tilt=(0, 1, 0)):
        """Bàn tay trái ngửa đỡ đáy cối; cối đứng trên lòng bàn tay."""
        m.hand(p, 'L', A(*at) + A(.055, -.088, -.050), (.9, -.7, -.5), along=(-.62, .10, .70), palm=(0, 1, 0), curl=.42); H0, w = p.glob('handL'); c = w + H0 @ (h.d2 * .078 * k) + A(0, .106 + .012, 0) * k; Y = unit(A(*tilt)); Xn = unit(np.cross(Y, (0, 0, 1))); people.putbone(p, 'coi', np.stack([Xn, Y, np.cross(Xn, Y)], 1), c); return c / k

    def gia(p, c, a=0., lift=0., r=.018, w=1., far=None):
        """Chày trong tay phải, đầu chày xoay trong lòng cối."""
        tip = c + A(np.sin(a) * r, -.036 + lift, np.cos(a) * r); d = unit(A(-.30 + .12 * np.sin(a), 1., .02 + .12 * np.cos(a))); at = tip + d * .095 / k
        if far is not None: at = mix(A(*far[0]), at, w); d = unit(mix(A(*far[1]), d, w))
        m.grip(p, 'R', at, d, (0, 0, 1), elbow=(-.9, -.1, -.6))

    def arms(p, t, mode):
        o = .004 * wave(t); c = giu(p, (.070, 1.075 + o, .300))
        if mode == 'talk': w = wave(t, 2, .1) * .5 + .5; m.grip(p, 'R', (-.24 - .04 * wave(t, 1), 1.10 + .13 * w, .30 + .03 * wave(t, 3)), (.10, .85, .35 + .4 * wave(t, 2, .2)), elbow=(-.8, -.7, -.5))
        else: gia(p, c, 1.2 + .15 * wave(t))
    common(m, C, arms, None, dict(stride=.36, lift=.045, lean=.02, sway=.026), wspeed=.72, secs=5.0)

    def lam(t):
        """Giã thuốc: năm vòng nghiền, ba nhát giã, nâng cối lên mũi ngửi, lắc đầu, nghiền tiếp."""
        a = TAU * 5 * np.clip(t / .42, 0, 1); gi = pulse(t, .42, .45, .60, .63); u = (np.clip((t - .43) / .18, 0, 1) * 3) % 1.; lift = .060 * np.sin(PI * u) ** 1. * gi; ng = pulse(t, .64, .72, .86, .95); p = m.pose(); m.trunk(p, .05 + .05 * ng, .02 * np.sin(a), 0, (0, -.012, -.02), 0, 0, 0, (.16 + .02 * np.cos(a) + .06 * ng, .05 + .10 * wave(t, 12) * pulse(t, .78, .80, .86, .88), .04)); m.leg(p, 'L', .01, .03, yaw=.22); m.leg(p, 'R', .01, -.04, yaw=.30)
        c = giu(p, mix(A(.055, 1.070, .305), A(.030, 1.285, .245), ng), (.08 * np.sin(a) * (t < .42), 1, -.25 * ng)); gia(p, c, a + 1.2, lift, .020, 1 - ng, ((-.22, 1.06, .30), (.05, .8, .55))); return m.skirts(p)
    C.bake('work', lam, 8.4); xong(h, 'chu_duoc', C, ('4e5a48', 'd8ccb4', '6b4f38', 'a8792e', W, 'e8e4da'))
