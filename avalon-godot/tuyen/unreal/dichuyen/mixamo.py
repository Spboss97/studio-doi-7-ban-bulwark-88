"""Mixamo's motions on Cai's own bones (cloud trial).   python mixamo.py read FBX_DIR OUT_DIR k/n   (needs bpy)      python mixamo.py carry CAI.glb OUT_DIR WORK_DIR -> WORK_DIR/mixamo.json
What is carried is each bone's turn away from the T-pose, in the room; so the two skeletons need not have the same axes. FBX files and what comes out of them stay out of the repository."""
import sys, os, json, glob, struct; import numpy as np
F = 'Thumb Index Middle Ring Pinky'.split(); H = {'Thumb': 'Thumb', 'Index': 'Index', 'Middle': 'Mid', 'Ring': 'Ring', 'Pinky': 'Pinky'}
MAP = {'pelvis_01': 'Hips', 'abdomen': 'Spine', 'abdomen2': 'Spine1', 'chest': 'Spine2', 'neck': 'Neck', 'head': 'Head'}
for a, b in (('l', 'Left'), ('r', 'Right')):
    MAP.update({a + 'Collar': b + 'Shoulder', a + 'Shldr': b + 'Arm', a + 'ForeArm': b + 'ForeArm', a + 'Hand': b + 'Hand', a + 'Thigh': b + 'UpLeg', a + 'Shin': b + 'Leg', a + 'Foot': b + 'Foot', a + 'Toe': b + 'ToeBase'})
    for f in F:
        for i in '123': MAP[a + H[f] + i] = b + 'Hand' + f + i
if sys.argv[1] == 'read':
    import bpy; k, n = map(int, sys.argv[4].split('/')); os.makedirs(sys.argv[3], exist_ok=True); M = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])      # Blender -> x left, y up, z ahead
    for f in sorted(glob.glob(sys.argv[2] + '/*/*.fbx'))[k::n]:
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); a = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]; s = bpy.context.scene; r = a.animation_data.action.frame_range
        pre = a.pose.bones[0].name.split(':')[0] + ':'; nm = [b.name for b in a.pose.bones]; W = np.array(a.matrix_world); rest = np.array([M @ W @ np.array(a.data.bones[x].matrix_local) for x in nm]); T = []
        for t in range(int(r[0]), int(r[1]) + 1): s.frame_set(t); W = np.array(a.matrix_world); T.append([M @ W @ np.array(a.pose.bones[x].matrix) for x in nm])
        np.savez(sys.argv[3] + '/' + os.path.basename(f)[:-4] + '.npz', names=[x.replace(pre, '') for x in nm], rest=rest, pose=np.array(T))
    sys.exit()
