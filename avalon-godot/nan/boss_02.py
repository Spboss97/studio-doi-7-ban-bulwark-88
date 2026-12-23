"""Boss 2, the Old Ferryman: he carries his own boat on his back, its bow over his head like a hood, and hides under it like a thing in a shell.
Where a face should be lies still water that shows nobody. Ten chains hold a bell under the bow; the faces people pawned for the crossing hang from his belt.
His long oar has a blade at one end and the lantern that calls the shadows at the other."""
from bosses import *
from beasts import _orb, _strip
from human import Human
from moves import Mover, common, flinch, act
from people import hood
import people
WET = hexc('8f8067'); TAR = hexc('2b2622'); WEED = hexc('4f6238'); HAIR_ = hexc('2a2624'); TOZ = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])
KEEL = ((.50, -.40), (.86, -.455), (1.24, -.44), (1.56, -.335), (1.82, -.14), (2.00, .10), (2.10, .32), (2.24, .47))      # height and depth of the bottom of the boat, from stern to bow, in units of a man of 1.78 m
UP, DOWN = .70, 1.20      # the oar above and below his hand


class Rower(Mover):
    """One more joint in the back, and the oar may slide through the fist."""
    def trunk(s, p, x=0., y=0., z=0., hip=(0, 0, 0), hx=0., hy=0., hz=0., head=(0, 0, 0)):
        st = s.stoop; p.move('hips', *(A(*hip) * s.k)); p.turn('hips', hx, hy, hz)
        for b, w in (('spine', .30), ('spine2', .35), ('chest', .35)): p.turn(b, (x + st) * w, y * w, z * w)
        p.turn('neck', head[0] * .4 - st * .10, head[1] * .4, head[2] * .4); p.turn('head', -st * .50 + head[0] * .6 - x * .40, head[1] * .6, head[2] * .6); return p

    def oar(s, p, at, u, front=(0, 0, 1), slide=0., elbow=(-.8, -.45, -.7)):
        w = unit(A(*u)); low = at[1] + w[1] * (slide - DOWN) - .012; slide += max(-low, 0) / max(w[1], .35) * smooth(.15, .35, w[1])      # the blade stands on the ground, never in it
        s.grip(p, 'R', at, u, front, elbow=elbow); s.fist = p.glob('itemR')[1]; G, _ = p.glob('handR'); p.move('itemR', *(G.T @ (unit(A(*u)) * slide * s.k))); return p


def hull(k):
    """The boat as a grid of points: rows from stern to bow, columns from one gunwale over the keel to the other."""
    n, m = 58, 41; C = curve([(0, y, z) for y, z in KEEL], n); T = unit(np.gradient(C, axis=0)); N = np.cross(T, A(1, 0, 0)); N = N if (N[10] @ A(0, 0, -1)) > 0 else -N; s = np.linspace(0, 1, n); u = np.linspace(-1, 1, m)
    w = .335 * np.interp(s, [0, .10, .28, .50, .68, .82, .93, 1], [.46, .66, .92, 1., .88, .60, .26, .035]); d = .225 * np.interp(s, [0, .2, .5, .8, 1], [.80, .95, 1., .85, .30]); a = np.abs(u); stra = np.floor(a * 6) / 6; clink = (a * 6 - np.floor(a * 6)) * .011      # planks that lap over each other
    x = np.sin(a * PI / 2) ** .9 * np.sign(u); dep = 1 - a ** 2.6; G = C[:, None] + A(1, 0, 0) * (w[:, None] * x[None])[..., None] + N[:, None] * (d[:, None] * (dep - 1)[None] + clink[None] * np.minimum(w[:, None] * 6, 1))[..., None]; return G * k, C * k, N, w * k, d * k, s, u


def face_(seed, k, mouth=0., col='cfc3a6'):
    """A pawned face, thin as a mask, its eyes shut."""
    c = Clay((-.13, -.17, -.06), (.13, .17, .13), .0052); c.ball((0, 0, 0), (.088, .125, .070), 0); c.ball((0, -.085, .012), (.046, .040, .045), .04); c.cone((0, .035, .062), (0, -.018, .086), .013, .018, .02); c.path([(-.066, .044, .038), (-.034, .052, .062), (0, .040, .064), (.034, .052, .062), (.066, .044, .038)], [.010] * 5, .02); [c.ball((g * .034, .020, .058), (.020, .011, .012), .008) for g in (1, -1)]; [c.path(curve([(g * .016, .014, .076), (g * .034, .008, .074), (g * .052, .015, .060)], 6), [.0035] * 6, .003, '-') for g in (1, -1)]
    c.ball((0, -.058, .066), (.026, .005 + .020 * mouth, .022), .006, '-'); i = c.like(); i.d = c.d + .012; c.d = np.maximum(np.maximum(c.d, -i.d), np.float32(.004 - c.ax[2][None, None, :])); p = c.part(1100, stuff=BONE); p.col = hexc(col) * (.75 + .4 * fbm(p.v + seed, 14.)[:, None]); cr = cracks(p.v, 9., .05, seed)[:, None]; p.col *= 1 - .6 * cr; p.v = p.v * k; return p


