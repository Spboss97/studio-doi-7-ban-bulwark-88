"""The ten guardians of the bells. python3 bosses.py [names]
Each boss is sculpted in its own file, boss_NN.py, with @boss before its function; what they share is here."""
from beasts import *
from beasts import _orb, _strip
from beasts_men import place
from scipy import sparse
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
import glob, importlib
BOSS = {}


def boss(f): BOSS[f.__name__] = f; return f


# ---------------------------------------------------------------- surfaces
def grain(p, f, seed=0.): return noise(np.asarray(p) * 1. + seed, f)


def cracks(p, f=3., w=.05, seed=0.):
    """1 on thin lines that wander over the skin, 0 between them."""
    r = np.abs(grain(p, f, seed) - .5); r2 = np.abs(grain(p, f * 2.1, seed + 9.) - .5); return np.maximum(1 - smooth(w * .3, w, r), .55 * (1 - smooth(w * .2, w * .8, r2)))


def hewn(c, amp=.012, f=5., crack=.012, cf=3., w=.05, seed=0., band=.04):
    """Makes clay look like cut and weathered stone: flat chips, pits, cracks."""
    def fn(p): a = grain(p, f, seed); q = np.floor(a * 6) / 6 * .7 + a * .3; return (q - .5) * amp + (grain(p, f * 4.3, seed + 3) - .5) * amp * .5 + cracks(p, cf, w, seed) * crack
    return c.bend(fn, band)


def weather(p, col, dark=.55, seed=0., cf=3., w=.05, moss=0., mosscol='66753a', low=-9., high=9.):
    """Colours stone: big stains, dark cracks, moss on what looks up."""
    v = p.v; b = fbm(v + seed, 2.6, 3)[:, None]; s = grain(v, 17., seed)[:, None]; c = hexc(col) * (.70 + .55 * b) * (.90 + .2 * s); k = cracks(v, cf, w, seed)[:, None]; c = c * (1 - dark * k)
    if moss: m = smooth(.35, .80, p.n[:, 1] * .75 + (fbm(v + seed + 5, 3.4, 3) - .42) * 1.9)[:, None] * moss * (smooth(low, low + .2, v[:, 1]) * smooth(high + .2, high, v[:, 1]))[:, None]; c = c * (1 - m) + hexc(mosscol) * (.55 + .9 * s) * m
    p.col = np.clip(c, 0, 1.4); return p


def cutout(c, keep):
    """Keeps only the clay where keep(x, y, z) > 0 (roughly metres)."""
    x, y, z = c.grid(); c.d = np.maximum(c.d, np.float32(-keep(x, y, z))); return c


def shell(c, thick):
    """The rind of a clay body."""
    c.d = np.maximum(c.d, -(c.d + thick)); return c


def lump(p, least=60):
    """Throws away crumbs: pieces of clay that hang on nothing."""
    key = np.unique(np.round(p.v / 2e-4).astype(int), axis=0, return_inverse=True)[1].ravel(); f = key[p.f]; n = key.max() + 1; _, c = connected_components(sparse.coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (n, n)), False); many = np.bincount(c[f[:, 0]], minlength=c.max() + 1); return cull(p, (many >= least)[c[key]])


def cull(p, keep):
    """Throws away faces whose points are not all kept."""
    k = keep[p.f].all(1); f = p.f[k]; u = np.unique(f); m = np.zeros(len(p.v), int); m[u] = np.arange(len(u)); q = p.copy()
    for a in ('v', 'n', 'col', 'uv', 'stuff', 'slot', 'glow', 'edge', 'group'): setattr(q, a, getattr(p, a)[u])
    q.f = m[f]; return q


def feather(p, along, across): p.uv = np.stack([along(p.v), across(p.v)], 1); return p


def dyed(p, a, b, k): k = np.clip(k, 0, 1)[:, None]; p.col = np.asarray(a) * (1 - k) + np.asarray(b) * k; return p


# ---------------------------------------------------------------- things
def ringof(r, n=12): a = np.arange(n) / n * TAU; return np.stack([np.cos(a) * r, 0 * a, np.sin(a) * r], 1)


