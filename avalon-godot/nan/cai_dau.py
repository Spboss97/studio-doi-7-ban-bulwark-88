"""Đầu của Cai: khuôn mặt đã nặn (nan/mat-cai/cai-dau.npz) trên một lớp da liền từ mặt, tai, sọ xuống cổ. Phiếu: nan/mau/cai/PHIEU.md.
   python3 cai_dau.py      chỉ dựng đầu, in độ lệch so với khuôn"""
import clay
from npc import *
import head as H, mau, khuon
from khuon import TO

FACE = dict(jaw=.95, chin=1.0, brow=.95, nose=.92, eye=1.14, open=1.0, iris='402715', haircol='4a2c1a', cheek=1.0, stubble=0., young=.25, dirt=.0, ear=.35, brows=False, lash=.0, softlid=1)
_sculpt = H.sculpt


def ear(c):
    """Tai thật: vành, gờ đối vành, hõm, bình tai, dái tai. Khung tai: u ra sau, v lên trên, w ra ngoài."""
    O = A(.0655, .0885, .0015); U = unit(A(.46, 0, -.89)); V = unit(A(.05, .97, -.20)); N = unit(np.cross(U, V)); N = N * np.sign(N[0]); V = np.cross(N, U) * np.sign(np.cross(N, U)[1]); B = np.stack([U, V, N], 1)
    P = lambda *q: [O + B @ (A(*x) * .001) for x in q]; r = lambda *q: np.array(q) * .001
    ball = lambda p, s, k, op='+': c.ball(P(p)[0], r(*s), k * .001, op, turn=B, sym=True); path = lambda pts, rr, k, op='+', n=22: c.path(curve(P(*pts), n), spread(list(r(*rr)), n), k * .001, op, sym=True)
    ball((15, 4, -1.5), (15.5, 25, 3.2), 4); ball((9, 2, -7), (9, 21, 7), 8)                                                          # phiến tai và chân tai
    ball((12, -5, 3.5), (8.5, 10.5, 6.5), 2.5, '-'); ball((12.5, 8, 2.6), (7.5, 5.0, 3.6), 2, '-')                                                     # hõm tai
    path([(12, 21, 2.2), (21, 19, 2.6), (25.5, 9, 2.6), (24.5, -2, 2.4), (20.5, -11, 2.0)], (1.2, 1.9, 2.1, 1.9, 1.2), 1.6, '-')                    # rãnh thuyền
    path([(11, 15, 1.4), (17.5, 12.5, 2.0), (20.5, 5, 2.4), (20.5, -4, 2.4), (17, -12, 2.2), (12.0, -15.5, 2.4)], (1.3, 1.8, 2.1, 2.1, 1.9, 2.2), 2)      # gờ đối vành
    path([(9.5, 1, .8), (5, 4.5, 1.8), (3.5, 13, 2.6), (7, 22, 3.0), (14.5, 27, 3.4), (23, 25, 3.8), (29, 17, 4.0), (30.5, 6, 3.8), (28.5, -5, 3.2), (24, -14, 2.4), (18, -21, 1.6)], (1.4, 1.9, 2.2, 2.4, 2.5, 2.6, 2.6, 2.5, 2.3, 2.1, 2.0), 1.5, n=34)      # vành
    ball((3.4, -5, 2.4), (3.0, 5.0, 3.2), 2.5); ball((12, -22, .4), (7.6, 7.2, 3.4), 3.5); ball((6.5, -11.5, 3.5), (1.8, 2.6, 3.2), 1.5, '-')                      # bình tai, dái tai, khuyết


def sculpt(o):
    r = clay.ROUGH; clay.ROUGH = r * .62      # lưới đất mịn hơn, cho tai
    try: c, q, e = _sculpt(o)
    finally: clay.ROUGH = r
    ear(c)
    c.cone((0, .030, -.012), (0, -.118, -.020), .0550, .0630, .022); c.cone((0, .010, .0000), (0, -.118, -.006), .0440, .0500, .020)                 # cổ đàn ông
    c.cone((.057, .050, -.022), (.013, -.120, .034), .0125, .0085, .016, sym=True); c.ball((0, -.040, .0425), (.0085, .0125, .0070), .012); c.cone((0, -.050, .040), (0, -.105, .034), .008, .008, .014)      # gân cổ, yết hầu, khí quản
    c.cone((.022, .020, -.052), (.040, -.118, -.050), .022, .030, .025, sym=True); return c, q, e


