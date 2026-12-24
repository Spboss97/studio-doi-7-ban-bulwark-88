"""Bà Nesta, người già vá lưới và bốc thuốc ở làng chài Sóng Ru (COT-TRUYEN-MO-DAU.md).
Mặt theo bốn bảng hình mẫu của chủ dự án: tóc bạc rẽ giữa, một bím trước vai trái và một bím sau lưng, nếp nhăn, da má chùng; cùng bộ đồ với Mari (lang_chai.py).
Váy và tạp dề thả rơi bằng Blender (vai.py).   python3 nesta.py      RAYS=12 khi thử      DAU=1: chỉ nửa người trên"""
from npc import *
from npc_06 import cork
from beasts import orb
import lang_chai as lc, xuong, trimesh
from mari import bust, FACE as BASE
from vai import drape
FACE = dict(BASE, iris='5c5a3c', haircol='8f8a82', lash=.28, sag=.007)
HAIR_ = ('77726b', 'a39e95', 'b4afa6'); WOOL, UNDER, APRON, PATCH, BELT, SHOE = '4d4238', '857b66', '9a8f78', '6b6152', '6b5236', '4f3b2a'


def bundle(k=1.):
    """Mớ lưới vá dở, quấn thành bó treo bên hông, có phao gỗ."""
    q = []; t = np.linspace(0, 1, 26); R = lambda u: .012 + .046 * np.sin(PI * np.clip(u * .93 + .05, 0, 1)) ** .7
    for i in range(11):
        for s in (1, -1): a = i / 11 * TAU + s * t * 3.4; r = R(t) * (1 + .10 * np.sin(5 * a + i)); q.append(tube(np.stack([np.sin(a) * r, .02 - .21 * t, np.cos(a) * r * .72], 1), .0017, 4, stuff=CLOTH, col=hexc('7c745e') * (.85 + .3 * ((i * 7) % 5) / 5)))
    q += [cork(.62).map(rot((0, 0, 1), 1.2 + .7 * i), (.040 * np.sin(1.9 * i), -.06 - .045 * i, .034 * np.cos(1.9 * i) + .012)) for i in range(4)]; q.append(tube(curve([(0, .075, 0), (.004, .045, .004), (0, .018, 0)], 8), .0034, 6, stuff=CLOTH, col=hexc(BELT))); return join(q).map(None, (0, 0, 0), k)


def shuttle():
    """Ghim đan lưới bằng gỗ, quấn chỉ gai."""
    b = sheet(np.stack([np.stack([np.array([x * w, y, 0]) for x in np.linspace(-1, 1, 5)]) for y, w in ((-.085, .008), (-.078, .0115), (-.03, .0120), (.045, .0115), (.075, .0065), (.095, .0012))]), .0042, (0, 0, 1), stuff=WOOD, col=hexc('8a6844')); return join([b] + [tube(np.array([[-.006 + .0024 * i, -.070, .0036], [-.006 + .0024 * i, 0, .0058], [-.006 + .0024 * i, .052, .0036]]), .0013, 4, n=8, stuff=CLOTH, col=hexc('a89a78')) for i in range(6)] + [tube(np.array([[-.006 + .0024 * i, -.070, -.0036], [-.006 + .0024 * i, 0, -.0058], [-.006 + .0024 * i, .052, -.0036]]), .0013, 4, n=8, stuff=CLOTH, col=hexc('a89a78')) for i in range(6)])


