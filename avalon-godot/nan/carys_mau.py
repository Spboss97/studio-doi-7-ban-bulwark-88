"""Khuôn mặt Carys: con gái ruột bà Nesta, 30 tuổi. Pha đường nét của bà Nesta với một gương mặt trẻ hơn, rồi nâng gò má, gọn hàm, dài cằm. Da rám nắng, tàn nhang mờ.
Ghi ra mau/carys.npz và nhan-vat/carys_da.png.   python3 carys_mau.py"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.interpolate import RBFInterpolator
HERE = os.path.dirname(os.path.abspath(__file__)); L = lambda n: np.load(os.path.join(HERE, 'mau', n + '.npz')); DA = lambda n: os.path.join(HERE, '..', 'nhan-vat', n + '_da.png'); BOX = (.13, .22, .26); W = .52      # phần của bà Nesta


def shape(v):
    """Nét riêng: chỗ nào, rộng bao nhiêu, đi đâu (mét, hệ đầu; bên trái và phải như nhau)."""
    v = v.copy(); s = np.sign(v[:, :1]); a = np.abs(v[:, 0])
    for (x, y, z), r, d in (((.056, .083, .056), .016, (.0026, .0012, .0024)), ((.046, .050, .064), .015, (-.0026, 0, -.0016)), ((.050, .028, .035), .014, (.0014, -.0008, .0010)), ((0, .000, .080), .016, (0, -.0034, .0012)), ((0, .066, .112), .010, (0, .0006, .0010)), ((0, .092, .098), .012, (0, 0, .0016)), ((.036, .134, .088), .014, (0, .0018, .0006)), ((.036, .1135, .080), .006, (0, -.0010, 0)), ((.047, .108, .070), .007, (.0008, .0012, 0)), ((.027, .041, .080), .008, (.0004, .0012, 0)), ((0, .045, .100), .012, (0, .0002, .0012)), ((0, .028, .092), .010, (0, -.0010, .0012))):
        w = np.exp(-(((a - x) ** 2 + (v[:, 1] - y) ** 2 + (v[:, 2] - z) ** 2) / r ** 2))[:, None]; v += w * np.array([1., 1, 1]) * np.c_[s * d[0], np.full(len(v), d[1]), np.full(len(v), d[2])]
    return v


def warp(name, dst, N=1024):
    """Kéo tấm da của một người cho mốc trùng với mặt mới."""
    img = np.asarray(Image.open(DA(name))).astype(float) / 255; src = L(name)['dst'][:468, :2]; to = dst[:468, :2]; g = np.random.default_rng(1).permutation(468); keep = []
    for i in g:
        if all(np.hypot(*(to[i] - to[j])) > .0025 for j in keep): keep.append(i)
    c = np.array([[-.12, -.03], [.12, -.03], [-.12, .21], [.12, .21], [0, .21], [0, -.035], [-.12, .09], [.12, .09]]); f = RBFInterpolator(np.r_[to[keep], c], np.r_[src[keep] - to[keep], c * 0], kernel='thin_plate_spline', smoothing=1e-8); n = 128; yy, xx = np.mgrid[0:n, 0:n] / (n - 1); P = np.c_[xx.ravel() * BOX[2] - BOX[0], BOX[1] - yy.ravel() * BOX[2]]; D = f(P).reshape(n, n, 2); D = np.stack([ndimage.zoom(D[..., i], N / n, order=1) for i in (0, 1)], -1); yy, xx = np.mgrid[0:N, 0:N] / N; X = xx * BOX[2] - BOX[0] + D[..., 0]; Y = BOX[1] - yy * BOX[2] + D[..., 1]
    return np.stack([ndimage.map_coordinates(img[..., i], [(BOX[1] - Y) / BOX[2] * N, (X + BOX[0]) / BOX[2] * N], order=1, mode='nearest') for i in range(4)], -1)


def make():
    m, n = L('mari'), L('nesta'); base = (1 - W) * m['dst'] + W * n['dst']; dst = shape(base); y = np.linspace(max(m['prof'][0, 0], n['prof'][0, 0]), min(m['prof'][-1, 0], n['prof'][-1, 0]), 160); z = (1 - W) * np.interp(y, *m['prof'].T) + W * np.interp(y, *n['prof'].T); q = shape(np.c_[y * 0, y, z]); np.savez(os.path.join(HERE, 'mau', 'carys.npz'), src=m['src'], dst=dst, ok=m['ok'], prof=q[:, 1:])
    a, b = warp('mari', dst), warp('nesta', dst); al = np.minimum(a[..., 3], b[..., 3]); lo = lambda c, s: ndimage.gaussian_filter(c, (s, s, 0)); A_, B_ = a[..., :3], b[..., :3]
    c = lo(A_, 14) * .80 + lo(B_, 14) * .20 + (A_ - lo(A_, 14)) * .96 + (B_ - lo(B_, 14)) * .13      # nếp mờ quanh mắt và khoé miệng của người 30 tuổi
    N = len(c); yy, xx = np.mgrid[0:N, 0:N] / N; X, Y = np.abs(xx * BOX[2] - BOX[0]), BOX[1] - yy * BOX[2]; bl = lambda x, y_, rx, ry: np.exp(-((X - x) / rx) ** 2 - ((Y - y_) / ry) ** 2)[..., None]
    g = c.mean(-1, keepdims=True); c = c + (g * np.array([1.10, .98, .90]) - c) * .45 * bl(.052, .068, .024, .026)      # bớt đỏ má
    lum = c @ [.3, .6, .1]; lum = lum - ndimage.gaussian_filter(lum, 22); by = dst[[105, 66, 107, 334, 296, 336, 70, 300], 1].mean(); br = (np.clip(-lum * 9, 0, 1) * np.exp(-((Y - by) / .011) ** 2) * (X > .010) * (X < .060))[..., None]; c = c * (1 - .42 * br)      # mày đậm hơn
    ly = dst[[0, 17], 1]; lip = np.clip(((c[..., 0] - c[..., 1]) - .20) * 6, 0, 1) * np.exp(-((Y - ly.mean()) / .013) ** 4) * np.exp(-(X / .027) ** 6); c = c * (1 - lip[..., None] * np.array([.10, .22, .20]))
    c = c * np.array([.965, .90, .835]); Image.fromarray(np.uint8(np.clip(np.concatenate([c, al[..., None]], -1), 0, 1) * 255)).save(DA('carys')); print('carys', dst[[152, 10, 454, 291]].round(4).tolist())


if __name__ == '__main__': make()
