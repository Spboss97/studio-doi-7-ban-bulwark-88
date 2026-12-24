"""Xương thêm cho nhân vật cận cảnh: từng đốt ngón tay, xương đỡ ở khuỷu, cổ tay, vai, hông, gối, cổ chân, eo và cổ, xương vặn cẳng tay, hai mươi hai xương cơ mặt.
Các thế vẫn viết như cũ; Clips ở đây tự suy ra xương thêm từ xương chính, nên động tác nào cũng được hưởng.
Thứ tự: like() của mau.py gọi mat() khi có mặt; them(h) gọi sau khi mặc xong mọi thứ, trước khi ghi động tác; Clips thay Clips của bones.py."""
from npc import *
import bones, nguoi159
from scipy import sparse
from scipy.spatial import cKDTree
SIDES = (('L', 1), ('R', -1)); NG = ('tro', 'giua', 'nhan', 'ut')
# xương đỡ: tên, cha, xương làm nó quay, phần quay
HALF = [('khuyu', 'arm', 'fore', .5), ('cotay', 'fore', 'hand', .5), ('vai', 'clavi', 'arm', .5), ('hang', 'hips', 'thigh', .5), ('goi', 'thigh', 'shin', .5), ('cochan', 'shin', 'foot', .5), ('ngonchan', 'foot', 'toe', .5)]
MID = [('eo', 'hips', 'spine', .5), ('lung', 'spine', 'chest', .5), ('co', 'chest', 'neck', .5), ('gay', 'neck', 'head', .5)]
# cơ mặt: tên, cha, mốc (theo bảng 468 mốc, phía phải), bán kính ngang và dọc, sức kéo, đi theo xương nào
MUSC = [('mayT', 'head', 107, .0125, .0125, .95, 'head'), ('mayG', 'head', 105, .0135, .0130, .90, 'head'), ('mayN', 'head', 70, .0130, .0130, .80, 'head'), ('miD', 'head', 145, .0150, .0062, .85, 'head'), ('ma', 'head', 205, .0190, .0170, .75, 'head'), ('canh', 'head', 129, .0070, .0085, .70, 'head'),
        ('mep', 'head', 61, .0110, .0110, .90, 'both'), ('moiT', 'head', 37, .0095, .0080, .85, 'head'), ('moiD', 'jaw', 84, .0100, .0085, .85, 'jaw'), ('cam', 'jaw', 148, .0150, .0110, .60, 'jaw')]


of_ = lambda pa, S: pa if pa == 'hips' else pa + S


def part_(R, f):
    """Một phần f của phép quay R."""
    v = Rotation.from_matrix(R).as_rotvec(); return Rotation.from_rotvec(v * f).as_matrix()


def twist(R, ax):
    """Phần vặn quanh trục ax của R."""
    q = Rotation.from_matrix(R).as_quat(); d = q[:3] @ ax; t = np.r_[ax * d, q[3]]; n = np.linalg.norm(t); return Rotation.from_quat(t / n if n > 1e-6 else [0, 0, 0, 1.]).as_matrix()


# ---- mặt
def mat(sk, all_, v, W, hd, k):
    """Đặt xương cơ mặt vào mốc và chia da cho chúng; W: sức kéo của đầu và hàm đã có."""
    H_, J_ = sk.i('head'), sk.i('jaw'); new = []
    for S, g in SIDES:
        for nm, pa, m, rx, ry, amt, of in MUSC:
            p = all_[m] * A(-g, 1, 1); sk.add(nm + S, pa, hd + p * k); new.append((nm + S, p, rx, ry, amt, of))
    W = np.pad(W, ((0, 0), (0, len(sk.names) - W.shape[1]))); R = []
    for nm, p, rx, ry, amt, of in new:
        g = 1 if nm[-1] == 'L' else -1; x = v[:, 0] * g; w = amt * np.exp(-((((v[:, 0] - p[0]) / rx) ** 2 + ((v[:, 1] - p[1]) / ry) ** 2) ** 1.15)) * smooth(p[2] - .050, p[2] - .022, v[:, 2]) * smooth(-.005, .005, x); R.append(w)
    R = np.array(R).T; R /= np.maximum(R.sum(1), 1)[:, None]; hj = W[:, [H_, J_]].copy()
    for i, (nm, p, rx, ry, amt, of) in enumerate(new):
        a = {'head': hj * [1, 0], 'jaw': hj * [0, 1], 'both': hj}[of] * R[:, i:i + 1]; W[:, sk.i(nm)] += a.sum(1); W[:, H_] -= a[:, 0]; W[:, J_] -= a[:, 1]
    sk.face = k; return W


