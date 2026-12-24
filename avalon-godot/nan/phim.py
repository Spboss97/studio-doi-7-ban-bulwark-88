"""Động tác cho phim mở đầu. Phim 3: Cai nằm ngửa trên cát, tay không buông thương; Mari quỳ bên trái, đếm, lay vai, che miệng, gọi bà, rồi đỡ lưng anh ngồi dậy.
Khung chung như nan/diu.py: gốc của Cai ở (0, 0, 0) nhìn về +z (anh nằm đầu quay về -z). Gốc của Mari trong khung ấy: meta.phim_mari = [x, y, z, góc quay quanh trục đứng].
Cai : phim_nam (lặp) > phim_mo_mat > phim_tinh (lặp) > phim_ngoi_day > phim_ngoi (lặp)
Mari: phim_quy (lặp), phim_goi, phim_che_mieng, phim_goi_ba; phim_do_day cùng độ dài với phim_ngoi_day > phim_do (lặp, cùng nhịp phim_ngoi)
Phim 1 và 2, một mình Cai: phim_dung_len (quỳ một gối rồi đứng), phim_ghi (ghì mũi thương bị giữ, lặp), phim_vang (bị hất văng)."""
from moves import *
import diu
from guc import mix

AT = A(.60, 0, -1.02); YAW = -PI / 2 - .06
NAM, MO, TINH, DAY, NGOI = 4.4, 6.0, 4.0, 4.6, 4.0      # giây
HZ = -.60; ON = .118      # hông: chỗ đặt, cao trên mặt đất
HOLD = A(-.385, .046, -.76)      # nắm tay phải quanh cán thương, nằm trên cát, không rời suốt cảnh
SPEAR = unit(A(-.10, .012, -1.))


# hông gập, xoay, nghiêng | lưng gập, xoay, nghiêng | đầu gập, xoay, nghiêng | đùi trái nhấc, dạng | đùi phải nhấc, dạng
FLAT = A(-1.52, 0, 0, .02, 0, 0, .06, .10, .10, .05, .15, .16, .13)
AWAKE = A(-1.52, 0, 0, .03, .02, 0, .16, .62, .06, .05, .15, .18, .13)
SEATED = A(-.34, .06, -.07, .60, -.02, -.05, .06, .42, .05, .13, .17, .62, .10)


def lids(p, shut):
    """0 mở, 1 nhắm. Mi dưới treo vào mi trên nên phải trả lại chỗ cho nó."""
    sk = p.sk
    for S in 'LR':
        n, b = 'lid' + S, 'lid_B_' + S
        if not sk.has(n): continue
        R = eul(.62 * shut, 0, 0); p.R[n] = R
        if sk.has(b):
            d = np.zeros(3); q = b
            while q != n: d = d + sk.off(q); q = sk.names[sk.parent[sk.i(q)]]
            p.R[b] = R.T; p.t[b] = R.T @ d - d


def lie(m, v):
    """Thân Cai trên cát, từ nằm ngửa tới ngồi, cùng một chỗ đặt hông."""
    k = m.k; p = m.pose(); p.move('hips', 0, -m.J['hips'][1] + ON * k, HZ * k); p.turn('hips', v[0], v[1], v[2]); p.turn('spine', v[3] * .5, v[4] * .5, v[5] * .5); p.turn('chest', v[3] * .5, v[4] * .5, v[5] * .5); p.turn('neck', v[6] * .5, v[7] * .45, v[8] * .4); p.turn('head', v[6] * .5, v[7] * .55, v[8] * .6)
    for S, g, up, out in (('L', 1, v[9], v[10]), ('R', -1, v[11], v[12])):
        h = p.glob('thigh' + S)[1]; lt, ls = np.linalg.norm(m.sk.off('shin' + S)), np.linalg.norm(m.sk.off('foot' + S)); d = A(g * np.sin(out), 0, np.cos(out)); a = up; kn = h + (d * np.cos(a) + A(0, np.sin(a), 0)) * lt; hy = .082 * k; s = np.clip((kn[1] - hy) / ls, -1, 1); an = kn + (d * np.sqrt(1 - s * s) - A(0, s, 0)) * ls
        flat = smooth(.35, .62, a); toe = unit(A(g * .55, 1, .12) * (1 - flat) + (d + A(0, .12, 0)) * flat); sole = unit(A(0, 0, 1) * (1 - flat) + A(0, -1, 0) * flat)      # nằm: mũi chân ngửa, ngả ra ngoài; co gối: bàn chân đặt xuống
        F = aim((0, 0, 1), (0, -1, 0), toe, unit(sole - toe * (sole @ toe))); p.limb('thigh' + S, 'shin' + S, 'foot' + S, an, A(g * .25, 1, 0), (0, 0, 1), F)
    return p


