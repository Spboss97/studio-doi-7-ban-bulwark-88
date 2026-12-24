"""Chương 4, Mỏ Đồng Đỏ: Ebba, cô gánh quặng. Vai rộng, tay trần loang gỉ đồng, đòn gánh ngang vai với hai thùng, con hoàng yến trong lồng trên đòn."""
from npc import *

VERD, COPPER, OAK = '3f9c86', 'b5552c', '80603a'
X0, YH = .60, 1.425      # đầu đòn gánh cách giữa người; độ cao móc thùng (cỡ người)


def pail(ore):
    """Thùng gỗ đai đồng, treo ở 0: quai, thùng, đống quặng."""
    y0, y1, r0, r1 = -.70, -.42, .118, .150; w = hexc(OAK); q = [lathe([(0, y0 + .012), (r0 - .006, y0 + .012), (r0, y0), (r0 + .002, y0 + .01), (r1, y1), (r1 - .004, y1 + .006), (r1 - .018, y1 + .002), (r0 + .012, y0 + .10), (0, y0 + .10)], 18, stuff=WOOD, col=w)]
    b = q[0]; b.col = b.col * (.80 + .28 * (np.floor((np.arctan2(b.v[:, 0], b.v[:, 2]) / TAU + .5) * 18) % 3 / 2))[:, None]
    for y in (y0 + .045, y1 - .045): r = r0 + (r1 - r0) * (y - y0) / (y1 - y0) + .003; q.append(tube(ringpts(18, r, None, y), np.tile([.0035, .014], (18, 1)), 5, ref=ringout(18), closed=True, shape=SQ, stuff=METAL, col=hexc('a4633a')))
    a = np.linspace(-PI / 2, PI / 2, 11); q.append(tube(np.stack([0 * a, y1 - .02 + .245 * np.cos(a) ** .8, np.sin(a) * (r1 + .006)], 1), .0055, 5, stuff=METAL, col=IRON)); q.append(tube([[0, y1 + .225, -.035], [0, y1 + .228, .035]], .013, 6, stuff=WOOD, col=w * .8)); q.append(tube([[0, .02, 0], [0, y1 + .235, 0]], .0075, 5, n=3, stuff=CLOTH, col=hexc('9b8355'))); q.append(tube(curve([[0, y1 + .25, 0], [.018, y1 + .235, 0], [0, y1 + .212, 0], [-.014, y1 + .226, 0]], 7), .0055, 4, stuff=METAL, col=IRON))
    g = np.random.default_rng(3 + ore); q.append(lathe([(r1 - .02, y1 - .035), (.09, y1 - .012), (0, y1 + .004)], 12, stuff=STONE, col=hexc('5c3626' if not ore else '2f5a4c')))
    for i in range(17):
        a = i * 2.4; r = .118 * np.sqrt((i + .5) / 17); p = A(np.sin(a) * r, y1 - .035 + .045 * (1 - r / .12), np.cos(a) * r); d = A(np.sin(a) * .5, 1, np.cos(a) * .5) + g.normal(size=3) * .35; c = [hexc('a34a28'), hexc('7a3a26'), hexc('c4743c')] if not ore else [hexc(VERD), hexc('2f7f74'), hexc('6fc3a0')]
        q.append(crystal(p, d, g.uniform(.05, .085), g.uniform(.018, .028), 5, i, stuff=STONE if not ore else METAL, col=c[i % 3], glow=.10 if ore and i % 3 == 2 else 0.))
    return q