def mat159(sk, m, W, k):
    """Bộ xương 159: xương mặt chuẩn đi theo da khi mặt được nắn cho giống hình mẫu; các cơ cũ chỉ còn là trường kéo, xương chuẩn đi theo trường đó."""
    F = sk.full; inner = ('face', 'teeth', 'tongue'); y0 = m.line(0.)
    for n, (a, b) in list(F.pos.items()):
        if n.startswith(inner):
            if n != 'face': F.pos[n] = tuple(q + A(0, y0 - .0365, 0) for q in (a, b))
        else: F.pos[n] = tuple(m.pull(np.array([a, b])))
    F.put_face(); sk.face = k; hx = lambda p, of: np.array([(amt if of_ in (of, 'both') else 0) * np.exp(-((((p[0] - m.all[i][0] * -g) / rx) ** 2 + ((p[1] - m.all[i][1]) / ry) ** 2) ** 1.15)) * smooth(m.all[i][2] - .050, m.all[i][2] - .022, p[2]) * smooth(-.005, .005, p[0] * g) if abs(p[0]) > 1e-4 else (amt if of_ in (of, 'both') else 0) * .5 * np.exp(-((((p[0] - m.all[i][0] * -g) / rx) ** 2 + ((p[1] - m.all[i][1]) / ry) ** 2) ** 1.15)) for S, g in SIDES for nm, pa, i, rx, ry, amt, of_ in MUSC]); T = nguoi159.TAKES; sk.mus = [nm + S for S, g in SIDES for nm, *_ in MUSC]; sk.pullers = []
    for n in nguoi159.FACE:
        if n.startswith(inner) or T[n].startswith('lid'): continue
        a, b = F.pos[n]; wa, wb = (w / max(w.sum(), 1) / .85 for w in (hx(a, T[n]), hx(b, T[n]))); sk.pullers.append((n, a * k, b * k, wa, wb, {a_ for a_, _ in F.riders}.__contains__(n)))
    return W


def look159(p):
    """Đổi các cơ đã kéo thành phép dời và quay của xương mặt chuẩn: đầu và đuôi mỗi xương đi theo trường kéo."""
    sk = p.sk; D = getattr(p, 'mus', None)
    if not D: return
    d = np.array([D.get(n, np.zeros(3)) for n in sk.mus]); at_ = {}
    for n, a, b, wa, wb, rides in sk.pullers:
        da, db = wa @ d, wb @ d; u, v = b - a, b + db - a - da; c = np.cross(u, v); s_ = np.linalg.norm(c) / max(np.linalg.norm(u) * np.linalg.norm(v), 1e-12); R = Rotation.from_rotvec(c / max(np.linalg.norm(c), 1e-12) * np.arcsin(min(s_, 1))).as_matrix() if s_ > 1e-6 else I3; at_[n] = (R, a + da); pa = sk.names[sk.parent[sk.i(n)]]
        if rides or pa not in at_: p.R[n], p.t[n] = R, da
        else: Rp, q = at_[pa]; p.R[n] = Rp.T @ R; p.t[n] = Rp.T @ (a + da - q) - sk.off(n)


def face(p, smile=0, worry=0, frown=0, up=0, squint=0, wide=0, o=0, e=0, m=0, sneer=0, one=0, tension=0):
    """Nét mặt, mỗi cơ kéo đi mấy phần nghìn của đầu. up: nhướng mày; o, e, m: khẩu hình; one: chỉ một bên (+ trái)."""
    sk = p.sk; k = sk.face * .001
    for S, g in SIDES:
        s = 1 + one * g; mv = (lambda n, x, y, z: pull_(p, n + S, A(g * x * k, y * k, z * k))) if sk.full else (lambda n, x, y, z: p.move(n + S, g * x * k, y * k, z * k))
        mv('mayT', -2.4 * frown - .8 * worry, 4.6 * worry * s - 3.0 * frown + 4.2 * up * s, .5 * frown); mv('mayG', -1.0 * frown, 1.2 * worry - 2.2 * frown + 5.0 * up * s - .6 * squint, 0); mv('mayN', 0, -1.6 * worry - .4 * frown + 3.8 * up * s - .5 * smile, 0)
        mv('miD', 0, 1.7 * smile * s + 1.8 * squint - .7 * wide + .5 * frown, .3 * smile); mv('ma', 1.3 * smile * s, 3.6 * smile * s + 1.4 * squint - .5 * o, 2.0 * smile * s - .6 * o); mv('canh', .7 * smile + .8 * sneer + .5 * tension, .7 * smile + 1.8 * sneer, 0)
        mv('mep', 4.0 * smile * s + 2.6 * e - 4.6 * o - .5 * worry, 3.6 * smile * s - 1.8 * worry - 1.0 * frown + .3 * e, -1.8 * smile * s - .8 * e + 2.2 * o); mv('moiT', .5 * smile - 1.2 * o, .7 * smile + .8 * e + 1.5 * sneer - 1.1 * m, -.4 * smile + 2.4 * o - .6 * m); mv('moiD', .5 * smile - 1.2 * o, .4 * smile - 1.0 * e + 1.1 * m + .3 * worry, -.3 * smile + 2.4 * o - .4 * m); mv('cam', 0, .8 * worry + .8 * m + .6 * tension, -.3 * worry)
        p.turn('lid' + S, .08 * squint + .015 * smile - .16 * wide - .05 * up, 0, 0)
    return p


