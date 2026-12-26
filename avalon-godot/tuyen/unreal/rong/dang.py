"""The shape of the three-horned dragon, sculpted from nothing after the owner's six pictures (no part of any other model). 1 = 100 pixels of the side picture; -y is the front, z up.
python dang.py <out dir>  ->  body, head, limbs' skin, wings, scales, belly plates, horns, claws, teeth, eyes: one .npz each"""
import sys, os, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'than-cay')); import numpy as np; from khoi import Clay, cat, frames, skin, noise, normals
import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
A = lambda *r: np.array(r, float)
# lines the body is built round: x y z radius, always from the head to the tail or from the body to the toes
SPINE = A((0, -.80, 3.04, .140), (0, -.62, 2.97, .180), (0, -.53, 2.66, .222), (0, -.58, 2.25, .30), (0, -.53, 1.86, .39), (0, -.26, 1.57, .44), (0, .22, 1.46, .375), (0, .68, 1.45, .325), (0, 1.08, 1.43, .31), (0, 1.48, 1.30, .25), (0, 2.1, 1.05, .185), (0, 2.9, .82, .13), (0, 3.7, .68, .066), (0, 4.45, .62, .012))
FORE = A((.30, -.25, 1.80, .27), (.46, -.30, 1.50, .25), (.55, -.14, 1.12, .165), (.565, -.15, .84, .142), (.57, -.33, .46, .104), (.575, -.44, .22, .115), (.57, -.55, .12, .11))
HIND = A((.26, 1.05, 1.44, .33), (.45, .92, 1.20, .28), (.57, .80, .92, .175), (.57, 1.06, .73, .13), (.565, 1.40, .53, .092), (.57, 1.38, .32, .096), (.565, 1.28, .14, .125))
ARM = A((.30, .02, 1.95, .19), (.62, .30, 2.36, .125), (.98, .62, 2.78, .10), (1.12, .64, 3.0, .10), (1.34, .60, 3.55, .083), (1.55, .52, 4.10, .10))      # wing: shoulder, elbow, wrist
FING = [A((1.55, .52, 4.10), (2.50, 1.35, 4.98), (3.55, 2.45, 5.48)), A((1.57, .54, 4.08), (2.75, 1.80, 4.62), (3.95, 3.10, 4.70)), A((1.57, .55, 4.05), (2.65, 1.90, 3.95), (3.60, 3.10, 3.40)), A((1.55, .55, 4.02), (2.12, 1.35, 3.30), (2.50, 2.22, 2.38))]
ROOTS = A((.27, .62, 1.80), (.25, 1.12, 1.76))      # where the wing's skin meets the flank
MIR = np.array([-1, 1, 1.])
def grow(v, f, h): return dict(v=v, f=f, n=normals(v, f), **h)
def merge(L):
    L = [x for x in L if len(x['v'])]; o = {}; k0 = 0; F = []
    for x in L: F.append(x['f'] + k0); k0 += len(x['v'])
    for k in L[0]: o[k] = np.concatenate(F if k == 'f' else [x[k] for x in L])
    return o
