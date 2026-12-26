"""A quick look at the clay with the colours of the formulas. python xem_tho.py <parts dir> <png prefix> <size> <samples> <views>"""
import sys, os, math, numpy as np, bpy; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mathutils import Vector; import than
import warnings; warnings.simplefilter('ignore')
D, png, size, spp, views = sys.argv[1:6]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; m = bpy.data.materials.new('M'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
for n, s in (('Color', 'Base Color'), ('Sang', 'Emission Color')): c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = n; t.links.new(c.outputs['Color'], b.inputs[s])
b.inputs['Emission Strength'].default_value = 1; c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'RM'; s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(c.outputs['Color'], s.inputs[0]); t.links.new(s.outputs[0], b.inputs['Roughness']); t.links.new(s.outputs[1], b.inputs['Metallic'])
only = os.environ.get('ONLY', '').split(','); tot = 0
for p in than.PARTS:
    if not os.path.exists('%s/%s.npz' % (D, p.name)): continue
    q = np.load('%s/%s.npz' % (D, p.name)); v, f = q['v'].astype(float), q['f']; e = .006; o = np.eye(3) * e; F = [p.f(v + s * o[k], 1) for k in range(3) for s in (1, -1)]; N = np.stack([F[0] - F[1], F[2] - F[3], F[4] - F[5]], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; w = .03; bend = (sum(p.f(v + s * w * np.eye(3)[k]) for k in range(3) for s in (1, -1)) - 6 * p.f(v)) / w ** 2 ; col, r, me, em = p.c(v, N, bend)
    for s in (1, -1) if p.mirror else (1,):
        V, G, M = v * [s, 1, 1], (f if s > 0 else f[:, ::-1]), N * [s, 1, 1]; h = bpy.data.meshes.new(p.name); h.from_pydata(V.tolist(), [], G.tolist()); h.shade_smooth()
        for n, a in (('Color', col), ('Sang', em), ('RM', np.stack([r, me, 0 * r], 1))): c = h.color_attributes.new(n, 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[np.clip(a, 0, 9), np.ones(len(v))].astype('f4').ravel())
        h.normals_split_custom_set_from_vertices(M.tolist()); h.materials.append(m); ob = bpy.data.objects.new(p.name, h); sc.collection.objects.link(ob); tot += len(f)
print('triangles', tot, flush=True)
def lamp(p, e, s, col=(1, 1, 1), at=(0, 0, 2.5)): l = bpy.data.lights.new('Den', 'AREA'); l.energy = e; l.color = col; l.size = s; o = bpy.data.objects.new('Den', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(at) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
lamp((5, -9, 13), 1700, 5, (1, .97, .92)); lamp((-10, -8, 7), 900, 6, (.9, .95, 1)); lamp((6, 11, 10), 1300, 5); lamp((-8, 9, 9), 900, 5); lamp((0, -3, -9), 500, 6)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .35, .36, 1); y = sc.cycles; sc.render.engine = 'CYCLES'; y.device = 'CPU'; y.samples = int(spp); y.use_denoising = True; y.max_bounces = 3; sc.view_settings.view_transform = 'Khronos PBR Neutral'
V = dict(ben=((34, .3, 3.9), (0, .32, 3.6), 10.2), tren=((0, .15, 40), (0, .15, 2), 10.3), duoi=((0, .15, -40), (0, .15, 2), 10.3), truoc=((0, -26, 11), (0, 0, 3.2), 10.4), sau=((0, 27, 9), (0, .3, 3.0), 10.4), cheo=((13, -23, 13), (.4, -.2, 3.2), 10.6), dau=((2.5, -20, 9), (0, -1.2, 2.5), 3.4), cang=((15, -20, 11), (2.1, -3.3, 1.4), 3.9), bung=((22, 6, 12), (0, 2.4, 3.2), 4.2), lung=((3, -9, 25), (0, 0, 3), 3.6), duoic=((22, -14, 12), (0, 1.6, 5.8), 5), chan=((26, -4, 7), (3, .8, 1.4), 5))
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x = sc.render.resolution_y = int(size)
for k in views.split(','):
    e, a, z = V[k]; e, a = Vector(e), Vector(a); co.location = e; d = a - e; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler() if k not in ('tren', 'duoi') else ((0, 0, math.pi) if k == 'tren' else (math.pi, 0, 0)); cam.lens = 36 * d.length / z; cam.clip_end = 200; sc.render.filepath = png + k + '.png'; bpy.ops.render.render(write_still=True)
