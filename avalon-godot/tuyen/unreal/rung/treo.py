"""Sheets of the rock walls that hang over nothing. python treo.py : every patch wider than 2 square metres that lies flat with air under it"""
import sys; sys.path[:0] = ['.', '..']
import numpy as np, rong as W
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
names = [('vach_%02d' % i, lambda i=i: W.cliffs(i, W.CHUNKS)) for i in range(W.CHUNKS)] + [('gorge_%d' % i, lambda i=i: W.Q.gorge_wall(i)) for i in range(4)]
for n, f in names:
    b = f()
    for V, N, F, *_ in b.p.get('cliff', []):
        T = V[F]; no = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(no, axis=1) / 2; c = T.mean(1); e = np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1); gap = c[:, 2] - W.lie(c[:, 0], c[:, 1])
        k = np.flatnonzero((gap > 1.) & (c[:, 2] > W.SEA + .6) & ((np.abs(no[:, 2]) / (2 * A + 1e-9) > .55) & (e > .4) | (e > 1.2)))
        if len(k) < 3: continue
        q = np.array(list(cKDTree(c[k]).query_pairs(1.)))
        if not len(q): continue
        m, l = connected_components(coo_matrix((np.ones(len(q)), (q[:, 0], q[:, 1])), (len(k), len(k))))
        for i in range(m):
            j = k[l == i]
            if A[j].sum() > 2.: print(n, 'm2 %.0f' % A[j].sum(), 'at', c[j].mean(0).round(1), 'size', np.ptp(c[j], axis=0).round(1), 'edge %.1f' % e[j].max(), 'gap %.1f' % gap[j].max(), flush=True)
print('done')
