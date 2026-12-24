"""Chữa nốt lỗi nhẹ của người đã đóng gói, sau (hoặc thay cho) lanh.py: GODOT=... python3 nan/lanh_nguoi.py VIỆC...
  TÊN:giat:động_tác:giây:L     cả cánh tay bên ấy đi qua chỗ giật trong một phần tư giây, không nhảy trong một khung
  TÊN:het:động_tác             như trên, tự tìm mọi chỗ giật của hai tay
  TÊN:tay:động_tác:khuyu|ra    khuỷu xòe, hoặc tay và đồ cầm lấn vào người
  TÊN:da                       vải hay da bị kéo giãn
  TÊN:lap:động_tác:L           chân giật ở chỗ vòng lặp khép lại
  TÊN:nghieng:động_tác:giây|ca:R:x|y|z:độ:giây_rộng   đồ cầm nghiêng đi một chút
  TÊN:em:động_tác:xương       một xương rung trong vòng lặp thì đi êm lại
  TÊN:chan:động_tác            bàn chân đứng yên suốt động tác thì đứng yên thật
  edric:vo                     vỏ gươm có xương riêng (`vo`): lúc ngồi, quỳ, nằm thì nằm ngang ra sau, không cắm xuống đất
  TÊN:nhan                     chỉ gỡ nhãn `mem` mà lanh.py để lại (nhãn ấy cho quái: đổi vật liệu da và cho thân uốn)
Xong thì chạy xa.gd cho edric. Tên, độ dài, mốc của động tác không đổi."""
import os, sys, subprocess, tempfile, collections
import numpy as np
from scipy.ndimage import gaussian_filter1d as gauss, maximum_filter1d as wide
from scipy.spatial.transform import Rotation as Rot
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import mem, lanh
T_ = mem.T_; tho = mem.thin; mem.thin = lambda x, d: tho(x, d * .25)      # ghi khóa mịn hơn, kẻo bàn chân đứng yên rung li ti


def con(b, goc):
    out = {goc}
    for i, p in enumerate(b.P):
        if p in out: out.add(i)
    return sorted(out)


def giat(b, c, giay, S):
    R, T = b.C[c]; K = len(R); f = int(round(float(giay) / b.h['clips'][c]['secs'] * (K - 1))); w = np.clip(1.5 * np.exp(-(((np.arange(K) - f) / 13) ** 4)), 0, 1)
    for i in con(b, b.i('arm' + S)): R[:, i] = lanh.ease(R[:, i], w, 5.); T[:, i] += (gauss(T[:, i], 5., axis=0, mode='nearest') - T[:, i]) * w[:, None]


def het(b, c, k):
    """Mọi chỗ giật của hai cánh tay trong động tác, vài lượt."""
    for _ in range(4):
        R, T = b.C[c]; G, X = b.fk(R, T); dl = np.linalg.norm(np.diff(X, axis=0), axis=2) / k; wl = lanh.thu.angle(G); n = 0; dt = b.h['clips'][c]['secs'] / (len(R) - 1)
        for S in 'LR':
            l = con(b, b.i('arm' + S)); w = np.zeros(len(dl), bool)
            for x, least in ((dl[:, l], .025), (wl[:, l], .15)): q = np.max([np.roll(x, r, 0) for r in (-5, -4, 4, 5)], 0); w |= ((x > least) & (x > 2.2 * q)).any(1)
            last = -99
            for f in np.nonzero(w)[0]:
                if f - last > 8: giat(b, c, (f + .5) * dt, S); n += 1; last = f
        if not n: break
        print('  ', c, n, 'chỗ')


def chan(b, c):
    R, T = b.C[c]; G, X = b.fk(R, T)
    for S in 'LR':
        ch = [b.i(q + S) for q in ('thigh', 'shin', 'foot')]; p = X[:, ch[-1]]; di = np.linalg.norm(p.max(0) - p.min(0))
        if di > .09: print('  ', c, S, 'chân này có bước, để nguyên: %.0f cm' % (di * 100)); continue
        for i in con(b, ch[-1])[1:]: R[:, i] = Rot.from_matrix(R[:, i]).mean().as_matrix(); T[:, i] = np.median(T[:, i], 0)
        goal = np.repeat(np.median(p, 0)[None], len(p), 0); turn = np.repeat(Rot.from_matrix(G[:, ch[-1]]).mean().as_matrix()[None], len(p), 0); mem.reach(b, R, T, G, X, ch, goal, turn, True)
    R[-1], T[-1] = R[0], T[0]