def coins(n, k):
    return join([lathe([(0, .006), (.024, .006), (.029, .003), (.029, -.003), (.024, -.006), (0, -.006)], 10, stuff=METAL, slot=3, edge=.3).map(rot((1, 0, 0), PI / 2 + .25 * np.sin(i * 2.1)) @ rot((0, 0, 1), .3 * np.sin(i * 1.3)), (.004 * np.sin(i * 3), -.045 * i - .03, .003 * np.cos(i * 2))) for i in range(n)]).map(None, (0, 0, 0), k)


@boss
def trum_02():
    h = Human(3.30, wide=1.04, limb=.86, headk=1.16, leg=1.0, seed=23); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; wedge(sk, 'spine2', 'chest', A(0, up(1.135), 0)); h.TR = ['hips', 'spine', 'spine2', 'chest']; P = lambda x, y, z: A(x, y, z) * k; g = np.random.default_rng(7)
    # ---- the face of water, in a hood of old sail
    h.h = dict(clay=Clay((-.16, -.12, -.21), (.16, .30, .16), .02)); hood(h, 'ffffff', True, .040, 1, .020, .10, .02)
    w = np.linspace(0, 1, 15); a = np.linspace(0, TAU, 41); R_, Q = np.meshgrid(w, a, indexing='ij'); rip = .0035 * np.sin(R_ * 26) * (1 - R_ * .6); G = np.stack([np.sin(Q) * R_ * .080, .110 + np.cos(Q) * R_ * .108, .080 - .040 * R_ ** 2 + rip], -1); f = sheet(G, .004, (0, 0, 1), hem=False, stuff=STONE, col=hexc('12292c')); rr = np.r_[R_.ravel(), R_.ravel()]; f.glow = np.zeros(len(f.v)); h.onhead(f); h.onhead(_orb((0, .110, .012), .075, 12, (1, 1.3, .6), stuff=CLOTH, col=(.02, .03, .03)))
    for r0, gl in ((.30, .9), (.56, .6), (.82, .36)): h.onhead(tube(np.stack([np.sin(a[:-1]) * r0 * .080, .110 + np.cos(a[:-1]) * r0 * .108, .0835 - .040 * r0 ** 2 + 0 * a[:-1]], 1), .0022, 5, closed=True, stuff=GLOW, slot=5, glow=gl))
    for e in (1, -1): h.onhead(_orb((e * .030, .128, .078), .0125, 12, (1.25, .8, .7), stuff=GLOW, slot=5, glow=1.))      # two lights far down under it
    # ---- robe, sleeves, legs
    h.trousers(col='3b4143', low=.20, slot=0); h.boots(.34, '3a322b', straps=3, buckle=IRON, grow=.018); sh = h.shirt(.016 * k, .80, .030 * k, .90, col='ffffff', amp=1.7, slot=1, tris=14000)
    def torn(q): return .05 * k * np.interp((q % TAU) / TAU, np.linspace(0, 1, 40), np.random.default_rng(5).random(40)) + .07 * k * np.interp((q % TAU) / TAU, np.linspace(0, 1, 14), np.random.default_rng(6).random(14))
    h.skirt(up(1.02), up(.10), .11 * k, 11, .016 * k, 'ffffff', grow=.020 * k, rows=36, cols=132, slot=1, thick=.010, edgefn=torn); s_ = M.parts[-1]; lo = smooth(.62 * k, .10 * k, s_.v[:, 1]); s_.col = s_.col * (1 - .38 * lo * (.6 + .8 * fbm(s_.v, 2.4)))[:, None]
    h.skirt(up(1.03), up(.42), .10 * k, 7, .018 * k, 'ffffff', grow=.034 * k, rows=18, cols=60, slot=4, thick=.010, a0=.75, a1=TAU - .75, edgefn=lambda q: torn(q * 1.7 + 1) * 1.3)
    b, _, _ = h.band(sh, up(1.03), .062 * k, .012, '4a3a2a', ['hips', 'spine'], lift=.022 * k); hang_at = lambda an, y=1.02: A(*(h.trunk.hit(A(np.sin(an) * .7, up(y), np.cos(an) * .7)[None], -A(np.sin(an), 0, np.cos(an))[None], .058 * k, 1.2)[0]))
    h.hands(skin='7f8d86', grow=.003)
    # ---- a cape of rushes, laid in three rows
    for i, (y, r, L, n_) in enumerate(((1.335, .205, .27, 200), (1.40, .185, .24, 190), (1.455, .105, .21, 150))):
        q = np.linspace(0, TAU, 60); o = np.stack([np.sin(q), 0 * q, np.cos(q)], 1); ring = np.stack([np.sin(q) * r * 1.22, y - .03 * np.cos(q), np.cos(q) * r * .80 - .005], 1) * k; ii = g.integers(0, 59, n_); d = o[ii] * .60 + A(0, -.55, 0) + g.normal(size=(n_, 3)) * .14; ln = L * k * g.uniform(.7, 1.12, n_)
        z = locks(ring[ii] + g.normal(size=(n_, 3)) * .012, d, ln, .020, .35, 5, 4, (0, -1, 0), .55, .05, 11 + i, col=hexc('8f8050') * (.75 + .16 * i), tipcol=hexc('5a5a3a'), vary=.30, stuff=HAIR, norm=o[ii]); M.add(z, ['chest', 'claviL', 'claviR', 'armL', 'armR', 'spine2'], eps=.12, soft=0); hush(sk, z, [(['armL', 'armR'], .5)], 0)
    # ---- a beard of wet hair and weed, down to the belt
    hd = J['head']; bp = [hd + P(0, .01 - .135 * i, .085 + .018 * i) for i in range(5)]; ch = sk.chain('rau', 'head', bp, .04, kind='hair', stiff=2.4, drag=.55, grav=1.2); pad(sk, M); n_ = 130; r_ = np.stack([g.uniform(-.052, .052, n_), g.uniform(-.020, .030, n_), g.uniform(.055, .085, n_)], 1) * k + hd; ln = .50 * k * g.uniform(.45, 1.05, n_) * (1 - 5 * np.abs(r_[:, 0] / k) ** 1.2); z = locks(r_, np.tile(A(0, -1, .22), (n_, 1)) + g.normal(size=(n_, 3)) * .09, ln, .016, .5, 9, 5, (0, -1, 0), .25, .10, 5, col=hexc('56605a'), tipcol=hexc('8b9a80'), vary=.35, stuff=HAIR); M.add(z, w=along(sk, z, ch, np.clip((bp[0][1] - z.v[:, 1]) / (.54 * k), 0, 1), 'head'))
    # ---- the boat
    B = sk.add('thuyen', 'chest', P(0, 1.42, -.16), P(0, 1.9, -.05), .1); pad(sk, M); G, C, N, wd, dp, s, u = hull(k); p = sheet(G, .034, N[:, None] * np.ones((1, len(u), 1)), (3.6, 1.5), stuff=WOOD); m_ = G.shape[0] * G.shape[1]; V = p.v; low = smooth(1.15 * k, .55 * k, V[:, 1]); st = fbm(V, 2.2, 3)[:, None]
    p.col = WET * (.62 + .62 * st) * (.88 + .24 * grain(V * A(1, .25, 1), 20.)[:, None]); p.col[m_:2 * m_] *= .50; gr = smooth(.50, .66, fbm(V + 7, 3., 3) + .22 * low)[:, None] * .80; p.col = p.col * (1 - gr) + WEED * (.5 + .7 * grain(V, 26.)[:, None]) * gr; line = np.exp(-((np.tile(np.abs(u), G.shape[0]) - .5) / .06) ** 2); p.col[:m_] = p.col[:m_] * (1 - .55 * line[:, None]) + hexc('3f6f6c') * .55 * line[:, None]      # what is left of a painted band
    hole = np.linalg.norm((V - G[25, 30]) * A(1, .75, 1), axis=1) < .16 + .05 * grain(V, 9.); p = cull(p, ~hole); M.add(p, B, soft=0)
    wood = lambda pts, r, col=WET * .72, n=40, **q: M.add(tube(curve(pts, n), r, 8, stuff=WOOD, col=col, **q), B, soft=0)
    for j in (0, -1): wood(G[:, j] + N * .010, .036, WET * .85, 60)      # gunwales
    keel = C + N * .030; wood(np.r_[keel, [keel[-1] + (keel[-1] - keel[-2]) * 2.4 + A(0, .10, -.02)], [keel[-1] + A(0, .34, -.02)], [keel[-1] + A(0, .42, -.16)], [keel[-1] + A(0, .34, -.25)]], np.r_[np.linspace(.046, .058, 58), .056, .050, .040, .030], WET * .62, 90)      # the keel runs on into a stem that curls back over the bow
    wood([G[0, 0], G[0, 10], G[0, 20], G[0, 30], G[0, 40]], .040, WET * .6, 20)
    for i in (6, 14, 22, 30, 38, 46): wood(G[i] - N[i] * .030, .022, WET * .5, 24)      # ribs inside
    for i in (10, 34): wood([G[i, 1] - N[i] * .02, G[i, -2] - N[i] * .02], .034, WET * .66, 6)      # benches
    for i in range(5): j = 24 + i % 2; c0 = G[23 + i, 27 + i % 3]; M.add(box(c0 + N[25] * .035, (.44, .075, .022), rot((0, 0, 1), .5 + .15 * i) @ rot((1, 0, 0), .25), .006, stuff=WOOD, col=WET * (.5 + .1 * i)), B, soft=0) if i in (1, 3) else None      # two boards nailed over the hole
    r_ = np.array([G[g.integers(2, 50), g.integers(3, 38)] for _ in range(70)]); [M.add(lathe([(.030, -.01), (.022, .018), (.012, .026), (.009, .014), (0, .010)], 7, stuff=BONE, col=hexc('b9b6a4') * g.uniform(.6, 1.)).map(frame(N[20]) @ rot((1, 0, 0), PI / 2), q + N[20] * .012, g.uniform(.6, 1.5)), B, soft=0) for q in r_ if q[1] < 1.35 * k and np.linalg.norm(q - G[25, 30]) > .3]      # barnacles
    # weeds and human hair trail from the gunwales
    for sd, j in ((1, 0), (2, -1)):
        q = G[4:40:1, j]; ii = g.integers(0, len(q), 90); z = locks(q[ii], np.tile(A(0, -1, -.1), (90, 1)) + g.normal(size=(90, 3)) * .18, g.uniform(.12, .46, 90), .017, .35, 6, 4, (0, -1, 0), .4, .12, 20 + sd, col=WEED * .8, tipcol=hexc('66703f'), vary=.4, stuff=HAIR); M.add(z, B, soft=0)
    # ropes of hair hold the boat to him, over the shoulders and across the breast
    HANG = []; hair = lambda pts, bind, r=.030, eps=.08: [M.add(tube(curve(pts, 40) + np.stack([np.cos(np.arange(40) * 1.1 + f_) * r * .55, 0 * np.arange(40), np.sin(np.arange(40) * 1.1 + f_) * r * .55], 1), r * .62, 6, stuff=HAIR, col=HAIR_ * (1 + .5 * f_ / 3)), bind, eps=eps, soft=0) for f_ in (0, 2.1, 4.2)]
    for e in (1, -1): q = [G[33, 1 if e * G[33, 1, 0] > 0 else -2], P(e * .235, 1.47, -.13), P(e * .165, 1.495, .0), P(e * .135, 1.455, .12), P(e * .06, 1.36, .195), P(-e * .10, 1.18, .195), P(-e * .20, 1.08, .10)]; hair(q, ['chest', 'spine2', 'spine'])
    # ---- the bell under the bow, held by ten chains
    top = C[-5] + A(0, -.115 * k, .02 * k); bl = bell(1.40, 3, (.95, .95, .9)); cb = sk.chain('chuong', B, [top + A(0, .22, 0), top, top + A(0, -.34, 0)], .05, kind='hang', stiff=13., drag=.50, grav=5.); pad(sk, M); HANG.append(cb[0]); M.add(bl.map(None, top), cb[1], soft=0)
    for i, r_i in enumerate((56, 52, 48, 44, 39)):
        for j in (1, -2): z, t = links([G[r_i, j], (G[r_i, j] + top) / 2 + A(0, -.05, 0), top + A(0, .02, 0)], .034, .0072, col=(.62, .58, .50)); W = np.zeros((len(z.v), len(sk.names))); W[:, sk.i(B)] = 1 - t; W[:, sk.i(cb[1])] = t; M.add(z, w=W)
    # ---- what the travellers paid with, on his belt
    thr = lambda a, b: (cord(a, b, .009, '2a2624', 4), 0); sp = dict(stiff=8., drag=.60, grav=4.)
    for i, (an, L, mo) in enumerate(((.42, .13, .2), (-.36, .24, 1.), (1.02, .22, 0), (-1.00, .10, .5), (1.62, .12, .8), (-1.66, .24, 0.))):
        q = hang_at(an); z = face_(i, 1.42, mo, ('cfc3a6', 'b9b8a6', 'd6c9b4', 'c2ae90', 'bfc4b4', 'd8d2c0')[i]); z.v = z.v - A(0, .165, 0) * 1.42 + A(0, 0, .04); z = z.map(rot((0, 1, 0), an)); HANG.append(hung(sk, M, 'mat%d_' % i, 'hips', q, L * k * .6, z, 1, thr, sp)[0])
    for i, (an, m) in enumerate(((.06, 8), (.70, 6), (-.68, 9), (-1.34, 7))): q = hang_at(an); HANG.append(hung(sk, M, 'xu%d_' % i, 'hips', q, .06, coins(m, 1.5), 1, thr, sp)[0])
    lg = join([box((0, 0, 0), (.30, .38, .085), None, .012, stuff=LEATHER, col=hexc('4a2c22')), box((.012, 0, 0), (.285, .355, .066), None, .004, stuff=CLOTH, col=hexc('cbbd98'))] + [tube([[-.15, y, .048], [.15, y, .048]], .010, 6, n=3, stuff=METAL, slot=3) for y in (.10, -.10)]); an = -2.15; q = hang_at(an); HANG.append(hung(sk, M, 'so', 'hips', q, .10, lg.map(rot((0, 1, 0), an), A(0, -.20, 0) + A(np.sin(an), 0, np.cos(an)) * .05), 1, thr, sp)[0])
    # a cradle hangs from the side of the boat, empty
    cr = [sheet(np.stack([np.stack([x_ + 0 * w_, -.17 * np.cos(w_ * 1.35), .17 * np.sin(w_ * 1.35)], 1) for x_ in np.linspace(-.24, .24, 5) for w_ in [np.linspace(-1, 1, 11)]]), .018, None, (.5, .5), stuff=WOOD, col=hexc('8a6440'))] + [slab([(-.17, -.02), (-.15, -.17), (0, -.21), (.15, -.17), (.17, -.02), (.10, .10 if e < 0 else .02), (-.10, .10 if e < 0 else .02)], .024, .005, stuff=WOOD, col=hexc('7a5636')).map(rot((0, 1, 0), PI / 2), (e * .24, 0, 0)) for e in (1, -1)] + [tube([[e * .17, -.20, -.20], [e * .17, -.245, 0], [e * .17, -.20, .20]], .016, 6, n=9, stuff=WOOD, col=hexc('5a3e28')) for e in (1, -1)] + [lathe([(0, .0), (.10, -.02), (.13, -.08), (.11, -.12), (0, -.13)], 12, stuff=CLOTH, slot=6, col=(.8, .8, .8))]
    HANG.append(hung(sk, M, 'noi', B, G[16, 0] + A(.02, -.02, -.03), .26, join(cr).map(rot((0, 1, 0), PI / 2), (.10, -.20, 0)), 1, lambda a, b: links([a, b], .034, .0072, col=(.6, .56, .5)), sp)[0])
    # ---- the oar: a blade below, the lantern that calls the shadows above
    n_ = 40; y = np.linspace(-(DOWN - .50), UP - .03, n_) * k; oar = [tube(np.stack([.014 * np.sin(y * 1.7), y, .010 * np.sin(y * 2.3 + 1)], 1), .036 * (1 + .10 * np.sin(y * 5)), 10, stuff=WOOD, col=hexc('7a6a55'))]; bl_ = [(-.022, .06), (-.060, -.06), (-.088, -.20), (-.092, -.40), (-.070, -.50), (-.030, -.47), (.012, -.505), (.050, -.49), (.088, -.41), (.090, -.20), (.060, -.06), (.022, .06)]
    z = slab(np.array(bl_) * k, .052, .018, (0, -(DOWN - .505) * k, 0), stuff=WOOD, col=hexc('8f8068')); z.col = z.col * (.60 + .7 * fbm(z.v, 4.)[:, None]); lw = smooth(-(DOWN - .22) * k, -DOWN * k, z.v[:, 1])[:, None]; z.col = z.col * (1 - .7 * lw) + hexc('2f4a44') * .7 * lw; oar.append(z)
    for yy in (-.62, -.68, -.36, -.05, .05, .45): oar.append(tube(np.stack([np.cos(np.linspace(0, 5 * TAU, 50)) * .043, yy * k + np.linspace(-.045, .045, 50), np.sin(np.linspace(0, 5 * TAU, 50)) * .043], 1), .011, 5, stuff=HAIR, col=HAIR_ * 1.3))
    for i, yy in enumerate((-.86, -.95, -1.05)): oar.append(box((.02 * (-1) ** i, yy * k, .032), (.13, .085, .006), rot((0, 0, 1), .2 * (-1) ** i), .002, stuff=CLOTH, col=hexc('c9b98c')).tint(lambda v, c: c * (.8 + .3 * grain(v, 20.)[:, None])))      # ferry tickets, nailed on
    hk = np.linspace(0, 3.9, 14); rh = .070 * k; hook = np.stack([0 * hk, UP * k - .04 * k + np.sin(hk) * rh + .05 * k, rh - np.cos(hk) * rh], 1); oar.append(tube(np.r_[[[0, (UP - .06) * k, 0]], hook], .019, 8, n=40, stuff=METAL, slot=3, col=(.55, .52, .46))); oar.append(lathe([(0, -.06), (.048, -.06), (.052, .02), (.044, .06), (0, .07)], 12, stuff=METAL, slot=3, col=(.6, .56, .5), edge=.3).map(None, (0, (UP - .05) * k, 0)))
    pad(sk, M); h.held(join(oar), 'R'); gR = h.grip * A(-1, 1, 1); q0 = gR + TOZ @ (hook[-4] + A(0, -.03, 0))
    lp = lamp(1.75, glow=1.0, slot=5, iron=(.60, .56, .48)); HANG.append(hung(sk, M, 'den', 'itemR', q0, .14 * k, lp, 2, lambda a, b: links([a, b], .034, .0080, col=(.6, .56, .5)), dict(stiff=14., drag=.50, grav=5.))[0])
    sk.shield('spine2', P(0, 1.30, -.02), P(0, 1.10, .0), .16 * k)
    return motion(h, k, sk, M, HANG)


