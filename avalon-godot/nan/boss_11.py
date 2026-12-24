"""The Gatekeeper (trum_gac), last door before the tower: when the tower was shut he was told to let nobody by, and he took the gate off its hinges and carries it, so that there is no way in but past him.
His head is the lock of that gate, a padlock with a keyhole and no face. In his left fist the great key, at his hip the keys of all who are dead and will not come home; the tags on them are worn smooth.
The second body (trum_gac_2): the gate has opened. Its two leaves stand at his shoulders, the light that was shut in falls out of him, the shackle of his head has sprung, and the keys hang in rows from the leaves."""
import copy
from bosses import *
from beasts import _orb
from human import Human
from moves import Mover, kf, wave, pulse

OAK, IRON_, STONE_, LIGHT_, CLOTH_, BRASS_, SKIN_ = hexc('3d2c20'), hexc('5a5d66'), hexc('6b665e'), hexc('ffb648'), hexc('26242b'), hexc('c79a48'), hexc('77706c')
CHAR_, MOSS_, ASH_ = hexc('0c0a09'), hexc('343a20'), hexc('8a857e')
def mix(a, b, k): k = np.clip(np.asarray(k, float), 0, 1)[..., None]; return np.asarray(a) * (1 - k) + np.asarray(b) * k
def iron(p, seed=0., rust=.6): n = fbm(p.v + seed, 5.); p.col = mix(IRON_ * (.55 + .8 * fbm(p.v + seed, 9.)[:, None]), hexc('7a4a2e'), smooth(.56, .72, n) * rust); return p
def lit(p, glow=.28, col=LIGHT_): p.stuff = np.full(len(p.v), BONE); p.col = np.tile(np.asarray(col, float), (len(p.v), 1)); p.glow = np.full(len(p.v), glow); return p
def keyhole(r, h, n=22):
    """Outline of a keyhole: a round eye of radius r and under it a slot that widens, down to -h."""
    a = np.linspace(-PI / 2 + .42, PI * 1.5 - .42, n); return np.concatenate([np.stack([np.cos(a) * r, np.sin(a) * r], 1), [(-r * .72, -h), (r * .72, -h)]])
def hull(q, c): d = q - c; return q[np.argsort(np.arctan2(d[:, 1], d[:, 0]))]


def key(L, r, col, style=0, seed=0, sides=8):
    """A key: its bow at the top (0,0,0), the shaft down to -L, the bit at the end towards +x."""
    b = r * 2.6; e = np.arange(26) / 26 * TAU; m = dict(stuff=METAL, col=col); q = []
    if style == 0: q += [tube(np.stack([np.cos(e + a) * b * .42 * 0 + np.cos(a_) * b * .62 + np.cos(e) * b * .55, np.sin(a_) * b * .62 + np.sin(e) * b * .55 - b, 0 * e], 1), r * .42, sides, closed=True, **m) for a_, a in ((PI / 2, 0), (PI * 1.17, 0), (-PI * .17, 0))]
    elif style == 1: q += [tube(np.stack([np.cos(e) * b, np.sin(e) * b * 1.15 - b, 0 * e], 1), r * .5, sides, closed=True, **m), tube([[-b, -b, 0], [b, -b, 0]], r * .34, sides, **m)]
    else: q += [tube(np.stack([np.cos(e) * b * (1 + .22 * np.cos(4 * e)), np.sin(e) * b * (1 + .22 * np.cos(4 * e)) - b, 0 * e], 1), r * .46, sides, closed=True, **m)]
    q += [tube([[0, -b * 1.9, 0], [0, -L * .6, 0], [0, -L, 0]], r * .62, sides, n=8, **m), lathe([(0, r * .5), (r * 1.1, r * .3), (r * 1.1, -r * .3), (0, -r * .5)], sides * 2, **m).map(None, (0, -b * 2.1, 0)), lathe([(0, r * .4), (r * .95, r * .2), (r * .95, -r * .2), (0, -r * .4)], sides * 2, **m).map(None, (0, -L * .70, 0))]
    g = np.random.default_rng(seed); w = L * .20; y1 = -L * .96
    for i, (h_, l_) in enumerate(((.050, 1.), (.050, g.uniform(.45, .8)), (.050, g.uniform(.75, 1.)))): q.append(box((r * .4 + w * l_ / 2, y1 + L * (.025 + .068 * i), 0), (w * l_, L * h_, r * .62), None, r * .10, **m))
    q.append(box((r * .4 + w * .22, y1 + L * .09, 0), (w * .44, L * .18, r * .5), None, r * .08, **m)); return join(q)


FAN = .42; SHO = (.27, .24, -.33)      # SHO: the hinge of a wing, from the chest
def PIV(e, k, W): return A(e * W * .30, .30 * k, 0)      # where a leaf hangs on his shoulder when it is a wing


def leaf(k, e, W, seed, rage):
    """One leaf of the gate, e = 1 his left one: it reaches from x = 0 (the seam) to x = e W (the hinges), its foot at y = 0, its outer face to +z. A pointed arch over both. Everything in metres."""
    def fan(p, a=None):
        """The second body: the planks have come apart like the quills of a wing, the iron still holds them."""
        if not rage: return p
        a = np.clip(e * p.v[:, 0] / W, 0, 1) if a is None else np.full(len(p.v), a); c_, s_ = np.cos(-e * FAN * a), np.sin(-e * FAN * a); d = p.v - PIV(e, k, W); n_ = p.n.copy(); p.v = np.stack([d[:, 0] * c_ - d[:, 1] * s_, d[:, 0] * s_ + d[:, 1] * c_, d[:, 2]], 1) + PIV(e, k, W); p.n = np.stack([n_[:, 0] * c_ - n_[:, 1] * s_, n_[:, 0] * s_ + n_[:, 1] * c_, n_[:, 2]], 1); return p
    g = np.random.default_rng(seed); HS, HT = 1.50 * k, 2.06 * k; top = lambda x: HS + (HT - HS) * np.sqrt(np.clip(1 - (np.abs(x) / W) ** 1.7, 0, 1)); q = []; T = .050 * k; n = 5
    for i in range(n):      # planks
        x0, x1 = (W * i / n + .0035 * k), (W * (i + 1) / n - .0035 * k); xs = np.linspace(x1, x0, 7); foot = -.0 + .012 * k * g.random(); out = np.concatenate([[(x0, foot), (x1, foot + .006 * k * g.random())], np.stack([xs, top(xs)], 1)]); p = slab(out * (e, 1), T * g.uniform(.9, 1.05), .006 * k)
        nz = fbm(p.v * (6, .55, 6) + 13. * i + seed, 3.); kn = smooth(.68, .75, fbm(p.v * (2.2, 1.3, 1) + 5. * i, 3.)); p.col = OAK * (.45 + 1.0 * nz[:, None]) * g.uniform(.85, 1.15); p.col = mix(p.col, hexc('8d8576'), smooth(.55, .30, p.v[:, 1] / k) * .35 * nz); p.col = mix(p.col, hexc('171210'), .6 * kn); fire = fbm(p.v * (1.5, .9, 1) / k * 1.6 + 31. + seed, 2.6) + .30 * smooth(.45, 0, p.v[:, 1] / k) + .22 * smooth(1.25, 1.95, p.v[:, 1] / k) + .16 * smooth(.35, 0, np.abs(p.v[:, 0]) / W); bu = smooth(.40, .58, fire); p.col = mix(p.col, CHAR_ * (.7 + 1.2 * nz[:, None]), .95 * bu); p.col = mix(p.col, ASH_ * .7, .55 * smooth(.62, .70, fbm(p.v * (9, 3, 9) + 3. * i, 5.)) * bu); p.stuff = np.full(len(p.v), WOOD); q.append(fan(p, i / (n - 1)))
        if rage and i: x_ = e * W * i / n; y1 = float(top(abs(x_))); ys = np.linspace(.10 * k, y1 - .05 * k, 14); q.append(fan(lit(tube(np.stack([x_ + e * .004 * k + .004 * k * np.sin(ys * 9 + i), ys, 0 * ys], 1), np.linspace(.010, .004, 14) * k, 6), .26, hexc('ff8a24')), i / (n - 1)))      # what was shut in burns along the edge of every plank
    zf = T / 2; strap = []
    for y_, L_ in ((.26, .90), (.86, .82), (1.44, .86)):      # iron straps with their ends curled
        y = y_ * k; a = np.linspace(0, TAU * .80, 16); xe = W * (1 - L_); c1 = [(xe + .055 * k * np.cos(b + PI / 2 * 0) * 0 + xe * 0 + .052 * k * (1 - b / 9) * np.sin(b), s_ * (.052 * k - .052 * k * (1 - b / 9) * np.cos(b))) for s_ in (1,) for b in a]
        strap.append(tube([[e * W * 1.02, y, zf + .006 * k], [e * W * .5, y, zf + .008 * k], [e * (xe + .02 * k), y, zf + .008 * k]], np.array([[.009, .036], [.009, .028], [.009, .016]]) * k, 8, ref=(0, 0, 1), n=12, stuff=METAL))
        for s_ in (1, -1): strap.append(tube([[e * (xe + .02 * k - .055 * k * np.sin(b) * (1 - b / 8)), y + s_ * (.055 * k - .055 * k * np.cos(b) * (1 - b / 8)), zf + .008 * k] for b in a], np.linspace(.0125, .006, 16) * k, 7, stuff=METAL))
        strap += [_orb((e * W * x_, y, zf + .014 * k), .0165 * k, 8, (1, 1, .7), stuff=METAL) for x_ in np.linspace(1 - L_ + .12, .94, 5)]
        strap.append(tube([[e * W * 1.03, y - .075 * k, 0], [e * W * 1.03, y + .075 * k, 0]], .034 * k, 14, n=5, stuff=METAL))      # the knuckle of the hinge
    e2 = np.stack([e * np.linspace(.012 * k, W * .985, 22), top(np.linspace(0, W * .985, 22)) - .020 * k, np.full(22, zf + .004 * k)], 1); strap.append(tube(e2, np.tile([.008 * k, .022 * k], (22, 1)), 8, ref=(0, 0, 1), stuff=METAL)); strap.append(tube([[e * .022 * k, .03 * k, zf + .004 * k], [e * .022 * k, HT - .05 * k, zf + .004 * k]], np.tile([.008 * k, .018 * k], (10, 1)), 8, n=10, ref=(0, 0, 1), stuff=METAL))
    a = np.arange(30) / 30 * TAU; kx, ky = e * W * .40, 1.14 * k; strap += [tube(np.stack([kx + np.cos(a) * .070 * k, ky - .070 * k + np.sin(a) * .070 * k, zf + .030 * k + .012 * k * np.sin(a)], 1), .013 * k, 9, closed=True, stuff=METAL), lathe(np.array([(0, .030), (.026, .024), (.040, .008), (.044, 0), (0, 0)]) * k, 18, stuff=METAL).map(rot((1, 0, 0), PI / 2), (kx, ky, zf))]      # a knocker
    strap += [tube([[e * W * .06, y_ * k, -zf - .016 * k], [e * W * .96, y_ * k, -zf - .016 * k]], np.tile([.018 * k, .045 * k], (8, 1)), 8, n=8, ref=(0, 0, 1), stuff=METAL) for y_ in (.42, 1.30)] + [tube([[e * W * .42, .78 * k, -zf - .01 * k], [e * W * .42, .80 * k, -zf - .10 * k], [e * W * .42, 1.10 * k, -zf - .10 * k], [e * W * .42, 1.12 * k, -zf - .01 * k]], .018 * k, 10, n=16, stuff=METAL)]      # behind: two bars and the grip
    q.append(fan(iron(join(strap), 2. * seed)))
    for i, y in enumerate(np.arange(.05, 1.55, .155)):      # what came out of the wall with the hinges
        if g.random() < .16 or (e > 0 and not rage): continue      # by his head the wall has broken away, so that the lock is seen
        s_ = A(g.uniform(.07, .15), g.uniform(.055, .082), g.uniform(.07, .10)) * k; c = Clay(-s_ * 1.3, s_ * 1.3, .008 * k); c.block((0, 0, 0), s_, .012 * k, 0); hewn(c, .012 * k, 3.4 / k * 1.9, .006, 3., .04, i + seed * 7.); p = c.part(420, stuff=HIDE); nz = fbm(p.v / k * 1.8 + i * 2.3, 5.); p.col = STONE_ * (.45 + .80 * nz[:, None]); p.col = mix(p.col, hexc('141210'), .90 * smooth(.32, .54, fbm(p.v / k * 1.8 + 9. + i * 1.7, 4.))); p.col = mix(p.col, MOSS_ * (.6 + .9 * nz[:, None]), .80 * smooth(.50, .62, fbm(p.v / k * 1.8 + 50. + i, 6.) + .12 * p.n[:, 1] - (.10 if y > .8 * k else 0.))); q.append(p.map(rot((0, 0, 1), g.normal() * .07) @ rot((0, 1, 0), g.normal() * .12), (e * (W * 1.03 + s_[0] * .75), y * k, g.normal() * .012 * k))); q[-1] = fan(q[-1], 1.)
    return q[:-0 or None], top, fan


