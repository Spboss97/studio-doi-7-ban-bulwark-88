"""Tóc và râu của năm người mới. TOC[TÊN](h, mm) làm ngay sau khi có đầu; SAU[TÊN](h, mm) làm sau khi đã mặc đồ (bím nằm trên áo)."""
from npc import *
import lang_chai as lc, mau
from scipy.spatial import cKDTree
H = mau.H; C_ = lc.C_; O = A(0, .115, -.012)
MAU = {'chu_thanh': ('77726f', 'd5d0c8', 'ebe7df'), 'chu_trang_suc': ('120d0c', '3a2a24', '5a463c'), 'linh_gac': ('2a1a10', '5e3f24', '7a5632'), 'tre_trai': ('7a5228', 'c4924e', 'e0b870'), 'tre_gai': ('24140d', '5a3520', '7a4c2e')}


def keo(h, mm, fn):
    """Làm tóc trên đầu đất sét rồi kéo theo mặt đã nặn."""
    n0 = len(h.M.parts); fn(); hd, k = h.J['head'], h.hk
    for q in h.M.parts[n0:]: q.v = hd + mm.pull((q.v - hd) / k) * k


def bim_quan(h, mm, pts, w, turns, seed=1, lift=.010, n=200, col=None):
    """Bím ba lọn quấn sát đầu theo đường pts (hệ đầu)."""
    d_, l_, t_ = col or MAU[h.ten]; cl = h.h['clay']; g = np.random.default_rng(seed); d = unit(curve([unit(A(*p) - O) for p in pts], n)); P = cl.hit(O + d * .26, -d, 0); nn = cl.slope(P); P = mm.pull(P + nn * (lift + w * .4)); P = ndimage.gaussian_filter1d(P, 3, axis=0, mode='nearest'); T = unit(np.gradient(P, axis=0)); f = unit(nn - T * (T * nn).sum(1, keepdims=True)); s = np.cross(T, f); t = np.linspace(0, 1, n); W = w * (.45 + .55 * smooth(0, .06, t) * smooth(1, .94, t)); out = []
    for j in range(3):
        a = t * turns * TAU + j * TAU / 3; C = P + s * (np.sin(a) * W * .86)[:, None] + f * (np.sin(2 * a) * W * .46)[:, None]; T2 = unit(np.gradient(C, axis=0)); f2 = unit(f - T2 * (f * T2).sum(1, keepdims=True)); s2 = np.cross(T2, f2); b = tube(C[::2], np.stack([W * .54, W * .70], 1)[::2], 8, ref=f[::2], stuff=HAIR); b.col = C_(d_) * np.ones((len(b.v), 1)) * .9; out.append(b)
        for i in range(13):
            ph = i / 13 * TAU + g.normal() * .15; Q = C + f2 * (np.cos(ph) * W * .54 * 1.05)[:, None] + s2 * (np.sin(ph) * W * .70 * 1.05)[:, None]; m = unit(f2 * np.cos(ph) / .54 + s2 * np.sin(ph) / .70)
            if (m * f).sum(1).mean() > -.3: out.append(lc.ribbon(Q[::3], W[::3] * .20 * g.uniform(.8, 1.2), m[::3], mix(C_(d_), C_(l_), .2 + .7 * g.random()) * np.tile([.86, 1.05, .86], len(Q[::3]))[:, None], int(g.integers(1e6))))
    h.onhead(join(out)); return P


