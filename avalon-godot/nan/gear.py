"""What Cai can put on and what lies about to be picked up. python3 gear.py [names]
Clothes are sculpted on Cai's own bones (tb-*.bin, worn like a second skin); shields, charms and finds stand alone (tb-*, vp-*.bin)."""
import os, sys
from people import *
from arms import plate, round_, blade, crack, rune, antler, plume, quill, vine, flames, tassel, gem_, ball, light_, wrap, ring_, thing, SILVER, STEEL, IRON, DARK, BRASS, COPPER, BONEC, RED, EBON, OAK, ASH, pole
from clans import leaf, star, crescent, zig, spike, onto
MAIL, SCALE = 14, 15
WORN, LOOSE = {}, {}
BIT = {k: 1 << (v - 1) for k, v in GROUPS.items()}


def worn(slot, *hide, light='cfe4ff', **meta):
    def put(f): WORN[f.__name__] = (f, dict(slot=slot, hide=sum(BIT[q] for q in hide), pal={'5': light}, **meta)); return f
    return put


def loose(light='cfe4ff', **meta):
    def put(f): LOOSE[f.__name__] = (f, dict(pal={'5': light}, **meta)); return f
    return put


# ---------------------------------------------------------------- helmets. Head space: brow y .165, crown .235, face to +z
C0, R0 = A(0, .120, -.010), A(.088, .124, .112)


def dome(keep, lift=.004, thick=.005, more=None, res=.0033, tris=4200, r=(1, 1, 1), **kw):
    """A shell round the skull. keep(x, y, z) < 0 where there is something of it."""
    c = Clay((-.17, -.14, -.20), (.17, .33, .20), res); c.ball(C0, (R0 + lift + thick) * A(*r), 0); X, Y, Z = np.meshgrid(*c.ax, indexing='ij')
    if more: more(c, X, Y, Z)
    n = c.like(); n.d[:] = .3; n.ball(C0, (R0 + lift) * A(*r), 0); c.d = np.maximum(c.d, -n.d)
    c.d = np.maximum(c.d, np.float32(keep(np.abs(X), Y, Z) * .9)); p = c.part(tris, **kw); return p, c


def rimline(f, n=64, lift=.012, a0=0., a1=TAU, r=(1, 1, 1)):
    """A line on the shell: f(angle) gives its height; angle 0 is in front."""
    a = np.linspace(a0, a1, n, endpoint=abs(a1 - a0) < TAU - .01); y = np.array([f(q) for q in a]); s = np.sqrt(np.clip(1 - ((y - C0[1]) / ((R0[1] + lift) * r[1])) ** 2, .02, 1)); o = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); return C0 * [1, 0, 1] + np.stack([np.sin(a) * (R0[0] + lift) * r[0] * s, y, np.cos(a) * (R0[2] + lift) * r[2] * s], 1), o, a


def hoop(h, f, wide=.010, thick=.004, lift=.011, col=GOLD, stuff=METAL, r=(1, 1, 1), edge=.5, **kw): P, o, a = rimline(f, 64, lift, r=r); h.onhead(tube(P, np.tile([thick, wide], (len(P), 1)), 8, ref=o, closed=True, shape=SQ, stuff=stuff, col=col, edge=edge, **kw)); return P, o


BROW = lambda a: .150 + .030 * np.cos(a)      # the rim follows the line where the shader cuts his hair
above = lambda x, y, z: .150 + .27 * z - y


@worn('mu', 'hair')
def mu_da(h):
    """A traveller's cap of hide with ear flaps and fur."""
    p, c = dome(lambda x, y, z: np.minimum(above(x, y, z), np.maximum(np.maximum(.030 - y, x * 0 + np.abs(z + .012) - .036), .05 - x)), .010, .006, stuff=LEATHER, col=hexc('6a4a30')); h.onhead(p); q = np.linspace(-1.35, 1.35, 30)
    for s in (0, .72, -.72): P = np.stack([np.full(30, s) * .060 * np.cos(q), C0[1] + .143 * np.cos(q) * np.cos(s * .5), C0[2] + .131 * np.sin(q)], 1); h.onhead(tube(c.onto(P, .001), .0024, 6, stuff=LEATHER, col=hexc('3a2618')))
    P, o, a = rimline(BROW, 60, .016); g = np.random.default_rng(1); i = g.integers(0, 60, 420); h.onhead(locks(P[i] + g.normal(size=(420, 3)) * .005, o[i] + A(0, .25, 0) + g.normal(size=(420, 3)) * .35, .030 * g.uniform(.7, 1.3, 420), .0052, .5, 4, 5, (0, -1, 0), .5, .05, 3, col=hexc('8a765c'), tipcol=hexc('cdbb9a'), vary=.2, norm=o[i], stuff=HAIR))
    for s in (1, -1): h.onhead(tube([[s * .100, .040, -.010], [s * .092, .0, .02], [s * .070, -.04, .05]], [.0035, .003, .002], 6, n=10, stuff=LEATHER, col=hexc('3a2618')))


@worn('mu', 'hair')
def mu_sat(h):
    """A soldier's iron cap with a bar for the nose."""
    p, c = dome(lambda x, y, z: np.minimum(above(x, y, z), np.maximum(np.maximum(.012 + .5 * (.06 - z) * 0 - y, np.abs(z - .018) - .036), .055 - x)), .012, .0055, r=(1, 1.03, 1), stuff=METAL, col=STEEL * .92); h.onhead(p); hoop(h, BROW, .011, .0045, .018, IRON, r=(1, 1.03, 1)); q = np.linspace(-1.32, 1.30, 30); P = np.stack([0 * q, C0[1] + .150 * np.cos(q), C0[2] + .136 * np.sin(q)], 1); h.onhead(tube(c.onto(P, .002), np.tile([.0035, .010], (30, 1)), 7, ref=P - C0, shape=SQ, stuff=METAL, col=IRON, edge=.4))
    h.onhead(plate(round_([(-.011, .19), (-.010, .10), (-.018, .062), (-.018, .062), (0, .050), (.018, .062), (.018, .062), (.010, .10), (.011, .19)], 40), .010, .8, .0024, stuff=METAL, col=IRON, tris=600).map(rot((1, 0, 0), -.06), (0, -.006, .132)))
    P, o, a = rimline(BROW, 18, .024, r=(1, 1.03, 1)); [h.onhead(ball(e, .0048, 8, stuff=METAL, col=STEEL)) for e in P]; h.onhead(spike((0, .275, -.012), (0, 1, 0), .05, .010, (0, 0, -1), .1, 7, 8, stuff=METAL, col=IRON))


@worn('mu', 'hair', 'locks')
def mu_tru(h):
    """A knight's closed helm with a golden cross."""
    c = Clay((-.16, -.13, -.18), (.16, .33, .20), .0034); rows = [(-.085, .098, .116, .004), (.02, .104, .122, .006), (.13, .108, .126, .004), (.185, .104, .122, -.002), (.245, .080, .094, -.006), (.262, .02, .03, -.006)]; X, Y, Z = np.meshgrid(*c.ax, indexing='ij')
    f = lambda g: [np.interp(Y, [q[0] for q in rows], [q[i] for q in rows]) + (g if i < 3 else 0) for i in (1, 2, 3)]
    def body(g): rx, rz, z0 = f(g); q = np.sqrt((X / rx) ** 2 + ((Z - z0) / rz) ** 2); return (q - 1) * np.minimum(rx, rz) * .8
    d = np.maximum(body(0.), np.maximum(-.085 - .25 * np.maximum(Z, 0) - Y, Y - .258)); d -= .004 * np.exp(-(X / .010) ** 2) * (Z > 0); d = np.maximum(d, -np.maximum(body(-.0065), Y - .250)); x = np.abs(X); d = np.maximum(d, -np.maximum(np.maximum(np.maximum(.012 - x, x - .070), np.abs(Y - .108) - .0062), -Z))
    for i in range(3):
        for j in range(4): d = np.maximum(d, -np.maximum(np.hypot(x - .025 - .014 * i, Y - .062 + .018 * j) - .0036, -Z))
    c.d = np.float32(d); h.onhead(c.part(5200, stuff=METAL, col=STEEL)); Z_ = lambda x, y: float(np.interp(y, [q[0] for q in rows], [q[3] for q in rows]) + np.interp(y, [q[0] for q in rows], [q[2] for q in rows]) * np.sqrt(max(1 - (x / np.interp(y, [q[0] for q in rows], [q[1] for q in rows])) ** 2, 0)))
    y = np.linspace(-.08, .20, 20); h.onhead(tube(np.stack([0 * y, y, [Z_(0, q) + .006 for q in y]], 1), np.tile([.004, .009], (20, 1)), 7, ref=A(0, 0, 1), shape=SQ, stuff=METAL, col=GOLD, edge=.5)); x = np.linspace(-.078, .078, 24)
    for yy in (.122, .094): h.onhead(tube(np.stack([x, np.full(24, yy), [Z_(q, yy) + .003 for q in x]], 1), np.tile([.0035, .0055], (24, 1)), 7, ref=A(0, 0, 1), shape=SQ, stuff=METAL, col=GOLD, edge=.5))
    for yy, w in ((-.078, .008), (.185, .006)): a = np.arange(50) / 50 * TAU; rx, rz, z0 = (np.interp(yy, [q[0] for q in rows], [q[i] for q in rows]) for i in (1, 2, 3)); h.onhead(tube(np.stack([np.sin(a) * (rx + .003), yy - .25 * np.maximum(np.cos(a) * rz + z0, 0) * (yy < 0), np.cos(a) * (rz + .003) + z0], 1), np.tile([.004, w], (50, 1)), 7, ref=np.stack([np.sin(a), 0 * a, np.cos(a)], 1), closed=True, shape=SQ, stuff=METAL, col=GOLD, edge=.5))
    h.onhead(lathe([(0, .285), (.006, .283), (.010, .272), (.012, .262), (.020, .256)], 12, stuff=METAL, col=GOLD)); g = np.random.default_rng(3); n = 90; r = A(0, .272, -.01) + g.normal(size=(n, 3)) * .006; h.onhead(locks(r, A(0, .9, -.9) + g.normal(size=(n, 3)) * .22, .21 * g.uniform(.7, 1.1, n), .0068, .5, 8, 5, (0, -1, -.15), .75, .06, 4, col=hexc('8f1f1b'), tipcol=hexc('c0392b'), vary=.2, stuff=HAIR))


@worn('mu', 'hair', light='8af06a')
def mu_gac(h):
    """The hood of the white stag: hide, antlers and a leaf of light on the brow."""
    p, c = dome(lambda x, y, z: np.minimum(above(x, y, z), np.maximum(np.maximum(-.05 - y, z - .020), .02 - x * .0 - .5)), .014, .006, more=lambda c, X, Y, Z: c.cone((0, .06, -.05), (0, -.07, -.06), .100, .110, .03), res=.0036, stuff=LEATHER, col=hexc('5e6a3e')); h.onhead(p)
    for s in (1, -1): h.onhead(antler((s * .062, .205, -.005), (s * 1., .55, -.30), .34, .0155, s, 12 + s, 6, col=BONEC, tipcol=hexc('b8e0a8'), curl_=.62, out=(-s * .15, .55, .85))); h.onhead(lathe([(.024, -.006), (.022, .010), (.014, .018), (0, .02)], 12, stuff=LEATHER, col=hexc('3f4a2a')).map(onto((s * .8, .75, -.1)), (s * .064, .204, -.006))); [h.onhead(leaf(.075, .026, hexc('5f8f3a') * (.8 + .12 * i)).map(frame((s, .5, .5 - .5 * i)) @ rot((0, 0, 1), s * (1.1 + .4 * i)), (s * .085, .172 - .018 * i, .035 - .035 * i))) for i in range(4)]
    P, o = hoop(h, BROW, .009, .004, .020, hexc('4a3a24'), LEATHER); h.onhead(gem_((0, .182, .124), (0, .2, 1), .013, (1, 1, 1), .5)); [h.onhead(leaf(.06, .02, hexc('6f9f44')).map(rot((0, 0, 1), s * 1.5) @ rot((1, 0, 0), .2), (s * .012, .180, .126))) for s in (1, -1)]


@worn('mu', 'hair', light='8a6aff')
def mu_qua(h):
    """A raven's head of black steel; its eyes look for him in the dark."""
    k = hexc('2a2d3a'); p, c = dome(lambda x, y, z: np.minimum(np.minimum(above(x, y, z) + .012 * (z > .05), np.maximum(np.maximum(-.03 - y, z - .012), 0 * x - .5)), np.maximum(np.maximum(.110 - z, .108 - y + .25 * (.19 - z)), x - .05)), .012, .006, more=lambda c, X, Y, Z: (c.cone((0, .185, .085), (0, .150, .190), .046, .010, .03), c.cone((0, .150, .190), (0, .118, .222), .011, .002, .012)), stuff=METAL, col=k); h.onhead(p)
    [h.onhead(light_(ball((s * .043, .188, .108), .0095, 10, .75, stuff=GLOW, glow=1.))) for s in (1, -1)]; [h.onhead(tube([[s * .030, .204, .112], [s * .052, .203, .092], [s * .072, .190, .062]], [.004, .0055, .002], 7, n=10, stuff=METAL, col=k * 1.6, edge=.5)) for s in (1, -1)]; g = np.random.default_rng(5)
    for i in range(34):
        a = (i % 17 - 8) / 8; r = i // 17; b = A(a * .078, .235 - .10 * abs(a) - .03 * r, -.030 - .035 * r - .02 * abs(a)); L = (.17 - .05 * abs(a)) * g.uniform(.85, 1.1); h.onhead(plume(L, .017, k * g.uniform(.6, 1.1), hexc('4a5490'), .08 * a, i).map(frame(unit(A(a * .5, .75, -.4)), unit(A(a * .9, .55 - .3 * r, -1.)))  @ np.diag([1, 1, 1.]), b))
    hoop(h, lambda a: BROW(a) - .004, .007, .0035, .017, hexc('6a7084'))


