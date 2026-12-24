"""Chương 3, Đầm Sương: Hobb, ông già thả lờ lươn. Đi cà kheo buộc vào bắp chân, áo tơi sậy, chỏm mũ như mào con diệc, đầu sào treo hũ lửa đầm."""
from npc import *

REED, OSIER, BOG = 'a08f52', '7d6238', '5fe0c8'
UP = .55          # cà kheo nâng ông lên từng này (mét)
POLE = 1.62       # từ chỗ nắm sào tới đất


def trap(L=.46, r=.082, mouth=True):
    """Lờ lươn đan bằng liễu: miệng loe ở dưới, bụng phình, cổ thắt ở 0."""
    t = np.linspace(0, 1, 8); y = -L * t; R = r * np.interp(t, [0, .10, .35, .70, .88, 1], [.30, .42, .95, 1., .80, 1.18]); q = []
    for i in range(11): a = i / 11 * TAU + .5 * t; q.append(tube(np.stack([np.sin(a) * R, y, np.cos(a) * R], 1), .0052, 3, cap=False, stuff=WOOD, col=hexc(OSIER) * (.85 + .1 * (i % 3))))
    for u in (.03, .16, .30, .44, .58, .72, .86, .985): q.append(tube(ringpts(13, np.interp(u, t, R) + .003, None, -L * u), .0072 if u > .9 else .0058, 4, closed=True, stuff=WOOD, col=hexc('94774a')))
    if mouth: q.append(lathe([(r * 1.1, -L + .004), (r * .60, -L * .84), (r * .28, -L * .66), (r * .26, -L * .66), (r * .56, -L * .85)], 11, stuff=WOOD, col=hexc('4b3a22')))
    return q


