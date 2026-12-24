"""Người Trong Gương (phu_10) giữ dáng và động tác của Cai như ngày 24/12/2026. Bản chép riêng: ai nặn lại Cai (people.py, fight.py) thì trùm này không đổi theo.
Muốn nó theo Cai mới: chép lại ba hàm hinh, dong_tac, vu_khi từ people.cai_shape, people.cai_moves, fight.fights rồi chạy rivals.py phu_10."""
import re
from human import *
from moves import *
import guc
GROUPS = dict(hair=1, coat=2, shoulders=3, bracers=4, boots=5, cloak=6, hands=7, scarf=8, strap=9)
CAN = re.compile(r'(idle|walk|run|hit|die|bell)(_(kiem|nang|dao|cung|tay))?$|talk$|attack\d|guard|howl|stun|dash|thrust|sweep|slam|slash\d|stab|swing|smash|rise|cut\d|shoot|volley|cast|raise')


class Chon(Clips):
    """Chỉ nướng động tác mà trùm dùng: không ngồi, không rình, không dìu ai, không có cảnh phim."""
    def bake(s, name, *a, **k):
        if CAN.match(name): super().bake(name, *a, **k)


def messy(H_, col, tip, n=260, seed=4, length=.060, wide=.0058, sweep=.45, high=.166, back=.010, wild=.13, lift=.20):
    """Short unruly hair: it falls over the brow and stands up where it likes."""
    line = H.fringe(high, .098, back); size = lambda p: (1 - .22 * smooth(.10, .04, p[:, 1])) * (1 - .20 * smooth(.02, .08, p[:, 2]) * smooth(.05, .02, np.abs(p[:, 0] + .012)))
    H.hairdo(H_, line, col, tip, ((n, length, wide * 1.15, lift * .6, .30), (n, length * 1.02, wide * 1.05, lift * 1.4, .34), (int(n * .75), length * .98, wide * .9, lift * 2.5, .36), (int(n * .3), length * .8, wide * .65, lift * 4.2, .34)), seed, sweep=sweep, wild=wild, size=size)


def knot(n=260):
    """A three-looped endless knot. Points in -1..1, and at each point whether the band goes over (1) or under (0)."""
    t = np.linspace(0, TAU, n, endpoint=False); return np.stack([np.sin(t) + 2 * np.sin(2 * t), np.cos(t) - 2 * np.cos(2 * t)], 1) / 3, .5 - .5 * np.sin(3 * t)


