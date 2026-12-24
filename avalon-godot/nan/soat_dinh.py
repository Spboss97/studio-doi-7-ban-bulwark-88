"""Soát chỗ dính: tóc chìm vào áo, tay và đồ cầm đâm vào người, đùi và quần lòi ra khỏi váy, da lòi khỏi áo.
python3 soat_dinh.py TÊN...   (đã nặn, đã đóng gói .res; đọc ra/TÊN_manh.npz)      GOC=thư mục game      SO=số khung mỗi động tác"""
import os, sys, tempfile, subprocess, importlib.util
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); GOC = os.environ.get('GOC', os.path.join(HERE, '..')); SO = int(os.environ.get('SO', 14))
_s = importlib.util.spec_from_file_location('tcd', os.path.join(HERE, '..', 'tuyen', 'thu-chuyen-dong.py')); T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
# (món phải ở ngoài, mặt vải) và (món phải ở trong, mặt vải), sai quá ngần này milimét thì kể
NGOAI = [('toc', 'ao_than', 5), ('tay', 'ao_than', 6), ('tay', 'vay', 6), ('cam', 'ao_than', 4), ('cam', 'vay', 4), ('cam', 'mat', 3), ('tay', 'mat', 4), ('ao_tay', 'ao_than', 10), ('ao_tay', 'vay', 8), ('choang', 'ao_than', 4), ('choang', 'vay', 4)]
TRONG = [('quan', 'vay', 3), ('da', 'vay', 3), ('da_than', 'ao_than', 3)]


def sau(X, Y, NY, ria):
    """Khoảng cách có dấu của X tới mặt Y (dương là ngoài); chỉ tính nơi gần mặt và không phải mép vải."""
    d, i = cKDTree(Y).query(X, 5, workers=2); s = np.einsum('nkj,nkj->nk', X[:, None] - Y[i], NY[i]); m = np.median(s, 1); lech = np.sqrt(np.maximum(d[:, 0] ** 2 - s[:, 0] ** 2, 0)); return np.where((d[:, 0] < .06) & (lech < .008) & ~ria[i].any(1), m, np.nan)


def phap(V, f):
    n = np.zeros_like(V); c = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]])
    for j in range(3): np.add.at(n, f[:, j], c)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def soat(path, ten):
    h, V, B, W, ix, M, S = T.read(path); m = np.load(os.path.join(HERE, 'ra', ten + '_manh.npz')); lop = np.repeat(m['ten'], m['dai'])
    if len(lop) != len(V): print(ten, 'số điểm lệch', len(lop), len(V)); return 1
    lop = lop.astype('U12'); nm = h['bones']; tay = np.array([n.startswith(('arm', 'fore', 'khuyu', 'cotay', 'van', 'twist', 'hand')) for n in nm]); wt = (W * tay[B]).sum(1); a = lop == 'ao'; at = a & (wt > .80); an = a & (wt < .05); G = {n: np.flatnonzero(lop == n) for n in set(lop)}; G['ao_tay'] = np.flatnonzero(at); G['ao_than'] = np.flatnonzero(an); o = 0
    if len(G['ao_tay']): G['ao_tay'] = G['ao_tay'][cKDTree(V[G['ao_than']]).query(V[G['ao_tay']])[0] > .045]      # nách liền thân thì không kể
    gan = lambda p_: np.array([n.startswith(p_) for n in nm]); co_ = (W * gan(('head', 'neck', 'gay', 'jaw', 'co'))[B]).sum(1)
    if 'da' in G: G['da_than'] = G['da'][(wt[G['da']] < .05) & (co_[G['da']] < .05) & (V[G['da'], 1] > .55 * V[:, 1].max())]
    k = 0; seen = {}
    F = {}      # mặt của từng món vải, mép
    for y in {q[1] for q in NGOAI + TRONG}:
        if y not in G or not len(G[y]): continue
        w = np.zeros(len(V), bool); w[G[y]] = 1; f = ix[w[ix].all(1)]; vv = V.round(5); _, u = np.unique(vv[G[y]], axis=0, return_inverse=True); g = np.full(len(V), -1); g[G[y]] = u.ravel(); e = np.sort(np.concatenate([g[f[:, :2]], g[f[:, 1:]], g[f[:, [2, 0]]]]), 1); q, c = np.unique(e, axis=0, return_counts=True); bien = np.zeros(g.max() + 1, bool); bien[q[c == 1].ravel()] = 1; r = np.zeros(len(V), bool); r[G[y]] = bien[g[G[y]]]
        n = phap(V, f); keep = G[y]
        if y == 'vay':      # tấm vải hai mặt: chỉ lấy mặt ngoài
            c0 = V[keep].mean(0); out = ((V[keep] - c0) * [1, 0, 1] * n[keep]).sum(1); sg = np.sign(out.sum()); keep = keep[(np.linalg.norm((V[keep] - c0)[:, [0, 2]], axis=1) > 0) & (out > 0)]
        used = np.zeros(len(V), bool); used[f] = 1; keep = keep[used[keep]]; F[y] = (keep, f, r)
    dau = {y: np.sign((phap(V, F[y][1])[F[y][0]] * (V[F[y][0]] - V[F[y][0]].mean(0))).sum()) or 1 for y in F}
    for c in h['clips']:
        fr = np.unique(np.linspace(0, c['frames'] - 1, SO).astype(int)); P = T.skinned(M[o + fr], V, B, W); o += c['frames']
        for j, X in zip(fr, P):
            N = {y: phap(X, F[y][1]) * dau[y] for y in F}
            for ds, dk in ((NGOAI, -1), (TRONG, 1)):
                for x, y, lim in ds:
                    if x not in G or y not in F or not len(G[x]): continue
                    ky = F[y][0]; ix_ = G[x][::max(len(G[x]) // 6000, 1)]; s = sau(X[ix_], X[ky], N[y][ky], F[y][2][ky]) * 1000 * dk; bad = s > lim
                    if bad.sum() >= 3:
                        q = (x, y, c['name']); w = np.nanargmax(np.where(bad, s, np.nan)); z = (float(s[w]), int(bad.sum()), round(100 * bad.mean(), 1), round(float(j * c['dt']), 2), X[ix_[w]].round(2).tolist(), nm[B[ix_[w], 0]])
                        if q not in seen or z[0] > seen[q][0]: seen[q] = z
    for (x, y, c), z in sorted(seen.items(), key=lambda q: -q[1][0]): print('%-14s %-5s %-7s %s %-8s %4.0f mm  %4d điểm %4.1f%%  t=%.2f  %s  %s' % (ten, c, x, 'vào' if (x, y) in {q[:2] for q in NGOAI} else 'lòi qua', y, *z))
    if not seen: print(ten, 'không chỗ nào dính')


if __name__ == '__main__':
    d = tempfile.mkdtemp(prefix='dinh-'); n = sys.argv[1:]; subprocess.run([os.environ.get('GODOT', 'godot'), '--headless', '--path', GOC, '-s', 'nan/do_chuyen_dong.gd', '--', d, *n], capture_output=True, timeout=100)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as X: list(X.map(soat, [os.path.join(d, q + '.bin') for q in n], n))
