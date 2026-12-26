"""After the keys: arms are lifted out of the ground and the tail out of the back, picture by picture, smoothly.  Works on the points of the skins (folder in env THO)."""
import os, numpy as np, xuong as x; from scipy.ndimage import maximum_filter1d, gaussian_filter1d
import sys; _a = sys.argv; sys.argv = ['', os.environ['THO'], '']; import kiem as k; sys.argv = _a
ARMS = {s: ['Arm3' + s, 'Arm4' + s, 'Hand' + s, 'Claw' + s] for s in x.SIDE}; BACK = ['Body', 'Belly1', 'Belly2', 'Belly3']; NEAR = np.concatenate([k.pts['Body'], k.pts['Belly2']])
def fix(turns, b, al, tl, loop, name, rot):
    F = len(b); mode = 'wrap' if loop else 'nearest'; sm = lambda n: gaussian_filter1d(maximum_filter1d(n, 7, mode=mode), 2., mode=mode)
    e = np.arange(F); q = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1)); w0 = np.ones(F) if loop else q(e / 6) * (1 if name == 'Die' else q((F - 1 - e) / 6))
    for it in range(4):
        need = {s: np.zeros(F) for s in x.SIDE}; back = np.zeros(F)
        for i in range(F):
            Rw, P = x.fk(turns(i), x.POS[1] + b[i, :3], rot(b[i])); hidden = name == 'S09_Burrow' and 13 < i < 102
            for s in x.SIDE: need[s][i] = 0 if hidden else max(0, .02 - min((P[x.IX[a]] + (k.pts[a] - x.POS[x.IX[a]]) @ Rw[x.IX[a]].T)[:, 2].min() for a in ARMS[s]))
            if not (name == 'S09_Burrow' and 40 < i < 84): back[i] = max(0, k.deep(Rw, P, k.T, BACK) - .05)
        if max(back.max(), max(v.max() for v in need.values())) < .01: break
        for s in x.SIDE: al[s][:, 0] -= w0 * sm(need[s]) / 3.3
        for j, w in ((5, .30), (6, .35), (7, .35)): tl[:, j] -= w0 * sm(back) * w / 2.2
