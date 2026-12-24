"""Người trong thị trấn và tòa thành: các chủ tiệm. Mỗi người đủ bộ xương 159, có đứng, nói, đi, làm việc.
python3 chu_tiem.py [tên ...]"""
from npc import *
import xuong
from beasts import orb


def cut_tai(h, g=1, skin='c08a62'):
    """Mất một tai (g=1: bên trái): ép vành tai sát sọ, để lại sẹo lồi."""
    for q in h.M.parts:
        if q.stuff[0] != SKIN: continue
        v = (q.v - h.J['head']) / h.hk; x = v[:, 0] * g; m = (x > .062) & (np.abs(v[:, 1] - .100) < .055) & (np.abs(v[:, 2] + .012) < .050); lim = .0715 - 9. * (v[:, 2] + .005) ** 2 * .3; new = np.where(m, np.minimum(x, lim + .0022 * noise(v * 210)), x); v[:, 0] = new * g; q.v = v * h.hk + h.J['head']; s = np.exp(-(((v[:, 1] - .100) / .026) ** 2 + ((v[:, 2] + .012) / .017) ** 2)) * (x > .060); q.n = unit(np.where((m & (x > lim))[:, None], q.n * .3 + A(g, 0, 0), q.n)); q.col = mix(q.col, hexc('a35f4c'), (.65 * s)[:, None])


def ket(h, name, arms, work, secs, walk=dict(), o=dict(), wspeed=1.2, smile=.2, marks=None, idle=5.0):
    """Phần chung: xương nét mặt, bốn động tác, ghi ra tệp."""
    m = Mover(h, 0., dict(dict(hipr=.03, shift=.014, tilt=.02, feet=((.02, .03), (.02, -.03))), **o)); xuong.them(h); fc = xuong.face

    def noi(p, t): fc(p, smile=smile + .08 * wave(t, 1), up=.35 * max(0, wave(t, 3, .1)) ** 2, squint=.08); xuong.lips(p, t, 9)
    C = xuong.Clips(h.sk, {'idle': lambda p, t: fc(p, smile=smile * (1 + .25 * wave(t, 1)), squint=.08), 'talk': noi, 'walk': lambda p, t: fc(p, smile=smile * .8), 'work': lambda p, t: fc(p, smile=smile * .4, squint=.22)}); common(m, C, lambda p, t, mode: arms(m, p, t, mode), None, dict(dict(stride=.54, lift=.07, sway=.026, bob=.02), **walk), wspeed=wspeed, secs=idle)
    C.bake('work', lambda t: work(m, t), secs, **({'marks': marks} if marks else {})); finish(h, name, C); return m


def buong(m, p, t, S='R', out=.13):
    g = 1 if S == 'L' else -1; m.hand(p, S, p.glob('arm' + S)[1] / m.k + A(g * out, -.42 + .004 * wave(t, 1), .06), curl=.45)


def tay_noi(m, p, t, S='R'): g = 1 if S == 'L' else -1; w = wave(t, 1) * .5 + .5; m.hand(p, S, A(g * (.27 + .04 * wave(t, 2)), 1.02 + .13 * w, .31 + .03 * wave(t, 3)), (g * .7, -.7, -.6), along=(g * .35, .25 + .3 * wave(t, 2, .2), .8), palm=(-g * .35, .8, .1), curl=.3)


