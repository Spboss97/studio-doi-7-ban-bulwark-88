"""Clay for creatures in armour: every plate is a formula (distance to its surface), so its shape, its fine relief and its picture all come from the same place.
Units: 1 = 100 pixels of the owner's pictures; x to the creature's left, y backwards, z up."""
import numpy as np, numba as nb
from scipy.ndimage import distance_transform_edt, map_coordinates, gaussian_filter
V3 = lambda *a: np.array(a, float)
def cat(P, m):      # a smooth way through the points, evenly walked (by the first three columns)
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]; a, b, c, d = Q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    o = np.vstack(o + [P[-1:]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o[:, :3], axis=0), axis=1))]; u = np.linspace(0, s[-1], m); return np.stack([np.interp(u, s, o[:, k]) for k in range(o.shape[1])], 1)
@nb.njit(fastmath=True, cache=True)
def _near(p, C, U, V, T, L, R, e):
    m = len(C); best = 1e18; bj = 0; bt = 0.
    for j in range(m - 1):
        x = y = 0.
        for k in range(3): g = C[j + 1, k] - C[j, k]; x += (p[k] - C[j, k]) * g; y += g * g
        t = min(1., max(0., x / y)); d = 0.
        for k in range(3): d += (p[k] - C[j, k] - t * (C[j + 1, k] - C[j, k])) ** 2
        if d < best: best = d; bj = j; bt = t
    ln = L[m - 1]; st = ln / (m - 1); s = L[bj] + bt * (L[bj + 1] - L[bj]); u = v = w = 0.; j = bj; t = bt
    for it in range(5):      # slide to where the way runs square to the point: smooth, with no steps between the pieces
        j = min(m - 2, max(0, int(s / st))); t = min(1., max(0., s / st - j)); u = v = w = 0.
        for k in range(3): q = p[k] - (1 - t) * C[j, k] - t * C[j + 1, k]; u += q * ((1 - t) * U[j, k] + t * U[j + 1, k]); v += q * ((1 - t) * V[j, k] + t * V[j + 1, k]); w += q * ((1 - t) * T[j, k] + t * T[j + 1, k])
        if it < 4: s = min(ln, max(0., s + .8 * w))
    a = 1 - t; W = a * R[j, 0] + t * R[j + 1, 0]; H = a * R[j, 1] + t * R[j + 1, 1] if v > 0 else a * R[j, 2] + t * R[j + 1, 2]; r = np.sqrt(u * u + v * v)
    rho = ((abs(u) / W) ** e + (abs(v) / H) ** e) ** (1 / e); d = r - r / rho if rho > 1e-6 else -min(W, H)
    if (s <= 0 or s >= ln) and abs(w) > 1e-9: d = np.sqrt(max(d, 0.) ** 2 + w * w) if d > 0 else abs(w)
    return d, s, np.arctan2(u, v), r
@nb.njit(parallel=True, fastmath=True, cache=True)
def _loft(P, C, U, V, T, L, R, e, out):
    for i in nb.prange(len(P)): out[i, 0], out[i, 1], out[i, 2], out[i, 3] = _near(P[i], C, U, V, T, L, R, e)
