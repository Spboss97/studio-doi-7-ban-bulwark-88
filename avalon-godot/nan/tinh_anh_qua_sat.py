"""Quạ Nuốt Gươm: đầu đàn quạ sắt. Mỗi đầu cánh là một rẻ gươm cũ, cổ trụi như kền kền bị một thanh gươm xuyên ngang, chân quặp mũ sắt."""
from tinh_anh import *
from beasts import _orb, Flyer
from quai_bay import lame, quill
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)


def blade(L, w, seed, hilt=True, guard=.10, worn=.5):
    """Gươm cũ: gốc 0 ở chuôi, lưỡi chạy theo +z, bản rộng theo x. Lưỡi mẻ, chuôi còn quấn da."""
    g = np.random.default_rng(seed); q = []; n = 13; t = np.linspace(.17, 1, n); ww = w * (1 - .35 * t) * np.where(t > .93, .02, 1); nick = lambda: g.uniform(0, .28, n) ** 1.6 * worn; r = np.stack([ww * (1 - nick()), t * L], 1); l = np.stack([-ww * (1 - nick()), t * L], 1)[::-1]; p = slab(np.concatenate([r, l]), .016, .005, stuff=METAL, slot=3, col=np.ones(3) * g.uniform(.80, 1.05)); p.col = p.col * (.72 + .42 * fbm(p.v + seed, 11.))[:, None]; R = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]); q.append(p.map(R))
    if hilt: q += [tube([(0, 0, -.02), (0, 0, .15 * L)], .020, 8, n=6, stuff=LEATHER, col=hexc('3a271b')), box((0, 0, .165 * L), (guard * 2, .030, .030), None, .007, stuff=METAL, slot=3, col=(.62,) * 3), orb_((0, 0, -.035), .030, 9, stuff=METAL, slot=3, col=(.6,) * 3)]; q.append(tube(np.stack([np.cos(np.linspace(0, 5 * TAU, 36)) * .022, np.sin(np.linspace(0, 5 * TAU, 36)) * .022, np.linspace(.01, .14 * L, 36)], 1), .0060, 4, stuff=LEATHER, col=hexc('6a4a30')))
    return join(q)


def helm(r=.19):
    """Mũ sắt của người lính nào đó: chỏm tròn, khe mắt, sống mũ, ngù lông."""
    P = [(r * 1.02, -.20), (r * 1.04, -.12), (r, 0), (r * .86, r * .55), (r * .5, r * .92), (0, r * 1.05)]; m = dict(stuff=METAL, slot=3); h_ = lathe([(r * .93, -.20)] + P, 22, col=(.72,) * 3, edge=.2, **m); f = h_.v[h_.f].mean(1); an = np.abs(np.arctan2(f[:, 0], f[:, 2])); h_.f = h_.f[~((an < .75) & (f[:, 1] > -.075) & (f[:, 1] < -.02))]
    return join([h_, orb_((0, -.03, 0), r * .86, 12, stuff=LEATHER, col=hexc('120d0b')), tube(np.stack([0 * np.arange(9.), np.cos(np.linspace(-1.4, 1.4, 9)) * r * 1.07, np.sin(np.linspace(-1.4, 1.4, 9)) * r * 1.03], 1), .016, 6, col=(.8,) * 3, edge=.4, **m), locks(np.stack([0 * np.arange(14.), np.cos(np.linspace(-.9, 1.1, 14)) * r * 1.08, -np.sin(np.linspace(-.9, 1.1, 14)) * r * 1.04], 1), np.tile(A(0, 1, -.7), (14, 1)), .24, .030, .4, 5, 4, (0, -.6, -1), .7, .05, 3, slot=4, stuff=HAIR)])


