"""Chương 10, Đảo Avalon: Morwen, người đàn cho các vua đã khuất. Rất cao, không đoán được tuổi; tóc bạc tới gót, vương miện hình lược, áo lụa ánh trăng nhiều lớp, đàn hạc cong dây sáng, chân trần."""
from npc import *

SILVER, MOON, DUSK, HAIRC, SILK = 'c4ccd9', '9fb2d2', '4d4f7c', 'cfd5e0', 'e6e4ec'


def harp():
    """Đàn hạc cong: cán ở gốc (nắm tay trái), thân đàn chạy về -z. Trả về các khối."""
    wood, gold = C_('d9d3c6'), C_('c9b27a'); pil = curve([(0, -.37, -.040), (0, -.19, .004), (0, 0, 0), (0, .20, .006), (0, .40, -.030)], 16); neck = curve([(0, .40, -.030), (0, .455, -.085), (0, .385, -.180), (0, .400, -.270), (0, .425, -.335)], 14); bx = lambda z: -.37 + (-.04 - z) / .285 * .77
    q = [tube(pil, np.interp(np.linspace(0, 1, 16), [0, .5, 1], [.020, .0135, .017]), 9, stuff=WOOD, col=wood), tube(neck, np.stack([np.full(14, .012), np.interp(np.linspace(0, 1, 14), [0, .4, 1], [.024, .018, .020])], 1), 8, ref=(1, 0, 0), stuff=WOOD, col=wood)]
    z = np.linspace(-.030, -.332, 9); q.append(tube(np.stack([0 * z, bx(z), z], 1), np.stack([np.interp(np.linspace(0, 1, 9), [0, .2, 1], [.045, .050, .022]), np.linspace(.030, .018, 9)], 1), 10, ref=(1, 0, 0), stuff=WOOD, col=wood * .92))
    a = np.linspace(0, 5.2, 14); q.append(tube(np.stack([0 * a, .425 + np.sin(a) * .040 * (1 - a / 7), -.030 + .052 - np.cos(a) * .046 * (1 - a / 7)], 1), np.linspace(.013, .005, 14), 7, stuff=METAL, col=gold))
    for y in (-.13, .13): q.append(tube(ringpts(10, .0160, None, y) + A(0, 0, .004), .0040, 5, closed=True, stuff=METAL, col=gold))
    zz = np.linspace(-.070, -.300, 11); ny = np.interp(-zz, -neck[:, 2], neck[:, 1])
    for z_, y_ in zip(zz, ny): q += [tube([(0, y_, z_), (0, bx(z_) + .012, z_)], .0019, 4, stuff=GLOW, col=C_('a8e6ff'), glow=.85), lathe([(0, .006), (.006, .004), (.006, -.004), (0, -.006)], 6, stuff=METAL, col=gold).map(rot((0, 0, 1), PI / 2), (.013, y_, z_))]
    return join(q)


