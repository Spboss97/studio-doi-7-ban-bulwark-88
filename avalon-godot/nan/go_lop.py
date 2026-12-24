"""Áo trong lòi qua áo ngoài thành đốm: tìm các đốm nhỏ của một lớp vải nổi lên giữa vùng đã bị lớp khác che, ở nhiều tư thế, rồi kéo riêng đốm ấy lùi vào.
python3 go_lop.py THƯ_MỤC_BIN TÊN...   (tệp .bin do do_dinh.gd ghi)   ghi TÊN.v cạnh đó; rồi day_toc.gd nạp vào .res, xa.gd dựng bản xa.
SO=số tư thế   KE=1 kể từng cặp lớp và cỡ từng lớp   EP=tên:trong<ngoài,... ép cả lớp trong nằm dưới lớp ngoài (số lớp như KE in ra)   SAU=sâu nhất (m)"""
import os, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import soat_dinh_het as sd
HO, SAU, VONG = .0035, float(os.environ.get('SAU', .030)), 4
KHONG = ('item', 'van', 'f_', 'fing', 'thumb', 'hand', 'head', 'jaw', 'face', 'eye', 'lid', 'brow', 'lip')


def lam(path):
    h, V, n, u, B, W, ix, M = sd.doc(path); nm, cha, N = h['bones'], h['parent'], len(V); V0 = V.copy(); chinh = B[np.arange(N), W.argmax(1)]; bo = np.zeros(len(nm), bool)
    for i, q in enumerate(nm): bo[i] = q.startswith(KHONG) or (cha[i] >= 0 and bo[cha[i]])
    _, w = np.unique(np.round(V / 1e-4).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); K = w.max() + 1; F = w[ix]; E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); dau = np.zeros(K, int); dau[w] = np.arange(N)
    noi = lambda e: connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (K, K)), False)[1]; lab = noi(E); to = np.bincount(lab); used = np.zeros(K, bool); used[F] = 1
    e, c = np.unique(np.sort(E, 1), axis=0, return_counts=True); mep = np.zeros(K, bool); mep[e[c == 1].ravel()] = 1
    toc = np.round(u[dau, 0]).astype(int) % 32 == sd.HAIR; ok = used & ~bo[chinh[dau]] & ~toc & (to[lab] > 120); idx = {q: np.flatnonzero(ok & (lab == q)) for q in np.unique(lab[ok])}; deg = np.maximum(np.bincount(E.ravel(), minlength=K), 1)
    cung = np.array([q.startswith(('arm', 'fore', 'khuyu', 'vai', 'cap')) for q in nm])[chinh[dau]]      # tay áo không bị ép vào thân
    ks = [i for i, q in enumerate(h['clips']) if q[0] not in ('die', 'rise', 'hit')]; ks = ks[::max(1, len(ks) // int(os.environ.get('SO', 12)))]; ke = {}; dem = []; sau = 0; ep = [tuple(map(int, q.split(':')[1].split('<'))) for q in os.environ.get('EP', '').split(',') if q.startswith(h['id'] + ':')]
    for vong in range(VONG):
        lui = np.zeros(K); tong = 0
        for k in ks:
            P, Q = sd.dang(M[k], V, n, B, W); P = P[dau]; Q = np.stack([np.bincount(w, Q[:, c], K) for c in range(3)], 1); Q /= np.maximum(np.linalg.norm(Q, axis=1, keepdims=True), 1e-9); che = np.zeros(K, bool); loi = np.zeros(K); qua = np.zeros(K, int)
            for o, O in idx.items():
                t = cKDTree(P[O]); X = np.flatnonzero(ok & (lab != o)); d, j = t.query(P[X], distance_upper_bound=SAU + .005); g = np.isfinite(d); x, v = X[g], O[j[g]]; s = ((P[x] - P[v]) * Q[v]).sum(1); z = ((Q[x] * Q[v]).sum(1) > .3) & ~mep[v]
                che[x[z & (s < -.0005)]] = 1; m = z & (s >= -.0005) & (s < SAU); r = x[m]; b = s[m] + .001; tot = b > loi[r]; loi[r[tot]] = b[tot]; qua[r[tot]] = o
            them = np.zeros(K, bool)
            for a, o in ep: them |= (loi > 0) & (lab == a) & (qua == o) & (~cung | (h['id'] == 'dan_2'))
            ho = ok & ~che; l = noi(E[ho[E].all(1)]); so = np.bincount(l[ho], minlength=K); co = np.bincount(l[ho & (loi > 0)], minlength=K); vien = np.bincount(l[ho & mep], minlength=K); dom = (so >= 1) & (so < 3500) & (co > .7 * so) & (vien < .1 * so + 1)
            x = np.flatnonzero(ho & (loi > 0)); x = x[(dom[l[x]] & (so[l[x]] < .25 * to[lab[x]])) | them[x]]; tong += len(x); np.maximum.at(lui, x, loi[x] + HO)
            if vong == 0:
                for i in x: q = (lab[i], qua[i], nm[chinh[dau[i]]]); ke[q] = ke.get(q, 0) + 1
        dem.append(tong)
        if vong == VONG - 1: break
        L = lui.copy()
        for _ in range(5): s = np.bincount(E[:, 0], L[E[:, 1]], K) + np.bincount(E[:, 1], L[E[:, 0]], K); L = np.maximum(lui, .9 * s / deg)
        L[(L < .0003) | ~ok] = 0; sau = max(sau, L.max()); nn = np.stack([np.bincount(w, n[:, c], K) for c in range(3)], 1); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); V = V - (nn * L[:, None])[w]; D = V - V0; r = np.linalg.norm(D, axis=1, keepdims=True); V = V0 + D * np.minimum(1, (SAU + .01) / np.maximum(r, 1e-9))
    d = np.linalg.norm(V - V0, axis=1); V.astype('<f4').tofile(path[:-4] + '.v'); print(f"{h['id']}: đốm lòi {' -> '.join(map(str, dem))} (tổng {len(ks)} tư thế), dời {(d > 0).sum()} điểm, xa nhất {d.max() * 1000:.0f} mm", flush=True)
    if os.environ.get('KE'): print('\n'.join('   [%d] %d điểm, cao %.2f..%.2f, %s' % (q, len(O), V0[dau[O], 1].min(), V0[dau[O], 1].max(), nm[np.bincount(chinh[dau[O]]).argmax()]) for q, O in sorted(idx.items(), key=lambda t: -len(t[1]))[:12]), flush=True); print('\n'.join('   lớp %d qua lớp %d ở %s: %d' % (*q, m) for q, m in sorted(ke.items(), key=lambda t: -t[1])[:8]), flush=True)


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as X: list(X.map(lam, [os.path.join(sys.argv[1], n + '.bin') for n in sys.argv[2:]]))