def tap_de(h, sh, col, low, lift=.020, wide=.105, trim=None, tris=2600):
    """Tạp dề da: miếng ngực ôm áo, thân dưới rủ trên quần, hai dây qua vai."""
    k, up = h.k, h.up; v = getattr(sh, 'core', sh).like(); v.d = v.d - lift; bb = v.like(); Y = v.ax[1][None, :, None]; X = np.abs(v.ax[0][:, None, None]); Zz = v.ax[2][None, None, :]; inner = getattr(sh, 'core', sh).d - lift * .45
    v.d = np.maximum(np.maximum(v.d, np.float32(-inner)), np.float32(np.maximum(np.maximum(Y - up(1.385), X - (wide + .075 * smooth(up(1.30), up(1.12), Y)) * k), -Zz + .02))); v.d = np.maximum(v.d, np.float32(up(1.00) - Y)); q = v.part(tris, stuff=LEATHER, col=hexc(col)); h.M.add(q, h.TR, eps=.03); smear(q, '241710', .5, 13.)
    ap, G = h.skirt(up(1.02), up(low), .075, 3, .009, col, grow=lift + .016, a0=-1.10, a1=1.10, cols=40, rows=16, stuff=LEATHER, thick=.008, trim=trim, trimw=.04); smear(ap, '241710', .55, 14., .48, .7)
    for g_ in (1, -1): h.strap(bb, [(g_ * wide * .9 * k, up(1.375), .16), (g_ * .090 * k, up(1.45), .03), (g_ * .06 * k, up(1.44), -.09), (-g_ * .04 * k, up(1.25), -.16)], .026, '2f1f15', h.TR, lift=.004)
    return bb, G


