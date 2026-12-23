"""The sculptor: soft bodies made of clay (distance fields), and hard or thin things made of tubes, sheets, boxes.
Everything becomes a Part: points, faces, normals, a detail colour, the stuff it is made of and its colour slot."""
import os, math, numpy as np
from scipy import ndimage
from skimage import measure
import fast_simplification

CLOTH, LEATHER, METAL, WOOD, SKIN, HAIR, EYE, BONE, STONE, GLOW, FEATHER, HIDE, GHOST, FLAME = range(14)
A = lambda *q: np.array(q, dtype=np.float64)


_cross = np.cross


def cross(a, b, **kw):
    """np.cross, three times as fast for what is asked here most: two arrows, or rows of them."""
    a, b = np.asarray(a), np.asarray(b)
    if kw or a.shape[-1:] != (3,) or b.shape[-1:] != (3,): return _cross(a, b, **kw)
    if a.ndim == b.ndim == 1: (x, y, z), (u, v, w) = a.tolist(), b.tolist(); return np.array([y * w - z * v, z * u - x * w, x * v - y * u])
    x, y, z = a[..., 0], a[..., 1], a[..., 2]; u, v, w = b[..., 0], b[..., 1], b[..., 2]; return np.stack([y * w - z * v, z * u - x * w, x * v - y * u], -1)


np.cross = cross


def unit(v, axis=-1):
    v = np.asarray(v, float)
    if v.ndim == 1: return v / max(math.sqrt(v @ v), 1e-9)
    return v / np.maximum(np.linalg.norm(v, axis=axis, keepdims=True), 1e-9)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def rot(axis, ang):
    x, y, z = unit(A(*axis)); c, s = np.cos(ang), np.sin(ang); C = 1 - c
    return np.array([[c + x*x*C, x*y*C - z*s, x*z*C + y*s], [y*x*C + z*s, c + y*y*C, y*z*C - x*s], [z*x*C - y*s, z*y*C + x*s, c + z*z*C]])


def frame(z, up=(0, 1, 0)):
    """A turn whose third column looks along z."""
    z = unit(A(*z)); up = A(*up)
    if abs(z @ unit(up)) > .98: up = A(1, 0, 0) if abs(z[0]) < .9 else A(0, 0, 1)
    x = unit(np.cross(up, z)); return np.stack([x, np.cross(z, x), z], 1)


def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


# ---- noise: a small lattice of random numbers, read smoothly
_R = np.random.default_rng(7).random((32, 32, 32)).astype(np.float32)


def noise(p, f=1.0):
    q = np.asarray(p, np.float32) * f % 32
    return ndimage.map_coordinates(_R, [q[..., 0], q[..., 1], q[..., 2]], order=1, mode='grid-wrap')


def fbm(p, f=1.0, n=3):
    s = a = 0.; w = 1.
    for i in range(n): s = s + w * noise(np.asarray(p) + 3.7 * i, f * 2 ** i); a += w; w *= .5
    return s / a


class Part:
    def __init__(s, v, f, n=None, col=None, uv=None, stuff=CLOTH, slot=0, glow=0., edge=None, bind=None, two=False):
        s.v = np.asarray(v, float); s.f = np.asarray(f, int); N = len(s.v); s.n = unit(n) if n is not None else normals(s.v, s.f)
        s.col = np.broadcast_to(np.asarray(col if col is not None else (1, 1, 1), float), (N, 3)).copy(); s.uv = np.zeros((N, 2)) if uv is None else np.asarray(uv, float)
        s.stuff = np.full(N, stuff); s.slot = np.full(N, slot); s.glow = np.broadcast_to(np.asarray(glow, float), (N,)).copy(); s.edge = np.zeros(N) if edge is None else np.broadcast_to(np.asarray(edge, float), (N,)).copy(); s.bind = bind; s.w = None; s.group = np.zeros(N, int)      # group: what may be taken off (hair under a helmet, the old coat under a new one)

    def map(s, R=None, t=(0, 0, 0), scale=1.):
        s.v = s.v * scale
        if R is not None: s.v = s.v @ R.T; s.n = unit(s.n @ R.T)
        s.v = s.v + A(*t); return s

    def flip(s):
        s.v = s.v * [-1, 1, 1]; s.n = s.n * [-1, 1, 1]; s.f = s.f[:, ::-1]; return s

    def copy(s):
        import copy; return copy.deepcopy(s)

    def tint(s, fn): s.col = np.clip(fn(s.v, s.col), 0, 1); return s


