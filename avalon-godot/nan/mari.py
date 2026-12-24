"""Mari, cô gái làng chài Sóng Ru, chừng mười tám tuổi: người gọi Cai dậy trên bãi cát (COT-TRUYEN-MO-DAU.md).
Mặt theo hai hình mẫu của chủ dự án: tóc nâu đỏ rẽ giữa, bím vắt vai, khăn vải thô, tàn nhang; áo nịt xanh biển buộc dây chão, váy vén một bên, lưới cá có phao và vỏ sò làm khăn choàng, giỏ cá bên hông.
Váy và lưới thả rơi bằng Blender (vai.py).   python3 mari.py      RAYS=12 khi thử      VAY=tay: váy nặn tay như các nhân vật cũ, ghi ra mari_tay để so"""
from npc import *
from npc_06 import cork, mesh_lines
from lunet import loops
import mau, xuong, mari_than, lang_chai as lc
from lang_chai import finer
import trimesh
from vai import drape
from scipy.spatial import cKDTree
SEA, INK, LINEN, CORAL, FOAM, ROPE, SAND = '4c6570', '35454f', '8f856d', '7c4a38', '8d9891', '8d7a5c', '7d5e40'
SK, COL, TIP = 'b98b74', '5a2e1e', '6e4a34'


def scallop(s=1., col='f3d9c4'):
    """Vỏ sò quạt: úp vào mặt phẳng x y, nhìn về +z, gốc ở 0, xoè lên trên."""
    a = np.linspace(-1.05, 1.05, 29); r = np.linspace(.06, 1, 7); Q, R = np.meshgrid(a, r); rib = np.cos(Q / 1.05 * PI * 6.5); L = .030 * (1 + .05 * rib) * (1 - .10 * np.abs(Q) ** 2); G = np.stack([np.sin(Q) * R * L, np.cos(Q) * R * L, .009 * np.sin(PI * (.15 + .72 * R)) * np.cos(Q * .9) + .0013 * rib * R], -1)[:, ::-1]
    p = sheet(G, .0014, (0, 0, 1), stuff=BONE, col=hexc(col), hem=False); n = Q.size; t = np.tile(R.ravel(), 2)[:, None]; p.col = mix(hexc('e79a7c'), hexc(col), smooth(.1, .85, t)) * (.92 + .08 * np.tile(rib[:, ::-1].ravel(), 2)[:, None])
    return join([p, box((0, .002, .002), (.012, .005, .004), None, .001, stuff=BONE, col=hexc('e2b79c'))]).map(None, (0, 0, 0), s)


def star(s=1., col='e8784f'):
    """Sao biển nhỏ."""
    q = []
    for i in range(5): a = i / 5 * TAU; d = A(np.sin(a), np.cos(a), 0); q.append(tube([d * 0, d * .012 + A(0, 0, .001), d * .024], [[.0078, .0058], [.0056, .0042], [.0014, .0012]], 7, ref=(0, 0, 1), stuff=SKIN, col=hexc(col))); q += [lathe([(0, .0011), (.0011, 0)], 5, stuff=BONE, col=hexc('ffe3c8')).map(rot((1, 0, 0), PI / 2), d * x + A(0, 0, .0062 - x * .14)) for x in (.005, .011, .017)]
    return join(q).map(None, (0, 0, 0), s)


def fish(s=1., col='8fb3bd'):
    """Cá nhỏ, đầu ở 0, đuôi vươn lên +y."""
    t = np.linspace(0, 1, 10); w = np.interp(t, [0, .12, .4, .8, 1], [.004, .013, .019, .007, .004]); P = np.stack([.010 * np.sin(t * 2.4), t * .15, 0 * t], 1); b = tube(P, np.stack([w * .5, w], 1), 9, ref=(0, 0, 1), stuff=METAL, col=hexc(col)); b.col = mix(b.col, hexc('eef3ee'), smooth(.0, .016, -b.v[:, 0] + P[:, 0].mean())[:, None]); e = P[-1]; q = [b]
    for g in (1, -1): q.append(sheet(np.array([[e + A(-.003, -.004, 0), e + A(.003, -.004, 0)], [e + A(g * .010 - .004, .016, .002), e + A(g * .010 + .006, .014, .002)], [e + A(g * .022 - .002, .036, .003), e + A(g * .022 + .002, .032, .003)]]), .0012, (0, 0, 1), stuff=FEATHER, col=hexc(col) * .8))
    return join(q).map(None, (0, 0, 0), s)


