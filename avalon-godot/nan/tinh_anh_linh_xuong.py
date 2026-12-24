"""Lão Gặt Xương: đầu đàn lính xương. Bộ xương to gù bốn tay, lưỡi hái rèn từ gươm gãy, lưng gùi bó xương gặt được."""
from tinh_anh import *
from beasts import _orb
import beasts_men
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)


def renorm(p): n = normals(p.v, p.f); p.n = n if (n * p.n).sum() > 0 else -n; return p


_old = beasts_men.longbone


def longbone(*a, **k): p = _old(*a, **k); p.n = -p.n if ((p.v - p.v.mean(0)) * p.n).sum() < 0 else p.n; return p   # hàm gốc trả pháp tuyến quay vào trong, xương bị đen


def small_skull(r=.1, tris=500, seed=0, slot=6, col=(1, 1, 1), jaw=True):
    """Đầu lâu nhỏ, mặt nhìn +z, tâm sọ ở gốc, r là nửa bề rộng."""
    c = Clay((-1.3, -1.7, -1.5), (1.3, 1.25, 1.5), .062 if tris < 900 else .042); c.ball((0, 0, -.12), (.95, .98, 1.18), 0); c.ball((0, -.22, .55), (.78, .62, .58), .3); c.cone((0, -.65, .60), (0, -.98, .78), .46, .36, .2)
    if jaw: c.path(curve([(-.72, -.60, .10), (-.60, -1.20, .30), (0, -1.45, .82), (.60, -1.20, .30), (.72, -.60, .10)], 12), [.15] * 12, .1)
    c.ball((.36, -.28, 1.02), (.27, .24, .42), .05, '-', sym=True); c.cone((0, -.50, 1.0), (0, -.72, 1.25), .06, .15, .04, '-'); c.ball((.85, -.35, .35), (.2, .3, .3), .1, '-', sym=True); p = c.part(tris, stuff=BONE, slot=slot, col=np.asarray(col, float)); d = np.min([np.linalg.norm((p.v - A(g * .36, -.28, .9)) * A(1, 1, .7), axis=1) for g in (1, -1)], 0); p.col *= (.15 + .85 * smooth(.20, .36, d))[:, None]; p.col *= (.3 + .7 * smooth(.10, .22, np.linalg.norm(p.v - A(0, -.62, 1.05), axis=1)))[:, None]; p.col *= (.8 + .35 * fbm(p.v + seed, 2.2))[:, None]; return p.map(None, (0, 0, 0), r)


def fist(p0, R, g, slot=6, r=.018, s=1.):
    """Bàn tay xương nắm chặt một cán dọc trục z cục bộ. p0: tâm cán; cổ tay ở phía -x của R (trục x của R là hướng cẳng tay)."""
    q = []; w = A(-.105, 0, 0) * s
    for i in range(4):
        z = (i - 1.5) * .030 * s; a = np.radians([200, 120, 40, -40, -110]); rr = (.026 * s + r); P = np.stack([np.cos(a) * rr, np.sin(a) * rr * g, np.full(5, z)], 1); P[0] = A(-.052 * s, .012 * s * g, z); q.append(longbone(w + A(.012, 0, z * .5), P[0], .0074 * s, 6, slot=slot)); q += [longbone(P[j], P[j + 1], (.0072 - .0008 * j) * s, 6, slot=slot, knob=1.6) for j in range(4)]
    q += [longbone(w + A(.015, 0, .03 * s), A(-.02 * s, -.030 * s * g, .055 * s), .0076 * s, 6, slot=slot), longbone(A(-.02 * s, -.030 * s * g, .055 * s), A(.035 * s, -.020 * s * g, .050 * s), .0066 * s, 6, slot=slot)] + [_orb(w + A(0, .010 * (i % 2), (i - 1) * .020) * s, .016 * s, 8, (1, 1, 1), stuff=BONE, slot=slot, col=(.9,) * 3) for i in range(3)]
    return join(q).map(R, p0)


class Reaper(Mover):
    """Người bốn tay: hai tay phụ có đốt ax, bx, cx, ix."""
    sit = .055

    def low(s, p, S, goal, shaft, front=(0, 0, 1), elbow=None):
        g = 1 if S == 'L' else -1; goal = A(*goal) * s.k; u = unit(A(*shaft)); d = s.low_d * A(g, 1, 1); off = s.sk.off('ix' + S); w = goal.copy(); el = elbow or (g * .8, -.5, -.6)
        for _ in range(4): p.limb('ax' + S, 'bx' + S, 'cx' + S, w, el, (0, 0, -1)); G, _q = p.glob('bx' + S); n = G @ d; n = unit(n - u * (n @ u) + 1e-6); GH = aim((0, 0, 1), d, u, n); w = goal - GH @ off
        p.face('cx' + S, GH); p.face('ix' + S, aim((0, 0, 1), (0, -1, 0), u, A(*front))); return p

    def trunk(s, p, x=0., y=0., z=0., hip=(0, 0, 0), *a, **k): return super().trunk(p, x, y, z, (hip[0], hip[1] - s.sit, hip[2]), *a, **k)

    def both(s, p, a, d, f, e=None, el=None, join=1., free=None):
        """Tay phải nắm lưỡi hái ở a, cán theo d, lưỡi chĩa về f; tay trái đỡ cách tay phải chừng e dọc cán (join: 0 buông, 1 nắm). Với không tới thì trượt dọc cán, rồi kéo cả cán lại gần."""
        d = unit(A(*d)); a = A(*a).copy(); el = el or (-.8, -.35, -.8); G = lambda q, S, g, **k: s.grip(q, S, g, d, f, elbow=(g_[S], -.35, -.75), **k); g_ = dict(L=.8, R=-.8)
        if e is not None and join > 0:
            sh = p.up('armL')[1] / s.k; sh = p.glob('armL')[1] / s.k; es = np.linspace(.13, .46, 34); far = .585; dist = np.linalg.norm(a + d * es[:, None] - sh, axis=1); cost = np.maximum(dist - far, 0) ** 2 * 60 + (es - e) ** 2; w = np.exp(-(cost - cost.min()) * 900); e = float((w * es).sum() / w.sum()); v = a + d * e - sh; L = np.linalg.norm(v); a = a - v / L * max(L - far, 0) * join
        s.grip(p, 'R', a, d, f, elbow=el)
        if e is not None:
            t = a + d * e; N = ['armL', 'foreL', 'handL', 'fingL', 'fing2L', 'thumbL']
            if join < 1: free(p); old = {b: p.R[b] for b in N}
            if join > 0: s.grip(p, 'L', t, d, f, own=False, elbow=(.8, -.35, -.7)); x = np.linalg.norm(p.glob('itemL')[1] - t * s.k); s.miss.append(x if join > .95 else 0.)
            else: s.miss.append(0.)
            if 0 < join < 1:
                for b in N: p.R[b] = blend(old[b], p.R[b], join)
        return p


