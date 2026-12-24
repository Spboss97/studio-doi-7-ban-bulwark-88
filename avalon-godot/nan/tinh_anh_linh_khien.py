"""Gã Vác Cổng Làng: đầu đàn lính khiên. Cả cánh cổng gỗ của một ngôi làng làm khiên, chày giã gạo bọc sắt làm chùy, lưng gù quấn xích."""
from tinh_anh import *
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
HH, WW = 1.05, .74      # nửa cao, nửa rộng của cánh cổng (mét)


def board(x0, x1, y0, y1, seed, top=0., low=0., z=0., thick=.050, **kw):
    """Một tấm ván đứng; top, low: đầu trên, đầu dưới gãy răng cưa sâu bao nhiêu."""
    g = np.random.default_rng(seed); n = 7; u = np.linspace(0, 1, n); xs = x0 + (x1 - x0) * u; T = y1 - top * g.random(n) ** .7; B = y0 + low * g.random(n) ** .7; P = np.concatenate([np.stack([xs, B], 1), [[x1 + g.uniform(-.004, .003), (y0 + y1) / 2]], np.stack([xs, T], 1)[::-1], [[x0 + g.uniform(-.003, .004), (y0 + y1) / 2]]]); p = slab(P, thick, .008, **{**dict(stuff=WOOD, col=hexc('6e5236') * g.uniform(.78, 1.12)), **kw}); p.v[:, 2] += z; p.uv = np.stack([p.v[:, 1] + seed * .37, p.v[:, 0]], 1); rough = fbm(p.v * A(3, .5, 1) + seed, 9.); p.col = p.col * (.70 + .5 * rough)[:, None]; return p


def gate():
    """Cánh cổng đứng quanh gốc 0: mặt ngoài nhìn +z, cao 2·HH, rộng 2·WW, xà nhô ra hai bên, mái tranh trên xà."""
    q = []; e = np.linspace(-WW + .06, WW - .06, 8)
    for i in range(7):
        a, b = e[i] + .004, e[i + 1] - .004
        if i in (1, 2): q += [board(a, b, -HH + .04, -.02 - .10 * (i == 2), i, .16, .02), board(a, b, .26 + .06 * (i == 1), HH, i + 20, 0, .15)]      # lỗ búa phá
        else: q.append(board(a, b, -HH + .03 * (i % 2), HH, i, 0, .05 * (i in (4, 6))))
    for s in (1, -1): q.append(box((s * (WW - .035), 0, 0), (.115, 2 * HH + .10, .125), None, .016, stuff=WOOD, col=hexc('553c26')))
    iron = dict(stuff=METAL, slot=3); rivet = lambda x, y, z=.045, r=1.: lathe([(0, .020), (.014, .016), (.024, .004), (.026, 0)], 8, edge=.4, **iron).map(rot(X, PI / 2), (x, y, z), r)
    for y in (.80, -.10 - .0, -.78): q.append(box((0, y, .034), (2 * WW - .10, .085, .020), None, .006, col=(.62, .60, .60), **iron)); q += [rivet(x, y) for x in np.linspace(-WW + .13, WW - .13, 7)]
    q.append(box((.03, 0, .036), (.055, 2 * HH - .06, .026), None, .007, col=(.55, .54, .54), **iron)); [q.append(rivet(x, y, .028)) for x in (.40, .58) for y in (.42, .14, -.36, -.58)]
    for s in (1, -1): q.append(lathe([(0, .050), (.030, .046), (.052, .026), (.066, .008), (.082, .006), (.084, 0)], 16, edge=.3, **iron).map(rot(X, PI / 2), (.03 + s * .19, .17, .044)))
    # vết búa quanh lỗ: dằm gỗ tươi
    g = np.random.default_rng(3); r = []
    for i in range(16): x = g.uniform(e[1] + .01, e[3] - .01); up_ = i % 2; y = (.33 if up_ else -.10) + g.uniform(-.03, .03); r.append(horn([(x, y, 0), (x + g.uniform(-.02, .02), y + (-1 if up_ else 1) * g.uniform(.05, .13), g.uniform(-.01, .05))], .013, 3, 4, stuff=WOOD, slot=0, col=hexc('b99566')))
    q += r
    # xà cổng và mái tranh
    x = np.linspace(-1.20, 1.20, 13); yb = HH + .075; bm = tube(np.stack([x, yb + .018 * np.sin(x * 4), 0 * x], 1), .085 + .008 * np.sin(x * 9), 10, stuff=WOOD, col=hexc('4e3620')); q.append(bm); q += [tube(np.stack([np.full(12, s * (WW - .035)) + np.linspace(-.05, .05, 12), yb + np.cos(np.linspace(0, 3 * TAU, 12)) * .10, np.sin(np.linspace(0, 3 * TAU, 12)) * .10], 1), .016, 5, stuff=CLOTH, col=hexc('8a7450')) for s in (1, -1)]
    n = 86; X_ = np.sort(g.uniform(-1.02, 1.02, n)); s = np.where(np.arange(n) % 2, 1., -1.); st = locks(np.stack([X_, np.full(n, yb + .085), s * .02], 1), np.stack([g.normal(size=n) * .14, np.full(n, .10), s], 1), g.uniform(.24, .42, n), .036, .30, 3, 4, (0, -1, 0), .42, .03, 5, col=(1.15, 1.05, .9), slot=2, stuff=HAIR, norm=np.tile(Y, (n, 1)), vary=.3); q.append(st); q.append(tube(np.stack([x * .84, yb + .118 + .012 * np.sin(x * 11), 0 * x], 1), .040, 7, stuff=HAIR, slot=2, col=(.95, .86, .74)))
    # tay nắm phía sau
    q += [tube(np.array([(.10, .62, -.03), (.10, .62, -.115), (.10, .10, -.115), (.10, .10, -.03)]), .020, 7, stuff=METAL, slot=3, col=(.7, .7, .7)), box((0, .74, -.042), (2 * WW - .16, .11, .045), None, .008, stuff=WOOD, col=hexc('5a4028')), box((0, -.60, -.042), (2 * WW - .16, .11, .045), None, .008, stuff=WOOD, col=hexc('5a4028'))]
    return join(q)


