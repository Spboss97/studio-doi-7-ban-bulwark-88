"""What the shield guard, the thorn archer and the exiled knight wear and carry over their plain clothes: fur, chains, leaves, tack, trophies.
Few triangles each: a hundred of these can stand on one map. Called from beasts_men.py and beasts.py."""
import kho as KH
from kho import *


def pad(sk, M): [setattr(z, 'w', np.pad(z.w, ((0, 0), (0, len(sk.names) - z.w.shape[1])))) for z in M.parts]


def leaves(r, d, n, L, wide=.42, seed=0, col=(1, 1, 1), vary=.22, fold_=.25, droop=.35, **kw):
    """Leaves of eight triangles each: base, two shoulders, a raised rib, a tip that droops."""
    g = np.random.default_rng(seed); r, d, n = (np.asarray(x, float) for x in (r, d, n)); N = len(r); d = unit(d); s = unit(np.cross(d, n)); n = unit(np.cross(s, d)); L = np.broadcast_to(L, (N,))[:, None]; w = L * wide * g.uniform(.8, 1.2, (N, 1)) / 2; dn = A(0, -1, 0) * droop
    P = np.stack([r, r + d * L * .42 + s * w + n * w * fold_, r + d * L * .45 + dn * L * .05, r + d * L * .42 - s * w + n * w * fold_, r + d * L * .95 + dn * L * .45], 1); V = np.concatenate([P, P - n[:, None] * .0012], 1).reshape(-1, 3); f = np.array([[0, 1, 2], [0, 2, 3], [1, 4, 2], [2, 4, 3]]); f = np.concatenate([f, f[:, ::-1] + 5]); F = (np.arange(N)[:, None, None] * 10 + f).reshape(-1, 3)
    c = np.broadcast_to(np.asarray(col, float), (N, 3)) * g.uniform(1 - vary, 1 + vary, (N, 1)); k = np.tile([.55, 1, .75, 1, 1.15], 2); q = Part(V, F, **kw); q.col = np.repeat(c, 10, 0) * np.tile(k, N)[:, None]; q.n = normals(q.v, q.f); return q


def ribbon(h, name, bone, at, L, wide, n=5, out=(0, 0, 1), col=(1, 1, 1), slot=4, tails=True, dirn=(0, -1, 0), thick=.003, seed=0, **spring):
    """A strip of cloth on a swinging chain, torn in two at its end."""
    sk, M = h.sk, h.M; at = A(*at); d = unit(A(*dirn)); o = unit(A(*out)); s = np.cross(d, o); sp = dict(stiff=.45, drag=.4, grav=.45, kind='hang'); sp.update(spring); ch = sk.chain(name, bone, [at + d * L * i / 3 for i in range(4)], .02, **sp); pad(sk, M); t = np.linspace(0, 1, n + 1); g = np.random.default_rng(seed); G = np.stack([np.stack([at + d * L * q * (1 - (.22 if tails and abs(u) < .1 and i == n else 0) - .06 * g.random() * (i == n)) + s * u * wide / 2 * (1 - .15 * np.sin(q * 5)) + o * .010 * np.sin(q * 6 + u) for u in (-1, -.5, 0, .5, 1)]) for i, q in enumerate(t)])
    q = sheet(G, thick, o, (L, wide), stuff=CLOTH, slot=slot, col=np.asarray(col, float)); M.add(q, w=along(sk, q, ch, ((q.v - at) @ d) / L, bone)); return ch


def rivets(P, N, r=.008, **kw): kw = {'stuff': METAL, 'edge': .4, **kw}; return join([lathe([(0, r * .6), (r * .7, r * .4), (r, 0)], 6, **kw).map(clans.onto(n), p) for p, n in zip(P, N)])


