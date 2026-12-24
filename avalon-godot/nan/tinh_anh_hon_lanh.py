"""Cô Dâu Đáy Giếng: đầu đàn hồn lạnh. Voan rách quét đất, tóc ướt phủ nửa mặt, vòng gỗ thành giếng lơ lửng sau lưng, gàu treo bên sườn, bốn tay."""
from tinh_anh import *
from beasts import _orb
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)


def rose(r, seed):
    """Bông hoa cưới đã hoá đá: nhụy và hai lớp cánh, vài cánh sứt."""
    g = np.random.default_rng(seed); q = [orb_((0, .45 * r, 0), A(.40, .42, .40) * r, 8, stuff=STONE, slot=6, col=(.72, .74, .74))]
    for j, (n, w, y, tilt) in enumerate(((5, .62, .22, .95), (6, .95, .0, .45))):
        for i in range(n):
            if g.random() < .15: continue
            a = (i + .5 * j) / n * TAU; q.append(orb_((0, 0, 0), A(.40, .10, .46) * r, 7, stuff=STONE, slot=6, col=np.ones(3) * g.uniform(.62, .86)).map(rot(Y, a) @ rot(X, -tilt), A(np.sin(a) * w * r, (y + .22) * r, np.cos(a) * w * r)))
    return join(q)


def well(R, k):
    """Thành giếng gỗ nằm trong mặt phẳng xy quanh gốc 0: ván cong ghép tròn, hai đai sắt, rêu; một tấm ván gãy, một tấm mất."""
    g = np.random.default_rng(8); q = []; n = 17
    for i in range(n):
        if i == 6: continue
        a = i / n * TAU; w = TAU * R / n * .95; h_ = g.uniform(.155, .195); short = .5 if i == 7 else 1.; c = hexc('5f4a36') * g.uniform(.75, 1.15); b = box((0, h_ * short / 2 - .085, 0), (w, h_ * short, .30 + g.uniform(-.03, .03)), None, .012, stuff=WOOD, col=c); b.col = b.col * (.66 + .5 * fbm(b.v * A(9, 3, 9) + i, 3.))[:, None]; q.append(b.map(rot(Z, -a), A(np.sin(a), np.cos(a), 0) * R))
        if g.random() < .6: q.append(orb_(A(np.sin(a), np.cos(a), 0) * (R + .080) + A(0, 0, g.uniform(-.08, .10)), A(.07, .03, .06) * g.uniform(.7, 1.3), 7, stuff=HAIR, slot=0, col=hexc('4d6a48')))
    a = np.linspace(0, TAU, 45)[:-1]; ring = np.stack([np.sin(a), np.cos(a), 0 * a], 1)
    for z in (-.105, .105): q.append(tube(ring * (R + .092) + A(0, 0, z), np.tile([.010, .024], (44, 1)), 7, ref=ring, closed=True, stuff=METAL, slot=3, col=(.62, .62, .62), edge=.3))
    return join(q)


def water(R):
    """Mặt nước giếng sáng nhạt trong vòng: gợn tròn, giữa thủng để không thành tấm bia."""
    r = np.linspace(.42, .93, 9) * R; a = np.linspace(0, TAU, 49); G = np.stack([np.stack([np.sin(a) * x, np.cos(a) * x, .018 * np.sin(x * 30) + 0 * a], 1) for x in r]); p = sheet(G, .006, Z, stuff=GHOST, slot=5, col=(.75, .85, .9), hem=False); d = np.hypot(p.v[:, 0], p.v[:, 1]) / R; an = np.arctan2(p.v[:, 0], p.v[:, 1]); p.glow[:] = np.clip(.10 + .55 * smooth(.45, .93, d) * (.65 + .35 * np.sin(d * 34 + 1.2 * np.sin(an * 3))), 0, .8); return p


