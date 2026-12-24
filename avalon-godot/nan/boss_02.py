"""Boss 2, the Old Ferryman: he carries his own boat on his back, its bow over his head like a hood, and hides under it like a thing in a shell.
Where a face should be lies still water that shows nobody. Ten chains hold a bell under the bow; the faces people pawned for the crossing hang from his belt.
His long oar has a blade at one end and the lantern that calls the shadows at the other."""
import copy
from scipy.spatial import cKDTree
from bosses import *
from beasts import _orb, _strip
from human import Human
from moves import Mover, common, flinch, act
from people import hood
from vu_bo import Way, danced
from bones import ONLY
import people
WET = hexc('575045'); TAR = hexc('1f1b19'); WEED = hexc('39422e'); HAIR_ = hexc('2a2624'); TOZ = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])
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


def hull(k, fine=1, split=0.):
    """The boat as a grid of points: rows from stern to bow, columns from one gunwale over the keel to the other."""
    n, m = 57 * fine + 1, 40 * fine + 1; C = curve([(0, y, z) for y, z in KEEL], n); T = unit(np.gradient(C, axis=0)); N = np.cross(T, A(1, 0, 0)); N = N if (N[10] @ A(0, 0, -1)) > 0 else -N; s = np.linspace(0, 1, n); u = np.linspace(-1, 1, m)
    w = .335 * np.interp(s, [0, .10, .28, .50, .68, .82, .93, 1], [.46, .66, .92, 1., .88, .60, .26, .035]); d = .225 * np.interp(s, [0, .2, .5, .8, 1], [.80, .95, 1., .85, .30]); a = np.abs(u); stra = np.floor(a * 6) / 6; clink = (a * 6 - np.floor(a * 6)) * .011      # planks that lap over each other
    x = np.sin(a * PI / 2) ** .9 * np.sign(u); dep = 1 - a ** 2.6; G = C[:, None] + A(1, 0, 0) * (w[:, None] * x[None])[..., None] + N[:, None] * (d[:, None] * (dep - 1)[None] + clink[None] * np.minimum(w[:, None] * 6, 1))[..., None]
    if split:      # enraged: burst along the keel from the stern up to the shoulders, and both halves stand open like the wings of a beetle; the bow stays over his head
        f = split * smooth(.66, .40, s); g_ = 1 + .55 * smooth(.66, .30, s)
        for i in range(n):
            for sd in (1, -1): q = np.sign(u) == sd; G[i, q] = C[i] + (G[i, q] - C[i]) @ rot(T[i], sd * f[i]).T * g_[i]
    return G * k, C * k, N, w * k, d * k, s, u


def face_(seed, k, mouth=0., col='cfc3a6'):
    """A pawned face, thin as a mask, its eyes shut."""
    c = Clay((-.13, -.17, -.06), (.13, .17, .13), .0052); c.ball((0, 0, 0), (.088, .125, .070), 0); c.ball((0, -.085, .012), (.046, .040, .045), .04); c.cone((0, .035, .062), (0, -.018, .086), .013, .018, .02); c.path([(-.066, .044, .038), (-.034, .052, .062), (0, .040, .064), (.034, .052, .062), (.066, .044, .038)], [.010] * 5, .02); [c.ball((g * .034, .020, .058), (.020, .011, .012), .008) for g in (1, -1)]; [c.path(curve([(g * .016, .014, .076), (g * .034, .008, .074), (g * .052, .015, .060)], 6), [.0035] * 6, .003, '-') for g in (1, -1)]
    c.ball((0, -.058, .066), (.026, .005 + .020 * mouth, .022), .006, '-'); i = c.like(); i.d = c.d + .012; c.d = np.maximum(np.maximum(c.d, -i.d), np.float32(.004 - c.ax[2][None, None, :])); p = c.part(3000, stuff=BONE); p.col = hexc(col) * (.40 + .42 * fbm(p.v + seed, 14.)[:, None]); cr = cracks(p.v, 9., .05, seed)[:, None]; p.col *= 1 - .7 * cr; p.col = mixc(p.col, hexc('3a3a2c'), .75 * smooth(.50, .68, fbm(p.v + seed * 3., 9.))); p.col = mixc(p.col, hexc('17130f'), .85 * smooth(.030, .0, np.hypot((np.abs(p.v[:, 0]) - .034) * .8, (p.v[:, 1] - .010) * 1.5)) * (p.v[:, 2] > .03)); p.col = mixc(p.col, hexc('120f0d'), .9 * smooth(.022, .008, np.abs(p.v[:, 1] + .058)) * smooth(.034, .022, np.abs(p.v[:, 0]))); p.v = p.v * k; return p


def coins(n, k):
    return join([lathe([(0, .006), (.024, .006), (.029, .003), (.029, -.003), (.024, -.006), (0, -.006)], 10, stuff=METAL, slot=3, edge=.3).map(rot((1, 0, 0), PI / 2 + .25 * np.sin(i * 2.1)) @ rot((0, 0, 1), .3 * np.sin(i * 1.3)), (.004 * np.sin(i * 3), -.045 * i - .03, .003 * np.cos(i * 2))) for i in range(n)]).map(None, (0, 0, 0), k)


def drowned(h, k, sk, M, B):
    """Second body: the shadow he sold has come for him. Two long arms of it reach out of the split boat."""
    P = lambda x, y, z: A(x, y, z) * k; ink = hexc('0b1416')
    for S, e in (('L', 1), ('R', -1)):
        J = [P(e * x, y, z) for x, y, z in ((.075, 1.22, -.215), (.44, 1.76, -.50), (.86, 2.10, -.26), (1.10, 1.98, .16), (1.14, 1.78, .46))]; nm = ['bong%d%s' % (i, S) for i in range(1, 6)]
        for i in range(4): sk.add(nm[i], B if i == 0 else nm[i - 1], J[i], J[i + 1], .08 * k)
        sk.add(nm[4], nm[3], J[4], J[4] + P(0, -.06, .14), .06 * k); pad(sk, M); q = curve(J, 60); t = np.linspace(0, 1, 60); r = k * (.085 - .050 * t + .018 * np.exp(-((t - .5) / .07) ** 2) + .016 * np.exp(-((t - .26) / .08) ** 2)) * (1 + .05 * np.sin(t * 60)) * (.25 + .75 * smooth(0, .10, t))
        z = tube(q, r, 16, stuff=HIDE, col=ink); a = np.clip(cKDTree(q).query(z.v)[1] / 59., 0, 1); z.v = z.v + z.n * (.016 * k * (fbm(z.v, 5.) - .5))[:, None]; v_ = cracks(z.v, 3.4, .028, 3) * smooth(.05, .3, a); z.col = mixc(ink * (.7 + .7 * fbm(z.v, 9.)[:, None]), hexc('2fae9c'), v_); z.glow = v_ * .30; M.add(z, w=along(sk, z, nm[:4], a))
        # where it comes out of him: a wet black root that has run over his back and into the planks
        c = Clay(P(-.34, .98, -.50), P(.34, 1.62, -.02), .012 * k); c.path([A(*np.abs(q[0])) * A(1, 1, -1) - P(0, .10, 0), q[0] * A(e, 1, 1), q[8] * A(e, 1, 1), q[14] * A(e, 1, 1)], [.035 * k, .066 * k, .074 * k, .050 * k], .05 * k)
        for x1, y1, z1 in ((.02, 1.02, -.22), (.13, 1.06, -.24)): c.path([q[2] * A(e, 1, 1), (q[2] * A(e, 1, 1) + P(x1, y1, z1)) / 2 + P(0, 0, -.03), P(x1, y1, z1)], [.044 * k, .022 * k, .006 * k], .03 * k)
        rt = c.part(5000, stuff=HIDE); rt.v = rt.v + rt.n * (.014 * k * (fbm(rt.v, 6.) - .5))[:, None]; rt.v[:, 0] *= e; rt.n[:, 0] *= e
        if e < 0: rt.f = rt.f[:, ::-1]
        vr = cracks(rt.v, 3.4, .024, 3); rt.col = mixc(ink * (.7 + .7 * fbm(rt.v, 9.)[:, None]), hexc('2fae9c'), vr * .35); rt.glow = vr * .05; wr = np.zeros((len(rt.v), len(sk.names))); x_ = smooth(.05, .40, np.linalg.norm(rt.v - q[0], axis=1) / (.55 * k)); wr[:, sk.i('chest')] = 1 - x_; wr[:, sk.i(nm[0])] = x_; M.add(rt, w=wr)
        # it drips and frays
        g = np.random.default_rng(40 + (e > 0)); ii = g.integers(4, 56, 26); w_ = locks(q[ii] + g.normal(size=(26, 3)) * .02, np.tile(A(0, -1, -.1), (26, 1)) + g.normal(size=(26, 3)) * .25, g.uniform(.10, .42, 26), .030, .3, 6, 4, (0, -1, 0), .6, .1, 60, col=ink * 1.5, tipcol=hexc('1d4a48'), vary=.3, stuff=HAIR); M.add(w_, w=along(sk, w_, nm[:4], np.clip(cKDTree(q).query(w_.v)[1] / 59., 0, 1)))
        o = J[4]; d = unit(A(0, -.45, 1)); up_ = unit(np.cross(d, A(1, 0, 0))); up_ = up_ if up_[1] > 0 else -up_; sd = A(1, 0, 0); put = lambda z, b: M.add(z, b, soft=0); pm = _orb(o + d * .07 * k, .062 * k, 16, (1.15, .62, 1.35), stuff=HIDE, col=ink); put(pm, nm[4])
        wq = curve([q[50], q[55], o, o + d * .045 * k, o + d * .085 * k, o + d * .125 * k], 34); wt = np.linspace(0, 1, 34); z = tube(wq, k * np.interp(wt, [0, .12, .42, .62, .80, .93, 1], [.030, .040, .043, .050, .052, .040, .012]), 16, stuff=HIDE, col=ink); y = np.clip(cKDTree(wq).query(z.v)[1] / 33., 0, 1)      # the wrist: arm and palm are one skin, and it bends over a hand's breadth
        z.v = z.v + z.n * (.012 * k * (fbm(z.v, 7.) - .5))[:, None]; vw = cracks(z.v, 3.4, .024, 3) * .6; z.col = mixc(ink * (.7 + .7 * fbm(z.v, 9.)[:, None]), hexc('2fae9c'), vw); z.glow = vw * .22; ww = np.zeros((len(z.v), len(sk.names))); h_ = smooth(.16, .62, y); ww[:, sk.i(nm[3])] = 1 - h_; ww[:, sk.i(nm[4])] = h_; M.add(z, w=ww)
        for j in range(5):      # claws, each on a bone of its own
            x = (j - 1.5) * .034 * k if j < 4 else -e * .062 * k; f0 = o + d * (.125 if j < 4 else .045) * k + sd * x; L = (.24, .29, .28, .22, .17)[j] * k; dr = unit(d + sd * (x / k * 3.2)); put(tube(curve([o - d * .02 * k + sd * x * .3 + up_ * .030 * k, (o + f0) / 2 + sd * x * .25 + up_ * .034 * k, f0 + dr * .03 * k], 12), k * np.linspace(.013, .017, 12), 8, stuff=HIDE, col=ink * 1.3), nm[4]); b = 'mong%d%s' % (j, S); sk.add(b, nm[4], f0, f0 + dr * L, .02); pad(sk, M); pt = curve([f0 - dr * .03 * k, f0 + dr * L * .40 + up_ * .030 * k, f0 + dr * L * .75 + up_ * .010 * k, f0 + dr * L - up_ * .075 * k], 18); tt = np.linspace(0, 1, 18); z = tube(pt, k * (.019 - .017 * tt + .006 * np.exp(-((tt - .42) / .08) ** 2)), 9, stuff=HIDE, col=ink); y = np.clip((z.v - f0) @ dr / L, 0, 1); gl = smooth(.62, 1., y); z.col = mixc(ink * 1.2, hexc('3fc4b0'), gl * .8); z.glow = gl * .26; put(z, b)
    # ---- a broken mast in the gap, its yard askew, and what is left of the sail
    sk.add('cot', B, P(0, 1.10, -.52), P(-.10, 2.75, -.62), .05 * k); pad(sk, M); ms = curve([P(.02, .92, -.50), P(0, 1.6, -.58), P(-.05, 2.3, -.66), P(-.12, 2.84, -.70)], 60); r = np.linspace(.050, .034, 60) * k; z = tube(ms, r, 14, stuff=WOOD, col=WET * .55); top = smooth(2.70 * k, 2.84 * k, z.v[:, 1]); z.v[:, 1] += top * (grain(z.v * A(1, .1, 1), 16.) - .4) * .34 * k; z.col = z.col * (.6 + .8 * fbm(z.v * A(1, .3, 1), 9.)[:, None]); M.add(z, 'cot', soft=0)
    yd = [P(-.86, 2.26, -.70), P(-.05, 2.44, -.73), P(.74, 2.70, -.72)]; z = tube(curve(yd, 40), np.r_[np.linspace(.020, .036, 20), np.linspace(.036, .018, 20)] * k, 10, stuff=WOOD, col=WET * .62); M.add(z, 'cot', soft=0)
    for a_ in range(3): M.add(tube(np.stack([np.cos(np.linspace(0, 6 * TAU, 60)) * .058 * k, np.linspace(-.05, .05, 60) * k, np.sin(np.linspace(0, 6 * TAU, 60)) * .058 * k], 1) + yd[1] + A(0, (a_ - 1) * .03, .02), .012, 5, stuff=HAIR, col=HAIR_ * 1.4), 'cot', soft=0)
    rag = lambda f_: .42 * k * np.interp(f_, np.linspace(0, 1, 22), np.random.default_rng(8).random(22)) + .25 * k * np.interp(f_, np.linspace(0, 1, 7), np.random.default_rng(9).random(7))
    ch = [sk.chain('buom%d_' % j, 'cot', [yp, yp + P(0, -.34, -.10), yp + P(0, -.68, -.16), yp + P(0, -1.02, -.18)], .04, kind='cape', stiff=3.2, drag=.5, grav=1.6) for j, yp in enumerate(curve(yd, 7)[[1, 3, 5]])]; pad(sk, M); X, Y = np.meshgrid(np.linspace(0, 1, 60), np.linspace(0, 1, 40)); line = curve(yd, 60)
    G = line[None] + A(0, -1, 0) * ((Y * (1.12 * k - rag(X)))[..., None]) + A(0, 0, -1) * ((.20 * k * np.sin(Y * 2.0) + .05 * k * np.sin(X * 22) * Y)[..., None]); z = sheet(G, .012, (0, 0, -1), (2, 2), hem=False, stuff=CLOTH, col=hexc('5b574a')); XY = np.tile(np.stack([X.ravel(), Y.ravel()], 1), (2, 1)); dirt = fbm(z.v, 2.6)[:, None]; z.col = z.col * (.30 + .85 * dirt) * (1 - .55 * XY[:, 1:]); z.col = mixc(z.col, TAR, .7 * smooth(.55, .72, fbm(z.v * A(1, .4, 1) + 3, 5.))); ho = fbm(z.v + 5, 2.4) + .10 * XY[:, 1]; keep = ho < .66; m0 = keep[:X.size].reshape(X.shape) & keep[X.size:2 * X.size].reshape(X.shape); lb = ndimage.label(m0)[0]; main_ = np.bincount(lb[0][lb[0] > 0]).argmax(); m0 = lb == main_; keep = np.tile(m0.ravel(), 2)      # no scrap of it hangs in the air by itself
    W = np.zeros((len(z.v), len(sk.names))); u_ = np.clip(XY[:, 0] * 3 - .5, 0, 2); i0 = np.minimum(u_.astype(int), 1); fr_ = u_ - i0
    for j in range(3): W += along(sk, z, ch[j], XY[:, 1], 'cot') * np.where(i0 == j, 1 - fr_, np.where(i0 + 1 == j, fr_, 0))[:, None]
    z.w = W; q = cull(z, keep); u0 = np.unique(z.f[keep[z.f].all(1)]); M.add(q, w=W[u0])
    for a_, b_ in ((yd[0], P(-.42, 1.30, -.44)), (yd[2], P(.40, 1.25, -.44)), (ms[-8], P(.02, 2.05, .12))): M.add(cord(a_, b_, .011, '2a2624', 14, .05), 'cot', soft=0)