def cage():
    """Lồng chim nan liễu, đáy ở 0, và con hoàng yến."""
    c = hexc('a5854e'); q = [lathe([(0, 0), (.066, 0), (.070, .006), (.066, .014), (0, .014)], 14, stuff=WOOD, col=c * .8)]
    for i in range(11): a = i / 11 * TAU; q.append(tube([[np.sin(a) * .064, .01, np.cos(a) * .064], [np.sin(a) * .066, .11, np.cos(a) * .066], [np.sin(a) * .045, .165, np.cos(a) * .045], [0, .188, 0]], .0028, 3, n=6, cap=False, stuff=WOOD, col=c))
    for y in (.055, .11): q.append(tube(ringpts(14, .067, None, y), .0032, 4, closed=True, stuff=WOOD, col=c))
    q.append(tube(ringpts(9, .013) @ rot((1, 0, 0), PI / 2) + A(0, .200, 0), .0028, 4, closed=True, stuff=METAL, col=IRON)); q.append(tube([[-.06, .045, 0], [.06, .045, 0]], .0035, 4, stuff=WOOD, col=c * .7))
    b = Clay((-.05, -.05, -.07), (.05, .06, .07), .0032); b.ball((0, 0, 0), (.021, .023, .029), 0); b.ball((0, .026, .018), (.0155, .0155, .0160), .008); b.cone((0, -.004, -.022), (0, -.016, -.060), .010, .005, .008); f = b.part(520, stuff=FEATHER, col=hexc('f2c42e')); f.col = mix(f.col, hexc('b98a1c'), smooth(-.015, -.05, f.v[:, 2])[:, None]); q.append(f.map(None, (0, .070, 0)))
    q.append(lathe([(0, 0), (.0045, .001), (0, .013)], 5, stuff=BONE, col=hexc('d9763a')).map(rot((1, 0, 0), PI / 2), (0, .095, .032)))
    for g_ in (1, -1): q.append(lathe([(0, .002), (.0022, .001), (.0026, -.001)], 5, stuff=EYE, col=hexc('15110d')).map(rot((0, 0, 1), -g_ * PI / 2), (g_ * .0145, .100, .024)))
    return q