def laid(d, y, f):
    """Hướng d gặp mặt đất: dốc lại còn y, phần ngang dư ra ngả dần về phía f. Vừa chạm đất thì vẫn là d, nên vải không giật."""
    h = np.sqrt(1 - y * y); a = A(d[0], 0, d[2]); q = a @ f; e = max(-q + np.sqrt(max(q * q - a @ a + h * h, 0)), 0); a = a + f * e; return unit(a) * h + A(0, y, 0)


def cloak(m, p, way=1.):
    """Áo choàng ở dưới lưng anh: theo lưng xuống tới mặt cát rồi trải về phía chân, vì anh nằm và ngồi lên nó. Không để nó tự đung đưa, vì giữa lưng và cát không có chỗ (meta.nam). way: 1 trải về phía chân, -1 trải ra sau lưng (anh ngồi rồi đứng dậy)."""
    k = m.k; sk = m.sk; G = p.glob('chest')[0]; c = 0
    while sk.has('cape%d_1' % c):
        n = [b for b in sk.names if b.startswith('cape%d_' % c)]; side = 1 - c; tip = next((q['tip'] for q in sk.springs if q['root'] == n[0]), None)
        for i, b in enumerate(n):
            off = sk.off(n[i + 1]) if i + 1 < len(n) else A(*(tip if tip is not None else (0, -.2 * k, 0))); L = np.linalg.norm(off); H, o = p.glob(b); Rp = p.up(b)[0]; sp = .10 if side else 0.; d = unit(G @ A(sp, -1, -.05)); low = .014 * k
            if way < 0: hb = p.glob('hips')[1][2] - .15 * k; v = smooth(hb + .12 * k, hb - .06 * k, o[2]); d = unit(d * (1 - v) + A(sp * .5, -1, -.10) * v)      # qua khỏi hông thì buông thẳng xuống
            f = unit(A(sp * 1.6, 0, way)); w = smooth(.46, .20, o[1] / k); d =  unit(d * (1 - w) + unit(f * .55 + A(0, -1, 0)) * w)      # gần đất thì gập dần về phía anh ngồi lên
            if o[1] + L * d[1] < low: y = np.clip((low - o[1]) / L, -.98, .98); d = laid(d, y, f)
            Q = aim_(G @ unit(off), d) @ G; flat = smooth(.35, .05, o[1] / k) * min(i / 2, 1.) * side; p.face(b, rot(d, -1.75 * flat * (way > 0)) @ Q)      # hai mép ngả ra cho nằm phẳng; mép phải thu vào trong, tránh bàn tay nắm thương
        c += 1
    for q in sk.springs:      # khăn: theo lưng, buông xuống, chạm cát thì nằm lại
        if q.get('kind') != 'scarf': continue
        b = q['root']; e = 0
        while True:
            nx = [x for i, x in enumerate(sk.names) if sk.parent[i] == sk.i(b)]; off = sk.off(nx[0]) if nx and b != q['end'] else A(*q['tip']); L = np.linalg.norm(off); H, o = p.glob(b); d = unit(G @ A(0, -1, -.12) + A(0, -.35, 0)); low = .02 * k
            if o[1] + L * d[1] < low: y = np.clip((low - o[1]) / L, -.98, .98); f = unit(A(G[0, 1] * -1, 0, 1) * A(1, 0, .4) + A(.25, 0, 0)); d = laid(d, y, f)
            p.face(b, aim_(G @ unit(off), d) @ G)
            if b == q['end'] or not nx: break
            b = nx[0]
    return p


