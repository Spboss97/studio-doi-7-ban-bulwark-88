"""Bộ xương người chuẩn, 159 xương của Rigify "Human" (BO-XUONG-NGUOI.md): tên, cha con, chỗ đặt, da nào theo xương nào, và cách suy ra xương mới từ thế cũ.
human.py gọi tới đây khi dựng người. Ba việc:
  table()        bảng 159 xương: tên Rigify, cha, xương cũ mà nó lấy da
  Full.spread()  chia da của xương cũ cho xương mới; xương mới đứng yên thì da nằm đúng chỗ cũ
  Full.drive()   suy ra ba đốt của năm ngón từ fing, fing2, thumb; giữ môi dưới, cằm, lưỡi theo hàm và mí dưới đứng yên, dù cha của chúng trong Rigify là xương khác"""
import json, os, re, sys
import numpy as np
from scipy import sparse
from scipy.optimize import minimize
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation
from clay import A, unit, rot, smooth, SKIN, HAIR, CLOTH, LEATHER

I3 = np.eye(3); SIDES = (('L', 1), ('R', -1)); HERE = os.path.dirname(os.path.abspath(__file__))
from ten_xuong import RIG, OLD, game, RIGIFY, PARENT, SEG, NEW
FING = ('f_index', 'f_middle', 'f_ring', 'f_pinky')


def takes(n):
    """Xương cũ mà xương mới n lấy da."""
    side = 'L' if '_L' in n else 'R'
    if n.startswith('pelvis'): return 'hips'
    if n == 'spine_002': return 'spine'
    if n == 'spine_005': return 'neck'
    if n.startswith('breast'): return 'chest'
    if n.startswith(('palm', 'f_', 'thumb')): return 'hand' + side
    if n.startswith('heel'): return 'foot' + side
    if n.startswith('lid_T'): return 'lid' + side
    if n.startswith(('lip_B', 'chin', 'teeth_B', 'tongue')): return 'jaw'
    return 'head'


TAKES = {n: takes(n) for n in NEW}; FACE = [n for n in NEW if TAKES[n] in ('head', 'jaw', 'lidL', 'lidR')]
FAR = {n: n for n in ()}      # lưới xa: xương mặt và đốt ngón trả da về xương cũ
for n in NEW:
    if n in FACE: FAR[n] = TAKES[n]
    elif n.startswith('palm'): FAR[n] = TAKES[n]
    elif n.startswith('f_') or n.startswith('thumb'): S_ = n[-1]; FAR[n] = 'thumb' + S_ if n[0] == 't' else ('fing' if '_01_' in n else 'fing2') + S_


def other(n):
    """Tên xương ở bên kia người."""
    if n[-1] in 'LR' and not n[-2:-1].isupper(): return n[:-1] + {'L': 'R', 'R': 'L'}[n[-1]]
    m = re.match(r'(.*_)([LR])(_\d+)$', n); return m[1] + {'L': 'R', 'R': 'L'}[m[2]] + m[3] if m else n


# ---- chỗ của xương mặt trong hệ đầu
def seat(p):
    """Từ mặt mẫu của Rigify sang hệ đầu của head.py."""
    x, y, z = p[0], p[2], -p[1]; s = np.sign(x); X = np.interp(abs(x), [0, .0176, .0352, .0516, .0768, .0919, .121], [0, .0128, .0250, .0325, .0520, .0735, .0880]); Y = np.interp(y, [1.7392, 1.7692, 1.8074, 1.845, 1.8622, 1.8941, 1.9093, 1.9255, 1.9756], [-.018, .010, .0375, .069, .084, .1085, .1265, .1375, .180]); return A(s * X, Y, (z - .031) * .83 - .010)


REACH = dict(nose=.0085, lip=.0062, chin=.0110, ear=.0110, brow=.0070, lid=.0048, forehead=.0170, temple=.0170, jaw=.0140, cheek=.0135, teeth=.008, tongue=.010)      # bán kính kéo da quanh đoạn xương


