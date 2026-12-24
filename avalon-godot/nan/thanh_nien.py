"""Chàng trai 18 đến 20 tuổi, dùng chung cho nhiều người: Dewi thợ mỏ, Ivo lính mới, Rhun dẫn đường. Cao gầy, tóc rối, áo khoác không tay, khăn cổ, túi đeo chéo, giẻ lau giắt lưng.
pal: 1 áo trong, 2 quần, 3 áo khoác, 4 khăn cổ và miếng vá, 5 tóc.
python3 thanh_nien.py      RAYS=6 khi thử cho nhanh"""
from npc import *

BASE = ('d8cdb8', '8d7a60', '5f5138', '8a4a34', '7a5232')


def tint(parts, slot, col):
    """Màu của các khối này từ nay theo pal[slot]; chỗ sáng chỗ tối giữ nguyên."""
    c = C_(col)
    for q in parts: q.slot[:] = slot; q.col = np.clip(q.col / c, 0, 1.55)


def satchel():
    """Túi vải da có nắp, một khuy gỗ. Gốc ở miệng túi, mặt nắp nhìn ra +z."""
    c = Clay((-.15, -.23, -.07), (.15, .05, .08), .005); c.block((0, -.095, 0), (.098, .080, .020), .022, 0); c.ball((0, -.115, .010), (.085, .060, .034), .02); q = [c.part(1100, stuff=LEATHER, col=hexc('6a4a2e'))]
    f = c.like(); f.d = c.d - .006; X, Y = np.abs(f.ax[0][:, None, None]), f.ax[1][None, :, None]; f.d = np.maximum(f.d, np.float32(-.105 + .28 * X ** 1.3 - Y)); q.append(f.part(800, stuff=LEATHER, col=hexc('553821')))
    q.append(tube([[-.016, -.098, .050], [.016, -.098, .050]], .0065, 7, stuff=WOOD, col=hexc('c9a771'))); q.append(tube([[0, -.075, .046], [0, -.098, .058], [0, -.118, .048]], .0026, 5, stuff=LEATHER, col=hexc('35231a'))); return join(q)


def rag():
    """Giẻ lau, nắm ở 0, hai chéo rủ xuống."""
    u = np.linspace(-1, 1, 9); q = []
    for a, L, w in ((.0, .17, .040), (1.9, .14, .034)):
        t = np.linspace(0, 1, 7); G = np.stack([np.stack([x * (.012 + (w - .012) * t ** .7), .02 - L * t - .02 * np.abs(x) * t, .009 * np.cos(x * 5 + a) * t ** .5 + .004], 1) for x in u], 1); q.append(sheet(G, .0024, (0, 0, 1), stuff=CLOTH, col=hexc('b9ad94')).map(rot((0, 1, 0), a * .25), (0, 0, .006 * (1 if a else -1))))
    c = Clay((-.05, -.05, -.05), (.05, .05, .05), .0045); c.ball((0, .004, 0), (.021, .028, .018), 0); c.bend(lambda p: .003 * np.sin(p[:, 0] * 260 + p[:, 1] * 90), .010); q.append(c.part(320, stuff=CLOTH, col=hexc('aa9d84'))); return join(q)


