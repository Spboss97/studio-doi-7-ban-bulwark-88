"""Sea cliffs as on a real chalk coast: a sheer wall of beds lying one on the other, cut into towers by deep clefts, undercut by the waves, grass to the very edge. A height field cannot stand upright, so the land is cut off behind the line and this wall of its own is set before it.
wall(line, top, foot): line = (n, 2) points one after the other with the open side on their right hand."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
import rung as r, khoi
from khoi import Body, unit, fbm
from rung import smooth, mix, n2
RS = np.random.RandomState(77); THICK = RS.choice([.35, .6, .9, 1.4, 2.1, 3.], 400, p=[.16, .2, .22, .2, .14, .08]) * RS.uniform(.85, 1.15, 400); BED = np.cumsum(THICK) - 120.; PUSH = RS.uniform(-.24, .24, 401); TONE = RS.uniform(.86, 1.1, 401); FLINT = RS.rand(401) < .16
def n3(x, y, z, k, o=0., oct_=3): return fbm(np.stack([x * k + o, y * k + o * 1.7, z * k + o * .6], -1), oct_) - .5
def h1(a, b): v = np.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - np.floor(v)
def beds(x, y, z, t):
    """how far the rock stands out at a place: its beds, their joints, the weather -> metres, tone"""
    zz = z + 1.6 * n2(x, y, .018, 201) + .10 * n2(x, y, .5, 202) + .012 * x; i = np.searchsorted(BED, zz); i = np.clip(i, 1, 399); f = (zz - BED[i - 1]) / (BED[i] - BED[i - 1]); d = np.minimum(f, 1 - f) * (BED[i] - BED[i - 1]); o = PUSH[i] - .17 * np.exp(-(d / .055) ** 2); wide = 1.6 + 4.2 * h1(i, 3.); u = t / wide + h1(i, 9.) * 7 + .9 * n2(x, y, .45, 203) + .35 * n3(x, y, z, .9, 204); c = np.floor(u); g = (u - c); e = np.minimum(g, 1 - g) * wide
    o = o + ((h1(c, i * 1.) - .5) * .24 - .22 * np.exp(-(e / .06) ** 2)) * np.clip(n3(x, y, z, .16, 205) * 4 + .6, .1, 1); tone = TONE[i] * (.93 + .14 * h1(c, i + .5)); tone = np.where(FLINT[i], tone * .80, tone) * (1 - .35 * np.exp(-(d / .06) ** 2)) * (1 - .3 * np.exp(-(e / .06) ** 2)); return o, tone
def face(line, top, foot, sea=None, near=1.25, bold=1., st=.22, sz=.19):
    """-> grid of points (along, down), tone. near: the least it stands before the line"""
    d = np.gradient(line, axis=0); d = gaussian_filter1d(unit(d), 3., axis=0, mode='nearest'); d = unit(d); o = np.c_[d[:, 1], -d[:, 0]]; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))] + line[0, 0] * 0; x, y = line.T
    H = np.maximum(top - foot, .5); m = int(np.ceil(H.max() / sz)) + 1; k = np.linspace(0, 1, m); z = top[:, None] - H[:, None] * k[None]; X, Y, T = [np.repeat(q[:, None], m, 1) for q in (x, y, t)]
    a = n2(X, Y, .075, 210) + .22 * n3(X, Y, z, .10, 211); b = n2(X, Y, .24, 212) + .20 * n3(X, Y, z, .3, 213); tower = 4.4 * (1 - np.exp(-np.abs(a) / .055)) * (.55 + 1.3 * np.clip(n2(X, Y, .03, 214) + .4, 0, 1)) + 1.0 * (1 - np.exp(-np.abs(b) / .07)); cleft = np.exp(-np.abs(a) / .03)      # rounded towers, deep narrow clefts
    s = np.clip((top[:, None] - z), 0, None); lean = .075 * s; crest = -1.0 * np.exp(-s / .8) + .5 * n3(X, Y, z, .16, 215); far = bold * tower * smooth(0, 2.2, s) * .85 + lean + crest * 1.
    if sea is not None: far = far - 1.0 * bold * np.exp(-((z - sea - .8) / .75) ** 2) + .9 * smooth(sea - .2, sea - 2.6, z)
    else: far = far + 1.7 * np.exp(-(z - foot[:, None]) / 1.3)
    if sea is not None: far = far + 1.15 * np.maximum(sea - 2.2 - z, 0) + .5 * n3(X, Y, z, .5, 220) * smooth(sea - 2, sea - 4, z)      # and rubble at the foot, under water, that carries what fell
    far = np.maximum(near + far, near); P = np.stack([X + o[:, :1] * far, Y + o[:, 1:] * far, z], -1); e, tone = beds(P[..., 0], P[..., 1], z, T); e = e * smooth(.1, .9, s) + .75 * n3(*np.moveaxis(P, -1, 0), .33, 216, 4) + .10 * n3(*np.moveaxis(P, -1, 0), 1.9, 217, 3); P[..., :2] += o[:, None] * e[..., None]
    P[..., 2] += (.16 * n3(X, Y, z * .2, .9, 218)) * smooth(0, .5, s); stain = 1 - .28 * np.clip(n3(X * 1., Y * 1., z * .10, .55, 219) * 3, 0, 1); tone = tone * stain * (1 - .38 * cleft) * mix(1, .8, np.exp(-s / .7)); return P, tone, o
def warm(P, tone):      # pale chalk, bands of ochre, green streaks under the grass, dark where the tide stands
    a = np.clip(n3(P[..., 0], P[..., 1], P[..., 2] * 2.2, .07, 220) * 3 + .3, 0, 1)[..., None]; return np.clip(tone[..., None] * mix(np.array([.52, .505, .475]), np.array([.53, .475, .40]), a), 0, 1)
def sheet(b, P, col, stuff='cliff', close=False, turf=0, grassy=None):      # turf: so many rows at the top are the land's own grass, less and less over the next two (uv.x)
    n, m = P.shape[:2]; i, j = np.meshgrid(np.arange(n - (0 if close else 1)), np.arange(m - 1), indexing='ij'); q = (i * m + j).ravel(); w = (((i + 1) % n) * m + j).ravel(); F = np.vstack([np.c_[q, q + 1, w + 1], np.c_[q, w + 1, w]]); V = P.reshape(-1, 3); f = F[len(F) // 3]
    N = np.zeros_like(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); [np.add.at(N, F[:, k], fn) for k in range(3)]; N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9); t = np.clip((turf + 2.5 - np.arange(m)) / 2.5, 0, 1) if turf else np.zeros(m); t = np.tile(t, n) if grassy is None else (np.broadcast_to(grassy, n)[:, None] * t[None]).ravel(); b.add(stuff, V, N, F, col.reshape(-1, 3), np.stack([t, np.zeros(n * m) if grassy is None else np.repeat(1 - np.broadcast_to(grassy, n), m)], 1)); return b
def melt(P, g, land, deep=.45):
    """where the wall ends (g: 1 it stands, 0 it ends) it sinks into the face of the land beside it, whichever way that looks, so that no edge of it stands free"""
    from scipy.spatial import cKDTree
    P = P.copy(); g = np.asarray(g, float); on = np.flatnonzero(g < .999)
    for e in np.split(on, np.flatnonzero(np.diff(on) > 1) + 1):
        if not len(e): continue
        Q = P[e].reshape(-1, 3); lo, hi = Q[:, :2].min(0) - 3.5, Q[:, :2].max(0) + 3.5; st = .15; X, Y = np.meshgrid(np.arange(lo[0], hi[0], st), np.arange(lo[1], hi[1], st)); Z = land(X, Y); L = [np.stack([X, Y, Z], -1).reshape(-1, 3)]
        for A, B in ((np.s_[:, :-1], np.s_[:, 1:]), (np.s_[:-1], np.s_[1:])):      # and the sheer faces between two of its points
            a, b = np.stack([X[A], Y[A], Z[A]], -1).reshape(-1, 3), np.stack([X[B], Y[B], Z[B]], -1).reshape(-1, 3); n = np.minimum((np.abs(a[:, 2] - b[:, 2]) / .15).astype(int), 400); k = np.repeat(np.arange(len(a)), n); o = np.arange(len(k)) - np.repeat(np.cumsum(n) - n, n); u = ((o + 1) / (n[k] + 1))[:, None]; L.append(a[k] * (1 - u) + b[k] * u)
        L = np.concatenate(L); _, i = cKDTree(L).query(Q); out = Q[:, 2] > land(Q[:, 0], Q[:, 1]) - .02; d = L[i] - Q; to = L[i] + unit(np.where(np.linalg.norm(d, axis=1, keepdims=True) < .03, [[0, 0, -1.]], d)) * deep; w = np.repeat(smooth(.35, 1., g[e]), P.shape[1])[:, None]; P[e] = np.where(out[:, None], to * (1 - w) + Q * w, Q).reshape(P[e].shape)
    return P
def wall(line, top, foot, sea=None, lie=None, grassy=1., fold=None, land=None, **k):      # grassy: where the land behind the edge is sand or rock its brow has no turf
    P, tone, o = face(line, top, foot, sea, **k); n = len(line); q = P[:, 0]
    if lie:      # the turf on the edge lies on the land behind it, whichever way that falls, and dives under it at the end
        back = []
        for u, dz in ((2.4, -.9), (2., -.25), (1.6, -.02), (1.2, .06), (.8, .09), (.4, .10), (.0, .06)): p = line - o * u; z = np.minimum(gaussian_filter1d(lie(*p.T), 1.2, mode='nearest') + dz, top + .35 - .25 * u); back.append(np.c_[p, mix(top + .02, z, smooth(.1, 1.2, u))])
        P = np.concatenate([np.stack(back, 1), P], 1); P = P if fold is None else melt(P, fold, land); tone = np.concatenate([np.repeat(tone[:, :1], len(back), 1) * .8, tone], 1); return sheet(Body(), P, warm(P, tone), turf=len(back), grassy=grassy * smooth(1.6, 3.4, np.asarray(top) - (sea if sea is not None else -1e3)))
    back = [np.c_[q[:, :2] - o * w, q[:, 2] + dz] for w, dz in ((3.2, -1.1), (2.2, -.30), (1.1, .0), (.45, .06))]; P = np.concatenate([np.stack(back, 1), P], 1); tone = np.concatenate([np.repeat(tone[:, :1], 4, 1) * .8, tone], 1); return sheet(Body(), P, warm(P, tone), turf=4)
def needle(seed, H=19., R0=4.6):      # a stack left standing in the sea: a tall leaning tooth of the same beds
    n = 150; a = np.linspace(0, 2 * np.pi, n, endpoint=False)[::-1]; m = int((H + 13) / .17); k = np.linspace(0, 1 + 13 / H, m); z = H - 3. - H * k[None] + 0 * a[:, None]; A = a[:, None] + 0 * k; w = R0 * (.10 + .60 * k ** .72 + .30 * np.minimum(k, 1) ** 3 + .9 * np.maximum(k - 1, 0)); ca, sa = np.cos(A), np.sin(A); rad = w[None] * (1 + .30 * n3(ca * 2 + seed, sa * 2, z * .06, .9, 230) + .16 * np.sign(np.sin(A * 3 + 1)) * np.abs(np.sin(A * 3 + 1)) ** .5 * .5); e, tone = beds(ca * 6 + seed * 40, sa * 6, z, A * 4.2); rad = rad + .55 * e * np.minimum(1, .25 + k * 1.6)[None] + .45 * n3(ca * 9, sa * 9, z, .55, 234 + seed) - .32 * np.exp(-((z - .9) / 1.1) ** 2); rad = np.maximum(rad, .05) * smooth(0, .035, k)[None]; P = np.stack([ca * rad + .9 * (np.maximum(z, -3) / H) ** 2, sa * rad, z], -1); P[..., 0] += .22 * n3(*np.moveaxis(P, -1, 0), .8, 231); P, tone = P[::-1], tone[::-1]; return sheet(Body(), P, warm(P, tone), close=True)
def gate_(seed, L=17., H=17.):      # the arch: the end of a headland that the sea has bored through. x = 0 in the cliff, its foot at x = L
    t = np.linspace(0, 1, 150); a = t * np.pi * .56; c = np.c_[L * np.sin(a) / np.sin(np.pi * .56) * 1.0, 0 * t, H * .70 * np.cos(a * .98) + 1.2]; c[:, 2] = np.where(t > .72, mix(c[:, 2], -3.6, smooth(.70, 1., t)), c[:, 2]); c[:, 0] = np.where(t > .72, mix(c[:, 0], L * 1.03, smooth(.66, .95, t)), c[:, 0]); e_ = np.linspace(0, 1, 70)[1:]; c = np.vstack([c, c[-1] + np.c_[.6 * e_, 0 * e_, -13. * e_]]); t = np.r_[t, 1 + e_]; d = unit(np.gradient(c, axis=0)); s = np.array([0, 1., 0]); u = np.cross(s, d); n = 110; q = np.linspace(0, 2 * np.pi, n, endpoint=False); big = mix(3.6, 2.1, smooth(0, .55, t)) + 1.1 * smooth(.8, 1., t) + 1.6 * smooth(1., 2., t); hi = big * mix(1.35, .95, smooth(0, .4, t)); C, S = np.cos(q), np.sin(q); sq = (np.abs(C) ** 3 + np.abs(S) ** 3) ** (-1 / 3)
    D = u[:, None] * (S * sq)[None, :, None] * hi[:, None, None] + s[None, None] * (C * sq)[None, :, None] * big[:, None, None]; P = c[:, None] + D; o = unit(D); X, Y, Z = np.moveaxis(P, -1, 0); e, tone = beds(X + seed * 30, Y * 1., Z, X * .8 + Y); flat = np.sqrt(np.clip(1 - o[..., 2] ** 2, 0, 1)); P = P + o * (e * flat + .9 * n3(X, Y, Z, .22, 232 + seed) + .35 * n3(X, Y, Z, .8, 233))[..., None]; P[..., :2] -= o[..., :2] * (.3 * np.exp(-((Z - .9) / 1.1) ** 2))[..., None]; P, tone = np.concatenate([P, P[:, :1]], 1)[:, ::-1], np.concatenate([tone, tone[:, :1]], 1)[:, ::-1]; return sheet(Body(), P, warm(P, tone))
