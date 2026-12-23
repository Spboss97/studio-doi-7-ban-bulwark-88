"""Boss 6, the Frost Queen of Camlann: every stroke of the bell makes her armour shine again.
From the waist down she is a great bell of ice, twelve plates with a jagged rim and cold light inside; icicles are her crown, and a small bell is frozen into her breast."""
from bosses import *
from beasts import _orb
from human import Human
from moves import Mover, kf, wave, pulse
from npc import face
from people import longhair

ICE, DEEP, SNOW, COLD = hexc('a9d8ee'), hexc('2f6f9e'), hexc('eef8ff'), hexc('7fe4ff')
NP, NS = 12, 6                 # plates of the bell, splinters that float about her
def mix(a, b, k): k = np.clip(np.asarray(k, float), 0, 1)[..., None]; return np.asarray(a) * (1 - k) + np.asarray(b) * k


def shard(p, d, tall, wide, seed=0, glow=.35, sides=6, deep=.75):
    """A splinter of ice: dark blue at the root, white and faintly shining at the point."""
    d = unit(A(*d)); q = crystal(p, d, tall, wide, sides, seed, stuff=STONE, col=ICE); t = np.clip((q.v - A(*p)) @ d / tall, 0, 1); q.col = mix(mix(DEEP, ICE, t * 1.6 + 1 - deep), SNOW, smooth(.45, 1., t)); q.glow = np.full(len(q.v), 0.) + glow * smooth(.35, 1., t); return q


def frost(p, seed=0., light=.8, f=5.):
    """Ice on a grown surface: deep and pale patches, and cracks that hold light."""
    n = fbm(p.v + seed, f); c = cracks(p.v, 4.2, .035, seed); p.col = mix(mix(DEEP * 1.15, ICE, .35 + 1.1 * n), SNOW, smooth(.62, .85, n)); p.col = mix(p.col, COLD, c * .9); p.glow = c * light; return p


