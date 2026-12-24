"""Cổ của các thân đời trước là một ống trơn ít mặt. Phủ lên một lớp cổ mới lưới ô đều (lớp cũ lùi vào trong), nặn: gốc cổ loe xuống vai, cơ ức đòn chũm chạy chéo từ sau tai tới hõm cổ, hai bó cơ gáy, trái cổ ở đàn ông. Chỗ có áo khăn thì không lồi qua vải.
godot --headless --path . -s nan/co.gd -- ra THƯ_MỤC TÊN...;  python3 nan/co.py THƯ_MỤC TÊN...;  godot ... nan/co.gd -- vao THƯ_MỤC TÊN...;  rồi xa.gd"""
import json, struct, sys
import numpy as np, trimesh
from scipy import ndimage, sparse
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
NU = 'dan_0 dan_2 elen maud lunet npc_01 npc_04 npc_05 npc_08 npc_10 chu_vu_khi chu_vu_khi_nesse chu_vu_khi_isolt chu_vu_khi_signe chu_vu_khi_hedda chu_vu_khi_cerys'.split(); TRE = ('pip',)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def doc(p):
    b = open(p, 'rb').read(); k = struct.unpack('<I', b[:4])[0]; h = json.loads(b[4:4 + k]); o = 4 + k; N = h['points']; a = np.frombuffer(b, '<f4', 8 * N, o); return h, a[:3 * N].reshape(N, 3).astype(float), a[3 * N:6 * N].reshape(N, 3).astype(float), a[6 * N:].reshape(N, 2), np.frombuffer(b, '<i4', -1, o + 32 * N).reshape(-1, 3).copy()


