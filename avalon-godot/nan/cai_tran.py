"""Cơ thể của Cai, chưa mặc áo giáp: một lớp da liền từ cổ xuống ngón chân, chỉ mặc quần lót vải lanh. Dùng để xem tỉ lệ, da và cách khớp gập.
   python3 cai_tran.py        đủ động tác, ra ra/cai_tran.bin
   python3 cai_tran.py nhanh  chỉ đứng yên"""
import sys
from npc import *
import cai_than, cai_dau, co_bap
from people import *


def legs(c, J, k, z):
    """Đùi, gối, bắp chân, cổ chân; dùng chung cho thân và bàn chân nên chỗ nối trùng khít."""
    T, N, F = J['thigh'], J['shin'], J['foot']; at = lambda a, b, t: a + (b - a) * t; o = lambda *q: A(*q) * k
    c.cone(T + o(-.018, -.045, -.004), at(T, N, .42) + o(-.010, 0, 0), .066 * z, .056 * z, .03, sym=True); c.path([T + o(.002, .010, -.004), at(T, N, .30) + o(.003, 0, .006), at(T, N, .62) + o(.002, 0, .006), at(T, N, .88) + o(0, 0, .002), N], A(.087, .082, .0665, .0530, .0490) * z, .025, sym=True)
    c.ball(N + o(0, .008, .040), A(.0225, .0270, .0170) * k, .008, sym=True); c.ball(N + o(0, -.048, .034), A(.013, .016, .010) * k, .016, sym=True); c.cone(N + o(0, -.015, .042), N + o(0, -.050, .036), .009 * k, .008 * k, .012, sym=True)      # xương bánh chè, gân, lồi củ
    c.path([N, at(N, F, .28) + o(.002, 0, -.010), at(N, F, .55) + o(.001, 0, -.010), at(N, F, .82) + o(0, 0, -.004), F + o(0, 0, -.002)], A(.0475, .0470, .0395, .0300, .0300) * z, .022, sym=True)
    c.cone(at(N, F, .66) + o(0, 0, -.034), F + o(0, -.040, -.050), .012 * k, .0100 * k, .016, sym=True); c.ball(F + o(-.030, .010, .004), A(.0105, .0145, .0135) * k, .010, sym=True); c.ball(F + o(.0315, -.004, -.006), A(.0100, .0150, .0125) * k, .010, sym=True); return c      # gân gót, hai mắt cá


def torso(h):
    """Thân, vai, tay và chân bằng đất sét mịn: khối lớn trước, rồi co_bap đắp từng cơ."""
    J, k, z, up = h.J, h.k, h.k * h.limb, h.up; o = lambda *q: A(*q) * k; P = lambda x, y, z_: A(x * k, up(y), z_ * k); c = Clay(A(-.62 * k, .04, -.24 * k), A(.62 * k, up(1.56), .24 * k), .0045 * k); rz = lambda a: rot((0, 0, 1), a)
    R = [(.83, .138, .096, -.008), (.93, .150, .102, -.012), (1.00, .143, .095, -.004), (1.07, .136, .091, .000), (1.14, .139, .094, .002), (1.22, .154, .099, .002), (1.31, .169, .102, -.002), (1.38, .156, .087, -.010), (1.43, .110, .070, -.018), (1.485, .060, .056, -.022)]; c.loft([(up(y), x * k, d * k, m * k) for y, x, d, m in R], 0, pw=2.25)
    c.cone(J['clavi'] + o(.02, 0, -.012), J['arm'] + o(-.002, -.004, 0), .042 * k, .043 * z, .045, sym=True); c.ball(P(.126, 1.240, -.024), A(.046, .110, .060) * k, .045, sym=True); c.ball(P(.080, 1.350, -.074), A(.062, .076, .034) * k, .040, turn=rz(-.18), sym=True); c.ball(P(.070, .905, -.062), A(.070, .080, .052) * k, .035, sym=True); c.ball(P(0, .860, -.004), A(.060, .050, .066) * k, .040)
    c.ball(P(.080, 1.335, .060), A(.084, .060, .038) * k, .035, turn=rz(.20), sym=True); c.ball(J['arm'] + o(.010, -.026, .000), A(.046, .070, .053) * z, .022, turn=rz(.45), sym=True)
    legs(c, J, k, z); S, E, H_ = J['arm'], J['fore'], J['hand']; at = lambda a, b, t: a + (b - a) * t; bd = A(.766, .643, 0); T1 = np.stack([bd, h.d, A(0, 0, 1)], 1)
    c.path([S, at(S, E, .30), at(S, E, .58), at(S, E, .86), E], A(.0440, .0410, .0400, .0345, .0345) * z, .020, sym=True); c.ball(E + bd * .010 * k + o(0, 0, -.026), A(.0125, .017, .013) * k, .010, turn=T1, sym=True); c.path([E, at(E, H_, .22), at(E, H_, .52), at(E, H_, .72), at(E, H_, .88), H_], A(.0350, .0375, .0315, .0265, .0245, .0205) * z, .018, sym=True)
    n = h.napeclay; g = np.meshgrid(*c.ax, indexing='ij'); m = (g[1] > up(1.36)) & (np.abs(g[0]) < .23 * k) & (np.abs(g[2]) < .16 * k); q = np.stack([e[m] for e in g], 1); w = smooth(up(1.415), up(1.462), q[:, 1]) * smooth(.150, .100, np.abs(q[:, 0]) / k); c.d[m] = np.float32(c.d[m] * (1 - w) + n.at(q) * w); c.cone(P(.036, 1.474, -.036), P(.140, 1.430, -.026), .022 * k, .022 * k, .035, sym=True)
    co_bap.flesh(h, c); f = c.hit(P(0, 1.052, .23)[None], A(0, 0, -1))[0]; c.ball(f + o(0, 0, .0005), A(.0058, .0078, .0100) * k, .006 * k, '-'); return c


