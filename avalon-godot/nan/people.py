"""Cai and the people of the ten chapters. python3 people.py [names]"""
import sys, os
from human import *
from moves import *
from mat_cu import hop
from ngoi import dong_doi
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ra')
RUN = {}


def person(f): RUN[f.__name__] = f; return f


def hairline(p): return H.fringe()(p)


def messy(H_, col, tip, n=260, seed=4, length=.060, wide=.0058, sweep=.45, high=.166, back=.010, wild=.13, lift=.20):
    """Short unruly hair: it falls over the brow and stands up where it likes."""
    line = H.fringe(high, .098, back); size = lambda p: (1 - .22 * smooth(.10, .04, p[:, 1])) * (1 - .20 * smooth(.02, .08, p[:, 2]) * smooth(.05, .02, np.abs(p[:, 0] + .012)))
    H.hairdo(H_, line, col, tip, ((n, length, wide * 1.15, lift * .6, .30), (n, length * 1.02, wide * 1.05, lift * 1.4, .34), (int(n * .75), length * .98, wide * .9, lift * 2.5, .36), (int(n * .3), length * .8, wide * .65, lift * 4.2, .34)), seed, sweep=sweep, wild=wild, size=size)


def knot(n=260):
    """A three-looped endless knot. Points in -1..1, and at each point whether the band goes over (1) or under (0)."""
    t = np.linspace(0, TAU, n, endpoint=False); return np.stack([np.sin(t) + 2 * np.sin(2 * t), np.cos(t) - 2 * np.cos(2 * t)], 1) / 3, .5 - .5 * np.sin(3 * t)


SPARSE = 1.      # phần tóc được giữ; bóng gương của Cai cần ít hơn
# what may be taken off him when he puts on something else: the bits of the shader's hide
GROUPS = dict(hair=1, coat=2, shoulders=3, bracers=4, boots=5, cloak=6, hands=7, scarf=8, strap=9, locks=10)      # locks: hair below a helmet's rim, taken off only under one that closes all round


def cai_shape():
    """Cai without a weapon. Every piece knows its group, so gear.py can sculpt helmets and mail on the same bones."""
    import cai_than; h = cai_than.Cai(1.76, headk=cai_than.HK, wide=1.0, limb=1.04, seed=2); k = h.k; J = h.J; up = h.up; M = h.M
    import cai_dau; cai_dau.whole(h, SPARSE); tone = ''.join('%02x' % int(round(c * 255)) for c in np.clip(h.tone, 0, 1))      # khuôn mặt đã nặn, một lớp da liền xuống cổ
    def group(n):      # everything made since the last call belongs to n
        for q in M.parts[group.at:]: q.group[:] = GROUPS.get(n, 0)
        group.at = len(M.parts)
    group.at = 0; group('')
    H0 = J['head']
    for q in M.parts:
        if getattr(q, 'free', False): v = (q.v - H0) / h.hk; q.group[:] = np.where(v[:, 1] > .148 + .33 * v[:, 2], GROUPS['hair'], GROUPS['locks'])      # what a helmet would cover
    group.at = len(M.parts)
    tr = h.trousers(col='4b4553', low=.26, amp=1., grow=.006, loose=.001); group(''); h.boots(.42, '5b3a24', straps=3, buckle=GOLD, cuffcol='7a5232', grow=.017); group('boots')
    sh = h.shirt(.010, .97, .003, .90, col='cfc3a6', amp=.8); cai_than.under(h, M.parts[-1])                                                                      # linen shirt
    # tunic skirt, then the leather coat with its plates
    h.skirt(up(1.00), up(.60), .088, 8, .014, 'd8cbae', trim='c08a35', grow=.028, trimw=.10)
    group(''); c = h.trunk.like(); c.d -= .017; y = c.ax[1][None, :, None]; x = np.abs(c.ax[0][:, None, None]); z = c.ax[2][None, None, :]; c.d = np.maximum(c.d, np.float32(up(.985) - y)); c.d = np.maximum(c.d, np.float32((x - (.150 + .02 * smooth(up(1.32), up(1.42), y)) * k * h.wide) * .8)); neck = y - up(1.445) + .0 * z; c.d = np.maximum(c.d, np.float32(np.where(x < .115 * k, neck, -1))); inner = h.trunk.d - .001; c.d = np.maximum(c.d, np.float32(-inner)); c.bend(lambda p: -.004 * np.exp(-(p[:, 0] / .0035) ** 2) * (p[:, 2] > 0) + .0035 * np.exp(-((np.abs(p[:, 0]) - .075) / .003) ** 2) * (p[:, 2] > 0)); v = c.part(9000, stuff=LEATHER, col=hexc('6e4a2f')); v.edge = np.exp(-((v.v[:, 1] - up(.985)) / .010) ** 2); M.add(v, h.TR + ['claviL', 'claviR'], eps=.02, soft=8); coat = h.trunk.like(); coat.d -= .018
    for i in range(5):                                                                                                         # lacing on the chest
        y0 = up(1.36 - i * .05); 
        for g in (1, -1): q = coat.hit(np.array([[g * .020, y0, .4], [-g * .020, y0 - .035, .4]]), A(0, 0, -1), .003); M.add(tube(np.linspace(q[0], q[1], 6), .0026, 6, stuff=LEATHER, col=hexc('2c1c12')), h.TR); M.add(lathe([(0, .003), (.0045, .002), (.0055, 0)], 8, stuff=METAL, col=GOLD).map(frame((0, 0, 1)) @ rot((1, 0, 0), PI / 2), q[0]), 'chest' if i < 3 else 'spine')
    for g, a0 in ((1, .30), (-1, -.30)):                                                                                       # hip plates of leather, three each side
        for j in range(3):
            a = a0 + g * j * .62; w = .33
            p_, G = h.skirt(up(1.015), up(.74 + .015 * j), .075, 0, 0., '74502f', trim='b98a3e', a0=a - w * (g < 0) if g > 0 else a - w, a1=a + w if g > 0 else a + 0., cols=12, rows=9, thick=.008, stuff=LEATHER, grow=.040 + .003 * (j % 2), trimw=.10, edgefn=lambda Q, a=a, g=g: -.0 * Q)
    group('coat'); b, p, n = h.band(coat, up(1.005), .046, .006, '43291a', ['hips', 'spine'], lift=.006); i = 0; h.buckle(p[i], n[i], .026, GOLD, 'hips'); n9 = len(M.parts); b2 = h.strap(coat, [(.13, up(1.40), .10), (.03, up(1.26), .16), (-.10, up(1.06), .13), (-.155, up(.99), .03)], .032, '51331f', h.TR); j = 13; h.buckle(b2[0][j], b2[1][j], .015, GOLD, 'chest'); strap = M.parts[n9:]; h.pouch(p[33], n[33], (.075, .085, .045), '6b452b'); h.pouch(p[27], n[27], (.065, .070, .042), '5a3822')
    for d_, col in ((.018, '7c8c5a'), (.040, 'a6402f')):                                                                         # two small flasks at the belt
        q = p[8] + n[8] * .018 + A(0, -.055, d_ - .03); M.add(lathe([(0, -.030), (.012, -.030), (.015, -.022), (.015, .004), (.006, .014), (.006, .024)], 12, stuff=STONE, col=hexc(col)).map(None, q), 'hips'); M.add(lathe([(.007, .022), (.007, .034), (0, .034)], 8, stuff=WOOD, col=hexc('7a5a3a')).map(None, q), 'hips')
    group('')      # belt, pouches and flasks stay
    for q in strap: q.group[:] = GROUPS['strap']
    # shoulders: layered leather with gold rims
    d = h.d; S = J['arm']; bd = A(.766, .643, 0)
    cai_than.vai(h)
    group('shoulders'); fc = h.sleeves(Clay(np.minimum(J['hand'], J['fore']) - .12, np.maximum(J['hand'], J['fore']) + .12, .0045), .021, .97, .004); a_, b_ = J['fore'], J['hand']; q = np.stack(np.meshgrid(*fc.ax, indexing='ij'), -1) - a_; t = q @ h.d2 / np.linalg.norm(b_ - a_); fc.d = np.maximum(fc.d, np.float32(np.maximum(.30 - t, t - .93) * .2)); pt = fc.part(1800, stuff=LEATHER, col=hexc('60402a')); t = (pt.v - a_) @ h.d2 / np.linalg.norm(b_ - a_); M.add(pt, ['foreL'], mirror=True)
    for tt in (.315, .48, .62, .76, .905):
        m = a_ + (b_ - a_) * tt; ang = np.arange(20) / 20 * TAU; X, Y = frame(h.d2)[:, 0], frame(h.d2)[:, 1]; P = np.stack([m + (X * np.cos(w) + Y * np.sin(w)) * .09 for w in ang]); P = fc.hit(P, m - P, .002); M.add(tube(P, np.tile([.003, .009], (20, 1)), 8, ref=P - m, closed=True, shape=SQ, stuff=METAL if tt in (.315, .905) else LEATHER, col=GOLD * .9 if tt in (.315, .905) else hexc('38241a')), 'foreL', mirror=True)
    group('bracers'); h.fine_hands = True; h.hands('4a3020', glove=False, skin=tone); group('hands')
    # scarf, cloak with fur and the red knot
    h.scarf('8e1d1b', tails=2, length=.23, out=.104, over=(1.436, .128, .124, .88, -.006, -.034)); group('scarf')
    G, W, T, U = h.cape(up(1.455), up(.30), 2.95, .27, 'e2d8c4', 7, .026, inner='9d8f7c', lift=.034, segs=5, tatter=.10)
    q, ov = knot(); r = .60 + q[:, 1] * -.155; cc = .5 + q[:, 0] * .20; P, N = h.on_sheet(G, r, cc, .0045); P = P + N * (ov[:, None] * .004); red = hexc('8f1f1b'); tb = tube(P, np.tile([.0028, .0075], (len(P), 1)), 6, ref=N, closed=True, stuff=CLOTH, col=red); M.add(tb, w=W(np.repeat(np.r_[r, r[:1]], 7), np.repeat((np.r_[cc, cc[:1]] - .5) * 2.95, 7)))
    for rad in (1.08, 1.2): t = np.arange(90) / 90 * TAU; r = .60 + np.cos(t) * .155 * rad; cc = .5 + np.sin(t) * .20 * rad; P, N = h.on_sheet(G, r, cc, .004); M.add(tube(P, np.tile([.002, .0042], (90, 1)), 6, ref=N, closed=True, stuff=CLOTH, col=red), w=W(np.repeat(np.r_[r, r[:1]], 7), np.repeat((np.r_[cc, cc[:1]] - .5) * 2.95, 7)))
    for r0, wd in ((.955, .010), (.925, .0035)): cc = np.linspace(.03, .97, 90); r = np.full(90, r0); P, N = h.on_sheet(G, r, cc, .004); M.add(tube(P, np.tile([.002, wd], (90, 1)), 6, ref=N, stuff=CLOTH, col=red), w=np.concatenate([W(np.repeat(r, 7), np.repeat((cc - .5) * 2.95, 7)), W(np.full(16, r0), np.r_[np.full(8, -1.38), np.full(8, 1.38)])]))
    rr = (0, 1, 2, 3, 4); fr = np.concatenate([G[i] for i in rr]); on = np.concatenate([h.on_sheet(G, np.full(G.shape[1], i / (len(G) - 1)), np.linspace(0, 1, G.shape[1]))[1] for i in rr]); rng = np.random.default_rng(5); n = 640; i = rng.integers(0, len(fr), n); rt = fr[i] + rng.normal(size=(n, 3)) * .006; tp = rt + A(0, -.050, 0); ok = (np.abs(rt[:, 0]) < .215) & ~((h.body.at(tp) < .034) & (h.trunk.at(tp) > .040)); rt, n = rt[ok], int(ok.sum()); on_ = on[i][ok]; ln = .058 * rng.uniform(.7, 1.2, n) * np.where((rt[:, 2] < 0) & (rt[:, 0] > -.115) & (rt[:, 0] < .035), .42, 1.); fur = locks(rt, on_ * .7 + A(0, -.7, 0) + rng.normal(size=(n, 3)) * .25, ln, .0065, .5, 4, 5, (0, -1, 0), .5, .05, 6, col=hexc('6e6259'), tipcol=hexc('b3a493'), vary=.22, norm=on[i], stuff=HAIR); M.add(fur, ['chest', 'claviL', 'claviR'], eps=.05, soft=0)
    for g in (1, -1): q = coat.hit(A(g * .098, up(1.415), .4)[None], A(0, 0, -1), .03)[0]; nn = unit(A(g * .35, .25, 1)); M.add(join([lathe([(0, .010), (.012, .008), (.020, .003), (.023, 0), (.023, -.003), (0, -.003)], 20, stuff=METAL, col=GOLD, edge=.3), crystal((0, .006, 0), (0, 1, 0), .008, .008, 6, 1, stuff=STONE, col=hexc('3a8f8a'))]).map(frame(nn) @ rot((1, 0, 0), PI / 2), q), 'chest')
    # the cloak lies over the skirt and the hip plates, not over the bare legs: larger shapes for it to rest on
    h.sk.shield('hips', A(-.11, up(.70), -.050), A(.11, up(.70), -.050), .205 * k); h.sk.shield('hips', A(-.09, up(.90), -.030), A(.09, up(.90), -.030), .165 * k)
    for b_, y_ in (('chest', 1.31), ('chest', 1.22), ('spine', 1.13), ('spine', 1.05)): h.sk.shield(b_, A(-.085, up(y_), -.040), A(.085, up(y_), -.040), .135 * k)      # the cloak stays outside his back when he bends
    for S_, g in (('L', 1), ('R', -1)): m_ = A(g, 1, 1); h.sk.shield('thigh' + S_, J['thigh'] * m_ - A(0, .16, .02) * k, J['shin'] * m_ - A(0, 0, .03) * k, .135 * k); h.sk.shield('shin' + S_, J['shin'] * m_ - A(0, .04, .02) * k, J['foot'] * m_ + A(0, .06, -.02) * k, .115 * k)
    for S_, g in (('L', 1), ('R', -1)): m_ = A(g, 1, 1); h.sk.shield('arm' + S_, (J['arm'] + h.d * .05) * m_, (J['arm'] + h.d * .26) * m_, .12); h.sk.shield('fore' + S_, (J['fore'] + h.d2 * .02) * m_, (J['fore'] + h.d2 * .20) * m_, .10)      # gió thổi từ bên phải: áo choàng vòng ra sau tay, không cắt qua tay
    group('cloak'); h.coat, h.G, h.capew, h.capet, h.capeu = coat, G, W, T, U; return h


def cai_moves(h):
    """How Cai stands, goes and fights with every kind of weapon; his mirror moves the same way."""
    k = h.k
    m = Mover(h, style=dict(turn=-.10, hipy=-.12, looky=.10, feet=((.03, .10), (.02, -.09)), shift=.02)); C = Clips(h.sk)

    m.ease = m.soft = True

    def arms(p, t, mode):
        if mode in ('idle', 'talk'):
            m.grip(p, 'R', (-.335, 1.16 + .003 * wave(t), .20), (-.02 + .006 * wave(t), 1, .035), elbow=(-.7, -.6, -.6))
            if mode == 'idle': b = p.glob('armL')[1] / k; m.hand(p, 'L', b + eul(-.8 * m.drag[1], -.85 * m.drag[0], 0) @ A(.115, -.468 + .004 * wave(t), .055), curl=.42)
            else: q = wave(t, 1) * .5 + .5; m.hand(p, 'L', (.30 + .04 * wave(t, 2), 1.12 + .10 * q, .30 + .03 * wave(t, 3)), (.6, -.8, -.6), along=(.45, .15 + .3 * wave(t, 2), .8), palm=(-.35, .8, .1), curl=.30)
        elif mode == 'walk': m.grip(p, 'R', (-.33, 1.14 + .015 * wave(t, 2), .14 + .035 * np.cos(TAU * t)), (-.05, .95, .30 + .05 * np.cos(TAU * t)), elbow=(-.7, -.5, -.8)); m.swing(p, t, 0, .9, 'L')
        else: m.grip(p, 'R', (-.30, 1.00 + .03 * wave(t, 2), .02 + .13 * np.cos(TAU * t)), (.10, .34 + .05 * wave(t, 2), .92), (0, 1, 0), elbow=(-.6, .1, -1)); m.swing(p, t, 1, 1., 'L')
    common(m, C, arms, None, dict(stride=.70, lift=.09), dict(speed=4.7, stride=.92, lean=.33), wspeed=1.55)
    m.o['feet'] = ((.03, .10), (.02, -.09))
    N0 = (.02, -.10, 0, .02, -.01, 0, 0, -.12, 0, .10, .03, .10, 0, 0, .02, -.09, 0, 0)

    def two(grip_, dirs, times, off, name='', left=(.5, -.6, -.7), when=None):      # when: the times of off, if they are its own
        grip_, dirs = tuned(name + ' R', grip_, dirs)

        def f(p, t): g = m.way(t, times, grip_); u = unit(m.way(t, times, dirs)); o = kf(t, when or times, off); m.grip(p, 'R', g, u, (0, 1, 0) if abs(u[1]) < .8 else (0, 0, 1), elbow=(-.6, -.1 + .3 * (u[2] > .5), -1)); w = o[1]; tgt = g + u * o[0]; rel = p.glob('armL')[1] / k + A(.14, -.44, .06); q = tgt * w + rel * (1 - w); m.grip(p, 'L', q, u * w + A(0, .3, 1) * (1 - w), own=False, elbow=left, curl=.5 + .75 * w)
        return f
    T_ = [0, .18, .34, .46, .70, 1]
    act(m, C, 'thrust', .62, T_, [N0, (.05, -.62, 0, -.02, -.07, -.10, .05, -.35, -.05, .75, .05, .20, 0, 0, .06, -.26, 0, .1), (.20, .30, 0, 0, -.12, .16, .10, .25, -.18, -.35, .05, .50, 0, 0, .05, -.30, 0, .55), (.24, .42, 0, 0, -.14, .22, .12, .32, -.20, -.50, .05, .56, 0, 0, .05, -.30, 0, .70), (.10, .1, 0, 0, -.06, .08, .05, .0, -.08, 0, .04, .34, 0, 0, .04, -.16, 0, .25), N0], two([(-.335, 1.16, .20), (-.35, 1.02, -.10), (-.24, 1.04, .34), (-.22, 1.07, .44), (-.29, 1.08, .24), (-.335, 1.16, .20)], [(-.02, 1, .035), (.08, .22, 1), (.06, .06, 1), (.05, .04, 1), (.05, .6, .8), (-.02, 1, .035)], T_, [(.4, 0), (.41, .10), (.42, .72), (.38, 1), (.35, 1), (.34, .92), (.4, .4), (.4, 0)], 'thrust', (.95, -.55, -.35), [0, .06, .20, .30, .40, .50, .74, 1]), marks=dict(strike=.23), hips=.20)
    T_ = [0, .22, .40, .55, .76, 1]
    act(m, C, 'sweep', .80, T_, [N0, (.05, -.95, .05, -.03, -.08, -.04, .02, -.45, 0, .95, .06, .12, 0, 0, .08, -.22, 0, .05), (.16, .15, 0, 0, -.12, .08, .05, .1, -.05, -.10, .06, .34, 0, 0, .08, -.24, 0, .3), (.12, 1.05, -.05, .02, -.11, .08, .05, .55, 0, -.8, .06, .36, 0, 0, .08, -.22, 0, .55), (.06, .4, 0, .02, -.05, .03, .02, .2, 0, -.2, .04, .24, 0, 0, .04, -.14, 0, .2), N0], two([(-.335, 1.16, .20), (-.40, 1.20, .02), (-.02, 1.08, .46), (.34, 1.12, .50), (-.04, 1.12, .46), (-.335, 1.16, .20)], [(-.02, 1, .035), (-.95, .35, -.35), (-.25, -.02, 1), (1, .10, .05), (.5, .7, .5), (-.02, 1, .035)], T_, [(.4, 0), (-.34, .9), (-.34, 1), (-.34, 1), (-.3, .3), (.4, 0)], 'sweep'), marks=dict(strike=.34))
    T_ = [0, .30, .48, .58, .82, 1]
    act(m, C, 'bell', 1.0, T_, [N0, (-.18, 0, 0, 0, .02, -.02, -.05, 0, -.25, 0, .04, .08, 0, .15, .04, -.08, 0, .25), (.30, 0, 0, 0, -.16, .02, .18, 0, .05, 0, .08, .16, 0, 0, .08, -.12, 0, .1), (.32, 0, 0, 0, -.18, .02, .2, 0, .02, 0, .08, .16, 0, 0, .08, -.12, 0, .1), (.10, 0, 0, 0, -.06, 0, .05, 0, -.05, 0, .05, .12, 0, 0, .05, -.10, 0, 0), N0], two([(-.335, 1.16, .20), (-.06, 1.62, .26), (-.04, 1.04, .36), (-.04, 1.02, .36), (-.2, 1.12, .28), (-.335, 1.16, .20)], [(-.02, 1, .035), (0, 1, -.12), (0, 1, .04), (0, 1, .04), (0, 1, .03), (-.02, 1, .035)], T_, [(-.2, 0), (-.26, 1), (.22, 1), (.22, 1), (.2, .3), (-.2, 0)], 'bell'), marks=dict(strike=.47))
    T_ = [0, .25, .6, 1]; D0 = (.42, 0, 0, 0, -.20, .10, .30, 0, -.45, 0, .04, .42, .04, 0, .04, -.52, .10, 1.0)
    act(m, C, 'dash', .42, T_, [N0, D0, D0, N0], lambda p, t: (lambda w: (m.grip(p, 'R', A(-.335, 1.16, .20) * (1 - w) + (p.glob('armR')[1] / k + A(-.10, -.40, -.02)) * w, A(-.02, 1, .035) * (1 - w) + A(.1, -.10, 1) * w, A(0, 0, 1) * (1 - w) + A(0, -1, .1) * w, elbow=(-.6, -.2, -1)), m.hand(p, 'L', p.glob('armL')[1] / k + A(.14, -.40, -.16 * w), curl=.8)))(pulse(t, 0, .25, .6, 1.)))
    T_ = [0, .25, .4, .72, 1]
    act(m, C, 'drink', 1.3, T_, [N0, (-.02, 0, 0, .02, -.01, 0, 0, -.05, -.15, .05) + N0[10:], (-.10, 0, 0, .02, -.01, 0, 0, -.05, -.42, .05) + N0[10:], (-.10, 0, 0, .02, -.01, 0, 0, -.05, -.46, .05) + N0[10:], N0], lambda p, t: (m.grip(p, 'R', (-.335, 1.16, .20), (-.02, 1, .035), elbow=(-.7, -.6, -.6)), m.hand(p, 'L', kf(t, T_, [(.27, .98, .06), (.17, 1.30, .26), (.10, 1.54, .22), (.10, 1.56, .22), (.27, .98, .06)]), (.8, -.7, -.1), curl=1.0)))
    flinch(m, C, arms)
    from fight import fights; fights(m, C)
    from diu import cai_clips; cai_clips(m, C); return m, C, arms


@person
def cai(): h = cai_shape(); _, C, _ = cai_moves(h); h.finish(OUT + '/cai.bin', C)


# ---- shared by the villagers
def held_arms(m, side='R', at=(-.335, 1.10, .20), shaft=(-.02, 1, .03), walkat=None, elbow=None, talk=True, lean=0.):
    """A stick, spear or tool upright in one fist, the other arm free."""
    k = m.k; g = 1 if side == 'L' else -1; o = 'R' if side == 'L' else 'L'

    def f(p, t, mode):
        a = A(*at); 
        if mode == 'walk': q = np.cos(TAU * t) * (1 if side == 'R' else -1); a = A(*(walkat or at)) + A(0, .03 * max(0, np.sin(TAU * t)), .13 * q); m.grip(p, side, a, A(*shaft) + A(0, 0, -.30 * q), elbow=elbow); m.swing(p, t, 0, .85, o)
        else:
            m.grip(p, side, a + A(0, .003, 0) * wave(t), A(*shaft) + A(.006 * wave(t), 0, 0), elbow=elbow); b = p.glob('arm' + o)[1] / k; gg = -g
            if mode == 'talk' and talk: q = wave(t, 1) * .5 + .5; m.hand(p, o, (gg * (.29 + .05 * wave(t, 2)), a[1] - .02 + .11 * q, .29 + .04 * wave(t, 3)), (gg * .6, -.8, -.6), along=(gg * .5, .15 + .3 * wave(t, 2), .8), palm=(-gg * .3, .85, .1), curl=.3)
            else: m.hand(p, o, b + A(gg * .105, -.470 + .004 * wave(t), .055), curl=.42)
    return f


