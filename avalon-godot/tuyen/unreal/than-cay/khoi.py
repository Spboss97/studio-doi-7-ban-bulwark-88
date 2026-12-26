"""Clay for the old one of the forest: tapered strands melted into one volume, a skin taken off it, and the grain cut along every strand.
Units: 1 = 100 pixels of the pictures the owner gave; x to the creature's left (right in the picture), y backwards (Blender's -y is the front), z up."""
import numpy as np, numba as nb
from skimage import measure
RNG = np.random.default_rng(7)
def cat(P, m):      # a smooth way through the points, evenly walked
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]; a, b, c, d = Q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    o = np.vstack(o + [P[-1:]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o[:, :3], axis=0), axis=1))]; u = np.linspace(0, s[-1], m); return np.stack([np.interp(u, s, o[:, k]) for k in range(o.shape[1])], 1)
def frames(C, up=(0, -1, 0)):
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; A = np.zeros_like(C); a = np.array(up, float)
    for i in range(len(C)): a = a - T[i] * (a @ T[i]); a /= np.linalg.norm(a) + 1e-9; A[i] = a
    return T, A, np.cross(T, A)
class Clay:
    def __init__(s): s.a, s.b, s.ra, s.rb, s.n, s.s0, s.kind, s.sid = [], [], [], [], [], [], [], []; s.count = 0; s.tag = ''; s.tags = []
    def strand(s, P, R, kind=0):      # kind 0 rope with grain, 1 smooth, 2 heart (under the ropes)
        P = np.asarray(P, float); R = np.broadcast_to(np.asarray(R, float), len(P)); _, A, _ = frames(P); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        s.a.append(P[:-1]); s.b.append(P[1:]); s.ra.append(R[:-1]); s.rb.append(R[1:]); s.n.append(A[:-1]); s.s0.append(l[:-1]); s.kind.append(np.full(len(P) - 1, kind)); s.sid.append(np.full(len(P) - 1, s.count)); s.count += 1; s.tags.append(s.tag)
    def bundle(s, P, n, rs, twist=.6, weave=.10, heart=.86, m=0, ends=(.55, .55), part=(0, 1), up=(0, -1, 0), loose=0.):
        """P rows: x y z, half width across, half depth; n ropes of radius rs wound around"""
        P = np.asarray(P, float); L = np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1).sum(); m = m or int(np.clip(L / .07, 14, 90)); Q = cat(P, m); C, W, D = Q[:, :3], Q[:, 3], Q[:, 4]; T, A, B = frames(C, up); t = np.linspace(0, 1, m)
        if heart:
            r = np.minimum(W, D) * heart
            for k in ((0,) if abs(W / D - 1).max() < .2 else (-1, -.5, 0, .5, 1)): s.strand(C + B * ((W * heart - r) * k)[:, None] + A * ((D * heart - r) * k)[:, None], r, 2)
        for i in range(n):
            f0 = RNG.uniform(0, part[0]) if part[0] else 0; f1 = 1 - (RNG.uniform(0, 1 - part[1]) if part[1] < 1 else 0); w = (t >= f0) & (t <= f1)
            if w.sum() < 5: continue
            th = 2 * np.pi * (i + RNG.uniform(-.3, .3)) / n + twist * t * (1 if RNG.random() < .8 else -.7) + .16 * np.sin(t * RNG.uniform(4, 9) + RNG.uniform(0, 6)); f = .93 + weave * np.sin(t * RNG.uniform(5, 11) + RNG.uniform(0, 6)) + loose * RNG.uniform(0, 1)
            q = C + B * (np.cos(th) * (W * f - rs * .5))[:, None] + A * (np.sin(th) * (D * f - rs * .5))[:, None]; e = np.interp(t, [0, .14, .86, 1], [ends[0], 1, 1, ends[1]]); s.strand(q[w], rs * RNG.uniform(.65, 1.35) * e[w] * (1 + .14 * np.sin(t[w] * 13 + i)), 0)
    def arrays(s): return [np.concatenate(x) for x in (s.a, s.b, s.ra, s.rb, s.n, s.s0, s.kind, s.sid)]
