"""Looks through the sculpted numbers (nan/ra) for skin that tears: edges that grow long when the bones move. python3 soat.py [names]"""
import sys, json, struct, glob, os
import numpy as np
from concurrent.futures import ProcessPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)) + '/ra/'


def read(n):
    b = open(D + n + '.bin', 'rb').read(); k = struct.unpack('<I', b[:4])[0]; h = json.loads(b[4:4 + k]); o = 4 + k
    return h, lambda r, t=np.float32: np.frombuffer(b[o + int(r[0]):o + int(r[0]) + int(r[1])], t)


def poses(h, g, c, t):
    """Matrices of all bones at some moments of a move: times x bones x 4 x 4, against the rest."""
    B = h['bones']; T = len(t); P = np.array([q[2] for q in B], float)[None].repeat(T, 0); Q = np.zeros((T, len(B), 4)); Q[..., 3] = 1
    for tr in c['tracks']:
        ts = g(tr[2]); v = g(tr[3]).reshape(len(ts), -1); i = np.stack([np.interp(t, ts, v[:, j]) for j in range(v.shape[1])], 1)
        if tr[1] == 1: P[:, tr[0]] = i
        else: Q[:, tr[0]] = i / np.linalg.norm(i, axis=1, keepdims=True)
    x, y, z, w = np.moveaxis(Q, -1, 0); R = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(T, len(B), 3, 3)
    L = np.zeros((T, len(B), 4, 4)); L[..., :3, :3] = R; L[..., :3, 3] = P; L[..., 3, 3] = 1; rest = np.zeros((len(B), 3))
    for i, q in enumerate(B):
        p = int(q[1])
        if p >= 0: L[:, i] = L[:, p] @ L[:, i]; rest[i] = rest[p]
        rest[i] += q[2]
    L[..., :3, 3] -= np.einsum('tbij,bj->tbi', L[..., :3, :3], rest); return L


def look(n):
    h, g = read(n); m = h['mesh']; v = g(m['v']).reshape(-1, 3); b = g(m['b'], np.int32).reshape(len(v), -1); w = g(m['w']).reshape(len(v), -1); f = g(m['ix'], np.int32).reshape(-1, 3); st = np.round(g(m['uv2']).reshape(-1, 2)[:, 0]).astype(int) % 32; out = []
    e = np.unique(np.sort(np.concatenate([f[:, :2], f[:, 1:], f[:, [2, 0]]]), 1), axis=0); l0 = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); names = [q[0] for q in h['bones']]
    if abs(w.sum(1) - 1).max() > .01: out.append((9, 'weights do not sum to one', '', ''))
    for nm, c in h['clips'].items():
        t = np.linspace(0, c['secs'], 7); M = poses(h, g, c, t)
        for k in range(len(t)):
            p = np.einsum('vb,vbij,vj->vi', w, M[k][b][:, :, :3, :3], v, optimize=True) + np.einsum('vb,vbi->vi', w, M[k][b][:, :, :3, 3]); l = np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1); d = l - l0; i = np.argsort(-d)[:3]
            if d[i[0]] > .15: q = e[i[0], 0]; out.append((round(float(d[i[0]]), 3), nm, f'{t[k] / c["secs"]:.2f}', f'stuff {st[q]} at {v[q].round(2).tolist()} bones {[names[j] for j in b[q][w[q] > .1]]} / {[names[j] for j in b[e[i[0], 1]][w[e[i[0], 1]] > .1]]} edges {int((d > .15).sum())}'))
    return n, sorted(out, key=lambda q: -q[0])[:4]


if __name__ == '__main__':
    L = sys.argv[1:] or sorted(os.path.basename(q)[:-4] for q in glob.glob(D + '*.bin') if not q[-7:-4].startswith('-') and not os.path.basename(q).startswith(('vk-', 'tb-', 'vp-', 'hq-', 'hinh'))); bad = 0
    with ProcessPoolExecutor(4) as ex:
        for n, o in ex.map(look, L):
            print(('torn ' if o else 'ok   ') + n); bad += bool(o)
            for q in o: print('     ', *q)
    print('RESULT', 'OK' if not bad else f'{bad} TORN'); sys.exit(bool(bad))
