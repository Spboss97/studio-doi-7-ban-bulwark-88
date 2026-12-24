"""Mari dìu Cai bị thương: đỡ dậy, dìu đi lết, đỡ ngồi xuống ghế. Hai người nặn riêng, nhưng mỗi người khi nướng động tác đều dựng cả thế của người kia,
nên tay chạm đúng chỗ ở mọi khung hình. Khung chung: gốc của Cai ở (0, 0, 0) nhìn về +z, gốc của Mari ở meta.duo bên trái Cai.
Cai:  diu_day, diu_di (lặp), diu_ngoi, rồi dau_ngoi (ngồi thở, lặp). Đi một mình: dau_dung, dau_di.     Mari: diu_day, diu_di, diu_ngoi, cùng độ dài.
Chân trái của Cai bị thương: kéo lê, không nhấc nổi; tay phải ôm sườn trái; tay trái quàng vai Mari."""
from moves import *

SIDE = A(.465, 0, .09)      # Mari đứng cách Cai (mét)
STEP, SECS = .50, 1.75       # một vòng hai bước: mét, giây
DAY, NGOI = 4.4, 5.2
SEAT = .44
BACK = .32      # xoay lưng xong, hai người còn lùi chừng này mới chạm ghế
KC, KM = 1.76 / 1.78, 1.62 / 1.78      # cỡ người của Cai và Mari
# thân: gập, xoay, nghiêng | hông x, y, z | hông gập, xoay, nghiêng | đầu gập, xoay, nghiêng | chân trái ra ngoài, trước, cao, gót | chân phải như thế
LIMP = lambda t: None


def foot(t, a, b, lead, S, lift, heel, drag=0.):
    """Bàn chân đứng yên trên đất lùi đúng bằng quãng người đi; nhấc trong khoảng a..b."""
    q = (t - a) % 1.; w = b - a
    if q >= w: u = (q - w) / (1 - w); return lead - S * (q - w), 0., heel * smooth(.62, 1., u) ** 1.3
    u = q / w; z0 = lead - S * (1 - w); e = u - np.sin(TAU * u) / TAU * (.8 if not drag else .55)
    return z0 + (lead - z0) * e, lift * np.sin(PI * u) ** .8, heel + (drag - heel) * smooth(0, .3, u) if u < .5 and drag else (drag or heel) * (1 - smooth(.45, 1., u))


def bump(t, c, w): d = (t - c + .5) % 1. - .5; return np.exp(-(d / w) ** 2)


def cai_go(t, alone=0.):
    """Chân phải bước vội vì chân trái không chịu được sức nặng, rồi người ngả tới, kéo lê chân trái theo."""
    S = STEP / KC * (1 - .20 * alone); R = foot(t, .06, .28, .20 * (1 - .2 * alone), S, .055, .30); L = foot(t, .42, .84, .015, S, .004, .12, .50); hurt = bump(t, .17, .10); pull = bump(t, .62, .15)
    return np.array([.36 + .10 * hurt + .05 * pull + .06 * alone, -.10 + .10 * pull - .06 * hurt, -.13 * hurt * (1 - alone) - (.05 + .12 * pull) * (1 - alone) + alone * (.10 + .10 * hurt),
        .030 * hurt * (1 - alone) - .035 * (1 - hurt) * alone - .02 * alone, -.055 - .050 * hurt - .012 * pull, .005 + .03 * bump(t, .35, .14) - .02 * pull, .16, .10 * hurt - .14 * pull, -.05 * hurt + .11 * pull,
        .22 + .16 * hurt - .26 * bump(t, .74, .13), -.05 + .05 * wave(t, 1, .1), .06 * hurt - .05, .035, L[0], L[1], L[2], .01, R[0], R[1], R[2]])


def mari_go(t):
    R = foot(t, .40, .66, .16, STEP / KM, .045, .45); L = foot(t, .90, 1.16, .16, STEP / KM, .045, .45); load = bump(t, .17, .12); pull = bump(t, .62, .15)
    return np.array([.17 + .07 * load + .03 * pull, .06 - .05 * pull, .05 + .05 * load, .012 - .020 * load + .012 * pull, -.045 - .030 * load, .0, .06, .05 * wave(t, 1), .03,
        .02 + .05 * load, -.34 + .16 * bump(t, .80, .14), .10 * load, .02, L[0], L[1], L[2], .0, R[0], R[1], R[2]])


C0, M0 = cai_go(0.), mari_go(0.); CS, MS = C0.copy(), M0.copy()
CS[:12] = (.40, -.05, -.05, .0, -.075, -.01, .14, 0, .0, .22, -.05, 0); MS[:12] = (.18, .04, .06, -.01, -.06, 0, .06, 0, .02, .04, -.34, .05)