def npc_10():
    h = Human(2.02, fem=1., headk=.98, wide=.90, limb=.84, bust=.75, seed=311); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'dccfcb'; hd = J['head']; hk = h.hk; g = np.random.default_rng(10)
    face(h, dict(jaw=.86, chin=1.02, brow=.7, nose=1.06, nosew=.80, bridge=.35, cheek=1.12, thin=.35, age=.04, fem=1., eye=1.12, open=.78, iris='a9c6e8', haircol=HAIRC, browcol='a9adbb', browthick=.6, lips='a8808a', lip=1.05, mouthw=.92, long=1.06), SK, hollow=.3, mat='npc_10')
    cl = h.h['clay']
    # tóc: hai lớp dải dài từ đường ngôi xuống tận gót, năm chuỗi khớp sau lưng
    h.onhead(H.cap(h.h, H.fringe(.176, .094, .0), .006, 2200, C_(HAIRC) * .70)); XS = np.array([.20, .10, 0, -.10, -.20]); chs = []
    lev = lambda s_, x: [A(x * .85, up(1.47), -.135 * k), A(x * .95, up(1.20), -.175 * k), A(x * 1.05, up(.95), -.215 * k), A(x * 1.15, up(.62), -.255 * k), A(x * 1.28, up(.32), -.295 * k), A(x * 1.40, up(.075), -.330 * k)]
    for i, x in enumerate(XS): chs.append(h.sk.chain('hair%d_' % i, 'chest', lev(0, x * k), .03, stiff=.55, drag=.40, grav=.40, kind='cape'))
    for q in M.parts: q.w = np.pad(q.w, ((0, 0), (0, len(h.sk.names) - q.w.shape[1])))
    y0, y1 = up(1.47), up(.075)
    for lay, N in ((0, 27), (1, 24)):
        for j in range(N):
            a = (j + .5) / N * 2 - 1; a = a * 1.92 + g.normal() * .02; o = lambda e: np.stack([np.sin(a) * np.cos(e), np.sin(e), -np.cos(a) * np.cos(e)], 1); e = np.radians([80, 58, 34, 12]); O_ = o(e); c0 = A(0, .115, -.012); q = cl.hit(c0 + O_ * .30, -O_, .010 + .006 * lay); q[0, 0] = np.sign(a) * .004 + q[0, 0] * .3
            q = hd + q * hk; x = np.sin(a * .80) * .205 * k * g.uniform(.92, 1.06); nk = hd + A(np.sin(a) * .083, -.045, -.050 - .045 * np.cos(a * .7)) * hk; P = [*q, nk] + [e_ + A(g.normal() * .008, 0, .016 - .020 * lay - .030 * np.cos(x / k * 6) + g.normal() * .006) for e_ in lev(0, x)]; P[-1] = P[-1] + A(0, g.uniform(-.02, .14) * k, 0); n = 22; P = curve(P, n); t = np.linspace(0, 1, n); P[:, 0] += .010 * np.sin(t * 11 + j * 1.7) * smooth(.3, .6, t); r = np.interp(t, [0, .08, .3, .75, .93, 1], [.006, .0155, .021, .025, .017, .002]) * k
            s = tube(P, np.stack([r, r * .30], 1), 5, ref=np.stack([np.full(n, np.cos(a)), 0 * t, np.full(n, np.sin(a))], 1) + 1e-4, cap=False, stuff=HAIR); d = smooth(up(1.0), y1, s.v[:, 1])[:, None]; s.col = mix(C_(HAIRC) * g.uniform(.80, 1.08), C_('a7b8dc'), d * .7); dn = np.clip((y0 - s.v[:, 1]) / (y0 - y1), 0, 1); u = np.clip((.20 - s.v[:, 0] / k / (1 + .35 * dn)) / .10, 0, 3.999); i0 = u.astype(int); f = u - i0; wt = sum(along(h.sk, s, chs[i], dn, 'chest') * np.where(i0 == i, 1 - f, np.where(i0 == i - 1, f, 0))[:, None] for i in range(5)); wt = wt / np.maximum(wt.sum(1, keepdims=True), 1e-6); hw = np.zeros_like(wt); hw[:, h.sk.i('head')] = 1; m_ = smooth(hd[1] + .01, y0 + .01, s.v[:, 1])[:, None]; M.add(s, w=hw * (1 - m_) + wt * m_)
    # vương miện hình lược: vành ôm đầu và mười ba răng dựng đứng
    a = np.linspace(-1.30, 1.30, 13); b_ = np.linspace(-1.42, 1.42, 25); arc = lambda a_, y, gap: cl.hit(np.stack([np.sin(a_) * .30, 0 * a_ + y + .05 * np.cos(a_), .30 * np.cos(a_)], 1), -np.stack([np.sin(a_), 0 * a_, np.cos(a_)], 1), gap); B = arc(b_, .150, .016); cr = [tube(B, np.tile([.0045, .011], (25, 1)), 6, ref=(0, 1, 0), shape=SQ, stuff=METAL, col=C_('d5dbe6')), tube(B + A(0, .016, 0), .0028, 5, stuff=METAL, col=C_('c9b27a'))]; R_ = arc(a, .158, .016)
    for i, (p_, w) in enumerate(zip(R_, a)): L = .070 + .085 * np.cos(w * .95) ** 1.5; d = unit(A(np.sin(w) * .42, 1, -.10 + .10 * np.cos(w))); cr += [tube([p_, p_ + d * L * .5, p_ + d * L], np.array([[.0062, .0040], [.0052, .0034], [.0014, .0012]]), 5, stuff=METAL, col=C_('d5dbe6'))]; cr += [lathe([(0, .009), (.0075, .004), (.0075, -.004), (0, -.009)], 7, stuff=GLOW if i % 3 == 0 else STONE, col=C_('b9ecff'), glow=.6 if i % 3 == 0 else 0).map(None, p_ + d * (L + .004))] if i % 2 == 0 else []
    h.onhead(join(cr))
    # chân trần: bàn chân có năm ngón
    F, T = J['foot'], J['toe']; c = Clay(F + A(-.09, -F[1] - .01, -.11), F + A(.10, .16, .25), .0042); z_ = k * h.limb; c.path([F + A(0, .14, 0), F + A(0, .02, -.004), F + A(.002, -.030, .050) * k, F + A(.004, -.052, .115) * k], np.array([.040, .036, .032, .024]) * z_, .03); c.ball(F + A(0, -.045, -.022) * k, A(.032, .036, .036) * k, .025); c.ball(F + A(.004, -.060, .110) * k, A(.040, .018, .036) * k, .02)
    for i in range(5): x = (-.030 + .0165 * i) * k; c.path([F + A(x, -.062 * k, .130 * k), F + A(x * 1.12, -.066 * k, (.172 - .0055 * i ** 1.3) * k)], [.0115 * k - .0009 * i, (.0125 if i == 0 else .0085) * k], .005)
    s = c.part(1900, stuff=SKIN, col=C_(SK)); M.add(s, ['shinL', 'footL', 'toeL'], mirror=True, eps=.02); M.add(tube(ringpts(18, .042 * z_ + .004) + F + A(0, .055, 0), .0035, 5, closed=True, stuff=METAL, col=C_('d5dbe6')), 'shinL', mirror=True)
    # áo: thân lụa bạc, váy trong màu hoàng hôn, hai lớp lụa ngoài hé ở trước, gấu trước nhấc lên để lộ chân
    with fine(.8): sh = h.shirt(.008, .60, .012, .60, col=SILVER, amp=.8, tris=8200, open_neck=1.45)
    fr = lambda Q: .060 * k * np.exp(-(np.minimum(Q, TAU - Q) / .7) ** 2)
    s, _ = h.skirt(up(1.04), up(.055), .120, 11, .016, DUSK, grow=.014, rows=16, cols=56, trim='8b93c4', trimw=.05, thick=.005, edgefn=fr)
    s, G = h.skirt(up(1.06), up(.10), .165, 10, .022, SILVER, grow=.030, a0=.34, a1=TAU - .34, rows=16, cols=60, trim=MOON, trimw=.07, thick=.005); d = smooth(up(.75), up(.10), s.v[:, 1])[:, None]; s.col = mix(s.col, C_(MOON), d * .55)
    s, G2 = h.skirt(up(1.07), up(.62), .185, 10, .022, SILK, grow=.050, a0=.52, a1=TAU - .52, rows=9, cols=50, trim='c9b27a', trimw=.05, thick=.004, edgefn=lambda Q: -.10 * k * np.cos(Q) * 1.)
    b, p, n = h.band(sh.core, up(1.065), .042, .007, DUSK, ['hips', 'spine'], lift=.022); h.buckle(p[0], n[0], .026, C_('d5dbe6'), 'hips', round_=True)
    for s_, L in ((.022, .52), (-.022, .60)): q = p[0] + n[0] * .020; nm = 'sash' + ('a' if s_ > 0 else 'b'); dangle(h, nm, 'hips', q + A(s_, -.02, 0), (0, -.4, .02), .6, .4, .7); y = np.linspace(0, L, 9); X_, Y_ = np.meshgrid(np.linspace(-.016, .016, 4), y); Gs = np.stack([X_ + .006 * np.sin(Y_ * 12), -Y_, .014 + .10 * Y_ * .6 + .006 * np.sin(X_ * 90 + Y_ * 8)], -1); put(h, sheet(Gs, .003, (0, 0, 1), stuff=CLOTH, col=C_('8b93c4')), nm, None, q + A(s_, -.02, 0))
    # tay áo loe rủ dài từ khuỷu
    X = frame(h.d2); e = circ(26); L = np.linalg.norm(J['hand'] - J['fore']); rows = []
    for t in np.linspace(-.25, .86, 9): v = max(t, 0); r = (.052 + .070 * v ** 1.4) * k; o = X[:, 0] * np.cos(e)[:, None] + X[:, 1] * np.sin(e)[:, None]; low = np.clip(-o[:, 1], 0, 1)[:, None]; rows.append(J['fore'] + h.d2 * L * t + o * r + A(0, -1, 0) * low * (.20 * v ** 1.6 * k) + o * .006 * np.sin(e * 6)[:, None] * v)
    Gs = np.stack(rows); s = sheet(np.concatenate([Gs, Gs[:, :1]], 1), .004, None, stuff=CLOTH, col=C_(SILVER)); t = ((s.v - J['fore']) @ h.d2) / L; s.col = mix(s.col, C_(MOON), smooth(.2, .8, t)[:, None] * .7); M.add(s, ['armL', 'foreL'], mirror=True, eps=.03); h.hands(skin=SK, tris=2700)
    # khăn lụa quấn vai cài ghim trăng
    a = circ(40); rows = [np.stack([np.sin(a) * rx * k, np.full(40, up(y)) - .035 * k * np.maximum(np.cos(a), 0) * v, (-.012 + np.cos(a) * rz) * k], 1) for y, rx, rz, v in ((1.475, .080, .078, 0), (1.455, .125, .095, .6), (1.420, .180, .115, 1.5), (1.365, .215, .130, 2.4))]; Gs = np.stack(rows); 
    for _ in range(4): sd_ = sh.core.at(Gs.reshape(-1, 3)).reshape(Gs.shape[:2]); nn = sh.core.slope(Gs.reshape(-1, 3)).reshape(Gs.shape); Gs = Gs + nn * np.maximum(.022 - sd_, 0)[..., None]
    Gs = np.stack([curve(Gs[:, i], 10) for i in range(40)], 1)
    for _ in range(3): sd_ = sh.core.at(Gs.reshape(-1, 3)).reshape(Gs.shape[:2]); nn = sh.core.slope(Gs.reshape(-1, 3)).reshape(Gs.shape); Gs = Gs + nn * np.maximum(.020 - sd_, 0)[..., None]
    M.add(sheet(np.concatenate([Gs, Gs[:, :1]], 1), .004, (0, 1, 0), stuff=CLOTH, col=C_(SILK)), ['chest', 'neck', 'claviL', 'claviR'], eps=.05)
    q = sh.core.hit(A(0, up(1.355), .5)[None], A(0, 0, -1), .020)[0]; a = np.linspace(.6, 5.7, 14); put(h, [tube(np.stack([np.cos(a) * .020, np.sin(a) * .020, 0 * a], 1), np.interp(a, [.6, 3.1, 5.7], [.0015, .0055, .0015]), 6, stuff=METAL, col=C_('d5dbe6'))], 'chest', rot((0, 0, 1), PI / 2), q)
    h.held(harp(), side='L'); h.sk.meta['lights'] = [dict(bone='itemL', off=[0, .1, 0], col='9fdcff', range=2.8, power=.5)]

    m = Mover(h, .04, dict(feet=((.010, .055), (.015, -.045)), shift=.018, hipr=.030, turn=.05, tilt=-.03)); C = hop(h, dict(cuoi=.25)); AT, FR = A(.265, 1.120, .335), A(1, 0, .30)

    def hold(p, at=AT, lean=0.):
        m.grip(p, 'L', at, unit(A(-.06 + lean, 1, -.05)), FR, elbow=(.8, -.75, -.4)); G, o = p.glob('itemL'); return lambda x, y, z: (o + G @ (np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]) @ A(x, y, z))) / k
    PL = dict(along=A(.80, .25, .15), palm=A(.15, .05, -1))
    def string(at_, y, z, off): q = at_(0, y, z); return q + A(-.105, -.030, off)

    def arms(p, t, mode):
        b = .004 * wave(t, 2 if mode == 'walk' else 1); at_ = hold(p, AT + A(0, b, 0), .02 * wave(t, 1))
        if mode == 'walk': m.swing(p, t, 0, .6, 'R'); return
        if mode == 'talk': w = wave(t, 1) * .5 + .5; m.hand(p, 'R', (-.30 - .05 * wave(t, 2), 1.06 + .13 * w, .30), (-.8, -.7, -.5), along=(-.30, .25 + .25 * wave(t, 1), .85), palm=(.35, .85, .1), curl=.22); return
        s = pulse(t, .30, .42, .55, .72); m.hand(p, 'R', mix(A(-.14, 1.00, .26), string(at_, .10 - .12 * smooth(.40, .56, t), -.20, .060), s), (-.9, -.7, -.3), along=mix(A(.72, .12, .45), PL['along'], s), palm=mix(A(.1, -.35, -1), PL['palm'], s), curl=.38 + .25 * pulse(t, .42, .46, .52, .58))
    common(m, C, arms, None, dict(stride=.60, lift=.050, bob=.012, sway=.026, lean=.0, twist=.10), wspeed=1.0, secs=7.0)

    def work(t):
        """Gảy tám nốt lên rồi xuống, dừng nghiêng đầu nghe tiếng vọng, đặt cả bàn tay lên dây cho im, rồi buông."""
        play = pulse(t, .02, .08, .47, .54); hear = pulse(t, .46, .55, .68, .75); still = pulse(t, .68, .76, .88, .97); u = np.clip((t - .08) / .39, 0, 1); beat = np.sin(PI * 9 * u) ** 2 * play; b = wave(t, 2)
        p = m.pose(); m.trunk(p, .04 * play - .03 * hear + .07 * still + .006 * b, .05 * np.sin(TAU * u) * play + .10 * hear, .03 * np.sin(TAU * u) * play, (.018 - .02 * hear, -.006 - .003 * b, 0), 0, 0, .030 * (1 - hear), (.14 * play - .06 * hear + .24 * still, .18 * play - .28 * hear + .10 * still, -.05 * play + .24 * hear)); m.leg(p, 'L', .010, .055, yaw=.20); m.leg(p, 'R', .015, -.045, yaw=.28); at_ = hold(p, AT + A(0, .004 * b, 0), .03 * play)
        z = -.10 - .16 * (.5 - .5 * np.cos(TAU * u)); pl = string(at_, .16 - .22 * (.5 - .5 * np.cos(TAU * u * 1.)) + .14 * (.5 - .5 * np.cos(TAU * u)), z, .060) + A(-.018, .0, .022) * beat; ear = A(-.30, 1.36, .27); st = string(at_, .10, -.19, .038) + A(.02, 0, 0); rest = A(-.14, 1.00, .26)
        goal = mix(mix(mix(rest, pl, play), ear, hear), st, still); al = mix(mix(mix(A(.72, .12, .45), PL['along'], play), A(-.15, .95, .30), hear), A(.85, .25, .05), still); pa = mix(mix(mix(A(.1, -.35, -1), PL['palm'], play), A(.80, .1, .35), hear), A(.05, .05, -1), still)
        m.hand(p, 'R', goal, (-.9, -.7, -.3), along=unit(al), palm=unit(pa), curl=.36 + .34 * beat - .16 * hear - .26 * still); return m.skirts(p)
    C.bake('work', work, 13.0); finish(h, 'npc_10', C)
