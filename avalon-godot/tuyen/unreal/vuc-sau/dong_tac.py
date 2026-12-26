"""Solves all moves and packs them.   python dong_tac.py <out.npz> [names]   (Idle first: its tentacles and rags start the others)"""
import sys, time, numpy as np, chieu, vat_ly as v; from multiprocessing import Pool; from scipy.ndimage import gaussian_filter1d as gf; from scipy.spatial.transform import Rotation as Ro
def one(a):
    n, idle = a; g = v.Rig(); S = (v.Soft(g, 'ten'), v.Soft(g, 'rag')); R, X, miss, c, P = chieu.run(g, S, n, idle); q = Ro.from_matrix(v.local(g, R).reshape(-1, 3, 3)).as_quat().reshape(len(R), g.B, 4)
    for f in range(1, len(q)): d = (q[f] * q[f - 1]).sum(1) < 0; q[f][d] *= -1
    t = [i for i, k in enumerate(g.names) if k[:4] == 'Tent' and (k[5] in '345' or k[4] == 'D' and k[5] != '0')]; loop = n in chieu.LOOP; e = np.minimum(np.minimum(np.arange(len(q)), 9 if n == 'Die' else np.arange(len(q))[::-1]), 4)[:, None, None] / 4 if not loop else 1.      # a thin tip cracks like a whip, but not within one picture
    z = gf(q[:, t], 1.6, axis=0, mode='nearest') if not loop else np.concatenate([(y := gf(q[:-1, t], 1.6, axis=0, mode='wrap')), y[:1]]); z = q[:, t] * (1 - e) + z * e; q[:, t] = z / np.linalg.norm(z, axis=2, keepdims=True)
    return n, np.round(q * 32767).astype('i2'), X[:, 1].astype('f4'), [p[0] for p in P], {k: float(m.max()) for k, m in miss.items()}
if __name__ == '__main__':
    t = time.time(); names = sys.argv[2:] or list(chieu.CLIPS); o = {}; r = one(('Idle', None)); idle = r[3]; names = [n for n in names if n != 'Idle']; J = [r]
    with Pool(4) as p: J += p.imap_unordered(one, [(n, idle) for n in sorted(names, key=lambda n: -chieu.CLIPS[n])])
    for n, q, b, _, m in J: o['q_' + n] = q; o['b_' + n] = b; bad = {k: round(x, 3) for k, x in m.items() if x > .004}; print(n, len(q), 'out of reach (m):' if bad else '', bad or '', flush=True)
    np.savez_compressed(sys.argv[1], **o); print('%.0fs' % (time.time() - t))