def pestle(k):
    """Chày giã gạo bọc sắt, dựng theo trục y, tay nắm ở gốc."""
    y = np.array([-.36, -.33, -.20, -.10, 0, .10, .22, .30, .62, .66]) * k; r = np.array([.020, .032, .034, .020, .018, .020, .036, .050, .056, .050]) * k; q = [tube(np.stack([0 * y, y, 0 * y], 1), r, 12, stuff=WOOD, col=hexc('7a5a38'))]; m = dict(stuff=METAL, slot=3)
    ring = lambda y_, r_, w: tube(np.stack([np.cos(np.arange(14) / 14 * TAU), 0 * np.arange(14.), np.sin(np.arange(14) / 14 * TAU)], 1) * r_ * k + A(0, y_ * k, 0), np.tile([.008 * k, w * k], (14, 1)), 7, ref=np.stack([np.cos(np.arange(14) / 14 * TAU), 0 * np.arange(14.), np.sin(np.arange(14) / 14 * TAU)], 1), closed=True, edge=.3, **m)
    q += [ring(.33, .052, .020), ring(.47, .056, .020), ring(.60, .059, .030), ring(-.30, .034, .018), lathe([(0, .745), (.022, .738), (.050, .705), (.062, .665), (.063, .63), (.055, .63)][::-1], 14, col=(.8, .8, .8), **m).map(None, (0, 0, 0), k)]
    for j, y_ in enumerate((.40, .535)): q += [horn([(np.cos(w) * .050 * k, y_ * k, np.sin(w) * .050 * k), (np.cos(w) * .098 * k, y_ * k, np.sin(w) * .098 * k)], .017 * k, 4, 6, slot=3, stuff=METAL, col=(.95,) * 3) for w in np.arange(6) / 6 * TAU + j * .5]
    q.append(tube(np.stack([np.cos(np.linspace(0, 7 * TAU, 50)) * .021 * k, np.linspace(-.075, .075, 50) * k, np.sin(np.linspace(0, 7 * TAU, 50)) * .021 * k], 1), .0075 * k, 4, stuff=LEATHER, col=hexc('2f2118'))); return join(q)


