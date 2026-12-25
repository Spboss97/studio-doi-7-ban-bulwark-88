"""What do.py sews with: a solid field round the body, cuts along a line, cloth that falls (Blender's cloth), bands laid on what is worn."""
import hashlib, os, pickle, sys
import numpy as np, bpy
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, map_coordinates
from skimage.measure import marching_cubes
from mathutils.bvhtree import BVHTree
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9); smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
TALL = 1.84 / 1.80      # sewn at 1.80 m, packed at 1.84 m (73.6 kg becomes 78.6 kg)
LO = np.array([-.64, -.34, -.04]); CELL = .006; SHAPE = np.array([214, 114, 318]); AX = [LO[i] + np.arange(SHAPE[i]) * CELL for i in range(3)]
def kept(fn):      # what was reckoned once from the same things is taken from the shelf
    def g(*a, **k):
        h = hashlib.md5(fn.__name__.encode()); [h.update(np.ascontiguousarray(q).tobytes() if isinstance(q, np.ndarray) else repr(q).encode() if not isinstance(q, (list, tuple)) else b''.join(np.ascontiguousarray(x).tobytes() for p in q for x in p)) for q in a]; h.update(repr(sorted(k.items())).encode()); p = '%s/kho/%s.npy' % (sys.argv[1], h.hexdigest()); os.makedirs(os.path.dirname(p), exist_ok=True)
        if os.path.exists(p): return np.load(p)
        r = fn(*a, **k); np.save(p, r); return r
    return g
class Field:      # how far from the skin of a part of the body, negative within
    def __init__(s, V, N, I): s.d = field(V, N, I)
@kept
def field(V, N, I):
    class s: pass
    if 1:
        t = V[I]; n = N[I]; w = np.array([[1, 0, 0], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3] * 3, [0, 1, 0], [0, 0, 1], [.66, .17, .17], [.17, .66, .17], [.17, .17, .66]]); p = np.einsum('kj,tjc->tkc', w, t).reshape(-1, 3); m = unit(np.einsum('kj,tjc->tkc', w, n).reshape(-1, 3)); tr = cKDTree(p); g = np.stack(np.meshgrid(*AX, indexing='ij'), -1).reshape(-1, 3); d, k = tr.query(g, k=3, workers=4, distance_upper_bound=.14)
        ok = np.isfinite(d[:, 2]); s.d = np.full(len(g), .14); q = g[ok][:, None] - p[k[ok]]; dot = (q * m[k[ok]]).sum(2).mean(1); s.d[ok] = np.where(d[ok, 0] < .012, np.sign(dot) * np.minimum(np.abs(dot), d[ok, 0]), np.sign(dot) * d[ok, 0]); return gaussian_filter(s.d.reshape(SHAPE), .8).astype('f4')
def soft(d, r): return gaussian_filter(d, r / CELL)
def at(d, p): return map_coordinates(d, ((np.asarray(p) - LO) / CELL).T, order=1, mode='nearest')
def skin_of(d, level=0.): v, f, _, _ = marching_cubes(d, level); return v * CELL + LO, f[:, ::-1] if False else f
def clip(V, F, f):      # keeps what has f < 0, cuts the triangles on the line itself
    s = f < 0; k = s[F].sum(1); out = [F[k == 3]]; V = list(V); new = {}
    def mid(a, b):
        q = (min(a, b), max(a, b))
        if q not in new: t = f[q[0]] / (f[q[0]] - f[q[1]]); new[q] = len(V); V.append(np.asarray(V[q[0]]) * (1 - t) + np.asarray(V[q[1]]) * t)
        return new[q]
    ex = []
    for t in F[(k == 1) | (k == 2)]:
        i = next(i for i in range(3) if s[t[i]] == (s[t].sum() == 1)); a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; p, q = mid(a, b), mid(a, c)
        if s[a]: ex.append([a, p, q])
        else: ex += [[p, b, c], [p, c, q]]
    F = np.concatenate(out + [np.array(ex, int).reshape(-1, 3)]); V = np.array(V); u, i = np.unique(F, return_inverse=True); return V[u], i.reshape(-1, 3)
def cut(V, F, *fs):
    for f in fs: V, F = clip(V, F, f(V))
    return V, F
