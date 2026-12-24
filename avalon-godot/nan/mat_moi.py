"""Năm khuôn mặt mới cho thị trấn và tòa thành: chu_thanh, chu_trang_suc, linh_gac, tre_trai, tre_gai.
Pha các bộ mốc mặt đã nặn trong dự án theo tỉ lệ, đẩy đất sét thành nét riêng (gò má, mũi, hàm, tuổi), rồi vẽ lại da. Ghi mau/TÊN.npz và trả tấm da để ghép vào tấm vẽ chung của người đó (ve_vai.py).
python3 mat_moi.py [TÊN ...]      ghi mau/TÊN.npz và ra/TÊN_da.png"""
import os, sys
from carys_mau import *
G_ = [10, 151, 9, 8, 168, 6, 197, 195, 5, 4, 1, 19, 94, 2, 164, 0, 11, 12, 13, 14, 15, 16, 17, 18, 200, 199, 175, 152]      # mốc trên trục giữa
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def doi(dst):
    """Hai bên mặt như nhau: trung bình với bóng gương."""
    m = L('mari')['dst'][:468]; j = np.array([np.linalg.norm(m - q * [-1, 1, 1], axis=1).argmin() for q in m]); d = dst.copy(); d[:468] = (dst[:468] + dst[:468][j] * [-1, 1, 1]) / 2; e = (dst[468] + dst[473] * [-1, 1, 1]) / 2
    for a, g in ((468, 1), (473, -1)): d[a:a + 5] = dst[a:a + 5] - dst[a] + e * [g, 1, 1]
    return d


def day(v, net):
    """net: ((x, y, z) tâm, r, (dx ra ngoài, dy, dz)), mét, hai bên như nhau."""
    v = v.copy(); s = np.sign(v[:, 0]); a = np.abs(v[:, 0])
    for (x, y, z), r, d in net: w = np.exp(-(((a - x) ** 2 + (v[:, 1] - y) ** 2 + (v[:, 2] - z) ** 2) / r ** 2)); v += w[:, None] * np.c_[s * d[0], np.full(len(v), d[1]), np.full(len(v), d[2])]
    return v


def tre(k):
    """Nét trẻ con: mặt dưới ngắn, mắt to, mũi nhỏ và hếch, má đầy, cằm nhỏ. k: 0 người lớn, 1 chừng tám tuổi."""
    def f(v):
        v = v.copy(); s = np.sign(v[:, 0]); a, y, z = np.abs(v[:, 0]), v[:, 1].copy(), v[:, 2].copy()
        w = np.exp(-(((a - .0335) / .021) ** 2 + ((y - .1094) / .014) ** 2) ** 1.5) * (z > .03); v[:, 0] += s * (a - .0335) * w * .20 * k; v[:, 1] += (y - .1094) * w * .46 * k; v[:, 2] += w * .0016 * k      # mắt to, hốc mắt nông
        n = np.exp(-(a / .022) ** 2 - np.abs((y - .068) / .024) ** 2.5) * (z > .06); v[:, 0] -= s * a * n * .20 * k; v[:, 2] -= n * k * (.0078 * np.exp(-((y - .066) / .016) ** 2) + .0052 * np.exp(-((y - .092) / .014) ** 2)); v[:, 1] += n * k * .0044 * np.exp(-((y - .064) / .012) ** 2)      # mũi nhỏ, hếch
        v[:, 1] += k * .21 * np.maximum(.090 - y, 0) * sm(-.03, .02, z)      # mặt dưới ngắn lại
        c = np.exp(-(((a - .042) / .021) ** 2 + ((y - .050) / .022) ** 2)) * sm(.0, .03, z); v[:, 0] += s * c * .0012 * k; v[:, 2] += c * .0040 * k; j = sm(.036, -.004, y) * sm(-.075, -.030, y) * sm(.018, .050, a); v[:, 0] -= s * j * .0085 * k; j2 = np.exp(-((y - .030) / .024) ** 2) * sm(.044, .066, a) * sm(-.03, .02, z); v[:, 0] -= s * j2 * .0045 * k      # má bầu phía trước, hàm thon
        q = np.exp(-(((a - .024) / .016) ** 2 + ((y - .010) / .014) ** 2)) * sm(.02, .05, z); v[:, 0] -= s * q * .0030 * k; b = np.exp(-(a / .045) ** 2 - ((y - .150) / .022) ** 2) * sm(.03, .06, z); v[:, 2] += b * .0030 * k      # cằm nhỏ, trán dô
        m = np.exp(-((y - .040) / .012) ** 4 - (a / .034) ** 4) * (z > .05); v[:, 0] -= s * a * m * .26 * k; v[:, 1] -= (y - .0405) * m * .18 * k; return v
    return f