def pull_(p, n, v):
    if not hasattr(p, 'mus'): p.mus = {}
    p.mus[n] = p.mus.get(n, 0) + v


def softly(p, ao):
    """Bóng tối của da mềm lại: san đều với hàng xóm trên lưới, để cận cảnh không lốm đốm."""
    key = np.unique(np.round(p.v / 2e-4).astype(int), axis=0, return_inverse=True)[1].ravel(); own = p.stuff == SKIN; f = key[p.f[own[p.f].all(1)]]; n = key.max() + 1; e = np.concatenate([f[:, :2], f[:, 1:], f[:, [2, 0]]]); L = sparse.coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); L.data[:] = 1; c = np.asarray(L.sum(1)).ravel(); q = np.zeros(n); q[key] = ao; ok = c > 0
    for _ in range(14): q[ok] = (.4 * q + .6 * (L @ q) / np.maximum(c, 1))[ok]
    return np.where(own, q[key], ao)


# ---- tay
def them(h):
    """Thêm mọi xương thân, rồi chia lại sức kéo của mọi phần đã mặc."""
    sk, J, M = h.sk, h.J, h.M; k = h.k * (.96 + .1 * (h.limb - 1)); n0 = len(sk.names); mir = lambda p, g: A(*p) * A(g, 1, 1); fings = {}
    hp, d = J['hand'], h.d2; b = A(.766, .643, 0); b = unit(b - d * (b @ d)); zt = unit(np.cross(b, d)); zt = zt if zt[2] > 0 else -zt; P = lambda a, o, t: hp + (d * a + b * o + zt * t) * k
    for S, g in SIDES:
        fs = []; full = sk.full
        if full:
            for nm, pa, dr, f in HALF: sk.add(nm + S, of_(pa, S), sk.at(dr + S))
            sk.add('van' + S, 'fore' + S, sk.at('fore' + S) * .45 + sk.at('hand' + S) * .55); continue
        for i, (t, L) in enumerate(((.0285, .94), (.0100, 1.03), (-.0085, .97), (-.0262, .78))):      # như hands() của human.py
            q = P(.078, .002, t); ang = .16 + .05 * i; pa = 'hand' + S; r = .0098
            for j, l in enumerate((.040, .027, .021)): u = unit(d * np.cos(ang) - b * np.sin(ang) + zt * (t * .8)); e = q + u * l * L * k; pa = sk.add('%s%d%s' % (NG[i], j + 1, S), pa, mir(q, g), mir(e, g), r * k, (r - .0011) * k); fs.append(pa); q = e; r -= .0011; ang += .22
        T = [P(.018, -.006, .028), P(.046, -.014, .050), P(.072, -.020, .058), P(.094, -.026, .058)]; pa = 'hand' + S
        for j in range(3): pa = sk.add('cai%d%s' % (j + 1, S), pa, mir(T[j], g), mir(T[j + 1], g), (.0140 - .0016 * j) * k, (.0122 - .0015 * j) * k); fs.append(pa)
        fings[S] = fs; sk.cap['hand' + S] = (mir(hp, g), mir(P(.066, 0, 0), g), .024 * k, .027 * k)
        for nm, pa, dr, f in HALF: sk.add(nm + S, of_(pa, S), sk.at(dr + S))
        sk.add('van' + S, 'fore' + S, sk.at('fore' + S) * .45 + sk.at('hand' + S) * .55)
    for nm, pa, dr, f in MID: sk.add(nm, pa, sk.at(dr))
    N = len(sk.names)
    for p in M.parts:
        W = np.pad(p.w, ((0, 0), (0, N - p.w.shape[1])))
        for S, g in SIDES:
            c = [sk.i(n + S) for n in ('fing', 'fing2', 'thumb')]; F = W[:, c].sum(1)
            if F.max() > .02 and not sk.full:
                own = W[:, [sk.i('fore' + S), sk.i('hand' + S)]].sum(1) + F; one_ = F.min() > .98
                if p.f.size: Q = sk.weigh(p, ['fore' + S, 'hand' + S] + fings[S] if not one_ else fings[S], eps=.0032 * k, power=4., soft=3); W[:, c + [sk.i('fore' + S), sk.i('hand' + S)]] = 0; W += Q * own[:, None]
        both = lambda a, b_, x, amt=.85: _half(W, sk.i(a), sk.i(b_), sk.i(x), amt)
        for S, g in SIDES:
            a, e = sk.at('fore' + S), sk.at('hand' + S); t = ((p.v - a) @ (e - a)) / ((e - a) @ (e - a)); i, j = sk.i('fore' + S), sk.i('van' + S); x = W[:, i] * .9 * smooth(.20, .90, t); W[:, i] -= x; W[:, j] += x
            for nm, pa, dr, f in HALF: both(of_(pa, S), dr + S, nm + S)
        for nm, pa, dr, f in MID: both(pa, dr, nm)
        p.w = W
    sk.them = True; 
    def soft(p, ao):
        ao = softly(p, ao)
        if hasattr(h, 'seam'):      # hai mặt da gặp nhau ở cổ: chung một bóng tối
            y, w = h.seam; j = np.flatnonzero((p.stuff == SKIN) & (np.abs(p.v[:, 1] - y) < 2 * w)); T = cKDTree(p.v[j]); d, i = T.query(p.v[j], 40); g = np.exp(-(d / .006) ** 2) * ((p.n[j][i] * p.n[j][:, None]).sum(-1) > .3); a = np.where(g.sum(1) > 1e-6, (ao[j][i] * g).sum(1) / np.maximum(g.sum(1), 1e-6), ao[j]); u = smooth(2 * w, w, np.abs(p.v[j, 1] - y)); ao = ao.copy(); ao[j] = mix(ao[j], a, u)
        return ao
    h.softly = soft
    return n0