def islands(V, F, least=200):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n = len(V); e = np.r_[F[:, :2], F[:, 1:]]; _, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n))); c = np.bincount(l); F = F[c[l[F[:, 0]]] >= least]; u, i = np.unique(F, return_inverse=True); return V[u], i.reshape(-1, 3)
def obj(V, F, name='o'): m = bpy.data.meshes.new(name); m.from_pydata(np.asarray(V).tolist(), [], [list(map(int, f)) for f in F]); m.update(); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o
def back(o):
    m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.calc_loop_triangles(); return np.array([v.co for v in m.vertices]), np.array([t.vertices for t in m.loop_triangles])
def finish(V, F, thick=0., sub=0, smoothing=0, out=1.):      # evens, thickens (outwards from the inside), rounds
    o = obj(V, F)
    if smoothing: q = o.modifiers.new('s', 'SMOOTH'); q.factor = .5; q.iterations = smoothing
    if thick: q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = thick; q.offset = out; q.use_even_offset = False; q.use_rim = True
    if sub: q = o.modifiers.new('u', 'SUBSURF'); q.levels = q.render_levels = sub
    r = back(o); bpy.data.objects.remove(o); return r
def tube_grid(P, X, Y, R, closed=True):      # P: ring centres, X Y: their axes, R(i, angles) -> radius. quads
    n = R.shape[1]; w = np.linspace(0, 2 * np.pi, n, endpoint=not closed); V = P[:, None] + (X[:, None] * np.cos(w)[None, :, None] + Y[:, None] * np.sin(w)[None, :, None]) * R[..., None]; m = len(P); F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n if closed else n - 1)]; return V.reshape(-1, 3), np.array(F)
@kept
def fall(V, F, pin, hits, frames=45, grow=0., stiff=15., bend=.5, mass=.3, gravity=1., thick=.003, own=True, damp=5.):
    """cloth let fall; pin 0..1 holds each point where it is; hits: what it lies on"""
    sc = bpy.context.scene; o = obj(V, F, 'cloth'); g = o.vertex_groups.new(name='pin')
    for i, p in enumerate(pin):
        if p > 0: g.add([i], float(p), 'REPLACE')
    cs = []
    for v, f in hits:
        c = obj(v, f, 'hit'); c.modifiers.new('c', 'COLLISION'); c.collision.thickness_outer = thick; c.collision.thickness_inner = .02; c.collision.cloth_friction = 12; c.collision.damping = .5; cs.append(c)
    q = o.modifiers.new('cloth', 'CLOTH'); s = q.settings; s.quality = 8; s.mass = mass; s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = stiff * .4; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = damp; s.air_damping = 1.5; s.vertex_group_mass = 'pin'; s.effector_weights.gravity = gravity; s.shrink_min = -grow
    q.collision_settings.use_collision = True; q.collision_settings.distance_min = thick; q.collision_settings.collision_quality = 3; q.collision_settings.use_self_collision = own; q.collision_settings.self_distance_min = .003; q.point_cache.frame_start = 1; q.point_cache.frame_end = frames; sc.frame_start = 1; sc.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); r = np.array([v.co for v in e.vertices]); [bpy.data.objects.remove(c) for c in cs]; bpy.data.objects.remove(o); return r
def bvh(ms): V = np.concatenate([m[0] for m in ms]); o = np.cumsum([0] + [len(m[0]) for m in ms]); return BVHTree.FromPolygons(V.tolist(), [list(map(int, f)) for m, k in zip(ms, o) for f in m[1] + k])
def round_(tree, c, X, Y, n=160, a0=0., a1=2 * np.pi, far=.6, r0=None):      # a line round the body in the plane of X, Y: seen from outside
    w = np.linspace(a0, a1, n, endpoint=abs(a1 - a0 - 2 * np.pi) > 1e-6); P, N = [], []
    for a in w:
        d = X * np.cos(a) + Y * np.sin(a); h = tree.ray_cast((c + d * far).tolist(), (-d).tolist(), far)
        P.append(np.array(h[0]) if h[0] else c + d * (r0 or .1)); N.append(np.array(h[1]) if h[0] else d)
    P, N = np.array(P), np.array(N); N *= np.sign((N * (P - c)).sum(1, keepdims=True) + 1e-9); return P, N
def even(P, N, closed, s=2.):
    m = 'wrap' if closed else 'nearest'; r = np.linalg.norm(P - P.mean(0), axis=1); return gaussian_filter(P, (s, 0), mode=m) * 1., unit(gaussian_filter(N, (s * 2, 0), mode=m))