def head(h, detail=56000):
    H.sculpt = sculpt
    try: return mau.like(h, 'cai', FACE, 'c79678', detail)
    finally: H.sculpt = _sculpt


def clay_of(h):
    """Đất sét của cái đầu mới, đúng theo lưới da: mũ, tóc và cổ dựa vào đây."""
    from scipy.spatial import cKDTree
    c = h.h['clay']; p = [q for q in h.M.parts if q.stuff[0] == SKIN][0]; v = (p.v - h.J['head']) / h.hk; t = p.f; a, b, d = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; P = np.r_[v, (a + b + d) / 3]; n = np.r_[p.n, unit(np.cross(b - a, d - a))]; n[len(v):] *= np.sign((n[len(v):] * p.n[t[:, 0]]).sum(1))[:, None]
    g = np.stack(np.meshgrid(*c.ax, indexing='ij'), -1).reshape(-1, 3); near = np.abs(c.d.ravel()) < .03; r, i = cKDTree(P).query(g[near], 6, workers=4); s_ = ((g[near][:, None] - P[i]) * n[i]).sum(-1).mean(1); o = c.d.ravel().copy(); o[near] = np.where(np.abs(s_) < .004, s_, np.sign(s_) * r[:, 0]); e = np.abs(g[:, 0]) - h.mat[0]      # hốc mắt và khe miệng coi như kín
    c.d = np.float32(ndimage.gaussian_filter(o.reshape(c.d.shape), .7)); r_ = np.linalg.norm(np.stack([e, g[:, 1] - h.mat[1], g[:, 2] - h.mat[2]], 1), axis=1) - .0146; c.d = np.minimum(c.d, np.float32(r_.reshape(c.d.shape)))


def strands(P, w, nn, col, wide=3):
    """Nhiều dải tóc một lượt. P (sợi, điểm, 3), w (sợi, điểm) nửa bề ngang, nn hướng ra ngoài, col (sợi, điểm, 3)."""
    n, m, _ = P.shape; T = unit(np.gradient(P, axis=1)); s = unit(np.cross(T, nn)); nn = unit(np.cross(s, T)); u = np.array([-1., 0, 1]) if wide == 3 else np.array([-1., 1]); W = w[..., None, None]
    V = P[:, :, None] + s[:, :, None] * u[:, None] * W + nn[:, :, None] * (W * .28 * (1 - np.abs(u))[:, None]); N = unit(nn[:, :, None] + s[:, :, None] * (u * .38)[:, None]); q = len(u); C = col[:, :, None] * np.where(u == 0, 1.06, .88)[:, None]
    i, j, k = np.meshgrid(np.arange(n), np.arange(m - 1), np.arange(q - 1), indexing='ij'); a = (i * m * q + j * q + k).ravel(); f = np.concatenate([np.stack([a, a + 1, a + q], 1), np.stack([a + 1, a + q + 1, a + q], 1)]); V, N = V.reshape(-1, 3), N.reshape(-1, 3); g = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); bad = (g * N[f[:, 0]]).sum(1) > 0; f[bad] = f[bad][:, ::-1]
    p = Part(V, f, N, stuff=HAIR); p.col = np.clip(C.reshape(-1, 3), 0, 1); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]; p.uv = np.stack([40. + np.broadcast_to(d[None, :, None], (n, m, q)), np.broadcast_to((np.arange(n) * .37 % 5)[:, None, None] + u * .01, (n, m, q))], -1).reshape(-1, 2); return p


NCH = 9      # số chuỗi xương của tóc


