"""Cai anew, step 4: bones for the clothes, and the cloak let swing through the whole idle in a light wind.   python xuong.py WORK_DIR   -> xuong.pkl"""
import sys, pickle, time; from vai import *; bpy.ops.wm.read_factory_settings(use_empty=True); T0 = time.time()
D = sys.argv[1]; Q = np.load(D + '/than.npz'); names = [n.rsplit('_', 1)[0] for n in Q['names']]; ix = {n: i for i, n in enumerate(names)}; G0 = Q['G0']; AN = Q['anim'].astype(float); W = pickle.load(open(D + '/do.pkl', 'rb')); J = {n: G0[i, :3, 3] for n, i in ix.items()}
sk = [i for i, m in enumerate(Q['mats']) if 'Skin' in m or 'nail' in m]; BV = np.concatenate([Q['V%d' % i] for i in sk]); BW = np.concatenate([Q['W%d' % i] for i in sk]); nb = len(names)
fin = [i for n, i in ix.items() if any(k in n for k in ('Thumb', 'Index', 'Mid', 'Ring', 'Pinky', 'Carpal'))]; ARM = [i for n, i in ix.items() if n[1:] in ('Shldr', 'ForeArm', 'Hand')] + fin; LEG = [i for n, i in ix.items() if n[1:] in ('Thigh', 'Shin', 'Foot', 'Toe', 'BigToe') or 'Toe' in n]; HEAD = [i for n, i in ix.items() if n in ('head', 'leftEye', 'rightEye', 'upperJaw', 'lowerJaw') or 'ongue' in n]
def near(V, no=(), only=None, k=12, s=.03):      # the bones of the skin close by, evened out
    w = BW.copy(); w[:, list(no)] = 0
    if only is not None: q = np.zeros(nb); q[only] = 1; w = w * q
    ok = w.sum(1) > .35; tr = cKDTree(BV[ok]); d, i = tr.query(V, k=k); a = np.exp(-((d - d[:, :1]) / s) ** 2) + 1e-6; r = (w[ok][i] * a[..., None]).sum(1); return r / r.sum(1, keepdims=True)
one = lambda V, n: np.tile(np.eye(nb)[ix[n]], (len(V), 1))
def solid(V, w): return np.tile(w.mean(0) / w.mean(0).sum(), (len(V), 1))      # a stiff thing keeps its shape
def dress(q):
    n, V = q['name'], q['V']; c = V.mean(0); s = 'l' if c[0] > 0 else 'r'
    far_ = [*ARM, *(i for i in LEG if names[i][0] == ('r' if s == 'l' else 'l'))]      # a boot has nothing to do with the other leg: where the calves nearly touch, a point bound to both is drawn out like a thorn
    if n == 'hips': return near(V, ARM)
    if n in ('leg_l', 'leg_r') or n[:4] in ('boot', 'sole', 'cuff'): return near(V, far_)
    if c[2] < .42: return solid(V, near(V, far_)) if n in ('buckle', 'stud') else near(V, far_)
    if n in ('skirt', 'hem', 'flap', 'trim'):
        t = smooth(1.00, .80, V[:, 2]) * .92; g = smooth(-.055, .055, V[:, 0]); r = one(V, 'pelvis') * (1 - t)[:, None]; r[:, ix['lThigh']] += t * g; r[:, ix['rThigh']] += t * (1 - g); return r
    if n in ('belt', 'pouch', 'lid') or (n in ('buckle', 'stud') and c[2] < 1.08 and abs(c[0]) < .25): return one(V, 'pelvis') * .75 + one(V, 'abdomen') * .25
    if n in ('sleeve_l', 'sleeve_r', 'bracer') or (np.abs(c[0]) > .27 and n in ('strap', 'buckle', 'stud') and c[2] < 1.36): r = near(V, fin); return solid(V, r) if n in ('buckle', 'stud') else r
    if n in ('lame', 'rim') or (n == 'stud' and np.abs(c[0]) > .17): r = near(V, [ix[s + 'ForeArm'], *fin], k=40, s=.06); return solid(V, r) if n == 'stud' else r
    if n in ('scarf', ): t = smooth(1.60, 1.50, V[:, 2]); return one(V, 'neck') * (1 - t * .8)[:, None] + near(V, [*ARM, *HEAD], k=60, s=.08) * (t * .8)[:, None]
    r = near(V, [*fin, *HEAD], k=30, s=.05); return solid(V, r) if n in ('buckle', 'stud') else r
