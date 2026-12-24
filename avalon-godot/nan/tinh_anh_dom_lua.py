"""Lò Ba Đầu Lâu: giỏ lửa sắt méo treo giữa trời, ba sọ khác loài chồng trong than hồng: người đội mũ lửa, dê sừng cong, hươu con. Dưới giỏ rủ ba dây xích có móc, một dây còn treo ấm. Tay lửa cầm kẹp than."""
from tinh_anh import *
from beasts import _orb
from beasts_men import FLAME
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)


def beast_skull(kind):
    """Sọ thú: trả về (sọ, hàm), mũi về +z, gáy ở -z; cỡ như sọ người."""
    g = kind == 'de'; L = .235 if g else .185; c = Clay((-.13, -.06, -.16), (.13, .22, .30), .0050); c.ball((0, .100, -.045), (.072, .068, .085), 0); c.cone((0, .085, .03), (0, .035, L), .056 if g else .052, .026 if g else .022, .03); c.ball((.054, .108, .012), (.024, .024, .028), .012, sym=True); c.ball((.066, .104, .026), (.019, .019, .024), .006, '-', turn=rot(Y, .9), sym=True); c.cone((0, .062, L + .012), (0, .070, L - .05), .013, .009, .006, '-', flat=(1.3, 1., 1)); c.path([(.050, .078, .03), (.060, .082, -.01), (.058, .090, -.06)], [.010, .009, .008], .010, sym=True); q = c.part(2300, stuff=BONE, slot=6, col=(1., .97, .92) if g else (.92, .95, 1.)); d = np.minimum(np.linalg.norm(q.v - A(.062, .104, .022), axis=1), np.linalg.norm(q.v - A(-.062, .104, .022), axis=1)); q.col = q.col * ((.16 + .84 * smooth(.018, .032, d)) * (.70 + .5 * fbm(q.v, 16.)))[:, None]
    j = Clay((-.11, -.08, -.12), (.11, .12, .28), .0050); u = curve([(-.056, .070, -.050), (-.050, .020, -.020), (-.030, .000, .09), (0, -.004, L - .015), (.030, .000, .09), (.050, .020, -.020), (.056, .070, -.050)], 24); j.path(u, [.0125] * 24, .008); jp = j.part(1000, stuff=BONE, slot=6, col=(.86, .83, .78)); hd = [q]; jw = [jp]; m = dict(stuff=BONE, slot=6, col=(1.05, 1., .92))
    for s in (1, -1):
        for i in range(5): z = .055 + i * .026; hd.append(box((s * (.034 - i * .0035), .036 - z * .10, z), (.012, .026, .018), None, .003, **m)); jw.append(box((s * (.032 - i * .003), .020 - z * .04, z), (.011, .022, .016), None, .003, **m))
        if g: hd.append(horn([(s * .036, .150, -.050), (s * .070, .235, -.085), (s * .125, .270, -.185), (s * .175, .215, -.285), (s * .190, .120, -.300), (s * .185, .060, -.240)], .034, 26, 9, ribs=.10, col=(.50, .42, .34)))
        else: st = curve([(s * .034, .150, -.040), (s * .060, .225, -.060), (s * .105, .285, -.050), (s * .120, .365, -.010)], 12); hd += [tube(st, np.linspace(.0135, .0045, 12), 7, stuff=BONE, slot=6, col=(.62, .52, .42))] + [horn([st[i], st[i] + A(s * d_[0], d_[1], d_[2])], r_, 7, 6, col=(.66, .56, .46)) for i, d_, r_ in ((4, (-.012, .070, .050), .0095), (8, (.060, .050, -.020), .0080))]
        hd.append(deep_eye((s * .064, .105, .026), (s * .85, .10, .55), .0190, .07, 1.35)); hd.append(orb_((s * .068, .106, .030), .0165, 9, stuff=GLOW, slot=5, glow=1.4))
    return join(hd), join(jw)


