"""Bones of the lord of the deep and how his skin hangs on them. Places in the units of the pictures; S_ turns them into metres."""
import numpy as np, than; from than import J, FING, TEN, RIBS, w2p, TL; from nen import sm; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix, diags
S_ = .36; ax = lambda v: np.stack([np.asarray(v)[..., 0], np.asarray(v)[..., 2], -np.asarray(v)[..., 1]], -1); SIDE = ('_L', '_R'); NAMES, PAR, POS = [], [], []; IX = {}
def add(n, up, p): IX[n] = len(NAMES); NAMES.append(n); PAR.append(IX[up] if up else -1); POS.append(np.array(p, float))
add('Root', None, (0, 0, 0)); [add(a, b, J[c]) for a, b, c in (('Pelvis', 'Root', 'pelvis'), ('Spine', 'Pelvis', 'spine'), ('Chest', 'Spine', 'chest'), ('Neck', 'Chest', 'neck'), ('Head', 'Neck', 'head'), ('Jaw', 'Head', 'jaw'))]
FN = ('Index', 'Middle', 'Little', 'Thumb'); TS = ('F', 'S', 'B'); TA = (.95, 1.5, 2.05); NTB = dict(A=6, B=6, C=6, D=4); WT = (.06, .36, .68)
def ringp(a, z, k=0.): r = 1.0 + k; return (than.BE[0] * np.sin(a) * r, -than.BE[1] * np.cos(a) * r, z)
for s, sg in zip(SIDE, (1, -1)):
    m = lambda p: np.array(p, float) * [sg, 1, 1]
    for a, b, c in (('Clavicle', 'Chest', 'clav'), ('UpperArm', 'Clavicle_', 'arm'), ('Elbow', 'UpperArm_', 'elbow'), ('Forearm', 'UpperArm_', 'elbow'), ('Pauldron', 'Clavicle_', 'arm')): add(a + s, b[:-1] + s if b[-1] == '_' else b, m(J[c]))
    add('ForearmTwist' + s, 'Forearm' + s, m(np.array(J['elbow']) * .45 + np.array(J['wrist']) * .55)); add('Hand' + s, 'Forearm' + s, m(J['wrist']))
    for n in FN: [add('%s%d%s' % (n, i + 1, s), 'Hand' + s if i == 0 else '%s%d%s' % (n, i, s), m(FING[n][i])) for i in range(3)]
    for a, b, c in (('Thigh', 'Pelvis', 'thigh'), ('Knee', 'Thigh_', 'knee'), ('Calf', 'Thigh_', 'knee'), ('Foot', 'Calf_', 'ankle'), ('Toe', 'Foot_', 'ball')): add(a + s, b[:-1] + s if b[-1] == '_' else b, m(J[c]))
    for t, a in zip(TS, TA): add('Tasset%s0%s' % (t, s), 'Pelvis', m(ringp(a, 4.95, .10))); add('Tasset%s1%s' % (t, s), 'Tasset%s0%s' % (t, s), m(ringp(a, 4.35, .30)))
    for k in 'ABCD': [add('Tent%s%d%s' % (k, i, s), 'Head' if i == 0 else 'Tent%s%d%s' % (k, i - 1, s), m(TEN[k][i + 1][:3])) for i in range(NTB[k])]
    add('Wing' + s, 'Chest', m(J['wing']))
    for r in range(7): [add('Rib%d%d%s' % (r, i, s), 'Wing' + s if i == 0 else 'Rib%d%d%s' % (r, i - 1, s), m(w2p(RIBS[r][int(round(t * 39))]))) for i, t in enumerate(WT)]
add('Tabard', 'Pelvis', (0, -1.12, 4.80)); CX = dict(Front=np.linspace(-.62, .62, 5), Rear=np.linspace(-.78, .78, 5)); CZ = (4.90, 4.10, 3.30, 2.50, 1.70)
def cy(k, z): t = (5 - z) / 3.6; return -(.97 + .10 * t) if k == 'Front' else .93 + .22 * t
for k in CX:
    for c in range(5): [add('%s%d%d' % (k, c, r), 'Pelvis' if r == 0 else '%s%d%d' % (k, c, r - 1), (CX[k][c], cy(k, CZ[r]), CZ[r])) for r in range(4)]