def links(path, size=.05, wire=.010, stuff=METAL, slot=3, col=(.8, .8, .8), sides=5, n=9, edge=.2):
    """A chain laid along a line: one link after the other, each turned a quarter. Also gives the share of the way of every point."""
    P = np.asarray(path, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = max(int(round(L[-1] / (size * 1.45))), 1); out = []; t = []
    for i in range(m):
        s = (i + .5) / m; at = np.array([np.interp(s * L[-1], L, P[:, j]) for j in range(3)]); e = min(s + .5 / m, 1.); b = np.array([np.interp(e * L[-1], L, P[:, j]) for j in range(3)]); d = unit(b - at + 1e-9); a = np.arange(n) / n * TAU
        o = np.stack([np.cos(a) * size * .55, np.sin(a) * size, 0 * a], 1); o[:, 1] = np.where(np.abs(np.sin(a)) > .3, o[:, 1], o[:, 1] * 1.1); R = frame(np.cross(d, (1, .2, .1)) if i % 2 else np.cross(d, np.cross(d, (1, .2, .1))), d); q = tube(o @ np.stack([R[:, 0], d, R[:, 2]], 0), wire, sides, closed=True, stuff=stuff, slot=slot, col=col, edge=edge); q.v = q.v + at; out.append(q); t.append(np.full(len(q.v), s))
    return join(out), np.concatenate(t)


def lamp(s=1., glass='ffb35a', iron=(.55, .52, .48), glow=.9, slot=0):
    """An iron lantern hanging from (0,0,0) down to about -.34 s."""
    m = dict(stuff=METAL, slot=3, col=np.array(iron)); q = [tube(np.stack([np.cos(np.arange(12) / 12 * TAU) * .030, np.sin(np.arange(12) / 12 * TAU) * .030 - .025, 0 * np.arange(12)], 1), .006, 6, closed=True, **m), lathe([(0, -.050), (.022, -.055), (.030, -.075), (.075, -.105), (.092, -.112), (.092, -.122), (0, -.122)], 8, edge=.3, **m), lathe([(.080, -.300), (.088, -.304), (.088, -.318), (.060, -.330), (.030, -.340), (0, -.342)], 8, edge=.3, **m), lathe([(0, -.300), (.080, -.300)], 8, **m)]
    for a in np.arange(8) / 8 * TAU + .39: q.append(tube([[np.cos(a) * .076, -.118, np.sin(a) * .076], [np.cos(a) * .080, -.21, np.sin(a) * .080], [np.cos(a) * .074, -.302, np.sin(a) * .074]], .0055, 5, n=5, **m))
    q.append(lathe([(0, -.290), (.040, -.285), (.056, -.225), (.046, -.160), (.022, -.130), (0, -.126)], 10, stuff=GLOW, slot=slot, col=hexc(glass) if slot == 0 else (1, 1, 1), glow=glow)); p = join(q); p.v = p.v * s; return p


def bell(s=1., slot=3, col=(.9, .9, .9)):
    return join([lathe([(.0, 0), (.020, -.004), (.045, -.030), (.052, -.080), (.066, -.135), (.090, -.170), (.092, -.182), (.082, -.182), (.058, -.140), (0, -.050)], 16, stuff=METAL, slot=slot, col=col, edge=.25), tube(np.stack([np.cos(np.arange(10) / 10 * TAU) * .020, np.sin(np.arange(10) / 10 * TAU) * .020 + .012, 0 * np.arange(10)], 1), .006, 5, closed=True, stuff=METAL, slot=slot, col=col), tube([[0, -.05, 0], [0, -.19, 0]], .006, 5, stuff=METAL, slot=slot, col=col), _orb((0, -.195, 0), .020, 8, (1, 1, 1), stuff=METAL, slot=slot, col=col)]).map(None, (0, 0, 0), s)


def candle(h=.10, r=.022, wax='d8cdb0', fire='ffb860', glow=1.):
    g = np.random.default_rng(int(h * 1000)); q = [lathe([(r * 1.7, 0), (r * 1.5, .008), (r * 1.05, .020), (r, h * .6), (r * 1.06, h * .9), (r * .9, h), (0, h * .97)], 9, stuff=SKIN, col=hexc(wax)), lathe([(0, h * .98), (r * .42, h + r * .7), (r * .30, h + r * 1.8), (0, h + r * 3.2)], 7, stuff=GLOW, col=hexc(fire), glow=glow)]
    for a in g.uniform(0, TAU, 4): q.append(tube([[np.cos(a) * r, h * .98, np.sin(a) * r], [np.cos(a) * r * 1.1, h * g.uniform(.4, .8), np.sin(a) * r * 1.1]], [r * .22, r * .34], 5, n=3, stuff=SKIN, col=hexc(wax)))
    return join(q)


def ribbon(sk, M, name, bone, pts, wide=.05, thick=.006, col=(1, 1, 1), slot=4, stuff=CLOTH, side=(1, 0, 0), n=16, taper=.0, wave_=.02, tatter=0., spring=None, cols=5, seed=0, kind='scarf'):
    """A strip of cloth hanging from a bone on its own small swinging bones."""
    ch = sk.chain(name, bone, [A(*q) for q in pts], .03, kind=kind, **(spring or dict(stiff=.45, drag=.30, grav=.9))); pad(sk, M); t = np.linspace(0, 1, n); C = curve(pts, n); u = np.linspace(-1, 1, cols); s = unit(A(*side)); w = wide * (1 - taper * t); g = np.random.default_rng(seed); T = unit(np.gradient(C, axis=0)); o = unit(np.cross(T, s)); G = C[:, None] + s * (u[None, :, None] * w[:, None, None]) + o[:, None] * (wave_ * np.sin(t * 9 + seed)[:, None, None] * (u[None, :, None] * .8 + .4) * t[:, None, None])
    if tatter: G += T[-1] * (tatter * g.uniform(-1, .3, cols))[None, :, None] * smooth(.55, 1, t)[:, None, None]
    p = sheet(G, thick, o[:, None] * np.ones((1, cols, 1)), (np.linalg.norm(C[-1] - C[0]), wide), stuff=stuff, slot=slot, col=col); q = np.repeat(t, cols); rim = np.concatenate([np.arange(cols), np.arange(1, n) * cols + cols - 1, (n - 1) * cols + np.arange(cols - 1)[::-1], np.arange(1, n - 1)[::-1] * cols, [0]]); M.add(p, w=along(sk, p, ch, np.r_[q, q, q[rim], q[rim]], bone)); return ch, p


def hung(sk, M, name, bone, top, drop, thing, n=2, chain=None, spring=None, dirn=(0, -1, 0)):
    """Something that dangles: n small bones down from top, a chain or cord on them, the thing at their end."""
    top = A(*top); d = unit(A(*dirn)); pts = [top + d * drop * i / n for i in range(n + 1)] + [top + d * (drop + .25)]; ch = sk.chain(name, bone, pts, .03, kind='hang', **(spring or dict(stiff=1.4, drag=.42, grav=3.0))); pad(sk, M)
    if chain is not None and drop > .03: q, t = chain if isinstance(chain, tuple) else chain(top, top + d * drop); M.add(q, w=along(sk, q, ch[:-1], np.clip((top - q.v) @ -d / drop, 0, 1), bone))
    M.add(thing.map(None, top + d * drop), ch[-1], soft=0); return ch


def cord(a, b, r=.008, col='8e2020', n=8, sag=0., stuff=CLOTH): t = np.linspace(0, 1, n)[:, None]; a, b = A(*a), A(*b); P = a + (b - a) * t - A(0, 1, 0) * sag * 4 * t * (1 - t); return tube(P, r, 6, stuff=stuff, col=hexc(col))


def drape(sk, M, name, bone, lines, rows=22, cols=25, thick=.010, fold=.03, folds=9., tatter=0., col=(1, 1, 1), slot=4, out=(0, 0, -1), stuff=CLOTH, spring=None, seed=0, hold=0, kind='cape', edge=None):
    """A hanging cloth on several rows of small bones (lines: polylines from left to right, all of the same number of points). Gives its points, rows and columns 0..1."""
    lines = np.asarray(lines, float); k, n = lines.shape[:2]; sp = spring or dict(stiff=.6, drag=.35, grav=.9); ch = [sk.chain('%s%d_' % (name, i), bone, lines[i], .04, kind=kind, **sp) for i in range(k)]; pad(sk, M); t = np.linspace(0, 1, rows); u = np.linspace(0, 1, cols); L = np.stack([curve(q, rows) for q in lines]); x = u * (k - 1); i0 = np.minimum(x.astype(int), k - 2); f = x - i0; G = np.stack([curve(L[:, r], cols) if k > 2 else L[0, r] + (L[1, r] - L[0, r]) * u[:, None] for r in range(rows)]); g = np.random.default_rng(seed)
    du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1); nn = unit(np.cross(du, dv)); nn = -nn if (nn * A(*out)).sum() < 0 else nn; G = G + nn * (fold * (np.sin(u * folds * TAU + seed + .8 * np.sin(u * 5)) + .4 * np.sin(u * folds * 2.7 * TAU))[None, :] * t[:, None] ** .7)[..., None]
    if tatter: w = np.interp(u, np.linspace(0, 1, 13), g.random(13)) + .5 * np.interp(u, np.linspace(0, 1, 37), g.random(37)); G = G - unit(du) * (tatter * w[None] * smooth(.45, 1, t)[:, None])[..., None]
    p = sheet(G, thick, nn, (np.linalg.norm(G[-1].mean(0) - G[0].mean(0)), np.linalg.norm(G[rows // 2, -1] - G[rows // 2, 0])), stuff=stuff, slot=slot, col=col); T, X = np.repeat(t, cols), np.tile(u, rows); rim = np.concatenate([np.arange(cols), np.arange(1, rows) * cols + cols - 1, (rows - 1) * cols + np.arange(cols - 1)[::-1], np.arange(1, rows - 1)[::-1] * cols, [0]]); T, X = np.r_[T, T, T[rim], T[rim]], np.r_[X, X, X[rim], X[rim]]
    x = X * (k - 1); W = sum(along(sk, p, ch[i], T, bone) * np.clip(1 - np.abs(x - i), 0, 1)[:, None] for i in range(k)); M.add(p, w=W); p.T, p.X = T, X; return p, G, ch


def pad(sk, M):
    for z in M.parts: z.w = np.pad(z.w, ((0, 0), (0, len(sk.names) - z.w.shape[1])))


def wedge(sk, name, child, pos, r=None):
    """One more joint between a bone and its parent: longer spines bend softer."""
    i = sk.i(child); up_ = sk.parent[i]; old = sk.cap[sk.names[up_]]; sk.names.insert(i, name); sk.pos.insert(i, A(*pos)); sk.parent = [q + 1 if q >= i else q for q in sk.parent]; sk.parent.insert(i, up_); sk.parent[i + 1] = i; r = old[3] if r is None else r; sk.cap[name] = (A(*pos), sk.pos[i + 1], r, r); sk.cap[sk.names[up_]] = (old[0], A(*pos), old[2], old[3]); return name


class At:
    """A place on the skin, to ask which bones hold it."""
    def __init__(s, v): s.v = np.atleast_2d(A(*v))


def rooted(sk, M, p, at, bones, eps=.05):
    """A stiff thing that grows out of soft skin: all of it goes with the bones that hold the skin under it."""
    pad(sk, M); return M.add(p, w=np.repeat(sk.weigh(At(at), bones, eps, soft=0), len(p.v), 0))


def smear(p, W, n=8):
    """Smooths weights along the skin."""
    key = np.unique(np.round(p.v / 2e-4).astype(int), axis=0, return_inverse=True)[1].ravel(); m = key.max() + 1; f = key[p.f]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); K = sparse.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (m, m)).tocsr(); K.data[:] = 1; cnt = np.maximum(np.asarray(K.sum(1)).ravel(), 1); Q = np.zeros((m, W.shape[1])); np.add.at(Q, key, W); Q /= np.bincount(key, minlength=m)[:, None]
    for _ in range(n): Q = .5 * Q + .5 * (K @ Q) / cnt[:, None]
    return Q[key]


def four(W):
    """Only four bones can hold a point. The fifth fades to nothing instead of being cut off, so neighbours never differ by a jump."""
    W = np.maximum(W - np.sort(W, 1)[:, -5:-4], 0); return W / np.maximum(W.sum(1, keepdims=True), 1e-9)


def hush(sk, p, how, n=8):
    """Takes bones away from skin they should not pull at: how is a list of (bones, share 0..1 of each point that stays)."""
    for bones, k in how:
        for b in bones: p.w[:, sk.i(b)] *= k
    p.w /= np.maximum(p.w.sum(1, keepdims=True), 1e-9); p.w = smear(p, p.w, n)
    for _ in range(6): p.w = four(smear(p, p.w, 14))
    return p


def follow(p, skin, piece=0):
    """Hair and roots move with the skin under them. piece: points in one lock, which goes as its root goes."""
    at = p.v if not piece else p.v.reshape(-1, piece, 3)[:, :5].mean(1); d, i = cKDTree(skin.v).query(at, k=4); k = 1 / (d + 1e-3); W = (skin.w[i] * (k / k.sum(1, keepdims=True))[..., None]).sum(1); p.w = W if not piece else np.repeat(W, piece, 0); return p


def loosen(sk, M, p, chains, segs, sides, most=.8, power=1.4):
    """Lets the tips of hair (made by locks) go with swinging chains: chains is a list of (bones, points)."""
    pad(sk, M); ring = sides + 1; n = len(p.v) // ((segs + 1) * ring); t = np.tile(np.repeat(np.linspace(0, 1, segs + 1), ring), n); root = np.repeat(p.v.reshape(n, -1, 3)[:, :ring].mean(1), (segs + 1) * ring, 0); W = np.zeros_like(p.w); tot = np.zeros(len(t))
    for ch, pts in chains:
        C = curve(np.array(pts, float), 24); d = np.linalg.norm(p.v[:, None] - C[None], axis=2); u = d.argmin(1) / 23; q = 1 / (np.linalg.norm(root[:, None] - C[None], axis=2).min(1) + .05) ** 4; tot += q; W += along(sk, p, ch, u) * q[:, None]
    k = (most * t ** power)[:, None]; p.w = p.w * (1 - k) + W / tot[:, None] * k; return p


def upright(p, roots):
    """Hanging things hang down whatever the body does; the springs add the swing."""
    for b in roots: p.face(b, np.eye(3))
    return p


def ease(t, a, b): return smooth(a, b, t)


# ---------------------------------------------------------------- the end of the work
def edges(sk, p, bones):
    """What cuts the air: for each bone the farthest point of what hangs on it, and where its edge begins (scripts/heft.gd draws the trail between them)."""
    o = []
    for b in bones:
        b, lo_, *only = b if isinstance(b, (tuple, list)) else (b, .45)
        if b not in sk.names: print('  VỆT: không có xương', b); continue
        i = sk.i(b); q = p.v[p.w.argmax(1) == i] - sk.at(b)
        if only: tip = np.array(only[0], float)
        else: d = np.linalg.norm(q, axis=1); tip = q[d >= np.quantile(d, .995)].mean(0)
        o.append([b, [round(float(x), 3) for x in tip], [round(float(x), 3) for x in tip * lo_]])
    return o


def finish(name, sk, M, C, pal, speed, tall, looks=None, lights=None, rays=36, looks_at=False, sheer=False, own=None, far=.40):
    """Checks that every point hangs on a bone, works out the open sky and writes the body. Parts marked clear lie hidden at rest and keep full light."""
    pad(sk, M)
    for j, q in enumerate(M.parts):
        bad = ~(q.w.sum(1) > 1e-6) | ~np.isfinite(q.w).all(1)
        if bad.any(): print('  UNBOUND', name, 'part', j, 'points', bad.sum(), 'of', len(bad), 'near', q.v[bad].mean(0).round(2))
    p = M.whole(); clear = np.concatenate([np.full(len(q.v), getattr(q, 'clear', 0.)) for q in M.parts]); solid = [q for q in M.parts if not getattr(q, 'clear', 0.)]; ao = np.ones(len(p.v)); ao[clear == 0] = shade(join(solid), rays, far) ** 1.1; ao = np.maximum(ao, clear)
    if own and 'vet' in own: own['vet'] = edges(sk, p, own['vet'])
    sk.meta = dict(kind='boss', tall=tall, speed=speed, looks=looks or {}, sheer=sheer, looks_at=looks_at, pal={str(j + 1): c for j, c in enumerate(pal)}, lights=lights or [], **(own or {})); os.makedirs(OUT, exist_ok=True); save(OUT + '/%s.bin' % name, sk, p, C, ao); t = np.array([len(q.f) for q in M.parts])
    print(name, 'points', len(p.v), 'faces', len(p.f), 'bones', len(sk.names), 'clips', {n: round(c['secs'], 2) for n, c in C.all.items()}, 'heaviest', sorted(t.tolist(), reverse=True)[:6]); return p


if __name__ == '__main__':
    import bosses      # the files of the bosses fasten themselves to this copy, not to __main__
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'boss_[0-9][0-9].py'))): importlib.import_module(os.path.basename(f)[:-3])
    for n in sys.argv[1:] or list(bosses.BOSS): bosses.BOSS[n]()      # one after the other: one of them alone fills a processor
