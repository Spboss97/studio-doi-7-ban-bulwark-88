"""Mười hai quái tinh anh: đầu đàn của mười hai loài. Ý tưởng ở Y-TUONG-TINH-ANH.md.
    python3 tinh_anh.py [soi linh_xuong nhen_dem ...]     ra nan/ra/ta_<loài>.bin và 11 bộ đồ phe ta_<loài>-00..-10.bin
Tệp này giữ những món dùng chung (xích, chuông, dây, vải, lông biết đung đưa). Mỗi con nằm trong tinh_anh_<loài>.py."""
import os, sys
from beasts_men import *
from beasts import _orb
from people import steps, struck, still
import clans
from clans import onto
from scipy.spatial.transform import Rotation
TA = {}; RAYS = int(os.environ.get('RAYS', 36))


def ta(f): TA[f.__name__] = f; return f


# ---------------------------------------------------------------- xương thêm sau
def pad(sk, M):
    """Xương mới thêm thì các khối cũ phải có thêm cột trọng số."""
    for q in M.parts: q.w = np.pad(q.w, ((0, 0), (0, len(sk.names) - q.w.shape[1])))


def hair_t(p, segs, sides):
    """Mỗi điểm của một chùm lông nằm ở bao nhiêu phần của sợi (0 gốc, 1 ngọn), và gốc sợi ấy ở đâu."""
    m = (segs + 1) * (sides + 1); n = len(p.v) // m; t = np.tile(np.repeat(np.linspace(0, 1, segs + 1), sides + 1), n); r = p.v.reshape(n, m, 3)[:, :sides + 1].mean(1); return t, np.repeat(r, m, 0)


def rooted(p, segs, sides):
    """Cả sợi lông theo đúng chỗ da nơi gốc nó mọc: sợi không bị kéo dài khi hai xương cạnh nhau tách ra."""
    m = (segs + 1) * (sides + 1); n = len(p.v) // m; w = p.w.reshape(n, m, -1)[:, :sides + 1].mean(1); p.w = np.repeat(w, m, 0); return p


def coat(M, p, *a, segs=4, sides=4, **k): return rooted(pelt(M, p, *a, segs=segs, sides=sides, **k), segs, sides)


def sway(sk, M, p, chains, segs, sides, most=.85, power=1.3, reach=.45):
    """Cho lông đung đưa: gốc theo da, ngọn theo chuỗi xương gần gốc nhất. chains: [(tên xương, điểm)]. Xa hơn reach thì thôi."""
    pad(sk, M); rooted(p, segs, sides); t, r = hair_t(p, segs, sides); mid = np.stack([A(*pts[0]) for _, pts in chains]); d = np.linalg.norm(r[:, None] - mid[None], axis=2); k = most * t ** power * smooth(reach, reach * .55, d.min(1)); w = 1 / (d + .03) ** 6; w /= w.sum(1, keepdims=True); W = p.w * (1 - k)[:, None]
    for i, (ch, _) in enumerate(chains): W = W + along(sk, p, ch, t) * (k * w[:, i])[:, None]
    p.w = W; return p


def blend(Ra, Rb, k):
    """Từ góc quay Ra sang Rb, k từ 0 tới 1."""
    v = Rotation.from_matrix(Ra.T @ Rb).as_rotvec(); return Ra @ Rotation.from_rotvec(v * k).as_matrix()


