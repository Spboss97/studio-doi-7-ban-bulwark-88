"""The Gatekeeper (trum_gac), last door before the tower: when the tower was shut he was told to let nobody by, and he took the gate off its hinges and carries it, so that there is no way in but past him.
His head is the lock of that gate, a padlock with a keyhole and no face. In his left fist the great key, at his hip the keys of all who are dead and will not come home; the tags on them are worn smooth.
The second body (trum_gac_2): the gate has opened. Its two leaves stand at his shoulders, the light that was shut in falls out of him, the shackle of his head has sprung, and the keys hang in rows from the leaves."""
from bosses import *
from beasts import _orb
from human import Human
from moves import Mover, kf, wave, pulse

OAK, IRON_, STONE_, LIGHT_, CLOTH_, BRASS_, SKIN_ = hexc('4a3a2c'), hexc('5a5d66'), hexc('b4ac9a'), hexc('ffe2a0'), hexc('6c6076'), hexc('a98a4e'), hexc('77706c')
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


def leaf(k, e, W, seed, rage):
    """One leaf of the gate, e = 1 his left one: it reaches from x = 0 (the seam) to x = e W (the hinges), its foot at y = 0, its outer face to +z. A pointed arch over both. Everything in metres."""
    g = np.random.default_rng(seed); HS, HT = 1.50 * k, 2.06 * k; top = lambda x: HS + (HT - HS) * np.sqrt(np.clip(1 - (np.abs(x) / W) ** 1.7, 0, 1)); q = []; T = .050 * k; n = 5
    for i in range(n):      # planks
        x0, x1 = (W * i / n + .0035 * k), (W * (i + 1) / n - .0035 * k); xs = np.linspace(x1, x0, 7); foot = -.0 + .012 * k * g.random(); out = np.concatenate([[(x0, foot), (x1, foot + .006 * k * g.random())], np.stack([xs, top(xs)], 1)]); p = slab(out * (e, 1), T * g.uniform(.9, 1.05), .006 * k)
        nz = fbm(p.v * (6, .55, 6) + 13. * i + seed, 3.); kn = smooth(.68, .75, fbm(p.v * (2.2, 1.3, 1) + 5. * i, 3.)); p.col = OAK * (.45 + 1.0 * nz[:, None]) * g.uniform(.85, 1.15); p.col = mix(p.col, hexc('8d8576'), smooth(.55, .30, p.v[:, 1] / k) * .35 * nz); p.col = mix(p.col, hexc('171210'), .6 * kn); p.stuff = np.full(len(p.v), WOOD); q.append(p)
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
    q.append(iron(join(strap), 2. * seed))
    for i, y in enumerate(np.arange(.05, 1.55, .155)):      # what came out of the wall with the hinges
        if g.random() < .16 or (e > 0 and not rage): continue      # by his head the wall has broken away, so that the lock is seen
        s_ = A(g.uniform(.07, .15), g.uniform(.055, .082), g.uniform(.07, .10)) * k; c = Clay(-s_ * 1.3, s_ * 1.3, .008 * k); c.block((0, 0, 0), s_, .012 * k, 0); hewn(c, .012 * k, 3.4 / k * 1.9, .006, 3., .04, i + seed * 7.); p = c.part(420, stuff=STONE); p.col = STONE_ * (.45 + .85 * fbm(p.v + i, 5.)[:, None]); q.append(p.map(rot((0, 0, 1), g.normal() * .07) @ rot((0, 1, 0), g.normal() * .12), (e * (W * 1.03 + s_[0] * .75), y * k, g.normal() * .012 * k)))
    return q, top


@boss
def trum_gac(): return keeper('trum_gac')


@boss
def trum_gac_2(): return keeper('trum_gac_2', True)