def hair(h, thick=1., dark='2b1810', mid='54301e', light='84492c'):
    """Tóc đã nặn (2.400 lọn): mảng lọn rộng nằm dưới, sợi mảnh phủ trên. Từ trên tai trở xuống treo vào chín chuỗi xương ba đốt; gió thổi trong actor.gd."""
    k, hd, sk, M = h.hk, h.J['head'], h.sk, h.M; g = np.random.default_rng(7); Q = TO(h.khuon.q['toc'].astype(float)); n = len(Q); cl = h.h['clay']; pick = g.permutation(n)[:int(n * thick)]; Q = Q[pick]
    Q = Q[~((Q[:, -1, 1] < .012) & (Q[:, -1, 2] > -.006))]; n = len(Q)      # lọn lẻ rơi ra trước cổ, chạm khăn: bỏ
    e = Q[:, [0, -1]].copy(); Q = ndimage.gaussian_filter1d(Q, 1.1, axis=1, mode='nearest'); Q[:, 0] = e[:, 0]; Q[:, -1] = .5 * Q[:, -1] + .5 * e[:, 1]      # chải mượt, bỏ chỗ gãy khúc
    for _ in range(2):      # không sợi nào lặn vào da
        d = cl.at(Q); t = np.linspace(0, 1, Q.shape[1]); lift = .0016 + .0022 * t * smooth(0, .1, t); Q = Q + cl.slope(Q) * np.clip(lift - d, 0, .02)[..., None]
    r_ = Q[:, 0]; side = np.sign(Q[:, 3, 0] - r_[:, 0]); top = (np.abs(r_[:, 0]) < .020) & (r_[:, 1] > .14) & (side * r_[:, 0] > 0); u_ = np.linspace(0, 1, Q.shape[1])      # chân tóc mọc sát đường rẽ ngôi
    Q[..., 0] -= (side * .0042 * top * smooth(.020, .008, np.abs(r_[:, 0])))[:, None] * (1 - u_) ** 2
    root = Q[:, 0].copy(); O = A(0, .115, -.012); ang = np.arctan2(Q[..., 0], -(Q[..., 2] + .012)); Y = (.128, .078, .028, -.022); cen = np.linspace(-2.05, 2.05, NCH); names = []
    for a in cen:
        near = np.exp(-((ang - a) / .26) ** 2); L_ = []
        for y in Y: w = near * np.exp(-((Q[..., 1] - y) / .014) ** 2); L_.append((Q * w[..., None]).sum((0, 1)) / w.sum() if w.sum() > .5 else L_[-1] + A(np.sin(a) * .004, -.05, -np.cos(a) * .004) if L_ else A(np.sin(a) * .080, y, -.012 - np.cos(a) * .088))
        names.append(sk.chain('toc%d_' % (len(names) + 1), 'head', [hd + q * k for q in L_], .009, stiff=.75, drag=.32, grav=.22, kind='hair'))
    P0 = lambda *q: hd + A(*q) * k; sk.shield('head', P0(0, .135, -.022), P0(0, .110, -.010), .068 * k); sk.shield('neck', P0(0, .010, -.012), P0(0, -.070, -.014), .050 * k)      # tóc không bay xuyên sọ và cổ
    big = np.zeros(n, bool); big[:int(n * .42)] = 1; tone = g.random(n) ** 1.3
    for sel, wide, w0, up_ in ((big, 3, .0056, 0.), (~big, 2, .0015, .0012)):
        P = Q[sel]; m = 10; x = np.linspace(0, P.shape[1] - 1, m); i = np.minimum(x.astype(int), P.shape[1] - 2); f = (x - i)[None, :, None]; P = P[:, i] * (1 - f) + P[:, i + 1] * f; u = np.linspace(0, 1, m)[None]; W = w0 * g.uniform(.7, 1.3, (len(P), 1)) * (.50 + .62 * np.sin(PI * np.clip(.10 + .74 * u, 0, 1))) * smooth(1.03, .60, u); nn = unit(P - O - A(0, 1, 0) * np.minimum(P[..., 1:2] - .115, 0) * .8); P = P + nn * up_
        c = mix(hexc(dark), hexc(mid), np.clip(.25 + tone[sel][:, None, None] * .9, 0, 1)); c = mix(c, hexc(light), (tone[sel][:, None] ** 2 * smooth(.15, .7, u) * .75)[..., None]) * g.uniform(.88, 1.10, (len(P), 1, 1)) * mix(.62, 1., smooth(.0, .22, u))[..., None]
        p = strands(P, W, nn, c, wide); v = p.v.copy(); a = np.arctan2(v[:, 0], -(v[:, 2] + .012)); s_ = np.clip((Y[0] - v[:, 1]) / (Y[0] - Y[-1]), 0, 1); hang = smooth(Y[0] + .022, Y[0] - .030, v[:, 1]); y = np.clip((a - cen[0]) / (cen[1] - cen[0]), 0, NCH - 1); i0 = np.minimum(y.astype(int), NCH - 2); fr = y - i0; ww = np.zeros((len(v), len(sk.names)))
        for j in range(NCH): z = np.where(i0 == j, 1 - fr, 0) + np.where(i0 + 1 == j, fr, 0); ww += along(sk, p, names[j], s_, 'head') * z[:, None]
        ww *= hang[:, None]; ww[:, sk.i('head')] += 1 - hang; p.map(None, hd, k); p.free = True; M.add(p, w=ww)
    return root