def join(parts):
    parts = [p for p in parts if len(p.v)]; o = parts[0].copy(); k = 0; f = []
    for p in parts: f.append(p.f + k); k += len(p.v)
    for a in ('v', 'n', 'col', 'uv', 'stuff', 'slot', 'glow', 'edge', 'group'): setattr(o, a, np.concatenate([getattr(p, a) for p in parts]))
    o.f = np.concatenate(f); return o


def normals(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; fn = np.cross(b - a, c - a); n = np.zeros_like(v)
    for i in range(3): np.add.at(n, f[:, i], fn)
    return unit(n)


# ---- clay
ROUGH = float(os.environ.get('THO', '1'))      # THO=2.4: a rough body made quickly, when only its moves are wanted (nan/thay.gd)


class Clay:
    def __init__(s, lo, hi, res=.008):
        res = res * ROUGH; s.lo = A(*lo); s.res = res; s.n = np.ceil((A(*hi) - s.lo) / res).astype(int) + 1; s.d = np.full(s.n, .2, np.float32)
        s.ax = [np.float32(s.lo[i] + np.arange(s.n[i]) * res) for i in range(3)]

    def _box(s, lo, hi):
        a = np.clip(np.floor((np.asarray(lo) - s.lo) / s.res).astype(int), 0, s.n); b = np.clip(np.ceil((np.asarray(hi) - s.lo) / s.res).astype(int) + 1, 0, s.n); return tuple(slice(i, j) for i, j in zip(a, b))

    def grid(s, w=(slice(None),) * 3): return s.ax[0][w[0]][:, None, None], s.ax[1][w[1]][None, :, None], s.ax[2][w[2]][None, None, :]

    def put(s, fn, lo, hi, k=.02, op='+'):
        m = k + .03; w = s._box(np.minimum(lo, hi) - m, np.maximum(lo, hi) + m)
        if any(q.stop <= q.start for q in w): return s
        d = fn(*s.grid(w)).astype(np.float32); o = s.d[w]
        if op == '-': o = -o            # cut away: -min(-old, new)
        if op == '&': o = -o; d = -d    # keep only what both share
        r = np.minimum(o, d)
        if k > 0: h = np.maximum(k - np.abs(o - d), 0) / k; r = r - h * h * k * .25
        s.d[w] = -r if op in '-&' else r; return s

    def ball(s, c, r, k=.02, op='+', turn=None, sym=False):
        c = A(*c); r = np.broadcast_to(np.asarray(r, float), (3,)); T = np.eye(3) if turn is None else turn; R = r.max(); m = r.min()

        def fn(x, y, z):
            q = [x - c[0], y - c[1], z - c[2]]; p = [T[0, i] * q[0] + T[1, i] * q[1] + T[2, i] * q[2] for i in range(3)]
            a = np.sqrt(sum((p[i] / r[i]) ** 2 for i in range(3))); b = np.sqrt(sum((p[i] / r[i] ** 2) ** 2 for i in range(3))); return a * (a - 1) / np.maximum(b, 1e-6)
        s.put(fn, c - R, c + R, k, op)
        if sym:
            M = np.diag([-1., 1, 1]); s.ball(M @ c, r, k, op, M @ T @ M if turn is not None else None)
        return s

    def cone(s, a, b, ra, rb, k=.02, op='+', flat=(1, 1, 1), sym=False):
        """A round stick from a to b, thick ra to rb; flat squeezes it along the axes."""
        a, b = A(*a), A(*b); F = A(*flat); aa, bb = a / F, b / F; ab = bb - aa; L = max(ab @ ab, 1e-9); R = max(ra, rb)

        def fn(x, y, z):
            p = [x / F[0] - aa[0], y / F[1] - aa[1], z / F[2] - aa[2]]; t = np.clip((p[0] * ab[0] + p[1] * ab[1] + p[2] * ab[2]) / L, 0, 1)
            return (np.sqrt(sum((p[i] - ab[i] * t) ** 2 for i in range(3))) - (ra + (rb - ra) * t)) * F.min()
        s.put(fn, np.minimum(a, b) - R * F, np.maximum(a, b) + R * F, k, op)
        if sym: s.cone(a * [-1, 1, 1], b * [-1, 1, 1], ra, rb, k, op, flat)
        return s

    def path(s, pts, r, k=.02, op='+', sym=False, flat=(1, 1, 1)):
        for i in range(len(pts) - 1): s.cone(pts[i], pts[i + 1], r[i], r[i + 1], k, op, flat, sym)
        return s

    def loft(s, rows, k=.02, op='+', grow=0., pw=2.0):
        """A standing body: rows of (y, half width, half depth, middle z), joined smoothly."""
        P = np.asarray(rows, float); P = P[np.argsort(P[:, 0])]; from scipy.interpolate import PchipInterpolator as I
        y0, y1 = P[0, 0], P[-1, 0]; fx, fz, fc = (I(P[:, 0], P[:, i]) for i in (1, 2, 3)); m = P[:, 1:3].max() + grow; c = P[:, 3]

        def fn(x, y, z):
            t = np.clip(y, y0, y1); rx, rz = fx(t) + grow, fz(t) + grow; q = (np.abs(x / rx) ** pw + np.abs((z - fc(t)) / rz) ** pw) ** (1 / pw); side = (q - 1) * np.minimum(rx, rz) * np.where(q < 1, 1, .9); cap = np.maximum(y0 - y, y - y1) - grow * 0
            return np.where(cap > 0, np.sqrt(np.maximum(side, 0) ** 2 + cap ** 2), np.maximum(side, cap))
        s.put(fn, (-m, y0, c.min() - m), (m, y1, c.max() + m), k, op); return s

    def block(s, c, h, r=.01, k=.0, op='+', turn=None):
        c, h = A(*c), A(*h); T = np.eye(3) if turn is None else turn; R = np.linalg.norm(h)

        def fn(x, y, z):
            q = [x - c[0], y - c[1], z - c[2]]; p = [np.abs(T[0, i] * q[0] + T[1, i] * q[1] + T[2, i] * q[2]) - h[i] + r for i in range(3)]
            return np.sqrt(sum(np.maximum(e, 0) ** 2 for e in p)) + np.minimum(np.maximum(np.maximum(p[0], p[1]), p[2]), 0) - r
        return s.put(fn, c - R, c + R, k, op)

    def bend(s, fn, band=.035):
        """Moves the skin of the clay by fn(points), only where the skin is."""
        i = np.nonzero(np.abs(s.d) < band); p = np.stack([s.ax[a][i[a]] for a in range(3)], -1); s.d[i] += np.float32(fn(p)); return s

    def like(s): import copy; o = copy.copy(s); o.d = s.d.copy(); return o

    def at(s, p): p = (np.asarray(p, float) - s.lo) / s.res; return ndimage.map_coordinates(s.d, [p[..., i] for i in range(3)], order=1, mode='nearest')

    def slope(s, p):
        e = s.res; return unit(np.stack([s.at(p + d) - s.at(p - d) for d in np.eye(3) * e], -1))

    def onto(s, p, lift=0., steps=14):
        """Slides points along the slope until they lie on the skin."""
        p = np.array(p, float)
        for _ in range(steps): p = p - s.slope(p) * (s.at(p) - lift)[..., None] * .85
        return p

    def hit(s, p, d, lift=0., far=.6):
        """First skin met from p along d."""
        p = np.array(p, float); d = unit(d); t = np.zeros(p.shape[:-1])
        for _ in range(90): t = np.minimum(t + np.maximum(s.at(p + d * t[..., None]) - lift, 0) * .8 + 2e-5, far)
        return p + d * t[..., None]

    def part(s, tris=6000, **kw):
        d = ndimage.gaussian_filter(s.d, .55); d[[0, -1]] = d[:, [0, -1]] = .1; d[:, :, [0, -1]] = .1
        if ROUGH > 1 and not d.min() < 0 < d.max(): d[tuple(q // 2 for q in d.shape)] = -.1      # too thin for rough clay: a crumb in its place
        v, f, _, _ = measure.marching_cubes(d, 0.); f = f[:, ::-1]
        if len(f) > tris: v, f = fast_simplification.simplify(np.float32(v), np.int32(f), target_count=int(tris), agg=5)
        v = v * s.res + s.lo; o = s.d; s.d = ndimage.gaussian_filter(s.d, .8); n = s.slope(v); s.d = o
        g = normals(v, f)
        if (g * n).sum() < 0: f = f[:, ::-1]; g = -g
        n = np.where(((g * n).sum(1) < .2)[:, None], g, n); return wind(Part(v, f, n, **kw))


# ---- lines
def curve(pts, n=16):
    """n points on a smooth line through pts."""
    P = np.asarray(pts, float)
    if len(P) == 2: return P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]
    from scipy.interpolate import CubicSpline
    t = np.concatenate([[0], np.cumsum(np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=1), 1e-6) ** .5)]); return CubicSpline(t, P)(np.linspace(0, t[-1], n))


