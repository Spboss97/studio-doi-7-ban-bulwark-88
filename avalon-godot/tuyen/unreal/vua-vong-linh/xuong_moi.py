"""New skeleton and new weights for the Undead King. Nothing of his mesh is stored here: everything is worked out from the points, the UVs and the weights already in his own .glb.
Joints added: half joints at elbow and knee that carry the cups, a forearm twist, three separate blades on each hip that fold one after another, cloth hung on columns side by side, hair with five joints, pendants with two."""
import json, os, numpy as np; from scipy.spatial import cKDTree
here = os.path.dirname(os.path.abspath(__file__)); OLD = json.load(open(here + '/xuong-cu.json')); PIECES = json.load(open(here + '/manh.json')); S = ('_L', '_R')
COLS = dict(Shroud=((-.72, 0, .72), 7), Train=((-.7, 0, .7), 6), Flank_L=((-.6, .6), 5), Flank_R=((-.6, .6), 5), Sash=((-.7, 0, .7), 7), Tabard=((-.72, .72), 6)); LOCK = 5
cl = lambda k, c, r: '%s_%s%d' % (k, 'abc'[c], r); sm = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1)); U = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
pos0 = {k: np.array(v) / 100 for k, v in OLD['pos'].items()}; oid = {k: i for i, k in enumerate(OLD['names'])}
def panels(P, UV, j, w):
    """for every cloth point: which panel, and where across (-1..1) and down (0..1) it is"""
    out = {}; dom = j[np.arange(len(j)), w.argmax(1)]; q = (2 * UV[:, 0]).astype(int) + 2 * (2 * UV[:, 1]).astype(int)
    for k in COLS:
        m = np.flatnonzero(np.isin(dom, [oid[k + str(i)] for i in range(5)])); c = m[q[m] < 2]; loc = (UV[c] * 2 % 1 - .012) / .976; loc[:, 0] = loc[:, 0] * 2 - 1; r = np.zeros((len(m), 2)); _, n = cKDTree(P[c]).query(P[m], workers=-1); r = loc[n]; out[k] = (m, r)
    return out