@nb.njit(parallel=True, fastmath=True, cache=True)
def splat(D, I, o, h, a, b, ra, rb, kk, sid):
    nx, ny, nz = D.shape; parts = 24; mar = 3.5 * h
    for p in nb.prange(parts):
        x0, x1 = nx * p // parts, nx * (p + 1) // parts
        for i in range(len(ra)):
            r = max(ra[i], rb[i]) + mar; lo0 = max(x0, int((min(a[i, 0], b[i, 0]) - r - o[0]) / h)); hi0 = min(x1, int((max(a[i, 0], b[i, 0]) + r - o[0]) / h) + 2)
            if lo0 >= hi0: continue
            lo1 = max(0, int((min(a[i, 1], b[i, 1]) - r - o[1]) / h)); hi1 = min(ny, int((max(a[i, 1], b[i, 1]) + r - o[1]) / h) + 2); lo2 = max(0, int((min(a[i, 2], b[i, 2]) - r - o[2]) / h)); hi2 = min(nz, int((max(a[i, 2], b[i, 2]) + r - o[2]) / h) + 2)
            u0, u1, u2 = b[i, 0] - a[i, 0], b[i, 1] - a[i, 1], b[i, 2] - a[i, 2]; uu = u0 * u0 + u1 * u1 + u2 * u2 + 1e-12
            for x in range(lo0, hi0):
                q0 = o[0] + x * h - a[i, 0]
                for y in range(lo1, hi1):
                    q1 = o[1] + y * h - a[i, 1]
                    for z in range(lo2, hi2):
                        q2 = o[2] + z * h - a[i, 2]; t = min(1., max(0., (q0 * u0 + q1 * u1 + q2 * u2) / uu)); e0, e1, e2 = q0 - t * u0, q1 - t * u1, q2 - t * u2; d = np.sqrt(e0 * e0 + e1 * e1 + e2 * e2) - ra[i] - t * (rb[i] - ra[i]); v = D[x, y, z]
                        same = I[x, y, z] >= 0 and sid[I[x, y, z]] == sid[i]
                        if d < v: I[x, y, z] = i
                        if same: D[x, y, z] = min(d, v); continue
                        g = max(kk - abs(d - v), 0.) / kk; D[x, y, z] = min(d, v) - g * g * kk * .25
@nb.njit(fastmath=True, cache=True)
def _h(x, y, z): 
    n = (x * 374761393 + y * 668265263 + z * 2147483647) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.
@nb.njit(parallel=True, fastmath=True, cache=True)
def noise(P):
    o = np.empty(len(P), np.float32)
    for i in nb.prange(len(P)):
        x, y, z = P[i, 0], P[i, 1], P[i, 2]; X, Y, Z = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); x -= X; y -= Y; z -= Z; x = x * x * (3 - 2 * x); y = y * y * (3 - 2 * y); z = z * z * (3 - 2 * z); r = 0.
        for a in range(2):
            for b in range(2):
                for c in range(2): r += _h(X + a, Y + b, Z + c) * (x if a else 1 - x) * (y if b else 1 - y) * (z if c else 1 - z)
        o[i] = r
    return o