def feet(v, L, R): v = np.array(v, float); return np.concatenate([v, L, R])


# ---- đỡ dậy
def cai_day(t):
    """Ngồi bệt ôm sườn; hai người đếm nhịp; lần đầu đứng nửa chừng rồi khuỵu, lần sau mới lên được."""
    T = [0, .14, .26, .40, .50, .58, .76, .90, 1]; y = -.92 + .125; z = -.60
    B = [(.36, 0, -.10, .02, y, z, -.20, 0, 0, .40, -.10, -.10), (.40, 0, -.06, .02, y - .003, z, -.20, 0, 0, .28, .22, -.05), (.72, .05, -.04, .02, y, z + .02, .12, 0, 0, -.10, .05, 0), (.86, .06, -.08, .01, -.48, -.40, .34, 0, .03, -.30, 0, 0), (.80, .06, -.14, .03, -.58, -.46, .28, 0, .05, .20, .05, .1), (.88, .05, -.08, .02, -.54, -.42, .34, 0, .03, -.05, 0, 0), (.62, .02, -.08, -.02, -.20, -.10, .26, 0, 0, -.12, 0, 0), (.46, -.04, -.09, -.02, -.10, -.02, .18, 0, 0, .34, -.05, .05), C0[:12]]
    b = np.array(kf(t, T, B)); s = smooth(.56, .84, t); L = A(.05, .34, 0, -.25) * (1 - s) + C0[12:16] * s; L[3] += .45 * np.sin(PI * s); L[2] += .004 * np.sin(PI * s); return np.concatenate([b, L, C0[16:]])


def mari_day(t):
    """Quỳ một gối sát bên, luồn tay ra sau lưng anh, rồi dồn sức hai chân mà nâng."""
    T = [0, .14, .26, .40, .50, .58, .76, .90, 1]
    B = [(.34, -.20, .10, -.01, -.50, -.70, .10, -.05, 0, .10, -.45, .08), (.36, -.15, .10, -.01, -.50, -.70, .10, -.05, 0, .02, -.50, .10), (.46, -.05, .08, -.01, -.51, -.68, .16, 0, 0, -.12, -.30, .05), (.44, .02, .10, .01, -.33, -.46, .16, 0, 0, -.16, -.25, 0), (.50, 0, .12, .0, -.40, -.46, .18, 0, 0, .0, -.40, .10), (.48, .02, .12, .01, -.38, -.42, .18, 0, 0, -.14, -.25, 0), (.30, .04, .12, .02, -.14, -.16, .10, 0, 0, -.05, -.30, 0), (.20, .04, .09, .01, -.07, -.01, .07, 0, 0, .04, -.42, .08), M0[:12]]
    b = np.array(kf(t, T, B)); s = smooth(.28, .42, t); q = smooth(.60, .74, t); q2 = smooth(.74, .87, t); L = A(.03, -.18, 0, 0) * (1 - q) + M0[12:16] * q + A(0, 0, .035, 0) * np.sin(PI * q); R = A(.0, -.74, 0, 1.05) * (1 - s) + A(0, -.36, 0, 0) * s * (1 - q2) + M0[16:] * s * q2 + A(0, 0, .075, 0) * np.sin(PI * s) + A(0, 0, .03, 0) * np.sin(PI * q2); return np.concatenate([b, L, R])


# ---- đỡ ngồi xuống ghế
HY = .92
def seated(t=0.):
    b = wave(t); return np.array([.34 + .030 * b, -.06, .07, 0, -HY + SEAT / .9888 + .105, -.43 - BACK, -.02, 0, 0, .34 - .03 * b + .10 * bump(t, .5, .08), -.12 + .05 * wave(t, 1, .3), .10, .07, .20 - BACK, 0, -.10, .02, -.055 - BACK, 0, 0])
