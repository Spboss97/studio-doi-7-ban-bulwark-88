"""Tô lại tấm vẽ của model Peasant Girl (Mixamo) thành màu của dì Carys: tóc mày nâu đỏ, váy xanh biển, tay áo ngà, khăn đầu vàng đất, mắt xanh lục xám.
python3 carys_mau_vai.py THƯ_MỤC_GỐC   (file4 màu, file6 bóng, file8 gồ ghề, pg.npz, isl.npz)   ra nhan-vat/carys_vai.png, carys_go.png"""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.


def make(D):
    z = np.load(D + '/pg.npz'); isl = np.load(D + '/isl.npz')['isl']; uv = z['uv'][z['l']]; N = 1024; c = np.asarray(Image.open(D + '/file4').convert('RGB')).astype(float) / 255

    def mask(ids, grow=5):
        m = Image.new('L', (N, N)); d = ImageDraw.Draw(m)
        for i in ids:
            for q in uv[isl == i]: d.polygon([(x * N, (1 - y) * N) for x, y in q], fill=255)
        m = np.asarray(m) > 0; return ndimage.binary_dilation(m, iterations=grow) if grow else m
    yy, xx = np.mgrid[0:N, 0:N]; L = c @ [.3, .59, .11]; hi, lo = c.max(-1), c.min(-1); sat = (hi - lo) / np.maximum(hi, 1e-3); R, G, B = c[..., 0], c[..., 1], c[..., 2]; out = c.copy(); soft = lambda m, s=1.2: np.clip(ndimage.gaussian_filter(m.astype(float), s), 0, 1)[..., None]

    def paint(m, col, mean=None, gam=1., keep=0.):      # giữ sáng tối và nếp vẽ, đổi màu
        nonlocal out
        if m.sum() < 9: return
        l = L / (mean or np.median(L[m > .5])); new = np.clip(hexc(col) * (l ** gam)[..., None], 0, 1); w = soft(m); out = out * (1 - w) + (new * (1 - keep) + c * keep) * w
    vay = mask([6]); xanh = vay & (G > R + .02); xanh = ndimage.binary_opening(ndimage.binary_closing(xanh, iterations=3), iterations=2); S_ = ndimage.gaussian_filter(c, (3.0, 3.0, 0)); vien = vay & ~xanh & (S_[..., 2] < S_[..., 1] * .82) & (S_[..., 1] > S_[..., 0] * .62) & (yy > 855); vien = ndimage.binary_opening(ndimage.binary_closing(vien, iterations=4), iterations=3); nen = vay & ~xanh & ~vien
    paint(nen, '284e62', gam=1.05); paint(xanh, '284e62', gam=1.05); paint(vien, 'c9b27c', gam=.9)
    paint(mask([5, 49]) & ndimage.binary_closing((R > G * 1.05) & (B > G * .90), iterations=4) & (L > .10), 'cfc4ab', gam=.8)      # tay áo
    dau = mask([20, 17, 21]); do = dau & (R > G * 1.75) & (sat > .50) & ((yy < 122) | ((yy < 135) & (xx < 400)) | ((yy < 150) & (xx > 560))); paint(ndimage.binary_closing(do, iterations=4) & dau & ((yy < 100) | (xx > 560) | (xx < 390)), 'b8863a', gam=.9)
    may = mask([20], 0) & (yy > 112) & (yy < 146) & (xx > 432) & (xx < 556) & (G > R * .93); may = ndimage.binary_dilation(may, iterations=3); paint(may, '74391f', mean=.38); toc = mask([20], 3) & (((xx > 560 + .55 * (yy - 112)) & (yy > 100) & (R < G * 1.6)) | ((xx < 346) & (yy > 110))) & (yy < 178); paint(toc, '6b2f1a', gam=.9)
    # da: sáng hơn một chút và đều màu giữa mặt, cổ, tay, chân (mỗi mảng gốc một độ tối khác nhau); chi tiết nhỏ giữ nguyên
    mat_ = mask([20]) & (yy > 104) & (xx > 340) & (xx < 640) & (R > G * 1.18) & (R > B * 1.35); mat_ = ndimage.binary_closing(mat_, iterations=3) & (toc[..., None][..., 0] == 0) & ~ndimage.binary_dilation(may, iterations=2) & ~(do & (yy < 128)); ngan = lambda m: ndimage.binary_opening(m & (L > .36) & (R > G * 1.2), iterations=2); da = mat_ | mask([27, 2, 50, 0, 53, 14, 39]) | ngan(mask([18])) | (ngan(mask([19])) & (xx > 848) & (xx < 955) & (yy > 685) & (yy < 778))
    g_ = da & (L > .05); nen_ = ndimage.gaussian_filter(np.where(g_, L, 0), 20) / np.maximum(ndimage.gaussian_filter(g_.astype(float), 20), 1e-3); l = np.clip(L / np.maximum(nen_, .05) ** .84 / .62 ** .16, 0, 1.25); moi_da = np.clip(hexc('e3aa88') * (l ** .85)[..., None], 0, 1); hue = np.clip(c / np.maximum(L, .03)[..., None] * (moi_da @ [.3, .59, .11])[..., None], 0, 1); w = soft(da, 1.0); out = out * (1 - w) + (moi_da * .72 + hue * .28) * w
    ho = np.exp(-(((xx - 447) / 20.) ** 2 + ((yy - 186) / 13.) ** 2)) + np.exp(-(((xx - 529) / 20.) ** 2 + ((yy - 186) / 13.) ** 2)); out = out * (1 - .22 * ho[..., None]) + out * hexc('ff8f86') * 1.12 * (.22 * ho[..., None])      # má hây hồng
    moi = np.clip(1.25 - np.hypot((xx - 487.5) / 21., (yy - 202.5) / 8.0), 0, .35) / .35 * ndimage.gaussian_filter((B > G * .80).astype(float), 1.0); lm = L / np.median(L[moi > .6]); out = out * (1 - .85 * moi[..., None]) + np.clip(hexc('d95e70') * (lm ** 1.15)[..., None], 0, 1) * (.85 * moi[..., None])      # môi hồng
    for i in (32, 36):      # tròng mắt
        ys, xs = np.nonzero(mask([i], 0)); cy, cx = ys.mean(), xs.mean(); d = L[int(cy) - 22:int(cy) + 23, int(cx) - 22:int(cx) + 23]; py, px = np.nonzero(d < np.percentile(d, 6)); cy, cx = int(cy) - 22 + np.median(py), int(cx) - 22 + np.median(px); r = np.hypot(xx - cx, yy - cy); m = (r < 15.5) & (L > .16); paint(m, '6f9a80', gam=1.0); print('mắt', i, cx, cy)
    paint(mask([19]), '5a3a2a', gam=.95, keep=.45)
    im = Image.fromarray(np.uint8(np.clip(out, 0, 1) * 255)).resize((2 * N, 2 * N), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2)); im.save(HERE + '/../nhan-vat/carys_vai.png')
    b = Image.open(D + '/file8').convert('RGB'); s = Image.open(D + '/file6').convert('L'); b.putalpha(s); b.save(HERE + '/../nhan-vat/carys_go.png'); return im


if __name__ == '__main__': make(sys.argv[1])