def fuzz(h):
    """Lông mày, mi và râu lún phún đã nặn; đi theo da ở đúng chỗ mọc."""
    from scipy.spatial import cKDTree
    k, hd, M = h.hk, h.J['head'], h.M; g = np.random.default_rng(11); q = h.khuon.q; L = TO(q['long'].astype(float)); s = h.face_skin; sv = (s.v - hd) / k; tr = cKDTree(sv); y = q['long'][:, 0, 1].astype(float)
    lanh = khuon.Khuon.face(q['long'][:, 0].astype(float)) > .6      # lông mọc trên mép khuôn vỡ thì bỏ
    for sel, m, w, col, keep in ((y > .02, 4, .00026, '4a3022', .34), ((y > -.06) & (y <= .02), 4, .00028, '1c110c', 1.), ((y <= -.06) & lanh, 2, .00020, '5a3b28', .40)):
        i = np.flatnonzero(sel); i = i[g.random(len(i)) < keep]; P = L[i][:, np.linspace(0, L.shape[1] - 1, m).round().astype(int)]; d, j = tr.query(P[:, 0]); r = P[:, 0] - sv[j]; P = P - (s.n[j] * ((r * s.n[j]).sum(1, keepdims=True)))[:, None] + s.n[j][:, None] * .0002      # chân lông nằm trên da
        nn = np.repeat(s.n[j][:, None], m, 1); u = np.linspace(0, 1, m)[None]; p = strands(P, w * (1.25 - 1.1 * u) * g.uniform(.8, 1.25, (len(P), 1)), nn, hexc(col) * g.uniform(.75, 1.35, (len(P), 1, 1)) * np.ones((1, m, 1)), 2); p.map(None, hd, k); p.flesh = True; W = np.repeat(s.w[j], m * 2, 0); M.add(p, w=np.pad(W, ((0, 0), (0, len(h.sk.names) - W.shape[1]))))


def whole(h, thick=1.):
    """Đầu đầy đủ của Cai. Gọi thay cho h.head() và messy()."""
    n = len(h.M.parts); lang = __import__('lang_chai'); lang.sink(h, .018); m = head(h); h.khuon, h.mat = m.khuon, m.eye; h.face_skin = s = h.M.parts[n]; h.tone = m.tone; clay_of(h); lang.nape(h, m.tone); root = hair(h, thick)
    from scipy.spatial import cKDTree
    v = (s.v - h.J['head']) / h.hk; d = cKDTree(root).query(v)[0]; w = smooth(.018, .006, d) * smooth(.052, .078, v[:, 1]) * (1 - np.pad(m.tai, (0, len(v) - len(m.tai)))); s.col = mix(s.col, hexc('3a2318'), .95 * w[:, None]); fuzz(h); return m      # chân tóc sẫm trên da đầu


if __name__ == '__main__':
    import sys; h = Human(1.76, headk=1.12, wide=1.0, limb=1.04, seed=2); m = whole(h); hd = h.J['head']; print([(int(p.stuff[0]), len(p.f)) for p in h.M.parts], sum(len(p.f) for p in h.M.parts)); q = join([p for p in h.M.parts]); V = (q.v - hd) / h.hk; np.savez(sys.argv[1], v=V, n=q.n, c=q.col, f=q.f, skin=len(h.M.parts[0].f)) if len(sys.argv) > 1 else None
