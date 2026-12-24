"""Armour as a smith makes it: every plate is a surface P(u, v) of its own, so that flutes, rims, rivets and scrolls lie on it exactly.
And a gauntlet whose fingers have bones of their own and close round a shaft as far as the shaft lets them, no further."""
from clay import *
from beasts import _orb

TAU = 2 * np.pi; GOLD = hexc('d2a044'); DARK = hexc('1c1b24'); WORN = hexc('6a6880')


def bare(p, keep):
    """Only these faces, and only the points they use."""
    f = p.f[keep]; ids, inv = np.unique(f, return_inverse=True); p.f = inv.reshape(-1, 3)
    for a in ('v', 'n', 'col', 'uv', 'stuff', 'slot', 'glow', 'edge', 'group'): setattr(p, a, getattr(p, a)[ids])
    return p


class Plate:
    """fn(u, v) gives points (metres) for u 0..1 and v -1..1. cen: what lies under it, so that it knows its outside. loop: v runs once round and meets itself."""
    def __init__(s, fn, nu=40, nv=60, cen=None, loop=False, thick=.010):
        s.fn, s.loop, s.thick = fn, loop, thick; s.U, s.V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij'); s.G = fn(s.U, s.V); s.sg = 1.
        n = s.nor(s.U, s.V); o = s.G - (s.G.mean((0, 1)) if cen is None else np.asarray(cen, float)); s.sg = 1. if (n * o).sum() > 0 else -1.

    def nor(s, u, v):
        e = 2e-3; u, v = np.asarray(u, float), np.asarray(v, float); lo, hi = np.maximum(u - e, 0), np.minimum(u + e, 1)
        if s.loop: a, b = v - e, v + e
        else: a, b = np.maximum(v - e, -1), np.minimum(v + e, 1)
        return s.sg * unit(np.cross(s.fn(hi, v) - s.fn(lo, v), s.fn(u, b) - s.fn(u, a)))

    def at(s, u, v, lift=0.): return s.fn(np.asarray(u, float), np.asarray(v, float)) + s.nor(u, v) * lift

    def steel(s, ink=None, col=DARK, seed=0., back=False, wear=1., stuff=METAL, soot=1., inkcol=GOLD):
        """ink(u, v): 1 where gold is laid into the steel."""
        n = s.nor(s.U, s.V); p = sheet(s.G, s.thick, n, (1, 1), stuff=stuff); K = s.G.size // 3; p.n[:K] = n.reshape(-1, 3); p.n[K:2 * K] = -n.reshape(-1, 3); g = s.G
        def near(ax): a = np.pad(g, [(1, 1) if i == ax else (0, 0) for i in range(3)], mode='edge'); return (np.take(a, range(2, a.shape[ax]), ax) + np.take(a, range(0, a.shape[ax] - 2), ax)) / 2
        lap = ((near(0) + near(1) - 2 * g) * n).sum(-1); st = (np.linalg.norm(np.diff(g, axis=0), axis=-1).mean() + np.linalg.norm(np.diff(g, axis=1), axis=-1).mean()) / 2; lap[[0, -1]] = 0
        if not s.loop: lap[:, [0, -1]] = 0
        lap = ndimage.gaussian_filter(lap / st, .7); e = smooth(.035, .16, -lap) * wear; h = smooth(.03, .16, lap) * soot
        v = s.G.reshape(-1, 3); q = np.asarray(col) * (.78 + .44 * fbm(v + seed, 3.2, 3))[:, None]; e, h = e.ravel()[:, None], h.ravel()[:, None]; q = (q * (1 - e) + WORN * e) * (1 - .55 * h)
        if ink is not None: l = np.clip(ink(s.U, s.V), 0, 1).ravel()[:, None]; q = q * (1 - l) + inkcol * l * (.86 + .2 * fbm(v, 9.)[:, None])
        p.col[:K] = np.clip(q, 0, 1); p.col[K:] = np.asarray(col) * .55; p.edge[:K] = e[:, 0] * .5
        if not back: nf = (s.U.shape[0] - 1) * (s.U.shape[1] - 1) * 2; k = np.ones(len(p.f), bool); k[nf:2 * nf] = False; bare(p, k)
        return p

    # ---- what the goldsmith adds
    def line(s, u, v, r=.006, n=None, col=GOLD, lift=.3, sides=5, closed=False, stuff=METAL, glow=0., flat=.8, twist=0):
        """A wire of gold on the plate through (u, v)."""
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        if n: t = np.linspace(0, 1, len(u)); q = curve(np.stack([u, v], 1), n); u, v = np.clip(q[:, 0], 0, 1), (q[:, 1] if s.loop else np.clip(q[:, 1], -1, 1))
        N = s.nor(u, v); P = s.fn(u, v) + N * r * lift; m = len(P); rr = np.stack([np.full(m, r * flat), np.full(m, r)], 1) if np.ndim(r) == 0 else None
        if twist: a = np.linspace(0, twist * TAU, m, endpoint=not closed); rr = rr * (1 + .24 * np.sin(a))[:, None]
        return tube(P, rr, sides, ref=N, closed=closed, stuff=stuff, col=col, edge=.4, glow=glow)

    def rim(s, r=.007, sides='uUvV', col=GOLD, n=60, **k):
        """Rolled edges: u the first row, U the last, v and V the two long sides."""
        t = np.linspace(-1, 1, n); w = np.linspace(0, 1, n); o = []
        if s.loop: a = t[:-1]; return join([s.line(0 * a + (q == 'U'), a, r, col=col, closed=True, **k) for q in sides if q in 'uU'])
        if set(sides) >= set('uUvV'): m = n // 2; a, b = np.linspace(-1, 1, n)[:-1], np.linspace(0, 1, m)[:-1]; u = np.r_[0 * a, b, 0 * a + 1, 1 - b]; v = np.r_[a, 0 * b + 1, -a, 0 * b - 1]; return s.line(u, v, r, col=col, closed=True, **k)
        for q in sides: o.append(s.line(0 * t + (q == 'U'), t, r, col=col, **k) if q in 'uU' else s.line(w, 0 * w + (1 if q == 'V' else -1), r, col=col, **k))
        return join(o)

    def rivets(s, u, v, r=.008, col=GOLD, sides=6):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); P, N = s.fn(u, v), s.nor(u, v); return join([_orb((0, 0, 0), r, sides, (1, .75, 1), stuff=METAL, col=col, edge=.4).map(frame(n) @ np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]).T, p) for p, n in zip(P, N)])

    def ink_(s, u0, v0, pts, r, taper=True, **k):
        """A free stroke: pts are metres along u and v from (u0, v0), as if the plate were flat there."""
        e = 1e-3; q = np.asarray(pts, float); ku = np.linalg.norm(s.fn(np.array(min(u0 + e, 1.)), np.array(v0)) - s.fn(np.array(u0 - e), np.array(v0))) / (min(u0 + e, 1.) - u0 + e); kv = np.linalg.norm(s.fn(np.array(u0), np.array(v0 + e)) - s.fn(np.array(u0), np.array(v0 - e))) / (2 * e)
        u, v = np.clip(u0 + q[:, 0] / ku, .012, .988), v0 + q[:, 1] / kv; v = v if s.loop else np.clip(v, -.988, .988); N = s.nor(u, v); t = np.linspace(0, 1, len(q)); w = r * (np.sin(np.pi * (.12 + .88 * (1 - t))) ** .7 * .75 + .25 if taper else 1 + 0 * t); w[-1] = r * .25 if taper else r
        return tube(s.fn(u, v) + N * r * .25, np.stack([w * .7, w], 1), 5, ref=N, stuff=METAL, col=GOLD, edge=.4)

    def scroll(s, u0, v0, size, ang=0., hand=1, r=.005, turns=1.35, leaves=3, n=20):
        """A vine: a stem that rolls itself up, with leaves on its back."""
        t = np.linspace(0, 1, n); a = hand * turns * TAU * t ** 1.25; R = size * (1 - t) ** .9 * .52 + size * .05; c = A(np.cos(ang), np.sin(ang)); s_ = A(-np.sin(ang), np.cos(ang)); cen = c * size * .75
        sp = cen[None] - (np.cos(a) * R)[:, None] * c[None] - (np.sin(a) * R)[:, None] * s_[None]; st = cen - c * R[0]; stem = np.linspace(0, 1, 8)[:-1, None] * st[None]; line = np.r_[stem, sp]; o = [s.ink_(u0, v0, line, r)]
        for i in range(leaves):
            j = 7 + int(n * (.10 + .20 * i)); d = unit(line[j + 1] - line[j - 1]); w = -hand * A(-d[1], d[0]); L = size * (.42 - .08 * i); q = np.linspace(0, 1, 7)[:, None]; o.append(s.ink_(u0, v0, line[j] + d * L * q * (1 - .35 * q) + w * L * .75 * q ** 1.7, r * .9))
        return join(o)