# TÊN: (tỉ lệ pha mốc, nét riêng, tỉ lệ trẻ con)
MAT = {
    'chu_thanh': (dict(mari=.22, nesta=.50, cai=.28), (((.055, .083, .056), .016, (.0022, .0022, .0020)), ((.044, .048, .062), .016, (-.0052, 0, -.0030)), ((.050, .026, .035), .016, (-.0030, .0008, -.001)), ((0, .000, .080), .016, (0, -.0056, .0004)), ((0, .090, .100), .013, (0, .0004, .0040)), ((0, .066, .114), .010, (0, -.0016, .0018)), ((.012, .064, .098), .009, (-.0014, 0, 0)), ((.036, .134, .088), .014, (0, .0030, .0002)), ((0, .030, .090), .010, (0, -.0016, .0008)), ((.026, .041, .080), .008, (-.0010, .0006, 0))), 0.),
    'chu_trang_suc': (dict(mari=.42, nesta=.58), (((.050, .060, .055), .018, (.0036, 0, .0022)), ((.050, .028, .035), .016, (.0030, 0, .0012)), ((0, .000, .080), .016, (0, .0042, -.0004)), ((0, .066, .112), .011, (0, -.0008, -.0016)), ((.013, .063, .098), .009, (.0022, 0, .0006)), ((.033, .109, .080), .012, (.0010, 0, .0006)), ((.036, .134, .088), .014, (0, .0006, 0)), ((.027, .041, .080), .009, (.0018, .0016, 0)), ((0, .042, .100), .010, (0, 0, .0014))), .22),
    'linh_gac': (dict(cai=.80, nesta=.20), (((.052, .030, .035), .018, (.0050, -.0010, .0016)), ((0, .000, .085), .018, (0, -.0020, .0020)), ((.020, .002, .082), .012, (.0030, 0, .0012)), ((0, .088, .100), .010, (0, 0, .0030)), ((0, .066, .118), .011, (0, .0004, -.0012)), ((.014, .064, .100), .010, (.0026, 0, .0010)), ((.034, .128, .092), .014, (0, -.0024, .0026)), ((.055, .083, .056), .016, (.0024, 0, .0010))), 0.),
    'tre_trai': (dict(mari=.80, cai=.20), (((.055, .083, .056), .016, (-.0006, 0, 0)), ((0, .092, .098), .012, (0, 0, -.0012)), ((.036, .134, .088), .014, (0, -.0010, 0)), ((.027, .041, .080), .009, (.0012, .0006, 0))), 1.0),
    'tre_gai': (dict(mari=1.), (((.050, .055, .055), .018, (-.0014, 0, .0004)), ((0, .000, .080), .016, (0, -.0012, 0)), ((.040, .1125, .078), .010, (.0004, .0008, 0)), ((.036, .136, .088), .014, (0, .0018, 0)), ((0, .042, .100), .010, (0, 0, -.0004))), .86),
}

