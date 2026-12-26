"""Everything the old store has for Cai to wear (nan/gear.py), sculpted anew on the new body: same ideas, finer clay, new bones.
python trang_bi.py CAI_DIR OUT_DIR [names]     CAI_DIR holds ra5/*.glb (goi.py), do.pkl, xuong.pkl.  -> OUT_DIR/<name>.glb, each with the bones of ra5
The old sculptor asks a body object h for joints, clay and cloth; here h answers with the new body: how far each place is from his skin and from the shirt he wears.
The body is not the same on both sides, so all that comes in pairs is made twice: once on him, once on his mirror picture."""
import os, sys, json, struct, pickle, re, time
os.environ.setdefault('THO', '.72')      # finer clay than the game's
HERE = os.path.dirname(os.path.abspath(__file__)); NAN = os.path.join(HERE, '..', '..', '..', 'nan'); sys.path.insert(0, NAN)
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates, gaussian_filter, distance_transform_edt, zoom
import clay, bones, human
from clay import *
CAI, OUT = sys.argv[1:3]; NAMES = sys.argv[3:]; TALL = 1.84 / 1.80; K = 1.84 / 1.78; TRIS = 2.6
_part = clay.Clay.part
def part(s, tris=6000, **kw): return _part(s, int(tris * TRIS), **kw)
clay.Clay.part = part
TY = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; CN = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
class Glb:
    def __init__(s, f): d = open(f, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; s.j = json.loads(d[20:20 + n]); s.b = d[28 + n:]
    def a(s, i): a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; return np.frombuffer(s.b, TY[a['componentType']], a['count'] * CN[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, CN[a['type']])
    def prims(s): return [(s.j['materials'][p['material']]['name'], s.a(p['indices']).reshape(-1, 3).astype(int), {k: s.a(v) for k, v in p['attributes'].items()}) for p in s.j['meshes'][0]['primitives']]
CLOAK = Glb(CAI + '/ra5/gear_cloak.glb'); SK = CLOAK.j['skins'][0]; BN = [CLOAK.j['nodes'][i]['name'] for i in SK['joints']]; IX = {n: i for i, n in enumerate(BN)}; IB = CLOAK.a(SK['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); REST = np.linalg.inv(IB); at_ = lambda n: REST[IX[n], :3, 3].copy()
GEAR = {n: Glb(CAI + '/ra5/' + n + '.glb').prims() for n in ('body', 'gear_chest', 'gear_boots', 'gear_bracers')}

# ---------------------------------------------------------------- how far from his skin, everywhere
LO, CELL, SHAPE = A(-.56, -.06, -.33), .005, (225, 355, 133)
def tab(J, W): T = np.zeros((len(J), len(BN)), np.float32); [np.add.at(T, (np.arange(len(J)), J[:, c]), W[:, c]) for c in range(4)]; return T
skin = [(F, a['POSITION'].astype(float), a['NORMAL'].astype(float), tab(a['JOINTS_0'].astype(int), a['WEIGHTS_0'])) for m, F, a in GEAR['body'] if m in ('skin_limb', 'skin_torso', 'under')]
SP, SN, SW = [], [], []
for F, v, n, w in skin:
    for b in ([1, 0, 0], [0, 1, 0], [0, 0, 1], [1 / 3] * 3, [.5, .5, 0], [0, .5, .5], [.5, 0, .5]): SP.append(np.einsum('k,nkc->nc', b, v[F])); SN.append(unit(np.einsum('k,nkc->nc', b, n[F]))); SW.append(np.einsum('k,nkc->nc', b, w[F]))
SP, SN, SW = map(np.concatenate, (SP, SN, SW)); fam = lambda *q: [i for i, n in enumerate(BN) if any(n[1:].startswith(e) for e in q)]
ARM = SW[:, fam('Shldr', 'ForeArm', 'Hand', 'Thumb', 'Index', 'Mid', 'Ring', 'Pinky', 'Carpal')].sum(1); LEG = SW[:, fam('Thigh', 'Shin', 'Foot', 'Toe', 'BigToe')].sum(1); LEFT = SP[:, 0] > 0
def field(k, lo=LO, shape=SHAPE, cell=CELL, far=.13):
    g = np.stack(np.meshgrid(*[lo[i] + np.arange(shape[i]) * cell for i in range(3)], indexing='ij'), -1).reshape(-1, 3); P, N = SP[k], SN[k]; d, i = cKDTree(P).query(g, k=6, distance_upper_bound=far, workers=4 if len(g) > 3e6 else 1); ok = np.isfinite(d[:, 5]); o = np.full(len(g), far, np.float32); q = ((g[ok][:, None] - P[i[ok]]) * N[i[ok]]).sum(2).mean(1); o[ok] = np.where(d[ok, 0] < .008, np.sign(q) * np.minimum(np.abs(q), d[ok, 0]), np.sign(q) * d[ok, 0]); return o.reshape(shape)
def foot_right(L):      # between the toes the nearest skin may look the wrong way: outside is all that is joined to the edge of the box
    from scipy.ndimage import label; n = int((.24 - LO[1]) / CELL); a = np.abs(L[:, :n]); l, _ = label(a > .007); e = np.unique(np.r_[l[0].ravel(), l[-1].ravel(), l[:, 0].ravel(), l[:, :, 0].ravel(), l[:, :, -1].ravel()]); o = np.isin(l, e[e > 0]); L = L.copy(); L[:, :n] = np.where(o, a, np.where(l > 0, -a, L[:, :n])); return L
look = lambda f, p, lo=LO, cell=CELL: map_coordinates(f, np.moveaxis((np.asarray(p) - lo) / cell, -1, 0), order=1, mode='nearest')
def cover(d, V, k=10, far=.09):      # what cloth lies on it already: how thick, everywhere near
    t = np.maximum(look(d, V), 0); V, t = V[t < far], t[t < far]; g = np.argwhere(np.abs(d) < far + .01); D, i = cKDTree(V).query(LO + g * CELL, k=k, workers=4); w = smooth(.045, .012, D); T = np.zeros(d.shape, np.float32); T[tuple(g.T)] = (t[i] * w).max(1); return gaussian_filter(T, 1.2)
def fields():
    f = os.path.join(OUT, 'thuoc.npz')
    if os.path.exists(f): return dict(np.load(f))
    o = {}; pr = lambda s, m: np.concatenate([a['POSITION'][np.unique(F)].astype(float) for n, F, a in GEAR[s] if n == m]); shirt = pr('gear_chest', 'linen'); shirt = shirt[shirt[:, 1] > 1.07]; wool = pr('gear_boots', 'wool')
    T = field(ARM < .5); A_ = {s: field((ARM > .35) & (LEFT == (s == 'l'))) for s in 'lr'}
    xs = np.abs(LO[0] + np.arange(SHAPE[0]) * CELL)[:, None, None]; A_ = {s: np.maximum(q, .122 - xs) for s, q in A_.items()}      # behind the shoulder the arm ends: without its own end it would run on through the chest
    sl = ARM[cKDTree(SP).query(shirt, workers=4)[1]] > .5      # the sleeves only: the shirt on his chest is no part of his arm
    for s in 'lr': A_[s] = A_[s] - gaussian_filter(cover(A_[s], shirt[sl], far=.055), 2.)
    T = T - cover(T, np.concatenate([shirt[~sl], wool[wool[:, 1] > .80]])); T = np.maximum(T, -np.minimum(A_['l'], A_['r'])); o['trunk'] = gaussian_filter(T, 1.3)
    for s in 'lr':
        o['arm_' + s] = gaussian_filter(A_[s], .8); L = field((LEG > .3) & (LEFT == (s == 'l'))); L = foot_right(L); L = L - cover(L, wool)     # between the toes the leather does not go
        inn = L < 0; dil = distance_transform_edt(~inn) * CELL < .034; clo = distance_transform_edt(dil) * CELL - .034; y = (LO[1] + np.arange(SHAPE[1]) * CELL)[None, :, None]; m = smooth(.20, .10, y); sd = np.where(clo > 0, -clo, distance_transform_edt(clo <= 0) * CELL); o['leg_' + s] = gaussian_filter(np.where(np.abs(L) < .10, L, L) * (1 - m) + np.minimum(L, sd) * m, 1.).astype(np.float32)
    o['arms'] = np.minimum(o['arm_l'], o['arm_r']); np.savez(f, **o); return o

def slim(P, F, cen=-.02):      # the linen skirt fell over the scabbard and stands off behind: under armour it goes down evenly from the waist
    y, a, R = P[:, 1], np.arctan2(P[:, 0], P[:, 2] - cen), np.hypot(P[:, 0], P[:, 2] - cen); an = np.arange(72) / 72 * 2 * np.pi; f = F['trunk']; top = np.zeros(72)
    for i, q in enumerate(an): t = np.linspace(.02, .30, 141); d = look(f, np.stack([np.sin(q) * t, np.full(141, 1.045), cen + np.cos(q) * t], 1)); top[i] = t[np.argmax(d > 0)]
    top = gaussian_filter(top, 2., mode='wrap') + .010; w = np.interp(a % (2 * np.pi), np.r_[an, 2 * np.pi], np.r_[top, top[0]]) + .40 * np.clip(1.055 - y, 0, 1); ys = np.linspace(.58, 1.07, 26); gy, ga = np.clip(np.searchsorted(ys, y), 0, 25), (a % (2 * np.pi) / 2 / np.pi * 72).astype(int) % 72; tab_ = np.zeros((26, 72)); np.maximum.at(tab_, (gy, ga), R / w); from scipy.ndimage import maximum_filter; tab_ = gaussian_filter(maximum_filter(tab_, (3, 5), mode=('nearest', 'wrap')), (1., 1.5), mode=('nearest', 'wrap')); m = map_coordinates(np.c_[tab_, tab_[:, :1]], [(y - ys[0]) / (ys[1] - ys[0]), a % (2 * np.pi) / 2 / np.pi * 72], order=1, mode='nearest'); k = np.where(y < 1.075, 1 / np.maximum(m, 1), 1.); o = P.copy(); o[:, 0] *= k; o[:, 2] = cen + (o[:, 2] - cen) * k; return o
def slimmed(F):
    for i, (n, f, a) in enumerate(GEAR['gear_chest']):
        if n in ('linen', 'wool'): q = a['POSITION'][:, 1] < 1.075; P = a['POSITION'].astype(float); P[q] = slim(P[q], F); GEAR['gear_chest'][i] = (n, f, dict(a, POSITION=P.astype('<f4')))
    L = np.concatenate([a['POSITION'][np.unique(F_)].astype(float) for n, F_, a in GEAR['gear_chest'] if n == 'linen']); CLOTHED['skirt'] = L[L[:, 1] < 1.062]; return F
CLOTHED = {}

# ---------------------------------------------------------------- the pieces, and what they hang on
WIDE = 2.95; TAU = 2 * np.pi
class Store:
    """Keeps every piece with what it is tied to; the weights come at the end, on the real side."""
    def __init__(s): s.parts = []
    def add(s, p, bind=None, col=None, stuff=None, slot=None, glow=None, eps=.014, soft=6, w=None, mirror=False):
        if col is not None: p.col = p.col * np.asarray(col)
        if stuff is not None: p.stuff[:] = stuff
        if slot is not None: p.slot[:] = slot
        if glow is not None: p.glow[:] = glow
        p.bind, p.tie, p.soft, p.twin, p.pair = bind if bind is not None else p.bind, w, soft, False, mirror; s.parts.append(p)
        if mirror: q = p.copy().flip(); q.twin = True; q.f = q.f[:, ::-1]; s.parts.append(wind(q))
        return p
UPS = np.array([(0, 0), (.5, .561), (.60, .64), (1.005, 1.053), (1.21, 1.29), (1.412, 1.497), (1.465, 1.548), (1.546, 1.66)])
class CaiMoi(human.Human):
    def __init__(s, F, right=False):
        s.right = right; g = -1. if right else 1.; m = A(g, 1, 1); a, b = ('r', 'l') if right else ('l', 'r'); s.side = a; fl = lambda q: q[::-1] if right else q; s.F = dict(trunk=fl(F['trunk']), arm=fl(F['arm_' + a]), arms=fl(F['arms']), leg=fl(F['leg_' + a])); s.k = K; s.hk = 1.; s.wide = .92; s.limb = 1.04; s.belly = 0.; s.fem = 0.; s.seed = 2; s.TR = ['hips', 'spine', 'chest']; s.ARML = ['chest', 'claviL', 'armL', 'foreL']
        j = lambda n: at_(a + n) * m; mid = lambda n: at_(n) * [0, 1, 1]
        s.J = dict(hips=A(0, 1.053, .015), spine=mid('abdomen2'), chest=mid('chest'), neck=mid('neck'), head=mid('head'), clavi=j('Collar'), arm=j('Shldr'), fore=j('ForeArm'), hand=j('Hand'), thigh=j('Thigh'), shin=j('Shin'), foot=j('Foot'), toe=j('Toe')); J = s.J
        s.d, s.d2 = unit(J['fore'] - J['arm']), unit(J['hand'] - J['fore']); out = lambda d: unit(A(.80, .60, 0) - d * (A(.80, .60, 0) @ d)); s.bd, s.bd2 = out(s.d), out(s.d2); q = J['toe'] - J['foot']; s.fd = rot((0, 1, 0), np.arctan2(q[0], q[2])); s.M = Store(); s.m = m
        s.trunk = s.sample(A(-.36, .84, -.27), A(.36, 1.63, .25), .005, 'trunk', .010); s.body = s.sample(A(-.56, .84, -.27), A(.56, 1.63, .25), .005, 'trunk', .010); s.body.d = np.minimum(s.body.d, s.read(s.body, 'arms') + .010); s.coat = s.trunk.like(); s.coat.d -= .022
        S = CLOTHED['skirt'] * m; a_ = np.arctan2(S[:, 0], S[:, 2]) % TAU; s.sk_y = np.linspace(.60, 1.06, 24); tr = cKDTree(np.c_[np.cos(a_) * .2, np.sin(a_) * .2, S[:, 1]]); an = np.arange(72) / 72 * TAU; YY, AA = np.meshgrid(s.sk_y, an, indexing='ij'); d, i = tr.query(np.c_[(np.cos(AA) * .2).ravel(), (np.sin(AA) * .2).ravel(), YY.ravel()], k=8); s.sk_r = (np.hypot(S[i, 0], S[i, 2]).max(1) * (d[:, 0] < .04)).reshape(YY.shape)
    def grid(s, c): return np.stack(np.meshgrid(*c.ax, indexing='ij'), -1)
    def read(s, c, n):      # the field as it stands at the places of a clay
        ix = [(a - LO[i]) / CELL for i, a in enumerate(c.ax)]; return map_coordinates(s.F[n], np.stack(np.meshgrid(*ix, indexing='ij')), order=1, mode='nearest')
    def sample(s, lo, hi, res, n, add=0.): c = Clay(lo, hi, res); c.d = np.float32(s.read(c, n) + add); return c
    def up(s, y): return np.interp(y, UPS[:, 0], UPS[:, 1]) if np.max(y) < 1.546 else 1.66 + (np.asarray(y) - 1.546) * K
    def sleeves(s, c, grow, cuff=1., loose=0., k=.03):      # his real arm, as far as the cuff
        J = s.J; L = np.linalg.norm(J['hand'] - J['fore']); q = s.grid(c); both = c.lo[0] < -.3; q[..., 0] = np.abs(q[..., 0]) if both else q[..., 0]; a = s.read(c, 'arms' if both else 'arm') + .010 - grow - loose * .5; a = gaussian_filter(np.clip(a, -.05, .05), .016 / (c.ax[0][1] - c.ax[0][0])) - .004 if cuff < 0 else a; c.d = np.float32(np.minimum(c.d, np.maximum(a, (((q - J['fore']) @ (s.d2 if cuff > 0 else s.d) / L - cuff) * L)))); return c
    def ring(s, c, y, n=40, cen=(0, 0, 0), lift=0., tilt=0.): return human.Human.ring(s, c, y, n, cen if any(np.asarray(cen)) else (0, 0, -.02), lift, tilt)
    def skirt(s, y0, y1, flare=.10, folds=9, amp=.012, col='8a8578', trim=None, split=0., grow=.014, rows=18, cols=72, a0=0., a1=TAU, thick=.005, stuff=CLOTH, hem=0., legs=1., slot=0, wave=1., base=None, trimw=.06, trimslot=0, bend=None, edgefn=None):
        """Hangs from the waist and stays outside the linen skirt he wears below it."""
        rows, cols = rows * 2 - 1, cols * 2 - 1; T, Q = np.meshgrid(np.linspace(0, 1, rows), np.linspace(a0, a1, cols), indexing='ij'); n = 96; Y0 = max(y0, .87); p, _ = s.ring(s.trunk, Y0, n, lift=grow, cen=(0, 0, -1e-6)); r0 = np.hypot(p[:, 0], p[:, 2]); r0 = gaussian_filter(r0, 2., mode='wrap'); R0 = np.interp(Q % TAU, np.arange(n + 1) / n * TAU, np.r_[r0, r0[0]]); g = np.random.default_rng(s.seed + int(y1 * 100)); ph = g.random(3) * 6
        Y = y0 + (y1 - y0) * T + (hem * np.sin(Q * 5 + ph[2]) * T if hem else 0); f = np.sin(Q * folds + ph[0]) + .4 * np.sin(Q * folds * 2.1 + ph[1]) if folds else 0.; R = R0 + flare * T + amp * f * smooth(.05, .8, T)
        S_ = gaussian_filter(np.c_[s.sk_r, s.sk_r[:, :1]], (1., 1.)); u = np.stack([(Y - s.sk_y[0]) / (s.sk_y[1] - s.sk_y[0]), (Q % TAU) / TAU * 72]); under = map_coordinates(S_, u, order=1, mode='nearest') + .009 + (grow - .014) * .9; R = np.maximum(R, gaussian_filter(np.maximum(R, under * smooth(-.1, .12, T) + R * (1 - smooth(-.1, .12, T))), (1.5, 2.), mode='nearest'))
        if edgefn is not None: Y = Y + T * edgefn(Q)
        G = np.stack([np.sin(Q) * R, Y, np.cos(Q) * R], -1); G = bend(G, T, Q) if bend is not None else G; p = sheet(G, thick, np.stack([np.sin(Q), Q * 0, np.cos(Q)], -1), ((y0 - y1), (a1 - a0) * .2), stuff=stuff, slot=slot, col=hexc(col)); q = np.concatenate([T.ravel()] * 2); e = smooth(1 - trimw, 1 - trimw + .005, q)[:, None]
        if trim is not None: p.col[:len(q)] = p.col[:len(q)] * (1 - e) + hexc(trim) * e
        s.M.add(p, '@vay'); return p, G
    def hands(s, col=None, skin='d9a27c', glove=True, slot=0, grow=0., tris=3000):
        """A glove over his real hand."""
        J = s.J; k = (ARM > .3) & (LEFT != s.right); P = SP[k] * s.m; L = np.linalg.norm(J['hand'] - J['fore']); t = (P - J['fore']) @ s.d2 / L; q = P[t > .66]; lo, hi = q.min(0) - .02, q.max(0) + .02; res = .0022; c = Clay(lo, hi, res / clay.ROUGH); real = field(k, lo if not s.right else A(-lo[0] - (len(c.ax[0]) - 1) * c.res, lo[1], lo[2]), c.d.shape, c.res, .03); c.d = np.float32((real[::-1] if s.right else real) - .0028 - grow); g = s.grid(c); t = (g - J['fore']) @ s.d2 / L; c.d = np.maximum(c.d, np.float32((.72 - t) * L)); s.handclay = c
        p = c.part(tris * 1.4, stuff=LEATHER, slot=slot); p.col[:] = hexc(col); s.M.add(p, '@skin', mirror=True)
    def boots(s, high=.36, col='4a3222', grow=.012, straps=2, buckle=human.GOLD, cuffcol=None, fur=None, slot=0, soft=0.):
        J = s.J; F, N = J['foot'], J['shin']; top = s.up(high); c = s.sample(A(F[0] - .14, -.03, -.17), A(F[0] + .17, top + .06, .24), .004, 'leg', .006 - grow * .8); ax = lambda y: F + (N - F) * ((np.asarray(y) - F[1]) / (N[1] - F[1]))[..., None] if np.ndim(y) else F + (N - F) * ((y - F[1]) / (N[1] - F[1])); y = c.ax[1][None, :, None]
        c.bend(lambda p: -((1 - np.abs(2 * noise(np.stack([p[:, 0] * 12, p[:, 1] * 46 + p[:, 2] * 30, p[:, 2] * 14], 1) + s.seed) - 1)) ** 2 - .35) * .006 * (.3 + np.exp(-((p[:, 1] - F[1] - .03) / .045) ** 2)) * (1 + soft) * smooth(.0, .05, p[:, 1])); foot = c.like(); c.d = np.maximum(c.d, np.float32(np.maximum(-.002 - y, y - top))); shell = c.like(); inner = foot.d + min(.007, grow * .6); shell.d = np.maximum(c.d, -np.maximum(inner, top - .05 - y).astype(np.float32)); s.boot = c      # hollow at the top, or the lid of it would show
        bind = ['shinL', 'footL', 'toeL']; p = shell.part(5200, stuff=LEATHER, slot=slot); p.col[:] = hexc(col); s.M.add(p, bind, mirror=True); so = foot.like(); so.d = np.float32(so.d - .004); so.d = np.maximum(so.d, np.float32(np.maximum(-.014 - y, y - .010))); fl = np.max(so.d[:, (c.ax[1] > .002) & (c.ax[1] < .012)], 1); so.d = np.maximum(np.where(y < .004, np.repeat(fl[:, None], len(c.ax[1]), 1), so.d), np.maximum(-.014 - y, y - .010)).astype(np.float32); s.M.add(so.part(900, stuff=LEATHER, col=hexc('241912')), ['footL', 'toeL'], mirror=True)
        sb = lambda y, w=.014, cl='3a2618', lift=.002: s.band(c, y, w, .004, cl, ['shinL', 'footL'], cen=ax(y), mirror=True, lift=lift)
        for i in range(straps): y_ = F[1] + .045 + i * (top - F[1] - .09) / max(straps, 1) + .02; r, pts, nn = sb(y_); j = int(np.argmax(pts[:, 2] + .6 * pts[:, 0])); s.buckle(pts[j], nn[j], .013, buckle, ['shinL', 'footL'], mirror=True)
        if cuffcol: sb(top - .018, .034, cuffcol, .003)
        if fur: a = np.arange(24) / 24 * TAU; m = ax(top); r = c.hit(np.stack([m[0] + .2 * np.cos(a), np.full(24, top - .012), m[2] + .2 * np.sin(a)], 1), np.stack([-np.cos(a), a * 0, -np.sin(a)], 1)); s.furband(r, 160, .05, .008, fur, bind, seed=3, mirror=True)
        return c
    # the old skull stood in an egg C0, R0; his head and the hair laid flat fill this one
    HS, HO = A(1.03, .90, .91), A(0, 1.736 - .1085 * .90, .0025)
    def onhead(s, p, bind='head', w=None): p.v = p.v * s.HS + s.HO; p.n = unit(p.n / s.HS); s.M.add(p, 'head', soft=0); return p
    def cloak(s):
        X = pickle.load(open(CAI + '/xuong.pkl', 'rb')); b = X['bind'][:, :, [0, 2, 1]] * [TALL, TALL, -TALL]; r, c = 97, 127; s.G = zoom(b, (r / b.shape[0], c / b.shape[1], 1), order=3, grid_mode=False); T, U = np.meshgrid(np.linspace(0, 1, r), np.linspace(-.5, .5, c), indexing='ij'); s.capet, s.capeu = T, U * WIDE; H, M = b.shape[:2]; s.br = np.round(np.r_[1, 3, 5, 7, 9, np.linspace(12, H - 1, 10)]) / (H - 1); s.bc = np.round(np.r_[0, 1, 3, 5, np.linspace(8, M - 9, 8), M - 6, M - 4, M - 2, M - 1]) / (M - 1)
    def capew(s, r, u):
        a = np.interp(np.asarray(r, float).ravel(), s.br, np.arange(len(s.br))); b = np.interp(np.asarray(u, float).ravel() / WIDE + .5, s.bc, np.arange(len(s.bc))); a0 = np.clip(a.astype(int), 0, len(s.br) - 2); b0 = np.clip(b.astype(int), 0, len(s.bc) - 2); a, b = a - a0, b - b0; n0 = IX['cape_00_00']; return np.stack([n0 + (a0 + i) * len(s.bc) + b0 + j for i, j in ((0, 0), (0, 1), (1, 0), (1, 1))], 1), np.stack([(1 - a) * (1 - b), (1 - a) * b, a * (1 - b), a * b], 1)


# ---------------------------------------------------------------- the old book of things, read with new eyes
src = open(NAN + '/gear.py').read(); src = src[:src.index('# ---------------------------------------------------------------- the workshop')]
for a, b in ((r'q = \(r - \.005 \* i\) \* k; c\.ball', 'q = (r + .008 - .005 * i) * k; c.ball'), (r'h\.sleeves\(c, \.017, \.16, \.012\)', 'h.sleeves(c, .017, -.25, .012)'), (r'shoulders\(h, 1, \.094, \.04', 'shoulders(h, 1, .112, .04'),
             (r'h\.M\.add\(locks\(r, A\(\.25', 'h.M.add(locks(h.body.onto(r, .034), A(.25'), (r'F \+ A\(s \* \.050, \.075 - \.010 \* i, -\.030 - \.004 \* i\) \* k', 'F + h.fd @ A(s * .038, .072 - .010 * i, -.022 - .004 * i)'), (r'gem_\(F \+ A\(s \* \.055, \.065, -\.018\) \* k', 'gem_(F + h.fd @ A(s * .044, .062, -.012)'), (r'\(0, \.182, \.124\), \(0, \.2, 1\)', '(0, .180, .106), (0, .2, 1)'), (r'\(s \* \.012, \.180, \.126\)', '(s * .012, .178, .108)'),
             (r'hexc\(.8a1a2a.\), GOLD, 1, \.056', "hexc('8a1a2a'), GOLD, 1, .078"),
             (r'up\(1\.03\), \.022, \.006, .3a2a1e.', "up(1.015), .030, .008, '3a2a1e'"),
             (r'A\(0, 0, \.070\) \* k, \(0, \.55, 1\)', 'h.fd @ A(0, 0, shin_out(h, .30 + .22 * i)), h.fd @ A(0, .55, 1)'),      # the spikes of the shin sit on the plate
             (r'c\.d -= \.017;', 'c.d -= .017; c.d = np.maximum(c.d, np.float32(np.abs(c.ax[0][:, None, None]) - .200));'),
             (r'\.036\)\n    for i in range\(10\)', '.050)\n    for i in range(10)'), (r'np\.linspace\(-\.75, 1\.35, 26\)', 'np.linspace(-.98, 1.35, 26)'),
             (r'bd = A\(\.766, \.643, 0\)', 'bd = h.bd'), (r'rows=5\)', 'rows=15)'), (r'\[h\.M\.add\(spike\(F \+ A\(\.006 \+ \.020 \* j, -\.052, \.165\) \* k, \(\.15 \* j, -\.25, 1\)', '[h.M.add(spike(F + h.fd @ A(.004 + .020 * j, -.052, .178), h.fd @ A(.15 * j, -.25, 1)')): src, n = re.subn(a, b, src); assert n, a
ns = dict(__name__='kho_cu', __file__=NAN + '/gear.py'); exec(compile(src, NAN + '/gear.py', 'exec'), ns); g_ = lambda n: ns[n]; METAL_ = METAL
def vest(h, grow, low=.985, neck=1.445, hole=.150, bend=None, tris=6500, wide=.115, bind=None, inner=.012, **kw):
    """A shell over the trunk; the holes are cut where his arms really come out."""
    up = h.up; c = h.trunk.like(); hard = kw.get('stuff') in (METAL, WOOD); t = gaussian_filter(h.trunk.d, 2.6 if hard else 1.2) if True else 0; t = np.minimum(t, h.trunk.d); c.d = np.float32(t - grow); y = c.ax[1][None, :, None]; x = np.abs(c.ax[0][:, None, None]); c.d = np.maximum(c.d, np.float32(up(low - (.045 if hard else 0)) - y)); arm = h.read(c, 'arms') + .010; c.d = np.maximum(c.d, np.float32(np.minimum(gaussian_filter(.034 - arm, 2.), x - .136 + .10 * np.clip(1.36 - y, 0, .3)) * .9)); c.d = np.maximum(c.d, np.float32(np.where(x < wide * h.k, y - up(neck), -1))); c.d = np.maximum(c.d, np.float32(np.maximum(y - up(1.462), x - .152))); q = h.trunk.like(); q.d = np.float32(t - grow); c.d = np.maximum(c.d, np.float32(-(t - max(grow - inner, 0))))
    if bend: c.bend(bend)
    p = c.part(tris * 1.6, **kw); p.edge = np.maximum(np.exp(-((p.v[:, 1] - up(low)) / .008) ** 2), np.exp(-((p.v[:, 1] - up(neck)) / .006) ** 2)); h.M.add(p, bind or h.TR + ['claviL', 'claviR'], eps=.02, soft=8); h.coat = q; return q, p
def gorget(h, col, rim, grow=.012, stuff=METAL):
    for y, w, l in ((1.458, .024, .012), (1.484, .020, .010)):
        P, N = h.ring(h.trunk, h.up(y), 60, (0, 0, -.045), grow + l, -.30); r = np.hypot(P[:, 0], P[:, 2] + .045); r = gaussian_filter(np.minimum(r, .118), 2., mode='wrap'); a = np.arange(60) / 60 * TAU; P = np.stack([np.sin(a) * r, h.up(y) - .030 * np.cos(a), -.045 + np.cos(a) * r], 1); h.M.add(tube(P, np.tile([.005, w], (60, 1)), 8, ref=np.stack([np.sin(a), .45 + 0 * a, np.cos(a)], 1), closed=True, shape=ns['SQ'], stuff=stuff, col=col, edge=.4), ['chest', 'neck'], eps=.04)
def knuckles(h, col, stuff=METAL, r=.0125, spikes=0., rim=None):
    """Small plates over the backs of his real hand and fingers."""
    J = lambda n: at_(h.side + n) * h.m; hd = h.J['hand']; I, M_, P_ = J('Index1'), J('Mid1'), J('Pinky1'); u = unit((I + P_) / 2 - hd); o = unit(np.cross(u, I - P_)); o = o if o @ h.bd2 > 0 else -o; on = lambda m, o_, l=.001: h.handclay.hit((m + o_ * .05)[None], -o_, l, .12)[0]; w = unit(np.cross(u, o)); L = np.linalg.norm(M_ - hd); W_ = np.linalg.norm(I - P_) / 2 + .006; m = on(hd + u * L * .52, o)
    p = slab(np.array([(-.8 * W_, -.42 * L), (-W_, .20 * L), (-.9 * W_, .36 * L), (.9 * W_, .36 * L), (W_, .20 * L), (.8 * W_, -.42 * L)]), .005, .0022, stuff=stuff, col=col, dome=.004).map(np.stack([w, u, o], 1), m); h.M.add(p, '@b:Hand', mirror=True, soft=0)
    for f in ('Index', 'Mid', 'Ring', 'Pinky'):
        q = [J(f + str(i)) for i in (1, 2, 3)]; q.append(q[2] + (q[2] - q[1]) * .85); z = .86 if f == 'Pinky' else 1.
        for j in range(3):
            v = q[j + 1] - q[j]; l = np.linalg.norm(v); v = v / l; e = unit(o - v * (o @ v)); a = np.cross(v, e); c = on(q[j] + v * l * .5, e, .0005); h.M.add(slab(np.array([(-.0085, -.42 * l), (-.0092, .25 * l), (0, .46 * l), (.0092, .25 * l), (.0085, -.42 * l)]) * [z, 1], .0040, .0015, stuff=stuff, col=col, dome=.0025).map(np.stack([a, v, e], 1), c), '@b:%s%d' % (f, j + 1), mirror=True, soft=0)
            k = on(q[j], e, 0.)
            if j == 0: h.M.add(ns['ball'](k, .0082 * z, 10, .8, stuff=stuff, col=col if rim is None else rim), '@b:%s1' % f, mirror=True, soft=0)
            if j == 0 and spikes: h.M.add(ns['spike'](k, e + v * .3, spikes, .0062, v, .3, 9, 8, stuff=BONE, col=ns['BONEC']), '@b:%s1' % f, mirror=True, soft=0)
            if j == 2 and spikes: h.M.add(ns['spike'](q[2] + v * l * .55, v, spikes * .9, .0066, -e, .5, 9, 8, stuff=BONE, col=ns['BONEC']), '@b:%s3' % f, mirror=True, soft=0)
def greave(h, col, stuff=METAL, rim=None, top=.43, grow=.009, ridge=.006, foot=True, slot=0):
    """Plates cut from the shape of the boot itself: one before the shin, a cap on the knee, and hoops over the foot, square to where the foot points."""
    F, N = h.J['foot'], h.J['shin']; b = h.boot; X, Y, Z = np.meshgrid(*b.ax, indexing='ij'); ax = F + (N - F) * ((Y - F[1]) / (N[1] - F[1]))[..., None]; w = h.fd.T @ np.stack([X - ax[..., 0], 0 * X, Z - ax[..., 2]]).reshape(3, -1); wx, wz = w[0].reshape(X.shape), w[2].reshape(X.shape); y1 = h.up(top) - .010; y0 = .125
    c = b.like(); c.d = np.float32(gaussian_filter(b.d, 2.) - grow - ridge * np.exp(-np.abs(wx) / .012)); c.d = np.maximum(c.d, np.float32(np.maximum(np.maximum(y0 + 1.6 * np.maximum(np.abs(wx) - .012, 0) - Y, Y - y1 + .8 * np.abs(wx)), .004 - wz) * .8)); c.d = np.maximum(c.d, -(b.d - .001)); p = c.part(1700, stuff=stuff, col=col, slot=slot); wxp = ((p.v - (F + (N - F) * ((p.v[:, 1] - F[1]) / (N[1] - F[1]))[:, None])) @ h.fd)[:, 0]; e = p.v[:, 1] + .8 * np.abs(wxp); p.edge = np.maximum(smooth(y1 - .014, y1 - .004, e), smooth(.006, .0, np.abs(wxp)) * .7)
    if rim is not None: q = e > y1 - .008; p.col[q] = rim; p.stuff[q] = METAL
    h.M.add(p, ['shinL'], mirror=True, soft=0); K = N + h.fd @ A(0, .012, .02); q = Clay(K - .12, K + .12, .004); leg = h.read(q, 'leg') + .006; E = h.grid(q) - K; e = E @ h.fd; r_ = np.sqrt(e[..., 0] ** 2 + (e[..., 1] * .95) ** 2); d = gaussian_filter(leg, 3.) - .013 - .008 * np.exp(-np.abs(e[..., 1]) / .012) - .010 * smooth(.07, .0, r_); q.d = np.float32(np.maximum(np.maximum(d, -(leg - .006)), np.maximum(r_ - .068, .012 - e[..., 2]) * .9)); p = q.part(1300, stuff=stuff, col=np.asarray(col) * .97, slot=slot); rr = (p.v - K) @ h.fd; p.edge = smooth(.052, .064, np.hypot(rr[:, 0], rr[:, 1] * .95))
    if rim is not None: k = np.hypot(rr[:, 0], rr[:, 1] * .95) > .0625; p.col[k] = rim; p.stuff[k] = METAL
    h.M.add(p, ['thighL', 'shinL'], mirror=True, soft=0)
    if not foot: return
    for i in range(5):
        z0 = -.002 + .036 * i; c = b.like(); c.d = np.float32(gaussian_filter(b.d, 1.) - grow * .8 - .0012 * (4 - i)); w_ = h.fd.T @ np.stack([X - F[0], 0 * X, Z - F[2]]).reshape(3, -1); wz = w_[2].reshape(X.shape); c.d = np.maximum(c.d, np.float32(np.maximum(np.maximum(z0 - wz, wz - z0 - .044), np.maximum(.028 - Y, Y - .120)))); c.d = np.maximum(c.d, -(b.d - .001)); p = c.part(420, stuff=stuff, col=np.asarray(col) * (1 - .04 * i), slot=slot); p.edge = smooth(z0 + .030, z0 + .040, ((p.v - F) @ h.fd)[:, 2]); h.M.add(p, 'toeL' if i == 4 else 'footL', mirror=True, soft=0)
def shin_out(h, u):      # how far the plate stands before the bone, at this height
    F_, N_ = h.J['foot'], h.J['shin']; z = np.linspace(.02, .16, 200); q = F_ + (N_ - F_) * u + (h.fd @ np.array([0 * z, 0 * z, z])).T; d = h.boot.at(q); return float(z[np.argmax(d > 0)]) + .012
def clasp(h, parts, x=.098, both=True):      # on the front corners of the cloak itself, where it is held
    for c in (.012, .988): P, N = h.on_sheet(h.G, [.075], [c], .010); q = join([e.copy() for e in parts]).map(frame(unit(N[0] * [1, .3, 1] + A(0, .1, .6))), P[0]); h.M.add(q, w=h.capew(np.full(len(q.v), .075), np.full(len(q.v), (c - .5) * WIDE)))
ns.update(shin_out=shin_out, clasp=clasp, greave=greave, vest=vest, gorget=gorget, knuckles=knuckles, WIDE=WIDE); SQ = ns['SQ']

# ---------------------------------------------------------------- weights
TO = dict(hips=['pelvis'], spine=['abdomen', 'abdomen2'], chest=['chest'], neck=['neck'], head=['head'], clavi=['Collar'], arm=['Shldr'], fore=['ForeArm'], hand=['Hand'], thigh=['Thigh'], shin=['Shin'], foot=['Foot'], toe=['Toe', 'BigToe'])
def names_of(b, twin):
    if b[:3] == '@b:': return [('r' if twin else 'l') + b[3:]]
    s = b[-1] if b[-1] in 'LR' else ''; q = TO[b[:-1] if s else b]; s = s if not twin else dict(L='R', R='L').get(s, s); return [(s.lower() + n) if s else n for n in q]
co = next(a for n, F, a in GEAR['gear_chest'] if n == 'leather'); kc = co['POSITION'][:, 1] > 1.0; RP = np.concatenate([SP[::3], co['POSITION'][kc].astype(float)]); RW = np.concatenate([SW[::3], tab(co['JOINTS_0'][kc].astype(int), co['WEIGHTS_0'][kc])]); RT = cKDTree(RP); ALLT = {}
def soften(v, allow, wide=.030):      # from what lies next to it on him, of the bones allowed only
    ids = sorted({IX[n] for n in allow}); key = tuple(ids)
    if key not in ALLT: q = RW[:, ids].sum(1) > .25; ALLT[key] = (cKDTree(RP[q]), RW[q][:, ids])
    t, w = ALLT[key]; d, i = t.query(v, k=40); d = d - d[:, :1]; g = np.exp(-(d / wide) ** 2); o = np.einsum('nk,nkc->nc', g, w[i]); o /= o.sum(1, keepdims=True); W = np.zeros((len(v), len(BN)), np.float32); W[:, ids] = o; return W
def blocks(p):      # which points hang together
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, u = np.unique(p.v.round(5), axis=0, return_inverse=True); u = u.ravel(); f = u[p.f]; return connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (u.max() + 1,) * 2), False)[1][u]
def weigh(p, stiff):
    n = len(p.v); W = np.zeros((n, len(BN)), np.float32); b = p.bind
    if p.tie is not None: np.add.at(W, (np.arange(n)[:, None], p.tie[0]), p.tie[1]); return W
    if b == '@vay': W[:, IX['pelvis']] = 1; return W
    if b == '@skin':
        s = 'r' if p.twin else 'l'; ids = [i for i, m in enumerate(BN) if m[:1] == s and any(m[1:].startswith(e) for e in ('ForeArm', 'Hand', 'Thumb', 'Index', 'Mid', 'Ring', 'Pinky', 'Carpal'))]; k = (ARM > .3) & (LEFT != p.twin); d, i = cKDTree(SP[k]).query(p.v, k=8); g = np.exp(-(d / .006) ** 2) + 1e-9; w = np.einsum('nk,nkc->nc', g, SW[k][i][:, :, ids]); W[:, ids] = w / w.sum(1, keepdims=True); return W
    one = isinstance(b, str); b = [b] if one else list(b); trunk = set(b) & {'hips', 'spine', 'chest'}
    if one and not trunk: W[:, IX[names_of(b[0], p.twin)[0]]] = 1; return W
    if set(b) <= {'claviL', 'armL', 'chest'} and 'armL' in b and 'chest' not in b: s = 'r' if p.twin else 'l'; f = .55 if 'claviL' in b else 0.; W[:, IX[s + 'Collar']] = f; W[:, IX[s + 'Shldr']] = 1 - f; return W      # plates on the shoulder do not bend
    if trunk and 'armL' in b and np.abs(p.v[:, 0]).max() > .24:      # a coat with sleeves goes as the shirt under it goes, arms and all
        L = [a_ for n_, _, a_ in GEAR['gear_chest'] if n_ == 'linen']; LP = np.concatenate([a_['POSITION'] for a_ in L]).astype(float); LJ, LW = [np.concatenate([a_[k_] for a_ in L]) for k_ in ('JOINTS_0', 'WEIGHTS_0')]; d, i = cKDTree(LP).query(p.v, k=24, workers=4); g = np.exp(-((d - d[:, :1]) / .018) ** 2); g /= g.sum(1, keepdims=True)
        for k_ in range(24):
            for c_ in range(4): np.add.at(W, (np.arange(n), LJ[i[:, k_], c_].astype(int)), LW[i[:, k_], c_] * g[:, k_])
        t = smooth(.125, .195, np.abs(p.v[:, 0]))[:, None]; allow = [m for q in ['hips', 'spine', 'chest'] + [e for e in b if 'clavi' in e] for m in names_of(q, p.twin)]; return W * t + soften(p.v, allow) * (1 - t)      # his body in it goes as every other coat
    allow = [m for q in (['hips', 'spine', 'chest'] + [e for e in b if 'clavi' in e] if trunk else b) for m in names_of(q, p.twin)]; l = blocks(p); v = p.v.copy(); m = np.bincount(l); far = np.zeros(len(m))
    c = np.stack([np.bincount(l, p.v[:, i]) / m for i in range(3)], 1); np.maximum.at(far, l, np.linalg.norm(p.v - c[l], axis=1)); small = far < .075; v = np.where(small[l][:, None], c[l], v); W = soften(v, allow)
    if stiff and trunk: a = (smooth(1.17, 1.29, v[:, 1]) * .9)[:, None]; W = W * (1 - a); W[:, IX['chest']] += a[:, 0]
    return W
def four(W): o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w = np.where(w < .01, 0, w); w /= w.sum(1, keepdims=True); return np.where(w > 0, o, 0).astype('<u2'), w.astype('<f4')

# ---------------------------------------------------------------- packing
NAMEOF = {CLOTH: 'linen', LEATHER: 'leather', WOOD: 'wood', BONE: 'bone', STONE: 'stone', HAIR: 'fur', FEATHER: 'feather', GLOW: 'glow', 14: 'mail', 15: 'scale', SKIN: 'leather'}
SIZE = dict(linen=.16, wool=.17, leather=.22, brass=.12, steel=.20, mail=.10, scale=.13, wood=.20, bone=.16, stone=.20, fur=.10, feather=.10, glow=.2)
def write(f, prims, extra):
    blob = bytearray(); views, acc = [], []; ch = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
    def put(a, c, t, **k): a = np.ascontiguousarray(a, ch[c]); blob.extend(b'\0' * (-len(blob) % 4)); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes)); acc.append(dict(bufferView=len(views) - 1, componentType=c, count=a.size if t == 'SCALAR' else len(a), type=t, **k)); blob.extend(a.tobytes()); return len(acc) - 1
    ibm = put(IB.transpose(0, 2, 1).reshape(-1, 16), 5126, 'MAT4'); nodes = json.loads(json.dumps(CLOAK.j['nodes'])); ps, mats = [], []
    for m, F, a in prims: mats.append(dict(name=m)); ps.append(dict(material=len(mats) - 1, indices=put(F.reshape(-1), 5125, 'SCALAR'), attributes=dict(POSITION=put(a['POSITION'], 5126, 'VEC3', min=a['POSITION'].min(0).tolist(), max=a['POSITION'].max(0).tolist()), NORMAL=put(a['NORMAL'], 5126, 'VEC3'), TEXCOORD_0=put(a['TEXCOORD_0'], 5126, 'VEC2'), COLOR_0=put(a['COLOR_0'], 5121, 'VEC4', normalized=True), JOINTS_0=put(a['JOINTS_0'], 5123, 'VEC4'), WEIGHTS_0=put(a['WEIGHTS_0'], 5126, 'VEC4'))))
    sk = dict(SK, inverseBindMatrices=ibm); j = dict(asset=dict(version='2.0'), scene=0, scenes=CLOAK.j['scenes'], nodes=nodes, meshes=[dict(name='gear', primitives=ps)], materials=mats, skins=[sk], accessors=acc, bufferViews=views, extras=extra); blob.extend(b'\0' * (-len(blob) % 4)); j['buffers'] = [dict(byteLength=len(blob))]; t = json.dumps(j).encode(); t += b' ' * (-len(t) % 4); open(f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(blob)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(blob), 0x004E4942) + blob)