class Loft:
    """rows: x y z, half width, height up, height down. up = which way is the back of the plate. Gives distance, way along (units), angle from the back, distance from the middle."""
    def __init__(s, rows, up=(0, 0, 1), e=2.2, m=44, round_=(1, 1)):
        Q = cat(rows, m); s.C = Q[:, :3]; s.R = np.maximum(Q[:, 3:6], .004); s.L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.C, axis=0), axis=1))]; s.len = s.L[-1]; T = np.gradient(s.C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); s.T = T; up = np.asarray(up, float); V = np.broadcast_to(up, T.shape) if up.ndim == 1 else up; V = V - T * (V * T).sum(1, keepdims=True); s.V = V / np.linalg.norm(V, axis=1, keepdims=True); s.U = np.cross(s.V, T); s.e = e      # U = to the creature's left when T runs forwards... sign is mended by the caller
        for k, end in enumerate(round_):      # rounded ends
            if end: r = s.R.max(1).mean() * .32 * end; q = s.L if k == 0 else s.len - s.L; s.R = s.R * np.sqrt(np.clip(1 - np.clip(1 - q / r, 0, 1) ** 2, .02, 1))[:, None]
        s.lo = (s.C - s.R.max(1)[:, None] * 1.05).min(0); s.hi = (s.C + s.R.max(1)[:, None] * 1.05).max(0)
    def __call__(s, P): o = np.empty((len(P), 4)); _loft(np.ascontiguousarray(P, float), s.C, np.ascontiguousarray(s.U), np.ascontiguousarray(s.V), np.ascontiguousarray(s.T), s.L, s.R, float(s.e), o); return o.T
    def at(s, l): return np.array([np.interp(l, s.L, s.C[:, k]) for k in range(3)])
    def spot(s, l, th, off=0.):      # the place on the skin at way l and angle th, and the way out
        I = lambda A: np.array([np.interp(l, s.L, A[:, k]) for k in range(3)]); u, v, r = I(s.U), I(s.V), I(s.R); a, b = np.sin(th), np.cos(th); h = r[1] if b > 0 else r[2]; rr = 1 / ((abs(a) / r[0]) ** s.e + (abs(b) / h) ** s.e) ** (1 / s.e); d = u * a + v * b; return s.at(l) + d * (rr + off), d
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def cone(P, a, b, ra, rb): u = b - a; t = np.clip(((P - a) @ u) / (u @ u), 0, 1); return np.linalg.norm(P - a - t[:, None] * u, axis=1) - ra - (rb - ra) * t
def ball(P, c, r): return np.linalg.norm((P - c) / r, axis=1) * min(np.atleast_1d(r)) - min(np.atleast_1d(r)) if np.ndim(r) else np.linalg.norm(P - c, axis=1) - r
def ell(P, c, r): r = np.asarray(r, float); q = P - c; k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / r ** 2, axis=1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def box2(u, v, a, b, r): q0, q1 = np.abs(u) - a + r, np.abs(v) - b + r; return np.hypot(np.maximum(q0, 0), np.maximum(q1, 0)) + np.minimum(np.maximum(q0, q1), 0) - r
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
@nb.njit(fastmath=True, cache=True)
def _h(x, y, z, s): n = (x * 374761393 + y * 668265263 + z * 1440662683 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n = ((n ^ (n >> 15)) * 668265263) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffffff) / 16777216.
@nb.njit(parallel=True, fastmath=True, cache=True)
def _noise(P, f, s, o):
    for i in nb.prange(len(P)):
        x, y, z = P[i, 0] * f, P[i, 1] * f, P[i, 2] * f; X, Y, Z = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); x -= X; y -= Y; z -= Z; A = x * x * x * (x * (x * 6 - 15) + 10); B = y * y * y * (y * (y * 6 - 15) + 10); C = z * z * z * (z * (z * 6 - 15) + 10); r = 0.
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    h = _h(X + a, Y + b, Z + c, s) * 6.2832; g = _h(X + a, Y + b, Z + c, s + 77) * 2 - 1; q = np.sqrt(1 - g * g); r += (A if a else 1 - A) * (B if b else 1 - B) * (C if c else 1 - C) * ((x - a) * q * np.cos(h) + (y - b) * q * np.sin(h) + (z - c) * g)
        o[i] = r * 1.25
