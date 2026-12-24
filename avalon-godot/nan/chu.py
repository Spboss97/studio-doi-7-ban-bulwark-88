"""Đồ chung của năm chủ tiệm trong ba thị trấn và ba tòa thành: chu_vu_khi, chu_giap, chu_tro, chu_duoc, chu_tap_hoa.
Một thân dùng cho nhiều người, khác nhau bằng bảng màu (pal): 1 áo ngoài, 2 áo trong, 3 tạp dề, 4 khăn và điểm nhấn, 5 da, 6 tóc râu.
Da nặn màu thật (ô 5 trắng: giữ nguyên, đậm hơn thì da sẫm đi), tóc nặn màu sáng rồi nhuộm bằng ô 6, nên người trẻ tóc đen, người già tóc bạc dùng chung một thân.
python3 npc.py chu_vu_khi      RAYS=12 khi thử"""
from npc import *
import xuong
from scipy.spatial import cKDTree
from lang_chai import sink
W, TOC, CHAN = 'ffffff', 'dcd8d2', 'f6f2ea'      # vải nhuộm bằng ô màu, chân tóc, ngọn tóc


def om(c, gap=.016, nep=0., so=7):
    """Vạt trước ôm theo bụng: chỗ nào lớp trong phình ra thì vạt bị đẩy ra trước nó, phía dưới không thụt vào lại."""
    def f(G, T, Q):
        G = G * A(1, 1, 1 / .94); r = np.hypot(G[..., 0], G[..., 2]); u = np.stack([G[..., 0] / r, 0 * r, G[..., 2] / r], -1)
        for _ in range(12): d = np.where(G[..., 1] > c.lo[1] + .01, c.at(G), 1.); G = G + u * np.maximum(gap - d, 0)[..., None]
        R = np.hypot(G[..., 0], G[..., 2]); R = np.maximum.accumulate(R, 0); R = np.concatenate([R[:, :1], (R[:, :-2] + 2 * R[:, 1:-1] + R[:, 2:]) / 4, R[:, -1:]], 1); R = R + nep * T ** .8 * (np.sin(Q * so + .6) + .5 * np.sin(Q * so * 1.9 + 2)); return np.stack([u[..., 0] * R, G[..., 1], u[..., 2] * R], -1)
    return f


def dau(h, o, skin, hollow=.4, grin=0., detail=8000, mat=None):
    """Đầu có lông mày nhuộm được."""
    return face(h, dict(o, haircol=TOC, browcol=TOC), skin, detail=detail, hollow=hollow, grin=grin, mat=mat)


def cat_tai(side=-1):
    """Tai mất, chỉ còn một vành sẹo lùn. Trả về hàm nặn đầu mới cho head.py."""
    was = H.sculpt
    def f(o):
        c, q, e = was(o); s = side; c.block((s * .0975, .100, -.010), (.0190, .042, .034), .008, .004, '-'); c.path(curve([(s * .0775, .116, -.004), (s * .0785, .111, -.016), (s * .0780, .096, -.019), (s * .0775, .084, -.010), (s * .0765, .080, -.002)], 12), [.0052, .0058, .0062, .0062, .0060, .0058, .0056, .0056, .0056, .0058, .0056, .0046], .0025); c.ball((s * .0820, .099, -.004), (.0062, .0075, .0058), .002, '-'); return c, q, e
    return f


def seo(h, pts, r=.0011, col='d79a86'):
    """Vết sẹo mảnh nổi trên da mặt."""
    P = h.h['clay'].onto(curve(pts, 14), .0002); n = 14; e = np.sin(PI * np.linspace(.08, .92, n)); h.onhead(tube(P, np.stack([r * 1.5 * e, r * .7 * e], 1), 5, ref=np.cross(unit(np.gradient(P, axis=0)), h.h['clay'].slope(P)), cap=False, stuff=SKIN, col=hexc(col)))