@ta
def dom_lua():
    y0 = 1.42; s1 = 1.95; h = Human(1.70, headk=1.75, seed=191, full=False, limb=.8); sk = h.sk = Skel(); M = h.M = Model(sk); g = np.random.default_rng(29); c0 = A(0, y0, 0); m3 = dict(stuff=METAL, slot=3); up1 = lambda t: 1 + np.clip(t, 0, .99); fl = dict(stuff=FLAME, slot=5)
    sk.add('root', None, (0, 0, 0)); sk.add('hips', 'root', c0 + A(0, -.20, 0), c0, .30); sk.add('chest', 'hips', c0 + A(0, -.12, 0), c0 + A(0, .10, 0), .36); base = c0 + A(0, .36, -.01); sk.add('head', 'chest', base, base + A(0, .24, 0) * s1, .15 * s1); sk.add('jaw', 'head', base + A(0, .062, .012) * s1)
    SK = {'de': (c0 + A(.265, -.02, .13), .86, -.12, 1.60), 'nai': (c0 + A(-.245, .0, .14), -.80, .08, 1.60)}; HR = {}
    for n, (o, yw, rl, sc) in SK.items(): R = rot(Y, yw) @ rot(Z, rl) @ rot(X, .06); HR[n] = R; sk.add('so_' + n, 'chest', o, o + R @ Z * .3, .12); sk.add('ham_' + n, 'so_' + n, o + R @ A(0, .060, -.045) * sc)
    SO = [c0 + A(.012 * np.sin(i * 1.7), .085 + .088 * i, -.055 + .012 * i) for i in range(4)]; [sk.add('song%d' % i, 'chest' if i == 0 else 'song%d' % (i - 1), SO[i], SO[i] + A(0, .08, 0), .03) for i in range(4)]
    # xương lửa: năm lưỡi trên đầu, hai bên sườn giỏ; không gắn lò xo nên lúc chết xẹp được
    TOP = [('lua%d' % i, base + A(x, .36, z)) for i, (x, z) in enumerate(((0, -.06), (.13, -.04), (-.13, -.04), (.07, -.16), (-.07, -.16)))]; FL = {}
    for n, q in TOP: FL[n] = [sk.add('%s_%d' % (n, j), 'head' if j == 0 else '%s_%d' % (n, j - 1), q + A((q[0]) * .5, .185, -.05) * j) for j in range(4)]
    for S, s in (('L', 1), ('R', -1)): sk.add('arm' + S, 'chest', c0 + A(s * .44, -.02, .10), c0 + A(s * .60, -.06, .30), .07); sk.add('hand' + S, 'arm' + S, c0 + A(s * .62, -.06, .32), c0 + A(s * .62, -.06, .48), .07)
    NG = {}
    for S, s in (('L', 1), ('R', -1)):      # năm ngón tay xương, mỗi ngón hai đốt
        hp = sk.at('hand' + S); cl = .05 if S == 'R' else 0
        for j in range(5): z = (j - 1.5) * .036; dd = unit(A(s * -.12, z * 4 + .10, 1)) if j < 4 else unit(A(-s * .85, .35, .55)); a, b, e = (hp + A(0, z, .02), hp + A(-s * cl * .4, z * 1.5, .02) + dd * .085, hp + A(-s * cl * 1.6, z * 1.6 - .03, .015) + dd * (.165 - cl)) if j < 4 else (hp + A(-s * .02, .01, .01), hp + dd * .075, hp + dd * .115 + A(0, -.01, .035)); sk.add('ng%d%s' % (j, S), 'hand' + S, a, b, .015); sk.add('ng%db%s' % (j, S), 'ng%d%s' % (j, S), b, e, .012); NG[j, S] = (a, b, e)
    flows(sk, 'chest', [c0 + A(.22, .10, -.36), c0 + A(0, .12, -.40), c0 + A(-.22, .10, -.36)], (0, -.15, -.05)); sk.add('orbit', 'root', tuple(c0))
    # ---- giỏ lửa sắt, méo như bị đập
    R_ = lambda y: np.interp(y, [-.46, -.40, -.20, .02, .10], [.10, .20, .345, .415, .455]); dent = lambda P: P + A(0, 1, 0) * (.030 * np.sin(np.arctan2(P[..., 0], P[..., 2]) * 2 + .7))[..., None] * smooth(-.45, .05, P[..., 1])[..., None] - P * A(1, 0, 1) * (.13 * np.exp(-((np.arctan2(P[..., 0], P[..., 2]) - 2.3) / .5) ** 2))[..., None]; q = []; rs = lambda: (np.ones(3) * g.uniform(.62, 1.0))
    ring = lambda y, r, w, n=40, dr=0.: tube(dent(np.stack([np.sin(a := np.arange(n) / n * TAU) * (R_(y) + dr), 0 * a + y, np.cos(a) * (R_(y) + dr)], 1)), np.tile([r, w], (n, 1)), 7, ref=np.stack([np.sin(a), 0 * a, np.cos(a)], 1), closed=True, col=rs(), edge=.25, **m3)
    q += [ring(.02, .012, .038), ring(-.20, .011, .028), ring(-.40, .012, .030, 28)]
    for i in range(14):
        a = i / 14 * TAU + .1; ys = np.linspace(-.44, .06, 12); P = np.stack([np.sin(a) * (R_(ys) + .016), ys, np.cos(a) * (R_(ys) + .016)], 1); o = A(np.sin(a), 0, np.cos(a)); L = g.uniform(.12, .22) if i % 3 else .06; P = np.concatenate([P, P[-1] + np.stack([o * .05 + A(0, L * .5, 0), o * (.11 if i % 2 else .02) + A(0, L, 0)])]); q.append(tube(dent(P), np.r_[np.full(12, .0145), .013, .003], 6, col=rs(), edge=.3, **m3)); q += [orb_(dent(A(np.sin(a), 0, np.cos(a)) * (R_(y) + .030) + A(0, y, 0)), .014, 6, col=(1.05,) * 3, **m3) for y in (.02, -.20)]
    q += [lathe([(0, -.56), (.035, -.54), (.060, -.49), (.13, -.455), (.20, -.42), (.18, -.415), (0, -.43)], 14, col=(.7,) * 3, **m3)]; M.add(join(q).map(None, c0), 'chest', soft=0)
    # than: cục đen nằm, cục hồng xen giữa
    bed = [_orb((0, -.16, 0), 1., 16, (.33, .20, .33), stuff=GLOW, slot=5, glow=.55)]
    for i in range(112): a, r, y = g.uniform(0, TAU), .34 * np.sqrt(g.uniform(.05, 1)), 0; y = g.uniform(-.34, .035); r = min(r, R_(y) - .055) if y > -.05 else R_(y) - .045; hot = g.random() < .30; e = _orb((np.sin(a) * r, y, np.cos(a) * r), g.uniform(.040, .072), 6, tuple(g.uniform(.7, 1.2, 3)), **(dict(stuff=GLOW, slot=5, glow=1.0) if hot else dict(stuff=STONE, slot=0, col=hexc('1c1614') * g.uniform(.8, 1.6)))); bed.append(e.map(rot(Y, a)) if False else e)
    M.add(join(bed).map(None, c0), 'chest', soft=0)
    # ---- ba sọ
    h.J['head'] = base; h.hk = s1; skull(h, tris=4600); [h.onhead(deep_eye((s * .0325, .121, .074), (s * .05, 0, 1), .0245, .11, 1.35)) or h.onhead(orb_((s * .0325, .121, .084), .0190, 10, stuff=GLOW, slot=5, glow=1.4)) for s in (1, -1)]
    h.onhead(tube(np.stack([(np.sin(a := np.arange(26) / 26 * TAU)) * .087, .190 + .006 * np.sin(a * 3), np.cos(a) * .106 - .024], 1), np.tile([.006, .018], (26, 1)), 6, ref=np.stack([np.sin(a), 0 * a, np.cos(a)], 1), closed=True, col=(.8,) * 3, **m3)); [h.onhead(horn([(np.sin(a) * .089, .200, np.cos(a) * .108 - .024), (np.sin(a) * .100, .250 + .02 * (i % 2), np.cos(a) * .120 - .026)], .010, 7, 5, slot=3, stuff=METAL)) for i, a in enumerate(np.linspace(-2.2, 2.2, 9))]
    for n, (o, yw, rl, sc) in SK.items(): a, b = beast_skull(n); M.add(a.map(HR[n], o, sc), 'so_' + n, soft=0); M.add(b.map(HR[n], o, sc), 'ham_' + n, soft=0)
    for i, o in enumerate(SO):      # cột sống cháy đen nhô khỏi than, đỡ cái sọ người
        b_ = dict(stuff=BONE, slot=6, col=np.array([.62, .50, .40]) * (.62 + .13 * i)); sc = 1.15 - .10 * i; q = [lathe([(0, -.036), (.040, -.034), (.030, -.012), (.029, .012), (.041, .032), (0, .036)], 14, **b_), horn([(0, .010, -.025), (0, .006, -.075), (0, -.030, -.120)], .017, 9, 7, col=b_['col'])] + [horn([(s_ * .025, .006, -.010), (s_ * .070, .018, -.022), (s_ * .105, .004, -.040)], .014, 9, 7, col=b_['col']) for s_ in (1, -1)] + [_orb((0, .044, 0), 1., 9, (.030, .012, .030), stuff=GLOW, slot=5, glow=.8)]; M.add(join(q).map(rot(Y, .15 * np.sin(i * 2.)) * sc, o), 'song%d' % i, soft=0)
    # ---- mũ lửa cao trên đầu và lửa liếm quanh giỏ
    n = 78; a = g.uniform(0, TAU, n); rr = np.sqrt(g.uniform(.05, 1, n)); hd = base + A(0, .205, -.03) * s1; r0 = hd + np.stack([np.sin(a) * rr * .145, g.uniform(-.03, .03, n) - .05 * rr, np.cos(a) * rr * .165], 1); d = np.stack([np.sin(a) * .55 * rr, 1. + 0 * a, np.cos(a) * .40 * rr - .22], 1); L = g.uniform(.34, .86, n) * (1.15 - .5 * rr); f = locks(r0, d, L, .066, .75, 10, 7, (0, 1, -.15), .55, .45, 5, vary=.12, norm=unit(d + A(0, -.5, 0)), **fl); f.glow = up1(np.tile(np.repeat(np.linspace(0, 1, 11), 8), n) ** 1.1)
    def fw(p, names, y_, H, bone):
        D = np.stack([np.linalg.norm((p.v - FLB[nm]) * A(1, .12, 1), axis=1) for nm in names]); k = 1 / (D + .03) ** 3; k /= k.sum(0); return sum(along(sk, p, FL[nm], np.clip((p.v[:, 1] - y_) / H, 0, 1), bone) * k[i][:, None] for i, nm in enumerate(names))
    FLB = dict(TOP); M.add(f, w=fw(f, [x[0] for x in TOP], hd[1] - .02, .80, 'head'))
    sd = []
    for i in range(6): a = (i + .5) / 6 * TAU; o = c0 + A(np.sin(a) * .36, -.02, np.cos(a) * .36); nm = 'suon%d' % i; FLB[nm] = o; FL[nm] = [sk.add('%s_%d' % (nm, j), 'chest' if j == 0 else '%s_%d' % (nm, j - 1), o + A(np.sin(a) * .03, .13, np.cos(a) * .03) * j) for j in range(3)]; sd.append(nm)
    pad(sk, M); n = 84; a = g.uniform(0, TAU, n); front = np.exp(-(((a + PI) % TAU - PI) / .9) ** 2); r0 = c0 + np.stack([np.sin(a) * .37, g.uniform(-.10, .02, n), np.cos(a) * .37], 1); d = np.stack([np.sin(a) * .35, 1. + 0 * a, np.cos(a) * .35], 1); f = locks(r0, d, g.uniform(.24, .52, n) * (1 - .80 * front), .056, .75, 8, 7, (0, 1, 0), .6, .45, 6, vary=.12, norm=np.stack([np.sin(a), 0 * a, np.cos(a)], 1), **fl); f.glow = up1(np.tile(np.repeat(np.linspace(0, 1, 9), 8), n) ** 1.1); M.add(f, w=fw(f, sd, c0[1] - .02, .46, 'chest'))
    # tro và lửa rỉ dưới đáy giỏ
    du = [sk.add('duoi%d' % j, 'hips' if j == 0 else 'duoi%d' % (j - 1), c0 + A(0, -.48 - .15 * j, -.05 * j)) for j in range(4)]; pad(sk, M); n = 26; r0 = c0 + np.stack([g.normal(size=n) * .06, g.uniform(-.50, -.42, n), g.normal(size=n) * .06], 1); f = locks(r0, A(0, -1, -.15) + g.normal(size=(n, 3)) * .22, g.uniform(.28, .62, n), .042, .75, 8, 6, (0, -.4, -1), .3, .5, 7, vary=.12, **fl); f.glow = up1(np.tile(np.repeat(np.linspace(0, 1, 9), 7), n) ** .9); M.add(f, w=along(sk, f, du, np.clip((c0[1] - .46 - f.v[:, 1]) / .5, 0, 1), 'hips'))
    # ---- ba dây xích có móc, một dây treo ấm sắt
    hook = lambda: tube(curve([(0, 0, 0), (0, -.05, 0), (.035, -.11, 0), (.0, -.155, 0), (-.05, -.12, 0), (-.055, -.07, 0)], 16), np.linspace(.015, .005, 16), 7, edge=.3, **m3)
    pot = join([tube([A(np.cos(a) * .105, -.13 + np.sin(a) * .13, 0) for a in np.linspace(0, PI, 13)], .010, 6, **m3), lathe([(0, -.36), (.09, -.36), (.145, -.31), (.155, -.24), (.125, -.165), (.085, -.145), (.0, -.120)], 16, col=(.55,) * 3, **m3), orb_((0, -.112, 0), .018, 7, **m3), tube(curve([(.13, -.27, 0), (.20, -.23, 0), (.225, -.16, 0)], 8), np.linspace(.030, .016, 8), 8, col=(.55,) * 3, **m3), lathe([(.157, -.262), (.163, -.250), (.157, -.238)], 16, stuff=CLOTH, slot=4)])
    for i, (a, dr, th, bb) in enumerate(((2.3, .42, hook(), .16), (-2.2, .30, pot, .30), (.35, .26, hook(), .16))): t0 = c0 + dent(A(np.sin(a) * R_(-.38), -.40, np.cos(a) * R_(-.38))); hang(sk, M, 'xich%d' % i, 'chest', t0, dr, th.map(rot(Y, a + 1.2)), 3, lambda P: links(P, .048, .0105), dict(stiff=.45, drag=.16, grav=2.6), bob=bb)
    # ---- hai bàn tay lửa; tay phải cầm kẹp than
    for S, s in (('L', 1), ('R', -1)):
        hp = sk.at('hand' + S); M.add(orb_(hp, .055, 12, stuff=GLOW, slot=5, glow=.7), 'hand' + S, soft=0)
        for j in range(5):      # đốt tay cháy sém: hai đầu phồng, giữa thắt, móng nhọn
            a, b, e = NG[j, S]; t = np.linspace(0, 1, 9); w = .0095 + .0065 * np.abs(2 * t - 1) ** 1.6; M.add(join([tube(np.stack([a + (b - a) * x for x in t]), w, 8, stuff=BONE, slot=6, col=(.78, .66, .54)), orb_(b, .0165, 8, stuff=BONE, slot=6, col=(.6, .48, .38))]), 'ng%d%s' % (j, S), soft=0); M.add(horn([b, (b + e) / 2 + A(0, .006, 0), e], .0135, 10, 8, slot=6, col=(.72, .58, .46)), 'ng%db%s' % (j, S), soft=0)
            tt = np.linspace(0, 1, 7); M.add(tube(np.stack([hp + (a - hp) * x + A(0, .012 * np.sin(PI * x), 0) - A(0, 0, .05) * (1 - x) for x in tt]), .010 + .004 * np.abs(2 * tt - 1), 7, stuff=BONE, slot=6, col=(.70, .58, .46)), 'hand' + S, soft=0)
        n = 16; r = hp + g.normal(size=(n, 3)) * .020; f = locks(r, A(-s * .10, .22, -1) + g.normal(size=(n, 3)) * .32, .36, .042, .8, 8, 6, (-s * .35, .2, -1), .5, .4, 11, **fl); f.glow = up1(np.tile(np.repeat(np.linspace(0, 1, 9), 7), n)); M.add(f, ['hand' + S, 'arm' + S], eps=.10)
    hp = sk.at('handR') + A(.030, -.01, .06); sk.add('kep', 'handR', hp); Rk = rot(X, .10); [sk.add(n_, 'kep', hp + Rk @ A(0, 0, .02), hp + Rk @ A(x_, 0, .64), .02) for n_, x_ in (('kepL', .03), ('kepR', -.03))]; pad(sk, M); t = np.linspace(0, 1, 14); jaw_ = lambda s: np.stack([s * (.034 * (1 - t) + .058 * np.sin(PI * np.clip((t - .25) / .75, 0, 1))), 0 * t, -.16 + .80 * t], 1); grip = lambda s: join([tube(jaw_(s), np.linspace(.016, .012, 14), 8, edge=.3, **m3), box((s * .012, 0, .655), (.018, .055, .05), None, .005, **m3), orb_((s * .034, 0, -.165), .024, 9, **m3)] + [box((s * .012, y_, .690), (.016, .012, .030), None, .003, col=(1.1,) * 3, **m3) for y_ in (-.018, 0, .018)] + [tube(np.stack([jaw_(s)[2] + A(np.cos(w), np.sin(w), 0) * .0185 + A(0, 0, .055 * w / (4 * TAU) - .05) for w in np.linspace(0, 4 * TAU, 34)]), .0055, 5, stuff=LEATHER, col=hexc('3a271b'))])
    for s, n_ in ((1, 'kepL'), (-1, 'kepR')): M.add(grip(s).map(Rk, hp), n_, soft=0)
    kep = join([tube([(-.05, .0, .02), (.05, .0, .02)], .014, 9, col=(1.1,) * 3, **m3), _orb((0, .0, .665), .062, 10, (1, .85, 1.1), stuff=GLOW, slot=5, glow=1.15), _orb((.012, .020, .672), .058, 8, (.8, .7, .9), stuff=STONE, col=hexc('1c1614'))] + [_orb(tuple(A(0, 0, .665) + .058 * unit(g.normal(size=3))), .016, 6, (1., .8, 1.1), stuff=STONE, col=hexc('241a16')) for _ in range(7)]); M.add(kep.map(Rk, hp), 'kep', soft=0)
    n = 12; f = locks(hp + rot(X, .10) @ A(0, .02, .665) + g.normal(size=(n, 3)) * .025, A(0, 1, -.25) + g.normal(size=(n, 3)) * .25, .24, .036, .8, 7, 6, (0, 1, -.4), .4, .4, 13, **fl); f.glow = up1(np.tile(np.repeat(np.linspace(0, 1, 8), 7), n)); M.add(f, 'kep', soft=0)
    for i in range(12): w = i / 12 * TAU; q = c0 + A(np.cos(w) * .74, .16 * np.sin(i * 2.3) + .1, np.sin(w) * .74); M.add(orb_(q, .014 + .010 * (i % 3), 7, stuff=GLOW, slot=5, glow=.9), 'orbit', soft=0)
    sk.meta = dict(speed=dict(walk=1.6, run=4.6), looks_at=False, lights=[dict(bone='head', off=[0, .5, .1], col='slot5', range=6.5, power=1.8)])

    # ================================================================ động tác
    C = Clips(sk); ALLF = list(FL)

    def pose(t, y=0., z=0., pitch=0., roll=0., spin=0., J=(.08, .06, .06), hd_=(0, 0), L=(0, 0, 0), R=(0, 0, 0), kp=(0, 0), fh=1., lean=0., n=1, side=(0, 0)):
        """J: ba hàm; L, R: tay rời chỗ (x là ra ngoài); kp: kẹp chúc và xoay; fh: lửa cao thấp; lean: lửa ngả ra sau; side: hai sọ thú (ngửa, xoay)."""
        p = Pose(sk); p.move('hips', .02 * wave(t, n, .2), y + .055 * wave(t, n), z); p.turn('hips', pitch, spin, roll + .035 * wave(t, n, .1)); p.turn('head', hd_[0] + .04 * wave(t, n, .3), hd_[1]); p.turn('jaw', J[0] + .04 * wave(t, 2 * n))
        for i, nm in enumerate(('de', 'nai')): p.R['so_' + nm] = HR[nm] @ eul(side[0] + .03 * wave(t, n, .2 + .4 * i), side[1] * (1 - 2 * i), 0) @ HR[nm].T; p.R['ham_' + nm] = HR[nm] @ eul(J[1 + i] + .035 * wave(t, 2 * n, .3 + .3 * i), 0, 0) @ HR[nm].T
        for S, s, q, o in (('L', 1, L, 0), ('R', -1, R, .3)): p.move('hand' + S, *(A(*q) * A(s, 1, 1) + A(.015 * wave(t, n, o), .035 * wave(t, n, o + .1), 0)))
        [p.turn('song%d' % i, .05 * wave(t, n, .3 - .06 * i) - .10 * hd_[0], .22 * hd_[1], .04 * wave(t, n, .1 - .06 * i)) for i in range(4)]
        p.turn('kep', kp[0], kp[1]); sn_ = .03 * wave(t, 2 * n, .15) + .10 * max(0, fh - 1); p.turn('kepL', 0, -sn_); p.turn('kepR', 0, sn_)
        for S, s, q in (('L', 1, L), ('R', -1, R)):      # tay trái cào và xoè theo lửa, tay phải nắm chặt kẹp
            op = .22 * wave(t, n, .1) + .9 * (fh - 1) if S == 'L' else -.25
            for j in range(5): a_ = (-.10 * op - .10 * np.sin(TAU * n * t - j * .7)) if S == 'L' else .10; p.turn('ng%d%s' % (j, S), -a_ * 0 - op * .45 + a_, -s * op * .12 * (j - 1.5)); p.turn('ng%db%s' % (j, S), -op * .55 + a_ * 1.4 + (.25 if S == 'R' else 0))
        for i, nm in enumerate(ALLF):
            for j, b in enumerate(FL[nm]):
                p.turn(b, -lean * .35 + .10 * wave(t, 2 * n, -.13 * j + i * .3), 0, .10 * wave(t, 3 * n if n == 1 else 2 * n, -.13 * j + i * .37))
                if j == 0: p.move(b, 0, -(.24 if nm[:3] == 'lua' else .20) * (1 - min(fh, 1)) ** 2, 0)
                if j: p.move(b, *(sk.off(b) * ((fh * (1 + .10 * wave(t, 3 * n if n == 1 else 2 * n, i * .29))) - 1)))
        [p.turn(b, .5 * lean + .10 * wave(t, n, -.12 * i), 0, .12 * wave(t, n, .2 - .12 * i)) for i, b in enumerate(du)]; [p.move(b, *(sk.off(b) * (min(fh, 1) - 1) if j else A(0, .16, 0) * (1 - min(fh, 1)) ** 2)) for j, b in enumerate(du)]; return p
    C.bake('idle', lambda t: pose(t), 3.0); C.bake('walk', lambda t: pose(t, 0, 0, .14, lean=.35), 2.0); C.bake('run', lambda t: pose(t, 0, 0, .38, J=(.25, .2, .2), L=(-.05, .02, -.15), R=(-.05, .02, -.12), lean=.95), 1.0)

    def seq(name, secs, T, rows, marks, extra=None):
        """rows: cao, tới, chúc, nghiêng, xoay, hàm người, hàm thú, đầu ngửa, đầu quay, tay trái ×3, tay phải ×3, kẹp ×2, lửa, ngả, sọ thú ngửa, xoay."""
        N_ = (0, 0, 0, 0, 0, .08, .06, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0); rows = [N_ if r is None else r for r in rows]; T = np.asarray(T, float) / secs

        def fn(t):
            v = kf(t, T, rows); p = pose(t, v[0], v[1], v[2], v[3], v[4], (v[5], v[6], v[6]), (v[7], v[8]), v[9:12], v[12:15], v[15:17], v[17], v[18], 1, (v[19], v[20]))
            if extra: extra(p, t * secs)
            return p
        C.bake(name, fn, secs, False, marks=marks)
    # attack1: gắp cục than, vung kẹp qua đầu rồi quật tới
    seq('attack1', 1.5, [0, .30, .56, .72, .90, 1.5], [None, (-.05, -.05, .05, .08, .20, .1, .06, .1, .1, .05, .05, .05, -.10, -.05, -.10, .2, 0, .9, 0, 0, 0), (.05, -.16, -.16, .12, .42, .12, .1, -.12, -.2, .06, .12, .12, .05, .52, -.34, -1.75, .1, 1.1, -.3, -.1, 0), (-.03, .22, .26, -.12, -.40, .60, .30, .0, .2, .08, -.02, -.14, -.16, .10, .42, .65, .1, 1.3, .8, .05, 0), (-.05, .22, .24, -.12, -.44, .45, .25, 0, .2, .08, -.02, -.14, -.18, -.02, .38, .85, .1, 1.2, .5, .05, 0), None], dict(strike=.72))
    # attack2: thu lửa vào, rồi xoay cả giỏ quét một vòng
    seq('attack2', 1.6, [0, .45, .56, .76, 1.0, 1.6], [None, (-.14, -.04, .12, 0, -.55, .02, .02, .15, 0, -.16, -.05, .05, -.16, -.05, .05, .1, .3, .45, 0, .1, 0), (-.15, -.04, .12, 0, -.62, .02, .02, .15, 0, -.17, -.05, .05, -.17, -.05, .05, .1, .3, .42, 0, .1, 0), (.10, .12, .10, .10, 3.6, .55, .50, -.1, 0, .24, .06, .05, .24, .06, .05, .15, -.5, 1.45, .2, -.1, .1), (.06, .10, .06, .05, 5.9, .4, .35, -.05, 0, .20, .04, .03, .20, .04, .03, .15, -.4, 1.25, .1, -.05, .1), (0, 0, 0, 0, TAU, .08, .06, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0)], dict(strike=.76))
    # howl: lửa rút xuống, ba hàm cùng há, giỏ xoay tít, lửa phụt cao
    def shiver(p, s): e = .035 * pulse(s, .95, 1.05, 1.6, 1.9); p.move('hips', e * np.sin(s * 47), e * .6 * np.sin(s * 61), 0)
    seq('howl', 2.6, [0, .50, .85, 1.05, 1.55, 1.95, 2.6], [None, (-.18, 0, .10, 0, -.25, .02, .02, .20, 0, -.14, -.12, 0, -.14, -.12, 0, .3, .2, .42, 0, .15, 0), (-.22, 0, .12, 0, -.40, .0, .0, .26, 0, -.18, -.16, .02, -.18, -.16, .02, .3, .2, .30, 0, .2, 0), (.22, 0, -.10, 0, 1.9, .85, .75, -.38, 0, .22, .36, .05, .22, .36, .0, -1.1, -.2, 1.75, 0, -.35, .12), (.20, 0, -.08, 0, 2 * TAU - 1.6, .75, .68, -.34, 0, .24, .34, .05, .24, .34, .0, -1.1, -.2, 1.6, 0, -.30, .12), (.06, 0, 0, 0, 2 * TAU - .15, .3, .25, -.1, 0, .08, .1, 0, .08, .1, 0, -.4, 0, 1.15, 0, -.1, .05), (0, 0, 0, 0, 2 * TAU, .08, .06, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0)], dict(strike=1.05), shiver)
    C.bake('hit', lambda t: (lambda e: pose(t, .02 * e, -.20 * e, -.32 * e, .20 * e, .25 * e, (.5 * e + .08, .35 * e + .06, .35 * e + .06), (-.2 * e, .2 * e), (.06 * e, .12 * e, -.05 * e), (.06 * e, .10 * e, -.05 * e), (-.3 * e, 0), 1 - .35 * e, .3 * e))(pulse(t, 0, .2, .4, 1)), .55, False)

    def die(t):
        """Lửa phụt một cái rồi tắt dần; giỏ rơi đánh xoảng, đổ nghiêng; ba cái sọ lăn ra ba phía; kẹp than rơi cạnh."""
        s = t * 2.2; a = pulse(s, 0, .16, .30, .55); f = np.clip((s - .26) / .44, 0, 1) ** 2; b = np.sin(PI * np.clip((s - .70) / .22, 0, 1)); tip = smooth(.78, 1.12, s) ** 1.3; b2 = np.sin(PI * np.clip((s - 1.12) / .18, 0, 1)); fh = float(kf(s, [0, .14, .70, 1.5, 2.2], [(1.,), (1.45,), (.70,), (.10,), (.04,)])[0])
        p = pose(t * .5, 0, 0, 0, J=(.5 * a, .4 * a, .4 * a), fh=fh, hd_=(-.3 * a, 0)); G = rot(Y, .5 * smooth(.3, 1.2, s)) @ rot(Z, -1.32 * tip + .10 * b2 + .12 * a) @ rot(X, .10 * tip); hb = (.565 - .20) * (1 - tip) + .425 * tip; o0 = A(0, y0 - .20 + .10 * a, 0); o1 = A(.30 * tip, hb + .10 * b * (1 - tip) + .04 * b2, 0); o = o0 * (1 - f) + o1 * f; p.R['hips'] = G; p.t['hips'] = o - sk.off('hips')
        p.move('orbit', 0, -(y0 + .38) * smooth(.30, 1.30, s), 0)      # tàn lửa rụng xuống đất rồi tắt
        # sọ lăn: chạm đất ở bán kính chừng 15 đến 19 phân
        for bn, go, rest_, R1, t0 in (('head', A(1.12, 0, .42), .30, rot(Y, .5) @ rot(Z, -1.35) @ rot(X, .25), .86), ('so_de', A(.72, 0, .98), .10, rot(Y, .95) @ rot(X, .10), .80), ('so_nai', A(.10, 0, 1.02), .10, rot(Y, -.35) @ rot(Z, .15) @ rot(X, .10), .92)):
            R0, q0 = p.glob(bn); u = np.clip((s - t0) / .40, 0, 1); r = 1 - (1 - np.clip((s - t0) / .95, 0, 1)) ** 2.2; go = go + A(0, rest_, 0); q = q0 * (1 - r) + go * r; q[1] = q0[1] * (1 - u ** 2) + go[1] * u ** 2 + .10 * np.sin(PI * np.clip((s - t0 - .40) / .22, 0, 1)) + .06 * np.sin(PI * r) * (u >= 1); place(p, bn, blend(R0, R1 @ (HR[bn[3:]].T @ np.eye(3) if False else np.eye(3)), smooth(0, 1, r)), q)
        p.turn('jaw', .30 * tip); [p.R.__setitem__('ham_' + nm, HR[nm] @ eul(.22 * tip, 0, 0) @ HR[nm].T) for nm in ('de', 'nai')]
        for S, sd_, go, R1 in (('L', 1, A(.55, .15, -.62), rot(X, .1)), ('R', -1, A(-.62, .12, .28), rot(Y, .5) @ rot(X, .02))):
            for bn in ('arm' + S, 'hand' + S):
                R0, q0 = p.glob(bn); u = np.clip((s - .34) / .46, 0, 1); q = q0 * (1 - u) + (go - (A(sd_ * .12, 0, .2) if bn[0] == 'a' else 0)) * u; q[1] = q0[1] * (1 - u ** 2) + go[1] * u ** 2 + .05 * np.sin(PI * np.clip((s - .80) / .2, 0, 1)); place(p, bn, blend(R0, R1, u), q)
        R0, q0 = p.glob('kep'); w = smooth(.40, .80, s); q = q0.copy(); q[1] = max(q[1] * (1 - w) + .035 * w, .03); place(p, 'kep', blend(R0, rot(Y, .5) @ rot(X, -.10), w), q); return p
    C.bake('die', die, 2.2, False)
    fit = Fit(sk, (base + A(0, .235, -.01) * s1, Y, Z, .082 * s1, .100 * s1, 'head'), [(c0 + A(0, .02, -.43), unit(A(0, .5, -1)), 'chest', 1.1), (c0 + A(.20, .0, -.38), unit(A(.4, .4, -1)), 'chest', 1.), (c0 + A(-.20, .0, -.38), unit(A(-.4, .4, -1)), 'chest', 1.)], [(c0 + A(q * .44, .02, -.05), unit(A(q, .55, -.2)), 'chest', 1.15) for q in (1, -1)], [('arm' + S, c0 + A(q * .46, -.03, .12), c0 + A(q * .60, -.06, .30), .030) for S, q in (('L', 1), ('R', -1))], (c0 + A(0, -.10, 0), unit(A(0, 1, .05)), .400, .400, 'chest'), [(base + A(q * .022, .045, .085) * s1, 'jaw', 1.) for q in (1, -1)], (c0 + A(0, .1, 0), .80, .78, 'chest'), 1.35)
    done('dom_lua', sk, M, C, fit, dict(main='4a3a34', second='4a3026', metal='5c5450', cloth='6a2a1a', glow='ff8a2a', pale='e8dcc0'), 2.8, dict(walk=1.6, run=4.6), sheer=True)