FACE = dict(jaw=.86, chin=.98, brow=.42, nose=.70, nosew=.86, nosel=.98, bridge=.30, cheek=.92, long=.94, fem=1., young=.5, eye=1.20, open=1.0, slant=.09, iris='666034', haircol=COL, brows=False, lip=1.45, smile=0., ruddy=.0, mouthw=1.14, lipc=0., lash=.42, softlid=1)
DARK, LIGHT = '2e2018', '6a4a34'


def soft_face(o):
    """Đất sét của head.py đắp cho má đầy, quai hàm tròn; mau.py kéo tiếp cho khớp hình mẫu."""
    c, q, e = _sculpt(o)
    c.ball((.034, .060, .048), (.0255, .029, .0290), .026, sym=True); c.ball((.036, .034, .034), (.018, .021, .028), .026, sym=True); c.ball((0, .013, .060), (.026, .017, .0185), .020); c.ball((0, .0025, .0690), (.0145, .0110, .0125), .014)
    c.ball((.0325, .0915, .0705), (.017, .0075, .0120), .012, sym=True); c.ball((0, .0740, .0985), (.0098, .0088, .0094), .007); return c, q, e
_sculpt = H.sculpt


def bust(h, name='mari', face_=FACE, skin=SK, hair=(DARK, LIGHT, TIP), grey=0., scarf=lc.SCARF, two=0):
    """Đầu, tóc, khăn, áo, vòng răng thú, quai da và bím, như bảng hình mẫu. Trả về lưới gi-lê để treo đồ."""
    H.sculpt = soft_face
    try: mm = mau.like(h, name, face_, skin)
    finally: H.sculpt = _sculpt
    if os.environ.get('MAT'): return None
    lc.tress(h, mm, *hair, grey=grey); lc.kerchief(h, mm, scarf); bm, F = lc.dress(h, mm.tone); lc.fang(h, F); al = lc.whole(h); lc.strap(h, al, (-.083, 1.345), (.140, 1.030)); al = lc.whole(h); lc.plait(h, *hair, over=al); [lc.plait(h, *hair, name='bimsau', over=al, back=True, seed=8) for _ in range(two)]; h.tone = mm.tone; return bm