@boss
def trum_gac(): return keeper('trum_gac')


@boss
def trum_gac_2(): return keeper('trum_gac_2', True)


def keeper(name, rage=False):
    h = Human(3.45, wide=1.90, belly=.30, limb=1.95, headk=1.13, leg=.86, arm=1.28, seed=111); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; P = lambda x, y, z: A(x, y, z) * k; U = lambda x, y, z: A(x * k, up(y), z * k); H0 = J['head']; hk = h.hk * 1.82; g = np.random.default_rng(11); z = k * h.limb; W = .52 * k
    for c in (h.trunk, h.body):      # the hump: he has carried it for long; and what grew on him from carrying: breast, neck and shoulders like an ox's
        c.ball(U(0, 1.36, -.125), A(.265, .175, .165) * k, .07 * k); c.ball(U(.135, 1.335, .085), A(.135, .100, .085) * k, .05 * k, sym=True); c.cone(U(.05, 1.47, -.03), J['arm'] + P(-.02, .035, -.01), .070 * k, .080 * k, .05 * k, sym=True); c.ball(J['arm'] + P(.012, -.004, 0), A(.112, .108, .104) * k, .05 * k, sym=True); c.ball(U(0, 1.13, .035), A(.245, .150, .150) * k, .07 * k)
    # ---- the man: ash-coloured skin, sackcloth, bare feet in irons
    h.trousers(col='1e1c20', low=.14, amp=.8, tris=8000); h.boots(.20, '4a4448', straps=1, buckle=IRON_, grow=.012 * k)
    h.shirt(.012 * k, .60, .020 * k, .30, col='ffffff', amp=1.4, tris=20000, open_neck=1.49); p = M.parts[-1]; p.col = CLOTH_ * (.40 + .75 * fbm(p.v, 5.)[:, None]); p.col = mix(p.col, hexc('4a4038'), smooth(.56, .74, fbm(p.v + 3., 3.)) * .5)
    d, d2 = h.d, h.d2; S_, E, H_ = J['arm'], J['fore'], J['hand']; X = np.linalg.norm(H_ - E); a_ = Clay(np.minimum(E, H_) - .16 * k, np.maximum(E, H_) + .16 * k, .007 * k); a_.cone(E + d2 * X * .35, H_ + d2 * .01 * k, .034 * z, .031 * z, 0); q = a_.part(4200, stuff=SKIN); q.col = SKIN_ * (.55 + .7 * fbm(q.v, 11.)[:, None]); M.add(q, ['armL', 'foreL', 'handL'], eps=.03, soft=8, mirror=True); h.hands('6d6662', glove=True, grow=.006 * k, tris=5000)
    c = Clay(np.minimum(E, H_) - .16 * k, np.maximum(E, H_) + .16 * k, .006 * k); c.cone(E + d2 * X * .56, E + d2 * X * .92, .044 * z, .040 * z, 0); c.cone(E + d2 * X * .54, E + d2 * X * .60, .050 * z, .050 * z, .006); c.cone(E + d2 * X * .88, E + d2 * X * .94, .047 * z, .047 * z, .006); M.add(iron(c.part(3600, stuff=METAL), 2.), 'foreL', soft=0, mirror=True)
    for s_, S0 in ((1, 'L'), (-1, 'R')):      # shackles, and what is left of their chains
        m_ = A(s_, 1, 1); o = (E + d2 * X * .93) * m_ + P(0, -.030, -.055); q, t = links([o, o + P(0, -.24, 0)], .034 * k, .0085 * k, n=12, sides=6, col=IRON_ * 1.1); hung(sk, M, 'xich' + S0, 'fore' + S0, o, .24 * k, _orb((0, 0, 0), .001, 4, (1, 1, 1), stuff=METAL, col=IRON_), n=3, chain=(q, t))
    # ---- the long coat, open in front over a tabard; both worn through at the hem
    rag = lambda Q: .09 * k * np.sin(Q * 5 + 1) + .065 * k * np.sin(Q * 13) + .035 * k * np.sin(Q * 29) + .030 * k * np.abs(np.sin(Q * 23 + 2))
    h.skirt(up(1.06), .20, .13 * k, 9, .020 * k, 'ffffff', grow=.030 * k, rows=36, cols=150, thick=.014, a0=.50, a1=TAU - .50, edgefn=rag); p = M.parts[-1]; p.col = CLOTH_ * (.36 + .75 * fbm(p.v, 4.)[:, None]); p.col = mix(p.col, hexc('5a4e42'), smooth(.80, .10, p.v[:, 1] + .5 * fbm(p.v, 5.)) * .55)
    h.skirt(up(1.05), .26, .07 * k, 4, .012 * k, 'ffffff', grow=.042 * k, rows=34, cols=44, thick=.012, a0=-.42, a1=.42, edgefn=rag); p = M.parts[-1]; p.col = hexc('4d4238') * (.42 + .75 * fbm(p.v, 5.)[:, None]); p.col = mix(p.col, hexc('16130f'), smooth(1.0, .25, p.v[:, 1] + .35 * fbm(p.v, 4.)) * .8)
    _, pb, nb = h.band(h.trunk, up(1.045), .070 * k, .018 * k, '2c2320', ['hips', 'spine'], lift=.044 * k); h.buckle(pb[0], nb[0], .060 * k, IRON_ * 1.3, 'hips', round_=False)
    # ---- on his breast the plate of the lock: a keyhole as long as a forearm
    c = h.trunk.like(); c.d -= .034 * k; x, y, zz = c.grid(); c.d = np.maximum(c.d, np.float32(np.maximum(np.maximum(np.abs(x) - .215 * k, y - up(1.415)), np.maximum(up(1.090) - y, .02 - zz)))); q = iron(c.part(9000, stuff=METAL), 3.); q.col *= .75; M.add(q, ['chest', 'spine'], eps=.05, soft=10); DZ = lambda xx, yy: float(h.trunk.hit(U(xx, yy, .33)[None], A(0, 0, -1)[None], .040 * k)[0][2])
    ko = keyhole(.046, .150); cz = 1.300; q = slab(ko * k, .012 * k, .003 * k); q.v = q.v + 0; q.v[:, 2] += np.array([DZ(vx / k, cz + vy / k) for vx, vy in q.v[:, :2]]) + (.000 if True else 0); q.v[:, 1] += up(cz); q = lit(q, .40) if rage else q
    if not rage: q.stuff = np.full(len(q.v), BONE); q.col = np.tile(hexc('0a0908'), (len(q.v), 1))
    M.add(q, ['chest', 'spine'], eps=.05, soft=4); rim = keyhole(.056, .166, 40); rim = np.stack([np.interp(np.linspace(0, 1, 70, endpoint=False), np.linspace(0, 1, len(rim) + 1), np.r_[rim[:, i], rim[:1, i]]) for i in (0, 1)], 1); M.add(iron(tube(np.stack([U(a, cz + b, 0) * (1, 1, 0) + A(0, 0, DZ(a, cz + b) + .004 * k) for a, b in rim]), .0105 * k, 8, closed=True, stuff=METAL), 1., .2), ['chest', 'spine'], eps=.05, soft=4)
    M.add(join([_orb(A(*U(x_, y_, 0)[:2], DZ(x_, y_) + .006 * k), .014 * k, 10, (1, 1, .7), stuff=METAL, col=BRASS_ * .8) for x_ in (-.190, .190) for y_ in (1.115, 1.205, 1.295, 1.385)]), ['chest', 'spine'], eps=.05, soft=4)
    # ---- the chain of the gate goes twice round him, over the hump and under the arms
    for j, (ya, yb, ph) in enumerate(((1.44, 1.12, .9), (1.44, 1.12, -.9))):
        a = np.linspace(0, TAU, 60, endpoint=False); pts = []
        for b in a: yy = (ya + yb) / 2 + (ya - yb) / 2 * np.cos(b - ph * 1.0) * .95; dr = A(np.sin(b), 0, np.cos(b)); pts.append(h.trunk.hit((dr * .62 * k + A(0, up(yy), 0))[None], -dr[None], .052 * k if abs(b - PI) > 2.2 or True else 0)[0])
        pts = np.array(pts + pts[:1]); [pts.__setitem__(slice(1, -1), (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4) for _ in range(3)]; q, _t = links(pts, .040 * k, .0105 * k, n=12, sides=6, col=IRON_ * .95); M.add(iron(q, 5. + j), ['chest', 'spine'], eps=.05, soft=6)
    # ---- a short mantle of sacking over the hump, torn
    h.cape(up(1.455), up(.84), 2.7, .13 * k, '6c6076', 8, .018 * k, lift=.050 * k, rows=30, cols=80, thick=.012, segs=4, tatter=.16 * k, stiff=.8, ways=5, bottom=lambda u: .05 * k * np.sin(u * 9)); p = M.parts[-1]; p.col = hexc('332d2a') * (.45 + .8 * fbm(p.v, 5.)[:, None]); p.col = mix(p.col, hexc('0f0d0d'), smooth(.5, .72, fbm(p.v + 2., 3.)) * .5)
    b_ = np.arange(44) / 44 * TAU; M.add(iron(tube(np.stack([np.sin(b_) * .165, 1.468 - .030 * np.cos(b_), np.cos(b_) * .135 - .016], 1) * (k, 0, k) + np.stack([0 * b_, up(1.468) - .030 * k * np.cos(b_), 0 * b_], 1), .026 * k, 12, closed=True, stuff=METAL), 7.), ['chest', 'neck'], eps=.05, soft=4)
    # ---- the head: the padlock of the tower
    soot = lambda p: (setattr(p, 'col', mix(p.col, hexc('0d0b0a'), .85 * smooth(.150, .060, np.hypot(p.v[:, 0], (p.v[:, 1] - .10) * .75)) * smooth(.03, .06, p.v[:, 2]))), p)[1]      # the iron round the eye is burnt black, so that the eye stands out
    he = Clay((-.20, -.10, -.14), (.20, .26, .16), .0055); he.block((0, .075, .0), (.128, .118, .072), .022, 0); he.cone((0, -.06, .0), (0, -.02, 0), .070, .085, .02); x, y, zz = he.grid(); he.d = np.minimum(he.d, np.float32(np.maximum(np.maximum(np.abs(x) - .138, np.abs(np.abs(y - .075) - .100) - .012), np.abs(zz) - .082))); q = [soot(iron(he.part(11000, stuff=METAL), 9., .5))]
    r_, h_ = (.047, .098) if not rage else (.056, .112); cy = .112; hole = slab(keyhole(r_, h_) + (0, cy), .010, .002).map(None, (0, 0, .0785)); hole = lit(hole, .55); e_ = np.hypot(hole.v[:, 0], (hole.v[:, 1] - cy) * .8); hole.col = mix(hexc('fff0b8'), hexc('ff8a1c'), smooth(.012, r_ * 1.05, e_)); eye = [hole]
    for j_, (x_, y_, l_, w_) in enumerate(((0, .03, .115, .026), (-.030, .025, .070, .017), (.031, .020, .080, .018), (-.014, .045, .060, .012))):      # fire licks up out of it over the iron
        t_ = np.linspace(0, 1, 9); fl = tube(np.stack([x_ + .010 * np.sin(t_ * 5 + j_), cy + y_ + l_ * t_, .083 + .012 * np.sin(PI * t_)], 1), np.stack([w_ * (1 - t_) ** .8 + .0008, .35 * w_ * (1 - t_) ** .8 + .0008], 1), 8, ref=(0, 0, 1)); fl = lit(fl, .34); fl.col = mix(hexc('ffd070'), hexc('ff5a10'), (fl.v[:, 1] - cy - y_) / l_); eye.append(fl)
    ro = keyhole(r_ + .009, h_ + .011, 40) + (0, cy); ro = np.stack([np.interp(np.linspace(0, 1, 60, endpoint=False), np.linspace(0, 1, len(ro) + 1), np.r_[ro[:, i], ro[:1, i]]) for i in (0, 1)], 1); q.append(tube(np.column_stack([ro, np.full(60, .082)]), .0062, 8, closed=True, stuff=METAL, col=BRASS_)); q += [_orb((e * .112, y_, .080), .011, 10, (1, 1, .7), stuff=METAL, col=BRASS_) for e in (1, -1) for y_ in (-.020, .172)]
    dark = slab(keyhole(r_, h_) + (0, cy), .006, .001).map(None, (0, 0, .0765)); dark.stuff = np.full(len(dark.v), BONE); dark.col[:] = hexc('050404'); q.append(dark); M.add(join(q).map(None, H0, hk), 'head', soft=0); sk.add('mat', 'head', H0 + A(0, cy, .07) * hk, H0 + A(0, cy + .1, .07) * hk, .03); pad(sk, M); M.add(eye[0].map(None, H0, hk), 'mat', soft=0); sk.add('lua', 'mat', H0 + A(0, cy, .08) * hk, H0 + A(0, cy + .1, .08) * hk, .03); pad(sk, M); M.add(join(eye[1:]).map(None, H0, hk), 'lua', soft=0); sk.add('quai', 'head', H0 + A(-.082, .19, 0) * hk, H0 + A(-.082, .40, 0) * hk, .03); pad(sk, M); a = np.linspace(PI, 0, 26); lift_ = .0 if not rage else .085; arc = [(-.082, .10, 0)] + [(np.cos(b) * .082, .265 + np.sin(b) * .105, 0) for b in a] + [(.082, .175 if rage else .10, 0)]; sh = iron(tube(np.array(arc), .0235, 14, n=46, stuff=METAL), 4., .3); M.add(sh.map(None, H0 + A(0, lift_, 0) * hk, hk), 'quai', soft=0)
    # ---- the gate
    if True:
        for e, nm in ((1, 'cong'), (-1, 'cong2')):
            o = A(e * W, 0, .62 * k); sk.add(nm, 'chest', o, o + A(0, 1.5 * k, 0), .05); pad(sk, M); q, top, fan = leaf(k, e, W, 3 + e, rage)
            if e == -1:      # the plate of the lock sits on this leaf and reaches over the seam
                pl = slab(np.array([(-.150, .86), (.050, .86), (.066, .90), (.066, 1.10), (.050, 1.14), (-.150, 1.14), (-.166, 1.10), (-.166, .90)]) * k, .020 * k, .004 * k).map(None, (0, 0, .040 * k)); pl.stuff = np.full(len(pl.v), METAL); q.append(iron(pl, 8., .4)); kh = slab((keyhole(.026, .080) + (-.050, 1.03)) * k, .008 * k, .002 * k).map(None, (0, 0, .052 * k)); q.append(lit(kh, .24)); q += [_orb((x_ * k, y_ * k, .052 * k), .013 * k, 9, (1, 1, .7), stuff=METAL, col=BRASS_ * .8) for x_ in (-.142, .042) for y_ in (.888, 1.112)]
            if e == 1 and not rage: sk.add('sang', 'chest', A(0, 0, .62 * k), A(0, 1, .62 * k), .05); pad(sk, M); ys = np.concatenate([np.linspace(.03 * k, 1.46 * k, 34), 1.46 * k + (2.0 - 1.46) * k * np.sin(np.linspace(.08, 1.5, 16))]); wd = np.array([(np.abs(top(np.linspace(0, W * .95, 400)) - .05 * k > y_)).sum() / 400 * W * .95 for y_ in ys]) + .004 * k; uu = np.linspace(-1, 1, 25); gr = np.stack([uu[None] * wd[:, None], np.repeat(ys[:, None], 25, 1), np.zeros((50, 25))], -1); pn = sheet(gr, .008 * k, np.tile(A(0, 0, 1.), (50, 25, 1)), (2 * k, W * 2), stuff=BONE); fl_ = fbm(pn.v / k * (5.5, 1.5, 1) + 7., 3.) * 1.5 - .45 + .42 * pn.v[:, 1] / (2 * k) + .30 * (np.abs(pn.v[:, 0]) / W) ** 2; pn = lit(pn, .26); pn.col = np.stack([np.interp(fl_, [0, .25, .5, .75, 1.], c_) for c_ in zip(*[hexc(q_) for q_ in ('ffd880', 'ffa030', 'ec5410', '9c1f08', '2a0805')])], 1); M.add(pn.map(None, A(0, 0, .62 * k)), 'sang', soft=0)      # behind the shut leaves the doorway is full of fire
            seam = box((e * .003 * k, 1.0 * k, 0), (.006 * k, 1.90 * k, .030 * k), None, .001); q.append(lit(seam, .26)) if e == 1 and not rage else None
            if rage: ed = tube([[-e * .002 * k, .04 * k, 0], [-e * .002 * k, 1.98 * k, 0]], .014 * k, 8, n=12); q.append(lit(ed, .26))
            M.add(join(q).map(None, A(0, 0, .62 * k)), nm, soft=0)
            if rage:      # keys along the lower edge of the wing, where a bird has its last quills
                for i, x_ in enumerate((.16, .34, .53, .72, .90)):
                    fp = fan(Part(np.array([[e * W * .97, (.52 + 1.02 * x_) * k, 0.]] * 3), np.array([[0, 1, 2]]), np.array([[0, 0, 1.]] * 3))); t0 = fp.v[0] + A(0, 0, .62 * k); dl = (.30, .52, .24, .44, .20)[i] * k; q, t = links([t0, t0 - A(0, dl, 0)], .022 * k, .0058 * k, n=10, sides=5, col=IRON_ * 1.1); hung(sk, M, 'treo%s%d_' % (nm, i), nm, t0, dl, key((.34, .28, .38, .30, .34)[i] * k, .0150 * k, (BRASS_ * 1.15, IRON_ * 1.3, hexc('8a5a3a'))[(i + (e > 0)) % 3], (i + (e > 0)) % 3, 40 + i), n=2, chain=(q, t))
    if rage:      # the two hinges grown out of his shoulder blades, that bear the leaves as wings
        c0 = J['chest']; Y = lambda x, y, z_: c0 + P(x, y, z_); by = []
        for e in (1, -1): by += [tube([Y(e * .10, .10, -.10), Y(e * .20, .20, -.27), Y(*(A(*SHO) * (e, 1, 1)))], np.array([.060, .050, .042]) * k, 12, n=12, stuff=METAL), tube([Y(e * .10, -.12, -.10), Y(e * .22, .0, -.27), Y(*(A(*SHO) * (e, 1, 1) + (0, -.03, 0)))], np.array([.040, .034, .030]) * k, 10, n=12, stuff=METAL), _orb(Y(*(A(*SHO) * (e, 1, 1))), .068 * k, 16, (1, 1, 1), stuff=METAL)]
        M.add(iron(join(by), 12.), 'chest', soft=0)
    # ---- the ring of keys: at his hip; later in his fist
    az = .62; B_ = rot((0, 1, 0), -(PI / 2 - az)); hipz = lambda y: h.trunk.hit((A(np.sin(az), 0, np.cos(az)) * .8 * k + A(0, up(y), 0))[None], -A(np.sin(az), 0, np.cos(az))[None], 0.)[0]; q0 = hipz(1.045); o0 = A(q0[0], 0, q0[2]); o0 = o0 / np.linalg.norm(o0) * (np.linalg.norm(o0) + .115 * k) + A(0, up(1.040), 0); rr = .135 * k
    M.add(iron(tube([q0 + A(0, .03 * k, 0), (q0 + o0) / 2 + A(0, .06 * k, 0), o0 + A(0, .012 * k, 0), o0 - A(0, .02 * k, 0)], .018 * k, 9, n=16, stuff=METAL), 3., .3), 'hips', soft=0)      # a hook on the belt
    a = np.arange(40) / 40 * TAU; M.add(iron(tube(o0 + np.stack([.02 * k * np.sin(a), np.sin(a) * rr - rr, np.cos(a) * rr], 1) @ B_.T, .0165 * k, 9, closed=True, stuff=METAL), 3., .3), 'hips', soft=0)
    for i, b in enumerate(np.linspace(-1.15, 1.15, 9)): L = .43 * (1 - .28 * abs(np.sin(i * 2.4))) * k; col = (BRASS_ * 1.5, hexc('b9bcc4'), hexc('c07a45'))[i % 3]; hung(sk, M, 'khoa%d_' % i, 'hips', o0 + B_ @ A(-.02 * k * np.cos(b), -rr - rr * np.cos(b), rr * np.sin(b)), .025 * k, key(L, .0170 * k, col, i % 3, i).map(B_ @ rot((0, 1, 0), PI / 2 + .35 * np.sin(i * 1.7))), n=1)
    # ---- the great key: its bow is the pommel, its bit a hammer with three teeth
    L = 1.62 * k; kk = key(L, .030 * k, IRON_ * 1.05, 0, 5, 14); kk = iron(kk, 6., .5); ex = [box((.120 * k, -L * .905, 0), (.030 * k, L * .20, .075 * k), None, .008 * k, stuff=METAL, col=IRON_ * .8), box((.255 * k, -L * .955, 0), (.060 * k, L * .085, .080 * k), None, .010 * k, stuff=METAL, col=IRON_ * .8), box((.235 * k, -L * .855, 0), (.050 * k, L * .060, .080 * k), None, .010 * k, stuff=METAL, col=IRON_ * .8), box((-.050 * k, -L * .905, 0), (.055 * k, L * .11, .070 * k), None, .010 * k, stuff=METAL, col=IRON_ * .8)] + [lathe(np.array([(.020, .018), (.032, .012), (.032, -.012), (.020, -.018)]) * k, 14, stuff=METAL, col=BRASS_).map(None, (0, -L * f_, 0)) for f_ in (.27, .50, .74)]
    wrap = tube(np.stack([np.cos(t_ := np.linspace(0, TAU * 12, 200)) * .0225, np.linspace(-.44, -.62, 200) * 1.62 / 1.62, np.sin(t_) * .0225], 1) * k, .0065 * k, 5, stuff=LEATHER, col=hexc('2c211b')); kk = join([kk] + [iron(q, 6., .5) if i < 4 else q for i, q in enumerate(ex)] + [wrap]); h.held(kk.map(rot((1, 0, 0), PI), (0, -.53 * k, 0)), 'L')
    for q in sk.springs:
        if q['root'].startswith(('khoa', 'treo', 'xich')): q['kind'] = 'hair'
        if q['root'].startswith(('khoa', 'treo')): t_ = A(*q['tip']); q['tip'] = (t_ / np.linalg.norm(t_) * .36 * k).tolist(); q['r'] = .105 if q['root'][0] == 'k' else .15      # as long as the key is, so that its end feels the ground
    sk.shield('root', (0, -30, -1), (0, -30, 1), 30.06); return motion(h, k, sk, M, name, rage, W, hk)


PN = dict(x=0, y=1, z=2, hip=slice(3, 6), hr=slice(6, 9), head=slice(9, 12), L=slice(12, 16), R=slice(16, 20), at=slice(20, 23), u=slice(23, 26), f=slice(26, 29), gate=slice(29, 32), turn=slice(32, 35), hold=35, rh=slice(36, 39), ra=slice(39, 42), wing=42, op=43, fwd=44, ajar=45, spin=46, st=47)
def pose_(rage=False, **q):
    """at, u: the left fist and where the bit of the key points; f: where its teeth look. gate: the foot of the seam, turn: how the gate leans and turns; hold: the right hand has it by its grip; rh, ra: the right hand when it is free and where its fingers point.
    wing: 0 the leaves are a gate, 1 they are wings; op: how far the wings are spread, fwd: how far they are swept before him; ajar: how far the gate stands open; st: how bowed his back is."""
    v = np.zeros(48); d = dict(x=.10, hip=(0, -.075, 0), head=(-.16, .08, 0), L=(.13, .16, 0, 0), R=(.12, -.10, 0, 0), at=(.62, .90, .40), u=(.34, .90, .14), f=(1, 0, .2), gate=(-.90, .004, .26), turn=(-.05, .10, .03), hold=1., rh=(-.62, .95, .30), ra=(-.3, .1, 1.), op=1., st=.50)
    if rage: d.update(x=-.04, hip=(0, -.03, 0), head=(-.10, 0, 0), at=(.66, 1.02, .34), u=(.42, .88, .20), hold=0., rh=(-.70, 1.06, .40), ra=(-.5, .35, .8), wing=1., st=.12)
    for n, w in {**d, **q}.items(): v[PN[n]] = w
    return v


def motion(h, k, sk, M, name, rage, W, hk):
    m = Mover(h, .12 if rage else .50); C = Clips(sk); now = dict(t=0., beats=[], secs=1., live=1.); g_ = lambda v, n: v[PN[n]]
    slerp = lambda R0, R1, q: R0 @ Rotation.from_rotvec(Rotation.from_matrix(R0.T @ R1).as_rotvec() * q).as_matrix()
    def put(p, b, G1, o): p.face(b, G1); Gr, r0 = p.up(b); p.t[b] = Gr.T @ (o - r0) - sk.off(b)
    PO = lambda **q: pose_(rage, **q)

    def gate(p, v):
        """Where the two leaves are: shut or ajar as a gate before him, or on his shoulders as wings."""
        Gg, o = eul(*g_(v, 'turn')), g_(v, 'gate') * k; w = g_(v, 'wing') if rage else 0.; aj = g_(v, 'ajar'); Gc, oc = p.glob('chest'); yaw = rot((0, 1, 0), np.arctan2(Gc[0, 2], Gc[2, 2])); Gw0 = slerp(yaw, Gc, .55)
        ring = sum(np.exp(-4 * (now['t'] - b)) * smooth(0, .05, now['t'] - b) * np.sin(16 * (now['t'] - b)) for b in now['beats'] if now['t'] > b)
        for e, nm in ((1, 'cong'), (-1, 'cong2')):
            G0 = Gg @ rot((0, 1, 0), e * aj); o_ = o + Gg @ A(e * W, 0, 0)
            if w > 0:
                op, fw = g_(v, 'op'), g_(v, 'fwd') + .03 * ring; Gl = Gw0 @ rot((0, 1, 0), e * (.30 - 1.15 * fw)) @ rot((0, 0, 1), -e * (.10 + .66 * op)) @ rot((1, 0, 0), -.08); s_ = oc + Gc @ (A(*SHO) * (e, 1, 1) * k); o1 = s_ + Gl @ (A(e * W, 0, 0) - PIV(e, k, W) + A(0, 0, -.05 * k)); G0 = slerp(G0, Gl, w) if w < 1 else Gl; o_ = o_ * (1 - w) + o1 * w + A(e * .75, 0, .12) * k * np.sin(PI * np.clip(w, 0, 1))
            put(p, nm, G0, o_)
        if not rage: put(p, 'sang', Gg, o)
        for n in KEYS: p.face(n, slerp(p.glob(n)[0], np.eye(3), .85))
        return Gg, o
    KEYS = [n for n in sk.names if n.startswith('treo') and n.endswith('_1')]
    def eye(p):
        t, T_ = now['t'], now['secs']; n_ = max(round(T_ / .55), 1); w_ = TAU * t / T_ * n_; lv = now['live']; p.R['lua'] = rot((0, 0, 1), (.07 * np.sin(w_) + .05 * np.sin(2 * w_ + 1)) * lv); p.t['mat'] = A(0, 0, -.09 * (1 - lv)) * hk; p.t['lua'] = A(0, -.125 * (1 - lv), 0) * hk
        p.R['quai'] = rot((0, 0, 1), .05 * sum(np.exp(-5 * (t - b)) * np.sin(22 * (t - b)) for b in now['beats'] if t > b))
    def sole(p, v):
        if not now.get('floor'): return
        for S, o, y in (('L', 12, .30), ('R', 16, .34)):
            up_ = 0.
            for _ in range(3):
                lo = min(((OWN[n] @ G1.T)[:, 1] + q[1]).min() for n in ('foot' + S, 'toe' + S) if n in OWN for G1, q in (p.glob(n),))
                if lo > -.012: break
                up_ += -lo / k; m.leg(p, S, v[o], v[o + 1], v[o + 2] + up_, v[o + 3], y)
    def show(v):
        p = m.pose(); m.stoop = v[47]; m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', *v[12:16], .30); m.leg(p, 'R', *v[16:20], .34); sole(p, v); p = arms(p, v); return m.skirts(p, sat=0.)
    def mixp(a, b, q):
        if q <= 0: return a
        if q >= 1: return b
        for n in set(a.R) | set(b.R): a.R[n] = slerp(a.R.get(n, np.eye(3)), b.R.get(n, np.eye(3)), q)
        for n in set(a.t) | set(b.t): a.t[n] = np.asarray(a.t.get(n, np.zeros(3))) * (1 - q) + np.asarray(b.t.get(n, np.zeros(3))) * q
        return a
    def twin(p): q = copy.copy(p); q.R, q.t, q.hold = dict(p.R), dict(p.t), dict(p.hold); return q
    def arms(p, v):
        gate(p, v); Gd, q0 = p.glob('cong'); eye(p); hd = np.clip(g_(v, 'hold'), 0, 1); at, u = g_(v, 'at'), unit(g_(v, 'u')); m.grip(p, 'L', at, u, unit(g_(v, 'f')), elbow=(.90, -.35, -.40))
        def on(q): return m.grip(q, 'R', (q0 + Gd @ A(-.58 * W, .95 * k, -.125 * k)) / k, Gd @ A(0, 1, 0), Gd @ A(0, 0, 1), elbow=(-.55, -.85, -.35), own=False)
        def off(q): return m.hand(q, 'R', g_(v, 'rh'), (-.9, -.35, -.4), along=g_(v, 'ra'), palm=(.3, .3, .8), curl=.35)
        if hd < 1: a = twin(p); off(a)
        if hd > 0: on(p)
        if hd < 1: p = mixp(p, a, 1 - hd)
        elif os.environ.get('GRIPS'): print('GRIP %.3f %.2f %.2f' % (np.linalg.norm(p.glob('itemR')[1] - q0 - Gd @ A(-.58 * W, .95 * k, -.125 * k)), now['t'], now['secs']))
        return p
    def idle(t):
        b = wave(t); s_ = wave(t, 1, .2)
        if not rage: return show(PO(x=.10 + .02 * b, y=.06 * s_, z=.010 * s_, hip=(.010 * s_, -.075 - .006 * b, .0), head=(-.18 + .03 * b, .10 + .10 * wave(t, 1, .35), .05 * s_), at=(.62, .90 + .010 * b, .40)))
        return show(PO(x=-.04 + .02 * b, y=.04 * s_, hip=(.008 * s_, -.03 - .005 * b, 0), head=(-.10, .10 * wave(t, 1, .35), 0), at=(.66, 1.02 + .012 * b, .34), op=1. + .06 * wave(t, 1, .1), fwd=.05 * wave(t, 1, .3), rh=(-.70, 1.06 + .012 * b, .40)))
    def bake_idle(t): now.update(t=t * 4.8, beats=[], secs=4.8); return idle(t)
    C.bake('idle', bake_idle, 4.8)

    def feet(t, T, K, v):
        """Between two poses a foot that has to go elsewhere is lifted and set down, first one, then the other; it does not slide."""
        i = int(np.clip(np.searchsorted(T, t, 'right') - 1, 0, len(T) - 2)); x = (t - T[i]) / (T[i + 1] - T[i]); a, b = K[i], K[i + 1]; long_ = (T[i + 1] - T[i]) * now['secs'] > .34; first = 12 if a[1] <= b[1] else 16
        for o in (12, 16): q = smooth(*((.04, .54) if o == first else (.48, .98)) if long_ and not now.get('both') else (.05, .95), x); d = np.hypot(*(b[o:o + 2] - a[o:o + 2])); v[o:o + 4] = a[o:o + 4] + (b[o:o + 4] - a[o:o + 4]) * q; v[o + 2] += min(.08, .6 * d) * np.sin(PI * q)
        return v
    def play_(name, secs, keys, marks=None):
        T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; bt = sorted(marks.values()) if marks else []
        def f(t): now.update(t=t * secs, beats=bt, secs=secs); return show(feet(t, T, K, kf(t, T, K)))
        C.bake(name, f, secs, False, marks=marks)
    mk = lambda q: {'strike' + (str(i + 1) if i else ''): t for i, t in enumerate(q)}
    N = PO()

    def goer(t, fast):
        a = np.cos(TAU * t); b = wave(t, 2, .05); lo = .075 if not fast else .13
        o = dict(at=(.62, .94 + .014 * b, .36 - .04 * a), u=(.34, .90, .16 + .04 * a)) if not fast else dict(at=(.60, 1.02 + .016 * b, .34 - .05 * a), u=(.40, .74, .52))
        if rage: return PO(**o, rh=(-.66, .98 + .012 * b, .26 + .12 * a), ra=(-.4, -.2, .9), op=(1. if not fast else .70) + .05 * b, fwd=(-.04 if not fast else -.22) + .03 * b)
        return PO(**o, gate=(-.90, lo + .016 * b, .26 + .03 * a), turn=(-.05 if not fast else .10, .10 + .03 * a, .03))
    def go(fast, secs, **o):
        def f(t): now.update(t=t * secs, beats=[], secs=secs); m.stoop = N[47]; return m.go(t, arms=lambda p, t, r: arms(p, goer(t, fast)), **o)
        return f
    wv, wn, wd = 1.2, 42, 27; C.bake('walk', go(0, wn / 30, stride=wv * wd / 30 / k, duty=wd / wn, lift=.070, lean=.06, bob=.024, sway=.045, heel=.36, width=.07), wn / 30)
    rv, rn, rd = 3.6, 24, 10; C.bake('run', go(1, rn / 30, stride=rv * rd / 30 / k, duty=rd / rn, lift=.19, lean=.20, bob=.034, sway=.020, twist=.08, run=1., heel=.44, width=.05, low=.05), rn / 30)

    # ==== what the gate does. The same words for both bodies: the first moves a gate, the second a pair of wings
    def GT(w, e=0.):
        if not rage: return {'rest': {}, 'lift': dict(gate=(-.66, .24 + .03 * e, .54), turn=(-.16, .06, 0)), 'slam': dict(gate=(-.34, .004, .70), turn=(.02, .0, 0)), 'jolt': dict(gate=(-.34, .05, .70), turn=(-.03, .0, 0)), 'back': dict(gate=(-.66, .06, .56), turn=(-.10, .14, 0)),
            'open': dict(gate=(-.34, .004, .70), turn=(0, 0, 0), ajar=1.25 + .06 * e, hold=0., rh=(-.76, 1.20 + .02 * e, .16), ra=(-.7, .6, .4)), 'ram': dict(gate=(-.32, .06, .92), turn=(.10, .05, 0)), 'side': dict(gate=(-.98, .03, .12), turn=(-.05, .30, .05)), 'high': dict(gate=(-.60, .34 + .03 * e, .60), turn=(-.22, .04, 0))}[w]
        return {'rest': {}, 'lift': dict(op=1.22, fwd=-.22 - .04 * e, rh=(-.62, 1.40, .30), ra=(-.3, .9, .3)), 'slam': dict(op=.80, fwd=1.50, rh=(-.34, 1.02, .66), ra=(.2, -.1, 1.)), 'jolt': dict(op=.86, fwd=1.36, rh=(-.36, 1.06, .62), ra=(.2, .0, 1.)), 'back': dict(op=1.12, fwd=.10, rh=(-.66, 1.10, .22), ra=(-.4, .5, .6)),
            'open': dict(op=1.30 + .06 * e, fwd=-.20, rh=(-.80, 1.34 + .02 * e, .24), ra=(-.7, .6, .4)), 'ram': dict(op=.62, fwd=1.25, rh=(-.36, 1.02, .70), ra=(.0, .0, 1.)), 'side': dict(op=1.10, fwd=-.15, rh=(-.74, 1.04, .10), ra=(-.6, .1, .5)), 'high': dict(op=1.38 + .04 * e, fwd=-.12, rh=(-.64, 1.52, .22), ra=(-.3, 1., .2))}[w]
    X0 = -.14 if rage else 0.      # the second body stands straighter
    G = lambda g_='rest', e=0., **q: PO(**{**GT(g_, e), **dict(hip=(0, -.09, 0)), **q})
    UP = lambda e=0., g_='side', **q: G(g_, e, **{**dict(x=-.22, y=.10, hip=(0, -.02, -.04), head=(-.10, -.06, 0), at=(.40, 1.60 + .03 * e, .06 - .02 * e), u=(.10, .45, -.90), f=(0, .90, .45)), **q})
    MD = lambda g_='side', **q: G(g_, 0., **{**dict(x=.10 + X0, y=-.04, hip=(0, -.08, .03), head=(-.24, .04, 0), at=(.36, 1.42, .50), u=(.02, .62, .66), f=(0, -.60, .80)), **q})
    DN = lambda d=0., g_='side', **q: G(g_, 0., **{**dict(x=.36, y=-.16, hip=(0, -.20 - d, .08), hr=(.08, 0, 0), head=(-.42, .10, 0), at=(.34, .90 - d * .3, .62), u=(-.10, -.50, .85), f=(0, -.86, -.50)), **q})
    LF = lambda g_='rest', **q: G(g_, 0., **{**dict(x=.26, y=-.06, hip=(0, -.15, .05), head=(-.28, .05, 0), at=(.52, .96, .58), u=(.10, .10, .98), f=(.3, -.8, .0)), **q})      # the key is lifted ahead of him before he straightens
    END = lambda g_='rest', **q: G(g_, 0., **{**dict(x=.14 + X0 * .6, hip=(0, -.10, .02), at=(.62, .94, .46), u=(.26, .74, .50), f=(.9, -.2, .2)), **q})
    SLAM = lambda e=0., g_='slam', **q: G(g_, e, **{**dict(x=.12, y=.20, hip=(0, -.17, .06), head=(-.34, -.10, 0), at=(.66, .98, .20), u=(.55, .80, -.10)), **q})
    LIFT = lambda e=0., g_='lift', **q: G(g_, e, **{**dict(x=-.16, y=-.10, hip=(0, -.02, -.04), head=(-.10, .08, 0), at=(.68, 1.02, .20), u=(.50, .84, .0)), **q})
    SKY = lambda d=0., g_='side', **q: G(g_, 0., **{**dict(x=-.14, y=-.08, hip=(0, -.0 - d, 0), head=(-.38, .06, 0), at=(.56, 1.54 - 1.6 * d, .24), u=(-.04, 1., .06), f=(1, 0, .2)), **q})
    PLT = lambda a=0., g_='rest', **q: G(g_, 0., **{**dict(x=.16 + X0 * .4, y=-.10 + .16 * a, hip=(0, -.12 - .03 * a, .04), head=(-.30, .06, 0), at=(.50, 1.14, .62), u=(.02, -1., .04), f=(np.cos(1.9 * a), .02, np.sin(1.9 * a))), **q})      # the key stands in the ground as in a lock; a: how far he has turned it
    # ---- spell 1: he brings the key down, then the gate
    play_('attack1', 2.40, [(0, N), (.30, G('side', x=.16, y=.10, hip=(0, -.12, 0), at=(.64, .96, .34), u=(.40, .80, .20))), (.66, UP()), (.82, UP(1.)), (.95, MD()), (1.05, DN()), (1.14, DN(-.02, u=(-.10, -.40, .85), at=(.34, .95, .62))), (1.32, LF('lift', x=.0, hip=(0, -.06, 0))), (1.42, LIFT(1., at=(.62, 1.0, .46), u=(.34, .60, .62))), (1.55, SLAM(at=(.66, 1.0, .34), u=(.50, .74, .34))), (1.66, SLAM(0., 'jolt', at=(.66, 1.0, .34), u=(.50, .74, .34))), (1.76, SLAM(at=(.66, 1.0, .32), u=(.50, .76, .30))), (2.06, END('back')), (2.40, N)], dict(strike=1.05, strike2=1.55))
    # ---- spell 2: the key goes into the ground and is turned; the ground unlocks
    play_('attack2', 2.45, [(0, N), (.36, G(x=.18, hip=(0, -.14, 0), at=(.62, 1.02, .34), u=(.24, .92, .20))), (.70, SKY(0., 'rest', at=(.56, 1.50, .30))), (.86, SKY(0., 'rest', at=(.54, 1.56, .34), u=(.30, .20, .92), f=(.9, .1, -.3), x=-.10)), (1.05, PLT()), (1.18, PLT(-.02)), (1.36, PLT(-.22, x=.14)), (1.60, PLT(1., 'back')), (1.74, PLT(.94, 'back')), (2.02, G(x=.10, at=(.58, 1.06, .56), u=(.30, -.30, .90), f=(.4, -.5, .5))), (2.45, N)], dict(strike=1.05, strike2=1.60))
    ro = lambda e, g_='open': G(g_, e, x=-.18, y=.06 * e, z=.03 * e, hip=(0, -.05, -.02), head=(-.44, .10 * e, 0), at=(.72, 1.18, .22), u=(.50, .84, .05))
    play_('howl', 2.7, [(0, N), (.46, G('slam', x=.18, hip=(0, -.17, .02), at=(.64, .92, .38), u=(.36, .86, .30))), (.90, ro(1)), (1.12, ro(-1)), (1.34, ro(1)), (1.56, ro(-1)), (1.80, ro(.5)), (2.22, G('back', x=.10 + X0)), (2.7, N)])
    play_('hit', .6, [(0, N), (.14, G('rest', x=-.10 + X0 * .3, y=.18, z=.05, hip=(0, -.05, -.05), head=(.12, -.20, .08), at=(.66, .98, .30), u=(.46, .80, .06), **(dict(op=.82, fwd=.12) if rage else dict(gate=(-.90, .02, .22), turn=(-.12, .16, .05))))), (.6, N)])
    # ==== the six later spells: the first blow falls at 1.05 s
    # 3, the gate is shut three times before their feet; then it opens
    st = [(0, N), (.40, G('back', x=.18, hip=(0, -.15, .02))), (.78, LIFT()), (.92, LIFT(1.))]
    for i, b_ in enumerate((1.05, 1.75, 2.45)): s_ = (0, .10, -.10)[i]; st += [(b_, SLAM(y=.20 + s_)), (b_ + .09, SLAM(0., 'jolt', y=.20 + s_)), (b_ + .18, SLAM(y=.20 + s_))] + ([(b_ + .44, LIFT(.4, y=-.10 - s_)), (b_ + .57, LIFT(1., y=-.10 - s_))] if i < 2 else [])
    OP = lambda e=0., **q: G('open', e, **{**dict(x=-.10, y=.04 * e, hip=(0, -.06, -.04), head=(-.34, 0, 0), at=(.74, 1.14, .16), u=(.58, .78, -.10)), **q})
    play_('great3', 5.0, st + [(3.00, SLAM(x=.20, hip=(0, -.20, .04))), (3.36, SLAM(x=.22, hip=(0, -.21, .04))), (3.55, OP(0.)), (3.80, OP(1.)), (4.05, OP(-1.)), (4.42, SLAM(x=.10)), (4.72, END('back')), (5.0, N)], mk([1.05, 1.75, 2.45, 3.55]))
    # 4, the key mows from side to side, four times; then it comes down
    def SW(e, a=1., **q):      # e -1: drawn back at his left, 1: across him
        A0 = dict(at=(.64, 1.04, .20), u=(.82, .16, -.42), f=(-.4, 0, -.9)); A1 = dict(at=(.22, .98, .62), u=(-.74, -.06, .66), f=(.6, 0, .8)); Am = dict(at=(.52, 1.0, .58), u=(.24, .0, .96), f=(-.95, 0, .25) if False else (.95, -.2, -.2)); c_ = {-1: A0, 0: Am, 1: A1}[e]; return G('side', 0., **{**dict(x=.12 + X0 * .4, y=-.44 * e * -1 * a if False else -.40 * e, hip=(0, -.14, .03), head=(-.24, .30 * e, 0)), **c_, **q})
    st = [(0, N), (.40, G('side', x=.18, y=.22, hip=(0, -.14, 0), at=(.64, 1.0, .28), u=(.66, .50, .10))), (.76, SW(-1)), (.90, SW(-1, y=.46))]
    for i, b_ in enumerate((1.05, 1.65, 2.25, 2.85)): e = 1 if i % 2 == 0 else -1; st += [(b_, SW(0)), (b_ + .15, SW(e)), (b_ + .32, SW(e, y=-.46 * e))]
    play_('great4', 5.4, st + [(3.44, UP(x=-.18)), (3.70, UP(1.)), (3.84, MD()), (3.95, DN(.02)), (4.05, DN(0., u=(-.10, -.40, .85), at=(.34, .95, .62))), (4.22, DN(.02)), (4.62, LF()), (5.02, END()), (5.4, N)], mk([1.05, 1.65, 2.25, 2.85, 3.95]))
    # 5, the roll is called: he holds the key up, the keys at his side answer; four times; then he locks the ground
    st = [(0, N), (.38, G(x=.20, hip=(0, -.16, 0), at=(.62, .98, .34), u=(.20, .95, .25))), (.84, SKY(.12, x=.06))]
    for i, b_ in enumerate((1.05, 1.85, 2.65, 3.45)): s_ = (-1) ** i * .16; st += [(b_, SKY(0., y=-.08 + s_, z=s_ * .3, hip=(s_ * .15, 0, 0))), (b_ + .16, SKY(.02, y=-.08 + s_, z=s_ * .25, hip=(s_ * .15, -.02, 0)))] + ([(b_ + .46, SKY(.12, x=.06)), (b_ + .62, SKY(.13, x=.08))] if i < 3 else [])
    play_('great5', 6.1, st + [(4.10, SKY(0., 'lift')), (4.42, SKY(0., 'lift', at=(.54, 1.56, .34), u=(.30, .20, .92), f=(.9, .1, -.3), x=-.16)), (4.65, PLT(0.)), (4.80, PLT(0.)), (5.16, PLT(1., 'back')), (5.32, PLT(.95, 'back')), (5.66, G(x=.10, at=(.58, 1.06, .56), u=(.30, -.30, .90), f=(.4, -.5, .5))), (6.1, N)], mk([1.05, 1.85, 2.65, 3.45, 4.65]))
    # 6, the gate stands open and what is behind it blows out; it falls shut; it is stamped into the ground
    st = [(0, N), (.44, SLAM(x=.14)), (.86, SLAM(x=.24, hip=(0, -.21, .05))), (1.05, OP(0.))] + [(1.30 + .28 * j, OP((-1) ** j, x=-.10 + .03 * j, y=.05 * (-1) ** j)) for j in range(5)]
    play_('great6', 6.1, st + [(2.72, OP(1.4, x=-.16, hip=(0, -.03, -.05))), (3.05, SLAM()), (3.15, SLAM(0., 'jolt')), (3.26, SLAM()), (3.62, G('back', x=.14, hip=(0, -.15, 0))), (4.06, LIFT(0., 'high')), (4.40, LIFT(1., 'high', x=-.20)), (4.55, SLAM(x=.20, hip=(0, -.22, .07))), (4.65, SLAM(0., 'jolt', x=.18, hip=(0, -.20, .06))), (4.76, SLAM(x=.20, hip=(0, -.22, .07))), (5.10, SLAM(x=.16)), (5.62, END('back')), (6.1, N)], mk([1.05, 3.05, 4.55]))
    # 7, he runs at them behind the gate: thrust of the key and blow of the gate by turns
    BK = lambda **q: G('back', 0., **{**dict(x=-.02 + X0 * .5, y=.26, hip=(0, -.10, -.05), head=(-.14, -.20, 0), at=(.62, 1.04, .16), u=(.12, .06, .98), f=(1, 0, 0)), **q}); TH = lambda **q: G('back', 0., **{**dict(x=.22, y=-.34, hip=(0, -.16, .08), head=(-.30, .28, 0), at=(.42, 1.06, .72), u=(.02, -.08, .98), f=(1, 0, 0)), **q}); RM = lambda **q: G('ram', 0., **{**dict(x=.20, y=.26, hip=(0, -.18, .10), head=(-.36, -.16, 0), at=(.66, 1.02, .22), u=(.34, .50, .74), f=(1, 0, 0)), **q}); RB = lambda **q: G('back', 0., **{**dict(x=.0, y=-.20, hip=(0, -.12, -.04), head=(-.14, .16, 0), at=(.64, 1.02, .36), u=(.24, .34, .90), f=(1, 0, 0)), **q})
    st = [(0, N), (.42, BK(x=.08)), (.82, BK(y=.34))]
    for i, b_ in enumerate((1.05, 1.70, 2.35, 3.00, 3.65)): A_, B_ = (BK, TH) if i % 2 == 0 else (RB, RM); st += ([(b_ - .20, A_())] if i else []) + [(b_, B_()), (b_ + .15, B_())]
    play_('great7', 5.1, st + [(4.20, G('back', x=.12, at=(.60, 1.0, .50), u=(.22, .40, .88), f=(1, 0, 0))), (4.62, END()), (5.1, N)], mk([1.05, 1.70, 2.35, 3.00, 3.65]))
    # 8, the last bell: the key down, the key up, the gate down, and the key with all his weight while the gate stands open
    play_('great8', 5.7, [(0, N), (.30, G('side', x=.16, y=.10, hip=(0, -.12, 0), at=(.64, .96, .34), u=(.40, .80, .20))), (.66, UP()), (.84, UP(1.)), (.95, MD()), (1.05, DN(.02)), (1.16, DN(0., u=(-.10, -.40, .85), at=(.34, .95, .62))), (1.52, LF('side', x=.12)), (1.84, SKY(.12, x=.08)), (2.10, SKY()), (2.28, SKY(.02)), (2.70, LIFT(0., 'high', at=(.66, 1.10, .24), u=(.40, .90, .06))), (3.00, LIFT(1., 'high')), (3.15, SLAM(x=.20, hip=(0, -.21, .07))), (3.25, SLAM(0., 'jolt')), (3.38, SLAM()), (3.74, UP(0., 'back')), (3.98, UP(1., 'side')), (4.09, MD()), (4.20, DN(.05, x=.42)), (4.30, DN(.03, x=.41, u=(-.10, -.40, .85), at=(.34, .94, .62))), (4.44, DN(.05, x=.42)), (4.86, LF()), (5.28, END()), (5.7, N)], mk([1.05, 2.10, 3.15, 4.20]))

    # ==== down, and up again
    pad(sk, M); OWN = {}
    for q in M.parts:
        w = q.w.argmax(1)
        for i in np.unique(w): OWN.setdefault(sk.names[i], []).append((q.v[w == i] - sk.pos[i])[::3 if (w == i).sum() > 60 else 1])
    OWN = {n: np.concatenate(v) for n, v in OWN.items()}; now['floor'] = True
    def align(a, b): ax = np.cross(a, b); n_ = np.linalg.norm(ax); return rot(ax / n_, np.arctan2(n_, a @ b)) if n_ > 1e-7 else np.eye(3)
    HL_ = {}
    for b in [n for n in sk.names if n.startswith(('khoa', 'treo')) and n.endswith('_1') or n in ('xichL1', 'xichR1')]:
        base = b[:-1]; v_ = np.concatenate([OWN[n] + sk.at(n) for n in OWN if n.startswith(base) and n[len(base):].isdigit()]); HL_[b] = (max(sk.at(b)[1] - v_[:, 1].min(), .05), min(np.ptp(v_[:, 0]), np.ptp(v_[:, 2])) / 2)
    def lay(p):
        """What hangs lies down when there is no room left under it; the cloth spreads on the ground."""
        for b, (L_, r_) in HL_.items():
            o = p.glob(b)[1]; room = (o[1] - r_ * .8 - (.17 if b[0] == 'k' else .24)) / L_
            if room < 1: an = np.arccos(np.clip(room, -.10, 1)); d = o - p.glob('hips')[1]; d = A(d[0], 0, d[2]) if np.hypot(d[0], d[2]) > .05 else A(0, 0, 1); p.face(b, rot(unit(np.cross(A(0, -1, 0), d)), an))
        for b in ['sk%d%s' % (i, c_) for i in range(6) for c_ in 'ab']:
            if b not in OWN: continue
            G1, o = p.glob(b); y_ = lambda R_: ((OWN[b] @ R_.T)[:, 1] + o[1]).min(); fl = .10 if b[-1] == 'a' else .16
            if y_(G1) > fl: continue
            i = int(b[2]); d = p.glob('hips')[0] @ A(np.sin((i + .5) / 6 * TAU), 0, np.cos((i + .5) / 6 * TAU)); e_ = G1 @ A(0, -1, 0); hz = unit(A(e_[0], 0, e_[2]) + .6 * unit(A(d[0], 0, d[2]))); to = lambda x: align(unit(e_), unit(unit(e_) * (1 - x) + (hz + A(0, .35, 0)) * x)) @ G1; l_, h_ = 0., 1.
            for _ in range(9): x = (l_ + h_) / 2; l_, h_ = (l_, x) if y_(to(x)) > fl else (x, h_)
            p.face(b, to(h_))
        return p
    F_ = lambda **q: pose_(False, **q)
    STR_ = lambda P_, **q: P_(**{**dict(x=-.14, y=.12, z=.05, hip=(0, -.05, -.06), hr=(-.04, .06, 0), head=(-.06, -.18, .08), at=(.68, 1.02, .28), u=(.50, .78, .05)), **q})
    # phase: he drags the gate before him and goes down behind it; something beats on it from within; at 1.3 s it bursts, and the leaves are flung back over his shoulders
    HID = lambda d=0., **q: F_(**{**dict(x=.20 + d, y=.10, hip=(0, -.30 - d * .3, .0), hr=(.05, 0, 0), head=(.06, 0, 0), at=(.66, .86, .34), u=(.50, .80, .10), gate=(-.30, .004, .72), turn=(-.02 + d, 0, 0)), **q})
    BRS = (lambda d=0., **q: PO(**{**dict(x=-.24 + d, hip=(0, -.02, -.02), head=(-.40, 0, 0), at=(.74, 1.26, .16), u=(.60, .78, .0), rh=(-.80, 1.32, .16), ra=(-.7, .7, .3), op=1.42, fwd=-.24), **q})) if rage else (lambda d=0., **q: PO(**{**dict(x=-.16 + d, hip=(0, -.05, -.02), head=(-.40, 0, 0), at=(.74, 1.16, .20), u=(.60, .78, .0), gate=(-.34, .004, .72), turn=(0, 0, 0), ajar=1.25, hold=0., rh=(-.78, 1.24, .14), ra=(-.7, .6, .4)), **q}))
    PK = [(0, F_()), (.20, STR_(F_)), (.52, F_(x=.16, hip=(0, -.14, 0), gate=(-.52, .06, .50), turn=(-.05, .06, 0))), (.82, HID()), (.94, HID(.05, ajar=.10)), (1.04, HID(.0)), (1.16, HID(.06, ajar=.16)), (1.30, HID(.02, ajar=.04)), (1.37, HID(.02, ajar=.06)), (1.54, BRS(.10, hip=(0, -.12, 0), **(dict(wing=.62, op=1.2, fwd=.5) if rage else dict(ajar=1.0, hold=.2)))), (1.70, BRS()), (1.82, BRS(.04, y=.05)), (2.08, BRS(.08, y=-.04) if rage else G('slam', x=.06, hold=.6, ajar=.25)), (2.4, N)]
    TP, KP = [q / 2.4 for q, _ in PK], [v for _, v in PK]
    def phase(t): now.update(t=t * 2.4, beats=[.94, 1.16], secs=2.4); return lay(show(feet(t, TP, KP, kf(t, TP, KP))))
    C.bake('phase', phase, 2.4, False)
    # die: the fire in the lock goes out. The key slips from his hand, his knees give, he sits down; the gate falls, for the first time with nobody behind it
    DS = 4.2; SITH = -(J_ := h.J['hips'][1] / k) + .225
    SIT = lambda d=0., **q: PO(**{**dict(x=.10 + d, y=.03, z=.02, hip=(.0, SITH, -.26), hr=(-.06, 0, 0), head=(.10, .04, .03), L=(.18, .50, .01, -.15), R=(.20, .36, .01, -.10), at=(.62, .74, .34), u=(.40, -.40, .80), rh=(-.60, .62, .0), op=.35, fwd=-.10, st=.40, hold=0.), **q})
    DK = [(0, N), (.24, STR_(PO)), (.62, G(x=.20 + X0 * .4, y=-.05, z=-.03, hip=(0, -.14, -.02), head=(.10, .1, .08), at=(.62, .88, .46), u=(.40, .30, .84), **(dict(op=.75) if rage else {}))), (1.02, G(x=.30, hip=(.01, -.20, .0), head=(.06, .06, .05), at=(.60, .80, .46), u=(.36, -.30, .86), **(dict(op=.55, rh=(-.60, .80, .34), ra=(-.2, -.5, .8)) if rage else {}))), (1.40, G(x=.30, z=.03, hip=(.01, -.38, -.10), head=(.12, -.04, -.03), at=(.60, .74, .42), u=(.40, -.40, .80), hold=0., rh=(-.60, .74, -.02), ra=(-.2, -.5, .8), **(dict(op=.42) if rage else {}))), (1.96, SIT(.12)), (2.12, SIT(-.02, head=(-.12, .04, .03))), (2.36, SIT(.02)), (2.80, SIT(.06, head=(.24, .07, .06))), (3.24, SIT(.12, head=(.46, .10, .10))), (3.50, SIT(.10, head=(.42, .10, .10))), (DS, SIT(.11, head=(.44, .10, .10)))]
    TD, KD_ = [q / DS for q, _ in DK], [v for _, v in DK]; free_ = {}
    lowest = lambda G_, o, b: ((OWN[b] @ G_.T)[:, 1] + o[1]).min()
    KEYT, GATT = 1.10, (1.55 if not rage else 1.70)
    def fallen(t, loose=True):
        now.update(t=t, beats=[.24, 2.0], both=float(1.3 < t < 2.0), secs=DS, live=float(smooth(3.3, 2.2, t))); now['sat'] = float(smooth(1.4, 2.0, t)); v = kf(t / DS, TD, KD_); p = show(feet(t / DS, TD, KD_, v))
        for S, e, r_ in (('L', 1, KEYT), ('R', -1, 1.25 if rage else 1.75)):
            q1 = smooth(r_ + .02, r_ + .75, t)
            if q1 > 0: p = mixp(p, m.hand(twin(p), S, (e * .58, max(.80 - .66 * smooth(r_ - .1, 2.0, t), .14), .14 if e > 0 else -.02), (e * .9, -.1, -.4), along=(e * .25, -.12, 1), palm=(-.2 * e, -1, 0), curl=.45), q1)
        if loose:
            for b, (t0, T, to, G1) in FALL.items():
                if t < t0 or b not in free_: continue
                G0, o0 = free_[b]; x = float(np.clip((t - t0) / T, 0, 1)); G_ = slerp(G0, G1, x ** 1.8); to_ = A(*to) * k; o = A(o0[0] + (to_[0] - o0[0]) * x, 0, o0[2] + (to_[2] - o0[2]) * x); s_ = t - t0; y_ = o0[1] - 5.5 * s_ * s_; o[1] = max(y_, .004 - lowest(G_, A(0, 0, 0), b)); put(p, b, G_, o)
            if not rage and t > GATT:
                Gg, o = eul(*g_(kf(GATT / DS, TD, KD_), 'turn')), g_(kf(GATT / DS, TD, KD_), 'gate') * k; x = float(np.clip((t - GATT) / .95, 0, 1)); Gg = slerp(Gg, rot((0, 1, 0), -.10) @ flat, x ** 1.9); o = o + A(0, 0, .10 * k) * x; own = {'cong': Gg @ A(W, 0, 0), 'cong2': Gg @ A(-W, 0, 0)}; o[1] = .004 - min(lowest(Gg, A(0, q_[1], 0), n) for n, q_ in own.items())
                for n, q_ in own.items(): put(p, n, Gg, o + q_)
                put(p, 'sang', Gg, o)
        return lay(p) if loose else p
    FALL = {}; flat = rot((1, 0, 0), PI / 2)
    for b, t0 in (('itemL', KEYT), ('cong', GATT), ('cong2', GATT)): free_[b] = fallen(t0, False).glob(b)
    q_ = OWN['itemL']; ax_ = A(0, 0, 1.); G0 = free_['itemL'][0]; G_ = align(G0 @ ax_, unit(A(.30, 0, .95))) @ G0; best = min((abs((G_ @ rot((0, 0, 1), a) @ A(0, 1, 0))[1]), a) for a in np.linspace(0, TAU, 72, endpoint=False)); FALL['itemL'] = (KEYT, .60, (.86, 0, .50), G_ @ rot((0, 0, 1), best[1]))
    if not rage:      # both leaves together, as one gate, over its foot
        pass
    else:      # the wings come off his back and lie to either side of him
        for e, nm in ((1, 'cong'), (-1, 'cong2')): Gf = rot((0, 1, 0), -e * .95) @ rot((1, 0, 0), -PI / 2); w_ = Gf @ (A(e * W, 0, 0) - PIV(e, k, W)) / k; FALL[nm] = (GATT + .12 * (e < 0), .90, tuple(A(e * .42, 0, -.62) + w_), Gf)
    C.bake('die', lambda t: fallen(t * DS), DS, False)
    sk.meta['speed'] = dict(walk=wv, run=rv); lights = [dict(bone='head', off=[0, .20 * k, .42 * k], col='ffa640', range=2.8, power=.8)] + ([dict(bone='chest', off=[0, .1 * k, .45 * k], col='ff9a3a', range=4.4, power=1.0), dict(bone='chest', off=[0, .25 * k, -.55 * k], col='ff9a3a', range=5.0, power=1.2)] if rage else [])
    return finish(name, sk, M, C, ('3d2c20', '5a5d66', '6b665e', 'ffb648', '26242b', 'c79a48'), sk.meta['speed'], 5.2 if rage else 4.2, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, feet=['footL', 'footR', 'toeL', 'toeR']))