def halves(G, m_):
    """The split boat: outside m_ points, inside m_ points, planks broken off at different lengths, and no wood across the split."""
    du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1); n = unit(np.cross(du, dv)); mid = np.sign((n[-20, 40] * A(0, .3, -1)).sum()); n = n * mid; R, Cc = G.shape[:2]; V = np.concatenate([(G + n * .017).reshape(-1, 3), (G - n * .017).reshape(-1, 3)]); Nn = np.concatenate([n.reshape(-1, 3), -n.reshape(-1, 3)]); i, j = np.meshgrid(np.arange(R - 1), np.arange(Cc - 1), indexing='ij'); g = np.random.default_rng(3); st = np.minimum((np.abs(np.arange(Cc - 1) + .5 - 40) / 40 * 6).astype(int), 5); L = g.integers(0, 30, (2, 6)); L[:, 0] = (34, 26); off_ = L[(np.arange(Cc - 1) >= 40).astype(int), st]; keep = i >= off_[None]; gap = (np.abs(j + .5 - 40) < 1.6) & (i < 62); keep &= ~gap; i, j = i[keep], j[keep]; q = i * Cc + j; f = np.concatenate([np.stack([q, q + 1, q + Cc], 1), np.stack([q + 1, q + Cc + 1, q + Cc], 1)]); f = np.concatenate([f, f + m_])
    p = Part(V, f, Nn, uv=np.tile(np.stack(np.meshgrid(np.linspace(0, 3.6, R), np.linspace(0, 1.5, Cc), indexing='ij'), -1).reshape(-1, 2), (2, 1)), stuff=WOOD); return wind(p)


def mixc(a, b, k): k = np.clip(np.asarray(k, float), 0, 1)[..., None]; return np.asarray(a) * (1 - k) + np.asarray(b) * k


@boss
def trum_02(): return ferryman('trum_02')


@boss
def trum_02_2(): return ferryman('trum_02_2', True)