def body():
    c = Clay(); S = lambda P, m=40: (lambda q: c.strand(q[:, :3], q[:, 3], 1))(cat(np.asarray(P, float), m)); S(SPINE, 90); S(A((0, -.80, 2.06, .16), (0, -.86, 1.74, .22), (0, -.62, 1.38, .25), (0, -.2, 1.22, .22)))      # the breast stands out like a keel
    S(A((0, -.1, 1.72, .36), (0, .4, 1.62, .27), (0, 1.0, 1.62, .22)))
    for s in (-1, 1):
        X = lambda *r: A(*r) * [s, 1, 1, 1]
        S(X(*FORE)); S(X((.30, -.10, 2.0, .16), (.50, -.22, 1.74, .19), (.62, -.27, 1.44, .175), (.64, -.22, 1.14, .075))); S(X((.40, .10, 1.75, .13), (.55, .12, 1.42, .155), (.60, .08, 1.14, .125), (.575, .06, .95, .06))); S(X((.40, -.62, 1.72, .16), (.50, -.52, 1.42, .14), (.57, -.34, 1.10, .07)))      # shoulder, back of the arm, breast
        S(X((.62, -.22, 1.02, .10), (.66, -.20, .84, .092), (.625, -.32, .54, .045))); S(X((.50, -.12, 1.0, .09), (.49, -.16, .8, .09), (.53, -.3, .5, .05))); S(X((.56, .10, 1.02, .07), (.56, .03, .92, .06)))
        S(X(*HIND)); S(X((.30, .72, 1.52, .14), (.53, .66, 1.24, .185), (.61, .68, .96, .115))); S(X((.34, 1.30, 1.42, .18), (.55, 1.22, 1.12, .185), (.595, 1.12, .84, .105))); S(X((.60, .95, .86, .10), (.61, 1.14, .72, .095), (.57, 1.34, .57, .05))); S(X((.555, 1.30, .62, .035), (.555, 1.49, .55, .06), (.556, 1.46, .40, .05)))
        for a, b in (((.44, .25, 1.42), (.38, .62, 1.38)), ((.40, .12, 1.25), (.32, .55, 1.18))): S(X((*a, .10), *[(*(np.array(a) * .5 + np.array(b) * .5 + [.02, 0, 0]), .12)], (*b, .09)), 16)
        for P, k, y in ((FORE, 1., 0), (HIND, .92, 0)):
            q = P[-1]
            for a, L, r in ((-36, .34, .058), (-11, .42, .064), (14, .42, .064), (40, .33, .056)):
                a = np.radians(a + 4); d = np.array([np.sin(a), -np.cos(a)]); W = lambda l, z, r_: (q[0] + d[0] * l * k, q[1] + d[1] * l * k + .06, z, r_ * k); S(X(W(0, .15, r * 1.2), W(L * .38, .125, r * 1.15), W(L * .55, .125, r * 1.0), W(L * .78, .09, r * 1.12), W(L, .062, r * .9)), 24)
            S(X((q[0] - .08, q[1] + .10, .20, .06), (q[0] - .15, q[1] + .14, .10, .05), (q[0] - .17, q[1] + .06, .05, .035)), 14); S(X((q[0], q[1] + .13, .12, .085), (q[0], q[1] + .2, .07, .06)), 8)
    m = skin(c, .0135, .055, cut=lambda D, lo, h: np.maximum(D, -(lo[2] + np.arange(D.shape[2]) * h)[None, None], out=D)); return grow(m['v'], m['f'], dict(near=m['near'], far=m['far']))
def head():
    c = Clay(); S = lambda P, m=30: (lambda q: c.strand(q[:, :3], q[:, 3], 1))(cat(np.asarray(P, float), m))
    S(A((0, -.62, 3.0, .165), (0, -.80, 3.035, .150), (0, -1.00, 2.990, .112), (0, -1.22, 2.915, .070), (0, -1.48, 2.872, .050))); S(A((0, -.86, 3.14, .060), (0, -1.06, 3.085, .034), (0, -1.28, 2.990, .024), (0, -1.48, 2.935, .020)))
    S(A((0, -.70, 2.79, .085), (0, -.95, 2.69, .046), (0, -1.25, 2.632, .034), (0, -1.40, 2.622, .034)))
    for s in (-1, 1):
        X = lambda *r: A(*r) * [s, 1, 1, 1]
        S(X((.11, -.66, 3.12, .045), (.155, -.86, 3.120, .044), (.158, -1.00, 3.078, .036), (.118, -1.14, 3.012, .024), (.070, -1.30, 2.955, .018))); S(X((.150, -.92, 3.100, .026), (.186, -1.00, 3.058, .017), (.160, -1.10, 3.020, .012))); S(X((.17, -.62, 2.96, .070), (.186, -.80, 2.925, .052), (.165, -.98, 2.915, .034), (.118, -1.14, 2.895, .025), (.078, -1.34, 2.885, .028)))
        S(X((.175, -.74, 2.870, .036), (.150, -.96, 2.842, .026), (.112, -1.18, 2.824, .024), (.074, -1.40, 2.816, .027), (.040, -1.52, 2.812, .030), (.0, -1.565, 2.815, .028))); S(X((.036, -1.38, 2.925, .024), (.052, -1.475, 2.932, .029), (.040, -1.545, 2.892, .027)))
        S(X((.175, -.62, 2.87, .070), (.160, -.78, 2.775, .050), (.122, -1.02, 2.692, .031), (.084, -1.26, 2.646, .026), (.034, -1.42, 2.630, .028), (0, -1.44, 2.628, .028))); S(X((.165, -.60, 2.80, .040), (.135, -.86, 2.690, .024), (.080, -1.15, 2.625, .016))); S(X((.12, -.62, 2.72, .07), (.08, -.8, 2.70, .05)), 10)
        for q in range(4): y = -1.20 - .07 * q; S(X((.0, y - .02, 2.955 - .10 * q * .07 - .012 * q, .012), (.050 - .004 * q, y, 2.925 - .012 * q, .014), (.082 - .008 * q, y + .03, 2.870 - .008 * q, .010)), 12)      # wrinkles over the snout
        for q in range(5): y = -.98 - .11 * q; S(X((.147 - .026 * q, y, 2.838 - .006 * q, .024), (.151 - .026 * q, y - .012, 2.822 - .006 * q, .018)), 5)      # knobs of the lip
    eye = [np.array([s * .150, -1.035, 3.005]) for s in (-1, 1)]; nos = [np.array([s * .066, -1.535, 2.925]) for s in (-1, 1)]
    def cut(D, lo, h):
        g = np.stack(np.meshgrid(*[lo[i] + np.arange(D.shape[i]) * h for i in range(3)], indexing='ij', sparse=False), -1)
        for p, r in [(e, .043) for e in eye] + [(e, .017) for e in nos]: np.maximum(D, r - np.linalg.norm((g - p) / ([1, 1.25, .8] if r > .03 else [1, 1.5, 1]), axis=-1), out=D)
    m = skin(c, .0062, .024, cut=cut); v = m['v']; e = np.min([np.linalg.norm(v - p, axis=1) for p in eye], 0); return grow(v, m['f'], dict(near=m['near'], far=m['far'], eye=e))