# Sáu cô nặn lại từ mẫu chữ T chủ dự án gửi (mau/mauT.npz: 468 mốc đo trên "Female human body in underwear" của oiknoohs, Sketchfab, CC BY 4.0), pha với các mặt trong dự án cho mỗi người một nét.
MAT.update({
    'npc_01': (dict(mauT=.55, nesta=.25, mari=.20), (((.046, .062, .062), .018, (.0026, 0, .0022)), ((0, .066, .112), .010, (0, .0010, -.0006)), ((.013, .064, .098), .009, (.0014, 0, 0)), ((.026, .040, .079), .009, (.0014, .0014, 0)), ((0, .000, .080), .016, (0, .0010, 0))), 0.),      # Wenna: má tròn, miệng hay cười
    'npc_04': (dict(mauT=.70, mari=.30), (((.052, .030, .035), .018, (.0024, 0, .0010)), ((0, .000, .080), .016, (0, -.0008, .0008)), ((.050, .078, .058), .016, (.0014, .0006, .0010)), ((0, .040, .100), .012, (0, 0, .0010)), ((.040, .110, .078), .010, (.0006, .0004, 0))), .10),      # Ebba: trẻ, hàm khoẻ, môi đầy
    'npc_05': (dict(mauT=.45, nesta=.45, mari=.10), (((.048, .055, .058), .018, (.0006, 0, .0012)), ((0, .090, .100), .013, (0, 0, .0012)), ((.013, .064, .098), .009, (-.0010, 0, 0)), ((.050, .026, .035), .016, (-.0012, 0, 0))), 0.),      # Sơ Odile: thanh, hiền
    'npc_08': (dict(mauT=.42, nesta=.58), (((.054, .080, .056), .016, (.0022, .0006, .0014)), ((.050, .028, .035), .018, (.0030, 0, .0010)), ((0, .000, .082), .016, (0, -.0014, .0010)), ((0, .088, .100), .011, (0, 0, .0016)), ((.036, .130, .090), .014, (0, -.0008, .0010))), 0.),      # Sigrun: xương to, dày dạn
    'npc_10': (dict(mauT=.60, mari=.40), (((.050, .026, .035), .016, (-.0026, .0006, -.0004)), ((0, .000, .080), .015, (0, -.0022, .0004)), ((.013, .064, .098), .009, (-.0014, 0, 0)), ((.054, .082, .056), .016, (.0008, .0014, .0010)), ((.040, .1125, .078), .010, (.0008, .0006, 0))), 0.),      # Morwen: thon, thanh thoát
    'chu_vu_khi': (dict(mauT=.60, carys=.15, nesta=.25), (((.054, .081, .056), .016, (.0014, .0006, .0012)), ((.052, .028, .035), .018, (.0016, 0, .0006)), ((0, .088, .100), .011, (0, 0, .0012)), ((.036, .131, .088), .014, (0, -.0010, .0006))), 0.),      # chủ tiệm vũ khí: rắn rỏi
})
for n_ in ('npc_01', 'npc_04', 'npc_05', 'npc_08', 'npc_10', 'chu_vu_khi'): w_, net_, k_ = MAT[n_]; MAT[n_] = (w_, tuple((p, r, tuple(1.9 * q for q in d)) for p, r, d in net_), k_)      # nét riêng đậm lên cho sáu người khỏi giống nhau
SAU_CO = {
    'npc_01': dict(lo=dict(mari=.65, nesta=.35), hi=dict(mari=.85, nesta=.22), tone='cd9673', sat=.85, ma=.34, moi=('a85a4c', .60), may=('63301c', .60), tan=420, nho=.62),
    'npc_04': dict(lo=dict(mari=1.), hi=dict(mari=.85), tone='94593a', sat=.85, ma=.16, moi=('96483a', .60), may=('1c1512', .85)),
    'npc_05': dict(lo=dict(mari=.55, nesta=.45), hi=dict(mari=.60, nesta=.35), tone='d2a68c', sat=.76, ma=.08, moi=('a86a60', .60), may=('7c736a', .45)),
    'npc_08': dict(lo=dict(mari=.45, nesta=.55), hi=dict(mari=.55, nesta=.48), tone='c58d70', sat=.84, ma=.32, moi=('a4625a', .55), may=('b7a578', .50)),
    'npc_10': dict(lo=dict(mari=1.), hi=dict(mari=.62), tone='dccfcb', sat=.45, ma=.05, moi=('a8808a', .70), may=('a9adbb', .65)),
    'chu_vu_khi': dict(lo=dict(mari=.70, nesta=.30), hi=dict(mari=.85, nesta=.22), tone='b57b58', sat=.82, ma=.16, moi=('9c564c', .55), may=('3a2618', .65))}

