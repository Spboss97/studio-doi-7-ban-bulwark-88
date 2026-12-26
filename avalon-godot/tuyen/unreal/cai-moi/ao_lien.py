"""The shirt in one piece: body and both sleeves were three layers run into each other, and tore open at the armpit when he lifted an arm.
python ao_lien.py CAI_DIR      reads ra5/cu_gear_chest.glb (as goi.py made it), writes ra5/gear_chest.glb: all as before, but shirt and sleeves joined into one skin, softly at the armpit"""
import sys, time; CAI = sys.argv[1]; sys.argv = ['trang_bi.py', CAI, CAI + '/ra5']; t0 = time.time()
import trang_bi as T, numpy as np
from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.ndimage import gaussian_filter; from skimage.measure import marching_cubes; from trimesh import Trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
prims = T.Glb(CAI + '/ra5/cu_gear_chest.glb').prims(); extras = T.Glb(CAI + '/ra5/cu_gear_chest.glb').j.get('extras', {}); L = next(p for p in prims if p[0] == 'linen'); P = L[2]['POSITION'].astype(float); F = L[1]
_, first, w = np.unique(P.round(4), axis=0, return_index=True, return_inverse=True); w = w.ravel(); V = P[first]; COL = L[2]['COLOR_0'][first, :3] / 255.; G = w[F]; G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]
n, lab = connected_components(coo_matrix((np.ones(len(G) * 2), (np.r_[G[:, 0], G[:, 1]], np.r_[G[:, 1], G[:, 2]])), (len(V),) * 2), False); cloth = {}
for c in range(n):
    q = lab == c
    if q.sum() < 3000 or V[q, 1].min() < 1.07: continue
    x0, x1 = V[q, 0].min(), V[q, 0].max(); k = 'r' if x1 < .05 else 'l' if x0 > -.05 else 'body'; f = G[q[G[:, 0]]]; u, i = np.unique(f, return_inverse=True); cloth[k] = Trimesh(V[u], i.reshape(-1, 3), process=False); print(k, len(u), V[q].min(0).round(3), V[q].max(0).round(3))
assert set(cloth) == {'l', 'r', 'body'}
CELL = .0026; lo = np.array([-.45, 1.10, -.21]); shape = np.ceil((np.array([.45, 1.63, .16]) - lo) / CELL).astype(int); g = (np.stack(np.meshgrid(*[np.arange(s) for s in shape], indexing='ij'), -1).reshape(-1, 3) * CELL + lo)
def out(p, k):      # which way is away from the middle of him, or of his arm
    if k == 'body': c = np.array([0, 0, -.03]); a = np.array([0, 1., 0]); return unit((p - c) * [1, 0, 1]), None
    A, B, C = [T.at_(k + s) for s in ('Shldr', 'ForeArm', 'Hand')]; A = A - (B - A) * .55; best = None      # the bone of the arm, run on into the shoulder
    for a, b in ((A, B), (B, C)):
        t = np.clip((p - a) @ (b - a) / ((b - a) ** 2).sum(), 0, 1 if b is B else 1.4); d = p - (a + t[:, None] * (b - a)); l = np.linalg.norm(d, axis=1); best = (d, l) if best is None else (np.where((l < best[1])[:, None], d, best[0]), np.minimum(l, best[1]))
    return unit(best[0]), best[1]
D = {}; SMP = []
for k, m in cloth.items():
    it = RayMeshIntersector(m); s = np.concatenate([m.triangles.mean(1), m.vertices, *[(m.triangles * np.array(b)[None, :, None]).sum(1) for b in ([.6, .2, .2], [.2, .6, .2], [.2, .2, .6])]]); d, _ = out(s, k); s = s[~it.intersects_any(s + d * .0012, d)]; tr = cKDTree(s); q = ((g > m.bounds[0] - .03) & (g < m.bounds[1] + .03)).all(1); o = np.full(len(g), .05, np.float32); p = g[q]; dist = tr.query(p, distance_upper_bound=.05, workers=4)[0]; dist = np.where(np.isfinite(dist), dist, .05); d, _ = out(p, k); hit = it.intersects_any(p, d); o[q] = np.where(hit, -dist, dist); D[k] = o; SMP.append(s); print(k, 'outer', len(s), round(time.time() - t0, 1), flush=True)