class Heavy(Quad):
    """Thú bốn chân nặng cân. Chân sau gập được sâu khi hông hạ thấp mà bàn chân không thụt xuống đất; extra: phần uốn thêm của thân, đặt trước khi chân với tới đất."""
    extra = None

    def body(s, p, *a, **k):
        super().body(p, *a, **k)
        if s.extra: s.extra(p)
        return p

    def hleg(s, p, S, x=0., y=0., z=0., pitch=0.):
        g = 1 if S == 'L' else -1; m = A(g, 1, 1); a = s.n('thigh' + S, 'shin' + S, 'hock' + S, 'hpaw' + S); J = s.J; b = (J['htoe'] - J['hpaw'] + A(0, -.6, 1.4) * s.r['hpaw']) * m; f = J['hpaw'] * m + A(g * x, y, z); f = f + (b - eul(pitch) @ b if pitch > 0 else 0); o = p.glob(a[0])[1]; u = (J['hock'] - J['hpaw']) * m; least = .66 * (np.linalg.norm(J['shin'] - J['thigh']) + np.linalg.norm(J['hock'] - J['shin'])); q = np.linspace(0, -1.35, 55); h = np.stack([f + eul(pitch * .9 + e) @ u for e in q]); d = np.linalg.norm(h - o, axis=1); i = int(np.argmax(d >= least)) if (d >= least).any() else len(q) - 1; e = q[0] if i == 0 else np.interp(least, [d[i - 1], d[i]], [q[i - 1], q[i]]) if d[i] >= least else q[-1]
        p.limb(a[0], a[1], a[2], f + eul(pitch * .9 + e) @ u, (g * .12, 0, 1), (0, 0, 1), eul(pitch * .9 + e)); p.face(a[3], eul(pitch)); return p