def chai(h, B, line=None, n=(150, 120), wide=.0100, seed=3, wild=.05, strands=14, dome=True):
    """Tóc chải sát sọ về điểm B (chỗ buộc)."""
    B = A(*B); line = line or H.fringe(.176, .100, .030); h.onhead(H.cap(h.h, line, .0055, 2000, hexc(TOC) * .55))
    for i, m in enumerate(n): h.onhead(combed(h, line, B, m, wide * (1 - .12 * i), .0062 + .0034 * i, hexc(TOC) * (.84 + .12 * i), hexc(CHAN) * (.86 + .12 * i), seed + i, wild))
    if strands: g = np.random.default_rng(seed + 5); e = np.array([[g.choice([-1, 1]) * g.uniform(.058, .076), g.uniform(.125, .165), g.uniform(-.025, .022)] for _ in range(strands)]); e = h.h['clay'].onto(e, .004); nn = h.h['clay'].slope(e); h.onhead(locks(e, nn * .45 + A(0, -.8, .1), .075 * g.uniform(.6, 1.3, len(e)), .0034, .4, 5, 4, (0, -1, 0), .5, .20, seed + 9, col=hexc(TOC), tipcol=hexc(CHAN), norm=nn, stuff=HAIR, keep=H.outside(h.h, .003)))


def pad(h):
    for q in h.M.parts: q.w = np.pad(q.w, ((0, 0), (0, len(h.sk.names) - q.w.shape[1])))