def nesta():
    h = Human(1.56, fem=1., headk=1.12, wide=.98, limb=.92, bust=.46, belly=.22, leg=.98, seed=733, full=False); k = h.k; J = h.J; up = h.up; M = h.M; sk = h.sk; lc.sink(h, .018); h.old = 1.; bust(h, 'nesta', FACE, 'b98b74', HAIR_, .30, lc.SCARF, 1)
    if os.environ.get('DAU'): xuong.them(h); m = Mover(h, 0., {}); C = xuong.Clips(sk); xuong.thu(C, m); finish(h, 'nesta_dau', C); return
    h.trousers(col='5e5646', low=.10, grow=.003, amp=.3, loose=0., tris=3000); h.boots(.15, SHOE, straps=0, grow=.005)
    # ---- váy lót lanh, váy len nâu, tạp dề vá
    a = np.linspace(PI, PI + TAU, 121); r0, _ = h.ring(h.trunk, up(1.01), 96, lift=.018); an = np.arctan2(r0[:, 0], r0[:, 2]) % TAU; o_ = np.argsort(an); R0 = np.interp(a % TAU, np.r_[an[o_] - TAU, an[o_], an[o_] + TAU], np.tile(np.hypot(r0[o_, 0], r0[o_, 2]), 3))

    def pleats(y1, n, flare, amp, lift, seed, Q0=a, rows=34, y0=up(1.02)):
        T, Q = np.meshgrid(np.linspace(0, 1, rows), Q0, indexing='ij'); ph = np.random.default_rng(seed).random(4) * TAU; f = np.sin(Q * n + ph[0] + .7 * np.sin(Q * 2 + ph[1])) + .30 * np.sin(Q * (n * 2 + 1) + ph[2]); r_ = np.interp(Q0 % TAU, np.sort(a % TAU), R0[np.argsort(a % TAU)]); R = r_[None] + lift + flare * T ** .8 + amp * f * smooth(0, .5, T) * (.35 + .65 * T); return np.stack([np.sin(Q) * R, y0 + (y1 - y0) * T, np.cos(Q) * R * .95], -1)
    g1 = pleats(up(.16), 11, .165, .036, .003, 3); g2 = pleats(up(.215), 9, .185, .040, .016, 5); aq = np.linspace(-.92, .92, 41); g3 = pleats(up(.40), 7, .215, .018, .034, 8, aq, 28); p1 = np.zeros(g1.shape[:2]); p1[0] = 1; p1[1] = .6; p3 = np.zeros(g3.shape[:2]); p3[0] = 1; p3[1] = .7
    pt = np.linspace(0, 1, 14); q = circ(48); pr = np.interp(pt, [0, .25, 1], [.118, .178, .250]) * k; py = up(.97) + (.12 - up(.97)) * pt; pv = np.stack([np.sin(q)[None] * pr[:, None], np.repeat(py[:, None], 48, 1), np.cos(q)[None] * pr[:, None] * .92], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(13), np.arange(48), indexing='ij'); n0 = (i * 48 + j).ravel(); n1 = (i * 48 + (j + 1) % 48).ravel(); pf = np.concatenate([np.stack([n0, n0 + 48, n1], 1), np.stack([n1, n0 + 48, n1 + 48], 1)]); tp = h.trunk.part(2500)
    S1, S2, S3 = drape('nesta', [dict(g=g1, pin=p1, closed=True, frames=50, bend=.6), dict(g=g2, pin=p1, closed=True, frames=55, bend=.7), dict(g=g3, pin=p3, frames=50, bend=.4)], (np.concatenate([tp.v, pv]), np.concatenate([tp.f, pf + len(tp.v)])))
    for S, y1 in ((S1, up(.155) + .006 * np.sin(a * 5)), (S2, up(.215) + .010 * np.sin(a * 4 + 1)), (S3, up(.42) + .008 * np.sin(aq * 6))): e = (up(1.02) - y1) / (up(1.02) - S[-1, :, 1]); S[..., 1] = up(1.02) - (up(1.02) - S[..., 1]) * e

    def cloth(S, thick, c0, c1, y0, fr=None):
        out = S - S.mean(1, keepdims=True) * [1, 0, 1]; out[..., 1] = 0; out = unit(out); p = sheet(S, thick, out, (1., 1.6), stuff=CLOTH); n = S.shape[0] * S.shape[1]; r = np.ones(len(p.v)); r[:2 * n] = np.tile(np.repeat(np.linspace(0, 1, S.shape[0]), S.shape[1]), 2); p.col = mix(hexc(c0), hexc(c1), smooth(.35, 1, r)[:, None]) * (.86 + .24 * fbm(p.v, 11)[:, None]); h.hang(p, None, 1., y0)
        if fr: q = lc.fray(S[-1], A(0, -1, 0), .009, .0009, fr, 4, .0036); h.hang(q, None, 1., y0)
        return out
    cloth(S1, .004, UNDER, '6f664f', up(1.02), UNDER); cloth(S2, .006, WOOL, '3b332b', up(1.02), WOOL); O3 = cloth(S3, .004, APRON, '7f7560', up(1.02), APRON); n3 = unit(np.cross(np.gradient(S3, axis=0), np.gradient(S3, axis=1))); n3 *= np.sign((n3 * O3).sum())
    for r_, c_, w, t_, col in ((.62, .30, .13, .12, PATCH), (.80, .72, .10, .10, '5c6668')):      # hai miếng vá khâu tay
        at = lambda u, v, l: np.stack([ndimage.map_coordinates((S3 + n3 * l)[..., i], [np.asarray(u) * 27, np.asarray(v) * 40], order=1) for i in range(3)], -1); U, V = np.meshgrid(np.linspace(r_ - t_, r_ + t_, 8), np.linspace(c_ - w, c_ + w, 9), indexing='ij'); h.hang(sheet(at(U, V, .0045), .0020, at(U, V, 1.) - at(U, V, 0), stuff=CLOTH, col=hexc(col)), None, 1., up(1.02)); st = []
        for s in np.linspace(-.9, .9, 9):
            for u0, v0, u1, v1 in ((r_ - t_ * .82, c_ + s * w, r_ - t_ * 1.10, c_ + s * w), (r_ + t_ * .82, c_ + s * w, r_ + t_ * 1.10, c_ + s * w), (r_ + s * t_, c_ - w * .85, r_ + s * t_, c_ - w * 1.12), (r_ + s * t_, c_ + w * .85, r_ + s * t_, c_ + w * 1.12)): st.append(tube(at([u0, (u0 + u1) / 2, u1], [v0, (v0 + v1) / 2, v1], .0070), .0013, 4, stuff=CLOTH, col=hexc('3f3527')))
        h.hang(join(st), None, 1., up(1.02))
    # ---- thắt lưng chão, túi thuốc, bó lưới
    for y, l_ in ((1.030, .022), (1.014, .025), (.998, .027)): b, p, n = h.band(h.vestclay, up(y), .0085, .0085, BELT, ['hips', 'spine'], lift=l_, stuff=CLOTH)
    f = int(np.argmax(p[:, 2] + .35 * p[:, 0])); o = p[f] + n[f] * .008; M.add(orb(o + A(0, .012, 0), .016, 10, stuff=CLOTH, col=hexc(BELT)), 'hips', soft=0)
    for i_, L_ in enumerate((.20, .15)): nm = dangle(h, 'chao%d' % i_, 'hips', o, (.01 - .02 * i_, -L_, .02), 1., .4, .6); put(h, [tube(curve([(0, .01, 0), (.012 - .024 * i_, -L_ * .4, .010), (.010 - .02 * i_, -L_, .012)], 12), .0052, 6, stuff=CLOTH, col=hexc(BELT)), orb((.010 - .02 * i_, -L_, .012), .008, 8, stuff=CLOTH, col=hexc(BELT))], nm, None, o)
    f = int(np.argmax(p[:, 0] * .93 + p[:, 2] * .36)); o = p[f] + n[f] * .030 - A(0, .055, 0); nm = dangle(h, 'luoi', 'hips', o + A(0, .06, 0), (.01, -.16, 0), 1.6, .5, .5); put(h, bundle(1.), nm, rot((0, 1, 0), 1.2), o)
    f = int(np.argmax(-p[:, 0] * .80 + p[:, 2] * .60)); o = p[f] + n[f] * .030 - A(0, .060, 0); c = Clay(A(-.07, -.10, -.06), A(.07, .06, .06), .004); c.ball((0, -.030, 0), (.042, .046, .028), 0); c.cone((0, .000, 0), (0, .034, 0), .020, .014, .02); c.ball((0, .036, 0), (.024, .008, .016), .006); c.bend(lambda v: .0020 * np.sin(np.arctan2(v[:, 0], v[:, 2]) * 9) * smooth(-.03, .02, v[:, 1]), .004); nm = dangle(h, 'tui', 'hips', o + A(0, .05, 0), (0, -.09, 0), 2., .5, .4); X = frame(n[f] * [1, 0, 1]); sp = [tube(curve([(.004 * i - .012, .034, 0), (.007 * i - .020, .060, .004), (.013 * i - .036, .082 + .006 * (i % 2), .006)], 8), np.linspace(.0016, .0009, 8), 5, stuff=CLOTH, col=hexc('5f6a42')) for i in range(6)] + [orb((.013 * i - .036, .084 + .006 * (i % 2), .006), .0050, 7, stuff=CLOTH, col=hexc('8a7fa0' if i % 2 else 'b0a878')) for i in range(6)]
    put(h, [c.part(900, stuff=LEATHER, col=hexc('6a4c34')), tube(np.stack([np.sin(circ(16)) * .018, 0 * circ(16) + .022, np.cos(circ(16)) * .015], 1), .0026, 6, closed=True, stuff=CLOTH, col=hexc(BELT))] + sp, nm, X if np.linalg.det(X) > 0 else None, o)
    # ---- tay
    cuffroll(h, .14, .0520, lc.LINEN, .012, .028); forearms(h, h.tone, n=900, r=(.0375, .0270)); q = last(h)[0]; c = q.v * A(1, 1, 1); c[:, 0] = np.abs(c[:, 0]); q.f = q.f[(((c - J['fore']) @ h.d2) > .08 * np.linalg.norm(J['hand'] - J['fore']))[q.f].all(1)]; h.hands(skin='%02x%02x%02x' % tuple(int(q * 255) for q in h.tone * .97), tris=3400); cuffroll(h, .90, .0305, BELT, .0028, .0034, bump=0.)
    for q in last(h, 6):      # đốm đồi mồi và gân tay
        if q.stuff[0] == SKIN: d = noise(q.v, 95); q.col *= (1 - .22 * smooth(.66, .78, d))[:, None] * mix(A(1, 1, 1), A(.90, .90, .96), smooth(.60, .74, noise(q.v * [1, .5, 1], 60))[:, None])
    M.add(shuttle().map(rot((0, 0, 1), 0.) @ rot((1, 0, 0), PI / 2), sk.at('itemR') + A(0, 0, .020)), 'itemR', soft=0)

    m = Mover(h, .20, dict(hipr=.030, shift=.018, tilt=.03, nod=-.03, feet=((.0, .03), (.0, -.03)))); xuong.them(h); fc, wv = xuong.face, wave
    def noi(p, t): fc(p, smile=.30 + .15 * wv(t, 1), up=.40 * max(0, wv(t, 2, .1)) ** 2, squint=.20); xuong.lips(p, t, 9, .9, 5.)
    def lam(p, t): fc(p, smile=.18, squint=.55, frown=.18, tension=.35, m=.15)
    def cham_(p, t): s_ = pulse(t, .05, .20, .60, .75); fc(p, worry=.55 * s_ + .1, squint=.2, smile=.45 * (1 - s_), up=.1 * s_); xuong.lips(p, t, 10, .8, 3.)
    C = xuong.Clips(sk, {'idle': lambda p, t: fc(p, smile=.26 + .10 * wv(t, 1), squint=.15, up=.10 * max(0, wv(t, 2, .3))), 'talk': noi, 'walk': lambda p, t: fc(p, smile=.12, squint=.2, tension=.2), 'work': lam, 'cham': cham_})

    def right(p, goal, el=(-.7, -.4, -.8), up_=(0, .35, .95)): m.grip(p, 'R', goal, up_, (1, 0, 0), elbow=el, curl=1.15); p.ngon = {'R': [-.35, -.05, .10, .15]}

    def arms(p, t, mode):
        b = .004 * wave(t, 1)
        if mode in ('walk', 'run'): m.swing(p, t, 0.); m.curl(p, 'R', 1.15); return
        if mode == 'talk': w = wave(t, 2, .1) * .5 + .5; m.hand(p, 'L', (.20 + .05 * wave(t, 1), 1.03 + .15 * w, .27 + .03 * wave(t, 3)), (.8, -.7, -.6), along=(.30, .30 + .3 * wave(t, 2, .2), .8), palm=(-.35, .85, .1), curl=.30); right(p, (-.13, 1.00 + .02 * wave(t, 2, .3), .20)); return
        m.hand(p, 'L', (.055, 1.015 + b, .225), (1., -.4, -.4), along=(-.85, -.05, .45), palm=(-.10, -.35, -.9), curl=.45); right(p, (-.045, 1.020 + b, .235), up_=(.55, .60, .55))
    common(m, C, arms, None, dict(stride=.38, lift=.055, sway=.034, width=-.005, bob=.014), None, wspeed=.78, secs=5.2)

    def va(t):
        """Vá lưới: tay trái căng mắt lưới trước bụng, tay phải luồn ghim qua, kéo chỉ lên, siết nút; bốn mắt một vòng."""
        x = t * 4; u = x % 1.; b = wave(t, 2); p = m.pose(); th = pulse(u, .05, .25, .35, .50); pl = pulse(u, .42, .62, .72, .95); m.trunk(p, .10 + .012 * b, -.04 * pl, .01, (.010, -.012, 0), 0, 0, .02, (.20 + .02 * wave(t, 4), .05 - .08 * pl, .03)); m.leg(p, 'L', .01, .04, yaw=.22); m.leg(p, 'R', .01, -.03, yaw=.30)
        m.hand(p, 'L', (.095, 1.085 + .008 * pl, .285 + .006 * th), (.9, -.5, -.5), along=(-.62, .30, .72), palm=(-.25, .55, -.80), curl=.50 + .15 * pl); right(p, (-.045 + .055 * th - .075 * pl, 1.090 - .020 * th + .125 * pl, .300 + .020 * th - .02 * pl), up_=(.80 - .5 * pl, .35 + .5 * pl, .45)); p.ngon['L'] = [.25 * pl, .15 * np.sin(TAU * u), .1 * pl, -.15 + .2 * th]; return m.skirts(p)
    C.bake('work', va, 7.2)

    def cham(t):
        """Quỳ bên người ốm: áp mu tay lên trán, chờ, gật đầu, vuốt nhẹ."""
        f_ = pulse(t, .06, .20, .62, .76); st = pulse(t, .66, .76, .90, .98); b = wave(t, 2); p = m.pose(); m.trunk(p, .40 + .010 * b + .06 * f_, .03 * wave(t, 1), 0, (0, -.440, .27), .08, 0, .010 * b, (.02 + .10 * f_ + .05 * np.sin(TAU * t * 5) * pulse(t, .60, .64, .74, .78), .05 * wave(t, 1), .08 * f_)); m.leg(p, 'L', .02, -.02, 0, 1.15, .2); m.leg(p, 'R', .03, -.05, 0, 1.15, .3)
        m.hand(p, 'L', mix(A(.17, .56, .36), A(.09 + .03 * st, .40, .66), max(f_, st)), (.9, -.2, -.6), along=(-.25, -.45, .85), palm=(-.10, -.85, -.42), curl=.22); right(p, (-.15, .56 + .004 * b, .34), up_=(.2, .3, .93)); return m.skirts(p)
    C.bake('cham', cham, 6.0); import ngoi; ngoi.nesta_clips(m, C, dict(yen=lambda p, t: fc(p, smile=.22 + .1 * wv(t, 1), squint=.18), lau=lambda p, t: fc(p, smile=.10, squint=.40 + .15 * pulse(t, .62, .72, .86, .97), frown=.10, worry=.25 * pulse(t, .62, .72, .86, .97)))); sk.meta['tall'] = 1.54; finish(h, 'nesta', C)


if __name__ == '__main__': nesta()
