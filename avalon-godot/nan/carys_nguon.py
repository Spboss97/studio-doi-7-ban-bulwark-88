"""Lấy số liệu từ Peasant_Girl.fbx (Mixamo) cho carys.py và carys_mau_vai.py: lưới, trọng số, xương, mảng vẽ, ba tấm vẽ.
python3 carys_nguon.py Peasant_Girl.fbx THƯ_MỤC_RA      (cần gói bpy)"""
import bpy, sys, os, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
D = sys.argv[2]; os.makedirs(D, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=sys.argv[1])
o = [x for x in bpy.data.objects if x.type == 'MESH'][0]; a = o.parent; a.data.pose_position = 'REST'; bpy.context.view_layer.update(); m = o.data; m.calc_loop_triangles(); M = o.matrix_world; R = np.array(M.to_3x3()); y = lambda p: np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)
V = np.array([M @ v.co for v in m.vertices]); T = np.array([t.vertices for t in m.loop_triangles]); L = np.array([t.loops for t in m.loop_triangles]); uv = np.array([l.uv for l in m.uv_layers[0].data]); nn = np.array([m.corner_normals[i].vector for i in range(len(m.loops))]) @ np.linalg.inv(R); W = np.zeros((len(V), len(o.vertex_groups)))
for v in m.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
B = a.data.bones; ten = lambda q: [e.name.split(':')[-1] for e in q]; V = y(V); np.savez(D + '/pg.npz', v=V, t=T, l=L, uv=uv, n=y(nn), w=W, names=ten(o.vertex_groups), bn=ten(B), bh=y(np.array([a.matrix_world @ b.head_local for b in B])), bt=y(np.array([a.matrix_world @ b.tail_local for b in B])))
k = np.unique(np.c_[V[T.ravel()].round(5), uv[L.ravel()].round(4)], axis=0, return_inverse=True)[1].reshape(-1, 3); lien = lambda k, n: connected_components(coo_matrix((np.ones(len(k) * 2), (np.r_[k[:, 0], k[:, 1]], np.r_[k[:, 1], k[:, 2]])), (n, n)), False)[1]; np.savez(D + '/isl.npz', isl=lien(k, k.max() + 1)[k[:, 0]], geo=lien(T, len(V))[T[:, 0]])
for im in bpy.data.images:
    for n, f in (('diffuse', 'file4'), ('specular', 'file6'), ('normal', 'file8')):
        if n in (im.name + im.filepath).lower() and im.packed_file: open(D + '/' + f, 'wb').write(im.packed_file.data)
