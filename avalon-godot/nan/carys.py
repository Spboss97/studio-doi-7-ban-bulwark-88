"""Dì Carys: dựng từ model "Peasant Girl" của Mixamo mà chủ dự án chọn. Giữ mặt, dáng và bộ đồ của model; đổi màu (carys_mau_vai.py), tóc mới dài tới eo có xương để bay theo gió,
váy lụa hai lớp thêu gấu, khăn hông dệt sọc có tua, và nối 69 xương của model sang bộ 159 xương của game.   Tệp gốc không để trong kho này (giấy phép Mixamo): có Peasant_Girl.fbx thì chạy carys_nguon.py trước. GOC=thư mục nó ghi ra   python3 carys.py"""
from npc import *
import xuong, lang_chai as lc, trimesh
from scipy.spatial import cKDTree
from beasts import orb
GOC = os.environ.get('GOC', '/tmp/carys'); Z = np.load(GOC + '/pg.npz'); ISL = np.load(GOC + '/isl.npz')['isl']; TI = .88; VE, LUA = 16, 17
BN = {n: Z['bh'][i] * TI for i, n in enumerate(Z['bn'])}; L_ = lambda n: BN['Left' + n]
TOC, DAIHONG = (12, 23, 26, 38, 47, 48), (45, 46); MATL, MATR, MIL, MIR = 36, 32, (35, 37), (29, 31); BONG = {'L': (43, 42, 44), 'R': (28, 30, 25)}
SAM, SANG, NGON = '3a170d', '8a3b1d', 'a9552c'


class Di(Human):
    def khop(s, J):
        """Khớp đặt đúng chỗ khớp của model."""
        J['neck'] = A(0, 1.358, -.034); J['head'] = A(0, 1.425, -.016); J['clavi'] = L_('Shoulder') * A(.9, 1, 1); J['arm'] = L_('Arm') + A(.004, 0, 0); a, b = np.linalg.norm(L_('ForeArm') - L_('Arm')), np.linalg.norm(L_('Hand') - L_('ForeArm')); J['fore'] = J['arm'] + s.d * a; J['hand'] = J['fore'] + s.d2 * b
        J['thigh'], J['shin'], J['foot'], J['toe'] = L_('UpLeg'), L_('Leg'), L_('Foot'), L_('ToeBase') + A(0, .010, 0)


def pn(V, N, F, n, *xs):
    """Chia tam giác theo mặt cong PN: khối tròn lại, mép chung vẫn khít. xs: thuộc tính theo góc (F, 3, ...)."""
    P, M = V[F], N[F]; w = lambda i, j: ((P[:, j] - P[:, i]) * M[:, i]).sum(1, keepdims=True); b = {(3, 0, 0): P[:, 0], (0, 3, 0): P[:, 1], (0, 0, 3): P[:, 2]}
    for i, j in ((0, 1), (1, 0), (1, 2), (2, 1), (2, 0), (0, 2)): e = [0, 0, 0]; e[i] += 2; e[j] += 1; b[tuple(e)] = (2 * P[:, i] + P[:, j] - w(i, j) * M[:, i]) / 3
    E_ = sum(v for q, v in b.items() if max(q) == 2) / 6; C = P.mean(1); b[(1, 1, 1)] = E_ + (E_ - C) / 2; ij = [(i, j) for i in range(n + 1) for j in range(n + 1 - i)]; at = {q: m for m, q in enumerate(ij)}; B = np.array([((n - i - j) / n, i / n, j / n) for i, j in ij]); fac = {3: 1, 2: 2, 1: 1, 0: 1}
    out = np.stack([sum(v * (6 / (fac[q[0]] * fac[q[1]] * fac[q[2]]) if max(q) < 3 else 1) / (1 if max(q) != 3 else 1) * t[0] ** q[0] * t[1] ** q[1] * t[2] ** q[2] for q, v in {k_: v_ * (.5 if False else 1) for k_, v_ in b.items()}.items()) for t in B], 1)
    f = [(at[i, j], at[i + 1, j], at[i, j + 1]) for i in range(n) for j in range(n - i)] + [(at[i + 1, j], at[i + 1, j + 1], at[i, j + 1]) for i in range(n - 1) for j in range(n - 1 - i)]; m = len(ij); G = (np.arange(len(F))[:, None, None] * m + np.array(f)[None]).reshape(-1, 3); return out.reshape(-1, 3), G, [np.einsum('mk,fk...->fm...', B, x).reshape((-1,) + x.shape[2:]) for x in xs]


def bien(h):
    """Từ thế chữ T của model về thế nghỉ của bộ xương: mỗi xương của model một phép dời."""
    J, d, d2 = h.J, h.d, h.d2; F = h.sk.full.fingers(); I = np.eye(3); T = {}; b = A(.766, .643, 0); X, Y = A(1, 0, 0), A(0, 1, 0)
    R1, R2 = aim(X, Y, d, b), aim(X, Y, d2, b); q = L_('Hand'); kn = np.array([L_('Hand%s1' % n) - q for n in ('Index', 'Middle', 'Ring', 'Pinky')]); to = np.array([F['f_%s_01_' % n][0] - J['hand'] for n in ('index', 'middle', 'ring', 'pinky')]) @ R2; D = np.diag([np.clip(to[:, 0].mean() / kn[:, 0].mean(), .8, 1.15), 1, np.clip(np.ptp(to[:, 2]) / np.ptp(kn[:, 2]), .8, 1.2)]); M = {'Shoulder': (I, L_('Shoulder'), L_('Shoulder')), 'Arm': (R1, L_('Arm'), J['arm']), 'ForeArm': (R2, L_('ForeArm'), J['fore']), 'Hand': (R2 @ D, q, J['hand'])}
    for n, f in (('Index', 'f_index'), ('Middle', 'f_middle'), ('Ring', 'f_ring'), ('Pinky', 'f_pinky'), ('Thumb', 'thumb')):
        for j in (1, 2, 3): a, e = L_('Hand%s%d' % (n, j)), L_('Hand%s%d' % (n, j + 1)); a2, e2 = F['%s_%02d_' % (f, j)][:2]; u, u2 = unit(e - a), unit(e2 - a2); hint = Y if n != 'Thumb' else unit(np.cross(A(0, 0, 1), X)); s_ = np.linalg.norm(e2 - a2) / np.linalg.norm(e - a); R = aim(u, hint, u2, R2 @ hint); M['Hand%s%d' % (n, j)] = (R @ (I + (s_ - 1) * np.outer(u, u)), a, a2)
    m = np.diag([-1., 1, 1])
    for n, (R, a, a2) in M.items(): T['Left' + n] = (R, a2 - R @ a); T['Right' + n] = (m @ R @ m, m @ (a2 - R @ a))
    return T