def fist(sl):
    """Giải một nắm tay: góc ba đốt của bốn ngón và phép quay ba đốt ngón cái, trong hệ bàn tay (dọc ngón, mu tay, ngang), khi cán lệch sl đơn vị dọc ngón cho mỗi đơn vị ngang."""
    out = []
    for i, (t, L) in enumerate(((.0285, .94), (.0100, 1.03), (-.0085, .97), (-.0262, .78))):
        Rs = .0130 - (.005 * np.clip((-sl - .16) / .32, 0, 1) if i == 3 else 0)      # ngón út ngắn, cán chéo thì nó chỉ gác lên trên: thịt lún xuống mấy milimét để nó vòng qua được
        C = np.array([.082 + sl * t * 1.3, -.024]); q = np.array([.078, .002]); ang = .16 + .05 * i; th = []
        for j, l in enumerate((.040, .027, .021)):
            l = l * L; R = Rs + .0092 - .0011 * j; u = lambda x: np.array([np.cos(x), -np.sin(x)]); near = np.linalg.norm(q - C) < R * 1.08
            def gap(x): e = q + u(x) * l; t_ = np.clip((C - q) @ u(x), 0, l); return np.linalg.norm(e - C) - R if near or j == 2 else np.linalg.norm(q + u(x) * t_ - C) - R
            x = ang - .1; top = ang + (1.35, 1.75, 1.15)[j]
            while x < top and gap(x) > 0: x += .02
            th.append(min(x, top) - ang); q = q + u(x) * l; ang = x + .22
        out.append(th)
    Rs = .0130      # ngón cái: từ phía kia của cán khép lại
    T = np.array([(.018, -.006, .028), (.046, -.014, .050), (.072, -.020, .058), (.094, -.026, .058)]); D = np.diff(T, axis=0); ax = unit(np.array([-sl, 0, -1.])); c = np.array([.082, -.024, 0]); goal = np.array([.082 + sl * .044 + .002, -.024 - Rs - .0095, .044])
    def walk(x):
        R = I3; q = T[0]; P = [q]
        for j in range(3): R = R @ Rotation.from_rotvec(x[3 * j:3 * j + 3]).as_matrix(); P.append(q + R @ D[j]); q = P[-1]
        return np.array(P)
    def cost(x):
        P = walk(x); Q = np.concatenate([P[:-1] + (P[1:] - P[:-1]) * f for f in (.25, .5, .75, 1.)]) - c; dist = np.linalg.norm(Q - (Q @ ax)[:, None] * ax, axis=1); bend = np.linalg.norm(x.reshape(3, 3), axis=1); return 1e4 * (np.maximum(Rs + .0095 - dist, 0) ** 2).sum() + 9e3 * ((P[3] - goal) ** 2).sum() + 2e4 * (np.maximum(.036 - P[2:, 2], 0) ** 2).sum() + .03 * (x ** 2).sum() + 2 * (np.maximum(bend - (1.0, .9, 1.1), 0) ** 2).sum()
    x = min((minimize(cost, np.r_[0, y0, z0, 0, 0, z1, 0, 0, z1], method='L-BFGS-B') for y0 in (0., .5) for z0 in (0., -.5, -.9) for z1 in (0., .3)), key=lambda r: r.fun).x      # chỉ số 2 quay quanh trục cán: âm là khép về phía lòng tay
    return out, x.reshape(3, 3).tolist()


SLOPES = np.arange(-8, 9) * .08; NAM = os.path.join(HERE, 'tay_nam.json')      # python3 nguoi159.py nam: giải lại