def normals(v, f):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.stack([sum(np.bincount(f[:, k], fn[:, c], len(v)) for k in range(3)) for c in range(3)], 1); return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
def skin(clay, h, k=.014, cut=None):
    """the skin of the clay: points, faces, and for each point its strand, way along it, way around it, kind"""
    a, b, ra, rb, n, s0, kind, sid = clay.arrays(); r = np.maximum(ra, rb).max(); lo = np.minimum(a, b).min(0) - r - 5 * h; hi = np.maximum(a, b).max(0) + r + 5 * h; shape = np.ceil((hi - lo) / h).astype(int) + 1; D = np.full(shape, 3 * h, np.float32); I = np.full(shape, -1, np.int32); splat(D, I, lo, h, a, b, ra, rb, k, sid)
    if cut is not None: cut(D, lo, h)
    D[~np.isfinite(D)] = 3 * h; v, f, _, _ = measure.marching_cubes(D, 0., method='lorensen', allow_degenerate=False); q = np.round(v).astype(int); i = I[tuple(q.T)]; bad = i < 0; i[bad] = 0; v = v * h + lo; f = f[:, ::-1]
    w = normals(v, f); c = v.mean(0)
    if (w * (v - c)).sum() < 0: f = f[:, ::-1]
    e = b - a; t = np.clip(((v - a[i]) * e[i]).sum(1) / ((e[i] ** 2).sum(1) + 1e-12), 0, 1); p = v - a[i] - e[i] * t[:, None]; L = np.linalg.norm(e, axis=1); T = e / (L[:, None] + 1e-9); B = np.cross(T, n)
    # hollows: how much clay lies around the point, near and far
    from scipy.ndimage import uniform_filter, map_coordinates
    full = np.clip(.5 - D / (2 * h), 0, 1).astype(np.float32); g = (v - lo) / h; hol = []
    for w_ in (.09, .34): z = full; [z := uniform_filter(z, max(3, int(w_ / h)) | 1) for _ in range(2)]; hol.append(map_coordinates(z, g.T, order=1))
    return dict(v=v, f=f, sid=sid[i], along=s0[i] + t * L[i], ca=(p * n[i]).sum(1), cb=(p * B[i]).sum(1), kind=np.where(bad, 2, kind[i]), near=hol[0], far=hol[1])
def grain(m, amp=1.):
    """cut the fibres; keeps height (for the colour) in m['h']"""
    v, f = m['v'], m['f']; n = normals(v, f); o = (m['sid'] * 7.31) % 97; a, x, y = m['along'], m['ca'], m['cb']; core = m['kind'] == 2; x = np.where(core, v[:, 0], x); y = np.where(core, v[:, 1], y); a = np.where(core, v[:, 2], a); warp = noise(np.stack([a * 1.6 + o, x * 3, y * 3], 1)) * .16
    def lay(w, L): return noise(np.stack([(x + warp) / w + o, (y + warp * .7) / w + o * 1.7, a / L + o], 1))
    g1, g2, g3 = lay(.075, .85), lay(.036, .5), lay(.13, 1.3); rid = lambda g: 1 - np.abs(2 * g - 1); H = .55 * rid(g1) ** 1.5 + .25 * rid(g2) + .35 * g3; knot = noise(v * 2.2 + 31); amp_ = np.choose(m['kind'], [1., .12, 1., .8]) * amp
    for _ in range(2): H = .4 * H + .6 * sum(np.bincount(f[:, k], H[f[:, (k + 1) % 3]] + H[f[:, (k + 2) % 3]], len(v)) for k in range(3)) / (2 * np.maximum(np.bincount(f.ravel(), minlength=len(v)), 1))      # no lone pits
    seam = np.zeros(len(v)); d = (m['sid'][f] != m['sid'][f[:, [1, 2, 0]]]).any(1); seam[f[d].ravel()] = 1; deg = np.maximum(np.bincount(f.ravel(), minlength=len(v)), 1)
    for _ in range(2): seam = np.maximum(seam * .8, sum(np.bincount(f[:, k], seam[f].mean(1), len(v)) for k in range(3)) / deg)
    m['seam'] = seam.astype(np.float32); amp_ = amp_ * (1 - np.clip(seam, 0, 1)); m['h'] = H.astype(np.float32); m['v'] = v + n * ((H - .62) * .062 * amp_ + (knot - .5) * .03 * amp_)[:, None]; m['n'] = normals(m['v'], f); return m
