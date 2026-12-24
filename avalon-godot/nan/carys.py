"""Carys, 30 tuổi, thợ khâu buồm ở làng chài Sóng Ru, con gái ruột bà Nesta, chị nuôi của Mari (LICH-DEM.md).
Mặt: carys_mau.py. Tóc nâu đỏ dày tết lỏng, từng lọn có xương bay theo gió. Áo vải xanh biển, áo chẽn da, váy hai lớp, khăn len, thắt lưng đồ nghề.
python3 carys.py      RAYS=12 khi thử      DAU=1: chỉ nửa người trên"""
from npc import *
import mau, xuong, lang_chai as lc, trimesh
from mari import soft_face, _sculpt, FACE as BASE
import mari_than
from scipy.spatial import cKDTree
H = mau.H
FACE = dict(BASE, iris='5b7d6a', haircol='4a2416', lash=.40, young=.2, jaw=.92)
DARK, LIGHT, TIP = '33170f', '7c3b22', '94502e'; SK = 'b0825f'; BLUE, HIDE, ROPE = '3c5c74', '6a4329', 'a58c62'


class Than(mari_than.Mari):
    def rows(s, grow=0.):
        k, up, g = s.k, s.up, grow      # người lớn, khỏe: vai ngang, hông nở, eo rõ; tỉ lệ đo theo khuôn mẫu của chủ dự án
        R = [(.83, .180, .122, -.008), (.90, .193, .131, -.015), (.96, .181, .123, -.012), (1.03, .140, .102, .000), (1.09, .116, .092, .004), (1.15, .120, .097, .005), (1.22, .139, .106, .004), (1.29, .156, .110, .001), (1.37, .162, .102, -.006), (1.43, .108, .077, -.014), (1.485, .058, .056, -.020)]; return [(up(y), x * k + g, z * k + g, c * k) for y, x, z, c in R]


