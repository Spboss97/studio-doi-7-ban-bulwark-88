"""Dáng người Carys: một lớp da liền từ cổ xuống ngón chân, mặc áo lót vải trơn và quần tới gối. Dùng để chốt vai, eo, hông, tay, chân trước khi may đồ.
Người thợ buồm 30 tuổi: vai và tay khoẻ, eo rõ, hông và đùi đầy, đứng vững.   python3 carys_than.py [RAYS=12]   ra ra/carys_than.bin"""
from carys import *
from mari import _sculpt
import cai_tran as ct
ct.co_bap.flesh = lambda *a, **k: None      # không đắp thớ cơ kiểu đàn ông
slim = lambda R, x, z=None: tuple((t, a * x, b * (z or x), o, f) for t, a, b, o, f in R)
UPPER, LOWER = slim(ct.UPPER, .84, .85), slim(ct.LOWER, .86)
ct.THIGH_ = ((-.22, .056, .074, -.016, -.012), (-.05, .096, .099, .002, -.012), (.12, .1020, .1040, .001, -.008), (.30, .0950, .1010, -.001, 0), (.50, .0800, .0880, -.003, .003), (.70, .0660, .0745, -.002, .003), (.88, .0550, .0630, 0, .002), (1.03, .0510, .0580, 0, 0))
ct.SHIN_ = ((-.04, .0510, .0580, 0, 0), (.10, .0515, .0600, .001, -.006), (.25, .0580, .0650, .002, -.013), (.40, .0545, .0600, .001, -.012), (.58, .0430, .0485, 0, -.009), (.76, .0330, .0395, 0, -.005), (.92, .0295, .0380, 0, -.004), (1.04, .0305, .0400, 0, -.004))


def torso(h, tay=True):
    """Khối lớn: lồng ngực, eo, chậu, mông, vai; rồi xương đòn, bả vai, rãnh lưng, ức đòn chũm."""
    J, k, up = h.J, h.k, h.up; o = lambda *q: A(*q) * k; P = lambda x, y, z: A(x * k, up(y), z * k); c = Clay(A(-.62 * k, .04, -.25 * k), A(.62 * k, up(1.56), .24 * k), .0045 * k); rz = lambda a: rot((0, 0, 1), a)
    R = [(.83, .150, .104, -.014), (.88, .186, .118, -.020), (.94, .184, .118, -.020), (1.00, .160, .106, -.012), (1.06, .130, .093, -.002), (1.12, .116, .087, .003), (1.18, .126, .093, .002), (1.25, .149, .103, -.002), (1.32, .160, .104, -.010), (1.39, .150, .094, -.018), (1.44, .106, .076, -.024), (1.485, .056, .056, -.024)]; c.loft([(up(y), x * k, d * k, m * k) for y, x, d, m in R], 0, pw=2.2)
    c.cone(J['clavi'] + o(.02, -.006, -.014), J['arm'] + o(-.006, -.004, 0), .039 * k, .040 * k, .042, sym=True); c.ball(J['arm'] + o(.006, -.030, 0), A(.044, .070, .049) * k, .030, turn=rz(.45), sym=True); c.ball(P(.076, 1.340, -.076), A(.058, .076, .026) * k, .045, turn=rz(-.18), sym=True)
    c.ball(P(.080, .905, -.080), A(.084, .086, .058) * k, .040, sym=True); c.ball(P(0, .862, -.004), A(.054, .050, .074) * k, .045); c.ball(P(0, 1.000, .058), A(.085, .070, .038) * k, .050)      # mông, đáy chậu, bụng dưới
    c.ball(P(.074, 1.283, .072), A(.067, .068, .065) * k, .032, turn=rz(.12), sym=True); c.ball(P(.090, 1.350, .046), A(.070, .060, .030) * k, .050, turn=rz(.35), sym=True)      # ngực trên
    ct.legs(c, J, k, k); S_, E_, H_ = J['arm'], J['fore'], J['hand']; bd = A(.766, .643, 0); (ct.stem(c, S_, E_, bd, UPPER, k, .024), ct.stem(c, E_, H_, bd, LOWER, k, .016)) if tay else 0; T1 = np.stack([bd, h.d, A(0, 0, 1)], 1); tay and c.ball(E_ + bd * .007 * k + o(0, 0, -.031), A(.011, .015, .011) * k, .014, turn=T1, sym=True)
    n = h.napeclay; g = np.meshgrid(*c.ax, indexing='ij'); m = (g[1] > up(1.36)) & (np.abs(g[0]) < .23 * k) & (np.abs(g[2]) < .16 * k); q = np.stack([e[m] for e in g], 1); w = smooth(up(1.415), up(1.462), q[:, 1]) * smooth(.150, .100, np.abs(q[:, 0]) / k); c.d[m] = np.float32(c.d[m] * (1 - w) + n.at(q) * w); c.cone(P(.040, 1.488, -.036), P(.142, 1.436, -.024), .024 * k, .024 * k, .040, sym=True)

    def fine_(p):      # nét nhỏ trên khối
        X = p / k - A(0, up(0) / k, 0); x, y, z = np.abs(X[:, 0]), X[:, 1], X[:, 2]; fr, bk = smooth(-.01, .02, z), smooth(.0, -.03, z); ly = 1.446 + .16 * np.maximum(x - .02, 0) + .008 * np.sin(np.clip(x / .13, 0, 1) * PI); e = y - ly; on = smooth(.012, .026, x) * smooth(.160, .125, x) * fr
        r = on * (.0042 * np.exp(-(e / .0080) ** 2) - .0040 * np.exp(-((e - .021) / .014) ** 2) - .0018 * np.exp(-((e + .022) / .013) ** 2)); r -= .0040 * np.exp(-(x / .011) ** 2 - ((y - 1.448) / .014) ** 2) * fr
        r -= .0055 * np.exp(-(x / .014) ** 2) * bk * smooth(.96, 1.03, y) * smooth(1.44, 1.36, y); r += .0028 * np.exp(-((x - .034) / .017) ** 2) * bk * smooth(.98, 1.05, y) * smooth(1.26, 1.14, y); r += .0032 * np.exp(-((x - (.062 + .16 * (y - 1.27))) / .011) ** 2) * bk * smooth(1.24, 1.28, y) * smooth(1.41, 1.37, y)
        r -= .0022 * np.exp(-(x / .012) ** 2) * fr * smooth(1.03, 1.08, y) * smooth(1.22, 1.17, y); t = ((p * [1, 1, 1] - 0)); return r
    c.bend(fine_); return c