def npc_03():
    h = Human(1.72, headk=1.14, wide=.88, limb=.84, leg=1.02, seed=223); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'c49a7c'
    face(h, dict(jaw=.86, chin=1.10, brow=1.15, nose=1.62, nosew=.98, nosel=1.12, bridge=1.1, cheek=1.12, age=.72, thin=.30, long=1.07, eye=1.12, open=.92, iris='86a9a4', haircol='b9b4a6', browcol='cfcabb', browthick=1.5, browup=.002, lips='8e5f52', smile=.55, mouthw=1.15, ear=1.18, ruddy=1.1), SK)
    people.beard(h, '8f8b78', 'c9c5b4', length=.105, n=52, wide=.0072, full=.55, seed=5, wild=.16, mlong=.034)
    g = np.random.default_rng(4); e = np.array([[s_ * g.uniform(.068, .080), g.uniform(.09, .15), g.uniform(-.06, .02)] for s_ in (-1, 1) for _ in range(15)] + [[g.uniform(-.06, .06), g.uniform(.04, .11), -.12] for _ in range(20)]); e = h.h['clay'].onto(e, .003); nn = h.h['clay'].slope(e); h.onhead(locks(e, nn * .45 + A(0, -.9, -.1), .115 * g.uniform(.7, 1.3, len(e)), .0075, .4, 5, 4, (0, -1, 0), .5, .18, 9, col=hexc('a39e8f'), tipcol=hexc('d5d0c2'), norm=nn, stuff=HAIR, keep=H.outside(h.h, .003)))
    # quần xắn, bít tất len, giày da buộc
    h.trousers(col='4a4334', low=.13, tris=3600, loose=.006); smear(last(h)[0], '2c2a20', .7, 11.); h.boots(.17, '4b3a28', straps=1, buckle=BRASS * .8, grow=.012)
    sh = h.shirt(.014, .92, .016, .97, col='4c6660', amp=1.2, tris=7600, open_neck=1.462); smear(last(h)[0], '2e3a34', .5, 10.)
    h.skirt(up(1.00), up(.70), .075, 8, .013, '4c6660', grow=.026, rows=9, cols=54, trim='2f3f3a', trimw=.10, edgefn=lambda Q: .022 * np.sin(Q * 11) + .016 * np.sin(Q * 23)); smear(last(h)[0], '2e3a34', .5, 10.)
    b, p, n = h.band(sh, up(1.01), .036, .007, '3b2c1d', ['hips', 'spine'], lift=.012); h.buckle(p[1], n[1], .022, BRASS * .8, 'hips'); h.pouch(p[6], n[6], (.085, .10, .05), '5d4327')
    # khăn len đỏ gạch: chỗ ấm duy nhất trong đầm
    for i, (y, r, th) in enumerate(((1.452, .098, .024), (1.482, .084, .021))): a = circ(28); P = np.stack([np.sin(a) * r, up(y) / k - .014 * np.cos(a) + .004 * np.sin(3 * a + i), -.014 + np.cos(a) * r * .95], 1) * k; M.add(tube(P, np.tile([th * .8, th], (28, 1)), 8, ref=P - P.mean(0), closed=True, stuff=CLOTH, col=hexc('9a4228') * (1 - .1 * i), shape=lambda b, i=i: 1 + .12 * np.sin(4 * b + i)), ['chest', 'neck'], eps=.03)
    q = h.trunk.hit(A(-.055, up(1.435), .4)[None], A(0, 0, -1), .052)[0]; dangle(h, 'tail', 'chest', q, (0, -.2, .02), .9, .35, .7); put(h, sheet(np.stack([np.stack([np.linspace(-.026, .026, 4) + .008 * np.sin(v * 5), np.full(4, -.23 * v), .012 * np.sin(np.arange(4) * 1.6 + v * 3) + .10 * v], 1) for v in np.linspace(0, 1, 7)]), .006, (0, 0, 1), stuff=CLOTH, col=hexc('8f3c25')), 'tail', None, q)
    h.hands(skin=SK, tris=2700)
    # áo tơi sậy: một tấm nền, ba tầng lá đè lên nhau
    G, W, T, U = h.cape(up(1.455), up(.80), 4.3, .125, '5e5230', 9, .012, lift=.030, segs=3, rows=10, cols=40, stiff=.9, inner='4a4128'); g = np.random.default_rng(12)
    for r0, r1, m in ((.60, 1.10, 40), (.30, .80, 38), (.0, .48, 40)):
        c = np.clip(np.linspace(.012, .988, m) + g.normal(size=m) * .006, .004, .996)
        for i in range(m):
            e_ = min(r1 * g.uniform(.86, 1.06), 1.16); r = np.linspace(r0, e_, 4); cc = c[i] + np.array([0, .3, .7, 1.]) * g.normal() * .012; P, N = h.on_sheet(G, np.minimum(r, 1), np.clip(cc, 0, 1), .010); N = N * [1, .3, 1]; P = P + N * (np.array([0, .004, .010, .020]) + g.uniform(0, .007))[:, None]; P[:, 1] -= np.maximum(r - 1, 0) * .62 * k
            w = g.uniform(.0125, .0185) * (4.3 / 3.6); q = tube(P, np.stack([np.array([.004, .005, .005, .002]), w * np.array([.7, 1., .95, .22])], 1), 4, ref=N, cap=False, stuff=FEATHER, col=mix(hexc(REED), hexc('6d6a3c'), g.random() * .7) * g.uniform(.78, 1.15)); q.col *= (1 - .30 * np.repeat([1, .3, 0, .5], 5))[:, None]; M.add(q, w=W(np.repeat(np.minimum(r, 1), 5), np.repeat((np.clip(cc, 0, 1) - .5) * 4.3, 5)))
    # mũ sậy, chỏm dài hất ra sau như mào diệc
    Rh = rot((1, 0, 0), -.16); ap = A(0, .287, -.030); q = [lathe([(.004, .150), (.060, .115), (.118, .048), (.150, .000), (.143, -.002), (.108, .036), (.05, .09)], 20, stuff=FEATHER, col=hexc('57491f'))]
    for lay, (m, a0, a1) in enumerate(((36, .30, 1.10), (26, .0, .62))):
        for i in range(m):
            a = (i + .5 * lay) / m * TAU + g.normal() * .04; u = np.linspace(a0, a1 * g.uniform(.92, 1.08), 4); R = np.interp(u, [0, .4, .8, 1.2], [.006, .062, .122, .182]) + .007; Y = np.interp(u, [0, .4, .8, 1.2], [.158, .118, .046, -.030]) + .006; d = A(np.sin(a), 0, np.cos(a)); q.append(tube(d * R[:, None] + A(0, 1, 0) * Y[:, None], np.stack([[.003, .004, .004, .002], np.array([.45, .8, 1., .25]) * .0145], 1), 4, ref=d + A(0, 1.2, 0), cap=False, stuff=FEATHER, col=mix(hexc(REED), hexc('6d6a3c'), g.random() * .6) * g.uniform(.8, 1.18)))
    q.append(tube(ringpts(12, .026, None, .146), .008, 5, closed=True, stuff=CLOTH, col=hexc('9a4228'))); h.onhead(join(q).map(Rh, ap - Rh @ A(0, .150, 0)))
    hd = J['head'] + (ap + Rh @ A(0, -.004, 0)) * h.hk; dangle(h, 'crest', 'head', hd, (0, .05, -.30), 2.6, .35, .15); cr = []
    for i in range(9): x = (i - 4) * .011; L = .36 + .20 * np.sin(i * 2.3) ** 2; cr.append(tube([[x * .4, -.02, 0], [x, .055, -.03], [x * 2, .075, -.03 - L * .5], [x * 3.2, .03 - .02 * (i % 3), -.03 - L]], [.0070, .0095, .0080, .0020], 5, n=7, stuff=FEATHER, col=hexc(['b7a565', '8f8446', '3d3a26'][i % 3])))
    put(h, cr, 'crest', None, hd)
    # lờ lươn chất sau lưng
    for i, (x, y, z, a, s_) in enumerate(((-.115, 1.47, -.255, .30, 1.0), (.10, 1.50, -.265, -.26, 1.08), (-.005, 1.36, -.370, .04, 1.12))): put(h, trap(), 'chest', rot((0, 0, 1), a) @ rot((1, 0, 0), .10), A(x * k, up(y), z * k), s_)
    ro = [tube(curve([[-.25, up(1.27), -.24], [-.10, up(1.29), -.375], [0, up(1.29), -.475], [.12, up(1.29), -.385], [.26, up(1.27), -.24]], 14), .0075, 5, stuff=CLOTH, col=hexc('8a7446'))]; put(h, ro, 'chest')
    # xâu lươn bên hông phải: hai chuỗi khớp tự quẫy
    for j, i in enumerate((36, 34)):
        q = p[i] + n[i] * .092; L = .46 - .07 * j; pts = [q + n[i] * [1, 0, 1] * .02 * np.sin(v * 3) + A(0, -L * v, 0) for v in np.linspace(0, 1, 5)]; ch = h.sk.chain('eel%d_' % j, 'hips', pts, .02, stiff=.35, drag=.22, grav=.8, kind='rope')
        for m_ in M.parts: m_.w = np.pad(m_.w, ((0, 0), (0, len(h.sk.names) - m_.w.shape[1])))
        for o in (-.023, .023): t = np.linspace(0, 1, 13); P = curve(pts, 13) + np.stack([o + .010 * np.sin(t * 8 + o * 90), 0 * t, .008 * np.cos(t * 7 + j)], 1); e = tube(P, .0205 * np.interp(t, [0, .05, .14, .6, 1], [.45, .95, 1., .85, .12]), 6, stuff=HIDE, col=hexc('2f3a2c')); e.col = mix(e.col, hexc('a9a077'), smooth(.2, 1., (e.n @ unit(n[i] * [1, 0, 1]))[:, None]) * .35) if getattr(e, 'n', None) is not None else e.col; M.add(e, w=along(h.sk, e, ch, (q[1] - e.v[:, 1]) / L, 'hips'))
        M.add(tube([p[i] + n[i] * .012, q + A(0, .012, 0), q - A(0, .02, 0)], .0045, 4, n=5, stuff=CLOTH, col=hexc('8a7446')), 'hips')
    # cà kheo: cọc, bậc đặt chân, dây buộc bắp chân
    x, z = J['foot'][0] + .067 * k, J['foot'][2]; w = hexc('8b7350'); top = .43 * k; wet = lambda P: mix(P.col, hexc('2f3226'), smooth(-UP + .30, -UP + .12, P.v[:, 1])[:, None] * .8)
    q = [tube([[x + .014, top, z], [x + .006, .20, z - .004], [x, 0, z], [x - .010, -UP * .5, z + .003], [x - .014, -UP, z]], [.0165, .0185, .0215, .0200, .0165], 8, n=9, stuff=WOOD, col=w), box((x - .055 * k, -.022, z + .045 * k), (.105 * k, .040, .150 * k), None, .008, stuff=WOOD, col=w * .8), tube([[x - .085 * k, -.03, z + .03], [x - .02, -.15, z + .005]], .011, 6, stuff=WOOD, col=w * .75), tube(ringpts(9, .0225, None, -UP + .035, (x - .013, 0, z)), .0060, 5, closed=True, stuff=METAL, col=IRON)]; q[0].col = wet(q[0]); M.add(join(q), 'shinL', mirror=True, soft=0)
    for y in (.235, .335, .415): c = (J['foot'] * (J['shin'][1] - y * k) + J['shin'] * (y * k - J['foot'][1])) / (J['shin'][1] - J['foot'][1]); a = circ(18); r = (.070 if y < .4 else .066) * k * .95; X = np.sin(a); P = np.stack([c[0] + X * r + np.maximum(X, 0) ** 2 * .030 * k, np.full(18, y * k) + .006 * np.sin(2 * a), c[2] - .010 * k + np.cos(a) * r * (1 - .25 * np.maximum(X, 0))], 1); M.add(tube(P, np.tile([.0045, .0135], (18, 1)), 6, ref=P - P.mean(0), closed=True, shape=SQ, stuff=LEATHER, col=hexc('5a3d22')), 'shinL', mirror=True)
    # sào có hũ lửa đầm; lờ ướt ở tay trái
    q = [tube([[0, -POLE, 0], [.004, -.8, .004], [0, 0, 0], [-.006, .6, .006], [0, 1.0, 0]], [.0150, .0165, .0155, .0140, .0120], 7, n=13, stuff=WOOD, col=hexc('7f6a45')), tube(curve([[0, .97, 0], [0, 1.06, .02], [0, 1.09, .09], [0, 1.05, .14]], 8), .0065, 5, stuff=METAL, col=IRON), tube([[0, .93, 0], [0, 1.0, 0]], .0165, 7, stuff=CLOTH, col=hexc('9a4228'))]; h.held(q := join(q))
    Rr = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]); it = h.sk.at('itemR'); at = it + Rr @ A(0, 1.05, .14); dangle(h, 'lamp', 'itemR', at, (0, 0, -.16), .9, .25, .8); gl = [lathe([(0, -.185), (.040, -.183), (.058, -.150), (.060, -.105), (.044, -.070), (.030, -.060), (.034, -.052), (0, -.050)], 14, stuff=GLOW, col=hexc(BOG), glow=.75), lathe([(.034, -.058), (.038, -.046), (.022, -.036), (0, -.034)], 12, stuff=WOOD, col=hexc('5a4326')), tube(ringpts(12, .061, None, -.128), .0045, 4, closed=True, stuff=CLOTH, col=hexc('6f5c36')), tube([[0, -.036, 0], [0, .004, 0]], .0035, 4, stuff=CLOTH, col=hexc('6f5c36'))]
    for i in range(4): a = i / 4 * TAU + .4; s_, c_ = np.sin(a), np.cos(a); gl.append(tube([[s_ * .036, -.05, c_ * .036], [s_ * .064, -.115, c_ * .064], [s_ * .044, -.184, c_ * .044]], .0036, 4, n=6, stuff=CLOTH, col=hexc('6f5c36')))
    put(h, gl, 'lamp', Rr, at)
    at = h.sk.at('itemL'); h.sk.add('trap', 'itemL', at); put(h, [tube([[0, .02, 0], [0, -.39, 0]], .0060, 5, n=3, stuff=CLOTH, col=hexc('8a7446')), tube(ringpts(9, .024, None, -.012) @ rot((1, 0, 0), 1.2), .0055, 4, closed=True, stuff=CLOTH, col=hexc('8a7446'))] + [e.map(None, (0, -.38, 0)) for e in trap()], 'trap', None, at)
    # nâng cả người lên cà kheo; khớp tip là đầu cọc chạm đất
    for S_, g_ in (('L', 1), ('R', -1)): h.sk.add('tip' + S_, 'shin' + S_, A(g_ * (x - .014), -UP, z))
    for m_ in M.parts: m_.v = m_.v + A(0, UP, 0); m_.w = np.pad(m_.w, ((0, 0), (0, len(h.sk.names) - m_.w.shape[1])))
    for i, nm in enumerate(h.sk.names):
        if nm != 'root': h.sk.pos[i] = h.sk.pos[i] + A(0, UP, 0)
    h.sk.meta['tall'] = 1.72 + UP; h.sk.meta['hips'] = h.sk.meta['hips'] + UP; h.sk.meta['lights'] = [dict(bone='lamp', off=[0, 0, -.12], col=BOG, range=3.4, power=.9)]

    class Stilts(Mover):
        def leg(s, p, side, dx=0., z=0., y=0., pitch=0., yaw=.16, knee=None, toe=None):
            g_ = 1 if side == 'L' else -1; t = s.sk.at('tip' + side); p.limb('thigh' + side, 'shin' + side, 'tip' + side, t + A(g_ * dx, y, z) * s.k, knee if knee is not None else (g_ * .22, 0, 1), (0, 0, 1)); return p
    m = Stilts(h, .20, dict(feet=((.03, .10), (.05, -.08)))); C = hop(h, dict(cuoi=.3, may=.5))

    def pole(p, g_, d):
        """Sào chống ở g_ (mét, trên đất), nghiêng theo d."""
        d = unit(A(*d)); m.grip(p, 'R', (A(*g_) + d * POLE) / k, d, (-.35, 0, 1), elbow=(-.8, -.9, -.35))

    def net(p, at_, swing=0., side=0.): m.grip(p, 'L', A(*at_) / k, (-.11, .48, 1.03), (0, 1, 0), elbow=(.67, -.76, -.75)); p.face('trap', eul(swing, 0, side))

    def arms(p, t, mode):
        b = .005 * wave(t, 1)
        if mode == 'walk':
            q = t % 1.; du = .60; a = q / du if q < du else (q - du) / (1 - du); zz = .32 - .60 * a if q < du else -.28 + .60 * smooth(0, 1, a); y = 0. if q < du else .11 * np.sin(PI * a); pole(p, (-.42, y, .16 + zz * .8), (.06, 1, (.12 - zz * .62) / POLE)); net(p, (.36, 1.44, .20 + .03 * wave(t, 1)), .13 * wave(t, 1, .1), .06 * wave(t, 1, .3)); return
        pole(p, (-.44, 0, .26), (.05, 1, -.035))
        if mode == 'talk': w = wave(t, 1) * .5 + .5; net(p, (.40 + .03 * wave(t, 2), 1.56 + .13 * w, .36), .10 * wave(t, 2, .2), .08 * wave(t, 1))
        else: net(p, (.36, 1.44 + b, .20), .05 * wave(t, 1), .05 * wave(t, 1, .3))

    def idle(t):
        """Đứng như diệc: co một chân cà kheo lên, giữ, rồi đặt xuống."""
        u = pulse(t, .34, .46, .74, .88); b = wave(t, 1); p = m.pose(); m.trunk(p, .015 * b, .03 * b, -.02 * u, (.012 + .052 * u, -.022, 0), 0, 0, .03 * u, (.05 * u, .22 * pulse(t, .05, .14, .24, .32) - .28 * u, .03 * b)); m.leg(p, 'L', .03 - .03 * u, .10); m.leg(p, 'R', .05 - .04 * u, -.08 + .20 * u, .30 * u); arms(p, t, 'idle'); return m.skirts(p)
    common(m, C, arms, None, dict(stride=.66, lift=.27, duty=.60, bob=.020, lean=.05, sway=.034, width=.03, yaw=.05), idle=idle, wspeed=.95, secs=6.0)

    def work(t):
        """Cúi trên cà kheo thả lờ xuống nước, chờ, kéo lên ngang mặt, lắc, ghé cái mũi dài vào nhìn."""
        d = pulse(t, .03, .17, .33, .47); u = pulse(t, .47, .58, .84, .96); sh_ = pulse(t, .59, .62, .68, .71) * np.sin(TAU * t * 26); pe = pulse(t, .70, .76, .84, .92); tug = d * .03 * np.sin(TAU * t * 9) * pulse(t, .19, .22, .29, .32)
        p = m.pose(); m.trunk(p, .92 * d - .10 * u + .16 * pe, .14 * d + .22 * u, 0, (.02 * d, -.022 - .30 * d, -.17 * d), .26 * d, .06 * u, 0, (-.12 * d + .16 * u + .12 * pe, .22 * d + .42 * u, .16 * pe)); m.leg(p, 'L', .05, .20); m.leg(p, 'R', .07, -.12)
        at_ = A(.36, 1.44, .20) * (1 - d) * (1 - u) + A(.20, .93 + tug, .66) * d + A(.42, 2.02 + .02 * sh_, .44) * u * (1 - d) + A(.10, 0, .12) * np.sin(PI * smooth(.03, .17, t)); net(p, at_, .10 * wave(t, 2) * (1 - d), .22 * sh_); pole(p, (-.44 - .10 * d, 0, .26 + .10 * d), (.05 + .06 * d, 1, -.035 + .03 * d)); return m.skirts(p)
    C.bake('work', work, 7.6); finish(h, 'npc_03', C)
