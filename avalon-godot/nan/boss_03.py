"""Boss 3, the Stone Knight: the last of the ten who swore to hold the road, grown together with the gate he held.
His shoulders are its two towers, its arch stands behind his head with the bell that has no voice, its portcullis hangs on his back.
Nine candles burn on him, each down to another hour; the tenth light is his own heart, seen through the broken breastplate."""
from bosses import *
from beasts import _orb, _strip
from boss_09 import ember, lit
import copy
from human import Human
from moves import Mover
from vu_bo import Way, danced
from scipy.spatial import HalfspaceIntersection, ConvexHull
PALE = '666a6c'; WARM = '686359'; DARK_ = '4d4c4b'; MOSS = '3f4a26'; AMBER = 'ffab4a'
LB, LS, HS = 1.16, .26, .60      # the blade from the fist to its point; the fist above the middle of the shield; half the height of the shield (units of a man of 1.78 m)


def blocks(u, y, tall, long, seed=0):
    """Laid stone: how deep in a joint a point lies (0..1), and a number 0..1 for its block."""
    j, h, *_ = laid(u, y, tall, long, seed); return j, h


def laid(u, y, tall, long, seed=0):
    """The same, and where on its block the point lies (-1..1 both ways) and the block's second number."""
    r = np.floor(y / tall); x = u / long + .5 * (r % 2) + .17 * np.sin(r * 3.1 + seed); c = np.floor(x); a = np.minimum(y / tall - r, 1 - (y / tall - r)) * tall; b = np.minimum(x - c, 1 - (x - c)) * long; h = np.sin(r * 12.9 + c * 78.2 + seed) * 43758.5; h2 = np.sin(r * 39.3 + c * 11.7 + seed) * 24634.6; return smooth(.017, .005, np.minimum(a, b)), h - np.floor(h), 2 * (x - c) - 1, 2 * (y / tall - r) - 1, h2 - np.floor(h2)


def planes(c, size=.085, deep=.012, seed=0., tilt=.16, band=.045):
    """Cut with a broad chisel: the skin of the clay becomes many flat faces that meet in hard edges."""
    i = np.nonzero(np.abs(c.d) < band); P = np.stack([c.ax[a][i[a]] for a in range(3)], -1); d = c.d[i]; g = np.random.default_rng(int(seed * 7) + 11); on = np.nonzero(np.abs(d) < c.res * .7)[0]
    if len(on) < 40: return c
    o = c.like(); o.d = ndimage.gaussian_filter(np.clip(c.d, -.10, .10), 2.2); cell = np.floor((P[on] + g.random(3)) / size).astype(int); pick = g.permutation(len(on)); q = on[pick[np.unique(cell[pick], axis=0, return_index=True)[1]]]; S = P[q]; N = unit(o.slope(S) + g.normal(size=S.shape) * tilt); off = g.uniform(-.2, 1., len(S)) * deep; _, j = cKDTree(S).query(P, k=min(5, len(S))); me = o.slope(P); cut = np.full(len(P), -9.)
    for a in range(j.shape[1]): n = N[j[:, a]]; cut = np.where((n * me).sum(1) > .55, np.maximum(cut, ((P - S[j[:, a]]) * n).sum(1) + off[j[:, a]]), cut)
    c.d[i] = np.float32(np.clip(cut, d - deep * .5, d + deep * 2.2)); return c


def crisp(p, deg=34.):
    """Stone has edges: every corner of a face takes its light only from those neighbours that lie almost in one plane with it."""
    key = np.unique(np.round(p.v / 2e-4).astype(int), axis=0, return_inverse=True)[1].ravel(); a, b, c = p.v[p.f[:, 0]], p.v[p.f[:, 1]], p.v[p.f[:, 2]]; fn = np.cross(b - a, c - a); fn = fn * (1 if (fn * p.n[p.f[:, 0]]).sum() > 0 else -1); fu = unit(fn + 1e-15); cor = key[p.f].ravel(); of = np.repeat(np.arange(len(p.f)), 3); o = np.argsort(cor, kind='stable'); cs, fs = cor[o], of[o]; st = np.searchsorted(cs, np.arange(cs.max() + 2)); n = np.zeros((len(cor), 3)); most = int(np.diff(st).max()); k = np.cos(np.radians(deg)); at = np.arange(len(cs)) - st[cs]
    for s_ in range(-most + 1, most):
        t = np.arange(len(cs)) + s_; ok = (at + s_ >= 0) & (t < len(cs)); t = np.where(ok, t, 0); ok &= cs[t] == cs; ok &= (fu[fs] * fu[fs[t]]).sum(1) > k; n[o] += fn[fs[t]] * ok[:, None]
    n = unit(n + 1e-15); q = np.c_[p.f.ravel(), np.round(n * 24).astype(int)]; _, first, back = np.unique(q, axis=0, return_index=True, return_inverse=True); r = p.copy(); src = p.f.ravel()[first]
    for a_ in ('v', 'col', 'uv', 'stuff', 'slot', 'glow', 'edge', 'group'): setattr(r, a_, getattr(p, a_)[src])
    r.n = n[first]; r.f = back.reshape(-1, 3); return r


LICH, OCHRE_, WET, DUST = hexc('8f9480'), hexc('7d6438'), hexc('1f1e1c'), hexc('8d8676')
def aged(p, col, seed=0., moss=.5, mosscol=MOSS, bow=None, dark=.6, cf=3., w=.05):
    """What a hundred winters do to a wall: rain runs down it black, lichen grows in rings, dust lies on what looks up, edges are knocked pale and corners keep the dirt."""
    v, n = p.v, p.n; f = lambda q, s_=0.: noise(v * q + seed + s_, 1.); b = fbm(v + seed, 2.4, 3); s = f(15.); t = f(47., 3.); c = hexc(col) * (.52 + .62 * b + .16 * (s - .5) + .30 * (t - .5))[:, None]; c = c * (1 + A(.05, .0, -.07) * ((f(1.7, 9.) - .5) * 2)[:, None])
    if bow is not None: e = np.clip(bow, 0, 1); c = c * (1 - .72 * np.clip(-bow * 1.25, 0, 1))[:, None]; e = e * smooth(.25, .60, f(9., 5.)); c = c * (1 - .55 * e)[:, None] + hexc('b5ad9a') * .55 * e[:, None]
    k = cracks(v, cf, w * .55, seed); c = c * (1 - dark * k)[:, None]
    r = smooth(.55, .80, noise(v * [7.5, .55, 7.5] + seed, 1.)) * smooth(.75, .30, n[:, 1]) * .62; c = c * (1 - r)[:, None] + WET * r[:, None]
    q = f(6.2, 21.); l = smooth(.66, .72, q) * (1 - .55 * smooth(.76, .84, q)) * smooth(.30, .55, t + .1) * .60; c = c * (1 - l)[:, None] + (LICH * (.7 + .5 * s)[:, None]) * l[:, None]; q = f(8.7, 33.); l = smooth(.74, .80, q) * smooth(.35, .6, t) * .55; c = c * (1 - l)[:, None] + OCHRE_ * l[:, None]
    d = smooth(.45, .95, n[:, 1]) * (.30 + .5 * b); c = c * (1 - d)[:, None] + DUST * .80 * d[:, None]
    if moss: m = (smooth(.45, .85, n[:, 1] * .70 + (fbm(v + seed + 5, 3.4, 3) - .44) * 2.1) * moss * .85)[:, None]; c = c * (1 - m) + hexc(mosscol) * (.40 + .75 * s)[:, None] * m
    p.col = np.clip(c, 0, 1.2); return p


def rock(c, tris, col=PALE, seed=0., amp=.010, f=5., moss=.7, crack=.012, cf=1.6, joint=None, mosscol=MOSS, size=.125, burn=0.):
    """Clay turned to old cut stone: broad chisel faces, blocks that no longer lie quite even, knocked corners, cracks. joint(p): the (u, y, tall, long) of its masonry. burn: how much of the fire of his heart shows in the cracks."""
    planes(c, size if not joint else size * 1.25, amp * 1.15, seed, .13 if not joint else .07)
    if joint:
        def lay(p): j, h, a, b, h2 = laid(*joint(p), seed); worn = smooth(.55, .75, noise(p + seed, 13.)) * smooth(.55, 1., np.maximum(np.abs(a), np.abs(b))); return j * .021 + (h - .5) * .024 + a * (h2 - .5) * .012 + b * (h - .5) * -.010 + worn * .007
        c.bend(lay, .05)
    chip = ndimage.gaussian_filter(np.clip(c.d, -.10, .10), 2.4) - np.clip(c.d, -.10, .10); o = c.like(); o.d = chip; c.bend(lambda p: np.maximum(o.at(p), 0) * 1.3 * smooth(.54, .64, noise(p + seed, 10.)) + (noise(p + seed, 24.) - .5) * amp * .16 + (np.floor(noise(p + seed, f) * 5) / 5 - .4) * amp * .20 + cracks(p, cf, .026, seed) * crack * 1.25, .04)
    p = crisp(lump(c.part(tris, stuff=CLOTH), 160)); d = c.d; soft = ndimage.gaussian_filter(np.clip(d, -.12, .12), 2.6); o = c.like(); o.d = soft - np.clip(d, -.12, .12); bow = o.at(p.v) / c.res; aged(p, col, seed, moss, mosscol, bow * 1.1, .75, cf, .05)
    if joint: j, h = blocks(*joint(p.v), seed); p.col *= ((.74 + .46 * h) * (1 - .62 * j))[:, None]
    if burn: seams(p, burn, seed, cf, .021, j ** 3 * smooth(.54, .72, noise(p.v + seed, 1.9)) if joint else None)
    p.col = np.clip(p.col, 0, 1); return p


def finer(v, f, cell):
    """Splits triangles at their longest side until none is longer than cell; both neighbours split a side at the same place, so nothing gapes."""
    T = v[f]
    for _ in range(14):
        L = np.stack([np.linalg.norm(T[:, (i + 1) % 3] - T[:, i], axis=1) for i in range(3)], 1); i = L.argmax(1); big = L.max(1) > cell
        if not big.any(): break
        r = np.arange(len(T)); a, b, c = T[r, i], T[r, (i + 1) % 3], T[r, (i + 2) % 3]; m = (a + b) / 2; T = np.concatenate([T[~big], np.stack([a, m, c], 1)[big], np.stack([m, b, c], 1)[big]])
    return T


def hewn_(H, m, cell, col, seed, moss=.4, edge=.011, tone=None, hide=None):
    """What is left inside the planes H (n, d: n.x <= d, seen from m): a body with flat faces and hard edges, coloured like old stone: pale along the arris, dirty in the pits."""
    H = np.asarray(H, float); P = HalfspaceIntersection(np.c_[H[:, :3], -H[:, 3]], np.zeros(3)).intersections; P = P[np.isfinite(P).all(1)]; hu = ConvexHull(P, qhull_options='QJ Pp'); T = finer(P, hu.simplices, cell); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(n, axis=1); ok = ar > 1e-9; T, n = T[ok], n[ok] / ar[ok][:, None]; c = T.mean(1); n = n * np.sign((n * c).sum(1))[:, None]
    if hide is not None: ok = n @ hide < .97; T, n = T[ok], n[ok]      # the side that lies in the wall is never seen
    v = T.reshape(-1, 3); nn = np.repeat(n, 3, 0); _, i1, back = np.unique(np.round(np.c_[v * 2e4, nn * 200]).astype(int), axis=0, return_index=True, return_inverse=True); v, nn = v[i1], nn[i1]; sl = np.sort(H[:, 3][None] - v @ H[:, :3].T, axis=1)[:, 1]; p = Part(v + m, back.reshape(-1, 3), nn, stuff=CLOTH); g = np.random.default_rng(abs(int(seed)) + 90); q = p.v
    w = np.stack([noise(q + i * 7. + seed, 34.) - .5 for i in range(3)], 1) * .34 + np.stack([noise(q + i * 5. + seed, 11.) - .5 for i in range(3)], 1) * .22; aged(p, col, seed % 13 + .37, moss, bow=np.clip(smooth(edge, 0, sl) * 1.15 * (.35 + noise(q + seed, 15.)), 0, 1), dark=.7, cf=3.4, w=.045); pit = smooth(.62, .74, noise(q + seed, 27.)) * smooth(0, edge, sl); p.col = np.clip(p.col * (1 - .32 * pit)[:, None] * (g.uniform(.70, 1.16) if tone is None else tone), 0, 1); p.n = unit(p.n + w); return wind(p)


def ashlar(C, seed=0, bevel=.008, chip=.25, cell=.040, col=PALE, moss=.4, cuts=(), rough=.025, inner=False, **kw):
    """A cut stone with the eight corners C (order: x, y, z from low to high): six dressed faces that are never quite square, every arris broken a little, here and there a corner knocked off. cuts: more planes (n, point), what lies beyond them is gone."""
    C = np.asarray(C, float).reshape(2, 2, 2, 3); m = C.reshape(-1, 3).mean(0); g = np.random.default_rng(abs(int(seed)) + 17); Q = C.reshape(-1, 3) - m; N = []; H = []
    for ax in range(3):
        for e in (0, 1): q = np.take(C, e, ax).reshape(4, 3) - m; n = np.cross(q[3] - q[0], q[2] - q[1]); n = unit(n * np.sign(n @ q.mean(0))); n = unit(n + g.normal(size=3) * rough); N.append(n); H.append([*n, (q @ n).mean()])
    for i in range(6):
        for j in range(i + 1, 6):
            if i // 2 == j // 2: continue
            n = unit(N[i] + N[j] + g.normal(size=3) * .12); h_ = (Q @ n).max(); H.append([*n, max(h_ - bevel * g.uniform(.35, 1.) * (g.uniform(1.8, 3.2) if g.random() < chip * .5 else 1), h_ * .62)])
    for a in (0, 1):
        for b in (2, 3):
            for c in (4, 5): n = unit(N[a] + N[b] + N[c] + g.normal(size=3) * .30); h_ = (Q @ n).max(); H.append([*n, max(h_ - bevel * g.uniform(.8, 1.7) * (g.uniform(2.2, 4.5) if g.random() < chip else 1), h_ * .58)])
    for n, q in cuts:
        d = unit(A(*n)) @ (A(*q) - m)
        if d <= .012: return None
        n = unit(unit(A(*n)) + g.normal(size=3) * .10); H.append([*n, max(d, .012)])
    return hewn_(H, m, cell, col, seed, moss, hide=N[4] if inner and not len(cuts) else None, **kw)


def cobble(m, r, seed=0, n=15, R=None, cell=.040, col=WARM, moss=.2, flat=None):
    """A stone with many cut faces round an egg of radii r. flat: planes (n, distance from m) that it does not pass."""
    g = np.random.default_rng(seed + 5); i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = PI * (1 + 5 ** .5) * i + g.random() * 6; N = unit(np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], 1) + g.normal(size=(n, 3)) * .13); R = np.eye(3) if R is None else R; H = [[*(R @ a), np.linalg.norm(a * r) * g.uniform(.90, 1.)] for a in N] + [[*unit(A(*a)), d] for a, d in (flat or [])]; return hewn_(H, A(*m), cell, col, seed, moss)