CLIP = next((a[3:] for a in sys.argv if a.startswith('di=')), None)      # di=NAME: the cloak through one motion (di_NAME.npz -> di_NAME_ao.npy), nothing else
if CLIP: c_ = np.load(D + '/di_%s.npz' % CLIP); AN = c_['anim'].astype(float); SPEED = float(c_['speed']); ROUND = bool(c_['round'])
WT = {}
for i, q in enumerate(W):
    if q['name'] not in ('cape', 'capetrim', 'emblem'): WT[i] = dress(q)
def plain(q):      # the common clothes
    n, V = q['name'], q['V']
    if n in ('tunic', 'tunichem', 'lace', 'rope', 'ropeend'):
        t = smooth(1.0, .80, V[:, 2]) * .9; g = smooth(-.09, .09, V[:, 0]); r = one(V, 'pelvis') * (.75 * (1 - t) + 0 * t)[:, None] + one(V, 'abdomen') * (.25 * (1 - t))[:, None]; r[:, ix['lThigh']] += t * g; r[:, ix['rThigh']] += t * (1 - g); k = np.maximum(smooth(1.05, 1.17, V[:, 2]), smooth(.22, .26, np.abs(V[:, 0])) * smooth(1., 1.05, V[:, 2]))[:, None]
        if k.max() == 0: return r
        r = r * (1 - k) + near(V, [*fin, *HEAD], k=30, s=.05) * k
        if n == 'tunic':      # under the arm the cloth gives way softly from the breast to the arm
            from scipy.sparse import coo_matrix, diags; F = q['F']; e = np.r_[F[:, :2], F[:, 1:], F[:, [2, 0]]]; e = np.r_[e, e[:, ::-1]]; A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(V), len(V))).tocsr(); A.data[:] = 1; A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; near_ = np.maximum(*[np.clip(1 - (np.linalg.norm(V - J[s_ + 'Shldr'] - [0, 0, -.06], axis=1) - .10) / .08, 0, 1) for s_ in 'lr'])[:, None]; u = r[:, r.max(0) > 0]
            for _ in range(60): u = u + (A @ u - u) * near_ * .9
            r[:, r.max(0) > 0] = u; r /= r.sum(1, keepdims=True)
        return r
    return near(V, fin) if n[:4] in ('slee', 'roll') else near(V, ARM)