@worn('mu', 'hair', light='ff6a26')
def mu_rong(h):
    """The skull of a small dragon, still warm between the eyes."""
    b = BONEC * .92; p, c = dome(lambda x, y, z: np.minimum(np.minimum(above(x, y, z), np.maximum(np.maximum(.0 - y, z - .014), 0 * x - .5)), np.maximum(np.maximum(.108 - z, .132 - y), x - .07)), .013, .007, more=lambda c, X, Y, Z: (c.cone((0, .190, .070), (0, .168, .175), .060, .034, .03, flat=(1, .62, 1)), [c.ball((s * .040, .196, .112), .019, .008, '-') for s in (1, -1)], [c.ball((s * .012, .186, .198), .0065, .004, '-') for s in (1, -1)], [c.cone((s * .058, .222, .085), (s * .030, .214, .130), .012, .006, .015) for s in (1, -1)]), stuff=BONE, col=b); h.onhead(p)
    for s in (1, -1):
        h.onhead(light_(ball((s * .038, .196, .104), .0105, 10, stuff=GLOW, glow=1.))); h.onhead(tube([[s * .066, .215, -.02], [s * .115, .255, -.06], [s * .135, .315, -.13], [s * .105, .365, -.17]], [.022, .018, .011, .001], 10, n=18, stuff=BONE, col=b * .7, edge=.1)); h.onhead(spike((s * .092, .150, -.02), (s, .15, -.6), .11, .012, (0, 1, 0), .5, 9, 7, stuff=BONE, col=b * .75))
        [h.onhead(spike((s * (.034 + .003 * i), .160 - .001 * i, .168 - .020 * i), (s * .12, -1, .1), .030 - .003 * (i % 2) * 4, .0052, (0, 0, -1), .3, 6, 6, stuff=BONE, col=BONEC)) for i in range(5)]
    for i in range(6): h.onhead(spike((0, .244 - .006 * i * i * .55, .03 - .032 * i), (0, 1, -.5 - .1 * i), .052 - .004 * i, .009, (0, 0, -1), .4, 7, 6, stuff=BONE, col=b * .8))
    h.onhead(gem_((0, .222, .098), (0, .8, .6), .012, (1, 1, 1), .6)); hoop(h, BROW, .007, .004, .018, hexc('5a2a1c'), LEATHER)


@worn('mu', light='7fe0ff')
def mu_bang(h):
    """A crown of ice that grew by itself in one night."""
    P, o = hoop(h, lambda a: BROW(a) + .012, .009, .005, .022, SILVER); n = len(P); g = np.random.default_rng(6)
    for i in range(0, n, 4): a = i / n * TAU; L = (.085 + .075 * max(np.cos(a), 0) ** 2 + .02 * (i % 8 == 0)) * g.uniform(.9, 1.1); h.onhead(crystal(P[i] - A(0, .006, 0), A(o[i][0] * .30, 1, o[i][2] * .30), L, .0125, 6, i, stuff=STONE, col=hexc('5aaade') * (.85 + .15 * (i % 3)), glow=.05)); h.onhead(crystal(P[(i + 2) % n] - A(0, .004, 0), A(o[i][0] * .45, 1, o[i][2] * .45), L * .5, .009, 5, i + 1, stuff=STONE, col=hexc('bfe8ff'), glow=.05))
    h.onhead(gem_(P[0] + A(0, 0, .004), (0, 0, 1), .014, (1, 1, 1), .5)); [h.onhead(crystal(P[i] - A(0, .006, 0), (o[i][0] * .2, -1, o[i][2] * .2), .028, .005, 5, i, stuff=STONE, col=hexc('bfe8ff'), glow=.05)) for i in (5, 9, 14, 50, 55, 59)]


@worn('mu', 'hair', light='ffd98a')
def mu_vua(h):
    """The guard helm of the last king: wings and a low crown of gold."""
    p, c = dome(lambda x, y, z: np.minimum(above(x, y, z), np.maximum(np.maximum(-.035 - y, np.abs(z + .02) - .072), .045 - x)), .013, .006, r=(1, 1.02, 1), stuff=METAL, col=hexc('d8dce2')); h.onhead(p); P, o = hoop(h, BROW, .013, .005, .019, GOLD); n = len(P)
    for i in range(0, n, 8): h.onhead(plate(np.array([(-.012, 0), (-.013, .024), (0, .052 if i % 16 == 0 else .036), (.013, .024), (.012, 0)]), .007, .9, .0024, stuff=METAL, col=GOLD, tris=260).map(frame(o[i]), P[i] + A(0, .006, 0) + o[i] * .003)); h.onhead(gem_(P[i] + o[i] * .005, o[i], .0062, (1, 1, 1) if i % 16 == 0 else hexc('b8283a'), .4 if i % 16 == 0 else .05))
    for s in (1, -1):
        for i in range(8): h.onhead(plume(.20 - .016 * i, .017, hexc('f2ece0'), hexc('d9a53c'), .16 * s, i).map(rot((0, 1, 0), s * PI / 2) @ rot((0, 0, 1), s * (-.10 - .17 * i)) , (s * (.107 + .0015 * i), .150 - .012 * i, -.012 - .006 * i)))
        h.onhead(lathe([(0, .010), (.012, .009), (.021, .004), (.024, 0), (.024, -.004), (0, -.004)], 18, stuff=METAL, col=GOLD, edge=.3).map(onto((s, 0, 0)), (s * .108, .140, .0))); h.onhead(gem_((s * .116, .140, 0), (s, 0, 0), .009, (1, 1, 1), .4))
    q = np.linspace(-.75, 1.35, 26); P = np.stack([0 * q, C0[1] + .152 * np.cos(q), C0[2] - .137 * np.sin(q)], 1); h.onhead(tube(c.onto(P, .003), np.stack([.012 * np.cos(q * .8) ** .5, np.full(26, .006)], 1), 8, ref=P - C0, stuff=METAL, col=GOLD, edge=.4))


# ---------------------------------------------------------------- body
def vest(h, grow, low=.985, neck=1.445, hole=.150, bend=None, tris=6500, wide=.115, bind=None, inner=.012, **kw):
    """A sleeveless shell over the trunk."""
    up, k = h.up, h.k; c = h.trunk.like(); c.d -= grow; y = c.ax[1][None, :, None]; x = np.abs(c.ax[0][:, None, None]); c.d = np.maximum(c.d, np.float32(up(low) - y)); c.d = np.maximum(c.d, np.float32((x - (hole + .02 * smooth(up(1.32), up(1.42), y)) * k * h.wide) * .8)); c.d = np.maximum(c.d, np.float32(np.where(x < wide * k, y - up(neck), -1))); c.d = np.maximum(c.d, np.float32(-(h.trunk.d - (grow - inner if grow > inner else 0))))
    if bend: c.bend(bend)
    p = c.part(tris, **kw); p.edge = np.maximum(np.exp(-((p.v[:, 1] - up(low)) / .008) ** 2), np.exp(-((p.v[:, 1] - up(neck)) / .006) ** 2)); h.M.add(p, bind or h.TR + ['claviL', 'claviR'], eps=.02, soft=8); q = h.trunk.like(); q.d -= grow; return q, p


def shoulders(h, n=3, r=.096, step=.040, stuff=METAL, col=STEEL, rim=GOLD, thin=.0055, deep=.046, start=0., rimw=.006, slot=0):
    J, k, d = h.J, h.k, h.d; S = J['arm']; bd = A(.766, .643, 0); out = []
    for i in range(n):
        c = Clay(S - .18, S + .20, .0045); m = S + d * (start + step * i) * k; q = (r - .005 * i) * k; c.ball(m, (q, q, q * .98), 0); c.ball(m, (q - .009,) * 3, .001, '-'); e = np.stack(np.meshgrid(*c.ax, indexing='ij'), -1) - m; c.d = np.maximum(c.d, np.float32(np.maximum(-((e @ bd) - (.012 if i else -.006)) * .9, (e @ d) - deep))); p = c.part(1500, stuff=stuff, col=np.asarray(col) * (1 - .06 * i), slot=slot); t = (p.v - m) @ d; p.edge = smooth(deep - rimw * 1.6, deep - rimw * .3, t)
        if rim is not None: w = t > deep - rimw; p.stuff[w] = METAL; p.col[w] = rim
        h.M.add(p, ['claviL', 'armL'] if i == 0 else ['armL'], mirror=True, eps=.03); out.append((m, q))
    return out


def lames(h, y0, y1, n, stuff=METAL, col=STEEL, rim=GOLD, grow=.030, flare=.012, wide=TAU, slot=0):
    """Hoops of plate below the waist, one over the other."""
    H_ = (y0 - y1) / n
    for i in range(n): a = y0 - i * H_ + .012; h.skirt(h.up(a), h.up(a - H_ * 1.28), flare, 0, 0., 'ffffff', a0=-wide / 2, a1=wide / 2, cols=60, rows=5, thick=.006, stuff=stuff, grow=grow + .010 * i, slot=slot); p = h.M.parts[-1]; p.col[:] = np.asarray(col) * (1 - .04 * i); t = (h.up(a) - p.v[:, 1]) / (H_ * 1.28 * h.k); p.edge = smooth(.84, .92, t); w = t > .86; p.col[w] = rim if rim is not None else p.col[w]


def tassets(h, y0=1.015, y1=.74, stuff=METAL, col=STEEL, rim=GOLD, n=3, grow=.040, slot=0, w=.33):
    for g, a0 in ((1, .30), (-1, -.30)):
        for j in range(n):
            a = a0 + g * j * .62; p, G = h.skirt(h.up(y0), h.up(y1 + .015 * j), .075, 0, 0., 'ffffff', a0=a - w * (g < 0) if g > 0 else a - w, a1=a + w if g > 0 else a, cols=12, rows=9, thick=.008, stuff=stuff, grow=grow + .003 * (j % 2), slot=slot); q = h.M.parts[-1]; q.col[:] = np.asarray(col); t = (h.up(y0) - q.v[:, 1]) / ((y0 - y1 - .015 * j) * h.k); q.edge = smooth(.88, .94, t); m = t > .90
            if rim is not None: q.col[m] = rim; q.stuff[m] = METAL


def on_chest(h, clay, x, y, front=True, lift=.003): q = clay.hit(A(x, h.up(y), .5 if front else -.5)[None], A(0, 0, -1 if front else 1), lift); return q[0], clay.slope(q)[0]
def gorget(h, col, rim, grow=.012, stuff=METAL):
    a = np.arange(44) / 44 * TAU; k = h.k
    for i, (y, rx, rz, w) in enumerate(((1.452, .096, .092, .020), (1.476, .084, .082, .016))): P = np.stack([np.sin(a) * (rx + grow), h.up(y) / k + 0 * a - .022 * np.cos(a), -.016 + np.cos(a) * (rz + grow)], 1) * k; h.M.add(tube(P, np.tile([.005, w], (44, 1)), 8, ref=np.stack([np.sin(a), .35 + 0 * a, np.cos(a)], 1), closed=True, shape=SQ, stuff=stuff, col=col, edge=.4), ['chest', 'neck'], eps=.04)


@worn('giap', 'coat', 'shoulders', 'strap')
def giap_da(h):
    """A hunter's jerkin, green hide sewn with studs, a wolf's fur on one shoulder."""
    c, p = vest(h, .024, .97, bend=lambda p: -.004 * np.exp(-(p[:, 0] / .004) ** 2) * (p[:, 2] > 0) + .003 * np.exp(-((np.abs(p[:, 0]) - .085) / .003) ** 2), stuff=LEATHER, col=hexc('4d5a34'))
    for i in range(5):
        for g in (1, -1): q, n = on_chest(h, c, g * .055, 1.38 - .072 * i); h.M.add(ball(q, .0065, 8, stuff=METAL, col=BRASS), 'chest' if i < 3 else 'spine')
    shoulders(h, 2, .094, .042, LEATHER, hexc('44502e'), hexc('2c351e')); tassets(h, 1.015, .76, LEATHER, hexc('4a5531'), hexc('7a6238')); h.band(c, h.up(1.13), .016, .005, '33261a', h.TR, lift=.004); g = np.random.default_rng(2); S = h.J['arm']; n = 300; a = g.uniform(0, 1, n); r = S + A(-.10, .075, 0) * (1 - a)[:, None] + A(.05, .062, 0) * a[:, None] + np.stack([0 * a, 0 * a, g.normal(size=n) * .055], 1); r = r * [1, 1, 1] - np.stack([0 * a, 6 * (r[:, 2] - S[2]) ** 2, 0 * a], 1); h.M.add(locks(r, A(.25, .9, 0) + g.normal(size=(n, 3)) * .5, .062 * g.uniform(.7, 1.2, n), .007, .5, 5, 5, (.35, -1, 0), .7, .05, 5, col=hexc('5a554e'), tipcol=hexc('a59d90'), vary=.2, stuff=HAIR), ['claviL', 'armL', 'chest'], eps=.05)


