"""The store of small things that make a body look lived in: buttons, seams, rips with straw, nails, roots, corn, bird skulls, chains, things that hang and swing.
Every function gives a Part, or puts it on the body itself. Used by rivals.py and beasts_men.py."""
from beasts_men import *
import arms as AR


def ring_of(c, ax, r, n=14): R = frame(unit(A(*ax))); a = np.arange(n) / n * TAU; return A(*c) + (R[:, 0] * np.sin(a)[:, None] + R[:, 1] * np.cos(a)[:, None]) * r


def twist(P, r, col='b89a68', closed=False, strands=3, pitch=4.2, sides=4, stuff=CLOTH, fine=3.4, **kw):
    """A rope whose strands are really there: each is a tube wound round the path."""
    P = np.asarray(P, float); P = np.vstack([P, P[:1]]) if closed else P; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(int(L[-1] / (r * fine)), 6); t = np.linspace(0, L[-1], n, endpoint=not closed); Q = np.stack([np.interp(t, L, P[:, i]) for i in range(3)], 1); T = unit(np.roll(Q, -1, 0) - np.roll(Q, 1, 0)) if closed else unit(np.gradient(Q, axis=0)); u = np.zeros_like(Q); u[0] = frame(T[0])[:, 0]
    for i in range(1, n): u[i] = unit(u[i - 1] - T[i] * (u[i - 1] @ T[i]))
    w = np.cross(T, u); turns = max(round(L[-1] / (r * pitch * TAU / 2)), 1); c = hexc(col) if isinstance(col, str) else np.asarray(col, float); out = []
    slip = np.arctan2((u[0] - T[-1] * (u[0] @ T[-1])) @ w[-1], u[0] @ u[-1]) if closed else 0.      # a closed rope must meet itself
    for s in range(strands): a = t / L[-1] * (turns * TAU + slip) + s * TAU / strands; out.append(tube(Q + (u * np.cos(a)[:, None] + w * np.sin(a)[:, None]) * r * .52, r * .56, sides, closed=closed, stuff=stuff, col=c * (.90 + .12 * s / strands), **kw))
    return join(out)


def nail(p, n, r=.010, col='6a625a', stuff=METAL, **kw): return lathe([(0, r * .55), (r * .6, r * .45), (r, 0), (r, -r * .3)], 7, stuff=stuff, col=hexc(col), edge=.4, **kw).map(clans.onto(unit(A(*n))), p)


def button(p, n, r=.014, col='7a5a38', thread='2a1d14', turn=0.):
    """A turned wooden button with a rim, four holes and its thread."""
    T = clans.onto(unit(A(*n))) @ rot((0, 1, 0), turn); q = [lathe([(0, r * .20), (r * .62, r * .18), (r * .72, r * .34), (r * .92, r * .30), (r, r * .05), (r * .9, -r * .2), (0, -r * .2)], 14, stuff=WOOD, col=hexc(col))]; q += [tube([(x * r * .28, r * .22, -r * .26), (0, r * .40, 0), (-x * r * .28, r * .22, r * .26)], r * .085, 4, stuff=CLOTH, col=hexc(thread)) for x in (1, -1)]; return join(q).map(T, p)


def seam(c, pts, size=.012, gap=.020, col='2a1d14', lift=.003, r=.0022, cross_=False, ray=None, wild=.15, seed=0):
    """Stitches across a line that lies on the clay c."""
    P = np.asarray(pts, float); g = np.random.default_rng(seed); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(int(L[-1] / gap), 2); t = np.linspace(gap * .4, L[-1] - gap * .4, n); Q = np.stack([np.interp(t, L, P[:, i]) for i in range(3)], 1); Q = c.hit(Q, A(*ray), 0.) if ray is not None else c.onto(Q); N = c.slope(Q); T = unit(np.gradient(Q, axis=0)); S = unit(np.cross(N, T)); out = []
    for i in range(n):
        for k in ((1, -1) if cross_ else (1,)): d = S[i] * size * (1 + g.normal() * wild) + T[i] * size * (.55 * k if cross_ else .2 * g.normal()); out.append(tube([Q[i] - d + N[i] * lift * .2, Q[i] + N[i] * (lift + r), Q[i] + d + N[i] * lift * .2], r, 4, stuff=CLOTH, col=hexc(col)))
    return join(out)