def tube(P, R, m, around, flat=1., up=(0, -1, 0), uvk=1.):      # a closed horn, claw, bone; v runs along it
    P = cat(np.asarray(P, float), m); R = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(R)), R); T, a, b = frames(P, up); t = np.linspace(0, 2 * np.pi, around + 1); v = P[:, None] + (np.cos(t)[None, :, None] * a[:, None] + np.sin(t)[None, :, None] * b[:, None] * flat) * R[:, None, None]; i = (np.arange(m - 1)[:, None] * (around + 1) + np.arange(around)[None]).ravel(); n = around + 1; f = np.concatenate([np.stack([i, i + n, i + n + 1], 1), np.stack([i, i + n + 1, i + 1], 1)]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; uv = np.stack(np.broadcast_arrays(t[None] / 6.2832 * uvk, (l / l[-1])[:, None]), -1); v = v.reshape(-1, 3); q = normals(v, f)
    if (q * (v - np.repeat(P, n, 0))).sum() < 0: f = f[:, ::-1]
    N = normals(v, f); N = N.reshape(m, n, 3); N[:, 0] = N[:, -1] = (N[:, 0] + N[:, -1]); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; return dict(v=v, f=f, n=N.reshape(-1, 3), uv=uv.reshape(-1, 2))
def both(x): return [x, dict(x, v=x['v'] * MIR, n=x['n'] * MIR, f=x['f'][:, ::-1])]
def tag(x, **k): return dict(x, **{a: np.full(len(x['v']), b) for a, b in k.items()})
class Skin:      # the finished skin, to set things on
    def __init__(s, m): s.v, s.n = m['v'], m['n']; s.t = BVHTree.FromPolygons(m['v'].tolist(), m['f'].tolist())
    def ray(s, o, d): p, n, i, l = s.t.ray_cast(Vector(o), Vector(d)); return (None, None) if p is None else (np.array(p), np.array(n))
    def near(s, o): p, n, i, l = s.t.find_nearest(Vector(o)); return np.array(p), np.array(n)
def shield(na=6, nb=5):      # one scale: a way root to tip, b across; keel in the middle, sides bent down
    a, b = np.meshgrid(np.linspace(0, 1, na), np.linspace(-1, 1, nb), indexing='ij'); w = np.where(a < .5, .40 + .10 * np.sin(a * np.pi), .5 * np.clip(1 - np.clip((a - .5) / .5, 0, 1) ** 1.9, 0, 1) ** .8); z = .10 * (1 - np.abs(b) ** 1.6) * (1 - .4 * a) + .20 * a ** 1.3 - .06 * b ** 2 - .05 * (1 - a); i = (np.arange(na - 1)[:, None] * nb + np.arange(nb - 1)[None]).ravel(); f = np.concatenate([np.stack([i, i + nb, i + nb + 1], 1), np.stack([i, i + nb + 1, i + 1], 1)]); return np.stack([a - .35, b * w, z], -1).reshape(-1, 3), f[:, ::-1], np.stack([.5 + b * w * .98, a], -1).reshape(-1, 2)
def lay(m, at, nr, way_, size, sq, rng, turn=.04, tall=1.):
    """scales that lie on the skin m: every corner is let down on the skin, so none stands off where the body bends"""
    from scipy.spatial import cKDTree
    V0, F0, U0 = shield(); k = len(V0); n = len(at); d = way_ - nr * (way_ * nr).sum(1, keepdims=True); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; b = np.cross(nr, d); a = rng.normal(0, turn, n)[:, None]; d, b = d * np.cos(a) + b * np.sin(a), b * np.cos(a) - d * np.sin(a); g = (size * rng.uniform(.95, 1.08, n))[:, None, None]
    P = at[:, None] + V0[None, :, :1] * g * 1.06 * d[:, None] + V0[None, :, 1:2] * g * sq * b[:, None]; P = P.reshape(-1, 3); t = cKDTree(m['v']); w, i = t.query(P, k=10, workers=4); own = np.repeat(nr, k, 0); w = w + 9. * ((m['ns'][i] * own[:, None]).sum(2) < .35); c = w.argmin(1); lost = w[np.arange(len(P)), c] > 5; i = i[np.arange(len(P)), c]; e = np.where(lost[:, None], own, m['ns'][i]); q = np.where(lost[:, None], np.repeat(at, k, 0), m['v'][i]); h = (V0[None, :, 2:] * g * tall).reshape(-1, 1); base = P - e * ((P - q) * e).sum(1, keepdims=True); v = base + e * (h + .002); bent = np.linalg.norm((base - P).reshape(n, k, 3), axis=2).max(1) > size * .42; keep = ~bent; v = v.reshape(n, k, 3)[keep].reshape(-1, 3); at = at[keep]; n = len(at)
    f = (F0[None] + np.arange(n)[:, None, None] * k).reshape(-1, 3); return dict(v=v, f=f, n=normals(v, f), uv=np.tile(U0, (n, 1)), luck=np.repeat(rng.random(n), k), base=np.repeat(at, k, 0))
def smoothed(m, times=14):      # normals of the big form, without the small lumps
    v, f, n = m['v'], m['f'], m['n'].copy()
    for _ in range(times): n = sum(np.stack([np.bincount(f[:, k], n[f[:, (k + 1) % 3], c] + n[f[:, (k + 2) % 3], c], len(v)) for c in range(3)], 1) for k in range(3)); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    m['ns'] = n; return m
def field(v, guides):      # for each point: which way the scales run, how big they are, how far along its line it is
    from scipy.spatial import cKDTree
    W = 0; D = 0; S = 0; best = np.full(len(v), 9.); U = np.zeros(len(v))
    for P, size in guides:
        Q = cat(P, 200); T = np.gradient(Q[:, :3], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); d, i = cKDTree(Q[:, :3]).query(v, workers=4); d = d / (Q[i, 3] + .03); w = 1 / (d ** 5 + .02); u = i / 199; W = W + w; D = D + T[i] * w[:, None]; S = S + size(u) * w; near = d < best; best = np.where(near, d, best); U = np.where(near, u * 5, U)
    return D / np.linalg.norm(D, axis=1, keepdims=True), S / W, U
def scales(m, guides, ok, rng, gap=.54, sq=1.12):
    v = m['v']; D, S, U = field(v, guides); c = np.flatnonzero(ok(v)); c = c[np.argsort(U[c] + rng.normal(0, .004, len(c)))]; from scipy.spatial import cKDTree; t = cKDTree(v[c]); free = np.ones(len(c), bool); keep = []; balls = None
    for j in range(len(c)):      # one after the other from the front to the back: they pack in rows by themselves
        if free[j]: keep.append(c[j]); free[t.query_ball_point(v[c[j]], S[c[j]] * gap)] = False
    k = np.array(keep); print('scales', len(k), flush=True); return lay(m, v[k], m['ns'][k], D[k], S[k], sq, rng)
def plates(sk, rng):      # the golden belly: a row of arrow plates and one row at each side, laid over one another like tiles
    Q = cat(SPINE, 900); way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q[:, :3], axis=0), axis=1))]; T = np.gradient(Q[:, :3], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); D = np.stack([np.zeros(len(T)), T[:, 2], -T[:, 1]], 1); D *= np.where(np.arange(len(D))[:, None] >= 0, 1, 1); L = []
    D = np.where((D[:, 2:3] * 1 + D[:, 1:2] * 1 > 0), -D, D); na, nb = 8, 15; u = .16
    while u < way[-1] - .12:
        r = np.interp(u, way, Q[:, 3]); st = np.clip(r * .55, .035, .20)
        for side in (0, -1, 1):
            half = np.interp(u / way[-1], [0, .1, .2, .3, .42, .7, 1], [.86, .80, .60, .46, .62, .62, .6]); lo, hi = (-half * .62, half * .62) if side == 0 else sorted((side * half * .50, side * half * 1.42)); g = []; ok = True; off = 0 if side == 0 else .5
            for ia in range(na):
                a = ia / (na - 1)
                for ib in range(nb):
                    b = ib / (nb - 1); th = lo + (hi - lo) * b; c = abs(2 * b - 1); tipw = 1 - .50 * c if side == 0 else 1 - .38 * c; w = min(max(u + st * (off + a * 1.75 * tipw - (.10 * c)), 0), way[-1]); i = min(np.searchsorted(way, w), len(Q) - 1); d = D[i] * np.cos(th) + np.array([1., 0, 0]) * np.sin(th); p, n = sk.ray(Q[i, :3], d); mid, _ = sk.ray(Q[i, :3], D[i])
                    if p is None or mid is None: ok = False; break
                    top = np.linalg.norm(mid - Q[i, :3]) * 1.6 + .02; p = Q[i, :3] + d * min(np.linalg.norm(p - Q[i, :3]), top)
                    g.append(p + n * (st * (.07 + .17 * a + .10 * (1 - c ** 2) * a - (.17 if ib in (0, nb - 1) else 0) - (.17 if ia == 0 else 0)) + .004))
                if not ok: break
            if ok:
                v = np.array(g); i = (np.arange(na - 1)[:, None] * nb + np.arange(nb - 1)[None]).ravel(); f = np.concatenate([np.stack([i, i + nb, i + nb + 1], 1), np.stack([i, i + nb + 1, i + 1], 1)]); e = np.arange((na - 1) * nb, na * nb); low = v[e] - normals(v, f)[e] * 0; n0 = normals(v, f)
                if (n0 @ D[np.searchsorted(way, u)]).sum() < 0: f = f[:, ::-1]; n0 = -n0
                lip = v[e] - n0[e] * st * .24 - T[min(np.searchsorted(way, u), len(T) - 1)] * st * .10; k = len(v); q = np.arange(nb - 1); ff = np.concatenate([np.stack([e[0] + q, k + q, k + q + 1], 1), np.stack([e[0] + q, k + q + 1, e[0] + q + 1], 1)]); ff = ff if (np.cross(v[e[1]] - v[e[0]], lip[0] - v[e[0]]) @ T[min(np.searchsorted(way, u), len(T) - 1)] < 0) else ff[:, ::-1]
                uu = np.stack(np.meshgrid(np.linspace(0, 1, na), np.linspace(0, 1, nb), indexing='ij'), -1).reshape(-1, 2)[:, ::-1]; uu = np.concatenate([uu, uu[e] * [1, 0] + [0, 1.0]]); vv = np.concatenate([v, lip]); L.append(dict(v=vv, f=np.concatenate([f, ff]), n=np.concatenate([n0, T[min(np.searchsorted(way, u), len(T) - 1)] * .8 + n0[e] * .3]), uv=uu, luck=np.full(len(vv), rng.random())))
        u += st
    print('plates', len(L)); return merge(L)
