"""The second life's pictures: blue light becomes embers, and the bark burns in its cracks. python anh_p2.py <texture dir> <out dir>"""
import sys, os, numpy as np; from PIL import Image
D, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); rd = lambda n: np.asarray(Image.open('%s/%s.png' % (D, n)).convert('RGB')).astype('f4') / 255; wr = lambda n, a: Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).save('%s/%s.png' % (O, n))
for n in ('mu_nam', 'phien_nam', 'than_nam', 'mat', 'loi_sang'):
    for k in ('mau', 'sang'): a = rd(n + '_' + k)[..., ::-1]; wr('%s_%s_p2' % (n, k), a * [1.05, .55, .5])
for n in ('vo_go', 'go_mat'): a = rd(n + '_mau').mean(-1); q = np.quantile(a, [.02, .17]); c = np.clip((q[1] - a) / (q[1] - q[0]), 0, 1) ** 1.5; wr(n + '_sang_p2', c[..., None] * [1., .30, .05]); wr(n + '_mau_p2', rd(n + '_mau') * [.62, .52, .50])