def spread(vals, n): vals = np.asarray(vals, float); return np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(vals)), c) for c in np.atleast_2d(vals.T)], -1).squeeze()


def tube(path, r, sides=8, ref=None, cap=True, n=None, shape=None, closed=False, flatn=False, **kw):
    """A tube along a path; r one thickness, a list, or (wide, thick) pairs measured along ref and across it."""
    P = curve(path, n) if n else np.asarray(path, float); m = len(P); r = np.asarray(r, float)
    if r.ndim == 0: r = np.full((m, 2), r)
    elif r.ndim == 1: r = np.repeat((spread(r, m) if len(r) != m else r)[:, None], 2, 1)
    elif len(r) != m: r = spread(r, m)
    T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else unit(np.gradient(P, axis=0)); x = None; X = []
    refs = np.asarray(ref, float) if ref is not None else None
    for i in range(m):
        if refs is not None and refs.ndim == 2: x = refs[i]
        elif x is None: x = refs if refs is not None else (A(1, 0, 0) if abs(T[i][0]) < .8 else A(0, 0, 1))
        x = unit(x - T[i] * (x @ T[i])); X.append(x)
    X = np.array(X); Y = np.cross(T, X); a = np.arange(sides + 1) / sides * 2 * np.pi; c, s = np.cos(a), np.sin(a)
    if shape is not None: q = np.array([shape(b) for b in a]); c, s = c * q, s * q
    v = P[:, None] + X[:, None] * (c[None, :, None] * r[:, 0][:, None, None]) + Y[:, None] * (s[None, :, None] * r[:, 1][:, None, None])
    if closed: v = np.concatenate([v, v[:1]]); m += 1
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([P, P[:1]]) if closed else P, axis=0), axis=1))]); g = 2 * np.pi * r.mean(1).max(); uv = np.stack(np.broadcast_arrays(L[:m, None], a[None] / 2 / np.pi * g), -1)
    du = np.gradient(v, axis=0); vv = np.concatenate([v[:, -2:-1], v, v[:, 1:2]], 1); dv = vv[:, 2:] - vv[:, :-2]; nn = np.cross(du, dv); cen = (np.concatenate([P, P[:1]]) if closed else P)[:, None]; o = v - cen; bad = np.linalg.norm(nn, axis=-1, keepdims=True) < 1e-12; nn = np.where(bad, o + 1e-9, nn); nn = unit(nn); nn = np.where((nn * o).sum(-1, keepdims=True) < 0, -nn, nn)
    i, j = np.meshgrid(np.arange(m - 1), np.arange(sides), indexing='ij'); k = (i * (sides + 1) + j).ravel(); w = sides + 1; f = np.concatenate([np.stack([k, k + 1, k + w], 1), np.stack([k + 1, k + w + 1, k + w], 1)])
    V, N, U = v.reshape(-1, 3), nn.reshape(-1, 3), uv.reshape(-1, 2)
    if cap and not closed:
        for e, d in ((0, -T[0]), (m - 1, T[-1])):
            if r[e].max() < .0015: continue
            b = len(V); V = np.concatenate([V, P[e][None], v[e]]); N = np.concatenate([N, np.tile(d, (sides + 2, 1))]); U = np.concatenate([U, np.zeros((1, 2)), np.stack([c, s], -1) * r[e]]); q = np.arange(sides); f = np.concatenate([f, np.stack([np.full(sides, b), b + 1 + q, b + 2 + q], 1)])
    if np.ndim(kw.get('edge')) == 1 and len(kw['edge']) < len(V): kw['edge'] = np.pad(kw['edge'], (0, len(V) - len(kw['edge'])), mode='edge')
    p = Part(V, f, N, uv=U, **kw); return wind(p)


