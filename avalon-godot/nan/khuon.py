"""Ép đầu đất sét cho trùng với khuôn mặt đã nặn (nan/mat-cai/cai-dau.npz). Chỗ khuôn lành thì lưới nằm đúng trên khuôn; chỗ khuôn vỡ (tai, đường nối mặt với sọ, hàm sau, gáy) thì lưới tự nối trơn.
Khuôn cao 0,91 đơn vị; TO() đưa về hệ đầu của head.py."""
import os, numpy as np, trimesh
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); K, EY, DZ = .2820, -.0056, -.0060
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def TO(p): return (np.asarray(p, float) - [0, EY, 0]) * K + [0, .1065, DZ]
def BACK(p): return (np.asarray(p, float) - [0, .1065, DZ]) / K + [0, EY, 0]


class Khuon:
    def __init__(s, name='mat-cai/cai-dau.npz'):
        q = s.q = np.load(os.path.join(HERE, name)); v = q['v'].astype(float); f = q['f'].astype(int); c = q['c'] / 255.
        n, lab = sparse.csgraph.connected_components(sparse.coo_matrix((np.ones(2 * len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v),) * 2), False); big = np.bincount(lab[f[:, 0]], minlength=n); f = f[big[lab[f[:, 0]]] > 800]      # bỏ các mảnh vụn
        s.v, s.f, s.c = TO(v), f, c; t = trimesh.Trimesh(s.v, f, process=False); s.mesh = t; s.p, i = trimesh.sample.sample_surface(t, 700000, seed=3); b = trimesh.triangles.points_to_barycentric(t.triangles[i], s.p); s.n = t.face_normals[i]; s.col = (c[f[i]] * b[..., None]).sum(1)
        s.n = s.n * np.sign(((s.p - TO((0, 0, .02))) * s.n).sum(1))[:, None]; s.tree = cKDTree(s.p); m = q['mat']; e = TO((np.abs(m[:, :3])).mean(0)); s.eye = e; s.er = float(m[0, 3]) * K

    @staticmethod
    def face(p):
        """Chỗ mặt trước của khuôn còn lành, 0 đến 1 (đơn vị của khuôn)."""
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; return smooth(.15, .22, z) * smooth(.205, .160, y) * smooth(-.415, -.385, y) * smooth(.205, .185, np.where(y > .045, x + .02, x - .02)) * smooth(-.10, .04, z - .20 + (y + .36) * .9)

    @staticmethod
    def skull(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; return .5 * smooth(-.05, .03, y) * smooth(.20, .10, z) * (1 - smooth(.20, .12, y) * smooth(-.26, -.18, z)) + .5 * smooth(.29, .33, y) * smooth(.30, .20, z)

    def near(s, v, n, near=24):
        """Điểm trên khuôn ứng với mỗi điểm lưới: gần nhất trong những điểm có mặt quay cùng phía."""
        d, i = s.tree.query(v, near); a = (s.n[i] * n[:, None]).sum(-1); cost = d + np.where(a < .35, 1., 0) + .004 * (1 - a); j = cost.argmin(1); k = i[np.arange(len(v)), j]; ok = cost[np.arange(len(v)), j] < .5
        r = v - s.p[k]; near_ = s.n[k] * (r * s.n[k]).sum(1, keepdims=True); return s.p[k] + (r - near_) * np.exp(-(np.linalg.norm(r - near_, axis=1) / .0008) ** 2)[:, None], ok, k

    def press(s, v, f, normals, rounds=7, hold=None):
        E = np.unique(np.sort(np.concatenate([f[:, :2], f[:, 1:], f[:, [2, 0]]]), 1), axis=0); N = len(v); A = sparse.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (N, N)).tocsr(); L = sparse.identity(N) - sparse.diags(1 / np.asarray(A.sum(1)).ravel()) @ A; LL = (L.T @ L).tocsc(); v0 = v.copy()
        for r in range(rounds):
            n = normals(v, f); p, ok, k = s.near(v, n * s.sign(v, n)); q = BACK(v); w1 = s.face(q); w = (w1 * (.05 * 3. ** r if r < 6 else 60.) + s.skull(q) * .05) * ok; d = p - v; far = np.linalg.norm(d, axis=1); w = w * smooth(.030, .012, far) + 1e-5; h = np.zeros(N) if hold is None else hold * 5.
            lu = splu((LL * 1. + sparse.diags(w + h)).tocsc()); v = v + np.stack([lu.solve(w * d[:, a] + h * (v0 - v)[:, a]) for a in range(3)], 1)
        s.w = w1; return v

    @staticmethod
    def sign(v, n): return np.sign((n * (v - [0, .10, 0])).sum())