def dress_khien(h, coat, sh, mid, R0, X):
    """The guard's fur, chains, trophies, and all that his shield has met."""
    k, up, J, M, sk = h.k, h.up, h.J, h.M, h.sk; g = np.random.default_rng(31); HD = A(0, 0, -1)
    # a wolf's pelt round the neck, over the plate
    n = 230; a = g.uniform(0, TAU, n); y = g.uniform(0, 1, n); r = np.stack([np.sin(a) * (.112 + .085 * y), 1.478 - .062 * y + .016 * np.cos(a), np.cos(a) * (.105 + .055 * y) - .020], 1) * A(k, 0, k) + A(0, 1, 0) * up(1)* 0; r[:, 1] = [up(v) for v in 1.482 - .055 * y - .012 * np.cos(a)]; o = np.stack([np.sin(a), .55 - .5 * y, np.cos(a)], 1)
    KH.like(h, locks(r, o + g.normal(size=(n, 3)) * .28, .115 * k * g.uniform(.7, 1.25, n), .0135, .45, 3, 4, (0, -1, 0), .55, .05, 3, col=hexc('4e4034'), tipcol=hexc('a8967c'), vary=.28, stuff=HAIR, norm=o), sh, n)
    # rivets on the belly of the plate, laces of the sides, a chain across
    w = np.linspace(-1.0, 1.0, 9); P = coat.hit(np.stack([np.sin(w) * .5, np.full(9, up(1.078)), np.cos(w) * .5], 1), -np.stack([np.sin(w), 0 * w, np.cos(w)], 1), .0); M.add(rivets(P, coat.slope(P), .0085, slot=3, col=(1.15,) * 3), h.TR, eps=.03, soft=0)
    P = coat.onto(curve([(-.15 * k, up(1.40), .10), (-.02, up(1.27), .2), (.10 * k, up(1.15), .18), (.19 * k, up(1.08), .04), (.12 * k, up(1.13), -.16), (-.03, up(1.28), -.2), (-.15 * k, up(1.41), -.08), (-.15 * k, up(1.40), .10)], 60), .012); M.add(KH.chainlinks(P, .026, .0056, '6e6a66'), h.TR + ['claviR'], eps=.04)
    # at the belt: a skull, the keys of a gaol, a pouch, a red rag
    p, nn = h.ring(coat, up(1.025), 40, lift=.022); KH.dangle(h, 'so', 'hips', p[33], .035, KH.skull(.62, tris=620, jaw=False).map(None, (0, -.070, .012)), .03, string='2c2018'); kx = [join([tube([(0, -.012, 0), (0, -.085, 0)], .0040, 5, stuff=METAL, col=hexc(c)), tube(KH.ring_of((0, -.098, 0), (0, 0, 1), .014, 9), .0036, 5, closed=True, stuff=METAL, col=hexc(c)), box((.010, -.022, 0), (.018, .012, .004), None, .001, stuff=METAL, col=hexc(c))]).map(rot((0, 0, 1), z) @ rot((0, 1, 0), z * 3)) for c, z in (('8a7440', -.35), ('6a6660', .05), ('7a5a3a', .40))]; KH.dangle(h, 'khoa', 'hips', p[29], .03, join([tube(KH.ring_of((0, -.0, 0), (1, 0, .3), .024, 12), .0036, 5, closed=True, stuff=METAL, col=hexc('6a6660'))] + kx), .02); h.pouch(p[24], nn[24], (.085, .095, .05), '4e3826'); ribbon(h, 'gie', 'hips', p[36] + nn[36] * .006, .34 * k, .060, out=nn[36] * A(1, 0, 1), col=(1.05, .95, .95), seed=5)
    # iron thorns on the right shoulder, a strap with a buckle under them
    S0 = J['arm'] * A(-1, 1, 1); d = h.d * A(-1, 1, 1); M.add(join([horn([S0 + (A(-.075, .082 - .012 * i, .055 - .055 * i) + d * .008 * i) * k, S0 + (A(-.110, .128 - .015 * i, .066 - .062 * i)) * k, S0 + (A(-.128, .190 - .025 * i, .070 - .070 * i)) * k], .0165, 7, 7, slot=3, stuff=METAL, col=(1.1,) * 3) for i in range(3)]), 'claviR', soft=0)
    # ---- the shield, in its own measure
    wd = lambda c, **q: dict(stuff=WOOD, col=hexc(c), **q); it = dict(stuff=METAL, slot=3); fz = A(0, 0, 1); q = []; Pt = lambda x, y, z=.0: X(np.array(x), np.array(y)) + A(0, 0, z)
    e = np.array([-.93, -.62, -.31, -.075, .075, .31, .62, .93])
    for i in range(7):
        if i == 3: continue
        yy = np.linspace(-.95, .95, 9); u = np.linspace(e[i] + .012, e[i + 1] - .012, 3); U, V = np.meshgrid(u, yy); Gp = X(U, V) + A(0, 0, 1) * (.0125 + g.uniform(-.0025, .0025)); q.append(sheet(Gp[::-1], .006, (0, 0, 1), (1.1, .16), stuff=WOOD, slot=1, col=hexc('9a7650') * g.uniform(.62, 1.05))); q[-1].uv = q[-1].v[:, [1, 0]] + g.uniform(0, 3)
    for y in np.linspace(-.80, .86, 8): q += [rivets([Pt(x, y, .020)], [fz], .0105, **it) for x in (-.955, .955)]
    for x, y, L, r_ in ((-.55, .72, .15, -.5), (.62, .02, .20, .7), (-.40, -.14, .17, .35), (.45, -.66, .14, -.8), (-.72, -.62, .11, .2)):      # where axes came down
        c_ = Pt(x, y, .019); R = rot(fz, r_); q.append(slab([(-L / 2, 0), (0, .009), (L / 2, 0), (0, -.009)], .003, .001, **wd('1c120a')).map(R, c_)); q += [horn([(t * L, s * .009, 0), (t * L + .006, s * .019, .010), (t * L + .010, s * .026, .020)], .0042, 4, 4, **wd('c49a64')).map(R, c_) for t, s in ((-.25, 1), (.05, -1), (.24, 1))]
    for i, (x, y, a_, b_, L) in enumerate(((-.62, .40, .35, .30, .30), (.36, .70, -.30, .45, .34), (.70, -.20, .15, -.35, .27))):      # arrows, one broken off
        o = unit(A(a_, b_, 1)); c_ = Pt(x, y, .010); q.append(tube([c_, c_ + o * L], .0052, 5, n=3, **wd('8a6a44')));
        if i < 2: q += [sheet(np.array([[c_ + o * (L - .10 + .09 * t) + v * .002, c_ + o * (L - .115 + .10 * t) + v * .026 * np.sin(PI * (.25 + .7 * (1 - t)))] for t in np.linspace(0, 1, 4)]), .0012, np.cross(o, v), hem=False, stuff=FEATHER, slot=4) for v in [rot(o, w) @ unit(np.cross(o, A(0, 1, 0))) for w in (0, 2.1, 4.2)]]
    for x, y, r_ in ((-.90, .93, -PI / 2), (.90, .93, PI)): q.append(slab([(0, 0), (.13, 0), (.10, .035), (.045, .045), (.035, .10), (0, .13)], .008, .003, **it).map(rot(fz, r_), Pt(x * 1.08, y * 1.04, .026) + A(0, 0, .006)))
    w = np.arange(6) / 6 * TAU; q += [horn([A(np.cos(a_) * .086, .05 + np.sin(a_) * .086, .080), A(np.cos(a_) * .125, .05 + np.sin(a_) * .125, .088), A(np.cos(a_) * .150, .05 + np.sin(a_) * .150, .112)], .014, 5, 6, col=(1.1,) * 3, **it) for a_ in w]
    q = join(q); q.v = q.v @ R0.T + mid; q.n = q.n @ R0.T; M.add(q, 'shield', soft=0); T = lambda p: A(*p) @ R0.T + mid; dn = A(0, -1, 0) @ R0.T; oz = fz @ R0.T
    # it hangs: a rag of the last company, bones on a cord
    ribbon(h, 'co', 'shield', T(Pt(-.52, -.42, .046)), .36, .115, out=oz, dirn=dn, col=(.95, .9, .9), seed=2); bone_ = lathe([(0, 0), (.0095, -.004), (.0105, -.014), (.0055, -.026), (.0050, -.085), (.0090, -.098), (.0085, -.108), (0, -.112)], 7, stuff=BONE, col=hexc('d0c4a4'))
    for i, (x, L) in enumerate(((.44, .05), (.58, .09), (.72, .06))): a0 = T(Pt(x, -.42, .046)); ch = sk.chain('xuong%d_' % i, 'shield', [a0, a0 + dn * L, a0 + dn * (L + .11)], .015, stiff=.3, drag=.35, grav=.8, kind='hang'); pad(sk, M); z = join([tube([(0, 0, 0), (0, -L, 0)], .003, 4, stuff=CLOTH, col=hexc('3a2a1c')), bone_.copy().map(rot((0, 0, 1), .1 - .1 * i), (0, -L + .004, 0))]); t = -z.v[:, 1] / (L + .11); z.v = z.v @ R0.T + a0; z.n = z.n @ R0.T; M.add(z, w=along(sk, z, ch, t, 'shield'))