def wind(p):
    """Turns every face so that it is seen from the side its normals look to (clockwise, as Godot wants)."""
    a, b, c = (p.v[p.f[:, i]] for i in range(3)); bad = (np.cross(b - a, c - a) * p.n[p.f].sum(1)).sum(1) > 0; p.f[bad] = p.f[bad][:, ::-1]; return p


def sheet(g, thick=.004, out=None, uvsize=(1, 1), hem=True, **kw):
    """A cloth from a grid of points (rows, columns, 3), with a back side and a rim. out: roughly where its face looks."""
    g = np.asarray(g, float); R, C = g.shape[:2]; du, dv = np.gradient(g, axis=0), np.gradient(g, axis=1); n = unit(np.cross(du, dv))
    if out is not None:
        o = np.asarray(out, float); o = np.broadcast_to(o, g.shape)
        if (n * o).sum() < 0: n = -n
    i, j = np.meshgrid(np.arange(R - 1), np.arange(C - 1), indexing='ij'); k = (i * C + j).ravel(); f = np.concatenate([np.stack([k, k + 1, k + C], 1), np.stack([k + 1, k + C + 1, k + C], 1)])
    u = np.stack(np.meshgrid(np.linspace(0, uvsize[0], R), np.linspace(0, uvsize[1], C), indexing='ij'), -1); V, N, U, F = [(g + n * thick / 2).reshape(-1, 3), (g - n * thick / 2).reshape(-1, 3)], [n.reshape(-1, 3), -n.reshape(-1, 3)], [u.reshape(-1, 2)] * 2, [f, f + R * C]
    if hem:
        rim = np.concatenate([np.arange(C), np.arange(1, R) * C + C - 1, (R - 1) * C + np.arange(C - 1)[::-1], np.arange(1, R - 1)[::-1] * C, [0]]); mid = g.mean((0, 1)); a = V[0][rim]; b = V[1][rim]; k0 = 2 * R * C; m = len(rim); d = unit(np.cross(np.gradient(a, axis=0), N[0][rim])); d = np.where(((a - mid) * d).sum(1, keepdims=True) < 0, -d, d); V += [a, b]; N += [d, d]; U += [U[0][rim]] * 2; q = np.arange(m - 1); F.append(np.concatenate([np.stack([k0 + q, k0 + q + 1, k0 + m + q], 1), np.stack([k0 + q + 1, k0 + m + q + 1, k0 + m + q], 1)]))
    return wind(Part(np.concatenate(V), np.concatenate(F), np.concatenate(N), uv=np.concatenate(U), **kw))