def right(m, p):
    """Tay phải nắm cán thương nằm trên cát: khuỷu ngả ra ngoài gần mặt cát, cẳng tay chếch xuống, nên nắm tay không lật khi thân anh ngồi dậy."""
    k = m.k; mi = A(-1, 1, 1); d2 = m.H.d2 * mi; bb = unit(A(.766, .643, 0)); zt = np.cross(bb, m.H.d2); zt = unit(zt if zt[2] > 0 else -zt) * mi; off = m.sk.off('itemR'); w = HOLD * k + A(-.02, .09, -.02) * k; u = SPEAR; m.shoulder(p, 'R', w)
    for _ in range(5): p.limb('armR', 'foreR', 'handR', w, A(-1., .30, .12), (0, 0, -1)); fd = p.glob('foreR')[0] @ d2; n = unit(fd - u * (fd @ u)); b = np.arccos(np.clip(n @ unit(fd), -1, 1)); H = rot(unit(np.cross(n, fd)), .42 * np.tanh(b / .42)) @ aim(zt, d2, u, n); w = HOLD * k - H @ off
    p.face('handR', H); q = H.T @ u; q = q * (1 if q @ zt > 0 else -1); p.hold['R'] = float((q @ d2) / max(q @ zt, .5)); m.curl(p, 'R', 1.25); set_down(p, 'R', aim((0, 0, 1), (0, -1, 0), SPEAR, unit(A(0, 1, 0) - SPEAR * SPEAR[1])), HOLD * k)


def belly(m, p, w=1., press=0.):      # bàn tay trái: đặt trên bụng (0) hoặc ghì sườn phải (1)
    G, o = p.glob('spine'); k = m.k; at = o + G @ ((A(.045, .055, .150) * (1 - press) + A(-.045, .075, .135) * press) * k); m.hand(p, 'L', at / k, G @ A(1., -.3, -.1), along=unit(G @ A(-.92, .22 - .1 * press, .10)), palm=unit(G @ A(-.05, -.05, -1.)), curl=.34 + .25 * press)


def cai_at(m, name, t):
    """Thế của Cai ở phần t của động tác, chưa kể váy áo và nét mặt. Mari cũng gọi hàm này để biết vai và lưng anh ở đâu."""
    b = wave(t)
    if name in ('phim_nam', 'phim_quy'): v = FLAT + A(0, 0, 0, .045 * b, 0, 0, -.030 * b, .020 * b, 0, 0, 0, 0, 0); pr = 0.
    elif name == 'phim_mo_mat':
        x = t * MO; w = smooth(3.1, 4.3, x); g = pulse(x, .7, 1.3, 1.5, 2.3); v = FLAT * (1 - w) + AWAKE * w + A(0, 0, 0, .045 * wave(x / 4.4) * (1 - w) + .06 * g, 0, 0, -.05 * g + .05 * pulse(x, 2.3, 2.7, 3.0, 3.6), -.10 * pulse(x, 1.7, 2.1, 2.7, 3.3), 0, 0, 0, .10 * pulse(x, 2.8, 3.4, 4.0, 4.8), 0); pr = .3 * g
    elif name == 'phim_tinh': v = AWAKE + A(0, 0, 0, .055 * b, 0, 0, -.035 * b, .04 * wave(t, 1, .2), 0, 0, 0, 0, 0); pr = 0.
    elif name == 'phim_ngoi_day':
        x = t * DAY; T = [0, .45, .95, 1.25, 1.65, 2.05, 2.75, 3.35, 3.95, DAY]
        half = A(-1.18, .05, .02, .34, .04, -.03, .42, .10, 0, .05, .15, .34, .12); fell = A(-1.32, .02, .0, .12, 0, 0, -.06, .20, .10, .05, .15, .42, .12)
        up = A(-.72, .12, .06, .66, .10, -.05, .34, 0, 0, .10, .16, .66, .10); low = SEATED + A(.10, 0, 0, .14, 0, 0, .22, -.30, 0, 0, 0, 0, 0)
        K = [AWAKE, AWAKE + A(0, 0, 0, .10, 0, 0, .42, -.45, -.05, 0, 0, .05, 0), half, half + A(-.03, 0, 0, 0, 0, 0, .06, 0, 0, 0, 0, .03, 0), fell, fell + A(-.02, 0, 0, .05, 0, 0, .10, -.05, -.05, 0, 0, .10, 0), up, low, low + A(-.02, 0, 0, .02, 0, 0, .03, 0, 0, 0, 0, 0, 0), SEATED]
        v = np.array(kf(x, T, K)); pr = smooth(.2, .8, x)
    elif name == 'phim_ngoi': v = SEATED + A(.012 * b, 0, 0, .060 * b, 0, 0, -.045 * b, .04 * wave(t, 1, .3), 0, 0, 0, 0, 0); pr = 1.
    p = lie(m, v); belly(m, p, press=pr); return p