def pose_(x=.0, y=.0, z=.0, hip=(0, -.03, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.03, .05, 0, 0), R=(.03, -.06, 0, 0), at=(-.40, 1.16, .20), u=(-.05, 1, .05), fr=(0, 0, 1), sl=.05, free=1., lh=(.25, 1.04, .36), al=(-.25, .05, 1), pal=(0, 1, 0), on=-.36, curl=.35, boat=0.):
    """One pose, lengths in units of the body. at, u: right fist and the way the oar points (to the lantern); on: where the left fist holds it; free 1: the left hand is open at lh."""
    return np.array([x, y, z, *hip, *hr, *head, *L, *R, *at, *u, *fr, sl, free, *lh, *al, *pal, on, curl, boat], float)


def motion(h, k, sk, M, HANG):
    m = Rower(h, .34); C = Clips(sk)

    def arms(p, v, give=0.):       # give: the helping left fist lies aslant on the oar while it is wound far back
        at, u, fr = v[20:23], unit(v[23:26]), v[26:29]; m.oar(p, at, u, fr, v[29], (-.85, -.35, -.55)); b = v[30]; q = m.fist; hold = (q / k + u * (v[40] + 0.)); goal = hold * (1 - b) + v[31:34] * b
        if b < .5: m.grip(p, 'L', goal + A(-.01, -.01, -.02) * give, u + A(-.20, -.07, .09) * give, elbow=A(.85, -.35, -.40) + A(-.08, .31, -.07) * give, own=False, flip=True)
        else: m.hand(p, 'L', goal, (.85, -.45, -.5), along=v[34:37], palm=v[37:40], curl=v[41])
        c = smooth(.15, .85, b); m.curl(p, 'L', 1.25 * (1 - c) + v[41] * c)
        p.turn('thuyen', v[42], 0, 0); return p

    def body(v):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', v[12], v[13], v[14], v[15], .22); m.leg(p, 'R', v[16], v[17], v[18], v[19], .30); return p

    def show(v, give=0.): p = body(v); arms(p, v, give); m.skirts(p); return upright(p, HANG)

    def play_(name, secs, keys, marks=None):
        T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; C.bake(name, lambda t: show(kf(t, T, K), pulse(t, 0, .1, .38, .42) * (name == 'attack1')), secs, False, marks=marks)
    N = pose_()
    def idle(t): b = wave(t); s_ = wave(t, 1, .2); return show(pose_(x=.02 * b, y=.05 * s_, z=.014 * s_, hip=(.012 * s_, -.03 - .004 * b, 0), head=(-.03 * b, .16 * s_, .05 * wave(t, 1, .45)), at=(-.40, 1.16 + .008 * b, .20), u=(-.05 + .012 * s_, 1, .05), sl=.05 - .008 * b, lh=(.25, 1.04 + .014 * b, .36), curl=.30 + .16 * max(wave(t, 2, .1), 0), boat=.012 * wave(t, 1, -.08)))
    C.bake('idle', idle, 4.2)
    def goer(t, mode):
        a = -np.cos(TAU * t)
        if mode == 'walk': return pose_(at=(-.40, 1.17 + .018 * wave(t, 2), .28 + .06 * a), u=(-.05, 1, .16 - .10 * a), sl=.09, lh=(.24, 1.02 + .012 * wave(t, 2), .32 - .05 * a), boat=.02 * wave(t, 2, .1))
        return pose_(at=(-.24, 1.03 + .03 * wave(t, 2), .37), u=(-.55, .62, -.42), fr=(.5, 0, .8), sl=.0, free=0., on=-.30, boat=.05 * wave(t, 2, .1))
    def go(mode, **o): return lambda t: upright(m.go(t, arms=lambda p, t, r: arms(p, goer(t, mode)), **o), HANG)
    wv, wn, wd = 1.5, 36, 23; C.bake('walk', go('walk', stride=wv * wd / 30 / k, duty=wd / wn, lift=.075, lean=.05, bob=.016, sway=.030, heel=.42), wn / 30)
    rv, rn, rd = 4.4, 30, 11; C.bake('run', go('run', stride=rv * rd / 30 / k, duty=rd / rn, lift=.20, lean=.22, bob=.034, sway=.014, twist=.12, run=1., heel=.80), rn / 30); sk.meta['speed'] = dict(walk=wv, run=rv)
    # ---- spell 1, Trieu Nguoc: three strokes against the stream, each from the other side, the last over the head and down
    blade = lambda a, dn: tuple(-A(np.sin(a), -dn, np.cos(a)))      # the oar points away from the blade; a counts to his left
    play_('attack1', 2.6, [(0, N),
        (.35, pose_(.06, -.35, -.05, (-.04, -.08, -.03), (0, -.20, 0), (0, .20, 0), (.05, .16, 0, 0), (.10, -.14, 0, .1), at=(-.36, 1.08, .20), u=blade(-1.7, .35), sl=-.30, free=0., on=-.22, fr=(0, 1, .2))),
        (.80, pose_(.10, -.95, -.10, (-.10, -.12, -.06), (0, -.40, 0), (0, .85, .05), (.05, .24, 0, .15), (.14, -.20, 0, 0), at=(-.32, 1.08, .14), u=blade(-2.35, .10), sl=-.42, free=0., on=-.24, fr=(0, 1, .2), boat=-.05)),      # wound up to the right, the blade far behind
        (.94, pose_(.18, -.45, -.05, (-.04, -.14, .02), (0, -.15, 0), (0, .45, 0), (.05, .28, 0, 0), (.14, -.20, 0, .2), at=(-.32, 1.00, .30), u=blade(-1.2, .40), sl=-.45, free=0., on=-.26, fr=(0, 1, .2), boat=.02)),
        (1.05, pose_(.24, .30, .05, (.04, -.15, .06), (0, .15, 0), (0, -.15, 0), (.05, .28, 0, 0), (.14, -.20, 0, .4), at=(-.10, .98, .46), u=blade(.05, .52), sl=-.46, free=0., on=-.26, fr=(0, 1, .2), boat=.06)),
        (1.18, pose_(.16, .85, .10, (.08, -.12, .03), (0, .32, 0), (0, -.60, 0), (.05, .28, 0, 0), (.14, -.20, 0, .5), at=(.16, 1.06, .38), u=blade(1.35, .25), sl=-.45, free=0., on=-.26, fr=(0, 1, .2), boat=.02)),
        (1.36, pose_(.24, -.10, -.04, (-.02, -.16, .06), (0, -.05, 0), (0, .10, 0), (.05, .28, 0, .1), (.14, -.20, 0, .3), at=(-.14, .97, .45), u=blade(-.15, .54), sl=-.46, free=0., on=-.26, fr=(0, 1, .2), boat=.06)),      # and back
        (1.46, pose_(.05, -.60, -.10, (-.08, -.10, .0), (0, -.25, 0), (0, .55, 0), (.05, .28, 0, .1), (.14, -.20, 0, .1), at=(-.30, 1.20, .32), u=blade(-.9, -.35), sl=-.44, free=0., on=-.25, fr=(0, 1, .2), boat=-.02)),
        (1.56, pose_(-.24, -.15, -.02, (-.02, -.05, .0), (0, -.05, 0), (-.20, .10, 0), (.05, .28, 0, .2), (.14, -.20, 0, .2), at=(-.22, 1.44, .38), u=blade(-.22, -.42), sl=-.42, free=0., on=-.24, fr=(0, .4, 1), boat=-.08)),      # high over the bow
        (1.67, pose_(.42, .10, 0, (0, -.20, .10), (.10, .05, 0), (-.15, -.05, 0), (.05, .28, 0, 0), (.14, -.20, 0, .5), at=(-.10, .86, .52), u=blade(.05, .50), sl=-.42, free=0., on=-.26, fr=(0, 1, .3), boat=.12)),
        (1.80, pose_(.46, .10, 0, (0, -.22, .10), (.10, .05, 0), (-.15, -.05, 0), (.05, .28, 0, 0), (.14, -.20, 0, .5), at=(-.10, .82, .50), u=blade(.05, .47), sl=-.42, free=0., on=-.26, fr=(0, 1, .3), boat=.04)),
        (2.15, pose_(.16, -.05, 0, (0, -.09, .03), (0, 0, 0), (0, 0, 0), (.04, .16, 0, 0), (.08, -.14, 0, .1), at=(-.32, 1.02, .34), u=(-.15, 1, -.45), sl=-.12, free=.45, on=-.22, lh=(.16, .98, .40), fr=(0, .3, 1))),
        (2.6, N)], dict(strike=1.05, strike2=1.36, strike3=1.67))
    # ---- spell 2, Do Cho Vong: he lifts the lantern over everything and calls; one side answers, then the other
    call = lambda **q: pose_(**{**dict(x=-.30, hip=(0, .0, -.02), head=(-.35, 0, 0), L=(.05, .12, 0, 0), R=(.07, -.12, 0, 0), at=(-.24, 1.70, .24), u=(.02, 1, .02), sl=.10, lh=(.50, 1.30, .22), al=(.9, .35, .3), pal=(0, .2, 1), curl=.05, boat=-.06), **q})
    play_('attack2', 2.3, [(0, N),
        (.35, pose_(.26, .10, .04, (0, -.12, .02), (.05, .05, 0), (.10, -.10, 0), (.04, .10, 0, 0), (.06, -.10, 0, 0), at=(-.36, .96, .30), u=(-.02, 1, .18), sl=.16, lh=(.12, .90, .42), al=(-.3, -.2, 1), pal=(-.6, .6, 0), curl=.5, boat=.05)),      # bows over the light and gathers it
        (.78, call()), (.93, call(x=-.34, y=.06, at=(-.24, 1.75, .22), lh=(.52, 1.36, .18))),
        (1.05, call(x=-.06, y=.38, head=(-.20, .25, 0), hip=(.03, -.07, .02), at=(-.20, 1.64, .34), u=(.04, 1, .20), lh=(.30, 1.20, .60), al=(-.4, .0, 1), pal=(-.6, -.5, .1), boat=.05)),      # brings the arm in: come
        (1.18, call(x=-.14, y=.10, head=(-.25, 0, 0), hip=(0, -.05, 0), at=(-.24, 1.72, .28), u=(.0, 1, .10), lh=(.22, 1.18, .56), al=(-.6, .1, .8), pal=(-.4, -.6, .3))),
        (1.35, call(x=.04, y=-.40, head=(-.15, -.25, 0), hip=(-.03, -.09, .03), at=(-.30, 1.58, .40), u=(-.10, 1, .26), lh=(.52, 1.22, .34), al=(.8, .1, .6), pal=(0, -.4, 1), boat=.07)),      # and flings it out again
        (1.50, call(x=.06, y=-.34, head=(-.15, -.20, 0), hip=(-.03, -.10, .03), at=(-.30, 1.54, .40), u=(-.08, 1, .22), lh=(.54, 1.18, .30), al=(.85, 0, .5), pal=(0, -.4, 1), boat=.03)),
        (1.90, pose_(.08, -.05, 0, (0, -.06, 0), at=(-.38, 1.26, .26), u=(-.04, 1, .08), sl=.06, lh=(.34, 1.05, .36), al=(.2, 0, 1), pal=(0, .8, .3), L=(.04, .08, 0, 0), R=(.05, -.09, 0, 0))), (2.3, N)], dict(strike=1.05, strike2=1.35))
    play_('howl', 2.6, [(0, N), (.45, pose_(.30, 0, 0, (0, -.14, 0), head=(.25, 0, 0), at=(-.38, 1.02, .24), u=(-.05, 1, .10), sl=.17, lh=(.20, .92, .34), curl=.6, boat=.05)), (.95, pose_(-.34, .10, 0, (0, .0, .02), head=(-.40, .20, .1), L=(.06, .10, 0, 0), R=(.08, -.12, 0, 0), at=(-.48, 1.30, .20), u=(-.20, 1, .0), sl=.05, lh=(.50, 1.16, .20), al=(.8, .3, .5), pal=(0, .6, .8), curl=.05, boat=-.07)),
        (1.30, pose_(-.36, -.12, 0, (0, .0, .02), head=(-.42, -.22, -.1), L=(.06, .10, 0, 0), R=(.08, -.12, 0, 0), at=(-.48, 1.31, .20), u=(-.21, 1, .0), sl=.05, lh=(.51, 1.18, .20), al=(.8, .35, .5), pal=(0, .6, .8), curl=.05, boat=-.04)), (1.75, pose_(-.30, .10, 0, (0, .0, .02), head=(-.38, .18, .08), L=(.06, .10, 0, 0), R=(.08, -.12, 0, 0), at=(-.47, 1.29, .20), u=(-.20, 1, .0), sl=.05, lh=(.50, 1.15, .20), al=(.8, .3, .5), pal=(0, .6, .8), curl=.10, boat=-.07)), (2.6, N)])
    play_('hit', .6, [(0, N), (.14, pose_(-.22, .28, .08, (0, -.04, -.06), (-.05, .1, 0), (.25, -.25, .1), (.03, .06, 0, 0), (.05, -.16, 0, .2), at=(-.44, 1.14, .14), u=(-.14, 1, -.08), sl=.05, lh=(.34, 1.10, .26), curl=.7, boat=-.08)), (.6, N)])

    # ---- he sinks on his knees and folds forward, and the boat closes over him like a shell; the oar stays up beside him and its light with it
    p0 = body(N); LEG = {b: p0.glob(b)[0] for S in 'LR' for b in ('thigh' + S, 'shin' + S, 'foot' + S)}; off = lambda G_, q: [G_[i, j] - sk.at('thuyen') for i, j in q]; BOW = off(hull(k)[0], [(-1, 20), (-1, 0), (-6, 0), (-6, -1), (-6, 20), (-14, 0), (-14, -1), (-22, 0), (-22, -1)])
    slerp = lambda R0, R1, q: R0 @ Rotation.from_rotvec(Rotation.from_matrix(R0.T @ R1).as_rotvec() * q).as_matrix()

    def fold(a, b, f):
        p = m.pose(); hy = h.J['hips'][1] / k; p.move('hips', 0, -(hy - .30) * a * k - .03 * k * (1 - a), -.16 * a * k); p.turn('hips', .12 * a + .30 * b, 0, .03 * b); [p.turn(q, (m.stoop * (1 - b) + f * b) / 3) for q in ('spine', 'spine2', 'chest')]; p.turn('neck', .10 * b); p.turn('head', -.17 * (1 - b) + .15 * b, .2 * b)
        for S, e in (('L', 1), ('R', -1)):
            q = smooth(0, 1, a); p.face('thigh' + S, slerp(LEG['thigh' + S], eul(0, e * .22, 0) @ eul(-1.0), q)); p.face('shin' + S, slerp(LEG['shin' + S], eul(0, e * .10, 0) @ eul(1.50), q)); p.face('foot' + S, slerp(LEG['foot' + S], eul(0, e * .10, 0) @ eul(2.75), q))
        low = min(p.glob(b_ + S)[1][1] - r_ * k for S in 'LR' for b_, r_ in (('shin', .062), ('foot', .070), ('toe', .030))); low = min(low, *[(lambda q: (q[1] + q[0] @ (P0 * k))[1])(p.glob('toe' + S)) for S in 'LR' for P0 in (A(0, -.024, .075), A(0, -.024, 0), A(0, .02, .085))]); p.move('hips', 0, max(-low, 0), 0); G_, o = p.glob('thuyen'); return p, min((o + G_ @ q)[1] for q in BOW) - .03
    lo_, hi_ = .3, 1.6
    for _ in range(20): f_ = (lo_ + hi_) / 2; lo_, hi_ = (f_, hi_) if fold(1., 1., f_)[1] > 0 else (lo_, f_)

    def die(t):
        a = smooth(0, .42, t); b = smooth(.36, .78, t) ** 1.4; p, _ = fold(a, b, lo_ - .05 * np.sin(PI * np.clip((t - .80) / .16, 0, 1))); v = N.copy(); v[20:23] = A(*N[20:23]) * (1 - a) + A(-.44, .78, .20) * a; v[20:23] = v[20:23] * (1 - b) + A(-.46, .52, .22) * b; v[23:26] = unit(A(-.05, 1, .05) * (1 - b) + A(-.16, 1, .16) * b); v[31:34] = A(*N[31:34]) * (1 - a) + A(.30, .60, .42) * a; v[31:34] = v[31:34] * (1 - b) + A(.26, .07, .74) * b; v[34:37] = A(-.25, .05, 1) * (1 - b) + A(.1, -.05, 1) * b; v[37:40] = unit(A(0, 1, 0) * (1 - b) + A(-.9, -.6, 0) * np.sin(PI * b) + A(0, -1, .05) * b); arms(p, v); m.skirts(p); return upright(p, HANG)
    C.bake('die', die, 2.2, False)
    lights = [dict(bone='den2', off=[0, -.40, 0], col='7fe8d8', range=4.2, power=1.1)]
    return finish('trum_02', sk, M, C, ('353f3c', '4c5a3a', 'a98a4e', '6e6a50', '58d8c4', 'd5cdb5'), sk.meta['speed'], 4.0, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, feet=['footL', 'footR', 'toeL', 'toeR']))