def lam(d, ten):
    h, V, n, u, f = doc(f'{d}/{ten}.co'); N = len(V); b = h['bones']; hd = np.array(b['head']); k = abs(b['eyeL'][0]) / .0325; nu, be = ten in NU, ten in TRE; st = np.round(u[:, 0]).astype(int) % 32
    _, w = np.unique(np.round(V / 1e-5).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); K = w.max() + 1; F = w[f]; E = np.concatenate([F[:, :2], F[:, 1:]]); l = connected_components(sparse.coo_matrix((np.ones(len(E)), E.T), (K, K)), False)[1][w]
    H = lambda P: (P - hd) / k; q = H(V); da = st == 4; tru = (np.abs(q[:, 1] + .06) < .05) & (np.hypot(q[:, 0], q[:, 2] + .025) < .085) & da; dinh = np.bincount(l[tru], minlength=l.max() + 1); da_ = np.zeros(l.max() + 1, bool); da_[dinh.argmax()] = 1; mat = da_[l]; print(ten, 'k %.2f' % k, 'da đầu', mat.sum(), q[mat].min(0).round(3), end=' ')
    sk = trimesh.Trimesh(q[mat], np.searchsorted(np.flatnonzero(mat), f[mat[f].all(1)]), process=False); AX = -.024
    # lưới ô đều quanh trục cổ: góc 0 ở trước, pi ở gáy
    na, nc = 64, 26; y0, y1 = .016, max(q[mat, 1].min(), -.125) + .0015; Y, PH = np.meshgrid(np.linspace(y0, y1, nc), np.linspace(-np.pi, np.pi, na + 1), indexing='ij'); y, ph_ = Y.ravel(), PH.ravel(); huong = np.stack([np.sin(ph_), 0 * ph_, np.cos(ph_)], 1); goc = np.stack([0 * y, y, 0 * y + AX], 1)
    lo, ir, tr = sk.ray.intersects_location(goc, huong, multiple_hits=False); r = np.full(len(y), np.nan); r[ir] = np.linalg.norm(lo - goc[ir], axis=1); lo_, ir_ = lo, ir; r = r.reshape(nc, na + 1); nk = np.nanmedian(r[(Y < -.06) & (Y > -.09)]); r = np.where(np.isfinite(r), r, nk); r = np.minimum(r, nk * np.where(Y > -.045, 1.10, 1.25)); r = ndimage.gaussian_filter(r[:, :-1], (1.2, 1.6), mode=('nearest', 'wrap')); r = np.c_[r, r[:, :1]]
    ph = np.abs(PH); a = (1.25 if not nu else .85) * (.45 if be else 1.); C = nk; ham = sm(-.004, -.030, Y); t = np.clip(-Y / .112, 0, 1); ph0 = 2.05 * (1 - t) ** .85 + .22      # cơ ức đòn chũm
    sc = np.exp(-(((ph - ph0) * C * .85) / .0085) ** 2) * .0044 * a; hom = np.exp(-((ph - ph0 * .45) * C / .012) ** 2) * sm(-.015, -.055, Y) * .0022 * a
    gay = np.exp(-((np.pi - ph - .40) * C / .012) ** 2) * .0030 * a - np.exp(-((np.pi - ph) * C / .007) ** 2) * .0024 * a; eo = np.exp(-((ph - 1.55) / .55) ** 2) * np.exp(-((Y + .045) / .026) ** 2) * (.0040 if nu or be else .0022)
    loe = sm(-.045, -.125, Y) ** 1.3 * (.026 * np.exp(-((ph - 1.95) / .75) ** 2) + .008) * (.7 if be else 1.); tc = 0 if nu or be else .0046 * np.exp(-(ph * C / .0085) ** 2 - ((Y + .038) / .0105) ** 2); nga = np.exp(-(ph * C / .013) ** 2) * sm(-.080, -.112, Y) * .0065 * a
    D = ham * (sc - hom + gay - eo + loe + tc - nga) + .0008 - .0040 * sm(-.012, .012, Y); D = np.where(ph < 1.3, np.minimum(D, D * 1. - .004 * sm(-.012, .012, Y)), D)
    # vải ngoài cổ: không lồi qua, và thu dần từ phía trên
    khac = ~mat[f].all(1) & ~np.isin(st[f], (4, 3)).any(1); T = trimesh.Trimesh(q, f[khac], process=False); lo, ir, _ = T.ray.intersects_location(goc + huong * (nk * .82), huong, multiple_hits=False); L = np.full(len(y), .06); L[ir] = np.linalg.norm(lo - goc[ir], axis=1) - r.ravel()[ir] - .0035; L = np.maximum(L.reshape(nc, -1), -.006); dy = (y0 - y1) / (nc - 1); da_ = 2 * np.pi / na * nk
    for _ in range(12): L[1:] = np.minimum(L[1:], L[:-1] + .5 * dy); L[:-1] = np.minimum(L[:-1], L[1:] + .5 * dy); L = np.minimum(L, np.minimum(np.roll(L[:, :-1], 1, 1), np.roll(L[:, :-1], -1, 1))[:, np.r_[0:na, 0]] + .6 * da_)
    chan = L < D; D = np.minimum(D, L); R = r + D; g = goc + huong * R.ravel()[:, None]
    i, j = np.meshgrid(np.arange(nc - 1), np.arange(na), indexing='ij'); o = (i * (na + 1) + j).ravel(); f1 = np.concatenate([np.stack([o, o + 1, o + na + 1], 1), np.stack([o + 1, o + na + 2, o + na + 1], 1)])
    G = g.reshape(nc, na + 1, 3); du = np.gradient(np.concatenate([G[:, -3:-1], G, G[:, 1:3]], 1), axis=1)[:, 2:-2]; dv = np.gradient(G, axis=0); nn = np.cross(du, dv).reshape(-1, 3); nn /= np.linalg.norm(nn, axis=1, keepdims=True); nn *= np.sign((nn * huong).sum()); fl = np.cross(g[f1[:, 1]] - g[f1[:, 0]], g[f1[:, 2]] - g[f1[:, 0]]); cu = f[mat[f].all(1)]; c0 = np.cross(q[cu[:, 1]] - q[cu[:, 0]], q[cu[:, 2]] - q[cu[:, 0]]); chieu = np.sign((c0 * n[cu[:, 0]]).sum()) * np.sign((fl * nn[f1[:, 0]]).sum())
    if chieu < 0: f1 = f1[:, ::-1]
    # cha mẹ: chỗ gần nhất trên da cũ; pháp tuyến phía trên hòa vào da cũ
    mv = np.flatnonzero(mat); co_ = np.zeros(len(mv), bool); co_[sk.faces.ravel()] = 1; ci = np.flatnonzero(co_); _, gan = cKDTree(q[mv[ci]]).query(goc + huong * r.ravel()[:, None]); cha = np.repeat(mv[ci[gan]][:, None], 3, 1); ba = np.tile([1., 0, 0], (len(y), 1)); b_ = np.clip(trimesh.triangles.points_to_barycentric(sk.triangles[tr], lo_), 0, 1); tot = np.isfinite(b_).all(1) & (b_.sum(1) > .5); cha[ir_[tot]] = mv[sk.faces[tr[tot]]]; ba[ir_[tot]] = b_[tot] / b_[tot].sum(1, keepdims=True); nc_ = (n[cha] * ba[..., None]).sum(1); w = (sm(.004, -.030, Y) * 1.).ravel()[:, None]; nn = nn * w + nc_ * (1 - w); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    # da cổ cũ lùi vào trong lớp mới
    V1 = V.copy(); rr = np.hypot(q[:, 0], q[:, 2] - AX); m = mat & (q[:, 1] < -.012) & (rr < nk * 1.30) & (rr > nk * .5); lui = .009 * sm(-.012, -.034, q[m, 1]) + .010 * sm(-.05, -.11, q[m, 1]); V1[m] -= np.stack([q[m, 0], 0 * lui, q[m, 2] - AX], 1) / rr[m, None] * lui[:, None] * k; giu = np.ones(len(f), bool); giu[mat[f].all(1) & (q[f, 1] < -.040).all(1) & (rr[f] < nk * 1.3).all(1)] = 0
    bong = np.ones(len(V) + len(g)); bong[len(V):] = 1 - (ham * np.clip((hom + eo * .4 + nga * .7 - sc * .35) / .004, -.3, 1) * .10).ravel(); F1 = np.concatenate([f[giu], f1 + len(V)])
    open(f'{d}/{ten}.cov', 'wb').write(struct.pack('<3I', N, len(g), F1.size) + cha.astype('<i4').tobytes() + ba.astype('<f4').tobytes() + np.concatenate([V1, hd + g * k]).astype('<f4').tobytes() + np.concatenate([n, nn]).astype('<f4').tobytes() + bong.astype('<f4').tobytes() + F1.astype('<i4').tobytes()); print('cổ rộng %.0f mm, thêm %d điểm, bỏ %d mặt, vải chặn %d' % (nk * k * 2e3, len(g), (~giu).sum(), chan.sum()))


if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(3) as p: p.starmap(lam, [(sys.argv[1], q) for q in sys.argv[2:]], 1)