CLIP or pickle.dump([plain(q) for q in pickle.load(open(D + '/dan.pkl', 'rb'))], open(D + '/dan_w.pkl', 'wb'))
if 'nhe' in sys.argv: sys.exit()      # only these
if 'can' in sys.argv: X_ = pickle.load(open(D + '/xuong.pkl', 'rb')); X_['W'] = WT; pickle.dump(X_, open(D + '/xuong_.pkl', 'wb')); os.replace(D + '/xuong_.pkl', D + '/xuong.pkl'); print('weights only, %.0fs' % (time.time() - T0)); sys.exit()      # new weights for the clothes, the cloak as it was
def pose(V, w, f): M = AN[f] @ np.linalg.inv(G0); B = np.einsum('vb,bij->vij', w, M); return np.einsum('vij,vj->vi', B[:, :3, :3], V) + B[:, :3, 3]
# what the cloak lies on, moving
col = [(q['V'], q['F'], WT[i]) for i, q in enumerate(W) if i in WT and q['name'] in ('coat', 'lame', 'flap', 'skirt', 'sleeve_l', 'sleeve_r')]; z_ = np.load(D + '/vo.npz'); o = thin((z_['V'], z_['F']), .5); allV = np.concatenate([a for a, _, _ in col]); allW = np.concatenate([w for *_, w in col]); cV, cF = o; cW = allW[cKDTree(allV).query(cV)[1]]; print('lies on', len(cF), flush=True)
g = np.load(D + '/cape.npy'); h, m = g.shape[:2]; f = np.array([[r * m + q, r * m + q + 1, (r + 1) * m + q + 1, (r + 1) * m + q] for r in range(0, h - 1) for q in range(m - 1)]); ri = np.unique(np.r_[np.arange(0, h, 2), h - 1]); ci = np.unique(np.r_[np.arange(0, m, 2), m - 1]); g2 = g[ri][:, ci]; H, M_ = g2.shape[:2]; f2 = np.array([[r * M_ + q, r * M_ + q + 1, (r + 1) * M_ + q + 1, (r + 1) * M_ + q] for r in range(H - 1) for q in range(M_ - 1)])
V0 = g2.reshape(-1, 3); top = near(V0, [*ARM, *HEAD], k=80, s=.10); pin = np.repeat(np.where(np.arange(H) < 3, 1., 0.), M_)
# what he carries on his back holds the cloak down (di/vu_khi.json): under straps and shafts it goes with the breast, only what hangs free of them flies
CARRY = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'di', 'vu_khi.json'); SHAFTS = []; hold = np.zeros(len(V0))
if CLIP and os.path.exists(CARRY):
    J_ = __import__('json').load(open(CARRY)); SHAFTS = [(np.array(J_[k_]['at']) / TALL, np.array(J_[k_]['turn'])[:, 2], a_ / TALL, b_ / TALL, r_ / TALL) for k_, (a_, b_, r_) in J_['shafts'].items()]
    LN = [(p_ + d_ * a_, p_ + d_ * b_) for p_, d_, a_, b_, _ in SHAFTS] + [(np.array(a_) / TALL, np.array(b_) / TALL) for a_, b_ in J_['lines']]
    for a_, b_ in LN: u_ = np.clip(((V0 - a_) @ ((b_ - a_) * [1, 0, 1])) / (((b_ - a_) * [1, 0, 1]) @ (b_ - a_)), 0, 1); q_ = a_ + u_[:, None] * (b_ - a_); hold = np.maximum(hold, smooth(.065, .02, np.hypot(*(V0 - q_)[:, [0, 2]].T)) * smooth(.84, 1.02, V0[:, 2]))
    top = top * (1 - hold[:, None]); top[:, ix['chest']] += hold; print('held down', int((hold > .5).sum()), 'of', len(V0))
