"""The bone soldier, the cold soul and the mist monk: what they wear over their old bodies, and how each of them dies. Called from beasts_men.py."""
import os
from scipy.spatial import cKDTree
import kho as KH, ao_quai as AO, xuong, dau_lau as DL, tinh_anh as TI
from kho import *
from moves import *
from moves import aim_
G_ = 9.8


# ---- things that fall by themselves
def lie(e, f, y=(0, -1, 0)):
    """The turn that lays a limb whose rest way is y along e, its front to f."""
    e = unit(A(*e)); f = A(*f); f = unit(f - e * (f @ e)); y = unit(A(*y)); z = A(0, 0, 1); z = unit(z - y * (z @ y)); return np.stack([np.cross(e, f), e, f], 1) @ np.stack([np.cross(y, z), y, z], 1).T


def toss(s, t0, a, b, hop=.05, up_=0., spin=None):
    """Where a loose thing is at second s: free from t0 on, from a=(turn, place) to b=(turn, place); it hops once and lies still."""
    (Ra, pa), (Rb, pb) = a, b; v = up_; T = (v + np.sqrt(max(v * v + 2 * G_ * max(pa[1] - pb[1], .01), 0))) / G_; u = s - t0
    if u <= 0: return Ra, pa
    T2 = 2 * np.sqrt(2 * hop / G_) if hop else 1e-3; far = .84; w = min(u / T, 1) * far + (1 - far) * (1 - (1 - np.clip((u - T) / (T2 * 1.6), 0, 1)) ** 2); p = pa + (pb - pa) * A(w, 0, w); r = np.clip(u / T, 0, 1) * .80 + .20 * smooth(0, 1, (u - T) / (T2 * 1.2)); q = Rotation.from_matrix(Ra.T @ Rb).as_rotvec(); R = Ra @ Rotation.from_rotvec(q * r).as_matrix()
    if spin is not None: R = rot(unit(A(*spin[0])), spin[1] * (1 - r)) @ R if u > 0 else R; k0 = smooth(0, .12, u); R = R if k0 >= 1 else Ra @ Rotation.from_rotvec(Rotation.from_matrix(Ra.T @ R).as_rotvec() * k0).as_matrix()
    y = pa[1] + v * u - G_ * u * u / 2 if u < T else pb[1] + (max((u - T) * np.sqrt(2 * G_ * hop) - G_ * (u - T) ** 2 / 2, 0) if u < T + T2 else 0); p[1] = max(y, pb[1]) if u > T * .6 else y; return R, p


def put(p, b, R, o): Q, q = p.up(b); p.R[b] = Q.T @ R; p.t[b] = Q.T @ (o - q) - p.sk.off(b); return p


def lowest(h, p, names=None):
    """The lowest point of every part in a pose, for the eye of the maker."""
    sk = h.sk; G = [p.glob(b) for b in sk.names]; out = []
    for q in h.M.parts:
        V = np.zeros_like(q.v)
        for i in np.flatnonzero(q.w.max(0) > 0): V += q.w[:, i:i + 1] * ((q.v - sk.pos[i]) @ G[i][0].T + G[i][1])
        out.append((V[:, 1].min(), V[:, 1].max(), sk.names[int(q.w.sum(0).argmax())]))
    return sorted(out)


def tell(h, fn, ts=(1.,)):
    if os.environ.get('THAP'): [print('THAP', t, *('%.3f %.3f %s |' % x for x in lowest(h, fn(t))[:9])) for t in ts]


# ---- the soldier of bones
def shield_xuong(rd, w, seed=4):
    """Five planks on two bars under an iron cross, a bite out of the rim, axe cuts, and the arrows that were too late. Faces z, made round 0."""
    g = np.random.default_rng(seed); Rr = .225; X = np.linspace(-Rr * .99, Rr * .99, 6); q = []; dome = lambda v: .040 * (1 - np.clip((v[:, 0] ** 2 + v[:, 1] ** 2) / Rr ** 2, 0, 1.2)); edge = lambda x, y: np.interp(np.arctan2(y, x) % TAU, np.r_[w, TAU], np.r_[rd, rd[0]])
    for i in range(5):
        a, b = X[i] + .0012, X[i + 1] - .0012; xs = np.linspace(a, b, 7); top, bot = [], []
        for x in xs:
            for s, L in ((1, top), (-1, bot)): y = np.linspace(.02, Rr, 60); ok = np.hypot(x, y) < edge(x, y * s); L.append((x, s * (y[ok].max() if ok.any() else .02) - s * (g.random() * .012 if s > 0 and x > .06 else 0)))
        z = slab(bot + top[::-1], .018, .0035, stuff=WOOD, slot=0, col=hexc(('5e4632', '4c3828', '675040', '503c2c', '5a4836')[i]) * g.uniform(.9, 1.1)); q.append(z)
    for j in range(4): a, r = g.uniform(0, TAU), g.uniform(.06, .14); c = A(np.cos(a) * r, np.sin(a) * r, .0100); d = rot((0, 0, 1), g.uniform(0, PI)) @ A(1, 0, 0); q.append(tube([c - d * .034, c, c + d * .034], [[.0012, .0010], [.0046, .0012], [.0012, .0010]], 6, ref=np.tile(A(0, 1, 0), (3, 1)), stuff=WOOD, col=hexc('1c130d')))
    for th in (0., PI / 2):
        d = A(np.cos(th), np.sin(th), 0); n = A(-d[1], d[0], 0); L0, L1 = -.215, .215 if th else .205; t = np.linspace(L0, L1, 15); G = d * t[:, None, None] + n * np.array([-1, -.5, .5, 1])[None, :, None] * .0165 + A(0, 0, .0115); q.append(sheet(G, .0045, (0, 0, 1), stuff=METAL, slot=3, col=(.74, .64, .56))); q += [lathe([(0, .0048), (.0050, .0032), (.0070, 0)], 8, stuff=METAL, slot=3, col=(.95, .84, .74), edge=.4).map(rot((1, 0, 0), PI / 2), d * x + A(0, 0, .0140)) for x in (-.185, -.135, -.090, .090, .135, .185)]
    m = slice(8, None); q.append(tube(np.stack([np.cos(w[m]) * rd[m] * 1.01, np.sin(w[m]) * rd[m] * 1.01, 0 * w[m] + .002], 1), np.tile([.0075, .0125], (len(w[m]), 1)), 8, ref=A(0, 0, 1), stuff=METAL, slot=3, col=(.78, .68, .60)))
    p = join(q); p.v[:, 2] += dome(p.v); boss = join([lathe([(0, .054), (.016, .052), (.036, .040), (.049, .020), (.056, .010), (.072, .007), (.074, 0)], 22, stuff=METAL, slot=3, col=(.85, .76, .68), edge=.35), *[lathe([(0, .005), (.005, .003), (.006, 0)], 7, stuff=METAL, slot=3, edge=.4).map(None, (np.cos(a) * .064, .007, np.sin(a) * .064)) for a in np.arange(8) / 8 * TAU]]).map(rot((1, 0, 0), PI / 2), (0, 0, .040)); ar = []
    for (x, y), d, L in (((-.105, .080), A(.12, .30, 1), .30), ((.055, -.120), A(-.25, .10, 1), .17)):
        c = A(x, y, .030); d = unit(d); ar.append(tube([c - d * .03, c + d * L], .0042, 6, n=3, stuff=WOOD, col=hexc('8a6a44'))); s1 = unit(np.cross(d, A(0, 1, .2)))
        if L > .2:
            for k in range(3): u = rot(d, k * TAU / 3) @ s1; ar.append(sheet(np.array([[c + d * (L - .085 + .017 * i) + u * w_ for w_ in (.003, .008, .016 * (1 - .10 * i))] for i in range(5)]), .0012, None, stuff=CLOTH, slot=4, col=(.75, .72, .70)))
        else: ar.append(tube([c + d * L, c + d * (L + .012)], [[.0042, .0042], [.0006, .0020]], 5, ref=np.tile(s1, (2, 1)), stuff=WOOD, col=hexc('b8966a')))
    return join([p, boss, *ar])


