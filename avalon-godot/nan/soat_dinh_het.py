"""Soát chỗ dính cho mọi nhân vật đã đóng gói, không cần nặn lại: đọc thẳng .res, tóc và vải bay như trong game.
python3 soat_dinh_het.py TÊN...      GOC=thư mục game      SO=số khung mỗi động tác
Chỗ nào ở dáng đứng yên của lưới đã chìm sẵn (ngón trong găng, chân tóc) thì không kể; chỉ kể chỗ sâu thêm khi cử động."""
import json, os, struct, subprocess, sys, tempfile
import numpy as np, trimesh
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); GOC = os.environ.get('GOC', os.path.join(HERE, '..')); SO = os.environ.get('SO', '8')
HAIR = 5; TAY = ('hand', 'f_', 'fing', 'thumb', 'palm', 'metacarpal'); CANH = ('fore', 'khuyu', 'van', 'cotay', 'twist'); TREN = ('arm', 'clavi', 'vai', 'nach', 'delt'); CAM = ('item',); DAU = ('head', 'jaw', 'neck', 'face', 'lid', 'eye', 'brow', 'lip', 'cheek', 'nose', 'teeth', 'tongue'); CHAN = ('thigh', 'shin', 'goi', 'hang', 'calf', 'knee', 'foot', 'toe')


def doc(path):
    b = open(path, 'rb').read(); k = struct.unpack('<I', b[:4])[0]; h = json.loads(b[4:4 + k]); o = 4 + k; N, p = h['points'], h['per']
    def lay(t, n):
        nonlocal o; a = np.frombuffer(b, t, n, o); o += n * 4; return a
    V = lay('<f4', 3 * N).reshape(N, 3); n = lay('<f4', 3 * N).reshape(N, 3); u = lay('<f4', 2 * N).reshape(N, 2); B = lay('<i4', p * N).reshape(N, p); W = lay('<f4', p * N).reshape(N, p); ix = lay('<i4', int(lay('<u4', 1)[0])).reshape(-1, 3); return h, V, n, u, B, W, ix, np.frombuffer(b, '<f4', -1, o).reshape(-1, len(h['bones']), 3, 4)


def dang(M, V, n, B, W):
    H = np.concatenate([V, np.ones((len(V), 1), np.float32)], 1); T = np.einsum('vj,vjkl->vkl', W, M[B]); P = np.einsum('vkl,vl->vk', T, H); q = np.einsum('vkl,vl->vk', T[..., :3], n); return P, q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)


def sau(X, Y, N, xa=.05, lech=.012):
    """Độ sâu (mm, dương là chìm) của X dưới mặt ngoài Y."""
    d, i = cKDTree(Y).query(X, 5, distance_upper_bound=xa, workers=1); ok = np.isfinite(d).all(1); s = np.zeros(len(X)); j = i[ok]; q = np.einsum('nkj,nkj->nk', X[ok][:, None] - Y[j], N[j]); m = np.median(q, 1); ben = np.sqrt(np.maximum(d[ok][:, 0] ** 2 - q[:, 0] ** 2, 0)); s[ok] = np.where((ben < lech) & (q < 0).all(1), -m, 0) * 1000; return s