N = len(NAMES); PAR = np.array(PAR); POS = np.array(POS); OFF = POS - np.where(PAR[:, None] >= 0, POS[np.maximum(PAR, 0)], 0); P_M = ax(POS) * S_
# ==== weights
def seg(P, a, b): a, b = np.array(a, float), np.array(b, float); g = b - a; t = np.clip((P - a) @ g / (g @ g), 0, 1); return np.linalg.norm(P - a - t[:, None] * g, axis=1), t
def chain(s, at, wide):      # how much of each link: s = way along, at = where links begin (first one from the start on)
    k = np.stack([sm(a - w, a + w, s) for a, w in zip(at, wide)] + [0 * s], 1); return k[:, :-1] - k[:, 1:] if len(at) > 1 else k[:, :1]
class W:
    def __init__(s, n): s.w = np.zeros((n, N))
    def add(s, k, v): s.w[:, IX[k]] += v
def torso_w(P):
    o = W(len(P)); x = np.abs(P[:, 0]); z = P[:, 2]; Q = np.c_[x, P[:, 1:]]; sh, el, wr = [np.array(J[k]) for k in ('arm', 'elbow', 'wrist')]; dA = seg(Q, sh, el)[0] - .46; q = (Q - [0, .12, 6.85]) / [1.42, 1.02, 1.45]; dT = (np.linalg.norm(q, axis=1) - 1) * 1.05; arm = sm(-.30, .34, dT - dA) * sm(1.0, 1.65, x); arm = np.maximum(arm, sm(2.0, 2.3, x))
    fw = (wr - el) / np.linalg.norm(wr - el); uw = (el - sh) / np.linalg.norm(el - sh); t = (Q - el) @ ((fw + uw) / np.linalg.norm(fw + uw)); up, fo = 1 - sm(-.42, .02, t), sm(-.02, .42, t); tw = sm(.35, .85, (Q - el) @ fw); cl = sm(.35, 1.5, x) * sm(6.5, 7.35, z) * .62
    sp = 1 - sm(4.9, 5.75, z), sm(5.75, 6.75, z), sm(7.75, 8.25, z) * sm(1.1, .6, x), sm(8.2, 8.65, z) * sm(1.1, .6, x); body = 1 - arm
    o.add('Pelvis', body * sp[0]); o.add('Spine', body * (1 - sp[0]) * (1 - sp[1])); ch = body * sp[1] * (1 - sp[2]); o.add('Neck', body * sp[1] * sp[2] * (1 - sp[3])); o.add('Head', body * sp[1] * sp[2] * sp[3])
    for s, k in zip(SIDE, (P[:, 0] >= 0, P[:, 0] < 0)): [o.add(n + s, v * k) for n, v in (('Clavicle', ch * cl), ('UpperArm', arm * up), ('Elbow', arm * (1 - up - fo)), ('Forearm', arm * fo * (1 - tw)), ('ForearmTwist', arm * fo * tw))]
    o.add('Chest', ch * (1 - cl)); return o.w
def leg_w(P):
    o = W(len(P)); z = P[:, 2]; th = sm(5.05, 4.30, z + .35 * sm(.55, -.1, P[:, 0])); kn = 1 - sm(2.62, 3.02, z), sm(2.98, 3.38, z); an = sm(1.32, .82, z); ba = np.array(J['ball']); to = sm(-.16, .24, (P - ba) @ [.15, -.99, 0]) * sm(1.0, .7, z)
    o.add('Pelvis', 1 - th); o.add('Thigh_L', th * kn[1]); o.add('Knee_L', th * (1 - kn[0] - kn[1])); o.add('Calf_L', th * kn[0] * (1 - an)); o.add('Foot_L', th * kn[0] * an * (1 - to)); o.add('Toe_L', th * kn[0] * an * to); return o.w
def hand_w(P):
    o = W(len(P)); wr = np.array(J['wrist']); h = sm(-.18, .20, (P - wr) @ than.AX); D, R, L = [], [], []
    for n in FN:
        f = [np.array(q) for q in FING[n]]; d = np.min([seg(P, f[i], f[i + 1])[0] for i in range(3)], 0); u = than.unit(f[1] - f[0]); s0 = (P - f[0]) @ u; l = [np.linalg.norm(f[i + 1] - f[i]) for i in range(3)]; c = [(P - f[i]) @ than.unit(than.unit(f[i] - f[i - 1]) + than.unit(f[i + 1] - f[i])) for i in (1, 2)]; k1, k2 = sm(-.10, .10, c[0]), sm(-.08, .08, c[1]); D.append(1 / (d + .02) ** 3); R.append(sm(-.12, .16, s0)); L.append((1 - k1, k1 * (1 - k2), k1 * k2))
    D = np.array(D); D /= D.sum(0); f = np.zeros(len(P))
    for i, n in enumerate(FN): w = D[i] * R[i]; f += w; [o.add('%s%d_L' % (n, j + 1), h * w * L[i][j]) for j in range(3)]
    o.add('Hand_L', h * (1 - f)); o.add('ForearmTwist_L', 1 - h); return o.w
