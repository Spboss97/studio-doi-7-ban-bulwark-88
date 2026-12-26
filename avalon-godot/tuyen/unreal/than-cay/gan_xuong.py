"""Puts bones, weights and moves on the light version. python gan_xuong.py <parts dir> <light .blend> <out .blend> <out .glb or ->"""
import sys, bpy, numpy as np; from mathutils import Matrix; from scipy.spatial import cKDTree; from bpy_extras import anim_utils; from xuong import *
D, src, out, glb = sys.argv[1:5]; K = .4; bpy.ops.wm.open_mainfile(filepath=src); sc = bpy.context.scene; P = {k: dict(np.load('%s/%s.npz' % (D, k), allow_pickle=True)) for k in ('than', 'dau', 'reu', 'cap', 'gills', 'stem')}; N = np.load(D + '/nang.npz'); MV = np.load(D + '/dong_tac.npz')
def full(k): W = np.zeros((len(N[k + '_i']), len(B)), 'f4'); np.put_along_axis(W, N[k + '_i'].astype(int), N[k + '_w'], 1); return W
tree = {k: cKDTree(P[k]['v']) for k in P}; W3 = {k: full(k) for k in ('than', 'dau', 'reu')}; allv = np.concatenate([P[k]['v'][::2] for k in W3]); allw = np.concatenate([W3[k][::2] for k in W3]); every = cKDTree(allv); near = lambda q, n=6: allw[every.query(q, k=n, workers=4)[1]].mean(1)
arm = bpy.data.armatures.new('ThanCay'); rig = bpy.data.objects.new('ThanCay_Xuong', arm); sc.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for i, n in enumerate(NAME):
    e = arm.edit_bones.new(n); e.head = HEAD[i] * K; e.tail = TAIL[i] * K; e.align_roll((0, -1, 0) if abs((TAIL[i] - HEAD[i])[1]) < .7 * np.linalg.norm(TAIL[i] - HEAD[i]) else (0, 0, 1))
    if PAR[i] >= 0: e.parent = arm.edit_bones[NAME[PAR[i]]]
bpy.ops.object.mode_set(mode='OBJECT'); root = bpy.data.objects['ThanCay']
for o in [o for o in sc.objects if o.type == 'MESH' and o.name != 'Nen']:
    me = o.data; v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); k = o.name.lower()
    if k in W3: W = W3[k][tree[k].query(v, workers=4)[1]]
    elif k == 'lareu': b = v.reshape(-1, 5, 3)[:, :2].mean(1); W = np.repeat(near(b), 5, 0)
    elif k in P: W = near(P[k]['base'], 12)[P[k]['who'][tree[k].query(v, workers=4)[1]]]
    elif k == 'tooth': W = np.eye(len(B))[np.where(v[:, 2] > 7.165, ID['head'], ID['jaw'])]
    elif k == 'mat': W = np.eye(len(B))[np.full(len(v), ID['head'])]
    else: c = v.mean(0); T_ = P['than']['v']; m = np.abs(T_ - c).max(1) < .35; print('light', c, 'wood round it', T_[m].min(0), T_[m].max(0)); W = np.repeat(W3['than'][m].mean(0, keepdims=True), len(v), 0)
    ii, ww = four(np.asarray(W, float)); o.parent = None; o.matrix_world = Matrix(); me.transform(Matrix.Scale(K, 4)); gr = [o.vertex_groups.new(name=n) for n in NAME]; at = np.round(ww * 255).astype(int)
    for b in range(len(B)):
        for q in range(4):
            m = np.flatnonzero((ii[:, q] == b) & (at[:, q] > 0)); l = at[m, q]; order = np.argsort(l, kind='stable'); m, l = m[order], l[order]; cut = np.flatnonzero(np.diff(l)) + 1
            for part, val in zip(np.split(m, cut), np.split(l, cut)):
                if len(part): gr[b].add(part.tolist(), float(val[0]) / 255, 'REPLACE')
    o.parent = rig; m = o.modifiers.new('Xuong', 'ARMATURE'); m.object = rig; print(k, len(v), 'no bone:', int((at.sum(1) < 200).sum()), flush=True)
bpy.data.objects.remove(root); bpy.data.objects['Nen'].data.transform(Matrix.Scale(K, 4))
for o in sc.objects:
    if o.type in ('LIGHT', 'CAMERA'): o.location *= K
    if o.type == 'LIGHT': l = o.data; l.energy *= K * K; (setattr(l, 'size', l.size * K) if l.type == 'AREA' else setattr(l, 'shadow_soft_size', l.shadow_soft_size * K))
# moves
rest = np.array([np.array(arm.bones[n].matrix_local) for n in NAME]); inv = np.linalg.inv(rest); rig.animation_data_create(); [setattr(b, 'rotation_mode', 'QUATERNION') for b in rig.pose.bones]; sc.render.fps = 30
for name in [k[:-2] for k in MV.files if k.endswith('_R')]:
    R, t = MV[name + '_R'], MV[name + '_t'] * K; n = len(R); M = np.tile(np.eye(4), (n, len(B), 1, 1)); M[..., :3, :3] = R; M[..., :3, 3] = t; act = bpy.data.actions.new(name); act.use_fake_user = True; slot = act.slots.new('OBJECT', rig.name); bag = anim_utils.action_ensure_channelbag_for_slot(act, slot); act.use_frame_range = True; act.frame_start, act.frame_end = 0, n - 1; act.use_cyclic = name in ('idle', 'walk', 'run', 'stun', 'p2_idle', 'p2_walk')
    for i, b in enumerate(NAME):
        local = M[:, i] if PAR[i] < 0 else np.linalg.inv(M[:, PAR[i]]) @ M[:, i]; X = inv[i] @ local @ rest[i]; q = np.array([Matrix(x).to_quaternion() for x in X]); [q.__setitem__(f, -q[f]) for f in range(1, n) if q[f] @ q[f - 1] < 0]; path = 'pose.bones["%s"].' % b
        for prop, val in [('rotation_quaternion', q)] + ([('location', X[:, :3, 3])] if b == 'pelvis' else []):
            for c in range(val.shape[1]): fc = bag.fcurves.new(path + prop, index=c); fc.keyframe_points.add(n); fc.keyframe_points.foreach_set('co', np.stack([np.arange(n), val[:, c]], 1).astype('f4').ravel()); fc.keyframe_points.foreach_set('interpolation', np.ones(n, 'i4')); fc.update()
rig.animation_data.action = bpy.data.actions['idle']; rig.animation_data.action_slot = bpy.data.actions['idle'].slots[0]; sc.frame_start, sc.frame_end = 0, 120; sc.frame_set(0); arm.display_type = 'STICK'; rig.show_in_front = True; bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print('blend saved', flush=True)
if glb != '-': [o.select_set(o == rig or o.parent == rig) for o in sc.objects]; bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_image_format='JPEG', export_image_quality=88, export_vertex_color='ACTIVE', export_animation_mode='ACTIONS', export_force_sampling=False, export_optimize_animation_size=False); print('glb saved')
