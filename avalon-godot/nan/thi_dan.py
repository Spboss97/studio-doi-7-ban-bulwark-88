"""Năm người mới của thị trấn và tòa thành, bước hai: may đồ lên thân chữ T đã soát (than_t.py), dán tấm vẽ riêng (ve_vai.py), gắn động tác đứng, nói, đi, làm việc.
python3 mat_moi.py; python3 ve_vai.py; python3 thi_dan.py TÊN      RAYS=8 khi thử      DUNG_LAI=1: dùng lại lớp da đã nặn lần trước"""
import pickle, re
from than_t import *
from arms import blade
from beasts import orb
import ve_vai, toc_moi
from chu_tiem import ket, buong, tay_noi
VE, LUA, MAIL = 16, 17, 14; VONG = ve_vai.VONG; GOLDc, STEELc = hexc('d2a64c'), hexc('aab2ba'); X01 = lambda t: np.clip(t, 0, 1)


# ---- dán tấm vẽ
def tach(p, lop, u):
    """Mỗi mặt thuộc một ô; điểm nằm trên đường may được tách đôi. lop: nhãn từng điểm; u: vòng 0..1 của từng điểm."""
    f = p.f; L = np.sort(lop[f], 1)[:, 1]; uf = u[f]; lap = (uf.max(1) - uf.min(1)) > .5; up_ = (lap[:, None] & (uf < .5)).astype(int); key = f * 64 + L[:, None] * 2 + up_; q, inv = np.unique(key.ravel(), return_inverse=True); i = q // 64; n0 = len(p.v)
    for nm, x in list(vars(p).items()):
        if isinstance(x, np.ndarray) and x.ndim and len(x) == n0 and nm != 'f': setattr(p, nm, x[i])
    p.f = inv.reshape(-1, 3); return (q % 64) // 2, u[i] + q % 2


def dan(p, o, u, v, mau=None):
    """u quanh người 0..1 (0,5 ở giữa trước), v từ trên xuống 0..1, vào ô o."""
    x, y, w, h = ve_vai.O_[o]; e = 1.5; p.uv = np.stack([(x + e + np.clip(u / VONG, 0, 1) * (w - 2 * e)) / ve_vai.N, (y + e + X01(v) * (h - 2 * e)) / ve_vai.N], 1); p.stuff[:] = VE; p.slot[:] = 0; p.col = np.ones((len(p.v), 3)) if mau is None else mau


def dan_ao(h, p, y1, y0, cuff):
    """Thân áo và hai tay áo."""
    J, k, up = h.J, h.k, h.up; S, E, H_ = J['arm'], J['fore'], J['hand']; v = p.v; x = np.abs(v[:, 0]); m = np.stack([x, v[:, 1], v[:, 2]], 1); tay = x > S[0] - .010 * k + .55 * np.maximum(up(1.36) - v[:, 1], 0); L1 = np.linalg.norm(E - S); L2 = np.linalg.norm(H_ - E); d1, d2 = unit(E - S), unit(H_ - E); t1 = (m - S) @ d1; t2 = (m - E) @ d2; b2 = t2 > 0; t = np.where(b2, L1 + t2, np.minimum(t1, L1)); o = np.where(b2[:, None], E + d2 * t2[:, None], S + d1 * np.minimum(t1, L1)[:, None]); r = m - o; bd = A(.766, .643, 0); ua = np.arctan2(r[:, 2], r @ bd) / TAU + .5; ub = np.arctan2(v[:, 0], v[:, 2] + .012 * k) / TAU + .5
    lop, u = tach(p, tay.astype(int), np.where(tay, ua, ub)); v = p.v; x = np.abs(v[:, 0]); m = np.stack([x, v[:, 1], v[:, 2]], 1)
    t1 = (m - S) @ d1; t2 = (m - E) @ d2; t = np.where(t2 > 0, L1 + t2, np.minimum(t1, L1)); w = 1 - (lop == 1); T = lop == 1; rr = np.where(t2[:, None] > 0, m - E - d2 * t2[:, None], m - S - d1 * np.minimum(t1, L1)[:, None]); ua = np.arctan2(rr[:, 2], rr @ bd) / TAU + .5; ub = np.arctan2(v[:, 0], v[:, 2] + .012 * k) / TAU + .5; uu = np.where(T, ua, ub); add = np.round(u - uu); uu = uu + np.where(np.abs(add) < 2, add, 0); uu = np.where(uu < -.02, uu + 1, uu); vv = np.where(T, (t + .05 * k) / (L1 + L2 * cuff + .05 * k), (y1 - v[:, 1]) / (y1 - y0)); a, b = ve_vai.O_['than'], ve_vai.O_['tay']; dan(p, 'than', uu, vv); q = p.uv.copy(); dan(p, 'tay', uu, vv); p.uv = np.where(T[:, None], p.uv, q)


def dan_quan(h, p, y1, y0):
    """Hai ống quần: nửa trái và nửa phải của ô váy."""
    J = h.J; v = p.v; lop = (v[:, 0] < 0).astype(int)

    def goc(v, L): c = np.stack([np.interp(v[:, 1], [J['foot'][1], J['shin'][1], J['thigh'][1]], [J[b][i] for b in ('foot', 'shin', 'thigh')]) for i in (0, 2)], 1); g = np.where(L == 1, -1., 1.); return np.arctan2((v[:, 0] * g - c[:, 0]), v[:, 2] - c[:, 1]) / TAU + .5
    u0 = goc(v, lop); L, u = tach(p, lop, u0); uu = goc(p.v, L); uu = uu + np.round(u - uu); dan(p, 'vay', (uu * .5 + .5 * (L == 1)) * .98, (y1 - p.v[:, 1]) / (y1 - y0))


DAY = dict(chu_thanh=.97, chu_trang_suc=.95, linh_gac=.90, tre_trai=.90, tre_gai=.96)      # đáy ô thân trên tấm vẽ


def ao(h, grow, cuff, loose, low, neck, amp=1., tris=15000):
    """Áo may theo thân: khối thân làm trơn, bắc cầu qua ngực, có nếp khuỷu và eo."""
    up = h.up; sc = h.shirt(grow, cuff, loose, low, amp=amp, tris=tris, open_neck=neck); p = last(h)[0]; h.ao_dat = sc.day_du; lien(p); dan_ao(h, p, up(1.45), up(DAY[h.ten]), cuff); p.lop = 'ao'; p.col *= (.90 + .16 * fbm(p.v, 9)[:, None]); return sc, p