@boss
def trum_06():
    h = Human(3.45, fem=1., wide=.92, limb=.88, headk=1.12, leg=1.10, bust=.8, arm=1.12, seed=66); k, J, sk, M = h.k, h.J, h.sk, h.M; up = h.up; P = lambda x, y, z: A(x, y, z) * k; U = lambda x, y, z: A(x * k, up(y), z * k); H0, hk = J['head'], h.hk; g = np.random.default_rng(6)
    # ---- the face, pale as a drowned one, the eyes without pupils
    SK = 'c3d6e4'; face(h, dict(jaw=.88, chin=1.0, brow=.85, nose=.95, nosew=.84, bridge=1.0, cheek=1.12, thin=.35, eye=1.12, open=1.0, iris='bff4ff', haircol='e8f4fb', browcol='b9d2e2', browthick=.8, browtilt=.004, lips='5d86ab', mouthw=.95, long=1.04), SK, hollow=.5)
    for e in (1, -1): h.onhead(_orb((e * .0325, .1085, .0800), .0100, 10, (1.3, .8, .7), stuff=GLOW, col=COLD, glow=1.)); h.onhead(join([shard((e * .040, .070 + .012 * i, .082 - .010 * i), (e * .9, .25 + .3 * i, .1), .030 + .012 * i, .007, i, .5) for i in range(3)]))
    longhair(h, 'cfe3f0', 'f6fcff', length=.95, n=230, wide=.0085, high=.172, curl=.10, seed=8)
    # ---- the crown: icicles that stand up, tallest over the brow, two broken off
    cr = [tube(np.stack([np.sin(a_ := np.arange(28) / 28 * TAU) * .101, .182 + .016 * np.cos(a_), np.cos(a_) * .112 - .010], 1), np.tile([.009, .017], (28, 1)), 7, closed=True, ref=(0, 1, 0), stuff=STONE, col=ICE)]
    for i in range(15):
        a_ = (i - 7) / 7 * 2.55; tl = (.50 * np.exp(-(a_ / 1.05) ** 2) + .16) * (1. if i % 2 else .62) * (.45 if i in (3, 12) else 1.); d = unit(A(np.sin(a_) * .42, 1, np.cos(a_) * .20 - .06)); cr.append(shard((np.sin(a_) * .103, .180 + .016 * np.cos(a_), np.cos(a_) * .114 - .010), d, tl, .017 + .012 * tl, i, .55))
    h.onhead(join(cr))
    # ---- under the ice: a dress of frozen cloth
    h.trousers(col='35566e', low=.12, amp=.4); h.boots(.34, '9fc4da', straps=0, grow=.004 * k)
    h.shirt(.008 * k, .90, .006, .93, col='ffffff', amp=.5, tris=7000, open_neck=1.47); p = M.parts[-1]; p.col = mix(hexc('5f93b5'), hexc('b9dcee'), fbm(p.v, 4.)); p.w = sk.weigh(p, ['hips', 'spine', 'chest', 'claviL', 'claviR', 'armL', 'armR', 'foreL', 'foreR', 'neck'], .02, soft=26)
    _, G0 = h.skirt(up(1.04), .035, .17 * k, 12, .020 * k, 'ffffff', grow=.016 * k, rows=26, cols=88, thick=.012); q = M.parts[-1]; t = np.clip(1 - q.v[:, 1] / up(1.04), 0, 1); q.col = mix(hexc('3f7ea6'), hexc('dff2fb'), t * 1.1 + .25 * (fbm(q.v, 3.) - .5)); q.glow = .30 * smooth(.35, .75, t) * (1 - smooth(.85, 1., t))
    # ---- breastplate and collar of clear ice; the bell frozen in it
    c = h.trunk.like(); c.d -= .024 * k; x, y, z = c.grid(); top = up(1.375) - 1.1 * np.abs(np.abs(x) - .085 * k); c.d = np.maximum(c.d, np.float32(np.maximum(y - top, up(1.035) + .35 * np.abs(x) - .05 * k - y))); c.path([U(0, 1.37, .135), U(0, 1.24, .160), U(0, 1.06, .115)], [.010 * k, .018 * k, .010 * k], .03 * k); hewn(c, .010, 5., .008, 3.4, .04, 6.); M.add(frost(c.part(12000, stuff=STONE), 1.), ['chest', 'spine', 'hips'], eps=.04, soft=10)
    BP = U(0, 1.300, .172); be = bell(.55 * k, 0, hexc('b98a44')); be.v -= A(0, (be.v[:, 1].max() + be.v[:, 1].min()) / 2, 0); M.add(join([be.map(None, BP + P(0, 0, .012)), _orb(BP - P(0, 0, .006), .058 * k, 16, (1, 1.15, .45), stuff=GLOW, col=COLD, glow=.8)] + [shard(BP + P(np.sin(b_) * .046, np.cos(b_) * .054, -.004), (np.sin(b_), np.cos(b_), .45), (.055 + .035 * (i % 2)) * k, .014 * k, i, .4) for i, b_ in enumerate(np.arange(11) / 11 * TAU)]), 'chest', soft=0)
    M.add(join([shard(U(np.sin(b_) * .085, 1.425 - .012 * np.cos(b_), -.02 + np.cos(b_) * .075), (np.sin(b_) * .75, .80 - .25 * np.cos(b_), np.cos(b_) * .55 - .15), (.15 + .13 * smooth(-.2, -1., np.cos(b_))) * k, .021 * k, i, .5) for i, b_ in enumerate(np.linspace(.75, TAU - .75, 17))]), 'chest', soft=0)
    # ---- shoulders: a burst of splinters on each side, the back ones long
    sp = [];
    for i, (dx, dy, dz, L_, w_) in enumerate(((.55, 1, -.10, .42, .040), (1, .70, 0, .34, .038), (1, .22, .1, .24, .034), (.75, .7, .65, .20, .030), (.45, .9, -.7, .36, .034), (1, .35, -.6, .27, .032), (.2, 1, .25, .20, .026), (.9, .55, .35, .16, .026))): sp.append(shard(J['arm'] + P(-.010, .010, 0) + unit(A(dx, dy, dz)) * .020 * k, (dx, dy, dz), L_ * k, w_ * k, 20 + i, .55))
    c = Clay(J['arm'] - .13 * k, J['arm'] + .13 * k, .006 * k); c.ball(J['arm'] + P(.006, .006, 0), A(.078, .070, .076) * k, 0); c.d = np.maximum(c.d, np.float32(J['arm'][1] - .030 * k - c.grid()[1])); hewn(c, .008, 6., .006, 4., .04, 3.); sp.append(frost(c.part(1800, stuff=STONE), 4.)); M.add(join(sp), ['claviL', 'armL'], eps=.03, soft=6, mirror=True)
    # ---- arms: ice grown round the forearm, blades that look back over the elbow, claws of ice
    X = frame(h.d2); L = np.linalg.norm(J['hand'] - J['fore']); c = Clay(np.minimum(J['fore'], J['hand']) - .12 * k, np.maximum(J['fore'], J['hand']) + .12 * k, .0055 * k); c.cone(J['fore'] + h.d2 * L * .10, J['fore'] + h.d2 * L * .88, .056 * k, .042 * k, 0); hewn(c, .008, 6., .006, 4., .04, 9.); q = [frost(c.part(2200, stuff=STONE), 7.)]
    for i, (t, w_, L_) in enumerate(((.18, .030, .30), (.40, .026, .24), (.62, .022, .18))): q.append(shard(J['fore'] + h.d2 * L * t + P(.018, .010, -.026), -h.d2 * .75 + A(.45, .35, -.65), L_ * k, w_ * k, 40 + i, .55))
    M.add(join(q), 'foreL', soft=0, mirror=True); h.hands(skin=SK, tris=2800)
    hd, d = J['hand'], h.d2; b = A(.766, .643, 0); b = unit(b - d * (b @ d)); zt = unit(np.cross(b, d)); zt = zt if zt[2] > 0 else -zt; kk = h.k * (.96 + .1 * (h.limb - 1)); cl = []
    for i, (t, L_) in enumerate(((.0285, .94), (.0100, 1.03), (-.0085, .97), (-.0262, .78))):
        o = hd + (d * .078 + b * .002 + zt * t) * kk; an = .16 + .05 * i
        for l in (.040, .027, .021): u_ = unit(d * np.cos(an) - b * np.sin(an) + zt * (t * .8)); o = o + u_ * l * L_ * kk; an += .22
        cl.append(shard(o - u_ * .022 * kk, u_, .085 * kk, .0105 * kk, 60 + i, .6, 5))
    M.add(join(cl), 'fing2L', soft=0, mirror=True)
    # ---- a thin cloak of rime, torn below
    G, wt, TT, UU = h.cape(up(1.415), .06, 1.75, .30 * k, 'ffffff', folds=6, amp=.030 * k, lift=.030 * k, rows=30, cols=50, thick=.010, segs=5, stiff=.7, tatter=.42 * k); q = M.parts[-1]; t = np.clip(1 - q.v[:, 1] / up(1.415), 0, 1); q.col = mix(hexc('4c86ab'), SNOW, t * .9 + .5 * (fbm(q.v, 3.) - .5)); q.glow = .18 * smooth(.6, 1., t)
    # ---- the bell of ice: twelve plates in two rounds, hung from the hips; they open like a flower
    Y0, Y1 = up(1.005), .13; ang = np.arange(NP) / NP * TAU + TAU / NP / 2
    for i, a_ in enumerate(ang): o = A(np.sin(a_) * .150 * k, Y0, np.cos(a_) * .125 * k); sk.add('canh%d' % i, 'hips', o, o + A(np.sin(a_) * .30, -(Y0 - Y1) * .9, np.cos(a_) * .30) * 1., .05)
    pad(sk, M); prof = lambda t: (.150 + .175 * smooth(0, .22, t) + .075 * t + .235 * t ** 3.2) * k          # the outline of a bell: shoulder, waist, lip
    for i, a_ in enumerate(ang):
        out = i % 2; gg = np.random.default_rng(80 + i); nu, nv = 17, 36; u = np.linspace(-1, 1, nu); v = np.linspace(0, 1, nv); V_, U_ = np.meshgrid(v, u, indexing='ij'); teeth = np.interp(u, np.linspace(-1, 1, 7), np.r_[.0, gg.uniform(.35, 1.), gg.uniform(0, .3), 1.15, gg.uniform(0, .3), gg.uniform(.35, 1.), 0.]); half = TAU / NP * (.62 if out else .56); ridge = (1 - np.abs(U_)) * .030 * k
        t = V_; yy = Y0 - (Y0 - Y1) * t * (.90 + .10 * teeth[None]) + (0 if out else .02) * k; r = prof(t) + ridge + (.020 if out else 0) * k; an = a_ + U_ * half * (1 - .10 * t); Gp = np.stack([np.sin(an) * r, yy, np.cos(an) * r * .96], -1)
        p = sheet(Gp, .020 * k, None, stuff=STONE, col=ICE); T = np.clip((Y0 - p.v[:, 1]) / (Y0 - Y1), 0, 1); n = fbm(p.v, 4.); p.col = mix(mix(DEEP, ICE, .15 + .9 * T + .5 * (n - .5)), SNOW, smooth(.70, 1., T) * .9); cc = cracks(p.v, 3.2, .030, 2.); uu = np.abs(np.r_[np.tile(U_.ravel(), 2), np.ones(len(p.v) - 2 * nu * nv)]); band = np.maximum(smooth(.020, .010, np.abs(T - .30)), smooth(.020, .010, np.abs(T - .80))); p.col = mix(p.col, COLD, np.maximum(cc * .8, band * .7)); p.col = mix(p.col, SNOW, smooth(.86, 1., uu) * .7); p.glow = np.maximum(cc * .7, band * .55) + .12 * smooth(.75, 1., T)
        bits = [p] + [shard(A(np.sin(a_ + e_ * half * .5) * prof(.90), Y0 - (Y0 - Y1) * .90, np.cos(a_ + e_ * half * .5) * prof(.90) * .96), (np.sin(a_ + e_ * .3), -.10 + .5 * gg.random(), np.cos(a_ + e_ * .3)), gg.uniform(.10, .19) * k, .026 * k, 90 + i, .5) for e_ in (-1, 1)]; M.add(join(bits), 'canh%d' % i, soft=0)
    bn = np.arange(30) / 30 * TAU; M.add(join([tube(np.stack([np.sin(bn) * .172, 0 * bn + .012 * np.cos(bn), np.cos(bn) * .142], 1) * k + A(0, Y0 + .015 * k, 0), np.tile([.012 * k, .026 * k], (30, 1)), 8, ref=(0, 1, 0), closed=True, stuff=METAL, col=hexc('c8dbe6'))] + [shard(A(np.sin(b_) * .172 * k, Y0 + .02 * k, np.cos(b_) * .142 * k), (np.sin(b_), .7, np.cos(b_)), .07 * k, .014 * k, i, .5) for i, b_ in enumerate(np.arange(16) / 16 * TAU)]), 'hips', soft=0)
    # ---- six splinters that never touch the ground
    for i in range(NS): sk.add('manh%d' % i, 'root', A(np.sin(i * TAU / NS), up(1.25), np.cos(i * TAU / NS)), None, .05)
    pad(sk, M)
    for i in range(NS): o = sk.at('manh%d' % i); L_ = (.15 + .05 * (i % 3)) * k; M.add(join([shard(o, (0, 1, 0), L_ * .6, .032 * k, 120 + i, .7, deep=.2), shard(o + A(0, .004, 0), (0, -1, 0), L_, .032 * k, 120 + i, .7, deep=.2)]), 'manh%d' % i, soft=0)
    return motion(h, k, sk, M, ang)