# Năm bà chủ tiệm vũ khí còn lại: chung khuôn mặt với chu_vu_khi, khác nước da, mày, môi và dấu riêng.
# nev: nốt ruồi (x, y, bán kính, đậm); seo: vết sẹo vẽ (x0, y0, x1, y1, cong, rộng); dom: đốm nâu tuổi già; ke: viền mắt kẻ đen. Mét, hệ đầu, x dương là bên trái của người.
for n_ in ('nesse', 'isolt', 'signe', 'hedda', 'cerys'): MAT['chu_vu_khi_' + n_] = MAT['chu_vu_khi']
SAU_CO.update({
    'chu_vu_khi_nesse': dict(lo=dict(mari=.50, nesta=.50), hi=dict(mari=.50, nesta=.62), tone='c49a80', sat=.70, ma=.12, moi=('a27068', .60), may=('b9b2a8', .62), dom=26, nev=((.031, .022, .0016, .75),)),
    'chu_vu_khi_isolt': dict(lo=dict(mari=.55, nesta=.45), hi=dict(mari=.70, nesta=.45), tone='a8744e', sat=.82, ma=.10, moi=('7a3026', .70), may=('1e1512', .85), ke=.34, nev=((.0245, .0535, .0013, .9),)),
    'chu_vu_khi_signe': dict(lo=dict(mari=1.), hi=dict(mari=.80), tone='cf9a7c', sat=.88, ma=.42, moi=('bd6c58', .55), may=('a04e1c', .80), tan=900, nho=.92, seo=((.0375, .1480, .0455, .1215, .0012, .0011),)),
    'chu_vu_khi_hedda': dict(lo=dict(mari=.85, nesta=.15), hi=dict(mari=.90, nesta=.12), tone='c08a68', sat=.84, ma=.26, moi=('b0705e', .45), may=('b08a50', .75), seo=((-.030, .0800, .026, .0900, -.0020, .0017), (-.0120, .0500, -.0165, .0330, .0006, .0012))),
    'chu_vu_khi_cerys': dict(lo=dict(mari=1.), hi=dict(mari=.62), tone='dcb8a4', sat=.66, ma=.14, moi=('b8665f', .65), may=('1c1614', .85), nev=((-.0400, .0930, .0012, .9), (-.0330, .0560, .0010, .75)))})


def moc(name):
    w, net, k = MAT[name]; D = {n: doi(L(n)['dst']) for n in w}; m = L('mari'); f = lambda v: tre(k)(day(v, net)); base = sum(D[n] * q for n, q in w.items()); mb = doi(m['dst']); y0 = mb[G_, 1]; o = np.argsort(y0); p = m['prof']; y = p[:, 0] + np.interp(p[:, 0], y0[o], (base - mb)[G_, 1][o]); z = p[:, 1] + ndimage.gaussian_filter1d(np.interp(p[:, 0], y0[o], (base - mb)[G_, 2][o]), 3); dst = f(base); q = f(np.c_[y * 0, y, z]); o = np.argsort(q[:, 1]); q = q[o]; q = q[np.r_[True, np.diff(q[:, 1]) > 1e-6]]; yy = np.linspace(q[0, 1], q[-1, 1], 160); np.savez(os.path.join(HERE, 'mau', name + '.npz'), src=m['src'], dst=dst, ok=m['ok'], prof=np.c_[yy, np.interp(yy, q[:, 1], q[:, 2])]); return dst


