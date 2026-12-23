"""Boss 1, the Gravekeeper Stag: a white stag as high as a house. It carries the graveyard of Camlann on its back and a soldier inside its skin.
Elen's red thread holds the skin together, runs through its antlers and carries the soldier's badge between them."""
from bosses import *
from beasts import _orb, _strip
RED = '9c1c1e'; EARTH = hexc('43352a'); MOSS = hexc('5d7034'); JADE = hexc('8fe6bd')


class Stag(Quad):
    """Four long legs that bend like a deer's: the knee forward, the hock back."""
    gape = .5

    def __init__(s, J, r):
        super().__init__(J, r); sk = s.sk; wedge(sk, 'spine2', 'chest', (0, 1.85, .02), r['belly'])
        for S, e in (('L', 1), ('R', -1)): sk.add('gac' + S, 'head', A(e * .080, 2.90, 1.10), A(e * .8, 3.16, .74), .05)
    def hleg(s, p, S, x=0., y=0., z=0., pitch=0.):
        """When the haunches sink, the hock slides back and down and the hoof stays where it is."""
        m = A(1 if S == 'L' else -1, 1, 1); J = s.J; b = (J['htoe'] - J['hpaw']) * m; f = J['hpaw'] * m + A(m[0] * x, y, z) + (b - eul(pitch) @ b if pitch > 0 else 0); u = (J['hock'] - J['hpaw']) * m; o = p.glob('thigh' + S)[1]; need = .64 * (np.linalg.norm(J['shin'] - J['thigh']) + np.linalg.norm(J['hock'] - J['shin'])); down = 1 - smooth(.02, .25, y)
        q = np.clip(1.42 + pitch, 0., 1.20) * down * smooth(0, .34, 1 - np.linalg.norm(f + eul(pitch) @ u - o) / need); R = eul(pitch - q); h = f + R @ u; L = np.linalg.norm(h - o); h = o + (h - o) * (1 + (max(1., need / L) - 1) * (1 - down)); p.limb('thigh' + S, 'shin' + S, 'hock' + S, h, (m[0] * .12, 0, 1), (0, 0, 1), R); p.turn('hpaw' + S, q - max(pitch, 0) * .8); return p

    def step(s, q, duty, half, lift, heel, run):
        """At a gallop a hoof already travels back with the ground when it lands and still does when it leaves, so it never drags."""
        if not run: return super().step(q, duty, half, lift, heel, run)
        if q < duty: a = q / duty; return 0., half * (1 - 2 * a), 0.
        a = (q - duty) / (1 - duty); v = -2 * half * (1 - duty) / duty * .55; h1 = a ** 3 - 2 * a ** 2 + a; h2 = a ** 3 - a ** 2; z = -half + 2 * half * (3 * a ** 2 - 2 * a ** 3) + v * (h1 + h2)
        return lift * np.sin(PI * a ** .8), z, heel * 1.5 * np.sin(PI * a) ** 1.5 * (1 - .5 * a)

    TR = property(lambda s: ['hips', 'spine', 'spine2', 'chest', 'neck'])

    def body(s, p, y=0., z=0., pitch=0., bend=0., side=0., roll=0., neck=0., head=0., turn=0., jaw=0., x=0.):
        """As Quad's, over four joints of the back; the neck keeps level while the back rises."""
        p.move('hips', x, y, z); p.turn('hips', pitch - bend * .5, side * .4, roll)
        for b, w in (('spine', .30), ('spine2', .35), ('chest', .35)): p.turn(b, bend * w, side * .2, -roll * .2)
        p.turn('neck', neck * .5 - pitch * .5 - bend * .2, turn * .4, 0); p.turn('neck2', neck * .5 - pitch * .5 - bend * .3, turn * .35, 0); p.turn('head', head, turn * .35, 0); p.turn('jaw', jaw * s.gape); return p

    def fleg(s, p, S, x=0., y=0., z=0., pitch=0., fold=0.):
        g = 1 if S == 'L' else -1; m = A(g, 1, 1); J = s.J; p.turn('scap' + S, -z * .45 / J['scap'][1]); R = eul(pitch); b = (J['toe'] - J['paw']) * m; f = J['paw'] * m + A(g * x, y, z) + (b - R @ b if pitch > 0 else 0); p.limb('arm' + S, 'fore' + S, 'paw' + S, f, (g * .10, 0, 1), (0, 0, 1), R); return p


# ---------------------------------------------------------------- antlers
BEAM = ((.080, 2.90, 1.10), (.20, 3.00, .97), (.46, 3.06, .82), (.80, 3.16, .74), (1.10, 3.36, .78), (1.32, 3.62, .88), (1.40, 3.84, .98))
PALM = unit(A(-.50, .62, .60))      # where the flat of the palm looks: up, ahead and to the middle, so it is seen from the camera
TINES = (  # share of the beam, how far out on the palm (-1 back edge, 1 front edge), direction, length, thickness, curl
    (.05, 0, (.30, .05, 1.), .66, .038, .60), (.17, 0, (.50, .10, .90), .54, .034, .60), (.36, 0, (.20, .30, 1.), .62, .038, .50), (.50, -1, (.25, .55, -.90), .46, .036, .35),
    (.58, 1, (-.10, .45, 1.), .66, .042, .45), (.70, 1, (.05, .80, .85), .66, .042, .30), (.82, 1, (-.10, 1., .55), .62, .040, .15), (.94, .8, (.10, 1., .15), .56, .038, .05), (1., -.2, (.60, 1., -.10), .50, .036, .10), (.90, -1, (.90, .55, -.35), .50, .036, .35), (.72, -1, (.75, .40, -.75), .52, .036, .40))


def antler(side, broken=(), grow=None):
    """One antler, wide as a tree: a beam, a palm like that of the giant deer of old, and tines that end in jade. Gives its clay, its skin and the tips."""
    m = A(side, 1, 1); B = curve(BEAM, 60); at = lambda s: B[int(round(min(s, 1.) * 59))]; c = Clay((-.14, 2.76, .02), (2.02, 4.40, 1.98), .0085); t = np.linspace(0, 1, 16); c.path(curve(BEAM, 16), .068 - .026 * t, .02); tips = []; wide = lambda s: .27 * smooth(.40, .72, s) * (1 - .35 * smooth(.8, 1., s))
    for s in np.linspace(.46, 1.0, 9): i = min(int(s * 59), 56); d = unit(B[i + 3] - B[i - 3]); n = unit(PALM - d * (PALM @ d)); c.ball(at(s), (.13, .030, wide(s) + .02), .05, turn=np.stack([d, n, np.cross(d, n)], 1))
    for i, (s, e, d, L, r, up_) in enumerate(TINES):
        j = min(int(s * 59), 56); f = unit(B[j + 3] - B[max(j - 3, 0)]); n = unit(PALM - f * (PALM @ f)); w_ = np.cross(f, n); w_ = w_ if w_[2] > 0 else -w_; o = at(s) + w_ * e * wide(s) * .8; d = unit(A(*d)); cut = .42 if i in broken else 1.; q = np.linspace(0, cut, 9)[:, None]; T = o + d * L * q + A(0, 1, 0) * L * up_ * q ** 2; c.path(T, r * (1 - q[:, 0] ** 1.6 * .84), .05); tips.append((T[-1], unit(T[-1] - T[-2]), i in broken))
    c.cone(BEAM[0], A(*BEAM[0]) + A(.012, .035, -.01), .094, .088, .012)      # the burr
    c.bend(lambda p: (grain(p, 26., 2.) - .5) * .010 + (np.abs(grain(p, 8., 4.) - .5) - .12) * .022, .03)
    c.bend(lambda p: (grain(p, 60., 7.) - .5) * .006 - .007 * smooth(.42, .5, grain(p * A(1, .35, 1), 34., 5.)) * smooth(.62, .5, grain(p * A(1, .35, 1), 34., 5.)), .02)      # old bone: grooves and pores
    p = lump(c.part(26000 if side > 0 else 25000, stuff=BONE, slot=0)); v = p.v; far = np.linalg.norm(v - A(*BEAM[0]), axis=1); tip = np.min([np.linalg.norm(v - q, axis=1) if not br else np.full(len(v), 9.) for q, _, br in tips], 0); k = smooth(.0, .60, far); base = hexc('4f3d2c') * (1 - k[:, None]) + hexc('c7a468') * k[:, None]; j = smooth(.30, .04, tip); p.col = base * (.66 + .6 * fbm(v, 7.)[:, None]) * (1 - j[:, None]) + JADE * j[:, None]; p.glow = .20 * j ** 2; p.edge = .5 * smooth(.02, .0, tip)
    if grow is not None:      # enraged: taller, charred, and the fire shows in the cracks
        o = A(*BEAM[0]); G = A(*grow); lift = lambda q: o + (q - o) * (1 + (G - 1) * smooth(0, .35, np.linalg.norm(np.atleast_2d(q) - o, axis=1))[:, None]); r_ = np.abs(fbm(v, 9.) - .5); k = smooth(.024, .006, r_) * smooth(.10, .5, far); p.col = p.col * (.34 + .5 * j[:, None]) * (1 - k[:, None]) + hexc('17a35e') * k[:, None]; p.glow = np.maximum(p.glow * 2, .32 * k)
        p.v = lift(p.v); p.n = unit(p.n / G); tips = [(lift(q)[0], unit(d * G), br) for q, d, br in tips]; B = list(lift(np.array(B)))
    if side < 0: p = wind(p.flip())
    return c, p, [(q * m, d * m, br) for q, d, br in tips], [q * m for q in B]


# ---------------------------------------------------------------- what stands on its back
def stone(kind, w, h, seed, col='8d8e86'):
    """A grave stone standing on (0,0,0), looking to +z, sunk a little into the ground. No name on it."""
    d = .075; c = Clay((-w - .06, -.22, -.12), (w + .06, h + .30, .12), .0075)
    if kind == 'round': c.block((0, h * .40 - .10, 0), (w * .5, h * .40 + .10, d * .5), .012); c.cone((0, h * .78, -d * .30), (0, h * .78, d * .30), w * .5, w * .5, .0, flat=(1, 1, .35))
    if kind == 'gable': c.block((0, h * .38 - .10, 0), (w * .5, h * .38 + .10, d * .5), .012); c.block((0, h * .74, 0), (w * .36, w * .36, d * .48), .012, .01, turn=rot((0, 0, 1), PI / 4))
    if kind == 'broken': c.block((0, h * .45 - .10, 0), (w * .5, h * .45 + .10, d * .5), .012); c.block((w * .30, h * 1.05, 0), (w * .8, h * .22, .3), .0, .004, '-', rot((0, 0, 1), -.55))
    if kind == 'cross':
        c.block((0, h * .45 - .10, 0), (w * .15, h * .52 + .10, d * .55), .014); c.block((0, h * .72, 0), (w * .50, w * .14, d * .50), .014, .01); a = np.linspace(0, TAU, 25); c.path(np.stack([np.sin(a) * w * .34, h * .72 + np.cos(a) * w * .34, 0 * a], 1), np.full(25, .030), .012); c.block((0, .02, 0), (w * .30, .09, d * .95), .02, .02)
    if kind in ('round', 'gable'):
        i = Clay(c.lo, c.lo + (c.n - 1) * c.res, c.res); i.block((0, h * .42, d * .55), (w * .37, h * .30, .022), .01); c.d = np.maximum(c.d, -i.d)      # an empty field where the name should be
    hewn(c, .010, 6., .010, 4., .06, seed); p = c.part(3600 if kind != 'cross' else 5000, stuff=BONE); weather(p, col, .5, seed, 4., .06, moss=.9, mosscol='69803c'); lo = smooth(.16, -.02, p.v[:, 1])[:, None]; p.col = p.col * (1 - .6 * lo) + EARTH * .6 * lo; return p