def mane(h, mm, seed=21):
    """Tóc dày rẽ lệch, chải phồng qua tai và gáy, gom về gốc bím bên phải; mấy lọn dài hai bên mặt và sau gáy để thả."""
    cl = h.h['clay']; g = np.random.default_rng(seed); O = A(0, .115, -.012); pull = lambda q: (setattr(q, 'v', mm.pull(q.v)), q)[1]; C = lc.C_; out = []; h.onhead(pull(H.cap(h.h, lc.hairline, .0035, 5000, mix(C(DARK), C(LIGHT), .30) * .85))); PX = .010; root = A(-.034, .050, -.092)

    def strand(pts, w, lift, c, n=24, puff=.010):
        d = unit(curve([unit(p - O) for p in pts], n)); t = np.linspace(0, 1, n); P = cl.hit(O + d * .26, -d, 0); nn = cl.slope(P); P = P + nn * (lift * smooth(0, .08, t) + .0015 + puff * np.sin(PI * np.clip(t * 1.05, 0, 1)) ** .8)[:, None]; P = ndimage.gaussian_filter1d(P, 1.2, axis=0, mode='nearest'); W = w * (.45 + .65 * np.sin(PI * np.clip(.08 + .80 * t, 0, 1))); shade = (.74 + .26 * smooth(0, .25, t)) * (1 - .12 * smooth(.75, 1, t)); return lc.ribbon(P, W, nn, c * g.uniform(.82, 1.14) * np.repeat(shade, 3)[:, None] * np.tile([.84, 1.05, .84], n)[:, None], int(g.integers(1e6)))
    for lay, (N, w) in enumerate(((165, .0062), (200, .0044), (170, .0025))):
        for s in (1, -1):
            for i in range(N):
                u = g.random() ** .95; z0 = .084 - .172 * u; top = A(PX * (1 - .5 * u) - s * .0050, .226 - .036 * (1 - smooth(0, .34, u)) - .070 * smooth(.45, 1, u), z0); j = g.normal(size=(4, 3)) * (.0022 + .0013 * lay); c = mix(C(DARK), C(LIGHT), .12 + .88 * g.random() ** 1.3)
                p = [top, A(s * (.040 + .012 * np.sin(PI * u)), .188 + .020 * np.sin(PI * min(u * 1.2, 1)) - .030 * smooth(.6, 1, u), .066 - .150 * u), A(s * (.068 - .014 * smooth(.6, 1, u)), .150 + .012 * u - .035 * smooth(.6, 1, u), .036 - .125 * u), A(s * (.074 - .030 * smooth(.4, 1, u)), .100 + .010 * g.random(), -.018 - .075 * u), A(s * (.052 - .025 * u), .066 + .012 * g.random(), -.078), root]
                for m_ in range(4): p[m_ + 1] = p[m_ + 1] + j[m_]
                out.append(strand(p, w * g.uniform(.65, 1.2), .0030 + .0024 * lay + .0015 * g.random(), c))
    for s in (1, -1):
        for i in range(230):      # chân tóc trước chải ôm thái dương, qua trên tai
            u = g.random(); y0 = .192 - .074 * u; z0 = np.interp(y0, [.112, .134, .159, .186, .194], [.026, .050, .064, .078, .088]) - .002; x0 = np.interp(y0, [.112, .134, .159, .186, .194], [.072, .066, .058, .030, .004]); c = mix(C(DARK), C(LIGHT), .1 + .9 * g.random() ** 1.3); j = g.normal(size=(3, 3)) * .0022
            p = [A(s * x0, y0 + .004, z0), A(s * (.074), .118 + .040 * (1 - u) + .008, .024 - .012 * u) + j[0], A(s * .076, .112 + .022 * (1 - u), -.022) + j[1], A(s * .060, .074 + .012 * (1 - u), -.066) + j[2], root]; out.append(strand(p, .0040 * g.uniform(.5, 1.3), .0022 + .002 * g.random(), c, puff=.0065))
        for i in range(170):      # mái rẽ phủ xuống góc trán, vắt ra sau tai
            u = g.random(); c = mix(C(DARK), C(LIGHT), .15 + .85 * g.random() ** 1.2); j = g.normal(size=(4, 3)) * .0018
            p = [A(PX - s * .003, .211 - .010 * u, .070 - .018 * u), A(s * (.026 - .004 * u), .196 + .010 * u, .084 - .012 * u) + j[0], A(s * (.056 + .003 * u), .164 + .016 * u, .064 - .010 * u) + j[1], A(s * .074, .124 + .018 * u, .018 - .010 * u) + j[2], A(s * .072, .096 + .014 * u, -.034) + j[3], root]; out.append(strand(p, .0046 * g.uniform(.4, 1.2), .0030 + .0035 * g.random(), c, 28, .010))
        for i in range(150):      # tóc gáy chải ngược lên và sang gốc bím
            u = g.random(); c = mix(C(DARK), C(LIGHT), .05 + .7 * g.random() ** 1.3); j = g.normal(size=(2, 3)) * .002; p = [A(s * (.070 - .045 * u), .084 - .044 * u, -.040 - .044 * u), A(s * (.052 - .034 * u), .062 - .016 * u, -.072 - .016 * u) + j[0], A(-.006, .054, -.094) + j[1], root]; out.append(strand(p, .0042 * g.uniform(.5, 1.3), .0018 + .002 * g.random(), c, 16, .004))
    for i in range(420):      # đỉnh đầu và sau đầu đổ xuống gốc bím
        x = g.uniform(-1, 1); a = abs(x); c = mix(C(DARK), C(LIGHT), .1 + .9 * g.random() ** 1.3); j = g.normal(size=(3, 3)) * .0028; y0 = g.uniform(.178, .222); p = [A(.006 + x * .040, y0, -.040 - .45 * (.222 - y0)), A(.004 + x * .066, .158, -.092 + .030 * a) + j[0], A(x * .056 - .006, .112, -.106 + .020 * a) + j[1], A(-.020 + x * .024, .074, -.098) + j[2], root]; out.append(strand(p, .0060 * g.uniform(.4, 1.2), .0026 + .004 * g.random(), c, puff=.011))
    n_ = 170; z = g.uniform(-.004, .082, n_); y = np.interp(z, [-.004, .008, .020, .036, .052, .066, .080], [.122, .110, .106, .115, .134, .159, .186]) + g.uniform(-.004, .008, n_); sd = g.choice([-1., 1.], n_); x = np.interp(z, [0, .05, .066, .082], [.074, .060, .048, .002]) * sd; b0 = np.stack([x, y, z], 1); d = unit(b0 - O); P = cl.hit(O + d * .26, -d, .0006); nn = cl.slope(P); dr = unit(np.stack([sd * .55, -.05 - .4 * (z < .055), -.75 + 0 * z], 1) + g.normal(size=(n_, 3)) * .16); dr = unit(dr - nn * (dr * nn).sum(1, keepdims=True) + nn * .02)
    with fine(1., 8, 3): out.append(locks(P, dr, g.uniform(.014, .028, n_), .00030, .3, 8, 3, (0, -1, 0), .15, .5, 9, col=C(LIGHT) * .8, tipcol=C(LIGHT), stuff=HAIR))
    h.onhead(pull(join(out))); k, hd = h.hk, h.J['head']
    # lọn thả: mỗi lọn một chuỗi xương
    for name, o, away, L, r, tilt in (('locL', (.060, .172, .044), A(.55, 0, .20), .235, .0115, .5), ('locR', (-.056, .176, .048), A(-.55, 0, .25), .200, .0100, -.4), ('locTL', (.071, .134, .000), A(.75, 0, -.1), .190, .0082, .9), ('locTR', (-.071, .138, .004), A(-.75, 0, -.1), .165, .0075, 1.4), ('locG', (.040, .070, -.088), A(.35, 0, -.6), .180, .0095, .2)):
        o = mm.pull(cl.onto(np.array([o]), .004))[0]; t = np.linspace(0, 1, 34); ax = o + away * .034 * np.sin(np.clip(t * 1.6, 0, 1) * PI / 2)[:, None] * [1, 0, 1] + np.stack([0 * t, -L * t + .012 * np.sin(PI * np.clip(t * 4, 0, 1)), 0 * t], 1); s_ = np.sign(o[0]) or 1.; lim = .073 - .16 * np.maximum(.05 - ax[:, 1], 0) * (o[2] > .02); ax[:, 0] = np.where((ax[:, 2] > -.05) & (ax[:, 1] > .0), s_ * np.maximum(ax[:, 0] * s_, lim), ax[:, 0]); ax = ndimage.gaussian_filter1d(ax, 2., axis=0, mode='nearest'); wv = lambda q, am: am * (smooth(.10, .55, t))[:, None] * np.stack([np.sin(t * 9.5 + q), 0 * t, np.cos(t * 9.5 + q)], 1); ax = ax + wv(tilt, .0085); parts = []; pts = [ax[i] for i in (0, 11, 22, 33)]
        for i in range(150):      # nhiều sợi mảnh, lượn sóng riêng, ngọn thưa
            a, q_ = g.uniform(0, TAU), g.random() ** .5; tw = a + 2.2 * t; off = r * q_ * (.30 + .80 * np.sin(PI * np.clip(t * .74 + .12, 0, 1)) ** .8 + .35 * t ** 2)[:, None] * np.stack([np.cos(tw), 0 * t, np.sin(tw)], 1); P = ax + off + wv(tilt + g.normal() * .8, .0032 * g.random()); nn = unit(np.stack([np.cos(tw), .15 + 0 * t, np.sin(tw)], 1)); m = int(34 * g.uniform(.58, 1)); P = P[:m:2]; m2 = len(P); parts.append(lc.ribbon(P, r * g.uniform(.05, .15) * (1 - .85 * np.linspace(0, 1, m2) ** 2.5), nn[:m:2], mix(C(DARK), C(LIGHT), .1 + .9 * g.random() ** 1.2) * g.uniform(.8, 1.15) * np.repeat(.62 + .38 * smooth(0, .22, np.linspace(0, 1, m2)), 3)[:, None] * np.tile([.88, 1.04, .88], m2)[:, None], int(g.integers(1e6))))
        bone = h.sk.chain(name, 'head', [hd + p * k for p in pts], .006, stiff=.8, drag=.34, grav=.35, kind='hair'); q = join(parts); i_ = cKDTree(ax).query(q.v)[1] / 33.; q = q.map(None, hd, k); h.M.add(q, w=along(h.sk, q, bone, np.clip(i_ * 1.05 - .05, 0, 1), 'head'))