def ten(h, n):
    """Tên xương của model sang tên trong game."""
    import ten_xuong
    if n in ('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'): return dict(Hips='hips', Spine='spine', Spine1='spine_002', Spine2='chest', Neck='neck', Head='head')[n]
    S = 'L' if n.startswith('Left') else 'R'; m = n[4 if S == 'L' else 5:]; o = dict(Shoulder='clavi', Arm='arm', ForeArm='fore', Hand='hand', UpLeg='thigh', Leg='shin', Foot='foot', ToeBase='toe', Toe_End='toe', Eye='eye')
    if m in o: return o[m] + S
    if m.startswith('Hand'): f, j = m[4:-1], min(int(m[-1]), 3); return ten_xuong.game(('thumb' if f == 'Thumb' else 'f_' + f.lower()) + '.%02d.%s' % (j, S))
    return 'hips'


def than(h):
    """Mặt, thân, áo, váy, giày, trang sức của model, thành các phần có xương của game. Trả về lưới váy và lưới cả người."""
    sk, M = h.sk, h.M; V = Z['v'] * TI; F, L = Z['t'], Z['l']; W = Z['w'] / np.maximum(Z['w'].sum(1, keepdims=True), 1e-9); T = bien(h); V2 = np.zeros_like(V); R_ = np.zeros((len(V), 3, 3))
    for i, n in enumerate(Z['names']): R, t = T.get(str(n), (np.eye(3), np.zeros(3))); V2 += W[:, i:i + 1] * (V @ R.T + t); R_ += W[:, i, None, None] * R
    key = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel(); g = np.cross(V2[F[:, 1]] - V2[F[:, 0]], V2[F[:, 2]] - V2[F[:, 0]]); nk = np.zeros((key.max() + 1, 3)); [np.add.at(nk, key[F[:, j]], g) for j in range(3)]; Ns = unit(nk)[key]; G = np.zeros((len(V), len(sk.names)))
    for i, n in enumerate(Z['names']): G[:, sk.i(ten(h, str(n)))] += W[:, i]
    nl = unit(np.einsum('fcij,fcj->fci', R_[F], Z['n'][L])); uv = Z['uv'][L] * A(1, -1) + A(0, 1); vay = None; tay = np.isin(ISL, (0, 53)); mat = np.isin(ISL, (MATL, MATR)); mi = np.isin(ISL, MIL + MIR); bong = np.isin(ISL, BONG['L'] + BONG['R']); xu = np.isin(ISL, (7, 8, 10, 11, 13, 22, 24, 33, 34, 9)); mt = np.isin(ISL, (20, 17, 21, 27)); bo = np.isin(ISL, TOC + DAIHONG); vv = ISL == 6; con = ~(tay | mat | mi | bong | xu | mt | bo | vv)

    def lay(s, n, w=None, ten_='áo', flesh=True):
        v, f, (nn, u, ww) = pn(V2, Ns, F[s], n, nl[s], uv[s], G[F[s]]); p = Part(v, f, unit(nn), stuff=VE); p.uv = u; p.col[:] = .999; p.flesh = flesh; p.lop = ten_; p.w = ww if w is None else w(p); M.parts.append(p); return p
    lay(tay, 3).spread = True; lay(con, 3); dau = lay(mt, 5)
    y = (dau.v[:, 1] - h.J['head'][1]) / h.hk; z = (dau.v[:, 2] - h.J['head'][2]) / h.hk; jw = .75 * smooth(MIENG + .004, MIENG - .008, y) * smooth(.02, .055, z) * smooth(-.05, -.02, y) * dau.w[:, sk.i('head')]; dau.w[:, sk.i('jaw')] += jw; dau.w[:, sk.i('head')] -= jw
    one = lambda b: lambda p: np.eye(len(sk.names))[np.full(len(p.v), sk.i(b))]
    for i, S in ((MATL, 'L'), (MATR, 'R')): c = V2[np.unique(F[ISL == i])]; e = (c.min(0) + c.max(0)) / 2; sk.pos[sk.i('eye' + S)] = e.copy(); sk.pos[sk.i('lid' + S)] = e.copy(); lay(ISL == i, 4, one('eye' + S), 'da').spread = True; lay(np.isin(ISL, (MIL if S == 'L' else MIR)[:1]), 3, one('lid' + S), 'da').spread = True; lay(np.isin(ISL, (MIL if S == 'L' else MIR)[1:]), 3, one('head'), 'da').spread = True
    for S in 'LR': c = V2[np.unique(F[np.isin(ISL, BONG[S])])]; o = A(c[:, 0].mean(), c[:, 1].max(), c[:, 2].mean()); nm = dangle(h, 'tai' + S, 'head', o, (0, -.08, 0), 1.2, .35, .7); G = np.pad(G, ((0, 0), (0, 1))); lay(np.isin(ISL, BONG[S]), 3, one(nm)).spread = True
    cu = lay(vv, 4); M.parts.pop(); tc = trimesh.Trimesh(cu.v, cu.f, process=False); vay, tv = vay_lua(h, tc); G = np.pad(G, ((0, 0), (0, len(sk.names) - G.shape[1]))); tr = cKDTree(vay.v)
    full = join([Part(e.v, e.f, e.n) for e in M.parts]); q = lay(xu, 2); M.parts.pop(); q.lb = np.repeat(ISL[xu], len(q.v) // xu.sum()); h.xu = q; return vay, tv, full


MIENG = .036


def ban_kinh(tm, a, y):
    """Bán kính mặt ngoài của lưới ở góc a, độ cao y."""
    a, y = np.broadcast_arrays(np.asarray(a, float), np.asarray(y, float)); d = np.stack([np.sin(a), 0 * a, np.cos(a)], -1).reshape(-1, 3); o = d * .8 + np.stack([0 * y, y, 0 * y], -1).reshape(-1, 3); l, i, _ = tm.ray.intersects_location(o, -d, multiple_hits=False); r = np.full(len(d), np.nan); r[i] = np.linalg.norm(l[:, [0, 2]], axis=1); r[~np.isfinite(r)] = np.nanmedian(r); return r.reshape(a.shape)


def vay_lua(h, tc):
    """Váy lụa hai lớp thả bằng Blender: lớp trong xanh biển sâu nhiều nếp, gấu thêu sóng vàng; lớp ngoài xanh nước nhạt vén xéo, viền dây vàng, đính hạt ngọc trai."""
    from vai import drape
    a = np.linspace(PI, PI + TAU, 133); Q = a % TAU; y0 = 1.100; R0 = ndimage.gaussian_filter1d(ban_kinh(tc, a, 0 * a + 1.090), 2, mode='wrap') + .002

    def pleats(y1, n, flare, amp, lift, seed, hem=0.):
        T, q = np.meshgrid(np.linspace(0, 1, 40), a, indexing='ij'); ph = np.random.default_rng(seed).random(4) * TAU; f = np.sin(q * n + ph[0] + .7 * np.sin(q * 2 + ph[1])) + .35 * np.sin(q * (n * 2 + 1) + ph[2]); R = R0[None] + lift + flare * T ** .72 + amp * f * smooth(0, .4, T) * (.35 + .65 * T); return np.stack([np.sin(q) * R, y0 + (y1 - y0) * T + hem * T, np.cos(q) * R], -1)
    ven = .085 + .250 * np.exp(-(((Q - .55 + PI) % TAU - PI) / .62) ** 2) + .020 * np.sin(Q * 6)      # chỗ vén cao phía trước bên trái
    g1, g2 = pleats(.040, 17, .185, .036, .000, 3), pleats(.120, 13, .205, .036, .016, 8, ven); pin = np.zeros(g1.shape[:2]); pin[0] = 1; pin[1] = .7
    py = np.r_[np.linspace(1.12, .72, 12), np.linspace(.66, .06, 9)]; q = circ(48); pr = np.stack([ban_kinh(tc, q, 0 * q + min(y, 1.095)) * (.955 if y > .7 else 1) for y in py]); pr[12:] = np.minimum(pr[12:], np.linspace(.200, .215, 9)[:, None]); pv = np.stack([np.sin(q)[None] * pr, np.repeat(py[:, None], 48, 1), np.cos(q)[None] * pr], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(len(py) - 1), np.arange(48), indexing='ij'); n0 = (i * 48 + j).ravel(); n1 = (i * 48 + (j + 1) % 48).ravel(); pf = np.concatenate([np.stack([n0, n0 + 48, n1], 1), np.stack([n1, n0 + 48, n1 + 48], 1)])
    S1, S2 = drape('carys', [dict(g=g1, pin=pin, closed=True, frames=55, bend=.12, stiff=14.), dict(g=g2, pin=pin, closed=True, frames=55, bend=.12, stiff=14.)], (pv, pf)); out = []
    for lop, (S_, y1) in enumerate(((S1, .030 + .004 * np.sin(Q * 9)), (S2, .115 + ven))):
        e = (y0 - y1) / (y0 - S_[-1, :, 1]); S_ = S_[:, :-1].copy(); S_[2:] = ndimage.gaussian_filter(S_, (3.2, 1.1, 0), mode=('nearest', 'wrap', 'nearest'))[2:]; S_ = np.concatenate([S_, S_[:, :1]], 1); e = (y0 - y1) / (y0 - S_[-1, :, 1]); S_[..., 1] = y0 - (y0 - S_[..., 1]) * e; nr, nc = (50, 330) if lop == 0 else (46, 330); tr_ = np.linspace(0, 1, nr) ** .80 * 39; tc_ = np.linspace(0, 132, nc + 1); w = np.concatenate([S_[:, -7:-1], S_, S_[:, 1:7]], 1); G = np.stack([ndimage.map_coordinates(w[..., m], np.meshgrid(tr_, tc_ + 6, indexing='ij'), order=3, mode='nearest') for m in range(3)], -1); G[:, -1] = G[:, 0]
        du, dv = np.gradient(G, axis=0), np.gradient(np.concatenate([G[:, -3:-1], G, G[:, 1:3]], 1), axis=1)[:, 2:-2]; n = unit(np.cross(du, dv)); n = n * np.sign((n * G * A(1, 0, 1)).sum()); T, U = np.meshgrid(tr_ / 39, tc_ / 132, indexing='ij'); i, j = np.meshgrid(np.arange(nr - 1), np.arange(nc), indexing='ij'); m = (i * (nc + 1) + j).ravel(); f = np.concatenate([np.stack([m, m + 1, m + nc + 1], 1), np.stack([m + 1, m + nc + 2, m + nc + 1], 1)]); V = G.reshape(-1, 3); N_ = n.reshape(-1, 3)
        if (np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]) * N_[f[:, 0]]).sum() > 0: f = f[:, ::-1]      # chiều mặt như các phần khác
        p = wind(Part(V, f, N_, stuff=LUA)); t, u = T.ravel(), U.ravel(); cao = V[:, 1] - np.repeat(G[-1:, :, 1], nr, 0).ravel(); p.uv = np.stack([u * 2.2, V[:, 1]], 1); vang, nga = hexc('d2a655'), hexc('ece2c4'); L_ = lambda lo, hi, s=.0025: (smooth(lo - s, lo + s, cao) * smooth(hi + s, hi - s, cao))[:, None]
        if lop == 0:
            c = mix(hexc('2b6580'), hexc('173c55'), smooth(.1, 1., t)[:, None]); c = mix(c, vang, L_(.004, .014)); c = mix(c, vang, L_(.128, .134)); x = u * 30; song = .052 + .026 * np.abs(np.sin(PI * x)) ** .8; c = mix(c, vang, np.exp(-((cao - song) / .0034) ** 2)[:, None]); c = mix(c, nga, np.exp(-((cao - song - .012) / .0026) ** 2)[:, None] * .9); c = mix(c, vang, np.exp(-(np.hypot((x % 1 - .5) * .050, cao - .046) / .0070) ** 4)[:, None]); d = np.hypot(((x + .5) % 1 - .5) * .050, cao - .106); c = mix(c, nga, (np.exp(-((d - .0095) / .0022) ** 2))[:, None])
        else:
            c = mix(hexc('5da2ae'), hexc('3f8497'), smooth(.0, .9, t)[:, None]); c = mix(c, nga, L_(.018, .024)); x = u * 44; la = np.abs((x % 1) - .5) * .040; c = mix(c, nga, (np.exp(-(np.abs(la - .0075 * np.cos(np.clip((cao - .046) / .016, -1, 1) * PI / 2)) / .0022) ** 2) * (np.abs(cao - .046) < .016))[:, None]); y_ = V[:, 1]; hang = np.floor(y_ / .070); cx = (u * 22 + .5 * (hang % 2)) % 1 - .5; cy = (y_ / .070) % 1 - .5; d = np.hypot(cx * .055, cy * .070); c = mix(c, hexc('b9dcd6'), (.75 * smooth(.0065, .0035, d) * smooth(.09, .12, cao))[:, None])
        p.col = c * (.95 + .10 * fbm(p.v, 7)[:, None]); h.hang(p, None, 1., y0); p.spread = True; p.flesh = True; p.lop = 'áo'; out.append(p); E = G[-1, :-1]; q = [tube(E, .0032, 6, closed=True, stuff=METAL if lop else LUA, col=vang)]
        if lop: s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[-1], axis=0), axis=1))]; q += [orb(tuple(np.array([np.interp(d, s, G[-1][:, m]) for m in range(3)]) - A(0, .0062, 0)), .0050, 7, stuff=BONE, col=hexc('f2ebdc')) for d in np.arange(0, s[-1] - .01, .030)]
        q = join(q); h.M.add(q, w=p.w[cKDTree(p.v).query(q.v)[1]]); q.spread = True
    for s in h.sk.springs:
        if s['root'].startswith('sk'): s.update(stiff=1.7, drag=.42)      # lụa mềm hơn vải thô
    al = join([Part(e.v, e.f, e.n) for e in out]); return out[1], trimesh.Trimesh(al.v, al.f, process=False)