def bucket(r=.17):
    """Gàu gỗ: miệng ở gốc 0, đáy ở dưới, hai đai sắt, quai, nước sáng bên trong."""
    q = []; n = 11
    for i in range(n): a = i / n * TAU; q.append(box((0, 0, 0), (TAU * r / n * .97, .32, .026), None, .005, stuff=WOOD, col=hexc('6a523a') * (.8 + .35 * ((i * 7) % 5) / 5)).map(rot(Y, a) @ rot(X, .10), A(np.sin(a) * r * .93, -.30, np.cos(a) * r * .93)))
    a = np.arange(20) / 20 * TAU; c = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); m = dict(stuff=METAL, slot=3, col=(.65,) * 3, edge=.3)
    q += [tube(c * (r * w + .012) + A(0, y, 0), np.tile([.007, .018], (20, 1)), 6, ref=c, closed=True, **m) for y, w in ((-.20, 1.03), (-.40, .90))] + [lathe([(0, -.445), (r * .84, -.445), (r * .84, -.425), (0, -.425)], 14, stuff=WOOD, col=hexc('4c3a28')), orb_((0, -.18, 0), (r * .88, .018, r * .88), 14, stuff=GLOW, slot=5, glow=.9)]
    w = np.linspace(0, PI, 11); q.append(tube(np.stack([np.cos(w) * r * 1.02, -.155 + np.sin(w) * .155, 0 * w], 1), .010, 6, **m)); return join(q)


