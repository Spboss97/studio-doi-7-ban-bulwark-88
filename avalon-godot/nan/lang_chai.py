"""Đồ chung của người làng Sóng Ru, theo bảng hình mẫu: tóc rẽ giữa, khăn thô thắt nút sau gáy, bím vắt vai trái,
áo lanh xẻ ngực, áo gi-lê sờn mép buộc dây, quai da, vòng răng thú. Số đo lấy từ hình nghiêng và hình sau lưng."""
from npc import *
from lunet import loops
from beasts import orb
import head as H
import trimesh
from scipy.spatial import cKDTree
SCARF, LINEN, VEST, FELT, ROPE, STRAP = '958d7d', '857c69', '62564a', '51453c', '877659', '503528'
C_ = lambda c: c if isinstance(c, np.ndarray) else hexc(c)


def sink(h, d):
    """Hạ đầu xuống cho cổ ngắn như người thật."""
    d = d * h.k; h.J['head'] = h.J['head'] - A(0, d, 0)
    for n in ('head', 'jaw', 'lidL', 'lidR', 'eyeL', 'eyeR'):
        i = h.sk.i(n); h.sk.pos[i] = h.sk.pos[i] - A(0, d, 0); a, b, r, r2 = h.sk.cap[n]; h.sk.cap[n] = (a - A(0, d, 0), b - A(0, d, 0), r, r2)
    a, b, r, r2 = h.sk.cap['neck']; h.sk.cap['neck'] = (a, b - A(0, d, 0), r, r2)
    if h.sk.full: i = h.sk.i("spine_005"); h.sk.pos[i] = h.sk.pos[i] - A(0, d / 2, 0); a, b, r, r2 = h.sk.cap["spine_005"]; h.sk.cap["spine_005"] = (a - A(0, d / 2, 0), b - A(0, d, 0), r, r2)


# ---- tóc
THUA = 1      # người đứng xa trong phố: 2 là bớt nửa số mắt dọc sợi tóc


def ribbon(P, w, nn, col, seed):
    """Dải tóc mỏng ba điểm ngang, pháp tuyến cong như một lọn tròn."""
    if THUA > 1 and len(P) > 24: i = np.unique(np.r_[np.arange(0, len(P), THUA), len(P) - 1]); col = np.asarray(col); col = col.reshape(len(P), 3, 3)[i].reshape(-1, 3) if col.ndim > 1 and len(col) == 3 * len(P) else col; P, w, nn = P[i], w[i], nn[i]
    n = len(P); T = unit(np.gradient(P, axis=0)); s = unit(np.cross(T, nn)); v = np.stack([P - s * w[:, None], P + nn * (w * .42)[:, None], P + s * w[:, None]], 1).reshape(-1, 3); m = np.stack([unit(nn - s * .75), nn, unit(nn + s * .75)], 1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n - 1), np.arange(2), indexing='ij'); k = (i * 3 + j).ravel(); f = np.concatenate([np.stack([k, k + 1, k + 3], 1), np.stack([k + 1, k + 4, k + 3], 1)]); a = v[f[0]]
    if np.cross(a[1] - a[0], a[2] - a[0]) @ m[f[0, 0]] > 0: f = f[:, ::-1]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.random.default_rng(seed); q = Part(v, f, m, uv=np.stack([np.repeat(L, 3) + g.random() * 7, np.tile([0, .5, 1.], n) * w.max() * 2 + g.random() * 7], 1), stuff=HAIR); q.col = col; return q


def hairline(p):
    """Chân tóc theo hình: cao giữa trán, ôm thái dương xuống trước tai, vòng trên tai, xuống gáy."""
    return p[..., 1] - np.interp(p[..., 2], [-.095, -.050, -.022, -.008, .008, .020, .036, .052, .066, .080, .1], [.036, .046, .100, .128, .112, .108, .117, .136, .161, .187, .194])


def edge_(z): return .208 + 1.10 * (z - .069)      # mép trước của khăn


