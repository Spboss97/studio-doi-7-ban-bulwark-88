"""Sư Cõng Chuông Nứt: người còng gập dưới quả chuông đồng to bằng thân, treo trong khung gỗ buộc thừng vào vai. Mặt nạ không miệng bị khâu ngang, mười ngọn nến chảy sáp trên vai, dùi chuông làm gậy."""
from tinh_anh import *
from beasts_men import hood, robe
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
BR = .50      # bán kính miệng chuông (mét)


def bell():
    """Chuông treo từ gốc 0 xuống: quai rồng, vai tròn, bốn núm, chữ mòn, một vết nứt sáng chạy từ miệng lên."""
    m = dict(stuff=METAL, slot=3); pr = [(0, -.02), (.10, -.025), (.22, -.05), (.30, -.10), (.335, -.18), (.350, -.34), (.365, -.52), (.395, -.70), (.445, -.86), (BR, -.96), (BR + .012, -1.00), (BR - .03, -1.01), (.42, -.92), (.36, -.70), (.32, -.40), (.29, -.16), (0, -.08)]; b = lathe(pr[::-1], 44, edge=.2, **m); g = np.random.default_rng(6)
    v = b.v; an = np.arctan2(v[:, 0], v[:, 2]); y = v[:, 1]; b.col = b.col * (.60 + .62 * fbm(v + 3, 7.))[:, None]; gr = smooth(.42, .66, fbm(v + 9, 5.))[:, None] * .6; b.col = b.col * (1 - gr) + b.col.mean() * A(.55, 1.0, .85) * gr      # rỉ xanh
    q = [b]; ring = lambda y_, r, t=.016: tube(lathe_ring(r, y_, 40, 1., 1.), t, 7, closed=True, edge=.35, **m); R = lambda y_: np.interp(-y_, [.05, .10, .18, .34, .52, .70, .86, .96, 1.0], [.22, .30, .335, .350, .365, .395, .445, BR, BR + .012]); q += [ring(y_, R(y_) + .006, t) for y_, t in ((-.15, .012), (-.20, .018), (-.55, .014), (-.60, .014), (-.90, .018), (-.985, .024))]
    for i in range(28):      # chữ khắc: mỗi chữ vài nét
        a = i / 28 * TAU + .11; row = -.28 - .10 * (i % 3) * .9; o = A(np.sin(a), 0, np.cos(a)); t_ = A(np.cos(a), 0, -np.sin(a)); c = o * (R(row) + .004) + Y * row
        if abs((a + PI) % TAU - PI - (PI - .35)) < .25: continue
        for j in range(3): d = [t_, Y, unit(t_ + Y * (1 if g.random() < .5 else -1))][j]; p0 = c + (t_ * g.uniform(-.016, .016) + Y * g.uniform(-.026, .026)); q.append(tube([p0 - d * .024, p0 + d * .024], .0052, 4, col=(.55, .55, .5), **m))
    for i in range(12): a = i / 12 * TAU; q.append(orb_(A(np.sin(a) * .345, -.245, np.cos(a) * .345), .019, 7, col=(1.15,) * 3, edge=.3, **m))
    u = np.linspace(0, PI, 13); q += [tube(np.stack([np.cos(u) * .105 * c + 0, np.sin(u) * .125 - .035, np.cos(u) * .105 * s_], 1), .028, 8, edge=.3, **m) for c, s_ in ((1, 0), (0, 1))]
    # vết nứt ở mặt sau: rãnh sáng ngoằn ngoèo có hai nhánh, mép toét
    def crack(pts, w0, w1): P = np.array([A(np.sin(a), 0, np.cos(a)) * (R(y_) + .010) + Y * y_ for a, y_ in pts]); n = len(P); P2 = curve(P, n * 4 - 3); ww = np.linspace(w0, w1, len(P2)); o = unit(P2 * A(1, 0, 1)); return [tube(P2, np.stack([ww, ww * 0 + .007], 1), 6, ref=np.cross(o, Y), stuff=GLOW, slot=5, glow=1.35), tube(P2 + np.cross(o, Y) * (ww + .010)[:, None], .009, 5, col=(1.2,) * 3, edge=.4, **m), tube(P2 - np.cross(o, Y) * (ww + .010)[:, None], .009, 5, col=(1.2,) * 3, edge=.4, **m)]
    A0 = PI - .15; q += crack([(A0, -1.0), (A0 + .10, -.86), (A0 - .06, -.74), (A0 + .12, -.62), (A0 + .02, -.48), (A0 + .16, -.36), (A0 + .10, -.24)], .034, .007) + crack([(A0 - .06, -.74), (A0 - .22, -.64), (A0 - .20, -.54), (A0 - .34, -.45)], .018, .004) + crack([(A0 + .12, -.62), (A0 + .30, -.56), (A0 + .36, -.46)], .014, .004)
    q.append(orb_((0, -.60, 0), A(.20, .32, .20), 12, stuff=GLOW, slot=5, glow=.5)); return join(q)