def wing():
    """membrane: a net between the fingers, sagging between them, with a notched edge; bones: tubes with knots"""
    W = []; B = []; J = []; F = [cat(f, 41) for f in FING]; an = cat(ARM[:, :3], 61); elbow = an[30]
    def sheet(P, Q, edge, sag, tagv, nb=17):      # from line P to line Q (same number of points), edge = how deep the free edge is cut in
        m = len(P); t = np.linspace(0, 1, m)[:, None, None]; b = np.linspace(0, 1, nb)[None, :, None]; cutin = 1 - edge * 4 * b * (1 - b) ; tt = t * cutin; idx = tt[..., 0] * (m - 1); i = np.clip(idx.astype(int), 0, m - 2); fr = (idx - i)[..., None]; p = P[i] * (1 - fr) + P[i + 1] * fr; q = Q[i] * (1 - fr) + Q[i + 1] * fr; v = p * (1 - b) + q * b; n = np.cross(P[-1] - P[0], Q[-1] - P[0]); n /= np.linalg.norm(n); v = v + n * sag * (4 * b * (1 - b)) * tt * (1.2 - tt * .35); v = v.reshape(-1, 3); k = (np.arange(m - 1)[:, None] * nb + np.arange(nb - 1)[None]).ravel(); f = np.concatenate([np.stack([k, k + nb, k + nb + 1], 1), np.stack([k, k + nb + 1, k + 1], 1)]); bb = np.broadcast_to(b, tt.shape); return dict(v=v, f=f, n=normals(v, f), s=bb.reshape(-1).copy(), t=tt.reshape(-1).copy(), cell=np.full(len(v), tagv), rim=np.broadcast_to(t, tt.shape).reshape(-1).copy())
    for k in range(3): W.append(sheet(F[k], F[k + 1], .26, .16, k))
    # last field: from the last finger to the arm and the flank
    body_side = cat(np.array([ARM[-1, :3], ARM[3, :3], ARM[2, :3], ARM[1, :3], ROOTS[0] * [1, 1, 1], ROOTS[1]]), 41); body_side[:, 2] -= .0; W.append(sheet(F[3], body_side, .20, .16, 3, 25))
    lead = cat(np.array([ARM[-1, :3] + [0, -.03, -.03], [1.02, .10, 3.12], [.62, -.22, 2.45], [.26, -.40, 2.18]]), 41); armside = cat(np.array([ARM[-1, :3], ARM[3, :3], ARM[1, :3], ARM[0, :3]]), 41); s = sheet(armside, lead, 0, .0, 4, 9); W.append(s)
    c = Clay(); q = cat(ARM, 60); r = q[:, 3] * (1 + .05 * np.sin(np.linspace(0, 40, 60))); c.strand(q[:, :3], r, 1); S = lambda P, m=20: (lambda z: c.strand(z[:, :3], z[:, 3], 1))(cat(A(*P), m)); S([(.26, .10, 1.92, .16), (.5, .32, 2.2, .13), (.80, .56, 2.55, .06)]); S([(.42, .02, 2.12, .09), (.66, .20, 2.42, .09), (.9, .46, 2.72, .05)]); S([(1.02, .72, 2.86, .11), (1.10, .72, 2.98, .10)], 6); S([(1.10, .56, 3.05, .07), (1.24, .53, 3.36, .075), (1.40, .52, 3.7, .045)]); S([(1.50, .46, 4.05, .10), (1.60, .50, 4.13, .115), (1.60, .60, 4.10, .09)], 8)
    for k, f in enumerate(FING):
        q = cat(f, 60); t = np.linspace(0, 1, 60); knots = [.02, .34, .66]; r = np.interp(t, [0, .3, .7, 1], [.062, .046, .034, .020]) * (1.08 if k == 0 else 1); g = sum(np.exp(-((t - z) / .018) ** 2) for z in knots); c.strand(q, r * (1 + .5 * g), 1)
        T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        for z in knots[1:]:
            i = int(z * 59); B.append(tube(q[i - 2:i + 3], [r[i] * .8, r[i] * 1.20, r[i] * 1.28, r[i] * 1.15, r[i] * .8], 9, 12)); a = frames(q)[1][i]; o = A([0, 0, 1.]) if 0 else np.array([0, -.35, 1.]); o /= np.linalg.norm(o); J.append(tag(tube([q[i], q[i] + o * r[i] * 1.7 + T[i] * .02, q[i] + o * r[i] * 2.7 + T[i] * .07], [r[i] * .42, r[i] * .28, .002], 8, 8), kind=0.))
        e, d = q[-1], T[-1]; dn = np.array([0, .55, -.85]) if k else np.array([.1, .8, -.45]); J.append(tag(tube([e - d * .05, e + d * .08, e + d * .19 + dn * .06, e + d * .24 + dn * .17], [.026, .036, .022, .002], 16, 12), kind=0.))
    w = ARM[-1, :3]
    for o in ((.02, -.30, .16), (.12, -.20, .24), (-.10, -.16, .22)): o = np.array(o); J.append(tag(tube([w + o * .15, w + o * .75, w + o * 1.05 + [0, .05, .03], w + o * 1.15 + [0, .14, .03]], [.055, .042, .022, .002], 14, 12), kind=0.))
    m = skin(c, .0135, .035); bone = grow(m['v'], m['f'], dict(near=m['near'], far=m['far'])); return merge(W), bone, merge(B), J
