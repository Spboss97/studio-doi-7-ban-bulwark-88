"""Lays the skins flat. python trai.py <parts dir> <out dir> <set>   sets are the pictures: one stuff each, the big stuffs in two"""
import sys, numpy as np, xatlas, than, time
def which(p):
    n = p.name
    if p.mat == 'vo_da': return 'vo_da_chi' if p.bone[:3] in ('arm', 'han', 'cla', 'leg', 'pal') else 'vo_da_than'
    if p.mat == 'vang': return 'vang_chi' if p.bone[:3] in ('arm', 'han', 'leg') else 'vang_than'
    return p.mat
SIZE = dict(vo_da_than=4096, vo_da_chi=4096, vang_than=4096, vang_chi=4096, khop=2048, men_lam=1024, mat=512, ngoc_doc=2048, rang=1024)
if __name__ == '__main__':
    D, O, S = sys.argv[1:4]; t = time.time(); a = xatlas.Atlas(); L = [p for p in than.PARTS if which(p) == S]
    for p in L: q = np.load('%s/%s.npz' % (D, p.name)); a.add_mesh(q['v'], q['f'].astype(np.uint32))
    c = xatlas.ChartOptions(); c.max_iterations = 1; c.max_cost = 3.; c.normal_seam_weight = 1.; k = xatlas.PackOptions(); k.resolution = SIZE[S]; k.padding = max(2, SIZE[S] // 700); k.bruteForce = False; k.create_image = False; a.generate(c, k); o = {}
    for i, p in enumerate(L): m, f, uv = a[i]; o.update({p.name + '.m': m.astype(np.int32), p.name + '.f': f.astype(np.int32), p.name + '.uv': np.asarray(uv, np.float32)})
    np.savez(O + '/' + S, **o); print(S, len(L), 'parts', sum(len(o[p.name + '.f']) for p in L), 'faces', a.chart_count, 'charts, filled', round(float(a.utilization), 3), a.width, a.height, '%.0fs' % (time.time() - t))
