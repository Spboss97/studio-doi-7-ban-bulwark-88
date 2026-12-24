"""Hai người làng chài ngồi: ghế (seat), cát (sand). Gốc của thân ở chỗ bàn chân, người ngồi lùi về sau meta.sit mét, như Cai."""
from moves import *


def down(m, w, seat=.44, floor=False, bend=.10, look=(0, 0, 0), t=0.):
    """w 0: đứng, 1: ngồi. Người chúi tới trước, hông lùi rồi hạ xuống."""
    k = m.k; hy = m.J['hips'][1] / k; b = wave(t); f = pulse(w, 0, .45, .55, 1.); g = smooth(0, 1, w); y = -(hy - (.125 if floor else seat / k + .105)) * smooth(.08, 1, w); z = -(.40 if floor else .43) * smooth(0, .85, w); p = m.pose()
    m.trunk(p, .48 * f + (bend + (.24 if floor else 0)) * g + .012 * b, 0, 0, (.012 * (1 - g), y - .010 * (1 - g), z), .26 * f - (.16 if floor else .03) * g, 0, 0, (-.22 * f + look[0] * g - .02 * b, look[1] * g, look[2] * g)); m.leg(p, 'L', (.06 if floor else 0) * g, .03 + (.13 if floor else 0) * g, yaw=.2, knee=(.2, .6 * g, 1)); m.leg(p, 'R', (.03 if floor else 0) * g, -.03 + (.06 if floor else 0) * g, yaw=.22, knee=(-.2, .6 * g, 1)); return p


def rest(m, p, S, w=1., out=0., up=.132, fwd=.55, curl=.34, tilt=0.):
    """Bàn tay để trên đùi."""
    g = 1 if S == 'L' else -1; Q, a = p.glob('shin' + S); R, b = p.glob('thigh' + S); on = (a * fwd + b * (1 - fwd) + A(g * out, up, 0) * m.k) / m.k; hang = p.glob('arm' + S)[1] / m.k + A(g * .115, -.455, .06); m.hand(p, S, hang * (1 - w) + on * w + A(g * .04, .02, .05) * 4 * w * (1 - w), (g * .8, -.2, -.8), along=unit(A(-g * .30, -.9 + (.75 + tilt) * w, .1 + .85 * w)), palm=unit(A(-g * (1 - w), -w, -.1)), curl=.34 * (1 - w) + curl * w)


def trai_vay(m, p, w):
    """Vạt váy của người quỳ rủ hẳn xuống cát quanh mình, không lơ lửng thành đĩa."""
    m.skirts(p, sat=w, long=2.); dn = A(0, -1, 0); l = (m.J['shin'][1] - .1 * m.k) * 1.12
    for i in range(6):
        H, o = p.glob('sk%db' % i); y = H @ dn; low = max((-.075 * m.k - o[1]) / l, -.98); f = unit(A(y[0], 0, y[2])); to = unit(y * (1 - w) + (f * np.sqrt(1 - low * low) + A(0, low, 0)) * w)
        if y[1] > low: p.R['sk%db' % i] = p.glob('sk%da' % i)[0].T @ aim_(y, to) @ H
    return p


def both_ways(m, C, name, pose, secs, a=1.3, b=1.15, **kw):
    """name_xuong, name, name_len: ngồi xuống, ngồi, đứng lên."""
    C.bake(name + '_xuong', lambda t: pose(0., t), a, False); C.bake(name, lambda t: pose(t, 1.), secs); C.bake(name + '_len', lambda t: pose(0., 1. - t), b, False)


