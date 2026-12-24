"""The Gatekeeper (trum_gac), last door before the tower: when the tower was shut he was told to let nobody by, and he took the gate off its hinges and carries it, so that there is no way in but past him.
His head is the lock of that gate, a padlock with a keyhole and no face. In his left fist the great key, at his hip the keys of all who are dead and will not come home; the tags on them are worn smooth.
The second body (trum_gac_2): the gate has opened. Its two leaves stand at his shoulders, the light that was shut in falls out of him, the shackle of his head has sprung, and the keys hang in rows from the leaves."""
import copy
from bosses import *
from beasts import _orb
from human import Human
from moves import Mover, kf, wave, pulse
from vu_bo import Way, danced

OAK, IRON_, STONE_, LIGHT_, CLOTH_, BRASS_, SKIN_ = hexc('43311f'), hexc('5a5d66'), hexc('6b665e'), hexc('ffb648'), hexc('3b3632'), hexc('8d6c35'), hexc('77706c')
CHAR_, MOSS_, ASH_ = hexc('0c0a09'), hexc('343a20'), hexc('8a857e')
def mix(a, b, k): k = np.clip(np.asarray(k, float), 0, 1)[..., None]; return np.asarray(a) * (1 - k) + np.asarray(b) * k
def iron(p, seed=0., rust=.6): n = fbm(p.v + seed, 5.); p.col = mix(IRON_ * (.55 + .8 * fbm(p.v + seed, 9.)[:, None]), hexc('7a4a2e'), smooth(.56, .72, n) * rust); return p
def lit(p, glow=.28, col=LIGHT_): p.stuff = np.full(len(p.v), BONE); p.col = np.tile(np.asarray(col, float), (len(p.v), 1)); p.glow = np.full(len(p.v), glow); return p
def keyhole(r, h, n=22):
    """Outline of a keyhole: a round eye of radius r and under it a slot that widens, down to -h."""
    a = np.linspace(-PI / 2 + .42, PI * 1.5 - .42, n); return np.concatenate([np.stack([np.cos(a) * r, np.sin(a) * r], 1), [(-r * .72, -h), (r * .72, -h)]])
def emberline(p, seed=0., k=1.):
    """What burns along an edge: not a lamp but a glimmer that has gone out in places."""
    n = fbm(p.v * (1, 1, 1) + seed, 5.); h = smooth(.40, .62, n); p.stuff[:] = BONE; p.col = mix(CHAR_ * 1.3, mix(hexc('b02a08'), hexc('ff9a34'), smooth(.52, .74, n)), h); p.glow = h * (.08 + .20 * smooth(.50, .75, n)) * k; return p