def hinh():
    """Dáng của Cai, không vũ khí (bản chép của people.cai_shape)."""
    h = Human(1.76, headk=1.12, wide=1.0, limb=1.04, seed=2); k = h.k; J = h.J; up = h.up; M = h.M
    hd = h.head(dict(jaw=.95, chin=1.0, brow=.95, nose=.92, eye=1.14, open=1.0, iris='6a4a2c', haircol='4a2c1a', browcol='3a2114', cheek=1.0, lips='9c5044', blush='b9553f', stubble=.28, young=.25, dirt=.0, browtilt=.004), 'd7a07a')
    def group(n):      # everything made since the last call belongs to n
        for q in M.parts[group.at:]: q.group[:] = GROUPS.get(n, 0)
        group.at = len(M.parts)
    group.at = 0; group('')
    messy(h, '38221a', '6e4630'); H0 = J['head']
    for q in M.parts[group.at:]: v = (q.v - H0) / h.hk; q.group[:] = np.where(v[:, 1] > .148 + .33 * v[:, 2], GROUPS['hair'], 0)      # what a helmet would cover
    group.at = len(M.parts)
    tr = h.trousers(col='4b4553', low=.26, amp=1.1); group(''); h.boots(.42, '5b3a24', straps=3, buckle=GOLD, cuffcol='7a5232', grow=.019); group('boots')
    sh = h.shirt(.010, .97, .010, .90, col='cfc3a6', amp=1.15)                                                                      # linen shirt
    # tunic skirt, then the leather coat with its plates
    h.skirt(up(1.00), up(.58), .085, 8, .014, 'd8cbae', trim='c08a35', grow=.022, trimw=.10)
    group(''); c = h.trunk.like(); c.d -= .021; y = c.ax[1][None, :, None]; x = np.abs(c.ax[0][:, None, None]); z = c.ax[2][None, None, :]; c.d = np.maximum(c.d, np.float32(up(.985) - y)); c.d = np.maximum(c.d, np.float32((x - (.150 + .02 * smooth(up(1.32), up(1.42), y)) * k * h.wide) * .8)); neck = y - up(1.445) + .0 * z; c.d = np.maximum(c.d, np.float32(np.where(x < .115 * k, neck, -1))); inner = h.trunk.d - .012; c.d = np.maximum(c.d, np.float32(-inner)); c.bend(lambda p: -.004 * np.exp(-(p[:, 0] / .0035) ** 2) * (p[:, 2] > 0) + .0035 * np.exp(-((np.abs(p[:, 0]) - .075) / .003) ** 2) * (p[:, 2] > 0)); v = c.part(6500, stuff=LEATHER, col=hexc('6e4a2f')); v.edge = np.exp(-((v.v[:, 1] - up(.985)) / .010) ** 2); M.add(v, h.TR + ['claviL', 'claviR'], eps=.02, soft=8); coat = h.trunk.like(); coat.d -= .022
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
    for i in range(3):
        c2 = Clay(S - .16, S + .17, .0045); m = S + d * (.0 + .040 * i) * k; r = (.096 - .005 * i) * k; c2.ball(m, (r, r, r * .98), 0); c2.ball(m, (r - .009,) * 3, .001, '-'); e = np.stack(np.meshgrid(*c2.ax, indexing='ij'), -1) - m; f = (e @ bd) - (.012 if i else -.006); g2 = (e @ d) - .046; c2.d = np.maximum(c2.d, np.float32(np.maximum(-f * .9, g2))); pt = c2.part(1500, stuff=LEATHER, col=hexc('6a452a') * (1 - .06 * i)); t = (pt.v - m) @ d; pt.edge = smooth(.036, .044, t); pt.stuff[t > .037] = METAL; pt.col[t > .037] = GOLD * .9; M.add(pt, ['claviL', 'armL'] if i == 0 else ['armL'], mirror=True, eps=.03)
    group('shoulders'); fc = h.sleeves(Clay(J['hand'] - .2, J['fore'] + .15, .0045), .022, .93, .004); a_, b_ = J['fore'], J['hand']; q = np.stack(np.meshgrid(*fc.ax, indexing='ij'), -1) - a_; t = q @ h.d2 / np.linalg.norm(b_ - a_); fc.d = np.maximum(fc.d, np.float32(np.maximum(.30 - t, t - .97) * .2)); pt = fc.part(1800, stuff=LEATHER, col=hexc('60402a')); t = (pt.v - a_) @ h.d2 / np.linalg.norm(b_ - a_); e = np.maximum(smooth(.36, .32, t), smooth(.90, .94, t)); pt.edge = e; pt.stuff[e > .5] = METAL; pt.col[e > .5] = GOLD * .9; M.add(pt, ['foreL'], mirror=True)
    for tt in (.50, .66, .80):
        m = a_ + (b_ - a_) * tt; ang = np.arange(20) / 20 * TAU; X, Y = frame(h.d2)[:, 0], frame(h.d2)[:, 1]; P = np.stack([m + (X * np.cos(w) + Y * np.sin(w)) * .09 for w in ang]); P = fc.hit(P, m - P, .002); M.add(tube(P, np.tile([.003, .009], (20, 1)), 8, ref=P - m, closed=True, shape=SQ, stuff=LEATHER, col=hexc('38241a')), 'foreL', mirror=True)
    group('bracers'); h.hands('4a3020', glove=False, skin='d7a07a'); group('hands')
    # scarf, cloak with fur and the red knot
    h.scarf('8e1d1b', tails=2, length=.23, out=.104); group('scarf')
    G, W, T, U = h.cape(up(1.455), up(.30), 2.95, .27, 'e2d8c4', 7, .026, inner='9d8f7c', lift=.034, segs=5, tatter=.10)
    q, ov = knot(); r = .60 + q[:, 1] * -.155; cc = .5 + q[:, 0] * .20; P, N = h.on_sheet(G, r, cc, .0045); P = P + N * (ov[:, None] * .004); red = hexc('8f1f1b'); tb = tube(P, np.tile([.0028, .0075], (len(P), 1)), 6, ref=N, closed=True, stuff=CLOTH, col=red); M.add(tb, w=W(np.repeat(np.r_[r, r[:1]], 7), np.repeat((np.r_[cc, cc[:1]] - .5) * 2.95, 7)))
    for rad in (1.08, 1.2): t = np.arange(90) / 90 * TAU; r = .60 + np.cos(t) * .155 * rad; cc = .5 + np.sin(t) * .20 * rad; P, N = h.on_sheet(G, r, cc, .004); M.add(tube(P, np.tile([.002, .0042], (90, 1)), 6, ref=N, closed=True, stuff=CLOTH, col=red), w=W(np.repeat(np.r_[r, r[:1]], 7), np.repeat((np.r_[cc, cc[:1]] - .5) * 2.95, 7)))
    for r0, wd in ((.955, .010), (.925, .0035)): cc = np.linspace(.03, .97, 90); r = np.full(90, r0); P, N = h.on_sheet(G, r, cc, .004); M.add(tube(P, np.tile([.002, wd], (90, 1)), 6, ref=N, stuff=CLOTH, col=red), w=np.concatenate([W(np.repeat(r, 7), np.repeat((cc - .5) * 2.95, 7)), W(np.full(16, r0), np.r_[np.full(8, -1.38), np.full(8, 1.38)])]))
    rr = (0, 1, 2, 3, 4); fr = np.concatenate([G[i] for i in rr]); on = np.concatenate([h.on_sheet(G, np.full(G.shape[1], i / (len(G) - 1)), np.linspace(0, 1, G.shape[1]))[1] for i in rr]); rng = np.random.default_rng(5); n = 640; i = rng.integers(0, len(fr), n); rt = fr[i] + rng.normal(size=(n, 3)) * .006; fur = locks(rt, on[i] * .7 + A(0, -.7, 0) + rng.normal(size=(n, 3)) * .25, .058 * rng.uniform(.7, 1.2, n), .0065, .5, 4, 5, (0, -1, 0), .5, .05, 6, col=hexc('6e6259'), tipcol=hexc('b3a493'), vary=.22, norm=on[i], stuff=HAIR); M.add(fur, ['chest', 'claviL', 'claviR'], eps=.05, soft=0)
    for g in (1, -1): q = coat.hit(A(g * .098, up(1.415), .4)[None], A(0, 0, -1), .03)[0]; nn = unit(A(g * .35, .25, 1)); M.add(join([lathe([(0, .010), (.012, .008), (.020, .003), (.023, 0), (.023, -.003), (0, -.003)], 20, stuff=METAL, col=GOLD, edge=.3), crystal((0, .006, 0), (0, 1, 0), .008, .008, 6, 1, stuff=STONE, col=hexc('3a8f8a'))]).map(frame(nn) @ rot((1, 0, 0), PI / 2), q), 'chest')
    # the cloak lies over the skirt and the hip plates, not over the bare legs: larger shapes for it to rest on
    h.sk.shield('hips', A(-.11, up(.70), -.050), A(.11, up(.70), -.050), .205 * k); h.sk.shield('hips', A(-.09, up(.90), -.030), A(.09, up(.90), -.030), .165 * k)
    for b_, y_ in (('chest', 1.31), ('chest', 1.22), ('spine', 1.13), ('spine', 1.05)): h.sk.shield(b_, A(-.085, up(y_), -.040), A(.085, up(y_), -.040), .135 * k)      # the cloak stays outside his back when he bends
    for S_, g in (('L', 1), ('R', -1)): m_ = A(g, 1, 1); h.sk.shield('thigh' + S_, J['thigh'] * m_ - A(0, .16, .02) * k, J['shin'] * m_ - A(0, 0, .03) * k, .135 * k); h.sk.shield('shin' + S_, J['shin'] * m_ - A(0, .04, .02) * k, J['foot'] * m_ + A(0, .06, -.02) * k, .115 * k)
    group('cloak'); h.coat, h.G, h.capew, h.capet, h.capeu = coat, G, W, T, U; return h


