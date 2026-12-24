"""Gỡ tay ra khỏi thân cho nhân vật đã đóng gói: ở mọi động tác, chỗ nào bàn tay, cẳng tay chìm vào áo thì đưa ra vừa đủ, mượt theo thời gian.
python3 go_dinh.py THƯ_MỤC_GAME TÊN...      rồi trong game: godot --headless --path . -s nan/go_dinh.gd -- tệp.json
Tay giữ đồ (hoặc nắm đồ ở tay kia) đứng nguyên chỗ nắm, chỉ khuỷu xoay ra. Tên, độ dài, mốc của động tác không đổi."""
import functools, json, os, struct, subprocess, sys, tempfile
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
import soat_dinh_het as sd
NHIP = 15; MEM = float(os.environ.get('MEM', 1)); BO = {'cai': ('swing', 'shoot'), 'lunet': ('work', 'walk', 'idle', 'talk')}; KHONG = ('phim', 'sit', 'dau', 'diu', 'drink'); BAY = ('cape', 'scarf', 'choang', 'khan', 'daivai')
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def xoay(a, b):
    """Phép xoay ngắn nhất đưa hướng a về hướng b."""
    a, b = unit(a), unit(b); c = np.cross(a, b); s = np.linalg.norm(c); return Ro.identity() if s < 1e-7 else Ro.from_rotvec(c / s * np.arctan2(s, a @ b))


def chim(X, T, Y, N):
    """Độ chìm (m) và hướng ra của từng điểm."""
    d, i = T.query(X, 5, distance_upper_bound=.22); ok = np.isfinite(d).all(1); s = np.zeros(len(X)); h = np.zeros((len(X), 3)); j = i[ok]; q = np.einsum('nkj,nkj->nk', X[ok][:, None] - Y[j], N[j]); ben = np.sqrt(np.maximum(d[ok][:, 0] ** 2 - q[:, 0] ** 2, 0)); s[ok] = np.where((q < 0).all(1) & (ben < .02), -np.median(q, 1), 0); h[ok] = unit(N[j].mean(1)); return s, h


