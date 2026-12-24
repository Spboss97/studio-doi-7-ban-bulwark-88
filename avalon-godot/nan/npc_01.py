"""Chương 1, Làng Tro: Wenna, người sàng tro. Bà mang trên lưng cái ghế cháy và nồi niêu nhặt được, sàng từng rổ tro còn lửa để tìm mảnh chuông làng và đồ của hàng xóm."""
from npc import *

ASH, SOOT = '8f877d', '2b2725'


def chair():
    """Cái ghế gỗ cháy dở, úp ngược: mặt ghế ở 0, bốn chân chỉ lên trời, lưng ghế chúc xuống phía sau."""
    q = []; w = hexc('6d4a2e'); burn = lambda p, y0, y1: setattr(p, 'col', mix(p.col, hexc('191615'), (smooth(y0, y1, p.v[:, 1] + .03 * (noise(p.v, 40) - .5)) * .96)[:, None])) or p
    for i in range(4): q.append(burn(box((-.129 + i * .086, 0, 0), (.080, .020, .34 - .015 * (i % 2)), None, .004, stuff=WOOD, col=w * (.92 + .07 * (i % 3))), .1, .2))
    for x, z, L in ((-.145, -.145, .40), (.145, -.145, .43), (-.145, .145, .21), (.145, .145, .39)): q.append(burn(tube([[x, -.01, z], [x * 1.03, L * .5, z * 1.03], [x * 1.08, L, z * 1.08]], [.0170, .0155, .0125 if L > .3 else .0085], 7, n=5, stuff=WOOD, col=w), .10, .30 if L > .3 else .20))
    for y, z in ((.15, -.147), (.19, 0)): q.append(burn(tube([[-.15, y, z], [.15, y, z]] if z else [[.148, y, -.15], [.148, y, .15]], .009, 6, stuff=WOOD, col=w * .9), .08, .3))
    for x in (-.145, .145): q.append(tube([[x, .01, -.155], [x, -.20, -.180], [x * .97, -.40, -.215]], .015, 7, n=5, stuff=WOOD, col=w))
    for y in (-.16, -.27, -.375): q.append(box((0, y, -.175 - .04 * (-y / .4)), (.30, .050, .014), rot((1, 0, 0), -.09), .004, stuff=WOOD, col=w * .95))
    return join(q)


def pot():
    """Nồi gang ám khói có quai."""
    m = IRON * .52; a = np.linspace(-PI / 2, PI / 2, 12); q = [lathe([(0, -.165), (.050, -.162), (.082, -.135), (.092, -.095), (.086, -.055), (.078, -.045), (.092, -.038), (.092, -.030), (.074, -.034), (.074, -.06), (0, -.12)], 18, stuff=METAL, col=m), tube(np.stack([np.sin(a) * .090, -.045 + np.cos(a) * .058, 0 * a], 1), .0045, 5, stuff=METAL, col=m * 1.1)]
    return smear(join(q), ASH, .5, 18.)


