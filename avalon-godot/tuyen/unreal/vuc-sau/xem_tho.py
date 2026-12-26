"""A quick look at the clay with the colours of the formulas. python xem_tho.py <parts dir> <png prefix> <size> <samples> <views>"""
import sys, os, math, numpy as np, bpy; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mathutils import Vector; import than
import warnings; warnings.simplefilter('ignore')
D, png, size, spp, views = sys.argv[1:6]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; m = bpy.data.materials.new('M'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
for n, s in (('Color', 'Base Color'), ('Sang', 'Emission Color')): c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = n; t.links.new(c.outputs['Color'], b.inputs[s])
b.inputs['Emission Strength'].default_value = 1; c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'RM'; s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(c.outputs['Color'], s.inputs[0]); t.links.new(s.outputs[0], b.inputs['Roughness']); t.links.new(s.outputs[1], b.inputs['Metallic'])
only = os.environ.get('ONLY', '').split(','); tot = 0
for p in than.PARTS:
    if not os.path.exists('%s/%s.npz' % (D, p.name)) or only != [''] and p.name not in only: continue
    q = np.load('%s/%s.npz' % (D, p.name)); v, f = q['v'].astype(float), q['f']; e = .006; o = np.eye(3) * e; F = [p.f(v + s * o[k], 1) for k in range(3) for s in (1, -1)]; N = np.stack([F[0] - F[1], F[2] - F[3], F[4] - F[5]], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; w = .03; bend = (sum(p.f(v + s * w * np.eye(3)[k]) for k in range(3) for s in (1, -1)) - 6 * p.f(v)) / w ** 2 ; col, r, me, em = p.c(v, N, bend)
    for s in (1, -1) if p.mirror else (1,):
        V, G, M = v * [s, 1, 1], (f if s > 0 else f[:, ::-1]), N * [s, 1, 1]; h = bpy.data.meshes.new(p.name); h.from_pydata(V.tolist(), [], G.tolist()); h.shade_smooth()
        for n, a in (('Color', col), ('Sang', em), ('RM', np.stack([r, me, 0 * r], 1))): c = h.color_attributes.new(n, 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[np.clip(a, 0, 9), np.ones(len(v))].astype('f4').ravel())
        h.normals_split_custom_set_from_vertices(M.tolist()); h.materials.append(m); ob = bpy.data.objects.new(p.name, h); sc.collection.objects.link(ob); tot += len(f)
print('triangles', tot, flush=True)
def lamp(p, e, s, col=(1, 1, 1), at=(0, 0, 5)): l = bpy.data.lights.new('Den', 'AREA'); l.energy = e; l.color = col; l.size = s; o = bpy.data.objects.new('Den', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(at) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
lamp((7, -13, 15), 3600, 6, (1, .97, .92)); lamp((-13, -11, 8), 2200, 8, (.9, .95, 1)); lamp((8, 14, 12), 2600, 6); lamp((-10, 12, 11), 2000, 6)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .35, .36, 1); y = sc.cycles; sc.render.engine = 'CYCLES'; y.device = 'CPU'; y.samples = int(spp); y.use_denoising = True; y.max_bounces = 3; sc.view_settings.view_transform = 'Khronos PBR Neutral'
V = dict(truoc=((0, -60, 5.2), (0, 0, 4.85), 10.3), ben=((60, 0, 5.0), (0, .3, 4.85), 10.3), sau=((0, 60, 5.0), (0, 0, 4.85), 10.3), cheo=((-26, -48, 7), (0, 0, 4.85), 10.3), cheo2=((26, -48, 7), (0, 0, 4.85), 10.3), tren=((0, -30, 42), (0, 0, 5.2), 10.3), mat=((0, -22, 8.8), (0, -.6, 7.9), 3.3), vai=((13, -17, 9), (1.8, 0, 7.2), 2.9), tay=((4, -20, 6), (3.4, 0, 4.0), 3.0), chan=((-9, -18, 4), (-1.7, -.3, .9), 3.4), dai=((0, -20, 5), (0, 0, 4.4), 3.7), canh=((5, 24, 9), (1.9, 1.6, 7.4), 5.2))
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x = sc.render.resolution_y = int(size)
for k in views.split(','):
    e, a, z = V[k]; e, a = Vector(e), Vector(a); co.location = e; d = a - e; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler() ; cam.lens = 36 * d.length / z; cam.clip_end = 200; sc.render.filepath = png + k + '.png'; bpy.ops.render.render(write_still=True)
