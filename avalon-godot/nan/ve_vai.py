"""Bộ vẽ vải: mỗi người một tấm vẽ riêng 2048 x 2048 (màu TÊN_ve.png, sợi dệt nổi và độ bóng TÊN_go.png).
Bốn ô: mặt, thân áo, tay áo, váy (hoặc quần). Mọi hoa văn vẽ bằng công thức theo mét thật nên đường kim, sợi vải đúng cỡ."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); N = 2048; TAU = 2 * np.pi
O_ = dict(mat=(0, 0, 1024, 1024), than=(1024, 0, 1024, 640), tay=(1024, 640, 1024, 384), vay=(0, 1024, 2048, 1024))      # x, y, rộng, cao
VONG = 1.06      # ô vòng quanh người vẽ lố một chút qua đường may sau lưng
hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


class O:
    """Một ô vải: X quanh người (0 ở giữa sau lưng, giữa trước là w/2), Y từ trên xuống, tính bằng mét."""
    def __init__(s, ten, rong, cao, seed=1):
        s.x0, s.y0, s.W, s.H = O_[ten]; s.ten, s.w, s.h = ten, rong, cao; yy, xx = np.mgrid[0:s.H, 0:s.W]; s.X = (xx + .5) / s.W * VONG * rong; s.Y = (yy + .5) / s.H * cao; s.px = s.H / cao; s.c = np.ones((s.H, s.W, 3)) * .5; s.z = np.zeros((s.H, s.W)); s.b = np.full((s.H, s.W), .12); s.g = np.random.default_rng(seed); s.F = (s.X - rong / 2)

    def nhieu(s, co, lop=3):      # nhiễu mềm 0..1, co: cỡ vệt (mét)
        o = 0; a = 0
        for i in range(lop):
            q = max(co / 2 ** i, 2.5 / s.px); m = s.g.random((max(int(s.h / q), 1) + 4, max(int(s.w / q), 2))); m = np.c_[m, m, m[:, :4]]; o = o + ndimage.map_coordinates(m, [s.Y / q + 1, s.X / (s.w / (m.shape[1] // 2)) if 0 else s.X / s.w * ((m.shape[1] - 4) // 2)], order=1, mode='nearest') / 2 ** i; a += 1 / 2 ** i
        return o / a

    def det(s, mau, soi=.0011, cu=.10, bong=.12, cheo=False, cao=.35):
        """Nền vải dệt, sợi dày mỏng không đều, chỗ phai chỗ đậm."""
        soi = max(soi, 2.6 / s.px); a, b = s.X / soi, s.Y / soi; w = np.sin((a + b) * np.pi) * .6 + np.sin(a * TAU) * .2 if cheo else np.sin(a * np.pi) * np.sin(b * np.pi); th = s.nhieu(.004, 1); s.c = hx(mau) * (1 + .10 * w + cu * 2 * (s.nhieu(.16) - .5) + .16 * (th - .5))[..., None]; s.z = s.z + cao * (w * .5 + th); s.b[:] = bong; return s

    def to(s, m, mau, noi=0., bong=None, a=1.):
        """Tô màu trong hình m (0..1), nổi lên noi."""
        m = np.clip(m, 0, 1) * a; col = hx(mau) if isinstance(mau, str) else mau; s.c = s.c * (1 - m[..., None]) + m[..., None] * col * (.86 + .28 * s.nhieu(.006, 2))[..., None]; s.z = s.z + noi * m
        if bong is not None: s.b = s.b * (1 - m) + bong * m
        return s

    def net(s, d, r): return sm(r + .7 / s.px, r - .7 / s.px, np.abs(d))      # nét quanh đường d = 0, nửa bề rộng r

    def theu(s, m, mau, goc=0., noi=2.2, bong=.45):
        """Thêu: chỉ nằm sát nhau, hướng goc."""
        p = max(.0011, 2.6 / s.px); t = np.sin((s.X * np.cos(goc) + s.Y * np.sin(goc)) / p * TAU); m = np.clip(m, 0, 1); s.c = s.c * (1 - .35 * np.clip(ndimage.gaussian_filter(m, 3) - m, 0, 1))[..., None]; s.c = s.c * (1 - m[..., None]) + m[..., None] * hx(mau) * (.92 + .20 * t)[..., None]; s.z = s.z + m * (noi + .5 * t); s.b = s.b * (1 - m) + bong * m; return s

    def dai(s, y, r): return s.net(s.Y - y, r)

    def may(s, d, mau='d8cbb0', buoc=.007):
        """Đường kim tay chạy theo đường d = 0."""
        t = (s.X + s.Y) / buoc % 1; m = s.net(d, .0011) * (t < .58); s.z -= 1.4 * s.net(d, .0022); return s.to(m, mau, 1.6)

    def day_hoa(s, y, r, mau, mau2=None, buoc=None):
        """Dải dây leo: thân lượn sóng, lá hai bên, hoa ở mỗi khúc."""
        n = max(round(s.w / (buoc or r * 5)), 2); L = s.w / n; u = s.X / L; v = s.Y - y; th = np.sin(u * TAU) * r * .42; m = s.net(v - th, r * .07)
        for k, sg in ((.25, 1), (.75, -1)):
            du = ((u - k + .5) % 1 - .5) * L; dv = v - sg * r * .42; m = np.maximum(m, sm(1, .85, np.sqrt((du / (r * .30)) ** 2 + (dv / (r * .30)) ** 2) + .22 * np.cos(5 * np.arctan2(dv, du))))
        for k in (0., .5):
            for g_ in (1, -1): du = ((u - k + .5) % 1 - .5) * L; dv = v; a = du * .7 + g_ * dv * .7 - r * .32; b = -g_ * du * .7 + dv * .7; b = -du * .7 * g_ + dv * .7; m = np.maximum(m, sm(1, .8, (a / (r * .34)) ** 2 + (b / (r * .13)) ** 2))
        s.theu(m, mau, .7)
        if mau2:
            for k, sg in ((.25, 1), (.75, -1)): du = ((u - k + .5) % 1 - .5) * L; s.theu(sm(1, .7, np.hypot(du, v - sg * r * .42) / (r * .13)), mau2)
        return s

    def qua_tram(s, y, r, mau, buoc=None, rong=.55):
        """Dải quả trám lồng nhau."""
        n = max(round(s.w / (buoc or r * 1.6)), 2); L = s.w / n; q = np.abs((s.X / L) % 1 - .5) * 2 + np.abs(s.Y - y) / r; s.theu(np.maximum(sm(.10, .05, np.abs(q - .92)), sm(rong, rong - .08, q)) * (np.abs(s.Y - y) < r), mau); return s

    def rac(s, mau, buoc, r, noi=1.2, hinh='hoa', bong=.35, vung=None):
        """Hoa nhỏ rải đều so le trên nền."""
        n = max(round(s.w / buoc), 2); L = s.w / n; row = np.floor(s.Y / L); u = ((s.X / L + .5 * (row % 2)) % 1 - .5) * L; v = (s.Y / L - row - .5) * L; q = np.hypot(u, v); a = np.arctan2(v, u); m = sm(1., .8, q / (r * (.62 + .38 * np.cos(4 * a)))) if hinh == 'hoa' else sm(1., .85, (np.abs(u) + np.abs(v)) / r) if hinh == 'tram' else sm(1, .8, q / r); m = m * (1 if vung is None else vung); s.theu(m, mau, .8, noi, bong); return s

    def gam(s, mau, buoc=.13, a=.55, vung=None):
        """Gấm: hoa lựu lớn trong khung lá, cùng tông với nền, chỉ khác độ bóng."""
        n = max(round(s.w / buoc), 2); L = s.w / n; H = L * 1.35; row = np.floor(s.Y / H * 2); u = ((s.X / L + .5 * (row % 2)) % 1 - .5); v = (s.Y / H * 2 - row - .5); kh = np.abs(np.abs(u) * 2 + np.abs(v) * 1.1 - .86) ; m = sm(.07, .03, kh); q = np.hypot(u * 1.5, v * .9); an = np.arctan2(v, u); m = np.maximum(m, sm(.05, .02, np.abs(q - .27 - .05 * np.cos(6 * an)))); m = np.maximum(m, sm(.13, .10, q + .03 * np.cos(8 * an))); m = np.maximum(m, sm(.02, 0, np.abs(u) - .015) * (v > .1) * (v < .42)); m = m * a * (1 if vung is None else vung); s.c = s.c * (1 - m[..., None]) + hx(mau) * m[..., None]; s.z += 1.0 * m; s.b += .30 * m; return s

    def chan(s, o, r=.045, noi=9., cheo=True):
        """Chần bông: ô trám phồng, đường chỉ lõm."""
        n = max(round(s.w / r), 2); L = s.w / n; a, b = (s.X / L + s.Y / L), (s.X / L - s.Y / L); f = (np.abs(np.sin(a * np.pi / 1) * np.sin(b * np.pi / 1))) if cheo else np.abs(np.sin(s.X / L * np.pi)); s.z += noi * f ** .5 * o; d = np.minimum(np.abs((a + .5) % 1 - .5), np.abs((b + .5) % 1 - .5)) * L * .7 if cheo else np.abs((s.X / L + .5) % 1 - .5) * L; s.c *= (1 - .34 * np.exp(-(d / .0024) ** 2) * o)[..., None]; s.to(s.net(d, .0008) * ((s.Y / .005) % 1 < .6) * o, 'cfc4ae', 0, a=.55); return s

    def ban(s, y0, mau='4a3c2c', a=.5, nguoc=False):
        """Bẩn dần về phía gấu."""
        t = sm(y0, s.h, s.Y + (s.nhieu(.05) - .5) * .16); s.c = s.c * (1 - a * t[..., None]) + hx(mau) * a * t[..., None]; s.b *= 1 - .5 * t; return s

    def sac(s, y0, y1, m0, m1):      # đổi sắc từ trên xuống
        t = sm(y0, y1, s.Y)[..., None]; s.c = s.c * (hx(m0) * (1 - t) + hx(m1) * t) * 2; return s

    def va(s, x, y, w, h, mau, goc=0.):
        """Miếng vá khâu tay."""
        u = (s.X - x) * np.cos(goc) + (s.Y - y) * np.sin(goc); v = -(s.X - x) * np.sin(goc) + (s.Y - y) * np.cos(goc); q = np.maximum(np.abs(u) - w / 2, np.abs(v) - h / 2) + .002 * (s.nhieu(.012, 1) - .5); m = sm(.5 / s.px, -.5 / s.px, q); t = hx(mau) * (1 + .14 * np.sin(s.X * 1900) * np.sin(s.Y * 1900))[..., None]; s.c = s.c * (1 - .4 * np.exp(-(np.maximum(q, 0) / .003) ** 2) * (1 - m))[..., None]; s.to(m, t, 3.); k = (np.abs(q + .004) < .0036) * (((u + v) / .0085) % 1 < .22) * (q < 0); s.to(k * 1., 'e6dcc4', 2.); return s


def ghep(name, o, mat):
    """Ghép các ô thành tấm vẽ và tấm nổi; mat: tấm da có kênh trong suốt."""
    C = np.ones((N, N, 4)) * .5; C[..., 3] = 1; B = np.zeros((N, N, 4)); B[..., :2] = .5; B[..., 2] = 1; B[..., 3] = .12; x, y, w, h = O_['mat']; C[y:y + h, x:x + w] = np.asarray(mat.resize((w, h))) / 255.
    for q in o:
        gy, gx = np.gradient(ndimage.gaussian_filter(q.z, .55)); k = .22; n = np.stack([-gx * k, gy * k, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); s = np.s_[q.y0:q.y0 + q.H, q.x0:q.x0 + q.W]; e = np.clip(q.c, 0, 1) ** .70; e = e.mean(-1, keepdims=True) + (e - e.mean(-1, keepdims=True)) * .90; C[s + (np.s_[:3],)] = np.clip(e, 0, .93); B[s + (np.s_[:3],)] = n * .5 + .5; B[s + (3,)] = np.clip(q.b, 0, 1)
    d = os.path.join(HERE, '..', 'nhan-vat'); Image.fromarray(np.uint8(C * 255 + .5)).save(os.path.join(d, name + '_ve.png')); Image.fromarray(np.uint8(np.clip(B, 0, 1) * 255 + .5)).save(os.path.join(d, name + '_go.png'))


# ---- từng người
def chu_thanh():
    """Áo gấm xanh cổ vịt, nẹp trước đỏ mận viền chỉ vàng, gấu thêu dây hoa."""
    out = []; V = 'c9a050'; NEN, NHAT, MAN = '1f4650', '3d7480', '5c1f30'
    for t, w, h in (('than', 1.0, .62), ('tay', .36, .56), ('vay', 2.6, 1.05)):
        q = O(t, w, h, 11); q.det(NEN, .0011, .08, .30, True); q.gam(NHAT, .15 if t == 'vay' else .11, .55)
        if t == 'than':
            m = sm(.062, .060, np.abs(q.F)); q.to(m, MAN, 1., .30); q.gam('8a3a4c', .07, .6, m); [q.theu(q.net(np.abs(q.F) - .068, .0075), V), q.theu(q.net(np.abs(q.F) - .082, .0016), V)]; [q.theu(sm(1, .8, np.hypot(q.F, q.Y - y) / .0085), 'e2c37a', noi=5, bong=.8) for y in np.arange(.10, .58, .048)]; q.theu(q.dai(.030, .016), V); q.qua_tram(.030, .012, '7a2a3c')
        elif t == 'tay': m = sm(.470, .472, q.Y); q.to(m, MAN, 1., .30); q.day_hoa(.508, .026, V, 'e9d9b0'); q.theu(q.dai(.468, .004), V); q.theu(q.dai(.546, .006), V); q.theu(q.dai(.150, .0035), V); q.theu(q.dai(.162, .0016), V)
        else:
            wd = .070 + .16 * q.Y; m = sm(wd + .002, wd, np.abs(q.F)); q.to(m, MAN, 1., .30); q.gam('8a3a4c', .13, .6, m); [q.theu(q.net(np.abs(q.F) - wd - .012, .011), V), q.theu(q.net(np.abs(q.F) - wd - .031, .002), V)]; m2 = sm(.86, .862, q.Y); q.to(m2, '17343c', .5, .25); q.day_hoa(.940, .058, V, 'e9d9b0'); [q.theu(q.dai(y, r), V) for y, r in ((.865, .006), (.880, .002), (1.012, .009))]; q.ban(1.0, '3a3226', .35)
        out.append(q)
    return out


def chu_trang_suc():
    """Áo chẽn đỏ rượu đính hạt trên áo vàng nghệ, váy tím mận sọc dải hoa văn du mục."""
    out = []; q = O('than', 1.10, .58, 21); q.det('d59a2e', .0012, .10, .16); q.rac('a8441f', .034, .0052, 1.); y0 = .115 + .10 * np.exp(-(q.F / .085) ** 4); m = sm(y0, y0 + .002, q.Y); q.to(m, '6a1c2a', 1.6, .22); d = q.Y - y0; q.theu(q.net(d - .008, .005), 'd8b45c'); q.qua_tram(.33, .020, 'd8b45c'); q.rac('d8b45c', .046, .0050, 1.4, 'tram', .5, m * (q.Y < .30)); q.day_hoa(.44, .030, '2f8f8a', 'f0d490')
    for i in range(7): y = .235 + .034 * i; q.to(q.net(np.abs(q.F) - .020, .0036) * q.net(q.Y - y, .0036), '2a1810', 0); q.to(q.net(np.abs(np.abs(q.F) * .85 - ((q.Y - .235) % .034)) * .7, .0018) * (np.abs(q.F) < .021) * (q.Y > .235) * (q.Y < .44), 'e8d8b0', 2.)
    out.append(q); q = O('tay', .50, .50, 22); q.det('d59a2e', .0012, .10, .16); q.rac('a8441f', .034, .0052, 1.); q.to(q.dai(.40, .026), '6a1c2a', 1.); q.qua_tram(.40, .018, 'f0d490'); out.append(q)
    q = O('vay', 2.6, .92, 23); q.det('4a2342', .0013, .12, .16)
    for y, r, c, k in ((.16, .012, 'c98a2c', 't'), (.33, .034, '2f8f8a', 'h'), (.47, .010, 'c98a2c', 'n'), (.60, .040, 'c4552e', 't'), (.735, .010, '2f8f8a', 'n'), (.83, .040, 'd8a43c', 'h')):
        if k == 'n': q.theu(q.dai(y, r), c); continue
        q.to(q.dai(y, r * 1.25), '32172e', .5); (q.qua_tram if k == 't' else q.day_hoa)(y, r, c); [q.theu(q.dai(y + g * r * 1.25, .0022), 'e4c98a') for g in (1, -1)]
    q.rac('b8743a', .060, .0048, 1., vung=(q.Y < .28) * 1.); q.ban(.80, '4a3a28', .45); out.append(q); return out


def linh_gac():
    """Áo chần bông xanh thép, áo phủ trắng ngà có tháp canh, quần len nâu."""
    out = []; XA, TR = '35506b', 'cfc6b2'; q = O('than', 1.12, .64, 31); q.det(XA, .0013, .12, .08); w = .135; m = np.maximum(sm(w + .001, w, np.abs(q.F)), sm(q.w / 2 - w - .001, q.w / 2 - w, np.abs(q.F))); q.chan(1 - m, .050); q.to(m, TR, 3., .08); q.c *= (1 + .10 * np.sin(q.X * 2100) * np.sin(q.Y * 2100) * m)[..., None]; q.theu(q.net(np.abs(q.F) - w + .010, .006) * m, '8a2f2a'); q.theu(q.net(np.abs(q.F) - q.w / 2 + w - .010, .006) * m, '8a2f2a')
    x, y = q.F, q.Y - .30; a = np.abs(x); th = np.maximum(a - .038 - .010 * sm(0, .10, y), np.abs(y - .02) - .085); ch = np.maximum(a - .050, np.abs(y + .072) - .014); rn = np.minimum(np.maximum(np.abs(a - .036) - .013, np.abs(y + .094) - .012), np.maximum(a - .013, np.abs(y + .094) - .012)); d = np.minimum(np.minimum(th, ch), rn); cua = np.minimum(np.hypot(x, y - .066) - .018, np.maximum(a - .018, np.abs(y - .09) - .024)); d = np.maximum(d, -cua); d = np.maximum(d, -np.maximum(a - .005, np.abs(y - .0) - .016)); q.theu(sm(.7 / q.px, -.7 / q.px, d), '2f4a66', .9, 3.); q.theu(q.net(d - .004, .0013), 'c9a050')      # tháp canh
    q.ban(.45, '5a4a36', .25); out.append(q); q = O('tay', .40, .56, 32); q.det(XA, .0013, .12, .08); q.chan(np.ones_like(q.X), .050); q.to(sm(.52, .522, q.Y), '27384a', 1.); q.may(q.Y - .524); q.va(.12, .27, .07, .08, '4a4a52', .1); out.append(q)
    q = O('vay', 1.0, 1.02, 33); n = q.W // 2; q.det('5a4632', .0014, .16, .06, True); q.may(q.F, '2f2418'); q.va(.30, .66, .085, .10, '6f5a3c', -.12); q.ban(.72, '3a2d20', .5); L = q.X < 1.0 * VONG / 2; out.append(q); return out


def tre_trai():
    """Áo vải thô màu kem sọc xanh, cổ xẻ khâu chỉ, vá khuỷu; quần nâu vá gối."""
    out = []; q = O('than', .86, .66, 41); q.det('cbb994', .0013, .16, .06); [q.to(q.net((q.Y % .046) - .023, .0052), '3f6f8f', .6, a=.85)]; q.to(sm(.044, .043, np.abs(q.F)) * sm(.19, .188, q.Y), 'd9caa6', 1.2); q.to(q.net(q.F, .0022) * (q.Y < .165), '3a2c1e', -2.); q.may(np.abs(q.F) - .040, '7a3a28'); [q.to(q.net(np.abs(q.F) * .8 - ((q.Y - y) % .5) * 1., .0016) * (np.abs(q.F) < .016) * (np.abs(q.Y - y - .008) < .014), '7a3a28', 2.) for y in (.05, .085, .12)]; q.va(.30, .44, .085, .075, '7f8f6a', .14); q.may(q.Y - .622, '7a3a28'); q.may(q.Y - .632, '7a3a28'); q.ban(.48, '6a543a', .45); out.append(q)
    q = O('tay', .30, .42, 42); q.det('cbb994', .0013, .16, .06); q.to(q.net((q.Y % .046) - .023, .0052), '3f6f8f', .6, a=.85); q.va(.15, .215, .075, .085, '8a5a3a', .08); q.may(q.Y - .385, '7a3a28'); q.ban(.33, '6a543a', .30); out.append(q)
    q = O('vay', .62, .66, 43); q.det('6a5236', .0014, .18, .05, True); q.va(.31, .365, .095, .10, '4f6a72', -.08); q.va(.13, .20, .06, .05, '8a6a40', .3); q.may(q.F - .29, '2f2418'); q.may(q.Y - .615, 'c0a878'); q.ban(.42, '3f3222', .55); out.append(q); return out


def tre_gai():
    """Áo cánh kem, yếm váy xanh rêu thêu hoa đồng nội, gấu váy hoa cúc."""
    out = []; KEM, XA = 'e4d8bd', '5f7a4a'; q = O('than', .82, .56, 51); q.det(KEM, .0012, .10, .08); y0 = .125 + .16 * sm(.075, .078, np.abs(q.F)) * sm(q.w / 2 - .070, q.w / 2 - .073, np.abs(q.F)); m = np.maximum(sm(y0, y0 + .0015, q.Y), 0); dq = np.minimum(np.abs(np.abs(q.F) - .062), np.abs(q.w / 2 - .055 - np.abs(q.F))); m = np.maximum(m, sm(.0165, .0155, dq) * (q.Y < .16)); q.to(m, XA, 1.8, .08); q.c *= (1 + .12 * np.sin(q.X * 2200) * np.sin(q.Y * 2200) * m)[..., None]; q.may(q.Y - y0 - .008, 'd8c060')
    def cuc(q, x, y, r, c='f3ecd8'): u, v = q.X - x, q.Y - y; a = np.arctan2(v, u); d = np.hypot(u, v); q.theu(sm(1, .85, d / (r * (.70 + .30 * np.abs(np.cos(4 * a))))), c, .4); q.theu(sm(1, .8, d / (r * .30)), 'e0a62c', noi=3.5)
    g = np.random.default_rng(3); [cuc(q, q.w / 2 + x, y, r, c) for x, y, r, c in ((0, .185, .020, 'f3ecd8'), (-.036, .205, .014, 'd8705a'), (.036, .205, .014, 'd8705a'), (-.018, .232, .011, 'f3ecd8'), (.019, .230, .011, '86a8c8'))]; q.day_hoa(.42, .020, 'd8c060', 'd8705a'); out.append(q)
    q = O('tay', .34, .40, 52); q.det(KEM, .0012, .10, .08); q.day_hoa(.245, .013, '7a8f4f', 'd8705a'); q.may(q.Y - .275, 'a8543f'); out.append(q)
    q = O('vay', 1.9, .62, 53); q.det(XA, .0013, .16, .08); [q.to(q.dai(y, .0025), '86a062', .5) for y in (.40, .595)]; q.day_hoa(.500, .034, 'd8c060', None, .20); n = 19; [cuc(q, (i + .5) / n * q.w, .500 + .022 * (-1) ** i, .021, ('f3ecd8', 'd8705a', '86a8c8')[i % 3]) for i in range(n + 1)]; [cuc(q, g.uniform(0, q.w), g.uniform(.05, .37), .009, ('f3ecd8', 'd8c060')[i % 2]) for i in range(46)]; q.va(1.28, .27, .10, .085, '8a9a6a', .15); q.ban(.52, '4f4430', .40); out.append(q); return out


VE = dict(chu_thanh=chu_thanh, chu_trang_suc=chu_trang_suc, linh_gac=linh_gac, tre_trai=tre_trai, tre_gai=tre_gai)


def ve(name): o = VE[name](); ghep(name, o, Image.open(os.path.join(HERE, 'ra', name + '_da.png'))); return {q.ten: (q.w, q.h) for q in o}


if __name__ == '__main__':
    import sys
    from multiprocessing import Pool
    with Pool(3) as p: print(p.map(ve, sys.argv[1:] or list(VE)))