@ta
def hon_lanh():
    h = Human(2.86, wide=.92, limb=.74, headk=1.42, fem=1., seed=52, full=False); k, up, J, M, sk, hk = h.k, h.up, h.J, h.M, h.sk, h.hk; g = np.random.default_rng(17); H_ = J['head']; V = lambda x, y, z: A(x * k, up(y), z * k); K = lambda *v: A(*v) * k
    # ---- xương thêm: hai tay nhỏ, vòng giếng
    a0, e0, h0 = V(.115, 1.27, .070), V(.215, 1.17, .110), V(.235, 1.09, .245); dl = unit(h0 - e0)
    for S, s in (('L', 1), ('R', -1)): m_ = A(s, 1, 1); sk.add('ax' + S, 'chest', a0 * m_, e0 * m_, .03 * k); sk.add('bx' + S, 'ax' + S, e0 * m_, h0 * m_, .024 * k); sk.add('cx' + S, 'bx' + S, h0 * m_, (h0 + dl * .10 * k) * m_, .02 * k)
    WR = .455 * k; W0 = V(0, 1.44, -.300); sk.add('gieng', 'chest', W0); sk.add('vong', 'gieng', W0); pad(sk, M)
    # ---- đầu: sọ xanh xao, một mắt sáng sâu, mắt kia sau tóc
    import dau_lau as DL, xuong as XU; DL.so(h, crack=8, tris=6400, gone=(-3, 6, -9), col=(.90, .98, 1.05)); h.onhead(orb_((.0300, .1215, .056), .0125, 16, stuff=GLOW, slot=5, glow=1.5)); h.onhead(orb_((.0300, .1215, .050), A(.0200, .0180, .008), 14, stuff=GLOW, slot=5, glow=.45)); h.onhead(orb_((-.0300, .1215, .054), .0052, 12, stuff=GLOW, slot=5, glow=.7))
    h.onhead(orb_((0, .163, -.028), (.086, .090, .104), 18, stuff=CLOTH, slot=4, col=(1.02,) * 3))
    # ---- áo cưới: thân, váy ba tầng rách dài, tay áo rộng
    n0 = len(M.parts); sh = h.shirt(.018, .60, .050, .95, col='e6eaec', slot=1, amp=1.5, open_neck=1.455); shp = M.parts[n0]; h.skirt(up(1.03), up(.11), .25 * k, 11, .024 * k, 'e2e8ea', slot=1, grow=.020, rows=30, cols=120, thick=.009, edgefn=lambda Q: k * (.16 * np.abs(np.sin(Q * 6 + 1)) ** 1.5 + .14 * np.abs(np.sin(Q * 11.3)) ** 2))
    h.skirt(up(1.045), up(.52), .17 * k, 9, .022 * k, 'd4dadd', slot=4, grow=.046, rows=20, cols=100, thick=.009, a0=.42, a1=TAU - .42, edgefn=lambda Q: k * (.16 * np.abs(np.sin(Q * 5)) ** 1.4 + .10 * np.abs(np.sin(Q * 13))))
    for S, s in (('L', 1), ('R', -1)):
        m_ = A(s, 1, 1); f0, f1 = J['fore'] * m_, J['hand'] * m_; ln = [[f0 + (f1 - f0) * t + A(0, -.018 * k, 0) + (A(s * .015, -.125 - .05 * t, -.020) * k) * i for i in range(4)] for t in (-.12, .72)]; cloth(sk, M, 'tay' + S, 'fore' + S, ln, 12, 9, .008, .022 * k, 1.4, .16 * k, 1, slot=1, col=(.94, .96, .97), out=(0, 0, -1), spring=dict(stiff=.8, drag=.4, grav=.6), seed=3 + s)
    pad(sk, M)
    for d_ in (.010, -.010): M.add(longbone(J['fore'] + A(0, 0, d_ * k), J['hand'] + A(0, 0, d_ * .8 * k), .0082 * k), ['foreL'], mirror=True, soft=0)
    bonehand(h, 1.5, r=1.25)
    # ---- cổ xương dài nối đầu với ngực, cổ áo ren rách, nếp vải và dải liệm quấn eo
    import ba_quai as BQ; BQ.drape_(shp, .013, 6.5, 4, .34)
    y0, y1 = up(1.42), H_[1] + .035 * hk
    for i, y in enumerate(np.linspace(y0, y1, 8)): u = i / 7; z = (-.030 + .012 * np.sin(u * PI)) * k; M.add(join([lathe([(0, -.0120), (.0150, -.0120), (.0185, -.008), (.0140, 0), (.0185, .008), (.0150, .0120), (0, .0120)], 12, stuff=BONE, slot=6, col=(.88, .95, 1.0)).map(None, (0, y, z), k), horn([(0, y, z - .012 * k), (0, y - .008 * k, z - .034 * k), (0, y - .020 * k, z - .046 * k)], .0070 * k, 7, 6, col=(.8, .88, .94))] + [longbone((0, y, z), (g_ * .028 * k, y + .002, z - .012 * k), .0042 * k, 6, col=(.84, .92, .97)) for g_ in (1, -1)]), ['chest', 'neck', 'head'], eps=.03)
    M.add(longbone(V(.012, 1.425, .070), J['arm'] * A(.72, 1, 1) + K(0, .045, .02), .0085 * k, 9, col=(.86, .93, .98)), ['chest', 'claviL'], mirror=True, eps=.03)
    for i, (at_, ax_, w_) in enumerate((((0, up(1.395), 0), (0, 1, -.28), .020), ((0, up(1.375), 0), (.06, 1, -.22), .013), ((0, up(1.15), 0), (.34, 1, .05), .019), ((0, up(1.12), 0), (-.30, 1, .08), .017))): BQ.wraps(h, [shp], at_, ax_, w_ * k, None, 'f4f8f8' if i < 2 else 'c9d4d8', 1, i + 5, .004, bones=('hips', 'spine', 'chest', 'claviL', 'claviR'))
    # ---- hai tay nhỏ ôm ngực, tay áo sát
    q = tube(curve([a0 - K(.02, -.01, .03), a0, a0 * .5 + e0 * .5, e0, e0 * .45 + h0 * .55], 21), np.interp(np.linspace(0, 1, 21), np.linspace(0, 1, 5), [.036, .036, .031, .030, .036]) * k, 12, stuff=CLOTH, slot=1, col=(.86, .90, .92)); d_ = np.clip(((q.v - e0) @ dl) / (.07 * k) + .5, 0, 1); w_ = np.zeros((len(q.v), len(sk.names)))
    for S, s in (('L', 1), ('R', -1)): p2 = q.map() if s > 0 else q.map(np.diag([-1., 1, 1]), A(0, 0, 0)); p2 = wind(p2) if s < 0 else p2; w2 = w_.copy(); w2[:, sk.i('ax' + S)] = 1 - d_; w2[:, sk.i('bx' + S)] = d_; M.add(p2, w=w2)
    M.add(longbone(e0, h0, .0085 * k), 'bxL', soft=0, mirror=True); sd = unit(np.cross(dl, X)); fg = []
    for i in range(4): o = h0 + (X * (i - 1.5) * .0125) * k; c1 = o + (dl * .055 + X * (i - 1.5) * .004) * k; c2 = c1 + (dl * .036 - sd * .010) * k; fg += [longbone(h0 + X * (i - 1.5) * .006 * k, c1, .0036 * k, 6), longbone(c1, c2, .0032 * k, 6), horn([c2, c2 + (dl * .022 - sd * .012) * k, c2 + (dl * .038 - sd * .030) * k], .0048 * k, 8, 6, col=(.6,) * 3)]
    M.add(join(fg), 'cxL', soft=0, mirror=True)
    # ---- dây gàu quấn eo, lồng ngực sáng lạnh
    for y, tilt, l in ((1.055, .10, .040), (1.085, -.06, .046), (1.115, .05, .040)): q, _ = around(h.trunk, 44, V(0, y, .0), unit(A(tilt, 1, tilt * .5)), Z, l * k + .012, .34 * k); M.add(tube(q, .0130 * k, 7, closed=True, stuff=CLOTH, col=hexc('7d6a48')), ['hips', 'spine'], eps=.04)
    M.add(orb_(V(0, 1.30, .085), .052 * k, 14, stuff=GLOW, slot=5, glow=.55), 'chest', soft=0)
    # ---- vòng giếng, xà ròng rọc, gàu
    M.add(well(WR, k).map(None, W0), 'vong', soft=0); M.add(water(WR - .085).map(None, W0), 'vong', soft=0)
    yb = WR + .40; pw = dict(stuff=WOOD, col=hexc('4f3c2a')); fr = [box((s * WR * .62, WR * .80 + .25, -.02), (.085, .78, .095), rot(Z, s * .10), .012, **pw) for s in (1, -1)] + [tube([(-WR * .98, yb + .03, -.02), (0, yb + .055, -.02), (WR * 1.02, yb, -.02)], [.050, .056, .046], 9, n=9, **pw)]
    px = WR * .84; fr += [lathe([(0, .036), (.105, .036), (.112, .026), (.082, .006), (.082, -.006), (.112, -.026), (.105, -.036), (0, -.036)], 20, stuff=WOOD, col=hexc('6d5538')).map(rot(X, PI / 2), (px, yb - .15, .01)), tube([(px, yb, -.045), (px, yb - .17, -.050), (px, yb - .15, .06)], .013, 6, stuff=METAL, slot=3, col=(.7,) * 3)]; M.add(join(fr).map(None, W0), 'gieng', soft=0)
    r0 = W0 + A(px + .092, yb - .15, .01); hang(sk, M, 'gau', 'gieng', r0, 1.52, bucket().map(None, (0, 0, 0), 1.12), 4, lambda P: rope(P, .017, '9a8458', 6, 30), dict(stiff=1.1, drag=.25, grav=1.0), bob=.45)
    P = curve([r0 + A(-.184, 0, 0), r0 + A(-.17, .05, 0), r0 + A(-.092, .092, 0), r0 + A(-.014, .05, 0), r0], 12); M.add(rope(P, .017, '9a8458', 6), 'gieng', soft=0); M.add(rope([r0 + A(-.184, 0, 0), r0 + A(-.21, -.34, .03), r0 + A(-.17, -.56, .05)], .015, '9a8458', 6, 12), 'gieng', soft=0)
    # ---- voan: hai lớp treo từ đỉnh đầu ra sau, dài chấm đất
    cr = lambda a, r=.112, y=.222: H_ + A(np.sin(a) * r, y - .02 * np.cos(a), np.cos(a) * r - .018) * hk
    def fan(angs, L, wide, back): return [[cr(a) + (A(np.sin(a) * wide * t ** .8, 0, (np.cos(a) - .25) * back * t ** .9) + A(0, -L * t, 0)) * k for t in (0, .16, .42, .70, 1.)] for a in angs]
    spr = dict(stiff=.9, drag=.38, grav=.45); cloth(sk, M, 'voan', 'head', fan(np.array([1.45, 2.3, PI, 3.98, 4.83]), 1.60, .30, .26), 24, 41, .008, .030 * k, 4.5, .26 * k, 9, slot=4, col=(1.02, 1.02, 1.02), spring=spr, seed=5)
    cloth(sk, M, 'lot', 'head', fan(np.array([1.75, PI, 4.53]), 1.10, .22, .17), 16, 27, .008, .022 * k, 3.5, .22 * k, 4, slot=1, col=(.92, .95, .97), spring=spr, seed=9)
    # ---- tóc ướt: phủ bên phải mặt, rũ xuống ngực
    n = 60; an = g.uniform(-2.0, 2.0, n); an = np.where((an > -.12) & (an < .92), an - 1.12, an); y_ = g.uniform(.185, .235, n); r_ = .096 - .22 * np.clip(y_ - .19, 0, 1); rt = H_ + np.stack([np.sin(an) * r_, y_, np.cos(an) * r_ * 1.12 - .010], 1) * hk; di = np.stack([np.sin(an) * .75, -.75 + 0 * an, np.cos(an) * .75], 1); keep = lambda q, t: H_ + (lambda v: v * A(1, 1, 1) + A(v[0], 0, v[2]) * max(0, (.098 if v[1] > .02 else .098 - .3 * min(.02 - v[1], .10)) / max(np.hypot(v[0], v[2]), 1e-4) - 1))((q - H_) / hk) * hk; SG, SD = 9, 5
    hr = locks(rt, di, g.uniform(.36, .58, n) * k, .0150 * k, .34, SG, SD, (0, -1, .02), 1.6, .05, 6, slot=2, stuff=HAIR, col=(.40, .44, .48), vary=.25, tip=.3, keep=keep); ch = [(sk.chain('toc%d_' % i, 'head', [H_ + A(np.sin(a) * .105, .13 - .22 * j, np.cos(a) * .110) * hk for j in range(4)], .02, stiff=.8, drag=.35, grav=.8, kind='hair'), [H_ + A(np.sin(a) * .1, .21, np.cos(a) * .1) * hk]) for i, a in enumerate((-.45, 1.35, -1.55))]; pad(sk, M); M.add(hr, 'head', soft=0); sway(sk, M, hr, ch, SG, SD, 1., 1.2, .60)
    w = np.arange(26) / 26 * TAU; h.onhead(tube(np.stack([np.sin(w) * .108, .200 - .016 * np.cos(w), np.cos(w) * .114 - .015], 1), .0185, 7, closed=True, stuff=STONE, slot=6, col=(.60, .62, .62)))
    for i in range(13):
        a = i / 13 * TAU + .1; s_ = g.uniform(.026, .037); d = unit(A(np.sin(a), .75, np.cos(a))); q = H_ + A(np.sin(a) * .112, .205 - .016 * np.cos(a), np.cos(a) * .118 - .015) * hk; M.add(rose(s_ * hk, i).map(frame(np.cross(d, (.3, .1, 1.)), d) if abs(d[2]) < .95 else None, q), 'head', soft=0)
    # ---- sương dưới váy
    a = g.uniform(0, TAU, 46); rt = np.stack([np.sin(a) * g.uniform(.05, .22, 46), g.uniform(.40, .75, 46), np.cos(a) * g.uniform(.05, .20, 46)], 1) * k; ml = locks(rt, np.stack([np.sin(a) * .45, -1 + 0 * a, np.cos(a) * .45 - .15], 1), g.uniform(.45, .72, 46) * k, .034 * k, .5, 9, 6, (0, -1, -.35), .4, .5, 4, slot=5, stuff=GHOST, vary=.1, col=(.6, .6, .6)); ml.glow[:] = np.clip(smooth(.60 * k, .02, ml.v[:, 1]), 0, .95); M.add(ml, ['hips'] + ['sk%d%s' % (i, c) for i in range(6) for c in 'ab'], eps=.06)
    flows(sk, 'chest', [V(.16, 1.435, -.085), V(0, 1.46, -.17), V(-.16, 1.435, -.085)], K(0, -.30, -.045)); sk.add('orbit', 'root', (0, up(1.05), 0)); pad(sk, M); sk.meta['looks_at'] = True; sk.meta['lights'] = [dict(bone='vong', off=[0, 0, .3], col='slot5', range=4.5, power=.9)]

    # ================================================================ động tác
    XU.them(h); pad(sk, M)
    m = Mover(h, .20); C = XU.Clips(sk)

    def fl(p, t, y=.13, x=0., pitch=.08, turn=0., head=0., drift=.16, sway=1., dz=0., lean=0.):
        b = wave(t); m.trunk(p, x, turn, lean + .03 * wave(t, 1, .2) * sway, (.02 * wave(t, 1, .1) * sway, y + .030 * b * sway, dz), pitch, 0, .02 * b * sway, (head, 0, .06 * wave(t, 1, .3) * sway)); [(p.turn('thigh' + S, .25 + .08 * wave(t, 1, q) * sway), p.turn('shin' + S, .55 + .1 * wave(t, 1, q + .2) * sway), p.turn('foot' + S, .6)) for S, q in (('L', 0), ('R', .4))]
        for i in range(6): p.R['sk%da' % i] = rot(X, drift * .6 + .07 * wave(t, 1, i / 6) * sway); p.R['sk%db' % i] = rot(X, drift + .12 * wave(t, 1, i / 6 - .15) * sway)
        return p

    def ring(p, spin=0., nod=0., yaw=0., off=(0, 0, 0)):
        """Vòng giếng luôn dựng gần thẳng đứng dù lưng cúi."""
        R, _ = p.glob('chest'); f = R @ Z; p.R['gieng'] = blend(np.eye(3), R.T @ aim(Z, Y, unit(A(f[0], 0, max(f[2], .2))), Y), .75) @ eul(nod, yaw, 0); p.t['gieng'] = K(*off); p.R['vong'] = rot(Z, spin); return p

    def small(p, o=0., br=0., reach=(.17, 1.20, .42)):
        """Hai tay nhỏ: o = 0 ôm chéo trước ngực, 1 vươn ra."""
        R, q = p.glob('chest')
        for S, s in (('L', 1), ('R', -1)):
            c = A(-s * .035, 1.255 + .022 * (s > 0) + .006 * br, .168 + .012 * (s > 0)); r = A(*reach) * A(s, 1, 1); g_ = c * (1 - o) + r * o + A(s * .10, -.03, .04) * np.sin(PI * o); w = q + R @ (g_ * k - A(0, up(1.21), 0)); p.limb('ax' + S, 'bx' + S, 'cx' + S, w, R @ A(s * .9, -.7, .15), (0, 0, -1)); a = unit(A(-s * .85, .55, .10) * (1 - o) + A(s * .15, .15, 1) * o); pl = unit(A(0, 0, -1) * (1 - o) + A(-s * .1, -1, .1) * o + 1e-4); p.face('cx' + S, aim(dl * A(s, 1, 1), -sd * A(s, 1, 1), R @ a, R @ pl))
        return p

    def claws(p, L, R, cl=.35, al=None, sm=0., br=0., reach=(.17, 1.20, .42)):
        Rc, q = p.glob('chest'); w = lambda x: (q + Rc @ (A(*x) * k - A(0, up(1.21), 0))) / k; al = al or ((.10, -.60, 1), (-.10, -.60, 1)); m.hand(p, 'L', w(L), (.8, -.3, -.7), curl=cl, along=Rc @ unit(A(*al[0])), palm=Rc @ A(-.2, -1, -.3)); m.hand(p, 'R', w(R), (-.8, -.3, -.7), curl=cl, along=Rc @ unit(A(*al[1])), palm=Rc @ A(.2, -1, -.3)); return small(p, sm, br, reach)
    L0, R0 = A(.31, 1.03, .29), A(-.31, 1.05, .27); hang_ = lambda p, t, a=0.: claws(p, L0 + A(0, .02 * wave(t, 1, .2), a), R0 + A(0, .02 * wave(t, 1, .4), a), .30 + .12 * wave(t, 1, .3), br=wave(t))
    C.bake('idle', lambda t: hang_(ring(fl(Pose(sk), t, head=-.20), .10 * wave(t, 1, .15), .03 * wave(t, 1, .3), 0, (0, .015 * wave(t, 1, -.12), 0)), t), 3.6)
    C.bake('walk', lambda t: hang_(ring(fl(Pose(sk), t, .13, .05, .24, head=-.22, drift=.42), .14 * wave(t, 1, .15), .05 + .03 * wave(t, 1, .3), 0, (0, .015 * wave(t, 1, -.12), 0)), t), 2.6)
    C.bake('run', lambda t: claws(ring(fl(Pose(sk), t, .12, .10, .52, head=-.28, drift=.70), .16 * wave(t, 1, .1), .10, 0, (0, .02 * wave(t, 1, -.1), 0)), (.25, 1.16, .45 + .04 * wave(t)), (-.25, 1.16, .45 - .04 * wave(t)), .2), 1.3)
    REST = (.13, 0, .08, 0, 0, 0, 0, 0)      # cao, cúi, gập hông, xoay, đầu, tới trước, vòng xoay, vòng gật

    def move(name, secs, T, rows, L, R, sm, jaw_, marks, cl=.2, al=None, reach=(.17, 1.20, .42)):
        T = np.asarray(T, float) / secs; rows = [REST if r is None else r for r in rows]; L = [L0 if v is None else v for v in L]; R = [R0 if v is None else v for v in R]

        def fn(t):
            v = kf(t, T, rows); p = fl(Pose(sk), 0, v[0], v[1], v[2], v[3], v[4], .16 + .5 * abs(v[5]), 0., v[5]); ring(p, v[6], v[7]); p.turn('jaw', float(kf(t, T, [(j,) for j in jaw_])[0])); a_ = None
            if al is not None: q = float(pulse(t, T[0] + .02, T[2], T[-2], 1.)); a_ = tuple(unit(A(s * .10, -.60, 1) * (1 - q) + unit(A(*al) * A(s, 1, 1)) * q) for s in (1, -1))
            e = pulse(t, 0, .12, .85, 1.); return claws(p, kf(t, T, L), kf(t, T, R), .30 + (cl - .30) * e, a_, float(kf(t, T, [(s,) for s in sm])[0]), 0., reach)
        C.bake(name, fn, secs, False, marks=marks)
    # attack1: rướn cao, vuốt phải từ trên đầu cào xéo xuống
    move('attack1', 1.6, [0, .44, .60, .72, .95, 1.6], [None, (.20, -.18, -.06, -.60, .10, -.10, -.35, -.10), (.21, -.20, -.07, -.66, .10, -.12, -.40, -.12), (.11, .34, .30, .55, -.20, .32, .35, .16), (.10, .36, .32, .72, -.20, .33, .42, .14), None], [None, (.34, 1.12, .32), (.34, 1.12, .32), (.36, 1.00, .08), (.37, .98, .04), None], [None, (-.42, 1.52, .06), (-.43, 1.56, .02), (-.02, 1.16, .54), (.18, .96, .42), None], [0, .1, .1, .25, .2, 0], [0, .2, .3, .55, .35, 0], dict(strike=.72))
    # attack2: bốn tay kéo hơi ấm về mình, hàm há
    move('attack2', 1.9, [0, .46, .66, .80, 1.35, 1.9], [None, (.17, -.22, -.12, -.25, -.20, -.12, -.3, -.08), (.18, -.24, -.13, -.25, -.22, -.13, -.4, -.08), (.12, .22, .26, .12, -.20, .22, .5, .12), (.13, .02, .10, -.05, -.18, .02, 1.0, .02), (.13, 0, .08, 0, 0, 0, 0, 0)], [None, (.42, 1.40, .06), (.43, 1.42, .03), (.17, 1.30, .55), (.18, 1.24, .36), None], [None, (-.42, 1.40, .06), (-.43, 1.42, .03), (-.17, 1.30, .55), (-.18, 1.24, .36), None], [0, .3, .35, 1, .55, 0], [0, .25, .35, .75, .6, 0], dict(strike=.80), .15, (.05, .10, 1))
    # howl: bốn tay dang ra, vòng giếng quay trọn một vòng, người bay cao
    T = np.array([0, .55, .85, 1.05, 1.9, 2.8]) / 2.8; HR = [REST, (.05, .30, .22, 0, .25, 0, 0, .10), (.04, .33, .24, 0, .28, 0, 0, .12), (.27, -.24, -.10, 0, -.40, .05, 0, -.12), (.25, -.20, -.08, 0, -.34, .05, 0, -.10), REST]; HL = [L0, (.13, 1.14, .33), (.12, 1.15, .32), (.56, 1.50, .10), (.55, 1.46, .12), L0]

    def howl(t):
        v = kf(t, T, HR); sp = TAU * smooth(.28, .80, t); p = fl(Pose(sk), 0, v[0], v[1], v[2], v[3], v[4], .16, 0., v[5]); ring(p, sp, v[7]); o = pulse(t, .30, .40, .66, .98); L = kf(t, T, HL) + A(0, .02 * np.sin(t * 40) * pulse(t, .4, .45, .6, .7), 0)
        for i in range(6): a = (i + .5) / 6 * TAU; d = A(np.sin(a), 0, np.cos(a)); p.R['sk%da' % i] = rot(unit(np.cross(-Y, d)), .34 * o) @ p.R['sk%da' % i]; p.R['sk%db' % i] = rot(unit(np.cross(-Y, d)), .30 * o) @ p.R['sk%db' % i]
        p.turn('jaw', .75 * o); al = tuple(unit(A(s * .10, -.60, 1) * (1 - o) + A(s * 1., .25, .35) * o) for s in (1, -1)); return claws(p, L, L * A(-1, 1, 1), .30 - .15 * o, al, o, 0., (.33, 1.22, .24))
    C.bake('howl', howl, 2.8, False, marks=dict(strike=1.05))
    C.bake('hit', lambda t: (lambda e: claws(ring(fl(Pose(sk), 0, .13, -.32 * e, .08 - .2 * e, .30 * e, .4 * e, .16 - .4 * e, 0., -.08 * e), -.25 * e, .12 * e), L0 + A(.12, .20, -.10) * e, R0 + A(-.12, .20, -.10) * e, .2, None, .35 * e))(pulse(t, 0, .2, .4, 1)), .55, False)
    # die: giật ngửa, hết sức nổi, khuỵu xuống, gập người ra trước; vòng giếng đổ ngửa ra sau, nằm phẳng trên đất
    lay = aim(Z, Y, unit(A(.05, 1, .02)), unit(A(0, .02, -1)))

    def die(t):
        a = pulse(t, 0, .14, .20, .42); d = float(smooth(.18, .50, t)) ** 1.35; f = float(smooth(.42, .74, t)); w = 1 - d; p = fl(Pose(sk), 0, .13 * w - .755 * d, -.34 * a + .30 * d + .55 * f, .08 * w - .16 * a + .30 * d + .42 * f, -.22 * a, -.5 * a + .15 * d + .35 * f, .16 * w, 0., -.06 * a + .02 * d)
        for i in range(6):
            q = (i + .5) / 6 * TAU; b = A(np.sin(q), 0, np.cos(q)); ax = unit(np.cross(-Y, b)); Gh, _ = p.glob('hips'); p.face('sk%da' % i, blend(Gh @ p.R['sk%da' % i], rot(ax, 1.25), d)); p.face('sk%db' % i, blend(p.glob('sk%da' % i)[0] @ p.R['sk%db' % i], rot(ax, 1.53), d))
        for S, s in (('L', 1), ('R', -1)): p.face('thigh' + S, blend(p.glob('thigh' + S)[0], eul(-1.35, 0, s * .15), d)); p.face('shin' + S, blend(p.glob('shin' + S)[0], eul(1.50, 0, 0), d)); p.face('foot' + S, blend(p.glob('foot' + S)[0], eul(1.4, 0, 0), d))
        ring(p, -.3 * a); G0, c0 = p.glob('gieng'); u = float(np.clip((t - .30) / .34, 0, 1)) ** 2; u -= .045 * float(np.sin(PI * np.clip((t - .64) / .12, 0, 1))); drop = float(smooth(.24, .52, t)); foot = A(0, WR + .10, 0); c1 = A(0, (WR + .11) * drop + c0[1] * (1 - drop), c0[2] * (1 - drop) - .62 * k * .5 * drop); G = blend(blend(G0, np.eye(3), drop), lay, u); base = A(0, .02 + .16 * u, c1[2] - .10 * u); c2 = base + G @ foot * u + (c1 - base) * (1 - u); place(p, 'gieng', G, c2)
        for b in [n for n in sk.names if n.endswith('_1') and n[:3] in ('voa', 'lot')]: p.face(b, blend(p.glob(b)[0], rot(X, 1.43), f * d))
        for b in [n for n in sk.names if n[:3] == 'tay']: p.face(b, blend(p.glob(b)[0], rot(X, 1.60), float(smooth(.34, .70, t))))
        p.face('gau1', blend(p.glob('gau1')[0], rot(Z, 1.48) @ rot(Y, .4), u if u < 1 else 1.))
        p.turn('jaw', .5 * a + .2 * d); R, q = p.glob('chest'); air = lambda s: (q + R @ ((A(s * (.31 + .22 * a), 1.04 + .45 * a, .28 - .15 * a)) * k - A(0, up(1.21), 0))) / k; e = float(smooth(.24, .52, t))
        for S, s in (('L', 1), ('R', -1)): gd = A(s * (.33 - .04 * (s < 0)), .125, .74 + .08 * (s > 0)); w_ = air(s) * (1 - e) + gd * e; w_[1] = max(w_[1], .125 * e + .075 * (1 - e)); m.hand(p, S, w_, (s * .9, -.25 - 1.2 * e, -.3 * (1 - e)), curl=.30 - .18 * e, along=unit((R @ unit(A(s * .1, -.6, 1))) * (1 - e) + A(s * .25, .12, 1) * e), palm=unit((R @ A(-s * .2, -1, -.3)) * (1 - e) + A(0, -1, 0) * e))
        return small(p, .25 * a, 0.)
    C.bake('die', die, 2.2, False)
    fit = manfit(h, .262, .108, .118, .060, 1.45, .085, .060, 'jaw', (.150, .130), (.60, 1.05), 1.10, low=False, forearm=.042)
    done('hon_lanh', sk, M, C, fit, dict(main='7f9fb8', second='4f6d84', metal='7f97a8', cloth='8fb0c4', glow='8fe4ff', pale='dcecf2'), 2.75, dict(walk=1.5, run=4.8), sheer=True, looks=dict(ghost=.26, rim=.8, rim_col='8fd8ff'), tweak=lambda i, L: dict(dict(ghost=.26), **L))