def dinh(h, mm, n=520, seed=17, gay=True, col=None, w0=.0050):
    """Tóc từ đường ngôi chải qua đỉnh và sau đầu xuống gáy, lấp chỗ tress() để trống cho khăn."""
    d_, l_, t_ = col or MAU[h.ten]; cl = h.h['clay']; g = np.random.default_rng(seed); out = []
    for i in range(n):
        s = g.choice([-1, 1]); u = g.random(); z0 = .034 - .125 * u; y0 = np.interp(z0, [-.095, -.06, -.02, .034], [.170, .214, .230, .222]); c = mix(C_(d_), C_(l_), .1 + .9 * g.random() ** 1.3); j = g.normal(size=(4, 3)) * .0024; side = .35 + .65 * g.random() ** .7
        p = [A(s * .0022, y0, z0), A(s * .044 * side, y0 - .020 * side, z0 - .022) + j[0], A(s * .072 * side, .160 - .02 * u, z0 * .5 - .062) + j[1], A(s * .066 * side, .110, -.082 - .024 * (1 - side)) + j[2], A(s * (.044 * side + .014 * (not gay)), .066, -.088) + j[3]]
        m = 20; d = unit(curve([unit(q - O) for q in p], m)); t = np.linspace(0, 1, m); P = cl.hit(O + d * .26, -d, 0); nn = cl.slope(P); P = P + nn * (.0040 + .0040 * g.random() + .0035 * np.sin(PI * t))[:, None]; out.append(lc.ribbon(P, w0 * g.uniform(.5, 1.25) * (.30 + .80 * np.sin(PI * np.clip(.06 + .80 * t, 0, 1))), nn, c * g.uniform(.82, 1.12) * np.tile([.86, 1.04, .86], m)[:, None], int(g.integers(1e6))))
    q = join(out); q.v = mm.pull(q.v); h.onhead(q)


def bui(h, mm, at, r, seed=3, col=None):
    """Búi tóc xoắn sau gáy."""
    d_, l_, t_ = col or MAU[h.ten]; g = np.random.default_rng(seed); B = A(*at); R = A(*r); c = Clay(B - .08, B + .08, .003); c.ball(B, R * .94, 0); q = c.part(1200, stuff=HAIR, col=mix(C_(d_), C_(l_), .35)); out = [q]; ax = unit(A(0, .25, -1)); F = frame(ax)
    for i in range(300):
        a0 = g.uniform(0, TAU); u = np.linspace(0, 1, 22); e0 = g.uniform(.15, 2.3); a = a0 + u * g.uniform(1.2, 2.2); e = np.clip(e0 + .35 * np.sin(u * PI) * g.normal(), .05, 2.6); loc = np.stack([np.sin(e) * np.cos(a), np.sin(e) * np.sin(a), np.cos(e) + 0 * a], 1) if np.ndim(e) else None; D = loc @ F.T; P = B + D * R * (1.0 + .05 * g.random()); nn = unit(D / R); out.append(lc.ribbon(P, .0032 * g.uniform(.6, 1.3) * np.sin(PI * np.clip(u * .9 + .05, 0, 1)) ** .5, nn, mix(C_(d_), C_(l_), g.random() ** 1.1) * np.tile([.86, 1.04, .86], 22)[:, None], int(g.integers(1e6))))
    q = join(out); q.v = mm.pull(q.v); h.onhead(q)


def rau(h, mm, vung, n, L, wide, down=.9, seed=5, col=None, wild=.2):
    """Râu mọc từ da mặt: vung(x, y, z) cho độ dày 0..1; theo hàm khi nói."""
    d_, l_, t_ = col or MAU[h.ten]; g = np.random.default_rng(seed); p = h.face_skin; hd, k = h.J['head'], h.hk; v = (p.v - hd) / k; f = p.f; ce = v[f].mean(1); w = vung(np.abs(ce[:, 0]), ce[:, 1], ce[:, 2]); ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); w = w * ar; i = g.choice(len(f), n, p=w / w.sum()); b = g.dirichlet((1, 1, 1), n); r = (v[f[i]] * b[..., None]).sum(1); nn = unit((p.n[f[i]] * b[..., None]).sum(1)); s = np.sign(r[:, :1]); dr = unit(nn * .55 + A(0, -down, 0) + s * A(.12, 0, 0) + g.normal(size=(n, 3)) * wild); dr = unit(dr - nn * np.minimum((dr * nn).sum(1, keepdims=True) - .12, 0))
    with fine(1., 3, 3): q = locks(r, dr, L * g.uniform(.6, 1.25, n), wide, .4, 5, 3, (0, -1, .1), .30, .16, seed, col=C_(d_) * .5 + C_(l_) * .5 * g.random((n, 1)), tipcol=C_(l_), stuff=HAIR)
    q = q.map(None, hd, k); j = cKDTree(p.v).query(q.v)[1]; m = len(q.v) // n; j = np.repeat(j[::m][:n], m) if m * n == len(q.v) else j; h.M.add(q, w=np.pad(p.w[j], ((0, 0), (0, len(h.sk.names) - p.w.shape[1]))))