def skeleton(P, UV, j, w):
    """section 1 (cloth and hair) of the old model in, new rig out"""
    N, par, pos = [], {}, {}
    def add(k, p, x): N.append(k); par[k] = p; pos[k] = np.asarray(x, float)
    for k in OLD['names']:
        if k.startswith(('Shroud', 'Train', 'Flank', 'Sash', 'Tabard', 'Lock', 'Tasset', 'Chain')): continue
        p = OLD['parents'][k]
        if k.startswith('Hand'): add('ForearmTwist' + k[-2:], 'Forearm' + k[-2:], pos0['Forearm' + k[-2:]] * .55 + pos0[k] * .45); p = 'ForearmTwist' + k[-2:]
        add(k, p, pos0[k])
    for i, a in enumerate(S):
        s = 1 - 2 * i; add('Elbow' + a, 'UpperArm' + a, pos0['Forearm' + a]); add('Knee' + a, 'Thigh' + a, pos0['Calf' + a])
        for b in range(3): add('Tasset%d' % b + a, 'Pelvis' if b == 0 else 'Tasset%d' % (b - 1) + a, [s * (.70 + .05 * b) * .34, (1000 - (404 + 43 * b)) * .0034, 0])
        for c in (0, 1): x = pos0['Chain%d' % c + a]; add('Chain%d' % c + a, 'Pelvis', x); add('Chain%db' % c + a, 'Chain%d' % c + a, x - [0, (22 + 24 * c) * .0034, 0])
    pn = panels(P, UV, j, w)
    for k, (cs, rows) in COLS.items():
        m, l = pn[k]
        for c, x in enumerate(cs):
            for r in range(rows):
                v = .015 + r * .97 / rows; e = np.exp(-((l[:, 0] - x) / .22) ** 2 - ((l[:, 1] - v) / .045) ** 2) + 1e-30; add(cl(k, c, r), 'Pelvis' if r == 0 else cl(k, c, r - 1), (P[m] * e[:, None]).sum(0) / e.sum())
    for n in range(11):
        o = np.array([pos0['Lock%02d_%d' % (n, i)] for i in range(4)]); e = o[3] + (o[3] - o[2]) * .45; q = np.vstack([o, e]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        for i in range(LOCK): add('Lock%02d_%d' % (n, i), 'Head' if i == 0 else 'Lock%02d_%d' % (n, i - 1), [np.interp(d[3] * i / (LOCK - 1), d, q[:, a]) for a in range(3)])
    for i, n in enumerate(range(11)): pass
    return dict(names=N, parents=par, pos={k: [round(float(x) * 100, 4) for x in v] for k, v in pos.items()})
def weights(secs, rig):
    """secs = [(points, uvs, old joints, old weights)] for the four parts -> new (joints, weights)"""
    I = {k: i for i, k in enumerate(rig['names'])}; pos = {k: np.array(v) / 100 for k, v in rig['pos'].items()}; res = []
    old2new = np.array([I.get(k, -1) for k in OLD['names']])
    for sec, (P, UV, J, W) in enumerate(secs):
        n = len(P); A = np.zeros((n, 12), int); Q = np.zeros((n, 12)); A[:, :4] = old2new[J]; Q[:, :4] = np.where(W > 0, W, 0); dom = J[np.arange(n), W.argmax(1)]; nm = np.array(OLD['names'])[dom]
        def put(m, *bw):
            A[m] = 0; Q[m] = 0
            for c, (b, v) in enumerate(bw): A[m, c] = b if not isinstance(b, str) else I[b]; Q[m, c] = v
        for i, a in enumerate(S):
            for k in ('Chain0', 'Chain1'):
                m = np.flatnonzero(nm == k + a)
                if len(m): t = sm((pos[k + 'b' + a][1] + .015 - P[m, 1]) / .03); put(m, (k + a, 1 - t), (k + 'b' + a, t))
            m = np.flatnonzero(nm == 'Tasset' + a); 
            if len(m): put(m, ('Tasset0' + a, 1.))
        m = np.flatnonzero(nm == 'Spine')      # each waist lame moves as one plate, shared between the bones it lies between
        if len(m): y = np.round(P[m, 1] / .02) * .02; up = sm((y - 2.18) / .24) * .55; dn = sm((2.13 - y) / .16) * .6; put(m, ('Spine', 1 - up - dn), ('Chest', up), ('Pelvis', dn))
        for tag, s_, st, ct in PIECES:
            if s_ != sec: continue
            a = tag[-2:]; k = tag[:-2]; m = np.arange(st, st + ct)
            if k == 'elbow': put(m, ('Elbow' + a, 1.))
            elif k == 'knee': put(m, ('Knee' + a, 1.))
            elif k == 'bracer': put(m, ('ForearmTwist' + a, 1.))
            elif k.startswith('blade'): put(m, ('Tasset' + k[5] + a, 1.))
            else:
                c = ('Clavicle', 'UpperArm', 'Forearm', 'Hand') if k == 'arm' else ('Pelvis', 'Thigh', 'Calf', 'Foot'); X = [pos.get(b + a, pos['Pelvis']) for b in c]; p = P[m]; f = []
                for q in (1, 2, 3):      # the bend is centred on the joint itself
                    d0 = U(X[q] - X[q - 1]) if q > 1 else U(X[2] - X[1]); d1 = U(X[q + 1] - X[q]) if q < 3 else d0; g = U(d0 + d1); f.append(sm(((p - X[q]) @ g) / ((.10, .15, .10)[q - 1]) + (.9 if q == 1 else .5)))
                put(m, (c[0] + a if k == 'arm' else 'Pelvis', 1 - f[0]), (c[1] + a, f[0] * (1 - f[1])), (c[2] + a, f[1] * (1 - f[2])), (c[3] + a, f[2]))
        if sec == 1:
            for k, (m, l) in panels(P, UV, J, W).items():
                cs, rows = COLS[k]; cs = np.array(cs); x = np.interp(l[:, 0], cs, np.arange(len(cs))); y = np.clip((l[:, 1] - .015) * rows / .97 - .5, 0, rows - 1); c0 = np.minimum(x.astype(int), len(cs) - 2); r0 = np.minimum(y.astype(int), rows - 2); fx = x - c0; fy = sm(y - r0); b = lambda c, r: np.array([[I[cl(k, u, v)] for v in range(rows)] for u in range(len(cs))])[c, r]
                put(m, (b(c0, r0), (1 - fx) * (1 - fy)), (b(c0 + 1, r0), fx * (1 - fy)), (b(c0, r0 + 1), (1 - fx) * fy), (b(c0 + 1, r0 + 1), fx * fy))
            for i in range(11):
                m = np.flatnonzero(np.char.startswith(nm.astype(str), 'Lock%02d' % i)); B = ['Lock%02d_%d' % (i, k) for k in range(LOCK)]; X = np.array([pos[b] for b in B]); X = np.vstack([X, 2 * X[-1] - X[-2]]); seg = X[1:] - X[:-1]; best = np.full(len(m), 9.); t = np.zeros(len(m))
                for q in range(LOCK): u = np.clip(((P[m] - X[q]) @ seg[q]) / (seg[q] @ seg[q]), 0, 1); d = np.linalg.norm(P[m] - X[q] - u[:, None] * seg[q], axis=1); g = d < best; best[g] = d[g]; t[g] = (q + u)[g]
                root = 1 - sm((pos['Lock%02d_0' % i][1] + .03 - P[m, 1]) / .07); y = np.clip(t - .5, 0, LOCK - 1); r0 = np.minimum(y.astype(int), LOCK - 2); fy = sm(y - r0); L = np.array([I[b] for b in B]); put(m, (L[r0], (1 - fy) * (1 - root)), (L[r0 + 1], fy * (1 - root)), ('Head', root))
        last = max([st + ct for _, s_, st, ct in PIECES if s_ == sec] + [0]); assert (A[Q > 0] >= 0).all(), sec; o = np.argsort(-Q, 1)[:, :4]; q = np.take_along_axis(Q, o, 1); jj = np.take_along_axis(A, o, 1); q[q < 1e-4] = 0; jj[q == 0] = 0; q /= q.sum(1, keepdims=True); res.append((jj.astype('u2'), q.astype('f4')))
    return res
def tail(P, new, first):
    """points the first version added at the very end, on split edges, follow their nearest neighbour"""
    j, w = new
    if first < len(P): _, k = cKDTree(P[:first]).query(P[first:]); j[first:] = j[k]; w[first:] = w[k]
    return j, w