@ta
def linh_khien():
    h = Human(2.92, wide=1.34, limb=1.34, headk=1.42, belly=.35, seed=31); k, up, J, M, sk, hk = h.k, h.up, h.J, h.M, h.sk, h.hk; V = lambda x, y, z: A(x * k, up(y), z * k); K = lambda *v: A(*v) * k; H_ = J['head']; g = np.random.default_rng(5)
    h.trunk.ball(V(0, 1.37, -.105), K(.185, .125, .115), .07 * k); h.trunk.ball(V(0, 1.47, -.075), K(.11, .07, .08), .06 * k)      # lưng gù
    h.trousers(col='4a4036', amp=1.2, tris=4200); h.boots(.42, '35291f', straps=3, buckle=IRON, grow=.018, cuffcol='5a4632'); sh = h.shirt(.018, .62, .018, .90, col='e6e6e6', slot=1, amp=1.3, tris=7000); vs = h.shirt(.034, 0, 0, .93, col='4c3626', arms=False, open_neck=1.44, hole=.150, amp=.8, stuff=LEATHER, tris=3600)
    h.skirt(up(1.00), up(.60), .10 * k, 6, .014 * k, 'd0d0d0', slot=1, grow=.050, rows=12, cols=54, thick=.012, edgefn=lambda Q: .05 * k * np.abs(np.sin(Q * 7))); h.skirt(up(1.01), up(.62), .06 * k, 2, .012 * k, 'ffffff', slot=4, grow=.080, a0=-.52, a1=.52, rows=12, cols=16, thick=.014, edgefn=lambda Q: -.07 * k * (1 - np.abs(Q) / .52)); b_, p_, n_ = h.band(vs, up(1.02), .070 * k, .012 * k, '33241a', ['hips', 'spine'], lift=.012); h.buckle(p_[0], n_[0], .046 * k, IRON, 'hips'); h.hands('33271f', glove=True, grow=.006, tris=1900); h.cape(up(1.45), up(.52), 2.5, .10 * k, 'ffffff', 5, .026 * k, lift=.045, segs=3, tatter=.30 * k, slot=4, rows=16, cols=30, thick=.014)
    # ---- mũ sắt: thùng sắt úp kín, chỉ còn một khe mắt
    he = Clay((-.17, -.09, -.17), (.17, .32, .19), .0055); he.cone((0, .010, .010), (0, .170, .0), .104, .110, 0, flat=(.96, 1, 1.06)); he.ball((0, .172, -.002), (.110, .078, .116), .02); i_ = he.like(); i_.d = he.d + .012; he.d = np.maximum(np.maximum(he.d, -i_.d), np.float32(-.050 - he.ax[1][None, :, None])); he.block((0, .122, .12), (.074, .0115, .07), .004, .002, '-'); [he.cone((x, y, .06), (x, y, .20), .0050, .0050, .001, '-') for x in (.026, .050, -.026, -.050) for y in (.020, .050)]; he.bend(lambda p: .006 * np.exp(-(p[:, 0] / .013) ** 6) * (p[:, 1] > .14) + .005 * np.exp(-((p[:, 1] - .150) / .009) ** 6) + .005 * np.exp(-((p[:, 1] - .094) / .008) ** 6) * (p[:, 2] > 0)); q = he.part(3000, stuff=METAL, slot=3, col=(.78, .77, .76)); q.col *= (.66 + .55 * fbm(q.v, 16))[:, None]; h.onhead(q)
    h.onhead(box((0, .122, .040), (.150, .0215, .110), None, .004, stuff=GLOW, slot=5, glow=1.15)); [h.onhead(orb_((s * .034, .122, .096), A(.020, .0125, .012), 9, stuff=GLOW, slot=5, glow=1.4)) for s in (1, -1)]
    [h.onhead(horn([(s * .096, .165, .0), (s * .165, .170, .0), (s * .215, .215, .02), (s * .205, .30, .05)], .026, 12, 8, ribs=.05, col=(.82, .80, .76))) for s in (1, -1)]; h.onhead(tube([(0, .236, -.02), (0, .262, -.02)], [.022, .012], 8, stuff=METAL, slot=3))
    # ---- vai sắt, xích quấn vai và ngực
    for i in range(3): S = J['arm'] + K(.012, .030, 0) + h.d * .052 * i * k; w = np.linspace(-1.75, 1.75, 12); o = unit(A(.766, .643, 0)); e = np.linspace(0, 1, 4); rr = (.104 - .006 * i) * k; G = np.stack([S + h.d * (.062 * k * q_) + (o * np.cos(w)[:, None] + Z * np.sin(w)[:, None]) * (rr + .012 * k * q_) for q_ in e]); pt = sheet(G, .012 * k, unit(G - S), stuff=METAL, slot=3, col=(.74, .72, .70)); pt.col *= (.68 + .5 * fbm(pt.v, 8))[:, None]; M.add(pt, ['claviL', 'armL'] if i == 0 else ['armL'], mirror=True, eps=.03)
    M.add(orb_(J['arm'] + K(.02, .036, 0), K(.098, .082, .100), 14, stuff=METAL, slot=3, col=(.70, .68, .66)), 'claviL', mirror=True, soft=0)
    for P in ([(.20, 1.44, -.02), (.10, 1.36, .20), (-.08, 1.18, .26), (-.20, 1.06, .10), (-.17, 1.08, -.16), (.02, 1.30, -.30), (.17, 1.45, -.14)], [(-.20, 1.44, -.02), (-.09, 1.34, .20), (.09, 1.20, .26), (.20, 1.10, .10), (.17, 1.12, -.16), (-.02, 1.34, -.30), (-.17, 1.46, -.14)]):
        q = curve([V(*a) for a in P + P[:1]], 70); q = vs.onto(q, .030); q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4; ln, _ = links(q, .036 * k, .0095 * k, 5, 7, slot=3); M.add(ln, h.TR + ['claviL', 'claviR'], eps=.04)
    for s, S in ((1, 'L'), (-1, 'R')): t = np.linspace(.18, .88, 40); a, e = J['fore'] * A(s, 1, 1), J['hand'] * A(s, 1, 1); R = frame(e - a); w = t * 3.2 * TAU; q = a + (e - a) * t[:, None] + (R[:, 0] * np.cos(w)[:, None] + R[:, 1] * np.sin(w)[:, None]) * (.060 - .012 * t)[:, None] * k * 1.18; ln, _ = links(q, .026 * k, .0070 * k, 5, 6); M.add(ln, 'fore' + S, soft=0)
    hang(sk, M, 'duoi', 'chest', V(.16, 1.30, -.24), .34 * k, None, 2, lambda P: links(P, .036 * k, .0095 * k), dict(stiff=.4, drag=.2, grav=2.4), d=(.15, -1, -.1))
    # ---- cánh cổng: khối riêng, lúc dáng gốc đứng xa phía trước để không che bóng lên người
    mid = A(0, HH + .06, 2.4); sk.add('shield', 'chest', mid); pad(sk, M); at = lambda *v: mid + A(*v); M.add(gate().map(None, mid), 'shield', soft=0)
    for i, s in enumerate((1, -1)): hang(sk, M, 'vong%d_' % i, 'shield', at(.03 + s * .19, .165, .100), .02, tube(np.stack([np.cos(np.arange(16) / 16 * TAU) * .078, np.sin(np.arange(16) / 16 * TAU) * .078 - .080, 0 * np.arange(16)], 1), .0145, 6, closed=True, stuff=METAL, slot=3, edge=.4), 1, None, dict(stiff=.5, drag=.2, grav=2.2), bob=.12)
    cloth(sk, M, 'phuon', 'shield', [[at(x, HH + .02 - y, .075 + .03 * (y > .1) + .02 * y) for y in (0, .34, .68, 1.02 + .10 * (x > .3))] for x in (.16, .42, .68)], 14, 11, .014, .030, 1.6, .26, 2, out=Z, spring=dict(stiff=.9, drag=.4, grav=.9), seed=4)      # lá phướn của làng
    lr = .0105; roof = dict(stuff=METAL, slot=3, col=(.55, .54, .53)); lan = join([orb_((0, -.235, 0), (.066, .100, .066), 12, stuff=GLOW, slot=5, glow=1.15), lathe([(0, -.03), (.03, -.04), (.075, -.095), (.125, -.120), (.125, -.135), (0, -.125)][::-1], 6, **roof), lathe([(0, -.385), (.085, -.38), (.092, -.355), (.06, -.340), (0, -.340)], 6, **roof)] + [tube([(np.cos(a) * .088, -.125, np.sin(a) * .088), (np.cos(a) * .080, -.365, np.sin(a) * .080)], lr, 5, **roof) for a in np.arange(6) / 6 * TAU]); hang(sk, M, 'den', 'shield', at(1.06, HH + .0, .0), .20, lan.map(None, (0, 0, 0), 1.25), 2, lambda P: links(P, .034, .0085), dict(stiff=.35, drag=.2, grav=2.4), bob=.4); M.add(tube(np.array([at(1.06, HH + .16, .0), at(1.06, HH - .01, 0)]), .014, 6, stuff=METAL, slot=3), 'shield', soft=0)
    h.held(pestle(k)); flows(sk, 'chest', [V(.25, 1.44, -.14), V(0, 1.50, -.24), V(-.25, 1.44, -.14)], K(0, -.30, -.045)); sk.add('orbit', 'root', (0, up(1.05), 0)); pad(sk, M); sk.meta['looks_at'] = False
    sk.meta['lights'] = [dict(bone='den2', off=[0, -.3, 0], col='slot5', range=4.5, power=1.1)]

    # ================================================================ động tác
    m = Mover(h, .30, dict(feet=((.10, .10), (.10, -.18)), turn=-.12, bend=.06, hipz=-.02)); C = Clips(sk); corner = [A(x, y, z) for x in (-WW, WW) for y in (-HH - .05,) for z in (-.06, .06)] + [A(x, HH + .07, 0) for x in (-1.2, 1.2)]

    def carry(p, sp=(.13, .73, .60), ang=(-.09, .10, 0), a=(-.40, 1.12, .20), d=(-.14, .80, -.58), left=1., el=(-.9, -.6, -.5), blow=None):
        """sp: giữa cánh cổng, ang: ngả trước, quay trái, nghiêng; a, d: nắm tay phải và hướng chày, theo ngực."""
        G = eul(*ang); s = A(*sp) * k; s[1] += max(0, .012 - min((G @ c)[1] + s[1] for c in corner)); place(p, 'shield', G, s); m.grip(p, 'L', (s + G @ A(.10, .36 if left > .5 else .30, -.115)) / k, G @ Y, G @ Z, elbow=(.9, -.7, -.3), own=False)
        R, q = p.glob('chest'); ga, gd = (q + R @ (A(*a) * k - A(0, up(1.21), 0))) / k, R @ unit(A(*d)); 
        if blow is not None: w, ba, bd = blow; ga, gd = ga * (1 - w) + A(*ba) * w, unit(gd * (1 - w) + unit(A(*bd)) * w)      # tay phải theo chỗ đứng thật, không theo ngực
        m.grip(p, 'R', ga, gd, R @ Z, elbow=el); return p
    idle_ = dict(sp=(.13, .73, .60), ang=(-.09, .10, 0), a=(-.40, 1.12, .20), d=(-.14, .80, -.58))

    def arms(p, t, mode):
        n = 1 if mode == 'idle' else 2; b = wave(t, n, .1)
        if mode == 'idle': return carry(p, (.13, .73 + .006 * b, .60), (-.09 + .008 * b, .10, 0), (-.40, 1.12 + .008 * b, .20))
        if mode == 'walk': return carry(p, (.12 + .015 * wave(t), .745 + .018 * b, .62), (-.10 + .015 * b, .08 + .03 * wave(t, 1, .1), .025 * wave(t, 1, .2)), (-.40, 1.12 + .01 * b, .20))
        return carry(p, (.10, .80 + .03 * b, .72), (-.16 + .02 * b, .05 + .03 * wave(t), .03 * wave(t, 1, .2)), (-.42, 1.10 + .02 * b, .18), (-.20, .70, -.68))
    fight(m, C, arms, dict(stride=.46, lift=.08, sway=.040, width=.05, bob=.024, lean=.10), dict(speed=3.2, stride=.62, lift=.16, lean=.22, bob=.036, duty=.44, width=.04), 1.15, 3.8); N = still(m); struck(m, C, N, arms, .6); I = idle_

    def move(name, secs, T, rows, marks, **q):
        T = np.asarray(T, float) / secs; q = {n: [I[n] if v is None else v for v in w] for n, w in q.items()}
        act(m, C, name, secs, *steps(T, rows), lambda p, t: put(p, {n: kf(t, T, w) for n, w in q.items()}), marks)
    def put(p, q): w = q.pop('w', None); return carry(p, **q) if w is None else carry(p, q['sp'], q['ang'], blow=(float(np.ravel(w)[0]), q['a'], q['d']))
    # attack1: gạt cổng sang trái, chày bổ xuống
    U = (-.10, -.42, .04, -.02, -.03, -.05, -.04, -.10, -.04, .35, .12, .20, 0, 0, .12, -.20, 0, .1); D = (.46, .30, -.03, .02, -.14, .12, .14, .18, -.16, -.15, .12, .32, 0, 0, .12, -.20, 0, .55)
    move('attack1', 1.7, [0, .46, .60, .74, .98, 1.30, 1.7], [N, U, U, D, D, (.22, .05, 0, .01, -.06, .04, .05, .05, -.05, 0, .12, .26, 0, 0, .12, -.20, 0, .2), N], dict(strike=.74), sp=[None, (.44, .74, .52), (.52, .74, .50), (.66, .74, .42), (.66, .73, .42), (.44, .74, .56), None], ang=[None, (-.06, .55, 0), (-.05, .75, 0), (-.04, 1.20, 0), (-.04, 1.20, 0), (-.06, .55, 0), None], a=[(-.36, 1.60, .0), (-.38, 1.72, -.02), (-.38, 1.76, -.05), (-.10, .66, .66), (-.10, .64, .66), (-.30, .90, .46), (-.36, 1.0, .3)], d=[(-.10, .72, -.70), (-.10, .72, -.70), (-.10, .60, -.80), (.10, -.52, 1), (.10, -.55, 1), (-.10, .55, .80), (-.12, .85, .3)], w=[(0,), (1,), (1,), (1,), (1,), (.8,), (0,)])
    # attack2: thu cổng về rồi tông cả cánh cổng tới
    W = (.16, .28, 0, 0, -.12, -.16, .08, .12, -.05, -.2, .10, .10, 0, 0, .12, -.22, 0, 0); B = (.34, -.28, 0, 0, -.12, .30, .14, -.10, -.18, .2, .12, .50, 0, 0, .12, -.22, 0, .8)
    move('attack2', 1.5, [0, .40, .52, .66, .90, 1.15, 1.5], [N, W, W, B, B, (.20, -.18, 0, 0, -.06, .10, .05, -.05, -.08, .1, .11, .34, 0, 0, .12, -.22, 0, .3), N], dict(strike=.66), sp=[None, (.08, .76, .52), (.08, .77, .50), (.12, .84, .96), (.12, .82, .94), (.12, .76, .78), None], ang=[None, (-.16, -.06, .03), (-.17, -.08, .03), (.06, .12, 0), (.05, .12, 0), (-.05, .10, 0), None], a=[None, (-.41, 1.12, .12), (-.41, 1.12, .12), (-.42, 1.12, .12), (-.42, 1.12, .12), (-.41, 1.12, .16), None], d=[None] * 7)
    # howl: cắm cổng xuống đất, tì vai trái, gõ chày ba tiếng lên xà cổng
    top = HH / k + (HH + .18) / k + HH / k; gz = .60; P0 = (.12, HH / k, gz); touch = A(P0[0] - .45 / k, top - HH / k + .02, gz); L0 = (.16, .18, -.05, .03, -.10, .10, .08, .10, -.12, -.12, .13, .24, 0, 0, .12, -.18, 0, .25); LU = (.10, .06, -.03, .03, -.09, .06, .04, .04, -.04, -.10, .13, .24, 0, 0, .12, -.18, 0, .20)
    knock = [1.05, 1.55, 2.05]; T = [0, .42, .80, 1.05, 1.30, 1.55, 1.80, 2.05, 2.40, 3.0]; dU, dD = unit(A(-.05, .86, -.50)), unit(A(.35, -.52, .78)); Up, Dn = A(-.42, 1.74, -.04), touch - dD * .66
    def shake(t): s = t * 3.0; return sum(np.exp(-(s - q) * 9) * np.sin((s - q) * 55) for q in knock if s > q)
    TT = np.asarray(T) / 3.0; tr = dict(sp=[I['sp'], P0, P0, P0, P0, P0, P0, P0, P0, I['sp']], ang=[I['ang'], (-.03, .06, 0)] + [(-.03, .06, 0)] * 7 + [I['ang']], a=[Up, Up, Up, Dn, Up, Dn, Up, Dn, Dn, Up], d=[dU, dU, dU, dD, dU, dD, dU, dD, dD, dU])

    def howl(p, t):
        q = {n: kf(t, TT, w) for n, w in tr.items()}; e = shake(t); q['ang'] = q['ang'] + A(.030 * e, 0, .010 * e); lift = pulse(t, .02, .06, .08, .135) * .05; q['sp'] = q['sp'] + A(0, lift, 0); w = smooth(.03, .20, t) * (1 - smooth(.72, .97, t)); return carry(p, q['sp'], q['ang'], I['a'], I['d'], blow=(w, q['a'], q['d']))
    act(m, C, 'howl', 3.0, *steps(TT, [N, (.14, .10, -.03, .02, -.14, .06, .05, .05, -.10, -.1, .13, .24, 0, 0, .12, -.18, 0, .15), LU, L0, LU, L0, LU, L0, L0, N]), howl, dict(strike=1.05, strike2=1.55, strike3=2.05))

    def die(p, t):
        """Ngã ngửa ra sau, cánh cổng đổ theo và đè lên người."""
        b = smooth(.42, .90, t) ** 1.6; a = smooth(0, .4, t); c = smooth(.55, .90, t); G = eul(-.09 - 1.37 * b, .10 + .10 * b, .06 * a); s = (A(.13, 0, .62 - .02 * b) * k + G @ A(0, HH + .05, 0)) + A(0, .02 + .70 * c + .035 * np.sin(PI * np.clip((t - .90) / .08, 0, 1)), 0); place(p, 'shield', G, s); hold_ = 1 - smooth(.30, .50, t); R, q = p.glob('chest')
        if hold_ > .02: old = {n: p.R.get(n + 'L', np.eye(3)) for n in ('arm', 'fore', 'hand', 'fing', 'fing2', 'thumb')}; m.grip(p, 'L', (s + G @ A(.10, .36, -.115)) / k, G @ Y, G @ Z, elbow=(.9, -.7, -.3), own=False); [p.R.__setitem__(n + 'L', blend(r_, p.R[n + 'L'], hold_)) for n, r_ in old.items()]
        if t > .3: [clear(p, 'thigh' + S, 'shin' + S, 'foot' + S, [('heel_02_' + S, (0, 0, 0)), ('toe' + S, (0, 0, 0))], .02) for S in 'LR']
        w = smooth(.10, .75, t); ga = (q + R @ (A(-.40, 1.12, .20) * k - A(0, up(1.21), 0))) / k; gb = A(-.66, .055, -.50 - .10 * w); goal = ga * (1 - w) + gb * w; goal[1] = max(goal[1], .055); d = unit((R @ unit(A(-.14, .80, -.58))) * (1 - w) + A(-.55, .02, -.80) * w); m.grip(p, 'R', goal, d, Z if abs(d[2]) < .9 else Y, elbow=(-.8, -.2, -.6)); return p
    collapse(m, C, N, die, 1.9, back=True)
    gp = [A(x, y, z) + mid for x in np.linspace(-WW, WW, 9) for y in np.linspace(-HH, HH, 11) for z in (-.06,)]; poke(sk, C, [('shield', gp), ('itemR', line_pts(h.grip * A(-1, 1, 1) + K(0, 0, -.34), h.grip * A(-1, 1, 1) + K(0, 0, .72)))], skip=('die',))
    fit = manfit(h, .245, .112, .120, .070, 1.55, .100, .075, 'head', (.165, .150), (.66, .95), 1.15, forearm=.070, shin=.080); fit.limbs = [(b, a, e, r) for b, a, e, r in fit.limbs]
    done('linh_khien', sk, M, C, fit, dict(main='6a5f52', second='8a7038', metal='8a9098', cloth='7a2a24', glow='ffb05a', pale='d8ccb4'), 2.65, dict(walk=1.15, run=3.2))
