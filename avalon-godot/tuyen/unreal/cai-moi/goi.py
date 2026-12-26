"""Cai anew, step 5: all of it as cai.glb (body, clothes, bones, idle), the stuffs as pictures.   python goi.py WORK_DIR OUT_DIR"""
import sys, pickle, json, struct, glob, shutil, time; from vai import *; from PIL import Image; bpy.ops.wm.read_factory_settings(use_empty=True)
D, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); Q = np.load(D + '/than.npz'); G_ = pickle.load(open(D + '/do.pkl', 'rb')); B_ = pickle.load(open(D + '/dan.pkl', 'rb')); W = G_ + B_; X = pickle.load(open(D + '/xuong.pkl', 'rb')); [q.__setitem__('V', q['V'] + X['scarf']) for q in G_ if q['name'] == 'scarf']; names = [n.rsplit('_', 1)[0] for n in Q['names']]; G0 = Q['G0'].astype(float); AN = Q['anim'].astype(float); par = Q['parents'].tolist(); nb = len(names); chest = names.index('chest')
# the cloak's own bones: a net laid on the swinging sheet
C = X['cape'].astype(float); bind = X['bind']; H, M = bind.shape[:2]; br = np.round(np.r_[1, 3, 5, 7, 9, np.linspace(12, H - 1, 10)]).astype(int); bc = np.round(np.r_[0, 1, 3, 5, np.linspace(8, M - 9, 8), M - 6, M - 4, M - 2, M - 1]).astype(int)
def frames(g):      # g (..., H, M, 3)
    e = np.pad(g, [(0, 0)] * (g.ndim - 3) + [(2, 2), (2, 2), (0, 0)], mode='edge'); a = e[..., 4:, 2:-2, :] - e[..., :-4, 2:-2, :]; b = e[..., 2:-2, 4:, :] - e[..., 2:-2, :-4, :]; y = unit(a); x = unit(b - y * (b * y).sum(-1, keepdims=True)); F = np.zeros(g.shape[:-1] + (4, 4)); F[..., :3, 0] = x; F[..., :3, 1] = y; F[..., :3, 2] = np.cross(x, y); F[..., :3, 3] = g; F[..., 3, 3] = 1; return F