def da(name, dst):
    """Vẽ da: lấy nét mịn (lỗ chân lông, sợi mày, môi) của các tấm trong dự án theo tỉ lệ riêng, còn sắc da, má, môi, tàn nhang, nếp tuổi, râu tô mới."""
    K = SAU_CO.get(name) or dict(chu_thanh=dict(lo=dict(mari=.45, nesta=.55), hi=dict(mari=.55, nesta=.56), tone='dcae92', sat=.72, ma=.12, moi=('a8685a', .75), may=('6e655f', .55)), chu_trang_suc=dict(lo=dict(mari=.55, nesta=.45), hi=dict(mari=.75, nesta=.40), tone='a86f48', sat=.80, ma=.22, moi=('8a3a34', .55), may=('241812', .85)),
             linh_gac=dict(lo=dict(cai=.9, nesta=.1), hi=dict(cai=1., nesta=.20), tone='bd8562', sat=.85, ma=.35, moi=('9a5e50', .3), may=('5a3a20', .4)), tre_trai=dict(lo=dict(mari=1.), hi=dict(mari=.62), tone='e0a988', sat=.85, ma=.45, moi=('cf8a74', .75), may=('8a6236', .25), tan=260), tre_gai=dict(lo=dict(carys=1.), hi=dict(carys=.50), tone='d59a74', sat=.85, ma=.42, moi=('c98069', .75), may=('5a3a28', .20)))[name]
    T = {n: warp(n, dst) for n in {*K['lo'], *K['hi']}}; al = np.min([T[n][..., 3] for n in T], 0); lo_ = lambda c, s: ndimage.gaussian_filter(c, (s, s, 0)); N = 1024; yy, xx = np.mgrid[0:N, 0:N] / N; X, Y = np.abs(xx * BOX[2] - BOX[0]), BOX[1] - yy * BOX[2]; bl = lambda x, y_, rx, ry: np.exp(-((X - x) / rx) ** 2 - ((Y - y_) / ry) ** 2)[..., None]
    S = 11 if name.startswith('tre') else 14; c = sum(lo_(T[n][..., :3], S) * q for n, q in K['lo'].items()) + sum((T[n][..., :3] - lo_(T[n][..., :3], S)) * q for n, q in K['hi'].items())
    if name.startswith('tre'):      # da trẻ con mịn, không quầng, không rãnh má; giữ mắt, mày, môi, lỗ mũi
        lo2 = lo_(c, 46); giu = np.zeros((N, N))
        for i, rx, ry in ((468, .020, .010), (473, .020, .010), (13, .026, .009), (2, .013, .005)): giu = np.maximum(giu, np.exp(-(((xx * BOX[2] - BOX[0] - dst[i, 0]) / rx) ** 2 + ((Y - dst[i, 1]) / ry) ** 2) ** 2))
        giu = np.maximum(giu, .50 * np.exp(-((Y - dst[[105, 334], 1].mean()) / .007) ** 4) * (X < .056) * (X > .010)); c = lo2 * 1.03 * (1 - giu[..., None]) * .62 + c * (1 - .62 * (1 - giu[..., None]))
    mat_ = np.zeros((N, N))      # vùng mắt giữ nguyên nét
    for i in (468, 473): mat_ = np.maximum(mat_, np.exp(-(((xx * BOX[2] - BOX[0] - dst[i, 0]) / .019) ** 2 + ((Y - dst[i, 1]) / .0085) ** 2) ** 2))
    on = al > .9; g = c.mean(-1, keepdims=True); c = g + (c - g) * K['sat']; mean = c[on & (mat_ < .1)].mean(0); c = c * (hx(K['tone']) / mean)
    cy = dst[[50, 280], 1].mean(); ck = hx('d0604c') * (hx(K['tone']).mean() / .62); c = c + (ck * (c.mean(-1, keepdims=True) / ck.mean()) - c) * K['ma'] * .55 * (bl(.045, cy, .017, .017) + .5 * bl(0, dst[1, 1], .010, .008))
    lum = c @ [.3, .6, .1]; d_ = lum - ndimage.gaussian_filter(lum, 22); by = dst[[105, 66, 107, 334, 296, 336, 70, 300], 1].mean(); br = (np.clip(-d_ * 9, 0, 1) * np.exp(-((Y - by) / .011) ** 2) * (X > .009) * (X < .062))[..., None]; mc, ma_ = K['may']; c = c * (1 - br * ma_) + hx(mc) * br * ma_ * (.6 + .8 * lum[..., None])
    # môi: đúng theo mốc
    from PIL import ImageDraw
    O = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146]; im = Image.new('L', (N, N)); ImageDraw.Draw(im).polygon([((dst[i, 0] + BOX[0]) / BOX[2] * N, (BOX[1] - dst[i, 1]) / BOX[2] * N) for i in O], fill=255); lip = ndimage.gaussian_filter(np.asarray(im) / 255., 6. if name.startswith('tre') else 2.2)[..., None]; mo, a = K['moi']; g = c.mean(-1, keepdims=True); c = c * (1 - lip * a) + lip * a * hx(mo) * (g / hx(mo).mean() * .55 + .45)
    r = np.random.default_rng(len(name) + 3)
    if K.get('tan'):      # tàn nhang mờ trên má và mũi
        t = np.zeros((N, N)); x = r.normal(0, .026, K['tan']); y = r.normal(cy + .012, .010, K['tan']); [t.__setitem__((int((BOX[1] - b) / BOX[2] * N), int((a_ + BOX[0]) / BOX[2] * N)), r.uniform(.3, 1)) for a_, b in zip(x, y)]; t = ndimage.gaussian_filter(t, 1.5) * 13; c = c * (1 - np.clip(t, 0, 1)[..., None] * np.array([.16, .30, .38]) * (1 - lip))
    if K.get('nho'):      # nhọ than quệt trên gò má, trán và cằm
        nz = ndimage.gaussian_filter(r.normal(0, 1, (N, N)), 9); nz = nz / nz.std(); fx = xx * BOX[2] - BOX[0]
        t = sum(q * np.exp(-(((fx - a) * np.cos(e) + (Y - b) * np.sin(e)) / rx) ** 2 - ((-(fx - a) * np.sin(e) + (Y - b) * np.cos(e)) / ry) ** 2) for a, b, e, rx, ry, q in ((.046, cy - .004, .5, .017, .0055, 1.), (-.026, .140, -.25, .016, .0060, .9), (-.020, .012, .3, .010, .0045, .8), (.004, dst[1, 1] + .010, 1.2, .007, .0035, .5))); c = c + (hx('3a2d26') - c) * (np.clip(t * (1 + .45 * nz), 0, 1) * K['nho'] * (1 - lip[..., 0]))[..., None]
    fx = xx * BOX[2] - BOX[0]
    if K.get('ke'):
        for i in (468, 473): e = ((fx - dst[i, 0]) / .0165) ** 2 + ((Y - dst[i, 1] - .0002) / .0072) ** 2; c = c * (1 - K['ke'] * np.exp(-((np.sqrt(e) - 1.0) / .16) ** 2)[..., None])
    for _ in range(K.get('dom', 0)):      # đốm nâu ở thái dương, gò má
        a, b, s = r.choice([-1, 1]) * r.uniform(.034, .062), r.uniform(.060, .150), r.uniform(.0009, .0024); c = c * (1 - r.uniform(.12, .30) * np.exp(-(((fx - a) / s) ** 2 + ((Y - b) / s / .8) ** 2) ** 1.5)[..., None] * np.array([.7, 1, 1.15]))
    for a, b, s, q in K.get('nev', ()): c = c * (1 - q * np.exp(-(((fx - a) ** 2 + (Y - b) ** 2) / s ** 2) ** 1.6)[..., None] * np.array([.80, .92, .95]))
    for a, b, a1, b1, cong, rong in K.get('seo', ()):
        L_ = np.hypot(a1 - a, b1 - b); ux, uy = (a1 - a) / L_, (b1 - b) / L_; t = ((fx - a) * ux + (Y - b) * uy) / L_; s = -(fx - a) * uy + (Y - b) * ux - cong * 4 * t * (1 - t); w = rong * (.45 + .55 * np.sin(np.pi * np.clip(t, 0, 1))); on_ = sm(-.02, .08, t) * sm(1.02, .92, t)
        rim = (np.exp(-(s / (w * 2.3)) ** 2) * on_)[..., None]; loi = (np.exp(-(s / w) ** 2) * on_)[..., None]; c = c * (1 - .52 * rim * np.array([.25, 1, 1])); c = c + (hx('e6bca8') * (hx(K['tone']).mean() / .60) - c) * loi * .75
    if name == 'chu_trang_suc':      # viền mắt kẻ đen của người thợ kim hoàn; nốt ruồi trên môi
        for i in (468, 473): e = ((xx * BOX[2] - BOX[0] - dst[i, 0]) / .0165) ** 2 + ((Y - dst[i, 1] - .0002) / .0072) ** 2; c = c * (1 - .55 * np.exp(-((np.sqrt(e) - 1.0) / .16) ** 2)[..., None])
        c = c * (1 - .7 * np.exp(-(((xx * BOX[2] - BOX[0] - .0215) ** 2 + (Y - dst[0, 1] - .0075) ** 2) / .0011 ** 2))[..., None])
    if name == 'linh_gac':      # sẹo cũ ngang gò má phải; da sạm nắng
        t = (xx * BOX[2] - BOX[0] + .046) * .9 + (Y - .078) * .43; s = -(xx * BOX[2] - BOX[0] + .046) * .43 + (Y - .078) * .9 + 6 * t ** 2; sc = np.exp(-(s / .0009) ** 2) * (np.abs(t) < .015) * (1 - (t / .015) ** 4); rim = np.exp(-(s / .0024) ** 2) * (np.abs(t) < .016); c = c * (1 - .20 * rim[..., None] * np.array([.3, 1, 1])) + sc[..., None] * np.array([.12, .08, .07])
    c = np.concatenate([c, al[..., None]], -1); os.makedirs(os.path.join(HERE, 'ra'), exist_ok=True); im = Image.fromarray(np.uint8(np.clip(c, 0, 1) * 255)); im.save(os.path.join(HERE, 'ra', name + '_da.png')); return im


def make(name): d = moc(name); da(name, d); print(name, 'cằm %.4f mũi %s mắt %s' % (d[152, 1], d[1, 1:].round(4), d[473].round(4)))


if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(4) as p: p.map(make, sys.argv[1:] or list(MAT))
