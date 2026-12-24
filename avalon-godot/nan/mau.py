"""Mặt nặn theo hình mẫu: kéo mặt đất sét của head.py cho 468 mốc trùng với mốc đo trên hình, dán lớp da nhìn thẳng, gắn xương nét mặt.
Mốc nằm ở nan/mau/TÊN.npz (src: mốc trên mặt đất sét, dst: đích, hệ đầu); da ở nhan-vat/TÊN_da.png: x -.13...13, y -.04...22, kênh trong suốt là chỗ da có hiệu lực."""
import os, trimesh
from scipy.interpolate import RBFInterpolator
from npc import *
import head as H
from beasts import orb
HERE = os.path.dirname(os.path.abspath(__file__)); BOX = (.13, .22, .26); ER_ = .0131


class Mau:
    def __init__(s, name):
        z = np.load(os.path.join(HERE, 'mau', name + '.npz')); s.name = name; ok = z['ok'].copy(); ok[468:] = False; s.src, s.dst = z['src'][ok], z['dst'][ok]; d = z['dst']; s.all = d; s.prof = z['prof']
        from PIL import Image; f = os.path.join(HERE, '..', 'nhan-vat', name + '_da.png'); f = f if os.path.exists(f) else os.path.join(HERE, 'ra', name + '_da.png'); s.skin = np.asarray(Image.open(f)).astype(float) / 255
        iris = (d[473] + d[468] * [-1, 1, 1]) / 2; s.eye = A(iris[0], iris[1], iris[2] - .0012 - ER_)

    def field(s, clay):
        """Trường kéo: mốc đi về đích, sọ sau, đỉnh đầu, tai và cổ đứng yên."""
        g = np.random.default_rng(4); p = g.uniform((-.10, -.11, -.13), (.10, .25, .10), (4000, 3)); p = clay.onto(p); p = p[(np.abs(clay.at(p)) < .002) & ((p[:, 2] < -.022) | (p[:, 1] > .212) | (p[:, 1] < -.048) | (np.abs(p[:, 0]) > .0725))]; keep = []
        for q in p:
            if all(np.linalg.norm(q - r) > (.012 if abs(q[0]) > .0725 else .024) for r in keep): keep.append(q)
        keep = np.array(keep); s.f = RBFInterpolator(np.r_[s.src, keep], np.r_[s.dst - s.src, keep * 0], kernel='thin_plate_spline', smoothing=2e-6); return s

    def pull(s, v): return v + s.f(v)

    def at(s, v):
        """Màu da và chỗ trên tấm da của mỗi điểm (hệ đầu)."""
        u = np.stack([(v[:, 0] + BOX[0]) / BOX[2], (BOX[1] - v[:, 1]) / BOX[2]], 1); n = s.skin.shape[0]; c = np.stack([ndimage.map_coordinates(ndimage.uniform_filter(s.skin[..., i], 9), [u[:, 1] * n, u[:, 0] * n], order=1, mode='nearest') for i in range(4)], 1); return u, c[:, :3], c[:, 3]


MW = .0245      # nửa bề ngang khe miệng