def cai_clips(m, C, spear):
    k = m.k; sh = m.skirts; m.sk.meta['phim_mari'] = [float(AT[0]), 0., float(AT[2]), float(YAW)]
    def full(name, secs, loop, sat, hurt, shut, jaw=None):
        def f(t):
            p = cai_at(m, name, t); right(m, p); s = sat(t); p = cloak(m, sh(p, sat=s, floor=True)); diu.pain(p, t, hurt(t)); lids(p, float(np.clip(shut(t), 0, 1)))
            if jaw and m.sk.has('jaw'): p.turn('jaw', jaw(t), 0, 0)
            if name == 'phim_mo_mat':      # ngón tay giật nhẹ, rồi bàn tay phải siết lấy cán thương
                x = t * MO; j = pulse(x, 1.35, 1.45, 1.5, 1.7) + .7 * pulse(x, 1.8, 1.88, 1.95, 2.2); m.curl(p, 'L', .34 + .35 * j)
            return p
        C.bake(name, f, secs, loop)
    full('phim_nam', NAM, True, lambda t: 1., lambda t: .10, lambda t: 1.)
    ey = lambda x: kf(x, [0, 1.75, 1.95, 2.15, 2.45, 2.75, 3.0, 3.15, 3.5, 4.4, 4.5, 4.62, 6], [[1.], [1.], [.72], [1.], [.66], [.50], [.95], [.60], [.38], [.22], [1.], [.20], [.10]])[0]
    full('phim_mo_mat', MO, False, lambda t: 1., lambda t: .10 + .75 * pulse(t * MO, 2.0, 2.6, 3.6, 4.6) + .25 * smooth(4., 5., t * MO), lambda t: ey(t * MO), lambda t: .05 + .10 * pulse(t * MO, .7, 1.2, 1.5, 2.2) + .05 * smooth(3., 5., t * MO))
    wink = lambda t, *at: max(pulse(t, a, a + .018, a + .024, a + .055) for a in at)
    full('phim_tinh', TINH, True, lambda t: 1., lambda t: .35, lambda t: .10 + .9 * wink(t, .35, .80))
    full('phim_ngoi_day', DAY, False, lambda t: 1., lambda t: .35 + .75 * pulse(t * DAY, .3, .8, 1.5, 1.9) + .75 * pulse(t * DAY, 2.0, 2.5, 3.3, 4.2), lambda t: .10 + .85 * pulse(t * DAY, .7, .95, 1.6, 1.95) + .75 * pulse(t * DAY, 2.1, 2.5, 3.2, 3.8), lambda t: .05 + .14 * pulse(t * DAY, .5, .9, 1.3, 1.9) + .12 * pulse(t * DAY, 3.0, 3.4, 3.8, 4.5))
    full('phim_ngoi', NGOI, True, lambda t: 1., lambda t: .35 + .15 * wave(t), lambda t: .12 + .85 * wink(t, .22, .70), lambda t: .05 + .03 * wave(t))
    m.sk.meta['nam'] = [n for n in m.sk.meta.get('nam', []) if n[:5] != 'phim_'] + ['phim_nam', 'phim_mo_mat', 'phim_tinh', 'phim_ngoi_day', 'phim_ngoi']
    alone(m, C, spear)