def wing_w(P):
    o = W(len(P)); D, T_ = [], []; u, z, w = than.wuv(P)
    for r in RIBS: t = cKDTree(r[:, :2]); d, i = t.query(np.c_[u, z]); D.append(d); T_.append(i / 39.)
    D, T_ = np.array(D), np.array(T_); a = D.argmin(0); n = np.arange(len(P)); up, dn = np.maximum(a - 1, 0), np.minimum(a + 1, 6); b = np.where(D[up, n] < D[dn, n], np.where(a > 0, up, dn), np.where(a < 6, dn, up)); da, db = D[a, n], D[b, n]; wb = da / (da + db + 1e-6); wb = wb * wb * (3 - 2 * wb);
    for k, g in ((a, 1 - wb), (b, wb)):
        t = T_[k, n]; c = [sm(.0, .12, t), sm(.27, .45, t), sm(.59, .77, t)]; v = [1 - c[0], c[0] * (1 - c[1]), c[1] * (1 - c[2]), c[1] * c[2]]; o.add('Wing_L', g * v[0])
        for r in range(7): [o.add('Rib%d%d_L' % (r, i), g * v[i + 1] * (k == r)) for i in range(3)]
    return o.w
def tent_w(k, P): o = W(len(P)); T = TL[k]; l = T(P)[1]; i = [int(np.argmin(np.linalg.norm(T.C - np.array(q[:3]), axis=1))) for q in TEN[k][1:NTB[k] + 1]]; at = T.L[i]; g = np.diff(np.r_[at, T.len]); c = chain(l, at, .42 * np.minimum(g, np.r_[g[0], g[:-1]])); o.add('Head', 1 - c.sum(1)); [o.add('Tent%s%d_L' % (k, j), c[:, j]) for j in range(NTB[k])]; return o.w
def cloth_w(k, P):
    o = W(len(P)); X, zc = CX[k], (np.array(CZ[:-1]) + CZ[1:]) / 2; f = np.interp(P[:, 0], X, np.arange(5)); r = np.interp(-P[:, 2], -zc, np.arange(4)); top = sm(4.72, 4.95, P[:, 2])
    for c in range(5): [o.add('%s%d%d' % (k, c, j), np.maximum(1 - np.abs(f - c), 0) * np.maximum(1 - np.abs(r - j), 0) * (1 - top)) for j in range(4)]
    o.add('Pelvis', top); return o.w
def hip_w(lay, P): o = W(len(P)); a = np.interp(np.arctan2(P[:, 0], -P[:, 1]), TA, np.arange(3)); [o.add('Tasset%s%d_L' % (t, lay), np.maximum(1 - np.abs(a - i), 0)) for i, t in enumerate(TS)]; return o.w
SKIN = dict(Nguoi=torso_w, Chan=leg_w, Tay=hand_w, Canh=wing_w, VaiTruoc=lambda P: cloth_w('Front', P), VaiSau=lambda P: cloth_w('Rear', P), HongTren=lambda P: hip_w(0, P), HongDuoi=lambda P: hip_w(1, P), **{'XucTu' + k: (lambda P, k=k: tent_w(k, P)) for k in TEN}); SEAT = dict(HaKhuyu=torso_w, HaLung=torso_w, HaChan=leg_w, HaHong0=lambda P: hip_w(0, P), HaHong1=lambda P: hip_w(1, P)); SOFT = dict(Nguoi=10, Chan=8, Tay=4, Canh=4)
def weights(p, v, f):
    """rows of N for the points of a part (left side)"""
    if p.name in SKIN: w = SKIN[p.name](v)
    elif p.name in SEAT: w = SEAT[p.name](p.seat)[cKDTree(p.seat).query(v)[1]]
    else: b = p.bone; w = np.zeros((len(v), N)); w[:, IX[b if b in IX else b + '_L']] = 1
    if p.name in SOFT:
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(v),) * 2).tocsr(); A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
        for _ in range(SOFT[p.name]): w = .5 * w + .5 * (A @ w)
    return w
FLIP = np.array([IX[n[:-2] + ('_R' if n.endswith('_L') else '_L')] if n[-2:] in SIDE else i for i, n in enumerate(NAMES)])
def four(w): j = np.argsort(-w, 1)[:, :4]; x = np.take_along_axis(w, j, 1); x /= x.sum(1, keepdims=True); q = np.floor(x * 255 + .5).astype(int); q[:, 0] += 255 - q.sum(1); return np.where(q > 0, j, 0), q
if __name__ == '__main__': print(N, 'bones'); print(POS.min(0), POS.max(0))