# ---------------------------------------------------------------- sắt, dây, vải
def links(path, size=.05, wire=.010, sides=5, n=8, **kw):
    """Một đoạn xích dọc theo đường path: mắt nọ vuông góc mắt kia. Trả thêm vị trí 0..1 của từng điểm."""
    P = np.asarray(path, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = max(int(round(L[-1] / (size * 1.5))), 1); out, t = [], []; kw = {**dict(stuff=METAL, slot=3, col=(.85, .85, .85), edge=.25), **kw}; at = lambda s: np.array([np.interp(s * L[-1], L, P[:, j]) for j in range(3)])
    for i in range(m):
        s = (i + .5) / m; c = at(s); d = unit(at(min(s + .4 / m, 1)) - at(max(s - .4 / m, 0)) + 1e-9); R = frame(np.cross(d, (.9, .1, .3)), d); X, Y = (R[:, 0], R[:, 2]) if i % 2 else (R[:, 2], R[:, 0]); a = np.arange(n) / n * TAU; o = X * (np.cos(a) * size * .55)[:, None] + d * (np.sin(a) * size)[:, None]; q = tube(o, wire, sides, ref=Y, closed=True, **kw); q.v = q.v + c; out.append(q); t.append(np.full(len(q.v), s))
    return join(out), np.concatenate(t)


def sheepbell(s=1., col='94733a', slot=0, dents=3):
    """Chuông cừu bằng đồng: miệng loe, móp vài chỗ, có quai và quả lắc."""
    P = [(.0, 0), (.030, -.002), (.052, -.016), (.060, -.040), (.066, -.095), (.078, -.150), (.098, -.186), (.104, -.200), (.104, -.206), (.092, -.206), (.070, -.150), (.055, -.05), (0, -.03)]; b = lathe(P[::-1], 20, stuff=METAL, slot=slot, col=hexc(col) if slot == 0 else np.ones(3), edge=.15); b.v *= [1.12, 1, .88]; g = np.random.default_rng(4)
    for _ in range(dents): a = g.uniform(0, TAU); c = A(np.cos(a) * .085, -g.uniform(.06, .17), np.sin(a) * .07); k = np.exp(-(np.linalg.norm(b.v - c, axis=1) / .030) ** 2)[:, None]; b.v -= A(np.cos(a), 0, np.sin(a)) * k * .014; b.col *= 1 - .3 * k
    b.col *= (.62 + .38 * smooth(-.21, -.06, b.v[:, 1]))[:, None]; m = dict(stuff=METAL, slot=slot, col=b.col.max(0) * .8, edge=.3); a = np.linspace(-.35, PI + .35, 9); return join([b, tube(np.stack([np.cos(a) * .026, np.sin(a) * .030 + .010, 0 * a], 1), .0085, 6, **m), tube(lathe_ring(.0665, -.105), .0045, 5, closed=True, **m), tube(lathe_ring(.082, -.165), .0045, 5, closed=True, **m), tube([[0, -.03, 0], [0, -.20, 0]], .006, 5, stuff=METAL, col=hexc('3a3430')), _orb((0, -.212, 0), .021, 10, (1, 1.1, 1), stuff=METAL, col=hexc('3a3430'))]).map(None, (0, 0, 0), s)


def lathe_ring(r, y, n=18, sx=1.12, sz=.88): a = np.arange(n) / n * TAU; return np.stack([np.cos(a) * r * sx, 0 * a + y, np.sin(a) * r * sz], 1)


def rope(P, r=.012, col='8a7450', sides=6, n=None, twist=26., **kw):
    """Dây thừng bện: mặt ngoài có rãnh xoắn."""
    P = curve(P, n) if n else np.asarray(P, float); q = tube(P, r, sides, **{**dict(stuff=CLOTH, col=hexc(col)), **kw}); L = q.uv[:, 0]; a = np.tile(np.arange(sides + 1) / sides * TAU, len(P)); a = np.r_[a, np.zeros(len(q.v) - len(a))]; k = .5 + .5 * np.sin(L * twist * TAU / max(L.max(), .1) * max(L.max() / .5, .3) + a * 2); q.col *= (.62 + .5 * k)[:, None]; return q


def hang(sk, M, name, bone, top, drop, thing=None, n=2, line=None, spring=None, d=(0, -1, 0), bob=.25):
    """Vật treo lủng lẳng: n đốt xương dưới top, dây hay xích phủ lên, vật ở cuối."""
    top = A(*top); d = unit(A(*d)); pts = [top + d * drop * i / n for i in range(n + 1)] + ([top + d * (drop + bob)] if thing is not None else []); ch = sk.chain(name, bone, pts, .03, kind='hang', **(spring or dict(stiff=.6, drag=.22, grav=2.4))); pad(sk, M)
    if line is not None: q = line([top + d * drop * i / 8 for i in range(9)]); q = q[0] if isinstance(q, tuple) else q; M.add(q, w=along(sk, q, ch[:n], np.clip((q.v - top) @ d / drop, 0, 1), bone))
    if thing is not None: M.add(thing.map(None, top + d * drop), ch[-1], soft=0)
    return ch


def cloth(sk, M, name, bone, lines, rows=12, cols=9, thick=.008, fold=.02, folds=2.5, tatter=0., holes=0, slot=4, col=(1, 1, 1), out=(0, 0, -1), spring=None, seed=0, kind='cape', stuff=CLOTH, base=None):
    """Tấm vải treo trên vài chuỗi xương nhỏ (lines: từ trái sang phải, mỗi đường từ trên xuống). holes: số vết thủng xé tới mép."""
    lines = np.asarray(lines, float); k, n = lines.shape[:2]; ch = [sk.chain('%s%d_' % (name, i), bone, lines[i], .035, kind=kind, **(spring or dict(stiff=.6, drag=.35, grav=.9))) for i in range(k)]; pad(sk, M); g = np.random.default_rng(seed); t, u = np.linspace(0, 1, rows), np.linspace(0, 1, cols); L = np.stack([curve(q, rows) for q in lines]); G = np.stack([curve(L[:, r], cols) if k > 2 else L[0, r] + (L[1, r] - L[0, r]) * u[:, None] for r in range(rows)])
    du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1); nn = unit(np.cross(du, dv)); nn = -nn if (nn * A(*out)).sum() < 0 else nn; G = G + nn * (fold * (np.sin(u * folds * TAU + seed) + .5 * np.sin(t * 7 + seed)[:, None] * np.sin(u * folds * 1.7 * TAU + 1)) * t[:, None] ** .7 if np.ndim(t) else 0)[..., None]
    if tatter: w = np.interp(u, np.linspace(0, 1, 9), g.random(9)) * .6 + g.random(cols) * .7; G = G - unit(du) * (tatter * w[None] * smooth(.35, 1, t)[:, None])[..., None]
    p = sheet(G, thick, nn, (np.linalg.norm(L[0, -1] - L[0, 0]), np.linalg.norm(L[-1, 0] - L[0, 0])), stuff=stuff, slot=slot, col=col); T, X = np.repeat(t, cols), np.tile(u, rows); rim = np.concatenate([np.arange(cols), np.arange(1, rows) * cols + cols - 1, (rows - 1) * cols + np.arange(cols - 1)[::-1], np.arange(1, rows - 1)[::-1] * cols, [0]]); T, X = np.r_[T, T, T[rim], T[rim]], np.r_[X, X, X[rim], X[rim]]
    if holes: cen = np.stack([g.uniform(.25, .9, holes), g.uniform(.12, .88, holes), g.uniform(.05, .11, holes)], 1); m = np.stack([T[p.f].mean(1), X[p.f].mean(1)], 1); p.f = p.f[~(np.hypot((m[:, None, 0] - cen[:, 0]) * 1.0, m[:, None, 1] - cen[:, 1]) < cen[:, 2]).any(1)]
    p.col *= (.62 + .38 * smooth(1.05, .3, T) + .10 * noise(p.v, 9.) - .05)[:, None]; x = X * (k - 1); W = sum(along(sk, p, ch[i], T, base or bone) * np.clip(1 - np.abs(x - i), 0, 1)[:, None] for i in range(k)); M.add(p, w=W); p.T, p.X = T, X; return p, G, ch


