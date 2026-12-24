"""A human body: joints, clay for trunk, arms, hands and boots, and a wardrobe cut to fit it."""
from clay import *
from bones import *
import head as H
import nguoi159

GOLD = hexc('c99a45'); STEEL = hexc('a9b0b8'); IRON = hexc('6b7077'); BRASS = hexc('b58a4a')
SQ = lambda a: 1 / (abs(np.cos(a)) ** 6 + abs(np.sin(a)) ** 6) ** (1 / 6)          # a tube with a nearly square section


class Human:
    def __init__(s, tall=1.78, fem=0., wide=1., belly=0., limb=1., headk=1.13, leg=1., child=0., bust=0., seed=1, arm=1., full=True):
        s.k = k = tall / 1.78; s.fem, s.belly, s.limb, s.seed = fem, belly, limb, seed; s.hk = headk * (.94 + .06 * k) * (1 - .035 * fem) * (1 + .05 * child); L = leg * k; s.wide = wide * (1 - .10 * fem) * (1 - .06 * child)
        hy = .93 * L; up = lambda y: hy + (y - .93) * k; s.up = up; w = s.wide * k; J = s.J = {}
        J['hips'] = A(0, hy, 0); J['spine'] = A(0, up(1.06), .0); J['chest'] = A(0, up(1.21), .0); J['neck'] = A(0, up(1.465), -.022 * k); J['head'] = A(0, up(1.546), .006 * k)
        d = A(.643, -.766, 0); d2 = unit(A(.60, -.78, .20))
        J['clavi'] = A(.030 * w, up(1.432), .0); J['arm'] = A(.174 * w, up(1.412), -.012 * k); J['fore'] = J['arm'] + d * .275 * k * arm; J['hand'] = J['fore'] + d2 * .245 * k * arm; s.d, s.d2 = d, d2
        J['thigh'] = A(.092 * k * (1 + .05 * fem), hy - .035 * k, 0); J['shin'] = A(.098 * k, .50 * L, .006); J['foot'] = A(.102 * k, .088 * k, -.018 * k); J['toe'] = A(.108 * k, .024 * k, .105 * k); s.nk = 1.0; s.khop(J)
        sk = s.sk = Skel(); b = s.belly; z = k * limb; new = nguoi159.Full(s) if full else None; F = new.fingers() if full else {}      # full: the 159 bones of BO-XUONG-NGUOI.md, the old ones under their old names
        sk.add('root', None, (0, 0, 0)); sk.add('hips', 'root', J['hips'], (0, up(.98), 0), .13 * k); sk.add('spine', 'hips', J['spine'], (0, up(1.14), 0), (.115 + .05 * b) * k); full and sk.add('spine_002', 'spine', (0, up(1.135), 0), J['chest'], .12 * k); sk.add('chest', 'spine_002' if full else 'spine', J['chest'], (0, up(1.36), 0), .125 * k); sk.add('neck', 'chest', J['neck'], J['head'], .05 * k); hd = J['head']; hk = s.hk
        full and sk.add('spine_005', 'neck', (J['neck'] + hd) / 2, hd, .05 * k); sk.add('head', 'spine_005' if full else 'neck', hd, hd + A(0, .15, 0) * hk, .08 * hk); full and sk.add('face', 'head', hd + A(0, .040, .020) * hk); FC = 'face' if full else 'head'; sk.add('jaw', FC, hd + A(0, .062, .012) * hk)
        for S, g in (('L', 1), ('R', -1)):
            m = A(g, 1, 1); e = hd + H.EY * m * hk; sk.add('lid' + S, FC, e); sk.add('eye' + S, FC, e); sk.add('clavi' + S, 'chest', J['clavi'] * m, J['arm'] * m * .8 + J['clavi'] * m * .2, .05 * k); sk.add('arm' + S, 'clavi' + S, J['arm'] * m, J['fore'] * m, .048 * z, .042 * z); sk.add('fore' + S, 'arm' + S, J['fore'] * m, J['hand'] * m, .040 * z, .028 * z); h = J['hand']; bn = A(.766, .643, 0)
            sk.add('hand' + S, 'fore' + S, h * m, (h + d2 * .06 * k) * m, .026 * z); 
            if full:      # the middle finger and the thumb keep their old names; the other bones come after
                for q, pa in (('palm_01_', 'hand'), ('palm_02_', 'hand')): a_, b_, r1, r2 = F[q]; sk.add(q + S, pa + S, a_ * m, b_ * m, r1, r2)
                for n_, q, pa in (('fing', 'f_middle_01_', 'palm_02_'), ('fing2', 'f_middle_02_', 'fing'), ('thumb', 'thumb_01_', 'palm_01_')): a_, b_, r1, r2 = F[q]; sk.add(n_ + S, pa + S, a_ * m, b_ * m, r1, r2)
                old = lambda n_, a_, b_, r1: sk.old.__setitem__(n_, (a_, b_, r1, r1)); old('fing' + S, (h + d2 * .086 * k) * m, (h + d2 * .12 * k) * m, .016 * z); old('fing2' + S, (h + d2 * .124 * k) * m, (h + d2 * .175 * k) * m, .013 * z); old('thumb' + S, (h + d2 * .035 * k + A(0, 0, .024 * k)) * m, (h + d2 * .075 * k + A(-.01, 0, .058 * k)) * m, .012 * z)
            else: sk.add('fing' + S, 'hand' + S, (h + d2 * .086 * k) * m, (h + d2 * .12 * k) * m, .016 * z); sk.add('fing2' + S, 'fing' + S, (h + d2 * .124 * k) * m, (h + d2 * .175 * k) * m, .013 * z); sk.add('thumb' + S, 'hand' + S, (h + d2 * .035 * k + A(0, 0, .024 * k)) * m, (h + d2 * .075 * k + A(-.01, 0, .058 * k)) * m, .012 * z)
            s.grip = h + d2 * .082 * k - bn * .024 * k; sk.add('item' + S, 'hand' + S, s.grip * m)
            sk.add('thigh' + S, 'hips', J['thigh'] * m, J['shin'] * m, .078 * z, .056 * z); sk.add('shin' + S, 'thigh' + S, J['shin'] * m, J['foot'] * m, .054 * z, .040 * z); sk.add('foot' + S, 'shin' + S, J['foot'] * m, J['toe'] * m, .040 * z, .034 * z); sk.add('toe' + S, 'foot' + S, J['toe'] * m, (J['toe'] + A(0, 0, .06 * k)) * m, .028 * z)
        if full: new.add(); sk.full = new
        s.M = Model(sk); s.TR = ['hips', 'spine', 'chest']; s.ARML = ['chest', 'claviL', 'armL', 'foreL']; s.build_trunk(bust)
        sk.meta = dict(tall=tall, hips=hy, k=k)
        sk.shield('chest', J['chest'] + A(0, .02, -.01) * k, (0, up(1.34), -.015 * k), .125 * k); sk.shield('hips', J['hips'] + A(0, .04, 0), J['hips'] - A(0, .03, 0), .135 * k)
        for S, g in (('L', 1), ('R', -1)): m = A(g, 1, 1); sk.shield('thigh' + S, J['thigh'] * m, J['shin'] * m, .082 * z); sk.shield('shin' + S, J['shin'] * m, J['foot'] * m, .066 * z)

    def khop(s, J): """Chỗ để một người có thân riêng dời khớp trước khi dựng xương."""

    def rows(s, grow=0.):
        k, w, f, b, up = s.k, s.wide * s.k, s.fem, s.belly, s.up; g = grow
        R = [(.83, .152 + .010 * f, .112, -.006), (.93, .170 + .012 * f + .02 * b, .120 + .02 * b, -.008 + .01 * b), (1.03, .148 - .016 * f + .045 * b, .106 - .006 * f + .055 * b, .002 + .035 * b), (1.14, .154 - .014 * f + .045 * b, .108 - .004 * f + .055 * b, .006 + .038 * b), (1.27, .176 - .012 * f + .015 * b, .118 + .012 * b, .006 + .012 * b), (1.37, .172, .108, -.004), (1.43, .118, .082, -.014), (1.485, .062, .060, -.020)]
        return [(up(y), (x * (w if y > 1.1 else k * (.6 + .4 * s.wide)) + g), z * k + g, c * k) for y, x, z, c in R]

    def build_trunk(s, bust):
        J, k, z = s.J, s.k, s.k * s.limb; up = s.up; lo = A(-.62 * k * max(s.wide, 1), min(.72 * k, J['hips'][1] - .22 * k), -.30 * k); hi = A(.62 * k * max(s.wide, 1), up(1.56), .36 * k); c = Clay(lo, hi, .0075 * k); c.loft(s.rows(), 0, pw=2.25)
        c.cone(J['clavi'] + A(.02, 0, -.012) * k, J['arm'] + A(-.002, -.004, 0) * k, .048 * k, .047 * z, .05, sym=True); c.ball(J['arm'] + A(.004, -.012, 0) * k, A(.050, .056, .053) * z, .03, sym=True)
        c.ball((.072 * s.wide * k, up(1.31), .085 * k), A(.075, .055, .040) * k, .05, sym=True); c.ball((.09 * k, up(1.31), -.085 * k), A(.07, .08, .035) * k, .06, sym=True)
        if bust: c.ball((.066 * k, up(1.285), .098 * k), A(.052, .054, .046) * k * bust, .04, sym=True)
        s.trunk = c; a = Clay(lo, hi, .0075 * k); a.d = c.d.copy(); s.sleeves(a, 0.); s.body = a

    def sleeves(s, c, grow, cuff=1., loose=0., k=.03):
        J, z = s.J, s.k * s.limb; e = J['fore'] + (J['hand'] - J['fore']) * cuff
        c.cone(J['arm'], J['fore'], .050 * z + grow, .041 * z + grow + loose * .3, k, sym=True)
        if cuff > 0: c.cone(J['fore'], e, .041 * z + grow + loose * .3, (.041 + (.030 - .041) * cuff) * z + grow + loose, k, sym=True)
        return c

    # ---- wardrobe
    def shirt(s, grow=.010, cuff=.96, loose=.008, low=.93, collar=None, col='8a8578', amp=1., tris=9000, stuff=CLOTH, arms=True, slot=0, open_neck=1.475, hole=.158):
        """A garment over trunk and arms, creased at the elbows, the waist and under the arms."""
        J, k, up = s.J, s.k, s.up; c = s.trunk.like(); c.d -= grow; core = c.like()
        if arms: s.sleeves(c, grow, cuff, loose)
        elif hole: x = np.abs(c.ax[0][:, None, None]); y_ = c.ax[1][None, :, None]; c.d = np.maximum(c.d, np.float32((x - (hole - .022 * np.exp(-((y_ - up(1.33)) / .06) ** 2)) * k * s.wide) * .9))
        E, S = J['fore'], J['arm']; ph = s.seed * 1.7

        def crease(p):
            q = p.copy(); q[:, 0] = np.abs(q[:, 0]); d = s.d; t = (q - S) @ d; arm = smooth(-.02, .06, t); L = np.linalg.norm(E - S); tt = t / L; rr = np.where(arm[:, None] > .5, np.stack([t * 46, q[:, 2] * 12 + ph, (q @ A(.766, .643, 0)) * 12], 1), np.stack([p[:, 0] * 11 + p[:, 1] * 14 + ph, p[:, 1] * 30 - np.abs(p[:, 0]) * 22, p[:, 2] * 11], 1)) / k
            n = noise(rr + 40); f = 1 - np.abs(2 * n - 1); n2 = fbm(p + ph, 14, 2) - .5; el = np.exp(-((tt - 1) / .22) ** 2) + .6 * np.exp(-((tt - 1.75) / .22) ** 2) + .35 * np.exp(-((tt - .12) / .2) ** 2); wa = np.exp(-((p[:, 1] - up(1.05)) / .055) ** 2) + .5 * np.exp(-((p[:, 1] - up(1.33)) / .07) ** 2) + .25; m = arm * (.25 + el) + (1 - arm) * wa; return -(f ** 3 - .25) * .0105 * amp * m - n2 * .007 * amp
        c.bend(crease); core.bend(crease); c.core = core
        if loose > .012: c.d = np.maximum(c.d, -(s.cuffhole(c, cuff, grow, loose)))
        y = c.ax[1][None, :, None]; c.d = np.maximum(c.d, np.float32(up(low) - y)); 
        c.day_du = c.like()
        if isinstance(open_neck, tuple): rx, rz, z0 = (e * k for e in open_neck); r_ = np.hypot(c.ax[0][:, None, None] / rx, (c.ax[2][None, None, :] - z0) / rz); c.d = np.maximum(c.d, np.float32(np.where(y > up(1.25), np.maximum((1 - r_) * min(rx, rz), y - up(1.492)), -1)))      # cổ tròn: khoét một ống quanh cổ
        else: c.d = np.maximum(c.d, np.float32(np.where(np.abs(c.ax[0][:, None, None]) < .12 * k, y - up(open_neck), -1)))
        p = c.part(tris, stuff=stuff, slot=slot); p.col[:] = hexc(col); s.M.add(p, s.TR + (['claviL', 'claviR', 'armL', 'armR', 'foreL', 'foreR'] if arms else ['claviL', 'claviR']) + ['neck'], eps=.02, soft=8); return c

    def cuffhole(s, c, cuff, grow, loose):
        J = s.J; q = J['fore'] + (J['hand'] - J['fore']) * (cuff - .10); o = J['fore'] + (J['hand'] - J['fore']) * (cuff + .5); h = c.like(); h.d[:] = .2; r = (.041 + (.030 - .041) * cuff) * s.k * s.limb + grow + loose; h.cone(q, o, r * .55, r * 1.1, .005, sym=True); return h.d

    def trousers(s, grow=.010, col='4a4440', amp=1., low=.10, loose=.004, tris=6000, slot=0, stuff=CLOTH):
        J, k, z = s.J, s.k, s.k * s.limb; c = Clay((-.24 * k * max(1, s.wide), .02, -.20 * k), (.24 * k * max(1, s.wide), J['hips'][1] + .10 * k, .22 * k), .0075 * k); c.loft([r for r in s.rows(grow)[:3]], 0, pw=2.2); T, N, F = J['thigh'], J['shin'], J['foot']
        for g in (1,): c.path([T + A(.004, .02, 0), T * .5 + N * .5 + A(.004, 0, .008) * k, N], [.090 * z + grow, .076 * z + grow, .058 * z + grow + loose], .02, sym=True); c.path([N, N * .62 + F * .38 + A(.002, 0, -.014) * k, F], [.058 * z + grow + loose, .060 * z + grow + loose, .044 * z + grow + loose * 1.5], .02, sym=True)

        def crease(p): n = noise(np.stack([p[:, 0] * 14 + 9, p[:, 1] * 40 + 14 * np.sin(p[:, 0] * 30), p[:, 2] * 14], 1) / k + s.seed); f = 1 - np.abs(2 * n - 1); m = np.exp(-((p[:, 1] - N[1]) / .06) ** 2) + np.exp(-((p[:, 1] - F[1] - .06) / .06) ** 2) + .8 * np.exp(-((p[:, 1] - T[1]) / .05) ** 2) + .2; return -(f ** 2 - .35) * .012 * amp * m
        c.bend(crease); y = c.ax[1][None, :, None]; c.d = np.maximum(c.d, np.float32(low * k - y)); p = c.part(tris, stuff=stuff, slot=slot); p.col[:] = hexc(col); s.M.add(p, ['hips', 'thighL', 'thighR', 'shinL', 'shinR'], eps=.018, soft=8); s.legs = c; return c

    def boots(s, high=.36, col='4a3222', grow=.012, straps=2, buckle=GOLD, cuffcol=None, fur=None, slot=0, soft=0.):
        J, k, z = s.J, s.k, s.k * s.limb; F, N, T = J['foot'], J['shin'], J['toe']; x = F[0]; c = Clay((x - .11 * k, -.01, -.14 * k), (x + .13 * k, high * k + .06, .24 * k), .005 * k); top = high * k; m = N * ((top - F[1]) / (N[1] - F[1])) + F * (1 - (top - F[1]) / (N[1] - F[1]))
        r1 = .058 * z + grow; c.path([m + A(0, 0, -.004 * k), F + (m - F) * .45 + A(.002, 0, -.012) * k, F + A(0, .03 * k, -.002)], [r1, .053 * z + grow, .040 * z + grow], .02); c.ball(F + A(0, -.040, -.022) * k, A(.037, .046, .044) * k, .03); c.path([F + A(0, -.012, .012) * k, F + A(.003, -.040, .075) * k, F + A(.006, -.054, .130) * k], np.array([.040, .034, .027]) * k, .035, flat=(1.12, 1, 1)); c.ball(F + A(.006, -.056, .128) * k, A(.044, .030, .052) * k, .025); c.ball(F + A(.004, -.056, .070) * k, A(.045, .030, .05) * k, .03)
        c.bend(lambda p: -((1 - np.abs(2 * noise(np.stack([p[:, 0] * 12, p[:, 1] * 46 + p[:, 2] * 30, p[:, 2] * 14], 1) / k + s.seed) - 1)) ** 2 - .35) * .0075 * (.3 + np.exp(-((p[:, 1] - F[1] - .03 * k) / .045) ** 2)) * (1 + soft)); y = c.ax[1][None, :, None]; c.d = np.maximum(c.d, np.float32(np.maximum(.012 * k - y, y - top))); c.cone(m + A(0, -.03, 0), m + A(0, .05, 0), r1 - .008, r1 - .004, .002, '-')
        bind = ['shinL', 'footL', 'toeL']; p = c.part(3600, stuff=LEATHER, slot=slot); p.col[:] = hexc(col); s.M.add(p, bind, eps=.012, mirror=True); a = np.linspace(0, 2 * np.pi, 25)[:-1]; so = np.stack([x + k * (.004 + .008 * np.sin(np.clip(np.cos(a), -1, 1) * 1.2) + (.046 + .006 * np.cos(a)) * np.sin(a)), F[2] + k * (.056 + .128 * np.cos(a))], 1); q = slab(so * [1, 1], .022 * k, .004, (0, .011 * k, 0), rot((1, 0, 0), -np.pi / 2) @ np.diag([1, -1, -1.]), stuff=LEATHER, col=hexc('2a1d15')); s.M.add(q, ['footL', 'toeL'], mirror=True)
        sb = lambda y, w=.014, cl='3a2618', lift=.002: s.band(c, y, w * k, .004, cl, ['shinL', 'footL'], cen=F * (1 - (y - F[1]) / (N[1] - F[1])) + N * ((y - F[1]) / (N[1] - F[1])), mirror=True, lift=lift)
        for i in range(straps):
            y = F[1] + .035 * k + i * (top - F[1] - .08 * k) / max(straps, 1) + .02; r, pts, nn = sb(y); j = int(np.argmax(pts[:, 2] + .6 * pts[:, 0])); s.buckle(pts[j], nn[j], .013 * k, buckle, ['shinL', 'footL'], mirror=True)
        if cuffcol: sb(top - .018 * k, .034, cuffcol, .003)
        if fur: r = c.hit(np.stack([m[0] + .2 * np.cos(a), np.full(24, top - .012), m[2] + .2 * np.sin(a)], 1), np.stack([-np.cos(a), a * 0, -np.sin(a)], 1)); s.furband(r, 160, .05 * k, .008, fur, bind, seed=3, mirror=True)
        s.boot = c; return c

    def ring(s, c, y, n=40, cen=(0, 0, 0), lift=0., tilt=0.):
        c = getattr(c, 'core', c); a = np.arange(n) / n * 2 * np.pi; d = np.stack([np.sin(a), a * 0, np.cos(a)], 1); o = np.stack([cen[0] + d[:, 0] * .45, np.full(n, y) + tilt * d[:, 2], cen[2] + d[:, 2] * .45], 1); p = c.hit(o, -d, lift); return p, c.slope(p)

    def band(s, c, y, wide, thick, col, bind, cen=(0, 0, 0), lift=.002, tilt=0., stuff=LEATHER, mirror=False, n=40, slot=0, eps=.02, smoothk=2):
        """A belt or hoop lying on the clay at height y."""
        p, nn = s.ring(c, y, n, cen, lift, tilt)
        for _ in range(smoothk): p = (np.roll(p, 1, 0) + 2 * p + np.roll(p, -1, 0)) / 4
        t = tube(p, np.tile([thick, wide], (n, 1)), 10, ref=nn * [1, .2, 1], closed=True, shape=SQ, stuff=stuff, slot=slot, col=hexc(col) if isinstance(col, str) else col); t.edge = np.tile((np.abs(np.sin(np.arange(11) / 10 * 2 * np.pi)) > .8) * 1., n + 1) * .7; s.M.add(t, bind, eps=eps, mirror=mirror); return t, p, nn

    def buckle(s, p, n, r, col, bind, mirror=False, round_=False):
        R = frame(n); q = [tube(np.array([[r * 1.0, r * .9, 0], [-r * 1.0, r * .9, 0], [-r * 1.0, -r * .9, 0], [r * 1.0, -r * .9, 0]]), r * .22, 6, closed=True, stuff=METAL, col=col, edge=.5) if not round_ else tube(np.stack([np.cos(np.arange(14) / 14 * 6.2832), np.sin(np.arange(14) / 14 * 6.2832), np.zeros(14)], 1) * r, r * .24, 6, closed=True, stuff=METAL, col=col, edge=.4), tube([[-r, 0, r * .1], [r * .9, 0, r * .25]], r * .14, 6, stuff=METAL, col=col * .8)]
        s.M.add(join(q).map(R, p + n * .005), bind, mirror=mirror, soft=0)

    def strap(s, c, pts, wide, col, bind, thick=.0035, lift=.003, n=28, stuff=LEATHER, mirror=False, closed=False, slot=0):
        q = curve(pts, n); q = c.onto(q, lift)
        for _ in range(2): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        t = tube(q, np.tile([thick, wide], (n, 1)), 10, ref=c.slope(q), shape=SQ, stuff=stuff, slot=slot, col=hexc(col) if isinstance(col, str) else col, closed=closed); t.edge[:] = 0; s.M.add(t, bind, eps=.02, mirror=mirror); return q, c.slope(q)

    def skirt(s, y0, y1, flare=.10, folds=9, amp=.012, col='8a8578', trim=None, split=0., grow=.014, rows=18, cols=72, a0=0., a1=2 * np.pi, thick=.005, stuff=CLOTH, hem=0., legs=1., slot=0, wave=1., base=None, trimw=.06, trimslot=0, bend=None, edgefn=None):
        """Cloth hanging from the waist, whole or a part of the round (a0..a1, 0 = front, counted to the left side)."""
        J, k = s.J, s.k; c = base if base is not None else s.trunk; t = np.linspace(0, 1, rows); a = np.linspace(a0, a1, cols); Y0 = max(y0, c.lo[1] + .02); n = 64; r0, _ = s.ring(c, Y0, n, lift=grow); rr = np.linalg.norm(r0[:, [0, 2]], axis=1); R0 = np.interp(a % (2 * np.pi), np.arange(n + 1) / n * 2 * np.pi, np.r_[rr, rr[0]]); R0 = np.convolve(np.r_[R0[:1].repeat(3), R0, R0[-1:].repeat(3)], np.ones(7) / 7, 'valid'); g = np.random.default_rng(s.seed + int(y1 * 100)); ph = g.random(3) * 6; T, Q = np.meshgrid(t, a, indexing='ij'); f = np.sin(Q * folds + ph[0] + .8 * np.sin(Q * 3 + ph[1])) + .35 * np.sin(Q * folds * 2.3 + ph[2]); R = R0[None] + flare * T ** .9 + amp * f * T ** .7 * (.4 + .6 * T) * 1.6; Y = y0 + (y1 - y0) * T + hem * T * np.sin(Q * 5 + ph[1]) * .5
        if edgefn is not None: Y = Y + T * edgefn(Q)
        G = np.stack([np.sin(Q) * R, Y, np.cos(Q) * R * .94], -1); G[..., 2] += (-.004 + .01 * s.belly) * k
        if bend is not None: G = bend(G, T, Q)
        p = sheet(G, thick, np.stack([np.sin(Q), Q * 0, np.cos(Q)], -1), ((y0 - y1), (a1 - a0) * .2), stuff=stuff, slot=slot, col=hexc(col)); q = np.concatenate([T.ravel()] * 2); edge = smooth(1 - trimw, 1 - trimw + .005, q); rest = len(p.v) - len(q)
        if trim is not None: p.col[:len(q)] = p.col[:len(q)] * (1 - edge[:, None]) + hexc(trim) * edge[:, None]
        tt = np.clip((y0 - p.v[:, 1]) / max(y0 - y1, .01), 0, 1); s.hang(p, tt, legs, y0); return p, G

    def hang(s, p, t, legs, y0):
        """Cloth over the legs is held by six pairs of small bones round the hips that the legs push and that swing."""
        sk = s.sk; k = s.k; J = s.J; hy = J['hips'][1]
        if not sk.has('sk0a'):
            s.skirts = []
            for i in range(6):
                a = (i + .5) / 6 * 2 * np.pi; d = A(np.sin(a), 0, np.cos(a) * .85) * .15 * k; q = J['hips'] + d; b = q + A(np.sin(a) * .04, -(hy - J['shin'][1]) * .92, np.cos(a) * .04); e = b + A(np.sin(a) * .02, -(J['shin'][1] - .1 * k), np.cos(a) * .02); sk.add('sk%da' % i, 'hips', q, b, .03); sk.add('sk%db' % i, 'sk%da' % i, b, e, .03); sk.springs.append(dict(root='sk%da' % i, end='sk%db' % i, tip=(0, -1, 0), stiff=2.6, drag=.55, grav=.35, r=.035, kind='skirt'))
        for q in s.M.parts:
            if q.w.shape[1] < len(sk.names): q.w = np.pad(q.w, ((0, 0), (0, len(sk.names) - q.w.shape[1])))
        W = np.zeros((len(p.v), len(sk.names))); a = np.arctan2(p.v[:, 0], p.v[:, 2]) % (2 * np.pi); x = a / (2 * np.pi) * 6 - .5; i0 = np.floor(x).astype(int); f = smooth(0, 1, x - i0); n = np.arange(len(p.v)); y = p.v[:, 1]; top = smooth(hy + .02 * k, hy - .14 * k, y); low = smooth(J['shin'][1] + .10 * k, J['shin'][1] - .12 * k, y); sp = smooth(J['spine'][1] - .03 * k, J['spine'][1] + .06 * k, y)
        for ii, ww in ((i0 % 6, 1 - f), ((i0 + 1) % 6, f)):
            np.add.at(W, (n, np.array([sk.i('sk%da' % q) for q in range(6)])[ii]), ww * top * (1 - low)); np.add.at(W, (n, np.array([sk.i('sk%db' % q) for q in range(6)])[ii]), ww * top * low)
        W[:, sk.i('hips')] += (1 - top) * (1 - sp); W[:, sk.i('spine')] += (1 - top) * sp; s.M.add(p, w=W)

    def hands(s, col=None, skin='d9a27c', glove=False, slot=0, grow=0., tris=3000):
        if s.__dict__.get('fine_hands') and not glove: return s.fine_hand(skin, slot)
        J, k = s.J, s.k * (.96 + .1 * (s.limb - 1)); h, d = J['hand'], s.d2; b = A(.766, .643, 0); b = unit(b - d * (b @ d)); zt = unit(np.cross(b, d)); zt = zt if zt[2] > 0 else -zt; g = grow; P = lambda a, o, t: h + (d * a + b * o + zt * t) * k; q = [P(-.03, 0, 0), P(.22, .05, .09), P(.1, -.1, -.07)]; c = Clay(np.min(q, 0) - .05, np.max(q, 0) + .05, .0026 * k); T = np.stack([d, b, zt], 1)
        c.cone(P(-.075, 0, 0), P(.0, 0, 0), .029 * k + g, .0255 * k + g, .01, flat=(1, 1, 1)); c.block(P(.045, 0, 0), A(.044, .0145, .036) * k + g, .012 * k, .018, turn=T); c.ball(P(.028, -.010, .022), A(.032, .015, .018) * k + g, .012, turn=T); c.ball(P(.04, -.010, -.022), A(.034, .012, .013) * k + g, .012, turn=T)
        for i, (t, L) in enumerate(((.0285, .94), (.0100, 1.03), (-.0085, .97), (-.0262, .78))):
            q = P(.078, .002, t); ang = .16 + .05 * i; pts = [q]; r = [.0098 * (.92 if i == 3 else 1)]
            for j, l in enumerate((.040, .027, .021)): u = d * np.cos(ang) - b * np.sin(ang) + zt * (t * .8); q = q + unit(u) * l * L * k; pts.append(q); r.append(.0098 - .0011 * (j + 1)); ang += .22
            c.path(pts, np.array(r) * k * (1.0 + .06 * (s.limb - 1)) + g, .005); [c.ball(e, (rr * 1.10) * k + g, .003) for e, rr in zip(pts[:3], r)]
        q = [P(.018, -.006, .028), P(.046, -.014, .050), P(.072, -.020, .058), P(.094, -.026, .058)]; c.path(q, np.array([.0145, .0125, .0108, .0092]) * k + g, .008); p = c.part(tris, stuff=LEATHER if glove else SKIN, slot=slot)
        if glove: p.col[:] = hexc(col)
        else: sk_ = hexc(skin); kn = np.exp(-(np.linalg.norm(p.v - P(.082, .008, 0), axis=1) / (.03 * k)) ** 2)[:, None]; p.col = sk_ * (.95 + .12 * fbm(p.v, 40)[:, None]) * (1 - kn * .3) + kn * .3 * hexc('b4604a')
        s.M.add(p, ['foreL', 'handL', 'fingL', 'fing2L', 'thumbL'], eps=.006, soft=4, mirror=True); s.handclay = c

    def fine_hand(s, skin, slot=0, tris=10000):
        """A man's hand seen from near: joints, sinews, nails and creases. Its joints stand exactly where hands() puts them, so every grip fits."""
        J, k = s.J, s.k * (.96 + .1 * (s.limb - 1)); h, d = J['hand'], s.d2; b = A(.766, .643, 0); b = unit(b - d * (b @ d)); zt = unit(np.cross(b, d)); zt = zt if zt[2] > 0 else -zt; P = lambda a, o, t: h + (d * a + b * o + zt * t) * k; q = [P(-.03, 0, 0), P(.22, .05, .09), P(.1, -.1, -.07)]; c = Clay(np.min(q, 0) - .05, np.max(q, 0) + .05, .00165 * k); T = np.stack([d, b, zt], 1); L_ = lambda v: (v - h) @ T / k
        c.cone(P(-.075, 0, 0), P(.0, 0, 0), .0275 * k, .0235 * k, .01, flat=(1, 1, 1)); c.block(P(.042, 0, 0), A(.040, .0125, .034) * k, .012 * k, .016, turn=T); c.ball(P(.028, -.011, .021), A(.033, .014, .017) * k, .010, turn=T); c.ball(P(.040, -.011, -.022), A(.036, .011, .012) * k, .010, turn=T); c.ball(P(.068, -.008, 0), A(.012, .009, .034) * k, .008, turn=T); c.ball(P(-.004, .012, -.018), (.0085 * k,) * 3, .008)
        tips, joints = [], []
        for i, (t, L) in enumerate(((.0285, .94), (.0100, 1.03), (-.0085, .97), (-.0262, .78))):
            q = P(.078, .002, t); ang = .16 + .05 * i; z = .90 if i == 3 else 1.; r = [.0096 * z, .0084 * z, .0077 * z, .0064 * z]
            c.cone(P(.012, .0125, t * .45), P(.074, .0105, t * .98), .0016 * k, .0024 * k, .006); c.ball(P(.076, .0045, t), A(.0105, .0095, .0092) * k * z, .005, turn=T)      # sinew and knuckle
            for j, l in enumerate((.040, .027, .021)):
                u = unit(d * np.cos(ang) - b * np.sin(ang) + zt * (t * .8)); n = unit(b * np.cos(ang) + d * np.sin(ang)); n = unit(n - u * (n @ u)); w = np.cross(u, n); e = q + u * l * L * k; m = (q + e) / 2; c.path([q, m, e], A(r[j], (r[j] + r[j + 1]) * .478, r[j + 1]) * k, .0025 if j else .0045); c.ball(m - n * .0016 * k, A(l * .30, r[j] * .80, r[j] * .86) * k, .004, turn=np.stack([u, n, w], 1))      # the pad below
                if j: c.ball(q + n * .0008 * k, A(.0072, r[j] * 1.06, r[j] * 1.09) * k, .0035, turn=np.stack([u, n, w], 1)); joints.append((q, u, n, w, r[j]))
                q = e; ang += .22
            tips.append((e, u, n, w, r[3] * 1.02))
        q = [P(.018, -.006, .028), P(.046, -.014, .050), P(.072, -.020, .058), P(.094, -.026, .058)]; c.path(q, A(.0140, .0112, .0106, .0082) * k, .007); c.ball(q[2], (.0113 * k,) * 3, .004); c.ball(P(.036, -.008, .034), A(.024, .010, .013) * k, .010, turn=T)
        u = unit(q[3] - q[2]); n = unit(b * .45 + zt * .85); n = unit(n - u * (n @ u)); w = np.cross(u, n); c.ball(q[2] * .35 + q[3] * .65 - n * .0012 * k, A(.013, .0082, .0092) * k, .004, turn=np.stack([u, n, w], 1)); tips.append((q[3], u, n, w, .0098)); u = unit(q[2] - q[1]); joints.append((q[2], u, n, np.cross(u, n), .0106))
        p = c.part(tris, stuff=SKIN, slot=slot); v = p.v; N = p.n.copy(); add = np.zeros(len(v)); nail = np.zeros(len(v)); red = np.zeros(len(v))
        for e, u, n, w, r in tips:
            x, y, z = ((v - e) @ np.stack([u, n, w], 1) / k).T; half = r * .74; on = smooth(.0, .0016, y) * (N @ n > .15); f = np.maximum(np.abs(z) / half, np.abs(x + .0015) / .0072); g = (np.minimum(f, 9) ** 1); body = smooth(1.06, .92, g) * on; rim = np.exp(-((g - 1.10) / .10) ** 2) * on * (x < .005); add += body * .00035 - rim * .00055; nail = np.maximum(nail, body); red = np.maximum(red, .6 * smooth(.024, .0, np.linalg.norm(v - e, axis=1) / k))
        for e, u, n, w, r in joints:
            x, y, z = ((v - e) @ np.stack([u, n, w], 1) / k).T; near = smooth(r * 1.7, r * 1.2, np.sqrt(y * y + z * z)); add -= near * (y > 0) * .00042 * sum(np.exp(-((x - o) / .00075) ** 2) for o in (-.0030, 0, .0030)) * smooth(r, r * .5, np.abs(z)); add -= near * (y < 0) * .0006 * np.exp(-(x / .0009) ** 2); red = np.maximum(red, near * np.exp(-(x / .006) ** 2) * (y > 0) * .8)
        a_, o_, t_ = L_(v).T; low = smooth(.0, -.006, o_)      # the three lines of the palm
        for f in (a_ - .064 + .30 * (t_ + .02), a_ - .050 - .35 * t_, (t_ - .012 - .25 * (a_ - .03)) * (a_ < .056) + .1 * (a_ >= .056)): add -= low * .0007 * np.exp(-(f / .0011) ** 2) * (a_ > .008) * (a_ < .074)
        vein = np.abs(fbm(v * A(1, 1, 1), 38, 2) - .5); add += smooth(.05, .0, vein) * .0006 * smooth(.004, .010, o_) * smooth(.078, .060, a_); p.v = v + N * (add * k)[:, None]
        base = hexc(skin); p.col = base * (.95 + .12 * fbm(v, 40)[:, None]); red = (red * .26)[:, None] * (1 - nail[:, None]); p.col = p.col * (1 - red) + red * hexc('b4604a'); lo = (low * .22)[:, None]; p.col = p.col * (1 - lo) + lo * hexc('d08a72'); nl = nail[:, None] * .75; p.col = p.col * (1 - nl) + nl * hexc('dcae9c')
        fa = p.f; m = np.zeros((len(v), 3)); g = np.cross(p.v[fa[:, 1]] - p.v[fa[:, 0]], p.v[fa[:, 2]] - p.v[fa[:, 0]]); [np.add.at(m, fa[:, j], g) for j in range(3)]; m = unit(m); p.n = np.where(((m * N).sum(1) < 0)[:, None], -m, m)
        s.M.add(p, ['foreL', 'handL', 'fingL', 'fing2L', 'thumbL'], eps=.006, soft=4, mirror=True); s.handclay = c

    def pouch(s, p, n, size, col, bind='hips', flap=True, clasp=BRASS):
        R = frame(n * [1, 0, 1]); w, h, d = A(*size); c = Clay((-w, -h, -d), (w, h, d * 1.6), .004); c.block((0, 0, 0), (w * .5, h * .5, d * .5), min(size) * .35, 0); c.ball((0, -h * .15, d * .25), (w * .42, h * .36, d * .42), .02); q = [c.part(700, stuff=LEATHER, col=hexc(col))]
        if flap: f = Clay((-w, -h, -d), (w, h, d * 1.6), .004); f.d = c.d - .005; y = f.ax[1][None, :, None]; f.d = np.maximum(f.d, np.float32(h * .02 - y)); q.append(f.part(500, stuff=LEATHER, col=hexc(col) * .78, edge=None)); q.append(lathe([(0, .004), (.006, .0035), (.008, 0)], 8, stuff=METAL, col=clasp).map(rot((1, 0, 0), np.pi / 2) , (0, h * .06, d * .62 + .008)))
        s.M.add(join(q).map(R, p + unit(n * [1, 0, 1]) * d * .5), bind, soft=0)

    def furband(s, pts, n, length, wide, col, bind, seed=0, mirror=False, droop=.55, out=None, w=None, spreadk=.022, bendto=(0, -1, 0), thick=.45, tipcol=None):
        g = np.random.default_rng(seed); P = np.asarray(pts, float); i = g.random(n) * (len(P) - 1.001); a = i.astype(int); f = (i - a)[:, None]; r = P[a] * (1 - f) + P[a + 1] * f; c = P.mean(0); o = unit(r - c) if out is None else (np.asarray(out)[a] if np.ndim(out) == 2 else np.tile(out, (n, 1))); r = r + g.normal(size=(n, 3)) * spreadk * .35; d = unit(o + g.normal(size=(n, 3)) * .45 + A(0, .1, 0)); q = locks(r, d, length * g.uniform(.7, 1.15, n), wide, thick, 4, 5, bendto, droop, .05, seed, col=hexc(col), vary=.18, norm=o, stuff=HAIR, tipcol=None if tipcol is None else hexc(tipcol)); s.M.add(q, bind, w=w(q) if w else None, mirror=mirror, soft=0); return q

    def cape(s, y0, y1, wide=2.2, flare=.16, col='d8d0c0', folds=7, amp=.022, back=.0, lift=.022, inner=None, rows=30, cols=54, thick=.006, segs=4, a=None, tatter=0., stuff=CLOTH, slot=0, stiff=.55, base=None, bottom=None, bind='chest', ways=3, reach=.62, day=0.):
        """A cloak from the shoulders down the back on three swinging chains, or more (ways). Returns its grid of points and its weights."""
        J, k, sk = s.J, s.k, s.sk; c = base if base is not None else s.trunk; half = wide / 2; t = np.linspace(0, 1, rows); u = np.linspace(-half, half, cols); T, U = np.meshgrid(t, u, indexing='ij'); ang = np.pi + U; ph = s.seed; ys = s.up(1.40) * 1.; top = np.zeros((cols, 3))
        for i, q in enumerate(u):
            d = A(np.sin(np.pi + q), 0, np.cos(np.pi + q)); top[i] = c.hit(A(d[0] * .5, y0 - .015 * k * np.cos(q) + .0 * abs(q), d[2] * .5 - .012 * k)[None], -d[None], lift)[0]
        for _ in range(3): top[1:-1] = (top[:-2] + 2 * top[1:-1] + top[2:]) / 4
        sh = np.zeros((cols, 3))
        for i, q in enumerate(u): d = A(np.sin(np.pi + q), 0, np.cos(np.pi + q)); m = c.hit(A(d[0] * .6, s.up(1.36), d[2] * .5 - .01)[None], -d[None], lift + .006)[0]; sh[i] = m if np.linalg.norm(m[[0, 2]]) < .245 * k * max(1, s.wide) else np.r_[d[0] * .235 * k * s.wide, m[1], d[2] * .235 * k]
        for _ in range(4): sh[1:-1] = (sh[:-2] + 2 * sh[1:-1] + sh[2:]) / 4
        e = np.stack([np.sin(ang[0]), 0 * u, np.cos(ang[0])], 1); G = np.zeros((rows, cols, 3)); f = np.sin(u * folds * 1.6 + ph + .7 * np.sin(u * 3)) + .4 * np.sin(u * folds * 3.7 + 2 * ph); L = y0 - y1; t1 = (y0 - s.up(1.36)) / L
        for j in range(rows):
            q = t[j]; base_ = top * (1 - min(q / t1, 1)) + sh * min(q / t1, 1); d = max(q - t1, 0) / (1 - t1); p = base_ + e * (flare * d ** .85 + (.02 + day) * smooth(0, .15, d))[None] if np.ndim(d) else base_ + e * (flare * d ** .85 + (.02 + day) * smooth(0, .15, d)); p = p + e * (amp * f * d ** .6)[:, None]; bot = y1 + (0 if bottom is None else bottom(u)); p[:, 1] = np.where(q <= t1, base_[:, 1], sh[:, 1] + (bot - sh[:, 1]) * d); G[j] = p
        if tatter: g = np.random.default_rng(3); n = np.interp(u, np.linspace(-half, half, 15), g.random(15)) + .35 * np.interp(u, np.linspace(-half, half, 41), g.random(41)); G[:, :, 1] += (tatter * n)[None] * smooth(.45, 1, t)[:, None]
        hy = G[..., 1]; ch = []
        for i, q in enumerate(np.linspace(-half * reach, half * reach, ways)):
            m = int(np.interp(q, u, np.arange(cols))); r0 = int(round(t1 * (rows - 1))) if t1 > 0 else 0; pts = [G[int(round(v)), m] for v in np.linspace(max(r0 - 1, 0), rows - 1, segs + 1)]; ch.append(sk.chain('cape%d_' % i, bind, pts, .03, stiff=stiff, drag=.42, grav=.55, kind='cape'))
        for q in s.M.parts: q.w = np.pad(q.w, ((0, 0), (0, len(sk.names) - q.w.shape[1])))

        def weights(t_, u_):
            W = np.zeros((len(t_), len(sk.names))); x = np.clip((u_ / half / reach + 1) * (ways - 1) / 2, 0, ways - 1); i0 = np.minimum(x.astype(int), ways - 2); f_ = smooth(0, 1, x - i0); r0 = max(t1 - 1 / (rows - 1), 0); tt = (t_ - r0) / (1 - r0); hold = smooth(.05, -.02, tt); d = np.clip(tt, 0, .9999) * segs - .5; d = np.clip(d, 0, segs - 1); a0 = np.minimum(d.astype(int), segs - 2); fa = d - a0; n = np.arange(len(t_)); ids = np.array([[sk.i(b) for b in q] for q in ch])
            for ci, cw in ((i0, 1 - f_), (i0 + 1, f_)):
                for ai, aw in ((a0, 1 - fa), (a0 + 1, fa)): np.add.at(W, (n, ids[ci, ai]), cw * aw * (1 - hold))
            W[:, sk.i(bind)] += hold; return W
        p = sheet(G, thick, np.stack([np.sin(ang), 0 * ang, np.cos(ang)], -1), (L, wide * .3), stuff=stuff, slot=slot, col=hexc(col)); N = rows * cols
        if inner: p.col[N:2 * N] = hexc(inner)
        TT, UU = np.concatenate([T.ravel()] * 2), np.concatenate([U.ravel()] * 2); rim = np.concatenate([np.arange(cols), np.arange(1, rows) * cols + cols - 1, (rows - 1) * cols + np.arange(cols - 1)[::-1], np.arange(1, rows - 1)[::-1] * cols, [0]]); TT, UU = np.r_[TT, TT[rim], TT[rim]], np.r_[UU, UU[rim], UU[rim]]; s.M.add(p, w=weights(TT, UU)); return G, weights, T, U

    def on_sheet(s, G, r, c, lift=0.):
        """A place on a cape by row and column share, lifted off its outer face, and its normal."""
        R, C = G.shape[:2]; r, c = np.asarray(r) * (R - 1), np.asarray(c) * (C - 1); g = lambda M: np.stack([ndimage.map_coordinates(M[..., i], [r, c], order=1) for i in range(3)], -1); n = unit(np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))); o = G - G.mean((0, 1)) * [0, 1, 0]; n = -n if (n * o).sum() < 0 else n; q = g(n); return g(G) + unit(q) * lift, unit(q)

    def scarf(s, col, y=1.462, r=.030, tails=1, length=.55, grow=.018, side=-1, wide=.075, slot=0, ends=None, out=0., over=None):
        """A wound neck cloth and its loose end behind the shoulder. over: the lowest turn (height, half width, half depth, thickness, middle z, fall in front), when it has to lie on a thick coat."""
        J, k, sk = s.J, s.k, s.sk; g = np.random.default_rng(s.seed); up = s.up
        for i, (yy, rx, rz, th, zz, tl) in enumerate(((y - .012, .098, .088, 1.05, -.012, -.022), (y + .012, .082, .076, .95, -.014, .012), over or (y - .034, .116, .100, .9, -.006, -.040))):
            a = np.arange(44) / 44 * 2 * np.pi + np.pi; w = .006 * np.sin(a * 3 + i * 2) + .004 * np.sin(a * 5 + i); P = np.stack([np.sin(a) * (rx + w), up(yy) / k + tl * np.cos(a) + .006 * np.sin(a * 2 + i) + 0 * a, zz + np.cos(a) * (rz + w)], 1) * k; rr = r * k * th * (1 + .14 * np.sin(a * 4 + i) + .08 * np.sin(a * 9 + 2 * i)); o = np.stack([np.sin(a), .5 + 0 * a, np.cos(a)], 1)
            t = tube(P, np.stack([rr * .62, rr], 1), 22, ref=o, closed=True, shape=lambda b, i=i: 1 + .11 * np.sin(b * 5 + i) + .06 * np.sin(b * 9), stuff=CLOTH, slot=slot, col=hexc(col)); s.M.add(t, ['chest', 'neck'], eps=.03)
        for q in range(tails):
            n = 5; x0 = side * (.05 - .03 * q); L = length * (1 - .22 * q); pts = [A(x0, up(y - .012) / k, -.118 - out * min(i, 1)) * k + A(side * .01 * i, -L / n * i, -.022 * i - .03 * min(i, 1)) * k for i in range(n + 1)]; ch = sk.chain('scarf%d_' % q, 'chest', pts, .03, stiff=.28, drag=.30, grav=.42, kind='scarf')
            for m in s.M.parts: m.w = np.pad(m.w, ((0, 0), (0, len(sk.names) - m.w.shape[1])))
            t = np.linspace(0, 1, 22); C = curve(pts, 22); u = np.linspace(-1, 1, 9); G = C[:, None] + A(1, 0, .1) * (u[None, :, None] * (wide * (.45 + .75 * t))[:, None, None]) * k + A(0, 0, 1) * (.012 * np.sin(u[None] * 5 + t[:, None] * 5) * (.3 + t[:, None]))[..., None] * k; p = sheet(G, .006, (0, 0, -1), (L, .15), stuff=CLOTH, slot=slot, col=hexc(col)); N = 22 * 9; TT = np.concatenate([np.repeat(t, 9)] * 2); rim = np.concatenate([np.arange(9), np.arange(1, 22) * 9 + 8, 21 * 9 + np.arange(8)[::-1], np.arange(1, 21)[::-1] * 9, [0]])
            if ends: e = smooth(.80, .82, TT)[:, None]; p.col[:2 * N] = p.col[:2 * N] * (1 - e) + hexc(ends) * e
            s.M.add(p, w=along(sk, p, ch, np.r_[TT, TT[rim], TT[rim]], 'chest'))
            fr = locks(G[-1].repeat(3, 0) + g.normal(size=(27, 3)) * .004, np.tile(A(0, -1, 0), (27, 1)), .035 * k, .0035, .8, 3, 4, seed=q, col=hexc(ends or col), stuff=CLOTH); s.M.add(fr, ch[-1])

    def head(s, o, skin, detail=9000):
        n = len(s.M.parts); s.skin = skin; s.h = H.head(s.sk, s.M, o, s.J['head'], s.hk, skin, detail)
        for q in s.M.parts[n:]: q.flesh = True
        if s.sk.full: s.sk.full.seat_face(s.h['clay'], s.h['e'], s.h['q']); H.mouth(s.sk, s.M, s.h, s.J['head'], s.hk)
        return s.h
    def onhead(s, p, bind='head', w=None): s.M.add(p.map(None, s.J['head'], s.hk), bind, w=w, soft=0); return p

    def held(s, p, side='R', tilt=0.):
        """Puts a thing made around (0,0,0), its shaft along y, front to z, into a fist. At rest the shaft lies along z."""
        R = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]); g = s.grip * A(1 if side == 'L' else -1, 1, 1); s.M.add(p.map(R, g), 'item' + side, soft=0)

    def finish(s, path, clips=None, extra=None, rays=40):
        n = len(s.sk.names)
        for q in s.M.parts: q.w = np.pad(q.w, ((0, 0), (0, n - q.w.shape[1])))
        p = s.M.whole(); ao = shade(p, rays); ao = s.softly(p, ao) if hasattr(s, 'softly') else ao; save(path, s.sk, p, clips, ao ** 1.1, extra); print(path.split('/')[-1], 'points', len(p.v), 'faces', len(p.f), 'bones', n); return p