def cai_ngoi(t):
    """Chạm ghế, tay phải rời sườn chống ra mặt ghế, hạ dần, đoạn cuối buông người, rồi mới thở ra."""
    e = seated(); T = [0, .12, .26, .42, .52, .60, .72, 1]
    back = A(*[0] * 5, 1, *[0] * 6) * BACK; B = [C0[:12], CS[:12] - back * .45, (.58, -.10, -.08, .0, -.12, -.10 - BACK, .26, 0, 0, .10, -.30, 0), (.78, -.14, -.10, 0, -.26, -.30 - BACK, .34, 0, .02, -.05, -.20, 0), (.70, -.10, -.06, 0, e[4] + .035, -.42 - BACK, .24, 0, .02, -.20, -.05, 0), (.42, -.04, .0, 0, e[4] - .008, -.43 - BACK, .04, 0, 0, .34, 0, .05), (.26, -.04, .06, 0, e[4], -.43 - BACK, -.06, 0, 0, -.22, .10, .12), e[:12]]
    b = np.array(kf(t, T, B)); s = smooth(.05, .16, t); q = smooth(.44, .64, t); R = C0[16:] * (1 - s) + e[16:] * s + A(0, 0, .03, 0) * np.sin(PI * s); u = smooth(.17, .26, t); L1 = A(.05, -.02 - BACK, 0, .10); L = C0[12:16] * (1 - u) + L1 * u; L = L * (1 - q) + e[12:16] * q; L[2] += .012 * np.sin(PI * q); return np.concatenate([b, L, R])


def mari_ngoi(t):
    T = [0, .12, .26, .42, .52, .60, .72, .86, 1]
    B = [M0[:12], MS[:12], (.30, -.10, .06, -.01, -.10, -.02, .12, -.05, 0, .06, -.50, .05), (.44, -.18, .06, -.02, -.24, -.08, .22, -.08, 0, .02, -.50, .08), (.52, -.22, .05, -.02, -.31, -.12, .28, -.10, 0, .0, -.50, .10), (.54, -.24, .05, -.02, -.33, -.13, .28, -.10, 0, .02, -.55, .12), (.46, -.26, .02, -.02, -.24, -.10, .22, -.10, 0, .04, -.60, .12), (.22, -.22, .0, 0, -.06, -.02, .10, -.08, 0, .16, -.62, .08), (.05, -.12, 0, .01, -.014, 0, .02, -.04, .02, .16, -.50, .05)]
    B = [np.array(r, float) - A(*[0] * 5, 1, *[0] * 6) * BACK * n for r, n in zip(B, (0, .5, 1, 1, 1, 1, .95, .35, 0))]
    b = np.array(kf(t, T, B)); s = smooth(.03, .15, t); q = smooth(.15, .27, t); L = M0[12:16] * (1 - s) + A(.05, .14 - BACK, 0, 0) * s + A(0, 0, .035, 0) * np.sin(PI * s); R = M0[16:] * (1 - q) + A(.03, -.12 - BACK, 0, .10) * q + A(0, 0, .035, 0) * np.sin(PI * q); w = smooth(.80, .92, t); L = L * (1 - w) + A(.02, .05, 0, 0) * w + A(0, 0, .03, 0) * np.sin(PI * w); w2 = smooth(.72, .83, t); R = R * (1 - w2) + A(.02, -.04, 0, 0) * w2 + A(0, 0, .04, 0) * np.sin(PI * w2); return np.concatenate([b, L, R])


def alone(t): b = wave(t); v = CS.copy(); v[:12] = (.40 + .03 * b, -.10, .08, -.045, -.065 - .006 * b, -.01, .14, 0, .06, .26 - .04 * b, -.05 + .06 * wave(t, 1, .3), .04); v[12:] = (.05, .06, 0, .22, .02, -.05, 0, 0); return v


def body(m, v, near=0.):      # near: hông xa nhau, vai tựa vào nhau
    p = m.pose(); m.trunk(p, v[0], v[1], v[2] - .07 * near, v[3:6] - A(.02, 0, 0) * near, v[6], v[7], v[8], v[9:12] + A(0, 0, .05) * near); m.leg(p, 'L', v[12], v[13], v[14], v[15], yaw=.26); m.leg(p, 'R', v[16], v[17], v[18], v[19], yaw=.18); return p