def pack(name, parts, light, slot, stiff, more=()):
    p = join([q for q in parts]); W = np.concatenate([weigh(q, stiff) for q in parts]); src_ = np.concatenate([np.full(len(q.v), i) for i, q in enumerate(parts)]); others = join([Part(a['POSITION'].astype(float), F, a['NORMAL'].astype(float)) for m, F, a in GEAR['body'] if m.startswith('skin') or m == 'under'] + [Part(a['POSITION'].astype(float), F[:, ::-1], a['NORMAL'].astype(float)) for F, a in more]); ao = bones.shade(p, 28, .10, others) ** 1.05
    col = np.where((p.slot == 5)[:, None], hexc(light) * p.col, p.col); fire = p.glow; col = np.clip(col * (1 + .18 * np.clip(p.edge, 0, 1))[:, None], 0, 1) * np.where(fire > .25, 1, .38 + .62 * ao)[:, None]; J4, W4 = four(W); st = p.stuff; F = p.f[:, ::-1]; gold = (p.col[:, 0] > p.col[:, 2] * 1.4) & (p.col[:, 0] > .35); out = []; cls = np.array([NAMEOF.get(int(s), 'steel') for s in st], dtype=object); cls[(st == METAL) & gold] = 'brass'; cls[(p.glow > .25) & (st != STONE)] = 'glow'
    if slot == 'gear_cloak': cls[cls == 'linen'] = 'wool'
    fc = cls[F[:, 0]]
    for m in sorted(set(fc)):
        f = F[fc == m]; P3 = p.v[f]; fn = unit(np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0])); ax = np.argmax(np.abs(fn), 1); s = SIZE[m]
        if m in ('fur', 'feather', 'wood') and np.ptp(p.uv[f].reshape(-1, 2), 0).max() > .02: uv = p.uv[f] / s; ax = ax * 0
        else: uv = np.where((ax == 0)[:, None, None], P3[..., [2, 1]], np.where((ax == 1)[:, None, None], P3[..., [0, 2]], P3[..., [0, 1]])) / s
        key = f * 3 + ax[:, None]; u, inv = np.unique(key, return_inverse=True); vi = u // 3; U = np.zeros((len(u), 2)); U[inv.reshape(-1)] = uv.reshape(-1, 2); c = np.c_[np.clip(col[vi] * 255 + .5, 0, 255), np.clip(fire[vi] * 255, 0, 255) if m in ('glow', 'stone') else np.full(len(vi), 255)]; out.append((m, inv.reshape(-1, 3), dict(POSITION=p.v[vi].astype('<f4'), NORMAL=p.n[vi].astype('<f4'), TEXCOORD_0=U.astype('<f4'), COLOR_0=c.astype('u1'), JOINTS_0=J4[vi], WEIGHTS_0=W4[vi])))
    return out, len(p.f)
