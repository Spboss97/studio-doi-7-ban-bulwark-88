"""Cai's weapons, taken from the game before (nan/arms.py: the soldier's sword, the woodman's axe, the hunter's bow, the bell staff), as .glb for Unreal, and how each rests on him.   python vu_khi.py WORK_DIR OUT_DIR [look]
Every weapon stands with its fist at (0,0,0), its shaft along z (up), its edge to -y: so it can also be laid into his hand. vu_khi.json: bone and place at rest, for a body 1.84 m tall, metres, x to his left, -y ahead, z up."""
import sys, os, json, struct; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); sys.path.insert(0, ROOT + '/nan')
import numpy as np, arms; from arms import *
D, OUT_ = sys.argv[1:3]; os.makedirs(OUT_, exist_ok=True); u_ = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def sheath(y0=.062, y1=.885, w0=.0345, d0=.0125, bands=(.215,), col='4a2f1e', x0=0.):      # leather over wood, just as wide as the blade, with a mouth and a tip of iron and rings for the hanger
    y = np.linspace(y0, y1, 40); t = (y - y[0]) / (y[-1] - y[0]); w = w0 * (1 - .25 * t) - .29 * w0 * smooth(.90, 1, t); d = d0 * (1 - .2 * t); IR = hexc('70767e'); sh = lambda a: 1 / (abs(np.cos(a)) ** 2.6 + abs(np.sin(a)) ** 2.6) ** (1 / 2.6); L = y1 - y0
    ring = lambda a, b, k: (lambda q: tube(np.stack([0 * q + x0, q, 0 * q], 1), np.stack([np.interp(q, y, w) + k * np.array([.3, 1, .8, .8, .8, 1, .3]), np.interp(q, y, d) + k * np.array([.3, 1, .8, .8, .8, 1, .3])], 1), 24, ref=A(1, 0, 0), shape=sh, stuff=METAL, col=IR, edge=.3))(np.linspace(a, b, 7))
    return [tube(np.stack([0 * y + x0, y, 0 * y], 1), np.stack([w, d], 1), 24, ref=A(1, 0, 0), shape=sh, stuff=LEATHER, col=hexc(col)), ring(y0 - .006, y0 + min(.038, L * .10), .0030), ring(y1 - min(.085, L * .16), y1 + .007, .0032), ball((x0, y1 + .009, 0), .008, stuff=METAL, col=IR)] + [ring(k, k + .020, .0032) for k in bands]
def quiver():      # hide sewn round a wooden mouth and foot, seven arrows in it, feathers out; along y from the nocks
    y = np.linspace(.20, .80, 30); t = (y - .20) / .60; r = .047 - .010 * t; g = np.random.default_rng(4); o = [tube(np.stack([0 * y, y, 0 * y], 1), np.stack([r, r * .78], 1), 28, stuff=LEATHER, col=hexc('5a3a24')), wrap(.215, .245, .046, hexc('2f1d12'), .012, .004), wrap(.44, .47, .042, hexc('2f1d12'), .012, .004), wrap(.755, .785, .0375, hexc('2f1d12'), .012, .004), lathe([(0, .802), (.036, .802), (.037, .790)], 20, stuff=LEATHER, col=hexc('2f1d12'))]
    o += [lathe([(.040, .197), (.047, .197), (.049, .203), (.047, .212), (.040, .206), (.036, .235), (0, .25)], 24, stuff=LEATHER, col=hexc('1c120b'))]
    for i in range(7): a = i * 2.4; q = .0 if i == 0 else .026; at_ = A(np.cos(a) * q, g.uniform(-.018, .018), np.sin(a) * q * .8); o += [p.copy().map(rot((0, 1, 0), g.uniform(0, 6)), at_) for p in arms.mui_ten()]
    return o
STRING = 77      # a stuff of its own: it bends when drawn
def string(): return [tube(np.stack([np.full(41, -.076), np.linspace(-.60, .60, 41), np.zeros(41)], 1), .0013, 6, stuff=STRING, col=hexc('d8cfb8'))]
def short(ps, *k):      # shafts made to his size: only the bare wood between grip and head, and below the grip, is drawn together. k: heights as built, heights as wanted
    a, b = np.array(k, float).T; f = lambda y: np.where(y < a[0], y - a[0] + b[0], np.where(y > a[-1], y - a[-1] + b[-1], np.interp(y, a, b)))
    for p in ps: p.v[:, 1] = f(p.v[:, 1])
    return ps
