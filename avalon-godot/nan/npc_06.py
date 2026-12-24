"""Chương 6, Bến Đò Đen: Corm, thuyền trưởng già vá lưới. Bụng phệ, chân gỗ, áo dầu vàng ướt mưa, đống lưới có phao trên vai như cái bờm, tẩu thuốc đỏ lửa."""
from npc import *

OIL, NET, CORK = 'b8862b', '7d8a7a', 'c28a52'


def cork(s=1., red=False): return lathe([(0, -.026), (.022, -.024), (.030, -.010), (.030, .010), (.022, .024), (0, .026)], 9, stuff=WOOD, col=hexc('b2452e' if red else CORK)).map(None, (0, 0, 0), s)


def mesh_lines(G, m, r=.0040, col='4c5a4e', every=1):
    """Mắt lưới quả trám trải trên lưới điểm G (hàng, cột): trả về các dây và chỗ (hàng, cột) của từng điểm."""
    R, C = G.shape[:2]; out = []; from_ = np.linspace(-R * .9, C - 1, m)
    for s in (1, -1):
        for c0 in from_:
            t = np.arange(R); c = c0 + t * .9 if s > 0 else (C - 1 - c0) - t * .9; ok = (c >= 0) & (c <= C - 1)
            if ok.sum() < 2: continue
            rr, cc = t[ok].astype(float), c[ok]; P = np.stack([ndi(G[..., i], rr, cc) for i in range(3)], 1); out.append((tube(P, r, 3, cap=False, stuff=CLOTH, col=hexc(col)), np.repeat(rr / (R - 1), 4), np.repeat(cc / (C - 1), 4)))
    return out


def ndi(M, r, c):
    from scipy import ndimage
    return ndimage.map_coordinates(M, [r, c], order=1)