class Full:
    def __init__(s, h):
        s.h = h; s.sk = h.sk; s.idle = set(NEW); s.pos = {}; s.solved = {}
        for n in FACE: s.pos[n] = tuple(seat(q) for q in SEG[n])
        s.pos['face'] = (A(0, .040, .020), A(0, .110, .020)); s.pos.update(teeth_T=(A(0, .044, .066), A(0, .044, .040)), teeth_B=(A(0, .032, .064), A(0, .032, .038)), tongue=(A(0, .036, .058), A(0, .038, .044)), tongue_001=(A(0, .038, .044), A(0, .036, .028)), tongue_002=(A(0, .036, .028), A(0, .026, .018)))

    # -- dựng
    def hand_frame(s):
        h = s.h; k = h.k * (.96 + .1 * (h.limb - 1)); d = h.d2; b = A(.766, .643, 0); b = unit(b - d * (b @ d)); zt = unit(np.cross(b, d)); zt = zt if zt[2] > 0 else -zt; return h.J['hand'], d, b, zt, k

    def fingers(s):
        """Đầu, đuôi và bán kính ba đốt của năm ngón bên trái, như hands() đã nặn."""
        H, d, b, zt, k = s.hand_frame(); P = lambda a, o, t: H + (d * a + b * o + zt * t) * k; out = {}
        for i, (t, L) in enumerate(((.0285, .94), (.0100, 1.03), (-.0085, .97), (-.0262, .78))):
            q = P(.078, .002, t); ang = .16 + .05 * i; r = .0098
            for j, l in enumerate((.040, .027, .021)): e = q + unit(d * np.cos(ang) - b * np.sin(ang) + zt * (t * .8)) * l * L * k; out['%s_%02d_' % (FING[i], j + 1)] = (q, e, r * k, (r - .0011) * k); q = e; r -= .0011; ang += .22
            out['palm_%02d_' % (i + 1)] = (P(.018, .0, t * .72), P(.078, .002, t), .013 * k, .013 * k)
        T = [P(.018, -.006, .028), P(.046, -.014, .050), P(.072, -.020, .058), P(.094, -.026, .058)]
        for j in range(3): out['thumb_%02d_' % (j + 1)] = (T[j], T[j + 1], (.0140 - .0016 * j) * k, (.0122 - .0015 * j) * k)
        return out

    def add(s):
        """Thêm những xương còn thiếu. Xương cũ đã có cha đúng (human.py)."""
        h, sk, J, k = s.h, s.sk, s.h.J, s.h.k; F = s.fingers(); up = h.up; todo = [n for n in NEW if not sk.has(n)]
        def place(n):
            side = '_L' in n; m = A(1 if side else -1, 1, 1)
            if n in s.pos: a, b = s.pos[n]; o = J['head']; return o + a * h.hk, o + b * h.hk, .01 * h.hk, None
            q = n[:-1]
            if q in F: a, b, r, r2 = F[q]; return a * m, b * m, r, r2
            if q == 'pelvis_': return A(.020 * k, up(.955), .010 * k) * m, A(.110 * k, up(1.03), .045 * k) * m, .06 * k, None
            if q == 'breast_': return A(.070 * h.wide * k, up(1.300), .050 * k) * m, A(.070 * h.wide * k, up(1.300), .125 * k) * m, .05 * k, None
            if q == 'heel_02_': return A(J['foot'][0] - .030 * k, .004 * k, J['foot'][2] - .035 * k) * m, A(J['foot'][0] + .030 * k, .004 * k, J['foot'][2] - .035 * k) * m, .03 * k, None
            raise KeyError(n)
        while todo:
            n = next(n for n in todo if sk.has(PARENT[n])); todo.remove(n); a, b, r, r2 = place(n); sk.add(n, PARENT[n], a, b, r, r2)
        s.after()

    def after(s):
        """Những xương phải tự theo một xương khác cha mình."""
        root = {}
        def anchor(n): return TAKES.get(n, n) if n in TAKES else n
        s.riders = []
        for n in FACE:
            pa = PARENT[n]; have = anchor(pa) if pa in TAKES else pa; have = 'head' if have == 'face' else have
            if TAKES[n] != have and n != 'face': s.riders.append((n, TAKES[n]))

    def seat_face(s, clay, e, q):
        """Sau khi nặn mặt: đưa xương mặt về đúng da của mặt này. clay: đất trong hệ đầu; e: tâm mắt; q: số đo mặt."""
        sk, hk, o = s.sk, s.h.hk, s.h.J['head']; dy = e[1] - .1085; ex = e[0] / .0325; mw = q.get('mouthw', 1.); my = -.006 * (q.get('long', 1.) - 1); inner = ('face', 'teeth', 'tongue')
        def fit(n, p):
            p = p.copy()
            if n.startswith(('lid', 'brow')): p = p + A(p[0] * (ex - 1), dy, 0)
            if n.startswith('lid'):       # đúng mép mí của mặt này
                g = np.sign(p[0]); r = .0158 * q.get('eye', 1.); u = np.clip((p[0] * g - e[0]) / (.0165), -1, 1); p = A(g * (e[0] + u * r * .98), e[1] + (.0072 if '_T_' in n else -.0062) * (1 - u * u) * r / .0158 - .0004, e[2] + r)
            if n.startswith('lip'): p = p + A(p[0] * (mw - 1), my, 0)
            if n.startswith('jaw') and p[0] != 0: p = p * A(q.get('jaw', 1.), 1, 1)
            mid = abs(p[0]) < 1e-6; w = clay.onto(p[None], -.0012)[0] if n.startswith(('ear', 'temple', 'jaw', 'forehead', 'cheek')) or abs(p[0]) > .05 else clay.hit(A(p[0], p[1], .20)[None], A(0, 0, -1), -.0012)[0]; return A(0, w[1], w[2]) if mid else w
        for n in FACE:
            if n.startswith(inner): continue
            a, b = s.pos[n]; s.pos[n] = fit(n, a), fit(n, b)
        s.put_face()

    def put_face(s):
        sk, hk, o = s.sk, s.h.hk, s.h.J['head']
        for n in FACE: a, b = s.pos[n]; sk.pos[sk.i(n)] = o + a * hk; sk.cap[n] = (o + a * hk, o + b * hk, .01 * hk, .01 * hk)

    def ends(s):
        """Đuôi của xương mặt và ngón, cho tệp Blender."""
        return {n: [round(float(x), 5) for x in s.sk.cap[n][1]] for n in NEW}

    # -- chia da
    def spread(s, p):
        """p.w đang chia cho xương cũ (và xương riêng của người đó); chia tiếp cho xương mới mà không đổi tổng của từng xương cũ."""
        if getattr(p, 'spread', False) or not len(p.v): return
        p.spread = True; sk = s.sk; N = len(sk.names); W = p.w = np.pad(p.w, ((0, 0), (0, N - p.w.shape[1]))); I = sk.i; k = s.h.k; up = s.h.up; J = s.h.J; v = p.v; soft_ = np.isin(p.stuff, (SKIN, CLOTH, LEATHER, HAIR)); home = np.arange(N)
        for n in NEW: home[I(n)] = I(TAKES[n])
        # tối đa bốn xương cũ mỗi điểm, như save() vẫn làm
        if (np.count_nonzero(W > 0, axis=1) > 4).any(): o = np.argsort(-W, 1)[:, 4:]; np.put_along_axis(W, o, 0, 1); W *= 1 / np.maximum(W.sum(1, keepdims=True), 1e-9)
        def give(n, w):      # n lấy một phần w của xương cũ của nó
            a = W[:, I(TAKES[n])]; x = a * np.clip(w, 0, 1); W[:, I(n)] += x; W[:, I(TAKES[n])] = a - x
        for S, g in SIDES:
            if W[:, I('hips')].any(): give('pelvis_%s' % S, .75 * soft_ * smooth(.015 * k, .090 * k, v[:, 0] * g) * smooth(up(.78), up(.88), v[:, 1]) * smooth(up(1.09), up(1.00), v[:, 1]))
            if W[:, I('chest')].any(): c = A(g * .070 * s.h.wide * k, up(1.300), .10 * k); give('breast_%s' % S, .90 * soft_ * np.exp(-(((v - c) / (A(.060, .062, .070) * k)) ** 2).sum(1) ** 1.3))
            if W[:, I('foot' + S)].any(): give('heel_02_%s' % S, .85 * soft_ * smooth(.012 * k, -.030 * k, v[:, 2] - J['foot'][2]) * smooth(.085 * k, .040 * k, v[:, 1]))
        if W[:, I('spine')].any(): give('spine_002', .95 * soft_ * smooth(up(1.09), up(1.16), v[:, 1]))
        if W[:, I('neck')].any(): a, b = J['neck'], J['head']; t = (v - a) @ (b - a) / ((b - a) @ (b - a)); give('spine_005', .95 * soft_ * smooth(.25, .65, t))
        s.spread_hands(p, W); s.spread_face(p, W, home)
        # bốn xương mỗi điểm: mỗi xương cũ giữ ít nhất một chỗ, tổng của nó không đổi
        many = np.flatnonzero(np.count_nonzero(W > 1e-5, axis=1) > 4)
        if len(many):
            for S, g in SIDES:      # các đốt ngón gập khác nhau nên mỗi đốt tính riêng, trừ xương lòng bàn tay
                for n in NEW:
                    if n.endswith(S) and n.startswith(('f_', 'thumb')): home[I(n)] = I(n)
            Q = W[many]; grp = np.zeros((len(many), N)); np.add.at(grp.T, home, Q.T); lead = np.zeros_like(Q, bool)
            for g_ in np.unique(home[np.flatnonzero(Q.any(0))]): c = np.flatnonzero(home == g_); lead[np.arange(len(Q)), c[Q[:, c].argmax(1)]] = grp[:, g_] > 1e-5
            o = np.argsort(-(Q + lead * 10), 1)[:, :4]; R = np.zeros_like(Q); np.put_along_axis(R, o, np.take_along_axis(Q, o, 1), 1); new = np.zeros_like(grp); np.add.at(new.T, home, R.T); R *= np.divide(grp, new, out=np.zeros_like(grp), where=new > 1e-9)[:, home]; W[many] = R / R.sum(1, keepdims=True)

    def short(s, o, w):
        """Số gọn cho save(): tổng của từng xương cũ tròn 1/128 như trước, phần chia bên trong mịn hơn."""
        home = np.arange(len(s.sk.names)); I = s.sk.i
        for n in NEW:
            if not n.startswith(('f_', 'thumb')): home[I(n)] = I(TAKES[n])
        g = home[o]; T = (w[:, None, :] * (g[:, None, :] == g[:, :, None])).sum(2); return np.round(w * np.divide(np.round(T * 128), T, out=np.zeros_like(T), where=T > 1e-9) * 16)

    def spread_hands(s, p, W):
        sk, I = s.sk, s.sk.i; H, d, b, zt, k = s.hand_frame(); v = p.v
        for S, g in SIDES:
            c = [I(n + S) for n in ('fing', 'fing2', 'thumb')]; F = W[:, c].sum(1); hd = I('hand' + S); m = A(g, 1, 1); q = (v * m - H) / k; a, o, t = q @ d, q @ b, q @ zt
            names = [game('%s.%02d.%s' % (f, j, S)) for f in FING + ('thumb',) for j in (1, 2, 3)]; ids = np.array([I(n) for n in names])
            if F.max() > .02:
                key = np.unique(np.round(v / 2e-4).astype(int), axis=0, return_inverse=True)[1].ravel(); n = key.max() + 1; f = key[p.f]; e = np.concatenate([f[:, :2], f[:, 1:]]); lab = connected_components(sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)))[1][key]; own = W[:, hd] + F; hard = np.ones(lab.max() + 1, bool); np.logical_and.at(hard, lab, F > .999); touch = np.zeros(lab.max() + 1, bool); np.logical_or.at(touch, lab, F > .02)
                dist = lambda x: np.array([np.linalg.norm(x - (sk.cap[n][0] + (sk.cap[n][1] - sk.cap[n][0]) * np.clip((x - sk.cap[n][0]) @ (sk.cap[n][1] - sk.cap[n][0]) / ((sk.cap[n][1] - sk.cap[n][0]) @ (sk.cap[n][1] - sk.cap[n][0])), 0, 1)[:, None]), axis=1) for n in names]).T
                for l in np.flatnonzero(hard):      # móng, vảy giáp: cả miếng theo một đốt
                    j = lab == l; W[j] = 0; W[j, ids[dist(v[j].mean(0)[None])[0].argmin()]] = 1
                j = touch[lab] & ~hard[lab]
                if j.any():
                    P = lambda a, o, t: (H + (d * a + b * o + zt * t) * k) * m; keep = sk.cap['hand' + S]; sk.cap['hand' + S] = (H * m, P(.066, 0, 0), .024 * k, .027 * k); Q = sk.weigh(p, ['hand' + S] + names, eps=.0032 * k, power=4., soft=3, true=True); sk.cap['hand' + S] = keep; f_ = 1 - smooth(.002, .022, a)[:, None]; x_ = (Q[:, ids] * f_).sum(1); Q[:, ids] *= 1 - f_; Q[:, hd] += x_; W[j, hd] = 0; W[np.ix_(j, c)] = 0; W[j] += Q[j] * own[j, None]
            x = W[:, hd].copy()
            if x.max() > .02 and np.isin(p.stuff[x > .02], (SKIN, LEATHER, CLOTH)).any():
                T = np.array([.0262, .0085, -.0100, -.0285]); u = np.clip(np.interp(-t, T * -1, np.arange(4)), 0, 3); i = np.minimum(u.astype(int), 2); fr = u - i; amt = .85 * smooth(.012, .058, a) * np.isin(p.stuff, (SKIN, LEATHER, CLOTH)) * (np.linalg.norm(q - A(a * 0 + .05, 0, 0)[:, None].T if False else np.stack([a - .05, o, t], 1), axis=1) < .085); pal = np.array([I('palm_%02d_%s' % (z, S)) for z in (1, 2, 3, 4)]); r = np.arange(len(v)); y = x * amt; W[r, pal[i]] += y * (1 - fr); W[r, pal[i + 1]] += y * fr; W[:, hd] -= y

    def spread_face(s, p, W, home):
        sk, I = s.sk, s.sk.i; hk, o = s.h.hk, s.h.J['head']; hj = W[:, [I('head'), I('jaw')]].sum(1) + W[:, I('lidL')] + W[:, I('lidR')]
        if hj.max() < .02: return
        v = (p.v - o) / hk; part = getattr(p, 'mouth', None)
        if part:      # răng và lưỡi
            if part == 'tongue': t = np.interp(v[:, 2], [.024, .036, .044, .056], [2, 1, 1, 0]); c = [I(n) for n in ('tongue', 'tongue_001', 'tongue_002')]; W[:] = 0; [W.__setitem__((slice(None), c[i]), np.clip(1 - np.abs(t - i), 0, 1)) for i in range(3)]
            else: W[:] = 0; W[:, I(part)] = 1
            return
        flesh = getattr(p, 'flesh', False) * np.ones(len(v)) if getattr(p, 'flesh', False) else (p.stuff == HAIR) * smooth(.066, .058, v[:, 1]) * smooth(.020, .045, v[:, 2])      # râu cũng theo môi, cằm
        if not flesh.any(): return
        G = {}
        for n in FACE:
            fam = n.split('_')[0]
            if fam in ('face', 'teeth', 'tongue'): continue
            a, b = s.pos[n]; L = b - a; q = v - a; t = np.clip(q @ L / max(L @ L, 1e-9), 0, 1); x = np.linalg.norm(q - t[:, None] * L, axis=1) / REACH[fam]; w = np.exp(-x ** 2.4)
            if a[0] or b[0]: g = np.sign(a[0] + b[0]); w = w * smooth(-.0025, .0025, v[:, 0] * g)      # không kéo sang nửa mặt bên kia
            G.setdefault(TAKES[n], []).append((n, w * (.55 if fam in ('forehead', 'temple', 'jaw', 'cheek') else 1)))
        for of, L in G.items():
            a = W[:, I(of)].copy()
            if not a.any(): continue
            R = np.array([w for _, w in L]).T; R = R ** 1.3 * np.array([1.8 if n.startswith('nose_0') else 1. for n, _ in L]); tot = R.sum(1); lid = of.startswith('lid'); full = np.maximum(tot, .02 if lid else 1.) / (.92 if lid else .90); R = R / full[:, None] * flesh[:, None]
            if lid:      # đốt đầu của mí trên chính là lidL, lidR
                n0 = of; q0, q1 = [seat(z) for z in SEG[n0]]; e0 = s.pos['lid_T_%s_001' % of[-1]][0]; g = np.sign(e0[0]); R *= smooth(e0[0] * g + .003, e0[0] * g - .003, v[:, 0] * g)[:, None]
            for i, (n, _) in enumerate(L): W[:, I(n)] += a * R[:, i]
            a = np.maximum(a * (1 - R.sum(1)), 0)
            if of == 'head': f = a * flesh * .8 * smooth(.0, .035, v[:, 2]) * smooth(.185, .165, v[:, 1]); W[:, I('face')] += f; a = a - f
            W[:, I(of)] = a

    # -- thế
    def wrap(s, slope):
        """Góc ba đốt của năm ngón ôm một cán bán kính 13 mm nằm chéo trong lòng bàn tay."""
        if not s.solved: q = json.load(open(NAM)); _, d, b, zt, _k = s.hand_frame(); B = np.stack([d, b, zt], 1); s.solved = np.array(q['ngon']), np.array(q['cai']) @ B.T * np.linalg.det(B)
        x = np.clip((slope - SLOPES[0]) / .08, 0, len(SLOPES) - 1.001); i = int(x); f = x - i; return [a[i] * (1 - f) + a[i + 1] * f for a in s.solved]

    def drive(s, p):
        sk = p.sk; get = lambda n: p.R.get(n, I3)
        _, d, b, zt, _k = s.hand_frame()
        for S, g in SIDES:
            if not any(n + S in p.R for n in ('fing', 'fing2', 'thumb')): continue
            v1, v2, v3 = (Rotation.from_matrix(get(n + S)).as_rotvec() for n in ('fing', 'fing2', 'thumb')); ax = unit(np.cross(d, -b)); mr = A(1, g, g); hinge = ax * mr; A1, B1 = v1 @ hinge, v2 @ hinge; own = getattr(p, 'ngon', {}).get(S, (0, 0, 0, 0)); held = p.hold.get(S)
            if held is not None: th, tm = s.wrap(held); f = np.clip(A1 / 1.25, 0, 1.06)
            back = unit(b * A(g, 1, 1))
            for i, nm in enumerate(FING):
                if held is not None: a = [x * f for x in th[i]]; sp = 0.
                else: a = [A1 * (.90, .97, 1.04, 1.12)[i] + own[i], B1 * (.82, .87, .91, .94)[i] + own[i] * 1.1]; a.append(a[1] * .62); sp = (.050, .010, -.030, -.070)[i] * np.clip(1 - A1, 0, 1)
                for j in range(3):
                    n = game('%s.%02d.%s' % (nm, j + 1, S))
                    if j < 2 and i == 1 or n not in p.R: p.R[n] = rot(hinge, a[j]) @ (rot(back, sp * g) if j == 0 and sp else I3)
            for j in range(3):
                n = game('thumb.%02d.%s' % (j + 1, S)); c = tm[j] * mr * f if held is not None else v3 * (.75, .45, .40)[j]
                if j == 0 or n not in p.R: p.R[n] = Rotation.from_rotvec(c).as_matrix()
        for n, of in s.riders: s.ride(p, n, of)
        return p

    def chain(s, p, b):
        """Phép dời của xương b so với đầu: quay, chỗ (lúc nghỉ đo từ khớp đầu)."""
        sk = s.sk; path = []
        while b != 'head': path.append(b); b = sk.names[sk.parent[sk.i(b)]]
        R, q = I3, np.zeros(3); far = False
        for n in reversed(path): q = q + R @ (sk.off(n) + p.t.get(n, 0)); far |= n in p.R or n in p.t; R = R @ p.R.get(n, I3)
        return R, q, far

    def ride(s, p, n, of):
        sk = s.sk; pa = sk.names[sk.parent[sk.i(n)]]; F, f, m1 = s.chain(p, of); P, q, m2 = s.chain(p, pa)
        if not (m1 or m2): return
        own = p.R.get(n, I3); t = p.t.get(n, np.zeros(3)); rest = sk.at(n) - sk.at(of); p.R[n] = P.T @ F @ own; p.t[n] = P.T @ (f + F @ (rest + t) - q) - sk.off(n)


def table():
    """159 dòng: tên trong game, tên Rigify, cha trong game, xương cũ mà nó lấy da."""
    return [(game(q[0]), q[0], PARENT[game(q[0])], TAKES.get(game(q[0]), '')) for q in RIG]


if __name__ == '__main__':
    if sys.argv[1:] == ['nam']: from multiprocessing import Pool; r = Pool(4).map(fist, SLOPES.tolist()); json.dump(dict(ngon=np.round([q[0] for q in r], 4).tolist(), cai=np.round([q[1] for q in r], 4).tolist()), open(NAM, 'w')); sys.exit()
    for q in table(): print('%-16s %-16s < %-16s %s' % q)
    print(len(RIG), 'xương', len(NEW), 'mới')