def vay(h, ten, y0, y1, xoe, xep=9, amp=.034, day=.012, ho=None, thick=.005, sag=0., rows=34, o='vay', y00=None, base=None, frames=60, trong='6a5a48', ghim=1):
    """Váy một vòng, thả rơi bằng Blender, dán ô váy."""
    from vai import drape
    k, up = h.k, h.up; c = base if base is not None else h.trunk; a = np.linspace(PI, PI + TAU, 121); r0, _ = h.ring(c, up(y0), 96, lift=day); an = np.arctan2(r0[:, 0], r0[:, 2]) % TAU; q = np.argsort(an); R0 = np.interp(a % TAU, np.r_[an[q] - TAU, an[q], an[q] + TAU], np.tile(np.hypot(r0[q, 0], r0[q, 2]), 3)); T, Q = np.meshgrid(np.linspace(0, 1, rows), a, indexing='ij'); ph = np.random.default_rng(h.seed).random(4) * TAU; f = np.sin(Q * xep + ph[0] + .7 * np.sin(Q * 2 + ph[1])) + .30 * np.sin(Q * (xep * 2 + 1) + ph[2]); R = R0[None] + xoe * k * T ** .80 + amp * k * f * smooth(0, .5, T) * (.35 + .65 * T); Y_ = up(y0) + (up(y1) - up(y0)) * T[:, 0]
    for i in range(rows):      # chỗ hông to hơn eo: vải phải nằm ngoài người ngay từ đầu, không thì bị đẩy nhăn
        if Y_[i] > up(.80): q_, _ = h.ring(c, Y_[i], 96, lift=day * .8); b_ = np.arctan2(q_[:, 0], q_[:, 2]) % TAU; j = np.argsort(b_); R[i] = np.maximum(R[i], np.interp(a % TAU, np.r_[b_[j] - TAU, b_[j], b_[j] + TAU], np.tile(np.hypot(q_[j, 0], q_[j, 2]), 3)) / .97)
    R = np.r_[R[:1], ndimage.gaussian_filter1d(R, 1.2, axis=0)[1:]]; hem = 0 if ho is None else ho(Q % TAU) * k; G = np.stack([np.sin(Q) * R, up(y0) + (up(y1) - up(y0)) * T + hem * T, np.cos(Q) * R * .95], -1); pin = np.zeros((rows, 121)); pin[0] = 1; pin[1:1 + ghim] = .6
    pt = np.linspace(0, 1, 14); s = circ(48); pr = np.interp(pt, [0, .25, 1], [.128, .190, .215]) * k * (1.05 if h.fem else .92); py = up(.97) + (.10 * k - up(.97)) * pt; pv = np.stack([np.sin(s)[None] * pr[:, None], np.repeat(py[:, None], 48, 1), np.cos(s)[None] * pr[:, None] * .88], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(13), np.arange(48), indexing='ij'); n0 = (i * 48 + j).ravel(); n1 = (i * 48 + (j + 1) % 48).ravel(); pf = np.concatenate([np.stack([n0, n0 + 48, n1], 1), np.stack([n1, n0 + 48, n1 + 48], 1)]); tp = h.trunk.part(2500)
    S, = drape(ten, [dict(g=G, pin=pin, closed=True, frames=frames, bend=.5)], (np.concatenate([tp.v, pv]), np.concatenate([tp.f, pf + len(tp.v)]))); y_ = up(y1) + (0 if ho is None else ho(a % TAU) * k); e = (up(y0) - y_) / (up(y0) - S[-1, :, 1]); S[..., 1] = up(y0) - (up(y0) - S[..., 1]) * e
    b_ = np.stack([ndimage.gaussian_filter(S[:, :-1, i], (1.4, 3.2), mode=('nearest', 'wrap')) for i in range(3)], -1); b_ = np.concatenate([b_, b_[:, :1]], 1); w_ = smooth(.50, .22, np.linspace(0, 1, rows))[:, None, None]; w_[0] = 0; S = S * (1 - w_) + b_ * w_      # quanh hông phẳng lại, nếp chỉ bắt đầu từ đùi
    out = S - S.mean(1, keepdims=True) * [1, 0, 1]; out[..., 1] = 0; p = sheet(S, thick, unit(out), (1., 1.), stuff=CLOTH); n = S.shape[0] * S.shape[1]; g = S.reshape(-1, 3); j = np.r_[np.arange(n), np.arange(n), cKDTree(g).query(p.v[2 * n:])[1]]; u, v = (j % 121) / 120., (j // 121) / (rows - 1.); m = np.ones((len(p.v), 3)) * (.86 + .22 * fbm(p.v, 7)[:, None]); m[n:2 * n] *= .45; dan(p, o, u, v, m); p.lop = 'vay'; h.hang(p, None, 1., up(y0)); X = p.v; m_ = .5 * smooth(up(.93), up(.74), X[:, 1]); s_ = smooth(-.07, .07, X[:, 0] / k); p.w = p.w * (1 - m_)[:, None]      # một nửa đi theo đùi, để gối không đâm qua vải
    for S_, w_ in (('L', s_), ('R', 1 - s_)): p.w[:, h.sk.i('thigh' + S_)] += m_ * w_
    return S, p


# ---- da dưới áo
def ep(h, sc, y, wide, ho=.012):
    """Đai vừa buộc: ép nửa trên vào sát áo, không để hở như miệng thau."""
    p = last(h)[0]; c = sc.core; k = h.k; w = smooth(-.35 * wide, wide * .9, p.v[:, 1] - y)
    for _ in range(3): d = c.at(p.v) - ho * k; p.v = p.v - (c.slope(p.v) * [1, 0, 1]) * (np.clip(d, 0, .035) * w * .6)[:, None]


def thon(h, p, y, r=.24):
    """Quần nằm dưới gấu áo: càng lên cao càng ôm đùi, để không lòi qua vải ngoài."""
    w = smooth(y - .05 * h.k, y + .03 * h.k, p.v[:, 1]); g = np.sign(p.v[:, 0]); a, b = h.J['thigh'], h.J['shin']; q = np.clip((a[1] - p.v[:, 1]) / (a[1] - b[1]), 0, 1)[:, None]; c = a + (b - a) * q; c = np.stack([g * np.abs(c[:, 0]), p.v[:, 1], c[:, 2]], 1); p.v = p.v + (c - p.v) * (w * r)[:, None]


def tren_vay(h, G, P, N, ho=.003):
    """Đai vừa buộc phải nằm ngoài váy ở mọi hướng: chỗ nào vải phồng hơn thì đẩy đai ra."""
    p = last(h)[0]; c = G.reshape(-1, 3).mean(0); g = G.reshape(-1, 3); tren = p.v[:, 1].min() + .45 * np.ptp(p.v[:, 1]); g = g[(g[:, 1] > p.v[:, 1].min() - .012) & (g[:, 1] < tren + .01)]; duoi = p.v[:, 1] < tren; vt = p.v - c; a, rr = np.arctan2(vt[:, 0], vt[:, 2]), np.hypot(vt[:, 0], vt[:, 2]); gv = g - c; ga, gr = np.arctan2(gv[:, 0], gv[:, 2]), np.hypot(gv[:, 0], gv[:, 2])
    b = np.linspace(-PI, PI, 73); th = np.zeros(72)
    for i in range(72): m = lambda q, e=0.: np.abs((q - (b[i] + b[i + 1]) / 2 + PI) % TAU - PI) < PI / 72 + e; x, y = gr[m(ga, .03)], rr[m(a, .03) & duoi]; th[i] = max(x.max() + .005 + ho * h.k - y.min(), 0) if len(x) and len(y) else 0
    th = ndimage.gaussian_filter1d(ndimage.maximum_filter1d(th, 5, mode='wrap'), 1.5, mode='wrap'); w = smooth(p.v[:, 1].max(), p.v[:, 1].min() + .3 * np.ptp(p.v[:, 1]), p.v[:, 1]); q = np.interp(a, (b[1:] + b[:-1]) / 2, th, period=TAU) * w; p.v = p.v + unit(vt * [1, 0, 1]) * q[:, None]; print('đai đẩy ra tới %.0f mm' % (1000 * q.max())); N = unit(N * [1, 0, 1]); R = []      # trả tim đai mới cho khóa và đồng xu
    for o, n_ in zip(P, N): d = p.v - o; s = d @ n_; j = (np.linalg.norm(d - s[:, None] * n_, axis=1) < .022) & (s > -.05); R.append(o + n_ * (s[j].max() - .006 if j.any() else 0))
    return np.array(R)


def vung(m, p, t, ra=.07, sides='LR'):
    """Vung tay khi đi, bàn tay ra ngoài váy áo."""
    for S, g, o in (('L', 1, 1.), ('R', -1, -1.)):
        if S in sides: a = -np.cos(TAU * t) * o; m.hand(p, S, p.glob('arm' + S)[1] / m.k + A(g * (.10 + ra), -.445 + .02 * abs(a), .06 + .17 * a), (g * 1.6, -.1, -.8), curl=.35)


def da_ho(h, giu):
    """Lớp da liền của thân chữ T, chỉ giữ chỗ lộ ra ngoài áo (và một dải nhỏ dưới mép áo)."""
    f = os.path.join(HERE, 'ra', 'da_%s.pkl' % h.ten); k, up = h.k, h.up; cn.torso = khoi; cn.vest_, cn.shorts_ = lot(h.ten); j = [i for i, q in enumerate(h.M.parts) if hasattr(q, 'tie')][-1]; h.M.parts.append(h.M.parts.pop(j)); n0 = len(h.M.parts) - 1
    if os.environ.get('DUNG_LAI') and os.path.exists(f): h.M.parts[n0:] = []; p = pickle.load(open(f, 'rb'))
    else: cn.body(h, h.mau_da); p = [q for q in h.M.parts[n0:] if getattr(q, 'lop', '') == 'da'][0]; h.M.parts[n0:] = []; pickle.dump(p, open(f, 'wb'))
    p.w = p.w if p.w.shape[1] == len(h.sk.names) else np.pad(p.w, ((0, 0), (0, max(len(h.sk.names) - p.w.shape[1], 0)))); X = p.v / k - A(0, up(0) / k, 0); g = giu(np.abs(X[:, 0]), X[:, 1], X[:, 2], p.v); p.f = p.f[g[p.f].any(1)]; i, inv = np.unique(p.f, return_inverse=True); n = len(p.v)
    for nm, x in list(vars(p).items()):
        if isinstance(x, np.ndarray) and x.ndim and len(x) == n and nm != 'f': setattr(p, nm, x[i])
    p.f = inv.reshape(-1, 3); h.M.parts.append(p); return p


lc.THUA = 2; HERE = os.path.dirname(os.path.abspath(__file__)); khuyu = lambda h, v, t: (np.abs(v[:, 0]) > .8 * h.J['fore'][0]) & (((np.c_[np.abs(v[:, 0]), v[:, 1:]] - h.J['fore']) @ h.d2) > t * np.linalg.norm(h.J['hand'] - h.J['fore']))


def lien(p):
    """Chỉ giữ mảnh lớn, bỏ vụn rời."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = len(p.v); f = p.f; _, l = connected_components(coo_matrix((np.ones(3 * len(f)), (np.r_[f[:, 0], f[:, 1], f[:, 2]], np.r_[f[:, 1], f[:, 2], f[:, 0]])), (n, n)), directed=False); c = np.bincount(l[f[:, 0]], minlength=l.max() + 1); p.f = f[c[l[f[:, 0]]] > .05 * len(f)]


def cat(p, y):
    """Bỏ phần khuất phía trên y."""
    p.f = p.f[(p.v[:, 1] < y)[p.f].any(1)]


def bat_dau(name):
    h, mm = tao(name); lc.nape(h, h.tone); h.trunk = khoi(h, tay=False); h.trunk.d = np.float32(ndimage.gaussian_filter(h.trunk.d, 2.2)); q = P_[name]
    if q['R']: h.rows = lambda grow=0., k=h.k, up=h.up: [(up(y), x * k + grow, d * k + grow, m * k) for y, x, d, m in q['R']]
    h.mm = mm; return h, mm


def xong(h, arms, work, secs, **kw):
    for p in h.M.parts:      # mặt: ô góc trên bên trái của tấm vẽ chung
        j = (p.stuff == SKIN) & (p.uv[:, 0] > 39.5); p.uv[j] = 40 + np.clip(p.uv[j] - 40, .003, .997) * .5
    h.softly = lambda p, ao, was=h.softly if hasattr(h, 'softly') else (lambda p, ao: ao): diu_bong(h, p, was(p, ao)); h.sk.meta.update(tall=P_[h.ten]['tall'], face_map=h.ten + '_ve.png', face_bump=h.ten + '_go.png'); r_ = ket(h, h.ten, arms, work, secs, **kw); so_manh(h); return r_


def so_manh(h):
    """Ghi điểm nào thuộc món nào, để soat_dinh.py đo chỗ các món đâm vào nhau."""
    ten, sk = [], h.sk; nm = np.array(sk.names); tay = np.array([bool(re.match(r'(hand|item|f_|fing|thumb|palm)', b)) for b in nm])
    for q in h.M.parts:
        b = nm[int(q.w.sum(0).argmax())]; it = np.array([b_.startswith(('item', 'daivai')) for b_ in nm]); s = int(np.bincount(q.stuff.astype(int)).argmax()); lop = getattr(q, 'lop', '')
        if lop not in ('ao', 'vay', 'da'): lop = 'cam' if q.w[:, it].sum() > .5 * q.w.sum() else 'choang' if b.startswith('cape') else 'tay' if q.w[:, tay].sum() > .5 * q.w.sum() and s in (SKIN, LEATHER) else 'toc' if s == HAIR and re.match('(head|bim|toc|neck|gay|chest)', b) and q.v[:, 1].max() > h.J['head'][1] - .02 else 'quan' if re.match('(thigh|shin|goi)', b) and s == VE else 'mat' if q is getattr(h, 'face_skin', None) else 'khac_' + b
        ten.append(lop)
    np.savez_compressed(os.path.join(HERE, 'ra', h.ten + '_manh.npz'), ten=np.array(ten), dai=np.array([len(q.v) for q in h.M.parts]))


# ---- phụ liệu
def co_dung(h, c, y0, y1, l0, l1, col, ho=.5, stuff=LUA, thick=.004, trim=None):
    """Cổ áo đứng, hở phía trước một góc ho (rad)."""
    k, up = h.k, h.up; n = 61; a = np.linspace(ho, TAU - ho, n); e = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); G = []
    for t in np.linspace(0, 1, 8): y = up(y0 + (y1 - y0) * t) + .010 * k * t * -np.cos(a); o = np.stack([0 * a, y, 0 * a - .022 * k], 1); s_ = np.linspace(.03, .16, 60) * k; D = h.napeclay.at((o[:, None] + e[:, None] * s_[None, :, None]).reshape(-1, 3)).reshape(n, 60); r0 = np.where((D > 0).any(1), s_[np.argmax(D > 0, 1)], .16 * k); r0 = np.minimum(r0, 1 / np.sqrt((np.sin(a) / .092) ** 2 + (np.cos(a) / .086) ** 2) * k); r0 = ndimage.gaussian_filter1d(r0, 2.5, mode='nearest'); G.append(o + e * (r0 + (l0 + (l1 - l0) * t) * k)[:, None])
    G = ndimage.gaussian_filter1d(np.array(G), 1.2, axis=1, mode='nearest'); p = sheet(G, thick, np.tile(e, (8, 1, 1)), (.06, .4), stuff=stuff, col=hexc(col)); h.M.add(p, ['chest', 'neck'], eps=.03)
    if trim: h.M.add(tube(np.r_[G[:, 0][::1], G[-1], G[::-1, -1]], .0028 * k, 6, stuff=METAL, col=hexc(trim)), ['chest', 'neck'], eps=.03)
    return G


def vong_xich(h, c, pts, r, n, col, bind='chest', lift=.006, matxich=True):
    """Dây chuyền nằm trên áo."""
    P = c.onto(curve(pts, n), lift); P = ndimage.gaussian_filter1d(P, 1, axis=0, mode='nearest'); N = c.slope(P); T = unit(np.gradient(P, axis=0)); q = []
    for i in range(n): s = np.cross(T[i], N[i]); b = N[i] if i % 2 else s; a = circ(12); q.append(tube(P[i] + (T[i] * np.cos(a)[:, None] * r * 1.35 + (s if i % 2 else unit(s + N[i] * .6)) * np.sin(a)[:, None] * r), r * .26, 5, closed=True, stuff=METAL, col=col)) if matxich else q.append(orb(P[i], r, 8, stuff=STONE if i % 3 else METAL, col=col if i % 3 else GOLDc))
    h.M.add(join(q), bind, soft=0); return P, N


def mang(a, b, r0, r1, ref, goc=PI, n=26, m=8, thick=.004, phong=0., **kw):
    """Mảnh giáp ôm quanh trục a-b, mặt ngoài về phía ref."""
    d = unit(b - a); e = unit(ref - d * (ref @ d)); s = np.cross(d, e); u = np.linspace(-goc, goc, n); t = np.linspace(0, 1, m); G = np.array([[a + (b - a) * q + (e * np.cos(w) + s * np.sin(w)) * (r0 + (r1 - r0) * q + phong * np.sin(PI * q)) for w in u] for q in t]); o = np.array([[(e * np.cos(w) + s * np.sin(w)) for w in u] for q in t]); return sheet(G, thick, o, (.1, .1), **kw), G


def nhan(h, S='LR', cho=('thumbL', 'f_index_01_L', 'fingL', 'f_ring_01_L', 'f_pinky_01_L'), da=('b3202c', '1f7a5a', '2a5fae', 'c9851f', '7a3aa0')):
    """Nhẫn mặt đá trên từng ngón."""
    nx = {'thumbL': 'thumb_02_L', 'f_index_01_L': 'f_index_02_L', 'fingL': 'fing2L', 'f_ring_01_L': 'f_ring_02_L', 'f_pinky_01_L': 'f_pinky_02_L'}; sk, k = h.sk, h.k; bn = A(.766, .643, 0)
    for S_, g in (('L', 1), ('R', -1)):
        for i, (b, c) in enumerate(zip(cho, da if g > 0 else da[::-1])):
            b_, n_ = b[:-1] + S_, nx[b][:-1] + S_; a, e = sk.pos[sk.i(b_)], sk.pos[sk.i(n_)]; d = unit(e - a); o = a + (e - a) * .52; u = unit(bn * A(g, 1, 1) - d * (d @ (bn * A(g, 1, 1)))); s = np.cross(d, u); w = circ(18); R = (.0100 if 'pinky' not in b else .0088) * k * (.96 + .1 * (h.limb - 1)); q = [tube(o + (u * np.cos(w)[:, None] + s * np.sin(w)[:, None]) * R, np.tile([.0010, .0021], (18, 1)), 6, ref=(u * np.cos(w)[:, None] + s * np.sin(w)[:, None]), closed=True, stuff=METAL, col=GOLDc if (i + g) % 2 else STEELc), orb(o + u * (R + .0018), .0036 + .0010 * (i % 2), 9, stuff=STONE, col=hexc(c)), tube(o + u * (R + .0008) + (d * np.cos(w)[:, None] + s * np.sin(w)[:, None]) * .0042, .0009, 5, closed=True, stuff=METAL, col=GOLDc)]; h.M.add(join(q), b_, soft=0)


def tren_tai(h, g, y=.066, z=-.008): return h.J['head'] + h.mm.pull(np.array([[g * .0765, y, z]]))[0] * h.hk


# ---- 1. Người cai quản thành: áo gấm xanh, nẹp mận, áo choàng nhung viền lông, dây chức ấn, sổ và bút
def chu_thanh():
    h, mm = bat_dau('chu_thanh'); k, up, J, M = h.k, h.up, h.J, h.M; toc_moi.thanh(h, mm); da_ho(h, lambda x, y, z, v: (y > 1.40) & (x < .15)); h.hands(skin=h.mau_da, tris=6000)
    sc, _ = ao(h, .010, .97, .008, 1.012, (.070, .066, -.018), .85); VG = vay(h, 'chu_thanh', 1.045, .035, .165, 11, .022, .012); G = co_dung(h, sc, 1.435, 1.515, .006, .016, '5c1f30', .42, trim='c9a050')
    b, P, n = h.band(sc, up(1.03), .034, .006, '6e3a22', ['hips', 'spine'], lift=.026, stuff=LEATHER); ep(h, sc, up(1.03), .034); P = tren_vay(h, VG[0], P, n); f = int(np.argmin(np.abs(P[:, 0]) + 9. * (P[:, 2] < 0))); h.buckle(P[f] + n[f] * .005, n[f], .020, GOLDc, 'hips')
    # áo choàng nhung, lông quanh vai
    h.cape(up(1.448), up(.09), 3.35, .36, '5a2440', 9, .022, inner='a8946c', lift=.040, segs=5, day=.050 * k, stiff=1.3); a = np.linspace(.62, TAU - .62, 46); r = np.array([sc.core.hit(A(np.sin(q) * .3, up(1.425), np.cos(q) * .3 - .012)[None], -A(np.sin(q), 0, np.cos(q))[None], .050)[0] for q in a]) + A(0, .008, 0); r = ndimage.gaussian_filter1d(r, 1.5, axis=0, mode='nearest')
    for dy, m, L in ((0, 420, .050), (-.022, 380, .046)): h.furband(r + A(0, dy, 0) + unit((r - r.mean(0)) * [1, 0, 1]) * (-dy * .45), m, L * k, .0052, 'cfc7ba', ['chest', 'claviL', 'claviR'], seed=5 + int(-dy * 100), spreadk=.012, tipcol='f0ebe0')
    # dây chức với ấn thành
    P, N = vong_xich(h, sc.core, [A(.122 * k, up(1.42), .02), A(.105 * k, up(1.34), .13), A(.05 * k, up(1.24), .16), A(0, up(1.20), .16), A(-.05 * k, up(1.24), .16), A(-.105 * k, up(1.34), .13), A(-.122 * k, up(1.42), .02)], .0105 * k, 33, GOLDc, lift=.009); o, nn = P[16] - A(0, .030, 0) * k, unit(N[16]); F = frame(nn); w = circ(28); q = [lathe([(0, .0035), (.024, .003), (.027, .0045), (.029, .002), (.029, -.002), (0, -.002)], 30, stuff=METAL, col=GOLDc).map(rot((1, 0, 0), PI / 2)), box((0, -.003, .004), (.014, .020, .003), None, .001, stuff=METAL, col=STEELc), box((0, .009, .004), (.018, .005, .003), None, .001, stuff=METAL, col=STEELc)] + [orb((np.cos(t) * .0265, np.sin(t) * .0265, .003), .0028, 7, stuff=STONE, col=hexc('7a1c2c')) for t in circ(8)]; put(h, q, 'chest', F, o, k)
    # chùm khóa thành
    a_ = lambda w: int(np.argmax(n[:, 0] * np.sin(w) + n[:, 2] * np.cos(w))); r_, P2, n2 = b, *h.ring(sc, up(1.03), 40, lift=.032); j = int(np.argmax(n2[:, 0] * np.sin(-.75) + n2[:, 2] * np.cos(-.75))); o = P2[j] + n2[j] * .014 - A(0, .016, 0); nm = dangle(h, 'khoa', 'hips', o, (0, -.12, 0), 2.2, .5, .5); put(h, [tube(np.stack([np.sin(circ(18)) * .020, np.cos(circ(18)) * .020 - .016, 0 * circ(18)], 1), .0022, 6, closed=True, stuff=METAL, col=IRON)] + [key(.060 + .012 * i, ('b58a4a', '8a8f96', '6b7077')[i % 3], i).map(rot((0, 0, 1), (i - 1) * .22) @ rot((0, 1, 0), i * .5), ((i - 1) * .008, -.030, .003 * i)) for i in range(3)], nm, frame(n2[j] * [1, 0, 1]), o)
    # vòng bạc mảnh trên trán, dưới bím
    cl = h.h['clay']; e = np.linspace(-1.75, 1.75, 40); d = unit(np.stack([np.sin(e), .50 - .10 * np.cos(e), np.cos(e) * 1.0], 1)); O_ = A(0, .115, -.012); P = cl.hit(O_ + d * .26, -d, .0120); nn = cl.slope(P); P = mm.pull(P); h.onhead(join([tube(P, np.tile([.0014, .0042], (40, 1)), 6, ref=nn, stuff=METAL, col=GOLDc), orb(P[20] + nn[20] * .003, .0070, 12, stuff=STONE, col=hexc('2f7f86'))] + [orb(P[i] + nn[i] * .002, .0032, 8, stuff=BONE, col=hexc('f2ece0')) for i in (12, 15, 25, 28)]))
    for g, S in ((1, 'L'), (-1, 'R')): o = tren_tai(h, g); nm = dangle(h, 'tai' + S, 'head', o, (0, -.03, 0), 1.2, .4, .7); put(h, [orb((0, -.004, 0), .0036, 8, stuff=METAL, col=GOLDc), tube([[0, -.006, 0], [0, -.014, 0]], .0008, 5, stuff=METAL, col=GOLDc), orb((0, -.021, 0), .0068, 10, stuff=STONE, col=hexc('2f7f86'))], nm, None, o)
    # sổ mở trên tay trái, bút lông tay phải
    bia, giay = hexc('5a2a22'), hexc('e6d9b8'); so = []
    for g in (1, -1): X = rot((0, 0, 1), g * .16); so += [box((g * .056, -.006, 0), (.112, .005, .158), None, .002, stuff=LEATHER, col=bia).map(X), box((g * .053, .004, 0), (.102, .016, .146), None, .003, stuff=CLOTH, col=giay).map(X)] + [box((g * .053 + (0 if i % 4 else -.006), .0124, -.056 + .0125 * i), (.078 - (.02 if i % 4 == 3 else 0), .0006, .0022), None, .0002, stuff=CLOTH, col=hexc('4a3a2c')).map(X) for i in range(10)]
    so = join(so); F = np.stack([unit(np.cross(A(.766, .643, 0), h.d2)), -unit(A(.766, .643, 0) - h.d2 * (h.d2 @ A(.766, .643, 0))), h.d2], 1); F[:, 0] = np.cross(F[:, 1], F[:, 2]); put(h, so, 'handL', F, J['hand'] + h.d2 * .080 * k + F[:, 1] * .036 * k)
    bt = [tube(curve([(0, -.070, 0), (0, .02, 0), (.004, .13, .006), (.016, .215, .016)], 16), np.linspace(.0024, .0008, 16), 6, stuff=BONE, col=hexc('e8dfc8')), tube([[0, -.070, 0], [0, -.088, 0]], [.0020, .0004], 6, stuff=METAL, col=IRON)]; t_ = np.linspace(0, 1, 18); C_1 = curve([(0, .035, 0), (.004, .13, .006), (.018, .225, .017)], 18); wd = .020 * np.sin(PI * X01(t_ * .93 + .07)) ** .6; bt.append(sheet(C_1[:, None] + A(1, .25, 0) * (np.linspace(-1, 1, 7)[None] * wd[:, None])[..., None] * [1, -1, 1], .0008, (0, 0, 1), stuff=FEATHER, col=hexc('e9e4da'))); bt[-1].uv = np.stack([np.tile(np.repeat(t_ * .2, 7), 2), np.tile(np.tile(np.linspace(0, 1, 7), 18), 2)], 1)[:len(bt[-1].v)] if len(bt[-1].v) == 252 else bt[-1].uv; h.held(join(bt))

    def cam_so(m, p, t, y=1.13, z=.27, x=.13): m.hand(p, 'L', (x, y + .003 * wave(t, 1), z), (2.6, -.45, .10), along=(-.62, .10, .78), palm=(.08, 1, -.10), curl=.16)

    def arms(m, p, t, mode):
        if mode == 'walk': cam_so(m, p, t, 1.08, .27, .17); buong(m, p, t, 'R'); return
        cam_so(m, p, t, 1.10 if mode == 'idle' else 1.12)
        if mode == 'talk': w = wave(t, 1) * .5 + .5; m.grip(p, 'R', (-.24 - .03 * wave(t, 2), 1.06 + .12 * w, .30), unit(A(.15 + .2 * wave(t, 2), .85, -.30)), elbow=(-.8, -.6, -.5), curl=1.0)
        else: m.grip(p, 'R', (-.175, 1.08 + .003 * wave(t, 1), .265), unit(A(-.25, .90, -.10)), elbow=(-2.4, -.4, .05), curl=1.0)

    def work(m, t):      # viết từng dòng, chấm hết thì ngẩng lên nhìn
        w = pulse(t, .03, .12, .66, .74); u = X01((t - .12) / .54); d = (u * 3) % 1; p = m.pose(); m.trunk(p, .05 + .05 * w, -.02, 0, (.010, -.008, 0), .02, 0, .02, (.30 * w - .02, .10 * w - .16 * (1 - w), .03)); m.leg(p, 'L', .02, .04, yaw=.22); m.leg(p, 'R', .02, -.03, yaw=.28); cam_so(m, p, t, 1.12 + .03 * w, .27); H_ = p.glob('handL')[1] / k; g = mix(A(-.17, 1.13, .27), H_ + A(-.030 + .050 * d, .175 + .004 * np.sin(TAU * t * 26) * w, .085 - .035 * np.floor(u * 3) / 3), w); m.grip(p, 'R', g, unit(A(-.30, .86, -.32)), elbow=(-2.4, -.4, .05), curl=1.0); return p
    xong(h, arms, work, 7.0, o=dict(hipr=.03, shift=.014, tilt=.01), walk=dict(stride=.48, lift=.05, sway=.018, bob=.014), wspeed=1.05, smile=.10, idle=5.5)


# ---- 2. Chủ tiệm trang sức: nhỏ người, khăn lục, bím dài, mười chiếc nhẫn, kính soi và nhíp gắp đá
def chu_trang_suc():
    h, mm = bat_dau('chu_trang_suc'); k, up, J, M = h.k, h.up, h.J, h.M; d, l, t = toc_moi.MAU[h.ten]; lc.tress(h, mm, d, l, t, seed=37, grey=0., roi=False); lc.kerchief(h, mm, '2f8580', 7); da_ho(h, lambda x, y, z, v: ((y > 1.36) & (x < .15)) | khuyu(h, v, .34)); h.hands(skin=h.mau_da, tris=6000)
    sc, _ = ao(h, .012, .52, .022, 1.0, (.094, .098, .006), 1.1); VG = vay(h, 'chu_trang_suc', 1.035, .10, .20, 10, .036, .012); b, P, n = h.band(sc, up(1.02), .050, .007, '2f8580', ['hips', 'spine'], lift=.026, stuff=CLOTH); ep(h, sc, up(1.02), .050); P = tren_vay(h, VG[0], P, n)
    j = np.arange(40); q = [lathe([(0, .0016), (.0085, .0013), (.0095, 0), (.0085, -.0013), (0, -.0016)], 14, stuff=METAL, col=GOLDc * (.9 + .15 * (i % 3))).map(frame(unit(n[i] * [1, .1, 1])) @ rot((1, 0, 0), PI / 2), P[i] + n[i] * .016 - A(0, .026 + .004 * (i % 2), 0)) for i in j]; M.add(join(q), ['hips', 'spine'], soft=0)
    # tạp dề nhỏ nhiều túi của người thợ
    ap, G = h.skirt(up(1.01), up(.62), .115, 4, .010, '6a4a32', grow=.040, a0=-.62, a1=.62, cols=34, rows=16, stuff=LEATHER, thick=.006, trim='c9a050', trimw=.03)
    for x, y in ((.24, .34), (.50, .34), (.76, .34), (.36, .66), (.64, .66)): o, nn = h.on_sheet(G, [y], [x], .007); q = join([box((0, 0, 0), (.050 * k, .058 * k, .007), None, .003, stuff=LEATHER, col=hexc('6a4a30')), box((0, .022 * k, .005), (.054 * k, .018 * k, .003), None, .0015, stuff=LEATHER, col=hexc('553722')), orb((0, .014 * k, .008), .0036, 7, stuff=METAL, col=GOLDc)]).map(frame(nn[0]), o[0]); h.hang(q, None, 1., up(1.01))
    # tiền vàng dọc mép khăn, khuyên tai, chuỗi hạt
    cl = h.h['clay']; z = np.r_[np.linspace(.010, .062, 8), .069, np.linspace(.062, .010, 8)]; s = np.r_[-np.ones(8), 0, np.ones(8)]; o = np.stack([s * np.sqrt(np.maximum(1 - (z / .073) ** 2, 0)) * .11, lc.edge_(z) + .003, z], 1); O_ = A(0, .115, -.012); d_ = unit(o - O_); P = cl.hit(O_ + d_ * .26, -d_, .0215); nn = cl.slope(P); P = mm.pull(P); h.onhead(join([lathe([(0, .0011), (.0058, .0010), (.0068, 0), (.0058, -.0010), (0, -.0011)], 12, stuff=METAL, col=GOLDc).map(frame(nn[i]) @ rot((1, 0, 0), PI / 2), P[i]) for i in range(17)]))
    for g, S in ((1, 'L'), (-1, 'R')): o = tren_tai(h, g, .062); nm = dangle(h, 'tai' + S, 'head', o, (0, -.04, 0), 1.0, .35, .8); w = circ(26); put(h, [tube(np.stack([0 * w, np.cos(w) * .0175 - .0185, np.sin(w) * .0175], 1), .0015 + .0009 * (1 - np.cos(w)) / 2, 7, closed=True, stuff=METAL, col=GOLDc)] + [orb((0, -.037 - .005, (i - 1) * .007), .0030, 7, stuff=STONE, col=hexc(('b3202c', '2f8f8a', 'b3202c')[i])) for i in range(3)], nm, None, o)
    for y, r, c, m in ((1.375, .0060, 'b3402c', 31), (1.345, .0072, '2f8f8a', 35)): vong_xich(h, sc.core, [A(.085 * k, up(1.44), .01), A(.072 * k, up(y + .025), .12), A(0, up(y - .03), .15), A(-.072 * k, up(y + .025), .12), A(-.085 * k, up(1.44), .01)], r * k, m, hexc(c), lift=.007, matxich=False)
    nhan(h); toc_moi.lc.plait(h, d, l, t, side=1, long=1.45, seed=9, over=lc.whole(h), dat=h.ao_dat); pass
    for t_ in (.80, .86, .92): o = J['fore'] + (J['hand'] - J['fore']) * t_; X = frame(h.d2); a = circ(24); P = o + (X[:, 0] * np.cos(a)[:, None] + X[:, 1] * np.sin(a)[:, None] * 1.1) * (.0345 - .006 * t_) * k * 1.10; M.add(tube(P, .0021, 6, closed=True, stuff=METAL, col=GOLDc if t_ != .86 else STEELc), 'foreL', soft=0, mirror=True)
    # nhíp với viên đá; kính soi trên tay trái
    nh = [tube(curve([(g * .0014, -.050, 0), (g * .0075, .01, 0), (g * .0060, .055, 0), (g * .0012, .092, 0)], 14), np.linspace(.0022, .0010, 14), 6, stuff=METAL, col=STEELc) for g in (1, -1)] + [orb((0, .098, 0), .0085, 6, stuff=STONE, col=hexc('c02038'))]; h.held(join(nh)); w = circ(24); ki = [tube(np.stack([np.cos(w) * .017, 0 * w + .062, np.sin(w) * .017], 1), .0026, 7, closed=True, stuff=METAL, col=GOLDc), lathe([(0, .0025), (.010, .0018), (.0155, 0), (.010, -.0018), (0, -.0025)], 20, stuff=STONE, col=hexc('bcd6de')).map(None, (0, .062, 0)), tube([[0, -.05, 0], [0, .044, 0]], [.0050, .0036], 8, stuff=WOOD, col=hexc('5a3420'))]
    ki = join(ki).map(rot((0, 1, 0), PI / 2) @ np.eye(3)); ki.v[:, 1:] = ki.v[:, 1:]; h.held(ki, 'L')

    def arms(m, p, t, mode):
        b = .003 * wave(t, 1)
        if mode == 'walk': vung(m, p, t); return
        if mode == 'talk': w = wave(t, 1) * .5 + .5; m.grip(p, 'R', (-.25, 1.05 + .16 * w, .30), unit(A(.2 * wave(t, 2), .9, .30)), elbow=(-2.2, -.4, .0), curl=1.05); m.grip(p, 'L', (.265, 1.04 + .10 * (1 - w), .28), unit(A(-.2, .9, .30)), elbow=(2.2, -.4, .0), curl=1.0); return
        m.grip(p, 'R', (-.105, 1.12 + b, .29), unit(A(.30, .90, .20)), elbow=(-2.4, -.4, .05), curl=1.05); m.grip(p, 'L', (.115, 1.08 + b, .29), unit(A(-.45, .75, .30)), elbow=(2.4, -.4, .05), curl=1.0)

    def work(m, t):      # đưa kính lên mắt, xoay viên đá dưới kính, rồi gật gù
        s = pulse(t, .04, .16, .74, .86); p = m.pose(); m.trunk(p, .05 + .05 * s, .03 * s, 0, (.012, -.010, 0), .02, 0, .02, (.05 + .10 * s + .05 * pulse(t, .86, .90, .93, .97), -.05 * s, .12 * s)); m.leg(p, 'L', .02, .04, yaw=.22); m.leg(p, 'R', .02, -.03, yaw=.28); hd = p.glob('head')[1] / k; e = hd + A(.036, .100, .165) * h.hk / k; m.grip(p, 'L', mix(A(.115, 1.08, .29), e + A(.055, -.085, .03), s), unit(mix(A(-.45, .75, .30), A(-.62, .72, -.10), s)), elbow=(2.0, -.7, .0), curl=1.0); m.grip(p, 'R', mix(A(-.105, 1.12, .29), e + A(-.075, -.125, .090), s), unit(mix(A(.30, .90, .20), A(.42 + .15 * np.sin(TAU * t * 4), .86, -.12), s)), elbow=(-2.0, -.7, .0), curl=1.05); return p
    xong(h, arms, work, 6.5, o=dict(hipr=.05, shift=.018, tilt=.05), walk=dict(stride=.44, lift=.05, sway=.028, bob=.016), wspeed=.95, smile=.32)


# ---- 3. Lính gác thành: mũ sắt vành, cổ giáp lưới, áo chần, giáp vai, giáo dài
def linh_gac():
    h, mm = bat_dau('linh_gac'); k, up, J, M = h.k, h.up, h.J, h.M; toc_moi.linh(h, mm); da_ho(h, lambda x, y, z, v: (y > 1.40) & (x < .15)); h.trousers(.012, low=.24, loose=.010, tris=9000); dan_quan(h, last(h)[0], h.legs.ax[1][-1] - .02, .24 * k); cat(last(h)[0], up(.72)); thon(h, last(h)[0], up(.66)); h.boots(.40, '3a281c', straps=3, buckle=IRON, grow=.018); smear(last(h, 1)[0], '241710', .4, 12.)
    sc, _ = ao(h, .020, .96, .010, .988, (.076, .072, -.018), .55, 17000); VG = vay(h, 'linh_gac', 1.02, .66, .140, 8, .018, .026, rows=18, o='than', frames=45); q = last(h)[0]; x, y, w, hh = ve_vai.O_['than']; q.uv[:, 1] = (y + hh * (.66 + .33 * (q.uv[:, 1] * ve_vai.N - y) / hh)) / ve_vai.N      # tà áo chần nối tiếp thân áo
    # cổ giáp lưới phủ vai
    c = sc.like(); c.d = np.minimum(np.float32(ndimage.gaussian_filter(sc.day_du.d, 2.2)), sc.day_du.d) - np.float32(.019); X_, Y_, Z_ = np.meshgrid(*[e / k for e in c.ax], indexing='ij'); Y_ = Y_ - up(0) / k; n_ = h.napeclay; inn = c.d + .0120; e = np.maximum(np.maximum((1.335 - .035 * np.cos(np.arctan2(X_, Z_) * 2)) - Y_, np.hypot(X_ / 1.12, Z_ + .01) - .186), np.maximum(Y_ - 1.50, .070 - np.hypot(X_, Z_ + .014))); c.d = np.maximum(np.maximum(c.d, -inn), np.float32(e * k * .8)); p = c.part(9000, stuff=MAIL, col=hexc('a4a9ae'))
    M.add(p, ['chest', 'neck', 'claviL', 'claviR', 'spine'], eps=.03, soft=8); ao_ = [q for q in M.parts if getattr(q, 'lop', '') == 'ao'][0]; p.w = ao_.w[cKDTree(ao_.v).query(p.v)[1]]      # đi theo áo từng điểm một, nên không lún vào áo khi cử động
    co_dung(h, sc, 1.430, 1.496, .014, .016, 'a4a9ae', .02, stuff=MAIL, thick=.005)
    # giáp vai ba lá, giáp tay
    S, E, H_ = J['arm'], J['fore'], J['hand']; d = h.d; bd = A(.766, .643, 0); par = []
    for i, (t0, t1, r0, r1, g) in enumerate(((-.030, .040, .058, .083, 1.75), (.026, .072, .084, .080, 1.55), (.060, .106, .080, .075, 1.45))): q, G = mang(S + d * t0 * k, S + d * t1 * k, (r0 + .010) * k * h.limb, (r1 + .010) * k * h.limb, bd, g, 30, 9, .0042, .006 * k, stuff=METAL, col=STEELc * (1 - .06 * i)); par.append(q); par.append(tube(G[-1], .0028 * k, 6, stuff=METAL, col=hexc('b58a4a'))); par += [orb(G[-2, j], .0040, 7, stuff=METAL, col=hexc('b58a4a')) for j in (3, 26)]
    M.add(join(par), ['armL', 'claviL'], eps=.02, soft=5, mirror=True); q, G = mang(E + h.d2 * .055 * k, H_ - h.d2 * .020 * k, .078 * k * h.limb, .058 * k * h.limb, bd, PI * .999, 34, 9, .0042, .003, stuff=METAL, col=STEELc); par = [q] + [tube(G[i], .0027 * k, 6, stuff=METAL, col=hexc('b58a4a')) for i in (0, -1)]; M.add(join(par), 'foreL', mirror=True); h.hands('4a3222', glove=True, grow=.0015)
    # thắt lưng, gươm ngắn
    b, P, n = h.band(sc, up(1.005), .046, .007, '5a3a24', ['hips', 'spine'], lift=.037); ep(h, sc, up(1.005), .046); P = tren_vay(h, VG[0], P, n); f = int(np.argmin(np.abs(P[:, 0]) + 9. * (P[:, 2] < 0))); h.buckle(P[f] + n[f] * .004, n[f], .025, hexc('b58a4a'), 'hips'); j = int(np.argmax(n[:, 0] * np.sin(1.45) + n[:, 2] * np.cos(1.45))); o = P[j] + n[j] * .040 - A(0, .010, 0); nm = dangle(h, 'guom', 'hips', o, (0, -.4, 0), 3.0, .6, .4); put(h, [tube([[0, .02, 0], [0, -.30, 0], [0, -.52, 0], [0, -.56, 0]], [[.009, .026], [.008, .024], [.006, .016], [.003, .006]], 10, ref=(1, 0, 0), stuff=LEATHER, col=hexc('2f2018')), tube([[0, .03, -.050], [0, .03, .050]], [.0070, .0070], 8, stuff=METAL, col=hexc('b58a4a')), tube([[0, .035, 0], [0, .125, 0]], .0125, 9, stuff=LEATHER, col=hexc('4a2f1e')), orb((0, .137, 0), .017, 10, stuff=METAL, col=hexc('b58a4a')), box((0, -.01, 0), (.022, .030, .058), None, .003, stuff=METAL, col=hexc('b58a4a')), lathe([(0, -.575), (.007, -.57), (.010, -.54), (.009, -.53)], 10, stuff=METAL, col=hexc('b58a4a'))], nm, rot((1, 0, 0), .30), o)
    # mũ sắt vành rộng
    def vanh(a): return 1.
    prof = [(0, .292), (.012, .291), (.050, .280), (.084, .252), (.100, .214), (.104, .186), (.106, .176)]; brim = [(.106, .176), (.128, .166), (.158, .152), (.162, .149), (.158, .1485), (.128, .162), (.104, .172)]; mu = join([lathe(prof, 48, stuff=METAL, col=STEELc), lathe(brim, 48, stuff=METAL, col=STEELc * .95), tube(np.stack([np.sin(circ(48)) * .1605, 0 * circ(48) + .1505, np.cos(circ(48)) * .1605], 1), .0034, 7, closed=True, stuff=METAL, col=hexc('b58a4a')), tube(np.stack([np.sin(circ(48)) * .1062, 0 * circ(48) + .182, np.cos(circ(48)) * .1062], 1), np.tile([.0022, .0080], (48, 1)), 8, ref=np.stack([np.sin(circ(48)), 0 * circ(48), np.cos(circ(48))], 1), closed=True, shape=SQ, stuff=METAL, col=hexc('b58a4a'))] + [orb((np.sin(a) * .1085, .182, np.cos(a) * .1085), .0036, 7, stuff=METAL, col=STEELc) for a in circ(14)] + [tube(curve([(0, .178, .106), (0, .250, .088), (0, .294, 0), (0, .250, -.088), (0, .178, -.106)], 30), np.tile([.0026, .0085], (30, 1)), 8, ref=curve([(0, .1, 1), (0, .7, .7), (0, 1, 0), (0, .7, -.7), (0, .1, -1)], 30), shape=SQ, stuff=METAL, col=hexc('b58a4a'))]); mu.v = mu.v * A(.94, 1, 1.08) + A(0, 0, -.012); X = rot((1, 0, 0), -.04); mu.v = (mu.v - A(0, .18, 0)) @ X.T + A(0, .18, 0); mu.n = mu.n @ X.T; h.onhead(mu)
    # giáo dài có dải vải
    L = 1.30; gi = [tube([[0, -1.02, 0], [0, L, 0]], [.0145, .0125], 10, n=14, stuff=WOOD, col=hexc('6f4a2a')), lathe([(0, -1.06), (.010, -1.05), (.0165, -1.02), (.016, -.96)], 12, stuff=METAL, col=IRON), lathe([(.0145, L - .06), (.019, L - .05), (.017, L + .02), (.011, L + .06)], 12, stuff=METAL, col=STEELc)]; y_ = np.array([L + .04, L + .07, L + .12, L + .20, L + .28, L + .33]); w_ = np.array([.008, .026, .036, .026, .012, .0006]); gi.append(sheet(np.stack([np.stack([np.linspace(-1, 1, 7) * w, np.full(7, yy), .0065 * (1 - np.abs(np.linspace(-1, 1, 7))) * min(w / .02, 1)], 1) for yy, w in zip(y_, w_)]), .002, (0, 0, 1), stuff=METAL, col=STEELc)); q = gi[-1].copy(); q.v = q.v * [-1, 1, -1]; q.n = q.n * [-1, 1, -1]; gi.append(q); gi += [tube(np.stack([np.cos(circ(14)) * .0155, 0 * circ(14) + L - .10 - .008 * i, np.sin(circ(14)) * .0155], 1), .0042, 6, closed=True, stuff=CLOTH, col=hexc('8a2f2a')) for i in range(4)]; h.held(join(gi)); nm = dangle(h, 'daivai', 'itemR', M.sk.pos[M.sk.i('itemR')] + A(0, 0, L - .11), (0, 0, -.2), .8, .25, .8); o = M.sk.pos[M.sk.i('itemR')]
    for g in (1, -1): t = np.linspace(0, 1, 10); C = np.stack([0 * t + g * .010, g * .012 + .030 * g * t + .008 * np.sin(t * 6), -.02 - .20 * t], 1); q = sheet(C[:, None] + A(1, 0, 0) * (np.linspace(-1, 1, 5)[None] * (.006 + .014 * t)[:, None])[..., None], .002, (0, g, 0), stuff=CLOTH, col=hexc('8a2f2a' if g > 0 else 'd8cdb6')); q.v = q.v + o + A(0, 0, L - .11); M.add(q, nm, soft=0)      # hai dải vải dưới mũi giáo

    def giao(m, p, t, y=1.10): m.grip(p, 'R', (-.345, y, .20), (-.02, 1, .02), elbow=(-.7, -.6, -.6))

    def arms(m, p, t, mode):
        b = .003 * wave(t, 1)
        if mode == 'walk': m.grip(p, 'R', (-.300, 1.16 + .010 * wave(t, 2), .13), unit(A(-.10, 1, .16)), elbow=(-.7, -.6, -.7)); buong(m, p, t, 'L'); return
        giao(m, p, t)
        if mode == 'talk': tay_noi(m, p, t, 'L')
        else: m.hand(p, 'L', (.285, 1.045 + b, .110), (1, -.1, -.7), along=(-.75, -.30, .42), palm=(-.3, -.8, -.3), curl=.75)

    def work(m, t):      # đảo mắt canh hai phía, gõ cán giáo xuống nền một tiếng
        L_ = pulse(t, .04, .12, .30, .38); R_ = pulse(t, .42, .50, .66, .74); g = pulse(t, .78, .83, .84, .865); p = m.pose(); m.trunk(p, .01, .10 * (L_ - R_), 0, (.012, -.010, 0), 0, 0, .02, (-.02, .55 * (L_ - R_), 0)); m.leg(p, 'L', .04, .05, yaw=.26); m.leg(p, 'R', .03, -.03, yaw=.30); giao(m, p, t, 1.10 + .075 * g); m.hand(p, 'L', (.285, 1.045, .110), (1, -.1, -.7), along=(-.75, -.30, .42), palm=(-.3, -.8, -.3), curl=.75); return p
    xong(h, arms, work, 8.0, o=dict(hipr=.02, shift=.010, feet=((.04, .05), (.03, -.03))), walk=dict(stride=.60, lift=.08, sway=.022, bob=.020), wspeed=1.25, smile=0., marks=dict(go=.865 * 8.0))


# ---- 4. Bé trai: áo sọc vá, quần xắn, chân trần, gươm gỗ
def tre_trai():
    h, mm = bat_dau('tre_trai'); k, up, J, M = h.k, h.up, h.J, h.M; toc_moi.be_trai(h, mm); da_ho(h, lambda x, y, z, v: ((y > 1.36) & (x < .14)) | khuyu(h, v, .20) | (v[:, 1] < .50 * k)); ct.foot(h, h.mau_da); h.hands(skin=h.mau_da, tris=5000); h.trousers(.014, low=.34, loose=.022, tris=8000); dan_quan(h, last(h)[0], h.legs.ax[1][-1] - .02, .34 * k); cat(last(h)[0], up(.792)); thon(h, last(h)[0], up(.74), .14)
    sc, _ = ao(h, .014, .40, .020, .970, (.078, .078, -.004), 1.25, 14000); vay(h, 'tre_trai', .985, .775, .125, 7, .020, .026, rows=14, o='than', frames=45); q = last(h)[0]; x, y, w, hh = ve_vai.O_['than']; q.uv[:, 1] = (y + hh * (.72 + .275 * (q.uv[:, 1] * ve_vai.N - y) / hh)) / ve_vai.N
    for i in range(2): h.band(sc, up(.985 + .012 * i), .011, .010, 'a58c5a', ['hips', 'spine'], lift=.028 + .003 * i, stuff=CLOTH)
    P, n = h.ring(sc, up(.985), 40, lift=.036); f = int(np.argmax(P[:, 2] - .3 * np.abs(P[:, 0] - .02))); o = P[f] + n[f] * .008; nm = dangle(h, 'day', 'hips', o, (0, -.14, 0), 1.2, .4, .7); put(h, [orb((0, 0, 0), .0115, 9, stuff=CLOTH, col=hexc('a58c5a'))] + [tube(curve([(0, 0, 0), (g * .012, -.05, .006), (g * .016, -.12 - .02 * g, .004)], 12), .0045, 6, stuff=CLOTH, col=hexc('a58c5a')) for g in (1, -1)], nm, None, o)
    cuffroll(h, .40, .0560, 'cbb994', .012, .020)
    # chuông gỗ nhỏ không có, chỉ có hòn sỏi thủng đeo cổ
    vong_xich(h, sc.core, [A(.062 * k, up(1.45), .0), A(.050 * k, up(1.40), .12), A(0, up(1.335), .15), A(-.050 * k, up(1.40), .12), A(-.062 * k, up(1.45), .0)], .0022, 60, hexc('5a4028'), lift=.004, matxich=False); f = sc.core.hit(A(0, up(1.325), .4)[None], A(0, 0, -1)[None], .008)[0]; put(h, [lathe([(.005, .004), (.013, .005), (.017, 0), (.013, -.005), (.005, -.004), (.005, .004)], 16, stuff=STONE, col=hexc('7f8a90')).map(rot((1, 0, 0), PI / 2))], 'chest', None, f)
    go = [box((0, .245, 0), (.036, .36, .013), None, .005, stuff=WOOD, col=hexc('b88a54')), tube([[0, .42, 0], [0, .455, 0]], [[.006, .018], [.002, .003]], 8, ref=(0, 0, 1), stuff=WOOD, col=hexc('b88a54')), box((0, .058, 0), (.120, .022, .020), None, .005, stuff=WOOD, col=hexc('8a5f36')), tube([[0, -.058, 0], [0, .05, 0]], .0120, 8, stuff=WOOD, col=hexc('8a5f36'))] + [tube(np.stack([np.cos(circ(12)) * .0135, 0 * circ(12) - .04 + .011 * i, np.sin(circ(12)) * .0135], 1), .0036, 6, closed=True, stuff=CLOTH, col=hexc('b0483a')) for i in range(7)] + [tube([[-.02, .070, .012 * g], [.02, .046, .012 * g]], .0028, 5, stuff=CLOTH, col=hexc('a58c5a')) for g in (1, -1)]; h.held(join(go))

    def arms(m, p, t, mode):
        if mode == 'walk': vung(m, p, t, .04, 'L'); q = p.glob('armR')[1] / k; m.grip(p, 'R', (-.27, 1.02 + .02 * wave(t, 2), .22), unit(A(-.15, .75, .55)), elbow=(-.7, -.6, -.6)); return
        if mode == 'talk': tay_noi(m, p, t, 'L')
        else: buong(m, p, t, 'L', .12)
        m.grip(p, 'R', (-.255, .99 + .004 * wave(t, 1), .20), unit(A(.55 if mode == 'idle' else .3, .85, -.10)), elbow=(-.8, -.5, -.6))

    def work(m, t):      # múa gươm gỗ: giơ cao, chém chéo hai nhát, đâm, chống nạnh đắc thắng
        T = [0, .10, .19, .30, .39, .50, .58, .70, .84, 1]; g = kf(t, T, [(-.25, .99, .20), (-.24, 1.52, .06), (.05, 1.02, .42), (.12, 1.46, .20), (-.26, .98, .38), (-.24, 1.16, .02), (-.08, 1.24, .52), (-.24, 1.60, .10), (-.24, 1.60, .10), (-.25, .99, .20)]); s = kf(t, T, [(.55, .85, -.10), (.10, .75, -.65), (.55, .10, .83), (-.25, .85, -.45), (-.60, .05, .80), (.05, .15, 1), (.03, .04, 1), (.0, 1, .08), (.0, 1, .08), (.55, .85, -.10)]); tw = float(kf(t, T, [(0,), (-.18,), (.28,), (.20,), (-.25,), (-.30,), (.22,), (0,), (0,), (0,)])[0]); b = float(kf(t, T, [(0,), (-.04,), (.16,), (.0,), (.14,), (.04,), (.18,), (-.08,), (-.08,), (0,)])[0]); lu = pulse(t, .50, .58, .62, .70); w = pulse(t, .70, .78, .90, .98)
        p = m.pose(); m.trunk(p, b, tw, 0, (.0, -.020 - .035 * lu, .05 * lu), .05 * abs(b), 0, 0, (-.10 * w - b * .5, -tw * .6, .03)); m.leg(p, 'L', .03, .10 + .06 * lu, y=.16 * lu * (1 - lu), yaw=.12); m.leg(p, 'R', .03, -.09, yaw=.45); m.grip(p, 'R', g, unit(s), elbow=(-.8, -.6, -.4)); L_ = mix(p.glob('armL')[1] / k + A(.20, -.30, .02), A(.290, 1.05, .035), w); m.hand(p, 'L', L_, (1, -.2, -.6), along=mix(A(.5, -.75, .3), A(-.72, -.40, .35), w), palm=(-.3, -.75, -.4), curl=.35 + .3 * w); return p
    xong(h, arms, work, 5.0, o=dict(hipr=.04, shift=.018, tilt=-.04), walk=dict(stride=.56, lift=.10, sway=.022, bob=.030), wspeed=1.15, smile=.45, idle=4.2)


# ---- 5. Bé gái: áo cánh kem, váy yếm rêu thêu cúc, hai bím, búp bê rơm
def tre_gai():
    h, mm = bat_dau('tre_gai'); k, up, J, M = h.k, h.up, h.J, h.M; toc_moi.be_gai(h, mm); da_ho(h, lambda x, y, z, v: ((y > 1.37) & (x < .14)) | khuyu(h, v, -.10) | ((v[:, 1] < .56 * k) & (v[:, 1] > .24 * k))); h.trousers(.006, 'e8dfca', low=.485, loose=.010, tris=3000); cat(last(h)[0], .66 * k); h.hands(skin=h.mau_da, tris=5000); h.boots(.19, '5a3a26', straps=1, buckle=BRASS, grow=.006)
    F, N = J['foot'], J['shin']; q = lambda y: F + (N - F) * ((y * k - F[1]) / (N[1] - F[1])); par = [tube([q(.17), q(.215), q(.262)], [.047 * k, .050 * k, .0555 * k], 16, stuff=CLOTH, col=hexc('d8cbb0')), tube(np.stack([q(.265)[0] + np.cos(circ(22)) * .0535 * k, np.full(22, .265 * k), q(.265)[2] - .004 + np.sin(circ(22)) * .0555 * k], 1), .0085 * k, 7, closed=True, stuff=CLOTH, col=hexc('b0584a'))]; M.add(join(par), 'shinL', soft=0, mirror=True)      # tất len gấp mép
    sc, _ = ao(h, .012, .02, .026, 1.018, (.078, .076, -.006), 1.0, 13000); VG = vay(h, 'tre_gai', 1.045, .47, .205, 9, .032, .022, rows=28); b, P, n = h.band(sc, up(1.035), .024, .005, '4a6038', ['hips', 'spine'], lift=.027, stuff=CLOTH); ep(h, sc, up(1.035), .024); P = tren_vay(h, VG[0], P, n); cuffroll(h, .03, .0600, 'e4d8bd', .010, .018)
    # nơ sau lưng
    j = int(np.argmin(P[:, 2])); o = P[j] + n[j] * .010; no = [orb((0, 0, 0), .013, 9, stuff=CLOTH, col=hexc('4a6038'))]
    for g in (1, -1): t = np.linspace(0, 1, 16); C = np.stack([g * .075 * np.sin(t * PI) ** .8, .022 * np.sin(t * TAU) + .010, -.012 - .012 * np.sin(t * PI)], 1); no.append(sheet(C[:, None] + A(0, 0, 0) + np.stack([0 * t, .3 * np.cos(t * PI) + .2, 0 * t], 1)[:, None] * .0 + np.linspace(-1, 1, 5)[None, :, None] * np.stack([0 * t, 0 * t + .004, .013 + 0 * t], 1)[:, None], .003, (0, 1, 0), stuff=CLOTH, col=hexc('5f7a4a')))
    put(h, no, 'spine', None, o, k * 1.1)
    for g, S in ((1, 'L'), (-1, 'R')): ch = h.sk.chain('no' + S, 'hips', [o + A(g * .012, -.01, -.008), o + A(g * .028, -.12, -.03) * [1, 1, 1], o + A(g * .034, -.23, -.045)], .012, stiff=.8, drag=.4, grav=.5, kind='cloth'); t = np.linspace(0, 1, 14); C = curve([o + A(g * .012, -.01, -.008), o + A(g * .028, -.12, -.03), o + A(g * .034, -.23, -.045)], 14); G = C[:, None] + A(1, 0, 0) * (np.linspace(-1, 1, 5)[None] * (.010 + .008 * t)[:, None])[..., None]; q = sheet(G, .003, (0, 0, -1), stuff=CLOTH, col=hexc('5f7a4a')); [setattr(z_, 'w', np.pad(z_.w, ((0, 0), (0, len(h.sk.names) - z_.w.shape[1])))) for z_ in M.parts]; tt = cKDTree(C).query(q.v)[1] / 13.; M.add(q, w=along(h.sk, q, ch, tt, 'hips'))
    toc_moi.hai_bim(h, mm)
    # vòng hoa cúc trên tóc
    cl = h.h['clay']; g_ = np.random.default_rng(6); a = np.linspace(-2.2, 2.2, 15); d = unit(np.stack([np.sin(a), .62 + 0 * a, np.cos(a) * .8 + .05], 1)); O_ = A(0, .115, -.012); P = cl.hit(O_ + d * .26, -d, .013); nn = cl.slope(P); P = mm.pull(P); hoa = [tube(curve(list(P), 50), .0030, 6, stuff=WOOD, col=hexc('5f7a3a'))]
    for i in range(15):
        X = frame(nn[i]); c = ('f6f0e0', 'f6f0e0', 'd8705a', '86a8c8')[i % 4]; r = .0125 if i % 4 < 2 else .0095; pe = [box((0, r * .62, .002), (r * .42, r * .95, .0014), None, .0006, stuff=CLOTH, col=hexc(c)).map(rot((0, 0, 1), w)) for w in circ(9)]; hoa.append(join(pe + [orb((0, 0, .003), r * .30, 7, stuff=CLOTH, col=hexc('e0a62c'))]).map(X, P[i] + nn[i] * .003))
        if i % 2: hoa.append(join([box((g * .012, 0, 0), (.016, .007, .0012), None, .0005, stuff=CLOTH, col=hexc('6f8f44')).map(rot((0, 0, 1), g * .5)) for g in (1, -1)]).map(X, P[i]))
    h.onhead(join(hoa))
    # búp bê rơm ôm tay trái
    R_ = hexc('d6b468'); bb = [orb((0, .098, 0), .026, 12, stuff=WOOD, col=R_), tube([[0, .075, 0], [0, .06, 0], [0, .0, 0], [0, -.05, 0]], [.010, .021, .017, .024], 12, stuff=WOOD, col=R_), tube([[-.066, .040, .004], [0, .056, 0], [.066, .040, .004]], [.0085, .0100, .0085], 8, stuff=WOOD, col=R_), lathe([(.020, .012), (.030, -.02), (.046, -.075), (.044, -.076), (.018, .008)], 20, stuff=CLOTH, col=hexc('b0584a')), lathe([(.0275, .092), (.029, .112), (.020, .128), (0, .133)], 16, stuff=CLOTH, col=hexc('5b7fa0'))] + [orb((g * .009, .100, .0245), .0030, 6, stuff=STONE, col=hexc('1c1512')) for g in (1, -1)] + [tube(curve([(-.008, .089, .0245), (0, .086, .0258), (.008, .089, .0245)], 7), .0011, 5, stuff=CLOTH, col=hexc('8a2f2a'))] + [tube(np.stack([np.cos(circ(12)) * r, 0 * circ(12) + y, np.sin(circ(12)) * r], 1), .0020, 5, closed=True, stuff=CLOTH, col=hexc('8a5f36')) for y, r in ((.071, .012), (.012, .020))]; h.held(join(bb), 'L')

    def om(m, p, t, x=.055, y=1.19, z=.215, s=(-.42, .90, .05)): m.grip(p, 'L', (x, y, z), unit(A(*s)), elbow=(2.2, -.5, .0), curl=.95)

    def arms(m, p, t, mode):
        b = .003 * wave(t, 1)
        if mode == 'walk': om(m, p, t, .11, 1.14 + .008 * wave(t, 2), .20); buong(m, p, t, 'R', .13); return
        om(m, p, t, y=1.18 + b)
        if mode == 'talk': tay_noi(m, p, t, 'R')
        else: m.hand(p, 'R', (-.085, 1.10 + b, .215), (-2.2, -.5, .0), along=(.80, .28, .35), palm=(.2, .3, -1), curl=.35)

    def work(m, t):      # cho búp bê nhảy múa, xoay người theo, rồi áp má vào nó
        n = pulse(t, .04, .12, .60, .68); a = pulse(t, .70, .78, .90, .97); q = TAU * t * 6; p = m.pose(); m.trunk(p, .02, .16 * np.sin(q / 2) * n, .04 * np.sin(q / 2) * n, (.010 * np.sin(q / 2) * n, -.012 - .010 * abs(np.sin(q / 2)) * n, 0), 0, .03 * np.sin(q / 2) * n, .02 * np.sin(q / 2) * n, (.04 * n + .02, .10 * a, .12 * np.sin(q / 2) * n + .20 * a)); m.leg(p, 'L', .01, .02, yaw=.18); m.leg(p, 'R', .01, -.01, yaw=.18); g = mix(mix(A(.055, 1.18, .215), A(.02 + .05 * np.sin(q / 2), 1.30 + .035 * abs(np.sin(q / 2)), .30), n), A(.085, 1.325, .165), a); s = mix(mix(A(-.42, .90, .05), A(.35 * np.sin(q / 2), 1, .05), n), A(-.10, 1, -.05), a); m.grip(p, 'L', g, unit(s), elbow=(2.2, -.5, .0), curl=.95); r = mix(mix(A(-.085, 1.10, .215), A(-.20, 1.12, .26), n), A(-.005, 1.27, .235), a); m.hand(p, 'R', r, (-2.2, -.5, .0), along=(.80, .35, .35), palm=(.2, .3, -1), curl=.35); return p
    xong(h, arms, work, 6.0, o=dict(hipr=.03, shift=.014, tilt=.06), walk=dict(stride=.50, lift=.08, sway=.022, bob=.026), wspeed=1.05, smile=.42, idle=4.6)


if __name__ == '__main__':
    for n in sys.argv[1:]: globals()[n]()
