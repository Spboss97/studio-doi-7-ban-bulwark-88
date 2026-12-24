"""Thợ giáp to lớn (Gorran Thước Dây, Torvald, Orlan Vai Rộng, Sigurd Đập Bẹp, Halvard Đánh Bóng): hói đỉnh, râu quai nón, thước dây vắt cổ, tay trái đội cái mũ sắt đang gò, tay phải cái búa con."""
from chu import *


def mu_sat():
    """Mũ sắt đang gò: chụp lên nắm tay, miệng mũ quay về cổ tay. Tâm ở 0, đỉnh ở +y."""
    a = np.linspace(0, TAU, 33); y = np.array([-.120, -.105, -.045, .015, .065, .098, .115]); r = np.array([.112, .108, .106, .100, .078, .045, .004]); G = np.stack([np.stack([np.sin(a) * q, np.full(33, e), np.cos(a) * q * 1.14], 1) for q, e in zip(r, y)]); G += (.004 * (noise(G.reshape(-1, 3) + 3, 34) - .5))[:, None].reshape(7, 33, 1) * unit(G)
    q = [sheet(G, .0035, G * A(1, 1, 1), stuff=METAL, col=STEEL * .92)]; q[0].col[33 * 7:33 * 14] *= .35      # lòng mũ tối
    q.append(tube(np.stack([np.sin(a[:-1]) * .1135, 0 * a[:-1] - .112, np.cos(a[:-1]) * .129], 1), np.tile([.0040, .013], (32, 1)), 6, ref=ringout(32), closed=True, shape=SQ, stuff=METAL, col=BRASS)); s = np.linspace(-1.35, 1.35, 15); q.append(tube(np.stack([0 * s, np.cos(s) * .222 - .106, np.sin(s) * .124], 1), np.tile([.009, .006], (15, 1)), 6, ref=(1, 0, 0), stuff=METAL, col=BRASS))
    q.append(tube([[0, -.100, .121], [0, -.135, .126], [0, -.172, .124]], [[.013, .004], [.011, .004], [.015, .004]], 8, ref=(1, 0, 0), n=6, stuff=METAL, col=STEEL * .85))
    for i in range(12): b = i / 12 * TAU + .13; q.append(lathe([(0, .0034), (.0030, .0024), (.0042, 0)], 6, stuff=METAL, col=BRASS * .9).map(frame((np.sin(b), 0, np.cos(b))) @ rot((1, 0, 0), PI / 2), (np.sin(b) * .1165, -.112, np.cos(b) * .132)))
    return join(q)


def bua():
    q = [tube([[0, -.115, 0], [0, .04, 0], [0, .150, 0]], [.0125, .0105, .0100], 9, n=7, stuff=WOOD, col=hexc('8a6238')), lathe([(.013, -.118), (.0155, -.108), (.0135, -.092)], 9, stuff=LEATHER, col=hexc('35231a')), box((0, .158, 0), (.026, .030, .040), None, .004, stuff=METAL, col=STEEL * .72)]
    q += [lathe([(0, -.066), (.0165, -.064), (.0185, -.056), (.0140, -.046), (.0105, -.018)], 12, stuff=METAL, col=STEEL * .9).map(rot((1, 0, 0), -PI / 2), (0, .158, 0)), lathe([(.0105, .018), (.0130, .044), (.0115, .056), (0, .064)], 12, stuff=METAL, col=STEEL * .9).map(rot((1, 0, 0), -PI / 2), (0, .158, 0))]; return join(q)