KEEP = dict(giap=[('gear_chest', 'linen', lambda P: P[:, 1] > -1), ('gear_chest', 'wool', lambda P: P[:, 1] < .72)], ung=[('gear_boots', 'wool', lambda P: P[:, 1] > .30)])      # what stays on under it: shirt and linen skirt; trousers
SLOT = dict(giap='gear_chest', ung='gear_boots', gang='gear_bracers', choang='gear_cloak', mu='gear_head', khien='gear_shield', phu='gear_charm')
STIFF = ('giap_tam', 'giap_bang', 'giap_vua', 'giap_la')
def hang(q, a):
    """A charm on the front of the coat, below the belt, lying against whatever he wears there and leaning as the cloth leans."""
    q.v = (q.v - [0, q.v[:, 1].max(), 0]) * .92; lo, hi = q.v.min(0), q.v.max(0); d = A(np.sin(a), 0, np.cos(a)); s_ = A(np.cos(a), 0, -np.sin(a)); o = A(0, 1.046, -.02)
    C = np.concatenate([a_['POSITION'].astype(float) for n, _, a_ in GEAR['gear_chest']]) - o; w = max(hi[0], -lo[0]) + .006; C = C[(np.abs(C @ s_) < w) & (C @ d > 0)]; r = C @ d; far = lambda y: r[np.abs(C[:, 1] - y) < .010].max(); t, b = far(-.004), far(lo[1]); t_ = np.arctan2(max(b - t, 0), -lo[1])
    n = d * np.cos(t_) + A(0, 1, 0) * np.sin(t_); up_ = np.cross(n, s_); R = np.stack([s_, up_, n], 1); y = np.linspace(lo[1], 0, 9); need = max(far(k * np.cos(t_)) - k * -np.sin(t_) for k in y) - lo[2] * np.cos(t_) + .003; q.map(R, o + d * need)