from scipy.spatial.transform import Rotation as Ro
b = open(sys.argv[2], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; N = json.loads(b[20:20 + n])['nodes']; pa = {c: i for i, x in enumerate(N) for c in x.get('children', [])}; ix = {x['name']: i for i, x in enumerate(N)}; G = {}
def rest(i):
    if i not in G: M = np.eye(4); x = N[i]; M[:3, :3] = Ro.from_quat(x.get('rotation', [0, 0, 0, 1])).as_matrix(); M[:3, 3] = x.get('translation', [0, 0, 0]); G[i] = rest(pa[i]) @ M if i in pa else M
    return G[i]
some = list(MAP); parent = {}
for i in range(len(N)): parent[i] = pa.get(i, -1)
parent[ix['abdomen_012']] = ix['pelvis_01']; order = []
def add(i):
    if i >= 0 and i not in order: add(parent[i]); order.append(i)
for s in some + ['lToe', 'rToe']: add(ix[s])
unit = lambda v: v / np.linalg.norm(v); P = lambda s: rest(ix[s])[:3, 3]
def frame(d, u): d = unit(d); u = unit(u - d * (u @ d)); return np.stack([d, u, np.cross(d, u)], 1)
def swing(a, c):
    a, c = unit(a), unit(c); x = np.cross(a, c); s = np.linalg.norm(x); return np.eye(3) if s < 1e-6 else Ro.from_rotvec(x / s * np.arctan2(s, a @ c)).as_matrix()
NEXT = {}
for a in 'lr':
    NEXT.update({a + 'Collar': a + 'Shldr', a + 'Shldr': a + 'ForeArm', a + 'ForeArm': a + 'Hand', a + 'Thigh': a + 'Shin', a + 'Shin': a + 'Foot'})
    for f in H.values(): NEXT.update({a + f + '1': a + f + '2', a + f + '2': a + f + '3', a + f + '3': a + f + '3-'})
OUT = {'l': (0.14, 0.319), 'r': (-0.14, -0.290)}      # how far his knees and the soles of his boots look outwards as he was made (tangent): measured on the boots, 17.7 and 16.2 degrees
clips = {}; D = sys.argv[3]; ali = None
for f in sorted(glob.glob(D + '/*.npz')):
    z = np.load(f); sn = list(z['names']); R0, T = z['rest'], z['pose']; at = lambda q: sn.index(MAP[q]); sp = lambda q: R0[at(q)][:3, 3]; nrm = lambda M: M[..., :3, :3] / np.linalg.norm(M[..., :3, :3], axis=-2, keepdims=True)
    ali = {}      # how Cai's rest has to be turned to stand as Mixamo's T-pose does
    for s in some:
        A = np.eye(3)
        if s in NEXT:
            q = NEXT[s]
            if q.endswith('-'): p_ = q[:-2] + '2'; A = swing(P(q[:-1]) - P(p_), sp(q[:-1]) - sp(p_))
            else: A = swing(P(q) - P(s), sp(q) - sp(s))
        if s[1:] == 'Hand' or s[1:-1] in H.values():      # the hand and its fingers: the palm must look the same way too
            c = s[0]; A1 = frame(P(c + 'Mid1') - P(c + 'Hand'), P(c + 'Index1') - P(c + 'Pinky1')); B1 = frame(sp(c + 'Mid1') - sp(c + 'Hand'), sp(c + 'Index1') - sp(c + 'Pinky1')); Hh = B1 @ A1.T
            if s[1:] == 'Hand': A = Hh
            else: q = NEXT[s]; d0, d1 = (P(q[:-1]) - P(q[:-2] + '2'), sp(q[:-1]) - sp(q[:-2] + '2')) if q.endswith('-') else (P(q) - P(s), sp(q) - sp(s)); A = swing(Hh @ d0, d1) @ Hh
        if s[1:] in ('Thigh', 'Shin'): A = frame(sp(NEXT[s]) - sp(s), np.array([0, 0, 1.])) @ frame(P(NEXT[s]) - P(s), np.array([OUT[s[0]][0], 0, 1.])).T      # and his knees look straight ahead
        if s[1:] in ('Foot', 'Toe'): A = Ro.from_euler('y', -np.arctan(OUT[s[0]][1])).as_matrix()      # Cai stands with his feet turned out, Mixamo's man does not: that must not be added twice
        ali[s] = A
    n = len(T); Wm = {}; loc = np.zeros((n, len(some), 4)); L = {i: np.linalg.inv(rest(parent[i])) @ rest(i) if parent[i] >= 0 else rest(i) for i in order}; k = (P('lThigh')[1] - 0.03) / sp('lThigh')[1]; h0 = T[0][at('pelvis_01')][:3, 3]; hip = np.zeros((n, 3)); inv_name = {ix[s]: s for s in some}
    for i in order:
        p = Wm[parent[i]] if parent[i] >= 0 else np.tile(np.eye(4), (n, 1, 1)); w = p @ L[i]
        if i in inv_name:
            s = inv_name[i]; q = at(s); d = nrm(T[:, q]) @ nrm(R0[q]).T; w = w.copy(); w[:, :3, :3] = d @ ali[s] @ rest(i)[:3, :3]
            if s == 'pelvis_01': w[:, :3, 3] = P(s) + (T[:, q, :3, 3] - R0[q][:3, 3]) * k; hip = w[:, :3, 3]
            loc[:, some.index(s)] = Ro.from_matrix(np.swapaxes(p[:, :3, :3], 1, 2) @ w[:, :3, :3]).as_quat()
        Wm[i] = w
    if 'Roll' in os.path.basename(f):      # as captured, the arms fly about in the rolls: elbow and shoulder leap 50-70 degrees between two frames
        r_ = np.arange(-6, 7)
        for s in some:
            sg = {'Collar': 1.5, 'Shldr': 2.0, 'ForeArm': 2.0, 'Hand': 2.0}.get(s[1:])
            if not sg: continue
            q = loc[:, some.index(s)].copy()
            for t in range(1, n): q[t] *= 1 if q[t] @ q[t - 1] >= 0 else -1
            pad = q[np.clip(np.arange(n)[:, None] + r_, 0, n - 1)]; w_ = np.exp(-(r_ / sg) ** 2 / 2); new = (pad * w_[None, :, None]).sum(1); loc[:, some.index(s)] = new / np.linalg.norm(new, axis=1, keepdims=True)
    # Cai's ball of the foot and heel must be as high over the ground as Mixamo's were
    def low(get, base, foot, toe): F_, T_ = get(foot), get(toe); return np.minimum(F_[:, 1, 3] - base(foot)[1], T_[:, 1, 3] - base(toe)[1])
    mine = np.minimum(low(lambda s: Wm[ix[s]], P, 'lFoot', 'lToe'), low(lambda s: Wm[ix[s]], P, 'rFoot', 'rToe')); his = np.minimum(low(lambda s: T[:, at(s)], sp, 'lFoot', 'lToe'), low(lambda s: T[:, at(s)], sp, 'rFoot', 'rToe')); fix = his * k - mine; hip = hip + np.stack([0 * fix, fix, 0 * fix], 1)
    feet = [Wm[ix[s + 'Toe']][:, :3, 3] + np.stack([0 * fix, fix, 0 * fix], 1) for s in 'lr']; v = np.stack([np.gradient(q, axis=0) * 30 for q in feet]); hs = np.stack(feet)[..., 1]; g = hs < hs.min() + 0.025; gone = hip[-1] - hip[0]
    name = os.path.basename(f)[:-4]; run = np.median(v[g], 0) if g.any() else np.zeros(3)      # on the spot: the foot on the ground slides back as fast as he would go
    clips[name] = dict(n=n, hip=np.round(hip, 5).ravel().tolist(), rot=np.round(loc, 5).ravel().tolist(), feet=[[[round(float(q[t, 0]), 4), round(float(q[t, 2]), 4)] for q in feet] for t in range(n)], speed=[round(float(-run[0]), 3), round(float(-run[2]), 3)], gone=[round(float(x), 3) for x in gone], fix=round(float(np.abs(fix).max()), 3))
    print('%-34s %4d  ground speed fwd %5.2f side %5.2f  gone %5.2f  height mended %.3f' % (name, n, -run[2], -run[0], gone[2], np.abs(fix).max()))
json.dump(dict(bones=some, clips=clips), open(sys.argv[4] + '/mixamo.json', 'w'))