def dress_xuong(h, he, wa, pl):
    """Rim and rivets for the helmet, straps, a rag round the neck, wrapped limbs, one greave, an arrow through the ribs, a purse, earth in the joints."""
    k, up, J, M, sk = h.k, h.up, h.J, h.M, h.sk; g = np.random.default_rng(77); hd, hk = J['head'], h.hk; ir = dict(stuff=METAL, slot=3)
    a = np.linspace(-PI * .98, PI * .98, 57); y = np.where(np.abs(a) < 1.15, .1605 - .010 * np.maximum(np.abs(np.sin(a)) - .6, 0), np.interp(np.abs(a), [1.15, 1.45, 1.9, PI], [.158, .092, .070, .066])); o = np.stack([np.sin(a) * .3, y, np.cos(a) * .3 - .018], 1); P = he.hit(o, -unit(np.stack([np.sin(a), 0 * a, np.cos(a)], 1)), .0025); P = np.stack([ndimage.gaussian_filter1d(P[:, i], 1.0, mode='wrap') for i in range(3)], 1); n = unit(P - A(0, 0, -.018) - P * [0, 1, 0]); h.onhead(tube(P, np.tile([.0034, .0098], (57, 1)), 7, ref=n, closed=True, col=(.72, .63, .56), edge=.3, **ir)); i = np.r_[2:56:4]; h.onhead(AO.rivets(P[i] + n[i] * .0030, n[i], .0062, slot=3, col=(1., .9, .8)))
    t = np.linspace(0, 1, 15); R_ = np.stack([0 * t, .165 + .10 * np.sin(t * PI * .98), .20 - .42 * t], 1); c0 = A(0, .150, -.018); d = np.stack([0 * t, np.sin(.25 + t * 2.75), np.cos(.25 + t * 2.75)], 1); Pc = he.hit(c0 + d * .28, -d, .0060); h.onhead(tube(Pc, np.tile([.0040, .0135], (15, 1)), 8, ref=d, col=(.74, .64, .56), edge=.4, **ir))
    # the plate for one cheek still hangs by its leather; the other is gone
    c = P[int(np.argmin(np.abs(a + 1.30)))] * hk + hd; pts = [c + A(-.004, -.010, .004) * k, c + A(-.006, -.055, .010) * k, c + A(-.004, -.105, .020) * k]; ch = sk.chain('ma', 'head', pts, .02, stiff=.55, drag=.35, grav=.6, kind='hang'); AO.pad(sk, M); q = slab([(-.026, .012), (-.030, -.030), (-.020, -.072), (-.002, -.090), (.016, -.066), (.026, -.022), (.022, .012)], .0045, .0016, dome=.006, col=(.80, .70, .62), **ir).map(frame(A(-1, 0, .12), A(0, 1, 0)), pts[0], k); M.add(q, ch[0], soft=0); M.add(AO.rivets([pts[0] + A(-.004, .004, .010) * k, pts[0] + A(-.004, .004, -.010) * k], [A(-1, 0, 0)] * 2, .006, slot=3), ch[0], soft=0)
    # a rag wound twice round the neck
    for j, (y0, r0, th) in enumerate(((1.475, .092, .020), (1.500, .078, .017))): a = np.arange(40) / 40 * TAU; w = np.stack([np.sin(a) * r0 * 1.12, 0 * a + (y0 - .022 * np.cos(a) + .006 * np.sin(3 * a + j)), np.cos(a) * r0 - .012], 1) * A(k, 1, k); w[:, 1] = [up(v) for v in w[:, 1]]; M.add(AO.pad(sk, M) or tube(w, np.stack([th * .55 + 0 * a, th * (1.05 + .22 * np.sin(5 * a + j * 2))], 1) * k, 11, ref=np.stack([np.sin(a), .5 + 0 * a, np.cos(a)], 1), closed=True, shape=lambda b, j=j: 1 + .14 * np.sin(5 * b + j), stuff=CLOTH, slot=4, col=(.80, .76, .74)), ['chest', 'neck'], eps=.04)
    AO.ribbon(h, 'khan1', 'chest', (.045 * k, up(1.475), -.112 * k), .42 * k, .085 * k, 7, (0, 0, -1), (.78, .74, .72), seed=3, stiff=.4); AO.ribbon(h, 'khan2', 'chest', (-.030 * k, up(1.470), -.114 * k), .31 * k, .070 * k, 6, (0, .1, -1), (.66, .62, .60), seed=5, stiff=.4)
    # a strap from shoulder to hip with its buckle and a purse with nothing in it
    a = np.linspace(0, TAU, 44, endpoint=False); c0 = A(.0, up(1.21), -.006 * k); ax = unit(A(.62, 1, 0)); u1 = unit(np.cross(ax, A(0, 0, 1))); u2 = np.cross(u1, ax); D = np.cos(a)[:, None] * u1 + np.sin(a)[:, None] * u2; o = c0 + D * .6; S_ = np.maximum(h.trunk.hit(o, -D, .004) @ np.eye(3), -9); M.add(tube(S_, np.tile([.0035, .0175 * k], (44, 1)), 6, ref=D, closed=True, stuff=LEATHER, col=hexc('3a2a1e'), edge=.2), ['chest', 'spine', 'hips'], eps=.06); f = int(np.argmax(S_[:, 2] - .3 * np.abs(S_[:, 0]))); h.buckle(S_[f], D[f], .024, IRON, 'chest')
    p, n = h.ring(wa, up(1.005), 40, lift=.012); purse = join([lathe([(0, 0), (.016, -.004), (.013, -.016), (.034, -.040), (.040, -.066), (.030, -.088), (0, -.094)], 14, stuff=LEATHER, col=hexc('4a3424')), tube(ring_of((0, -.014, 0), (0, 1, 0), .0145, 12), .0032, 5, closed=True, stuff=CLOTH, col=hexc('8a744e'))]); KH.dangle(h, 'tui', 'hips', p[33], .035 * k, purse, .03); KH.dangle(h, 'chia', 'hips', p[5], .055 * k, join([tube(ring_of((0, -.018, 0), (0, 0, 1), .018, 16), .0030, 5, closed=True, **ir), *[join([tube([(x, -.034, 0), (x * 2.2, -.090, z)], .0032, 5, n=3, **ir), box((x * 2.2 + .006, -.084, z), (.012, .010, .003), None, .001, **ir)]) for x, z in ((-.006, .004), (.0, -.003), (.007, .002))]]), .02)
    # what is left of the wrappings, a greave, mail that has rusted through
    for A_, B_, bn, r, t0, t1, tn, cl in ((J['fore'] * [-1, 1, 1], J['hand'] * [-1, 1, 1], 'foreR', .0215, .30, .88, 6.5, 'b8a888'), (J['shin'] * [-1, 1, 1], J['foot'] * [-1, 1, 1], 'shinR', .030, .18, .62, 6, 'a89878')):
        F = frame(B_ - A_); s = np.linspace(0, 1, 96); w = s * tn * TAU; rr = r * k * (1 + .10 * np.sin(w * .37 + 1)); P = A_ + (B_ - A_) * (t0 + (t1 - t0) * s)[:, None] + (F[:, 0] * np.cos(w)[:, None] + F[:, 1] * np.sin(w)[:, None]) * rr[:, None]; nn = F[:, 0] * np.cos(w)[:, None] + F[:, 1] * np.sin(w)[:, None]; M.add(tube(P, np.tile([.0026, .0125], (96, 1)) * k, 6, ref=nn, stuff=CLOTH, col=hexc(cl) * .9), bn, soft=0)
    s0, o0 = J['shin'], J['foot']; F = frame(o0 - s0, (0, 0, 1)); L = np.linalg.norm(o0 - s0); fr = A(0, 0, 1); sd = A(1, 0, 0); v = np.linspace(-1.25, 1.25, 11); G = []
    for i, tt in enumerate(np.linspace(.06, .82, 12)): r = np.interp(tt, [.06, .25, .55, .82], [.044, .054, .046, .038]) * k; G.append([s0 + (o0 - s0) * tt + sd * np.sin(x) * r + fr * (np.cos(x) * r * 1.05 + .006 * np.exp(-(x / .25) ** 2)) for x in v])
    M.add(sheet(np.array(G), .0050, (0, 0, 1), col=(.80, .70, .62), edge=.3, **ir), 'shinL', soft=0); [M.add(tube(ring_of(s0 + (o0 - s0) * tt, o0 - s0, .049 * k, 18), np.tile([.0028, .0085], (18, 1)), 5, closed=True, stuff=LEATHER, col=hexc('3a2a1e')), 'shinL', soft=0) for tt in (.22, .66)]
    c = A(.055 * k, up(1.255), .02 * k); d = unit(A(.30, .10, 1)); ar = [tube([c - d * .10, c + d * .30], .0044 * k, 6, n=3, stuff=WOOD, col=hexc('86663e')), spike(c - d * .095, -d, .032, .009, bend=0, **ir)]; s1 = unit(np.cross(d, A(0, 1, .2))); ar += [sheet(np.array([[c + d * (.205 + .018 * i) + (rot(d, q * TAU / 3) @ s1) * w_ for w_ in (.003, .009, .018 * (1 - .10 * i))] for i in range(5)]), .0012, None, stuff=CLOTH, slot=4, col=(.80, .76, .72)) for q in range(3)]; M.add(join(ar), 'chest', soft=0)
    AO.pad(sk, M)
    for q in M.parts:      # earth and green damp on old bone, rust eating at the iron
        if q.stuff[0] == BONE: m_ = smooth(.50, .72, fbm(q.v * [1, .7, 1] + 11, 13))[:, None]; q.col = q.col * (1 - m_ * .55 + m_ * .55 * A(.66, .62, .40)) * (.84 + .28 * fbm(q.v, 40))[:, None]
        elif q.stuff[0] == METAL: m_ = smooth(.46, .66, fbm(q.v + 4, 24))[:, None]; q.col = q.col * (1 - m_ + m_ * A(.80, .62, .48))