def mason(rad, o, beds, long, deep, seed=0, R=None, gone=None, slots=(), joint=.0035, cuts=None, off=.006, stagger=.5, **kw):
    """Courses of cut stones round an axis (y of R, through o). rad(angle, height, course): how far out the face lies, nan: nothing there. beds: pairs of heights. slots: windows (angle, low, high, half width). gone(p): is this stone missing? cuts(p): planes that break it."""
    R = np.eye(3) if R is None else R; g = np.random.default_rng(seed + 3); out = []; X = lambda a, y, r: o + R @ A(np.sin(a) * r, y, np.cos(a) * r)
    for i, (y0, y1) in enumerate(beds):
        ym = (y0 + y1) / 2; rm = np.nanmedian([rad(a, ym, i) for a in np.arange(24) / 24 * TAU]); L_ = long[i] if np.ndim(long) else long; n = max(int(round(TAU * rm / L_)), 4); cu = [(((j + stagger * (i % 2) + g.uniform(-.14, .14)) / n * TAU) % TAU, joint / rm) for j in range(n)]
        for a, lo, hi, w in slots:
            if lo < ym < hi: a = a % TAU; cu = [q for q in cu if abs((q[0] - a + PI) % TAU - PI) > .30 * TAU / n] + [(a, w / rm)]
        cu.sort(); m_ = len(cu)
        for j in range(m_):
            a0, a1 = cu[j][0] + cu[j][1], cu[(j + 1) % m_][0] - cu[(j + 1) % m_][1] + (TAU if j == m_ - 1 else 0); up_ = g.uniform(-.4, 1.) * off; rr = [[rad(a, y, i) for a in (a0, (a0 + a1) / 2, a1)] for y in (y0 + (y1 - y0) * .15, y1 - (y1 - y0) * .15)]; rr = np.array(rr); mid = X((a0 + a1) / 2, ym, np.nanmean(rr) - deep / 2 if np.isfinite(rr).any() else 0)
            if not np.isfinite(rr).all() or (gone and gone(mid, i, j)): continue
            bul = np.maximum(rr[:, 1] - (rr[:, 0] + rr[:, 2]) / 2 * np.cos((a1 - a0) / 2), 0) * .5; C = [[[X(a, y, r_) for r_ in (max(rr[u, q] - deep, .012), rr[u, q] + up_ + bul[u])] for u, y in ((0, y0 + joint), (1, y1 - joint))] for q, a in ((0, a0), (2, a1))]
            p = ashlar(C, seed + i * 37 + j, cuts=cuts(mid, i, j) if cuts else (), inner=True, **kw)
            if p is not None: out.append(p)
    return join(out)


def rays(c, o, far=1.2, n=150):
    """For mason: how far out the clay c reaches from the axis through o."""
    t = np.linspace(far, .02, n)
    def rad(a, y, i=0): d = c.at(np.stack([o[0] + np.sin(a) * t, np.full(n, o[1] + y), o[2] + np.cos(a) * t], 1)); j = np.flatnonzero(d < 0); return float(t[j[0]]) if len(j) else np.nan
    return rad


def ivy(p, n=5, long=.5, seed=0, thick=.006, up_=1., leaves=.5):
    """Dead ivy: thin wood that has crept over a part and holds on to it, with a few dry leaves."""
    g = np.random.default_rng(seed + 400); T = cKDTree(p.v); out = []; low = np.nonzero(p.v[:, 1] < np.quantile(p.v[:, 1], .35))[0]
    for i in range(n):
        q = p.v[g.choice(low)]; d = unit(A(g.normal() * .8, up_, g.normal() * .8)); L = []; st = .030; dd = d
        for m in range(int(long * g.uniform(.5, 1.) / st)):
            _, j = T.query(q); nn = p.n[j]; q = p.v[j] + nn * thick * .5; L.append(q.copy()); dd = unit(dd * .75 + d * .25 + g.normal(size=3) * .38); dd = unit(dd - nn * (dd @ nn)); q = q + dd * st
            if m % 2 and g.random() < leaves: R = frame(unit(nn + g.normal(size=3) * .45), unit(dd + g.normal(size=3) * .8)); s_ = thick * g.uniform(3.0, 5.2); lf = sheet(np.array([[[-.1, 0, 0], [.1, 0, 0]], [[-.62, .5, .10], [.55, .45, .10]], [[-.40, 1.0, .05], [.42, 1.0, .02]], [[-.05, 1.5, -.12], [.05, 1.5, -.12]]]) * s_, .0016, np.tile(A(0, 0, 1.), (4, 2, 1)), stuff=LEATHER, col=hexc(g.choice(['3d3a20', '4a3820', '2f331d', '55401f'])) * g.uniform(.7, 1.1)); out.append(lf.map(R, L[-1] + nn * thick))
        if len(L) > 3: L = np.array(L); L[1:-1] = (L[:-2] + 2 * L[1:-1] + L[2:]) / 4; t = np.linspace(0, 1, len(L)); w = tube(L, thick * (1 - .72 * t), 5, stuff=WOOD, col=hexc('3a2c20')); out.append(w)
    return join(out)


def seams(p, k, seed=0., f=2.6, wide=.020, more=None):
    """The fire of his heart runs through the stone: it stands in the cracks, bright in the middle; k: how much of it."""
    c = cracks(p.v, f, wide, seed) * smooth(.40, .62, noise(p.v + seed, 1.5)); c = c if more is None else np.maximum(c, more); c = np.clip(c * k, 0, 1); near = .55 * smooth(.35, .75, noise(p.v + seed, 1.5)) * smooth(0, .05, cracks(p.v, f, wide * 5, seed)); h = .24 + .55 * noise(p.v, 4.); p.col = p.col * (1 - near)[:, None]; p.col = p.col * (1 - c[:, None]) + ember(h) * A(1., .82, .35) * c[:, None]; p.glow = c ** 2.4 * np.interp(h, [0, .3, .8], [.30, .22, .10]); return p


def blaze(seed=0, n=26, tall=.34, wide=.11):
    """A fire on a bed of coals: many thin tongues that lean and curl, pale only at the root, sooty at the tips. In three parts, so that they can waver one against the other."""
    g = np.random.default_rng(seed + 7); out = [[], [], []]
    for i in range(n):
        a = i * 2.39996 + g.uniform(-.2, .2); r = wide * np.sqrt((i + .4) / n) * .92; H = tall * (1. - .62 * (r / wide)) * g.uniform(.55, 1.12); b = wide * g.uniform(.050, .105) * (1.15 - .4 * r / wide); t = np.linspace(0, 1, 13); ph = g.uniform(0, TAU); cu = g.uniform(.05, .16) * wide * 1.6; lean = g.uniform(-.25, .25)
        c = np.stack([np.cos(a + lean * t) * r * (1 - .72 * t ** 1.3) + cu * np.sin(t * 6.5 + ph) * t, H * t, np.sin(a + lean * t) * r * (1 - .72 * t ** 1.3) + cu * np.cos(t * 5.7 + ph) * t], 1); w = np.maximum(b * np.interp(t, [0, .12, .30, .55, .80, 1], [.45, .85, 1., .62, .24, .02]), .0012); q = tube(c, np.stack([w, w * .42], 1), 7, ref=(np.cos(a), 0, np.sin(a)), stuff=BONE); u = np.clip(q.v[:, 1] / H, 0, 1); hot = np.clip(.10 + .82 * u + .5 * (r / wide) * .4 + (noise(q.v * [1, .5, 1] + i, 24.) - .5) * .35, 0, 1); hh = np.clip(u + .35 * (r / wide - .4) * .4 + .45 * (noise(q.v * [1, .4, 1] + i, 26.) - .5), 0, 1); q.col = np.stack([np.interp(hh, [0, .22, .52, .76, 1.], c_) for c_ in zip(*[hexc(h_) for h_ in ('ffb040', 'f06c12', '9c2a05', '32100a', '100a09')])], 1); q.glow = np.interp(hh, [0, .22, .52, .76], [.28, .18, .06, 0.]); out[i % 3].append(q)
    coal = []
    for i in range(15): a = i * 2.39996; r = wide * 1.02 * np.sqrt((i + .5) / 15); o = A(np.cos(a) * r, .006 + .012 * g.random(), np.sin(a) * r); q = crystal(o - A(0, .025, 0), unit(g.normal(size=3) + A(0, 1.2, 0)), wide * g.uniform(.34, .52), wide * g.uniform(.14, .22), 5, i, stuff=CLOTH); k_ = smooth(.50, .62, noise(q.v, 34.)); q.col = hexc('151110') * (1 - k_[:, None]) + ember(.30 + 0 * k_) * k_[:, None]; q.glow = k_ * .16; coal.append(q)
    return [join(q) for q in out], join(coal)


def leaf(k, e, seed=0):
    """One half of the gate that he tore open: bars, straps and spikes of iron, and what is left of its oak. Local: x out from the hinge, y up."""
    g = np.random.default_rng(seed + 60); iron = dict(stuff=METAL, slot=3); q = []; W, Y0, Y1 = .66, -.46, .74
    for i, x in enumerate(np.linspace(.03, W, 5)):
        lo = Y0 + .10 * (i / 4) ** 2 + .02 * (i % 2); hi = Y1 - .05 - .30 * (1 - i / 4) ** 2 * 0 + (.12, .05, .15, .02, .20)[i]; q.append(tube(np.array([[e * x, lo, 0], [e * x, hi, 0]]) * k, .0150 * k, 7, n=7, col=(.62, .58, .56), edge=.3, **iron))
        q.append(lathe([(0, -.085), (.025, -.004), (.015, .014)], 7, col=(1., .96, .9), edge=.4, **iron).map(None, (0, 0, 0), k).map(None, P3(e * x, lo, 0) * k)); q.append(lathe([(0, .110), (.024, .010), (.015, -.010)], 7, col=(1., .96, .9), edge=.4, **iron).map(None, (0, 0, 0), k).map(None, P3(e * x, hi, 0) * k))
    for y in (-.30, .02, .34, .60): q.append(tube(np.array([[0, y, .012], [e * (W + .02), y + .01, .012]]) * k, np.array([[.020, .009], [.020, .009]]) * k, 6, n=9, col=(.58, .53, .50), edge=.3, **iron)); q += [_orb((e * x * k, y * k, .024 * k), .013 * k, 6, (1, 1, .7), **iron) for x in np.linspace(.03, W, 5)]
    for i in range(6):      # the oak, torn: every board has another length
        x = .055 + i * .108; a, b = sorted((g.uniform(-.42, -.18), g.uniform(.26, .66))); a, b = (a, b) if i not in (3,) else (.10, .58); n = 12; t = np.linspace(0, 1, n); jag = lambda: g.uniform(-.045, .045, 5)
        u = np.linspace(-.049, .049, 5); lo, hi = a + jag(), b + jag(); V = np.stack([np.stack([e * (x + u), lo + (hi - lo) * t_, 0 * u - .014 + .004 * np.sin(t_ * 5 + i)], 1) for t_ in t]) * k; o = np.zeros_like(V) + A(0, 0, 1.); p = sheet(V, .020 * k, o, ((b - a) * k, .1 * k), stuff=WOOD, slot=0, col=hexc(('4a3524', '56402c', '3e2d20')[i % 3])); end = np.minimum(p.v[:, 1] / k - a, b - p.v[:, 1] / k); burn = smooth(.10, .0, end + .05 * (noise(p.v, 9.) - .5)); p.col = p.col * (1 - .85 * burn)[:, None] * (.75 + .5 * noise(p.v * [6, 1, 6], 5.))[:, None]; p.glow = np.zeros(len(p.v)); q.append(p)
    return join(q)


P3 = lambda x, y, z: A(x, y, z)


@boss
def trum_03(): return knight('trum_03')


@boss
def trum_03_2(): return knight('trum_03_2', True)