def join(a, b, r): h = np.maximum(r - np.abs(a - b), 0) / r; return np.minimum(a, b) - h * h * h * r / 6      # soft where they meet
f = join(join(D['body'], D['l'], .034), D['r'], .034).reshape(shape); f = gaussian_filter(np.clip(f, -.02, .02), .75); v, fc, _, _ = marching_cubes(f, 0.); v = v * CELL + lo
near = np.minimum(*[cKDTree(s).query(v, workers=4)[0] for s in (np.concatenate(SMP),) * 2]); both = np.sort(np.stack([T.map_coordinates(D[k].reshape(shape), ((v - lo) / CELL).T, order=1) for k in D]), 0); ok = (near < .0045) | ((near < .020) & (np.abs(both[1]) < .034)); fc = fc[ok[fc].all(1)]
u, i = np.unique(fc, return_inverse=True); v, fc = v[u], i.reshape(-1, 3); n, lab = connected_components(coo_matrix((np.ones(len(fc)), (fc[:, 0], fc[:, 1])), (len(v),) * 2), False); big = np.bincount(lab).argmax(); fc = fc[lab[fc[:, 0]] == big]; print('joined', len(fc), 'pieces', n, round(time.time() - t0, 1))
import fast_simplification as fs; v, fc = fs.simplify(v.astype('f4'), fc.astype('i4'), target_count=62000); v = v.astype(float); fc = fc.astype(int)
N = np.zeros_like(v); a = np.cross(v[fc[:, 1]] - v[fc[:, 0]], v[fc[:, 2]] - v[fc[:, 0]])
if (a * (v[fc].mean(1) - [0, 1.4, -.03])).sum() < 0: fc = fc[:, ::-1]; a = -a
[np.add.at(N, fc[:, c], a) for c in range(3)]; N = unit(N)
old = np.concatenate(SMP); vt = cKDTree(V); med = np.median(COL[(V[:, 1] > 1.15) & (V[:, 1] < 1.35)], 0); d, i = vt.query(v, k=12); c = COL[i].mean(1) / med; c = np.clip(c, .84, 1.06) * med; d, i = cKDTree(v).query(v, k=40, workers=4); c = c[i].mean(1)
W_, WI = L[2]['WEIGHTS_0'], L[2]['JOINTS_0'].astype(int); TW = T.tab(WI[first], W_[first]); d, i = vt.query(v, k=16); e = np.exp(-(d / .008) ** 2) + 1e-9; e /= e.sum(1, keepdims=True); J4, W4 = T.four(np.einsum('nk,nkc->nc', e, TW[i]))
fn = np.cross(v[fc[:, 1]] - v[fc[:, 0]], v[fc[:, 2]] - v[fc[:, 0]]); ax = np.argmax(np.abs(fn), 1); P3 = v[fc]; uv = np.where((ax == 0)[:, None, None], P3[..., [2, 1]], np.where((ax == 1)[:, None, None], P3[..., [0, 2]], P3[..., [0, 1]])) / .16; key = fc * 3 + ax[:, None]; u, inv = np.unique(key, return_inverse=True); vi = u // 3; U = np.zeros((len(u), 2)); U[inv.reshape(-1)] = uv.reshape(-1, 2)
new = dict(POSITION=v[vi].astype('<f4'), NORMAL=N[vi].astype('<f4'), TEXCOORD_0=U.astype('<f4'), COLOR_0=np.c_[np.clip(c[vi] * 255 + .5, 0, 255), np.full(len(vi), 255)].astype('u1'), JOINTS_0=J4[vi], WEIGHTS_0=W4[vi])
low = P[F][:, :, 1].max(1) < 1.075; u, i = np.unique(F[low], return_inverse=True); rest = {k: a[u] for k, a in L[2].items()}; o = {k: np.concatenate([rest[k].astype(new[k].dtype), new[k]]) for k in new}; FF = np.concatenate([i.reshape(-1, 3), inv.reshape(-1, 3) + len(u)])
T.write(CAI + '/ra5/gear_chest.glb', [('linen', FF, o) if p[0] == 'linen' else p for p in prims], extras); print('written', len(FF), round(time.time() - t0, 1))