class Tay:
    def __init__(s, S, nm, cha, V, B, W, dung, rest):
        con = lambda goc, cam=(): [i for i in range(len(nm)) if goc in _len(i, cha) and not any(c in _len(i, cha) for c in cam)]
        s.ben = 1. if S == 'L' else -1.; s.a, s.f, s.h = (nm.index(q + S) for q in ('arm', 'fore', 'hand')); w = lambda l: (W * np.isin(B, l)).sum(1); H = con(s.h); F = con(s.f, (s.h,)); A = con(s.a, (s.f,)); wa, wf, wh = w(A), w(F), w(H); r = np.random.default_rng(2)
        vat = np.array([n.startswith('item') for n in nm]); do = (W * vat[B]).sum(1) > .5
        it = lambda m, k: (lambda q: q if len(q) <= k else np.sort(r.choice(q, k, replace=False)))(np.flatnonzero(m & dung))
        x = rest[s.f] - rest[s.a]; duoi = (V - rest[s.a]) @ x / (x @ x) > .6      # nửa dưới bắp tay, tới khuỷu
        s.i = np.concatenate([it((wh > .7) & ~do, 450), it((wf > .6) & ~do, 450), it((wa > .5) & duoi & ~do, 250)]); s.la_tay = wh[s.i] > .7; s.w = np.stack([wa, wf, wh], 1)[s.i]; s.do = it(do & (wh > .5), 300)

    ch, lim, gap0 = None, 0., None
    def tu_nhien(s, u):
        """Phía khuỷu tự buông (cùng luật với nan/do_tay.gd), trong khung ngực."""
        x = s.ch.T @ u; k = np.clip(x[1] / .8, 0, 1); k = k * k * (3 - 2 * k); h = np.array([s.ben * (.4 + .5 * k), -1 + .5 * k, -.45 + .8 * k]); h = h - x * (h @ x); z = np.linalg.norm(h); return s.ch @ (h / z) if z > .2 else None

    def khung(s, ch, sh, el, wr, lim):
        """Đặt khung hình đang tính: khuỷu không được xòe quá lim, trừ khi vốn đã xòe hơn."""
        s.ch = ch; u = unit(wr - sh); q = el - sh; q = q - u * (q @ u); s.lim = lim; s.gap0 = np.linalg.norm(wr - sh); h = s.tu_nhien(u)
        if h is not None and np.linalg.norm(q) > .2 * np.linalg.norm(el - sh): s.lim = max(lim, np.arccos(np.clip(unit(q) @ h, -1, 1)) + .01)

    def buong(s, u, q):
        h = s.tu_nhien(u)
        if h is None: return q
        g = np.arccos(np.clip(h @ q, -1, 1))
        if g <= s.lim: return q
        v = np.cross(h, q); v = unit(v) if np.linalg.norm(v) > 1e-5 else u; return Ro.from_rotvec(v * s.lim).apply(h)

    def giai(s, sh, el, wr, d, e):
        """IK hai khúc: cổ tay dời d, khuỷu ngả về e."""
        l1, l2 = np.linalg.norm(el - sh), np.linalg.norm(wr - el); w2 = wr + d; u = w2 - sh; D = np.linalg.norm(u); u = u / D; D2 = np.clip(D, min(D, np.sqrt(l1 * l1 + l2 * l2 - 2 * l1 * l2 * np.cos(np.radians(33)))) if s.gap0 is None else min(s.gap0, np.sqrt(l1 * l1 + l2 * l2 - 2 * l1 * l2 * np.cos(np.radians(33)))), (l1 + l2) * .997 if D > (l1 + l2) * .997 else D); w2 = sh + u * D2; a = (l1 * l1 - l2 * l2 + D2 * D2) / (2 * D2); r = np.sqrt(max(l1 * l1 - a * a, 0)); q = el + e - sh; q = q - u * (q @ u)
        if np.linalg.norm(q) < 1e-4: q = np.cross(u, (0, 0, 1.)) + 1e-6
        q = s.buong(u, unit(q)); e2 = sh + u * a + q * r; return e2, w2, xoay(el - sh, e2 - sh), xoay(wr - el, w2 - e2)

    def thoang(s, X, sh, el, wr, d, T, P, N, bo, cu, thua=1, buoc=15):
        """Khuỷu nằm sâu trong thân: thử xoay quanh trục vai - cổ tay, lấy góc ít chìm nhất mà ít xoay nhất."""
        u = unit(wr + d - sh); hon = (1e9, 0, np.zeros(3))
        for g in np.radians(np.arange(-120, 121, buoc)):
            e = Ro.from_rotvec(u * g).apply(el - sh) + sh - el; z = chim(s.cho(X, sh, el, wr, s.giai(sh, el, wr, d, e), thua), T, P, N)[0]; z[bo[::thua]] = 0; gia = z.sum() * thua + .9 * abs(g) + .6 * abs(g - cu)
            if gia < hon[0]: hon = (gia, g, e)
        return hon[1:]

    def cho(s, X, sh, el, wr, k, thua=1): e2, w2, RA, RF = k; X = X[::thua]; w = s.w[::thua]; return X + w[:, :1] * (RA.apply(X - sh) + sh - X) + w[:, 1:2] * (RF.apply(X - el) + e2 - X) + w[:, 2:] * (w2 - wr)


def _len(i, cha):
    r = []
    while i >= 0: r.append(i); i = cha[i]
    return r


@functools.lru_cache(2)
def san(path):
    h, V, n, u, B, W, ix, M = sd.doc(path); nm, cha, rest = h['bones'], h['parent'], np.array(h['rest'], np.float32); ten = h['id']
    if any(q + S not in nm for q in ('arm', 'fore', 'hand') for S in 'LR'): return None
    import trimesh
    stuff = np.round(u[:, 0]).astype(int) % 32; la = lambda p: np.array([q.startswith(p) for q in nm]); g = lambda p: (W * la(p)[B]).sum(1); used = np.zeros(len(V), bool); used[ix] = 1; T0 = trimesh.Trimesh(V, ix, process=False); lo = T0.ray.intersects_first(V + n * .0015, n) < 0; toc = stuff == sd.HAIR
    than = lo & used & ~toc & (g(sd.TAY) < .05) & (g(sd.CAM) < .05) & (g(sd.CANH) < .05) & (g(sd.TREN) < .3) & (g(BAY) < .3) & (g(sd.CHAN[-2:]) < .5); r = np.random.default_rng(3); mt = np.flatnonzero(than); mt = mt if len(mt) <= 9000 else np.sort(r.choice(mt, 9000, replace=False)); tay = {S: Tay(S, nm, cha, V, B, W, used & lo, rest) for S in 'LR'}; K = cKDTree(V[mt])
    chinh_ = B[np.arange(len(V)), W.argmax(1)]
    if len(mt) < 200: return None
    ngoai = {i for i in range(len(nm)) if nm[i] != 'root' and cha[i] >= 0 and 'hips' not in [nm[j] for j in _len(i, cha)]}; vat = np.flatnonzero(used & np.isin(chinh_, list(ngoai)))      # đồ đi theo xương riêng: bóng, mũ đặt trên đất
    goc = {S: chim(V[t.i], K, V[mt], n[mt])[0] > .002 for S, t in tay.items()}; ten_clip = [c[0] for c in h['clips']]
    return h, V, n, B, W, M, nm, cha, rest, ten, mt, tay, goc, ten_clip, vat


