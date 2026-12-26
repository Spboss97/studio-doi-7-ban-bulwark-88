"""Do parts run into each other or into the ground?  kiem.py <parts> <moves .npz> [names]   (HV like than.py)   depth in pictures' units (.1 = 5 cm)
Points of one part are asked from the formulas of the other, in the place where that one was made."""
import sys, numpy as np, xuong as x, than; from scipy.spatial.transform import Rotation as R
D, M = sys.argv[1:3]; rng = np.random.default_rng(1); pts = {}; forms = {}
for p in than.PARTS:
    v = np.load('%s/%s.npz' % (D, p.name))['v'].astype(float); v = v[rng.choice(len(v), min(len(v), 160), replace=False)]
    for s in ('_L', '_R') if p.mirror else ('_L',): m = np.array([1, 1, 1]) if s == '_L' else np.array([-1, 1, 1]); b = x.of_part(p, s); pts.setdefault(b, []).append(v * m); forms.setdefault(b, []).append((p, m))
pts = {k: np.concatenate(v) for k, v in pts.items()}; T = ['Tail3', 'Tail4', 'Tail5', 'Telson', 'Sting']; H = lambda s: ['Hand' + s, 'Claw' + s]; Lg = lambda i, s: ['Leg%d_%s%s' % (i, k, s) for k in ('Coxa', 'Tibia', 'Ankle', 'Toe')]
PAIRS = [(T, ['Body', 'Belly1', 'Belly2', 'Belly3'], 'tail/body'), (T, H('_L') + H('_R') + ['Arm3_L', 'Arm3_R'], 'tail/claws'), (H('_L'), H('_R'), 'claw/claw'), (Lg(1, '_L')[1:] , Lg(1, '_R')[1:], 'leg1/leg1')]
for s in x.SIDE: PAIRS += [(H(s), ['Body', 'Fang' + s, 'Arm1' + s, 'Arm2' + s], 'claw%s/body' % s), (H(s) + ['Arm3' + s, 'Arm4' + s], Lg(1, s) + Lg(2, s), 'claw%s/legs' % s)] + [(Lg(i, s)[1:], Lg(i + 1, s), 'leg%d%d%s' % (i, i + 1, s)) for i in (1, 2, 3)]
def world(q, b):
    Rw = np.zeros((x.N, 3, 3)); P = np.zeros((x.N, 3)); Rw[0] = np.eye(3); L = R.from_quat(q).as_matrix()
    for i in range(1, x.N): k = x.PAR[i]; Rw[i] = Rw[k] @ L[i]; P[i] = b if i == 1 else P[k] + Rw[k] @ x.OFF[i]
    return Rw, P
def deep(Rw, P, A, B):
    w = np.concatenate([P[x.IX[a]] + (pts[a] - x.POS[x.IX[a]]) @ Rw[x.IX[a]].T for a in A]); d = 9.
    for b in B:
        i = x.IX[b]; l = (w - P[i]) @ Rw[i] + x.POS[i]
        for p, m in forms[b]:
            c = l * m; k = ((c > p.lo) & (c < p.hi)).all(1)
            if k.any(): d = min(d, p.f(c[k]).min())
    return -d
def one(n):
    Z = np.load(M); q, b = Z['q_' + n] / 32767, Z['b_' + n]; F = len(q); o = {}; low = (9, 0)
    for f in range(0, F, 2):
        Rw, P = world(q[f], b[f]); z = min((P[x.IX[a]] + (v - x.POS[x.IX[a]]) @ Rw[x.IX[a]].T)[:, 2].min() for a, v in pts.items()); low = min(low, (z, f)) if not (n == 'S09_Burrow' and 12 < f < 104) else low
        for A, B, k in PAIRS: d = deep(Rw, P, A, B); o[k] = max(o.get(k, (-9, 0)), (d, f))
    return n, low, o
if __name__ == '__main__':
    Rw, P = world(np.tile([0, 0, 0, 1.], (x.N, 1)), x.POS[1]); print('rest', {k: round(deep(Rw, P, A, B), 2) for A, B, k in PAIRS if deep(Rw, P, A, B) > .0}); names = [k[2:] for k in np.load(M).files if k[:2] == 'q_' and (len(sys.argv) < 4 or any(a in k for a in sys.argv[3:]))]
    for n, low, o in map(one, names): print(n.ljust(15), 'floor %.2f@%d' % low, {k: '%.2f@%d' % v for k, v in o.items() if v[0] > .06}, flush=True)