def dress_cung(h, vs, G, cape, hood_):
    """Leaves on hood and cloak, moss, toadstools, briars down the legs, feathers and little bones that swing."""
    k, up, J, M, sk = h.k, h.up, h.J, h.M, h.sk; g = np.random.default_rng(41); bark = hexc('5a4634'); GR = A([1.0, 1.05, .8], [.75, .85, .6], [1.3, 1.15, .7], [1.55, 1.0, .5], [.9, 1.2, .7])
    n = 330; r = g.random(n) ** 1.25 * .93; c = g.random(n); P, N = KH.on_cloth(G, r, c, .006); KH.like(h, leaves(P, N * .55 + A(0, -1, 0) + g.normal(size=(n, 3)) * .30, N, .088 * g.uniform(.7, 1.3, n), seed=1, col=GR[g.integers(0, 5, n)], stuff=CLOTH, slot=4), cape, n)
    v = hood_.v[(hood_.n * (hood_.v - hood_.v.mean(0))).sum(1) > 0]; vn = hood_.n[(hood_.n * (hood_.v - hood_.v.mean(0))).sum(1) > 0]; ok = np.where((v[:, 2] < J['head'][2] + .055 * h.hk) | (v[:, 1] > J['head'][1] + .19 * h.hk))[0]; i = g.choice(ok, 120); KH.like(h, leaves(v[i] + vn[i] * .004, vn[i] * .6 + A(0, -.8, -.25) + g.normal(size=(120, 3)) * .3, vn[i], .068 * g.uniform(.7, 1.3, 120), seed=2, col=GR[g.integers(0, 5, 120)], stuff=CLOTH, slot=4), hood_, 120)
    H_ = J['head']; on = lambda p: H_ + A(*p) * h.hk      # beard of lichen, leaves that still hold on the antlers
    b = A(*[(x, .028 - abs(x) * .4, .098 - 6 * x * x) for x in np.linspace(-.055, .055, 34)]) + g.normal(size=(34, 3)) * .004; h.onhead(locks(b, g.normal(size=(34, 3)) * .2 + A(0, -1, .35), .10 * g.uniform(.5, 1.4, 34), .0062, .4, 4, 4, (0, -1, 0), .3, .22, 4, col=hexc('6a7448'), tipcol=hexc('b4be8c'), vary=.25, stuff=HAIR)); r = [(s * x, y, z) for s in (1, -1) for x, y, z in ((.12, .26, .03), (.128, .32, .0), (.13, .375, -.02), (.15, .17, .02), (.19, .21, -.01), (.21, .25, -.03), (.10, .23, .04))]; r = np.repeat(A(*r), 2, 0); m = len(r); h.onhead(leaves(r, g.normal(size=(m, 3)) + A(0, -.5, 0), g.normal(size=(m, 3)) + A(0, 1, 0), .046 * g.uniform(.7, 1.3, m), seed=5, col=GR[g.integers(0, 5, m)], stuff=CLOTH, slot=4))
    # moss and toadstools on the shoulders
    for S, s in (('L', 1), ('R', -1)):
        S0 = J['arm'] * A(s, 1, 1) + A(s * .012, .056, 0) * k; m = 60; a = g.uniform(0, TAU, m); q = np.sqrt(g.random(m)); r = S0 + np.stack([np.cos(a) * q * .052, -.018 * q ** 2, np.sin(a) * q * .062], 1) * k; o = np.stack([np.cos(a) * q, 1 - .4 * q, np.sin(a) * q], 1); M.add(locks(r, o + g.normal(size=(m, 3)) * .4, .030 * g.uniform(.6, 1.5, m), .0062, .7, 2, 4, (0, -1, 0), .4, .1, 6, col=hexc('4c5e2c'), tipcol=hexc('9ab050'), vary=.3, stuff=HAIR, norm=o), 'clavi' + S, soft=0)
        cap = lambda R_, H, c_: join([lathe([(.0, H + .55 * R_), (.45 * R_, H + .48 * R_), (.85 * R_, H + .2 * R_), (R_, H - .02), (.9 * R_, H - .012), (.25 * R_, H)], 10, stuff=SKIN, col=hexc(c_)), tube([(0, -.01, 0), (0, H, 0)], .24 * R_, 6, stuff=SKIN, col=hexc('d8caa4'))]); M.add(join([cap(R_, H, c_).map(rot((0, 0, 1), -s * t_), S0 + A(s * x, .004, z) * k) for x, z, R_, H, t_, c_ in ((.030, .045, .024, .040, .5, 'b0502c'), (.046, .020, .017, .028, .8, 'c4703a'), (.012, .056, .014, .024, .2, 'a0442a'))]), 'clavi' + S, soft=0)
        # briars down the leg
        for a_, e_, b1, r0, tn, (t0, t1) in ((J['thigh'], J['shin'], 'thigh', .082, 1.3, (.35, .97)), (J['shin'], J['foot'], 'shin', .062, 1.8, (.05, .55))):
            m_ = A(s, 1, 1); a_, e_ = a_ * m_, e_ * m_; t = np.linspace(t0, t1, 24); w = t * tn * TAU + s; R = frame(e_ - a_); c_ = a_ + (e_ - a_) * t[:, None]; o = R[:, 0] * np.cos(w)[:, None] + R[:, 1] * np.sin(w)[:, None]; P = h.legs.onto((c_ + o * r0 * k) * m_, .008) * m_; M.add(join([tube(P, .0072, 5, stuff=WOOD, col=bark * .8)] + [spike(P[i], o[i] + unit(a_ - e_) * .4, .036, .0052, bend=0, n=4, sides=4, stuff=WOOD, col=hexc('8a6a4a')) for i in range(2, 24, 4)] + [leaves(P[3::5], o[3::5] + A(0, -.6, 0), o[3::5], .05, seed=8, col=(.9, 1.1, .7), stuff=CLOTH, slot=4)]), [b1 + S], soft=0)
    # the vest is laced, a knife and small bones at the belt
    ys = np.linspace(up(1.375), up(1.10), 7); q = []
    for i in range(6): c_ = lambda s, y: vs.hit(A(s * .026, y, .4)[None], A(0, 0, -1), .004)[0]; q += [tube([c_(s, ys[i]), (c_(s, ys[i]) + c_(-s, ys[i + 1])) / 2 + A(0, 0, .004), c_(-s, ys[i + 1])], .0030, 4, stuff=LEATHER, col=hexc('b89a68')) for s in (1, -1)]; q.append(rivets([c_(s, ys[i]) for s in (1, -1)], [A(0, 0, 1)] * 2, .0065, col=BRASS))
    M.add(join(q), h.TR, eps=.03, soft=0); p, nn = h.ring(vs, up(1.02), 40, lift=.018); kn = join([slab([(-.017, .0), (.017, .0), (.013, -.15), (0, -.185), (-.011, -.15)], .016, .005, stuff=LEATHER, col=hexc('3a2818')), tube([(0, .0, 0), (0, .085, 0)], .0105, 7, stuff=BONE, col=hexc('c8b890')), box((0, .004, 0), (.05, .010, .018), None, .003, stuff=METAL, col=BRASS), orb((0, .090, 0), .014, 7, stuff=METAL, col=BRASS)]); f_ = frame(nn[4] * A(1, 0, 1)); M.add(kn.map(f_ @ rot((0, 0, 1), .25), p[4] + nn[4] * .012), 'hips', soft=0)
    KH.dangle(h, 'so', 'hips', p[36], .05, KH.birdskull(1.45), .02); KH.dangle(h, 'xg', 'hips', p[9], .05, join([lathe([(0, 0), (.008, -.004), (.005, -.02), (.004, -.055), (.008, -.066), (0, -.072)], 6, stuff=BONE, col=hexc('d4c8a8')).map(rot((0, 0, 1), z), (z * .03, 0, 0)) for z in (-.3, 0, .35)]), .02)


