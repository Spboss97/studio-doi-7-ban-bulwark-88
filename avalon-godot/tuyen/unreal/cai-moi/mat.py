"""Cai anew, step 1b: his own face on the pattern: nose higher and broader, lips wider, chin drawn finer, brow standing out, red eyes.   python mat.py WORK_DIR   (than_goc.npz and goc_3.png keep the pattern as it came)"""
import os, sys, shutil, numpy as np
from PIL import Image
D = sys.argv[1]; new = lambda a, b: (os.path.exists(D + '/' + b) and os.path.getmtime(D + '/' + b) >= os.path.getmtime(D + '/' + a)) or None
if 'mat' not in np.load(D + '/than.npz').files: shutil.copy(D + '/than.npz', D + '/than_goc.npz'); shutil.copy(D + '/anh_3.png', D + '/goc_3.png'); shutil.copy(D + '/anh_7.jpg', D + '/goc_7.jpg')
Q = dict(np.load(D + '/than_goc.npz')); M = [str(m) for m in Q['mats']]; smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
ir = Q['V%d' % M.index('5_Iris')]; m = ir[:, 0].mean(); L, R = ir[ir[:, 0] > m].mean(0), ir[ir[:, 0] < m].mean(0); O = (L + R) / 2; ax = unit(L - R); up = unit(np.array([.03, .0, 1.]) - ax * (ax @ [.03, 0, 1.])); fw = np.cross(up, ax) * -1; fw = fw if fw[1] < 0 else -fw; B = np.stack([ax, fw, up])      # his left, forward, up, from between the eyes
def face(p):
    q = (p - O) @ B.T; u, f, z = q.T.copy(); a = np.abs(u); d = np.zeros_like(q); front = smooth(-.055, -.020, f)
    d[:, 1] += .0045 * smooth(.006, .028, z) * np.exp(-((z - .042) / .027) ** 2) * np.exp(-(a / .044) ** 4) * front                              # the brow
    bridge = smooth(-.046, -.036, z) * smooth(.016, -.012, z); d[:, 1] += .0042 * bridge * np.exp(-(a / (.0085 + .006 * smooth(-.01, -.034, z))) ** 2) * front; d[:, 2] += .0008 * np.exp(-((z + .031) / .008) ** 2 - (a / .012) ** 2) * front      # the nose: higher,
    d[:, 0] += u * .15 * smooth(-.050, -.041, z) * smooth(-.004, -.024, z) * smooth(.034, .018, a) * front                                                          # and broader
    d[:, 0] += u * .115 * smooth(-.082, -.068, z) * smooth(-.044, -.054, z) * smooth(.056, .026, a) * front                                                          # the lips
    low = smooth(-.036, -.104, z) * smooth(-.105, -.020, f); d[:, 0] -= u * .25 * low; t = np.exp(-((z + .092) / .014) ** 2 - (a / .016) ** 2) * front; d[:, 1] += .0025 * t; d[:, 2] -= .0035 * np.exp(-(a / .016) ** 2) * smooth(-.070, -.094, z) * front      # the chin
    return p + d @ B
def normals(V, I): n = np.zeros_like(V); t = V[I]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); [np.add.at(n, I[:, k], c) for k in range(3)]; return unit(n)
pick = [i for i, m in enumerate(M) if m[0] in '1456' or m in ('2_SkinHead', '2_SkinNeck')]; o = np.cumsum([0] + [len(Q['V%d' % i]) for i in pick]); V = np.concatenate([Q['V%d' % i] for i in pick]); I = np.concatenate([Q['I%d' % i] + k for i, k in zip(pick, o)]); _, w = np.unique(np.round(V, 5), axis=0, return_inverse=True); w = w.ravel(); first = np.zeros(w.max() + 1, int); first[w] = np.arange(len(w)); U = V.copy(); eye = np.concatenate([np.full(len(Q['V%d' % i]), M[i][0] == '5' and M[i] != '5_Lacrimal') for i in pick]); U[~eye] = face(V[~eye]); dn = normals(U[first], w[I])[w] - normals(V[first], w[I])[w]
for i, a, b in zip(pick, o, o[1:]): Q['V%d' % i] = U[a:b]; Q['N%d' % i] = unit(Q['N%d' % i] + dn[a:b]).astype('f4')
np.savez_compressed(D + '/than.npz', mat=1, **Q); print('moved at most %.1f mm' % (np.linalg.norm(U - V, axis=1).max() * 1000))
# red eyes: the threads of the iris stay, their colour changes; the ring outside stays dark
im = np.asarray(Image.open(D + '/goc_3.png').convert('RGB')).astype(float) / 255; h = im.shape[0]; y = np.arange(h)[:, None] / h; x = np.arange(h)[None] / h; g = im.max(2); dist = np.minimum(np.hypot(x - .25, y - .25), np.hypot(x - .75, y - .25)) / .245; k = np.clip((g - .03) / .62, 0, 1) ** .72; red = np.stack([k * .74, k ** 2.2 * .075, k ** 2.2 * .055], -1) * (1 - .55 * smooth(.80, 1.0, dist))[..., None]; on = ((dist < 1.06) & (y < .5))[..., None]; Image.fromarray((np.where(on, red, im) * 255).round().astype('u1')).save(D + '/anh_3.png')