def chu_giap():
    h = Human(1.92, headk=1.07, wide=1.30, belly=.34, limb=1.30, seed=923); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'cb9270'
    sink(h, .034); dau(h, dict(jaw=1.22, chin=1.15, brow=1.25, nose=1.25, nosew=1.30, cheek=1.12, fat=.40, age=.34, eye=.98, open=.88, ear=1.12, iris='4e5f6e', browthick=1.7, lips='9a5a4c', smile=1.0, ruddy=1.5, mouthw=1.12), SK)
    with fine(FINE[0], 5, 3): H.hairdo(h, hoi(), TOC, CHAN, ((95, .034, .0084, .05, .45), (80, .036, .0078, .12, .45)), 4, wild=.07); beard(h, TOC, CHAN, .060, 158, .0078, mous=False, taper=.42, wild=.08); ria(h, .0060, .038)
    h.trousers(col='453d38', low=.22, loose=.010, tris=5000); h.boots(.34, '3f2c1f', straps=2, buckle=IRON, grow=.016); s_ = ao(h, amp=1.2); vs, v_ = ghi_le(h, [s_], .026, low=.93, neck=(.088, 1.475, .100), arm=(.212, 1.370, .064, .122), amp=.45, tris=5600)
    tay(h, SK, .14, 2, .0530, rr=(.0415, .0295), tris=2800); bb, G = tap_de(h, vs, top=1.33, low=.40, half=(.100, .175), under=[v_, s_], grow=.013, col=W, flare=.050, a=1.05); w = lambda x, y: (x * k, up(y), .40); dinh(h, bb, [w(x, 1.312) for x in np.linspace(-.088, .088, 6)], .0075, IRON * 1.2)
    b = h.band(vs.core, up(1.03), .046, .008, '2d1e14', ['hips', 'spine'], lift=.026); h.buckle(b[1][0], b[2][0], .029, IRON * 1.15, 'hips'); n = lambda a: int(round(a / TAU * 40)) % 40
    # kéo cắt da, kìm, cuộn dây đồng
    r_ = circ(11); keo = [tube(np.stack([np.cos(r_) * .017 + g * .017, np.sin(r_) * .021 - .008, 0 * r_ + .003 * g], 1), .0036, 5, closed=True, stuff=METAL, col=IRON) for g in (1, -1)] + [tube([[g * .013, -.026, .003 * g], [-g * .002, -.070, .003 * g], [-g * .004, -.170, .002 * g]], [[.0055, .003], [.0095, .003], [.0015, .0015]], 6, n=7, ref=(1, 0, 0), stuff=METAL, col=STEEL * .85) for g in (1, -1)]
    tui_deo(h, b, n(-1.15), 'keo', keo, (0, -.17, 0)); kim = [tube([[x, .03, 0], [x * 1.3, -.15, .01], [x * .5, -.23, .0]], [.0062, .0056, .0040], 7, n=9, stuff=METAL, col=IRON) for x in (-.017, .017)] + [tube([[0, -.142, -.010], [0, -.142, .024]], .0062, 7, stuff=METAL, col=IRON * .8)]; tui_deo(h, b, n(-1.65), 'kim', kim, (0, -.2, 0))
    c_ = [tube(ringpts(18, .032 - .002 * (i % 2), None, 0) @ rot((1, 0, 0), PI / 2) + A(0, -.040, .004 * (i - 1.5)), .0030, 4, closed=True, stuff=METAL, col=hexc('b5683a')) for i in range(4)]; tui_deo(h, b, n(1.35), 'day', c_, (0, -.08, 0)); h.pouch(b[1][n(1.95)], b[2][n(1.95)], (.095, .100, .055), '5a3b26')
    # thước dây vắt qua cổ, vạch đen, đầu bịt đồng
    q, nn = dai(h, bb, [tuple(z) for z in mat(bb, [[x * k, up(y), 1] for x, y in ((.112, 1.06), (.116, 1.14), (.114, 1.22), (.106, 1.31), (.098, 1.39))])] + [ (.092 * k, up(1.462), .02), (0, up(1.478), -.12), (-.092 * k, up(1.462), .02), ] + [tuple(z) for z in mat(bb, [[-x * k, up(y), 1] for x, y in ((.098, 1.39), (.106, 1.31), (.114, 1.22), (.118, 1.14))])], .0125 * k, W, h.TR + ['neck'], thick=.0022, lift=.006, drop=.004, n=120, stuff=CLOTH, slot=4); T = last(h)[0]; i = np.minimum(np.arange(len(T.v)) // 11, 119); s_ = np.arange(len(T.v)) % 11; T.col *= np.where((i % 10 == 0) | ((i % 2 == 0) & (s_ < 3)), .28, 1.)[:, None]
    for e, d, L in ((q[0], nn[0], .16), (q[-1], nn[-1], .20)):
        nm = 'thuoc' + str(int(L * 100)); dangle(h, nm, 'spine', e, (0, -L, .02), 1., .4, .6); y = np.linspace(0, 1, 12); s = unit(np.cross(A(0, 1, 0), d)); f = unit(d * [1, 0, 1]); g = np.stack([e + f * (.004 + .055 * np.sin(y * 1.4)[:, None] * .5) + A(0, -L, 0) * y[:, None] + s * u for u in np.linspace(-.0125, .0125, 5) * k], 1); t_ = sheet(g, .0022, f, stuff=CLOTH, slot=4); r = np.zeros(len(t_.v), int); r[:120] = np.tile(np.repeat(np.arange(12), 5), 2); t_.col *= np.where(r % 2 == 1, .55, 1.)[:, None]; put(h, [t_, box(g[-1].mean(0) + A(0, -.004, 0), (.028 * k, .014, .006), frame(f), .002, stuff=METAL, col=BRASS)], nm)
    # gối cắm kim trên cổ tay phải
    e = J['fore'] + (J['hand'] - J['fore']) * .80; nb = unit(A(.766, .643, 0)); c = Clay(e - .07, e + .07, .0045); c.ball(e + nb * .034 * k, (.028, .017, .024), 0, turn=frame(nb) @ rot((1, 0, 0), PI / 2)); pn = [c.part(420, stuff=CLOTH, slot=4)]; g = np.random.default_rng(4)
    for i in range(7): d = unit(nb + g.normal(size=3) * .55); o = e + nb * .040 * k + d * .012; pn += [tube([o, o + d * .022], .0008, 3, stuff=METAL, col=STEEL), lathe([(0, .0026), (.0022, .001), (.0018, -.001), (0, -.0018)], 6, stuff=GLOW if 0 else STONE, col=hexc(('d8b04a', 'c44a3a', 'e8e2d4')[i % 3])).map(None, o + d * .023)]
    M.add(join(pn).flip(), 'foreR', soft=0); cuffroll(h, .80, .0335, '4a2f1e', .0045, .020, bump=0.)
    h.held(bua()); h.sk.add('mu', 'handL', h.sk.at('itemL')); pad(h); X = np.stack([unit(np.cross(h.d2, A(0, 0, 1))), h.d2, unit(np.cross(unit(np.cross(h.d2, A(0, 0, 1))), h.d2))], 1); M.add(mu_sat().map(X, J['hand'] + h.d2 * .075 * k, 1.04), 'mu', soft=0)

    m, C = san(h, .05, dict(feet=((.05, .03), (.05, -.03)), hipr=.012), dict(cuoi=.42, nheo=.25, may=.45))

    def doi(p, at, along, palm=(-.5, .3, -.8), el=(.8, -.7, -.5)): m.hand(p, 'L', at, el, along=along, palm=palm, curl=1.25)

    def arms(p, t, mode):
        b = p.glob('armR')[1] / k; q_ = -np.cos(TAU * t) if mode == 'walk' else 0.; o = .004 * wave(t)
        if mode == 'talk': w = wave(t, 2, .1) * .5 + .5; m.grip(p, 'R', (-.30 - .04 * wave(t, 1), 1.02 + .14 * w, .36 + .03 * wave(t, 3)), (-.10, .80, .45 + .3 * wave(t, 2, .2)), elbow=(-.8, -.6, -.6))
        else: m.grip(p, 'R', b + A(-.09, -.48 + o, .10 - .17 * q_), (-.10, -.18, .75), elbow=(-.7, -.25, -1.1))
        doi(p, (.245, 1.065 + o, .285 + .02 * q_), (-.10, .62, .70))
    common(m, C, arms, None, dict(stride=.58, lift=.07, sway=.032, width=.012), wspeed=1.15, secs=4.8)

    def go(t):
        """Gò mũ: chín nhát búa nhẹ, xoay mũ một chút sau mỗi ba nhát, rồi nâng mũ lên ngắm và gật đầu."""
        x = np.clip(t / .66, 0, 1) * 9; u = x % 1.; on = 1 - smooth(.645, .70, t) + smooth(.955, 1., t); soi = pulse(t, .66, .76, .90, .985); ha = (1 - smooth(.0, .30, u) + smooth(.52, 1., u)) if t < .655 else 1.; turn = .5 * np.sin(TAU * np.floor(x / 3 + smooth(.80, 1., (x / 3) % 1.) * .999) / 3) if t < .66 else 0.
        p = m.pose(); hit = np.exp(-((u - .32) / .05) ** 2) * on; m.trunk(p, .10 - .10 * soi + .012 * hit, .06 * on - .10 * soi, 0, (0, -.018 - .003 * hit, 0), .02, 0, 0, (.26 - .26 * soi + .10 * np.sin(TAU * 3 * t) * pulse(t, .78, .81, .88, .91), .16 - .04 * soi, .10 * soi)); m.leg(p, 'L', .06, .07, yaw=.25); m.leg(p, 'R', .06, -.07, yaw=.35)
        doi(p, mix(A(.165, 1.085 - .004 * hit, .315), A(.150, 1.285, .400), soi), unit(mix(A(-.28 + .2 * turn, .42, .85), A(-.15 + .5 * wave(t, 3) * soi, .95, .25), soi)), palm=unit(A(-.75, .2 + .6 * turn, -.35))); G, o = p.glob('mu'); H0, w_ = p.glob('handL'); ax = H0 @ (h.d2); cen = w_ + ax * .075 * k; top = cen + unit(A(-.42, .85, .25)) * .118 * k
        at = top / k + A(-.045, .030 + .135 * ha, -.150 - .02 * ha); sh = unit(A(.20, -.10 + .75 * ha, 1. - .25 * ha)); m.grip(p, 'R', mix(A(-.30, 1.00, .26), at, on), unit(mix(A(-.1, .2, .9), sh, on)), (0, -1, .1), elbow=(-.9, -.25, -.55)); return m.skirts(p)
    C.bake('work', go, 7.6); xong(h, 'chu_giap', C, ('5d4a3a', 'c9b896', '6a4630', 'e2b84a', W, '4b3322'))