def tress(h, mm, dark, light, tip, seed=12, grey=0., doi=False, roi=True):
    """Tóc rẽ giữa chải ôm thái dương, vòng trên tai ra sau gáy; vài sợi thoát ra rủ hai bên má."""
    cl = h.h['clay']; g = np.random.default_rng(seed); out = []; O = A(0, .115, -.012); NAPE = A(.036, .050, -.092); pull = lambda q: (setattr(q, 'v', mm.pull(q.v)), q)[1]
    h.onhead(pull(H.cap(h.h, hairline, .0025, 4000, C_(dark) * .85)))

    def strand(pts, w, lift, c0, c1, n=20):
        d = unit(curve([unit(A(*p) - O) for p in pts], n)); t = np.linspace(0, 1, n); P = cl.hit(O + d * .26, -d, 0); nn = cl.slope(P); P = P + nn * ((lift + .0040 * np.sin(PI * t)) * (1 - .72 * smooth(-.006, .016, P[:, 1] - edge_(P[:, 2]))))[:, None]; nn = cl.slope(P); W = w * (.30 + .80 * np.sin(PI * np.clip(.06 + .80 * t, 0, 1))); u = np.repeat(t, 3)[:, None]; return ribbon(P, W, nn, mix(C_(c0), C_(c1), u) * g.uniform(.80, 1.14) * np.tile([.86, 1.04, .86], n)[:, None], int(g.integers(1e6)))
    for lay, (N, w) in enumerate(((120, .0048), (150, .0033), (120, .0021))):
        for s_ in (1, -1):
            for i in range(N):
                a = g.random() ** 1.15; j = g.normal(size=(5, 3)) * (.0020 + .0012 * lay); z0 = .086 - .100 * a; c = mix(C_(dark), C_(light), g.random() ** 1.2) if g.random() > grey else C_('c9c5bc') * g.uniform(.8, 1)
                p = [A(s_ * .0022, .190 + .036 * smooth(0, .5, a), z0), A(s_ * (.030 + .010 * a), .183 + .035 * a, .076 - .090 * a), A(s_ * (.055 + .008 * a), .146 + .050 * a, .064 - .088 * a), A(s_ * .068, .116 + .044 * a, .038 - .072 * a), A(s_ * .076, .122 + .008 * a, -.006 - .046 * a), A(s_ * .050 + .016 * (not doi) + s_ * .014 * doi, .066, -.080)]
                for m_ in range(5): p[m_ + 1] = p[m_ + 1] + j[m_]
                out.append(strand(p, w * g.uniform(.65, 1.2), .0042 + .0022 * lay + .001 * g.random(), c * .92, c))
    for s_ in (1, -1):      # tóc sau tai và sau gáy chải về gốc bím bên trái
        for i in range(90):
            j = g.normal(size=(5, 3)) * .0022; u = g.random(); c = mix(C_(dark), C_(light), g.random() ** 1.3) if g.random() > grey else C_('c9c5bc') * g.uniform(.8, 1); lo = .034 + .045 * u
            p = [A(.072, .112 + .02 * u, -.036), A(.068, .080 + .03 * u, -.052), A(.056, lo + .012, -.074), A(.046, lo + .004, -.084), A(.034, .058, -.090)] if s_ > 0 or doi else [A(-.072, .108 + .02 * u, -.034), A(-.064, .070 + .03 * u, -.058), A(-.036, lo + .006, -.086), A(.004, lo + .004, -.094), A(.034, .058, -.090)]
            p = [q_ * A(s_, 1, 1) for q_ in p] if doi else p; out.append(strand([a_ + b_ for a_, b_ in zip(p, j)], .0045 * g.uniform(.6, 1.2), .003 + .003 * g.random(), c * .85, c * .95))
    # tóc con lởm chởm ở chân tóc
    n_ = 260; z = g.uniform(-.004, .082, n_); y = np.interp(z, [-.004, .008, .020, .036, .052, .066, .080], [.122, .110, .106, .115, .134, .159, .186]) + g.uniform(-.0045, .008, n_); sd = g.choice([-1., 1.], n_); x = np.interp(z, [0, .05, .066, .082], [.074, .060, .048, .002]) * sd; b0 = np.stack([x, y, z], 1); o = np.tile(O, (n_, 1)); d = unit(b0 - o); P = cl.hit(o + d * .26, -d, .0006); nn = cl.slope(P); dr = unit(np.stack([sd * .55, -.10 - .5 * (z < .055), -.75 + 0 * z], 1) + g.normal(size=(n_, 3)) * .16); dr = unit(dr - nn * (dr * nn).sum(1, keepdims=True) + nn * .10)
    with fine(1., 8, 3): out.append(locks(P, dr, g.uniform(.018, .040, n_), .00034, .3, 8, 3, (0, -1, 0), .15, .5, 9, col=C_(light) * .9, tipcol=C_(light), stuff=HAIR))
    h.onhead(pull(join(out)))
    if not roi: return
    # tóc con ở chân tóc và sợi rủ: có xương để bay nhẹ
    k = h.hk; hd = h.J['head']
    for s_, S in ((1, 'L'), (-1, 'R')):
        o = hd + mm.pull(np.array([[s_ * .066, .150, .034]]))[0] * k; bone = h.sk.chain('toc' + S, 'head', [o, o + A(s_ * .008, -.07, .002), o + A(s_ * .008, -.14, .002)], .008, stiff=.7, drag=.35, grav=.35, kind='hair'); parts = []
        for i in range(20):
            y = g.uniform(.118, .176); L = g.uniform(.09, .225) if i < 8 else g.uniform(.03, .09); r = cl.hit(np.array([[s_ * .2, y, .2 - .5 * (y - .128)]]), unit(A(-s_ * .75, 0, -.72))[None], .007)[0]; t = np.linspace(0, 1, 30); a_, b_ = g.uniform(0, 6.28, 2); amp = L * g.uniform(.03, .085); P = r + A(s_ * (.006 + .012 * g.random()), 0, .004 * g.normal()) * np.sin(t * PI * .6)[:, None] + np.stack([amp * np.sin(t * g.uniform(2, 5) + a_) * t, -L * t, amp * np.sin(t * g.uniform(2, 5) + b_) * t], 1); P = mm.pull(P); lim = .058 - .10 * np.maximum(.03 - P[:, 1], 0); u_ = P[:, 0] * s_ - lim; P[:, 0] = s_ * (lim + .5 * (u_ + np.sqrt(u_ ** 2 + 6e-5))); q = tube(P, np.maximum(.00052 * (1 - t ** 3), .00020) * g.uniform(.8, 1.25), 4, stuff=HAIR); q.col = mix(C_(light), C_(tip), g.random()) * np.ones((len(q.v), 1)) * g.uniform(.8, 1.15); parts.append(q)
        q = join(parts).map(None, hd, k); h.M.add(q, w=along(h.sk, q, bone, np.clip((o[1] - q.v[:, 1]) / .20, 0, 1), 'head'))


