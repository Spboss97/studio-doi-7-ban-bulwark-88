"""The second body of the Nameless King (nhan-vat/trum_10_2.res): the shell has cracked and the sun he put out burns through it.
Behind him the wheel is a black sun with its corona, ten bells go round before it, and the swords of ten names stand out from his back like wings.
Same bones and same moves as the first body (boss_10.py calls what is here when TWO is set); only the ten blades have bones of their own, and fold() keeps them out of his arms' way."""
from bosses import *
from beasts import _orb
from giap import *

FIRE, WHITE_, DEEP = 'ff5a12', 'ffb648', 'b01a06'
NB = 5; TURN = np.radians([24, 47, 69, 90, 110]); LONG = (.70, .84, .90, .78, .60); ROOT = .47      # five blades a side: how far round from upright, how long, how far from the middle


def heat(p, t, a=WHITE_, b=FIRE, c=DEEP, glow=.42):
    """Colours a flame from its root (t 0) to its tip (t 1)."""
    t = np.clip(np.asarray(t), 0, 1)[:, None]; p.stuff[:] = GLOW; p.col = np.where(t < .4, hexc(a) + (hexc(b) - hexc(a)) * t / .4, hexc(b) + (hexc(c) - hexc(b)) * (t - .4) / .6); p.glow = np.full(len(p.v), glow) * (1 - .45 * t[:, 0]); return p


def tongue(a, d, side, L, r, wave_=.25, n=14, sides=7, ref=None, glow=.42):
    """One tongue of fire from a along d, swaying to side."""
    a, d, side = A(*a), unit(A(*d)), A(*side); t = np.linspace(0, 1, n); P = a + d * L * t[:, None] + side * (L * wave_ * np.sin(t * 4.6) * t ** .8)[:, None]; w = r * (np.sin(np.pi * np.clip(t * .82 + .18, 0, 1)) ** .8) * (1 - t) ** .35 + r * .02
    p = tube(P, np.stack([w * .62, w], 1), sides, ref=side if ref is None else ref, stuff=GLOW, col=hexc(FIRE), glow=1.); return heat(p, ((p.v - a) @ d) / L, glow=glow)


