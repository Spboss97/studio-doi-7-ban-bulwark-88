"""Bones, weights and moves of the old one of the forest. Same space as the clay (front is -y); a bone turns about the axes of the whole body: +x bends forwards, z turns, y leans.
python xuong.py <parts dir> weighs the parts -> nang.npz;   dong_tac.py makes the moves;   canh.py puts them on"""
import sys, time; import numpy as np; from scipy.spatial import cKDTree
def skeleton():
    b = [('root', None, (0, 0, 0), (0, 0, .8)), ('pelvis', 'root', (0, .05, 4.15), (0, .02, 4.8)), ('spine_01', 'pelvis', (0, .02, 4.8), (0, .05, 5.5)), ('spine_02', 'spine_01', (0, .05, 5.5), (0, .15, 6.2)), ('spine_03', 'spine_02', (0, .15, 6.2), (0, -.2, 6.95)), ('neck_01', 'spine_03', (0, -.2, 6.95), (0, -.95, 7.40)), ('head', 'neck_01', (0, -.95, 7.40), (0, -1.1, 8.2)), ('jaw', 'head', (0, -1.18, 7.26), (0, -1.56, 6.92))]
    for n, x in (('l', .55), ('m', 0.), ('r', -.55)): z = (6.85, 6.35, 5.88, 5.40); y = (-1.50, -1.62, -1.60, -1.60); b += [('beard_%s_0%d' % (n, k + 1), 'jaw' if k == 0 and n == 'm' else 'head' if k == 0 else 'beard_%s_0%d' % (n, k), (x, y[k], z[k]), (x * .9, y[k + 1], z[k + 1])) for k in range(3)]
    b += [('skirt_01', 'pelvis', (0, -.75, 4.05), (0, -.80, 3.55)), ('skirt_02', 'skirt_01', (0, -.80, 3.55), (0, -.80, 2.95))]
    F = finger_ways()
    for s, e in ((1, '_l'), (-1, '_r')):
        X = lambda p: (s * p[0], p[1], p[2]); J = [(.5, .2, 6.85), (1.85, .30, 6.50), (2.95, .45, 4.72), (3.82, .45, 3.62), (4.15, .45, 3.0)]; par = 'spine_03'
        for k, n in enumerate(('clavicle', 'upperarm', 'lowerarm', 'hand')): b.append((n + e, par, X(J[k]), X(J[k + 1]))); par = n + e
        for f, n in enumerate(('thumb', 'index', 'middle', 'ring', 'pinky')):
            P = F[f]; par = 'hand' + e
            for k in range(3): m = '%s_0%d' % (n, k + 1) + e; b.append((m, par, X(P[k]), X(P[k + 1]))); par = m
        J = [(.90, .05, 4.30), (1.72, .0, 2.65), (1.92, -.05, .95), (1.94, -1.05, .32), (1.95, -1.9, .2)]; par = 'pelvis'
        for k, n in enumerate(('thigh', 'calf', 'foot', 'ball')): b.append((n + e, par, X(J[k]), X(J[k + 1]))); par = n + e
    return b
def finger_ways():
    from khoi import cat; W = ((((3.45, .05, 4.05), (3.30, -.25, 3.62), (3.12, -.42, 3.22), (3.03, -.42, 2.80))), (((3.78, .05, 3.62), (3.86, -.15, 3.05), (4.05, -.25, 2.62), (3.98, -.22, 2.20))), (((4.05, .36, 3.55), (4.30, .28, 2.90), (4.52, .20, 2.36), (4.42, .16, 1.88))), (((4.12, .72, 3.55), (4.46, .78, 2.86), (4.78, .78, 2.34), (4.76, .74, 1.84))), (((4.0, 1.0, 3.6), (4.36, 1.22, 2.98), (4.66, 1.34, 2.52), (4.66, 1.32, 2.08)))); o = []
    for P in W: C = cat(np.array(P, float), 13); e = C[-1]; o.append([tuple(C[1]), tuple(C[4]), tuple(C[8]), (e[0] - .2, e[1], e[2] - .65)])
    return o
B = skeleton(); NAME = [b[0] for b in B]; ID = {n: i for i, n in enumerate(NAME)}; PAR = [ID[b[1]] if b[1] else -1 for b in B]; HEAD = np.array([b[2] for b in B], float); TAIL = np.array([b[3] for b in B], float)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def chain(v, names, wide, flip=1, first=None):
    """each joint hands over from one bone to the next across a soft plane"""
    J = [HEAD[ID[n]] for n in names]; D = [TAIL[ID[n]] - HEAD[ID[n]] for n in names]; D = [d / np.linalg.norm(d) for d in D]; W = np.zeros((len(v), len(B))); left = np.ones(len(v))
    for k in range(1, len(names)): d = D[k - 1] + D[k]; d = first if k == 1 and first is not None else d / np.linalg.norm(d); s = sm(-wide[k - 1], wide[k - 1], (v - J[k]) @ d); W[:, ID[names[k - 1]]] += left * (1 - s); left = left * s
    W[:, ID[names[-1]]] += left; return W
def soften(W, f, n, times, keep=None):
    from scipy.sparse import coo_matrix, diags
    i = np.concatenate([f[:, 0], f[:, 1], f[:, 2]]); j = np.concatenate([f[:, 1], f[:, 2], f[:, 0]]); A = coo_matrix((np.ones(len(i), 'f4'), (i, j)), (n, n)).tocsr(); A = ((A + A.T) > 0).astype('f4'); A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1).astype('f4')) @ A; use = np.flatnonzero(W.any(0)); X = W[:, use].astype('f4')
    for _ in range(times): Y = .4 * X + .6 * (A @ X); X = Y if keep is None else np.where(keep[:, None], X, Y)
    W[:, use] = X; return W