def candle(H, r, seed):
    """Nến chảy sáp: thân lệch, giọt sáp chảy, ngọn lửa."""
    g = np.random.default_rng(seed); w = dict(stuff=BONE, slot=6, col=(1.05, 1.0, .90)); q = [lathe([(0, 0), (r * 1.7, 0), (r * 1.35, .010), (r, .025), (r * .95, H), (r * .55, H - .004), (0, H - .010)][::-1], 9, **w)]
    for i in range(5): a = g.uniform(0, TAU); L = g.uniform(.3, .9) * H; o = A(np.sin(a), 0, np.cos(a)) * r * 1.02; q.append(tube([o + Y * (H - .003), o + Y * (H - L * .6), o * 1.08 + Y * (H - L)], [r * .22, r * .24, r * .38], 5, **w))
    q += [tube([(0, H - .01, 0), (.002, H + .014, 0)], .0030, 4, stuff=CLOTH, col=(.05,) * 3), tube([(0, H + .006, 0), (0, H + .024, 0), (.003, H + .048, 0), (.0, H + .085, 0)], [.006, .0165, .012, .001], 7, stuff=GLOW, slot=5, glow=1.3)]; return join(q)


@ta
def tu_si_suong():
    h = Human(2.42, wide=1.12, limb=1.02, headk=1.22, seed=67); k, up, J, M, sk, hk = h.k, h.up, h.J, h.M, h.sk, h.hk; V = lambda x, y, z: A(x * k, up(y), z * k); K = lambda *v: A(*v) * k; g = np.random.default_rng(21); wood = lambda c=1.: dict(stuff=WOOD, col=hexc('5b4028') * c)
    h.trunk.ball(V(0, 1.38, -.10), K(.17, .12, .11), .07 * k); h.h = dict(clay=Clay((-.16, -.12, -.21), (.16, .30, .16), .02)); hood(h, 'ffffff', True, .034, 1, .020, .12)
    # ---- mặt nạ không miệng, chỉ khâu ngang chỗ miệng
    ms = Clay((-.11, -.03, -.02), (.11, .27, .18), .0040); ms.ball((0, .115, .020), (.086, .118, .102), 0); ms.cone((0, .15, .115), (0, .085, .134), .010, .011, .02); ms.path([(-.060, .148, .092), (-.03, .160, .114), (0, .152, .120), (.03, .160, .114), (.060, .148, .092)], [.009] * 5, .012); i_ = ms.like(); i_.d = ms.d + .010; ms.d = np.maximum(np.maximum(ms.d, -i_.d), np.float32(.030 - ms.ax[2][None, None, :])); [ms.path(curve([(s * .014, .120, .13), (s * .036, .112, .124), (s * .060, .121, .10)], 8), [.0072] * 8, .003, '-') for s in (1, -1)]; ms.path([(-.050, .048, .125), (0, .043, .137), (.050, .048, .125)], [.0045] * 3, .003, '-'); q = ms.part(3000, stuff=BONE, slot=6, col=(.66, .66, .64)); q.col *= (.75 + .4 * fbm(q.v, 18.))[:, None]; h.onhead(q); h.onhead(orb_((0, .115, .040), .062, 12, stuff=CLOTH, col=(.02,) * 3))
    face = lambda x, y: ms.hit(A(x, y, .4)[None], A(0, 0, -1), .003, 1.)[0]
    for i, x in enumerate(np.linspace(-.046, .046, 7)): a, b = face(x - .004, .066), face(x + .004, .026); h.onhead(tube([a, (a + b) / 2 + Z * .005, b], .0036, 5, stuff=CLOTH, col=hexc('1c1512')))
    h.onhead(tube(np.array([face(x, .046) + Z * .002 for x in np.linspace(-.054, .054, 9)]), .0036, 5, stuff=CLOTH, col=hexc('1c1512')))
    [h.onhead(deep_eye((s * .038, .122, .110), (s * .30, .25, 1), .0240, .13, 1.6, flat=(1.25, .80))) or h.onhead(orb_((s * .037, .115, .106), A(.026, .0095, .010), 9, stuff=GLOW, slot=5, glow=1.4)) for s in (1, -1)]; [h.onhead(tube(curve([(s * .037, .098, .124), (s * .040, .072, .122), (s * .034, .052, .122)], 6), np.linspace(.0085, .0030, 6), 5, stuff=GLOW, slot=5, glow=1.1)) for s in (1, -1)]
    sh = robe(h, 'ffffff', y1=.05, flare=.13, folds=11, wide_sleeve=.070, slot=1, amp=1.3); h.skirt(up(1.03), up(.18), .11 * k, 2, .010 * k, 'ffffff', slot=4, grow=.042 * k, a0=-.30, a1=.30, cols=12, rows=20, trim='d8c8a0', trimw=.03); b_, p_, n_ = h.band(sh, up(1.03), .070 * k, .014, 'e8e8e8', ['hips', 'spine'], lift=.012, stuff=CLOTH, slot=2); h.shirt(.042, 0, 0, 1.235, col='ffffff', arms=False, slot=2, amp=1.0, open_neck=1.50, hole=.22); h.hands(skin='8b908c')
    P = [h.trunk.hit(V(np.sin(a) * .15, 1.43 - .15 * max(np.cos(a), 0), .6 / k)[None], -Z, .075, 2.)[0] if np.cos(a) > .1 else V(np.sin(a) * .155, 1.475, .02 + np.cos(a) * .06) for a in np.arange(20) / 20 * TAU]; [M.add(orb_(q, .024, 9, stuff=WOOD, col=hexc('5a3422')), 'chest', soft=0) for q in P]      # tràng hạt
    # ---- khung gỗ cõng lưng. Gốc ở vai; lúc đứng thẳng khung dựng sau lưng, khi còng thì cả khung đè lên
    fz = -.30 * k; top = up(1.72); bot = up(.92); sk.add('khung', 'chest', V(0, 1.38, -.20)); bz = fz - BR - .06; pad(sk, M); fr = []; W2 = .33; beam = lambda a, b, w=.075, c=1.: fr.append(bark_(tube(np.linspace(A(*a), A(*b), 9), np.tile([w / 2, w / 2], (9, 1)), 8, shape=lambda t: 1 / max(abs(np.cos(t)) ** 6 + abs(np.sin(t)) ** 6, 1e-6) ** (1 / 6), **wood(c))))
    def bark_(q): q.col = q.col * (.6 + .7 * fbm(q.v * A(3, 1.2, 1.5), 9.))[:, None]; return q
    for s in (1, -1): beam((s * W2, bot, fz), (s * W2, top + .10, fz), .085); beam((s * (W2 + .24), top + .02, bz - .30), (s * W2 * 1.02, top + .02, fz + .30), .080, .9) if False else beam((s * W2, top, fz + .22), (s * W2, top, bz - .34), .085, .95); beam((s * W2, bot + .22, fz), (s * W2, top - .03, bz + .10), .060, 1.1)
    beam((-W2 - .20, top + .075, bz), (W2 + .20, top + .075, bz), .115, .85); beam((-W2 - .10, top - .10, fz), (W2 + .10, top - .10, fz), .075); beam((-W2 - .06, bot + .10, fz), (W2 + .06, bot + .10, fz), .070)
    for s in (1, -1):      # hai mái cong nhỏ ở đầu xà, thừng quấn mối
        fr += [horn([(s * (W2 + .18), top + .075, bz), (s * (W2 + .34), top + .09, bz), (s * (W2 + .44), top + .20, bz)], .056, 8, 8, stuff=WOOD, slot=0, col=hexc('5b4028') * .85)]
        for c in (A(s * W2, top + .03, bz), A(s * W2, top - .05, fz), A(s * W2, bot + .10, fz)): w = np.linspace(0, 4 * TAU, 36); fr.append(rope(c + np.stack([np.linspace(-.05, .05, 36) * .6, np.cos(w) * .085, np.sin(w) * .085], 1), .013, '94805a', 5))
    fr.append(rope([A(-.05, top + .07, bz) + A(.10 * t, .085 * np.cos(w), .085 * np.sin(w)) for t, w in zip(np.linspace(0, 1, 30), np.linspace(0, 4 * TAU, 30))], .016, '94805a', 5)); M.add(join(fr), 'khung', soft=0)
    for s in (1, -1):      # thừng siết vai: từ khung qua vai xuống nách rồi về khung
        q = curve([V(s * .150, 1.20, -.6), V(s * .140, 1.42, -.6), V(s * .135, 1.60, -.10), V(s * .140, 1.60, .02), V(s * .150, 1.45, .6), V(s * .170, 1.28, .6), V(s * .30, 1.14, .10)], 7); d_ = [Z, Z, -Y, -Y, -Z, -Z, -X * s]; q = np.stack([h.trunk.hit(a_[None], v_, .066 * k, 2.)[0] for a_, v_ in zip(q, d_)]); q = curve(q, 34)
        for o, c in ((0, '94805a'), (.040, '86724e')): M.add(rope(q + X * s * o, .0185, c, 6), ['chest', 'spine'], eps=.05)
        M.add(rope([A(s * W2 * .85, top - .12, fz), (A(s * W2 * .85, top - .12, fz) + q[8]) / 2 + Y * .03, q[8]], .0165, '94805a', 6, 12), 'khung', soft=0)
    bt = A(0, top - .10, bz); BL = 1.0; sk.add('chuong', 'khung', bt + A(0, .10, 0), bt - A(0, .5, 0), .3); pad(sk, M); M.add(bell().map(None, bt), 'chuong', soft=0)
    # ---- mười ngọn nến: vai và xà khung
    for s, S in ((1, 'L'), (-1, 'R')):
        S0 = J['arm'] * A(s, 1, 1) + K(s * -.005, .052, 0); wx = [orb_(S0, K(.092, .042, .085), 12, stuff=BONE, slot=6, col=(1., .95, .86))] + [tube([S0 + K(np.sin(a) * .07, .0, np.cos(a) * .065), S0 + K(np.sin(a) * .088, -.03, np.cos(a) * .082), S0 + K(np.sin(a) * .090, -.05 - .04 * (i % 3), np.cos(a) * .084)], [.012, .014, .018], 6, stuff=BONE, slot=6, col=(1., .95, .86)) for i, a in enumerate(np.linspace(0, TAU, 10)[:-1])]
        for i, (x, z, H) in enumerate(((.03, .035, .15), (.045, -.03, .21), (-.02, .05, .10), (-.015, -.02, .17))): wx.append(candle(H * 1.15, .026, i + 5 * (s > 0)).map(None, S0 + K(s * x, .030, z)))
        M.add(join(wx), 'clavi' + S, soft=0); M.add(candle(.20, .030, 11 + s).map(None, A(s * (W2 + .10), top + .13, bz)), 'khung', soft=0)
    [hang(sk, M, 'the%d_' % i, 'khung', A(s * (W2 + .16), top + .01, bz + .02), .16, slab([(-.045, 0), (.045, 0), (.045, -.24), (0, -.27), (-.045, -.24)], .014, .003, **wood(1.5)), 1, lambda P: rope(P, .008, '94805a', 5), dict(stiff=.4, drag=.2, grav=2.2), bob=.2) for i, s in enumerate((1, -1))]
    # ---- gậy là dùi chuông: khúc gỗ tròn đầu bịt đồng, thừng quấn, dựng dọc trục y; tay nắm ở gốc
    LS = 1.05; gd = [bark_(tube([(0, y, 0) for y in np.linspace(-LS, .62, 12)], np.r_[np.full(8, .026), .030, .036, .040, .042] * 1.05, 10, **wood(1.15))), bark_(tube([(0, y, 0) for y in np.linspace(.60, 1.02, 7)], [.055, .078, .082, .082, .082, .078, .070], 14, **wood(.95)))] + [tube(lathe_ring(.084, y, 18, 1, 1), .013, 6, closed=True, stuff=METAL, slot=3, edge=.35) for y in (.68, .94)] + [lathe([(0, 1.05), (.05, 1.045), (.076, 1.02), (.080, .985), (.07, .985)], 14, stuff=METAL, slot=3, edge=.3), rope([(np.cos(w) * .042, y, np.sin(w) * .042) for w, y in zip(np.linspace(0, 6 * TAU, 50), np.linspace(.44, .60, 50))], .011, '94805a', 5), lathe([(.030, -LS), (.036, -LS + .02), (.034, -LS + .09), (.028, -LS + .10)], 12, stuff=METAL, slot=3)]; h.held(join(gd))
    flows(sk, 'chest', [V(.25, 1.40, -.10), V(0, 1.44, -.16), V(-.25, 1.40, -.10)], K(0, -.30, -.045)); sk.add('orbit', 'root', (0, up(1.05), 0)); pad(sk, M); sk.meta['looks_at'] = False; sk.meta['lights'] = [dict(bone='chuong', off=[0, -.6, -.6], col='slot5', range=5., power=1.2)]

    # ================================================================ động tác
    m = Mover(h, .40, dict(feet=((.08, .10), (.08, -.12)), turn=-.05, bend=.22)); C = Clips(sk); N = (.62, -.05, 0, 0, -.12, -.03, .14, -.02, -.52, .05, .10, .14, 0, 0, .10, -.14, 0, .1)
    REST = dict(a=(-.34, 1.00, .46), d=(-.04, 1, .06), L=(.18, 1.02, .44), al=(-.6, .45, .5), pal=(-.2, -.4, -1), cl=.45)

    def hold(p, t=0., a=None, d=None, L=None, al=None, pal=None, cl=None, tilt=(0, 0), swing=(0, 0), n=1):
        """tilt: khung ngả so với lưng; swing: chuông đung đưa (trước sau, hai bên) so với phương thẳng đứng."""
        a, d, L, al, pal, cl = [REST[q] if v is None else v for q, v in (('a', a), ('d', d), ('L', L), ('al', al), ('pal', pal), ('cl', cl))]; fc = p.glob('chest')[0] @ Z; p.turn('khung', tilt[0] - .80 * max(0., np.arcsin(np.clip(-fc[1], -1, 1)) - .62), 0, tilt[1]); G, _ = p.glob('khung'); f = G @ Z; yw = np.arctan2(f[0], f[2]) if abs(f[1]) < .95 else 0.; lean_ = np.arcsin(np.clip(-f[1], -1, 1)); p.face('chuong', rot(Y, yw) @ rot(X, .30 * lean_ + swing[0] + .02 * wave(t, n, .3)) @ rot(Z, swing[1] + .025 * wave(t, n)))
        d = unit(A(*d)); m.grip(p, 'R', a, d, Z if abs(d[2]) < .7 else Y, elbow=(-.75, -.5, -.6)); m.hand(p, 'L', L, (.85, -.55, -.5), along=al, palm=pal, curl=cl); return p

    def arms(p, t, mode):
        if mode == 'idle': return hold(p, t, (-.34, 1.00 + .006 * wave(t), .46), L=(.18, 1.02 + .008 * wave(t, 1, .1), .44))
        q = -np.cos(TAU * t); w = 1 if mode == 'walk' else 1.6; return hold(p, t, (-.34, 1.02 + .02 * wave(t, 2), .48 + .04 * q * w), (-.04, 1, .10 - .10 * q * w), (.20, 1.02 + .012 * wave(t, 2), .46), swing=(.05 * w * wave(t, 2, .2), .06 * w * wave(t, 1, .1)), n=2)
    fight(m, C, arms, dict(stride=.40, lift=.055, lean=.48, sway=.045, bob=.022, width=.05), dict(speed=2.5, stride=.54, lift=.10, lean=.58, duty=.48, bob=.030, width=.05), .95, 4.0); struck(m, C, N, arms, .65)

    def move(name, secs, T, rows, marks, more=None, after=None, **q):
        T = np.asarray(T, float) / secs; q = {n: [REST[n] if v is None and n in REST else (0, 0) if v is None else v for v in w] for n, w in q.items()}

        def f(p, t):
            v = {n: kf(t, T, w) for n, w in q.items()}
            if "cl" in v: v["cl"] = float(np.ravel(v["cl"])[0])
            if more: more(v, t * secs)
            hold(p, 0., **v)
            if after: after(p, t * secs)
            return p
        act(m, C, name, secs, *steps(T, rows), f, marks)
    # attack1: vung dùi qua vai rồi bổ xuống
    U = (.30, -.42, .05, -.02, -.06, -.06, .02, -.10, -.34, .25, .11, .18, 0, 0, .11, -.18, 0, .1); D = (.74, .28, -.03, .02, -.22, .12, .22, .16, -.62, -.10, .12, .32, 0, 0, .11, -.18, 0, .6)
    move('attack1', 1.7, [0, .42, .58, .74, 1.0, 1.7], [N, U, U, D, D, N], dict(strike=.74), a=[None, (-.30, 1.62, .10), (-.30, 1.68, .06), (-.10, .74, .78), (-.10, .72, .78), None], d=[None, (.05, .85, -.55), (.05, .75, -.70), (.05, -.30, 1), (.05, -.33, 1), None], L=[None, (.26, 1.24, .42), (.26, 1.26, .42), (.30, .92, .50), (.30, .90, .50), None], swing=[None, (.18, .10), (.20, .12), (-.30, -.10), (-.10, .05), None])
    # attack2: thúc gốc gậy xuống đất, chuông lắc, tay trái đẩy sương ra
    B = (.70, .30, 0, 0, -.14, .10, .18, .10, -.60, -.1, .11, .26, 0, 0, .10, -.18, 0, .4); W = (.40, -.25, 0, 0, -.10, -.05, .06, -.08, -.42, .15, .11, .20, 0, 0, .10, -.18, 0, .1)
    move('attack2', 1.8, [0, .42, .58, .72, 1.05, 1.8], [N, W, W, B, B, N], dict(strike=.72), a=[None, (-.34, 1.34, .40), (-.34, 1.36, .40), (-.36, 1.02, .50), (-.36, 1.02, .50), None], d=[None, (-.04, 1, .04), (-.04, 1, .04), (-.04, 1, .08), (-.04, 1, .08), None], L=[None, (.20, 1.24, .24), (.20, 1.26, .22), (.16, 1.18, .74), (.16, 1.17, .73), None], al=[None, (.1, 1, .2), (.1, 1, .2), (0, .75, .7), (0, .75, .7), None], pal=[None, (0, 0, 1), (0, 0, 1), (0, -.6, .8), (0, -.6, .8), None], cl=[(.45,), (.2,), (.2,), (.05,), (.05,), (.45,)], swing=[None, (.22, 0), (.26, 0), (-.40, 0), (.20, 0), None])
    # howl: xoay lưng, thúc dùi vào thành chuông, chuông ngân rung, sương trào ra từ vết nứt
    H0 = (.55, -.95, .06, -.03, -.12, -.02, .10, -.55, -.40, .75, .12, .20, 0, 0, .12, -.20, 0, .2); H1 = (.66, -1.15, .10, -.05, -.16, -.05, .12, -.60, -.46, .90, .12, .20, 0, 0, .12, -.20, 0, .3)
    def strike_bell(p, s):
        """Đầu dùi chạm đúng thành chuông bên phải người; lúc lấy đà thì mở ra."""
        G, o = p.glob('chest'); f = G @ Z * A(1, 0, 1); f = unit(f); rt = -np.cross(Y, f); C0, c0 = p.glob('chuong'); hit_ = c0 + C0 @ A(0, -.10 - .62, 0) + unit(rt - f * .15) * (.40 + .075); op = float(kf(s, [0, .50, .88, 1.05, 1.16, 1.60, 1.75, 1.90, 3.], [(.75,), (.75,), (.85,), (0.,), (.12,), (.80,), (0.,), (.30,), (.75,)])[0]); w = float(smooth(.10, .50, s) * (1 - smooth(2.2, 2.9, s))); hand = o + rt * .50 * k + f * .34 * k + Y * .02; d = unit(hit_ - hand); hand = hit_ - d * .96; d = rot(Y, op * .62) @ d; hand = hand + (rt * .10 + Y * .02) * op + rt * .22 * np.sin(PI * w) ; a0 = A(*REST['a']) * k; dr = unit(A(*REST['d']) * (1 - w) + d * w); m.grip(p, 'R', (a0 * (1 - w) + hand * w) / k, dr, Z if abs(dr[2]) < .7 else Y, elbow=(-.6, -.3, -.5))
    def ringing(v, s): e = sum(np.exp(-(s - q) * 2.6) * np.sin((s - q) * 21) for q in (1.05, 1.75) if s > q); v['swing'] = v['swing'] + A(.14 * e, .10 * e)
    move('howl', 3.0, [0, .50, .88, 1.05, 1.36, 1.60, 1.75, 2.25, 3.0], [N, H0, H0, H1, H0, H0, H1, H1, N], dict(strike=1.05, strike2=1.75), ringing, strike_bell, L=[None] + [(.22, 1.16, .46)] * 7 + [None], swing=[None] * 9)

    def die(p, t):
        """Gối khuỵu, chuông kéo người đổ sấp rồi trượt khỏi lưng, úp nghiêng xuống đất cạnh người; dùi rơi khỏi tay."""
        w = smooth(.10, .66, t); R, q = p.glob('chest'); gl = lambda v: (q + R @ (A(*v) * k - A(0, up(1.21), 0))) / k; e = lambda a_, b_: (lambda z: A(z[0], max(z[1], .055), z[2]))(gl(a_) * (1 - w) + A(*b_) * w); hold(p, 0., e(REST['a'], (-.52, .050, .50)), unit(A(-.04, 1, .06)) * (1 - w) + A(-.45, .015, .90) * w, e(REST['L'], (.40, .055, .62)), unit(A(*REST['al'])) * (1 - w) + A(.1, 0, 1) * w, (0, -1, 0), .3)
        a = smooth(.40, .78, t) ** 1.6; G0, o0 = p.glob('khung'); G1 = rot(Y, .30) @ rot(Z, -.05) @ rot(X, 1.25); hb = np.sin(PI * np.clip((t - .78) / .10, 0, 1)); o1 = A(-.06, .62 + .05 * hb, -.02); place(p, 'khung', blend(G0, G1, a), o0 * (1 - a) + (A(o0[0], 0, o0[2]) * A(1, 0, 1) * .6 + o1) * a)
        C0, c0 = p.glob('chuong'); u = smooth(.46, .84, t) ** 1.8; tip = np.sin(PI * np.clip((t - .84) / .12, 0, 1)); L1 = rot(Y, .5) @ rot(Z, 1.78 + .05 * tip); side = A(1.12, 0, -.10); c1 = side + A(0, BR * 1.0 + .01, 0) + L1 @ A(0, .5, 0) * 1.0; c1[1] = .30 + .05 * tip; place(p, 'chuong', blend(C0, L1, u), c0 * (1 - u) + c1 * u + A(.10, .28, 0) * np.sin(PI * u)); return p
    collapse(m, C, N, die, 2.2)
    fit = manfit(h, .290, .110, .120, .060, 1.3, .110, .070, 'head', (.165, .145), (.62, .94), 1.05, low=False, forearm=.066); fit.jaw = [(J['head'] + A(s * .030, .010, .095) * hk, 'head', .8) for s in (1, -1)]
    done('tu_si_suong', sk, M, C, fit, dict(main='6f7f86', second='4c5a64', metal='b0924e', cloth='3a5a5e', glow='a8f0e4', pale='e8e2d2'), 2.6, dict(walk=.95, run=2.5))