if __name__ == '__main__':
    out = sys.argv[1]; t0 = time.time(); rng = np.random.default_rng(3); from concurrent.futures import ThreadPoolExecutor
    b, h = body(), head(); print('body', len(b['v']), 'head', len(h['v']), '%.0fs' % (time.time() - t0), flush=True); mem, bone, rings, J = wing(); print('wing', '%.0fs' % (time.time() - t0), flush=True); sb = Skin(b)
    sp = cat(SPINE, 400)
    from scipy.spatial import cKDTree
    tree = cKDTree(sp[:, :3]); Tsp = np.gradient(sp[:, :3], axis=0); Tsp /= np.linalg.norm(Tsp, axis=1, keepdims=True)
    for q in (b, h, bone): smoothed(q)
    def bare(v):      # where scales grow: not under the golden belly, not on the toes
        i = tree.query(v, workers=4)[1]; d = v - sp[i, :3]; dn = np.stack([np.zeros(len(v)), Tsp[i, 2], -Tsp[i, 1]], 1); dn *= np.where(dn[:, 1:2] + dn[:, 2:] > 0, -1, 1); a = np.arctan2(np.abs(d[:, 0]), (d * dn).sum(1)); far = np.linalg.norm(d, axis=1) > sp[i, 3] * 1.22 + .05; return (v[:, 2] > .15) & (b['near'] < .74) & ((a > np.interp(i / 399, [0, .3, .5, 1], [.80, .62, .62, .66])) | far)
    G = [(SPINE, lambda u: np.interp(u, [0, .12, .3, .45, .62, .8, 1], [.10, .13, .19, .20, .17, .10, .035]))]
    for s in (1, -1): G += [(FORE * [s, 1, 1, 1], lambda u: np.interp(u, [0, .35, .6, 1], [.19, .15, .085, .05])), (HIND * [s, 1, 1, 1], lambda u: np.interp(u, [0, .35, .6, 1], [.19, .16, .085, .05]))]
    sc = scales(b, G, bare, rng); wq = scales(bone, [(ARM, lambda u: np.interp(u, [0, .5, 1], [.11, .08, .06]))], lambda v: cKDTree(cat(ARM, 90)[:, :3]).query(v)[0] < np.min([cKDTree(cat(f, 60)[8:]).query(v)[0] for f in FING], 0), rng); wq2 = dict(wq, v=wq['v'] * MIR, n=wq['n'] * MIR, f=wq['f'][:, ::-1], base=wq['base'] * MIR); pl = plates(sb, rng)
    # head scales: scattered, small, pointing back
    HG = [(A((0, -1.60, 2.88, .05), (0, -1.2, 2.93, .09), (0, -.8, 3.0, .16), (0, -.5, 2.95, .18)), lambda u: np.interp(u, [0, .35, .6, 1], [.022, .030, .050, .10]))]; hs = scales(h, HG, lambda v: (v[:, 1] > -1.50) & (h['eye'] > .058) & ~((v[:, 2] < 2.845) & (v[:, 1] < -.80) & (h['n'][:, 2] < .2)), rng, .56)
    # horns, spikes, claws, teeth
    H = [tag(tube([(0, -.96, 3.08), (0, -1.05, 3.28), (0, -1.06, 3.58), (0, -1.00, 3.88), (0, -.90, 4.14)], [.074, .068, .047, .025, .002], 44, 22), kind=1.)]
    H += [tag(x, kind=1.) for x in both(tube([(.10, -.86, 3.10), (.20, -.80, 3.27), (.33, -.66, 3.46), (.38, -.50, 3.68), (.33, -.40, 3.90)], [.062, .056, .041, .023, .002], 36, 20))]
    for y, z, x, L_, o in ((-.62, 3.06, .19, .30, (.50, .80, .20)), (-.60, 2.92, .23, .32, (.60, .78, .02)), (-.60, 2.79, .22, .26, (.55, .80, -.18)), (-.70, 2.70, .18, .19, (.45, .75, -.40)), (-.70, 3.16, .10, .22, (.22, .85, .42)), (-.84, 2.70, .13, .11, (.35, .5, -.75)), (-1.0, 3.115, .14, .10, (.35, .75, .5))): o = np.array(o); p = np.array([x, y, z]); H += [tag(q, kind=0.) for q in both(tube([p - o * .05, p + o * L_ * .4, p + o * L_ * .75 + [0, 0, L_ * .05], p + o * L_ + [0, 0, L_ * .17]], [L_ * .17, L_ * .145, L_ * .08, .002], 12, 10))]
    for p, o, L_ in (((0, -1.42, 2.59), (0, .25, -1), .13), ((.045, -1.36, 2.59), (.2, .35, -1), .10), ((.06, -1.24, 2.58), (.25, .5, -1), .08)): o = np.array(o); p = np.array(p); q = tube([p - o * .02, p + o * L_ * .5, p + o * L_ + [0, L_ * .3, 0]], [L_ * .22, L_ * .16, .002], 10, 9); H += [tag(z, kind=0.) for z in ([q] if p[0] == 0 else both(q))]
    way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sp[:, :3], axis=0), axis=1))]; u = .10
    while u < way[-1] - .10:      # along the back
        k = u / way[-1]; s = np.interp(k, [0, .1, .3, .42, .6, .8, 1], [.13, .19, .22, .15, .20, .12, .03]); i = np.searchsorted(way, u); d = -np.array([0, Tsp[i, 2], -Tsp[i, 1]]); d = -d if d[2] + d[1] < 0 else d; p, n_ = sb.ray(sp[i, :3], d)
        if p is not None: T = Tsp[i]; H.append(tag(tube([p - d * .03, p + d * s * .42 + T * s * .22, p + d * s * .72 + T * s * .62, p + d * s * .84 + T * s * 1.10], [s * .27, s * .20, s * .10, .002], 13, 10, .45, tuple(T)), kind=0. if k < .22 else 2.))
        u += s * .72
    for u in np.linspace(way[-1] * .60, way[-1] - .15, 26):      # the fringe of the tail
        i = np.searchsorted(way, u); r = sp[i, 3]; T = Tsp[i]
        for s in (-1, 1):
            p, n_ = sb.ray(sp[i, :3], np.array([s, 0, 0.]));
            if p is not None: d = np.array([s, 0, 0.]); l = .035 + r * .42; H.append(tag(tube([p - d * .02, p + d * l * .4 + T * l * .4, p + d * l * .6 + T * l * 1.1], [l * .24, l * .18, .002], 8, 8, .6), kind=0.))
    for s, l in ((( .60, .10, 1.10), .16), ((.60, .06, .95), .12), ((.575, 1.50, .62), .11)): p = np.array(s); o = np.array([.15, .85, .25]); H += [tag(q, kind=0.) for q in both(tube([p - o * .04, p + o * l * .5, p + o * l + [0, 0, l * .25]], [l * .26, l * .18, .002], 10, 9))]
    H += [tag(q, kind=0.) for x in J for q in both({k: a for k, a in x.items() if k != 'kind'})]; H = merge(H); C = []
    for P, k in ((FORE, 1.), (HIND, .92)):
        q = P[-1]
        for a, L_, r in ((-36, .34, .058), (-11, .42, .064), (14, .42, .064), (40, .33, .056)): a = np.radians(a + 4); d = np.array([np.sin(a), -np.cos(a)]); W = lambda l, z: (q[0] + d[0] * l * k, q[1] + d[1] * l * k + .06, z); C += both(tube([W(L_ * .93, .078), W(L_ + .06, .112), W(L_ + .17, .085), W(L_ + .25, .004)], [r * .62, r * .76, r * .46, .002], 14, 12))
        C += both(tube([(q[0] - .17, q[1] + .07, .06), (q[0] - .18, q[1] + .0, .06), (q[0] - .175, q[1] - .06, .004)], [.028, .026, .002], 10, 9))
    claw = merge(C); Tt = []
    def row(P, dz, n, l0, seed):
        q = cat(A(*P), 100); g = np.random.default_rng(seed)
        for j, t in enumerate(np.linspace(0, 1, n)): p = q[int(t * 99)]; l = l0 * (1.75 if j in (n - 3, n - 7) else g.uniform(.7, 1.1)); Tt.extend(both(tube([p, p + [.004, 0, dz * l * .5], p + [0, .012, dz * l]], [l * .20, l * .16, .001], 7, 7)))
    row([(.146, -.94, 2.826), (.118, -1.13, 2.808), (.085, -1.33, 2.798), (.045, -1.51, 2.792), (.012, -1.565, 2.795)], -1, 15, .062, 1); row([(.136, -.93, 2.742), (.112, -1.08, 2.700), (.080, -1.27, 2.662), (.030, -1.43, 2.650)], 1, 13, .052, 2); teeth = merge(Tt)
    tongue = tube([(0, -.72, 2.80), (0, -.95, 2.735), (0, -1.18, 2.690), (0, -1.36, 2.690), (0, -1.45, 2.712)], [.04, .042, .036, .024, .004], 24, 12, 1.0)
    e = np.array([.138, -1.032, 3.004]); a, b_ = np.meshgrid(np.linspace(0, np.pi, 17), np.linspace(0, 2 * np.pi, 25), indexing='ij'); ax = np.array([.86, -.50, .06]); ax /= np.linalg.norm(ax); up = np.array([0, 0, 1.]) - ax * ax[2]; up /= np.linalg.norm(up); sd = np.cross(ax, up); dirs = np.cos(a)[..., None] * ax + (np.sin(a) * np.cos(b_))[..., None] * up + (np.sin(a) * np.sin(b_))[..., None] * sd; ev = (e + dirs * .040).reshape(-1, 3); i = (np.arange(16)[:, None] * 25 + np.arange(24)[None]).ravel(); ef = np.concatenate([np.stack([i, i + 25, i + 26], 1), np.stack([i, i + 26, i + 1], 1)]); ef = ef if (normals(ev, ef) * dirs.reshape(-1, 3)).sum() > 0 else ef[:, ::-1]; ball = dict(v=ev, f=ef, n=dirs.reshape(-1, 3), uv=np.stack([.5 + np.sin(a) * np.sin(b_) * .5 * np.minimum(a / 1.57, 1), .5 + np.sin(a) * np.cos(b_) * .5], -1).reshape(-1, 2)); eyes = merge(both(ball))
    side = lambda x: merge([x, dict(x, v=x['v'] * MIR, n=x['n'] * MIR, f=x['f'][:, ::-1])])
    parts = dict(than=b, dau=h, vay=merge([sc, wq, wq2]), vaydau=hs, bung=pl, mang=side(mem), canh=side(bone), dot=side(rings), sung=H, vuot=claw, rang=teeth, luoi=tongue, mat=eyes)
    for k, x in parts.items(): np.savez('%s/%s.npz' % (out, k), **{a: (np.asarray(q, 'i4') if a == 'f' else np.asarray(q, 'f4')) for a, q in x.items()})
    print({k: len(x['f']) for k, x in parts.items()}, '%.0fs' % (time.time() - t0))