def arrow(L=.62, col='8a2a24'):
    q = [tube([[0, 0, 0], [0, L, 0]], .0085, 6, n=3, stuff=WOOD, col=hexc('6e5638'))]
    for w in (0, 2.09, 4.19): u = np.linspace(0, 1, 5); q.append(sheet(np.array([[[0, L - .17 + .17 * k, 0], [.040 * np.sin(PI * (.12 + .74 * k)), L - .19 + .17 * k, 0]] for k in u]), .003, (0, 0, 1), hem=False, stuff=FEATHER, col=hexc(col)).map(rot((0, 1, 0), w)))
    return join(q)


def sword():
    bl = [(-.034, .16), (-.030, .55), (-.012, .60), (.010, .52), (.030, .62), (.034, .16)]; return join([slab([(-.034, 0), (-.034, .52), (0, .52), (.034, .52), (.034, 0)], .016, .006, stuff=METAL, slot=3, col=(.8, .8, .82)), box((0, .535, 0), (.27, .032, .036), None, .008, stuff=METAL, slot=3, col=(.62, .52, .36)), tube([[0, .55, 0], [0, .70, 0]], .016, 8, n=4, stuff=LEATHER, col=hexc('4a2a20')), _orb((0, .725, 0), .030, 10, (1, 1, .7), stuff=METAL, slot=3, col=(.62, .52, .36))])