def die_xuong(h, m, C, base, R0, secs=2.1):
    """The spell lets go: the legs fold like a dropped string, the trunk drops on its hips and tips over backward, arms, legs, skull, shield come loose; the sword falls last."""
    sk, k = h.sk, h.k; J = h.J; hy = J['hips'][1]; Hy = .128 * k; T0 = .20; T1 = T0 + np.sqrt(2 * (hy - Hy) / G_) ; Y = lambda x: unit(sk.off(x)); keep = {}
    ends = {'thighL': (lie((.70, -.02, .71), (0, 1, 0), Y('shinL')), A(.20, .036, .06)), 'shinL': (lie((-.25, 0, .97), (1, 0, .1), Y('footL')), A(.52, .050, .30)), 'thighR': (lie((-.90, 0, .30), (0, 1, 0), Y('shinR')), A(-.18, .036, .05)), 'shinR': (lie((-.10, 0, -1), (-1, 0, .1), Y('footR')), A(-.66, .050, .30)),
        'armL': (lie((.80, 0, .50), (0, 1, 0), Y('foreL')), A(.30, .030, -.55)), 'foreL': (lie((.25, 0, .97), (0, 1, .2), Y('handL')), A(.62, .034, -.40)), 'armR': (lie((-.75, 0, -.55), (0, 1, 0), Y('foreR')), A(-.30, .074, -.52)), 'foreR': (lie((-.93, 0, .36), (0, 1, .2), Y('handR')), A(-.56, .034, -.78)),
        'shield': (rot((0, 1, 0), 2.2) @ frame((.05, 1, .03)) @ R0.T, A(.98, .022, -.02)), 'itemR': (np.stack([np.cross((0, 1, 0), unit(A(.38, 0, .92))), A(0, 1, 0), unit(A(.38, 0, .92))], 1), A(-.78, .022, .02))}
    free = {'thighL': T0, 'thighR': T0 + .03, 'shinL': T0 + .02, 'shinR': T0 + .05, 'armR': T1 - .06, 'armL': T1 + .02, 'foreR': T1 - .02, 'foreL': T1 + .05, 'shield': T0 + .24, 'itemR': T1 + .22, 'head': T1 - .16}
    hop = {'shield': .035, 'itemR': .05, 'head': .09, 'thighL': .015, 'thighR': .02, 'shinL': .02, 'shinR': .015, 'armL': .03, 'armR': .03, 'foreL': .02, 'foreR': .03}; sc = A(0, .150, -.018) * h.hk

    def whole(s):
        p = base(); e = smooth(0, .16, s); y = -min(G_ * max(s - T0, 0) ** 2 / 2, hy - Hy); q = max(s - T1, 0); y += max(q * .75 - G_ * q * q / 2, 0) if q < .16 else 0; th = np.clip(q / .46, 0, 1); th = th * th * 1.46 - .10 * pulse(q, .46, .54, .54, .64) * (th >= 1); R = p.R.get('hips', I3); p.R['hips'] = Rotation.from_rotvec(Rotation.from_matrix(R).as_rotvec() * (1 - th / 1.46)).as_matrix() @ eul(-th - .10 * e * (1 - th / 1.46), 0, .10 * th); o = p.t.get('hips', np.zeros(3)); p.t['hips'] = o * A(1 - th / 1.46, 0, 1 - th / 1.46) + A(0, y + o[1] * (1 - smooth(T0, T1, s)), -.03 * e)
        for b, x in (('spine', -.12), ('chest', -.10), ('neck', -.10), ('head', -.30)): p.turn(b, x * e * (1 - smooth(T0, T1, s))); 
        for b in ('spine', 'chest'): p.turn(b, .34 * pulse(s, T0 + .05, T1 + .02, T1 + .06, T1 + .42) - .05 * smooth(T1 + .3, T1 + .5, s)); W = smooth(T1 + .1, T1 + .5, s); p.R[b] = Rotation.from_rotvec(Rotation.from_matrix(p.R.get(b, I3)).as_rotvec() * (1 - .8 * W)).as_matrix()
        p.turn('jaw', .42 * e + .10 * np.sin(s * 34) * pulse(s, T0, T0 + .1, T1, T1 + .2)); return p

    def at0(b):
        if b not in keep: q = whole(free[b]); keep[b] = q.glob(b)
        return keep[b]

    def fn(t):
        s = t * secs; p = whole(s)
        for b in ('thighL', 'shinL', 'thighR', 'shinR', 'armL', 'foreL', 'armR', 'foreR', 'shield', 'itemR'):
            if s <= free[b] and p.sk.names[p.sk.parent[p.sk.i(b)]] not in free: continue
            if s <= free[b]: R, o = at0(b) if 0 else whole(s).glob(b); put(p, b, R, o); continue
            E, o = ends[b]; o = o * k; R, q = toss(s, free[b], at0(b), (E, o), hop[b] * k, .6 if b == 'itemR' else .2 if b[:3] in ('arm', 'for') else 0., ((0, 1, 0), .6) if b == 'shield' else None); put(p, b, R, q)
            if b[:4] in ('fore', 'shin'): S = b[-1]; n = ('hand' if b[0] == 'f' else 'foot') + S; w = smooth(free[b], free[b] + .3, s); p.R[n] = Rotation.from_rotvec(Rotation.from_matrix(p.R.get(n, I3)).as_rotvec() * (1 - w)).as_matrix() @ (eul(.25 * w, 0, 0) if n[0] == 'f' else I3)
            if b[:4] == 'fore': m.curl(p, b[-1], .9 - .6 * smooth(free[b], free[b] + .35, s))
        if s > free['head']:      # the skull rolls out to the front and comes to rest on its ear, looking back at whoever struck
            R, o = at0('head'); c = o + R @ sc; E = rot((0, 1, 0), .35) @ rot((0, 0, 1), 1.38) @ rot((1, 0, 0), -.12); r = .108 * h.hk; t1 = 1.55; u = np.clip((s - free['head']) / (t1 - free['head']), 0, 1); Q, c = toss(s, free['head'], (R, c), (E, A(-.34 * k, r, .62 * k)), .07 * k, .8); roll = (1 - smooth(0, 1, u)) * smooth(0, .15, u) * 4.2; Q = rot((1, 0, -.5) / np.sqrt(1.25), -roll) @ Q; put(p, 'head', Q, c - Q @ sc); p.R['jaw'] = eul(.16 + .20 * (1 - smooth(.5, 1, u)), 0, .06 * smooth(.6, 1, u))
        return TI.lay(p, floor=.012) if s > T1 else p
    tell(h, fn); C.bake('die', fn, secs, False)