def feathers(L=.13, n=2, slot=4):
    q = []
    for i in range(n): t = np.linspace(0, 1, 6); w = L * .12 * np.sin(PI * (.12 + .86 * t)) ** .7; q.append(sheet(np.stack([np.stack([u * w, -t * L, .004 * np.sin(t * 3) + 0 * t], 1) for u in (-1, 0, 1)], 1), .0014, (0, 0, 1), hem=False, stuff=FEATHER, slot=slot, col=(1.1 - .25 * i,) * 3).map(rot((0, 0, 1), (i - .5) * .35) @ rot((0, 1, 0), i * 1.2)))
    return join(q + [orb((0, -.004, 0), .008, 6, stuff=BONE, col=hexc('d4c8a8'))])


def tack(Q, J, c, hd, cp):
    """What a war horse wears: bridle, breast strap with bells, breastplate, girth, saddlebag, bedroll, a hem with stitched border and tassels."""
    import types
    M, sk = Q.M, Q.sk; h = types.SimpleNamespace(sk=sk, M=M); g = np.random.default_rng(12); LE = dict(stuff=LEATHER, col=hexc('2e2018')); TR = Q.TR
    def belt(clay, P, wide, bind, lift=.006, closed=False, **kw): P = clay.onto(P, lift); return M.add(tube(P, np.tile([.0040, wide], (len(P), 1)), 6, ref=clay.slope(P), closed=closed, shape=SQ, **{**LE, **kw}), bind, eps=.03, soft=0)
    ax = unit(A(0, -.24, .245)); up_ = unit(np.cross(ax, A(-1, 0, 0)))
    def hoop(c_, a_, r, n=26): return KH.ring_of(c_, a_, r, n)
    he = ['q_head']; belt(hd, hoop((0, 1.735, 1.070), ax + A(0, -.1, 0), .07), .0115, he, .014, True); belt(hd, hoop((0, 1.925, .860), A(0, .25, 1), .10), .0115, he, .015, True)
    for s in (1, -1):
        m = A(s, 1, 1); belt(hd, curve([(.075, 1.945, .870), (.085, 1.86, .925), (.070, 1.76, 1.030), (.052, 1.665, 1.135)], 14) * m, .0100, he, .015); bt = hd.onto(A(.050, 1.650, 1.150)[None] * m, .014)[0]; M.add(join([tube(hoop(bt, (1, 0, 0), .024, 12), .0045, 5, closed=True, stuff=METAL, slot=3)] + [rivets([hd.onto(A(*p)[None] * m, .018)[0]], [A(s, 0, .2)], .012, slot=3, col=(1.2,) * 3) for p in ((.080, 1.90, .895), (.064, 1.735, 1.060))]), he, soft=0)
    # breastplate and its strap
    bp = c.like(); bp.d -= .074; P = np.stack(np.meshgrid(*bp.ax, indexing='ij'), -1); y, x, z = P[..., 1], np.abs(P[..., 0]), P[..., 2]; cut = np.maximum(np.maximum(.33 - z, y - (1.285 - .45 * np.maximum(x - .05, 0))), (.98 + .60 * x) - y); bp.bend(lambda p: -.006 * np.exp(-(p[:, 0] / .007) ** 2) + .004 * np.exp(-((np.abs(p[:, 0]) - .085) / .005) ** 2)); bp.d = np.maximum(np.maximum(bp.d, np.float32(cut * .8)), np.float32(-(c.d - .036))); q = bp.part(1500, stuff=METAL, slot=3, col=(.95,) * 3); M.add(q, TR + ['q_scapL', 'q_scapR'], eps=.05, soft=12); f = lambda p, l=.072: c.hit(A(*p)[None], A(0, 0, -1), l)[0]; b0 = f((0, 1.15, .9)); M.add(join([lathe([(0, .034), (.030, .026), (.052, .006), (.060, .0)], 14, stuff=METAL, slot=3, col=(1.15,) * 3), spike((0, .03, 0), (0, 1, 0), .13, .016, bend=0, n=5, sides=7, stuff=METAL, slot=3)]).map(clans.onto((0, .05, 1)), b0), 'q_chest', soft=0)
    P = curve([(-.30, 1.36, -.02), (-.24, 1.33, .30), (-.10, 1.30, .50), (0, 1.29, .56), (.10, 1.30, .50), (.24, 1.33, .30), (.30, 1.36, -.02)], 40); belt(c, P, .018, TR + ['q_scapL', 'q_scapR'], .064); P = c.onto(P, .072)
    for i, j in enumerate((9, 14, 25, 30)): KH.dangle(h, 'luc%d_' % i, 'q_chest', P[j], .03, KH.bell(1.05), .018)
    # girth, crupper, bag, roll
    w = np.arange(34) / 34 * TAU; belt(c, np.stack([np.sin(w) * .24, 1.22 + np.cos(w) * .28, 0 * w + .035], 1), .020, TR, .036, True)
    for s in (1, -1): belt(c, curve([(s * .13, 1.50, -.36), (s * .20, 1.45, -.58), (s * .15, 1.40, -.78)], 14), .014, TR + ['q_thigh' + 'RL'[s > 0]], .036)
    bg = Clay((-.09, -.13, -.13), (.09, .11, .13), .006); bg.block((0, -.02, 0), (.028, .075, .085), .025, 0); fl = bg.like(); fl.d -= .006; fl.d = np.maximum(fl.d, np.float32(-.005 - fl.ax[1][None, :, None])); bag = join([bg.part(420, stuff=LEATHER, col=hexc('5a3c26')), fl.part(320, stuff=LEATHER, col=hexc('3c2819')), box((.040, -.02, .035), (.010, .085, .014), None, .002, **LE), box((.040, -.02, -.035), (.010, .085, .014), None, .002, **LE)]); 
    for s in (1, -1): p = c.hit(A(s * .6, 1.34, -.52)[None], A(-s, 0, 0), .058)[0]; M.add(bag.copy().map(np.diag([s, 1, 1.]) @ rot((0, 0, 1), .16) if s > 0 else rot((0, 1, 0), PI) @ rot((0, 0, 1), .16), p), ['q_hips'], soft=0)
    t = np.linspace(0, 5 * TAU / 2, 34); rl = tube([(-.23, 1.585, -.40), (0, 1.60, -.405), (.23, 1.585, -.40)], .058, 14, n=9, stuff=CLOTH, col=hexc('6a5a44')); M.add(join([rl] + [KH.twist(KH.ring_of((x, 1.594, -.402), (1, 0, 0), .060, 14), .0065, '3a2a1c', closed=True) for x in (-.13, .13)] + [tube(np.stack([s * (.232 + 0 * t), 1.585 + np.sin(t) * .010 * t / 3, -.40 + np.cos(t) * .010 * t / 3], 1), .0045, 4, stuff=CLOTH, col=hexc('3a3024')) for s in (1, -1)]), ['q_spine', 'q_hips'], eps=.05, soft=0)
    # the hem: threads, tassels, a border sewn on
    v = cp.v; out_ = (cp.n * (v - A(0, 1.2, 0)) * A(1, .2, .5)).sum(1) > 0; a = np.arctan2(v[:, 0] / .24, (v[:, 2] + .12) / .60); hemi = []
    for q_ in np.linspace(-PI, PI, 44)[:-1]:
        s_ = np.where((np.abs((a - q_ + PI) % TAU - PI) < .075) & out_)[0]
        if len(s_): hemi.append(s_[np.argmin(v[s_, 1])])
    hv, hn = v[hemi], cp.n[hemi]; hn = unit(hn * A(1, 0, 1) + 1e-6); m = len(hv); i = np.repeat(np.arange(m), 5); r = hv[i] + g.normal(size=(len(i), 3)) * A(.012, .004, .012) + A(0, .008, 0); KH.like(h, locks(r, hn[i] * .15 + A(0, -1, 0) + g.normal(size=(len(i), 3)) * .16, .075 * g.uniform(.5, 1.4, len(i)), .0055, .5, 2, 3, (0, -1, 0), .3, .05, 5, slot=4, col=(.75,) * 3, vary=.3, stuff=CLOTH), cp, len(i))
    tz = [join([orb((0, -.004, 0), .015, 7, stuff=CLOTH, slot=6), locks(np.tile(A(0, -.010, 0), (9, 1)), np.stack([np.cos(np.arange(9) * .7) * .28, -np.ones(9), np.sin(np.arange(9) * .7) * .28], 1), .075, .0080, .6, 2, 4, (0, -1, 0), .2, .0, 1, slot=6, stuff=CLOTH)]).map(None, hv[j] + hn[j] * .012 + A(0, .012, 0)) for j in range(1, m, 3)]; tz = join(tz); from scipy.spatial import cKDTree as KD
    roots = hv[1::3]; near = KD(roots).query(tz.v)[1]; W = np.pad(cp.w, ((0, 0), (0, len(sk.names) - cp.w.shape[1])))[np.array(hemi)[1::3]][near]; M.add(tz, w=W)
    for s in (1, -1):      # a moon and its rays, sewn on each flank
        o = A(s * .6, 1.17, -.60); a_ = np.linspace(-2.2, 2.2, 22); mo = np.concatenate([np.stack([0 * a_, -np.cos(a_), np.sin(a_)], 1) * .085, np.stack([0 * a_, -np.cos(a_[::-1]) * .82 + .30, np.sin(a_[::-1]) * .80], 1) * .080]); L_ = [mo] + [np.stack([0 * t_, np.sin(b) * t_, np.cos(b) * t_], 1) for b in (.6, 1.1, PI / 2, PI - 1.1, PI - .6) for t_ in [np.linspace(.105, .145, 4)]]
        for l_ in L_: P = c.hit(o + l_, A(-s, 0, 0), .047); M.add(tube(P, np.tile([.0045, .0085], (len(P), 1)), 5, ref=c.slope(P), closed=len(l_) > 9, stuff=CLOTH, slot=6), TR + ['q_thigh' + 'RL'[s > 0]], eps=.05, soft=12)


