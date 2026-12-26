"""New bones and weights for the owner's dragon Huyet Giap (folder Rong-Huyet-Giap). The shape is left as it is, point for point; its sculpting code is read from that folder, not kept here.
What was wrong: every length of a limb was shared half and half by the bone before and the bone after it, and the wing's fingers began a third of the way out, so a wing could neither fold nor open and dragged its skin along."""
import sys, os, re, numpy as np
SRC = os.environ.get('HG_SRC', 'src'); sys.path.insert(0, SRC); import form
from form import *
SOFT = dict(limb=.42, spine=.98, wing=.30)
class Rigged(form.Model):
    def __init__(s): super().__init__(); s.at = {}; s.web = []
    def tube(s, b, path, r, *a, **k):
        if isinstance(b, list) and len(b) > 1:
            P = np.array(path, float); c = CubicSpline(np.linspace(0, 1, len(P)), P, bc_type='natural')(np.linspace(0, 1, 1200)); t = [int(norm(c - s.pos[x]).argmin()) / 1199 for x in b]; s.at[tuple(b)] = np.maximum.accumulate(np.array(t) + np.arange(len(t)) * 1e-5)
        return super().tube(b, path, r, *a, **k)
    def bind(s, b, t):      # a stretch of flesh belongs to the bone that lies in it; only round the joint do two bones share
        if isinstance(b, tuple): return b
        if isinstance(b, str) or len(b) == 1 or tuple(b) not in s.at: return super().bind(b, t)
        t = np.asarray(t, float); j = s.at[tuple(b)]; n = len(b); own = [b[0]] + [b[k] if s.parents[b[k + 1]] == b[k] else b[k + 1] for k in range(n - 1)] + [b[-1]]; soft = SOFT['spine'] if 'Pelvis' in b else SOFT['wing'] if 'Wing' in b[-1] or 'Tip' in b[-1] else SOFT['limb']; gap = np.r_[.12, np.diff(j), .12]; S = [np.ones(t.shape)]
        for k in range(n): h = max(min(gap[k], gap[k + 1]) * .5 * soft, .012); S.append(smooth(np.clip((t - j[k] + h) / (2 * h), 0, 1)))
        S.append(np.zeros(t.shape)); W = np.zeros(t.shape + (len(s.names),), 'f4')
        for k in range(n + 1): W[..., s.id[own[k]]] += np.clip(S[k] - S[k + 1], 0, 1)
        return four(W)
def four(W): i = np.argsort(-W, -1, kind='stable')[..., :4]; w = np.take_along_axis(W, i, -1).astype('f'); w[w < 1e-4] = 0; return np.where(w > 0, i, 0).astype('u2'), w / w.sum(-1, keepdims=True)
JT = (.012, .30, .56, .80)      # where along a wing finger its four joints are: many-jointed fingers, as in the wing of 'Alastor' (Vasian-Digital3D, CC-BY 4.0), whose skeleton the owner chose as the pattern
ROW = (.36, .68, 1.); COL = (1 / 3, 2 / 3)      # the bones of the wing's own skin
def seg(k, v): return k[1 + sum(v >= x for x in JT[1:])]
def edge(o, chain, ray, l, u):
    """weights along one border of a field: a finger, or (4) the arm and the flank"""
    W = np.zeros((len(u), len(o.names)))
    if l < 4:
        k = chain(l); J = JT
        for i, t in enumerate(u):
            a = [1.] + [float(smooth(np.clip((t - x + .045) / .09, 0, 1))) for x in J[1:]] + [0.]
            for q in range(4): W[i, o.id[k[q + 1]]] += a[q] - a[q + 1]
        return W
    C, B, A, _ = chain(4); w, e, b = o.pos[C], o.pos[B], o.pos[A]
    for i, t in enumerate(u):
        p = ray(4, t); d = []
        for x, y in ((w, e), (e, b)): f = np.clip((p - x) @ (y - x) / ((y - x) @ (y - x)), 0, 1); d.append((np.linalg.norm(p - x - f * (y - x)), f))
        el = float(smooth(np.clip((t - .40) / .28, 0, 1))); fl = float(smooth(np.clip((t - .70) / .26, 0, 1))); W[i, o.id[B]] += (1 - el); W[i, o.id[A]] += el * (1 - fl); W[i, o.id['Spine']] += el * fl
    return W