def noise(P, f=1., s=0): o = np.empty(len(P)); _noise(np.ascontiguousarray(P, float), float(f), int(s), o); return o      # about -1..1, middle 0
def fbm(P, f=1., s=0, n=3): return sum(noise(P, f * 2.03 ** k, s + k) * .5 ** k for k in range(n))
@nb.njit(parallel=True, fastmath=True, cache=True)
def _cells(P, f, s, o):
    for i in nb.prange(len(P)):
        x, y, z = P[i, 0] * f, P[i, 1] * f, P[i, 2] * f; X, Y, Z = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); d1 = d2 = 9.; k = 0.; g0 = g1 = g2 = 0.
        for a in range(-1, 2):
            for b in range(-1, 2):
                for c in range(-1, 2):
                    e0, e1, e2 = X + a + _h(X + a, Y + b, Z + c, s) - x, Y + b + _h(X + a, Y + b, Z + c, s + 1) - y, Z + c + _h(X + a, Y + b, Z + c, s + 2) - z; d = np.sqrt(e0 * e0 + e1 * e1 + e2 * e2)
                    if d < d1: d2 = d1; d1 = d; k = _h(X + a, Y + b, Z + c, s + 3); g0, g1, g2 = e0, e1, e2
                    elif d < d2: d2 = d
        o[i, 0] = d2 - d1; o[i, 1] = k; o[i, 2] = g0 * (k - .5) + g1 * (_frac(k * 7.7) - .5) + g2 * (_frac(k * 31.3) - .5)
@nb.njit(fastmath=True)
def _frac(x): return x - np.floor(x)
def cells(P, f=1., s=0): o = np.empty((len(P), 3)); _cells(np.ascontiguousarray(P, float), float(f), int(s), o); return o.T / np.array([f, 1, f])[:, None]      # way to the crack, luck of the stone, its tilt
class Pic:
    """a picture laid on a plate: arr[row, col], ppu pixels to a unit, middle at (cx, cy); rows run with +v"""
    def __init__(s, arr, ppu, cx=None, cy=None, out=0.): s.a = np.asarray(arr, np.float32); s.p = ppu; s.cx = s.a.shape[1] / 2 if cx is None else cx; s.cy = s.a.shape[0] / 2 if cy is None else cy; s.out = out
    def __call__(s, u, v): return map_coordinates(s.a, [v * s.p + s.cy, u * s.p + s.cx], order=1, mode='constant', cval=s.out)
def edge(mask, ppu): return ((distance_transform_edt(~mask) - distance_transform_edt(mask)) / ppu).astype(np.float32)      # minus inside
# ---- soft clay: muscles laid one into another. row: kind (0 egg, 1 bone, 2 web), softness, +1 add / -1 cut, a(3), b(3), c(3) or half axes, r1, r2, turn(9)
@nb.njit(fastmath=True, cache=True)
def _prim(p, q):
    if q[0] == 0:
        x, y, z = p[0] - q[3], p[1] - q[4], p[2] - q[5]; u = q[14] * x + q[17] * y + q[20] * z; v = q[15] * x + q[18] * y + q[21] * z; w = q[16] * x + q[19] * y + q[22] * z; a, b, c = q[9], q[10], q[11]
        k0 = np.sqrt((u / a) ** 2 + (v / b) ** 2 + (w / c) ** 2); k1 = np.sqrt((u / a / a) ** 2 + (v / b / b) ** 2 + (w / c / c) ** 2); return k0 * (k0 - 1) / max(k1, 1e-9)
    if q[0] == 1:
        s = l = 0.
        for k in range(3): g = q[6 + k] - q[3 + k]; s += (p[k] - q[3 + k]) * g; l += g * g
        t = min(1., max(0., s / l)); d = 0.
        for k in range(3): d += (p[k] - q[3 + k] - t * (q[6 + k] - q[3 + k])) ** 2
        return np.sqrt(d) - q[12] - (q[13] - q[12]) * t
    ab = q[6:9] - q[3:6]; ac = q[9:12] - q[3:6]; ap = p - q[3:6]; d00 = (ab * ab).sum(); d01 = (ab * ac).sum(); d11 = (ac * ac).sum(); d20 = (ap * ab).sum(); d21 = (ap * ac).sum(); den = d00 * d11 - d01 * d01; v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den
    if v >= 0 and w >= 0 and v + w <= 1: g = ap - v * ab - w * ac; return np.sqrt((g * g).sum()) - q[12]
    best = 1e9
    for e in range(3):
        A = q[3:6] if e < 2 else q[6:9]; Bq = q[6:9] if e == 0 else q[9:12]; g = Bq - A; h = p - A; t = min(1., max(0., (h * g).sum() / (g * g).sum())); h = h - t * g; best = min(best, (h * h).sum())
    return np.sqrt(best) - q[12]