def fold(c, pts, r, col, lift=.0, stuff=CLOTH, flat=.45, ray=None, slot=0, n=None, sides=7):
    """A hem or a welt: a flattened roll of cloth along a line on the clay."""
    P = np.asarray(pts, float); P = curve(P, n) if n else P; Q = c.hit(P, A(*ray), lift) if ray is not None else c.onto(P, lift); N = c.slope(Q); return tube(Q, np.tile([r * flat, r], (len(Q), 1)), sides, ref=N, stuff=stuff, slot=slot, col=hexc(col) if isinstance(col, str) else col)


def corn(L=.13, r=.022, col='d9a32c', husk='c9b27a', seed=0, grains=8):
    """A dry cob of maize hanging by its husk: rows of grains with gaps where birds have been, four leaves turned back."""
    g = np.random.default_rng(seed); R, C = 11, grains * 2; y = np.linspace(-.02, -.98, R * 2 + 1); a = np.arange(C) / C * TAU; rr = np.interp(-y, [0, .06, .3, .7, .92, 1], [r * .5, r * .8, r, r * .9, r * .5, r * .1]); up = (np.arange(len(y)) % 2)[:, None]; on = (np.arange(C) % 2)[None]; row = np.arange(len(y))[:, None] // 2; gone = (g.random((R + 1, grains)) < .10)[row, (np.arange(C)[None] // 2)]; k = up * on; q = rr[:, None] * (1 - .16 * (1 - k) - .22 * k * gone); V = np.stack([np.cos(a)[None] * q, np.broadcast_to(y[:, None] * L, q.shape), np.sin(a)[None] * q], -1).reshape(-1, 3); shade_ = ((.55 + .45 * k) * (1 - .45 * gone * k) * g.uniform(.82, 1.12, (R + 1, grains))[row, np.arange(C)[None] // 2]).reshape(-1)
    n = len(y); i, j = np.meshgrid(np.arange(n - 1), np.arange(C), indexing='ij'); j2 = (j + 1) % C; F = np.concatenate([np.stack([i * C + j, i * C + j2, (i + 1) * C + j], -1).reshape(-1, 3), np.stack([i * C + j2, (i + 1) * C + j2, (i + 1) * C + j], -1).reshape(-1, 3)]); O = V * A(1, 0, 1); p = Part(V, F, stuff=BONE, col=hexc(col) * shade_[:, None]); p.n = np.where(((p.n * O).sum(1) < 0)[:, None], -p.n, p.n); q = [wind(p)]
    for i in range(4): a = i * TAU / 4 + g.uniform(-.3, .3); o = A(np.cos(a), 0, np.sin(a)); s = A(-np.sin(a), 0, np.cos(a)); t = np.linspace(0, 1, 7); C_ = np.outer(r * (.5 + 1.5 * np.sin(t * 2.2)), o) + np.outer(L * (.12 - .75 * t + .25 * np.sin(t * PI)), A(0, 1, 0)); G = C_[:, None] + s * (np.linspace(-1, 1, 4)[None] * (r * .95 * np.sin(PI * (.18 + .8 * t)) ** .8)[:, None])[..., None]; q.append(sheet(G, .0014, o, (L, .1), stuff=CLOTH, col=hexc(husk) * g.uniform(.85, 1.1)))
    return join(q)


def like(h, part, ref, each=0):
    """Hangs a part on what another part already hangs on: every point takes the weights of the nearest points of ref. each: so many threads, every one stiff from its root."""
    from scipy.spatial import cKDTree
    N = len(h.sk.names); W = np.pad(ref.w, ((0, 0), (0, N - ref.w.shape[1]))); d, i = cKDTree(ref.v).query(part.v if not each else np.repeat(part.v[::len(part.v) // each], len(part.v) // each, 0), k=4); f = 1 / (d + 1e-4) ** 2; f /= f.sum(1, keepdims=True); W = (W[i] * f[..., None]).sum(1)
    return h.M.add(part, w=W)


def on_cloth(G, r, c, lift=.004):
    """Points and normals on a grid of cloth, by share of its rows and columns."""
    R, C = G.shape[:2]; from scipy.ndimage import map_coordinates as mc; ij = [np.clip(np.asarray(r, float), 0, 1) * (R - 1), np.clip(np.asarray(c, float), 0, 1) * (C - 1)]; f = lambda X: np.stack([mc(X[..., i], ij, order=1, mode='nearest') for i in range(3)], -1); N = unit(np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))); mid = G.mean((0, 1)) * A(1, 0, 1); N = N * np.sign(((G - mid) * N * A(1, 0, 1)).sum(-1, keepdims=True).mean() + 1e-9); n = unit(f(N)); return f(G) + n * lift, n


def sewn(h, ref, G, r, c, size, col, seed=0, lift=.005, thread='1d140d', stuff=CLOTH):
    """A scrap sewn on hanging cloth, with its big stitches; it moves with the cloth. size: shares of the rows and columns."""
    g = np.random.default_rng(seed); u, v = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 7), indexing='ij'); rr = r + size[0] * u * (1 + .12 * np.sin(v * 3 + seed)); cc = c + size[1] * v * (1 + .12 * np.cos(u * 3 + seed)); P, N = on_cloth(G, rr, cc, lift); q = sheet(P, .004, N[3, 3], (.1, .1), stuff=stuff, col=hexc(col)); like(h, q, ref); st = []
    for i in range(18):
        a = i / 18 * TAU; w = 1 / max(abs(np.cos(a)), abs(np.sin(a))); e, n = on_cloth(G, r + size[0] * w * np.sin(a) * A(.72, .95, 1.20), c + size[1] * w * np.cos(a) * A(.72, .95, 1.20), lift + .003); st.append(tube(e + n * A(0, .004, -.003)[:, None], .0032, 4, stuff=CLOTH, col=hexc(thread)))
    like(h, join(st), ref); return q


