"""Boss 8, the Crow Knight: he never takes off his helmet, and at night he scrapes one name from every stone.
His cloak is a pair of folded wings whose bends stand above his head, each with six bones like fingers; three ravens sit on him and do his errands; his gauntlets are talons.
At his belt hangs the chisel, and at his neck, where only he can see it, a small bird carved of wood."""
from copy import deepcopy as cp
from bosses import *
from beasts import _orb, plate_mail, gorget, greaves, horn
from human import Human
from moves import Mover, kf, wave, pulse

NIGHT, BLUE, STEEL_, OLD, AMBER = hexc('15161d'), hexc('2c3a58'), hexc('3b3f4b'), hexc('8d7a4e'), hexc('ffb23a')
NF = 6                          # fingers of each wing
WR = (.40, 1.86, -.17)          # the bend of the wing
def mix(a, b, k): k = np.clip(np.asarray(k, float), 0, 1)[..., None]; return np.asarray(a) * (1 - k) + np.asarray(b) * k
def rest(i): return -.34 + .135 * i       # how far a finger points outward while the cloak hangs
def flen(i): return (1.50, 1.62, 1.60, 1.50, 1.34, 1.12)[i]


def plume(root, d, up_, L, W, bend=.12, n=7, col=(1, 1, 1), tipcol=(1, 1, 1), blunt=.55, **o):
    """plume of beasts.py with a flatter vane: the light mesh can then leave out its middle line."""
    d = unit(A(*d)); s = unit(np.cross(up_, d)); u = np.cross(d, s); t = np.linspace(0, 1, n); w = W * np.sin(PI * np.clip(t * .90 + .07, 0, 1)) ** blunt; e = A(-1, 0, 1); G = A(*root) + d * (L * t)[:, None, None] + s * (e[None, :] * w[:, None])[..., None] + u * ((-bend * L * t ** 2)[:, None] - np.abs(e)[None, :] * w[:, None] * .09)[..., None]; q = sheet(G, .0012, u, (L, 1), hem=False, stuff=FEATHER, col=np.asarray(col, float)); k = np.tile(np.repeat(t, 3), 2)[:, None]; q.col = q.col * (1 - k) + np.asarray(tipcol) * k; return q


def quill(root, d, up_, L, W, seed=0, **o):
    """A black feather with a blue shine."""
    g = np.random.default_rng(seed); q = plume(root, d, up_, L, W, col=NIGHT * g.uniform(.8, 1.5), tipcol=mix(NIGHT, BLUE, g.uniform(.3, 1.)), n=o.pop('n', 7), **o); return q


def raven(s):
    """A raven with folded legs, its body along z, about 0 at its feet: body, left wing (for the right one mirror it)."""
    b = _orb((0, .10, 0), .085, 14, (.80, .85, 1.55), stuff=FEATHER, col=NIGHT * 1.2); hd = _orb((0, .175, .125), .050, 12, (.88, .92, 1.1), stuff=FEATHER, col=NIGHT * 1.3); bk = horn([(0, .175, .165), (0, .172, .215), (0, .150, .255)], .021, 8, 7, col=hexc('2a2a2e'), slot=0)
    p = [b, hd, bk] + [_orb((e * .036, .188, .152), .0095, 7, (1, 1, 1), stuff=GLOW, col=AMBER, glow=1.) for e in (1, -1)] + [quill((x * .02, .095, -.10), (x * .25, -.12, -1), (0, 1, 0), .20, .026, i, n=5) for i, x in enumerate((-1.2, -.6, 0, .6, 1.2))] + [quill(A(np.sin(a) * .045, .16 + .03 * np.cos(a), .10 - .03 * j), (np.sin(a) * .5, -.1, -1), (np.sin(a), 1, 0), .09, .022, 9 * j + i, n=4) for j in range(3) for i, a in enumerate(np.linspace(-1.4, 1.4, 5))]
    w = [quill((.05 + .050 * i, .135, .045 - .010 * i), (.30 + .13 * i, 0, -1 + .12 * i), (0, 1, 0), .20 + .035 * i, .030, 40 + i, n=5) for i in range(8)] + [quill((.05 + .055 * i, .142, .060 - .010 * i), (.3 + .1 * i, 0, -1), (0, 1, 0), .11, .028, 60 + i, n=4) for i in range(7)] + [tube([(.03, .135, .05), (.24, .140, .055), (.44, .135, -.02)], np.array([.018, .015, .008]), 6, n=7, stuff=FEATHER, col=NIGHT)]
    return join(p).map(None, (0, 0, 0), s), join(w).map(None, (0, 0, 0), s)