def plait(h, dark, light, tip, name='bim', long=1., side=1, seed=3, over=None, back=False, dat=None):
    """Bím ba lọn từ sau tai trái, vắt qua vai xuống trước ngực, năm khớp đung đưa; dây chão buộc đuôi."""
    k, sk, M, g = h.k, h.sk, h.M, np.random.default_rng(seed); hd = h.J['head']; K = h.hk; q_ = lambda x, y, z: hd + A(x * side, y, z) * K
    P = np.array([q_(.030, .068, -.086), q_(.054, .044, -.078), q_(.066, .012, -.058), q_(.074, -.026, -.030), q_(.082, -.060, .000), q_(.087, -.092, .026), q_(.088, -.118 - .03 * (long - 1), .040)]); P = P if not back else np.array([q_(-.004, .072, -.100), q_(-.004, .040, -.112), q_(0, .000, -.116), q_(.002, -.050, -.118), q_(.004, -.10, -.120), q_(.002, -.15, -.122), q_(0, -.195, -.122)]); L_ = curve(P, 110)
    if over is not None:      # nằm trên áo
        zs = -1. if back else 1.; o = np.c_[L_[:, :2], np.full(110, .5 * zs)]; l, i, _ = over.ray.intersects_location(o, np.tile([0., 0, -zs], (110, 1)), multiple_hits=False); z = np.full(110, -9.); z[i] = l[:, 2] * zs; t = np.linspace(0, 1, 110); z = np.where(t > .34, z + .019 * k, -9); L_[:, 2] = zs * ndimage.gaussian_filter1d(np.maximum(L_[:, 2] * zs, z), 5)
    if dat is not None:      # đất sét của áo: đẩy cả đường bím ra khỏi vai và ngực, chừa đủ bề dày của bím
        t = np.linspace(0, 1, 110); need = (.0205 * K * (1.05 - .34 * t ** 1.5) + .006 * k) * smooth(.10, .26, t)
        for _ in range(60):
            L_ = L_ + dat.slope(L_) * np.clip(need - dat.at(L_), 0, .010)[:, None] * (t > .10)[:, None]; m_ = ndimage.gaussian_filter1d(L_, 2.5, axis=0, mode='nearest'); m_[:12] = L_[:12]; L_ = m_
        L_ = L_ + dat.slope(L_) * np.clip(need - dat.at(L_), 0, .02)[:, None]; print(name, 'cách áo ít nhất %.1f mm' % (1000 * (dat.at(L_)[30:] - need[30:]).min()))
    n = 110; t = np.linspace(0, 1, n); T = unit(np.gradient(L_, axis=0)); fv = A(0, .1, -1.) if back else A(.55 * side, .1, .85); f = unit(fv - T * (T @ fv)[:, None]); s = np.cross(T, f); w = .0172 * K * (1.05 - .34 * t ** 1.5) * smooth(-.10, .10, t); turns = 4.8 * long; parts = []
    n = 220; t = np.linspace(0, 1, n); L2 = curve(L_, n); T = unit(np.gradient(L2, axis=0)); f = unit(fv - T * (T @ fv)[:, None]); s = np.cross(T, f); w = np.interp(t, np.linspace(0, 1, 110), w)
    for j in range(3):
        a = t * turns * TAU + j * TAU / 3; C = L2 + s * (np.sin(a) * w * .86)[:, None] + f * (np.sin(2 * a) * w * .46)[:, None]; T2 = unit(np.gradient(C, axis=0)); f2 = unit(f - T2 * (f * T2).sum(1, keepdims=True)); s2 = np.cross(T2, f2)
        base = tube(C[::THUA], np.stack([w * .54, w * .70], 1)[::THUA], 10 if THUA < 2 else 7, ref=f[::THUA], stuff=HAIR); base.col = C_(dark) * np.ones((len(base.v), 1)) * .9; parts.append(base)
        for i in range(21):      # sợi nằm dọc trên từng lọn, chải xuôi
            ph = i / 21 * TAU + g.normal() * .15; rr = 1.03 + .05 * g.random(); tw = ph + .5 * t * g.normal(); Q = C + f2 * (np.cos(tw) * w * .54 * rr)[:, None] + s2 * (np.sin(tw) * w * .70 * rr)[:, None]; nn = unit(f2 * (np.cos(tw) / .54)[:, None] + s2 * (np.sin(tw) / .70)[:, None]); parts.append(ribbon(Q[::2], np.full(110, .0019 * K) * g.uniform(.7, 1.25), nn[::2], mix(C_(dark), C_(light), .15 + .55 * g.random()) * np.tile([.86, 1.05, .86], 110)[:, None], int(g.integers(1e6))))
    ch = sk.chain(name, 'chest', [L_[i] for i in (46, 61, 77, 93, 109)], .004, stiff=2.6, drag=.45, grav=.0, kind='hair'); pt = lambda v: Part(v, np.zeros((0, 3), int), n=v)
    for z in M.parts: z.w = np.pad(z.w, ((0, 0), (0, len(sk.names) - z.w.shape[1])))
    def W(v): i = cKDTree(L_).query(v)[1].astype(float); return along(sk, pt(v), ch, np.clip((i - 46) / 63, 0, 1), 'chest') * smooth(32, 50, i)[:, None] + sk.weigh(pt(v), 'head') * (1 - smooth(5, 30, i))[:, None] + sk.weigh(pt(v), 'chest') * (smooth(5, 30, i) * (1 - smooth(32, 50, i)))[:, None]
    q = join(parts); M.add(q, w=W(q.v)); fz = g.integers(6, 104, 60); d = unit(g.normal(size=(60, 3)) + A(.3 * side, -.2, .5))
    with fine(1., 8, 3): q = locks(L_[fz] + d * .014 * K, d * .7 + A(0, -.8, 0), g.uniform(.02, .06, 60), .0007, .6, 8, 3, (0, -1, 0), .5, .6, 31, col=C_(light), tipcol=C_(tip), stuff=HAIR); M.add(q, w=W(q.v))
    e = L_[-1]; T_ = unit(unit(L_[-1] - L_[-4]) * A(1, 1, 0) + A(0, 0, -.22 if back else .22)); F_ = frame(T_); ci = np.stack([np.cos(circ(18)), np.sin(circ(18))]); tie = [tube(e - T_ * (.002 + .0048 * j) + (F_[:, :2] @ ci).T * .0150 * K, .0029, 6, closed=True, stuff=CLOTH, col=hexc(ROPE) * (.9 + .1 * j)) for j in range(4)]; tie.append(tube(curve([e + F_[:, 0] * .014 * side + A(0, .004, 0), e + A(.024 * side, -.012, .008), e + A(.030 * side, -.040, .006), e + A(.027 * side, -.062, .006)], 14), .0026, 6, stuff=CLOTH, col=hexc(ROPE))); M.add(join(tie), ch[-1], soft=0)
    with fine(1., 12, 4): r = g.random(90) ** .5 * .011 * K; a = g.random(90) * TAU; M.add(locks(e + (F_[:, :2] @ np.stack([np.cos(a) * r, np.sin(a) * r])).T, T_ + (F_[:, :2] @ np.stack([np.cos(a), np.sin(a)])).T * .30, g.uniform(.060, .108, 90) * K, .0026, .5, 12, 4, (0, -1, 0), .35, .22, 5, col=mix(C_(dark), C_(light), g.random((90, 1))), tipcol=C_(tip), stuff=HAIR), ch[-1], soft=0)
    return L_


# ---- khăn
def weave_uv(q, c=(0, 0, 0), r=.11, s=.62):
    """Toạ độ thớ vải tính bằng mét quanh trục đứng, để mặt nặn cũng thấy sợi dệt."""
    d = q.v - A(*c); q.uv = np.stack([np.arctan2(d[:, 0], np.abs(d[:, 2]) + .02) * r, d[:, 1]], 1) * s; return q