@worn('giap', 'coat', 'shoulders', 'strap')
def giap_xich(h):
    """The mail of the citadel's watch and its blue coat with the ten strokes."""
    k, up = h.k, h.up; c = h.trunk.like(); c.d -= .017; h.sleeves(c, .017, .16, .012); y = c.ax[1][None, :, None]; c.d = np.maximum(c.d, np.float32(up(.96) - y)); c.d = np.maximum(c.d, np.float32(np.where(np.abs(c.ax[0][:, None, None]) < .11 * k, y - up(1.455), -1))); p = c.part(8500, stuff=MAIL, col=hexc('9aa2ac')); h.M.add(p, h.TR + ['claviL', 'claviR', 'armL', 'armR'], eps=.02, soft=8); h.skirt(up(1.0), up(.74), .060, 6, .008, '9aa2ac', stuff=MAIL, grow=.028)
    blue = hexc('2f4a78'); f = h.trunk.like(); f.d -= .024; x = f.ax[0][:, None, None]; y = f.ax[1][None, :, None]; f.d = np.maximum(f.d, np.float32(np.abs(x) - .098 * k)); f.d = np.maximum(f.d, np.float32(np.maximum(up(.98) - y, y - up(1.425)))); f.d = np.maximum(f.d, -np.float32(h.trunk.d - .014)); p = f.part(3800, stuff=CLOTH, col=blue); h.M.add(p, h.TR, eps=.02, soft=8); c2 = h.trunk.like(); c2.d -= .024
    for a in (0., PI): q, G = h.skirt(up(1.0), up(.60), .085, 2, .010, '2f4a78', trim='d9a53c', a0=a - .62, a1=a + .62, cols=20, rows=12, grow=.036)
    for i in range(10): q, n = on_chest(h, c2, (i % 5 - 2) * .024, 1.345 - .075 * (i // 5), lift=.001); h.M.add(box((0, 0, 0), (.007, .052, .004), bevel=.0015, stuff=METAL, col=GOLD).map(frame(n) @ rot((0, 0, 1), .10), q), 'chest')
    shoulders(h, 1, .094, .04, METAL, STEEL * .85, GOLD * .9); h.band(c2, up(1.03), .022, .006, '3a2a1e', ['hips', 'spine'], lift=.006)


@worn('giap', 'coat', 'shoulders', 'strap')
def giap_tam(h):
    """Full plate."""
    ridge = lambda p: -.010 * np.exp(-np.abs(p[:, 0]) / .018) * (p[:, 2] > 0) * smooth(h.up(1.0), h.up(1.15), p[:, 1]) + .0035 * np.exp(-((np.abs(p[:, 0]) - .10 + .28 * (p[:, 1] - h.up(1.2))) / .0035) ** 2) * (p[:, 2] > 0) + .003 * np.exp(-((p[:, 1] - h.up(1.115)) / .003) ** 2)
    c, p = vest(h, .028, .99, 1.44, .148, ridge, 7000, stuff=METAL, col=STEEL); lames(h, .995, .80, 4, METAL, STEEL * .95, GOLD * .9, .034, .016); s = shoulders(h, 4, .108, .036, METAL, STEEL, GOLD * .95, deep=.050); gorget(h, STEEL * .95, GOLD); tassets(h, .86, .62, METAL, STEEL * .92, GOLD * .9, 1, .062, w=.62)
    m, r = s[0]; h.M.add(plate(round_([(-.05, 0), (-.055, .05), (0, .075), (.055, .05), (.05, 0)], 30), .010, .8, .003, stuff=METAL, col=STEEL, tris=500).map(frame(unit(A(.35, .5, 0)), (0, 1, 0)) @ rot((0, 1, 0), PI / 2 * 0), m + A(-.045, .075, 0) * h.k), ['claviL', 'armL'], mirror=True, eps=.03)
    q, n = on_chest(h, c, 0, 1.335, lift=.010); h.M.add(join([lathe([(0, .012), (.014, .010), (.022, .004), (.027, 0), (.027, -.006), (0, -.006)], 24, stuff=METAL, col=GOLD, edge=.3).map(rot((1, 0, 0), PI / 2)), star(.040, .35, 4, .008, stuff=METAL, col=GOLD)]).map(frame(n), q), 'chest')


@worn('giap', 'coat', 'shoulders', 'strap', light='8af06a')
def giap_la(h):
    """Bark of the first oak: it closed round a wounded man and never let go."""
    g = np.random.default_rng(4); bark = hexc('5c4630'); groove = lambda p: .014 * (np.abs(noise(np.stack([p[:, 0] * 30, p[:, 1] * 7, p[:, 2] * 30], 1)) * 2 - 1) ** .6 - .7) + .005 * np.exp(-((p[:, 1] - h.up(1.16) - .25 * np.abs(p[:, 0])) / .006) ** 2)
    c, p = vest(h, .030, .97, bend=groove, tris=8000, stuff=WOOD, col=bark); p.uv = p.v[:, [1, 0]] + p.v[:, [2, 2]] * .5; p.tint(lambda v, q: q * (.7 + .7 * fbm(v, 14))[:, None] + hexc('3f5a24') * (.30 * smooth(.5, .65, fbm(v + 3, 9)))[:, None]); s = shoulders(h, 2, .108, .046, WOOD, bark * .95, None)
    for i in range(26): a = g.uniform(0, 1); m, r = s[i % 2]; d = unit(A(.766, .643, 0) + A(0, 0, 1) * g.uniform(-1.1, 1.1) + h.d * g.uniform(-.5, .4)); h.M.add(leaf(.085 * g.uniform(.7, 1.2), .028, hexc('5f8f3a') * g.uniform(.7, 1.15)).map(frame(d, unit(h.d + A(0, 0, d[2]))) @ rot((0, 0, 1), g.uniform(-.5, .5)), m + d * r * .98), 'armL', mirror=True)
    tassets(h, 1.015, .74, WOOD, bark, hexc('7a6a3a'), grow=.044)
    for x, y, L in ((.0, 1.33, .05),): q, n = on_chest(h, c, x, y, lift=.0); h.M.add(join([gem_((0, 0, .004), (0, .1, 1), .022, (1, 1, 1), .5)] + [tube([[0, 0, .004], [np.cos(a) * .035, np.sin(a) * .035, .010], [np.cos(a + .4) * .080, np.sin(a + .4) * .080, -.004]], [.009, .007, .002], 7, n=10, stuff=WOOD, col=bark * 1.2) for a in np.arange(6) / 6 * TAU + .3]).map(frame(n), q), 'chest')
    for x0, sg in ((.03, 1), (-.03, -1)): P = np.array([on_chest(h, c, x0 + sg * .010 * np.sin(i * 1.3) + sg * .012 * i, 1.29 - .035 * i, lift=.001)[0] for i in range(8)]); h.M.add(light_(tube(P, spread([.0045, .003, .001], 8), 6, stuff=GLOW, glow=.6)), h.TR)


@worn('giap', 'coat', 'shoulders', 'strap', light='ff6a26')
def giap_vay(h):
    """Scales from a dragon's flank, sewn on black hide; the heat has not left them."""
    c, p = vest(h, .028, .97, tris=6500, stuff=SCALE, col=hexc('8a2a20')); p.tint(lambda v, q: q * (.6 + .8 * fbm(v, 6))[:, None] * (1 - .55 * smooth(.05, .0, np.abs(v[:, 0])) * (v[:, 2] > 0))[:, None]); q, G = h.skirt(h.up(1.0), h.up(.68), .070, 4, .008, '7a251c', stuff=SCALE, grow=.030, split=0.); s = shoulders(h, 3, .110, .040, SCALE, hexc('8a2a20'), hexc('4a3630'), deep=.050)
    for i, (m, r) in enumerate(s): [h.M.add(spike(m + unit(A(.60, .80, z)) * r * .96, unit(A(.55, 1, z * 1.6)), .115 - .025 * i, .014 - .002 * i, (-1, .3, 0), .35, 9, 7, stuff=BONE, col=BONEC * .8), 'armL' if i else ['claviL', 'armL'], mirror=True, eps=.03) for z in (-.55, 0, .55)]
    for sg in (1, -1):
        for i in range(4): P = np.array([on_chest(h, c, sg * (.022 + .034 * j), 1.36 - .070 * i + .016 * np.cos(j * 1.1) - .004 * j * j, lift=.0035)[0] for j in range(4)]); h.M.add(tube(P, spread([[.007, .010], [.006, .009], [.003, .003]], 4), 8, ref=c.slope(P), stuff=BONE, col=BONEC * .85), h.TR, eps=.02)
    P = np.array([on_chest(h, c, .004 * np.sin(i * 2.), 1.39 - .040 * i, lift=.002)[0] for i in range(9)]); h.M.add(light_(tube(P, np.stack([np.full(9, .002), np.linspace(.008, .003, 9)], 1), 6, ref=A(0, 0, 1), stuff=GLOW, glow=.7)), h.TR); h.band(c, h.up(1.02), .022, .007, '2c1c16', ['hips', 'spine'], lift=.006); gorget(h, hexc('3a2620'), GOLD, .010, LEATHER)


@worn('giap', 'coat', 'shoulders', 'strap', light='7fe0ff')
def giap_bang(h):
    """Silver plate rimed with the ice of a fallen star."""
    blue = hexc('8fa8c8'); c, p = vest(h, .028, .99, 1.44, .148, lambda p: -.010 * np.exp(-np.abs(p[:, 0]) / .02) * (p[:, 2] > 0) + .003 * np.exp(-((np.abs(p[:, 0]) - .055 - .45 * np.maximum(p[:, 1] - h.up(1.12), 0)) / .0032) ** 2) * (p[:, 2] > 0), 7000, stuff=METAL, col=blue); lames(h, .995, .82, 3, METAL, blue * .95, SILVER, .034, .018); s = shoulders(h, 3, .104, .038, METAL, blue, SILVER); gorget(h, blue, SILVER); g = np.random.default_rng(8)
    for i in range(16): z = g.uniform(-1, 1); a = g.uniform(-.2, .9); d = unit(A(.5 + .5 * a, 1 - .5 * a, z)); m, r = s[0]; h.M.add(crystal(m + d * r * .93, unit(d + A(.25, .9, 0)), g.uniform(.05, .15) * (1.2 - .5 * abs(z)), g.uniform(.009, .016), 6, i, stuff=STONE, col=hexc('6ab4ea') * g.uniform(.85, 1.2), glow=.06), ['claviL', 'armL'], mirror=True, eps=.03)
    q, n = on_chest(h, c, 0, 1.33, lift=.006); h.M.add(join([star(.062, .30, 4, .010, stuff=METAL, col=SILVER), star(.044, .32, 4, .012, stuff=METAL, col=SILVER).map(rot((0, 0, 1), PI / 4)), gem_((0, 0, .004), (0, 0, 1), .015, (1, 1, 1), .5)]).map(frame(n), q), 'chest')
    for sg in (1, -1): P = np.array([on_chest(h, c, sg * (.055 + .45 * max(h.up(y) - h.up(1.12), 0)), y, lift=.0005)[0] for y in np.linspace(1.02, 1.36, 12)]); h.M.add(light_(tube(P, np.tile([.0014, .0026], (12, 1)), 5, ref=A(0, 0, 1), stuff=GLOW, glow=.6)), h.TR)


@worn('giap', 'coat', 'shoulders', 'strap', light='ffd98a')
def giap_vua(h):
    """The sun of the old throne, in gold over white steel."""
    w = hexc('e2dfd8'); c, p = vest(h, .028, .99, 1.44, .148, lambda p: -.008 * np.exp(-np.abs(p[:, 0]) / .02) * (p[:, 2] > 0), 7000, stuff=METAL, col=w); lames(h, .995, .85, 3, METAL, w * .95, GOLD, .034, .016); s = shoulders(h, 3, .112, .040, METAL, w, GOLD, deep=.052, rimw=.010); gorget(h, GOLD, GOLD); tassets(h, .92, .60, CLOTH, hexc('8a1a2a'), GOLD, 1, .056, w=.55)
    for i, (m, r) in enumerate(s[:1]): [h.M.add(plate(np.array([(-.016, 0), (0, .10 - .02 * abs(j)), (.016, 0)]), .009, .9, .0026, stuff=METAL, col=GOLD, tris=300).map(frame(unit(A(.85, .35, 0)), unit(A(.25, 1, j * .42))), m + unit(A(.5, .85, j * .35)) * r * .95), ['claviL', 'armL'], mirror=True, eps=.03) for j in (-2, -1, 0, 1, 2)]
    q, n = on_chest(h, c, 0, 1.325, lift=.004); sun = [lathe([(0, .012), (.018, .010), (.027, .004), (.031, 0), (.031, -.006), (0, -.006)], 26, stuff=METAL, col=GOLD, edge=.3).map(rot((1, 0, 0), PI / 2)), gem_((0, 0, .008), (0, 0, 1), .015, (1, 1, 1), .5)] + [plate(np.array([(-.008, .030), (0, .072 if i % 2 == 0 else .054), (.008, .030)]), .007, .9, .0024, stuff=METAL, col=GOLD, tris=200).map(rot((0, 0, 1), i / 12 * TAU)) for i in range(12)]; h.M.add(join(sun).map(frame(n), q), 'chest')
    for sg in (1, -1): P = np.array([on_chest(h, c, sg * (.035 + .075 * np.sin(t * PI / 2)), 1.25 - .20 * t, lift=.002)[0] for t in np.linspace(0, 1, 14)]); h.M.add(tube(P, spread([[.003, .006], [.003, .005], [.001, .001]], 14), 7, ref=A(0, 0, 1), stuff=METAL, col=GOLD, edge=.4), h.TR)


# ---------------------------------------------------------------- hands and feet
def bracer(h, grow=.022, t0=.30, t1=1.02, stuff=LEATHER, col=(.4, .3, .2), rim=GOLD, flarek=0., slot=0, tris=1800, cuff=1.03):
    J = h.J; a, b = J['fore'], J['hand']; L = np.linalg.norm(b - a); c = h.sleeves(Clay(np.minimum(a, b) - .17, np.maximum(a, b) + .17, .0045), grow, cuff, .004); q = np.stack(np.meshgrid(*c.ax, indexing='ij'), -1) - a; t = q @ h.d2 / L; c.d = np.float32(c.d - flarek * smooth(.55, t0, t)); c.d = np.maximum(c.d, np.float32(np.maximum(t0 - t, t - t1) * .2)); p = c.part(tris, stuff=stuff, col=np.asarray(col), slot=slot); t = (p.v - a) @ h.d2 / L; e = np.maximum(smooth(t0 + .06, t0 + .02, t), smooth(t1 - .07, t1 - .03, t)); p.edge = e
    if rim is not None: p.stuff[e > .5] = METAL; p.col[e > .5] = rim
    h.M.add(p, ['foreL'], mirror=True); X, Y = frame(h.d2)[:, 0], frame(h.d2)[:, 1]; B = unit(A(.766, .643, 0) - h.d2 * (A(.766, .643, 0) @ h.d2)); return c, lambda t_, w: a + (b - a) * t_ + (B * np.cos(w) + np.cross(h.d2, B) * np.sin(w)) * .10, lambda t_: a + (b - a) * t_, B


def knuckles(h, col, stuff=METAL, r=.0125, spikes=0., rim=None):
    """Small plates over the backs of the hand and fingers."""
    k = h.k; hd, d = h.J['hand'], h.d2; b = unit(A(.766, .643, 0) - d * (A(.766, .643, 0) @ d)); zt = unit(np.cross(b, d)); zt = zt if zt[2] > 0 else -zt; T = np.stack([zt, d, b], 1); P = lambda a, o, t: hd + (d * a + b * o + zt * t) * k
    h.M.add(slab(np.array([(-.034, -.034), (-.040, .02), (-.034, .038), (.034, .038), (.040, .02), (.034, -.034)]) * k, .006 * k, .0025, stuff=stuff, col=col, dome=.006).map(T, P(.040, .021, 0)), 'handL', mirror=True, soft=0)
    for i, t in enumerate((.0285, .0100, -.0085, -.0262)):
        ang = .16 + .05 * i; q = P(.078, .002, t)
        for j, l in enumerate((.040, .027, .021)):
            u = unit(d * np.cos(ang) - b * np.sin(ang) + zt * (t * .8)); o = unit(b * np.cos(ang) + d * np.sin(ang)); m = q + u * l * .5 * k + o * .0085 * k; h.M.add(slab(np.array([(-.0085, -.5 * l), (-.0095, .3 * l), (0, .52 * l), (.0095, .3 * l), (.0085, -.5 * l)]) * k, .0045 * k, .0016, stuff=stuff, col=col, dome=.003).map(np.stack([np.cross(u, o), u, o], 1), m), 'fingL' if j == 0 else 'fing2L', mirror=True, soft=0)
            if j == 0: h.M.add(ball(q + o * .010 * k, .0098 * k, 8, stuff=stuff, col=col if rim is None else rim), 'fingL', mirror=True, soft=0)
            if j == 0 and spikes: h.M.add(spike(q + o * .013 * k, o + d * .3, spikes, .0062, d, .3, 7, 6, stuff=BONE, col=BONEC), 'fingL', mirror=True, soft=0)
            if j == 2 and spikes: h.M.add(spike(q + u * l * k, u, spikes * .9, .0062, -b, .5, 7, 6, stuff=BONE, col=BONEC), 'fing2L', mirror=True, soft=0)
            q = q + u * l * k; ang += .22


@worn('gang', 'bracers', 'hands')
def gang_da(h):
    h.hands('6b4a30', glove=True, grow=.0022); c, f, mid, B = bracer(h, .020, .34, 1.02, LEATHER, hexc('5a3c26'), None)
    for t in (.46, .62, .78): P = np.array([f(t, w) for w in np.arange(20) / 20 * TAU]); P = c.hit(P, mid(t) - P, .002); h.M.add(tube(P, np.tile([.003, .007], (20, 1)), 7, ref=P - mid(t), closed=True, shape=SQ, stuff=LEATHER, col=hexc('32221a')), 'foreL', mirror=True)
    for i in range(6): q = c.hit(f(.42 + .10 * i, 0.)[None], (mid(.42 + .10 * i) - f(.42 + .10 * i, 0.))[None], .003)[0]; h.M.add(ball(q, .0058, 8, stuff=METAL, col=BRASS), 'foreL', mirror=True)


@worn('gang', 'bracers', 'hands')
def gang_sat(h): h.hands('2c2824', glove=True, grow=.002); knuckles(h, STEEL); c, f, mid, B = bracer(h, .025, .26, 1.02, METAL, STEEL, GOLD, .016); P = np.array([f(t, 0.) for t in np.linspace(.36, .9, 10)]); P = c.hit(P, np.array([mid(t) for t in np.linspace(.36, .9, 10)]) - P, .002); h.M.add(tube(P, spread([[.005, .008], [.004, .006], [.002, .003]], 10), 8, ref=B, stuff=METAL, col=GOLD, edge=.4), 'foreL', mirror=True)


@worn('gang', 'bracers', 'hands', light='c98aff')
def gang_lo(h):
    """A smith's gloves: lightning lives in the copper."""
    h.hands('3a2418', glove=True, grow=.0045); knuckles(h, COPPER, rim=IRON); c, f, mid, B = bracer(h, .029, .24, 1.02, METAL, COPPER * .9, IRON, .012)
    for w0 in (-.9, 0., .9, 2.2, 3.6): T = np.linspace(.32, .90, 9); g = np.random.default_rng(int(w0 * 10) + 20); P = np.array([f(t, w0 + g.uniform(-.25, .25)) for t in T]); P = c.hit(P, np.array([mid(t) for t in T]) - P, .0012); h.M.add(light_(tube(P, .0030, 5, stuff=GLOW, glow=.9)), 'foreL', mirror=True)
    q = c.hit(f(.55, 0.)[None], (mid(.55) - f(.55, 0.))[None], .002)[0]; h.M.add(join([lathe([(0, .008), (.014, .007), (.020, .002), (.020, -.003)], 16, stuff=METAL, col=IRON, edge=.3), light_(ball((0, .007, 0), .010, 10, .6, stuff=GLOW, glow=1.))]).map(onto(B, h.d2), q), 'foreL', mirror=True)


@worn('gang', 'bracers', 'hands', light='ff6a26')
def gang_vuot(h): h.hands('4a1c16', glove=True, grow=.003, slot=0); h.M.parts[-1].stuff[:] = SCALE; h.M.parts[-2].stuff[:] = SCALE; knuckles(h, hexc('8a2a20'), SCALE, spikes=.034, rim=BONEC * .8); c, f, mid, B = bracer(h, .026, .24, 1.02, SCALE, hexc('8a2a20'), hexc('4a3630'), .010); [h.M.add(spike(c.hit(f(.32 + .15 * i, 0.)[None], (mid(.32 + .15 * i) - f(.32 + .15 * i, 0.))[None], 0.)[0], B - h.d2 * .8, .070 - .008 * i, .0095, -h.d2, .3, 8, 7, stuff=BONE, col=BONEC * .85), 'foreL', mirror=True) for i in range(4)]


@worn('gang', 'bracers', 'hands', light='7fe0ff')
def gang_bang(h):
    h.hands('28364c', glove=True, grow=.002); knuckles(h, hexc('8fa8c8'), rim=SILVER); c, f, mid, B = bracer(h, .025, .28, 1.02, METAL, hexc('8fa8c8'), SILVER, .010); g = np.random.default_rng(3)
    for i in range(9): t, w = .32 + .06 * i, g.uniform(-.7, .7); q = c.hit(f(t, w)[None], (mid(t) - f(t, w))[None], -.003)[0]; h.M.add(crystal(q, unit(q - mid(t)) - h.d2 * .9, g.uniform(.04, .085), .0085, 6, i, stuff=STONE, col=hexc('6ab4ea'), glow=.06), 'foreL', mirror=True)
    q = c.hit(f(.60, 0.)[None], (mid(.60) - f(.60, 0.))[None], .001)[0]; h.M.add(gem_(q, B, .010, (1, 1, 1), .5), 'foreL', mirror=True)


def greave(h, col, stuff=METAL, rim=None, top=.43, grow=.009, ridge=.006, foot=True, slot=0):
    """Plates cut from the shape of the boot itself: one before the shin, a cap on the knee, and hoops over the foot."""
    k = h.k; F, N = h.J['foot'], h.J['shin']; c = h.boot.like(); c.d -= grow; X, Y, Z = np.meshgrid(*c.ax, indexing='ij'); t = np.clip((Y - F[1]) / (N[1] - F[1]), 0, 1); mx, mz = F[0] + (N[0] - F[0]) * t, F[2] + (N[2] - F[2]) * t; c.d = c.d - np.float32(ridge * np.exp(-np.abs(X - mx) / .012)); y0 = .125 * k; y1 = (top - .010) * k
    c.d = np.maximum(c.d, np.float32(np.maximum(np.maximum(y0 + 1.6 * np.maximum(np.abs(X - mx) - .012, 0) - Y, Y - y1 + .8 * np.abs(X - mx)), (mz + .004 - Z)) * .8)); c.d = np.maximum(c.d, -(h.boot.d - .001)); p = c.part(1700, stuff=stuff, col=col, slot=slot); p.edge = np.maximum(smooth(y1 - .014, y1 - .004, p.v[:, 1] + .8 * np.abs(p.v[:, 0] - F[0])), smooth(.006, .0, np.abs(p.v[:, 0] - F[0] - .001)) * .7)
    if rim is not None: w = p.v[:, 1] + .8 * np.abs(p.v[:, 0] - F[0]) > y1 - .008; p.col[w] = rim; p.stuff[w] = METAL
    h.M.add(p, ['shinL', 'footL'], mirror=True, eps=.02); K = N + A(.002, .004, .014) * k; q = Clay(K - .11, K + .11, .0045); r = .0735 * k; q.ball(K, (r, r * .95, r), 0); q.cone(K + A(.052, 0, -.006) * k, K + A(.070, 0, -.008) * k, .032 * k, .026 * k, .01); q.ball(K, (r - .008,) * 3, 0, '-'); e = np.stack(np.meshgrid(*q.ax, indexing='ij'), -1) - K; q.d = np.float32(q.d - .006 * np.exp(-np.abs(e[..., 1]) / .010)); q.d = np.maximum(q.d, np.float32(.010 - e[..., 2] - .25 * np.abs(e[..., 0]))); p = q.part(1100, stuff=stuff, col=np.asarray(col) * .97, slot=slot); p.edge = smooth(.022, .012, p.v[:, 2] - K[2]); h.M.add(p, ['thighL', 'shinL'], mirror=True, eps=.05)
    if not foot: return
    for i in range(5):
        z0 = F[2] + (-.004 + .034 * i) * k; c = h.boot.like(); c.d -= grow * .8 + .0012 * (4 - i); s_ = np.maximum(np.maximum(z0 - Z, Z - z0 - .042 * k), np.maximum(.030 * k - Y, Y - .115 * k)); c.d = np.maximum(c.d, np.float32(s_)); c.d = np.maximum(c.d, -(h.boot.d - .001)); p = c.part(420, stuff=stuff, col=np.asarray(col) * (1 - .04 * i), slot=slot); p.edge = smooth(z0 + .030 * k, z0 + .040 * k, p.v[:, 2]); h.M.add(p, ['footL', 'toeL'] if i > 1 else 'footL', mirror=True, eps=.02)


@worn('ung', 'boots')
def ung_da(h): h.boots(.40, '6a4e34', straps=2, buckle=BRASS, cuffcol='8a765c', fur='9a8a70', grow=.020, soft=.3)


@worn('ung', 'boots')
def ung_sat(h): h.boots(.44, '2e2824', straps=0, grow=.016); greave(h, STEEL * .9, METAL, GOLD); h.band(h.boot, .20 * h.k, .008, .004, '3a2a1e', 'shinL', cen=h.J['foot'] + (h.J['shin'] - h.J['foot']) * .3, mirror=True, lift=.008)


@worn('ung', 'boots', light='9cfff0')
def ung_gio(h):
    """Light boots with a wing at each heel."""
    h.boots(.34, 'b9b2a2', straps=2, buckle=SILVER, cuffcol='5a8f8a', grow=.016); F = h.J['foot']; k = h.k
    for s in (1, -1):
        for i in range(6): h.M.add(plume(.155 - .017 * i, .0155, hexc('eef6f4'), hexc('7ad0c4'), .16, i).map(rot((0, 1, 0), PI / 2 + s * .30) @ rot((0, 0, 1), -.35 - .22 * i), F + A(s * .050, .075 - .010 * i, -.030 - .004 * i) * k), 'footL' if i > 3 else ['shinL', 'footL'], mirror=True, soft=0)
        h.M.add(gem_(F + A(s * .055, .065, -.018) * k, (s, 0, 0), .009, (1, 1, 1), .6), 'footL', mirror=True)


@worn('ung', 'boots', light='ff6a26')
def ung_vay(h):
    h.boots(.44, '3a1c16', straps=0, grow=.017); c = h.boot; greave(h, hexc('8a2a20'), SCALE, BONEC * .7, foot=False); F, N = h.J['foot'], h.J['shin']; k = h.k; [h.M.add(spike(F + (N - F) * (.30 + .22 * i) + A(0, 0, .070) * k, (0, .55, 1), .060, .0095, (0, 1, 0), .4, 8, 7, stuff=BONE, col=BONEC * .85), 'shinL', mirror=True) for i in range(4)]
    [h.M.add(spike(F + A(.006 + .020 * j, -.052, .165) * k, (.15 * j, -.25, 1), .040, .0085, (0, -1, 0), .6, 7, 6, stuff=BONE, col=BONEC), 'toeL', mirror=True) for j in (-1, 0, 1)]


@worn('ung', 'boots', light='8a6aff')
def ung_bong(h):
    """Soft boots that forget to make a sound."""
    h.boots(.42, '25232e', straps=4, buckle=hexc('6a7084'), grow=.015, soft=.5); F, N = h.J['foot'], h.J['shin']; k = h.k; c = h.boot
    for j in range(2): a = np.linspace(0, TAU * 1.25, 26) + j * PI; t = np.linspace(.12, .78, 26); m = F + (N - F) * t[:, None]; P = m + np.stack([np.sin(a), 0 * a, np.cos(a)], 1) * .12; P = c.hit(P, m - P, .003); h.M.add(light_(tube(P, .0022, 5, stuff=GLOW, glow=.55)), 'shinL', mirror=True)


# ---------------------------------------------------------------- cloaks: the same cloth on the same three chains, cut anew
WIDE = 2.95


def cloth(h, col, inner, G=None, stuff=CLOTH, thick=.006, trim=None, trimw=.03, tint=None, slot=0):
    G = h.G if G is None else G; R, C = G.shape[:2]; ang = np.pi + h.capeu; p = sheet(G, thick, np.stack([np.sin(ang), 0 * ang, np.cos(ang)], -1), (1.1, WIDE * .3), stuff=stuff, slot=slot, col=hexc(col)); N = R * C; T, U = h.capet, h.capeu; TT, UU = np.concatenate([T.ravel()] * 2), np.concatenate([U.ravel()] * 2); rim = np.concatenate([np.arange(C), np.arange(1, R) * C + C - 1, (R - 1) * C + np.arange(C - 1)[::-1], np.arange(1, R - 1)[::-1] * C, [0]]); TT, UU = np.r_[TT, TT[rim], TT[rim]], np.r_[UU, UU[rim], UU[rim]]; p.col[N:2 * N] = hexc(inner)
    if trim is not None: e = np.maximum(smooth(1 - trimw - .005, 1 - trimw, TT), smooth(.5 - trimw * .55 - .004, .5 - trimw * .55, np.abs(UU) / WIDE))[:, None]; p.col = p.col * (1 - e) + hexc(trim) * e
    if tint: tint(p, TT, UU)
    h.M.add(p, w=h.capew(TT, UU)); return G


def pin(h, r, c, p): P, N = h.on_sheet(h.G, np.array([r]), np.array([c]), .004); return P[0], N[0]
def clasp(h, parts, x=.098, both=True):
    for g in ((1, -1) if both else (0,)): q = h.coat.hit(A(g * x, h.up(1.415), .4)[None], A(0, 0, -1), .034)[0]; h.M.add(join([e.copy() for e in parts]).map(frame(unit(A(g * .35, .25, 1))), q), 'chest')


def collar(h, col, tip, n=640, L=.058, w=.0065, seed=5, rows=5):
    G = h.G; fr = np.concatenate([G[i] for i in range(rows)]); on = np.concatenate([h.on_sheet(G, np.full(G.shape[1], i / (len(G) - 1)), np.linspace(0, 1, G.shape[1]))[1] for i in range(rows)]); g = np.random.default_rng(seed); i = g.integers(0, len(fr), n); h.M.add(locks(fr[i] + g.normal(size=(n, 3)) * .006, on[i] * .7 + A(0, -.7, 0) + g.normal(size=(n, 3)) * .25, L * g.uniform(.7, 1.2, n), w, .5, 4, 5, (0, -1, 0), .5, .05, 6, col=hexc(col), tipcol=hexc(tip), vary=.22, norm=on[i], stuff=HAIR), ['chest', 'claviL', 'claviR'], eps=.05, soft=0)


def disc(col, gem=(1, 1, 1), glow=.3): return [lathe([(0, .010), (.012, .008), (.020, .003), (.023, 0), (.023, -.003), (0, -.003)], 20, stuff=METAL, col=col, edge=.3).map(rot((1, 0, 0), PI / 2)), gem_((0, 0, .007), (0, 0, 1), .009, gem, glow)]


@worn('choang', 'cloak', light='8af06a')
def choang_san(h):
    """Forest green with a hem of leaves."""
    G = cloth(h, '3f5a30', '6a6a48', trim='7a8a3e'); g = np.random.default_rng(1)
    for i in range(70): r = 1 - .020 * (i % 3) - .01; c = (i + .5) / 70 * .96 + .02; P, N = h.on_sheet(G, [r], [c], .004); h.M.add(leaf(.090 * g.uniform(.75, 1.2), .030, hexc('5f8f3a') * g.uniform(.6, 1.15)).map(frame(N[0], (g.uniform(-.4, .4), -1, 0)), P[0]), w=h.capew(np.full(2 * 6 * 3, r), np.full(36, (c - .5) * WIDE)))
    for i in range(46): c = i / 45; P, N = h.on_sheet(G, [.045 + .05 * (i % 2)], [c], .010); h.M.add(leaf(.085, .030, hexc('5f8f3a') * g.uniform(.65, 1.1)).map(frame(unit(N[0] + A(0, .4, 0)), (0, -1, 0)) @ rot((0, 0, 1), g.uniform(-.4, .4)), P[0]), 'chest')
    clasp(h, [leaf(.060, .022, hexc('c9a24a'), .3, METAL).map(rot((0, 0, 1), w), (0, -.01, 0)) for w in (-.7, 0, .7)] + [gem_((0, 0, .006), (0, 0, 1), .009, (1, 1, 1), .5)])


@worn('choang', 'cloak', light='8a6aff')
def choang_qua(h):
    """Four hundred feathers, each from another raven, none missed."""
    G = cloth(h, '1f212b', '3a3550'); g = np.random.default_rng(2); k = hexc('242734')
    for r in range(13):
        n = 30 + (r % 2)
        for j in range(n): c = (j + .5 * (r % 2) + .25) / (n + .5); t = .035 + r * .073; P, N = h.on_sheet(G, [min(t, .99)], [min(c, .995)], .006); L = .175 * g.uniform(.9, 1.15) * (1 if r > 1 else .7); q = quill(L, .030, k * g.uniform(.65, 1.15), hexc('3f4a86'), .04 * g.normal()).map(frame(unit(N[0] + A(0, .10, 0)), A(.05 * g.normal(), -1, 0)), P[0]); h.M.add(q, w=h.capew(np.clip(t + np.clip((P[0][1] - q.v[:, 1]) / 1.12, 0, 1), 0, 1), np.full(len(q.v), (c - .5) * WIDE)))
    clasp(h, disc(hexc('6a7084')) + [plume(.10, .014, k, hexc('4a5490'), .1, 3).map(rot((0, 0, 1), PI + .3 * s), (0, -.01, -.004)) for s in (-1, 1)])


@worn('choang', 'cloak', light='ffd98a')
def choang_vua(h):
    """Crimson and ermine."""
    G = cloth(h, '7a1420', 'c9a86a', trim='d9a53c', trimw=.022); g = np.random.default_rng(3); n = 700; cc = g.random(n); side = g.random(n); r = np.where(side < .55, .985, g.random(n)); cc = np.where(side < .55, cc, np.where(cc > .5, .992, .008)); P, N = h.on_sheet(G, r, cc, .003); q = locks(P, N * .8 + A(0, -.6, 0) + g.normal(size=(n, 3)) * .35, .050 * g.uniform(.7, 1.2, n), .0075, .5, 4, 5, (0, -1, 0), .5, .05, 7, col=hexc('e8e2d6'), tipcol=hexc('fffaf0'), vary=.10, norm=N, stuff=HAIR); m = len(q.v) // n; h.M.add(q, w=h.capew(np.repeat(r, m), np.repeat((cc - .5) * WIDE, m)))
    collar(h, 'e4ded2', 'fffaf2', 760, .066, .0072); 
    for r in (.30, .48, .66, .84):
        for j in range(7): c = (j + .5 + .5 * (int(r * 100) % 4 // 2)) / 7.6; P, N = h.on_sheet(G, [r], [min(c, .95)], .0045); q = star(.026, .40, 4, .003, stuff=METAL, col=GOLD).map(frame(N[0]), P[0]); h.M.add(q, w=h.capew(np.full(len(q.v), r), np.full(len(q.v), (min(c, .95) - .5) * WIDE)))
    clasp(h, disc(GOLD, hexc('b8283a'), .1))


@worn('choang', 'cloak', light='bfe0ff')
def choang_sao(h):
    """A piece of the night sky; two of its stars have gone out."""
    def night(p, T, U): t = smooth(0, 1, T)[:, None]; N = len(h.capet.ravel()); m = np.arange(len(p.v)) < N; p.col[m] = hexc('16204a') * (1 - t[m]) + hexc('4a3a86') * t[m]
    G = cloth(h, '16204a', '8a9ad0', trim='c8d4f0', trimw=.012, tint=night); g = np.random.default_rng(9)
    for i in range(110): r, c = g.uniform(.10, .97), g.uniform(.03, .97); P, N = h.on_sheet(G, [r], [c], .0045); s = .006 + .016 * g.random() ** 3; q = star(s, .28, 4, .002, stuff=GLOW, slot=5, glow=.8).map(frame(N[0]) @ rot((0, 0, 1), g.uniform(-.3, .3)), P[0]); h.M.add(q, w=h.capew(np.full(len(q.v), r), np.full(len(q.v), (c - .5) * WIDE)))
    S = [(.30, .42), (.36, .50), (.46, .47), (.56, .55), (.60, .64), (.52, .68), (.44, .60)]
    for a, b in zip(S, S[1:] + S[2:3]): t = np.linspace(0, 1, 8); r, c = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; P, N = h.on_sheet(G, r, c, .0045); q = tube(P, .0013, 4, stuff=GLOW, slot=5, glow=.4); h.M.add(q, w=h.capew(np.interp(np.arange(len(q.v)), [0, len(q.v)], [a[0], b[0]]), np.interp(np.arange(len(q.v)), [0, len(q.v)], [a[1] - .5, b[1] - .5]) * WIDE))
    for r, c in S: P, N = h.on_sheet(G, [r], [c], .006); q = star(.026, .28, 4, .003, stuff=GLOW, slot=5, glow=.9).map(frame(N[0]), P[0]); h.M.add(q, w=h.capew(np.full(len(q.v), r), np.full(len(q.v), (c - .5) * WIDE)))
    clasp(h, [crescent(.026, .006, .8, .4, stuff=METAL, col=SILVER, edge=None), gem_((0, 0, .004), (0, 0, 1), .008, (1, 1, 1), .6)])


@worn('choang', 'cloak', light='ff6a26')
def choang_lua(h):
    """It came through the fire and brought some of it along."""
    G = h.G.copy(); R, C = G.shape[:2]; g = np.random.default_rng(5); n = np.interp(np.linspace(0, 1, C), np.linspace(0, 1, 27), g.random(27)); L = G[0, :, 1] - G[-1, :, 1]; G[:, :, 1] += (.16 * n)[None] * smooth(.35, 1, h.capet)
    def burnt(p, T, U): e = T + .12 * fbm(p.v, 9) + .05 * np.interp(U / WIDE + .5, np.linspace(0, 1, 27), g.random(27)); a = smooth(.62, .92, e)[:, None]; p.col = p.col * (1 - a) + hexc('140d0b') * a; b = smooth(.975, 1.04, e); p.glow = b * .9; p.stuff[b > .55] = GLOW; p.slot[b > .55] = 5; p.col[b > .55] = 1.
    old = h.G; h.G = G; cloth(h, '4a2420', '2a1a18', G, tint=burnt)
    for i in range(46): c = (i + .5) / 46; P, N = h.on_sheet(G, [.985], [c], .002); q = light_(tube([P[0], P[0] + A(g.normal() * .012, .035, 0) + N[0] * .012, P[0] + A(g.normal() * .018, .085 * g.uniform(.6, 1.3), 0) + N[0] * .016], [.0080, .0060, .0006], 6, n=8, stuff=GLOW, glow=.8)); h.M.add(q, w=h.capew(np.full(len(q.v), .985), np.full(len(q.v), (c - .5) * WIDE)))
    collar(h, '2c2220', '5a4038', 640, .060); clasp(h, disc(hexc('5a4038'), (1, 1, 1), .8)); h.G = old


# ---------------------------------------------------------------- shields: the fist at the origin, face to +z
def boss(r, col, z=.02, rim=None): return [lathe([(0, r * .8), (r * .45, r * .70), (r * .82, r * .32), (r, 0), (r * 1.25, -r * .02), (r * 1.25, -r * .12), (0, -r * .12)], 24, stuff=METAL, col=col, edge=.2).map(rot((1, 0, 0), PI / 2), (0, 0, z))] + [ball((np.cos(a) * r * 1.13, np.sin(a) * r * 1.13, z), r * .08, 6, stuff=METAL, col=rim if rim is not None else col) for a in np.arange(8) / 8 * TAU]
def bowed(p, k): p.v[:, 2] -= k * (p.v[:, 0] ** 2 + .5 * p.v[:, 1] ** 2); p.n = unit(p.n + np.column_stack([2 * k * p.v[:, 0], k * p.v[:, 1], 0 * p.v[:, 0]]) * p.n[:, 2:]); return p
def straps(z=-.03): return [tube([[-.055, y, z + .02], [-.05, y, z - .035], [.0, y, z - .058], [.05, y, z - .035], [.055, y, z + .02]], np.tile([.0035, .016], (14, 1)), 7, n=14, ref=A(0, 0, 1), stuff=LEATHER, col=hexc('4a3020')) for y in (.05, -.09)]


@loose(slot='khien', turn=.45)
def khien_go():
    """Oak boards and an iron rim."""
    o = []; r = .27; g = np.random.default_rng(1)
    for i in range(7): x0, x1 = -r + i * 2 * r / 7 + .0015, -r + (i + 1) * 2 * r / 7 - .0015; f = lambda x: np.sqrt(max(r * r - x * x, 0)) - .002; xs = np.linspace(x0, x1, 5); P = np.array([(x, f(x)) for x in xs] + [(x, -f(x)) for x in xs[::-1]]); q = slab(P, .020, .003, stuff=WOOD, col=hexc('7a5836') * g.uniform(.8, 1.15)); q.uv = q.v[:, [1, 0]].copy(); o.append(q)
    a = np.arange(60) / 60 * TAU; ri = tube(np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a], 1), np.tile([.009, .017], (60, 1)), 8, ref=np.stack([np.cos(a), np.sin(a), 0 * a], 1), closed=True, shape=SQ, stuff=METAL, col=IRON, edge=.4); bars = [box((0, y, .012), (2 * np.sqrt(r * r - y * y), .030, .006), bevel=.002, stuff=METAL, col=IRON) for y in (.13, -.13)]
    return [bowed(join(o + [ri] + bars), .35)] + boss(.060, STEEL * .9, .012) + straps()


@loose(slot='khien', turn=.45)
def khien_diem():
    """A knight's long shield, blue, with the bell of the citadel."""
    P = round_([(0, .33), (-.12, .33), (-.21, .30), (-.21, .30), (-.215, .10), (-.15, -.16), (0, -.42), (0, -.42), (.15, -.16), (.215, .10), (.21, .30), (.21, .30), (.12, .33)], 90); f = plate(P, .024, .6, .0045, stuff=METAL, col=hexc('2f4a78'), tris=3600); n = len(P); rim = tube(np.column_stack([P, 0 * P[:, 0]]), np.tile([.010, .014], (n, 1)), 8, ref=np.column_stack([P, 0 * P[:, 0]]), closed=True, shape=SQ, stuff=METAL, col=GOLD, edge=.4)
    bell = plate(round_([(-.020, .13), (-.045, .10), (-.055, .02), (-.075, -.05), (-.095, -.075), (-.095, -.075), (.095, -.075), (.095, -.075), (.075, -.05), (.055, .02), (.045, .10), (.020, .13)], 60) + A(0, .06), .012, .9, .003, stuff=METAL, col=GOLD, tris=900).map(None, (0, 0, .013)); clap = ball((0, -.030, .014), .016, 10, stuff=METAL, col=GOLD); marks_ = [box(((i % 5 - 2) * .030, -.12 - .055 * (i // 5), .013), (.007, .040, .005), rot((0, 0, 1), .1), .0015, stuff=METAL, col=GOLD) for i in range(8)]; return [bowed(join([f, rim, bell, clap] + marks_), .75)] + straps()


@loose(slot='khien', turn=.45, light='ffb050')
def khien_gach():
    """A piece of the rampart one man can carry."""
    st = hexc('a59a88'); o = [slab(np.array([(-.20, -.36), (-.20, .32), (.20, .32), (.20, -.36)]), .026, .004, stuff=STONE, col=hexc('5a5348'))]; g = np.random.default_rng(2)
    for r in range(9):
        for i in range(-1, 3): x = i * .13 - .065 + .065 * (r % 2); a, b = max(x + .003, -.197), min(x + .127, .197); 
        for i in range(-2, 3):
            x = i * .13 - .065 + .065 * (r % 2); a, b = max(x + .003, -.197), min(x + .127, .197)
            if b - a > .02: q = box(((a + b) / 2, -.325 + r * .072, .020 + g.uniform(-.002, .003)), (b - a, .066, .018), bevel=.005, stuff=STONE, col=st * g.uniform(.6, .95)); q.stuff[:] = BONE; o.append(q)
    o += [box(((i - 1.5) * .108, .345, .004), (.070, .060, .046), bevel=.006, stuff=BONE, col=st * (.7 + .06 * (i % 2))) for i in range(4)] + [tube([[x, -.37, .012], [x, .33, .012]], .012, 8, stuff=METAL, col=IRON) for x in (-.202, .202)] + [rune(-.0, .16, 3, .032), light_(tube([[0, .16, .030], [-.05, .10, .030], [0, .04, .030]], .004, 5, stuff=GLOW, glow=.0))][:1]; return [bowed(join(o), .9)] + straps()


@loose(slot='khien', turn=.45, light='ff6a26')
def khien_rong():
    """One scale of a very big dragon."""
    P = round_([(0, .34), (-.16, .27), (-.235, .10), (-.20, -.10), (-.10, -.27), (0, -.38), (0, -.38), (.10, -.27), (.20, -.10), (.235, .10), (.16, .27)], 90); f = plate(P, .034, .5, .0045, stuff=SCALE, col=hexc('8a2a20'), tris=4200, sharp=.04); f.v[:, 2] += .035 * np.exp(-np.abs(f.v[:, 0]) / .05) * smooth(-.38, 0, f.v[:, 1]) * (f.n[:, 2] > -.2); o = [f] + [spike((s * (.215 - .035 * i), .12 - .11 * i, 0), (s, -.15 - .2 * i, .15), .10 - .012 * i, .014, (0, -1, 0), .3, 8, 7, stuff=BONE, col=BONEC * .8) for s in (1, -1) for i in range(4)] + [spike((0, .10 - .11 * i, .045), (0, .3, 1), .055, .012, (0, 1, 0), .4, 8, 7, stuff=BONE, col=BONEC * .85) for i in range(3)]
    return [bowed(join(o), .8), crack((-.02, .22), (-.15, -.06), (.022, .018), .007, 2, .07).map(None, (0, 0, -.004)), crack((.02, .22), (.14, -.10), (.022, .018), .007, 5, .07).map(None, (0, 0, -.004)), gem_((0, .20, .050), (0, .2, 1), .024, (1, 1, 1), .6)] + straps()


@loose(slot='khien', turn=.45, light='cdd8ff')
def khien_trang():
    """A mirror of the full moon."""
    a = np.arange(70) / 70 * TAU; r = .25; o = [lathe([(0, .030), (.10, .026), (.19, .014), (.225, .006), (.225, .012), (.235, .016), (.25, .012), (.255, 0), (.25, -.012), (0, -.012)], 60, stuff=METAL, col=SILVER, edge=.05).map(rot((1, 0, 0), PI / 2)), crescent(.155, .012, .55, .42, stuff=METAL, col=GOLD, edge=None).map(rot((0, 0, 1), .5), (0, 0, .026))] + [light_(star(.030 if i % 2 == 0 else .018, .3, 4, .005, stuff=GLOW, glow=.7).map(None, (np.cos(q) * .19, np.sin(q) * .19, .019))) for i, q in enumerate(np.linspace(.0, 2.4, 6) + 1.1)] + [gem_((0, 0, .030), (0, 0, 1), .026, (1, 1, 1), .5)]
    return o + [plate(np.array([(-.016, 0), (0, .060 if i % 2 == 0 else .035), (.016, 0)]), .010, .9, .003, stuff=METAL, col=SILVER, tris=220).map(rot((0, 0, 1), i / 16 * TAU), (-np.sin(i / 16 * TAU) * .25, np.cos(i / 16 * TAU) * .25, 0)) for i in range(16)] + straps()


@loose(slot='khien', turn=.45, light='49e8b0')
def khien_oc():
    """The shell of the lake's oldest clam."""
    n, m = 60, 16; a = np.linspace(-1.75, 1.75, n); t = np.linspace(.04, 1, m); T, Q = np.meshgrid(t, a, indexing='ij'); rib = np.cos(Q * 22); R = .43 * T * (1 - .16 * (np.abs(Q) / 1.75) ** 2) * (1 + .020 * rib * T); G = np.stack([np.sin(Q) * R * .88, .21 - np.cos(Q) * R, .085 * np.sin(T * PI * .62) + .0075 * rib * T - .07 * T ** 3], -1); p = sheet(G, .012, (0, 0, 1), (.5, .5), stuff=BONE, col=hexc('5fae98')); N = n * m; tt = np.concatenate([T.ravel()] * 2 + [np.ones(len(p.v) - 2 * N)]); b = .5 + .5 * np.sin(tt * 34); p.col = p.col * (.62 + .5 * b)[:, None] + hexc('e8d8c0') * (.22 * smooth(.6, 1, tt))[:, None]; p.edge = smooth(.96, 1, tt)
    return [p, ball((0, .19, .050), .038, 16, stuff=METAL, col=hexc('4f8a7c'))] + [gem_((0, .19, .084), (0, 0, 1), .018, (1, 1, 1), .5)] + [light_(ball((np.sin(q) * .30, .21 - np.cos(q) * .345, .055), .010, 8, stuff=STONE, glow=.3)) for q in np.linspace(-1.2, 1.2, 7)] + straps(-.02)


# ---------------------------------------------------------------- charms: hung from the origin, face to +z
def hang(L=.05, col=hexc('5a3c26')): a = np.arange(16) / 16 * TAU; return [tube(np.stack([np.cos(a) * .012, .012 + np.sin(a) * .016, 0 * a], 1), .0024, 6, closed=True, stuff=LEATHER, col=col)]


@loose('8af06a', slot='phu')
def phu_la(): return hang() + [join([leaf(.105, .040, hexc('6fae48'), .25, slot=0), light_(tube([[0, .004, .003], [0, .05, .010], [0, .10, .024]], [.0022, .0018, .0006], 5, n=10, stuff=GLOW, glow=.7))] + [light_(tube([[0, .02 + .018 * i, .004 + .003 * i], [s * .022, .040 + .018 * i, .009 + .004 * i]], [.0014, .0005], 4, stuff=GLOW, glow=.6)) for i in range(3) for s in (1, -1)]).map(rot((0, 0, 1), PI), (0, 0, 0)), ball((0, -.002, .003), .008, stuff=METAL, col=GOLD)]


@loose('6fd8c4', slot='phu')
def phu_den(): c = A(0, -.060, 0); return hang() + [lathe([(0, .050), (.006, .046), (.014, .038), (.032, .028), (.034, .024), (.030, .022)], 6, stuff=METAL, col=hexc('6a5a3a'), edge=.3).map(None, c), lathe([(0, -.048), (.020, -.046), (.034, -.038), (.034, -.030), (.030, -.028)], 6, stuff=METAL, col=hexc('6a5a3a'), edge=.3).map(None, c), light_(ball(c - A(0, .004, 0), .015, 12, 1.3, stuff=GLOW, glow=.6))] + [tube([c + A(np.cos(q) * .029, -.030, np.sin(q) * .029), c + A(np.cos(q) * .029, .024, np.sin(q) * .029)], .0024, 5, stuff=METAL, col=hexc('6a5a3a')) for q in np.arange(6) / 6 * TAU]


@loose('ffb050', slot='phu')
def phu_gach(): st = hexc('a59a88'); return hang() + [join([slab(np.array([(-.036, .036), (-.036, -.02), (0, -.056), (.036, -.02), (.036, .036)]), .014, .003, stuff=BONE, col=st * .6)] + [box((x, y, .008), (w, .013, .007), bevel=.002, stuff=BONE, col=st * q) for x, y, w, q in ((-.018, .026, .032, .8), (.018, .026, .030, .9), (0, .010, .034, .85), (-.027, .010, .014, .7), (.027, .010, .014, .75), (-.014, -.006, .026, .9), (.016, -.006, .028, .78), (0, -.022, .034, .84))] + [box((x, .043, 0), (.014, .014, .016), bevel=.002, stuff=BONE, col=st * .8) for x in (-.028, 0, .028)]).map(None, (0, -.050, 0)), rune(-.048, .03, 3, .0125)]


@loose('49e8b0', slot='phu')
def phu_oc():
    a = np.linspace(0, TAU * 3.2, 80); r = .034 * np.exp(-a * .105); P = np.stack([np.cos(a) * r * .95, -.040 - .052 * (1 - np.exp(-a * .12)) + 0 * a + .012, np.sin(a) * r], 1); P = P * A(.72, 1, .72); P[:, 1] = -.030 - .085 * (1 - (r / r[0]) ** .8); return hang() + [tube(P, r * .50 + .001, 10, stuff=BONE, col=hexc('d8b89a')).tint(lambda v, c: c * (.75 + .35 * np.sin(v[:, 1:2] * 420))), light_(ball((.026, -.028, .014), .0075, 8, stuff=STONE, glow=.4)), ball((0, -.004, 0), .008, stuff=METAL, col=hexc('5f9a88'))]


@loose('ff5068', slot='phu')
def phu_an(): return hang() + [lathe([(0, .0), (.008, -.002), (.011, -.012), (.007, -.022), (.009, -.036), (.022, -.044), (.026, -.050), (.026, -.066), (0, -.066)], 18, stuff=METAL, col=GOLD, edge=.3), lathe([(0, -.074), (.020, -.074), (.0245, -.070), (.0245, -.066), (0, -.066)], 18, stuff=STONE, col=hexc('b01c24')), light_(tube([[0, -.0665, .0268], [0, -.0505, .0268]], .0022, 5, stuff=GLOW, glow=.7)), light_(tube([[-.007, -.056, .0262], [.007, -.056, .0262]], .0022, 5, stuff=GLOW, glow=.7)), tassel((0, -.074, 0), .055, hexc('9a1c22'), 16, 2, .0034)]


@loose('7fe0ff', slot='phu')
def phu_hong():
    """A rose shut in ice."""
    c = A(0, -.040, 0); o = hang(); g = np.random.default_rng(1)
    for i in range(18): a = i * 2.4; r = .003 + .0011 * i; o.append(leaf(.018 + .0009 * i, .010 + .0005 * i, hexc('c8203a') * g.uniform(.7, 1.15), .8).map(frame(unit(A(np.cos(a), .55 - .02 * i, np.sin(a))), (np.cos(a) * .5, 1, np.sin(a) * .5)), c + A(np.cos(a) * r, -.004 - .0012 * i, np.sin(a) * r)))
    o += [tube([c - A(0, .010, 0), c - A(.003, .045, 0), c - A(0, .072, 0)], .0030, 6, n=8, stuff=WOOD, col=hexc('3f6a34'))]
    return o + [crystal((np.cos(a) * .012, -.112, np.sin(a) * .012), (np.cos(a) * .42, 1, np.sin(a) * .42), .062 + .022 * (i % 2), .0125, 6, i, stuff=STONE, col=hexc('7cc4ee'), glow=.03) for i, a in enumerate(np.arange(8) / 8 * TAU)] + [ball((0, -.110, 0), .016, 12, .6, stuff=METAL, col=SILVER)] + [tube([[s * .010, -.004, 0], [s * .034, -.045, 0], [s * .012, -.108, 0]], .0022, 6, n=12, stuff=METAL, col=SILVER) for s in (1, -1)]


@loose('c98aff', slot='phu')
def phu_gang():
    """A smith's glove no bigger than a thumb."""
    q = hexc('8a5a34'); c = Clay((-.06, -.13, -.05), (.06, .01, .05), .0022); c.cone((0, -.014, 0), (0, -.052, 0), .027, .018, .006); c.block((0, -.072, 0), (.019, .018, .008), .008, .010); [c.cone((x, -.086, 0), (x * 1.25, -.112 + .006 * abs(i - 1.5), 0), .0062, .0050, .003) for i, x in enumerate((-.0155, -.005, .0055, .0155))]; c.cone((.018, -.062, .004), (.036, -.082, .008), .0072, .0055, .006); return hang() + [c.part(2200, stuff=LEATHER, col=q)] + [ring_(-.018, .0265, .010, COPPER), light_(zig((-.010, -.058, .0105), (.010, -.090, .0100), .0020, 2, 6, .10, glow=.9)), light_(ball((0, -.066, .0110), .0048, 8, stuff=GLOW, glow=1.))]


@loose('8a6aff', slot='phu')
def phu_tram():
    """A hairpin with a raven's head."""
    k = hexc('3a3e4c'); c = Clay((-.05, -.06, -.03), (.06, .02, .03), .002); c.ball((0, -.018, 0), (.017, .018, .013), 0); c.cone((.010, -.018, 0), (.040, -.030, 0), .0085, .0016, .010); return [tube([[0, -.030, 0], [-.004, -.09, 0], [0, -.165, 0]], [.0045, .0036, .0008], 8, n=14, stuff=METAL, col=SILVER), c.part(1500, stuff=METAL, col=k)] + [light_(ball((.008, -.013, s * .0115), .0034, 8, stuff=GLOW, glow=1.)) for s in (1, -1)] + [plume(.060 - .008 * i, .009, k, hexc('4a5490'), .1, i).map(rot((0, 0, 1), 1.9 + .35 * i), (-.010, -.016 - .003 * i, .001 * i)) for i in range(4)] + [gem_((-.002, -.040, .004), (0, 0, 1), .006, (1, 1, 1), .5)]


@loose('ff7a30', slot='phu')
def phu_trung():
    e = lathe([(.037 * np.sin(q) * (1 - .16 * np.cos(q)), -.058 + .047 * -np.cos(q) * -1) for q in np.linspace(PI, 0, 18)], 26, stuff=BONE, col=hexc('d86a3a')); e.tint(lambda v, c: c * (.6 + .75 * fbm(v, 42))[:, None]); g = np.random.default_rng(3); o = []
    for i in range(6): a = i * 1.05; n = 8; q = np.linspace(.5, 2.6, n); w = a + np.cumsum(g.normal(size=n)) * .16; o.append(light_(tube(np.stack([.0378 * np.sin(q) * (1 - .16 * np.cos(q)) * np.cos(w), -.058 + .0475 * np.cos(q), .0378 * np.sin(q) * (1 - .16 * np.cos(q)) * np.sin(w)], 1), .0014, 4, stuff=GLOW, glow=.9)))
    return hang() + [e] + o + [spike((np.cos(a) * .014, -.108, np.sin(a) * .014), (np.cos(a), .75, np.sin(a)), .060, .0045, (-np.cos(a), .5, -np.sin(a)), .4, 8, 6, stuff=METAL, col=GOLD) for a in np.arange(5) / 5 * TAU] + [ball((0, -.006, 0), .008, stuff=METAL, col=GOLD)]


@loose('fff0c0', slot='phu')
def phu_vuong():
    """A crown broken in half."""
    a = np.linspace(-2.2, 1.6, 34); r = .040; o = [tube(np.stack([np.sin(a) * r, -.070 + 0 * a, np.cos(a) * r], 1), np.tile([.0035, .010], (34, 1)), 7, ref=np.stack([np.sin(a), 0 * a, np.cos(a)], 1), shape=SQ, stuff=METAL, col=GOLD, edge=.4)]
    for i, q in enumerate(np.linspace(-2.0, 1.4, 7)): L = .040 if i != 5 else .014; o += [plate(np.array([(-.011, 0), (-.012, .014), (0, L), (.012, .014), (.011, 0)]), .006, .9, .0020, stuff=METAL, col=GOLD, tris=220).map(frame((np.sin(q), 0, np.cos(q))), (np.sin(q) * r, -.064, np.cos(q) * r)), gem_((np.sin(q) * .043, -.070, np.cos(q) * .043), (np.sin(q), 0, np.cos(q)), .0048, (1, 1, 1) if i % 2 else hexc('b8283a'), .4 if i % 2 else .05)] + ([ball((np.sin(q) * r, -.062 + L, np.cos(q) * r), .0036, 8, stuff=METAL, col=GOLD)] if i != 5 else [])
    return hang() + [tube([[0, -.002, 0], [np.sin(q) * .02, -.03, np.cos(q) * .02], [np.sin(q) * r, -.060, np.cos(q) * r]], .0014, 5, n=8, stuff=METAL, col=GOLD) for q in (-1.8, -.3, 1.2)] + o


@loose('dfe8ff', slot='phu')
def phu_trang(): a = np.arange(40) / 40 * TAU; return [tube(np.stack([np.cos(a) * .026, -.062 + np.sin(a) * .026, 0 * a], 1), np.tile([.0048, .0064], (40, 1)), 9, ref=np.stack([np.cos(a), np.sin(a), 0 * a], 1), closed=True, stuff=METAL, col=SILVER, edge=.2), crescent(.017, .006, .8, .42, stuff=METAL, col=SILVER, edge=None).map(None, (0, -.026, .0)), gem_((0, -.027, .002), (0, 0, 1), .0078, (1, 1, 1), .7)] + hang()


@loose('ffb8a0', slot='phu')
def phu_nanh():
    """Teeth of a wolf that would not go home."""
    a = np.linspace(-2.3, 2.3, 40); P = np.stack([np.sin(a) * .060, -.050 - np.cos(a) * .060, .004 * np.sin(a * 3)], 1); o = [tube(P, .0024, 6, stuff=LEATHER, col=hexc('3a2618'))]; g = np.random.default_rng(2)
    for i, q in enumerate(np.linspace(-1.25, 1.25, 9)): c = A(np.sin(q) * .060, -.050 - np.cos(q) * .060, 0); L = .046 - .010 * abs(q); o += [spike(c, (np.sin(q) * .8, -1, 0), L, .0075, (0, 0, -1), .25, 9, 7, stuff=BONE, col=BONEC * g.uniform(.85, 1.05)), ring_(0, .0070, .007, BRASS).map(None, c)]
    return o + [ball((np.sin(q) * .060, -.050 - np.cos(q) * .060, 0), .0055, 8, stuff=STONE, col=hexc('8f1f1b')) for q in np.linspace(-1.40, 1.40, 10)]


@loose('ffd98a', slot='phu')
def phu_nhat(): return hang() + [join([lathe([(0, .008), (.016, .007), (.023, .002), (.023, -.003), (0, -.003)], 26, stuff=METAL, col=GOLD, edge=.3).map(rot((1, 0, 0), PI / 2)), gem_((0, 0, .005), (0, 0, 1), .012, (1, 1, 1), .7)] + [plate(np.array([(-.0055, .022), (0, .044 if i % 2 == 0 else .034), (.0055, .022)]), .005, .9, .0018, stuff=METAL, col=GOLD, tris=160).map(rot((0, 0, 1), i / 12 * TAU)) for i in range(12)]).map(None, (0, -.046, 0))]


@loose('8af06a', slot='phu')
def phu_go():
    """A doll carved by a child of the village."""
    w = hexc('9a7850'); return hang() + [lathe([(0, -.002), (.012, -.006), (.016, -.018), (.012, -.030), (.010, -.034), (.018, -.042), (.021, -.060), (.024, -.090), (.020, -.094), (0, -.094)], 16, stuff=WOOD, col=w, edge=.1), ring_(-.034, .011, .008, RED, stuff=CLOTH), rune(-.066, .020, 6, .0215)] + [light_(ball((s * .0055, -.016, .0150), .0021, 6, stuff=GLOW, glow=.8)) for s in (1, -1)] + [tube([[s * .016, -.044, 0], [s * .028, -.058, .004], [s * .024, -.070, .012]], [.005, .0045, .004], 7, n=8, stuff=WOOD, col=w * .9) for s in (1, -1)]


# ---------------------------------------------------------------- finds: they stand on the ground at y = 0
def flask(r, H, col, cork='7a5a3a', neck=.35, fill=.72):
    p = lathe([(0, .002)] + curve([(r * .70, .002), (r * .92, r * .22), (r, r * .72), (r * .86, r * 1.35), (r * .44, r * 1.85), (r * neck, r * 2.08)], 22)[:].tolist() + [(r * neck, H * .86), (r * neck * 1.35, H * .88), (r * neck * 1.35, H * .92), (r * neck, H * .93)], 24, stuff=STONE, slot=5, col=(1, 1, 1), glow=0.); lit = smooth(H * fill, H * fill * .92, p.v[:, 1]); p.glow = .045 * lit; p.col = p.col * (.30 + .50 * lit)[:, None]; return [p, lathe([(r * neck * .9, H * .90), (r * neck * .95, H), (0, H + .002)], 12, stuff=WOOD, col=hexc(cork))]


@loose('ff3a34')
def thuoc_mau(): return flask(.052, .150, 0) + [wrap(.108, .122, .018, hexc('a48f68'), .005, .003, stuff=CLOTH), tassel((.018, .112, .006), .055, RED, 10, 3), leaf(.040, .015, hexc('5f8f3a')).map(rot((0, 0, 1), -2.2), (.012, .116, .016))]
@loose('ff4a6a')
def thuoc_lon(): return flask(.078, .215, 0) + [ring_(.155, .028, .012, GOLD), ring_(.062, .0785, .010, GOLD)] + [tube([[np.cos(a) * .080, .062, np.sin(a) * .080], [np.cos(a) * .070, .108, np.sin(a) * .070], [np.cos(a) * .030, .152, np.sin(a) * .030]], .0036, 6, n=10, stuff=METAL, col=GOLD) for a in np.arange(4) / 4 * TAU + .4] + [gem_((0, .062, .082), (0, 0, 1), .010, (1, 1, 1), .4)]
@loose('4fb6ff')
def thuoc_xanh(): return flask(.044, .175, 0, '4a4038', .30, .70) + [wrap(.120, .134, .0135, hexc('5a6a8a'), .005, .003, stuff=CLOTH), star(.018, .35, 4, .004, stuff=METAL, col=SILVER).map(None, (0, .040, .044))]
@loose('9cff38')
def thuoc_giai(): return flask(.048, .140, 0, '5a4a2a', .40, .66) + [wrap(.100, .112, .020, hexc('6a7a3a'), .005, .003, stuff=CLOTH)] + [leaf(.050, .017, hexc('6a9a3a')).map(rot((0, 1, 0), a) @ rot((1, 0, 0), 1.0), (0, .108, 0)) for a in (0, 1.6, 3.4)]


@loose('8af06a')
def thao_duoc():
    g = np.random.default_rng(4); o = []
    for i in range(15): a = i * 2.4; t = .35 + .5 * (i / 15); d = A(np.cos(a) * t, 1.1 - t * .7, np.sin(a) * t); o.append(leaf(.13 * g.uniform(.7, 1.15), .026, hexc('4f8a3a') * g.uniform(.75, 1.2), .6).map(frame(unit(A(-d[0], .8, -d[2]) if False else A(d[0] * .0 - np.cos(a), 1.2, -np.sin(a))), unit(d)), (0, .008, 0)))
    for i in range(5): a = i * 1.3; P = A(np.cos(a) * .040, .115 + .02 * (i % 3), np.sin(a) * .040); o += [tube([[0, .005, 0], P * [.5, .6, .5], P], [.003, .0024, .0018], 6, n=8, stuff=WOOD, col=hexc('5f8a3a'))] + [leaf(.018, .008, hexc('f0ead8')).map(frame((np.cos(b) * .4, 1, np.sin(b) * .4), (np.cos(b), .35, np.sin(b))), P) for b in np.arange(5) / 5 * TAU] + [light_(ball(P + A(0, .004, 0), .0052, 8, stuff=GLOW, glow=.7))]
    return o + [wrap(.018, .034, .012, hexc('a48f68'), .005, .003, stuff=CLOTH)]


@loose('ffb8f0')
def nam_dem():
    """Night mushrooms."""
    o = []; g = np.random.default_rng(6)
    for x, z, H, r in ((0, 0, .105, .050), (.055, .025, .070, .034), (-.050, .030, .055, .028), (.010, -.050, .062, .030)): o += [tube([[x * .7, 0, z * .7], [x * .9, H * .5, z * .9], [x, H, z]], [.012, .009, .010], 9, n=8, stuff=BONE, col=hexc('d8cdb8')), lathe([(0, r * .75), (r * .5, r * .66), (r * .88, r * .30), (r, 0), (r * .9, -r * .06), (r * .3, r * .10), (0, r * .10)], 20, stuff=HIDE, col=hexc('5a4a86')).map(None, (x, H, z))] + [light_(ball((x + np.cos(a) * r * q * .9, H + r * .75 * np.sqrt(max(1 - q * q, 0)) * .95, z + np.sin(a) * r * q * .9), r * .10, 8, .6, stuff=GLOW, glow=.9)) for a, q in zip(g.uniform(0, 6.28, 7), g.uniform(.1, .85, 7))]
    return o


@loose('ffe08a')
def da_kinh(): return [crystal((0, .0, 0), (.05, 1, 0), .15, .034, 6, 2, stuff=STONE, slot=5, col=(.8, .8, .8), glow=.07), crystal((.028, 0, .010), (.55, 1, .2), .085, .020, 6, 3, stuff=STONE, slot=5, col=(.8, .8, .8), glow=.07), crystal((-.026, 0, -.004), (-.5, 1, .1), .095, .021, 6, 4, stuff=STONE, slot=5, col=(.8, .8, .8), glow=.07), crystal((0, 0, -.028), (.1, 1, -.6), .07, .017, 5, 5, stuff=STONE, slot=5, col=(.8, .8, .8), glow=.07)]


@loose('ffd98a')
def manh_chuong():
    """A shard of the great bell, one golden name-stroke in it."""
    n, m = 12, 16; T, Q = np.meshgrid(np.linspace(0, 1, n), np.linspace(-.62, .62, m), indexing='ij'); g = np.random.default_rng(5); e = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, 7), g.uniform(-.018, .018, 7)); R = .105 + .055 * (1 - T) ** 3; G = np.stack([np.sin(Q) * R, .012 + T * (.135 + e[None] * 1.4), np.cos(Q) * R - .10], -1); G[..., 0] += (np.interp(T, np.linspace(0, 1, 6), g.uniform(-.014, .014, 6))) * np.sign(Q) * smooth(.45, .62, np.abs(Q)); p = sheet(G, .016, (0, 0, 1), (.2, .2), stuff=METAL, col=hexc('b8893e')); p.edge[:] = 0; p.edge[2 * n * m:] = 1; return [p.tint(lambda v, c: c * (.7 + .6 * fbm(v, 22))[:, None]), light_(tube([[-.018, .125, .0150], [-.004, .085, .0190], [-.016, .070, .0190], [.006, .035, .0290]], [.0030, .0042, .0040, .0016], 6, n=12, stuff=GLOW, glow=.9)), light_(tube([[.020, .112, .0140], [.016, .070, .0180]], [.0026, .0012], 5, stuff=GLOW, glow=.8))]


@loose('8fc8ff')
def quang_sao():
    c = Clay((-.09, -.02, -.09), (.09, .13, .09), .0035); c.ball((0, .045, 0), (.055, .046, .050), 0); c.ball((.030, .035, .022), .034, .012); c.ball((-.032, .032, -.010), .032, .012); c.bend(lambda p: .020 * (noise(p, 34) - .5) + .010 * (noise(p + 3, 80) - .5)); c.d = np.maximum(c.d, np.float32(-c.ax[1][None, :, None])); return [c.part(2400, stuff=BONE, col=hexc('3c4458'))] + [crystal(A(*p), d, L, w, 6, i, stuff=STONE, slot=5, col=(1, 1, 1), glow=.40) for i, (p, d, L, w) in enumerate((((.005, .070, .015), (.15, 1, .3), .060, .013), ((-.030, .050, .020), (-.6, .8, .7), .045, .010), ((.040, .045, .010), (.9, .7, .3), .042, .010), ((.010, .050, -.030), (.2, .8, -.9), .040, .009), ((-.035, .045, -.022), (-.9, .6, -.4), .034, .008)))]


@loose('ffd98a')
def chuong_tay():
    """The bell he rings when he carries no shaft to strike the ground with: the fist is on the grip, the mouth hangs below."""
    return [tube([[0, -.050, 0], [0, 0, 0], [0, .052, 0]], .0125, 12, n=14, stuff=WOOD, col=hexc('6a4630')), ball((0, .062, 0), .0155, 14, stuff=METAL, col=BRASS), lathe([(.012, -.046), (.018, -.052), (.012, -.060)], 16, stuff=METAL, col=BRASS), lathe([(0, -.058), (.022, -.060), (.034, -.070), (.040, -.092), (.045, -.125), (.058, -.158), (.076, -.176), (.076, -.182), (.068, -.180), (.050, -.158), (.036, -.120), (.030, -.080), (0, -.072)], 34, stuff=METAL, col=GOLD, edge=.12), lathe([(.0445, -.118), (.0480, -.121), (.0455, -.126)], 34, stuff=METAL, col=BRASS), ball((.010, -.176, 0), .014, 12, stuff=METAL, col=IRON), light_(rune(-.140, .040, 3, .058))]


@loose('ffd24a')
def tui_vang():
    c = Clay((-.09, -.01, -.09), (.09, .16, .09), .0035); c.ball((0, .048, 0), (.060, .050, .056), 0); c.cone((0, .075, 0), (0, .112, 0), .040, .018, .015); c.cone((0, .112, 0), (0, .140, 0), .018, .032, .008); c.bend(lambda p: -.006 * np.abs(np.sin(np.arctan2(p[:, 0], p[:, 2]) * 5)) * smooth(.05, .12, p[:, 1])); c.d = np.maximum(c.d, np.float32(-c.ax[1][None, :, None])); o = [c.part(2600, stuff=LEATHER, col=hexc('7a5434')), wrap(.106, .116, .019, hexc('c8a860'), .005, .0034, stuff=CLOTH)]; g = np.random.default_rng(2); return o + [coin().map(rot((g.uniform(-1, 1), 0, g.uniform(-1, 1)), g.uniform(0, .5)) @ rot((0, 1, 0), g.uniform(0, 6)), (np.cos(a) * r, y, np.sin(a) * r)) for a, r, y in ((.3, .072, .004), (.9, .086, .004), (1.4, .070, .009), (5.6, .080, .004), (2.2, .078, .004), (.6, .080, .010))]


def coin(): return lathe([(0, .0022), (.0125, .0022), (.0140, .0030), (.0160, .0030), (.0168, .0018), (.0168, -.0018), (.0160, -.0030), (0, -.0030)], 20, stuff=METAL, col=hexc('f0c04a'), edge=.35)


@loose('ffd24a')
def dong_vang(): g = np.random.default_rng(4); return [coin().map(rot((g.uniform(-1, 1), 0, g.uniform(-1, 1)), g.uniform(0, .45)), (np.cos(a) * r, .003 + .0065 * l, np.sin(a) * r)) for l in range(5) for a, r in [(g.uniform(0, 6.28), .050 * (1 - l / 5.5) * g.uniform(.3, 1)) for _ in range(9 - l)]]


@loose('ffd98a')
def chia_khoa(): a = np.arange(30) / 30 * TAU; return [join([tube(np.stack([np.cos(a) * .026, .150 + np.sin(a) * .026, 0 * a], 1), .0052, 8, closed=True, stuff=METAL, col=BRASS, edge=.3), tube([[0, .126, 0], [0, .010, 0]], .0052, 9, stuff=METAL, col=BRASS), ring_(.116, .0055, .010, BRASS), ring_(.100, .0055, .006, BRASS), box((.013, .024, 0), (.024, .010, .006), bevel=.0015, stuff=METAL, col=BRASS), box((.011, .042, 0), (.020, .009, .006), bevel=.0015, stuff=METAL, col=BRASS), box((.022, .030, 0), (.006, .016, .006), bevel=.0015, stuff=METAL, col=BRASS), gem_((0, .150, 0), (0, 0, 1), .012, (1, 1, 1), .5)]), tassel((0, .172, 0), .06, RED, 10, 2)]


@loose('ffe0b0')
def cuon_giay(): a = np.linspace(0, TAU * 2.4, 40); r = .010 + .0016 * a; G = np.stack([np.stack([np.cos(a) * r, .022 + np.sin(a) * r, np.full(40, z)], 1) for z in np.linspace(-.085, .085, 5)], 1); return [sheet(G, .0012, (0, 1, 0), stuff=CLOTH, col=hexc('dcc99a')), ring_(0, .0265, .014, RED, stuff=CLOTH).map(rot((1, 0, 0), PI / 2), (0, .022, 0)), lathe([(0, .006), (.010, .005), (.012, 0), (.012, -.002)], 14, stuff=STONE, col=hexc('a81c24')).map(None, (0, .049, 0))] + [ball((0, .022, z), .011, 10, stuff=WOOD, col=hexc('5a3a22')) for z in (-.092, .092)]


# ---- chests: a box and a lid of its own (the hinge at its origin)
def chest(W, H, D, wood, metal, lock, bands=3, gems=None, planks=4, stuff=WOOD):
    g = np.random.default_rng(int(W * 1000)); o = [box((0, H * .5, 0), (W - .02, H - .02, D - .02), bevel=.004, stuff=stuff, col=wood * .5)]
    for i in range(planks):
        y = H * (i + .5) / planks
        for s in (1, -1): q = box((0, y, s * D / 2), (W, H / planks - .004, .022), bevel=.004, stuff=stuff, col=wood * g.uniform(.8, 1.15)); q.uv = q.v[:, [0, 1]] + g.random(2); o.append(q); q = box((s * W / 2, y, 0), (.022, H / planks - .004, D), bevel=.004, stuff=stuff, col=wood * g.uniform(.8, 1.1)); q.uv = q.v[:, [2, 1]] + g.random(2); o.append(q)
    for i in range(bands): x = (i / (bands - 1) - .5) * (W - .06); o += [box((x, H / 2, s * (D / 2 + .012)), (.045, H + .006, .010), bevel=.003, stuff=METAL, col=metal) for s in (1, -1)] + [ball((x, y, D / 2 + .018), .0075, 8, stuff=METAL, col=metal * 1.2) for y in np.linspace(.03, H - .03, 4)]
    o += [box((0, y, s * (D / 2 + .010)), (W + .03, .028, .012), bevel=.003, stuff=METAL, col=metal) for y in (.016, H - .014) for s in (1, -1)] + [box((s * (W / 2 + .010), y, 0), (.012, .028, D + .03), bevel=.003, stuff=METAL, col=metal) for y in (.016, H - .014) for s in (1, -1)] + [box((s * W * .42, -.004, t * D * .38), (.06, .03, .06), bevel=.006, stuff=METAL, col=metal) for s in (1, -1) for t in (1, -1)]
    a = np.linspace(-1.35, 1.35, 12); o += [tube(np.stack([np.full(12, s * (W / 2 + .035)), H * .62 - .05 * np.cos(a), .075 * np.sin(a)], 1), .0085, 8, stuff=METAL, col=metal * 1.1, edge=.2) for s in (1, -1)]
    lid = []; R = D / 2; n = 7; F = lambda q, e=0.: (H * .30 + e) * np.sin(q)
    for i in range(n): q0, q1 = i / n * PI, (i + 1) / n * PI; m = (q0 + q1) / 2; c = A(0, F(m), R + np.cos(m) * R); t = A(0, F(q1) - F(q0), (np.cos(q1) - np.cos(q0)) * R); L = np.linalg.norm(t); T = np.stack([A(1, 0, 0), unit(np.cross(t, A(1, 0, 0))), unit(t)], 1); T[:, 1] *= np.sign(T[1, 1]) or 1; q = box((0, 0, 0), (W, .022, L + .004), bevel=.004, stuff=stuff, col=wood * g.uniform(.8, 1.15)); q.uv = q.v[:, [0, 2]] + g.random(2); lid.append(wind(q.map(T, c)))
    q = np.linspace(0, PI, 15)
    for s in (1, -1): P = np.stack([F(q), R + np.cos(q) * R], 1); lid.append(plate(np.stack([P[:, 1] - R, P[:, 0]], 1), .02, 1.4, .005, stuff=stuff, col=wood * .85, tris=300).map(rot((0, 1, 0), -PI / 2), (s * (W / 2 - .012), 0, R)))
    for i in range(bands): x = (i / (bands - 1) - .5) * (W - .06); lid.append(tube(np.stack([np.full(15, x), F(q, .016) + .002, R + np.cos(q) * (R + .014)], 1), np.tile([.006, .023], (15, 1)), 8, ref=np.stack([0 * q, np.sin(q), np.cos(q)], 1), shape=SQ, stuff=METAL, col=metal, edge=.3)); lid += [ball((x, F(e, .022) + .003, R + np.cos(e) * (R + .020)), .0075, 8, stuff=METAL, col=metal * 1.2) for e in np.linspace(.35, 2.8, 5)]
    lid += [box((0, .004, 2 * R + .012), (.085, .10, .016), bevel=.004, stuff=METAL, col=lock), lathe([(0, .010), (.016, .009), (.022, .003), (.022, -.003)], 16, stuff=METAL, col=lock * 1.1, edge=.3).map(rot((1, 0, 0), PI / 2), (0, -.010, 2 * R + .020)), box((0, -.014, 2 * R + .028), (.006, .016, .006), bevel=.001, stuff=METAL, col=BLACKISH)]
    if gems is not None: lid += [gem_((x, F(1.1, .02), R + np.cos(1.1) * (R + .02)), (0, .8, .6), .022, gems, .4) for x in (-.13, 0, .13)]
    return o, lid


BLACKISH = hexc('15120f')
def _chest(name, light, *a, **k):
    LOOSE[name] = (lambda: chest(*a, **k)[0], dict(pal={'5': light}, lid=name + '_nap', hinge=[0, a[1], -a[2] / 2], turn=.5)); LOOSE[name + '_nap'] = (lambda: chest(*a, **k)[1], dict(pal={'5': light}, part=True))


_chest('ruong_go', 'ffe0b0', .56, .27, .36, hexc('7a5836'), IRON, IRON * 1.2)
_chest('ruong_sat', '8fc8ff', .64, .31, .40, hexc('4a5264'), hexc('8a929c'), hexc('b8c0ca'), 4, hexc('8fc8ff') * 0 + 1., 3)
_chest('ruong_vang', 'ffd98a', .72, .34, .44, hexc('6a1a22'), GOLD, GOLD, 4, (1, 1, 1), 3)


@loose()
def thung():
    """A barrel that breaks well."""
    o = []; n = 16; y = np.linspace(0, .62, 9); r = .19 + .055 * np.sin(y / .62 * PI); g = np.random.default_rng(3)
    for i in range(n): a = (i + np.array([.04, .5, .96])) / n * TAU; G = np.stack([np.stack([np.cos(q) * r, y, np.sin(q) * r], 1) for q in a], 1); m = a[1]; q = sheet(G, .018, (np.cos(m), 0, np.sin(m)), (.62, .09), stuff=WOOD, col=hexc('7a5836') * g.uniform(.75, 1.15)); q.uv[:, 1] += g.random() * 3; q.uv[:, 0] += g.random(); o.append(q)
    return o + [tube(np.stack([np.cos(q) * R, np.full(40, h_), np.sin(q) * R], 1), np.tile([.005, .017], (40, 1)), 8, ref=np.stack([np.cos(q), 0 * q, np.sin(q)], 1), closed=True, shape=SQ, stuff=METAL, col=IRON, edge=.3) for q in [np.arange(40) / 40 * TAU] for h_, R in ((.07, .220), (.21, .250), (.41, .250), (.55, .220))] + [lathe([(0, h_ + .010), (.182, h_ + .010), (.182, h_ - .010), (0, h_ - .010)], 24, stuff=WOOD, col=hexc('6a4a2c')) for h_ in (.03, .585)]


@loose()
def chum(): p = lathe([(0, .0), (.095, .0), (.105, .01), (.165, .12), (.185, .22), (.165, .32), (.105, .395), (.085, .42), (.088, .44), (.112, .465), (.112, .475), (.095, .478), (.075, .44), (.070, .40)], 34, stuff=STONE, col=hexc('8a5236')); p.stuff[:] = BONE; b = np.sin(p.v[:, 1] * 90) * smooth(.18, .20, p.v[:, 1]) * smooth(.31, .29, p.v[:, 1]); p.tint(lambda v, c: c * (.8 + .4 * fbm(v, 12))[:, None] * (1 - .35 * (b > .2))[:, None]); return [p, wrap(.405, .425, .088, hexc('a48f68'), .007, .005, turns=2, stuff=CLOTH), lathe([(0, .500), (.03, .498), (.10, .485), (.105, .478), (0, .474)], 24, stuff=CLOTH, col=hexc('b8a47c'))]


# ---------------------------------------------------------------- the workshop
_cai = []


def _worn(name):
    if not _cai: h = cai_shape(); _cai.extend([h, h.M.whole()])
    h, body = _cai; sk = h.sk; f, m = WORN[name]; h.M.parts = []; f(h); n = len(sk.names)
    for q in h.M.parts: q.w = np.pad(q.w, ((0, 0), (0, n - q.w.shape[1])))
    p = h.M.whole(); bits = m['hide']; off = np.array([bool(g and bits >> (g - 1) & 1) for g in range(max(BIT.values()).bit_length() + 1)])[body.group]; rest = Part(body.v, body.f[~off[body.f[:, 0]]], body.n); ao = shade(p, 36, others=rest)      # only what stays on him takes light away
    keep = sk.meta, sk.springs, sk.shields; sk.meta, sk.springs, sk.shields = dict(m), [], []; save(OUT + '/tb-' + name + '.bin', sk, p, None, ao ** 1.05); sk.meta, sk.springs, sk.shields = keep; print('tb-' + name, 'points', len(p.v), 'faces', len(p.f), flush=True)


def make(name):
    if name in LOOSE: f, m = LOOSE[name]; q = f(); thing(('tb-' if m.get('slot') else 'vp-') + name, [e for e in q if e is not None], m)
    else: _worn(name)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); names = sys.argv[1:] or list(WORN) + list(LOOSE); w = [n for n in names if n in WORN]; l = [n for n in names if n in LOOSE]; bad = 0
    import multiprocessing as mp, traceback
    def go(f, a):
        try: f(a); return 0
        except Exception as e: print('FAILED', a, type(e).__name__, e, [f'{q.name}:{q.lineno}' for q in traceback.extract_tb(e.__traceback__)][-4:]); return 1
    ps = []
    def crew(j):
        b = 0
        for n in w[j::4] + l[j::4]: b += go(make, n)
        sys.exit(b)
    for j in range(4): q = mp.get_context('fork').Process(target=crew, args=(j,)); q.start(); ps.append(q)
    for q in ps: q.join(); bad += q.exitcode or 0
    if bad: sys.exit(f'failed: {bad}')