def thanh(h, mm):
    d, l, t = MAU['chu_thanh']; lc.tress(h, mm, d, l, t, seed=31, doi=True, roi=False); dinh(h, mm); bui(h, mm, (0, .072, -.118), (.046, .038, .030), 4)
    a = np.linspace(-1.95, 1.95, 13); h.vong = bim_quan(h, mm, [O + A(np.sin(q) * .9, .30 + .42 * np.cos(q), .02 - .30 * (1 - np.cos(q)) + .30 * np.cos(q)) for q in a], .0125, 9.5, 6)


def kim_hoan(h, mm): d, l, t = MAU['chu_trang_suc']; lc.tress(h, mm, d, l, t, seed=37, grey=.10, doi=True, roi=True); bui(h, mm, (0, .078, -.120), (.052, .044, .036), 8)


def linh(h, mm):
    d, l, t = MAU['linh_gac']; line = lambda p: lc.hairline(p) - .004; keo(h, mm, lambda: (h.onhead(H.cap(h.h, line, .003, 3000, C_(d))), H.hairdo(h, line, d, l, ((700, .034, .0026, .06, .26), (700, .040, .0022, .16, .30)), 5, wild=.12)))
    nz = lambda x, y, z: smooth(-.012, .010, z)
    rau(h, mm, lambda x, y, z: nz(x, y, z) * smooth(.030 + .75 * np.maximum(x - .030, 0), .018 + .75 * np.maximum(x - .030, 0), y) * smooth(-.040, -.022, y) + .9 * (np.exp(-((y - .0465) / .0045) ** 4) * (x < .028) * (z > .07)) + .8 * np.exp(-((x - .031) / .006) ** 2 - ((y - .034) / .014) ** 2) * (z > .05), 3600, .0085, .0011, seed=9, wild=.30)
    rau(h, mm, lambda x, y, z: smooth(.012, .002, y) * smooth(-.030, -.014, y) * smooth(.030, .018, x) * (z > .05), 800, .014, .0012, seed=12, wild=.26)


def be_trai(h, mm):
    d, l, t = MAU['tre_trai']; line = lambda p: lc.hairline(p) - .002; keo(h, mm, lambda: (h.onhead(H.cap(h.h, line, .003, 3000, C_(d) * .9)), H.hairdo(h, line, d, l, ((760, .050, .0036, .02, .14), (760, .054, .0030, .06, .18), (520, .050, .0024, .12, .22)), 11, wild=.11, sweep=.45, segs=6, sides=3)))


def be_gai(h, mm): d, l, t = MAU['tre_gai']; lc.tress(h, mm, d, l, t, seed=43, doi=True, roi=False); dinh(h, mm, 420, gay=False)


def hai_bim(h, mm):
    al = lc.whole(h); d, l, t = MAU['tre_gai']
    for g, n in ((1, 'bimL'), (-1, 'bimR')): lc.plait(h, d, l, t, name=n, long=.95, side=g, seed=5 + g, over=al, dat=getattr(h, 'ao_dat', None))


TOC = dict(chu_thanh=thanh, chu_trang_suc=kim_hoan, linh_gac=linh, tre_trai=be_trai, tre_gai=be_gai); SAU = dict(tre_gai=hai_bim)