def ferryman(name, rage=False):
    """rage: his second form, which the game puts in his place at the burst of 'phase' (CHUAN-TRUM.md); the same bones and moves."""
    h = Human(3.30, wide=1.04, limb=.86, headk=1.16, leg=1.0, seed=23); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; wedge(sk, 'spine2', 'chest', A(0, up(1.135), 0)); h.TR = ['hips', 'spine', 'spine2', 'chest']; P = lambda x, y, z: A(x, y, z) * k; g = np.random.default_rng(7)
    # ---- the face of water, in a hood of old sail
    h.h = dict(clay=Clay((-.16, -.12, -.21), (.16, .30, .16), .02)); n0 = len(M.parts); hood(h, 'ffffff', True, .040, 1, .020, .10, .02)
    for q in M.parts[n0:]:      # old sailcloth: it hangs in folds, the threads show, tar and salt have dried in it
        v = (q.v - J['head']) / h.hk; q_ = np.arctan2(v[:, 0], v[:, 2] + .02); fo = np.sin(q_ * 9 + 5 * fbm(v, 9.) + v[:, 1] * 16) * smooth(.24, .08, v[:, 1]); q.v = q.v + q.n * ((.0125 * fo + .014 * (fbm(v, 17.) - .5)) * h.hk)[:, None]; w_ = .5 + .5 * np.sin(v[:, 1] * 520) * np.sin(q_ * 60); q.col = q.col * ((.62 + .34 * fo * .5 + .70 * fbm(v + 3., 12.)) * (.88 + .24 * w_))[:, None]; q.col = mixc(q.col, np.array([.16, .15, .13]), smooth(.56, .72, fbm(v + 8., 8.)) * .75)
    ed = np.linspace(-2.75, 2.75, 74); g1 = np.random.default_rng(17); rr_ = np.interp(np.abs(ed), np.radians([0, 30, 60, 90, 120, 150]), [.112, .100, .089, .088, .096, .114]) + .004; rim_ = np.stack([np.sin(ed) * rr_, .12 + np.cos(ed) * rr_, np.interp(np.abs(ed), np.radians([0, 30, 60, 90, 120, 150]), [.096, .108, .110, .101, .092, .092]) + .004 + .002 * np.sin(ed * 7)], 1); q = rim_; T_ = unit(np.gradient(q, axis=0)); fr = []
    for i in range(74): L_ = g1.uniform(.010, .042) * (1.6 if g1.random() < .16 else 1); inn = unit(A(0, .118, .102) - q[i]); d_ = unit(inn * .55 + A(0, -.75, .10) + T_[i] * g1.uniform(-.3, .3)); fr.append(tube(np.array([q[i] - inn * .012, q[i] + d_ * L_ * .5 + A(0, 0, .004), q[i] + d_ * L_ + A(g1.uniform(-.004, .004), 0, 0)]), np.array([[.0052, .0014], [.0038, .0012], [.0006, .0006]]) * g1.uniform(.6, 1.3), 5, n=6, ref=T_[i], stuff=CLOTH, slot=1, col=np.ones(3) * g1.uniform(.30, .75)))
    h.onhead(tube(rim_, np.stack([np.full(74, .0075), .0058 * (1 + .25 * np.sin(np.arange(74) * 1.7))], 1), 8, stuff=CLOTH, slot=1, col=(.52, .50, .46))); h.onhead(join(fr))
    for L_, off, sd in ((.62, .150, 5), (.86, .143, 9)):      # two layers of rotten sail laid over it, each torn off at its own height
        na, nb = 61, 12; qa = np.linspace(.75, TAU - .75, na); g2 = np.random.default_rng(sd); drop = L_ * (.80 + .34 * fbm(np.stack([np.sin(qa), np.cos(qa), 0 * qa + sd], 1), 4.) - .22 * (g2.random(na) < .22)); u_ = np.linspace(0, 1, nb)[:, None] * drop[None, :]; th = .30 + u_ * 1.9; side = np.minimum(th, PI / 2); down = np.maximum(th - PI / 2, 0); wv_ = .006 * np.sin(qa * 13 + sd) * smooth(.2, .9, u_); R2 = (off + .010 * down + wv_)
        G = np.stack([np.sin(qa) * np.sin(side) * R2 * .97, .135 + np.cos(side) * R2 * 1.03 - down * .115, -.018 + np.cos(qa) * np.sin(side) * R2 * 1.02 - .020 * smooth(0, 1, down)], -1); z = sheet(G, .0022, G - A(0, .10, -.018), hem=False, stuff=CLOTH, slot=1); wt = np.tile(np.linspace(0, 1, nb).repeat(na), 2); z.col = z.col * ((.45 + .75 * fbm(z.v + sd, 13.)) * (1 - .45 * smooth(.6, 1., wt)))[:, None]; h.onhead(z)      # its hem, rolled, and torn to threads that hang before the water
    w = np.linspace(0, 1, 34); a = np.linspace(0, TAU, 73); R_, Q = np.meshgrid(w, a, indexing='ij'); rip = .0035 * np.sin(R_ * 26 + .5 * np.sin(Q * 3)) * (1 - R_ * .6); G = np.stack([np.sin(Q) * R_ * .080, .110 + np.cos(Q) * R_ * .108, .080 - .040 * R_ ** 2 + rip], -1); f = sheet(G, .004, (0, 0, 1), hem=False, stuff=STONE, col=hexc('0a1517')); rr = np.r_[R_.ravel(), R_.ravel()]; f.glow = np.zeros(len(f.v)); h.onhead(f); h.onhead(_orb((0, .110, .012), .075, 12, (1, 1.3, .6), stuff=CLOTH, col=(.02, .03, .03)))
    for r0, gl, a0, a1 in ((.58, .055, -.9, .5), (.76, .075, .8, 1.9), (.80, .05, 4.3, 5.5), (.93, .06, -.5, .9)):      # ripples that run out and break, they never close
        q_ = np.linspace(a0, a1, 40); rr_ = r0 * (1 + .05 * np.sin(q_ * 3 + r0 * 9)); f = np.sin(np.linspace(0, PI, 40)) ** .6; h.onhead(tube(np.stack([np.sin(q_) * rr_ * .080, .110 + np.cos(q_) * rr_ * .108, .0832 - .040 * rr_ ** 2], 1), .0003 + .0013 * f, 6, stuff=GLOW, slot=5, glow=gl * (1.6 if rage else 1.)))
    for e in (1, -1): h.onhead(tube([(e * .014, .1225, .0775), (e * .029, .1262, .0770), (e * .046, .1320, .0700)], [.0010, .0044, .0008], 8, n=14, stuff=GLOW, slot=5, glow=.62)); h.onhead(tube([(e * .006, .124, .0830), (e * .024, .1335, .0835), (e * .052, .1425, .0750)], [.0020, .0066, .0014], 7, n=14, stuff=STONE, col=hexc('081214')))      # two lights far down under it, and the shadow of a brow
    # ---- robe, sleeves, legs
    h.trousers(col='3b4143', low=.20, slot=0); h.boots(.34, '3a322b', straps=3, buckle=IRON, grow=.018); sh = h.shirt(.016 * k, .80, .030 * k, .90, col='ffffff', amp=1.7, slot=1, tris=22000)
    def torn(q): return .05 * k * np.interp((q % TAU) / TAU, np.linspace(0, 1, 40), np.random.default_rng(5).random(40)) + .07 * k * np.interp((q % TAU) / TAU, np.linspace(0, 1, 14), np.random.default_rng(6).random(14))
    h.skirt(up(1.02), up(.10), .11 * k, 11, .016 * k, 'ffffff', grow=.020 * k, rows=52, cols=180, slot=1, thick=.010, edgefn=torn); s_ = M.parts[-1]; lo = smooth(.62 * k, .10 * k, s_.v[:, 1]); s_.col = s_.col * (1 - .38 * lo * (.6 + .8 * fbm(s_.v, 2.4)))[:, None]
    h.skirt(up(1.03), up(.42), .10 * k, 7, .018 * k, 'ffffff', grow=.034 * k, rows=30, cols=96, slot=4, thick=.010, a0=.75, a1=TAU - .75, edgefn=lambda q: torn(q * 1.7 + 1) * 2.4 + .10 * k * np.abs(np.sin(q * 9.5)) ** 3); s_ = M.parts[-1]; hl = smooth(.80 * k, .44 * k, s_.v[:, 1]); s_.col = s_.col * ((.34 + .62 * fbm(s_.v * A(1, .3, 1), 5.)) * (1 - .55 * hl * (.5 + fbm(s_.v, 2.4))))[:, None]
    b, _, _ = h.band(sh, up(1.03), .062 * k, .012, '4a3a2a', ['hips', 'spine'], lift=.022 * k); hang_at = lambda an, y=1.02: A(*(h.trunk.hit(A(np.sin(an) * .7, up(y), np.cos(an) * .7)[None], -A(np.sin(an), 0, np.cos(an))[None], .058 * k, 1.2)[0]))
    h.hands(skin='7f8d86', grow=.003)
    # ---- a cape of rushes, laid in three rows
    for i, (y, r, L, n_) in enumerate(((1.335, .205, .27, 200), (1.40, .185, .24, 190), (1.455, .105, .21, 150))):
        q = np.linspace(0, TAU, 60); o = np.stack([np.sin(q), 0 * q, np.cos(q)], 1); ring = np.stack([np.sin(q) * r * 1.22, y - .03 * np.cos(q), np.cos(q) * r * .80 - .005], 1) * k; ii = g.integers(0, 59, n_); d = o[ii] * .60 + A(0, -.55, 0) + g.normal(size=(n_, 3)) * .14; ln = L * k * g.uniform(.7, 1.12, n_)
        z = locks(ring[ii] + g.normal(size=(n_, 3)) * .012, d, ln, .020, .35, 5, 4, (0, -1, 0), .55, .05, 11 + i, col=hexc('6e6448') * (.62 + .16 * i), tipcol=hexc('3f3d2c'), vary=.30, stuff=HAIR, norm=o[ii]); M.add(z, ['chest', 'claviL', 'claviR', 'armL', 'armR', 'spine2'], eps=.12, soft=0); hush(sk, z, [(['armL', 'armR'], .5)], 0)
    # ---- a beard of wet hair and weed, down to the belt
    hd = J['head']; bp = [hd + P(0, .01 - .135 * i, .085 + .018 * i) for i in range(5)]; ch = sk.chain('rau', 'head', bp, .04, kind='hair', stiff=2.4, drag=.55, grav=1.2); pad(sk, M); n_ = 300; r_ = np.stack([g.uniform(-.056, .056, n_), g.uniform(-.020, .030, n_), g.uniform(.055, .085, n_)], 1) * k + hd; ln = .50 * k * g.uniform(.45, 1.05, n_) * (1 - 5 * np.abs(r_[:, 0] / k) ** 1.2); z = locks(r_, np.tile(A(0, -1, .22), (n_, 1)) + g.normal(size=(n_, 3)) * .09, ln, .0092, .5, 9, 5, (0, -1, 0), .25, .22, 5, col=hexc('3c423e'), tipcol=hexc('6d7262'), vary=.45, stuff=HAIR); M.add(z, w=along(sk, z, ch, np.clip((bp[0][1] - z.v[:, 1]) / (.54 * k), 0, 1), 'head'))
    # ---- the boat
    B = sk.add('thuyen', 'chest', P(0, 1.42, -.16), P(0, 1.9, -.05), .1); pad(sk, M); sp_ = .80 if rage else 0.; G, C, N, wd, dp, s, u = hull(k, 1, sp_); G2, _, N2, _, _, s2, u2 = hull(k, 2, sp_); u = u2; m_ = G2.shape[0] * G2.shape[1]
    if rage: p = halves(G2, m_)
    else: p = sheet(G2, .034, N2[:, None] * np.ones((1, len(u2), 1)), (3.6, 1.5), stuff=WOOD)
    V = p.v; low = smooth(1.15 * k, .55 * k, V[:, 1]); st = fbm(V, 2.2, 3)[:, None]
    p.col = WET * (.44 + .80 * st) * (.88 + .24 * grain(V * A(1, .25, 1), 20.)[:, None]); p.col[m_:2 * m_] *= .50; gr = smooth(.50, .66, fbm(V + 7, 3., 3) + .22 * low)[:, None] * .80; p.col = p.col * (1 - gr) + WEED * (.5 + .7 * grain(V, 26.)[:, None]) * gr; line = np.exp(-((np.tile(np.abs(u), G2.shape[0]) - .5) / .06) ** 2); p.col[:m_] = p.col[:m_] * (1 - .55 * line[:, None]) + hexc('33504e') * .50 * line[:, None]      # what is left of a painted band
    ck = cracks(V * A(1, .16, 1), 7., .07, 5.) ; p.col = mixc(p.col, TAR * .6, ck * .8); p.col = mixc(p.col, TAR, .80 * smooth(.58, .72, fbm(V * A(1, .5, 1) + 31, 2.6))); p.col = mixc(p.col, hexc('a19c8c') * .8, .5 * smooth(.62, .74, fbm(V * A(1, .3, 1) + 12, 7.)) * smooth(1.4 * k, .9 * k, V[:, 1]))      # tar, seams and salt
    hole = np.linalg.norm((V - G[25, 30]) * A(1, .75, 1), axis=1) < .16 + .05 * grain(V, 9.); p = cull(p, ~hole); M.add(p, B, soft=0)
    if not rage:      # nails along the planks
        for i in range(8, 108, 9):
            for j in (7, 20, 33, 47, 60, 73): M.add(lathe([(.011, -.004), (.010, .004), (.006, .008), (0, .009)], 7, stuff=METAL, slot=3, col=(.5, .45, .4)).map(frame(N2[i]) @ rot((1, 0, 0), PI / 2), G2[i, j] + N2[i] * .018), B, soft=0)
    wood = lambda pts, r, col=WET * .72, n=40, **q: M.add(tube(curve(pts, n), r, 8, stuff=WOOD, col=col, **q), B, soft=0)
    for j in (0, -1): wood(G[:, j] + N * .010, .036, WET * .55, 60)      # gunwales
    keel = C + N * .030; wood(keel, np.linspace(.046, .060, 57), WET * .62, 80)      # the keel runs on into a stem that curls back over the bow
    bw = keel[-1]; sw = np.linspace(0, 1, 64); an = 1.15 * TAU * np.clip((sw - .36) / .64, 0, 1) ** .92; rs = .150 - .112 * np.clip((sw - .36) / .64, 0, 1); c0_ = bw + A(0, .30, -.105); vol = np.stack([0 * sw, c0_[1] + np.sin(an) * rs, c0_[2] + np.cos(an) * rs], 1); neck = curve([bw - (keel[-1] - keel[-4]), bw, bw + A(0, .10, .050), bw + A(0, .21, .058), c0_ + A(0, 0, .150), vol[26]], 40); st_ = np.r_[neck[:32], vol[24:]]; st_ = curve(st_[::3], 110); rad = np.interp(np.linspace(0, 1, 110), [0, .12, .35, .6, .93, 1.], [.060, .058, .050, .040, .026, .020]) * (1 + .05 * np.sin(np.linspace(0, 60, 110)))
    M.add(tube(st_, np.stack([rad * .80, rad], 1), 16, ref=(1, 0, 0), stuff=WOOD, col=WET * .58), B, soft=0); M.add(_orb(st_[-1], .036, 14, (1.1, 1, 1), stuff=WOOD, col=WET * .5), B, soft=0)
    for q0 in (16, 22, 28): M.add(tube(np.stack([st_[q0] + frame(unit(st_[q0 + 1] - st_[q0 - 1])) @ A(np.cos(t_) * .060, np.sin(t_) * .060, (t_ / TAU - 1.5) * .012) for t_ in np.linspace(0, 3 * TAU, 54)]), .0075, 5, stuff=HAIR, col=HAIR_ * 1.4), B, soft=0)      # hair wound round its neck
    rage or wood([G[0, 0], G[0, 10], G[0, 20], G[0, 30], G[0, 40]], .040, WET * .6, 20)
    for i in (6, 14, 22, 30, 38, 46):
        if rage and i < 34: [wood(np.r_[q_, [q_[-1] + (q_[-1] - q_[-2]) * (2.0 + (i % 5))]], np.r_[np.linspace(.034, .022, 23), .006], WET * .42, 24) for q_ in (G[i, 19::-1] * .985 + A(0, 0, .02), G[i, 21:] * .985 + A(0, 0, .02))]; continue      # bare ribs run out past the planks like fingers
        wood(G[i] - N[i] * .030, .022, WET * .5, 24)      # ribs inside
    for i in (() if rage else (10, 34)): wood([G[i, 1] - N[i] * .02, G[i, -2] - N[i] * .02], .034, WET * .66, 6)      # benches
    for i in range(0 if rage else 5): j = 24 + i % 2; c0 = G[23 + i, 27 + i % 3]; M.add(box(c0 + N[25] * .035, (.44, .075, .022), rot((0, 0, 1), .5 + .15 * i) @ rot((1, 0, 0), .25), .006, stuff=WOOD, col=WET * (.5 + .1 * i)), B, soft=0) if i in (1, 3) else None      # two boards nailed over the hole
    r_ = np.array([G[g.integers(2, 50), g.integers(3, 38)] for _ in range(70)]); [M.add(lathe([(.030, -.01), (.022, .018), (.012, .026), (.009, .014), (0, .010)], 7, stuff=BONE, col=hexc('8d8a7a') * g.uniform(.5, 1.)).map(frame(N[20]) @ rot((1, 0, 0), PI / 2), q + N[20] * .012, g.uniform(.6, 1.5)), B, soft=0) for q in r_ if q[1] < 1.35 * k and np.linalg.norm(q - G[25, 30]) > .3]      # barnacles
    # weeds and human hair trail from the gunwales
    for sd, j in ((1, 0), (2, -1)):
        q = G[4:40:1, j]; ii = g.integers(0, len(q), 90); z = locks(q[ii], np.tile(A(0, -1, -.1), (90, 1)) + g.normal(size=(90, 3)) * .18, g.uniform(.12, .46, 90), .017, .35, 6, 4, (0, -1, 0), .4, .12, 20 + sd, col=WEED * .8, tipcol=hexc('4d5038'), vary=.4, stuff=HAIR); M.add(z, B, soft=0)
    # ropes of hair hold the boat to him, over the shoulders and across the breast
    HANG = []; hair = lambda pts, bind, r=.030, eps=.08: [M.add(tube(curve(pts, 40) + np.stack([np.cos(np.arange(40) * 1.1 + f_) * r * .55, 0 * np.arange(40), np.sin(np.arange(40) * 1.1 + f_) * r * .55], 1), r * .62, 6, stuff=HAIR, col=HAIR_ * (1 + .5 * f_ / 3)), bind, eps=eps, soft=0) for f_ in (0, 2.1, 4.2)]
    for e in (1, -1): q = [G[33, 1 if e * G[33, 1, 0] > 0 else -2], P(e * .235, 1.47, -.13), P(e * .165, 1.495, .0), P(e * .135, 1.455, .12), P(e * .06, 1.36, .195), P(-e * .10, 1.18, .195), P(-e * .20, 1.08, .10)]; hair(q, ['chest', 'spine2', 'spine'])
    if rage: drowned(h, k, sk, M, B)
    # ---- the bell under the bow, held by ten chains
    top = C[-5] + A(0, -.115 * k, .02 * k); bl = bell(1.40, 3, (.95, .95, .9)); cb = sk.chain('chuong', B, [top + A(0, .22, 0), top, top + A(0, -.34, 0)], .05, kind='hang', stiff=13., drag=.50, grav=5.); pad(sk, M); HANG.append(cb[0]); M.add(bl.map(None, top), cb[1], soft=0)
    for i, r_i in enumerate((56, 52, 48, 44, 39)):
        for j in (1, -2): z, t = links([G[r_i, j], (G[r_i, j] + top) / 2 + A(0, -.05, 0), top + A(0, .02, 0)], .034, .0072, col=(.62, .58, .50)); W = np.zeros((len(z.v), len(sk.names))); W[:, sk.i(B)] = 1 - t; W[:, sk.i(cb[1])] = t; M.add(z, w=W)
    # ---- what the travellers paid with, on his belt
    thr = lambda a, b: (cord(a, b, .009, '2a2624', 4), 0); sp = dict(stiff=8., drag=.60, grav=4.)
    for i, (an, L, mo) in enumerate(((.42, .13, .2), (-.36, .24, 1.), (1.02, .22, 0), (-1.00, .10, .5), (1.62, .12, .8), (-1.66, .24, 0.))):
        q = hang_at(an); z = face_(i, 1.42, mo, ('a89c80', '94937f', 'aa9c86', '99866a', '959a89', 'aca591')[i]); z.v = z.v - A(0, .165, 0) * 1.42 + A(0, 0, .04); z = z.map(rot((0, 1, 0), an)); HANG.append(hung(sk, M, 'mat%d_' % i, 'hips', q, L * k * .6, z, 1, thr, sp)[0])
    for i, (an, m) in enumerate(((.06, 8), (.70, 6), (-.68, 9), (-1.34, 7))): q = hang_at(an); HANG.append(hung(sk, M, 'xu%d_' % i, 'hips', q, .06, coins(m, 1.5), 1, thr, sp)[0])
    lg = join([box((0, 0, 0), (.30, .38, .085), None, .012, stuff=LEATHER, col=hexc('4a2c22')), box((.012, 0, 0), (.285, .355, .066), None, .004, stuff=CLOTH, col=hexc('cbbd98'))] + [tube([[-.15, y, .048], [.15, y, .048]], .010, 6, n=3, stuff=METAL, slot=3) for y in (.10, -.10)]); an = -2.15; q = hang_at(an); HANG.append(hung(sk, M, 'so', 'hips', q, .10, lg.map(rot((0, 1, 0), an), A(0, -.20, 0) + A(np.sin(an), 0, np.cos(an)) * .05), 1, thr, sp)[0])
    # a cradle hangs from the side of the boat, empty
    cr = [sheet(np.stack([np.stack([x_ + 0 * w_, -.17 * np.cos(w_ * 1.35), .17 * np.sin(w_ * 1.35)], 1) for x_ in np.linspace(-.24, .24, 5) for w_ in [np.linspace(-1, 1, 11)]]), .018, None, (.5, .5), stuff=WOOD, col=hexc('8a6440'))] + [slab([(-.17, -.02), (-.15, -.17), (0, -.21), (.15, -.17), (.17, -.02), (.10, .10 if e < 0 else .02), (-.10, .10 if e < 0 else .02)], .024, .005, stuff=WOOD, col=hexc('7a5636')).map(rot((0, 1, 0), PI / 2), (e * .24, 0, 0)) for e in (1, -1)] + [tube([[e * .17, -.20, -.20], [e * .17, -.245, 0], [e * .17, -.20, .20]], .016, 6, n=9, stuff=WOOD, col=hexc('5a3e28')) for e in (1, -1)] + [lathe([(0, .0), (.10, -.02), (.13, -.08), (.11, -.12), (0, -.13)], 12, stuff=CLOTH, slot=6, col=(.8, .8, .8))]
    HANG.append(hung(sk, M, 'noi', B, G[16, 0] + A(.02, -.02, -.03), .26, join(cr).map(rot((0, 1, 0), PI / 2), (.10, -.20, 0)), 1, lambda a, b: links([a, b], .034, .0072, col=(.6, .56, .5)), sp)[0])
    # one more face, hidden in his robe until he takes it out (great7)
    z = face_(9, 1.55, .9, 'd8d2c0'); sk.add('matna', 'hips', P(0, 1.0, .0), P(0, 1.1, .0), .05); pad(sk, M); M.add(z.map(None, P(0, 1.0, .0)), 'matna', soft=0); M.parts[-1].clear = 1.
    # ---- the oar: a blade below, the lantern that calls the shadows above
    n_ = 40; y = np.linspace(-(DOWN - .50), UP - .03, n_) * k; oar = [tube(np.stack([.014 * np.sin(y * 1.7), y, .010 * np.sin(y * 2.3 + 1)], 1), .036 * (1 + .10 * np.sin(y * 5)), 10, stuff=WOOD, col=hexc('3c342a'))]; bl_ = [(-.022, .06), (-.060, -.06), (-.088, -.20), (-.092, -.40), (-.070, -.50), (-.030, -.47), (.012, -.505), (.050, -.49), (.088, -.41), (.090, -.20), (.060, -.06), (.022, .06)]
    z = slab(np.array(bl_) * k, .052, .018, (0, -(DOWN - .505) * k, 0), stuff=WOOD, col=hexc('40382d')); z.col = z.col * (.55 + .7 * fbm(z.v, 4.)[:, None]); lw = smooth(-(DOWN - .22) * k, -DOWN * k, z.v[:, 1])[:, None]; z.col = z.col * (1 - .7 * lw) + hexc('2f4a44') * .7 * lw; oar.append(z)
    for yy in (-.62, -.68, -.36, -.05, .05, .45): oar.append(tube(np.stack([np.cos(np.linspace(0, 5 * TAU, 50)) * .043, yy * k + np.linspace(-.045, .045, 50), np.sin(np.linspace(0, 5 * TAU, 50)) * .043], 1), .011, 5, stuff=HAIR, col=HAIR_ * 1.3))
    for i, yy in enumerate((-.86, -.95, -1.05)): oar.append(box((.02 * (-1) ** i, yy * k, .032), (.13, .085, .006), rot((0, 0, 1), .2 * (-1) ** i), .002, stuff=CLOTH, col=hexc('6a5f48')).tint(lambda v, c: c * (.8 + .3 * grain(v, 20.)[:, None])))      # ferry tickets, nailed on
    hk = np.linspace(0, 3.9, 14); rh = .070 * k; hook = np.stack([0 * hk, UP * k - .04 * k + np.sin(hk) * rh + .05 * k, rh - np.cos(hk) * rh], 1); oar.append(tube(np.r_[[[0, (UP - .06) * k, 0]], hook], .019, 8, n=40, stuff=METAL, slot=3, col=(.55, .52, .46))); oar.append(lathe([(0, -.06), (.048, -.06), (.052, .02), (.044, .06), (0, .07)], 12, stuff=METAL, slot=3, col=(.6, .56, .5), edge=.3).map(None, (0, (UP - .05) * k, 0)))
    if rage:      # an anchor's flukes have been lashed to the blade, and a ghost light runs up the shaft
        for e in (1, -1): fl_ = curve([(0, -(DOWN - .56) * k, 0), (e * .13 * k, -(DOWN - .60) * k, 0), (e * .25 * k, -(DOWN - .78) * k, 0), (e * .27 * k, -(DOWN - .92) * k, 0)], 26); oar.append(tube(fl_, np.r_[np.linspace(.036, .030, 17), .034, np.linspace(.056, .004, 8)], 9, stuff=METAL, slot=3, col=(.26, .24, .23)))
        ty = np.linspace(-.55, .62, 120) * k; oar.append(tube(np.stack([np.cos(ty * 7) * .046, ty, np.sin(ty * 7) * .046], 1), .0065, 5, stuff=GLOW, slot=5, glow=.35))
    pad(sk, M); h.held(join(oar), 'R'); gR = h.grip * A(-1, 1, 1); q0 = gR + TOZ @ (hook[-4] + A(0, -.03, 0))
    lp = lamp(1.75, glow=1.0, slot=5, iron=(.60, .56, .48)); HANG.append(hung(sk, M, 'den', 'itemR', q0, .14 * k, lp, 2, lambda a, b: links([a, b], .034, .0080, col=(.6, .56, .5)), dict(stiff=14., drag=.50, grav=5.))[0])
    sk.shield('spine2', P(0, 1.30, -.02), P(0, 1.10, .0), .16 * k)
    sk.shield('root', (0, -30, -1), (0, -30, 1), 30.02)      # the ground: what hangs lies on it when he has fallen
    for q in sk.springs:
        for n_, r_ in (('chuong', .13), ('den', .26), ('noi', .18), ('mat', .09), ('xu', .05), ('so', .10)):
            if q['root'].startswith(n_): q['r'] = r_; q['kind'] = 'hair' if n_ in ('chuong', 'den') else q.get('kind', '')
    return motion(h, k, sk, M, HANG, name, rage, G)