# ---- Hàn Nesse, chủ tiệm vũ khí: tóc cắt ngắn muối tiêu, cụt tai trái, vai rộng, tạp dề da cháy sém, thử lưỡi dao trên ngón cái
def chu_vu_khi():
    h = Human(1.74, fem=.75, headk=1.11, wide=1.16, limb=1.14, bust=.45, seed=711); k, J, up, M = h.k, h.J, h.up, h.M; SK = 'b98562'
    face(h, dict(jaw=.84, chin=.80, brow=.30, nose=.86, nosew=.86, bridge=.2, cheek=1.02, age=.10, fem=1., eye=1.24, open=.98, iris='5f7f8c', haircol='4a4440', browcol='3b3430', browthick=.85, browup=.002, lips='a4584c', lipc=1., lip=1.22, mouthw=1.06, smile=.7, ruddy=.8, dirt=.12), SK, hollow=0.); cut_tai(h, 1, SK)
    bun(h, '3a322e', '8f8780', at=(0, .205, -.105), r=(.046, .044, .040), n=(170, 150), wide=.0085, strands=14, seed=12, stick=join([tube([[-.075, .235, -.110], [.075, .180, -.110]], .0042, 7, stuff=METAL, col=STEEL), orb((-.078, .236, -.110), .008, 7, stuff=METAL, col=BRASS)]))
    h.trousers(col='3f3a3a', low=.24, loose=.007, tris=8000); h.boots(.38, '3a281c', straps=3, buckle=IRON, grow=.016); sh = h.shirt(.011, .42, .014, .92, col='7b3f33', amp=1.15, tris=15000, open_neck=1.452); smear(last(h)[0], '3e201b', .4, 11.); cuffroll(h, .40, .054, '6a352b', .012, .022); forearms(h, SK, ('4a3020', .35, 15.), 2400)
    bb, G = tap_de(h, sh, '5a3a24', .46, trim='3a2416'); b, p, n = h.band(bb, up(1.015), .046, .007, '2d1e14', ['hips', 'spine'], lift=.020); h.buckle(p[0], n[0], .026, IRON, 'hips')
    for i, L in ((34, .20), (31, .15)):      # hai con dao trong bao bên hông phải
        q = p[i] + n[i] * .022; X = frame(n[i] * [1, 0, 1]); M.add(join([tube([[0, .02, 0], [0, -L * .5, .004], [0, -L, 0]], [[.008, .022], [.008, .021], [.004, .008]], 8, n=8, ref=(0, 0, 1), stuff=LEATHER, col=hexc('3a2618')), tube([[0, .02, 0], [0, .10, 0]], [.0105, .0125], 8, stuff=WOOD, col=hexc('7a5632')), tube([[-.026, .024, 0], [.026, .024, 0]], .0055, 6, stuff=METAL, col=BRASS)]).map(X, q), 'hips')
    h.pouch(p[8], n[8], (.080, .085, .045), '4a3220'); h.fine_hand(SK)
    for t_ in (.70, .82): o = J['fore'] + (J['hand'] - J['fore']) * t_; X = frame(h.d2); a = circ(22); P = o + (X[:, 0] * np.cos(a)[:, None] + X[:, 1] * np.sin(a)[:, None]) * (.0445 - .009 * t_) * k * h.limb; M.add(tube(P, np.tile([.005, .017], (22, 1)), 8, ref=P - o, closed=True, shape=SQ, stuff=LEATHER, col=hexc('3a2618')), 'foreL')
    # con dao đang thử
    from arms import blade
    q = join([tube([[0, -.055, 0], [0, 0, 0], [0, .055, 0]], [.0120, .0140, .0125], 9, n=8, stuff=WOOD, col=hexc('5f3f26')), tube([[-.034, .062, 0], [.034, .062, 0]], .0070, 7, stuff=METAL, col=BRASS), lathe([(0, -.074), (.013, -.068), (.014, -.056), (0, -.052)], 10, stuff=METAL, col=BRASS), sheet(np.stack([np.stack([np.linspace(-1, 1, 5) * w_, np.full(5, y_), .0022 * (1 - np.linspace(-1, 1, 5) ** 2)], 1) for y_, w_ in ((.066, .017), (.14, .018), (.22, .016), (.28, .009), (.315, .0008))]), .0022, (0, 0, 1), stuff=METAL, col=STEEL)]); h.held(q)

    def arms(m, p, t, mode):
        b = .003 * wave(t, 1)
        if mode == 'walk': m.swing(p, t, 0.)
        else: m.hand(p, 'L', (.235, 1.075 + b, .055), (1, -.1, -.6), along=(-.72, -.40, .35), palm=(-.3, -.75, -.4), curl=.6)
        if mode == 'talk': w = wave(t, 1) * .5 + .5; m.grip(p, 'R', (-.27, 1.06 + .10 * w, .30), unit(A(.10 + .15 * wave(t, 2), .85, .40)), elbow=(-.7, -.6, -.5))
        elif mode == 'idle': m.grip(p, 'R', (-.265, .80 + b, .10), (.05, -.55, .80), elbow=(-.6, -.3, -1.))
        else: m.grip(p, 'R', p.glob('armR')[1] / k + A(-.10, -.44, .10 + .12 * np.cos(TAU * t)), (0, -.35, .9), elbow=(-.6, -.3, -1.))

    def work(m, t):      # xoay lưỡi dao soi sáng, rồi miết ngón cái dọc lưỡi
        s = pulse(t, .02, .14, .40, .50); e = pulse(t, .50, .60, .90, .99); u = np.clip((t - .60) / .30, 0, 1); b = wave(t, 2); p = m.pose(); m.trunk(p, .05 + .01 * b, .04 * s, 0, (.012, -.010, 0), .02, 0, .02, (.20 - .16 * s + .06 * e, -.06 - .10 * s, .05)); m.leg(p, 'L', .02, .05, yaw=.22); m.leg(p, 'R', .02, -.03, yaw=.30)
        g = mix(A(-.10, 1.10, .33), A(-.13, 1.36, .36), s); sh_ = unit(mix(A(.88, .34, .20), A(.35, .92, .10 + .30 * np.sin(TAU * t * 5) * s), s)); m.grip(p, 'R', g, sh_, elbow=(-.8, -.5, -.4)); L_ = mix(A(.17, 1.07, .30), g + sh_ * (.12 + .13 * np.sin(PI * u)) + A(.055, -.035, -.045), e); m.hand(p, 'L', L_, (.9, -.5, -.4), along=(-.75, .35, .45), palm=(-.2, .6, .5), curl=.45); return p
    ket(h, 'chu_vu_khi', arms, work, 6.0, o=dict(hipr=.04, shift=.02), smile=.12)


if __name__ == '__main__':
    for n in sys.argv[1:]: globals()[n]()
