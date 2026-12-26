"""Do parts run into each other or into the ground, do planted feet slide, do moves begin and end in Idle?   kiem.py <parts> <moves .npz> [names]   depths in cm
Skinned points of one group are carried back into the resting place of each bone of the other group and asked from the formulas there, where that bone rules."""
import sys, numpy as np, xuong as x, than, chieu; from multiprocessing import get_context; from scipy.spatial.transform import Rotation as R
from scipy.spatial import cKDTree
D, M = sys.argv[1:3]; S_ = x.S_; rest = x.ax(x.POS) * S_; bind = x.ax(x.OFF) * S_; un = lambda p: np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1) / S_      # metres, y up -> pictures' units
rng = np.random.default_rng(1); PT, WB, WK, PN = [], [], [], []; FORM = {}
for n, p in enumerate(than.PARTS):
    if p.name in ('Mat', 'Mo') or p.name.startswith(('Hat', 'Ha')): continue
    z = np.load('%s/%s.npz' % (D, p.name)); v = z['v'].astype(float); w = x.weights(p, v, z['f'])
    for side in ('_L', '_R') if p.mirror else ('_L',):
        m = np.array([1, 1, 1]) if side == '_L' else np.array([-1, 1, 1]); W = w if side == '_L' else w[:, np.argsort(x.FLIP)]; i = rng.choice(len(v), min(len(v), 1500), replace=False); b, k = x.four(W[i]); PT.append(v[i] * m); WB.append(b); WK.append(k / 255); PN += [p.name] * len(i); top = W.argmax(1)
        for t in np.unique(top): FORM.setdefault(t, []).append((p, m, cKDTree(v[top == t][::3] * m)))
PT, WB, WK, PN = np.concatenate(PT), np.concatenate(WB), np.concatenate(WK), np.array(PN); TOP = WB[:, 0]; PM = x.ax(PT) * S_; LOC = PM[:, None] - rest[WB]
B = lambda *a: [x.IX[k] for k in a]; hand = lambda s: B('Hand' + s, *[f + j + s for f in ('Index', 'Middle', 'Little', 'Thumb') for j in '123']); arm = lambda s: B('Forearm' + s, 'ForearmTwist' + s) + hand(s); ten = [i for i, k in enumerate(x.NAMES) if k.startswith('Tent')]; wing = lambda s: [i for i, k in enumerate(x.NAMES) if k.startswith('Rib') and k.endswith(s)]
PAIRS = []
for s, o in (('_L', '_R'), ('_R', '_L')): PAIRS += [(arm(s), B('Chest', 'Spine', 'Pelvis', 'Neck', 'Head', 'Jaw'), 'arm%s/body' % s), (hand(s), B('Thigh' + s, 'Knee' + s, 'Calf' + s, 'Thigh' + o), 'hand%s/leg' % s), (arm(s), B('TassetF0' + s, 'TassetS0' + s, 'TassetB0' + s), 'arm%s/plates' % s), (B('Calf' + s, 'Knee' + s, 'Foot' + s), B('Calf' + o, 'Knee' + o, 'Foot' + o, 'Thigh' + o), 'leg%s/leg' % s), (wing(s), B('Pauldron' + s, 'UpperArm' + s, 'Head', 'Forearm' + s), 'wing%s/arm' % s)]
PAIRS += [(hand('_L'), arm('_R'), 'hand/hand'), (ten, B('Chest', 'Spine', 'Pelvis', 'Pauldron_L', 'Pauldron_R', 'Forearm_L', 'Forearm_R', 'Hand_L', 'Hand_R'), 'tentacle/body')]
def world(q, b):
    Rw = np.zeros((x.N, 3, 3)); P = np.zeros((x.N, 3)); Rw[0] = np.eye(3); L = R.from_quat(q).as_matrix()
    for i in range(1, x.N): k = x.PAR[i]; Rw[i] = Rw[k] @ L[i]; P[i] = b if i == 1 else P[k] + Rw[k] @ bind[i]
    return Rw, P
def skin(Rw, P): return ((np.einsum('nkij,nkj->nki', Rw[WB], LOC) + P[WB]) * WK[..., None]).sum(1)
def deep(V, Rw, P, A, C):
    i = np.flatnonzero(np.isin(TOP, A)); w = V[i]; d, at = 9., ''
    for b in C:
        c = un((w - P[b]) @ Rw[b] + rest[b])
        for p, m, tree in FORM.get(b, []):
            l = c * m; k = np.flatnonzero(((l > p.lo) & (l < p.hi)).all(1))
            if not len(k): continue
            k = k[tree.query(c[k], distance_upper_bound=.35)[0] < .35]
            if len(k): e = p.f(l[k], False)if p.f.__code__.co_argcount > 1 else p.f(l[k]); j = e.argmin(); (d, at) = min((d, at), (float(e[j]), PN[i[k[j]]] + '>' + p.name))
    return -d * S_ * 100, at
def one(n):
    Z = np.load(M); q, b = Z['q_' + n] / 32767, Z['b_' + n]; F = len(q); o = {}; low = (9, 0, ''); Q0, b0 = Z['q_Idle'][0] / 32767, Z['b_Idle'][0]; e = []; P0 = world(Q0, b0)[1]; A = world(q[0], b[0])[1]; E = world(q[-1], b[-1])[1]
    for w, u, v in (('start', A, P0), ('end', E, A if n in chieu.LOOP else P0)):
        g = np.linalg.norm(u - v, axis=1) * 100
        if g.max() > 1 and not (w == 'start' and n in chieu.LOOP): e.append('%s %.0fcm %s' % (w, g.max(), x.NAMES[g.argmax()]))
    slip = 0; last = {}
    for f in range(F):
        Rw, P = world(q[f], b[f]); 
        for s in '_L', '_R':
            i = x.IX['Foot' + s]; still = P[i] - [0, 0, 0]
            if s in last and P[i][1] < P0[i][1] + .004 and last[s][1] < P0[i][1] + .004: slip = max(slip, np.linalg.norm((P[i] - last[s])[[0, 2]]))
            last[s] = P[i]
        if f % 3: continue
        V = skin(Rw, P); j = V[:, 1].argmin(); low = min(low, (V[j, 1] * 100, f, PN[j] + ' ' + x.NAMES[TOP[j]]))
        for A_, C, k in PAIRS: d = deep(V, Rw, P, A_, C); o[k] = max(o.get(k, (-900, 0, '')), (d[0], f, d[1]))
    return n, low, o, slip * 100, e
if __name__ == '__main__':
    q0 = np.tile([0, 0, 0, 1.], (x.N, 1)); Rw, P = world(q0, rest[1]); V = skin(Rw, P); print('rest', {k: '%.0f %s' % d for A, C, k in PAIRS if (d := deep(V, Rw, P, A, C))[0] > 1})
    names = sys.argv[3:] or list(chieu.CLIPS)
    with get_context('spawn').Pool(4) as p:
        for n, low, o, sl, e in p.imap_unordered(one, names): print(n.ljust(17), 'floor %.0f@%d %s' % low, '| slip/frame %.1f' % sl, '|', {k: '%.0f@%d %s' % v for k, v in o.items() if v[0] > 3}, e or '', flush=True)