# ---- cloth
def creases(v, f=9., s=0): n = noise(np.stack([v[:, 0] * f, v[:, 1] * f * .28, v[:, 2] * f], 1) + s); return 1 - np.abs(2 * n - 1)


def drape_(p, deep=.007, f=9., s=0, dark=.30, dirt=None):
    """Folds that run the way cloth hangs, darker in their valleys; the lowest hand's breadth is dirty."""
    c = creases(p.v, f, s) ** 1.6; c2 = creases(p.v, f * 2.3, s + 7) ** 2; w = c * .75 + c2 * .25; p.v = p.v + p.n * ((w - .45) * deep)[:, None]; n = normals(p.v, p.f); p.n = n * np.sign((n * p.n).sum() + 1e-9); p.col = p.col * (1 - dark + dark * 1.35 * w + .10 * (fbm(p.v, 60) - .5))[:, None]
    if dirt is not None: p.col = p.col * (1 - .45 * smooth(dirt + .22, dirt, p.v[:, 1] + .10 * (fbm(p.v, 12) - .5)))[:, None]


def cowl(h, col, slot, grow=.030, peak=.036, deep=.0, stitch='c8c0b0', torn=.05, seed=0, tris=5600):
    """A deep hood with a rolled hem sewn by hand, folds from the crown to the nape, and a torn foot on the shoulders."""
    J, hd, hk, sk = h.J, h.J['head'], h.hk, h.sk; g = grow; c = Clay((-.19, -.17, -.25), (.19, .32, .20), .0038); c.ball((0, .137, -.020), (.095 + g, .110 + g, .112 + g), 0); c.cone((0, .212, -.055), (0, .218, -.115 - peak), .052, .016, .06); c.ball((0, .150, .040 + deep), (.080 + g, .098 + g, .060), .04); c.cone((0, .06, -.045), (0, -.125, -.038), .090 + g, .112 + g, .06)
    oc, orr = A(0, .110, .125 + deep), A(.060 + g * .5, .098 + g * .5, .140); o = c.like(); o.d[:] = 1.; o.ball(oc, orr, 0); i = c.like(); i.d = c.d + .0095; i.d = np.minimum(i.d, o.d); X = np.stack(np.meshgrid(*c.ax, indexing='ij'), -1); c.d = c.d - np.float32(.0060 * np.exp(-((o.d - .004) / .0085) ** 2) * (X[..., 2] > .02))
    def fl(v): a = np.arctan2(v[:, 0], -v[:, 2] + .05); y = v[:, 1]; q = noise(np.stack([a * 2.6 + seed, y * 5 + np.abs(a) * .8, 0 * a + seed], 1)); q = (1 - np.abs(2 * q - 1)) ** 2; return -q * (.010 * smooth(.03, -.06, y) + .0075) * smooth(-.01, .02, np.abs(v[:, 2] - .16) - .02) + .002
    c.bend(fl, .016); c.d = np.maximum(c.d, -i.d); c.d = np.maximum(c.d, np.float32(-.088 - X[..., 1] + torn * (fbm(X.reshape(-1, 3) + seed, 14).reshape(X.shape[:3]) - .5) * 1.6)); p = c.part(tris, stuff=CLOTH, slot=slot, col=hexc(col)); w = np.clip(-fl(p.v) * 90, 0, 1); p.col = p.col * (.72 + .34 * w + .12 * (fbm(p.v, 60) - .5))[:, None]
    lo = smooth(.03, -.08, p.v[:, 1]); W = np.zeros((len(p.v), len(sk.names))); W[:, sk.i('head')] = 1 - lo; W[:, sk.i('neck')] = lo * .45; W[:, sk.i('chest')] = lo * .55; h.onhead(p, w=W); th = np.linspace(-2.2, 2.2, 44) + PI / 2; e = orr[:2] * .985 + .0150; O = np.stack([np.cos(th) * e[0], oc[1] + np.sin(th) * e[1], 0 * th + .32], 1); P = c.hit(O, A(0, 0, -1), .0012, .5); ok = P[:, 2] > .0; q = []
    for t, a in zip(th[ok], P[ok]): d = unit(A(np.cos(t) * .8, np.sin(t), -.25)); q.append(tube([a - d * .0050 - A(0, 0, .001), a + A(0, 0, .0014), a + d * .0055 - A(0, 0, .003)], .0011, 4, stuff=CLOTH, col=hexc(stitch)))
    if q: h.onhead(join(q))
    return c


