"""Mười người của mười vùng đất, mỗi người chỉ có thể sống ở nơi ấy. Ý tưởng: Y-TUONG-NPC.md
python3 npc.py [npc_01 npc_02 ...]      RAYS=12 khi thử cho nhanh; bỏ trống khi làm bản cuối

Tệp này giữ những thứ dùng chung (lưới tiết kiệm, đan lát, tóc búi, tro bụi, đồ biết đung đưa); mỗi người có tệp riêng npc_NN.py.
Dưới 60.000 tam giác một người: đất sét ra lưới thưa hơn (FINE), lọn tóc ít cạnh hơn (LOCK), chỗ nào cần mịn thì xin riêng bằng fine(...)."""
import sys, os
import human, people, head as H
from human import *
from moves import *
from people import held_arms, free_arms, staff, lantern, beard, hood, longhair, run_all
from mat_cu import hop
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ra')
MOST = 60000            # tam giác
FINE = [.62]            # đất sét của human.py và people.py ra bao nhiêu phần lưới so với họ xin
LOCK = [5, 4]           # một lọn tóc nhiều nhất bấy nhiêu đốt, bấy nhiêu cạnh

_part, _locks = Clay.part, locks
def _thrifty(s, tris=6000, **kw): return _part(s, max(int(tris * FINE[0]), 100), **kw)
def _lighter(roots, dirs, length, wide, thick=.35, segs=7, sides=6, *a, **kw): return _locks(roots, dirs, length, wide, thick, min(segs, LOCK[0]), min(sides, LOCK[1]), *a, **kw)
Clay.part = _thrifty
locks = human.locks = people.locks = H.locks = _lighter


class fine:
    """with fine(1.): ... làm phần này mịn (hay thưa) hơn."""
    def __init__(s, k, segs=None, sides=None): s.k = k; s.l = [segs or LOCK[0], sides or LOCK[1]]
    def __enter__(s): s.was = FINE[0], LOCK[:]; FINE[0] = s.k; LOCK[:] = s.l
    def __exit__(s, *_): FINE[0] = s.was[0]; LOCK[:] = s.was[1]


mix = lambda a, b, t: a * (1 - t) + b * t
C_ = lambda c: hexc(c) if isinstance(c, str) else np.asarray(c, float)
circ = lambda n: np.arange(n) / n * TAU


def ringpts(n, rx, ry=None, y=0., c=(0, 0, 0)):
    """Vòng tròn nằm ngang."""
    a = circ(n); return np.stack([np.sin(a) * rx, np.full(n, y), np.cos(a) * (rx if ry is None else ry)], 1) + A(*c)


def ringout(n): a = circ(n); return np.stack([np.sin(a), 0 * a, np.cos(a)], 1)


def smear(p, col, amount, f=14., lo=.42, hi=.68, seed=0., by=None):
    """Bụi, tro, bùn bám thành mảng. by(v): chỗ nào bám nhiều."""
    k = smooth(lo, hi, fbm(p.v + seed, f)) * amount
    if by is not None: k = k * by(p.v)
    p.col = mix(p.col, C_(col), np.clip(k, 0, 1)[:, None]); return p


def last(h, n=1): return h.M.parts[-n:]