def pose_(x=.0, y=.0, z=.0, hip=(0, -.03, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.03, .05, 0, 0), R=(.03, -.06, 0, 0), at=(-.47, 1.15, .23), u=(.02, 1, .02), fr=(0, 0, 1), sl=.05, free=1., lh=(.25, 1.04, .36), al=(-.25, .05, 1), pal=(0, 1, 0), on=-.36, curl=.35, boat=0.):
    """One pose, lengths in units of the body. at, u: right fist and the way the oar points (to the lantern); on: where the left fist holds it; free 1: the left hand is open at lh."""
    return np.array([x, y, z, *hip, *hr, *head, *L, *R, *at, *u, *fr, sl, free, *lh, *al, *pal, on, curl, boat], float)


def soft(go, s=.055):
    """The lean that a dance gives the trunk (Dance.push) turns over within one picture when he stops short; with long wings, or a long oar, that is a jerk of a metre. Here it swings over instead."""
    for c in go.__closure__:
        D = c.cell_contents
        if hasattr(D, 'push') and hasattr(D, 'want'): lim = lambda i, q, a, b: ndimage.gaussian_filter1d(np.clip(q * D.push[:, i], a, b), s * D.N, mode='nearest') / q; D.push = np.stack([lim(0, -.022, -.12, .12), lim(1, .030, -.16, .20)], 1)
    return go