def tay(b, n, d, c, loi):
    """Chỉ phần tay của lanh.py: `khuyu` khuỷu xòe, `ra` tay hoặc đồ cầm lấn vào người. Chân và thân để nguyên."""
    h, V, B, W, ix, M, S_ = lanh.thu.read(f'{d}/{n}.bin'); k = float(np.clip(h['tall'] * h['size'] / 1.7, .35, 4)) / h['size']; R, T = b.C[c]; held = {}
    caps = [(q['bone'], np.array(q['a'], float), np.array(q['b'], float), float(q['r'])) for q in b.h['shields'] if q['bone'] in ('hips', 'spine', 'spine_002', 'spine_005', 'chest', 'neck', 'head', 'thighL', 'thighR')]
    for S in 'LR':
        v = np.nonzero((W * (B == b.i('item' + S))).sum(1) > .9)[0] if 'item' + S in b.N else np.zeros(0, int); held[S] = V[v[::max(1, len(v) // 90)]] - b.rest[b.i('item' + S)] if len(v) else []
    print('  ', c, loi, lanh.arms(b, R, T, k, caps, held, b.h['clips'][c]['loop'], loi == 'khuyu', loi == 'ra'))


def da(b, n, d):
    """Chỗ vải hay da bị kéo giãn: chia lại xương cho các điểm quanh đó."""
    h, V, B, W, ix, M, S = lanh.thu.read(f'{d}/{n}.bin'); k = float(np.clip(h['tall'] * h['size'] / 1.7, .35, 4)) / h['size']; r = lanh.share(b, V, B, W, ix, k, set(h['loose']))
    if r: print('   da: %d điểm, giãn nhất %.0f cm' % (len(r[0]), r[2] * 100))
    return r[:2] if r else None


def chan_lap(b, c, S):
    """Chân giật ở chỗ vòng lặp khép lại: đùi, ống, bàn chân đi êm qua chỗ nối."""
    R = b.C[c][0]; m = len(R) - 1; w = np.zeros(m); w[[0, 1, 2, 3, -1, -2, -3, -4]] = 1; w = np.tile(np.clip(gauss(w, 1.2, mode='wrap') * 1.1, 0, 1), 3)
    for q in ('thigh', 'shin', 'foot'): i = b.i(q + S); R[:-1, i] = lanh.ease(np.concatenate([R[:-1, i]] * 3), w, 2.6)[m:2 * m]; R[-1, i] = R[0, i]


def nghieng(b, c, giay, S, truc, do, rong):
    """Đồ cầm nghiêng đi `do` độ quanh trục của người (x sang trái, y lên, z trước) quanh lúc `giay` (`ca`: suốt động tác)."""
    R, T = b.C[c]; K = len(R); G, X = b.fk(R, T); h = b.i('hand' + S); t = np.linspace(0, b.h['clips'][c]['secs'], K); w = np.ones(K) if giay == 'ca' else np.exp(-((t - float(giay)) / float(rong)) ** 2); D = Rot.from_rotvec(np.outer(w * np.radians(float(do)), np.eye(3)['xyz'.index(truc)])).as_matrix(); C = G[:, b.i('hips')]
    R[:, h] = T_(G[:, b.P[h]]) @ C @ D @ T_(C) @ G[:, h]


def vo(b, d):
    """Vỏ gươm: các mảnh cứng ở hông trái, miệng vỏ ở trên. Trả về phần chia lại lưới và xương mới."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    h, V, B, W, ix, M, S = lanh.thu.read(d + '/edric.bin'); one = np.unique(np.round(V, 4), axis=0, return_inverse=True)[1].ravel(); e = np.concatenate([ix[:, :2], ix[:, 1:]]); L = connected_components(coo_matrix((np.ones(len(e)), (one[e[:, 0]], one[e[:, 1]])), (one.max() + 1,) * 2), False)[1][one]; hip = b.i('hips'); g = b.i('guom'); ids = []
    for l in np.unique(L):
        m = L == l; lo, hi = V[m].min(0), V[m].max(0)
        if m.sum() > 60 and lo[0] > .12 and hi[0] < .16 and lo[2] < -.05 and hi[1] < 1. and not (B[m][W[m] > .5] == g).any() and (lo[1] < .36 or lo[1] > .90): ids += list(np.nonzero(m)[0])
    ids = np.array(ids); top = V[ids][V[ids][:, 1] > .96].mean(0); tip = V[ids][V[ids][:, 1] < .31].mean(0); n = len(b.N); print('   vỏ gươm: %d điểm, miệng %s mũi %s' % (len(ids), top.round(3), tip.round(3)))
    off = top - b.rest[hip]; go = b.off[g]
    for c, (R, T) in b.C.items():
        K = len(R); G, X = b.fk(R, T); Rv = np.repeat(np.eye(3)[None], K, 0); Tv = np.repeat(off[None], K, 0); a = X[:, hip] + np.einsum('kij,j->ki', G[:, hip], off); u = np.einsum('kij,j->ki', G[:, hip], tip - top); long = np.linalg.norm(tip - top); need = a[:, 1] + u[:, 1] < .10
        if need.any() and c.split('_')[0] in ('sit', 'rise', 'die'):
            san = np.maximum(.045, 0); want = np.clip((san - a[:, 1]) / long, -.98, .5); now = u[:, 1] / long; goc = np.maximum(np.arcsin(want) - np.arcsin(np.clip(now, -1, 1)), 0); goc = np.maximum(gauss(wide(goc, 15, mode='nearest'), 5, mode='nearest'), 0)
            ax = np.cross(u, [0, 1, 0]); ax /= np.maximum(np.linalg.norm(ax, axis=1, keepdims=True), .05); D = Rot.from_rotvec(np.outer(-.85 * goc, [0, 1, 0])).as_matrix() @ Rot.from_rotvec(ax * goc[:, None]).as_matrix();      # xòe sang trái, ra khỏi gấu áo choàng
            Rv = T_(G[:, hip]) @ D @ G[:, hip]
            tra = np.abs(T[:, g] - go).max(1) < .02      # gươm đang nằm trong vỏ
            if tra.any(): Rn = Rv @ R[:, g]; Tn = off + np.einsum('kij,kj->ki', Rv, T[:, g] - off); R[tra, g] = Rn[tra]; T[tra, g] = Tn[tra]
            print('   ', c, 'nâng %.0f°' % np.degrees(goc.max()), 'gươm trong vỏ %d/%d khung' % (tra.sum(), K))
        b.C[c] = [np.concatenate([R, Rv[:, None]], 1), np.concatenate([T, Tv[:, None]], 1)]
    b.N.append('vo'); b.P.append(hip); b.off = np.vstack([b.off, off]); b.rest = np.vstack([b.rest, top])
    bw = np.zeros((len(ids), 8)); bw[:, 0] = n; bw[:, 4] = 65535
    return [dict(name='vo', parent=hip, off=[float(x) for x in off], kind='cung', y0=9., y1=10., z0=9., z1=10., soft=.1, k=0., **{'from': []})], (ids, bw)


if __name__ == '__main__':
    viec = collections.OrderedDict(); [viec.setdefault(a.split(':')[0], []).append(a.split(':')[1:]) for a in sys.argv[1:]]; d = tempfile.mkdtemp(); run = lambda *a: subprocess.run([mem.GODOT, '--headless', '--path', os.path.dirname(HERE), '-s', *a], stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout; lam = [n for n, l in viec.items() if l != [['nhan']]]
    if lam: run('nan/mem_ra.gd', '--', 'ra', d, *lam)
    luoi = [n for n in lam if any(q[0] in ('vo', 'tay', 'da') for q in viec[n])]
    if luoi: run('nan/do_chuyen_dong.gd', '--', d, *luoi)
    for n in lam:
        print(n); b = mem.Beast_(f'{d}/{n}.mem'); more, skin = [], None
        for q in viec[n]:
            if q[0] == 'giat': giat(b, *q[1:])
            if q[0] == 'het': het(b, q[1], b.h.get('tall', 1.7) / 1.7)
            if q[0] == 'da': skin = da(b, n, d)
            if q[0] == 'tay': tay(b, n, d, *q[1:])
            if q[0] == 'lap': chan_lap(b, *q[1:])
            if q[0] == 'nghieng': nghieng(b, *q[1:])
            if q[0] == 'em':
                R_, i = b.C[q[1]][0], b.i(q[2]); m = len(R_) - 1; R_[:-1, i] = lanh.ease(np.concatenate([R_[:-1, i]] * 3), np.ones(3 * m), 3.)[m:2 * m]; R_[-1, i] = R_[0, i]
            if q[0] == 'chan': chan(b, q[1])
            if q[0] == 'vo': more, skin = vo(b, d)
        mem.write(b, f'{d}/{n}.moi', more, skin)
    if lam: print(run('nan/mem_ra.gd', '--', 'vao', d, *lam)[-600:])
    print(run('nan/bo_nhan.gd', '--', *viec)[-600:])