def free_arms(m, cross=False, clasp=None):
    k = m.k

    def f(p, t, mode):
        if mode == 'walk': m.swing(p, t); return
        for S, g in (('L', 1), ('R', -1)):
            b = p.glob('arm' + S)[1] / k; q = wave(t, 1 if g > 0 else 2, .1 * g) * .5 + .5
            if mode == 'talk': m.hand(p, S, (g * (.25 + .05 * wave(t, 2, .1 * g)), 1.04 + .13 * q, .30 + .03 * wave(t, 3)), (g * .7, -.7, -.6), along=(g * .35, .2 + .3 * wave(t, 2, .2 * g), .8), palm=(-g * .35, .8, .1), curl=.3)
            elif clasp is not None: m.hand(p, S, A(*clasp) * A(g, 1, 1) + A(0, .003 * wave(t), 0), (g * .8, -.5, -.6), along=(-g * .85, -.1, .45), palm=(0, -.1, -1), curl=.45)
            else: m.hand(p, S, b + A(g * .105, -.470 + .004 * wave(t), .055), curl=.42)
    return f


# ---- for the companions who fight beside Cai
def putbone(p, b, G, pos):
    """Puts bone b at pos in the world, turned to G."""
    R, q = p.up(b); p.R[b] = R.T @ G; p.t[b] = R.T @ (A(*pos) - q) - p.sk.off(b); return p


def kneel(m, C, N, hands, down=1.6, up_=2.1, deep=.435, ahead=.37, pitch=1.15):
    """die: he sinks to his knees and stays there. rise: a foot forward, and up again. The feet stay where they stand until one is lifted. hands(p, t, w): w 0 standing, 1 on his knees."""
    f = N[10:]; K = lambda bend, y, z, head, L=None, R=None: (bend, .02, 0, .0, y, z, .06, 0, head, .03, *(L or (f[0], f[1], 0, pitch)), *(R or (f[4], f[5], 0, pitch))); last = K(.34, -deep - .035, ahead - .05, .16); T = [0, .20, .52, .66, 1]
    act(m, C, 'die', down, T, [N, K(.16, -.07, .03, .08, (*f[:3], .15), (*f[4:7], .25)), K(.12, -deep, ahead, -.05), K(.38, -deep - .03, ahead - .03, .20), last], lambda p, t: hands(p, t, smooth(.10, .60, t)))
    F = lambda z, y, pit=0.: (f[0] + .02, z, y, pit); B = lambda pit: (f[4], f[5], 0, pit); T = [0, .12, .26, .40, .68, .84, 1]
    act(m, C, 'rise', up_, T, [last, K(.30, -deep - .02, ahead - .03, .10), K(.26, -deep + .02, ahead - .04, .0, F(.26, .10, .45), B(pitch)), K(.36, -deep + .05, ahead - .02, -.05, F(.42, 0), B(pitch)), K(.16, -.09, ahead - .14, .02, F(.42, 0), B(.55)), K(.06, -.03, .07, .02, F(.22, .06, .15), B(.12)), N], lambda p, t: hands(p, t, 1 - smooth(.30, .86, t)))


def struck(m, C, N, arms, secs=.5):
    """hit: thrown back from the chest, the feet hold their ground."""
    act(m, C, 'hit', secs, [0, .18, .34, 1], [N, (-.20, .34, .08, .01, -.045, -.08, -.05, .10, .28, -.22, *N[10:17], .22), (-.16, .28, .06, .01, -.045, -.07, -.04, .08, .22, -.16, *N[10:17], .20), N], lambda p, t: arms(p, 0, 'idle'))


def still(m):
    """The first moment of idle as a row for act(): every deed begins and ends there."""
    o = m.o; f = o.get('feet', ((.012, .02), (.012, -.03))); return (o.get('bend', 0), o.get('turn', 0) + .009, -.005, .005 + o.get('shift', .012), -.010, o.get('hipz', 0), 0, o.get('hipy', 0), o.get('nod', 0), .067 + o.get('looky', 0), f[0][0], f[0][1], 0, 0, f[1][0], f[1][1], 0, 0)


def steps(T, rows):
    """The same keys for act(), but a foot that changes its place is taken up and set down there, the right one first; one that hardly does so stays planted."""
    T = np.asarray(T, float); Q = np.array(rows, float); t = np.unique(np.r_[T, np.linspace(0, 1, 121)]); V = kf(t, T, Q); ground = {}
    for c in (10, 14):
        i = [n for n in range(len(T)) if Q[n, c + 2] < .015]; at = Q[i][:, [c, c + 1]]
        for n in range(1, len(i) - 1):
            if np.linalg.norm(at[n] - at[n - 1]) < .015: at[n] = at[n - 1]
        ground[c] = (i, at)
    for c, (i, at) in ground.items():
        o = 24 - c; V[:, [c, c + 1, c + 2]] = np.r_[at[0], 0]
        for n in range(1, len(i)):
            a, b = T[i[n - 1]], T[i[n]]; far = np.linalg.norm(at[n] - at[n - 1]); w = t > a; j, q = ground[o]; both = any(T[j[m - 1]] < b - 1e-6 and T[j[m]] > a + 1e-6 and np.linalg.norm(q[m] - q[m - 1]) > .02 for m in range(1, len(j)))
            if both: a, b = (a + .36 * (b - a), b) if c == 10 else (a, a + .64 * (b - a))
            u = np.clip((t - a) / (b - a), 0, 1); e = smooth(.10, .90, u)[:, None]; V[w, c:c + 2] = (at[n - 1] * (1 - e) + at[n] * e)[w]; V[w, c + 2] = 0
            if far > .004: V[w, c + 2] = (min(.075, max(.018 + .25 * far, Q[i[n - 1]:i[n] + 1, c + 2].max())) * np.sin(PI * u) ** .8)[w]
    return t, V


def near(p, S, o):
    """A place seen from the shoulder, in the measure the hands want."""
    return p.glob('arm' + S)[1] / p.sk.meta['k'] + A(*o)


HELD = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])      # how a thing drawn upright lies in a fist, as in Human.held


class Prop:
    """A thing that hangs on the body and can be taken into a fist: drawn upright round the place where it is held, turned by R and hung at q."""
    def __init__(s, h, name, part, parent, R, q): s.sk = h.sk; s.name = name; s.parent = parent; s.R = R; s.q = A(*q); h.sk.add(name, parent, s.q); h.M.add(part.map(R, s.q), name, soft=0)

    def home(s, p):
        """Where it hangs now: the place for the fist, the way the shaft points, its front."""
        G, g = p.glob(s.parent); return (g + G @ (s.q - s.sk.at(s.parent))) / s.sk.meta['k'], G @ s.R @ A(0, 1, 0), G @ s.R @ A(0, 0, 1)

    def carry(s, p, S='R'): G, g = p.glob('item' + S); putbone(p, s.name, G @ HELD @ s.R.T, g)
    def put(s, p, X, pos): putbone(p, s.name, X @ s.R.T, pos)      # anywhere: X turns the upright thing


ARM = ('arm', 'fore', 'hand', 'item', 'fing', 'fing2', 'thumb')


class Deeds:
    """Moves that grow out of the idle pose of the arms and go back into it. arms: the hands of idle; also: other bones that idle moves (a lamp, a slate)."""
    def __init__(s, m, C, arms, also=()):
        s.m, s.C, s.N = m, C, still(m); v = s.N; p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], 0, (v[8], v[9], 0)); arms(p, 0., 'idle'); s.R = {b: p.R.get(b, np.eye(3)) for b in [n + S for n in ARM for S in 'LR'] + list(also)}; s.t = {b: p.t[b] for b in also if b in p.t}; s.also = also; s.hold = dict(p.hold)      # and how far aslant the thing lies in each fist, else the fingers close beside it

    def rest(s, p):
        for b, R in s.R.items(): p.R[b] = R
        for b, t in s.t.items(): p.t[b] = t
        p.hold.update(s.hold)

    def side(s, p, S, w, fn):
        """fn places hand S; w: how much of that is seen, 0 leaves it as in idle."""
        if w <= 0: return
        fn()
        if w < 1:
            for n in ARM: b = n + S; a = Rotation.from_matrix(s.R[b]); d = (a.inv() * Rotation.from_matrix(p.R.get(b, np.eye(3)))).as_rotvec(); p.R[b] = (a * Rotation.from_rotvec(d * w)).as_matrix()
            if S in s.hold and S in p.hold: p.hold[S] = s.hold[S] * (1 - w) + p.hold[S] * w

    def do(s, name, secs, T, rows, hands, marks=None, jaw=None):
        """rows may be cut short: what is missing stands as in idle. hands(p, t) calls side()."""
        rows = [tuple(q) + s.N[len(q):] for q in rows]; act(s.m, s.C, name, secs, *steps(T, rows), lambda p, t: (s.rest(p), hands(p, t)), marks, jaw=jaw)

    def fallen(s, hands, **kw):
        """hit, die and rise. hands(p, w): the hands on his knees."""
        struck(s.m, s.C, s.N, lambda p, t, mode: (s.rest(p), hands(p, 0.)), .55); kneel(s.m, s.C, s.N, lambda p, t, w: (s.rest(p), hands(p, w)), **kw)


def roads(T, **q):
    """Keyed values under one clock: roads(T, a=[...], b=[...])(t)['a']."""
    return lambda t: {n: kf(t, T, np.array(v, float)) for n, v in q.items()}


def hold(t, a, b, c, d): return smooth(a, b, t) * (1 - smooth(c, d, t))


def kite(tall=.62, wide=.205, wood='6b4a2e'):
    """A plain shield of planks, round above and pointed below, bound with iron: x across, y up, z away from him, the arm behind it at 0."""
    y0, y1 = -.60 * tall, .40 * tall; v = np.linspace(0, 1, 25); u = np.linspace(-1, 1, 13); hw = lambda v: wide * np.maximum(np.where(v > .62, np.sqrt(np.maximum(1 - ((v - .62) / .38) ** 2, 0)), 1 - (np.maximum(.62 - v, 0) / .62) ** 2.1), .10); X = lambda u, v: np.stack([u * hw(v), y0 + (y1 - y0) * v + .0 * u, .050 * (1 - (u * hw(v) / wide) ** 2) - .012], -1); U, V = np.meshgrid(u, v); s_ = sheet(X(U, V)[::-1], .016, (0, 0, 1), (1.1, .6), stuff=WOOD, col=hexc(wood)); s_.uv = s_.v[:, [1, 0]]; q = [s_]
    rim = np.concatenate([X(u, 0 * u + 1), X(0 * v[1:] + 1, v[::-1][1:]), X(u[::-1][1:], 0 * u[1:]), X(0 * v[1:-1] - 1, v[1:-1])]); q.append(tube(rim, np.tile([.010, .015], (len(rim), 1)), 8, ref=A(0, 0, 1), closed=True, stuff=METAL, col=IRON)); q.append(tube(X(u * .97, 0 * u + .62) + A(0, 0, .009), np.tile([.005, .018], (13, 1)), 8, ref=A(0, 0, 1), stuff=METAL, col=IRON)); q.append(tube(X(0 * v[1:-1], v[1:-1]) + A(0, 0, .009), np.tile([.005, .015], (23, 1)), 8, ref=A(0, 0, 1), stuff=METAL, col=IRON)); q.append(lathe([(0, .046), (.022, .042), (.044, .026), (.056, .006), (.072, .003), (.074, -.004)], 22, stuff=METAL, col=IRON).map(rot((1, 0, 0), PI / 2), X(np.array(0.), np.array(.62)) + A(0, 0, .008)))
    q += [lathe([(0, .006), (.007, .004), (.010, 0)], 8, stuff=METAL, col=BRASS).map(rot((1, 0, 0), PI / 2), X(np.array(x), np.array(y)) + A(0, 0, .010)) for x, y in ((-.7, .62), (.7, .62), (0, .90), (0, .25))]; return join(q)


def longhair(H_, col, tip, part=.0, length=.26, n=240, wide=.0062, seed=3, back=.0, high=.170, chains=True, curl=.05, face=.8, hat=None):
    """Long hair, parted, falling behind the shoulders on swinging bones. face: how far it falls before the ears."""
    h = H_.h; sk = H_.sk; hk = H_.hk; hd = H_.J['head']; line0 = H.fringe(high, .096, back); line = line0 if hat is None else (lambda q: np.minimum(line0(q), hat[0] + hat[1] * q[..., 2] - q[..., 1])); c = hexc(col); kp = H.outside(h, .009, .85, .75, hat); H_.onhead(H.cap(h, line, .008, 2600, c * .7)); g = np.random.default_rng(seed); ch = []
    if chains:
        for i, x in enumerate((.052, 0., -.052)): pts = [hd + A(x, .055 - j * (length + .05) / 4, -.098 - .006 * j - .012 * (j > 1) - (.0 if x else .010)) * hk for j in range(5)]; ch.append(sk.chain('hair%d_' % i, 'head', pts, .024, stiff=.75, drag=.36, grav=.35, kind='hair'))
        for q in H_.M.parts: q.w = np.pad(q.w, ((0, 0), (0, len(sk.names) - q.w.shape[1])))
    for lay, (N, li) in enumerate(((n, 0.), (n, .5), (int(n * .7), 1.))):
        p, nn, _ = H.scalp(h, N, line, seed + lay, (part, .25, .0)); m = 34; z = np.linspace(.085, -.09, m); q = h['clay'].hit(np.stack([part + .0035 * np.where(np.arange(m) % 2, 1, -1), np.full(m, .32), z], 1), A(0, -1, 0), .001); q = q[line(q) > .001]; p = np.concatenate([p, q]); nn = h['clay'].slope(p); sd = np.where(p[:, :1] > part, 1., -1.); up_ = smooth(.13, .19, p[:, 1])[:, None]; d = np.concatenate([sd * .85, np.full_like(sd, -.25), -.55 + .80 * smooth(.02, .075, p[:, 2:3])], 1) * up_ + A(0, -1, -.45) * (1 - up_); d = d - nn * (d * nn).sum(1, keepdims=True) + nn * (.06 + .10 * li) + g.normal(size=p.shape) * .06
        bk = smooth(.02, -.03, p[:, 2]); total = (length * (face * (1 - bk) + bk) + np.maximum(p[:, 1] - .05, 0) * 1.25) * g.uniform(.88, 1.06, len(p)); bd = np.stack([-p[:, 0] * 1.5 * bk + sd[:, 0] * .05, np.full(len(p), -1.), -.42 * (1 - bk) - .04], 1)
        k = locks(p + nn * .0066, d, total, wide * g.uniform(.8, 1.25, len(p)), .34, 13, 5, bd, 1.9, curl, seed + 30 + lay, col=c * (.86 + .1 * lay), tipcol=hexc(tip) * (.86 + .1 * lay), norm=nn, vary=.16, stuff=HAIR, keep=kp); w = None
        if chains: v = k.v; dn = np.clip((.055 - v[:, 1]) / (length + .05), 0, 1); x = np.clip(1 - v[:, 0] / .052, 0, 2); i0 = np.minimum(x.astype(int), 1); fr = x - i0; W3 = [along(sk, k, q, dn, 'head') for q in ch]; w = sum(W3[i] * np.where(i0 == i, 1 - fr, np.where(i0 == i - 1, fr, 0))[:, None] for i in range(3))
        H_.onhead(k, w=w)
    return ch


def beard(H_, col, tip, length=.06, n=220, wide=.0050, mous=True, full=1., seed=6, wild=.10, taper=.5, chin=True, mlong=.030, curlup=0., chains=0):
    """A beard laid lock by lock over jaw and chin, and a moustache."""
    h = H_.h; c = hexc(col); g = np.random.default_rng(seed); q = h['q']; my = .0375 - .006 * (q['long'] - 1); kp = H.outside(h, .003); sk = H_.sk; hk = H_.hk; hd = H_.J['head']; ch = None
    def line(p):
        ax = np.abs(p[..., 0]); y, z = p[..., 1], p[..., 2]; top = my + .004 + .050 * smooth(.036, .066, ax) * full; low = -.030; mouth = np.sqrt((ax / .028) ** 2 + ((y - my) / .0125) ** 2) - 1; return np.minimum(np.minimum(top - y, y - low), np.minimum(z + .004 - .03 * (y > .06), mouth * .01))
    if chains:
        L = length * 1.0; pts = [hd + A(0, .000 - L * j / chains, .078 - .004 * j) * hk for j in range(chains + 1)]; ch = sk.chain('beard', 'jaw', pts, .025, stiff=1.1, drag=.45, grav=.3, kind='hair')
        for m_ in H_.M.parts: m_.w = np.pad(m_.w, ((0, 0), (0, len(sk.names) - m_.w.shape[1])))
    if chin:
        for lay, (N, li) in enumerate(((n, .25), (n, .55), (int(n * .5), .9))):
            i = np.arange(N * 14) + .5; ph = np.arccos(1 - 2 * i / (N * 14)); th = np.pi * (1 + 5 ** .5) * i; dd = np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], 1); o = A(0, .045, .02); p = h['clay'].hit(o + dd * .16, -dd, .0008); p = p[line(p) > 0]; p = p[g.permutation(len(p))[:N]]
            if not len(p): continue
            nn = h['clay'].slope(p); mid = np.exp(-(p[:, 0] / .034) ** 2); ln = length * (1 - taper * (1 - mid)) * g.uniform(.75, 1.15, len(p)) * (.55 + .45 * smooth(.09, .02, p[:, 1])); d = nn * li * (.45 + 3.2 * min(length, .17)) + A(0, -1, .10) + g.normal(size=p.shape) * wild; bd = np.stack([-p[:, 0] * 9, np.full(len(p), -1.), .10 + 0 * mid], 1)
            k = locks(p - nn * .0008, d, ln, wide * g.uniform(.8, 1.2, len(p)), .4, 8 if length > .1 else 5, 5, bd, .30, .06, seed + lay + 40, col=c * (.85 + .1 * lay), tipcol=hexc(tip) * (.85 + .1 * lay), norm=nn, vary=.2, stuff=HAIR, keep=kp); W = np.zeros((len(k.v), len(sk.names))); jw = smooth(.055, .030, np.abs(k.v[:, 0])); W[:, sk.i('jaw')] = jw; W[:, sk.i('head')] = 1 - jw
            if ch: dn = np.clip(-(k.v[:, 1]) / length, 0, 1); C = along(sk, k, ch, dn, 'jaw'); u = smooth(.02, .2, dn)[:, None]; W = W * (1 - u) + C * u
            H_.onhead(k, w=W)
    if mous:
        n2 = 46; x = np.linspace(-.021, .021, n2) + g.normal(size=n2) * .001; r = np.stack([x, my + .0125 + g.uniform(-.002, .003, n2) - .06 * np.abs(x), np.full(n2, .14)], 1); r = h['clay'].hit(r, A(0, 0, -1), .0006); sg = np.sign(x)[:, None]; nn = h['clay'].slope(r); far = np.abs(x) / .021; d = nn * .75 + sg * A(1.0, 0, 0) * (.35 + far[:, None]) + A(0, -.75, 0) + g.normal(size=(n2, 3)) * .08; H_.onhead(locks(r - nn * .001, d, mlong * (.8 + .5 * far), wide * .85, .5, 6, 5, np.concatenate([sg * .35, np.full((n2, 1), -1. + 1.9 * curlup), 0 * sg], 1), .30, .02, seed + 90, col=c * .98, tipcol=hexc(tip), norm=nn, vary=.16, stuff=HAIR, keep=kp))
    return ch


def hood(H_, col, up_=True, grow=.020, slot=0, deep=.030, peak=.02, trim=None):
    """A hood: up over the head, or lying behind the neck."""
    k = H_.k; J = H_.J; up = H_.up; h = H_.h; hk = H_.hk
    if up_:
        c = h['clay'].like(); c = Clay((-.16, -.12, -.21), (.16, .30, .16), .0040); c.ball((0, .135, -.018), (.093 + grow, .108 + grow, .108 + grow), 0); c.ball((0, .205, -.075 - peak), (.045, .045, .06), .06); c.cone((0, .06, -.045), (0, -.10, -.035), .088 + grow, .085 + grow, .05); i = Clay((-.16, -.12, -.21), (.16, .30, .16), .0040); i.d = c.d + .011; i.ball((0, .118, .10), (.066 + grow * .5, .100 + grow * .5, .13), .02); None; c.d = np.maximum(c.d, -i.d); n = lambda p: -(1 - np.abs(2 * noise(np.stack([p[:, 0] * 16, p[:, 1] * 10 + p[:, 2] * 12, p[:, 2] * 16], 1) + 3) - 1)) ** 3 * .008; c.bend(n, .012); p = c.part(3600, stuff=CLOTH, slot=slot, col=hexc(col)); lo = smooth(.02, -.07, p.v[:, 1])[:, None]; q = p; W = np.zeros((len(p.v), len(H_.sk.names))); W[:, H_.sk.i('head')] = 1 - lo[:, 0]; W[:, H_.sk.i('neck')] = lo[:, 0] * .5; W[:, H_.sk.i('chest')] = lo[:, 0] * .5; H_.onhead(q, w=W)
    else:
        for i, (r, y, z, sx, th) in enumerate(((.088, 1.452, -.030, 1.12, .030), (.102, 1.425, -.050, 1.10, .034), (.085, 1.405, -.098, .95, .030))):
            a = np.arange(40) / 40 * TAU; P = np.stack([np.sin(a) * r * sx, up(y) / k + .026 * np.cos(a) * -1 * 1. + (-.012 * np.cos(a)) + .004 * np.sin(5 * a + i), z + np.cos(a) * r], 1) * k; t = tube(P, np.stack([np.full(40, th * .72), th * (1 + .12 * np.sin(4 * a + i) - .25 * np.cos(a))], 1) * k, 16, ref=np.stack([np.sin(a), .6 + 0 * a, np.cos(a)], 1), closed=True, shape=lambda b, i=i: 1 + .10 * np.sin(4 * b + i), stuff=CLOTH, slot=slot, col=hexc(col)); H_.M.add(t, ['chest', 'neck'], eps=.04)


def robe(H_, col, inner=None, sash=None, y1=.05, flare=.13, folds=10, wide_sleeve=.040, trim=None, slot=0, amp=1.1):
    """A long gown with wide sleeves."""
    up = H_.up; sh = H_.shirt(.014, .90, wide_sleeve, .90, col=col, amp=amp, slot=slot); H_.skirt(up(1.02), up(y1), flare, folds, .020, col, trim=trim, trimw=.05, grow=.016, rows=26, cols=90, slot=slot)
    if sash: H_.band(sh, up(1.02), .055, .010, sash, ['hips', 'spine'], lift=.008, stuff=CLOTH)
    return sh


def staff(length=1.5, below=.95, col='6b4a2e', r=.014, knob=True, crook=0., seed=2, shoe=True):
    g = np.random.default_rng(seed); n = 9; y = np.linspace(-below, length - below, n); P = np.stack([g.normal(size=n) * .006, y, g.normal(size=n) * .006], 1); R = r * (1 + g.uniform(-.12, .16, n)); q = []
    if crook: a = np.linspace(0, 4.2, 10); P = np.concatenate([P, np.stack([0 * a, y[-1] + np.sin(a) * crook + .02, crook - np.cos(a) * crook], 1)]); R = np.r_[R, np.linspace(r, r * .55, 10)]
    q.append(tube(P, R, 10, n=len(P) * 4, stuff=WOOD, col=hexc(col)))
    for i in range(4): yy = g.uniform(-below * .8, length - below - .1); a = g.uniform(0, 6.28); q.append(lathe([(0, .010), (.007, .007), (.010, 0)], 8, stuff=WOOD, col=hexc(col) * .8).map(frame((np.cos(a), 0, np.sin(a))) @ rot((1, 0, 0), PI / 2), (np.cos(a) * r * .8, yy, np.sin(a) * r * .8)))
    if knob: q.append(lathe([(0, .055), (.018, .050), (.026, .034), (.024, .014), (.014, 0)], 14, stuff=WOOD, col=hexc(col) * .9).map(None, (0, y[-1] - .01, 0)))
    if shoe: q.append(lathe([(0, -.03), (r * .9, -.03), (r * 1.25, .05), (r * 1.1, .055)], 12, stuff=METAL, col=IRON).map(None, (0, y[0], 0)))
    return join(q)