def ember(p, a, b, from_=.45, glow=.8):
    """Makes the far end of a spike red hot."""
    a, b = A(*a), A(*b); t = np.clip(((p.v - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); e = smooth(from_, .95, t)[:, None]; p.col = p.col * (1 - e) + hexc(FIRE) * e; p.glow = np.maximum(p.glow, e[:, 0] * glow * .35); return p


def wheel(HC, k, sk, M, thorn, bell_, coal, gold):
    """The black sun: a disc of night that cracks, its corona, ten rays of gold; before it ten bells that go round the other way."""
    g = np.random.default_rng(10); D = lambda b: A(np.sin(b), np.cos(b), 0); X = lambda b: A(np.cos(b), -np.sin(b), 0); q = []
    disc = lathe([(0, .020), (.120, .019), (.230, .015), (.288, .008), (.298, 0), (.288, -.008), (.230, -.015), (0, -.020)], 96, stuff=GLOW, col=hexc('050206'), glow=.05).map(rot((1, 0, 0), PI / 2), (0, 0, 0), k); q.append(disc)

    def ring(r, th, st, col, gl=0., zz=0., a0=0., a1=TAU, s=9, off=(0, 0, 0), tw=0):
        full = a1 - a0 > TAU - 1e-6; n = int(120 * (a1 - a0) / TAU) + 2; a = np.linspace(a0, a1, n, endpoint=not full); e = 1 if full else np.clip(np.minimum(a - a0, a1 - a) / .05, .12, 1)
        return tube((np.stack([np.sin(a) * r, np.cos(a) * r, 0 * a + zz], 1) + A(*off)) * k, (np.stack([0 * a + th, 0 * a + th], 1) * (1 + (.25 * np.sin(a * tw) if tw else 0 * a))[:, None] * np.reshape(np.ones(n) * e, (-1, 1))) * k, s, ref=np.stack([np.sin(a), np.cos(a), 0 * a], 1), closed=full, stuff=st, col=hexc(col) if isinstance(col, str) else col, glow=gl, edge=.4)
    q += [ring(.303, .0105, GLOW, WHITE_, .60), ring(.321, .0060, GLOW, FIRE, .5)]
    for j in range(5):      # the old wheel has burst into five pieces that still go round together
        a0 = j / 5 * TAU + .07; a1 = a0 + TAU / 5 - .16; mid = D((a0 + a1) / 2); o = mid * (.010 + .012 * (j % 2)); q += [ring(.352, .0165, METAL, coal * 1.7, a0=a0, a1=a1, off=o), ring(.371, .0050, METAL, gold, zz=.004, a0=a0 + .02, a1=a1 - .02, off=o, tw=80), ring(.334, .0046, METAL, gold, zz=.006, a0=a0 + .02, a1=a1 - .02, off=o)]
        for e in (a0, a1): q.append(_orb(D(e) * .352 * k + o * k, .0150 * k, 12, (1, 1, 1), stuff=GLOW, col=hexc(FIRE), glow=.9))
    for i in range(50):      # the corona: tongues that all lean one way
        b = i / 50 * TAU + g.normal() * .02; L = (.24 if i % 5 == 0 else .15) * g.uniform(.80, 1.15); d = unit(D(b) + X(b) * .35); q.append(tongue(D(b) * .318 * k + P0(0, 0, -.012 + .010 * (i % 2)) * k, d, X(b), L * k, (.020 if i % 5 == 0 else .0145) * k, .16, 16, 7, ref=X(b)))
    for i in range(10):
        b = (i + .5) / 10 * TAU; L = .25 if i % 2 == 0 else .21; q.append(thorn(D(b) * .345 * k, D(b) * (.345 + L * .5) * k, D(b) * (.345 + L) * k, .0230 * k, 18, 10, gold, .5, .25)); q.append(_orb(D(b) * .352 * k + P0(0, 0, .015) * k, .0125 * k, 12, (1, 1, .8), stuff=GLOW, col=hexc('ff2a18'), glow=.9))
    for i in range(11):      # the night itself tears
        b = i / 11 * TAU + g.uniform(-.15, .15); r = .292; pts = []
        while r > g.uniform(.10, .19): pts.append(D(b) * r + P0(0, 0, np.interp(r, [0, .12, .23, .288, .298], [.020, .019, .015, .008, .001]) + .0006)); r -= g.uniform(.022, .040); b += g.normal() * .13
        if len(pts) > 2: n = len(pts); w = np.linspace(.0046, .0006, n); q += [tube(np.array(pts) * [1, 1, z] * k, np.stack([w * .5, w], 1) * k, 6, ref=A(0, 0, 1), stuff=GLOW, col=hexc(FIRE), glow=.5) for z in (1, -1)]
    M.add(join(q).map(None, HC), 'quang', soft=0); q = [ring(.222, .0036, METAL, gold, zz=.034, tw=40), ring(.150, .0024, GLOW, FIRE, .45, .032, s=6)]
    for i in range(10): b = i / 10 * TAU; q.append(bell_(.030 * k).map(np.stack([X(b), D(b), A(0, 0, 1)], 1) @ np.diag([1, 1, 1.]), (D(b) * .196 + P0(0, 0, .036)) * k)); q.append(_orb((D(b) * .178 + P0(0, 0, .036)) * k, .0065 * k, 9, (1, 1, 1), stuff=GLOW, col=hexc(WHITE_), glow=1.)); q.append(thorn(D(b + TAU / 20) * .222 * k + P0(0, 0, .034) * k, D(b + TAU / 20) * .236 * k + P0(0, 0, .034) * k, D(b + TAU / 20) * .258 * k + P0(0, 0, .034) * k, .0075 * k, 7, 7, gold, .6))
    M.add(join(q).map(None, HC), 'quang2', soft=0)


def P0(x, y, z): return A(x, y, z)


def blades(BC, k, sk, M, thorn, coal, gold, pad):
    """Ten swords that nobody holds, five on each side of his back. Each hangs from a bone of its own."""
    for S, e in (('L', 1), ('R', -1)):
        for j in range(NB): d = A(e * np.sin(TURN[j]), np.cos(TURN[j]), -.10); o = BC + unit(d) * ROOT * k; sk.add('luoi%d%s' % (j, S), 'chest', o, o + unit(d) * .3 * k, .03)
    pad(sk, M)
    for j in range(NB):
        d = unit(A(np.sin(TURN[j]), np.cos(TURN[j]), -.10)); x = unit(np.cross(A(0, 0, 1), d)); z = np.cross(d, x); o = BC + d * ROOT * k; L = LONG[j]; T = np.stack([x, d, z], 1); q = []; y = np.linspace(0, 1, 46); w = np.interp(y, [0, .05, .16, .30, .72, .88, 1.], [.020, .034, .029, .033, .040, .030, 0.]); w = ndimage.gaussian_filter1d(w, 1.); w[-1] = .0004; bend_ = -.020 * np.sin(y * PI * .9) * L      # a little curved, their backs to heaven
        C_ = np.stack([bend_, y * L, 0 * y], 1) * k; b = tube(C_, np.stack([.0090 * np.sqrt(np.clip(w / .036, 0, 1)), w], 1) * k, 14, ref=A(0, 0, 1), shape=lambda a: .55 + .45 * np.abs(np.cos(a)) ** .5 if False else 1 + 0 * a, stuff=METAL, col=coal * 1.5, edge=.3); t = b.v[:, 1] / (L * k); lat = np.abs(b.v[:, 0] - np.interp(t, y, bend_) * k) / np.maximum(np.interp(t, y, w) * k, 1e-6); hot = smooth(.62, .97, lat)[:, None] * smooth(.02, .10, t)[:, None]; b.col = b.col * (1 - hot) + hexc(FIRE) * hot; b.glow = np.maximum(b.glow, hot[:, 0] * .30); q.append(b)
        s_ = slice(4, 40); q += [tube(C_[s_] + A(0, 0, zz * .0088 * k), np.stack([np.interp(y[s_], [0, .5, 1], [.0014, .0022, .0006]), np.interp(y[s_], [0, .5, 1], [.0040, .0062, .0010])], 1) * k, 6, ref=A(0, 0, 1), stuff=GLOW, col=hexc(WHITE_), glow=.5) for zz in (1, -1)]
        q += [thorn(P0(0, 0, 0), P0(s * .050, -.004, 0) * k, P0(s * .082, .038, 0) * k, .0125 * k, 14, 9, gold, .8) for s in (1, -1)] + [_orb((0, 0, 0), .0185 * k, 16, (1, 1, .9), stuff=GLOW, col=hexc(FIRE), glow=.6), tube(P0(0, 1, 0)[None] * np.linspace(-.012, -.115, 8)[:, None] * k, .0095 * k, 9, stuff=LEATHER, col=hexc('2a1216')), _orb(P0(0, -.125, 0) * k, .0150 * k, 12, (1, 1, 1), stuff=METAL, col=gold)]
        q += [tongue(P0(bend_[i] / 1. + s * w[i] * .85, y[i] * L, 0) * k, (s * .55, 1, 0), (1, 0, 0), .075 * k, .0085 * k, .10, 9, 6, ref=A(0, 0, 1)) for i, s in ((8, 1), (15, -1), (22, 1), (29, -1), (35, 1))]
        M.add(join(q).map(T, o), 'luoi%dL' % j, soft=0, mirror=True)


def mane(onhead):
    """What burns where his head was: fire that stands out of the open helm, through the crown."""
    g = np.random.default_rng(3); q = []
    for i in range(15):
        a = i / 15 * TAU + g.uniform(-.1, .1); r = .066 if i % 3 else .022; back = .5 - .5 * np.cos(a); o = A(np.sin(a) * r, .165, np.cos(a) * r - .020); d = unit(A(np.sin(a) * .10, 1, -.16 - .30 * back)); q.append(tongue(o, d, (np.cos(a), 0, -np.sin(a)), (.16 + .16 * back) * g.uniform(.85, 1.15) if i % 3 else g.uniform(.30, .42), .024, .12, 16, 8, glow=.30))
    onhead(join(q))


def rents(br, k, seed=4, n=13):
    """Cracks that run out from the sun over his heart, across the breast."""
    g = np.random.default_rng(seed); q = []
    for i in range(n):
        v = -1 + 2 * (i + g.uniform(.2, .8)) / n; u = .16; U_, V_ = [u], [v]
        while u < g.uniform(.55, .95): u += g.uniform(.06, .12); v += g.normal() * .020; U_.append(min(u, .96)); V_.append(v)
        m = len(U_) * 5; w = np.linspace(.0052, .0010, m) * k; t = np.linspace(0, 1, len(U_)); tt = np.linspace(0, 1, m); uu, vv = np.interp(tt, t, U_), np.interp(tt, t, V_); N = br.nor(uu, vv); P = br.fn(uu, vv) + N * .0012 * k; q.append(tube(P, np.stack([w * .55, w], 1), 6, ref=N, stuff=GLOW, col=hexc(FIRE), glow=.5))
    return q


def burn(p, y0, y1, k, seed=0.):
    """Cloth that has burnt from its hem upwards: y0 the hem, y1 where it is whole."""
    t = smooth(y1, y0, p.v[:, 1] + (fbm(p.v * 1. + seed, 5., 3) - .5) * .30 * (y1 - y0)); e = smooth(.52, .86, t)[:, None]; c = np.exp(-((t - .90) / .10) ** 2)[:, None]; p.col = p.col * (1 - e) + hexc('0c0809') * e; p.col = p.col * (1 - c) + hexc(FIRE) * c; p.glow = np.maximum(p.glow, c[:, 0] * .16); return p


def fold(C, sk, k, LB, HC):
    """After all moves are made: the wheel gives way backwards and the ten blades fold back wherever an arm, the sword or the crown would strike them; and they follow his back a little late."""
    I = sk.i; R0 = [sk.off('luoi%d%s' % (j, S)) for S in 'LR' for j in range(NB)]; names = ['luoi%d%s' % (j, S) for S in 'LR' for j in range(NB)]; ends = []
    for S, e in (('L', 1), ('R', -1)):
        for j in range(NB): d = unit(A(e * np.sin(TURN[j]), np.cos(TURN[j]), -.10)); ends.append(d)
    worst = {}; bs = np.linspace(0, 1.40, 9); gs = np.linspace(-.24, .24, 5); s9 = np.linspace(0, 1, 12)
    for name, c in C.all.items():
        q, T = c['q'], c['t']; K = len(q); loop = c['loop']; mode = 'wrap' if loop else 'nearest'; R = Rotation.from_quat(q.reshape(-1, 4)).as_matrix().reshape(K, -1, 3, 3); G = np.zeros_like(R); O = np.zeros((K, len(sk.names), 3)); off = np.array([sk.off(n) for n in sk.names])
        for i, pa in enumerate(sk.parent):
            if pa < 0: G[:, i] = R[:, i]; O[:, i] = off[i] + T[:, i]
            else: G[:, i] = G[:, pa] @ R[:, i]; O[:, i] = O[:, pa] + np.einsum('kab,kb->ka', G[:, pa], off[i] + T[:, i])
        ch = I('chest'); inv = np.swapaxes(G[:, ch], 1, 2); loc = lambda x: np.einsum('kab,kb->ka', inv, x - O[:, ch]); ax = G[:, I('itemR')][:, :, 2]; o = O[:, I('itemR')]; vm = I('vuong_mien')
        bars = [(o - ax * .36 * k, o + ax * LB * k, .050), (O[:, I('armR')], O[:, I('foreR')], .095), (O[:, I('foreR')], O[:, I('handR')], .085), (O[:, I('armL')], O[:, I('foreL')], .095), (O[:, I('foreL')], O[:, I('handL')], .085)] + [(O[:, I('hand' + S)], O[:, I('hand' + S)] + (O[:, I('hand' + S)] - O[:, I('fore' + S)]) * .45, .065) for S in 'LR'] + [(O[:, I('head')], O[:, vm] + np.einsum('kab,b->ka', G[:, vm], A(0, .40 * k, 0)), .13)]
        bars = [(loc(a), loc(b), r * k) for a, b, r in bars]; pts = np.concatenate([a[:, None] + (b - a)[:, None] * s9[None, :, None] for a, b, r in bars], 1); rad = np.concatenate([np.full(12, r) for *_, r in bars])
        # the wheel
        qi = [I('quang'), I('quang2')]; hc = HC - sk.at('chest'); free = np.linalg.norm(T[:, qi[0]], axis=1) < 1e-3; w = pts - hc; near = np.hypot(w[..., 0], w[..., 1]) < .60 * k + rad; need = np.where(near, -w[..., 2] + rad + .05 * k, 0).max(1).clip(0, .62 * k) * free; need = ndimage.gaussian_filter1d(ndimage.maximum_filter1d(need, 5, mode=mode), 1.6, mode=mode)
        for i in qi: T[:, i, 2] -= need * free
        if need.max() > 1e-4: c['moved'] = [b for b in sk.names if b in set(c['moved']) | {'quang', 'quang2'}]
        # the blades: how far each must fold back (b) or swing (g)
        B = np.zeros((K, 10, 2)); gap = np.full(K, 9.)
        for n_ in range(10):
            d = ends[n_]; e = 1 if n_ < NB else -1; L = LONG[n_ % NB] * k; tan = unit(np.cross(d, A(0, 0, -1))); best = np.full(K, 1e9); pick = np.zeros((K, 2)); y = np.linspace(-.12, 1, 9)
            for b in bs:
                for g_ in gs:
                    dd = rot(A(0, 0, 1), g_ * -e) @ (rot(tan, b) @ d); P = R0[n_] + dd * L * y[:, None]; D = np.linalg.norm(pts[:, :, None] - P[None, None], axis=3) - rad[None, :, None]; m = D.min((1, 2)); cost = 1.2 * b * b + 2.5 * g_ * g_ + 900 * np.clip(.075 * k - m, 0, None) ** 2 / k ** 2 * 4 + 60 * np.clip(.02 * k - m, 0, None) / k; ok = cost < best; best[ok] = cost[ok]; pick[ok] = (b, g_)
            x = pick.copy(); x[:, 0] = ndimage.maximum_filter1d(x[:, 0], 5, mode=mode)
            if loop: x[-1] = x[0]; x[:-1] = ndimage.gaussian_filter1d(x[:-1], 2.2, axis=0, mode='wrap'); x[-1] = x[0]
            else: x = ndimage.gaussian_filter1d(x, 2.2, axis=0, mode='nearest')
            B[:, n_] = x; t = np.arange(K) / max(K - 1, 1); n = max(1, round(c['secs'] / 4.0)); sway = .035 * np.sin(TAU * (n * t + (n_ % NB) * .13)) * (1 if loop else np.sin(PI * t) ** .5)
            Rb = np.stack([rot(A(0, 0, 1), (g_ + s_) * -e) @ rot(tan, b) for (b, g_), s_ in zip(x, sway)]); i = I(names[n_]); q[:, i] = Rotation.from_matrix(Rb).as_quat()
            for z in range(1, K):
                if q[z, i] @ q[z - 1, i] < 0: q[z, i] *= -1
            dd = Rb @ d; P = R0[n_] + dd[:, None] * L * y[None, :, None]; D = np.linalg.norm(pts[:, :, None] - P[:, None], axis=3) - rad[None, :, None]; gap = np.minimum(gap, D.min((1, 2)))
        c['used'] = [b for b in sk.names if b in set(c['used']) | set(names)]; worst[name] = (round(gap.min() / k, 3), round(gap.argmin() / c['fps'], 2), round(need.max() / k, 2), round(B[..., 0].max(), 2))
    print('  blades: least gap (body units), when, wheel back, most folded', worst); return worst