sc = bpy.context.scene; n = len(AN) - 1; pre = 50; tot = n + pre; when = lambda k: (k - pre) % n
if CLIP: sc.render.fps = 30; pre = 45 if not ROUND else max(2, -(-70 // n)) * n; tot = n + pre; when = (lambda k: (k - pre) % n) if ROUND else (lambda k: max(0, k - pre))
def moving(o, fn, name):      # a mesh that follows the bones, read from a file so that the cloth is not begun anew
    p = os.path.abspath('%s/%s%s.pc2' % (D, name, '_' + CLIP if CLIP else '')); f_ = open(p, 'wb'); import struct; f_.write(struct.pack('<12siiffi', b'POINTCACHE2', 1, len(o.data.vertices), 1., 1., tot + 1)); ez = lambda k: smooth(0, 1, k / 35.) if CLIP else 1.; still = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', still); still = still.reshape(-1, 3); [f_.write((still * (1 - ez(k)) + fn(when(k)) * ez(k)).astype('<f4').tobytes()) for k in range(tot + 1)]; f_.close(); q = o.modifiers.new('m', 'MESH_CACHE'); q.cache_format = 'PC2'; q.filepath = p; q.frame_start = 1; q.interpolation = 'LINEAR'; q.play_mode = 'SCENE'
co = obj(cV, cF, 'hit'); moving(co, lambda f: pose(cV, cW, f), 'vo'); co.modifiers.new('c', 'COLLISION'); co.collision.thickness_outer = .008; co.collision.cloth_friction = 3; co.collision.damping = .6
cl = obj(V0, f2, 'cape'); vg = cl.vertex_groups.new(name='pin'); vg.add([int(i) for i in np.flatnonzero(pin)], 1., 'REPLACE'); [vg.add([int(i)], float(hold[i]), 'REPLACE') for i in np.flatnonzero((hold > .02) & (pin == 0))]; moving(cl, lambda f: pose(V0, top, f), 'ao'); q = cl.modifiers.new('cloth', 'CLOTH'); s = q.settings; s.quality = 6; s.mass = .35; s.tension_stiffness = s.compression_stiffness = 20; s.shear_stiffness = 8; s.bending_stiffness = 1.5; s.tension_damping = s.compression_damping = 8; s.air_damping = 1.6; s.vertex_group_mass = 'pin'; CLIP and (setattr(s, 'mass', .5), setattr(s, 'bending_stiffness', 4.), setattr(s, 'shear_stiffness', 15.)); q.collision_settings.distance_min = .005; q.collision_settings.collision_quality = 3; q.collision_settings.use_self_collision = False
q.point_cache.frame_start = 1; q.point_cache.frame_end = tot + 1; sc.frame_start = 1; sc.frame_end = tot + 1; bpy.ops.object.effector_add(type='WIND'); e = bpy.context.object; e.rotation_euler = (np.radians(-78), 0, np.radians(-18)); e.field.noise = 0; CLIP and setattr(e, 'rotation_euler', (np.radians(-93), 0, 0)); res = []
for k in range(tot + 1):      # wind from the front, breathing, in whole waves over the loop
    fr = (k - pre) % n; a = 2 * np.pi * fr / n; e.field.strength = 4 + 4 * np.sin(5 * a) + 3 * np.sin(11 * a + 1) + 2 * np.sin(23 * a + 2) if not CLIP else 3 + 9 * SPEED * (1 + .28 * np.sin(2 * a) + .18 * np.sin(3 * a + 1)) + 1.5 * np.sin(a); sc.frame_set(k + 1); ev = cl.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); r = np.empty(len(V0) * 3, 'f4'); ev.vertices.foreach_get('co', r); r = r.reshape(-1, 3)
    if k >= pre: res.append(r.copy())
    if k % 60 == 0: print('%.0fs' % (time.time() - T0), k, r[:, 2].min(), flush=True)
R = np.array(res); j = 40 if not CLIP else n // 4 if ROUND else 0
for i in range(j): t = smooth(0, 1, (i + 1) / j); R[n - j + 1 + i] = R[n - j + 1 + i] * (1 - t) + (R[0] + (R[n] * 0)) * t if i == j - 1 else R[n - j + 1 + i] * (1 - t) + R[0] * t
# whatever he wears beneath may not come through: at every moment the cloak is lifted off it
und = [(i, q) for i, q in enumerate(W) if i in WT and q['name'] in ('coat', 'lame', 'rim', 'stud', 'strap', 'buckle', 'belt', 'pouch', 'lid', 'flap', 'trim', 'skirt', 'hem') + (('sleeve_l', 'sleeve_r') if CLIP else ())]; uV = np.concatenate([q['V'][::max(1, len(q['V']) // 2500)] for i, q in und]); uW = np.concatenate([WT[i][::max(1, len(q['V']) // 2500)] for i, q in und]); ok = (uV[:, 1] > -.05) & (uV[:, 2] < 1.52); uV, uW = uV[ok], uW[ok]; o4 = np.argsort(-uW, 1)[:, :4]; w4 = np.take_along_axis(uW, o4, 1); w4 /= w4.sum(1, keepdims=True); I0 = np.linalg.inv(G0)
def pose4(k): B = (AN[k] @ I0)[o4]; B = (B * w4[..., None, None]).sum(1); return np.einsum('vij,vj->vi', B[:, :3, :3], uV) + B[:, :3, 3]
print('under it', len(uV), flush=True); lift = np.zeros((len(R), H, M_)); inner = np.zeros((H, M_), bool); inner[1:-1, 1:-1] = True; worst = [0., 0.]
from scipy.ndimage import grey_dilation
def through(g, v):      # how far things stand out through the sheet, and its outward normal
    n_ = np.cross(np.gradient(g, axis=0), np.gradient(g, axis=1)); n_ = unit(gaussian_filter(unit(n_), (1.5, 1.5, 0), mode='nearest')); n_ *= np.sign((n_ * (g - [0, -.10, 0]))[..., :2].sum()) or 1; d, j_ = cKDTree(g.reshape(-1, 3)).query(v, distance_upper_bound=.06); ok = np.isfinite(d); j_ = j_[ok]; e_ = v[ok] - g.reshape(-1, 3)[j_]; s_ = (e_ * n_.reshape(-1, 3)[j_]).sum(1); side = np.linalg.norm(e_ - s_[:, None] * n_.reshape(-1, 3)[j_], axis=1); k_ = side < np.where(inner.reshape(-1)[j_], .03, .012); p = np.full(H * M_, -1.); np.maximum.at(p, j_[k_], s_[k_]); return p.reshape(H, M_), n_
ks = np.unique(np.r_[np.arange(0, len(R) - 1, 1 if CLIP and n < 100 else 4), len(R) - 1]); DI = np.zeros((len(ks), H, M_, 3))
for a_, k in enumerate(ks):
    v = pose4(k); g0 = R[k].reshape(H, M_, 3).astype(float); g_ = g0.copy()
    for it in range(5):
        p, n_ = through(g_, v); p[:1] = np.minimum(p[:1], 0); it == 0 and worst.__setitem__(0, max(worst[0], p.max())); up_ = np.clip(p + .008 + .010 * smooth(12, 6, np.arange(H))[:, None], 0, .05)
        if up_.max() < .001: break
        w_ = grey_dilation(up_, (3, 3)); q_ = g_ + n_ * np.maximum(gaussian_filter(w_, 1.), up_)[..., None] - g0; g_ = g0 + q_ * np.minimum(1, .065 / (np.linalg.norm(q_, axis=-1, keepdims=True) + 1e-9))
    DI[a_] = g_ - g0
DI[-1] = DI[-1] if CLIP and not ROUND else DI[0]; DI = gaussian_filter(np.concatenate([DI[-7:-1], DI, DI[1:7]] if not CLIP or ROUND else [np.repeat(DI[:1], 6, 0), DI, np.repeat(DI[-1:], 6, 0)]), (.7, .5, .5, 0), mode='nearest')[6:-6]; lift = np.linalg.norm(DI, axis=-1); t_ = np.interp(np.arange(len(R)), ks, np.arange(len(ks))); i_ = np.minimum(t_.astype(int), len(ks) - 2); R = (R + (DI[i_] * (1 - t_ + i_)[:, None, None, None] + DI[i_ + 1] * (t_ - i_)[:, None, None, None]).reshape(len(R), -1, 3)).astype('f4'); R[-1] = R[-1] if CLIP and not ROUND else R[0]
for k in range(1, len(R), 9): worst[1] = max(worst[1], through(R[k].reshape(H, M_, 3), pose4(k))[0].max())
g2 = R[0].reshape(H, M_, 3) if 0 else g2; res_ = through(R[1].reshape(H, M_, 3), pose4(1))[0]; print('still', int((res_ > .001).sum()), 'of', H * M_, 'places', [(int(a), int(b), round(float(res_[a, b] * 1000))) for a, b in np.argwhere(res_ > .003)][:12]); print('%.0fs through the cloak: before %.1f mm, after %.1f mm, lifted at most %.1f mm' % (time.time() - T0, worst[0] * 1000, worst[1] * 1000, lift.max() * 1000), flush=True)
if SHAFTS:      # and no shaft may stand in the cloth: there it is pressed to him
    far_ = [0., 0.]; DP = np.zeros((len(R), H, M_)); X_ = []
    for k in range(len(R)):
        M = AN[k][ix['chest']] @ np.linalg.inv(G0[ix['chest']]); v = (R[k] - M[:3, 3]) @ M[:3, :3]; X_.append((v, M))
        for p_, d_, a_, b_, r_ in SHAFTS:
            u_ = np.clip((v - p_) @ d_, a_, b_); q_ = p_ + u_[:, None] * d_; e_ = v - q_; side = np.hypot(e_[:, 0], e_[:, 2]); t = (e_[:, 1] + r_ + .006) * smooth(.075, .03, side); far_[0] = max(far_[0], t.max()); DP[k] = np.maximum(DP[k], np.maximum(t, 0).reshape(H, M_))
    DP = np.maximum(gaussian_filter(grey_dilation(DP, (3, 3, 3)), (1., 1.2, 1.2), mode=('wrap' if ROUND else 'nearest', 'nearest', 'nearest')), DP)
    for k, (v, M) in enumerate(X_):
        v = v - np.array([0, 1., 0]) * DP[k].reshape(-1, 1); R[k] = v @ M[:3, :3].T + M[:3, 3]
        for p_, d_, a_, b_, r_ in SHAFTS: u_ = np.clip((v - p_) @ d_, a_, b_); e_ = v - (p_ + u_[:, None] * d_); far_[1] = max(far_[1], ((e_[:, 1] + r_) * (np.hypot(e_[:, 0], e_[:, 2]) < .02)).max())
    print('%s: shafts in the cloak before %.0f mm, after %.0f mm' % (CLIP, far_[0] * 1000, far_[1] * 1000), flush=True)
if CLIP: np.save(D + '/di_%s_ao.npy' % CLIP, R.reshape(len(R), H, M_, 3).astype('f4')); sys.exit()
# the scarf lies upon the cloak: it is lifted as much as the cloak was, and stands a little off it
sc_ = next(q for q in W if q['name'] == 'scarf'); sv = sc_['V'].astype(float); ch = np.linalg.inv((AN[ks] @ np.linalg.inv(G0))[:, ix['chest'], :3, :3]); dm = np.quantile(np.linalg.norm(DI, axis=-1), .8, axis=0) / np.maximum(np.linalg.norm(DI, axis=-1).mean(0), 1e-6); dm = (np.einsum('kij,kabj->kabi', ch, DI).mean(0) * np.clip(dm, 1, 2)[..., None]).reshape(-1, 3); gn = np.cross(np.gradient(g2, axis=0), np.gradient(g2, axis=1)); gn = unit(gn); gn *= np.sign((gn * (g2 - [0, -.10, 0]))[..., :2].sum()); gn = gn.reshape(-1, 3); d_, j_ = cKDTree(g2.reshape(-1, 3)).query(sv, k=8); wj = 1 / (d_ + .01); wj /= wj.sum(1, keepdims=True); sh = ((dm + gn * .007)[j_] * wj[..., None]).sum(1) * smooth(.10, .035, d_[:, 0])[:, None]; e = np.unique(np.sort(np.r_[sc_['F'][:, :2], sc_['F'][:, 1:]], 1), axis=0); dg = np.maximum(np.bincount(e.ravel(), minlength=len(sv)), 1)[:, None]
for _ in range(25): z_ = np.zeros_like(sh); np.add.at(z_, e[:, 0], sh[e[:, 1]]); np.add.at(z_, e[:, 1], sh[e[:, 0]]); sh = sh * .4 + .6 * z_ / dg
print('scarf lifted at most %.1f mm' % (np.linalg.norm(sh, axis=1).max() * 1000), flush=True)
pickle.dump(dict(scarf=sh.astype('f4'), W=WT, cape=R.reshape(len(R), H, M_, 3).astype('f4'), ri=ri, ci=ci, bind=g2), open(D + '/xuong.pkl', 'wb')); print('%.0fs done' % (time.time() - T0), R[..., 2].min())