def lam(viec):
    path, c = viec; o_ = san(path)
    if o_ is None: return c, None, 0, 0
    h, V, n, B, W, M, nm, cha, rest, ten, mt, tay, goc, ten_clip, vat = o_
    for _ in (0,):
        fr = [i for i, q in enumerate(ten_clip) if q == c]; at = np.array([h['clips'][i][1] for i in fr]); vong = h['clips'][fr[0]][2]; F = len(fr); D = {S: np.zeros((F, 3)) for S in 'LR'}; E = {S: np.zeros((F, 3)) for S in 'LR'}; L = {S: np.zeros((F, 3)) for S in 'LR'}; k_ = []; han = .03 if c.startswith(('diu', 'dau')) else .14
        if ten == 'cai' and not c.startswith(KHONG) and not c.endswith('_tay'): han = 0.      # vũ khí của Cai là đồ rời: chỗ nắm không được dời, chỉ khuỷu xoay
        for i in fr:
            m = M[i]; pos = np.einsum('bij,bj->bi', m[..., :3], rest) + m[..., 3]; P, N = sd.dang(m, V[mt], n[mt], B[mt], W[mt]); q = {}
            for S, t in tay.items(): q[S] = (sd.dang(m, V[t.i], n[t.i], B[t.i], W[t.i])[0], pos[t.a], pos[t.f], pos[t.h], sd.dang(m, V[t.do], n[t.do], B[t.do], W[t.do])[0] if len(t.do) else None)
            giu = {}; hai = None      # hai: tay phụ, khi hai tay cùng nắm một món
            for S, o in (('L', 'R'), ('R', 'L')):      # tay cầm đồ, hay bàn tay này chạm vào đồ ở tay kia
                x = q[S][0][tay[S].la_tay]; giu[S] = q[S][4] is not None and len(tay[S].do) > 20 or q[o][4] is not None and len(q[o][4]) > 20 and len(x) and cKDTree(q[o][4]).query(x)[0].min() < .025
                if q[o][4] is not None and len(q[o][4]) > 20 and len(x) and (cKDTree(q[o][4]).query(x)[0] < .02).sum() > 14 and not (q[S][4] is not None and len(tay[S].do) > 20): hai = S
            chap = np.linalg.norm(q['L'][3] - q['R'][3]) < .13; k_.append((P, N, cKDTree(P), q, giu, chap, hai))
        LIM = np.radians(62 if c.split('_')[0] in ('idle', 'walk', 'talk', 'rest', 'listen') else 82); ng = nm.index('chest'); dat = lambda S, f, q: tay[S].khung(M[fr[f]][ng][:, :3], *q[S][1:4], LIM)
        khoa = set()      # bàn tay đang chạm một món đồ rời, hay món ở tay kia mà không phải nắm chung: giữ nguyên chỗ
        for S, t in tay.items():
            o = 'R' if S == 'L' else 'L'; dem = 0
            for f in range(0, F, 2):
                x = k_[f][3][S][0][tay[S].la_tay]; m = M[fr[f]]; do = [sd.dang(m, V[vat], n[vat], B[vat], W[vat])[0]] if len(vat) else []; do += [k_[f][3][o][4]] if k_[f][3][o][4] is not None and len(k_[f][3][o][4]) > 20 and k_[f][6] is None else []
                dem += any(cKDTree(z).query(x)[0].min() < .009 for z in do)
            if dem > 0: khoa.add(S)
        khoa |= {q.split(':')[2] for q in os.environ.get('GIU', '').split(',') if q.split(":")[:2] == [ten, c]}      # GIU=người:động_tác:L : tay ấy không được dời
        def do_sau(dem=False):
            x_ = 0
            for f, (P, N, T, q, giu, chap, hai) in enumerate(k_):
                for S, t in tay.items(): dat(S, f, q); X, sh, el, wr, _ = q[S]; s = chim(t.cho(X, sh, el, wr, t.giai(sh, el, wr, D[S][f] + L[S][f], E[S][f])), T, P, N)[0]; s[goc[S]] = 0; x_ += int((s > .008).sum())
            return x_
        truoc = do_sau()
        if truoc < 8: return c, None, truoc, truoc
        cu = (0., 0.)
        for f, (P, N, T, q, giu, chap, hai) in enumerate(k_):
            if hai is None or khoa: cu = (0., 0.); continue
            dat(hai, f, q); o = 'R' if hai == 'L' else 'L'; X, sh, el, wr, _ = q[hai]; tr = q[o][3] - wr; xa = np.linalg.norm(tr); cot = np.linalg.svd(q[o][4] - q[o][4].mean(0), full_matrices=False)[2][0]; tr = cot * (1 if cot @ tr >= 0 else -1); xa = abs(tr @ (q[o][3] - wr)); s, hu = chim(X, T, P, N); s[goc[hai]] = 0; w_ = np.linalg.norm(el - sh) + np.linalg.norm(wr - el)
            if (s > .02).sum() < 25 and cu == (0., 0.): continue
            hd = (hu * s[:, None]).sum(0); hd[1] = 0; hd = unit(hd) if np.linalg.norm(hd) > 1e-3 else np.array([0, 0, 1.]); hon = (1e9, 0., 0.)
            for tru in np.arange(0, max(xa - .09, .01), .05):
                for day in (0, .04, .08, .12, .16):
                    d = hd * day + tr * tru; e = tay[hai].thoang(X, sh, el, wr, d, T, P, N, goc[hai], 0., 8, 30)[1] if tru or day else np.zeros(3); z = chim(tay[hai].cho(X, sh, el, wr, tay[hai].giai(sh, el, wr, d, e), 8), T, P, N)[0] * 8; z[goc[hai][::8]] = 0; Y, s2, e2, w2, _ = q[o]
                    gia = z.sum() + 8 * tru + 14 * day + 6 * (abs(tru - cu[0]) + abs(day - cu[1])) + 200 * max(0, np.linalg.norm(wr + d - sh) - .985 * w_) + 200 * max(0, np.linalg.norm(w2 + hd * day - s2) - .99 * (np.linalg.norm(e2 - s2) + np.linalg.norm(w2 - e2)))
                    if gia < hon[0]: hon = (gia, tru, day)
            cu = hon[1:]; L[hai][f] = tr * cu[0]; D['L'][f] = D['R'][f] = hd * cu[1]
        co_hai = any(k[6] is not None or k[5] for k in k_)
        for S, t in tay.items():
            cu = 0.
            for f, (P, N, T, q, giu, chap, hai) in enumerate(k_):
                dat(S, f, q); X, sh, el, wr, _ = q[S]; s = chim(X, T, P, N)[0]; s[goc[S]] = 0; b = ~t.la_tay; cu = (t.thoang(X, sh, el, wr, D[S][f] + L[S][f], T, P, N, goc[S], cu, 3) if (s[b] > .03).sum() > 12 or abs(cu) > .1 else (0., np.zeros(3))); E[S][f] = cu[1]; cu = cu[0]
        for luot in range(3):
            for f, (P, N, T, q, giu, chap, hai) in enumerate(k_):
                for vg in range(7 if luot == 0 else 3):
                    dd = {}
                    for S, t in tay.items():
                        dat(S, f, q); X, sh, el, wr, _ = q[S]; s, hu = chim(t.cho(X, sh, el, wr, t.giai(sh, el, wr, D[S][f] + L[S][f], E[S][f])), T, P, N); s[goc[S]] = 0; b = s > .004; dd[S] = np.zeros(3)
                        a = b & t.la_tay
                        if a.sum() > 2: w = s[a]; hd = unit((hu[a] * w[:, None]).sum(0)); dd[S] = hd * (np.percentile(w, 92) + .003) * .8
                        a = b & ~t.la_tay
                        if a.sum() > 2:
                            w = s[a]; hd = unit((hu[a] * w[:, None]).sum(0)); z = np.percentile(w, 92) + .003; E[S][f] += hd * z * 1.6
                            if vg > 2 and (hai or not giu[S]): dd[S] = dd[S] + hd * z * .5      # khuỷu ngả hết cỡ mà vẫn chìm: đưa cả tay ra
                    if chap or hai: x = dd['L'] if np.linalg.norm(dd['L']) > np.linalg.norm(dd['R']) else dd['R']; dd = dict(L=x, R=x)
                    for S in 'LR':
                        tran = 0. if S in khoa else .18 if hai else .02 if giu[S] and not chap else han; D[S][f] += dd[S]; z = np.linalg.norm(D[S][f]); D[S][f] *= min(1, tran / max(z, 1e-9)); z = np.linalg.norm(E[S][f]); E[S][f] *= min(1, .32 / max(z, 1e-9))
                    if all(np.linalg.norm(x) < 1e-4 for x in dd.values()) and vg: break
            md = 'wrap' if vong else 'nearest'
            for Z in (D, E, L):
                chung = np.linalg.norm(Z['L'], axis=1) + np.linalg.norm(Z['R'], axis=1)
                for S in 'LR':
                    x = Z[S][:-1] if vong and F > 3 else Z[S]; z = chung[:len(x)] if co_hai and Z is D else np.linalg.norm(x, axis=1); L_ = len(x); idx = np.arange(L_); y = x.copy()
                    if luot < 2:
                        for i in idx: j = np.arange(i - 1, i + 2); j = j % L_ if vong else np.clip(j, 0, L_ - 1); y[i] = x[j[np.argmax(z[j])]]
                    y = ndimage.gaussian_filter1d(y, MEM * (1.6 if luot < 2 else 1.1), axis=0, mode=md); Z[S] = np.concatenate([y, y[:1]]) if vong and F > 3 else y
        sau_ = do_sau()
        if sau_ >= truoc: return c, None, truoc, truoc
        o = {}
        for S, t in tay.items():
            if max(np.linalg.norm(D[S] + L[S], axis=1).max(), np.linalg.norm(E[S], axis=1).max()) < 1e-3: continue
            ls = {t.a: [], t.f: [], t.h: []}
            for f, i in enumerate(fr):
                dat(S, f, k_[f][3]); X, sh, el, wr, _ = k_[f][3][S]; _, _, RA, RF = t.giai(sh, el, wr, D[S][f] + L[S][f], E[S][f]); G = lambda b: Ro.from_matrix(M[i][b, :, :3]); p, ga, gf, gh = G(cha[t.a]), G(t.a), G(t.f), G(t.h); a2, f2 = RA * ga, RF * gf
                for b, cu, moi in ((t.a, p.inv() * ga, p.inv() * a2), (t.f, ga.inv() * gf, a2.inv() * f2), (t.h, gf.inv() * gh, f2.inv() * gh)): ls[b].append((cu.inv() * moi).as_quat())
            for b, l in ls.items():
                l = np.array(l)
                for i in range(1, len(l)): l[i] *= np.sign(l[i] @ l[i - 1]) or 1
                o[nm[b]] = l.round(5).tolist()
        return c, dict(t=at.round(4).tolist(), xuong=o), truoc, sau_


