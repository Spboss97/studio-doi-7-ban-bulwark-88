"""After the moves are solved (folder of d_<move>.npz): put them, as each bone's turn and place against its parent, in one small file for ghep.py.   dong_bo.py <solved dir> <rig json> <out dir>"""
import sys, json, numpy as np, vat_ly as v, chieu as q; from scipy.spatial.transform import Rotation as Ro
src, rig, out = sys.argv[1:]; g = v.Rig(rig); par = g.par.copy(); D = {}; worst = 0; hull = {}; rng = np.random.default_rng(2); dirs = v.U(rng.normal(size=(160, 3)))
for n, N in q.CLIPS.items():
    d = np.load(f'{src}/d_{n}.npz'); R, X, S = [d[k].astype(float) for k in 'RXS']; Rl, Tl = R.copy(), X.copy()
    if n in q.LOOP: R[-1], X[-1], S[-1] = R[0], X[0], S[0]
    for i in range(g.B):
        a = par[i]
        if a >= 0: assert abs(S[:, a] - 1).max() < 1e-4, g.names[a]; Rl[:, i] = v.T(R[:, a]) @ R[:, i]; Tl[:, i] = v.ap(v.T(R[:, a]), X[:, i] - X[:, a])
    Q = Ro.from_matrix(Rl.reshape(-1, 3, 3)).as_quat().reshape(N + 1, g.B, 4); f = np.cumsum((Q[1:] * Q[:-1]).sum(-1) < 0, 0) % 2; Q[1:] *= 1 - 2 * f[..., None]; D['q_' + n] = np.round(Q * 32767).astype('i2'); D['t_' + n] = np.round(Tl * 5000).astype('i2') if abs(Tl).max() < 6.5 else 1 / 0; D['s_' + n] = S[:, :].astype('f2')
    X2 = np.zeros_like(X); R2 = np.zeros_like(R); q2 = D['q_' + n].astype(float)      # read back as a game would and compare
    for i in range(g.B):
        r = Ro.from_quat(q2[:, i]).as_matrix(); t = D['t_' + n][:, i] / 5000; a = par[i]; R2[:, i] = R2[:, a] @ r if a >= 0 else r; X2[:, i] = X2[:, a] + v.ap(R2[:, a], t) if a >= 0 else t
    worst = max(worst, abs(X2 - X).max()); P = np.concatenate([X[::3].reshape(-1, 3)] + [X[::3, g.id[k]] + e for k in ('Nose', 'Head') for e in ([0, 1.9, 0], [0, 0, .7], [0, -.4, 0])]); hull[n] = np.round(P[np.unique((P @ dirs.T).argmax(0))] * 1000).astype(int).ravel().tolist()
np.savez_compressed(out + '/dong-tac.npz', **D); json.dump(hull, open(out + '/khung-hinh.json', 'w'), separators=(',', ':')); print('largest error after packing, m', worst)