def around(c, n, center, axis, up=(0, 1, 0), lift=.0, far=.9, r=None):
    """Vòng ôm sát thân: bắn tia từ ngoài vào khối đất c, quanh trục axis. Trả về điểm và hướng ra ngoài."""
    R = frame(axis, up); a = np.arange(n) / n * TAU; d = R[:, 0] * np.sin(a)[:, None] + R[:, 1] * np.cos(a)[:, None]; p = A(*center) + d * far; q = c.hit(p, -d, lift, far); return q, d


def band(pts, axis, wide, thick, **kw):
    """Đai kín quanh vòng pts, bản rộng wide, dày thick."""
    return tube(pts, np.tile([wide / 2, thick], (len(pts), 1)), 8, ref=np.tile(unit(A(*axis)), (len(pts), 1)), closed=True, shape=lambda b: 1 / max(abs(np.cos(b)) ** 5 + abs(np.sin(b)) ** 5, 1e-6) ** .2, **kw)


def rag(p, seed=0): g = np.random.default_rng(seed); p.col = p.col * (.75 + .5 * fbm(p.v + seed, 14.))[:, None]; return p


def done(name, sk, M, C, fit, own, tall, speed, far=.36, **kw):
    """Ghi thân và mười một bộ đồ phe."""
    U, V_ = ({b for c in C.all.values() for b in c[w]} for w in ('used', 'moved'))      # động tác nào cũng có đủ đường cho mọi xương: chết xong đứng dậy thì mũ, sọ, tàn lửa về chỗ cũ
    for c in C.all.values(): c['used'] = [b for b in sk.names if b in U]; c['moved'] = [b for b in sk.names if b in V_]
    pad(sk, M); sk.meta['tall'] = tall; sk.meta['speed'] = speed; p = M.whole(); print('ta_%s: mép cao %.2f thấp %.3f' % (name, p.v[:, 1].max(), p.v[:, 1].min()), 'khối nặng nhất', sorted([(len(q.f), i) for i, q in enumerate(M.parts)])[-6:]); clans.finish(OUT + '/ta_' + name, sk, M, C, fit, own, rays=RAYS, ao=shade(p, RAYS, far) ** 1.1, **kw)


def ashore(p, tips, r=.05):
    """Nâng cả thân lên vừa đủ để không đầu xương nào thụt xuống đất (dùng khi ngã)."""
    low = min((lambda G: (G[1] + G[0] @ A(*off))[1])(p.glob(b)) for b, off in tips); p.move(p.sk.names[0], 0, max(0., r - low), 0); return p