def fray(P, out, L=.0055, r=.00065, col=SCARF, seed=1, step=.0020):
    """Tua sờn dọc một mép: từng sợi vải ngắn."""
    g = np.random.default_rng(seed); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(int(s[-1] / step), 2); x = np.linspace(0, s[-1], n); R = np.stack([np.interp(x, s, P[:, i]) for i in range(3)], 1); D = np.stack([np.interp(x, s, np.broadcast_to(out, P.shape)[:, i]) for i in range(3)], 1); V = []; F = []; N = []
    for i in range(n):
        d = unit(D[i] + g.normal(size=3) * .38); l = L * g.uniform(.5, 1.3); a = unit(np.cross(d, g.normal(size=3))); b = np.cross(d, a); o = len(V) * 1; k = [R[i] + r * (a * np.cos(q) + b * np.sin(q)) for q in (0, 2.1, 4.2)] + [R[i] + d * l * .55 + A(0, -.12 * l, 0) + r * .8 * (a * np.cos(q) + b * np.sin(q)) for q in (0, 2.1, 4.2)] + [R[i] + d * l + A(0, -.35 * l, 0)]; V += k; N += [a, unit(-.5 * a + .87 * b), unit(-.5 * a - .87 * b)] * 2 + [d]; F += [[o + p for p in t] for t in ((0, 1, 3), (1, 4, 3), (1, 2, 4), (2, 5, 4), (2, 0, 5), (0, 3, 5), (3, 4, 6), (4, 5, 6), (5, 3, 6))]
    V, F, N = np.array(V), np.array(F), np.array(N); c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); bad = (c * N[F].sum(1)).sum(1) > 0; F[bad] = F[bad][:, ::-1]; return Part(V, F, N, stuff=CLOTH, col=hexc(col) * g.uniform(.85, 1.15, (len(V), 1)))


def kerchief(h, mm, col=SCARF, seed=7):
    """Khăn vuông gấp chéo: vành ôm trên trán, hai góc xoè sau tai, nút sau gáy với hai đuôi có xương."""
    cl = h.h['clay']; hd = h.J['head']; k = h.hk; sk = h.sk; dye = lambda q: (setattr(q, 'col', hexc(col) * (.80 + .34 * fbm(q.v, 24)[:, None])), q)[1]; line = edge_
    c = Clay((-.13, .02, -.17), (.13, .28, .12), .0030); gx = np.meshgrid(*c.ax, indexing='ij'); c.d = np.float32(ndimage.map_coordinates(cl.d, [(q - ax[0]) / (ax[1] - ax[0]) for q, ax in zip(gx, cl.ax)], order=1, mode='nearest')) - .0125; c.ball((0, .150, -.026), (.0890, .0985, .1060), .03); c.ball((0, .110, -.070), (.070, .062, .062), .05)
    def folds(p): u = np.arctan2(p[:, 0], .06 + .10 * (p[:, 1] - .06) / .15 - p[:, 2] * .2); s = p[:, 1] - line(p[:, 2]); return -((1 - np.abs(2 * noise(np.stack([s * 60, p[:, 0] * 7, p[:, 2] * 4], 1) + 3) - 1)) ** 3 * .0072 * smooth(.09, .0, s) + (1 - np.abs(2 * noise(np.stack([p[:, 0] * 34, p[:, 1] * 9, p[:, 2] * 7], 1) + 9) - 1)) ** 3 * .0075 * smooth(.0, -.07, p[:, 2]))
    c.bend(folds, .012); full = c.like(); full.d = c.d.copy(); X, Y, Z = gx; c.d -= np.float32(.0026 * smooth(.040, .036, (Y - line(Z)) * .72)); i_ = c.like(); i_.d = c.d + .0075; s = (Y - line(Z)) * .785; c.d = np.maximum(np.maximum(c.d, -i_.d), np.float32(np.maximum(-s, (.070 - Y) * .9))); q = dye(c.part(9000, stuff=CLOTH)); sb = (q.v[:, 1] - line(q.v[:, 2])) * .785; q.col *= (1 - .20 * np.exp(-((sb - .0395) / .0020) ** 2))[:, None]; q.v = mm.pull(q.v); h.onhead(weave_uv(q, (0, .1, 0), .10))
    # vạt sau xoè ra, mép sờn
    R, C = 22, 97; t = np.linspace(0, 1, R); ph = np.radians(np.linspace(-84, 84, C)); T_, F_ = np.meshgrid(t, ph, indexing='ij'); a = np.abs(np.degrees(ph)); hem = .082 + .030 * smooth(8, 46, a) + .030 * smooth(52, 84, a) + .012 * np.exp(-((np.degrees(ph) - 26) / 9) ** 2) + .003 * np.sin(ph * 9 + 1); top = .188 - .020 * smooth(40, 84, a); Y = top + (hem - top) * T_; D = np.stack([np.sin(F_), 0 * F_, -np.cos(F_)], -1); o = np.stack([0 * Y, Y, 0 * Y - .022], -1); hit = lambda c_: np.linalg.norm(c_.hit((o + D * .24).reshape(-1, 3), -D.reshape(-1, 3), 0).reshape(R, C, 3) - o, axis=-1); r = hit(full); r = np.maximum.accumulate(np.maximum(r, r[0] * (1 - .10 * T_)), 0) * .35 + np.maximum(r, r[0] * (1 - .12 * T_)) * .65
    r = r + .0030 + T_ ** 2 * (.012 + .034 * np.exp(-((a - 48) / 19) ** 2) - .014 * np.exp(-(a / 13) ** 2) - .012 * smooth(62, 84, a)) + T_ ** 1.2 * (.0098 * np.sin(ph * 11 + .6) + .0036 * np.sin(ph * 23 + 2)) * smooth(4, 20, a) - .0055 * (1 - smooth(0, .16, T_)); G = o + D * r[..., None]; q = dye(sheet(G, .0020, D, stuff=CLOTH)); edge = fray(G[-1], unit(D[-1] * .5 + A(0, -.9, 0)), col=col, seed=seed); nm = h.sk.add('khansau', 'head', hd + A(0, .16, -.10) * k)
    sk.springs.append(dict(root=nm, end=nm, tip=[0, -.07 * k, -.02], stiff=3.2, drag=.55, grav=.15, r=.02, kind='lamp')); q = join([q, edge]).map(None, hd, k); w = np.zeros((len(q.v), len(sk.names))); f = smooth(.150, .085, (q.v[:, 1] - hd[1]) / k); w[:, sk.i(nm)] = f * .8; w[:, sk.i('head')] = 1 - f * .8; h.M.add(q, w=w)
    # vành kéo về nút
    N0 = A(0, .066, -.122); bands = []
    for g in (1, -1): p = curve([A(g * .079, .118, -.036), A(g * .068, .094, -.082), A(g * .036, .074, -.112), N0 + A(g * .006, 0, 0)], 22); v = cl.onto(p, .0095); v = mix(v, p, smooth(.55, 1, np.linspace(0, 1, 22))[:, None]); u = np.linspace(0, 1, 22); bands.append(tube(v, np.stack([.0045 + .002 * u, .019 - .010 * u], 1), 10, ref=unit(v - A(0, .1, -.02)), stuff=CLOTH))
    c = Clay(N0 - .04, N0 + .04, .0022); c.ball(N0, (.0165, .0135, .0125), 0); c.cone(N0 + A(-.010, .009, .006), N0 + A(.010, -.010, .008) * [1, 1, -1], .0075, .0085, .006); c.cone(N0 + A(.013, .004, 0), N0 + A(-.012, -.003, -.010), .006, .0065, .005); c.bend(lambda p: -(1 - np.abs(2 * noise(p * 60 + 2) - 1)) ** 3 * .003, .01); h.onhead(dye(join(bands + [c.part(1500, stuff=CLOTH)])))
    top_ = trimesh.Trimesh(np.concatenate([q_.v for q_ in h.M.parts[-4:]]), np.concatenate([q_.f + n_ for q_, n_ in zip(h.M.parts[-4:], np.cumsum([0] + [len(q_.v) for q_ in h.M.parts[-4:-1]]))]), process=False)
    for g, S, ln in ((1, 'L', .112), (-1, 'R', .120)):
        o = N0 + A(g * .008, -.008, -.004); e = o + A(g * .046, -ln, -.012); ch = sk.chain('duoi' + S, 'head', [hd + p * k for p in (o, (o * .55 + e * .45), e)], .012, stiff=1.1, drag=.40, grav=.5, kind='cloth'); v = np.linspace(0, 1, 18); V, U = np.meshgrid(v, np.linspace(-1, 1, 11), indexing='ij'); wd = .0065 + .0235 * np.sin(np.clip(V * 1.18, 0, 1) * PI * .60) ** 1.4 * np.where(V > .72, 1 - np.clip((V - .72) / .28, 0, 1) ** 1.3 * .93, 1); mid = curve([o, o + A(g * .020, -ln * .28, -.016), o + A(g * .036, -ln * .65, -.016), e], 18); sd = unit(A(.86, .30 * g, .30 * g) * A(1, 1, 1)); G = mid[:, None] + sd * (U * wd)[..., None] + A(0, 0, -1) * (.0075 * np.cos(U * 3.6 + .5 * g + V * 1.5) * (.35 + .65 * V) - .010 * U ** 2 * (1 - V))[..., None]; q = dye(sheet(G, .0020, A(0, 0, -1), stuff=CLOTH)); ed = [fray(G[4:, 0], -sd, .0035, col=col, seed=2), fray(G[4:, -1], sd, .0035, col=col, seed=3)]; q = join([q] + ed).map(None, hd, k); h.M.add(q, w=along(sk, q, ch, np.clip(np.linalg.norm((q.v - hd) / k - o, axis=1) / ln, 0, 1), 'head'))
        s = lambda y, z: (top_.ray.intersects_location([hd + A(g * .25, y, z) * k], [[-g, 0., 0]], multiple_hits=False)[0][0] - hd) / k + A(g * .0008, 0, 0); st = [tube(np.array([s(.156 - .006 * u_, .010 - .044 * u_) for u_ in np.linspace(0, 1, 8)]), .0015, 5, stuff=CLOTH, col=hexc('5c452b')), tube(np.array([s(.170 - .026 * u_, .000 - .004 * np.sin(3 * u_)) for u_ in np.linspace(0, 1, 7)]), .0015, 5, stuff=CLOTH, col=hexc('5c452b'))]; h.onhead(join(st))      # mũi khâu hai bên