def round_(a, b, front, r, half=np.pi, nu=30, nv=60, **k):
    """A plate round a limb from a to b. front: where v = 0 looks; half: how far it reaches to each side; r(u, ang) its distance from the bone."""
    a, b = A(*a), A(*b); T = unit(b - a); F = A(*front); F = unit(F - T * (F @ T)); S = np.cross(T, F)

    def fn(u, v): w = v * half; q = r(u, w); return a + (b - a) * u[..., None] + (np.cos(w)[..., None] * F + np.sin(w)[..., None] * S) * np.asarray(q)[..., None]
    return Plate(fn, nu, nv, cen=(a + b) / 2, loop=half > 3.14, **k)


ridge = lambda w, wide: np.exp(-np.abs(w / wide) ** 1.3)          # a keel along the middle
flutes = lambda ph: 1 - np.abs(np.sin(np.pi * ph))                 # hollows between sharp combs: one comb at every whole number


# ---------------------------------------------------------------- the gauntlet
class Gauntlet:
    """A steel hand. In its own space: a along the fingers, o to the back of the hand, t to the thumb; lengths in units of the body times size."""
    KN = np.array([(.098, .004, .0365), (.103, .005, .0120), (.099, .004, -.0125), (.090, .001, -.0355)]); LEN = np.array([(.047, .031, .026), (.053, .035, .028), (.049, .033, .027), (.039, .026, .023)]); NAMES = ('tro', 'giua', 'nhan', 'ut'); RF = (.0125, .0116, .0104)
    TH = np.array([(.018, -.010, .034), (.0455, -.0295, .0590), (.0560, -.0790, .0570), (.0850, -.1010, .0420)])      # the thumb when it closes over the fingers

    def __init__(s, h, size=1., shaft=.0215):
        s.h, s.size, s.shaft = h, size, shaft; J = h.J; d = h.d2; b = A(.766, .643, 0); b = unit(b - d * (b @ d)); t = np.cross(d, b); assert t[2] > 0; s.T = np.stack([d, b, unit(t)], 1); s.k = h.k * size; s.o = J['hand']; s.C = A(.0850, -.018 - shaft - .0010, 0); sk = h.sk
        s.THr = [s.TH[0]]; [s.THr.append(s.THr[-1] + unit(A(*w)) * np.linalg.norm(s.TH[i + 1] - s.TH[i])) for i, w in enumerate(((.72, -.36, .58), (.84, -.42, .34), (.88, -.44, .18)))]; s.THr = np.array(s.THr); s.lock = [s.close(i) for i in range(4)]
        for S, g in (('L', 1), ('R', -1)):
            m = A(g, 1, 1); P = lambda q: s.P(q) * m; r = .012 * s.k
            for n, K, L in zip(s.NAMES, s.KN, s.LEN):
                up = 'hand' + S; q = K.copy()
                for j in range(3): e = q + A(L[j], 0, 0); sk.add('%s%d%s' % (n, j + 1, S), up, P(q), P(e), r); up = '%s%d%s' % (n, j + 1, S); q = e
            up = 'hand' + S
            for j in range(3): sk.add('cai%d%s' % (j + 1, S), up, P(s.THr[j]), P(s.THr[j + 1]), r); up = 'cai%d%s' % (j + 1, S)
            i = sk.i('item' + S); old = sk.pos[i].copy(); sk.pos[i] = P(s.C); q = sk.cap.get('item' + S)
            if q is not None: sk.cap['item' + S] = (q[0] + sk.pos[i] - old, q[1] + sk.pos[i] - old, q[2], q[3])
        h.grip = s.P(s.C)

    def P(s, q): return s.o + (np.asarray(q, float) @ s.T.T) * s.k

    def close(s, i):
        """How far each joint of finger i bends until its flesh touches the shaft."""
        q = s.KN[i][:2].copy(); th = 0.; out = []; C = s.C[:2]
        for j in range(3):
            gap = s.shaft + s.RF[j] + .0010; best = th
            for w in np.linspace(th, th + 1.95, 400):
                d = A(np.cos(w), -np.sin(w)); x = np.clip((C - q) @ d, 0, s.LEN[i][j]); 
                if np.linalg.norm(q + d * x - C) >= gap: best = w
                elif w > th + .02 and best > th: break
            out.append(best - th); th = best; q = q + A(np.cos(th), -np.sin(th)) * s.LEN[i][j]
        return out

    def bend(s, p, S, curl=.3, hold=0., point=0., splay=0.):
        """curl 0 flat .. 1.25 a fist; hold 1: closed round the shaft; point 1: the first finger stretched, 2: the first two, a blade held between them."""
        M = np.diag([-1., 1, 1]); f = np.clip(curl / 1.25, 0, 1); put = lambda n, R: p.R.__setitem__(n + S, R if S == 'L' else M @ R @ M); zt, b, d = -s.T[:, 2], s.T[:, 1], s.T[:, 0]
        for i, n in enumerate(s.NAMES):
            c = f * (1 - np.clip(point - i, 0, 1) * (i < 2)) * (.90 + .07 * i) + .03 * i * (f > .02); free = A(1.22 * c + .05, 1.50 * c + .06, .85 * c + .04); w = free * (1 - hold) + A(*s.lock[i]) * hold
            put(n + '1', rot(b, (1.4 - i) * (.030 + .085 * splay) * (1 - hold) * (1 - .8 * f) * s.side) @ rot(zt, w[0])); put(n + '2', rot(zt, w[1])); put(n + '3', rot(zt, w[2]))
        G = np.eye(3); q = max(hold, smooth(.45, 1., f) * .92)
        for j in range(3):
            a, e = unit(s.T @ (s.THr[j + 1] - s.THr[j])), unit(s.T @ (s.TH[j + 1] - s.TH[j])); x = np.cross(a, e); full = np.arctan2(np.linalg.norm(x), a @ e); R = rot(unit(x), full * q) if full > 1e-4 else np.eye(3)      # this joint as seen from the hand
            put('cai%d' % (j + 1), G.T @ R); G = R
        for n in ('fing', 'fing2', 'thumb'): p.R.pop(n + S, None)

    cuff = 'foreL'      # the bone the cuff rides on
    fine = 1.      # a hand seen from farther off needs fewer triangles
    side = 1.      # splay opens away from the middle finger

    def build(s, M, seed=0.):
        """The glove under the steel, and the plates on every joint."""
        nu_, nv_, sd_ = (9, 15, 5) if s.fine == 1 else (6, 9, 3); k = s.k; add = lambda q, b, soft=0, **o: M.add(q, b, soft=soft, mirror=True, **o); W = lambda q: q.map(s.T, s.o)
        # the glove: dark leather, one soft skin over all the bones
        lo, hi = A(-.075, -.060, -.075) * k, A(.235, .050, .110) * k; c = Clay(lo, hi, .0021 * k); c.cone(A(-.060, 0, 0) * k, A(.010, 0, 0) * k, .034 * k, .031 * k, .01, flat=(1, .82, 1)); c.block(A(.048, -.001, 0) * k, A(.050, .0165, .0440) * k, .014 * k, .02 * k); c.ball(A(.030, -.010, .028) * k, A(.034, .014, .018) * k, .016 * k); c.ball(A(.040, -.010, -.028) * k, A(.040, .011, .016) * k, .014 * k)
        c.path(s.THr * k, np.array([.0165, .0138, .0122, .0060]) * k, .006 * k); I = s.h.sk.i; nb = len(s.h.sk.names)
        def leather(p): p.col[:] = hexc('201a1d'); p.col *= (.75 + .5 * fbm(p.v + 3, 60., 2))[:, None]; q = p.v / k; W(p); return p, q, np.zeros((len(p.v), nb))
        p, q, w = leather(c.part(int(3600 * s.fine), stuff=LEATHER)); seg = lambda x, a, b_: np.linalg.norm(x - (a + np.clip(((x - a) @ (b_ - a)) / ((b_ - a) @ (b_ - a)), 0, 1)[:, None] * (b_ - a)), axis=1)
        dt = np.min([seg(q, s.THr[j], s.THr[j + 1]) - .013 for j in range(3)], 0); dp = np.maximum(np.abs(q[:, 2]) - .046, 0) + np.maximum(np.abs(q[:, 1]) - .017, 0); isth = (dt < np.where(q[:, 0] < .11, dp, 9)) & (q[:, 2] > .02); tt = smooth(.0, .03, (q - s.THr[0]) @ unit(s.THr[1] - s.THr[0])); w[:, I('handL')] = 1.
        ax = [unit(s.THr[j + 1] - s.THr[j]) for j in range(3)]; b2 = smooth(-.008, .008, (q[isth] - s.THr[1]) @ unit(ax[0] + ax[1])); b3 = smooth(-.007, .007, (q[isth] - s.THr[2]) @ unit(ax[1] + ax[2])); a = tt[isth]
        w[isth, I('handL')] = 1 - a; w[isth, I('cai1L')] = a * (1 - b2); w[isth, I('cai2L')] = a * b2 * (1 - b3); w[isth, I('cai3L')] = a * b2 * b3; fo = smooth(.004, -.045, q[:, 0]); w *= (1 - fo)[:, None]; w[:, I(s.cuff)] += fo; add(p, None, w=w)
        for n, K, L, R in zip(s.NAMES, s.KN, s.LEN, range(4)):      # each finger is a skin of its own, rooted in the palm: no two of them can ever stick together
            q = K - A(.012, 0, 0); f = Clay((K - A(.034, .034, .024)) * k, (K + A(L.sum() + .02, .034, .024)) * k, .0021 * k)
            for j in range(3): e = K + A(L[:j + 1].sum() - (.012 if j == 2 else 0), 0, 0); f.cone(q * k, e * k, s.RF[j] * k * (1.04 if j == 0 else 1.), (s.RF[j + 1] if j < 2 else .0062) * k, .003 * k); q = K + A(L[:j + 1].sum(), 0, 0)
            p, q, w = leather(f.part(int(1300 * s.fine), stuff=LEATHER)); x = q[:, 0] - K[0]; a = smooth(-.012, .010, x); b2 = smooth(L[0] - .008, L[0] + .008, x); b3 = smooth(L[0] + L[1] - .007, L[0] + L[1] + .007, x); w[:, I('handL')] = 1 - a
            for j, v in ((1, a * (1 - b2)), (2, a * b2 * (1 - b3)), (3, a * b2 * b3)): w[:, I('%s%dL' % (n, j))] = v
            add(p, None, w=w)
        # plates of the fingers: three on each, the last one a claw
        for i, (n, K, L) in enumerate(zip(s.NAMES, s.KN, s.LEN)):
            q = K.copy()
            for j in range(3):
                r0 = s.RF[j] + .0034; l = L[j]; tip = j == 2
                def rr(u, w, r0=r0, tip=tip): return (r0 * (1 - (.72 * u ** 2.2 if tip else .12 * u)) + .0030 * ridge(w, .30) * (1 - .4 * u) + .0016 * smooth(.16, .0, u) + (0 if tip else .0022 * smooth(.80, 1., u))) * k
                a0, a1 = q + A(-.004 if j else -.002, 0, 0), q + A(l + (.010 if tip else -.003), -.003 if tip else 0, 0); f = round_(a0 * k, a1 * k, (0, 1, 0), rr, 1.62, nu_, nv_, thick=.0016 * k); o = [f.steel(col=DARK * 1.25, seed=seed + i), f.line(np.full(nv_, .03), np.linspace(-1, 1, nv_), .0017 * k, sides=sd_)]
                if not tip: o.append(f.line(np.full(nv_, .97), np.linspace(-1, 1, nv_), .0013 * k, sides=sd_))
                if j < 2: o.append(f.rivets([.5, .5], [-.62, .62], .0021 * k, sides=6))
                add(W(join(o)), '%s%dL' % (n, j + 1)); q = q + A(l, 0, 0)
            # the knuckle: a cap and a thorn of gold
            c_ = K + A(-.002, .0125, 0); t_ = np.linspace(0, 1, 9)[:, None]; add(W(join([_orb(c_ * k, .0125 * k, 12, (1.05, .62, .92), stuff=METAL, col=DARK * 1.5, edge=.3), tube((c_ + A(.002, .004, 0) + A(.010, .026, 0) * t_ + A(-.006, 0, 0) * t_ ** 2) * k, np.stack([.0056 * (1 - t_[:, 0]) ** .8 + .0004] * 2, 1) * k, 7, stuff=METAL, col=GOLD * .95, edge=.4)])), '%s1L' % n)
        # the thumb
        for j in range(3):
            a0, a1 = s.THr[j], s.THr[j + 1]; ax_ = unit(a1 - a0); out = unit(A(.25, .60, .75) - ax_ * (A(.25, .60, .75) @ ax_)); r0 = (.0205, .0172, .0150)[j]; tip = j == 2; f = round_((a0 + ax_ * (.002 if j else .006)) * k, (a1 + ax_ * (.008 if tip else -.002)) * k, out, lambda u, w, r0=r0, tip=tip: (r0 * (1 - (.70 * u ** 2.2 if tip else .13 * u)) + .0030 * ridge(w, .30) * (1 - .4 * u)) * k, 1.35, nu_, nv_, thick=.0016 * k); add(W(join([f.steel(col=DARK * 1.25, seed=seed + 9), f.line(np.full(nv_, .03), np.linspace(-1, 1, nv_), .0017 * k, sides=sd_)])), 'cai%dL' % (j + 1))
        # the back of the hand: one plate with a sun, and two hoops over the wrist
        def back(u, v): t = v * (.0475 + .003 * u - .006 * (1 - u) ** 2); x = -.004 + (.096 - .010 * v ** 2 + .004 * v) * u; o_ = .0270 + .0035 * (1 - u) - .013 * np.abs(v) ** 2.4 + .0042 * ridge(v, .10) * smooth(0, .3, u) + .0022 * flutes(v * 2) * smooth(.35, .9, u) - .003 * u; return np.stack([x, o_, t], -1) * k
        f = Plate(back, *((22, 41) if s.fine == 1 else (12, 25)), cen=A(.05, -.03, 0) * k, thick=.0022 * k); a = np.arange(20) / 20 * TAU; add(W(join([f.steel(col=DARK * 1.2, seed=seed + 4, back=True), f.rim(.0026 * k, n=70 if s.fine == 1 else 40, sides='uUvV'), f.ink_(.40, 0., np.stack([np.cos(a), np.sin(a)], 1) * .0125 * k, .0018 * k, False)] + [f.ink_(.40, 0., np.linspace(.0155, .027 if i % 2 else .034, 5)[:, None] * k * A(np.cos(i / 10 * TAU), np.sin(i / 10 * TAU)), .0022 * k) for i in range(10)] + [f.rivets([.1, .1, .9, .9], [-.8, .8, -.85, .85], .0032 * k, sides=7)] + [_orb(f.at(.40, 0., .001 * k), .0085 * k, 14, (1, .55, 1), stuff=GLOW, col=hexc('ff5a26'), glow=.9)])), 'handL')
        for i, (x0, x1, r0, b_) in enumerate(((-.030, -.002, .0385, 'handL'), (-.052, -.022, .0405, s.cuff))): f = round_(A(x0, 0, 0) * k, A(x1, 0, 0) * k, (0, 1, 0), lambda u, w, r0=r0: r0 * k * (1 - .10 * np.sin(w) ** 2 * 0 - .16 * np.cos(w) ** 2 + .05 * u), np.pi, 5 if s.fine == 1 else 3, 40 if s.fine == 1 else 25, thick=.002 * k); add(W(join([f.steel(col=DARK * 1.2, seed=seed + 5 + i, back=True), f.rim(.0022 * k, 'U', n=48 if s.fine == 1 else 25)])), b_)