def _half(W, a, b, x, amt):
    """Chỗ hai xương cùng kéo thì xương đỡ gánh giúp: khớp gập tròn, không bẹp."""
    t = np.minimum(W[:, a], W[:, b]) * 2 * amt; W[:, a] -= t / 2; W[:, b] -= t / 2; W[:, x] += t


def drive159(p, t, life):
    """Ngón của bộ 159 do nguoi159.py suy ra; ở đây chỉ thêm độ gập riêng từng ngón, chút cựa quậy khi tay buông, và xương đỡ."""
    sk = p.sk; get = lambda n: p.R.get(n, I3); own_ = getattr(p, 'ngon', {}); out = {}
    for S, g in SIDES:
        if p.hold.get(S) is None:
            ax = unit(A(0, .12 * g, 1)) * -g; A1 = Rotation.from_matrix(get('fing' + S)).as_rotvec() @ ax; own = np.array(own_.get(S, (0, 0, 0, 0)), float); own = own + .035 * np.clip(1.15 - A1, 0, 1) * life * np.sin(TAU * t + 1.1 * np.arange(4)); mid = own[1]
            p.R['fing' + S] = get('fing' + S) @ rot(ax, mid); p.R['fing2' + S] = get('fing2' + S) @ rot(ax, mid * 1.1); out[S] = tuple(own - mid * np.array([.90, .97, 1.04, 1.12]))      # ngón giữa là xương cũ, ba ngón kia tính theo nó
        for nm, pa, dr, f in HALF: p.R[nm + S] = part_(get(dr + S), f)
        p.R['van' + S] = part_(twist(get('hand' + S), unit(sk.off('hand' + S))), .55)
    for nm, pa, dr, f in MID: p.R[nm] = part_(get(dr), f)
    p.ngon = out; return p