class Pair:
    def __init__(s, cai=None, mari=None):
        s.c = cai or Mover(Human(1.76, headk=1.12, wide=1.0, limb=1.04, seed=2)); s.m = mari or Mover(Human(1.62, fem=1., headk=1.09, wide=.92, limb=.88, bust=.50, leg=1.0, seed=418, full=False))
    BODY = dict(diu_day=(cai_day, mari_day, DAY), diu_di=(cai_go, mari_go, SECS), diu_ngoi=(cai_ngoi, mari_ngoi, NGOI))

    def ribs(s, p, w=1., t=0.):      # tay phải ôm sườn trái
        G, o = p.glob('chest'); k = s.c.k; q = (o + G @ (A(-.050, -.060, .168) * k)) / k; ax = unit(G @ A(.86, .10, .16)); pl = unit(G @ A(-.05, -.60, -.80))
        if w >= 1: s.c.hand(p, 'R', q, (-.9, -.35, .15), along=ax, palm=pl, curl=.32); return
        return q, ax, pl

    def both(s, name, t):
        """Hai thế trong khung chung, đã đủ tay."""
        fc, fm, secs = s.BODY[name]; c, m = s.c, s.m; kc, km = c.k, m.k
        off = smooth(.66, .80, t) if name == 'diu_ngoi' else 0.; let = smooth(.72, .90, t) if name == 'diu_ngoi' else 0.; pc, pm = body(c, fc(t), 1 - off), body(m, fm(t), let - 1)
        # tay trái Cai quàng sau gáy Mari, cổ tay vắt qua vai bên kia
        pc.turn('claviL', 0, .10 * (1 - off), .16 * (1 - off)); G, o = pm.glob('clavi' + 'L'); a = pm.glob('armL')[1] + SIDE; W = a + A(.000, .030, .030); al, pl = unit(A(.10, -.62, .78)), unit(A(-.10, -.78, -.62)); el = A(.0, .05, -1.)
        if off:
            Q, th = pc.glob('shinL'); R2, th2 = pc.glob('thighL'); lap = th * .62 + th2 * .38 + A(.01, .100, .0); W = W * (1 - off) + lap * off + A(.05, .10, .10) * np.sin(PI * off); al = unit(al * (1 - off) + A(-.15, -.25, .95) * off); pl = unit(pl * (1 - off) + A(0, -1, -.2) * off); el = el * (1 - off) + A(.8, -.2, -.8) * off
        c.hand(pc, 'L', W / kc, el, along=al, palm=pl, curl=.38)
        # tay phải Cai: ôm sườn; lúc ngồi thì chống ghế
        s.ribs(pc)
        if name != 'diu_di':
            q, ax, pl_ = s.ribs(pc, 0.); g = pulse(t, .20, .34, .58, .74) if name == 'diu_ngoi' else 0.; d = pulse(t, .20, .27, .40, .60) * .0
            if g: at = A(-.245, (SEAT + .040) / kc, -.36 - BACK); n = q * (1 - g) + at * g + A(-.10, .02, .0) * 4 * g * (1 - g); c.hand(pc, 'R', n, (-.9, .1, -.6), along=unit(ax * (1 - g) + A(-.25, -.35, .9) * g), palm=unit(pl_ * (1 - g) + A(.1, -1, -.2) * g), curl=.32)
        # tay phải Mari vòng sau lưng Cai, giữ thắt lưng bên kia
        G, o = pc.glob('spine'); at = o + G @ (A(-.020, .015, -.165) * kc) - SIDE; ax = unit(G @ A(-.93, .02, .28)); pl = unit(G @ A(.25, .05, 1.)); hang = pm.glob('armR')[1] + A(-.115, -.43, .06); w = 1 - let; pm.turn('claviR', 0, .12 * w, 0)
        m.hand(pm, 'R', (at * w + hang * (1 - w) + A(-.02, .02, -.10) * 4 * w * (1 - w)) / km, A(-.1, -.7, -1.), along=unit(ax * w + A(-.05, -1, .15) * (1 - w)), palm=unit(pl * w + A(1, 0, 0) * (1 - w)), curl=.34)
        # tay trái Mari giữ cổ tay Cai trên vai mình; lúc cúi đỡ anh ngồi thì buông ra, chống tay lên đùi mình, anh ngồi yên rồi mới đứng thẳng, thả tay
        H, h = pc.glob('handL'); F, f = pc.glob('foreL'); let2 = smooth(.80, .94, t) if name == 'diu_ngoi' else 0.; u = unit(h - f); at = h + A(.060, -.105, .070) - SIDE; hang = pm.glob('armL')[1] + A(.115, -.43, .06); w = 1 - let2; al, pl, el = A(-.45, .85, -.15), A(-.25, -.10, -1), A(.65, -.9, -.2); cu = .62
        if name == 'diu_ngoi':
            q = smooth(.40, .56, t); T0, o0 = pm.glob('thighL'); o1 = pm.glob('shinL')[1]; C, _o = pm.glob('chest'); th = unit(o1 - o0); up_ = A(.25, 1, .1); up_ = unit(up_ - th * (up_ @ th)); on = o0 + (o1 - o0) * .66 + up_ * .125 * km - th * .06; at = at * (1 - q) + on * q + A(.10, .0, .16) * 4 * q * (1 - q)
            al = al * (1 - q) + unit(th + A(-.35, 0, 0)) * q; pl = pl * (1 - q) - up_ * q; el = el * (1 - q) + A(1., .1, -.5) * q; cu = .62 * (1 - q) + .22 * q
        fr = pm.glob('chest')[0] @ A(.10, 0, .12) * 4 * w * (1 - w)
        m.hand(pm, 'L', (at * w + hang * (1 - w) + fr) / km, el * w + A(.65, -.9, -.2) * (1 - w), along=unit(al * w + A(.05, -1, .15) * (1 - w)), palm=unit(pl * w + A(-1, 0, 0) * (1 - w)), curl=cu * w + .3 * (1 - w))
        if name != 'diu_ngoi' or w > .01: pm.ne = .24 * w
        return pc, pm


