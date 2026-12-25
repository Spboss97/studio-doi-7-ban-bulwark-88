"""The packed cai.glb in motion.   python xem.py cai.glb OUT.png FRAMES ANGLE"""
import sys, math, bpy; from mathutils import Vector; from PIL import Image
f, out, fr, an = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3].split(',')], [float(v) for v in sys.argv[4].split(',')]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 24; bpy.ops.import_scene.gltf(filepath=f); sc = bpy.context.scene
for o in list(sc.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
for m in bpy.data.materials:
    m.use_nodes = True; t = m.node_tree; b = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: continue
    if m.name in ('leather', 'linen', 'wool', 'brass'): c = t.nodes.new('ShaderNodeVertexColor'); g = t.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = 2.2; t.links.new(c.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (.5, .32, .24, 1)
    b.inputs['Roughness'].default_value = .7
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .65, .72, 1); l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = 3; l.rotation_euler = (.9, .2, -.5); sc.collection.objects.link(l)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 85; sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 300, 520; ims = []
for k in fr:
    sc.frame_set(k)
    for a in an: r = math.radians(a - 90); c.location = (5.1 * math.cos(r), 5.1 * math.sin(r), 1.1); c.rotation_euler = (Vector((0, 0, .92)) - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out + '.t.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(out + '.t.png').convert('RGB').copy())
n = len(an); im = Image.new('RGB', (300 * len(fr), 520 * n)); [im.paste(q, (300 * (i // n), 520 * (i % n))) for i, q in enumerate(ims)]; im.save(out)