def bim(h, pts, name='bim', r=.0165, turns=5.5, band=4, n_=38):
    """Bím tóc từ gáy vắt trước vai, đung đưa ba đốt."""
    cv = curve(pts, n_); t = np.linspace(0, 1, n_); T_ = unit(np.gradient(cv, axis=0)); X_ = unit(np.cross(T_, A(0, 0, 1))); Y_ = np.cross(T_, X_); ch = h.sk.chain(name, 'chest', [cv[n_ // 2], cv[int(n_ * .75)], cv[-1]], .022, stiff=.8, drag=.42, grav=.6, kind='hair'); pad(h); q = []
    for j in range(3): f = t * turns * TAU + j * TAU / 3; k = (1 - .38 * t) * (1 + .10 * np.sin(PI * t)); P = cv + (X_ * np.cos(f)[:, None] * r * 1.05 + Y_ * (np.sin(2 * f) * r * .52)[:, None]) * k[:, None]; q.append(tube(P, r * .95 * k, 7, stuff=HAIR, col=hexc(TOC) * (.80 + .10 * j)))
    b = join(q); near = np.linalg.norm(b.v[:, None] - cv[None], axis=2).argmin(1) / (n_ - 1); w = along(h.sk, b, ch, np.clip((near - .5) / .5, 0, 1), 'chest'); top = smooth(.44, .08, near); w = w * (1 - top)[:, None]; w[:, h.sk.i('head')] += top; h.M.add(b, w=w); g = np.random.default_rng(5)
    put(h, [tube(ringpts(12, r * 1.02, None, 0, cv[-2]), .0058, 5, closed=True, stuff=CLOTH, slot=band), locks(np.repeat(cv[-1:], 12, 0), A(0, -1, .1) + g.normal(size=(12, 3)) * .22, .060, .0070, .5, 4, 4, seed=5, col=hexc(TOC), tipcol=hexc(CHAN), stuff=HAIR)], ch[-1])


def tay(h, skin, t=.12, cuff=2, r=.0530, loose=.012, dirt=None, tris=2900, rr=(.0400, .0288)):
    """Tay áo xắn tới khuỷu, cẳng tay trần, bàn tay."""
    J = h.J; cuffroll(h, t, r, W, loose, .030); last(h)[0].slot[:] = cuff; forearms(h, skin, dirt, n=1100, r=rr); q = last(h)[0]; c = q.v * A(1, 1, 1); c[:, 0] = np.abs(c[:, 0]); q.f = q.f[(((c - J['fore']) @ h.d2) > (t - .08) * np.linalg.norm(J['hand'] - J['fore']))[q.f].all(1)]; h.hands(skin=skin, tris=tris)


def tap_de(h, base, top=1.36, low=.45, half=(.095, .165), grow=.024, col=W, slot=3, stuff=LEATHER, under=(), trim=None, a=1.02, folds=3, flare=.055, thick=.007, straps='35231a', tris=2600, amp=.009, neck=True, waist=1.02):
    """Tạp dề có yếm: mảnh yếm ôm ngực, thân dưới rủ trên đùi, dây vắt vai và dây lưng. Trả về đất sét của yếm và lưới thân dưới."""
    k, up = h.k, h.up; t = getattr(base, 'core', base); v = t.like(); v.d = t.d - grow; bb = v.like(); y = v.ax[1][None, :, None]; x = np.abs(v.ax[0][:, None, None]); z = v.ax[2][None, None, :]
    full = t.like(); full.d = t.d - grow
    v.d = np.maximum(np.maximum(v.d, np.float32(-(t.d - grow + .026))), np.float32(np.maximum(np.maximum(y - up(top), x - (half[0] + (half[1] - half[0]) * smooth(up(top - .08), up(1.12), y)) * k), -z + .02))); v.d = np.maximum(v.d, np.float32(up(waist - .02) - y)); q = v.part(tris, stuff=stuff, slot=slot, col=C_(col)); h.M.add(q, h.TR, eps=.03); [duoi(z, v, full, .007, q) for z in under]
    p, G = h.skirt(up(waist), up(low), flare, folds, amp, col, grow=grow + .008, a0=-a, a1=a, cols=38, rows=16, stuff=stuff, thick=thick, slot=slot, trim=trim, trimw=.04, base=t, bend=om(t, grow + .006))
    if neck:
        for g in (1, -1): dai(h, bb, [tuple(mat(bb, [[g * (half[0] - .010) * k, up(top - .012), 1]])[0]), (g * (half[0] + .012) * k, up(1.44), .02), (g * .098 * k, up(1.42), -.06), tuple(mat(bb, [[-g * .05 * k, up(1.20), -1]])[0]), tuple(mat(bb, [[-g * .10 * k, up(waist), -1]])[0])], .019 * k, straps, lift=.003, drop=grow + .001)
    return bb, G


def dai(h, c, pts, wide, col, bind=None, thick=.0035, lift=.003, drop=0., n=30, **kw):
    """Dây nằm trên lớp ngoài ở mặt trước, và nằm sát lớp trong (thấp hơn drop) ở vai và lưng, nơi không có yếm."""
    q = curve(pts, n); f = lambda q: lift - drop * smooth(.07, .02, q[:, 2])
    for _ in range(3): q = c.onto(q, f(q)); q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    N = c.slope(q); t = tube(q, np.tile([thick, wide], (n, 1)), 10, ref=N, shape=SQ, stuff=kw.get('stuff', LEATHER), slot=kw.get('slot', 0), col=C_(col)); t.edge[:] = 0; h.M.add(t, bind or h.TR, eps=.02); return q, N


def mat(c, P, lift=.004, back=False):
    """Điểm trên mặt trước (hay sau) của khối đất, nhìn thẳng từ ngoài vào: chỉ cần cho ngang và cao."""
    P = np.array(P, float); P[:, 2] = np.where(P[:, 2] < 0, c.lo[2] + .01, c.lo[2] + (c.n[2] - 1) * c.res - .01); return c.hit(P, np.stack([0 * P[:, 0], 0 * P[:, 0], -np.sign(P[:, 2])], 1), lift)


def duoi(p, c, full, gap=.010, phu=None):
    """Đẩy phần vải nằm dưới một lớp khác vào trong, và cho nó đi theo cùng xương với lớp phủ, để khỏi lòi qua. c: lớp phủ đã cắt; full: mặt lớp phủ trước khi cắt; phu: miếng lưới của lớp phủ."""
    v = p.v; d = full.at(v); n = full.slope(v); s = v - n * d[:, None]; hid = smooth(.010, .001, c.at(s - n * .002)) * smooth(.045, .028, d); p.v = v - n * (np.maximum(d + gap, 0) * hid)[:, None]
    if phu is not None:
        near = cKDTree(phu.v).query(v)[1]; p.w = p.w * (1 - hid)[:, None] + phu.w[near] * hid[:, None]; e = np.concatenate([p.f[:, [0, 1]], p.f[:, [1, 2]], p.f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); m = np.bincount(e[:, 0], minlength=len(v))[:, None]
        for _ in range(3): q = np.zeros_like(p.w); np.add.at(q, e[:, 0], p.w[e[:, 1]]); p.w = (p.w + q / np.maximum(m, 1)) / 2      # chỗ giáp mép giãn đều, không rách
        p.w = p.w / p.w.sum(1, keepdims=True)


def dinh(h, c, pts, r=.0062, col=BRASS, lift=.002, bind=None):
    """Đinh tán, cúc."""
    P = mat(c, pts, lift); N = c.slope(P)
    for p, n in zip(P, N): h.M.add(lathe([(0, r * .55), (r * .7, r * .42), (r, 0)], 8, stuff=METAL, col=C_(col)).map(frame(n) @ rot((1, 0, 0), PI / 2), p), bind or h.TR, soft=0)


def tui_deo(h, b, i, name, parts, drop=(0, -.12, 0), R=None, out=.022, **kw):
    """Đồ treo ở thắt lưng: b là vòng (điểm, pháp tuyến) của h.band."""
    _, p, n = b; q = p[i] + n[i] * out; dangle(h, name, 'hips', q, drop, **{**dict(stiff=1.1, drag=.4, grav=.7), **kw}); X = frame(n[i] * [1, 0, 1]); put(h, parts, name, X if R is None else X @ R, q); return q


def vong_khoa(n=5, col=None):
    a = circ(14); r = .030; q = [tube(np.stack([np.cos(a) * r, np.sin(a) * r - r, 0 * a], 1), .0028, 5, closed=True, stuff=METAL, col=IRON)]
    for i in range(n): f = -PI / 2 + (i - (n - 1) / 2) * .42; q.append(key(.055 + .010 * (i % 3), hexc(('8a8f96', 'b58a4a', '70757c')[i % 3]), i).map(rot((0, 1, 0), .5 * (i % 2)) @ rot((0, 0, 1), f + PI / 2), (np.cos(f) * r, np.sin(f) * r - r, .004 * (i % 2))))
    return join(q)


def lo(c, r=.020, tall=.070, cork='a07a4c', glow=.05, label=False):
    """Lọ thủy tinh có nút, treo ở 0."""
    q = [lathe([(0, -tall), (r * .9, -tall), (r, -tall + .006), (r, -.030), (r * .45, -.010), (r * .42, .006), (r * .58, .008), (r * .58, .013), (0, .013)], 12, stuff=STONE, col=hexc(c), glow=glow), lathe([(r * .38, .010), (r * .42, .028), (0, .030)], 7, stuff=WOOD, col=hexc(cork))]
    if label: q.append(lathe([(r * 1.03, -tall * .80), (r * 1.03, -tall * .45)], 12, stuff=CLOTH, col=hexc('e0d4b0')))
    return join(q)


def nho(h):
    """Ô màu: mọi miếng da vào ô 5, mọi lọn tóc sáng vào ô 6."""
    for q in h.M.parts:
        if getattr(q, 'mouth', None) or getattr(q, 'giu', None): continue
        q.slot[q.stuff == SKIN] = 5
        if (q.stuff == HAIR).any() and q.col[q.stuff == HAIR].mean() > .36: q.slot[q.stuff == HAIR] = 6


def san(h, stoop, style, mood=None):
    """Chia lại sức kéo, trả về người điều khiển và hộp động tác có nét mặt."""
    nho(h); xuong.them(h); fc, wv = xuong.face, wave; g = dict(cuoi=.30, nheo=.18, cau=0., lam=.45, may=.35); g.update(mood or {})
    def noi(p, t): fc(p, smile=g['cuoi'] + .15 * wv(t, 1), up=g['may'] * max(0, wv(t, 2, .1)) ** 2, squint=g['nheo'], frown=g['cau']); xuong.lips(p, t, 9, .9, 5.)
    M = {'idle': lambda p, t: fc(p, smile=g['cuoi'] * .8 + .08 * wv(t, 1), squint=g['nheo'], up=.12 * max(0, wv(t, 2, .3)), frown=g['cau']), 'talk': noi, 'walk': lambda p, t: fc(p, smile=g['cuoi'] * .5, squint=g['nheo'], frown=g['cau']), 'work': lambda p, t: fc(p, smile=g['cuoi'] * .4, squint=g['lam'], frown=.12 + g['cau'], tension=.25)}
    return Mover(h, stoop, style), xuong.Clips(h.sk, M)


def xong(h, name, C, pal): people.folk_pal(h, pal); finish(h, name, C)




def ao(h, tay_=.16, amp=1.2, cao=1.455, loose=.024, low=.94, **kw):
    """Áo trong. Trả về miếng lưới, để gi-lê ép nó xuống."""
    h.shirt(.010, tay_, loose, low, col=W, amp=amp, slot=2, open_neck=cao, **{**dict(tris=7600), **kw}); return last(h)[0]


def ghi_le(h, trong, grow=.026, **kw):
    """Gi-lê: áo trong nằm hẳn bên dưới. Trả về đất sét và miếng lưới."""
    a = kw.get('arm', (.212, 1.36, .068, .125)); le = lambda P: np.minimum(np.abs(P[..., 0]) - a[0] * h.wide * h.k, P[..., 1] - h.up(a[1] - a[3] * .6)); c = vest(h, grow, W, slot=1, front=le, **kw); p = last(h)[0]; full = c.core
    for z in trong: duoi(z, c, full, .013, p)
    return c, p


def hoi(z0=.215, z1=.200, z2=.160, z3=.132, z4=.100, side=.100, back=.020):
    """Chân tóc của người hói đỉnh: chỉ còn vành tóc hai bên và sau gáy."""
    f = H.fringe(.150, side, back); return lambda p: np.minimum(f(p), np.interp(p[..., 2], [-.12, -.075, -.030, .015, .05], [z0, z1, z2, z3, z4]) - p[..., 1])


def ria(h, wide=.0052, L=.034, n=30, bend=.25, seed=3, high=.0125):
    """Ria mép: từng lọn ngắn nằm trên môi, chúi xuống rồi hất nhẹ ở đầu."""
    q = h.h['q']; my = .0375 - .006 * (q['long'] - 1); g = np.random.default_rng(seed); out = []
    for s in (1, -1):
        x = np.linspace(.0010, .0215, n // 2) + g.normal(size=n // 2) * .0008; r = h.h['clay'].hit(np.stack([s * x, my + high + g.uniform(-.0018, .0024, len(x)) - .16 * x, np.full(len(x), .14)], 1), A(0, 0, -1), .0004); nn = h.h['clay'].slope(r); f = x / .0215; d = nn * .45 + np.stack([s * (.55 + .9 * f), -.75 + .25 * f, 0 * f], 1) + g.normal(size=(len(x), 3)) * .06
        out.append(locks(r, d, L * (.62 + .55 * f), wide, .55, 5, 4, np.stack([s * .5 + 0 * f, -.45 + bend * 1.6 * f, -.35 - .5 * f], 1), .35, .02, seed + 9, col=hexc(TOC) * .92, tipcol=hexc(CHAN), norm=nn, vary=.14, stuff=HAIR, keep=H.outside(h.h, .0022)))
    h.onhead(join(out))