def nesta_clips(m, C, mood):
    k = m.k; m.sk.meta['sit'] = dict(ngoi=.43 * k, lau=.43 * k)
    def tuck(p, w):      # ghim đan lưới giắt vào thắt lưng
        G, o = p.glob('itemR'); H, q = p.glob('hips'); set_down(p, 'R', H @ eul(1.5, 0, .2), o * (1 - w) + (q + H @ (A(-.150, .035, .095) * k)) * w)
    def ngoi(t, w):
        p = down(m, w, bend=.06, look=(.05 + .03 * wave(t, 1, .2), .16 * wave(t, 1), 0), t=t)
        for S in 'LR': rest(m, p, S, smooth(.2, .95, w), up=.198, curl=.14, tilt=.24)
        tuck(p, smooth(0, .3, w)); return m.skirts(p, sat=smooth(0, 1, w), long=1.)
    C.mood.update({n: mood['yen'] for n in ('ngoi', 'ngoi_xuong', 'ngoi_len')}); C.mood['lau'] = mood['lau']
    both_ways(m, C, 'ngoi', ngoi, 4.6)
    # ngọn thương nằm ngang trên hai đùi, meta.thuong: chỗ giữa cán và hướng cán, tính từ gốc của bà
    q = down(m, 1., bend=.14); mid = sum((q.glob('shin' + S)[1] * .62 + q.glob('thigh' + S)[1] * .38) for S in 'LR') / 2 + A(0, .142, 0) * k; u = unit(A(1, .03, .10)); m.sk.meta['thuong'] = dict(at=[float(x) for x in mid], dir=[float(x) for x in u])
    def lau(t):
        """Tay trái giữ cán, tay phải lau dọc cán: ba lượt dài, rồi nâng tay xoay cán, cúi soi vết khắc."""
        c = kf(t, [0, .10, .20, .30, .40, .50, .60, .72, .90, 1], [[.06], [.30], [.06], [.32], [.07], [.31], [.10], [.13], [.13], [.06]])[0]; look = pulse(t, .62, .72, .86, .97); p = down(m, 1., bend=.14 + .07 * look, look=(.20 + .10 * look, .10 - .9 * c * (1 - look) * .6 - .15 * look, .04), t=t)
        a = mid + u * .17 * k; m.grip(p, 'L', a / k, u, (0, 1, 0), elbow=(.8, -.3, -.7), own=False, curl=1.0 + .12 * look); b = mid - u * (c * k) + A(0, .012 * look, 0); m.grip(p, 'R', b / k, -u, (0, 1, 0), elbow=(-.8, -.3, -.7), own=False, curl=1.05); tuck(p, 1.); return m.skirts(p, sat=1., long=1.)
    C.bake('lau', lau, 7.6)