def drive(p, t=0., life=1.):
    """Suy ra xương thêm từ thế đã đặt. p.ngon = {'L': [bốn độ gập thêm]} chỉnh riêng từng ngón."""
    sk = p.sk; get = lambda n: p.R.get(n, I3)
    if sk.full: look159(p); return drive159(p, t, life)
    for S, g in SIDES:
        a, b, c = (Rotation.from_matrix(get(n + S)).as_rotvec() for n in ('fing', 'fing2', 'thumb')); ax = unit(A(0, .12 * g, 1)) * -g; A1, B1 = a @ ax, b @ ax; own = getattr(p, 'ngon', {}).get(S, (0, 0, 0, 0)); still = np.clip(1.15 - A1, 0, 1) * life
        for i, nm in enumerate(NG):
            q = A1 * (.88, .97, 1.05, 1.14)[i] + own[i] + .035 * still * np.sin(TAU * t + 1.1 * i); q2 = B1 * (.80, .86, .90, .92)[i] + own[i] * 1.15 + .03 * still * np.sin(TAU * t + 1.1 * i + .6); sp = (.055, .012, -.030, -.075)[i] * np.clip(1 - A1, 0, 1)
            p.R[nm + '1' + S] = rot(ax, q) @ rot(unit(A(.766 * g, .643, 0)), -sp * g); p.R[nm + '2' + S] = rot(ax, q2); p.R[nm + '3' + S] = rot(ax, q2 * .62)
        p.R['cai1' + S] = Rotation.from_rotvec(c * .75).as_matrix(); p.R['cai2' + S] = Rotation.from_rotvec(c * .45).as_matrix(); p.R['cai3' + S] = Rotation.from_rotvec(c * .40).as_matrix()
        for nm, pa, dr, f in HALF: p.R[nm + S] = part_(get(dr + S), f)
        p.R['van' + S] = part_(twist(get('hand' + S), unit(sk.off('hand' + S))), .55)
    for nm, pa, dr, f in MID: p.R[nm] = part_(get(dr), f)
    return p


class Clips(bones.Clips):
    """Như Clips cũ, thêm xương phụ và nét mặt. mood[tên động tác] = hàm(p, t)."""
    def __init__(s, sk, mood=None): super().__init__(sk); s.mood = mood or {}

    def bake(s, name, fn, *a, **k):
        s.__dict__.setdefault('goc', {})[name] = fn      # ngoi.py hỏi lại thế đứng
        def g(t):
            p = fn(t); f = s.mood.get(name, s.mood.get('*'))
            if f and hasattr(s.sk, 'face'): f(p, t)
            return drive(p, t) if getattr(s.sk, 'them', False) else p
        super().bake(name, g, *a, **k)


# ---- khẩu hình và nét mặt dùng chung
def lips(p, t, beats=11, amt=1., seed=0.):
    """Môi nói theo hàm: mỗi nhịp một khẩu hình, giữa hai nhịp môi khép."""
    j = Rotation.from_matrix(p.R.get('jaw', I3)).as_rotvec()[0]; x = t * beats; i = np.floor(x); f = np.sin(PI * (x - i)) ** 1.2; r = np.sin((i % beats) * 12.9898 + 4.1 + seed) * 43758.5453 % 1; r = abs(r); v = np.clip(j / .10, 0, 1) * amt
    return face(p, o=v * f * (r > .55), e=v * f * (r < .40) * .9, m=(1 - f) ** 3 * amt * np.clip(v + .25, 0, 1) * .8)


def thu(C, m):
    """Các nét mặt và thế tay để soi thử."""
    def f(**e):
        jaw = e.pop('jaw', 0.); return lambda t: face(m.pose().turn('jaw', jaw), **e)
    C.bake('idle', lambda t: m.pose(), 1.)
    for n, e in dict(cuoi=dict(smile=1., squint=.4), lo=dict(worry=1., wide=.5, jaw=.03), can=dict(frown=1., tension=1., squint=.5), ngac=dict(up=1., wide=1., o=.5, jaw=.14), a=dict(jaw=.17, e=.3), o=dict(o=1., jaw=.09), e=dict(e=1., jaw=.05), m=dict(m=1.), nham=dict(squint=7.)).items(): C.bake(n, f(**e), 1.)
    # cổ và vai: quay đầu, ngửa, cúi, nhún vai
    for n, e in dict(quay=dict(neck=(0, .45, 0), head=(0, .50, 0)), ngua=dict(neck=(-.22, 0, 0), head=(-.28, 0, 0)), cui=dict(neck=(.25, 0, 0), head=(.30, 0, 0)), nhun=dict(claviL=(0, 0, .28), claviR=(0, 0, -.28))).items():
        def g(t, e=e):
            p = m.pose()
            for b, r in e.items(): p.turn(b, *r)
            return p
        C.bake(n, g, 1.)