def thanh_nien():
    h = Human(1.755, headk=1.10, wide=.94, limb=.95, leg=1.015, seed=401); k = h.k; J = h.J; up = h.up; M = h.M; SK = 'd8a27c'
    face(h, dict(jaw=.94, chin=.94, brow=.78, nose=.98, nosew=.98, cheek=1.02, young=.42, thin=.12, eye=1.13, open=.98, iris='5c6b46', haircol='4e3421', browcol='4e3421', browthick=1.0, lips='b0675a', smile=.75, mouthw=1.05, ear=1.18, freckles=.55, ruddy=1.2), SK)
    s0 = len(M.parts); people.messy(h, '6a452a', '94683f', n=104, seed=17, length=.058, wide=.0092, sweep=-.40, high=.172, back=.016, wild=.17, lift=.18); tint(M.parts[s0:], 5, BASE[4])
    # quần vải thô bỏ vào ủng, gối trái vá
    tr = h.trousers(col='ffffff', low=.24, tris=5200, loose=.009, slot=2, amp=1.2); h.boots(.27, '54391f', straps=1, buckle=IRON, grow=.016)
    n = J['shin']; g = np.linspace(-1, 1, 7); G = np.stack([tr.hit(np.stack([n[0] + g * .036 * k + .003 * np.sin(y * 90), n[1] + y * k + .004 * np.sin(g * 5), np.full(7, .30)], 1), A(0, 0, -1), .002) for y in np.linspace(.050, -.040, 6)]); G = G + tr.slope(G) * .0095; M.add(sheet(G, .003, (0, 0, 1), stuff=CLOTH, slot=4, col=hexc('e8e0d0')), ['thighL', 'shinL'], eps=.03)
    # áo trong, cổ tay buộc da
    sh = h.shirt(.011, .93, .017, .92, col='ffffff', amp=1.25, slot=1, open_neck=1.462); z = k * h.limb; X = frame(h.d2); a = circ(22)
    for t_, wd in ((.74, .034), (.86, .016)): o = J['fore'] + (J['hand'] - J['fore']) * t_; d = X[:, 0] * np.cos(a)[:, None] + X[:, 1] * np.sin(a)[:, None]; P = sh.hit(o + d * .085, -d, .0045); P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4 + d * .0012; M.add(tube(P, np.tile([.0055, wd], (22, 1)), 8, ref=d, closed=True, shape=SQ, stuff=LEATHER, col=hexc('5a3c25')), 'foreL', mirror=True)
    # áo khoác không tay, xẻ ngực có dây rút, vạt ngắn
    cut = lambda P: np.where((P[..., 2] > 0) & (P[..., 1] > up(1.17)), (.034 * smooth(up(1.17), up(1.44), P[..., 1]) + .002) * k - np.abs(P[..., 0]), -.1)
    v = vest(h, .023, 'ffffff', low=.965, neck=(.090, 1.476, .080), arm=(.205, 1.365, .064, .120), amp=.9, slot=3, front=cut)
    h.skirt(up(.995), up(.80), .050, 5, .008, 'ffffff', grow=.026, a0=.16, a1=TAU - .16, rows=12, cols=60, slot=3, trim='a89b80', trimw=.09)
    for i, y in enumerate((1.22, 1.27, 1.32)): w = .020 + .009 * i; s_ = -1 if i % 2 else 1; e = v.core.onto(np.array([[-w * s_, up(y) - .010, .2], [0, up(y), .2], [w * s_, up(y) + .010, .2]]) * A(k, 1, 1), .007); M.add(tube(curve(e, 7), .0030, 5, stuff=LEATHER, col=hexc('c2a77c')), 'chest', eps=.03)
    b, p, nn = h.band(v, up(1.00), .040, .007, '3f2a1a', ['hips', 'spine'], lift=.010); h.buckle(p[0], nn[0], .020, IRON, 'hips'); h.pouch(p[33], nn[33], (.066, .074, .042), '6b4a2e')
    # khăn cổ: hai vòng quấn, nút lệch, hai đuôi ngắn
    for j, (r, y, th) in enumerate(((.078, 1.482, .0165), (.090, 1.462, .0150))): c = circ(36); P = np.stack([np.sin(c) * r, up(y) / k - (.020 + .006 * j) * np.cos(c), -.012 + np.cos(c) * (r + .002)], 1) * k; M.add(tube(P, np.tile([th, th * 1.35], (36, 1)) * k, 9, closed=True, ref=P - P.mean(0), stuff=CLOTH, slot=4, col=C_('ffffff') * (1 - .07 * j), shape=lambda q, j=j: 1 + .13 * np.sin(4 * q + j)), ['chest', 'neck'], eps=.03)
    kn = A(.030, up(1.440), .094 * k); c = Clay(kn - .05, kn + .05, .0045); c.ball(kn, (.020, .018, .015), 0); M.add(c.part(300, stuff=CLOTH, slot=4, col=C_('ffffff') * .92), 'chest')
    for x, L in ((-.018, .085), (.020, .105)): G = np.stack([curve([kn + A(u * .4, 0, .004), kn + A(x * .6 + u, -L * .45, .022), kn + A(x + u * 1.3, -L, .020)], 6) for u in (-.013, 0, .013)], 1); G[..., 2] = np.maximum(G[..., 2], v.core.onto(G.reshape(-1, 3) * A(1, 1, 1), .012).reshape(G.shape)[..., 2]); M.add(sheet(G, .003, (0, 0, 1), stuff=CLOTH, slot=4), 'chest', eps=.03)
    # túi đeo chéo: dây từ vai phải sang hông trái
    q, _ = h.strap(v.core, [(.150, up(1.03), -.05), (.10, up(1.10), -.13), (-.03, up(1.30), -.15), (-.102, up(1.445), -.02), (-.085, up(1.33), .13), (.03, up(1.15), .14), (.150, up(1.03), .04)], .026, '4a3020', h.TR, lift=.011, n=30)
    at = p[9] + nn[9] * .040 + A(0, -.005, -.01); out = unit(nn[9] * A(1, 0, 1)); nm = dangle(h, 'tui', 'hips', at, (0, -.14, 0), 1.6, .4, .7); put(h, satchel(), nm, frame(out), at)
    h.hands(skin=SK, tris=2600); folk_pal = {str(i + 1): c for i, c in enumerate(BASE)}; h.sk.meta['pal'] = folk_pal
    at = p[31] + nn[31] * .022 + A(0, -.012, 0); R = people.Prop(h, 'gie', rag(), 'hips', frame(unit(nn[31] * A(1, 0, 1))), at)

    m = Mover(h, .02, dict(hipr=.045, shift=.020, turn=-.03, tilt=.03, feet=((.018, .045), (.012, -.03)))); C = Clips(h.sk); fr = free_arms(m)

    def arms(p, t, mode):
        fr(p, t, mode)
        if mode == 'idle': m.hand(p, 'L', (.092, 1.165 + .004 * wave(t), .205), (.95, -.75, -.25), along=(-.72, .50, .18), palm=(-.1, .12, -1), curl=.95)      # tay trái nắm dây túi
    common(m, C, arms, None, dict(stride=.64, lift=.095, bob=.027, sway=.022), dict(speed=4.2), wspeed=1.32, secs=4.4)

    def work(t):
        """Cúi lau một món đồ ngang bụng: tay trái giữ, tay phải kéo giẻ qua lại; rồi thẳng lưng, quệt trán bằng cẳng tay, cúi xuống làm tiếp."""
        rub = pulse(t, .0, .07, .60, .68); wipe = pulse(t, .68, .77, .87, .97); s_ = np.sin(TAU * 7 * t / .64) * rub if t < .64 else 0.; dn = 1 - pulse(t, .62, .72, .90, 1.)
        p = m.pose(); m.trunk(p, .05 + .21 * dn, -.05 + .05 * s_, .015 * s_, (.012, -.012 - .018 * dn, -.02 * dn), .05 * dn, .02 * s_, .03, (.05 + .20 * dn - .10 * wipe, .05 - .22 * wipe, .03 + .08 * wipe)); m.leg(p, 'L', .025, .07, yaw=.22); m.leg(p, 'R', .020, -.06, yaw=.34)
        m.hand(p, 'L', mix(A(.165, 1.02, .30), A(.150, .965, .345), dn), (.85, -.55, -.6), along=(-.55, -.05, .75), palm=(-.55, .75, .10), curl=.75)
        lo = A(-.085 + .055 * s_, 1.035, .375 + .035 * s_); hi = A(-.010 + .08 * smooth(.76, .88, t), 1.675, .225); mid = A(-.22, 1.27, .33) ; w = wipe; g = lo * (1 - w) ** 2 + 2 * w * (1 - w) * mid + hi * w * w if w > 0 else lo
        m.hand(p, 'R', g, (-.85, -.5 + .42 * w, -.5 + .5 * w), along=mix(A(.62, -.10, .70), A(.92, .28, .10), w), palm=mix(A(.18, -.98, -.05), A(.0, .15, -1), w), curl=.80); R.carry(p); return m.skirts(p)
    C.bake('work', work, 5.6); finish(h, 'thanh_nien', C)


if __name__ == '__main__': thanh_nien()
