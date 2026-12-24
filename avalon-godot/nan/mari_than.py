"""Thân Mari: tỉ lệ người thật cao 1,62 m (đo theo khuôn mẫu của chủ dự án): đầu 24 cm, eo thắt, hông nở, vai thon. Khớp xương giữ nguyên chỗ cũ nên mọi động tác vẫn khớp."""
from npc import *
HK = .98


class Mari(Human):
    def rows(s, grow=0.):
        k, up, g = s.k, s.up, grow      # áo lót và gi-lê dày thêm chừng 3 cm nên eo nặn hẹp hơn eo thật
        R = [(.83, .166, .112, -.008), (.90, .176, .120, -.014), (.96, .164, .112, -.010), (1.03, .126, .094, .000), (1.09, .108, .088, .004), (1.15, .110, .092, .005), (1.22, .127, .100, .004), (1.29, .144, .104, .001), (1.37, .152, .098, -.006), (1.43, .102, .074, -.014), (1.485, .056, .055, -.020)]; return [(up(y), x * k + g, z * k + g, c * k) for y, x, z, c in R]

    def legs_bare(s, skin):
        """Chân trần dưới váy: đùi, gối, bắp chân, cổ chân liền khối."""
        from cai_tran import stem
        J, k = s.J, s.k; T, N, F = J['thigh'], J['shin'], J['foot']; X = A(1, 0, 0); c = Clay((-.24 * k, .02, -.20 * k), (.24 * k, J['hips'][1] + .10 * k, .22 * k), .0065 * k); c.loft(s.rows()[:3], 0, pw=2.2)
        stem(c, T, N, X, ((-.05, .086, .096, 0, -.008), (.22, .090, .095, 0, -.004), (.45, .083, .087, 0, 0), (.65, .073, .078, 0, .002), (.88, .057, .061, 0, .001), (1.03, .051, .054, 0, 0)), k, .030)
        stem(c, N, F, X, ((-.04, .051, .054, 0, 0), (.15, .051, .053, 0, -.006), (.38, .056, .055, 0, -.012), (.60, .046, .048, 0, -.010), (.80, .034, .040, 0, -.006), (1.0, .031, .038, 0, -.003)), k, .018); c.ball(N + A(0, .008, .040) * k, A(.020, .025, .014) * k, .014, sym=True)
        c.d = np.maximum(c.d, np.float32(.10 * k - c.ax[1][None, :, None])); p = c.part(5200, stuff=SKIN); p.col = hexc(skin) * (.94 + .12 * fbm(p.v, 26)[:, None]); s.M.add(p, ['hips', 'thighL', 'thighR', 'shinL', 'shinR'], eps=.018, soft=8); s.legs = c; return c

    def forearm(s, skin):
        """Cẳng tay trần: bắp trên đầy, cổ tay dẹt thon."""
        from cai_tran import stem
        J, k = s.J, s.k; E, H_ = J['fore'], J['hand']; c = Clay(np.minimum(E, H_) - .09, np.maximum(E, H_) + .09, .0036); stem(c, E, H_, A(.766, .643, 0), ((-.06, .034, .034, 0, 0), (.12, .0375, .0365, 0, 0), (.30, .0365, .0350, 0, 0), (.52, .0310, .0310, 0, 0), (.72, .0245, .0265, 0, 0), (.90, .0205, .0240, 0, 0), (1.02, .0200, .0240, 0, 0)), k, .012)
        p = c.part(2200, stuff=SKIN, col=C_(skin)); p.col *= .94 + .12 * fbm(p.v, 26)[:, None]; s.M.add(p, ['foreL', 'handL'], mirror=True)