def scythe(k):
    """Lưỡi hái dựng dọc trục y, lưỡi vươn về +z. Tay phải ở gốc. Cán là một cột sống, lưỡi là sáu mảnh gươm tán đinh."""
    q = []; lo, hi = -.90 * k, 1.02 * k; bend = lambda y: .035 * k * np.sin(y / k * 2.6)
    ys = np.linspace(lo, hi, 22); q.append(tube(np.stack([0 * ys, ys, bend(ys)], 1), .0135 * k, 7, stuff=WOOD, col=hexc('3a2c20')))
    for i, y in enumerate(np.arange(lo + .03 * k, hi, .073 * k)):
        if abs(y) < .075 * k or abs(y - .36 * k) < .075 * k: continue
        s = k * (1.38 - .25 * abs(i % 5 - 2) / 2); q.append(join([lathe([(.012, -.022), (.019, -.022), (.0165, 0), (.020, .022), (.012, .022)], 9, stuff=BONE, slot=6, col=(.94 - .1 * (i % 3 == 0),) * 3), horn([(0, .004, -.012), (0, -.004, -.034), (0, -.022, -.050)], .0088, 5, 5, col=(1, 1, 1))] + [horn([(g * .012, .002, -.004), (g * .036, .0, -.014)], .0070, 4, 5, col=(1, 1, 1)) for g in (1, -1)]).map(rot(Y, .25 * np.sin(i * 1.3)), (0, y, bend(y)), s))
    for y0 in (0, .36 * k): t = np.linspace(0, 1, 34); q.append(tube(np.stack([np.cos(t * TAU * 7) * .017 * k, y0 + (t - .5) * .14 * k, bend(y0) + np.sin(t * TAU * 7) * .017 * k], 1), .0075 * k, 5, stuff=LEATHER, col=hexc('4a2f20')))
    q.append(horn([(0, lo + .02, bend(lo)), (0, lo - .05 * k, bend(lo)), (0, lo - .10 * k, bend(lo))], .020 * k, 7, 7, slot=3, stuff=METAL, col=(.7, .68, .66)))
    # lưỡi: cung cong, chia mảnh
    c0 = A(hi - .035 * k, bend(hi)); arc = curve([(0, c0[0], c0[1] - .10 * k), (0, c0[0] + .10 * k, c0[1] + .16 * k), (0, c0[0] + .095 * k, c0[1] + .50 * k), (0, c0[0] - .07 * k, c0[1] + .84 * k), (0, c0[0] - .40 * k, c0[1] + 1.08 * k)], 60); T = unit(np.gradient(arc, axis=0)); N_ = np.stack([0 * T[:, 0], -T[:, 2], T[:, 1]], 1); N_ = np.where(N_[:, 1:2] > 0, -N_, N_); w = np.interp(np.linspace(0, 1, 60), [0, .12, .45, .8, 1], [.075, .125, .115, .070, .004]) * k; g = np.random.default_rng(5); cut = [0, 11, 21, 31, 41, 50, 59]
    for i in range(6):
        a, b = max(cut[i] - 2, 0), min(cut[i + 1] + 2, 59); n = np.linspace(a, b, 7).astype(int); up_, dn = arc[n], arc[n] + N_[n] * w[n][:, None]; j = g.uniform(-.010, .012, 7) * k * (i < 5); dn = dn + N_[n] * (j * np.r_[1, 1, 1, 1, 1, 1, .3])[:, None]; o = np.concatenate([up_, dn[::-1]]); m = slab(np.stack([o[:, 2], o[:, 1]], 1), .013 * k, .0055 * k, stuff=METAL, slot=3, col=(.86 + .10 * (i % 2),) * 3).map(rot(Y, -PI / 2)); m.v[:, 0] += (.0045 if i % 2 else -.0045) * k; m.col = m.col * (.70 + .5 * fbm(m.v + i, 7))[:, None]; q.append(m)
        if i: [q.append(orb_((0, *(arc[cut[i]] * (1 - h) + (arc[cut[i]] + N_[cut[i]] * w[cut[i]]) * h)[1:]), A(.015, .0085, .0085) * k, 7, stuff=METAL, col=hexc('6a4a30'), edge=.5)) for h in (.28, .72)]
    e = arc + N_ * (w * .985)[:, None]; q.append(tube(e[3:58], .0030 * k, 4, stuff=GLOW, slot=5, glow=.34)); y = c0[0]
    q.append(tube(np.stack([np.cos(np.linspace(0, TAU * 5, 40)) * .024 * k, y + np.linspace(-.05, .05, 40) * k, bend(hi) + np.sin(np.linspace(0, TAU * 5, 40)) * .024 * k], 1), .0095 * k, 5, stuff=CLOTH, col=hexc('7a6242'))); q.append(small_skull(.052 * k, 520, 0, 6, (.9, .86, .8)).map(rot(Y, PI), (0, y + .03 * k, bend(hi) - .055 * k))); return join(q)


def sickle(k):
    a = np.linspace(-.5, 2.75, 14); R_ = .125 * k; P = np.stack([0 * a, .17 * k + R_ - np.cos(a) * R_ * 1.05, np.sin(a) * R_], 1); P[0] = A(0, .10 * k, 0); w = np.interp(np.linspace(0, 1, 14), [0, .3, .7, 1], [.012, .030, .026, .003]) * k; T = unit(np.gradient(P, axis=0)); ref = np.cross(T, X); b = tube(P, np.stack([w, np.full(14, .0055 * k)], 1), 8, ref=ref, shape=lambda b: 1 / (abs(np.cos(b)) + abs(np.sin(b))), stuff=METAL, slot=3, col=(.9, .88, .86), edge=.4); return join([b, longbone((0, -.13 * k, 0), (0, .13 * k, 0), .017 * k, 8), orb_((0, .12 * k, 0), .022 * k, 9, stuff=METAL, slot=3, col=(.7,) * 3)])


