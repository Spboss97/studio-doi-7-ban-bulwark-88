"""Building blocks for the Unreal maps, in numpy alone: every wall stone, shingle and beam is a body of its own (Nanite takes it). Metres, x right, y away, z up. Colours are sRGB; alpha = 1 - its own light."""
import json, struct
import numpy as np
R = np.random.RandomState(7)
def rot(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def _cube(n, power):      # a cube cut n times a side, rounded: power high = square, low = like a pebble
    V, F = [], []; g = np.linspace(-1, 1, n + 1)
    for ax in range(3):
        for sg in (-1, 1):
            b = len(V)
            for i in g:
                for j in g: p = np.zeros(3); p[ax] = sg; p[(ax + 1) % 3] = i; p[(ax + 2) % 3] = j; V.append(p)
            for i in range(n):
                for j in range(n):
                    a, c, d, e = b + i * (n + 1) + j, b + (i + 1) * (n + 1) + j, b + (i + 1) * (n + 1) + j + 1, b + i * (n + 1) + j + 1; F += [[a, c, d], [a, d, e]] if sg > 0 else [[a, d, c], [a, e, d]]
    V = np.array(V); l = (np.abs(V) ** power).sum(1) ** (1 / power); P = V / l[:, None]; N = unit(np.sign(P) * np.abs(P) ** (power - 1)); return P, N, np.array(F)
STONE = _cube(3, 5.); COB = _cube(2, 4.5); SOFT = _cube(5, 2.6)
def _box():
    V, N, F = [], [], []
    for ax in range(3):
        for sg in (-1, 1):
            b = len(V); n = np.zeros(3); n[ax] = sg
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = np.zeros(3); p[ax] = sg; p[(ax + 1) % 3] = i; p[(ax + 2) % 3] = j; V.append(p); N.append(n)
            F += [[b, b + 1, b + 2], [b, b + 2, b + 3]] if sg > 0 else [[b, b + 2, b + 1], [b, b + 3, b + 2]]
    return np.array(V, float), np.array(N), np.array(F)
BOX = _box()

class Body:
    """Gathers triangles by stuff."""
    def __init__(s): s.p = {}
    def add(s, stuff, V, N, F, C, U):
        C = np.broadcast_to(np.asarray(C, float), (len(V), np.asarray(C).shape[-1])); C = np.concatenate([C, np.ones((len(V), 1))], 1) if C.shape[1] == 3 else C
        s.p.setdefault(stuff, []).append((V.astype('f4'), N.astype('f4'), F, C.astype('f4'), U.astype('f4')))
    def stamp(s, stuff, shape, M, at, half, col, wob=0.):
        """many of one shape: M (n,3,3) turns (columns: own x, y, z), at (n,3), half (n,3) half sizes, col (n,3)"""
        V, N, F = shape; at = np.atleast_2d(np.asarray(at, float)); n = len(at); M = np.broadcast_to(M, (n, 3, 3)); half = np.broadcast_to(half, (n, 3)); col = np.broadcast_to(col, (n, np.asarray(col).shape[-1]))
        L = V[None] * half[:, None]
        if wob: key = np.round(V * 97).astype(int); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1); L = L + (R.rand(n, inv.max() + 1, 3)[:, inv] - .5) * wob * half.min(1)[:, None, None]
        W = np.einsum('nij,nkj->nki', M, L) + at[:, None]; Q = unit(np.einsum('nij,nkj->nki', M, N[None] / half[:, None])); ax = np.abs(N).argmax(1)
        off = R.rand(n, 1, 2) * 7; long = half.argmax(1); U = np.zeros((n, len(V), 2))      # u runs along the longest side: the grain of wood
        for k in range(3):
            w = long == k; o = [(k + 1) % 3, (k + 2) % 3]
            if w.any(): U[w, :, 0] = L[w][:, :, k]; U[w, :, 1] = np.where(ax[None] == o[0], L[w][:, :, o[1]], L[w][:, :, o[0]]); e = ax == k; U[w][:, e, 0]; t = U[w]; t[:, e, 0] = L[w][:, e][:, :, o[1]] * .3; U[w] = t
        U += off; F2 = (F[None] + (np.arange(n) * len(V))[:, None, None]).reshape(-1, 3); s.add(stuff, W.reshape(-1, 3), Q.reshape(-1, 3), F2, np.repeat(col, len(V), 0), U.reshape(-1, 2))
    def box(s, stuff, at, half, col, M=None): s.stamp(stuff, BOX, np.eye(3) if M is None else M, at, half, col)
    def beam(s, stuff, a, b, w, h, col, up=(0, 0, 1), shape=BOX, wob=0.):
        """from a to b (one or many)"""
        a, b = np.atleast_2d(np.asarray(a, float)), np.atleast_2d(np.asarray(b, float)); x = b - a; l = np.linalg.norm(x, axis=1); x = unit(x); u = np.broadcast_to(np.asarray(up, float), x.shape); y = np.cross(u, x); y = np.where(np.linalg.norm(y, axis=1, keepdims=True) < 1e-3, np.cross(np.broadcast_to([0., 1, 0], x.shape), x), y); y = unit(y); z = np.cross(x, y)
        s.stamp(stuff, shape, np.stack([x, y, z], -1), (a + b) / 2, np.stack([l / 2, np.full(len(l), w / 2), np.full(len(l), h / 2)], 1), col, wob)
    def tube(s, stuff, pts, rad, col, n=8, tint=None):
        pts, rad = np.asarray(pts, float), np.asarray(rad, float); t = unit(np.gradient(pts, axis=0)); a = np.cross(t, [.31, .95, .12]); a = unit(a); b = np.cross(t, a); w = np.linspace(0, 2 * np.pi, n + 1); ring = np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * b[:, None]
        V = (pts[:, None] + ring * rad[:, None, None]).reshape(-1, 3); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]); U = np.stack([np.repeat(L, n + 1), np.tile(w, len(pts)) * np.repeat(np.maximum(rad, .03), n + 1)], 1)
        i, j = np.meshgrid(np.arange(len(pts) - 1), np.arange(n), indexing='ij'); q = (i * (n + 1) + j).ravel(); F = np.concatenate([np.stack([q, q + 1, q + n + 2], 1), np.stack([q, q + n + 2, q + n + 1], 1)]); s.add(stuff, V, ring.reshape(-1, 3), F, col, U)
    def tris(s, stuff, V, F, col, U=None, smooth=False):
        V = np.asarray(V, float); F = np.asarray(F); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if smooth: N = np.zeros_like(V); [np.add.at(N, F[:, k], n) for k in range(3)]; N = unit(N)
        else: V = V[F.ravel()]; col = np.asarray(col)[F.ravel()] if np.ndim(col) == 2 and len(col) > 1 else col; U = None if U is None else np.asarray(U)[F.ravel()]; N = np.repeat(unit(n), 3, 0); F = np.arange(len(V)).reshape(-1, 3)
        s.add(stuff, V, N, F, col, V[:, :2] if U is None else np.asarray(U))
    def join(s, o, M=np.eye(3), at=(0, 0, 0)):
        for k, l in o.p.items(): s.p.setdefault(k, []).extend([(v @ M.T.astype('f4') + np.asarray(at, 'f4'), n @ M.T.astype('f4'), f, c, u) for v, n, f, c, u in l])
        return s
    def parts(s):
        for k, l in sorted(s.p.items()):
            off = np.cumsum([0] + [len(q[0]) for q in l[:-1]]); yield k, np.concatenate([q[0] for q in l]), np.concatenate([q[1] for q in l]), np.concatenate([q[2] + o for q, o in zip(l, off)]), np.clip(np.concatenate([q[3] for q in l]), 0, 1), np.concatenate([q[4] for q in l])
    def count(s): return sum(len(q[2]) for l in s.p.values() for q in l)
    def glb(s, path, name):
        blob = bytearray(); views, acc, prims, mats = [], [], [], []
        def put(a, comp, typ, target, **more): b = a.tobytes(); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), target=target)); acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=a.size if typ == 'SCALAR' else len(a), type=typ, **more)); blob.extend(b + b'\0' * (-len(b) % 4)); return len(acc) - 1
        for k, V, N, F, C, U in s.parts():
            y = lambda q: np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1).astype('<f4'); v = y(V); mats.append(dict(name=k))
            a = dict(POSITION=put(v, 5126, 'VEC3', 34962, min=v.min(0).tolist(), max=v.max(0).tolist()), NORMAL=put(y(unit(N)), 5126, 'VEC3', 34962), TEXCOORD_0=put(U.astype('<f4'), 5126, 'VEC2', 34962), COLOR_0=put(np.round(C * 255).astype('u1'), 5121, 'VEC4', 34962, normalized=True)); prims.append(dict(attributes=a, indices=put(F.astype('<u4').ravel(), 5125, 'SCALAR', 34963), material=len(mats) - 1))
        j = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=name)], meshes=[dict(name=name, primitives=prims)], materials=mats, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])).encode(); j += b' ' * (-len(j) % 4)
        open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob))

_g = R.rand(64, 64, 64)
def noise(p):
    p = np.asarray(p, float); i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + _g[(i[..., 0] + a) % 64, (i[..., 1] + b) % 64, (i[..., 2] + c) % 64] * np.where(a, f[..., 0], 1 - f[..., 0]) * np.where(b, f[..., 1], 1 - f[..., 1]) * np.where(c, f[..., 2], 1 - f[..., 2])
    return o
def fbm(p, n=4): p = np.asarray(p, float); return sum(noise(p * 2 ** k + 13.7 * k) * .5 ** (k + 1) for k in range(n)) / (1 - .5 ** n)
def f2(x, y, k=1., o=0.): return fbm(np.stack([np.asarray(x) * k + o, np.asarray(y) * k + o, np.full(np.shape(x), o + .5)], -1))
def near(p, line):      # how far from a line of points
    p = np.asarray(p, float); d = np.full(len(p), 1e9); line = np.asarray(line, float)
    for a, b in zip(line[:-1], line[1:]): t = np.clip(((p - a) @ (b - a)) / max((b - a) @ (b - a), 1e-9), 0, 1); d = np.minimum(d, np.linalg.norm(p - a - t[:, None] * (b - a), axis=1))
    return d
