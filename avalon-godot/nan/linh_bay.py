"""What the seventh and eighth rivals wear besides: the plates of dead men of phu_07, the war gear of the mammoth phu_08. Called from rivals.py."""
from quai_bay import *
from scipy.spatial.transform import Rotation
from scipy import ndimage
STUD, HIDE_D = dict(stuff=METAL, slot=3), hexc('3a2618')


def riv(P, r=.0075, **kw): return join([orb_(p, r, 7, **{**STUD, **kw}) for p in P])


def strap(P, nr, wide, thick, col, n=None, **kw):
    """A band laid along P, flat on what has the normals nr."""
    return tube(P, np.tile([thick, wide], (len(P), 1)), 7, ref=np.asarray(nr), stuff=LEATHER, col=col, **kw)


def buckled(at, nr, up_, s, col=(1, 1, 1)):
    """A frame buckle with its tongue."""
    z = unit(nr); y = unit(up_ - z * (up_ @ z)); x = np.cross(y, z); return join([tube([at + (x * a + y * b * .8) * s for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))], s * .16, 6, closed=True, **STUD, col=np.asarray(col, float)), tube([at - x * s, at + z * s * .25, at + x * s * .9], s * .11, 5, n=5, **STUD, col=np.asarray(col, float))])


def wound(p, a, b, wide, deep=.75, n=3.):
    """A cut in plate from a to b (seen from the front): dark in the middle, bright where the lip was turned up."""
    a, b = A(*a), A(*b); v = p.v[:, :2]; d = b - a; t = np.clip((v - a) @ d / (d @ d), 0, 1); r = np.linalg.norm(v - a - d * t[:, None], axis=1) / (wide * (.35 + .65 * np.sin(PI * np.clip(t, .04, .96)))); m = (p.v[:, 2] > 0) & (r < n); k = np.exp(-r ** 2) * m; p.col *= (1 - deep * k)[:, None]; p.edge = np.maximum(p.edge, .9 * np.exp(-((r - 1.5) / .45) ** 2) * m); p.v = p.v - p.n * (wide * .55 * k)[:, None]


def lay(c, P, d=(0, 0, -1), lift=.003): return c.hit(np.asarray(P, float), A(*d), lift)


def skin(c, P, d, lift=0., far=.6):
    """Like Clay.hit, but by small steps: from far off, where the clay holds no true distances, hit leaps through a thin wall."""
    P = np.asarray(P, float); d = unit(A(*d)); t = np.linspace(0, far, 1200); return np.stack([p + d * t[np.argmax(k)] if (k := c.at(p + d * t[:, None]) < lift).any() else p + d * far for p in P])


# ---------------------------------------------------------------- the knight of many dead
def chest_07(h, coat, plate):
    """Two breastplates: a rising sun beaten on the one, a tower on the other; straps that hold them together, and the cuts they died of."""
    up, M = h.up, h.M; T = h.TR; ad = lambda q: M.add(q, T, eps=.05, soft=0); F = lambda P, l=.004: lay(coat, [(x, y, .5) for x, y in P], lift=l)
    for a, b, w in (((.045, up(1.41)), (.150, up(1.30)), .0065), ((-.155, up(1.37)), (-.060, up(1.22)), .0075), ((-.120, up(1.41)), (-.075, up(1.35)), .005), ((.060, up(1.21)), (.125, up(1.25)), .0055)): wound(plate, a, b, w)
    c = (.098, up(1.345)); ring = lambda r, n=20: [(c[0] + np.sin(a) * r, c[1] + np.cos(a) * r) for a in np.linspace(0, TAU, n)]; ad(tube(F(ring(.021)), .0036, 6, **STUD, col=hexc('e0b468'))); ad(join([tube(F([(c[0] + np.sin(a) * r, c[1] + np.cos(a) * r) for r in np.linspace(.029, .050 - .012 * (i % 2), 4)]), np.linspace(.0042, .0012, 4), 5, **STUD, col=hexc('e0b468')) for i, a in enumerate(np.arange(12) / 12 * TAU)]))
    x, y = -.100, up(1.30); s = .030; W = [(-1, -1.4), (-1, 1), (-1.3, 1), (-1.3, 1.8), (-.7, 1.8), (-.7, 1.4), (-.3, 1.4), (-.3, 1.8), (.3, 1.8), (.3, 1.4), (.7, 1.4), (.7, 1.8), (1.3, 1.8), (1.3, 1), (1, 1), (1, -1.4), (-1, -1.4)]; ad(tube(F([(x + a * s, y + b * s) for a, b in W]), .0033, 5, **STUD, col=(1.15,) * 3))
    # straps across the seam, with buckles; rivets by the neck and the waist
    for y0, y1, sl in ((up(1.405), up(1.385), 1), (up(1.185), up(1.20), -1)):
        n = 12; X = np.linspace(-.085, .085, n); P = F(np.stack([X, np.linspace(y0, y1, n)], 1), .009); N = np.stack([X * 2.2, 0 * X, 1 + 0 * X], 1); N = unit(N); ad(strap(P, N, .015, .0038, HIDE_D)); i = 7 if sl > 0 else 4; ad(buckled(P[i] + N[i] * .006, N[i], Y, .019, hexc('c89a52') * 1.1)); ad(riv(P[[0, n - 1]] + N[[0, n - 1]] * .003, .0068)); ad(riv(P[[1, 2, n - 3]] + N[[1, 2, n - 3]] * .003, .0026, col=hexc('15100c')))
    ad(riv(F([(.10 * np.sin(a) * 1.18, up(1.475) - .066 * h.k * np.cos(a) * 1.05) for a in np.linspace(-1.1, 1.1, 9)], .003), .0058)); ad(riv(F([(x_, up(1.075)) for x_ in np.linspace(-.13, .13, 9)], .004), .0062))


