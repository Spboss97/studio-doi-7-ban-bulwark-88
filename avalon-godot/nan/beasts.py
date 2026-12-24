"""The twelve families of monsters: bones, bodies and moves. python3 beasts.py [names]  (the eleven clans of each are cut in clans.py)"""
from people import *
import clans
from clans import crescent, star, spike, orb_, zig, leaf
BRUN = {}


def beast(f): BRUN[f.__name__] = f; return f


class Fit:
    """Where trimmings can be fastened: crown, back, shoulders, limbs, neck, jaw, heart, and three loose chains (flow)."""
    def __init__(s, sk, crown, back, shoulders, limbs, neck, jaw, heart, size=1., clay=None, fur=0.): s.sk, s.crown, s.back, s.shoulders, s.limbs, s.neck, s.jaw, s.heart, s.size, s.clay, s.fur = sk, crown, [(p + n * fur, n, b, z) for p, n, b, z in back], [(p + n * fur * 1.3, n, b, z) for p, n, b, z in shoulders], limbs, neck, jaw, heart, size, clay, fur


def flows(sk, bone, starts, step, n=3, kind='cape'):
    """Three loose chains (left, middle, right) that mantles and ribbons of the clans hang on; and the turning ring."""
    s = []
    for nm, q in zip(('flowL', 'flowM', 'flowR'), starts): pts = [A(*q) + A(*step) * i for i in range(n + 1)]; s.append((sk.chain(nm, bone, pts, .03, stiff=.5, drag=.4, grav=.5, kind=kind), pts))
    sk.flow = s; return s