def girdle(h, parts, at, ax, n=48, lift=.004, bones=('hips', 'spine', 'chest'), band=.022, soft=1.6):
    """A closed line round the clothes at a place, square to ax: for every way out, the farthest cloth of these bones. Gives points and the way out."""
    at = A(*at); ax = unit(A(*ax)); u1 = unit(np.cross(ax, A(0, 0, 1))); u1 = u1 if u1 @ A(1, 0, 0) > 0 else -u1; u2 = np.cross(u1, ax); u2 = u2 if u2[2] > 0 else -u2; Rr = np.full(n, np.nan); a = np.linspace(0, TAU, n, endpoint=False)
    for q in parts:
        w = sum(q.w[:, h.sk.i(b)] for b in bones if h.sk.i(b) < q.w.shape[1]); x = q.v - at; on = (np.abs(x @ ax) < band) & (w > .8 * np.maximum(q.w.sum(1), 1e-6)); x = x[on]; th = np.arctan2(x @ u1, x @ u2) % TAU; rr = np.hypot(x @ u1, x @ u2); k = np.round(th / TAU * n).astype(int) % n
        for j in (-1, 0, 1): np.fmax.at(Rr, (k + j) % n, rr)
    ok = np.isfinite(Rr); Rr = np.interp(a, a[ok], Rr[ok], period=TAU); Rr = np.maximum(ndimage.gaussian_filter1d(Rr, soft, mode='wrap'), Rr - .004); D = np.sin(a)[:, None] * u1 + np.cos(a)[:, None] * u2; return at + D * (Rr + lift)[:, None], D


def wraps(h, parts, at, ax, wide, bind, col, slot=1, seed=0, lift=.003, n=52, thick=.0035, **kw):
    """A strip of linen once round the trunk, askew."""
    P, D = girdle(h, parts, at, ax, n, lift, **kw); g = np.random.default_rng(seed); w = wide * (1 + .22 * np.interp(np.arange(n), np.linspace(0, n, 12), g.normal(size=12), period=n)); AO.pad(h.sk, h.M); q = tube(P, np.stack([0 * w + thick, w], 1), 7, ref=D, closed=True, stuff=CLOTH, slot=slot, col=hexc(col)); q.col = q.col * (.75 + .5 * fbm(q.v * [1, 4, 1], 22))[:, None]; wear(h, q, parts); return P, D


def wear(h, q, refs):
    """Puts q on the body with the weights of the nearest cloth, so that it goes wherever that cloth goes."""
    AO.pad(h.sk, h.M); V = np.concatenate([p.v for p in refs]); W = np.concatenate([p.w for p in refs]); d, i = cKDTree(V).query(q.v, k=4); u = 1 / (d + 1e-3); h.M.add(q, w=(W[i] * (u / u.sum(1, keepdims=True))[..., None]).sum(1)); return q


def wrists(m, p, low, w=1.):
    """Wide sleeves need the wrists of one who lies kept this high."""
    k = m.k
    for S, g in (('L', 1), ('R', -1)):
        H, o = p.glob('hand' + S)
        if o[1] < low * k: goal = A(o[0], o[1] + (low * k - o[1]) * w, o[2]); sh_ = p.glob('arm' + S)[1]; el = p.glob('fore' + S)[1]; p.limb('arm' + S, 'fore' + S, 'hand' + S, goal, el - (sh_ + goal) / 2 + A(0, .03, 0), (0, 0, -1), H)
    return p


def sag(p, w, floor=.022, heads=('sk',)):
    """A skirt on a body that lies: each length of it sinks to the ground on its way out."""
    sk = p.sk
    for i, b in enumerate([b for b in sk.names if b.startswith(heads)]):
        if b not in sk.cap: continue
        G, o = p.glob(b); c = sk.cap[b]; v = A(*c[1]) - A(*c[0]); L = np.linalg.norm(v); v = v / L; d = G @ v; f = unit(d * A(1, 0, 1) + 1e-6); y = (max(o[1] * .42, floor) if b.endswith('a') else floor) - o[1]; y = np.clip(y, -.96 * L, .96 * L); p.face(b, xuong_mix(G, aim_(d, unit(f * np.sqrt(L * L - y * y) + A(0, y, 0))) @ G, w))
    return p