def lathe(prof, sides=20, bend=None, **kw):
    """A turned thing: (radius, y) from bottom to top; sharp corners stay sharp when a point is given twice."""
    P = np.asarray(prof, float); a = np.arange(sides + 1) / sides * 2 * np.pi; v = np.stack([P[:, 0, None] * np.cos(a), np.broadcast_to(P[:, 1, None], (len(P), sides + 1)), P[:, 0, None] * np.sin(a)], -1); d = np.zeros_like(P)
    for i in range(len(P)):
        s = [P[j + 1] - P[j] for j in (i - 1, i) if 0 <= j < len(P) - 1 and np.linalg.norm(P[j + 1] - P[j]) > 1e-9]; d[i] = np.sum([unit(q) for q in s], 0)
    d = unit(d); n = np.stack([d[:, 1, None] * np.cos(a), np.broadcast_to(-d[:, 0, None], (len(P), sides + 1)), d[:, 1, None] * np.sin(a)], -1); m = sides + 1
    i, j = np.meshgrid(np.arange(len(P) - 1), np.arange(sides), indexing='ij'); k = (i * m + j).ravel(); f = np.concatenate([np.stack([k, k + 1, k + m], 1), np.stack([k + 1, k + m + 1, k + m], 1)]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    uv = np.stack(np.broadcast_arrays(L[:, None], a[None] / 6.2832 * 6.2832 * P[:, 0].max()), -1); return wind(Part(v.reshape(-1, 3), f, n.reshape(-1, 3), uv=uv.reshape(-1, 2), **kw))


def box(c, size, turn=None, bevel=.006, **kw):
    """A block with broken edges."""
    s = A(*size) / 2; b = min(bevel, s.min() * .8); V, N, F, E = [], [], [], []

    def quad(p, n, e):
        k = len(V); V.extend(p); N.extend([n] * len(p)); E.extend([e] * len(p)); F.extend([[k, k + i, k + i + 1] for i in range(1, len(p) - 1)])
    P = lambda ax, g: np.array([g[i] * (s[i] - (0 if i == ax else b)) for i in range(3)])
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        for g in (-1, 1):
            e = np.zeros(3); e[ax] = g; q = []
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): e2 = e.copy(); e2[u], e2[w] = x, y; q.append(P(ax, e2))
            quad(q, e, 0.)
            for h in (-1, 1):
                a0 = e.copy(); a0[u] = h; a0[w] = -1; a1 = a0.copy(); a1[w] = 1; o = np.zeros(3); o[ax], o[u] = g, h
                if True: quad([P(ax, a0), P(ax, a1), P(u, a1), P(u, a0)], unit(o), 1.)
    for i in range(8): e = A(1 if i & 1 else -1, 1 if i & 2 else -1, 1 if i & 4 else -1); quad([P(0, e), P(1, e), P(2, e)], unit(e), 1.)
    V = np.array(V); long = int(np.argmax(s)); uv = np.stack([V[:, long], V[:, (long + 1) % 3] + V[:, (long + 2) % 3]], 1); return wind(Part(V, F, np.array(N), uv=uv, edge=E, **kw)).map(turn, c)