def strew(p, n, seed=0, where=None):
    """n places spread evenly over the skin of a part."""
    g = np.random.default_rng(seed); a, b, c = (p.v[p.f[:, i]] for i in range(3)); ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); m = p.v[p.f].mean(1)
    if where is not None: ar = ar * np.clip(where(m), 0, None)
    i = g.choice(len(ar), n, p=ar / ar.sum()); u, v = g.random((2, n)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; return a[i] + (b[i] - a[i]) * u[:, None] + (c[i] - a[i]) * v[:, None], unit(p.n[p.f[i]].mean(1))


def pelt(M, p, n, length, wide, flow, bind, slot=1, col=(1, 1, 1), tip=None, seed=0, where=None, lift=.35, droop=.5, wild=.12, segs=4, sides=4, bend=(0, -1, -.3), thick=.4, eps=.03, size=None, vary=.18, stuff=HAIR):
    """Fur: locks strewn over a part, lying along flow(points)."""
    r, nn = strew(p, n, seed, where); g = np.random.default_rng(seed + 1); f = np.broadcast_to(np.asarray(flow(r) if callable(flow) else flow, float), r.shape); f = unit(f - nn * (f * nn).sum(1, keepdims=True)); d = f + nn * lift + g.normal(size=r.shape) * wild; L = length * g.uniform(.7, 1.2, n) * (1 if size is None else size(r)); q = locks(r - nn * .0015, d, L, wide * g.uniform(.8, 1.25, n), thick, segs, sides, bend, droop, .04, seed + 2, col=np.asarray(col(r) if callable(col) else col), tipcol=tip, norm=nn, vary=vary, stuff=stuff, slot=slot); return M.add(q, bind, eps=eps, soft=0)


def furry(p, legs=.6, x0=.05):
    """Short fur painted on clay: its streaks run back along the body and down the limbs."""
    v = p.v; leg = (v[:, 1] < legs) & (np.abs(v[:, 0]) > x0); p.uv = np.where(leg[:, None], np.stack([v[:, 1] * 3, v[:, 0] * .9 + v[:, 2] * .8], 1), np.stack([v[:, 2] * 3, v[:, 1] * .8 + np.abs(v[:, 0]) * .9], 1)); return p


def second(p, k): p.glow = -np.clip(k, 0, 1) * 1.; return p   # blends slot 2 over the part's own colour


def horn(pts, r, n=16, sides=8, ribs=0., col=(1, 1, 1), slot=6, stuff=BONE, seed=0, **kw):
    """A horn, claw, fang or thorn along pts, thick r at the root, sharp at the end."""
    t = np.linspace(0, 1, n); w = r * (1 - t ** 1.5 * .97) * (1 + ribs * np.sin(t * 60)); q = tube(curve(pts, n), w, sides, stuff=stuff, slot=slot, col=np.asarray(col, float), **kw); k = np.repeat(t, sides + 1); k = np.r_[k, np.zeros(len(q.v) - len(k))]; q.col = q.col * (.62 + .45 * k)[:, None]; q.edge = np.maximum(q.edge, smooth(.6, 1, k) * .6); return q


def orb(c, r, sides=12, stretch=(1, 1, 1), **kw):
    a = np.linspace(-PI / 2, PI / 2, max(sides // 2 + 1, 5)); return _orb(c, r, sides, stretch, **kw)


def _orb(c, r, sides, stretch, **kw):
    a = np.linspace(-PI / 2, PI / 2, max(sides // 2 + 1, 5)); p = lathe(np.stack([np.cos(a), np.sin(a)], 1), sides, **kw); p.n = unit(p.v / A(*stretch)); p.v = p.v * A(*stretch) * r + A(*c); return p


def eye_(c, r, look=(0, 0, 1), iris='ffffff', glow=.34, slot=5):
    """A burning eye; the iris takes the colour of slot 5."""
    n = 9; a = np.arange(17) / 16 * TAU; ph = np.linspace(0, 1.7, n); s = np.sin(ph); v = np.stack([s[:, None] * np.cos(a), s[:, None] * np.sin(a), np.broadcast_to(np.cos(ph)[:, None], (n, 17))], -1); i, j = np.meshgrid(np.arange(n - 1), np.arange(16), indexing='ij'); k = (i * 17 + j).ravel(); f = np.concatenate([np.stack([k, k + 1, k + 17], 1), np.stack([k + 1, k + 18, k + 17], 1)]); R = frame(look); uv = np.stack([ph[:, None] * np.cos(a), ph[:, None] * np.sin(a)], -1).reshape(-1, 2); return wind(Part((v * r).reshape(-1, 3) @ R.T + A(*c), f, v.reshape(-1, 3) @ R.T, uv=uv, stuff=EYE, slot=slot, col=hexc(iris), glow=glow))


# ---------------------------------------------------------------- four legs
class Quad:
    """A body on four legs. J holds its joints (left side); p goes before every bone's name."""
    def __init__(s, J, r, p=''):
        s.J = J = {k: A(*v) if np.ndim(v) == 1 else [A(*q) for q in v] for k, v in J.items()}; s.p = p; s.r = r; sk = s.sk = Skel(); s.M = Model(sk); n = lambda x: p + x
        sk.add(n('root'), None, (0, 0, 0)); sk.add(n('hips'), n('root'), J['hips'], J['spine'], r['hips']); sk.add(n('spine'), n('hips'), J['spine'], J['chest'], r['belly']); sk.add(n('chest'), n('spine'), J['chest'], J['neck'], r['chest']); sk.add(n('neck'), n('chest'), J['neck'], J['neck2'], r['neck'], r['neck'] * .85); sk.add(n('neck2'), n('neck'), J['neck2'], J['head'], r['neck'] * .85, r['neck'] * .75); sk.add(n('head'), n('neck2'), J['head'], J['nose'], r['head'], r['head'] * .6); sk.add(n('jaw'), n('head'), J['jaw'], J['chin'], r['head'] * .3)
        for S, g in (('L', 1), ('R', -1)):
            m = A(g, 1, 1); sk.add(n('ear' + S), n('head'), J['ear'] * m, J['eartip'] * m, .02)
            for a, b, c, w, w2 in (('scap', 'chest', 'arm', 'scap', 'arm'), ('arm', 'scap' + S, 'fore', 'arm', 'fore'), ('fore', 'arm' + S, 'paw', 'fore', 'paw'), ('paw', 'fore' + S, 'toe', 'paw', 'paw'), ('thigh', 'hips', 'shin', 'thigh', 'shin'), ('shin', 'thigh' + S, 'hock', 'shin', 'hock'), ('hock', 'shin' + S, 'hpaw', 'hock', 'hock'), ('hpaw', 'hock' + S, 'htoe', 'hpaw', 'hpaw')): sk.add(n(a + S), n(b), J[a] * m, J[c] * m, r[w], r[w2])
        sk.meta = dict(speed={})

    def n(s, *a): return [s.p + x for x in a]
    gape = 1.      # how wide the mouth opens
    TR = property(lambda s: s.n('hips', 'spine', 'chest', 'neck'))
    def legs(s, S='L'): return s.n('scap' + S, 'arm' + S, 'fore' + S, 'paw' + S), s.n('thigh' + S, 'shin' + S, 'hock' + S, 'hpaw' + S)

    def fleg(s, p, S, x=0., y=0., z=0., pitch=0.):
        g = 1 if S == 'L' else -1; m = A(g, 1, 1); a = s.n('scap' + S, 'arm' + S, 'fore' + S, 'paw' + S); p.turn(a[0], -z * .55 / s.J['scap'][1]); b = (s.J['toe'] - s.J['paw']) * m; R = eul(pitch); f = s.J['paw'] * m + A(g * x, y, z); f = f + (b - R @ b if pitch > 0 else 0); p.limb(a[1], a[2], a[3], f, (g * .1, 0, -1), (0, 0, -1), R); return p

    def hleg(s, p, S, x=0., y=0., z=0., pitch=0.):
        g = 1 if S == 'L' else -1; m = A(g, 1, 1); a = s.n('thigh' + S, 'shin' + S, 'hock' + S, 'hpaw' + S); J = s.J; b = (J['htoe'] - J['hpaw']) * m; R = eul(pitch); f = J['hpaw'] * m + A(g * x, y, z); f = f + (b - R @ b if pitch > 0 else 0); h = f - R @ ((J['hpaw'] - J['hock']) * m); o = p.glob(a[0])[1]; u = h - o; h = o + u * max(1., .64 * (np.linalg.norm(J['shin'] - J['thigh']) + np.linalg.norm(J['hock'] - J['shin'])) / np.linalg.norm(u)); p.limb(a[0], a[1], a[2], h, (g * .12, 0, 1), (0, 0, 1), R)
        if pitch > 0: p.turn(a[3], -pitch * .8)
        return p

    def body(s, p, y=0., z=0., pitch=0., bend=0., side=0., roll=0., neck=0., head=0., turn=0., jaw=0., x=0.):
        """pitch: the whole back nose down; bend: arches the back; neck, head: down; turn: neck to the left."""
        n = s.n; p.move(n('hips')[0], x, y, z); p.turn(n('hips')[0], pitch - bend * .5, side * .5, roll); p.turn(n('spine')[0], bend * .5, side * .3, -roll * .3); p.turn(n('chest')[0], bend * .5, side * .3, -roll * .4); p.turn(n('neck')[0], neck * .5 - pitch * .5 - bend * .2, turn * .4, 0); p.turn(n('neck2')[0], neck * .5 - pitch * .5 - bend * .3, turn * .35, 0); p.turn(n('head')[0], head, turn * .35, 0); p.turn(n('jaw')[0], jaw * s.gape); return p

    def step(s, q, duty, half, lift, heel, run):
        if q < duty: a = q / duty; return 0., half * (1 - 2 * a), heel * smooth(.6, 1., a) ** 1.5
        a = (q - duty) / (1 - duty); return lift * np.sin(PI * a ** .8), -half + 2 * half * (a - np.sin(TAU * a) / TAU * .5), heel * (1 - smooth(0, .5, a)) * 1.2 + (.9 * np.sin(PI * a) if run else .55 * np.sin(PI * a)) - .18 * smooth(.8, 1, a)

    def go(s, t, stride=.5, lift=.09, duty=.62, ph=(0., .25, .5, .75), heel=.5, bob=.012, run=0., neck=0., nod=.05, x=0., bend=0., pitch=0., low=0.):
        """ph: when the left hind, left fore, right hind, right fore land."""
        p = Pose(s.sk); s.body(p, low - bob * np.cos(TAU * 2 * t) * (1 - run) + run * bob * np.sin(TAU * (t + .10)), 0, pitch * np.sin(TAU * (t + .02)) * run, bend * np.sin(TAU * (t + .30)) * run - .02, .05 * np.sin(TAU * t) * (1 - run), .02 * np.sin(TAU * t) * (1 - run), neck - run * pitch * .6 * np.sin(TAU * (t + .02)), nod * np.sin(TAU * 2 * t + .6) * (1 - run) + run * nod * np.sin(TAU * t), 0, .10 * run)
        for S, o in (('L', ph[0]), ('R', ph[2])): y, z, r = s.step((t - o) % 1., duty, stride / 2, lift, heel, run); s.hleg(p, S, x, y, z, r)
        for S, o in (('L', ph[1]), ('R', ph[3])): y, z, r = s.step((t - o) % 1., duty, stride / 2, lift, heel * .8, run); s.fleg(p, S, x, y, z, r)
        return p

    def stand(s, p, f=((0, 0), (0, 0)), h=((0, 0), (0, 0))):
        for i, S in enumerate('LR'): s.fleg(p, S, f[i][0], 0, f[i][1]); s.hleg(p, S, h[i][0], 0, h[i][1])
        return p

    def keyed(s, C, name, secs, times, rows, marks=None, loop=False, more=None):
        """rows: y, z, pitch, bend, side, neck, head, turn, jaw, then for LF RF LH RH: x, y, z, pitch."""
        def fn(t):
            v = kf(t, times, rows); p = Pose(s.sk); s.body(p, v[0], v[1], v[2], v[3], v[4], 0, v[5], v[6], v[7], v[8])
            for i, S in enumerate('LR'): s.fleg(p, S, *v[9 + 4 * i:13 + 4 * i]); s.hleg(p, S, *v[17 + 4 * i:21 + 4 * i])
            if more: more(p, t)
            return p
        C.bake(name, fn, secs, loop, marks=marks)


Z16 = (0,) * 16


def merge(Q, H, parent, off):
    """Seats a person on a beast: one skeleton, the person's joints and clay moved by off."""
    a, b = Q.sk, H.sk; off = A(*off); base = len(a.names); nm = lambda n: 'seat' if n == 'root' else n
    for n, p in zip(b.names, b.parent): c = b.cap[n]; a.add(nm(n), nm(b.names[p]) if p >= 0 else parent, b.at(n) + off, c[1] + off, c[2], c[3])
    a.springs += b.springs; a.shields += b.shields; P1 = len(Q.M.parts)
    for q in Q.M.parts: q.w = np.pad(q.w, ((0, 0), (0, len(a.names) - q.w.shape[1])))
    for q in H.M.parts: q.v = q.v + off; q.w = np.pad(np.pad(q.w, ((0, 0), (0, len(b.names) - q.w.shape[1]))), ((0, 0), (base, 0)))
    ao = np.concatenate([shade(m.whole(), 36) ** 1.1 for m in (Q.M, H.M)]); Q.M.parts += H.M.parts; H.sk = a; H.M.sk = a; H.J = {k: v + off for k, v in H.J.items()}; return ao


def plate_mail(h, slot=3, col=(.9, .9, .9), torn=0., edge_slot=3, shoulders=3, low=1.055, grow=.026, tris=6000):
    """Breastplate, layered shoulders, arm guards and greaves of a knight."""
    J, k, up, M = h.J, h.k, h.up, h.M; col = np.asarray(col, float); pl = h.trunk.like(); pl.d -= grow; pl.ball((0, up(1.27), .100 * k), A(.115, .145, .050) * k, .05); P = np.stack(np.meshgrid(*pl.ax, indexing='ij'), -1); x, y = np.abs(P[..., 0]), P[..., 1]
    def rim(x, y): return np.minimum(np.minimum((np.sqrt((x / .088) ** 2 + ((y - up(1.475)) / .062) ** 2) - 1) * .06, (np.sqrt(((x - .210 * h.wide * k) / .070) ** 2 + ((y - up(1.36)) / .125) ** 2) - 1) * .06), y - up(low))
    e = rim(x, y); e = e - torn * .05 * np.maximum(fbm(P, 15) - .5, 0) if torn else e; pl.bend(lambda p: -.004 * np.exp(-(p[:, 0] / .004) ** 2) * (p[:, 2] > 0) + .003 * np.exp(-((np.abs(p[:, 0]) - .06 - .3 * np.maximum(p[:, 1] - up(1.2), 0)) / .004) ** 2) * (p[:, 2] > 0)); pl.d = np.maximum(np.maximum(pl.d, np.float32(-e)), np.float32(-(h.trunk.d - grow + .012))); q = pl.part(tris, stuff=METAL, slot=slot, col=col); ed = smooth(.014, .009, rim(np.abs(q.v[:, 0]), q.v[:, 1])); q.edge = ed * .8; q.col = q.col * (1 + .25 * ed[:, None]); M.add(q, h.TR, eps=.03); S = J['arm']
    for i in range(shoulders): c2 = Clay(S - .19, S + .19, .005); m_ = S + h.d * .040 * i * k; rr = (.094 - .006 * i) * k * h.limb ** .5; c2.ball(m_, (rr,) * 3, 0); c2.ball(m_, (rr - .009,) * 3, .001, '-'); e_ = np.stack(np.meshgrid(*c2.ax, indexing='ij'), -1) - m_; c2.d = np.maximum(c2.d, np.float32(np.maximum(-((e_ @ A(.766, .643, 0)) + .004) * .9, (e_ @ h.d) - .042 + (torn * .05 * (fbm(e_, 24) - .4) if torn else 0)))); pt = c2.part(1000, stuff=METAL, slot=slot, col=col * (1 - .05 * i)); pt.edge = smooth(.030, .040, (pt.v - m_) @ h.d) * .8; M.add(pt, ['claviL', 'armL'] if i == 0 else ['armL'], mirror=True, eps=.03)
    z = k * h.limb; c = Clay(np.minimum(J['fore'], J['hand']) - .12, np.maximum(J['fore'], J['hand']) + .12, .005); c.cone(J['fore'] + h.d2 * .03, J['hand'] - h.d2 * .005, .056 * z, .043 * z, 0); c.ball(J['fore'], A(.058, .058, .058) * z, .01); i_ = c.like(); i_.d = c.d + .010; o = np.stack(np.meshgrid(*c.ax, indexing='ij'), -1) - J['hand']; c.d = np.maximum(np.maximum(c.d, -i_.d), np.float32(o @ h.d2 + .004)); g_ = c.part(1100, stuff=METAL, slot=slot, col=col * .95); g_.edge = smooth(-.030, -.006, (g_.v - J['hand']) @ h.d2) * .8; M.add(g_, ['armL', 'foreL'], mirror=True)


def gorget(h, slot=3, col=(.9, .9, .9)):
    """Rings of plate that close the gap between breastplate and helmet."""
    k, up = h.k, h.up; w = np.arange(30) / 30 * TAU; o = np.stack([np.sin(w), 0 * w, np.cos(w)], 1)
    for y, r, b in ((1.450, .100, 'chest'), (1.478, .088, 'chest'), (1.505, .080, 'neck')): h.M.add(tube(o * A(r, 1, r * .95) * k + A(0, up(y), -.014 * k) + A(0, -.012 * k, 0) * np.cos(w)[:, None], np.tile([.007, .022], (30, 1)) * k, 8, ref=o, closed=True, stuff=METAL, slot=slot, col=np.asarray(col, float), edge=.15), b, soft=0)


def greaves(h, slot=3, col=(.9, .9, .9), knee=True):
    J, k, z = h.J, h.k, h.k * h.limb; F, N = J['foot'], J['shin']; col = np.asarray(col, float); c = Clay(np.minimum(F, N) - .13, np.maximum(F, N) + .14, .0055); c.path([N + A(0, -.03, .004) * k, N * .62 + F * .38 + A(.002, 0, -.010) * k, F + A(0, .035, .0) * k], [.066 * z, .066 * z, .054 * z], .02); i_ = c.like(); i_.d = c.d + .010; c.d = np.maximum(c.d, -i_.d); y = c.ax[1][None, :, None]; c.d = np.maximum(c.d, np.float32(np.maximum(F[1] + .015 - y, y - N[1] + .02))); q = c.part(1100, stuff=METAL, slot=slot, col=col); q.edge = np.maximum(smooth(N[1] - .045, N[1] - .025, q.v[:, 1]), smooth(F[1] + .035, F[1] + .02, q.v[:, 1])) * .8; h.M.add(q, ['shinL'], mirror=True)
    if knee: kn = Clay(N - .12, N + .14, .005); kn.ball(N + A(.002, .0, .018) * k, A(.062, .058, .060) * z, 0); kn.cone(N + A(.002, 0, .06) * k, N + A(.002, .004, .10) * k, .022 * z, .006, .02); i_ = kn.like(); i_.d = kn.d + .010; kn.d = np.maximum(np.maximum(kn.d, -i_.d), np.float32(-(kn.ax[2][None, None, :] - N[2] - .005))); h.M.add(kn.part(700, stuff=METAL, slot=slot, col=col * 1.05), ['shinL', 'thighL'], eps=.05, mirror=True)


@beast
def ky_si():
    """The exiled knight: a gaunt war horse in a torn cloth, its rider in black plate with a broken crest."""
    J = dict(hips=(0, 1.30, -.52), spine=(0, 1.31, -.20), chest=(0, 1.26, .20), neck=(0, 1.42, .50), neck2=(0, 1.68, .70), head=(0, 1.92, .84), nose=(0, 1.60, 1.20), jaw=(0, 1.83, .88), chin=(0, 1.55, 1.12), ear=(.048, 2.00, .83), eartip=(.066, 2.17, .84), scap=(.12, 1.44, .34), arm=(.165, .93, .36), fore=(.165, .50, .385), paw=(.165, .165, .36), toe=(.165, .06, .42), thigh=(.13, 1.20, -.50), shin=(.175, .90, -.36), hock=(.165, .56, -.66), hpaw=(.165, .165, -.62), htoe=(.165, .06, -.56))
    r = dict(hips=.20, belly=.22, chest=.24, neck=.15, head=.10, scap=.12, arm=.075, fore=.050, paw=.042, thigh=.16, shin=.085, hock=.048, hpaw=.045); Q = Quad(J, r, 'q_'); Q.gape = .45; J = Q.J; sk, M = Q.sk, Q.M; tl = [(0, 1.38, -.78), (0, 1.30, -.92), (0, 1.08, -1.00), (0, .84, -1.02), (0, .60, -1.02)]; tail = sk.chain('tail', 'q_hips', tl, .05, stiff=1.0, drag=.35, grav=.35, kind='tail')
    c = Clay((-.38, -.01, -.92), (.38, 2.05, .95), .012); c.ball((0, 1.22, .22), (.215, .290, .300), 0); c.ball((0, 1.22, -.12), (.225, .265, .330), .14); c.ball((0, 1.27, -.52), (.215, .245, .280), .12); c.path([A(0, 1.38, .38), A(0, 1.62, .62), J['head'] + A(0, -.04, -.05)], [.175, .125, .098], .10, flat=(.72, 1, 1)); c.ball((0, 1.43, .20), (.12, .10, .20), .10)
    c.cone(J['scap'], J['arm'], .115, .080, .07, sym=True); c.path([J['arm'], (J['arm'] + J['fore']) / 2, J['fore'], (J['fore'] + J['paw']) / 2, J['paw']], [.082, .058, .048, .034, .040], .03, sym=True); c.path([J['thigh'] + A(0, .02, .02), J['shin'], (J['shin'] + J['hock']) / 2, J['hock'], (J['hock'] + J['hpaw']) / 2, J['hpaw']], [.170, .098, .062, .050, .036, .042], .04, sym=True)
    for P in (J['paw'], J['hpaw']): c.cone(P, P + A(0, -.07, .035), .040, .044, .02, sym=True)
    for i in range(6): z = .16 - i * .072; c.path(curve([(.14, 1.40, z), (.222 - .004 * i, 1.24, z - .02), (.150, 1.02, z)], 8), [.009] * 8, .03, sym=True)
    p = c.part(8000, stuff=HAIR, slot=1, col=(.95, .95, .95)); second(furry(p, .95), .8 * smooth(.75, .35, p.v[:, 1])); p.col *= (.45 + .55 * smooth(.25, .85, p.v[:, 1]))[:, None]; M.add(p, Q.TR + ['q_neck2'] + sum([list(a) for a in Q.legs('L') + Q.legs('R')], []), eps=.025, soft=10)
    hd = Clay((-.14, 1.44, .70), (.14, 2.05, 1.32), .006); hd.ball((0, 1.90, .87), (.082, .100, .098), 0); hd.cone((0, 1.88, .92), (0, 1.640, 1.175), .078, .052, .05, flat=(.88, 1, 1)); hd.ball((0, 1.625, 1.185), (.052, .054, .050), .03); hd.ball((.050, 1.80, .900), (.036, .075, .060), .05, sym=True); hd.cone((0, 1.79, .92), (0, 1.575, 1.110), .044, .028, .03); hd.ball((.068, 1.875, .945), (.020, .017, .020), .012, '-', sym=True); hd.cone((.052, 1.915, .925), (.066, 1.890, .985), .014, .010, .02, sym=True); hd.ball((.036, 1.655, 1.222), (.010, .017, .012), .008, '-', sym=True); hd.cone((0, 1.600, 1.10), (0, 1.572, 1.20), .008, .006, .004, '-', flat=(6, 1, 1)); q = hd.part(3600, stuff=HAIR, slot=1); furry(q, 0); v = q.v; W = np.zeros((len(v), len(sk.names))); ln = (v[:, 1] - 1.572) + (v[:, 2] - 1.20) * .28 + .0; jw = smooth(.004, -.006, ln - (1.20 - v[:, 2]) * .62) * smooth(.94, 1.0, v[:, 2]); W[:, sk.i('q_jaw')] = jw; nk = smooth(.80, .74, v[:, 2]); W[:, sk.i('q_head')] = (1 - jw) * (1 - nk); W[:, sk.i('q_neck2')] = nk; nz = v[:, 2] > 1.16; q.col[nz] *= .55; M.add(q, w=W); [M.add(eye_((g * .0635, 1.876, .947), .0165, (g, .1, .45)), 'q_head') for g in (1, -1)]
    for S, g in (('L', 1), ('R', -1)): a, b = J['ear'] * A(g, 1, 1), J['eartip'] * A(g, 1, 1); t = np.linspace(0, 1, 8); M.add(sheet(np.stack([[a * (1 - k_) + b * k_ + A(np.cos(w) * .030 * np.sin(PI * (.25 + .75 * k_)) ** .8 * g, 0, np.abs(np.sin(w)) * -.022 * (1 - k_)) for w in np.linspace(0, PI, 7)] for k_ in t]), .006, (0, 0, -1), stuff=HAIR, slot=1), 'q_ear' + S, soft=0)
    for P, B in ((J['paw'], 'q_paw'), (J['hpaw'], 'q_hpaw')): M.add(lathe([(0, .0), (.066, .0), (.066, .008), (.052, .072), (.046, .078), (0, .08)], 16, stuff=BONE, slot=0, col=hexc('2c2622')).map(np.diag([1, 1, 1.18]), P * A(1, 0, 1) + A(0, 0, .050)), B + 'L', mirror=True); M.add(locks(np.stack([P + A(np.sin(w) * .034, -.02, np.cos(w) * .034) for w in np.arange(16) / 16 * TAU]), np.stack([A(np.sin(w) * .5, -1, np.cos(w) * .5) for w in np.arange(16) / 16 * TAU]), .105, .012, .5, 5, 5, (0, -1, 0), .3, seed=3, slot=2, stuff=HAIR), B + 'L', mirror=True, soft=0)
    mz = curve([(0, 2.02, .82), (0, 1.88, .66), (0, 1.68, .48), (0, 1.52, .22)], 40); mch = []
    for j, u in enumerate((6, 18, 30)): mch.append(sk.chain('mane%d_' % j, ('q_head', 'q_neck2', 'q_neck')[j], [mz[u] + A(.04, 0, 0) + A(.045, -.10, -.01) * i for i in range(4)], .02, stiff=.9, drag=.4, grav=.3, kind='hair'))
    for z in M.parts: z.w = np.pad(z.w, ((0, 0), (0, len(sk.names) - z.w.shape[1])))
    g_ = np.random.default_rng(3); i = g_.integers(0, 40, 270); k = locks(mz[i] + g_.normal(size=(270, 3)) * .008, np.tile(A(.55, .45, 0), (270, 1)) + g_.normal(size=(270, 3)) * .3, .30 * g_.uniform(.7, 1.2, 270), .0125, .4, 6, 4, (.10, -1, -.05), .75, .10, 4, slot=2, tipcol=(1.2, 1.2, 1.2), stuff=HAIR); u = np.repeat(i, len(k.v) // 270) / 39 * 2.6 - .3; T = np.clip((np.repeat(mz[i, 1], len(k.v) // 270) - k.v[:, 1]) / .30, 0, 1); W = sum(along(sk, k, mch[j], T, ('q_head', 'q_neck2', 'q_neck')[j]) * np.clip(1 - np.abs(np.clip(u, 0, 2) - j), 0, 1)[:, None] for j in range(3)); M.add(k, w=W)
    C_ = curve(tl, 40); i = np.minimum((g_.random(210) ** 1.5 * 22).astype(int), 39); k = locks(C_[i] + g_.normal(size=(210, 3)) * .012, np.tile(A(0, -.25, -1), (210, 1)) + g_.normal(size=(210, 3)) * .22, .82 * g_.uniform(.7, 1.1, 210) * (1 - i / 60), .019, .4, 8, 4, (0, -1, -.02), 1.0, .08, 6, slot=2, tipcol=(1.2, 1.2, 1.2), stuff=HAIR); T = np.clip((1.38 - k.v[:, 1]) / .8, 0, 1); M.add(k, w=along(sk, k, tail, T, 'q_hips'))
    # the torn caparison, chanfron, saddle, reins
    cp = c.like(); cp.d -= .030; P = np.stack(np.meshgrid(*cp.ax, indexing='ij'), -1); low = .84 + .10 * np.abs(np.sin(P[..., 2] * 9)) + .16 * (fbm(P * A(1, .3, 1), 13) - .45); cut = np.minimum(np.minimum(P[..., 1] - low, .54 - P[..., 2] + .55 * (P[..., 1] - 1.2) * 0), P[..., 2] + .80); cp.d = np.maximum(np.maximum(cp.d, np.float32(-cut * .8)), np.float32(-(c.d - .018))); cp.bend(lambda p: -(1 - np.abs(2 * noise(np.stack([p[:, 0] * 4, p[:, 1] * 3, p[:, 2] * 15], 1) + 3) - 1)) ** 2 * .022 * smooth(1.35, 1.0, p[:, 1]), .012); q = cp.part(6500, stuff=CLOTH, slot=4); cp_ = q; q.uv = q.v[:, [2, 1]]; ed = smooth(.05, .03, q.v[:, 1] - (.84 + .10 * np.abs(np.sin(q.v[:, 2] * 9)) + .16 * (fbm(q.v * A(1, .3, 1), 13) - .45)))[:, None]; q.col = q.col * (1 - .35 * ed); M.add(q, Q.TR + ['q_scapL', 'q_scapR', 'q_thighL', 'q_thighR'], eps=.05, soft=12)
    ch = hd.like(); ch.d -= .012; P = np.stack(np.meshgrid(*ch.ax, indexing='ij'), -1); f = (P[..., 2] - .885) + (P[..., 1] - 1.90) * .82; ch.d = np.maximum(np.maximum(np.maximum(ch.d, np.float32(-(hd.d - .003))), np.float32(.030 - f)), np.float32(1.66 - P[..., 1])); [ch.ball((g * .072, 1.878, .955), (.040, .030, .036), .006, '-') for g in (1, -1)]; q = ch.part(1800, stuff=METAL, slot=3); M.add(q, 'q_head'); M.add(spike((0, 1.905, .985), (0, .45, 1), .24, .020, (0, 1, 0), .1, 12, 8, stuff=METAL, slot=3, col=(1.1, 1.1, 1.1)), 'q_head')
    sd = Clay((-.34, 1.10, -.44), (.34, 1.78, .24), .010); sd.d = sd.d; sd.ball((0, 1.475, -.10), (.165, .055, .220), 0); sd.ball((0, 1.565, .095), (.105, .085, .030), .04); sd.ball((0, 1.575, -.305), (.150, .095, .030), .04); sd.cone((.17, 1.45, -.08), (.255, 1.18, -.06), .050, .070, .05, flat=(.35, 1, 1.5), sym=True); M.add(sd.part(1800, stuff=LEATHER, slot=0, col=hexc('3c281c')), ['q_spine', 'q_chest'], eps=.06)
    from ao_quai import tack, dress_ky, Reins; tack(Q, J, c, hd, cp_)
    h = Human(1.78, headk=1.06, wide=1.06, limb=1.06, seed=12, full=False); kk = h.k; up = h.up; h.trousers(col='2c2a2c', slot=0, tris=4000); h.boots(.42, '2a211c', straps=0, grow=.012); sh = h.shirt(.012, .96, .010, .90, col='ffffff', slot=4, amp=1.1, tris=6000); h.skirt(up(1.02), up(.66), .10, 7, .014, 'ffffff', slot=4, grow=.022); plate_mail(h, torn=.4); gorget(h); greaves(h); h.hands('2a211c', glove=True, grow=.002)
    he = Clay((-.16, -.09, -.17), (.16, .34, .19), .0045); he.ball((0, .135, -.010), (.092, .125, .112), 0); he.cone((0, .11, .02), (0, .02, .035), .088, .070, .05); he.cone((0, .16, .09), (0, .03, .105), .018, .012, .05); i_ = he.like(); i_.d = he.d + .010; he.d = np.maximum(he.d, -i_.d); he.d = np.maximum(he.d, np.float32(-.035 - he.ax[1][None, :, None])); he.block((0, .122, .11), (.066, .0065, .06), .003, .002, '-'); [he.cone((g * x, y, .06), (g * x, y, .20), .0040, .0040, .001, '-') for g in (1, -1) for x in (.018, .036, .054) for y in (.045, .070)]; q = he.part(3400, stuff=METAL, slot=3); hh = h.J['head']; h.M.add(q.map(None, hh, h.hk), 'head', soft=0); h.M.add(join([_strip([(-.066, .122), (.066, .122)], .070, .014)]).map(None, hh, h.hk), 'head', soft=0)
    t = np.linspace(-1.35, 1.15, 26); g2 = np.random.default_rng(8); pr = np.stack([g2.normal(size=26) * .003, .135 + np.cos(t) * .128, -.010 + np.sin(t) * -.116], 1); h.M.add(locks(np.repeat(pr, 4, 0), np.repeat(np.stack([0 * t, np.cos(t), -np.sin(t)], 1), 4, 0) + g2.normal(size=(104, 3)) * .22, .15 * g2.uniform(.6, 1.2, 104), .0062, .5, 6, 4, (0, -.5, -1), .5, .05, 9, slot=4, stuff=HAIR).map(None, hh, h.hk), 'head', soft=0)
    ln = [tube([[0, -.85, 0], [0, .1, 0], [0, 1.75, 0]], [.020, .024, .014], 12, n=14, stuff=WOOD, col=hexc('3a2a20')), lathe([(.024, .14), (.075, .05), (.080, .055), (.030, .19), (.024, .20)], 18, stuff=METAL, slot=3), slab([(-.012, 1.72), (-.045, 1.86), (0, 2.14), (.045, 1.86), (.012, 1.72)], .022, .008, stuff=METAL, slot=3, col=(1.2, 1.2, 1.2)), lathe([(.016, 1.66), (.024, 1.68), (.024, 1.72), (.014, 1.76)], 12, stuff=METAL, slot=3)]; h.held(join(ln)); gt = h.grip * A(-1, 1, 1); pn = [(gt + A(.0, 0, 1.60)), gt + A(0, -.18, 1.55), gt + A(0, -.36, 1.50), gt + A(0, -.54, 1.46)]
    sl = np.array([(-.17, .22), (0, .25), (.17, .22), (.175, .02), (.12, -.17), (0, -.30), (-.12, -.17), (-.175, .02)]); sh_ = slab(np.stack([np.interp(np.linspace(0, 8, 33)[:-1], np.arange(9), np.r_[sl[:, i], sl[0, i]]) for i in (0, 1)], 1), .022, .007, dome=.045, stuff=METAL, slot=3, col=(.8, .8, .8)); em = join([crescent(.085, .012, .7, .4, stuff=METAL, slot=5, glow=.25).map(None, (0, .03, .060)), slab([(-.012, .14), (.012, .14), (.008, -.20), (-.008, -.20)], .010, .003, (0, 0, .054), stuff=METAL, slot=5, glow=.2)]); b_ = A(.766, .643, 0); h.sk.add('shield', 'foreL', (h.J['fore'] + h.J['hand']) / 2 + b_ * .075); h.M.add(join([sh_, em]).map(frame(b_, (0, 0, 1)), h.sk.at('shield')), 'shield', soft=0); h.sk.meta = {}; dress_ky(h)
    off = A(0, .63, -.09); ao = merge(Q, h, 'q_spine', off); J2 = h.J; flows(sk, 'chest', [(.17, 2.04, -.06), (0, 2.08, -.145), (-.17, 2.04, -.06)], (0, -.27, -.09)); sk.add('orbit', 'q_root', (0, 1.3, 0)); [setattr(z, 'w', np.pad(z.w, ((0, 0), (0, len(sk.names) - z.w.shape[1])))) for z in M.parts]
    rn = Reins(sk, M, [(g * .058, 1.640, 1.150) for g in (1, -1)], 'handL'); ao = np.r_[ao, np.full(sum(len(z.v) for z in M.parts) - len(ao), .9)]
    m = Mover(h); C = Clips(sk)

    def rider(p, t, a=None, dr=(0, .55, .85), lean=0., tw=0., gl=(.30, -.32, .20), sh=0.):
        p.turn('seat', lean * .3, tw * .3); p.turn('spine', lean * .3, tw * .3); p.turn('chest', lean * .4, tw * .4); p.turn('head', -lean * .6 + .08, -tw * .6); R, q = p.glob('q_spine')
        for S, g in (('L', 1), ('R', -1)): f = q + R @ (A(g * .335, 1.02, -.02) - sk.at('q_spine')); p.limb('thigh' + S, 'shin' + S, 'foot' + S, f, R @ A(g * .75, .25, 1), (0, 0, 1), R @ eul(-.12, g * .35, 0))
        c, o = p.glob('chest'); s_ = o + c @ (J2['arm'] * A(-1, 1, 1) - sk.at('chest')); gR = s_ + c @ A(*(a if a is not None else (-.13, -.36, .22))); m.grip(p, 'R', gR / m.k, c @ unit(A(*dr)), (0, 1, 0) if abs(dr[1]) < .8 else (0, 0, 1), elbow=(-.6, -.2, -1)); s_ = o + c @ (J2['arm'] - sk.at('chest')); m.hand(p, 'L', (s_ + c @ A(*gl)) / m.k * 1., (.8, -.3, -.7), curl=1.1); m.skirts(p); [p.turn('sk%da' % i, *( -.9, 0, 0) if i in (0, 5) else (0, 0, (.75 if i < 3 else -.75))) for i in range(0)]
        return rn.lay(p)
    tl_ = lambda p, t, n=1: [p.turn(n_, 0, 0, .06 * wave(t, n, -.12 * i)) for i, n_ in enumerate(tail)]

    def idle(t): b = wave(t); p = Pose(sk); Q.body(p, -.008 + .003 * b, 0, 0, .008 * b, 0, 0, .10 + .05 * wave(t, 1, .2), .06 * wave(t, 2, .1), .10 * wave(t, 1, .4)); Q.stand(p, ((0, .03), (0, -.04)), ((0, .02), (0, -.05))); tl_(p, t); return rider(p, t, lean=.02 + .015 * b, tw=.06 * wave(t, 1, .1))
    kf_ = Q.fleg

    def fleg(p, S, x=0., y=0., z=0., pitch=0.):
        g = 1 if S == 'L' else -1; mm = A(g, 1, 1); p.turn('q_scap' + S, -z * .75 / 1.0); R = eul(pitch); b = (J['toe'] - J['paw']) * mm; f = J['paw'] * mm + A(g * x, y, z) + (b - R @ b if pitch > 0 else 0); p.limb('q_arm' + S, 'q_fore' + S, 'q_paw' + S, f, (0, 0, 1), (0, 0, 1), R); return p
    Q.fleg = fleg; C.bake('idle', idle, 3.6)
    C.bake('walk', lambda t: (lambda p: (tl_(p, t), rider(p, t, lean=.03 * wave(t, 2), tw=.03 * wave(t)))[1])(Q.go(t, .80, .13, .62, heel=.5, bob=.016, nod=.06)), .80 / .62 / 1.6); C.bake('run', lambda t: (lambda p: (tl_(p, t, 1), rider(p, t, (-.15, -.30, .25), (.02, .10, 1), lean=.30 + .06 * wave(t, 1, .1)))[1])(Q.go(t, 1.65, .34, .30, (0., .44, .14, .60), 1.0, .085, 1., .25, .10, bend=.20, pitch=.13, low=-.03)), 1.65 / .30 / 8.4); sk.meta['speed'] = dict(walk=1.6, run=8.4)
    a0 = (-.01, 0, 0, 0, 0, .10, 0, 0, 0) + (0, 0, .03, 0, 0, 0, .02, 0, 0, 0, -.04, 0, 0, 0, -.05, 0); T_ = [0, .30, .48, .60, 1]
    def armk(times, pos, dirs, lean, tw): return lambda p, t: rider(p, t, kf(t, times, pos), kf(t, times, dirs), kf(t, times, [[x] for x in lean])[0], kf(t, times, [[x] for x in tw])[0])
    P0, D0 = (-.13, -.36, .22), (0, .55, .85)
    Q.keyed(C, 'attack1', .95, T_, [a0, (-.10, -.16, .02, .10, 0, -.15, .15, 0, .1) + (0, 0, .06, 0, 0, .10, .10, .5, 0, 0, -.02, 0, 0, 0, -.02, 0), (-.02, .30, .04, -.05, 0, .35, .05, 0, .3) + (0, 0, .40, 0, 0, .02, .48, 0, 0, 0, -.05, .5, 0, 0, -.08, .5), (-.04, .30, .04, 0, 0, .30, 0, 0, .1) + (0, 0, .38, 0, 0, 0, .44, 0, 0, 0, -.05, .5, 0, 0, -.08, .5), a0], dict(strike=.44), more=armk(T_, [P0, (-.20, -.22, -.12), (.02, -.14, .50), (.0, -.16, .48), P0], [D0, (.04, .08, 1), (.03, -.18, 1), (.03, -.18, 1), D0], [.02, -.10, .42, .36, .02], [0, -.55, .50, .40, 0]))
    T2 = [0, .28, .50, .64, .74, 1]; Q.keyed(C, 'attack2', 1.35, T2, [a0, (-.14, -.10, .03, .10, 0, .1, .1, 0, .1) + (0, 0, .03, 0, 0, 0, .02, 0, 0, 0, .05, 0, 0, 0, .05, 0), (.10, -.12, -.80, -.12, 0, .55, .35, 0, .5) + (0, .95, .20, 1.3, 0, .80, .10, 1.4, 0, 0, .06, .2, 0, 0, .03, .2), (.06, -.05, -.60, -.05, 0, .55, .30, 0, .5) + (0, .85, .34, .7, 0, .95, .22, .9, 0, 0, .06, .2, 0, 0, .03, .2), (-.12, .04, .05, .05, 0, .30, .1, 0, .2) + (0, 0, .24, 0, 0, 0, .18, 0, 0, 0, .04, 0, 0, 0, .02, 0), a0], dict(strike=.98), more=armk(T2, [P0, (-.16, -.20, .10), (-.18, .22, .12), (-.18, .20, .16), (-.02, -.30, .42), P0], [D0, (0, .4, .9), (-.03, .83, .57), (-.03, .68, .76), (.04, -.45, .9), D0], [.02, .1, .55, .45, .40, .02], [0, -.1, -.3, -.2, .3, 0]))
    Q.keyed(C, 'hit', .5, [0, .25, 1], [a0, (-.05, -.10, -.06, .08, .10, -.25, -.2, .3, .4) + (0, 0, .02, 0, 0, .05, 0, .3, 0, 0, -.04, 0, 0, 0, -.05, 0), a0], more=armk([0, .25, 1], [P0, (-.20, -.30, .10), P0], [D0, (-.2, .7, .6), D0], [.02, -.28, .02], [0, .35, 0]))

    def die(t): a = smooth(0, .45, t); b = smooth(.30, .85, t); p = Pose(sk); Q.body(p, -.25 * a - .72 * b, .03 * a, .10 * a * (1 - b), .06 * a, 0, 1.40 * b, .5 * a, .3 * a, .3 * b, .3 * b); [Q.fleg(p, S, .02, .02 * a, -.10 * a, .9 * a) or 0 for S in 'LR'] if b <= .01 else [(p.turn('q_arm' + S, -.5), p.turn('q_fore' + S, 1.1), p.turn('q_paw' + S, .4)) for S in 'LR']; [p.turn(n_ + S, x_ * (.4 + .6 * b)) for S in 'LR' for n_, x_ in (('q_thigh', -.45), ('q_shin', .55), ('q_hock', -.2))]; rider(p, t, (-.25 - .2 * b, -.30, .1), (-.5 * b, .55 - .5 * b, .85), .6 * a, .3 * b); p.turn('seat', .0, 0, -.35 * b); return p
    C.bake('die', die, 1.6, False); H_ = h.J['head']; hk = h.hk; t_ = h.trunk; bk = lambda y, dy=.3: ((lambda q: q + off)(t_.hit(A(0, y, -.5)[None], A(0, 0, 1), .034)[0]), unit(A(0, dy, -1)))
    fit = Fit(sk, (H_ + A(0, .185, -.008) * hk, A(0, 1, 0), A(0, 0, 1), .098 * hk, .112 * hk, 'head'), [(A(0, 1.50, -.52), A(0, 1, -.2), 'q_hips', 1.3), (A(0, 1.42, -.72), unit(A(0, .8, -.6)), 'q_hips', 1.1), (*bk(up(1.40)), 'chest', .9), (*bk(up(1.26), .1), 'chest', .9), (A(0, 1.68, .47), unit(A(0, .75, -.7)), 'q_neck', 1.), (A(0, 1.89, .63), unit(A(0, .7, -.7)), 'q_neck2', .8)], [(J2['arm'] * A(g, 1, 1) + A(g * .062, .070, 0), unit(A(g * .8, .65, 0)), 'clavi' + S, 1.) for g, S in ((1, 'L'), (-1, 'R'))] + [(A(g * .235, 1.30, .28), unit(A(g, .4, .3)), 'q_chest', 1.1) for g in (1, -1)], [('q_paw' + S if n_ == 'paw' else 'q_' + n_ + S, J[a] * A(g, 1, 1), J[b] * A(g, 1, 1), r_) for g, S in ((1, 'L'), (-1, 'R')) for n_, a, b, r_ in (('fore', 'fore', 'paw', .042), ('hock', 'hock', 'hpaw', .046))] + [('fore' + S, J2['fore'] * A(g, 1, 1), J2['hand'] * A(g, 1, 1), .058) for g, S in ((1, 'L'), (-1, 'R'))], (A(0, 1.52, .55), unit(A(0, .8, .6)), .135, .180, 'q_neck'), [(A(g * .022, 1.560, 1.13), 'q_jaw', 1.) for g in (1, -1)], (A(0, 1.45, -.05), .62, .75, 'q_spine'), 1.15); clans.finish(OUT + '/ky_si', sk, M, C, fit, dict(main='3a3230', second='1f1b1b', metal='6d7178', cloth='4a1f28', glow='ff8a4a', pale='cfc6b4'), ao=ao)


def _strip(line, z, w, slot=5, glow=1.4): """A slit of light (eyes behind a visor)."""; (x0, y), (x1, _) = line; return sheet(np.array([[[x, y + v * w / 2, z - abs(x) * .35] for x in np.linspace(x0, x1, 9)] for v in (-1, 1)]), .002, (0, 0, 1), stuff=GLOW, slot=slot, glow=glow)


# ---------------------------------------------------------------- wings
def plume(root, d, up_, L, W, bend=.12, n=7, stagger=0., slot=1, col=(1, 1, 1), tipcol=None, blunt=.55):
    """One feather."""
    d = unit(A(*d)); s = unit(np.cross(up_, d)); u = np.cross(d, s); t = np.linspace(0, 1, n); w = W * np.sin(PI * np.clip(t * .90 + .07, 0, 1)) ** blunt; G = A(*root) + d * (L * t)[:, None, None] + s * (np.array([-1, 0, 1])[None, :] * w[:, None])[..., None] + u * ((-bend * L * t ** 2)[:, None] - np.abs(np.array([-1, 0, 1]))[None, :] * w[:, None] * .22 + stagger)[..., None]; q = sheet(G, .0012, u, (L, 1), hem=False, stuff=FEATHER, slot=slot, col=np.asarray(col, float))
    if tipcol is not None: k = np.tile(np.repeat(t, 3), 2)[:, None]; q.col = q.col * (1 - k) + np.asarray(tipcol) * k
    return q


class Flyer:
    """A winged body. J: hips, chest, neck, head, nose, jaw, w1, w2, w3, tip, thigh, shin, foot, toe, tail."""
    def __init__(s, J, r):
        J = s.J = {k: A(*v) for k, v in J.items()}; sk = s.sk = Skel(); s.M = Model(sk); sk.add('root', None, (0, 0, 0)); sk.add('hips', 'root', J['hips'], J['chest'], r['hips']); sk.add('chest', 'hips', J['chest'], J['neck'], r['chest']); sk.add('neck', 'chest', J['neck'], J['head'], r['neck']); sk.add('head', 'neck', J['head'], J['nose'], r['head']); sk.add('jaw', 'head', J['jaw'], J['nose'], .02); sk.add('tail1', 'hips', J['tail'], J['tail'] + A(0, 0, -.2), .05)
        for S, g in (('L', 1), ('R', -1)):
            m = A(g, 1, 1); sk.add('wing1' + S, 'chest', J['w1'] * m, J['w2'] * m, r['wing']); sk.add('wing2' + S, 'wing1' + S, J['w2'] * m, J['w3'] * m, r['wing'] * .8); sk.add('wing3' + S, 'wing2' + S, J['w3'] * m, J['tip'] * m, r['wing'] * .5); sk.add('thigh' + S, 'hips', J['thigh'] * m, J['shin'] * m, r['leg'] * 1.6); sk.add('shin' + S, 'thigh' + S, J['shin'] * m, J['foot'] * m, r['leg']); sk.add('foot' + S, 'shin' + S, J['foot'] * m, J['toe'] * m, r['leg'])
        sk.meta = dict(speed={})

    def flap(s, p, t, amp=.75, base=.12, sweep=.0, fold=.35, twist=.25, n=1.):
        """One beat of the wings per cycle; the outer parts follow late, and fold on the way up."""
        a = np.sin(TAU * n * t); up_ = np.cos(TAU * n * t); a2 = np.sin(TAU * (n * t - .13)); a3 = np.sin(TAU * (n * t - .24)); f = max(0, np.cos(TAU * (n * t - .05))) * fold
        for S, g in (('L', 1), ('R', -1)): p.turn('wing1' + S, twist * up_ * -.6, g * (sweep + f * .45), g * (base + amp * a)); p.turn('wing2' + S, twist * up_ * -.4, g * (-f * .9 + sweep * .6), g * (amp * .55 * a2 - f * .55)); p.turn('wing3' + S, 0, g * (f * 1.0 + sweep * .8), g * (amp * .60 * a3))
        return p

    def air(s, p, y=0., z=0., pitch=0., roll=0., neck=0., head=0., turn=0., jaw=0., tail=0., legs=.5, x=0.):
        """pitch: nose down."""
        p.move('hips', x, y, z); p.turn('hips', pitch, 0, roll); p.turn('chest', -pitch * .1, turn * .2); p.turn('neck', -pitch * .45 + neck, turn * .4); p.turn('head', -pitch * .4 + head, turn * .4); p.turn('jaw', jaw); p.turn('tail1', tail); [(p.turn('thigh' + S, legs * .9), p.turn('shin' + S, -legs * .5), p.turn('foot' + S, legs * .6)) for S in 'LR']; return p


def flyclips(F, C, k=1., amp=.75, hover=.62, fast=.36, speed=(2.0, 6.0), upright=-.42, volley=None):
    sk = F.sk; T = lambda t: (lambda p: p)(Pose(sk)); beat = lambda t, n=1: -.055 * k * np.sin(TAU * (n * t - .02))

    def base(p, t, pitch, n=1, a=amp, **o): F.air(p, o.pop('y', 0) + beat(t, n) * a / amp, pitch=pitch, tail=.25 + .10 * wave(t, n, -.2), **o); return F.flap(p, t, a, n=n)
    C.bake('idle', lambda t: base(Pose(sk), t, upright + .03 * wave(t), 3, turn=.12 * wave(t), y=.05 * k * wave(t, 1, .1), legs=.35 + .08 * wave(t, 1, .2)), hover * 3); C.bake('walk', lambda t: base(Pose(sk), t, upright * .35, 2, legs=.8), hover * 1.6); C.bake('run', lambda t: base(Pose(sk), t, .12, 2, amp * 1.1, legs=1.3), fast * 2); sk.meta['speed'] = dict(walk=speed[0], run=speed[1])

    def dive(t):
        v = kf(t, [0, .30, .50, .62, 1], [(0, 0, upright, 0, 0, .35, 0, .1), (.20, -.18, upright - .35, -.3, .2, -.2, .1, .5), (-.30, .62, .75, .2, .4, 1.1, .7, 1.3), (-.32, .66, .35, .5, .0, .9, .0, 1.2), (0, 0, upright, 0, 0, .35, 0, .1)]); p = Pose(sk); F.air(p, v[0] * k, v[1] * k, v[2], 0, v[3], v[4], 0, v[6], .2, v[5]); w = pulse(t, .32, .48, .62, .85); F.flap(p, t, amp * (1 - w), .12 + .55 * w, .85 * w, .35, n=2); return p
    C.bake('attack1', dive, .95, False, marks=dict(strike=.48))

    def gust(t):
        v = kf(t, [0, .38, .52, .64, 1], [(0, upright, 0, .15, .1), (.16, upright - .30, 0, 1.15, .2), (-.02, .05, .15, -.75, .85), (-.03, .02, .15, -.80, .6), (0, upright, 0, .15, .1)]); p = Pose(sk); F.air(p, v[0] * k, .10 * k * pulse(t, .4, .52, .6, .9), v[1], 0, v[2], 0, 0, v[4], .3, .4)
        for S, g in (('L', 1), ('R', -1)): w = v[3]; f = pulse(t, .36, .50, .66, .9); p.turn('wing1' + S, 0, -g * .75 * f, g * w); p.turn('wing2' + S, 0, -g * .30 * f, g * w * .35); p.turn('wing3' + S, 0, -g * .2 * f, g * w * .30)
        return p
    C.bake('attack2', gust, 1.0, False, marks=dict(strike=.53)); C.bake('hit', lambda t: (lambda e, p: (F.air(p, -.10 * k * e, -.15 * k * e, upright - .35 * e, .35 * e, 0, -.3 * e, .5 * e, .6 * e, .2, .4), F.flap(p, t, amp * (1 - .4 * e), .12 + .4 * e, .3 * e))[1])(pulse(t, 0, .2, .4, 1), Pose(sk)), .45, False)

    def die(t): a = smooth(0, .25, t); b = smooth(.15, .80, t) ** 1.8; h = F.J['hips'][1]; p = Pose(sk); F.air(p, -(h - .13 * k) * b, .1 * b, upright * (1 - b) + .10 * b, 1.1 * a * (1 - b) + .35 * b, .5 * b, .3 * b, .6 * b, .5 * a, .1, .6); w = .9 * a * (1 - b) - .25 * b; [(p.turn('wing1' + S, 0, g * .55 * b, g * (w - .15 * b)), p.turn('wing2' + S, 0, -g * .5 * b, g * (w * .8 + .12 * b)), p.turn('wing3' + S, 0, g * .7 * b, g * (w * .7 + .15 * b))) for S, g in (('L', 1), ('R', -1))]; return p
    C.bake('die', die, 1.25, False)


@beast
def qua_sat():
    """The raven with an iron beak: blades among its feathers, talons of iron."""
    y0 = 1.25; J = dict(hips=(0, y0, -.12), chest=(0, y0 + .02, .10), neck=(0, y0 + .08, .26), head=(0, y0 + .17, .38), nose=(0, y0 + .12, .72), jaw=(0, y0 + .135, .42), w1=(.095, y0 + .08, .14), w2=(.36, y0 + .10, .06), w3=(.66, y0 + .10, .18), tip=(1.02, y0 + .10, .10), thigh=(.07, y0 - .08, -.08), shin=(.085, y0 - .20, -.02), foot=(.085, y0 - .34, -.08), toe=(.085, y0 - .36, .02), tail=(0, y0 + .01, -.32))
    F = Flyer(J, dict(hips=.12, chest=.14, neck=.08, head=.07, wing=.035, leg=.018)); J = F.J; sk, M = F.sk, F.M; flows(sk, 'chest', [(.09, y0 + .15, .08), (0, y0 + .19, .08), (-.09, y0 + .15, .08)], (0, -.01, -.19)); sk.add('orbit', 'root', (0, y0, 0)); sk.shield('chest', (0, y0 + .02, .06), (0, y0, -.16), .12); g = np.random.default_rng(4)
    c = Clay((-.26, y0 - .30, -.46), (.26, y0 + .32, .56), .008); c.ball((0, y0, .06), (.125, .135, .185), 0); c.ball((0, y0 - .005, -.14), (.105, .105, .170), .08); c.cone((0, y0 + .05, .18), J['head'], .095, .070, .06); c.ball((0, y0 + .175, .395), (.068, .068, .085), .03); c.cone(J['thigh'], J['shin'], .052, .026, .03, sym=True); c.ball((.046, y0 + .188, .435), (.018, .015, .018), .01, '-', sym=True); c.cone((.030, y0 + .212, .425), (.050, y0 + .200, .465), .012, .009, .014, sym=True); p = c.part(3600, stuff=FEATHER, slot=1, col=(.7, .7, .7)); p.uv[:] = (.1, .3); M.add(p, ['hips', 'chest', 'neck', 'head', 'thighL', 'thighR'], eps=.02, soft=6)
    r, nn = strew(p, 560, 3, lambda m: (m[:, 1] > y0 - .16) * 1. * (np.linalg.norm(m - A(0, y0 + .165, .47), axis=1) > .07)); q = []
    for a, n in zip(r, nn): f = A(0, -.10, -1) - n * (A(0, -.10, -1) @ n); hd = smooth(.25, .36, a[2]); q.append(plume(a - n * .004, unit(f) + n * .16, n, (.115 - .055 * hd) * g.uniform(.8, 1.15), .026 - .010 * hd, .10, 5, 0., 1, np.ones(3) * g.uniform(.75, 1.15)))
    M.add(join(q), ['hips', 'chest', 'neck', 'head', 'thighL', 'thighR'], eps=.03, soft=0)
    for i in range(9): x = (i - 4) / 4; M.add(plume((x * .022, y0 + .215 - .02 * abs(x), .395 - .03 * abs(x)), (x * .35, .75, -1), (0, 1, .6), .15 - .03 * abs(x), .013, -.12, 6, 0., 2), 'head', soft=0)
    # beak of iron
    t = np.linspace(0, 1, 14); ub = curve([(0, y0 + .180, .445), (0, y0 + .185, .55), (0, y0 + .155, .67), (0, y0 + .085, .735)], 14); M.add(tube(ub, np.stack([.040 * (1 - t ** 1.6 * .95), .044 * (1 - t ** 1.8 * .93)], 1), 12, ref=(1, 0, 0), stuff=METAL, slot=3, edge=np.repeat(smooth(.5, 1, t), 13)), 'head', soft=0); lb = curve([(0, y0 + .135, .43), (0, y0 + .118, .54), (0, y0 + .108, .665)], 10); t = np.linspace(0, 1, 10); M.add(tube(lb, np.stack([.030 * (1 - t ** 1.6 * .93), .017 * (1 - t ** 1.8 * .9)], 1), 10, ref=(1, 0, 0), stuff=METAL, slot=3, col=(.8, .8, .8)), 'jaw', soft=0); [M.add(lathe([(0, .005), (.004, .004), (.006, 0)], 8, stuff=METAL, slot=3).map(onto_((g_, .3, 0)), (g_ * .036, y0 + .185, z)), 'head', soft=0) for g_ in (1, -1) for z in (.475, .505)]; [M.add(eye_((g_ * .0545, y0 + .186, .442), .0145, (g_, .1, .6)), 'head') for g_ in (1, -1)]
    # wings
    W1, W2, W3, TP = J['w1'], J['w2'], J['w3'], J['tip']; wb = tube(np.concatenate([curve([W1 - A(.05, .02, 0), W1, (W1 + W2) / 2 + A(0, 0, .02), W2], 10), curve([W2, (W2 + W3) / 2 + A(0, .0, -.01), W3], 8)[1:], curve([W3, TP], 6)[1:]]), np.linspace(.036, .010, 22), 9, stuff=FEATHER, slot=1, col=(.6, .6, .6)); wb.uv[:] = (.1, .3); M.add(wb, ['chest', 'wing1L', 'wing2L', 'wing3L'], eps=.02, mirror=True); wq = {1: [], 2: [], 3: []}; U = A(0, 1, 0)
    for i in range(10): f = i / 9; an = .10 + 1.18 * f; wq[3].append(plume(W3 + (TP - W3) * (1 - f * .95), (np.cos(an), 0, -np.sin(an)), U, .50 - .10 * f + .06 * np.sin(PI * f), .034, .10, 9, -.0016 * i, 1, (.9, .9, .9), None, .42))
    for i in range(11): f = (i + .5) / 11; an = 1.30 + .22 * f; wq[2].append(plume(W3 + (W2 - W3) * f, (np.cos(an), 0, -np.sin(an)), U, .40 - .03 * f, .036, .12, 8, -.0016 * (i + 10), 1, (.9, .9, .9), None, .40))
    for i in range(8): f = (i + .5) / 8; an = 1.50 + .12 * f; wq[1].append(plume(W2 + (W1 - W2) * f, (np.cos(an), -.05, -np.sin(an)), U, .36 - .05 * f, .038, .12, 7, -.0016 * (i + 21), 1, (.9, .9, .9), None, .42))
    for row, (L, dy, n) in enumerate(((.20, .010, 13), (.125, .020, 15), (.08, .028, 16))):
        for i in range(n): f = (i + .5) / n; an = 1.30 + .25 * f; wq[2].append(plume(W3 + (W2 - W3) * f + A(0, dy, .010), (np.cos(an), .02, -np.sin(an)), U, L, .025, .10, 5, 0, 2 if row == 1 else 1, np.ones(3) * g.uniform(.85, 1.15)))
        for i in range(n - 3): f = (i + .5) / (n - 3); wq[1].append(plume(W2 + (W1 - W2) * f + A(0, dy + .006, .015), (.05, .02, -1), U, L, .027, .10, 5, 0, 2 if row == 1 else 1, np.ones(3) * g.uniform(.85, 1.15)))
        for i in range(n - 4): f = (i + .5) / (n - 4); an = .35 + .95 * f; wq[3].append(plume(W3 + (TP - W3) * (1 - f * .95) + A(0, dy * .8, .006), (np.cos(an), .02, -np.sin(an)), U, L * (.9 + .1 * f), .022, .10, 5, 0, 2 if row == 1 else 1, np.ones(3) * g.uniform(.85, 1.15)))
    for i in range(70): f = i / 69; k_, a_, b_ = (1, W1, W2) if f < .45 else (2, W2, W3) if f < .85 else (3, W3, TP); u = f / .45 if f < .45 else (f - .45) / .40 if f < .85 else (f - .85) / .15 * .8; w = g.uniform(-.9, 1.2); an = g.uniform(-.2, .2); wq[k_].append(plume(a_ + (b_ - a_) * u + A(0, .032 * np.cos(w) * (1 - .6 * f), .030 * np.sin(w) * (1 - .6 * f)), (.35 + an, .05, -1), (0, np.cos(w), np.sin(w)), .085 * g.uniform(.8, 1.2), .017, .16, 5, 0, 1, np.ones(3) * g.uniform(.8, 1.2)))
    for k_ in (1, 2, 3): M.add(join(wq[k_]), 'wing%dL' % k_, soft=0, mirror=True)
    r, nn = strew(p, 90, 13, lambda m: (m[:, 1] < y0 - .10) * (np.abs(m[:, 0]) > .03) * 1.); M.add(join([plume(a - n * .003, A(n[0] * .3, -1, -.45 + n[2] * .2), n, .10 * g.uniform(.8, 1.2), .020, .10, 5, 0, 1, np.ones(3) * g.uniform(.8, 1.1)) for a, n in zip(r, nn)]), ['hips', 'thighL', 'thighR'], eps=.02, soft=0)
    for i in range(3): f = i / 3; an = .30 + .5 * f; M.add(slab([(-.013, 0), (-.017, .20), (0, .40 - .05 * i), (.017, .20), (.013, 0)], .004, .0015, stuff=METAL, slot=3).map(np.stack([A(np.sin(an), 0, np.cos(an)), A(np.cos(an), 0, -np.sin(an)), A(0, 1, 0)], 1), W3 + (TP - W3) * (.85 - .3 * f) + A(0, .016, 0)), 'wing3L', soft=0, mirror=True)
    for i in range(9): x = (i - 4) / 4; M.add(plume((x * .035, y0 + .01 - .0016 * abs(i - 4), -.28), (x * .42, -.03, -1), U, .46 - .07 * abs(x), .036, .06, 8, -.0016 * i, 1, (.9, .9, .9), None, .40), 'tail1', soft=0)
    [M.add(plume((x * .05, y0 + .04, -.24), (x * .30, .0, -1), U, .20, .034, .10, 5, 0, 2), 'tail1', soft=0) for x in np.linspace(-1, 1, 6)]
    M.add(tube([J['shin'], J['foot'] + A(0, .02, 0), J['foot']], [.017, .012, .014], 8, n=8, stuff=HIDE, slot=0, col=hexc('3a3632')), ['thighL', 'shinL'], mirror=True)
    for w, L in ((0, 1.), (.55, .9), (-.55, .9), (PI, .8)): d = A(np.sin(w), 0, np.cos(w)); P = J['foot']; M.add(horn([P, P + d * .055 * L + A(0, .006, 0), P + d * .085 * L + A(0, -.012, 0)], .0125, 8, 7, col=hexc('3a3632'), slot=0, stuff=HIDE), 'footL', mirror=True, soft=0); M.add(horn([P + d * .070 * L + A(0, .004, 0), P + d * .115 * L + A(0, -.004, 0), P + d * .130 * L + A(0, -.050, 0)], .0105, 9, 7, slot=3, stuff=METAL), 'footL', mirror=True, soft=0)
    C = Clips(sk); flyclips(F, C, 1., .72, .60, .40, (2.2, 6.5)); hit = lambda z: c.hit(A(0, y0 + .5, z)[None], A(0, -1, 0), 0.)[0]
    fit = Fit(sk, (A(0, y0 + .225, .39), unit(A(0, 1, -.1)), A(0, 0, 1), .056, .064, 'head'), [(hit(z), unit(A(0, 1, dz)), b, s_) for z, dz, b, s_ in ((.24, .3, 'neck', .6), (.12, .1, 'chest', .8), (0, 0, 'chest', .85), (-.12, -.05, 'hips', .75), (-.23, -.15, 'hips', .6))], [(A(g_ * .15, y0 + .125, .12), unit(A(g_ * .5, 1, 0)), 'wing1' + S, .8) for g_, S in ((1, 'L'), (-1, 'R'))], [('shin' + S, J['shin'] * A(g_, 1, 1), J['foot'] * A(g_, 1, 1), .016) for g_, S in ((1, 'L'), (-1, 'R'))] + [('wing2' + S, J['w2'] * A(g_, 1, 1), J['w3'] * A(g_, 1, 1), .036) for g_, S in ((1, 'L'), (-1, 'R'))], (A(0, y0 + .10, .27), unit(A(0, .6, .8)), .105, .110, 'neck'), [(A(g_ * .016, y0 + .100, z), 'jaw', .8) for g_ in (1, -1) for z in (.60, .50)], (A(0, y0, 0), .42, .42, 'chest'), .82, c, .022); clans.finish(OUT + '/qua_sat', sk, M, C, fit, dict(main='3b414e', second='5d6a80', metal='8f98a3', cloth='4a2a3a', glow='ff5a3a', pale='c9c4b8'))


def onto_(n): return clans.onto(n)


@beast
def doi_do():
    """The red bat: a fox's face, ears like sails, wings of thin red hide."""
    y0 = 1.30; J = dict(hips=(0, y0 - .02, -.10), chest=(0, y0 + .02, .08), neck=(0, y0 + .07, .19), head=(0, y0 + .12, .27), nose=(0, y0 + .09, .42), jaw=(0, y0 + .095, .29), w1=(.085, y0 + .08, .10), w2=(.30, y0 + .16, .02), w3=(.62, y0 + .14, .20), tip=(1.22, y0 + .12, .06), thigh=(.05, y0 - .09, -.14), shin=(.075, y0 - .15, -.22), foot=(.080, y0 - .24, -.24), toe=(.08, y0 - .27, -.20), tail=(0, y0 - .04, -.22))
    F = Flyer(J, dict(hips=.10, chest=.12, neck=.07, head=.07, wing=.024, leg=.016)); J = F.J; sk, M = F.sk, F.M; W3 = J['w3']; tips = [A(1.22, y0 + .12, .06), A(1.10, y0 + .10, -.34), A(.80, y0 + .08, -.60), A(.50, y0 + .06, -.62)]
    for S, g in (('L', 1), ('R', -1)): [sk.add('fin%d%s' % (i, S), 'wing3' + S, W3 * A(g, 1, 1), tips[i] * A(g, 1, 1), .012) for i in range(4)]; sk.add('ear' + S, 'head', A(g * .036, y0 + .175, .265), A(g * .075, y0 + .34, .25), .02)
    flows(sk, 'chest', [(.08, y0 + .13, .05), (0, y0 + .16, .05), (-.08, y0 + .13, .05)], (0, -.02, -.16)); sk.add('orbit', 'root', (0, y0, 0)); sk.shield('chest', (0, y0, .06), (0, y0 - .02, -.12), .11)
    c = Clay((-.22, y0 - .28, -.34), (.22, y0 + .30, .50), .007); c.ball((0, y0 + .015, .05), (.115, .120, .135), 0); c.ball((0, y0 - .02, -.10), (.085, .088, .130), .07); c.cone((0, y0 + .05, .13), J['head'], .080, .066, .05); c.ball((0, y0 + .125, .280), (.070, .068, .072), .03); c.cone((0, y0 + .118, .32), (0, y0 + .098, .395), .040, .024, .03); c.ball((.048, y0 + .105, .295), (.024, .030, .034), .03, sym=True); c.cone(J['thigh'], J['shin'], .036, .018, .03, sym=True); c.cone(J['shin'], J['foot'], .018, .012, .02, sym=True); c.ball((.036, y0 + .140, .340), (.017, .014, .017), .008, '-', sym=True); c.cone((0, y0 + .112, .402), (.0, y0 + .128, .412), .016, .010, .008); c.cone((0, y0 + .082, .33), (0, y0 + .078, .42), .007, .005, .005, '-', flat=(4.2, .8, 1)); p = c.part(4200, stuff=HAIR, slot=1); v = p.v; W = sk.weigh(p, ['hips', 'chest', 'neck', 'head', 'thighL', 'thighR', 'shinL', 'shinR'], .02, soft=6); jw = smooth(y0 + .083, y0 + .077, v[:, 1]) * smooth(.29, .33, v[:, 2]); W *= (1 - jw)[:, None]; W[:, sk.i('jaw')] += jw; nz = np.linalg.norm(v - A(0, y0 + .118, .415), axis=1) < .022; p.stuff[nz] = SKIN; p.slot[nz] = 0; p.col[nz] = hexc('6a2a2c'); furry(p, 0); M.add(p, w=W)
    pelt(M, p, 2000, .056, .0046, (0, -.25, -1), ['hips', 'chest', 'neck', 'head', 'thighL', 'thighR'], 1, seed=2, where=lambda m: (m[:, 2] < .365) * 1. * (np.linalg.norm(np.stack([np.abs(m[:, 0]) - .042, m[:, 1] - y0 - .14, m[:, 2] - .335], 1), axis=1) > .024), lift=.36, tip=(1.3, 1.25, 1.2), size=lambda x: 1 - .66 * smooth(.20, .33, x[:, 2]), sides=3, segs=3); pelt(M, p, 640, .105, .0062, lambda x: np.stack([x[:, 0] * 5, .3 + 0 * x[:, 0], -.4 + 0 * x[:, 0]], 1), ['chest', 'neck'], 2, seed=6, where=lambda m: smooth(.08, .16, m[:, 2]) * (m[:, 2] < .25), lift=.60, tip=(1.3, 1.3, 1.3), sides=3); [M.add(eye_((g * .0425, y0 + .1415, .3375), .0145, (g * .6, .15, 1)), 'head') for g in (1, -1)]
    for S, g in (('L', 1), ('R', -1)):
        a, b = A(g * .040, y0 + .165, .268), A(g * .085, y0 + .375, .245); t = np.linspace(0, 1, 10); G = np.stack([[a * (1 - k_) + b * k_ + A(np.cos(w) * .062 * np.sin(PI * (.20 + .80 * k_)) ** .75, 0, .030 * np.sin(w) * -(1 - k_) ** .5 + .006) for w in np.linspace(0, PI, 9)] for k_ in t]); M.add(sheet(G, .004, (0, 0, 1), stuff=SKIN, slot=2, col=(1.1, 1.1, 1.1)), 'ear' + S, soft=0); [M.add(tube(G[:-1, j], .0022, 4, stuff=SKIN, slot=2, col=(.7, .7, .7)), 'ear' + S, soft=0) for j in (2, 4, 6)]
    for g in (1, -1): M.add(horn([(g * .015, y0 + .080, .398), (g * .015, y0 + .058, .402), (g * .013, y0 + .036, .396)], .0058, 8, 6), 'head'); M.add(horn([(g * .012, y0 + .070, .388), (g * .013, y0 + .085, .391)], .0040, 6, 6), 'jaw'); [M.add(horn([(g * x, y0 + .080, z), (g * x, y0 + .068, z)], .0036, 5, 5), 'head') for x, z in ((.021, .380), (.025, .365), (.028, .350))]
    # wings: arm, fingers, and the skin between them
    W1, W2 = J['w1'], J['w2']; M.add(tube(np.concatenate([curve([W1 - A(.05, .03, 0), W1, W2], 9), curve([W2, W3], 8)[1:]]), np.linspace(.034, .015, 16), 8, stuff=HAIR, slot=1), ['chest', 'wing1L', 'wing2L'], eps=.015, mirror=True); U = A(0, 1, 0)
    for i, q in enumerate(tips): M.add(tube(curve([W3, (W3 + q) / 2 + A(0, .025, 0) + (q - W3)[[2, 1, 0]] * A(.06, 0, -.06), q], 12), np.linspace(.0115, .0035, 12), 7, stuff=SKIN, slot=2, col=(.75, .75, .75)), 'fin%dL' % i, mirror=True, soft=0)
    M.add(horn([W3, W3 + A(-.01, .03, .05), W3 + A(-.02, .005, .085)], .010, 9, 7, col=(.5, .5, .5)), 'wing3L', mirror=True, soft=0)

    def panel(Pf, Wf, nu, nv, col=(1, 1, 1)):
        u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); G = Pf(u[..., None], v[..., None]); q = sheet(G, .0025, U, (.5, .5), hem=False, stuff=SKIN, slot=2, col=col); ve = .82 + .20 * np.abs(np.sin(v * PI)) + .10 * noise(np.stack([u * 6, v * 9, 0 * u], -1)); q.col = q.col * np.tile(ve.ravel(), 2)[:, None]; W = np.zeros((len(q.v), len(sk.names)))
        for b, w in Wf(np.tile(u.ravel(), 2), np.tile(v.ravel(), 2)): W[:, sk.i(b)] += w
        M.add(q, w=W, mirror=True)
    for i in range(3): a, b = tips[i], tips[i + 1]; panel(lambda u, v, a=a, b=b: W3 + ((a - W3) * (1 - v) + (b - W3) * v) * u * (1 - .20 * np.sin(PI * v) * u ** 2) + A(0, -.030, 0) * np.sin(PI * v) * u, lambda u, v, i=i: [('fin%dL' % i, 1 - v), ('fin%dL' % (i + 1), v)], 12, 9)
    top = np.concatenate([W1 * A(.6, 1, 1)[None] + A(0, -.01, 0), curve([W1, W2], 5), curve([W2, W3], 7)[1:]]); nT = len(top); bot0 = A(.055, y0 - .10, -.24); bot = lambda s_: bot0 * (1 - s_) + tips[3] * s_ + A(0, 0, .13) * np.sin(PI * s_) + A(0, -.02, 0) * np.sin(PI * s_)
    def Pt(u, v): s_ = u[..., 0] * (nT - 1); T_ = np.stack([np.interp(s_, np.arange(nT), top[:, k_]) for k_ in range(3)], -1); return T_ * (1 - v) + bot(u) * v + A(0, -.035, 0) * np.sin(PI * v) * np.sin(PI * u)
    def Wt(u, v): s_ = u * (nT - 1); a = np.clip(1 - s_ / 1.5, 0, 1); b = np.clip((s_ - 4) / 2, 0, 1) * (s_ < 99); w1 = (1 - a) * (1 - b); fz = smooth(.75, 1, u); return [('chest', a * (1 - v)), ('wing1L', w1 * (1 - v)), ('wing2L', b * (1 - fz) * (1 - v)), ('wing3L', b * fz * (1 - v)), ('hips', (1 - u) * v), ('fin3L', u * v)]
    panel(Pt, Wt, 18, 10); panel(lambda u, v: J['tail'] * (1 - v) + (A(.075, y0 - .20, -.25) * u + J['tail'] * (1 - u)) * v + A(0, .0, -.04) * v * (1 - u), lambda u, v: [('hips', 1 + 0 * u)], 4, 4)
    for i in range(4): M.add(horn([J['foot'] + A((i - 1.5) * .009, 0, 0), J['foot'] + A((i - 1.5) * .014, -.022, .012), J['foot'] + A((i - 1.5) * .014, -.040, .0)], .0055, 7, 5, col=(.4, .4, .4)), 'footL', mirror=True, soft=0)
    C = Clips(sk); of = F.flap

    def flap(p, t, amp=.75, base=.12, sweep=.0, fold=.35, twist=.25, n=1.):
        of(p, t, amp, base, sweep, fold * .7, twist, n); f = max(0, np.cos(TAU * (n * t - .05))) * fold + sweep * .5; [[p.turn('fin%d%s' % (i, S), 0, g * -f * (.10 + .20 * i) * .8, g * -.10 * np.sin(TAU * (n * t - .30)) * i * .3) for i in range(4)] for S, g in (('L', 1), ('R', -1))]; p.turn('earL', .08 * wave(t, 2)); p.turn('earR', .08 * wave(t, 2, .2)); return p
    F.flap = flap; flyclips(F, C, .85, .80, .42, .30, (2.4, 6.8), -.55); hit = lambda z: c.hit(A(0, y0 + .5, z)[None], A(0, -1, 0), 0.)[0]
    fit = Fit(sk, (A(0, y0 + .185, .275), unit(A(0, 1, -.05)), A(0, 0, 1), .048, .055, 'head'), [(hit(z), unit(A(0, 1, dz)), b, s_) for z, dz, b, s_ in ((.12, .2, 'chest', .62), (.02, 0, 'chest', .72), (-.08, -.05, 'hips', .66), (-.18, -.2, 'hips', .5))], [(A(g * .125, y0 + .125, .085), unit(A(g * .5, 1, 0)), 'wing1' + S, .68) for g, S in ((1, 'L'), (-1, 'R'))], [('wing2' + S, W2 * A(g, 1, 1), W3 * A(g, 1, 1), .020) for g, S in ((1, 'L'), (-1, 'R'))] + [('shin' + S, J['shin'] * A(g, 1, 1), J['foot'] * A(g, 1, 1), .014) for g, S in ((1, 'L'), (-1, 'R'))], (A(0, y0 + .075, .20), unit(A(0, .5, .8)), .100, .100, 'neck'), [(A(g * .012, y0 + .072, z), 'jaw', .62) for g in (1, -1) for z in (.385, .350)], (A(0, y0, 0), .36, .36, 'chest'), .72, c, .030); clans.finish(OUT + '/doi_do', sk, M, C, fit, dict(main='6a1c20', second='8e2f2e', metal='8a8078', cloth='4a1a24', glow='ffd24a', pale='ece0cc'))


# ---------------------------------------------------------------- the toad and the spider
def flip(sk, J, a, b):
    """The toad on its back."""
    p = Pose(sk); p.move('hips', .05 * b, (-.12 * a) * (1 - b) + .16 * np.sin(PI * b) - .03 * b, 0); p.turn('hips', 0, 0, 2.95 * b); p.turn('jaw', .35); p.turn('head', -.15); [(p.turn('arm' + S, 0, 0, g * .7 * b), p.turn('fore' + S, 0, 0, -g * .5 * b), p.turn('thigh' + S, 0, g * -.3 * b, g * .45 * b), p.turn('shin' + S, .3 * b, 0, -g * .2 * b)) for S, g in (('L', 1), ('R', -1))]; return p


def leaf_pad(r): a = np.linspace(.35, TAU - .35, 15); q = np.linspace(0, 1, 4); G = np.stack([np.stack([np.sin(a) * r * k_, .10 * r * k_ ** 2 + .05 * r * np.sin(a * 4) * k_ ** 2, np.cos(a) * r * k_], 1) for k_ in q]); return sheet(G, .003, (0, 1, 0), hem=False, stuff=CLOTH, col=hexc('5f8a3c'))


if __name__ == '__main__':
    import beasts_men, bay_thu; BRUN.update(beasts_men.MEN); BRUN.update(bay_thu.THU); run_all(BRUN, sys.argv[1:] or list(BRUN))