def body(h, tone):
    J, k, K, up, M, sk = h.J, h.k, h.hk, h.up, h.M, h.sk; hd = J['head']; head = h.face_skin; i = [j for j, q in enumerate(M.parts) if hasattr(q, 'tie')][-1]; M.parts.pop(i); c = torso(h); Y = lambda v: (v[:, 1] - hd[1]) / K; Q = lambda v: v / k - A(0, up(0) / k, 0)
    p = c.part(110000, stuff=SKIN); X = Q(p.v); ax = np.abs(X[:, 0]); p.f = p.f[((Y(p.v) < -.0412) & (p.v[:, 1] > .112 * k))[p.f].all(1)]; p.n = c.slope(p.v); v = p.v; X = Q(v); p.v = v - p.n * (.0014 * smooth(-.082, -.070, Y(v)) + .0024 * smooth(.172, .156, v[:, 1] / k) + .0060 * k * (vest_(X, .012) | shorts_(X, .022)))[:, None]
    p.col = ct.skin_col(h, v, p.n, tone); red = np.zeros(len(v))
    for q, r, a in ((J['fore'] + A(.01, .01, -.03) * k, .035, .45), (J['shin'] + A(0, .005, .045) * k, .045, .45), (A(.09 * k, up(1.43), .04), .07, .18)): red = np.maximum(red, a * smooth(r, r * .2, np.linalg.norm((np.c_[np.abs(v[:, 0]), v[:, 1:]] - q) / k, axis=1)))
    p.col = mix(p.col, hexc('b4604a'), (red * .20)[:, None]); p.uv = p.uv % 8; tie = np.zeros(len(v)); j = v[:, 1] > up(1.36); tie[j] = smooth(-.124, -.094, Y(v)[j]) * smooth(.098, .070, np.hypot(v[j, 0], v[j, 2] - hd[2] + .03 * K) / K); y = Y(head.v); band = np.flatnonzero((y > -.098) & (y < -.040)); dd, ii = cKDTree(head.v[band]).query(p.v, 6); ww = 1 / (dd + .002) ** 2; ww /= ww.sum(1, keepdims=True); hw = np.pad(head.w, ((0, 0), (0, len(sk.names) - head.w.shape[1]))); p.col = mix(p.col, (head.col[band][ii] * ww[..., None]).sum(1), tie[:, None])
    LIMBS = ['hips', 'spine', 'chest', 'neck'] + [b + s for b in ('clavi', 'arm', 'fore', 'thigh', 'shin', 'foot') for s in 'LR']

    def weigh(q):
        W = sk.weigh(q, LIMBS, .022, soft=8); nc = sk.i('neck'); u = W[:, nc] * (1 - smooth(up(1.375), up(1.435), q.v[:, 1])); W[:, nc] -= u; W[:, sk.i('chest')] += u
        for S, g_ in (('L', 1), ('R', -1)):      # sườn và nách theo lồng ngực, không bị cánh tay kéo xoè
            v = q.v - J['arm'] * A(g_, 1, 1); d = h.d * A(g_, 1, 1); s_ = v @ d; e = np.linalg.norm(v - s_[:, None] * d, axis=1) / k; tr_ = v @ A(-.766 * g_, -.643, 0) / k; gate = 1 - smooth(.030, .062, tr_) * smooth(.050, .085, e)      # chỉ phía dưới nách; đỉnh vai để nguyên
            for b in ('arm', 'fore'): i = sk.i(b + S); u = W[:, i] * (1 - gate) * (e < .30); u = u if b == 'arm' else W[:, i] * (e > .11) * (np.abs(q.v[:, 0]) < .20 * k); W[:, i] -= u; W[:, sk.i('clavi' + S)] += .35 * u; W[:, sk.i('chest')] += .65 * u
        return W
    p.w = mix(weigh(p), (hw[band][ii] * ww[..., None]).sum(1), tie[:, None]); p.flesh = True; p.lop = 'da'; M.parts.append(p)
    # vải là lớp rời, có đất sét riêng: tựa lên chỗ nhô rồi buông xuống, hở khỏi da ở eo và gấu
    n_ = torso(h, False); n_.ball((0, up(.840), .008 * k), A(.090, .110, .078) * k, .060); st = float(n_.ax[1][1] - n_.ax[1][0]); xx = np.abs(n_.ax[0])[:, None, None]; yy = n_.ax[1][None, :, None]

    def buong(d, dai, doc, giu):      # mỗi điểm nhận bóng của chỗ nhô phía trên nó
        o = d.copy()
        for i in range(2, int(dai * k / st), 2): s = np.full_like(d, 9.); s[:, :-i] = d[:, i:]; o = np.minimum(o, s + np.float32(doc * i * st) + np.float32(giu))
        return o
    nep = lambda a, f, y0, w: lambda q: -((1 - np.abs(2 * noise(np.stack([q[:, 0] * f, q[:, 1] * 9 + np.abs(q[:, 0]) * 10, q[:, 2] * f], 1) / k + 5) - 1)) ** 2 - .3) * a * (.25 + smooth(y0 + w, y0 - w, q[:, 1]))
    qu = n_.like(); qu.d = np.float32(ndimage.gaussian_filter(buong(n_.d, .22, .16, 3. * np.maximum(.074 * k - xx, 0) * smooth(up(.80), up(.70), yy)), 2.)) - np.float32((.0070 + .0080 * smooth(up(.86), up(.58), yy) * smooth(.03 * k, .08 * k, xx)) * k); qu.bend(nep(.0060, 17, up(.76), .10))
    ao_ = n_.like(); ao_.d = np.float32(ndimage.gaussian_filter(buong(n_.d, .30, .20, 4. * np.maximum(xx - .150 * k, 0)), 2.6)); ao_.d = np.minimum(ao_.d, np.float32(n_.d)) - np.float32((.0070 + .0060 * smooth(up(1.22), up(1.02), yy)) * k); ao_.d = np.minimum(ao_.d, qu.d - np.float32(.0065 * k) + np.float32(9 * (yy > up(1.04)))); ao_.d = np.float32(ndimage.gaussian_filter(ao_.d, 1.2)); ao_.bend(nep(.0085, 19, up(1.12), .09)); tr = cKDTree(p.v)
    for b, keep, col, tris in ((ao_, vest_, 'b9ac92', 90000), (qu, shorts_, '6f6a60', 90000)):
        q = b.part(tris, stuff=CLOTH); q.f = q.f[keep(Q(q.v), -.02)[q.f].all(1)]; n1 = unit(normals(q.v, q.f)); n1 *= np.sign((n1 * q.n).sum()); q.n = n1; q.edge = np.zeros(len(q.v)); dd, j = tr.query(q.v, 60); ww = 1 / (dd + .012) ** 2; q.w = (p.w[j] * (ww / ww.sum(1, keepdims=True))[..., None]).sum(1); q.flesh = True; q.lop = 'áo' if keep is vest_ else 'quần'; q.col = hexc(col) * (.88 + .20 * fbm(q.v, 18)[:, None]); lc.weave_uv(q, (0, 0, 0), .16 * k); M.parts.append(q); lc.cut(h, q, lambda X: keep(X, 0.), hexc(col) * .80, .0036, 0, where=lambda P: True)
    return c