CB = frames(bind)[br][:, bc].reshape(-1, 4, 4); CA = frames(C)[:, br][:, :, bc].reshape(len(C), -1, 4, 4); nc = len(CB); names += ['cape_%02d_%02d' % (i, j) for i in range(len(br)) for j in range(len(bc))]; par += [chest] * nc; G0 = np.concatenate([G0, CB]); AN = np.concatenate([AN, CA], 1); N_ = nb + nc
def capew(V):
    d, i = cKDTree(bind.reshape(-1, 3)).query(V, k=4); w = 1 / (d + 1e-4); w /= w.sum(1, keepdims=True); r = (i // M * w).sum(1); c = (i % M * w).sum(1); r = np.where(np.ptp(i // M, axis=1) > 4, i[:, 0] // M, r); c = np.where(np.ptp(i % M, axis=1) > 4, i[:, 0] % M, c); a = np.interp(r, br, np.arange(len(br))); b = np.interp(c, bc, np.arange(len(bc))); a0 = np.clip(np.floor(a).astype(int), 0, len(br) - 2); b0 = np.clip(np.floor(b).astype(int), 0, len(bc) - 2); a = (a - a0)[:, None]; b = (b - b0)[:, None]; return np.stack([nb + (a0 + i_) * len(bc) + b0 + j_ for i_, j_ in ((0, 0), (0, 1), (1, 0), (1, 1))], 1), np.concatenate([(1 - a) * (1 - b), (1 - a) * b, a * (1 - b), a * b], 1)
def top4(w): o = np.argsort(-w, 1)[:, :4]; v = np.take_along_axis(w, o, 1); v = np.where(v < .004, 0, v); v /= v.sum(1, keepdims=True); return np.where(v > 0, o, 0), v
# --- pictures of the stuffs, each a square that repeats
def grain(n, s, seed): r = np.random.default_rng(seed); a = gaussian_filter(r.normal(size=(n, n)), s, mode='wrap'); return (a - a.mean()) / a.std()
def bumps(h, k): gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; v = unit(np.stack([-gx, gy, np.ones_like(h)], -1)); return v * .5 + .5
def save(n, a): Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype('u1')).save('%s/%s.png' % (out, n))
def stuff(n, h, k, tone, rough): save(n + '_n', bumps(h, k)); save(n + '_d', np.stack([np.clip(tone, 0, 1)] * 2 + [np.clip(rough, 0, 1)], -1))      # red: light and dark round .5; blue: roughness
n = 1024; y, x = np.mgrid[:n, :n] / n
def weave(threads, seed, jit, twill=False):
    a, b = x * threads + jit * grain(n, (30, 4), seed) * .12, y * threads + jit * grain(n, (4, 30), seed + 1) * .12; i, j = np.floor(a).astype(int), np.floor(b).astype(int); fa, fb = a % 1 * 2 - 1, b % 1 * 2 - 1; on = ((i + j) % 4 < 2) if twill else ((i + j) % 2 == 0); r = np.random.default_rng(seed); ta, tb = r.normal(size=threads + 2), r.normal(size=threads + 2); wa, wb = np.sqrt(np.clip(1 - fa ** 2 * .92, 0, 1)) * (1 - .35 * fb ** 2), np.sqrt(np.clip(1 - fb ** 2 * .92, 0, 1)) * (1 - .35 * fa ** 2); return np.where(on, wa, wb), np.where(on, ta[i % (threads + 1)], tb[j % (threads + 1)])
h, t = weave(128, 3, 1.); stuff('linen', h + .06 * grain(n, 2, 5), 1.5, .5 + .07 * t * .6 + .14 * (h - .75) + .010 * grain(n, 60, 6), .88 + .04 * grain(n, 8, 7))
h, t = weave(96, 13, 1.5, True); fz = grain(n, (1., 5), 15) * .5 + grain(n, (5, 1.), 16) * .5; stuff('wool', h * .8 + .16 * fz, 1.3, .5 + .05 * t * .5 + .13 * (h - .75) + .05 * fz + .015 * grain(n, 50, 17), .93 + .03 * fz)
from skimage.segmentation import find_boundaries
r = np.random.default_rng(21); p = r.random((5200, 2)); pp = np.concatenate([p + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); d, k = cKDTree(pp).query(np.c_[y.ravel(), x.ravel()], k=2, workers=4); cell = np.clip((d[:, 1] - d[:, 0]).reshape(n, n) * 210, 0, 1) ** .6; big = grain(n, 26, 23); sc_ = np.zeros((n, n))
for _ in range(46): a = r.random() * np.pi; l = r.uniform(20, 170); q0 = r.random(2) * n; q = np.linspace(0, l, int(l * 2)); sc_[(q0[0] + np.sin(a) * q).astype(int) % n, (q0[1] + np.cos(a) * q + 3 * np.sin(q / 30)).astype(int) % n] = r.uniform(.4, 1)
sc_ = gaussian_filter(sc_, .8, mode='wrap'); crease = np.exp(-np.abs(grain(n, 34, 24)) * 16); stuff('leather', cell * .55 + .10 * big - sc_ * .8 - crease * .30, 2.0, .5 + .10 * (cell - .7) + .055 * big + .20 * sc_ - .07 * crease, .52 - .07 * cell + .07 * big + .15 * sc_ + .05 * crease)
sh = grain(n, 1.2, 31); de = np.clip(grain(n, 14, 32) - 1.1, 0, 3); stuff('brass', .10 * sh - .4 * de, 1.5, .5 + .05 * grain(n, 40, 33) - .10 * de, .34 + .05 * sh + .09 * grain(n, 30, 34)); print('stuffs', flush=True)
SIZE = dict(linen=.16, wool=.17, leather=.22, brass=.12)
# --- dark in the folds: how much open sky each place sees
trees = [bvh([thin((q['V'], q['F']), .25) if len(q['F']) > 3000 else (q['V'], q['F']) for q in w]) for w in (G_, B_)]; allt = trees[0]; BW_ = pickle.load(open(D + '/dan_w.pkl', 'rb')); r = np.random.default_rng(1); RAY = unit(r.normal(size=(20, 3)))
def dark(V, N, far=.10):
    o = np.zeros(len(V))
    for d in RAY: s = np.sign(N @ d); dd = d * s[:, None]; o += [0 if allt.ray_cast(v, e, far)[0] is None else 1 for v, e in zip((V + N * .004).tolist(), dd.tolist())]
    return 1 - o / len(RAY)
def normals(V, F): n_ = np.zeros_like(V); f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); [np.add.at(n_, F[:, i], f) for i in range(3)]; return unit(n_)
PACK = {}; cap = 26000
def slot(i, q):      # which thing it belongs to
    n, c = q['name'], q['V'].mean(0)
    if n == 'strapc': return 'gear_strap'
    if i >= len(G_): return 'base_legs' if n[:4] in ('trou', 'patc', 'shoe', 'hips') else 'base_rolls' if n[:4] == 'roll' else 'base_top'
    if n in ('cape', 'capetrim', 'emblem'): return 'gear_cloak'
    if n == 'scarf': return 'gear_scarf'
    if n[:4] in ('boot', 'sole', 'cuff', 'leg_') or c[2] < .42: return 'gear_boots'
    if n == 'bracer' or (abs(c[0]) > .27 and c[2] < 1.30 and n in ('strap', 'buckle', 'stud')): return 'gear_bracers'
    if n in ('lame', 'rim') or (n == 'stud' and abs(c[0]) > .17 and c[2] > 1.40): return 'gear_shoulders'
    return 'gear_chest'