def rip(h, c, p, d, L, wide, bind, col, straw, tip, seed=0, n=26):
    """A rip in a stuffed coat: dark inside, its lips curled out, straw coming through, two stitches that still hold."""
    p = c.onto(A(*p)[None])[0]; N = c.slope(p[None])[0]; d = unit(A(*d) - N * (N @ A(*d))); s = np.cross(N, d); t = np.linspace(-1, 1, 11); w = wide * (1 - t ** 2) ** .7; g = np.random.default_rng(seed); out = []
    G = np.stack([c.onto(p + d * (t * L)[:, None] + s * (w * u)[:, None], .0015) for u in (-1, 0, 1)], 1); out.append(sheet(G, .001, N, hem=False, stuff=CLOTH, col=hexc('120b07')))
    for u in (-1, 1): Q = c.onto(p + d * (t * L)[:, None] + s * (w * u)[:, None], .004); out.append(tube(Q, np.stack([.0042 + 0 * t, .0075 + .003 * g.random(11)], 1), 6, ref=c.slope(Q), stuff=CLOTH, col=hexc(col)))
    for x in (-.55, .5): e = [c.onto((p + d * x * L + s * u * wide * 1.5)[None], .003)[0] for u in (-1, 0, 1)]; out.append(tube([e[0], e[1] + N * .006, e[2]], .0026, 4, stuff=CLOTH, col=hexc('1d140d')))
    h.M.add(join(out), bind, eps=.03, soft=0); x = g.uniform(-.8, .8, n); r = p + d * (x * L)[:, None] + s * (g.uniform(-.6, .6, n) * wide * (1 - x ** 2))[:, None]; h.M.add(locks(r, N + d * x[:, None] * .5 + g.normal(size=(n, 3)) * .45, .085 * g.uniform(.5, 1.3, n), .0052, .5, 3, 4, (0, -1, 0), .5, .05, seed, col=np.asarray(straw), tipcol=tip, vary=.3, stuff=HAIR, norm=np.tile(N, (n, 1))), bind, eps=.03, soft=0)