def knight(name, rage=False):
    """rage: the vow is broken. The gate he kept shut stands open: its two halves spread behind him like wings, the arch is torn into two horns, fire stands in the towers and runs through his stones."""
    RK = globals()['rock']; FT = 2.5
    def rock(c, tris, *a, **q):
        return RK(c, int(tris * FT), *a, **{**q, 'burn': .95 if rage and tris > 1500 else 0.})
    def bed(p, seed=0., k_=1.):      # what lies between the stones: black mortar, or fire
        n_ = fbm(p.v + seed, 5.); p.col = hexc('1b1917') * (.5 + n_)[:, None]; p.stuff[:] = CLOTH
        if rage: h_ = smooth(.47, .60, n_) * k_ * (.35 + .65 * smooth(.40, .62, noise(p.v + 5., 26.))); p.col = p.col * (1 - h_[:, None]) + ember(.35 + .5 * noise(p.v, 6.)) * A(1., .72, .22) * h_[:, None]; p.glow = h_ * .15
        return p
    lava = lambda p, seed=0.: seams(p, .95, seed, 2.3, .013) if rage and p is not None else p
    h = Human(3.30, wide=1.30, limb=1.30, headk=1.34, leg=.98, seed=31, arm=1.06); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; P = lambda x, y, z: A(x, y, z) * k; U = lambda x, y, z: A(x * k, up(y), z * k); g = np.random.default_rng(3); z = k * h.limb; res = .0050 * k
    # ---- what is left of the man between the stones: dark mail
    h.trousers(col='34353a', low=.12, amp=.5, grow=-.010 * k); h.shirt(.010 * k, .96, .004, .92, col='34353a', amp=.6, tris=5000); hush(sk, M.parts[0], [], 4)
    for q in M.parts: q.col *= (.75 + .5 * (np.sin(q.v[:, 1] * 150) * np.sin((q.v[:, 0] + q.v[:, 2]) * 130) > 0))[:, None]
    # ---- breastplate, broken open over the heart
    HEART = U(.070, 1.295, .125); c = h.trunk.like(); c.d -= .040 * k; c.ball(U(0, 1.29, .085), A(.150, .150, .085) * k, .06 * k); c.ball(U(0, 1.29, -.075), A(.150, .150, .075) * k, .06 * k); x, y, zz = c.grid(); c.d = np.maximum(c.d, np.float32(up(1.135) + .05 * k * np.abs(x) / (.2 * k) * 0 - y)); c.d = np.maximum(c.d, np.float32(-(np.sqrt((np.abs(x) - .262 * k) ** 2 + (y - up(1.36)) ** 2 * .55) - .085 * k))); c.d = np.maximum(c.d, np.float32(y - up(1.475)))
    c.path([U(0, 1.45, .13), U(0, 1.30, .175), U(0, 1.15, .13)], [.012 * k, .016 * k, .012 * k], .03 * k)      # a keel down the breast
    c.bend(lambda p: .014 * np.exp(-((np.abs(np.linalg.norm((p - U(0, 1.60, .1)) * [1, 1, 0], axis=1) - .34 * k)) / .012) ** 2) * (p[:, 2] > 0)); c.ball(HEART + P(0, 0, .050), A(.062, .072, .075) * k * (1.32 if rage else 1), .006, '-')
    for a in np.arange(7) / 7 * TAU + .3: L_ = g.uniform(.07, .13) * (1.5 if rage else 1); q = [HEART + P(np.cos(a) * r_ + .012 * np.sin(r_ * 90 + a), np.sin(a) * r_, .02) for r_ in (.03, L_ * .7, L_)]; [c.put(lambda X, Y, Z, u=u, v=v: np.sqrt(np.maximum((X - u[0] - (v[0] - u[0]) * (t_ := np.clip(((X - u[0]) * (v[0] - u[0]) + (Y - u[1]) * (v[1] - u[1])) / ((v[:2] - u[:2]) @ (v[:2] - u[:2])), 0, 1))) ** 2 + (Y - u[1] - (v[1] - u[1]) * t_) ** 2, 0)) - .010 * (1.2 - t_ * .5) + 9. * (Z < .05), np.minimum(u, v) - .2, np.maximum(u, v) + .2, 0, '-') for u, v in zip(q, q[1:])]
    c.d = np.maximum(c.d, np.float32((np.abs(c.grid()[0]) - (.212 + .10 * np.maximum(c.grid()[1] / k - up(1.22) / k, 0)) * k) * .95)); core = c.like(); core.d = c.d + .020 * k;      # his flanks are hewn flat: there the elbows pass
    M.add(bed(lump(core.part(5200, stuff=CLOTH), 300)), 'chest', soft=0); ax_ = U(0, 1.135, 0); HR = (.066 if not rage else .086) * k
    def broken(q, i, j):      # the stones round the heart are split off
        w_ = q - HEART; w_[2] = 0; l_ = np.linalg.norm(w_); return [(-w_ / max(l_, 1e-6), HEART + w_ / max(l_, 1e-6) * HR)] if q[2] > .04 * k and l_ < .20 * k else ()
    M.add(lava(mason(rays(c, ax_), ax_, [(y_ * k, (y_ + .0665) * k) for y_ in np.arange(5) * .0675 + .001], .135 * k, .060 * k, 101, cuts=broken, moss=.45, off=.010 * k, bevel=.006 * k), 1.), 'chest', soft=0)
    M.add(_orb(HEART + P(0, 0, .004), (.060 if rage else .046) * k, 18, (1, 1.15, .6), stuff=GLOW, col=hexc(AMBER), glow=1.), 'chest', soft=0); a = np.arange(24) / 24 * TAU; ring = lambda r, zz_: np.stack([np.cos(a) * r, np.sin(a) * r * 1.12, 0 * a + zz_], 1) * k + HEART
    M.add(join([tube(ring(.052, .040), .006 * k, 6, closed=True, stuff=METAL, slot=3)] + [tube([HEART + P(np.cos(b) * .037, np.sin(b) * .041, .040), HEART + P(np.cos(b) * .052, np.sin(b) * .058, .040)], .0032 * k, 5, stuff=METAL, slot=3) for b in np.arange(12) / 12 * TAU] + [tube([HEART + P(0, 0, .050), HEART + P(*q, .046)], .0036 * k, 5, stuff=METAL, slot=3) for q in ((.030, .012), (-.006, .044))]), 'chest', soft=0)      # a clock hand and its hours
    for i, (y0, y1, gr, b) in enumerate(((1.075, 1.150, .040, 'spine'), (1.015, 1.090, .046, 'spine'), (.940, 1.030, .054, 'hips'))):
        c = h.trunk.like(); c.d -= gr * k; y = c.grid()[1]; c.d = np.maximum(c.d, np.float32(np.maximum(up(y0) - y, y - up(y1)))); o_ = U(0, y0, 0); full_ = h.trunk.like(); full_.d -= gr * k; full_.d = np.maximum(full_.d, np.float32((np.abs(full_.grid()[0]) - .214 * k) * .95)); core = c.like(); core.d = c.d + .016 * k; M.add(bed(core.part(900, stuff=CLOTH), i + 3.), b, soft=0); M.add(lava(mason(rays(full_, o_), o_, [(.003 * k, up(y1) - up(y0) - .012 * k)], .125 * k, .045 * k, 140 + i * 9 + i % 2, moss=.2, off=.008 * k, bevel=.006 * k), 4. + i), b, soft=0)
    # ---- helm: a tower keep of a helmet, its crest broken off, two lights behind the slit
    PL = np.array([(0, .134), (.072, .100), (.108, .030), (.108, -.052), (.060, -.114), (-.060, -.114), (-.108, -.052), (-.108, .030), (-.072, .100)]); at = lambda i_, y_, f_=1., o_=0.: A(PL[i_ % 9][0] * f_ + unit(PL[i_ % 9])[0] * o_, y_, PL[i_ % 9][1] * f_ + unit(PL[i_ % 9])[1] * o_)
    def pane(i_, y0, y1, f0=1., f1=1., o_=0., th=.016, u0=0., u1=1., y0b=None, y1b=None, **q_):      # one plate of the helm between two of its nine corners, from u0 to u1
        L = lambda u, y_, f_, o__: at(i_, y_, f_, o__) * (1 - u) + at(i_ + 1, y_, f_, o__) * u; g_ = .0011 / max(np.linalg.norm(PL[(i_ + 1) % 9] - PL[i_]), .01); a_, b_ = u0 + g_, u1 - g_; return ashlar([[[L(u, y_, f_, o_ - th), L(u, y_, f_, o_)] for y_, f_ in ((lo_, f0), (hi_, f1))] for u, lo_, hi_ in ((a_, y0, y1), (b_, y0 if y0b is None else y0b, y1 if y1b is None else y1b))], q_.pop('seed', i_ * 13 + int(y0 * 900)), bevel=q_.pop('bevel', .0028), inner=True, cell=.017, col=q_.pop('col', '5e5d59'), moss=.10, rough=.008, edge=.0050, chip=.30, **q_)
    he = []; low = {8: (-.060, -.098), 0: (-.098, -.060), 1: (-.060, -.040), 7: (-.040, -.060)}
    for i_ in (8, 0):      # his face: a keel, two bands, and between them bars with the breaths between
        a_, b_ = low[i_]; he += [pane(i_, .088, .1115), pane(i_, a_, .020, y0b=b_)]; he += [pane(i_, .0205, .0875, u0=u, u1=u + .150, th=.012, seed=300 + i_ + int(u * 50), bevel=.0018) for u in np.arange(5) * .205 + .0125]
    he += [pane(i_, low[i_][0], .1115, y0b=low[i_][1]) for i_ in (1, 7)] + [pane(i_, -.040, .1115) for i_ in (2, 6)] + [pane(i_, -.045, .1115) for i_ in (3, 4, 5)]
    he += [pane(i_, .1115 if i_ in (3, 4, 5) else .1365, .188) for i_ in range(9)] + [pane(i_, .189, .245, 1., .74) for i_ in range(9)] + [pane(i_, .246, .278, .73, .34) for i_ in range(9)] + [ashlar([[[A(x_, y_, z_) for z_ in (-.046, .050)] for y_ in (.262, .287)] for x_ in (-.040, .040)], 77, bevel=.004, cell=.014, col='5e5d59', moss=.3, edge=.005)]
    he += [pane(i_, .1375, .1590, o_=.0085, th=.013, seed=400 + i_, col='4c4b48') for i_ in (6, 7, 8, 0, 1, 2)]      # the brow stands out over the slit
    he += [pane(i_, .012, .1100, u0=(.42 if i_ == 1 else .0), u1=(1. if i_ == 1 else .58), o_=.0075, th=.012, y0b=(-.060 if i_ == 1 else .040), y1b=(.1100 if i_ == 1 else .080), seed=420 + i_, col='4c4b48') for i_ in (1, 7)] + [pane(i_, -.052, .1100, o_=.0075, th=.012, u0=(0. if i_ == 2 else .35), u1=(.65 if i_ == 2 else 1.), seed=430 + i_, col='4c4b48') for i_ in (2, 6)]      # cheek plates, hung over the walls
    kz = lambda y_: .134 + (.004 if y_ < .13 else .010); he.append(ashlar([[[A(x_, y_, kz(y_) - .018), A(x_ * .45, y_, kz(y_) + .010)] for y_ in (-.104, .166)] for x_ in (-.0125, .0125)], 78, bevel=.0025, cell=.0125, col='4c4b48', moss=0., edge=.005, rough=.004))      # the bar over nose and mouth: with the slit it makes his cross
    HH = [pane, he]; co_ = Clay((-.14, -.10, -.14), (.14, .30, .14), .007); co_.cone((0, -.03, -.012), (0, .19, -.012), .076, .078, 0); q = co_.part(700, stuff=CLOTH); q.col = q.col * 0 + hexc('0b0a09'); h.onhead(q); p = join([q for q in he if q is not None]); h.onhead(p)
    riv = [at(i_, y_, 1., o_) * (1 - u) + at(i_ + 1, y_, 1., o_) * u for i_ in (6, 7, 8, 0, 1, 2) for u in (.2, .5, .8) for y_, o_ in ((.1482, .0088),)] + [at(i_, y_) * (1 - u) + at(i_ + 1, y_) * u for i_ in (8, 0) for u in (.18, .5, .82) for y_ in (.100, -.030 + 0 * u)] + [A(0, y_, .1455) for y_ in (.08, .03, -.03, -.08)]; h.onhead(join([_orb(q_, .0046, 7, (1, 1, .8), stuff=METAL, slot=3, col=(.62, .55, .5)) for q_ in riv]))
    w = np.linspace(.25, 1.75, 17); q = np.stack([0 * w, .180 + .108 * np.sin(w * PI / 2 + .35), .115 * np.cos(w * PI / 2 + .35)], 1).repeat(9, 0) + g.normal(size=(153, 3)) * [.007, .004, .006]; o = unit(q - A(0, .15, 0)); h.onhead(locks(q, o * .8 + A(0, .1, -.55) + g.normal(size=(153, 3)) * .12, .125 * g.uniform(.45, 1.1, 153), .0085, .5, 4, 4, (0, -.8, -.6), .5, .05, 9, slot=2, col=(.62, .55, .52), tipcol=(.28, .25, .24), vary=.35, stuff=HAIR))      # what is left of a red crest
    h.onhead(_strip([(-.074, .124), (.074, .124)], .084, .022)); [h.onhead(_orb((e * .036, .124, .097), .0098, 12, (1.5, .75, .6), stuff=GLOW, col=hexc(AMBER), glow=1.)) for e in (1, -1)]
    o_ = U(0, 1.455, -.018); M.add(lava(mason(lambda a, y, i: (.128 - .10 * (y / k)) * k * (1 + .06 * np.cos(a)), o_, [(.0, .050 * k)], .080 * k, .045 * k, 160, moss=.5, bevel=.006 * k, off=.008 * k), 8.), 'chest', soft=0)      # the collar
    # ---- arms and legs: every plate goes with one bone
    lim = lambda a_, b_: Clay(np.minimum(a_, b_) - .16 * k, np.maximum(a_, b_) + .16 * k, res * .85); S, E, H_ = J['arm'], J['fore'], J['hand']; d, d2 = h.d, h.d2; off_ = lambda c_, q, n: np.float32((np.stack(np.meshgrid(*c_.ax, indexing='ij'), -1) - q) @ n)
    fr_of = lambda a_, b_: np.stack([unit(np.cross(unit(b_ - a_), A(0, 0, 1))), unit(b_ - a_), unit(np.cross(unit(np.cross(unit(b_ - a_), A(0, 0, 1))), unit(b_ - a_)))], 1)
    def wall(a_, b_, beds, prof, n_, bone, seed, deep=.028, squash=1., flat=None, **q_):      # courses of stones round a limb from a_ to b_; prof: its radius along it
        L_ = np.linalg.norm(b_ - a_); R_ = fr_of(a_, b_); xs = np.linspace(0, 1, len(prof)); rad = lambda a, y, i: np.interp(y / L_, xs, prof) * z / np.hypot(np.sin(a), np.cos(a) / squash); core = tube([a_ + (b_ - a_) * (beds[0][0] + .01), a_ + (b_ - a_) * (beds[-1][1] - .01)], np.interp([beds[0][0], beds[-1][1]], xs, prof) * z * .86, 12, n=5); M.add(bed(core, seed), bone, soft=0, mirror=True); p = mason(rad, a_, [(u * L_, v * L_) for u, v in beds], TAU * np.mean(prof) * z / n_, deep * z, seed, R=R_, bevel=.0055 * k, off=.006 * k, cuts=(lambda q, i, j: [(flat[0], flat[1])]) if flat else None, **q_); M.add(lava(p, seed % 9), bone, soft=0, mirror=True)
    wall(S, E, ((.10, .42), (.43, .72), (.73, .90)), (.072, .070, .066, .062), 6, 'armL', 200)
    nU = A(.766, .643, 0); M.add(lava(cobble(E + nU * .010 * z, A(.043, .045, .050) * z, 210, 17, flat=[(-nU, .032 * z)]), 2.), 'foreL', soft=0, mirror=True); M.add(cobble(E + P(.004, -.010, -.028), A(.021, .024, .026) * z, 211, 11), 'foreL', soft=0, mirror=True)
    wall(E, H_, ((.20, .47), (.48, .74), (.75, .97)), (.049, .050, .051, .052, .061), 6, 'foreL', 220, flat=(-nU, E - nU * .050 * z))
    # gauntlets: old leather, a plate of stone on every joint, four knuckles like the stones of a road, a broad cuff
    h.hands('2e2823', glove=True, grow=.0045 * k, tris=6000); bn = A(.766, .643, 0); bn = unit(bn - d2 * (bn @ d2)); side_ = unit(np.cross(bn, d2)); side_ = side_ if side_[2] > 0 else -side_
    def plate(bone, a_, b_, r_, w_=1.06, lift=.62, thick=.85, sd=0.):      # a small stone on the back of one joint
        t_ = b_ - a_; L_ = np.linalg.norm(t_); t_ = t_ / L_; o_ = bn - t_ * (bn @ t_); o_ = unit(o_); X_ = np.stack([np.cross(t_, o_), t_, o_], 1); q = box((0, 0, 0), (r_ * 2 * w_, L_ * .92, r_ * thick), None, r_ * .30, stuff=CLOTH); q.v[:, 2] += r_ * .22 * (1 - (q.v[:, 0] / (r_ * w_)) ** 2); q = q.map(X_, (a_ + b_) / 2 + o_ * r_ * lift); aged(q, PALE, 70. + sd, .1, bow=(np.abs(q.v - q.v.mean(0)).max(1) > 0) * .35); M.add(q, bone, soft=0, mirror=True)
    for i_, fn_ in enumerate(('f_index', 'f_middle', 'f_ring', 'f_pinky')):
        for j_ in (1, 2, 3):
            b_ = '%s_%02d_L' % (fn_, j_); b_ = {'f_middle_01_L': 'fingL', 'f_middle_02_L': 'fing2L'}.get(b_, b_); a1, a2, r1, _r = sk.cap[b_]; plate(b_, a1, a2, r1 + .0045 * k, sd=i_ + j_ * .3)
            if j_ == 1: c = Clay(a1 - .03 * k, a1 + .03 * k, .0026 * k); c.block(a1 + bn * .012 * k, A(.0105, .013, .010) * k, .003 * k, 0, '+', np.stack([side_, d2, bn], 0)); q = crisp(c.part(260, stuff=CLOTH)); aged(q, WARM, 80. + i_, .0); M.add(q, 'handL', soft=0, mirror=True)
    for j_ in (1, 2, 3): b_ = 'thumb_%02d_L' % j_; b_ = {'thumb_01_L': 'thumbL'}.get(b_, b_); a1, a2, r1, _r = sk.cap[b_]; plate(b_, a1, a2, r1 + .0045 * k, sd=9 + j_)
    c = Clay(H_ - .12 * k, H_ + .14 * k, .0032 * k); c.block(H_ + d2 * .040 * k + bn * .022 * k, A(.040, .036, .0085) * k, .004 * k, 0, '+', np.stack([side_, d2, bn], 0)); c.block(H_ + d2 * .006 * k + bn * .026 * k, A(.030, .016, .010) * k, .003 * k, 0, '+', np.stack([side_, d2, bn], 0)); M.add(rock(c, 900, PALE, 18., amp=.005, crack=.004, cf=5., moss=.2, size=.05), 'handL', soft=0, mirror=True)
    T, N, F, O = J['thigh'], J['shin'], J['foot'], J['toe']
    wall(T + P(.012, 0, .004), N + P(0, 0, .006), ((.10, .34), (.35, .60), (.61, .84)), (.112, .110, .100, .090, .084), 7, 'thighL', 230, deep=.034, moss=.3)
    M.add(lava(cobble(N + P(0, .0, .014), A(.076, .070, .078) * z, 240, 18), 3.), 'shinL', soft=0, mirror=True); M.add(cobble(N + P(0, .008, .075), A(.036, .040, .040) * z, 241, 11), 'shinL', soft=0, mirror=True)
    wall(N, F, ((.17, .42), (.43, .68), (.69, .93)), (.070, .078, .080, .072, .070), 6, 'shinL', 250, deep=.032, moss=.6)
    c = Clay((F[0] - .14 * k, -.02, -.16 * k), (F[0] + .14 * k, .22 * k, .28 * k), res * .8); c.block((F[0] + .004 * k, .048 * k, .045 * k), (.068 * k, .050 * k, .125 * k), .035 * k, 0); c.ball((F[0] + .006 * k, .040 * k, .150 * k), (.070 * k, .046 * k, .075 * k), .03 * k); c.cone(F + P(0, -.01, 0), F + P(.002, -.04, .10), .058 * z, .040 * z, .03 * k); c.d = np.maximum(c.d, np.float32(.004 - c.grid()[1])); [c.block((F[0], .10 * k, q * k), (.12 * k, .09 * k, .0035 * k), .001, .002, '-', rot((1, 0, 0), -.35)) for q in (.055, .095)]; p = rock(c, 3400, PALE, 17., moss=.95); p.v[:, 1] = np.maximum(p.v[:, 1], .003); M.add(p, w=None, bind=['footL', 'toeL'], eps=.02, mirror=True)
    # ---- the towers on his shoulders; the right one is a ruin
    def tower(e, ruin):
        o = A(e * .315 * k, up(1.455), -.030 * k); r = .142 * k; nb = unit(A(-.75, .85, .35)); PR = (.62, .84, .95, .97, .97, 1.10, 1.16, 1.18); BD = [(-.150, -.108), (-.107, -.058), (-.057, -.006), (-.005, .046), (.047, .094), (.095, .122), (.123, .163), (.164, .222)]
        rad = lambda a, y, i: r * (PR[i] if i > 1 else np.interp(y / k, (-.155, -.055), (.52, .95))); c = Clay(o - P(.20, .19, .20), o + P(.20, .16, .20), .009 * k); c.cone(o + P(0, -.120, 0), o + P(0, .02, 0), r * .50, r * .84, 0); c.cone(o, o + P(0, .11, 0), r * .84, r * .84, 0); c.d = np.maximum(c.d, np.float32(c.grid()[1] - o[1] - .124 * k))
        if ruin: G3 = np.stack(np.broadcast_arrays(*c.grid()), -1) - o; c.d = np.maximum(c.d, np.float32(G3 @ nb - .100 * k))
        gone = lambda q_, i, j: (i == 7 and j % 2 == 1) or (ruin and (q_ - o) @ nb > .150 * k) or (ruin and i == 7 and j % 3 == 0); cuts = (lambda q_, i, j: [(nb + A(.1, 0, .2) * ((j * 7) % 5 - 2) * .12, o + nb * (.128 + .012 * ((j * 5 + i) % 4)) * k)] if (q_ - o) @ nb > .060 * k else ()) if ruin else None
        WN = (.15, 2.2, -1.9); p = lava(mason(rad, o, [(a_ * k, b_ * k) for a_, b_ in BD], [.095 * k] * 5 + [.075 * k, .085 * k, TAU * 1.16 * r / 14], .042 * k, 300 + 100 * ruin, gone=gone, cuts=cuts, slots=[(b, -.057 * k, .094 * k, .0125 * k) for b in WN], bevel=.0055 * k, off=.007 * k, moss=.7), 5. + e); q = [bed(c.part(1600, stuff=CLOTH), 7. + e, .8), p]
        for b in (.15, 2.2, -1.9): D = A(np.sin(b), 0, np.cos(b)); q.append(box(o + P(0, .018, 0) + D * r * .865, (.026 * k, .146 * k, .006), frame(D), .001, stuff=GLOW, col=hexc('ff9838'), glow=.75))      # light stands in the slits
        top_ = o + P(0, .128 if not ruin else .070, 0)
        if rage: p.col *= (1 - .72 * smooth(.02, .16, (p.v[:, 1] - o[1]) / k) * smooth(.30, .62, noise(p.v, 4.)))[:, None]; fl, coal = blaze(int(5 + e), 46, .46 if not ruin else .36, .112); q.append(coal.map(None, (0, 0, 0), k).map(None, top_)); FIRES[e] = [f_.map(None, (0, 0, 0), k).map(None, top_) for f_ in fl]; TOP[e] = top_
        q.append(ivy(p, 6, .62, int(31 + e), .0052 * k))
        return o, r, join(q)
    FIRES, TOP = {}, {}; pad(sk, M)
    for S_, e in (('L', 1), ('R', -1)): sk.add('thap' + S_, 'clavi' + S_, J['arm'] * A(e, 1, 1), J['arm'] * A(e, 1.1, 1), .1)
    pad(sk, M); TW = {}
    for S_, e in (('L', 1), ('R', -1)): o, r, p = tower(e, e < 0); M.add(p, 'thap' + S_, soft=0); TW[S_] = (o, r, p)
    for S_, e in (('L', 1), ('R', -1)):
        for i, q in enumerate(FIRES.get(e, [])): n_ = 'lua%s%d' % (S_, i); sk.add(n_, 'thap' + S_, TOP[e], TOP[e] + P(0, .2, 0), .03); pad(sk, M); M.add(q, n_, soft=0)
    def lights_on(at, b, hs, sd):
        for i, (q, H) in enumerate(zip(at, hs)): M.add(candle(H, .021, fire='ffb050', glow=1.).map(rot((0, 1, 0), i * 2. + sd), q), b, soft=0)
    oL, oR = TW['L'][0], TW['R'][0]; lights_on([oL + P(np.sin(b) * .070, .148, np.cos(b) * .070) for b in (.3, 1.7, 3.3, 4.9)], 'thapL', (.20, .09, .15, .05), 1.); qR = oR + P(.045, 0, .060); vR = TW['R'][2].v; qR[1] = vR[np.linalg.norm((vR - qR)[:, [0, 2]], axis=1) < .045, 1].max() - .020; lights_on([qR], 'thapR', (.13,), 2.)
    # ---- the arch behind his head, with nine wedge stones, and the bell without a tongue
    AZ = -.235; pts = np.array([(.205, 1.13), (.215, 1.40), (.215, 1.62), (.190, 1.78), (.130, 1.93), (0, 2.06)]); lft = curve([(q[0], q[1], 0) for q in pts], 40); line = np.r_[lft, (lft * [-1, 1, 1])[::-1][1:]]; c = Clay(U(-.34, 1.03, AZ - .12), U(.34, 2.24, AZ + .12), res); L3 = np.stack([line[:, 0] * k, up(line[:, 1]), 0 * line[:, 0] + AZ * k], 1); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L3, axis=0), axis=1))]
    X, Y, Z_ = c.grid(); BITE = unit(A(1, -.55, .3)); lay_ = lambda u: np.array([np.interp(u, s_, L3[:, i]) for i in range(3)])
    def rib(u0, u1, seed, wd=.054, dz=.062, cuts=()):      # one wedge stone of the arch, between two places along it
        e_ = [(lay_(u), unit(np.cross(unit(lay_(min(u + .02, s_[-1])) - lay_(max(u - .02, 0))), A(0, 0, 1)))) for u in (u0 + .0022 * k, u1 - .0022 * k)]; return ashlar([[[q_ + n_ * a_ * wd * k + A(0, 0, z_ * dz * k) for z_ in (-1, 1)] for q_, n_ in e_] for a_ in (-1, 1)], seed, bevel=.0050 * k, moss=1., cuts=cuts, chip=.30)
    def bite(q): return [(-BITE, U(-.17, 1.955, AZ) - BITE * .035 * k)] if q[0] < -.05 * k and q[1] > up(1.80) else ()
    nR = 26; us = s_[-1] * (np.arange(nR + 1) + .0) / nR; ga = np.random.default_rng(12); us[1:-1] += ga.uniform(-.012, .012, nR - 1) * k; ribs = [(rib(us[i], us[i + 1], 500 + i, .054 * ga.uniform(.93, 1.06), .062 * ga.uniform(.92, 1.08), bite(lay_((us[i] + us[i + 1]) / 2))), lay_((us[i] + us[i + 1]) / 2)) for i in range(nR)]
    brick_ = lambda c_, h_, sd: ashlar([[[c_ + P(a_ * h_[0], b_ * h_[1], c__ * h_[2]) for c__ in (-1, 1)] for b_ in (-1, 1)] for a_ in (-1, 1)], sd, bevel=.007 * k, moss=.6, chip=.35); more = [(brick_(U(e * .215, 1.60, AZ), (.076, .020, .078), 540 + e), U(e * .215, 1.60, AZ)) for e in (1, -1)] + [(brick_(U(e * .195, y_, -.17), (.038, .032, .083), 545 + e + int(y_ * 10)), U(e * .195, y_, -.17)) for e in (1, -1) for y_ in (1.20, 1.40)] + ([] if rage else [(brick_(U(0, 2.085, AZ), (.050, .062, .076), 560), U(0, 2.072, AZ))])
    ribs = [q for q in ribs + more if q[0] is not None]; core_ = lambda e=0: bed(tube(L3[4:-4] if not e else L3[(L3[:, 0] * e > .045 * k)], .040 * k, 8), 9.)
    TURN_ = .10; HUB = {e: U(e * .215, 1.15, AZ) for e in (1, -1)}; horn = lambda v, e: (v - HUB[e]) @ rot((0, 0, 1), -e * TURN_).T + HUB[e]
    if rage:      # torn apart at the top: two horns that lean away from each other, each on its own bone
        for S_, e in (('L', 1), ('R', -1)): sk.add('vom' + S_, 'chest', HUB[e], horn(U(e * .05, 2.0, AZ), e), .1)
        pad(sk, M)
        for S_, e in (('L', 1), ('R', -1)):
            q = lava(join([core_(e)] + [a_ for a_, b_ in ribs if b_[0] * e > .050 * k]), 30. + e); q.v = horn(q.v, e); q.n = unit(q.n @ rot((0, 0, 1), -e * TURN_).T); M.add(q, 'vom' + S_, soft=0)
    p = join([a_ for a_, b_ in ribs] + ([] if rage else [core_()]))
    None if rage else M.add(p, 'chest', soft=0); tops = lambda x_: U(x_, 1.2, AZ) * A(1, 0, 1) + A(0, p.v[(np.abs(p.v[:, 0] - x_ * k) < .030) & (np.abs(p.v[:, 2] - AZ * k) < .05), 1].max() - .055 * (x_ > 0) - .012, 0); 
    if rage: [lights_on([horn(tops(e * x_), e)], 'vom' + S_, (H,), 4. + x_) for S_, e, x_, H in (('L', 1, .14, .16), ('L', 1, .205, .08), ('R', -1, .19, .13), ('R', -1, .212, .08))]
    else: lights_on([tops(0) + P(-.022, 0, 0), tops(0) + P(.026, 0, .02), tops(.14), tops(.205)], 'chest', (.16, .08, .11, .07), 4.)
    topb = U(0, 1.985, AZ + .01) if not rage else horn(U(.085, 1.90, AZ), 1) + P(0, 0, .02); cb = sk.chain('chuong', 'vomL' if rage else 'chest', [topb, topb + P(0, -.23, 0)], .05, kind='hang', stiff=12., drag=.5, grav=5.); pad(sk, M); bl = lathe([(0, 0), (.030, -.004), (.062, -.030), (.072, -.090), (.088, -.150), (.118, -.200), (.122, -.216), (.108, -.216), (.076, -.150), (0, -.06)], 22, stuff=BONE, col=hexc('8e8a80')); bl.v[:, :] *= k * .92; weather(bl, '8b867c', .7, 40., 4., .06, .8, MOSS); M.add(join([bl.map(None, topb + P(0, -.018, 0)), tube([topb + P(0, .03, 0), topb + P(0, -.03, 0)], .014 * k, 8, stuff=METAL, slot=3)]), cb[0], soft=0)
    # ---- the portcullis, in its groove behind the arch
    sk.add('cong', 'chest', U(0, 1.45, AZ - .085), U(0, 1.0, AZ - .085), .1); pad(sk, M); iron = dict(stuff=METAL, slot=3); gz = AZ - .085; bars = []
    for i, x_ in enumerate(np.linspace(-.185, .185, 5)): hi = 1.80 - .55 * abs(x_); lo = .72 + .02 * (i % 2); bars.append(tube([U(x_, lo, gz), U(x_, hi, gz)], np.array([[.0135, .0135], [.0135, .0135]]) * k, 6, n=5, col=(.75, .70, .66), edge=.3, **iron)); bars.append(lathe([(0, -.075), (.021, -.004), (.0135, .012)], 6, col=(1., .96, .9), edge=.4, **iron).map(None, (0, 0, 0), k).map(None, U(x_, lo, gz)))
    for y_ in np.linspace(.80, 1.66, 7): bars.append(tube([U(-.20, y_, gz + .012), U(.20, y_, gz + .012)], np.array([[.016, .008], [.016, .008]]) * k, 6, n=5, col=(.68, .62, .58), edge=.3, **iron)); bars += [lathe([(0, .012), (.008, .009), (.012, 0)], 7, **iron).map(rot((1, 0, 0), -PI / 2), (0, 0, 0), k).map(None, U(x_, y_, gz - .008)) for x_ in np.linspace(-.185, .185, 5)]
    if rage:
        bars = []; HX = .235
        for S_, e in (('L', 1), ('R', -1)):
            o = U(e * HX, 1.36, AZ - .075); Rl = rot((0, 1, 0), e * .42) @ rot((0, 0, 1), e * .20); X_ = Rl @ A(e, 0, 0); sk.add('canh1' + S_, 'cong', o, o + X_ * .33 * k, .1); sk.add('canh2' + S_, 'canh1' + S_, o + X_ * .33 * k, o + X_ * .68 * k, .1); pad(sk, M); q = leaf(k, e, int(e + 1)); ru = smooth(.50, .75, fbm(q.v, 4.))[:, None] * (q.stuff == METAL)[:, None]; q.col = q.col * (1 - .7 * ru) + hexc('7a4526') * .7 * ru; x_ = np.abs(q.v[:, 0]) / k; w = np.zeros((len(q.v), len(sk.names))); f_ = smooth(.30, .36, x_); w[:, sk.i('canh1' + S_)] = 1 - f_; w[:, sk.i('canh2' + S_)] = f_; M.add(q.map(Rl, o), w=w)
            bars += [tube([U(e * .215, y_, AZ - .02), o + A(0, up(y_) - up(1.36), 0)], .020 * k, 7, n=4, col=(.6, .56, .54), edge=.3, **iron) for y_ in (1.20, 1.52)]
    pc = join(bars); ru = smooth(.45, .70, fbm(pc.v, 4.))[:, None]; pc.col = pc.col * (1 - .75 * ru) + hexc('7a4526') * .75 * ru; M.add(pc, 'cong', soft=0)
    # ---- cloth: the colours of his order, almost gone
    torn = lambda q: .16 * np.interp((q % TAU) / TAU, np.linspace(0, 1, 46), np.random.default_rng(5).random(46)) + .10 * np.interp((q % TAU) / TAU, np.linspace(0, 1, 15), np.random.default_rng(6).random(15))
    for a0, a1, y1, sd in ((-.32, .32, .34, 0), (PI - .55, PI + .55, .30, 1)):
        h.skirt(up(1.00), up(y1), .10 * k, 5, .014 * k, 'ffffff', grow=.052 * k, rows=26, cols=34, slot=2, thick=.012, a0=a0, a1=a1, edgefn=torn); q = M.parts[-1]; q.col = q.col * (.30 + .55 * fbm(q.v, 2.2)[:, None]) * (1 - .55 * smooth(.50, .72, noise(q.v * [6, .8, 6], 2.)))[:, None]; lo = smooth(.80 * k, .20 * k, q.v[:, 1] + .25 * noise(q.v, 5.))[:, None]; q.col = q.col * (1 - .7 * lo) + hexc('3b3428') * .7 * lo; an_ = np.arctan2(q.v[:, 0], q.v[:, 2] * (1 if a0 < 1 else -1)); y_ = (q.v[:, 1] - .62 * k) / k; em = np.maximum(smooth(.020, .012, np.abs(np.hypot(an_ * .30, y_) - .085)), smooth(.018, .010, np.minimum(np.abs(an_ * .30), np.abs(y_ - .02)) + 9 * (np.hypot(an_ * .30, y_) > .085))) * smooth(.35, .55, noise(q.v, 13.)); q.col = q.col * (1 - .75 * em[:, None]) + hexc('9a8a5c') * .75 * em[:, None]
    bl_, pb, nb = h.band(h.trunk, up(.985), .034 * k, .014 * k, '3f2c20', 'hips', lift=.062 * k); h.buckle(pb[0], nb[0], .030 * k, IRON, 'hips')
    for S_, e, L in (('L', 1, .42), ('R', -1, .46)):
        an_ = .95 if e == 1 else 2.35; o = TW[S_][0]; D = A(e * np.sin(an_), 0, np.cos(an_)); sd_ = A(D[2], 0, -D[0]); q0 = o + P(0, .085, 0) + D * .172 * k;      # behind the shoulder, where the sword arm does not go through the cloth
        ribbon(sk, M, 'co' + S_, 'thap' + S_, [q0 + P(0, -L / 4 * i, 0) + D * .010 * k * min(i, 1) for i in range(5)], .060 * k, .010, side=sd_, slot=2, col=(.95, .9, .86), n=20, cols=9, tatter=.22, wave_=.02, seed=int(9 + e), spring=dict(stiff=7., drag=.6, grav=4.)); q = M.parts[-1]; q.col = q.col * (.30 + .55 * fbm(q.v, 2.6)[:, None]) * (1 - .5 * smooth(.5, .7, noise(q.v * [6, .8, 6], 2.5)))[:, None]; M.add(tube([q0 + P(0, .004, 0) - sd_ * .072 * k, q0 + P(0, .004, 0) + sd_ * .072 * k], .010 * k, 7, **iron), 'thap' + S_, soft=0); [M.add(tube([q0 + sd_ * j_ * k, o + P(0, .080, 0) + sd_ * j_ * k + D * .09 * k], .009 * k, 6, **iron), 'thap' + S_, soft=0) for j_ in (-.05, .05)]
    HANG = [cb[0], 'coL1', 'coR1']; fires = []
    for S_, e in (('L', 1), ('R', -1)): o = TW[S_][0]; ring_ = tube(np.stack([np.cos(a) * .030, np.sin(a) * .036 - .03, 0 * a], 1) * k, .007 * k, 6, closed=True, col=(.8, .76, .7), **iron); HANG.append(hung(sk, M, 'xich' + S_, 'thap' + S_, o + P(e * .125, .03, -.105), .20 * k, ring_, 2, lambda a_, b_: links([a_, b_], .046, .0095, col=(.72, .68, .62)), dict(stiff=11., drag=.55, grav=5.))[0])
    # ---- the sword: steel under a crust of plaster that breaks off
    bw = [(-.050, .10), (-.052, .60), (-.046, .98), (0, 1.16), (.046, .98), (.052, .60), (.050, .10)]; o_ = np.array(bw); o_ = np.stack([np.interp(np.linspace(0, 6, 60), np.arange(7), o_[:, i]) for i in (0, 1)], 1); st = slab(o_ * k, .030 * k, .010 * k, stuff=METAL, slot=3, col=(.92, .93, .92)); c = Clay(P(-.10, .04, -.05), P(.10, 1.12, .05), .0048 * k); x, y, zz = c.grid(); half = np.interp(c.ax[1] / k, [.0, .10, .60, .98, 1.16], [.058, .066, .066, .056, .0])[None, :, None] * k; c.d = np.float32(np.maximum(np.abs(x) + np.abs(zz) * 1.1 - half, np.abs(zz) - .026 * k)); gr = np.stack(np.broadcast_arrays(x, y, zz), -1); keep = noise(gr, 2.6) * .7 + noise(gr + 5, 6.) * .3 - .36 - .30 * smooth(.35 * k, 1.05 * k, y) + .10 * (x < 0); c.d = np.maximum(c.d, np.float32(-keep * .25)); crust = lump(rock(c, 7000, '8b8574', 50., amp=.010, moss=.25), 80)
    if rage: st.v[:, 0] *= 1.22; mid = smooth(.020, .004, np.abs(st.v[:, 0]) / k)
    vein_ = [slab(np.array([(-.012, .11), (-.015, .60), (-.009, .92), (0, 1.04), (.009, .92), (.015, .60), (.012, .11)]) * k, .036 * k, .004 * k, stuff=BONE)] if rage else []
    for q in vein_: h_ = np.clip(q.v[:, 1] / (1.04 * k), 0, 1); q.col = ember(.12 + .75 * h_); q.glow = .30 - .08 * h_
    sw = [st] + ([crust] if not rage else vein_) + [tube(np.array([[-.21, .078, 0], [-.10, .062, 0], [0, .058, 0], [.10, .062, 0], [.21, .078, 0]]) * k, np.array([[.026, .030], [.022, .026], [.028, .034], [.022, .026], [.026, .030]]) * k, 8, n=17, stuff=CLOTH, col=hexc('57544d')), tube(np.array([[0, -.20, 0], [0, .05, 0]]) * k, .019 * k, 9, n=8, stuff=LEATHER, col=hexc('4a2f22'))] + [tube(np.stack([np.cos(a[::2]) * .0205, 0 * a[::2] + y_, np.sin(a[::2]) * .0205], 1) * k, .0052 * k, 5, closed=True, stuff=LEATHER, col=hexc('2f1e16')) for y_ in np.linspace(-.17, .03, 9)] + [lathe([(0, -.270), (.026, -.262), (.040, -.235), (.034, -.208), (.018, -.198)], 12, stuff=CLOTH, col=hexc('5b5850')).map(None, (0, 0, 0), k), slab([(-.030, 0), (0, .045), (.030, 0), (0, -.045)], .080, .006, stuff=GLOW, col=hexc(AMBER), glow=.5).map(None, (0, 0, 0), k * .8).map(None, P(0, .060, 0))]; weather(sw[2], '5a574f', .6, 51., 4.); pad(sk, M); h.held(join(sw), 'R')
    # ---- the mason's shield: a piece of the fallen wall in a frame of dressed stone, with the key of the gate walled in
    W2 = .30; c = Clay(P(-.40, -.70, -.16), P(.40, .72, .14), res * .92); x, y, zz = c.grid(); bow_ = -.55 * x ** 2 / k; half = np.interp(c.ax[1] / k, [-.60, -.42, .3, .60], [.20, .285, .30, .285])[None, :, None] * k; q = np.maximum(np.abs(x) - half, np.maximum(-HS * k - y, y - HS * k - .03 * np.sin(x * 9))); c.d = np.float32(np.maximum(q, np.abs(zz - bow_) - .034 * k)); fr_ = np.maximum(np.maximum(q, -(q + .046 * k)), np.abs(zz - bow_ - .012 * k) - .040 * k); c.d = np.minimum(c.d, np.float32(fr_)); bite = np.stack(np.broadcast_arrays(x - .27 * k, y - .56 * k, zz * .3), -1); c.d = np.maximum(c.d, np.float32(-(np.linalg.norm(bite * [1, .8, 1], axis=-1) - (.20 if rage else .13) * k - .06 * (noise(bite, 6.) - .5))))
    c.ball(P(0, .10, .036), P(.105, .125, .028), .02 * k); inner = lambda v: smooth(.040 * k, .052 * k, np.minimum(np.interp(v[:, 1] / k, [-.60, -.42, .3, .60], [.20, .285, .30, .285]) * k - np.abs(v[:, 0]), HS * k - np.abs(v[:, 1])))
    ro = lambda v: np.linalg.norm((v - P(0, .10, 0)) / P(.100, .120, 1) * [1, 1, 0], axis=1); br = lambda v: blocks(v[:, 0] + 3., v[:, 1] + 3., .058 * k, .125 * k, 2.); c.bend(lambda v: inner(v) * (ro(v) > 1.03) * (br(v)[0] * .020 + (br(v)[1] - .5) * .026), .05); p = rock(c, 17000, '7f7b70', 60., amp=.011, moss=.5); i_ = (inner(p.v) * (ro(p.v) > 1.03))[:, None]; j, hh = br(p.v); brick = np.array([hexc('5c3527'), hexc('6b4433'), hexc('45291f'), hexc('74584a')])[(hh * 3.99).astype(int)] * (.72 + .5 * fbm(p.v, 5.)[:, None]); brick = brick * (1 - j[:, None]) + hexc('5f5a4e') * j[:, None]; pl = smooth(.52, .60, fbm(p.v + 9, 2.3, 3))[:, None]; brick = brick * (1 - pl) + hexc('837c6d') * (.62 + .45 * fbm(p.v, 8.)[:, None]) * pl; run = smooth(.52, .78, noise(p.v * [7., .5, 7.] / k * 1.8, 1.))[:, None] * .65; brick = brick * (1 - run) + hexc('211d1a') * run; low_ = smooth(-.20, -.58, p.v[:, 1] / k + .10 * noise(p.v, 6.))[:, None] * .75; brick = brick * (1 - low_) + hexc('2c2a1f') * low_; p.col = p.col * (1 - i_) + brick * i_
    if rage: p = lit(p, np.maximum(p.glow * 3.3, i_[:, 0] * j * smooth(.40, .62, noise(p.v + 3, 2.2)) * .9), .42 + .4 * noise(p.v, 4.), p.col.copy()); p.glow *= .6
    key = [tube(np.stack([np.cos(a) * .040, .165 + np.sin(a) * .040, 0 * a + .075], 1) * k, .0105 * k, 7, closed=True, **iron), tube(np.array([[0, .125, .075], [0, .005, .075]]) * k, .0105 * k, 7, **iron), box(P(.026, .018, .075), P(.040, .018, .014), None, .003, **iron), box(P(.022, .048, .075), P(.032, .014, .014), None, .003, **iron)]; key = join(key); key.col *= A(1.35, 1.15, .75)
    back = [tube(np.array([[-.10, LS, -.050], [-.07, LS, -.105], [.07, LS, -.105], [.10, LS, -.050]]) * k, .016 * k, 8, n=14, stuff=LEATHER, col=hexc('3a261b')), box(P(0, LS, -.045), P(.30, .06, .02), None, .004, stuff=WOOD, col=hexc('5b4330')), box(P(0, -.2, -.045), P(.36, .06, .02), None, .004, stuff=WOOD, col=hexc('5b4330'))]; sd = join([p, key] + back); gl = h.grip.copy(); M.add(sd.map(None, gl - P(0, LS, -.105)), 'itemL', soft=0)
    # ---- ivy that grew on him while he stood
    for q in list(M.parts):
        if (q.stuff == CLOTH).mean() < .8 or len(q.v) < 4000 or q.w.max(1).mean() < .99: continue
        nm = sk.names[np.bincount(q.w.argmax(1)).argmax()]; n_, l_ = dict(chest=(5, .7), itemL=(4, .7), thighL=(3, .5), shinR=(3, .5)).get(nm, (0, 0))
        if n_: M.add(ivy(q, n_, l_, len(q.v) % 97, .0048 * k), nm, soft=0)
    sk.shield('root', (0, -30, -1), (0, -30, 1), 30.02)      # the ground: what hangs lies on it when he has fallen
    for q in sk.springs:
        for n_, r_ in (('chuong', .16), ('xich', .06), ('co', .11)):
            if q['root'].startswith(n_): q['r'] = r_; q['kind'] = 'hair'
    return motion(h, k, sk, M, HANG, name, rage)