def sieve():
    """Cái sàng: vành gỗ, lưới sắt, đống tro còn than đỏ và mấy món tìm được. Tâm ở mặt lưới."""
    R = .205; q = [lathe([(R, -.026), (R + .011, -.026), (R + .011, .056), (R, .056), (R, -.026)], 36, stuff=WOOD, col=hexc('9a7142'), edge=.15), lathe([(R + .011, .008), (R + .0165, .008), (R + .0165, .030), (R + .011, .030)], 36, stuff=WOOD, col=hexc('6f4d2b'))]
    for i in range(13):
        x = (i - 6) * .031; L = np.sqrt(R * R - x * x); q += [tube([[x, -.004, -L], [x, -.004, L]], .0022, 3, cap=False, stuff=METAL, col=IRON * .6), tube([[-L, -.007, x], [L, -.007, x]], .0022, 3, cap=False, stuff=METAL, col=IRON * .6)]
    n, m = 26, 9; a = np.append(circ(n), 0); t = np.linspace(0, 1, m); T, Q = np.meshgrid(t, a, indexing='ij'); X, Z = np.sin(Q) * T * R * .93, np.cos(Q) * T * R * .93; P = np.stack([X, 0 * X, Z], -1); hgt = .036 * (1 - T ** 2.2) * (.65 + .7 * fbm(P + 2, 15)) + .006 * (noise(P, 55) - .5) * (1 - T); P[..., 1] = hgt; ash = sheet(P, .003, (0, 1, 0), stuff=CLOTH, col=hexc('8d857b'), hem=False); ash.col = mix(ash.col, hexc('4a423c'), (smooth(.45, .7, fbm(ash.v, 24)) * .8)[:, None]); hot = smooth(.60, .74, fbm(ash.v + 5, 20)) * smooth(.95, .5, np.hypot(ash.v[:, 0], ash.v[:, 2]) / R); ash.col = mix(ash.col, hexc('ff7a26'), (hot * .75)[:, None]); ash.glow = hot * .10; q.append(ash)
    g = np.random.default_rng(5)
    for i in range(9): b = g.uniform(0, TAU); r = R * g.uniform(.15, .75); q.append(crystal((np.sin(b) * r, .020, np.cos(b) * r), unit(g.normal(size=3) + A(0, .8, 0)), g.uniform(.022, .038), g.uniform(.008, .013), 5, i, stuff=GLOW if i % 3 else CLOTH, col=hexc('ff6a1c') if i % 3 else hexc('231f1d'), glow=.22 if i % 3 else 0.))
    q += [key(.05, BRASS).map(rot((0, 1, 0), .7) @ rot((1, 0, 0), 1.45), (.085, .032, .060)), lathe([(0, .004), (.014, .006), (.018, .010), (.016, .011), (0, .006)], 9, stuff=METAL, col=STEEL).map(rot((1, 0, 0), .3), (-.10, .026, -.05)), tube([[-.10, .034, -.05], [-.03, .046, -.095]], .0032, 5, stuff=METAL, col=STEEL)]
    return join(q)


def shard():
    """Mảnh vỡ của chuông làng: đồng đúc, vành dày, còn một nét khắc."""
    a = np.linspace(-.5, .5, 7); y = np.array([0, .018, .045, .075, .10]); w = np.array([1, .98, .88, .70, .30]); G = np.stack([np.stack([np.sin(a * k + .08 * np.sin(j * 2.)) * .085, np.full(7, yy) + .006 * np.sin(a * 9 + j), np.cos(a * k) * .085 - .085], 1) for j, (yy, k) in enumerate(zip(y, w))]); return join([sheet(G, .007, (0, 0, 1), stuff=METAL, col=hexc('c98f3e')), tube(G[0] + A(0, .002, 0), .0062, 6, stuff=METAL, col=hexc('dba24c')), tube(G[2] + A(0, 0, .004), .0018, 4, stuff=METAL, col=hexc('6d4a1d'))])