# the strap that carries axe and bow: sewn on the cloak, so it goes where the cloak goes (its two lines from di/vu_khi.json)
f_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'di', 'vu_khi.json'); up_ = bvh([(q['V'], q['F']) for q in G_ if q['name'] in ('cape', 'emblem', 'lame', 'coat', 'scarf')]); sk = next(q for q in G_ if q['name'] == 'strap')
for (a, b), w_ in zip(json.load(open(f_))['lines'], (.036, .030)):
    P = np.linspace(np.array(a) / TALL, np.array(b) / TALL, 60); h_ = [up_.ray_cast((p * [1, 0, 1] + [0, .8, 0]).tolist(), (0, -1, 0), 1.)[0] for p in P]; P[:, 1] = [h[1] if h else p[1] for h, p in zip(h_, P)]; e = np.pad(P[:, 1], 2, mode='edge'); P[:, 1] = gaussian_filter(np.max([e[k:k + 60] for k in range(5)], 0), 1.5, mode='nearest') + .002
    N = np.tile([0., 1, 0], (60, 1)); v_, k_ = band(P, N, w_, .004, closed=False); W = W + [dict(name='strapc', stuff='leather', V=v_, F=k_, col=np.asarray(sk['col']).reshape(-1, 3).mean(0))]
ONLY = next((a[4:].split(',') for a in sys.argv if a.startswith('chi=')), None)      # chi=gear_strap,gear_chest: only these things
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
for i, q in enumerate(W):
    if ONLY and slot(i, q) not in ONLY: continue
    sewn = q['name'] == 'strapc'; allt = trees[int(i >= len(G_) and not sewn)]; MESH = PACK.setdefault(slot(i, q), {}); V, F = q['V'], q['F']; isc = sewn or q['name'] in ('cape', 'capetrim', 'emblem'); big_ = {'coat': 30000, 'cape': 42000, 'scarf': 26000, 'skirt': 26000, 'shirt': 16000, 'tunic': 30000, 'rope': 3000, 'ropeend': 600, 'trouser_l': 16000, 'trouser_r': 16000, 'lace': 160}.get(q['name'], 14000)
    if len(F) > big_: V2, F = thin((V, F), big_ / len(F)); wi = cKDTree(V).query(V2)[1]; V = V2
    else: wi = np.arange(len(V))
    if q['name'][:4] in ('trou', 'leg_'): F = F[V[F][:, :, 2].max(1) < .80]
    if q['name'] == 'hips': F = F[V[F][:, :, 2].max(1) < 1.02]      # up to the belt: he has a seat to his trousers
    N = normals(V, F); ao = dark(V, N); L = cKDTree(V).query(V, k=min(10, len(V)))[1]; ao = ao[L].mean(1)[L].mean(1)[L].mean(1); ao = .55 + .45 * ao if isc else .6 + .4 * ao if q['name'] == 'skirt' else ao; col = q['col'] * (.42 + .58 * smooth(.05, .85, ao))[:, None]
    if q['stuff'] in ('linen', 'wool') and V[:, 2].min() < 1.: col = col * (1 - .28 * smooth(.78, .36, V[:, 2]))[:, None] + np.array([.16, .12, .08]) * .28 * smooth(.78, .36, V[:, 2])[:, None]      # dust at the hems
    J4, W4 = capew(V) if isc else top4((X['W'][i] if i < len(G_) else BW_[i - len(G_)])[wi]); s = SIZE[q['stuff']]; fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fn = unit(fn); ax = np.argmax(np.abs(fn) * [1, 1, .8], 1); P3 = V[F]; uv = np.where((ax == 0)[:, None, None], P3[..., [1, 2]], np.where((ax == 1)[:, None, None], P3[..., [0, 2]], P3[..., [0, 1]])) / s; key = F * 3 + ax[:, None]; u, inv = np.unique(key, return_inverse=True); vi = u // 3; U = np.zeros((len(u), 2)); U[inv.reshape(-1)] = uv.reshape(-1, 2)
    MESH.setdefault(q['stuff'], []).append((V[vi], N[vi], U, inv.reshape(-1, 3), np.c_[col[vi], np.ones(len(vi))], J4[vi], W4[vi]))