if __name__ == '__main__':
    goc, names = sys.argv[1], sys.argv[2:]; d = tempfile.mkdtemp(prefix='go-'); from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
    lo_ = [names[i::3] for i in range(3) if names[i::3]]
    with ThreadPoolExecutor(3) as X: [print(r.stdout[-600:]) for r in X.map(lambda l: subprocess.run(['godot', '--headless', '--path', goc, '-s', 'nan/do_dinh.gd', '--', d, str(-NHIP), *l], capture_output=True, text=True), lo_) if 'SCRIPT ERROR' in r.stdout + r.stderr]
    ra = os.environ.get('RA', os.path.join(d, 'go'))
    os.makedirs(ra, exist_ok=True)
    viec = []
    for q in names:
        with open(f'{d}/{q}.bin', 'rb') as f: h = json.loads(f.read(struct.unpack('<I', f.read(4))[0]))
        dem = {}
        for c in h['clips']: dem[c[0]] = dem.get(c[0], 0) + 1
        viec += [(-k, q, c) for c, k in dem.items() if c not in BO.get(q, ())]
    if os.environ.get('CHI'): viec = [v for v in viec if v[2].startswith(tuple(os.environ['CHI'].split(',')))]
    viec.sort(key=lambda v: (v[1], v[0])); kq = {q: ({}, [0, 0]) for q in names}
    with ProcessPoolExecutor(4) as X:
        for (_, q, _), (c, o, a, b) in zip(viec, X.map(lam, [(f'{d}/{q}.bin', c) for _, q, c in viec])):
            kq[q][1][0] += a; kq[q][1][1] += b
            if o: kq[q][0][c] = o
            if a > 8 and os.environ.get('KE'): print('  ', q, c, a, '->', b, flush=True)
    for q, (o, (a, b)) in kq.items(): json.dump(o, open(f'{ra}/{q}.json', 'w')); print(q, f'{a} điểm chìm quá 8 mm -> {b}, sửa {len(o)} động tác', flush=True)
    import shutil; [os.remove(f'{d}/{q}.bin') for q in names]