def alone(m, C, spear):
    """Phim 1 và 2."""
    k = m.k; sh = m.skirts; U = A(-.02, 1, .035); FR = (0, 0, 1)
    def body(v): p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], 0, 0, (v[7], v[8], 0)); m.leg(p, 'L', v[9], v[10], v[11], v[12], .2); m.leg(p, 'R', v[13], v[14], v[15], v[16], .3); return p
    STAND = A(.0, -.05, 0, .0, -.012, 0, 0, .05, .05, .0, .06, 0, 0, .02, -.06, 0, 0)
    KNEEL = A(.34, .05, 0, 0, -.425, .235, .10, .42, 0, .05, .50, 0, 0, .02, -.09, 0, 1.15)
    def rise(t):
        """Quỳ một gối, trán gần cán thương. Ngẩng lên, dồn sức, đứng thẳng dậy."""
        x = t * 3.4; v = np.array(kf(x, [0, .7, 1.2, 1.75, 2.35, 2.8, 3.4], [KNEEL, KNEEL + A(-.05, 0, 0, 0, 0, 0, 0, -.50, 0, *[0] * 8), KNEEL + A(.14, 0, 0, 0, .02, .05, .05, -.40, 0, *[0] * 8), A(.34, .02, 0, 0, -.22, .30, .10, -.26, 0, .05, .50, 0, 0, .02, -.09, 0, .75), A(.10, -.02, 0, 0, -.05, .26, .03, -.02, .02, .03, .40, 0, 0, .02, -.09, 0, .55), A(.0, -.05, 0, 0, -.012, .16, 0, .0, .05, .02, .30, 0, 0, .02, .10, .05 * 0, .15), A(.0, -.05, 0, .0, -.012, .12, 0, .02, .05, .02, .22, 0, 0, .02, .02, 0, 0)])); h = kf(x, [0, 1.2, 1.75, 2.35, 3.4], [[1.00], [1.00], [1.06], [1.20], [1.22]])[0]; p = body(v); g = A(-.29, h, .60); m.grip(p, 'R', g, U, FR, elbow=(-.8, -.4, -.4)); G, o = p.glob('itemR'); set_down(p, 'R', aim((0, 0, 1), (0, -1, 0), unit(U), unit(A(*FR) - unit(U) * unit(U)[2])), A(-.29, 1.14, .60) * k)
        q = p.glob('shinL')[1] / k; w = 1 - smooth(1.75, 2.6, x); hang = p.glob('armL')[1] / k + A(.115, -.46, .06); at = (q + A(.02, .105, .0)) * w + hang * (1 - w); m.hand(p, 'L', at, (.9, -.1, -.6), along=unit(A(-.25, -.25, .9) * w + A(.05, -1, .15) * (1 - w)), palm=unit(A(0, -1, -.1) * w + A(-1, 0, 0) * (1 - w)), curl=.5); return sh(p)
    C.bake('phim_dung_len', rise, 3.4, False)
    TH = unit(A(.10, .10, 1.))
    def push(t):
        """Mũi thương bị bắt chặt trước mặt: hai tay ghì cán, chân sau đạp đất, cả người run lên."""
        b = wave(t); j = .5 * wave(t, 7) + .5 * wave(t, 11, .3); p = body(A(.50 + .02 * b, -.42, 0, 0, -.20 - .012 * b, .16 + .012 * b, .10, -.38, .30, .06, .42, 0, 0, .06, -.46, 0, .55)); g = A(-.02, 1.02, .38) + TH * (.010 * b) + A(.0015, .002, 0) * j; m.grip(p, 'L', g + TH * .34, TH, (0, 1, 0), elbow=(.8, -.7, -.2), own=False); m.grip(p, 'R', g - TH * .16, TH, (0, 1, 0), elbow=(-.9, .2, -.7)); diu.pain(p, t, .7); return sh(p)
    C.bake('phim_ghi', push, 2.0)
    def flung(t):
        """Đòn trúng ngực: gập người, chân rời đất, bay ngửa ra sau, tay trái với lên, tay phải vẫn nắm thương. Gốc đứng yên, cảnh phim tự dời gốc theo đường bay."""
        x = t * 2.6; w = smooth(.06, .34, x); v = np.array(kf(x, [0, .10, .34, .80, 1.6, 2.6], [[0, 0, .10, .0, .0, 0, .1, .1, 0], [.05, 0, .62, .15, .35, .25, .30, .35, .55], [-.55, .06, .75, .05, .95, .60, .70, .75, .60], [-1.05, .14, .25, -.25, .65, .95, .35, .60, .25], [-1.45, .22, -.10, -.45, .42, .80, .22, .45, -.05], [-1.95, .34, -.18, -.55, .30, .72, .15, .40, -.10]])); f = wave(x / .9) * smooth(.5, 1., x)
        p = m.pose(); p.move('hips', 0, (.10 * smooth(.05, .5, x) - .012 * (1 - w)) * k, -.10 * w * k); p.turn('hips', v[0], v[1], .10 * f); p.turn('spine', v[2] * .5, 0, .04 * f); p.turn('chest', v[2] * .5, .05 * f, .04 * f); p.turn('neck', v[3] * .5 + .1 * v[2]); p.turn('head', v[3] * .5, .06 * f)
        for S, g, a, b in (('L', 1, v[4], v[5]), ('R', -1, v[6], v[7])): p.turn('thigh' + S, -a + .10 * f * g, 0, g * .12); p.turn('shin' + S, b + .10 * f * g); p.turn('foot' + S, .5 * w)
        G, o = p.glob('chest'); lift = smooth(.30, .95, x); s0 = p.glob('armR')[1]; D = G @ unit(A(-.55 * lift - .25, -1 + .95 * lift, .30 + .35 * lift)); u = unit(G @ unit(A(-.10 + .45 * lift, 1, .15 + .25 * lift))); m.grip(p, 'R', (s0 + D * .50 * k) / k, u, G @ A(0, 0, 1.), elbow=G @ A(-.9, -.3, -.5))
        s1 = p.glob('armL')[1]; D = G @ unit(A(.35, -1 + 1.15 * lift + .10 * f, .25 + .85 * lift)); al = unit(D + G @ A(0, .2, 0) * lift); m.hand(p, 'L', (s1 + D * (.44 + .06 * lift) * k) / k, G @ A(.8, -.5, -.3), along=al, palm=unit(np.cross(al, G @ A(1., 0, 0))) * -1, curl=.45 - .25 * lift); diu.pain(p, t, .3 + .7 * w); p = sh(p, extra=0.); return p
    C.bake('phim_vang', flung, 2.6, False)