def npc_06():
    h = Human(1.73, headk=1.15, wide=1.20, belly=1.0, limb=1.08, seed=263); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'c98a6c'
    face(h, dict(jaw=1.12, chin=.92, brow=1.1, nose=1.35, nosew=1.45, nosel=.95, cheek=1.08, fat=.85, age=.55, eye=1.08, open=.86, iris='4f7486', haircol='6a6a68', browcol='8f8f8a', browthick=1.9, lips='8e4f44', smile=.8, mouthw=1.1, ear=1.15, ruddy=1.7, long=.96), SK, hollow=0.)
    # râu quai nón và ria bạc muối tiêu, cằm cạo nhẵn
    people.beard(h, '55565a', 'a9a9a4', length=.075, n=40, wide=.0095, chin=False, mlong=.060, seed=8, wild=.10)
    g = np.random.default_rng(5); e = np.array([[s_ * g.uniform(.060, .084), g.uniform(.012, .135), g.uniform(-.015, .040)] for s_ in (-1, 1) for _ in range(34)] + [[g.uniform(-.065, .065), g.uniform(.02, .12), -.13] for _ in range(26)]); e = h.h['clay'].onto(e, .003); nn = h.h['clay'].slope(e); h.onhead(locks(e, nn * .75 + np.stack([np.sign(e[:, 0]) * .25, 0 * e[:, 0] - .75, 0 * e[:, 0]], 1), .058 * g.uniform(.7, 1.3, len(e)), .0105, .45, 5, 4, (0, -1, 0), .4, .25, 9, col=hexc('55565a'), tipcol=hexc('a9a9a4'), norm=nn, stuff=HAIR, keep=H.outside(h.h, .003)))
    # mũ dầu: vành trước lật ngược lên, vành sau dài che gáy
    c = h.h['clay'].like(); c.d -= .017; x, y, z = np.meshgrid(*c.ax, indexing='ij'); c.d = np.maximum(c.d, np.float32(.160 + .10 * np.clip(z, -.05, .10) - y)); h.onhead(c.part(1700, stuff=LEATHER, col=hexc(OIL)))
    a = circ(44); fr = .5 + .5 * np.cos(a); r = np.linspace(0, 1, 6); base = np.stack([np.sin(a) * .093, .160 + .10 * np.clip(np.cos(a) * .115 - .01, -.05, .10), -.014 + np.cos(a) * .118], 1); d = ringout(44); flip = smooth(.52, .80, fr); wid = .050 + .070 * (1 - fr) ** 1.3; Gb = np.stack([base + d * (wid * (q * (1 - flip) + flip * .30 * np.sin(q * PI * .5)))[:, None] + A(0, 1, 0) * (wid * (-(q ** 1.3) * .62 * (1 - flip) + flip * 1.15 * q))[:, None] for q in r]); Gb = np.concatenate([Gb, Gb[:, :1]], 1); s = sheet(Gb, .0055, None, stuff=LEATHER, col=hexc(OIL) * .94); h.onhead(s); h.onhead(tube(Gb[-1, :-1], .0045, 4, closed=True, stuff=LEATHER, col=hexc('7d5a1c'))); h.onhead(tube(base + d * .004 + A(0, .006, 0), np.tile([.004, .011], (44, 1)), 5, ref=d, closed=True, stuff=LEATHER, col=hexc('5d4218')))
    # tẩu thuốc ở mép trái
    q = h.h['clay'].hit(A(.018, .036, .14)[None], A(0, 0, -1), 0.)[0]; b0 = q + A(.030, -.026, .085); h.onhead(join([tube(curve([q + A(-.004, .001, -.012), q + A(.010, -.002, .025), q + A(.022, -.016, .062), b0 + A(0, -.006, 0)], 8), np.linspace(.0042, .0065, 8), 6, stuff=WOOD, col=hexc('2c1b12')), lathe([(0, -.016), (.014, -.012), (.0185, .004), (.0175, .030), (.0145, .032), (.0125, .022), (0, .020)], 11, stuff=WOOD, col=hexc('6b3820')).map(None, b0), lathe([(.0125, .024), (.006, .028), (0, .027)], 9, stuff=GLOW, col=hexc('ff7a2a'), glow=.8).map(None, b0)]))
    # quần nỉ; chân trái ủng cao, chân phải cụt dưới gối: cốc da và cọc gỗ tiện
    h.trousers(col='39424c', low=.10, tris=4600, loose=.004); tq = last(h)[0]; cut = tq.v[:, 1] < .40 * k; bad = ((cut & (tq.v[:, 0] < 0)) | (tq.v[:, 1] < .33 * k))[tq.f].any(1); tq.f = tq.f[~bad]
    s0 = len(M.parts); h.boots(.40, '3a2a20', straps=1, buckle=BRASS * .7, grow=.034); il = [h.sk.i(b_) for b_ in ('shinR', 'footR', 'toeR')]; M.parts[s0:] = [q for q in M.parts[s0:] if q.w[:, il].sum() < .5 * q.w.sum()]
    px, pz = -J['foot'][0], (J['shin'][2] + J['foot'][2]) / 2; w = lathe([(0, 0), (.026, 0), (.028, .012), (.024, .022), (.022, .10), (.030, .125), (.024, .150), (.027, .22), (.040, .255), (.034, .275), (.052, .300), (.058, .325), (0, .325)], 14, stuff=WOOD, col=hexc('8c6238')); M.add(w.map(None, (px, 0, pz), k), 'shinR'); M.add(lathe([(0, -.002), (.0300, -.002), (.0305, .030), (.027, .032)], 14, stuff=METAL, col=BRASS * .8).map(None, (px, 0, pz), k), 'shinR')
    M.add(lathe([(.050, .305), (.066, .318), (.076, .38), (.080, .445), (.074, .450), (.066, .40), (0, .36)], 16, stuff=LEATHER, col=hexc('5a3a24')).map(None, (px, 0, pz), k), 'shinR')
    for y in (.345, .415): M.add(tube(ringpts(16, .077 if y > .4 else .073, None, y, (px / k, 0, pz / k)) * k, np.tile([.004, .011], (16, 1)), 5, closed=True, ref=ringout(16), stuff=LEATHER, col=hexc('36231a')), 'shinR')
    h.sk.add('tipR', 'shinR', (px, 0, pz))
    # áo len sọc, áo dầu dài mở trước, cổ dựng
    sh = h.shirt(.012, .90, .010, .95, col='35506a', amp=.7, tris=6500, arms=False, open_neck=1.47); smear(last(h)[0], '22384c', .5, 14.)
    h.skirt(up(1.00), up(.80), .02, 6, .008, '35506a', grow=.018, rows=8, cols=44); b, p, n = h.band(sh.core, up(1.00), .034, .007, '3a281c', ['hips', 'spine'], lift=.024); h.buckle(p[0], n[0], .026, BRASS, 'hips')
    with fine(.72): co = h.shirt(.026, .97, .026, .95, col=OIL, amp=1.5, tris=10500, stuff=LEATHER, open_neck=1.475)
    q = last(h)[0]; ctr = q.v[q.f].mean(1); vv = lambda y: np.interp(y, [up(.93), up(1.15), up(1.36), up(1.47)], [.125, .098, .070, .060]) * k * 1.0; q.f = q.f[~((np.abs(ctr[:, 0]) < vv(ctr[:, 1])) & (ctr[:, 2] > .0))]; smear(q, '6f5320', .55, 9.); smear(q, 'dcb257', .4, 13., seed=4.)
    ct, G = h.skirt(up(1.02), up(.43), .135, 8, .017, OIL, grow=.046, a0=.52, a1=TAU - .52, rows=16, cols=58, trim='7d5a1c', trimw=.05, thick=.006, stuff=LEATHER); smear(ct, '6f5320', .55, 9.); smear(ct, 'dcb257', .4, 13., seed=4.)
    for g_ in (1, -1): y = np.linspace(up(.97), up(1.44), 10); P = co.core.hit(np.stack([g_ * (vv(y) + .006), y, 0 * y + .5], 1), A(0, 0, -1), .008); M.add(tube(P, np.tile([.0055, .017], (10, 1)), 6, ref=co.core.slope(P), shape=SQ, stuff=LEATHER, col=hexc('8f6a22')), h.TR, eps=.03)
    for i, y in enumerate((1.06, 1.16, 1.26)): q = co.core.hit(A(.030 + np.interp(up(y), [up(.93), up(1.36)], [.125, .070]) * k, up(y), .5)[None], A(0, 0, -1), .012)[0]; M.add(tube([q - A(0, .017, 0), q + A(0, .017, 0)], .0075, 6, stuff=WOOD, col=hexc('4b321c')), h.TR)
    h.hands(skin=SK, tris=2700)
    # ống nhòm đồng và móc dây bên hông trái
    q = p[7] + n[7] * .100; dangle(h, 'glass', 'hips', q, (0, -.18, 0), 1., .35, .7); put(h, [lathe([(0, 0), (.017, 0), (.018, -.07), (.022, -.075), (.022, -.145), (.027, -.150), (.027, -.215), (.020, -.215), (0, -.205)], 11, stuff=METAL, col=BRASS), tube([[0, .03, 0], [0, 0, 0]], .004, 4, stuff=LEATHER, col=hexc('3a281c'))], 'glass', None, q)
    # đống lưới trên vai: ba cuộn to, phao bần, và tấm lưới rủ sau lưng
    ro = []
    for i, (r_, y, th, zz) in enumerate(((.178, 1.468, .046, -.030), (.140, 1.510, .040, -.034), (.194, 1.440, .038, -.040))):
        a = circ(40); wob = .010 * np.sin(5 * a + i * 2); fd = 1 - .30 * np.exp(-((a - PI) / 2.9) ** 8) * 0; P = np.stack([np.sin(a) * (r_ + wob) * 1.06, up(y) / k + .030 * -np.cos(a) - .022 * (np.cos(a) > 0) * np.cos(a) + .008 * np.sin(3 * a + i), zz + np.cos(a) * (r_ + wob) * .86], 1) * k; t_ = tube(P, th * k * (1 + .12 * np.sin(7 * a + i)), 10, ref=np.stack([np.sin(a), .5 + 0 * a, np.cos(a)], 1), closed=True, stuff=CLOTH, col=hexc(NET) * (.62 - .06 * i)); ro.append(t_)
        for j in range(12):      # dây lưới quấn chéo trên cuộn
            a0 = j / 12 * TAU; s_ = np.linspace(0, 1, 9); aa = a0 + s_ * 1.15; Pc = np.stack([np.interp(aa % TAU, np.r_[a, TAU], np.r_[P[:, l], P[:1, l]]) for l in range(3)], 1); e1 = np.stack([np.sin(aa), .4 + 0 * aa, np.cos(aa)], 1); e1 = unit(e1); e2 = unit(np.cross(e1, np.stack([np.cos(aa), 0 * aa, -np.sin(aa)], 1))); ph = s_ * TAU * .9 + j; ro.append(tube(Pc + (e1 * np.cos(ph)[:, None] + e2 * np.sin(ph)[:, None]) * th * k * 1.10, .0052, 4, cap=False, stuff=CLOTH, col=hexc(NET) * (.95 + .1 * (j % 3))))
    M.add(join(ro), ['chest', 'claviL', 'claviR'], eps=.06)
    g = np.random.default_rng(11); fl = []
    for i in range(15): a = (i + .5) / 15 * TAU + g.normal() * .08; r_ = .236 + .012 * (i % 2); fl.append(cork(g.uniform(.95, 1.2), i % 4 == 0).map(rot((0, 1, 0), a) @ rot((0, 0, 1), PI / 2 + g.normal() * .4), A(np.sin(a) * r_ * 1.03, up(1.478) / k + .030 * -np.cos(a) - .02 * max(np.cos(a), 0) + .025 * (i % 2), -.036 + np.cos(a) * r_ * .87) * k))
    put(h, fl, 'chest')
    n0 = len(M.parts); G, W, T, U = h.cape(up(1.44), up(.66), 2.5, .17, NET, 6, .020, lift=.060, segs=3, rows=13, cols=31, stiff=.6); del M.parts[n0:]
    for q, r_, c_ in mesh_lines(G, 17): M.add(q, w=W(r_, (c_ - .5) * 2.5))
    c_ = np.linspace(0, 1, 26); P, N = h.on_sheet(G, np.full(26, .995), c_, .0); M.add(tube(P, .0068, 5, cap=False, stuff=CLOTH, col=hexc('5f6a5a')), w=W(np.repeat(np.full(26, .995), 6), np.repeat((c_ - .5) * 2.5, 6)))
    for i in range(9): u_ = (i + .5) / 9; P, N = h.on_sheet(G, [.985], [u_], .0); q = cork(1.0, i % 3 == 1).map(rot((0, 0, 1), PI / 2) @ rot((1, 0, 0), .2), P[0]); M.add(q, w=W(np.full(len(q.v), .985), np.full(len(q.v), (u_ - .5) * 2.5)))
    # mảnh lưới đang vá: treo ở tay trái, ba khớp tự rủ; kim xương ở tay phải
    at = h.sk.at('itemL'); pts = [at + A(0, -.02 - .15 * i, 0) for i in range(5)]; ch = h.sk.chain('mend', 'itemL', pts, .02, stiff=.35, drag=.4, grav=.9, kind='cape')
    for m_ in M.parts: m_.w = np.pad(m_.w, ((0, 0), (0, len(h.sk.names) - m_.w.shape[1])))
    r_, c_ = np.linspace(0, 1, 11), np.linspace(-1, 1, 13); Gm = np.stack([np.stack([c_ * (.020 + .150 * min(v * 2.2, 1) ** .7), np.full(13, -.02 - .56 * v) - .03 * np.abs(c_) * v, .035 * np.sin(c_ * 6) * (1 - .3 * v)], 1) for v in r_]) + at
    for q, rr, cc in mesh_lines(Gm, 13, .0030, '95a08c'): M.add(q, w=along(h.sk, q, ch, rr))
    e = tube(Gm[-1], .0060, 5, cap=False, stuff=CLOTH, col=hexc('5f6a5a')); M.add(e, w=along(h.sk, e, ch, np.ones(len(e.v)))); M.add(tube([at + A(0, .03, 0), at, at - A(0, .05, 0)], .016, 7, stuff=CLOTH, col=hexc(NET) * .8), 'itemL')
    for i in range(4): q = cork(.9, i == 2).map(rot((0, 0, 1), PI / 2), Gm[-1, 1 + i * 3]); M.add(q, w=along(h.sk, q, ch, np.ones(len(q.v))))
    h.held(join([slab(np.array([[-.011, -.075], [.011, -.075], [.0125, .06], [.006, .10], [0, .125], [-.006, .10], [-.0125, .06]]), .005, .0015, stuff=BONE, col=hexc('e6dcc0')).map(None, (0, .012, 0), 1.45), tube(ringpts(10, .0165, .0085), .0055, 4, closed=True, stuff=CLOTH, col=hexc('95a08c')), tube(ringpts(10, .0165, .0085, .022), .0055, 4, closed=True, stuff=CLOTH, col=hexc('95a08c'))]))
    h.sk.meta['lights'] = [dict(bone='head', off=[.05, .01, .26], col='ff7a36', range=1.6, power=.30)]

    class Peg(Mover):
        def leg(s, p, side, dx=0., z=0., y=0., pitch=0., yaw=.16, knee=None, toe=None):
            if side == 'L': return Mover.leg(s, p, side, dx, z, y, pitch, yaw, knee, toe)
            p.limb('thighR', 'shinR', 'tipR', s.sk.at('tipR') + A(-dx, y, z) * s.k, (-.25, 0, 1), (0, 0, 1)); return p
    m = Peg(h, .10, dict(feet=((.04, .07), (.05, -.03)), shift=.030, hipr=-.03)); C = hop(h, dict(cuoi=.18, cau=.2))

    def left(p, at_): m.grip(p, 'L', at_, (0, 1, .05), (0, 0, 1), elbow=(.9, -.6, -.45))
    def needle(p, at_, d): m.grip(p, 'R', at_, d, (0, .3, 1), elbow=(-.9, -.6, -.45))

    def arms(p, t, mode):
        b = .004 * wave(t, 2 if mode == 'walk' else 1); left(p, (.31, 1.18 + b, .36 + (.03 * wave(t, 1) if mode == 'walk' else 0)))
        if mode == 'walk': q = -np.cos(TAU * t); b_ = p.glob('armR')[1] / k; needle(p, b_ + A(-.13, -.42, .12 - .15 * q), (.25, .45, .85))
        elif mode == 'talk': w = wave(t, 1) * .5 + .5; needle(p, (-.36 - .05 * wave(t, 2), 1.16 + .14 * w, .36), (.10 + .4 * wave(t, 2), .85, .45))
        else: needle(p, (-.29, 1.13 + b, .33), (.55, .55, .55))
    common(m, C, arms, None, dict(stride=.46, lift=.060, bob=.024, sway=.046, width=.03, lean=.03), wspeed=.80, secs=5.4)

    def work(t):
        """Nâng mảnh lưới, luồn kim qua mắt lưới ba lần, mỗi lần kéo chỉ ra xa rồi giật nút; ngẩng lên rít một hơi tẩu, nhìn ra biển."""
        w_ = pulse(t, .02, .09, .70, .78); puff = pulse(t, .74, .82, .93, .995); q = np.clip((t - .08) / .62, 0, 1) * 3; f = q % 1. if q < 3 else 1.; q_ = kf(f, (0, .22, .40, .72, .84, 1.), np.array([[-.10, 1.20, .47], [.07, 1.13, .50], [.09, 1.07, .47], [-.34, 1.24, .42], [-.29, 1.20, .42], [-.10, 1.20, .47]])); tug = np.exp(-((f - .74) / .05) ** 2) * w_
        rest = A(-.29, 1.13, .33); R_ = mix(rest, q_, w_); L_ = mix(A(.31, 1.18, .36), A(.17, 1.33 + .012 * tug, .42 - .01 * tug), w_); d = mix(A(.55, .55, .55), kf(f, (0, .22, .40, .72, 1.), np.array([[.85, -.35, .35], [.90, -.30, .15], [.55, -.70, .40], [-.10, .75, .60], [.85, -.35, .35]])), w_)
        p = m.pose(); m.trunk(p, .10 * w_ - .09 * puff, .10 * w_ - .06 * tug - .12 * puff, -.02 * tug, (.030, -.012, 0), 0, .03 * w_, -.03, (.24 * w_ - .16 * puff, .12 * w_ + .10 * (R_[0] + .29) * w_ - .34 * puff, .06 * w_)); m.leg(p, 'L', .04, .08, yaw=.28); m.leg(p, 'R', .05, -.03); left(p, L_); needle(p, R_, d); return m.skirts(p)
    C.bake('work', work, 8.4); finish(h, 'npc_06', C)