def keeper(name, rage=False):
    h = Human(3.30, wide=1.52, belly=.16, limb=1.52, headk=1.13, leg=.86, arm=1.30, seed=111); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; P = lambda x, y, z: A(x, y, z) * k; U = lambda x, y, z: A(x * k, up(y), z * k); H0 = J['head']; hk = h.hk * 1.62; g = np.random.default_rng(11); z = k * h.limb; W = .52 * k
    for c in (h.trunk, h.body): c.ball(U(0, 1.36, -.115), A(.215, .165, .150) * k, .07 * k)      # the hump: he has carried it for long
    # ---- the man: ash-coloured skin, sackcloth, bare feet in irons
    h.trousers(col='3a3540', low=.14, amp=.8, tris=8000); h.boots(.20, '4a4448', straps=1, buckle=IRON_, grow=.012 * k)
    h.shirt(.012 * k, .60, .020 * k, .30, col='ffffff', amp=1.4, tris=20000, open_neck=1.49); p = M.parts[-1]; p.col = CLOTH_ * (.40 + .75 * fbm(p.v, 5.)[:, None]); p.col = mix(p.col, hexc('2a2630'), smooth(.50, .72, fbm(p.v + 3., 3.)) * .6)
    d, d2 = h.d, h.d2; S_, E, H_ = J['arm'], J['fore'], J['hand']; X = np.linalg.norm(H_ - E); a_ = Clay(np.minimum(E, H_) - .16 * k, np.maximum(E, H_) + .16 * k, .007 * k); a_.cone(E, H_ + d2 * .01 * k, .044 * z, .031 * z, 0); a_.ball(E + d2 * .10 * k, A(.040, .070, .040) * z, .03 * k); q = a_.part(4200, stuff=SKIN); q.col = SKIN_ * (.55 + .7 * fbm(q.v, 11.)[:, None]); M.add(q, ['armL', 'foreL', 'handL'], eps=.03, soft=8, mirror=True); h.hands('6d6662', glove=True, grow=.006 * k, tris=5000)
    c = Clay(np.minimum(E, H_) - .16 * k, np.maximum(E, H_) + .16 * k, .006 * k); c.cone(E + d2 * X * .56, E + d2 * X * .92, .044 * z, .040 * z, 0); c.cone(E + d2 * X * .54, E + d2 * X * .60, .050 * z, .050 * z, .006); c.cone(E + d2 * X * .88, E + d2 * X * .94, .047 * z, .047 * z, .006); M.add(iron(c.part(3600, stuff=METAL), 2.), 'foreL', soft=0, mirror=True)
    for s_, S0 in ((1, 'L'), (-1, 'R')):      # shackles, and what is left of their chains
        m_ = A(s_, 1, 1); o = (E + d2 * X * .93) * m_ + P(0, -.030, -.055); q, t = links([o, o + P(0, -.24, 0)], .034 * k, .0085 * k, n=12, sides=6, col=IRON_ * 1.1); hung(sk, M, 'xich' + S0, 'fore' + S0, o, .24 * k, _orb((0, 0, 0), .001, 4, (1, 1, 1), stuff=METAL, col=IRON_), n=3, chain=(q, t))
    # ---- the long coat, open in front over a tabard; both worn through at the hem
    rag = lambda Q: .07 * k * np.sin(Q * 5 + 1) + .045 * k * np.sin(Q * 13) + .02 * k * np.sin(Q * 29)
    h.skirt(up(1.06), .20, .13 * k, 9, .020 * k, 'ffffff', grow=.030 * k, rows=36, cols=150, thick=.014, a0=.50, a1=TAU - .50, edgefn=rag); p = M.parts[-1]; p.col = CLOTH_ * (.36 + .75 * fbm(p.v, 4.)[:, None]); p.col = mix(p.col, hexc('241f28'), smooth(.95, .15, p.v[:, 1] + .3 * fbm(p.v, 5.)) * .75)
    h.skirt(up(1.05), .26, .07 * k, 4, .012 * k, 'ffffff', grow=.042 * k, rows=34, cols=44, thick=.012, a0=-.42, a1=.42, edgefn=rag); p = M.parts[-1]; p.col = hexc('8c8272') * (.42 + .75 * fbm(p.v, 5.)[:, None]); p.col = mix(p.col, hexc('3a332c'), smooth(1.0, .25, p.v[:, 1] + .35 * fbm(p.v, 4.)) * .8)
    _, pb, nb = h.band(h.trunk, up(1.045), .070 * k, .018 * k, '2c2320', ['hips', 'spine'], lift=.044 * k); h.buckle(pb[0], nb[0], .060 * k, IRON_ * 1.3, 'hips', round_=False)
    # ---- on his breast the plate of the lock: a keyhole as long as a forearm
    c = h.trunk.like(); c.d -= .034 * k; x, y, zz = c.grid(); c.d = np.maximum(c.d, np.float32(np.maximum(np.maximum(np.abs(x) - .165 * k, y - up(1.415)), np.maximum(up(1.090) - y, .02 - zz)))); q = iron(c.part(9000, stuff=METAL), 3.); q.col *= .75; M.add(q, ['chest', 'spine'], eps=.05, soft=10); DZ = lambda xx, yy: float(h.trunk.hit(U(xx, yy, .33)[None], A(0, 0, -1)[None], .040 * k)[0][2])
    ko = keyhole(.046, .150); cz = 1.300; q = slab(ko * k, .012 * k, .003 * k); q.v = q.v + 0; q.v[:, 2] += np.array([DZ(vx / k, cz + vy / k) for vx, vy in q.v[:, :2]]) + (.000 if True else 0); q.v[:, 1] += up(cz); q = lit(q, .27) if rage else q
    if not rage: q.stuff = np.full(len(q.v), BONE); q.col = np.tile(hexc('0a0908'), (len(q.v), 1))
    M.add(q, ['chest', 'spine'], eps=.05, soft=4); rim = keyhole(.056, .166, 40); rim = np.stack([np.interp(np.linspace(0, 1, 70, endpoint=False), np.linspace(0, 1, len(rim) + 1), np.r_[rim[:, i], rim[:1, i]]) for i in (0, 1)], 1); M.add(iron(tube(np.stack([U(a, cz + b, 0) * (1, 1, 0) + A(0, 0, DZ(a, cz + b) + .004 * k) for a, b in rim]), .0105 * k, 8, closed=True, stuff=METAL), 1., .2), ['chest', 'spine'], eps=.05, soft=4)
    M.add(join([_orb(A(*U(x_, y_, 0)[:2], DZ(x_, y_) + .006 * k), .014 * k, 10, (1, 1, .7), stuff=METAL, col=BRASS_ * .8) for x_ in (-.142, .142) for y_ in (1.115, 1.205, 1.295, 1.385)]), ['chest', 'spine'], eps=.05, soft=4)
    # ---- the chain of the gate goes twice round him, over the hump and under the arms
    for j, (ya, yb, ph) in enumerate(((1.44, 1.12, .9), (1.44, 1.12, -.9))):
        a = np.linspace(0, TAU, 60, endpoint=False); pts = []
        for b in a: yy = (ya + yb) / 2 + (ya - yb) / 2 * np.cos(b - ph * 1.0) * .95; dr = A(np.sin(b), 0, np.cos(b)); pts.append(h.trunk.hit((dr * .62 * k + A(0, up(yy), 0))[None], -dr[None], .052 * k if abs(b - PI) > 2.2 or True else 0)[0])
        pts = np.array(pts + pts[:1]); [pts.__setitem__(slice(1, -1), (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4) for _ in range(3)]; q, _t = links(pts, .040 * k, .0105 * k, n=12, sides=6, col=IRON_ * .95); M.add(iron(q, 5. + j), ['chest', 'spine'], eps=.05, soft=6)
    # ---- a short mantle of sacking over the hump, torn
    h.cape(up(1.455), up(.94) if not rage else up(.78), 2.7, .13 * k, '6c6076', 8, .018 * k, lift=.050 * k, rows=30, cols=80, thick=.012, segs=4, tatter=.16 * k, stiff=.8, ways=5, bottom=lambda u: .05 * k * np.sin(u * 9)); p = M.parts[-1]; p.col = hexc('5a4f45') * (.45 + .8 * fbm(p.v, 5.)[:, None]); p.col = mix(p.col, hexc('201b18'), smooth(.5, .72, fbm(p.v + 2., 3.)) * .5)
    b_ = np.arange(44) / 44 * TAU; M.add(iron(tube(np.stack([np.sin(b_) * .128, 1.468 - .030 * np.cos(b_), np.cos(b_) * .112 - .016], 1) * (k, 0, k) + np.stack([0 * b_, up(1.468) - .030 * k * np.cos(b_), 0 * b_], 1), .026 * k, 12, closed=True, stuff=METAL), 7.), ['chest', 'neck'], eps=.05, soft=4)
    # ---- the head: the padlock of the tower
    he = Clay((-.20, -.10, -.14), (.20, .26, .16), .0055); he.block((0, .075, .0), (.128, .118, .072), .022, 0); he.cone((0, -.06, .0), (0, -.02, 0), .070, .085, .02); x, y, zz = he.grid(); he.d = np.minimum(he.d, np.float32(np.maximum(np.maximum(np.abs(x) - .138, np.abs(np.abs(y - .075) - .100) - .012), np.abs(zz) - .082))); q = [iron(he.part(11000, stuff=METAL), 9., .5)]
    r_, h_ = (.030, .082) if not rage else (.040, .100); hole = slab(keyhole(r_, h_) + (0, .105), .010, .002).map(None, (0, 0, .0745)); hole = lit(hole, .30 if rage else .26); q.append(hole); ro = keyhole(r_ + .009, h_ + .011, 40) + (0, .105); ro = np.stack([np.interp(np.linspace(0, 1, 60, endpoint=False), np.linspace(0, 1, len(ro) + 1), np.r_[ro[:, i], ro[:1, i]]) for i in (0, 1)], 1); q.append(tube(np.column_stack([ro, np.full(60, .078)]), .0062, 8, closed=True, stuff=METAL, col=BRASS_)); q += [_orb((e * .108, y_, .080), .011, 10, (1, 1, .7), stuff=METAL, col=BRASS_) for e in (1, -1) for y_ in (-.020, .172)]
    h.sk; M.add(join(q).map(None, H0, hk), 'head', soft=0); sk.add('quai', 'head', H0 + A(-.082, .19, 0) * hk, H0 + A(-.082, .40, 0) * hk, .03); pad(sk, M); a = np.linspace(PI, 0, 26); lift_ = .0 if not rage else .085; arc = [(-.082, .10, 0)] + [(np.cos(b) * .082, .265 + np.sin(b) * .105, 0) for b in a] + [(.082, .175 if rage else .10, 0)]; sh = iron(tube(np.array(arc), .0235, 14, n=46, stuff=METAL), 4., .3); M.add(sh.map(None, H0 + A(0, lift_, 0) * hk, hk), 'quai', soft=0)
    # ---- the gate
    if True:
        for e, nm in ((1, 'cong'), (-1, 'cong2')):
            o = A(e * W, 0, .62 * k); sk.add(nm, 'chest', o, o + A(0, 1.5 * k, 0), .05); pad(sk, M); q, top = leaf(k, e, W, 3 + e, rage)
            if e == -1:      # the plate of the lock sits on this leaf and reaches over the seam
                pl = slab(np.array([(-.150, .86), (.050, .86), (.066, .90), (.066, 1.10), (.050, 1.14), (-.150, 1.14), (-.166, 1.10), (-.166, .90)]) * k, .020 * k, .004 * k).map(None, (0, 0, .040 * k)); pl.stuff = np.full(len(pl.v), METAL); q.append(iron(pl, 8., .4)); kh = slab((keyhole(.026, .080) + (-.050, 1.03)) * k, .008 * k, .002 * k).map(None, (0, 0, .052 * k)); q.append(lit(kh, .24)); q += [_orb((x_ * k, y_ * k, .052 * k), .013 * k, 9, (1, 1, .7), stuff=METAL, col=BRASS_ * .8) for x_ in (-.142, .042) for y_ in (.888, 1.112)]
            seam = box((e * .003 * k, 1.0 * k, 0), (.006 * k, 1.90 * k, .030 * k), None, .001); q.append(lit(seam, .26)) if e == 1 or rage else None
            if rage: ed = tube([[-e * .002 * k, .04 * k, 0], [-e * .002 * k, 1.98 * k, 0]], .014 * k, 8, n=12); q.append(lit(ed, .26))
            M.add(join(q).map(None, A(0, 0, .62 * k)), nm, soft=0)
            if rage:      # keys in rows under the iron bar of the arch, before the wood
                for i, x_ in enumerate((.16, .34, .53, .72, .90)):
                    t0 = A(e * x_ * W, top(x_ * W) - .035 * k, .62 * k + .075 * k); dl = (.30, .52, .24, .44, .20)[i] * k; q, t = links([t0, t0 - A(0, dl, 0)], .022 * k, .0058 * k, n=10, sides=5, col=IRON_ * 1.1); hung(sk, M, 'treo%s%d_' % (nm, i), nm, t0, dl, key((.27, .23, .30, .25, .28)[i] * k, .0125 * k, (BRASS_ * 1.15, IRON_ * 1.3, hexc('8a5a3a'))[(i + (e > 0)) % 3], (i + (e > 0)) % 3, 40 + i), n=2, chain=(q, t))
    if rage:      # the yoke on his hump that bears the two leaves: a beam, two posts with the hinges, four stays
        c0 = J['chest']; Y = lambda x, y, z_: c0 + P(x, y, z_); by = [tube([Y(-.29, .22, -.34), Y(0, .25, -.36), Y(.29, .22, -.34)], .032 * k, 10, n=12, stuff=METAL)]
        for e in (1, -1): by += [tube([Y(e * .25, -.42, -.34), Y(e * .25, .46, -.34)], .030 * k, 12, n=8, stuff=METAL), tube([Y(e * .25, .22, -.34), Y(e * .16, .20, -.16), Y(e * .12, .16, -.02)], .026 * k, 10, n=10, stuff=METAL), tube([Y(e * .25, -.30, -.34), Y(e * .13, -.24, -.10)], .024 * k, 10, n=8, stuff=METAL)] + [lathe(np.array([(0, .05), (.046, .04), (.046, -.04), (0, -.05)]) * k, 14, stuff=METAL).map(None, Y(e * .25, y_, -.34)) for y_ in (-.36, .10, .40)]
        M.add(iron(join(by), 12.), 'chest', soft=0)
    # ---- the ring of keys: at his hip; later in his fist
    def ringkeys(bone, c, n, r, size, drop=0.):
        a = np.arange(40) / 40 * TAU; M.add(iron(tube(c + np.stack([np.cos(a) * 0 + .02 * k * np.sin(a), np.sin(a) * r - r, np.cos(a) * r], 1), .0125 * k, 9, closed=True, stuff=METAL), 3., .3), bone, soft=0)
        for i, b in enumerate(np.linspace(-1.05, 1.05, n)): o = c + A(.02 * k * -np.cos(b), -r - r * np.cos(b), r * np.sin(b)); L = size * (1 - .30 * abs(np.sin(i * 2.4))) * k; hung(sk, M, 'khoa%d_' % i, bone, o, .025 * k, key(L, .0135 * k, (BRASS_ * 1.15, IRON_ * 1.35, hexc('8a5a3a'))[i % 3], i % 3, i).map(rot((0, 1, 0), PI / 2 + .35 * np.sin(i * 1.7))), n=1)
    M.add(iron(tube([U(.20, 1.045, .10), U(.33, 1.075, .11), U(.415, 1.050, .12), U(.410, 1.018, .12)], .013 * k, 9, n=16, stuff=METAL), 3., .3), 'hips', soft=0)      # a hook on the belt
    ringkeys('hips', U(.410, 1.040, .12), 9, .125 * k, .40)
    # ---- the great key: its bow is the pommel, its bit a hammer with three teeth
    L = 1.62 * k; kk = key(L, .030 * k, IRON_ * 1.05, 0, 5, 14); kk = iron(kk, 6., .5); ex = [box((.120 * k, -L * .905, 0), (.030 * k, L * .20, .075 * k), None, .008 * k, stuff=METAL, col=IRON_ * .8), box((.255 * k, -L * .955, 0), (.060 * k, L * .085, .080 * k), None, .010 * k, stuff=METAL, col=IRON_ * .8), box((.235 * k, -L * .855, 0), (.050 * k, L * .060, .080 * k), None, .010 * k, stuff=METAL, col=IRON_ * .8), box((-.050 * k, -L * .905, 0), (.055 * k, L * .11, .070 * k), None, .010 * k, stuff=METAL, col=IRON_ * .8)] + [lathe(np.array([(.020, .018), (.032, .012), (.032, -.012), (.020, -.018)]) * k, 14, stuff=METAL, col=BRASS_).map(None, (0, -L * f_, 0)) for f_ in (.27, .50, .74)]
    wrap = tube(np.stack([np.cos(t_ := np.linspace(0, TAU * 12, 200)) * .0225, np.linspace(-.44, -.62, 200) * 1.62 / 1.62, np.sin(t_) * .0225], 1) * k, .0065 * k, 5, stuff=LEATHER, col=hexc('2c211b')); kk = join([kk] + [iron(q, 6., .5) if i < 4 else q for i, q in enumerate(ex)] + [wrap]); h.held(kk.map(rot((1, 0, 0), PI), (0, -.53 * k, 0)), 'L')
    for q in sk.springs:
        if q['root'].startswith(('khoa', 'treo', 'xich')): q['kind'] = 'hair'
    sk.shield('root', (0, -30, -1), (0, -30, 1), 30.06); return motion(h, k, sk, M, name, rage, W)


def pose_(x=0., y=0., z=0., hip=(0, -.05, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.10, .16, 0, 0), R=(.10, -.10, 0, 0), at=(.50, .92, .30), u=(.30, .92, .12), f=(1, 0, .2), gate=(-.86, 0., .22), turn=(0, 0, 0), op=0., rh=(-.62, .95, .20), ra=(-.3, .1, 1)):
    """at, u: the left fist and where the bit of the key points; f: where its teeth look. gate: the foot of the seam, turn: how the gate leans and turns; op: how far the leaves stand open; rh, ra: the right hand when it is free."""
    return np.array([x, y, z, *hip, *hr, *head, *L, *R, *at, *u, *f, *gate, *turn, op, *rh, *ra], float)


def motion(h, k, sk, M, name, rage, W):
    m = Mover(h, .16 if rage else .62); C = Clips(sk)
    def put(p, b, G1, o): p.face(b, G1); Gr, r0 = p.up(b); p.t[b] = Gr.T @ (o - r0) - sk.off(b)

    def show(v):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', *v[12:16], .30); m.leg(p, 'R', *v[16:20], .34)
        Gg = eul(v[32], v[33], v[34]); o = A(*v[29:32]) * k
        if not rage:
            for e, nm in ((1, 'cong'), (-1, 'cong2')): put(p, nm, Gg @ rot((0, 1, 0), 0.), o + Gg @ A(e * W, 0, 0))
        else:      # each leaf turns on the hinge of a shoulder that is no longer there
            Gc, oc = p.glob('chest')
            for e, nm in ((1, 'cong'), (-1, 'cong2')): Gl = rot((0, 1, 0), e * v[35]) @ rot((0, 0, 1), -e * .10) @ rot((1, 0, 0), -.06); s_ = oc + Gc @ (A(e * .25, .10, -.34) * k); put(p, nm, Gl, s_ + Gl @ A(e * W, -1.02 * k, 0))
        m.grip(p, 'L', v[20:23], unit(v[23:26]), unit(v[26:29]), elbow=(.90, -.35, -.40))
        if not rage: m.grip(p, 'R', (o + Gg @ A(-.42 * W, .95 * k, -.125 * k)) / k, Gg @ A(0, 1, 0), Gg @ A(0, 0, 1), elbow=(-.9, -.3, -.5), own=False)
        else: m.hand(p, 'R', v[36:39], (-.9, -.35, -.4), along=v[39:42], palm=(0, .6, .8), curl=.35)
        return m.skirts(p)
    def idle(t):
        b = wave(t); s_ = wave(t, 1, .2)
        if not rage: return show(pose_(x=.10 + .02 * b, y=.06 * s_, z=.010 * s_, hip=(.010 * s_, -.075 - .006 * b, .0), head=(-.10 + .03 * b, .10 + .14 * wave(t, 1, .35), .06 * s_), at=(.50, .84 + .010 * b, .34), u=(.34, .90, .10), gate=(-.86, .004, .22), turn=(-.05, .10, .03)))
        return show(pose_(x=-.06 + .02 * b, y=.04 * s_, hip=(.008 * s_, -.02 - .004 * b, 0), head=(.02, .10 * wave(t, 1, .35), 0), at=(.56, .98 + .012 * b, .26), u=(.42, .88, .16), op=.62 + .05 * s_, rh=(-.60, 1.04 + .012 * b, .34), ra=(-.5, .25, .8)))
    for n_, s_ in (('idle', 4.8), ('walk', 1.4), ('run', .9)): C.bake(n_, idle, s_)
    for n_ in ('attack1', 'attack2', 'howl', 'hit', 'die'): C.bake(n_, idle, 1., False)      # a draft of the shape: the moves come when it has been seen
    sk.meta['speed'] = dict(walk=1.2, run=3.8); lights = [dict(bone='head', off=[0, .10 * k, .30 * k], col='ffe2a0', range=2.4, power=.5)] + ([dict(bone='chest', off=[0, .1 * k, .45 * k], col='ffe2a0', range=4.4, power=1.1), dict(bone='chest', off=[0, .25 * k, -.55 * k], col='ffe2a0', range=4.6, power=1.2)] if rage else [])
    return finish(name, sk, M, C, ('4a3a2c', '5a5d66', 'b4ac9a', 'ffe2a0', '6c6076', 'a98a4e'), sk.meta['speed'], 4.4 if rage else 4.0, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, feet=['footL', 'footR', 'toeL', 'toeR']))