print('clothes', flush=True)
# --- the body, all of it; round chest and hips it wears a close under-garment of linen that never comes off ('under')
MESH = PACK.setdefault('body', {}); allt = trees[1]
TEX = {'3_SkinHand': 'skin_limb', '3_Fingernail': 'skin_limb', '3_SkinForearm': 'skin_limb', '5_Sclera': 'eyewhite', '5_Pupil': 'iris', '5_Iris': 'iris', '5_Lacrimal': 'skin_face0', '2_SkinNeck': 'skin_torso', '2_SkinHead': 'skin_torso', '2_SkinTorso': 'skin_torso', '1_SkinFace': 'skin_face', '1_Lip': 'lip', '1_Nostril': 'skin_face', '4_Tongue': 'mouth', '4_Teeth': 'teeth', '4_InnerMouth': 'mouth', '4_Gums': 'gums', '5_Cornea': 'cornea'}; TEX['5_Lacrimal'] = 'iris'; TEX.update({'3_SkinArm': 'skin_limb', '3_SkinLeg': 'skin_limb', '3_SkinFoot': 'skin_limb', '3_Toenail': 'skin_limb', '2_SkinHip': 'under', '2_Nipple': 'under'})
for i, k in enumerate((0, 1, 2, 3, 4, 5, 6, 7)): f = glob.glob('%s/anh_%d.*' % (D, k))[0]; shutil.copy(f, '%s/than_%d%s' % (out, k, f[-4:]))
hair = np.load(D + '/toc.npz'); ht = cKDTree(hair['P'][:, :12].reshape(-1, 3)); 
for i, n_ in enumerate(Q['mats']):
    if n_ not in TEX or (ONLY and 'body' not in ONLY): continue
    V, N, U, F = Q['V%d' % i], Q['N%d' % i], Q['U%d' % i], Q['I%d' % i]
    up_arm = V[F][:, :, 2].min(1) > 1.30 if n_ == '3_SkinArm' else None      # the under-garment has short sleeves: linen, not skin, where the shirt opens under the arm
    todo = ([(n_, F[~up_arm]), ('2_SkinHip', F[up_arm])] if n_ == '3_SkinArm' else [(n_, F[V[F][:, :, 2].min(1) > 1.40]), ('2_SkinHip', F[V[F][:, :, 2].min(1) <= 1.40])] if n_ == '2_SkinTorso' else [(n_, F)])
    for n_, F in todo:
        V, N, U = Q['V%d' % i], Q['N%d' % i], Q['U%d' % i]; u, inv = np.unique(F, return_inverse=True); V, N, U = V[u], N[u], U[u]; root = cKDTree(hair['P'][:, 0]).query_ball_point(V, .006, return_length=True); shade = smooth(2, 16, root) * (.40 if n_ == '1_SkinFace' else 1) if n_ in ('2_SkinHead', '1_SkinFace', '2_SkinNeck') else np.zeros(len(V)); a = [0, 0]
        for allt in trees: a[trees.index(allt)] = dark(V, N, .05)
        a = np.maximum(*a); hid = np.array([any(tr_.ray_cast(p, d_, .07)[0] is not None for tr_ in trees) for p, d_ in zip((V + N * .0005).tolist(), N.tolist())], float) if n_[0] in '23' and n_ not in ('2_SkinHead', '2_SkinNeck', '3_SkinHand', '3_Fingernail') else np.zeros(len(V)); L = cKDTree(V).query(V, k=min(9, len(V)))[1]; hid = np.minimum(hid, hid[L].mean(1)); V = V - N * (.007 * hid)[:, None]; J4, W4 = top4(Q['W%d' % i][u]); MESH.setdefault(TEX[n_], []).append((V, N, np.c_[U[:, 0], U[:, 1]], inv.reshape(-1, 3), np.c_[np.outer(.45 + .55 * a, [.80, .75, .63]), np.ones(len(V))] if TEX[n_] == 'under' else np.c_[a, shade, np.zeros(len(V)), np.ones(len(V))], J4, W4))      # red: open to the light; green: under the roots of the hair
