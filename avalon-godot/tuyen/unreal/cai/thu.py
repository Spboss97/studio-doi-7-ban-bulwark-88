"""A quick look at what do.py sewed, on the dressed body.   python thu.py WORK_DIR OUT.png [head|full] [angles]"""
import sys, pickle, math; from vai import *
D, out, how = sys.argv[1:4]; ang = [float(a) for a in (sys.argv[4] if len(sys.argv) > 4 else '20,110,200').split(',')]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; Q = np.load(D + '/than.npz'); T = {0: 0, 1: 0, 2: 6, 3: 7}
def mat(n, col=None, img=None, rough=.6, metal=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if col is not None: b.inputs['Base Color'].default_value = (*np.array(col) ** 2.2, 1)
    if img: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
    return m
import glob; IMG = {i: glob.glob(D + '/anh_%d.*' % i)[0] for i in range(8)}; tex = {'3_SkinHand': 0, '3_Fingernail': 0, '3_SkinForearm': 0, '5_Sclera': 2, '5_Pupil': 3, '5_Iris': 3, '5_Lacrimal': 3, '2_SkinNeck': 6, '2_SkinHead': 6, '1_SkinFace': 7, '1_Lip': 7, '1_Nostril': 7, '2_SkinTorso': 6}
W = pickle.load(open(D + '/do.pkl', 'rb'))
for i, n in enumerate(Q['mats']):
    if n not in tex: continue
    V, F, U = Q['V%d' % i], Q['I%d' % i], Q['U%d' % i]
    if n == '2_SkinTorso': F = F[V[F][:, :, 2].min(1) > 1.40]
    o = obj(V, F, n); l = o.data.uv_layers.new(); l.data.foreach_set('uv', U[F.reshape(-1)].astype('f4').reshape(-1)); o.data.materials.append(mat(n, img=IMG[tex[n]], rough=.5)); o.data.shade_smooth()
for f in sys.argv[5:]: W = W + pickle.load(open(f, 'rb'))
for q in W: o = obj(q['V'], q['F'], q['name']); o.data.materials.append(mat(q['name'], q['col'], rough={'leather': .5, 'brass': .3, 'hair': .4}.get(q['stuff'], .9), metal=1. if q['stuff'] == 'brass' else 0.)); o.data.shade_smooth()
if os.path.exists(D + '/toc.npz'):
    h = np.load(D + '/toc.npz'); m = bpy.data.materials.new('hair'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); b.parametrization = 'COLOR'; b.inputs['Color'].default_value = (.042, .017, .0075, 1); b.inputs['Roughness'].default_value = .32; nt.links.new(b.outputs[0], nt.nodes['Material Output'].inputs[0])
    dk = m.copy(); dk.node_tree.nodes[b.name].inputs['Color'].default_value = (.012, .006, .0035, 1)
    rd = m.copy(); rd.node_tree.nodes[b.name].inputs['Color'].default_value = (.040, .007, .0035, 1)
    for P, r in ((h['P'], h['R'] * .00009), (h['B'], np.tile(np.linspace(1, .2, 6), (len(h['B']), 1)) * .0001), (h['E'], np.tile(np.linspace(1, .15, 8), (len(h['E']), 1)) * .00009)): c = bpy.data.hair_curves.new('h'); c.add_curves([P.shape[1]] * len(P)); c.attributes['position'].data.foreach_set('vector', P.reshape(-1)); a = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', r.astype('f4').reshape(-1)); o = bpy.data.objects.new('h', c); sc.collection.objects.link(o); c.materials.append(m if P.shape[1] == 20 else rd if P.shape[1] == 6 else dk)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .55, .62, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
for p, e, s in (((-2.5, -3, 3.4), 170, 1.2), ((3, 1.5, 2.6), 160, .8), ((2, -3, 1.4), 40, 2)): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = s; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = p; from mathutils import Vector; o.rotation_euler = (Vector((0, 0, 1.2)) - o.location).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'AgX'; H = {'full': (.93, 2.02), 'up': (1.33, .95), 'head': (1.66, .44)}[how]; sc.render.resolution_x, sc.render.resolution_y = (430, 860) if how == 'full' else (620, 700); c.lens = 85; from PIL import Image; ims = []
for a in ang:
    r = math.radians(a - 90); d = H[1] * 85 / (36 if how == 'full' else 36 * 1.); co.location = (d * math.cos(r), d * math.sin(r), H[0] + .05); co.rotation_euler = (Vector((0, 0, H[0])) - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out + '.t.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(out + '.t.png').convert('RGB').copy())
im = Image.new('RGB', (sum(i.width for i in ims), ims[0].height)); x = 0
for i in ims: im.paste(i, (x, 0)); x += i.width
im.save(out)