def timber(P, r, col, seed=0, sides=16, n=40, deep=.10, split=2):
    """A pole as it was cut: ridges and splits along the grain, knots, and the pale rings of its sawn ends."""
    q = tube(P, np.asarray(r), sides, n=n, stuff=WOOD, col=hexc(col)); g = np.random.default_rng(seed); P = curve(P, n); T = unit(np.gradient(P, axis=0)); i = np.argmin(((q.v[:, None] - P[None]) ** 2).sum(-1), 1); o = q.v - P[i]; ax = T[i]; o = o - ax * (o * ax).sum(1)[:, None]; R = np.linalg.norm(o, axis=1); u = frame(T[n // 2]); a = np.arctan2(o @ u[:, 1], o @ u[:, 0]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))][i]; f = noise(np.stack([np.cos(a) * 3.2 + seed, np.sin(a) * 3.2, L * 5], 1)) - .5; cut = 0 * a
    for _ in range(split): b, m, w = g.uniform(-PI, PI), g.uniform(.15, .85) * L.max(), g.uniform(.12, .30) * L.max(); cut = np.maximum(cut, np.exp(-(((a - b - .6 * (L - m) + PI) % TAU - PI) / .28) ** 2) * smooth(w, w * .3, np.abs(L - m)))
    side = R > R.max() * .3; q.v += unit(o) * (np.where(side, f * 2.4 * deep - cut * .30, 0) * R)[:, None]; q.col = q.col * (.80 + .5 * (f + .5) - .55 * cut)[:, None]; end = (np.abs(q.n @ np.asarray(T[0])) > .8) | (np.abs(q.n @ np.asarray(T[-1])) > .8); q.col = np.where(end[:, None], hexc('b08a5c') * (.8 + .3 * np.sin(R[:, None] * 900)), q.col); m = normals(q.v, q.f); m *= np.sign((m * o).sum(1, keepdims=True) + 1e-9); q.n = np.where(end[:, None], q.n, m); return wind(q)


def birdskull(s=1., col='d8ccb0'):
    """A crow's skull that hangs by its nape, its beak down."""
    c = Clay((-.035, -.10, -.035), (.035, .04, .045), .0024); c.ball((0, .0, 0), (.021, .024, .022), 0); c.cone((0, -.018, .010), (0, -.082, .004), .0125, .0022, .012); c.ball((.0155, -.012, .010), .0088, .003, '-', sym=True); c.ball((.0045, -.036, .018), (.0024, .007, .006), .002, '-', sym=True); p = c.part(620, stuff=BONE, col=hexc(col)); d = np.minimum(*[np.linalg.norm(p.v - A(g * .0150, -.012, .010), axis=1) for g in (1, -1)]); p.col *= (.18 + .82 * smooth(.005, .010, d))[:, None]; return p.map(None, (0, 0, 0), s)


def skull(s=1., col='cfc4a8', tris=700, jaw=True):
    """A man's skull, looking to +z, standing on its teeth."""
    c = Clay((-.10, -.10, -.12), (.10, .13, .12), .0044); c.ball((0, .035, -.012), (.068, .070, .082), 0); c.cone((0, -.005, .045), (0, -.040, .052), .040, .030, .025); c.ball((.045, .000, .045), (.020, .014, .026), .015, sym=True); c.ball((.027, .012, .078), (.0185, .0175, .030), .006, '-', sym=True); c.ball((0, -.016, .088), (.009, .014, .020), .004, '-')
    if jaw: c.path([(-.045, -.020, .0), (-.036, -.066, .045), (0, -.074, .068), (.036, -.066, .045), (.045, -.020, .0)], [.012, .012, .014, .012, .012], .008)
    p = c.part(tris, stuff=BONE, col=hexc(col)); d = np.minimum(np.linalg.norm((np.abs(p.v) * A(1, 0, 0) + p.v * A(0, 1, 1) - A(.027, .012, .070)) / A(1, 1, 1.3), axis=1) - .017, np.linalg.norm(p.v - A(0, -.016, .080), axis=1) - .010); p.col *= (.14 + .86 * smooth(-.002, .006, d))[:, None]; p.col *= (.75 + .35 * noise(p.v * 40))[:, None]; q = [p]
    if jaw: q += [box((x, -.047 - .0, .077 - 9 * x * x), (.0075, .013, .006), None, .0015, stuff=BONE, col=hexc(col) * 1.05) for x in np.linspace(-.026, .026, 7)]
    return join(q).map(None, (0, 0, 0), s)


def course(g, x0, x1, y0, y1, z0, z1, n, col, turn=None, loose=.0025, bevel=.006, gone=.0):
    """One row of cut stones from x0 to x1, each of its own length, height and shade; made in the plane of a wall that looks to +z."""
    w = g.uniform(.7, 1.35, n); e = np.r_[0, np.cumsum(w)] / w.sum() * (x1 - x0) + x0; out = []
    for i in range(n):
        if g.random() < gone: continue
        a, b = e[i] + .002, e[i + 1] - .002; d = g.uniform(-1, 1, 3) * loose; out.append(box(((a + b) / 2, (y0 + y1) / 2 + d[1] * .3, (z0 + z1) / 2 + d[2] * 1.6), (b - a, y1 - y0 - .0035, z1 - z0), rot((0, 0, 1), g.normal() * .012) @ rot((0, 1, 0), g.normal() * .02), min(bevel * g.uniform(.7, 1.5), (b - a) * .3), stuff=BONE, col=hexc(col) * g.uniform(.72, 1.18) * (1 + g.normal(size=3) * .03)))
    return out if turn is None else [q.map(turn) for q in out]


def doll(s=1., cloth='8a3a2a', straw='c9a552'):
    """A child's doll of straw: a tied head, arms of one twist, a scrap of dress."""
    g = np.random.default_rng(3); q = []
    for i in range(7): x = (i - 3) * .0045; q.append(tube(curve([(x, .03, 0), (x * 1.6, -.0, .006), (x * 1.0, -.03, 0), (x * 2.4, -.085, g.uniform(-.01, .01)), (x * 4., -.135, g.uniform(-.012, .012))], 10), np.linspace(.0052, .0022, 10), 5, stuff=HAIR, col=hexc(straw) * g.uniform(.85, 1.15)))
    q.append(orb((0, .034, 0), .021, 10, (1, 1.15, .95), stuff=CLOTH, col=hexc('c8b084'))); q += [orb((e * .008, .038, .0195), .0032, 6, stuff=CLOTH, col=hexc('1a120c')) for e in (1, -1)]
    q.append(twist([(-.060, -.022, 0), (0, -.016, .004), (.060, -.026, 0)], .0068, straw, stuff=HAIR)); q.append(tube(ring_of((0, .012, 0), (0, 1, 0), .010, 10), .003, 5, closed=True, stuff=CLOTH, col=hexc('5a3020')))
    a = np.linspace(0, TAU, 15); t = np.linspace(0, 1, 5); G = np.stack([np.stack([np.sin(a) * (.014 + .030 * v), np.full(15, -.024 - .068 * v) + .008 * np.sin(a * 5) * v, np.cos(a) * (.011 + .022 * v)], 1) for v in t]); q.append(sheet(G, .002, (0, 0, 1), (.1, .2), stuff=CLOTH, col=hexc(cloth))); return join(q).map(None, (0, 0, 0), s)


def bell(s=1., col='a8884a'): return join([lathe([(0, .0), (.012, -.002), (.018, -.012), (.021, -.032), (.030, -.050), (.032, -.054), (.028, -.056), (.018, -.040), (0, -.034)], 16, stuff=METAL, col=hexc(col), edge=.3), tube(ring_of((0, .008, 0), (0, 0, 1), .009, 10), .0028, 5, closed=True, stuff=METAL, col=hexc(col) * .8), orb((0, -.054, 0), .0075, 7, stuff=METAL, col=hexc(col) * .6)]).map(None, (0, 0, 0), s)


def chainlinks(P, size=.018, wire=.0036, col='7a7670'):
    """Links along a path, each turned a quarter from the one before."""
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(int(L[-1] / (size * 1.45)), 2); t = (np.arange(n) + .5) / n * L[-1]; f = lambda t: np.stack([np.interp(t, L, P[:, i]) for i in range(3)], -1); a = np.arange(10) / 10 * TAU; out = []
    for i, x in enumerate(t): d = unit(f(min(x + size, L[-1])) - f(max(x - size, 0))); R = frame(d); s = R[:, i % 2]; out.append(tube(f(x) + d * (np.sin(a) * size)[:, None] + s * (np.cos(a) * size * .58)[:, None], wire, 5, closed=True, stuff=METAL, col=hexc(col)))
    return join(out)


def dangle(h, name, bone, at, L, thing, r=.02, string='5a4530', thick=.004, chain=False, **spring):
    """Hangs a thing (made round 0, its loop on top) from a bone by a string that swings."""
    sk, M = h.sk, h.M; at = A(*at); s = dict(stiff=.35, drag=.35, grav=.8, kind='hang'); s.update(spring); ch = sk.chain(name, bone, [at, at + A(0, -L * .5, 0), at + A(0, -L, 0), at + A(0, -L - max(np.ptp(thing.v[:, 1]) * .8, .03), 0)], r, **s); [setattr(z, 'w', np.pad(z.w, ((0, 0), (0, len(sk.names) - z.w.shape[1])))) for z in M.parts]; P = at + A(0, -1, 0) * np.linspace(0, L + .008, 6)[:, None]
    q = chainlinks(P, thick * 3.2, thick * .7) if chain else tube(P, thick, 5, stuff=CLOTH, col=hexc(string)); M.add(q, w=along(sk, q, ch, (at[1] - q.v[:, 1]) / (L / 2 * 3), bone)); M.add(thing.map(None, at + A(0, -L, 0)), ch[-1], soft=0); return ch



def frayed(P, out, L, n, col, seed=0, wide=.0024, droop=.5):
    """Loose threads along an edge."""
    g = np.random.default_rng(seed); P = np.asarray(P, float); i = g.uniform(0, len(P) - 1.001, n); k = i.astype(int); f = (i - k)[:, None]; Q = P[k] * (1 - f) + P[k + 1] * f; o = np.broadcast_to(np.asarray(out, float), P.shape); o = o[k] * (1 - f) + o[k + 1] * f; return locks(Q, o + g.normal(size=Q.shape) * .35, L * g.uniform(.4, 1.3, n), wide, .7, 2, 3, (0, -1, 0), droop, .1, seed, col=hexc(col), vary=.25, stuff=CLOTH, norm=o)