def npc_01():
    h = Human(1.66, fem=.85, headk=1.14, wide=1.05, belly=.10, limb=1.0, bust=.80, seed=201); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'cd9673'
    face(h, dict(jaw=.98, chin=.94, long=.94, brow=.52, nose=.96, nosew=.98, cheek=1.12, age=.24, fem=1., thin=0., fat=.20, eye=1.22, open=.98, iris='71834f', haircol='7a3a20', browcol='63301c', browthick=1.0, browtilt=-.002, lips='9e463e', lipc=1., lip=1.05, mouthw=1.22, smile=1.9, ruddy=1.4, dirt=.30), SK, mat='npc_01')
    st = tube([[.078, .262, -.085], [0, .222, -.112], [-.080, .180, -.142]], [.0045, .0060, .0050], 6, n=5, stuff=WOOD, col=hexc('3a2a20')); bun(h, '6b2f1a', '98502c', at=(0, .216, -.112), n=(96, 62), wide=.0112, wild=.13, front=19, strands=14, seed=4, ash=(ASH, .42, 22., .40, .62, 1.), stick=st)
    browband(h, .150, .030, .0115, col='3d6a6e', knot=2.55); [smear(q, ASH, .35, 30.) for q in last(h, 4)]
    # quần, ủng, sơ mi xắn tay, áo chẽn len đỏ gạch, váy vén một bên, tạp dề da cháy xém
    dusty = lambda v: smooth(up(.60), .02, v[:, 1]); h.trousers(col='3f3a3c', low=.22, tris=4200); smear(last(h)[0], ASH, .8, 16., .35, .6, by=dusty); s0 = len(M.parts); h.boots(.30, '4a3526', straps=2, buckle=IRON, grow=.017); [smear(q, ASH, .85, 18., .34, .62, by=lambda v: smooth(.34, .02, v[:, 1])) for q in M.parts[s0:s0 + 2]]
    sh = h.shirt(.011, .30, .020, .92, col='a8997f', amp=1.25, open_neck=1.452, tris=7600); smear(last(h)[0], SOOT, .55, 11., .45, .70); smear(last(h)[0], ASH, .4, 17., seed=4.); cuffroll(h, .30, .058, 'ab9c82'); cuffroll(h, .25, .062, '9a8b72', .010, .016)
    bo = vest(h, .019, '86402a', neck=(.105, 1.475, .105), tris=4600); smear(last(h)[0], SOOT, .45, 12.)
    h.skirt(up(1.02), up(.40), .150, 9, .020, '4c4240', grow=.018, rows=16, cols=66, trim='332c2b', trimw=.06, edgefn=lambda Q: .13 * np.exp(-((Q - 1.25) / .55) ** 2) * k); smear(last(h)[0], ASH, .75, 11., .36, .62, by=lambda v: smooth(up(.95), up(.42), v[:, 1]))
    ap, G = h.skirt(up(1.035), up(.44), .135, 4, .010, '7a5a3a', grow=.042, a0=-.82, a1=.82, cols=30, rows=16, stuff=LEATHER, thick=.007, edgefn=lambda Q: .035 * np.sin(Q * 9 + 1) + .030 * np.sin(Q * 17)); smear(ap, '1c1715', 1., 17., .42, .56, by=lambda v: smooth(up(.60), up(.46), v[:, 1])); smear(ap, ASH, .5, 13., seed=3.)
    b, p, n = h.band(bo, up(1.035), .042, .007, '3a281c', ['hips', 'spine'], lift=.016); h.buckle(p[2], n[2], .024, IRON, 'hips'); h.pouch(p[29], n[29], (.085, .095, .05), '6b4b30')
    q = bo.core.hit(A(0, up(1.10), .4)[None], A(0, 0, -1), .004)[0]
    for i in range(4):
        y0 = up(1.36 - i * .055)
        for g_ in (1, -1): e = bo.core.hit(np.array([[g_ * .020, y0, .4], [-g_ * .020, y0 - .034, .4]]), A(0, 0, -1), .003); M.add(tube(np.linspace(e[0], e[1], 4), .0024, 5, stuff=LEATHER, col=hexc('d3b98a')), h.TR)
    # khăn che mũi miệng kéo xuống cổ
    a = circ(34); P = np.stack([np.sin(a) * .080, up(1.462) / k - .022 * np.cos(a), -.010 + np.cos(a) * .082], 1) * k; M.add(tube(P, np.tile([.014, .022], (34, 1)) * k, 9, closed=True, ref=P - P.mean(0), stuff=CLOTH, col=hexc('a67c38'), shape=lambda b: 1 + .13 * np.sin(4 * b)), ['chest', 'neck'], eps=.03); smear(last(h)[0], SOOT, .6, 24.)
    u = np.linspace(-1, 1, 11); r = np.linspace(0, 1, 7); Gs = np.array([[A(x * (.098 * (1 - t) ** .85 + .004) * k, up(1.474 - .165 * t - .012 * x * x), .3) for x in u] for t in r]); Gb = h.trunk.hit(Gs.reshape(-1, 3), A(0, 0, -1), .030).reshape(7, 11, 3); Gb[..., 2] += (-.016 * np.exp(-r * 14)[:, None] + .008 * (1 - r)[:, None] + .004 * np.sin(u * 7)[None]); s = sheet(Gb, .004, (0, .2, 1), stuff=CLOTH, col=hexc('a67c38')); smear(s, SOOT, .7, 26., .38, .6); M.add(s, ['chest', 'neck'], eps=.03)
    dirty = (SOOT, .75, 15., .30, .62); forearms(h, SK, dirty); h.hands(skin=SK, tris=2700)
    for q in last(h, 2): smear(q, SOOT, .85, 30., .26, .60)
    # chùm chìa khoá của những ngôi nhà không còn
    i = 34; at = p[i] + n[i] * .024 + A(0, -.012, 0); dangle(h, 'keys', 'hips', at, (0, -.14, 0)); a = circ(16); ks = [tube(np.stack([np.sin(a) * .036, np.cos(a) * .036 - .036, 0 * a], 1), .0034, 5, closed=True, stuff=METAL, col=IRON)]; g = np.random.default_rng(3)
    for j in range(8): b_ = (j - 3.5) * .24; ks.append(key(g.uniform(.055, .090), [IRON, BRASS * .8, STEEL * .7][j % 3], j).map(rot((0, 0, 1), b_ * .55) @ rot((0, 1, 0), g.uniform(-.7, .7)), (np.sin(b_) * .036, -.036 - np.cos(b_) * .036 + .004, .003 * (j % 3))))
    put(h, ks, 'keys', frame(n[i] * [1, 0, 1]), at)
    # gùi: nồi, chăn cuộn, muôi, và cái ghế cháy
    y0, y1 = up(.94), up(1.40); m = 13; t = np.linspace(0, 1, m); B = [(y0 + (y1 - y0) * e, .150 + .045 * e, .100 + .035 * e, 0, -.285 * k - .03 * e) for e in t]; ge = weave(B, 34, .0105, 15, '94703f', sq=3.2, rim=.013); [smear(q, SOOT, .35, 9.) for q in ge]; put(h, ge, 'chest')
    ce = A(.0, y1 + .060, -.355 * k); put(h, chair(), 'chest', rot((0, 0, 1), -.20) @ rot((1, 0, 0), -.10) @ rot((0, 1, 0), .16), ce + A(-.035, .035, -.010))
    s_ = np.linspace(-1, 1, 12); ro = [tube(np.stack([s_ * .185, .010 * np.cos(s_ * 2), 0 * s_], 1), .060 * (1 + .05 * np.sin(s_ * 14)), 12, stuff=CLOTH, col=hexc('b9a789'))]; ro[0].col = mix(ro[0].col, hexc('3d6a6e'), (np.sin(ro[0].v[:, 0] * 95) > .35).astype(float)[:, None] * .9); smear(ro[0], SOOT, .8, 13., .45, .6, by=lambda v: smooth(-.05, .16, v[:, 0]))
    for sg in (-1, 1): e = np.linspace(0, 9, 22); ro.append(tube(np.stack([np.full(22, sg * .186), np.cos(e) * .056 * e / 9, np.sin(e) * .056 * e / 9], 1), .0035, 3, stuff=CLOTH, col=hexc('75675a')))
    put(h, ro, 'chest', rot((0, 0, 1), .10), A(.0, y1 + .030, -.215 * k))
    put(h, [tube([[0, 0, 0], [0, .30, 0]], .0065, 5, stuff=WOOD, col=hexc('7a5a38')), lathe([(0, -.03), (.022, -.02), (.030, 0), (.028, .004), (0, -.012)], 10, stuff=WOOD, col=hexc('7a5a38')).map(rot((1, 0, 0), PI / 2 - .2), (0, .32, .02))], 'chest', rot((0, 0, 1), -.35) @ rot((1, 0, 0), -.10), A(.135, y1 - .06, -.36 * k))
    at = A(-.215, y1 - .015, -.30 * k); dangle(h, 'pot', 'chest', at, (0, -.12, 0), .8, .3, .7); put(h, pot(), 'pot', rot((0, 1, 0), 1.3), at + A(-.030, .008, 0)); put(h, tube([at + A(.045, .012, 0), at + A(.0, .020, 0), at + A(-.032, .010, 0)], .0045, 5, n=6, stuff=METAL, col=IRON * .6), 'chest')
    for g_ in (1, -1): h.strap(bo.core, [(g_ * .11, up(1.38), -.13), (g_ * .108, up(1.445), .0), (g_ * .112, up(1.36), .11), (g_ * .135, up(1.20), .12), (g_ * .155, up(1.08), .02), (g_ * .12, up(1.05), -.12)], .022, '4a3322', h.TR, lift=.008, n=24)
    # sàng tro nằm ở một khớp riêng, đi theo tay trái; mảnh chuông nằm trong sàng, đi theo sàng
    at = J['hand'] + A(.26, .06, .10); h.sk.add('sieve', 'handL', at); put(h, sieve(), 'sieve', None, at); sp = at + A(-.055, .036, .035); h.sk.add('shard', 'sieve', sp); put(h, shard(), 'shard', rot((1, 0, 0), -1.2), sp); h.sk.meta['lights'] = [dict(bone='sieve', off=[0, .10, 0], col='ff8a3a', range=2.2, power=.40)]

    m = Mover(h, .07, dict(hipr=-.05, shift=.022, feet=((.02, .05), (.03, -.04)), nod=.02)); C = hop(h, dict(cuoi=.2)); R0 = .216

    def hold(p, c, tilt=(0, 0), hands=('L',), at_=None):
        """Sàng ở c (tính theo cỡ người), tay nắm vành. tilt: nghiêng ra trước, nghiêng sang bên."""
        S = eul(tilt[0], 0, tilt[1]); c = A(*c); r = R0 / k
        for s_ in hands:
            g_ = 1 if s_ == 'L' else -1; d = unit(A(g_ * 1., 0, .10) if at_ is None else A(*at_)); w = c + S @ (d * (r + .062)) + A(0, -.040, -.035); m.hand(p, s_, w, (g_ * .9, -.55, -.7), along=S @ unit(A(-g_ * .50, .18, .85) if at_ is None else A(.42, .15, .90)), palm=S @ (-d + A(0, .55, 0)), curl=.95)
        G, o = p.glob('handL'); p.R['sieve'] = G.T @ S; p.t['sieve'] = G.T @ (c * k - o) - h.sk.off('sieve'); p.R['shard'] = np.eye(3); p.t['shard'] = np.zeros(3)

    def arms(p, t, mode):
        b = .004 * wave(t, 2 if mode == 'walk' else 1); hold(p, (.075, 1.035 + b, .415), (.03 * wave(t, 1, .2) + .04, -.05)); b_ = p.glob('armR')[1] / k
        if mode == 'walk': m.swing(p, t, 0, .85, 'R')
        elif mode == 'talk': q = wave(t, 1) * .5 + .5; m.hand(p, 'R', (-.27 - .05 * wave(t, 2), 1.06 + .13 * q, .30 + .03 * wave(t, 3)), (-.7, -.8, -.6), along=(-.35, .2 + .3 * wave(t, 2), .8), palm=(.3, .85, .1), curl=.35)
        else:      # đứng yên thì có lúc đưa cổ tay lên quệt trán
            w = pulse(t, .38, .50, .66, .80); r_ = b_ + A(-.105, -.470, .060); m.hand(p, 'R', r_ * (1 - w) + A(-.115 + .05 * wave(t, 5) * w, 1.585, .165) * w + A(-.10, 0, .16) * np.sin(PI * w), (-.8, -.6 + .3 * w, -.5), along=unit(A(-.12, -.85, .30) * (1 - w) + A(.75, .35, .25) * w), palm=unit(A(.9, 0, -.2) * (1 - w) + A(.2, -.5, -.8) * w), curl=.42 + .3 * w)
    common(m, C, arms, None, dict(stride=.52, lift=.065, lean=.07), wspeed=1.10, secs=5.2)

    def work(t):
        """Sàng qua sàng lại, cúi xem, nhặt một mảnh lên soi, không phải mảnh cần tìm thì đặt lại."""
        s_ = pulse(t, .01, .06, .36, .43); q = np.sin(TAU * t * 14) * s_; q2 = np.sin(TAU * t * 14 + 1.2) * s_; look = pulse(t, .40, .50, .90, .99); lift = pulse(t, .55, .67, .78, .90); dip = pulse(t, .47, .54, .57, .64) + pulse(t, .83, .89, .90, .96)
        p = m.pose(); m.trunk(p, .14 + .10 * look * (1 - lift) + .02 * q2, .06 * q - .06 * lift, -.02 * q, (-.018 * q, -.03 - .012 * abs(q) - .02 * look, -.01), .06, -.05 * q, .02 * q, (.20 + .20 * look - .20 * lift, -.05 * q - .34 * lift, .08 * lift)); m.leg(p, 'L', .05, .07, yaw=.25); m.leg(p, 'R', .05, -.06, yaw=.35)
        c = A(.050 * q, 1.045 + .012 * q2 - .02 * look, .428 + .022 * q2 - .035 * look); both = 1 - smooth(.44, .50, t) * (1 - smooth(.93, .985, t)); hold(p, c, (.05 * q2 + .16 * look * (1 - lift), .05 * q), 'LR'); G = p.glob('sieve')
        if both < 1:      # tay phải rời vành: thò vào tro, nhặt, đưa lên mắt, đặt xuống
            wr = c + A(-R0 / k - .062, -.040, -.035); s0 = (G[1] + G[0] @ h.sk.off('shard')) / k; inn = s0 + A(-.070, .095, -.045); hi = A(-.235, 1.265, .335); w1 = smooth(.55, .67, t) * (1 - smooth(.78, .90, t)); g_ = mix(inn, hi, w1); f = mix(wr, g_, 1 - both) + A(-.02, .10, 0) * np.sin(PI * (1 - both)); al = unit(mix(A(.50, .18, .85), mix(A(.45, -.70, .45), A(.35, .75, .35), w1), 1 - both)); pa = unit(mix(A(1, .55, 0), mix(A(.3, -.4, -.8), A(.75, .1, -.75), w1), 1 - both)); m.hand(p, 'R', f, (-.9, -.45, -.6), along=al, palm=pa, curl=.80)
            if lift > 0: H0, o = p.glob('handR'); tip = o + H0 @ (h.d2 * A(-1, 1, 1) * .105 * k + A(.0, -.01, .045) * k); aim_p = mix(G[1] + G[0] @ h.sk.off('shard'), tip, smooth(0, .25, lift)); p.t['shard'] = G[0].T @ (aim_p - G[1]) - h.sk.off('shard'); p.R['shard'] = G[0].T @ eul(-.2, .9 * wave(t, 6) * smooth(.6, 1, lift), .1) @ eul(1.2 * smooth(0, .5, lift), 0, 0)
        return m.skirts(p)
    C.bake('work', work, 6.4); finish(h, 'npc_01', C)