def make(name, F):
    t0 = time.time(); kind = name.split('_')[0]; slot = SLOT[kind]; more = []
    for g, m, ok in KEEP.get(kind, []):
        for n, f, a in GEAR[g]:
            if n == m: q = ok(a['POSITION']); more.append((g, m, f[q[f].all(1)], a))
    if name in ns['WORN']:
        f, meta = ns['WORN'][name]; h = CaiMoi(F)
        if kind == 'choang': h.cloak()
        f(h); parts = [q for q in h.M.parts if not q.twin]
        if any(q.pair for q in h.M.parts): r = CaiMoi(F, True); f(r); parts += [q for q in r.M.parts if q.twin]
    else:
        f, meta = ns['LOOSE'][name]; q = join([e for e in f() if e is not None]); h = CaiMoi(F); J = h.J
        if kind == 'phu': hang(q, .30); q.bind = '@vay'
        else: q.v = q.v * .9; top = q.v[:, 1].max(); z = unit(h.bd2 * [1, .35, 1] + A(0, 0, .25)); z = unit(z - h.d2 * (z @ h.d2)); y = -h.d2; q.map(np.stack([np.cross(y, z), y, z], 1), J['fore'] + h.d2 * max(.14, top - .10) + z * .092); q.bind = '@b:ForeArm'
        q.tie, q.soft, q.twin = None, 0, False; parts = [q]
    if kind == 'giap':      # the shirt lies under the armour everywhere, never a corner of it outside
        q = join([e for e in parts if e.bind != '@vay' and len(e.v) > 1500]); tr = cKDTree(q.v[::2]); new = []; pads = []; skin = cKDTree(np.concatenate([a['POSITION'] for n_, _, a in GEAR['body'] if n_ in ('under', 'skin_torso', 'skin_limb')]))
        for e in parts:
            if isinstance(e.bind, list) and 'armL' in e.bind and len(e.v) > 1500: sg = -1 if e.twin else 1; S_ = h.J['arm'] if sg > 0 else at_('rShldr'); u = h.d * [sg, 1, 1]; o_ = e.v - S_; o_ = o_ - np.clip(o_ @ u, 0, 1)[:, None] * u; k = (e.n * unit(o_)).sum(1) > .3; pads.append((cKDTree(e.v[k]), e.v[k], e.n[k]))
        for g, m, f_, a in more:
            P = a['POSITION'].astype(float).copy(); d, i = tr.query(P); lim = -.013; e = h.coat.at(P); k = smooth(.030, .012, d) * smooth(1.06, 1.12, P[:, 1]) * (P[:, 1] < 1.60); P = P - h.coat.slope(P) * (np.clip(e - lim, 0, .045) * k)[:, None]; 
            room = lambda P: np.maximum(skin.query(P)[0] - .005, 0)      # but never into his skin
            P0 = a['POSITION'].astype(float); m_ = P - P0; l_ = np.linalg.norm(m_, axis=1); P = P0 + m_ * np.minimum(1, room(P0) / np.maximum(l_, 1e-9))[:, None]
            for b in pads:      # and the sleeve under the plates of the shoulder
                d, i = b[0].query(P); n = b[2][i]; e = ((P - b[1][i]) * n).sum(1); P = P - n * (np.minimum(np.clip(e + .009, 0, .05), room(P)) * smooth(.040, .018, d) * (e > -.009))[:, None]
            new.append((g, m, f_, dict(a, POSITION=P.astype('<f4'))))
        more = new
    if kind == 'mu': hair_under(name, parts)
    light = meta['pal']['5']; prims, n = pack(name, parts, light, slot, name in STIFF, [(f_, a) for _, _, f_, a in more])
    for g, m, f_, a in more: u, i = np.unique(f_, return_inverse=True); prims.append((m, i.reshape(-1, 3), {k: v[u] for k, v in a.items()}))
    write('%s/%s.glb' % (OUT, name), prims, dict(slot=slot, name=name, light=light)); print('%-13s %-12s %6d triangles %5.1f s' % (name, slot, n, time.time() - t0), [m for m, _, _ in prims], flush=True)