def arm_07(h):
    """What each arm has besides its plate: a winged guard at the elbow, straps on the forearm, a plate on the hand and scales over the fingers. Left arm; its twin is made with it."""
    J, k, M = h.J, h.k, h.M; e = J['fore']; d1, d2 = unit(h.d), unit(h.d2); out = unit(A(.766, .643, 0)); out = unit(out - d2 * (out @ d2)); z = k * h.limb; fw = unit(np.cross(out, d2)); fw = fw if fw[2] > 0 else -fw
    q = [lathe([(0, .022), (.016, .019), (.034, .010), (.042, 0), (.044, -.004)], 16, **STUD).map(frame(fw, out)[:, [0, 2, 1]] if 0 else np.stack([fw, out, np.cross(fw, out)], 1), e + out * .066 * z), orb_(e + out * .092 * z, .0115, 8, **STUD)]
    for a in np.arange(8) / 8 * TAU: q.append(orb_(e + out * .070 * z + (fw * np.cos(a) + d2 * np.sin(a)) * .034, .0042, 6, **STUD))
    q.append(horn([e + out * .070 * z - d2 * .010, e + out * .115 * z - d2 * .045, e + out * .135 * z - d2 * .115], .0125, 9, 7, **STUD)); M.add(join(q), 'foreL', mirror=True, soft=0)
    ln = np.linalg.norm(J['hand'] - e)
    for t in (.34, .66): c = e + d2 * ln * t; r = np.interp(t, [0, 1], [.0635, .0495]) * z; a = np.arange(18) / 18 * TAU; o = out * np.cos(a)[:, None] + fw * np.sin(a)[:, None]; M.add(join([tube(c + o * r, np.tile([.0035, .0105], (18, 1)), 6, ref=o, closed=True, stuff=LEATHER, col=HIDE_D), buckled(c + fw * (r + .005), fw, d2, .013)]), 'foreL', mirror=True, soft=0)
    H = J['hand']; M.add(lame(H + d2 * .050 * k + out * .030 * k, out, d2, .040 * k, .034 * k, .014), 'handL', mirror=True, soft=0)
    zt = fw
    for i, t in enumerate((.027, .009, -.009, -.026)):
        M.add(orb_(H + d2 * .086 * k + zt * t * k + out * .026 * k, .0098, 7, **STUD), 'handL', mirror=True, soft=0)