@ta
def qua_sat():
    k = 1.55; y0 = 1.95; V = lambda x, y, z: A(x * k, y0 + y * k, z * k); K = lambda *v: A(*v) * k
    J = {n: V(*v) for n, v in dict(hips=(0, 0, -.12), chest=(0, .02, .10), neck=(0, .10, .25), head=(0, .425, .42), nose=(0, .33, .86), jaw=(0, .385, .46), w1=(.11, .10, .14), w2=(.47, .17, .00), w3=(.90, .15, .15), tip=(1.18, .13, .10), thigh=(.08, -.09, -.08), shin=(.10, -.24, -.01), foot=(.10, -.42, -.08), toe=(.10, -.44, .04), tail=(0, .01, -.32)).items()}
    F = Flyer(J, {n: r * k for n, r in dict(hips=.13, chest=.15, neck=.055, head=.075, wing=.040, leg=.021).items()}); J = F.J; sk, M = F.sk, F.M; P = J['foot']; TOE = ((0, 1.), (.60, .92), (-.60, .92), (PI, .8)); td = [A(np.sin(w), 0, np.cos(w)) for w, _ in TOE]
    # xương nhỏ: bốn ngón chân, ba nhóm gươm ở đầu cánh, lông dài sau cánh, hai bên đuôi, lưỡi, yếm cổ
    for S, s in (('L', 1), ('R', -1)):
        m = A(s, 1, 1); [sk.add('toe%d%s' % (i, S), 'foot' + S, P * m, (P + td[i] * .12 * k) * m, .02) for i in range(4)]; [sk.add('fan%d%s' % (i, S), 'wing3' + S, (J['w3'] + (J['tip'] - J['w3']) * (.90 - .34 * i)) * m, (J['tip'] + K(.3 - .2 * i, 0, -.25 * i)) * m, .03) for i in range(3)]
        [sk.add('lua%d%s' % (i, S), 'wing%d%s' % (i, S), ((J['w%d' % i] + J['w%d' % (i + 1)]) / 2 + K(0, 0, -.06)) * m, ((J['w%d' % i] + J['w%d' % (i + 1)]) / 2 + K(.05, 0, -.45)) * m, .03) for i in (1, 2)]; sk.add('tail' + S, 'tail1', V(s * .03, .01, -.28), V(s * .20, 0, -.75), .03)
    sk.add('luoi', 'jaw', J['jaw'] + K(0, .012, .05), J['jaw'] + K(0, .0, .20), .01); sk.add('yem', 'neck', V(0, .33, .37), V(0, .20, .40), .02)
    flows(sk, 'chest', [V(.10, .17, .06), V(0, .21, .06), V(-.10, .17, .06)], K(0, -.01, -.19)); sk.add('orbit', 'root', (0, y0, 0)); sk.shield('chest', V(0, .02, .06), V(0, 0, -.16), .13 * k); sk.meta['looks_at'] = False; g = np.random.default_rng(14)
    # ---- mình: ức vồng, lông xơ xác
    c = Clay(V(-.30, -.32, -.48), V(.30, .66, .72), .0125); c.ball(V(0, 0, .06), K(.140, .150, .195), 0); c.ball(V(0, -.005, -.14), K(.115, .112, .175), .10); c.ball(V(0, .07, .15), K(.115, .105, .125), .08); c.cone(J['thigh'], J['shin'], .064 * k, .030 * k, .05, sym=True); body = c.like(); p = c.part(3400, stuff=FEATHER, slot=1, col=(.7,) * 3); p.uv[:] = (.1, .3); M.add(p, ['hips', 'chest', 'thighL', 'thighR'], eps=.03, soft=6)
    r, nn = strew(p, 480, 3, lambda m: (m[:, 1] > y0 - .20 * k) * 1.); q = []
    for a, n in zip(r, nn): f = A(0, -.12, -1) - n * (A(0, -.12, -1) @ n); q.append(plume(a - n * .006, unit(f + g.normal(size=3) * .10) + n * g.uniform(.12, .34), n, .125 * k * g.uniform(.75, 1.25), .030 * k, .10, 5, 0., 1, np.ones(3) * g.uniform(.70, 1.15)))
    p = M.add(join(q), ['hips', 'chest', 'thighL', 'thighR'], eps=.04, soft=0); p.w = p.w.reshape(len(q), -1, p.w.shape[1]).mean(1).repeat(len(q[0].v), 0)      # mỗi lông đi theo một chỗ da, không bị kéo giãn
    # ---- cổ trụi: da nhăn, cổ lông trắng ở gốc
    NP = np.stack([V(0, .06, .20), V(0, .15, .30), V(0, .24, .335), V(0, .33, .335), V(0, .405, .37), V(0, .43, .43)]); ts = np.linspace(0, 1, 40); nc = curve(NP, 40); nk = tube(nc, (.066 - .026 * smooth(0, .45, ts) + .010 * smooth(.75, 1, ts) + .0036 * np.sin(ts * 78)) * k, 16, stuff=HIDE, slot=0, col=hexc('a06a5e')); nk.col = nk.col * (.62 + .60 * fbm(nk.v, 9.))[:, None]
    tn = np.clip(((nk.v - NP[0]) @ unit(NP[-1] - NP[0])) / np.linalg.norm(NP[-1] - NP[0]), 0, 1); w = np.zeros((len(nk.v), len(sk.names))); a_ = smooth(.0, .28, tn); b_ = smooth(.70, .98, tn); w[:, sk.i('chest')] = 1 - a_; w[:, sk.i('neck')] = a_ * (1 - b_); w[:, sk.i('head')] = a_ * b_; M.add(nk, w=w)
    for i in range(9):      # nếp da xếp quanh cổ, dày ở phía trước
        u = .30 + .062 * i; j = int(u * 39); R_ = frame(unit(nc[j + 1] - nc[j - 1]), Z); an = np.linspace(-2.2, 2.2, 15); rr = (.066 - .026 * smooth(0, .45, u) + .0045) * k; q_ = np.stack([nc[j] + (R_[:, 0] * np.cos(a) + R_[:, 1] * np.sin(a)) * rr * (1 + .05 * np.cos(a)) + A(0, -.010 * np.cos(a * .8), 0) for a in an + g.uniform(-.3, .3)]); f_ = tube(q_, .0068 * k * np.sin(np.linspace(.1, PI - .1, 15)), 6, stuff=HIDE, slot=0, col=hexc('8f5a50')); f_.col = f_.col * g.uniform(.8, 1.1); M.add(f_, 'neck', soft=0)
    for x, L_, sd in ((.012, .150, 1), (-.014, .115, 2), (.0, .090, 3)): t_ = np.linspace(0, 1, 10); yv = tube(curve([V(x, .345, .385), V(x * 1.6, .345 - L_ * .5, .405), V(x * 1.2, .345 - L_, .392)], 10), np.stack([(.006 + .010 * np.sin(PI * t_ ** 1.6)) * k, (.009 + .016 * np.sin(PI * t_ ** 1.6)) * k], 1), 9, ref=X, stuff=HIDE, slot=0, col=hexc('9a3f36')); yv.col = yv.col * (.7 + .5 * fbm(yv.v + sd, 22.))[:, None]; M.add(yv, 'yem', soft=0)
    ax = unit(NP[1] - NP[0]); Rr = frame(ax, Y); q = []
    for j in range(3):
        for i in range(20): a = (i + .5 * j) / 20 * TAU; o = Rr[:, 0] * np.cos(a) + Rr[:, 1] * np.sin(a); q.append(plume(NP[0] + ax * (.055 + .030 * j) * k + o * .056 * k, unit(o * 1. + ax * (.25 + .25 * j)), ax, (.120 - .016 * j) * k * g.uniform(.8, 1.2), .022 * k, .35, 5, 0, 6, np.ones(3) * g.uniform(.75, 1.05)))
    M.add(join(q), 'chest', soft=0)
    # ---- đầu sọ trụi, mắt sâu, mỏ sắt nứt vá đinh
    H_ = J['head']; c = Clay(H_ + K(-.13, -.13, -.13), H_ + K(.13, .13, .20), .0075); c.ball(H_ + K(0, .010, .010), K(.070, .068, .090), 0); c.cone(H_ + K(0, .0, .05), H_ + K(0, -.010, .10), .058 * k, .046 * k, .04); c.ball(H_ + K(.050, .022, .055), K(.022, .017, .024), .014, '-', sym=True); c.path([H_ + K(.030, .052, .085), H_ + K(.058, .044, .055), H_ + K(.066, .022, .010)], [.012 * k, .013 * k, .010 * k], .015, sym=True); p = c.part(3000, stuff=HIDE, slot=0, col=hexc('8c5248')); p.col = p.col * (.6 + .6 * fbm(p.v, 13.))[:, None]; M.add(p, 'head', soft=0)
    for s in (1, -1): M.add(deep_eye(H_ + K(s * .052, .021, .058), (s * .9, .30, .55), .024 * k, .10, 1.35), 'head', soft=0); M.add(orb_(H_ + K(s * .058, .023, .062), .0185 * k, 10, stuff=GLOW, slot=5, glow=1.4), 'head', soft=0)
    t = np.linspace(0, 1, 18); m3 = dict(stuff=METAL, slot=3); ub = curve([H_ + K(0, .006, .075), H_ + K(0, .012, .20), H_ + K(0, -.012, .34), H_ + K(0, -.10, .415), H_ + K(0, -.155, .400)], 18); M.add(tube(ub, np.stack([.050 * (1 - t ** 1.7 * .94), .056 * (1 - t ** 1.9 * .92)], 1) * k, 12, ref=X, edge=np.repeat(smooth(.5, 1, t), 13), col=(.86,) * 3, **m3), 'head', soft=0)
    lb = curve([J['jaw'] + K(0, .004, .0), J['jaw'] + K(0, -.012, .15), J['jaw'] + K(0, -.030, .29)], 12); t = np.linspace(0, 1, 12); M.add(tube(lb, np.stack([.040 * (1 - t ** 1.7 * .92), .021 * (1 - t ** 1.8 * .88)], 1) * k, 10, ref=X, col=(.68,) * 3, **m3), 'jaw', soft=0)
    M.add(tube(curve([J['jaw'] + K(0, .010, .03), J['jaw'] + K(0, .014, .12), J['jaw'] + K(0, .004, .21)], 9), np.stack([np.linspace(.018, .003, 9), np.linspace(.008, .003, 9)], 1) * k, 8, ref=X, stuff=SKIN, col=hexc('7a2a2c')), 'luoi', soft=0)
    for s in (1, -1):      # mí mắt nhăn, lỗ mũi, đinh gốc mỏ
        for i, (r_, dy) in enumerate(((.029, .004), (.036, .007), (.043, .010))): M.add(tube(np.stack([H_ + K(s * (.060 - .004 * i), .021 + dy * .3 + r_ * np.sin(a) * .8, .057 + r_ * np.cos(a)) for a in np.linspace(-.35, PI + .35, 12)]), .0052 * k * np.sin(np.linspace(.25, PI - .25, 12)), 6, stuff=HIDE, slot=0, col=np.array(hexc('84493f')) * (1 - .12 * i)), 'head', soft=0)
        M.add(_orb(H_ + K(s * .043, .034, .105), 1., 9, tuple(K(.007, .009, .018)), stuff=LEATHER, slot=0, col=hexc('0c0a0a')), 'head', soft=0); [M.add(orb_(H_ + K(s * .050 * np.cos(a), .006 + .055 * np.sin(a), .086), .0075 * k, 7, col=(1.1,) * 3, **m3), 'head', soft=0) for a in (-.7, -.1, .5, 1.1)]
    ck = [H_ + K(.049, .040, .13), H_ + K(.051, .010, .155), H_ + K(.046, .026, .19), H_ + K(.044, -.012, .225)]; M.add(tube(ck, .0036 * k, 4, stuff=LEATHER, col=hexc('0d0908')), 'head', soft=0)      # vết nứt trên mỏ, hai miếng vá
    for z, y in ((.145, .024), (.205, .010)): M.add(box(H_ + K(.049 - .06 * (z - .145), y, z), K(.007, .052, .026), rot(X, .5) @ rot(Y, -.10), .003, col=(.55,) * 3, **m3), 'head', soft=0); [M.add(orb_(H_ + K(.054 - .06 * (z - .145), y + e * .8, z + e * .45), .0062 * k, 6, col=(1.1,) * 3, **m3), 'head', soft=0) for e in (-.022, .022)]
    # vương miện: mười một đầu tên gãy cắm trên sọ
    for i in range(11):
        a = (i - 5) / 5 * 1.9 + PI; h1 = g.uniform(.13, .21); o = A(np.sin(a) * .052, 0, np.cos(a) * .066); b = H_ + K(*(o + A(0, .050, .0))); d = unit(A(np.sin(a) * .55, 1, np.cos(a) * .45 - .15)); e = b + d * h1 * k; R = frame(np.cross(d, unit(A(np.cos(a), 0, -np.sin(a)))), d); tip_ = slab([(-.022, 0), (-.030, .018), (0, .092), (.030, .018), (.022, 0), (0, .012)], .010, .003, col=(1.05,) * 3, **m3); M.add(tube([b - d * .03, e], .0085, 6, stuff=WOOD, col=hexc('5c4630')), 'head', soft=0); M.add(tip_.map(R, e, 1.25), 'head', soft=0)
        if i % 3 == 1: M.add(tube(np.stack([e - d * .02 + (R[:, 0] * np.cos(w_) + R[:, 2] * np.sin(w_)) * .013 for w_ in np.linspace(0, 3 * TAU, 16)]), .006, 4, stuff=CLOTH, slot=4), 'head', soft=0)
    # ---- thanh gươm xuyên ngang cổ
    mid = nc[17]; R = np.stack([Y, np.cross(-X + A(0, -.16, .05), Y), unit(-X + A(0, -.16, .05))], 1); R = np.stack([unit(np.cross(Y, R[:, 2])), Y, R[:, 2]], 1); R[:, 1] = np.cross(R[:, 2], R[:, 0]); R = R @ rot(Z, PI / 2); M.add(blade(1.20, .052, 2, True, .125, .3).map(R, mid - R[:, 2] * .40), 'neck', soft=0); M.add(orb_(mid + A(.062, 0, 0), (.022, .045, .045), 10, stuff=SKIN, col=hexc('5a1a18')), 'neck', soft=0); M.add(orb_(mid - A(.062, .012, 0), (.022, .045, .045), 10, stuff=SKIN, col=hexc('5a1a18')), 'neck', soft=0)
    ht = mid - R[:, 2] * .24; cloth(sk, M, 'giai', 'neck', [[ht + A(dx, -.03 - .17 * j, -.03 * j) for j in range(4)] for dx in (-.055, .055)], 12, 7, .008, .018, 1.2, .16, 1, slot=4, out=Z, spring=dict(stiff=.7, drag=.35, grav=.8), seed=6)
    # ---- cánh: xương cánh, lông sẫm bên trong, chín thanh gươm xoè ở đầu cánh
    W1, W2, W3, TP = J['w1'], J['w2'], J['w3'], J['tip']; wb = tube(np.concatenate([curve([W1 - K(.05, .02, 0), W1, (W1 + W2) / 2 + K(0, .01, .02), W2], 12), curve([W2, (W2 + W3) / 2 + K(0, .0, -.01), W3], 9)[1:], curve([W3, TP], 6)[1:]]), np.interp(np.arange(25), [0, 11, 19, 24], [.046, .034, .026, .018]) * k, 10, stuff=FEATHER, slot=1, col=(.6,) * 3); wb.uv[:] = (.1, .3); M.add(wb, ['chest', 'wing1L', 'wing2L', 'wing3L'], eps=.03, mirror=True); wq = {1: [], 2: [], 3: []}; fan = [[], [], []]; tr = {1: [], 2: []}; TUA = []; U = Y
    for i in range(9):
        f = i / 8; an = .02 + 1.28 * f ** .92; L = (1.20 - .22 * f + .10 * np.sin(PI * f)) * 1.0; d = unit(A(np.cos(an), 0, -np.sin(an))); o = W3 + (TP - W3) * (1 - f * .88) + A(0, -.010 * i + .02, 0); fan[i // 3].append(blade(L, .070 + .008 * (i % 2), i + 3, True, .075, .5).map(np.stack([np.cross(U, d), U, d], 1), o))
        if i in (1, 4, 7): kn = o + d * .10; TUA.append((kn, d, i)); fan[i // 3].append(tube(np.stack([kn + (np.cross(U, d) * np.cos(w_) + U * np.sin(w_)) * .030 + d * .012 * j / 3 for j, w_ in enumerate(np.linspace(0, 2.5 * TAU, 18))]), .013, 5, stuff=CLOTH, slot=4))
    for i in range(13): f = (i + .5) / 13; an = 1.32 + .20 * f; tr[2].append(quill(W3 + (W2 - W3) * f, (np.cos(an), 0, -np.sin(an)), U, (.47 - .04 * f) * k * g.uniform(.88, 1.06), .042 * k, .12, 9, -.0022 * i, 1, (.85,) * 3, i + 20))
    for i in range(10): f = (i + .5) / 10; an = 1.50 + .12 * f; tr[1].append(quill(W2 + (W1 - W2) * f, (np.cos(an), -.05, -np.sin(an)), U, (.42 - .05 * f) * k * g.uniform(.88, 1.06), .042 * k, .12, 7, -.0022 * (i + 13), 1, (.85,) * 3, i + 40))
    for row, (L, dy, n) in enumerate(((.25, .012, 13), (.155, .024, 15), (.095, .034, 16))):
        sl = 2 if row == 1 else 1
        for i in range(n): f = (i + .5) / n; an = 1.30 + .25 * f; wq[2].append(plume(W3 + (W2 - W3) * f + K(0, dy, .010), (np.cos(an), .02, -np.sin(an)), U, L * k, .030 * k, .10, 5, 0, sl, np.ones(3) * g.uniform(.8, 1.15)))
        for i in range(n - 3): f = (i + .5) / (n - 3); wq[1].append(plume(W2 + (W1 - W2) * f + K(0, dy + .006, .015), (.05, .02, -1), U, L * k, .032 * k, .10, 5, 0, sl, np.ones(3) * g.uniform(.8, 1.15)))
        for i in range(8): f = (i + .5) / 8; an = .25 + 1.05 * f; wq[3].append(plume(W3 + (TP - W3) * (1 - f * .95) + K(0, dy * .8 + .012, .006), (np.cos(an), .04, -np.sin(an)), U, L * .62 * k, .026 * k, .10, 5, 0, sl, np.ones(3) * g.uniform(.8, 1.15)))
    for i in range(145): f = (i * .618034) % 1; k_, a_, b_ = (1, W1, W2) if f < .45 else (2, W2, W3) if f < .88 else (3, W3, TP); u = f / .45 if f < .45 else (f - .45) / .43 if f < .88 else (f - .88) / .12 * .8; w = g.uniform(-.9, 2.3); an = g.uniform(-.2, .2); wq[k_].append(plume(a_ + (b_ - a_) * u + K(0, .045 * np.cos(w) * (1 - .55 * f), .043 * np.sin(w) * (1 - .55 * f)), (.35 + an + 1.3 * smooth(.9, 1.7, w), .02 + .16 * np.cos(w), -1 + 1.15 * smooth(.9, 1.7, w)), (0, np.cos(w), np.sin(w)), .10 * k * g.uniform(.8, 1.2), .020 * k, .16, 5, 0, 1, np.ones(3) * g.uniform(.75, 1.2)))
    for k_ in (1, 2, 3): M.add(join(wq[k_]), 'wing%dL' % k_, soft=0, mirror=True); M.add(join(fan[k_ - 1]), 'fan%dL' % (k_ - 1), soft=0, mirror=True)
    for k_ in (1, 2): M.add(join(tr[k_]), 'lua%dL' % k_, soft=0, mirror=True)
    d1 = unit(W2 - W1)      # vai lợp mảnh khiên vỡ của người đã chết, đinh tán
    for i, (u, w, l) in enumerate(((.62, .050, .050), (.40, .062, .058), (.17, .074, .064), (-.04, .080, .066))): M.add(lame(W1 + (W2 - W1) * u + K(0, .046 + .006 * i, .004), unit(A(.10 - .12 * i, 1, .16)), d1, w * k, l * k, .024 * k, 1 - .12 * (i % 2)), 'wing1L' if i < 3 else ['chest', 'wing1L'], soft=0, mirror=True); [M.add(orb_(W1 + (W2 - W1) * (u - .02) + K(0, .060 + .006 * i, z), .0085 * k, 7, col=(1.15,) * 3, **m3), 'wing1L', soft=0, mirror=True) for z in (-.030 - .003 * i, .038 + .003 * i)]
    M.add(join([tube(np.stack([W2 + (W3 - W2) * u + (A(0, np.cos(w), 0) + A(-.15, 0, .98) * np.sin(w)) * r_ * k for w in np.arange(16) / 16 * TAU]), np.tile([.006, .020], (16, 1)), 6, ref=unit(W3 - W2), closed=True, col=(.75,) * 3, edge=.3, **m3) for u, r_ in ((.10, .043), (.92, .036))]), 'wing2L', soft=0, mirror=True)
    rib = lambda P: (lambda q_: (setattr(q_, 'col', q_.col * (.55 + .5 * fbm(q_.v, 14.))[:, None]), q_)[1])(tube(P, np.stack([np.linspace(.024, .036, len(P)), np.full(len(P), .0045)], 1), 6, ref=X, stuff=CLOTH, slot=4))
    for S, s in (('L', 1), ('R', -1)): [hang(sk, M, 'tua%d%s' % (i, S), 'fan%d%s' % (i // 3, S), (kn + A(0, -.03, 0)) * A(s, 1, 1), .34 - .02 * i, None, 2, rib, dict(stiff=.35, drag=.18, grav=1.1), (0, -1, -.35)) for kn, d, i in TUA]
    # ---- đuôi, chân, mũ sắt
    for i in range(9): x = (i - 4) / 4; M.add(quill(V(x * .040, .01 - .0016 * abs(i - 4), -.28), (x * .50, -.03, -1), U, (.54 - .09 * abs(x)) * k * g.uniform(.85, 1.05), .042 * k, .06, 9, -.0022 * i, 1, (.85,) * 3, i + 60, .35), 'tail1' if abs(x) < .3 else 'tailL' if x > 0 else 'tailR', soft=0)
    [M.add(plume(V(x * .055, .045, -.24), (x * .32, 0, -1), U, .23 * k, .038 * k, .10, 5, 0, 2), 'tail1', soft=0) for x in np.linspace(-1, 1, 6)]
    lg = tube([J['shin'], (J['shin'] + J['foot']) / 2 + K(0, 0, -.006), J['foot']], [.021 * k, .015 * k, .018 * k], 9, n=10, stuff=HIDE, slot=0, col=hexc('4a4038')); M.add(lg, ['thighL', 'shinL'], mirror=True); M.add(join([tube(np.stack([J['foot'] + (J['shin'] - J['foot']) * v + A(np.cos(w_) * .034, 0, np.sin(w_) * .034) for w_ in np.arange(12) / 12 * TAU]), .010, 5, closed=True, col=(.7,) * 3, **m3) for v in (.25, .40)]), 'shinL', soft=0, mirror=True)
    for i, (d, (w, L)) in enumerate(zip(td, TOE)):      # ngón có đốt, vảy vòng, vuốt sắt
        tt = np.linspace(0, 1, 13); a = curve([P + K(0, .002, 0), P + d * .060 * L * k + K(0, .016, 0), P + d * .112 * L * k + K(0, -.020, 0)], 13); M.add(join([tube(a, .0170 * k * (1 - .32 * tt) * (1 + .16 * np.cos(tt * TAU * 3)), 9, stuff=HIDE, slot=0, col=hexc('4a4038'))] + [box(a[j] + K(0, .0145 - .004 * tt[j], 0), K(.017, .006, .014), frame(unit(a[j + 1] - a[j - 1]), Y), .003, stuff=HIDE, slot=0, col=hexc('5d5046')) for j in (2, 5, 8, 11)]), 'toe%dL' % i, mirror=True, soft=0); M.add(horn([P + d * .096 * L * k + K(0, -.004, 0), P + d * .140 * L * k + K(0, -.014, 0), P + d * .142 * L * k + K(0, -.098, 0)], .0150 * k, 12, 8, **{**m3, 'slot': 3}), 'toe%dL' % i, mirror=True, soft=0)
    hp = J['foot'] + A(0, -.255, 0); sk.add('mu', 'footL', hp); pad(sk, M); M.add(helm().map(eul(.10, .35, .10), hp), 'mu', soft=0)
    sk.meta['speed'] = dict(walk=2.0, run=6.0)

    # ================================================================ động tác
    C = Clips(sk); amp, fold = .62, .34; beat = lambda t, n: -.080 * k * np.sin(TAU * (n * t - .02)); UP = -.46
    air_, flap_ = F.air, F.flap; SM = ['fan%d%s' % (i, S) for i in range(3) for S in 'LR'] + ['lua%d%s' % (i, S) for i in (1, 2) for S in 'LR']

    def air2(p, y=0., z=0., pitch=0., roll=0., neck=0., head=0., turn=0., jaw=0., tail=0., legs=.5, x=0.):
        air_(p, y, z, pitch, roll, neck, head, turn, jaw, tail, legs, x); sp = .06 + .14 * abs(tail - .25) + .10 * max(jaw, 0); p.turn('tailL', 0, -sp, .10 * roll); p.turn('tailR', 0, sp, .10 * roll); p.turn('luoi', -.30 * jaw, .12 * turn); p.turn('yem', .35 * (pitch - UP) * .3 - .5 * neck, 0, -.35 * turn - .3 * roll); [p.turn('toe%dR' % i, (.30 - .45 * legs) * (1 if i < 3 else -1)) for i in range(4)]; return p

    def flap2(p, t, amp=.75, **o):
        flap_(p, t, amp, **o); n = o.get('n', 1.)
        for S, s in (('L', 1), ('R', -1)): [p.turn('fan%d%s' % (i, S), .06 * np.sin(TAU * (n * t - .33)), s * max(0, np.cos(TAU * (n * t - .08))) * (.12 - .09 * i), s * amp * (.20 - .04 * i) * np.sin(TAU * (n * t - .34 + .03 * i))) for i in range(3)]; [p.turn('lua%d%s' % (i, S), amp * .30 * np.sin(TAU * (n * t - .20 - .05 * i))) for i in (1, 2)]
        return p
    F.air, F.flap = air2, flap2

    def base(p, t, pitch, n, a=amp, neck=0., head=0., y=0., **o): F.air(p, y + beat(t, n) * a / amp, pitch=pitch, neck=neck, head=head, tail=.25 + .10 * wave(t, n, -.2), **o); return F.flap(p, t, a, n=n)
    C.bake('idle', lambda t: base(Pose(sk), t, UP + .03 * wave(t), 3, neck=.10 + .06 * wave(t, 1, .2), head=.10, turn=.14 * wave(t), y=.08 * wave(t, 1, .1), legs=.35 + .08 * wave(t, 1, .2)), 2.85)
    C.bake('walk', lambda t: base(Pose(sk), t, UP * .35, 2, neck=.06 * wave(t, 2), legs=.7), 1.8); C.bake('run', lambda t: base(Pose(sk), t, .14, 2, amp * 1.08, neck=.25, legs=1.2), 1.12)

    def wings(p, w, tw=0.):
        """w: (nâng, đưa ra trước, gập khuỷu, xoè đầu cánh) cho từng bên."""
        for S, s, v in (('L', 1, w[0]), ('R', -1, w[1])): p.turn('wing1' + S, tw, -s * v[1] * .60, s * v[0] * .60); p.turn('wing2' + S, 0, -s * (v[1] * .30 + v[2]), s * v[0] * .28); p.turn('wing3' + S, 0, -s * (v[1] * .25 - v[2] * 1.2) + s * v[3], s * v[0] * .22)
        return p

    def act_(name, secs, T, rows, W, marks, extra=None):
        """rows: cao, tới, chúc đầu, nghiêng, cổ, đầu, xoay, mỏ, đuôi, chân; W: hai cánh. Đầu và cuối trộn vào nhịp vỗ của dáng bay."""
        T = np.asarray(T, float) / secs; N_ = (0, 0, UP, 0, .10, .10, 0, 0, .25, .35); rows = [N_ if r is None else r for r in rows]; W = np.array([np.zeros((2, 4)) if w is None else (w if np.ndim(w) == 2 else [w, w]) for w in W], float)

        def fn(t):
            v = kf(t, T, rows); p = Pose(sk); F.air(p, v[0] * k, v[1] * k, v[2], v[3], v[4], v[5], v[6], v[7], v[8], v[9]); w = pulse(t, .02, T[1] * .9, T[-2], 1.); P2 = Pose(sk); n = max(round(secs / .95), 1); F.flap(P2, t, amp, n=n); p.move('hips', 0, beat(t, n) * (1 - w), 0); at_ = lambda x: kf(np.clip(x, 0, 1), T, W.reshape(len(W), -1)).reshape(2, 4); wv = at_(t); lag = at_(t - .055 / secs) - wv; wings(p, wv)
            for b in ['wing%d%s' % (i, S) for i in (1, 2, 3) for S in 'LR']: p.R[b] = blend(P2.R.get(b, np.eye(3)), p.R.get(b, np.eye(3)), w)
            for b in SM: p.R[b] = blend(P2.R.get(b, np.eye(3)), np.eye(3), w)
            for j, (S, s) in enumerate((('L', 1), ('R', -1))): [p.turn('fan%d%s' % (i, S), 0, -s * np.clip(lag[j, 1], -.9, .9) * (.42 - .10 * i), s * np.clip(lag[j, 0], -.9, .9) * (.42 - .08 * i)) for i in range(3)]; [p.turn('lua%d%s' % (i, S), np.clip(lag[j, 0], -.9, .9) * .55) for i in (1, 2)]
            if extra: extra(p, t * secs)
            return p
        C.bake(name, fn, secs, False, marks=marks)
    # attack1: kéo hai cánh gươm ra sau rồi chém chéo vào nhau như kéo
    act_('attack1', 1.5, [0, .44, .58, .72, .92, 1.5], [None, (.10, -.16, UP - .28, 0, -.10, .1, 0, .1, .1, .5), (.11, -.18, UP - .32, 0, -.12, .1, 0, .1, .1, .5), (-.12, .34, .22, 0, .20, -.1, 0, .5, .45, .9), (-.13, .36, .18, 0, .15, -.1, 0, .3, .45, .8), None], [None, (.75, -.55, -.10, .10), (.80, -.65, -.12, .10), (-.10, 1.75, .10, -.15), (-.30, 1.95, .15, -.15), None], dict(strike=.72))
    # attack2: rướn cổ ra sau, bổ mỏ tới, vuốt đưa ra trước
    act_('attack2', 1.4, [0, .40, .54, .66, .86, 1.4], [None, (.24, -.22, UP - .20, 0, -.55, .35, 0, .1, .1, -.1), (.25, -.24, UP - .22, 0, -.60, .38, 0, .1, .1, -.2), (-.42, .60, .52, 0, .62, -.45, 0, .55, .55, -.9), (-.40, .60, .42, 0, .55, -.40, 0, .2, .5, -.7), None], [None, (.95, -.20, 0, 0), (1.0, -.25, 0, 0), (.80, -.55, -.25, .25), (.70, -.40, -.15, .15), None], dict(strike=.66))

    def rattle(p, s):
        e = 0 if s < .55 else .07 * smooth(.55, .75, s) * (1 - smooth(1.02, 1.12, s)) + .13 * np.exp(-max(s - 1.05, 0) * 5) * (s > 1.03); [p.turn('wing3' + S, 0, g_ * e * np.sin(s * 62), g_ * e * .8 * np.sin(s * 71 + 1)) for S, g_ in (('L', 1), ('R', -1))]
    # howl: dựng đứng giữa trời, xoè hết gươm, rũ mạnh một cái
    act_('howl', 2.5, [0, .50, .92, 1.05, 1.22, 1.75, 2.5], [None, (.10, -.05, UP - .30, 0, -.20, -.1, 0, .2, .1, .3), (.20, -.10, UP - .62, 0, -.45, -.25, 0, .9, -.1, .2), (-.02, .10, UP + .20, 0, .25, 0, 0, .9, .5, .7), (-.04, .10, UP + .24, 0, .25, 0, 0, .7, .5, .7), (.06, 0, UP - .15, 0, -.05, 0, 0, .3, .2, .4), None], [None, (.50, -.05, -.15, .20), (.85, -.25, -.30, .30), (-.35, .55, -.10, .20), (-.45, .65, -.05, .20), (.25, 0, -.10, .10), None], dict(strike=1.05), rattle)
    act_('hit', .55, [0, .11, .24, .55], [None, (-.08, -.14, UP - .35, .30, -.45, .3, .5, .6, .1, .6), (-.07, -.12, UP - .28, .25, -.35, .2, .4, .4, .1, .5), None], [None, [(.55, -.30, .20, 0), (.15, -.45, .30, 0)], [(.45, -.20, .15, 0), (.10, -.35, .25, 0)], None], {})

    def die(t):
        """Khựng giữa trời, cánh gãy, rơi xoáy xuống, đập ngực, nẩy nhẹ rồi nằm xoãi cánh; mũ sắt lăn ra."""
        s = t * 2.0; a = pulse(s, 0, .16, .26, .55); f = np.clip((s - .24) / .62, 0, 1) ** 2; hop = .13 * np.sin(PI * np.clip((s - .86) / .26, 0, 1)); d = smooth(.80, 1.30, s); p = Pose(sk); H = J['hips'][1]; low = .185 * k
        spin = 1.1 * smooth(.24, .86, s); F.air(p, .06 * a - (H - low) * f + hop * .8, .05 * f, UP * (1 - f) - .55 * a + .02 * d, (.75 * np.sin(PI * f) + .10 * d), -.45 * a + .5 * f + .55 * d, .25 * a + .20 * d, .25 * d, .7 * a + .12 * d, .1 + .15 * f, .4 + 1.0 * f); p.R['hips'] = rot(Y, spin) @ p.R['hips']
        sh = .20 * np.sin(PI * np.clip((s - .86) / .30, 0, 1)); up_ = np.sin(PI * np.clip((s - .15) / .75, 0, 1)); wings(p, [(1.05 * up_ - .30 * d + sh, -.55 * up_ - .10 * d, .35 * up_ + .10 * d, -.1), (.80 * up_ - .34 * d + sh, -.75 * up_ + .25 * d, .55 * up_ - .12 * d, .15)])
        lay = smooth(.72, 1.12, s)      # cánh trải sát đất: gập xuống ở vai rồi nằm phẳng
        for S, g_, yw in (('L', 1, .10), ('R', -1, .42)):
            for b, dn, ya in (('wing1', .68, yw), ('wing2', .06, yw - .30 * g_), ('wing3', .02, yw + .25)): flat = rot(Y, spin + g_ * ya) @ rot(Z, -g_ * (dn - 1.1 * sh)); p.face(b + S, blend(p.glob(b + S)[0], flat, lay))
            for b, an in (('thigh', 1.50), ('shin', 1.55), ('foot', 2.85)): p.face(b + S, blend(p.glob(b + S)[0], rot(Y, spin + .12 * g_) @ rot(X, an), smooth(.60, .88, s)))
        p.face('neck', blend(p.glob('neck')[0], rot(Y, spin) @ rot(X, 1.27), lay)); p.face('head', blend(p.glob('head')[0], rot(Y, spin + .25) @ rot(Z, .22) @ rot(X, -.24), smooth(.80, 1.30, s)))
        r = smooth(.86, 1.55, s); Gf, of = p.glob('mu'); go = A(np.sin(spin) * .45 + .75, .235, .95); w = smooth(.30, .86, s); o = of * (1 - w) + A(go[0] - .35, .24, go[2] - .45) * w; o = o * (1 - r) + go * r; o[1] = max(o[1], .235) + .10 * np.sin(PI * np.clip((s - .86) / .22, 0, 1)); place(p, 'mu', blend(Gf, rot(X, 1.35) @ rot(Y, 2.2 * r), w), o); return p
    C.bake('die', die, 2.0, False)
    hit = lambda z: body.hit(V(0, .6, z)[None], A(0, -1, 0), 0.)[0]; S_ = (('L', 1), ('R', -1))
    fit = Fit(sk, (H_ + K(0, .062, .0), unit(A(0, 1, -.1)), Z, .064 * k, .074 * k, 'head'), [(hit(z), unit(A(0, 1, dz)), b, s_ * k) for z, dz, b, s_ in ((.18, .3, 'chest', .7), (.08, .1, 'chest', .85), (-.03, 0, 'chest', .85), (-.14, -.05, 'hips', .75), (-.24, -.15, 'hips', .6))], [(V(s * .17, .150, .12), unit(A(s * .5, 1, 0)), 'wing1' + S, .85 * k) for S, s in S_], [('shin' + S, J['shin'] * A(s, 1, 1), J['foot'] * A(s, 1, 1), .019 * k) for S, s in S_] + [('wing2' + S, J['w2'] * A(s, 1, 1), J['w3'] * A(s, 1, 1), .040 * k) for S, s in S_], (V(0, .11, .24), unit(A(0, .6, .8)), .100 * k, .100 * k, 'chest'), [(J['jaw'] + K(s * .020, -.030, z), 'jaw', .8 * k) for s in (1, -1) for z in (.20, .11)], (V(0, 0, 0), .46 * k, .46 * k, 'chest'), .82 * k, c, .022 * k)
    done('qua_sat', sk, M, C, fit, dict(main='2c313c', second='46526a', metal='9aa3ae', cloth='7a2430', glow='ff5a3a', pale='d8d2c4'), 2.75, dict(walk=2.0, run=6.0))