def field(o, j, chain, ray, u, v, web, side):
    """a field between two borders: the borders go with fingers, the inside hangs on its own six bones"""
    a, b = edge(o, chain, ray, j, u), edge(o, chain, ray, j + 1, u); wrist = chain(0)[0]; ids = {}
    for c, x in enumerate(COL):
        for r, y in enumerate(ROW): m, n = abs(u - y).argmin(), abs(v - x).argmin(); name = 'Mang%d%d%d%s' % (j, c, r, side); o.add(name, wrist, web[m, n]); ids[c, r] = o.id[name]; g = (1 - x) * a[m] + x * b[m]; k = np.flatnonzero(g > 1e-4); o.web.append((name, j, c, r, side, k.tolist(), (g[k] / g[k].sum()).tolist()))
    a, b = [np.pad(z, ((0, 0), (0, 6))) for z in (a, b)]; X = (0.,) + COL + (1.,); W = np.zeros((len(u), len(v), a.shape[1]), 'f4'); rows = np.zeros((2,) + a.shape); Y = (0.,) + ROW
    for r in range(3):
        up = np.clip((u - Y[r]) / (Y[r + 1] - Y[r]), 0, 1); dn = 1 - np.clip((u - Y[r + 1]) / (Y[r + 2] - Y[r + 1]), 0, 1) if r < 2 else 1; h = up * dn
        for c in range(2): rows[c][:, ids[c, r]] = h
    left = 1 - rows[0].sum(1); rows[0] += left[:, None] * a; rows[1] += left[:, None] * b; S = [a, rows[0], rows[1], b]
    for c in range(4):
        h = np.clip(1 - abs(v - X[c]) * 3, 0, 1); W += h[None, :, None] * S[c][:, None]
    return four(W)
def create():
    s = open(SRC + '/dragon.py', encoding='utf8').read()
    def r(a, b, n=1):
        nonlocal s
        assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
    r('from form import *', 'from form import *\nfrom xuong_moi import Rigged, field, seg, four, JT'); r('o=Model()', 'o=Rigged()'); r('for t in (1/3,2/3,1.)]', 'for t in JT]'); r('o.plate(k[round(v*3)]', 'o.plate(seg(k,v)'); r('O(k[round(3*t)]', 'O(seg(k,t)'); r('o.torus(k[round(3*t)]', 'o.torus(seg(k,t)')
    r("'Hook'+str(j)+a]", "'Hook'+str(j)+a,'Tip'+str(j)+a]"); r('o.sheet((np.stack(idx,-1),np.stack(wt,-1)),web', 'o.sheet(field(o,j,chain,ray,u,v,web,a),web'); r('weights=np.concatenate([1-f+0*h,(1-h)*f,h*f,0*f+0*h],-1)', 'weights=np.concatenate([0*f+0*h,(1-h)+h*(1-f),h*f,0*f+0*h],-1)')
    g = dict(__name__='dragon_moi', __file__=os.path.abspath(SRC + '/dragon.py')); sys.modules.setdefault('xuong_moi', sys.modules[__name__]); exec(compile(s, 'dragon.py', 'exec'), g); o = g['create'](); fix_membrane(o); return o
def fix_membrane(o): pass
def weights(o, P0=None):
    """(ids, weights) for each of the four materials, with the muzzle melted into the skull as the first version did"""
    R = []
    for i, parts in enumerate(o.blocks):
        p, n, uv, c, j, w, f = [np.concatenate(v) for v in zip(*parts)]; p = (gl(p - center) / 100).astype('f') if P0 is None else P0[i]
        if i == 0: fore = (j[:, 0] == o.id['Head']) & (w[:, 0] > .99) & (p[:, 2] > 2.435) & (p[:, 1] < 5.031); a = np.clip((p[fore, 2] - 2.435) * 3.5, 0, 1); b = np.clip((p[fore, 2] - 2.64) * 5.6, 0, 1); j[fore, 1] = o.id['Muzzle']; j[fore, 2] = o.id['Nose']; w[fore, 0] = 1 - a; w[fore, 1] = a * (1 - b); w[fore, 2] = a * b
        j = np.where(w > 0, j, 0).astype('u2'); w = (w / w.sum(1, keepdims=True)).astype('f'); R.append((j, w))
    return R
def skeleton(o): return dict(names=o.names, parents=o.parents, pos={k: gl(v - center).tolist() for k, v in o.pos.items()}, web=o.web, scales=o.scales)