def vest_(X, d):
    """Áo lót ba lỗ: cổ tròn vừa, nách gọn, dài tới thắt lưng. d > 0: thu vào."""
    x, y, z = np.abs(X[:, 0]), X[:, 1], X[:, 2]; neck = mix(1.432, 1.392, smooth(-.04, .03, z)) + .25 * (x / .082) ** 7; arm = np.interp(y, [.90, 1.05, 1.22, 1.27, 1.31, 1.36, 1.42, 1.50], [.260, .215, .184, .172, .162, .142, .132, .128]); return (y > .940 + d) & (y < neck - d) & (x < arm - d) & (y < 1.255 - d + 9 * np.maximum(.150 - x, 0) + .35 * np.maximum(np.abs(z + .01) - .035, 0))


def shorts_(X, d): x, y = np.abs(X[:, 0]), X[:, 1]; return (y < 1.012 - d) & (y > .560 + d) & (x < .30)


def diu_bong(h, p, ao):
    """Bóng khuất dịu trên da và vải: trung bình quanh mỗi điểm; háng, nách không thành vệt đen."""
    n = 0; ao = ao.copy()
    for q in h.M.parts:
        i = np.arange(n, n + len(q.v)); n += len(q.v)
        if getattr(q, 'flesh', False) or hasattr(q, 'tie'):
            j = cKDTree(q.v).query(q.v, 60)[1]; a = ao[i]
            for _ in range(3): a = a[j].mean(1)
            san = .52 if getattr(q, 'lop', 'da') == 'da' else .74; ao[i] = san + (1 - san) * a
    return ao