def npc_04():
    h = Human(1.77, fem=.72, headk=1.12, wide=1.30, belly=.06, limb=1.24, bust=.62, seed=241); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'a9714b'
    face(h, dict(jaw=.94, chin=.86, brow=.45, nose=1.0, nosew=1.04, cheek=1.0, fat=.42, age=0., fem=1., eye=1.24, open=1., iris='4a3320', haircol='1c1512', browcol='1c1512', browthick=1.05, lips='96483a', lipc=1., lip=1.25, mouthw=1.22, smile=1.3, ruddy=1.0, dirt=.30), SK, hollow=0., mat='npc_04')
    # tóc đen: mái ngắn dưới mũ, một bím to vắt trước vai trái
    line = H.fringe(.170, .096, .015); h.onhead(H.cap(h.h, line, .006, 1500, hexc('1c1512') * .8)); g = np.random.default_rng(2); e = np.array([[g.choice([-1, 1]) * g.uniform(.060, .078), g.uniform(.12, .165), g.uniform(-.02, .045)] for _ in range(22)] + [[g.uniform(-.055, .055), g.uniform(.03, .09), -.12] for _ in range(20)]); e = h.h['clay'].onto(e, .005); nn = h.h['clay'].slope(e); h.onhead(locks(e, nn * .3 + A(0, -.9, -.1), .070 * g.uniform(.7, 1.3, len(e)), .0095, .4, 5, 4, (0, -1, 0), .5, .10, 3, col=hexc('1c1512'), tipcol=hexc('3a2a22'), norm=nn, stuff=HAIR, keep=H.outside(h.h, .003)))
    pts = [J['head'] + A(.050, .040, -.095) * h.hk, J['head'] + A(.105, -.050, -.035) * h.hk, A(.118, up(1.445), .085), A(.110, up(1.32), .175), A(.105, up(1.17), .190)]; n_ = 34; cv = curve(pts, n_); t = np.linspace(0, 1, n_); T_ = unit(np.gradient(cv, axis=0)); X_ = unit(np.cross(T_, A(0, 0, 1))); Y_ = np.cross(T_, X_); ch = h.sk.chain('braid', 'chest', [cv[17], cv[25], cv[-1]], .024, stiff=.7, drag=.4, grav=.6, kind='hair')
    for m_ in M.parts: m_.w = np.pad(m_.w, ((0, 0), (0, len(h.sk.names) - m_.w.shape[1])))
    for j in range(3):
        f = t * 5.5 * TAU + j * TAU / 3; P = cv + (X_ * np.cos(f)[:, None] * .0175 + Y_ * (np.sin(2 * f) * .0085)[:, None]) * (1 - .35 * t)[:, None]; b = tube(P, .0160 * (1 - .35 * t), 6, stuff=HAIR, col=hexc('241a16') * (1 + .2 * j)); s_ = np.clip((np.r_[np.repeat(t, 7), np.zeros(max(len(b.v) - 7 * n_, 0))][:len(b.v)] - .5) / .5, 0, 1); hd = np.zeros((len(b.v), len(h.sk.names))); near = np.linalg.norm(b.v[:, None] - cv[None], axis=2).argmin(1) / (n_ - 1); w = along(h.sk, b, ch, np.clip((near - .5) / .5, 0, 1), 'chest'); top = smooth(.42, .08, near); w = w * (1 - top)[:, None]; w[:, h.sk.i('head')] += top; M.add(b, w=w)
    put(h, [tube(ringpts(10, .0165, None, 0, cv[-2]), .0065, 5, closed=True, stuff=METAL, col=hexc('b5683a')), locks(np.repeat(cv[-1:], 7, 0), A(0, -1, .1) + g.normal(size=(7, 3)) * .2, .055, .008, .5, 4, 4, seed=5, col=hexc('241a16'), stuff=HAIR)], ch[-1])
    # mũ da thợ mỏ: ôm sọ, không vành, cây nến đất sét gắn trước trán
    hat = lambda p: p[..., 1] - (.168 - .20 * np.clip(.03 - p[..., 2], 0, .2)); c = h.h['clay'].like(); c.d -= .018; x, y, z = np.meshgrid(*c.ax, indexing='ij'); c.d = np.maximum(c.d, np.float32(-hat(np.stack([x, y, z], -1).astype(float)))); q = c.part(1700, stuff=LEATHER, col=hexc('6e4428')); h.onhead(q); smear(q, '2f2018', .6, 16.)
    a = circ(30); d = ringout(30); P = h.h['clay'].hit(d * .22 + A(0, 0, -.01) + A(0, 1, 0) * (.172 - .20 * np.clip(.03 - np.cos(a) * .10, 0, .2))[:, None], -d, .017); h.onhead(tube(P, .0085, 5, closed=True, stuff=LEATHER, col=hexc('4e2f1c'))); h.onhead(tube(h.h['clay'].onto(np.stack([0 * a[:9], .125 + .118 * np.sin(np.linspace(.5, 2.5, 9)), -.015 + .110 * np.cos(np.linspace(.5, 2.5, 9))], 1), .019), np.tile([.004, .010], (9, 1)), 5, ref=(0, 1, .2), stuff=LEATHER, col=hexc('4e2f1c')))
    o = h.h['clay'].onto(np.array([[0, .190, .085]]), .022)[0]; cd = [lathe([(.024, -.008), (.022, .006), (.012, .014), (0, .014)], 9, stuff=STONE, col=hexc('8a5a3e')), lathe([(.0095, .008), (.0092, .048), (.006, .052), (0, .050)], 8, stuff=BONE, col=hexc('e8dcb8')), lathe([(0, .050), (.0065, .058), (.0050, .070), (0, .088)], 7, stuff=GLOW, col=hexc('ffc05a'), glow=.9)]; h.onhead(join(cd).map(None, o))
    # quần túm gối, giày to, miếng da đầu gối; áo không tay, tạp dề da
    h.trousers(col='6d5a45', low=.24, tris=6400, loose=.006); smear(last(h)[0], '8a4a2e', .7, 10., by=lambda v: smooth(up(.80), .1, v[:, 1])); h.boots(.30, '3d2a1e', straps=2, buckle=IRON, grow=.030)
    sh = vest(h, .013, '34465c', low=.93, neck=(.085, 1.475, .075), arm=(.208, 1.375, .052, .100), amp=1.1, tris=11000); smear(last(h)[0], '8a4a2e', .45, 10.); h.skirt(up(1.00), up(.74), .070, 8, .012, '34465c', grow=.036, rows=8, cols=48, trim='b5683a', trimw=.10)
    ap, G = h.skirt(up(1.03), up(.56), .100, 3, .008, '8b5a34', grow=.062, a0=-.95, a1=.95, cols=26, rows=13, stuff=LEATHER, thick=.007); smear(ap, VERD, .75, 13., .46, .62); smear(ap, '3b2418', .6, 17., .5, .7, seed=3.)
    b, p, n = h.band(sh.core, up(1.03), .036, .007, '3a281c', ['hips', 'spine'], lift=.036); h.buckle(p[0], n[0], .024, hexc('b5683a'), 'hips'); q = p[33] + n[33] * .03; dangle(h, 'pick', 'hips', q, (0, -.22, 0), .9, .35, .7); put(h, [tube([[0, .05, 0], [0, -.25, 0]], .011, 6, stuff=WOOD, col=hexc('8a6a42')), tube(curve([[0, .015, -.10], [0, .045, -.05], [0, .050, 0], [0, .045, .05], [0, .015, .10]], 9), np.array([[.003, .003], [.007, .008], [.010, .011], [.012, .014], [.012, .015], [.012, .014], [.010, .011], [.007, .008], [.003, .003]]), 5, stuff=METAL, col=IRON)], 'pick', None, q)
    dirt = (VERD, .95, 13., .34, .56); forearms(h, SK); h.hands(skin=SK, tris=2700); A_ = J['arm']; B_ = J['fore']; c = Clay(np.minimum(A_, B_) - .09, np.maximum(A_, B_) + .09, .006 * k); z = k * h.limb; c.path([A_ + A(-.02, .0, 0), A_ + (B_ - A_) * .30, A_ + (B_ - A_) * .62, B_ + (J['hand'] - B_) * .10], [.054 * z, .054 * z, .047 * z, .040 * z], .02); c.ball(A_ + (B_ - A_) * .45 + A(.004, 0, .012), (.045 * z, .060 * z, .043 * z), .02); M.add(c.part(2400, stuff=SKIN, col=hexc(SK)), ['claviL', 'armL', 'foreL'], eps=.02, mirror=True)
    for q in M.parts[-6:]:
        if q.stuff[0] == SKIN: smear(q, *dirt, by=lambda v: smooth(.34, .50, np.abs(v[:, 0]) / k)); smear(q, '8a4a2e', .5, 20., .5, .7, seed=5.)
    cuffroll(h, .80, .042, '7a4b2b', .006, .018, bump=.03)
    # khăn lót vai và đòn gánh đẽo, một thanh liền trên hai vai
    ym = up(1.462); zb = -.088 * k; x = np.linspace(-1, 1, 25); P = np.stack([x * (X0 + .045) * k, ym + .012 + .020 * np.cos(x * PI) - .018 * np.abs(x) ** 3, zb - .030 * np.exp(-(x / .16) ** 2)], 1); w = tube(P, np.stack([.020 + .006 * np.exp(-(x / .5) ** 2), .024 + .022 * np.exp(-((np.abs(x) - .30) / .16) ** 2)], 1), 8, ref=(0, 1, 0), shape=SQ, stuff=WOOD, col=hexc('94703f')); smear(w, '5a3f22', .6, 12.); M.add(w, 'chest', soft=0)
    for g_ in (1, -1):
        M.add(tube([[g_ * .115 * k, ym - .012, zb], [g_ * .245 * k, ym - .018, zb]], [[.028, .058]] * 2, 10, n=5, ref=(0, 1, 0), stuff=CLOTH, col=hexc('a5452c')), 'chest', soft=0); M.add(tube(ringpts(10, .031, .031, 0) @ rot((0, 0, 1), PI / 2) + A(g_ * (X0) * k, ym - .008, zb), .0065, 5, closed=True, stuff=CLOTH, col=hexc('9b8355')), 'chest', soft=0)
        at = A(g_ * X0 * k, up(YH), zb); nm = dangle(h, 'pail' + ('L' if g_ > 0 else 'R'), 'chest', at, (0, -.5, 0), 1.3, .40, .9); put(h, pail(int(g_ > 0)), nm, None, at)
    cg = A(-.385 * k, ym + .030, zb); put(h, cage(), 'chest', rot((0, 1, 0), .5), cg, 1.15); put(h, tube([cg + A(-.05, .008, -.05), cg + A(0, -.03, -.045), cg + A(.05, -.05, 0), cg + A(0, -.03, .05), cg + A(-.05, .008, .05)], .005, 4, n=12, stuff=CLOTH, col=hexc('9b8355')), 'chest')
    # cục quặng xanh cô nhặt lên soi
    hp = J['hips']; h.sk.add('ore', 'root', A(-X0 * k, up(YH) - .44, zb)); put(h, [crystal((0, -.02, 0), d_, .062, .020, 5, i, stuff=METAL, col=hexc(c_), glow=.18) for i, (d_, c_) in enumerate((((0, 1, .2), '6fc3a0'), ((.7, .8, 0), VERD), ((-.6, .7, .3), '2f7f74'), ((.1, .5, -.8), VERD)))] + [crystal((0, .012, 0), (0, -1, .2), .045, .028, 6, 9, stuff=STONE, col=hexc('7a3a26'))], 'ore', None, h.sk.at('ore'))
    h.sk.meta['lights'] = [dict(bone='head', off=[0, .24 * h.hk, .14], col='ffb866', range=2.6, power=.45)]

    m = Mover(h, .06, dict(feet=((.05, .05), (.06, -.04)), shift=.006, hipr=.01)); C = hop(h, dict(cuoi=.12, cau=.2)); xr = X0

    def rope(p, S_, y=1.12, dx=0., dz=.022):
        """Bàn tay nắm dây thùng, dây đi theo đòn trên vai."""
        g_ = 1 if S_ == 'L' else -1; G, o = p.glob('chest'); q = o + G @ (A(g_ * (X0 + dx) * k, up(y), zb + dz) - J['chest']); m.grip(p, S_, q / k, (0, 1, 0), (0, 0, 1), elbow=(g_ * .5, -.9, -.5))

    def ore(p, q, R=None): p.t['ore'] = q - h.sk.off('ore'); p.R['ore'] = np.eye(3) if R is None else R

    def nest(p, S_, dy=0.):      # chỗ nằm của quặng trong thùng
        G, o = p.glob('chest'); g_ = 1 if S_ == 'L' else -1; return o + G @ (A(g_ * X0 * k, up(YH), zb) - J['chest']) + A(0, -.445 + dy, 0)

    def arms(p, t, mode):
        rope(p, 'L')
        if mode == 'talk': w = wave(t, 1) * .5 + .5; m.hand(p, 'R', (-.36 - .05 * wave(t, 2), 1.12 + .14 * w, .32 + .03 * wave(t, 3)), (-.9, -.8, -.3), along=(-.35, .35 + .3 * wave(t, 2), .8), palm=(.3, .85, .1), curl=.35)
        else: rope(p, 'R')
        ore(p, nest(p, 'R', -.06))
    common(m, C, arms, None, dict(stride=.58, lift=.07, lean=.07, sway=.034, width=.03, bob=.018), wspeed=1.05, secs=5.0)

    def work(tt):
        """Thò tay vào thùng phải lấy cục quặng, giơ lên ánh nến soi, ném vòng qua thùng trái, ngoảnh sang nghe chim; rồi tay trái lấy nó ra, soi lại và ném về thùng cũ: hết vòng quặng nằm đúng chỗ ban đầu."""
        back = tt >= .5; t = (tt * 2) % 1.; S_, O_ = ('L', 'R') if back else ('R', 'L'); s_ = -1. if back else 1.; X_ = A(s_, 1, 1)
        dp = pulse(t, .02, .13, .17, .28); up_ = pulse(t, .20, .32, .52, .58); th = pulse(t, .54, .60, .64, .74); bird = pulse(t, .74, .82, .92, .99)
        p = m.pose(); m.trunk(p, .10 * dp - .05 * up_, s_ * (-.16 * dp + .10 * up_ + .22 * th), s_ * (-.17 * dp + .05 * th), (s_ * (-.02 * dp + .02 * th), -.012 - .035 * dp, 0), .02, s_ * (-.06 * dp + .08 * th), 0, (.22 * dp - .10 * up_ + .10 * th, s_ * (-.40 * dp - .16 * up_ + .42 * th) - .55 * bird, s_ * (-.12 * dp + .10 * up_) - .16 * bird)); m.leg(p, 'L', .06, .07, yaw=.25); m.leg(p, 'R', .08, -.05, yaw=.35); rope(p, O_)
        G, o = p.glob('chest'); hold_ = (o + G @ (A(-s_ * X0 * k, up(1.12), zb + .022) - J['chest'])) / k; dn = nest(p, S_) / k + A(.015, .105, .010) * X_; hi = A(-.175, 1.37, .46) * X_; go = A(.10, 1.36, .46) * X_
        seq = [(0, hold_), (.04, hold_ + A(.06, .03, .10) * X_), (.13, dn), (.17, dn), (.24, A(-.50, 1.22, .28) * X_), (.32, hi), (.50, hi + A(.01, .01, 0) * X_), (.545, hi + A(-.07, -.10, -.06) * X_), (.60, go), (.66, go + A(.02, -.10, -.03) * X_), (.80, hold_ + A(.05, .02, .08) * X_), (.84, hold_), (1., hold_)]
        i = max(j for j, e in enumerate(seq) if e[0] <= t); i = min(i, len(seq) - 2); f = smooth(seq[i][0], seq[i + 1][0], t); q = seq[i][1] * (1 - f) + seq[i + 1][1] * f; hold = 1 - pulse(t, .03, .06, .80, .84)
        if hold > .5: rope(p, S_)
        else: ho = pulse(t, .10, .16, .20, .28); m.hand(p, S_, q, A(-.9, -.7, -.35) * X_, along=unit(mix(A(.15, .75, .65), A(-.15, -1, .15), max(ho, pulse(t, .03, .10, .16, .24)))) * X_, palm=unit(mix(A(.65, .1, -.75), A(.5, 0, .8), ho)) * X_, curl=.75 - .55 * pulse(t, .585, .60, .72, .80))
        H0, oh = p.glob('hand' + S_); tip = oh + H0 @ ((h.d2 * A(-1, 1, 1) * .100 * k + A(.012, -.012, .030) * k) * X_); a, b = nest(p, S_, -.06), nest(p, O_, -.02)
        if t < .14: z_ = a
        elif t < .595: z_ = mix(a, tip, smooth(.14, .18, t))
        elif t < .70: f = (t - .595) / .105; H1 = go * k + A(.05, .09, .06) * X_; z_ = H1 * (1 - f) + b * f + A(0, .34, .0) * 4 * f * (1 - f)
        else: z_ = b + A(0, -.04, 0) * smooth(.70, .74, t)
        ore(p, z_, eul(TAU * (np.clip((t - .595) / .105, 0, 1) % 1.), .9 * wave(t, 5) * up_, 0)); return m.skirts(p)
    C.bake('work', work, 14.0); finish(h, 'npc_04', C)
