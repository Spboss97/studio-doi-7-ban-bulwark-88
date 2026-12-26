"""Bakes the pictures: colour, normal, and one with shade/roughness/metal; light for what shines. python nuong.py <parts> <uv dir> <out dir> <set> <size divisor>
Every pixel is asked from the formula itself, so no detail is lost by the thinning."""
import sys, os, time, numpy as np, numba as nb; from PIL import Image; import than, trai; from nen import *; from scipy.ndimage import uniform_filter, distance_transform_edt, map_coordinates
@nb.njit(cache=True)
def raster(uv, f, n, who, bar):
    for i in range(len(f)):
        a, b, c = f[i]; x0, y0, x1, y1, x2, y2 = uv[a, 0] * n - .5, uv[a, 1] * n - .5, uv[b, 0] * n - .5, uv[b, 1] * n - .5, uv[c, 0] * n - .5, uv[c, 1] * n - .5; D = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(D) < 1e-12: continue
        for y in range(max(0, int(np.floor(min(y0, y1, y2)))), min(n - 1, int(np.ceil(max(y0, y1, y2)))) + 1):
            for x in range(max(0, int(np.floor(min(x0, x1, x2)))), min(n - 1, int(np.ceil(max(x0, x1, x2)))) + 1):
                w1 = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / D; w2 = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / D
                if min(w1, w2, 1 - w1 - w2) > -.02: who[y, x] = i; bar[y, x, 0] = w1; bar[y, x, 1] = w2
def grad(f, P, e, *a): K = np.array([(1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1.)]); F = [f(P + e * k, *a) for k in K]; g = sum(k[None] * v[:, None] for k, v in zip(K, F)) / (4 * e); return g, sum(F) / 4
unit = lambda a: a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-12)
def parts(D, U, S):
    z = np.load('%s/%s.npz' % (U, S))
    for p in than.PARTS:
        if trai.which(p) == S: q = np.load('%s/%s.npz' % (D, p.name)); v = q['v'][z[p.name + '.m']].astype(float); N = unit(grad(p.f, v, .010, 0)[0]); yield p, v, N, z[p.name + '.uv'].astype(float), z[p.name + '.f']
def solid(D):      # the whole creature as a cloud, for the shade in its corners
    h = .035; lo = np.array([-4.4, -5.4, -.3]); n = (np.array([8.8, 10.8, 7.8]) / h).astype(int); O = np.zeros(n, np.float32); p = '%s/may.npy' % D
    if os.path.exists(p): return np.load(p), lo, h
    for q in than.PARTS:
        a = np.maximum(((q.lo - lo) / h).astype(int), 0); b = np.minimum(((q.hi - lo) / h).astype(int) + 2, n); g = np.stack(np.meshgrid(*[np.arange(x, y) for x, y in zip(a, b)], indexing='ij'), -1).reshape(-1, 3); d = np.clip(.5 - q.f(lo + g * h) / h, 0, 1).reshape(b - a); s = tuple(slice(x, y) for x, y in zip(a, b)); O[s] = np.maximum(O[s], d)
        if q.mirror: m = lambda x: int(round((-2 * lo[0] / h) - x)); w = np.arange(a[0], b[0]); w = np.array([m(x) for x in w]); ok = (w >= 0) & (w < n[0]); O[w[ok], s[1], s[2]] = np.maximum(O[w[ok], s[1], s[2]], d[ok])
    B = np.stack([uniform_filter(uniform_filter(O, k), k) for k in (3, 7, 13)]); np.save(p, B); return B, lo, h
def shade(B, lo, h, P, N): o = 0; s = [(.07, .5), (.17, .35), (.36, .3)]; return np.clip(1 - sum(w * np.clip(map_coordinates(b, ((P + N * r - lo) / h).T, order=1) - .08, 0, 1) * 1.5 for b, (r, w) in zip(B, s)), .12, 1)
if __name__ == '__main__':
    D, U, O, S = sys.argv[1:5]; n = trai.SIZE[S] // int(sys.argv[5]); t = time.time(); os.makedirs(O, exist_ok=True); B, lo, h = solid(D); shape = (n, n); C, M, R, L = np.zeros((n, n, 3), np.float32), np.zeros((n, n, 3), np.float32), np.zeros((n, n, 3), np.float32), np.zeros((n, n, 3), np.float32); M[..., 2] = 1; done = np.zeros(shape, bool)
    for p, v, N, uv, f in parts(D, U, S):
        who = np.full(shape, -1, np.int32); bar = np.zeros((n, n, 2), np.float32); raster(uv, f, n, who, bar); y, x = np.nonzero(who >= 0); k = f[who[y, x]]; w = bar[y, x].astype(float); w = np.c_[1 - w.sum(1), w]; e = .02; b_ = (sum(p.f(v + s * .03 * np.eye(3)[c]) for c in range(3) for s in (1, -1)) - 6 * p.f(v)) / .0009
        t1, t2 = uv[f[:, 1]] - uv[f[:, 0]], uv[f[:, 2]] - uv[f[:, 0]]; e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; T = (e1 * t2[:, 1:] - e2 * t1[:, 1:]) * np.sign(t1[:, 0] * t2[:, 1] - t2[:, 0] * t1[:, 1])[:, None]; Bt = (e2 * t1[:, :1] - e1 * t2[:, :1]) * np.sign(t1[:, 0] * t2[:, 1] - t2[:, 0] * t1[:, 1])[:, None]
        for i in range(0, len(y), 300000):
            s = slice(i, i + 300000); q, a, yy, xx = k[s], w[s], y[s], x[s]; P = np.einsum('ij,ijk->ik', a, v[q]); Ns = unit(np.einsum('ij,ijk->ik', a, N[q])); bend = (a * b_[q]).sum(1); g, d = grad(p.f, P, .0024, 1); G = unit(g); P = P - Ns * np.clip(d, -.03, .03)[:, None]; low = (G * Ns).sum(1) < .15; G[low] = unit(G[low] + Ns[low] * 1.2)
            col, ro, me, em = p.c(P, G, bend); ao = shade(B, lo, h, P, Ns); W = who[yy, xx]; Tn = unit(T[W] - Ns * (T[W] * Ns).sum(1, keepdims=True)); Bn = unit(np.cross(Ns, Tn)); Bn *= np.sign((Bn * Bt[W]).sum(1))[:, None]; M[yy, xx] = np.stack([(G * Tn).sum(1), (G * Bn).sum(1), np.maximum((G * Ns).sum(1), .05)], 1); C[yy, xx] = col * (.45 + .55 * ao)[:, None]; R[yy, xx] = np.stack([ao, ro, me], 1); L[yy, xx] = em
        done[y, x] = True
    j = distance_transform_edt(~done, return_distances=False, return_indices=True); im = lambda a, k, g=0: Image.fromarray((np.clip((np.where(a > .0031308, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055, 12.92 * a) if g else a)[tuple(j)], 0, 1) * 255 + .5).astype('u1')).save('%s/%s_%s.png' % (O, S, k), compress_level=1)
    im(C, 'mau', 1); M /= np.linalg.norm(M, axis=2, keepdims=True); M[..., 1] *= -1; im(M * .5 + .5, 'noi'); im(R, 'nham')      # v runs down the picture, so the green one is turned
    if S in ('ngoc_doc', 'mat'): im(L, 'sang', 1)
    print(S, n, '%.0fs' % (time.time() - t), 'pixels', int(done.sum()))
