"""Chủ quán trọ (Madoc, Bác Hamo Nồi Đồng, Bác Gethin Quán Cuối): bụng tròn, râu má rậm, áo gi-lê cúc đồng, tạp dề vải trắng, khăn vắt vai, chùm chìa khóa; lau cái ca thiếc."""
from chu import *


def ca():
    """Ca thiếc nắp gập, quai bên phải (chỗ nắm ở 0, thân ca ở trước nắm tay)."""
    o = A(0, 0, .066); r = .046; q = [lathe([(0, -.066), (r * 1.10, -.066), (r * 1.12, -.058), (r * 1.02, -.050), (r, .045), (r * 1.06, .060), (r * 1.08, .064), (r * .98, .064), (r * .92, .050), (r * .92, -.040), (0, -.040)], 20, stuff=METAL, col=hexc('a9a69c')).map(None, o)]
    q[0].col *= np.where((q[0].n[:, [0, 2]] * (q[0].v - o)[:, [0, 2]]).sum(1) < -.01, .45, 1.)[:, None]
    for y in (-.030, .030): q.append(tube(ringpts(20, r * 1.035, None, y, o), np.tile([.0030, .0065], (20, 1)), 5, ref=ringout(20), closed=True, shape=SQ, stuff=METAL, col=BRASS))
    a = np.linspace(-1.25, 1.25, 11); q.append(tube(np.stack([0 * a, np.sin(a) * .046, .022 - np.cos(a) * .030 + .004], 1), np.tile([.0085, .0055], (11, 1)), 7, ref=(1, 0, 0), stuff=METAL, col=hexc('8f8c84'))); return join(q)


def khan():
    """Khăn lau túm giữa nắm tay: một búi thò lên trên, đuôi khăn xòe nếp rủ xuống dưới."""
    a = np.linspace(0, TAU, 41); f = lambda n, p: np.sin(a * n + p); row = lambda y, r, w, p=0.: np.stack([np.sin(a) * (r + w * f(5, p)), y + .10 * w * f(3, p) + 0 * a, np.cos(a) * (r + w * f(5, p)) * .8], 1); q = []
    for R in ([(-.035, .016, .003), (-.055, .026, .010), (-.080, .038, .016), (-.108, .046, .019), (-.135, .049, .020)], [(.034, .017, .003), (.050, .030, .008), (.066, .034, .009), (.078, .024, .007), (.083, .006, .002)]): G = np.stack([row(y, r, w, .3 * i) for i, (y, r, w) in enumerate(R)]); G[:, -1] = G[:, 0]; q.append(sheet(G, .0022, G * A(1, 0, 1), stuff=CLOTH, col=hexc('e9e0cc'), hem=False))
    q.append(tube([[0, -.040, 0], [0, .040, 0]], .017, 8, stuff=CLOTH, col=hexc('e0d6c0'))); q[0].col[np.abs(q[0].v[:, 1] + .122) < .008] *= A(.80, .42, .38); return join(q)


