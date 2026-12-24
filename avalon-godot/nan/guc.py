"""Cai gục và đứng dậy. die: loạng choạng, khuỵu một gối, chống vũ khí cố đứng, tay tuột khỏi cán, đổ sấp. dung_day: chống tay, chống vũ khí đứng lên.
Mỗi thế cầm một bản (die_kiem, die_nang…); die_tay là khi tay không. Gốc đứng yên ở chỗ anh gục."""
from moves import *
SECS, UP = 2.6, 1.9
HAND, SLIP, DOWN, DROP = .52, 1.62, 2.22, .12      # giây: vũ khí chạm đất, tay tuột, thân chạm đất; dao và cung rơi
PLANT = {'': ((-.29, 1.14, .46), (.02, 1, .03), (0, 0, 1)), 'kiem': ((-.20, .93, .56), (.03, -1, .07), (1, 0, 0)), 'nang': ((-.18, .97, .58), (.03, -1, .07), (1, 0, 0))}      # nắm tay, hướng vũ khí, mặt trước


def mix(p, a, b, w, mem=None):
    """Từng khớp đi từ dáng a sang dáng b. mem: nhớ chiều quay của khung trước, để khớp quay gần nửa vòng không đổi chiều giữa chừng."""
    q = Pose(p.sk); q.hold = dict(b.hold if w > .5 else a.hold)
    for n in {**a.R, **b.R}:
        x, y = a.R.get(n, np.eye(3)), b.R.get(n, np.eye(3)); v = Rotation.from_matrix(x.T @ y).as_rotvec(); r = np.linalg.norm(v)
        if mem is not None:
            if n in mem and r > 1.8 and v @ mem[n] < 0: v = v * (1 - TAU / r)
            mem[n] = v
        q.R[n] = x @ Rotation.from_rotvec(v * w).as_matrix()
    for n in {**a.t, **b.t}: q.t[n] = np.asarray(a.t.get(n, np.zeros(3))) * (1 - w) + np.asarray(b.t.get(n, np.zeros(3))) * w
    return q