@nb.njit(parallel=True, fastmath=True, cache=True)
def _clay(P, Q, o):
    for i in nb.prange(len(P)):
        d = 1e3; p = P[i]
        for j in range(len(Q)):
            q = Q[j]; e = _prim(p, q); k = q[1]
            if q[2] > 0:
                if e - d < k: h = max(k - abs(d - e), 0.) / k; d = min(d, e) - h * h * k * .25
            elif -e > d - k: e = -e; h = max(k - abs(d - e), 0.) / k; d = max(d, e) + h * h * k * .25
        o[i] = d
class Clay:
    def __init__(s, mirror=True): s.q = []; s.m = mirror; s.Q = None
    def _add(s, r): s.q.append(r); s.Q = None; return s
    def egg(s, c, r, k=.15, axis=None, sign=1):      # axis: where its third half axis points
        M = np.eye(3)
        if axis is not None: w = np.array(axis, float); w /= np.linalg.norm(w); h = np.array([0, 1., 0]) if abs(w[1]) < .9 else np.array([1., 0, 0]); u = np.cross(h, w); u /= np.linalg.norm(u); M = np.stack([u, np.cross(w, u), w], 1)
        return s._add([0, k, sign, *c, 0, 0, 0, *r, 0, 0, *M.ravel()])
    def bone(s, a, b, ra, rb, k=.12, sign=1): return s._add([1, k, sign, *a, *b, 0, 0, 0, ra, rb, *([0] * 9)])
    def way(s, P, R, k=.10):
        for i in range(len(P) - 1): s.bone(P[i], P[i + 1], R[i], R[i + 1], k if i == 0 else min(k, .05))
        return s
    def web(s, a, b, c, t=.03, k=.06): return s._add([2, k, 1, *a, *b, *c, t, 0, *([0] * 9)])
    def __call__(s, P):
        if s.Q is None: s.Q = np.array(s.q, float)
        P = np.array(P, float)
        if s.m: P[:, 0] = np.sqrt(P[:, 0] ** 2 + 4e-4)
        o = np.empty(len(P)); _clay(np.ascontiguousarray(P), s.Q, o); return o
def grad3(f, P, e=.01): K = np.array([(1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1.)]); g = sum(k[None] * f(P + e * k)[:, None] for k in K); return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12)
def drop(f, P, n=12):      # slide points onto a skin; gives places and ways out
    P = np.array(P, float)
    for _ in range(n): P = P - grad3(f, P) * np.clip(f(P), -.2, .2)[:, None] * .9
    return P, grad3(f, P)
def poly_edge(P, ppu=240, pad=.35):      # distance to the outline of a drawn plate, minus inside
    from PIL import Image, ImageDraw
    P = np.array(P, float); lo, hi = P.min(0) - pad, P.max(0) + pad; n = np.ceil((hi - lo) * ppu).astype(int); im = Image.new('L', tuple(n * 2)); ImageDraw.Draw(im).polygon([tuple((p - lo) * ppu * 2) for p in P], fill=255); m = np.asarray(im.resize(tuple(n), Image.BOX)).astype(np.float32) / 255
    e = gaussian_filter(edge(m > .5, ppu), 1.2); return Pic(e, ppu, -lo[0] * ppu, -lo[1] * ppu, out=1.)
def smooth2(P, m=200, closed=False): return [tuple(q) for q in cat(np.c_[np.array(P, float), np.zeros(len(P))], m)[:, :2]]