print('body', {k: sum(len(p[3]) for p in v) for k, v in MESH.items()}, flush=True)
# --- glTF: x right, y up, z towards us
T = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); ax3 = lambda v: v @ T[:3, :3].T; G0 = T @ G0; AN = T @ AN; G0[:, :3, 3] *= TALL; AN[:, :, :3, 3] *= TALL; root = N_; names.append('root'); par = [names.index('pelvis_01') if names[i].startswith('abdomen') and p < 0 else root if p < 0 else p for i, p in enumerate(par)] + [-1];      # the trunk hangs on the hips, or it would not go with them
G0 = np.concatenate([G0, np.eye(4)[None]]); AN = np.concatenate([AN, np.tile(np.eye(4), (len(AN), 1, 1, 1))], 1)
from scipy.spatial.transform import Rotation
def local(G): I = np.linalg.inv(G); return np.stack([I[..., p, :, :] @ G[..., i, :, :] if p >= 0 else G[..., i, :, :] for i, p in enumerate(par)], -3)
L0, LA = local(G0), local(AN)
for what, MESH in PACK.items():
    if ONLY and what not in ONLY: continue
    blob = bytearray(); views, acc, prims, mats = [], [], [], []
    def put(a, comp, typ, **more):
        b = a.tobytes(); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=a.size if typ == 'SCALAR' else len(a), type=typ, **more)); blob.extend(b + b'\0' * (-len(b) % 4)); return len(acc) - 1
    for k, ps in MESH.items():
        o = np.cumsum([0] + [len(p[0]) for p in ps]); V, N, U, C_, J4, W4 = (np.concatenate([p[j] for p in ps]) for j in (0, 1, 2, 4, 5, 6)); F = np.concatenate([p[3] + a for p, a in zip(ps, o)]); V = (ax3(V) * TALL).astype('<f4'); U = U * [1, -1] + [0, 1]; c = C_.copy(); mats.append(dict(name=k)); A_ = dict(POSITION=put(V, 5126, 'VEC3', min=V.min(0).tolist(), max=V.max(0).tolist()), NORMAL=put(ax3(unit(N)).astype('<f4'), 5126, 'VEC3'), TEXCOORD_0=put(U.astype('<f4'), 5126, 'VEC2'), COLOR_0=put(np.round(c * 255).astype('u1'), 5121, 'VEC4', normalized=True), JOINTS_0=put(J4.astype('<u2'), 5123, 'VEC4'), WEIGHTS_0=put(W4.astype('<f4'), 5126, 'VEC4')); prims.append(dict(material=len(mats) - 1, indices=put(F.reshape(-1).astype('<u4'), 5125, 'SCALAR'), attributes=A_))
    q0 = lambda R: Rotation.from_matrix(R).as_quat(); nodes = [dict(name=n_, translation=L0[i, :3, 3].tolist(), rotation=q0(L0[i, :3, :3]).tolist()) for i, n_ in enumerate(names)]
    for i, p in enumerate(par):
        if p >= 0: nodes[p].setdefault('children', []).append(i)
    nodes.append(dict(name=what, mesh=0, skin=0)); ib = np.linalg.inv(G0).transpose(0, 2, 1).astype('<f4').reshape(-1, 16); ib = put(ib, 5126, 'MAT4'); t = (np.arange(len(LA)) / 24.).astype('<f4'); ti = put(t, 5126, 'SCALAR', min=[0.], max=[float(t[-1])]) if what == 'body' else 0; ch, sa = [], []
    for i in range(len(names) - 1) if what == 'body' else ():
        r = q0(LA[:, i, :3, :3]); r *= np.cumprod(np.r_[1, np.where((r[1:] * r[:-1]).sum(1) < 0, -1, 1)])[:, None]
        for path, a, ty in (('rotation', r, 'VEC4'), ('translation', LA[:, i, :3, 3], 'VEC3')): sa.append(dict(input=ti, output=put(a.astype('<f4'), 5126, ty), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=i, path=path)))
    j = json.dumps(dict(asset=dict(version='2.0', copyright='Body: "Avatar Teste" by Douglas.Ursi (sketchfab.com), CC-BY-4.0, clothed and given hair for Avalon'), scene=0, scenes=[dict(nodes=[root, root + 1])], nodes=nodes, meshes=[dict(name=what, primitives=prims)], skins=[dict(joints=list(range(len(names))), skeleton=root, inverseBindMatrices=ib)], **(dict(animations=[dict(name='idle', channels=ch, samplers=sa)]) if ch else {}), materials=mats, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])).encode(); j += b' ' * (-len(j) % 4)
    print('body %.3f m' % (TALL * max(Q['V%d' % i][:, 2].max() for i in range(len(Q['mats']))))); open('%s/%s.glb' % (out, what), 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)); print(what, sum(len(p[3]) for v in MESH.values() for p in v), 'triangles', len(blob) >> 20, 'MB', len(names), 'bones', flush=True)
json.dump(dict(head=[float(v) for v in G0[names.index('head'), :3, 3]]), open(out + '/cai.json', 'w')); print({f: os.path.getsize(out + '/' + f) >> 10 for f in sorted(os.listdir(out))})