def dress_ky(h):
    """The rider: a torn cloak, belt with sword and purse, studs on the plate, a pennant and rings on the lance."""
    k, up, J, M, sk = h.k, h.up, h.J, h.M, h.sk; coat = h.trunk.like(); coat.d -= .034; G, W, T, U = h.cape(up(1.455), up(1.00), 2.1, .16, 'e4d8d8', 6, .020, lift=.040, rows=16, cols=36, segs=3, tatter=.16, slot=4); cp = M.parts[-1]; e = np.linspace(.02, .98, 40); P, N = KH.on_cloth(G, .98 + 0 * e, e, 0); KH.like(h, KH.frayed(P, N * .3 + A(0, -1, 0), .07, 90, '6a2c34', 4, .0045), cp, 90)
    b, p, n = h.band(coat, up(1.03), .042, .007, '2a1c14', ['hips', 'spine'], lift=.006); h.buckle(p[0], n[0], .026, BRASS, 'hips'); h.pouch(p[31], n[31], (.075, .085, .045), '4a3020')
    w = np.linspace(-1.0, 1.0, 8); P = coat.hit(np.stack([np.sin(w) * .5, np.full(8, up(1.085)), np.cos(w) * .5], 1), -np.stack([np.sin(w), 0 * w, np.cos(w)], 1), .0); M.add(rivets(P, coat.slope(P), .0075, slot=3, col=(1.15,) * 3), h.TR, eps=.03, soft=0)
    a0 = p[9] + n[9] * .030; d = unit(A(.10, -.62, -.78)); R = clans.onto(d); sw = join([slab([(-.026, 0), (.026, 0), (.020, .50), (0, .62), (-.020, .50)], .020, .006, stuff=LEATHER, col=hexc('2c1c16')), slab([(-.028, -.004), (.028, -.004), (.027, .05), (-.027, .05)], .026, .006, stuff=METAL, slot=3), slab([(-.022, .50), (.022, .50), (0, .635)], .024, .006, stuff=METAL, slot=3), box((0, -.020, 0), (.17, .016, .022), None, .005, stuff=METAL, slot=3, col=(1.15,) * 3), tube([(0, -.02, 0), (0, -.15, 0)], .0125, 8, n=6, stuff=LEATHER, col=hexc('4a2c1c')), orb((0, -.168, 0), .021, 9, stuff=METAL, slot=3, col=(1.2,) * 3)]); M.add(sw.map(R, a0), 'hips', soft=0)
    # lance: rings, a painted spiral, a pennant with two tails under the head
    toZ = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]); gt = h.grip * A(-1, 1, 1); t = np.linspace(.30, 1.55, 60); a = t * 13; r = np.interp(t, [.1, 1.75], [.0242, .0150]) + .0008; q = [tube(np.stack([np.cos(a) * r, t, np.sin(a) * r], 1), np.stack([0 * t + .0022, 0 * t + .0125], 1), 5, ref=np.stack([np.cos(a), 0 * a, np.sin(a)], 1), stuff=CLOTH, slot=4)] + [tube(KH.ring_of((0, y, 0), (0, 1, 0), r_, 12), .0055, 5, closed=True, stuff=METAL, slot=3) for y, r_ in ((-.80, .021), (-.12, .025), (.28, .024), (1.58, .0165), (.75, .0215))]; h.held(join(q)); f = lambda *v: A(*v) @ toZ.T + gt
    ribbon(h, 'co', 'itemR', f(0, .70, .020), .27, .15, n=6, out=(1, 0, 0), dirn=A(0, -.25, 1) @ toZ.T, col=(1.1, 1., 1.), seed=9, stiff=.5, grav=.35)


