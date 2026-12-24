"""Lunet, người giữ bướm đêm ở Đầm Sương (chương 3). Người chết đuối trong sương hoá thành bướm; cô thắp chiếc đèn kén cho họ tìm đường.
Áo choàng là đôi cánh bướm nguyệt, cổ áo lông bướm, râu bướm trên vòng trán, bím tóc vắt vai, tay áo loe, đèn kén tơ, ba con bướm bay quanh.
Váy và áo choàng được thả rơi bằng Blender (vai.py).   python3 lunet.py      RAYS=12 khi thử"""
from npc import *
from people import putbone
import trimesh
from vai import drape
from scipy.spatial import cKDTree
TEAL, DEEP, IVORY, MINT, PLUM, LILAC, GILT = '1f5f63', '123c44', 'ece4d0', 'c3e6c4', '4b2547', 'b79acb', 'd9ab4e'
SK = 'efc3a4'


def mothwing(s=1., fore=True, n=9, m=7):
    """Một cánh bướm nhỏ, gốc cánh ở 0, xoè sang +x, nằm ngang."""
    u = np.linspace(0, 1, n); v = np.linspace(0, 1, m); U, V = np.meshgrid(u, v, indexing='ij')
    if fore: x = .092 * U; top = .012 + .050 * np.sin(1.75 * U ** .9); bot = .004 - .012 * np.sin(PI * U) + .016 * U
    else: x = .060 * U + .006 * np.sin(PI * V); top = .006 + .004 * U; bot = -.018 - .062 * np.sin(PI * np.clip(U * .8 + .12, 0, 1)) ** 1.5
    z = top * (1 - V) + bot * V; G = np.stack([x, .004 * np.sin(PI * U), z], -1) * s; p = sheet(G, .0008, (0, 1, 0), stuff=FEATHER, col=hexc(MINT), glow=.22, hem=False); uu = np.concatenate([U.ravel()] * 2); vv = np.concatenate([V.ravel()] * 2)
    e = smooth(.80, .97, uu) if fore else smooth(.80, .97, vv); p.col = mix(p.col, hexc('8a5a8f'), e[:, None]); r = np.hypot((uu - .58) * 1.1, vv - .45); p.col[r < .20] = hexc(GILT); p.col[r < .11] = hexc(PLUM); return p


def moth(h, name, at, s=1.):
    """Con bướm có hai khớp cánh."""
    sk = h.sk; sk.add(name, 'root', at); f = [lathe([(0, -.030), (.0042, -.020), (.0058, -.006), (.0075, .006), (.0060, .016), (0, .022)], 7, stuff=HAIR, col=hexc('efe6d2'), glow=.12).map(rot((1, 0, 0), PI / 2))]
    for g in (1, -1): f.append(tube(curve([[0, 0, .020], [g * .008, .010, .034], [g * .018, .013, .046]], 5), np.tile([.0030, .0006], (5, 1)), 3, ref=(0, 1, 0), stuff=FEATHER, col=hexc(GILT)))
    put(h, f, name, None, at, s)
    for g, S in ((1, 'L'), (-1, 'R')):
        sk.add(name + 'w' + S, name, A(*at) + A(g * .004, .003, 0) * s); q = [mothwing(s), mothwing(s, False)]
        if g < 0: q = [wind(e.flip()) for e in q]
        put(h, q, name + 'w' + S, None, A(*at) + A(g * .004, .003, 0) * s)


def antenna(L=.235):
    """Râu bướm hình lược: gốc ở 0, vươn lên, ra ngoài (+x) và ngả sau."""
    P = curve([[0, 0, 0], [.016, .062, .022], [.050, .128, .012], [.098, .176, -.030], [.134, .186, -.076]], 26); T = unit(np.gradient(P, axis=0)); sd = unit(np.cross(T, A(-.35, .25, .9))); q = [tube(P, .0036 * (1 - .75 * np.linspace(0, 1, 26)), 5, stuff=METAL, col=GOLD)]
    for i in range(4, 26):
        t = (i - 4) / 21; l = .036 * np.sin(PI * np.clip(.10 + .86 * t, 0, 1)) ** .7
        for g in (1, -1): e = P[i] + sd[i] * g * l + T[i] * l * .75; q.append(tube(np.stack([P[i], (P[i] + e) / 2 + T[i] * -.002, e]), [[.0024, .0012], [.0021, .0011], [.0006, .0005]], 3, ref=sd[i], cap=False, stuff=FEATHER, col=mix(hexc('f3e6c4'), hexc(GILT), .15 + .5 * t), glow=.06))
    return join(q)


def cocoon():
    """Đèn kén: treo ở vòng 0; kén tơ sáng, sợi vàng quấn quanh, tua ở đáy."""
    y0 = -.215; prof = [(0, -.098), (.020, -.090), (.043, -.062), (.056, -.022), (.056, .018), (.044, .056), (.022, .084), (0, .092)]; q = [lathe(prof, 18, stuff=GLOW, col=hexc('ffe6a8'), glow=.62).map(None, (0, y0, 0))]
    pr = np.array(prof)
    for j in range(5):
        t = np.linspace(.06, .94, 34); y = -.094 + .182 * t; r = np.interp(y, pr[:, 1], pr[:, 0]) + .002; a = t * TAU * (1.6 if j % 2 else -1.4) + j * 1.25; q.append(tube(np.stack([np.sin(a) * r, y + y0, np.cos(a) * r], 1), .0017, 4, stuff=METAL, col=GOLD))
    q += [lathe([(0, .122), (.006, .118), (.010, .104), (.026, .088), (.034, .068), (.028, .070), (0, .080)], 12, stuff=METAL, col=GOLD).map(None, (0, y0, 0)), lathe([(0, -.112), (.012, -.106), (.024, -.092), (.030, -.076), (.018, -.084), (0, -.088)], 12, stuff=METAL, col=GOLD).map(None, (0, y0, 0))]
    for i in range(7): a = i / 7 * TAU; q.append(tube([[np.sin(a) * .005, y0 - .108, np.cos(a) * .005], [np.sin(a) * .009, y0 - .150, np.cos(a) * .009], [np.sin(a) * .012, y0 - .196, np.cos(a) * .012]], [.0026, .0030, .0012], 4, stuff=CLOTH, col=hexc(LILAC)))
    a = circ(14); q += [tube(np.stack([np.sin(a) * .022, np.cos(a) * .022 - .012, 0 * a], 1), .0042, 6, closed=True, stuff=METAL, col=GOLD), tube([[0, -.034, 0], [0, y0 + .120, 0]], .0024, 5, stuff=METAL, col=GOLD)]
    c = np.linspace(-2.2, 2.2, 15); q.append(tube(np.stack([np.sin(c) * .040, -.062 + np.cos(c) * -.034, 0 * c], 1), np.stack([.0065 * np.cos(c / 2.2 * 1.45) + .0008] * 2, 1), 6, stuff=METAL, col=hexc('e9e4d6') * 1.0)); return join(q)      # trăng lưỡi liềm


