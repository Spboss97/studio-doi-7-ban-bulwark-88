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