def band(P, N, width, thick, closed=True, lift=.0015, taper=0., ridge=.0):      # a strap along the points, lying flat on N
    n = len(P); T = unit((np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)); N = unit(N - T * (N * T).sum(1, keepdims=True)); B = np.cross(T, N); w = np.full(n, width / 2.)
    if taper: w *= np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 3., taper, 1)
    c = [(-1, 0), (-1, .75), (-.86, 1), (0, 1 + ridge), (.86, 1), (1, .75), (1, 0)]; V = np.stack([P + B * (w * a)[:, None] + N * (lift + thick * h) for a, h in c], 1); k = len(c); F = [[i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j] for i in range(n if closed else n - 1) for j in range(k - 1)]
    if not closed: F += [[0, 1, 2, 3], [0, 3, 4, 5], [0, 5, 6, 6][:3]] + [[(n - 1) * k + q for q in f] for f in ([3, 2, 1, 0], [5, 4, 3, 0], [6, 5, 0])]
    return V.reshape(-1, 3), tri(F)
def tri(F): return np.array([[f[0], f[i], f[i + 1]] for f in F for i in range(1, len(f) - 1)])
def rod(P, r, n=8, closed=False): P = np.asarray(P, float); T = unit((np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)); u = np.array([0, 0, 1.]) if abs(T[0, 2]) < .8 else np.array([1., 0, 0]); X = unit(np.cross(T, u)); Y = np.cross(T, X); V, F = tube_grid(P, X, Y, np.broadcast_to(np.asarray(r, float).reshape(-1, 1), (len(P), n))); m = len(P); F = F.tolist() + ([[(m - 1) * n + j, (m - 1) * n + (j + 1) % n, (j + 1) % n, j] for j in range(n)] if closed else []); return V, tri(F)
def thin(m, ratio):      # fewer triangles, for what is only lain upon
    o = obj(*m); q = o.modifiers.new('d', 'DECIMATE'); q.ratio = ratio; r = back(o); bpy.data.objects.remove(o); return r
def join(ms): o = np.cumsum([0] + [len(m[0]) for m in ms]); return np.concatenate([m[0] for m in ms]), np.concatenate([m[1] + k for m, k in zip(ms, o)])
def frame(n, up=(0, 0, 1.)): n = unit(np.asarray(n, float)); x = unit(np.cross(up, n)); return np.stack([x, np.cross(n, x), n], 1)      # x along, y up, z out
def buckle(p, n, w, h, up=(0, 0, 1.)):      # a frame with rounded corners and its pin
    a = np.linspace(0, 2 * np.pi, 33)[:-1]; c, s = np.cos(a), np.sin(a); q = np.c_[np.sign(c) * np.abs(c) ** .5 * w / 2, np.sign(s) * np.abs(s) ** .5 * h / 2, np.zeros(32)]; M = frame(n, up); return join([rod(p + q @ M.T, w * .06, 8, True), rod(p + np.array([[-w * .5, 0, .002], [0, 0, .004], [w * .53, 0, .003]]) @ M.T, w * .045, 6)])
def stud(p, n, r): M = frame(n); V, F = tube_grid(p + np.array([[0, 0, -.001], [0, 0, r * .3], [0, 0, r * .55], [0, 0, r * .62]]) @ M.T, np.tile(M[:, 0], (4, 1)), np.tile(M[:, 1], (4, 1)), np.tile(np.array([[1.], [.9], [.5], [.02]]) * r, (1, 10))); return V, tri(F)
def box(c, M, half, r=.35, n=7):      # a rounded block
    g = np.linspace(-1, 1, n); V, F = [], []
    for ax in range(3):
        for s in (-1, 1):
            o = len(V); u, v = (ax + 1) % 3, (ax + 2) % 3
            for a in g:
                for b in g: q = np.zeros(3); q[ax], q[u], q[v] = s, a, b; m = np.clip(q, -1 + r, 1 - r); V.append(m + unit(q - m) * r)
            F += [[o + i * n + j, o + (i + 1) * n + j, o + (i + 1) * n + j + 1, o + i * n + j + 1][::s] for i in range(n - 1) for j in range(n - 1)]
    return c + (np.array(V) * half) @ M.T, tri(F)