def foot(h, col):
    """Bàn chân: gót, mu, vòm, năm ngón có móng."""
    J, k, z = h.J, h.k, h.k * h.limb; F = J['foot']; o = lambda *q: F * A(1, 0, 1) + A(*q) * k; c = Clay(o(-.085, -.012, -.105), o(.095, .235, .225), .0022 * k); legs(c, J, k, z); co_bap.flesh(h, c, True)
    c.ball(o(0, .034, -.034), A(.0300, .0330, .0350) * k, .022); c.cone(o(-.002, .062, .012), o(-.012, .040, .085), .0300 * k, .0215 * k, .022); c.cone(o(.006, .048, .010), o(.020, .026, .085), .0270 * k, .0170 * k, .022); c.cone(o(.012, .020, -.030), o(.032, .017, .088), .0190 * k, .0150 * k, .020); c.ball(o(-.021, .021, .118), A(.0215, .0185, .0270) * k, .016); c.ball(o(.022, .017, .105), A(.0260, .0145, .0270) * k, .016); c.ball(o(-.034, .014, .040), A(.022, .017, .045) * k, .014, '-')      # vòm trong
    tips = []
    for i, (x, zz, r, L, ax) in enumerate(((-.0270, .138, .0120, .044, -.03), (-.0045, .136, .0078, .038, .03), (.0110, .131, .0074, .033, .06), (.0245, .122, .0070, .028, .10), (.0370, .110, .0068, .023, .16))):
        u = unit(A(ax, -.10, 1)); a = o(x, r * 1.05 + .004, zz); m = a + u * L * .52 * k + A(0, .0022 * (i > 0), 0) * k; e = a + u * L * .90 * k - A(0, .003 * (i > 0), 0) * k; c.path([a - u * .016 * k + A(0, .004, 0) * k, a, m, e], A(r * 1.05, r * .98, r * .90, r * .92) * k, .0035); c.ball(e - A(0, .0005, 0) * k, A(r * 1.04, r * .92, r * 1.10) * k, .003); c.cone(o(x * .55, .064, .030), a + A(0, r * .55, -.012) * k, .0035 * k, .0030 * k, .010); tips.append((e, u, r))      # ngón, gân mu bàn chân
    y = c.ax[1][None, :, None]; c.d = np.maximum(c.d, np.float32(.0015 * k - y)); p = c.part(24000, stuff=SKIN); p.f = p.f[(p.v[:, 1] < .166 * k)[p.f].all(1)]; p.n = c.slope(p.v); v, N = p.v, p.n; nail = np.zeros(len(v)); red = np.zeros(len(v)); add = np.zeros(len(v))
    for e, u, r in tips:
        nn = unit(A(0, 1, .28) - u * (A(0, 1, .28) @ u)); w = np.cross(u, nn); x, yy, zz = ((v - e) @ np.stack([u, nn, w], 1) / k).T; f = np.maximum(np.abs(zz) / (r * .74), np.abs(x - r * .15) / (r * .85)); on = smooth(0, .0016, yy); body = smooth(1.06, .92, f) * on; add += body * .0004 - np.exp(-((f - 1.10) / .10) ** 2) * on * .0006; nail = np.maximum(nail, body); red = np.maximum(red, .5 * smooth(r * 2.6, r * .6, np.linalg.norm(v - e, axis=1) / k))
    p.v = v + N * (add * k)[:, None]; red = np.maximum(red, .6 * smooth(.030, .010, np.linalg.norm((v - o(0, .020, -.055)) / k, axis=1))); p.col = skin_col(h, v, N, col); red = (red * .28 * (1 - nail))[:, None]; p.col = mix(mix(p.col, hexc('b4604a'), red), hexc('dcae9c'), .7 * nail[:, None]); p.uv = p.uv % 8; h.M.add(p, ['shinL', 'footL', 'toeL'], eps=.014, soft=8, mirror=True); return c


