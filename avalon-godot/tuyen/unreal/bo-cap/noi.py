"""Do the moves begin and end in the resting pose of Idle?  noi.py <moves .npz>   prints cm for those over 1"""
import sys, numpy as np, xuong as x; from xuong import R
Z = np.load(sys.argv[1]); L = {}
def fk(q, b):
    Rw, P = np.zeros((x.N, 3, 3)), np.zeros((x.N, 3)); Rw[0] = np.eye(3); M = R.from_quat(q / 32767).as_matrix()
    for i in range(1, x.N): k = x.PAR[i]; Rw[i] = Rw[k] @ M[i]; P[i] = b if i == 1 else P[k] + Rw[k] @ x.OFF[i]
    return P
rest = fk(Z['q_Idle'][0], Z['b_Idle'][0])
for n in [k[2:] for k in Z.files if k[0] == 'q']:
    a, z = [fk(Z['q_' + n][i], Z['b_' + n][i]) for i in (0, -1)]; loop = n in ('Idle', 'Walk', 'Run')
    for w, u, v in (('start', a, rest), ('end', z, a if loop else rest)):
        d = np.linalg.norm(u - v, axis=1) * 50
        if d.max() > 1 and not (loop and w == 'start'): print(n, w, round(d.max(), 1), x.NAMES[d.argmax()])