def four(W): i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w[w < .01] = 0; return i.astype('i2'), (w / w.sum(1, keepdims=True)).astype('f4')
def weigh_body(T):
    v, tag, W = T['v'], T['tags'][T['sid']], np.zeros((len(T['v']), len(B))); core = chain(v, ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head'], [.4, .4, .45, .35, .25], first=np.array([0, 0, 1.]))
    for s, e in ((1, '_l'), (-1, '_r')):
        side = v[:, 0] * s > 0; x = v[:, 0] * s; names = [n + e for n in ('clavicle', 'upperarm', 'lowerarm', 'hand')]; arm = chain(v, names, [.50, .36, .26]); a = sm(.55, 1.55, x) * sm(5.0, 5.9, v[:, 2])
        m = side & (tag == 'torso'); W[m] = core[m] * (1 - .95 * a[m])[:, None] + arm[m] * (.95 * a[m])[:, None]
        m = side & (tag == 'arm'); u = np.maximum(a, sm(6.1, 5.6, v[:, 2])); W[m] = (core * (1 - u)[:, None] + arm * u[:, None])[m]
        for k, n in enumerate(('thumb', 'index', 'middle', 'ring', 'pinky')): m = side & (tag == 'f%d' % k); W[m] = chain(v[m], ['hand' + e] + ['%s_0%d' % (n, q) + e for q in (1, 2, 3)], [.16, .13, .13], first=np.array([0, 0, -1.]))
        d = np.array([s * .50, 0, -.87]); leg = chain(v, ['pelvis'] + [n + e for n in ('thigh', 'calf', 'foot')], [.42, .36, .30], first=d); m = side & (tag == 'leg'); W[m] = leg[m]
        m = side & ((tag == 'toe') | (tag == 'heel')); W[m] = leg[m]; m = side & (tag == 'toe'); b = sm(-.95, -1.30, v[:, 1]); F_ = ID['foot' + e]; W[m, ID['ball' + e]] = W[m, F_] * b[m]; W[m, F_] *= 1 - b[m]
    W /= W.sum(1, keepdims=True); fin = np.char.startswith(tag, 'f'); return soften(W, T['f'], len(v), 45, keep=fin & (v[:, 2] < 3.25))
def weigh_head(H, hang=True):
    v, tag, W = H['v'], H['tags'][H['sid']], np.zeros((len(H['v']), len(B))); x, y, z = v.T; line = 7.26 + (-1.18 - y) * -.24; low = sm(.05, -.05, z - line) * sm(-1.10, -1.24, y); W[:, ID['head']] = 1 - low; W[:, ID['jaw']] = low; inside = np.abs(x) < .33; W[~inside & (tag == 'face') & (z > 7.05)] = np.eye(len(B))[ID['head']]
    m = tag == 'beard'; q = v[m]; base = W[m]; k = [sm(-w, w, zz - q[:, 2]) for w, zz in ((.20, 6.80), (.22, 6.35), (.22, 5.88))]; X = np.zeros((m.sum(), len(B))); l = sm(.05, .55, q[:, 0]); r = sm(-.05, -.55, q[:, 0]); mid = 1 - l - r
    for n, s in (('l', l), ('m', mid), ('r', r)): X[:, ID['beard_%s_01' % n]] = s * k[0] * (1 - k[1]); X[:, ID['beard_%s_02' % n]] = s * k[1] * (1 - k[2]); X[:, ID['beard_%s_03' % n]] = s * k[2] * k[1]
    chin = sm(.42, .22, np.abs(q[:, 0])) * sm(7.1, 6.95, q[:, 2]); base = np.zeros_like(X); base[:, ID['jaw']] = chin; base[:, ID['head']] = 1 - chin; X += base * (1 - k[0])[:, None]; W[m] = X / X.sum(1, keepdims=True); h = tag == 'horn'; W[h] = np.eye(len(B))[ID['head']]; return soften(W, H['f'], len(v), 10)
if __name__ == '__main__':
    D = sys.argv[1]; t = time.time(); T, H, G = [dict(np.load('%s/%s.npz' % (D, k))) for k in ('than', 'dau', 'reu')]; WT, WH = weigh_body(T), weigh_head(H); print('wood %.0fs' % (time.time() - t)); tree = cKDTree(np.concatenate([T['v'][::2], H['v'][::2]])); A = np.concatenate([WT[::2], WH[::2]]).astype('f4')
    g = G['v']; d, i = tree.query(g[::3], k=6, workers=4); w = 1 / (d + .02); C = (A[i] * (w / w.sum(1, keepdims=True))[..., None]).sum(1); _, j = cKDTree(g[::3]).query(g, workers=4); WG = C[j]
    cloth = sm(.50, .30, np.abs(g[:, 0])) * sm(-.45, -.60, g[:, 1]) * sm(4.1, 3.85, g[:, 2]) * (g[:, 2] > 2.2); lo = sm(3.75, 3.35, g[:, 2]); S_ = np.zeros_like(WG); S_[:, ID['skirt_01']] = 1 - lo; S_[:, ID['skirt_02']] = lo; WG = WG * (1 - cloth)[:, None] + S_ * cloth[:, None]; WG = soften(WG, G['f'], len(g), 50); o = {}
    for k, W in (('than', WT), ('dau', WH), ('reu', WG)): o[k + '_i'], o[k + '_w'] = four(W)
    np.savez(D + '/nang.npz', **o); print('all %.0fs' % (time.time() - t), len(B), 'bones', [n for n in range(len(B)) if not (WT[:, n].any() or WH[:, n].any() or WG[:, n].any())])