def slab(outline, thick=.02, bevel=.004, c=(0, 0, 0), turn=None, dome=0., **kw):
    """A flat shape cut from a board: outline points (x, y), standing up, looking to +z; dome lifts the middle."""
    P = np.asarray(outline, float); cen = P.mean(0); n = len(P); e = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)); nn = np.stack([e[:, 1], -e[:, 0]], 1)
    if ((P - cen) * nn).sum() < 0: nn = -nn
    rings = [(P - nn * bevel, thick / 2), (P, thick / 2 - bevel), (P, -thick / 2 + bevel), (P - nn * bevel, -thick / 2)]; V, N, F, E = [], [], [], []; q = np.arange(n); r = (q + 1) % n; dirs = [(0, 1), (1, .5), (1, -.5), (0, -1)]

    def ring(p, z, nr, nz, ed): k = sum(map(len, V)); V.append(np.column_stack([p, np.full(n, z)])); N.append(np.column_stack([nn * nr, np.full(n, nz)])); E.append(np.full(n, ed)); return k
    for i in range(3):
        a = ring(*rings[i], *((.7, .7) if i == 0 else (1, 0) if i == 1 else (.7, -.7)), 1. if i != 1 else .3); b = ring(*rings[i + 1], *((.7, .7) if i == 0 else (1, 0) if i == 1 else (.7, -.7)), 1. if i != 1 else .3); F += [np.stack([a + q, a + r, b + q], 1), np.stack([a + r, b + r, b + q], 1)]
    for z, g in ((0, 1), (3, -1)):
        M = 5; ks = []
        for i in range(M): t = i / (M - 1); p = rings[z][0] * (1 - t) + cen * t; ks.append(sum(map(len, V))); V.append(np.column_stack([p, np.full(n, rings[z][1]) + (dome * (1 - (1 - t) ** 2) if g > 0 else 0)])); N.append(np.column_stack([nn * (dome * 2 / max(np.ptp(P, axis=0).min() / 2, .01) * (1 - t) if g > 0 else 0), np.full(n, g)])); E.append(np.zeros(n))
        for a, b in zip(ks, ks[1:]): F += [np.stack([a + q, a + r, b + q], 1), np.stack([a + r, b + r, b + q], 1)]
    V, N = np.concatenate(V), unit(np.concatenate(N)); return wind(Part(V, np.concatenate(F), N, uv=V[:, :2], edge=np.concatenate(E), **kw)).map(turn, c)