def dong_tac(h):
    """Đứng, đi, đánh với từng loại vũ khí (bản chép của people.cai_moves)."""
    k = h.k
    m = Mover(h, style=dict(turn=-.10, hipy=-.12, looky=.10, feet=((.03, .10), (.02, -.09)), shift=.02)); C = Chon(h.sk)

    m.ease = True

    def arms(p, t, mode):
        if mode in ('idle', 'talk'):
            m.grip(p, 'R', (-.335, 1.16 + .003 * wave(t), .20), (-.02 + .006 * wave(t), 1, .035), elbow=(-.7, -.6, -.6))
            if mode == 'idle': b = p.glob('armL')[1] / k; m.hand(p, 'L', b + A(.115, -.468 + .004 * wave(t), .055), curl=.42)
            else: q = wave(t, 1) * .5 + .5; m.hand(p, 'L', (.30 + .04 * wave(t, 2), 1.12 + .10 * q, .30 + .03 * wave(t, 3)), (.6, -.8, -.6), along=(.45, .15 + .3 * wave(t, 2), .8), palm=(-.35, .8, .1), curl=.30)
        elif mode == 'walk': m.grip(p, 'R', (-.33, 1.14 + .015 * wave(t, 2), .14 + .035 * np.cos(TAU * t)), (-.05, .95, .30 + .05 * np.cos(TAU * t)), elbow=(-.7, -.5, -.8)); m.swing(p, t, 0, .9, 'L')
        else: m.grip(p, 'R', (-.30, 1.00 + .03 * wave(t, 2), .02 + .13 * np.cos(TAU * t)), (.10, .34 + .05 * wave(t, 2), .92), (0, 1, 0), elbow=(-.6, .1, -1)); m.swing(p, t, 1, 1., 'L')
    common(m, C, arms, None, dict(stride=.70, lift=.09), dict(speed=4.7, stride=.92), wspeed=1.55)
    m.o['feet'] = ((.03, .10), (.02, -.09))
    N0 = (.02, -.10, 0, .02, -.01, 0, 0, -.12, 0, .10, .03, .10, 0, 0, .02, -.09, 0, 0)

    def two(grip_, dirs, times, off, curlL=1.25):
        def f(p, t): g = kf(t, times, grip_); u = unit(kf(t, times, dirs)); o = kf(t, times, off); m.grip(p, 'R', g, u, (0, 1, 0) if abs(u[1]) < .8 else (0, 0, 1), elbow=(-.6, -.1 + .3 * (u[2] > .5), -1)); w = o[1]; tgt = g + u * o[0]; rel = p.glob('armL')[1] / k + A(.14, -.44, .06); q = tgt * w + rel * (1 - w); m.grip(p, 'L', q, u * w + A(0, .3, 1) * (1 - w), own=False, elbow=(.5, -.6, -.7), curl=.5 + .75 * w)
        return f
    T_ = [0, .18, .34, .46, .70, 1]
    act(m, C, 'thrust', .62, T_, [N0, (.05, -.62, 0, -.02, -.07, -.10, .05, -.35, -.05, .75, .05, .20, 0, 0, .06, -.26, 0, .1), (.20, .30, 0, 0, -.12, .16, .10, .25, -.18, -.35, .05, .50, 0, 0, .05, -.30, 0, .55), (.24, .42, 0, 0, -.14, .22, .12, .32, -.20, -.50, .05, .56, 0, 0, .05, -.30, 0, .70), (.10, .1, 0, 0, -.06, .08, .05, .0, -.08, 0, .04, .34, 0, 0, .04, -.16, 0, .25), N0], two([(-.335, 1.16, .20), (-.28, 1.13, -.24), (-.10, 1.26, .52), (-.06, 1.28, .66), (-.24, 1.14, .18), (-.335, 1.16, .20)], [(-.02, 1, .035), (.10, .10, 1), (.02, .04, 1), (.01, .03, 1), (.05, .6, .8), (-.02, 1, .035)], T_, [(.4, 0), (.42, 1), (.36, 1), (.34, .9), (.4, .4), (.4, 0)]), marks=dict(strike=.23))
    T_ = [0, .22, .40, .55, .76, 1]
    act(m, C, 'sweep', .80, T_, [N0, (.05, -.95, .05, -.03, -.08, -.04, .02, -.45, 0, .95, .06, .12, 0, 0, .08, -.22, 0, .05), (.16, .15, 0, 0, -.12, .08, .05, .1, -.05, -.10, .06, .34, 0, 0, .08, -.24, 0, .3), (.12, 1.05, -.05, .02, -.11, .08, .05, .55, 0, -.8, .06, .36, 0, 0, .08, -.22, 0, .55), (.06, .4, 0, .02, -.05, .03, .02, .2, 0, -.2, .04, .24, 0, 0, .04, -.14, 0, .2), N0], two([(-.335, 1.16, .20), (-.40, 1.20, .02), (-.02, 1.08, .46), (.34, 1.12, .50), (-.04, 1.12, .46), (-.335, 1.16, .20)], [(-.02, 1, .035), (-.95, .35, -.35), (-.25, -.02, 1), (1, .10, .05), (.5, .7, .5), (-.02, 1, .035)], T_, [(.4, 0), (-.34, .9), (-.34, 1), (-.34, 1), (-.3, .3), (.4, 0)]), marks=dict(strike=.34))
    T_ = [0, .30, .48, .58, .82, 1]
    act(m, C, 'bell', 1.0, T_, [N0, (-.18, 0, 0, 0, .02, -.02, -.05, 0, -.25, 0, .04, .08, 0, .15, .04, -.08, 0, .25), (.30, 0, 0, 0, -.16, .02, .18, 0, .05, 0, .08, .16, 0, 0, .08, -.12, 0, .1), (.32, 0, 0, 0, -.18, .02, .2, 0, .02, 0, .08, .16, 0, 0, .08, -.12, 0, .1), (.10, 0, 0, 0, -.06, 0, .05, 0, -.05, 0, .05, .12, 0, 0, .05, -.10, 0, 0), N0], two([(-.335, 1.16, .20), (-.06, 1.62, .26), (-.04, 1.04, .36), (-.04, 1.02, .36), (-.2, 1.12, .28), (-.335, 1.16, .20)], [(-.02, 1, .035), (0, 1, -.12), (0, 1, .04), (0, 1, .04), (0, 1, .03), (-.02, 1, .035)], T_, [(-.2, 0), (-.26, 1), (.22, 1), (.22, 1), (.2, .3), (-.2, 0)]), marks=dict(strike=.47))
    T_ = [0, .25, .6, 1]; D0 = (.42, 0, 0, 0, -.20, .10, .30, 0, -.45, 0, .04, .42, .04, 0, .04, -.52, .10, 1.0)
    act(m, C, 'dash', .42, T_, [N0, D0, D0, N0], lambda p, t: (lambda w: (m.grip(p, 'R', A(-.335, 1.16, .20) * (1 - w) + (p.glob('armR')[1] / k + A(-.10, -.40, -.02)) * w, A(-.02, 1, .035) * (1 - w) + A(.1, -.10, 1) * w, A(0, 0, 1) * (1 - w) + A(0, -1, .1) * w, elbow=(-.6, -.2, -1)), m.hand(p, 'L', p.glob('armL')[1] / k + A(.14, -.40, -.16 * w), curl=.8)))(pulse(t, 0, .25, .6, 1.)))
    T_ = [0, .25, .4, .72, 1]
    act(m, C, 'drink', 1.3, T_, [N0, (-.02, 0, 0, .02, -.01, 0, 0, -.05, -.15, .05) + N0[10:], (-.10, 0, 0, .02, -.01, 0, 0, -.05, -.42, .05) + N0[10:], (-.10, 0, 0, .02, -.01, 0, 0, -.05, -.46, .05) + N0[10:], N0], lambda p, t: (m.grip(p, 'R', (-.335, 1.16, .20), (-.02, 1, .035), elbow=(-.7, -.6, -.6)), m.hand(p, 'L', kf(t, T_, [(.27, .98, .06), (.17, 1.30, .26), (.10, 1.54, .22), (.10, 1.56, .22), (.27, .98, .06)]), (.8, -.7, -.1), curl=1.0)))
    flinch(m, C, arms)
    vu_khi(m, C); return m, C, arms


class Named:
    """The same clips under another name: idle -> idle_kiem."""
    def __init__(s, C, tail): s.C, s.tail = C, tail
    def bake(s, name, *a, **k): s.C.bake(name + s.tail, *a, **k)


# trunk bend, turn, lean, hip x, y, z, hip bend, hip turn, head bend, head turn, Lx, Lz, Ly, Lpitch, Rx, Rz, Ry, Rpitch
def row(bend=0., turn=0., lean=0., hip=(0, -.02, 0), hb=0., ht=0., head=(0, 0), L=(.03, .10, 0, 0), R=(.02, -.09, 0, 0)): return (bend, turn, lean, *hip, hb, ht, *head, *L, *R)


def near(p, m, S, off):
    """A place that goes with the shoulder."""
    return p.glob('arm' + S)[1] / m.k + A(*off)