def motion(h, k, sk, M, HANG, name='trum_02', rage=False, G_=None):
    m = Rower(h, .34); C = Clips(sk)

    def aside(p, at, u, sl):
        """Where the oar would dip into his robe the fist gives way a little (a hand's breadth at most), straight away from the robe."""
        hp, ch = p.glob('hips')[1] / k, p.glob('chest')[1] / k; w = unit(A(*u)); X = A(*at) + w * np.linspace(sl - DOWN, sl + UP * .8, 40)[:, None]; on_ = np.clip((X[:, 1] - hp[1]) / max(ch[1] - hp[1], .1), 0, 2.2); ax_ = hp + (ch - hp) * on_[:, None]; dn = np.clip((hp[1] - X[:, 1]) / hp[1], 0, 1); r_ = .215 + .085 * dn + .10 * smooth(ch[1] + .10, ch[1] + .24, X[:, 1]); d = np.hypot(X[:, 0] - ax_[:, 0], X[:, 2] - ax_[:, 2]); ok = X[:, 1] < ch[1] + .62; g_ = (r_ - d) * ok - 9. * ~ok; i = np.exp(g_ / .02); i /= i.sum(); g_ = float((g_ * i).sum()); q = ((X - ax_) * i[:, None]).sum(0); q[1] = 0; return A(*at) + q / max(np.hypot(q[0], q[2]), .05) * .070 * float(smooth(-.030, .050, g_))

    def arms(p, v, give=0.):       # give: the helping left fist lies aslant on the oar while it is wound far back
        at, u, fr = v[20:23], unit(v[23:26]), v[26:29]; at = aside(p, at, u, v[29]); m.oar(p, at, u, fr, v[29], (-.85, -.35, -.55)); b = v[30]; q = m.fist; hold = (q / k + u * (v[40] + 0.)); goal = hold * (1 - b) + v[31:34] * b
        if b < .5: m.grip(p, 'L', goal + A(-.01, -.01, -.02) * give, u + A(-.20, -.07, .09) * give, elbow=A(.85, -.35, -.40) + A(-.08, .31, -.07) * give, own=False, flip=True)
        else: m.hand(p, 'L', goal, (.85, -.45, -.5), along=v[34:37], palm=v[37:40], curl=v[41])
        c = smooth(.15, .85, b); m.curl(p, 'L', 1.25 * (1 - c) + v[41] * c)
        if (now['new'] or now['ease']) and 'L' in p.hold: x_ = p.hold['L']; p.hold['L'] = x_ * float(smooth(1.3, .5, abs(x_)) * smooth(.5, .2, b)); m.curl(p, 'L', 1.25 * (1 - c) + v[41] * c)      # where the shaft lies along the palm the fingers would jump from one slant to the other
        p.turn('thuyen', v[42], 0, 0); return p

    now = dict(t=0., beats=[], secs=1., limp=0., new=False, ease=False)      # ease: the slant the fingers close on comes and goes softly; attack1 takes only this from the new moves

    def ghost(p):
        """The shadow's arms: they float; before every blow one draws back and comes down with it (both with the last)."""
        if not rage: return
        t, L = now['t'], now['limp']; T = now['secs']
        for S, e, q0 in (('L', 1, 0.), ('R', -1, .4)):
            back = hit = 0.; n = len(now['beats']); w_ = TAU * (t / T * max(round(T / 3.2), 1) + q0)
            for i, b_ in enumerate(now['beats']):
                if i % 2 != (e < 0) and i != n - 1: continue
                gap = b_ - (now['beats'][i - 1] if i else 0); am = min(1., gap / 1.15) * (gap > .5); w0 = min(.62, gap * .62); back = max(back, am * pulse(t, b_ - w0 - .30, b_ - w0 * .62, b_ - w0 * .58, b_ + .02)); hit = max(hit, am * pulse(t, b_ - w0 * .60, b_ + .03, b_ + .20, b_ + .85))
            r = 1 - L; p.face('bong1' + S, Rotation.from_rotvec(Rotation.from_matrix(p.glob('thuyen')[0]).as_rotvec() * (.45 + .55 * L)).as_matrix()); p.turn('bong1' + S, (-.15 * back + .24 * hit + .05 * np.sin(w_)) * r, 0, e * (.12 * back - .14 * hit + .06 * np.sin(w_ + .8)) * r); p.turn('bong2' + S, (-.12 * back + .20 * hit + .05 * np.sin(w_ - .6)) * r, 0, e * .05 * np.sin(w_ + .2) * r); p.turn('bong3' + S, (-.10 * back + .14 * hit + .07 * np.sin(w_ - 1.2)) * r, -e * .10 * hit * r, 0); p.turn('bong4' + S, (-.14 * back + .12 * hit + .08 * np.sin(w_ - 1.8)) * r, 0, 0); p.turn('bong5' + S, (-.20 * back + .16 * hit) * r, 0, 0)
            for j in range(5): p.turn('mong%d%s' % (j, S), -.25 * back + .30 * hit + .10 * np.sin(w_ - 2.2 - j * .4) + .25 * L, 0, 0)

    def body(v):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', v[12], v[13], v[14], v[15], .22); m.leg(p, 'R', v[16], v[17], v[18], v[19], .30); return p

    def show(v, give=0.): p = body(v); arms(p, v, give); m.skirts(p); ghost(p); return upright(p, HANG)

    def feet(t, T, K, v, secs):
        """Between two poses a foot that has to go elsewhere is lifted and set down, first one, then the other; it does not slide."""
        i = int(np.clip(np.searchsorted(T, t, 'right') - 1, 0, len(T) - 2)); x = (t - T[i]) / (T[i + 1] - T[i]); a, b = K[i], K[i + 1]; long_ = (T[i + 1] - T[i]) * secs > .34; first = 12 if a[1] <= b[1] else 16
        for o in (12, 16):
            q = smooth(*((.04, .54) if o == first else (.48, .98)) if long_ else (.05, .95), x); d = np.hypot(*(b[o:o + 2] - a[o:o + 2])); v[o:o + 4] = a[o:o + 4] + (b[o:o + 4] - a[o:o + 4]) * q; v[o + 2] += min(.08, .6 * d) * np.sin(PI * q)
        return v

    def play_(name, secs, keys, marks=None, after=None):
        if ONLY and name not in ONLY: return
        way = WAY.get(name); T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; bt = [marks[q] for q in sorted(marks, key=marks.get)] if marks else []

        n = int(round(secs * 60)); V = np.array([kf(i / n, T, K) for i in range(n + 1)]); cols = [*range(12), *range(20, 43)]
        def row(t): x = np.clip(t, 0, 1) * n; i = min(int(x + 1e-6), n - 1); q = x - i; return V[i] * (1 - q) + V[i + 1] * q

        def f(t): now.update(t=t * secs, beats=bt, secs=secs, ease=name == 'attack1'); return (after or (lambda p, t_: p))(show(feet(t, T, K, row(t), secs) if name.startswith('great') and not way else row(t), pulse(t, 0, .1, .38, .42) * (name == 'attack1')), t * secs)
        go_ = soft(danced(m, f, secs, way, quick=.34)) if way else f; ends = ['itemR', 'handL', 'handR'] + (['mong%d%s' % (j, S) for j in (0, 2, 4) for S in 'LR'] if rage else []); at_ = {}; todo = range(n + 1)
        for _ in range(9 if way else 0):      # an old man's arm and a long oar: what would be quicker than the eye starts earlier and arrives later
            for i in todo: sk.turns, sk.asked, sk.elbows, sk.bends, sk.calls, sk.was, sk.now, sk.astray, sk.short, sk.frame = {}, {}, {}, {}, {}, {}, {}, 0., (0., 0), 0; p = go_(i / n); at_[i] = np.array([p.glob(b)[1] for b in ends])
            hot = np.array([np.linalg.norm(at_[i + 1] - at_[i], axis=1).max() for i in range(n)]) > .34
            if not hot.any(): break
            w_ = np.clip(ndimage.gaussian_filter1d(ndimage.maximum_filter1d(np.r_[hot, False].astype(float), 9), 2.5), 0, 1)[:, None]; V[:, cols] = V[:, cols] * (1 - w_) + ndimage.gaussian_filter1d(V[:, cols], 2.5, axis=0) * w_; todo = np.flatnonzero(w_[:, 0] > .003)
        C.bake(name, go_, secs, False, marks=marks)
    # where he goes: heavy, bent, and quicker than he looks: he throws himself after his oar as a man does who pushes a boat off
    WAY = {
        'attack1': Way().at(.35, -.05, -.06, -.07).at(.62, -.10, -.18, -.16).lunge(1.05, .26, .04, back=0, a=.05, wind=.40, stay=.04).lunge(1.36, .42, -.08, back=-.02, a=-.06, wind=.18, stay=.02).leap(1.48, 1.67, .16, x=0, z=.60).at(1.92, 0, .60).home(2.6),
        'attack2': Way().at(.35, 0, -.12).at(.78, -.10, .02, -.12).lunge(1.05, .26, .10, back=-.03, a=.10, wind=.24).lunge(1.35, .34, -.08, back=0, a=-.10, wind=.18).home(2.3),
        'howl': Way().at(.45, 0, -.12).at(.95, .05, .06, .08).at(1.30, -.08, .08, -.10).at(1.75, .06, .05, .07).home(2.6),
        'attack3': Way().at(.40, -.05, -.16, -.06).at(.82, -.06, -.26, -.11).lunge(1.05, .40, .04, back=0, a=.04, wind=.27, stay=.10).at(1.34, .02, .30, 0).leap(1.52, 2.0, .52, x=0, z=.62).at(2.24, 0, .62).home(3.0),
        'attack4': Way().at(.34, .08, -.06, .18).at(.62, -.08, -.16, -.16).lunge(1.05, .24, -.02, back=0, a=.05, wind=.40, stay=.12).spin(1.30, 2.06, 1, x=.06, z=.42).lunge(2.12, .48, .10, back=-.05, a=.06, wind=.17, stay=.10).at(2.44, .10, .44, .18).home(3.0),
        'great3': Way().at(.80, -.05, -.18, -.07).lunge(1.05, .32, 0, back=0, wind=.22).at(1.55, .10, .34, .10).spin(1.72, 2.74, 1, x=-.04, z=.14).at(2.98, .04, .20, .13).at(3.30, .04, .16, .10).leap(3.80, 4.05, .28, x=0, z=.58).at(4.40, 0, .58).home(5.3),
        'great4': Way().at(.35, 0, -.12).at(.78, .04, -.04, -.12).lunge(1.05, .16, .26, back=0, a=.10, wind=.24).at(1.76, .02, .02, -.02).lunge(2.20, .18, -.26, back=.04, a=-.10, wind=.38).at(2.95, 0, -.14).lunge(3.35, .38, 0, back=.02, wind=.34, stay=.24).home(4.6),
        'great5': Way().at(.82, -.04, -.16, -.05).lunge(1.05, .32, 0, back=0, wind=.27, stay=.14).at(1.58, -.06, .04, -.06).at(1.91, 0, .24, .04).at(2.24, .06, -.02, .06).at(2.57, 0, .20, -.03).at(2.92, -.02, -.14, -.04).leap(3.40, 3.65, .26, x=0, z=.46).at(4.20, 0, .44).at(4.58, -.04, .24, -.10).at(4.95, -.05, .16, -.12).lunge(5.25, .38, .02, back=0, a=.02, wind=.24, stay=.20).home(6.2),
        'great6': Way().at(.76, .10, -.10, .08).lunge(1.05, .12, .10, back=0, a=-.08, wind=.24).at(1.76, -.02, .16, -.06).lunge(2.05, .30, -.16, back=0, a=.08, wind=.24).at(2.76, 0, .30, .06).lunge(3.05, .44, .16, back=0, a=-.08, wind=.24).at(3.72, 0, .40, -.06).leap(3.80, 4.03, .14, x=-.10, z=.60).at(4.40, -.08, .56, .10).home(5.3),
        'great7': Way().at(.38, 0, -.08).at(.80, -.04, -.12, -.06).at(1.05, .12, .06, .10).at(1.47, -.12, .10, -.10).at(1.89, .14, .16, .10).at(2.31, -.12, .20, -.10).at(2.73, .12, .26, .10).at(3.15, -.10, .28, -.08).lunge(3.57, .44, 0, back=.02, wind=.30, stay=.20).home(4.8),
        'great8': Way().at(.80, .04, .02, .06).at(1.05, .10, .06, .10).hold(1.36).at(2.06, .26, .20, .18).hold(2.42).at(3.10, .04, .32, .02).hold(3.46).at(4.16, -.24, .22, -.14).hold(4.52).at(5.21, -.10, .02, .01).hold(5.58).at(6.26, .04, .12, 0).hold(6.60).home(7.5),
    }
    N = pose_()
    def idle(t): now.update(t=t * 4.2, beats=[], secs=4.2); b = wave(t); s_ = wave(t, 1, .2); return show(pose_(x=.02 * b, y=.05 * s_, z=.014 * s_, hip=(.012 * s_, -.03 - .004 * b, 0), head=(-.03 * b, .16 * s_, .05 * wave(t, 1, .45)), at=(-.47, 1.15 + .008 * b, .23), u=(.02 + .012 * s_, 1, .02), sl=.05 - .008 * b, lh=(.25, 1.04 + .014 * b, .36), curl=.30 + .16 * max(wave(t, 2, .1), 0), boat=.012 * wave(t, 1, -.08)))
    C.bake('idle', idle, 4.2)
    def goer(t, mode):
        a = -np.cos(TAU * t)
        if mode == 'walk': return pose_(at=(-.47, 1.16 + .018 * wave(t, 2), .30 + .06 * a), u=(.02, 1, .14 - .10 * a), sl=.09, lh=(.24, 1.02 + .012 * wave(t, 2), .32 - .05 * a), boat=.02 * wave(t, 2, .1))
        return pose_(at=(-.24, 1.03 + .03 * wave(t, 2), .37), u=(-.55, .62, -.42), fr=(.5, 0, .8), sl=.0, free=0., on=-.30, boat=.05 * wave(t, 2, .1))
    def go(mode, **o):
        def f(t): now.update(t=t * 1.2, beats=[], secs=1.2); p = m.go(t, arms=lambda p, t, r: arms(p, goer(t, mode)), **o); ghost(p); return upright(p, HANG)
        return f
    wv, wn, wd = 1.5, 36, 23; C.bake('walk', go('walk', stride=wv * wd / 30 / k, duty=wd / wn, lift=.075, lean=.05, bob=.016, sway=.030, heel=.42), wn / 30)
    rv, rn, rd = 4.4, 30, 11; C.bake('run', go('run', stride=rv * rd / 30 / k, duty=rd / rn, lift=.20, lean=.22, bob=.034, sway=.014, twist=.12, run=1., heel=.80), rn / 30); sk.meta['speed'] = dict(walk=wv, run=rv)
    # ---- spell 1, Trieu Nguoc: three strokes against the stream, each from the other side, the last over the head and down
    blade = lambda a, dn: tuple(-A(np.sin(a), -dn, np.cos(a)))      # the oar points away from the blade; a counts to his left
    play_('attack1', 2.6, [(0, N),
        (.35, pose_(.06, -.35, -.05, (-.04, -.08, -.03), (0, -.20, 0), (0, .20, 0), (.05, .16, 0, 0), (.10, -.14, 0, .1), at=(-.36, 1.08, .20), u=blade(-1.7, .35), sl=-.30, free=0., on=-.22, fr=(0, 1, .2))),
        (.72, pose_(.10, -.66, -.10, (-.10, -.12, -.06), (0, -.24, 0), (0, .58, .05), (.05, .24, 0, .15), (.14, -.20, 0, 0), at=(-.32, 1.08, .16), u=blade(-1.80, .10), sl=-.42, free=0., on=-.24, fr=(0, 1, .2), boat=-.05)),      # wound up to the right, the blade far behind
        (.90, pose_(.18, -.24, -.05, (-.04, -.14, .02), (0, -.06, 0), (0, .26, 0), (.05, .28, 0, 0), (.14, -.20, 0, .2), at=(-.27, 1.00, .34), u=blade(-.92, .42), sl=-.45, free=0., on=-.26, fr=(0, 1, .2), boat=.02)),
        (1.05, pose_(.24, .26, .05, (.04, -.15, .06), (0, .12, 0), (0, -.13, 0), (.05, .28, 0, 0), (.14, -.20, 0, .4), at=(-.10, .98, .46), u=blade(.02, .52), sl=-.46, free=0., on=-.26, fr=(0, 1, .2), boat=.06)),
        (1.18, pose_(.16, .85, .10, (.08, -.12, .03), (0, .32, 0), (0, -.60, 0), (.05, .28, 0, 0), (.14, -.20, 0, .5), at=(.16, 1.06, .38), u=blade(1.35, .25), sl=-.45, free=0., on=-.26, fr=(0, 1, .2), boat=.02)),
        (1.36, pose_(.24, -.10, -.04, (-.02, -.16, .06), (0, -.05, 0), (0, .10, 0), (.05, .28, 0, .1), (.14, -.20, 0, .3), at=(-.14, .97, .45), u=blade(-.15, .54), sl=-.46, free=0., on=-.26, fr=(0, 1, .2), boat=.06)),      # and back
        (1.46, pose_(.05, -.60, -.10, (-.08, -.10, .0), (0, -.25, 0), (0, .55, 0), (.05, .28, 0, .1), (.14, -.20, 0, .1), at=(-.30, 1.20, .32), u=blade(-.9, -.35), sl=-.44, free=0., on=-.25, fr=(0, 1, .2), boat=-.02)),
        (1.56, pose_(-.24, -.15, -.02, (-.02, -.05, .0), (0, -.05, 0), (-.20, .10, 0), (.05, .28, 0, .2), (.14, -.20, 0, .2), at=(-.22, 1.44, .38), u=blade(-.22, -.42), sl=-.42, free=0., on=-.24, fr=(0, .4, 1), boat=-.08)),      # high over the bow
        (1.67, pose_(.42, .10, 0, (0, -.20, .10), (.10, .05, 0), (-.15, -.05, 0), (.05, .28, 0, 0), (.14, -.20, 0, .5), at=(-.10, .86, .52), u=blade(.05, .50), sl=-.42, free=0., on=-.26, fr=(0, 1, .3), boat=.12)),
        (1.80, pose_(.46, .10, 0, (0, -.22, .10), (.10, .05, 0), (-.15, -.05, 0), (.05, .28, 0, 0), (.14, -.20, 0, .5), at=(-.10, .82, .50), u=blade(.05, .47), sl=-.42, free=0., on=-.26, fr=(0, 1, .3), boat=.04)),
        (2.15, pose_(.16, -.05, 0, (0, -.09, .03), (0, 0, 0), (0, 0, 0), (.04, .16, 0, 0), (.08, -.14, 0, .1), at=(-.32, 1.02, .34), u=(-.15, 1, -.45), sl=-.12, free=.45, on=-.22, lh=(.16, .98, .40), fr=(0, .3, 1))),
        (2.6, N)], dict(strike=1.05, strike2=1.36, strike3=1.67))
    # ---- spell 2, Do Cho Vong: he lifts the lantern over everything and calls; one side answers, then the other
    call = lambda **q: pose_(**{**dict(x=-.30, hip=(0, .0, -.02), head=(-.35, 0, 0), L=(.05, .12, 0, 0), R=(.07, -.12, 0, 0), at=(-.32, 1.70, .26), u=(.02, 1, .02), sl=.10, lh=(.50, 1.30, .22), al=(.9, .35, .3), pal=(0, .2, 1), curl=.05, boat=-.06), **q})
    play_('attack2', 2.3, [(0, N),
        (.35, pose_(.26, .10, .04, (0, -.12, .02), (.05, .05, 0), (.10, -.10, 0), (.04, .10, 0, 0), (.06, -.10, 0, 0), at=(-.36, .96, .30), u=(-.02, 1, .18), sl=.16, lh=(.12, .90, .42), al=(-.3, -.2, 1), pal=(-.6, .6, 0), curl=.5, boat=.05)),      # bows over the light and gathers it
        (.78, call()), (.93, call(x=-.34, y=.06, at=(-.32, 1.75, .24), lh=(.52, 1.36, .18))),
        (1.05, call(x=-.06, y=.38, head=(-.20, .25, 0), hip=(.03, -.07, .02), at=(-.29, 1.64, .36), u=(.04, 1, .20), lh=(.30, 1.20, .60), al=(-.4, .0, 1), pal=(-.6, -.5, .1), boat=.05)),      # brings the arm in: come
        (1.18, call(x=-.14, y=.10, head=(-.25, 0, 0), hip=(0, -.05, 0), at=(-.32, 1.72, .30), u=(.0, 1, .10), lh=(.22, 1.18, .56), al=(-.6, .1, .8), pal=(-.4, -.6, .3))),
        (1.35, call(x=.04, y=-.40, head=(-.15, -.25, 0), hip=(-.03, -.09, .03), at=(-.37, 1.58, .42), u=(-.10, 1, .26), lh=(.52, 1.22, .34), al=(.8, .1, .6), pal=(0, -.4, 1), boat=.07)),      # and flings it out again
        (1.50, call(x=.06, y=-.34, head=(-.15, -.20, 0), hip=(-.03, -.10, .03), at=(-.30, 1.54, .40), u=(-.08, 1, .22), lh=(.54, 1.18, .30), al=(.85, 0, .5), pal=(0, -.4, 1), boat=.03)),
        (1.90, pose_(.08, -.05, 0, (0, -.06, 0), at=(-.38, 1.26, .26), u=(-.04, 1, .08), sl=.06, lh=(.34, 1.05, .36), al=(.2, 0, 1), pal=(0, .8, .3), L=(.04, .08, 0, 0), R=(.05, -.09, 0, 0))), (2.3, N)], dict(strike=1.05, strike2=1.35))
    play_('howl', 2.6, [(0, N), (.45, pose_(.30, 0, 0, (0, -.14, 0), head=(.25, 0, 0), at=(-.38, 1.02, .24), u=(-.05, 1, .10), sl=.17, lh=(.20, .92, .34), curl=.6, boat=.05)), (.95, pose_(-.34, .10, 0, (0, .0, .02), head=(-.40, .20, .1), L=(.06, .10, 0, 0), R=(.08, -.12, 0, 0), at=(-.48, 1.30, .20), u=(-.20, 1, .0), sl=.05, lh=(.50, 1.16, .20), al=(.8, .3, .5), pal=(0, .6, .8), curl=.05, boat=-.07)),
        (1.30, pose_(-.36, -.12, 0, (0, .0, .02), head=(-.42, -.22, -.1), L=(.06, .10, 0, 0), R=(.08, -.12, 0, 0), at=(-.48, 1.31, .20), u=(-.21, 1, .0), sl=.05, lh=(.51, 1.18, .20), al=(.8, .35, .5), pal=(0, .6, .8), curl=.05, boat=-.04)), (1.75, pose_(-.30, .10, 0, (0, .0, .02), head=(-.38, .18, .08), L=(.06, .10, 0, 0), R=(.08, -.12, 0, 0), at=(-.47, 1.29, .20), u=(-.20, 1, .0), sl=.05, lh=(.50, 1.15, .20), al=(.8, .3, .5), pal=(0, .6, .8), curl=.10, boat=-.07)), (2.6, N)])
    play_('hit', .6, [(0, N), (.14, pose_(-.22, .28, .08, (0, -.04, -.06), (-.05, .1, 0), (.25, -.25, .1), (.03, .06, 0, 0), (.05, -.16, 0, .2), at=(-.44, 1.14, .14), u=(-.14, 1, -.08), sl=.05, lh=(.34, 1.10, .26), curl=.7, boat=-.08)), (.6, N)])

    # ---- he sinks on his knees and folds forward, and the boat closes over him like a shell; the oar stays up beside him and its light with it
    p0 = body(N); LEG = {b: p0.glob(b)[0] for S in 'LR' for b in ('thigh' + S, 'shin' + S, 'foot' + S)}; off = lambda G_, q: [G_[i, j] - sk.at('thuyen') for i, j in q]; BOW = off(G_, ([(i, j) for i in range(36, 58, 3) for j in (0, 6, 20, 34, 40)] + [(i, j) for i in range(0, 36, 5) for j in (0, 8, 32, 40)] if rage else []) + [(-1, 20), (-1, 0), (-6, 0), (-6, -1), (-6, 20), (-14, 0), (-14, -1), (-22, 0), (-22, -1)])
    slerp = lambda R0, R1, q: R0 @ Rotation.from_rotvec(Rotation.from_matrix(R0.T @ R1).as_rotvec() * q).as_matrix()

    def fold(a, b, f):
        p = fold_(a, b, f)
        if not 0 < a < 1: return p
        p1 = fold_(1., b, f)[0]; p0_ = body(N); q0 = p[0]
        for S, (x0, x1) in (('L', (.04, .56)), ('R', (.46, .98))):
            e_ = smooth(x0, x1, a); A0, A1 = p0_.glob('foot' + S), p1.glob('foot' + S); o = A0[1] * (1 - e_) + A1[1] * e_ + A(0, .07 * k * np.sin(PI * e_), 0); Gf = slerp(A0[0], A1[0], e_); kn = q0.glob('shin' + S)[1]; hp = q0.glob('thigh' + S)[1]; q0.limb('thigh' + S, 'shin' + S, 'foot' + S, o, unit(kn - (hp + o) / 2 + A(0, .02, .10)), (0, 0, 1), Gf); q0.face('toe' + S, slerp(p0_.glob('toe' + S)[0], p1.glob('toe' + S)[0], e_)); Gt, ot = q0.glob('toe' + S); lw = min(q0.glob('foot' + S)[1][1] - .070 * k * smooth(.3, .9, e_), *[(ot + Gt @ (P0 * k))[1] for P0 in (A(0, -.024, .075), A(0, -.024, 0), A(0, .02, .085), A(0, -.03, -.10))]) - .03 * k * np.sin(PI * e_)
            if lw < 0: q0.limb('thigh' + S, 'shin' + S, 'foot' + S, o - A(0, lw, 0), unit(kn - (hp + o) / 2 + A(0, .02, .10)), (0, 0, 1), Gf); q0.face('toe' + S, slerp(p0_.glob('toe' + S)[0], p1.glob('toe' + S)[0], e_))
        G_, o = q0.glob('thuyen'); return q0, min((o + G_ @ q)[1] for q in BOW) - .03

    def fold_(a, b, f):
        p = m.pose(); hy = h.J['hips'][1] / k; p.move('hips', 0, -(hy - .30) * a * k - .03 * k * (1 - a), -.16 * a * k); p.turn('hips', .12 * a + .30 * b, 0, .03 * b); [p.turn(q, (m.stoop * (1 - b) + f * b) / 3) for q in ('spine', 'spine2', 'chest')]; p.turn('neck', .10 * b); p.turn('head', -.17 * (1 - b) + .15 * b, .2 * b)
        for S, e in (('L', 1), ('R', -1)):
            q = smooth(0, 1, a); p.face('thigh' + S, slerp(LEG['thigh' + S], eul(0, e * .22, 0) @ eul(-1.0), q)); p.face('shin' + S, slerp(LEG['shin' + S], eul(0, e * .10, 0) @ eul(1.50), q)); p.face('foot' + S, slerp(LEG['foot' + S], eul(0, e * .10, 0) @ eul(2.75), q))
        low = min(p.glob(b_ + S)[1][1] - r_ * k for S in 'LR' for b_, r_ in (('shin', .062), ('foot', .070), ('toe', .030))); low = min(low, *[(lambda q: (q[1] + q[0] @ (P0 * k))[1])(p.glob('toe' + S)) for S in 'LR' for P0 in (A(0, -.024, .075), A(0, -.024, 0), A(0, .02, .085))]); p.move('hips', 0, max(-low, 0), 0); G_, o = p.glob('thuyen'); return p, min((o + G_ @ q)[1] for q in BOW) - .03
    lo_, hi_ = .3, 1.6
    for _ in range(20): f_ = (lo_ + hi_) / 2; lo_, hi_ = (f_, hi_) if fold(1., 1., f_)[1] > 0 else (lo_, f_)

    W_ = 1.05; now['new'] = True
    # ==== the six later spells (crowns.gd, crowns2.gd). W = 1.05 s is when the first blow falls
    HI = lambda **q: pose_(**{**dict(x=-.24, y=-.15, z=-.02, hip=(-.02, -.05, 0), hr=(0, -.05, 0), head=(-.20, .10, 0), L=(.05, .28, 0, .2), R=(.14, -.20, 0, .2), at=(-.22, 1.44, .38), u=blade(-.22, -.42), sl=-.42, free=0., on=-.24, fr=(0, .4, 1), boat=-.08), **q})      # the oar high over the bow
    LO = lambda **q: pose_(**{**dict(x=.42, y=.10, hip=(0, -.20, .10), hr=(.10, .05, 0), head=(-.15, -.05, 0), L=(.05, .28, 0, 0), R=(.14, -.20, 0, .5), at=(-.10, .86, .52), u=blade(.05, .50), sl=-.42, free=0., on=-.26, fr=(0, 1, .3), boat=.10), **q})      # and down before him
    SW = lambda y, a, dn=.25, **q: pose_(**{**dict(x=.16, y=y, z=.08 * np.sign(y), hip=(.09 * y, -.13, .02), hr=(0, .38 * y, 0), head=(0, -.65 * y, 0), L=(.05, .28, 0, 0 if y > 0 else .1), R=(.14, -.20, 0, .5 if y > 0 else .1), at=(-.08 + .26 * y, 1.02, .36), u=blade(a, dn), sl=-.45, free=0., on=-.26, fr=(0, 1, .2), boat=.02), **q})      # the blade swung to one side
    mk = lambda q: {'strike' + (str(i + 1) if i else ''): t for i, t in enumerate(q)}
    # 3, eddy: down before him; he stirs the river, and throws the ring outwards; down again, harder
    play_('great3', 5.3, [(0, N), (.40, pose_(.06, -.30, -.04, (-.03, -.08, -.03), (0, -.18, 0), (0, .2, 0), (.05, .18, 0, 0), (.10, -.16, 0, .1), at=(-.38, 1.18, .36), u=blade(-.85, .05), sl=-.34, free=0., on=-.23, fr=(0, 1, .2))), (.80, HI()), (.90, HI(x=-.27, at=(-.22, 1.46, .36))), (1.05, LO()), (1.25, LO(x=.45, at=(-.10, .83, .50), boat=.03)),
        (1.60, SW(.35, .75, .48, x=.30)), (1.95, SW(-.10, -.10, .52, x=.30)), (2.28, SW(-.75, -1.45, .30, at=(-.32, 1.04, .22))), (2.52, SW(-.92, -1.95, .14, at=(-.32, 1.08, .16), x=.10)), (2.66, SW(-.40, -1.0, .24, at=(-.30, 1.04, .32))), (2.80, SW(.40, .25, .20, x=.20, at=(-.02, 1.03, .46), boat=.06)), (2.98, SW(.92, 1.30, .12, at=(.17, 1.10, .36))), (3.20, SW(.85, 1.40, .10, at=(.17, 1.12, .34), boat=.0)),
        (3.62, HI(y=.12, at=(-.14, 1.40, .40), u=blade(.10, -.30))), (3.86, HI(x=-.34, y=-.10, at=(-.22, 1.50, .34), hip=(-.02, .0, -.02), head=(-.3, .1, 0), boat=-.12)), (4.05, LO(x=.52, hip=(0, -.26, .12), at=(-.10, .80, .53), boat=.16)), (4.30, LO(x=.54, hip=(0, -.27, .12), at=(-.10, .78, .51), boat=.05)), (4.58, LO(x=.30, hip=(0, -.16, .06), at=(-.20, 1.04, .42), u=blade(-.10, .85), sl=-.32, boat=.03)), (4.90, pose_(.14, -.05, 0, (0, -.09, .03), L=(.04, .16, 0, 0), R=(.08, -.14, 0, .1), at=(-.33, 1.04, .32), u=(-.12, 1, -.30), sl=-.10, free=.5, on=-.22, lh=(.18, .98, .40), fr=(0, .3, 1))), (5.3, N)], mk([W_, 2.80, 4.05]))
    # 4, lanterns: he swings the light to one side, to the other, and straight at him; each time a row of lights sets out
    play_('great4', 4.6, [(0, N), (.35, pose_(.24, .05, .04, (0, -.12, .02), (.05, .05, 0), (.10, -.10, 0), (.04, .10, 0, 0), (.06, -.10, 0, 0), at=(-.36, .98, .30), u=(-.02, 1, .16), sl=.16, lh=(.12, .92, .42), al=(-.3, -.2, 1), pal=(-.6, .6, 0), curl=.5, boat=.05)), (.78, call(y=-.25, head=(-.3, .1, 0), at=(-.30, 1.68, .20), u=(-.18, 1, .02), lh=(.30, 1.28, .46), al=(-.5, .3, .8))),
        (1.05, call(x=-.02, y=.45, z=.06, head=(-.15, .15, 0), hip=(.05, -.08, .02), at=(-.10, 1.56, .36), u=(.42, 1, .18), lh=(.60, 1.24, .20), al=(1, .1, .1), pal=(0, .1, 1), boat=.05)), (1.28, call(x=-.04, y=.42, z=.05, head=(-.15, .15, 0), hip=(.05, -.07, .02), at=(-.11, 1.57, .35), u=(.38, 1, .16), lh=(.61, 1.22, .20), al=(1, .05, .1), pal=(0, .1, 1), boat=.0)),
        (1.80, call(x=-.24, y=.05, at=(-.22, 1.68, .28), u=(.10, 1, .02), lh=(.44, 1.26, .34))), (2.20, call(x=-.02, y=-.42, z=-.06, head=(-.15, -.15, 0), hip=(-.05, -.08, .02), at=(-.42, 1.50, .28), u=(-.48, 1, .12), lh=(.16, 1.30, .56), al=(-.7, .1, .7), pal=(-.4, -.4, .6), boat=.05)), (2.44, call(x=-.04, y=-.38, z=-.05, head=(-.15, -.15, 0), hip=(-.05, -.07, .02), at=(-.42, 1.51, .27), u=(-.44, 1, .10), lh=(.17, 1.29, .55), al=(-.7, .1, .7), pal=(-.4, -.4, .6), boat=.0)),
        (2.95, call(x=-.34, y=.0, hip=(0, .0, -.05), at=(-.24, 1.72, .18), u=(0, 1, -.12), lh=(.34, 1.34, .26), boat=-.10)), (3.12, call(x=-.34, y=.0, hip=(0, .0, -.05), at=(-.24, 1.72, .20), u=(0, 1, -.10), lh=(.34, 1.35, .28), boat=-.10)), (3.35, call(x=.18, y=.10, head=(-.20, 0, 0), hip=(0, -.12, .08), at=(-.20, 1.44, .48), u=(.05, 1, .42), lh=(.26, 1.24, .62), al=(0, .1, 1), pal=(0, -.8, .4), L=(.05, .22, 0, 0), R=(.09, -.18, 0, .3), boat=.10)), (3.62, call(x=.16, y=.10, head=(-.20, 0, 0), hip=(0, -.12, .08), at=(-.20, 1.44, .47), u=(.05, 1, .38), lh=(.27, 1.22, .60), al=(0, .0, 1), pal=(0, -.8, .4), L=(.05, .22, 0, 0), R=(.09, -.18, 0, .3), boat=.03)),
        (4.15, pose_(.08, -.05, 0, (0, -.06, 0), at=(-.38, 1.24, .26), u=(-.04, 1, .08), sl=.06, lh=(.34, 1.05, .36), al=(.2, 0, 1), pal=(0, .8, .3), L=(.04, .08, 0, 0), R=(.05, -.09, 0, 0))), (4.6, N)], mk([W_, 2.20, 3.35]))
    # 5, undertow: the oar goes into the river, he hauls it in, three pulls with the whole back; it lets go (down), and it throws (open)
    IN = lambda **q: LO(**{**dict(x=.40, at=(-.10, .94, .52), u=blade(.05, .42), boat=.06), **q}); BK = lambda **q: LO(**{**dict(x=-.16, hip=(0, -.12, -.10), hr=(0, -.05, 0), head=(-.05, .05, 0), at=(-.18, 1.04, .30), u=blade(-.05, .34), boat=-.05), **q})
    play_('great5', 6.2, [(0, N), (.42, HI(x=-.12, at=(-.26, 1.36, .32), u=blade(-.5, -.10))), (.82, HI(y=-.05)), (1.05, LO(x=.46)), (1.25, IN())] + [q for i in range(3) for q in ((1.58 + .66 * i, BK(y=.12 * (-1) ** i)), (1.91 + .66 * i - (.08 if i == 2 else 0), IN(y=-.06 * (-1) ** i, x=.34)))][:5] + [(3.22, HI(x=-.20)), (3.42, HI(x=-.34, at=(-.22, 1.50, .34), hip=(-.02, .0, -.02), boat=-.12)), (3.65, LO(x=.52, hip=(0, -.26, .12), at=(-.10, .80, .53), boat=.16)), (3.90, LO(x=.54, hip=(0, -.28, .12), at=(-.10, .78, .51), boat=.05)),
        (4.55, pose_(.40, -.20, -.02, (0, -.24, .02), (.1, -.1, 0), (.05, .15, 0), (.05, .22, 0, 0), (.10, -.18, 0, .2), at=(-.42, .96, .38), u=(-.08, 1, .20), sl=.05, lh=(-.02, 1.04, .46), al=(-.8, .2, .6), pal=(-.2, .2, -1), curl=.7, boat=.10)), (4.95, pose_(.44, -.24, -.02, (0, -.26, .02), (.1, -.1, 0), (.08, .15, 0), (.05, .22, 0, 0), (.10, -.18, 0, .2), at=(-.42, .94, .38), u=(-.08, 1, .22), sl=.05, lh=(-.04, 1.03, .45), al=(-.8, .2, .6), pal=(-.2, .2, -1), curl=.8, boat=.12)),
        (5.25, pose_(-.30, .12, 0, (0, .0, .02), head=(-.40, .0, 0), L=(.08, .16, 0, 0), R=(.12, -.16, 0, .1), at=(-.52, 1.30, .22), u=(-.34, 1, .04), sl=.05, lh=(.58, 1.26, .16), al=(1, .35, .2), pal=(0, .1, 1), curl=.03, boat=-.12)), (5.50, pose_(-.32, .10, 0, (0, .0, .02), head=(-.42, .0, 0), L=(.08, .16, 0, 0), R=(.12, -.16, 0, .1), at=(-.52, 1.32, .20), u=(-.36, 1, .02), sl=.05, lh=(.59, 1.28, .14), al=(1, .35, .2), pal=(0, .1, 1), curl=.03, boat=-.08)), (6.2, N)], mk([W_, 3.65, 5.25]))
    # 6, fares: he rows. Four strokes, one side and the other; with each the boats go by
    st = [(0, N), (.35, SW(-.25, -.7, .0, at=(-.32, 1.18, .28), x=.0))]
    for i, b_ in enumerate((1.05, 2.05, 3.05, 4.05)):
        e = -1 if i % 2 == 0 else 1; ax = (-.30, -.02)[i % 2]
        st += [(b_ - .28, SW(e * .10, e * .28, -.10, x=.02, at=(ax + .06, 1.24, .44), hip=(e * .03, -.06, .04), boat=-.04)), (b_, SW(e * .42, e * .72, .50, x=.40, at=(ax + .04, .96, .46), hip=(e * .06, -.18, .06), boat=.08)), (b_ + .26, SW(e * .72, e * 1.75, .42, x=.14, at=(ax, 1.0, .28), hip=(e * .06, -.12, -.03), boat=.0)), (b_ + .46, SW(e * .55, e * 1.75, .10, x=.02, at=(ax, 1.12, .28), hip=(e * .04, -.08, -.02), boat=-.02))]
    play_('great6', 5.3, st + [(4.88, pose_(.10, .05, 0, (0, -.07, .02), at=(-.34, 1.10, .28), u=(-.10, 1, -.12), L=(.04, .14, 0, 0), R=(.07, -.12, 0, .1), sl=-.05, free=.6, on=-.25, lh=(.20, 1.0, .38), fr=(0, .3, 1))), (5.3, N)], mk([1.05, 2.05, 3.05, 4.05]))
    # 7, faces: he takes a face from under his robe, holds it before his own, and it pours out voices, seven times, now to one side, now to the other
    B7 = [W_ + .42 * i for i in range(7)]; FACE = lambda **q: pose_(**{**dict(x=-.06, hip=(0, -.05, 0), head=(.0, 0, 0), L=(.05, .12, 0, 0), R=(.07, -.12, 0, 0), at=(-.44, 1.20, .16), u=(-.12, 1, .02), lh=(.10, 1.40, .34), al=(-.75, .75, .15), pal=(-.1, .1, 1), curl=.55, boat=-.02), **q})
    ks = [(0, N), (.38, pose_(.16, .12, 0, (0, -.08, .01), head=(.25, .05, 0), lh=(.14, 1.02, .27), al=(-1, -.2, .2), pal=(-.1, 0, -1), curl=.35, L=(.04, .08, 0, 0), R=(.05, -.09, 0, 0))), (.80, FACE(x=-.20, lh=(.10, 1.42, .28), boat=-.08))]
    for i, b_ in enumerate(B7): e = (1, -1, 1, -1, 1, -1, 0)[i]; ks += [(b_, FACE(x=-.20 - .04 * (i == 6), y=.30 * e, z=.05 * e, head=(-.10, .10 * e, .08 * e), hip=(.03 * e, -.07, .06), lh=(.20 + .12 * e, 1.40, .60), boat=-.14))] + ([(b_ + .22, FACE(x=-.10, y=.06 * e, lh=(.16, 1.40, .42), boat=-.08))] if i < 6 else [(b_ + .25, FACE(x=-.22, y=0, head=(-.10, 0, 0), hip=(0, -.07, .06), lh=(.18, 1.39, .58), boat=-.11))])
    ks += [(4.30, pose_(.14, .10, 0, (0, -.07, .01), head=(.2, .05, 0), lh=(.14, 1.04, .28), al=(-1, -.2, .2), pal=(-.1, 0, -1), curl=.35, L=(.04, .08, 0, 0), R=(.05, -.09, 0, 0))), (4.8, N)]

    def mask(p, t):
        q = smooth(.36, .52, t) * smooth(4.36, 4.20, t)
        if q > 0: Gh, oh = p.glob('handL'); Gc = p.glob('chest')[0]; o = oh + Gh @ (h.d2 * .085 * k) + Gc @ A(-.01, .05, .055) * k; G0, o0 = p.up('matna'); x0 = o0 + G0 @ sk.off('matna'); o = x0 * (1 - q) + o * q; p.t['matna'] = G0.T @ (o - x0); p.face('matna', slerp(G0, Gc @ eul(.05, .10 * np.sin(t * 7.5), .16 * np.sin(t * 15) * pulse(t, 1., 1.05, 3.6, 3.9)), q))
        return p
    slerp = lambda R0, R1, q: R0 @ Rotation.from_rotvec(Rotation.from_matrix(R0.T @ R1).as_rotvec() * q).as_matrix()
    play_('great7', 4.8, ks, mk(B7), mask)
    # 8, fog: bent low he holds the light far out and lets it wander; six times it stands still, and only there it is safe
    B8 = [W_ * (i + 1) for i in range(6)]
    def FOG(a, dip=0., **q): return pose_(**{**dict(x=.10 + .06 * dip, y=.40 * a, z=.05 * a, hip=(.05 * a, -.13 - .03 * dip, .03), hr=(0, .15 * a, 0), head=(-.10, .10 * a, 0), L=(.05, .20, 0, 0), R=(.09, -.16, 0, .15), at=(-.20 + .14 * max(a, 0), 1.20 - .04 * dip, .46 - .04 * abs(a)), u=(.86 * np.sin(a * 1.35), .56 - .08 * dip, .86 * np.cos(a * 1.35)), sl=.22, lh=(.28 + .10 * a, 1.24, .42), al=(-.3, .35, .9), pal=(-.3, -1, .2), curl=.18, fr=(0, 0, 1), boat=-.10 + .04 * dip), **q})
    W8 = (.55, .95, .15, -.55, .10, .0); play_('great8', 7.5, [(0, N), (.45, pose_(.20, -.15, 0, (0, -.10, .02), head=(.10, .1, 0), at=(-.36, 1.12, .26), u=(-.10, 1, .22), sl=.10, lh=(.20, 1.10, .42), al=(-.5, .3, .8), pal=(-.3, -.8, 0), L=(.04, .12, 0, 0), R=(.06, -.11, 0, 0))), (.80, FOG(.30, -.6))] + [q for i, b_ in enumerate(B8) for q in ((b_, FOG(W8[i], 1.)), (b_ + .30, FOG(W8[i], .5)))] + [(7.0, pose_(.12, -.03, 0, (0, -.06, .01), at=(-.36, 1.16, .26), u=(-.06, 1, .16), sl=.07, lh=(.26, 1.08, .38), L=(.03, .08, 0, 0), R=(.05, -.09, 0, 0))), (7.5, N)], mk(B8))

    # his ordinary blows: he drives the blade out like a spear, plants the oar and swings himself over on it; and a great turn with the oar held out
    THR = lambda q, **o: pose_(**{**dict(x=.06 + .26 * q, y=.45 * (1 - q) * -1 + .10 * q, hip=(0, -.12 - .06 * q, .06 * q), head=(-.06 - .12 * q, .40 * (1 - q), 0), at=(-.34 + .16 * q, 1.02, -.02 + .56 * q), u=blade(.06, .06 + .10 * q), sl=-.02 - .44 * q, free=0., on=-.30, fr=(0, 1, .2), boat=-.03 + .09 * q), **o})
    POLE = lambda **o: pose_(**{**dict(x=.10, hip=(0, -.12, .02), head=(-.10, 0, 0), at=(-.22, 1.26, .44), u=(.02, 1, -.16), sl=.05, free=0., on=-.30, fr=(0, .2, 1), boat=-.02), **o})
    play_('attack3', 3.0, [(0, N), (.40, THR(.2, y=-.30)), (.82, THR(0., x=.12, y=-.50, hip=(-.02, -.16, -.05))), (.95, THR(.45)), (1.05, THR(1.)), (1.18, THR(1., x=.36)), (1.44, POLE()), (1.56, POLE(x=.04, hip=(0, -.06, .02))), (1.80, HI(x=-.20, y=0., at=(-.20, 1.44, .36))), (1.90, HI(x=-.30, y=0., at=(-.20, 1.48, .34), boat=-.12)), (2.03, LO(x=.50, hip=(0, -.25, .12), at=(-.10, .81, .53), boat=.16)), (2.26, LO(x=.52, hip=(0, -.26, .12), at=(-.10, .79, .51), boat=.04)), (2.60, pose_(.16, -.05, 0, (0, -.09, .03), at=(-.35, 1.02, .34), u=(-.12, 1, -.40), sl=-.12, free=.45, on=-.22, lh=(.16, .98, .40), fr=(0, .3, 1))), (3.0, N)], mk([W_, 2.03]))
    play_('attack4', 3.0, [(0, N), (.38, SW(.34, .55, .20, x=.06, at=(-.02, 1.08, .46))), (.60, SW(-.35, -.70, .16, at=(-.22, 1.10, .46), x=.08)), (.82, SW(-.85, -1.75, .10, at=(-.36, 1.10, .24), x=.10)), (.93, SW(-.42, -1.0, .22, at=(-.30, 1.02, .32))), (1.05, SW(.34, .22, .24, x=.20, at=(-.04, 1.0, .46), boat=.06)), (1.24, SW(.62, .95, .16, at=(.06, 1.06, .42))), (1.70, SW(.55, .85, .12, at=(.04, 1.10, .42), boat=.03)), (1.98, SW(.10, .10, .22, at=(-.08, 1.08, .46))), (2.12, SW(.62, .85, .34, x=.26, at=(.05, 1.0, .44), boat=.08)), (2.32, SW(.88, 1.35, .16, at=(.16, 1.08, .36))), (2.68, pose_(.12, .05, 0, (0, -.08, .02), at=(-.34, 1.06, .32), u=(-.12, 1, -.30), sl=-.10, free=.5, on=-.22, lh=(.18, .98, .40), fr=(0, .3, 1))), (3.0, N)], mk([W_, 2.12]))
    # ==== down and up again
    def align(a, b): ax = np.cross(a, b); n_ = np.linalg.norm(ax); return rot(ax / n_, np.arctan2(n_, a @ b)) if n_ > 1e-7 else np.eye(3)
    def lay(p):
        """What hangs lies down on the ground when there is no room left under it."""
        for b, (L_, r_) in HL.items():
            o = p.glob(b)[1]; room = (o[1] - r_ * .7) / L_
            if room < 1:
                an = np.arccos(np.clip(room, -.15, 1)); d = o - p.glob('hips')[1]; d = A(d[0], 0, d[2]) if np.hypot(d[0], d[2]) > .05 else A(0, 0, 1); p.face(b, rot(unit(np.cross(A(0, -1, 0), d)), an) @ p.glob(b)[0])
        for i in range(6):      # the robe spreads on the floor
            q_ = (i + .5) / 6 * TAU; d = A(np.sin(q_), 0, np.cos(q_))
            for b, L_ in (('sk%da' % i, None), ('sk%db' % i, sk.at('sk%db' % i)[1] - h.up(.055))):
                G1, o = p.glob(b); e_ = G1 @ (sk.off('sk%db' % i) if L_ is None else A(0, -L_, 0)); L_ = np.linalg.norm(e_); r_ = (.10 if b[-1] == 'a' else .05) + (.11 if b[-1] == 'a' else .27) * (d[2] > .5)      # in front the cloth hangs through by its own weight
                if o[1] + e_[1] < r_: h1 = np.arcsin(np.clip((r_ - o[1]) / L_, -1, .8)); hz = unit(A(e_[0], 0, e_[2]) + .25 * L_ * d); p.face(b, align(unit(e_), hz * np.cos(h1) + A(0, np.sin(h1), 0)) @ G1)
        if rage:      # and so do the shadow's arms
            for S in 'LR':
                for i in range(1, 6):
                    b = 'bong%d%s' % (i, S); nx = 'bong%d%s' % (i + 1, S); G1, o = p.glob(b); e_ = G1 @ (sk.off(nx) if i < 5 else A(0, -.16, .34) * k); L_ = np.linalg.norm(e_); r_ = (.075, .06, .06, .05, .05)[i - 1] * k
                    if o[1] + e_[1] < r_: h0 = np.arcsin(np.clip(e_[1] / L_, -1, 1)); h1 = np.arcsin(np.clip((r_ - o[1]) / L_, -.95, .95)); p.face(b, rot(unit(np.cross(e_, A(0, 1, 0)) + 1e-9), h1 - h0) @ G1)
        return p
    HL = {}
    for b in HANG:
        i = [q.w[:, [sk.i(n) for n in sk.names if n.startswith(b[:-1]) and n[len(b) - 1:].isdigit()]].sum(1) > .5 for q in M.parts]; v_ = np.concatenate([q.v[j] for q, j in zip(M.parts, i)]); o = sk.at(b); HL[b] = (max(o[1] - v_[:, 1].min(), .05), min(np.ptp(v_[:, 0]), np.ptp(v_[:, 2])) / 2)
    def twin(p): q = copy.copy(p); q.R, q.t, q.hold = dict(p.R), dict(p.t), dict(p.hold); return q      # a second pose of the same bones
    def mixp(a, b, q):
        if q <= 0: return a
        if q >= 1: return b
        for n in set(a.R) | set(b.R): a.R[n] = slerp(a.R.get(n, np.eye(3)), b.R.get(n, np.eye(3)), q)
        for n in set(a.t) | set(b.t): a.t[n] = np.asarray(a.t.get(n, np.zeros(3))) * (1 - q) + np.asarray(b.t.get(n, np.zeros(3))) * q
        return a
    def down(a, b, f, let=0.):
        """a: on his knees, b: folded forward under the boat; let: the right hand has let go of the oar."""
        p, _ = fold(a, b, f); v = N.copy(); v[20:23] = A(*N[20:23]) * (1 - a) + A(-.44, .78, .20) * a; v[20:23] = v[20:23] * (1 - b) + A(-.46, .52, .22) * b; v[23:26] = unit(A(.02, 1, .02) * (1 - b) + A(-.16, 1, .16) * b); v[31:34] = A(*N[31:34]) * (1 - a) + A(.30, .60, .42) * a; v[31:34] = v[31:34] * (1 - b) + A(.26, .07, .74) * b; v[34:37] = A(-.25, .05, 1) * (1 - b) + A(.1, -.05, 1) * b; v[37:40] = unit(A(0, 1, 0) * (1 - b) + A(-.9, -.6, 0) * np.sin(PI * b) + A(0, -1, .05) * b); arms(p, v)
        if let > 0: q = m.hand(twin(p), 'R', (-.40, .075, .66), (-.85, -.1, -.5), along=(-.15, -.05, 1), palm=(0, -1, .05), curl=.45); p = mixp(p, q, let)
        return p

    # phase: his first life is spent. He sinks, the boat closes over him; at 1.3 s it bursts and he stands up with everything thrown wide
    UPW = [(0, N), (.30, pose_(-.34, .05, 0, (0, .0, .02), head=(-.42, .0, 0), L=(.08, .16, 0, 0), R=(.12, -.16, 0, .1), at=(-.52, 1.36, .20), u=(-.36, 1, .02), sl=.05, lh=(.58, 1.34, .14), al=(.9, .55, .2), pal=(0, .1, 1), curl=.03, boat=-.12)), (.52, pose_(-.32, -.05, 0, (0, .0, .02), head=(-.40, .0, .04), L=(.08, .16, 0, 0), R=(.12, -.16, 0, .1), at=(-.52, 1.34, .20), u=(-.34, 1, .02), sl=.05, lh=(.58, 1.32, .14), al=(.9, .5, .2), pal=(0, .1, 1), curl=.05, boat=-.09)), (1.02, N)]
    TU, KU = [q / 1.02 for q, _ in UPW], [v for _, v in UPW]

    def phase(t):
        t *= 2.4; now.update(t=t, beats=[1.42], secs=2.4, limp=smooth(.1, .9, t) * smooth(1.28, 1.45, t) * 0 + smooth(.1, .9, t) * (1 - smooth(1.26, 1.50, t))); q = smooth(1.28, 1.66, t); a = smooth(0, .62, t); b = smooth(.42, 1.04, t); tr = .012 * np.sin(t * 60) * pulse(t, .95, 1.1, 1.22, 1.3)
        lo = down(a, b, lo_ - .10 + tr) if q < 1 else None; tu = np.clip((t - 1.38) / 1.02, 0, 1); vu = feet(tu, TU, KU, kf(tu, TU, KU), 1.02); hi = arms(body(vu), vu) if q > 0 else None
        if lo is not None and hi is not None: ends = {S: (lo.glob('foot' + S)[1], hi.glob('foot' + S)[1]) for S in 'LR'}
        p = hi if lo is None else lo if hi is None else mixp(lo, hi, q)
        if 0 < q < 1:      # the burst throws him off his knees: both feet leave the ground and land under him
            for S in 'LR':
                a_, b_ = ends[S]; G_f = p.glob('foot' + S)[0]; o = p.glob('thigh' + S)[1]; kn = p.glob('shin' + S)[1]; p.limb('thigh' + S, 'shin' + S, 'foot' + S, a_ + (b_ - a_) * q + A(0, .10 * k * np.sin(PI * q) ** .7, 0), unit(kn - (o + p.glob('foot' + S)[1]) / 2 + 1e-6), end=G_f)
            sole(p)
        m.skirts(p); ghost(p); return lay(upright(p, HANG))

    def sole(p):
        low = min((lambda G1, o: (o + G1 @ (P0 * k))[1])(*p.glob('toe' + S)) for S in 'LR' for P0 in (A(0, -.024, .075), A(0, -.024, 0))); low = min(low, *[p.glob('foot' + S)[1][1] - .070 * k for S in 'LR'], *[p.glob('shin' + S)[1][1] - .062 * k for S in 'LR']); p.move('hips', 0, max(-low, 0), 0)
    C.bake('phase', phase, 2.4, False)

    # die: struck, he leans on the oar; the knees give, then the back, and the boat claps down over him; last the oar tips over with its light, and the hands of the shadow sink
    HURT = [(0, N), (.22, pose_(-.26, .25, .08, (0, -.04, -.06), (-.05, .1, 0), (.20, -.25, .1), (.03, .06, 0, 0), (.05, -.16, 0, .2), at=(-.44, 1.16, .16), u=(-.12, 1, -.02), sl=.05, lh=(.36, 1.14, .26), curl=.6, boat=-.10)), (.60, pose_(.30, -.12, -.04, (-.02, -.12, .02), (.05, 0, 0), (.20, .10, 0), (.04, .10, 0, 0), (.05, -.10, 0, 0), at=(-.36, 1.10, .28), u=(-.04, 1, .06), sl=.05, free=0., on=-.24, boat=.08)), (1.15, pose_(.34, -.05, -.02, (0, -.16, .02), (.05, 0, 0), (.25, .05, 0), (.04, .10, 0, 0), (.05, -.10, 0, 0), at=(-.38, 1.05, .28), u=(-.06, 1, .06), sl=.05, free=0., on=-.26, boat=.05))]
    TH, KH = [q / 1.15 for q, _ in HURT], [v for _, v in HURT]; REL = 2.62; free_ = {}
    def slid(p, s):      # the oar slips up through the fist, so that its blade stands on the ground and not in it
        p.t['itemR'] = p.t.get('itemR', np.zeros(3)) + p.up('itemR')[0].T @ (p.glob('itemR')[0] @ A(0, 0, s * k))

    def die(t):
        t *= 4.4; now.update(t=t, beats=[], secs=4.4, limp=smooth(.5, 2.6, t)); q = smooth(.62, 1.15, t); a = smooth(.62, 1.55, t) ** 1.2; b = smooth(1.40, 2.45, t) ** 1.5; f = lo_ - .06 * np.sin(PI * np.clip((t - 2.45) / .30, 0, 1)) - .02 * np.sin(PI * np.clip((t - 2.75) / .2, 0, 1)); let = smooth(REL - .10, REL + .45, t)
        p = down(a, b, f, let) if q > 0 else None
        if q < 1: v = kf(np.clip(t / 1.15, 0, 1), TH, KH); w = arms(body(v), v); p = w if p is None else mixp(w, p, q); sole(p)
        slid(p, .09 * smooth(.70, 1.60, t))
        if t >= REL - .10:      # the oar on its own: it turns about its foot, and the light lies down beside it
            if 'G' not in free_: q0 = down(1., 1., lo_); slid(q0, .09); free_['G'], free_['o'] = q0.glob('itemR')
            G0, o0 = free_['G'], free_['o']; u0 = G0 @ A(0, 0, 1); ft = o0 - u0 * (u0 @ o0 * 0 + (o0[1] - .16) / max(u0[1], .2)); L_ = np.linalg.norm(o0 - ft); x = np.clip((t - REL + .10) / .82, 0, 1); d1 = unit(A(-.80, 0, .55)); rise = np.arcsin(np.clip(LIE / (L_ + UP * k), -1, 1)); a0 = np.arcsin(np.clip(u0[1], -1, 1)); an = a0 + (rise - a0) * x ** 2.6 + .05 * np.sin(PI * np.clip((t - REL - .72) / .24, 0, 1)); hz = unit(A(u0[0], 0, u0[2]) * (1 - min(x * 2.5, 1)) + d1 * min(x * 2.5, 1)); u1 = hz * np.cos(an) + A(0, np.sin(an), 0); Gn = align(u0, u1) @ G0; n_ = Gn @ A(0, -1, 0); up1 = unit(A(0, 1, 0) - u1 * u1[1]); Gn = rot(u1, np.arctan2(np.cross(n_, up1) @ u1, n_ @ up1) * smooth(.15, .85, x)) @ Gn; on_ = ft + u1 * L_; c = smooth(0, .25, x); Gr, or_ = p.up('itemR'); x0 = or_ + Gr @ sk.off('itemR'); cur = p.glob('itemR'); Gn = slerp(cur[0], Gn, c) if x < .3 else Gn; on_ = cur[1] * (1 - c) + on_ * c; p.face('itemR', Gn); p.t['itemR'] = Gr.T @ (on_ - x0)
        if rage: k_ = smooth(2.5, 3.5, t) ** 2; p.turn('cot', .42 * k_, 0, .30 * k_)
        m.skirts(p); ghost(p); return lay(upright(p, HANG))
    LIE = .16 * k; C.bake('die', die, 4.4, False)
    lights = [dict(bone='den2', off=[0, -.40, 0], col='7fe8d8', range=5.2 if rage else 4.2, power=1.5 if rage else 1.1)] + ([dict(bone='cot', off=[0, .5 * k, .1], col='4fd8c4', range=4.5, power=.9)] if rage else [])
    return finish(name, sk, M, C, ('353f3c', '4c5a3a', '786447', '5a5444', '58d8c4', 'd5cdb5'), sk.meta['speed'], 4.8 if rage else 4.0, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, bias=2.5, near=13., vet=[('itemR', .62, (0, 0, -.97 * DOWN * k))], feet=['footL', 'footR', 'toeL', 'toeR']))
