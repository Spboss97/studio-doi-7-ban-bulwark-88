"""Chỉnh tấm da lấy từ hình mẫu cho hợp ánh sáng trong game: tàn nhang và nếp nhăn rõ hơn, má hồng hơn, hốc mắt đỡ tối (ánh sáng game tự làm tối thêm).   python3 da.py GỐC.png ĐÍCH.png [nét] [đậm màu]      Nesta: 1.5 1.12"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage


def grade(src, dst, fine=1.75, sat=1.38, gain=.86):
    a = np.asarray(Image.open(src)).astype(float); c, al = a[..., :3] / 255, a[..., 3:] / 255; n = len(a); f = lambda q: ndimage.gaussian_filter(q * al[..., 0], 7) / np.maximum(ndimage.gaussian_filter(al[..., 0], 7), 1e-3); b = np.stack([f(c[..., i]) for i in range(3)], -1)
    yy, xx = np.mgrid[0:n, 0:n] / n * .26; y, x = .22 - yy, np.abs(xx - .13); g = lambda px, py, rx, ry: np.exp(-((x - px) / rx) ** 2 - ((y - py) / ry) ** 2)[..., None]
    k = fine - (fine - 1.) * np.clip(g(.033, .108, .026, .016) + g(0, .038, .034, .014), 0, 1); d = b + (c - b) * k; l = d.mean(-1, keepdims=True); sat = sat - (sat - .80) * np.clip(g(.018, .116, .013, .017) + .8 * g(.034, .119, .024, .008), 0, 1); d = (l + (d - l) * sat) * gain * (1 + .30 * g(.017, .117, .010, .013) + .14 * g(.034, .119, .022, .007)); w = g(.030, .098, .012, .006); t = (d * w).sum((0, 1)) / w.sum() * .93; d = d + (t - d) * .68 * np.clip(1.2 * g(.032, .1255, .022, .0060) + .8 * g(.017, .118, .008, .010), 0, 1)      # mí trên sáng lên, để khi nhắm mắt không thành hốc tối
    d = d * (1 - g(.042, .070, .020, .016) * np.array([-.02, .10, .10])); a[..., :3] = np.clip(d, 0, 1) * 255; Image.fromarray(a.astype('uint8')).save(dst)


if __name__ == '__main__': grade(*sys.argv[1:3], *map(float, sys.argv[3:]))
