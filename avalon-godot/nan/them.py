"""Cai's moves that every stance has for itself: the leap aside (dash_kiem ...), the drink (drink_kiem ...); the bare hands (punch1, punch2, kick) and the shot from the knee (shoot2).
fight.py calls more() when it is done with the blows. Before 24/12 they all borrowed the spear's, so that a sword jumped to a spear's place when he leapt."""
from moves import *
from guc import mix


def start(o):
    """The first moment of his idle, as a row of act()."""
    f = o.get('feet', ((.012, .02), (.012, -.03))); return (o.get('bend', 0), o.get('turn', 0) + .009, -.005, .005 + o.get('shift', .012), -.010, o.get('hipz', 0), 0, o.get('hipy', 0), o.get('nod', 0), .067 + o.get('looky', 0), f[0][0], f[0][1], 0, 0, f[1][0], f[1][1], 0, 0)


def stand(m, v):
    p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], 0, (v[8], v[9], 0)); m.leg(p, 'L', v[10], v[11], v[12], v[13], .2); m.leg(p, 'R', v[14], v[15], v[16], v[17], .3); return p


def two(m, v, one, other, w, mem):
    """The same body twice, the arms once so and once so, and every joint between them. mem: what each remembers of the frame before."""
    sk = m.sk; keep = sk.was, sk.now; r = []
    for i, f in enumerate((one, other)): sk.was, sk.now = mem.get(i, {}), {}; p = stand(m, v); f(p); mem[i] = sk.now; r.append(p)
    sk.was, sk.now = keep; return mix(r[0], r[0], r[1], w, mem.setdefault('m', {}))