# ---------------------------------------------------------------- Mari
def to_her(q): return eul(0, -YAW, 0) @ (np.asarray(q, float) - AT)      # một điểm (hoặc hướng) trong khung của Cai, nhìn từ khung của cô
def dir_her(d): return eul(0, -YAW, 0) @ np.asarray(d, float)


def kneel(m, bend, y=.0, z=0., turn=0., lean=0., head=(0, 0, 0), t=0.):
    """Quỳ hai gối trên cát. y: nhổm khỏi gót chừng nào."""
    k = m.k; hy = m.J['hips'][1] / k; p = m.pose(); m.trunk(p, bend, turn, lean, (0, -(hy - .235) + y + .05 * (1 - smooth(.0, .12, y)), -.17 + z), .10 + .3 * y, 0, 0, head)
    for S, g in (('L', 1), ('R', -1)): m.leg(p, S, .015, -.36, .0, 1.45, yaw=.05, knee=(g * .16, .06, 1))
    return p


def mari_clips(m, C, fc):
    k = m.k; d = diu.Pair(mari=m); c = d.c; wv = wave
    lap = lambda p, S: (p.glob('shin' + S)[1] * .55 + p.glob('thigh' + S)[1] * .45 + A((1 if S == 'L' else -1) * -.03, .135, 0) * k) / k
    def seen(name, t): p = cai_at(c, name, t); return p
    def shoulder(q):      # bàn tay phải của cô trên vai trái anh
        G, o = q.glob('armL'); H, h = q.glob('chest'); at = to_her(o + H @ (A(.012, .035, .075) * c.k)); return at / k, dir_her(H @ A(-.35, .35, -.25)), dir_her(H @ A(.10, -.25, -1.))
    def chest(q): H, h = q.glob('chest'); return to_her(h + H @ (A(.085, .05, .165) * c.k)) / k, dir_her(H @ A(-.95, .25, -.05)), dir_her(H @ A(0, -.05, -1.))
    def back(q): H, h = q.glob('chest'); return to_her(h + H @ (A(.075, .075, -.170) * c.k)) / k, dir_her(H @ A(-.90, .35, .05)), dir_her(H @ A(0, 0, 1.))
    def palm(f):      # đích là lòng bàn tay chạm vào anh, còn m.hand đặt cổ tay: lùi lại dọc ngón tay
        def g(q): at, al, pl = f(q); return at - al * .075 - pl * .012, al, pl
        return g
    def upper(q): G, o = q.glob('armL'); H, h = q.glob('chest'); return to_her(o + G @ (A(.015, -.13, .055) * c.k)) / k, dir_her(H @ A(-.75, .25, .55)), dir_her(H @ A(-.35, 0, -1.))      # bắp tay trái của anh
    shoulder, chest, back, upper = palm(shoulder), palm(chest), palm(back), palm(upper)
    def blend(a, b, w, arch=A(0, .10, 0)): return a[0] * (1 - w) + b[0] * w + arch * 4 * w * (1 - w), unit(a[1] * (1 - w) + b[1] * w), unit(a[2] * (1 - w) + b[2] * w)
    def rest(p, S): g = 1 if S == 'L' else -1; return lap(p, S), unit(A(-g * .35, -.20, .9)), unit(A(-g * .1, -1, -.1))
    def put(p, S, a, curl=.28): g = 1 if S == 'L' else -1; m.hand(p, S, a[0], (g * .8, -.45, -.6), along=a[1], palm=a[2], curl=curl)
    def mouth(p, S):
        g = 1 if S == 'L' else -1; H, o = p.glob('head'); n = m.H.hk; return (o + H @ (A(g * .075, -.040, .140 + .012 * (g > 0)) * n)) / k, unit(H @ A(-g * .55, .80, .05)), unit(H @ A(-g * .15, 0, -1))
    done = lambda p: m.skirts(p, sat=1., long=2.)
    LOOK = (.20, .22, .06)      # đầu quay về mặt anh

    def quy(t):      # ngồi trên gót, cúi nhìn mặt anh, miệng đếm khẽ; mỗi số một nhịp gõ ngón trên vai
        b = wv(t); n = np.sin(PI * ((t * 4) % 1.)) ** 2; q = seen('phim_nam', t); p = kneel(m, .44 + .012 * b, z=.04, head=(LOOK[0] + .02 * n, LOOK[1], LOOK[2]), lean=.0); put(p, 'R', shoulder(q), .26 + .10 * n); put(p, 'L', rest(p, 'L')); p.turn('jaw', .10 * n); return done(p)
    def goi(t):      # "Mười. Này, anh gì ơi! Dậy đi!": chồm tới, hai tay lay vai
        x = t * 4.0; w = pulse(x, .35, .85, 3.0, 3.8); s = pulse(x, .85, 1.0, 2.5, 2.8) * np.sin(TAU * (x - .9) * 1.9); q = seen('phim_nam', 0.); p = kneel(m, .44 + .16 * w + .030 * s, y=.09 * w, z=.04 + .06 * w, head=(LOOK[0] - .06 * w, LOOK[1], LOOK[2] + .03 * s)); a = shoulder(q); push = A(0, .004, .016) * s; put(p, 'R', (a[0] + push, a[1], a[2])); b = chest(q); e = blend(rest(p, 'L'), (b[0] + push, b[1], b[2]), w); put(p, 'L', e)
        p.turn('jaw', .17 * max(0., np.sin(TAU * x * 1.55)) * pulse(x, .2, .4, 2.7, 3.0)); return done(p)
    def che(t):      # "Lạ thật": sững lại, ngả về sau, hai tay lên miệng, rồi hạ xuống ngực
        x = t * 4.2; j = pulse(x, .10, .28, .45, .95); w = pulse(x, .14, .50, 3.0, 3.9); b = wv(t, 3) * w; q = seen('phim_nam', 0.); p = kneel(m, .44 - .34 * w - .08 * j + .01 * b, y=.03 * j, z=.04 - .04 * w, head=(LOOK[0] - .12 * w, LOOK[1] - .04 * w, .05 * w)); p.turn('claviL', 0, 0, .10 * w); p.turn('claviR', 0, 0, -.10 * w)
        put(p, 'R', blend(shoulder(q), mouth(p, 'R'), w, A(0, 0, .03)), .20); put(p, 'L', blend(rest(p, 'L'), mouth(p, 'L'), w, A(0, 0, .08)), .20); p.turn('jaw', .06 * pulse(x, .1, .25, .5, .8)); return done(p)
    def ba(t):      # "Bà ơi! Anh ấy thở rồi!": tay trái vẫn trên ngực anh, ngoái lại, tay phải khum bên miệng
        x = t * 3.8; w = pulse(x, .15, .65, 2.7, 3.5); b = wv(t, 2); q = seen('phim_tinh', 0.); p = kneel(m, .44 - .16 * w, y=.12 * w, z=.04 + .08 * w, turn=-.50 * w, head=(LOOK[0] * (1 - w) - .14 * w, LOOK[1] * (1 - w) - .85 * w, .02), lean=-.03 * w); H, o = p.glob('head'); cup = ((o + H @ (A(-.095, -.055, .115) * m.H.hk)) / k, unit(H @ A(.05, .90, .35)), unit(H @ A(1., 0, .15)))
        put(p, 'R', blend(shoulder(q), cup, w, A(0, .02, .08)), .32); put(p, 'L', blend(rest(p, 'L'), chest(q), smooth(.0, .5, x) * (1 - smooth(3.2, 3.8, x)))); p.turn('jaw', .22 * (pulse(x, .70, .80, 1.1, 1.3) + pulse(x, 1.5, 1.6, 1.75, 1.9) + pulse(x, 1.95, 2.05, 2.4, 2.65))); return done(p)
    def day(name, w0):      # đỡ anh ngồi dậy: tay phải luồn sau lưng, tay trái giữ ngực
        def f(t):
            q = seen(name, t); x = t * DAY; w = smooth(1.5, 2.3, x) if w0 is None else 1.; h = smooth(.2, .7, x) if w0 is None else 1.; H, o = q.glob('chest'); o = to_her(o) / k; b = wv(t); up = smooth(2.0, 3.4, x) if w0 is None else 1.; dip = pulse(x, 1.5, 2.1, 2.5, 3.3) * (w0 is None)
            hd = to_her(q.glob('head')[1]) / k; p = kneel(m, .44 + (.12 * pulse(x, .3, .9, 2.2, 3.2) * (w0 is None) + .20 * dip) - .06 * up + .01 * b, y=.05 * h + .13 * up + .07 * dip, z=.04 + .05 * h + .17 * up + .05 * dip, turn=.10 * up, head=(.12 - .04 * up, .30 * (1 - up) - .02 * up, .04)); a = shoulder(q); put(p, 'R', blend(a, back(q), w, A(-.10, .08, -.06)), .22); put(p, 'L', blend(rest(p, 'L'), blend(chest(q), upper(q), up, A(-.02, .0, -.05)), h)); return done(p)
        return f
    M = C.mood; wide = lambda s: dict(worry=.7 * s, up=.6 * s, wide=.8 * s, o=.5 * s)
    M['phim_quy'] = lambda p, t: fc(p, worry=.45, up=.15); M['phim_goi'] = lambda p, t: fc(p, worry=.8, up=.35, tension=.3); M['phim_che_mieng'] = lambda p, t: fc(p, **wide(pulse(t * 4.2, .1, .3, 2.6, 3.8))); M['phim_goi_ba'] = lambda p, t: fc(p, up=.5, wide=.35, smile=.45 * smooth(.1, .4, t)); M['phim_do_day'] = lambda p, t: fc(p, worry=.75, up=.2, tension=.4, squint=.15); M['phim_do'] = lambda p, t: fc(p, worry=.5, up=.15, smile=.12)
    C.bake('phim_quy', quy, NAM); C.bake('phim_goi', goi, 4.0, False); C.bake('phim_che_mieng', che, 4.2, False); C.bake('phim_goi_ba', ba, 3.8, False); C.bake('phim_do_day', day('phim_ngoi_day', None), DAY, False); C.bake('phim_do', day('phim_ngoi', 1), NGOI)