def hollow(c, v):
    """Chỗ lõm giữa các cơ sẫm và ấm hơn, chỗ lồi sáng hơn."""
    e = c.like(); e.d = np.float32(ndimage.gaussian_filter(np.clip(c.d, -.05, .05), 3.)); return np.clip((c.at(v) - e.at(v)) / .0022, -1, 1)


def skin_col(h, v, n, col): return hexc(col) * (.90 + .18 * fbm(v, 26)[:, None]) * mix(A(1, 1, 1), A(1.05, .93, .90), noise(v, 60)[:, None] ** 2)


def body(h, tone):
    from scipy.spatial import cKDTree
    J, k, K, up, M, sk = h.J, h.k, h.hk, h.up, h.M, h.sk; hd = J['head']; head = h.face_skin; nape = [q for q in M.parts if hasattr(q, 'tie')]; i = [j for j, q in enumerate(M.parts) if q is nape[-1]][0]; old = M.parts.pop(i)
    c = torso(h); p = c.part(110000, stuff=SKIN); Y = lambda v: (v[:, 1] - hd[1]) / K; p.f = p.f[((Y(p.v) < -.0412) & (p.v[:, 1] > .150 * k))[p.f].all(1)]; p.n = c.slope(p.v); v = p.v; X = v / k - A(0, up(0) / k, 0); ax = np.abs(X[:, 0]); fr = p.n[:, 2] > 0
    p.v = v - p.n * (.0014 * smooth(-.082, -.070, Y(v)))[:, None]; ho = hollow(c, v); p.col = skin_col(h, v, p.n, tone) * (1 + .07 * np.clip(-ho, 0, 1) - .0 * ho)[:, None] * (1 - np.clip(ho, 0, 1)[:, None] * A(.16, .24, .26)); red = np.zeros(len(v))
    for q, r, a in ((J['fore'] + A(.01, .01, -.03) * k, .035, .5), (J['shin'] + A(0, .005, .045) * k, .045, .5), (A(.10 * k, up(1.44), 0), .05, .15)): red = np.maximum(red, a * smooth(r, r * .2, np.linalg.norm((np.c_[np.abs(v[:, 0]), v[:, 1:]] - q) / k, axis=1)))
    p.col = mix(p.col, hexc('b4604a'), (red * .30)[:, None]); d = np.hypot(ax - .088, X[:, 1] - 1.298) + 9 * ~fr; ar = smooth(.0145, .0110, d + .0015 * (noise(v, 300) - .5)); p.col = mix(p.col, hexc('9a5a48'), .62 * ar[:, None]); p.v = p.v + p.n * ((.0006 * ar + .0032 * smooth(.0050, .0022, d)) * k)[:, None]
    nav = smooth(.012, .003, np.hypot(X[:, 0], X[:, 1] - 1.045) + 9 * ~fr); p.col = p.col * (1 - .35 * nav[:, None]); p.uv = p.uv % 8
    tie = np.zeros(len(v)); j = v[:, 1] > up(1.36); tie[j] = smooth(-.124, -.094, Y(v)[j]) * smooth(.098, .070, np.hypot(v[j, 0], v[j, 2] - hd[2] + .03 * K) / K); y = Y(head.v); band = np.flatnonzero((y > -.098) & (y < -.040)); dd, ii = cKDTree(head.v[band]).query(p.v, 6); ww = 1 / (dd + .002) ** 2; ww /= ww.sum(1, keepdims=True); hw = np.pad(head.w, ((0, 0), (0, len(sk.names) - head.w.shape[1]))); p.col = mix(p.col, (head.col[band][ii] * ww[..., None]).sum(1), tie[:, None])
    W = sk.weigh(p, ['hips', 'spine', 'chest', 'neck'] + [b + s for b in ('clavi', 'arm', 'fore', 'thigh', 'shin', 'foot') for s in 'LR'], .022, soft=8); nc = sk.i('neck'); u = W[:, nc] * (1 - smooth(up(1.375), up(1.435), p.v[:, 1])); W[:, nc] -= u; W[:, sk.i('chest')] += u; p.w = mix(W, (hw[band][ii] * ww[..., None]).sum(1), tie[:, None]); p.flesh = True; M.parts.append(p); return c