def mari_clips(m, C, mood):
    k = m.k; m.sk.meta['sit'] = dict(ngoi_cat=.14 * k, ngoi=.43 * k)
    C.mood.update({n: mood['yen'] for n in ('ngoi_cat', 'ngoi_cat_xuong', 'ngoi_cat_len', 'ngoi', 'ngoi_xuong', 'ngoi_len')}); C.mood['che_mieng'] = mood['che']
    def cat(t, w):      # quỳ ngồi trên gót giữa cát, tay để trên đùi, nhìn ra biển
        p = m.pose(); hy = m.J['hips'][1] / k; b = wave(t); g = smooth(0, 1, w); f = pulse(w, .05, .45, .55, 1.); e = smooth(0, .42, w); e2 = smooth(.22, .62, w)
        m.trunk(p, .20 * f + .05 * g + .012 * b, 0, 0, (.012 * (1 - g), -(hy - .268) * smooth(.05, 1, w) - .010 * (1 - g), -.176 * g), .10 * f - .02 * g, 0, 0, (.10 * f - .04 * g - .02 * b, .24 * wave(t, 1) * g, .04 * g))
        for S, x, z, q in (('L', .0, -.03, e2), ('R', .0, -.03, e)): m.leg(p, S, x * q, (.03 if S == 'L' else -.03) * (1 - q) + (-.36) * q, .05 * np.sin(PI * q), 1.45 * q, yaw=.2 * (1 - q) + .05 * q, knee=(.12 if S == 'L' else -.12, .12 * g, 1))
        for S in 'LR': rest(m, p, S, smooth(.35, 1., w), -.03, .172, .50, .14, .16)
        return trai_vay(m, p, g)
    both_ways(m, C, 'ngoi_cat', cat, 5.4, 1.5, 1.35)
    def ghe(t, w):
        p = down(m, w, bend=.05, look=(.03, .20 * wave(t, 1), .03), t=t)
        for S in 'LR': rest(m, p, S, smooth(.2, .95, w), -.035, .190, curl=.14, tilt=.26)
        return m.skirts(p, sat=smooth(0, 1, w), long=1.)
    both_ways(m, C, 'ngoi', ghe, 4.4)
    def che(t):
        """Giật mình: bước lùi nửa bước, hai tay đưa lên che miệng, vai co lại, rồi từ từ hạ xuống."""
        s = pulse(t, .04, .13, .74, .96); j = pulse(t, .04, .10, .16, .34); b = wave(t, 5) * s; q = smooth(.05, .14, t) * (1 - smooth(.84, .95, t)); p = m.pose(); m.trunk(p, -.05 * j + .06 * s + .008 * b, 0, 0, (.012, -.010 - .012 * j, -.055 * q), 0, 0, 0, (.10 * s - .10 * j, .03 * b, .05 * s)); m.leg(p, 'L', 0, .03, yaw=.22); m.leg(p, 'R', .01, -.03 - .13 * q, .03 * (np.sin(PI * np.clip((t - .05) / .09, 0, 1)) + np.sin(PI * np.clip((t - .84) / .11, 0, 1))), .25 * q, yaw=.30); p.turn('claviL', 0, 0, .10 * s); p.turn('claviR', 0, 0, -.10 * s); H, o = p.glob('head'); n = m.H.hk
        for S, g in (('L', 1), ('R', -1)):
            hang = p.glob('arm' + S)[1] / k + A(g * .115, -.455, .06); w = smooth(0, 1, s); at = (o + H @ (A(g * .075, -.040, .140 + .012 * (g > 0)) * n)) / k; m.hand(p, S, hang * (1 - w) + at * w + A(g * .05, 0, .10) * 4 * w * (1 - w), (g * .7, -.9, -.2), along=unit(A(-g * .55 * w, -(1 - w) + .80 * w, .1 - .05 * w)), palm=unit(A(-g * (1 - w) - g * .15 * w, 0, -w)), curl=.30 - .12 * w)
        return m.skirts(p)
    C.bake('che_mieng', che, 3.4, False)


# ---------------------------------------------------------------- các đồng đội ngồi bên lửa cùng Cai
NHA = .78      # tới đây thì tay buông vật đã đặt xuống

