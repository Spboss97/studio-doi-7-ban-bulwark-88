"""Takes the skin off every part and thins it. python da.py <out dir> <share i/n> <coarse> [names...]"""
import sys, time, numpy as np; from skimage import measure; import fast_simplification as fs; import than; from nen import *
def field(p, X): return np.concatenate([p.f(X[i:i + 400000]) for i in range(0, len(X), 400000)])
def skin(p, k=1.):      # first a coarse look, then only the blocks the skin passes through
    h = p.cell * k; n = np.ceil((p.hi - p.lo) / h).astype(int) + 1; q = 6; m = -(-n // q); g = np.stack(np.meshgrid(*[np.arange(a) for a in m], indexing='ij'), -1).reshape(-1, 3); d = field(p, p.lo + (g + .5) * q * h); near = np.abs(d) < q * h * 1.6; D = np.where(d < 0, -h, h).reshape(m).astype(np.float32).repeat(q, 0).repeat(q, 1).repeat(q, 2)
    o = np.stack(np.meshgrid(*[np.arange(q)] * 3, indexing='ij'), -1).reshape(-1, 3); X = (g[near][:, None] * q + o[None]).reshape(-1, 3); D[tuple(X.T)] = field(p, p.lo + X * h); D[[0, -1]] = np.maximum(D[[0, -1]], h * .5); D[:, [0, -1]] = np.maximum(D[:, [0, -1]], h * .5); D[:, :, [0, -1]] = np.maximum(D[:, :, [0, -1]], h * .5); v, f, _, _ = measure.marching_cubes(D, 0., allow_degenerate=False); v = v * h + p.lo; f = f[:, ::-1].astype(np.int32)
    a = np.einsum('ij,ij->', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])); f = f if a > 0 else f[:, ::-1]
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components      # loose crumbs go
    c, l = connected_components(coo_matrix((np.ones(len(f) * 2), (f[:, :2].ravel(), f[:, 1:].ravel())), (len(v),) * 2), False); z = np.bincount(l); keep = z[l] > max(60, z.max() * .02); f = f[keep[f[:, 0]]]; u, i = np.unique(f, return_inverse=True); v, f = v[u], i.reshape(-1, 3); full = len(f); t = int(p.tris * .62 / k ** 1.5)
    if len(f) > t: v, f = fs.simplify(v.astype(np.float32), f.astype(np.int32), target_count=t, agg=4)
    return v, f, full
if __name__ == '__main__':
    out, share, k = sys.argv[1], sys.argv[2], float(sys.argv[3]); a, b = map(int, share.split('/')); L = [p for p in than.PARTS if not sys.argv[4:] or p.name in sys.argv[4:]]; L.sort(key=lambda p: -np.prod((p.hi - p.lo) / p.cell)); T = time.time()
    for p in L[a::b]:
        t = time.time(); v, f, full = skin(p, k); np.savez(out + '/' + p.name, v=v.astype(np.float32), f=f.astype(np.int32)); print('%-12s %-7s %7d -> %6d  %.1fs' % (p.name, p.mat, full, len(f), time.time() - t), v.min(0).round(2), v.max(0).round(2), flush=True)
    print('share', a, 'done %.0fs' % (time.time() - T))