def mouth(m, sk, p, v, W, hd, k):
    """Rạch khe miệng theo đường môi của hình, môi trên theo đầu, môi dưới theo hàm, hai mép ở giữa."""
    q = m.all[[61, 78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 291]]; q = q[np.argsort(q[:, 0])]; q[:, 1] = (q[:, 1] + q[::-1, 1]) / 2; line = lambda x: np.interp(x, q[:, 0], ndimage.gaussian_filter1d(q[:, 1], 1.0)); m.line = line
    v = v.copy(); near = (np.abs(v[:, 0]) < MW + .003) & (np.abs(v[:, 1] - line(v[:, 0])) < .008) & (v[:, 2] > .06); u = v[:, 1] - line(v[:, 0]); f = p.f
    e = np.unique(np.sort(np.concatenate([f[:, :2], f[:, 1:], f[:, [2, 0]]]), 1), axis=0); e = e[near[e].all(1) & (np.abs(v[e, 0]).max(1) < MW)]
    for _ in range(3):
        c = e[u[e[:, 0]] * u[e[:, 1]] < 0]; j = c[np.arange(len(c)), np.abs(u[c]).argmin(1)]; v[j, 1] = line(v[j, 0]); u[j] = 0
    on = np.flatnonzero((u == 0) & near); ed = np.sort(np.concatenate([f[:, :2], f[:, 1:], f[:, [2, 0]]]), 1); cen = (v[f].mean(1)); low = cen[:, 1] < line(cen[:, 0]); both = np.zeros(len(v), int); np.bitwise_or.at(both, f[low].ravel(), 1); np.bitwise_or.at(both, f[~low].ravel(), 2)
    inner = np.array([i for i in on if both[i] == 3 and abs(v[i, 0]) < MW - .0006], int); new = np.full(len(v), -1); new[inner] = len(v) + np.arange(len(inner)); f = f.copy(); a = f[low]; f[low] = np.where(new[a] >= 0, new[a], a); p.f = f; n0 = len(v)
    for nm, x in list(vars(p).items()):
        if isinstance(x, np.ndarray) and x.ndim and len(x) == n0 and nm != 'f': setattr(p, nm, np.concatenate([x, x[inner]]))
    v = np.concatenate([v, v[inner]]); p.v = hd + v * k; W = np.concatenate([W, W[inner]]); m.front = np.concatenate([m.front, m.front[inner]]); u = np.concatenate([u, u[inner] * 0 - 1e-5]); u[inner] = 1e-5
    ax, z, y = np.abs(v[:, 0]), v[:, 2], v[:, 1]; sp = 1 - smooth(.010, MW, ax); H_, J_ = sk.i('head'), sk.i('jaw'); j = (sp * (u < 0) + (1 - sp) * smooth(.013, -.013, u)) * smooth(.030, .066, z) * smooth(-.045, -.02, y); j = np.maximum(j, smooth(.03, -.005, y) * smooth(.02, .06, z) * smooth(-.045, -.015, y)) * smooth(.054, .028, ax); T = W[:, H_] + W[:, J_]; W[:, J_] = np.minimum(j, 1) * T; W[:, H_] = T - W[:, J_]
    o = inner[np.argsort(v[inner, 0])]; return v, W, (o, new[o])