def braid(P, r=.021, turns=9., lo='37213a', hi='8f5f92'):
    """Bím ba lọn chạy theo đường P."""
    n = len(P); t = np.linspace(0, 1, n); T = unit(np.gradient(P, axis=0)); f = unit(A(.25, 0, 1.) - T * (T @ A(.25, 0, 1.))[:, None]); s = np.cross(T, f); w = r * (1.06 - .50 * t ** 1.4) * smooth(-.12, .10, t) ; q = []
    for j in range(3):
        a = t * turns * TAU + j * TAU / 3; C = P + s * (np.sin(a) * w * .92)[:, None] + f * (np.sin(2 * a) * w * .50)[:, None]; c = tube(C, np.stack([w * .62, w * .80], 1), 7, ref=f, stuff=HAIR); k = np.repeat(t, 8)[:, None] if len(c.v) >= n * 8 else None; b = np.clip((P[0, 1] - c.v[:, 1]) / (P[0, 1] - P[-1, 1]), 0, 1)[:, None]; c.col = mix(hexc(lo), hexc(hi), b ** 1.3) * (.90 + .10 * j); q.append(c)
    return join(q)


def brushed(p, n):
    """Bỏ những lọn tóc chải ngang qua mặt: mỗi lọn có n điểm."""
    v = p.v.reshape(-1, n, 3); bad = ((v[..., 2] > .035) & (v[..., 1] < .150) & (np.abs(v[..., 0]) < .066)).any(1); F_ = p.f[~bad[p.f[:, 0] // n]]; return Part(p.v, F_, p.n, p.col, p.uv, HAIR) if len(F_) else p


def loops(p):
    """Các mép hở của một lưới, mỗi mép là một vòng điểm nối nhau."""
    key = np.unique(np.round(p.v, 5), axis=0, return_inverse=True)[1].ravel(); rep = np.zeros(key.max() + 1, int); rep[key] = np.arange(len(key)); F_ = key[p.f]; e = np.concatenate([F_[:, [0, 1]], F_[:, [1, 2]], F_[:, [2, 0]]]); have = set(map(tuple, e.tolist())); nx = {a: b for a, b in have if (b, a) not in have}; out = []
    while nx:
        a, b = nx.popitem(); q = [a]
        while b in nx: q.append(b); b = nx.pop(b)
        out.append(rep[q])
    return out


def lunet():
    h = Human(1.68, fem=1., headk=1.13, wide=.90, limb=.84, bust=.55, leg=1.03, seed=331); k = h.k; J = h.J; up = h.up; M = h.M; sk = h.sk; hd = J['head']
    face(h, dict(jaw=.80, chin=.80, brow=.30, nose=.60, nosew=.70, nosel=.94, bridge=.25, cheek=1.06, long=.92, fem=1., young=.75, eye=1.36, open=1.0, slant=.09, iris='c08a2e', haircol='3a2440', browcol='3a2440', browthick=.95, browlong=1.08, browtilt=.007, browup=.001, lips='b24a58', lip=1.05, smile=1.9, blush='d8706a', ruddy=.65, fat=.16, mouthw=.94, lipc=1.0), SK)
    for g_ in (1, -1):      # bụi vàng dưới mắt, hoa tai
        for x, y, r in ((.034, .078, .0017), (.041, .081, .0021), (.048, .086, .0017)): q = h.h['clay'].hit(np.array([[g_ * x, y, .14]]), A(0, 0, -1), .0004)[0]; h.onhead(lathe([(0, r * .5), (r, 0)], 7, stuff=METAL, col=GOLD).map(frame(h.h['clay'].slope(q[None])[0]) @ rot((1, 0, 0), PI / 2), q))
    warp = lambda v: (lambda x, y, z: np.stack([x * (1 - .085 * np.exp(-((y - .012) / .036) ** 2) * smooth(-.03, .03, z)), y + np.interp(y, [-.10, -.03, .0, .098, .2], [0, .006, .0105, 0, 0]), z - .0035 * np.exp(-((y - .004) / .02) ** 2) * smooth(.03, .07, z)], 1))(*v.T)
    for q in M.parts: q.v = hd + warp((q.v - hd) / h.hk) * h.hk      # mặt ngắn và thon lại về phía cằm
    # ---- tóc: chải về gáy trái rồi tết thành bím vắt qua vai
    col, tip = '2c1a30', '6e4674'; B = A(.050, .070, -.088)
    with fine(1., 7, 5):
        line = H.fringe(.157, .096, .022); h.onhead(H.cap(h.h, line, .006, 2400, hexc(col) * .7))
        for i, m in enumerate((190, 150)): h.onhead(brushed(combed(h, line, B, m, .0098 - .001 * i, .0065 + .0038 * i, hexc(col) * (.92 + .16 * i), hexc(tip) * (.85 + .2 * i), 11 + i, .06, 7, 5), 48))
        g = np.random.default_rng(4); e = np.array([[s * x, y, z] for s in (1, -1) for x, y, z in ((.020, .186, .076), (.032, .182, .070), (.044, .178, .062), (.056, .164, .050), (.064, .150, .040), (.070, .134, .028))]); e = h.h['clay'].onto(e, .010); nn = h.h['clay'].slope(e); si = np.sign(e[:, :1]); L = np.tile([.105, .125, .130, .155, .190, .180], 2)
        h.onhead(locks(e, nn * .35 + np.concatenate([si * np.where(np.abs(e[:, :1]) < .038, 1.5, .22), 0 * si - .85, 0 * si + .05], 1), L, .0066, .4, 9, 5, (0, -1, 0), 1.0, .22, 8, col=hexc(col) * 1.05, tipcol=hexc(tip) * 1.1, norm=nn, stuff=HAIR, keep=H.outside(h.h, .006)))
    # ---- thân: áo lót ngà, áo nịt xanh cổ vịt thêu vàng
    sh = h.shirt(.006, .54, .006, .93, col=IVORY, amp=.8, open_neck=1.440, tris=8000); bo = h.shirt(.021, 0, 0, .965, col=TEAL, arms=False, open_neck=1.392, hole=.142, amp=.30, tris=6500); bp = last(h)[0]; bp.col = mix(hexc(DEEP), hexc(TEAL), smooth(up(1.02), up(1.30), bp.v[:, 1])[:, None])
    bm = trimesh.Trimesh(bp.v, bp.f, process=False)

    def F(P, lift=.003, c=None):      # chỗ trên mặt áo nịt, nhìn từ phía trước
        o = np.array([[x * k, up(y), .4] for x, y in P]); l, i, _ = bm.ray.intersects_location(o, np.tile([0., 0, -1], (len(o), 1)), multiple_hits=False); o[i, 2] = l[:, 2] + lift; return o
    gild = lambda P, r=.0021, c=None, lift=.0025: M.add(tube(F(curve(np.c_[P, np.zeros(len(P))], 16)[:, :2], lift, c), r, 5, stuff=METAL, col=GOLD), h.TR, eps=.03)
    for s in (1, -1):      # dây leo thêu trên ngực, cong như cánh bướm
        gild([(s * .004, 1.055), (s * .014, 1.15), (s * .050, 1.235), (s * .092, 1.285)], .0026); gild([(s * .010, 1.130), (s * .046, 1.150), (s * .074, 1.195), (s * .070, 1.225), (s * .054, 1.215)]); gild([(s * .006, 1.075), (s * .036, 1.075), (s * .072, 1.105), (s * .088, 1.150)]); gild([(s * .022, 1.185), (s * .024, 1.225), (s * .040, 1.268), (s * .060, 1.300)])
        for x, y in ((.092, 1.288), (.056, 1.213), (.089, 1.153), (.061, 1.303)): q = F([(s * x, y)], .002)[0]; M.add(lathe([(0, .0040), (.0040, .0025), (.0052, 0)], 8, stuff=STONE, col=hexc('f4ecd8'), glow=.05).map(rot((1, 0, 0), PI / 2), q), h.TR, eps=.03)
    for lp in loops(bp):
        P = bp.v[lp]
        if P[:, 1].mean() < up(1.2) or len(lp) < 20: continue
        for _ in range(8): P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
        tb = tube(P[::2], .0036, 6, closed=True, stuff=METAL, col=GOLD); M.add(tb, w=bp.w[lp][cKDTree(P).query(tb.v)[1]])
    # ---- váy: thân dưới làm khuôn, Blender thả vải lên
    tr = h.trousers(col='d8cfbb', low=.16, tris=2400); tv = [last(h)[0]]; h.boots(.14, '6b4a66', straps=1, buckle=GOLD, grow=.006)
    a = np.linspace(PI, PI + TAU, 121); r0, _ = h.ring(h.trunk, up(1.01), 96, lift=.016); an = np.arctan2(r0[:, 0], r0[:, 2]) % TAU; o_ = np.argsort(an); R0 = np.interp(a % TAU, np.r_[an[o_] - TAU, an[o_], an[o_] + TAU], np.tile(np.hypot(r0[o_, 0], r0[o_, 2]), 3))

    def pleats(y0, y1, rows, n, flare, amp, lift, seed, a=a, R0=R0, hem=None):
        T, Q = np.meshgrid(np.linspace(0, 1, rows), a, indexing='ij'); g = np.random.default_rng(seed); ph = g.random(4) * TAU; f = np.sin(Q * n + ph[0] + .7 * np.sin(Q * 2 + ph[1])) + .30 * np.sin(Q * (n * 2 + 1) + ph[2]); R = R0[None] + lift + flare * T ** .80 + amp * f * smooth(0, .5, T) * (.35 + .65 * T) + .0035 * np.sin(Q * n * 2) * (1 - T); Y = y0 + (y1 - y0) * T + (0 if hem is None else hem(Q) * T); return np.stack([np.sin(Q) * R, Y, np.cos(Q) * R * .95], -1)
    y1 = .042; g1 = pleats(up(1.015), y1, 40, 13, .235, .058, .002, 5); pin = np.zeros(g1.shape[:2]); pin[0] = 1; pin[1] = .6
    # váy ngoài mở phía trước, gấu lượn như mép cánh
    op = lambda t: .10 + .42 * t; b_ = np.linspace(.12, TAU - .12, 105); R1 = np.interp(b_, np.sort(a % TAU)[1:-1], R0[np.argsort(a % TAU)][1:-1]); scal = lambda Q: .30 * np.exp(-((np.minimum(Q, TAU - Q)) / .62) ** 2) + .030 * np.abs(np.sin(Q * 5.5)) - .030
    g2 = pleats(up(1.03), up(.27), 34, 10, .250, .048, .020, 9, b_, R1, scal); p2 = np.zeros(g2.shape[:2]); p2[0] = 1; p2[1] = .6
    # áo choàng: h.cape cho xương, trọng số và dáng đầu; Blender cho nếp
    au = lambda u: np.abs(u); bottom = lambda u: -.34 * np.exp(-((au(u) - .34) / .135) ** 2) + .02 * np.exp(-(u / .10) ** 2) + .26 * smooth(.62, 1.35, au(u)) - .035 * np.abs(np.sin(au(u) * 7.5)) * smooth(.45, .6, au(u))
    G, wf, T, U = h.cape(up(1.428), up(.44), wide=2.7, flare=.33, col=MINT, folds=6, amp=.052, lift=.020, inner=PLUM, rows=52, cols=91, thick=.005, segs=4, bottom=bottom, stiff=2.2); cp = last(h)[0]; pc = smooth(.30, .16, T); pc[pc < .02] = 0
    for q in sk.springs:
        if q['kind'] == 'cape': q['grav'] = .12      # đứng xoè theo váy, không rủ thẳng vào trong
    pet = []; t = np.linspace(0, 1, 14); q = np.arange(48) / 48 * TAU; pr = np.interp(t, [0, .25, 1], [.118, .185, .315]) * k; py = up(.97) + (.03 - up(.97)) * t; pv = np.stack([np.sin(q)[None] * pr[:, None], np.repeat(py[:, None], 48, 1), np.cos(q)[None] * pr[:, None] * .92], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(13), np.arange(48), indexing='ij'); n0 = (i * 48 + j).ravel(); n1 = (i * 48 + (j + 1) % 48).ravel(); pf = np.concatenate([np.stack([n0, n0 + 48, n1], 1), np.stack([n1, n0 + 48, n1 + 48], 1)])
    tp = h.trunk.part(2500); bv = np.concatenate([tp.v, pv]); bf = np.concatenate([tp.f, pf + len(tp.v)])
    S1, S2, S3 = drape('lunet', [dict(g=g1, pin=pin, closed=True, frames=60, bend=.5), dict(g=g2, pin=p2, frames=60, bend=.6), dict(g=G, pin=pc, frames=70, bend=.8, mass=.3)], (bv, bf))
    def hem(S, y0, y):      # vải co lại một ít khi rơi: kéo gấu về đúng tầm
        e = (y0 - y) / (y0 - S[-1, :, 1]); S[..., 1] = y0 - (y0 - S[..., 1]) * e; return S
    hem(S1, up(1.015), .036 + .006 * np.sin(a * 5)); hem(S2, up(1.03), up(.27) + scal(b_)); mid_ = up(1.36); y3 = up(.44) + bottom(U[0]); w3 = np.clip((mid_ - S3[..., 1]) / np.maximum(mid_ - S3[-1:, :, 1], .05), 0, None); S3[..., 1] = np.where(S3[..., 1] < mid_, mid_ - w3 * (mid_ - np.minimum(S3[-1, :, 1], y3)), S3[..., 1])
    for _ in range(3):      # áo choàng luôn nằm ngoài hai lớp váy
        for S in (S1, S2):
            q = S[4:].reshape(-1, 3); aq = np.arctan2(q[:, 0], q[:, 2]); rq = np.hypot(q[:, 0], q[:, 2]); v = S3.reshape(-1, 3); av = np.arctan2(v[:, 0], v[:, 2]); rv = np.hypot(v[:, 0], v[:, 2]); D, I = cKDTree(np.c_[np.sin(aq) * .3, np.cos(aq) * .3, q[:, 1]]).query(np.c_[np.sin(av) * .3, np.cos(av) * .3, v[:, 1]], 6); need = np.where(D.min(1) < .05, rq[I].max(1) + .030, 0); f = (np.maximum(rv, need) / rv).reshape(S3.shape[:2]); f = np.maximum(f, ndimage.gaussian_filter(f, 1.5)); S3[..., 0] *= f; S3[..., 2] *= f
    tt = lambda g: np.concatenate([np.repeat(np.linspace(0, 1, g.shape[0]), g.shape[1])] * 2)

    def skirt(S, y0, c, thick, paint):
        out = S - S.mean(1, keepdims=True) * [1, 0, 1]; out[..., 1] = 0; p = sheet(S, thick, unit(out), (1., 1.6), stuff=CLOTH, col=hexc(c)); q = tt(S); r = np.zeros(len(p.v)); r[:len(q)] = q; r[len(q):] = 1; p.col = paint(p, r); h.hang(p, None, 1., y0); return p
    dye = lambda lo, hi, a0, a1: (lambda p, r: mix(hexc(lo), hexc(hi), smooth(a0, a1, r)[:, None]) * (.93 + .12 * fbm(p.v, 9)[:, None]))
    skirt(S1, up(1.015), IVORY, .004, dye(IVORY, LILAC, .45, 1.0)); s2 = skirt(S2, up(1.03), TEAL, .005, dye(DEEP, '4fa097', .15, .98))
    # viền vàng chạy theo gấu và hai mép váy ngoài, cùng một đường cành lá thêu phía trên gấu
    n2 = unit(np.cross(np.gradient(S2, axis=0), np.gradient(S2, axis=1))); n2 = n2 if (n2 * (S2 * [1, 0, 1])).sum() > 0 else -n2
    edge = np.concatenate([S2[1:, 0], S2[-1, 1:-1], S2[:0:-1, -1]]); en = np.concatenate([n2[1:, 0], n2[-1, 1:-1], n2[:0:-1, -1]]); q = tube(edge, np.tile([.0042, .0085], (len(edge), 1)), 6, ref=en, stuff=METAL, col=GOLD); h.hang(q, None, 1., up(1.03))
    at2 = lambda r, c, l=.0095: np.stack([ndimage.map_coordinates((S2 + n2 * l)[..., i], [np.asarray(r) * (S2.shape[0] - 1), np.asarray(c) * (S2.shape[1] - 1)], order=1) for i in range(3)], -1); c = np.linspace(.012, .988, 240); q = [tube(at2(.875 + .018 * np.sin(c * TAU * 14), c), .0022, 4, stuff=METAL, col=GOLD)]
    for i in range(28):
        s = 1 if i % 2 else -1; c0 = (i + .5) / 28; c0 = .012 + c0 * .976; r = .875 + s * .018; P = at2([r, r + s * .020, r + s * .042], [c0, c0 + .004, c0 + .010], .0105); q.append(tube(P, [[.0014, .0010], [.0050, .0016], [.0008, .0006]], 5, ref=n2[min(int(r * 33), 33), int(c0 * 104)], stuff=METAL, col=GOLD))
    q = join(q); h.hang(q, None, 1., up(1.03))
    # đai vàng, khoá hình bướm, hai dải tua
    b, p, n = h.band(bo, up(1.028), .030, .006, PLUM, ['hips', 'spine'], lift=.012, stuff=CLOTH)
    for dy in (-.017, .017): h.band(bo, up(1.028) + dy, .006, .009, GILT, ['hips', 'spine'], lift=.012, stuff=METAL)
    f = np.argmax(p[:, 2]); q = p[f] + n[f] * .012; bk = [lathe([(0, .012), (.008, .009), (.0125, 0)], 12, stuff=STONE, col=hexc('f2c35a'), glow=.18).map(rot((1, 0, 0), PI / 2) @ np.diag([.75, 1, 1.5]))]
    for s in (1, -1):
        for fo in (True, False): w_ = mothwing(.62, fo); w_.stuff[:] = METAL; w_.glow[:] = 0; w_.col[:] = GOLD if fo else GOLD * .85; w_ = w_.map(rot((1, 0, 0), -PI / 2)); w_.v[:, 2] = np.abs(w_.v[:, 0]) * -.16 + .003; w_ = w_ if s > 0 else wind(w_.flip()); bk.append(w_)
    put(h, bk, 'spine', None, q, 1.05)
    for s, L in ((1, .36), (-1, .29)):
        o = q + A(s * .016, -.018, -.002); nm = dangle(h, 'tua' + ('L' if s > 0 else 'R'), 'hips', o, (0, -L, .05), 1.2, .4, .5); P = curve([[0, 0, 0], [s * .004, -L * .4, .040], [s * .008, -L * .8, .066]], 9); put(h, [tube(P, np.tile([.0028, .0105], (9, 1)), 6, ref=A(0, 0, 1), stuff=CLOTH, col=hexc(LILAC)), lathe([(0, .008), (.009, .004), (.011, -.006), (0, -.010)], 9, stuff=METAL, col=GOLD).map(None, P[-1])] + [tube([P[-1], P[-1] + A(np.sin(i) * .006, -.030, np.cos(i) * .006), P[-1] + A(np.sin(i) * .010, -.066, np.cos(i) * .010)], [.0028, .0032, .001], 4, stuff=CLOTH, col=hexc(GILT)) for i in range(6)], nm, None, o)
    # ---- áo choàng cánh bướm: thay hình của tấm cũ bằng tấm Blender đã thả, rồi vẽ cánh
    ang = PI + U; new = sheet(S3, .005, np.stack([np.sin(ang), 0 * ang, np.cos(ang)], -1), (1., .8), stuff=CLOTH); cp.v, cp.n, cp.f, cp.uv = new.v, new.n, new.f, new.uv; N = T.size; t, u = T.ravel(), U.ravel(); x = np.abs(u); hang_ = up(1.43) - (up(.44) + bottom(u)); dep = t * hang_      # dep: mét xuống từ cổ
    c = mix(hexc('8fc9b4'), hexc('d9f0cd'), smooth(.05, .75, dep / 1.2)[:, None]); c = mix(c, hexc('f3efc9'), (.55 * np.exp(-((t - .45) / .20) ** 2))[:, None]); c *= (.94 + .10 * fbm(np.stack([u * 1.2, t, 0 * t], 1), 12))[:, None]
    band = smooth(.875, .90, t + .012 * np.sin(x * 26)); c = mix(c, hexc('a578ab'), band[:, None]); c = mix(c, hexc(GILT), (smooth(.842, .848, t + .012 * np.sin(x * 26)) * (1 - band))[:, None]); c = mix(c, hexc(PLUM), smooth(.955, .97, t)[:, None]); front = smooth(1.20, 1.25, x); c = mix(c, hexc('6d3b69'), front[:, None]); c = mix(c, hexc(PLUM), (smooth(.17, .06, t))[:, None]); cp.col[:N] = c; cp.col[N:2 * N] = mix(hexc(PLUM), hexc('8b5c93'), smooth(.4, 1, t)[:, None]); cp.col[2 * N:] = hexc(GILT); cp.glow[:N] = .05 * smooth(.2, .5, t) * (1 - band); half = 1.35
    on = lambda r, uu, l: h.on_sheet(S3, r, (np.asarray(uu) + half) / (2 * half), l)

    def lay(p, r, uu): M.add(p, w=wf(np.clip(r, 0, 1), np.asarray(uu)))      # nằm trên cánh, theo cùng xương với cánh
    for s in (1, -1):
        for u0, u1, r1 in ((.05, .12, .84), (.07, .33, .955), (.09, .50, .85), (.12, .72, .84), (.15, .92, .84), (.18, 1.10, .84)):      # gân cánh
            v = np.linspace(0, 1, 30); r = .17 + (r1 - .17) * v; uu = s * (u0 + (u1 - u0) * v ** .75); P, nn = on(r, uu, .0045); q = tube(P, np.stack([.0016 + 0 * v, .0052 * (1 - .65 * v)], 1), 5, ref=nn, stuff=METAL, col=GOLD * .95); lay(q, np.interp(q.v[:, 1], P[::-1, 1], r[::-1]), np.interp(q.v[:, 1], P[::-1, 1], uu[::-1]))
        for uc, rc, R_ in ((.30, .60, .066), (.80, .46, .080)):      # mắt cánh: vành vàng, mận, ngà, đồng tử
            hh = float(up(1.43) - (up(.44) + bottom(A(uc))[0])); wd = float(np.linalg.norm(on([rc], [uc + .05], 0)[0] - on([rc], [uc - .05], 0)[0]) / .1)
            for j, (f0, f1, cc, gl) in enumerate(((.84, 1., PLUM, 0), (.68, .84, GILT, .10), (.42, .68, 'b98cc4', .10), (.20, .42, '2a1430', 0), (0, .20, 'fff0c0', .55))):
                m = 25; th = np.linspace(0, TAU, m); rr = np.linspace(f0, f1, 3) * R_; TH, RR = np.meshgrid(th, rr); du = (np.sin(TH) * RR * (1 - .16 * np.cos(TH))) / wd; dr = -(np.cos(TH) * RR * 1.18) / hh; r = (rc + dr).ravel(); uu = (s * uc + du * s).ravel(); P, nn = on(r, uu, .0040); q = sheet(P.reshape(3, m, 3), .0012, nn.reshape(3, m, 3), stuff=FEATHER, col=hexc(cc), glow=gl, hem=False); lay(q, np.tile(r, 2), np.tile(uu, 2))
    # ---- vai choàng phủ hai vai, gấu viền vàng
    mt = h.shirt(.043, -.0, .0, 1.345, col=PLUM, amp=.35, open_neck=1.52, arms=True, tris=6000); q = last(h)[0]; sd = A(1, 1, 1); c = q.v.copy(); c[:, 0] = np.abs(c[:, 0]); al = (c - J['arm']) @ h.d; keep_ = al < .105 * k
    gap = np.abs(q.v[:, 0]) / k - (.016 + .62 * np.clip(1.475 - (q.v[:, 1] - up(0)) / k, 0, 1)); keep_ &= (q.v[:, 2] < 0) | (gap > 0); f_ = keep_[q.f].all(1); q.f = q.f[f_]; q.col = mix(hexc(PLUM), hexc('8a5689'), smooth(1.47, 1.35, (q.v[:, 1] - up(0)) / k)[:, None])
    for lp in loops(q):      # viền vàng: vuốt mượt mép cắt rồi chạy một sợi theo mép
        if len(lp) < 30: continue
        P = q.v[lp]
        for _ in range(12): P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
        near = np.unique(np.round(q.v[lp], 5), axis=0); T3 = cKDTree(q.v[lp]); d_, i_ = T3.query(q.v); on_ = d_ < 1e-5; q.v[on_] = P[i_[on_]]; w_ = q.w[lp]; tb = tube(P[::2], .0042, 6, closed=True, stuff=METAL, col=GOLD); _, n_ = cKDTree(P).query(tb.v); M.add(tb, w=w_[n_])
    # ---- cổ áo lông bướm, hở phía trước, cài bằng bướm vàng
    a = np.linspace(.62, TAU - .62, 40); P = np.stack([np.sin(a) * .146, up(1.476) / k - .030 * np.cos(a) + .004, -.020 + np.cos(a) * .118], 1) * k; P[:, 1] -= .020 * k * smooth(.3, 1., np.cos(a)); oo = unit(np.stack([np.sin(a), .75 + 0 * a, np.cos(a)], 1)); fb = ['chest', 'neck', 'claviL', 'claviR']; M.add(tube(P, np.array([.030, .046]) * (.12 + .88 * np.sin(PI * np.linspace(0, 1, 40)) ** .45)[:, None] * k, 8, ref=oo, stuff=HAIR, col=hexc('d8cbb8')), fb, eps=.04)
    with fine(1., 4, 4): n0 = len(M.parts); h.furband(P, 400, .058 * k, .0070, 'f6efe0', 'chest', 3, droop=.45, out=oo, tipcol='fffaf0'); q = last(h)[0]; q.w = sk.weigh(q, fb, .04, soft=0)
    # ---- vòng trán, trăng lưỡi liềm, râu bướm
    a = circ(48); d = ringout(48); P = h.h['clay'].hit(d * .2 + A(0, .172, 0) - A(0, .020, 0) * np.cos(a + PI)[:, None] * 1., -d, .0175); P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4; h.onhead(tube(P, np.tile([.0026, .0062], (48, 1)), 6, ref=d, closed=True, stuff=METAL, col=GOLD)); f = P[0]
    c = np.linspace(-2.0, 2.0, 17); h.onhead(tube(np.stack([np.sin(c) * .020, .014 - np.cos(c) * .019, .004 - .10 * np.abs(np.sin(c) * .020)], 1) + f, np.stack([.0042 * np.cos(c / 2.0 * 1.45) + .0006] * 2, 1), 6, stuff=METAL, col=GOLD)); h.onhead(lathe([(0, .0075), (.0050, .005), (.0072, 0)], 12, stuff=STONE, col=hexc('fff0c4'), glow=.40).map(rot((1, 0, 0), PI / 2), f + A(0, .013, .003)))
    h.onhead(lathe([(0, .006), (.0040, .001), (.0046, -.004), (0, -.013)], 9, stuff=STONE, col=hexc(LILAC), glow=.10).map(None, f + A(0, -.017, .003)))
    for g_, S in ((1, 'L'), (-1, 'R')):
        o = P[4 if g_ > 0 else -4] + A(0, .004, .001); root = hd + o * h.hk; sk.add('rau' + S, 'head', root); sk.springs.append(dict(root='rau' + S, end='rau' + S, tip=[g_ * .10, .18, -.04], stiff=3.0, drag=.35, grav=.05, r=.01, kind='lamp')); q = antenna(); q = q if g_ > 0 else wind(q.flip()); put(h, q, 'rau' + S, None, root, h.hk)
    # ---- bím tóc vắt vai trái
    P0 = hd + B * h.hk; pts = np.array([P0, [.090 * k, up(1.500), -.070 * k], [.118 * k, up(1.488), .020 * k], [.106 * k, up(1.415), .118 * k], [.098 * k, up(1.31), .152 * k], [.094 * k, up(1.20), .160 * k], [.092 * k, up(1.09), .158 * k], [.092 * k, up(.985), .166 * k]]); C_l = curve(pts, 120); q = braid(C_l, .0225 * k, 10.5); ch = sk.chain('bim', 'chest', [C_l[i] for i in (46, 64, 82, 100, 119)], .022, stiff=1.6, drag=.45, grav=.35, kind='hair')
    ti = lambda v: cKDTree(C_l).query(v)[1]; W = lambda v: (lambda i: along(sk, Part(v, np.zeros((0, 3), int), n=v), ch, np.clip((i - 46) / 73, 0, 1), 'chest') * smooth(30, 48, i)[:, None] + sk.weigh(Part(v, np.zeros((0, 3), int), n=v), 'head') * (1 - smooth(4, 26, i))[:, None] + sk.weigh(Part(v, np.zeros((0, 3), int), n=v), 'chest') * (smooth(4, 26, i) * (1 - smooth(30, 48, i)))[:, None])(ti(v).astype(float))
    M.add(q, w=W(q.v))
    for i, s in ((62, 1.), (86, .9), (108, .8)): T_ = unit(C_l[i + 1] - C_l[i - 1]); q = tube(C_l[i] + (frame(T_)[:, :2] @ np.stack([np.cos(circ(16)), np.sin(circ(16))]) * .0215 * k * s).T, np.tile([.0030, .0060], (16, 1)), 5, ref=(frame(T_)[:, :2] @ np.stack([np.cos(circ(16)), np.sin(circ(16))])).T, closed=True, stuff=METAL, col=GOLD); M.add(q, w=W(np.tile(C_l[i], (len(q.v), 1))))
    e = C_l[-1]; g = np.random.default_rng(3)
    with fine(1., 6, 5): M.add(locks(e + g.normal(size=(26, 3)) * .005 + A(0, .012, 0), A(0, -1, 0) + g.normal(size=(26, 3)) * .22, .10 * k, .0062, .5, 6, 5, (0, -1, 0), .3, .10, 5, col=hexc('7c5280'), tipcol=hexc('c9a3cf'), stuff=HAIR), ch[-1], soft=0)
    # ---- tay áo loe: mép dưới rủ dài, có hai khớp mỗi bên
    E, Hn = J['fore'], J['hand']; X = frame(h.d2, (0, 0, 1)); z = -X[:, 1] if X[2, 1] > 0 else X[:, 1]; s_ = np.cross(h.d2, z); LL = np.linalg.norm(Hn - E); o0 = E + h.d2 * LL * .34 + z * .050 * k; sk.add('tayaL', 'foreL', o0, o0 + z * .12 * k, .02); o1 = E + h.d2 * LL * .80 + z * .165 * k; sk.add('taybL', 'tayaL', o1, o1 + z * .1 * k, .02)
    m_ = A(-1, 1, 1); sk.add('tayaR', 'foreR', o0 * m_, (o0 + z * .12 * k) * m_, .02); sk.add('taybR', 'tayaR', o1 * m_, (o1 + z * .1 * k) * m_, .02); tipL = o1 + (z * .16 + h.d2 * .06) * k
    for S, mm in (('L', A(1, 1, 1)), ('R', m_)): sk.springs.append(dict(root='taya' + S, end='tayb' + S, tip=((tipL - o1) * mm).tolist(), stiff=.55, drag=.45, grav=.75, r=.02, kind='scarf'))
    for q in M.parts: q.w = np.pad(q.w, ((0, 0), (0, len(sk.names) - q.w.shape[1])))
    v = np.linspace(0, 1, 20); a = np.linspace(-PI, PI, 45); V, Q = np.meshgrid(v, a, indexing='ij'); dn = (.5 + .5 * np.cos(Q)) ** 1.5; ax = E + h.d2[None, None] * (LL * (-.10 + (.98 + .10) * V))[..., None]; r = (.050 + .016 * V + .030 * V ** 2 + .006 * np.sin(Q * 7 + 1) * V + dn * (.215 * V ** 1.7)) * k; Gs = ax + (z * np.cos(Q)[..., None] + s_ * np.sin(Q)[..., None] * (1 - .35 * dn * V)[..., None]) * r[..., None] + h.d2 * ((dn * .10 * V ** 2) * k)[..., None]; Gs += s_ * (.010 * np.sin(V * 9 + Q * 3) * dn * V)[..., None] * k
    p = sheet(Gs, .003, unit(Gs - ax), (.4, .6), stuff=CLOTH, col=hexc(IVORY)); n_ = V.size; vv = np.zeros(len(p.v)); vv[:2 * n_] = np.tile(V.ravel(), 2); vv[2 * n_:] = 1; p.col = mix(hexc(IVORY), hexc(LILAC), smooth(.35, 1., vv)[:, None]); far = np.clip((p.v - o0) @ z / (.21 * k), -1, 1); W_ = np.zeros((len(p.v), len(sk.names))); fa = smooth(-.10, .30, far); fb_ = smooth(.42, .95, far); top = smooth(.10, .0, vv) * .5; W_[:, sk.i('tayaL')] = fa * (1 - fb_); W_[:, sk.i('taybL')] = fa * fb_; W_[:, sk.i('armL')] = (1 - fa) * top; W_[:, sk.i('foreL')] = (1 - fa) * (1 - top); M.add(p, w=W_, mirror=True)
    rim = Gs[-1, :-1]; q = tube(rim, .0036, 5, closed=True, stuff=METAL, col=GOLD); far = np.clip((q.v - o0) @ z / (.21 * k), -1, 1); fa = smooth(-.10, .30, far); fb_ = smooth(.42, .95, far); W_ = np.zeros((len(q.v), len(sk.names))); W_[:, sk.i('tayaL')] = fa * (1 - fb_); W_[:, sk.i('taybL')] = fa * fb_; W_[:, sk.i('foreL')] = 1 - fa; M.add(q, w=W_, mirror=True)
    cuffroll(h, -.12, .0485, GILT, .004, .013, bone='armL', bump=.0); forearms(h, SK, n=700, r=(.0345, .0245)); h.hands(skin=SK, tris=2900)
    # ---- đèn kén và bướm
    at = sk.at('itemL'); sk.add('den', 'itemL', at); put(h, cocoon(), 'den', None, at + A(0, .012, 0), 1.12); sk.meta['lights'] = [dict(bone='den', off=[0, -.24, 0], col='ffdf9a', range=3.0, power=.5)]
    REST = [A(-.42, 1.50, .16), A(.40, 1.66, -.04), A(-.30, 1.86, -.12)]; SZ = (1.05, .90, .78)
    for i in range(3): moth(h, 'buom%d' % i, REST[i] * k, SZ[i] * 1.15)

    m = Mover(h, 0., dict(hipr=.055, shift=.024, tilt=.05, nod=.03, feet=((.0, .045), (.0, -.025)))); C = hop(h, dict(cuoi=.35))

    def fly(p, i, pos, head_, beats, t, open_=.95, pit=0.):
        q = pos * k; R = rot((0, 1, 0), head_) @ rot((1, 0, 0), pit); putbone(p, 'buom%d' % i, R, q); f = .30 + open_ * (.5 + .5 * np.sin(TAU * beats * t + i * 2.1))
        p.turn('buom%dwL' % i, 0, 0, f); p.turn('buom%dwR' % i, 0, 0, -f)

    def moths(p, t, mode, skip=()):
        for i in range(3):
            if i in skip: continue
            a = TAU * (t + i / 3.); w = .035 if mode == 'walk' else .13; c = REST[i] + A(w * np.sin(a), .045 * np.sin(2 * a + i) * (w / .13 + .2), w * .8 * np.cos(a)); hd_ = a + PI / 2 if mode != 'walk' else .15 * np.sin(a); fly(p, i, c, hd_, 3 if mode == 'walk' else 17 + i, t, pit=-.25)

    def lamp(p, at_, swing=0., side=0.): m.grip(p, 'L', at_, (.35, .05, 1), (0, 1, 0), elbow=(.25, -1, -.5)); p.face('den', eul(swing, 0, side))

    def arms(p, t, mode):
        b = .004 * wave(t, 2 if mode == 'walk' else 1); b_ = p.glob('armL')[1] / k; moths(p, t, mode)
        if mode == 'walk': lamp(p, b_ + A(.10, -.27 + b, .26 + .04 * -np.cos(TAU * t)), .12 * np.cos(TAU * t - .9), .05); m.swing(p, t, sides='R', amt=.75); return
        lamp(p, (.250, 1.150 + b, .285), .05 * wave(t, 1), .05 * wave(t, 1, .2))
        if mode == 'talk': w = wave(t, 1) * .5 + .5; m.hand(p, 'R', (-.25 - .05 * wave(t, 2), 1.08 + .12 * w, .30 + .03 * wave(t, 3)), (-.7, -.8, -.5), along=(-.25, .30 + .25 * wave(t, 2, .2), .85), palm=(.30, .85, .1), curl=.28)
        else: m.hand(p, 'R', (-.095, 1.045 + b, .235), (-.85, -.5, -.6), along=(.80, .10, .50), palm=(.1, .25, -1), curl=.42)
    common(m, C, arms, None, dict(stride=.54, lift=.07, sway=.032, width=-.025, bob=.018), wspeed=1.15, secs=5.0)

    def work(t):
        """Một con bướm đậu xuống đầu ngón tay; cô nâng nó lên ngang mặt, mỉm cười thì thầm, rồi thả nó bay về phía đèn."""
        r = pulse(t, .04, .22, .74, .92); hi = pulse(t, .30, .44, .62, .74); b = wave(t, 2); p = m.pose(); m.trunk(p, .015 * b - .03 * hi, -.10 * r, .02 * r, (-.010 * r + .015, -.010, 0), 0, -.05 * r, .045, (.03 + .10 * r - .16 * hi, -.24 * r + .10 * hi, .10 * r)); m.leg(p, 'L', 0, .045, yaw=.22); m.leg(p, 'R', 0, -.025, yaw=.30)
        lamp(p, mix(A(.250, 1.150, .285), A(.285, 1.06, .235), r), .06 * wave(t, 1), .05 * wave(t, 1, .2)); g0 = A(-.095, 1.045, .235); g1 = A(-.215, 1.255, .320); g2 = A(-.245, 1.47, .300); gl = mix(mix(g0, g1, r), g2, hi); m.hand(p, 'R', gl, (-.85, -.6, -.4), along=unit(mix(A(.80, .10, .50), A(-.05, .35, .90), r)), palm=unit(mix(A(.1, .25, -1), A(.10, .95, -.2), r)), curl=.42 - .22 * r)
        G, o = p.glob('handR'); tip_ = (o + G @ (h.d2 * A(-1, 1, 1)) * .135 * k) / k + A(0, .020, 0); a = TAU * t; free = REST[0] + A(.13 * np.sin(a), .045 * np.sin(2 * a), .104 * np.cos(a)); sit = pulse(t, .12, .30, .66, .84); fly(p, 0, mix(free, tip_, sit), mix(a + PI / 2, PI + TAU * .5, sit) if t < .5 else mix(a + PI / 2, TAU * 1.0, sit), 17 if sit < .98 else 4, t, .95 if sit < .98 else 1.05, -.25 * (1 - sit)); moths(p, t, 'idle', (0,))
        if hi > .3: p.turn('jaw', .05 * max(0, np.sin(TAU * t * 14)) * hi)
        return m.skirts(p)
    C.bake('work', work, 6.5); h.sk.meta['tall'] = 1.68; finish(h, 'lunet', C)


if __name__ == '__main__': lunet()