def hair_under(name, parts):
    """His hair as it lies under this helmet: pressed inside the shell, falling free below its rim."""
    from trimesh import Trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector; T = np.fromfile(TOC, '<f4').reshape(-1, 9, 3).astype(float)
    if name == 'mu_tru': T[:] = 0; T.astype('<f4').tofile('%s/%s.toc' % (OUT, name)); return
    q = parts[0]; it = RayMeshIntersector(Trimesh(q.v, q.f, process=False)); c = A(0, 1.752, -.006); P = T.reshape(-1, 3) - c; r = np.linalg.norm(P, axis=1); d = P / r[:, None]; o = np.tile(c, (len(P), 1)); loc, i, _ = it.intersects_location(o, d, multiple_hits=True); m = np.full(len(P), 9.); np.minimum.at(m, i, np.linalg.norm(loc - c, axis=1)); k = np.clip((m - .004) / r, 0, 1).reshape(T.shape[:2])
    for a in range(1, 9): k[:, a] = np.minimum(k[:, a], k[:, a - 1] + .07)
    for a in range(7, -1, -1): k[:, a] = np.minimum(k[:, a], k[:, a + 1] + .10)
    (c + P.reshape(T.shape) * k[..., None]).astype('<f4').tofile('%s/%s.toc' % (OUT, name))
TOC = os.environ.get('TOC', '')
ALLNAMES = list(ns['WORN']) + [n for n in ns['LOOSE'] if n.split('_')[0] in ('khien', 'phu')]
if __name__ == '__main__':
    import multiprocessing as mp, traceback; os.makedirs(OUT, exist_ok=True); F = slimmed(fields()); todo = [n for n in ALLNAMES if not NAMES or any(n.startswith(q) for q in NAMES)]; print(len(todo), 'things', flush=True)
    def crew(j):
        bad = 0
        for n in todo[j::4]:
            try: make(n, F)
            except Exception: bad += 1; print('FAILED', n, traceback.format_exc()[-900:], flush=True)
        sys.exit(bad)
    ps = [mp.get_context('fork').Process(target=crew, args=(j,)) for j in range(4)]; [p.start() for p in ps]; [p.join() for p in ps]; sys.exit(sum(p.exitcode or 0 for p in ps))