@boss
def trum_08():
    h = Human(3.30, wide=1.02, limb=.95, headk=1.20, leg=1.12, arm=1.16, seed=88); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; P = lambda x, y, z: A(x, y, z) * k; U = lambda x, y, z: A(x * k, up(y), z * k); H0, hk = J['head'], h.hk; g = np.random.default_rng(8)
    # ---- black mail and plate, worn blue at the edges
    h.trousers(col='1d1f27', low=.12, amp=.5, grow=.006 * k); h.boots(.36, '22242c', straps=0, grow=.006 * k); h.shirt(.012 * k, .96, .004, .90, col='22252e', amp=.6, tris=14000)
    M.parts[-1].col *= (.75 + .5 * (np.sin(M.parts[-1].v[:, 1] * 150) * np.sin((M.parts[-1].v[:, 0] + M.parts[-1].v[:, 2]) * 130) > 0))[:, None]
    plate_mail(h, 0, STEEL_, torn=.5, shoulders=3, grow=.028 * k, tris=16000); gorget(h, 0, STEEL_ * .9); greaves(h, 0, STEEL_)
    for i in range(4):      # tassets of overlapping plates
        a_ = (-1.25, -.55, .55, 1.25)[i]; h.skirt(up(1.03), .60, .07 * k, 1, .004 * k, 'ffffff', grow=.034 * k, rows=14, cols=9, thick=.014, a0=(a_ - .33) % TAU, a1=(a_ - .33) % TAU + .66, stuff=METAL, edgefn=lambda Q: -.10 * k * (np.abs((Q - Q.mean()) / .33) < .4)); q = M.parts[-1]; q.col = STEEL_ * (.6 + .7 * fbm(q.v, 6.)[:, None]); q.col *= (1 - .35 * (np.sin(q.v[:, 1] * 34) > .55))[:, None]
    h.skirt(up(1.03), .34, .12 * k, 9, .02 * k, 'ffffff', grow=.020 * k, rows=20, cols=70, thick=.010, a0=.30, a1=TAU - .30, edgefn=lambda Q: .10 * k * np.sin(Q * 9) + .06 * k * np.sin(Q * 23)); q = M.parts[-1]; q.col = hexc('232634') * (.5 + 1. * fbm(q.v, 4.)[:, None])
    _, pb, nb = h.band(h.trunk, up(1.045), .042 * k, .012 * k, '2a211b', ['hips', 'spine'], lift=.040 * k); h.buckle(pb[0], nb[0], .036 * k, OLD, 'hips')
    # ---- the helmet: a raven's skull of steel, a long beak, two amber lights, a crest of quills laid back
    he = Clay((-.16, -.12, -.20), (.16, .30, .42), .0050); he.cone((0, .000, .004), (0, .145, -.004), .100, .100, 0, flat=(.95, 1, 1.14)); he.ball((0, .145, -.004), (.096, .085, .116), .015); he.path([(0, .125, .07), (0, .098, .175), (0, .055, .265), (0, -.010, .325)], [.066, .048, .030, .007], .03, flat=(.72, 1, 1)); he.path([(.030, .165, .085), (.075, .150, .055), (.100, .125, -.01)], [.014, .014, .010], .012, sym=True); he.ball((.050, .122, .102), (.030, .015, .030), .006, '-', sym=True); he.d = np.maximum(he.d, np.float32(-.050 - he.grid()[1])); he.bend(lambda p: -.006 * np.exp(-((p[:, 1] - (.075 - .62 * np.maximum(p[:, 2] - .10, 0) * .55)) / .005) ** 2) * (p[:, 2] > .06))
    q = he.part(14000, stuff=METAL); q.col = STEEL_ * 1.05 * (.55 + .8 * fbm(q.v, 9.)[:, None]); q.col = mix(q.col, OLD * .9, smooth(.20, .30, q.v[:, 2]) * .8); it = [q] + [_orb((e * .050, .122, .098), .0125, 10, (1.5, .8, .8), stuff=GLOW, col=AMBER, glow=1.) for e in (1, -1)]
    for i in range(9): e = (i - 4) / 4; it.append(quill((e * .045, .222 - .02 * e * e, .02 - .02 * abs(e)), (e * .34, .52, -.85), (0, 1, .4), .30 - .07 * abs(e), .022, 100 + i))
    h.onhead(join(it))
    # ---- a ruff of feathers round the neck; under it the little wooden bird
    rf = []
    for lay in range(3):
        for i in range(24): a_ = (i + .5 * lay) / 24 * TAU; o = U(np.sin(a_) * (.085 + .030 * lay), 1.478 - .022 * lay - .020 * np.cos(a_), -.018 + np.cos(a_) * (.080 + .026 * lay)); rf.append(quill(o, (np.sin(a_), .34 - .42 * lay - .20 * np.cos(a_), np.cos(a_) * .9), (0, 1, 0), (.21 + .03 * lay) * k * g.uniform(.85, 1.1), .024 * k, 200 + 30 * lay + i, n=5))
    M.add(join(rf), 'chest', soft=0); wd = hexc('9a6b3c'); hung(sk, M, 'chim_', 'chest', U(.0, 1.33, .165), .10 * k, join([_orb((0, -.02 * k, .004), .022 * k, 9, (.8, .8, 1.5), stuff=WOOD, col=wd), _orb((0, -.004 * k, .030 * k), .013 * k, 8, (1, 1, 1), stuff=WOOD, col=wd), horn([(0, -.004 * k, .038 * k), (0, -.008 * k, .056 * k)], .005 * k, 5, 5, col=wd, slot=0, stuff=WOOD), sheet(np.array([[[x * k, (-.012 + .02 * abs(x) / .04) * k, z_ * k] for x in (-.045, 0, .045)] for z_ in (-.03, .012)]), .004, (0, 1, 0), stuff=WOOD, col=wd * 1.1)]), chain=(cord(U(.0, 1.33, .165), U(0, 1.33, .165) - P(0, .10, 0), .004 * k, '6e5a3c'), np.linspace(0, 1, 8)))
    # ---- the chisel and the mallet he scrapes the stones with
    hung(sk, M, 'duc_', 'hips', U(-.215, 1.02, .05), .10 * k, join([tube([[0, .06 * k, 0], [0, -.05 * k, 0]], .014 * k, 8, n=5, stuff=WOOD, col=hexc('5a4028')), box((0, -.13 * k, 0), (.024 * k, .17 * k, .010 * k), None, .003, stuff=METAL, col=hexc('a9adb5'))]))
    # ---- talons: hooked blades on every finger, a spur at the elbow
    h.hands('1b1d25', glove=True, grow=.006 * k, tris=2800); hd, d = J['hand'], h.d2; b = A(.766, .643, 0); b = unit(b - d * (b @ d)); zt = unit(np.cross(b, d)); zt = zt if zt[2] > 0 else -zt; kk = h.k * (.96 + .1 * (h.limb - 1)); cl = []
    for i, (t, L_) in enumerate(((.0285, .94), (.0100, 1.03), (-.0085, .97), (-.0262, .78))):
        o = hd + (d * .078 + b * .002 + zt * t) * kk; an = .16 + .05 * i
        for l in (.040, .027, .021): u_ = unit(d * np.cos(an) - b * np.sin(an) + zt * (t * .8)); o = o + u_ * l * L_ * kk; an += .22
        o = o - u_ * .030 * kk; TL = (.215, .240, .225, .185)[i] * k; q = horn([o, o + u_ * TL * .5 + zt * t * 1.2 * k, o + u_ * TL * .90 - b * TL * .34 + zt * t * 2.2 * k], .0135 * k, 12, 7, col=hexc('b9bdc8'), slot=0, stuff=METAL); cl.append(q)
    M.add(join(cl), 'fing2L', soft=0, mirror=True); o = hd + (d * .075 + zt * .058 - b * .01) * kk; M.add(horn([o, o + (d * .07 + zt * .03 - b * .01) * k, o + (d * .12 + zt * .02 - b * .05) * k], .013 * k, 10, 7, col=hexc('b9bdc8'), slot=0, stuff=METAL), 'thumbL', soft=0, mirror=True)
    M.add(join([horn([J['fore'] + h.d2 * .06 * j * k, J['fore'] + h.d2 * .06 * j * k + (-h.d2 * .10 + A(.05, .02, -.08)) * k, J['fore'] + h.d2 * .06 * j * k + (-h.d2 * .18 + A(.05, .06, -.12)) * k], .018 * k, 10, 7, col=STEEL_ * 1.4, slot=0, stuff=METAL) for j in (0, 1)]), 'foreL', soft=0, mirror=True)
    # ---- the cloak: two wings
    W0, W1 = U(.12, 1.40, -.13), A(WR[0], WR[1], WR[2]) * k
    for S, e in (('L', 1), ('R', -1)):
        m_ = A(e, 1, 1); sk.add('canh' + S, 'chest', W0 * m_, W1 * m_, .06)
        for i in range(NF): a_ = rest(i); dr = unit(A(np.sin(a_), -np.cos(a_), -.10)); sk.add('long%d%s' % (i, S), 'canh' + S, W1 * m_, (W1 + dr * flen(i) * k) * m_, .05)
    pad(sk, M); ax = unit(W1 - W0); arm = [tube(curve([W0, W0 * .5 + W1 * .5 + P(.05, -.02, -.02), W1], 12), np.linspace(.050, .036, 12) * k, 9, stuff=FEATHER, col=NIGHT), horn([W1 - P(.02, .02, 0), W1 + P(.03, .09, .02), W1 + P(.10, .15, .08)], .026 * k, 10, 8, col=hexc('8f929c'), slot=0, stuff=METAL)]
    for i in range(16): t = (i + .5) / 16; o = W0 + (W1 - W0) * t + P(0, 0, .02 - .05 * (i % 2)); arm.append(quill(o, (.10 + .25 * t, -1, -.12 - .1 * (i % 2)), (0, 0, 1 if i % 2 else -1), (.42 + .22 * t) * k, .055 * k, 300 + i))
    M.add(join(arm), 'canhL', soft=0, mirror=True)
    for i in range(NF):
        a_ = rest(i); q = []; dz = -.014 * i * k
        for j, (da, fl, wd_, back) in enumerate(((-.17, .97, .066, 0), (-.06, 1., .068, -.010), (.05, 1., .068, .006), (.16, .96, .066, -.016), (-.11, .70, .074, .018), (.10, .68, .074, .024), (-.05, .46, .078, .032), (.08, .30, .074, .040), (-.08, .70, .074, -.028), (.10, .66, .074, -.034), (.0, .42, .078, -.042))): dr = unit(A(np.sin(a_ + da), -np.cos(a_ + da), -.10)); q.append(quill(W1 + A(0, 0, dz + back * k), dr, (0, 0, 1 if back >= 0 else -1), flen(i) * fl * k * g.uniform(.96, 1.03), wd_ * k, 400 + 10 * i + j, n=11, bend=.03))
        q.append(tube([W1 + A(0, 0, dz), W1 + unit(A(np.sin(a_), -np.cos(a_), -.10)) * flen(i) * .55 * k + A(0, 0, dz)], np.array([.022, .008]) * k, 6, n=6, stuff=BONE, col=hexc('2a2c34'))); M.add(join(q), 'long%dL' % i, soft=0, mirror=True)
    # ---- three ravens
    rb, rw = raven(1.45)
    for i in range(3): o = A(.6 * (i - 1), 2.2, -.3); sk.add('qua%d' % i, 'root', o, o + A(0, 0, .2), .05); [sk.add('qua%dc%s' % (i, S), 'qua%d' % i, o + A(e * .06, .195, .06), o + A(e * .5, .195, .02), .03) for S, e in (('L', 1), ('R', -1))]
    pad(sk, M)
    for i in range(3): o = A(.6 * (i - 1), 2.2, -.3); M.add(cp(rb).map(None, o), 'qua%d' % i, soft=0); M.add(cp(rw).map(None, o), 'qua%dcL' % i, soft=0); w = cp(rw); w.v = w.v * A(-1, 1, 1); w.n = w.n * A(-1, 1, 1); w.f = w.f[:, ::-1]; M.add(w.map(None, o), 'qua%dcR' % i, soft=0)
    return motion(h, k, sk, M, W1)