def lay(p, heads=('sk',), floor=.025):
    """Khớp vạt áo nào thụt dưới đất thì trải nằm lên mặt đất, từ gốc tới ngọn."""
    for n in p.sk.names:
        if n.startswith(tuple(heads)):
            G, q = p.glob(n)
            if q[1] < floor: q = A(q[0], floor, q[2]); place(p, n, G, q)
            a, b = p.sk.cap[n][:2] if n in p.sk.cap else (p.sk.at(n), p.sk.at(n)); d = G @ (A(*b) - A(*a)); L = np.linalg.norm(d)
            if L > .02 and q[1] + d[1] < floor:      # ngọn vải còn chúc xuống: gập cho nằm theo mặt đất
                y = max(floor - q[1], -L * .98); w = d * A(1, 0, 1); w = w if np.linalg.norm(w) > 1e-3 else G @ A(0, 0, 1) * A(1, 0, 1) + 1e-6; e = unit(w) * np.sqrt(L * L - y * y) + A(0, y, 0); d, e = d / L, e / L; x = np.cross(d, e); c = float(d @ e); K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]]); place(p, n, (np.eye(3) + K + K @ K / max(1 + c, .05)) @ G, q)
    return p


def clear(p, a, b, c, tips, floor=.02, axis=(0, 0, 1)):
    """Chi a-b-c có đầu nào (tips: xương, điểm lệch) thụt dưới floor thì co chi lên vừa đủ, bàn chân giữ nguyên hướng."""
    for _ in range(3):
        low = min((lambda G: (G[1] + G[0] @ A(*off))[1])(p.glob(n)) for n, off in tips)
        if low >= floor - .002: break
        R, C0 = p.glob(c); A0, B0 = p.glob(a)[1], p.glob(b)[1]; p.limb(a, b, c, C0 + A(0, floor - low, 0), unit(B0 - (A0 + C0) / 2 + 1e-6), axis, R)
    return p


# ---------------------------------------------------------------- mắt nhìn từ xa, và phép đo vũ khí có xuyên qua thân không
def deep_eye(c, look, r, L=.22, glow=.9, sides=8, flat=(1, 1), slot=5, **kw):
    """Mắt sáng có đuôi dài nằm sâu trong đầu. Lưới nhẹ (xa) xoá những cục nhỏ hơn chừng 12 cm: có cái đuôi này thì mắt không bị xoá."""
    c, d = A(*c), unit(A(*look)); P = np.stack([c + d * q for q in (r * .75, r * .45, 0, -L * .5, -L)]); w = np.array([.35, .80, 1., .95, .7]) * r; R = frame(d); return tube(P, np.stack([w * flat[0], w * flat[1]], 1), sides, ref=R[:, 0], stuff=GLOW, slot=slot, glow=glow, **kw)


BODY = 'hips spine chest neck head thighL thighR shinL shinR'.split()


def poke(sk, C, things, body=BODY, slim=.80, skip=()):
    """Đồ cầm tay ăn sâu vào thân bao nhiêu (xăng-ti-mét) trong mỗi động tác. things: [(tên xương, các điểm lúc dáng gốc)]. Thân là những ống theo xương, bán kính nhân slim."""
    out = []; I = {n: i for i, n in enumerate(sk.names)}
    for name, c in C.all.items():
        if name in skip: continue
        Q = Rotation.from_quat(c['q'].reshape(-1, 4)).as_matrix().reshape(*c['q'].shape[:2], 3, 3); K = len(Q); G = np.zeros_like(Q); O = np.zeros((K, len(sk.names), 3))
        for i, pa in enumerate(sk.parent):
            o = sk.pos[i] - (sk.pos[pa] if pa >= 0 else 0) + c['t'][:, i]; G[:, i] = Q[:, i] if pa < 0 else G[:, pa] @ Q[:, i]; O[:, i] = o if pa < 0 else O[:, pa] + np.einsum('kij,kj->ki', G[:, pa], o)
        worst = (0, 0, '')
        for b, pts in things:
            i = I[b]; W = np.einsum('kij,nj->kni', G[:, i], np.asarray(pts, float) - sk.pos[i]) + O[:, i][:, None]
            for q in body:
                if q not in I: continue
                j = I[q]; a, e, r1, r2 = sk.cap[q]; L = np.einsum('kji,knj->kni', G[:, j], W - O[:, j][:, None]) + sk.pos[j]; d = e - a; t = np.clip((L - a) @ d / max(d @ d, 1e-9), 0, 1); dist = np.linalg.norm(L - a - d * t[..., None], axis=2) - (r1 + (r2 - r1) * t) * slim; k, n = np.unravel_index(dist.argmin(), dist.shape)
                if -dist[k, n] > worst[0]: worst = (-dist[k, n], k / c['fps'], b + '>' + q)
        low = min((np.einsum('kij,nj->kni', G[:, I[b]], np.asarray(p, float) - sk.pos[I[b]]) + O[:, I[b]][:, None])[..., 1].min() for b, p in things); out.append('%s %.0f (%.2fs %s) thấp %.2f' % (name, worst[0] * 100, worst[1], worst[2], low))
    print('  đâm vào thân, cm:', '; '.join(out))