AXE = short(arms.riu_tieu(), (-.50, -.31), (-.11, -.11), (.11, .11), (.58, .32)); SPEAR = short(arms.giao_dan(), (-1.05, -.60), (-.16, -.16), (.12, .12), (.86, .55)); STAFF = short(arms.gay_chuong(), (-1.12, -1.12), (-.17, -.17), (.13, .13), (.66, .22))
SWORD = short(arms.kiem_linh(), (.10, .10), (.86, .715))      # the longer one struck his thigh and boots when he rolled: the scabbard is 70 cm now
THINGS = dict(kiem=SWORD, bao_kiem=sheath(y1=.738), dao=arms.dao_san(), bao_dao=sheath(.046, .425, .030, .0105, (.14,), x0=.004), ong_ten=quiver(), mui_ten=arms.mui_ten(), riu=AXE, thuong=SPEAR, cung=arms.cung_san() + string(), gay=STAFF); STUFF_ = {STRING: 'string', METAL: 'steel', WOOD: 'haft', LEATHER: 'leather', CLOTH: 'linen', STONE: 'gem', GLOW: 'gem', BONE: 'haft', FEATHER: 'linen'}
TURN = np.array([[0, 0, 1.], [-1, 0, 0], [0, 1, 0]])      # built: shaft y, edge x -> shaft z, edge -y
def glb(name, parts, out=None):
    """parts: (V, N, uv, colour, stuff names, F); written with y up as glTF wants"""
    blob = bytearray(); views, acc, prims, mats = [], [], [], []
    def put(a, comp, typ, **m): b = a.tobytes(); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=a.size if typ == 'SCALAR' else len(a), type=typ, **m)); blob.extend(b + b'\0' * (-len(b) % 4)); return len(acc) - 1
    V, N, U, C, K, F = parts; T = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])
    for s in sorted(set(K)):
        f = F[K[F[:, 0]] == s]; u, i = np.unique(f, return_inverse=True); v = (V[u] @ T.T).astype('<f4'); mats.append(dict(name=s)); prims.append(dict(material=len(mats) - 1, indices=put(i.reshape(-1).astype('<u4'), 5125, 'SCALAR'), attributes=dict(POSITION=put(v, 5126, 'VEC3', min=v.min(0).tolist(), max=v.max(0).tolist()), NORMAL=put((N[u] @ T.T).astype('<f4'), 5126, 'VEC3'), TEXCOORD_0=put(U[u].astype('<f4'), 5126, 'VEC2'), COLOR_0=put(np.round(np.clip(C[u], 0, 1) * 255).astype('u1'), 5121, 'VEC4', normalized=True))))
    j = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=name)], meshes=[dict(name=name, primitives=prims)], materials=mats, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])).encode(); j += b' ' * (-len(j) % 4)
    open('%s/%s.glb' % (OUT_, name), 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)); print(name, len(F), 'triangles', {s: int((K[F[:, 0]] == s).sum()) for s in set(K)}, 'size', np.ptp(V, 0).round(3), flush=True)
from bones import shade
MADE = {}
for n, ps in THINGS.items():
    p = join(ps); p.w = None; ao = shade(p, 40, .10); K = np.array([STUFF_[int(k)] for k in p.stuff]); V, N = p.v @ TURN.T, p.n @ TURN.T; q = np.abs(N).argmax(1); U = np.where((q == 0)[:, None], V[:, [1, 2]], np.where((q == 1)[:, None], V[:, [0, 2]], V[:, [0, 1]])) / .16
    MADE[n] = (V, N, U, np.c_[np.clip(p.col, 0, 1) * (.35 + .65 * ao)[:, None], np.clip(p.edge, 0, 1)], K, p.f); glb(n, MADE[n])
def lie(shaft, flat, at):      # shaft: where its top looks; flat: where its flat side looks
    z = u_(shaft); x = u_(np.asarray(flat, float) - z * (np.asarray(flat, float) @ z)); y = np.cross(z, x); return np.stack([x, y, z], 1), np.asarray(at, float)
# where they rest: the sword at the left hip, hilt ahead, tip down and behind; axe and bow crossed on the back, over the cloak
REST = dict(kiem=('pelvis', lie((.10, .50, -.86), (1, 0, 0), (.232, -.085, 1.105))), riu=('chest', lie((-.50, -.13, .86), (0, -1, 0), (.055, .288, 1.13))), thuong=('chest', lie((-.52, -.13, .84), (0, -1, 0), (.10, .312, 1.04))), cung=('chest', lie((.46, -.13, .88), (0, 1, 0), (-.01, .275, 1.20)))); REST['bao_kiem'] = REST['kiem']; REST.update({'%sdao_%s' % (k, s_): ('pelvis', lie((g * .08, .34, -.93), (1, 0, 0), (g * .226, -.045, 1.085))) for s_, g in (('l', 1), ('r', -1)) for k in ('', 'bao_')}, ong_ten=('pelvis', lie((-.10, .46, -.88), (0, -1, -.4), (-.262, -.105, 1.225))))
# --- the leather that carries them, laid on what he wears (body as it stands): a strap over the cloak with loops for axe and bow; the sword's hanger from the belt
import pickle, importlib.util; sp = importlib.util.spec_from_file_location('sew', HERE + '/../cai-moi/vai.py'); sew = importlib.util.module_from_spec(sp); sp.loader.exec_module(sew); T_ = sew.TALL; W = pickle.load(open(D + '/do.pkl', 'rb'))
tree = sew.bvh([(q['V'] * T_, q['F']) for q in W if q['name'] in ('cape', 'emblem', 'lame', 'coat', 'scarf')]); belt = sew.bvh([(q['V'] * T_, q['F']) for q in W if q['name'] in ('belt', 'flap')])
def lying(tr, a, b, n, d, lift):      # a line from a to b let down on him along d
    P, N = [], []
    for t in np.linspace(0, 1, n):
        p = np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t; h = tr.ray_cast((p - u_(d) * .5).tolist(), u_(d).tolist(), 1.); P.append(np.array(h[0]) if h[0] else p); N.append(-u_(d))
    P = np.array(P); i = np.arange(n); m = gaussian_filter1d(np.maximum.reduce([np.interp(i + k, i, P @ -u_(d)) for k in (-2, -1, 0, 1, 2)]), 2.5, mode='nearest'); P = P + ((m - P @ -u_(d)) + lift)[:, None] * -u_(d); return P, np.array(N)