def quilt(p, a, b, da, db, w=.10):
    """Old quilting: rows of stitches, dark in the seams, rubbed pale between them. a, b: two ways to go over the cloth."""
    u, v = np.abs((a / da) % 1 - .5) * 2, np.abs((b / db) % 1 - .5) * 2; s_ = np.maximum(smooth(1 - w, 1, u), .75 * smooth(1 - w * .8, 1, v)); return s_, (1 - u ** 2) * (1 - v ** 2)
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
        if rage and i: x_ = e * W * i / n; y1 = float(top(abs(x_))); ys = np.linspace(.10 * k, y1 - .05 * k, 14); ys = np.linspace(.10 * k, y1 - .05 * k, 60); q.append(fan(emberline(tube(np.stack([x_ + e * .002 * k + .003 * k * np.sin(ys * 9 + i), ys, 0 * ys], 1), np.linspace(.0075, .003, 60) * k, 6), i * 2.7 + seed), i / (n - 1)))      # what was shut in burns along the edge of every plank
    zf = T / 2; strap = []
    for y_, L_ in ((.26, .90), (.86, .82), (1.44, .86)):      # iron straps with their ends curled
        y = y_ * k; a = np.linspace(0, TAU * .80, 16); xe = W * (1 - L_); c1 = [(xe + .055 * k * np.cos(b + PI / 2 * 0) * 0 + xe * 0 + .052 * k * (1 - b / 9) * np.sin(b), s_ * (.052 * k - .052 * k * (1 - b / 9) * np.cos(b))) for s_ in (1,) for b in a]
        strap.append(tube([[e * W * 1.02, y, zf + .006 * k], [e * W * .5, y, zf + .008 * k], [e * (xe + .02 * k), y, zf + .008 * k]], np.array([[.009, .036], [.009, .028], [.009, .016]]) * k, 8, ref=(0, 0, 1), n=12, stuff=METAL))
        for s_ in (1, -1): strap.append(tube([[e * (xe + .02 * k - .055 * k * np.sin(b) * (1 - b / 8)), y + s_ * (.055 * k - .055 * k * np.cos(b) * (1 - b / 8)), zf + .008 * k] for b in a], np.linspace(.0125, .006, 16) * k, 7, stuff=METAL))
        strap += [_orb((e * W * x_, y, zf + .014 * k), .0165 * k, 8, (1, 1, .7), stuff=METAL) for x_ in np.linspace(1 - L_ + .12, .94, 5)]
        strap.append(tube([[e * W * 1.012, y - .060 * k, 0], [e * W * 1.012, y + .060 * k, 0]], .024 * k, 12, n=5, stuff=METAL))      # the knuckle of the hinge
    strap.append(tube([[e * W * 1.012, .02 * k, 0], [e * W * 1.012, 1.50 * k, 0]], np.tile([.016 * k, .034 * k], (24, 1)), 8, n=24, ref=(1, 0, 0), stuff=METAL)); strap += [_orb((e * W * 1.012 + e * .014 * k, y_, 0), .011 * k, 7, (.7, 1, 1), stuff=METAL) for y_ in np.arange(.10, 1.45, .12) * k]      # the iron that binds the hinge side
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
        c.ball(U(0, 1.36, -.125), A(.265, .175, .165) * k, .07 * k); c.ball(U(.135, 1.325, .085), A(.135, .095, .080) * k, .05 * k, sym=True); c.cone(U(.04, 1.455, -.03), J['arm'] + P(-.03, .012, -.01), .066 * k, .070 * k, .05 * k, sym=True); c.ball(J['arm'] + P(.006, -.010, 0), A(.100, .098, .096) * k, .05 * k, sym=True); c.ball(U(0, 1.13, .035), A(.245, .150, .150) * k, .07 * k)
    # ---- the man: ash-coloured skin, sackcloth, bare feet in irons
    h.trousers(col='1e1c20', low=.14, amp=.8, tris=8000); h.boots(.20, '3a3230', straps=1, buckle=IRON_, grow=.012 * k)
    h.shirt(.012 * k, .60, .020 * k, .30, col='ffffff', amp=1.4, tris=20000, open_neck=1.49); p = M.parts[-1]; ax_ = np.abs(p.v[:, 0]); on_ = smooth(.0, .06 * k, (np.stack([ax_, p.v[:, 1], p.v[:, 2]], 1) - J['arm']) @ h.d); s0, h0 = quilt(p, np.arctan2(p.v[:, 0], p.v[:, 2] + .05), p.v[:, 1], .215, .40 * k); s1, h1 = quilt(p, (np.stack([ax_, p.v[:, 1], p.v[:, 2]], 1) - J['arm']) @ h.d, np.arctan2(p.v[:, 2], (np.stack([ax_, p.v[:, 1], p.v[:, 2]], 1) - J['arm']) @ A(.766, .643, 0)), .070 * k, 9.)
    sm, hi = s0 * (1 - on_) + s1 * on_, h0 * (1 - on_) + h1 * on_; p.col = CLOTH_ * (.62 + .85 * fbm(p.v, 5.)[:, None]) * (.80 + .45 * hi)[:, None]; p.col = mix(p.col, hexc('5d5143'), smooth(.52, .72, fbm(p.v + 3., 3.)) * .55); p.col = mix(p.col, hexc('0e0c0b'), sm * .85); p.col = mix(p.col, hexc('16120f'), .7 * smooth(.56, .72, fbm(p.v * (3, .6, 3) + 8., 2.6)))
    d, d2 = h.d, h.d2; S_, E, H_ = J['arm'], J['fore'], J['hand']; X = np.linalg.norm(H_ - E); a_ = Clay(np.minimum(E, H_) - .16 * k, np.maximum(E, H_) + .16 * k, .007 * k); a_.cone(E + d2 * X * .35, H_ + d2 * .01 * k, .034 * z, .031 * z, 0); q = a_.part(4200, stuff=SKIN); q.col = SKIN_ * (.55 + .7 * fbm(q.v, 11.)[:, None]); M.add(q, ['armL', 'foreL', 'handL'], eps=.03, soft=8, mirror=True); h.hands('3a302a', glove=True, grow=.006 * k, tris=9000)
    c = Clay(np.minimum(E, H_) - .16 * k, np.maximum(E, H_) + .16 * k, .006 * k); c.cone(E + d2 * X * .56, E + d2 * X * .92, .044 * z, .040 * z, 0); c.cone(E + d2 * X * .54, E + d2 * X * .60, .050 * z, .050 * z, .006); c.cone(E + d2 * X * .88, E + d2 * X * .94, .047 * z, .047 * z, .006); M.add(iron(c.part(3600, stuff=METAL), 2.), 'foreL', soft=0, mirror=True)
    for s_, S0 in ((1, 'L'), (-1, 'R')):      # shackles, and what is left of their chains
        m_ = A(s_, 1, 1); o = (E + d2 * X * .93) * m_ + P(0, -.030, -.055); q, t = links([o, o + P(0, -.24, 0)], .034 * k, .0085 * k, n=12, sides=6, col=IRON_ * 1.1); hung(sk, M, 'xich' + S0, 'fore' + S0, o, .24 * k, _orb((0, 0, 0), .001, 4, (1, 1, 1), stuff=METAL, col=IRON_), n=3, chain=(q, t))
    # ---- the long coat, open in front over a tabard; both worn through at the hem
    rag = lambda Q: .09 * k * np.sin(Q * 5 + 1) + .065 * k * np.sin(Q * 13) + .035 * k * np.sin(Q * 29) + .030 * k * np.abs(np.sin(Q * 23 + 2))
    h.skirt(up(1.06), .20, .13 * k, 9, .020 * k, 'ffffff', grow=.030 * k, rows=36, cols=150, thick=.014, a0=.50, a1=TAU - .50, edgefn=rag); p = M.parts[-1]; an_ = np.arctan2(p.v[:, 0], p.v[:, 2]); s0, h0 = quilt(p, an_, p.v[:, 1], .42, 9., .05); p.col = CLOTH_ * (.55 + .80 * fbm(p.v, 4.)[:, None]) * (.85 + .3 * fbm(p.v * (7, .5, 7), 1.4))[:, None]; p.col = mix(p.col, hexc('0c0a09'), s0 * .8)
    for i_, (pa, py, pw, ph_) in enumerate(((1.35, .62, .13, .085), (2.35, .42, .16, .10), (-1.9, .70, .14, .09), (-1.2, .36, .12, .09), (-2.7, .50, .15, .11), (3.0, .80, .13, .08))):      # patches, each from another cloth, sewn on with big stitches
        da = (an_ - pa + PI) % TAU - PI; m_ = np.maximum(np.abs(da) / pw, np.abs(p.v[:, 1] / k - py - .05 * da) / ph_); p.col = mix(p.col, hexc(('5a4a34', '4a4a44', '57392c')[i_ % 3]) * (.45 + .8 * fbm(p.v + i_, 7.)[:, None]), .85 * smooth(1.0, .97, m_)); p.col = mix(p.col, hexc('a08c68'), .7 * smooth(.07, .03, np.abs(m_ - .90)) * ((np.floor(p.v[:, 1] * 34 + an_ * 22) % 2) < 1))
    mud = smooth(.95, .15, p.v[:, 1] + .55 * fbm(p.v, 5.)); p.col = mix(p.col, hexc('5c503f') * (.6 + .7 * fbm(p.v, 14.)[:, None]), mud * .75)
    h.skirt(up(1.05), .26, .07 * k, 4, .012 * k, 'ffffff', grow=.042 * k, rows=34, cols=44, thick=.012, a0=-.42, a1=.42, edgefn=rag); p = M.parts[-1]; p.col = hexc('584a39') * (.50 + .80 * fbm(p.v, 5.)[:, None]) * (.85 + .3 * fbm(p.v * (7, .5, 7), 1.4))[:, None]; p.col = mix(p.col, hexc('16130f'), smooth(.80, .20, p.v[:, 1] + .35 * fbm(p.v, 4.)) * .8); TB = p
    lay = lambda a__, y__: (lambda v, m_: (v[m_].mean(0), unit(A(np.sin(a__), .08, np.cos(a__)))))(TB.v, np.argsort((np.arctan2(TB.v[:, 0], TB.v[:, 2]) - a__) ** 2 * k * k * .10 + (TB.v[:, 1] - y__) ** 2 - .002 * np.hypot(TB.v[:, 0], TB.v[:, 2]))[:6]); q = []; gt = np.random.default_rng(77)
    for row in range(5):      # on the tabard he has nailed the names that were on the keys: small plates of brass, bone and iron, each with a worn line or two
        for j in range(4):
            if gt.random() < .16: continue
            a__ = (j - 1.5) * .150 + (.05 if row % 2 else -.02) + gt.normal() * .012; o, nn = lay(a__, up(.945) - row * .125 * k + gt.normal() * .010 * k); s1 = unit(np.cross((0, 1, 0), nn)); X_ = np.stack([s1, np.cross(nn, s1), nn], 1) @ rot((0, 0, 1), gt.normal() * .16); w_, h1 = gt.uniform(.046, .062) * k, gt.uniform(.066, .092) * k; kind = gt.integers(3); t_ = box((0, 0, 0), (w_, h1, .008 * k), None, .003 * k, stuff=(METAL, BONE, METAL)[kind], col=(BRASS_, hexc('8b8068'), IRON_)[kind] * gt.uniform(.6, .95)); t_ = join([t_] + [box((gt.normal() * .003 * k, h1 * y_, .0045 * k), (w_ * gt.uniform(.45, .75), .0045 * k, .002 * k), None, .0004, stuff=LEATHER, col=hexc('120e0b')) for y_ in (.10, -.10, -.28)] + [_orb((0, h1 * .36, .006 * k), .0065 * k, 6, (1, 1, .7), stuff=METAL, col=IRON_ * .7)]); q.append(t_.map(X_, o + nn * .013 * k))
    q = join(q); M.add(q, w=TB.w[((TB.v[None] - q.v[:, None]) ** 2).sum(-1).argmin(1)] if len(q.v) * len(TB.v) < 3e7 else TB.w[place_(TB.v, q.v)])
    _, pb, nb = h.band(h.trunk, up(1.045), .070 * k, .018 * k, '2c2320', ['hips', 'spine'], lift=.044 * k); h.buckle(pb[0], nb[0], .060 * k, IRON_ * 1.3, 'hips', round_=False)
    # ---- on his breast the plate of the lock: a keyhole as long as a forearm
    c = h.trunk.like(); c.d -= .034 * k; x, y, zz = c.grid(); c.d = np.maximum(c.d, np.float32(np.maximum(np.maximum(np.abs(x) - .215 * k, y - up(1.415)), np.maximum(up(1.090) - y, .02 - zz)))); q = iron(c.part(9000, stuff=METAL), 3.); q.col *= .75; M.add(q, ['chest', 'spine'], eps=.05, soft=10); DZ = lambda xx, yy: float(h.trunk.hit(U(xx, yy, .33)[None], A(0, 0, -1)[None], .040 * k)[0][2])
    ko = keyhole(.046, .150); cz = 1.300; q = slab(ko * k, .012 * k, .003 * k); q.v = q.v + 0; q.v[:, 2] += np.array([DZ(vx / k, cz + vy / k) for vx, vy in q.v[:, :2]]) + (.000 if True else 0); q.v[:, 1] += up(cz); q = lit(q, .40) if rage else q
    if not rage: q.stuff = np.full(len(q.v), BONE); q.col = np.tile(hexc('0a0908'), (len(q.v), 1))
    M.add(q, ['chest', 'spine'], eps=.05, soft=4); rim = keyhole(.056, .166, 40); rim = np.stack([np.interp(np.linspace(0, 1, 70, endpoint=False), np.linspace(0, 1, len(rim) + 1), np.r_[rim[:, i], rim[:1, i]]) for i in (0, 1)], 1); M.add(iron(tube(np.stack([U(a, cz + b, 0) * (1, 1, 0) + A(0, 0, DZ(a, cz + b) + .004 * k) for a, b in rim]), .0105 * k, 8, closed=True, stuff=METAL), 1., .2), ['chest', 'spine'], eps=.05, soft=4)
    M.add(join([_orb(A(*U(x_, y_, 0)[:2], DZ(x_, y_) + .006 * k), .014 * k, 10, (1, 1, .7), stuff=METAL, col=BRASS_ * .8) for x_ in (-.190, .190) for y_ in (1.115, 1.205, 1.295, 1.385)]), ['chest', 'spine'], eps=.05, soft=4)
    # ---- the chain of the gate goes twice round him, over the hump and under the arms
    CH = []
    for j, (ya, yb, ph) in enumerate(((1.44, 1.12, .9), (1.44, 1.12, -.9))):
        a = np.linspace(0, TAU, 60, endpoint=False); pts = []
        for b in a: yy = (ya + yb) / 2 + (ya - yb) / 2 * np.cos(b - ph * 1.0) * .95; dr = A(np.sin(b), 0, np.cos(b)); pts.append(h.trunk.hit((dr * .62 * k + A(0, up(yy), 0))[None], -dr[None], 0., far=1.2)[0] + dr * (.050 + .020 * smooth(.2, .8, -np.cos(b)) + .034 * np.exp(-((abs((b + PI) % TAU - PI) - .85) / .36) ** 2)) * k)
        pts = np.array(pts + pts[:1]); [pts.__setitem__(slice(1, -1), (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4) for _ in range(3)]; CH.append(pts); q, _t = links(pts, .040 * k, .0105 * k, n=12, sides=6, col=IRON_ * .95); M.add(iron(q, 5. + j), ['chest', 'spine'], eps=.05, soft=6)
    # ---- a short mantle of sacking over the hump, torn
    h.cape(up(1.455), up(.84), 2.7, .13 * k, '6c6076', 8, .018 * k, lift=.050 * k, rows=30, cols=80, thick=.012, segs=4, tatter=.16 * k, stiff=.8, ways=5, bottom=lambda u: .05 * k * np.sin(u * 9)); p = M.parts[-1]; p.col = hexc('4e4d45') * (.50 + .85 * fbm(p.v, 5.)[:, None]) * (.8 + .4 * fbm(p.v * (6, .6, 6), 1.5))[:, None]; p.col = mix(p.col, hexc('0f0d0d'), smooth(.5, .72, fbm(p.v + 2., 3.)) * .6)
    from scipy.spatial import cKDTree
    near_ = cKDTree(np.concatenate([np.stack([np.interp(np.linspace(0, len(q) - 1, 700), np.arange(len(q)), q[:, i]) for i in range(3)], 1) for q in CH])); press = lambda v: smooth(.050 * k, .018 * k, near_.query(v)[0])      # where the chain lies it presses the cloth in
    ridge = lambda x: 1 - np.abs(np.sin(x)) ** .55
    out_ = unit(p.v * (1, 0, 1) - A(0, 0, -.02 * k)); a_ = np.arctan2(p.v[:, 0], p.v[:, 2]); lo_ = smooth(1.46, 1.20, p.v[:, 1] / up(1.)); fo = ridge(a_ * 6.5 + 1.3 * np.sin(p.v[:, 1] * 2.6 / k + a_)) + .6 * ridge(a_ * 13 + 2.2 * np.sin(p.v[:, 1] * 3.3 / k) + 1); dd = press(p.v); p.v = p.v - out_ * ((.020 * fo * (.35 + .65 * lo_) * (1 - dd) + .026 * dd) * k)[:, None]; p.n = normals(p.v, p.f); p.col = mix(p.col, hexc('0b0a09'), np.clip(.75 * smooth(.50, .95, fo) + .8 * dd, 0, .9)); p.col = mix(p.col, hexc('8b8470'), .45 * smooth(.22, .05, fo) * (1 - dd) * smooth(.45, .60, fbm(p.v, 9.)))
    # the hood of it has slipped down round his neck: a rolled collar, folds that run from it like roots over the shoulders, a hem sewn over with thick thread
    na, nv = 260, 46; al = np.linspace(0, TAU, na); vv = np.linspace(0, 1, nv); hem = 1.402 - .050 * np.abs(np.sin(al)) ** 2 - .075 * smooth(-.2, -1, np.cos(al)) + .012 * np.sin(al * 7 + 1) + .010 * np.sin(al * 17) - .020 * np.abs(np.sin(al * 11.5)) ** 9; G1 = np.zeros((nv, na, 3)); O1 = np.zeros((nv, na, 3)); D1 = np.zeros((nv, na)); da_ = np.stack([np.sin(al), 0 * al, np.cos(al)], 1)
    for i, v in enumerate(vv):
        y_ = 1.515 + (hem - 1.515) * v; pp = da_ * .62 * k + A(0, 0, -.015 * k) * (1 - v); pp[:, 1] = [up(q) for q in y_]; r_ = np.hypot(*(h.trunk.hit(pp, -da_, 0., far=1.2)[:, [0, 2]] - A(0, -.015 * k * (1 - v))).T); r_ = np.minimum(np.maximum(r_, np.hypot(*(h.body.hit(pp, -da_, 0., far=1.2)[:, [0, 2]] - A(0, -.015 * k * (1 - v))).T) + .020 * k * smooth(.25, .6, np.abs(al - PI) / PI * (np.abs(al - PI) < 2.9))), .365 * k); r_ = np.maximum(r_, (.082 + .055 * v) * k); r_ = np.convolve(np.r_[r_[-9:-1], r_, r_[1:9]], np.hanning(17) / np.hanning(17).sum(), 'same')[8:-8]
        f1 = ridge(al * 4.5 + 2.1 * np.sin(v * 3.1 + al) + .8) + .55 * ridge(al * 10 + 3. * v + 1.5 * np.sin(al * 2)); roll = np.abs(np.sin(PI * 3.2 * np.clip(v / .52, 0, 1) + .55 * np.sin(al * 2 + 1) + .35 * np.sin(al * 5))) ** .7 * smooth(.62, .42, v); q3 = np.stack([da_[:, 0] * (r_ + .03 * k), pp[:, 1], da_[:, 2] * (r_ + .03 * k)], 1); dd = press(q3); lift = .034 + .036 * roll - .024 * f1 * smooth(.30, .70, v) - .020 * dd + .020 * smooth(-.35, -.8, np.cos(al)); G1[i] = da_ * (r_ + lift * k)[:, None] + A(0, 0, -.015 * k) * (1 - v); G1[i, :, 1] = pp[:, 1]; O1[i] = unit(da_ + A(0, .6 * (1 - v), 0)); D1[i] = np.clip(.70 * (1 - roll) * smooth(.62, .42, v) + .60 * smooth(.45, .95, f1) * smooth(.30, .70, v) + .7 * dd, 0, 1)
    G1[:, -1] = G1[:, 0]; q = sheet(G1, .010 * k, O1, stuff=CLOTH, col=(1, 1, 1)); dk = D1.ravel()[cKDTree(G1.reshape(-1, 3)).query(q.v)[1]]; f_ = fbm(q.v, 5.)[:, None]; q.col = hexc('524e43') * (.40 + .85 * f_) * (.74 + .5 * noise(q.v * (1, 2.2, 1), 38.))[:, None]; q.col = mix(q.col, hexc('0b0a09'), dk * .88); q.col = mix(q.col, hexc('3d2a1d'), smooth(.56, .70, fbm(q.v + 4., 4.)) * .55); M.add(q, ['chest', 'neck'], eps=.09, soft=10)
    sew = []; gs = np.random.default_rng(6); row_ = G1[nv - 5] + O1[nv - 5] * .008 * k; low_ = G1[nv - 2] + O1[nv - 2] * .009 * k
    for i in range(3, na - 6, 4): a0, b0 = row_[i], low_[i + gs.integers(0, 3)]; sew.append(tube([a0 - O1[nv - 5, i] * .006 * k, (a0 + b0) / 2 + O1[nv - 5, i] * .003 * k, b0 - O1[nv - 2, i] * .006 * k], .0030 * k, 5, n=5, stuff=LEATHER, col=hexc('a3906c') * gs.uniform(.5, .95)))
    sj = int(.075 * na)      # and it is torn open beside the throat and laced
    for i in range(16, 38, 4): a0, b0 = G1[i, sj - 5] + O1[i, sj] * .010 * k, G1[i + 3, sj + 6] + O1[i, sj] * .010 * k; c0, d0 = G1[i + 3, sj - 5] + O1[i, sj] * .010 * k, G1[i, sj + 6] + O1[i, sj] * .010 * k; sew += [tube([u_, (u_ + w_) / 2 + O1[i, sj] * .008 * k, w_], .0042 * k, 6, n=6, stuff=LEATHER, col=hexc('8a734e') * .8) for u_, w_ in ((a0, b0), (c0, d0))]
    q = join(sew); M.add(q, ['chest', 'neck'], eps=.09, soft=10)
    # two straps carry the plate of the lock: over the shoulders, crossed on the hump
    strap_ = []
    for e in (1, -1):      # laid on him from the front, then from above, then from behind
        way = [((e * .170, y_, .60), (0, 0, -1), l_) for y_, l_ in ((1.385, .058), (1.410, .064), (1.435, .074))] + [((e * x_, 1.95, z_), (0, -1, 0), .078) for x_, z_ in ((.172, .045), (.172, .010), (.168, -.030), (.158, -.075), (.146, -.120))] + [((e * x_, y_, -.75), (0, 0, 1), .078) for x_, y_ in ((.120, 1.44), (.085, 1.39), (.045, 1.33), (0, 1.27), (-.05, 1.21), (-.10, 1.15), (-.15, 1.09), (-.19, 1.03))]
        q = np.stack([h.trunk.hit(U(*o_)[None], A(*d_)[None], 0., far=1.5)[0] - A(*d_) * l_ * k for o_, d_, l_ in way]); q = curve(q, 46); [q.__setitem__(slice(1, -1), (q[:-2] + 2 * q[1:-1] + q[2:]) / 4) for _ in range(3)]; ds = unit(q - U(0, 1.27, -.02))
        t_ = tube(q, np.tile([.027 * k, .0062 * k], (len(q), 1)), 8, ref=ds[len(ds) // 3], stuff=LEATHER); t_ = tube(q, np.tile([.0062 * k, .027 * k], (len(q), 1)), 8, ref=(0, 0, 1), stuff=LEATHER) if False else t_; t_.col = hexc('3a281c') * (.5 + .9 * fbm(t_.v, 9.)[:, None]); t_.col = mix(t_.col, hexc('7a6047'), .5 * smooth(.55, .7, fbm(t_.v + 3, 16.))); strap_.append(t_)
        strap_ += [_orb(q[i] + ds[i] * .008 * k, .0085 * k, 7, (1, 1, 1), stuff=METAL, col=IRON_ * 1.1) for i in range(3, len(q) - 2, 5)]; b0 = q[3] + ds[3] * .010 * k; F3 = frame(ds[3], unit(q[5] - q[1])); strap_.append(iron(tube([b0 + F3 @ A(x_ * k, y_ * k, 0) for x_, y_ in ((-.036, -.026), (.036, -.026), (.036, .026), (-.036, .026))], .0065 * k, 6, closed=True, n=20, stuff=METAL), 9.))
    M.add(join(strap_), ['chest', 'spine'], eps=.06, soft=8)
    # ---- pauldrons beaten from the straps of the gate: three plates that slide one under the other
    nU = A(.766, .643, 0); o = J['arm'] + P(.004, .002, 0); PL = []
    for i, (t0, t1, R_, f_) in enumerate(((.045, .150, .128, .85), (-.020, .080, .138, .55), (-.150, .018, .149, .25))):
        c = Clay(o - .24 * k, o + .24 * k, .0056 * k); G_ = np.stack(np.broadcast_arrays(*c.grid()), -1) - o; t = G_ @ h.d / k; n_ = G_ @ nU / k; z_ = G_[..., 2] / k; ce = o + h.d * (.0 if i == 2 else .02) * k; r_ = np.sqrt(((G_ - (ce - o)) ** 2).sum(-1)) / k if i == 2 else np.sqrt(n_ ** 2 + z_ ** 2) - .10 * (t - t0) * (i < 2); d_ = np.abs(r_ - R_ + .006) - .0075; keep = np.maximum(np.maximum(t0 - t, t - t1 - .020 * np.cos(z_ * 9)), .012 + .9 * np.abs(z_) * 0 - n_ - .06 - .12 * (i == 2) * 0); c.d = np.float32(np.maximum(d_, keep) * k)
        if i == 2: c.d = np.maximum(c.d, np.float32((-.085 * k - G_[..., 0])))
        c.bend(lambda p: (lambda a_: .012 * k * (noise(p, 9.) - .5) + .014 * k * smooth(.62, .74, noise(p + i, 8.)) + .007 * k * smooth(.93, .97, np.abs(np.sin(p[:, 0] * 31 / k + 1.3 * p[:, 2] / k + 2 * i))) * smooth(.45, .60, noise(p + 5, 5.)) - .0075 * k * np.exp(-(np.minimum(np.abs(a_), np.abs(np.abs(a_) - .85)) / .085) ** 4) * (i == 2))(np.arctan2(p[:, 2] - o[2], (p - o) @ nU)), .03); q = iron(lump(c.part(9500, stuff=METAL), 200), 20. + i, 1.); q.col *= .62; ru = smooth(.46, .66, fbm(q.v + 31. + i, 6.)); q.col = mix(q.col, hexc('4a2c1c') * (.6 + .8 * fbm(q.v, 22.)[:, None]), ru * .85);  edge_ = smooth(.022, .004, np.abs((q.v - o) @ h.d / k - t1)); q.col = mix(q.col, hexc('8c8f96'), edge_ * .55); q = [q]
        an = np.linspace(-1.15, 1.15, 13); rr_ = (np.sqrt(max(R_ ** 2 - (t1 - 0.) ** 2, 1e-4)) if i == 2 else R_ + .10 * (t1 - t0)) + .004; at_ = lambda a_, t_, lift: o + (h.d * t_ + (nU * np.cos(a_) + A(0, 0, 1) * np.sin(a_)) * (rr_ + lift)) * k
        if i < 2: q.append(iron(tube([at_(a_, t1 + .012 * np.cos(np.sin(a_) * R_ * 9), .000) for a_ in np.linspace(-1.75, 1.75, 30)], .0085 * k, 7, stuff=METAL), 23., .5))
        q += [_orb(at_(a_, t1 - .022, .006), .0095 * k, 7, (1, 1, 1), stuff=METAL, col=BRASS_ * .75) for a_ in an[::2]]; q = join(q); w = np.zeros((len(q.v), len(sk.names))); w[:, sk.i('armL')] = f_; w[:, sk.i('claviL')] = 1 - f_; M.add(q, w=w, mirror=True)
    # ---- the head: the padlock of the tower
    soot = lambda p: (setattr(p, 'col', mix(p.col, hexc('0d0b0a'), .88 * smooth(.135, .055, np.hypot(p.v[:, 0], (p.v[:, 1] - .115 - .35 * np.maximum(p.v[:, 1] - .115, 0) * 0) * np.where(p.v[:, 1] > .115, .62, .85))) * smooth(.03, .06, p.v[:, 2]))), p)[1]      # the iron round the eye is burnt black
    r_, h_ = (.040, .094) if not rage else (.050, .110); cy = .112; he = Clay((-.20, -.10, -.14), (.20, .26, .16), .0044); he.block((0, .075, .0), (.128, .118, .072), .016, 0); he.cone((0, -.06, -.01), (0, -.02, -.01), .050, .060, .008); x, y, zz = he.grid(); ed_ = np.maximum(np.maximum(np.abs(x) - .137, np.abs(np.abs(y - .075) - .101) - .012), np.abs(zz) - .081); he.d = np.minimum(he.d, np.float32(ed_)); he.d = np.minimum(he.d, np.float32(np.maximum(np.maximum(np.abs(np.abs(x) - .112) - .013, np.abs(y - .075) - .110), np.abs(zz) - .0785)))      # a frame of four straps round a box of sheet iron
    kd = np.minimum(np.sqrt(x ** 2 + (y - cy) ** 2) - r_, np.maximum(np.abs(x) - r_ * (.44 + .28 * np.clip((cy - y) / h_, 0, 1)), np.maximum(y - cy, cy - h_ - y))); he.d = np.maximum(he.d, np.float32(np.where(zz > .022, -kd, -9.)))      # the keyhole is a hole
    he.bend(lambda p: .0035 * (noise(p, 26.) - .5) + .0045 * smooth(.70, .80, noise(p + 3., 15.)) + .0028 * np.exp(-((np.abs(p[:, 0] * .8 + p[:, 1] * .6 - .16) / .0016) ** 2)) * (p[:, 2] > .05) + .0028 * np.exp(-((np.abs(p[:, 0] * .5 - p[:, 1] * .86 + .035) / .0014) ** 2)) * (p[:, 2] > .05), .02); q = iron(he.part(24000, stuff=METAL), 9., .75); rub = smooth(.62, .30, fbm(q.v * (3, 1, 3), 9.)) * smooth(.004, -.002, np.minimum(np.abs(np.abs(q.v[:, 0]) - .137), np.abs(np.abs(q.v[:, 1] - .075) - .113))); q.col = mix(q.col, hexc('9a9ca2'), rub * .6); q = [soot(q)]
    g_ = np.linspace(0, TAU, 40, endpoint=False); bed = Clay((-.09, -.03, -.03), (.09, .20, .075), .0042); bed.block((0, .075, .012), (r_ * 1.25, .105, .010), .004, 0); [bed.ball((g.uniform(-1, 1) * r_ * .8, cy - h_ + .010 + (h_ + r_) * u ** 1.5, .020 + .018 * (1 - u)), A(1, .8, .8) * g.uniform(.009, .018), .004) for u in np.linspace(0, 1, 34)]; hole = bed.part(5000, stuff=BONE); u_ = np.clip((hole.v[:, 1] - cy + h_) / (h_ + r_), 0, 1); c_ = cracks(hole.v, 22., .16, 3.) * .6 + .55 * smooth(.52, .10, u_) * (.4 + fbm(hole.v, 30.)); c_ = np.clip(c_, 0, 1); hole.col = mix(mix(hexc('5a1405'), hexc('d8480a'), smooth(0, .5, c_)), mix(hexc('ff9a2a'), hexc('ffb648'), smooth(.8, 1., c_)), smooth(.42, .85, c_)); hole.glow = .06 + .30 * c_; eye = [hole]      # a bed of coals lies in it, brightest at the bottom
    for j_ in range(9 if not rage else 13):      # a few small thin licks stand on the coals, and none leaves the hole
        a_ = (j_ * .618 % 1) * 2 - 1; y0 = cy - h_ + .006 + .060 * (j_ * .37 % 1); l_ = min(g.uniform(.040, .080), cy + r_ * .62 - y0); w_ = g.uniform(.0026, .0048); t_ = np.linspace(0, 1, 14); ph = g.uniform(0, 6); y_ = y0 + l_ * t_; half_ = np.where(y_ > cy - r_ * .7, np.sqrt(np.maximum(r_ ** 2 - (y_ - cy) ** 2, (r_ * .4) ** 2)), r_ * .46) * .72
        fl = tube(np.stack([np.clip(a_ * half_ * (1 - .35 * t_) + .0055 * np.sin(t_ * 6 + ph) * t_, -half_, half_), y_, .036 + .016 * (j_ * .53 % 1) + 0 * t_], 1), np.stack([w_ * np.interp(t_, [0, .12, .30, .60, 1], [.6, 1, .9, .42, .03]), .0018 * np.interp(t_, [0, .2, .5, 1], [.8, 1, .7, .15])], 1), 7, ref=(0, 0, 1), stuff=BONE); hh = np.clip((fl.v[:, 1] - y0) / l_ + (noise(fl.v * (1, .5, 1) + j_, 70.) - .5) * .4, 0, 1); fl.col = np.stack([np.interp(hh, [0, .3, .7, 1.], c__) for c__ in zip(*[hexc(q_) for q_ in ('ffb648', 'ff7a18', 'b83206', '3a0c03')])], 1); fl.glow = np.interp(hh, [0, .4, .8, 1.], [.26, .18, .07, .01]); eye.append(fl)
    ro = keyhole(r_ + .007, h_ + .009, 40) + (0, cy); ro = np.stack([np.interp(np.linspace(0, 1, 60, endpoint=False), np.linspace(0, 1, len(ro) + 1), np.r_[ro[:, i], ro[:1, i]]) for i in (0, 1)], 1); q.append(tube(np.column_stack([ro, np.full(60, .0745)]), .0058, 8, closed=True, stuff=METAL, col=BRASS_ * .8)); q += [_orb((e * x_, y_, .081), .0085, 9, (1, 1, .7), stuff=METAL, col=IRON_ * 1.2) for e in (1, -1) for x_, y_ in ((.112, -.026), (.112, .176), (.112, .075), (.056, -.026), (.056, .176))]
    q += [iron(lathe([(.0235, -.012), (.034, -.012), (.037, -.004), (.034, .008), (.0240, .010)], 18, stuff=METAL).map(None, (e * .082, .197, 0)), 14.) for e in (1, -1)]; q.append(iron(tube([[-.139, .15, -.03], [-.150, .14, -.03], [-.150, .02, -.03], [-.139, .01, -.03]], .007, 7, n=14, stuff=METAL), 15.))      # collars for the bow
    M.add(join(q).map(None, H0, hk), 'head', soft=0); sk.add('mat', 'head', H0 + A(0, cy, .07) * hk, H0 + A(0, cy + .1, .07) * hk, .03); pad(sk, M); M.add(eye[0].map(None, H0, hk), 'mat', soft=0); sk.add('lua', 'mat', H0 + A(0, cy, .08) * hk, H0 + A(0, cy + .1, .08) * hk, .03); pad(sk, M); M.add(join(eye[1:]).map(None, H0, hk), 'lua', soft=0); sk.add('quai', 'head', H0 + A(-.082, .19, 0) * hk, H0 + A(-.082, .40, 0) * hk, .03); pad(sk, M); a = np.linspace(PI, 0, 26); lift_ = .0 if not rage else .085; arc = [(-.082, .10, 0)] + [(np.cos(b) * .082, .265 + np.sin(b) * .105, 0) for b in a] + [(.082, .175 if rage else .10, 0)]; sh = iron(tube(np.array(arc), .0235, 14, n=46, stuff=METAL), 4., .3); M.add(sh.map(None, H0 + A(0, lift_, 0) * hk, hk), 'quai', soft=0)
    # ---- the gate
    if True:
        for e, nm in ((1, 'cong'), (-1, 'cong2')):
            o = A(e * W, 0, .62 * k); sk.add(nm, 'chest', o, o + A(0, 1.5 * k, 0), .05); pad(sk, M); q, top, fan = leaf(k, e, W, 3 + e, rage)
            if e == -1:      # the plate of the lock sits on this leaf and reaches over the seam
                pl = slab(np.array([(-.150, .86), (.050, .86), (.066, .90), (.066, 1.10), (.050, 1.14), (-.150, 1.14), (-.166, 1.10), (-.166, .90)]) * k, .020 * k, .004 * k).map(None, (0, 0, .040 * k)); pl.stuff = np.full(len(pl.v), METAL); q.append(iron(pl, 8., .4)); kh = slab((keyhole(.026, .080) + (-.050, 1.03)) * k, .008 * k, .002 * k).map(None, (0, 0, .052 * k)); q.append(lit(kh, .24)); q += [_orb((x_ * k, y_ * k, .052 * k), .013 * k, 9, (1, 1, .7), stuff=METAL, col=BRASS_ * .8) for x_ in (-.142, .042) for y_ in (.888, 1.112)]
            if e == 1 and not rage: sk.add('sang', 'chest', A(0, 0, .62 * k), A(0, 1, .62 * k), .05); pad(sk, M); ys = np.concatenate([np.linspace(.03 * k, 1.46 * k, 34), 1.46 * k + (2.0 - 1.46) * k * np.sin(np.linspace(.08, 1.5, 16))]); wd = np.array([(np.abs(top(np.linspace(0, W * .95, 400)) - .05 * k > y_)).sum() / 400 * W * .95 for y_ in ys]) + .004 * k; uu = np.linspace(-1, 1, 25); gr = np.stack([uu[None] * wd[:, None], np.repeat(ys[:, None], 25, 1), np.zeros((50, 25))], -1); pn = sheet(gr, .008 * k, np.tile(A(0, 0, 1.), (50, 25, 1)), (2 * k, W * 2), stuff=BONE); fl_ = fbm(pn.v / k * (5.5, 1.5, 1) + 7., 3.) * 1.5 - .45 + .42 * pn.v[:, 1] / (2 * k) + .30 * (np.abs(pn.v[:, 0]) / W) ** 2; pn = lit(pn, .26); pn.col = np.stack([np.interp(fl_, [0, .25, .5, .75, 1.], c_) for c_ in zip(*[hexc(q_) for q_ in ('ffd880', 'ffa030', 'ec5410', '9c1f08', '2a0805')])], 1); M.add(pn.map(None, A(0, 0, .62 * k)), 'sang', soft=0)      # behind the shut leaves the doorway is full of fire
            seam = box((e * .003 * k, 1.0 * k, 0), (.006 * k, 1.90 * k, .030 * k), None, .001); q.append(lit(seam, .26)) if e == 1 and not rage else None
            if rage: q.append(emberline(tube([[-e * .001 * k, .04 * k, 0], [-e * .001 * k, 1.97 * k, 0]], .0085 * k, 8, n=90), 4. + e, 1.2))
            M.add(join(q).map(None, A(0, 0, .62 * k)), nm, soft=0)
            if rage:      # keys along the lower edge of the wing, where a bird has its last quills
                for i, x_ in enumerate((.16, .34, .53, .72, .90)):
                    fp = fan(Part(np.array([[e * W * .97, (.52 + 1.02 * x_) * k, 0.]] * 3), np.array([[0, 1, 2]]), np.array([[0, 0, 1.]] * 3))); t0 = fp.v[0] + A(0, 0, .62 * k); dl = (.30, .52, .24, .44, .20)[i] * k; q, t = links([t0, t0 - A(0, dl, 0)], .022 * k, .0058 * k, n=10, sides=5, col=IRON_ * 1.1); hung(sk, M, 'treo%s%d_' % (nm, i), nm, t0, dl, key((.34, .28, .38, .30, .34)[i] * k, .0150 * k, (BRASS_, IRON_ * 1.1, hexc('6e4a32'))[(i + (e > 0)) % 3], (i + (e > 0)) % 3, 40 + i), n=2, chain=(q, t))
    if rage:      # the two hinges grown out of his shoulder blades, that bear the leaves as wings
        c0 = J['chest']; Y = lambda x, y, z_: c0 + P(x, y, z_); by = []
        for e in (1, -1): by += [tube([Y(e * .10, .10, -.10), Y(e * .20, .20, -.27), Y(*(A(*SHO) * (e, 1, 1)))], np.array([.060, .050, .042]) * k, 12, n=12, stuff=METAL), tube([Y(e * .10, -.12, -.10), Y(e * .22, .0, -.27), Y(*(A(*SHO) * (e, 1, 1) + (0, -.03, 0)))], np.array([.040, .034, .030]) * k, 10, n=12, stuff=METAL), lathe(np.array([(0, .098), (.020, .096), (.030, .084), (.030, .076), (.050, .074), (.052, .030), (.044, .026), (.044, .018), (.054, .014), (.054, -.030), (.044, -.034), (.044, -.042), (.052, -.046), (.050, -.086), (.030, -.088), (.024, -.104), (0, -.108)]) * k, 18, stuff=METAL).map(rot((0, 0, 1), -e * .30), Y(*(A(*SHO) * (e, 1, 1))))]
        M.add(iron(join(by), 12.), 'chest', soft=0)
    # ---- the ring of keys: at his hip; later in his fist
    az = .50; B_ = rot((0, 1, 0), -(PI / 2 - az)); hipz = lambda y: h.trunk.hit((A(np.sin(az), 0, np.cos(az)) * .8 * k + A(0, up(y), 0))[None], -A(np.sin(az), 0, np.cos(az))[None], 0.)[0]; q0 = hipz(1.045); o0 = A(q0[0], 0, q0[2]); o0 = o0 / np.linalg.norm(o0) * (np.linalg.norm(o0) + .095 * k) + A(0, up(1.040), 0); rr = .135 * k
    M.add(iron(tube([q0 + A(0, .03 * k, 0), (q0 + o0) / 2 + A(0, .06 * k, 0), o0 + A(0, .012 * k, 0), o0 - A(0, .02 * k, 0)], .018 * k, 9, n=16, stuff=METAL), 3., .3), 'hips', soft=0)      # a hook on the belt
    a = np.arange(40) / 40 * TAU; M.add(iron(tube(o0 + np.stack([.02 * k * np.sin(a), np.sin(a) * rr - rr, np.cos(a) * rr], 1) @ B_.T, .0165 * k, 9, closed=True, stuff=METAL), 3., .3), 'hips', soft=0)
    for i, b in enumerate(np.linspace(-1.15, 1.15, 9)): L = .43 * (1 - .28 * abs(np.sin(i * 2.4))) * k; col = (BRASS_ * 1.05, IRON_ * 1.15, hexc('6e4a32'))[i % 3]; hung(sk, M, 'khoa%d_' % i, 'hips', o0 + B_ @ A(-.02 * k * np.cos(b), -rr - rr * np.cos(b), rr * np.sin(b)), .025 * k, key(L, .0170 * k, col, i % 3, i).map(B_ @ rot((0, 1, 0), PI / 2 + .35 * np.sin(i * 1.7))), n=1)
    # ---- the great key: its bow is the pommel, its bit a hammer with three teeth
    L = 1.62 * k; kk = key(L, .030 * k, IRON_ * 1.05, 0, 5, 14); kk = iron(kk, 6., .5); ex = [box((.120 * k, -L * .905, 0), (.030 * k, L * .20, .075 * k), None, .008 * k, stuff=METAL, col=IRON_ * .8), box((.255 * k, -L * .955, 0), (.060 * k, L * .085, .080 * k), None, .010 * k, stuff=METAL, col=IRON_ * .8), box((.235 * k, -L * .855, 0), (.050 * k, L * .060, .080 * k), None, .010 * k, stuff=METAL, col=IRON_ * .8), box((-.050 * k, -L * .905, 0), (.055 * k, L * .11, .070 * k), None, .010 * k, stuff=METAL, col=IRON_ * .8)] + [lathe(np.array([(.020, .018), (.032, .012), (.032, -.012), (.020, -.018)]) * k, 14, stuff=METAL, col=BRASS_).map(None, (0, -L * f_, 0)) for f_ in (.27, .50, .74)]
    wrap = tube(np.stack([np.cos(t_ := np.linspace(0, TAU * 12, 200)) * .0225, np.linspace(-.44, -.62, 200) * 1.62 / 1.62, np.sin(t_) * .0225], 1) * k, .0065 * k, 5, stuff=LEATHER, col=hexc('2c211b')); kk = join([kk] + [iron(q, 6., .5) if i < 4 else q for i, q in enumerate(ex)] + [wrap]); h.held(kk.map(rot((1, 0, 0), PI), (0, -.53 * k, 0)), 'L')
    for q in sk.springs:
        if q['root'].startswith(('khoa', 'treo', 'xich')): q['kind'] = 'hair'
        if q['root'].startswith(('khoa', 'treo')): t_ = A(*q['tip']); q['tip'] = (t_ / np.linalg.norm(t_) * .36 * k).tolist(); q['r'] = .105 if q['root'][0] == 'k' else .15      # as long as the key is, so that its end feels the ground
    sk.shield('root', (0, -30, -1), (0, -30, 1), 30.06); return motion(h, k, sk, M, name, rage, W, hk)


def place_(V, X):
    from scipy.spatial import cKDTree
    return cKDTree(V).query(X)[1]


PN = dict(x=0, y=1, z=2, hip=slice(3, 6), hr=slice(6, 9), head=slice(9, 12), L=slice(12, 16), R=slice(16, 20), at=slice(20, 23), u=slice(23, 26), f=slice(26, 29), gate=slice(29, 32), turn=slice(32, 35), hold=35, rh=slice(36, 39), ra=slice(39, 42), wing=42, op=43, fwd=44, ajar=45, spin=46, st=47)
def pose_(rage=False, **q):
    """at, u: the left fist and where the bit of the key points; f: where its teeth look. gate: the foot of the seam, turn: how the gate leans and turns; hold: the right hand has it by its grip; rh, ra: the right hand when it is free and where its fingers point.
    wing: 0 the leaves are a gate, 1 they are wings; op: how far the wings are spread, fwd: how far they are swept before him; ajar: how far the gate stands open; st: how bowed his back is."""
    v = np.zeros(48); d = dict(x=.10, hip=(0, -.075, 0), head=(-.16, .08, 0), L=(.13, .16, 0, 0), R=(.12, -.10, 0, 0), at=(.64, .92, .38), u=(.27, .94, .16), f=(1, 0, .2), gate=(-.90, .004, .26), turn=(-.05, .10, .03), hold=1., rh=(-.62, .95, .30), ra=(-.3, .1, 1.), op=1., st=.50)
    if rage: d.update(x=-.04, hip=(0, -.03, 0), head=(-.10, 0, 0), at=(.66, 1.02, .34), u=(.42, .88, .20), hold=0., rh=(-.70, 1.06, .40), ra=(-.5, .35, .8), wing=1., st=.12)
    for n, w in {**d, **q}.items(): v[PN[n]] = w
    return v


def motion(h, k, sk, M, name, rage, W, hk):
    m = Mover(h, .12 if rage else .50); C = Clips(sk); now = dict(t=0., beats=[], secs=1., live=1.); g_ = lambda v, n: v[PN[n]]
    slerp = lambda R0, R1, q: R0 @ Rotation.from_rotvec(Rotation.from_matrix(R0.T @ R1).as_rotvec() * q).as_matrix()
    def put(p, b, G1, o): p.face(b, G1); Gr, r0 = p.up(b); p.t[b] = Gr.T @ (o - r0) - sk.off(b)
    PO = lambda **q: pose_(rage, **q)

    LEAF = {nm: np.concatenate([(q.v[q.w.argmax(1) == sk.i(nm)] - sk.at(nm))[::7] for q in M.parts if q.w.shape[1] > sk.i(nm)] + [np.zeros((1, 3))]) for nm in ('cong', 'cong2')}      # to know how low a leaf reaches
    def clear(p, at, u, tail=.58):
        """The key is longer than his arm: its ring end must go past the hip, not through it."""
        Gh, oh = p.glob('hips'); at_ = Gh.T @ (at * k - oh) / k; d = Gh.T @ u; out = 0.
        for _ in range(3):
            for f_ in (1., .75, .5, .3): t_ = at_ - d * tail * f_; r_ = np.hypot(t_[0] / .53, t_[2] / .47); gap = max(1. - r_, 0.) * float(smooth(.90, .55, abs(t_[1] - .02))); t_ = t_ + unit(A(max(t_[0], .02) / .53, 0, t_[2] / .47)) * gap * .53 * 1.05; d = unit(at_ - t_)
        return Gh @ d
    def gate(p, v):
        """Where the two leaves are: shut or ajar as a gate before him, or on his shoulders as wings."""
        Gg, o = eul(*g_(v, 'turn')), g_(v, 'gate') * k; w = g_(v, 'wing') if rage else 0.; aj = g_(v, 'ajar'); Gc, oc = p.glob('chest'); yaw = rot((0, 1, 0), np.arctan2(Gc[0, 2], Gc[2, 2])); Gw0 = slerp(yaw, Gc, .55)
        ring = sum(np.exp(-4 * (now['t'] - b)) * smooth(0, .05, now['t'] - b) * np.sin(16 * (now['t'] - b)) for b in now['beats'] if now['t'] > b)
        both_ = []
        for e, nm in ((1, 'cong'), (-1, 'cong2')):
            G0 = Gg @ rot((0, 1, 0), e * aj); o_ = o + Gg @ A(e * W, 0, 0)
            if w > 0:
                op, fw = g_(v, 'op'), g_(v, 'fwd') + .03 * ring; Gl = Gw0 @ rot((0, 1, 0), e * (.30 - 1.15 * fw)) @ rot((0, 0, 1), -e * (.10 + .66 * op)) @ rot((1, 0, 0), -.08); s_ = oc + Gc @ (A(*SHO) * (e, 1, 1) * k); o1 = s_ + Gl @ (A(e * W, 0, 0) - PIV(e, k, W) + A(0, 0, -.05 * k)); G0 = slerp(G0, Gl, w) if w < 1 else Gl; o_ = o_ * (1 - w) + o1 * w + A(e * .75, 0, .12) * k * np.sin(PI * np.clip(w, 0, 1))
            both_.append((nm, G0, o_))
        rise = max(max(.004 - ((LEAF[nm] @ G0.T)[:, 1] + o_[1]).min(), 0.) for nm, G0, o_ in both_)      # no leaf goes into the ground, and they stay side by side
        for nm, G0, o_ in both_: put(p, nm, G0, o_ + A(0, rise, 0))
        if not rage: put(p, 'sang', Gg, o + A(0, rise, 0))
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
        gate(p, v); Gd, q0 = p.glob('cong'); eye(p); hd = np.clip(g_(v, 'hold'), 0, 1); at, u = g_(v, 'at'), unit(g_(v, 'u')); m.grip(p, 'L', at, u if now.get('floor') and v[1 + 3] < -.25 else clear(p, at, u), unit(g_(v, 'f')), elbow=(.90, -.35, -.40))
        def on(q): return m.grip(q, 'R', (q0 + Gd @ A(-.58 * W, .95 * k, -.125 * k)) / k, Gd @ A(0, 1, 0), Gd @ A(0, 0, 1), elbow=(-.55, -.85, -.35), own=False)
        def off(q): return m.hand(q, 'R', g_(v, 'rh'), (-.9, -.35, -.4), along=g_(v, 'ra'), palm=(.3, .3, .8), curl=.35)
        if hd < 1: a = twin(p); off(a)
        if hd > 0: on(p)
        if hd < 1: p = mixp(p, a, 1 - hd)
        elif os.environ.get('GRIPS'): print('GRIP %.3f %.2f %.2f' % (np.linalg.norm(p.glob('itemR')[1] - q0 - Gd @ A(-.58 * W, .95 * k, -.125 * k)), now['t'], now['secs']))
        return p
    def idle(t):
        b = wave(t); s_ = wave(t, 1, .2)
        if not rage: return show(PO(x=.10 + .02 * b, y=.06 * s_, z=.010 * s_, hip=(.010 * s_, -.075 - .006 * b, .0), head=(-.18 + .03 * b, .10 + .10 * wave(t, 1, .35), .05 * s_), at=(.64, .92 + .010 * b, .38)))
        return show(PO(x=-.04 + .02 * b, y=.04 * s_, hip=(.008 * s_, -.03 - .005 * b, 0), head=(-.10, .10 * wave(t, 1, .35), 0), at=(.66, 1.02 + .012 * b, .34), op=1. + .06 * wave(t, 1, .1), fwd=.05 * wave(t, 1, .3), rh=(-.70, 1.06 + .012 * b, .40)))
    def bake_idle(t): now.update(t=t * 4.8, beats=[], secs=4.8); return idle(t)
    C.bake('idle', bake_idle, 4.8)

    def feet(t, T, K, v):
        """Between two poses a foot that has to go elsewhere is lifted and set down, first one, then the other; it does not slide."""
        i = int(np.clip(np.searchsorted(T, t, 'right') - 1, 0, len(T) - 2)); x = (t - T[i]) / (T[i + 1] - T[i]); a, b = K[i], K[i + 1]; long_ = (T[i + 1] - T[i]) * now['secs'] > .34; first = 12 if a[1] <= b[1] else 16
        for o in (12, 16): q = smooth(*((.04, .54) if o == first else (.48, .98)) if long_ and not now.get('both') else (.05, .95), x); d = np.hypot(*(b[o:o + 2] - a[o:o + 2])); v[o:o + 4] = a[o:o + 4] + (b[o:o + 4] - a[o:o + 4]) * q; v[o + 2] += min(.08, .6 * d) * np.sin(PI * q)
        return v
    def play_(name, secs, keys, marks=None):
        T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; bt = sorted(marks.values()) if marks else []; way = WAY.get(name); sp = (lambda r, e: lambda ts: float(np.hypot(*np.ravel(r.derivative()(min(ts, e - 1e-3)))[:2])))(*way.road()) if way else lambda ts: 0.
        def f(t):
            now.update(t=t * secs, beats=bt, secs=secs); v = kf(t, T, K).copy(); ts = t * secs
            for i, b_ in enumerate(bt): g1 = min(1., min(b_ - (bt[i - 1] if i else 0.), (bt[i + 1] if i + 1 < len(bt) else secs) - b_) / .8); q = g1 * pulse(ts, b_ - .02, b_ + .07, b_ + .12, b_ + .50); v[4] -= .035 * q; v[0] += .05 * q; v[9] += .05 * q      # his weight comes after the blow
            if not rage: v[30] += min(.045, .07 * np.mean([sp(max(ts + d_, 0.)) for d_ in (-.10, -.05, 0, .05, .10)])) * (1 - pulse(ts, 0, .01, .02, .03))      # while he walks the gate hangs from his fist and does not plough the floor
            return show(v)
        C.bake(name, danced(m, f, secs, way, quick=.34), secs, False, marks=marks)
    # he never goes far with a gate in his hand; but he does go: short steps with all his weight, half turns, and both feet off the ground when the gate comes down
    WAY = {
        'attack1': Way().at(.30, .04, -.05, .14).at(.80, .07, -.14, .30).lunge(1.05, .24, 0, back=-.04, a=-.14, wind=.22).at(1.34, .03, .12, -.26).leap(1.38, 1.54, .07, x=0, z=.33).home(2.4),
        'attack2': Way().at(.36, -.05, -.04, -.18).at(.80, -.07, -.12, -.26).leap(.84, 1.04, .11, x=0, z=.24).hold(1.74).home(2.45),
        'attack3': Way().at(.36, .05, -.05, .16).at(.86, .06, -.14, .30).lunge(1.05, .16, -.02, back=-.06, a=-.10, wind=.16).at(1.40, .08, .08, .36).at(1.62, .10, .06, .50).at(1.80, 0, .28, .02).at(1.98, -.10, .33, -.44).at(2.12, -.10, .33, -.46).home(2.7),
        'attack4': Way().at(.40, .06, -.06, .18).at(.84, .08, -.14, .32).lunge(1.05, .20, -.04, back=-.06, a=-.22, wind=.18).at(1.30, -.05, .20, -.24).at(1.74, .03, -.02, .10).leap(1.82, 2.03, .22, x=0, z=.35).home(3.0),
        'howl': Way().at(.46, 0, -.07).at(.90, .06, 0, .20).at(1.34, -.06, .03, -.20).at(1.80, 0, .05, 0).home(2.7),
        'great3': Way().at(.44, .04, -.06, .12).at(.88, .05, -.12, .18).leap(.91, 1.04, .06, x=0, z=.10).at(1.50, -.06, .05, -.22).leap(1.61, 1.74, .06, x=-.03, z=.20).at(2.20, .06, .13, .22).leap(2.30, 2.44, .08, x=.02, z=.32).at(3.32, .02, .30, .04).at(3.56, 0, .12, 0).at(3.92, .06, .10, .15).at(4.22, -.05, .10, -.15).home(5.0),
        'great4': Way().at(.40, .06, -.04, .20).at(.88, .10, -.08, .44).at(1.05, .03, .06, .05).at(1.24, -.08, .12, -.36).at(1.46, -.10, .10, -.44).at(1.65, -.03, .16, -.05).at(1.84, .08, .20, .36).at(2.06, .10, .18, .44).at(2.25, .03, .24, .05).at(2.44, -.08, .28, -.36).at(2.66, -.10, .26, -.44).at(2.85, -.03, .30, -.05).at(3.05, .06, .32, .32).at(3.58, 0, .06, .10).leap(3.74, 3.93, .17, x=0, z=.34).home(5.4),
        'great5': Way().at(.44, 0, -.04, -.10).at(.86, 0, -.06, 0).at(1.05, .06, .0, .20).at(1.60, .03, -.04, 0).at(1.85, -.07, .04, -.20).at(2.40, 0, 0, 0).at(2.65, .08, .08, .22).at(3.20, 0, .04, 0).at(3.45, -.08, .12, -.22).at(4.20, 0, -.10, 0).leap(4.44, 4.64, .13, x=0, z=.22).hold(5.36).home(6.1),
        'great6': Way().at(.50, 0, .03, .08).at(.88, 0, .10, 0).at(1.06, 0, -.05).at(1.52, .06, -.06, .14).at(2.04, -.06, -.03, -.14).at(2.74, 0, -.13, 0).lunge(3.05, .16, 0, back=-.08, wind=.26).at(3.70, .06, .04, .22).at(4.18, .05, -.07, .28).leap(4.32, 4.54, .21, x=0, z=.34).home(6.1),
        'great7': Way().at(.44, .04, -.06, .10).at(.76, .07, -.14, .18).lunge(1.05, .10, -.04, back=-.04, a=-.10, wind=.26).at(1.42, -.06, .04, -.16).lunge(1.70, .20, .04, back=-.02, a=.04, wind=.24).at(2.08, .06, .10, .16).lunge(2.35, .27, -.04, back=-.02, a=-.08, wind=.24).at(2.72, -.06, .17, -.16).lunge(3.00, .32, .04, back=-.02, a=.04, wind=.24).at(3.38, .06, .15, .18).lunge(3.65, .35, 0, back=-.04, a=-.08, wind=.24).home(5.1),
        'great8': Way().at(.30, .04, -.04, .12).at(.84, .07, -.13, .28).lunge(1.05, .20, 0, back=-.04, a=-.12, wind=.24).at(1.72, .02, .04, .12).at(2.10, -.05, .08, -.16).at(2.70, .05, 0, .18).at(2.92, .05, -.05, .22).leap(2.95, 3.14, .15, x=0, z=.22).at(3.78, .06, .02, .24).leap(3.95, 4.18, .22, x=0, z=.35).home(5.7),
    }
    mk = lambda q: {'strike' + (str(i + 1) if i else ''): t for i, t in enumerate(q)}
    N = PO()

    def goer(t, fast):
        a = np.cos(TAU * t); b = wave(t, 2, .05); lo = .075 if not fast else .13
        o = dict(at=(.64, .95 + .014 * b, .36 - .04 * a), u=(.28, .93, .16 + .04 * a)) if not fast else dict(at=(.60, 1.02 + .016 * b, .34 - .05 * a), u=(.40, .74, .52))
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
    UP = lambda e=0., g_='side', **q: G(g_, e, **{**dict(x=-.26, y=.30, z=.05, hip=(.02, -.02, -.04), hr=(0, .08, 0), head=(-.10, -.22, 0), at=(.40, 1.60 + .03 * e, .06 - .02 * e), u=(.10, .45, -.90), f=(0, .90, .45)), **q})
    MD = lambda g_='side', **q: G(g_, 0., **{**dict(x=.10 + X0, y=-.04, hip=(0, -.08, .03), head=(-.24, .04, 0), at=(.36, 1.42, .50), u=(.02, .62, .66), f=(0, -.60, .80)), **q})
    DN = lambda d=0., g_='side', **q: G(g_, 0., **{**dict(x=.38, y=-.26, z=-.04, hip=(-.02, -.21 - d, .08), hr=(.08, -.06, 0), head=(-.42, .20, 0), at=(.34, .90 - d * .3, .62), u=(-.10, -.50, .85), f=(0, -.86, -.50)), **q})
    LF = lambda g_='rest', **q: G(g_, 0., **{**dict(x=.26, y=-.06, hip=(0, -.15, .05), head=(-.28, .05, 0), at=(.52, .96, .58), u=(.10, .10, .98), f=(.3, -.8, .0)), **q})      # the key is lifted ahead of him before he straightens
    END = lambda g_='rest', **q: G(g_, 0., **{**dict(x=.14 + X0 * .6, hip=(0, -.10, .02), at=(.62, .94, .46), u=(.26, .74, .50), f=(.9, -.2, .2)), **q})
    SLAM = lambda e=0., g_='slam', **q: G(g_, e, **{**dict(x=.18, y=.30, z=-.05, hip=(-.02, -.18, .06), hr=(0, .08, 0), head=(-.36, -.22, 0), at=(.66, .98, .20), u=(.55, .80, -.10)), **q})
    LIFT = lambda e=0., g_='lift', **q: G(g_, e, **{**dict(x=-.22, y=-.24, z=-.06, hip=(-.03, -.02, -.04), hr=(0, -.06, 0), head=(-.08, .20, 0), at=(.68, 1.02, .20), u=(.50, .84, .0)), **q})
    SKY = lambda d=0., g_='side', **q: G(g_, 0., **{**dict(x=-.14, y=-.08, hip=(0, -.0 - d, 0), head=(-.38, .06, 0), at=(.56, 1.54 - 1.6 * d, .24), u=(-.04, 1., .06), f=(1, 0, .2)), **q})
    PLT = lambda a=0., g_='rest', **q: G(g_, 0., **{**dict(x=.16 + X0 * .4, y=-.10 + .16 * a, hip=(0, -.12 - .03 * a, .04), head=(-.30, .06, 0), at=(.50, 1.14, .62), u=(.02, -1., .04), f=(np.cos(1.9 * a), .02, np.sin(1.9 * a))), **q})      # the key stands in the ground as in a lock; a: how far he has turned it
    # ---- spell 1: he brings the key down, then the gate
    play_('attack1', 2.40, [(0, N), (.30, G('side', x=.16, y=.10, hip=(0, -.12, 0), at=(.64, .96, .34), u=(.40, .80, .20))), (.62, UP()), (.78, UP(1.)), (.925, MD()), (1.05, DN()), (1.14, DN(-.02, u=(-.10, -.40, .85), at=(.34, .95, .62))), (1.32, LF('lift', x=.0, hip=(0, -.06, 0))), (1.42, LIFT(1., at=(.62, 1.0, .46), u=(.34, .60, .62))), (1.55, SLAM(at=(.66, 1.0, .34), u=(.50, .74, .34))), (1.66, SLAM(0., 'jolt', at=(.66, 1.0, .34), u=(.50, .74, .34))), (1.76, SLAM(at=(.66, 1.0, .32), u=(.50, .76, .30))), (2.06, END('back')), (2.40, N)], dict(strike=1.05, strike2=1.55))
    # ---- spell 2: the key goes into the ground and is turned; the ground unlocks
    play_('attack2', 2.45, [(0, N), (.36, G(x=.18, hip=(0, -.14, 0), at=(.62, 1.02, .34), u=(.24, .92, .20))), (.70, SKY(0., 'rest', at=(.56, 1.50, .30))), (.86, SKY(0., 'rest', at=(.54, 1.56, .34), u=(.30, .20, .92), f=(.9, .1, -.3), x=-.10)), (1.05, PLT()), (1.18, PLT(-.02)), (1.36, PLT(-.22, x=.14)), (1.60, PLT(1., 'back', at=(.55, 1.14, .64))), (1.74, PLT(.94, 'back', at=(.56, 1.13, .64), u=(.08, -1., .04))), (2.02, G(x=.10, at=(.58, 1.06, .56), u=(.30, -.30, .90), f=(.4, -.5, .5))), (2.45, N)], dict(strike=1.05, strike2=1.60))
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
    BK = lambda **q: G('back', 0., **{**dict(x=-.02 + X0 * .5, y=.26, hip=(0, -.10, -.05), head=(-.14, -.20, 0), at=(.62, 1.04, .16), u=(.12, .06, .98), f=(1, 0, 0)), **q}); TH = lambda **q: G('back', 0., **{**dict(x=.22, y=-.34, hip=(0, -.16, .08), head=(-.30, .28, 0), at=(.56, 1.08, .69), u=(.02, -.10, .98), f=(1, 0, 0)), **q}); RM = lambda **q: G('ram', 0., **{**dict(x=.22, y=.10, hip=(0, -.18, .10), head=(-.36, -.16, 0), at=(.66, 1.02, .22), u=(.34, .50, .74), f=(1, 0, 0)), **q}); RB = lambda **q: G('back', 0., **{**dict(x=.0, y=-.12, hip=(0, -.12, -.04), head=(-.14, .16, 0), at=(.64, 1.02, .36), u=(.24, .34, .90), f=(1, 0, 0)), **q})
    st = [(0, N), (.42, BK(x=.08)), (.72, BK(y=.20, at=(.62, 1.05, .30))), (.88, .55 * BK(y=.20, at=(.62, 1.05, .30)) + .45 * TH(y=-.22))]
    for i, b_ in enumerate((1.05, 1.70, 2.35, 3.00, 3.65)): A_, B_ = (BK, TH) if i % 2 == 0 else (RB, RM); st += ([(b_ - (.26 if i % 2 == 0 else .33), A_())] + ([(b_ - .13, .55 * A_() + .45 * B_())] if i % 2 else []) if i else []) + [(b_, B_()), (b_ + .15, B_())]
    play_('great7', 5.1, st + [(4.20, G('back', x=.12, at=(.60, 1.0, .50), u=(.22, .40, .88), f=(1, 0, 0))), (4.62, END()), (5.1, N)], mk([1.05, 1.70, 2.35, 3.00, 3.65]))
    # 8, the last bell: the key down, the key up, the gate down, and the key with all his weight while the gate stands open
    play_('great8', 5.7, [(0, N), (.30, G('side', x=.16, y=.10, hip=(0, -.12, 0), at=(.64, .96, .34), u=(.40, .80, .20))), (.62, UP()), (.78, UP(1.)), (.925, MD()), (1.05, DN(.02)), (1.16, DN(0., u=(-.10, -.40, .85), at=(.34, .95, .62))), (1.52, LF('side', x=.12)), (1.84, SKY(.12, x=.08)), (2.10, SKY()), (2.28, SKY(.02)), (2.70, LIFT(0., 'high', at=(.66, 1.10, .24), u=(.40, .90, .06))), (3.00, LIFT(1., 'high')), (3.15, SLAM(x=.20, hip=(0, -.21, .07))), (3.25, SLAM(0., 'jolt')), (3.38, SLAM()), (3.74, UP(0., 'back')), (3.98, UP(1., 'side')), (4.09, MD()), (4.20, DN(.05, x=.42)), (4.30, DN(.03, x=.41, u=(-.10, -.40, .85), at=(.34, .94, .62))), (4.44, DN(.05, x=.42)), (4.86, LF()), (5.28, END()), (5.7, N)], mk([1.05, 2.10, 3.15, 4.20]))

    # ---- two more plain attacks: he stamps, the gate falls shut in their faces and the key mows after it with half a turn; and the thrust of the key, then everything he has, from the air
    LEG = lambda q: dict(L=(.13, .16, .17 * q, 0))
    play_('attack3', 2.7, [(0, N), (.36, G('back', x=.16, hip=(0, -.14, 0))), (.74, LIFT(0., hip=(-.06, -.05, -.02), **LEG(.6))), (.90, LIFT(1., hip=(-.06, -.04, -.02), **LEG(1.))), (1.05, SLAM(y=.24)), (1.14, SLAM(0., 'jolt', y=.24)), (1.24, SLAM(y=.24)), (1.48, SW(-1, y=.52, at=(.66, 1.06, .16))), (1.64, SW(-1, y=.58, at=(.66, 1.08, .12))), (1.80, SW(0, x=.18, hip=(0, -.17, .04))), (1.95, SW(1, x=.18, hip=(0, -.18, .04))), (2.10, SW(1, y=-.50, x=.16, hip=(0, -.18, .03))), (2.38, END('back')), (2.7, N)], mk([1.05, 1.80]))
    play_('attack4', 3.0, [(0, N), (.40, BK(x=.10, y=.16)), (.84, BK(y=.44, hip=(0, -.13, -.07))), (1.05, TH(y=-.44)), (1.20, TH(y=-.46, x=.26, at=(.40, 1.05, .74))), (1.44, G('lift', 0., x=.08, y=-.10, hip=(0, -.14, .0), at=(.60, 1.06, .44), u=(.20, .74, .60), f=(.9, -.2, .2))), (1.80, UP(0., 'high')), (1.92, UP(1., 'high')), (1.98, MD('high')), (2.04, DN(.03, 'slam', y=-.10, head=(-.30, .28, 0), gate=(-.46, .004, .84))), (2.14, DN(.03, 'jolt', y=-.10, head=(-.30, .28, 0), gate=(-.46, .04, .84), u=(-.10, -.42, .85), at=(.34, .94, .62))), (2.26, DN(.04, 'slam', y=-.10, head=(-.30, .28, 0), gate=(-.46, .004, .84))), (2.50, LF('back')), (2.74, END('back')), (3.0, N)], mk([1.05, 2.04]))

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
    HID = lambda d=0., **q: F_(**{**dict(x=.20 + d, y=.10, hip=(0, -.30 - d * .3, .0), hr=(.05, 0, 0), head=(.06, 0, 0), at=(.70, .92, .30), u=(.30, .94, .10), gate=(-.30, .004, .72), turn=(-.02 + d, 0, 0)), **q})
    BRS = (lambda d=0., **q: PO(**{**dict(x=-.24 + d, hip=(0, -.02, -.02), head=(-.40, 0, 0), at=(.74, 1.26, .16), u=(.60, .78, .0), rh=(-.80, 1.32, .16), ra=(-.7, .7, .3), op=1.42, fwd=-.24), **q})) if rage else (lambda d=0., **q: PO(**{**dict(x=-.16 + d, hip=(0, -.05, -.02), head=(-.40, 0, 0), at=(.74, 1.16, .20), u=(.60, .78, .0), gate=(-.34, .004, .72), turn=(0, 0, 0), ajar=1.25, hold=0., rh=(-.78, 1.24, .14), ra=(-.7, .6, .4)), **q}))
    PK = [(0, F_()), (.20, STR_(F_)), (.52, F_(x=.16, hip=(0, -.14, 0), gate=(-.52, .06, .50), turn=(-.05, .06, 0))), (.82, HID()), (.94, HID(.05, ajar=.10)), (1.04, HID(.0)), (1.16, HID(.06, ajar=.16)), (1.30, HID(.02, ajar=.04)), (1.37, HID(.02, ajar=.06)), (1.54, BRS(.10, hip=(0, -.12, 0), **(dict(wing=.62, op=1.2, fwd=.5) if rage else dict(ajar=1.0, hold=.2)))), (1.70, BRS()), (1.82, BRS(.04, y=.05)), (2.08, BRS(.08, y=-.04) if rage else G('slam', x=.06, hold=.6, ajar=.25)), (2.4, N)]
    TP, KP = [q / 2.4 for q, _ in PK], [v for _, v in PK]
    def phase(t): now.update(t=t * 2.4, beats=[.94, 1.16], secs=2.4); return lay(show(kf(t, TP, KP).copy()))
    C.bake('phase', danced(m, phase, 2.4, quick=.34), 2.4, False)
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
    def low_(b_):      # the low outer corner of a wing: there the clap of it lands
        q = np.concatenate([p.v[p.w.argmax(1) == sk.i(b_)] for p in M.parts]) - sk.at(b_); q = q[q[:, 1] < np.quantile(q[:, 1], .35)]; r_ = np.hypot(q[:, 0], q[:, 2]); return q[r_ >= np.quantile(r_, .99)].mean(0)
    return finish(name, sk, M, C, ('3d2c20', '5a5d66', '6b665e', 'ffb648', '26242b', 'c79a48'), sk.meta['speed'], 5.2 if rage else 4.2, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, bias=2.5, near=13., vet=['itemL'] + ([('cong', .45, (-.52 * k, .05 * k, 0))] if not rage else [(b_, .72, low_(b_)) for b_ in ('cong', 'cong2')]), feet=['footL', 'footR', 'toeL', 'toeR']))