def path(m, side, times, goals, dirs, fronts, elbow=None):
    g = 1 if side == 'L' else -1

    def f(p, t):
        u = unit(kf(t, times, dirs)); fr = kf(t, times, fronts); fr = fr - u * (fr @ u); fr = fr if np.linalg.norm(fr) > .05 else A(0, .1, 1); q = kf(t, times, goals); m.grip(p, side, q, u, fr, elbow=elbow or (g * .65, -.45, -.9)); return A(*q), u
    return f


def vu_khi(m, C):
    k = m.k; J = m.J

    # ---- where the hands are when nothing happens
    def guard(p, t=0., up=0.):      # the shield arm, before the chest
        m.hand(p, 'L', near(p, m, 'L', (-.035, -.215 + up + .004 * wave(t), .325)), (.95, -.50, -.35), along=(-.66, .10, .75), palm=(-.75, -.10, -.66), curl=1.1)

    def kiem(p, t, mode):
        c = np.cos(TAU * t)
        if mode == 'run': m.grip(p, 'R', near(p, m, 'R', (-.15, -.31 + .03 * wave(t, 2), .05 + .15 * c)), (-.28, .36 + .06 * wave(t, 2), .88), (.1, -1, .4), elbow=(-.6, -.2, -1)); guard(p, 0, -.02 + .02 * wave(t, 2)); return
        if mode == 'walk': m.grip(p, 'R', near(p, m, 'R', (-.13, -.37 + .01 * wave(t, 2), .12 + .06 * c)), (-.22, .60, .77), (.1, -1, .4), elbow=(-.6, -.4, -1)); guard(p, 0, -.03 + .01 * wave(t, 2)); return
        m.grip(p, 'R', near(p, m, 'R', (-.105, -.335 + .004 * wave(t), .215)), (-.12, .74 + .010 * wave(t), .66), (.15, -.6, .75), elbow=(-.75, -.45, -.8))
        if mode == 'talk': q = wave(t, 1) * .5 + .5; m.hand(p, 'L', (.30 + .04 * wave(t, 2), 1.12 + .10 * q, .30 + .03 * wave(t, 3)), (.8, -.7, -.5), along=(.45, .15 + .3 * wave(t, 2), .8), palm=(-.35, .8, .1), curl=.3)
        else: guard(p, t)

    def nang(p, t, mode):       # on the shoulder
        c = np.cos(TAU * t); q = near(p, m, 'R', (-.030, -.235 + .004 * wave(t), .275)) + A(0, .012 * wave(t, 2), .02 * c) * (mode in ('walk', 'run')); u = unit(A(-.20, .82, -.60) + A(.0, .015, .02) * wave(t)); m.grip(p, 'R', q, u, (.2, .55, .75), elbow=(-.8, -.65, -.4))
        if mode == 'talk': w = wave(t, 1) * .5 + .5; m.hand(p, 'L', (.30 + .04 * wave(t, 2), 1.12 + .10 * w, .30 + .03 * wave(t, 3)), (.6, -.8, -.6), along=(.45, .15 + .3 * wave(t, 2), .8), palm=(-.35, .8, .1), curl=.3)
        elif mode == 'run': m.swing(p, t, 1, .9, 'L')
        else: m.grip(p, 'L', q - u * .235, u, (0, 0, 1), own=False, elbow=(.75, -.6, -.4))

    def dao(p, t, mode):
        c = np.cos(TAU * t)
        for S, g in (('R', -1), ('L', 1)):
            a = -g * c
            if mode == 'run': m.grip(p, S, near(p, m, S, (g * .13, -.31 + .03 * wave(t, 2), .05 - .15 * a)), (g * .12, .52, .85), (-g * .2, -1, .1), elbow=(g * .6, -.2, -1))
            elif mode == 'walk': m.grip(p, S, near(p, m, S, (g * .09, -.36, .13 - .08 * a)), (-g * .20, .60, .78), (-g * .2, -1, .2), elbow=(g * .7, -.3, -1))
            elif mode == 'talk' and S == 'L': m.grip(p, S, (.29 + .03 * wave(t, 2), 1.08 + .06 * wave(t), .30), (-.2, .35, .9), (-.2, -1, .2), elbow=(.7, -.5, -.8))
            else: m.grip(p, S, near(p, m, S, (g * .035, -.29 + .005 * wave(t, 1, .1 * g), .29 if S == 'R' else .33)), (-g * .38, .80, .46), (-g * .5, -.8, .3), elbow=(g * .8, -.5, -.7))

    def cung(p, t, mode):
        c = np.cos(TAU * t)
        if mode == 'run': m.grip(p, 'L', near(p, m, 'L', (.15, -.36 + .02 * wave(t, 2), .06 - .12 * c)), (.10, .30, .95), (.25, -1, .3), elbow=(.6, 0, -1)); m.swing(p, t, 1, 1., 'R'); return
        if mode == 'walk': m.grip(p, 'L', near(p, m, 'L', (.10, -.42, .13 - .04 * c)), (-.10, .72, .68), (.35, -.68, .7), elbow=(.7, -.4, -1)); m.swing(p, t, 0, .9, 'R'); return
        m.grip(p, 'L', near(p, m, 'L', (.075, -.375 + .004 * wave(t), .19)), (-.30, .88, .36), (.30, -.30, .9), elbow=(.8, -.5, -.8))
        if mode == 'talk': q = wave(t, 1) * .5 + .5; m.hand(p, 'R', (-.30 - .04 * wave(t, 2), 1.12 + .10 * q, .30 + .03 * wave(t, 3)), (-.6, -.8, -.6), along=(-.45, .15 + .3 * wave(t, 2), .8), palm=(.35, .8, .1), curl=.3)
        else: m.hand(p, 'R', near(p, m, 'R', (-.105, -.468 + .004 * wave(t), .055)), curl=.45)

    def gone(p, t):       # the thing he holds falls with him
        w = smooth(.2, .8, t); u = unit(A(-.2, .6, .6) * (1 - w) + A(-.9, .02, .5) * w)
        if t > .02: p.face('itemR', aim((0, 0, 1), (0, -1, 0), u, (0, .2, 1)))
    def pick(t, arms, S):
        """Down on one knee, a hand to the ground, up again."""
        w = pulse(t, 0, .42, .52, 1.); g = 1 if S == 'L' else -1; p = m.pose(); m.trunk(p, .62 * w, g * -.25 * w, 0, (.02 * g * w, -.012 - .30 * w, .02 * w), .22 * w, 0, 0, (.05 * w, 0, 0)); m.leg(p, 'L', .03, .10, yaw=.22); m.leg(p, 'R', .02, -.09 - .17 * w, .20 * w * (1 - w), .75 * w, yaw=.26); arms(p, t * 0, 'idle'); b = near(p, m, S, (g * .105, -.468, .055)); q = b * (1 - w) + A(g * .10, .16, .46) * w; m.hand(p, S, q, (g * .6, -.1, -1), along=A(g * .1, -1, .1 + .55 * w), palm=(-g, .2, -.2), curl=.35 + .5 * smooth(.40, .48, t)); return m.skirts(p)

    styles = dict(kiem=dict(turn=-.22, hipy=-.16, looky=.16, bend=.05, feet=((.03, .13), (.05, -.13)), shift=.0), nang=dict(turn=-.06, hipy=-.10, looky=.06, bend=.02, feet=((.05, .09), (.05, -.08)), shift=.01), dao=dict(turn=-.06, hipy=-.10, looky=.05, bend=.20, nod=-.12, feet=((.06, .15), (.07, -.14)), shift=0.), cung=dict(turn=-.05, hipy=-.05, looky=.05, feet=((.025, .06), (.02, -.05)), shift=.01))
    LAID = {'': dict(R=((-.50, .035, -.14), (-.55, 0, .83), None)), 'nang': dict(R=((-.50, .05, -.14), (-.55, 0, .83), (0, 1, 0))), 'kiem': dict(R=((-.42, .035, -.18), (-.35, 0, 1), (1, 0, 0))), 'dao': dict(R=((-.42, .03, -.18), (-.3, 0, 1), (1, 0, 0)), L=((.42, .03, -.18), (.3, 0, 1), (1, 0, 0))), 'cung': dict(L=((.44, .04, -.24), (.15, 0, 1), (1, 0, 0)))}      # by the fire, no edge towards it

    def resting(arms, st):      # bent low or on a seat: the weapon as he always carries it; on the seat a free left hand lies on the thigh
        def f(p, t, mode, g=0.):
            arms(p, t if mode != 'sneak' else t, 'walk' if mode == 'sneak' else 'idle')
            if mode == 'sit' and st in ('', 'nang'): lap(p, g, t)
        return f
    def lap(p, g, t):
        b = p.glob('armL')[1] / k + A(.115, -.468, .055); R, q = p.glob('shinL'); R2, q2 = p.glob('thighL'); on = (q * .72 + q2 * .28) / k + A(.0, .098, .02); m.hand(p, 'L', b * (1 - g) + on * g + A(.04, .03, 0) * 4 * g * (1 - g), (.8, -.2, -.8), along=unit(A(.05, -1, .1) * (1 - g) + A(-.15, -.12, 1) * g), palm=unit(A(-1, 0, 0) * (1 - g) + A(0, -1, -.1) * g), curl=.42 * (1 - g) + .22 * g)
    was = m.o; walks = dict(m.sk.meta['speed'])
    for st, arms in (('kiem', kiem), ('nang', nang), ('dao', dao), ('cung', cung)):
        m.o = styles[st]; N = Named(C, '_' + st); lean = dict(kiem=.07, nang=.05, dao=.14, cung=.05)[st]
        common(m, N, arms, None, dict(stride=.70, lift=.09, lean=lean), dict(speed=4.7, stride=.92, lean=dict(nang=.20).get(st, .27)), wspeed=1.55); flinch(m, N, arms); low_and_sit(m, N, resting(arms, st), LAID[st]); N.bake('pick', lambda t, arms=arms, st=st: pick(t, arms, 'R' if st == 'cung' else 'L'), .85, False, marks=dict(strike=.42)); guc.bake(m, C, arms, st)
    m.o = was; m.sk.meta['speed'] = walks

    def spear(p, t, mode): m.grip(p, 'R', (-.335, 1.16, .20), (-.02, 1, .035), elbow=(-.7, -.6, -.6))
    def staff(p, t, mode, g=0.):      # the spear stands on the ground beside him
        if mode == 'sneak': m.grip(p, 'R', near(p, m, 'R', (-.09, -.36 + .01 * wave(t, 2), .10 + .05 * np.cos(TAU * t))), (.06, .30, .95), (0, 1, 0), elbow=(-.7, -.1, -1)); m.swing(p, t, 0, .7, 'L'); return
        if mode == 'crouch': m.grip(p, 'R', near(p, m, 'R', (-.09, -.36, .12)), (.06, .34 + .006 * wave(t), .94), (0, 1, 0), elbow=(-.7, -.1, -1)); m.hand(p, 'L', near(p, m, 'L', (.10, -.42, .16)), curl=.45); return
        m.grip(p, 'R', A(-.335 + .03 * g, 1.16 - .40 * g, .20 - .12 * g), (-.02, 1, .035), elbow=(-.7, -.6, -.6)); G, o = p.glob('itemR'); set_down(p, 'R', G, o + A(0, .40 * g, 0) * k); lap(p, g, t)      # his hand slides down the shaft
    low_and_sit(m, C, staff, LAID[''])
    guc.bake(m, C, spear); guc.bake(m, C, spear, 'tay'); C.bake('pick', lambda t: pick(t, spear, 'L'), .85, False, marks=dict(strike=.42))

    # ---- one hand: a slash down across, one back, and the point
    N0 = row(.05, -.22, 0, (0, -.012, 0), 0, -.16, (0, .16), (.03, .13, 0, 0), (.05, -.13, 0, 0)); H0 = lambda S='R': None
    base = m.pose(); m.trunk(base, .05, -.22, 0, (0, -.012, 0), 0, -.16, 0, (0, .16, 0)); g0 = near(base, m, 'R', (-.105, -.335, .215)); d0 = (-.12, .74, .66); f0 = (.15, -.6, .75)

    def blow(name, secs, times, rows, goals, dirs, fronts, left, marks, rest=(None, None), side='R', elbow=None, tail=''):
        h = path(m, side, times, goals, dirs, fronts, elbow)
        def hands(p, t): q = h(p, t); left(p, t, *q)
        act(m, C, name, secs, times, rows, hands, marks=marks)
    shield = lambda p, t, q, u: guard(p, 0, -.03)
    T1 = [0, .24, .40, .54, .76, 1]
    blow('slash1', .60, T1, [N0, row(-.02, -.80, .05, (-.03, -.05, -.05), 0, -.35, (0, .72), (.03, .15, 0, 0), (.06, -.18, 0, 0)), row(.16, .10, 0, (0, -.10, .12), .05, .1, (0, -.05), (.04, .36, 0, 0), (.05, -.20, 0, .35)), row(.20, .62, 0, (.02, -.11, .15), .05, .3, (0, -.5), (.04, .38, 0, 0), (.05, -.20, 0, .5)), row(.10, .2, 0, (0, -.05, .06), 0, .05, (0, -.1), (.04, .26, 0, 0), (.05, -.16, 0, .2)), N0],
         [g0, (-.40, 1.50, -.06), (-.13, 1.24, .56), (.22, .96, .36), (-.12, 1.02, .34), g0], [d0, (-.25, .72, -.65), (-.42, .30, .86), (.72, -.42, .55), (.25, .30, .9), d0], [f0, (.30, .55, .78), (.85, -.50, .10), (.45, -.55, -.7), (.6, -.6, .3), f0], shield, dict(strike=.23))
    blow('slash2', .58, T1, [N0, row(.08, .66, -.03, (.03, -.06, 0), 0, .28, (0, -.52), (.04, .20, 0, 0), (.05, -.14, 0, .1)), row(.14, -.05, 0, (0, -.10, .12), .05, .0, (0, .05), (.04, .36, 0, 0), (.05, -.20, 0, .35)), row(.08, -.72, .03, (-.02, -.09, .12), .02, -.3, (0, .6), (.04, .38, 0, 0), (.05, -.20, 0, .3)), row(.06, -.45, 0, (0, -.04, .05), 0, -.2, (0, .35), (.04, .24, 0, 0), (.05, -.16, 0, .1)), N0],
         [g0, (.20, 1.26, .26), (-.10, 1.20, .60), (-.56, 1.18, .24), (-.40, 1.08, .24), g0], [d0, (.88, .36, -.10), (.30, .06, .95), (-.90, .12, .38), (-.6, .45, .65), d0], [f0, (0, .1, 1), (-1, .05, .1), (-.4, -.05, -.9), (-.5, -.6, .3), f0], shield, dict(strike=.23), elbow=(-.7, -.25, -.9))
    blow('stab', .62, [0, .26, .42, .54, .78, 1], [N0, row(.02, -.85, 0, (-.02, -.07, -.10), 0, -.40, (0, .82), (.03, .14, 0, 0), (.06, -.22, 0, 0)), row(.24, .30, 0, (0, -.15, .20), .10, .25, (-.1, -.3), (.05, .54, 0, 0), (.05, -.28, 0, .6)), row(.26, .40, 0, (0, -.16, .24), .10, .30, (-.1, -.4), (.05, .58, 0, 0), (.05, -.28, 0, .7)), row(.10, .0, 0, (0, -.07, .09), 0, 0, (0, 0), (.04, .32, 0, 0), (.05, -.18, 0, .25)), N0],
         [g0, (-.36, 1.24, -.14), (-.08, 1.32, .74), (-.06, 1.33, .82), (-.16, 1.10, .36), g0], [d0, (.10, .10, 1), (.02, .03, 1), (.02, .04, 1), (.02, .45, .9), d0], [f0, (.2, -1, .1), (.6, -1, 0), (.6, -1, 0), (.2, -.8, .5), f0], shield, dict(strike=.25))

    p = m.pose(); m.trunk(p, .05, -.22, 0, (0, -.012, 0), 0, -.16, 0, (0, .16, 0)); guard(p); G, a_ = p.glob('foreL'); b_ = p.glob('handL')[1]; f_ = unit(b_ - a_); n_ = np.cross((0, 1, 0), f_); n_ = unit(n_ if n_[0] > 0 else -n_); y_ = np.cross(f_, n_); y_ = unit((y_ if y_[1] > 0 else -y_) * .55 + A(0, 1, 0)); y_ = unit(y_ - n_ * (y_ @ n_)); B = G.T @ np.stack([np.cross(y_, n_), y_, n_], 1)
    m.sk.meta['shield'] = [*B.T.ravel().round(4).tolist(), *(G.T @ ((b_ - a_) * .52 + n_ * .060)).round(4).tolist()]      # upright before him while he stands on guard

    # ---- two hands: a wide swing, a blow from over the head, and a turn from below
    M0 = row(.02, -.06, 0, (.01, -.012, 0), 0, -.10, (0, .06), (.05, .09, 0, 0), (.05, -.08, 0, 0)); base = m.pose(); m.trunk(base, .02, -.06, 0, (.01, -.012, 0), 0, -.10, 0, (0, .06, 0)); h0 = near(base, m, 'R', (-.030, -.235, .275)); u0 = (-.20, .82, -.60); w0 = (.2, .55, .75)
    both = lambda p, t, q, u: m.grip(p, 'L', q - u * .235, u, (0, 0, 1) if abs(u[2]) < .8 else (0, 1, 0), own=False, elbow=(.6, -.5, -.7), curl=1.25)
    T2 = [0, .30, .46, .60, .80, 1]
    blow('swing', .98, T2, [M0, row(.05, -.90, .04, (-.04, -.09, -.05), 0, -.45, (0, .9), (.06, .12, 0, 0), (.09, -.22, 0, 0)), row(.18, .20, 0, (.0, -.14, .10), .04, .15, (0, -.15), (.07, .38, 0, 0), (.08, -.22, 0, .35)), row(.14, 1.00, -.04, (.03, -.12, .10), .03, .55, (0, -.8), (.07, .38, 0, 0), (.08, -.20, 0, .6)), row(.08, .35, 0, (.01, -.05, .05), 0, .15, (0, -.2), (.06, .24, 0, 0), (.06, -.14, 0, .2)), M0],
         [h0, (-.34, 1.24, -.02), (-.02, 1.08, .52), (.38, 1.20, .26), (-.03, 1.12, .44), h0], [u0, (-.72, .52, -.46), (-.45, -.05, .90), (.80, .36, -.42), (.10, .95, .1), u0], [w0, (-.3, .2, .95), (1, -.05, .3), (-.3, 0, -.95), (.7, .2, .5), w0], both, dict(strike=.42))
    blow('smash', 1.10, [0, .34, .50, .62, .82, 1], [M0, row(-.28, -.10, 0, (0, -.03, -.05), -.05, -.05, (.15, 0), (.05, .16, 0, 0), (.06, -.14, 0, 0)), row(.52, .04, 0, (0, -.24, .13), .22, 0, (-.05, 0), (.08, .40, 0, 0), (.08, -.24, 0, .55)), row(.56, .04, 0, (0, -.26, .13), .22, 0, (-.05, 0), (.08, .40, 0, 0), (.08, -.24, 0, .55)), row(.22, 0, 0, (0, -.10, .06), .06, 0, (0, 0), (.06, .26, 0, 0), (.06, -.16, 0, .2)), M0],
         [h0, (-.12, 1.84, .02), (-.11, .76, .60), (-.11, .74, .59), (-.20, 1.10, .46), h0], [u0, (-.06, .62, -.78), (.24, -.54, .81), (.24, -.57, .79), (.02, .85, .42), u0], [w0, (0, .75, .66), (0, -.93, -.36), (0, -.93, -.36), (0, .1, 1), w0], both, dict(strike=.545))
    blow('rise', .92, T2, [M0, row(.30, .75, 0, (.04, -.16, .02), .05, .30, (0, -.6), (.07, .16, 0, 0), (.08, -.16, 0, .1)), row(.12, -.10, 0, (0, -.12, .10), .03, 0, (0, .1), (.07, .36, 0, 0), (.08, -.20, 0, .35)), row(-.10, -.75, .03, (-.03, -.05, .08), -.03, -.35, (.05, .65), (.06, .36, 0, 0), (.08, -.20, 0, .3)), row(.0, -.30, 0, (0, -.03, .03), 0, -.15, (0, .2), (.06, .20, 0, 0), (.06, -.12, 0, .1)), M0],
         [h0, (.26, .84, .30), (-.04, 1.10, .56), (-.34, 1.62, .20), (-.22, 1.40, .26), h0], [u0, (.72, -.62, .30), (.18, -.02, .98), (-.55, .82, -.10), (-.35, .85, -.4), u0], [w0, (.1, .3, 1), (-.75, .65, 0), (-.5, -.2, -.85), (0, .4, .8), w0], both, dict(strike=.40))

    # ---- a knife in each hand
    D0 = row(.20, -.06, 0, (0, -.012, 0), 0, -.10, (-.12, .05), (.06, .15, 0, 0), (.07, -.14, 0, 0)); base = m.pose(); m.trunk(base, .20, -.06, 0, (0, -.012, 0), 0, -.10, 0, (-.12, .05, 0)); r0 = near(base, m, 'R', (-.035, -.29, .29)); l0 = near(base, m, 'L', (.035, -.29, .33)); du = lambda g: (-g * .38, .80, .46); df = lambda g: (-g * .5, -.8, .3)

    def pair(name, secs, times, rows, Rg, Rd, Rf, Lg, Ld, Lf, marks):
        a, b = path(m, 'R', times, Rg, Rd, Rf), path(m, 'L', times, Lg, Ld, Lf); act(m, C, name, secs, times, rows, lambda p, t: (a(p, t), b(p, t)), marks=marks)
    T3 = [0, .20, .38, .52, .74, 1]; still = lambda g, q, n=6: ([q] * n, [du(g)] * n, [df(g)] * n)
    lg = lambda: ([l0, (.24, 1.12, .20), (.26, 1.08, .10), (.28, 1.06, .06), (.24, 1.06, .22), l0], [du(1)] * 6, [df(1)] * 6); rg = lambda: ([r0, (-.24, 1.12, .20), (-.26, 1.08, .10), (-.28, 1.06, .06), (-.24, 1.06, .22), r0], [du(-1)] * 6, [df(-1)] * 6)
    pair('cut1', .44, T3, [D0, row(.12, -.60, 0, (-.02, -.05, 0), 0, -.3, (0, .55), (.06, .18, 0, 0), (.07, -.16, 0, 0)), row(.26, .30, 0, (0, -.11, .14), .05, .15, (-.1, -.2), (.06, .40, 0, 0), (.07, -.18, 0, .35)), row(.28, .55, 0, (.01, -.12, .15), .05, .25, (-.1, -.45), (.06, .40, 0, 0), (.07, -.18, 0, .45)), row(.22, .15, 0, (0, -.06, .06), 0, .05, (-.1, -.1), (.06, .26, 0, 0), (.07, -.15, 0, .15)), D0],
         [r0, (-.34, 1.46, .02), (-.06, 1.24, .58), (.22, 1.02, .40), (-.08, 1.06, .36), r0], [du(-1), (-.2, .8, -.55), (-.05, .28, .95), (.72, -.35, .6), (.3, .4, .85), du(-1)], [df(-1), (.4, .5, .75), (.85, -.5, .1), (.5, -.6, -.6), (.5, -.8, .3), df(-1)], *lg(), dict(strike=.16))
    pair('cut2', .44, T3, [D0, row(.14, .55, 0, (.02, -.06, .02), 0, .28, (0, -.5), (.06, .20, 0, 0), (.07, -.16, 0, .1)), row(.26, -.30, 0, (0, -.11, .14), .05, -.1, (-.1, .25), (.06, .40, 0, 0), (.07, -.18, 0, .35)), row(.28, -.60, 0, (-.01, -.12, .15), .05, -.25, (-.1, .5), (.06, .40, 0, 0), (.07, -.18, 0, .3)), row(.22, -.2, 0, (0, -.06, .06), 0, -.1, (-.1, .15), (.06, .26, 0, 0), (.07, -.15, 0, .1)), D0],
         *rg(), [l0, (.34, 1.46, .02), (.06, 1.24, .58), (-.22, 1.02, .40), (.08, 1.06, .36), l0], [du(1), (.2, .8, -.55), (.05, .28, .95), (-.72, -.35, .6), (-.3, .4, .85), du(1)], [df(1), (-.4, .5, .75), (-.85, -.5, .1), (-.5, -.6, -.6), (-.5, -.8, .3), df(1)], dict(strike=.16))
    pair('cut3', .66, [0, .26, .42, .56, .78, 1], [D0, row(-.08, 0, 0, (0, -.03, -.06), -.03, 0, (.05, 0), (.06, .16, 0, 0), (.07, -.18, 0, 0)), row(.34, 0, 0, (0, -.17, .20), .10, 0, (-.15, 0), (.07, .50, 0, 0), (.07, -.24, 0, .6)), row(.36, 0, 0, (0, -.18, .22), .10, 0, (-.15, 0), (.07, .52, 0, 0), (.07, -.24, 0, .65)), row(.24, 0, 0, (0, -.08, .09), .02, 0, (-.1, 0), (.06, .30, 0, 0), (.07, -.16, 0, .2)), D0],
         [r0, (-.42, 1.50, .06), (.04, 1.16, .62), (.30, 1.00, .40), (-.06, 1.06, .36), r0], [du(-1), (-.55, .75, -.35), (.25, .22, .94), (.88, -.25, .4), (.3, .4, .85), du(-1)], [df(-1), (.5, .3, .8), (.9, -.45, .1), (.3, -.5, -.8), (.5, -.8, .3), df(-1)],
         [l0, (.42, 1.46, .06), (-.04, 1.27, .58), (-.30, 1.12, .38), (.06, 1.06, .36), l0], [du(1), (.55, .75, -.35), (-.25, .22, .94), (-.88, -.25, .4), (-.3, .4, .85), du(1)], [df(1), (-.5, .3, .8), (-.9, -.45, .1), (-.3, -.5, -.8), (-.5, -.8, .3), df(1)], dict(strike=.24, strike2=.30))

    # ---- the bow: side on, the string to the cheek
    B0 = row(0, -.05, 0, (.01, -.012, 0), 0, -.05, (0, .05), (.025, .06, 0, 0), (.02, -.05, 0, 0)); base = m.pose(); m.trunk(base, 0, -.05, 0, (.01, -.012, 0), 0, -.05, 0, (0, .05, 0)); b0 = near(base, m, 'L', (.075, -.375, .19)); a0 = near(base, m, 'R', (-.105, -.468, .055)); T4 = [0, .20, .50, .60, .68, .84, 1]; X = row(-.02, -.92, 0, (0, -.05, .02), 0, -.42, (0, 1.20), (.03, .20, 0, 0), (.08, -.20, 0, 0)); Y = row(.0, -.60, 0, (0, -.03, .01), 0, -.28, (0, .75), (.03, .14, 0, 0), (.05, -.14, 0, 0))
    hold = path(m, 'L', T4, [b0, (.10, 1.24, .48), (.045, 1.40, .66), (.045, 1.40, .66), (.045, 1.385, .67), (.09, 1.20, .48), b0], [(-.30, .88, .36), (-.10, 1, .10), (.06, 1, 0), (.06, 1, 0), (.06, 1, .05), (-.1, .98, .15), (-.30, .88, .36)], [(.30, -.30, .9), (.05, 0, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1), (.1, -.1, 1), (.30, -.30, .9)], (.75, -.65, -.1))

    def draw(p, t): hold(p, t); q = kf(t, T4, [a0, (.03, 1.26, .36), (-.045, 1.425, .055), (-.045, 1.425, .050), (-.16, 1.43, -.06), (-.26, 1.10, .10), a0]); w = pulse(t, .04, .18, .74, .98); m.hand(p, 'R', q, (-.9, .35 * w - .3 * (1 - w), -.7), along=unit(A(0, -1, .1) * (1 - w) + A(.18, -.05, 1) * w), palm=unit(A(1, 0, 0) * (1 - w) + A(.55, -.75, .1) * w), curl=.45 + .75 * pulse(t, .12, .18, .59, .62))
    act(m, C, 'shoot', .92, T4, [B0, Y, X, X, X, Y, B0], draw, marks=dict(nock=.17, strike=.56))
    T5 = [0, .26, .50, .62, .70, .86, 1]; Z = row(-.10, -.92, .10, (0, -.16, -.03), 0, -.42, (-.1, 1.20), (.03, .28, 0, 0), (.08, -.24, 0, 0))
    act(m, C, 'volley', 1.10, T5, [B0, Y, Z, Z, Z, Y, B0], lambda p, t: draw(p, np.interp(t, T5, T4)), marks=dict(nock=.26, strike=.70))

    # ---- the staff: the light goes out over the head, or down into the ground
    G0 = row(0, -.10, 0, (.02, -.01, 0), 0, -.12, (0, .10), (.03, .10, 0, 0), (.02, -.09, 0, 0)); s0 = (-.335, 1.16, .20); sd = (-.02, 1, .035)
    free = lambda keys, T: (lambda p, t, q, u: m.hand(p, 'L', kf(t, T, keys), (.7, -.5, -.7), along=unit(kf(t, T, [(.1, -1, .1), (.2, .3, 1), (.1, .7, 1), (.1, .7, 1), (.2, -.4, .8), (.1, -1, .1)])), palm=unit(kf(t, T, [(-1, 0, 0), (-.4, -.5, .6), (0, -.6, 1), (0, -.6, 1), (-.7, -.4, .4), (-1, 0, 0)])), curl=.25))
    bl = near(base, m, 'L', (.115, -.468, .055)); T6 = [0, .28, .46, .60, .80, 1]
    blow('cast', .80, T6, [G0, row(-.12, -.45, 0, (-.02, -.03, -.06), 0, -.2, (.05, .45), (.03, .14, 0, 0), (.04, -.16, 0, 0)), row(.16, .16, 0, (0, -.10, .13), .05, .1, (0, -.1), (.04, .36, 0, 0), (.04, -.18, 0, .35)), row(.18, .2, 0, (0, -.11, .14), .05, .1, (0, -.15), (.04, .36, 0, 0), (.04, -.18, 0, .4)), row(.08, 0, 0, (0, -.05, .05), 0, 0, (0, 0), (.03, .22, 0, 0), (.03, -.13, 0, .1)), G0],
         [s0, (-.40, 1.34, .02), (-.20, 1.26, .52), (-.20, 1.24, .54), (-.30, 1.18, .32), s0], [sd, (-.18, .95, -.42), (.10, .74, .70), (.10, .70, .74), (0, .95, .3), sd], [(0, 0, 1)] * 6, free([bl, (.22, 1.20, .30), (.16, 1.38, .58), (.16, 1.38, .58), (.26, 1.10, .34), bl], T6), dict(strike=.37))
    blow('raise', 1.10, T6, [G0, row(.10, -.10, 0, (0, -.08, 0), .05, 0, (-.1, .1), (.04, .14, 0, 0), (.04, -.12, 0, .1)), row(-.20, .10, 0, (0, .0, .02), -.05, 0, (.2, 0), (.04, .20, 0, 0), (.04, -.12, 0, .2)), row(-.22, .10, 0, (0, .0, .02), -.05, 0, (.2, 0), (.04, .20, 0, 0), (.04, -.12, 0, .2)), row(.0, 0, 0, (0, -.03, 0), 0, 0, (0, 0), (.03, .15, 0, 0), (.03, -.11, 0, .1)), G0],
         [s0, (-.24, 1.06, .34), (-.16, 1.72, .26), (-.16, 1.73, .26), (-.28, 1.30, .26), s0], [sd, (.05, 1, .12), (.04, 1, .16), (.04, 1, .16), (0, 1, .1), sd], [(0, 0, 1)] * 6, free([bl, (.18, 1.04, .34), (.42, 1.62, .22), (.44, 1.64, .20), (.32, 1.20, .24), bl], T6), dict(strike=.50))

    # ---- the spear's third blow: up in the air and down
    def twain(p, t, q, u): w = pulse(t, .02, .2, .64, .98); rel = near(p, m, 'L', (.14, -.44, .06)); c = q - u * .27; m.grip(p, 'L', c * w + rel * (1 - w) + A(.05, .02, .14) * np.sin(PI * w), u * w + A(0, .3, 1) * (1 - w), (0, 1, 0) if abs(u[1]) < .8 else (0, 0, 1), own=False, elbow=(.5, -.6, -.7), curl=.5 + .75 * w)
    blow('slam', .96, [0, .32, .48, .60, .80, 1], [G0, row(-.26, -.20, 0, (0, .10, .02), -.05, -.1, (.15, .1), (.04, .20, .16, .3), (.05, -.10, .10, .5)), row(.48, .06, 0, (0, -.24, .16), .2, 0, (-.05, 0), (.07, .44, 0, 0), (.06, -.22, 0, .55)), row(.52, .06, 0, (0, -.26, .16), .2, 0, (-.05, 0), (.07, .44, 0, 0), (.06, -.22, 0, .55)), row(.2, 0, 0, (0, -.10, .07), .05, 0, (0, 0), (.05, .28, 0, 0), (.04, -.15, 0, .2)), G0],
         [s0, (-.16, 1.80, .02), (-.12, .80, .53), (-.12, .78, .53), (-.27, 1.14, .38), s0], [sd, (-.05, .50, -.86), (.24, -.20, .94), (.24, -.21, .94), (.06, .85, .5), sd], [(0, 0, 1), (0, .85, .5), (0, -.97, -.2), (0, -.97, -.2), (0, .2, 1), (0, 0, 1)], twain, dict(strike=.46))

    # ---- the hand bell, for those who have no shaft to strike the ground with
    def ring(S, arms, st):
        g = 1 if S == 'L' else -1; o = m.o; T = [0, .30, .46, .58, .70, .84, 1]

        def fn(t):
            w = pulse(t, 0, .26, .78, 1.); p = m.pose(); b = kf(t, T, [0, -.12, .06, -.04, .05, 0, 0]); m.trunk(p, styles[st].get('bend', 0) + b, styles[st].get('turn', 0) * (1 - w) - g * .12 * w, 0, (0, -.012 - .03 * w, .02 * w), 0, 0, 0, (.16 * w, g * .10 * w, 0)); f = styles[st]['feet']; m.leg(p, 'L', *f[0], yaw=.22); m.leg(p, 'R', *f[1], yaw=.3); arms(p, t * 0, 'idle')
            a = kf(t, T, [0, .75, -.75, .62, -.45, .15, 0]) * w; e = near(p, m, S, (g * .115, -.40, .14)); q = e * (1 - w) + A(g * (.24 + .06 * a), 1.66, .24) * w; m.grip(p, S, q, (-g * a, 1, .10), (0, 0, 1), elbow=(g * .9, -.4, -.4)); return m.skirts(p)
        C.bake('bell_' + st, fn, 1.05, False, marks=dict(strike=.46 * 1.05))
    ring('L', kiem, 'kiem'); ring('L', nang, 'nang'); ring('L', dao, 'dao'); ring('R', cung, 'cung')
