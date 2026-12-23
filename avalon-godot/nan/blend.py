"""Đổi một thân đã nặn (nan/ra/TÊN.bin) thành tệp Blender có lưới, màu, xương, trọng số và mọi động tác, để sửa bằng tay.
/đường/dẫn/python blend.py TÊN [chỗ-lưu]      python đã cài gói bpy; mặc định lưu ở blender/TÊN.blend"""
import sys, os, json
import numpy as np
import bpy
from mathutils import Matrix, Quaternion, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); name = sys.argv[1]; to = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'blender')); os.makedirs(to, exist_ok=True)
b = open(os.path.join(HERE, 'ra', name + '.bin'), 'rb').read(); n = int.from_bytes(b[:4], 'little'); h = json.loads(b[4:4 + n]); b = b[4 + n:]; get = lambda r, k, w: np.frombuffer(b[r[0]:r[0] + r[1]], k).reshape(-1, w)
C = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])      # y lên trên của game thành z lên trên của Blender
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; col = sc.collection; m = h['mesh']; v = get(m['v'], 'f4', 3) @ C.T; f = get(m['ix'], 'i4', 3); c = get(m['c'], 'f4', 4); uv2 = get(m['uv2'], 'f4', 2); st = np.round(uv2[:, 0]).astype(int) % 32
# điểm trùng chỗ được hàn lại, màu và chất liệu giữ theo góc mặt
u, idx, inv = np.unique(np.round(v * 20000).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F = inv[f]; good = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, f = F[good], f[good]
me = bpy.data.meshes.new(name); me.from_pydata(v[idx].tolist(), [], F.tolist()); ob = bpy.data.objects.new(name, me); col.objects.link(ob); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); srgb = np.clip(c[:, :3] * 2, 0, 1); L = np.empty((len(f) * 3, 4), 'f4'); L[:, :3] = srgb[f.ravel()]; L[:, 3] = 1
ca = me.color_attributes.new('Mau', 'BYTE_COLOR', 'CORNER'); ca.data.foreach_set('color_srgb', L.ravel())
NAMES = 'vai da kim_loai go da_nguoi toc mat xuong da_quy phat_sang long da_thu ma lua'.split(); ROUGH = (.85, .6, .28, .7, .5, .45, .1, .5, .25, .4, .75, .7, .5, .5); fs = st[f[:, 0]]; mat_of = {}
for s in sorted(set(fs.tolist())):
    mt = bpy.data.materials.new(NAMES[s]); mt.use_nodes = True; nt = mt.node_tree; bs = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Mau'; at.location = (-300, 200); nt.links.new(at.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = ROUGH[s]; bs.inputs['Metallic'].default_value = 1. if s == 2 else 0.
    if s in (9, 13): nt.links.new(at.outputs[0], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 3.
    mat_of[s] = len(me.materials); me.materials.append(mt)
me.polygons.foreach_set('material_index', np.array([mat_of[s] for s in fs.tolist()], 'i4')); me.update()
# xương
sys.path.insert(0, HERE); from ten_xuong import RIGIFY; full = 'ends' in h; ends = {RIGIFY.get(q, q): np.array(p) for q, p in h.get('ends', {}).items()}; old = [q[0] for q in h['bones']]; rn = lambda q: RIGIFY.get(q, q) if full else q; h['bones'] = [[rn(q), p, o] for q, p, o in h['bones']]      # trong Blender xương mang tên Rigify
B = h['bones']; pos = np.zeros((len(B), 3)); kids = [[] for _ in B]
for i, (q, p, o) in enumerate(B): pos[i] = np.array(o) + (pos[p] if p >= 0 else 0); p >= 0 and kids[p].append(i)
P = pos @ C.T; ar = bpy.data.armatures.new(name + '_xuong'); rig = bpy.data.objects.new(name + '_xuong', ar); col.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); eb = []; tips = {s['end']: np.array(s['tip']) @ C.T for s in h['springs']}; NEXT = {'hips': 'spine', 'spine': 'spine_002', 'chest': 'neck', 'neck': 'spine_005', 'head': None, 'jaw': 'chin'}; at = {q: i for i, q in enumerate(old)}; TAIL = {}
if full:      # đuôi xương cũ nối vào khớp kế như trong Rigify
    for S in 'LR': NEXT.update({'clavi' + S: 'arm' + S, 'arm' + S: 'fore' + S, 'fore' + S: 'hand' + S, 'thigh' + S: 'shin' + S, 'shin' + S: 'foot' + S, 'foot' + S: 'toe' + S, 'fing' + S: 'fing2' + S, 'fing2' + S: 'f_middle_03_' + S, 'thumb' + S: 'thumb_02_' + S, 'hand' + S: 'f_middle_01'})
    TAIL = {i: ends[q[0]] @ C.T for i, q in enumerate(B) if q[0] in ends}; TAIL.update({at[a]: P[at[b]] for a, b in NEXT.items() if b in at})
    for S in 'LR': TAIL[at['hand' + S]] = P[at['hand' + S]] + (P[at['fing' + S]] - P[at['hand' + S]]) * .7; TAIL[at['eye' + S]] = P[at['eye' + S]] + np.array([0, -.024, 0]); TAIL[at['lid' + S]] = P[at['lid' + S]] + np.array([0, -.018, .006]); TAIL[at['toe' + S]] = P[at['toe' + S]] + np.array([0, -.06, 0])
    TAIL[at['head']] = P[at['head']] + np.array([0, 0, .19])