def chu_tro():
    h = Human(1.73, headk=1.13, wide=1.14, belly=.92, limb=1.10, seed=931); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'd9a27e'
    sink(h, .030); dau(h, dict(jaw=1.10, chin=.98, brow=.92, nose=1.22, nosew=1.34, cheek=1.25, fat=.72, age=.30, eye=1.04, open=.90, ear=1.06, iris='5a4a32', browup=.003, browthick=1.3, lips='a85c50', smile=1.6, ruddy=1.9, mouthw=1.18), SK)
    with fine(FINE[0], 5, 3): H.hairdo(h, hoi(.222, .212, .176, .142, .104), TOC, CHAN, ((140, .038, .0076, .06, .42), (120, .042, .0068, .16, .42)), 6, wild=.11)
    g = np.random.default_rng(8); e = np.array([[s * g.uniform(.060, .076), g.uniform(.012, .086), g.uniform(.0, .040)] for s in (1, -1) for _ in range(75)]); e = h.h['clay'].onto(e, .001); nn = h.h['clay'].slope(e); h.onhead(locks(e, nn * .5 + A(0, -.6, .25) + g.normal(size=e.shape) * .10, .036 * g.uniform(.7, 1.3, len(e)), .0060, .45, 5, 4, (0, -1, .2), .4, .08, 8, col=hexc(TOC) * .92, tipcol=hexc(CHAN), norm=nn, stuff=HAIR, keep=H.outside(h.h, .002))); ria(h, .0062, .036, bend=.5)
    h.trousers(col='54483e', low=.15, loose=.010, tris=4600); h.boots(.17, '3d2a1e', straps=1, buckle=BRASS, grow=.008); s_ = ao(h, amp=1.2, loose=.026); vs, v_ = ghi_le(h, [s_], .026, low=.93, neck=(.072, 1.480, .165), arm=(.205, 1.375, .060, .115), amp=.45, tris=6000); tay(h, SK, .14, 2, .0525, rr=(.0412, .0290), tris=2800)
    dinh(h, vs, [(.004, up(y), .5) for y in (1.295, 1.250, 1.205, 1.160)], .0080, BRASS); a = np.linspace(0, 1, 14); P = mat(vs, np.stack([.004 + .098 * k * a, up(1.205) - .040 * np.sin(PI * a) + .012 * a, 1 + 0 * a], 1), .005); M.add(tube(P, .0022, 4, stuff=METAL, col=GOLD), h.TR, eps=.03)      # dây đồng hồ
    # tạp dề vải thắt ngang bụng, dải buộc sau lưng
    p_, G = h.skirt(up(1.104), up(.38), .045, 7, .016, W, grow=.012, edgefn=lambda q: .10 * np.abs(q / 1.12) ** 5, a0=-1.12, a1=1.12, cols=46, rows=20, slot=3, thick=.005, trim='b9b2a2', trimw=.03, base=vs.core, bend=om(vs.core, .010, .014, 8)); T_ = unit(G[0] * A(1, 0, 1)); M.add(sheet(np.stack([G[0] + T_ * (.009 + e) + A(0, y, 0) for y, e in ((.016, -.004), (.010, 0), (-.012, .001), (-.020, -.003))]), .003, T_[None], stuff=CLOTH, slot=3, col=A(.86, .86, .86)), ['spine', 'hips'], eps=.03); b = h.band(vs.core, up(1.108), .036, .007, W, ['spine', 'hips'], lift=.027, stuff=CLOTH, slot=3); q = last(h)[0]; q.f = q.f[(q.v[:, 2] < .035)[q.f].any(1)]; n = lambda a: int(round(a / TAU * 40)) % 40
    for s in (1, -1): q = b[1][20] + b[2][20] * .012; M.add(sheet(np.stack([curve([q, q + A(s * .045, .022, -.020), q + A(s * .062, -.010, -.028), q + A(s * .012, -.006, -.010)], 9) + A(0, u, 0) for u in (-.010, 0, .010)], 1), .002, (0, 0, -1), stuff=CLOTH, slot=3), 'spine', soft=0)
    for i, (s, L) in enumerate(((.02, .24), (-.03, .19))): q = b[1][20] + b[2][20] * .014; dangle(h, 'dai%d' % i, 'spine', q, (s, -L, -.02), 1., .4, .5); put(h, sheet(np.stack([curve([q + A(u, 0, 0), q + A(s + u * 1.1, -L * .5, -.022), q + A(s * 1.6 + u * 1.3, -L, -.016)], 9) for u in (-.012, 0, .012)], 1), .002, (0, 0, -1), stuff=CLOTH, slot=3), 'dai%d' % i)
    tui_deo(h, b, n(-1.05), 'khoa', vong_khoa(6), (0, -.12, 0), out=.030)
    # khăn vắt vai trái
    f = np.linspace(0, 1, 26); P = vs.onto(curve(list(mat(vs, [[.118 * k, up(1.185), 1], [.120 * k, up(1.29), 1], [.118 * k, up(1.38), 1]], .012)) + [A(.116 * k, up(1.462), .01)] + list(mat(vs, [[.118 * k, up(1.38), -1], [.120 * k, up(1.29), -1], [.122 * k, up(1.20), -1]], .012)), 26), .012); P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4 * ((f > 0) & (f < 1))[:, None] + P * ((f == 0) | (f == 1))[:, None]; N = vs.slope(P); S_ = unit(np.cross(unit(np.gradient(P, axis=0)), N)); gg = np.stack([P + S_ * u * k + N * (.006 * np.sin(u * 160 + 3 * f) + .004)[:, None] for u in np.linspace(-.044, .044, 11)], 1); t_ = sheet(gg, .005, N[:, None], stuff=CLOTH, col=hexc('ece4d2')); r = np.tile(np.repeat(f, 11), 2); t_.col[:572] = mix(t_.col[:572], hexc('b0483a'), ((np.abs(np.abs(r - .5) - .43) < .012) | (np.abs(np.abs(r - .5) - .385) < .010))[:, None] * .9); M.add(t_, h.TR + ['claviL'], eps=.03)
    h.held(ca(), 'L'); h.held(khan())

    m, C = san(h, .0, dict(feet=((.04, .03), (.04, -.03)), hipr=.015, nod=-.02), dict(cuoi=.60, nheo=.30, lam=.25, may=.55))

    def cam_ca(p, at, shaft=(-.08, 1, .05), front=(-.9, 0, .45)): m.grip(p, 'L', at, shaft, front, elbow=(.85, -.6, -.55), curl=1.2)

    def arms(p, t, mode):
        o = .004 * wave(t)
        if mode == 'walk': a = np.cos(TAU * t); cam_ca(p, (.255, 1.05 + .008 * wave(t, 2), .285 - .03 * a)); b = p.glob('armR')[1] / k; m.grip(p, 'R', b + A(-.10, -.48, .07 + .19 * a), (-.05, .75, .65), elbow=(-.6, -.2, -1)); return
        cam_ca(p, (.245, 1.055 + o + (.03 * (wave(t, 1) * .5 + .5) if mode == 'talk' else 0), .325))
        if mode == 'talk': w = wave(t, 2, .1) * .5 + .5; m.grip(p, 'R', (-.29 - .05 * wave(t, 1), 1.07 + .14 * w, .35 + .03 * wave(t, 3)), (-.25, .75, .5 + .3 * wave(t, 2, .2)), elbow=(-.8, -.7, -.5))
        else: m.grip(p, 'R', (-.300, .955 + o, .150), (-.08, .85, .50), elbow=(-.8, -.2, -1.))
    common(m, C, arms, None, dict(stride=.50, lift=.06, sway=.036, width=.012), wspeed=1.05, secs=4.4)

    def lau(t):
        """Lau ca: khăn thọc vào lòng ca xoay sáu vòng, lau vành, rồi giơ ca lên nắng ngắm, hà hơi, gật."""
        on = 1 - smooth(.62, .68, t) + smooth(.95, 1., t); soi = pulse(t, .64, .75, .88, .98); a = TAU * 6 * t / .62 if t < .62 else 0.; p = m.pose(); m.trunk(p, .04 - .06 * soi + .008 * np.sin(a) * on, -.05 * soi, 0, (.010 * wave(t), -.012, 0), 0, 0, 0, (.24 - .36 * soi, .14 - .02 * soi, .10 * soi + .04 * wave(t, 1))); m.leg(p, 'L', .04, .04, yaw=.25); m.leg(p, 'R', .04, -.04, yaw=.32)
        cam_ca(p, mix(A(.135, 1.10, .350), A(.170, 1.42, .360), soi), unit(mix(A(-.32 + .06 * np.sin(a), 1, .10), A(-.05, 1, .15 + .3 * wave(t, 2)), soi)), unit(mix(A(-.95, -.2, .35), A(-.95, 0, .3), soi))); G, o = p.glob('itemL'); y = G @ A(0, 0, 1); f = G @ A(0, -1, 0); c = o / k + (f * .066 + y * .064) / k; d = unit(-y + G @ A(1, 0, 0) * .16 * np.sin(a) + f * .16 * np.cos(a)); at = c - d * (.052 - .012 * np.sin(a * 2)) 
        m.grip(p, 'R', mix(A(-.265, 1.02, .25), at, on), unit(mix(A(.2, .3, .9), d, on)), elbow=(-.85, .10 * on - .3, -.5)); return m.skirts(p)
    C.bake('work', lau, 8.0); xong(h, 'chu_tro', C, ('6e2f2c', 'e4d9c0', 'd9cfba', 'b0483a', W, '6a4a30'))