# ---- the cold soul
def dress_hon(h, sh, part, skirts):
    """The breast torn open on bare ribs and a frozen heart, linen, irons at the wrists with their broken chains, ice on the shoulders, sleeves and brow."""
    k, up, J, M, sk = h.k, h.up, h.J, h.M, h.sk; g = np.random.default_rng(12); ice = lambda gl=.16: dict(stuff=STONE, slot=5, glow=gl, col=(.80, .84, .88)); drape_(part, .010, 8., 3, .34); [drape_(q, .004, 13., 5 + i, .26) for i, q in enumerate(skirts)]
    c = A(.012, up(1.315), 0); e = np.hypot((part.v[:, 0] - c[0]) / (.098 * k), (part.v[:, 1] - c[1]) / (.128 * k)) + .30 * (fbm(part.v, 17) - .5); hole = smooth(1.02, .90, e) * (part.v[:, 2] > .02); part.col = part.col * (1 - hole * .86)[:, None]; part.v = part.v - part.n * (hole * .010)[:, None]
    for i in range(6):
        y = 1.408 - i * .035; wd = np.interp(i, [0, 2, 5], [.070, .092, .076]); t = np.linspace(-1, 1, 23); x = t * wd * k; O = np.stack([x + .010, [up(y - .024 * abs(q) ** 1.6 * (1 if i < 4 else -.2)) for q in t], 0 * t + .5], 1); P = sh.hit(O, A(0, 0, -1), .0015)
        for s in (1, -1): Q = P[(t * s) >= (0 if i < 5 else .22)]; r = np.linspace(.0058, .0066, len(Q)) * k; r[0] *= .8; r[-1] *= .3; M.add(tube(Q, np.stack([r, r * 1.25], 1), 7, ref=(0, 0, 1), stuff=BONE, slot=6, col=np.ones(3) * (.98 - .03 * i)), ['chest', 'spine'], eps=.05)
    y = np.linspace(1.415, 1.250, 9); P = sh.hit(np.stack([0 * y + .010, [up(q) for q in y], 0 * y + .5], 1), A(0, 0, -1), .003); M.add(tube(P, np.stack([0 * y + .0050, np.interp(y, [1.25, 1.30, 1.41], [.004, .0105, .0135])], 1) * k, 8, ref=(0, 0, 1), stuff=BONE, slot=6), 'chest', soft=0)
    h0 = sh.hit(A(.030, up(1.325), .5)[None], A(0, 0, -1), -.004)[0]; M.add(join([clans.crystal(h0, unit(A(*d)), L, r, 6, i, stuff=STONE, slot=5, glow=.75, col=(.7, .8, .9)) for i, (d, L, r) in enumerate((((.1, .2, 1), .040, .017), ((.7, .3, .8), .034, .012), ((-.5, .6, .8), .030, .011), ((.2, -.7, .8), .032, .011)))]), 'chest', soft=0)
    for i, (at, ax, w) in enumerate((((0, up(1.13), 0), (.18, 1, .06), .021), ((0, up(1.085), 0), (-.14, 1, .10), .019), ((0, up(1.20), 0), (.72, 1, 0), .016))): wraps(h, [part], at, ax, w * k, ['chest', 'spine', 'hips'], 'dfe2dc', 1, i + 3)
    for S, s in (('L', 1), ('R', -1)):
        a, b = J['fore'] * A(s, 1, 1), J['hand'] * A(s, 1, 1); d = unit(b - a); c = b - d * .026 * k; F = frame(d); AO.pad(sk, M); ir = dict(stuff=METAL, slot=3); M.add(join([tube(ring_of(c, d, .034 * k, 24), np.tile([.0042, .0125], (24, 1)) * k, 8, ref=(ring_of(c, d, 1., 24) - c), closed=True, edge=.3, **ir), tube(ring_of(c + F[:, 0] * .040 * k, F[:, 1], .010 * k, 10), .0030 * k, 5, closed=True, **ir), *[lathe([(0, .006), (.006, .004), (.007, 0)], 7, **ir).map(clans.onto(q), c + q * .037 * k) for q in (F[:, 1], -F[:, 1])]]), 'hand' + S, soft=0)
        KH.dangle(h, 'xich' + S, 'hand' + S, c + A(0, -.040, 0) * k, (.24 if s > 0 else .15) * k, join([tube(ring_of((0, -.010, 0), (0, 0, 1), .012, 10)[2:9], .0034, 5, **ir)]), .016, chain=True)
        p0 = J['arm'] * A(s, 1, 1) + A(s * .030, .058, 0) * k; M.add(join([clans.crystal(p0 + A(s * x, y, z) * k, unit(A(s * dx, dy, dz)), L * k, r * k, 6, i + 3 * (s > 0), **ice()) for i, (x, y, z, dx, dy, dz, L, r) in enumerate(((0, .0, 0, .55, 1, .05, .150, .022), (.030, -.012, .024, .9, .7, .45, .105, .017), (-.030, .006, -.022, .10, 1, -.35, .115, .018), (.045, -.030, -.020, 1, .45, -.40, .085, .014), (-.010, -.004, .036, .2, .8, .8, .080, .013), (.060, -.048, .010, 1, .15, .1, .060, .011)))]), 'clavi' + S, soft=0)
        n = 15; w = np.arange(n) / n * TAU; q = part; tt = (q.v - a) @ d / np.linalg.norm(b - a); on = np.flatnonzero((tt > .5) & (np.linalg.norm(np.cross(q.v - a, d), axis=1) < .16)); low = on[np.argsort(-tt[on])][:260]; low = low[np.argsort(q.v[low, 1])][:120]; r_ = q.v[g.choice(low, 9, False)]; M.add(join([spike(x + A(0, .006, 0), (g.normal() * .08, -1, g.normal() * .08), g.uniform(.035, .10) * k, g.uniform(.0045, .0075) * k, bend=0, **ice(.10)) for x in r_]), 'fore' + S, soft=0)
    hd, hk = J['head'], h.hk; x = np.linspace(-.062, .062, 9); O = np.stack([x, .195 - 5.0 * x ** 2, 0 * x + .32], 1); P = h.vai.hit(O, A(0, 0, -1), -.002, .5); h.onhead(join([spike(q, (0, -1, .06), g.uniform(.018, .046), .0044, bend=0, **ice(.12)) for q in P if q[2] > 0]))
    for i, (x, y, L, w) in enumerate(((.115, 1.30, .50, .06), (-.125, 1.34, .58, .07), (.03, 1.40, .62, .08))): AO.ribbon(h, 'lien%d' % i, 'chest', sh.hit(A(x, up(y), -.6)[None], A(0, 0, 1), .012)[0], L * k, w * k, 8, (0, .1, -1), (.90, .92, .92), 1, seed=i + 2, stiff=.35, drag=.45, grav=.4)


def die_hon(h, m, C, fl, claws, secs=2.1):
    """It is pulled upward with a cry, shakes, and what held the shroud up is gone: the robe comes down empty, sinks forward and lies spread; the hands drop last."""
    k = h.k; sk = h.sk; hy = m.J['hips'][1] / k; T0, T1 = .74, 1.16; n = [b for b in sk.names if b.startswith('sk')]

    def fn(t):
        s = t * secs; u = smooth(0, .42, s); q = max(s - T0, 0); f = min(q / (T1 - T0), 1.); drop = f * f; w = smooth(T0 + .10, T1 + .22, s) ; sh = .012 * np.sin(s * 70) * pulse(s, .30, .42, .66, .76); fold_ = smooth(T0 + .05, T1 + .10, s); y = .10 + .34 * u; y = y * (1 - drop) + (-(hy - .205)) * drop; hop = .05 * np.sin(PI * np.clip((s - T1) / .26, 0, 1)) * (s > T1)
        p = fl(Pose(sk), 0, y + hop * .5, -.42 * u * (1 - fold_) + .05 * fold_, .10 * (1 - u) - .22 * u * (1 - fold_) + 1.50 * fold_, .10 * fold_, -.55 * u * (1 - fold_) + .10 * fold_, .18 + .25 * u, 1 - fold_); p.move('hips', sh * k, 0, -.12 * fold_ * k); p.turn('jaw', .62 * u * (1 - .55 * smooth(T1, T1 + .3, s))); p.turn('spine', .16 * pulse(s, T0, T1, T1 + .05, T1 + .35)); L0, L1, L2 = A(.27, 1.05, .32), A(.52, 1.58, .06), A(.40, 1.62, .10); late = smooth(T0 + .12, T1 + .30, s); a = L0 * (1 - u) + L1 * u; a = a * (1 - late) + L2 * late; b = a * A(-1, 1, 1) + A(.10, -.10, 0) * late; al = ((.05 + .5 * u, -.45 + 1.2 * u, 1 - .8 * u), (-.05 - .5 * u, -.45 + 1.2 * u, 1 - .8 * u)); claws(p, a, b, .35 - .25 * u + .10 * late, al)
        if s > T0: above(m, p); wrists(m, p, .125, smooth(T0, T1, s))
        if fold_ > .02:
            sag(p, fold_); TI.lay(p, ('sk', 'rag'), .018)
        return p
    tell(h, fn); C.bake('die', fn, secs, False)


def xuong_mix(Ra, Rb, w): return Ra @ Rotation.from_rotvec(Rotation.from_matrix(Ra.T @ Rb).as_rotvec() * w).as_matrix()