def more(m, C, stances, styles):
    k = m.k
    near = lambda p, S, off: p.glob('arm' + S)[1] / k + A(*off)

    def leap(arms, st):      # low and long, the weapon as when he runs
        N = start(styles[st]); T = [0, .25, .6, 1]; D = (.42, 0, 0, 0, -.20, .10, .30, 0, -.45, 0, .04, .42, .04, 0, .04, -.52, .10, 1.0); mem = {}

        def back(p):
            if st == 'tay':
                for S, g in (('L', 1), ('R', -1)): m.hand(p, S, near(p, S, (g * .17, -.38, -.17)), curl=.95)
            else: arms(p, .25, 'run')

        def fn(t):
            if t == 0: mem.clear()
            return m.skirts(two(m, np.array(kf(t, T, [N, D, D, N])), lambda p: arms(p, 0., 'idle'), back, float(pulse(t, 0, .25, .6, 1.)), mem))
        C.bake('dash_' + st, fn, .42, False)

    def sip(arms, st):       # his left hand has the bottle, the right one keeps what it holds
        N = start(styles[st]); T = [0, .25, .4, .72, 1]; mem = {}; up = lambda b, h, x: (N[0] + b, *N[1:8], h, x, *N[10:])
        def mouth(t): return lambda p: (arms(p, 0., 'idle'), m.hand(p, 'L', kf(t, T, [(.22, 1.16, .26), (.17, 1.30, .26), (.10, 1.54, .22), (.10, 1.56, .22), (.22, 1.16, .26)]), (.8, -.7, -.1), curl=1.0))

        def fn(t):
            if t == 0: mem.clear()
            return m.skirts(two(m, np.array(kf(t, T, [N, up(-.04, -.15, .05), up(-.12, -.42, .05), up(-.12, -.46, .05), N])), lambda p: arms(p, 0., 'idle'), mouth(t), float(pulse(t, 0, .24, .76, 1.)), mem))
        C.bake('drink_' + st, fn, 1.3, False)
    for st, arms in stances.items(): m.o = styles[st]; leap(arms, st); sip(arms, st)

    # ---- bare hands: a straight right, a hook with the left, and the sole of the foot
    N = start(styles['tay']); base = stand(m, N); rest = {S: near(base, S, (g * .110, -.466, .055)) for S, g in (('L', 1), ('R', -1))}; T = [0, .24, .42, .54, .78, 1]

    def fists(L, R):      # each: where, along the fingers, palm (for the left hand; the right one is its image)
        def f(p, t):
            for S, g, q in (('L', 1, L), ('R', -1, R)):
                c = A(g, 1, 1); at = [rest[S]] + [A(*x[0]) * c for x in q] + [rest[S]]; al = [(.1, -1, .1)] + [x[1] for x in q] + [(.1, -1, .1)]; pa = [(-1, 0, 0)] + [x[2] for x in q] + [(-1, 0, 0)]
                a = unit(m.way(t, T, al, .010)); b = m.way(t, T, pa, .010); b = unit(b - a * (b @ a)); m.hand(p, S, m.way(t, T, at), (g * .7, -.6, -.5), along=a * c, palm=b * c, curl=.42 + 1.05 * float(pulse(t, .02, .22, .74, .98)))
        return f
    G = ((.15, 1.33, .30), (-.25, .72, .65), (-.85, -.3, .2)); G2 = ((.16, 1.30, .23), (-.25, .72, .65), (-.85, -.3, .2)); E = ((.18, 1.18, .24), (-.15, .45, .85), (-.9, -.3, .1))
    act(m, C, 'punch1', .46, T, [N, (.08, -.42, 0, -.01, -.05, -.03, 0, -.2, 0, .42, .04, .17, 0, 0, .05, -.15, 0, 0), (.16, .56, 0, 0, -.09, .11, .04, .28, -.05, -.5, .04, .32, 0, 0, .05, -.16, 0, .60), (.17, .60, 0, 0, -.09, .12, .04, .30, -.05, -.55, .04, .32, 0, 0, .05, -.16, 0, .65), (.08, .1, 0, 0, -.04, .05, 0, .05, 0, -.05, .04, .20, 0, 0, .04, -.12, 0, .2), N],
        fists([G, G2, G2, E], [((.18, 1.28, .12), (-.10, .40, .90), (-.8, -.5, 0)), ((.0, 1.37, .885), (-.05, .02, 1), (0, -1, 0)), ((.0, 1.37, .865), (-.05, .02, 1), (0, -1, 0)), E]), marks=dict(strike=.19))
    act(m, C, 'punch2', .48, T, [N, (.10, .45, 0, .02, -.06, 0, 0, .2, 0, -.40, .04, .16, 0, 0, .05, -.13, 0, .15), (.16, -.40, 0, 0, -.09, .10, .04, -.2, -.05, .38, .04, .30, 0, .15, .05, -.16, 0, .30), (.16, -.62, 0, -.01, -.09, .10, .04, -.32, -.05, .58, .04, .30, 0, .30, .05, -.16, 0, .30), (.08, -.2, 0, 0, -.04, .05, 0, -.1, 0, .2, .04, .20, 0, 0, .04, -.12, 0, .1), N],
        fists([((.30, 1.24, .16), (-.2, .35, .9), (-.8, -.5, .1)), ((.06, 1.34, .50), (-.95, .05, .30), (-.1, -.55, -.8)), ((-.10, 1.33, .44), (-1, .05, -.10), (0, -.55, -.8)), E], [G, G2, G2, E]), marks=dict(strike=.20))
    hands = fists([G, ((.24, 1.24, .20), (-.1, .5, .8), (-.9, -.3, .1)), ((.24, 1.24, .20), (-.1, .5, .8), (-.9, -.3, .1)), E], [G2, ((.26, 1.16, .04), (-.1, .4, .85), (-.9, -.3, .1)), ((.26, 1.16, .04), (-.1, .4, .85), (-.9, -.3, .1)), E])

    def kick(t):
        v = np.array(kf(t, T, [N, (.12, .06, 0, .06, -.03, .02, -.06, 0, -.05, 0) + (0,) * 8, (-.34, .16, 0, .05, -.01, .11, -.26, .16, .34, -.20) + (0,) * 8, (-.36, .17, 0, .05, -.01, .12, -.28, .18, .36, -.22) + (0,) * 8, (.06, .02, 0, .02, -.05, .08, 0, 0, 0, 0) + (0,) * 8, N])); p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], 0, (v[8], v[9], 0))
        m.leg(p, 'L', N[10], N[11], 0, 0, yaw=.2 + .12 * float(pulse(t, .1, .3, .6, .9)))
        a = kf(t, [0, .12, .26, .42, .54, .70, .90, 1], [(N[14], N[15], 0, .0), (.02, -.05, .05, .5), (-.02, .16, .46, .45), (-.05, .985, .74, -.36), (-.05, .99, .75, -.36), (-.02, .24, .36, .15), (N[14], N[15] + .02, .02, 0), (N[14], N[15], 0, 0)]); m.leg(p, 'R', a[0], a[1], max(a[2], 0), a[3], yaw=.10 + .20 * float(1 - pulse(t, .05, .25, .7, .95)), knee=(-.10, .55 * float(pulse(t, .05, .25, .6, .85)), 1), toe=0.); hands(p, t); return m.skirts(p)
    C.bake('kick', kick, .70, False, marks=dict(strike=.30))