for i, (q, p, o) in enumerate(B):
    e = ar.edit_bones.new(q); e.head = P[i]; k = [P[j] for j in kids[i] if np.linalg.norm(P[j] - P[i]) > .02]; d = tips[q] if q in tips else (k[0] - P[i] if k and i else np.array([0, 0, .06])); d = d if np.linalg.norm(d) > .015 else np.array([0, 0, .03]); e.tail = TAIL[i] if i in TAIL and np.linalg.norm(TAIL[i] - P[i]) > .002 else P[i] + d; e.parent = eb[p] if p >= 0 else None; eb.append(e)
bpy.ops.object.mode_set(mode='OBJECT'); ar.display_type = 'STICK'; rig.show_in_front = True; R0 = [np.array(ar.bones[q[0]].matrix_local.to_3x3()) for q in B]
W, I = get(m['w'], 'f4', 4)[idx], get(m['b'], 'i4', 4)[idx]
for i, q in enumerate(B):
    g = ob.vertex_groups.new(name=q[0])
    for k in range(4):
        z = np.nonzero((I[:, k] == i) & (W[:, k] > .002))[0]; w = W[z, k]
        for x in np.unique(w): g.add(z[w == x].tolist(), float(x), 'ADD')
ob.parent = rig; ob.modifiers.new('xuong', 'ARMATURE').object = rig
# động tác: mỗi cái một Action
rig.animation_data_create()
for q in rig.pose.bones: q.rotation_mode = 'QUATERNION'
for nm, a in h['clips'].items():
    act = bpy.data.actions.new(name + '_' + nm); act.use_fake_user = True; slot = act.slots.new('OBJECT', rig.name); bag = act.layers.new('l').strips.new(type='KEYFRAME').channelbag(slot, ensure=True)
    for i, kind, ts, vs in a['tracks']:
        ts = np.frombuffer(b[ts[0]:ts[0] + ts[1]], 'f4') * 30 + 1; x = get(vs, 'f4', 3 if kind else 4); path = 'pose.bones["%s"].' % B[i][0] + ('location' if kind else 'rotation_quaternion')
        if kind: y = (x - np.array(B[i][2])) @ C.T @ R0[i]
        else:
            Z = Matrix((R0[i].T @ C).tolist()).to_quaternion(); y = np.array([(Z @ Quaternion((k[3], k[0], k[1], k[2])) @ Z.conjugated())[:] for k in x])
            for j in range(1, len(y)):
                if y[j] @ y[j - 1] < 0: y[j] *= -1
        for ax in range(y.shape[1]):
            fc = bag.fcurves.new(path, index=ax); fc.keyframe_points.add(len(ts)); fc.keyframe_points.foreach_set('co', np.stack([ts, y[:, ax]], 1).ravel().astype('f4')); fc.keyframe_points.foreach_set('interpolation', np.ones(len(ts), 'i4')); fc.update()
    if nm == 'idle': rig.animation_data.action = act; rig.animation_data.action_slot = slot; sc.frame_start = 1; sc.frame_end = int(round(a['secs'] * 30)) + 1
for q in h['meta'].get('lights', []): l = bpy.data.lights.new('den', 'POINT'); l.energy = 12; l.color = [int(q['col'][i:i + 2], 16) / 255 for i in (0, 2, 4)]; o = bpy.data.objects.new('den', l); col.objects.link(o); o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = rn(q['bone'])
cam = bpy.data.cameras.new('may_quay'); cam.lens = 70; o = bpy.data.objects.new('may_quay', cam); col.objects.link(o); o.location = (1.3, -5.2, 1.35); o.rotation_euler = (Vector((0, 0, .98)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
for q, e, k in (((2.5, -3, 4), 260, (1, .88, .72)), ((-3, 2.5, 3), 220, (.6, .78, 1)), ((-3, -3, 1.5), 60, (.75, .8, 1))): l = bpy.data.lights.new('sang', 'AREA'); l.energy = e; l.size = 2; l.color = k; o = bpy.data.objects.new('sang', l); col.objects.link(o); o.location = q; o.rotation_euler = (Vector((0, 0, 1)) - Vector(q)).to_track_quat('-Z', 'Y').to_euler()
wd = bpy.data.worlds.new('nen'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.05, .06, .08, 1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(to, name + '.blend'), compress=True); print('đã lưu', os.path.join(to, name + '.blend'), len(F), 'mặt', len(B), 'xương', len(h['clips']), 'động tác')