# ---- đan lát: giỏ, gùi, lờ, tổ ong, mặt nạ
def weave(rows, n=32, r=.0075, stakes=12, col='a07c4a', dark=.80, sides=4, sq=2.0, stuff=WOOD, inner=True, rim=.012, base=True, wob=.6, seed=1):
    """Đồ đan: rows (y, nửa rộng, nửa sâu, tâm x, tâm z) từ đáy lên miệng, mỗi hàng một nan ngang luồn qua các nan đứng. sq > 2: miệng vuông dần."""
    a = circ(n); w = 1 / (np.abs(np.sin(a)) ** sq + np.abs(np.cos(a)) ** sq) ** (1 / sq); D = np.stack([np.sin(a) * w, 0 * a, np.cos(a) * w], 1); o = ringout(n); c = C_(col); g = np.random.default_rng(seed); q = []; rows = [tuple(e) + (0.,) * (5 - len(e)) for e in rows]
    at = lambda e, k=0.: D * A(e[1] + k, 0, e[2] + k) + A(e[3], e[0], e[4]); K = stakes / 2
    for i, e in enumerate(rows): q.append(tube(at(e) + o * (r * wob * np.sin(a * K + PI * (i % 2)))[:, None], np.tile([r * .80, r * 1.15], (n, 1)), sides, ref=o, closed=True, stuff=stuff, col=c * (dark + (1 - dark) * (i % 2)) * g.uniform(.90, 1.06)))
    for j in range(stakes):
        m = int((j + .5) * n / stakes) % n; P = np.array([at(e, .1 * r)[m] for e in rows]); P = np.concatenate([P, P[-1:] + (P[-1] - P[-2]) * .4]) if len(P) > 1 else P
        q.append(tube(P[::2] if len(P) > 9 else P, r * .62, 4, stuff=stuff, col=c * .72))
    if inner:       # mặt trong tối, để không nhìn xuyên qua giỏ
        P = np.stack([at(e, -r * .9) for e in rows]); P = np.concatenate([P, P[:, :1]], 1); q.append(sheet(P[::2] if len(P) > 7 else P, .002, None, stuff=stuff, col=c * .34, hem=False))
    if base: e = rows[0]; P = at(e); q.append(tube([A(e[3], e[0] - .001, e[4]), A(e[3], e[0] + .004, e[4])], [[e[1], e[2]]] * 2, 14, ref=(1, 0, 0), stuff=stuff, col=c * .6))
    if rim: q.append(tube(at(rows[-1]) + A(0, rim * .6, 0), rim, 6, closed=True, stuff=stuff, col=c * .88))
    return q


def coil(prof, per=26, r=.012, col='c9a050', bind='7d5a2c', sides=5, stuff=WOOD, flat=1., ax='y', stitch=6):
    """Rơm bện cuốn vòng: prof (bán kính, cao) từ ngoài vào, một sợi dài quấn liên tục, có mũi khâu buộc."""
    P = np.asarray(prof, float); turns = len(P) - 1; n = int(per * turns) + 1; t = np.linspace(0, turns, n); R = np.interp(t, np.arange(len(P)), P[:, 0]); Y = np.interp(t, np.arange(len(P)), P[:, 1]); a = t * TAU; o = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
    q = tube(np.stack([np.sin(a) * R, Y, np.cos(a) * R], 1), np.tile([r * flat, r], (n, 1)), sides, ref=o, stuff=stuff, col=C_(col)); k = np.repeat(np.arange(n), sides + 1); s = (k % stitch == 0)[:, None]; c = np.ones((len(q.v), 1)) * 0; c[:len(k)] = s; q.col = mix(q.col * (.90 + .16 * noise(q.v, 30)[:, None]), C_(bind), c * .85); return q