def chu_t(m, h):
    """Thế chữ T để soi lỗi: hai tay dang ngang, bàn tay úp, chân rạng."""
    p = m.pose(); p.t['hips'] = A(0, -.030, 0) * h.k
    for S, g in (('L', 1), ('R', -1)): m.leg(p, S, .150, 0., yaw=.20); p.turn('clavi' + S, 0, 0, g * .16)
    for S, g in (('L', 1), ('R', -1)): d = h.d * A(g, 1, 1); d2 = h.d2 * A(g, 1, 1); b = A(g * .766, .643, 0); x = A(g, 0, 0); fr = lambda v: aim(v, b, x, A(0, 1, 0)); p.face('arm' + S, fr(d)); p.face('fore' + S, fr(d2)); p.face('hand' + S, fr(d2))
    return p


def kiem(h, poses):
    """Soi lưới: lỗ thủng, mặt hỏng, lệch hai bên, da lòi qua vải, mặt lật hoặc giãn quá ở từng thế."""
    M, sk, k, up = h.M, h.sk, h.k, h.up; n = len(sk.names); ten = ['da', 'áo', 'quần']; body_ = [[q for q in M.parts if getattr(q, 'lop', '') == t][0] for t in ten]; W = [np.pad(q.w, ((0, 0), (0, n - q.w.shape[1]))) for q in body_]; W = [w / w.sum(1, keepdims=True) for w in W]; loi = 0

    def noi(v): X = v / k - A(0, up(0) / k, 0); return 'x %.2f y %.2f z %.2f' % tuple(X)
    for t, q in zip(ten, body_):
        e = np.sort(np.concatenate([q.f[:, [0, 1]], q.f[:, [1, 2]], q.f[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); ho = [l for l in lc.loops(q)]; ar = np.linalg.norm(np.cross(q.v[q.f[:, 1]] - q.v[q.f[:, 0]], q.v[q.f[:, 2]] - q.v[q.f[:, 0]]), axis=1); d = cKDTree(q.v).query(q.v * A(-1, 1, 1))[0]; bad = int((c > 2).sum()); loi += bad + int(~np.isfinite(q.v).all())
        print('  %-5s %6d tam giác | cạnh chung hơn 2 mặt %d | mặt dẹt %d | lệch hai bên lớn nhất %.1f mm | miệng hở:' % (t, len(q.f), bad, (ar < 1e-12).sum(), d.max() * 1000), ', '.join('%s (%d)' % (noi(q.v[l].mean(0)), len(l)) for l in ho))
    for name, p in poses.items():
        G = {b: p.glob(b) for b in sk.names}; O = sk.glob if False else None; P0 = Pose(sk); R0 = {b: P0.glob(b) for b in sk.names}; T = np.stack([np.c_[G[b][0] @ R0[b][0].T, G[b][1] - G[b][0] @ R0[b][0].T @ R0[b][1]] for b in sk.names]); V = []
        for t, q, w in zip(ten, body_, W):
            Q = np.einsum('vb,bij->vij', w, T); v = np.einsum('vij,vj->vi', Q[:, :, :3], q.v) + Q[:, :, 3]; V.append(v); f = q.f; cr = lambda x: np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); a, b_ = cr(q.v), cr(v); s = np.linalg.norm(b_, axis=1) / np.maximum(np.linalg.norm(a, axis=1), 1e-12); ro = np.einsum('vij,vj->vi', Q[:, :, :3], q.n)[f].mean(1); chieu = np.sign(np.median((a * q.n[f].mean(1)).sum(1))); lat = (chieu * (b_ * ro).sum(1) < 0) & (np.linalg.norm(a, axis=1) > 1e-9); to = (s > 4) & (np.linalg.norm(a, axis=1) > 1e-9); loi += int(lat.sum() > len(f) * .002); print('  thế %-5s %-5s mặt lật %d%s | giãn quá 4 lần %d%s | thấp nhất y %.3f' % (name, t, lat.sum(), ' quanh ' + noi(np.median(q.v[f[lat]].mean(1), 0)) if lat.any() else '', to.sum(), ' quanh ' + noi(np.median(q.v[f[to]].mean(1), 0)) if to.any() else '', v[np.unique(f), 1].min()))
        for t, i in (('áo', 1), ('quần', 2)):
            q = body_[i]; tr = cKDTree(V[i]); g = np.cross(V[i][q.f[:, 1]] - V[i][q.f[:, 0]], V[i][q.f[:, 2]] - V[i][q.f[:, 0]]); N = np.zeros_like(V[i]); [np.add.at(N, q.f[:, j], g) for j in range(3)]; N = unit(N); N *= np.sign((N * np.einsum('vb,bij,vj->vi', W[i], T[:, :, :3], q.n)).sum(1))[:, None]; d, j = tr.query(V[0]); o = ((V[0] - V[i][j]) * N[j]).sum(1); X = body_[0].v / k - A(0, up(0) / k, 0); sau = (vest_ if i == 1 else shorts_)(X, .010); lo = sau & (d < .02) & (o > 0); loi += int(lo.sum() > 0); print('  thế %-5s da lòi qua %s: %d điểm%s' % (name, t, lo.sum(), ' quanh ' + noi(np.median(body_[0].v[lo], 0)) if lo.any() else ''))
    print('  KẾT QUẢ:', 'sạch' if not loi else '%d chỗ cần xem' % loi)


def shape():
    h = Than(1.73, fem=1., headk=.965, wide=.98, limb=.94, bust=.80, leg=1.0, seed=611); k = h.k; lc.sink(h, .024); H.sculpt = soft_face
    try: mm = mau.like(h, 'carys', FACE, SK)
    finally: H.sculpt = _sculpt
    h.face_skin = [p for p in h.M.parts if p.stuff[0] == SKIN][0]; tone = ''.join('%02x' % int(round(q * 255)) for q in np.clip(mm.tone, 0, 1)); h.tone = mm.tone; mane(h, mm); lc.nape(h, mm.tone); body(h, tone); ct.foot(h, tone); h.hands(skin=tone, tris=6000); lc.plait(h, DARK, LIGHT, TIP, name='bim', long=1.25, side=-1, seed=5, over=lc.whole(h)); return h


if __name__ == '__main__':
    h = shape(); m = Mover(h, 0., dict(hipr=.050, shift=.026, tilt=.050, feet=((.0, .05), (.0, -.03)))); xuong.them(h); half = lambda p, t: xuong.face(p, smile=.30, up=.06, squint=.22); C = xuong.Clips(h.sk, dict(idle=half, walk=half, run=half, talk=half))

    def arms(p, t, mode):
        if mode in ('walk', 'run'): m.swing(p, t, 1. if mode == 'run' else 0.); return
        for S, g in (('L', 1), ('R', -1)): q = p.glob('arm' + S)[1] / h.k; m.hand(p, S, q + A(g * .150, -.450 + .004 * wave(t, 1), .060 + .02 * (g > 0)), curl=.40)
    h.softly = lambda p, ao, was=h.softly: diu_bong(h, p, was(p, ao))
    common(m, C, arms, None, dict(stride=.60, lift=.082, sway=.026, width=-.010, bob=.024), dict(speed=4.0, stride=.86), wspeed=1.30, secs=5.0); C.bake('chu_t', lambda t: chu_t(m, h), 1.0); h.sk.meta['tall'] = 1.73; h.sk.was = {}; kiem(h, dict(nghi=Pose(h.sk), chu_t=chu_t(m, h))); finish(h, 'carys_than', C)