def line_pts(a, b, n=14): return A(*a) + (A(*b) - A(*a)) * np.linspace(0, 1, n)[:, None]


def collapse(m, C, N, hands, secs=1.9, back=False):
    """Ngã như fall() nhưng khởi từ đúng thế đứng N của con này (chân dạng rộng) chứ không từ thế đứng thẳng. hands(p, t) đặt tay và đồ cầm."""
    got = {}

    class Grab:
        def bake(s, name, fn, *a, **k): got['fn'] = fn
    fall(m, Grab(), None, secs, back)

    def fn(t):
        p = got['fn'](t); w = float(smooth(0, .30, t)); v = N; F = got['fn'](t)
        if w < 1:
            q = m.pose(); m.trunk(q, v[0], v[1], v[2], v[3:6], v[6], v[7], 0, (v[8], v[9], 0)); m.leg(q, 'L', v[10], v[11], v[12], v[13], .2); m.leg(q, 'R', v[14], v[15], v[16], v[17], .3)
            for b in set(q.R) | set(p.R): p.R[b] = blend(q.R.get(b, np.eye(3)), p.R.get(b, np.eye(3)), w)
            for b in set(q.t) | set(p.t): p.t[b] = q.t.get(b, np.zeros(3)) * (1 - w) + p.t.get(b, np.zeros(3)) * w
        if back: b_ = float(smooth(.40, .86, t)); F.turn('thighL', -.16 * b_); F.turn('thighR', -.40 * b_)      # nằm ngửa thì đùi nhấc lên, bàn chân không cắm xuống đất
        u = float(smooth(.36, .66, t))      # bàn chân đứng yên chỗ cũ cho tới khi thân đã nằm hẳn xuống
        if u < 1:
            lift = .75 * float(smooth(.05, .36, t)) * (not back); m.leg(p, 'L', v[10], v[11], v[12], v[13] * (1 - w) + lift, .2); m.leg(p, 'R', v[14], v[15], v[16], v[17] * (1 - w) + lift, .3)
            for b in [n + S for n in ('thigh', 'shin', 'foot', 'toe') for S in 'LR']: p.R[b] = blend(p.R.get(b, np.eye(3)), F.R.get(b, np.eye(3)), u)
        ashore(p, [('toe' + S, A(0, 0, 0)) for S in 'LR'] + [('foot' + S, A(0, 0, -.04)) for S in 'LR'], .024 * m.k); hands(p, t); return lay(m.skirts(p))
    C.bake('die', fn, secs, False)


KIND = 'soi linh_khien cung_gai hon_lanh tu_si_suong qua_sat linh_xuong coc_dam doi_do ky_si dom_lua nhen_dem'.split()


def run(names):
    import importlib
    for n in names or KIND:
        n = n.replace('ta_', '')
        if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tinh_anh_%s.py' % n)): print('chưa nặn:', n); continue
        importlib.import_module('tinh_anh_' + n); import tinh_anh; tinh_anh.TA[n]()


if __name__ == '__main__': run(sys.argv[1:])