class Reins:
    """Two reins from the bit to the left fist. Their bones are laid along a hanging line in every pose, so they never stretch or float."""
    N = 6
    def __init__(s, sk, M, bits, hand):
        s.sk, s.bits, s.hand = sk, [A(*b) for b in bits], hand; s.names = []; s.rest = []
        for j, b in enumerate(s.bits):
            e = b + A(0, -.02, -.62); P = b + (e - b) * np.linspace(0, 1, s.N)[:, None]; nm = []
            for i in range(s.N): nm.append(sk.add('cuong%d%d' % (j, i), 'q_head', P[i], P[i + 1] if i < s.N - 1 else P[i] + (P[1] - P[0]), .01))
            s.names.append(['cuong%d%d' % (j, i) for i in range(s.N)]); s.rest.append(unit(e - b)); pad(sk, M); q = tube(P, np.tile([.0030, .0095], (s.N, 1)), 5, n=26, ref=A(1, 0, 0), stuff=LEATHER, col=hexc('2e2018')); t = np.linalg.norm(q.v - b, axis=1) / np.linalg.norm(e - b) * (s.N - 1); t = np.clip(t, 0, s.N - 1); i0 = np.minimum(t.astype(int), s.N - 2); W = np.zeros((len(t), len(sk.names))); n = np.arange(len(t)); ids = np.array([sk.i(x) for x in s.names[-1]]); W[n, ids[i0]] += 1 - (t - i0); W[n, ids[i0 + 1]] += t - i0; M.add(q, w=W)
    def lay(s, p):
        R, q = p.glob('q_head'); H, o = p.glob(s.hand); c = s.sk.at('q_head')
        for j, b in enumerate(s.bits):
            a = q + R @ (b - c); e = o + A(.012 * (1 - 2 * j), 0, 0); n = np.linspace(0, 1, s.N)[:, None]; g = 1 - 2 * j; P = a + (e - a) * n + A(0, -.10, 0) * (4 * n * (1 - n)) + A(g * .115, .02, 0) * np.sin(PI * np.clip(n * 1.15, 0, 1)) ** .8; T = unit(np.gradient(P, axis=0))
            for i, nm in enumerate(s.names[j]): r0, t0 = s.rest[j], T[i]; v = np.cross(r0, t0); c_ = r0 @ t0; K = A([0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]); place(p, nm, np.eye(3) + K + K @ K / (1 + c_ + 1e-6), P[i])
        return p