def carys():
    h = Than(1.73, fem=1., headk=.965, wide=.98, limb=.94, bust=.80, leg=1.0, seed=611); k = h.k; J = h.J; up = h.up; M = h.M; sk = h.sk; lc.sink(h, .024); H.sculpt = soft_face
    try: mm = mau.like(h, 'carys', FACE, SK)
    finally: H.sculpt = _sculpt
    mane(h, mm); bm, F = lc.dress(h, mm.tone, linen=BLUE, vest=HIDE, felt='573521', square=(.074, 1.386)); al = lc.whole(h) if hasattr(lc, 'whole') else None; lc.plait(h, DARK, LIGHT, TIP, name='bim', long=1.25, side=-1, seed=5, over=al)
    if os.environ.get('DAU'): xuong.them(h); m = Mover(h, 0., {}); C = xuong.Clips(sk); xuong.thu(C, m); finish(h, 'carys_dau', C); return

    # ---- chân, ủng, váy hai lớp thả bằng Blender
    from vai import drape
    h.legs_bare(SK); h.boots(.17, '4b3324', straps=1, grow=.005); a = np.linspace(PI, PI + TAU, 121); r0, _ = h.ring(h.trunk, up(1.01), 96, lift=.016); an = np.arctan2(r0[:, 0], r0[:, 2]) % TAU; o_ = np.argsort(an); R0 = np.interp(a % TAU, np.r_[an[o_] - TAU, an[o_], an[o_] + TAU], np.tile(np.hypot(r0[o_, 0], r0[o_, 2]), 3)); Qa = a % TAU

    def pleats(y0, y1, rows, n, flare, amp, lift, seed, hem=None):
        T, Q = np.meshgrid(np.linspace(0, 1, rows), a, indexing='ij'); ph = np.random.default_rng(seed).random(4) * TAU; f = np.sin(Q * n + ph[0] + .7 * np.sin(Q * 2 + ph[1])) + .30 * np.sin(Q * (n * 2 + 1) + ph[2]); R = R0[None] + lift + flare * T ** .80 + amp * f * smooth(0, .5, T) * (.35 + .65 * T); Y = y0 + (y1 - y0) * T + (0 if hem is None else hem(Q % TAU) * T); return np.stack([np.sin(Q) * R, Y, np.cos(Q) * R * .95], -1)
    lift_ = lambda Q: .085 + .060 * np.cos(Q) + .010 * np.sin(Q * 5)
    g1 = pleats(up(1.01), up(.17), 34, 11, .175, .046, .002, 15); g2 = pleats(up(1.03), up(.22), 34, 9, .205, .044, .019, 19, lift_); pin = np.zeros(g1.shape[:2]); pin[0] = 1; pin[1] = .6
    pt = np.linspace(0, 1, 14); q = circ(48); pr = np.interp(pt, [0, .25, 1], [.128, .196, .270]) * k; py = up(.97) + (.12 - up(.97)) * pt; pv = np.stack([np.sin(q)[None] * pr[:, None], np.repeat(py[:, None], 48, 1), np.cos(q)[None] * pr[:, None] * .90], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(13), np.arange(48), indexing='ij'); n0 = (i * 48 + j).ravel(); n1 = (i * 48 + (j + 1) % 48).ravel(); pf = np.concatenate([np.stack([n0, n0 + 48, n1], 1), np.stack([n1, n0 + 48, n1 + 48], 1)]); tp = h.trunk.part(2500)
    S1, S2 = drape('carys', [dict(g=g1, pin=pin, closed=True, frames=60, bend=.5), dict(g=g2, pin=pin, closed=True, frames=65, bend=.5)], (np.concatenate([tp.v, pv]), np.concatenate([tp.f, pf + len(tp.v)])))
    def hem(S, y0, y): e = (y0 - y) / (y0 - S[-1, :, 1]); S[..., 1] = y0 - (y0 - S[..., 1]) * e
    hem(S1, up(1.01), up(.17) + .006 * np.sin(a * 5)); hem(S2, up(1.03), up(.22) + lift_(Qa))
    def skirt(S, y0, thick, paint): o = S - S.mean(1, keepdims=True) * [1, 0, 1]; o[..., 1] = 0; p = sheet(S, thick, unit(o), (1., 1.6), stuff=CLOTH); n = S.shape[0] * S.shape[1]; q = np.repeat(np.linspace(0, 1, S.shape[0]), S.shape[1]); r = np.ones(len(p.v)); r[:2 * n] = np.tile(q, 2); p.col = paint(p, r) * (.90 + .18 * fbm(p.v, 9)[:, None]); h.hang(p, None, 1., y0)
    skirt(S1, up(1.01), .004, lambda p, r: mix(hexc('8f826a'), hexc('75664f'), smooth(.6, 1, r)[:, None])); skirt(S2, up(1.03), .005, lambda p, r: mix(mix(hexc('5a3a35'), hexc('6d4640'), smooth(.1, .9, r)[:, None]), hexc('b39a6c'), (smooth(.900, .905, r) * smooth(.925, .92, r) + .8 * smooth(.945, .95, r) * smooth(.962, .957, r))[:, None])); q = tube(S2[-1, :-1], .0050, 6, closed=True, stuff=CLOTH, col=hexc('4a302c')); h.hang(q, None, 1., up(1.03))
    # ---- khăn len: vỏ ôm vai, sau lưng xuống thành góc nhọn, trước vắt sang hai bên
    c = h.vestclay.like(); c.d = np.float32(ndimage.gaussian_filter(h.vestclay.d, 1.6)) - np.float32(.0110); inn = c.like(); inn.d = c.d + .0085; c.bend(lambda p: -(1 - np.abs(2 * noise(np.stack([p[:, 0] * 9, p[:, 1] * 30 + np.abs(p[:, 0]) * 34, p[:, 2] * 9], 1) + 7) - 1)) ** 2 * .010 + .002, .02); X_, Y_, Z_ = np.meshgrid(*[ax / k for ax in c.ax], indexing='ij'); Y_ = Y_ - up(0) / k; ax_ = np.abs(X_); low = np.where(Z_ < 0, 1.165 + .95 * ax_, 1.335 - .10 * smooth(.10, .16, ax_)); edge = np.maximum(low - Y_, ax_ - .178); edge = np.maximum(edge, np.where(Z_ > -.01, .098 + .10 * np.maximum(1.42 - Y_, 0) - ax_, -9)); edge = np.maximum(edge, np.where(Y_ > 1.40, .092 - np.hypot(X_ / .98, (Z_ + .02)), -9)); c.d = np.maximum(np.maximum(c.d, -inn.d), np.float32(edge * k * .8)); p = c.part(9000, stuff=CLOTH); lc.weave_uv(p, (0, 0, 0), .16 * k, .28); p.col = hexc('8c8474') * (.80 + .36 * fbm(p.v, 30)[:, None]) * (1 - .22 * smooth(.35, .5, np.abs((p.v[:, 1] * 24) % 1 - .5))[:, None]); M.add(p, ['chest', 'spine', 'claviL', 'claviR'], eps=.03, soft=8)
    # ---- thắt lưng da, kéo, cuộn chỉ, bao kim
    b, P, n = h.band(h.vestclay, up(1.022), .034, .007, '4a2f20', ['hips', 'spine'], lift=.016, stuff=LEATHER); f = int(np.argmax(P[:, 2])); h.buckle(P[f] + n[f] * .004, n[f], .019, '9a7a42', 'hips'); at = lambda w: int(np.argmax(n[:, 0] * np.sin(w) + n[:, 2] * np.cos(w))); IRON, WAX = hexc('9aa0a4'), hexc('c9b58a')
    j_ = at(-1.05); o = P[j_] + n[j_] * .014 - A(0, .012, 0); nm = dangle(h, 'keo', 'hips', o, (0, -.18, 0), 2.4, .5, .5); blade = lambda g: [sheet(np.array([[A(-.006, -.062, 0), A(.006, -.062, 0)], [A(-.0065, -.105, 0), A(.0060, -.105, 0)], [A(-.0010, -.168, 0), A(.0010, -.168, 0)]]), .0028, (0, 0, 1), stuff=METAL, col=IRON).map(rot((0, 0, 1), g * .035), (0, 0, g * .0018)), tube(A(g * .013, -.030, 0) + np.stack([np.sin(circ(20)) * .0125, np.cos(circ(20)) * .019, 0 * circ(20)], 1), .0030, 7, closed=True, stuff=METAL, col=IRON * .8), tube(np.array([A(g * .008, -.047, 0), A(0, -.066, 0)]), .0034, 6, stuff=METAL, col=IRON * .8)]; put(h, blade(1) + blade(-1) + [tube(curve([(0, .012, 0), (.013, -.004, .003), (.013, -.012, .003)], 8), .0020, 5, stuff=LEATHER, col=hexc('3a2418')), lathe([(0, .003), (.004, .002), (.004, -.002), (0, -.003)], 10, stuff=METAL, col=IRON).map(rot((1, 0, 0), PI / 2), (0, -.066, 0))], nm, frame(n[j_] * [1, 0, 1]), o)
    j_ = at(1.0); o = P[j_] + n[j_] * .020 - A(0, .016, 0); nm = dangle(h, 'chi', 'hips', o, (0, -.10, 0), 2.4, .5, .5); sp = [lathe([(.0045, .030), (.0175, .030), (.0175, .026), (.0075, .024), (.0075, -.024), (.0175, -.026), (.0175, -.030), (.0045, -.030)], 18, stuff=WOOD, col=hexc('8a6238')), lathe([(.0078, .023)] + [(.0150 + .0010 * (q_ % 2), .022 - .0044 * q_) for q_ in range(11)] + [(.0078, -.023)], 18, stuff=CLOTH, col=WAX)]; put(h, [q_.map(None, (0, -.058, 0)) for q_ in sp] + [tube(curve([(0, .014, -.004), (.004, -.010, 0), (0, -.030, 0)], 8), .0020, 5, stuff=CLOTH, col=WAX * .8)], nm, None, o)
    j_ = at(-.45); o = P[j_] + n[j_] * .012 - A(0, .034, 0); put(h, [box((0, 0, 0), (.044, .050, .016), None, .006, stuff=LEATHER, col=hexc('6b4a30')), box((0, .014, .009), (.046, .022, .004), None, .002, stuff=LEATHER, col=hexc('553722'))] + [tube(np.array([[x_, .020, .012], [x_ + .002, .042 + .004 * (i_ % 2), .013]]), .0008, 5, stuff=METAL, col=IRON) for i_, x_ in enumerate((-.012, -.004, .004, .012))], 'hips', frame(n[j_] * [1, 0, 1]), o)
    # ---- tay
    tone = "%02x%02x%02x" % tuple(int(q * 255) for q in h.tone); cuffroll(h, .10, .0560, BLUE, .013, .030); h.forearm(h.tone); q = last(h)[0]; c_ = q.v * A(1, 1, 1); c_[:, 0] = np.abs(c_[:, 0]); q.f = q.f[(((c_ - J['fore']) @ h.d2) > .06 * np.linalg.norm(J['hand'] - J['fore']))[q.f].all(1)]; h.hands(skin=tone, tris=2900); cuffroll(h, .88, .0310, HIDE, .0032, .012, bump=0.)

    m = Mover(h, 0., dict(hipr=.050, shift=.026, tilt=.050, feet=((.0, .05), (.0, -.03)))); xuong.them(h); fc, wv = xuong.face, wave; half = lambda p, s: (fc(p, smile=.30 * s, up=.06, squint=.22), p)[1]      # nụ cười nửa miệng
    def noi(p, t): fc(p, smile=.26 + .12 * wv(t, 1), up=.35 * max(0, wv(t, 3, .1)) ** 2, squint=.22); xuong.lips(p, t, 9)
    C = xuong.Clips(sk, {'idle': lambda p, t: half(p, 1 + .25 * wv(t, 1)), 'talk': noi, 'walk': lambda p, t: half(p, .8), 'run': lambda p, t: fc(p.turn('jaw', .05), e=.35, squint=.3, tension=.5), 'work': lambda p, t: fc(p, smile=.10, squint=.30, tension=.12)})

    def arms(p, t, mode):
        b = .004 * wave(t, 1)
        if mode in ('walk', 'run'): m.swing(p, t, 1. if mode == 'run' else 0.); return
        if mode == 'talk':
            w = wave(t, 1) * .5 + .5; m.hand(p, 'R', (-(.25 + .04 * wave(t, 2)), 1.06 + .12 * w, .30 + .03 * wave(t, 3)), (-.7, -.7, -.6), along=(-.35, .25 + .3 * wave(t, 2, .2), .8), palm=(.35, .8, .1), curl=.28); m.hand(p, 'L', (.245, 1.02 + b, .085), (1., -.05, -.55), along=(-.75, -.35, .35), palm=(-.35, -.75, -.4), curl=.55); return
        for S, g in (('L', 1), ('R', -1)): q = p.glob('arm' + S)[1] / k; m.hand(p, S, q + A(g * .130, -.450 + b, .075 + .02 * (g > 0)), curl=.40)
    common(m, C, arms, None, dict(stride=.60, lift=.082, sway=.026, width=-.010, bob=.024), dict(speed=4.0, stride=.86), wspeed=1.30, secs=5.0)

    def may(t):
        """Đứng khâu buồm: tay trái giữ mép vải, tay phải đâm kim, rút chỉ lên cao, ba mũi rồi vuốt đường may."""
        u = np.clip(t / .78, 0, 1) * 3; s = u % 1. if t < .78 else 0.; dn, pull_ = pulse(s, .0, .16, .24, .36), pulse(s, .34, .62, .72, .98); end = pulse(t, .79, .84, .94, .99); b = wave(t, 2); p = m.pose(); m.trunk(p, .10 + .010 * b + .02 * dn, -.03 * pull_, -.01, (.012, -.012, 0), .03, 0, .03, (.34 - .10 * pull_ - .05 * end, .05 - .16 * pull_, .03)); m.leg(p, 'L', 0, .05, yaw=.22); m.leg(p, 'R', 0, -.04, yaw=.30)
        m.hand(p, 'L', A(.075 + .02 * end, 1.055 + .004 * b, .315), (1., -.45, -.5), along=(-.62, .12, .70), palm=(-.25, .85, .30), curl=.50); R_ = mix(A(-.060, 1.085, .330), A(-.255, 1.300, .300), pull_) + A(0, -.022, 0) * dn; R_ = mix(R_, A(-.02 + .10 * np.sin(TAU * t * 9) * end, 1.085, .325), end); m.hand(p, 'R', R_, (-.95, -.45, -.5), along=unit(mix(A(.62, -.25, .62), A(.35, .35, .75), pull_)), palm=unit(mix(A(.25, -.85, -.10), A(.75, -.35, -.2), pull_)), curl=.62 - .30 * end); return m.skirts(p)
    C.bake('work', may, 7.0); sk.meta['tall'] = 1.73; finish(h, 'carys', C)


if __name__ == '__main__': carys()
