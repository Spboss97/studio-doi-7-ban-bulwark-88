"""Cho tóc dài sau lưng phủ lên trên tà áo xòe thay vì chui vào trong rồi lòi ra dưới gấu (dáng gốc), cho nhân vật đã đóng gói.
python3 day_toc.py THƯ_MỤC_GAME TÊN ...      ghi thẳng vào nhan-vat/TÊN.res của thư mục đó, rồi chạy nan/xa.gd"""
import os, subprocess, sys, tempfile
import numpy as np
from scipy import ndimage
import soat_dinh_het as sd
O, HO = .02, .05      # ô lưới, khoảng hở (m)


def phu(path):
    h, V, n, u, B, W, ix, _ = sd.doc(path); nm = h['bones']; toc = np.round(u[:, 0]).astype(int) % 32 == sd.HAIR; used = np.zeros(len(V), bool); used[ix] = 1; g = lambda p: (W * np.array([q.startswith(p) for q in nm])[B]).sum(1)
    ao = ~toc & used & (g(sd.DAU) < .3) & (g(sd.TAY + sd.CANH + sd.CAM) < .2) & (V[:, 2] < 0); x = np.flatnonzero(toc & used & (V[:, 2] < 0) & (g(('beard',)) < .2)); ox = lambda a: np.clip(((a + 1) / O).astype(int), 0, 99); oy = lambda a: np.clip((a / O).astype(int), 0, 129)
    L = np.full((100, 130), 9.); np.minimum.at(L, (ox(V[ao][:, 0]), oy(V[ao][:, 1])), V[ao][:, 2]); L = ndimage.minimum_filter(L, 3)      # mặt ngoài cùng của áo sau lưng
    day = L.copy()
    for j in range(day.shape[1] - 2, -1, -1): day[:, j] = np.minimum(day[:, j], np.where(day[:, j + 1] < 8, day[:, j + 1] + O * .9, 9))      # dưới gấu tóc buông gần thẳng, không gập vào
    day = np.where(day > 8, 0, day); day = ndimage.gaussian_filter(np.minimum(ndimage.minimum_filter(day, (5, 7)), 0), 1.5); X = V.copy(); z = ndimage.map_coordinates(day, [(V[x][:, 0] + 1) / O - .5, V[x][:, 1] / O - .5], order=1); than = V[x][:, 1] < 1.5
    # giữ độ dày của mái tóc: lọn trong cùng nằm sát áo, lọn ngoài nằm trên
    trong = np.full((100, 130), -9.); np.maximum.at(trong, (ox(V[x][:, 0]), oy(V[x][:, 1])), V[x][:, 2]); trong = ndimage.maximum_filter(trong, 5); t = trong[ox(V[x][:, 0]), oy(V[x][:, 1])]
    d = np.minimum(z - HO - t, 0) * np.clip((1.45 - V[x][:, 1]) / .25, 0, 1); D = np.zeros((100, 130)); C = D.copy(); np.add.at(D, (ox(V[x][:, 0]), oy(V[x][:, 1])), d); np.add.at(C, (ox(V[x][:, 0]), oy(V[x][:, 1])), 1); D = ndimage.gaussian_filter(D, 1.6) / np.maximum(ndimage.gaussian_filter(C, 1.6), 1e-6); d = ndimage.map_coordinates(D, [(V[x][:, 0] + 1) / O - .5, V[x][:, 1] / O - .5], order=1); X[x, 2] += d
    return X, len(x), float(-d.min()), [(round(k * .1, 1), round(float(L[45:55, int(k * 5)].min()), 2), round(float(X[x][np.abs(X[x][:, 1] - k * .1) < .02][:, 2].mean()), 2) if (np.abs(X[x][:, 1] - k * .1) < .02).any() else None) for k in range(2, 17)]


if __name__ == '__main__':
    goc = os.path.abspath(sys.argv[1]); d = tempfile.mkdtemp(prefix='toc-'); ten = sys.argv[2:]; run = lambda *w: subprocess.run(['godot', '--headless', '--path', goc, '-s', *w], capture_output=True, text=True, timeout=300).stdout
    run('nan/do_dinh.gd', '--', d, '1', *ten)
    for t in ten: V, N, xa, bang = phu(f'{d}/{t}.bin'); V.astype('<f4').tofile(f'{d}/{t}.v'); print(f'{t}: {N} điểm tóc, dời xa nhất {xa * 100:.1f} cm', bang if os.environ.get('KE') else '', flush=True)
    print('\n'.join(l for l in run('nan/day_toc.gd', '--', d, *ten).splitlines() if l.startswith(('toc ', 'SCRIPT'))))