# ---- the monk of the mists
def mask_tusi(h):
    """White lacquer that broke once and was mended with gold; the eyes are slits that weep light, and where a mouth should be there is only a seam."""
    ms = Clay((-.11, -.03, -.03), (.11, .27, .18), .0030); ms.ball((0, .118, .018), (.079, .114, .100), 0); ms.ball((0, .060, .050), (.052, .048, .062), .03); ms.ball((.040, .098, .078), (.024, .018, .022), .022, sym=True); ms.path([(0, .150, .106), (0, .118, .120), (0, .092, .131)], [.0075, .0080, .0105], .012); ms.ball((.0095, .088, .118), (.0075, .0060, .0080), .006, sym=True); ms.path(curve([(.010, .150, .108), (.032, .161, .106), (.058, .148, .084)], 9), np.linspace(.0070, .0050, 9), .009, sym=True); ms.ball((0, .034, .096), (.018, .014, .014), .016)
    i_ = ms.like(); i_.d = ms.d + .0075; Z = ms.ax[2][None, None, :]; ms.d = np.maximum(np.maximum(ms.d, -i_.d), np.float32(.020 - Z)); up_ = [ms.path(curve([(g * .013, .1235, .135), (g * .031, .1195, .128), (g * .052, .1275, .105)], 9), [.0026, .0040, .0048, .0052, .0052, .0048, .0040, .0032, .0022], .002, '-') for g in (1, -1)]; ms.path([(-.024, .062, .125), (-.010, .0600, .130), (0, .0605, .131), (.010, .0600, .130), (.024, .062, .125)], [.0010, .0016, .0016, .0016, .0010], .002, '-')
    q = ms.part(6400, stuff=BONE, slot=6, col=(1.10, 1.09, 1.06)); e = np.minimum(*[np.linalg.norm((q.v - A(g * .032, .121, .105)) * A(1, 1.7, .6), axis=1) for g in (1, -1)]); q.col = q.col * (.50 + .50 * smooth(.014, .034, e))[:, None] * (.90 + .16 * fbm(q.v, 26))[:, None]; h.onhead(q); h.onhead(clans.orb_((0, .115, .035), A(.058, .085, .060), 14, stuff=CLOTH, col=(.02, .02, .02))); go = dict(stuff=METAL, slot=3, col=(1.25, 1.12, .80), edge=.4); hit = lambda X, l=.0006: ms.hit(np.stack([X[:, 0], X[:, 1], 0 * X[:, 0] + .22], 1), A(0, 0, -1), l)
    for X in ([(.004, .222), (.012, .196), (.008, .178), (.020, .160), (.017, .146)], [(.012, .196), (.034, .188), (.052, .194)], [(.052, .112), (.044, .092), (.050, .074), (.040, .052), (.046, .036)], [(.044, .092), (.028, .084)], [(-.060, .100), (-.048, .084), (-.052, .066)]):
        X = np.array(X); t = np.linspace(0, len(X) - 1, len(X) * 4); P = np.stack([np.interp(t, range(len(X)), X[:, j]) for j in (0, 1)], 1); P = hit(P); P = P[P[:, 2] > .02]; h.onhead(tube(P, np.stack([0 * P[:, 0] + .0012, np.linspace(.0024, .0010, len(P))], 1), 5, ref=(0, 0, 1), **go))
    x = np.linspace(-.026, .026, 8); h.onhead(join([tube([a + A(0, .0042, 0), a + A(.0010, 0, .0016), a - A(0, .0042, 0)], .0009, 4, stuff=CLOTH, col=hexc('2a1d14')) for a in hit(np.stack([x, .0605 + 1.5 * x ** 2], 1), .0008)]))
    for g in (1, -1):
        h.onhead(tube(curve([(g * .013, .1230, .108), (g * .031, .1190, .106), (g * .052, .1270, .084)], 10), np.array([.0018, .0032, .0040, .0044, .0044, .0040, .0034, .0028, .0022, .0014]) * 1.1, 6, stuff=GLOW, slot=5, glow=1.0)); y = np.linspace(.112, .050, 12); P = hit(np.stack([g * (.031 + .004 * np.sin((y - .05) * 60)), y], 1), .0008); h.onhead(tube(P, np.stack([0 * y + .0012, np.interp(np.linspace(0, 1, 12), [0, .75, .9, 1], [.0022, .0014, .0032, .0010])], 1), 6, ref=(0, 0, 1), stuff=GLOW, slot=5, glow=.55))


def paper(h, name, bone, at, L, w, out, seed):
    """A strip of prayer paper with its ink, on two small bones."""
    ch = AO.ribbon(h, name, bone, at, L, w, 7, out, (1.25, 1.18, 1.0), 6, False, thick=.0014, seed=seed, stiff=.35, drag=.5, grav=.35); q = h.M.parts[-1]; q.stuff = (CLOTH,) + tuple(q.stuff[1:]) if isinstance(q.stuff, tuple) else q.stuff; o = unit(A(*out)); s = np.cross(A(0, -1, 0), o); g = np.random.default_rng(seed); I = []
    for i in range(6):
        c = A(*at) + A(0, -1, 0) * L * (.14 + .135 * i) + o * (.0040 + .010 * np.sin((.14 + .135 * i) * 6)); I += [tube([c + s * a * w + A(0, b, 0), c + s * d * w + A(0, e, 0)], [[.0007, .0024], [.0007, .0010]], 4, ref=np.tile(o, (2, 1)), stuff=CLOTH, col=hexc('2a1a1a' if i else '9a2418')) for a, b, d, e in g.uniform(-1, 1, (3, 4)) * [.26, .012, .26, .012]]
    I = join(I); h.M.add(I, w=along(h.sk, I, ch, ((I.v - A(*at)) @ A(0, -1, 0)) / L, bone)); return ch