def inside(h, m, p, lips_, hd, k):
    """Mặt trong của môi, khoang miệng, răng và lưỡi."""
    up_, lo_ = lips_; q = []; M = h.M
    for ids, g in ((up_, 1), (lo_, -1)):
        a = (p.v[ids] - hd) / k; t = smooth(MW, MW * .55, np.abs(a[:, 0])); R = [a, a + np.stack([0 * t, g * .0008 * t, -.0035 * t - .0006], 1), a + np.stack([-a[:, 0] * .05, g * .0035 * t, -.0075 * t - .001], 1), a + np.stack([-a[:, 0] * .10, g * .012 * t, -.0110 * t - .001], 1)]; n = len(a); G = np.array(R); i, j = np.meshgrid(np.arange(3), np.arange(n - 1), indexing='ij'); s = (i * n + j).ravel(); f = np.concatenate([np.stack([s, s + 1, s + n], 1), np.stack([s + 1, s + n + 1, s + n], 1)]); nn = unit(np.tile(A(0, -g * .8, .6), (4 * n, 1))); V = G.reshape(-1, 3); c = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); f = np.where((np.einsum('ij,ij->i', c, nn[f[:, 0]]) > 0)[:, None], f[:, ::-1], f)
        z = Part(hd + V * k, f, nn, stuff=SKIN); z.col = np.concatenate([p.col[ids] * A(.80, .55, .55), np.tile(hexc('8c4440'), (n, 1)), np.tile(hexc('6a2c2a'), (n, 1)), np.tile(hexc('2c1010'), (n, 1))]); z.flesh = True; M.add(z, w=np.tile(p.w[ids], (4, 1)))
    y0, z0 = m.line(0.), (p.v[up_[len(up_) // 2]] - hd)[2] / k; c = orb((0, 0, 0), 1., 16, stuff=CLOTH, col=hexc('1c0908')); c.v = c.v * A(.024, .020, .010) + A(0, y0 - .001, z0 - .036); c.n = -c.n; c.f = c.f[:, ::-1]; c.map(None, hd, k); c.w = np.zeros((len(c.v), len(h.sk.names))); jw = smooth(y0 + .006, y0 - .010, (c.v[:, 1] - hd[1]) / k); c.w[:, h.sk.i('jaw')] = jw; c.w[:, h.sk.i('head')] = 1 - jw; M.add(c, w=c.w)
    for g, wid, tall, dz, y_, bone in ((1, (.0084, .0066, .0074, .0068, .0066), .0086, .0100, y0 + .0016, 'head'), (-1, (.0056, .0060, .0068, .0068, .0070), .0072, .0125, y0 - .0052, 'jaw')):
        T = []
        for s in (1, -1):
            x = 0.
            for i, w_ in enumerate(wid): th = (x + w_ / 2) / .0245; x += w_; P = A(s * .0235 * np.sin(th), y_ - g * .0004 * (i == 1), z0 - dz - .0215 * (1 - np.cos(th)) * 1.15); T.append(box((0, 0, 0), (w_ * .97, tall * (1, .93, 1.02, .88, .85)[i], .0046), None, .0017, stuff=BONE, col=hexc('f4ecdc') * (1 - .03 * i)).map(rot((0, 1, 0), s * th), P))
        T = join(T).map(None, hd, k); T.mouth = 'teeth_T' if g > 0 else 'teeth_B'; M.add(T, bone, soft=0)
    t = orb((0, 0, 0), 1., 16, stuff=SKIN, col=hexc('a5524c')); tip = z0 - .013; root = min(tip - .034, .018); t.v = t.v * A(.0165, .0050, (tip - root) / 2) + A(0, y0 - .0078, (tip + root) / 2); t = t.map(None, hd, k); t.mouth = 'tongue'; M.add(t, 'jaw', soft=0)      # the root of the tongue reaches back to its last bone however far the mouth stands out


def bam(h, m, v, f):
    """Ép lưới lên khuôn mặt đã nặn (khuon.py), rồi làm trơn hàm sau, gáy và cổ, nơi khuôn không có da lành."""
    import khuon; k = m.khuon = khuon.Khuon(); v = k.press(v, f, normals, hold=smooth(-.045, -.075, v[:, 1])); q = khuon.BACK(v); x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]
    from scipy import sparse
    E = np.unique(np.sort(np.concatenate([f[:, :2], f[:, 1:], f[:, [2, 0]]]), 1), axis=0); L = sparse.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (len(v), len(v))).tocsr(); dg = np.asarray(L.sum(1)).ravel()
    tai = smooth(.060, .066, x) * smooth(.048, .056, y) * smooth(.128, .120, y) * smooth(-.044, -.036, z) * smooth(.016, .008, z); w = ((1 - smooth(.0, .5, k.w)) * (1 - tai))[:, None]
    from scipy.sparse.linalg import splu      # vùng khuôn hỏng căng như màng: chỉ giữ mặt lành, tai, đỉnh và sau sọ, chân cổ
    D = sparse.identity(len(v)) - sparse.diags(1 / dg) @ L; giu = smooth(.02, .5, k.w) * 40 + tai * 40 + smooth(-.05, -.07, y) * 5 + .02 * smooth(.02, -.02, z) * smooth(.075, .10, y) + .0006
    for _ in range(2): lu = splu(((D.T @ D) * 60 + sparse.diags(giu)).tocsc()); v = np.stack([lu.solve(giu * v[:, a]) for a in range(3)], 1)
    m.tai = tai; return v


def like(h, name, o, skin, detail=42000):
    """Đặt đầu theo mẫu lên người h. Trả về Mau để kéo cả tóc, khăn theo."""
    m = Mau(name); hd = h.J['head']; k = h.hk; n0 = len(h.M.parts); sk = h.sk
    with fine(1.): h.head(o, skin, detail)
    m.field(h.h['clay']); new = h.M.parts[n0:]; del h.M.parts[n0:]
    for S, g in (('L', 1), ('R', -1)):      # tâm mắt mới; xương nét mặt
        e = hd + m.eye * A(g, 1, 1) * k
        for b in ('eye', 'lid'): sk.pos[sk.i(b + S)] = e.copy()
    skin_ = new[0]; v = (skin_.v - hd) / k; W = np.pad(skin_.w, ((0, 0), (0, len(sk.names) - skin_.w.shape[1]))); v = m.pull(v)
    if name == 'cai': v = bam(h, m, v, skin_.f)
    else:
        py, pz = m.prof.T      # trục giữa đi đúng đường nghiêng của hình
        tm = trimesh.Trimesh(v, skin_.f, process=False); o_ = np.c_[py * 0 + 1e-4, py, py * 0 + .3]; l, i, _ = tm.ray.intersects_location(o_, np.tile([0., 0, -1], (len(py), 1)), multiple_hits=False); dz = np.zeros(len(py)); dz[i] = pz[i] - l[:, 2]; dz = ndimage.gaussian_filter1d(np.clip(dz, -.009, .010) * smooth(0, .006, py - py[0]) * smooth(0, .010, py[-1] - py), 1.6); y_ = v[:, 1]; wx = np.where(y_ < .034, .017, .0105); v[:, 2] += np.interp(y_, py, dz, 0, 0) * np.exp(-(v[:, 0] / wx) ** 2) * smooth(.03, .06, v[:, 2])
        from scipy import sparse
        E_ = np.unique(np.sort(np.concatenate([skin_.f[:, [0, 1]], skin_.f[:, [1, 2]], skin_.f[:, [2, 0]]]), 1), axis=0); L_ = sparse.coo_matrix((np.ones(2 * len(E_)), (np.r_[E_[:, 0], E_[:, 1]], np.r_[E_[:, 1], E_[:, 0]])), (len(v), len(v))).tocsr(); dg = np.asarray(L_.sum(1)); wn = (np.exp(-(v[:, 0] / .013) ** 4 - ((v[:, 1] - .068) / .013) ** 4) * (v[:, 2] > .05))[:, None]
        for _ in range(40): v += (L_ @ v / dg - v) * wn * .5      # chóp mũi tròn
        jy = np.interp(v[:, 2], [-.03, .0, .03, .06, .08], [.066, .052, .030, .008, -.004]) - o.get('sag', 0.) * smooth(.0, .03, v[:, 2]); s_ = np.sign(v[:, 0]); x_ = np.abs(v[:, 0]); g_ = smooth(-.045, -.020, v[:, 2]) * smooth(.080, .055, v[:, 2]) * smooth(-.10, -.05, v[:, 1]); u_ = 1 - g_ * (1 - smooth(jy - .020, jy + .016, v[:, 1])); v[:, 0] = s_ * np.where(x_ > .044, .044 + (x_ - .044) * u_, x_)      # góc hàm lên cao về phía dái tai
        wn = (smooth(-.105, -.090, v[:, 1]) * smooth(.012, -.012, v[:, 1] - .5 * np.maximum(jy, 0)) * smooth(.075, .050, v[:, 2]))[:, None]
        for _ in range(30): v += (L_ @ v / dg - v) * wn * .5      # cổ trơn
    for g in (1, -1):      # mí ôm sát nhãn cầu
        d = v - m.eye * A(g, 1, 1); r = np.linalg.norm(d, axis=1); w = (r < ER_ + .0011) & (d[:, 2] > -.002); v[w] = m.eye * A(g, 1, 1) + d[w] / r[w, None] * (ER_ + .0011)
    skin_.v = hd + v * k; n_ = normals(v, skin_.f); skin_.n = n_ * np.sign((n_ * skin_.n).sum())
    u, c, a = m.at(v); yy, xx = np.mgrid[0:m.skin.shape[0], 0:m.skin.shape[0]] / m.skin.shape[0]; Y_, X_ = BOX[1] - yy * BOX[2], xx * BOX[2] - BOX[0]; tone = lambda lo, hi, w_: next(q[:, :3].mean(0) for q in (m.skin[(Y_ > lo) & (Y_ < hi) & (np.abs(X_) < w_) & (m.skin[..., 3] > e_)] for e_ in (.9, .5, .15, -1)) if len(q)); m.brow = tone(.138, .150, .03); m.tone = mix(tone(.008, .020, .03), m.brow, .5); base = mix(m.tone, m.brow, smooth(.05, .13, v[:, 1])[:, None]); front = smooth(.05, .40, skin_.n[:, 2]) * smooth(-.01, .02, v[:, 2]); t_ = (smooth(-.022, .004, v[:, 1]) * smooth(-.03, .03, v[:, 2]))[:, None]; skin_.col = mix(base * (.96 + .08 * fbm(v, 30)[:, None]), c, t_ * a[:, None] ** 2); skin_.uv = np.where((front > 0)[:, None], u + 40, u * 0 + 1); m.front = front
    if getattr(h, 'old', 0):      # nếp trán phía trên tấm da
        y_, x_ = v[:, 1], v[:, 0]; wr = sum(np.exp(-((y_ - c_ - .0035 * np.cos(x_ * 60 + c_ * 90) * .6) / .0011) ** 2) * smooth(.052, .030, np.abs(x_ - o_)) for c_, o_ in ((.1545, .0), (.1615, .004), (.1690, -.005), (.1765, .003))) * smooth(.03, .06, v[:, 2]); skin_.v = skin_.v - skin_.n * (wr * .0011 * k)[:, None]; v = (skin_.v - hd) / k; skin_.col = skin_.col * (1 - .16 * wr)[:, None]; n_ = normals(v, skin_.f); skin_.n = n_ * np.sign((n_ * skin_.n).sum())
    import xuong; v, W, lips_ = mouth(m, sk, skin_, v, W, hd, k); W = (xuong.mat159(sk, m, W, k) if sk.full else xuong.mat(sk, m.all, v, W, hd, k)); skin_.flesh = True
    skin_.w = W; h.M.parts.append(skin_); inside(h, m, skin_, lips_, hd, k)
    for q in new[1:]:
        if q.stuff[0] == EYE or getattr(q, 'mouth', None): continue
        q.col = q.col * 0 + hexc('4a3024')
        q.w = np.pad(q.w, ((0, 0), (0, len(sk.names) - q.w.shape[1]))); q.v = hd + m.pull((q.v - hd) / k) * k; w = m.eye[None] * A(1, 1, 1); x = (q.v - hd) / k; g = np.sign(x[:, :1]); d = x - m.eye * np.c_[g, g * 0 + 1, g * 0 + 1]; r = np.linalg.norm(d, axis=1, keepdims=True); q.v = hd + (m.eye * np.c_[g, g * 0 + 1, g * 0 + 1] + d / r * np.maximum(r, ER_ + .0012)) * k; h.M.parts.append(q)
    for S, g in (('L', 1), ('R', -1)):
        y = H.eyeball(m.eye, dict(eye=ER_ / H.ER), o.get('iris', '6b5a2e'))
        if g < 0: y.v[:, 0] -= 2 * m.eye[0]
        h.M.add(y.map(None, hd, k), 'eye' + S)
    sk.meta['face_map'] = name + '_da.png'; return m