def khan_hong(h, vay, tm, xs=0.):
    """Khăn choàng dệt quấn hông: nền đỏ đất, sọc ngà và vàng, mép xéo, tua rủ; thắt nút bên hông trái, hai đuôi có khớp đung đưa."""
    M, sk = h.M, h.sk; nr, nc = 38, 210; a = np.linspace(0, TAU, nc + 1); g = np.random.default_rng(4); A0 = 1.02; w = (a - A0 + PI) % TAU - PI      # A0: góc nút, đếm từ trước sang trái
    lo = .800 - .175 * np.exp(-((w + 1.55) / .95) ** 2) - .115 * np.exp(-((w - 1.75) / .85) ** 2) + .120 * np.exp(-(w / .42) ** 2); hi = 1.108 + .010 * np.cos(a) - .016 * np.exp(-(w / .3) ** 2); t = np.linspace(0, 1, nr)[:, None]; Y = hi + (lo - hi) * t; D = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); O = np.stack([0 * Y, Y, 0 * Y], -1); D_ = np.broadcast_to(D, O.shape)
    r = ban_kinh(tm, np.broadcast_to(a, Y.shape), Y); r = np.maximum.accumulate(r, 0); r[:, -1] = r[:, 0]; r = ndimage.gaussian_filter(r, (2, 2.5), mode=('nearest', 'wrap'))
    ph = Y * 78 + 1.9 * np.abs(w) * np.sign(w) * 0 + np.abs(w) * 2.6 + .5 * np.sin(a * 3); gap = np.abs(np.sin(ph * .5)) ** .7; R = r + .009 + .0095 * gap * smooth(0, .12, t) * (1 - .55 * t) + .010 * np.exp(-(w / .22) ** 2) * (1 - t); P = O * 1. + D_ * R[..., None]
    ii = np.minimum((np.arange(nr * (nc + 1)) % (nc + 1)), nc); s = sheet(P, .0050, D_, (1, 1), stuff=CLOTH); n = nr * (nc + 1); tt = np.zeros(len(s.v)); tt[:2 * n] = np.tile(np.repeat(t[:, 0], nc + 1), 2); tt[2 * n:] = np.where(np.abs(s.v[2 * n:, 1] - 1.10) < .03, 0, 1); an = np.arctan2(s.v[:, 0], s.v[:, 2]); s.col = det(tt, an) * (.86 + .22 * fbm(s.v, 24)[:, None]); lc.weave_uv(s, (0, 0, 0), .16); tr = cKDTree(vay.v); wx = lambda v: vay.w[tr.query(v)[1]]; M.add(s, w=wx(s.v)); s.flesh = True; s.spread = True; s.lop = 'áo'; day_xu(h, vay, s)
    E = P[-1]; s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; q = []
    for d in np.arange(0, s_[-1], .0062):
        o = A(*[np.interp(d, s_, E[:, m]) for m in range(3)]); u = unit(o * A(1, 0, 1)); L = g.uniform(.050, .066); m = np.linspace(0, 1, 5)[:, None]; ln = o + A(0, -1, 0) * L * m + u * (.006 * m + .002) + g.normal(size=3) * .004 * m ** 2; q.append(tube(ln, .0016 * (1 - .3 * m[:, 0]), 4, stuff=CLOTH, col=hexc(('d8c79a', 'a8472a', 'c99a45')[int(d / .031) % 3]) * g.uniform(.85, 1.1)))
    q = join(q); M.add(q, w=wx(q.v)); q.spread = True
    u = A(np.sin(A0), 0, np.cos(A0)); c = P[4, int(A0 / TAU * nc)] + u * .012; tx = unit(np.cross(A(0, 1, 0), u)); k_ = [tube(c + np.stack([np.sin(b_) * .020, np.cos(b_) * .026, .010 * np.cos(b_ * 2)], 1) @ np.stack([tx, A(0, 1, 0), u]), .0115, 10, closed=True, stuff=CLOTH, col=hexc('9c4128')) for b_ in (circ(18),)] + [lathe([(0, .018), (.014, .013), (.018, 0), (.014, -.013), (0, -.018)], 14, stuff=CLOTH, col=hexc('b9582f')).map(None, c + u * .006)]; k_ = join(k_); M.add(k_, 'hips'); k_.spread = True
    for m_, (sd, L) in enumerate(((1, .36), (-1, .29))):      # hai đuôi khăn
        t = np.linspace(0, 1, 26); ln = c + u * (.012 + .012 * m_) + tx * sd * (.012 + .055 * t ** .8)[:, None] + A(0, -1, 0) * (L * t)[:, None]; rr = np.hypot(ln[:, 0], ln[:, 2]); l, i, _ = tm.ray.intersects_location(ln * A(1, 1, 1) + unit(ln * A(1, 0, 1)) * .3, -unit(ln * A(1, 0, 1)), multiple_hits=False); mt = rr.copy(); mt[i] = np.linalg.norm(l[:, [0, 2]], axis=1) + .026 + .010 * m_; rr = ndimage.gaussian_filter1d(np.maximum(rr, mt), 2, mode='nearest'); ln = unit(ln * A(1, 0, 1)) * rr[:, None] + A(0, 1, 0) * ln[:, 1:2]
        ch = h.sk.chain('duoi%d' % m_, 'hips', [ln[0], ln[9], ln[17], ln[25]], .012, stiff=1.6, drag=.45, grav=.6, kind='skirt'); v = np.linspace(-1, 1, 15); wd = .014 + .040 * smooth(0, .5, t); n_ = unit(ln * A(1, 0, 1)); sd_ = unit(np.cross(A(0, 1, 0), n_)); G = ln[:, None] + sd_[:, None] * (v[None, :, None] * wd[:, None, None]) + n_[:, None] * (.0075 * np.sin(v[None] * 7 + t[:, None] * 2) * smooth(0, .15, t)[:, None])[..., None]; s = sheet(G, .0040, n_[:, None] + 0 * G, (1, 1), stuff=CLOTH); T = np.r_[np.tile(np.repeat(t, 15), 2)]; T = np.r_[T, np.interp(-s.v[len(T):, 1], -ln[:, 1], t)]; s.col = det(T, np.r_[np.tile(np.tile(v * .3, 26), 2), 0 * T[2 * 26 * 15:]]) * (.88 + .2 * fbm(s.v, 24)[:, None]); lc.weave_uv(s, (0, 0, 0), .16); M.add(s, w=along(h.sk, s, ch, T, 'hips')); s.spread = True; s.flesh = True; s.lop = 'áo'
        e = np.repeat(G[-1], 2, 0) + g.normal(size=(30, 3)) * .0015; f = join([tube(o + A(0, -1, 0) * (.055 * np.linspace(0, 1, 4))[:, None] + g.normal(size=3) * .006 * np.linspace(0, 1, 4)[:, None] ** 2, .0015, 4, stuff=CLOTH, col=hexc(('d8c79a', 'a8472a', 'c99a45')[j // 4 % 3])) for j, o in enumerate(e)]); M.add(f, ch[-1]); f.spread = True


def day_xu(h, vay, kh):
    """Dây xu của model, kéo cho đủ một vòng hông, hai đầu về nút khăn, nằm sát lên khăn mới."""
    q = h.xu; al = join([Part(e.v, e.f, e.n) for e in (vay, kh)]); m = trimesh.Trimesh(al.v, al.f, process=False); a = np.arctan2(q.v[:, 0], q.v[:, 2]); a = np.where(a > .6, a - TAU, a); r = np.hypot(q.v[:, 0], q.v[:, 2]); an = np.arctan2(q.n[:, 0], q.n[:, 2]); nr = np.hypot(q.n[:, 0], q.n[:, 2]); y = q.v[:, 1].copy()
    ca, cr, cy = a.copy(), r.copy(), y.copy()
    for i in np.unique(q.lb):
        s = q.lb == i
        if i == 9:
            for w, o in ((a, ca), (r, cr), (y, cy)): b = np.linspace(a[s].min(), a[s].max(), 40); g = np.exp(-((a[s][:, None] - b) / .06) ** 2); o[s] = np.interp(a[s], b, (g * w[s][:, None]).sum(0) / g.sum(0))
        else: ca[s], cr[s], cy[s] = a[s].mean(), r[s].mean(), y[s].mean()
    lo, hi = a.min(), a.max(); na = .86 - 5.98 * (hi - ca) / (hi - lo); R = ban_kinh(m, na, cy); a2 = na + (a - ca) * (cr / R); r2 = R + (r - cr) + np.where(q.lb == 9, .007, .009); q.v = np.stack([np.sin(a2) * r2, y, np.cos(a2) * r2], 1); an = an - a + a2; q.n = np.stack([np.sin(an) * nr, q.n[:, 1], np.cos(an) * nr], 1); q.col[:] = 1.35; q = wind(q); h.M.add(q, w=vay.w[cKDTree(vay.v).query(q.v)[1]]); q.spread = True


def det(t, a):
    """Hoa văn dệt: sọc ngang ngà, vàng, chàm và một dải hình thoi. t: 0 trên, 1 mép dưới; a: góc."""
    red, ivory, gold, navy = [hexc(c) for c in ('97402a', 'd9caa0', 'c2923f', '27404f')]; c = np.tile(red, (len(t), 1)); band = lambda lo, hi: (smooth(lo - .006, lo + .006, t) * smooth(hi + .006, hi - .006, t))[:, None]
    for lo, hi, q in ((.10, .13, gold), (.24, .30, ivory), (.30, .33, navy), (.47, .50, gold), (.58, .80, navy), (.565, .58, ivory), (.80, .815, ivory), (.89, .93, gold), (.965, 1.1, ivory)): c = mix(c, q, band(lo, hi))
    z = np.abs((a * 7 / PI * 1.6) % 1 - .5) * 2 + np.abs(t - .69) / .095; c = mix(c, ivory, (smooth(1.0, .90, z) * smooth(.60, .70, z))[:, None]); return mix(c, gold, smooth(.42, .34, z)[:, None])


def mai_toc(h, body, seed=5):
    """Tóc nâu đỏ dài tới eo, lượn sóng: 13 chuỗi xương quanh gáy và hai bên; sợi nằm giữa hai chuỗi thì theo cả hai. Bốn lọn vắt ra trước vai, hai lọn ngắn ôm má."""
    g = np.random.default_rng(seed); sk, M = h.sk, h.M; C = lc.C_; O = A(0, 1.592, -.006); RR = A(.098, .112, .116); hh = h.J['head']
    cap = Clay(O - RR - .03, O + RR + .03, .005); cap.ball(O, RR - .004, 0); p = cap.part(4000, stuff=HAIR); y, z = p.v[:, 1] - O[1], p.v[:, 2] - O[2]; keep = (z < .035 + .25 * y) & (y > -.075 - .1 * (z < -.02)); p.f = p.f[keep[p.f].all(1)]; p.col[:] = C(SAM) * .9; M.add(p, 'head'); p.spread = True

    def day(phi):      # một đường tóc: từ đỉnh, ôm sọ, rồi buông tới eo
        a, s = abs(phi), np.sign(phi) or 1.; u = np.linspace(0, 1, 16)[:, None]; e = A(np.sin(a) * s, 0, -np.cos(a)); th0, th1 = .30, 1.52; th = th0 + (th1 - th0) * u; P0 = O + (np.cos(th) * A(0, 1, 0) + np.sin(th) * e + .30 * np.exp(-(u / .25) ** 2) * A(0, 0, .55)) * (RR + .001 + .020 * smooth(.72, 1.15, th) * np.sin(PI * np.clip(u * .9, 0, 1)))
        q = P0[-1]; front = smooth(1.35, 1.55, a); v = np.linspace(0, 1, 26)[1:, None]; yb = 1.060 + .045 * np.cos(phi * 3) + .05 * front; y_ = q[1] + (yb - q[1]) * v; x_ = mix(q[0] * (1 - .10 * smooth(0, .3, v)) * (1 + .10 * v), s * (.088 - .004 * v), front * smooth(0, .25, v)); z_ = mix(q[2] - .030 * smooth(0, .35, v) + .030 * v ** 2, .030 + .125 * smooth(.05, .42, v), front * smooth(0, .35, v)); return np.concatenate([P0, np.concatenate([x_, y_, z_], 1)])
    PH = np.array([-1.95, -1.62, -1.25, -.95, -.65, -.32, 0, .32, .65, .95, 1.25, 1.62, 1.95]); AX = []; N0 = 13      # điểm N0: chỗ rời sọ
    body = Part(body.v[body.v[:, 1] < 1.44], np.zeros((0, 3), int), body.n[body.v[:, 1] < 1.44]); bt = cKDTree(body.v)
    for i, ph in enumerate(PH):
        X = day(ph)
        for _ in range(4):      # không chui vào vai, tay áo, lưng
            Y = X[N0:]; f = bt.query(Y)[1]; n = body.n[f]; sd = ((Y - body.v[f]) * n).sum(1); X[N0:] = Y + n * np.maximum(.020 - sd, 0)[:, None] * smooth(0, 3, np.arange(len(Y)))[:, None]; e_ = smooth(6, 12, np.arange(len(X)))[:, None]; X = X * (1 - e_) + ndimage.gaussian_filter1d(X, 2.4, axis=0, mode='nearest') * e_; er = np.linalg.norm((X - O) / (RR + .008), axis=1); X = np.where(((X[:, 1] > O[1] - .11) & (er < 1))[:, None], O + (X - O) / np.maximum(er, .2)[:, None], X)
        AX.append(X)
    AX = np.array(AX); AX[:, 8:] = ndimage.gaussian_filter1d(AX, .8, axis=0, mode='nearest')[:, 8:]; K = AX.shape[1]; kn = [N0, 19, 25, 31, 36, K - 1]; B = []
    for i in range(len(PH)): B.append(sk.chain('toc%02d' % i, 'head', [AX[i, j] for j in kn], .012, stiff=.55, drag=.32, grav=.42, kind='hair'))
    n_ = len(sk.names); hd = sk.i('head'); id_ = np.array([[sk.i(b) for b in q] for q in B]); tt = np.arange(K); seg = np.interp(tt, kn, np.arange(len(kn))); out, WW = [], []; wave_ = lambda f, a, q: a * smooth(N0 - 3, N0 + 12, tt) * np.sin(tt * f + q)
    for lay, (N, wd) in enumerate(((380, .0088), (480, .0060), (380, .0030))):
        for _ in range(N):
            x = g.uniform(0, len(PH) - 1.001); clump = np.round(x * 2.2) / 2.2; i = int(x); fr = x - i; P = AX[i] * (1 - fr) + AX[i + 1] * fr; Pc = AX[int(min(clump, len(PH) - 1.001))]; o = unit(P - np.array([0, 0, 0.]) * 0 - np.c_[0 * tt, P[:, 1], np.full(K, -.01)]); sd = unit(np.cross(A(0, 1, 0), o)); r = (.003 + .010 * lay / 2 * g.random() + .008 * g.random()) * smooth(5, 10, tt); fq = .42 + .05 * np.sin(clump * 5); pz = clump * 7.
            P = P + o * (r + .012 * smooth(N0, N0 + 8, tt) * (g.random() - .25) + wave_(fq, .0110, pz))[:, None] + sd * (wave_(fq, .0165, pz + 1.4) + g.normal() * .008 * smooth(3, 20, tt) - .020 * (x - clump) * smooth(N0 + 4, K, tt))[:, None]; m = K - int(g.integers(0, 9)) if lay else K - int(g.integers(0, 5)); ch_ = np.linspace(0, m - 1, 29); P = ndimage.map_coordinates(P, np.meshgrid(ch_, np.arange(3), indexing='ij'), order=3, mode='nearest'); o = unit(np.stack([np.interp(ch_, tt, o[:, e]) for e in range(3)], 1)); m = 29; T = np.linspace(0, 1, m); W_ = wd * g.uniform(.6, 1.3) * (.45 + .55 * smooth(0, .15, T)) * (1 - .88 * T ** 5); c = mix(C(SAM), C(SANG), .10 + .90 * g.random() ** 1.3) * g.uniform(.85, 1.12); c = mix(np.tile(c, (m, 1)), np.tile(C(NGON), (m, 1)), (.45 * smooth(.6, 1, T))[:, None]); q = lc.ribbon(P, W_, o[:m], np.repeat(c, 3, 0) * np.tile([.82, 1.05, .82], m)[:, None], int(g.integers(1e6)))
            W = np.zeros((m, n_)); sg = np.interp(ch_, tt, seg); j = np.clip(sg, 0, len(kn) - 2 + .999); j0 = np.clip((j - .5), 0, len(kn) - 2); a0 = np.minimum(j0.astype(int), len(kn) - 3); fa = np.clip(j0 - a0, 0, 1); top = smooth(N0 + 3, N0 - 1, ch_)
            for b, bw in ((i, 1 - smooth(.2, .8, fr)), (i + 1, smooth(.2, .8, fr))): np.add.at(W, (np.arange(m), id_[b, a0]), bw * (1 - fa) * (1 - top)); np.add.at(W, (np.arange(m), id_[b, a0 + 1]), bw * fa * (1 - top))
            W[:, hd] += top; out.append(q); WW.append(np.repeat(W, len(q.v) // m, 0))
    q = join(out); M.add(q, w=np.concatenate(WW)); q.spread = True
    # khăn đầu kéo ra sau gáy: chân tóc nằm dưới khăn, tóc đổ ra từ mép khăn. Dùng lại đúng mảng hoa văn của khăn trong tấm vẽ.
    nr, nc = 26, 96; ph = np.linspace(PI, PI + TAU, nc + 1); bk = smooth(1.15, 2.2, np.abs((ph + PI) % TAU - PI)); T = np.linspace(.02, 1, nr)[:, None]; mep = np.array([(-PI, 1.08, 1.22), (-2.2, 1.08, 1.20), (-1.44, 1.34, 1.088), (-1.22, 1.30, 1.092), (-.94, 1.14, 1.091), (-.62, .96, 1.183), (-.29, .88, 1.245), (.10, .88, 1.24), (.38, .89, 1.207), (.53, .93, 1.19), (.68, 1.06, 1.125), (.87, 1.02, 1.12), (1.14, 1.15, 1.072), (1.33, 1.34, 1.047), (2.2, 1.08, 1.20), (PI, 1.08, 1.22)]); pw = (ph + PI) % TAU - PI      # mép khăn của model: góc, độ dốc, bán kính
    ee, er = [ndimage.gaussian_filter1d(np.interp(pw, mep[:, 0], mep[:, e])[:-1], .8, mode='wrap') for e in (1, 2)]; ee, er = np.r_[ee, ee[0]], np.r_[er, er[0]]; tm = ee + .12 * (1 - bk) + .02 * np.sin(ph * 5) * bk; th = T * tm; s_ = smooth(.30, .92, T); ra = 1.12 * (1 - s_) + (er - .022 * (1 - bk)) * s_ + .02 * np.sin(ph * 9 + 5 * T) * T * bk; P = O + A(0, 0, .010) + np.stack([np.sin(th) * np.sin(ph), np.cos(th), np.sin(th) * np.cos(ph)], -1) * RR * ra[..., None]; s = sheet(P, .004, unit(P - O), (1, 1), stuff=VE); s.col[:] = (.80, .86, .95)
    q_ = s.v - O; tri = lambda x: np.abs((x % 2) - 1); s.uv = np.stack([(425 + 105 * tri(q_[:, 0] / .085 + .4)) / 1024, (30 + 52 * tri((q_[:, 2] + .5 * q_[:, 1]) / .055)) / 1024], 1); M.add(s, 'head'); s.spread = True; s.flesh = True
    for s in (1, -1):      # lọn ngắn ôm má, ló ra dưới khăn
        t = np.linspace(0, 1, 26); L = .200 if s > 0 else .165; ax = A(s * .078, 1.610, .062) + np.stack([s * (.014 * np.sin(t * PI * .9) + .006 * np.sin(t * 9)), -L * t, .012 * np.sin(t * 7) - .010 * t], 1); ch = sk.chain('mai' + 'LR'[s < 0], 'head', [ax[0], ax[8], ax[16], ax[25]], .006, stiff=.8, drag=.34, grav=.35, kind='hair'); qs = []
        for _ in range(120): b = g.uniform(0, TAU); tw = b + 2.4 * t; rr = .0095 * g.random() ** .5 * (.35 + .85 * np.sin(PI * np.clip(t * .75 + .1, 0, 1))); nn = np.stack([np.cos(tw), 0 * t + .1, np.sin(tw)], 1); m = int(26 * g.uniform(.6, 1)); qs.append(lc.ribbon((ax + nn * rr[:, None])[:m], .0011 * g.uniform(.5, 1.5) * (1 - .85 * np.linspace(0, 1, m) ** 2.5), nn[:m], np.repeat(mix(C(SAM), C(SANG), .15 + .85 * g.random()) * np.ones((m, 1)), 3, 0), int(g.integers(1e6))))
        q = join(qs); i_ = cKDTree(ax).query(q.v)[1] / 25.; M.add(q, w=along(sk, q, ch, i_, 'head')); q.spread = True


def carys():
    import carys_than as ct
    k0 = 1.73 / 1.78; h = Di(1.73, fem=1., headk=1.10 / ((.94 + .06 * k0) * .965), wide=.86, limb=.92, bust=.0, leg=1.02, seed=611); k, J, sk, M = h.k, h.J, h.sk, h.M
    with fine(1.): h.head(dict(), 'c08a62', 3000)
    M.parts.clear(); vay, tv, tm = than(h); khan_hong(h, vay, tv); mai_toc(h, tm)
    m = Mover(h, 0., dict(hipr=.050, shift=.026, tilt=.050, feet=((.0, .05), (.0, -.03)))); xuong.them(h); h.softly = lambda p, ao, was=h.softly: ct.diu_bong(h, p, was(p, ao)); fc, wv = xuong.face, wave; half = lambda p, s: (fc(p, smile=.22 * s, squint=.10), p)[1]

    def noi(p, t): fc(p, smile=.18 + .10 * wv(t, 1), up=.35 * max(0, wv(t, 3, .1)) ** 2, squint=.10); xuong.lips(p, t, 9)
    C = xuong.Clips(sk, {'idle': lambda p, t: half(p, 1 + .25 * wv(t, 1)), 'talk': noi, 'walk': lambda p, t: half(p, .8), 'run': lambda p, t: fc(p, squint=.2), 'work': lambda p, t: fc(p, smile=.10, squint=.20)})

    def arms(p, t, mode):
        b = .004 * wave(t, 1)
        if mode in ('walk', 'run'): m.swing(p, t, 1. if mode == 'run' else 0.); return
        if mode == 'talk': w = wave(t, 1) * .5 + .5; m.hand(p, 'R', A(-(.25 + .04 * wave(t, 2)), 1.02 + .12 * w, .30 + .03 * wave(t, 3)), (-.7, -.7, -.6), along=(-.35, .25 + .3 * wave(t, 2, .2), .8), palm=(.35, .8, .1), curl=.28)
        else: m.hand(p, 'R', p.glob('armR')[1] / k + A(-.135, -.415 + b, .070), curl=.40)
        m.hand(p, 'L', A(.225, 1.115 + b, .070), (1., -.05, -.55), along=(-.75, -.35, .35), palm=(-.35, -.75, -.4), curl=.55)      # tay chống hông
    common(m, C, arms, None, dict(stride=.56, lift=.075, sway=.026, width=-.010, bob=.022), dict(speed=3.6, stride=.80), wspeed=1.25, secs=5.0)

    def may(t):
        """Đứng khâu buồm: tay trái giữ mép vải, tay phải đâm kim, rút chỉ lên cao, ba mũi rồi vuốt đường may."""
        u = np.clip(t / .78, 0, 1) * 3; s = u % 1. if t < .78 else 0.; dn, pull_ = pulse(s, .0, .16, .24, .36), pulse(s, .34, .62, .72, .98); end = pulse(t, .79, .84, .94, .99); b = wave(t, 2); p = m.pose(); m.trunk(p, .10 + .010 * b + .02 * dn, -.03 * pull_, -.01, (.012, -.012, 0), .03, 0, .03, (.30 - .10 * pull_ - .05 * end, .05 - .16 * pull_, .03)); m.leg(p, 'L', 0, .05, yaw=.22); m.leg(p, 'R', 0, -.04, yaw=.30)
        m.hand(p, 'L', A(.075 + .02 * end, 1.050 + .004 * b, .330), (1., -.45, -.5), along=(-.62, .12, .70), palm=(-.25, .85, .30), curl=.50); R_ = mix(A(-.060, 1.080, .345), A(-.235, 1.260, .310), pull_) + A(0, -.022, 0) * dn; R_ = mix(R_, A(-.02 + .10 * np.sin(TAU * t * 9) * end, 1.080, .335), end); m.hand(p, 'R', R_, (-.95, -.45, -.5), along=unit(mix(A(.62, -.25, .62), A(.35, .35, .75), pull_)), palm=unit(mix(A(.35, -.75, -.25), A(.75, -.45, .1), pull_)), curl=mix(.72, .85, pull_)); return m.skirts(p)
    C.bake('work', may, 7.0); sk.meta.update(tall=1.73, face_map='carys_vai.png', face_bump='carys_go.png'); finish(h, 'carys', C)


if __name__ == '__main__': carys()
