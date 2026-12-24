"""Chương 7, Thành Đổ: Fitch, anh hề của triều đình đã mất. Mảnh, dẻo; mũ ba sừng có chuông, áo hai màu bạc phếch, đàn lute đứt dây sau lưng, ba quả bóng."""
from npc import *

PLUM, MINT, STRAW, INK = '8a3f63', 'a9bda0', 'd2ab5e', '3a2636'
R_ = .036            # bán kính quả bóng
BEAT, N_, T0, DWELL = .32, 11, 1.45, 1.15      # nhịp tung (giây), số lần tung, lúc tung đầu, bóng nằm trong tay bao nhiêu nhịp


def halves(p, a=PLUM, b=MINT, x0=0.):
    """Bên trái một màu, bên phải một màu."""
    k = smooth(-.003, .003, p.v[:, 0] - x0)[:, None]; p.col = C_(a) * k + C_(b) * (1 - k); return p


def jingle(s=1.): return join([lathe([(0, .020), (.004, .018), (.0145, .010), (.0185, 0), (.0150, -.011), (0, -.018)], 10, stuff=METAL, col=BRASS * 1.15), tube(ringpts(10, .0188), .0022, 4, closed=True, stuff=METAL, col=BRASS * .7), box((0, -.013, 0), (.022, .008, .004), None, .001, stuff=METAL, col=C_('2a1f12'))]).map(None, (0, 0, 0), s)