# ---- áo
def finer(q):
    """Chia mỗi tam giác làm bốn, để đường cắt không ăn khía."""
    n = len(q.v); e = np.sort(np.concatenate([q.f[:, [0, 1]], q.f[:, [1, 2]], q.f[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); m_ = (n + inv.ravel()).reshape(3, -1); a, b, c = q.f.T
    for name, x in list(vars(q).items()):
        if isinstance(x, np.ndarray) and x.ndim and len(x) == n and name != 'f': setattr(q, name, np.concatenate([x, (x[u[:, 0]] + x[u[:, 1]]) / 2 if x.dtype.kind == 'f' else x[u[:, 0]]]))
    q.f = np.concatenate([np.stack(t, 1) for t in ((a, m_[0], m_[2]), (m_[0], b, m_[1]), (m_[2], m_[1], c), (m_[0], m_[1], m_[2]))])


def cut(h, q, keep, col, r=.0028, fr=.0055, smoothen=16, where=None, step=.0024):
    """Cắt áo theo keep(x, y, z tính theo người chuẩn), là phẳng mép cắt, viền và tua sờn."""
    k = h.k; y0 = h.up(0); X = np.c_[q.v[:, 0] / k, (q.v[:, 1] - y0) / k, q.v[:, 2] / k]; q.f = q.f[keep(X)[q.f].all(1)]
    for lp in loops(q):
        if len(lp) < 24: continue
        P = q.v[lp]; ym = (P[:, 1].mean() - y0) / k
        if where and not where(P / k - A(0, y0 / k, 0)): continue
        for _ in range(smoothen): P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
        q.v[lp] = P; w = q.w[lp]; n = q.n[lp]; tr = cKDTree(P); T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)); o = np.cross(T, n); used = np.isin(q.f, lp).any(1); cen = q.v[q.f[used]].mean(1); near = cen[cKDTree(cen).query(P)[1]]; o *= np.sign(((P - near) * o).sum(1))[:, None]; o = ndimage.gaussian_filter1d(o, 3, axis=0, mode='wrap'); tb = [tube(P[::2] + n[::2] * .001, r, 6, closed=True, stuff=CLOTH, col=C_(col))]
        if fr: tb.append(fray(np.r_[P, P[:1]] + np.r_[n, n[:1]] * .001, np.r_[o, o[:1]] + np.r_[n, n[:1]] * .25, fr, .0008, seed=len(lp), step=step)); tb[-1].col = C_(col) * (tb[-1].col / hexc(SCARF))
        tb = join(tb); h.M.add(tb, w=w[tr.query(tb.v)[1]])


def nape(h, skin):
    """Cổ, vai và ngực trên thành một mặt da liền: đất sét của cổ hoà vào thân, da đầu kéo xuống nằm đúng trên mặt ấy, chỗ gặp nhau chung hình, chung màu, chung pháp tuyến, chung sức kéo."""
    k, K, hd, up, cl, M, sk = h.k, h.hk, h.J['head'], h.up, h.h['clay'], h.M, h.sk; c = Clay((-.24 * k, up(1.20), -.17 * k), (.24 * k, hd[1] + .02 * K, .19 * k), .0042 * k); g = np.meshgrid(*c.ax, indexing='ij'); smp = lambda q, o, s_: ndimage.map_coordinates(q.d, [((e - o_) / s_ - ax[0]) / (ax[1] - ax[0]) for e, o_, ax in zip(g, o, q.ax)], order=1, mode='nearest') * s_
    body = smp(h.trunk, (0, 0, 0), 1.) - .0015 + .050 * k * smooth(up(1.418), up(1.480), g[1]); Y = (g[1] - hd[1]) / K; X_, Z_ = g[0], g[2]; a, b = body, smp(cl, (0, 0, 0) + hd, K) + np.maximum(-.075 - Y, 0) * K
    kk = .046 * k; t = np.clip(.5 + .5 * (b - a) / kk, 0, 1); c.d = np.float32(b * (1 - t) + a * t - kk * t * (1 - t)); c.d = np.float32(ndimage.gaussian_filter(c.d, .8)); h.napeclay = c.like(); top, cut_ = -.040, -.086
    if getattr(h, 'old', 0):      # cổ người già: hai gân cổ, da chùng và ngấn ngang
        az = np.arctan2(X_, Z_ - hd[2] + .03 * K); nk = smooth(-.012, -.040, Y) * smooth(-.150, -.095, Y) * smooth(-.02, .03, Z_ - hd[2] + .02); c.d -= np.float32(h.old * nk * (.0044 * np.exp(-((np.abs(az) - .34 - 1.2 * np.maximum(Y + .06, 0)) / .11) ** 2) - .0024 * np.exp(-(az / .16) ** 2) + .0012 * np.sin(az * 21 + 3 * np.sin(Y * 60)) + .0010 * np.sin(Y * 330 + 2.2 * np.cos(az * 2))))
    head = [p for p in M.parts if p.stuff[0] == SKIN][0]; y = (head.v[:, 1] - hd[1]) / K; w = smooth(-.018, -.036, y)
    for _ in range(8): d = c.at(head.v); head.v -= c.slope(head.v) * (np.clip(d, -.006, .006) * w * (y > -.115))[:, None]
    head.n = unit(mix(head.n, c.slope(head.v), smooth(-.024, -.036, y)[:, None])); head.f = head.f[(y > cut_)[head.f].all(1)]; head.v -= head.n * (.0012 * smooth(-.076, -.083, y))[:, None]      # mép dưới lặn vào trong, không để lộ gờ
    c.d = np.maximum(c.d, np.float32((Y - top) * K)); q = c.part(12000, stuff=SKIN); yq = (q.v[:, 1] - hd[1]) / K; q.f = q.f[((yq < top - .0012) & (q.v[:, 1] > up(1.262)) & (np.abs(q.v[:, 0]) < np.where(q.v[:, 1] > up(1.40), .150, .085) * k) & (q.v[:, 2] > -.16 * k))[q.f].all(1)]; yq = (q.v[:, 1] - hd[1]) / K; q.tie = smooth(-.124, -.094, yq) * smooth(.098, .070, np.hypot(q.v[:, 0], q.v[:, 2] - hd[2] + .03 * K) / K);      # chỉ quanh cổ, không lan ra vai
    q.n = c.slope(q.v); q.v -= q.n * (.0014 * smooth(-.082, -.070, yq))[:, None]; hid = smooth(.012, .032, np.abs(q.v[:, 0]) / k - np.interp(q.v[:, 1], [up(1.30), up(1.43)], [.030, .080])) * smooth(up(1.452), up(1.425), q.v[:, 1]); q.v -= q.n * (.007 * k * hid)[:, None]      # da nằm dưới áo lùi vào; q.col[:] = 1; q.uv = q.uv % 8
    W = sk.weigh(q, ['chest', 'spine', 'neck', 'claviL', 'claviR'], .02, soft=12); nc = sk.i('neck'); u = W[:, nc] * (1 - smooth(up(1.375), up(1.435), q.v[:, 1]) * (1 - hid)); W[:, nc] -= u; W[:, sk.i('chest')] += u      # quay đầu không kéo da ngực
    band = np.flatnonzero((y > cut_ - .012) & (y < -.040)); dd, i = cKDTree(head.v[band]).query(q.v, 6); ww = 1 / (dd + .002) ** 2; ww /= ww.sum(1, keepdims=True); hw = np.pad(head.w, ((0, 0), (0, len(sk.names) - head.w.shape[1]))); q.col = (head.col[band][i] * ww[..., None]).sum(1); q.w = mix(W, (hw[band][i] * ww[..., None]).sum(1), q.tie[:, None]); M.parts.append(q); h.seam = (hd[1] - .062 * K, .030 * K); return q


def dress(h, skin, linen=LINEN, vest=VEST, felt=FELT, square=None):
    """Da cổ và ngực trên, áo lanh cổ xẻ, gi-lê sờn mép có miếng nỉ vai, mũi khâu vai áo, dây buộc chéo. Trả về lưới gi-lê."""
    k, J, up, M = h.k, h.J, h.up, h.M; rn = np.random.default_rng(5); last_ = lambda: M.parts[-1]
    h.shirt(.0015, 0, 0, 1.22, col='808080', amp=0., arms=False, open_neck=1.56, tris=60, stuff=SKIN); M.parts.pop(); sk_ = nape(h, skin); c0 = sk_.col.copy(); sk_.col = C_(skin) * (.88 + .20 * fbm(sk_.v, 26)[:, None]) * mix(A(1, 1, 1), A(1.06, .93, .90), noise(sk_.v, 60)[:, None] ** 2); sk_.col = mix(sk_.col, c0, sk_.tie[:, None]); X = sk_.v / k - A(0, up(0) / k, 0); ax_ = np.abs(X[:, 0]); L_ = 1.448 + .10 * np.maximum(ax_ - .02, 0) + .012 * np.sin(np.clip(ax_ / .12, 0, 1) * PI); e_ = (X[:, 1] - L_); m_ = smooth(.010, .024, ax_) * smooth(.15, .10, ax_) * (X[:, 2] > -.01); sk_.v += sk_.n * ((.0042 * np.exp(-(e_ / .0075) ** 2) - .0050 * np.exp(-((e_ - .020) / .013) ** 2) - .0040 * np.exp(-(X[:, 0] / .010) ** 2 - (e_ / .014) ** 2) * (X[:, 2] > 0)) * np.where(ax_ < .024, 1, m_) * (1 - sk_.tie) * k)[:, None]; n1 = normals(sk_.v, sk_.f); n1 *= np.sign((n1 * sk_.n).sum()); sk_.n = unit(mix(n1, sk_.n, smooth(0, .5, sk_.tie)[:, None])); sk_.uv = sk_.uv % 8
    h.shirt(.0095, .30, .020, .93, col=linen, amp=.85, open_neck=1.555, tris=12000); q = last_(); finer(q); weave_uv(q, (0, 0, 0), .16 * k); q.col = hexc(linen) * (.84 + .28 * fbm(q.v, 16)[:, None]); neck = lambda X: .082 - .030 * smooth(0, 1, (1.455 - X[:, 1]) / .05)
    ring = lambda X, a, b: np.hypot(X[:, 0] / a, (X[:, 2] + .018) / b) > 1; vee = lambda X, w, lo, p=.8: np.abs(X[:, 0]) > w * np.clip((X[:, 1] - lo) / (1.425 - lo), 0, 1) ** p
    sq = lambda X, d: (X[:, 1] < square[1] - d + .010 * (X[:, 0] / square[0]) ** 4) | (np.abs(X[:, 0]) > square[0] + d)      # cổ vuông: nửa rộng, đáy cổ
    V = lambda X: ((X[:, 1] < 1.38) | ring(X, .074, .070)) & ((X[:, 2] < 0) | (vee(X, .047, 1.312) if square is None else sq(X, 0.))); cut(h, q, V, hexc(linen) * .92, .0030, .0035, where=lambda P: P[:, 1].mean() > 1.2)
    h.vestclay = h.shirt(.0200, .30, .012, .965, col=vest, open_neck=1.555, amp=.55, tris=15000); q = last_(); finer(q); weave_uv(q, (0, 0, 0), .16 * k, .5); X = np.c_[q.v[:, 0] / k, (q.v[:, 1] - up(0)) / k, q.v[:, 2] / k]; f = smooth(1.352, 1.366, X[:, 1] + .012 * (noise(q.v, 30) - .5)); q.col = mix(hexc(vest), hexc(felt), (f * smooth(.052, .064, np.abs(X[:, 0])))[:, None]) * (.80 + .36 * fbm(q.v, 20)[:, None])
    ja = J['arm'] / k - A(0, up(0) / k, 0); hole = lambda X: np.abs(X[:, 0]) < np.interp(X[:, 1], [1.24, 1.30, 1.35, 1.42, 1.50], [.225, .185, .158, .150, .146])
    keep = lambda X: hole(X) & ((X[:, 1] < 1.38) | ring(X, .088, .083)) & ((X[:, 2] < 0) | (vee(X, .059, 1.280, .7) if square is None else sq(X, .020))) & ((X[:, 2] < 0) | (np.abs(X[:, 0]) > .006) | (X[:, 1] < 1.08)); cut(h, q, keep, hexc(felt) * 1.02, .0042, .0085, step=.0030, where=lambda P: P[:, 1].mean() > 1.05); bm = trimesh.Trimesh(q.v, q.f, process=False)

    def F(P, lift=.003): o = np.array([[x * k, up(y), .4] for x, y in P]); l, i, _ = bm.ray.intersects_location(o, np.tile([0., 0, -1], (len(o), 1)), multiple_hits=False); z = np.full(len(o), np.nan); z[i] = l[:, 2]; j = np.isfinite(z); z = np.interp(np.arange(len(o)), np.flatnonzero(j), z[j]) if j.any() else z * 0 + .13; o[:, 2] = z + lift; return o
    for s in (1, -1):
        for zz in (1,):
            L_ = F([(s * x, 1.352 - .10 * max(0, .075 - x) + .0012 * np.sin(x * 140)) for x in np.linspace(.066, .146, 26)], .0048); M.add(join([tube(L_, .0040, 6, stuff=CLOTH, col=hexc(felt) * 1.02), fray(L_, A(0, -1, .15), .009, .0009, col=felt, seed=9, step=.0022)]), h.TR + ['clavi' + 'LR'[s < 0]], eps=.03)
    Y_ = np.linspace(1.425, .985, 60); o = np.c_[Y_ * 0 + .003 * np.sin(Y_ * 40), up(Y_), Y_ * 0 - .4]; l, i, _ = bm.ray.intersects_location(o, np.tile([0., 0, 1], (60, 1)), multiple_hits=False); B = np.zeros((60, 3)); B[i] = l; B = B[np.sort(i)]; B[:, 2] = ndimage.gaussian_filter1d(B[:, 2], 1.5) - .0014; M.add(join([tube(B, .0021, 6, stuff=CLOTH, col=hexc(vest) * .72)] + [tube(np.array([B[j] + A(-.007, .002, 0), B[j] - A(0, 0, .0022), B[j] + A(.007, -.002, 0)]), .0011, 5, stuff=CLOTH, col=hexc('8d7a5c')) for j in range(1, len(B) - 1, 2)]), h.TR, eps=.03)      # đường nối giữa lưng
    ys = np.linspace(1.115, 1.265, 5)      # dây chão buộc ngực
    for i, y in enumerate(ys):
        for s in (1, -1):
            M.add(lathe([(.0022, .0018), (.0046, .0022), (.0054, 0)], 10, stuff=LEATHER, col=hexc('3d2b1f')).map(rot((1, 0, 0), PI / 2), F([(s * .024, y)] * 2, .001)[0]), h.TR, eps=.03)
            if i < 4: x = np.linspace(s * .024, -s * .024, 9); M.add(tube(F(np.c_[x, np.linspace(y, ys[i + 1], 9)], .0044 + .0018 * s), .0024, 6, stuff=CLOTH, col=hexc(ROPE)), h.TR, eps=.03)
    for s in (1, -1):      # hai đầu dây thòng, mỗi dây một khớp
        L_ = F([(s * (.066 - .010 * u), 1.334 - .078 * u) for u in np.linspace(0, 1, 9)], .0058); L_[-1, 2] += .002; o = L_[0]; nm = dangle(h, 'day' + 'LR'[s < 0], 'chest', o, tuple(L_[-1] - o), 2.2, .45, .2); put(h, [tube(L_ - o, .0021, 6, stuff=CLOTH, col=hexc(ROPE)), orb(tuple(L_[7] - o), .0042, 8, stuff=CLOTH, col=hexc(ROPE) * .9)], nm, None, o)
    for s in (1, -1):      # mũi khâu quanh vai áo
        a, d = J['arm'] * A(s, 1, 1), h.d * A(s, 1, 1); u = unit(np.cross(d, A(0, 0, 1))); w = np.cross(d, u); shirt = trimesh.Trimesh(sk_.v, sk_.f, process=False); q = [p for p in M.parts if p.stuff[0] == CLOTH and len(p.v) > 9000][0]; tm = trimesh.Trimesh(q.v, q.f, process=False); th = np.linspace(-1.9, 1.9, 60); D = np.cos(th)[:, None] * A(0, 1, 0) + np.sin(th)[:, None] * A(0, 0, 1); D = unit(D - d * (D @ d)[:, None]); c = a + d * .030 * k; l, i, _ = tm.ray.intersects_location(c + D * .2, -D, multiple_hits=False); R = np.full((60, 3), np.nan); R[i] = l; ok = np.isfinite(R[:, 0]); R = R[ok]; D = D[ok]
        if len(R) < 12: continue
        R = ndimage.gaussian_filter1d(R, 1.5, axis=0) + D * .0016; st = [tube(R, .0014, 5, stuff=CLOTH, col=hexc('5e4c36'))] + [tube(np.array([R[i] - d * .010 + D[i] * .0005, R[i] + D[i] * .0022, R[i] + d * .010 + D[i] * .0005]), .0015, 5, stuff=CLOTH, col=hexc('5e4c36')) for i in range(2, len(R) - 2, 4)]; st = join(st); M.add(st, w=q.w[cKDTree(q.v).query(st.v)[1]])
    return bm, F


def fang(h, F, skin=None):
    """Dây da, hạt gỗ và răng thú trước ngực, có khớp đung đưa."""
    k, up, M = h.k, h.up, h.M; tr = [p for p in M.parts if p.stuff[0] == SKIN and p.v[:, 1].max() < h.J['head'][1] + .09 and len(p.v) > 1500][-1]; tm = trimesh.Trimesh(tr.v, tr.f, process=False); s = np.linspace(-1, 1, 41); x = .060 * np.sign(s) * np.abs(s) ** .9; y = 1.352 + .118 * np.abs(s) ** 1.25; o = np.c_[x * k, up(y), np.full(41, .4)]; l, i, _ = tm.ray.intersects_location(o, np.tile([0., 0, -1], (41, 1)), multiple_hits=False); z = np.full(41, np.nan); z[i] = l[:, 2]; j = np.isfinite(z); z = np.interp(np.arange(41), np.flatnonzero(j), z[j]); P = np.c_[x * k, up(y), z + .0055]; back = np.array([[-.052 * k, up(1.492), -.045 * k], [0, up(1.488), -.072 * k], [.052 * k, up(1.492), -.045 * k]]); full = np.r_[P, curve(np.r_[P[-1:], back[::-1], P[:1]], 24)[1:-1]]; q = tube(full, .0017, 6, closed=True, stuff=LEATHER, col=hexc('4a2e20')); M.add(q, ['chest', 'neck'], soft=2)
    bead = lambda r, w, c: lathe([(0, w), (r, w * .8), (r * 1.08, 0), (r, -w * .8), (0, -w)], 12, stuff=WOOD if c != 'd9c9a0' else BONE, col=hexc(c)); q = []
    for g in (1, -1):
        for n_, (r, w, c) in enumerate(((.0052, .0030, '4b3122'), (.0056, .0026, '5b3b28'), (.0052, .0028, '4b3122'), (.0056, .0040, 'd9c9a0'), (.0050, .0026, '5b3b28'), (.0046, .0024, '4b3122'))): d = .0095 + n_ * .0062; L = np.cumsum(np.r_[0, np.linalg.norm(np.diff(P[20:] if g > 0 else P[20::-1], axis=0), axis=1)]); Q = P[20:] if g > 0 else P[20::-1]; c_ = np.array([np.interp(d, L, Q[:, m]) for m in range(3)]); c2 = np.array([np.interp(d + .003, L, Q[:, m]) for m in range(3)]); t_ = unit(c2 - c_); R = between(A(0, 1, 0), t_); q.append(bead(r, w, c).map(R, c_ + A(0, 0, .002)))
    M.add(join(q), 'chest', soft=0); o = P[20] + A(0, 0, .004); nm = dangle(h, 'rang', 'chest', o, (0, -.06, 0), .7, .35, .8); t = np.linspace(0, 1, 14); B = tube(np.stack([.0050 * np.sin(t * 2.6), .008 - .074 * t, .003 * np.sin(t * PI)], 1), np.stack([.0074 * (1 - t ** 2.0) ** .8 + .0007 + .002 * np.exp(-(t / .08) ** 2), .0056 * (1 - t ** 2.0) ** .8 + .0006], 1), 12, stuff=BONE, col=hexc('e4d6b2')); put(h, B, nm, None, o)


def whole(h):
    """Mọi lớp vải đang mặc, thành một lưới để đặt đồ lên trên."""
    al = join([Part(p.v, p.f, p.n) for p in h.M.parts if p.stuff[0] in (CLOTH, LEATHER) and len(p.v) > 300 and p.v[:, 1].mean() < h.up(1.46)]); return trimesh.Trimesh(al.v, al.f, process=False)


def strap(h, bm, a, b, col=STRAP, wide=.0135):
    """Quai da từ vai phải chéo xuống hông trái."""
    k, up = h.k, h.up; n = 40; a, b = A(*a, 0), A(*b, 0); sp = curve([a, mix(A(*a), A(*b), .33) + A(-.006, .01, 0), mix(A(*a), A(*b), .66), b], n); o = np.c_[sp[:, 0] * k, up(sp[:, 1]), np.full(n, .45)]; l, i, _ = bm.ray.intersects_location(o, np.tile([0., 0, -1], (n, 1)), multiple_hits=False); z = np.full(n, np.nan); z[i] = l[:, 2]; j = np.isfinite(z); z = np.interp(np.arange(n), np.flatnonzero(j), z[j]); z = np.maximum(ndimage.gaussian_filter1d(z, 2), z) + .0046; P = np.c_[o[:, :2], z]; q = tube(P, np.tile([.0030, wide], (n, 1)), 8, ref=A(0, 0, 1), shape=SQ, stuff=LEATHER, col=hexc(col)); h.M.add(q, h.TR, eps=.03); return P