def braies(h, c, col='cdbf9f'):
    """Quần lót vải lanh, dây rút ở lưng."""
    k, up, J, z = h.k, h.up, h.J, h.k * h.limb; b = c.like(); b.d = np.float32(ndimage.gaussian_filter(b.d, 2.2)) - np.float32(.0085 * k); T, N = J['thigh'], J['shin']; b.path([T + A(.006, -.02, 0) * k, T * .74 + N * .26 + A(.006, 0, .004) * k], [.094 * z, .094 * z], .03, sym=True); b.ball((0, up(.875), .045 * k), A(.075, .070, .062) * k, .04)
    b.bend(lambda p: -(1 - np.abs(2 * noise(np.stack([p[:, 0] * 34, p[:, 1] * 13, p[:, 2] * 34], 1) / k + 5) - 1)) ** 3 * .0045 + .001); Y_ = b.ax[1][None, :, None]; low = T[1] * .80 + N[1] * .20; b.d = np.maximum(b.d, np.float32(np.maximum(low - Y_, Y_ - up(.985)))); q = b.part(16000, stuff=CLOTH); q.col = hexc(col) * (.86 + .24 * fbm(q.v, 18)[:, None]); q.edge = smooth(low + .010, low + .002, q.v[:, 1]) * .5; h.M.add(q, ['hips', 'spine', 'thighL', 'thighR'], eps=.02, soft=8)
    an = np.arange(60) / 60 * TAU; D = np.stack([np.sin(an), 0 * an, np.cos(an)], 1); P = b.hit(D * .235 * k + A(0, up(.976), 0), -D, .0005); h.M.add(tube(P, np.tile([.0030, .0080], (60, 1)), 8, ref=D, closed=True, stuff=CLOTH, col=hexc('a8946c')), ['hips', 'spine'], eps=.02)
    f = P[np.argmax(P[:, 2])]; [h.M.add(tube(curve([f + A(g * .004, 0, .003) * k, f + A(g * .016, -.030, .010) * k, f + A(g * .013, -.075, .012) * k], 10), .0022 * k, 6, stuff=CLOTH, col=hexc('a8946c')), 'hips') for g in (1, -1)]; h.M.add(ell((.007, .006, .005), f + A(0, 0, .003) * k, 10, 8, stuff=CLOTH, col=hexc('a8946c')) if 'ell' in globals() else lathe([(0, .006), (.006, .003), (.006, -.003), (0, -.006)], 10, stuff=CLOTH, col=hexc('a8946c')).map(None, f + A(0, 0, .003) * k), 'hips')


def shape():
    h = cai_than.Cai(1.76, headk=cai_than.HK, wide=1.0, limb=1.04, seed=2); cai_dau.whole(h, SPARSE); tone = ''.join('%02x' % int(round(q * 255)) for q in np.clip(h.tone, 0, 1)); c = body(h, tone); foot(h, tone); h.fine_hands = True; h.hands(None, skin=tone); braies(h, c); return h


if __name__ == '__main__':
    if 'dat' in sys.argv: h = cai_than.Cai(1.76, headk=cai_than.HK, wide=1.0, limb=1.04, seed=2); h.napeclay = h.trunk; co_bap.look(torso(h), sys.argv[-1]); sys.exit()
    h = shape()
    if 'nhanh' in sys.argv:
        C = Clips(h.sk); m = Mover(h, style=dict(turn=-.10, hipy=-.12, looky=.10, feet=((.03, .10), (.02, -.09)), shift=.02))
        def arms(q, t, mode):
            for S_ in 'LR': g = 1 if S_ == 'L' else -1; b = q.glob('arm' + S_)[1] / m.k; m.hand(q, S_, b + A(g * .155, -.468, .045), curl=.42)
        common(m, C, arms, None, dict(stride=.70, lift=.09), dict(speed=4.7, stride=.92), wspeed=1.55)
    else: _, C, _ = cai_moves(h)
    print(sum(len(q.f) for q in h.M.parts)); h.finish(OUT + '/cai_tran.bin', C, rays=16 if 'nhanh' in sys.argv else 40)