def soat(path):
    h, V, n, u, B, W, ix, M = doc(path); ten = h['id']; nm = h['bones']; stuff = (np.round(u[:, 0]).astype(int) % 32); la = lambda p: np.array([q.startswith(p) for q in nm]); g = lambda p: (W * la(p)[B]).sum(1); chinh = B[np.arange(len(V)), W.argmax(1)]
    tay, cam, canh, dau, chan, tren = g(TAY) > .6, g(CAM) > .6, g(CANH) > .6, g(DAU) > .6, g(CHAN) > .5, g(TREN) > .3; toc = stuff == HAIR; T = trimesh.Trimesh(V, ix, process=False)
    # mặt ngoài: điểm nhìn thấy trời theo hướng pháp tuyến ở dáng gốc
    hit = T.ray.intersects_first(V + n * .0015, n); lo = hit < 0; dv = np.zeros(len(V), bool); used = np.zeros(len(V), bool); used[ix] = 1
    than = lo & used & ~tay & ~cam & ~canh & ~dau & ~toc & ~tren; mat = lo & used & dau & ~toc
    # món bị che ngay ở dáng gốc, và món che nó (gần hơn 5 cm)
    co = np.flatnonzero((hit >= 0) & used & ~tay & ~cam & ~toc & ~dau & ~canh); che = ix[hit[co]][:, 0]; gan = np.linalg.norm(V[che] - V[co], axis=1) < .05; khac = (np.einsum('ij,ij->i', n[che], n[co]) > .3); co = co[gan & khac]; che = che[gan & khac]; chan_co = co[(chan | (g(('hips', 'eo', 'pelvis')) > .4))[co]]; vay = np.unique(che[np.isin(co, chan_co)])
    vay = vay[lo[vay]]; r = np.random.default_rng(1); it = lambda a, m=2500: a if len(a) <= m else np.sort(r.choice(a, m, replace=False)); F = lambda m: it(np.flatnonzero(m & used)); mt = it(np.flatnonzero(than), 16000); mm = it(np.flatnonzero(mat), 8000); mv = it(vay, 12000)
    doi = [('tay', F(tay & lo), mt, 8), ('cẳng tay', F(canh & lo), mt, 12), ('đồ cầm', F(cam & lo), mt, 8), ('tóc', F(toc & lo & ~(g(('head',)) > .9)), mt, 8), ('tay', F(tay & lo), mm, 6), ('đồ cầm', F(cam & lo), mm, 6)]; ten2 = ['thân', 'thân', 'thân', 'thân', 'mặt', 'mặt']; seen = {}
    goc = [sau(V[x], V[y], n[y]) if len(x) and len(y) > 5 else None for _, x, y, _ in doi]; lot = it(chan_co, 3000)
    for (c, t, tt), m in zip(h['clips'], M):
        P, q = dang(m, V, n, B, W)
        for i, (a, x, y, lim) in enumerate(doi):
            if goc[i] is None: continue
            s = sau(P[x], P[y], q[y]); s = np.where(goc[i] > 2, 0, s); _ghi(seen, (a, 'chìm vào ' + ten2[i], c), s, lim, t, tt, P[x], nm, chinh[x])
        if len(lot) > 20 and len(mv) > 20: s = sau(P[lot], P[mv], -q[mv], .03, .006); _ghi(seen, ('chân, quần', 'lòi qua váy áo', c), s, 6, t, tt, P[lot], nm, chinh[lot])
    return ten, seen


def _ghi(seen, k, s, lim, t, tt, P, nm, b):
    z = int((s > lim).sum())
    if z < 6: return
    w = int(s.argmax()); v = (float(s[w]) * z ** .5, float(s[w]), z, round(100 * z / len(s), 1), t, tt, P[w].round(2).tolist(), nm[b[w]])
    if k not in seen or v[0] > seen[k][0]: seen[k] = v


if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
    d = tempfile.mkdtemp(prefix='dinh-'); names = sys.argv[1:]; lo_ = [names[i::3] for i in range(3) if names[i::3]]
    do = lambda l: subprocess.run([os.environ.get('GODOT', 'godot'), '--headless', '--path', GOC, '-s', 'nan/do_dinh.gd', '--', d, SO, *l], capture_output=True, text=True, timeout=600)
    with ThreadPoolExecutor(3) as X: [print(r.stdout[-400:], r.stderr[-800:]) for r in X.map(do, lo_) if 'SCRIPT ERROR' in r.stdout + r.stderr]
    with ProcessPoolExecutor(3) as X:
        for ten, seen in X.map(soat, [f'{d}/{q}.bin' for q in names]):
            print('==', ten, len(seen), 'chỗ', flush=True)
            for (a, b, c), v in sorted(seen.items(), key=lambda q: -q[1][0])[:int(os.environ.get('DONG', 12))]: print(f'   {c:<12} {a} {b}: sâu {v[1]:.0f} mm, {v[2]} điểm ({v[3]}%), t={v[4]:.2f} [{v[5]:.2f}] {v[6]} {v[7]}', flush=True)
    import shutil; shutil.rmtree(d)