def dress_tusi(h, sh, parts, cape, wheel, st):
    """Folds, sewn borders, a rope belt, prayer paper on wheel, shoulder and staff, candles that burnt down on the wheel, a book on a chain."""
    k, up, J, M, sk = h.k, h.up, h.J, h.M, h.sk; g = np.random.default_rng(21); hd, hk = J['head'], h.hk; [drape_(q, d, f, i + 2, .30, dt) for i, (q, d, f, dt) in enumerate(parts)]; go = dict(stuff=METAL, slot=3); c0, R = wheel; at = lambda a, r=1.: c0 + A(np.sin(a), np.cos(a), 0) * R * r
    AO.pad(sk, M)
    for i, (a, L) in enumerate(((1.30, .27), (2.35, .20), (-1.10, .24), (-2.0, .30))): paper(h, 'bua%d' % i, 'head', hd + (at(a) + A(0, -.004, .012)) * hk, L * k, .040 * k, (0, 0, 1), i + 5)
    for i, a in enumerate((-.95, -.63, -.30, .02, .33, .66, .98)):
        L = (.030, .046, .026, .058, .038, .022, .044)[i]; p = at(a, 1.02) + A(0, .004, .014); h.onhead(join([lathe([(0, L), (.0075, L - .001), (.0095, L * .6), (.0088, .004), (.0135, -.001), (.0120, -.006), (0, -.007)], 11, stuff=BONE, col=hexc('d8cba6') * 1.05), tube([(0, L, 0), (.0012, L + .008, 0)], .0011, 4, n=3, stuff=CLOTH, col=hexc('1c1612')), *[tube([(np.sin(w) * .0088, L * .8, np.cos(w) * .0088), (np.sin(w) * .0100, L * .8 - d, np.cos(w) * .0100)], [.0018, .0026], 5, stuff=BONE, col=hexc('e2d6b4')) for w, d in ((.6, .018), (2.8, .012), (4.4, .021))]]).map(None, p)); h.onhead(lathe([(0, .026), (.0020, .018), (.0050, .008), (.0042, .002), (0, 0)], 8, stuff=GLOW, slot=5, glow=1.).map(None, p + A(.0012, L + .005, 0)))
    P, D = None, None
    for i, (y, tl) in enumerate(((1.045, .05), (1.025, -.04))): P, D = girdle(h, [q[0] for q in parts[:-1]], (0, up(y), 0), (tl, 1, .02), 64, .009); wear(h, KH.twist(P, .0095 * k, 'c2b28a', closed=True), [q[0] for q in parts[:-1]])
    f = P[3] + A(0, 0, .010); M.add(clans.orb_(f, .021 * k, 12, stuff=CLOTH, col=hexc('b8a67c')), 'hips', soft=0)
    for i, (x, L) in enumerate(((-.012, .34), (.016, .27))): n = 14; w = np.arange(n) / n * TAU; tas = join([clans.orb_((0, -.006, 0), .013, 9, stuff=CLOTH, col=hexc('b8a67c')), *[tube([(np.sin(q) * .006, -.012, np.cos(q) * .006), (np.sin(q) * .013, -.050, np.cos(q) * .013), (np.sin(q) * .015, -.092 - .010 * np.sin(q * 5), np.cos(q) * .015)], [.0030, .0034, .0016], 4, stuff=CLOTH, col=hexc('c8b890')) for q in w]]); KH.dangle(h, 'tua%d' % i, 'hips', f + A(x, -.012, .008) * k, L * k, tas, .02, string='c2b28a', thick=.0065)
    bk = join([box((0, -.055, 0), (.082, .108, .030), None, .003, stuff=CLOTH, col=hexc('d8ccb0')), box((0, -.055, .0165), (.090, .116, .005), None, .002, stuff=LEATHER, col=hexc('3a2620')), box((0, -.055, -.0165), (.090, .116, .005), None, .002, stuff=LEATHER, col=hexc('3a2620')), box((-.045, -.055, 0), (.006, .116, .037), None, .002, stuff=LEATHER, col=hexc('33211b')), *[box((x, y, .0195), (.018, .018, .003), None, .001, **go) for x in (-.034, .034) for y in (-.010, -.100)], crescent_((0, -.055, .0205))]); q = sh.hit(A(-.6, up(1.0), .02)[None], A(1, 0, 0), .035)[0]; KH.dangle(h, 'sach', 'hips', q, .10 * k, bk.map(rot((0, 1, 0), -PI / 2)), .05, chain=True)
    y0 = up(1.262); P, D = girdle(h, [parts[-1][0]], (0, y0, 0), (0, 1, 0), 64, .002, ('hips', 'spine', 'chest', 'claviL', 'claviR'), .014); wear(h, tube(P, np.tile([.0030, .0080], (64, 1)) * k, 6, ref=D, closed=True, **go, edge=.3), [parts[-1][0]]); Pt = P; wear(h, AO.rivets(P[::2] + D[::2] * .003, D[::2], .0058, slot=3), [parts[-1][0]])
    for i, (x, L) in enumerate(((.085, .26), (-.100, .21))): paper(h, 'phu%d' % i, 'chest', Pt[int(np.argmin(np.abs(Pt[:, 0] - x * k) + 9 * (Pt[:, 2] < 0)))] + A(0, 0, .010), L * k, .046 * k, (0, 0, 1), i + 20)
    AO.pad(sk, M)
    for S, s in (('L', 1), ('R', -1)):      # borders of the wide sleeves
        a, b = J['fore'] * A(s, 1, 1), J['hand'] * A(s, 1, 1); d = unit(b - a)
        for t, w, c in ((.80, .0075, None), (.71, .0040, None)): P, D = girdle(h, [parts[0][0]], a + (b - a) * t, d, 34, .002, ('fore' + S, 'hand' + S), .016, 1.2); wear(h, tube(P, np.tile([.0026, w], (34, 1)), 6, ref=D, closed=True, stuff=CLOTH, slot=4), [parts[0][0]])
    AO.pad(sk, M)


def crescent_(c, r=.022): a = np.linspace(.5, TAU - .5, 18); return tube(A(*c) + np.stack([np.sin(a) * r, np.cos(a) * r, 0 * a], 1), np.stack([0 * a + .0014, .0052 * np.sin(np.linspace(.12, PI - .12, 18))], 1), 5, ref=(0, 0, 1), stuff=METAL, slot=3)


def die_tusi(h, m, C, hold, secs=2.4):
    """The monk sinks to the knees on the staff, bows, and tips over; the staff stands for a breath longer, leans, and comes down beside the body."""
    k = h.k; got = {}; sk = h.sk

    class Grab:
        def bake(s, name, fn, *a, **kw): got['fn'] = fn
    fall(m, Grab(), None); TR, TF, TE = .98, 1.42, 2.02; keep = {}

    def grip_(s): a = smooth(0, .70, s); return A(-.36, 1.12 - .30 * a, .26 + .16 * a), A(-.05 + .03 * a, 1, .10 * (1 - a) + .02 * a)

    def body(s, held=True):
        p = got['fn'](np.clip(s / 1.75, 0, 1) if s < 1.75 else 1.); q = m.pose(); w = smooth(0, .28, s)
        for b in set(q.R) | set(p.R): p.R[b] = xuong_mix(q.R.get(b, I3), p.R.get(b, I3), w)
        for b in set(q.t) | set(p.t): p.t[b] = q.t.get(b, np.zeros(3)) * (1 - w) + p.t.get(b, np.zeros(3)) * w
        if held and s < TR + .30:
            F = {b: p.R.get(b, I3) for b in ('armR', 'foreR', 'handR', 'armL', 'foreL', 'handL')}; a, d = grip_(s); u = smooth(TR - .10, TR + .30, s); c = smooth(.05, .30, s); ch = p.glob('chest'); L = A(.06, 1.10, .27) * (1 - c) + (ch[1] + ch[0] @ (A(.02, .06, .17) * k)) / k * c; hold(p, a, d, L, (-.8, .35, .3), (0, .2, -1), .35 + .5 * c)
            for b in F: p.R[b] = xuong_mix(p.R[b], F[b], u)
        return p

    def fn(t):
        s = t * secs; p = body(s)
        if s > TR:
            if 'o' not in keep: q = body(TR); keep['o'] = q.glob('itemR')
            R, o = keep['o']; d = R @ A(0, 0, 1); foot = o - d * .95 * k; foot = foot * A(1, 0, 1); e = unit(A(-.90, 0, .44)); u = np.clip((s - TR) / (TE - TR), 0, 1); th0 = np.arctan2(d @ e, d[1]); th = th0 + (1.555 - th0) * (.10 * u + .90 * u ** 3.2); th -= .085 * np.sin(PI * np.clip((s - TE) / .20, 0, 1)); d2 = A(0, np.cos(th), 0) + e * np.sin(th); y = .026 * k * smooth(.7, 1, u); G = aim_(d, d2) @ R; set_down(p, 'R', G, foot + d2 * .95 * k + A(0, y, 0)); p.hold.pop('R', None)
        w = smooth(.80, 1.40, s); p.move('hips', 0, .055 * w * k, 0); wrists(m, p, .115, w); p = m.skirts(p); return TI.lay(sag(p, w), floor=.014) if w > 0 else p
    tell(h, fn); C.bake('die', fn, secs, False)
