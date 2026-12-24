"""Thân của Cai, nặn theo tỉ lệ người thật cho hợp với khuôn mặt đã nặn: ngực, cầu vai, lưng xô, bắp tay, cẳng tay thon về cổ tay. Khớp xương đứng nguyên chỗ cũ nên động tác không đổi."""
from npc import *
from human import Human
HK = .96      # đầu cao 24,7 cm trên người 1,76 m; trước là 29 cm


class Cai(Human):
    def rows(s, grow=0.):
        k, up = s.k, s.up; g = grow
        R = [(.83, .150, .108, -.008), (.93, .166, .116, -.010), (1.03, .144, .101, .000), (1.12, .146, .101, .004), (1.21, .163, .109, .005), (1.31, .177, .113, .000), (1.38, .166, .100, -.008), (1.43, .112, .076, -.018), (1.485, .060, .058, -.022)]
        return [(up(y), x * k + g, z * k + g, c * k) for y, x, z, c in R]

    def build_trunk(s, bust):
        J, k, z, up = s.J, s.k, s.k * s.limb, s.up; lo = A(-.62 * k, min(.72 * k, J['hips'][1] - .22 * k), -.30 * k); hi = A(.62 * k, up(1.56), .36 * k); c = Clay(lo, hi, .0075 * k); c.loft(s.rows(), 0, pw=2.25); P = lambda x, y, z_: (x * k, up(y), z_ * k)
        c.cone(J['clavi'] + A(.02, 0, -.012) * k, J['arm'] + A(-.002, -.004, 0) * k, .044 * k, .045 * z, .05, sym=True)
        c.cone(P(.030, 1.480, -.034), P(.135, 1.428, -.024), .034 * k, .030 * k, .035, sym=True)                                      # cơ cầu vai, dốc từ cổ xuống vai
        c.ball(J['arm'] + A(.006, -.022, 0) * k, A(.049, .064, .055) * z, .025, sym=True)                                             # cơ vai
        c.ball(P(.074, 1.322, .078), A(.074, .048, .036) * k, .030, turn=rot((0, 0, 1), .22), sym=True)                                 # ngực
        c.ball(P(.118, 1.235, -.030), A(.046, .100, .062) * k, .045, sym=True); c.ball(P(.082, 1.335, -.082), A(.066, .078, .032) * k, .045, sym=True)      # lưng xô, bả vai
        s.trunk = c; a = c.like(); s.sleeves(a, 0.); s.body = a

    def sleeves(s, c, grow, cuff=1., loose=0., k=.03):
        J, z = s.J, s.k * s.limb; S, E, H_ = J['arm'], J['fore'], J['hand']; at = lambda a, b, t: a + (b - a) * t
        c.path([S, at(S, E, .42) + A(0, 0, .004) * s.k, at(S, E, .80), E], np.array([.048, .0465, .0400, .0385]) * z + grow + loose * .3 * np.array([0, .4, 1, 1]), k * .8, sym=True)
        if cuff > 0:
            t = [0] + [q for q in (.24, .62) if q < cuff] + [cuff]; r = np.interp(t, [0, .24, .62, 1], [.0385, .0415, .0345, .0275]) * z; c.path([at(E, H_, q) for q in t], r + grow + loose * np.interp(t, [0, 1], [.3, 1]), k * .8, sym=True)
        return c


def under(h, p, lift=.004):
    """Vải nằm dưới áo da thì ép sát thân, để không lòi qua da."""
    k, up = h.k, h.up; x, y = np.abs(p.v[:, 0]), p.v[:, 1]; hi = smooth(up(1.34), up(1.38), y); w = smooth((.150 + .032 * hi) * k, (.118 + .046 * hi) * k, x) * smooth(up(.965), up(1.00), y) * np.maximum(smooth(up(1.455), up(1.425), y), hi * smooth(.100 * k, .118 * k, x)); d = h.trunk.at(p.v); on = (d > -.02) & (d < .04); p.v = p.v - h.trunk.slope(p.v) * (np.clip(d - lift, 0, .03) * w * on)[:, None]

    d = h.body.at(p.v); p.v = p.v - h.body.slope(p.v) * (np.clip(d - .0125, 0, .02) * (d < .035))[:, None]      # nếp gấp không cao quá lớp áo xích, giáp tấm mặc ngoài


def vai(h, col='6a452a'):
    """Giáp vai bằng da, ba lá ôm sát vai, lá trên phủ lá dưới; mép viền đồng là dải riêng nên thẳng và liền."""
    J, k, d, M = h.J, h.k, h.d, h.M; S = J['arm']; bd = A(.766, .643, 0); ez = A(0, 0, 1); c = h.body.like(); c.d -= .012
    for i, (t0, t1, up_, w) in reversed(list(enumerate(((-.066, .040, .021, 1.62), (.018, .082, .0165, 1.60), (.060, .122, .012, 1.52))))):
        n, m = 14, 33; t = np.linspace(t0, t1, n) * k; th = np.linspace(-1, 1, m); T, Q = np.meshgrid(t, th, indexing='ij'); u = (T / k - t0) / (t1 - t0); Q = Q * w * (1 if i else (.55 + .45 * smooth(0, .55, u))); D = bd * np.cos(Q)[..., None] + ez * np.sin(Q)[..., None]; P = c.hit(S + d * T[..., None] + D * .24, -D, 0., .3)
        P = ndimage.gaussian_filter(P, (1.2, 1.6, 0), mode='nearest'); G = P + D * ((up_ + .005 * u ** 2 + .003 * np.sin(PI * u)) * k)[..., None]
        p = sheet(G, .005, tuple(bd), (.12, .30), stuff=LEATHER, col=hexc(col) * (1 - .06 * i)); M.add(p, ['claviL', 'armL'] if i == 0 else ['armL'], mirror=True, eps=.03)
        M.add(tube(G[-1] + D[-1] * .0015, np.tile([.0032, .0052], (m, 1)), 8, ref=D[-1], stuff=METAL, col=GOLD * .9), ['claviL', 'armL'] if i == 0 else ['armL'], mirror=True, eps=.03)
        for j in (3, m // 2, m - 4): M.add(lathe([(0, .0035), (.0042, .0025), (.0055, 0)], 8, stuff=METAL, col=GOLD).map(frame(D[-3, j]) @ rot((1, 0, 0), PI / 2), G[-3, j] + D[-3, j] * .003), 'armL', mirror=True)