def mari(hand=os.environ.get('VAY') == 'tay'):
    h = mari_than.Mari(1.62, fem=1., headk=mari_than.HK, wide=.92, limb=.88, bust=.50, leg=1.0, seed=418); k = h.k; J = h.J; up = h.up; M = h.M; sk = h.sk; lc.sink(h, .018); hd = J['head']; bm = bust(h)
    if os.environ.get('DAU'):      # chỉ xem nửa người trên
        xuong.them(h); m = Mover(h, 0., {}); C = xuong.Clips(sk); xuong.thu(C, m); finish(h, 'mari_dau', C); return
    # ---- váy
    h.trousers(col=SK, low=.10, grow=.0015, amp=.0, loose=0., tris=3200, stuff=SKIN); h.boots(.13, SAND, straps=0, grow=.004)
    a = np.linspace(PI, PI + TAU, 121); r0, _ = h.ring(h.trunk, up(1.01), 96, lift=.016); an = np.arctan2(r0[:, 0], r0[:, 2]) % TAU; o_ = np.argsort(an); R0 = np.interp(a % TAU, np.r_[an[o_] - TAU, an[o_], an[o_] + TAU], np.tile(np.hypot(r0[o_, 0], r0[o_, 2]), 3)); Qa = a % TAU

    def pleats(y0, y1, rows, n, flare, amp, lift, seed, hem=None):
        T, Q = np.meshgrid(np.linspace(0, 1, rows), a, indexing='ij'); g = np.random.default_rng(seed); ph = g.random(4) * TAU; f = np.sin(Q * n + ph[0] + .7 * np.sin(Q * 2 + ph[1])) + .30 * np.sin(Q * (n * 2 + 1) + ph[2]); R = R0[None] + lift + flare * T ** .80 + amp * f * smooth(0, .5, T) * (.35 + .65 * T) + .0035 * np.sin(Q * n * 2) * (1 - T); Y = y0 + (y1 - y0) * T + (0 if hem is None else hem(Q % TAU) * T); return np.stack([np.sin(Q) * R, Y, np.cos(Q) * R * .95], -1)
    lift_ = lambda Q: .285 * np.exp(-((Q - .62) / .50) ** 2) + .014 * np.sin(Q * 5)      # vạt trái vén lên, giắt vào thắt lưng
    g1 = pleats(up(1.01), up(.225), 34, 12, .185, .050, .002, 5); g2 = pleats(up(1.03), up(.30), 34, 10, .215, .046, .019, 9, lift_); pin = np.zeros(g1.shape[:2]); pin[0] = 1; pin[1] = .6
    pt = np.linspace(0, 1, 14); q = circ(48); pr = np.interp(pt, [0, .25, 1], [.112, .172, .270]) * k; py = up(.97) + (.12 - up(.97)) * pt; pv = np.stack([np.sin(q)[None] * pr[:, None], np.repeat(py[:, None], 48, 1), np.cos(q)[None] * pr[:, None] * .92], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(13), np.arange(48), indexing='ij'); n0 = (i * 48 + j).ravel(); n1 = (i * 48 + (j + 1) % 48).ravel(); pf = np.concatenate([np.stack([n0, n0 + 48, n1], 1), np.stack([n1, n0 + 48, n1 + 48], 1)]); tp = h.trunk.part(2500)
    if hand: S1, S2 = g1.copy(), g2.copy()
    else: S1, S2 = drape('mari', [dict(g=g1, pin=pin, closed=True, frames=60, bend=.5), dict(g=g2, pin=pin, closed=True, frames=65, bend=.4)], (np.concatenate([tp.v, pv]), np.concatenate([tp.f, pf + len(tp.v)])))

    def hem(S, y0, y): e = (y0 - y) / (y0 - S[-1, :, 1]); S[..., 1] = y0 - (y0 - S[..., 1]) * e; return S
    if not hand: hem(S1, up(1.01), up(.225) + .008 * np.sin(a * 5)); hem(S2, up(1.03), up(.30) + lift_(Qa))

    def skirt(S, y0, thick, paint): out = S - S.mean(1, keepdims=True) * [1, 0, 1]; out[..., 1] = 0; p = sheet(S, thick, unit(out), (1., 1.6), stuff=CLOTH); n = S.shape[0] * S.shape[1]; q = np.repeat(np.linspace(0, 1, S.shape[0]), S.shape[1]); r = np.ones(len(p.v)); r[:2 * n] = np.tile(q, 2); p.col = paint(p, r) * (.92 + .14 * fbm(p.v, 9)[:, None]); h.hang(p, None, 1., y0); return p
    skirt(S1, up(1.01), .004, lambda p, r: mix(mix(hexc(LINEN), hexc('a0967e'), smooth(.4, 1, r)[:, None]), hexc(CORAL), (smooth(.895, .90, r) * smooth(.945, .94, r) + smooth(.962, .967, r) * smooth(.985, .98, r))[:, None])); skirt(S2, up(1.03), .005, lambda p, r: mix(hexc(INK), hexc('5a6c70'), smooth(.10, .98, r)[:, None]))
    n2 = unit(np.cross(np.gradient(S2, axis=0), np.gradient(S2, axis=1))); n2 = n2 if (n2 * (S2 * [1, 0, 1])).sum() > 0 else -n2; at2 = lambda r, c, l=.007: np.stack([ndimage.map_coordinates((S2 + n2 * l)[..., i], [np.asarray(r) * (S2.shape[0] - 1), np.asarray(c) * (S2.shape[1] - 1)], order=1) for i in range(3)], -1); c = np.linspace(0, 1, 300)
    q = [tube(at2(.80 - .035 * np.abs(np.sin(c * PI * 26)), c), .0026, 4, stuff=CLOTH, col=hexc('aaa28c')), tube(at2(.865 - .030 * np.abs(np.sin(c * PI * 26 + PI / 2)), c), .0022, 4, stuff=CLOTH, col=hexc(FOAM)), tube(S2[-1, :-1], .0056, 6, closed=True, stuff=CLOTH, col=hexc(FOAM))]; q = join(q); h.hang(q, None, 1., up(1.03))
    # ---- khăn san hô quấn hông, nút bên trái, vỏ sò
    for y, l_, c in ((1.030, .017, CORAL), (1.008, .020, '6b3f30')): b, p, n = h.band(h.vestclay, up(y), .020, .008, c, ['hips', 'spine'], lift=l_, stuff=CLOTH)
    f = int(np.argmax(p[:, 0] * .72 + p[:, 2] * .69)); o = p[f] + n[f] * .010 + A(0, .010, 0); c = Clay(o - .05, o + .05, .004); c.ball(o, (.024, .021, .020), 0); c.ball(o + n[f] * .012, (.007, .026, .008), .006); M.add(c.part(420, stuff=CLOTH, col=hexc(CORAL) * .96), 'hips', soft=0)
    for i_, (L_, w_) in enumerate(((.33, .030), (.24, .026))):
        sd = unit(np.cross(n[f], (0, 1, 0))); q0 = o + n[f] * .008 + sd * (.012 if i_ else -.010); nm = dangle(h, 'khan%d' % i_, 'hips', q0, (n[f][0] * .05, -L_, n[f][2] * .05), 1.2, .4, .5); put(h, sheet(np.stack([curve([sd * u * .5, n[f] * .026 + A(0, -L_ * .3, 0) + sd * u, n[f] * .046 + A(0, -L_ * .7, 0) + sd * (u * 1.2 + .010 * (1 if i_ else -1)), n[f] * .060 + A(0, -L_, 0) + sd * u * 1.4], 9) + n[f] * .006 * np.sin(u * 150) for u in np.linspace(-w_, w_, 7)], 1), .0022, n[f], stuff=CLOTH, col=hexc(CORAL)), nm, None, q0)
    for i, w_ in enumerate((-.75, -.35, .02, 1.45, 1.80)):      # sò xâu trên khăn
        j_ = int(np.argmax(n[:, 0] * np.sin(w_) + n[:, 2] * np.cos(w_))); put(h, scallop(.62 + .12 * (i % 2)), 'hips', frame(n[j_] * [1, 0, 1]) @ rot((0, 0, 1), PI), p[j_] + n[j_] * .010 + A(0, .012, 0))
    # ---- tay: tay áo xắn, vòng dây, cẳng tay trần
    cuffroll(h, .10, .0530, LINEN, .013, .030); forearms(h, h.tone, n=900, r=(.0375, .0265)); q = last(h)[0]; c = q.v * A(1, 1, 1); c[:, 0] = np.abs(c[:, 0]); q.f = q.f[(((c - J['fore']) @ h.d2) > .06 * np.linalg.norm(J['hand'] - J['fore']))[q.f].all(1)]; h.hands(skin="%02x%02x%02x" % tuple(int(q * 255) for q in h.tone), tris=2900)
    for t_, c in ((.86, CORAL), (.90, ROPE)): cuffroll(h, t_, .0300, c, .0028, .0034, bump=0.)
    # ---- giỏ cá bên hông trái, quai da chéo ngực
    o = A(.225 * k, up(.900), -.005); sk.add('gio', 'hips', o + A(-.02, .10, 0)); sk.springs.append(dict(root='gio', end='gio', tip=[.02, -.15, 0], stiff=2.4, drag=.5, grav=.4, r=.02, kind='lamp')); q = weave([(-.085, .040, .062), (-.060, .050, .076), (-.030, .056, .084), (0, .058, .087), (.030, .054, .082), (.055, .046, .072)], 30, .0085, 14, 'b88f55', sides=5, rim=.0075); q += [fish(1.0).map(rot((1, 0, 0), -.45) @ rot((0, 1, 0), .6), (-.005, -.045, .030)), fish(.9, 'c98a78').map(rot((1, 0, 0), .35) @ rot((0, 1, 0), 2.2), (.008, -.040, -.022)), fish(.8, '7f9fb5').map(rot((0, 0, 1), .30), (-.012, -.050, .0))]; put(h, q, 'gio', rot((0, 0, 1), -.06), o, k)

    m = Mover(h, 0., dict(hipr=.055, shift=.024, tilt=.055, feet=((.0, .04), (.0, -.03)))); xuong.them(h); fc, wv = xuong.face, wave
    def noi(p, t): fc(p, smile=.22 + .12 * wv(t, 1), up=.35 * max(0, wv(t, 3, .1)) ** 2, squint=.15); xuong.lips(p, t, 9)
    def dem_(p, t): on, far = pulse(t, .04, .12, .68, .74), pulse(t, .72, .80, .94, 1.); fc(p, smile=.25 * (1 - on) * (1 - far) + .1 * on, squint=.35 * on, worry=.65 * far, wide=.45 * far, tension=.3 * on); xuong.lips(p, t, 18, .8)
    def goi_(p, t): s_ = pulse(t, .02, .10, .90, .98); fc(p, worry=.35 + .60 * s_, up=.25 * s_, wide=.30 * s_, tension=.2); xuong.lips(p, t, 12, 1., 2.)
    C = xuong.Clips(sk, {'idle': lambda p, t: fc(p, smile=.20 + .10 * wv(t, 1), up=.12 * max(0, wv(t, 2, .3)), tension=.1), 'talk': noi, 'walk': lambda p, t: fc(p, smile=.15, squint=.12), 'run': lambda p, t: fc(p.turn('jaw', .05), e=.35, squint=.3, tension=.5), 'work': dem_, 'goi': goi_})

    def arms(p, t, mode):
        b = .004 * wave(t, 1)
        if mode in ('walk', 'run'): m.swing(p, t, 1. if mode == 'run' else 0.); return
        if mode == 'talk':
            for S, g in (('L', 1), ('R', -1)): w = wave(t, 1 if g > 0 else 2, .1 * g) * .5 + .5; m.hand(p, S, (g * (.24 + .05 * wave(t, 2, .1 * g)), 1.05 + .14 * w, .30 + .03 * wave(t, 3)), (g * .7, -.7, -.6), along=(g * .35, .25 + .3 * wave(t, 2, .2 * g), .8), palm=(-g * .35, .8, .1), curl=.28)
            return
        m.hand(p, 'L', (.225, 1.015 + b, .085), (1., -.05, -.55), along=(-.75, -.35, .35), palm=(-.35, -.75, -.4), curl=.55)      # tay trái chống hông
        q = p.glob('armR')[1] / k; m.hand(p, 'R', q + A(-.120, -.455 + b, .070), curl=.40)
    common(m, C, arms, None, dict(stride=.56, lift=.080, sway=.030, width=-.018, bob=.024), dict(speed=4.0, stride=.84), wspeed=1.28, secs=4.6)

    def dem(t):
        """Cô đếm trên đầu ngón tay, chín lần gõ, rồi khựng lại nhìn ra xa: trước giờ cô chỉ đếm tới chín."""
        c = np.clip((t - .10) / .58, 0, 1) * 9; n_ = c % 1. if 0 < c < 9 else 0.; tap = np.sin(PI * n_) ** 2; on = pulse(t, .02, .10, .72, .82); far = pulse(t, .72, .80, .92, 1.); b = wave(t, 2); p = m.pose(); m.trunk(p, .015 * b + .05 * on, .06 * far, -.01, (.016, -.012, 0), 0, 0, .040, (.24 * on - .10 * far + .025 * tap * on, .02 - .30 * far, .05)); m.leg(p, 'L', 0, .04, yaw=.22); m.leg(p, 'R', 0, -.03, yaw=.30)
        l0, r0_ = A(.225, 1.015, .085), p.glob('armR')[1] / k + A(-.120, -.455, .070); m.hand(p, 'L', mix(l0, A(.075, 1.125, .315), on), (1., -.35, -.55), along=unit(mix(A(-.75, -.35, .35), A(-.42, .42, .80), on)), palm=unit(mix(A(-.35, -.75, -.4), A(-.30, .85, -.30), on)), curl=.55 - .35 * on); m.hand(p, 'R', mix(r0_, A(-.105, 1.175 + .045 * tap, .345 - .010 * (c // 1) / 9), on), (-.9, -.5, -.6), along=unit(mix(A(-.05, -1, .15), A(.72, -.22, .55), on)), palm=unit(mix(A(1, 0, 0), A(.10, -.90, -.20), on)), curl=mix(.40, .62, on)); p.turn('jaw', .13 * tap * on); op = [smooth(i, i + .6, c) * (1 - smooth(i + 5, i + 5.6, c)) for i in (3, 2, 1, 0)]; p.ngon = {'L': [on * .75 * (1 - q) for q in op], 'R': [-.35 * on, .35 * on, .45 * on, .50 * on]}; return m.skirts(p)
    C.bake('work', dem, 7.0)

    def goi(t):
        """Quỳ bên người nằm trên cát: lay vai hai nhịp, ngừng, cúi nhìn mặt, rồi lại gọi."""
        sh = pulse(t, .04, .12, .46, .54) * np.sin(TAU * t * 9) ; lean = pulse(t, .50, .64, .82, .96); b = wave(t, 2); p = m.pose(); f = ((.02, -.02), (.03, -.05)); m.trunk(p, .50 + .010 * b + .10 * lean + .025 * sh, .03 * sh, 0, (0, -.470, .30), .10, 0, .012 * b, (-.02 + .12 * lean, .05 * wave(t, 1), .10 * lean)); m.leg(p, 'L', f[0][0], f[0][1], 0, 1.15, .2); m.leg(p, 'R', f[1][0], f[1][1], 0, 1.15, .3)
        for S, g in (('L', 1), ('R', -1)): m.hand(p, S, A(g * .085 + .03, .345 - .02 * lean + .010 * abs(sh), .715 + .022 * sh), (g * .9, -.2, -.6), along=(-g * .20, -.62, .75), palm=(-g * .10, -.75, -.62), curl=.30)
        p.turn('jaw', .15 * max(0, np.sin(TAU * t * 6)) * (pulse(t, .02, .08, .44, .50) + pulse(t, .62, .68, .82, .88))); return m.skirts(p)
    C.bake('goi', goi, 5.0); import diu; C.mood.update({n: (lambda p, t: fc(p, worry=.7, up=.15, tension=.4, squint=.15)) for n in diu.Pair.BODY}); diu.mari_clips(m, C); import phim; phim.mari_clips(m, C, fc); import ngoi; ngoi.mari_clips(m, C, dict(yen=lambda p, t: fc(p, smile=.18 + .1 * wv(t, 1), up=.1), che=lambda p, t: (lambda s: fc(p, worry=.7 * s, up=.6 * s, wide=.8 * s, o=.5 * s))(pulse(t, .04, .10, .70, .94)))); sk.meta['tall'] = 1.62; finish(h, 'mari_tay' if hand else 'mari', C)


if __name__ == '__main__': mari()