def guc(m, C, N, arms, st):
    k = m.k; plant = PLANT.get(st); items = [S for S in 'LR' if m.sk.has('item' + S)]; N = list(N); f = N[10:]
    def row(bend, y, z, head, L, R, turn=0., lean=0., look=0.): return [bend, turn, lean, .0, y, z, .30 * bend, 0, head, look, *L, *R]
    LF, RF = (.05, .50, 0, 0), (f[4], f[5] - .06, 0, 1.15)
    K = row(.40, -.425, .235, .30, LF, RF)
    T = [0, .20, HAND, .80, .96, 1.30, 1.42, SLIP, SLIP + .16]
    DIE = [N, row(.34, -.07, -.05, .30, (f[0], f[1], 0, 0), (f[4], f[5], 0, .1), -.15), row(.36, -.15, .20, .10, LF, (f[4], f[5] - .06, 0, .6), .10, .05), row(.50, -.43, .235, .42, LF, RF, .05), K, row(.24, -.27, .32, -.28, LF, (f[4], f[5] - .06, 0, .85), -.06, 0, .1), row(.27, -.29, .31, -.24, LF, (f[4], f[5] - .06, 0, .9), -.08, -.04, .1), row(.56, -.415, .25, .42, LF, RF, .10), row(.62, -.43, .25, .45, LF, RF, .12)]
    HY = [1, 1, 1, .80, .76, .90, .88, .62, .45]      # tay trượt trên cán, phần của độ cao chỗ nắm
    T2 = [0, .62, .86, 1.12, 1.45, 1.72, UP]
    RISE = [K, K, row(.52, -.40, .27, .30, LF, RF), row(.40, -.27, .33, .05, LF, (f[4], f[5] - .06, 0, .85)), row(.20, -.07, .20, .05, (f[0], .34, .0, 0), (f[4], f[5], 0, .5)), row(.08, -.02, .05, .02, (f[0], f[1] + .01, 0, 0), (f[4], f[5], 0, .06)), N]
    HY2 = [.55, .55, .66, .80, 1, 1, 1]

    def lie():      # nằm sấp hơi nghiêng, đầu quay sang trái, một tay với về phía vũ khí
        p = m.pose(); p.move('hips', 0, 0, .10 * k); p.turn('hips', 1.50, .06, .16); p.turn('spine', .03, .05); p.turn('chest', .03, .06); p.turn('neck', -.08, .25); p.turn('head', -.10, .62, .05)
        p.turn('thighL', -.42, 0, .34); p.turn('shinL', .80); p.turn('footL', .55); p.turn('thighR', -.10, 0, -.10); p.turn('shinR', .10); p.turn('footR', .95)
        for S, g in (('L', 1), ('R', -1)):
            R, o = p.glob('chest'); p.move('hips', 0, 0, 0); at = o / k + (A(.30, -.02, .10) if g > 0 else A(-.30, -.03, .52)); m.hand(p, S, at, (g, .25, -.2), along=(-.25, -.05, 1) if g > 0 else (-.12, -.05, 1), palm=(0, -1, 0), curl=.35)
        return p
    B = lie(); mem = {}
    knee = lambda p: p.glob('shinR')[1]

    def bare(q, S, w, h): sk = q.sk; old = sk.was, sk.now; sk.was, sk.now = {}, {}; q.limb('arm' + S, 'fore' + S, 'hand' + S, w, h, (0, 0, -1)); sk.was, sk.now = old      # không nhớ khung trước: cùng chỗ thì cùng dáng

    def seen(p, S):      # một cánh tay nhìn từ ngực: chỗ cổ tay, hướng khuỷu, chiều bàn tay, và phần xoay quanh trục mà limb không biết
        G, o = p.glob('chest'); w = p.glob('hand' + S); e = p.glob('fore' + S)[1]; sh = p.glob('arm' + S)[1]; q = Pose(p.sk); q.R, q.t = dict(p.R), dict(p.t); d = unit(w[1] - sh); h = e - sh; h = unit(h - d * (h @ d)); bare(q, S, w[1], h); return G.T @ (w[1] - o), G.T @ h, G.T @ w[0], [q.R[n + S].T @ p.R[n + S] for n in ('arm', 'fore')]

    def half(x, y, s): return x @ Rotation.from_rotvec(Rotation.from_matrix(x.T @ y).as_rotvec() * s).as_matrix()

    def arm(q, a, S, s):      # tay đi thẳng từ chỗ này tới chỗ kia trước ngực; trộn từng khớp thì khuỷu hất qua đầu
        x, y = seen(a, S), seen(B, S); G, o = q.glob('chest'); g = 1 if S == 'L' else -1; w = x[0] + (y[0] - x[0]) * s + A(g * .07, 0, .15) * k * np.sin(PI * s); el = unit(x[1] * (1 - s) + y[1] * s + A(g * .5, -.2, 0) * np.sin(PI * s)); H = G @ half(x[2], y[2], s)
        bare(q, S, o + G @ w, G @ el)
        for i, n in enumerate(('arm', 'fore')): q.R[n + S] = q.R[n + S] @ half(x[3][i], y[3][i], s)
        q.face('hand' + S, H)

    def ground(p, a, s):      # gối phải là bản lề: thân đổ ra trước quanh nó
        q = mix(p, a, B, s, mem.setdefault('B', {})); q.t['hips'] = np.asarray(q.t.get('hips', np.zeros(3)), float); k0 = knee(a); to = A(k0[0], k0[1] * (1 - s) + .062 * k * s, k0[2]); q.t['hips'] = q.t['hips'] + (to - knee(q)); y = q.glob('hips')[1][1]; low = .125 * k
        q.t['hips'][1] += .5 * (low - y + np.hypot(low - y, .02 * k)) * smooth(0, .3, s)
        for S in 'LR': arm(q, a, S, s)
        q.R['shinL'] = q.R.get('shinL', I3) @ eul(.95 * pulse(s, .02, .35, .60, .97), 0, 0)      # bàn chân trước nhấc lên rồi mới đưa ra sau, không kéo lê trên đất
        def lift(b, n, want, then):      # xoay xương b quanh khớp của nó cho điểm n không thấp hơn want; các khớp sau giữ hướng
            G, h = q.glob(b); d = n - h; l = np.linalg.norm(d); d = d / l
            if n[1] >= want: return
            H = q.glob(then)[0] if then else None; y0 = np.arcsin(np.clip(d[1], -1, 1)); y1 = np.arcsin(np.clip((want - h[1]) / l, -1, 1)); q.face(b, rot(unit(np.cross(d, (0, 1, 0))), y1 - y0) @ G)
            if then: q.face(then, H)
        for S in 'LR':      # gối, cổ chân, mũi chân không chui xuống đất
            lift('thigh' + S, q.glob('shin' + S)[1], .060 * k, 'shin' + S); lift('shin' + S, q.glob('foot' + S)[1], .078 * k, 'foot' + S); R, o = q.glob('toe' + S); lift('foot' + S, o + R @ (A(0, -.022, .062) * k), .004 * k, None); R, o = q.glob('toe' + S); lift('foot' + S, o, .026 * k, None)
        return q

    def stand(v, w, hy, slip=0.):      # w: 0 cầm như thường, 1 chống xuống đất; slip: tay đã tuột khỏi chuôi, rơi ra trước
        def body():
            p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], 0, (v[8], v[9], 0)); m.leg(p, 'L', v[10], v[11], v[12], v[13], .2); m.leg(p, 'R', v[14], v[15], v[16], v[17], .3); return p
        sk = m.sk; keep = sk.was, sk.now; sk.was, sk.now = mem.get('wa', {}), {}; a = body(); arms(a, 0, 'idle'); mem['wa'] = sk.now; sk.was, sk.now = mem.get('wb', {}), {}; b = body(); R, o = b.glob('chest')      # hai dáng, mỗi dáng nhớ khung trước của mình
        if plant:
            g, u, fr = plant; u_ = unit(A(*u)); g = A(*g); at = g * A(1, hy, 1) if st == '' else g + A(-.08, -.34, .10) * slip; m.grip(b, 'R', at, u_, fr, elbow=(-.8, -.2, -.5)); set_down(b, 'R', aim((0, 0, 1), (0, -1, 0), u_, unit(A(*fr) - u_ * (A(*fr) @ u_))), g * k)
        else: kn = b.glob('shinL')[1] / k; m.hand(b, 'R', kn + A(-.03, .10, .02), (-.9, .1, -.5), along=(.65, -.15, .75), palm=(0, -1, -.1), curl=.55)
        m.hand(b, 'L', (o + R @ (A(.03, -.10, .20) * k)) / k, (.9, -.3, -.4), along=(-.95, -.10, .15), palm=(-.1, 0, -1), curl=.45)
        mem['wb'] = sk.now; sk.was, sk.now = keep; return mix(a, a, b, w, mem.setdefault('A', {}))

    def topple(s):      # vũ khí đổ quanh chỗ nó chạm đất, ra trước và sang phải
        g, u, fr = plant; u = unit(A(*u)); fr = A(*fr); g = A(*g) * k; to = unit(A(-.42, 0, 1)) if st == '' else unit(A(-1, 0, .25)); G = aim((0, 0, 1), (0, -1, 0), u, unit(fr - u * (fr @ u))); up = u if u[1] > 0 else -u; c = g - up * (g[1] / up[1]); x = unit(np.cross(up, to)); a = np.arccos(np.clip(up @ to, -1, 1)) * s; Q = rot(x, a); return Q @ G, c + Q @ (g - c) + A(0, .035 * k * s, 0)

    def die(t):
        if t == 0: mem.clear()
        x = t * SECS; v = np.array(kf(min(x, SLIP + .16), T, DIE)); w = smooth(.10, HAND, x); p = stand(v, w, float(kf(min(x, SLIP + .16), T, HY)), float(smooth(SLIP - .10, SLIP + .16, x)))
        if not plant:      # vật cầm tuột khỏi tay ngay khi trúng đòn, trước khi tay ôm bụng
            for S in items:
                if x <= DROP: die.at[S] = p.glob('item' + S)
        s = np.clip((x - SLIP) / (DOWN - SLIP), 0, 1) ** 1.9; bounce = .020 * np.sin(PI * np.clip((x - DOWN) / .20, 0, 1))
        p = m.skirts(p)
        if s > 0: p = ground(p, p, s); p.t['hips'][1] += bounce * k; above(m, p)
        if plant and x >= HAND: q = np.clip((x - SLIP - .06) / .62, 0, 1) ** 2; set_down(p, 'R', *topple(q - .03 * np.sin(PI * np.clip((x - SLIP - .68) / .18, 0, 1))))
        if not plant and x > DROP:
            for S in items:
                G, o = die.at[S]; e = np.clip((x - DROP) / .44, 0, 1); d = G @ A(0, 0, 1); flat = unit(d * A(1, 0, 1)); G2 = aim_(d, flat) @ G; g = 1 if S == 'L' else -1; to = A(o[0] + g * .22 * k, .035 * k, o[2] + .10 * k); r = Rotation.from_matrix(G2 @ G.T).as_rotvec(); set_down(p, S, rot(unit(r), np.linalg.norm(r) * e) @ G if np.linalg.norm(r) > 1e-4 else G, A(o[0] + (to[0] - o[0]) * e, o[1] + (to[1] - o[1]) * e * e, o[2] + (to[2] - o[2]) * e))
        return p
    die.at = {}

    def up(t):
        if t == 0: mem.clear()
        x = t * UP; v = np.array(kf(x, T2, RISE)); w = 1 - smooth(1.22, UP, x); p = m.skirts(stand(v, w, float(kf(x, T2, HY2)))); s = 1 - smooth(.10, .62, x)
        if s > 0: p = ground(p, p, s); above(m, p)
        q = pulse(x, .06, .22, .48, .66)      # tay trái đẩy đất
        if q > 0: c = Pose(m.sk); c.R, c.t, c.hold = dict(p.R), dict(p.t), dict(p.hold); kn = knee(p) / k; m.hand(c, 'L', (.27, .085, kn[2] + .47), (.9, .4, -.3), along=(.1, -.16, 1), palm=(0, -1, 0), curl=.12); p = mix(p, p, c, q)
        if plant and x < 1.22: set_down(p, 'R', *topple(1 - smooth(.18, .66, x)))
        return p
    return die, up


def bake(m, C, arms, st=''):
    o = m.o; f = o.get('feet', ((.012, .02), (.012, -.03))); N = (o.get('bend', 0), o.get('turn', 0) + .009, -.005, .005 + o.get('shift', .012), -.010, o.get('hipz', 0), 0, o.get('hipy', 0), o.get('nod', 0), .067 + o.get('looky', 0), f[0][0], f[0][1], 0, 0, f[1][0], f[1][1], 0, 0)      # khoảnh khắc đầu của idle
    die, up = guc(m, C, N, arms, st); tail = '_' + st if st else ''; C.bake('die' + tail, die, SECS, False); C.bake('dung_day' + tail, up, UP, False)