def stag(name, rage=False):
    """The whole boss. rage: his second form, which the game puts in his place at the burst of 'phase' (CHUAN-TRUM.md); the same bones and moves."""
    J = dict(hips=(0, 1.86, -.78), spine=(0, 1.86, -.28), chest=(0, 1.82, .30), neck=(0, 2.02, .70), neck2=(0, 2.42, .98), head=(0, 2.78, 1.14), nose=(0, 2.40, 1.62), jaw=(0, 2.66, 1.24), chin=(0, 2.36, 1.52), ear=(.105, 2.86, 1.06), eartip=(.37, 2.90, .96), scap=(.17, 2.02, .50), arm=(.235, 1.32, .52), fore=(.235, .74, .58), paw=(.235, .22, .54), toe=(.235, .06, .63), thigh=(.20, 1.74, -.76), shin=(.265, 1.28, -.50), hock=(.235, .80, -.98), hpaw=(.235, .22, -.90), htoe=(.235, .06, -.81))
    r = dict(hips=.24, belly=.26, chest=.32, neck=.21, head=.12, scap=.16, arm=.10, fore=.062, paw=.052, thigh=.21, shin=.105, hock=.058, hpaw=.052); Q = Stag(J, r); J = Q.J; sk, M = Q.sk, Q.M; g = np.random.default_rng(11); LEGS = sum((list(a) + list(b) for a, b in (Q.legs('L'), Q.legs('R'))), [])
    # ---- the body
    c = Clay((-.58, -.01, -1.35), (.58, 3.06, 1.42), .0095); c.ball((0, 1.68, .36), (.315, .46, .43), 0); c.ball((0, 1.74, -.14), (.285, .35, .52), .20); c.ball((0, 1.82, -.72), (.265, .31, .36), .20); c.ball((0, 2.03, .30), (.15, .17, .36), .16); c.path([A(0, 1.90, .52), A(0, 2.34, .88), A(0, 2.70, 1.08)], [.285, .195, .135], .16, flat=(.82, 1, 1)); c.ball((0, 1.55, .66), (.19, .30, .20), .14)
    c.cone(J['scap'], J['arm'], .185, .112, .10, sym=True); c.path([J['arm'], J['arm'] * .5 + J['fore'] * .5 + A(0, 0, .01), J['fore'] + A(0, .04, 0), J['fore'], J['fore'] * .5 + J['paw'] * .5, J['paw']], [.118, .082, .064, .070, .044, .056], .05, sym=True); c.path([J['thigh'] + A(.02, .02, .04), J['shin'], J['shin'] * .5 + J['hock'] * .5 + A(0, 0, .02), J['hock'], J['hock'] * .5 + J['hpaw'] * .5, J['hpaw']], [.255, .150, .082, .068, .045, .055], .06, sym=True); c.ball(J['hock'] + A(0, .05, -.03), (.040, .075, .045), .03, sym=True)
    for i in range(7): z = .30 - i * .105; c.path(curve([(.20, 2.00 - .012 * i, z), (.318 - .006 * i, 1.72, z - .05), (.20, 1.42 + .018 * i, z + .02)], 9), [.013] * 9, .045, sym=True)      # ribs: it has eaten little
    for a, b in (((.235, 1.24, .60), (.235, .84, .60)), ((.22, 1.72, .72), (.26, 1.46, .66))): c.cone(a, b, .035, .025, .06, sym=True)
    # the breast stands open: under the skin lies a soldier's iron
    slit = Clay(c.lo, c.lo + (c.n - 1) * c.res, c.res); slit.ball((0, 1.74, .86), (.105, .34, .30), 0); rind = c.like(); iron = c.like(); iron.d = np.maximum(c.d + .045, slit.d - .045); c.d = np.maximum(c.d, -np.minimum(np.maximum(slit.d, -(rind.d + .11)), .2)); c.bend(lambda p: -.018 * np.exp(-(np.abs(slit.at(p) - .012) / .014) ** 2) * (p[:, 2] > .4), .03)
    p = c.part(42000, stuff=HAIR, slot=1); v = p.v; furry(p, 1.25, .12); low = smooth(1.15, .35, v[:, 1])[:, None]; blot = fbm(v, 3.2)[:, None]; p.col = np.ones((len(v), 3)) * (.88 + .22 * blot) * (1 - .10 * smooth(1.6, 1.35, v[:, 1])[:, None]); second(p, .92 * low[:, 0] + .35 * smooth(.55, .70, blot[:, 0]) * (v[:, 1] > 1.2)); ins = (slit.at(v) < -.004) & (v[:, 2] > .45); p.stuff[ins] = SKIN; p.slot[ins] = 0; p.glow[ins] = 0; p.col[ins] = hexc('3a1214')
    if rage: k = smooth(.030, .008, np.abs(fbm(v, 2.6) - .5)) * (.35 + .65 * smooth(.45, .6, fbm(v, 1.3))); cr = (k > .35) & ~ins; p.stuff[cr] = SKIN; p.slot[cr] = 0; p.glow[cr] = .6 * k[cr]; p.col[cr] = hexc('17a35e'); p.stuff[ins] = SKIN; p.glow[ins] = .8; p.col[ins] = hexc('1f9a5c')      # the hide splits and the fire of the graves looks out
    M.add(p, Q.TR + ['neck2'] + LEGS, eps=.03, soft=12); body = c; ax = np.abs(v[:, 0])
    hush(sk, p, [(['thighL', 'thighR', 'shinL', 'shinR'], np.maximum(smooth(-.20, -.52, v[:, 2]) * smooth(.02, .16, ax), smooth(1.22, 1.10, v[:, 1]))), (['armL', 'armR', 'foreL', 'foreR', 'scapL', 'scapR'], np.maximum(smooth(.10, .32, v[:, 2]) * smooth(.02, .16, ax), smooth(1.20, 1.10, v[:, 1]))), (['shinL', 'shinR', 'foreL', 'foreR'], smooth(1.42, 1.18, v[:, 1]))], 60)
    ip = iron.part(4000, stuff=METAL, slot=3, col=(.52, .54, .58)); ip = cull(ip, ip.v[:, 2] > .55); M.add(ip, ['chest', 'neck'], eps=.05)
    # ---- the head: long and white, mild once; blind lights for eyes
    h = Clay((-.22, 2.26, .88), (.22, 3.02, 1.76), .0042); h.ball((0, 2.80, 1.19), (.118, .125, .150), 0); h.cone((0, 2.77, 1.27), (0, 2.478, 1.598), .100, .058, .06, flat=(.86, 1, 1)); h.ball((0, 2.462, 1.612), (.058, .054, .052), .03); h.ball((.066, 2.665, 1.275), (.048, .110, .085), .06, sym=True); h.cone((.050, 2.862, 1.290), (.112, 2.806, 1.240), .030, .022, .035, sym=True); h.cone((.075, 2.86, 1.12), (.084, 2.93, 1.10), .066, .070, .05, sym=True); h.cone((0, 2.55, .98), (0, 2.76, 1.12), .135, .118, .08, flat=(.85, 1, 1)); h.path([(0, 2.875, 1.300), (0, 2.70, 1.455), (0, 2.55, 1.590)], [.020, .016, .012], .04)
    h.ball((.112, 2.768, 1.300), (.036, .032, .040), .012, '-', sym=True); h.ball((.038, 2.482, 1.652), (.013, .024, .016), .008, '-', sym=True); h.path([(.070, 2.735, 1.340), (.072, 2.65, 1.420), (.058, 2.57, 1.500)], [.009, .008, .004], .010, '-', sym=True); h.bend(lambda p: -.0035 * smooth(.40, .5, grain(p * A(1, .5, .5), 42., 3.)) * smooth(.60, .5, grain(p * A(1, .5, .5), 42., 3.)) * smooth(2.80, 2.60, p[:, 1]) + .0030 * smooth(.62, .8, grain(p, 24., 9.)), .015)      # thin skin over the bone: veins and folds
    q = h.part(24000, stuff=HAIR, slot=1); v = q.v; furry(q, 0); ax = unit(A(0, -.62, .78)); al = (v - A(0, 2.80, 1.19)) @ ax; W = np.zeros((len(v), len(sk.names))); nk = smooth(1.10, .98, v[:, 2] - (v[:, 1] - 2.7) * .3); W[:, sk.i('head')] = 1 - nk; W[:, sk.i('neck2')] = nk
    eyeh = np.minimum(np.linalg.norm(v - A(.108, 2.768, 1.296), axis=1), np.linalg.norm(v - A(-.108, 2.768, 1.296), axis=1)); tear = np.minimum(np.linalg.norm((v - A(.072, 2.66, 1.41)) * A(1.6, .7, .7), axis=1), np.linalg.norm((v - A(-.072, 2.66, 1.41)) * A(1.6, .7, .7), axis=1)); q.col = np.ones((len(v), 3)) * (1.10 - .06 * smooth(-.1, .1, al))[:, None]; second(q, np.clip(.95 * smooth(.135, .062, eyeh) + .75 * smooth(.060, .030, tear) + .9 * smooth(.40, .47, al), 0, 1)); un = smooth(-.03, -.055, (v - A(0, 2.77, 1.27)) @ A(0, .78, .62)) * (al > .18) * smooth(.045, .03, np.abs(v[:, 0])); q.stuff[un > .5] = SKIN; q.slot[un > .5] = 0; q.glow[un > .5] = 0; q.col[un > .5] = hexc('4a1a1e'); nz = (al > .478) & (v[:, 1] > 2.44); q.stuff[nz] = HIDE; q.slot[nz] = 0; q.glow[nz] = 0; q.col[nz] = hexc('1b1614'); M.add(q, w=W); skull_ = q
    j = Clay((-.12, 2.30, 1.10), (.12, 2.76, 1.66), .0045); j.cone((0, 2.655, 1.245), (0, 2.415, 1.530), .058, .034, 0, flat=(.90, 1, 1)); j.ball((0, 2.402, 1.545), (.040, .034, .036), .02); jp = j.part(6000, stuff=HAIR, slot=1); furry(jp, 0); jp.col = np.ones((len(jp.v), 3)) * .95; tp = ((jp.v - A(0, 2.655, 1.245)) @ A(0, .77, .64)) > .012; jp.stuff[tp] = SKIN; jp.slot[tp] = 0; jp.col[tp] = hexc('4a1a1e'); M.add(jp, 'jaw', soft=0)
    for e in (1, -1): M.add(eye_((e * .097, 2.768, 1.292), .039, (e, .10, .62), glow=.8), 'head'); [M.add(horn([(e * x, 2.425, 1.560), (e * x * 1.05, 2.450, 1.578), (e * x, 2.470, 1.583)], .0085, 5, 6, col=hexc('b8a888'), slot=0), 'jaw', soft=0) for x in (.008, .024)]
    for S, e in (('L', 1), ('R', -1)):      # long ears, one of them torn
        a, b = J['ear'] * A(e, 1, 1), J['eartip'] * A(e, 1, 1); t = np.linspace(0, 1, 11); wd = .085 * np.sin(PI * np.clip(t * .86 + .12, 0, 1)) ** .8; u = np.linspace(-1, 1, 9); G = np.stack([a + (b - a) * k + A(0, 1, .1) * (u * w_)[:, None] + A(0, 0, -1) * ((1 - u ** 2) * .045 * np.sin(PI * min(k + .15, 1)))[:, None] for k, w_ in zip(t, wd)]); G[:, :, 1] -= (.06 * t ** 2)[:, None]
        if e < 0: G[6:9, 6:] -= (b - a) * .10 * np.array([.3, 1, .2])[:, None, None] * np.array([.3, .7, 1])[None, :, None]
        z = sheet(G, .008, (0, .2, 1), stuff=HAIR, slot=1); n_ = 99; z.col[n_:2 * n_] *= .8; second(z, np.r_[np.tile(.55 * (1 - np.abs(u)), 11), np.zeros(len(z.v) - n_)]); M.add(z, 'ear' + S, soft=0); ed = G[:, ::4].reshape(-1, 3); M.add(locks(ed, np.tile(b - a, (len(ed), 1)) + g.normal(size=ed.shape) * .1, .075, .006, .4, 3, 3, (0, -1, 0), .3, seed=3, slot=1, stuff=HAIR), 'ear' + S, soft=0)
    ant = {}
    for e, br in ((1, ()), (-1, (3, 9))): cl, ap, tips, B = antler(e, br, (1.10, 1.48, 1.12) if rage else None); ant[e] = (cl, tips, B); M.add(ap, 'gacL' if e > 0 else 'gacR', soft=0)
    # ---- hooves
    for P, T, Bn in ((J['paw'], J['toe'], 'paw'), (J['hpaw'], J['htoe'], 'hpaw')):
        hf = Clay(P - A(.13, .23, .14), P + A(.13, .08, .24), .0045); [hf.cone((P[0] + x, .135, P[2] + .045), (P[0] + x * 1.12, .042, P[2] + .125), .040, .046, .006, flat=(.74, 1, 1.05)) for x in (-.036, .036)]; [hf.cone((P[0] + x, .195, P[2] - .055), (P[0] + x * 1.2, .150, P[2] - .075), .020, .012, .01) for x in (-.034, .034)]; hf.d = np.maximum(hf.d, np.float32(.002 - hf.ax[1][None, :, None])); z = hf.part(3200, stuff=BONE, slot=0); z.col[:] = hexc('2b2420'); z.edge = smooth(.04, .0, z.v[:, 1]) * .6; M.add(z, Bn + 'L', mirror=True, soft=0)
        w = np.arange(26) / 26 * TAU; ro = np.stack([P[0] + np.sin(w) * .045, np.full(26, .225) + .03 * np.sin(w * 3), P[2] + .012 + np.cos(w) * .045], 1); M.add(locks(ro, np.stack([np.sin(w) * .55, -1 + 0 * w, np.cos(w) * .55 - .15], 1), np.where(np.cos(w) < .3, .165, .10), .015, .5, 5, 4, (0, -1, 0), .4, .05, 3, slot=2, tipcol=(1.7, 1.65, 1.55), stuff=HAIR), Bn + 'L', mirror=True, soft=0)
    # ---- the graveyard it carries
    md = c.like(); md.d -= .040; md.ball((0, 2.09, -.30), (.26, .115, .66), .10); md.ball((0, 2.17, .16), (.17, .10, .26), .10); edge_ = lambda x, y, z: np.minimum(np.minimum(y - 1.93 - .22 * (fbm(np.stack(np.broadcast_arrays(x, y * .4, z), -1), 4.2) - .5) - .10 * np.sin(z * 11 + 1) * .6 + .34 * np.maximum(np.abs(z + .30) - .55, 0), .40 - z), z + 1.02); cutout(md, edge_); md.d = np.maximum(md.d, -(c.d + .02)); md.bend(lambda p: (grain(p, 13.) - .5) * .034 + (grain(p, 34.) - .5) * .014, .05); gp = md.part(16000, stuff=CLOTH, slot=0); v = gp.v; up_ = smooth(.25, .8, gp.n[:, 1] + (fbm(v, 5.) - .5) * 1.1)[:, None]; gp.col = EARTH * (.7 + .7 * fbm(v, 9.)[:, None]) * (1 - up_) + MOSS * (.55 + .9 * grain(v, 21.)[:, None]) * up_; M.add(gp, Q.TR, eps=.06, soft=8); on = lambda x, z: md.hit(A(x, 3., z)[None], A(0, -1, 0), 0., 2.)[0]; plant = lambda q, P: rooted(sk, M, q, P, Q.TR, .06)
    BIA = []

    def loose_(q, P, S):
        """A thing that stands on its back until it falls: a bone of its own. S: how it is turned as it stands."""
        b = sk.add('bia%d' % len(BIA), max(Q.TR, key=lambda n: sk.weigh(At(P), Q.TR, .06, soft=0)[0, sk.i(n)]), P); pad(sk, M); M.add(q, b, soft=0); BIA.append((b, P, S, q.v[::5] - P))

    for kind, w, hh, x, z, lean, yaw, tilt, sd in (('cross', .46, .74, .05, .20, .10, .15, -.13, 1), ('round', .32, .48, -.17, -.06, -.24, -.35, .10, 2), ('gable', .30, .56, .15, -.30, .17, .30, .10, 3), ('broken', .33, .44, -.13, -.44, -.20, -.10, -.18, 4), ('round', .21, .30, .19, -.62, .34, .5, .12, 5), ('gable', .28, .46, -.06, -.80, -.09, .1, -.30, 6)):
        P = on(x, z); S = rot((0, 1, 0), yaw) @ rot((0, 0, 1), -lean) @ rot((1, 0, 0), tilt); big = 1.45 if rage else 1.; st_ = stone(kind, w, hh, sd); st_.v = st_.v * big; loose_(st_.map(S, P - A(0, .035, 0)), P, S)
    P = on(.02, -.55); S = rot((0, 0, 1), .22) @ rot((1, 0, 0), .20); loose_(sword().map(S, P - A(0, .06, 0)), P, S)
    for x, z, a, b, L in ((.23, .06, -.65, .15, .56), (-.24, .14, .75, -.25, .60), (.24, -.44, -.80, -.3, .50), (-.25, -.66, .70, -.5, .58), (-.22, -.24, 1.0, .35, .46)): P = on(x, z); plant(arrow(L).map(rot((0, 0, 1), a) @ rot((1, 0, 0), b), P - rot((0, 0, 1), a) @ A(0, .08, 0)), P)
    for x, z, hh, r_ in ((.17, .10, .10, .024), (.22, .04, .06, .022), (-.04, -.10, .11, .025), (-.03, -.18, .07, .023), (.02, -.36, .09, .024), (.08, -.68, .10, .024), (.12, -.74, .06, .022), (-.18, -.62, .08, .023)): P = on(x, z); plant(candle(hh, r_).map(None, P - A(0, .008, 0)), P)
    r_, nn = strew(gp, 260, 4, lambda m: (m[:, 1] > 2.0) * 1.); M.add(locks(r_ - nn * .004, nn + g.normal(size=r_.shape) * .35 + A(0, .4, 0), g.uniform(.06, .15, 260), .0085, .3, 3, 3, (0, -.4, -.2), .4, .1, 5, col=hexc('6d8040'), tipcol=hexc('b3b46c'), vary=.3, stuff=HAIR), Q.TR, eps=.06, soft=0)
    r_, nn = strew(gp, 46, 9, lambda m: (m[:, 1] > 1.98) * 1.)
    for i in range(46): q0 = r_[i] + nn[i] * .05; plant(join([_orb(q0, .011, 6, (1, .7, 1), stuff=BONE, col=hexc('f4efdc')), tube([r_[i], q0], .004, 3, n=2, stuff=CLOTH, col=hexc('5f7a38'))]), r_[i])       # small white flowers
    # roots of the graveyard grip the ribs
    for e in (1, -1):
        for i, (z0, z1, low_, rr) in enumerate(((.30, .42, 1.42, .030), (.10, .02, 1.36, .036), (-.12, -.20, 1.46, .030), (-.34, -.22, 1.44, .034), (-.62, -.80, 1.50, .036), (-.86, -.98, 1.62, .028))):
            n_ = 22; t = np.linspace(0, 1, n_); y = 2.03 + (low_ - 2.03) * t; z = z0 + (z1 - z0) * t + .035 * np.sin(t * 9 + i * 2 + e) + .02 * np.sin(t * 17 + i); q = body.hit(np.stack([np.full(n_, e * .9), y, z], 1), A(-e, 0, 0), rr * .15, 1.2); q = q[np.abs(q[:, 0]) > .10]; n2 = len(q); follow(M.add(tube(q, np.linspace(rr, rr * .28, n2) * (1 + .15 * np.sin(np.arange(n2) * 1.9)), 7, stuff=WOOD, col=hexc('5d4833')), Q.TR + ['scapL', 'scapR'], eps=.05, soft=0), p)
            for s0, dz in ((.35, .16), (.62, -.15)):
                k = int(s0 * (n2 - 1)); m_ = 9; tt = np.linspace(0, 1, m_); y = q[k, 1] - .26 * tt; zz = q[k, 2] + dz * tt ** .8; b_ = body.hit(np.stack([np.full(m_, e * .9), y, zz], 1), A(-e, 0, 0), .004, 1.2); follow(M.add(tube(b_, np.linspace(rr * .55, rr * .12, m_), 5, stuff=WOOD, col=hexc('5d4833')), Q.TR + ['scapL', 'scapR'], eps=.05, soft=0), p)
    # ---- mane, beard and the hair along its belly
    AL = Q.TR + ['neck2', 'scapL', 'scapR']; back_ = lambda x: np.stack([x[:, 0] * 1.4, np.full(len(x), -1.), -.55 + 0 * x[:, 0]], 1); gap = lambda m: np.where(m[:, 2] > .5, smooth(.07, .13, np.abs(m[:, 0])), 1.)
    mane = follow(pelt(M, p, 760, .34, .0185, back_, AL, 2, seed=5, where=lambda m: smooth(.42, .66, m[:, 2] + (m[:, 1] - 1.9) * .30) * smooth(1.42, 1.62, m[:, 1]) * gap(m), lift=.24, tip=(1.75, 1.68, 1.55), droop=.55, segs=6, sides=4, wild=.13, size=lambda x: .60 + .40 * smooth(2.5, 1.9, x[:, 1])), p, 35)
    follow(pelt(M, p, 130, .30, .017, (0, .2, -1), ['neck', 'neck2', 'chest'], 2, seed=8, where=lambda m: (np.abs(m[:, 0]) < .07) * (m[:, 1] > 2.12) * (m[:, 2] < 1.05) * (m[:, 1] - 2.0 > (m[:, 2] - .45) * .7) * 1., lift=.75, droop=.4, tip=(1.7, 1.6, 1.5), sides=4, segs=5), p, 30); follow(pelt(M, p, 330, .13, .013, (0, -.35, -1), Q.TR + ['thighL', 'thighR'], 1, seed=12, where=lambda m: smooth(1.62, 1.44, m[:, 1]) * (m[:, 1] > 1.2) * (m[:, 2] < .5) * (np.abs(m[:, 0]) < .26) + .5 * (m[:, 2] < -.85) * (m[:, 1] > 1.5), lift=.30, droop=.5, tip=(1.1, 1.08, 1.02), sides=3, segs=4), p, 20)
    follow(pelt(M, skull_, 150, .11, .0085, lambda x: np.stack([np.sign(x[:, 0]) * .6, -.8 + 0 * x[:, 0], -.6 + 0 * x[:, 0]], 1), ['head', 'neck2'], 1, seed=9, where=lambda m: (m[:, 2] < 1.24) * (m[:, 1] < 2.86) * 1., lift=.2, tip=(1.1, 1.1, 1.1), sides=3, segs=3), skull_, 16); bd = g.normal(size=(34, 3)) * A(.018, .012, .03) + A(0, 2.40, 1.46); beard = M.add(locks(bd, np.tile(A(0, -1, -.1), (34, 1)) + g.normal(size=(34, 3)) * .15, g.uniform(.12, .24, 34), .009, .5, 5, 4, (0, -1, -.1), .4, .08, 4, slot=2, tipcol=(1.8, 1.7, 1.6), stuff=HAIR), 'jaw', soft=0)
    swing = []
    for i, L in enumerate([[(e * x, y, z) for x, y, z in l] for e in (1, -1) for l in (((.17, 2.02, .92), (.22, 1.74, 1.02), (.23, 1.46, 1.04), (.22, 1.22, 1.02)), ((.24, 2.10, .58), (.34, 1.80, .62), (.38, 1.52, .64), (.38, 1.28, .62)))]): swing.append((sk.chain('bom%d_' % i, 'chest', L, .04, kind='hair', stiff=7., drag=.66, grav=.8), L))
    loosen(sk, M, mane, swing, 6, 4, .34); rl = [(0, 2.40, 1.46), (0, 2.31, 1.455), (0, 2.21, 1.445)]; loosen(sk, M, beard, [(sk.chain('rau', 'jaw', rl, .02, kind='hair', stiff=1.2, drag=.35, grav=.8), rl)], 5, 4, .9, 1.)
    # ---- Elen's stitches, and the iron hand that holds them shut from within
    red = hexc(RED); ys = np.arange(1.32, 2.30, .078); hw = lambda y: .034 + .105 * np.sqrt(np.maximum(1 - ((y - 1.74) / .335) ** 2, 0)); fr = lambda x, y, lift=.004: body.hit(A(x, y, 1.6)[None], A(0, 0, -1), lift, 1.6)[0]
    for i, y in enumerate(ys[:-1]):
        if rage and 3 <= i <= 8: continue      # her thread has snapped where the fire comes out
        for e in (1, -1): a, b = fr(e * hw(y), y), fr(-e * hw(ys[i + 1]), ys[i + 1]); mid = (a + b) / 2 + A(0, 0, .016 + .3 * max(hw(y) - .05, 0)); M.add(tube(curve([a, mid, b], 9), .0095, 5, stuff=CLOTH, col=red), ['chest', 'neck'], eps=.06, soft=0); M.add(_orb(a, .017, 6, (1, 1, .8), stuff=CLOTH, col=red * .8), ['chest', 'neck'], eps=.06, soft=0)
    for y0, y1 in ((1.26, 1.42), (2.06, 2.34)): M.add(tube(np.stack([fr(0, y, .001) for y in np.linspace(y0, y1, 7)]), .009, 5, stuff=SKIN, col=hexc('4a1a1c')), ['chest', 'neck'], eps=.06, soft=0)
    for i in range(4):
        y = 1.70 - .044 * i; b = fr(.112, y, .016); a = A(.015, y + .02, b[2] - .075); d_ = fr(.165, y - .018, .012); P = curve([a, A(.075, y + .012, b[2] + .008), b, d_], 12); M.add(tube(P, spread([.017, .019, .018, .013], 12), 7, stuff=METAL, slot=3, col=(.62, .64, .68)), 'chest', soft=0); [M.add(tube(P[k:k + 2] + (P[k + 1] - P[k]) * .1, .0225, 8, stuff=METAL, slot=3, col=(.8, .8, .82), edge=.4), 'chest', soft=0) for k in (4, 7, 9)]
    # ---- red thread from antler to antler, the soldier's badge in the middle, and what the dead were given
    bc = A(0, 3.30, 1.06); L_, R_ = ant[1][2], ant[-1][2]; I_ = lambda Bm, s: Bm[int(s * 59)]
    for a, b, sg in ((I_(L_, .22), bc + A(.10, -.05, 0), .02), (I_(L_, .42), bc + A(.12, .03, 0), .03), (I_(L_, .60) + A(0, .10, .10), bc + A(.08, .10, 0), .05), (I_(R_, .24), bc + A(-.10, -.05, 0), .02), (I_(R_, .45), bc + A(-.12, .03, 0), .03), (I_(R_, .62) + A(0, .10, .10), bc + A(-.08, .10, 0), .05), (I_(L_, .33), I_(R_, .36), .07), (I_(L_, .52), I_(R_, .55), .16)): q = cord(a, b, .0105, RED, 12, sg); k = np.clip((q.v - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); W = np.zeros((len(q.v), len(sk.names))); W[:, sk.i('gacL' if a[0] > 0 else 'gacR')] = 1 - k; W[:, sk.i('gacR' if b[0] < -.5 else 'head')] += k; M.add(q, w=W)
    for Bm in (L_, R_):       # wound round the beams
        for s0 in (.24, .44): i = int(s0 * 59); d = unit(Bm[i + 1] - Bm[i]); F = frame(d); w = np.linspace(0, 5 * TAU, 60); M.add(tube(Bm[i] + F[:, 0] * (np.cos(w) * .066)[:, None] + F[:, 1] * (np.sin(w) * .066)[:, None] + d * (np.linspace(-.045, .045, 60))[:, None], .0085, 4, stuff=CLOTH, col=red), 'gacL' if Bm is L_ else 'gacR', soft=0)
    cr = [(-.060, -.030), (-.075, .045), (-.034, .012), (0, .062), (.034, .012), (.075, .045), (.060, -.030)]; bg = join([lathe([(0, .016), (.095, .016), (.112, .026), (.128, .022), (.134, .004), (.128, -.010), (0, -.012)], 28, edge=.2, stuff=METAL, slot=3, col=(1.05, 1.05, 1.05)).map(rot((1, 0, 0), PI / 2)), slab(cr, .018, .005, (0, .0, .022), stuff=METAL, slot=3, col=(1.4, 1.4, 1.4))] + [_orb((np.sin(w) * .112, np.cos(w) * .112, .026), .009, 6, (1, 1, 1), stuff=METAL, slot=3) for w in np.arange(10) / 10 * TAU]); M.add(bg.map(rot((1, 0, 0), -.25), bc), 'head', soft=0)
    HANG = []; lk = lambda sz=.030, wr=.0065: (lambda a, b: links([a, b], sz, wr, col=(.6, .58, .54))); thr = lambda a, b: (cord(a, b, .0085, RED, 4), 0)
    for nm, P, dr, th, ck, n_ in (('lampA', I_(L_, .66) + A(.02, -.06, .06), .20, lamp(1.05), lk(), 2), ('lampB', I_(R_, .80) + A(0, -.06, .10), .15, lamp(.78), lk(), 1), ('bellA', I_(R_, .55) + A(0, -.05, .02), .16, bell(.95, 3, (1.1, 1.05, 1.)), lk(), 1), ('bellB', I_(R_, .40) + A(0, -.05, .03), .10, bell(.70, 3, (1.1, 1.05, 1.)), thr, 1)): HANG.append(hung(sk, M, nm, 'gacL' if P[0] > 0 else 'gacR', P, dr, th, n_, ck, spring=dict(stiff=11., drag=.62, grav=5.))[0])
    for i, (B_, s_, dr) in enumerate(((L_, .36, .17), (L_, .88, .22), (R_, .92, .20), (L_, .50, .12))): tag = slab([(-.034, 0), (-.034, -.12), (0, -.145), (.034, -.12), (.034, 0), (0, .02)], .014, .004, stuff=WOOD, col=hexc('b89a6c')).map(rot((0, 1, 0), i * .9)); HANG.append(hung(sk, M, 'ten%d_' % i, 'gacL' if B_ is L_ else 'gacR', B_[int(s_ * 59)] + A(0, -.05, 0), dr, tag, 1, thr, spring=dict(stiff=11., drag=.62, grav=5.))[0])     # wooden name tags, all blank
    for i, (B_, s_, L) in enumerate(((L_, .98, .62), (L_, .30, .46), (R_, .70, .66), (R_, .20, .42))): P = B_[int(s_ * 59)] + A(0, -.03, 0); ribbon(sk, M, 'day%d_' % i, 'gacL' if B_ is L_ else 'gacR', [P + A(0, -L / 3 * k, -.03 * k) for k in range(4)], .030, .006, red, 0, side=(1, 0, .5 * (-1) ** i), tatter=.10, seed=i, n=12, cols=3, spring=dict(stiff=9., drag=.70, grav=5.)); HANG.append('day%d_1' % i)
    # ---- the shroud it was buried in trails behind it
    ln = [[(x * .27, 1.99 + .10 * (1 - x * x), -.80), (x * .31, 1.86 + .10 * (1 - x * x), -1.08), (x * .33, 1.66 + .05 * (1 - x * x), -1.34), (x * .35, 1.36, -1.56), (x * .37, 1.04, -1.72)] for x in (1., 0., -1.)]; sh, G, _ = drape(sk, M, 'lien', 'hips', ln, 24, 33, .010, .030, 3.2, .30, slot=4, seed=2, spring=dict(stiff=15., drag=.80, grav=5.)); e_ = smooth(.62, .66, sh.T) * smooth(.80, .76, sh.T); sh.col = sh.col * (1.02 - .45 * smooth(.6, 1., sh.T) * fbm(sh.v, 5.))[:, None]; sh.col = sh.col * (1 - e_[:, None] * .0)
    sk.shield('root', (0, -30, -1), (0, -30, 1), 30.08)      # the ground: shroud and mane lie on it when he has fallen
    sk.shield('chest', (0, 1.98, .50), (0, 1.55, .52), .30); sk.shield('hips', (0, 1.80, -.62), (0, 1.84, -.86), .33); [sk.shield('thigh' + S, J['thigh'] * A(e, 1, 1), J['shin'] * A(e, 1, 1), .17) for S, e in (('L', 1), ('R', -1))]; [sk.shield('shin' + S, J['shin'] * A(e, 1, 1), J['hock'] * A(e, 1, 1), .10) for S, e in (('L', 1), ('R', -1))]; [sk.shield('hock' + S, J['hock'] * A(e, 1, 1), J['hpaw'] * A(e, 1, 1), .07) for S, e in (('L', 1), ('R', -1))]
    # ---- thorns that sleep under the skin and wake for the first spell
    GAI = []; spots = [(.13, 2.10, .30, .34, .90, .22, .90), (.27, 1.90, .16, 1., .55, .15, .60), (.15, 2.10, .04, .42, .88, .06, .84), (.27, 1.88, -.16, 1., .60, -.05, .60), (.14, 2.10, -.30, .40, .90, -.10, .86), (.26, 1.90, -.46, 1., .65, -.20, .58), (.12, 2.08, -.66, .36, .88, -.26, .80), (.13, 2.04, -.92, .45, .72, -.62, .62)]
    for i, (P, n_, L, inner) in enumerate([(A(e * x, y, z), unit(A(e * nx, ny, nz)), L, j < 4) for j, (x, y, z, nx, ny, nz, L) in enumerate(spots) for e in (1, -1)]):
        for L in L * (np.linspace(1, .5, 11) if not rage else A(1.5)[:1]):      # asleep it must lie wholly inside the body: the longest that fits
            F = frame(n_); q = join([spike(P - n_ * (L + .05), n_, L, .052, (0, 1, 0), .20, 12, 8, stuff=WOOD, slot=0, col=hexc('54402e'))] + [spike(P - n_ * (L * (1 - s_)), n_ + (F[:, 0] * np.cos(w) + F[:, 1] * np.sin(w)) * .85, L * .30, .022, (0, 1, 0), .1, 6, 5, stuff=WOOD, slot=0, col=hexc('6a4e34')) for s_, w in ((.30, i * 1.3), (.46, i * 1.3 + 2.2), (.62, i * 1.3 + 4.1))])
            if rage or body.at(q.v[(q.v - P) @ n_ < -.12]).max() < -.012: break
        b = sk.add('gai%d' % i, 'chest' if P[2] > .2 else 'spine2' if P[2] > -.1 else 'spine' if P[2] > -.5 else 'hips', P - n_ * L); GAI.append((b, n_ * (L + .05), inner)); d_ = (q.v - (P - n_ * (L + .05))) @ n_ / L; k = smooth(.50, .95, d_)[:, None]; q.col = q.col * (1 - k) + JADE * .95 * k; q.glow = .45 * smooth(.55, 1., d_); q.clear = .85; pad(sk, M); M.add(q, b, soft=0)
    if os.environ.get('RAYS'): print('  thorns', [round(float(np.linalg.norm(d)), 2) for _, d, _ in GAI])
    LUA = []
    if rage:      # green fire: every tongue on a bone of its own, so that it always stands up, whatever the horn does
        def lua(b0, at, n, h, w, spread_, seed, own=True, up_=(0, 1, 0)):
            q = np.random.default_rng(seed); b = sk.add('lua%d' % len(LUA), b0, at); pad(sk, M); d = np.tile(A(*up_), (n, 1)) + q.normal(size=(n, 3)) * .22; r0 = A(*at) + q.normal(size=(n, 3)) * A(*spread_); z = locks(r0, d, h * q.uniform(.45, 1.25, n), w * q.uniform(.8, 1.3, n), .75, 9, 7, up_, .8, .45, seed + 1, stuff=GLOW, slot=0, vary=.10); u = np.tile(np.repeat(np.linspace(0, 1, 10), 8), n); hot = (smooth(.04, .16, u) * smooth(.36, .18, u))[:, None]; z.col = hexc('8ff5b8') * hot * .7 + (hexc('0b8f47') * (1 - u[:, None]) + hexc('0a4f3a') * u[:, None]) * (1 - .7 * hot); z.glow = .46 - .22 * u; W = np.zeros((len(z.v), len(sk.names) + 1))
            if h > .4 and own: b2 = sk.add('lua%db' % len(LUA), b, A(*at) + unit(A(*up_)) * h * .42); pad(sk, M); k_ = smooth(.25, .75, u); W[:, sk.i(b2)] = k_; W[:, sk.i(b)] = 1 - k_; M.add(z, w=W); LUA.append((b, own, seed * 1.7)); LUA.append((b2, False, seed * 2.9 + 1))
            else: M.add(z, b, soft=0); LUA.append((b, own, seed * 1.7))
        k = 0
        for e, S in ((1, 'L'), (-1, 'R')):
            _, tips, B = ant[e]
            for i, (q, d, br) in enumerate(tips):
                if i > 2: k += 1; lua('gac' + S, q - d * .10, 2, (.62, .40, .74, .50)[k % 4] if not br else .26, .024, (.014, .03, .014), 100 + k)      # tall at the ends of the tines, none over the brow
            for s0, h in ((.42, .16), (.56, .22), (.70, .20), (.84, .26), (.96, .20)): k += 1; lua('gac' + S, B[int(s0 * 59)], 4, h, .022, (.10, .03, .10), 100 + k)      # low licks along the beam
        for b0, P, h in (('neck', (0, 2.34, .58), .30), ('neck', (0, 2.20, .42), .38), ('chest', (0, 2.16, .20), .42)): k += 1; lua(b0, P, 4, h, .030, (.04, .05, .08), 100 + k)      # and down the nape
        lua('chest', (0, 1.66, .84), 5, .30, .028, (.03, .13, .02), 190, True, (0, .75, .65))      # out of the open breast
    return motion(Q, M, sk, J, HANG, GAI, BIA, name, rage, LUA)


@boss
def trum_01(): return stag('trum_01')


@boss
def trum_01_2(): return stag('trum_01_2', True)




def row(y=0., z=0., pitch=0., bend=0., side=0., neck=.05, head=0., turn=0., jaw=0., LF=(0, 0, .03, 0), RF=(0, 0, -.03, 0), LH=(0, 0, .04, 0), RH=(0, 0, -.05, 0), x=0., roll=0., gac=0., gai=0., wide=0., veil=.5):
    """One pose of the stag. LF.. feet: x, y, z, pitch. gac: antlers open (+) or close (-); gai: how far the first thorns have grown, wide: the outer ones; veil: how much the shroud hangs down by itself."""
    return (y, z, pitch, bend, side, neck, head, turn, jaw, *LF, *RF, *LH, *RH, x, roll, gac, gai, wide, veil)


def motion(Q, M, sk, J, HANG, GAI, BIA, name='trum_01', rage=False, LUA=()):
    """How it moves: slow and stately like a deer of the old woods, terrible when it rises."""
    C = Clips(sk); spin = {'f': None}
    HALO = [-20, -63, -106, 20, 63, 106, 0]      # enraged: where each stone hangs in the wheel of graves behind him, degrees from the top

    def wheel(p, t):
        """The stones have left his back and hang in a half wheel behind him; in the great spells the wheel turns."""
        h = p.glob('hips')[1]; fwd = p.glob('hips')[0] @ A(0, 0, 1); turn_, out = spin['f'](t) if spin['f'] else (0., 0.)
        for i, (b, P, S, V) in enumerate(BIA):
            a = np.radians(HALO[i]) + .07 * wave(t, 1, i * .13) + turn_; r = (1.62 if i < 6 else 1.95) + out + .05 * wave(t, 1, .3 + i * .21); c = np.cos(a)
            o = A(h[0] + r * 1.12 * np.sin(a), h[1] + .42 + r * c, h[2] - .32 - .62 * max(fwd[1], 0) - .42 * (1 - c)); G = rot((0, 0, 1), -a) @ rot((1, 0, 0), .10 * wave(t, 1, i * .37) - .10) @ S.T
            if i == 6: G = rot((0, 0, 1), -a) @ rot((0, 0, 1), PI) @ S.T      # the sword hangs over him, point down
            R, u = p.up(b); p.R[b] = R.T @ G; p.t[b] = R.T @ (o - u) - sk.off(b)

    def loose(p, t, gac=0., gai=0., wide=0., veil=.5, n=1):
        """Everything small: ears, antlers, thorns, what hangs."""
        for S, e in (('L', 1), ('R', -1)): p.turn('gac' + S, 0, 0, -e * gac)
        if rage: gai, wide, gac = .62 + .38 * min(gai, 1.), .62 + .38 * min(wide, 1.), gac + .04; wheel(p, t)      # its thorns never sleep again
        for i, (b, own, ph) in enumerate(LUA):
            if own: p.face(b, rot((0, 0, 1), .10 * wave(t, 2, ph)) @ rot((1, 0, 0), -.10 + .09 * wave(t, 1, ph * 1.3)))
            else: p.turn(b, .16 * wave(t, 3, ph), 0, .22 * wave(t, 2, ph * 1.3))      # the upper half of a tongue licks about
        for b, d, inner in GAI: p.move(b, *(d * (gai if inner else wide)))
        for i in range(3): R = p.up('lien%d_1' % i)[0]; q = Rotation.from_matrix(R).as_rotvec(); p.face('lien%d_1' % i, Rotation.from_rotvec(q * (1 - veil)).as_matrix())
        return upright(p, HANG)

    def pose(v, t):
        if rage and spin['f']: v = v.copy(); v[5] *= .70 if v[5] > 0 else 1; v[6] *= .35 if v[6] > 0 else 1      # in the great spells the burning crown stays off his face
        p = Pose(sk); Q.body(p, v[0], v[1], v[2], v[3], v[4], v[26], v[5], v[6], v[7], v[8], v[25])
        for i, S in enumerate('LR'): Q.fleg(p, S, *v[9 + 4 * i:13 + 4 * i]); Q.hleg(p, S, *v[17 + 4 * i:21 + 4 * i])
        return loose(p, t, *v[27:31])

    def play_(name, secs, keys, marks=None, more=None):
        """keys: (second, pose). The curve through them has no corners, so nothing starts or stops with a jerk."""
        T = [k / secs for k, _ in keys]; R_ = [r for _, r in keys]
        def fn(t):
            p = pose(kf(t, T, R_), t)
            if more: more(p, t)
            return p
        C.bake(name, fn, secs, False, marks=marks)
    ears = lambda p, t: (p.turn('earL', .10 - .30 * pulse(t, .30, .34, .40, .46), 0, .15 * pulse(t, .30, .34, .40, .46)), p.turn('earR', .10 - .35 * pulse(t, .62, .66, .70, .78), 0, 0))

    def idle(t):      # it breathes, looks about, listens
        b = wave(t); s_ = wave(t, 1, .15); p = Pose(sk); Q.body(p, -.012 + .008 * b, 0, .006 * b, .014 * b, .02 * s_, .008 * s_, .06 + .03 * b, .03 - .03 * b, .22 * s_ + .08 * wave(t, 2, .3), .03 + .04 * b, .012 * s_); Q.stand(p, ((0, .03), (0, -.03)), ((0, .04), (0, -.05))); ears(p, t); return loose(p, t, .010 * b)
    C.bake('idle', idle, 4.0)
    st, du, sp = 1.36, .64, 1.8
    C.bake('walk', lambda t: (lambda p: (ears(p, t), loose(p, t, veil=.4))[1])(Q.go(t, st, .20, du, (0., .22, .50, .72), .55, .022, neck=.06, nod=.07)), st / du / sp)
    sq = 5.6; dr = 11 / 36; sr = sq * 11 / 30      # a round of 36 pictures; every hoof lands and leaves exactly on one of them
    C.bake('run', lambda t: loose(Q.go(t, sr, .42, dr, (0., 16 / 36, 4 / 36, 21 / 36), 1.0, .11, 1., .16, .08, bend=.24, pitch=.13, low=-.06), t, veil=.15), 1.2); sk.meta['speed'] = dict(walk=sp, run=sq)
    A0 = row()
    # ---- spell 1, Rung Gai Thuc Giac: it rises, comes down with both fore hooves and the thorns wake; a second stamp sends out the two outer rows
    up1 = row(-.34, -.10, -.92, -.10, 0, -.45, -.30, 0, .7, (.04, 1.52, .16, 1.25), (.02, 1.30, .30, 1.45), (.05, 0, .24, 0), (.05, 0, .16, 0), gac=.05, gai=.10, veil=.7)
    play_('attack1', 2.4, [(0, A0),
        (.32, row(-.20, -.16, .05, .20, 0, .45, .35, 0, .1, (.02, 0, .04, 0), (.02, 0, -.02, 0), (.03, 0, .10, 0), (.03, 0, .03, 0), gac=-.03)),      # sinks on its haunches, chin to the breast
        (.70, up1), (.88, row(-.30, -.06, -.96, -.14, 0, -.62, -.38, 0, 1., (.04, 1.66, .20, 1.10), (.02, 1.52, .34, 1.20), (.05, 0, .24, 0), (.05, 0, .16, 0), gac=.07, gai=.16, veil=.7)),
        (1.05, row(-.16, .10, .10, .10, 0, .55, .25, 0, .5, (.05, 0, .30, 0), (.05, 0, .26, 0), (.04, 0, .10, .10), (.04, 0, .02, .10), gac=-.04, gai=.55, veil=.3)),
        (1.14, row(-.27, .12, .16, .20, 0, .80, .35, 0, .2, (.05, 0, .30, 0), (.05, 0, .26, 0), (.04, 0, .10, .10), (.04, 0, .02, .10), gac=-.05, gai=1., wide=.15, veil=.4)),
        (1.28, row(-.12, .04, -.12, 0, .10, .10, -.05, .30, .4, (.05, 0, .30, 0), (.08, .52, .40, .9), (.04, 0, .10, 0), (.04, 0, .02, 0), gac=.03, gai=.96, wide=.30, veil=.6)),
        (1.42, row(-.24, .14, .14, .14, -.08, .62, .15, -.42, .7, (.05, 0, .30, 0), (.10, 0, .42, 0), (.04, 0, .10, .10), (.04, 0, .02, .10), gac=-.05, gai=.92, wide=.85, veil=.4)),
        (1.54, row(-.28, .14, .16, .18, -.10, .72, .20, -.55, .3, (.05, 0, .30, 0), (.10, 0, .42, 0), (.04, 0, .10, .10), (.04, 0, .02, .10), gac=-.04, gai=.85, wide=1., veil=.5)),
        (1.95, row(-.10, .04, .03, .06, -.03, .25, .05, -.15, .1, (.02, .0, .14, 0), (.03, .02, .12, .1), (.02, 0, .07, 0), (.02, 0, -.02, 0), gai=.30, wide=.36)), (2.4, A0)], dict(strike=1.05, strike2=1.42))
    # ---- spell 2, Gac Xe Trang: it gathers itself, leaps, brings both antlers down like a gate, and tears them up out of the ground
    play_('attack2', 2.6, [(0, A0),
        (.21, row(-.16, -.14, .04, .14, .06, .55, .30, .35, .1, (.02, 0, .04, 0), (.03, .16, .06, .5), (.03, 0, .06, 0), (.03, 0, -.02, 0))),      # paws the ground, takes aim
        (.43, row(-.48, -.22, -.10, .30, 0, .80, .30, 0, .1, (.05, 0, .06, 0), (.05, 0, .02, 0), (.06, 0, .12, 0), (.06, 0, .06, 0), gac=.06, veil=.6)),      # deep on all four legs
        (.58, row(-.14, -.04, -.36, .06, 0, .20, .05, 0, .3, (.05, .34, .18, .8), (.05, .22, .22, .8), (.06, 0, .12, .12), (.06, 0, .06, .12), gac=.08, veil=.5)),
        (.69, row(.44, .26, -.46, -.18, 0, -.20, -.15, 0, .7, (.05, 1.00, .40, 1.2), (.05, .86, .50, 1.3), (.05, .16, .14, .9), (.05, .13, .07, .9), gac=.10, veil=.3)),
        (.80, row(1.02, .58, -.34, -.10, 0, -.55, -.35, 0, 1., (.05, 1.36, .84, 1.5), (.05, 1.20, .94, 1.6), (.05, .80, .30, 1.4), (.05, .72, .22, 1.4), gac=.12, veil=.2)),      # high, the antlers against the moon
        (.92, row(.66, .82, -.06, .04, 0, .10, -.05, 0, 1., (.10, .86, 1.14, .9), (.10, .76, 1.06, .9), (.08, .66, .34, 1.), (.08, .60, .22, 1.), gac=.10, veil=.15)), (1.05, row(-.34, 1.00, .22, .20, 0, 1.46, .56, 0, .4, (.16, 0, 1.36, 0), (.16, 0, 1.24, 0), (.10, 0, .36, .25), (.10, 0, .22, .25), gac=-.06, veil=.2)), (1.18, row(-.66, 1.04, .32, .26, 0, 1.52, .62, 0, .2, (.16, 0, 1.36, 0), (.16, 0, 1.24, 0), (.10, 0, .36, .30), (.10, 0, .22, .30), gac=-.12, veil=.4)),
        (1.36, row(-.56, .98, .28, .24, -.10, 1.46, .58, .20, .2, (.16, 0, 1.36, 0), (.16, 0, 1.24, 0), (.10, 0, .36, .2), (.10, 0, .22, .2), gac=-.10, veil=.5)),
        (1.59, row(-.18, 1.00, -.16, -.06, .06, .30, -.30, -.10, 1., (.14, 0, 1.36, 0), (.14, 0, 1.24, 0), (.10, 0, .36, .1), (.10, 0, .22, .1), gac=.12, gai=.8, wide=.7, veil=.6)),      # tears them free: the ring of thorns stands up
        (1.74, row(-.06, .92, -.24, -.12, .08, -.45, -.50, -.10, .8, (.12, 0, 1.30, 0), (.12, 0, 1.18, 0), (.10, 0, .36, .05), (.10, 0, .22, .05), gac=.08, gai=.9, wide=.9, veil=.6)),
        (1.98, row(-.12, .66, -.04, .04, .02, -.05, -.10, 0, .2, (.06, .22, .86, .5), (.08, 0, 1.06, 0), (.08, 0, .36, 0), (.05, .16, .12, .4), gai=.5, wide=.5)),
        (2.24, row(-.08, .22, 0, .02, 0, .10, 0, 0, .1, (.02, 0, .14, 0), (.03, .20, .34, .5), (.03, .14, .20, .4), (.02, 0, .0, 0), gai=.12, wide=.12)), (2.6, A0)], dict(strike=1.05, strike2=1.59))
    # ---- it calls the dead of Camlann
    shake = lambda p, t: (p.turn('neck2', 0, .10 * wave(t, 9) * pulse(t, .30, .42, .66, .80), 0), p.turn('head', 0, 0, .10 * wave(t, 9, .12) * pulse(t, .30, .42, .66, .80)))
    play_('howl', 2.8, [(0, A0), (.40, row(-.16, -.10, .06, .16, 0, .65, .40, 0, .1, (.02, 0, .04, 0), (.03, .12, .02, .4))), (.85, row(-.08, -.06, -.16, -.12, 0, -.68, -.52, 0, 1.2, (.03, 0, .06, 0), (.03, 0, .02, 0), gac=.12, gai=.5, wide=.5, veil=.7)), (1.80, row(-.10, -.07, -.18, -.14, 0, -.78, -.58, .10, 1.3, (.03, 0, .06, 0), (.03, 0, .02, 0), gac=.14, gai=.7, wide=.7, veil=.7)), (2.25, row(-.10, .02, .04, .08, 0, .35, .20, -.10, .3, (.03, 0, .06, 0), (.03, 0, .02, 0), gai=.2, wide=.2)), (2.8, A0)], more=shake)
    play_('hit', .6, [(0, A0), (.13, row(-.10, -.16, -.10, .12, .18, -.20, -.25, -.45, .8, (.02, 0, .03, 0), (.04, .10, -.02, .3), (.03, 0, .04, 0), (.03, 0, -.05, 0), roll=.05, gac=.05)), (.6, A0)])
    # ---- spell 3, the wood closes round you: antlers thrown wide, clapped shut over the ground; torn up out of the earth; and a great swing that shuts the wood round another place
    F = lambda f=.03, h=.04, w=.03: ((w, 0, f, 0), (w, 0, f - .06, 0), (w, 0, h, 0), (w, 0, h - .09, 0))
    if rage: spin['f'] = lambda t: (TAU / 3 * (smooth(.80, 1.16, t * 4.7) + smooth(1.95, 2.31, t * 4.7) + smooth(3.26, 3.66, t * 4.7)), .30 * sum(pulse(t * 4.7, q - .15, q, q + .10, q + .50) for q in (1.05, 2.20, 3.55)))
    play_('great3', 4.7, [(0, A0),
        (.34, row(-.22, -.14, .10, .22, .06, .80, .40, .30, .1, *F(.03, .10), gac=-.06, veil=.6)),
        (.72, row(-.12, -.12, -.40, -.06, 0, -.45, -.35, .05, .8, (.05, .52, .12, .9), (.04, .44, .16, 1.0), (.05, 0, .16, 0), (.05, 0, .08, 0), gac=.22, gai=.15, veil=.7)),
        (.88, row(-.09, -.08, -.46, -.10, 0, -.60, -.42, 0, 1., (.06, .62, .18, .8), (.05, .56, .22, .9), (.05, 0, .16, 0), (.05, 0, .08, 0), gac=.26, gai=.20, veil=.7)),
        (1.05, row(-.20, .08, .12, .14, 0, .72, .35, 0, .5, (.07, 0, .28, 0), (.07, 0, .22, 0), (.04, 0, .10, .05), (.04, 0, .02, .05), gac=-.16, gai=.60, wide=.2, veil=.3)),
        (1.16, row(-.32, .10, .17, .22, 0, 1.00, .46, 0, .2, (.07, 0, .28, 0), (.07, 0, .22, 0), (.04, 0, .10, .05), (.04, 0, .02, .05), gac=-.20, gai=.75, wide=.35, veil=.4)),
        (1.55, row(-.30, .06, .16, .22, -.06, 1.12, .50, -.18, .1, (.07, 0, .28, 0), (.07, 0, .22, 0), (.04, 0, .10, 0), (.04, 0, .02, 0), gac=-.12, gai=.50, wide=.30, veil=.5)),      # the antlers dig in
        (1.95, row(-.42, .10, .20, .30, .04, 1.30, .56, .14, .1, (.08, 0, .28, 0), (.08, 0, .22, 0), (.05, 0, .10, 0), (.05, 0, .02, 0), gac=-.08, gai=.35, wide=.2, veil=.5)),
        (2.20, row(-.06, .02, -.20, -.16, 0, -.30, -.40, 0, 1.2, (.07, 0, .28, 0), (.07, 0, .22, 0), (.05, 0, .10, 0), (.05, 0, .02, 0), gac=.22, gai=.95, wide=.9, veil=.7)),
        (2.34, row(-.03, -.02, -.24, -.20, 0, -.66, -.56, .05, 1.3, (.07, 0, .28, 0), (.07, 0, .22, 0), (.05, 0, .10, 0), (.05, 0, .02, 0), gac=.28, gai=1., wide=1., veil=.7)),
        (2.68, row(-.16, -.06, -.04, .04, .16, .05, -.10, .75, .5, (.05, 0, .26, 0), (.05, .10, .14, .4), (.05, 0, .10, 0), (.05, 0, .02, 0), gac=.12, gai=.6, wide=.6, veil=.6)),
        (2.90, row(-.24, -.14, -.08, .12, .16, .28, .10, .80, .3, (.04, 0, .24, 0), (.04, .06, .10, .3), (.05, 0, .16, 0), (.05, 0, .10, 0), gac=.12, gai=.4, wide=.4, veil=.6)),
        (3.22, row(-.30, -.10, -.88, -.10, .04, -.45, -.30, .25, .8, (.05, 1.44, .20, 1.2), (.03, 1.26, .34, 1.35), (.06, 0, .24, 0), (.06, 0, .16, 0), gac=.26, gai=.35, wide=.3, veil=.7)),
        (3.38, row(-.27, -.06, -.90, -.12, -.06, -.52, -.34, -.25, 1.1, (.05, 1.54, .24, 1.1), (.03, 1.42, .38, 1.2), (.06, 0, .24, 0), (.06, 0, .16, 0), gac=.30, gai=.40, wide=.4, veil=.7)),
        (3.55, row(-.17, .12, .10, .12, -.12, .62, .28, -.50, .6, (.05, 0, .36, 0), (.08, 0, .32, 0), (.05, 0, .12, .10), (.05, 0, .04, .10), gac=-.12, gai=.9, wide=.8, veil=.3)),
        (3.68, row(-.36, .16, .18, .24, -.14, .98, .42, -.62, .2, (.05, 0, .36, 0), (.08, 0, .32, 0), (.05, 0, .12, .10), (.05, 0, .04, .10), gac=-.20, gai=1., wide=1., veil=.4)),
        (3.95, row(-.30, .13, .14, .18, -.10, .80, .34, -.50, .1, (.05, 0, .36, 0), (.08, 0, .32, 0), (.05, 0, .12, .05), (.05, 0, .04, .05), gac=-.14, gai=.9, wide=.9, veil=.5)),
        (4.33, row(-.10, .05, .02, .05, -.03, .22, .05, -.15, .1, (.03, .10, .18, .3), (.05, 0, .20, 0), (.04, 0, .08, 0), (.04, 0, 0, 0), gai=.3, wide=.3)), (4.7, A0)], dict(strike=1.05, strike2=2.20, strike3=3.55))
    # ---- spell 4, the roots follow you: it treads them out of the ground, left and right and left, ever harder, then rises and brings both hooves down
    K = [(0, A0), (.40, row(-.18, -.10, .04, .16, -.05, .60, .30, .12, .1, *F(.02, .08), veil=.5))]; lay = lambda up, i: ((.05, .50 + .05 * i, .20, 1.0) if up else (.05, 0, .16, 0))
    for i in range(6):
        t0 = 1.05 + .5 * i; e = 1 if i % 2 == 0 else -1; k = .75 + .05 * i; L, R = (lay(e > 0, i), lay(e < 0, i)); Lh, Rh = ((.04, .10 if e < 0 else 0, .10, .2 if e < 0 else 0), (.04, .10 if e > 0 else 0, .02, .2 if e > 0 else 0)); dn = ((.05, 0, .16, 0), (.05, 0, .16, 0), (.04, 0, .10, 0), (.04, 0, .02, 0))
        K += [(t0 - .19, row(-.05, -.05, -.22 * k, -.06, -.10 * e, -.16 * k, -.16, -.30 * e, .5 * k, L, R, Lh, Rh, roll=.09 * e * k, x=-.07 * e, gac=.09 * k, gai=.20 + .06 * i, wide=.05 * i, veil=.6)),
              (t0, row(-.15 * k, .04, .07, .10, .07 * e, .34 * k, .16, .22 * e, .5 * k, *dn, roll=-.05 * e * k, x=.05 * e, gac=-.05, gai=.45 + .08 * i, wide=.10 + .10 * i, veil=.4)),
              (t0 + .08, row(-.24 * k, .05, .10, .16, .09 * e, .52 * k, .22, .28 * e, .2, *dn, roll=-.07 * e * k, x=.06 * e, gac=-.08, gai=.50 + .08 * i, wide=.15 + .10 * i, veil=.45))]
    K += [(3.80, row(-.32, -.14, .02, .24, 0, .60, .35, 0, .1, (.05, 0, .16, 0), (.05, 0, .14, 0), (.05, 0, .14, 0), (.05, 0, .06, 0), gac=-.04, gai=.5, wide=.4, veil=.6)),
        (4.08, row(-.32, -.10, -.90, -.10, 0, -.45, -.30, 0, .9, (.05, 1.50, .18, 1.2), (.03, 1.34, .30, 1.35), (.05, 0, .24, 0), (.05, 0, .16, 0), gac=.14, gai=.45, wide=.35, veil=.7)), (4.18, row(-.29, -.06, -.93, -.13, 0, -.58, -.36, 0, 1.1, (.05, 1.62, .22, 1.1), (.03, 1.50, .34, 1.2), (.05, 0, .24, 0), (.05, 0, .16, 0), gac=.18, gai=.5, wide=.4, veil=.7)),
        (4.32, row(-.18, .10, .12, .12, 0, .62, .28, 0, .6, (.07, 0, .32, 0), (.07, 0, .28, 0), (.05, 0, .10, .10), (.05, 0, .02, .10), gac=-.08, gai=.95, wide=.9, veil=.3)), (4.44, row(-.36, .14, .20, .26, 0, 1.00, .42, 0, .2, (.07, 0, .32, 0), (.07, 0, .28, 0), (.05, 0, .10, .10), (.05, 0, .02, .10), gac=-.12, gai=1., wide=1., veil=.4)),
        (4.72, row(-.30, .11, .15, .20, .03, .85, .36, .08, .1, (.07, 0, .32, 0), (.07, 0, .28, 0), (.05, 0, .10, .05), (.05, 0, .02, .05), gac=-.08, gai=.9, wide=.9, veil=.5)), (5.08, row(-.10, .04, .03, .06, .02, .24, .06, .05, .1, (.05, 0, .18, 0), (.03, .10, .14, .3), (.04, 0, .08, 0), (.04, 0, 0, 0), gai=.3, wide=.3)), (5.5, A0)]
    if rage: spin['f'] = lambda t: (TAU * smooth(3.60, 4.50, t * 5.5), -.26 * sum(pulse(t * 5.5, 1.05 + .5 * i - .16, 1.05 + .5 * i, 1.09 + .5 * i, 1.30 + .5 * i) for i in range(6)) + .35 * pulse(t * 5.5, 4.0, 4.34, 4.5, 5.0))
    play_('great4', 5.5, K, dict({'strike' + (str(i + 1) if i else ''): 1.05 + .5 * i for i in range(6)}, strike7=4.32))
    spin['f'] = None
    # ---- its first bar is empty: it goes down on its knees among its stones, and what sleeps under them pushes it up again
    kn = lambda y, pi, nk, hd, tn, jw, rl, a=1., **o: row(y, .06, pi, .10, .0, nk, hd, tn, jw, (.04, .02 + .04 * a, .03 - .47 * a, 1.55), (.04, .02 + .04 * a, .08 - .42 * a, 1.55), (.05, 0, .14, 0), (.05, 0, .06, 0), roll=rl, **o)      # on its knees, the shins folded back under it
    tremble = lambda p, t: (lambda a: (p.turn('spine2', 0, 0, .030 * wave(t, 26) * a), p.turn('neck2', 0, .05 * wave(t, 24, .1) * a, 0), [None if rage else p.turn(b, .05 * wave(t, 22, i * .17) * a, 0, .06 * wave(t, 25, i * .31) * a) for i, (b, *_) in enumerate(BIA)]))(pulse(t, .30, .42, .55, .66))
    play_('phase', 2.4, [(0, A0), (.22, row(-.12, -.12, -.10, .04, .12, -.20, -.25, .35, .9, (.03, 0, .03, 0), (.05, .16, .02, .5), (.04, 0, .05, 0), (.04, 0, -.03, 0), roll=.06, gac=.04, veil=.5)),
        (.56, kn(-.10, .50, .70, .20, .15, .5, .05, gac=-.03, veil=.3)), (.84, kn(-.27, .76, 1.05, .06, -.05, .1, -.02, gac=-.10, veil=.2)), (1.12, kn(-.30, .78, 1.12, .08, -.05, .1, .0, gac=-.12, gai=.12, veil=.2)),
        (1.24, kn(-.30, .74, 1.0, .10, -.03, .4, .0, gac=.02, gai=.95, wide=.90, veil=.3)),      # at the burst he is still down, in a cage of his own thorns: here the game changes the body
        (1.34, row(-.22, .04, .34, .04, 0, .62, -.05, 0, .9, (.06, .12, -.04, 1.3), (.06, .12, .02, 1.3), (.05, 0, .12, 0), (.05, 0, .04, 0), gac=.14, gai=1., wide=1., veil=.5)),
        (1.52, row(-.10, -.06, -.62, -.16, 0, -.62, -.52, 0, 1.3, (.06, .86, .22, 1.1), (.05, .76, .28, 1.2), (.05, 0, .18, 0), (.05, 0, .10, 0), gac=.26, gai=1., wide=1., veil=.7)), (1.70, row(-.10, -.05, -.64, -.16, 0, -.68, -.56, .05, 1.3, (.06, .90, .22, 1.1), (.05, .82, .28, 1.2), (.05, 0, .18, 0), (.05, 0, .10, 0), gac=.28, gai=1., wide=1., veil=.7)),
        (1.96, row(-.18, .04, .08, .12, 0, .45, .20, 0, .4, (.05, 0, .18, 0), (.05, 0, .12, 0), (.04, 0, .10, 0), (.04, 0, .02, 0), gac=-.05, gai=.7, wide=.7, veil=.4)), (2.4, A0)], more=tremble)
    # ---- its death: the fore legs give way, it will not lie down, then the haunches go and it falls on its right side; the stones slide off its back; the crown comes down last
    down = lambda y, rl, nk, hd, tn, jw, a=1., **o: row(y, .02, -.04, .02, .02, nk, hd, tn, jw, (.05 + .33 * a, .03, .10 + .42 * a, 1.45), (.05 - .52 * a, .03, .22 + .48 * a, 1.45), (.10 + .46 * a, .01, .40, -1.3 * a), (.10 - .55 * a, .01, .46, -1.3 * a), roll=rl, **o)
    KEY = [(0, A0), (.26, row(-.08, -.14, -.16, 0, .12, -.50, -.40, .30, 1.1, (.02, 0, .03, 0), (.04, .24, .05, .6), roll=.05, gac=.05)),
        (.60, kn(-.06, .52, .30, .05, .10, .7, .04, veil=.4)), (.74, kn(-.26, .78, .75, .10, .05, .4, .04, veil=.3)), (1.18, kn(-.22, .62, .05, -.30, -.12, .9, -.03, gac=.04, veil=.4)), (1.40, kn(-.24, .66, .15, -.15, -.05, .8, .02, veil=.4)),
        (1.86, down(-1.02, .36, .10, -.10, .05, .7, .7, veil=.3)), (2.06, down(-1.22, .66, .35, .05, .05, .4, 1., veil=.2)), (2.18, down(-1.20, .72, .45, .05, .05, .3, 1., veil=.2)), (2.32, down(-1.23, .78, .50, .0, .05, .3, 1., veil=.2)),
        (2.62, down(-1.23, .80, .85, -.15, .05, .3, 1., veil=.2)), (2.92, down(-1.23, .80, 1.44, -1.36, .05, .2, 1., veil=.2)), (3.04, down(-1.23, .80, 1.42, -1.36, .05, .3, 1., veil=.2)), (3.20, down(-1.23, .80, 1.44, -1.36, .05, .2, 1., veil=.2)), (4.0, down(-1.23, .80, 1.44, -1.36, .05, .15, 1., veil=.2))]
    slide = [(1.00, -1.02, .62, .5), (1.62, -.92, .02, -.4), (1.74, -1.70, -.34, .7), (1.70, -.92, -.66, -.3), (1.86, -1.74, -1.16, .2), (1.66, -.92, -1.34, -.5), (1.90, -2.02, -.75, 1.2)]      # when each begins to slip, where it comes to rest (x, z), which way its head then points
    if rage: slide = [(1.72, -1.02, .42, .5), (1.50, -1.55, -.42, -.4), (1.96, -1.35, -1.62, .7), (1.84, 1.10, -1.62, 2.6), (1.60, 1.62, -.30, -2.8), (2.10, 2.20, -1.25, 3.6), (2.24, -.45, -1.95, 1.2)]      # the wheel breaks: they fall out of the air where they hung
    SD = 4.0; at_ = lambda t: pose(kf(t / SD, [k / SD for k, _ in KEY], [r for _, r in KEY]), t / SD); held = {}

    def slip(b, P, t, a):
        """While it slips it stays on the back: over the edge of it, ever faster."""
        E = A(-.40, 1.84, P[2]); m = A(min(P[0], 0) * .4 - .19, 2.10, P[2]); k = a * a; q = P * (1 - k) ** 2 + m * 2 * k * (1 - k) + E * k * k; R, o = t.up(b); return o + R @ (q - sk.pos[sk.parent[sk.i(b)]]), R

    def fall(p, t):
        t *= SD; c = smooth(2.60, 2.95, t); p.turn('neck', .88 * c); p.turn('neck2', -.80 * c); p.turn('head', 0, 0, .36 * smooth(2.72, 3.06, t) - .06 * pulse(t, 3.06, 3.14, 3.16, 3.30))      # the neck lies stretched out, the chin on the ground
        for b in ('bom2_1', 'bom3_1'): p.turn(b, 0, 0, -1.05 * smooth(1.55, 2.05, t))      # the mane on the side he lies on is swept out from under him
        for b in HANG:      # what hangs from the horn that lies on the ground lies down too
            if sk.names[sk.parent[sk.i(b)]] == 'gacR' or b.startswith(('lampB', 'bellA', 'bellB', 'ten2', 'day2', 'day3')): p.face(b, rot((0, 0, 1), -(2.05 if b[:3] == 'day' else 1.85) * smooth(2.78, 3.10, t)))
        for i, (b, P, S, V) in enumerate(BIA):
            t0, X, Zz, yaw = slide[i]; t1 = t0 + (0 if rage else .46)
            if t <= t0: continue
            y_ = A(-np.cos(yaw), 0, np.sin(yaw)); G1 = np.stack([np.cross(y_, (0, 1, 0)), y_, A(0, 1, 0)], 1) @ S.T
            if t < t1: a = (t - t0) / .46; o, R = slip(b, P, p, a); G = R @ rot((0, 0, 1), .55 * a * a)
            else:
                if b not in held: q = at_(t1); o0, R0 = slip(b, P, q, 1.) if not rage else q.glob(b)[::-1]; held[b] = o0, R0 @ (rot((0, 0, 1), .55) if not rage else np.eye(3))
                o0, R0 = held[b]; dt = t - t1; T = np.sqrt(2 * max(o0[1] - .10, .02) / 9.8) + .02; x = min(dt / T, 1.); far = 1 - np.exp(-3.2 * max(dt - T, 0) / .25); o = o0 + (A(X, 0, Zz) - o0) * (.80 * x + .20 * far); o[1] = max(o0[1] - 4.9 * dt * dt, .02); r = Rotation.from_matrix(R0.T @ G1).as_rotvec(); G = R0 @ Rotation.from_rotvec(r * smooth(0, 1, min(dt / (T + .16), 1.))).as_matrix(); w = max(dt - T - .16, 0); G = G @ S @ rot((1, 0, 0), .10 * np.exp(-w * 9) * abs(np.sin(w * 16)) * (w > 0)) @ S.T
                o[1] += max(.004 - (V @ G.T)[:, 1].min() - o[1], -.3 if dt > T + .16 else 0)
            R, u = p.up(b); p.R[b] = R.T @ G; p.t[b] = R.T @ (o - u) - sk.off(b)
    play_('die', SD, KEY, more=fall)
    lights = [dict(bone='lampA2', off=[0, -.22, 0], col='ffb35a', range=3.2, power=.9), dict(bone='spine', off=[0, .55, -.1], col='ffb860', range=2.6, power=.6)]
    return finish(name, sk, M, C, ('c6c1b3', '463d36', 'b08c48', 'c9c0ae', '34cf92', 'd8ccb0') if not rage else ('b3b8ae', '1b1c1d', '8d7440', '8d8f86', '0a8a4c', 'd8ccb0'), sk.meta['speed'], 5.0 if rage else 4.1, lights=lights if not rage else [dict(bone='head', off=[0, .7, .1], col='3dffa8', range=5.0, power=1.5), dict(bone='chest', off=[0, .1, .75], col='3dffa8', range=3.0, power=1.0)], rays=int(os.environ.get('RAYS', 36)), own=dict(foot=1.1, feet=['pawL', 'pawR', 'hpawL', 'hpawR']))