def pose_(x=.0, y=.0, z=.0, hip=(0, -.03, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.05, .07, 0, 0), R=(.06, -.09, 0, 0), at=(-.45, .95, .33), u=(-.20, -.60, .775), fr=(0, .6, .7), lh=(.47, .88, .24), sh=(.72, -.05, 0), gate=0., sink=.03):
    """One pose, lengths in units of the body. at, u: the sword fist and where the blade points; lh, sh: the shield fist, and how the shield is turned (yaw to his left, pitch, roll); gate: how far the portcullis is drawn up; sink: how deep the point may enter the ground."""
    return np.array([x, y, z, *hip, *hr, *head, *L, *R, *at, *u, *fr, *lh, *sh, gate, sink], float)


def motion(h, k, sk, M, HANG, name='trum_03', rage=False):
    m = Mover(h, .06); C = Clips(sk); CORN = [A(x, -HS - LS, z) for x in (-.21, .21) for z in (.05, .16)]; back_ = h.d * A(-1, 1, 1)

    def ribs(p, X):
        """How deep points lie in the wall round his trunk: it is thicker than the man in it, and so is the stone on his arm."""
        X = np.asarray(X); out = np.zeros(X.shape[:-1])
        for b in ('hips', 'spine', 'chest'): a, e, r1, r2 = sk.cap[b]; R, o = p.glob(b); L = (X - o) @ R + sk.at(b); d = e - a; t = np.clip((L - a) @ d / max(d @ d, 1e-9), 0, 1); out = np.maximum(out, r1 + (r2 - r1) * t + .165 * k - np.linalg.norm((L - a - d * t[..., None]) * (1, 1, 1.3), axis=-1))
        return out
    m.trunk_in = ribs

    def arms(p, v):
        at, u, fr = v[20:23].copy(), unit(v[23:26]), v[26:29]; low = at[1] + u[1] * LB
        if low < -v[36]: y_ = np.clip((-v[36] - at[1]) / LB, -1, 1); w = unit(A(u[0], 0, u[2])) * np.sqrt(1 - y_ ** 2); u = A(w[0], y_, w[2])      # the point rests on the ground, or a little in it
        hi_ = smooth(1.12, 1.50, at[1]); m.grip(p, 'R', at, u, fr, elbow=A(-.62, -1., -.45) * (1 - hi_) + A(-.85, -.30, -.55) * hi_); q = v[29:32].copy(); G = eul(v[33], v[32], v[34]); q[1] += max(-.02 - min((q + G @ c)[1] for c in CORN), 0); m.grip(p, 'L', q, G @ A(-1, 0, 0), elbow=(.90, -.25, -.55), own=False); p.face('itemL', G)
        for S, e in (('L', 1), ('R', -1)): up_ = smooth(-.35, .85, (p.glob('arm' + S)[0] @ (h.d * A(e, 1, 1)))[1]); p.turn('thap' + S, -.60 * up_, 0, -e * .02 * up_)      # a raised arm pushes its tower back
        p.move('cong', 0, v[35] * k, 0)
        for S in p.hold: p.hold[S] *= float(smooth(1.0, .15, abs(p.hold[S])))      # where the hilt lies along the palm its slant changes sign from one frame to the next (Mover.grip): there the fingers close evenly
        return p

    def body(v):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', v[12], v[13], v[14], v[15], .24); m.leg(p, 'R', v[16], v[17], v[18], v[19], .32); return p

    now = dict(t=0., beats=[], secs=1., limp=0.)

    def wings(p):
        """The halves of the gate: they breathe; before a blow they open wider, with it they clap forward."""
        if not rage: return p
        t, L = now['t'], now['limp']; w_ = TAU * t / now['secs'] * max(round(now['secs'] / 3.), 1); back = hit = 0.; B = now['beats']
        for i, b_ in enumerate(B): gap = b_ - (B[i - 1] if i else 0.); am = min(1., gap / 1.0) * (gap > .4); w0 = min(.6, gap * .6); back = max(back, am * pulse(t, b_ - w0 - .25, b_ - w0 * .6, b_ - w0 * .5, b_ + .02)); hit = max(hit, am * pulse(t, b_ - w0 * .5, b_ + .04, b_ + .18, b_ + .8))
        for S, e in (('L', 1), ('R', -1)):
            p.turn('canh1' + S, 0, e * (.18 * back - .16 * hit + .035 * np.sin(w_)) + e * .25 * L, e * (.12 * back - .06 * hit + .03 * np.sin(w_ + .7)) - e * .35 * L); p.turn('canh2' + S, 0, e * (.12 * back - .08 * hit + .05 * np.sin(w_ - .8)), 0); p.turn('vom' + S, 0, 0, -e * (.05 * back - .04 * hit))
        return p

    def show(v): p = body(v); arms(p, v); m.skirts(p); wings(p); return upright(p, HANG)

    def play_(name, secs, keys, marks=None):
        T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; bt = sorted(marks.values()) if marks else []; way = WAY.get(name)
        def f(t):
            now.update(t=t * secs, beats=bt, secs=secs, limp=0.); v = kf(t, T, K).copy(); ts = t * secs
            for i, b_ in enumerate(bt):      # so much stone does not stop at once: at every blow the knees give and the back goes on, then he heaves himself up again
                g_ = min(1., (min(b_ - (bt[i - 1] if i else 0.), (bt[i + 1] if i + 1 < len(bt) else secs) - b_)) / .8) * (.3 if name == 'great8' and i < 9 else 1.); q = g_ * pulse(ts, b_ - .02, b_ + .07, b_ + .11, b_ + .46); v[4] -= .040 * q; v[0] += .05 * q; v[9] += .06 * q
            return show(v)
        C.bake(name, danced(m, f, secs, way, quick=.34), secs, False, marks=marks)
    N = pose_()
    # where he goes while he strikes, in body lengths: heavy steps, a foot at a time, and now and then the whole castle leaves the ground
    WAY = {
        'attack1': Way().at(.34, -.08, -.08, -.22).at(.70, -.10, -.16, -.32).lunge(1.05, .38, 0, back=-.10, a=.08, wind=.32).at(1.30, .02, .36, .10).leap(1.34, 1.46, .06, x=0, z=.50).home(2.4),
        'attack2': Way().at(.36, .10, -.04, .18).at(.80, .06, -.18, .10).leap(.84, 1.04, .15, x=0, z=.32).at(1.38, 0, .28, 0).lunge(1.51, .44, 0, back=-.06, wind=.12).home(2.4),
        'attack3': Way().at(.34, .08, -.10, .30).at(.80, .10, -.18, .42).lunge(1.05, .40, .02, back=-.08, a=-.16, wind=.24).spin(1.14, 1.80, 1, x=0, z=.58).home(2.7),
        'attack4': Way().at(.36, -.10, -.06, -.30).at(.80, -.14, -.12, -.46).lunge(1.05, .24, .02, back=-.06, a=.22, wind=.24).at(1.34, .06, .16, .12).leap(1.64, 2.02, .32, x=0, z=.60).home(3.0),
        'howl': Way().at(.42, 0, -.10).at(.90, .08, .0, .24).at(1.34, -.08, .05, -.24).at(1.76, 0, .08, 0).home(2.6),
        'great3': Way().at(.42, -.06, -.12, -.16).lunge(1.05, .24, -.10, back=.10, a=-.08, wind=.34).at(1.62, .04, .06, .28).leap(1.82, 2.04, .15, x=.14, z=.32).at(2.56, -.02, .02, -.22).leap(2.74, 3.03, .26, x=0, z=.56).home(4.3),
        'great4': Way().at(.42, -.06, -.08, -.18).at(.80, -.14, -.14, -.26).lunge(1.05, .22, .04, back=-.04, a=.04, wind=.24).at(1.58, .18, .14, .30).at(2.12, .26, .02, .44).lunge(2.40, .30, -.08, back=-.04, a=-.16, wind=.24).at(2.92, -.14, .20, -.30).spin(3.06, 3.75, 1, x=0, z=.40).at(4.24, .02, .18, .14).at(4.62, 0, -.04, 0).leap(4.80, 5.08, .30, z=.58).home(6.3),
        'great5': Way().at(.34, -.10, 0, -.20).at(.64, .08, .0, .20).lunge(1.05, .28, 0, back=.04, wind=.30).at(1.62, .18, .12, .28).at(2.20, -.14, .04, -.28).lunge(2.80, .30, -.10, back=.08, a=-.10, wind=.40).at(3.34, -.22, .10, -.30).at(3.72, .02, -.04, .16).leap(3.92, 4.14, .15, x=.12, z=.32).at(4.68, .22, .10, .30).at(5.06, .06, -.02, 0).lunge(5.50, .32, .10, back=.06, a=.10, wind=.34).at(6.06, 0, .08, -.15).at(6.44, 0, -.06, 0).leap(6.56, 6.83, .32, z=.58).home(8.0),
        'great6': Way().at(.44, -.06, -.10, -.14).at(.82, 0, -.18, 0).lunge(1.05, .14, 0, back=-.06, wind=.20).at(1.52, .05, .06, .12).lunge(1.80, .30, 0, back=-.06, wind=.22).at(2.26, -.05, .20, -.12).lunge(2.55, .46, 0, back=-.06, wind=.22).at(3.14, -.08, .12, -.20).lunge(3.65, .34, 0, back=.0, wind=.32).spin(4.02, 4.74, 1, x=.10, z=.28).at(5.28, 0, 0, -.14).leap(5.56, 5.83, .30, x=0, z=.56).home(7.0),
        'great7': Way().at(.74, .08, -.08, .16).at(1.05, -.06, .10, -.10).at(1.28, -.06, .11).at(1.74, -.08, .08, -.18).at(2.05, .07, .24, .12).at(2.28, .07, .25).at(2.74, .08, .20, .18).at(3.05, -.07, .38, -.10).at(3.28, -.07, .39).at(3.74, -.08, .30, -.16).at(4.05, .05, .46, .10).at(4.26, .05, .46).at(4.62, 0, .08, 0).leap(4.74, 5.03, .34, z=.58).home(6.2),
        'great8': (lambda w: [w.at(1.05 + .24 * i, -.12 + .030 * i, -.04 + .09 * np.sin(PI * i / 8), -.36 + .09 * i) for i in range(9)][-1].at(3.60, .04, .14, .08).at(4.20, 0, -.06, 0).lunge(5.25, .38, 0, back=.12, wind=.60).hold(5.60).home(6.6))(Way().at(.42, -.08, -.02, -.24).at(.84, -.13, -.06, -.42)),
    }

    def idle(t): now.update(t=t * 4.6, beats=[], secs=4.6); b = wave(t); s_ = wave(t, 1, .2); return show(pose_(x=.045 * b, y=.075 * s_, z=.022 * s_, hip=(.022 * s_, -.032 - .008 * b, 0), hr=(0, -.02 * s_, -.012 * s_), head=(-.03 * b, .22 * wave(t, 1, .35), 0), at=(-.45 - .004 * s_, .95 + .008 * b, .33), u=(-.20, -.60 - .008 * b, .775), lh=(.47, .88 + .002 * b, .24), gate=.012 * max(b, 0)))
    C.bake('idle', idle, 4.6)

    def goer(t, mode):
        a = -np.cos(TAU * t); b = wave(t, 2, .05)
        if mode == 'walk': return pose_(at=(-.475, .98 + .010 * b, .335 + .014 * a), u=(-.18, -.62, .75), lh=(.47, 1.02 + .014 * b, .16 - .04 * a), sh=(.95, -.04, .03 * a), gate=.02 + .02 * b)
        return pose_(at=(-.47, .97 + .03 * b, .24 + .05 * a), u=(-.22, -.12, .97), lh=(.42, 1.20 + .02 * b, .47), sh=(.40, -.10, .05 * a), gate=.05 + .04 * b)

    def go(mode, **o):
        def f(t): now.update(t=t * 1.2, beats=[], secs=1.2); return upright(wings(m.go(t, arms=lambda p, t, r: arms(p, goer(t, mode)), **o)), HANG)
        return f
    wv, wn, wd = 1.4, 39, 25; C.bake('walk', go('walk', stride=wv * wd / 30 / k, duty=wd / wn, lift=.085, lean=.05, bob=.022, sway=.036, heel=.40, width=.02), wn / 30)
    rv, rn, rd = 4.2, 28, 11; C.bake('run', go('run', stride=rv * rd / 30 / k, duty=rd / rn, lift=.17, lean=.26, bob=.036, sway=.016, twist=.10, run=1., heel=.78, width=.02), rn / 30); sk.meta['speed'] = dict(walk=wv, run=rv)
    # ---- spell 1, Cong Thanh Do: one cut from the sky to the ground, and then the gate on his back comes down, and with it the one in front of him
    WL, WR = (.07, .20, 0, 0), (.09, -.20, 0, 0)
    play_('attack1', 2.4, [(0, N),
        (.34, pose_(.12, -.30, -.04, (-.03, -.10, -.03), (0, -.15, 0), (0, .22, 0), WL, (.09, -.16, 0, .1), at=(-.46, 1.00, .10), u=(-.35, -.30, .88), lh=(.47, .98, .32), sh=(.60, 0, 0), gate=.08)),
        (.62, pose_(-.08, -.34, -.05, (-.03, -.05, -.05), (0, -.18, 0), (-.10, .28, 0), WL, WR, at=(-.42, 1.52, .22), u=(-.20, .85, .35), fr=(0, -.35, 1), lh=(.48, .96, .24), sh=(.75, 0, 0), gate=.34)),
        (.84, pose_(-.26, -.26, -.03, (-.02, .0, -.06), (0, -.12, 0), (-.10, .22, 0), WL, WR, at=(-.30, 1.86, .24), u=(-.06, .80, -.60), fr=(0, .60, .80), lh=(.50, .98, .20), sh=(.85, .0, 0), gate=.55)),      # sword and gate stand at their highest
        (.94, pose_(-.02, -.10, 0, (0, -.06, .02), (0, -.05, 0), (-.05, .08, 0), WL, WR, at=(-.23, 1.62, .54), u=(-.02, .72, .70), fr=(0, -.5, .86), lh=(.50, .98, .20), sh=(.85, 0, 0), gate=.58)),
        (1.05, pose_(.36, .12, .02, (.02, -.16, .10), (.06, .06, 0), (-.22, -.05, 0), WL, (.09, -.20, 0, .35), at=(-.05, .92, .60), u=(.02, -.81, .59), fr=(0, .67, .74), lh=(.52, 1.00, .22), sh=(.85, 0, 0), gate=.60, sink=.07)),
        (1.16, pose_(.40, .12, .02, (.02, -.18, .10), (.06, .06, 0), (-.26, -.05, 0), WL, (.09, -.20, 0, .35), at=(-.05, .88, .58), u=(.02, -.81, .59), fr=(0, .67, .74), lh=(.52, 1.06, .26), sh=(.80, 0, 0), gate=.61, sink=.08)),
        (1.32, pose_(-.06, .22, .03, (.02, -.06, .02), (0, .06, 0), (-.18, -.10, 0), WL, WR, at=(-.40, 1.10, .34), u=(-.30, -.40, .86), lh=(.46, 1.34, .42), sh=(.38, -.14, 0), gate=.64)),      # torn out, and already the wall is over them
        (1.47, pose_(.34, -.22, 0, (0, -.20, .08), (.06, -.04, 0), (-.15, .12, 0), WL, WR, at=(-.55, .92, .20), u=(-.55, -.30, .78), lh=(.40, .82, .56), sh=(.20, .05, 0), gate=0.)),
        (1.60, pose_(.36, -.20, 0, (0, -.21, .08), (.06, -.04, 0), (-.12, .12, 0), WL, WR, at=(-.55, .91, .20), u=(-.55, -.30, .78), lh=(.40, .81, .56), sh=(.20, .05, 0), gate=.03)),
        (2.00, pose_(.10, -.04, 0, (0, -.09, .03), (0, 0, 0), (-.05, 0, 0), (.06, .12, 0, 0), (.07, -.14, 0, .1), at=(-.46, .95, .36), u=(-.26, -.68, .68), lh=(.47, .90, .34), sh=(.55, 0, 0))), (2.4, N)], dict(strike=1.05, strike2=1.47))
    # ---- spell 2, Da Tang Quan: the shield is rammed into the ground, a foot answers it, and then both arms fall to both sides
    W2, W3 = (.10, .14, 0, 0), (.12, -.14, 0, 0)
    play_('attack2', 2.4, [(0, N),
        (.36, pose_(.24, .22, .03, (.03, -.14, .0), (.04, .08, 0), (-.08, -.15, 0), W2, W3, at=(-.42, .98, .14), u=(-.42, -.30, .86), lh=(.42, .92, .46), sh=(.30, .10, 0), gate=.03)),
        (.82, pose_(-.28, .10, .02, (.01, .0, -.05), (0, .05, 0), (-.05, -.05, 0), W2, W3, at=(-.52, 1.12, .12), u=(-.62, -.10, .78), lh=(.17, 1.64, .46), sh=(-.02, -.24, 0), gate=.10)),      # the wall goes up over his head
        (.93, pose_(-.22, .06, 0, (.0, .0, -.02), (0, .02, 0), (-.05, -.02, 0), W2, W3, at=(-.52, 1.12, .12), u=(-.62, -.10, .78), lh=(.15, 1.60, .52), sh=(-.02, -.18, 0), gate=.12)),
        (1.05, pose_(.40, -.04, 0, (.0, -.20, .09), (.06, 0, 0), (-.25, .0, 0), W2, W3, at=(-.52, .98, .20), u=(-.62, -.25, .74), lh=(.10, .82, .62), sh=(-.02, .05, 0), gate=.0)),
        (1.15, pose_(.22, -.16, -.06, (.045, -.12, .05), (0, -.06, 0), (-.20, .10, 0), W2, (.12, -.02, .17, .1), at=(-.54, 1.10, .20), u=(-.62, .10, .78), lh=(.10, .84, .60), sh=(-.02, .03, 0), gate=.05)),      # leans on it, the right foot comes up
        (1.27, pose_(.32, -.10, .03, (-.02, -.18, .06), (.05, -.04, 0), (-.25, .06, 0), W2, (.12, .02, 0, 0), at=(-.54, 1.00, .22), u=(-.62, -.10, .78), lh=(.10, .82, .60), sh=(-.02, .04, 0), gate=.0)),
        (1.39, pose_(-.14, 0, 0, (0, -.04, .02), (0, 0, 0), (-.10, 0, 0), W2, (.12, .02, 0, 0), at=(-.56, 1.48, .36), u=(-.45, .85, .30), fr=(0, -.3, 1), lh=(.40, 1.34, .46), sh=(.35, -.12, -.10), gate=.12)),
        (1.51, pose_(.38, 0, 0, (0, -.22, .07), (.05, 0, 0), (-.25, 0, 0), W2, (.12, .02, 0, 0), at=(-.52, .84, .34), u=(-.66, -.62, .42), fr=(-.5, .7, .4), lh=(.54, .84, .34), sh=(.80, .04, -.03), gate=.0, sink=.06)),
        (1.64, pose_(.40, 0, 0, (0, -.23, .07), (.05, 0, 0), (-.22, 0, 0), W2, (.12, .02, 0, 0), at=(-.52, .82, .34), u=(-.66, -.62, .42), fr=(-.5, .7, .4), lh=(.54, .84, .34), sh=(.80, .04, -.03), gate=.02, sink=.07)),
        (2.02, pose_(.10, 0, 0, (0, -.10, .02), (0, 0, 0), (-.05, 0, 0), (.07, .10, 0, 0), (.08, -.05, .035, .1), at=(-.44, .94, .26), u=(-.40, -.66, .62), lh=(.46, .90, .30), sh=(.58, 0, 0))), (2.4, N)], dict(strike=1.05, strike2=1.27, strike3=1.51))
    roar = lambda y, gt: pose_(-.32, y, 0, (0, -.02, .0), (0, 0, 0), (-.34, y * 1.4, 0), (.09, .10, 0, 0), (.11, -.12, 0, 0), at=(-.42, 1.66, .34), u=(-.30, .92, .10), fr=(0, -.2, 1), lh=(.56, 1.12, .24), sh=(.75, -.10, 0), gate=gt)
    play_('howl', 2.6, [(0, N), (.42, pose_(.30, 0, 0, (0, -.16, .02), head=(.20, 0, 0), at=(-.38, .96, .26), lh=(.38, .92, .34), sh=(.25, .05, 0))), (.90, roar(.16, .42)), (1.12, roar(-.02, .30)), (1.34, roar(-.18, .44)), (1.56, roar(.0, .32)), (1.76, roar(.12, .42)), (2.02, pose_(.18, 0, 0, (0, -.12, .02), at=(-.42, .98, .28), u=(-.30, -.45, .80), lh=(.44, .88, .32), sh=(.45, .0, 0), gate=0.)), (2.6, N)])
    play_('hit', .6, [(0, N), (.14, pose_(-.16, .24, .06, (0, -.04, -.05), (-.04, .08, 0), (.20, -.22, .08), (.05, .07, 0, 0), (.07, -.16, 0, .2), at=(-.44, .98, .18), u=(-.24, -.55, .78), lh=(.42, .94, .20), sh=(.60, -.10, .06), gate=.08)), (.6, N)])

    # ==== the six later spells (crowns.gd, crowns2.gd): the first blow falls at 1.05 s. He keeps his chin up, so that the visor is seen from above
    mk = lambda q: {'strike' + (str(i + 1) if i else ''): t for i, t in enumerate(q)}; W1, WR1 = (.07, .20, 0, 0), (.09, -.20, 0, 0); SK = .025
    UP = lambda **q: pose_(**{**dict(x=-.26, y=-.32, z=-.05, hip=(-.02, .0, -.05), hr=(0, -.10, 0), head=(-.16, .16, 0), L=W1, R=WR1, at=(-.32, 1.80, .26), u=(-.08, .82, -.56), fr=(0, .60, .80), lh=(.52, 1.00, .22), sh=(.85, 0, 0), gate=.50), **q})      # sword and gate at their highest
    OV = lambda **q: UP(**{**dict(x=-.02, y=-.10, z=0, hip=(0, -.06, .02), hr=(0, -.05, 0), head=(-.25, .06, 0), at=(-.23, 1.62, .54), u=(-.02, .72, .70), fr=(0, -.5, .86), gate=.52), **q})      # on the way down
    CUT = lambda **q: pose_(**{**dict(x=.30, y=.18, z=.03, hip=(.02, -.18, .10), hr=(.06, .06, 0), head=(-.42, -.05, 0), L=W1, R=(.09, -.20, 0, .35), at=(-.07, .90, .60), u=(.02, -.81, .59), fr=(0, .67, .74), lh=(.54, .98, .20), sh=(.90, 0, 0), gate=.0, sink=SK), **q})      # and both down
    PIN = lambda y=0., **q: pose_(**{**dict(x=-.16, y=-.24, z=-.05, hip=(0, .0, -.02), head=(-.12, .08, 0), L=W1, R=WR1, at=(-.24, 1.62 + y, .40), u=(-.03, -.97, .22), fr=(0, .22, .97), lh=(.50, .98, .24), sh=(.75, 0, 0), gate=.30), **q})      # the sword held up by its hilt, the point down
    PLANT = lambda **q: pose_(**{**dict(x=.26, y=.14, z=.04, hip=(0, -.15, .06), hr=(.04, 0, 0), head=(-.36, 0, 0), L=W1, R=(.09, -.20, 0, .25), at=(-.16, 1.06, .50), u=(.0, -.95, .30), fr=(0, .30, .95), lh=(.52, .94, .24), sh=(.80, 0, 0), gate=.0, sink=SK), **q})      # driven into the ground
    WALL = lambda **q: pose_(**{**dict(x=-.24, y=.30, z=.05, hip=(.01, .0, -.05), head=(-.10, -.05, 0), L=(.10, .14, 0, 0), R=(.12, -.14, 0, 0), at=(-.54, 1.10, .14), u=(-.62, -.10, .78), lh=(.40, 1.34, .44), sh=(.35, -.16, 0), gate=.26), **q})      # the wall lifted beside his head, never before it
    RAM = lambda **q: pose_(**{**dict(x=.30, y=-.26, z=-.04, hip=(0, -.20, .08), hr=(.05, 0, 0), head=(-.42, .12, 0), L=(.10, .14, 0, 0), R=(.12, -.14, 0, .2), at=(-.54, .98, .20), u=(-.62, -.25, .74), lh=(.36, .80, .54), sh=(.30, .04, 0), gate=.0), **q})      # and rammed down
    END = lambda **q: pose_(**{**dict(x=.10, y=-.04, hip=(0, -.09, .03), head=(-.05, 0, 0), L=(.06, .12, 0, 0), R=(.07, -.14, 0, .1), at=(-.46, .97, .36), u=(-.26, -.66, .70), lh=(.47, .92, .30), sh=(.60, 0, 0)), **q})
    GET = lambda **q: pose_(**{**dict(x=.10, y=-.15, z=-.02, hip=(-.02, -.09, -.01), hr=(0, -.05, 0), head=(-.05, .10, 0), L=(.06, .14, 0, 0), R=(.08, -.16, 0, .1), at=(-.42, 1.06, .20), u=(-.30, -.30, .90), lh=(.47, .96, .30), sh=(.62, 0, 0), gate=.08), **q})
    # 3, pillars: the stones answer him: the sword into the ground, the wall into the ground, then both
    play_('great3', 4.3, [(0, N), (.35, GET()), (.74, PIN()), (.88, PIN(.03)), (1.05, PLANT()), (1.25, PLANT(x=.23, hip=(0, -.17, .06))),
        (1.52, WALL(at=(-.36, 1.10, .34), u=(-.30, -.70, .62))), (1.78, WALL()), (1.89, WALL(lh=(.40, 1.38, .44))), (2.05, RAM()), (2.26, RAM(x=.31, hip=(0, -.22, .08))),
        (2.62, UP(at=(-.38, 1.60, .28), u=(-.25, .60, .30), lh=(.52, 1.12, .30))), (2.84, UP(lh=(.50, 1.28, .30), sh=(.70, -.14, 0))), (2.92, OV(lh=(.50, 1.26, .32), sh=(.68, -.12, 0))), (3.05, CUT(hip=(.02, -.22, .10), lh=(.50, .80, .36), sh=(.55, .04, 0))), (3.28, CUT(x=.30, hip=(.02, -.24, .10), lh=(.50, .79, .36), sh=(.55, .04, 0))), (3.80, END()), (4.3, N)], mk([1.05, 2.05, 3.05]))
    # 4, watch: four times the gate goes up and falls shut, and he looks and points on to where it stands open next
    SWP = lambda y, a, dn=-.10, **q: pose_(**{**dict(x=.12, y=y, z=.05 * np.sign(y), hip=(.05 * y, -.13, .03), hr=(0, .22 * y, 0), head=(-.22, -.45 * y, 0), L=(.09, .18, 0, 0), R=(.11, -.18, 0, .15), at=(-.22 + .22 * y, 1.10, .46), u=(np.sin(a), dn, np.cos(a)), fr=(0, 1, .1), lh=(.54, .98, .20), sh=(.85, 0, 0), gate=.0), **q})
    play_('great4', 6.3, [(0, N), (.38, SWP(-.45, -1.0, .10, gate=.15)), (.66, SWP(-.55, -1.35, .25, at=(-.48, 1.22, .20), x=-.05, gate=.50)), (.80, SWP(-.45, -1.1, .20, at=(-.46, 1.20, .22), gate=.52)), (.92, .5 * SWP(-.45, -1.1, .20, at=(-.46, 1.20, .22), gate=.52) + .5 * SWP(.06, -.10, at=(-.32, 1.08, .46))), (1.05, SWP(.10, -.05, at=(-.32, 1.08, .46))), (1.22, SWP(.50, .75)), (1.50, SWP(.48, .80, .0)),
        (2.05, SWP(.62, 1.25, .30, at=(.02, 1.26, .40), x=-.02, gate=.50)), (2.20, SWP(.60, 1.20, .30, at=(.0, 1.28, .42), gate=.52)), (2.40, SWP(-.10, .0)), (2.58, SWP(-.50, -.95, at=(-.42, 1.08, .34))), (2.84, SWP(-.50, -1.05, .05, at=(-.42, 1.08, .32))),
        (3.40, SWP(-.68, -1.70, .30, at=(-.48, 1.24, .12), x=-.05, gate=.50)), (3.55, SWP(-.62, -1.5, .25, at=(-.46, 1.22, .22), gate=.52)), (3.75, SWP(.10, -.05)), (3.92, SWP(.50, .75)), (4.18, SWP(.46, .78, .05)),
        (4.62, UP(y=.0, gate=.45)), (4.92, UP()), (4.98, OV()), (5.10, CUT(hip=(.02, -.22, .10))), (5.36, CUT(x=.30, hip=(.02, -.24, .10))), (5.85, END()), (6.3, N)], mk([1.05, 2.40, 3.75, 5.10]))
    # 5, order: he names the stones with the point of his sword, one after the other; then he breaks the ground in the same order
    PT = lambda a, y=.0, **q: pose_(**{**dict(x=.0, y=.25 * a, hip=(0, -.06, 0), head=(-.10, .22 * a, 0), L=W1, R=WR1, at=(-.30 + .10 * a, 1.30 + y, .48), u=(np.sin(a), -.06, np.cos(a)), fr=(0, 1, .06), lh=(.50, .92, .24), sh=(.80, 0, 0), gate=.10), **q})
    st = [(0, N), (.32, PT(-.55)), (.60, PT(.30, .08)), (.86, WALL(at=(-.42, 1.20, .30), u=(-.45, .10, .85))), (1.05, RAM()), (1.26, RAM(x=.31, hip=(0, -.22, .08))), (1.70, PT(.45)), (1.95, PT(.40, .02))]
    for i, b_ in enumerate((2.80, 4.15, 5.50, 6.85)):
        if i % 2 == 0: st += [(b_ - .36, PIN(.02, gate=.40)), (b_ - .17, PIN(.05, gate=.42)), (b_, PLANT()), (b_ + .22, PLANT(x=.23, hip=(0, -.17, .06))), (b_ + .62, PT((-.45, .0)[i // 2], .06))]
        elif i == 1: st += [(b_ - .40, WALL()), (b_ - .16, WALL(lh=(.40, 1.38, .44))), (b_, RAM()), (b_ + .22, RAM(x=.31, hip=(0, -.22, .08))), (b_ + .62, PT(.40, .06))]
        else: st += [(b_ - .42, UP(y=-.1, x=-.20)), (b_ - .23, UP(x=-.20)), (b_ - .13, OV()), (b_, CUT(x=.26, hip=(.02, -.23, .10), lh=(.50, .80, .36), sh=(.55, .04, 0))), (b_ + .26, CUT(x=.30, hip=(.02, -.25, .10), lh=(.50, .79, .36), sh=(.55, .04, 0)))]
    play_('great5', 8.0, st + [(7.55, END()), (8.0, N)], mk([1.05, 2.80, 4.15, 5.50, 6.85]))
    # 6, walls: he spreads his arms and shuts them, three times and each time narrower; then three blows, before him, behind, before
    OPN = lambda w, **q: pose_(**{**dict(x=-.14, hip=(0, -.02, -.03), head=(-.14, 0, 0), L=(.10, .10, 0, 0), R=(.12, -.10, 0, 0), at=(-.52 - .10 * w, 1.20 + .10 * w, .20), u=(-.90, .10, .35), fr=(.3, 0, .9), lh=(.60 + .06 * w, 1.16 + .06 * w, .10), sh=(1.25, -.08, 0), gate=.30 * w), **q})
    SHT = lambda w, **q: pose_(**{**dict(x=.18, hip=(0, -.15, .05), head=(-.32, 0, 0), L=(.10, .16, 0, 0), R=(.12, -.14, 0, .15), at=(-.32 + .06 * w, 1.04, .50), u=(-.12 + .34 * w, .12, .95), fr=(.95, 0, .1), lh=(.44 - .05 * w, .98, .44), sh=(.75 - .25 * w, .0, 0), gate=0.), **q})
    st = [(0, N), (.40, OPN(.4)), (.82, OPN(1.)), (.91, OPN(1.05))]
    for i, b_ in enumerate((1.05, 1.80, 2.55)): st += [(b_, SHT(.4 + .3 * i)), (b_ + .16, SHT(.4 + .3 * i, x=.21, hip=(0, -.17, .05)))] + ([(b_ + .52, OPN(.75 - .25 * i)), (b_ + .62, OPN(.78 - .25 * i))] if i < 2 else [])
    for i, b_ in enumerate((3.65, 4.75, 5.85)):
        if i == 1: st += [(b_ - .42, WALL(y=.35)), (b_ - .16, WALL(y=.40, lh=(.42, 1.40, .40))), (b_, RAM()), (b_ + .24, RAM(x=.31, hip=(0, -.22, .08)))]
        else: st += [(b_ - .46, UP(y=-.1, x=-.20)), (b_ - .23, UP(x=-.20)), (b_ - .13, OV()), (b_, CUT(x=.26, hip=(.02, -.18 - .03 * i, .10))), (b_ + .24, CUT(x=.30, hip=(.02, -.20 - .03 * i, .10)))]
    play_('great6', 7.0, st + [(6.55, END()), (7.0, N)], mk([1.05, 1.80, 2.55, 3.65, 4.75, 5.85]))
    # 7, ruin: he stamps until the castle comes down, one foot and the other, arms wide; last he brings the sword down himself
    def ST(e, up_, **q):      # e 1: the left foot
        F_ = (.10, .16, .20 * up_, .0); G_ = (.12, -.12, 0, .0); f0 = (.10, .16, 0, 0); g0 = (.12, -.04, .20 * up_, 0)
        return pose_(**{**dict(x=.16 - .30 * up_, y=.10 * e, z=-.07 * e * up_, hip=(-.05 * e * up_, -.15 + .11 * up_, .03), head=(-.34 + .16 * up_, 0, 0), L=F_ if e > 0 else f0, R=G_ if e > 0 else g0, at=(-.58, 1.10 + .22 * up_, .20), u=(-.75, .10 + .45 * up_, .45), fr=(0, -.3, 1), lh=(.62, 1.02 + .16 * up_, .16), sh=(1.0, -.04, 0), gate=.36 * up_), **q})
    st = [(0, N), (.36, ST(-1, 0, x=.10))]
    for i, b_ in enumerate((1.05, 2.05, 3.05, 4.05)): e = -1 if i % 2 == 0 else 1; st += [(b_ - .26, ST(e, 1.)), (b_ - .13, ST(e, 1.05)), (b_, ST(e, 0.)), (b_ + .20, ST(e, 0., x=.20, hip=(0, -.18, .03))), (b_ + .46, ST(e, 0., x=.06, hip=(0, -.10, .02)))]
    play_('great7', 6.2, st[:-1] + [(4.60, UP(y=-.1)), (4.86, UP()), (4.93, OV()), (5.05, CUT(hip=(.02, -.24, .10), lh=(.50, .80, .36), sh=(.55, .04, 0))), (5.32, CUT(x=.30, hip=(.02, -.26, .10), lh=(.50, .79, .36), sh=(.55, .04, 0))), (5.78, END()), (6.2, N)], mk([1.05, 2.05, 3.05, 4.05, 5.05]))
    # 8, candles: his sword goes round like the hand of a clock, a tick for every candle; then he kneels to the last one and puts out the rest
    B9 = [1.05 + .24 * i for i in range(9)]; HND = lambda i, **q: SWP(-.62 + .155 * i, -1.45 + .33 * i, -.04, **{**dict(at=(-.44 + .052 * i, 1.16, .30 + .16 * np.sin(PI * min(i / 6, 1.))), x=.06, gate=.12 + .03 * i, L=(.09, .16, 0, 0), R=(.11, -.16, 0, .1)), **q})
    st = [(0, N), (.40, HND(-.6, at=(-.44, 1.10, .22))), (.86, HND(-1.1, at=(-.47, 1.20, .16)))] + [q for i, b_ in enumerate(B9) for q in ((b_, HND(i)), (b_ + .13, HND(i + .22)))]
    KNL = lambda **q: pose_(**{**dict(x=.24, hip=(.01, -.40, .02), hr=(.05, 0, 0), head=(-.38, .0, 0), L=(.05, .28, 0, 0), R=(.05, -.38, 0, 1.15), at=(-.12, .80, .50), u=(.02, -.72, .69), fr=(0, .69, .72), lh=(.52, .84, .14), sh=(1.10, .03, .02), gate=0., sink=SK), **q})
    play_('great8', 6.6, st + [(3.55, PT(.0, .10)), (4.15, PIN(-.06, head=(-.05, 0, 0), x=.02, gate=.20)), (4.75, PIN(.04, gate=.46)), (5.08, PIN(.09, gate=.50, x=-.18)), (5.25, KNL()), (5.55, KNL(x=.27, hip=(.01, -.42, .02))), (6.10, END(hip=(0, -.12, .02), R=(.07, -.22, 0, .3))), (6.6, N)], mk(B9 + [5.25]))

    # ---- two more plain attacks: the wall thrown into their faces and the sword behind it, once round; and the point dragged along the ground, up, a shoulder, and down from the air
    BSH = lambda **q: pose_(**{**dict(x=.30, y=-.40, z=-.04, hip=(.02, -.15, .10), hr=(.04, -.12, 0), head=(-.30, .30, 0), L=(.08, .26, 0, 0), R=(.11, -.20, 0, .3), at=(-.54, 1.06, .06), u=(-.66, -.10, .74), lh=(.24, 1.08, .74), sh=(.08, -.03, 0), gate=.10), **q})
    play_('attack3', 2.7, [(0, N), (.34, GET(y=.18, lh=(.48, 1.00, .22), sh=(.80, 0, 0))), (.78, pose_(-.10, .52, .05, (.0, -.13, -.07), (0, .14, 0), (-.05, -.40, 0), (.10, .06, 0, 0), (.10, -.18, 0, .1), at=(-.46, 1.02, .30), u=(-.40, -.20, .88), lh=(.60, 1.10, .06), sh=(1.0, -.08, .06), gate=.34)), (.88, pose_(-.08, .56, .05, (.0, -.14, -.07), (0, .14, 0), (-.05, -.42, 0), (.10, .06, 0, 0), (.10, -.18, 0, .1), at=(-.46, 1.02, .30), u=(-.40, -.20, .88), lh=(.60, 1.12, .05), sh=(1.0, -.08, .06), gate=.36)),
        (1.05, BSH()), (1.17, BSH(x=.24, y=-.46, at=(-.54, 1.10, .0), u=(-.80, .02, .50))), (1.42, SWP(-.72, -1.70, .16, at=(-.50, 1.16, .10), x=.05, hip=(-.02, -.12, .0), lh=(.46, 1.02, .30), sh=(.50, 0, 0), gate=.30)), (1.66, SWP(-.66, -1.62, .06, at=(-.50, 1.14, .14), x=.08, hip=(-.02, -.14, .0), lh=(.50, 1.00, .26), sh=(.65, 0, 0), gate=.44)), (1.80, SWP(.14, -.02, -.16, x=.22, hip=(.02, -.17, .05))), (1.96, SWP(.56, .85, -.12, x=.22, hip=(.03, -.19, .05))), (2.14, SWP(.54, .92, .0, x=.16)), (2.42, END()), (2.7, N)], mk([1.05, 1.80]))
    LOWC = lambda **q: pose_(**{**dict(x=.16, y=-.56, z=-.06, hip=(-.04, -.20, -.03), hr=(0, -.18, 0), head=(-.16, .46, 0), L=(.08, .22, 0, 0), R=(.12, -.20, 0, .1), at=(-.56, .98, .02), u=(-.66, -.62, .10), fr=(-.3, 0, 1), lh=(.44, 1.02, .34), sh=(.45, -.04, 0), gate=.10, sink=SK), **q})
    RIS = lambda q_=0., **q: pose_(**{**dict(x=-.04 - .10 * q_, y=.30 + .22 * q_, z=.05, hip=(.03, -.08 + .04 * q_, .05), hr=(0, .12, 0), head=(-.20, -.24, 0), L=(.09, .18, 0, 0), R=(.10, -.22, 0, .35), at=(-.14, 1.30 + .24 * q_, .56 - .06 * q_), u=(.10 + .50 * q_, .40 + .50 * q_, .85 - .60 * q_), fr=(-.6, .5, .3), lh=(.54, .98, .14), sh=(.95, 0, 0), gate=.40), **q})
    play_('attack4', 3.0, [(0, N), (.36, LOWC(y=-.34, at=(-.52, .96, .12), u=(-.50, -.60, .55))), (.80, LOWC()), (.88, LOWC(x=.18, hip=(-.04, -.22, -.03))), (1.05, RIS(0.)), (1.17, RIS(1.)),
        (1.40, pose_(.26, .30, .04, (.02, -.17, .06), (.03, .10, 0), (-.30, -.22, 0), (.08, .20, 0, 0), (.10, -.20, 0, .2), at=(-.42, 1.36, .26), u=(-.36, .70, .50), fr=(0, -.3, 1), lh=(.34, 1.10, .62), sh=(.35, -.04, 0), gate=.10)),      # the shoulder with the tower on it goes first
        (1.62, pose_(.20, .10, .0, (.0, -.22, .02), (.03, .04, 0), (-.30, -.05, 0), (.08, .18, 0, 0), (.10, -.18, 0, .2), at=(-.42, 1.44, .22), u=(-.28, .84, .30), fr=(0, -.3, 1), lh=(.40, 1.06, .52), sh=(.42, -.02, 0), gate=.20)), (1.86, UP(gate=.55)), (1.94, OV()), (2.04, CUT(hip=(.02, -.24, .10), lh=(.50, .82, .36), sh=(.55, .04, 0))), (2.28, CUT(x=.32, hip=(.02, -.25, .10), lh=(.50, .81, .36), sh=(.55, .04, 0))), (2.66, END()), (3.0, N)], mk([1.05, 2.04]))

    # ==== down, and up again
    slerp = lambda R0, R1, q: R0 @ Rotation.from_rotvec(Rotation.from_matrix(R0.T @ R1).as_rotvec() * q).as_matrix()
    def align(a, b): ax = np.cross(a, b); n_ = np.linalg.norm(ax); return rot(ax / n_, np.arctan2(n_, a @ b)) if n_ > 1e-7 else np.eye(3)
    def twin(p): q = copy.copy(p); q.R, q.t, q.hold = dict(p.R), dict(p.t), dict(p.hold); return q
    def mixp(a, b, q):
        if q <= 0: return a
        if q >= 1: return b
        for n in set(a.R) | set(b.R): a.R[n] = slerp(a.R.get(n, np.eye(3)), b.R.get(n, np.eye(3)), q)
        for n in set(a.t) | set(b.t): a.t[n] = np.asarray(a.t.get(n, np.zeros(3))) * (1 - q) + np.asarray(b.t.get(n, np.zeros(3))) * q
        return a
    pad(sk, M); OWN = {}
    for q in M.parts:      # which points hang on which bone, for things that fall
        w = q.w.argmax(1)
        for i in np.unique(w): OWN.setdefault(sk.names[i], []).append((q.v[w == i] - sk.pos[i])[::3 if (w == i).sum() > 60 else 1])
    OWN = {n: np.concatenate(v) for n, v in OWN.items()}
    under = lambda b: [n for n in OWN if n == b or b in chain_(n)]
    def chain_(n):
        i = sk.parent[sk.i(n)]; out = []
        while i >= 0: out.append(sk.names[i]); i = sk.parent[i]
        return out
    LOOSE = ('chuong', 'co', 'xich'); lowest = lambda p, b: min((lambda G1, o: ((OWN[n] @ G1.T)[:, 1] + o[1]).min())(*p.glob(n)) for n in under(b) if not (n.startswith('co') and n[2] in 'LR' or n.startswith(('chuong', 'xich'))))
    def put(p, b, G1, o): p.face(b, G1); Gr, r0 = p.up(b); p.t[b] = Gr.T @ (o - r0) - sk.off(b)
    free_ = {}
    def drop(p, b, t, t0, T, to, G1, hop=.0):
        """A part comes loose at t0: it falls as heavy things fall, turns to G1 within T and lies where it meets the ground."""
        if t < t0 or b not in free_: return
        G0, o0 = free_[b]; x = np.clip((t - t0) / T, 0, 1); s_ = t - t0; to = A(*to) * k; cur = p.glob(b); G = slerp(G0, G1, x ** 1.4); o = A(o0[0] + (to[0] - o0[0]) * x, o0[1] + hop * s_ - 6.5 * s_ * s_, o0[2] + (to[2] - o0[2]) * x); c = smooth(0, .10, s_); G, o = slerp(cur[0], G, c), cur[1] * (1 - c) + o * c; put(p, b, G, o); lo = lowest(p, b)
        if lo < 0.: put(p, b, G, o - A(0, lo, 0))
    HL = {}
    for b in HANG:
        base = b.rstrip('0123456789'); v_ = np.concatenate([OWN[n] + sk.at(n) for n in OWN if n.startswith(base) and n[len(base):].isdigit()]); HL[b] = (max(sk.at(b)[1] - v_[:, 1].min(), .05), min(np.ptp(v_[:, 0]), np.ptp(v_[:, 2])) / 2)
    def lay(p):
        """What hangs lies down when there is no room left under it, and the cloth spreads on the floor."""
        for b, (L_, r_) in HL.items():
            o = p.glob(b)[1]; room = (o[1] - r_ * .8 - .02) / L_
            if room < 1: an = np.arccos(np.clip(room, -.05, 1)); d = o - p.glob('hips')[1]; d = A(d[0], 0, d[2]) if np.hypot(d[0], d[2]) > .05 else A(0, 0, -1); p.face(b, rot(unit(np.cross(A(0, -1, 0), d)), an) @ p.glob(b)[0])
        for i in range(6):
            q_ = (i + .5) / 6 * TAU; d = A(np.sin(q_), 0, np.cos(q_))
            for b, L_ in (('sk%da' % i, None), ('sk%db' % i, max(sk.at('sk%db' % i)[1] - h.up(.27), .12))):
                G1, o = p.glob(b); e_ = G1 @ (sk.off('sk%db' % i) if L_ is None else A(0, -L_, 0)); L_ = np.linalg.norm(e_); r_ = (.10 if b[-1] == 'a' else .06) + .10 * (abs(d[2]) > .5)
                if o[1] + e_[1] < r_: h1 = np.arcsin(np.clip((r_ - o[1]) / L_, -1, .8)); hz = unit(A(e_[0], 0, e_[2]) + .25 * L_ * d); p.face(b, align(unit(e_), hz * np.cos(h1) + A(0, np.sin(h1), 0)) @ G1)
        return p

    KN = pose_(.26, 0, 0, (.01, -.435, .02), (.05, 0, 0), (.10, .05, .02), (.05, .28, 0, 0), (.05, -.38, 0, 1.20), at=(-.12, .80, .48), u=(.02, -.72, .69), fr=(0, .69, .72), lh=(.52, .84, .12), sh=(1.12, .03, .02), gate=0., sink=SK)
    MID = pose_(.14, -.10, -.04, (-.02, -.18, -.04), (0, -.04, 0), (.05, .15, .06), (.05, .22, .02, 0), (.06, -.30, .02, .45), at=(-.22, 1.02, .42), u=(-.02, -.86, .50), fr=(0, .5, .86), lh=(.50, .92, .22), sh=(.90, 0, .05), gate=.16, sink=SK)
    # phase: he sinks behind his sword as the statues of the road kneel; at 1.3 s the gate bursts open and he stands up with everything thrown wide
    LOWP = KN.copy(); LOWP[0] += .08; LOWP[9] += .16
    WIDE = lambda d_=0., **q: pose_(**{**dict(x=-.30 + d_, y=.05, hip=(0, -.01, .0), head=(-.32, .0, 0), L=(.10, .10, 0, 0), R=(.12, -.12, 0, 0), at=(-.56, 1.52, .22), u=(-.62, .76, .16), fr=(0, -.2, 1), lh=(.62, 1.22, .14), sh=(1.05, -.12, 0), gate=.40), **q})
    PK = [(0, N), (.18, pose_(-.14, .15, .04, (0, -.05, -.04), head=(-.05, -.15, .05), L=(.05, .10, 0, 0), R=(.06, -.18, 0, .2), at=(-.38, .98, .22), u=(-.20, -.50, .82), lh=(.46, .92, .22))), (.45, MID), (.86, KN), (1.02, LOWP), (1.14, KN), (1.26, LOWP), (1.40, PLANT(x=.02, hip=(0, -.22, .02), sink=SK, R=(.09, -.28, 0, .7), at=(-.30, 1.02, .44))), (1.62, WIDE()), (1.84, WIDE(.03, y=-.06)), (2.06, WIDE(.06, y=.0, gate=.30)), (2.4, N)]
    TP, KP = [q / 2.4 for q, _ in PK], [v for _, v in PK]

    def phase(t): now.update(t=t * 2.4, beats=[1.42], secs=2.4, limp=smooth(.1, .9, t * 2.4) * (1 - smooth(1.26, 1.50, t * 2.4))); return lay(show(kf(t, TP, KP)))
    C.bake('phase', danced(m, phase, 2.4, quick=.34), 2.4, False)

    # die: struck, he leans on his sword; the knee gives, then the back, then the head. Then the stones let go of him: towers, wall, sword, and the gate last
    LOW = KN.copy(); LOW[0] += .16; LOW[4] -= .010; LOW[9] += .12; HED = LOW.copy(); HED[9] += .32; HED[0] += .06
    DK = [(0, N), (.22, pose_(-.18, .20, .06, (0, -.05, -.06), (-.04, .08, 0), (.02, -.2, .08), (.05, .07, 0, 0), (.06, -.18, .02, .25), at=(-.42, 1.00, .14), u=(-.24, -.50, .80), lh=(.44, .96, .22), sh=(.60, -.08, .05), gate=.12)), (.72, MID), (1.20, KN), (1.36, LOW), (1.62, LOW), (2.02, HED), (4.3, HED)]
    TD, KD = [q / 4.3 for q, _ in DK], [v for _, v in DK]; RELR, RELL = 2.35, 2.62
    FALL = [('thapR', 1.70, .62, (-.66, 0, -.12), eul(.3, .6, 1.35)), ('thapL', 2.05, .66, (.50, 0, -.52), eul(-1.25, -.4, -.25)), ('itemR', RELR, .60, (-.52, 0, .42), None), ('itemL', RELL, .62, (.86, 0, .22), rot((0, 1, 0), .35) @ eul(-PI / 2, 0, 0))] + ([('vomR', 2.60, .75, (-.42, 0, -.62), eul(-1.45, .5, .2)), ('vomL', 2.85, .75, (.34, 0, -.80), eul(-1.45, -.4, -.2)), ('cong', 3.05, .70, (0, 0, -.55), eul(-1.36, 0, 0))] if rage else [])

    def fallen(t, loose=True):
        now.update(t=t, beats=[], secs=4.3, limp=smooth(.6, 2.6, t)); v = kf(t / 4.3, TD, KD); p = body(v); arms(p, v); m.skirts(p); wings(p)
        for S, r_, g_, el, al in (('R', RELR, (-.20, .56, .36), (-.85, -.1, -.4), (-.05, -.35, 1)), ('L', RELL, (.24, .56, .40), (.85, -.1, -.4), (.05, -.35, 1))):
            q = smooth(r_ - .04, r_ + .50, t)
            if q > 0: o_ = m.hand(twin(p), S, g_, el, along=al, palm=(0, -1, -.3), curl=.5); p = mixp(p, o_, q)
        if loose:
            for b, t0, T, to, G1 in FALL:
                if b in free_ and G1 is None: u0 = free_[b][0]; G1 = rot((0, 1, 0), -.55) @ np.stack([A(0, -1, 0), A(1, 0, 0) * 1., A(0, 0, -1)], 1) if False else align(u0 @ A(0, 0, 1), unit(A(-.45, .0, .9)) * np.sign((u0 @ A(0, 0, 1)) @ A(0, 0, 1) + 1e-9)) @ u0
                drop(p, b, t, t0, T, to, G1)
        return p
    for b, t0, *_ in FALL: free_[b] = fallen(t0, False).glob(b)
    C.bake('die', lambda t: lay(upright(fallen(t * 4.3), HANG)), 4.3, False)
    lights = [dict(bone='chest', off=[.070 * k, .10 * k, .30 * k], col='ff9030' if rage else 'ffa040', range=4.6 if rage else 3.6, power=1.1 if rage else .9)] + ([dict(bone='thapL', off=[.12 * k, .55 * k, -.03 * k], col='ff7a20', range=4., power=.8)] if rage else [])
    return finish(name, sk, M, C, ('77756e', '64282a', '85817b', '64282a', 'ffab4a', 'd2c9b4'), sk.meta['speed'], 4.0, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, bias=2.5, near=13., vet=['itemR'], feet=['footL', 'footR', 'toeL', 'toeR']))