def crystal(p, d, tall, wide, sides=6, seed=0, **kw):
    g = np.random.default_rng(seed); R = frame(d); a = np.arange(sides) / sides * 2 * np.pi + g.random(); k = 1 + g.uniform(-.2, .2, sides); lo = np.stack([np.cos(a) * wide * .75 * k, np.sin(a) * wide * .75 * k, np.zeros(sides)], 1); hi = np.stack([np.cos(a) * wide * k, np.sin(a) * wide * k, np.full(sides, tall * .68) + g.uniform(-.06, .06, sides) * tall], 1); tip = A(g.uniform(-.2, .2) * wide, g.uniform(-.2, .2) * wide, tall); V, F, N = [], [], []
    for i in range(sides):
        j = (i + 1) % sides
        for q in ([lo[i], lo[j], hi[j], hi[i]], [hi[i], hi[j], tip]): n = unit(np.cross(q[1] - q[0], q[2] - q[0])); m = len(V); V += q; N += [n if n @ (np.mean(q, 0) * [1, 1, 0]) > 0 else -n] * len(q); F += [[m, m + b, m + b + 1] for b in range(1, len(q) - 1)]
    V = np.array(V); e = kw.pop('edge', None); return wind(Part(V, F, np.array(N), uv=V[:, :2], edge=smooth(.3, 1, V[:, 2] / tall) if e is None else e, **kw)).map(R, p)


def locks(roots, dirs, length, wide, thick=.35, segs=7, sides=6, bendto=(0, -1, 0), droop=.6, curl=0., seed=0, col=(1, 1, 1), vary=.12, norm=None, tip=.12, lean=0., tipcol=None, keep=None, grow=None, **kw):
    """Many tapering locks of hair or fur. Each starts at a root, leaves along its dir and gives way to bendto."""
    g = np.random.default_rng(seed); out = []; roots, dirs = np.asarray(roots, float), unit(dirs); N = len(roots); L = np.broadcast_to(length, (N,)); Wd = np.broadcast_to(wide, (N,)); bt = np.broadcast_to(np.asarray(bendto, float), (N, 3)); dr = np.broadcast_to(droop, (N,)); norm = dirs if norm is None else unit(norm); col = np.broadcast_to(np.asarray(col, float), (N, 3))
    for i in range(N):
        p = roots[i].copy(); d = dirs[i].copy(); P = [p.copy()]; st = L[i] / segs; ph = g.uniform(0, 6.28); sd = unit(np.cross(d, bt[i]) + 1e-6)
        for q in range(segs):
            t = (q + 1) / segs; d = unit(d + bt[i] * dr[i] * 2.2 / segs * (.35 + t) + sd * curl * np.cos(ph + t * 7) * 3 / segs); p = p + d * st
            if keep is not None: p = keep(p, t); d = unit(d + 1.5 * unit(p - P[-1]))
            P.append(p.copy())
        P = np.array(P); t = np.linspace(0, 1, segs + 1); w = (Wd[i] * (.55 + .75 * np.sin(np.pi * np.clip(t * .8 + .16, 0, 1)) ** .8) * (1 - t ** 2.6 * (1 - tip))); w[-1] = Wd[i] * .03; r = np.stack([w, w * thick], 1); T = unit(np.gradient(P, axis=0)); nn = norm[i] - T * (T @ norm[i])[:, None] * 1.; x = unit(np.cross(T, nn + 1e-6)); c = col[i] * (1 + g.uniform(-vary, vary)); tc = c if tipcol is None else np.asarray(tipcol) * (1 + g.uniform(-vary, vary)); k = np.repeat(t, sides + 1)[:, None]
        o = tube(P, r, sides, ref=x, cap=False, **kw); o.col[:] = (c * (1 - k) + tc * k) * (.62 + .38 * smooth(0, .45, k)); o.uv[:, 0] += g.uniform(0, 9); o.uv[:, 1] += g.uniform(0, 9); out.append(o)
    return join(out)
