"""Cai anew, step 1: the body of the pattern (avatar .glb, Genesis) read into plain arrays: 1.80 m tall, arms a little away from the sides, with its idle.   python than.py AVATAR.glb WORK_DIR"""
import sys, math, numpy as np, bpy
from mathutils import Matrix, Vector
src, out = sys.argv[1], sys.argv[2]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); sc = bpy.context.scene; A = next(o for o in sc.objects if o.type == 'ARMATURE'); P = A.pose.bones; names = [b.name for b in P]; at = {n.rsplit('_', 1)[0]: n for n in names}
def pose(f, arms, look=0.):
    sc.frame_set(f); bpy.context.view_layer.update()
    for b, s in (('lShldr', 1), ('rShldr', -1)):
        p = P[at[b]]; M = A.matrix_world @ p.matrix; o = M.translation.copy(); p.matrix = A.matrix_world.inverted() @ (Matrix.Translation(o) @ Matrix.Rotation(-s * math.radians(arms), 4, 'Y') @ Matrix.Translation(-o) @ M); bpy.context.view_layer.update()
def bones():
    o = np.zeros((len(names), 4, 4))
    for i, n in enumerate(names): M = A.matrix_world @ P[n].matrix; R = M.to_3x3().normalized(); o[i] = np.array(Matrix.Translation(M.translation) @ R.to_4x4())
    return o
pose(0, 27); dg = bpy.context.evaluated_depsgraph_get(); parts = []
for o in sc.objects:
    if o.type != 'MESH' or not o.data.materials: continue
    m = o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); L = np.array([t.loops for t in m.loop_triangles]); lv = np.array([l.vertex_index for l in m.loops]); V = np.array([o.matrix_world @ v.co for v in m.vertices]); uv = np.array([q.uv for q in m.uv_layers[0].data])
    W = np.zeros((len(V), len(names))); g = {q.index: names.index(q.name) for q in o.vertex_groups if q.name in names}
    for v in o.data.vertices:
        for e in v.groups:
            if e.group in g: W[v.index, g[e.group]] = e.weight
    N = np.array([(o.matrix_world.to_3x3() @ v.normal).normalized() for v in m.vertices]); q, k = np.unique(np.c_[lv, np.round(uv * 1e5)], axis=0, return_inverse=True); f = np.zeros(len(q), int); f[k.ravel()] = np.arange(len(lv)); v = lv[f]
    parts.append((o.data.materials[0].name, V[v], N[v], uv[f], k.ravel()[L], W[v] / np.maximum(W[v].sum(1, keepdims=True), 1e-9)))
lo = min(p[1][:, 2].min() for p in parts); hi = max(p[1][:, 2].max() for p in parts); s = 1.80 / (hi - lo); G0 = bones(); fix = lambda x: (x - [0, 0, lo]) * s; G0[:, :3, 3] = fix(G0[:, :3, 3]); anim = []
for f in range(0, 533): pose(f, 12); g = bones(); g[:, :3, 3] = fix(g[:, :3, 3]); anim.append(g)
d = dict(names=np.array(names), parents=np.array([names.index(b.parent.name) if b.parent else -1 for b in P]), G0=G0, anim=np.array(anim, 'f4'), mats=np.array([p[0] for p in parts]))
for i, p in enumerate(parts):
    for k, a in zip('VNUIW', (fix(p[1]), *p[2:])): d['%s%d' % (k, i)] = a
np.savez_compressed(out + '/than.npz', **d); print({k: np.round(G0[names.index(at[k]), :3, 3], 3).tolist() for k in ('head', 'neck', 'chest', 'abdomen', 'pelvis', 'lCollar', 'lShldr', 'lForeArm', 'lHand', 'rHand', 'lThigh', 'lShin', 'lFoot', 'lToe')})
import json, struct      # its pictures
b = open(src, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bl = b[28 + n:]
for i, q in enumerate(j['images']): v = j['bufferViews'][q['bufferView']]; e = v.get('byteOffset', 0); open('%s/anh_%d.%s' % (out, i, 'png' if 'png' in q['mimeType'] else 'jpg'), 'wb').write(bl[e:e + v['byteLength']])
print({m['name']: m['pbrMetallicRoughness'].get('baseColorTexture', {}).get('index') for m in j['materials']}, [t['source'] for t in j['textures']])