def lantern(scale=1., glow='ffb347', col=None):
    """A small cage of iron with a light inside; hangs from its ring at 0."""
    m = IRON * .7 if col is None else col; q = [tube(np.stack([np.cos(np.arange(16) / 16 * TAU) * .022, np.sin(np.arange(16) / 16 * TAU) * .022 - .022, np.zeros(16)], 1), .0028, 6, closed=True, stuff=METAL, col=m), lathe([(0, -.045), (.012, -.048), (.022, -.062), (.050, -.082), (.052, -.088), (0, -.088)], 12, stuff=METAL, col=m), lathe([(0, -.215), (.046, -.215), (.050, -.205), (.050, -.196), (0, -.196)], 12, stuff=METAL, col=m), lathe([(0, -.19), (.016, -.185), (.021, -.160), (.014, -.125), (0, -.10)], 10, stuff=GLOW, col=hexc(glow), glow=1.0)]
    for i in range(6): a = i / 6 * TAU; q.append(tube([[np.cos(a) * .045, -.20, np.sin(a) * .045], [np.cos(a) * .045, -.085, np.sin(a) * .045]], .003, 5, stuff=METAL, col=m))
    p = join(q); return p.map(None, (0, 0, 0), scale)


@person
def bram():
    """Chapter 1: the old chief of the village, bandaged arm, walking stick; the shield of his oath hangs from what was the sling."""
    h = Human(1.74, headk=1.12, wide=1.06, belly=.35, limb=1.03, seed=11); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'c98f6c'
    hd = h.head(dict(jaw=1.06, chin=1.05, brow=1.1, nose=1.25, nosew=1.12, cheek=1.02, age=.85, eye=1.02, open=.86, iris='5d6b74', haircol='8d8a86', browcol='a5a19b', browbush=1.2, browthick=1.5, lips='8f5345', ear=1.12, ruddy=1.1, bridge=.4), SK)
    H.hairdo(h, H.fringe(.186, .100, .006, .024), '77736d', 'b7b2aa', ((230, .060, .0062, .10, .40), (230, .062, .0056, .22, .42), (110, .055, .0050, .42, .4)), 5, sweep=-.25, wild=.09)
    beard(h, '8a8680', 'cfcac2', .115, 230, .0056, wild=.10, taper=.45, seed=8, mlong=.036, chains=2)
    h.trousers(col='4b4238', low=.26); h.boots(.38, '4a3222', straps=2, buckle=IRON, grow=.017)
    h.shirt(.010, .97, .010, .90, col='a89c84', arms=True)
    c = h.shirt(.022, .90, .020, .92, col='54402f', amp=1.2, open_neck=1.462); h.skirt(up(1.00), up(.52), .070, 7, .012, '54402f', grow=.026, a0=.12, a1=TAU - .12, trim='7a6248', trimw=.05)                             # brown wool coat, open in front
    b, p, n = h.band(c, up(1.00), .050, .007, '3a2619', ['hips', 'spine'], lift=.008); h.buckle(p[0], n[0], .028, BRASS, 'hips'); h.pouch(p[31], n[31], (.09, .10, .05), '5f4128')
    for i in range(4): q = c.hit(A(.018, up(1.38 - i * .085), .4)[None], A(0, 0, -1), .003)[0]; M.add(lathe([(0, .005), (.008, .004), (.011, 0)], 10, stuff=WOOD, col=hexc('2e1f14')).map(rot((1, 0, 0), PI / 2), q), 'chest' if i < 2 else 'spine')
    a = np.linspace(0, TAU, 40)[:-1]; r, nn = h.ring(c, up(1.455), 39, (0, 0, -.01), .008); h.furband(r + A(0, .004, 0), 260, .050, .0060, '6d6055', ['chest', 'neck'], seed=4, spreadk=.03, tipcol='a3968a')
    # bandage on the left forearm and the sling round the neck
    for i in range(7): t = .12 + i * .12; m = J['fore'] + (J['hand'] - J['fore']) * t; X = frame(h.d2 + A(.12 * (-1) ** i, .1, 0)); a = np.arange(18) / 18 * TAU; rr = (.056 - .010 * t) * k; P = m + (X[:, 0] * np.cos(a)[:, None] + X[:, 1] * np.sin(a)[:, None]) * rr; M.add(tube(P, np.tile([.006, .020], (18, 1)), 8, ref=P - m, closed=True, shape=SQ, stuff=CLOTH, col=hexc('cfc3a8') * (1 - .05 * (i % 2))), 'foreL')
    h.hands(skin=SK); sl = np.array([[-.075, 1.47, -.03], [.02, 1.40, .115], [.10, 1.24, .17], [.15, 1.12, .20]]); 
    h.strap(c, [(-.080, up(1.455), -.04), (-.050, up(1.43), .07), (.02, up(1.33), .14), (.075, up(1.22), .15), (.13, up(1.14), .12)], .05, 'cfc3a8', h.TR, stuff=CLOTH, lift=.012)
    h.held(staff(1.36, .92, '6b4a2e', .0145, seed=4, crook=.0)); m = Mover(h, .16, dict(hipz=-.02, feet=((.02, .05), (.03, -.05)))); C = hop(h, dict(cuoi=.1, cau=.25, nheo=.2)); base = held_arms(m, at=(-.31, 1.00, .24), shaft=(-.03, 1, .05), talk=False)

    h.sk.add('shield', 'foreL', (J['fore'] + J['hand']) / 2 + A(.766, .643, 0) * .095); sd = kite(); R0 = frame(A(.766, .643, 0), (0, 0, 1)); sd.v = sd.v @ R0.T + h.sk.at('shield'); sd.n = sd.n @ R0.T; M.add(sd, 'shield', soft=0)

    def shield(p, goal, out, elbow=(.75, -.35, -.8), low=0.):
        """The left wrist goes to goal, the shield lies on the outside of the forearm and looks to out; low: how far it slips down through the straps."""
        m.hand(p, 'L', goal, elbow, curl=1.15); a, b = p.glob('foreL')[1], p.glob('handL')[1]; f = unit(b - a); n = unit(A(*out)); n = unit(n - f * (n @ f)); y = A(0, 1, 0); y = unit(y - n * (y @ n)); putbone(p, 'shield', np.stack([np.cross(y, n), y, n], 1) @ R0.T, a + (b - a) * .60 + n * .095 - y * low); return p
    near = lambda p, S, o: p.glob('arm' + S)[1] / k + A(*o); S0 = A(.125, -.385, .215); O0 = A(1, .02, .22); foot_ = A(-.2815, .05, .1925); U0 = A(-.03, 1, .05); G0 = lambda p, u: m.grip(p, 'R', foot_ + unit(u) * .951, u)      # the stick turns about its foot, which stays on the ground

    def arms(p, t, mode):
        c = np.cos(TAU * t)
        if mode == 'run': m.grip(p, 'R', near(p, 'R', (-.10, -.36 + .02 * wave(t, 2), .06 + .10 * c)), (.06, .42 + .04 * wave(t, 2), .90), (0, 1, 0), elbow=(-.6, .1, -1)); shield(p, near(p, 'L', (.10, -.31 + .015 * wave(t, 2), .26 - .05 * c)), (1, .05, .55)); return
        base(p, t, mode); shield(p, near(p, 'L', S0 + (A(0, .004, 0) * wave(t) if mode != 'walk' else A(0, .006 * wave(t, 2), -.045 * c))), O0)
    common(m, C, arms, None, dict(stride=.46, lift=.055, lean=.02), dict(speed=3.6, stride=.74, lift=.17, lean=.17, bob=.034, duty=.40), wspeed=.95)
    N = (0, .01, 0, .017, -.010, -.02, 0, 0, 0, .067, .02, .05, 0, 0, .03, -.05, 0, 0); mix = lambda T, *q: (lambda t: [kf(t, T, x) for x in q])
    struck(m, C, N, arms, .55); kneel(m, C, N, lambda p, t, w: (G0(p, U0 * (1 - w) + A(-.13, .92, .42) * w), shield(p, near(p, 'L', S0 * (1 - w) + A(.13, -.36, .24) * w), O0)), deep=.465)
    # the stick comes down from over the shoulder, behind the shield
    T = [0, .26, .46, .56, .68, .86, 1]; g_ = mix(T, [(-.31, 1.0, .24), (-.40, 1.50, .02), (-.33, 1.13, .60), (-.33, 1.05, .62), (-.33, 1.05, .62), (-.33, 1.06, .36), (-.31, 1.0, .24)], [U0, (-.10, .92, -.38), (.10, .30, .95), (.10, .06, 1), (.10, .06, 1), (.0, .85, .5), U0], [S0, (.0, -.24, .32), (.10, -.28, .26), (.11, -.29, .25), (.11, -.29, .25), (.11, -.35, .23), S0], [O0, (.45, .05, 1), (.9, .05, .6), (.95, .05, .5), (.95, .05, .5), (1, .03, .3), O0])
    def swing(p, t): a, u, s_, o = g_(t); m.grip(p, 'R', a, u, (0, 0, 1) if abs(unit(u)[2]) < .75 else (0, 1, 0), elbow=(-.7, -.3, -.9)); shield(p, near(p, 'L', s_), o)
    H_ = (.24, .42, 0, .01, -.10, .16, .10, .20, -.05, -.45, .04, .34, 0, 0, .03, -.05, 0, .50); act(m, C, 'attack1', 1.35, T, [N, (-.06, -.45, 0, -.02, -.03, .0, 0, -.20, .02, .50, .03, .20, .06, 0, .03, -.05, 0, .05), (.20, .30, 0, .01, -.09, .14, .08, .15, -.05, -.3, .04, .34, 0, 0, .03, -.05, 0, .45), H_, H_, (.08, .1, 0, .01, -.03, .05, .02, .05, 0, -.05, .03, .18, .05, 0, .03, -.05, 0, .12), N], swing, dict(strike=.65))
    # the shield is set on the ground, he goes down behind it on one knee and shouts
    T = [0, .20, .36, .44, .78, .90, 1]; P = (.40, -.05, 0, .0, -.465, .37, .12, 0, -.36, .04, .02, .05, 0, 1.15, .06, .56, 0, 0); P2 = (.46, -.05, 0, .0, -.475, .37, .14, 0, -.50, .04) + P[10:]
    def plant(p, t): w = smooth(0, .36, t) * (1 - smooth(.78, 1, t)); G0(p, U0 * (1 - w) + A(-.24, .95, .40) * w); a = near(p, 'L', S0); b = A(.12, .33, .74); shield(p, a * (1 - w) + b * w + A(.0, .10, .06) * np.sin(PI * w), O0 * (1 - w) + A(.05, .10, 1) * w, elbow=(.85, -.1 + .3 * w, -.8), low=.115 * w)
    act(m, C, 'skill', 1.3, T, [N, (.06, -.03, 0, .0, -.12, .12, 0, 0, .02, .05, .02, .05, 0, .40, .06, .28, .08, 0), P, P2, P, (.12, 0, 0, .01, -.12, .13, .02, 0, -.05, .05, .02, .05, 0, .45, .05, .26, .07, 0), N], plant, dict(strike=.47), jaw=([0, .30, .40, .72, .84, 1], [0, .05, .42, .36, 0, 0]))
    dong_doi(m, C, dat=dict(R=((-.52, .035, -.05), (-.25, 0, 1), None)), khien=((.50, .30, .05), (1, .35, .1)), tay=dict(L='goi'), nhin=(.04, .10, 0))
    h.finish(OUT + '/bram.bin', C)


@person
def odo():
    """Chapter 2: a hunter, green hood, longbow in his hand, boots of fur."""
    h = Human(1.80, headk=1.10, wide=1.0, limb=1.03, seed=21); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'bb835d'
    h.head(dict(jaw=1.02, chin=1.05, brow=1.15, nose=1.1, bridge=.5, thin=.7, age=.38, eye=1.0, open=.84, iris='5e7146', haircol='3a2a1d', browcol='35261a', browtilt=.004, stubble=.7, lips='8f5444', cheek=1.1), SK)
    H.hairdo(h, H.fringe(.172, .104, .02), '3b2a1d', '6a4b33', ((200, .050, .0060, .10, .4), (160, .050, .0054, .2, .4)), 3, sweep=.5); beard(h, '3b2a1d', '5f4430', .024, 420, .0026, taper=.3, wild=.10, mlong=.024)
    hood(h, '3f5a34'); h.trousers(col='5a4c38', low=.30); h.boots(.42, '5a3f29', straps=3, buckle=IRON, fur='8b765c', grow=.018); h.shirt(.011, .97, .010, .90, col='8c8468')
    v = h.shirt(.021, 0, 0, .95, col='5e4128', arms=False, stuff=LEATHER, open_neck=1.455, amp=.6); h.skirt(up(1.00), up(.66), .060, 6, .010, '3f5a34', grow=.022, trim='6f7d4a', trimw=.06)
    h.cape(up(1.455), up(.74), 3.0, .14, '3f5a34', 7, .022, inner='2f4227', lift=.036, segs=3, tatter=.09)
    b, p, n = h.band(v, up(1.00), .044, .006, '35241a', ['hips', 'spine'], lift=.008); h.buckle(p[0], n[0], .023, BRASS, 'hips'); h.pouch(p[9], n[9], (.075, .085, .045), '6b4a2f'); h.pouch(p[14], n[14], (.06, .07, .04), '4e3522')
    q = p[33] + n[33] * .02; M.add(join([box((0, -.09, 0), (.022, .20, .030), None, .006, stuff=LEATHER, col=hexc('3d2919')), lathe([(.010, .0), (.012, .02), (.010, .05), (.013, .09), (0, .095)], 10, stuff=WOOD, col=hexc('7a5636'))]).map(rot((0, 0, 1), .12), q), 'hips')      # hunting knife
    h.strap(v, [(-.12, up(1.42), .07), (-.03, up(1.28), .15), (.09, up(1.10), .14), (.15, up(1.02), .05)], .030, '3b281b', h.TR)
    for i in range(3): m_ = J['fore'] + (J['hand'] - J['fore']) * (.35 + i * .2); X = frame(h.d2); a = np.arange(18) / 18 * TAU; P = m_ + (X[:, 0] * np.cos(a)[:, None] + X[:, 1] * np.sin(a)[:, None]) * (.052 - .005 * i) * k; M.add(tube(P, np.tile([.006, .030], (18, 1)), 8, ref=P - m_, closed=True, shape=SQ, stuff=LEATHER, col=hexc('55391f')), 'foreL', mirror=True)
    h.hands(skin=SK)
    # the longbow in the left hand, with a string that can be drawn; the quiver behind the right shoulder
    sk = h.sk; gl = h.grip.copy(); toZ = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]); br = .155; f2 = lambda q: q @ toZ.T + gl; tips = [A(0, s * .73, -br) for s in (1, -1)]
    for s, b in ((1, 'bowU'), (-1, 'bowD')): sk.add(b, 'itemL', f2(A(0, s * .12, 0)), f2(tips[s < 0]), .02)
    sk.add('nock', 'itemL', f2(A(0, 0, -br)), None, .01); M.add(tube([[0, -.13, 0], [0, 0, -.004], [0, .13, 0]], [.0165, .019, .0165], 10, n=9, stuff=LEATHER, col=hexc('3a2619')).map(toZ, gl), 'itemL', soft=0)
    for s, b in ((1, 'bowU'), (-1, 'bowD')):
        P = curve([(0, s * .11, .0), (0, s * .36, -.018), (0, s * .58, -.075), (0, s * .73, -br), (0, s * .765, -br - .004)], 22); M.add(tube(P, np.stack([np.linspace(.0135, .006, 22), np.linspace(.0165, .007, 22)], 1), 8, stuff=WOOD, col=hexc('5c3c22')).map(toZ, gl), b, soft=0); e = tips[s < 0]; st = tube(np.linspace(e, (0, 0, -br), 9), .0016, 5, stuff=CLOTH, col=hexc('cbbf9f')).map(toZ, gl); W = np.zeros((len(st.v), len(sk.names))); q = np.clip(np.linalg.norm(st.v - f2(e), axis=1) / .73, 0, 1); W[:, sk.i(b)] = 1 - q; W[:, sk.i('nock')] = q; M.add(st, w=W)
    R2 = rot((0, 0, 1), .36) @ rot((1, 0, 0), .06); Qp = A(-.055, up(1.22), -.205); qv = [lathe([(0, -.26), (.040, -.26), (.044, -.25), (.052, .16), (.056, .165), (.056, .19), (.048, .19), (.046, .0)], 16, stuff=LEATHER, col=hexc('5d3e25'))]; LEN = .36
    def arrow(i): return join([tube([[0, -LEN, 0], [0, .30, 0]], .0036, 6, n=3, stuff=WOOD, col=hexc('a98a5c')), lathe([(.0036, .285), (.009, .30), (0, .345)], 6, stuff=METAL, col=IRON)] + [sheet(np.array([[[0, -LEN + .02 + .09 * u, 0], [.015 * np.sin(PI * (.2 + .7 * (1 - u))), -LEN + .01 + .09 * u, 0]] for u in np.linspace(0, 1, 5)]), .001, (0, 0, 1), hem=False, stuff=FEATHER, col=hexc('7f8a5a' if i % 2 else 'b9ad8d')).map(rot((0, 1, 0), w)) for w in (0, 2.1, 4.2)])
    flip = rot((1, 0, 0), PI); at = lambda i: Qp + R2 @ A(np.cos(i * 2.4) * .028, .075 + .012 * np.sin(i * 3.), np.sin(i * 2.4) * .028)
    for i in range(3, 8): qv.append(arrow(i).map(R2.T @ R2 @ flip, R2.T @ (at(i) - Qp)))
    M.add(join(qv).map(R2, Qp), 'chest'); FLY = ('arrow', 'arrow2', 'arrow3'); [sk.add(b, 'chest', at(i)) for i, b in enumerate(FLY)]; [M.add(arrow(i).map(R2 @ flip, at(i)), b, soft=0) for i, b in enumerate(FLY)]; sk.meta['flies'] = list(FLY)
    m = Mover(h, .03, dict(turn=.06)); C = hop(h, dict(cuoi=.38)); near = lambda p, S, o: p.glob('arm' + S)[1] / k + A(*o); hk = h.hk

    def arms(p, t, mode):
        c = np.cos(TAU * t)
        if mode == 'run': m.grip(p, 'L', near(p, 'L', (.15, -.36 + .02 * wave(t, 2), .06 - .12 * c)), (.10, .30, .95), (.25, -1, .3), elbow=(.6, 0, -1)); m.swing(p, t, 1, 1., 'R'); return
        if mode == 'walk': m.grip(p, 'L', near(p, 'L', (.11, -.42, .13 - .04 * c)), (-.10, .72, .68), (.35, -.68, .7), elbow=(.7, -.4, -1)); m.swing(p, t, 0, .9, 'R'); return
        m.grip(p, 'L', near(p, 'L', (.095, -.375 + .004 * wave(t), .19)), (-.22, .88, .36), (.30, -.30, .9), elbow=(.8, -.5, -.8)); q = wave(t, 1) * .5 + .5
        if mode == 'talk': m.hand(p, 'R', (-.30 - .04 * wave(t, 2), 1.10 + .10 * q, .30 + .03 * wave(t, 3)), (-.6, -.8, -.6), along=(-.35, .15 + .3 * wave(t, 2), .8), palm=(.35, .8, .1), curl=.3)
        else: m.hand(p, 'R', near(p, 'R', (-.105, -.468 + .004 * wave(t), .055)), curl=.42)
    common(m, C, arms, None, dict(), dict(speed=4.7, stride=.90), wspeed=1.35); N = (0, .069, 0, .017, -.010, 0, 0, 0, 0, .067, .012, .02, 0, 0, .012, -.03, 0, 0)
    struck(m, C, N, arms); kneel(m, C, N, lambda p, t, w: (m.grip(p, 'L', near(p, 'L', A(.095, -.375, .19) * (1 - w) + A(.12, -.34, .24) * w), A(-.22, .88, .36) * (1 - w) + A(-.10, .62, .78) * w, (.30, -.30, .9), elbow=(.8, -.5, -.8)), m.hand(p, 'R', near(p, 'R', A(-.105, -.468, .055) * (1 - w) + A(-.02, -.43, .24) * w), curl=.42 + .2 * w)))

    def fist(p, goal, along_, w, curl):
        """The fingers of the right hand, not the wrist, come to goal (metres)."""
        q = A(*goal)
        for _ in range(4):
            el = A(-.9, .35, -.7) * w + A(-.55, -.35, -1) * (1 - w); m.hand(p, 'R', q / k, el, curl=curl); a = Rotation.from_matrix(p.R.get('handR', np.eye(3))); m.hand(p, 'R', q / k, el, along=along_, palm=unit(A(1, 0, 0) * (1 - w) + A(.55, -.75, .1) * w), curl=curl); b = Rotation.from_matrix(p.R['handR']); p.R['handR'] = (a * Rotation.from_rotvec((a.inv() * b).as_rotvec() * smooth(0, .5, w))).as_matrix(); q = q + A(*goal) - p.glob('fingR')[1]
        return p.glob('fingR')[1]

    def loose(name, secs, hits, low):
        """One arrow for each of hits (seconds): out of the quiver, on the string, to the cheek, away."""
        t0 = hits[0] - .58; t1 = hits[-1] + .16; D = (.02, -1.0, 0, 0, -.04 - low, .12, 0, -.42, 0, 1.25, .04, .32 + low, 0, 0, .02, -.03, 0, .25 + 2 * low)
        def fn(p, ti):
            t = ti * secs; w = smooth(.04, t0 + .14, t) * (1 - smooth(t1, secs - .04, t)); H, hp = p.glob('head'); X, xp = p.glob('chest'); ck = hp + H @ A(-.088, .030, .088) * hk; aim_at = ck + A(-.0045, -.045, .565) * k; c0 = near(p, 'L', (.095, -.375, .19)) * k; u = unit(A(-.22, .88, .36) * (1 - w) + A(.10, 1, .0) * w); m.grip(p, 'L', (c0 * (1 - w) + aim_at * w) / k + A(.14, .02, .08) * np.sin(PI * w), u, A(.30, -.30, .9) * (1 - w) + A(0, 0, 1) * w, elbow=A(.8, -.5, -.8) * (1 - w) + A(.75, -.65, -.1) * w); GI, gi = p.glob('itemL'); rest = GI @ sk.off('nock') + gi + u * .045
            m.hand(p, 'R', near(p, 'R', (-.105, -.468, .055)), curl=.42); hang = p.glob('fingR')[1]; keys = [(0, hang)]
            for i, L in enumerate(hits): tail = xp + X @ (at(i) + R2 @ A(0, LEN - .01, 0) - sk.at('chest')); keys += [(L - .58, tail), (L - .44, hp + H @ A(-.25, .06, .04) * hk), (L - .30, rest), (L - .10, ck), (L, ck), (L + .05, ck + A(-.06, .01, -.08))]
            keys.append((secs, hang)); j = max(i for i, q in enumerate(keys) if q[0] <= t + 1e-6); j = min(j, len(keys) - 2); f = smooth(keys[j][0], keys[j + 1][0], t); goal = keys[j][1] * (1 - f) + keys[j + 1][1] * f; n = sum(t >= L - 1e-6 for L in hits); held = n < len(hits) and hits[n] - .58 <= t; on = held and t >= hits[n] - .30 - 1e-6; f_ = fist(p, goal, unit(A(0, -1, .1) * (1 - w) + unit(gi + u * .045 - ck) * w), w, .42 + .75 * float(held))
            if on: pull = np.linalg.norm(f_ - rest); putbone(p, 'nock', GI, f_ - u * .0); b = min(pull * .42, .30); p.turn('bowU', -b); p.turn('bowD', b)
            for i, L in enumerate(hits):
                q = smooth(L - .56, L - .30, t); dv = unit(X @ R2 @ A(0, -1, 0) * (1 - q) + unit(gi + u * .045 - f_) * q)
                if i == n and held: putbone(p, FLY[i], aim_(A(0, 1, 0), dv) @ (R2 @ flip).T, f_ + dv * LEN)
                elif L <= t < L + .24: dv = unit(aim_at + u * .045 - ck); putbone(p, FLY[i], aim_(A(0, 1, 0), dv) @ (R2 @ flip).T, ck + dv * (LEN + (t - L) * 36))
        B = (.02, -.14, 0, .01, -.05 - low, .09, 0, -.10, 0, .22) + D[10:]; T, rows = [0, (t0 - .10) * .55], [N, tuple(np.array(N) * .5 + np.array(B) * .5 + A(*[0] * 12, .06, *[0] * 5))]
        for L in hits: T += [L - .59, L - .50, L - .24, L + .05]; rows += [B, B, D, D]
        T += [(hits[-1] + .05 + secs) * .5 + .04, secs]; rows += [rows[1], N]; act(m, C, name, secs, [x / secs for x in T], rows, fn, {'strike' + str(i + 1) * (i > 0): L for i, L in enumerate(hits)})
    loose('attack1', 1.5, (.9333,), 0.); loose('skill', 3.0, (.9333, 1.7, 2.4667), .06)
    dong_doi(m, C, dat=dict(L=((.46, .04, -.12), (.15, 0, 1), (1, 0, 0))), tay=dict(R='goi'), nhin=(-.05, .30, 0))
    h.finish(OUT + '/odo.bin', C)