from scipy.ndimage import gaussian_filter1d
def hoop(n, at, r, w=.022):      # a loop of leather round a shaft, at metres along it
    R, t = REST[n][1]; a = np.linspace(0, 2 * np.pi, 28, endpoint=False); q = np.stack([np.cos(a), np.sin(a), 0 * a], 1); return sew.band(t + R @ [0, 0, at] + q * r @ R.T, q @ R.T, w, .0035)
P, N = lying(tree, (.17, 0, 1.545), (-.215, 0, 1.03), 60, (0, -1, 0), .001); P2, N2 = lying(tree, (-.02, 0, 1.36), (.20, 0, 1.00), 34, (0, -1, 0), .001)
back = [sew.band(P, N, .036, .004, closed=False), sew.band(P2, N2, .030, .004, closed=False)]
R, t = REST['kiem'][1]; hang = []; hangs = dict(moc=hang, moc_dao=[], moc_ten=[])
for to_, (R, t), g, s_, y0 in ((hang, REST['kiem'][1], 1, .078, -.07), (hang, REST['kiem'][1], 1, .225, .075), (hangs['moc_dao'], REST['dao_l'][1], 1, .06, -.03), (hangs['moc_dao'], REST['dao_l'][1], 1, .15, .05), (hangs['moc_dao'], REST['dao_r'][1], -1, .06, -.03), (hangs['moc_dao'], REST['dao_r'][1], -1, .15, .05), (hangs['moc_ten'], REST['ong_ten'][1], -1, .24, -.04), (hangs['moc_ten'], REST['ong_ten'][1], -1, .455, .07)):
    e = t + R @ [0, 0, s_] + [-.004 * g, 0, 0]; h = belt.ray_cast((.6 * g, y0, 1.052), (-g, 0, 0), 1.); p0 = np.array(h[0]) + [.004 * g, 0, 0] if h[0] else np.array([.19 * g, y0, 1.052]); q = np.linspace(0, 1, 14)[:, None]; to_.append(sew.band(p0 * (1 - q) + e * q + [.006 * g, 0, 0] * np.sin(q * np.pi), np.tile([1. * g, 0, 0], (14, 1)), .018, .003, closed=False)); print('hanger %.0f mm' % (1000 * np.linalg.norm(p0 - e)))
for n, bone, ms in (('day', 'chest', back), ('vong_riu', 'chest', [hoop('riu', .125, .0275), hoop('riu', -.125, .0265)]), ('vong_cung', 'chest', [hoop('cung', .10, .0215), hoop('cung', -.10, .0215)]), *[(k, 'pelvis', v) for k, v in hangs.items()]):
    V, F = sew.join(ms); f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); V = V[F].reshape(-1, 3); N = np.repeat(f, 3, 0); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); F = np.arange(len(V)).reshape(-1, 3); q = np.abs(N).argmax(1); U = np.where((q == 0)[:, None], V[:, [1, 2]], np.where((q == 1)[:, None], V[:, [0, 2]], V[:, [0, 1]])) / .22
    glb(n, (V, N, U, np.tile([.27, .15, .085, 0], (len(V), 1)), np.array(['leather'] * len(V)), F)); REST[n] = (bone, (np.eye(3), np.zeros(3)))
json.dump(dict({n: dict(bone=b, turn=np.round(R, 6).tolist(), at=np.round(t, 5).tolist()) for n, (b, (R, t)) in REST.items()}, shafts=dict(riu=[-.31, .36, .022], cung=[-.58, .58, .020]), lines=[[P[0].tolist(), P[-1].tolist()], [P2[0].tolist(), P2[-1].tolist()]]), open(OUT_ + '/vu_khi.json', 'w'))