@ta
def linh_xuong():
    h = Human(2.80, wide=1.22, limb=1.05, headk=1.62, leg=.98, seed=71, full=False); k, up, J, M, sk, hk = h.k, h.up, h.J, h.M, h.sk, h.hk; g = np.random.default_rng(3); B = lambda c=1.: dict(stuff=BONE, slot=6, col=(c, c, c)); q_ = 1.28; ww = h.wide
    # ---- xương thêm: hai tay phụ
    ld = unit(A(.66, -.75, 0)); a0 = A(.135 * ww * k, up(1.215), .010 * k); e0 = a0 + ld * .235 * k; h0 = e0 + ld * .225 * k; g0 = h0 + ld * .105 * k * .80
    for S, s in (('L', 1), ('R', -1)):
        m = A(s, 1, 1); sk.add('ax' + S, 'chest', a0 * m, e0 * m, .04 * k); sk.add('bx' + S, 'ax' + S, e0 * m, h0 * m, .03 * k); sk.add('cx' + S, 'bx' + S, h0 * m, g0 * m, .03 * k); sk.add('ix' + S, 'cx' + S, g0 * m)
    pad(sk, M)
    # ---- đầu
    n0 = len(M.parts); skull(h, tris=3400); boneeyes(h, .0112, .070, 1.25); h.onhead(orb_((0, .121, .043), A(.054, .0175, .032), 14, stuff=GLOW, slot=5, glow=1.1)); [h.onhead(deep_eye((s * .0325, .119, .086), (s * .20, .30, 1), .0195, .10, 1.6, flat=(1.05, .95))) for s in (1, -1)]   # khối sáng to trong sọ: nhìn từ xa mắt vẫn còn
    H_ = J['head']
    for p in M.parts[n0:]:
        v = (p.v - H_) / hk; y = v[:, 1]; p.col = p.col * (.12 + .88 * smooth(.6, 1.15, np.hypot(v[:, 0] / (.0125 + .25 * np.clip(.098 - y, 0, .03)), (y - .086) / .020)))[:, None] if p is M.parts[n0] else p.col; v[:, 1] = np.where(y < .100, .100 + (y - .100) * 1.42, y); v[:, 2] += .012 * smooth(.09, .02, y); v[:, 0] *= 1 - .10 * smooth(.10, .02, y); v[:, 1] += .010 * smooth(.02, .06, v[:, 0]) * smooth(.12, .15, y); p.v = v * hk + H_; renorm(p)
    ch = lambda P, r=.0042, **kw: tube(P, r, 5, **{**dict(stuff=BONE, col=hexc('1c1512')), **kw}); h.onhead(ch([(.030, .232, .040), (.036, .205, .066), (.030, .186, .071), (.041, .165, .074)], .0030))
    # nón sắt rách: vành trước bị cắn mất một mảng, thấy mặt
    prof = [(0, .310), (.10, .262), (.20, .214), (.262, .186), (.270, .186), (.268, .192), (.20, .226), (.12, .266), (.055, .306), (.024, .345), (0, .352)]; ht = lathe(prof, 56, stuff=METAL, slot=3, col=(.80, .76, .72)); a = np.arctan2(ht.v[:, 0], ht.v[:, 2]); r = np.hypot(ht.v[:, 0], ht.v[:, 2]); lim = .270 - .135 * smooth(.95, .35, np.abs(a + .10)) * (1 + .12 * np.sin(a * 17)) - .085 * np.exp(-((np.abs(a) - 2.2) / .13) ** 2) * (a > 0) - .06 * np.exp(-((a + 1.75) / .10) ** 2) - .012 * np.abs(np.sin(a * 9 + 1)); rr = np.minimum(r, lim + (r - .262) * .0); f = rr / np.maximum(r, 1e-6); ht.v[:, 0] *= f; ht.v[:, 2] *= f; ht.v[:, 1] += (r - rr) * .46 + .018 * smooth(.12, .27, rr) * np.sin(a * 3 + 1) - .022 * smooth(.16, .27, rr) * (np.abs(a) > 1.3); ht.col *= (.62 + .6 * fbm(ht.v, 14))[:, None]; renorm(ht); T_ = lambda p: p.map(None, (0, -.19, 0)).map(rot(X, -.13), (0, .196, -.012)); h.onhead(T_(ht))
    h.onhead(T_(join([orb_((np.sin(w_) * .150, .254, np.cos(w_) * .150), A(.009, .007, .009), 7, stuff=METAL, slot=3, col=(.6,) * 3) for w_ in np.arange(10) / 10 * TAU + .3]))); h.onhead(T_(tube(np.stack([np.sin(np.arange(30) / 30 * TAU) * .118, np.full(30, .270), np.cos(np.arange(30) / 30 * TAU) * .118], 1), np.tile([.010, .006], (30, 1)), 7, ref=np.tile(Y, (30, 1)), closed=True, stuff=CLOTH, slot=4, col=(.9,) * 3)))
    # râu rơm bện đốt ngón tay
    bt = H_ + A(0, -.030, .078) * hk; bc = sk.chain('beard', 'jaw', [bt, bt + A(0, -.095, .020) * hk, bt + A(0, -.20, .015) * hk], .02, stiff=.8, drag=.35, grav=1.2, kind='hang'); pad(sk, M); n = 46; an = g.uniform(-1.15, 1.15, n); r0 = np.stack([np.sin(an) * .034, .030 - .012 * np.cos(an) + g.uniform(-.004, .01, n), .050 + np.cos(an) * .030], 1); L = g.uniform(.11, .20, n) * (.6 + .5 * np.cos(an)); q = locks(r0 * hk + H_, np.stack([np.sin(an) * .35, -1 + 0 * an, .35 * np.cos(an)], 1), L * hk, .0075 * hk, .5, 4, 4, (0, -1, 0), .3, .05, 4, col=(1.25, 1.15, 1.0), slot=2, stuff=HAIR, vary=.25); M.add(q, w=along(sk, q, bc, np.clip((bt[1] - q.v[:, 1]) / (.20 * hk), 0, 1), 'jaw'))
    # ---- cột sống
    ys = np.linspace(up(.95), H_[1] + .02, 18); zz = np.interp(ys, [up(.95), up(1.06), up(1.21), up(1.38), up(1.47), up(1.60)], np.array([-.045, -.030, -.055, -.070, -.045, -.020]) * k)
    for y, z in zip(ys, zz): s = np.interp(y, [up(.95), up(1.55)], [1.40, .95]); M.add(join([lathe([(0, -.0140), (.018 * s, -.0140), (.021 * s, -.009), (.0165 * s, 0), (.021 * s, .009), (.018 * s, .0140), (0, .0140)], 10, **B()).map(None, (0, y, z), k), horn([(0, y, z - .012 * k), (0, y - .010 * k, z - .045 * s * k), (0, y - .030 * k, z - .062 * s * k)], .0085 * k, 6, 6, col=(1, 1, 1))] + [longbone((0, y, z - .008 * k), (g_ * .036 * s * k, y + .002, z - .022 * k), .0050 * k, 6) for g_ in (1, -1)]), ['hips', 'spine', 'chest', 'neck'], eps=.03)
    # ---- lồng ngực: vài xương gãy cụt
    for i in range(10):
        for s in (1, -1):
            y0 = up(1.410) - i * .0285 * k; w = np.interp(i, [0, 2, 5, 9], [.085, .138, .168, .125]) * k; dz = np.interp(i, [0, 3, 9], [.075, .125, .110]) * k; end = np.interp(i, [0, 6, 7, 9], [2.85, 2.74, 2.30, 1.55]); br = (s, i) in ((-1, 3), (-1, 4), (1, 6)); end = end * (.60 if br else 1); a = np.linspace(.18, end, 17); P = np.stack([np.sin(a) * w * s, y0 - .055 * k * (a / PI) ** 1.2 + (.055 * k * smooth(2.1, 2.8, a)), -.004 * k - np.cos(a) * dz], 1); P[0] = A(.012 * s, y0 + .006, np.interp(y0, ys, zz) - .008); r = np.stack([np.linspace(.0062, .0060 if not br else .003, 17) * k, np.linspace(.0125, .0092 if not br else .003, 17) * k], 1); M.add(tube(P, r, 7, ref=np.stack([np.sin(a) * s, 0 * a, -np.cos(a)], 1), **B(1 - .03 * i)), ['chest', 'spine'], eps=.06)
    st = Clay(A(-.05, 0, .05) * k + A(0, up(1.14), 0), A(.05, 0, .17) * k + A(0, up(1.45), 0), .0045 * k); st.cone((0, up(1.41), .092 * k), (0, up(1.21), .124 * k), .021 * k, .015 * k, 0, flat=(1.2, 1, .5)); st.ball((0, up(1.40), .092 * k), A(.034, .026, .013) * k, .01); M.add(st.part(600, **B()), 'chest', soft=0); M.add(longbone((.020 * k, up(1.415), .088 * k), J['arm'] + A(-.006, .030, .004) * k, .0100 * k), ['chest', 'claviL'], mirror=True, eps=.03)
    sc = np.array([[A((.055 + .085 * v * (1 - .55 * u)) * ww, 0, -.108 - .012 * np.sin(v * PI) + .012 * u) * k + A(0, up(1.405) - .16 * u * k, 0) for v in np.linspace(0, 1, 6)] for u in np.linspace(0, 1, 7)]); M.add(sheet(sc, .010 * k, (0, 0, -1), **B(.95)), ['chest', 'claviL'], mirror=True, eps=.05)
    # hạt lửa trong ngực, bọc rơm
    M.add(orb_((.02 * k, up(1.27), .02 * k), A(.034, .046, .034) * k, 12, stuff=GLOW, slot=5, glow=1.), 'chest', soft=0); hs = locks(np.tile(A(.02 * k, up(1.215), .02 * k), (22, 1)) + g.normal(size=(22, 3)) * A(.022, .005, .022) * k, g.normal(size=(22, 3)) * A(.9, .3, .9) + A(0, .9, 0), .115 * k, .0045 * k, .5, 5, 4, (0, 1, 0), .35, .1, 2, col=(.9, .8, .7), slot=2, stuff=HAIR); M.add(hs, 'chest', soft=0)
    # ---- chậu
    pv = Clay(A(-.20, 0, -.13) * k + A(0, up(.79), 0), A(.20, 0, .13) * k + A(0, up(1.05), 0), .0058 * k); V = lambda x, y, z: A(x * k, up(y), z * k); pv.ball(V(.080, .985, -.030), A(.068, .070, .019) * k, .0, turn=rot((0, 1, 0), .55) @ rot((1, 0, 0), -.25), sym=True); pv.path(curve([V(.020, .955, -.066), V(.095, .990, -.045), V(.138, 1.010, .015), V(.120, .965, .068)], 10), [.0145 * k] * 10, .02, sym=True); pv.path(curve([V(.090, .905, .01), V(.052, .875, .058), V(0, .880, .070)], 8), [.0135 * k] * 8, .016, sym=True); pv.path(curve([V(.090, .910, .0), V(.058, .845, -.010), V(.030, .870, .045)], 8), [.0125 * k] * 8, .016, sym=True); pv.ball(V(.092, .900, 0), (.031 * k,) * 3, .02, sym=True); pv.cone(V(0, .965, -.062), V(0, .880, -.050), .036 * k, .014 * k, .02, flat=(1, 1, .5)); M.add(pv.part(2600, **B()), 'hips', soft=0)
    # ---- tay chân
    a_, f_, h_ = J['arm'], J['fore'], J['hand']; K = lambda *v: A(*v) * k; lb = lambda a, b, r, bone, c=1., n=9: M.add(longbone(a, b, r * k * q_, n, col=(c, c, c)), [bone], mirror=True, soft=0)
    lb(a_, f_, .0125, 'armL'); M.add(_orb(a_, .024 * k, 10, (1, 1, 1), **B()), 'armL', mirror=True, soft=0); lb(f_ + K(0, 0, .009), h_ + K(0, 0, .007), .0090, 'foreL'); lb(f_ + K(.003, .004, -.010), h_ + K(0, 0, -.008), .0080, 'foreL', .95); lb(a0, e0, .0105, 'axL', .92); M.add(_orb(a0, .021 * k, 9, (1, 1, 1), **B(.92)), 'axL', mirror=True, soft=0); lb(e0 + K(0, 0, .008), h0 + K(0, 0, .006), .0076, 'bxL', .92); lb(e0 + K(.002, .003, -.008), h0 + K(0, 0, -.007), .0068, 'bxL', .88); M.add(longbone(K(.03, 0, -.05) + A(0, up(1.24), 0), a0, .0105 * k), 'chest', mirror=True, soft=0)
    t_, s_, o_ = J['thigh'], J['shin'], J['foot']; lb(t_ + K(.010, 0, 0), s_ + K(0, .014, 0), .0172, 'thighL'); M.add(_orb(t_ + K(-.003, .004, 0), .027 * k, 11, (1, 1, 1), **B()), 'thighL', mirror=True, soft=0); M.add(_orb(s_ + K(0, .004, .030), .025 * k, 10, (1, 1.1, .6), **B(1.05)), 'shinL', mirror=True, soft=0); lb(s_ + K(-.005, -.010, .005), o_ + K(-.005, 0, .005), .0150, 'shinL'); lb(s_ + K(.022, -.018, -.006), o_ + K(.018, -.003, -.005), .0078, 'shinL', .95)
    ft = [_orb(o_ + K(0, -.040, -.030), .028 * k, 9, (1, .9, 1.4), **B()), _orb(o_ + K(0, -.018, .022), .026 * k, 9, (1.1, .9, 1.2), **B())]; ft2 = []
    for i in range(5): x = (i - 2) * .018; c = J['toe'] + K(x * 1.15, -.004, -.004 - abs(i - 1) * .006); ft.append(longbone(o_ + K(x * .7, -.030, .035), c, .0072 * k, 6)); ft2.append(horn([c, c + K(x * .2, .008, .030), c + K(x * .35, -.012, .064 - abs(i - 1) * .008)], .0098 * k, 8, 6, col=(.8, .78, .75)))
    M.add(join(ft), 'footL', mirror=True, soft=0); M.add(join(ft2), 'toeL', mirror=True, soft=0); beasts_men.longbone = longbone; bonehand(h, .9, r=1.55); beasts_men.longbone = _old
    for S, s in (('L', 1), ('R', -1)): d = ld * A(s, 1, 1); M.add(fist(g0 * A(s, 1, 1), np.stack([d, np.cross(Z, d), Z], 1), s, s=.80 * k, r=.017 * k), 'cx' + S, soft=0)
    # ---- giáp vai phải còn sót, đinh rỉ
    for i in range(3):
        m_ = J['arm'] * A(-1, 1, 1) + (h.d * A(-1, 1, 1)) * (.046 * i - .004) * k + K(0, .012, 0); w = np.linspace(-1.9, 1.9, 12); q = np.linspace(0, 1, 4); d = h.d * A(-1, 1, 1); o = unit(A(-.766, .643, 0)); rr = (.082 - .005 * i) * k; G = np.stack([m_ + o * 0 + d * (.052 * k * e) + (o * np.cos(w)[:, None] + Z * np.sin(w)[:, None]) * (rr + .010 * k * e) for e in q]); pt = sheet(G, .008 * k, unit(G - m_), stuff=METAL, slot=3, col=(.80, .74, .70)); pt.col *= (.65 + .55 * fbm(pt.v, 9))[:, None]; M.add(pt, ['claviR', 'armR'] if i == 0 else ['armR'], eps=.03)
    # ---- áo tơi rơm trên vai
    parts = []
    for row, (y, rx, rz, n, L) in enumerate(((1.300, .262, .165, 80, .27), (1.375, .232, .140, 84, .27), (1.440, .150, .095, 60, .25))):
        a = np.linspace(.62, TAU - .62, n) + g.normal(size=n) * .03; o = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); r0 = o * A(rx, 0, rz) * k + np.stack([0 * a, up(y) + .028 * k * np.sin(a) ** 2 * (row < 2) + g.normal(size=n) * .006, 0 * a - .012 * k], 1); d = o * .95 + A(0, -.40 - .12 * row, 0) + g.normal(size=(n, 3)) * .16; parts.append(locks(r0, d, L * k * g.uniform(.72, 1.15, n), .0165 * k, .20, 3, 4, (0, -1, 0), .30, .03, row, col=(1.0 + .12 * row, .95 + .10 * row, .85 + .08 * row), slot=2, stuff=HAIR, norm=o, vary=.30))
    ps = join(parts); M.add(ps, ['chest', 'claviL', 'claviR'], eps=.05, soft=4); chs = []
    for i, w in enumerate((-1.75, 1.75, 3.14)): o = A(np.sin(w), 0, np.cos(w)); a = o * K(.24, 0, .155) + A(0, up(1.36), 0); pts = [a, a + o * .07 * k - Y * .10 * k, a + o * .10 * k - Y * .24 * k]; chs.append((sk.chain('straw%d_' % i, 'chest', pts, .03, stiff=1.6, drag=.4, grav=.5, kind='cape'), pts))
    pad(sk, M); sway(sk, M, ps, chs, 3, 4, .55, 1.3, .40 * k)
    # ---- gùi và bó xương
    ax = unit(A(0, .955, -.30)); b0 = A(0, up(1.035), -.235 * k); H = .40 * k; RB = frame(ax, (0, 0, 1)); at = lambda a, r, t: b0 + ax * np.asarray(t, float)[..., None] * H + (RB[:, 0] * np.sin(a)[..., None] + RB[:, 1] * np.cos(a)[..., None]) * np.asarray(r)[..., None]; rad = lambda t: (.112 + .075 * t ** .8) * k; wood = lambda c='6b4e30': dict(stuff=WOOD, col=hexc(c)); bk = []
    a = np.linspace(0, TAU, 33)[:-1]; t = np.linspace(0, 1, 11); wv = np.array([[rad(u) + .006 * k * (1 if (i + j) % 2 else -1) for i in range(33)] for j, u in enumerate(t)]); aa = np.linspace(0, TAU, 33); G = np.stack([at(aa, wv[j], u) for j, u in enumerate(t)]); s_b = sheet(G, .012 * k, unit(G - (b0 + ax * t[:, None, None] * H)), (.6, 1.4), stuff=WOOD, col=hexc('7a5c38')); s_b.col *= (.72 + .5 * noise(s_b.v, 30))[:, None]; bk.append(s_b)
    for i in range(8): w = np.full(6, i / 8 * TAU); bk.append(tube(at(w, rad(np.linspace(0, 1.06, 6)) + .010 * k, np.linspace(-.02, 1.06, 6)), .0075 * k, 6, **wood('4e3822')))
    bk += [rope(at(a, np.full(32, rad(u) + .012 * k), np.full(32, u)), .013 * k, c, 6, closed=True) for u, c in ((1.0, '9a7e50'), (.52, '7a6242'), (.03, '6a5438'))]; bk.append(_orb(b0 + ax * .02, 1., 12, (.112 * k, .02 * k, .112 * k), **wood('4e3822')))
    M.add(join(bk), 'chest', soft=0); bu = []; tips = []; ex = lambda w, r, t: at(np.array([w]), np.array([r]), np.array([t]))[0]
    for i in range(13):
        w = i * 2.39996; r = .105 * k * np.sqrt((i + .5) / 13); L = g.uniform(1.75, 2.45) - .35 * (r / .105 / k) ** 2; a, b = ex(w, r * .55, .25), ex(w, r * (1.4 + 1.05 * L), L); th = g.uniform(.0165, .023) * k
        if i in (3, 7, 10):       # gươm gãy cắm ngược chuôi
            d = unit(b - a); R = np.stack([np.cross(unit(np.cross(d, X)), d) * 0 + unit(np.cross(d, unit(np.cross(d, X) + .4 * X))), d, np.cross(unit(np.cross(d, unit(np.cross(d, X) + .4 * X))), d)], 1); L_ = np.linalg.norm(b - a); sw = join([slab([(-.026 * k, 0), (.026 * k, 0), (.024 * k, L_ * .80), (-.024 * k, L_ * .80)], .010 * k, .004 * k, stuff=METAL, slot=3, col=(.82, .78, .74)), box((0, L_ * .80, 0), (.20 * k, .024 * k, .030 * k), None, .006, stuff=METAL, slot=3, col=(.62, .56, .5)), tube([[0, L_ * .80, 0], [0, L_ * .95, 0]], .0135 * k, 7, stuff=LEATHER, col=hexc('3a241a')), orb_((0, L_ * .97, 0), .022 * k, 9, stuff=METAL, slot=3, col=(.7, .62, .55))]); bu.append(sw.map(R, a))
        else: bu.append(longbone(a, b, th, 9, col=(.96 - .16 * g.random(),) * 3, knob=1.9))
        tips.append(b)
    bu.append(small_skull(.085 * k, 900, 3).map(rot(Z, .22) @ rot(X, -.15), ex(.35, .02 * k, 1.42) + A(0, 0, .02))); M.add(join(bu), 'chest', soft=0)
    n = 54; w = g.uniform(0, TAU, n); r = .155 * k * np.sqrt(g.random(n)); r0 = at(w, r, np.full(n, .8)); d = at(w, r * 2.0, np.full(n, 1.8)) - r0 + g.normal(size=(n, 3)) * .06; M.add(locks(r0, d, g.uniform(.38, .72, n) * k, .0075 * k, .55, 4, 4, (0, -1, 0), .16, .04, 9, col=(1.2, 1.08, .92), slot=2, stuff=HAIR, vary=.3), 'chest', soft=0); M.add(join([rope(at(np.arange(26) / 26 * TAU, np.full(26, .148 * k), np.full(26, u) + .03 * np.sin(np.arange(26) / 26 * TAU * 2)), .012 * k, '8a7048', 6, closed=True) for u in (1.30, 1.37)]), 'chest', soft=0)
    for s in (1, -1): P = [(s * .105, 1.40, -.165), (s * .118, 1.462, -.050), (s * .122, 1.425, .075), (s * .135, 1.29, .135), (s * .175, 1.15, .06), (s * .13, 1.06, -.15)]; P = curve([V(*q) for q in P], 26); M.add(tube(P, np.tile([.006 * k, .019 * k], (26, 1)), 8, ref=unit(P - V(0, 1.25, 0)), stuff=LEATHER, col=hexc('4a3222')), 'chest', soft=0)
    # dải vải của những mùa gặt trước, buộc trên ngọn xương
    for i, j in enumerate((8, 11)): b = ex(j * 2.39996, .19 * k, 1.75); o = unit((b - b0) * A(1, 0, 1)); s = np.cross(Y, o) * .038 * k; cloth(sk, M, 'rib%d' % i, 'chest', [[b - s, b - s * 1.1 + o * .10 * k - Y * .15 * k, b - s * .8 + o * .15 * k - Y * .34 * k], [b + s, b + s * 1.1 + o * .10 * k - Y * .15 * k, b + s * 1.2 + o * .15 * k - Y * .42 * k]], 9, 5, .006 * k, .012 * k, 1.2, .10 * k, 0, 4, out=o, seed=i)
    # ---- vải liệm và đai đầu lâu
    wa = Clay(A(-.24, 0, -.2) * k + A(0, up(.88), 0), A(.24, 0, .2) * k + A(0, up(1.14), 0), .008 * k); wa.loft([(up(.88), .150 * k, .110 * k, 0), (up(1.14), .128 * k, .098 * k, 0)], 0); b_, p_, n_ = h.band(wa, up(1.000), .042 * k, .0075 * k, '3a2a1e', ['hips', 'spine'], lift=.006); h.buckle(p_[0], n_[0], .034 * k, IRON, 'hips')
    h.skirt(up(1.00), up(.42), .10 * k, 4, .022 * k, 'f2f2f2', slot=4, grow=.008, base=wa, a0=-.50, a1=.55, rows=17, cols=30, edgefn=lambda Q: .26 * k * np.abs(np.sin(Q * 8 + 1)) ** 1.5 + .10 * k * np.abs(np.sin(Q * 21))); h.skirt(up(1.00), up(.22), .16 * k, 5, .026 * k, 'd8d8d8', slot=4, grow=.008, base=wa, a0=PI - 1.75, a1=PI + 1.6, rows=16, cols=50, edgefn=lambda Q: .28 * k * np.abs(np.sin(Q * 5)) ** 1.6 + .12 * k * np.abs(np.sin(Q * 17))); pad(sk, M)
    for i, a in enumerate((-.78, .62, .98)): j = int(round((a % TAU) / TAU * 40)) % 40; o = n_[j] * A(1, 0, 1); hang(sk, M, 'belt%d_' % i, 'hips', p_[j] + unit(o) * .035 * k, .060 * k + .03 * k * (i == 1), small_skull(.050 * k * (1.15 if i == 0 else .95), 520, i).map(frame(o), (0, -.050 * k, 0)), 1, lambda P: rope(P, .006 * k, '6a5438', 5), dict(stiff=1.2, drag=.3, grav=1.6), bob=.09 * k)
    # ---- đồ cầm tay
    h.held(scythe(k)); M.add(flat(sickle(k)).map(None, g0 * A(-1, 1, 1)), 'ixR', soft=0); lt = g0; M.add(join([tube(lt + np.stack([np.linspace(-.10, .15, 8), 0 * np.arange(8.), 0 * np.arange(8.)], 1)[:, [1, 2, 0]] * k, .013 * k, 7, stuff=WOOD, col=hexc('4e3822')), tube(lt + np.array([(0, -.0, .13), (0, .03, .16), (0, .02, .19), (0, -.02, .19), (0, -.03, .175)]) * k, .006 * k, 6, n=12, stuff=METAL, slot=3, col=(.7,) * 3)]), 'ixL', soft=0)
    ls = .098 * k; cage = lambda: dict(stuff=METAL, slot=3, col=(.62,) * 3, edge=.3); lan = [small_skull(ls, 1200, 6, 6, (.80, .74, .64)), orb_(A(0, -.28, .47) * ls, A(.64, .22, .32) * ls, 14, stuff=GLOW, slot=5, glow=1.1)] + [orb_(A(s * .36, -.28, .78) * ls, A(.22, .20, .16) * ls, 9, stuff=GLOW, slot=5, glow=1.3) for s in (1, -1)] + [orb_(A(0, -.62, .92) * ls, A(.10, .16, .10) * ls, 7, stuff=GLOW, slot=5, glow=1.1), orb_(A(0, -1.05, .55) * ls, A(.40, .22, .28) * ls, 8, stuff=GLOW, slot=5, glow=.9)]; lan += [tube(np.stack([np.sin(np.arange(20) / 20 * TAU) * 1.06, np.full(20, y), np.cos(np.arange(20) / 20 * TAU) * 1.26 - .12], 1) * ls, .055 * ls, 5, closed=True, **cage()) for y in (.10, .72)][:1] + [tube(curve([(np.sin(w) * 1.05, .10, np.cos(w) * 1.25 - .12), (np.sin(w) * .85, .85, np.cos(w) * .95 - .12), (0, 1.35, -.06)], 9) * ls, .055 * ls, 5, **cage()) for w in np.arange(4) / 4 * TAU + PI / 4] + [lathe([(.42, 1.15), (.38, 1.22), (.12, 1.45), (.05, 1.62), (0, 1.62)], 12, **cage()).map(None, (0, 0, -.05 * ls), ls)]; hang(sk, M, 'lamp', 'ixL', lt + K(0, -.03, .175), .115 * k, join(lan).map(None, (0, -1.6 * ls, 0)), 2, lambda P: links(P, .024 * k, .0050 * k), dict(stiff=.5, drag=.25, grav=2.2), bob=.2 * k)
    flows(sk, 'chest', [V(.26, 1.36, -.12), V(0, 1.44, -.13), V(-.26, 1.36, -.12)], K(0, -.30, -.045)); sk.add('orbit', 'root', (0, up(1.05), 0)); pad(sk, M)
    for p in M.parts:
        if (p.stuff == BONE).all() if np.ndim(p.stuff) else p.stuff == BONE: p.col = p.col * (.80 + .38 * fbm(p.v + 3, 5.))[:, None] * (1 - .16 * smooth(.45, .7, fbm(p.v + 9, 9.)))[:, None]

    # ================================================================ động tác
    m = Reaper(h, .60, dict(feet=((.06, .15), (.08, -.15)), turn=-.10, nod=-.02)); m.low_d = ld; m.miss = []; m.log = []; C = Clips(sk)
    lamp = lambda p, a=(.27, 1.06, .50), y=0.: (m.low(p, 'L', a, unit(A(.15, .12, 1)), (0, 1, 0), elbow=(.9, -.5, -.3)), p.face('ixL', eul(-.12, .15 + y, 0)))[0]
    reap = lambda p, a=(-.17, .98, .47), d=(-.15, .9, .45), f=(.6, -.2, .8): m.low(p, 'R', a, d, f, elbow=(-.9, -.5, -.3)); up_x = lambda d: unit(np.cross(Y, unit(A(*d))))
    jaw = lambda p, x: p.turn('jaw', x)

    rest = lambda p, b=0., t=0.: m.hand(p, 'L', (.50 + .01 * b, .74 + .012 * wave(t, 1, .1), .22), (.9, -.2, -.8), curl=.45 + .15 * wave(t, 1, .2), along=(.10, -.9, .45), palm=(-.6, 0, -.6))

    def arms(p, t, mode):
        n = 1 if mode == 'idle' else 2; b = wave(t, n)
        if mode == 'idle': m.both(p, (-.44, 1.02, .30), (.03, 1, .02), (.97, 0, .22)); rest(p, b, t); lamp(p, (.26, 1.07 + .012 * b, .50), .1 * wave(t, 1, .1)); reap(p, (-.16, .97 + .010 * wave(t, 1, .2), .47)); jaw(p, .05 + .08 * max(0, wave(t, 4)) * pulse(t, .55, .6, .8, .85))
        elif mode == 'walk': m.both(p, (-.34, 1.12 + .012 * b, .40), (-.24, .86, -.44), (-.80, .1, -.45)); a = np.cos(TAU * t); m.hand(p, 'L', (.44, .80, .16 - .20 * a), (.9, -.2, -.9), curl=.5, along=(.1, -.95, .25 - .3 * a), palm=(-1, 0, 0)); lamp(p, (.25, 1.05 + .015 * b, .52), .15 * wave(t, 1)); reap(p, (-.10, .97 + .01 * b, .48)); jaw(p, .05 + .05 * max(0, b))
        else: m.both(p, (-.47, .84 + .02 * b, .12), (-.42, .22, -.88), (-.8, -.2, .30)); a = np.cos(TAU * t); m.hand(p, 'L', (.40, .98 + .06 * abs(a), .40 - .28 * a), (.9, -.2, -.9), curl=.7, along=(.1, -.2, 1), palm=(-1, -.3, 0)); lamp(p, (.26, 1.10 + .02 * b, .60), .1); reap(p, (-.16, 1.02 + .02 * b, .60), (-.2, .5, .85)); jaw(p, .22 + .08 * b)
        return p
    fight(m, C, arms, dict(stride=.64, lift=.11, sway=.045, lean=.08, bob=.026), dict(speed=4.4, stride=.90, lean=.24, lift=.22), 1.35, 4.0); flinch(m, C, arms, .6)

    def move(name, secs, T, rows, R, D, F, E, lampk, reapk, jawk, mark, extra=None):
        """Động tác theo mốc: thân và chân (rows), tay phải (R), hướng cán (D), hướng lưỡi (F; None = quay ngang), khoảng tay trái (E)."""
        T = np.asarray(T) / secs

        def fn(t):
            v = kf(t, T, rows); p = m.pose(); m.trunk(p, v[0], v[1], v[2], v[3:6], v[6], v[7], 0, (v[8], v[9], 0)); m.leg(p, 'L', v[10], v[11], v[12], v[13], .2); m.leg(p, 'R', v[14], v[15], v[16], v[17], .3); d = unit(kf(t, T, D)); f = up_x(d) if F is None else F(t, d); m.both(p, kf(t, T, R), d, f, float(kf(t, T, np.asarray(E, float)[:, None])[0]), None, float(smooth(.03, .16, t) * (1 - smooth(.62, .82, t))), lambda q: rest(q, 0.)); lamp(p, kf(t, T, lampk)); r = kf(t, T, reapk); reap(p, r[:3], r[3:6], (.6, -.2, .8)); jaw(p, float(kf(t, T, np.asarray(jawk, float)[:, None])[0])); m.skirts(p)
            m.log.append((name, round(t * secs, 2), round(m.miss[-1], 2)))
            if extra: extra(p, t * secs)
            return p
        C.bake(name, fn, secs, False, marks=dict(strike=mark))
    # hàng: thân gập, xoay, nghiêng, hông x y z, hông gập, hông xoay, đầu gập, đầu xoay, chân trái x z y gót, chân phải x z y gót
    N = (0, -.10, 0, .012, -.01, 0, 0, 0, -.02, 0, .06, .13, 0, 0, .07, -.13, 0, 0); Rn, Dn = (-.44, 1.02, .30), (.03, 1, .02); La, Re = (.26, 1.07, .50), (-.16, .97, .47, -.15, .9, .45)
    # attack1: gặt ngang từ phải sang trái
    T = [0, .50, .66, .78, .98, 1.18, 1.7]
    W = (.10, -.62, .05, -.05, -.10, -.08, 0, -.42, 0, .75, .06, .20, 0, 0, .10, -.22, 0, 0); S_ = (.30, .20, 0, .03, -.16, .12, .06, .22, .02, -.10, .06, .34, 0, 0, .10, -.22, 0, .5); E_ = (.24, .62, -.05, .05, -.12, .12, .04, .42, 0, -.55, .06, .34, 0, 0, .10, -.22, 0, .65)
    move('attack1', 1.7, T, [N, W, W, S_, E_, E_, N], [Rn, (-.42, .98, .10), (-.44, .98, .06), (-.20, .84, .52), (.10, .90, .50), (.10, .90, .48), Rn], [(-.10, 1, -.05), (-.80, .30, -.55), (-.82, .26, -.58), (-.12, -.30, 1), (.92, -.05, .40), (.94, .02, .34), (-.10, 1, -.05)], lambda t, d: unit(np.cross(Y, d) * smooth(.12, .28, t) * (1 - smooth(.72, .9, t)) + A(.97, 0, .22) * (1 - smooth(.12, .28, t) * (1 - smooth(.72, .9, t)))), [.30, .34, .34, .34, .34, .34, .30], [La, (.36, 1.18, .42), (.36, 1.18, .42), (.44, 1.12, .30), (.50, 1.02, .12), (.50, 1.02, .12), La], [Re, (-.10, 1.02, .50, -.2, .9, .3), (-.10, 1.02, .50, -.2, .9, .3), (-.36, .92, .30, -.7, .5, .4), (-.40, .92, .22, -.8, .4, .3), (-.40, .92, .22, -.8, .4, .3), Re], [.05, .10, .12, .48, .40, .2, .05], .78)
    # attack2: bổ dọc, mũi hái cắm đất rồi giật về
    T = [0, .58, .76, .88, 1.10, 1.42, 1.9]; U = (-.26, -.12, 0, 0, .0, -.12, -.05, -.05, .10, .05, .06, .16, 0, 0, .08, -.16, 0, .15); D_ = (.52, .10, 0, .02, -.20, .20, .12, .05, -.16, 0, .06, .42, 0, 0, .10, -.18, 0, .75); P_ = (.30, -.20, 0, 0, -.18, -.04, .05, -.10, -.05, .1, .06, .42, 0, 0, .10, -.18, 0, .25)
    move('attack2', 1.9, T, [N, U, U, D_, D_, P_, N], [Rn, (-.20, 1.44, .30), (-.20, 1.46, .26), (-.10, .98, .66), (-.10, .97, .66), (-.16, 1.00, .36), Rn], [(-.10, 1, -.05), (.02, 1, -.22), (.02, 1, -.30), (.02, .06, 1), (.02, .05, 1), (.02, .10, 1), (-.10, 1, -.05)], lambda t, d: (lambda s_: unit(np.cross(X, d) * s_ + A(.97, 0, .22) * (1 - s_)))(smooth(.10, .28, t) * (1 - smooth(.76, .95, t))), [.30, .26, .26, .32, .32, .34, .30], [La, (.42, 1.30, .36), (.42, 1.32, .34), (.46, .92, .52), (.46, .92, .52), (.40, 1.0, .46), La], [Re, (-.34, 1.28, .38, -.4, .9, .2), (-.34, 1.30, .36, -.4, .9, .2), (-.42, .86, .50, -.5, .2, .8), (-.42, .86, .50, -.5, .2, .8), (-.34, .94, .44, -.4, .7, .5), Re], [.05, .30, .34, .60, .50, .25, .05], .88)
    # howl: vung hái ra sau, xoay trọn một vòng gặt sát đất
    T = [0, .55, .92, 1.10, 1.32, 1.62, 1.95, 2.45, 3.6]; W = (.16, -.70, .06, -.06, -.20, -.06, .04, -.50, -.10, .95, .06, .16, 0, 0, .12, -.20, 0, 0); W2 = (.20, -.76, .06, -.06, -.23, -.07, .04, -.55, -.12, 1.0, .06, .16, 0, 0, .12, -.20, 0, 0); G_ = (.46, .12, 0, .10, -.26, .08, .10, .10, -.14, .05, .0, .06, 0, .15, .12, -.10, .10, .3); G2 = (.46, .30, 0, .10, -.26, .06, .10, .20, -.12, .10, .0, .06, 0, .15, .14, -.02, .14, .3); G3 = (.36, .55, 0, .05, -.22, .04, .08, .36, -.05, -.2, .0, .06, 0, 0, .13, -.20, 0, .3); O_ = (-.04, .20, 0, .02, -.06, .02, 0, .10, .06, -.1, .0, .06, 0, 0, .10, -.18, 0, .1)
    Lh = [La, (.38, 1.36, .30), (.38, 1.40, .28), (.44, 1.02, .40), (.50, .98, .22), (.48, .98, .22), (.44, 1.0, .30), (.34, 1.20, .42), La]; Rh = [Re, (-.10, .98, .52, -.2, .9, .3), (-.10, .97, .52, -.2, .9, .3), (-.40, .84, .24, -.8, .3, .3), (-.42, .84, .16, -.9, .2, .1), (-.42, .86, .16, -.9, .2, .1), (-.36, .90, .30, -.6, .6, .3), (-.22, .96, .42, -.3, .9, .4), Re]; pv_ = (A(J['foot'][0], 0, J['foot'][2]) + A(0, 0, .06 * k))

    def spin(p, s):
        a = TAU * smooth(.94, 1.76, s) ** .92; R = eul(0, a, 0); p.R['root'] = R; p.t['root'] = pv_ - R @ pv_
    move('howl', 3.6, T, [N, W, W2, G_, G2, G2, G3, O_, N], [Rn, (-.44, .90, .08), (-.45, .86, .04), (-.18, .66, .56), (.02, .66, .56), (.06, .66, .54), (.10, .76, .48), (-.30, .98, .34), Rn], [(-.10, 1, -.05), (-.82, .22, -.56), (-.84, .18, -.62), (-.10, -.38, 1), (.42, -.40, .86), (.55, -.38, .78), (.90, -.10, .40), (.20, .95, .35), (-.10, 1, -.05)], lambda t, d: (lambda s_: unit(np.cross(Y, d) * s_ + A(.97, 0, .22) * (1 - s_)))(smooth(.05, .13, t) * (1 - smooth(.56, .74, t))), [.30, .34, .34, .34, .34, .34, .34, .30, .30], Lh, Rh, [.05, .25, .35, .62, .62, .55, .40, .30, .05], 1.10, spin)

    def die(t):
        """Khuỵu xuống ôm cán hái, rồi rời tay đổ sấp; lưỡi hái đổ riêng bên phải."""
        a = smooth(0, .36, t); b = smooth(.40, .82, t) ** 1.25; hy = J['hips'][1] / k; p = m.pose(); st = m.stoop * (1 - b); drop = .415 * a * (1 - b) + (hy - .16) * b; p.move('hips', 0, -drop * k, (.04 * a + .30 * b) * k); p.turn('hips', .12 * a * (1 - b) + 1.46 * b, .10 * b, .10 * b); p.turn('spine', st * .45 + .22 * a * (1 - b) + .03 * b); p.turn('chest', st * .55 + .22 * a * (1 - b) + .02 * b); p.turn('neck', .10 * a * (1 - b) - .05 * b); p.turn('head', .10 * a - .28 * b, .75 * b)
        for S, q in (('L', 1), ('R', -1)): kn = 1.80 * a * (1 - b) + (.22 if q > 0 else .46) * b; p.turn('thigh' + S, -(.26 * a + .75 * np.sin(PI * a)) * (1 - b) + (.02 if q > 0 else -.18) * b, 0, q * (.05 + .10 * b)); p.turn('shin' + S, kn); p.turn('foot' + S, .55 * a * (1 - b) + 1.0 * b); p.turn('toe' + S, .5 * a * (1 - b))
        ashore(p, [(f + S, o_) for S in 'LR' for f, o_ in (('toe', (0, -.02, .09)), ('toe', (0, 0, 0)), ('foot', (0, 0, -.05)), ('shin', (0, 0, .03)))], .035); p.t['root'] = p.t['root'] * (1 - b); G, o = p.glob('chest'); rel = lambda v: G @ (V(*v) - J['chest']) + o; hold = 1 - smooth(.36, .46, t); far = A(-.46, 0, .40); th = 1.50 * smooth(.40, .74, t) ** 2; pole = A(-np.sin(th) * .55, np.cos(th), np.sin(th) * .84); y0 = .055 + (.94 - .055) * np.cos(th); base = far + A(0, y0 - .0, 0) + A(pole[0], 0, pole[2]) * .90 - A(0, 0, 0) * 1.; gx = base * k
        up2 = lambda v, y: np.r_[v[0], max(v[1], y), v[2]]
        ar = (rel((-.20, 1.20, .42)) / k) * (1 - hold) + (base) * hold; m.hand(p, 'R', up2(ar * (1 - b) + (rel((-.40, 1.50, .14)) / k * A(1, 0, 1) + A(0, .10, 0)) * b, .10 + .10 * hold), (-.8, .2, -.6), curl=1.2 * hold + .4, along=unit(A(-.1, .10 * b - .1 * hold, 1)), palm=(.2 * (1 - b), -1, 0) if b > .3 else (.7, -.5, .2)); m.hand(p, 'L', up2((rel((.22, 1.10, .36)) / k) * (1 - b) + (rel((.44, 1.42, .14)) / k * A(1, 0, 1) + A(0, .10, 0)) * b, .10 + .20 * (1 - b)), (.8, .2, -.6), curl=.5, along=unit(A(.15, -.5 * (1 - smooth(0, .3, b)) + .10 * b, 1)), palm=(-.3 * (1 - b), -1, 0))
        fr = unit(A(.97, 0, .22) * (1 - smooth(0, 1.2, th)) + unit(np.cross(Y, pole + A(0, 0, .001))) * smooth(0, 1.2, th)); p.face('itemR', np.eye(3)); GR = aim((0, 0, 1), (0, -1, 0), pole, fr); low_ = min((GR @ (A(0, -z, y) * k))[1] for y, z in ((-1., 0), (1.02, 0), (1.06, .3), (1.05, .6), (.9, .84), (.58, 1.1))) + gx[1]; place(p, 'itemR', GR, gx + A(0, max(0, .02 - low_), 0))
        for S, q in (('L', 1), ('R', -1)): m.low(p, S, up2((rel((q * .24, 1.05, .40)) / k) * (1 - b) + (rel((q * .40, 1.12, .10)) / k * A(1, 0, 1) + A(0, .06 if q < 0 else .42, 0)) * b, .10 if q < 0 else .42), unit(A(q * .1, .9 * (1 - b) + .02, .4 + .6 * b)), (0, .3, 1) if b < .5 else (0, 1, .1), elbow=(q * .9, .3, -.3))
        p.face('ixL', eul(-.12, .15 + .5 * b, 0)); jaw(p, .35 * a - .1 * b); m.skirts(p); return p
    C.bake('die', die, 2.2, False)
    print('tay trái lệch cán xa nhất %.3f' % max(m.miss)); out = A(0, .30, -1); B_ = [(at(np.array([PI if RB[2, 1] > 0 else 0.]), np.array([rad(t) + .02 * k]), np.array([t]))[0], unit(A(0, .25, -1)), 'chest', s) for t, s in ((.95, 1.), (.55, 1.), (.15, .9))] + [(V(0, 1.0, -.125), unit(A(0, 0, -1)), 'hips', .7)]
    S = [(J['arm'] * A(s, 1, 1) + K(s * .070, .100, 0), unit(A(s * .75, .70, 0)), 'clavi' + S, 1.) for s, S in ((1, 'L'), (-1, 'R'))]; L = [('fore' + S, J['fore'] * A(s, 1, 1), J['hand'] * A(s, 1, 1), .030 * k) for s, S in ((1, 'L'), (-1, 'R'))] + [('shin' + S, J['shin'] * A(s, 1, 1), J['foot'] * A(s, 1, 1), .032 * k) for s, S in ((1, 'L'), (-1, 'R'))]
    fit = Fit(sk, (H_ + A(0, .292, -.018) * hk, unit(A(0, 1, -.13)), Z, .098 * hk, .098 * hk, 'head'), B_, S, L, (V(0, 1.445, -.012), unit(A(0, 1, .35)), .125 * k, .108 * k, 'chest'), [(H_ + A(s * .022, .000, .085) * hk, 'jaw', .8) for s in (1, -1)], (V(0, 1.08, 0), .80, 1.30, 'chest'), 1.55)
    done('linh_xuong', sk, M, C, fit, dict(main='6a5a48', second='7a6238', metal='8a7a6c', cloth='5a2a26', glow='7fe8c0', pale='d9caa8'), 2.75, dict(walk=1.35, run=4.4))