def pose_(x=0., y=0., z=0., hip=(0, -.03, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.03, .10, 0, 0), R=(.04, -.10, 0, 0), l=(.34, .94, .18), la=(.10, -.80, .55), lp=(-.9, .0, -.3), r=None, ra=None, rp=None, wl=(0., 0., 0.), wr=None, curl=.45, curlr=None):
    """One pose in units of the body. l, la, lp: left wrist, fingers, palm (right mirrors it unless given); wl, wr: a wing: how far its arm goes out, how far the fingers fan, how far it all swings forward."""
    m = lambda q: (-q[0], q[1], q[2]); return np.array([x, y, z, *hip, *hr, *head, *L, *R, *l, *la, *lp, *(r or m(l)), *(ra or m(la)), *(rp or m(lp)), *wl, *(wr or wl), curl, curl if curlr is None else curlr], float)


def motion(h, k, sk, M, W1):
    m = Mover(h, .06); C = Clips(sk)
    SEAT = (('chest', h.J['arm'] + A(.02, .085, .0) * k, .25), ('canhR', W1 * A(-1, 1, 1) + A(.02, .025, 0) * k, -.35), ('canhL', W1 + A(-.03, .025, 0) * k, .30))      # who sits where

    def arms(p, v, t=0., fly=None):
        for o, S, g in ((20, 'L', 1), (29, 'R', -1)): m.hand(p, S, v[o:o + 3], (g * .85, -.40, -.55), along=unit(v[o + 3:o + 6]), palm=unit(v[o + 6:o + 9]), curl=v[44 if g > 0 else 45])
        for o, S, g in ((38, 'L', 1), (41, 'R', -1)):
            a_, f_, s_ = v[o:o + 3]; p.R['canh' + S] = rot((0, 1, 0), -g * s_) @ rot((0, 0, 1), -g * a_)
            for i in range(NF): p.R['long%d%s' % (i, S)] = rot((0, 0, 1), g * (f_ * (.50 + .315 * i) + a_ * .55)) @ rot((1, 0, 0), .05 * np.sin(TAU * t + i * .5) * .4)
        for i, (b, at, yaw) in enumerate(SEAT):
            G, o = p.glob(b); pos = o + G @ (at - sk.at(b)); d = fly(i, t) if fly else None; w = 0. if d is None else d[0]; n = 'qua%d' % i; bob = .5 + .5 * np.sin(TAU * t + 2 * i)
            if w > 0: pos = pos * (1 - w) + d[1] * w
            p.t[n] = pos - sk.off(n); p.R[n] = rot((0, 1, 0), yaw * (1 - w) + (d[2] * w if w > 0 else 0)) @ rot((1, 0, 0), (-.30 + .05 * bob) * (1 - w) + (d[3] * w if w > 0 else 0)); beat = d[4] if w > 0 else 0.
            for S, g in (('L', 1), ('R', -1)): p.R[n + 'c' + S] = rot((0, 1, 0), g * 1.12 * (1 - w)) @ rot((0, 0, 1), g * (-.55 * (1 - w) + beat * w))
        return p

    def show(v, t=0., fly=None):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', *v[12:16], .20); m.leg(p, 'R', *v[16:20], .26); arms(p, v, t, fly); return m.skirts(p)

    def play_(name, secs, keys, marks=None, fly=None): T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; C.bake(name, lambda t: show(kf(t, T, K), t, fly), secs, False, marks=marks)
    N = pose_(); IDW = lambda b: (.02 * b, .02 + .03 * b, 0)

    def idle(t): b = wave(t); s_ = wave(t, 1, .2); return show(pose_(x=.02 + .02 * b, y=.05 * s_, z=.008 * s_, hip=(.008 * s_, -.03 - .005 * b, 0), head=(.06, .20 * wave(t, 1, .35), .04 * s_), l=(.34, .94 + .010 * b, .18), wl=IDW(b), curl=.45 + .10 * b), t)
    C.bake('idle', idle, 4.4)

    def goer(t, fast): a = np.cos(TAU * t); b = wave(t, 2, .05); return pose_(l=(.34, .94 + .012 * b, .14 - .12 * a), r=(-.34, .94 + .012 * b, .14 + .12 * a), wl=IDW(b)) if not fast else pose_(l=(.40, 1.00, -.10 - .06 * a), r=(-.40, 1.00, -.10 + .06 * a), la=(.30, -.70, .10), lp=(-.6, .1, -.9), wl=(.35 + .05 * b, .30 + .06 * b, -.45), curl=.3)
    def go(fast, **o): return lambda t: m.go(t, arms=lambda p, t, r: arms(p, goer(t, fast), t), **o)
    wv, wn, wd = 1.5, 38, 24; C.bake('walk', go(0, stride=wv * wd / 30 / k, duty=wd / wn, lift=.070, lean=.05, bob=.016, sway=.020, heel=.42), wn / 30)
    rv, rn, rd = 5.0, 22, 8; C.bake('run', go(1, stride=rv * rd / 30 / k, duty=rd / rn, lift=.19, lean=.34, bob=.030, sway=.010, twist=.10, run=1., heel=.80), rn / 30); sk.meta['speed'] = dict(walk=wv, run=rv)
    WL, WR_ = (.08, .22, 0, 0), (.08, -.22, 0, .1)
    # ---- spell 1, Bong Qua Bo Nhao: the cloak is thrown open and three ravens dive out of it, turn, and come home
    path = lambda i: [(0, 0, None), (.90, 0, None)]
    def fly1(i, t):
        s = t * 3.1; x = (.9, -1.0, .1)[i]; T = np.array([.86, 1.05, 1.33, 1.50, 1.66, 2.10, 2.45]) + (0, .02, .04)[i]; Q = np.array([(x * .35, 3.0, .4), (x * .9, 1.25, 3.2), (x * 1.9, 1.3, 5.6), (x * 1.2, 1.7, 6.0), (x * .2, 1.2, 4.0), (-x * .7, 2.6, .8), (x * .3, 3.3, -.3)]); w = smooth(.80, .92, s) * (1 - smooth(2.10, 2.50, s))
        if w <= 0: return None
        c = kf(np.clip((s - T[0]) / (T[-1] - T[0]), 0, 1), (T - T[0]) / (T[-1] - T[0]), Q); yaw = PI * smooth(1.34, 1.58, s) * (1 if x > 0 else -1) * (1 - smooth(2.05, 2.45, s)); dive = .75 * pulse(s, .84, .95, 1.02, 1.15) - .5 * pulse(s, 1.72, 1.85, 2.0, 2.3); return w, c, yaw, dive, .15 + .75 * np.sin(TAU * s * 5.2 + i) * (1 - .75 * pulse(s, .88, .96, 1.10, 1.22))
    open_ = lambda e_, x_: pose_(x_, 0, 0, (0, -.05, .04), (0, 0, 0), (.02, 0, 0), WL, WR_, l=(.60, 1.30, .22), la=(.80, .25, .50), lp=(-.1, -.5, .9), wl=(.62 + .06 * e_, .92 + .06 * e_, .30 + .10 * e_), curl=.12)
    play_('attack1', 3.1, [(0, N), (.40, pose_(.20, .10, 0, (0, -.12, .0), (0, 0, 0), (.15, 0, 0), WL, WR_, l=(.16, 1.16, .34), la=(-.80, .30, .45), lp=(-.3, -.2, -.9), wl=(-.10, -.05, .75), curl=.5)), (.78, pose_(.26, .06, 0, (0, -.14, .0), (0, 0, 0), (.12, 0, 0), WL, WR_, l=(.13, 1.18, .35), la=(-.85, .30, .40), lp=(-.3, -.2, -.9), wl=(-.10, -.06, .90), curl=.5)), (1.05, open_(0, -.10)), (1.20, open_(1, -.13)), (1.33, open_(0, -.06)), (1.66, open_(.8, -.12)), (1.85, open_(0, -.08)), (2.45, pose_(.05, 0, 0, (0, -.06, .02), (0, 0, 0), (.05, 0, 0), (.05, .15, 0, 0), (.06, -.15, 0, .05), l=(.44, 1.08, .24), la=(.3, -.3, .9), lp=(-.7, -.5, -.2), wl=(.25, .30, .10))), (3.1, N)], dict(strike=1.05, strike2=1.33, strike3=1.66), fly1)
    # ---- spell 2, Mong Vuot Dem: three strokes of the talons, on his left, down the middle, on his right
    LF, RF = (.09, .40, 0, 0), (.09, -.34, 0, .25); wg = lambda a_, b_: dict(wl=(a_, .30 + .5 * a_, -.30), wr=(b_, .30 + .5 * b_, -.30)); gl = (.42, 1.00, .06); gr = (-.42, 1.00, .06)
    play_('attack2', 2.35, [(0, N),
        (.36, pose_(.16, -.10, 0, (0, -.13, 0), (0, 0, 0), (.05, .1, 0), WL, WR_, l=(.40, .96, .16), r=(-.36, 1.00, .22), wl=(.10, .10, -.2), curl=.7)),
        (.78, pose_(-.05, .55, .06, (0, -.10, -.03), (0, .10, 0), (0, -.45, 0), WL, WR_, l=(.62, 1.48, -.02), la=(.55, .80, .25), lp=(-.2, .2, 1.), r=gr, curl=.15, curlr=.5, **wg(.5, .2))),
        (.94, pose_(.10, .25, .04, (.03, -.12, .06), (0, .05, 0), (0, -.20, 0), LF, RF, l=(.58, 1.34, .36), la=(.35, .20, .95), lp=(-.65, -.7, .2), r=(-.36, 1.36, .10), ra=(-.4, .8, .4), rp=(.2, .1, 1.), curl=.12, curlr=.2, **wg(.45, .3))),
        (1.05, pose_(.30, -.20, 0, (.03, -.16, .11), (.05, 0, 0), (-.12, .15, 0), LF, RF, l=(.34, .98, .60), la=(-.05, -.45, .95), lp=(-.8, -.6, -.2), r=(-.24, 1.66, .16), ra=(-.1, .95, .3), rp=(0, -.1, 1.), curl=.22, curlr=.15, **wg(.35, .45))),
        (1.17, pose_(.14, -.20, 0, (.01, -.13, .10), (0, 0, 0), (-.06, .12, 0), LF, RF, l=(.26, .92, .42), la=(-.3, -.5, .8), lp=(-.8, -.4, -.4), r=(-.12, 1.68, .34), ra=(.0, .70, .7), rp=(.0, -.70, .70), curl=.35, curlr=.12, **wg(.3, .5))),
        (1.26, pose_(.40, .06, 0, (0, -.18, .12), (.06, 0, 0), (-.20, 0, 0), LF, RF, l=(.38, .98, .16), la=(.1, -.6, .8), lp=(-.8, -.2, -.5), r=(-.05, .92, .66), ra=(.02, -.50, .87), rp=(.05, -.87, -.50), curl=.5, curlr=.22, **wg(.4, .4))),
        (1.36, pose_(.24, .34, 0, (-.01, -.15, .11), (0, .05, 0), (-.10, -.25, 0), LF, RF, l=gl, r=(-.02, 1.16, .52), ra=(.50, .10, .85), rp=(.5, -.2, -.9), curl=.5, curlr=.18, **wg(.4, .35))),
        (1.46, pose_(.24, -.32, 0, (-.03, -.16, .11), (0, -.08, 0), (-.10, .25, 0), LF, RF, l=gl, r=(-.50, 1.04, .46), ra=(-.45, -.15, .90), rp=(.75, -.55, .35), curl=.5, curlr=.14, **wg(.3, .6))),
        (1.60, pose_(.20, -.52, -.03, (-.03, -.14, .10), (0, -.12, 0), (-.08, .40, 0), LF, RF, l=gl, r=(-.64, 1.02, .20), ra=(-.80, -.20, .55), rp=(.45, -.35, .80), curl=.5, curlr=.25, **wg(.25, .55))),
        (1.95, pose_(.12, -.20, 0, (0, -.09, .05), (0, 0, 0), (.02, .1, 0), (.06, .20, 0, 0), (.07, -.18, 0, .1), l=(.38, .96, .16), r=(-.44, .98, .20), ra=(-.2, -.6, .7), rp=(.8, -.2, .1), curl=.45, **wg(.10, .15))), (2.35, N)], dict(strike=1.05, strike2=1.26, strike3=1.46))
    # ---- howl: the wings stand up on both sides and shake
    ro = lambda e_, q: pose_(-.20, .05 * e_, 0, (0, -.03, -.02), (0, 0, 0), (-.40, .10 * e_, 0), WL, WR_, l=(.54, .98, .20), la=(.55, -.35, .75), lp=(-.2, .45, .9), wl=(.55 + .10 * q, 1.0 + .12 * q, .05), curl=.45)
    play_('howl', 2.8, [(0, N), (.44, pose_(.34, 0, 0, (0, -.15, .02), (0, 0, 0), (.30, 0, 0), WL, WR_, l=(.24, .92, .34), la=(-.2, -.4, .9), lp=(-.8, .3, -.5), wl=(-.08, -.05, .5), curl=.8)), (.88, ro(1, 1)), (1.08, ro(-1, 0)), (1.28, ro(1, 1)), (1.48, ro(-1, 0)), (1.70, ro(.5, 1)), (2.25, pose_(.08, 0, 0, (0, -.07, 0), (0, 0, 0), (.05, 0, 0), wl=(.15, .20, 0))), (2.8, N)])
    play_('hit', .6, [(0, N), (.14, pose_(-.16, .24, .06, (0, -.05, -.05), (-.04, .08, 0), (.16, -.28, .10), (.03, .10, 0, 0), (.05, -.18, 0, .2), l=(.44, 1.08, .20), la=(.3, .2, .9), lp=(-.6, -.6, .4), wl=(.22, .22, -.1), curl=.3)), (.6, N)])
    # ---- he kneels as a man does at a grave; the wings close over him
    KN = pose_(.46, .04, 0, (0, -.475, .02), (.05, 0, 0), (.42, .05, .04), (.05, .28, 0, 0), (.05, -.36, 0, 1.25), l=(.26, .60, .40), la=(-.15, -.65, .7), lp=(-.7, -.6, -.3), wl=(.05, .10, .10), curl=.5); LOW = KN.copy(); LOW[0] += .16; LOW[9] += .18
    for o in (38, 41): KN[o:o + 3] = (.55, 1.05, .10); LOW[o:o + 3] = (.52, .92, .22)
    play_('die', 3.0, [(0, N), (.26, pose_(-.22, .14, .05, (0, -.05, -.06), (-.04, .06, 0), (-.15, -.2, .08), (.03, .10, 0, 0), (.05, -.20, .02, .25), l=(.48, 1.16, .20), la=(.4, .4, .8), lp=(-.4, -.7, .6), wl=(.45, .60, .0), curl=.25)), (.64, pose_(.12, -.05, -.03, (0, -.18, -.02), (0, 0, 0), (.12, .1, .08), (.05, .18, .01, 0), (.05, -.26, .02, .45), l=(.36, .92, .34), la=(.0, -.3, .95), wl=(.55, 1.05, .05), curl=.4)), (1.2, KN), (1.6, LOW), (1.85, LOW), (3.0, LOW)])
    lights = [dict(bone='head', off=[0, .12 * h.hk, .22 * h.hk], col='ffb23a', range=2.2, power=.6)]
    return finish('trum_08', sk, M, C, ('15161d', '2c3a58', '3b3f4b', '8d7a4e', 'ffb23a', '9a6b3c'), sk.meta['speed'], 4.0, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, feet=['footL', 'footR', 'toeL', 'toeR']))