def pose_(x=0., y=0., z=0., hip=(0, -.02, 0), hr=(0, 0, 0), head=(0, 0, 0), L=(.03, .06, 0, 0), R=(.03, -.06, 0, 0), l=(.36, .98, .20), la=(.35, -.30, .90), lp=(-.2, -.9, -.3), r=None, ra=None, rp=None, op=0., orb=(.62, 1.30, 0., 0.), curl=.22, spin=0., jaw=0.):
    """One pose in units of the body. l, la, lp: left wrist, fingers, palm (the right one mirrors it unless given); op: how far the bell opens; orb: radius, height, turn of the splinters and how far they lean out; spin: turns of the whole body."""
    m = lambda q: (-q[0], q[1], q[2]); return np.array([x, y, z, *hip, *hr, *head, *L, *R, *l, *la, *lp, *(r or m(l)), *(ra or m(la)), *(rp or m(lp)), op, *orb, curl, spin, jaw], float)


def motion(h, k, sk, M, ang):
    m = Mover(h, .0); C = Clips(sk)

    def arms(p, v, t=0.):
        for S, o, g in (('L', 20, 1), ('R', 29, -1)): m.hand(p, S, v[o:o + 3], (g * .80, -.45, -.50), along=unit(v[o + 3:o + 6]), palm=unit(v[o + 6:o + 9]), curl=v[43])
        for i, a_ in enumerate(ang): p.R['canh%d' % i] = rot((-np.cos(a_), 0, np.sin(a_)), v[38] * (1. if i % 2 else .82))
        for i in range(NS):
            a_ = i * TAU / NS + v[41]; b = 'manh%d' % i; q = A(np.sin(a_) * v[39], v[40] + .035 * np.sin(TAU * t + i * 2.1) + .10 * (i % 2), np.cos(a_) * v[39]) * k; p.t[b] = q - sk.off(b); p.R[b] = rot((np.cos(a_), 0, -np.sin(a_)), v[42]) @ rot((0, 1, 0), .4 * np.sin(TAU * t + i))
        if v[45]: p.turn('jaw', v[45])
        return p

    def show(v, t=0.):
        p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], v[8], v[9:12]); m.leg(p, 'L', *v[12:16], .18); m.leg(p, 'R', *v[16:20], .18); arms(p, v, t); m.skirts(p)
        if v[44]: p.R['root'] = rot((0, 1, 0), TAU * v[44])
        return p

    def play_(name, secs, keys, marks=None): T = [q / secs for q, _ in keys]; K = [v for _, v in keys]; C.bake(name, lambda t: show(kf(t, T, K), t), secs, False, marks=marks)
    N = pose_()

    def idle(t): b = wave(t); s_ = wave(t, 1, .2); return show(pose_(x=-.02 + .015 * b, y=.05 * s_, z=.010 * s_, hip=(.008 * s_, -.02 - .004 * b, 0), head=(.05, .14 * wave(t, 1, .35), .03 * s_), l=(.36, .98 + .012 * b, .20), r=(-.36, .98 + .012 * wave(t, 1, -.1), .20), op=.02 + .02 * b, orb=(.62, 1.30, .30 * s_, .10 * b), curl=.24 + .05 * b), t)
    C.bake('idle', idle, 5.0)

    def goer(t, fast): b = wave(t, 2, .05); a = np.cos(TAU * t); return pose_(l=(.36, .97 + .012 * b, .16 - .03 * a) if not fast else (.40, 1.00 + .012 * b, -.06 - .03 * a), r=(-.36, .97 + .012 * b, .16 + .03 * a) if not fast else (-.40, 1.00 + .012 * b, -.06 + .03 * a), la=(.35, -.35, .85) if not fast else (.55, -.55, .35), op=.03 + .015 * b if not fast else .10 + .02 * b, orb=(.62, 1.30, 0, .1) if not fast else (.66, 1.34, .1 * a, .45))
    def go(fast, **o): return lambda t: m.go(t, arms=lambda p, t, r: arms(p, goer(t, fast), t), **o)
    wv, wn, wd = 1.5, 38, 24; C.bake('walk', go(0, stride=wv * wd / 30 / k, duty=wd / wn, lift=.050, lean=.0, bob=.010, sway=.018, heel=.35, twist=.07), wn / 30)
    rv, rn, rd = 4.6, 24, 8; C.bake('run', go(1, stride=rv * rd / 30 / k, duty=rd / rn, lift=.13, lean=.20, bob=.020, sway=.008, twist=.07, run=1., heel=.70), rn / 30); sk.meta['speed'] = dict(walk=wv, run=rv)
    WL, WR = (.05, .16, 0, 0), (.05, -.16, 0, .1); IN = (-1, .05, -.1)
    # ---- spell 1, Long Pha Le: she gathers the cold wide and shuts both hands on it; then a second time, lower, over the middle
    wide_ = lambda y_, z_, x_, op, r_: pose_(x_, 0, 0, (0, -.03, -.03), (0, 0, 0), (-.10, 0, 0), WL, WR, l=(.62, y_, z_), la=(.75, .30, .60), lp=(-.45, .10, .90), op=op, orb=(r_, 1.32, .5, .6), curl=.10)
    shut = lambda x_, y_, z_, op, r_, tw, dp: pose_(x_, 0, 0, (0, -.05 - dp, .03), (0, 0, 0), (-x_ * .4, 0, 0), WL, WR, l=(.055, y_, z_), la=(-.05, .45, .90), lp=IN, op=op, orb=(r_, 1.20, tw, -.5), curl=.12)
    play_('attack1', 2.55, [(0, N), (.32, pose_(.10, 0, 0, (0, -.06, 0), (0, 0, 0), (.15, 0, 0), WL, WR, l=(.30, .94, .30), la=(.1, -.1, 1.), lp=(-.7, .6, 0), op=-.03, orb=(.50, 1.15, -.2, 0), curl=.3)), (.74, wide_(1.36, .10, -.16, .16, .86)), (.86, wide_(1.38, .08, -.18, .18, .90)), (1.05, shut(.14, 1.20, .46, .02, .44, .9, 0.)), (1.14, shut(.15, 1.19, .46, .01, .42, .95, 0.)),
        (1.36, wide_(1.46, .14, -.14, .20, .92)), (1.42, wide_(1.46, .14, -.14, .20, .92)), (1.59, shut(.34, 1.02, .50, .30, .34, 1.2, .07)), (1.72, shut(.36, 1.00, .50, .32, .33, 1.25, .08)), (2.12, pose_(.08, 0, 0, (0, -.05, .01), (0, 0, 0), (.02, 0, 0), l=(.26, 1.02, .32), la=(.1, .0, 1.), lp=(-.8, -.4, -.2), op=.10, orb=(.56, 1.26, .5, .1))), (2.55, N)], dict(strike=1.05, strike2=1.59))
    # ---- spell 2, Bao Tuyet Mu: arms wide, she turns like a bell that is swung; the wind goes across, then along
    fly = lambda s_, tilt, op, up_: pose_(-.06, 0, tilt, (0, .0, 0), (0, 0, 0), (-.12, 0, 0), (.0, .02, .03, .5), (.0, -.02, .03, .5), l=(.66, 1.30 + up_, .10), la=(.95, .20, .15), lp=(.1, -.8, .6), r=(-.66, 1.30 - up_, .10), ra=(-.95, .10, .15), rp=(-.1, -.8, .6), op=op, orb=(.85, 1.35, -PI * s_, .8), curl=.06, spin=s_)
    play_('attack2', 2.75, [(0, N), (.42, pose_(.12, -.45, 0, (0, -.09, 0), (0, -.10, 0), (.10, .3, 0), WL, WR, l=(.14, 1.10, .40), la=(-.7, .2, .6), lp=(-.3, -.8, -.4), op=.10, orb=(.48, 1.20, -.4, 0), curl=.3, spin=-.07)), (.62, fly(.17, .02, .12, .02)), (.84, fly(.59, .05, .36, .05)), (1.05, fly(1.00, .06, .46, .08)), (1.24, fly(1.32, .0, .40, .0)), (1.46, fly(1.68, -.04, .42, -.05)), (1.65, fly(2.0, -.06, .50, -.08)), (1.84, fly(2.08, -.02, .36, -.03)), (2.25, pose_(.05, 0, 0, (0, -.06, 0), (0, 0, 0), (.08, 0, 0), l=(.42, 1.06, .24), op=.10, orb=(.70, 1.30, -TAU, .2), spin=2.01)), (2.75, pose_(spin=2., orb=(.62, 1.30, -TAU, 0.)))], dict(strike=1.05, strike2=1.65))
    # ---- howl: head back, the whole bell of ice opens and rings
    ro = lambda e_, op: pose_(-.22, 0, .03 * e_, (0, -.02, -.02), (0, 0, 0), (-.42, .10 * e_, 0), WL, WR, l=(.60, 1.42, .06), la=(.6, .75, .25), lp=(-.3, .5, .8), op=op, orb=(.95, 1.50, .4 + .1 * e_, .7), curl=.35, jaw=.34)
    play_('howl', 2.8, [(0, N), (.42, pose_(.30, 0, 0, (0, -.12, .02), (0, 0, 0), (.35, 0, 0), WL, WR, l=(.16, 1.02, .34), la=(-.4, .3, .8), lp=(-.6, .3, -.6), op=.12, orb=(.46, 1.10, -.3, -.2), curl=.7)), (.88, ro(1, .50)), (1.10, ro(-1, .34)), (1.32, ro(1, .50)), (1.54, ro(-1, .34)), (1.76, ro(.5, .46)), (2.25, pose_(.08, 0, 0, (0, -.05, 0), (0, 0, 0), (.10, 0, 0), op=.08, l=(.40, 1.04, .22))), (2.8, N)])
    play_('hit', .6, [(0, N), (.14, pose_(-.16, .22, .06, (0, -.04, -.05), (-.04, .08, 0), (.16, -.25, .10), (.03, .06, 0, 0), (.05, -.14, 0, .2), l=(.42, 1.12, .20), la=(.4, .5, .8), op=.14, orb=(.72, 1.34, .1, .4), curl=.5)), (.6, N)])
    # ---- the bell of ice breaks open round her, she kneels in it; the splinters fall
    KN = pose_(.42, 0, 0, (0, -.52, .02), (.06, 0, 0), (.50, .08, .06), (.04, .26, 0, 0), (.04, -.36, 0, 1.25), l=(.30, .56, .44), la=(.2, -.75, .55), lp=(-.1, -.6, -.8), op=.98, orb=(1.02, .16, .35, 1.45), curl=.35); LOW = KN.copy(); LOW[0] += .16; LOW[9] += .20
    play_('die', 3.0, [(0, N), (.26, pose_(-.24, .14, .05, (0, -.05, -.06), (-.04, .06, 0), (-.20, -.2, .08), (.03, .06, 0, 0), (.05, -.16, .02, .25), l=(.46, 1.20, .22), la=(.4, .7, .6), op=.30, orb=(.90, 1.45, .1, .8), curl=.5, jaw=.25)), (.62, pose_(.10, -.05, -.03, (0, -.20, -.02), (0, 0, 0), (.10, .1, .08), (.05, .16, .01, 0), (.05, -.24, .02, .45), l=(.36, .92, .34), la=(.1, -.2, 1), op=.48, orb=(1.00, 1.05, .25, 1.1), curl=.4, jaw=.1)), (1.15, KN), (1.5, LOW), (1.75, LOW), (3.0, LOW)])
    lights = [dict(bone='hips', off=[0, -.35 * k, 0], col='7fe4ff', range=4.0, power=1.0)]
    return finish('trum_06', sk, M, C, ('a9d8ee', '2f6f9e', 'eef8ff', '7fe4ff', 'c3d6e4', 'b98a44'), sk.meta['speed'], 4.1, lights=lights, rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.0, feet=['footL', 'footR', 'toeL', 'toeR']))