def helm_07(h, hel):
    """Rows of rivets, a cross-shaped breath grille on the barrel helm, a torn crest of horsehair that swings, a chain at the chin."""
    F = lambda P, l=.002: skin(hel, [(x, y, .195) for x, y in P], (0, 0, -1), l); dark = dict(stuff=LEATHER, slot=0, col=hexc('060607')); sd = lambda s, y, z: skin(hel, [(s * .219, y, z)], (-s, 0, 0), .001)[0]
    h.onhead(join([orb_(F([(s * x, y)], .0005)[0], .0072, 8, **dark) for s in (1, -1) for x in (.024, .046) for y in (.012, .036, .060)] + [riv(F([(s * .066, y) for y in np.linspace(-.03, .10, 6)] + [(s * .066, y) for y in np.linspace(.165, .215, 3)]), .0070) for s in (1, -1)] + [riv(F([(x, .160) for x in np.linspace(-.055, .055, 6)], .004), .0060, col=hexc('c89a52') * 1.5)]))
    h.onhead(join([riv([sd(s, y, z) for y, z in ((.03, -.05), (.07, -.07), (.11, -.09), (.16, -.095), (.20, -.075))], .0075) for s in (1, -1)]))
    sk, M = h.sk, h.M; R = lambda x, y, z: h.J['head'] + A(x, y, z) * h.hk; hd = [R(0, .262, .010), R(0, .372, -.030), R(0, .410, -.150), R(0, .345, -.270), R(0, .210, -.335)]; ch = sk.chain('crest', 'head', hd, .02, stiff=.75, drag=.3, grav=.6, kind='hair'); pad(sk, M); g = np.random.default_rng(12); C_ = curve(hd, 40); T_ = unit(np.gradient(C_, axis=0)); n = 210; i = np.sort(g.integers(0, 33, n)); o = g.normal(size=(n, 3)) * A(.9, .7, .6); o = unit(o - T_[i] * (o * T_[i]).sum(1, keepdims=True)); q = locks(C_[i] + o * .010, T_[i] * 1.2 + o * .38, .150 * g.uniform(.6, 1.35, n), .0105, .4, 5, 4, (0, -1, -.2), .8, .10, 7, col=hexc('8a2a22'), tipcol=hexc('3a1412'), stuff=HAIR, norm=o); M.add(q, w=along(sk, q, ch, np.clip((np.repeat(i / 39., len(q.v) // n) + .02), 0, 1), 'head'))
    h.onhead(join([lathe([(0, .285), (.010, .284), (.013, .268), (.022, .258), (.028, .246)], 12, **STUD, col=hexc('c89a52') * 1.3).map(None, (0, 0, .010))]))


def hang_07(h, hub, coat):
    """The names of the dead on slips of parchment under the swords, their tokens at the belt, a helmet with a hole in it."""
    sk, M, up = h.sk, h.M, h.up; J = h.J; ln = lambda q: tube(q, .0030, 5, stuff=CLOTH, col=hexc('6a5638')); sp = dict(stiff=.35, drag=.25, grav=1.6)
    def slip(L, W, seed): g = np.random.default_rng(seed); u, v = np.meshgrid(np.linspace(-1, 1, 6), np.linspace(0, 1, 9), indexing='ij'); G = np.stack([u * W * (1 - .1 * v), -v * L + .012 * np.where(v > .95, g.uniform(-1, 1, 6)[:, None], 0), .010 * np.sin(v * 5 + seed) + .006 * u ** 2], -1); p = sheet(G, .0022, (0, 0, 1), (L, W), stuff=CLOTH, col=hexc('d8c69a')); return join([p] + [tube([(-W * .65, -L * y, .012 + .010 * np.sin(y * 5 + seed)), (W * g.uniform(.2, .65), -L * y, .012 + .010 * np.sin(y * 5 + seed))], .0021, 4, n=5, stuff=CLOTH, col=hexc('2a1a14')) for y in (.2, .34, .48, .62)] + [lathe([(0, .006), (.013, .005), (.017, 0), (0, -.002)], 11, stuff=LEATHER, slot=0, col=hexc('a02a22')).map(rot((1, 0, 0), PI / 2), (0, -L * .82, .014 + .010 * np.sin(.82 * 5 + seed)))])
    for j, (i, r) in enumerate(((1, .62), (4, .52), (9, .66), (13, .50))): a = np.linspace(-2.18, 2.18, 15)[i]; hang(sk, M, 'ten%d_' % j, 'sw%d' % i, hub + A(np.sin(a) * r, np.cos(a) * r, -.10 - .04 * (i % 2)), .05, slip(.15 + .02 * (j % 3), .026, j), 2, ln, sp, bob=.12)
    y = up(.985); at = lambda x, z_=.5: lay(coat, [(x, y, z_)], (0, 0, -1), .030)[0]
    disc = lambda c: join([lathe([(0, .004), (.020, .004), (.024, 0), (.020, -.004), (0, -.004)], 14, stuff=METAL, col=c).map(rot((1, 0, 0), PI / 2), (0, -.020, 0)), box((0, -.018, .006), (.022, .0035, .002), None, .001, stuff=METAL, col=c * .4), box((0, -.026, .006), (.016, .0035, .002), None, .001, stuff=METAL, col=c * .4)])
    for j, (x, dr, c) in enumerate(((.120, .10, GOLD), (.138, .15, STEEL), (.156, .08, hexc('5a5650')))): hang(sk, M, 'the%d_' % j, 'hips', at(x), dr, disc(np.asarray(c)), 2, ln, sp, bob=.05)
    b = Clay((-.09, -.10, -.09), (.09, .10, .09), .0055); b.ball((0, .010, 0), (.062, .066, .068), 0); b.cone((0, .01, 0), (0, -.06, 0), .062, .064, .01); b.ball((0, -.055, 0), (.054, .080, .056), .002, '-'); b.ball((0, .012, .0), (.053, .055, .058), .002, '-'); b.block((0, -.045, .07), (.020, .034, .05), .004, .002, '-'); b.ball((.040, .040, .046), (.019, .017, .03), .003, '-'); hp = b.part(1100, **STUD, col=(.80, .78, .74)); hp.edge[:] = .25; hp.col *= (.65 + .5 * fbm(hp.v, 18.))[:, None]
    hang(sk, M, 'mu', 'hips', at(-.150) + A(-.02, 0, 0), .095, join([hp.map(rot((0, 1, 0), -.5), (0, -.066, .012)), tube(np.stack([np.sin(np.linspace(0, PI, 9)) * 0 + np.cos(np.linspace(0, PI, 9)) * .03, np.sin(np.linspace(0, PI, 9)) * .02, 0 * np.linspace(0, PI, 9) + .012], 1), .003, 5, **STUD)]), 2, lambda q: links(q, .017, .0032), dict(stiff=.4, drag=.25, grav=2.2), bob=.14)


def leg_07(h):
    J, k, M = h.J, h.k, h.M; F, N = J['foot'], J['shin']; z = k * h.limb; q = [horn([N + A(.0, .006, .098) * k, N + A(0, .018, .130) * k, N + A(0, .048, .160) * k], .015, 8, 7, **STUD)] + [orb_(N + A(x, y, zz) * k * 1.0, .0060, 6, **STUD) for x, y, zz in ((.045, .035, .062), (-.045, .035, .062), (.048, -.022, .060), (-.048, -.022, .060))]; M.add(join(q), 'shinL', mirror=True, soft=0)
    for t in (.36, .68): c = N * (1 - t) + F * t; r = np.interp(t, [0, 1], [.082, .066]) * z; a = np.arange(20) / 20 * TAU; o = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); M.add(join([tube(c + A(0, 0, -.006) * k + o * r * A(.98, 1, 1.02), np.tile([.0035, .012], (20, 1)), 6, ref=o, closed=True, stuff=LEATHER, col=HIDE_D), buckled(c + A(r + .004, 0, 0), X, Y, .016)]), 'shinL', mirror=True, soft=0)
    M.add(join([lame(F + A(.0, .045 - .028 * i, .050 + .032 * i) * k, unit(A(0, 1, .9 - .25 * i)), A(0, -.6 + .15 * i, 1), .050 * k, .022 * k, .022) for i in range(3)]), 'footL', mirror=True, soft=0)


def dropped(p, T, w, h, wide):
    """What a hand held sinks to the ground beside it and lies flat. wide: the direction of the thing (at rest) that must lie level; h: how high its shaft lies."""
    G, o = p.glob('item' + T); d = G @ Z; d1 = unit(A(d[0], 0, d[2]) + 1e-6); s = np.cross(Y, d1); wd = A(*wide); s = s if s @ (G @ wd) > 0 else -s; F = np.stack([wd, np.cross(Z, wd), Z], 1); E = np.stack([s, np.cross(d1, s), d1], 1) @ F.T; q = Rotation.from_matrix(E @ G.T).as_rotvec(); p.face('item' + T, Rotation.from_rotvec(q * w).as_matrix() @ G); P, _ = p.up('item' + T); p.t['item' + T] = p.t.get('item' + T, np.zeros(3)) + P.T @ A(0, (h - o[1]) * w, 0); return p


def fallen_07(m, fan, up_):
    """He goes down on his face; the four weapons leave the hands, the sun of swords opens and falls apart over his back."""
    g = np.random.default_rng(3); r = g.uniform(-1, 1, (15, 2)); k = m.k; TIP = [('chest', A(x, y, .15) * k) for x in (-.12, 0, .12) for y in (-.05, .10)] + [('hips', A(x, y, .15) * k) for x in (-.10, .10) for y in (-.06, .05)] + [('head', A(0, .06, .17)), ('head', A(.16, .08, .05))] + [('shin' + S, A(0, .02, .12) * k) for S in 'LR']
    def hands(p, t):
        w = smooth(.50, .86, t) ** 1.5; fan(p, .10 * w, 0., 0.); laid(p, TIP, .0)
        for i in range(15): p.turn('sw%d' % i, .10 * w * r[i, 0], 0, .16 * w * r[i, 1])
        for T, h, wd in (('R', .030, X), ('L', .045, Y), ('xR', .085, X), ('xL', .030, X)): dropped(p, T, w, h * up_, wd)
    return hands


# ---------------------------------------------------------------- the mammoth with the war drum
def lean(q, tris):
    """The same part in fewer triangles; what a point is made of comes from the nearest old one."""
    import fast_simplification as fs
    from scipy.spatial import cKDTree
    n = len(q.v); v, f = fs.simplify(q.v.astype(np.float32), q.f.astype(np.int32), max(0., 1 - tris / len(q.f))); i = cKDTree(q.v).query(v)[1]
    for k, x in list(vars(q).items()):
        if k not in ('f', 'v') and isinstance(x, np.ndarray) and len(x) == n: setattr(q, k, x[i])
    q.v, q.f = v.astype(float), f.astype(q.f.dtype); return q


def whole_locks(q, n):
    """Every lock of hair follows the skin at its root, so none is drawn out when the body folds."""
    k = len(q.v) // n; assert k * n == len(q.v); q.w = np.repeat(q.w.reshape(n, k, -1)[:, :3].mean(1), k, 0); return q


def cloth_side(sk, M, name, bone, line, L, out, col, slot=4, n=3, rows=14, tassel=True, seed=0):
    """A caparison that hangs from `line` and swings: a sheet on two rows of bones, with a woven border, a rubbed emblem and tassels with bells."""
    g = np.random.default_rng(seed); line = curve(line, 15); m = len(line); a, b = line[m // 4], line[3 * m // 4]; D = lambda q, j: q + A(out[0] * .20 * (j / n) ** .6, -L * j / n, 0); ch = [sk.chain('%s%s' % (name, k), bone, [D(q, j) for j in range(n + 1)], .05, stiff=.62, drag=.35, grav=.9, kind='cape') for k, q in (('a', a), ('b', b))]; pad(sk, M)
    t = np.linspace(0, 1, rows); G = line[None] + np.stack([out[0] * .20 * t ** .6, -L * t, 0 * t], 1)[:, None]; G[..., 0] += out[0] * .022 * np.sin(np.arange(m) * 1.7 + seed)[None] * t[:, None]; G[-1, :, 1] += .035 * g.uniform(-1, 1, m); p = sheet(G, .010, tuple(out), (L, 1), stuff=CLOTH, slot=slot, col=np.asarray(col, float)); u = np.clip((line[0, 2] - p.v[:, 2]) / (line[0, 2] - line[-1, 2]), 0, 1); v = np.clip((line[:, 1].mean() - p.v[:, 1]) / L, 0, 1)
    def bind(q): u = np.clip((line[0, 2] - q.v[:, 2]) / (line[0, 2] - line[-1, 2]), 0, 1); v = np.clip((line[:, 1].mean() - q.v[:, 1]) / L, 0, 1); f = smooth(.25, .75, u)[:, None]; return along(sk, q, ch[0], v, bone) * (1 - f) + along(sk, q, ch[1], v, bone) * f
    p.col *= (.70 + .45 * fbm(p.v, 7.))[:, None] * (1 - .35 * smooth(.6, 1., v))[:, None]; M.add(p, w=bind(p)); o = A(*out) * .017; q = []; W = lambda y, z: np.stack([ndimage.map_coordinates(G[..., i], [(rows - 1) / 2 - np.asarray(y) / L * (rows - 1), (m - 1) / 2 - np.asarray(z) / (line[0, 2] - line[-1, 2]) * (m - 1)], order=1) for i in range(3)], -1) + o
    for k in (rows - 3, rows - 2): q.append(tube(G[k] + o, np.tile([.003, .009], (m, 1)), 6, ref=np.tile(A(*out), (m, 1)), stuff=CLOTH, slot=0, col=hexc('c8a452')))
    thr = dict(stuff=CLOTH, slot=0, col=hexc('d8c08a')); wh = np.linspace(0, TAU, 26); q += [tube(W(np.cos(wh) * r, np.sin(wh) * r), .0070, 5, **thr) for r in (.055, .100)] + [tube(W(np.cos(w) * np.linspace(.055, .100, 4), np.sin(w) * np.linspace(.055, .100, 4)), .0062, 5, **thr) for w in np.arange(8) / 8 * TAU]
    if tassel:
        for i in range(1, m, 2): e = G[-1, i]; q += [lathe([(.004, .012), (.013, .006), (.015, -.008), (.018, -.016), (0, -.017)], 9, stuff=METAL, slot=0, col=hexc('c89a52')).map(None, e + A(0, -.012, 0)), locks(np.tile(e + A(0, -.026, 0), (7, 1)) + g.normal(size=(7, 3)) * .004, A(0, -1, 0) + g.normal(size=(7, 3)) * .14, .075, .007, .5, 3, 4, seed=i, slot=0, col=hexc('8a2a22'), stuff=HAIR)]
    q = join(q); M.add(q, w=bind(q))


def face_08(sk, M, c, J):
    """The face of the old beast: a plate of iron on the brow, lids round small bright eyes, creases, tufts of lashes, the scars of a spear."""
    q = []; rows = ((1.545, .095), (1.475, .108), (1.395, .100), (1.315, .086))
    for i, (y, w) in enumerate(rows): P = skin(c, [(x, y, 1.05) for x in (0,)], (0, 0, -1), .020, .5)[0]; n = unit(c.slope(P[None])[0] * A(.2, .6, 1)); q.append(lame(P + n * .004 * i, n, A(0, -1, 0), w, .056, .052, .92 - .05 * i))
    P = skin(c, [(0, 1.475, 1.05)], (0, 0, -1), .03, .5)[0]; q += [lathe([(0, .030), (.018, .026), (.040, .012), (.052, 0), (.054, -.008)], 18, **STUD, col=hexc('c89a52') * 1.2).map(rot((1, 0, 0), PI / 2), P), horn([P + A(0, 0, .01), P + A(0, .015, .10), P + A(0, .07, .19)], .026, 11, 9, **STUD)] + [orb_(P + A(np.cos(a) * .040, np.sin(a) * .040, .014), .0062, 6, **STUD) for a in np.arange(8) / 8 * TAU]
    for s in (1, -1): X_ = np.linspace(.085, .235, 9); pt = skin(c, [(s * x, 1.500 - .55 * (x - .085), 1.05) for x in X_], (0, 0, -1), .008, .6); q.append(tube(pt, np.tile([.005, .015], (9, 1)), 6, ref=unit(c.slope(pt)), stuff=LEATHER, col=HIDE_D))
    M.add(join(q), 'q_head', soft=0)
    for s in (1, -1):
        e = skin(c, [(s * .42, 1.425, .845)], (-s, 0, -.18), .002, .6)[0]; nr = unit(c.slope(e[None])[0]); T = np.stack([unit(np.cross(Y, nr)), unit(np.cross(nr, np.cross(Y, nr))), nr], 1); L_ = lambda f, r0, r1, n=13: [e + T @ A(np.cos(a) * r0, np.sin(a) * r1 * f, .012 * np.sin(a)) for a in np.linspace(0, PI, n)]
        k = [orb_(e, .023, 14, stuff=GLOW, slot=5, glow=1.2), orb_(e + nr * .0165 + T @ A(.003 * -s, -.002, 0), .0105, 9, stuff=EYE, slot=0, col=hexc('0a0a0c')), tube(L_(1, .034, .023), .0095, 7, stuff=HIDE, slot=1, col=(.55,) * 3), tube(L_(-1, .034, .021), .0080, 7, stuff=HIDE, slot=1, col=(.60,) * 3)] + [tube(L_(f, .034 + .017 * i, .024 + .016 * i, 13)[a0:a1], np.r_[.0012, np.full(a1 - a0 - 2, .0055), .0012], 6, stuff=HIDE, slot=1, col=(.72,) * 3) for f, i, a0, a1 in ((1, 1, 2, 12), (1, 2, 4, 10), (-1, 1, 3, 11), (-1, 2, 6, 12))]
        k.append(locks(np.array(L_(1, .034, .027, 11)), np.array([T @ A(np.cos(a) * .7, .9, .9) for a in np.linspace(0, PI, 11)]), .050, .0052, .4, 3, 4, (0, -1, 0), .5, seed=4, slot=2, stuff=HAIR)); M.add(join(k), 'q_head', soft=0)


def tusk_rot(p, T_, u0, seed=0):
    """Old ivory: darker and grooved toward the root, stained in rings, with cracks along it."""
    d = np.linalg.norm(p.v[:, None] - T_[None], axis=2).argmin(1) / (len(T_) - 1.); p.col *= (.62 + .42 * smooth(.0, .55, d))[:, None] * (1 - .22 * smooth(.52, .60, fbm(p.v * A(1, 3, 1), 16. + seed)))[:, None]; return p


def gear_08(sk, M, PY):
    """What hangs from the platform: round shields on the rails, skulls and bells on ropes, a horn, a quiver of broken spears."""
    sp = dict(stiff=.35, drag=.25, grav=2.0); rp = lambda q: tube(q, .0065, 5, stuff=CLOTH, col=hexc('a88a58')); OAK_ = hexc('6e5236')
    def shield(col, seed): g = np.random.default_rng(seed); b = lathe([(0, .030), (.05, .029), (.11, .020), (.158, .004), (.162, -.004), (.11, .008), (0, .016)], 26, stuff=WOOD, col=OAK_ * 1.1); a = np.arctan2(b.v[:, 0], b.v[:, 2]); r = np.hypot(b.v[:, 0], b.v[:, 2]); m = (r > .05) & (np.floor(a / TAU * 6) % 2 == 0); b.col[m] = hexc(col) * (.7 + .5 * fbm(b.v[m], 22.))[:, None]; rim_ = np.arange(26) / 26 * TAU; o = np.stack([np.sin(rim_), 0 * rim_, np.cos(rim_)], 1); return join([b, tube(o * .160, np.tile([.010, .009], (26, 1)), 6, ref=o, closed=True, **STUD), lathe([(0, .062), (.020, .058), (.038, .042), (.046, .026)], 14, **STUD), riv(o[::3] * .160 + A(0, .012, 0), .0075), tube([A(g.uniform(-.1, .1), .029, g.uniform(-.1, 0)), A(g.uniform(-.1, .1), .029, g.uniform(.05, .11))], .003, 5, n=5, stuff=LEATHER, slot=0, col=hexc('140e0a'))])
    for s in (1, -1):
        for i, (z, col) in enumerate(((-.40, 'a8342a'), (.02, '3a4a66'))): M.add(shield(col, i + s + 3).map(rot((0, 1, 0), .3 * i) @ rot((0, 0, 1), -s * PI / 2), A(s * .445, PY + .085, z)), 'q_spine', soft=0)
    sc = Clay((-.09, -.10, -.09), (.09, .09, .10), .0050); sc.ball((0, .020, -.012), (.052, .054, .064), 0); sc.ball((0, .0, .036), (.038, .032, .028), .025); sc.ball((.022, .004, .060), (.0145, .0125, .022), .004, '-', sym=True); sc.cone((0, -.012, .066), (0, -.026, .074), .004, .009, .003, '-'); sc.path([(-.026, -.034, .046), (0, -.040, .062), (.026, -.034, .046)], [.009] * 3, .012); sk_ = sc.part(1000, stuff=BONE, slot=6); near = np.minimum(*[np.linalg.norm(sk_.v - A(s * .022, .004, .050), axis=1) for s in (1, -1)]); sk_.col *= (.22 + .78 * smooth(.011, .020, near))[:, None]; sk_ = join([sk_] + [box((x * .008, -.047, .058 - abs(x) * .0025), (.0062, .013, .006), None, .001, stuff=BONE, slot=6, col=(.95,) * 3) for x in (-2, -1, 0, 1, 2)])
    bell = lambda: join([lathe([(0, .0), (.014, -.003), (.024, -.022), (.030, -.052), (.040, -.066), (.034, -.066), (.024, -.050), (0, -.020)], 16, stuff=METAL, col=hexc('b88a42')), orb_((0, -.066, 0), .011, 7, stuff=METAL, col=hexc('5a4a30'))])
    for j, (s, z, d, it) in enumerate(((1, .20, .16, 0), (1, -.18, .10, 1), (1, -.58, .20, 0), (-1, .20, .12, 1), (-1, -.18, .18, 0), (-1, -.58, .13, 1))): hang(sk, M, 'treo%d_' % j, 'q_spine', (s * .455, PY - .045, z), d, sk_.copy().map(rot((0, 1, 0), s * PI / 2), (0, -.060, 0)) if it == 0 else bell(), 2, rp, sp, bob=.12)
    g = np.random.default_rng(6)
    for i in range(5): a = A(-.34 + .055 * i, PY + .02, -.60 + .02 * (i % 2)); b = a + A(g.uniform(-.14, .05), g.uniform(.50, .74), g.uniform(-.16, -.02)); M.add(join([tube([a, b], .0105, 6, n=4, stuff=WOOD, col=OAK_ * g.uniform(.7, 1.1))] + ([horn([b, b + unit(b - a) * .13], .020, 6, 4, **STUD)] if i % 2 == 0 else [horn([b, b + unit(b - a) * .03], .0105, 3, 5, stuff=WOOD, slot=0, col=hexc('b89468'))])), 'q_spine', soft=0)


def icy(sk, M, h):
    """The drummer of bone: eyes that burn small and deep, a beard of icicles, a necklace of teeth, bound wrists."""
    for p in M.parts if 0 else h.M.parts:
        if (p.stuff == GLOW).all() and len(p.v) < 400: c = p.v.mean(0); p.v = c + (p.v - c) * .62 - A(0, 0, .012) * h.hk
    k, up = h.k, h.up; a = np.linspace(-1.25, 1.25, 15); P = A(0, up(1.40), -.01) + np.stack([np.sin(a) * .105 * k, -.085 * np.cos(a) ** 2 * k, np.cos(a) * .115 * k + .012], 1); h.M.add(join([tube(P, .0042, 5, stuff=LEATHER, col=hexc('2a1a10'))] + [horn([p, p + A(0, -.026, .006), p + A(0, -.048, -.002)], .0085, 6, 6, stuff=BONE, slot=6, col=(.95,) * 3) for p in P[1:-1]]), 'chest', soft=0)
    g = np.random.default_rng(2); h.onhead(join([horn([(x, .012 + .3 * abs(x), .080 - abs(x) * .5), (x * 1.05, -.03 - g.uniform(0, .03), .088 - abs(x) * .5), (x * 1.08, -.08 - g.uniform(.0, .05) + abs(x), .086 - abs(x) * .5)], .0072, 7, 5, stuff=STONE, slot=0, col=hexc('cfe6f4')) for x in np.linspace(-.045, .045, 9)]), 'jaw')
    for t in np.linspace(.62, .92, 7): c = h.J['fore'] * (1 - t) + h.J['hand'] * t; d = h.d2; h.M.add(tube(np.stack([c + (frame(d)[:, 0] * np.cos(w) + frame(d)[:, 1] * np.sin(w)) * .019 * k for w in np.arange(10) / 10 * TAU]), .0052 * k, 5, closed=True, stuff=CLOTH, col=hexc('8a2a22') * (.8 + .4 * (t * 7 % 1))), 'foreL', mirror=True, soft=0)