@person
def maud():
    """Chapter 3: an old widow, black shawl, long dark dress, a small lantern."""
    h = Human(1.60, fem=.9, headk=1.14, wide=.98, belly=.18, limb=.92, bust=.75, seed=31); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'd0a184'
    h.head(dict(jaw=.98, chin=.95, brow=.8, nose=1.12, cheek=1.05, age=.80, fem=.8, eye=1.08, open=.90, iris='6b7f86', haircol='b9b6b1', browcol='a7a39c', lips='94605a', thin=.12, fat=.15, smile=.4, browup=.002, ear=1.05), SK)
    line = H.fringe(.178, .098, .012); longhair(h, '9b9792', 'cfccc6', .0, .10, 170, .0058, chains=False, seed=7)
    for i, (r, y) in enumerate(((.040, .0), (.030, .010), (.018, .020))): a = np.arange(26) / 26 * TAU; P = np.stack([np.cos(a) * r, .140 + np.sin(a) * r, np.full(26, -.128 - y)], 1); h.onhead(tube(P, .0145 - .002 * i, 9, closed=True, stuff=HAIR, col=hexc('a8a49e'), shape=lambda b: 1 + .08 * np.sin(7 * b)))
    dress = h.shirt(.012, .97, .012, .92, col='2e2b36', amp=1.0); h.skirt(up(1.03), up(.055), .20, 11, .022, '2e2b36', grow=.016, rows=26, cols=96, trim='4b4354', trimw=.035); h.boots(.16, '2a1f1a', straps=0, grow=.010)
    h.skirt(up(1.035), up(.30), .195, 5, .012, '6e665c', grow=.084, a0=-.75, a1=.75, cols=48, rows=26, thick=.016, trim='8c8272', trimw=.03); h.band(dress, up(1.03), .034, .008, '4a4038', ['hips', 'spine'], lift=.012, stuff=CLOTH)
    G, W, T, U = h.cape(up(1.468), up(.86), 5.1, .085, '1d1b22', 11, .016, inner='15141a', lift=.030, segs=3, tatter=.04, bottom=lambda u: -.12 * np.cos(u) * k, stiff=.9); g = np.random.default_rng(4); n = G.shape[1]; i = np.repeat(np.arange(n), 4); rt = G[-1][i] + g.normal(size=(len(i), 3)) * .003; fr = locks(rt, np.tile(A(0, -1, 0), (len(i), 1)), .060, .0026, .8, 4, 4, seed=3, col=hexc('25232b'), stuff=CLOTH, vary=.1); M.add(fr, w=W(np.ones(len(fr.v)), np.repeat(np.repeat(U[0], 4), len(fr.v) // len(i))))
    q = dress.hit(A(0, up(1.40), .4)[None], A(0, 0, -1), .030)[0]; M.add(join([lathe([(0, .008), (.010, .007), (.018, .003), (.020, 0)], 18, stuff=METAL, col=STEEL, edge=.4), lathe([(0, .013), (.008, .009), (.009, .006)], 10, stuff=STONE, col=hexc('3d6a78'))]).map(rot((1, 0, 0), PI / 2 - .3), q), 'chest')
    h.hands(skin=SK); lan = lantern(1.05); lan = join([lan, tube(np.stack([np.zeros(12), .0 + 0 * np.arange(12), np.linspace(-.05, .05, 12)], 1), .006, 8, stuff=WOOD, col=hexc('5a3d26'))]); M.add(lan, None, w=np.zeros((len(lan.v), len(h.sk.names)))); M.parts.pop(); pt = h.sk.at('itemL'); h.sk.add('lamp', 'itemL', pt + A(0, -.004, 0)); M.add(lan.map(rot((0, 1, 0), 0), pt), 'lamp', soft=0); h.sk.meta['lights'] = [dict(bone='lamp', off=[0, -.15, 0], col='ffb861', range=4.5, power=1.6)]
    def vial(c, fill='7fe0a0'): return join([lathe([(0, -.040), (.018, -.039), (.029, -.026), (.030, -.012), (.022, .004), (.0115, .014), (.0105, .030), (.0145, .033), (.0145, .038), (0, .038)], 16, stuff=GLOW, col=hexc(fill) * c, glow=.45), lathe([(0, .060), (.009, .058), (.010, .036), (0, .034)], 10, stuff=WOOD, col=hexc('8a6238')), lathe([(.0118, .012), (.0150, .016), (.0150, .022), (.0118, .026)], 12, stuff=CLOTH, col=hexc('b9a77c'))])
    r_, n_ = h.ring(dress, up(1.018), 44, lift=.034); vp = [r_[i] + n_[i] * .034 + A(0, -.020, 0) for i in (39, 36, 33)]; M.add(join([vial(c, f).map(None, q) for c, f, q in ((.95, 'e8b04a', vp[1]), (.9, '8fb4e8', vp[2]))]), 'hips', soft=0); lo = Prop(h, 'lo', vial(1.), 'hips', np.eye(3), vp[0]); h.sk.meta['flies'] = ['lo']
    m = Mover(h, .22, dict(hipz=-.02)); C = hop(h, dict(cuoi=.3, lo=.1)); BAR = A(.95, .04, -.25); BY = eul(0, np.arctan2(.95, -.25), 0)

    def arms(p, t, mode):
        if mode == 'run': m.grip(p, 'L', near(p, 'L', (.10, -.20 + .012 * wave(t, 2), .33 - .03 * np.cos(TAU * t))), BAR, (0, 1, 0), elbow=(.5, -1, -.4)); p.face('lamp', eul(.16 + .08 * wave(t, 2), 0, .10 * wave(t, 1, .2)) @ BY); m.swing(p, t, 1, .8, 'R'); return
        s_ = .012 * wave(t, 2 if mode == 'walk' else 1); m.grip(p, 'L', (.235, 1.10 + .5 * s_, .295), BAR, (0, 1, 0), elbow=(.5, -1, -.4)); p.face('lamp', eul(.05 * wave(t, 1), 0, .07 * wave(t, 1, .2)) @ BY)
        if mode == 'walk': m.swing(p, t, 0, .7, 'R')
        elif mode == 'talk': m.hand(p, 'R', (-.20 + .03 * wave(t, 2), 1.10 + .07 * wave(t, 1), .29), (-.7, -.8, -.5), along=(-.3, .2 + .25 * wave(t, 2), .85), palm=(.35, .8, .1), curl=.35)
        else: m.hand(p, 'R', (-.045, 1.215 + .003 * wave(t), .170), (-.9, -.6, -.4), along=(.8, .45, .2), palm=(0, 0, -1), curl=.6)
    common(m, C, arms, None, dict(stride=.40, lift=.045, lean=.02), dict(speed=3.3, stride=.66, lift=.13, lean=.16, bob=.028, duty=.42, heel=.8), wspeed=.85)
    D = Deeds(m, C, arms, ('lamp',)); lamp = lambda p, a=0.: p.face('lamp', eul(a, 0, .0412) @ BY); L0 = lambda p, o=(0, 0, 0): m.grip(p, 'L', near(p, 'L', A(.115, -.215, .285) + A(*o)), BAR, (0, 1, 0), elbow=(.5, -1, -.4))
    D.fallen(lambda p, w: (D.side(p, 'L', w, lambda: L0(p, (.02, -.16, -.02))), lamp(p)))

    def cast(name, secs, T, rows, keys, grab, away, fly, lamp_, marks, end):
        g_ = roads(T, a=[k_[0] for k_ in keys], u=[k_[1] for k_ in keys], c=[[k_[2]] for k_ in keys], l=lamp_); left = {}
        def hands(p, t):
            v = g_(t); D.side(p, 'L', hold(t, .0, grab, end - .1, 1), lambda: L0(p, v['l'])); lamp(p, .25 * np.sin(TAU * 1.5 * t) * np.sin(PI * t)); q, u, f = lo.home(p); w = smooth(grab * .92, T[2], t); D.side(p, 'R', hold(t, 0, grab * .92, end - .06, 1), lambda: m.grip(p, 'R', q * (1 - w) + near(p, 'R', v['a']) * w, unit(u * (1 - w) + v['u'] * w), unit(A(0, .1, 1)), elbow=(-.7, -.7, -.2), curl=v['c'][0]))
            if grab * .92 <= t <= away: lo.carry(p); G, g = p.glob('itemR'); left['q'] = (G @ HELD, g)
            elif t > away and 'q' in left:
                x = (t - away) * secs; at = fly(left['q'][1], x)
                if at is not None: lo.put(p, left['q'][0] @ rot((1, 0, 0), 9 * x), at)
        D.do(name, secs, T, rows, hands, marks)
    # a vial from the belt, over the shoulder and away
    T = [0, .20, .40, .53, .64, .82, 1]; A0 = (-.03, -.30, .10)
    cast('attack1', 1.45, T, [(), (.10, -.12, 0, .01, -.03, -.02, .02, -.05, .12, .0), (-.12, -.62, .05, -.01, -.03, -.05, -.03, -.26, .02, .72, .03, .16, .05, 0, .02, -.05, 0, .08), (.20, .34, -.03, .01, -.05, .09, .06, .14, -.04, -.30, .03, .27, 0, 0, .02, -.06, 0, .55), (.30, .52, -.04, .01, -.06, .11, .08, .20, -.06, -.46, .03, .27, 0, 0, .02, -.06, 0, .65), (.10, .15, 0, .01, -.03, .03, .02, .05, 0, -.05, .025, .15, .05, 0, .02, -.05, 0, .15), ()],
         [(A0, (0, 1, 0), 1.25), (A0, (0, 1, 0), 1.25), ((-.17, .16, -.16), (.6, .65, -.25), 1.25), ((-.02, .20, .44), (.75, .15, -.55), .75), ((.17, -.16, .38), (.75, .5, .4), .35), ((.02, -.32, .20), (.3, .8, .4), .6), ((.0, -.32, .15), (0, 1, 0), .6)],
         .20, .53, lambda g, x: g + A(0, 1.6 * x - 4.9 * x * x, 13 * x) if x < .22 else None, [(0, 0, 0), (0, 0, 0), (.0, .05, .05), (.03, -.02, -.06), (.03, -.04, -.06), (0, 0, 0), (0, 0, 0)], dict(strike=.53 * 1.45), .88)
    # the vial is broken on the ground before her feet, and she lifts what rises from it
    T = [0, .15, .30, .40, .52, .72, 1]; S_ = .44; dn = A(-.02, .03, .80)
    cast('skill', 2.0, T, [(), (.10, -.12, 0, .01, -.03, -.02, .02, -.05, .12, .0), (-.16, -.25, .0, .0, -.01, -.03, -.05, -.08, -.16, .22, .03, .10, .03, 0, .02, -.04, 0, .05), (.42, .12, 0, .0, -.12, .06, .16, .05, .10, -.05, .03, .22, 0, 0, .02, -.08, 0, .40), (.34, .04, 0, .0, -.10, .05, .12, .02, -.08, .0, .03, .22, 0, 0, .02, -.08, 0, .35), (-.14, -.05, 0, .0, -.015, .03, -.04, 0, -.22, .05, .03, .20, 0, 0, .02, -.07, 0, .12), ()],
         [(A0, (0, 1, 0), 1.25), (A0, (0, 1, 0), 1.25), ((-.08, .36, .10), (.5, .85, .1), 1.25), ((.05, -.14, .46), (.8, .1, .5), .8), ((-.05, -.18, .42), (.7, .5, .5), .25), ((-.24, .22, .30), (.35, .8, .3), .10), ((-.05, -.25, .20), (0, 1, 0), .5)],
         .15, .40, lambda g, x: g + (dn - g) * min(x / .08, 1) if x < .09 else None, [(0, 0, 0), (0, 0, 0), (.02, .10, .02), (.08, .02, .0), (.10, .06, .02), (.12, .28, .06), (0, 0, 0)], dict(strike=S_ * 2.0), .90)
    dong_doi(m, C, 'quy', dat=dict(L=((.66, .27, .30), None, None)), nhin=(.05, .14, .03))
    h.finish(OUT + '/maud.bin', C)


@person
def gunnar():
    """Chapter 4: a sturdy miner, red beard, a helmet with a candle, a pickaxe on his shoulder."""
    h = Human(1.66, headk=1.16, wide=1.26, belly=.45, limb=1.24, seed=41); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'd08e6b'
    h.head(dict(jaw=1.18, chin=1.2, brow=1.25, nose=1.3, nosew=1.3, cheek=1.12, fat=.45, age=.3, eye=1.0, open=.88, iris='3f6a7d', haircol='8f3a17', browcol='8f3a17', browbush=1.3, browthick=1.7, lips='a2574a', ruddy=1.7, ear=1.15, dirt=.35), SK)
    H.hairdo(h, H.fringe(.168, .100, .004), '7e3314', 'c0602a', ((220, .060, .0064, .10, .4), (200, .062, .0058, .2, .42)), 6, wild=.10, hat=(.146, -.10)); beard(h, '8c3816', 'd4702f', .185, 270, .0068, wild=.13, taper=.35, seed=12, mlong=.050, chains=3)
    M_ = join([lathe([(.0, .118), (.030, .116), (.066, .100), (.094, .062), (.106, .012), (.108, .0), (.150, -.012), (.152, -.018), (.148, -.020), (.104, -.006), (.100, .010)], 30, stuff=METAL, col=IRON * .85, edge=.15), lathe([(.108, .000), (.113, .004), (.113, .022), (.107, .026)], 30, stuff=LEATHER, col=hexc('4a2f1c'))] + [lathe([(0, .006), (.005, .004), (.007, 0)], 8, stuff=METAL, col=BRASS).map(frame((np.cos(a), 0, np.sin(a))) @ rot((1, 0, 0), PI / 2), (np.cos(a) * .112, .013, np.sin(a) * .112)) for a in np.arange(12) / 12 * TAU] + [tube(np.stack([np.zeros(12), .118 * np.cos(np.linspace(-1.5, 1.5, 12)) + .003, .108 * np.sin(np.linspace(-1.5, 1.5, 12))], 1), np.tile([.012, .005], (12, 1)), 8, ref=(1, 0, 0), stuff=METAL, col=BRASS), lathe([(0, .0), (.022, .0), (.024, .006), (.024, .014), (.016, .014), (.014, .070), (.010, .078), (0, .076)], 14, stuff=BONE, col=hexc('e8dcb8')).map(None, (0, .062, .098)), lathe([(0, .0), (.006, .010), (.008, .020), (.004, .038), (0, .050)], 8, stuff=GLOW, col=hexc('ffab3a'), glow=1.6).map(None, (0, .142, .098))]); h.onhead(M_.map(rot((1, 0, 0), -.10), (0, .158, -.008))); h.sk.meta['lights'] = [dict(bone='head', off=[0, .36 * h.hk, .10 * h.hk], col='ffb052', range=5., power=1.5)]
    h.trousers(col='43403f', low=.22, loose=.010); h.boots(.34, '4b3322', straps=2, buckle=IRON, grow=.018); sh = h.shirt(.012, .62, .014, .90, col='8d7a5c', amp=1.2)
    v = h.shirt(.024, 0, 0, .95, col='5b3b22', arms=False, stuff=LEATHER, open_neck=1.44, amp=.6); h.skirt(up(1.0), up(.52), .055, 3, .008, '5b3b22', grow=.030, a0=-.8, a1=.8, cols=30, stuff=LEATHER, thick=.009, trim='7b5834', trimw=.05); b, p, n = h.band(v, up(1.02), .062, .008, '2f1f14', ['hips', 'spine'], lift=.010); h.buckle(p[0], n[0], .034, IRON, 'hips'); h.pouch(p[8], n[8], (.09, .10, .05), '6a4a2d'); h.pouch(p[31], n[31], (.10, .11, .055), '54381f')
    for g in (1, -1): h.strap(v, [(g * .115, up(1.425), -.05), (g * .110, up(1.42), .06), (g * .095, up(1.25), .17), (g * .085, up(1.04), .17)], .036, '38251a', h.TR)
    q = p[13] + n[13] * .03; ro = [np.stack([np.cos(np.arange(22) / 22 * TAU) * (.055 + .006 * i), np.sin(np.arange(22) / 22 * TAU) * (.075 + .004 * i) - .10, np.full(22, -.018 + .011 * i)], 1) for i in range(4)]; M.add(join([tube(P, .0085, 8, closed=True, stuff=CLOTH, col=hexc('a98f63')) for P in ro]).map(frame(n[13] * [1, 0, 1]), q), 'hips')
    fa = [J['fore'] + (J['hand'] - J['fore']) * .82]; X = frame(h.d2); a = np.arange(20) / 20 * TAU; P = fa[0] + (X[:, 0] * np.cos(a)[:, None] + X[:, 1] * np.sin(a)[:, None]) * .047 * k; M.add(tube(P, np.tile([.007, .050], (20, 1)), 8, ref=P - fa[0], closed=True, shape=SQ, stuff=LEATHER, col=hexc('3f2919')), 'foreL', mirror=True)
    arm = Clay(np.minimum(J['fore'], J['hand']) - .09, np.maximum(J['fore'], J['hand']) + .09, .005); arm.cone(J['fore'] - h.d2 * .02, J['hand'], .044 * k * h.limb, .031 * k * h.limb, 0); arm.ball(J['fore'] + h.d2 * .075 * k, A(.046, .06, .046) * k * h.limb, .03); pt = arm.part(900, stuff=SKIN, col=hexc(SK) * .97); M.add(pt, ['foreL', 'handL'], mirror=True); h.hands(skin=SK)
    pk = [tube([[0, -.62, 0], [0, 0, 0], [0, .40, 0]], [.018, .0155, .017], 12, n=10, stuff=WOOD, col=hexc('7a5735')), box((0, .375, 0), (.052, .075, .060), None, .008, stuff=METAL, col=IRON)]; t = np.linspace(-1, 1, 23); Pk = np.stack([0 * t, .385 - .075 * t ** 2, t * .30], 1); pk.append(tube(Pk, np.stack([.013 * (1 - .75 * np.abs(t) ** 3), .024 * (1 - .72 * np.abs(t) ** 2) + .001], 1), 8, ref=(1, 0, 0), shape=SQ, stuff=METAL, col=STEEL * .75, edge=np.repeat(np.abs(t) ** 4, 9))) ; h.held(join(pk))
    m = Mover(h, .05, dict(feet=((.05, .03), (.05, -.03)))); C = hop(h, dict(cuoi=.12, cau=.35)); base = held_arms(m, at=(-.215, 1.235, .235), shaft=(-.10, .72, -.70))

    def arms(p, t, mode):
        if mode == 'walk': m.grip(p, 'R', (-.215, 1.235 + .008 * wave(t, 2), .225), (-.10, .72, -.70), elbow=(-.5, -1, .0)); m.swing(p, t, 0, .9, 'L')
        elif mode == 'run': m.grip(p, 'R', near(p, 'R', (-.02, -.20 + .015 * wave(t, 2), .27)), (-.10, .72, -.70), elbow=(-.5, -1, .0)); m.swing(p, t, 1, 1., 'L')
        else:
            m.grip(p, 'R', (-.215, 1.235 + .003 * wave(t), .235), (-.10, .72, -.70), elbow=(-.5, -1, .0))
            if mode == 'talk': q = wave(t, 1) * .5 + .5; m.hand(p, 'L', (.33 + .05 * wave(t, 2), 1.10 + .13 * q, .32), (.6, -.8, -.6), along=(.45, .2 + .3 * wave(t, 2), .8), palm=(-.35, .8, .1), curl=.35)
            else: m.hand(p, 'L', (.232, 1.085 + .003 * wave(t), .165), (1, -.45, -.5), along=(-.7, -.35, .55), palm=(-.2, .1, -1), curl=1.0)
    common(m, C, arms, None, dict(stride=.50, lift=.07, sway=.034), dict(speed=3.5, stride=.72, lift=.19, lean=.18, bob=.036, duty=.40, width=.02), wspeed=1.10)
    T_ = [0, .34, .52, .60, 1]; act(m, C, 'work', 1.5, T_, [(.05, -.1, 0, 0, -.03, 0, 0, 0, 0, 0, .05, .14, 0, 0, .06, -.12, 0, 0), (-.18, -.35, 0, 0, .0, -.03, -.05, -.1, -.1, .2, .05, .14, 0, .1, .06, -.12, 0, .2), (.55, .1, 0, 0, -.12, .02, .25, 0, .1, 0, .05, .14, 0, 0, .06, -.12, 0, .3), (.52, .1, 0, 0, -.11, .02, .24, 0, .1, 0, .05, .14, 0, 0, .06, -.12, 0, .3), (.05, -.1, 0, 0, -.03, 0, 0, 0, 0, 0, .05, .14, 0, 0, .06, -.12, 0, 0)], lambda p, t: (m.grip(p, 'R', kf(t, T_, [(-.16, 1.12, .34), (-.10, 1.66, .10), (-.05, .86, .62), (-.05, .88, .60), (-.16, 1.12, .34)]), kf(t, T_, [(.2, .8, .6), (.05, .55, -.85), (.02, -.25, 1), (.02, -.20, 1), (.2, .8, .6)]), (0, 0, 1), elbow=(-.8, -.4, -.4)), m.grip(p, 'L', p.glob('itemR')[1] / k + p.glob('itemR')[0] @ A(0, 0, -.30), p.glob('itemR')[0] @ A(0, 0, 1), own=False, elbow=(.8, -.4, -.4))), marks=dict(strike=.78), loop=True)
    D = Deeds(m, C, arms); G1 = A(-.215, 1.235, .235); U1 = A(-.10, .72, -.70)

    def both(p, wr, wl, at, u, low=.21, curl=1.25):      # the right fist leads, the left one holds the end of the shaft
        D.side(p, 'R', wr, lambda: m.grip(p, 'R', at, unit(u), (0, 0, 1) if abs(unit(u)[2]) < .8 else (0, 1, 0), elbow=(-.8, -.4, -.4)))

        def left():      # the shaft is where the right fist has it now, not where it was asked to be
            I, o = p.glob('itemR'); z = I @ A(0, 0, 1); p.held = dict(R=(o, z, z, o)); m.grip(p, 'L', o / k - z * low, z, own=False, elbow=(.8, -.4, -.4))
        D.side(p, 'L', wl, left)
        if 0 < wl < 1:      # it opens on its way to the shaft and closes round it
            for n in ('fing', 'fing2', 'thumb'):
                if n + 'L' in p.R: p.R[n + 'L'] = Rotation.from_rotvec(Rotation.from_matrix(p.R[n + 'L']).as_rotvec() * (1 - .72 * np.sin(PI * wl) ** .8)).as_matrix()
    HD = A(.02, .47, .84)      # on his knees he leans on the pick, its head on the ground
    D.fallen(lambda p, w: both(p, w, w, HD, A(0, -1, .10), .16), deep=.44)
    T = [0, .20, .40, .54, .64, .82, 1]; g_ = roads(T, a=[G1, (-.20, 1.42, .16), (-.12, 1.66, .02), (-.02, 1.02, .66), (.0, .94, .64), (-.16, 1.12, .40), G1], u=[U1, (-.05, .75, -.65), (.10, .45, -.88), (.02, .02, 1), (.04, -.22, 1), (-.05, .92, .25), U1])
    D.do('attack1', 1.55, T, [(), (-.02, -.30, 0, -.01, -.05, -.02, 0, -.10, 0, .30, .05, .10, .0, 0, .06, -.08, 0, .05), (-.22, -.55, .04, -.02, -.02, -.06, -.06, -.22, .02, .58, .05, .18, .07, 0, .06, -.08, 0, .05), (.34, .22, 0, .01, -.13, .13, .14, .10, .04, -.20, .05, .32, 0, 0, .06, -.10, 0, .45), (.46, .28, 0, .01, -.15, .14, .18, .12, .02, -.24, .05, .32, 0, 0, .06, -.10, 0, .50), (.12, .0, 0, 0, -.06, .05, .04, 0, 0, 0, .05, .18, .05, 0, .06, -.06, 0, .15), ()], lambda p, t: both(p, hold(t, 0, .18, .80, 1), hold(t, .02, .22, .74, .94), g_(t)['a'], g_(t)['u']), dict(strike=.54 * 1.55))
    # the pick comes down on the ground itself, all of him behind it
    T = [0, .18, .36, .47, .64, .84, 1]; g2 = roads([0, .18, .36, .425, .47, .64, .84, 1], a=[G1, (-.16, 1.46, .16), (-.08, 1.76, .10), (-.12, 1.10, .70), (-.05, .44, .64), (-.05, .45, .64), (-.18, 1.12, .46), G1], u=[U1, (-.03, .80, -.60), (.02, .60, -.80), (.36, .06, .93), (.10, -.80, .58), (.10, -.80, .58), (.02, .92, .30), U1])      # half way down the end of the shaft goes past his side, not through his belly
    P = (.62, .04, 0, .0, -.36, .20, .34, 0, -.42, 0, .07, .36, 0, 0, .08, -.22, 0, .95)
    D.do('skill', 1.8, T, [(), (.06, -.15, 0, 0, -.12, .0, .04, -.05, -.05, .15, .05, .10, 0, 0, .06, -.06, 0, .05), (-.26, -.05, 0, 0, .030, -.02, -.08, 0, -.20, .05, .06, .12, .02, .30, .07, -.08, 0, .55), P, P, (.14, 0, 0, 0, -.09, .06, .05, 0, -.05, 0, .06, .20, .05, 0, .07, -.10, 0, .30), ()], lambda p, t: both(p, hold(t, 0, .16, .82, 1), hold(t, .02, .20, .76, .95), g2(t)['a'], g2(t)['u'], .20), dict(strike=.47 * 1.8), jaw=([0, .30, .42, .56, .70, 1], [0, .05, .42, .36, 0, 0]))
    dong_doi(m, C, dat=dict(R=((-.50, .05, -.05), (-.30, 0, 1), (0, 1, 0))), tay=dict(L='goi'), nhin=(.02, .16, 0))
    h.finish(OUT + '/gunnar.bin', C)


@person
def anselm():
    """Chapter 5: a monk who may not speak, kind round face, plain brown robe, a slate to write on."""
    h = Human(1.72, headk=1.13, wide=1.08, belly=.55, limb=1.02, seed=51); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'd6a27c'
    h.head(dict(jaw=1.06, chin=.98, brow=.8, nose=1.05, nosew=1.12, cheek=1.12, fat=.75, age=.22, eye=1.10, open=.94, iris='6a4526', haircol='4a3322', browcol='4a3322', lips='a5604f', smile=.9, blush='c2604e', ruddy=1.35), SK)
    line0 = H.fringe(.166, .098, .012); tons = lambda p: np.minimum(line0(p), np.sqrt((p[..., 0] / 1.) ** 2 + ((p[..., 2] + .025) / 1.05) ** 2) * (p[..., 1] > .14) + (p[..., 1] <= .14) * 1. - .054); H.hairdo(h, tons, '48321f', '6f5036', ((300, .036, .0052, .08, .45), (260, .036, .0048, .2, .45)), 2, wild=.06, crown=(0, .26, -.02)); beard(h, '48321f', '6f5036', .030, 460, .0028, taper=.25, wild=.08, mlong=.022)
    sh = robe(h, '5e4630', y1=.045, flare=.150, wide_sleeve=.046, trim='4b3725'); hood(h, '5e4630', False); h.boots(.12, '3d2a1b', straps=0, grow=.006)
    r, nn = h.ring(sh, up(1.02), 44, lift=.012); M.add(tube(r, .0105, 8, closed=True, stuff=CLOTH, col=hexc('c9b68c'), shape=lambda b: 1 + .12 * np.sin(3 * b)), ['hips', 'spine'], eps=.02); f = r[3] + nn[3] * .012; h.sk.meta['x'] = 0
    for i, L in enumerate((.42, .34)): x = i * .022; P = curve([f + A(x, .0, .0), f + A(x + .004, -.06, .022), f + A(x + .006, -L * .6, .040), f + A(x + .004, -L, .050)], 16); t = tube(P, .0085, 7, stuff=CLOTH, col=hexc('c9b68c')); M.add(t, ['hips', 'sk0a'], eps=.03); M.add(lathe([(0, -.02), (.013, -.016), (.016, 0), (.013, .014), (0, .018)], 10, stuff=CLOTH, col=hexc('c9b68c')).map(None, P[-1]), 'sk0a')
    a = np.linspace(-2.3, 2.3, 36); be = np.stack([.085 * np.sin(a) * 1.0, up(1.44) / k - .17 * (np.cos(a / 2.3 * PI / 2)) ** 1.6, .0 * a], 1) * k; be = sh.hit(np.c_[be[:, 0], be[:, 1], np.full(36, .4)], A(0, 0, -1), .021); [M.add(lathe([(0, -.0075), (.0065, -.004), (.0075, 0), (.0065, .004), (0, .0075)], 8, stuff=WOOD, col=hexc('6d3f22')).map(None, q), 'chest') for q in be]; q = be[18]; M.add(join([box((0, -.045, .004), (.010, .070, .008), None, .003, stuff=WOOD, col=hexc('7b4a28')), box((0, -.032, .004), (.042, .010, .008), None, .003, stuff=WOOD, col=hexc('7b4a28'))]).map(None, q), 'chest')
    h.hands(skin=SK); sl = join([box((0, 0, 0), (.23, .012, .30), None, .003, stuff=WOOD, col=hexc('8a6238')), box((0, .005, 0), (.195, .010, .262), None, .002, stuff=STONE, col=hexc('23292c'))]); g = np.random.default_rng(5)
    for r_ in range(5): x = np.linspace(-.075, .075 - .03 * (r_ == 4), 26); sl = join([sl, tube(np.stack([x, np.full(26, .0112), -.09 + r_ * .042 + .006 * np.sin(x * 260 + r_) * g.uniform(.3, 1, 26)], 1), .0011, 4, stuff=CLOTH, col=(.95, .95, .9), glow=.05)])
    h.sk.add('slate', 'handL', h.sk.at('itemL') + A(0, 0, 0)); M.add(sl.map(None, h.sk.at('slate')), 'slate', soft=0); ck = tube([[0, -.03, 0], [0, .045, 0]], .0055, 7, stuff=BONE, col=(.95, .94, .90)); h.held(ck)
    ca = lathe([(0, .056), (.018, .056), (.026, .062), (.032, .080), (.036, .110), (.045, .140), (.062, .162), (.066, .168), (.062, .170), (.040, .142), (.030, .110), (.026, .084), (0, .078)], 26, stuff=METAL, col=BRASS, edge=.2); be_ = join([lathe([(0, -.072), (.010, -.070), (.0145, -.060), (.0125, -.045), (.0140, -.010), (.0130, .030), (.0105, .052), (0, .056)], 14, stuff=WOOD, col=hexc('5b3820')), ca, tube([[0, .080, 0], [0, .150, .006]], .0035, 6, stuff=METAL, col=IRON), lathe([(0, .142), (.009, .146), (.011, .154), (.008, .162), (0, .165)], 10, stuff=METAL, col=IRON).map(None, (0, 0, .006)), tube(np.stack([.058 * np.sin(np.arange(24) / 24 * TAU), np.full(24, .155), .058 * np.cos(np.arange(24) / 24 * TAU)], 1), .0030, 6, closed=True, stuff=METAL, col=GOLD)])
    q = r[37] + nn[37] * .072 + A(0, .045, 0); chuong = Prop(h, 'chuong', be_, 'hips', rot((0, 0, 1), PI) @ rot((1, 0, 0), .0), q); M.add(tube(curve([r[37] + nn[37] * .008, r[37] + nn[37] * .045 + A(0, .025, 0), r[37] + nn[37] * .060 + A(0, .012, 0)], 10), .004, 6, stuff=CLOTH, col=hexc('c9b68c')), 'hips', soft=0)      # the hand bell hangs mouth down from the rope
    m = Mover(h, .06, dict(nod=.10)); C = hop(h, dict(cuoi=.22, lo=.2))

    def slate(p, at):      # held flat against the robe, out of the way
        m.hand(p, 'L', at, (.9, -.6, -.6), along=(-.75, .25, .45), palm=(-.25, .1, -1), curl=.35); H_, q_ = p.glob('chest'); G, g = p.glob('handL'); putbone(p, 'slate', H_ @ eul(1.45, 0, .12), g + G @ (h.d2 * .10 * k) + H_ @ A(-.010, .075, .030) * k)

    def arms(p, t, mode):
        if mode == 'run': slate(p, near(p, 'L', (-.02, -.33 + .012 * wave(t, 2), .20))); m.swing(p, t, 1, .9, 'R'); return
        b = .004 * wave(t, 2 if mode == 'walk' else 1); m.hand(p, 'L', (.215, 1.075 + b, .225), (.9, -.8, -.4), along=(-.55, .1, .85), palm=(-.35, .85, .1), curl=.25); p.face('slate', eul(.55, 0, 0)); H0, q0 = p.glob('slate'); pl = (H0 @ A(0, 0, 0)); c = A(.055, 1.145 + b, .345); p.t['slate'] = p.glob('handL')[0].T @ (c * k - q0)
        if mode == 'walk': m.swing(p, t, 0, .7, 'R')
        elif mode == 'talk': w = kf(t, [0, .06, .62, .70, .92, 1.], [0, 1, 1, 0, 0, 0]); wr = c + H0 @ A(-.02 + .055 * wave(t, 6), .045, -.05 + .04 * wave(t, 1)); m.hand(p, 'R', wr * w + A(-.17, 1.12, .33) * (1 - w) + A(-.05, .0, -.05) * w, (-.8, -.7, -.4), along=(.75, -.35, .5) if w > .5 else (-.1, .35, .85), palm=(.1, -.5, -.8) if w > .5 else (.3, .8, -.1), curl=.75)
        else: m.hand(p, 'R', (-.125, 1.085 + b, .285), (-.9, -.7, -.3), along=(.85, .05, .45), palm=(.1, .2, -1), curl=.7)
    common(m, C, arms, None, dict(stride=.48, lift=.05), dict(speed=3.5, stride=.72, lift=.15, lean=.15, bob=.032, duty=.41), wspeed=1.0)
    D = Deeds(m, C, arms, ('slate',)); S0, s0 = D.R['slate'], D.t['slate']

    def hug(p, w):      # the left arm takes the slate to the chest
        if w <= 0: return
        D.side(p, 'L', 1, lambda: slate(p, near(p, 'L', (-.03, -.31, .22)))); R1, t1 = p.R['slate'], p.t['slate']; b = ['armL', 'foreL', 'handL', 'itemL', 'fingL', 'fing2L', 'thumbL']; e = Rotation.from_matrix(S0); p.R['slate'] = (e * Rotation.from_rotvec((e.inv() * Rotation.from_matrix(R1)).as_rotvec() * w)).as_matrix(); p.t['slate'] = s0 * (1 - w) + t1 * w
        for n in b: a = Rotation.from_matrix(D.R[n]); p.R[n] = (a * Rotation.from_rotvec((a.inv() * Rotation.from_matrix(p.R.get(n, np.eye(3)))).as_rotvec() * w)).as_matrix()
    D.fallen(lambda p, w: (hug(p, w), D.side(p, 'R', w, lambda: m.hand(p, 'R', near(p, 'R', (-.02, -.43, .22)), (-.6, -.3, -1), curl=.5))))

    def ring(name, secs, T, rows, a, u, grab, back, marks, body):
        g_ = roads(T, a=a, u=u)
        def hands(p, t):
            v = g_(t); hug(p, hold(t, 0, grab + .06, back - .04, 1)); q, u_, f = chuong.home(p); w = hold(t, grab * .9, T[2], T[-3], back); D.side(p, 'R', hold(t, 0, grab * .9, back, 1), lambda: m.grip(p, 'R', q * (1 - w) + near(p, 'R', v['a']) * w, unit(u_ * (1 - w) + v['u'] * w + A(-.55, 0, .35) * np.sin(PI * w)), (0, 0, 1) if name == 'x' else unit(f * (1 - w) + A(0, .2, 1) * w), elbow=(-.8, -.6, -.5)))
            if grab * .9 <= t <= back: chuong.carry(p)
        D.do(name, secs, T, rows, hands, marks)
    H0 = (-.10, -.30, .20); dn = (0, -1, 0)
    # one hard toll thrown at the nearest of them
    ring('attack1', 1.45, [0, .18, .40, .53, .62, .70, .88, 1], [(), (.10, -.10, 0, 0, -.03, 0, .02, -.04, .15, -.15, .02, .03, 0, 0, .02, -.03, 0, 0), (-.10, -.50, .04, -.01, -.03, -.05, -.02, -.20, -.05, .55, .03, .15, .05, 0, .02, -.04, 0, .06), (.20, .36, 0, .01, -.07, .10, .06, .14, -.06, -.34, .03, .28, 0, 0, .03, -.06, 0, .50), (.14, .28, 0, .01, -.06, .08, .05, .11, -.04, -.26, .03, .28, 0, 0, .03, -.06, 0, .42), (.16, .30, 0, .01, -.06, .08, .05, .11, -.04, -.26, .03, .28, 0, 0, .03, -.06, 0, .42), (.08, -.04, 0, 0, -.03, .02, .02, 0, .1, -.05, .025, .12, .04, 0, .02, -.04, 0, .12), ()],
         [H0, H0, (-.16, .20, .02), (.0, .02, .50), (-.03, .06, .44), (-.01, .03, .47), H0, H0], [dn, dn, (-.35, .85, .05), (.10, .10, 1), (.05, .75, .75), (.10, .25, 1), dn, dn], .18, .88, dict(strike=.53 * 1.45), None)
    # the still bell: held high over his bowed head, it tolls three times
    U = (.02, .05, 0, 0, -.02, .02, 0, 0, .28, 0, .05, .06, 0, 0, .06, -.05, 0, 0); V = lambda x: (.0, .05 + .10 * x, .04 * x, .015 * x, -.012, .02, 0, .03 * x, .20, -.05 * x) + U[10:]
    ring('skill', 2.3, [0, .15, .30, .37, .46, .55, .64, .72, .90, 1], [(), (.10, -.10, 0, 0, -.03, 0, .02, -.04, .15, -.15, .03, .04, .03, 0, .03, -.03, 0, 0), V(-.6), V(1), V(-1), V(1), V(-.8), V(.2), (.08, -.04, 0, 0, -.03, .02, .02, 0, .1, -.05, .03, .04, .02, 0, .03, -.04, 0, .05), ()],
         [H0, H0, (-.06, .40, .10), (.0, .42, .16), (-.08, .42, .14), (.0, .42, .16), (-.07, .41, .14), (-.05, .38, .14), H0, H0], [dn, dn, (-.75, .75, .0), (.70, .75, .15), (-.70, .75, .05), (.65, .8, .15), (-.55, .85, .05), (.05, 1, .05), dn, dn], .15, .90, dict(strike=.37 * 2.3), None)
    dong_doi(m, C, 'quy', tay=dict(L='giu', R='goi'), nhin=(.10, .06, 0))
    h.finish(OUT + '/anselm.bin', C)


@person
def pip():
    """Chapter 6: the ferry boy, flat cap, striped shirt, rolled trousers, an oar taller than he is."""
    h = Human(1.38, headk=1.22, wide=.92, limb=.90, child=1., seed=61); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'dca07a'
    h.head(dict(jaw=.84, chin=.78, brow=.4, nose=.66, nosew=.95, cheek=1.12, young=1., eye=1.24, open=1.05, iris='3f7a86', haircol='b0702f', browcol='8a5426', lips='b5695a', freckles=1., fat=.42, smile=1.4, ear=1.15, mouthw=1.12), SK)
    H.hairdo(h, H.fringe(.158, .092, .012), 'a0632b', 'd99a4c', ((230, .056, .0062, .14, .34), (220, .058, .0058, .3, .34), (120, .050, .0050, .4, .34)), 9, sweep=-.5, wild=.13, hat=(.160, -.12))
    cp = Clay((-.15, .10, -.16), (.15, .28, .19), .0040); cp.ball((0, .196, -.022), (.112, .040, .116), 0); cp.ball((0, .176, -.018), (.094, .030, .102), .02); i_ = cp.like(); i_.d[:] = .2; i_.ball((0, .135, -.015), (.086, .068, .098), 0); cp.d = np.maximum(cp.d, -i_.d); cp.bend(lambda p: -(1 - np.abs(2 * noise(p * [20, 8, 20] + 3) - 1)) ** 3 * .006, .012); h.onhead(cp.part(2200, stuff=CLOTH, col=hexc('5a5648')).map(rot((1, 0, 0), -.05), (0, .004, 0))); a = np.linspace(-1.05, 1.05, 21); o_ = np.concatenate([np.stack([np.sin(a) * .082, .060 + np.cos(a) * .078], 1), np.stack([np.sin(a[::-1]) * .080, .058 + np.cos(a[::-1]) * .030], 1)]); br = slab(o_, .007, .002, (0, 0, 0), rot((1, 0, 0), PI / 2), stuff=CLOTH, col=hexc('4a473b')); br.v[:, 1] -= (br.v[:, 0] / .085) ** 2 * .012; h.onhead(br.map(rot((1, 0, 0), .16), (0, .176, .004))); h.onhead(lathe([(0, .008), (.008, .006), (.010, 0)], 10, stuff=CLOTH, col=hexc('4a473b')).map(None, (0, .238, -.022)))
    s0 = len(M.parts); sh = h.shirt(.012, .52, .016, .90, col='ffffff', amp=1.2); pt = M.parts[-1]; E_, S_ = J['fore'], J['arm']; ab = np.abs(pt.v[:, 0]); tt = np.where((np.stack([ab, pt.v[:, 1], pt.v[:, 2]], 1) - S_) @ h.d > .01, (np.stack([ab, pt.v[:, 1], pt.v[:, 2]], 1) - S_) @ h.d, 1.4 * k - pt.v[:, 1]); pt.stuff[:] = CLOTH; w_ = smooth(-.25, .25, np.sin(tt * 150 / k))[:, None]; pt.col = hexc('d9cfb8') * w_ + hexc('3f5f7a') * (1 - w_)
    tr = h.trousers(col='6b5a45', low=.36, loose=.012, amp=1.2); one = tr.like(); one.d = np.maximum(one.d, np.float32(.004 - one.ax[0][:, None, None])); [M.add(tube((lambda r: r[0])(h.ring(one, .385 * k, 26, J['shin'] * .55 + J['foot'] * .45, .006)), np.tile([.012, .024], (26, 1)), 9, closed=True, ref=None, stuff=CLOTH, col=hexc('7d6b53')), 'shinL', mirror=True)]
    lg = Clay((.0, .0, -.12), (.22, .52 * k, .12), .005); z = k * h.limb; lg.path([J['shin'], J['shin'] * .62 + J['foot'] * .38 + A(.002, 0, -.014) * k, J['foot']], [.050 * z, .052 * z, .034 * z], .02); M.add(lg.part(900, stuff=SKIN, col=hexc(SK) * .98), ['shinL', 'footL'], mirror=True); h.boots(.115, '5b4029', straps=0, grow=.006)
    for g in (1, -1): h.strap(sh, [(g * .055, up(1.00), -.16), (g * .085, up(1.30), -.15), (g * .100, up(1.445), -.01), (g * .092, up(1.30), .15), (g * .085, up(1.00), .15)], .024, '4a3524', h.TR, lift=.004)
    b, p, n = h.band(sh, up(.985), .030, .005, '4a3524', ['hips', 'spine'], lift=.006); h.hands(skin=SK); nk = np.arange(40) / 40 * TAU; P = np.stack([np.sin(nk) * .072, up(1.445) / k + .018 * np.cos(nk) * -1, -.012 + np.cos(nk) * .070], 1) * k; M.add(tube(P, np.tile([.013, .018], (40, 1)) * k, 10, closed=True, ref=P - P.mean(0), stuff=CLOTH, col=hexc('b5452f'), shape=lambda b: 1 + .12 * np.sin(4 * b)), ['chest', 'neck'], eps=.03)
    t = np.linspace(0, 1, 12); ol = np.concatenate([np.stack([.020 + .055 * smooth(0, .35, t) * (1 - .25 * smooth(.8, 1, t)), t * .46], 1), np.stack([-(.020 + .055 * smooth(0, .35, t) * (1 - .25 * smooth(.8, 1, t)))[::-1], (t * .46)[::-1]], 1)]); oar = join([tube([[0, -.78, 0], [0, 0, 0], [0, .62, 0]], [.0165, .0170, .0155], 12, n=12, stuff=WOOD, col=hexc('9a7748')), slab(ol, .020, .006, (0, .60, 0), stuff=WOOD, col=hexc('a98550'), dome=.006), lathe([(.016, .40), (.022, .41), (.022, .47), (.016, .48)], 12, stuff=LEATHER, col=hexc('4e3522')), lathe([(0, -.82), (.018, -.815), (.022, -.79), (.016, -.76)], 12, stuff=WOOD, col=hexc('7a5a36'))]); h.held(oar)
    m = Mover(h, 0., dict(hipr=.05, shift=.022, turn=-.05)); C = hop(h, dict(cuoi=.45, may=.6)); arms = held_arms(m, at=(-.255, 1.06, .20), shaft=(.03, 1, .02)); common(m, C, arms, None, dict(stride=.58, lift=.10, bob=.034, sway=.028), dict(speed=3.4, stride=.8), wspeed=1.2, secs=3.4)
    T_ = [0, .35, .6, 1]; act(m, C, 'work', 2.2, T_, [(.10, -.5, 0, -.03, -.05, -.04, 0, -.2, 0, .4, .04, .14, 0, 0, .05, -.12, 0, .2), (.30, .1, 0, 0, -.08, .05, .1, .05, 0, 0, .04, .14, 0, 0, .05, -.12, 0, .3), (.18, .5, 0, .03, -.05, .03, 0, .2, 0, -.4, .04, .14, 0, 0, .05, -.12, 0, .3), (.10, -.5, 0, -.03, -.05, -.04, 0, -.2, 0, .4, .04, .14, 0, 0, .05, -.12, 0, .2)], lambda p, t: (m.grip(p, 'R', kf(t, T_, [(-.30, 1.02, .12), (-.05, 1.06, .36), (.10, 1.14, .30), (-.30, 1.02, .12)]), kf(t, T_, [(-.55, -.75, .1), (-.25, -.85, .45), (-.05, -.9, .2), (-.55, -.75, .1)]), elbow=(-.8, -.4, -.4), flip=True), m.grip(p, 'L', p.glob('itemR')[1] / k - p.glob('itemR')[0] @ A(0, 0, .34), p.glob('itemR')[0] @ A(0, 0, 1), own=False, flip=True, elbow=(.8, -.3, -.4))), loop=True)
    D = Deeds(m, C, arms); O0 = A(-.255, 1.06, .20); U0 = A(.03, 1, .02); FT = O0 - unit(U0) * .82 / k; hk = h.hk
    lean = lambda p, w: m.grip(p, 'R', FT + unit(U0 * (1 - w) + A(-.05, .90, .44) * w) * .82 / k, U0 * (1 - w) + A(-.05, .90, .44) * w)      # the oar turns about its foot
    D.fallen(lambda p, w: (D.side(p, 'R', 1, lambda: lean(p, w)), D.side(p, 'L', w, lambda: m.hand(p, 'L', near(p, 'L', (.02, -.42, .22)), (.6, -.3, -1), curl=.5))))
    # the blade of the oar comes round from behind his shoulder
    T = [0, .20, .38, .52, .64, .82, 1]; g_ = roads(T, a=[O0, (-.26, 1.12, .20), (-.24, 1.16, .02), (.0, 1.02, .46), (.12, .96, .38), (-.16, 1.05, .30), O0], u=[U0, (-.15, 1, -.10), (-.55, .70, -.45), (.10, .10, 1), (.80, -.02, .60), (.15, 1, .20), U0])
    def swat(p, t): v = g_(t); D.side(p, 'R', hold(t, 0, .12, .88, 1), lambda: m.grip(p, 'R', v['a'], unit(v['u']), elbow=(-.8, -.4, -.5))); D.side(p, 'L', hold(t, .02, .24, .76, .96), lambda: m.grip(p, 'L', p.glob('itemR')[1] / k - p.glob('itemR')[0] @ A(0, 0, .32), p.glob('itemR')[0] @ A(0, 0, 1), own=False, elbow=(.8, -.3, -.4)))
    D.do('attack1', 1.2, T, [(), (.02, -.35, 0, .0, -.04, -.02, 0, -.12, 0, .35, .04, .08, .02, 0, .03, -.05, 0, .05), (-.04, -.80, .05, -.02, -.05, -.05, -.02, -.32, -.02, .85, .04, .16, .07, 0, .03, -.05, 0, .08), (.20, .25, 0, .01, -.10, .10, .08, .12, -.05, -.22, .04, .28, 0, 0, .03, -.08, 0, .45), (.20, .75, -.03, .02, -.09, .10, .08, .35, -.05, -.65, .04, .28, 0, 0, .03, -.08, 0, .62), (.05, .15, 0, .01, -.04, .03, .02, .08, 0, -.05, .025, .14, .05, 0, .02, -.05, 0, .15), ()], swat, dict(strike=.52 * 1.2))
    # two fingers in the mouth, a whistle, and then he shows where
    T = [0, .22, .30, .52, .66, .84, 1]; W = (.08, .06, 0, .02, -.012, -.02, -.02, 0, .10, .06); W2 = (-.12, .06, 0, .02, -.004, -.03, -.04, 0, -.26, .06); PO = (.12, -.35, 0, .0, -.06, .10, .04, -.12, -.05, .32, .03, .24, 0, 0, .02, -.05, 0, .30)
    def call(p, t):
        D.side(p, 'R', 1, lambda: lean(p, 0)); H_, hp = p.glob('head'); mo = (hp + H_ @ A(.004, .036, .100) * hk) / k; w = smooth(.52, .66, t)
        def fingers(): wr = mo + A(.105, -.085, .055); v = unit(mo - wr) * (1 - w) + A(.12, .10, 1) * w; m.hand(p, 'L', wr * (1 - w) + near(p, 'L', (.06, .06, .50)) * w + A(.04, -.05, .10) * np.sin(PI * w), A(.8, -.6, .0) * (1 - w) + A(.6, -.7, -.3) * w, along=unit(v), palm=A(-.35, .2, -1) * (1 - w) + A(-.5, -1, .0) * w, curl=.12 + .10 * w)
        D.side(p, 'L', hold(t, 0, .22, .78, 1), fingers)
    D.do('skill', 1.7, T, [(), W, W2, W2, PO, PO, ()], call, dict(strike=.34 * 1.7), jaw=([0, .20, .30, .50, .60, 1], [0, .02, .10, .10, 0, 0]))
    dong_doi(m, C, dat=dict(R=((-.48, .035, -.05), (-.30, 0, 1), None)), nhin=(-.06, .32, .05), lac=1.8)
    h.finish(OUT + '/pip.bin', C)



@person
def edric():
    """Chapter 7: an old soldier, white moustache, dented breastplate, worn red cloak."""
    h = Human(1.79, headk=1.10, wide=1.08, limb=1.05, belly=.12, seed=71); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'cb9474'
    h.head(dict(jaw=1.12, chin=1.15, brow=1.2, nose=1.2, bridge=.7, cheek=1.08, age=.75, thin=.35, eye=1.0, open=.84, iris='56707f', haircol='c9c5bf', browcol='bdb9b2', browbush=1., browthick=1.35, browtilt=.005, lips='935848', ear=1.08), SK)
    H.hairdo(h, H.fringe(.178, .106, .016), 'a5a19b', 'dcd8d1', ((420, .042, .0040, .06, .35), (380, .044, .0036, .16, .35), (180, .040, .0032, .3, .35)), 4, sweep=.5, wild=.07); beard(h, 'c2beb8', 'e6e2db', chin=False, mlong=.056, wide=.0062, curlup=.35)
    p0 = np.array([[.036, .098, .10], [.040, .080, .10], [.045, .060, .09]]); h.onhead(tube(h.h['clay'].hit(p0, A(0, 0, -1), .0002), [.0008, .0014, .0008], 5, n=8, stuff=SKIN, col=hexc('b5705c')))                                   # old scar
    h.trousers(col='4a4038', low=.28); h.boots(.42, '46301f', straps=3, buckle=STEEL, grow=.017); sh = h.shirt(.016, .95, .010, .90, col='7b2b26', amp=1.1); h.skirt(up(1.00), up(.60), .070, 8, .013, '7b2b26', trim='a98a4c', grow=.026, trimw=.06, thick=.014)
    pl = h.trunk.like(); pl.d -= .026; pl.ball((0, up(1.27), .100 * k), A(.115, .145, .050) * k, .05); [pl.ball(A(*c) * k + A(0, up(0), 0) * 0, A(*r) * k, .012, '-') for c, r in (((.065, up(1.33) / k, .182), (.026, .022, .014)), ((-.05, up(1.20) / k, .190), (.020, .030, .012)))]; x, y, z = np.abs(pl.ax[0][:, None, None]), pl.ax[1][None, :, None], pl.ax[2][None, None, :]; nk = np.sqrt((x / .088) ** 2 + ((y - up(1.475)) / .062) ** 2) - 1; arm = np.sqrt(((x - .215 * h.wide * k) / .070) ** 2 + ((y - up(1.36)) / .125) ** 2) - 1; edge_ = np.minimum(np.minimum(nk * .06, arm * .06), y - up(1.055)); pl.d = np.maximum(np.maximum(pl.d, np.float32(-edge_)), np.float32(-(h.trunk.d - .012))); q = pl.part(7000, stuff=METAL, col=STEEL * .92); v = q.v; e = np.minimum(np.minimum((np.sqrt((np.abs(v[:, 0]) / .088) ** 2 + ((v[:, 1] - up(1.475)) / .062) ** 2) - 1) * .06, (np.sqrt(((np.abs(v[:, 0]) - .215 * h.wide * k) / .070) ** 2 + ((v[:, 1] - up(1.36)) / .125) ** 2) - 1) * .06), v[:, 1] - up(1.055)); ed = smooth(.014, .009, e); q.edge = ed * .7; q.col = q.col * (1 - ed[:, None]) + BRASS * ed[:, None]; M.add(q, h.TR, eps=.03)
    b, p, n = h.band(pl, up(1.03), .046, .006, '35241a', ['hips', 'spine'], lift=.004); h.buckle(p[0], n[0], .026, BRASS, 'hips'); h.pouch(p[7] + n[7] * .026, n[7], (.075, .085, .045), '5a3b25')
    for i in range(3):                                                                                                        # shoulder plates
        for r in (0,): S = J['arm']; c2 = Clay(S - .17, S + .17, .0045); m_ = S + h.d * .038 * i * k; rr = (.088 - .006 * i) * k; c2.ball(m_, (rr,) * 3, 0); c2.ball(m_, (rr - .008,) * 3, .001, '-'); e_ = np.stack(np.meshgrid(*c2.ax, indexing='ij'), -1) - m_; c2.d = np.maximum(c2.d, np.float32(np.maximum(-((e_ @ A(.766, .643, 0)) + .004) * .9, (e_ @ h.d) - .040))); pt = c2.part(1300, stuff=METAL, col=STEEL * (.95 - .05 * i)); pt.edge = smooth(.030, .038, (pt.v - m_) @ h.d) * .8; M.add(pt, ['claviL', 'armL'] if i == 0 else ['armL'], mirror=True, eps=.03)
    for i in range(2): m_ = J['fore'] + (J['hand'] - J['fore']) * (.42 + i * .36); X = frame(h.d2); a = np.arange(20) / 20 * TAU; P = m_ + (X[:, 0] * np.cos(a)[:, None] + X[:, 1] * np.sin(a)[:, None]) * (.053 - .008 * i) * k; M.add(tube(P, np.tile([.006, .046], (20, 1)), 8, ref=P - m_, closed=True, shape=SQ, stuff=METAL, col=STEEL * .8, edge=.2), 'foreL', mirror=True)
    h.hands('4a3222', glove=True, grow=.0015); G, W, T, U = h.cape(up(1.465), up(.26), 3.1, .22, '7e211d', 8, .028, inner='4e1614', lift=.040, segs=5, tatter=.16)
    for g in (1, -1): q = pl.hit(A(g * .100, up(1.415), .4)[None], A(0, 0, -1), .010)[0]; M.add(lathe([(0, .012), (.012, .009), (.020, .003), (.023, 0), (.023, -.004), (0, -.004)], 18, stuff=METAL, col=BRASS, edge=.4).map(frame((g * .3, .2, 1)) @ rot((1, 0, 0), PI / 2), q), 'chest')
    ScR = rot((1, 0, 0), PI + .42) @ rot((0, 1, 0), PI / 2); q = p[32] + n[32] * .040 + A(0, .05, .06); M.add(join([box((0, .43, 0), (.050, .70, .022), None, .009, stuff=LEATHER, col=hexc('3d2718')), box((0, .795, 0), (.054, .06, .026), None, .008, stuff=METAL, col=BRASS), box((0, .100, 0), (.054, .040, .027), None, .008, stuff=METAL, col=BRASS)]).map(ScR, q), 'hips')
    guom = Prop(h, 'guom', join([lathe([(0, -.115), (.016, -.112), (.021, -.098), (.016, -.084), (.0, -.082)], 14, stuff=METAL, col=BRASS), tube([[0, -.085, 0], [0, .06, 0]], .0125, 10, stuff=LEATHER, col=hexc('3a2417')), box((0, .070, 0), (.17, .018, .024), None, .005, stuff=METAL, col=BRASS), slab([(-.0205, .075), (-.0190, .52), (-.0150, .68), (0, .775), (.0150, .68), (.0190, .52), (.0205, .075)], .0085, .0035, stuff=METAL, col=STEEL * 1.05)]), 'hips', ScR, q)
    m = Mover(h, .04, dict(feet=((.035, .03), (.035, -.02)))); C = hop(h, dict(cuoi=.08, cau=.2)); base = free_arms(m)

    def arms(p, t, mode):
        base(p, t, mode)
        if mode in ('idle', 'talk'): m.hand(p, 'L', (.230, 1.035 + .003 * wave(t), .115), (1, -.4, -.7), along=(-.05, -.45, .9), palm=(-.6, -.75, -.2), curl=.9)
    common(m, C, arms, None, dict(stride=.56, lift=.07), dict(speed=4.0, stride=.80, lift=.21, lean=.19, bob=.036, duty=.38), wspeed=1.2)
    D = Deeds(m, C, arms); D.fallen(lambda p, w: (D.side(p, 'R', w, lambda: m.hand(p, 'R', near(p, 'R', (.02, -.43, .24)), (-.6, -.3, -1), curl=.6)), D.side(p, 'L', w, lambda: m.hand(p, 'L', near(p, 'L', (.03, -.44, .18)), (.6, -.3, -1), curl=.6))), deep=.45)

    def blade(name, secs, T, rows, a, u, grab, back, marks, jaw=None):
        """Out along the scabbard, through a and u (from T[2] to T[-4]), in again the same way."""
        def hands(p, t):
            q_, u_, f = guom.home(p); q_ = q_ - 0 * u_; out = q_ - u_ * .42; A_ = [q_, q_, out] + [near(p, 'R', x) for x in a] + [out, q_, q_]; U_ = [u_, u_, u_] + [unit(A(*x)) for x in u] + [u_, u_, u_]; v = unit(kf(t, T, U_)); w = hold(t, T[1], T[2], T[-3], T[-2])
            D.side(p, 'R', hold(t, 0, grab, back, 1), lambda: m.grip(p, 'R', kf(t, T, A_), v, unit(f * (1 - w) + A(0, .3, 1) * w) if abs(v[2]) < .85 else unit(f * (1 - w) + A(0, 1, 0) * w), elbow=(-.8, -.3, -.4)))
            if grab <= t <= back: guom.carry(p)
        D.do(name, secs, T, rows, hands, marks, jaw)
    L_ = (.05, .42, 0, .0, -.05, .02, .03, .16, .06, -.30, .035, .06, 0, 0, .035, -.04, 0, .10)
    # drawn and cut in one, from the left hip to the right, then back into the scabbard
    blade('attack1', 1.7, [0, .15, .27, .35, .43, .54, .68, .80, 1], [(), L_, (.04, .50, 0, .0, -.06, .04, .03, .20, 0, -.40, .035, .12, .06, 0, .035, -.04, 0, .15), (.16, .10, 0, .01, -.11, .12, .06, .06, -.04, -.08, .035, .34, 0, 0, .04, -.08, 0, .50), (.12, -.55, .03, .0, -.11, .12, .05, -.18, -.02, .50, .035, .34, 0, 0, .04, -.08, 0, .45), (.05, -.10, 0, 0, -.06, .06, .03, .0, 0, .10, .035, .30, 0, 0, .04, -.06, 0, .30), (.05, .42, 0, .0, -.05, .04, .03, .16, .12, -.30, .035, .16, .05, 0, .035, -.04, 0, .15), L_, ()],
          [(.05, -.06, .50), (-.24, -.06, .36), (.04, -.12, .42)], [(.25, .12, 1), (-.95, .22, .35), (.45, .10, .85)], .14, .82, dict(strike=.35 * 1.7))
    # the sword goes up, he calls, and it falls to show the way
    UP = (-.14, -.10, 0, .0, .0, .0, -.04, 0, -.16, .08, .035, .20, 0, 0, .04, -.05, 0, .10); GO = (.14, .20, 0, .01, -.08, .12, .05, .08, -.08, -.18, .035, .34, 0, 0, .04, -.08, 0, .45)
    blade('skill', 2.2, [0, .12, .22, .33, .52, .62, .70, .80, .89, 1], [(), L_, (.02, .30, 0, .0, -.03, .02, .02, .10, 0, -.20, .035, .12, .06, 0, .035, -.04, 0, .10), UP, UP, GO, GO, (.05, .42, 0, .0, -.05, .04, .03, .16, .12, -.30, .035, .16, .05, 0, .035, -.04, 0, .15), L_, ()],
          [(-.08, .44, .08), (-.08, .45, .08), (.0, .02, .52), (.0, .0, .52)], [(.02, 1, .02), (.02, 1, .0), (.05, .10, 1), (.05, .06, 1)], .11, .90, dict(strike=.34 * 2.2), jaw=([0, .26, .34, .48, .56, .64, .74, 1], [0, .03, .42, .36, .10, .34, 0, 0]))
    dong_doi(m, C, tay=dict(L='goi', R='goi'), nhin=(-.02, .12, 0))
    h.finish(OUT + '/edric.bin', C)


@person
def linh_ma():
    """Chapter 8: the pale ghost of a fallen soldier in torn armour; below the knees there is only mist."""
    h = Human(1.78, headk=1.10, wide=1.02, limb=.96, seed=81); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'bfe2f5'; B = 'a9d6f0'
    h.head(dict(jaw=1.0, chin=1.02, brow=1.0, nose=1.05, bridge=.4, thin=.75, age=.25, eye=1.06, open=.86, iris='d8f4ff', haircol='9ccbe6', browcol='9ccbe6', lips='9cc7de', blush='a8d4ea', browtilt=-.006), SK); longhair(h, '8fc3e0', 'c8ecff', .01, .10, 170, .0050, chains=False, seed=9, curl=.10)
    sh = h.shirt(.012, .96, .018, .92, col='7fb8d8', amp=1.2); g_ = np.random.default_rng(1)
    h.skirt(up(1.02), up(.36), .10, 8, .022, '8cc4e2', grow=.020, rows=26, cols=100, edgefn=lambda Q: .13 * np.abs(np.sin(Q * 7 + 1)) + .10 * np.abs(np.sin(Q * 11.3)))
    pl = h.trunk.like(); pl.d -= .024; pl.ball((0, up(1.27), .098 * k), A(.110, .140, .048) * k, .05); X = np.meshgrid(*pl.ax, indexing='ij'); P = np.stack(X, -1); x, y = np.abs(P[..., 0]), P[..., 1]; e = np.minimum(np.minimum((np.sqrt((x / .090) ** 2 + ((y - up(1.475)) / .062) ** 2) - 1) * .06, (np.sqrt(((x - .205 * k) / .070) ** 2 + ((y - up(1.36)) / .125) ** 2) - 1) * .06), y - up(1.08) - .06 * (fbm(P, 11) - .4)); hole = np.sqrt(((P[..., 0] - .055) / .030) ** 2 + ((y - up(1.27)) / .050) ** 2) - 1 + 1.6 * (fbm(P + 3, 22) - .5); e = np.where(P[..., 2] > 0, np.minimum(e, hole * .03), e); pl.d = np.maximum(np.maximum(pl.d, np.float32(-e)), np.float32(-(h.trunk.d - .013))); q = pl.part(6500, stuff=METAL, col=hexc('9cc6de')); M.add(q, h.TR, eps=.03)
    b, p, n = h.band(sh, up(1.02), .044, .006, '5f93b3', ['hips', 'spine'], lift=.010); h.buckle(p[0], n[0], .025, hexc('b8dff2'), 'hips')
    for i in range(3):
        for sd in ((0, 1) if i < 2 else (0,)): S = J['arm']; c2 = Clay(S - .17, S + .17, .0045); m_ = S + h.d * .038 * i * k; rr = (.082 - .006 * i) * k; c2.ball(m_, (rr,) * 3, 0); c2.ball(m_, (rr - .008,) * 3, .001, '-'); e_ = np.stack(np.meshgrid(*c2.ax, indexing='ij'), -1) - m_; c2.d = np.maximum(c2.d, np.float32(np.maximum(-((e_ @ A(.766, .643, 0)) + .004) * .9, (e_ @ h.d) - .038 + .03 * (fbm(e_, 26) - .3)))); pt = c2.part(1200, stuff=METAL, col=hexc('9cc6de')); pt = pt if not sd else wind(pt.flip()); M.add(pt, ['clavi' + 'LR'[sd], 'arm' + 'LR'[sd]] if i == 0 else ['arm' + 'LR'[sd]], eps=.03)
    lg = Clay((-.24, .28, -.2), (.24, up(1.02), .2), .0075); z_ = k * h.limb; lg.path([J['thigh'], J['shin'], J['shin'] * .7 + J['foot'] * .3], [.080 * z_, .058 * z_, .040 * z_], .02, sym=True); M.add(lg.part(1800, stuff=CLOTH, col=hexc('74aecf')), ['thighL', 'thighR', 'shinL', 'shinR'])
    for q in M.parts: q.glow = np.maximum(q.glow, .02)
    g = np.random.default_rng(6); nT = 34; a = g.uniform(0, TAU, nT); rt = np.stack([np.sin(a) * g.uniform(.05, .22, nT), g.uniform(.42, .70, nT), np.cos(a) * g.uniform(.05, .20, nT)], 1); ml = locks(rt, np.stack([np.sin(a) * .5, -1 + 0 * a, np.cos(a) * .5], 1), g.uniform(.38, .62, nT), .034, .5, 10, 7, (0, -1, -.35), .35, .5, 4, col=hexc('8fd0f2'), stuff=GHOST, vary=.1); ml.glow[:] = np.clip(smooth(.55, .02, ml.v[:, 1]), 0, .95); M.add(ml, ['hips', 'sk0a', 'sk1a', 'sk2a', 'sk3a', 'sk4a', 'sk5a', 'sk0b', 'sk1b', 'sk2b', 'sk3b', 'sk4b', 'sk5b'], eps=.06); h.hands(skin=SK)
    h.cape(up(1.455), up(.42), 2.4, .20, '6fa9cc', 7, .030, lift=.034, segs=4, tatter=.42); sw = join([lathe([(0, -.11), (.014, -.107), (.018, -.095), (.013, -.083), (.0, -.081)], 12, stuff=METAL, col=hexc('9cc6de')), tube([[0, -.085, 0], [0, .06, 0]], .012, 8, stuff=LEATHER, col=hexc('5f93b3')), box((0, .070, 0), (.18, .018, .022), None, .005, stuff=METAL, col=hexc('9cc6de')), slab([(-.022, .07), (-.020, .46), (-.006, .52), (.004, .47), (.020, .55), (.022, .07)], .009, .004, stuff=METAL, col=hexc('c4e8fa'))]); h.held(sw)
    h.sk.meta['sheer'] = True; h.sk.meta['looks'] = dict(ghost=.62, rim=1.1, rim_col='7fd0ff'); h.sk.meta['lights'] = [dict(bone='chest', off=[0, .1, .1], col='7fc8ff', range=4., power=.9)]
    m = Mover(h, .10, dict(nod=.12)); C = hop(h, dict(cuoi=.18, lo=.3)); fr = free_arms(m)

    def arms(p, t, mode):
        p.move('hips', 0, (.030 + .022 * wave(t, 1 if mode != 'walk' else 2)) * k, 0)
        for S, g in (('L', 1), ('R', -1)): p.R.pop('thigh' + S, None); p.R.pop('shin' + S, None); p.R.pop('foot' + S, None); p.turn('thigh' + S, .10 + .08 * wave(t, 1, .25 * g), 0, g * .02); p.turn('shin' + S, .35 + .10 * wave(t, 1, .1 + .25 * g))
        fr(p, t, 'idle' if mode == 'walk' else mode); b = p.glob('armR')[1] / k; m.grip(p, 'R', b + A(-.12, -.46 + .006 * wave(t), .10), (-.06, -.80, .60), elbow=(-.6, -.3, -1))
    common(m, C, arms, None, dict(stride=.3, lift=.01, sway=.03, lean=.12), wspeed=1.0); h.finish(OUT + '/linh_ma.bin', C)


@person
def hien_gia():
    """Chapter 9: the blind sage, white cloth over the eyes, long white beard, ochre robe, staff."""
    h = Human(1.72, headk=1.12, wide=.98, limb=.94, seed=91); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'c2906c'
    h.head(dict(jaw=1.0, chin=1.0, brow=1.0, nose=1.25, bridge=.5, nosel=1.15, cheek=1.05, age=.95, thin=.55, eye=1.0, open=.35, iris='cfd8dc', blind=True, haircol='e4e0d8', browcol='e4e0d8', browbush=1.6, browthick=1.4, lips='93604e', long=1.05), SK)
    longhair(h, 'cfcbc4', 'f1eee8', .0, .21, 240, .0060, seed=5, high=.196); beard(h, 'd2cec7', 'f4f1ea', .33, 280, .0068, wild=.10, taper=.55, seed=3, mlong=.085, chains=4)
    a = np.arange(48) / 48 * TAU; d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); P = h.h['clay'].hit(d * .2 + A(0, .1095, 0) + A(0, .004, 0) * np.cos(a)[:, None], -d, .0085); P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4; h.onhead(tube(P, np.tile([.0042, .0185], (48, 1)), 12, ref=d, closed=True, stuff=CLOTH, col=hexc('e9e3d2'), shape=lambda b: SQ(b) * (1 + .05 * np.sin(9 * b))))
    for i, x in enumerate((.012, -.014)): h.onhead(tube(curve([[x * .3, .108, -.118], [x, .085, -.140], [x * 1.8, .02, -.150], [x * 1.4, -.05 - .02 * i, -.146]], 14), np.stack([np.full(14, .003), np.linspace(.012, .017, 14)], 1), 8, ref=(0, 0, 1), stuff=CLOTH, col=hexc('ded7c4')))
    sh = robe(h, 'b07a2c', y1=.05, flare=.15, folds=11, wide_sleeve=.056, trim='7a4a1c', amp=1.2); h.boots(.12, '5a3f28', straps=0, grow=.005); h.band(sh, up(1.02), .062, .012, '6d3a1f', ['hips', 'spine'], lift=.010, stuff=CLOTH)
    r, nn = h.ring(sh, up(1.02), 44, lift=.02); f = r[42] + nn[42] * .006; sa = np.stack([curve([f + A(x, 0, 0), f + A(x * 1.1, -.18, .035), f + A(x * 1.25, -.46, .070)], 14) for x in np.linspace(-.032, .032, 6)], 1); M.add(sheet(sa, .006, (0, 0, 1), stuff=CLOTH, col=hexc('6d3a1f')), ['hips', 'sk5a', 'sk0a'], eps=.03)
    q = np.linspace(-1, 1, 30); 
    for sg in (1, -1): ys = np.linspace(1.445, 1.05, 24); x = sg * (.075 * smooth(1.05, 1.45, ys) + .012); w_ = sh.hit(np.stack([x, up(ys), np.full(24, .4)], 1), A(0, 0, -1), .010); M.add(tube(w_, np.tile([.004, .020], (24, 1)), 8, ref=(0, 0, 1), shape=SQ, stuff=CLOTH, col=hexc('7a4a1c')), h.TR, eps=.03)
    h.hands(skin=SK); st = join([staff(1.72, .95, '6f573c', .0150, seed=9, crook=.0, knob=False), tube(curve([[0, .74, 0], [.035, .82, .0], [.045, .90, 0], [.0, .95, 0], [-.045, .90, 0], [-.032, .835, 0], [.0, .82, .012]], 30), spread([.014, .012, .011, .010, .009, .007, .003], 30), 8, stuff=WOOD, col=hexc('6f573c')), crystal((0, .868, 0), (0, 1, 0), .050, .013, 6, 3, stuff=STONE, col=hexc('ffd27a'), glow=.35)]); h.held(st); h.sk.meta['lights'] = [dict(bone='itemR', off=[0, 0, .88], col='ffd48a', range=3.5, power=.8)]; h.sk.meta['looks_at'] = False
    m = Mover(h, .14, dict(nod=-.05, tilt=.05)); C = hop(h, dict(cuoi=.25, nheo=.25)); arms = held_arms(m, at=(-.30, 1.16, .26), shaft=(-.02, 1, .03)); common(m, C, arms, None, dict(stride=.40, lift=.045, lean=.02), wspeed=.8, secs=5.); h.finish(OUT + '/hien_gia.bin', C)


@person
def elen():
    """Chapter 10: a village girl in her teens, long brown hair, plain white and green dress, a crown of flowers."""
    h = Human(1.60, fem=1., headk=1.17, wide=.92, limb=.84, bust=.55, child=.25, seed=101); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'e6b18d'
    h.head(dict(jaw=.88, chin=.84, brow=.4, nose=.76, nosew=.86, cheek=1.05, fem=1., young=.65, eye=1.28, open=1.06, slant=.03, iris='5f8a4a', haircol='6b4226', browcol='5a3820', browthick=.75, lips='c0655c', lip=1.12, smile=.8, blush='d86a5a', ruddy=1.25, fat=.22, mouthw=.92, lipc=.85), SK)
    longhair(h, '5a3620', '946039', .010, .30, 260, .0064, seed=3, curl=.12, high=.172, face=.62)
    a = np.arange(44) / 44 * TAU; d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); P = h.h['clay'].hit(d * .2 + A(0, .180, 0) + A(0, -.018, 0) * np.cos(a)[:, None] * -1, -d, .021); h.onhead(tube(P, .0042, 6, closed=True, stuff=WOOD, col=hexc('5f6b35'))); g = np.random.default_rng(3); fl = []
    for i in range(44):
        o = unit(P[i] - A(0, .13, -.01)); q = P[i] + o * .003 + g.normal(size=3) * .002; R_ = frame(unit(o + g.normal(size=3) * .25))
        if i % 3 == 0:
            col = [hexc(c) for c in ('f4efe4', 'e8b4bd', 'f2d27a', 'c9b4e0')][(i // 3) % 4]; n5 = 5 + (i % 2)
            for j in range(n5): b = j / n5 * TAU; e1 = A(np.cos(b), np.sin(b), .35); fl.append(sheet(np.array([[[-.0025, 0, 0], [0, 0, .0006], [.0025, 0, 0]], [[-.0062, .009, .002], [0, .009, .0], [.0062, .009, .002]], [[-.0035, .0165, .004], [0, .018, .003], [.0035, .0165, .004]]]), .0008, stuff=CLOTH, col=col, glow=.02).map(R_ @ rot((0, 0, 1), b) @ rot((1, 0, 0), .35), q))
            fl.append(lathe([(0, .004), (.003, .003), (.0042, 0)], 8, stuff=CLOTH, col=hexc('e0a83a')).map(R_ @ rot((1, 0, 0), PI / 2), q + R_[:, 2] * .001))
        else: u = g.uniform(0, 6.28); fl.append(sheet(np.array([[[-.001, 0, 0], [0, 0, .0], [.001, 0, 0]], [[-.0055, .012, .002], [0, .012, .0], [.0055, .012, .002]], [[-.0006, .026, .003], [0, .027, .003], [.0006, .026, .003]]]), .0008, stuff=CLOTH, col=hexc('5f8438') * g.uniform(.8, 1.2)).map(R_ @ rot((0, 0, 1), u) @ rot((1, 0, 0), .5), q))
    h.onhead(join(fl)); w = h.shirt(.010, .90, .030, .92, col='ece4d2', amp=1.2, open_neck=1.452); bo = h.shirt(.018, 0, 0, .955, col='4c7a4a', arms=False, open_neck=1.375, hole=.128, amp=.5); h.skirt(up(1.02), up(.12), .212, 11, .018, 'ece4d2', grow=.012, rows=28, cols=100, trim='4c7a4a', trimw=.035, thick=.012); h.skirt(up(1.03), up(.26), .258, 9, .014, '4c7a4a', grow=.048, a0=.42, a1=TAU - .42, rows=26, cols=88, trim='c9a75a', trimw=.025, thick=.016, bend=lambda G, T, Q: G + np.stack([np.sin(Q), Q * 0, Q * 0], -1) * (np.sin(Q) ** 12 * .034)[..., None])
    for i in range(5):
        y0 = up(1.32 - i * .045)
        for g_ in (1, -1): q = bo.hit(np.array([[g_ * .022, y0, .4], [-g_ * .022, y0 - .030, .4]]), A(0, 0, -1), .003); M.add(tube(np.linspace(q[0], q[1], 6), .0022, 6, stuff=CLOTH, col=hexc('d9c48a')), h.TR)
    b, p, n = h.band(bo, up(1.03), .026, .005, 'c9a75a', ['hips', 'spine'], lift=.006, stuff=CLOTH); h.boots(.17, '6d4a30', straps=1, buckle=BRASS, grow=.006); h.hands(skin=SK)
    q = w.hit(A(0, up(1.375), .4)[None], A(0, 0, -1), .012)[0]; a = np.linspace(-1.9, 1.9, 24); ch = w.hit(np.stack([.062 * np.sin(a) * k, up(1.445) - .072 * (np.cos(a / 1.9 * PI / 2)) ** 1.3, np.full(24, .4)], 1), A(0, 0, -1), .006); M.add(tube(ch, .0016, 5, stuff=METAL, col=GOLD), ['chest']); M.add(lathe([(0, -.012), (.008, -.008), (.010, -.001), (.006, .006), (0, .009)], 10, stuff=STONE, col=hexc('7fd0b0'), glow=.12).map(None, ch[12] + A(0, -.008, .004)), 'chest')
    m = Mover(h, 0., dict(hipr=.05, shift=.022, tilt=.05, feet=((.0, .03), (.0, -.02)))); C = hop(h, dict(cuoi=.25)); arms = free_arms(m, clasp=(.035, 1.045, .205)); common(m, C, arms, None, dict(stride=.56, lift=.075, sway=.030, width=-.02), dict(speed=3.8, stride=.84), wspeed=1.2)
    D = Deeds(m, C, arms); D.fallen(lambda p, w: [D.side(p, S, w, lambda: m.hand(p, S, near(p, S, (-g * .03, -.42, .21)), (g * .6, -.3, -1), curl=.35)) for S, g in (('L', 1), ('R', -1))])

    def palms(name, secs, T, rows, keys, wL, wR, marks, jaw=None):
        """keys: side -> (place from the shoulder, where the fingers point, where the palm looks, curl), drawn for the left hand."""
        g_ = {S: roads(T, a=[q[0] for q in K], d=[q[1] for q in K], n=[q[2] for q in K], c=[[q[3]] for q in K]) for S, K in keys.items()}
        def hands(p, t):
            for S, g, w in (('L', 1, wL), ('R', -1, wR)): m_ = A(g, 1, 1); v = g_[S](t); D.side(p, S, hold(t, *w), lambda: m.hand(p, S, near(p, S, v['a'] * m_), (g * .7, -.7, -.35), along=unit(v['d'] * m_), palm=unit(v['n'] * m_), curl=v['c'][0]))
        D.do(name, secs, T, rows, hands, marks, jaw)
    HE = ((-.09, -.20, .20), (-.45, .85, .15), (-.6, 0, -.8), .30); PU = ((.0, -.02, .50), (.05, 1, .30), (0, .05, 1), .06)
    # a tone leaves the palm of her right hand
    T = [0, .26, .40, .52, .64, .82, 1]; DR = ((.10, -.18, .02), (-.05, .95, .3), (0, 0, 1), .30)
    palms('attack1', 1.2, T, [(), (.02, -.35, .02, .0, -.03, -.03, 0, -.12, .02, .36, .0, .09, .03, 0, .01, -.03, 0, .04), (.0, -.55, .03, -.01, -.04, -.04, -.01, -.20, .0, .58, .0, .16, .05, 0, .01, -.03, 0, .06), (.12, .34, -.02, .01, -.06, .09, .04, .12, -.03, -.32, .0, .25, 0, 0, .015, -.05, 0, .45), (.13, .36, -.02, .01, -.06, .09, .04, .12, -.03, -.34, .0, .25, 0, 0, .015, -.05, 0, .45), (.04, .05, 0, .01, -.03, .03, .01, .02, 0, 0, .0, .13, .04, 0, .01, -.03, 0, .12), ()], dict(L=[HE] * 7, R=[HE, DR, DR, PU, PU, ((-.02, -.24, .28), (-.2, .8, .5), (-.3, -.3, .8), .25), HE]), (0, .26, .70, 1), (0, .20, .76, 1), dict(strike=.52 * 1.2))
    # the bell in her: both hands to the heart, up on her toes, and out with all of it
    T = [0, .20, .36, .48, .60, .80, 1]; BR = (-.10, 0, 0, .0, .030, -.01, -.03, 0, -.22, .02, .0, .03, .0, .35, .0, -.03, .0, .35); OU = (.16, 0, 0, .0, -.09, .12, .05, 0, -.10, .02, .0, .30, 0, 0, .01, -.06, 0, .55); OP = ((.20, -.02, .36), (.45, .85, .35), (.1, .15, 1), .05)
    palms('skill', 1.9, T, [(), (.10, 0, 0, .0, -.05, -.02, .02, 0, .20, .03, .0, .03, 0, 0, .0, -.03, 0, 0), BR, OU, OU, (.0, .0, 0, .01, -.02, .03, 0, 0, -.05, .04, .0, .13, .04, 0, .01, -.03, 0, .12), ()], {S: [HE, HE, ((-.09, -.10, .19), (-.35, .95, .1), (-.6, .1, -.7), .25), PU, OP, ((.02, -.26, .26), (-.1, .7, .6), (-.4, -.3, .6), .25), HE] for S in 'LR'}, (0, .18, .72, 1), (0, .18, .72, 1), dict(strike=.48 * 1.9), jaw=([0, .30, .44, .62, .74, 1], [0, .0, .24, .20, 0, 0]))
    dong_doi(m, C, 'quy', tay=dict(L='goi'), nhin=(.02, .18, .05))
    h.finish(OUT + '/elen.bin', C)


@person
def lai_buon():
    """The travelling merchant: cheerful, a huge pack full of bottles, a yellow scarf."""
    h = Human(1.72, headk=1.13, wide=1.08, belly=.6, limb=1.0, seed=111); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'd49a72'
    h.head(dict(jaw=1.08, chin=1.0, brow=.9, nose=1.3, nosew=1.2, cheek=1.2, fat=.55, age=.25, eye=1.06, open=.90, iris='4a3a26', haircol='2e221a', browcol='2e221a', browup=.004, lips='a55a4c', smile=1.8, mouthw=1.2, ruddy=1.7), SK)
    H.hairdo(h, H.fringe(.164, .098, .004), '33261c', '5f4836', ((220, .055, .0060, .10, .40), (200, .056, .0056, .2, .42)), 6, wild=.10, hat=(.150, -.10)); beard(h, '33261c', '5f4836', .040, 420, .0034, taper=.05, wild=.07, mlong=.045, curlup=.8)
    hat = Clay((-.22, .08, -.24), (.22, .34, .24), .0045); hat.ball((0, .172, -.012), (.180, .013, .196), 0); hat.ball((0, .195, -.018), (.105, .080, .112), .03); hat.ball((-.02, .268, -.03), (.055, .036, .058), .06); i_ = hat.like(); i_.d[:] = .2; i_.ball((0, .14, -.012), (.094, .092, .103), 0); hat.d = np.maximum(hat.d, -i_.d); hat.bend(lambda p: .012 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 3 + 1) * smooth(.10, .17, np.hypot(p[:, 0], p[:, 2])) * np.sign(p[:, 1] - .172) - .006 * (1 - np.abs(2 * noise(p * [16, 26, 16]) - 1)) ** 3, .014); h.onhead(hat.part(3600, stuff=CLOTH, col=hexc('5b3a63')).map(rot((1, 0, 0), -.06))); a = np.arange(40) / 40 * TAU; d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); P = hat.hit(d * .2 + A(0, .195, -.015), -d, .002); h.onhead(tube(P, np.tile([.003, .011], (40, 1)), 8, ref=d, closed=True, stuff=CLOTH, col=hexc('d9a83c')).map(rot((1, 0, 0), -.06)))
    fe = np.array([curve([[.098, .20, -.02], [.125, .27, -.06], [.120, .33, -.13], [.095, .34, -.20]], 14) + A(0, 1, .3) * w * np.sin(np.linspace(.1, PI, 14))[:, None] ** .7 for w in np.linspace(-.022, .022, 5)]).transpose(1, 0, 2); h.onhead(sheet(fe, .0015, (1, 0, 0), (.2, 1.), stuff=FEATHER, col=hexc('c9503a')))
    h.trousers(col='4d5a52', low=.26, loose=.012); h.boots(.34, '5c3d26', straps=1, buckle=BRASS, cuffcol='7e5a38', grow=.018); sh = h.shirt(.012, .97, .022, .90, col='d9c9a4', amp=1.3); v = h.shirt(.022, 0, 0, .93, col='7a2f35', arms=False, open_neck=1.45, amp=.7); h.skirt(up(1.0), up(.62), .070, 7, .013, '7a2f35', grow=.024, a0=.28, a1=TAU - .28, trim='d9a83c', trimw=.05); h.band(v, up(1.01), .072, .013, 'd9a83c', ['hips', 'spine'], lift=.008, stuff=CLOTH)
    for i in range(5): q = v.hit(A(.0, up(1.40 - i * .065), .5)[None], A(0, 0, -1), .003)[0]; M.add(lathe([(0, .006), (.007, .005), (.010, 0)], 10, stuff=METAL, col=GOLD).map(rot((1, 0, 0), PI / 2), q), 'chest' if i < 3 else 'spine')
    h.scarf('d9a02c', tails=1, length=.42, ends='b5472f'); h.hands(skin=SK); b, p, n = h.band(v, up(.985), .030, .005, '3c2718', 'hips', lift=.020); [h.pouch(p[i], n[i], (.075, .085, .05), c) for i, c in ((8, '6b472b'), (32, '523420'), (36, '7a5532'))]
    # the pack: a frame of wood, rolled blankets, drawers and bottles of every colour
    B = A(0, up(1.18), -.33); g = np.random.default_rng(7); q = []; co = Clay((-.34, -.42, -.26), (.34, .46, .26), .009); co.block((0, -.02, 0), (.215, .30, .130), .06, 0); co.bend(lambda p: .010 * np.sin(p[:, 1] * 26) * (np.abs(p[:, 0]) < .2) - .012 * (fbm(p, 9) - .5), .03); q.append(co.part(2600, stuff=LEATHER, col=hexc('6b4a2c')))
    for x in (-.225, .225): q.append(tube([[x, -.40, .10], [x, .40, .10], [x * .9, .56, .06]], .014, 8, n=12, stuff=WOOD, col=hexc('8a6238')))
    for y in (-.36, .32): q.append(tube([[-.25, y, .10], [.25, y, .10]], .012, 8, stuff=WOOD, col=hexc('8a6238')))
    for y, r, c in ((.365, .085, '4d6b7a'), (.50, .062, 'a8542f')):
        t = np.linspace(-.30, .30, 16); q.append(tube(np.stack([t, np.full(16, y), 0 * t], 1), r * (1 + .05 * np.sin(t * 40)), 16, stuff=CLOTH, col=hexc(c))); [q.append(tube(np.stack([np.full(18, x), y + np.cos(np.arange(18) / 18 * TAU) * (r + .004), np.sin(np.arange(18) / 18 * TAU) * (r + .004)], 1), np.tile([.005, .014], (18, 1)), 6, closed=True, stuff=LEATHER, col=hexc('3a2618'))) for x in (-.17, .17)]
        for s_ in (-1, 1): a = np.linspace(0, 11, 40); q.append(tube(np.stack([np.full(40, s_ * .302), y + np.cos(a) * r * a / 11 * .95, np.sin(a) * r * a / 11 * .95], 1), .004, 4, stuff=CLOTH, col=hexc(c) * .7))
    for y in (-.20, -.02, .15): q.append(tube(co.hit(np.stack([np.sin(np.arange(40) / 40 * TAU) * .33, np.full(40, y), np.cos(np.arange(40) / 40 * TAU) * .25], 1), -np.stack([np.sin(np.arange(40) / 40 * TAU), np.zeros(40), np.cos(np.arange(40) / 40 * TAU)], 1), .004), np.tile([.004, .018], (40, 1)), 8, closed=True, shape=SQ, stuff=LEATHER, col=hexc('38241a')))
    cols = ('3f8f6a', 'b5402f', '4a78b5', 'c98a2c', '8a4fa0', '5fb0a8', 'd0c04a', 'b0566f')

    def bottle(c, s_, r=.026, tall=.10): return join([lathe([(0, -tall), (r * .9, -tall), (r, -tall + .008), (r, -.035), (r * .45, -.012), (r * .40, .012), (r * .55, .014), (r * .55, .020), (0, .020)], 12, stuff=STONE, col=hexc(c), glow=.03), lathe([(r * .36, .015), (r * .40, .036), (0, .038)], 8, stuff=WOOD, col=hexc('a07a4c')), lathe([(r * 1.02, -tall * .72), (r * 1.02, -tall * .42)], 12, stuff=CLOTH, col=hexc('e0d4b0'))]).map(rot((0, 0, 1), g.uniform(-.14, .14)), s_)
    for i in range(20): r0 = i // 7; x = (i % 7 - 3) * .062; q.append(bottle(cols[i % 8], (x, .235 - .175 * r0 + g.uniform(-.01, .01), -.165), g.uniform(.020, .028), g.uniform(.075, .11)))
    for i in range(6): sd = 1 if i % 2 else -1; q.append(bottle(cols[(i * 3 + 1) % 8], (sd * .255, .16 - .19 * (i // 2), -.02 + .02 * (i % 3)), .026, .10))
    pk = join(q); M.add(pk.map(None, B), 'chest'); lt = lantern(.95); h.sk.add('lamp', 'chest', B + A(.262, .30, .13)); [setattr(z, 'w', np.pad(z.w, ((0, 0), (0, len(h.sk.names) - z.w.shape[1])))) for z in M.parts]; M.add(join([lt, tube([[-.04, .012, 0], [0, .0, 0]], .006, 6, stuff=METAL, col=IRON)]).map(None, h.sk.at('lamp')), 'lamp', soft=0); h.sk.springs.append(dict(root='lamp', end='lamp', tip=(0, -.2, 0), stiff=.6, drag=.2, grav=.8, r=.02, kind='lamp')); h.sk.meta['lights'] = [dict(bone='lamp', off=[0, -.15, 0], col='ffbe6a', range=4., power=1.2)]
    for g_ in (1, -1): h.strap(v, [(g_ * .10, up(1.44), -.10), (g_ * .118, up(1.445), .0), (g_ * .118, up(1.36), .11), (g_ * .130, up(1.18), .13), (g_ * .160, up(1.07), .03), (g_ * .13, up(1.06), -.10)], .040, '3f2919', h.TR, lift=.010)
    m = Mover(h, .10, dict(hipr=.03)); C = hop(h, dict(cuoi=.45, nheo=.25)); fr = free_arms(m)

    def arms(p, t, mode):
        fr(p, t, mode)
        if mode == 'idle': [m.hand(p, S, (g_ * .150, 1.275 + .003 * wave(t), .165), (g_ * .9, -.7, -.3), along=(-g_ * .35, .75, .1), palm=(0, .1, -1), curl=1.15) for S, g_ in (('L', 1), ('R', -1))]
    common(m, C, arms, None, dict(stride=.48, lift=.07, sway=.034), wspeed=1.05, secs=3.6); h.finish(OUT + '/lai_buon.bin', C)


@person
def tho_ren():
    """The smith: broad, bare arms, leather apron, a hammer that never rests long."""
    h = Human(1.86, headk=1.08, wide=1.24, limb=1.32, belly=.12, seed=121); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'b97a55'
    h.head(dict(jaw=1.22, chin=1.2, brow=1.35, nose=1.2, nosew=1.25, cheek=1.05, age=.28, eye=.98, open=.84, iris='4a3a2a', haircol='1f1814', browcol='1f1814', browthick=1.6, browtilt=.005, lips='8f5040', dirt=.35, ear=1.1), SK)
    H.hairdo(h, H.fringe(.172, .108, .022), '231b17', '3d312a', ((300, .050, .0050, .05, .30), (260, .052, .0046, .14, .32), (140, .046, .0040, .26, .32)), 3, wild=.06, flow=lambda p, n, d: d * .15 + (A(0, -.10, -1) - n * (n @ A(0, -.10, -1))[:, None]) + n * .12); beard(h, '231b17', '453830', .070, 420, .0046, taper=.4, wild=.10, mlong=.036, chains=2)
    h.trousers(col='3d3a38', low=.24, loose=.008); h.boots(.36, '3c2a1c', straps=2, buckle=IRON, grow=.018); sh = h.shirt(.010, 0, 0, .90, col='857a68', arms=False, hole=.205, amp=1.)
    z = k * h.limb; ar = Clay(np.minimum(J['arm'], J['hand']) - .10, np.maximum(J['arm'], J['hand']) + .10, .006); S, E, Hn = J['arm'], J['fore'], J['hand']; ar.cone(S, E, .049 * z, .041 * z, 0); ar.cone(E, Hn, .041 * z, .029 * z, .03); ar.ball(S + A(.010, -.012, 0) * k, A(.056, .062, .057) * z, .03); ar.ball(S + h.d * .13 * k + A(0, 0, .022) * k, A(.040, .062, .036) * z, .03, turn=rot((0, 0, 1), .70)); ar.ball(S + h.d * .13 * k - A(0, 0, .024) * k, A(.038, .066, .032) * z, .03, turn=rot((0, 0, 1), .70)); ar.ball(E + h.d2 * .060 * k + A(.008, .008, .006) * k, A(.040, .060, .042) * z, .03, turn=rot((0, 0, 1), .65)); pt = ar.part(3200, stuff=SKIN, col=hexc(SK)); pt.col *= (.92 + .14 * fbm(pt.v, 20)[:, None]); M.add(pt, ['claviL', 'armL', 'foreL', 'handL'], mirror=True, eps=.02)
    for i in range(2): t_ = .62 + .16 * i; m_ = E + (Hn - E) * t_; X = frame(h.d2); a = np.arange(20) / 20 * TAU; P = m_ + (X[:, 0] * np.cos(a)[:, None] + X[:, 1] * np.sin(a)[:, None]) * (.049 - .010 * t_) * z; M.add(tube(P, np.tile([.006, .038], (20, 1)), 8, ref=P - m_, closed=True, shape=SQ, stuff=LEATHER, col=hexc('3f2a1b')), 'foreL', mirror=True)
    v = h.trunk.like(); v.d -= .020; bb = v.like(); y = v.ax[1][None, :, None]; x = np.abs(v.ax[0][:, None, None]); zz = v.ax[2][None, None, :]; v.d = np.maximum(np.maximum(v.d, np.float32(-(h.trunk.d - .011))), np.float32(np.maximum(np.maximum(y - up(1.385), x - (.105 + .075 * smooth(up(1.30), up(1.12), y)) * k), -zz + .02))); v.d = np.maximum(v.d, np.float32(up(1.00) - y)); q = v.part(2400, stuff=LEATHER, col=hexc('4c3220')); M.add(q, h.TR, eps=.03); h.skirt(up(1.02), up(.40), .055, 3, .009, '4c3220', grow=.032, a0=-1.05, a1=1.05, cols=36, stuff=LEATHER, thick=.010, trim='6e4c2e', trimw=.04)
    for g_ in (1, -1): h.strap(bb, [(g_ * .095, up(1.375), .16), (g_ * .092, up(1.45), .03), (g_ * .06, up(1.44), -.09), (-g_ * .04, up(1.25), -.16)], .030, '35231a', h.TR, lift=.006)
    b, p, n = h.band(bb, up(1.02), .050, .008, '2d1e14', ['hips', 'spine'], lift=.016); h.buckle(p[0], n[0], .028, IRON, 'hips'); q = p[33] + n[33] * .02
    M.add(join([tube([[x_, .03, 0], [x_ * 1.3, -.17, .01], [x_ * .5, -.26, .0]], [.0065, .006, .004], 7, n=10, stuff=METAL, col=IRON) for x_ in (-.018, .018)]).map(frame(n[33] * [1, 0, 1]), q), 'hips'); h.hands(skin=SK)
    hm = [tube([[0, -.24, 0], [0, .0, 0], [0, .26, 0]], [.0165, .0145, .015], 10, n=8, stuff=WOOD, col=hexc('7d5a37')), box((0, .275, .0), (.066, .070, .150), None, .010, stuff=METAL, col=STEEL * .72), box((0, .275, .080), (.074, .078, .030), None, .010, stuff=METAL, col=STEEL * .8), box((0, .275, -.082), (.050, .058, .030), None, .010, stuff=METAL, col=STEEL * .8), lathe([(.018, -.24), (.020, -.23), (.018, -.215)], 10, stuff=LEATHER, col=hexc('35231a'))]; h.held(join(hm)); m = Mover(h, .03, dict(feet=((.045, .03), (.045, -.03)))); C = hop(h, dict(cuoi=.12, cau=.3)); fr = free_arms(m)

    def arms(p, t, mode):
        fr(p, t, mode); b_ = p.glob('armR')[1] / k; q_ = -np.cos(TAU * t) if mode == 'walk' else 0; m.grip(p, 'R', b_ + A(-.12, -.46 + .003 * wave(t), .08 - .16 * q_), (-.12, -.24, .70), elbow=(-.68, -.26, -1.15))
        if mode == 'idle': m.hand(p, 'L', (.225, 1.045 + .003 * wave(t), .150), (1, -.4, -.5), along=(-.7, -.35, .55), palm=(-.2, .1, -1), curl=1.0)
    common(m, C, arms, None, dict(stride=.56, lift=.07, sway=.03), wspeed=1.2)
    T_ = [0, .30, .44, .50, .62, 1]; B0 = (.22, 0, 0, 0, -.06, -.02, .12, 0, .10, 0, .05, .16, 0, 0, .06, -.14, 0, .2); act(m, C, 'work', 1.15, T_, [B0, (.05, -.30, 0, 0, -.04, -.03, .05, -.1, .05, .2, .05, .16, 0, 0, .06, -.14, 0, .2), (.50, .12, 0, 0, -.12, -.03, .20, 0, .12, 0, .05, .16, 0, 0, .06, -.14, 0, .25), (.48, .12, 0, 0, -.12, -.03, .20, 0, .12, 0, .05, .16, 0, 0, .06, -.14, 0, .25), (.40, .06, 0, 0, -.09, -.02, .16, 0, .12, 0, .05, .16, 0, 0, .06, -.14, 0, .2), B0], lambda p, t: (m.grip(p, 'R', kf(t, T_, [(-.22, 1.16, .34), (-.30, 1.58, .10), (-.06, .845, .43), (-.06, .855, .43), (-.08, .95, .42), (-.22, 1.16, .34)]), kf(t, T_, [(.1, .75, .65), (.05, .80, -.60), (.05, -.02, 1), (.05, .02, 1), (.05, .25, .95), (.1, .75, .65)]), (0, -1, .01), elbow=(-.8, -.3, -.6)), m.hand(p, 'L', (.18, .88, .44), (.8, -.6, -.6), along=(-.55, -.25, .8), palm=(-.3, -.9, 0), curl=1.0)), marks=dict(strike=.506), loop=True); h.finish(OUT + '/tho_ren.bin', C)


# ---- the folk of every village; their clothes come from ten palettes (slots 1..6)
def folk_pal(h, base): h.sk.meta['pal'] = {str(i + 1): c for i, c in enumerate(base)}


@person
def dan_0():
    """A village woman: brown braids, white headscarf, long apron dress, a basket of bread."""
    h = Human(1.64, fem=1., headk=1.13, wide=1.0, limb=.92, bust=.85, belly=.12, seed=131); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'dda37e'
    h.head(dict(jaw=.94, chin=.90, brow=.5, nose=.92, cheek=1.12, fem=1., fat=.28, eye=1.16, open=1.0, iris='6b4a2c', haircol='5a3a22', browcol='4e321e', browthick=.85, lips='b0605a', smile=.8, blush='cf6656', ruddy=1.4, young=.15), SK)
    hr = .150; longhair(h, '54341f', '84583a', .0, .02, 150, .0056, seed=4, chains=False, face=1., high=.168, hat=(.137, .55)); kc = Clay((-.14, -.03, -.17), (.14, .29, .14), .0040); kc.d = kc.d; kc.ball((0, .150, -.018), (.093, .104, .112), 0); kc.ball((0, .10, -.085), (.052, .055, .050), .05); i_ = kc.like(); i_.d = kc.d + .009; X = np.stack(np.meshgrid(*kc.ax, indexing='ij'), -1); fr = X[..., 1] - (.172 + .55 * (X[..., 2] - .085) - .10 * np.abs(X[..., 0])) ; kc.d = np.maximum(np.maximum(kc.d, -i_.d), np.float32(np.maximum(-fr, .040 - X[..., 1]) * .8)); kc.bend(lambda p: -(1 - np.abs(2 * noise(np.stack([p[:, 0] * 18, p[:, 1] * 14 + p[:, 2] * 18, p[:, 2] * 10], 1) + 2) - 1)) ** 3 * .006, .010); h.onhead(kc.part(3000, stuff=CLOTH, slot=1))
    for x in (.012, -.014): h.onhead(sheet(np.stack([curve([[x * .4 + u, .092, -.140], [x + u, .06, -.165], [x * 2 + u * 1.3, -.01, -.172]], 9) for u in np.linspace(-.014, .014, 4)], 1), .002, (0, 0, -1), stuff=CLOTH, slot=1))
    for g, S in ((1, 'L'), (-1, 'R')):                                                                                          # braids over the shoulders
        pts = [J['head'] + A(g * .078, .055, -.030) * h.hk, J['head'] + A(g * .098, -.03, .0) * h.hk, A(g * .110, up(1.44), .085), A(g * .100, up(1.32), .150), A(g * .092, up(1.20), .165)]; n_ = 46; C_ = curve(pts, n_); t = np.linspace(0, 1, n_); T_ = unit(np.gradient(C_, axis=0)); X_ = unit(np.cross(T_, A(0, 0, 1))); Y_ = np.cross(T_, X_); ch = h.sk.chain('braid' + S, 'chest', [C_[20], C_[32], C_[-1]], .02, stiff=1.6, drag=.5, grav=.3, kind='braid'); [setattr(z, 'w', np.pad(z.w, ((0, 0), (0, len(h.sk.names) - z.w.shape[1])))) for z in M.parts]
        for j in range(3): ph = t * 26 + j * TAU / 3; r = .0115 * k; P = C_ + X_ * (np.sin(ph) * r)[:, None] + Y_ * (np.sin(2 * ph) * r * .45)[:, None]; b_ = tube(P, .0098 * k * (1 - .35 * t), 7, stuff=HAIR, col=hexc('5a3a22') * (1 + .06 * j)); tt = np.repeat(t, 8); tt = np.r_[tt, np.full(len(b_.v) - len(tt), .0)]; tt[-9:] = 1.; W = np.zeros((len(b_.v), len(h.sk.names))); u = smooth(.10, .40, tt); W[:, h.sk.i('head')] = 1 - u; C2 = along(h.sk, b_, ch, np.clip((tt - .44) / .56, 0, 1), 'chest'); M.add(b_, w=W + C2 * u[:, None])
        e = locks(np.tile(C_[-1], (14, 1)) + np.random.default_rng(2).normal(size=(14, 3)) * .003, np.tile(A(0, -1, .1), (14, 1)), .05, .004, .6, 4, 5, seed=3, col=hexc('5a3a22'), stuff=HAIR); M.add(e, ch[-1]); M.add(tube(C_[-1] + np.stack([np.cos(np.arange(12) / 12 * TAU), 0 * np.arange(12), np.sin(np.arange(12) / 12 * TAU)], 1) * .012, .004, 6, closed=True, stuff=CLOTH, slot=4), ch[-1])
    w = h.shirt(.011, .62, .026, .92, col='ffffff', amp=1.2, open_neck=1.450, slot=2); bo = h.shirt(.019, 0, 0, .955, col='ffffff', arms=False, open_neck=1.38, hole=.132, amp=.5, slot=3); h.skirt(up(1.02), up(.09), .215, 11, .022, 'ffffff', grow=.016, rows=28, cols=98, trim='b8b0a0', trimw=.03, slot=3); h.skirt(up(1.035), up(.28), .200, 5, .012, 'ffffff', grow=.040, a0=-.85, a1=.85, cols=38, rows=22, slot=1, trim='c9c0ac', trimw=.03); b, p, n = h.band(bo, up(1.035), .030, .007, 'ffffff', ['hips', 'spine'], lift=.014, stuff=CLOTH, slot=1); h.boots(.15, '5a3d28', straps=0, grow=.006)
    ar = Clay(np.minimum(J['fore'], J['hand']) - .09, np.maximum(J['fore'], J['hand']) + .09, .005); z = k * h.limb; ar.cone(J['fore'], J['hand'], .040 * z, .029 * z, 0); M.add(ar.part(700, stuff=SKIN, col=hexc(SK)), ['foreL', 'handL'], mirror=True); h.hands(skin=SK)
    # basket: woven rings and stakes, loaves under a cloth
    q = []; R0 = lambda y: (.120 + .045 * (y / .13)); nA = 48; a = np.arange(nA) / nA * TAU
    for i in range(9): y = i * .0155; q.append(tube(np.stack([np.sin(a) * R0(y) * 1.25 + 0, y + .003 * np.sin(a * 12 + PI * (i % 2)), np.cos(a) * R0(y)], 1) + np.stack([np.sin(a), 0 * a, np.cos(a)], 1) * (.004 * np.sin(a * 12 + PI * (i % 2)))[:, None], .0085, 6, closed=True, stuff=WOOD, col=hexc('b08a52') * (.92 + .1 * (i % 2))))
    q.append(lathe([(0, 0), (.13, 0), (.13, .006), (0, .006)], 20, stuff=WOOD, col=hexc('8a6a3e'))); q.append(tube(np.stack([np.sin(a) * .212, .140 + .003 * np.sin(a * 24), np.cos(a) * .168], 1), .011, 7, closed=True, stuff=WOOD, col=hexc('9a7646'))); hh = np.linspace(-PI / 2, PI / 2, 22); q.append(tube(np.stack([np.sin(hh) * .205, .13 + np.cos(hh) * .20, 0 * hh], 1), np.stack([np.full(22, .009), np.full(22, .012)], 1), 8, stuff=WOOD, col=hexc('9a7646')))
    for i, (x, zz, an, s_) in enumerate(((-.08, .03, .3, 1.), (.06, .05, -.5, 1.05), (0, -.06, 1.3, 1.), (.09, -.05, .8, .85), (-.02, .02, .1, .9))): c = Clay((-.14, -.07, -.09), (.14, .07, .09), .007); c.ball((0, 0, 0), (.095 * s_, .040 * s_, .050 * s_), 0); [c.cone((-.05 + j * .034, .040 * s_, -.025), (-.036 + j * .034, .040 * s_, .025), .005, .005, .006, '-') for j in range(4)]; pt = c.part(420, stuff=LEATHER, col=hexc('c98a45')); q.append(pt.map(rot((0, 1, 0), an), (x, .135 + .012 * (i == 4) + .03 * (i == 4), zz)))
    ba = join(q); at = h.sk.at('itemL'); h.sk.add('basket', 'foreL', at); [setattr(z_, 'w', np.pad(z_.w, ((0, 0), (0, len(h.sk.names) - z_.w.shape[1])))) for z_ in M.parts]; M.add(ba.map(None, at + A(0, -.31, 0)), 'basket', soft=0); folk_pal(h, ('f2ecdc', 'efe6d2', '3f5f86', 'b5402f')); m = Mover(h, .0, dict(hipr=.04, shift=.02, tilt=.03)); C = hop(h, dict(cuoi=.35)); fr = free_arms(m)

    def arms(p, t, mode):
        fr(p, t, mode); b_ = .004 * wave(t, 2 if mode == 'walk' else 1); m.hand(p, 'L', (.165, 1.115 + b_, .245), (.95, -.55, -.35), along=(-.75, .10, .6), palm=(0, .5, -.85), curl=.8); G_, o_ = p.glob('foreL'); c = p.glob('foreL')[1] * .45 + p.glob('handL')[1] * .55 + A(.0, -.030, .0); p.face('basket', eul(.05 * wave(t, 1, .1), .5, .05 * wave(t, 1))); p.t['basket'] = G_.T @ (c - o_) - h.sk.off('basket')
        if mode == 'idle': m.hand(p, 'R', (.02, 1.065 + b_, .305), (-.9, -.6, -.3), along=(.8, .1, .3), palm=(.1, .3, -1), curl=.6)
    common(m, C, arms, None, dict(stride=.52, lift=.065, sway=.030, width=-.012), wspeed=1.1); h.finish(OUT + '/dan_0.bin', C)


@person
def dan_1():
    """A farmer: straw hat, brown vest, a hoe."""
    h = Human(1.76, headk=1.11, wide=1.04, limb=1.06, seed=141); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'bd8259'
    h.head(dict(jaw=1.05, chin=1.08, brow=1.05, nose=1.15, nosew=1.1, cheek=1.06, thin=.3, age=.42, eye=1.0, open=.84, iris='5a4a30', haircol='6b4d30', browcol='5a4028', stubble=.8, lips='95553f', smile=.6, ruddy=1.5, ear=1.12), SK)
    H.hairdo(h, H.fringe(.164, .100, .010), '5a402a', '8f6d48', ((200, .046, .0058, .10, .4), (180, .048, .0054, .2, .42)), 6, wild=.10, hat=(.152, -.12)); beard(h, '5a402a', '8a6a48', chin=False, mlong=.030, wide=.0048)
    hat = []; q_ = lambda r: .168 - .030 * np.maximum(r - .10, 0) / .13 + .0; 
    for i in range(17): r = .104 + i * .0080; a = np.arange(56) / 56 * TAU; y = .172 - .22 * (r - .104) ** 1.35 + .010 * np.sin(a * 2 + .6) * (r - .104) / .13; hat.append(tube(np.stack([np.sin(a) * r, y, np.cos(a) * r * 1.06 - .012], 1), np.tile([.0062, .0034], (56, 1)), 5, ref=(np.stack([np.sin(a), 0 * a, np.cos(a)], 1)), closed=True, stuff=WOOD, col=hexc('d0a85a') * (.90 + .13 * (i % 2))))
    for i in range(13): f = i / 12; r = .108 * np.cos(f * 1.38) ** .62 + .004; a = np.arange(40) / 40 * TAU; hat.append(tube(np.stack([np.sin(a) * r, np.full(40, .172 + .090 * np.sin(f * PI / 2)), np.cos(a) * r * 1.06 - .012], 1), np.tile([.0048, .0060], (40, 1)), 5, ref=np.stack([np.sin(a), 0 * a, np.cos(a)], 1), closed=True, stuff=WOOD, col=hexc('d0a85a') * (.90 + .13 * (i % 2))))
    a = np.arange(40) / 40 * TAU; hat.append(tube(np.stack([np.sin(a) * .113, np.full(40, .186), np.cos(a) * .120 - .012], 1), np.tile([.003, .012], (40, 1)), 7, ref=np.stack([np.sin(a), 0 * a, np.cos(a)], 1), closed=True, stuff=CLOTH, slot=4)); h.onhead(join(hat).map(rot((1, 0, 0), -.10), (0, -.004, 0)))
    h.trousers(col='ffffff', low=.24, loose=.010, slot=1); h.boots(.30, '54391f', straps=1, buckle=IRON, grow=.018); sh = h.shirt(.011, .64, .018, .90, col='ffffff', amp=1.25, slot=2); v = h.shirt(.021, 0, 0, .945, col='ffffff', arms=False, open_neck=1.42, hole=.170, amp=.7, slot=3); h.skirt(up(.99), up(.76), .045, 5, .008, 'ffffff', grow=.022, a0=.20, a1=TAU - .20, slot=3, trim='b9ab90', trimw=.10); b, p, n = h.band(v, up(1.00), .042, .006, '3a2719', ['hips', 'spine'], lift=.007); h.buckle(p[0], n[0], .021, IRON, 'hips'); h.pouch(p[9], n[9], (.07, .08, .045), '6b4a2e')
    nk = np.arange(40) / 40 * TAU; P = np.stack([np.sin(nk) * .080, up(1.455) / k - .020 * np.cos(nk), -.012 + np.cos(nk) * .080], 1) * k; M.add(tube(P, np.tile([.013, .020], (40, 1)) * k, 10, closed=True, ref=P - P.mean(0), stuff=CLOTH, slot=4, shape=lambda b: 1 + .12 * np.sin(4 * b)), ['chest', 'neck'], eps=.03)
    ar = Clay(np.minimum(J['fore'], J['hand']) - .09, np.maximum(J['fore'], J['hand']) + .09, .005); z = k * h.limb; ar.cone(J['fore'], J['hand'], .042 * z, .029 * z, 0); ar.ball(J['fore'] + h.d2 * .06, A(.043, .055, .043) * z, .03); M.add(ar.part(800, stuff=SKIN, col=hexc(SK)), ['foreL', 'handL'], mirror=True); h.hands(skin=SK)
    hoe = join([tube([[0, -1.02, 0], [0, 0, 0], [0, .60, 0]], [.0155, .0150, .0165], 10, n=12, stuff=WOOD, col=hexc('8f6d42')), tube(curve([[0, .57, 0], [0, .60, .03], [0, .585, .10]], 8), .010, 7, stuff=METAL, col=IRON), slab([(-.040, -.02), (-.075, -.165), (.075, -.165), (.040, -.02)], .010, .004, (0, .585, .105), rot((1, 0, 0), -.30), stuff=METAL, col=STEEL * .65)]); h.held(hoe); folk_pal(h, ('5a5140', 'c9b48a', '6b4a30', 'a5402c')); m = Mover(h, .05, dict(shift=-.02, hipr=-.03)); C = hop(h, dict(cuoi=.2, nheo=.25)); arms = held_arms(m, at=(-.32, 1.10, .22), shaft=(.03, 1, .02)); common(m, C, arms, None, wspeed=1.2)
    T_ = [0, .32, .50, .58, 1]; W0 = (.15, -.1, 0, 0, -.05, 0, .05, 0, .1, 0, .05, .18, 0, 0, .06, -.18, 0, .3); act(m, C, 'work', 1.9, T_, [W0, (-.08, -.2, 0, 0, -.01, -.02, 0, 0, 0, .1, .05, .18, 0, 0, .06, -.18, 0, .25), (.62, .05, 0, 0, -.12, -.02, .30, 0, .05, 0, .05, .18, 0, 0, .06, -.18, 0, .4), (.58, .05, 0, 0, -.11, -.02, .28, 0, .05, 0, .05, .18, 0, 0, .06, -.18, 0, .4), W0], lambda p, t: (m.grip(p, 'R', kf(t, T_, [(-.12, 1.06, .40), (-.10, 1.55, .20), (-.05, .84, .62), (-.05, .84, .56), (-.12, 1.06, .40)]), kf(t, T_, [(.10, .35, .93), (.05, .85, -.35), (.02, -.45, .9), (.02, -.42, .9), (.10, .35, .93)]), (0, -1, .01), elbow=(-.8, -.4, -.4)), m.grip(p, 'L', p.glob('itemR')[1] / k - p.glob('itemR')[0] @ A(0, 0, .34), p.glob('itemR')[0] @ A(0, 0, 1), own=False, elbow=(.8, -.4, -.4))), marks=dict(strike=.95), loop=True); h.finish(OUT + '/dan_1.bin', C)


@person
def dan_2():
    """An old grandmother: red shawl, a cane."""
    h = Human(1.54, fem=.9, headk=1.16, wide=1.04, belly=.42, limb=.90, bust=.7, seed=151); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'd19a78'
    h.head(dict(jaw=.98, chin=1.0, brow=.7, nose=1.2, nosew=1.12, cheek=1.2, age=1.0, fem=.6, fat=.42, eye=1.02, open=.78, iris='5a4a38', haircol='d6d2ca', browcol='bdb8b0', lips='a0605a', smile=1.5, blush='cc6655', ruddy=1.6), SK)
    longhair(h, 'b9b5ae', 'e6e2da', .0, .02, 180, .0056, chains=False, seed=8, face=.9, high=.176)
    c = Clay((-.07, .10, -.21), (.07, .25, -.07), .004); c.ball((0, .172, -.128), (.042, .040, .036), 0); c.bend(lambda p: .003 * np.sin(np.arctan2(p[:, 1] - .172, p[:, 0]) * 3 + np.hypot(p[:, 0], p[:, 1] - .172) * 300), .010); h.onhead(c.part(900, stuff=HAIR, col=hexc('c9c5bd'))); h.onhead(tube([[-.065, .190, -.128], [.065, .160, -.136]], [.003, .0025], 6, stuff=WOOD, col=hexc('5a3522')))
    dress = h.shirt(.012, .97, .016, .92, col='ffffff', amp=1.1, slot=2); h.skirt(up(1.03), up(.055), .185, 10, .020, 'ffffff', grow=.018, rows=26, cols=94, trim='b8ac98', trimw=.03, slot=2); h.skirt(up(1.045), up(.28), .180, 5, .010, 'ffffff', grow=.044, a0=-.8, a1=.8, cols=34, rows=20, slot=1); h.band(dress, up(1.045), .030, .007, 'ffffff', ['hips', 'spine'], lift=.016, stuff=CLOTH, slot=1); h.boots(.14, '4a3222', straps=0, grow=.008)
    G, W, T, U = h.cape(up(1.468), up(.84), 5.0, .095, 'ffffff', 11, .018, inner='a89a92', lift=.032, segs=3, slot=3, bottom=lambda u: -.13 * np.cos(u) * k, stiff=.9); g = np.random.default_rng(4); n = G.shape[1]; i = np.repeat(np.arange(n), 4); rt = G[-1][i] + g.normal(size=(len(i), 3)) * .003; fr_ = locks(rt, np.tile(A(0, -1, 0), (len(i), 1)), .055, .0030, .8, 4, 4, seed=3, col=(1, 1, 1), stuff=CLOTH, vary=.1); fr_.slot[:] = 4; M.add(fr_, w=W(np.ones(len(fr_.v)), np.repeat(np.repeat(U[0], 4), len(fr_.v) // len(i)))); cc = np.linspace(.02, .98, 120); P, N = h.on_sheet(G, .86 + .035 * np.sign(np.sin(cc * 120)) * np.abs(np.sin(cc * 120)) ** .5, cc, .004); M.add(tube(P, np.tile([.002, .004], (120, 1)), 5, ref=N, stuff=CLOTH, slot=4), w=W(np.r_[np.repeat(np.full(120, .86), 6), np.full(14, .86)], np.r_[np.repeat((cc - .5) * 5.0, 6), np.full(7, -2.4), np.full(7, 2.4)]))
    q = dress.hit(A(0, up(1.40), .4)[None], A(0, 0, -1), .034)[0]; M.add(lathe([(0, .010), (.012, .008), (.020, .003), (.022, 0)], 16, stuff=WOOD, col=hexc('7a4a2a')).map(rot((1, 0, 0), PI / 2 - .3), q), 'chest'); h.hands(skin=SK)
    st = join([staff(.76, .64, '7a5533', .0125, seed=12, crook=0., knob=False), tube(curve([[0, .10, 0], [0, .135, .012], [0, .150, .055], [0, .135, .100]], 14), spread([.0125, .014, .0135, .010], 14), 9, stuff=WOOD, col=hexc('7a5533'))]) ; h.held(st.map(None, (0, -.09, 0))); folk_pal(h, ('d9cfb8', '4e4a5a', '9a2b28', 'd9a84a')); m = Mover(h, .34, dict(hipz=-.03)); C = hop(h, dict(cuoi=.25, nheo=.3, lo=.1)); arms = held_arms(m, at=(-.21, .84, .37), shaft=(.07, 1.09, .20), talk=True); common(m, C, arms, None, dict(stride=.32, lift=.035, lean=.02), wspeed=.65, secs=4.8); h.finish(OUT + '/dan_2.bin', C)


def run_all(run, a):
    """Every name in its own process; tells which failed."""
    import multiprocessing as mp, traceback
    if len(a) == 1: return run[a[0]]()
    with mp.get_context('fork').Pool(4) as P:
        bad = []
        for n, r in [(n, P.apply_async(run[n])) for n in a]:
            try: r.get()
            except Exception as e: tb = traceback.extract_tb(e.__cause__.__traceback__ if e.__cause__ else e.__traceback__); bad.append(n); print('FAILED', n, type(e).__name__, e, '|', [l for l in str(e.__cause__).splitlines() if 'File' in l and 'nan/' in l][-3:])
    if bad: sys.exit('failed: ' + ' '.join(bad))


if __name__ == '__main__': run_all(RUN, sys.argv[1:] or list(RUN))