def dong_doi(m, C, kieu='dat', dat={}, khien=None, tay={}, nhin=(0, 0, 0), lac=1.):
    """sit_ground_down, sit_ground, sit_ground_up cho một đồng đội, bắt đầu và kết thúc đúng ở thế đứng (idle) của người ấy.
    kieu: dat (ngồi bệt, gối co) hay quy (quỳ ngồi trên gót, cho váy và áo dài). dat: {tay: (chỗ, trục, mặt)} vật cầm được đặt xuống đất, trục None: giữ đứng như lúc cầm.
    khien: (chỗ, hướng mặt) khiên tay trái đặt xuống đất. tay: {tay: 'am' hơ lửa, 'goi' để trên gối, 'giu' giữ nguyên thế cầm}."""
    k = m.k; hy = m.J['hips'][1] / k; sk = m.sk; idle = C.goc['idle']; st = m.o; sk.meta['sit'] = dict(sk.meta.get('sit', {}), sit_ground=(.40 if kieu == 'dat' else .14) * k); par = sk.parent; nm = sk.names
    def con(goc):
        s = {sk.i(goc)}
        for j in range(len(nm)):
            if par[j] in s: s.add(j)
        return s
    vat = set().union(*[con(b) for b in ('itemL', 'itemR', 'shield') if sk.has(b)]); canh = {S: [nm[j] for j in sorted(con('clavi' + S) - vat)] for S in 'LR'}
    was, now = sk.was, sk.now; sk.was, sk.now = {}, {}; P0 = idle(0.); G0 = {S: P0.glob('item' + S) for S in dat}; K0 = P0.glob('shield') if khien else None; sk.was, sk.now = was, now; than = set(nm[j] for S in 'LR' for j in con('clavi' + S))
    def slerp(a, b, e): d = Rotation.from_matrix(a.T @ b).as_rotvec(); return a @ Rotation.from_rotvec(d * e).as_matrix()
    def tron(p, S, a, e):      # từ thế tay a sang thế đang có trong p
        for n in canh[S]: p.R[n] = slerp(a.get(n, np.eye(3)), p.R.get(n, np.eye(3)), e)
    def nho(p, S): return {n: p.R.get(n, np.eye(3)) for n in canh[S]}
    def huong(S):
        at, u, fr = dat[S]; G = G0[S][0]
        return G if u is None else aim((0, 0, 1), (0, -1, 0), unit(A(*u)), A(*fr) if fr is not None else A(0, 1, 0))
    def tua(S, p, t, w, kiep):
        g = 1 if S == 'L' else -1
        if kiep == 'goi':
            if kieu == 'quy': rest(m, p, S, 1., -.03, .172, .50, .14, .16)
            else: Q, a = p.glob('shin' + S); R_, b = p.glob('thigh' + S); on = (a * .86 + b * .14) / k + A(0, .062, -.035); m.hand(p, S, on + A(0, .003 * wave(t), 0), (g * .8, -.3, -.6), along=unit(A(-g * .12, -.30, .95)), palm=(0, -1, -.25), curl=.30)
        else:
            rub = wave(t, 3) * pulse(t % 1., .30, .38, .62, .70); x = pulse(t % 1., .30, .38, .62, .70); y = .52 if kieu == 'dat' else .56; m.hand(p, S, A(g * (.115 - .045 * x), y + .012 * wave(t, 1, .1 * g) + .012 * g * rub, (.20 if kieu == 'dat' else .24) + .015 * rub), (g * .8, -.5, -.3), along=(-g * .10, .80, .55), palm=(-g * (.15 + .8 * x), -.45, .80), curl=.22)
    def body(t, w, b):
        f = pulse(w, 0, .45, .55, 1.); g = smooth(0, 1, w); p = m.pose(); one = len(dat) == 1; ben = (.20 if 'R' in dat else -.20) if one else 0.; dip = pulse(w, .35, NHA - .02, NHA + .03, 1.) * (1 if dat or khien else 0); ng = nhin[1] * wave(t, 1, .1) * g
        if kieu == 'dat':
            y = -(hy - .118) * smooth(.08, 1., w); m.trunk(p, .50 * f + .52 * g + .012 * b + .30 * dip, st.get('turn', 0) * (1 - g) - ben * .5 * dip + .03 * lac * wave(t, 1, .2) * g, ben * dip, (.012 * (1 - g), y - .010 * (1 - g) - .002 * b, -.40 * smooth(0, .85, w)), .28 * f - .22 * g, st.get('hipy', 0) * (1 - g), 0, (-.25 * f - .105 * g + .02 * b + nhin[0] * g, st.get('looky', 0) * (1 - g) + ng, nhin[2] * g))
            ft = st.get('feet', ((.012, .02), (.012, -.03)))
            for i, S in enumerate('LR'):
                q = 1 if i == 0 else -1; e = smooth(.02, .30, w) if i == 0 else smooth(.28, .56, w); m.leg(p, S, ft[i][0] * (1 - e) + (.12, .13)[i] * e, ft[i][1] * (1 - e) + (.05, .13)[i] * e, .14 * e * (1 - e), 0, yaw=(.22, .30)[i] * (1 - e) + .16 * e, knee=(q * .35, .15 * g + .5 * g, 1))
        else:
            e = smooth(0, .42, w); e2 = smooth(.22, .62, w); ft = st.get('feet', ((.012, .02), (.012, -.03))); m.trunk(p, .20 * f + .08 * g + .012 * b + .34 * dip, st.get('turn', 0) * (1 - g) - ben * .5 * dip + .02 * lac * wave(t, 1, .2) * g, ben * dip, (.012 * (1 - g), -(hy - .268) * smooth(.05, 1, w) - .010 * (1 - g), -.176 * g), .10 * f - .02 * g, st.get('hipy', 0) * (1 - g), 0, (.10 * f - .02 * g - .02 * b + nhin[0] * g, st.get('looky', 0) * (1 - g) + ng, nhin[2] * g))
            for i, (S, q) in enumerate((('L', e2), ('R', e))): m.leg(p, S, ft[i][0] * (1 - q), ft[i][1] * (1 - q) - .36 * q, .05 * np.sin(PI * q), 1.45 * q, yaw=(.22, .30)[i] * (1 - q) + .05 * q, knee=(.12 if S == 'L' else -.12, .12 * g, 1))
        return p, g
    def sat(t, w, b=0., chot=True):
        p, g = body(t, w, b)
        for n in than | vat_ten: 
            if n in P0.R: p.R[n] = P0.R[n]
            if n in P0.t: p.t[n] = P0.t[n]
        for S, x in (('L', 1), ('R', -1)):
            kiep = tay.get(S, 'am'); mang = S in dat or (S == 'L' and khien is not None); c0 = nho(p, S)
            if mang and w > 0:
                e = smooth(.05, NHA - .04, w); v = min(1., w / .14); v = v * v * (3 - 2 * v)
                if S in dat:
                    G1, i0, r0 = huong(S), p.t.get('item' + S), p.R.get('item' + S, np.eye(3)); at = G0[S][1] / k * (1 - e) + A(*dat[S][0]) * e + A(x * .08, .04, .04) * 4 * e * (1 - e); G = slerp(G0[S][0], G1, e); m.grip(p, S, at, G @ A(0, 0, 1), -G @ A(0, 1, 0), elbow=(x * .8, .1, -.6)); tron(p, S, c0, v); p.R['item' + S] = slerp(r0, p.R.get('item' + S, np.eye(3)), v)
                else: q = K0[1] / k * (1 - e) + A(*khien[0]) * e; m.hand(p, S, q + A(-x * .05, .05, -.02), (x * .8, .2, -.6), curl=.9); tron(p, S, c0, v)
            c1 = nho(p, S); u = smooth(NHA + .01, 1., w) if mang else smooth(.12, .95, w)
            if u > 0 and kiep != 'giu': tua(S, p, t, w, kiep); tron(p, S, c1, u)
        if khien:
            e = smooth(.05, NHA, w); H, o = p.glob('shield'); X = aim((0, 0, 1), (0, 1, 0), A(*khien[1]), A(0, 1, 0)); n0 = K0[0] @ mat_khien; X = aim(mat_khien, len_khien, A(*khien[1]), A(0, 1, 0)); R_, q = p.up('shield'); p.R['shield'] = R_.T @ slerp(H, X, e); p.t['shield'] = R_.T @ (o * (1 - e) + A(*khien[0]) * k * e - q) - sk.off('shield')
        if chot and w > NHA:
            for S in dat: set_down(p, S, *cho(S))
        return trai_vay(m, p, g) if kieu == 'quy' and sk.has('sk0a') else m.skirts(p, sat=g, floor=True)
    vat_ten = {nm[j] for j in vat}; mat_khien = A(0, 0, 1); len_khien = A(0, 1, 0)
    if khien:      # mặt khiên: hướng ra ngoài của khuỷu lúc đứng
        mat_khien = unit(K0[0].T @ unit(A(1, 0, .35))); len_khien = unit(K0[0].T @ A(0, 1, 0))
    nho_ = {}
    def cho(S):
        if S not in nho_: was, now = sk.was, sk.now; sk.was, sk.now = {}, {}; nho_[S] = sat(0., NHA, 0., False).glob('item' + S); sk.was, sk.now = was, now; print('  ', S, 'đặt ở', (nho_[S][1] / k).round(2), 'muốn', dat[S][0])
        return nho_[S]
    if hasattr(C, 'mood') and isinstance(C.mood, dict): C.mood.update({n: C.mood['idle'] for n in ('sit_ground', 'sit_ground_down', 'sit_ground_up') if 'idle' in C.mood})
    C.bake('sit_ground_down', lambda t: sat(0., t), 1.9, False); C.bake('sit_ground', lambda t: sat(t, 1., wave(t)), 7.2); C.bake('sit_ground_up', lambda t: sat(0., 1. - t), 1.7, False)
