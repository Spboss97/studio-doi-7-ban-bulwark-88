"""Mặt đất: chỗ thấp nhất của da thịt trong một thế, và nâng thân lên cho khỏi chìm (Quản lý 2)."""
import os
from bones import *


class Dat:
    """Dat(sk, M): soi mọi phần đã gắn xương. step: cứ chừng ấy điểm lấy một; skip: phần nào nghiêng hẳn về những xương này thì bỏ qua."""
    def __init__(s, sk, M, step=5, skip=()):
        s.sk = sk; n = len(sk.names); V, W = [], []
        for q in M.parts:
            w = np.pad(q.w, ((0, 0), (0, n - q.w.shape[1])))[::step]; keep = ~np.isin(w.argmax(1), [i for i, b in enumerate(sk.names) if b.startswith(tuple(skip))]) if skip else np.ones(len(w), bool); V.append(q.v[::step][keep]); W.append(w[keep])
        s.V, s.W = np.concatenate(V), np.concatenate(W); s.on = np.flatnonzero(s.W.max(0) > 0)

    def y(s, p):
        """Độ cao của từng điểm."""
        out = np.zeros(len(s.V))
        for i in s.on: R, o = p.glob(s.sk.names[i]); u = s.W[:, i] > 0; out[u] += s.W[u, i] * ((s.V[u] - s.sk.pos[i]) @ R[1] + o[1])
        return out

    def lift(s, p, floor=-.02, bone='root', w=1.):
        """Nâng cả thân lên cho điểm thấp nhất chỉ còn ở floor."""
        d = floor - s.y(p).min()
        if d > 0: p.move(bone, 0, d * w, 0)
        return p

    def tell(s, name, t, p):
        if os.environ.get('THAP'):
            y = s.y(p); b = s.W.argmax(1); r = sorted((round(float(y[b == i].min()), 3), s.sk.names[i]) for i in np.unique(b)); print('THAP %s %.2f' % (name, t), *('%s %.2f' % (n, v) for v, n in r[:9] if v < -.015))