def npc_07():
    h = Human(1.75, headk=1.12, wide=.90, limb=.86, seed=277); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'd9c3ae'; hd = J['head']; hk = h.hk
    face(h, dict(jaw=.92, chin=1.12, brow=.9, nose=1.22, nosew=.88, nosel=1.12, bridge=.5, cheek=1.10, thin=.5, age=.35, eye=1.10, open=.94, iris='6f8f7c', haircol='7a4a2a', browcol='4a2e24', browthick=.9, browtilt=.004, browup=.003, lips='9c3f42', lip=1.05, smile=.55, mouthw=1.12, long=1.06), SK, hollow=.4)
    cl = h.h['clay']; g = np.random.default_rng(7)
    # mặt vẽ: hình thoi trên mắt phải, giọt lệ dưới mắt trái đã nhoè thành vệt, má điểm hồng
    def paint(x, y, w, col, lift=.0009): x, y, w = (np.asarray(e, float) for e in (x, y, w)); q = cl.hit(np.stack([x, y, 0 * x + .16], 1), A(0, 0, -1), lift); h.onhead(tube(q, np.stack([w, 0 * w + .0009], 1), 5, ref=(0, 1, 0) if np.ptp(x) > np.ptp(y) else (1, 0, 0), stuff=SKIN, col=C_(col)))
    paint([.0345, .0350, .0357, .0362, .0365], [.090, .082, .073, .066, .0625], [.0006, .0034, .0058, .0050, .0012], '2f3f63'); paint([.0375, .0385, .0380, .0390], [.0605, .050, .040, .029], [.0030, .0026, .0018, .0006], '7f8398'); paint([-.0325, -.0325, -.0325, -.0325], [.088, .080, .073, .062], [.0006, .0050, .0040, .0005], PLUM); paint([-.0325, -.0325, -.0325], [.128, .137, .150], [.0045, .0042, .0004], PLUM)
    x = np.linspace(-.046, .046, 13) + g.normal(size=13) * .003; e = cl.onto(np.stack([x, .172 - 6. * x * x, .09 - 6. * x * x], 1), .003); nn = cl.slope(e); h.onhead(locks(e, nn * .5 + np.stack([np.sign(x) * .35, 0 * x - .8, 0 * x], 1), .042 * g.uniform(.6, 1.3, 13), .0085, .4, 5, 4, (0, -1, 0), .5, .2, 5, col=hexc('6d3f22'), tipcol=hexc('a5683a'), norm=nn, stuff=HAIR, keep=H.outside(h.h, .003)))
    # mũ: trùm kín đầu và cổ, ba sừng dài có chuông, mỗi sừng hai khớp biết đung đưa
    c = Clay((-.16, -.17, -.17), (.16, .28, .16), .0044); c.ball((0, .132, -.018), (.094, .118, .110), 0); c.cone((0, .045, -.012), (0, -.090, -.022), .076, .078, .05); i = c.like(); i.d = c.d + .009; i.ball((0, .092, .105), (.060, .078, .10), .008); c.d = np.maximum(c.d, -i.d); q = halves(c.part(4200, stuff=CLOTH)); lo = smooth(.03, -.07, q.v[:, 1]); q = q.map(None, hd, hk); w = np.zeros((len(q.v), len(h.sk.names))); w[:, h.sk.i('head')] = 1 - lo; w[:, h.sk.i('neck')] = lo * .45; w[:, h.sk.i('chest')] = lo * .55; M.add(q, w=w)
    a = np.linspace(0, TAU, 27)[:-1]; e = np.stack([np.sin(a) * .0600, .092 + np.cos(a) * .0765, 0 * a + .16], 1); e = c.hit(e, A(0, 0, -1), .001); h.onhead(tube(e, .0048, 5, closed=True, stuff=CLOTH, col=C_(STRAW)))
    for nm, pts, col in (('hornL', [(.040, .190, -.010), (.115, .275, -.004), (.215, .268, .006), (.262, .165, .012)], MINT), ('hornR', [(-.040, .190, -.010), (-.115, .275, -.004), (-.215, .268, .006), (-.262, .165, .012)], PLUM), ('hornB', [(0, .205, -.040), (.006, .315, -.095), (.010, .315, -.215), (.004, .195, -.262)], STRAW)):
        P = np.stack([hd + A(*e) * hk for e in curve(pts, 13)]); ch = h.sk.chain(nm, 'head', [P[4], P[8], P[12]], .02, stiff=1.5, drag=.32, grav=.25, kind='hair'); [setattr(z, 'w', np.pad(z.w, ((0, 0), (0, len(h.sk.names) - z.w.shape[1])))) for z in M.parts]
        r = np.interp(np.linspace(0, 1, 13), [0, .25, .7, 1], [.062, .048, .024, .009]) * hk; t = tube(P, r, 12, stuff=CLOTH, col=C_(col), shape=lambda b: 1 + .07 * np.sin(3 * b)); d = np.clip((np.argmin(((t.v[:, None] - P[None]) ** 2).sum(-1), 1) - 3) / 9., 0, 1); wt = along(h.sk, t, ch, d, 'head'); rt = smooth(.12, 0, d)[:, None]; hw = np.zeros_like(wt); hw[:, h.sk.i('head')] = 1; M.add(t, w=wt * (1 - rt) + hw * rt); put(h, jingle(1.35), ch[-1], None, P[-1] - A(0, .020, 0))
        for f in (.34, .62): j = int(f * 12); M.add(tube(P[j:j + 2], r[j] * 1.10, 10, stuff=CLOTH, col=C_(INK)), ch[0] if f > .3 else 'head', soft=0)
    # quần bó đổi màu ngược với áo, giày mũi cong có chuông
    h.trousers(col=PLUM, low=.10, tris=5200, loose=0., amp=.6); halves(last(h)[0], MINT, PLUM); h.boots(.15, INK, straps=0, grow=.008); T_ = J['toe']
    q = tube(curve([T_ + A(.003, .004, .035) * k, T_ + A(.004, .004, .100) * k, T_ + A(.005, .030, .150) * k, T_ + A(.005, .080, .125) * k, T_ + A(.005, .072, .085) * k], 13), np.interp(np.linspace(0, 1, 13), [0, .4, 1], [.036, .022, .007]) * k, 9, stuff=LEATHER, col=C_(INK)); M.add(q, 'toeL', soft=0, mirror=True); M.add(jingle(.8).map(None, T_ + A(.005, .058, .080) * k), 'toeL', soft=0, mirror=True)
    a = circ(22)[None]; F_ = J['foot']; rr = np.array([[.052], [.074], [.086]]); G = np.stack([F_[0] + np.sin(a) * rr * k, F_[1] + (np.array([[.085], [.060], [.020]]) + .012 * np.array([[0], [0], [1]]) * np.where(np.arange(22) % 4 < 2, 1, -1)[None]) * k + 0 * a, F_[2] - .010 + np.cos(a) * rr * k], -1); M.add(sheet(np.concatenate([G, G[:, :1]], 1), .004, None, stuff=CLOTH, col=C_(STRAW)), 'shinL', mirror=True)
    # áo hai màu, hình thoi chắp ngực và lưng, vạt răng cưa, cổ nhọn có chuông
    with fine(.72): sh = h.shirt(.012, .95, .012, .95, col=PLUM, amp=.9, tris=10500, open_neck=1.47)
    halves(last(h)[0]); smear(last(h)[0], 'c9b9a4', .30, 9.); core = sh.core
    for sd in (1, -1):
        for r_ in range(4):
            for c_ in range(-1, 2):
                x0, y0 = (c_ * .098 + (.049 if r_ % 2 else 0)) * k, up(1.360 - r_ * .088)
                if abs(x0) > .115 * k: continue
                u, v = np.meshgrid(np.linspace(-1, 1, 4), np.linspace(-1, 1, 4)); x, y = x0 + (u + v) * .5 * .037 * k, y0 + (v - u) * .5 * .072 * k; P = core.hit(np.stack([x, y, 0 * x + .45 * sd], -1).reshape(-1, 3), A(0, 0, -sd), .0075).reshape(4, 4, 3); M.add(sheet(P, .003, (0, 0, sd), stuff=CLOTH, col=C_((STRAW, INK)[(r_ + c_) % 2] if r_ % 2 else STRAW) * .96), h.TR, eps=.03)
    zig = lambda n, amp: (lambda Q: amp * np.abs(((Q / TAU * n) % 1.) * 2 - 1)); n0 = len(M.parts)
    for j, (a0, col) in enumerate(((0, MINT), (PI, PLUM))): s, _ = h.skirt(up(1.02), up(.71), .095, 0, 0., col, grow=.018, a0=a0, a1=a0 + PI, rows=10, cols=41, trim=STRAW, trimw=.10, edgefn=zig(10, .10)); smear(s, 'c9b9a4', .3, 9.)
    b, p, n = h.band(core, up(1.02), .036, .007, INK, ['hips', 'spine'], lift=.012); h.buckle(p[0], n[0], .022, BRASS, 'hips')
    a = np.linspace(0, TAU, 49); tooth = np.abs(((a / TAU * 8) % 1.) * 2 - 1); rows = []
    for v in np.linspace(0, 1, 6): r = .078 + v * (.128 + .058 * tooth); rows.append(np.stack([np.sin(a) * r * 1.12, 1.478 - .10 * v ** 1.5 - .050 * v * tooth + .006 * np.cos(a), -.014 + np.cos(a) * r * .92], 1))
    G = np.stack(rows); G[..., 1] = up(1.) / 1. * 0 + np.vectorize(up)(G[..., 1]); G[..., 0] *= k; G[..., 2] *= k; sd_ = core.at(G.reshape(-1, 3)).reshape(G.shape[:2]); nn = core.slope(G.reshape(-1, 3)).reshape(G.shape); G = G + nn * np.maximum(.013 - sd_, 0)[..., None]; s = sheet(G, .004, (0, 1, 0), stuff=CLOTH, col=C_(STRAW)); z = (np.arctan2(s.v[:, 0], s.v[:, 2]) % TAU) / TAU * 8; s.col = np.where((np.floor(z) % 2 > 0)[:, None], C_(STRAW), C_(INK) * 1.25); M.add(s, ['chest', 'neck', 'claviL', 'claviR'], eps=.05); [put(h, jingle(.85), 'chest' if abs(np.sin(e)) < .8 else ('claviL' if np.sin(e) > 0 else 'claviR'), None, G[-1, j] - A(0, .014, 0)) for j, e in enumerate(a[:-1]) if tooth[j] > .99]
    for i in range(2): m_ = J['fore'] + (J['hand'] - J['fore']) * (.80 + .11 * i); X = frame(h.d2); e = circ(16); P = m_ + (X[:, 0] * np.cos(e)[:, None] + X[:, 1] * np.sin(e)[:, None]) * (.050 - .003 * i) * k; M.add(tube(P, np.tile([.006, .012], (16, 1)), 6, ref=P - m_, closed=True, stuff=CLOTH, col=C_(STRAW if i else INK)), 'foreL', mirror=True)
    h.hands(skin='caa78c', tris=2700)
    # đàn lute sau lưng: bầu gỗ nan, mặt đàn quay ra ngoài, cần gập, năm dây còn hai
    R = rot((0, 0, 1), -.62); at = A(-.01, up(1.20), -.250 * k); c = Clay((-.16, -.26, -.03), (.16, .26, .14), .0055); c.ball((0, -.055, 0), (.128, .150, .105), 0); c.cone((0, .05, 0), (0, .20, 0), .080, .022, .06, flat=(1, 1, .9)); c.d = np.maximum(c.d, np.float32(-c.ax[2][None, None, :])); bw = c.part(2600, stuff=WOOD, col=C_('8a5530')); bw.col = bw.col * (1 - .28 * (np.sin(np.arctan2(bw.v[:, 0], bw.v[:, 2] + .02) * 11) > .55))[:, None]; bw.uv = bw.v[:, [0, 1]]; fl = bw.v[:, 2] < .004; bw.col[fl] = C_('c99a5c'); lu = [bw]
    lu += [tube(ringpts(18, .034) @ rot((1, 0, 0), PI / 2) + A(0, -.03, -.002), .0045, 5, closed=True, stuff=WOOD, col=C_('4a2c1a')), lathe([(0, 0), (.032, 0), (.032, .003), (0, .003)], 16, stuff=WOOD, col=C_('24150d')).map(rot((1, 0, 0), PI / 2), (0, -.03, -.004)), box((0, -.135, -.006), (.100, .014, .012), None, .003, stuff=WOOD, col=C_('3a2215')), box((0, .275, .002), (.034, .20, .020), None, .004, stuff=WOOD, col=C_('5a3820')), box((0, .405, .045), (.036, .030, .110), rot((1, 0, 0), .35), .004, stuff=WOOD, col=C_('5a3820'))]
    lu += [tube([[(x - .5) * .024 * 1., -.135, -.013], [(x - .5) * .018, .375, -.012]], .0011, 3, stuff=METAL, col=C_('d9cda8')) for x in (.1, .7)] + [tube(curve([(.004 * s_, .372, -.012), (.03 * s_, .33, -.05), (.075 * s_, .36, -.055), (.06 * s_, .30, -.07), (.10 * s_, .27, -.05)], 12), .0013, 3, stuff=METAL, col=C_('d9cda8')) for s_ in (1, -1)] + [tube(curve([(.03, -.135, -.013), (.05, -.08, -.05), (.09, -.10, -.06), (.08, -.05, -.05)], 9), .0013, 3, stuff=METAL, col=C_('d9cda8'))] + [lathe([(.004, 0), (.004, .022), (.009, .026), (.007, .036), (0, .037)], 6, stuff=WOOD, col=C_('2b1a10')).map(rot((0, 0, 1), -PI / 2 * s_), (.018 * s_, .400 + .004 * i, .022 + .026 * i)) for i in range(3) for s_ in (1, -1)]
    dangle(h, 'lute', 'chest', at + A(0, .10, .02), (0, -.3, 0), 2.6, .45, .3); put(h, lu, 'lute', R, at + A(0, 0, -.0)); h.strap(core, [(.11, up(1.36), -.12), (.115, up(1.425), -.01), (.075, up(1.35), .10), (-.02, up(1.21), .13), (-.10, up(1.10), .10), (-.135, up(1.06), .0), (-.08, up(1.10), -.12)], .015, '4a2f20', h.TR, lift=.012, n=28)
    # túi lưới nhỏ bên hông trái cho hai quả bóng, ba quả bóng có khớp riêng ở gốc
    q = J['hips'] + A(.205, .020, .070) * k; bag = [q + A(.004, -.050, .034), q + A(.004, -.052, -.036)]; r = [tube(ringpts(18, .052, .088, .0) + q + A(0, -.028, 0), .0055, 5, closed=True, stuff=LEATHER, col=C_('5a3826'))]
    for i in range(12): e = i / 12 * TAU; s_ = A(np.sin(e), 0, np.cos(e)); r += [tube(curve([q + s_ * A(.052, 0, .088) + A(0, -.028, 0), q + s_ * A(.054, 0, .085) + A(0, -.066, 0), q + A(np.sin(e + .5) * .012, -.108, np.cos(e + .5) * .03)], 6), .0026, 3, stuff=CLOTH, col=C_('cdb98a'))]
    put(h, r + [tube([q + A(-.045, .01, 0), q + A(0, -.026, 0)], .008, 5, stuff=LEATHER, col=C_('5a3826'))], 'hips')
    for i, (a_, b_) in enumerate(((STRAW, PLUM), ('e3dcc8', INK), (MINT, 'b5533c'))):
        h.sk.add('ball%d' % i, 'root', A((i - 1) * .1, .5, .3)); s = lathe([(R_ * np.sin(e), -R_ * np.cos(e)) for e in np.linspace(0, PI, 9)], 16, stuff=LEATHER); e = np.arctan2(s.v[:, 0], s.v[:, 2]) % TAU; s.col = np.where((np.floor(e / TAU * 4) % 2 > 0)[:, None], C_(a_), C_(b_)); put(h, s, 'ball%d' % i, None, h.sk.at('ball%d' % i))

    m = Mover(h, .02, dict(feet=((.005, .075), (.030, -.045)), turn=-.10, hipy=-.12, looky=.10, hipr=.045, shift=.026, tilt=.06)); C = hop(h, dict(cuoi=.4, may=.5)); bw_ = A(.766, .643, 0)

    def cup(p, S, off=0.):
        """Tâm quả bóng nằm trong lòng bàn tay S."""
        X_ = A(1 if S == 'L' else -1, 1, 1); G, o = p.glob('hand' + S); return o + G @ ((h.d2 * .082 - bw_ * (.024 + R_ / k)) * X_ * k + A(0, 0, off))
    def ball(p, i, q, spin=0.): p.t['ball%d' % i] = q - h.sk.off('ball%d' % i); p.R['ball%d' % i] = eul(spin, .4 * i, 0)
    def inbag(p, i): G, o = p.glob('hips'); return o + G @ (bag[i] - J['hips'])
    def bags(p): ball(p, 0, inbag(p, 0)); ball(p, 2, inbag(p, 1))
    def flat_(p, S, q, curl=.45, el=None): g_ = 1 if S == 'L' else -1; m.hand(p, S, q, el or (g_ * .7, -.8, -.7), along=(-g_ * .18, .12, .95), palm=(-g_ * .12, 1, -.05), curl=curl)

    def arms(p, t, mode):
        bags(p)
        if mode == 'walk': m.swing(p, t, 0, 1.1); m.curl(p, 'R', .85); ball(p, 1, cup(p, 'R')); return
        if mode == 'talk': w = wave(t, 1) * .5 + .5; m.hand(p, 'L', (.31 + .06 * wave(t, 2), 1.14 + .15 * w, .30 + .04 * wave(t, 3)), (.8, -.7, -.5), along=(.45, .35 + .3 * wave(t, 2), .8), palm=(-.35, .85, .1), curl=.2); flat_(p, 'R', (-.24 - .03 * wave(t, 1), 1.10 + .02 * wave(t, 2), .30)); ball(p, 1, cup(p, 'R'), .5 * wave(t, 1)); return
        # đứng yên: tay trái chống hông, tay phải tung nhẹ quả bóng một lần
        f = np.clip((t - .42) / .13, 0, 1); dip = pulse(t, .33, .395, .40, .425) - .6 * pulse(t, .40, .425, .43, .47) + .7 * pulse(t, .54, .565, .57, .64); flat_(p, 'R', (-.235, 1.075 - .035 * dip + .004 * wave(t), .30)); m.hand(p, 'L', (.262, 1.055 + .003 * wave(t), .045), (1, -.1, -.65), along=(-.55, -.45, .60), palm=(-.6, -.4, -.4), curl=.5); ball(p, 1, cup(p, 'R') + A(0, 4 * f * (1 - f) * .42, 0), 6.283 * f)
    common(m, C, arms, None, dict(stride=.66, lift=.115, bob=.034, sway=.030, lean=.02, twist=.16, heel=.7), wspeed=1.30, secs=5.2)

    # ---- tung ba quả: trái tung trước; lần cuối quả 1 rơi, anh cúi chào hàng ghế trống, nhặt nó lên và cất hai quả kia
    SEC = 11.6; thr = lambda n: T0 + n * BEAT; END = thr(N_ - 1); floor_ = A(-.12, R_, .56); own = lambda n: ('L', 'R')[n % 2]

    def cyc(S, s):
        """Bàn tay S trong lúc tung: lòng tay ở đâu (đơn vị thân). Tung từ trong, bắt ở ngoài, đưa vòng xuống."""
        g_ = 1 if S == 'L' else -1; f = ((s - T0) / BEAT - (0 if S == 'L' else 1)) % 2.; c_ = 2 - DWELL; X, Y = np.interp(f, [0, c_ * .5, c_, c_ + DWELL * .5, 2], [.140, .225, .270, .205, .140]), kf(np.array(f), (0, .25, c_, c_ + DWELL * .5, 2), [[.055], [.045], [.030], [-.040], [.055]])[0]; return A(g_ * X, 1.055 + Y, .315)

    def body(s):
        """Thân, chân và hai tay ở giây s (chưa đặt bóng)."""
        on = pulse(s, .95, T0 - .10, END + .35, END + .75); reach = pulse(s, .15, .50, .62, 1.0) + pulse(s, 9.75, 10.25, 10.45, 10.95); sad = pulse(s, END + .55, END + .95, 6.55, 6.95); proud = pulse(s, 6.6, 6.95, 7.05, 7.45); bow = pulse(s, 7.05, 7.75, 8.35, 9.15); last_ = pulse(s, 9.1, 9.5, 9.6, 10.0)
        p = m.pose(); lk = .18 * np.sin(PI * (s - T0) / BEAT) * on; m.trunk(p, .02 * on + .07 * sad - .10 * proud + 1.12 * bow, -.10 + .22 * reach + .04 * lk, -.012 - .03 * reach, (.026 * (1 - bow), -.010 - .012 * on * np.cos(TAU * (s - T0) / BEAT) - .50 * bow, -.06 * bow), .50 * bow, -.12 * (1 - bow), .045 * (1 - bow), (-.24 * on + .40 * sad - .10 * proud - .18 * bow + .22 * reach, .10 + lk + .34 * reach - .16 * sad, .06 + .10 * sad)); m.leg(p, 'L', .005, .075, 0, .35 * bow, yaw=.22); m.leg(p, 'R', .030, -.045, 0, 1.0 * bow, yaw=.30)
        rR = A(-.235, 1.075, .30); G, o = p.glob('hips'); hip_ = (o + G @ (q + A(.035, .055, .0) - J['hips'])) / k; kL = 1 - on; # tay trái: hông -> túi -> trước ngực -> tung -> giữ hai quả -> dang rộng khi cúi -> túi
        L0 = A(.262, 1.055, .045); two = pulse(s, .60, 1.0, 9.9, 10.35); hold = A(.20, 1.10, .30); goL = mix(mix(L0, hip_, reach), hold, two * (1 - reach)); goL = mix(goL, A(.52, .80, .12), bow); al = mix(mix(A(-.55, -.45, .60), A(.05, -1, .05), min(reach, 1)), A(-.18, .12, .95), two * (1 - reach)); pl = mix(mix(A(-.6, -.4, -.4), A(-1, 0, .1), min(reach, 1)), A(.0, 1, -.05), two * (1 - reach)); al = mix(al, A(.75, .1, -.55), bow); pl = mix(pl, A(.1, 1, .1), bow)
        goR = mix(rR, A(-.42, 1.30, .22), proud); goR = mix(goR, rR + A(.02, .03, .04), last_)
        for S, go_, a_, p_ in (('L', goL, al, pl), ('R', goR, A(.18, .12, .95) * (1 - proud) + A(-.6, .5, .5) * proud, A(.12, 1, -.05))):
            g_ = 1 if S == 'L' else -1; el = A(g_ * .7, -.8, -.7) * (1 - reach) + A(g_ * 1., -.1, -.65) * reach if S == 'L' else A(-.7, -.8, -.7); el = p.glob('chest')[0] @ el if S == 'L' else el; cu = .45; tgt = None
            if on > 0: tgt = cyc(S, s) * k * on + (1 - on) * (go_ * k); 
            if S == 'R' and bow > 0: a_ = mix(a_, A(.10, -1, .35), bow); p_ = mix(p_, A(.35, -.25, .9) * 1., bow); cu = .45 + .35 * bow * smooth(8.0, 8.15, s) - .25 * bow * (s < 8.0)
            qh = go_
            if on > 0 or (S == 'R' and bow > 0):      # đưa lòng tay, không phải cổ tay, tới đích
                m.hand(p, S, qh, el, along=unit(a_), palm=unit(p_), curl=cu); goal = tgt if on > 0 else mix(cup(p, S), floor_ * [k, 1, k], bow)
                for _ in range(4): qh = qh + (goal - cup(p, S)) / k; m.hand(p, S, qh, el, along=unit(a_), palm=unit(p_), curl=cu)
            m.hand(p, S, qh, el, along=unit(a_), palm=unit(p_), curl=cu)
        return p
    at_ = {}

    def palm_at(S, s):
        key_ = (S, round(s, 4))
        if key_ not in at_: was, now = h.sk.was, h.sk.now; h.sk.was, h.sk.now = {}, {}; at_[key_] = cup(body(s), S); h.sk.was, h.sk.now = was, now
        return at_[key_]
    fly = lambda a_, b_, f, up_: a_ * (1 - f) + b_ * f + A(0, 4 * up_ * f * (1 - f), 0); air = (3 - DWELL) * BEAT; rise = 9.8 * air ** 2 / 8

    def where(p, i, s):
        """Quả bóng i đang ở đâu."""
        side = {0: A(-.040, .006, .0), 2: A(.040, .006, .0)}.get(i, A(0, 0, 0)) * k; mine = [n for n in range(N_) if n % 3 == i]
        if s < thr(mine[0]):
            if i == 1: return cup(p, 'R')
            f = smooth(.52, .68, s); alone = smooth(T0, T0 + BEAT, s) if i == 2 else 0; return mix(inbag(p, i // 2), cup(p, 'L') + side * (1 - alone), f)
        n = max(e for e in mine if thr(e) <= s); S, S2 = own(n), own(n + 1); f = (s - thr(n)) / air
        if n == N_ - 1:      # rơi: qua tay, xuống đất, nảy hai lần rồi nằm chờ
            a_ = palm_at(S, thr(n)); t1 = 1.02; b1, b2 = .46, .26; u = s - thr(n); A1, A2, A3 = A(-.30, R_, .50) * [k, 1, k], A(-.20, R_, .58) * [k, 1, k], floor_ * [k, 1, k]
            if u < t1: f = u / t1; return a_ * (1 - f) + A1 * f + A(0, 4 * f * (1 - f) * .62, 0)
            if u < t1 + b1: return fly(A1, A2, (u - t1) / b1, .20)
            if u < t1 + b1 + b2: return fly(A2, A3, (u - t1 - b1) / b2, .06)
            return mix(A3, cup(p, 'R'), smooth(8.02, 8.14, s))
        if f < 1: return fly(palm_at(S, thr(n)), palm_at(S2, thr(n) + air), f, rise)
        if i == 2 and S2 == 'R':     # quả 2 chuyền nhẹ sang trái trước khi cúi
            g0, g1 = 6.05, 6.42
            if s < g0: return cup(p, 'R')
            if s < g1: return fly(palm_at('R', g0), palm_at('L', g1) + side, (s - g0) / (g1 - g0), .13)
        elif i == 2 or n + 3 < N_: return cup(p, S2)
        e = smooth(5.6, 6.0, s) if i == 0 else 1.; return mix(cup(p, 'L') + side * e, inbag(p, i // 2), smooth(10.30, 10.46, s))

    def work(t):
        s = t * SEC; p = body(s)
        for i in range(3): ball(p, i, where(p, i, s), (s - T0) * 7 * pulse(s, T0, T0 + .2, END, END + 1.0))
        return m.skirts(p)
    C.bake('work', work, SEC); finish(h, 'npc_07', C)