def pain(p, t, amt):
    """Nhăn mặt vì đau, chỉ bằng xương mặt."""
    sk = p.sk
    for S, g in (('L', 1), ('R', -1)):
        for n, d in (('brow_T_%s_003', (-1.6, -1.6, .3)), ('brow_T_%s_002', (-1.0, -.8, 0)), ('brow_B_%s_003', (-1.4, -1.8, .3)), ('lips_%s', (1.6, -.6, -.4)), ('cheek_T_%s_001', (0, 1.4, .3))):
            b = n % S
            if sk.has(b): p.move(b, *(A(g, 1, 1) * A(*d) * .001 * amt))
        if sk.has('lid' + S): p.turn('lid' + S, .34 * amt, 0, 0)
    if sk.has('jaw'): p.turn('jaw', .05 + .05 * amt, 0, 0)
    return p


def cai_clips(m, C):
    d = Pair(cai=m); sh = m.skirts; m.sk.meta['duo'] = [float(x) for x in SIDE]; m.sk.meta['sit']['diu_ngoi'] = m.sk.meta['sit']['dau_ngoi'] = (.43 + BACK) * m.k; m.sk.meta['speed']['diu_di'] = STEP / SECS; m.sk.meta['speed']['dau_di'] = STEP * .8 / (SECS * 1.1)
    HURT = dict(diu_di=lambda t: .35 + .65 * bump(t, .17, .12) + .4 * bump(t, .62, .12), diu_day=lambda t: .4 + .6 * pulse(t, .26, .36, .60, .80), diu_ngoi=lambda t: .4 + .6 * pulse(t, .26, .42, .62, .74))
    for n, (_, _, secs) in d.BODY.items():
        C.bake(n, lambda t, n=n: sh(pain(d.both(n, t)[0], t, HURT[n](t)), sat=(smooth(.30, .56, t) if n == 'diu_ngoi' else 1 - smooth(.28, .74, t) if n == 'diu_day' else 0.), floor=n == 'diu_day'), secs, n == 'diu_di', fps=60 if n == 'diu_di' else 30)

    def own(f, sat, seat_=False):
        def g(t):
            p = body(m, f(t)); d.ribs(p); a = p.glob('armL')[1]
            if seat_: Q, th = p.glob('shinL'); R2, th2 = p.glob('thighL'); m.hand(p, 'L', (th * .62 + th2 * .38 + A(.01, .100, 0)) / m.k, (.8, -.2, -.8), along=unit(A(-.15, -.25, .95)), palm=unit(A(0, -1, -.2)), curl=.38)
            else: m.hand(p, 'L', a / m.k + A(.10, -.45, .10 + .05 * wave(t, 1, .3)), (.6, -.1, -1), curl=.4)
            return sh(pain(p, t, .35 + .3 * bump(t, .2, .12)), sat=sat)
        return g
    C.bake('dau_ngoi', own(seated, 1., True), 3.4); C.bake('dau_dung', own(alone, 0.), 3.4); C.bake('dau_di', own(lambda t: cai_go(t, 1.), 0.), SECS * 1.1, fps=60)


def aside(p):      # váy phía Cai ép vào, không trùm lên chân anh
    for i, w in ((3, .5), (4, 1.), (5, .7)): b = 'sk%da' % i; p.R[b] = eul(0, 0, getattr(p, 'ne', 0.) * w) @ p.R[b]
    return p


def mari_clips(m, C):
    d = Pair(mari=m)
    def skirted(p): return aside(m.skirts(p, sat=.8 * smooth(.10, .42, -p.t['hips'][1] / m.k), long=1.))      # khi cô thấp người, váy nằm trên đùi
    m.sk.meta['duo'] = [float(-x) for x in SIDE]; m.sk.meta['speed']['diu_di'] = STEP / SECS
    for n, (_, _, secs) in d.BODY.items(): C.bake(n, lambda t, n=n: skirted(d.both(n, t)[1]), secs, n == 'diu_di', fps=60 if n == 'diu_di' else 30)