# ---- mặt
def mat_that(h, name, o, skin, detail=21000):
    """Mặt nặn theo mốc (mat_moi.py) thay cho mặt đất sét; đất sét cũng được kéo theo để tóc, khăn, mũ làm sau đó ngồi đúng trên đầu mới."""
    import mau, mari; was = H.sculpt; ngoai = was if was is not mari._sculpt else None; F = dict(mari.FACE, iris=o['iris'], haircol=o['haircol'], lash=.30)
    def nan(q):
        if ngoai is None: return mari.soft_face(q)
        giu = mari._sculpt; c0 = ngoai(q); c, a, b = mari.soft_face(q); c.d = np.maximum(c.d, np.where(c0[0].d - giu(q)[0].d > 1e-4, c0[0].d, -9)); return c, a, b      # tai cụt: giữ chỗ đã khoét
    H.sculpt = nan
    try: mm = mau.like(h, name, F, skin, detail)
    finally: H.sculpt = was
    c = h.h['clay']; g = np.stack(np.meshgrid(*c.ax, indexing='ij'), -1).reshape(-1, 3).astype(float); near = np.abs(c.d.ravel()) < .05; x = g[near]; y = x.copy()
    for _ in range(3): y = x - np.concatenate([mm.f(q) for q in np.array_split(y, max(len(y) // 20000, 1))])      # chỗ cũ của mỗi ô lưới
    d = c.d.copy().ravel(); d[near] = ndimage.map_coordinates(c.d, ((y - c.lo) / c.res).T, order=1, mode='nearest'); d = d.reshape(c.d.shape); s = ndimage.gaussian_filter(np.linalg.norm(np.stack(np.gradient(d, c.res)), axis=0), 1.5); e = (ndimage.distance_transform_edt(d > 0) - ndimage.distance_transform_edt(d <= 0)) * c.res; e = e - np.sign(e) * c.res / 2; w = smooth(.010, .018, np.abs(e)); c.d = (d / np.clip(s, .4, 2.) * (1 - w) + e * w).astype(np.float32); h.mm = mm      # chia độ dốc: khoảng cách lại đúng mét, tóc và khăn không bị đội lên
    return h.h


def face(h, o, skin, detail=8000, line='4a1d1a', grin=0., hollow=1., mat=None):
    """Đầu của head.py, thêm nét miệng mảnh cho lưới thưa vẫn rõ khoé cười. grin > 0: cười hở răng."""
    if mat: return mat_that(h, mat, o, skin, o.get('luoi', 21000))
    was = Clay.ball      # hollow < 1: má bớt hõm (head.py khoét một hốc ở má người già hoặc gầy, dưới nắng xiên thành vết sẫm)
    def ball(s, p, *a, **k): p = tuple(p); return was(s, (p[0] + .016 * (1 - hollow), p[1], p[2] + .014 * (1 - hollow)) if p == (.054, .046, .054) else p, *a, **k)
    try:
        if hollow < 1: Clay.ball = ball
        with fine(1.): h.head(o, skin, detail)
    finally: Clay.ball = was
    q = h.h['q']; my = .0375 - .006 * (q['long'] - 1); mw = .0252 * q['mouthw']; sm = q['smile'] + .35; x = np.linspace(-1.04, 1.04, 15); onto = lambda y, lift: h.h['clay'].hit(np.stack([x * mw, y, np.full(15, .14)], 1), A(0, 0, -1), lift)
    y0 = my - .0002 + .0044 * sm * np.abs(x) ** 2.2; lip = lambda y, r, bind: h.onhead(tube(onto(y, .0007), np.stack([r * (1 - np.abs(x / 1.04) ** 3 * .6), np.full(15, .0009)], 1), 4, ref=(0, 1, 0), cap=False, stuff=SKIN, col=C_(line)), bind)
    if grin <= 0: lip(y0, .0012, 'head'); return h.h
    y0 = y0 + .0014 * grin; y1 = y0 - .0088 * grin * np.clip(1 - x * x, 0, 1) ** .8; G = np.stack([onto(y0 * (1 - t) + y1 * t, .0010) for t in (0, .5, 1)]); G[..., 2] = np.maximum(G[..., 2], G[..., 2].max(0) - .0015)
    w = sheet(G, .0008, (0, 0, 1), stuff=BONE, col=hexc('efe6d2'), hem=False); w.col[np.abs(w.v[:, 0]) > mw * .80] *= .55; h.onhead(w); lip(y0, .0010, 'head'); lip(y1, .0013, 'head'); return h.h


# ---- đồ treo
def dangle(h, name, parent, at, tip=(0, -.2, 0), stiff=.6, drag=.25, grav=.8):
    """Một khớp nhỏ biết đung đưa: đồ treo gắn cứng vào nó."""
    h.sk.add(name, parent, at); h.sk.springs.append(dict(root=name, end=name, tip=list(map(float, tip)), stiff=stiff, drag=drag, grav=grav, r=.02, kind='lamp')); return name


def put(h, parts, bone, R=None, t=(0, 0, 0), scale=1.):
    """Đồ cứng gắn vào một khớp."""
    p = join(parts if isinstance(parts, (list, tuple)) else [parts]).map(R, t, scale); h.M.add(p, bone, soft=0); return p


def key(L=.075, col=None, seed=0):
    c = IRON * .8 if col is None else C_(col); g = np.random.default_rng(seed); r = .012; a = circ(9); y = -r * 2
    q = [tube(np.stack([np.cos(a) * r, np.sin(a) * r - r, 0 * a], 1), .0026, 4, closed=True, stuff=METAL, col=c), tube([[0, y, 0], [0, y - L, 0]], .0030, 5, stuff=METAL, col=c)]
    for i in range(2): q.append(box((.010, y - L + .008 + i * .014, 0), (.016 + .004 * g.integers(0, 2), .007, .004), None, .001, stuff=METAL, col=c))
    return join(q)


# ---- tóc
def combed(h, line, B, n, wide, lift, col, tip, seed=0, wild=.05, segs=5, sides=4):
    """Lọn tóc chải sát da đầu về điểm B."""
    cl = h.h['clay']; g = np.random.default_rng(seed); p, _, _ = H.scalp(h.h, n, line, seed); O = A(0, .125, -.012); u0, u1 = unit(p - O), unit(B - O); t = np.linspace(0, 1, segs + 1); w = np.arccos(np.clip(u0 @ u1, -1, 1)); out = []
    for i in range(len(p)):
        if w[i] < .12: continue
        s = np.sin(w[i]); d = (np.sin((1 - t) * w[i])[:, None] * u0[i] + np.sin(t * w[i])[:, None] * u1) / s; sd = unit(np.cross(u0[i], u1)); d = unit(d + sd * (g.normal() * wild * np.sin(PI * t) + g.normal() * wild * .5 * np.sin(TAU * t))[:, None]); P = cl.hit(O + d * .24, -d, lift * g.uniform(.8, 1.3)); W = wide * g.uniform(.75, 1.25) * (.45 + .75 * np.sin(PI * np.clip(.12 + t * .80, 0, 1))); nn = cl.slope(P); c = g.uniform(.82, 1.14); k = np.repeat(t, sides + 1)[:, None]
        q = tube(P, np.stack([W * .42, W], 1), sides, ref=nn, cap=False, stuff=HAIR); q.col[:] = mix(C_(col), C_(tip), k) * c * (.72 + .28 * np.sin(PI * np.clip(k * .9 + .1, 0, 1))); q.uv += g.uniform(0, 9, 2); out.append(q)
    return join(out)


def bun(h, col, tip, line=None, at=(0, .240, -.070), r=(.050, .042, .048), n=(120, 100), wide=.0100, wild=.05, seed=3, strands=12, ash=None, stick=None, front=0):
    """Tóc vuốt ngược buộc thành búi, vài sợi xổ ra ở thái dương và gáy."""
    B = A(*at); line = line or H.fringe(.176, .096, .030); s0 = len(h.M.parts); h.onhead(H.cap(h.h, line, .006, 2200, C_(col) * .62))
    for i, m in enumerate(n): h.onhead(combed(h, line, B - A(0, r[1] * .4, 0), m, wide * (1 - .12 * i), .0065 + .0035 * i, C_(col) * (.90 + .12 * i), C_(tip) * (.90 + .12 * i), seed + i, wild))
    c = Clay(B - .09, B + .09, .0040); c.ball(B, r, 0); ang = lambda p: np.arctan2(p[:, 0] - B[0], p[:, 2] - B[2]); c.bend(lambda p: .0042 * np.sin(ang(p) * 2 + (p[:, 1] - B[1]) * 150), .012); b = c.part(1500, stuff=HAIR, col=C_(col)); w = np.sin(ang(b.v) * 2 + (b.v[:, 1] - B[1]) * 150); b.col = C_(col) * (1 - .22 * w[:, None]); b.uv = np.stack([ang(b.v) * .05, (b.v[:, 1] + .3 * ang(b.v) * .05) * 1.2], 1); h.onhead(b)
    g = np.random.default_rng(seed + 5); m = 16; d = unit(g.normal(size=(m, 3)) + A(0, .5, 0)); h.onhead(locks(B + d * A(*r) * .8, d, .05, .0042, .4, 4, 4, (0, -1, 0), .5, .10, seed, col=C_(col), tipcol=C_(tip), stuff=HAIR))
    if strands:
        e = np.array([[g.choice([-1, 1]) * g.uniform(.066, .078), g.uniform(.105, .150), g.uniform(-.01, .045)] for _ in range(strands)] + [[g.uniform(-.04, .04), .05, -.10] for _ in range(4)]); e = h.h['clay'].onto(e, .003); nn = h.h['clay'].slope(e); h.onhead(locks(e, nn * .5 + A(0, -.8, .1), .085 * g.uniform(.7, 1.3, len(e)), .0036, .4, 5, 4, (0, -1, 0), .5, .22, seed + 9, col=C_(col), tipcol=C_(tip), norm=nn, stuff=HAIR, keep=H.outside(h.h, .003)))
    if front:      # lọn thoát ra khỏi dải vải, rủ xuống trán và thái dương, dài ngắn không đều
        g = np.random.default_rng(seed + 21); x = np.linspace(-.066, .066, front) + g.normal(size=front) * .005; x = x[np.abs(x - .012) > .010]; e = h.h['clay'].onto(np.stack([x, .196 - .30 * np.abs(x) + g.uniform(-.006, .008, len(x)), .075 - 6. * x * x], 1), .012); nn = h.h['clay'].slope(e); si = np.sign(x - .012); L = (.050 + .75 * np.abs(x)) * g.uniform(.65, 1.35, len(x))
        h.onhead(locks(e, nn * .55 + np.stack([si * .22, 0 * x - .85, 0 * x], 1), L, .0062, .4, 5, 4, (0, -1, 0), .65, .20, seed + 22, col=C_(col), tipcol=C_(tip), norm=nn, stuff=HAIR, keep=H.outside(h.h, .006)))
    if stick is not None: h.onhead(stick)
    if ash is not None: [smear(q, *ash) for q in h.M.parts[s0:]]


def browband(h, y=.150, tilt=.040, wide=.015, thick=.0045, lift=.013, col='8a3a22', n=36, knot=None, stuff=CLOTH):
    """Dải vải quấn quanh đầu; knot: góc của nút buộc và hai đuôi vải."""
    a = circ(n); d = ringout(n); cl = h.h['clay']; P = cl.hit(d * .22 + A(0, y, -.01) + A(0, tilt, 0) * np.cos(a)[:, None], -d, lift)
    for _ in range(2): P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
    nn = unit(cl.slope(P) + 1.2 * d); h.onhead(tube(P, np.tile([thick, wide], (n, 1)), 8, ref=nn, closed=True, stuff=stuff, col=C_(col), shape=lambda b: SQ(b) * (1 + .06 * np.sin(7 * b))))
    if knot is not None:
        i = int(knot / TAU * n) % n; q = P[i]; o = d[i]; c = Clay(q - .05, q + .05, .004); c.ball(q + o * .006, (.016, .015, .014), 0); c.ball(q + o * .010, (.006, .020, .006), .006); h.onhead(c.part(260, stuff=stuff, col=C_(col) * .92)); s = unit(np.cross(o, (0, 1, 0)))
        for g in (1, -1): h.onhead(sheet(np.stack([curve([q + o * .008 + A(0, 0, 0), q + o * .030 + s * g * .020 + A(0, .012 * g, 0), q + o * .036 + s * g * (.042) + A(0, -.030, 0)], 6) + A(0, 1, 0) * u for u in (-.009, 0, .011)], 1), .002, o, stuff=stuff, col=C_(col)))
    return P


def forearms(h, skin, dirt=None, n=900, r=(.0405, .0290)):
    """Cẳng tay trần, dưới tay áo xắn."""
    J, k = h.J, h.k; z = k * h.limb; c = Clay(np.minimum(J['fore'], J['hand']) - .09, np.maximum(J['fore'], J['hand']) + .09, .005); c.cone(J['fore'] - h.d2 * .02, J['hand'], r[0] * z, r[1] * z, 0); c.ball(J['fore'] + h.d2 * .065 * k, A(.042, .056, .042) * z, .03); p = c.part(n, stuff=SKIN, col=C_(skin)); p.col *= .94 + .12 * fbm(p.v, 26)[:, None]
    if dirt: smear(p, *dirt)
    h.M.add(p, ['foreL', 'handL'], mirror=True)


def vest(h, grow, col, low=.955, neck=(.092, 1.475, .085), arm=(.212, 1.36, .068, .125), amp=.7, tris=5000, stuff=CLOTH, front=None, slot=0, eps=.02, seed=0.):
    """Áo không tay ôm thân, khoét cổ và nách gọn. neck: nửa rộng, tâm cao, sâu xuống; arm: tâm ngang, tâm cao, rộng, cao; front(P): chỗ nào dương thì cắt bỏ."""
    k, up, w = h.k, h.up, h.wide * h.k; c = h.trunk.like(); c.d -= grow; core = c.like(); X, Y, Z = np.abs(c.ax[0][:, None, None]), c.ax[1][None, :, None], c.ax[2][None, None, :]
    c.bend(lambda p: -((1 - np.abs(2 * noise(np.stack([p[:, 0] * 11 + p[:, 1] * 14 + seed + h.seed, p[:, 1] * 30 - np.abs(p[:, 0]) * 22, p[:, 2] * 11], 1) / k) - 1)) ** 3 - .25) * .0095 * amp * (.3 + np.exp(-((p[:, 1] - up(1.05)) / .06) ** 2)))
    nk = (np.sqrt((X / (neck[0] * k)) ** 2 + ((Y - up(neck[1])) / (neck[2] * k)) ** 2) - 1) * min(neck[0], neck[2]) * k; ar = (np.sqrt(((X - arm[0] * w) / (arm[2] * k)) ** 2 + ((Y - up(arm[1])) / (arm[3] * k)) ** 2) - 1) * arm[2] * k
    c.d = np.maximum(np.maximum(c.d, np.float32(np.maximum(-nk, -ar))), np.float32(np.maximum(up(low) - Y, Y - up(1.452))))
    if front is not None: c.d = np.maximum(c.d, np.float32(front(np.stack(np.meshgrid(*c.ax, indexing='ij'), -1))))
    p = c.part(tris, stuff=stuff, slot=slot, col=C_(col)); h.M.add(p, h.TR + ['claviL', 'claviR'], eps=eps, soft=8); c.core = core; return c


def cuffroll(h, t, r, col, thick=.013, wide=.020, n=22, bone='foreL', bump=.10):
    """Tay áo xắn thành cuộn, ở t (0 khuỷu, 1 cổ tay; âm: trên khuỷu)."""
    J, k = h.J, h.k; o = J['fore'] + (J['hand'] - J['fore']) * t if t >= 0 else J['fore'] + (J['arm'] - J['fore']) * -t; X = frame(h.d2 if t >= 0 else h.d); a = circ(n); P = o + (X[:, 0] * np.cos(a)[:, None] + X[:, 1] * np.sin(a)[:, None]) * r * k; h.M.add(tube(P, np.tile([thick * k, wide * k], (n, 1)), 8, ref=P - o, closed=True, stuff=CLOTH, col=C_(col), shape=lambda b: 1 + bump * np.sin(4 * b)), bone, mirror=True)


def finish(h, name, C, extra=None):
    """Ghi ra nan/ra, báo số tam giác và những phần nặng nhất."""
    p = h.finish(os.path.join(OUT, name + '.bin'), C, extra, rays=int(os.environ.get('RAYS', 40))); n = len(p.f)
    if os.environ.get('NANG'): print('\n'.join('%6d  %s stuff %d  y %.2f..%.2f' % (len(q.f), ('#%02x%02x%02x' % tuple(int(e * 255) for e in np.clip(q.col.mean(0), 0, 1))), q.stuff[0], q.v[:, 1].min(), q.v[:, 1].max()) for q in sorted(h.M.parts, key=lambda q: -len(q.f))[:14]))
    print(name, n, 'tam giác', 'QUÁ NHIỀU' if n > MOST else 'đạt', '|', len(h.sk.names), 'xương |', ', '.join(C.all)); return p


def one(name): import importlib; getattr(importlib.import_module(name), name)()


if __name__ == '__main__':
    import glob, functools
    here = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[1:] or sorted(os.path.basename(q)[:-3] for q in glob.glob(here + '/npc_*.py')); run_all({n: functools.partial(one, n) for n in a}, a)
